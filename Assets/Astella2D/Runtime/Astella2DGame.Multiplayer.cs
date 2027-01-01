using System;
using System.Collections.Generic;
using System.Globalization;
using UnityEngine;
using UnityEngine.EventSystems;
using UnityEngine.InputSystem;
using UnityEngine.UI;

namespace Astella.TwoD
{
    public enum LobbyScreen
    {
        Title,
        ModeSelect,
        SoloLobby,
        RoomLobby
    }

    public sealed partial class Astella2DGame
    {
        sealed class RoomSlotUi
        {
            public Image Background;
            public Image Portrait;
            public Image ClassEmblem;
            public Text HostStar;
            public Text NameText;
            public Text RoleText;
            public Text StatusText;
            public Button AiToggleBtn;
            public Text AiToggleLabel;
        }

        private readonly Astella2DNetTransport _net = new Astella2DNetTransport();
        private readonly bool[] _roomAiSlots = new bool[4];
        private readonly List<Button> _roomCharButtons = new List<Button>();
        private readonly List<Image> _roomCharPortraits = new List<Image>();
        private readonly List<Image> _roomCharEmblems = new List<Image>();
        private readonly List<Text> _roomCharTakenBadges = new List<Text>();
        private readonly RoomSlotUi[] _roomSlots = new RoomSlotUi[4];

        private LobbyScreen _lobbyScreen = LobbyScreen.Title;
        private GameObject _titlePage, _modePage, _soloPage, _roomPage;
        private Button _startExpeditionBtn, _roomStartBtn, _roomStagePrevBtn, _roomStageNextBtn;
        private InputField _netAddressInput;
        private Text _modeStatusText, _roomHeaderInfo, _roomMyCharTitle, _roomMyCharKit, _roomStageTitle, _roomStageDesc, _roomStartHint;
        private Image _roomMyPortrait, _roomBossPortrait;

        private uint _hostSnapshotTick;
        private float _hostBroadcastTimer;
        private float _clientInputTimer;
        private uint _clientAppliedTick;
        private int _clientSceneEncounter = -1;
        private bool _clientBattleActive;
        private bool _clientResultShown;
        private byte _clientPendingSkills;
        private Vector2 _clientMove, _clientAim = Vector2.right;
        private Vector2 _clientBossTarget, _clientTwinTarget;
        private bool _clientBossMoving, _clientTwinMoving;
        private readonly Vector2[] _clientFighterTargets = new Vector2[4];
        private readonly bool[] _clientFighterMoving = new bool[4];
        private readonly float[] _clientCooldowns = new float[6];
        private readonly float[] _clientDurations = { .5f, 5f, 12f, 1f, Astella2DKits.DashCooldown, 6f };

        public LobbyScreen CurrentLobbyScreen => _lobbyScreen;
        public Astella2DNetMode NetMode => _net.Mode;
        public bool IsNetHost => _net.Mode == Astella2DNetMode.Host;
        public bool IsNetClient => _net.Mode == Astella2DNetMode.Client;
        public int NetLocalSlot => _net.LocalSlot;
        public int NetConnectedClients => _net.Peers.Count;
        public int RoomFilledCount => IsNetHost
            ? Astella2DNetProtocol.CountFilledLobbySlots(BuildLobbyState())
            : (_net.LastLobbyState != null ? Astella2DNetProtocol.CountFilledLobbySlots(_net.LastLobbyState) : (IsNetClient ? 1 : 0));
        public bool CanStartRoomMatch => IsNetHost && Astella2DNetProtocol.CanHostStartRoom(BuildLobbyState());

        // ---- Public lobby flow & multiplayer API ----

        public void ShowLobbyScreen(LobbyScreen screen)
        {
            _lobbyScreen = screen;
            if (_titlePage != null) _titlePage.SetActive(screen == LobbyScreen.Title);
            if (_modePage != null) _modePage.SetActive(screen == LobbyScreen.ModeSelect);
            if (_soloPage != null) _soloPage.SetActive(screen == LobbyScreen.SoloLobby);
            if (_roomPage != null) _roomPage.SetActive(screen == LobbyScreen.RoomLobby);
            if (!Running && _arenaArt != null)
            {
                bool showSanctuaryLobby = screen != LobbyScreen.SoloLobby;
                _arenaArt.sprite = LoadArenaSprite(showSanctuaryLobby ? LobbyArenaResource : Astella2DEncounters.Get(SelectedStage).ArenaResource);
                if (_camera != null) _camera.backgroundColor = showSanctuaryLobby ? new Color(.10f, .13f, .20f) : StageBackground(SelectedStage);
            }
            RefreshMultiplayerLobbyUi();
        }

        public bool StartMultiplayerHost(int port = Astella2DNetTransport.DefaultPort)
        {
            Array.Clear(_roomAiSlots, 0, _roomAiSlots.Length);
            bool ok = _net.StartHost(port, (byte)SelectedCharacter);
            if (ok)
            {
                _hostSnapshotTick = 0;
                _hostBroadcastTimer = 1f;
                SelectStage(0); // Start testing from Stage 1 by default
                ShowLobbyScreen(LobbyScreen.RoomLobby);
            }
            else if (_modeStatusText != null)
            {
                _modeStatusText.text = _net.StatusText;
            }
            RefreshMultiplayerLobbyUi();
            return ok;
        }

        public bool StartMultiplayerClient(string addressAndPort)
        {
            ParseHostPort(addressAndPort, out string host, out int port);
            bool ok = _net.StartClient(host, port, (byte)SelectedCharacter, "P");
            _clientAppliedTick = 0;
            _clientSceneEncounter = -1;
            _clientBattleActive = false;
            _clientResultShown = false;
            _clientPendingSkills = 0;
            if (ok)
            {
                ShowLobbyScreen(LobbyScreen.RoomLobby);
            }
            else if (_modeStatusText != null)
            {
                _modeStatusText.text = _net.StatusText;
            }
            RefreshMultiplayerLobbyUi();
            return ok;
        }

        public void ToggleRoomAiSlot(int slot)
        {
            if (!IsNetHost || slot < 1 || slot >= 4 || _net.Peers.ContainsKey(slot)) return;
            _roomAiSlots[slot] = !_roomAiSlots[slot];
            _hostBroadcastTimer = 1f; // Push updated lobby state immediately
            RefreshMultiplayerLobbyUi();
        }

        public void StopMultiplayer()
        {
            bool wasClient = IsNetClient;
            Array.Clear(_roomAiSlots, 0, _roomAiSlots.Length);
            _net.Stop();
            _clientBattleActive = false;
            _clientResultShown = false;
            _clientSceneEncounter = -1;
            _clientAppliedTick = 0;
            if (wasClient)
            {
                ReturnToMenu();
                ShowLobbyScreen(LobbyScreen.ModeSelect);
            }
            else
            {
                for (int i = 1; i < _party.Count; i++) _party[i].IsHuman = false;
                if (_lobbyScreen == LobbyScreen.RoomLobby) ShowLobbyScreen(LobbyScreen.ModeSelect);
            }
            RefreshMultiplayerLobbyUi();
        }

        private void CheckMultiplayerCliArgs()
        {
            string hostArg = CommandLine("--astella2d-host");
            if (hostArg != null)
            {
                int port = Astella2DNetTransport.DefaultPort;
                if (hostArg.StartsWith("=", StringComparison.Ordinal) &&
                    int.TryParse(hostArg.Substring(1), NumberStyles.Integer, CultureInfo.InvariantCulture, out int parsed) &&
                    parsed > 0 && parsed <= 65535)
                {
                    port = parsed;
                }
                StartMultiplayerHost(port);
                return;
            }
            string joinArg = CommandLine("--astella2d-join=");
            if (!string.IsNullOrWhiteSpace(joinArg))
            {
                if (_netAddressInput != null) _netAddressInput.text = joinArg.Trim();
                StartMultiplayerClient(joinArg);
            }
        }

        private static void ParseHostPort(string raw, out string host, out int port)
        {
            host = "127.0.0.1";
            port = Astella2DNetTransport.DefaultPort;
            if (string.IsNullOrWhiteSpace(raw)) return;
            string s = raw.Trim();
            int colon = s.LastIndexOf(':');
            if (colon > 0 && colon < s.Length - 1 &&
                int.TryParse(s.Substring(colon + 1), NumberStyles.Integer, CultureInfo.InvariantCulture, out int p) &&
                p > 0 && p <= 65535)
            {
                host = s.Substring(0, colon).Trim();
                port = p;
            }
            else
            {
                host = s;
            }
        }

        // ---- Lobby Flow Pages (Title -> Mode Select -> 4P Room Lobby) ----

        private void CreateLobbyFlowPages(Transform menuParent, Vector2 topLeft)
        {
            var center = new Vector2(.5f, .5f);
            var goldStar = new Color(1f, .86f, .24f);

            // 1. Title Screen: 실행 시 첫 화면 ("게임 시작")
            _titlePage = Panel(menuParent, "Title Page", new Vector2(1920, 1080), center, Vector2.zero, Color.clear).gameObject;
            var titleCard = Panel(_titlePage.transform, "Title Card", new Vector2(820, 450), center, new Vector2(0, 12), new Color(.045f, .055f, .12f, .92f));
            var mainTitle = Label(titleCard, "ASTELLA", new Vector2(740, 100), center, new Vector2(0, 126), 72, true);
            mainTitle.alignment = TextAnchor.MiddleCenter;
            var subTitle = Label(titleCard, "2D 아이소메트릭 도트 보스 레이드 · Stage 1 테스트", new Vector2(740, 40), center, new Vector2(0, 48), 22);
            subTitle.alignment = TextAnchor.MiddleCenter;
            subTitle.color = new Color(.76f, .86f, .98f);
            Button(titleCard, "게임 시작", new Vector2(400, 82), center, new Vector2(0, -48), () =>
            {
                _feedback?.Play("ui", .7f, 0);
                ShowLobbyScreen(LobbyScreen.ModeSelect);
            }, 30);
            var titleHint = Label(titleCard, "WASD 이동 · LMB/J 공격 · Q/E/F(카운터)/R 스킬 · SPACE 대시", new Vector2(740, 32), center, new Vector2(0, -158), 16);
            titleHint.alignment = TextAnchor.MiddleCenter;
            titleHint.color = new Color(.64f, .70f, .84f);

            // 2. Mode Select Screen: "혼자하기" / "방만들기" 2개 핵심 선택지 (+ 하단 방 참가 바)
            _modePage = Panel(menuParent, "Mode Select Page", new Vector2(1920, 1080), center, Vector2.zero, Color.clear).gameObject;
            var modeHeader = Label(_modePage.transform, "ASTELLA · 플레이 방식 선택", new Vector2(960, 68), center, new Vector2(0, 330), 46, true);
            modeHeader.alignment = TextAnchor.MiddleCenter;
            var modeSub = Label(_modePage.transform, "혼자하기 또는 방만들기를 선택하세요 · 테스트 기본 시작: Stage 1 · 마을 광장", new Vector2(1060, 36), center, new Vector2(0, 272), 20);
            modeSub.alignment = TextAnchor.MiddleCenter;
            modeSub.color = new Color(.78f, .86f, .96f);

            // Choice 1: 혼자하기
            var soloCard = Panel(_modePage.transform, "Solo Mode Card", new Vector2(468, 324), center, new Vector2(-264, 42), new Color(.06f, .08f, .15f, .95f));
            var soloTitle = Label(soloCard, "혼자하기", new Vector2(400, 56), center, new Vector2(0, 98), 36, true);
            soloTitle.alignment = TextAnchor.MiddleCenter;
            var soloDesc = Label(soloCard, "AI 동료 3명과 함께 4인 파티 자동 편성\n현재 테스트 스테이지: Stage 1 · 마을 광장\n직업을 고르고 바로 출격합니다.", new Vector2(400, 96), center, new Vector2(0, 14), 18);
            soloDesc.alignment = TextAnchor.MiddleCenter;
            soloDesc.lineSpacing = 1.25f;
            soloDesc.color = new Color(.82f, .88f, .96f);
            Button(soloCard, "혼자하기", new Vector2(348, 70), center, new Vector2(0, -94), () =>
            {
                _feedback?.Play("ui", .7f, 0);
                StopMultiplayer();
                SelectStage(0);
                ShowLobbyScreen(LobbyScreen.SoloLobby);
            }, 26);

            // Choice 2: 방만들기
            var roomCard = Panel(_modePage.transform, "Room Mode Card", new Vector2(468, 324), center, new Vector2(264, 42), new Color(.06f, .08f, .15f, .95f));
            var roomTitle = Label(roomCard, "방만들기", new Vector2(400, 56), center, new Vector2(0, 98), 36, true);
            roomTitle.alignment = TextAnchor.MiddleCenter;
            var roomDesc = Label(roomCard, "최대 4명까지 입장 가능한 멀티 대기방 생성\n방장 이름 왼쪽 ★ 표시 · 현재 스테이지 안내\n4명이 모두 들어오면 게임 스타트 활성화!", new Vector2(400, 96), center, new Vector2(0, 14), 18);
            roomDesc.alignment = TextAnchor.MiddleCenter;
            roomDesc.lineSpacing = 1.25f;
            roomDesc.color = new Color(.82f, .88f, .96f);
            Button(roomCard, "방만들기", new Vector2(348, 70), center, new Vector2(0, -94), () =>
            {
                _feedback?.Play("ui", .7f, 0);
                StartMultiplayerHost(Astella2DNetTransport.DefaultPort);
            }, 26);

            // Compact join bar below the 2 choices so P2~P4 test windows can join the host's room
            var joinBar = Panel(_modePage.transform, "Join Existing Room Bar", new Vector2(996, 86), center, new Vector2(0, -214), new Color(.05f, .07f, .14f, .92f));
            var joinPrompt = Label(joinBar, "이미 열린 방에 참가 (IP:Port)", new Vector2(310, 36), center, new Vector2(-318, 0), 18, true);
            joinPrompt.color = new Color(.70f, .88f, 1f);
            var inputRect = Panel(joinBar, "MP Address Input", new Vector2(310, 44), center, new Vector2(28, 0), new Color(.025f, .035f, .075f, .98f));
            inputRect.GetComponent<Image>().raycastTarget = true;
            var inputText = Label(inputRect, "", new Vector2(286, 36), center, Vector2.zero, 18);
            inputText.alignment = TextAnchor.MiddleLeft;
            inputText.supportRichText = false;
            var placeholder = Label(inputRect, "127.0.0.1:27720", new Vector2(286, 36), center, Vector2.zero, 17);
            placeholder.color = new Color(.55f, .60f, .72f, .7f);
            _netAddressInput = inputRect.gameObject.AddComponent<InputField>();
            _netAddressInput.textComponent = inputText;
            _netAddressInput.placeholder = placeholder;
            _netAddressInput.text = "127.0.0.1:" + Astella2DNetTransport.DefaultPort;
            Button(joinBar, "방 참가", new Vector2(180, 46), center, new Vector2(314, 0), () =>
            {
                _feedback?.Play("ui", .7f, 0);
                StartMultiplayerClient(_netAddressInput != null ? _netAddressInput.text : "127.0.0.1");
            }, 20);

            _modeStatusText = Label(_modePage.transform, "", new Vector2(960, 34), center, new Vector2(0, -284), 17);
            _modeStatusText.alignment = TextAnchor.MiddleCenter;
            _modeStatusText.color = new Color(1f, .72f, .52f);
            Button(_modePage.transform, "← 타이틀로", new Vector2(180, 46), new Vector2(0, 0), new Vector2(94, 54), () =>
            {
                _feedback?.Play("ui", .6f, 0);
                ShowLobbyScreen(LobbyScreen.Title);
            }, 18);

            // 3. 4-Player Room Lobby Page (방만들기 / 방 참가 후 화면)
            _roomPage = Panel(menuParent, "Room Lobby Page", new Vector2(1920, 1080), center, Vector2.zero, Color.clear).gameObject;
            Label(_roomPage.transform, "ASTELLA · 멀티플레이 대기방 (최대 4인)", new Vector2(980, 62), topLeft, new Vector2(94, -34), 44, true);
            _roomHeaderInfo = Label(_roomPage.transform, "", new Vector2(1380, 34), topLeft, new Vector2(94, -98), 18);
            _roomHeaderInfo.color = new Color(.68f, .90f, 1f);
            Button(_roomPage.transform, "방 나가기", new Vector2(184, 48), new Vector2(1, 1), new Vector2(-94, -44), () =>
            {
                _feedback?.Play("ui", .6f, 0);
                StopMultiplayer();
            }, 18);

            // Left column: My character selection (13 classes, duplicate selection locked)
            Label(_roomPage.transform, "1. 내 출전 직업 선택 (중복 선택 불가 · 변경 시 방에 즉시 반영)", new Vector2(860, 32), topLeft, new Vector2(94, -142), 20, true);
            for (int i = 0; i < Astella2DRoster.All.Count; i++)
            {
                int index = i; var character = Astella2DRoster.All[i];
                var button = Button(_roomPage.transform, "", new Vector2(214, 92), topLeft, new Vector2(94 + i % 4 * 224, -180 - i / 4 * 102), () =>
                {
                    if (IsCharacterTakenByOtherPlayer(index)) return;
                    SelectCharacter(index);
                    _feedback?.Play("ui", .6f, 0);
                });
                var art = Panel(button.transform, "Portrait", new Vector2(70, 78), topLeft, new Vector2(6, -7), Color.white).GetComponent<Image>();
                art.sprite = Astella2DRoster.Frame(i, Vector2.down); art.preserveAspect = true;
                var emblem = Panel(button.transform, "Class Emblem", new Vector2(26, 26), new Vector2(1, 1), new Vector2(-6, -6), Color.white).GetComponent<Image>();
                emblem.sprite = Astella2DRoster.ClassIcon(i); emblem.preserveAspect = true;
                Label(button.transform, character.Name, new Vector2(116, 36), topLeft, new Vector2(80, -14), 16, true);
                Label(button.transform, KitFor(i).RoleName, new Vector2(120, 24), topLeft, new Vector2(82, -52), 14).color = RoleColor(character.Role, 1);
                var takenBadge = Label(button.transform, "", new Vector2(122, 22), new Vector2(1, 0), new Vector2(-8, 6), 12, true);
                takenBadge.alignment = TextAnchor.MiddleRight;
                takenBadge.gameObject.SetActive(false);
                _roomCharButtons.Add(button);
                _roomCharPortraits.Add(art);
                _roomCharEmblems.Add(emblem);
                _roomCharTakenBadges.Add(takenBadge);
            }

            // Left bottom: Selected character compact kit box
            var myBox = Panel(_roomPage.transform, "Room My Character Box", new Vector2(886, 326), topLeft, new Vector2(94, -600), new Color(.06f, .08f, .15f, .94f));
            _roomMyPortrait = Panel(myBox, "My Portrait", new Vector2(132, 146), topLeft, new Vector2(18, -18), Color.white).GetComponent<Image>();
            _roomMyPortrait.preserveAspect = true;
            _roomMyCharTitle = Label(myBox, "", new Vector2(690, 118), topLeft, new Vector2(166, -18), 21, true);
            _roomMyCharTitle.alignment = TextAnchor.UpperLeft;
            _roomMyCharKit = Label(myBox, "", new Vector2(846, 152), topLeft, new Vector2(20, -172), 16);
            _roomMyCharKit.alignment = TextAnchor.UpperLeft;
            _roomMyCharKit.lineSpacing = 1.15f;

            // Right top: 4 Player Slots (with Gold ★ on the left of Host's name!)
            Label(_roomPage.transform, "2. 참가 인원 (최대 4인 · 전원 입장 시 게임 스타트 활성화)", new Vector2(796, 32), topLeft, new Vector2(1030, -142), 20, true);
            for (int s = 0; s < 4; s++)
            {
                int slotIdx = s;
                var rowRect = Panel(_roomPage.transform, "Room Slot " + (s + 1), new Vector2(796, 94), topLeft, new Vector2(1030, -180 - s * 102), new Color(.065f, .085f, .16f, .95f));
                var ui = new RoomSlotUi
                {
                    Background = rowRect.GetComponent<Image>(),
                    Portrait = Panel(rowRect, "Slot Portrait", new Vector2(72, 78), topLeft, new Vector2(14, -8), Color.white).GetComponent<Image>(),
                    ClassEmblem = Panel(rowRect, "Slot Emblem", new Vector2(40, 40), topLeft, new Vector2(92, -27), Color.white).GetComponent<Image>(),
                    HostStar = Label(rowRect, "★", new Vector2(32, 38), topLeft, new Vector2(140, -12), 28, true),
                    NameText = Label(rowRect, "", new Vector2(360, 38), topLeft, new Vector2(174, -12), 22, true),
                    RoleText = Label(rowRect, "", new Vector2(440, 28), topLeft, new Vector2(142, -54), 16),
                    StatusText = Label(rowRect, "", new Vector2(180, 38), new Vector2(1, .5f), new Vector2(-18, 0), 17, true)
                };
                ui.Portrait.preserveAspect = true;
                ui.ClassEmblem.preserveAspect = true;
                ui.HostStar.color = goldStar;
                ui.HostStar.alignment = TextAnchor.MiddleCenter;
                ui.StatusText.alignment = TextAnchor.MiddleRight;
                if (s > 0)
                {
                    ui.AiToggleBtn = Button(rowRect, "+ AI 채우기", new Vector2(154, 42), new Vector2(1, .5f), new Vector2(-16, 0), () =>
                    {
                        _feedback?.Play("ui", .6f, 0);
                        ToggleRoomAiSlot(slotIdx);
                    }, 15);
                    ui.AiToggleLabel = ui.AiToggleBtn.GetComponentInChildren<Text>(true);
                }
                _roomSlots[s] = ui;
            }

            // Right middle (directly ABOVE Game Start): Current Stage Card!
            var stageBox = Panel(_roomPage.transform, "Room Stage Card", new Vector2(796, 164), topLeft, new Vector2(1030, -600), new Color(.075f, .095f, .18f, .96f));
            Label(stageBox, "현재 스테이지", new Vector2(420, 30), topLeft, new Vector2(18, -10), 17, true).color = new Color(.65f, .92f, 1f);
            _roomStagePrevBtn = Button(stageBox, "<", new Vector2(48, 32), topLeft, new Vector2(674, -8), () =>
            {
                if (!IsNetHost) return;
                SelectStage((SelectedStage + Astella2DEncounters.Count - 1) % Astella2DEncounters.Count);
                _feedback?.Play("ui", .6f, 0);
            }, 18);
            _roomStageNextBtn = Button(stageBox, ">", new Vector2(48, 32), topLeft, new Vector2(730, -8), () =>
            {
                if (!IsNetHost) return;
                SelectStage((SelectedStage + 1) % Astella2DEncounters.Count);
                _feedback?.Play("ui", .6f, 0);
            }, 18);
            _roomBossPortrait = Panel(stageBox, "Room Boss Portrait", new Vector2(104, 104), topLeft, new Vector2(18, -46), Color.white).GetComponent<Image>();
            _roomBossPortrait.preserveAspect = true;
            _roomStageTitle = Label(stageBox, "", new Vector2(636, 36), topLeft, new Vector2(138, -46), 22, true);
            _roomStageDesc = Label(stageBox, "", new Vector2(636, 68), topLeft, new Vector2(138, -86), 16);
            _roomStageDesc.alignment = TextAnchor.UpperLeft;
            _roomStageDesc.lineSpacing = 1.15f;
            _roomStageDesc.color = new Color(.84f, .89f, .97f);

            // Right bottom: Game Start Button (enabled ONLY when all 4 slots are filled!)
            _roomStartBtn = Button(_roomPage.transform, "게임 스타트", new Vector2(796, 74), topLeft, new Vector2(1030, -782), () =>
            {
                if (!CanStartRoomMatch) return;
                _feedback?.Play("ui", .8f, 0);
                BeginFromStage(SelectedCharacter, SelectedStage);
            }, 28);
            _roomStartHint = Label(_roomPage.transform, "", new Vector2(796, 56), topLeft, new Vector2(1030, -866), 16);
            _roomStartHint.alignment = TextAnchor.UpperLeft;
            _roomStartHint.lineSpacing = 1.18f;

            Label(_roomPage.transform, "WASD 이동 · LMB/J 기본 · Q 주력 · E 지원 · F ⚔ 정면 카운터 · R 궁극기 · SPACE 무적 대시 · 백어택 +15%", new Vector2(1700, 36), topLeft, new Vector2(94, -996), 17).color = new Color(.70f, .76f, .90f);

            RefreshMultiplayerLobbyUi();
        }

        private void QueueClientSkill(int slot)
        {
            if (!_clientBattleActive || _paused || slot < 0 || slot >= 6) return;
            _clientPendingSkills |= (byte)(1 << slot);
        }

        private bool IsCharacterTakenByOtherPlayer(int characterIndex)
        {
            if (characterIndex < 0 || characterIndex >= Astella2DRoster.All.Count) return false;
            byte idx = (byte)characterIndex;
            if (IsNetHost) return _net.IsCharacterTakenByOtherPeer(0, idx);
            if (IsNetClient && _net.LastLobbyState != null)
                return Astella2DNetProtocol.IsCharacterTakenByOther(_net.LastLobbyState, _net.LocalSlot, idx);
            return false;
        }

        private void OnLocalLobbySelectionChanged()
        {
            if (IsNetClient)
            {
                _net.SetClientDesiredCharacter((byte)SelectedCharacter);
                _clientInputTimer = 1f; // Send updated character to Host immediately
            }
            else if (IsNetHost)
            {
                _net.TrySetHostCharacter((byte)SelectedCharacter);
                _hostBroadcastTimer = 1f;
            }
            RefreshMultiplayerLobbyUi();
        }

        private void RefreshMultiplayerLobbyUi()
        {
            NetLobbyState viewState = IsNetHost ? BuildLobbyState() : _net.LastLobbyState;
            int mySlot = IsNetHost ? 0 : _net.LocalSlot;

            // Sync room character selection highlight, duplicate-class lock badges & compact kit summary
            for (int i = 0; i < _roomCharButtons.Count; i++)
            {
                int ownerSlot = viewState != null ? Astella2DNetProtocol.FindHumanCharacterOwnerSlot(viewState, (byte)i) : -1;
                bool takenByOther = ownerSlot >= 0 && ownerSlot != mySlot;
                _roomCharButtons[i].interactable = !takenByOther;
                Astella2DPrismMenu.SetSelected(_roomCharButtons[i], i == SelectedCharacter);
                if (takenByOther && _roomCharButtons[i].targetGraphic != null)
                    _roomCharButtons[i].targetGraphic.color = new Color(.22f, .24f, .30f, .72f);
                if (i < _roomCharPortraits.Count && _roomCharPortraits[i] != null)
                    _roomCharPortraits[i].color = takenByOther ? new Color(.46f, .48f, .56f, .45f) : Color.white;
                if (i < _roomCharEmblems.Count && _roomCharEmblems[i] != null)
                    _roomCharEmblems[i].color = takenByOther ? new Color(.46f, .48f, .56f, .45f) : Color.white;
                if (i < _roomCharTakenBadges.Count && _roomCharTakenBadges[i] != null)
                {
                    _roomCharTakenBadges[i].gameObject.SetActive(takenByOther);
                    if (takenByOther)
                    {
                        _roomCharTakenBadges[i].text = ownerSlot == 0 ? "★ 방장 선택" : ("P" + (ownerSlot + 1) + " 선택 중");
                        _roomCharTakenBadges[i].color = ownerSlot == 0 ? new Color(1f, .86f, .28f) : new Color(.98f, .62f, .62f);
                    }
                }
            }

            if (_roomMyPortrait != null)
            {
                var myChar = Astella2DRoster.All[SelectedCharacter];
                var myKit = KitFor(SelectedCharacter);
                _roomMyPortrait.sprite = Astella2DRoster.Frame(SelectedCharacter, Vector2.down);
                _roomMyCharTitle.text = myChar.Name + " (" + myKit.WeaponTag + ")\n" + myKit.RoleName + " · 체력 " + myKit.MaxHp + "\n" + myKit.Summary;
                _roomMyCharKit.text =
                    "LMB/J " + myKit.Basic.Name + "  |  Q " + myKit.Primary.Name + "  |  E " + myKit.Utility.Name + "\n" +
                    "F ⚔ " + myKit.Counter.Name + "  |  R " + myKit.Ultimate.Name + "\n" +
                    myKit.Counter.Description;
            }

            if (_roomPage == null) return;

            int filled = viewState != null ? Astella2DNetProtocol.CountFilledLobbySlots(viewState) : (IsNetClient ? 1 : 0);
            int stageIdx = viewState != null ? Mathf.Clamp(viewState.SelectedStage, 0, Astella2DEncounters.Count - 1) : SelectedStage;
            var stageSpec = Astella2DEncounters.Get(stageIdx);

            // Header info
            if (_roomHeaderInfo != null)
            {
                if (IsNetHost)
                {
                    string lanIp = Astella2DNetTransport.GetLocalLanAddress();
                    string addrInfo = lanIp != "127.0.0.1"
                        ? ("같은 PC: 127.0.0.1:" + _net.BoundPort + " · LAN: " + lanIp + ":" + _net.BoundPort)
                        : ("접속 주소: 127.0.0.1:" + _net.BoundPort + " (UDP 포트 " + _net.BoundPort + ")");
                    _roomHeaderInfo.text = "★ 방장 · " + addrInfo + " · 현재 인원 " + filled + " / 4";
                }
                else if (IsNetClient)
                {
                    _roomHeaderInfo.text = _net.StatusText + " · 현재 인원 " + filled + " / 4";
                }
                else
                {
                    _roomHeaderInfo.text = _net.StatusText;
                }
            }

            // 4 Player Slots (with Gold ★ on the left of Host's name!)
            for (int s = 0; s < 4; s++)
            {
                var ui = _roomSlots[s];
                if (ui == null) continue;
                var slot = viewState != null ? viewState.Slots[s] : null;
                bool occupied = slot != null && slot.Occupied;
                bool isHostSlot = occupied && slot.IsHost;
                bool isAiSlot = occupied && slot.IsAi;
                bool isMe = (IsNetHost && s == 0) || (IsNetClient && s == _net.LocalSlot);

                ui.HostStar.gameObject.SetActive(isHostSlot);
                ((RectTransform)ui.NameText.transform).anchoredPosition = new Vector2(isHostSlot ? 174f : 142f, -12f);

                if (occupied)
                {
                    int ci = Mathf.Clamp(slot.CharacterIndex, 0, Astella2DRoster.All.Count - 1);
                    var def = Astella2DRoster.All[ci];
                    var kit = KitFor(ci);
                    ui.Background.color = isHostSlot ? new Color(.11f, .12f, .22f, .96f)
                        : isAiSlot ? new Color(.075f, .09f, .16f, .95f)
                        : new Color(.08f, .13f, .19f, .96f);
                    ui.Portrait.color = Color.white;
                    ui.Portrait.sprite = Astella2DRoster.Frame(ci, Vector2.down);
                    ui.ClassEmblem.gameObject.SetActive(true);
                    ui.ClassEmblem.sprite = Astella2DRoster.ClassIcon(ci);

                    string baseName = string.IsNullOrWhiteSpace(slot.Name) ? (isHostSlot ? "방장" : isAiSlot ? "AI 동료" : ("플레이어 " + (s + 1))) : slot.Name;
                    ui.NameText.text = baseName + (isMe && !isHostSlot ? " (나)" : "");
                    ui.NameText.color = isHostSlot ? new Color(1f, .94f, .72f) : Silver;
                    ui.RoleText.text = def.Name + " · " + kit.RoleName + " (" + kit.WeaponTag + ")";
                    ui.RoleText.color = RoleColor(def.Role, 1f);

                    if (isHostSlot)
                    {
                        ui.StatusText.gameObject.SetActive(true);
                        ui.StatusText.text = "방장 · 준비 완료";
                        ui.StatusText.color = new Color(1f, .86f, .24f);
                    }
                    else if (isAiSlot)
                    {
                        if (IsNetHost && ui.AiToggleBtn != null)
                        {
                            ui.StatusText.gameObject.SetActive(false);
                            ui.AiToggleBtn.gameObject.SetActive(true);
                            if (ui.AiToggleLabel != null) ui.AiToggleLabel.text = "AI 비우기";
                        }
                        else
                        {
                            if (ui.AiToggleBtn != null) ui.AiToggleBtn.gameObject.SetActive(false);
                            ui.StatusText.gameObject.SetActive(true);
                            ui.StatusText.text = "AI 동료";
                            ui.StatusText.color = new Color(.70f, .84f, 1f);
                        }
                    }
                    else
                    {
                        if (ui.AiToggleBtn != null) ui.AiToggleBtn.gameObject.SetActive(false);
                        ui.StatusText.gameObject.SetActive(true);
                        ui.StatusText.text = "입장 완료";
                        ui.StatusText.color = new Color(.45f, .96f, .64f);
                    }
                }
                else
                {
                    ui.Background.color = new Color(.045f, .055f, .105f, .88f);
                    ui.Portrait.sprite = null;
                    ui.Portrait.color = new Color(.14f, .16f, .24f, .45f);
                    ui.ClassEmblem.gameObject.SetActive(false);
                    ui.NameText.text = "플레이어 " + (s + 1) + " · 빈 자리 (입장 대기 중...)";
                    ui.NameText.color = new Color(.56f, .61f, .74f);
                    ui.RoleText.text = IsNetHost ? "다른 참가자가 입장하거나 우측 버튼으로 AI 채우기 가능" : "다른 참가자 입장을 기다리는 중입니다...";
                    ui.RoleText.color = new Color(.48f, .53f, .65f);
                    if (IsNetHost && ui.AiToggleBtn != null)
                    {
                        ui.StatusText.gameObject.SetActive(false);
                        ui.AiToggleBtn.gameObject.SetActive(true);
                        if (ui.AiToggleLabel != null) ui.AiToggleLabel.text = "+ AI 채우기";
                    }
                    else
                    {
                        if (ui.AiToggleBtn != null) ui.AiToggleBtn.gameObject.SetActive(false);
                        ui.StatusText.gameObject.SetActive(true);
                        ui.StatusText.text = "대기 중";
                        ui.StatusText.color = new Color(.56f, .61f, .74f);
                    }
                }
            }

            // Current Stage card directly above Game Start button
            if (_roomStagePrevBtn != null) _roomStagePrevBtn.gameObject.SetActive(IsNetHost);
            if (_roomStageNextBtn != null) _roomStageNextBtn.gameObject.SetActive(IsNetHost);
            if (_roomBossPortrait != null)
                _roomBossPortrait.sprite = Astella2DRoster.BossFrame(stageSpec.BossId, Vector2.down, false, 0f, false);
            if (_roomStageTitle != null)
                _roomStageTitle.text = stageSpec.Title + " · " + stageSpec.Name;
            if (_roomStageDesc != null)
                _roomStageDesc.text = "체력 " + Mathf.RoundToInt(stageSpec.BossHp).ToString("N0", CultureInfo.InvariantCulture) +
                    " · 페이즈 2: " + stageSpec.Phase2Name + "\n" + stageSpec.Summary;

            // Game Start Button activation rule: active ONLY for Host when all 4 slots are filled!
            if (_roomStartBtn != null)
            {
                bool readyToStart = IsNetHost && filled >= Astella2DNetProtocol.MaxPlayers;
                _roomStartBtn.interactable = readyToStart;
                var startLabel = _roomStartBtn.GetComponentInChildren<Text>(true);
                if (startLabel != null)
                {
                    startLabel.text = readyToStart
                        ? "게임 스타트  (4/4 준비 완료)"
                        : IsNetHost ? ("게임 스타트  (" + filled + "/4 입장 대기 중)") : ("방장 시작 대기 중  (" + filled + "/4)");
                    startLabel.color = readyToStart ? new Color(1f, .96f, .78f, 1f) : new Color(.48f, .52f, .62f, .72f);
                }
                if (_roomStartBtn.targetGraphic != null)
                {
                    _roomStartBtn.targetGraphic.color = readyToStart
                        ? new Color(.32f, .76f, .58f, 1f)
                        : new Color(.42f, .44f, .52f, .65f);
                }
            }
            if (_roomStartHint != null)
            {
                if (IsNetHost)
                {
                    if (filled >= Astella2DNetProtocol.MaxPlayers)
                    {
                        _roomStartHint.text = "4명 전원 입장 완료! [게임 스타트]를 눌러 " + stageSpec.Title + "을(를) 시작하세요.";
                        _roomStartHint.color = new Color(.48f, .96f, .68f);
                    }
                    else
                    {
                        _roomStartHint.text = "4명이 모두 들어오면 [게임 스타트]가 활성화됩니다 (현재 " + filled + " / 4 · 소수 인원 테스트 시 빈 자리 [+ AI 채우기] 가능)";
                        _roomStartHint.color = new Color(1f, .86f, .46f);
                    }
                }
                else if (IsNetClient)
                {
                    _roomStartHint.text = filled >= Astella2DNetProtocol.MaxPlayers
                        ? "4명 전원 입장 완료! 방장(★)이 [게임 스타트]를 누르면 " + stageSpec.Title + "을(를) 시작합니다."
                        : "현재 인원 " + filled + " / 4 · 4명이 모두 입장하면 방장(★)이 게임을 시작할 수 있습니다.";
                    _roomStartHint.color = new Color(.78f, .88f, .98f);
                }
                else
                {
                    _roomStartHint.text = _net.StatusText;
                    _roomStartHint.color = new Color(1f, .62f, .52f);
                }
            }
        }

        // ---- Host Polling, Remote Human Simulation, & Snapshot Broadcasting ----

        private void PollMultiplayer(float dt)
        {
            if (_net.Mode == Astella2DNetMode.Offline) return;
            bool wasClient = IsNetClient;
            _net.Poll(dt, OnHostPeerChanged);
            if (wasClient && !IsNetClient)
            {
                string reason = _net.StatusText;
                if (_clientBattleActive)
                {
                    _clientBattleActive = false;
                    _clientResultShown = false;
                    _clientSceneEncounter = -1;
                    ClearBattle();
                    _menu.SetActive(true); _battleHud.SetActive(false); _outcome.Hide(); _pause.SetActive(false);
                }
                ShowLobbyScreen(LobbyScreen.ModeSelect);
                if (_modeStatusText != null) _modeStatusText.text = reason;
                return;
            }
            if (_menu != null && _menu.activeSelf) RefreshMultiplayerLobbyUi();
        }

        private void OnHostPeerChanged(int slot)
        {
            if (slot >= 1 && slot < _roomAiSlots.Length && _net.Peers.ContainsKey(slot))
                _roomAiSlots[slot] = false; // Real player takes priority over AI placeholder!
            if (Running && slot >= 1 && slot < _party.Count)
            {
                bool connected = _net.Peers.ContainsKey(slot);
                var fighter = _party[slot];
                fighter.IsHuman = connected;
                if (connected)
                {
                    ConfigureHumanFighter(fighter);
                    Notice("P" + (slot + 1) + " 플레이어가 " + Astella2DRoster.All[fighter.Character].Name + " 조작을 인계받았습니다!", 2.2f);
                }
                else
                {
                    fighter.MoveInput = Vector2.zero;
                    fighter.DashTime = 0f;
                    Notice("P" + (slot + 1) + " 연결 종료 · AI 동료가 대신 전투를 이어갑니다.", 2.2f);
                }
            }
            if (IsNetHost) _hostBroadcastTimer = 1f;
            RefreshMultiplayerLobbyUi();
        }

        private void ConfigureHumanFighter(Fighter fighter)
        {
            fighter.IsHuman = true;
            fighter.Ultimate = 25f;
            fighter.DashTime = fighter.HurtTime = fighter.Invulnerable = fighter.DownTime = fighter.EmpowerTime = 0f;
            Array.Clear(fighter.Cooldowns, 0, fighter.Cooldowns.Length);
            var kit = fighter.Kit;
            for (int i = 0; i < 4; i++) fighter.Durations[i] = Mathf.Max(.1f, kit.Skill(i).Cooldown);
            fighter.Durations[4] = Astella2DKits.DashCooldown * _mods.DashCooldown;
            fighter.Durations[5] = Mathf.Max(.1f, kit.Counter.Cooldown * _mods.Cooldown);
        }

        private void TickRemoteHuman(Fighter fighter, int slot, float dt)
        {
            fighter.HurtTime = Mathf.Max(0f, fighter.HurtTime - dt);
            fighter.Invulnerable = Mathf.Max(0f, fighter.Invulnerable - dt);
            fighter.EmpowerTime = Mathf.Max(0f, fighter.EmpowerTime - dt);
            for (int i = 0; i < fighter.Cooldowns.Length; i++)
                fighter.Cooldowns[i] = Mathf.Max(0f, fighter.Cooldowns[i] - dt);

            if (fighter.Hp <= 0f)
            {
                fighter.MoveInput = Vector2.zero;
                UpdateVisual(fighter, fighter.Facing, false, dt);
                if (fighter.DownTime > 0f)
                {
                    fighter.DownTime -= dt;
                    if (fighter.DownTime <= 0f)
                    {
                        fighter.Hp = fighter.MaxHp * .5f;
                        fighter.Invulnerable = 1.6f;
                        fighter.MarkerState = -1;
                        Flash(fighter.Body.position, .9f, new Color(.6f, 1f, .85f, .8f), .45f);
                        _feedback.Number(fighter.Body.position + Vector2.up * 1.4f, "부활", new Color(.6f, 1f, .85f), 26);
                    }
                }
                return;
            }

            fighter.Ultimate = Mathf.Min(Astella2DKits.UltimateCost, fighter.Ultimate + dt * Astella2DKits.UltimatePerSecond * _mods.UltimateGain);

            if (!_net.Peers.TryGetValue(slot, out var peer))
            {
                fighter.IsHuman = false;
                return;
            }

            Vector2 move = new Vector2(peer.LatestInput.MoveX, peer.LatestInput.MoveY);
            fighter.MoveInput = Vector2.ClampMagnitude(move, 1f);
            Vector2 aim = new Vector2(peer.LatestInput.AimX, peer.LatestInput.AimY);
            if (aim.sqrMagnitude > .01f) fighter.AimDir = aim.normalized;

            byte pending = _net.ConsumePendingSkills(slot);
            if (pending == 0) return;
            // Validate & execute each requested skill bit on Host!
            for (int skillSlot = 0; skillSlot < 6; skillSlot++)
            {
                if ((pending & (1 << skillSlot)) == 0) continue;
                TryUseRemoteSkill(fighter, slot, skillSlot);
                if (!Running) return;
            }
        }

        private bool TryUseRemoteSkill(Fighter fighter, int partySlot, int skillSlot)
        {
            if (!Running || _paused || fighter == null || fighter.Hp <= 0f || skillSlot < 0 || skillSlot >= 6 || fighter.Cooldowns[skillSlot] > 0f)
                return false;

            if (skillSlot == 4)
            {
                fighter.DashDir = fighter.MoveInput.sqrMagnitude > .01f ? fighter.MoveInput.normalized : IsoGroundDirection(fighter.AimDir);
                if (fighter.DashDir.sqrMagnitude < .01f) fighter.DashDir = Vector2.down;
                fighter.DashTime = Astella2DKits.DashTime;
                fighter.Cooldowns[4] = fighter.Durations[4] = Astella2DKits.DashCooldown * _mods.DashCooldown;
                Flash(fighter.Body.position, .45f, new Color(.48f, .80f, 1f, .6f));
                return true;
            }

            var kit = fighter.Kit;
            var spec = kit.Skill(skillSlot);
            if (skillSlot == 3 && fighter.Ultimate < Astella2DKits.UltimateCost) return false;
            Vector2 pos = fighter.Body.position;
            float bossDist = NearestBossDistance(pos, out Vector2 targetBossPos);
            if (spec.NeedsRange && bossDist > spec.Range) return false;

            float cd = skillSlot == 3 ? 0f : spec.Cooldown * (skillSlot == 0 ? 1f : _mods.Cooldown);
            fighter.Cooldowns[skillSlot] = cd;
            if (cd > 0f) fighter.Durations[skillSlot] = cd;
            fighter.Ultimate = skillSlot == 3 ? 0f : Mathf.Min(Astella2DKits.UltimateCost, fighter.Ultimate + _mods.UltimateGain *
                (skillSlot == 0 ? Astella2DKits.UltimatePerBasic : skillSlot == 1 ? Astella2DKits.UltimatePerPrimary : 0f));

            if (spec.IsTaunt)
            {
                _aggroIndex = partySlot;
                _feedback.Number(pos + Vector2.up * 1.4f, "도발!", new Color(.65f, .85f, 1f), 24);
            }
            if (spec.IsCounter && _counterTime > 0f)
            {
                if (TryTriggerCounter(fighter, spec.Range + 1.2f))
                    fighter.Ultimate = Mathf.Min(Astella2DKits.UltimateCost, fighter.Ultimate + Astella2DKits.UltimatePerCounter * _mods.UltimateGain);
            }
            if (spec.Damage > 0f)
            {
                bool isBack = spec.BackAttackBonus && Astella2DCombatRules.IsBackAttack(
                    pos.x, pos.y, _bossPos.x, _bossPos.y,
                    _bossFacing.x, _bossFacing.y / IsoYScale, 65f, IsoYScale);
                float mult = _mods.Damage * (fighter.EmpowerTime > 0f ? 1f + fighter.Empower : 1f)
                    * (isBack ? Astella2DKits.BackAttackMultiplier : 1f)
                    * (_groggyTime > 0f ? Astella2DKits.GroggyDamageMultiplier : 1f);
                float damage = spec.Damage * mult;
                float stagger = spec.Stagger * (1f + (_mods.Damage - 1f) * .5f);
                if (spec.Delay > 0f)
                {
                    AddBlast(targetBossPos + UnityEngine.Random.insideUnitCircle * .35f, spec.Delay, damage, stagger, skillSlot == 3 ? 2.6f : 1.7f);
                    Projectile(pos + Vector2.up * .7f, targetBossPos + Vector2.up * .7f, Violet, .3f);
                }
                else
                {
                    if (kit.Ranged) Projectile(pos + Vector2.up * .7f, targetBossPos + Vector2.up * 1.1f, RoleColor(kit.Role, .95f), skillSlot == 0 ? .2f : .26f);
                    else Slash(skillSlot, targetBossPos);
                    if (isBack) BackAttacksLanded++;
                    HitBoss(damage, stagger, skillSlot > 0, true, isBack, targetBossPos);
                }
            }
            if (spec.PartyHeal > 0f || spec.Revive)
            {
                foreach (var member in _party)
                {
                    if (member.Hp <= 0f)
                    {
                        if (!spec.Revive || member == fighter) continue;
                        member.Hp = member.MaxHp * Astella2DKits.ReviveHealth; member.MarkerState = -1;
                        _feedback.Number(member.Body.position + Vector2.up * 1.4f, "소생", new Color(.6f, 1f, .8f), 24);
                    }
                    else if (spec.PartyHeal > 0f) Heal(member, member.MaxHp * spec.PartyHeal);
                    Flash(member.Body.position, .6f, new Color(.35f, .95f, .73f, .6f));
                }
            }
            if (spec.SelfHeal > 0f) Heal(fighter, fighter.MaxHp * spec.SelfHeal);
            if (spec.Guard > 0f)
            {
                foreach (var member in _party)
                {
                    if (member.Hp <= 0f || (!spec.GuardParty && member != fighter)) continue;
                    member.Guard = Mathf.Max(member.GuardTime > 0f ? member.Guard : 0f, spec.Guard);
                    member.GuardTime = Mathf.Max(member.GuardTime, spec.GuardTime);
                    member.MarkerState = -1;
                }
            }
            if (spec.Empower > 0f) { fighter.Empower = Mathf.Max(fighter.Empower, spec.Empower); fighter.EmpowerTime = Mathf.Max(fighter.EmpowerTime, spec.EmpowerTime); }
            if (spec.Leap > 0f)
            {
                fighter.DashDir = IsoGroundDirection(pos - _bossPos);
                if (fighter.DashDir.sqrMagnitude < .01f) fighter.DashDir = Vector2.down;
                fighter.DashTime = spec.Leap / Astella2DKits.DashSpeed;
            }
            return true;
        }

        private void BroadcastMultiplayer(float dt)
        {
            if (!IsNetHost || _net.Peers.Count == 0) return;
            _hostBroadcastTimer += dt;
            if (!Running && !Finished)
            {
                if (_hostBroadcastTimer < .22f) return;
                _hostBroadcastTimer = 0f;
                _net.BroadcastLobby(BuildLobbyState());
                return;
            }
            if (_hostBroadcastTimer < .04f) return; // 25Hz world snapshots
            _hostBroadcastTimer = 0f;
            _net.BroadcastSnapshot(BuildWorldSnapshot());
        }

        private NetLobbyState BuildLobbyState()
        {
            var lobby = new NetLobbyState
            {
                SelectedStage = (byte)SelectedStage,
                SingleStageMode = _singleStageMode,
                MatchRunning = Running
            };
            lobby.Slots[0].Occupied = true;
            lobby.Slots[0].IsHost = true;
            lobby.Slots[0].IsAi = false;
            lobby.Slots[0].CharacterIndex = (byte)SelectedCharacter;
            lobby.Slots[0].Name = "방장";
            var humanUsed = new HashSet<int> { SelectedCharacter };
            foreach (var p in _net.Peers.Values) humanUsed.Add(Mathf.Clamp(p.CharacterIndex, 0, Astella2DRoster.All.Count - 1));
            var aiCandidates = new List<int>(PartyFor(SelectedCharacter, humanUsed));
            int aiCursor = 0;
            for (int s = 1; s < 4; s++)
            {
                if (_net.Peers.TryGetValue(s, out var peer))
                {
                    lobby.Slots[s].Occupied = true;
                    lobby.Slots[s].IsHost = false;
                    lobby.Slots[s].IsAi = false;
                    lobby.Slots[s].CharacterIndex = peer.CharacterIndex;
                    lobby.Slots[s].Name = peer.Name;
                }
                else if (_roomAiSlots[s])
                {
                    int aiChar = aiCursor < aiCandidates.Count ? aiCandidates[aiCursor++] : (s % Astella2DRoster.All.Count);
                    lobby.Slots[s].Occupied = true;
                    lobby.Slots[s].IsHost = false;
                    lobby.Slots[s].IsAi = true;
                    lobby.Slots[s].CharacterIndex = (byte)aiChar;
                    lobby.Slots[s].Name = "AI 동료";
                }
            }
            return lobby;
        }

        private NetWorldSnapshot BuildWorldSnapshot()
        {
            var snap = new NetWorldSnapshot
            {
                Tick = ++_hostSnapshotTick,
                Encounter = (byte)_encounter,
                Running = Running,
                Finished = Finished,
                Won = Won,
                Phase2 = _phase2,
                RevivesLeft = (byte)Mathf.Clamp(_revivesLeft, 0, 255),
                AggroIndex = (byte)Mathf.Clamp(_aggroIndex, 0, 3),
                BossHp = _bossHp,
                BossMaxHp = _bossMax,
                BossX = _bossPos.x,
                BossY = _bossPos.y,
                BossFacingX = _bossFacing.x,
                BossFacingY = _bossFacing.y,
                BossMoving = _hazards.Count > 0 && _groggyTime <= 0f,
                GroggyTime = _groggyTime,
                HasTwin = _twinArt != null,
                TwinX = _twinPos.x,
                TwinY = _twinPos.y,
                TwinFacingX = _twinFacing.x,
                TwinFacingY = _twinFacing.y,
                TwinMoving = _twinArt != null && _hazards.Count > 0,

                CounterActive = _counterTime > 0f,
                CounterDirX = _counterDir.x,
                CounterDirY = _counterDir.y,
                CounterTime = _counterTime,
                CounterDuration = _counterDuration,

                StaggerActive = _staggerActive,
                StaggerProgress = StaggerProgress,
                StaggerTime = _staggerTime,
                StaggerDuration = _staggerDuration,

                StackActive = _stackActive && _stackTarget != null,
                StackX = _stackTarget != null ? _stackTarget.Body.position.x : 0f,
                StackY = _stackTarget != null ? _stackTarget.Body.position.y : 0f,
                StackRadius = _stackRadius,
                StackRatio = _stackDuration > 0f ? Mathf.Clamp01(_stackTime / _stackDuration) : 0f,
                StackTime = _stackTime,
                StackDuration = _stackDuration,

                SafeZoneActive = _safeZoneActive,
                SafeProgress = _safeZoneDuration > 0f ? 1f - Mathf.Clamp01(_safeZoneTime / _safeZoneDuration) : 0f,
                SafeTime = _safeZoneTime,
                SafeDuration = _safeZoneDuration,
                SafeRadius = _safeZoneRadius,
                SafeX0 = _safeCenters[0].x,
                SafeY0 = _safeCenters[0].y,
                SafeX1 = _safeCenters[1].x,
                SafeY1 = _safeCenters[1].y,

                TetherActive = _tetherActive && _tetherA != null && _tetherB != null,
                TetherAX = _tetherA != null ? _tetherA.Body.position.x : 0f,
                TetherAY = _tetherA != null ? _tetherA.Body.position.y : 0f,
                TetherBX = _tetherB != null ? _tetherB.Body.position.x : 0f,
                TetherBY = _tetherB != null ? _tetherB.Body.position.y : 0f,
                TetherRatio = (_tetherActive && _tetherA != null && _tetherB != null && _tetherBreakDist > 0f)
                    ? Mathf.Clamp01(IsoDistance(_tetherA.Body.position, _tetherB.Body.position) / _tetherBreakDist) : 0f,
                TetherTime = _tetherTime,

                ScaleActive = _scaleActive,
                ScaleTime = _scaleTime,
                ScaleDuration = _scaleDuration,

                CountersLanded = CountersLanded,
                StaggersCleared = StaggersCleared,
                BackAttacksLanded = BackAttacksLanded,
                GimmicksCleared = GimmicksCleared,
                Notice = _notice ?? "",
                ResultTitle = ResultShown ? ResultTitle : "",
                ResultSummary = Finished ? ("레이드 종료 · 카운터 " + CountersLanded + " · 무력화 " + StaggersCleared + " · 백어택 " + BackAttacksLanded) : ""
            };

            if (_scaleActive)
            {
                CountScaleSides(out int l, out int r, out int c);
                snap.ScaleLeft = (byte)l; snap.ScaleRight = (byte)r; snap.ScaleCenter = (byte)c;
            }

            for (int i = 0; i < 4; i++)
            {
                var pf = snap.Party[i];
                if (i >= _party.Count || _party[i] == null) { pf.Present = false; continue; }
                var f = _party[i];
                pf.Present = true;
                pf.IsHuman = f.IsHuman;
                pf.CharacterIndex = (byte)f.Character;
                pf.X = f.Body.position.x; pf.Y = f.Body.position.y;
                pf.FacingX = f.Facing.x; pf.FacingY = f.Facing.y;
                pf.Moving = f.Moving;
                pf.Downed = f.Hp <= 0f;
                pf.Hp = f.Hp; pf.MaxHp = f.MaxHp;
                pf.Guard = f.GuardTime > 0f ? f.Guard : 0f;
                if (i == 0)
                {
                    pf.Ultimate = _ultimate; pf.DownTime = _downTime;
                    pf.Cd0 = _cooldowns[0]; pf.Cd1 = _cooldowns[1]; pf.Cd2 = _cooldowns[2]; pf.Cd3 = _cooldowns[3]; pf.Cd4 = _cooldowns[4]; pf.Cd5 = _cooldowns[5];
                    pf.Dur0 = _durations[0]; pf.Dur1 = _durations[1]; pf.Dur2 = _durations[2]; pf.Dur3 = _durations[3]; pf.Dur4 = _durations[4]; pf.Dur5 = _durations[5];
                }
                else
                {
                    pf.Ultimate = f.Ultimate; pf.DownTime = f.DownTime;
                    pf.Cd0 = f.Cooldowns[0]; pf.Cd1 = f.Cooldowns[1]; pf.Cd2 = f.Cooldowns[2]; pf.Cd3 = f.Cooldowns[3]; pf.Cd4 = f.Cooldowns[4]; pf.Cd5 = f.Cooldowns[5];
                    pf.Dur0 = f.Durations[0]; pf.Dur1 = f.Durations[1]; pf.Dur2 = f.Durations[2]; pf.Dur3 = f.Durations[3]; pf.Dur4 = f.Durations[4]; pf.Dur5 = f.Durations[5];
                }
            }

            foreach (var h in _hazards)
            {
                snap.Hazards.Add(new NetHazardSnapshot
                {
                    Shape = (byte)h.Shape,
                    CenterX = h.Center.x, CenterY = h.Center.y,
                    DirX = h.Direction.x, DirY = h.Direction.y,
                    Radius = h.Radius, Inner = h.Inner, Width = h.Width,
                    Time = h.Time, Duration = h.Duration, Name = h.Name ?? ""
                });
            }

            foreach (var t in _towers)
                snap.Towers.Add(new NetTowerSnapshot { X = t.Center.x, Y = t.Center.y, Radius = t.Radius, Soaked = t.Soaked });

            return snap;
        }

        // ---- Client Replica Loop (Presentation Only — Zero Local Authority!) ----

        private void UpdateNetClient(float dt)
        {
            ReadNetClientInput();

            // Transmit input to Host (30Hz in combat, 5Hz in lobby for character sync & keepalive)
            _clientInputTimer += dt;
            float sendInterval = _clientBattleActive ? .033f : .20f;
            if (_net.ClientAccepted && _clientInputTimer >= sendInterval)
            {
                _clientInputTimer = 0f;
                _net.SendClientInput(_clientMove.x, _clientMove.y, _clientAim.x, _clientAim.y, _clientPendingSkills);
                _clientPendingSkills = 0;
            }

            var snap = _net.LastWorldSnapshot;
            if (snap != null && (snap.Running || snap.Finished))
            {
                if (snap.Tick != _clientAppliedTick)
                {
                    _clientAppliedTick = snap.Tick;
                    ApplyClientSnapshot(snap);
                }
                InterpolateClientVisuals(dt, snap);
                UpdateCamera(dt);
                UpdateEffects(dt);
                _feedback?.Tick(dt);
            }
            else if (_clientBattleActive && _net.LastLobbyState != null && !_net.LastLobbyState.MatchRunning)
            {
                // Host returned to room lobby
                _clientBattleActive = false;
                _clientResultShown = false;
                _clientSceneEncounter = -1;
                ClearBattle();
                _menu.SetActive(true); _battleHud.SetActive(false); _outcome.Hide(); _pause.SetActive(false);
                ShowLobbyScreen(LobbyScreen.RoomLobby);
            }
            else
            {
                // Lobby preview sync with Host's selected stage & Host-assigned unique character
                if (_net.LastLobbyState != null)
                {
                    int hostStage = Mathf.Clamp(_net.LastLobbyState.SelectedStage, 0, Astella2DEncounters.Count - 1);
                    if (hostStage != SelectedStage) SelectStage(hostStage);
                    if (_net.ClientAccepted && _net.LocalSlot >= 1 && _net.LocalSlot < Astella2DNetProtocol.MaxPlayers)
                    {
                        var mySlotState = _net.LastLobbyState.Slots[_net.LocalSlot];
                        if (mySlotState.Occupied && !mySlotState.IsAi && mySlotState.CharacterIndex != SelectedCharacter)
                        {
                            ForceSelectCharacter(mySlotState.CharacterIndex);
                            _net.SetClientDesiredCharacter(mySlotState.CharacterIndex);
                        }
                    }
                }
                UpdateCamera(dt);
                RefreshMultiplayerLobbyUi();
            }
        }

        private void ReadNetClientInput()
        {
            var keys = Keyboard.current;
            if (keys == null) return;
            if (keys.escapeKey.wasPressedThisFrame && _clientBattleActive) SetPaused(!_paused);
            if (keys.f1Key.wasPressedThisFrame) _help.SetActive(!_help.activeSelf);
            if (!_clientBattleActive || _paused || !Application.isFocused) { _clientMove = Vector2.zero; return; }

            _clientMove = RaidRogue.LocalInputBindings.Movement;
            var mouse = Mouse.current;
            if (mouse != null && _camera != null && _net.LocalSlot >= 0 && _net.LocalSlot < _party.Count)
            {
                Vector2 screen = mouse.position.ReadValue();
                Vector3 p = _camera.ScreenToWorldPoint(new Vector3(screen.x, screen.y, 20));
                Vector2 delta = (Vector2)p - _party[_net.LocalSlot].Body.position;
                if (delta.sqrMagnitude > .001f) _clientAim = delta.normalized;
                if (mouse.leftButton.isPressed && !(EventSystem.current != null && EventSystem.current.IsPointerOverGameObject()))
                    _clientPendingSkills |= 1 << 0;
            }
            if (keys.jKey.isPressed) _clientPendingSkills |= 1 << 0;
            if (keys.qKey.wasPressedThisFrame) _clientPendingSkills |= 1 << 1;
            if (keys.eKey.wasPressedThisFrame) _clientPendingSkills |= 1 << 2;
            if (keys.rKey.wasPressedThisFrame) _clientPendingSkills |= 1 << 3;
            if (RaidRogue.LocalInputBindings.Pressed("Dash") || keys.spaceKey.wasPressedThisFrame) _clientPendingSkills |= 1 << 4;
            if (keys.fKey.wasPressedThisFrame) _clientPendingSkills |= 1 << 5;
        }

        private void EnsureClientBattleScene(NetWorldSnapshot snap)
        {
            int enc = Mathf.Clamp(snap.Encounter, 0, Astella2DEncounters.Count - 1);
            if (_clientBattleActive && _clientSceneEncounter == enc && _party.Count == 4 && _bossArt != null) return;

            ClearBattle();
            _clientBattleActive = true;
            _clientResultShown = false;
            _clientSceneEncounter = enc;
            _encounter = enc;
            Running = snap.Running;
            Finished = snap.Finished;
            Won = snap.Won;
            var spec = Astella2DEncounters.Get(enc);
            if (_arenaArt != null) _arenaArt.sprite = LoadArenaSprite(spec.ArenaResource);
            if (_camera != null) _camera.backgroundColor = StageBackground(enc);

            _bossPos = _clientBossTarget = new Vector2(snap.BossX, snap.BossY);
            SpawnBossActor(spec.BossId, spec.Name, _bossPos, snap.Phase2, out _bossArt, out _bossBody);
            _bossScale = 1f;
            if (snap.HasTwin && spec.IsTwinBoss)
            {
                _twinPos = _clientTwinTarget = new Vector2(snap.TwinX, snap.TwinY);
                SpawnBossActor(spec.TwinBossId, "야누스 · 오메가", _twinPos, snap.Phase2, out _twinArt, out _twinBody);
            }

            for (int i = 0; i < 4; i++)
            {
                var pf = snap.Party[i];
                int charIdx = Mathf.Clamp(pf.CharacterIndex, 0, Astella2DRoster.All.Count - 1);
                bool isLocal = i == _net.LocalSlot;
                var f = Spawn(charIdx, new Vector2(pf.X, pf.Y), isLocal);
                f.Body.bodyType = RigidbodyType2D.Kinematic; // Replica follows Host snapshot cleanly!
                f.IsHuman = pf.IsHuman;
                _clientFighterTargets[i] = new Vector2(pf.X, pf.Y);
                if (isLocal)
                {
                    _player = f;
                    var kit = f.Kit;
                    _prism.SetSkillNames(kit.Basic.Name, kit.Primary.Name, kit.Utility.Name, kit.Ultimate.Name, kit.Counter.Name);
                }
            }
            _menu.SetActive(false); _battleHud.SetActive(true); _outcome.Hide(); _pause.SetActive(false);
        }

        private void ApplyClientSnapshot(NetWorldSnapshot snap)
        {
            EnsureClientBattleScene(snap);
            Running = snap.Running;
            Finished = snap.Finished;
            Won = snap.Won;
            _phase2 = snap.Phase2;
            _bossHp = snap.BossHp; _bossMax = snap.BossMaxHp;
            _revivesLeft = snap.RevivesLeft;
            _aggroIndex = snap.AggroIndex;
            _groggyTime = snap.GroggyTime;
            _clientBossTarget = new Vector2(snap.BossX, snap.BossY);
            _bossFacing = new Vector2(snap.BossFacingX, snap.BossFacingY);
            _clientBossMoving = snap.BossMoving;
            if (snap.HasTwin)
            {
                _clientTwinTarget = new Vector2(snap.TwinX, snap.TwinY);
                _twinFacing = new Vector2(snap.TwinFacingX, snap.TwinFacingY);
                _clientTwinMoving = snap.TwinMoving;
            }
            CountersLanded = snap.CountersLanded;
            StaggersCleared = snap.StaggersCleared;
            BackAttacksLanded = snap.BackAttacksLanded;
            GimmicksCleared = snap.GimmicksCleared;
            _notice = snap.Notice;

            for (int i = 0; i < 4 && i < _party.Count; i++)
            {
                var pf = snap.Party[i];
                var f = _party[i];
                f.Hp = pf.Hp; f.MaxHp = pf.MaxHp;
                f.Guard = pf.Guard; f.GuardTime = pf.Guard > 0f ? 1f : 0f;
                f.Facing = new Vector2(pf.FacingX, pf.FacingY);
                _clientFighterTargets[i] = new Vector2(pf.X, pf.Y);
                _clientFighterMoving[i] = pf.Moving;
                if (i == _net.LocalSlot)
                {
                    _ultimate = pf.Ultimate; _downTime = pf.DownTime;
                    _clientCooldowns[0] = pf.Cd0; _clientCooldowns[1] = pf.Cd1; _clientCooldowns[2] = pf.Cd2;
                    _clientCooldowns[3] = pf.Cd3; _clientCooldowns[4] = pf.Cd4; _clientCooldowns[5] = pf.Cd5;
                    _clientDurations[0] = pf.Dur0; _clientDurations[1] = pf.Dur1; _clientDurations[2] = pf.Dur2;
                    _clientDurations[3] = pf.Dur3; _clientDurations[4] = pf.Dur4; _clientDurations[5] = pf.Dur5;
                }
            }

            // Rebuild visual-only hazards & active gimmick overlays from authoritative Host snapshot
            RebuildClientHazardsAndGimmicks(snap);

            // Show result overlay once if Host finished
            if (snap.Finished && !_clientResultShown)
            {
                _clientResultShown = true;
                _battleHud.SetActive(false);
                _outcome.ShowResult(snap.Won, snap.ResultSummary);
            }
            else if (!snap.Finished && _clientResultShown)
            {
                _clientResultShown = false;
                _outcome.Hide();
                _battleHud.SetActive(true);
            }

            RefreshClientHud(snap);
        }

        private void RebuildClientHazardsAndGimmicks(NetWorldSnapshot snap)
        {
            foreach (var h in _hazards) ReleaseHazard(h);
            _hazards.Clear();
            foreach (var nh in snap.Hazards)
            {
                var h = AddHazard((Shape)nh.Shape, new Vector2(nh.CenterX, nh.CenterY), new Vector2(nh.DirX, nh.DirY),
                    nh.Radius, nh.Inner, nh.Width, Mathf.Max(.05f, nh.Duration), nh.Name);
                h.Time = nh.Time;
                float prog = 1f - Mathf.Clamp01(nh.Time / Mathf.Max(.05f, nh.Duration));
                if (h.Progress != null) h.Progress.localScale = Vector3.one * prog;
                else SetMeshColor(h.Fill, new Color(.96f, .21f, .36f, Mathf.Lerp(.12f, .44f, prog)));
            }

            // Counter Cone
            ReleaseCounterView();
            if (snap.CounterActive)
            {
                _counterTime = snap.CounterTime; _counterDuration = snap.CounterDuration;
                _counterDir = new Vector2(snap.CounterDirX, snap.CounterDirY);
                _counterView = new GameObject("Client Counter"); _counterView.transform.SetParent(_world, false); _counterView.transform.position = _bossPos;
                var cone = new Hazard { Shape = Shape.Cone, Center = _bossPos, Direction = _counterDir, Radius = 4.4f, Width = 68f, Name = "CounterCone" };
                ShapeView(cone, CounterFill, -36, out _counterConeMesh).transform.SetParent(_counterView.transform, true);
                OutlineView(cone, CounterCyan, -35, .10f, out _counterEdgeMesh).transform.SetParent(_counterView.transform, true);
            }

            // Stagger Ring
            ReleaseStaggerView();
            if (snap.StaggerActive)
            {
                _staggerActive = true; _staggerCurrent = snap.StaggerProgress; _staggerRequired = 1f;
                _staggerTime = snap.StaggerTime; _staggerDuration = snap.StaggerDuration;
                var ring = new Hazard { Shape = Shape.Donut, Center = _bossPos, Radius = 2.6f, Inner = 2.2f, Name = "ClientStagger" };
                _staggerRingView = ShapeView(ring, StaggerPurple, -34, out _staggerRingMesh);
            }

            // Stack Share
            ReleaseStackView();
            if (snap.StackActive)
            {
                _stackActive = true; _stackTime = snap.StackTime; _stackDuration = snap.StackDuration; _stackRadius = snap.StackRadius;
                Vector2 sc = new Vector2(snap.StackX, snap.StackY);
                var sh = new Hazard { Shape = Shape.Circle, Center = sc, Radius = snap.StackRadius, Name = "ClientStack" };
                _stackView = new GameObject("Client Stack"); _stackView.transform.SetParent(_world, false); _stackView.transform.position = sc;
                ShapeView(sh, GoldStackFill, -36, out _stackFillMesh).transform.SetParent(_stackView.transform, true);
                OutlineView(sh, GoldStackEdge, -35, .10f, out _stackEdgeMesh).transform.SetParent(_stackView.transform, true);
            }

            // Towers
            ReleaseTowers();
            if (snap.Towers.Count > 0)
            {
                foreach (var nt in snap.Towers)
                {
                    Vector2 tc = new Vector2(nt.X, nt.Y);
                    var th = new Hazard { Shape = Shape.Circle, Center = tc, Radius = nt.Radius, Name = "ClientTower" };
                    var tv = new GameObject("Client Tower"); tv.transform.SetParent(_world, false); tv.transform.position = tc;
                    ShapeView(th, nt.Soaked ? SoakedGreenFill : GoldStackFill, -36, out var tf).transform.SetParent(tv.transform, true);
                    OutlineView(th, nt.Soaked ? SoakedGreenEdge : GoldStackEdge, -35, .10f, out var te).transform.SetParent(tv.transform, true);
                    _towers.Add(new Tower { Center = tc, Radius = nt.Radius, Soaked = nt.Soaked, View = tv, Fill = tf, Edge = te });
                }
            }

            // Safe Zone Wipe
            ReleaseSafeZoneView();
            if (snap.SafeZoneActive)
            {
                _safeZoneActive = true; _safeZoneTime = snap.SafeTime; _safeZoneDuration = snap.SafeDuration; _safeZoneRadius = snap.SafeRadius;
                _safeCenters[0] = new Vector2(snap.SafeX0, snap.SafeY0); _safeCenters[1] = new Vector2(snap.SafeX1, snap.SafeY1);
                _safeArenaView = new GameObject("Client SafeWipe"); _safeArenaView.transform.SetParent(_world, false);
                DiamondQuadView("CWipeFill", -15.6f, 15.6f, 15.6f, 7.8f, new Color(.92f, .12f, .28f, .16f), -42, out _safeArenaMesh).transform.SetParent(_safeArenaView.transform, true);
                for (int i = 0; i < 2; i++)
                {
                    var sh = new Hazard { Shape = Shape.Circle, Center = _safeCenters[i], Radius = snap.SafeRadius, Name = "CSafe" + i };
                    var zv = new GameObject("CSafe " + i); zv.transform.SetParent(_world, false); zv.transform.position = _safeCenters[i];
                    ShapeView(sh, SafeCyanFill, -33, out _safeZoneFills[i]).transform.SetParent(zv.transform, true);
                    OutlineView(sh, SafeCyanEdge, -32, .11f, out _safeZoneEdges[i]).transform.SetParent(zv.transform, true);
                    _safeZoneViews[i] = zv;
                }
            }

            // Tether Beam
            ReleaseTetherView();
            if (snap.TetherActive)
            {
                _tetherActive = true; _tetherTime = snap.TetherTime;
                _tetherMesh = new Mesh { name = "Client Tether" };
                _tetherView = MeshObject("Client Tether", Vector3.zero, _tetherMesh, 1200);
                Vector2 p1 = new Vector2(snap.TetherAX, snap.TetherAY + .45f);
                Vector2 p2 = new Vector2(snap.TetherBX, snap.TetherBY + .45f);
                Vector2 dir = p2 - p1; if (dir.sqrMagnitude < .0001f) dir = Vector2.right;
                Vector2 n = new Vector2(-dir.y, dir.x).normalized * .10f;
                _tetherMesh.SetVertices(new List<Vector3> { p1 + n, p1 - n, p2 - n, p2 + n });
                _tetherMesh.SetTriangles(new[] { 0, 1, 2, 0, 2, 3 }, 0);
                SetMeshColor(_tetherMesh, Color.Lerp(GoldStackEdge, SafeCyanEdge, snap.TetherRatio));
                _tetherMesh.RecalculateBounds();
            }

            // Scale Balance
            ReleaseScaleView();
            if (snap.ScaleActive)
            {
                _scaleActive = true; _scaleTime = snap.ScaleTime; _scaleDuration = snap.ScaleDuration;
                bool bal = Astella2DCombatRules.EvaluateScaleBalance(snap.ScaleLeft, snap.ScaleRight, snap.ScaleCenter);
                _scaleView = new GameObject("Client Scale"); _scaleView.transform.SetParent(_world, false);
                DiamondQuadView("CScaleL", -15.6f, -.45f, 15.6f, 7.8f, bal ? new Color(.30f, .95f, .55f, .18f) : new Color(1f, .86f, .35f, .17f), -37, out _scaleLeftMesh).transform.SetParent(_scaleView.transform, true);
                DiamondQuadView("CScaleR", .45f, 15.6f, 15.6f, 7.8f, bal ? new Color(.30f, .95f, .55f, .18f) : new Color(.55f, .85f, 1f, .17f), -37, out _scaleRightMesh).transform.SetParent(_scaleView.transform, true);
            }
        }

        private void InterpolateClientVisuals(float dt, NetWorldSnapshot snap)
        {
            var spec = Astella2DEncounters.Get(Mathf.Clamp(snap.Encounter, 0, Astella2DEncounters.Count - 1));
            float blend = 1f - Mathf.Exp(-Mathf.Max(0f, dt) * 18f);

            _bossPos = Vector2.Lerp(_bossPos, _clientBossTarget, blend);
            if (_bossBody != null) _bossBody.position = _bossPos;
            if (_bossArt != null)
            {
                _bossAnimTime += dt;
                _bossArt.sprite = Astella2DRoster.BossFrame(spec.BossId, _bossFacing, _clientBossMoving, _bossAnimTime, snap.Phase2);
                _bossArt.sortingOrder = SortOrder(_bossPos.y);
                _bossArt.color = BossVisualTint(spec);
            }
            if (_twinArt != null && snap.HasTwin)
            {
                _twinPos = Vector2.Lerp(_twinPos, _clientTwinTarget, blend);
                if (_twinBody != null) _twinBody.position = _twinPos;
                _twinAnimTime += dt;
                _twinArt.sprite = Astella2DRoster.BossFrame(spec.TwinBossId, _twinFacing, _clientTwinMoving, _twinAnimTime, snap.Phase2);
                _twinArt.sortingOrder = SortOrder(_twinPos.y);
            }

            for (int i = 0; i < _party.Count && i < 4; i++)
            {
                var f = _party[i];
                Vector2 nextPos = Vector2.Lerp(f.Body.position, _clientFighterTargets[i], blend);
                f.Body.position = nextPos;
                f.Body.transform.position = new Vector3(nextPos.x, nextPos.y, 0f);
                UpdateVisual(f, f.Facing, _clientFighterMoving[i], dt);
            }
        }

        private void RefreshClientHud(NetWorldSnapshot snap)
        {
            if (!_battleHud.activeSelf || _prism == null) return;
            var spec = Astella2DEncounters.Get(Mathf.Clamp(snap.Encounter, 0, Astella2DEncounters.Count - 1));
            string castName = snap.Hazards.Count > 0 ? snap.Hazards[0].Name : "";
            float castRem = snap.Hazards.Count > 0 ? snap.Hazards[0].Time : 0f;
            float castDur = snap.Hazards.Count > 0 ? snap.Hazards[0].Duration : 0f;
            if (snap.CounterActive) { castName = "⚔ 카운터 기회 · 정면에서 [F]!"; castRem = snap.CounterTime; castDur = snap.CounterDuration; }
            else if (snap.StaggerActive) { castName = "보라 무력화 체크 · 스킬 집중!"; castRem = snap.StaggerTime; castDur = snap.StaggerDuration; }

            string bossTitle = snap.GroggyTime > 0f ? (snap.Phase2 ? spec.Phase2Name : spec.Name) + " · 그로기 (+35%)"
                : snap.Phase2 ? spec.Phase2Name : spec.Name;
            _prism.UpdateBoss(snap.BossHp, snap.BossMaxHp, snap.Encounter + 1, bossTitle, castName, castRem, castDur);

            int local = Mathf.Clamp(_net.LocalSlot, 0, 3);
            var localPf = snap.Party[local];
            _prism.UpdatePlayer(localPf.Hp, localPf.MaxHp, localPf.Ultimate, _clientCooldowns[4], _clientDurations[4]);
            _prism.UpdateSkills(_clientCooldowns, _clientDurations, localPf.Ultimate, snap.Running && !_paused && localPf.Hp > 0f);

            if (_staggerBarRoot != null)
            {
                _staggerBarRoot.SetActive(snap.StaggerActive);
                if (snap.StaggerActive)
                {
                    _staggerBarFill.fillAmount = snap.StaggerProgress;
                    _staggerBarText.text = "보라 무력화 " + Mathf.RoundToInt(snap.StaggerProgress * 100) + "% · " + snap.StaggerTime.ToString("0.0", CultureInfo.InvariantCulture) + "초";
                }
            }
            if (_calloutRoot != null)
            {
                string callout = "";
                Color callColor = Silver;
                if (snap.CounterActive) { callout = "⚔ 카운터 기회! 보스 정면에서 [F] 적중 (" + snap.CounterTime.ToString("0.0", CultureInfo.InvariantCulture) + "s)"; callColor = CounterCyan; }
                else if (snap.SafeZoneActive) { callout = "청록 안전지대 안으로 대피! (" + snap.SafeTime.ToString("0.0", CultureInfo.InvariantCulture) + "s)"; callColor = SafeCyanEdge; }
                else if (snap.Towers.Count > 0)
                {
                    int soaked = 0; foreach (var t in snap.Towers) if (t.Soaked) soaked++;
                    callout = "황금 공명판 밟기 " + soaked + " / " + snap.Towers.Count;
                    callColor = soaked == snap.Towers.Count ? SoakedGreenEdge : GoldStackEdge;
                }
                else if (snap.ScaleActive)
                {
                    bool ok = Astella2DCombatRules.EvaluateScaleBalance(snap.ScaleLeft, snap.ScaleRight, snap.ScaleCenter);
                    callout = "천칭의 심판 · 좌 " + snap.ScaleLeft + " : 우 " + snap.ScaleRight + (ok ? " · 균형 완료!" : " · 인원을 맞추세요!") + " (" + snap.ScaleTime.ToString("0.0", CultureInfo.InvariantCulture) + "s)";
                    callColor = ok ? SoakedGreenEdge : GoldStackEdge;
                }
                else if (snap.StackActive) { callout = "황금 집합(쉐어) · 원 안으로 모이세요! (" + snap.StackTime.ToString("0.0", CultureInfo.InvariantCulture) + "s)"; callColor = GoldStackEdge; }
                else if (snap.TetherActive) { callout = "태엽 사슬 연결 · 서로 멀어져 끊으세요! (" + snap.TetherTime.ToString("0.0", CultureInfo.InvariantCulture) + "s)"; callColor = GoldStackEdge; }
                else if (snap.GroggyTime > 0f) { callout = "보스 그로기! 모든 화력 집중 · 받는 피해 +35% (" + snap.GroggyTime.ToString("0.0", CultureInfo.InvariantCulture) + "s)"; callColor = new Color(.75f, .95f, 1f); }
                bool showCall = !string.IsNullOrEmpty(callout);
                _calloutRoot.SetActive(showCall);
                if (showCall) { _calloutText.text = callout; _calloutText.color = callColor; }
            }
            if (_noticeText != null) _noticeText.text = snap.Notice;
            if (_statusText != null)
                _statusText.text = spec.Title + " · 멀티 P" + (local + 1) + " · 부활 " + snap.RevivesLeft + "회\n카운터 " + snap.CountersLanded + " · 무력화 " + snap.StaggersCleared + " · 백어택 " + snap.BackAttacksLanded;

            for (int i = 0; i < 4; i++)
            {
                var pf = snap.Party[i];
                if (!pf.Present) { _prism.UpdateParty(i, "", 0, 0, null, false); _prism.UpdatePartyExtras(i, 0f, false); continue; }
                int ci = Mathf.Clamp(pf.CharacterIndex, 0, Astella2DRoster.All.Count - 1);
                string label = i == 0 ? ("★ " + Astella2DRoster.All[ci].Name)
                    : (Astella2DRoster.All[ci].Name + (pf.IsHuman ? (" (P" + (i + 1) + ")") : ""));
                _prism.UpdateParty(i, label, pf.Hp, pf.MaxHp, Astella2DRoster.ClassIcon(ci), i == local);
                _prism.UpdatePartyExtras(i, pf.Guard, pf.Hp > 0f && i == snap.AggroIndex);
            }
        }
    }
}
