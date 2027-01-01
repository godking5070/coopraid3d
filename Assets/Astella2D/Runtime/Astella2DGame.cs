using System;
using System.Collections;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using UnityEngine;
using UnityEngine.EventSystems;
using UnityEngine.InputSystem;
using UnityEngine.InputSystem.UI;
using UnityEngine.UI;

namespace Astella.TwoD
{
    // A separate 2:1 isometric pixel-art FF14 x Lost Ark boss raid game.
    // No 3D raid scene, saved campaign or network owner is modified.
    public sealed partial class Astella2DGame : MonoBehaviour
    {
        public static Astella2DGame Instance { get; private set; }
        public bool Running { get; private set; }
        public bool Finished { get; private set; }
        public bool Won { get; private set; }
        public int SelectedCharacter { get; private set; }
        public int SelectedStage { get; private set; }
        public int Encounter => _encounter;
        public int DamageEvents { get; private set; }
        public int Attacks { get; private set; }
        public int DodgeCount { get; private set; }
        public int CountersLanded { get; private set; }
        public int StaggersCleared { get; private set; }
        public int BackAttacksLanded { get; private set; }
        public int GimmicksCleared { get; private set; }
        public int RevivesLeft => _revivesLeft;
        public int RevivesUsed => _revivesUsed;
        public bool Downed => Running && _player != null && _player.Hp <= 0;
        public bool RewardOffered => _outcome != null && _outcome.RewardVisible;
        public bool ResultShown => _outcome != null && _outcome.ResultVisible;
        public string ResultTitle => _outcome != null ? _outcome.ResultTitle : "";
        public string OfferedBlessing(int index) => _offer != null && index >= 0 && index < _offer.Length ? _offer[index].Name : "";
        public float PlayerGuard => _player != null && _player.GuardTime > 0 ? _player.Guard : 0;
        public float Ultimate => _ultimate;
        public float CooldownOf(int slot) => slot >= 0 && slot < _cooldowns.Length ? _cooldowns[slot] : 0;
        public int ActiveTelegraphs => _hazards.Count + (_counterTime > 0 ? 1 : 0) + (_stackActive ? 1 : 0) + (_towers.Count > 0 ? 1 : 0) + (_safeZoneActive ? 1 : 0) + (_tetherActive ? 1 : 0) + (_scaleActive ? 1 : 0) + (_staggerActive ? 1 : 0);
        public float PlayerHealth => _player != null ? _player.Hp : 0;
        public float PlayerMaxHealth => _player != null ? _player.MaxHp : 0;
        public int LivingAllies { get { int n = 0; for (int i = 1; i < _party.Count; i++) if (_party[i].Hp > 0) n++; return n; } }
        public float BossHealth => _bossHp;
        public float BossMaxHealth => _bossMax;
        public float DamageDealt => _damageDealt;
        public Vector2 PlayerPosition => _player != null ? _player.Body.position : Vector2.zero;
        public Vector2 BossPosition => _bossPos;
        public Vector2 TwinBossPosition => _twinPos;
        public bool HasTwinBoss => _twinArt != null;
        public bool Phase2Active => _phase2;
        public bool BossGroggy => _groggyTime > 0f;
        public bool CounterWindowOpen => _counterTime > 0f;
        public bool StaggerActive => _staggerActive;
        public float StaggerProgress => _staggerRequired > 0f ? Mathf.Clamp01(_staggerCurrent / _staggerRequired) : 0f;
        public float DistanceToBoss => IsoDistance(PlayerPosition, _bossPos);
        public RoleKit PlayerKit => KitFor(SelectedCharacter);
        public float CombatRange => PlayerKit.Basic.Range;
        public Astella2DPrismView prismHudPrefab;

        const float IsoYScale = Astella2DCombatRules.IsoYScale;
        const float IsoHalfWidth = 14.8f;
        const float IsoHalfHeight = 7.4f;
        const float IsoOrthoSize = 6.75f; // Exact 5x integer pixel zoom at 1920x1080 (384x216 dot viewport, PPU 16).
        const float CameraPixelSnap = 1f / (Astella2DRoster.PixelPerUnit * 2f);
        static readonly Vector2 ArenaPivot = new Vector2(.5f, 314f / 600f);
        static readonly Vector2 Dot2pxArenaPivot = new Vector2(.5f, 1f - 585f / 1080f); // Exact playable stone diamond center on 2304x1296 Dot 2px masters
        const float Dot2pxArenaPpu = 54f; // 1596px playable diamond / 29.6u = 53.92 -> exact 1:1 alignment with IsoHalfWidth/IsoHalfHeight
        const string LobbyArenaResource = "Astella2D/Sephiria/Arenas/iso_lobby";

        sealed class Fighter
        {
            public int Character;
            public RoleKit Kit;
            public bool IsHuman;
            public readonly float[] Cooldowns = new float[6];
            public readonly float[] Durations = { .5f, 5f, 12f, 1f, Astella2DKits.DashCooldown, 6f };
            public float Hp, MaxHp, HitTimer, AttackTimer, HealTimer, CounterCooldown, Guard, GuardTime, AnimTime;
            public float Ultimate = 25f, DashTime, HurtTime, Invulnerable, DownTime, Empower, EmpowerTime;
            public Rigidbody2D Body;
            public SpriteRenderer Art;
            public Transform Visual;
            public Mesh Marker;
            public int MarkerState = -1;
            public Vector2 Facing = Vector2.down, Target, MoveInput, AimDir = Vector2.right, DashDir;
            public bool Moving;
        }
        enum Shape { Circle, Donut, Line, Cone, HalfPlane }
        sealed class Hazard
        {
            public Shape Shape;
            public Vector2 Center, Direction;
            public float Radius, Inner, Width, Time, Duration, DamageScale = 1f;
            public string Name;
            public Fighter FollowTarget; // For FF14 Party Spread tracking circles
            public GameObject View;
            public Transform Progress;
            public Mesh Fill, Edge, ProgressMesh;
        }
        sealed class Tower
        {
            public Vector2 Center;
            public float Radius;
            public bool Soaked;
            public GameObject View;
            public Mesh Fill, Edge;
        }
        sealed class Effect
        {
            public GameObject View;
            public float Life, Total, Grow;
            public Vector3 From, To;
            public bool Flying;
            public Mesh Mesh;
        }
        sealed class Blast
        {
            public Vector2 Position;
            public float Time, Total, Damage, Stagger, Radius;
            public GameObject View;
            public Mesh Fill, Edge;
        }
        sealed class Scheduled
        {
            public float Time;
            public Action Run;
        }

        static readonly Color Ink = new Color(.045f, .055f, .11f, .94f);
        static readonly Color Silver = new Color(.89f, .91f, .98f);
        static readonly Color Violet = new Color(.66f, .43f, .96f);
        static readonly Color HazardFill = new Color(.96f, .21f, .36f, .17f);
        static readonly Color HazardEdge = new Color(1f, .42f, .52f, .92f);
        static readonly Color HazardProgress = new Color(.98f, .18f, .30f, .36f);
        static readonly Color CounterCyan = new Color(.25f, .92f, 1f, .88f);
        static readonly Color CounterFill = new Color(.22f, .85f, 1f, .22f);
        static readonly Color GoldStackFill = new Color(1f, .82f, .24f, .22f);
        static readonly Color GoldStackEdge = new Color(1f, .88f, .36f, .96f);
        static readonly Color SafeCyanFill = new Color(.22f, .96f, .84f, .26f);
        static readonly Color SafeCyanEdge = new Color(.48f, 1f, .92f, .98f);
        static readonly Color SoakedGreenFill = new Color(.28f, .95f, .52f, .30f);
        static readonly Color SoakedGreenEdge = new Color(.52f, 1f, .68f, .98f);
        static readonly Color StaggerPurple = new Color(.74f, .40f, 1f, .95f);

        readonly List<Fighter> _party = new List<Fighter>();
        readonly List<Hazard> _hazards = new List<Hazard>();
        readonly List<Tower> _towers = new List<Tower>();
        readonly List<Effect> _effects = new List<Effect>();
        readonly List<Blast> _blasts = new List<Blast>();
        readonly List<Scheduled> _scheduled = new List<Scheduled>();
        readonly float[] _cooldowns = new float[6]; // 0 basic, 1 Q, 2 E, 3 R, 4 Space dash, 5 F counter
        readonly float[] _durations = { .5f, 5f, 12f, 1f, Astella2DKits.DashCooldown, 6f };
        readonly List<UnityEngine.Object> _owned = new List<UnityEngine.Object>();
        readonly List<Mesh> _battleMeshes = new List<Mesh>();
        readonly List<GameObject> _battleObjects = new List<GameObject>();
        readonly Dictionary<string, Sprite> _arenaSprites = new Dictionary<string, Sprite>();
        RunModifiers _mods = new RunModifiers();
        System.Random _random = new System.Random();
        Fighter _player;
        Camera _camera;
        Material _shapeMaterial;
        Transform _world, _aimMarker;
        SpriteRenderer _arenaArt, _bossArt, _twinArt;
        Rigidbody2D _bossBody, _twinBody;
        Vector2 _bossPos = new Vector2(0f, .7f), _twinPos = new Vector2(3.2f, .7f);
        Vector2 _cameraFocus = new Vector2(0f, .25f), _bossFacing = Vector2.down, _twinFacing = Vector2.down;
        float _bossAnimTime, _twinAnimTime;
        Font _font, _titleFont;
        GameObject _menu, _battleHud, _pause, _help;
        Text _selectionText, _kitText, _stageDetailText, _noticeText, _statusText, _calloutText;
        GameObject _staggerBarRoot, _calloutRoot;
        Image _staggerBarFill, _selectedBossPortrait;
        Text _staggerBarText;
        Astella2DPrismView _prism;
        Astella2DPrismOutcome _outcome;
        Astella2DFeedback _feedback;
        Blessing[] _offer;
        int _selectedParty, _aggroIndex;
        readonly List<Button> _characterButtons = new List<Button>();
        readonly List<Button> _stageButtons = new List<Button>();
        Image _selectedPortrait;
        Vector2 _move, _aim = Vector2.right, _dashDirection;
        float _bossHp, _bossMax, _patternTimer, _bossAutoTimer, _dashTime, _hurtTime, _invulnerable, _downTime, _ultimate, _elapsed, _runTime, _noticeTime;
        float _empower, _empowerTime, _bossScale, _bossPunch, _damageDealt, _damageTaken, _groggyTime;
        int _encounter, _castIndex, _revivesLeft, _revivesUsed, _hitsTaken;
        BossPattern _lastPattern;
        bool _automation, _autopilot, _paused, _enraged, _phase2, _singleStageMode;
        string _notice = "";

        // Active FF14 x Lost Ark signature gimmick state
        float _counterTime, _counterDuration;
        Vector2 _counterDir;
        GameObject _counterView;
        Mesh _counterConeMesh, _counterEdgeMesh, _counterLaneMesh;

        bool _staggerActive;
        float _staggerCurrent, _staggerRequired, _staggerTime, _staggerDuration;
        GameObject _staggerRingView;
        Mesh _staggerRingMesh;

        bool _stackActive;
        Fighter _stackTarget;
        float _stackTime, _stackDuration, _stackRadius;
        GameObject _stackView;
        Mesh _stackFillMesh, _stackEdgeMesh;
        Transform _stackProgress;
        Mesh _stackProgressMesh;

        float _towerTime, _towerDuration;

        bool _safeZoneActive;
        float _safeZoneTime, _safeZoneDuration, _safeZoneRadius;
        readonly Vector2[] _safeCenters = new Vector2[2];
        GameObject _safeArenaView;
        Mesh _safeArenaMesh, _safeArenaProgressMesh;
        Transform _safeArenaProgress;
        readonly GameObject[] _safeZoneViews = new GameObject[2];
        readonly Mesh[] _safeZoneFills = new Mesh[2];
        readonly Mesh[] _safeZoneEdges = new Mesh[2];

        bool _tetherActive;
        Fighter _tetherA, _tetherB;
        float _tetherTime, _tetherDuration, _tetherBreakDist;
        GameObject _tetherView;
        Mesh _tetherMesh;

        bool _scaleActive;
        float _scaleTime, _scaleDuration;
        GameObject _scaleView;
        Mesh _scaleLeftMesh, _scaleRightMesh;

        static RoleKit KitFor(int characterIndex)
        {
            var entry = Astella2DRoster.All[Mathf.Clamp(characterIndex, 0, Astella2DRoster.All.Count - 1)];
            return Astella2DKits.ForCharacter(entry.Id, entry.Role);
        }

        void Awake()
        {
            if (Instance != null && Instance != this) { Destroy(gameObject); return; }
            Instance = this;
            Application.runInBackground = true;
            _font = Resources.Load<Font>("Astella2D/Fonts/Pretendard-Medium");
            _titleFont = Resources.Load<Font>("Astella2D/Fonts/MaruBuri-SemiBold");
            if (_font == null || _titleFont == null) throw new InvalidOperationException("Build the Astella 2D scene with Tools/Astella/2D first: required fonts are missing.");
            var shapeShader = Resources.Load<Shader>("Astella2D/ArenaShape");
            if (shapeShader == null) throw new InvalidOperationException("Astella 2D arena shape shader is missing.");
            _shapeMaterial = new Material(shapeShader);
            _owned.Add(_shapeMaterial);
            _world = new GameObject("2D World").transform; _world.SetParent(transform, false);
            CreateWorld(); CreateHud(); SelectCharacter(0); SelectStage(0); ReturnToMenu();
            ShowLobbyScreen(LobbyScreen.Title);
        }

        void Start()
        {
            string smoke = CommandLine("--astella2d-smoke=");
            if (smoke != null) StartCoroutine(SmokeRun(smoke));
            else CheckMultiplayerCliArgs();
        }

        void CreateWorld()
        {
            var go = new GameObject("2D Orthographic Camera", typeof(Camera)); go.transform.SetParent(transform, false);
            _camera = go.GetComponent<Camera>(); go.tag = "MainCamera";
            go.transform.position = new Vector3(0f, .25f, -20f);
            _camera.orthographic = true; _camera.orthographicSize = IsoOrthoSize;
            _camera.clearFlags = CameraClearFlags.SolidColor; _camera.backgroundColor = StageBackground(0);
            go.AddComponent<AudioListener>();
            var firstArena = LoadArenaSprite(LobbyArenaResource);
            _arenaArt = SpriteObject("Isometric Arena Floor", _world, firstArena, -200);
            _arenaArt.transform.position = Vector3.zero;
            _arenaArt.transform.localScale = Vector3.one;
        }

        Sprite LoadArenaSprite(string resourcePath)
        {
            if (_arenaSprites.TryGetValue(resourcePath, out Sprite cached) && cached != null) return cached;
            var tex = Resources.Load<Texture2D>(resourcePath);
            if (tex == null) throw new InvalidOperationException("Astella 2D isometric arena artwork is missing: " + resourcePath);
            bool isDot2pxHd = tex.width >= 1920;
            var sprite = NewSprite(tex, isDot2pxHd ? Dot2pxArenaPivot : ArenaPivot, isDot2pxHd ? Dot2pxArenaPpu : Astella2DRoster.PixelPerUnit);
            _owned.Add(sprite);
            _arenaSprites[resourcePath] = sprite;
            return sprite;
        }

        static Color StageBackground(int encounter)
        {
            switch (encounter)
            {
                case 1: return new Color(.14f, .24f, .19f);
                case 2: return new Color(.13f, .12f, .21f);
                case 3: return new Color(.17f, .09f, .14f);
                case 4: return new Color(.13f, .17f, .25f);
                case 5: return new Color(.09f, .13f, .21f);
                default: return new Color(.20f, .29f, .22f);
            }
        }

        static float IsoDistance(Vector2 a, Vector2 b)
        {
            var ga = Astella2DCombatRules.ToIsoGround(a.x, a.y, IsoYScale);
            var gb = Astella2DCombatRules.ToIsoGround(b.x, b.y, IsoYScale);
            float dx = ga.X - gb.X, dy = ga.Y - gb.Y;
            return Mathf.Sqrt(dx * dx + dy * dy);
        }

        static Vector2 IsoGroundDirection(Vector2 screenDelta)
        {
            Vector2 g = new Vector2(screenDelta.x, screenDelta.y / IsoYScale);
            return g.sqrMagnitude > .0001f ? g.normalized : Vector2.down;
        }

        static Vector2 ClampDiamond(Vector2 point, float halfW = IsoHalfWidth, float halfH = IsoHalfHeight)
        {
            var clamped = Astella2DCombatRules.ClampToIsometricDiamond(point.x, point.y, halfW, halfH);
            return new Vector2(clamped.X, clamped.Y);
        }

        // ---- Public control surface (input, automation and checks) ----

        public void SetAutomation(bool value) { _automation = value; _move = Vector2.zero; }
        /// <summary>Lets the built-in raid party AI drive the player too. Used by demo and smoke runs.</summary>
        public void SetAutopilot(bool value) { _autopilot = value; _automation = value || _automation; _move = Vector2.zero; }
        public void RequestMove(Vector2 direction) { _move = Vector2.ClampMagnitude(direction, 1); }
        public void AimAt(Vector2 target) { if ((target - PlayerPosition).sqrMagnitude > .001f) _aim = (target - PlayerPosition).normalized; }
        public void DebugSetBossHealth(float value) { if (Running) _bossHp = Mathf.Clamp(value, 1, _bossMax); }
        public void DebugChargeUltimate() { _ultimate = Astella2DKits.UltimateCost; }
        public void DebugTeleport(Vector2 point)
        {
            if (_player == null) return;
            var p = ClampDiamond(point);
            _player.Body.position = p;
            _player.Body.transform.position = new Vector3(p.x, p.y, 0);
        }
        public void ChooseBlessing(int index) => ChooseReward(index);

        public void DebugTriggerPattern(BossPattern pattern)
        {
            if (!Running) return;
            ClearActiveGimmicks();
            foreach (var h in _hazards) ReleaseHazard(h);
            _hazards.Clear();
            _scheduled.Clear();
            var spec = Astella2DEncounters.Get(_encounter);
            float cast = 1.55f * spec.CastScale;
            CastPattern(pattern, cast);
            _patternTimer = 4f;
        }

        public void BeginRun(int index = 0)
        {
            _singleStageMode = false;
            StartExpedition(index, 0);
        }

        public void BeginFromStage(int characterIndex, int stageIndex)
        {
            _singleStageMode = false;
            SelectedStage = Mathf.Clamp(stageIndex, 0, Astella2DEncounters.Count - 1);
            StartExpedition(characterIndex, SelectedStage);
        }

        public void BeginStage(int characterIndex, int stageIndex)
        {
            _singleStageMode = true;
            SelectedStage = Mathf.Clamp(stageIndex, 0, Astella2DEncounters.Count - 1);
            StartExpedition(characterIndex, SelectedStage);
        }

        void StartExpedition(int characterIndex, int startEncounter)
        {
            SelectedCharacter = Mathf.Clamp(characterIndex, 0, Astella2DRoster.All.Count - 1);
            _mods = new RunModifiers();
            _random = new System.Random(Environment.TickCount);
            _encounter = Mathf.Clamp(startEncounter, 0, Astella2DEncounters.Count - 1);
            _runTime = 0;
            DamageEvents = Attacks = DodgeCount = CountersLanded = StaggersCleared = BackAttacksLanded = GimmicksCleared = 0;
            _damageDealt = _damageTaken = 0; _revivesUsed = _hitsTaken = 0;
            SelectCharacter(SelectedCharacter);
            SelectStage(_encounter);
            StartEncounter();
        }

        void StartEncounter()
        {
            ClearBattle();
            var spec = Astella2DEncounters.Get(_encounter);
            Finished = Won = _paused = _enraged = _phase2 = false; Running = true; _move = Vector2.zero;
            _dashTime = _hurtTime = _invulnerable = _downTime = _empowerTime = _elapsed = _groggyTime = 0;
            _ultimate = 25;
            _patternTimer = 2.6f; _bossAutoTimer = 3.2f; _castIndex = 0; _lastPattern = BossPattern.TargetCircle;
            _revivesLeft = Astella2DBlessings.StartingRevives + _mods.ExtraRevives;
            Array.Clear(_cooldowns, 0, _cooldowns.Length);
            var kit = PlayerKit;
            for (int i = 0; i < 4; i++) _durations[i] = Mathf.Max(.1f, kit.Skill(i).Cooldown);
            _durations[4] = Astella2DKits.DashCooldown * _mods.DashCooldown;
            _durations[5] = Mathf.Max(.1f, kit.Counter.Cooldown * _mods.Cooldown);
            _bossMax = spec.BossHp; _bossHp = _bossMax;
            _bossFacing = Vector2.down; _twinFacing = Vector2.down; _bossAnimTime = 0f; _twinAnimTime = .3f;
            if (_arenaArt != null) _arenaArt.sprite = LoadArenaSprite(spec.ArenaResource);
            if (_camera != null) _camera.backgroundColor = StageBackground(_encounter);

            _bossPos = spec.IsTwinBoss ? new Vector2(-2.6f, .8f) : new Vector2(0f, .7f);
            SpawnBossActor(spec.BossId, spec.Name, _bossPos, false, out _bossArt, out _bossBody);
            _bossScale = 1f;
            _bossArt.color = BossTint(spec);

            if (spec.IsTwinBoss)
            {
                _twinPos = new Vector2(2.6f, .8f);
                SpawnBossActor(spec.TwinBossId, "야누스 · 오메가", _twinPos, false, out _twinArt, out _twinBody);
                _twinArt.color = BossTint(spec);
            }

            _player = Spawn(SelectedCharacter, new Vector2(0f, -2.0f), true);
            _player.IsHuman = true;
            Vector2[] allySpawns = { new Vector2(-3.4f, -1.2f), new Vector2(3.4f, -1.2f), new Vector2(0f, -3.1f) };
            var humanUsed = new HashSet<int> { SelectedCharacter };
            if (_net.Mode == Astella2DNetMode.Host)
                foreach (var p in _net.Peers.Values) humanUsed.Add(Mathf.Clamp(p.CharacterIndex, 0, Astella2DRoster.All.Count - 1));
            var aiCandidates = new List<int>(PartyFor(SelectedCharacter, humanUsed));
            int aiCursor = 0;
            for (int slot = 1; slot < 4; slot++)
            {
                if (_net.Mode == Astella2DNetMode.Host && _net.Peers.TryGetValue(slot, out var peer))
                {
                    int charIdx = Mathf.Clamp(peer.CharacterIndex, 0, Astella2DRoster.All.Count - 1);
                    var human = Spawn(charIdx, allySpawns[slot - 1], false);
                    ConfigureHumanFighter(human);
                }
                else
                {
                    int candidate = aiCursor < aiCandidates.Count ? aiCandidates[aiCursor++] : slot % Astella2DRoster.All.Count;
                    Spawn(candidate, allySpawns[slot - 1], false);
                }
            }
            _selectedParty = 0;
            _aggroIndex = FindInitialTankIndex();
            _cameraFocus = ClampCamera(Vector2.Lerp(_bossPos, _player.Body.position, .55f) + new Vector2(0f, .82f));
            SnapCameraTo(_cameraFocus);
            _prism.SetSkillNames(kit.Basic.Name, kit.Primary.Name, kit.Utility.Name, kit.Ultimate.Name, kit.Counter.Name);
            _menu.SetActive(false); _battleHud.SetActive(true); _outcome.Hide(); _pause.SetActive(false);
            Notice(spec.Title + " · " + spec.Name + " · [F] 정면 카운터 · 보스 후방 백어택 +15%", 4.2f);
            RefreshHud();
        }

        void SpawnBossActor(string bossId, string label, Vector2 pos, bool awakened, out SpriteRenderer art, out Rigidbody2D body)
        {
            var initial = Astella2DRoster.BossFrame(bossId, Vector2.down, false, 0f, awakened);
            var go = new GameObject(label, typeof(Rigidbody2D), typeof(CircleCollider2D));
            go.transform.SetParent(_world, false);
            go.transform.position = pos;
            body = go.GetComponent<Rigidbody2D>();
            body.bodyType = RigidbodyType2D.Kinematic;
            body.interpolation = RigidbodyInterpolation2D.Interpolate;
            go.GetComponent<CircleCollider2D>().radius = .82f;
            art = SpriteObject("Boss Visual", go.transform, initial, SortOrder(pos.y));
            art.transform.localPosition = Vector3.zero;
            art.transform.localScale = Vector3.one;
            MakeShadow(go.transform, awakened ? 2.0f : 1.65f);
            _battleObjects.Add(go);
        }

        int FindInitialTankIndex()
        {
            for (int i = 0; i < _party.Count; i++)
                if (_party[i].Kit.Role == PixelRole.Tank) return i;
            return 0;
        }

        // A balanced 4-player FF14/Lost Ark party: 1 Tank, 1 Healer, 2 DPS (never duplicating any excluded/human class).
        static IEnumerable<int> PartyFor(int selected, ICollection<int> excluded = null)
        {
            var blocked = new HashSet<int> { selected };
            if (excluded != null) foreach (int ex in excluded) blocked.Add(ex);
            var allies = new List<int>();
            PixelRole own = Astella2DRoster.All[selected].Role;
            PixelRole[] wanted = own == PixelRole.Tank ? new[] { PixelRole.Healer, PixelRole.Melee, PixelRole.Ranged }
                : own == PixelRole.Healer ? new[] { PixelRole.Tank, PixelRole.Melee, PixelRole.Caster }
                : new[] { PixelRole.Tank, PixelRole.Healer, own == PixelRole.Melee ? PixelRole.Caster : PixelRole.Melee };
            foreach (var role in wanted)
                for (int i = 0; i < Astella2DRoster.All.Count; i++)
                    if (!blocked.Contains(i) && Astella2DRoster.All[i].Role == role) { allies.Add(i); blocked.Add(i); break; }
            for (int i = 0; allies.Count < 3 && i < Astella2DRoster.All.Count; i++)
                if (!blocked.Contains(i)) { allies.Add(i); blocked.Add(i); }
            return allies;
        }

        Fighter Spawn(int index, Vector2 point, bool player)
        {
            var definition = Astella2DRoster.All[index];
            var kit = KitFor(index);
            float hp = kit.MaxHp * (player ? _mods.Health : 1);
            var go = new GameObject(definition.Name, typeof(Rigidbody2D), typeof(CircleCollider2D)); go.transform.SetParent(_world, false);
            go.transform.position = point;
            var body = go.GetComponent<Rigidbody2D>(); body.gravityScale = 0; body.freezeRotation = true;
            body.interpolation = RigidbodyInterpolation2D.Interpolate; body.collisionDetectionMode = CollisionDetectionMode2D.Continuous;
            body.linearDamping = 20;
            go.GetComponent<CircleCollider2D>().radius = .22f;
            var visual = new GameObject("Pixel Visual").transform; visual.SetParent(go.transform, false);
            var art = SpriteObject("Isometric Sephiria Sprite", visual, Astella2DRoster.Frame(index, Vector2.down, false, 0f), SortOrder(point.y));
            var fighter = new Fighter
            {
                Character = index, Kit = kit, Body = body, Art = art, Visual = visual, Target = point,
                Hp = hp, MaxHp = hp, AttackTimer = .6f + _party.Count * .2f, HealTimer = 4 + _party.Count,
                AnimTime = _party.Count * .17f
            };
            _party.Add(fighter);
            MakeShadow(go.transform, .55f);
            var ring = new Hazard { Shape = Shape.Donut, Radius = player ? .65f : .52f, Inner = player ? .55f : .45f, Name = "Marker" };
            var marker = ShapeView(ring, player ? PlayerRing : RoleColor(kit.Role, .55f), 2, out fighter.Marker);
            _battleMeshes.Add(fighter.Marker);
            marker.transform.SetParent(go.transform, false); marker.transform.localPosition = Vector3.zero; marker.transform.localScale = Vector3.one;
            if (player)
            {
                var aim = AimTriangle(); _battleMeshes.Add(aim.GetComponent<MeshFilter>().sharedMesh);
                aim.transform.SetParent(go.transform, false); _aimMarker = aim.transform;
            }
            return fighter;
        }

        static readonly Color PlayerRing = new Color(.62f, .96f, 1f, .95f);
        static Color RoleColor(PixelRole role, float alpha)
        {
            Color c = role == PixelRole.Tank ? new Color(.55f, .7f, 1f) : role == PixelRole.Healer ? new Color(.45f, 1f, .7f)
                : role == PixelRole.Melee ? new Color(1f, .62f, .45f) : role == PixelRole.Ranged ? new Color(1f, .9f, .45f) : new Color(.85f, .6f, 1f);
            c.a = alpha; return c;
        }

        public void ReturnToMenu()
        {
            Running = Finished = Won = _paused = false; _move = Vector2.zero; _offer = null;
            ClearBattle();
            if (_arenaArt != null) _arenaArt.sprite = LoadArenaSprite(LobbyArenaResource);
            if (_camera != null) _camera.backgroundColor = new Color(.10f, .13f, .20f);
            _cameraFocus = new Vector2(0f, .25f);
            SnapCameraTo(_cameraFocus);
            _menu.SetActive(true); _battleHud.SetActive(false); _outcome.Hide(); _pause.SetActive(false);
            SelectCharacter(SelectedCharacter);
            SelectStage(SelectedStage);
            if (IsNetHost || IsNetClient) ShowLobbyScreen(LobbyScreen.RoomLobby);
            else ShowLobbyScreen(_lobbyScreen == LobbyScreen.Title ? LobbyScreen.Title : LobbyScreen.SoloLobby);
            if (IsNetHost) _hostBroadcastTimer = 1f;
        }

        void ClearBattle()
        {
            ClearActiveGimmicks();
            foreach (var fighter in _party) if (fighter.Body != null) { fighter.Body.simulated = false; fighter.Body.gameObject.SetActive(false); Destroy(fighter.Body.gameObject); }
            _party.Clear(); _player = null; _aimMarker = null;
            _bossArt = null; _bossBody = null; _twinArt = null; _twinBody = null;
            foreach (var hazard in _hazards) ReleaseHazard(hazard);
            _hazards.Clear();
            foreach (var blast in _blasts) ReleaseBlast(blast);
            _blasts.Clear();
            _scheduled.Clear();
            foreach (var effect in _effects) { Destroy(effect.View); Destroy(effect.Mesh); }
            _effects.Clear();
            foreach (var mesh in _battleMeshes) if (mesh != null) Destroy(mesh);
            _battleMeshes.Clear();
            foreach (var go in _battleObjects) if (go != null) Destroy(go);
            _battleObjects.Clear();
            _feedback?.Clear();
            _bossHp = 0; _groggyTime = 0;
            if (_staggerBarRoot != null) _staggerBarRoot.SetActive(false);
            if (_calloutRoot != null) _calloutRoot.SetActive(false);
        }

        void ClearActiveGimmicks()
        {
            ReleaseCounterView();
            ReleaseStaggerView();
            ReleaseStackView();
            ReleaseTowers();
            ReleaseSafeZoneView();
            ReleaseTetherView();
            ReleaseScaleView();
        }

        // ---- Frame loop ----

        void Update()
        {
            float dt = Time.deltaTime;
            PollMultiplayer(dt);
            if (IsNetClient)
            {
                UpdateNetClient(dt);
                return;
            }
            if (!_automation) ReadInput();
            if (Running && !_paused)
            {
                _elapsed += dt; _runTime += dt;
                if (_autopilot) Autopilot();
                TickPlayer(dt);
                if (!Running) { RefreshHud(); BroadcastMultiplayer(dt); return; }
                for (int i = 0; i < _cooldowns.Length; i++) _cooldowns[i] = Mathf.Max(0, _cooldowns[i] - dt);
                if (_player.Hp > 0) _ultimate = Mathf.Min(Astella2DKits.UltimateCost, _ultimate + dt * Astella2DKits.UltimatePerSecond * _mods.UltimateGain);
                UpdateScheduled(dt);
                UpdateHazards(dt);
                if (Running) UpdateGimmicks(dt);
                if (Running) UpdateBlasts(dt);
                if (Running) UpdateBoss(dt);
                if (Running) UpdateParty(dt);
            }
            if (!_paused) { UpdateCamera(dt); UpdateEffects(dt); _feedback.Tick(dt); }
            if (_noticeTime > 0) { _noticeTime -= dt; if (_noticeTime <= 0) _notice = ""; }
            RefreshHud();
            BroadcastMultiplayer(dt);
        }

        void UpdateCamera(float dt)
        {
            if (_camera == null) return;
            Vector2 focusPos = PlayerPosition;
            if (IsNetClient && _net.LocalSlot >= 0 && _net.LocalSlot < _party.Count && _party[_net.LocalSlot].Body != null)
                focusPos = _party[_net.LocalSlot].Body.position;
            Vector2 desired = Running && (_player != null || IsNetClient)
                ? ClampCamera(Vector2.Lerp(_bossPos, focusPos, .55f) + new Vector2(0f, .82f))
                : new Vector2(0f, .25f);
            float blend = 1f - Mathf.Exp(-Mathf.Max(0f, dt) * 7f);
            _cameraFocus = Vector2.Lerp(_cameraFocus, desired, blend);
            SnapCameraTo(_cameraFocus);
        }

        static Vector2 ClampCamera(Vector2 target) =>
            new Vector2(Mathf.Clamp(target.x, -10.0f, 10.0f), Mathf.Clamp(target.y, -5.5f, 5.0f));

        void SnapCameraTo(Vector2 focus)
        {
            float sx = Mathf.Round(focus.x / CameraPixelSnap) * CameraPixelSnap;
            float sy = Mathf.Round(focus.y / CameraPixelSnap) * CameraPixelSnap;
            var home = new Vector3(sx, sy, -20f);
            if (_feedback != null) _feedback.SetCameraHome(home);
            else if (_camera != null) _camera.transform.position = home;
        }

        void ReadInput()
        {
            var keys = Keyboard.current;
            if (keys == null) return;
            if (keys.escapeKey.wasPressedThisFrame && Running) SetPaused(!_paused);
            if (keys.f1Key.wasPressedThisFrame) _help.SetActive(!_help.activeSelf);
            if (!Running || _paused) return;
            if (!Application.isFocused) { _move = Vector2.zero; return; }
            _move = RaidRogue.LocalInputBindings.Movement;
            var mouse = Mouse.current;
            if (mouse != null)
            {
                Vector2 screen = mouse.position.ReadValue();
                Vector3 p = _camera.ScreenToWorldPoint(new Vector3(screen.x, screen.y, 20)); AimAt(p);
                if (mouse.leftButton.isPressed && !(EventSystem.current != null && EventSystem.current.IsPointerOverGameObject())) TryUseSkill(0, true);
            }
            if (keys.jKey.isPressed) TryUseSkill(0, true);
            if (keys.qKey.wasPressedThisFrame) TryUseSkill(1);
            if (keys.eKey.wasPressedThisFrame) TryUseSkill(2);
            if (keys.rKey.wasPressedThisFrame) TryUseSkill(3);
            if (keys.fKey.wasPressedThisFrame) TryUseSkill(5);
            if (RaidRogue.LocalInputBindings.Pressed("Dash") || keys.spaceKey.wasPressedThisFrame) TryUseSkill(4);
        }

        void SetPaused(bool value)
        {
            if (!Running) return;
            _paused = value; _pause.SetActive(value); _move = Vector2.zero;
            _feedback.Play("ui", .6f, 0);
        }

        void FixedUpdate()
        {
            if (IsNetClient) return;
            if (!Running || _paused || _player == null)
            {
                foreach (var fighter in _party) if (fighter.Body != null) fighter.Body.linearVelocity = Vector2.zero;
                return;
            }
            float dt = Time.fixedDeltaTime;
            if (_player.Hp > 0)
            {
                Vector2 raw = _dashTime > 0 ? _dashDirection * Astella2DKits.DashSpeed : _move * Astella2DKits.MoveSpeed;
                Vector2 movement = new Vector2(raw.x, raw.y * IsoYScale);
                if (_dashTime > 0) _dashTime = Mathf.Max(0, _dashTime - dt);
                var clamped = ClampDiamond(_player.Body.position + movement * dt);
                _player.Body.MovePosition(clamped);
                _player.Moving = movement.sqrMagnitude > .01f;
                UpdateVisual(_player, _player.Moving ? movement : _aim, _player.Moving, dt);
            }
            else { _player.Body.linearVelocity = Vector2.zero; _player.Moving = false; UpdateVisual(_player, _player.Facing, false, dt); }
            for (int i = 1; i < _party.Count; i++)
            {
                var fighter = _party[i];
                if (fighter.Hp <= 0) { fighter.Body.linearVelocity = Vector2.zero; fighter.Moving = false; continue; }
                if (fighter.IsHuman)
                {
                    Vector2 raw = fighter.DashTime > 0 ? fighter.DashDir * Astella2DKits.DashSpeed : fighter.MoveInput * Astella2DKits.MoveSpeed;
                    Vector2 movement = new Vector2(raw.x, raw.y * IsoYScale);
                    if (fighter.DashTime > 0) fighter.DashTime = Mathf.Max(0, fighter.DashTime - dt);
                    var clamped = ClampDiamond(fighter.Body.position + movement * dt);
                    fighter.Body.MovePosition(clamped);
                    fighter.Moving = movement.sqrMagnitude > .01f;
                    UpdateVisual(fighter, fighter.Moving ? movement : fighter.AimDir, fighter.Moving, dt);
                }
                else
                {
                    Vector2 direction = fighter.Target - fighter.Body.position;
                    float allySpeed = (_safeZoneActive || _towers.Count > 0 || _stackActive || _scaleActive) ? 4.4f : 3.2f;
                    fighter.Body.MovePosition(Vector2.MoveTowards(fighter.Body.position, fighter.Target, dt * allySpeed));
                    fighter.Moving = direction.sqrMagnitude > .02f;
                    UpdateVisual(fighter, fighter.Moving ? direction : _bossPos - fighter.Body.position, fighter.Moving, dt);
                }
            }
            if (_bossBody != null) _bossBody.MovePosition(_bossPos);
            if (_twinBody != null) _twinBody.MovePosition(_twinPos);
        }

        void UpdateVisual(Fighter fighter, Vector2 direction, bool moving, float dt)
        {
            if (direction.sqrMagnitude > .001f) fighter.Facing = direction.normalized;
            bool down = fighter.Hp <= 0;
            if (!down) fighter.AnimTime += dt;
            fighter.Art.sprite = Astella2DRoster.Frame(fighter.Character, fighter.Facing, moving && !down, fighter.AnimTime);
            fighter.Art.sortingOrder = SortOrder(fighter.Body.position.y);
            fighter.Visual.localPosition = new Vector3(0f, down ? -.04f : 0f, 0f);
            fighter.Visual.localRotation = Quaternion.Euler(0, 0, down ? 80 : 0);
            bool isPlayer = fighter == _player;
            fighter.Art.color = down ? new Color(.43f, .41f, .56f, .55f)
                : fighter.HitTimer > 0 ? new Color(1, .5f, .55f)
                : isPlayer && _dashTime > 0 ? new Color(.55f, .85f, 1)
                : isPlayer && _invulnerable > 0 ? new Color(1, 1, 1, .55f + Mathf.PingPong(Time.time * 6, .45f))
                : isPlayer && _empowerTime > 0 ? new Color(1, .92f, .72f)
                : Color.white;
            int state = down ? 0 : fighter.GuardTime > 0 ? 2 : 1;
            if (state != fighter.MarkerState)
            {
                fighter.MarkerState = state;
                Color ring = state == 0 ? new Color(.5f, .45f, .6f, .25f) : state == 2 ? new Color(.45f, .8f, 1f, 1f) : isPlayer ? PlayerRing : RoleColor(fighter.Kit.Role, .55f);
                SetMeshColor(fighter.Marker, ring);
            }
            if (isPlayer && _aimMarker != null)
            {
                _aimMarker.gameObject.SetActive(!down);
                Vector2 aimGround = IsoGroundDirection(_aim);
                _aimMarker.localPosition = new Vector3(aimGround.x * .82f, aimGround.y * .82f * IsoYScale, 0);
                _aimMarker.localRotation = Quaternion.Euler(0, 0, Mathf.Atan2(aimGround.y * IsoYScale, aimGround.x) * Mathf.Rad2Deg - 90);
            }
        }

        static int SortOrder(float y) => 2000 - Mathf.RoundToInt(y * 100);

        void TickPlayer(float dt)
        {
            _hurtTime = Mathf.Max(0, _hurtTime - dt);
            _invulnerable = Mathf.Max(0, _invulnerable - dt);
            _empowerTime = Mathf.Max(0, _empowerTime - dt);
            foreach (var fighter in _party)
            {
                fighter.GuardTime = Mathf.Max(0, fighter.GuardTime - dt);
                fighter.CounterCooldown = Mathf.Max(0, fighter.CounterCooldown - dt);
            }
            if (_player.Hp > 0 || _downTime <= 0) return;
            _downTime -= dt;
            if (_downTime > 0) return;
            _player.Hp = _player.MaxHp * .5f; _invulnerable = 1.6f;
            Flash(PlayerPosition, .9f, new Color(.6f, 1, .85f, .8f), .45f);
            _feedback.Play("revive");
            Notice("다시 일어났습니다 · 잠시 무적", 1.6f);
        }

        // ---- Player skills (0 Basic, 1 Q, 2 E, 3 R Ultimate, 4 Space Dash, 5 F Counter) ----

        public bool TryUseSkill(int slot) => TryUseSkill(slot, false);

        bool TryUseSkill(int slot, bool quiet)
        {
            if (IsNetClient) { QueueClientSkill(slot); return false; }
            if (!Running || _paused || _player == null || _player.Hp <= 0 || slot < 0 || slot >= _cooldowns.Length || _cooldowns[slot] > 0) return false;
            if (slot == 4)
            {
                _dashDirection = _move.sqrMagnitude > .01f ? _move.normalized : IsoGroundDirection(_aim);
                if (_dashDirection.sqrMagnitude < .01f) _dashDirection = Vector2.down;
                _dashTime = Astella2DKits.DashTime; _cooldowns[4] = _durations[4] = Astella2DKits.DashCooldown * _mods.DashCooldown;
                Flash(PlayerPosition, .45f, new Color(.48f, .80f, 1, .6f));
                _feedback.Play("dash", .8f);
                return true;
            }
            var spec = PlayerKit.Skill(slot);
            if (slot == 3 && _ultimate < Astella2DKits.UltimateCost) { if (!quiet) Notice("공명을 100% 모으면 궁극기를 쓸 수 있습니다", .9f); return false; }
            float bossDist = NearestBossDistance(PlayerPosition, out Vector2 targetBossPos);
            if (spec.NeedsRange && bossDist > spec.Range)
            {
                if (!quiet || _noticeTime <= 0) Notice("사거리가 닿지 않습니다 · 보스에게 더 가까이 이동하세요", .8f);
                return false;
            }
            float cooldown = slot == 3 ? 0 : spec.Cooldown * (slot == 0 ? 1 : _mods.Cooldown);
            _cooldowns[slot] = cooldown;
            if (cooldown > 0) _durations[slot] = cooldown;
            if (spec.Damage > 0) Attacks++;
            _ultimate = slot == 3 ? 0 : Mathf.Min(Astella2DKits.UltimateCost, _ultimate + _mods.UltimateGain *
                (slot == 0 ? Astella2DKits.UltimatePerBasic : slot == 1 ? Astella2DKits.UltimatePerPrimary : 0));
            ApplySkill(spec, slot, targetBossPos);
            return true;
        }

        float NearestBossDistance(Vector2 from, out Vector2 nearestPos)
        {
            float dMain = IsoDistance(from, _bossPos);
            nearestPos = _bossPos;
            if (_twinArt != null)
            {
                float dTwin = IsoDistance(from, _twinPos);
                if (dTwin < dMain) { nearestPos = _twinPos; return dTwin; }
            }
            return dMain;
        }

        void ApplySkill(SkillSpec spec, int slot, Vector2 targetBossPos)
        {
            var kit = PlayerKit;
            if (spec.IsTaunt)
            {
                _aggroIndex = 0;
                _feedback.Number(PlayerPosition + Vector2.up * 1.4f, "도발!", new Color(.65f, .85f, 1f), 26);
            }
            if (spec.IsCounter && _counterTime > 0f)
            {
                TryTriggerCounter(_player, spec.Range + 1.2f);
            }
            if (spec.Damage > 0)
            {
                _aim = (targetBossPos - PlayerPosition).normalized;
                bool isBack = spec.BackAttackBonus && Astella2DCombatRules.IsBackAttack(
                    PlayerPosition.x, PlayerPosition.y, _bossPos.x, _bossPos.y,
                    _bossFacing.x, _bossFacing.y / IsoYScale, 65f, IsoYScale);
                float mult = _mods.Damage * (_empowerTime > 0 ? 1 + _empower : 1)
                    * (isBack ? Astella2DKits.BackAttackMultiplier : 1f)
                    * (_groggyTime > 0 ? Astella2DKits.GroggyDamageMultiplier : 1f);
                float damage = spec.Damage * mult;
                float stagger = spec.Stagger * (1f + (_mods.Damage - 1f) * .5f);
                if (spec.Delay > 0)
                {
                    AddBlast(targetBossPos + UnityEngine.Random.insideUnitCircle * .35f, spec.Delay, damage, stagger, slot == 3 ? 2.6f : 1.7f);
                    Projectile(PlayerPosition + Vector2.up * .7f, targetBossPos + Vector2.up * .7f, Violet, .3f);
                }
                else
                {
                    if (kit.Ranged) Projectile(PlayerPosition + Vector2.up * .7f, targetBossPos + Vector2.up * 1.1f, slot == 3 ? new Color(1, .9f, .6f) : slot == 5 ? CounterCyan : slot == 1 ? new Color(.95f, .75f, 1) : Violet, slot == 0 ? .2f : .26f);
                    else Slash(slot, targetBossPos);
                    if (isBack) BackAttacksLanded++;
                    HitBoss(damage, stagger, slot > 0, false, isBack, targetBossPos);
                }
            }
            if (spec.PartyHeal > 0 || spec.Revive)
            {
                foreach (var fighter in _party)
                {
                    if (fighter.Hp <= 0)
                    {
                        if (!spec.Revive || fighter == _player) continue;
                        fighter.Hp = fighter.MaxHp * Astella2DKits.ReviveHealth; fighter.MarkerState = -1;
                        _feedback.Number(fighter.Body.position + Vector2.up * 1.4f, "소생", new Color(.6f, 1, .8f), 26);
                    }
                    else if (spec.PartyHeal > 0) Heal(fighter, fighter.MaxHp * spec.PartyHeal);
                    Flash(fighter.Body.position, .6f, new Color(.35f, .95f, .73f, .6f));
                }
                _feedback.Play("heal");
            }
            if (spec.SelfHeal > 0) Heal(_player, _player.MaxHp * spec.SelfHeal);
            if (spec.Guard > 0)
            {
                foreach (var fighter in _party)
                {
                    if (fighter.Hp <= 0 || (!spec.GuardParty && fighter != _player)) continue;
                    fighter.Guard = Mathf.Max(fighter.GuardTime > 0 ? fighter.Guard : 0f, spec.Guard);
                    fighter.GuardTime = Mathf.Max(fighter.GuardTime, spec.GuardTime);
                    fighter.MarkerState = -1;
                    Flash(fighter.Body.position, .75f, new Color(.45f, .8f, 1f, .7f), .4f);
                }
                _feedback.Play("guard");
            }
            if (spec.Empower > 0) { _empower = Mathf.Max(_empower, spec.Empower); _empowerTime = Mathf.Max(_empowerTime, spec.EmpowerTime); _feedback.Play("guard", .7f); }
            if (spec.Leap > 0)
            {
                _dashDirection = IsoGroundDirection(PlayerPosition - _bossPos);
                if (_dashDirection.sqrMagnitude < .01f) _dashDirection = Vector2.down;
                _dashTime = spec.Leap / Astella2DKits.DashSpeed;
                _feedback.Play("dash");
            }
            if (slot == 3)
            {
                Flash(targetBossPos + Vector2.up, 2.8f, new Color(.95f, .8f, 1, .45f), .5f);
                Flash(PlayerPosition, 1.2f, new Color(1, .9f, .6f, .5f), .45f);
                _feedback.Shake(.32f, .45f);
                _feedback.Play("ult");
            }
            if (slot >= 1) Notice(spec.Name, 1.2f);
        }

        bool TryTriggerCounter(Fighter actor, float range)
        {
            if (_counterTime <= 0f || actor == null || actor.Hp <= 0) return false;
            Vector2 p = actor.Body.position;
            bool inFront = Astella2DCombatRules.IsInFrontCounterCone(
                p.x, p.y, _bossPos.x, _bossPos.y,
                _counterDir.x, _counterDir.y, range, 75f, IsoYScale);
            if (!inFront) return false;
            ReleaseCounterView();
            _groggyTime = 5.0f;
            _patternTimer = Mathf.Max(_patternTimer, 5.4f);
            CountersLanded++; GimmicksCleared++;
            if (actor == _player) _ultimate = Mathf.Min(Astella2DKits.UltimateCost, _ultimate + Astella2DKits.UltimatePerCounter * _mods.UltimateGain);
            Flash(_bossPos, 3.2f, CounterCyan, .48f);
            _feedback.Number(_bossPos + Vector2.up * 3.0f, "⚔ 카운터!", CounterCyan, 42, 1.1f);
            _feedback.Shake(.30f, .38f);
            _feedback.Play("guard", 1f);
            _feedback.Play("heavy", .9f);
            Notice("⚔ 카운터 성공! 보스가 5초간 그로기 상태에 빠집니다 (받는 피해 +35%)", 3.0f);
            return true;
        }

        void Heal(Fighter fighter, float amount)
        {
            if (fighter.Hp <= 0 || amount <= 0) return;
            float before = fighter.Hp;
            fighter.Hp = Mathf.Min(fighter.MaxHp, fighter.Hp + amount);
            float healed = fighter.Hp - before;
            if (healed >= 1) _feedback.Number(fighter.Body.position + Vector2.up * 1.3f, "+" + Mathf.RoundToInt(healed), new Color(.5f, 1, .7f), fighter == _player ? 28 : 22);
        }

        void HitBoss(float amount, float stagger, bool heavy, bool ally, bool backAttack, Vector2 hitPos)
        {
            if (!Running || amount <= 0) return;
            _bossHp = Mathf.Max(0, _bossHp - amount);
            DamageEvents++;
            if (!ally) _damageDealt += amount;
            if (_bossArt != null) _bossArt.color = new Color(1, .72f, .96f);
            if (_twinArt != null) _twinArt.color = new Color(1, .72f, .96f);
            _bossPunch = Mathf.Max(_bossPunch, heavy ? .055f : ally ? .01f : .022f);
            if (_staggerActive && stagger > 0f)
            {
                _staggerCurrent = Astella2DCombatRules.AddStagger(_staggerCurrent, stagger, _staggerRequired);
                if (_staggerCurrent >= _staggerRequired) CompleteStaggerCheck();
            }
            Vector2 at = hitPos + new Vector2(0, _phase2 ? 3.2f : 2.6f);
            if (ally) _feedback.Number(at, Mathf.RoundToInt(amount).ToString(CultureInfo.InvariantCulture), new Color(.72f, .7f, .9f, .9f), 20, .6f);
            else
            {
                string txt = Mathf.RoundToInt(amount).ToString("N0", CultureInfo.InvariantCulture);
                if (backAttack) txt = "백어택 " + txt;
                Color col = backAttack ? new Color(1f, .92f, .42f) : heavy ? new Color(1, .84f, .48f) : Color.white;
                _feedback.Number(at, txt, col, heavy ? 40 : backAttack ? 32 : 28);
                _feedback.Play(heavy ? "heavy" : "hit", heavy ? 1 : .55f);
                if (heavy) _feedback.Shake(.12f, .18f);
            }
            if (_bossHp <= 0) EndEncounter(true);
        }

        public void ApplyPlayerDamage(float amount)
        {
            if (!Running || _player == null || _player.Hp <= 0 || amount <= 0 || float.IsNaN(amount) || float.IsInfinity(amount)) return;
            if (_dashTime > 0)
            {
                DodgeCount++; Notice("회피!", .7f);
                _feedback.Number(PlayerPosition + Vector2.up * 1.4f, "회피", new Color(.55f, .9f, 1), 28);
                return;
            }
            if (_hurtTime > 0 || _invulnerable > 0) return;
            float dealt = Astella2DDamage.Incoming(amount, PlayerGuard, _mods.DamageTaken);
            _player.Hp = Mathf.Max(0, _player.Hp - dealt); _player.HitTimer = .25f; _hurtTime = .48f; DamageEvents++;
            _damageTaken += dealt; _hitsTaken++;
            Flash(PlayerPosition, .55f, new Color(1, .30f, .43f, .65f));
            _feedback.Number(PlayerPosition + Vector2.up * 1.3f, "-" + Mathf.RoundToInt(dealt), new Color(1, .42f, .5f), 30);
            _feedback.Shake(.18f, .22f);
            _feedback.Play("hurt");
            if (_player.Hp <= 0) PlayerDown();
        }

        void DamageAlly(Fighter fighter, float amount)
        {
            if (fighter == null || fighter == _player || fighter.Hp <= 0 || amount <= 0) return;
            if (fighter.IsHuman)
            {
                if (fighter.DashTime > 0f)
                {
                    _feedback.Number(fighter.Body.position + Vector2.up * 1.4f, "회피", new Color(.55f, .9f, 1), 24);
                    return;
                }
                if (fighter.HurtTime > 0f || fighter.Invulnerable > 0f) return;
                fighter.HurtTime = .45f;
            }
            float dealt = Astella2DDamage.Incoming(amount, fighter.GuardTime > 0 ? fighter.Guard : 0f, fighter.IsHuman ? _mods.DamageTaken : 1f);
            fighter.Hp = Mathf.Max(0, fighter.Hp - dealt); fighter.HitTimer = .3f;
            if (fighter.IsHuman)
                _feedback.Number(fighter.Body.position + Vector2.up * 1.3f, "-" + Mathf.RoundToInt(dealt), new Color(1, .5f, .55f), 24);
            if (fighter.Hp <= 0)
            {
                fighter.MarkerState = -1;
                if (fighter.IsHuman)
                {
                    if (_revivesLeft > 0)
                    {
                        _revivesLeft--; _revivesUsed++; fighter.DownTime = 2.5f;
                        Notice(Astella2DRoster.All[fighter.Character].Name + " 쓰러짐 · 2.5초 뒤 부활 (남은 부활 " + _revivesLeft + "회)", 2.2f);
                    }
                    else if (AllHumanFightersDown())
                    {
                        EndEncounter(false);
                        return;
                    }
                }
                _feedback.Number(fighter.Body.position + Vector2.up * 1.3f, "쓰러짐", new Color(.8f, .7f, .9f), 22);
            }
        }

        bool AllHumanFightersDown()
        {
            for (int i = 0; i < _party.Count; i++)
            {
                var f = _party[i];
                if (!f.IsHuman) continue;
                float downTimer = i == 0 ? _downTime : f.DownTime;
                if (f.Hp > 0f || downTimer > 0f) return false;
            }
            return true;
        }

        void PlayerDown()
        {
            _dashTime = 0; _move = Vector2.zero; _player.MarkerState = -1;
            if (_revivesLeft <= 0)
            {
                if (AllHumanFightersDown()) EndEncounter(false);
                else Notice("쓰러졌습니다 · 남은 멀티 동료가 전투 중입니다 (힐러 소생 가능)", 3.0f);
                return;
            }
            _revivesLeft--; _revivesUsed++; _downTime = 2.5f;
            _feedback.Play("down");
            Notice("쓰러졌습니다 · 2.5초 뒤 부활합니다 (남은 부활 " + _revivesLeft + "회)", 2.5f);
        }

        // ---- Raid Party AI (FF14 / Lost Ark gimmick-aware!) ----

        void UpdateParty(float dt)
        {
            // Keep aggro on a living party member (prefer living Tank).
            if (_aggroIndex < 0 || _aggroIndex >= _party.Count || _party[_aggroIndex].Hp <= 0)
            {
                _aggroIndex = 0;
                for (int i = 0; i < _party.Count; i++)
                    if (_party[i].Hp > 0 && _party[i].Kit.Role == PixelRole.Tank) { _aggroIndex = i; break; }
            }

            // Compute desired side for Stage 5 Scale Balance so AI balances 2:2 against player's side!
            int targetLeftAllies = 0;
            if (_scaleActive)
            {
                int living = 0;
                foreach (var f in _party) if (f.Hp > 0) living++;
                int half = living / 2;
                bool playerOnLeft = _player != null && _player.Hp > 0 && PlayerPosition.x < 0f;
                targetLeftAllies = Mathf.Max(0, half - (playerOnLeft ? 1 : 0));
            }
            int assignedLeft = 0;

            for (int i = 0; i < _party.Count; i++)
            {
                var fighter = _party[i]; fighter.HitTimer = Mathf.Max(0, fighter.HitTimer - dt);
                if (i == 0) continue;
                if (fighter.IsHuman)
                {
                    TickRemoteHuman(fighter, i, dt);
                    if (!Running) return;
                    continue;
                }
                if (fighter.Hp <= 0) { UpdateVisual(fighter, fighter.Facing, false, dt); continue; }
                var kit = fighter.Kit;
                Vector2 target = ComputeAllyRaidTarget(fighter, i, targetLeftAllies, ref assignedLeft);
                fighter.Target = ClampDiamond(target, IsoHalfWidth - .7f, IsoHalfHeight - .35f);

                // AI counter attempt when boss opens Counter window and ally is close to front
                if (_counterTime > 0f && _counterTime < _counterDuration * .55f && fighter.CounterCooldown <= 0f)
                {
                    if (Astella2DCombatRules.IsInFrontCounterCone(fighter.Body.position.x, fighter.Body.position.y,
                        _bossPos.x, _bossPos.y, _counterDir.x, _counterDir.y, kit.Counter.Range + .6f, 75f, IsoYScale))
                    {
                        fighter.CounterCooldown = kit.Counter.Cooldown;
                        TryTriggerCounter(fighter, kit.Counter.Range + .6f);
                    }
                }

                fighter.AttackTimer -= dt; fighter.HealTimer -= dt;
                if (fighter.AttackTimer <= 0)
                {
                    fighter.AttackTimer = kit.AllyInterval;
                    float dmgMult = _mods.AllyDamage * (_groggyTime > 0 ? Astella2DKits.GroggyDamageMultiplier : 1f);
                    float allyStagger = _staggerActive ? (kit.Role == PixelRole.Tank ? 24f : 18f) : 0f;
                    if (kit.Ranged) Projectile(fighter.Body.position + Vector2.up * .6f, _bossPos + Vector2.up, RoleColor(kit.Role, .9f), .24f);
                    else Flash(_bossPos + (fighter.Body.position - _bossPos).normalized * .9f + Vector2.up * .5f, .45f, RoleColor(kit.Role, .6f), .18f);
                    HitBoss(kit.AllyDamage * dmgMult, allyStagger, false, true, false, _bossPos);
                    if (!Running) return;
                }
                if (kit.Role == PixelRole.Healer && fighter.HealTimer <= 0) AllyHeal(fighter);
                if (kit.Role == PixelRole.Tank && fighter.HealTimer <= 0)
                {
                    fighter.HealTimer = 15;
                    foreach (var ally in _party) if (ally.Hp > 0 && ally.GuardTime <= 0) { ally.Guard = .25f; ally.GuardTime = 3.5f; ally.MarkerState = -1; }
                    Notice(Astella2DRoster.All[fighter.Character].Name + " · 수호의 방벽 (3.5초간 피해 25% 감소)", 1.5f);
                }
            }
        }

        Vector2 ComputeAllyRaidTarget(Fighter fighter, int partyIndex, int targetLeftAllies, ref int assignedLeft)
        {
            Vector2 pos = fighter.Body.position;
            // 1. Stage 2 Safe Zone Wipe: sprint immediately into the nearest cyan safe zone!
            if (_safeZoneActive)
            {
                Vector2 s0 = _safeCenters[0], s1 = _safeCenters[1];
                return IsoDistance(pos, s0) <= IsoDistance(pos, s1) ? s0 : s1;
            }
            // 2. Stage 3 / 6 Tower Soak: assign each ally to a distinct golden tower!
            if (_towers.Count > 0)
            {
                int idx = Mathf.Min(partyIndex, _towers.Count - 1);
                return _towers[idx].Center;
            }
            // 3. Stage 5 Scale Balance: balance left vs right halves (2:2)!
            if (_scaleActive)
            {
                bool goLeft = assignedLeft < targetLeftAllies;
                if (goLeft) assignedLeft++;
                return new Vector2(goLeft ? -4.2f : 4.2f, -1.2f + (partyIndex - 1) * .6f);
            }
            // 4. Stage 2 / 4 Tether Break: move away from tethered partner!
            if (_tetherActive && (fighter == _tetherA || fighter == _tetherB))
            {
                Fighter other = fighter == _tetherA ? _tetherB : _tetherA;
                if (other != null && other.Hp > 0)
                {
                    Vector2 away = IsoGroundDirection(pos - other.Body.position);
                    return other.Body.position + new Vector2(away.x * (_tetherBreakDist + 1.4f), away.y * (_tetherBreakDist + 1.4f) * IsoYScale);
                }
            }
            // 5. FF14 Stack Share: converge INTO the golden stack ring!
            if (_stackActive && _stackTarget != null && _stackTarget.Hp > 0)
            {
                return _stackTarget.Body.position + new Vector2((partyIndex - 2) * .35f, -.15f);
            }
            // 6. Standard danger dodge
            if (InDanger(pos, 1.0f, .3f)) return FindSafePoint(pos);
            // 7. Party Spread: keep distance from other party members when personal circles exist
            if (HasSpreadHazard())
            {
                float a = partyIndex * Mathf.PI * .5f + .4f;
                return _bossPos + new Vector2(Mathf.Cos(a) * 5.2f, Mathf.Sin(a) * 5.2f * IsoYScale);
            }
            // 8. Normal FF14/Lost Ark role positioning: Tank in front, Melee behind boss (Back Attack!), Ranged/Healer at flank!
            var kit = fighter.Kit;
            if (kit.Role == PixelRole.Tank)
            {
                Vector2 front = _bossFacing.sqrMagnitude > .01f ? IsoGroundDirection(_bossFacing) : Vector2.down;
                return _bossPos + new Vector2(front.x * 2.2f, front.y * 2.2f * IsoYScale);
            }
            float angle = kit.Role == PixelRole.Melee
                ? Mathf.Atan2(-_bossFacing.y / IsoYScale, -_bossFacing.x) + (partyIndex - 2) * .45f
                : partyIndex * 2.1f + _elapsed * .035f;
            return _bossPos + new Vector2(Mathf.Cos(angle) * kit.AllyDistance, Mathf.Sin(angle) * kit.AllyDistance * IsoYScale);
        }

        bool HasSpreadHazard()
        {
            foreach (var h in _hazards) if (h.FollowTarget != null) return true;
            return false;
        }

        void AllyHeal(Fighter healer)
        {
            Fighter fallen = null, lowest = null;
            for (int i = 1; i < _party.Count; i++) if (_party[i].Hp <= 0) { fallen = _party[i]; break; }
            foreach (var member in _party) if (member.Hp > 0 && (lowest == null || member.Hp / member.MaxHp < lowest.Hp / lowest.MaxHp)) lowest = member;
            if (fallen != null)
            {
                healer.HealTimer = 10;
                fallen.Hp = fallen.MaxHp * Astella2DKits.ReviveHealth; fallen.MarkerState = -1;
                Flash(fallen.Body.position, .8f, new Color(.35f, .95f, .73f, .7f), .4f);
                _feedback.Number(fallen.Body.position + Vector2.up * 1.4f, "소생", new Color(.6f, 1, .8f), 24);
                return;
            }
            healer.HealTimer = 5.2f;
            if (lowest == null || lowest.Hp >= lowest.MaxHp * .97f) return;
            Heal(lowest, lowest.MaxHp * .24f);
            Flash(lowest.Body.position, .6f, new Color(.35f, .95f, .73f, .55f));
        }

        bool InDanger(Vector2 position, float horizon, float radius)
        {
            foreach (var hazard in _hazards) if (hazard.FollowTarget == null && hazard.Time <= horizon && Contains(hazard, position, radius)) return true;
            return false;
        }

        Vector2 FindSafePoint(Vector2 origin)
        {
            Vector2 best = origin; float bestDistance = float.PositiveInfinity;
            for (int step = 1; step <= 14; step++)
            {
                float distance = step * .72f;
                for (int angle = 0; angle < 24; angle++)
                {
                    Vector2 gDir = Rotate(Vector2.right, angle * 15);
                    Vector2 raw = origin + new Vector2(gDir.x * distance, gDir.y * distance * IsoYScale);
                    var candidate = ClampDiamond(raw, IsoHalfWidth - .7f, IsoHalfHeight - .35f);
                    float cost = IsoDistance(candidate, origin);
                    if (cost >= bestDistance || IsoDistance(candidate, _bossPos) < 1.7f) continue;
                    if (!InDanger(candidate, 1.4f, .34f)) { best = candidate; bestDistance = cost; }
                }
                if (!float.IsPositiveInfinity(bestDistance)) break;
            }
            return best;
        }

        // Raid-smart Autopilot for demos & smoke runs (handles all FF14/Lost Ark gimmicks + Counter + Stagger!).
        void Autopilot()
        {
            if (_player == null || _player.Hp <= 0) { _move = Vector2.zero; return; }
            var kit = PlayerKit;
            Vector2 position = PlayerPosition;
            Vector2 target;
            bool urgentGimmick = false;

            if (_safeZoneActive)
            {
                urgentGimmick = true;
                target = IsoDistance(position, _safeCenters[0]) <= IsoDistance(position, _safeCenters[1]) ? _safeCenters[0] : _safeCenters[1];
            }
            else if (_towers.Count > 0)
            {
                urgentGimmick = true;
                target = _towers[0].Center;
            }
            else if (_scaleActive)
            {
                urgentGimmick = true;
                target = new Vector2(-4.2f, -1.6f);
            }
            else if (_tetherActive && (_tetherA == _player || _tetherB == _player))
            {
                urgentGimmick = true;
                Fighter other = _tetherA == _player ? _tetherB : _tetherA;
                Vector2 away = other != null ? IsoGroundDirection(position - other.Body.position) : Vector2.left;
                target = ClampDiamond(position + new Vector2(away.x * 4f, away.y * 4f * IsoYScale), IsoHalfWidth - .8f, IsoHalfHeight - .4f);
            }
            else if (_stackActive && _stackTarget != null && _stackTarget.Hp > 0)
            {
                urgentGimmick = true;
                target = _stackTarget.Body.position;
            }
            else if (_counterTime > 0f && _cooldowns[5] <= 0f)
            {
                urgentGimmick = true;
                target = ClampDiamond(_bossPos + new Vector2(_counterDir.x * 2.4f, _counterDir.y * 2.4f * IsoYScale));
                if (Astella2DCombatRules.IsInFrontCounterCone(position.x, position.y, _bossPos.x, _bossPos.y, _counterDir.x, _counterDir.y, kit.Counter.Range + .6f, 75f, IsoYScale))
                    TryUseSkill(5, true);
            }
            else
            {
                float angle = -Mathf.PI / 2 + Mathf.Sin(_elapsed * .22f) * .7f;
                float distance = Mathf.Min(kit.Basic.Range * .78f, kit.Ranged ? 5.2f : 2.3f);
                target = ClampDiamond(_bossPos + new Vector2(Mathf.Cos(angle) * distance, Mathf.Sin(angle) * distance * IsoYScale), IsoHalfWidth - .7f, IsoHalfHeight - .35f);
            }

            bool danger = !urgentGimmick && InDanger(position, 1.1f, .3f);
            if (danger) target = FindSafePoint(position);
            Vector2 delta = target - position;
            _move = delta.magnitude > .18f ? IsoGroundDirection(delta) : Vector2.zero;
            _aim = (_bossPos - position).normalized;
            if (danger && InDanger(position, .22f, .25f) && _cooldowns[4] <= 0) TryUseSkill(4, true);
            if (danger) return;
            float range = NearestBossDistance(position, out _);
            if (range <= kit.Basic.Range) TryUseSkill(0, true);
            if (range <= kit.Primary.Range || !kit.Primary.NeedsRange) TryUseSkill(1, true);
            if (_staggerActive && range <= kit.Counter.Range) TryUseSkill(5, true);
            bool partyHurt = false; foreach (var m in _party) if (m.Hp <= 0 || m.Hp < m.MaxHp * .65f) partyHurt = true;
            if (kit.Utility.PartyHeal > 0 ? partyHurt : kit.Utility.Leap > 0 ? range < 3.4f : true) TryUseSkill(2, true);
            if (_ultimate >= Astella2DKits.UltimateCost && range <= kit.Ultimate.Range) TryUseSkill(3, true);
        }

        // ---- Boss AI, Phase 2 Transformation (96px -> 128px Hard), & FF14/Lost Ark Raid Patterns ----

        static Color BossTint(EncounterSpec spec) => new Color(spec.TintR, spec.TintG, spec.TintB);

        void UpdateBoss(float dt)
        {
            var spec = Astella2DEncounters.Get(_encounter);
            bool anyGimmick = _counterTime > 0f || _staggerActive || _stackActive || _towers.Count > 0 || _safeZoneActive || _scaleActive;
            bool bossBusy = _hazards.Count > 0 || anyGimmick || _groggyTime > 0f;

            // Groggy recovery timer
            if (_groggyTime > 0f)
            {
                _groggyTime = Mathf.Max(0f, _groggyTime - dt);
                if (_groggyTime <= 0f) Notice(spec.Name + "가 자세를 회복합니다!", 1.4f);
            }

            // Living boss movement toward aggro holder during neutral windows
            bool bossMoving = false;
            Fighter aggro = (_aggroIndex >= 0 && _aggroIndex < _party.Count && _party[_aggroIndex].Hp > 0) ? _party[_aggroIndex] : _player;
            if (!bossBusy && aggro != null && aggro.Hp > 0)
            {
                float distToAggro = IsoDistance(_bossPos, aggro.Body.position);
                if (distToAggro > 2.6f)
                {
                    Vector2 dirG = IsoGroundDirection(aggro.Body.position - _bossPos);
                    float speed = _phase2 ? 2.0f : 1.45f;
                    Vector2 step = new Vector2(dirG.x * speed * dt, dirG.y * speed * IsoYScale * dt);
                    _bossPos = ClampDiamond(_bossPos + step, IsoHalfWidth - 2.6f, IsoHalfHeight - 1.3f);
                    _bossFacing = step.normalized;
                    bossMoving = true;
                }
                else
                {
                    Vector2 toA = aggro.Body.position - _bossPos;
                    if (toA.sqrMagnitude > .01f) _bossFacing = toA.normalized;
                }
                // Gentle tank-buster auto attack on aggro target
                _bossAutoTimer -= dt;
                if (_bossAutoTimer <= 0f && distToAggro <= 3.6f)
                {
                    _bossAutoTimer = _phase2 ? 3.8f : 4.6f;
                    float autoDmg = spec.HazardDamage * .52f;
                    if (aggro == _player) ApplyPlayerDamage(autoDmg);
                    else DamageAlly(aggro, autoDmg);
                    Flash(aggro.Body.position, .75f, new Color(1f, .62f, .42f, .65f), .22f);
                    if (!Running) return;
                }
            }
            else if (_staggerActive || _safeZoneActive || _scaleActive || _towers.Count > 0)
            {
                // Center boss cleanly for major arena gimmicks
                Vector2 home = spec.IsTwinBoss ? new Vector2(-2.6f, .8f) : new Vector2(0f, .7f);
                if ((home - _bossPos).sqrMagnitude > .04f)
                {
                    _bossPos = Vector2.MoveTowards(_bossPos, home, dt * 3.5f);
                    bossMoving = true;
                }
            }

            // Twin Boss (Stage 6 Omega) movement & animation
            bool twinMoving = false;
            if (_twinArt != null)
            {
                Vector2 twinHome = new Vector2(Mathf.Clamp(_bossPos.x + 5.2f, -9f, 9f), _bossPos.y);
                if (!bossBusy && (twinHome - _twinPos).sqrMagnitude > .25f)
                {
                    Vector2 step = Vector2.MoveTowards(_twinPos, twinHome, dt * 2.1f) - _twinPos;
                    _twinPos = ClampDiamond(_twinPos + step, IsoHalfWidth - 2.4f, IsoHalfHeight - 1.2f);
                    if (step.sqrMagnitude > .0001f) _twinFacing = step.normalized;
                    twinMoving = true;
                }
                else if (aggro != null)
                {
                    Vector2 toA = aggro.Body.position - _twinPos;
                    if (toA.sqrMagnitude > .01f) _twinFacing = toA.normalized;
                }
                _twinAnimTime += dt;
                _twinArt.sprite = Astella2DRoster.BossFrame(spec.TwinBossId, _twinFacing, twinMoving || _hazards.Count > 0, _twinAnimTime, _phase2);
                _twinArt.sortingOrder = SortOrder(_twinPos.y);
                _twinArt.color = Color.Lerp(_twinArt.color, BossVisualTint(spec), dt * 10);
            }

            if (_bossArt != null)
            {
                _bossAnimTime += dt;
                _bossArt.sprite = Astella2DRoster.BossFrame(spec.BossId, _bossFacing, bossMoving || (_hazards.Count > 0 && _groggyTime <= 0f), _bossAnimTime, _phase2);
                _bossArt.sortingOrder = SortOrder(_bossPos.y);
                _bossArt.color = Color.Lerp(_bossArt.color, BossVisualTint(spec), dt * 10);
                _bossPunch = Mathf.MoveTowards(_bossPunch, 0, dt * .35f);
                _bossArt.transform.localScale = new Vector3(_bossScale * (1f + _bossPunch), _bossScale * (1f - _bossPunch * .6f), 1f);
            }

            // Phase 2 Awakened Transformation (96px Normal -> 128px Hard Form + Signature Climax Gimmick!)
            if (!_phase2 && _bossHp <= _bossMax * spec.Phase2Threshold && !anyGimmick && _groggyTime <= 0f)
            {
                TriggerPhase2Transformation(spec);
                return;
            }

            if (_groggyTime > 0f || anyGimmick) return;

            _patternTimer -= dt;
            if (_patternTimer > 0) return;
            float cast = (_phase2 ? 1.25f : 1.55f) * spec.CastScale;
            var pattern = Astella2DEncounters.Next(spec, _castIndex++, _lastPattern, _random);
            _lastPattern = pattern;
            float extra = CastPattern(pattern, cast);
            _patternTimer = (_phase2 ? spec.EnragedInterval : spec.Interval) + extra;
            _feedback.Play("cast", .7f);
        }

        Color BossVisualTint(EncounterSpec spec)
        {
            if (_groggyTime > 0f) return new Color(.65f, .78f, 1f);
            if (_counterTime > 0f) return Color.Lerp(CounterCyan, Color.white, Mathf.PingPong(Time.time * 12f, 1f));
            if (_staggerActive) return Color.Lerp(Color.white, StaggerPurple, .25f + Mathf.PingPong(Time.time * 4f, .25f));
            Color rest = BossTint(spec);
            if (_hazards.Count > 0) rest = Color.Lerp(rest, new Color(1f, .82f, .88f), .22f + Mathf.PingPong(Time.time * 3, .16f));
            return rest;
        }

        void TriggerPhase2Transformation(EncounterSpec spec)
        {
            _phase2 = true; _enraged = true;
            foreach (var h in _hazards) ReleaseHazard(h);
            _hazards.Clear();
            _scheduled.Clear();
            if (_bossArt != null)
                _bossArt.sprite = Astella2DRoster.BossFrame(spec.BossId, _bossFacing, false, 0f, awakened: true);
            if (_twinArt != null)
                _twinArt.sprite = Astella2DRoster.BossFrame(spec.TwinBossId, _twinFacing, false, 0f, awakened: true);
            Flash(_bossPos, 4.5f, new Color(.95f, .62f, 1f, .82f), .65f);
            if (_twinArt != null) Flash(_twinPos, 4.5f, new Color(.55f, .88f, 1f, .82f), .65f);
            _feedback.Shake(.35f, .65f);
            _feedback.Play("enrage");
            Notice("페이즈 2 각성 · " + spec.Phase2Name + " 출현!", 3.6f);
            float extra = CastPattern(spec.Phase2Gimmick, 1.45f * spec.CastScale);
            _patternTimer = spec.EnragedInterval + extra + 1.2f;
        }

        // Returns extra seconds the pattern occupies beyond its first cast.
        float CastPattern(BossPattern pattern, float cast)
        {
            var spec = Astella2DEncounters.Get(_encounter);
            Vector2 groundToPlayer = IsoGroundDirection(PlayerPosition - _bossPos);
            _bossFacing = (PlayerPosition - _bossPos).sqrMagnitude > .01f ? (PlayerPosition - _bossPos).normalized : Vector2.down;

            switch (pattern)
            {
                case BossPattern.TargetCircle:
                    AddHazard(Shape.Circle, PlayerPosition, Vector2.up, 1.9f, 0, 0, cast, "낙성 · 표적 원형");
                    if (_twinArt != null)
                        AddHazard(Shape.Line, _twinPos, IsoGroundDirection(PlayerPosition - _twinPos), 12.5f, 0, .55f, cast + .25f, "오메가 창격");
                    return 0;
                case BossPattern.Donut:
                    AddHazard(Shape.Donut, _bossPos, Vector2.up, 9.5f, 3.0f, 0, cast + .4f, "공명 파동 · 안쪽으로");
                    return 0;
                case BossPattern.TripleLine:
                    for (int i = -1; i <= 1; i++) AddHazard(Shape.Line, _bossPos, Rotate(groundToPlayer, i * 35), 13.5f, 0, .62f, cast, "분광 절단 · 직선");
                    return 0;
                case BossPattern.Cone:
                    AddHazard(Shape.Cone, _bossPos, groundToPlayer, 11.0f, 0, 42, cast, "수정 숨결 · 측면으로");
                    return 0;
                case BossPattern.StarFall:
                    float offset = UnityEngine.Random.Range(0f, Mathf.PI * 2);
                    for (int i = 0; i < 6; i++)
                    {
                        float a = i * Mathf.PI * 2 / 6 + offset;
                        Vector2 spot = ClampDiamond(new Vector2(Mathf.Cos(a) * 7.2f, Mathf.Sin(a) * 3.6f), IsoHalfWidth - 1.8f, IsoHalfHeight - .9f);
                        AddHazard(Shape.Circle, spot, Vector2.up, 1.85f, 0, 0, cast + .2f, "별의 잔향 · 안전지대 찾기");
                    }
                    return 0;
                case BossPattern.ChaseCircles:
                    for (int i = 0; i < 3; i++)
                    {
                        float c = cast * .85f;
                        Schedule(i * .6f, () => AddHazard(Shape.Circle, PlayerPosition, Vector2.up, 1.6f, 0, 0, c, "추적 낙성 · 계속 움직이기"));
                    }
                    return 1.2f;
                case BossPattern.RotatingBeams:
                    float start = UnityEngine.Random.Range(0, 90f);
                    for (int i = 0; i < 4; i++) AddHazard(Shape.Line, _bossPos, Rotate(Vector2.right, start + i * 90), 14.0f, 0, .62f, cast, "회전 광선 · 틈으로");
                    Schedule(.75f, () => { for (int i = 0; i < 4; i++) AddHazard(Shape.Line, _bossPos, Rotate(Vector2.right, start + 45 + i * 90), 14.0f, 0, .62f, cast, "회전 광선 · 틈으로"); });
                    return .9f;
                case BossPattern.InOut:
                    AddHazard(Shape.Circle, _bossPos, Vector2.up, 3.8f, 0, 0, cast, "봉쇄 파동 · 밖으로, 그다음 안으로");
                    AddHazard(Shape.Donut, _bossPos, Vector2.up, 10.5f, 3.8f, 0, cast + 1.2f, "봉쇄 파동 · 안으로");
                    return 1.2f;
                case BossPattern.Cross:
                    Vector2 cp = _bossPos;
                    Vector2 d1 = new Vector2(1f, 1f).normalized;
                    Vector2 d2 = new Vector2(1f, -1f).normalized;
                    AddHazard(Shape.Line, cp - new Vector2(d1.x * 15f, d1.y * 15f * IsoYScale), d1, 30f, 0, .72f, cast + .15f, "방패 십자 충격파 · 대각선으로");
                    AddHazard(Shape.Line, cp - new Vector2(d2.x * 15f, d2.y * 15f * IsoYScale), d2, 30f, 0, .72f, cast + .15f, "방패 십자 충격파 · 대각선으로");
                    return 0;

                // ---- FF14 x Lost Ark Signature Raid Mechanics ----
                case BossPattern.HalfCleave:
                    bool leftHalf = _random.Next(2) == 0;
                    Vector2 cleaveDir = leftHalf ? Vector2.left : Vector2.right;
                    string cleaveName = leftHalf ? "좌측 반면 베기 · 오른쪽으로!" : "우측 반면 베기 · 왼쪽으로!";
                    AddHazard(Shape.HalfPlane, _bossPos, cleaveDir, 18f, 0, 0, cast + .55f, cleaveName);
                    if (_phase2)
                    {
                        Vector2 oppDir = -cleaveDir;
                        string oppName = leftHalf ? "연속 우측 반면 베기 · 왼쪽으로!" : "연속 좌측 반면 베기 · 오른쪽으로!";
                        Schedule(cast + .85f, () => AddHazard(Shape.HalfPlane, _bossPos, oppDir, 18f, 0, 0, cast + .35f, oppName));
                        return cast + 1.2f;
                    }
                    return .6f;

                case BossPattern.CounterCharge:
                    StartCounterWindow(groundToPlayer, 2.3f);
                    return 2.6f;

                case BossPattern.StackShare:
                    StartStackShare(3.1f);
                    return 3.3f;

                case BossPattern.PartySpread:
                    foreach (var f in _party)
                    {
                        if (f.Hp <= 0) continue;
                        var h = AddHazard(Shape.Circle, f.Body.position, Vector2.up, 1.7f, 0, 0, cast + .8f, "개인 산개 · 서로 떨어지세요!");
                        h.FollowTarget = f;
                        h.DamageScale = .85f;
                    }
                    Notice("개인 산개 표식 · 파티원과 겹치지 않게 떨어지세요!", 2.4f);
                    return 1.0f;

                case BossPattern.TowerSoak:
                    StartTowerSoak(5.2f);
                    return 5.4f;

                case BossPattern.TetherBreak:
                    StartTetherBreak(4.8f);
                    return 3.0f;

                case BossPattern.SafeZoneWipe:
                    StartSafeZoneWipe(5.4f);
                    return 5.6f;

                case BossPattern.ScaleBalance:
                    StartScaleBalance(5.2f);
                    return 5.4f;

                case BossPattern.StaggerCheck:
                    StartStaggerCheck(spec.StaggerRequired, 8.0f);
                    return 8.2f;

                default:
                    AddHazard(Shape.Circle, PlayerPosition, Vector2.up, 1.9f, 0, 0, cast, "낙성 · 표적 원형");
                    return 0;
            }
        }

        // ---- Signature Gimmick Implementations ----

        void StartCounterWindow(Vector2 groundDir, float duration)
        {
            ReleaseCounterView();
            _counterDir = groundDir.sqrMagnitude > .001f ? groundDir.normalized : Vector2.down;
            _bossFacing = new Vector2(_counterDir.x, _counterDir.y * IsoYScale).normalized;
            _counterTime = _counterDuration = duration;

            _counterView = new GameObject("Counter Window");
            _counterView.transform.SetParent(_world, false);
            _counterView.transform.position = _bossPos;
            var cone = new Hazard { Shape = Shape.Cone, Center = _bossPos, Direction = _counterDir, Radius = 4.4f, Width = 68f, Name = "CounterCone" };
            ShapeView(cone, CounterFill, -36, out _counterConeMesh).transform.SetParent(_counterView.transform, true);
            OutlineView(cone, CounterCyan, -35, .10f, out _counterEdgeMesh).transform.SetParent(_counterView.transform, true);
            var lane = new Hazard { Shape = Shape.Line, Center = _bossPos, Direction = _counterDir, Radius = 13.5f, Width = .9f, Name = "CounterLane" };
            ShapeView(lane, new Color(1f, .35f, .45f, .10f), -42, out _counterLaneMesh).transform.SetParent(_counterView.transform, true);

            _feedback.Play("cast", .9f);
            Notice("⚔ 카운터 기회! 보스 정면 푸른 영역에서 [F] 카운터를 적중시키세요!", duration);
        }

        void ReleaseCounterView()
        {
            _counterTime = 0f;
            if (_counterView != null) Destroy(_counterView); _counterView = null;
            if (_counterConeMesh != null) Destroy(_counterConeMesh); _counterConeMesh = null;
            if (_counterEdgeMesh != null) Destroy(_counterEdgeMesh); _counterEdgeMesh = null;
            if (_counterLaneMesh != null) Destroy(_counterLaneMesh); _counterLaneMesh = null;
        }

        void StartStaggerCheck(float required, float duration)
        {
            ReleaseStaggerView();
            _staggerActive = true;
            _staggerCurrent = 0f;
            _staggerRequired = required;
            _staggerTime = _staggerDuration = duration;

            var ring = new Hazard { Shape = Shape.Donut, Center = _bossPos, Radius = 2.6f, Inner = 2.2f, Name = "StaggerRing" };
            _staggerRingView = ShapeView(ring, StaggerPurple, -34, out _staggerRingMesh);
            Notice("보라 무력화 체크! 제한 시간 내 스킬을 집중해 게이지를 파괴하세요!", duration);
        }

        void CompleteStaggerCheck()
        {
            ReleaseStaggerView();
            _groggyTime = 6.0f;
            _patternTimer = Mathf.Max(_patternTimer, 6.4f);
            StaggersCleared++; GimmicksCleared++;
            Flash(_bossPos, 4.2f, StaggerPurple, .55f);
            _feedback.Number(_bossPos + Vector2.up * 3.2f, "무력화 성공!", StaggerPurple, 44, 1.2f);
            _feedback.Shake(.32f, .45f);
            _feedback.Play("win", .75f);
            Notice("무력화 성공! 보스가 6초간 그로기 상태에 빠집니다 (받는 피해 +35%)", 3.5f);
        }

        void ReleaseStaggerView()
        {
            _staggerActive = false; _staggerTime = 0f;
            if (_staggerRingView != null) Destroy(_staggerRingView); _staggerRingView = null;
            if (_staggerRingMesh != null) Destroy(_staggerRingMesh); _staggerRingMesh = null;
            if (_staggerBarRoot != null) _staggerBarRoot.SetActive(false);
        }

        void StartStackShare(float duration)
        {
            ReleaseStackView();
            _stackTarget = _player != null && _player.Hp > 0 ? _player : null;
            if (_stackTarget == null) return;
            _stackActive = true; _stackTime = _stackDuration = duration; _stackRadius = 2.5f;
            var h = new Hazard { Shape = Shape.Circle, Center = _stackTarget.Body.position, Radius = _stackRadius, Name = "StackShare" };
            _stackView = new GameObject("Stack Share"); _stackView.transform.SetParent(_world, false); _stackView.transform.position = h.Center;
            ShapeView(h, GoldStackFill, -36, out _stackFillMesh).transform.SetParent(_stackView.transform, true);
            OutlineView(h, GoldStackEdge, -35, .10f, out _stackEdgeMesh).transform.SetParent(_stackView.transform, true);
            var prog = ShapeView(h, new Color(1f, .86f, .32f, .28f), -35, out _stackProgressMesh);
            prog.transform.SetParent(_stackView.transform, true);
            _stackProgress = prog.transform; _stackProgress.localScale = Vector3.one;
            Notice("황금 집합 표식(쉐어) · 파티원이 원 안에 모여 피해를 분담하세요!", duration);
        }

        void ReleaseStackView()
        {
            _stackActive = false; _stackTarget = null; _stackTime = 0f;
            if (_stackView != null) Destroy(_stackView); _stackView = null;
            if (_stackFillMesh != null) Destroy(_stackFillMesh); _stackFillMesh = null;
            if (_stackEdgeMesh != null) Destroy(_stackEdgeMesh); _stackEdgeMesh = null;
            if (_stackProgressMesh != null) Destroy(_stackProgressMesh); _stackProgressMesh = null;
            _stackProgress = null;
        }

        void StartTowerSoak(float duration)
        {
            ReleaseTowers();
            int count = 0;
            foreach (var f in _party) if (f.Hp > 0) count++;
            count = Mathf.Clamp(count, 1, 4);
            Vector2[] pads = { new Vector2(-6.4f, 0f), new Vector2(6.4f, 0f), new Vector2(0f, 3.2f), new Vector2(0f, -3.2f) };
            _towerTime = _towerDuration = duration;
            for (int i = 0; i < count; i++)
            {
                var h = new Hazard { Shape = Shape.Circle, Center = pads[i], Radius = 1.85f, Name = "Tower" + i };
                var view = new GameObject("Tower " + i); view.transform.SetParent(_world, false); view.transform.position = pads[i];
                ShapeView(h, GoldStackFill, -36, out var fill).transform.SetParent(view.transform, true);
                OutlineView(h, GoldStackEdge, -35, .10f, out var edge).transform.SetParent(view.transform, true);
                _towers.Add(new Tower { Center = pads[i], Radius = 1.85f, View = view, Fill = fill, Edge = edge });
            }
            Notice("황금 공명판(타워) · 파티원 각자 빛나는 원 안에 들어가 저지하세요!", duration);
        }

        void ReleaseTowers()
        {
            _towerTime = 0f;
            foreach (var t in _towers)
            {
                if (t.View != null) Destroy(t.View);
                if (t.Fill != null) Destroy(t.Fill);
                if (t.Edge != null) Destroy(t.Edge);
            }
            _towers.Clear();
        }

        void StartSafeZoneWipe(float duration)
        {
            ReleaseSafeZoneView();
            _safeZoneActive = true; _safeZoneTime = _safeZoneDuration = duration; _safeZoneRadius = 2.65f;
            _safeCenters[0] = new Vector2(-5.4f, .2f);
            _safeCenters[1] = new Vector2(5.4f, .2f);

            _safeArenaView = new GameObject("Safe Zone Wipe"); _safeArenaView.transform.SetParent(_world, false); _safeArenaView.transform.position = Vector3.zero;
            DiamondQuadView("WipeArenaFill", -15.6f, 15.6f, 15.6f, 7.8f, new Color(.92f, .12f, .28f, .16f), -42, out _safeArenaMesh).transform.SetParent(_safeArenaView.transform, true);
            var prog = DiamondQuadView("WipeArenaProg", -15.6f, 15.6f, 15.6f, 7.8f, new Color(.96f, .12f, .26f, .24f), -41, out _safeArenaProgressMesh);
            prog.transform.SetParent(_safeArenaView.transform, true);
            _safeArenaProgress = prog.transform; _safeArenaProgress.localScale = Vector3.zero;

            for (int i = 0; i < 2; i++)
            {
                var sh = new Hazard { Shape = Shape.Circle, Center = _safeCenters[i], Radius = _safeZoneRadius, Name = "SafeZone" + i };
                var zv = new GameObject("SafeZone " + i); zv.transform.SetParent(_world, false); zv.transform.position = _safeCenters[i];
                ShapeView(sh, SafeCyanFill, -33, out _safeZoneFills[i]).transform.SetParent(zv.transform, true);
                OutlineView(sh, SafeCyanEdge, -32, .11f, out _safeZoneEdges[i]).transform.SetParent(zv.transform, true);
                _safeZoneViews[i] = zv;
            }
            Notice("영원한 박제 정원 · 청록 안전지대 안으로 대피하세요! (생존 시 공격력 +20%)", duration);
        }

        void ReleaseSafeZoneView()
        {
            _safeZoneActive = false; _safeZoneTime = 0f;
            if (_safeArenaView != null) Destroy(_safeArenaView); _safeArenaView = null;
            if (_safeArenaMesh != null) Destroy(_safeArenaMesh); _safeArenaMesh = null;
            if (_safeArenaProgressMesh != null) Destroy(_safeArenaProgressMesh); _safeArenaProgressMesh = null;
            _safeArenaProgress = null;
            for (int i = 0; i < 2; i++)
            {
                if (_safeZoneViews[i] != null) Destroy(_safeZoneViews[i]); _safeZoneViews[i] = null;
                if (_safeZoneFills[i] != null) Destroy(_safeZoneFills[i]); _safeZoneFills[i] = null;
                if (_safeZoneEdges[i] != null) Destroy(_safeZoneEdges[i]); _safeZoneEdges[i] = null;
            }
        }

        void StartTetherBreak(float duration)
        {
            ReleaseTetherView();
            Fighter a = _player != null && _player.Hp > 0 ? _player : null;
            Fighter b = null;
            for (int i = 1; i < _party.Count; i++) if (_party[i].Hp > 0) { b = _party[i]; break; }
            if (a == null || b == null) return;
            _tetherActive = true; _tetherA = a; _tetherB = b;
            _tetherTime = _tetherDuration = duration; _tetherBreakDist = 6.2f;
            _tetherMesh = new Mesh { name = "Tether Beam" };
            _tetherView = MeshObject("Tether View", Vector3.zero, _tetherMesh, 1200);
            UpdateTetherMesh();
            Notice("태엽 덩굴 사슬 연결 · 파트너와 서로 멀어져 사슬을 끊으세요!", duration);
        }

        void UpdateTetherMesh()
        {
            if (!_tetherActive || _tetherA == null || _tetherB == null || _tetherMesh == null) return;
            Vector2 p1 = _tetherA.Body.position + Vector2.up * .45f;
            Vector2 p2 = _tetherB.Body.position + Vector2.up * .45f;
            Vector2 dir = (p2 - p1);
            if (dir.sqrMagnitude < .0001f) dir = Vector2.right;
            Vector2 n = new Vector2(-dir.y, dir.x).normalized * .10f;
            _tetherMesh.Clear();
            _tetherMesh.SetVertices(new List<Vector3> { p1 + n, p1 - n, p2 - n, p2 + n });
            _tetherMesh.SetTriangles(new[] { 0, 1, 2, 0, 2, 3 }, 0);
            float ratio = Mathf.Clamp01(IsoDistance(_tetherA.Body.position, _tetherB.Body.position) / _tetherBreakDist);
            SetMeshColor(_tetherMesh, Color.Lerp(GoldStackEdge, SafeCyanEdge, ratio));
            _tetherMesh.RecalculateBounds();
        }

        void ReleaseTetherView()
        {
            _tetherActive = false; _tetherA = null; _tetherB = null; _tetherTime = 0f;
            if (_tetherView != null) Destroy(_tetherView); _tetherView = null;
            if (_tetherMesh != null) Destroy(_tetherMesh); _tetherMesh = null;
        }

        void StartScaleBalance(float duration)
        {
            ReleaseScaleView();
            _scaleActive = true; _scaleTime = _scaleDuration = duration;
            _scaleView = new GameObject("Scale Balance"); _scaleView.transform.SetParent(_world, false); _scaleView.transform.position = Vector3.zero;
            DiamondQuadView("ScaleLeft", -15.6f, -.45f, 15.6f, 7.8f, new Color(1f, .86f, .35f, .17f), -37, out _scaleLeftMesh).transform.SetParent(_scaleView.transform, true);
            DiamondQuadView("ScaleRight", .45f, 15.6f, 15.6f, 7.8f, new Color(.55f, .85f, 1f, .17f), -37, out _scaleRightMesh).transform.SetParent(_scaleView.transform, true);
            Notice("천칭의 심판 · 좌측과 우측에 같은 인원으로 나눠 서세요! (2 : 2 균형)", duration);
        }

        void ReleaseScaleView()
        {
            _scaleActive = false; _scaleTime = 0f;
            if (_scaleView != null) Destroy(_scaleView); _scaleView = null;
            if (_scaleLeftMesh != null) Destroy(_scaleLeftMesh); _scaleLeftMesh = null;
            if (_scaleRightMesh != null) Destroy(_scaleRightMesh); _scaleRightMesh = null;
        }

        void UpdateGimmicks(float dt)
        {
            var spec = Astella2DEncounters.Get(_encounter);

            // 1. Counter Window
            if (_counterTime > 0f)
            {
                _counterTime -= dt;
                if (_counterView != null) _counterView.transform.position = _bossPos;
                if (_counterTime <= 0f)
                {
                    Vector2 dir = _counterDir;
                    ReleaseCounterView();
                    // Missed counter -> fast dodgeable charge lane!
                    AddHazard(Shape.Line, _bossPos, dir, 13.5f, 0, .95f, .48f, "카운터 실패 · 돌진 회피!");
                    Notice("카운터 시간 종료 · 직선 돌진을 피하세요!", 1.2f);
                }
            }

            // 2. Stagger Check
            if (_staggerActive)
            {
                _staggerTime -= dt;
                if (_staggerRingView != null) _staggerRingView.transform.position = _bossPos;
                if (_staggerTime <= 0f)
                {
                    ReleaseStaggerView();
                    Flash(_bossPos, 10f, new Color(1f, .35f, .52f, .75f), .45f);
                    _feedback.Shake(.35f, .45f); _feedback.Play("impact", .9f);
                    Notice("무력화 실패 · 광역 충격파!", 2.2f);
                    ApplyPlayerDamage(spec.HazardDamage * 1.45f);
                    if (!Running) return;
                    for (int j = 1; j < _party.Count; j++) DamageAlly(_party[j], spec.HazardDamage * 1.15f);
                }
            }

            // 3. Stack Share
            if (_stackActive)
            {
                _stackTime -= dt;
                if (_stackTarget == null || _stackTarget.Hp <= 0) { ReleaseStackView(); }
                else
                {
                    Vector2 center = _stackTarget.Body.position;
                    if (_stackView != null) _stackView.transform.position = center;
                    float ratio = Mathf.Clamp01(_stackTime / _stackDuration);
                    if (_stackProgress != null) _stackProgress.localScale = Vector3.one * ratio;
                    if (_stackTime <= 0f)
                    {
                        var participants = new List<Fighter>();
                        foreach (var f in _party)
                            if (f.Hp > 0 && Astella2DCombatRules.IsoCircle(f.Body.position.x, f.Body.position.y, center.x, center.y, _stackRadius, .35f, IsoYScale))
                                participants.Add(f);
                        float split = Astella2DCombatRules.SplitStackDamage(spec.HazardDamage * 2.3f, participants.Count);
                        ReleaseStackView();
                        Flash(center, _stackRadius, GoldStackEdge, .35f);
                        _feedback.Play("impact", .7f);
                        if (participants.Count >= 2)
                        {
                            GimmicksCleared++;
                            _feedback.Number(center + Vector2.up * 1.8f, participants.Count + "인 분담!", GoldStackEdge, 30);
                        }
                        foreach (var f in participants)
                        {
                            if (f == _player) ApplyPlayerDamage(split);
                            else DamageAlly(f, split * .85f);
                            if (!Running) return;
                        }
                    }
                }
            }

            // 4. Tower Soak
            if (_towers.Count > 0)
            {
                _towerTime -= dt;
                foreach (var t in _towers)
                {
                    bool soakedNow = false;
                    foreach (var f in _party)
                        if (f.Hp > 0 && Astella2DCombatRules.IsoCircle(f.Body.position.x, f.Body.position.y, t.Center.x, t.Center.y, t.Radius, .3f, IsoYScale))
                        { soakedNow = true; break; }
                    if (soakedNow != t.Soaked)
                    {
                        t.Soaked = soakedNow;
                        SetMeshColor(t.Fill, soakedNow ? SoakedGreenFill : GoldStackFill);
                        SetMeshColor(t.Edge, soakedNow ? SoakedGreenEdge : GoldStackEdge);
                    }
                }
                if (_towerTime <= 0f)
                {
                    int missed = 0;
                    foreach (var t in _towers)
                    {
                        Flash(t.Center, t.Radius, t.Soaked ? SoakedGreenEdge : HazardEdge, .35f);
                        if (!t.Soaked) missed++;
                    }
                    ReleaseTowers();
                    if (missed == 0)
                    {
                        GimmicksCleared++;
                        _feedback.Play("guard", .9f);
                        _feedback.Number(_bossPos + Vector2.up * 2.8f, "공명판 저지 성공!", SoakedGreenEdge, 34);
                        Notice("모든 공명판을 저지했습니다!", 2.0f);
                    }
                    else
                    {
                        _feedback.Play("impact", .85f);
                        Notice("빈 공명판 " + missed + "곳 폭발!", 2.0f);
                        ApplyPlayerDamage(spec.HazardDamage * .85f * missed);
                        if (!Running) return;
                        for (int j = 1; j < _party.Count; j++) DamageAlly(_party[j], spec.HazardDamage * .7f * missed);
                    }
                }
            }

            // 5. Safe Zone Wipe
            if (_safeZoneActive)
            {
                _safeZoneTime -= dt;
                float prog = 1f - Mathf.Clamp01(_safeZoneTime / _safeZoneDuration);
                if (_safeArenaProgress != null) _safeArenaProgress.localScale = Vector3.one * prog;
                if (_safeZoneTime <= 0f)
                {
                    Vector2 s0 = _safeCenters[0], s1 = _safeCenters[1];
                    float r = _safeZoneRadius;
                    ReleaseSafeZoneView();
                    Flash(Vector2.zero, 13f, new Color(1f, .38f, .52f, .55f), .45f);
                    _feedback.Shake(.35f, .45f); _feedback.Play("impact", .9f);
                    bool playerSafe = _player != null && _player.Hp > 0 && (
                        Astella2DCombatRules.IsoCircle(PlayerPosition.x, PlayerPosition.y, s0.x, s0.y, r, .3f, IsoYScale) ||
                        Astella2DCombatRules.IsoCircle(PlayerPosition.x, PlayerPosition.y, s1.x, s1.y, r, .3f, IsoYScale));
                    if (playerSafe)
                    {
                        GimmicksCleared++;
                        _empower = Mathf.Max(_empower, .20f); _empowerTime = Mathf.Max(_empowerTime, 12f);
                        _feedback.Number(PlayerPosition + Vector2.up * 1.8f, "안전지대 생존! 공격 +20%", SafeCyanEdge, 30);
                        Notice("안전지대 생존 성공 · 12초간 공격력 +20%!", 2.5f);
                    }
                    else
                    {
                        Notice("안전지대 이탈 · 큰 피해!", 2.0f);
                        ApplyPlayerDamage(spec.HazardDamage * 2.1f);
                        if (!Running) return;
                    }
                    for (int j = 1; j < _party.Count; j++)
                    {
                        var f = _party[j];
                        if (f.Hp <= 0) continue;
                        bool safe = Astella2DCombatRules.IsoCircle(f.Body.position.x, f.Body.position.y, s0.x, s0.y, r, .3f, IsoYScale) ||
                            Astella2DCombatRules.IsoCircle(f.Body.position.x, f.Body.position.y, s1.x, s1.y, r, .3f, IsoYScale);
                        if (!safe) DamageAlly(f, spec.HazardDamage * 1.4f);
                    }
                }
            }

            // 6. Tether Break
            if (_tetherActive)
            {
                _tetherTime -= dt;
                if (_tetherA == null || _tetherB == null || _tetherA.Hp <= 0 || _tetherB.Hp <= 0)
                {
                    ReleaseTetherView();
                }
                else if (Astella2DCombatRules.IsTetherBroken(_tetherA.Body.position.x, _tetherA.Body.position.y,
                    _tetherB.Body.position.x, _tetherB.Body.position.y, _tetherBreakDist, IsoYScale))
                {
                    Vector2 mid = (_tetherA.Body.position + _tetherB.Body.position) * .5f;
                    ReleaseTetherView();
                    GimmicksCleared++;
                    Flash(mid, 1.8f, SafeCyanEdge, .35f);
                    _feedback.Play("guard", .85f);
                    _feedback.Number(mid + Vector2.up * 1.4f, "사슬 절단!", SafeCyanEdge, 30);
                    Notice("태엽 덩굴 사슬을 끊었습니다!", 1.8f);
                }
                else
                {
                    UpdateTetherMesh();
                    if (_tetherTime <= 0f)
                    {
                        Fighter a = _tetherA, b = _tetherB;
                        ReleaseTetherView();
                        _feedback.Play("impact", .75f);
                        Notice("사슬 절단 실패 · 덩굴 폭발!", 1.8f);
                        if (a == _player || b == _player) ApplyPlayerDamage(spec.HazardDamage * 1.1f);
                        if (!Running) return;
                        if (a != _player) DamageAlly(a, spec.HazardDamage * .9f);
                        if (b != _player) DamageAlly(b, spec.HazardDamage * .9f);
                    }
                }
            }

            // 7. Scale Balance (Stage 5 Justitia)
            if (_scaleActive)
            {
                _scaleTime -= dt;
                CountScaleSides(out int leftCount, out int rightCount, out int centerCount);
                bool balanced = Astella2DCombatRules.EvaluateScaleBalance(leftCount, rightCount, centerCount);
                SetMeshColor(_scaleLeftMesh, balanced ? new Color(.30f, .95f, .55f, .18f) : new Color(1f, .86f, .35f, .16f));
                SetMeshColor(_scaleRightMesh, balanced ? new Color(.30f, .95f, .55f, .18f) : new Color(.55f, .85f, 1f, .16f));
                if (_scaleTime <= 0f)
                {
                    ReleaseScaleView();
                    if (balanced)
                    {
                        GimmicksCleared++;
                        Flash(Vector2.zero, 5f, SoakedGreenEdge, .45f);
                        _feedback.Play("guard", .9f);
                        _feedback.Number(_bossPos + Vector2.up * 2.8f, "천칭 균형 (" + leftCount + ":" + rightCount + ")!", SoakedGreenEdge, 34);
                        Notice("천칭의 심판 통과 · 피해 무효!", 2.2f);
                    }
                    else
                    {
                        Flash(Vector2.zero, 9f, HazardEdge, .45f);
                        _feedback.Play("impact", .9f);
                        Notice("천칭 불균형 (좌 " + leftCount + " : 우 " + rightCount + ") · 심판 피해!", 2.2f);
                        ApplyPlayerDamage(spec.HazardDamage * 1.35f);
                        if (!Running) return;
                        for (int j = 1; j < _party.Count; j++) DamageAlly(_party[j], spec.HazardDamage * 1.1f);
                    }
                }
            }
        }

        void CountScaleSides(out int left, out int right, out int center)
        {
            left = right = center = 0;
            foreach (var f in _party)
            {
                if (f.Hp <= 0) continue;
                float x = f.Body.position.x;
                if (x < -.55f) left++;
                else if (x > .55f) right++;
                else center++;
            }
        }

        void Schedule(float delay, Action run)
        {
            if (delay <= 0) run(); else _scheduled.Add(new Scheduled { Time = delay, Run = run });
        }

        void UpdateScheduled(float dt)
        {
            for (int i = _scheduled.Count - 1; i >= 0; i--)
            {
                var item = _scheduled[i]; item.Time -= dt;
                if (item.Time > 0) continue;
                _scheduled.RemoveAt(i); item.Run();
                if (!Running) return;
            }
        }

        static Vector2 Rotate(Vector2 value, float degrees) { float a = degrees * Mathf.Deg2Rad; return new Vector2(value.x * Mathf.Cos(a) - value.y * Mathf.Sin(a), value.x * Mathf.Sin(a) + value.y * Mathf.Cos(a)); }

        Hazard AddHazard(Shape shape, Vector2 center, Vector2 direction, float radius, float inner, float width, float cast, string name)
        {
            if (direction.sqrMagnitude < .001f) direction = Vector2.down;
            var hazard = new Hazard { Shape = shape, Center = center, Direction = direction.normalized, Radius = radius, Inner = inner, Width = width, Time = cast, Duration = cast, Name = name };
            hazard.View = new GameObject("Telegraph " + name); hazard.View.transform.SetParent(_world, false); hazard.View.transform.position = center;
            ShapeView(hazard, HazardFill, -40, out hazard.Fill).transform.SetParent(hazard.View.transform, true);
            var edge = OutlineView(hazard, HazardEdge, -38, .08f, out hazard.Edge); edge.transform.SetParent(hazard.View.transform, true);
            if (shape != Shape.Donut && shape != Shape.HalfPlane)
            {
                var progress = ShapeView(hazard, HazardProgress, -39, out hazard.ProgressMesh);
                progress.transform.SetParent(hazard.View.transform, true);
                hazard.Progress = progress.transform; hazard.Progress.localScale = Vector3.zero;
            }
            _hazards.Add(hazard);
            return hazard;
        }

        bool Contains(Hazard h, Vector2 p, float actor)
        {
            switch (h.Shape)
            {
                case Shape.Circle: return Astella2DCombatRules.IsoCircle(p.x, p.y, h.Center.x, h.Center.y, h.Radius, actor, IsoYScale);
                case Shape.Donut: return Astella2DCombatRules.IsoDonut(p.x, p.y, h.Center.x, h.Center.y, h.Inner, h.Radius, actor, IsoYScale);
                case Shape.Line:
                    var end = h.Center + new Vector2(h.Direction.x * h.Radius, h.Direction.y * h.Radius * IsoYScale);
                    return Astella2DCombatRules.IsoLine(p.x, p.y, h.Center.x, h.Center.y, end.x, end.y, h.Width, actor, IsoYScale);
                case Shape.HalfPlane:
                    return Astella2DCombatRules.IsoHalfPlane(p.x, p.y, h.Center.x, h.Center.y, h.Direction.x, h.Direction.y, actor, IsoYScale);
                default: return Astella2DCombatRules.IsoCone(p.x, p.y, h.Center.x, h.Center.y, h.Direction.x, h.Direction.y, h.Radius, h.Width, actor, IsoYScale);
            }
        }

        void UpdateHazards(float dt)
        {
            var spec = Astella2DEncounters.Get(_encounter);
            for (int i = _hazards.Count - 1; i >= 0; i--)
            {
                if (i >= _hazards.Count) continue;
                var hazard = _hazards[i]; hazard.Time -= dt;
                if (hazard.FollowTarget != null && hazard.FollowTarget.Hp > 0 && hazard.Time > .45f)
                {
                    hazard.Center = hazard.FollowTarget.Body.position;
                    if (hazard.View != null) hazard.View.transform.position = hazard.Center;
                }
                float progress = 1 - Mathf.Clamp01(hazard.Time / hazard.Duration);
                if (hazard.Progress != null) hazard.Progress.localScale = Vector3.one * progress;
                else SetMeshColor(hazard.Fill, new Color(.96f, .21f, .36f, Mathf.Lerp(.12f, .44f, progress)));
                bool flash = hazard.Time < .24f && Mathf.Repeat(Time.time * 18, 1) < .5f;
                SetMeshColor(hazard.Edge, flash ? new Color(1, .95f, .97f, 1) : HazardEdge);
                if (hazard.Time > 0) continue;
                float dmg = spec.HazardDamage * hazard.DamageScale;
                if (Contains(hazard, PlayerPosition, .22f)) ApplyPlayerDamage(dmg);
                if (!Running) return;
                for (int j = 1; j < _party.Count; j++)
                {
                    var fighter = _party[j];
                    if (fighter.Hp <= 0 || !Contains(hazard, fighter.Body.position, .22f)) continue;
                    DamageAlly(fighter, dmg * .82f);
                }
                var view = ShapeView(hazard, new Color(1, .62f, .80f, .55f), -30, out var impactMesh);
                _effects.Add(new Effect { View = view, Mesh = impactMesh, Life = .2f, Total = .2f, Grow = .03f, From = view.transform.position, To = view.transform.position });
                _feedback.Shake(hazard.Radius > 5 ? .2f : .1f, .2f);
                _feedback.Play("impact", .55f);
                _bossPunch = Mathf.Max(_bossPunch, .03f);
                ReleaseHazard(hazard); _hazards.RemoveAt(i);
            }
        }

        void AddBlast(Vector2 position, float delay, float damage, float stagger, float radius)
        {
            var shape = new Hazard { Shape = Shape.Circle, Radius = radius, Center = position, Name = "Friendly Blast" };
            var blast = new Blast { Position = position, Time = delay, Total = delay, Damage = damage, Stagger = stagger, Radius = radius };
            blast.View = new GameObject("Friendly Blast"); blast.View.transform.SetParent(_world, false); blast.View.transform.position = position;
            ShapeView(shape, new Color(.62f, .45f, 1f, .2f), -35, out blast.Fill).transform.SetParent(blast.View.transform, true);
            OutlineView(shape, new Color(.8f, .65f, 1f, .9f), -34, .06f, out blast.Edge).transform.SetParent(blast.View.transform, true);
            _blasts.Add(blast);
        }

        void UpdateBlasts(float dt)
        {
            for (int i = _blasts.Count - 1; i >= 0; i--)
            {
                if (i >= _blasts.Count) continue;
                var blast = _blasts[i]; blast.Time -= dt;
                blast.View.transform.localScale = Vector3.one * (1 + Mathf.Sin(Time.time * 20) * .03f);
                if (blast.Time > 0) continue;
                _blasts.RemoveAt(i);
                Flash(blast.Position, blast.Radius, new Color(.85f, .6f, 1f, .8f), .35f);
                ReleaseBlast(blast);
                HitBoss(blast.Damage, blast.Stagger, true, false, false, blast.Position);
                _feedback.Shake(.2f, .25f);
                if (!Running) return;
            }
        }

        void ReleaseBlast(Blast blast)
        {
            if (blast.View != null) Destroy(blast.View);
            if (blast.Fill != null) Destroy(blast.Fill);
            if (blast.Edge != null) Destroy(blast.Edge);
        }

        // ---- Outcome ----

        void EndEncounter(bool won)
        {
            Running = false; Finished = true; Won = won; _move = Vector2.zero; _dashTime = 0;
            ClearActiveGimmicks();
            foreach (var fighter in _party) { fighter.Body.linearVelocity = Vector2.zero; fighter.Body.simulated = false; }
            foreach (var hazard in _hazards) ReleaseHazard(hazard); _hazards.Clear();
            foreach (var blast in _blasts) ReleaseBlast(blast); _blasts.Clear();
            _scheduled.Clear();
            _battleHud.SetActive(false);
            _feedback.Clear();
            _feedback.Play(won ? "win" : "lose", .9f, 0);
            var spec = Astella2DEncounters.Get(_encounter);
            if (won && !_singleStageMode && _encounter < Astella2DEncounters.Count - 1)
            {
                _offer = Astella2DBlessings.Draw(_random, 3);
                _outcome.ShowReward(spec.Name + " 토벌 완료", "전투 시간 " + Clock(_elapsed) + " · 카운터 " + CountersLanded + " · 무력화 " + StaggersCleared + " · 다음 레이드 전술 축복을 선택하세요.", _offer);
                return;
            }
            _offer = null;
            string summary = (won ? (_singleStageMode ? spec.Title + " 레이드를 제압했습니다!" : "Part 1 여섯 보스 레이드를 모두 정복했습니다!") : spec.Title + "에서 쓰러졌습니다. 장판과 카운터·기믹 신호를 읽으세요.") +
                "\n" + Clock(_runTime) + " · 준 피해 " + Mathf.RoundToInt(_damageDealt).ToString("N0", CultureInfo.InvariantCulture) +
                " · 카운터 " + CountersLanded + " · 무력화 " + StaggersCleared + " · 백어택 " + BackAttacksLanded + " · 기믹 " + GimmicksCleared;
            _outcome.ShowResult(won, summary);
        }

        void ChooseReward(int reward)
        {
            if (!Finished || !Won || _offer == null || _encounter >= Astella2DEncounters.Count - 1 || reward < 0 || reward >= _offer.Length) return;
            var blessing = _offer[reward];
            _mods.Apply(blessing.Id);
            _offer = null;
            _feedback.Play("ui", .8f, 0);
            _encounter++; StartEncounter();
            Notice(Astella2DEncounters.Get(_encounter).Title + " · 축복 「" + blessing.Name + "」 적용", 3.5f);
        }

        static string Clock(float seconds)
        {
            int total = Mathf.Max(0, Mathf.FloorToInt(seconds));
            return (total / 60) + ":" + (total % 60).ToString("00", CultureInfo.InvariantCulture);
        }

        void Notice(string value, float duration) { _notice = value; _noticeTime = duration; }

        // ---- Meshes and effects ----

        static Sprite NewSprite(Texture2D texture, Vector2 pivot, float ppu) => Sprite.Create(texture, new Rect(0, 0, texture.width, texture.height), pivot, ppu, 0, SpriteMeshType.FullRect);
        SpriteRenderer SpriteObject(string name, Transform parent, Sprite sprite, int order)
        {
            var go = new GameObject(name, typeof(SpriteRenderer));
            go.transform.SetParent(parent, false);
            var art = go.GetComponent<SpriteRenderer>();
            art.sprite = sprite;
            art.sortingOrder = order;
            return art;
        }

        GameObject MeshObject(string name, Vector3 position, Mesh mesh, int order)
        {
            var go = new GameObject(name, typeof(MeshFilter), typeof(MeshRenderer)); go.transform.SetParent(_world, false); go.transform.position = position;
            go.GetComponent<MeshFilter>().sharedMesh = mesh;
            var renderer = go.GetComponent<MeshRenderer>();
            renderer.sharedMaterial = _shapeMaterial;
            renderer.sortingOrder = order;
            return go;
        }

        GameObject DiamondQuadView(string name, float minX, float maxX, float halfW, float halfH, Color color, int order, out Mesh mesh)
        {
            // Builds a clipped 2:1 isometric diamond polygon between X in [minX, maxX] so arena-wide
            // gimmicks (Safe Zone Wipe, Justitia Left/Right Scales) stay flush inside the stone parapet!
            var xs = new List<float> { minX };
            if (minX < 0f && maxX > 0f) xs.Add(0f);
            xs.Add(maxX);
            var verts = new List<Vector3>();
            var tris = new List<int>();
            for (int i = 0; i < xs.Count; i++)
            {
                float x = Mathf.Clamp(xs[i], -halfW, halfW);
                float ySpan = halfH * Mathf.Max(0f, 1f - Mathf.Abs(x) / halfW);
                verts.Add(new Vector3(x, -ySpan, 0f));
                verts.Add(new Vector3(x, ySpan, 0f));
                if (i == 0) continue;
                int p = (i - 1) * 2, c = i * 2;
                tris.AddRange(new[] { p, p + 1, c + 1, p, c + 1, c });
            }
            mesh = new Mesh { name = "2D Diamond " + name };
            mesh.SetVertices(verts); mesh.SetTriangles(tris, 0); SetMeshColor(mesh, color); mesh.RecalculateBounds();
            return MeshObject(name, Vector3.zero, mesh, order);
        }

        GameObject ShapeView(Hazard h, Color color, int order, out Mesh mesh, bool isoProject = true)
        {
            var vertices = new List<Vector3>(); var triangles = new List<int>();
            Action<Vector2, float, float, float, float> ring = (center, inner, outer, start, sweep) =>
            {
                int offset = vertices.Count, count = Mathf.Max(2, Mathf.CeilToInt(Mathf.Abs(sweep) / 5));
                for (int i = 0; i <= count; i++)
                {
                    var dir = new Vector2(Mathf.Cos((start + sweep * i / count) * Mathf.Deg2Rad), Mathf.Sin((start + sweep * i / count) * Mathf.Deg2Rad));
                    vertices.Add(center + dir * inner); vertices.Add(center + dir * outer);
                    if (i == count) continue;
                    int n = offset + i * 2; triangles.AddRange(new[] { n, n + 1, n + 3, n, n + 3, n + 2 });
                }
            };
            if (h.Shape == Shape.Circle || h.Shape == Shape.Donut) ring(Vector2.zero, h.Inner, h.Radius, 0, 360);
            else if (h.Shape == Shape.Cone) ring(Vector2.zero, h.Inner, h.Radius, Mathf.Atan2(h.Direction.y, h.Direction.x) * Mathf.Rad2Deg - h.Width, h.Width * 2);
            else if (h.Shape == Shape.HalfPlane)
            {
                // Semi-disk in ground space representing a 180-degree FF14 Half-Room Cleave!
                ring(Vector2.zero, 0f, h.Radius, Mathf.Atan2(h.Direction.y, h.Direction.x) * Mathf.Rad2Deg - 90f, 180f);
            }
            else
            {
                var normal = new Vector2(-h.Direction.y, h.Direction.x) * h.Width; var end = h.Direction * h.Radius;
                vertices.AddRange(new Vector3[] { normal, -normal, end - normal, end + normal }); triangles.AddRange(new[] { 0, 1, 2, 0, 2, 3 });
                float angle = Mathf.Atan2(h.Direction.y, h.Direction.x) * Mathf.Rad2Deg;
                ring(Vector2.zero, 0, h.Width, angle + 90, 180); ring(end, 0, h.Width, angle - 90, 180);
            }
            if (isoProject)
                for (int i = 0; i < vertices.Count; i++) vertices[i] = new Vector3(vertices[i].x, vertices[i].y * IsoYScale, vertices[i].z);
            mesh = new Mesh { name = "2D " + h.Shape }; mesh.SetVertices(vertices); mesh.SetTriangles(triangles, 0); SetMeshColor(mesh, color); mesh.RecalculateBounds();
            return MeshObject("Shape " + h.Name, h.Center, mesh, order);
        }

        GameObject OutlineView(Hazard h, Color color, int order, float thickness, out Mesh mesh, bool isoProject = true)
        {
            var loops = new List<List<Vector2>>();
            Func<Vector2, float, float, float, int, List<Vector2>> arc = (center, radius, start, sweep, steps) =>
            {
                var points = new List<Vector2>();
                for (int i = 0; i <= steps; i++)
                {
                    float a = (start + sweep * i / steps) * Mathf.Deg2Rad;
                    points.Add(center + new Vector2(Mathf.Cos(a), Mathf.Sin(a)) * radius);
                }
                return points;
            };
            float heading = Mathf.Atan2(h.Direction.y, h.Direction.x) * Mathf.Rad2Deg;
            if (h.Shape == Shape.Circle || h.Shape == Shape.Donut)
            {
                var outer = arc(Vector2.zero, h.Radius, 0, 360, 72); outer.RemoveAt(outer.Count - 1); loops.Add(outer);
                if (h.Shape == Shape.Donut && h.Inner > .05f) { var inner = arc(Vector2.zero, h.Inner, 0, 360, 60); inner.RemoveAt(inner.Count - 1); loops.Add(inner); }
            }
            else if (h.Shape == Shape.Cone)
            {
                var points = new List<Vector2> { Vector2.zero };
                points.AddRange(arc(Vector2.zero, h.Radius, heading - h.Width, h.Width * 2, Mathf.Max(6, Mathf.CeilToInt(h.Width * 2 / 4))));
                loops.Add(points);
            }
            else if (h.Shape == Shape.HalfPlane)
            {
                var points = arc(Vector2.zero, h.Radius, heading - 90f, 180f, 36);
                loops.Add(points);
            }
            else
            {
                var end = h.Direction * h.Radius;
                var points = arc(Vector2.zero, h.Width, heading + 90, 180, 12);
                points.AddRange(arc(end, h.Width, heading - 90, 180, 12));
                loops.Add(points);
            }
            if (isoProject)
                foreach (var loop in loops)
                    for (int i = 0; i < loop.Count; i++) loop[i] = new Vector2(loop[i].x, loop[i].y * IsoYScale);
            var vertices = new List<Vector3>(); var triangles = new List<int>();
            foreach (var loop in loops)
            {
                int n = loop.Count, offset = vertices.Count;
                for (int i = 0; i < n; i++)
                {
                    Vector2 prev = loop[(i - 1 + n) % n], here = loop[i], next = loop[(i + 1) % n];
                    Vector2 a = (here - prev).normalized, b = (next - here).normalized;
                    Vector2 na = new Vector2(-a.y, a.x), nb = new Vector2(-b.y, b.x);
                    Vector2 normal = (na + nb).sqrMagnitude > .0001f ? (na + nb).normalized : nb;
                    float miter = thickness * .5f / Mathf.Max(.35f, Vector2.Dot(normal, nb));
                    vertices.Add(here + normal * miter); vertices.Add(here - normal * miter);
                    int j = offset + i * 2, k = offset + ((i + 1) % n) * 2;
                    triangles.AddRange(new[] { j, j + 1, k + 1, j, k + 1, k });
                }
            }
            mesh = new Mesh { name = "2D Outline " + h.Shape }; mesh.SetVertices(vertices); mesh.SetTriangles(triangles, 0); SetMeshColor(mesh, color); mesh.RecalculateBounds();
            return MeshObject("Edge " + h.Name, h.Center, mesh, order);
        }

        GameObject AimTriangle()
        {
            var mesh = new Mesh { name = "2D Aim" };
            mesh.SetVertices(new List<Vector3> { new Vector3(0, .13f), new Vector3(-.1f, -.05f), new Vector3(.1f, -.05f) });
            mesh.SetTriangles(new[] { 0, 2, 1 }, 0); SetMeshColor(mesh, PlayerRing); mesh.RecalculateBounds();
            return MeshObject("Aim Marker", Vector3.zero, mesh, 3);
        }

        static void SetMeshColor(Mesh mesh, Color color)
        {
            if (mesh == null) return;
            var colors = new Color[mesh.vertexCount]; for (int i = 0; i < colors.Length; i++) colors[i] = color; mesh.colors = colors;
        }

        void ReleaseHazard(Hazard hazard)
        {
            if (hazard.View != null) Destroy(hazard.View);
            if (hazard.Fill != null) Destroy(hazard.Fill);
            if (hazard.Edge != null) Destroy(hazard.Edge);
            if (hazard.ProgressMesh != null) Destroy(hazard.ProgressMesh);
        }

        void MakeShadow(Transform parent, float radius)
        {
            var h = new Hazard { Shape = Shape.Circle, Radius = radius, Name = "Shadow" };
            var go = ShapeView(h, new Color(.015f, .01f, .04f, .35f), 0, out var mesh); _battleMeshes.Add(mesh);
            go.transform.SetParent(parent, false); go.transform.localPosition = Vector3.zero; go.transform.localScale = Vector3.one;
        }

        void Flash(Vector2 position, float radius, Color color, float life = .25f)
        {
            var h = new Hazard { Shape = Shape.Donut, Radius = radius, Inner = radius * .72f, Center = position, Name = "Resonance" };
            var go = ShapeView(h, color, 450, out var mesh);
            _effects.Add(new Effect { View = go, Mesh = mesh, Life = life, Total = life, Grow = .35f, From = position, To = position });
        }

        void Slash(int slot, Vector2 targetPos)
        {
            Vector2 from = (PlayerPosition - targetPos).normalized;
            float radius = slot == 0 ? 1.15f : 1.55f;
            var h = new Hazard { Shape = Shape.Cone, Radius = radius, Inner = radius * .8f, Width = slot == 0 ? 50 : 70, Direction = Rotate(from, UnityEngine.Random.Range(-25f, 25f)), Center = targetPos + Vector2.up * 1.3f, Name = "Slash" };
            Color col = slot == 5 ? CounterCyan : slot == 0 ? new Color(.95f, .9f, 1f, .82f) : new Color(1f, .82f, .5f, .92f);
            var go = ShapeView(h, col, 2500, out var mesh, false);
            _effects.Add(new Effect { View = go, Mesh = mesh, Life = .16f, Total = .16f, Grow = .25f, From = go.transform.position, To = go.transform.position });
        }

        void Projectile(Vector2 from, Vector2 to, Color color, float life)
        {
            var h = new Hazard { Shape = Shape.Circle, Radius = .12f, Center = from, Name = "Bolt" };
            var go = ShapeView(h, color, 2450, out var mesh, false);
            _effects.Add(new Effect { View = go, Mesh = mesh, Life = life, Total = life, From = from, To = to, Flying = true });
        }

        void UpdateEffects(float dt)
        {
            for (int i = _effects.Count - 1; i >= 0; i--)
            {
                var effect = _effects[i]; effect.Life -= dt;
                if (effect.Life <= 0) { Destroy(effect.View); Destroy(effect.Mesh); _effects.RemoveAt(i); continue; }
                float progress = 1 - effect.Life / effect.Total;
                if (effect.Flying) effect.View.transform.position = Vector3.Lerp(effect.From, effect.To, progress);
                else effect.View.transform.localScale = Vector3.one * (1 + progress * effect.Grow);
            }
        }

        // ---- Raid Lobby & Combat HUD ----

        RectTransform Panel(Transform parent, string name, Vector2 size, Vector2 anchor, Vector2 position, Color color)
        {
            var go = new GameObject(name, typeof(RectTransform), typeof(Image)); go.transform.SetParent(parent, false);
            var rect = (RectTransform)go.transform; rect.anchorMin = rect.anchorMax = anchor; rect.pivot = anchor; rect.sizeDelta = size; rect.anchoredPosition = position;
            var image = go.GetComponent<Image>(); image.color = color; image.raycastTarget = false; return rect;
        }
        Text Label(Transform parent, string text, Vector2 size, Vector2 anchor, Vector2 position, int fontSize = 23, bool title = false)
        {
            var go = new GameObject("Text", typeof(RectTransform), typeof(Text)); go.transform.SetParent(parent, false);
            var rect = (RectTransform)go.transform; rect.anchorMin = rect.anchorMax = anchor; rect.pivot = anchor; rect.sizeDelta = size; rect.anchoredPosition = position;
            var label = go.GetComponent<Text>(); label.font = title ? _titleFont : _font; label.fontSize = fontSize; label.text = text; label.color = Silver;
            label.alignment = TextAnchor.MiddleLeft; label.raycastTarget = false;
            var outline = go.AddComponent<Outline>(); outline.effectColor = new Color(.01f, .01f, .04f, .9f); outline.effectDistance = new Vector2(1.1f, -1.1f); return label;
        }
        Button Button(Transform parent, string text, Vector2 size, Vector2 anchor, Vector2 position, Action action, int fontSize = 23)
        {
            var rect = Panel(parent, text, size, anchor, position, new Color(.14f, .13f, .24f, .94f));
            var image = rect.GetComponent<Image>(); image.raycastTarget = true;
            var button = rect.gameObject.AddComponent<Button>(); button.targetGraphic = image;
            var colors = button.colors; colors.normalColor = Color.white; colors.highlightedColor = new Color(1.22f, 1.13f, 1.4f); colors.selectedColor = new Color(1.15f, 1.08f, 1.3f); button.colors = colors;
            button.onClick.AddListener(() => action());
            var label = Label(rect, text, size - new Vector2(18, 0), new Vector2(.5f, .5f), Vector2.zero, fontSize, true); label.alignment = TextAnchor.MiddleCenter;
            return button;
        }

        void CreateHud()
        {
            if (EventSystem.current == null) { var events = new GameObject("2D EventSystem", typeof(EventSystem), typeof(InputSystemUIInputModule)); events.transform.SetParent(transform, false); }
            var canvasGo = new GameObject("Astella 2D UI", typeof(Canvas), typeof(CanvasScaler), typeof(GraphicRaycaster)); canvasGo.transform.SetParent(transform, false);
            canvasGo.GetComponent<Canvas>().renderMode = RenderMode.ScreenSpaceOverlay;
            var scaler = canvasGo.GetComponent<CanvasScaler>(); scaler.uiScaleMode = CanvasScaler.ScaleMode.ScaleWithScreenSize; scaler.referenceResolution = new Vector2(1920, 1080); scaler.matchWidthOrHeight = .5f;
            var ui = (RectTransform)new GameObject("Reference Layout", typeof(RectTransform)).transform; ui.SetParent(canvasGo.transform, false); ui.anchorMin = ui.anchorMax = new Vector2(.5f, .5f); ui.sizeDelta = new Vector2(1920, 1080);

            // ---- Lobby Menu Root (Title -> Mode Select -> Solo Lobby / 4P Room Lobby) ----
            _menu = Panel(ui, "Character Selection", new Vector2(1920, 1080), new Vector2(.5f, .5f), Vector2.zero, new Color(.025f, .03f, .075f, .84f)).gameObject;
            var topLeft = new Vector2(0, 1);

            // Solo Lobby Page (opened from Mode Select -> 혼자하기)
            _soloPage = Panel(_menu.transform, "Solo Lobby Page", new Vector2(1920, 1080), new Vector2(.5f, .5f), Vector2.zero, Color.clear).gameObject;
            Label(_soloPage.transform, "ASTELLA · 혼자하기", new Vector2(900, 72), topLeft, new Vector2(90, -36), 50, true);
            Label(_soloPage.transform, "AI 동료 3명과 함께 도전 · 테스트 기본 Stage 1부터 시작", new Vector2(900, 34), topLeft, new Vector2(94, -108), 20).color = new Color(.78f, .84f, .96f);
            Button(_soloPage.transform, "← 모드 선택", new Vector2(184, 48), new Vector2(1, 1), new Vector2(-94, -46), () => { _feedback?.Play("ui", .6f, 0); ShowLobbyScreen(LobbyScreen.ModeSelect); }, 18);

            Label(_soloPage.transform, "1. 출전 직업 선택 (13종 고유 스킬셋)", new Vector2(780, 34), topLeft, new Vector2(94, -158), 20, true);
            for (int i = 0; i < Astella2DRoster.All.Count; i++)
            {
                int index = i; var character = Astella2DRoster.All[i];
                var button = Button(_soloPage.transform, "", new Vector2(215, 96), topLeft, new Vector2(94 + i % 4 * 224, -200 - i / 4 * 106), () => { SelectCharacter(index); _feedback.Play("ui", .6f, 0); });
                var art = Panel(button.transform, "Portrait", new Vector2(74, 82), topLeft, new Vector2(6, -7), Color.white).GetComponent<Image>(); art.sprite = Astella2DRoster.Frame(i, Vector2.down); art.preserveAspect = true;
                var emblem = Panel(button.transform, "Class Emblem", new Vector2(28, 28), new Vector2(1, 1), new Vector2(-6, -6), Color.white).GetComponent<Image>(); emblem.sprite = Astella2DRoster.ClassIcon(i); emblem.preserveAspect = true;
                Label(button.transform, character.Name, new Vector2(118, 38), topLeft, new Vector2(82, -16), 16, true);
                Label(button.transform, KitFor(i).RoleName, new Vector2(120, 26), topLeft, new Vector2(84, -54), 14).color = RoleColor(character.Role, 1);
                _characterButtons.Add(button);
            }

            // Right top: Selected character detail + 5-skill raid kit
            _selectedPortrait = Panel(_soloPage.transform, "Selected Portrait", new Vector2(150, 165), topLeft, new Vector2(1040, -160), Color.white).GetComponent<Image>(); _selectedPortrait.preserveAspect = true;
            _selectionText = Label(_soloPage.transform, "", new Vector2(620, 155), topLeft, new Vector2(1206, -164), 23, true);
            _kitText = Label(_soloPage.transform, "", new Vector2(780, 240), topLeft, new Vector2(1040, -338), 18);
            _kitText.alignment = TextAnchor.UpperLeft; _kitText.lineSpacing = 1.12f;

            // Right bottom: Current Stage Info Box right ABOVE the Game Start button
            Panel(_soloPage.transform, "Solo Stage Info Box", new Vector2(786, 178), topLeft, new Vector2(1040, -600), new Color(.07f, .09f, .17f, .96f));
            Label(_soloPage.transform, "현재 스테이지 (테스트 기본: Stage 1)", new Vector2(520, 30), topLeft, new Vector2(1060, -610), 17, true).color = new Color(.65f, .92f, 1f);
            Button(_soloPage.transform, "<", new Vector2(50, 34), topLeft, new Vector2(1706, -608), () => { SelectStage((SelectedStage + Astella2DEncounters.Count - 1) % Astella2DEncounters.Count); _feedback?.Play("ui", .6f, 0); }, 18);
            Button(_soloPage.transform, ">", new Vector2(50, 34), topLeft, new Vector2(1764, -608), () => { SelectStage((SelectedStage + 1) % Astella2DEncounters.Count); _feedback?.Play("ui", .6f, 0); }, 18);
            _selectedBossPortrait = Panel(_soloPage.transform, "Boss Preview", new Vector2(112, 112), topLeft, new Vector2(1060, -650), Color.white).GetComponent<Image>(); _selectedBossPortrait.preserveAspect = true;
            _stageDetailText = Label(_soloPage.transform, "", new Vector2(620, 118), topLeft, new Vector2(1188, -650), 18);
            _stageDetailText.alignment = TextAnchor.UpperLeft; _stageDetailText.lineSpacing = 1.15f;

            _startExpeditionBtn = Button(_soloPage.transform, "게임 스타트", new Vector2(786, 76), topLeft, new Vector2(1040, -798), () => { if (!IsNetClient) BeginFromStage(SelectedCharacter, SelectedStage); }, 28);
            Label(_soloPage.transform, "현재 선택된 스테이지부터 시작합니다 (격파 시 다음 스테이지로 계속 진행)", new Vector2(786, 32), topLeft, new Vector2(1040, -884), 16).color = new Color(.78f, .86f, .96f);
            Label(_soloPage.transform, "WASD 이동 · LMB/J 기본 · Q 주력 · E 지원 · F ⚔ 정면 카운터 · R 궁극기 · SPACE 무적 대시 · 백어택 +15%", new Vector2(1700, 36), topLeft, new Vector2(94, -996), 17).color = new Color(.70f, .76f, .90f);

            // Title Page, Mode Select Page (혼자하기 / 방만들기), & 4-Player Room Lobby Page
            CreateLobbyFlowPages(_menu.transform, topLeft);

            // ---- Combat HUD ----
            _battleHud = new GameObject("Combat HUD", typeof(RectTransform)); _battleHud.transform.SetParent(canvasGo.transform, false);
            _battleHud.transform.SetAsFirstSibling();
            var hudRect = (RectTransform)_battleHud.transform; hudRect.anchorMin = Vector2.zero; hudRect.anchorMax = Vector2.one; hudRect.offsetMin = hudRect.offsetMax = Vector2.zero;
            var numbers = (RectTransform)new GameObject("Combat Numbers", typeof(RectTransform)).transform; numbers.SetParent(hudRect, false);
            numbers.anchorMin = Vector2.zero; numbers.anchorMax = Vector2.one; numbers.offsetMin = numbers.offsetMax = Vector2.zero;
            _feedback = new Astella2DFeedback(numbers, _camera, _titleFont);
            if (prismHudPrefab == null) throw new InvalidOperationException("Assign the 2D Prism HUD with Astella > 2D > Create Scene.");
            _prism = Instantiate(prismHudPrefab, hudRect, false);
            _prism.Initialize(slot => TryUseSkill(slot), member => _selectedParty = member);
            _prism.Show(true);

            // Purple Stagger Gauge Bar (compact, sits cleanly under the boss cast bar without hiding boss face)
            var staggerRect = Panel(_battleHud.transform, "Stagger Gauge", new Vector2(460, 28), new Vector2(.5f, 1), new Vector2(0, -134), new Color(.08f, .05f, .14f, .92f));
            _staggerBarRoot = staggerRect.gameObject;
            var fillRect = Panel(staggerRect, "Fill", new Vector2(452, 20), new Vector2(0, .5f), new Vector2(4, 0), StaggerPurple);
            _staggerBarFill = fillRect.GetComponent<Image>();
            _staggerBarFill.type = Image.Type.Filled; _staggerBarFill.fillMethod = Image.FillMethod.Horizontal;
            _staggerBarText = Label(staggerRect, "무력화 0%", new Vector2(452, 24), new Vector2(.5f, .5f), Vector2.zero, 16, true);
            _staggerBarText.alignment = TextAnchor.MiddleCenter;
            _staggerBarRoot.SetActive(false);

            // Raid Gimmick Callout Banner (compact pill right below cast bar, leaves full view of boss head & wings)
            var calloutRect = Panel(_battleHud.transform, "Raid Callout", new Vector2(660, 34), new Vector2(.5f, 1), new Vector2(0, -134), new Color(.05f, .07f, .15f, .86f));
            _calloutRoot = calloutRect.gameObject;
            _calloutText = Label(calloutRect, "", new Vector2(640, 32), new Vector2(.5f, .5f), Vector2.zero, 18, true);
            _calloutText.alignment = TextAnchor.MiddleCenter;
            _calloutRoot.SetActive(false);

            _noticeText = Label(_battleHud.transform, "", new Vector2(1260, 46), new Vector2(.5f, 0), new Vector2(0, 236), 23);
            _noticeText.alignment = TextAnchor.MiddleCenter;
            _statusText = Label(_battleHud.transform, "", new Vector2(540, 96), new Vector2(0, 1), new Vector2(34, -330), 18);
            _statusText.alignment = TextAnchor.UpperLeft;
            Button(_battleHud.transform, "ESC  메뉴", new Vector2(150, 43), Vector2.one, new Vector2(-30, -25), () => SetPaused(true), 19);
            _outcome = Astella2DPrismMenu.CreateOutcome(ui, ChooseReward, () => { if (IsNetClient) return; if (_singleStageMode) BeginStage(SelectedCharacter, SelectedStage); else BeginRun(SelectedCharacter); }, () => { if (IsNetClient) StopMultiplayer(); else ReturnToMenu(); });
            _pause = Panel(ui, "Paused", new Vector2(600, 440), new Vector2(.5f, .5f), Vector2.zero, Ink).gameObject;
            Label(_pause.transform, "잠시 쉬어가기", new Vector2(500, 90), new Vector2(.5f, 1), new Vector2(0, -30), 36, true).alignment = TextAnchor.MiddleCenter;
            Button(_pause.transform, "계속", new Vector2(400, 65), new Vector2(.5f, .5f), new Vector2(0, 35), () => SetPaused(false));
            Button(_pause.transform, "다시 도전", new Vector2(400, 65), new Vector2(.5f, .5f), new Vector2(0, -45), () => { if (IsNetClient) return; if (_singleStageMode) BeginStage(SelectedCharacter, SelectedStage); else BeginRun(SelectedCharacter); });
            Button(_pause.transform, "레이드 로비", new Vector2(400, 65), new Vector2(.5f, .5f), new Vector2(0, -125), () => { if (IsNetClient) StopMultiplayer(); else ReturnToMenu(); });
            _help = Panel(ui, "Controls Help", new Vector2(640, 290), Vector2.one, new Vector2(-30, -145), Ink).gameObject;
            Label(_help.transform, "WASD 이동 · 마우스 조준 · LMB/J 기본 공격\nQ 직업 주력기 · E 직업 지원기 · F ⚔ 정면 카운터 · R 궁극기\nSPACE 무적 대시 · ESC 메뉴 · F1 닫기\n[푸른 카운터] 보스 정면에서 F 적중 → 5초 그로기(+35% 피해)\n[보라 무력화] 스킬 집중 · [황금 쉐어/타워/천칭] 파티 협동 · [청록] 안전지대", new Vector2(610, 270), new Vector2(.5f, .5f), Vector2.zero, 19); _help.SetActive(false);
            Astella2DPrismMenu.Apply(_menu, _pause);
        }

        void SelectCharacter(int index)
        {
            int clamped = Mathf.Clamp(index, 0, Astella2DRoster.All.Count - 1);
            if (IsCharacterTakenByOtherPlayer(clamped)) return;
            ForceSelectCharacter(clamped);
        }

        void ForceSelectCharacter(int index)
        {
            SelectedCharacter = Mathf.Clamp(index, 0, Astella2DRoster.All.Count - 1);
            var value = Astella2DRoster.All[SelectedCharacter];
            var kit = KitFor(SelectedCharacter);
            _selectionText.text = value.Name + "  (" + kit.WeaponTag + ")\n" + kit.RoleName + " · 체력 " + kit.MaxHp + " · " + (kit.Ranged ? "원거리" : "근거리") + "\n" + kit.Summary;
            _kitText.text =
                "LMB/J  " + kit.Basic.Name + " · " + kit.Basic.Description + "\n" +
                "Q  " + kit.Primary.Name + " · " + kit.Primary.Description + "\n" +
                "E  " + kit.Utility.Name + " · " + kit.Utility.Description + "\n" +
                "F  " + kit.Counter.Name + " · " + kit.Counter.Description + "\n" +
                "R  " + kit.Ultimate.Name + " · " + kit.Ultimate.Description;
            _selectedPortrait.sprite = Astella2DRoster.Frame(SelectedCharacter, Vector2.down);
            for (int i = 0; i < _characterButtons.Count; i++) Astella2DPrismMenu.SetSelected(_characterButtons[i], i == SelectedCharacter);
            OnLocalLobbySelectionChanged();
        }

        void SelectStage(int stageIndex)
        {
            SelectedStage = Mathf.Clamp(stageIndex, 0, Astella2DEncounters.Count - 1);
            var spec = Astella2DEncounters.Get(SelectedStage);
            if (_selectedBossPortrait != null)
                _selectedBossPortrait.sprite = Astella2DRoster.BossFrame(spec.BossId, Vector2.down, false, 0f, false);
            if (_stageDetailText != null)
                _stageDetailText.text = spec.Title + " · " + spec.Name + "\n체력 " + Mathf.RoundToInt(spec.BossHp).ToString("N0", CultureInfo.InvariantCulture) +
                    " · 페이즈 2: " + spec.Phase2Name + "\n" + spec.Summary;
            for (int i = 0; i < _stageButtons.Count; i++) Astella2DPrismMenu.SetSelected(_stageButtons[i], i == SelectedStage);
            if (!Running && _arenaArt != null && _lobbyScreen == LobbyScreen.SoloLobby)
            {
                _arenaArt.sprite = LoadArenaSprite(spec.ArenaResource);
                if (_camera != null) _camera.backgroundColor = StageBackground(SelectedStage);
            }
            if (!IsNetClient) OnLocalLobbySelectionChanged();
        }

        void RefreshHud()
        {
            if (_player == null || !_battleHud.activeSelf) return;
            var spec = Astella2DEncounters.Get(_encounter);
            Hazard cast = null;
            foreach (var hazard in _hazards) if (cast == null || hazard.Time < cast.Time) cast = hazard;

            string castName = cast?.Name;
            float castRem = cast?.Time ?? 0f, castDur = cast?.Duration ?? 0f;
            if (_counterTime > 0f) { castName = "⚔ 카운터 기회 · 정면에서 [F]!"; castRem = _counterTime; castDur = _counterDuration; }
            else if (_staggerActive) { castName = "보라 무력화 체크 · 스킬 집중!"; castRem = _staggerTime; castDur = _staggerDuration; }
            else if (_safeZoneActive) { castName = "영원한 박제 정원 · 청록 안전지대!"; castRem = _safeZoneTime; castDur = _safeZoneDuration; }
            else if (_towers.Count > 0) { castName = "황금 공명판 · 각자 밟아 저지!"; castRem = _towerTime; castDur = _towerDuration; }
            else if (_scaleActive) { castName = "천칭의 심판 · 좌·우 균형 맞추기!"; castRem = _scaleTime; castDur = _scaleDuration; }
            else if (_stackActive) { castName = "황금 집합(쉐어) · 함께 모여 분담!"; castRem = _stackTime; castDur = _stackDuration; }

            string bossTitle = _groggyTime > 0f ? (_phase2 ? spec.Phase2Name : spec.Name) + " · 그로기 (+35% 피해)"
                : _phase2 ? spec.Phase2Name : spec.Name;
            _prism.UpdateBoss(_bossHp, _bossMax, _encounter + 1, bossTitle, castName, castRem, castDur);
            _prism.UpdatePlayer(_player.Hp, _player.MaxHp, _ultimate, _cooldowns[4], _durations[4]);
            _prism.UpdateSkills(_cooldowns, _durations, _ultimate, Running && !_paused && _player.Hp > 0);

            if (_staggerBarRoot != null)
            {
                _staggerBarRoot.SetActive(_staggerActive);
                if (_staggerActive)
                {
                    float frac = StaggerProgress;
                    _staggerBarFill.fillAmount = frac;
                    _staggerBarText.text = "보라 무력화 " + Mathf.RoundToInt(frac * 100) + "% · 남은 시간 " + _staggerTime.ToString("0.0", CultureInfo.InvariantCulture) + "초";
                }
            }

            if (_calloutRoot != null)
            {
                string callout = "";
                Color callColor = Silver;
                if (_counterTime > 0f) { callout = "⚔ 카운터 기회! 보스 정면에서 [F] 적중 (" + _counterTime.ToString("0.0", CultureInfo.InvariantCulture) + "s)"; callColor = CounterCyan; }
                else if (_safeZoneActive) { callout = "청록 안전지대 안으로 대피! (" + _safeZoneTime.ToString("0.0", CultureInfo.InvariantCulture) + "s)"; callColor = SafeCyanEdge; }
                else if (_towers.Count > 0)
                {
                    int soaked = 0; foreach (var t in _towers) if (t.Soaked) soaked++;
                    callout = "황금 공명판 밟기 " + soaked + " / " + _towers.Count + " (" + _towerTime.ToString("0.0", CultureInfo.InvariantCulture) + "s)";
                    callColor = soaked == _towers.Count ? SoakedGreenEdge : GoldStackEdge;
                }
                else if (_scaleActive)
                {
                    CountScaleSides(out int l, out int r, out int c);
                    bool ok = Astella2DCombatRules.EvaluateScaleBalance(l, r, c);
                    callout = "천칭의 심판 · 좌 " + l + " : 우 " + r + (ok ? " · 균형 완료!" : " · 인원을 맞추세요!") + " (" + _scaleTime.ToString("0.0", CultureInfo.InvariantCulture) + "s)";
                    callColor = ok ? SoakedGreenEdge : GoldStackEdge;
                }
                else if (_stackActive) { callout = "황금 집합(쉐어) · 원 안으로 모이세요! (" + _stackTime.ToString("0.0", CultureInfo.InvariantCulture) + "s)"; callColor = GoldStackEdge; }
                else if (_tetherActive) { callout = "태엽 사슬 연결 · 서로 멀어져 끊으세요! (" + _tetherTime.ToString("0.0", CultureInfo.InvariantCulture) + "s)"; callColor = GoldStackEdge; }
                else if (_groggyTime > 0f) { callout = "보스 그로기! 모든 화력 집중 · 받는 피해 +35% (" + _groggyTime.ToString("0.0", CultureInfo.InvariantCulture) + "s)"; callColor = new Color(.75f, .95f, 1f); }
                bool showCall = !string.IsNullOrEmpty(callout);
                _calloutRoot.SetActive(showCall);
                if (showCall) { _calloutText.text = callout; _calloutText.color = callColor; }
            }

            if (_noticeText.text != _notice) _noticeText.text = _notice;
            string aggroName = (_aggroIndex >= 0 && _aggroIndex < _party.Count) ? Astella2DRoster.All[_party[_aggroIndex].Character].Name : "-";
            string status = spec.Title + " · 부활 " + _revivesLeft + "회 · 어그로: " + aggroName + "\n카운터 " + CountersLanded + " · 무력화 " + StaggersCleared + " · 백어택 " + BackAttacksLanded;
            if (_player.Hp <= 0 && _downTime > 0) status += "\n부활까지 " + _downTime.ToString("0.0", CultureInfo.InvariantCulture) + "초";
            if (_player.GuardTime > 0) status += " · 보호 " + Mathf.RoundToInt(_player.Guard * 100) + "%";
            if (_empowerTime > 0) status += " · 공증 +" + Mathf.RoundToInt(_empower * 100) + "%";
            if (_statusText.text != status) _statusText.text = status;

            for (int i = 0; i < 4; i++)
            {
                var fighter = i < _party.Count ? _party[i] : null;
                if (fighter == null) { _prism.UpdateParty(i, "", 0, 0, null, false); _prism.UpdatePartyExtras(i, 0f, false); continue; }
                var character = Astella2DRoster.All[fighter.Character];
                string partyName = (IsNetHost && i == 0) ? ("★ " + character.Name)
                    : (IsNetHost && fighter.IsHuman) ? (character.Name + " (P" + (i + 1) + ")")
                    : character.Name;
                _prism.UpdateParty(i, partyName, fighter.Hp, fighter.MaxHp, Astella2DRoster.ClassIcon(fighter.Character), i == _selectedParty);
                _prism.UpdatePartyExtras(i, fighter.GuardTime > 0 ? fighter.Guard : 0f, fighter.Hp > 0 && i == _aggroIndex);
            }
        }

        // ---- Player smoke run: --astella2d-smoke=<dir> [--astella2d-character=N] ----

        static string CommandLine(string prefix)
        {
            foreach (string value in Environment.GetCommandLineArgs())
                if (value.StartsWith(prefix, StringComparison.Ordinal)) return value.Substring(prefix.Length);
            return null;
        }

        [Serializable]
        sealed class SmokeReport
        {
            public string utc, character, graphics, screenshot, result;
            public int encounter, attacks, damageEvents, dodges, counters, staggers, backAttacks, gimmicks, revivesUsed, frames, screenWidth, screenHeight;
            public float seconds, bossHealthRatio, playerHealth, averageFrameMs, worstFrameMs, damageDealt;
            public bool finished, won;
        }

        IEnumerator SmokeRun(string directory)
        {
            directory = Path.GetFullPath(directory);
            Directory.CreateDirectory(directory);
            int character = int.TryParse(CommandLine("--astella2d-character="), NumberStyles.Integer, CultureInfo.InvariantCulture, out int parsed) ? parsed : 7;
            yield return null;
            BeginRun(character);
            SetAutopilot(true);
            float seconds = 0, worst = 0; int frames = 0;
            while (seconds < 45 && !(Finished && !RewardOffered))
            {
                if (RewardOffered) ChooseReward(0);
                yield return null;
                seconds += Time.unscaledDeltaTime; frames++;
                if (seconds > 2) worst = Mathf.Max(worst, Time.unscaledDeltaTime);
            }
            string shot = Path.Combine(directory, "player-smoke.png");
            ScreenCapture.CaptureScreenshot(shot);
            for (int i = 0; i < 120 && !File.Exists(shot); i++) yield return null;
            var report = new SmokeReport
            {
                utc = DateTime.UtcNow.ToString("O"), character = Astella2DRoster.All[SelectedCharacter].Name,
                graphics = SystemInfo.graphicsDeviceType + ": " + SystemInfo.graphicsDeviceName, screenshot = File.Exists(shot) ? shot : "",
                result = Finished ? (Won ? "won" : "lost") : "running", encounter = _encounter + 1, attacks = Attacks, damageEvents = DamageEvents,
                dodges = DodgeCount, counters = CountersLanded, staggers = StaggersCleared, backAttacks = BackAttacksLanded, gimmicks = GimmicksCleared,
                revivesUsed = _revivesUsed, frames = frames, screenWidth = Screen.width, screenHeight = Screen.height,
                seconds = seconds, bossHealthRatio = _bossMax > 0 ? _bossHp / _bossMax : 0, playerHealth = PlayerHealth,
                averageFrameMs = frames > 0 ? seconds / frames * 1000 : 0, worstFrameMs = worst * 1000, damageDealt = _damageDealt,
                finished = Finished, won = Won
            };
            File.WriteAllText(Path.Combine(directory, "player-smoke.json"), JsonUtility.ToJson(report, true) + "\n", new System.Text.UTF8Encoding(false));
            Application.Quit();
        }

        void OnDestroy()
        {
            if (Instance != this) return;
            _net.Dispose();
            ClearBattle(); Astella2DRoster.Release();
            _feedback?.Release();
            foreach (var item in _owned) if (item != null) Destroy(item);
            _owned.Clear(); if (Instance == this) Instance = null;
        }
    }
}
