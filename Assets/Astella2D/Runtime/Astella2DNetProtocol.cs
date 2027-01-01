using System;
using System.Collections.Generic;
using System.IO;
using System.Text;

namespace Astella.TwoD
{
    public enum Astella2DNetPacketType : byte
    {
        JoinRequest = 1,
        JoinAccept = 2,
        LobbyState = 3,
        ClientInput = 4,
        WorldSnapshot = 5,
        Disconnect = 6
    }

    public sealed class NetLobbySlot
    {
        public bool Occupied;
        public bool IsHost;
        public bool IsAi;
        public byte CharacterIndex;
        public string Name = "";
    }

    public sealed class NetLobbyState
    {
        public byte SelectedStage;
        public bool SingleStageMode;
        public bool MatchRunning;
        public readonly NetLobbySlot[] Slots =
        {
            new NetLobbySlot(), new NetLobbySlot(), new NetLobbySlot(), new NetLobbySlot()
        };
    }

    public sealed class NetClientInput
    {
        public uint Sequence;
        public byte CharacterIndex;
        public float MoveX, MoveY;
        public float AimX, AimY;
        public byte SkillMask; // bit 0..5 => skills 0..5 (0 Basic, 1 Q, 2 E, 3 R, 4 Space Dash, 5 F Counter)
    }

    public sealed class NetFighterSnapshot
    {
        public bool Present;
        public bool IsHuman;
        public byte CharacterIndex;
        public float X, Y, FacingX, FacingY;
        public bool Moving, Downed;
        public float Hp, MaxHp, Guard, Ultimate, DownTime;
        public float Cd0, Cd1, Cd2, Cd3, Cd4, Cd5;
        public float Dur0, Dur1, Dur2, Dur3, Dur4, Dur5;
    }

    public sealed class NetHazardSnapshot
    {
        public byte Shape; // 0 Circle, 1 Donut, 2 Line, 3 Cone, 4 HalfPlane
        public float CenterX, CenterY, DirX, DirY, Radius, Inner, Width, Time, Duration;
        public string Name = "";
    }

    public sealed class NetTowerSnapshot
    {
        public float X, Y, Radius;
        public bool Soaked;
    }

    public sealed class NetWorldSnapshot
    {
        public uint Tick;
        public byte Encounter;
        public bool Running, Finished, Won, Phase2;
        public byte RevivesLeft;
        public byte AggroIndex;
        public float BossHp, BossMaxHp;
        public float BossX, BossY, BossFacingX, BossFacingY;
        public bool BossMoving;
        public float GroggyTime;
        public bool HasTwin;
        public float TwinX, TwinY, TwinFacingX, TwinFacingY;
        public bool TwinMoving;

        // Active gimmick summaries
        public bool CounterActive;
        public float CounterDirX, CounterDirY, CounterTime, CounterDuration;
        public bool StaggerActive;
        public float StaggerProgress, StaggerTime, StaggerDuration;
        public bool StackActive;
        public float StackX, StackY, StackRadius, StackRatio, StackTime, StackDuration;
        public bool SafeZoneActive;
        public float SafeProgress, SafeTime, SafeDuration, SafeRadius;
        public float SafeX0, SafeY0, SafeX1, SafeY1;
        public bool TetherActive;
        public float TetherAX, TetherAY, TetherBX, TetherBY, TetherRatio, TetherTime;
        public bool ScaleActive;
        public byte ScaleLeft, ScaleRight, ScaleCenter;
        public float ScaleTime, ScaleDuration;

        public int CountersLanded, StaggersCleared, BackAttacksLanded, GimmicksCleared;
        public string Notice = "";
        public string ResultTitle = "";
        public string ResultSummary = "";

        public readonly NetFighterSnapshot[] Party =
        {
            new NetFighterSnapshot(), new NetFighterSnapshot(), new NetFighterSnapshot(), new NetFighterSnapshot()
        };
        public readonly List<NetHazardSnapshot> Hazards = new List<NetHazardSnapshot>();
        public readonly List<NetTowerSnapshot> Towers = new List<NetTowerSnapshot>();
    }

    /// <summary>
    /// Compact binary codec for Astella 2D LAN/Localhost test multiplayer.
    /// Pure C# (no Unity dependency) with strict length, magic and version validation.
    /// </summary>
    public static class Astella2DNetProtocol
    {
        public const ushort Magic = 0xA2D1;
        public const byte Version = 1;
        public const int MaxPacketBytes = 4096;
        public const int MaxPlayers = 4;
        public const int TotalCharacters = 13;
        public const int MaxHazards = 16;
        public const int MaxTowers = 4;

        public static int CountFilledLobbySlots(NetLobbyState lobby)
        {
            if (lobby == null) return 0;
            int count = 0;
            for (int i = 0; i < MaxPlayers && i < lobby.Slots.Length; i++)
                if (lobby.Slots[i] != null && lobby.Slots[i].Occupied) count++;
            return count;
        }

        public static bool CanHostStartRoom(NetLobbyState lobby)
            => CountFilledLobbySlots(lobby) >= MaxPlayers;

        /// <summary>Returns the slot index (0..3) of the human player who selected characterIndex, or -1 if untaken.</summary>
        public static int FindHumanCharacterOwnerSlot(NetLobbyState lobby, byte characterIndex)
        {
            if (lobby == null) return -1;
            for (int i = 0; i < MaxPlayers && i < lobby.Slots.Length; i++)
            {
                var s = lobby.Slots[i];
                if (s != null && s.Occupied && !s.IsAi && s.CharacterIndex == characterIndex)
                    return i;
            }
            return -1;
        }

        public static bool IsCharacterTakenByOther(NetLobbyState lobby, int mySlot, byte characterIndex)
        {
            int owner = FindHumanCharacterOwnerSlot(lobby, characterIndex);
            return owner >= 0 && owner != mySlot;
        }

        public static byte FindFirstAvailableCharacter(NetLobbyState lobby, int mySlot, byte preferred, int totalCharacters = TotalCharacters)
        {
            if (totalCharacters <= 0) return 0;
            byte clamped = (byte)(preferred % totalCharacters);
            if (!IsCharacterTakenByOther(lobby, mySlot, clamped)) return clamped;
            for (int i = 0; i < totalCharacters; i++)
            {
                byte candidate = (byte)i;
                if (!IsCharacterTakenByOther(lobby, mySlot, candidate)) return candidate;
            }
            return clamped;
        }

        public static byte[] EncodeJoinRequest(byte characterIndex, string playerName)
        {
            using (var ms = new MemoryStream(64))
            using (var w = new BinaryWriter(ms, Encoding.UTF8))
            {
                WriteHeader(w, Astella2DNetPacketType.JoinRequest);
                w.Write(characterIndex);
                WriteShortString(w, playerName, 24);
                return ms.ToArray();
            }
        }

        public static bool TryDecodeJoinRequest(byte[] data, out byte characterIndex, out string playerName)
        {
            characterIndex = 0; playerName = "";
            if (!TryOpen(data, Astella2DNetPacketType.JoinRequest, out var ms, out var r)) return false;
            using (ms) using (r)
            {
                try
                {
                    characterIndex = r.ReadByte();
                    playerName = ReadShortString(r, 24);
                    return true;
                }
                catch { return false; }
            }
        }

        public static byte[] EncodeJoinAccept(bool accepted, byte assignedSlot, string message)
        {
            using (var ms = new MemoryStream(64))
            using (var w = new BinaryWriter(ms, Encoding.UTF8))
            {
                WriteHeader(w, Astella2DNetPacketType.JoinAccept);
                w.Write(accepted);
                w.Write(assignedSlot);
                WriteShortString(w, message, 64);
                return ms.ToArray();
            }
        }

        public static bool TryDecodeJoinAccept(byte[] data, out bool accepted, out byte assignedSlot, out string message)
        {
            accepted = false; assignedSlot = 0; message = "";
            if (!TryOpen(data, Astella2DNetPacketType.JoinAccept, out var ms, out var r)) return false;
            using (ms) using (r)
            {
                try
                {
                    accepted = r.ReadBoolean();
                    assignedSlot = r.ReadByte();
                    message = ReadShortString(r, 64);
                    return true;
                }
                catch { return false; }
            }
        }

        public static byte[] EncodeDisconnect(byte slot)
        {
            using (var ms = new MemoryStream(8))
            using (var w = new BinaryWriter(ms, Encoding.UTF8))
            {
                WriteHeader(w, Astella2DNetPacketType.Disconnect);
                w.Write(slot);
                return ms.ToArray();
            }
        }

        public static bool TryDecodeDisconnect(byte[] data, out byte slot)
        {
            slot = 0;
            if (!TryOpen(data, Astella2DNetPacketType.Disconnect, out var ms, out var r)) return false;
            using (ms) using (r)
            {
                try { slot = r.ReadByte(); return true; }
                catch { return false; }
            }
        }

        public static byte[] EncodeLobbyState(NetLobbyState lobby)
        {
            if (lobby == null) throw new ArgumentNullException(nameof(lobby));
            using (var ms = new MemoryStream(160))
            using (var w = new BinaryWriter(ms, Encoding.UTF8))
            {
                WriteHeader(w, Astella2DNetPacketType.LobbyState);
                w.Write(lobby.SelectedStage);
                w.Write(lobby.SingleStageMode);
                w.Write(lobby.MatchRunning);
                for (int i = 0; i < MaxPlayers; i++)
                {
                    var s = lobby.Slots[i];
                    w.Write(s.Occupied);
                    w.Write(s.IsHost);
                    w.Write(s.IsAi);
                    w.Write(s.CharacterIndex);
                    WriteShortString(w, s.Name, 24);
                }
                return ms.ToArray();
            }
        }

        public static bool TryDecodeLobbyState(byte[] data, out NetLobbyState lobby)
        {
            lobby = null;
            if (!TryOpen(data, Astella2DNetPacketType.LobbyState, out var ms, out var r)) return false;
            using (ms) using (r)
            {
                try
                {
                    var state = new NetLobbyState
                    {
                        SelectedStage = r.ReadByte(),
                        SingleStageMode = r.ReadBoolean(),
                        MatchRunning = r.ReadBoolean()
                    };
                    for (int i = 0; i < MaxPlayers; i++)
                    {
                        state.Slots[i].Occupied = r.ReadBoolean();
                        state.Slots[i].IsHost = r.ReadBoolean();
                        state.Slots[i].IsAi = r.ReadBoolean();
                        state.Slots[i].CharacterIndex = r.ReadByte();
                        state.Slots[i].Name = ReadShortString(r, 24);
                    }
                    lobby = state;
                    return true;
                }
                catch { return false; }
            }
        }

        public static byte[] EncodeClientInput(NetClientInput input)
        {
            if (input == null) throw new ArgumentNullException(nameof(input));
            using (var ms = new MemoryStream(32))
            using (var w = new BinaryWriter(ms, Encoding.UTF8))
            {
                WriteHeader(w, Astella2DNetPacketType.ClientInput);
                w.Write(input.Sequence);
                w.Write(input.CharacterIndex);
                w.Write(Sanitize(input.MoveX));
                w.Write(Sanitize(input.MoveY));
                w.Write(Sanitize(input.AimX));
                w.Write(Sanitize(input.AimY));
                w.Write(input.SkillMask);
                return ms.ToArray();
            }
        }

        public static bool TryDecodeClientInput(byte[] data, out NetClientInput input)
        {
            input = null;
            if (!TryOpen(data, Astella2DNetPacketType.ClientInput, out var ms, out var r)) return false;
            using (ms) using (r)
            {
                try
                {
                    input = new NetClientInput
                    {
                        Sequence = r.ReadUInt32(),
                        CharacterIndex = r.ReadByte(),
                        MoveX = ClampUnit(r.ReadSingle()),
                        MoveY = ClampUnit(r.ReadSingle()),
                        AimX = ClampUnit(r.ReadSingle()),
                        AimY = ClampUnit(r.ReadSingle()),
                        SkillMask = r.ReadByte()
                    };
                    return true;
                }
                catch { return false; }
            }
        }

        public static byte[] EncodeWorldSnapshot(NetWorldSnapshot s)
        {
            if (s == null) throw new ArgumentNullException(nameof(s));
            using (var ms = new MemoryStream(1200))
            using (var w = new BinaryWriter(ms, Encoding.UTF8))
            {
                WriteHeader(w, Astella2DNetPacketType.WorldSnapshot);
                w.Write(s.Tick);
                w.Write(s.Encounter);
                byte flags = 0;
                if (s.Running) flags |= 1 << 0;
                if (s.Finished) flags |= 1 << 1;
                if (s.Won) flags |= 1 << 2;
                if (s.Phase2) flags |= 1 << 3;
                if (s.BossMoving) flags |= 1 << 4;
                if (s.HasTwin) flags |= 1 << 5;
                if (s.TwinMoving) flags |= 1 << 6;
                w.Write(flags);
                w.Write(s.RevivesLeft);
                w.Write(s.AggroIndex);
                w.Write(s.BossHp); w.Write(s.BossMaxHp);
                w.Write(s.BossX); w.Write(s.BossY); w.Write(s.BossFacingX); w.Write(s.BossFacingY);
                w.Write(s.GroggyTime);
                if (s.HasTwin) { w.Write(s.TwinX); w.Write(s.TwinY); w.Write(s.TwinFacingX); w.Write(s.TwinFacingY); }

                byte gFlags = 0;
                if (s.CounterActive) gFlags |= 1 << 0;
                if (s.StaggerActive) gFlags |= 1 << 1;
                if (s.StackActive) gFlags |= 1 << 2;
                if (s.SafeZoneActive) gFlags |= 1 << 3;
                if (s.TetherActive) gFlags |= 1 << 4;
                if (s.ScaleActive) gFlags |= 1 << 5;
                w.Write(gFlags);

                if (s.CounterActive) { w.Write(s.CounterDirX); w.Write(s.CounterDirY); w.Write(s.CounterTime); w.Write(s.CounterDuration); }
                if (s.StaggerActive) { w.Write(s.StaggerProgress); w.Write(s.StaggerTime); w.Write(s.StaggerDuration); }
                if (s.StackActive) { w.Write(s.StackX); w.Write(s.StackY); w.Write(s.StackRadius); w.Write(s.StackRatio); w.Write(s.StackTime); w.Write(s.StackDuration); }
                if (s.SafeZoneActive) { w.Write(s.SafeProgress); w.Write(s.SafeTime); w.Write(s.SafeDuration); w.Write(s.SafeRadius); w.Write(s.SafeX0); w.Write(s.SafeY0); w.Write(s.SafeX1); w.Write(s.SafeY1); }
                if (s.TetherActive) { w.Write(s.TetherAX); w.Write(s.TetherAY); w.Write(s.TetherBX); w.Write(s.TetherBY); w.Write(s.TetherRatio); w.Write(s.TetherTime); }
                if (s.ScaleActive) { w.Write(s.ScaleLeft); w.Write(s.ScaleRight); w.Write(s.ScaleCenter); w.Write(s.ScaleTime); w.Write(s.ScaleDuration); }

                w.Write(s.CountersLanded); w.Write(s.StaggersCleared); w.Write(s.BackAttacksLanded); w.Write(s.GimmicksCleared);
                WriteShortString(w, s.Notice, 96);
                WriteShortString(w, s.ResultTitle, 32);
                WriteShortString(w, s.ResultSummary, 160);

                for (int i = 0; i < MaxPlayers; i++)
                {
                    var f = s.Party[i];
                    byte pf = 0;
                    if (f.Present) pf |= 1 << 0;
                    if (f.IsHuman) pf |= 1 << 1;
                    if (f.Moving) pf |= 1 << 2;
                    if (f.Downed) pf |= 1 << 3;
                    w.Write(pf);
                    if (!f.Present) continue;
                    w.Write(f.CharacterIndex);
                    w.Write(f.X); w.Write(f.Y); w.Write(f.FacingX); w.Write(f.FacingY);
                    w.Write(f.Hp); w.Write(f.MaxHp); w.Write(f.Guard); w.Write(f.Ultimate); w.Write(f.DownTime);
                    w.Write(f.Cd0); w.Write(f.Cd1); w.Write(f.Cd2); w.Write(f.Cd3); w.Write(f.Cd4); w.Write(f.Cd5);
                    w.Write(f.Dur0); w.Write(f.Dur1); w.Write(f.Dur2); w.Write(f.Dur3); w.Write(f.Dur4); w.Write(f.Dur5);
                }

                int hCount = Math.Min(MaxHazards, s.Hazards.Count);
                w.Write((byte)hCount);
                for (int i = 0; i < hCount; i++)
                {
                    var h = s.Hazards[i];
                    w.Write(h.Shape);
                    w.Write(h.CenterX); w.Write(h.CenterY); w.Write(h.DirX); w.Write(h.DirY);
                    w.Write(h.Radius); w.Write(h.Inner); w.Write(h.Width); w.Write(h.Time); w.Write(h.Duration);
                    WriteShortString(w, h.Name, 40);
                }

                int tCount = Math.Min(MaxTowers, s.Towers.Count);
                w.Write((byte)tCount);
                for (int i = 0; i < tCount; i++)
                {
                    var t = s.Towers[i];
                    w.Write(t.X); w.Write(t.Y); w.Write(t.Radius); w.Write(t.Soaked);
                }

                return ms.ToArray();
            }
        }

        public static bool TryDecodeWorldSnapshot(byte[] data, out NetWorldSnapshot snapshot)
        {
            snapshot = null;
            if (!TryOpen(data, Astella2DNetPacketType.WorldSnapshot, out var ms, out var r)) return false;
            using (ms) using (r)
            {
                try
                {
                    var s = new NetWorldSnapshot
                    {
                        Tick = r.ReadUInt32(),
                        Encounter = r.ReadByte()
                    };
                    byte flags = r.ReadByte();
                    s.Running = (flags & (1 << 0)) != 0;
                    s.Finished = (flags & (1 << 1)) != 0;
                    s.Won = (flags & (1 << 2)) != 0;
                    s.Phase2 = (flags & (1 << 3)) != 0;
                    s.BossMoving = (flags & (1 << 4)) != 0;
                    s.HasTwin = (flags & (1 << 5)) != 0;
                    s.TwinMoving = (flags & (1 << 6)) != 0;
                    s.RevivesLeft = r.ReadByte();
                    s.AggroIndex = r.ReadByte();
                    s.BossHp = r.ReadSingle(); s.BossMaxHp = r.ReadSingle();
                    s.BossX = r.ReadSingle(); s.BossY = r.ReadSingle(); s.BossFacingX = r.ReadSingle(); s.BossFacingY = r.ReadSingle();
                    s.GroggyTime = r.ReadSingle();
                    if (s.HasTwin) { s.TwinX = r.ReadSingle(); s.TwinY = r.ReadSingle(); s.TwinFacingX = r.ReadSingle(); s.TwinFacingY = r.ReadSingle(); }

                    byte gFlags = r.ReadByte();
                    s.CounterActive = (gFlags & (1 << 0)) != 0;
                    s.StaggerActive = (gFlags & (1 << 1)) != 0;
                    s.StackActive = (gFlags & (1 << 2)) != 0;
                    s.SafeZoneActive = (gFlags & (1 << 3)) != 0;
                    s.TetherActive = (gFlags & (1 << 4)) != 0;
                    s.ScaleActive = (gFlags & (1 << 5)) != 0;

                    if (s.CounterActive) { s.CounterDirX = r.ReadSingle(); s.CounterDirY = r.ReadSingle(); s.CounterTime = r.ReadSingle(); s.CounterDuration = r.ReadSingle(); }
                    if (s.StaggerActive) { s.StaggerProgress = r.ReadSingle(); s.StaggerTime = r.ReadSingle(); s.StaggerDuration = r.ReadSingle(); }
                    if (s.StackActive) { s.StackX = r.ReadSingle(); s.StackY = r.ReadSingle(); s.StackRadius = r.ReadSingle(); s.StackRatio = r.ReadSingle(); s.StackTime = r.ReadSingle(); s.StackDuration = r.ReadSingle(); }
                    if (s.SafeZoneActive) { s.SafeProgress = r.ReadSingle(); s.SafeTime = r.ReadSingle(); s.SafeDuration = r.ReadSingle(); s.SafeRadius = r.ReadSingle(); s.SafeX0 = r.ReadSingle(); s.SafeY0 = r.ReadSingle(); s.SafeX1 = r.ReadSingle(); s.SafeY1 = r.ReadSingle(); }
                    if (s.TetherActive) { s.TetherAX = r.ReadSingle(); s.TetherAY = r.ReadSingle(); s.TetherBX = r.ReadSingle(); s.TetherBY = r.ReadSingle(); s.TetherRatio = r.ReadSingle(); s.TetherTime = r.ReadSingle(); }
                    if (s.ScaleActive) { s.ScaleLeft = r.ReadByte(); s.ScaleRight = r.ReadByte(); s.ScaleCenter = r.ReadByte(); s.ScaleTime = r.ReadSingle(); s.ScaleDuration = r.ReadSingle(); }

                    s.CountersLanded = r.ReadInt32(); s.StaggersCleared = r.ReadInt32(); s.BackAttacksLanded = r.ReadInt32(); s.GimmicksCleared = r.ReadInt32();
                    s.Notice = ReadShortString(r, 96);
                    s.ResultTitle = ReadShortString(r, 32);
                    s.ResultSummary = ReadShortString(r, 160);

                    for (int i = 0; i < MaxPlayers; i++)
                    {
                        var f = s.Party[i];
                        byte pf = r.ReadByte();
                        f.Present = (pf & (1 << 0)) != 0;
                        f.IsHuman = (pf & (1 << 1)) != 0;
                        f.Moving = (pf & (1 << 2)) != 0;
                        f.Downed = (pf & (1 << 3)) != 0;
                        if (!f.Present) continue;
                        f.CharacterIndex = r.ReadByte();
                        f.X = r.ReadSingle(); f.Y = r.ReadSingle(); f.FacingX = r.ReadSingle(); f.FacingY = r.ReadSingle();
                        f.Hp = r.ReadSingle(); f.MaxHp = r.ReadSingle(); f.Guard = r.ReadSingle(); f.Ultimate = r.ReadSingle(); f.DownTime = r.ReadSingle();
                        f.Cd0 = r.ReadSingle(); f.Cd1 = r.ReadSingle(); f.Cd2 = r.ReadSingle(); f.Cd3 = r.ReadSingle(); f.Cd4 = r.ReadSingle(); f.Cd5 = r.ReadSingle();
                        f.Dur0 = r.ReadSingle(); f.Dur1 = r.ReadSingle(); f.Dur2 = r.ReadSingle(); f.Dur3 = r.ReadSingle(); f.Dur4 = r.ReadSingle(); f.Dur5 = r.ReadSingle();
                    }

                    int hCount = r.ReadByte();
                    if (hCount > MaxHazards) return false;
                    for (int i = 0; i < hCount; i++)
                    {
                        s.Hazards.Add(new NetHazardSnapshot
                        {
                            Shape = r.ReadByte(),
                            CenterX = r.ReadSingle(), CenterY = r.ReadSingle(),
                            DirX = r.ReadSingle(), DirY = r.ReadSingle(),
                            Radius = r.ReadSingle(), Inner = r.ReadSingle(), Width = r.ReadSingle(),
                            Time = r.ReadSingle(), Duration = r.ReadSingle(),
                            Name = ReadShortString(r, 40)
                        });
                    }

                    int tCount = r.ReadByte();
                    if (tCount > MaxTowers) return false;
                    for (int i = 0; i < tCount; i++)
                    {
                        s.Towers.Add(new NetTowerSnapshot
                        {
                            X = r.ReadSingle(), Y = r.ReadSingle(), Radius = r.ReadSingle(), Soaked = r.ReadBoolean()
                        });
                    }

                    snapshot = s;
                    return true;
                }
                catch { return false; }
            }
        }

        public static bool TryPeekPacketType(byte[] data, out Astella2DNetPacketType type)
        {
            type = 0;
            if (data == null || data.Length < 4 || data.Length > MaxPacketBytes) return false;
            ushort magic = (ushort)(data[0] | (data[1] << 8));
            if (magic != Magic || data[2] != Version) return false;
            type = (Astella2DNetPacketType)data[3];
            return Enum.IsDefined(typeof(Astella2DNetPacketType), type);
        }

        private static void WriteHeader(BinaryWriter w, Astella2DNetPacketType type)
        {
            w.Write(Magic);
            w.Write(Version);
            w.Write((byte)type);
        }

        private static bool TryOpen(byte[] data, Astella2DNetPacketType expected, out MemoryStream ms, out BinaryReader r)
        {
            ms = null; r = null;
            if (!TryPeekPacketType(data, out var actual) || actual != expected) return false;
            ms = new MemoryStream(data, 4, data.Length - 4, false);
            r = new BinaryReader(ms, Encoding.UTF8);
            return true;
        }

        private static void WriteShortString(BinaryWriter w, string value, int maxBytes)
        {
            if (string.IsNullOrEmpty(value)) { w.Write((byte)0); return; }
            byte[] bytes = Encoding.UTF8.GetBytes(value);
            int len = Math.Min(bytes.Length, Math.Min(255, maxBytes));
            // Avoid cutting in the middle of a multi-byte UTF-8 sequence.
            while (len > 0 && len < bytes.Length && (bytes[len] & 0xC0) == 0x80) len--;
            w.Write((byte)len);
            if (len > 0) w.Write(bytes, 0, len);
        }

        private static string ReadShortString(BinaryReader r, int maxBytes)
        {
            int len = r.ReadByte();
            if (len > maxBytes) throw new InvalidDataException("String exceeds protocol limit.");
            if (len == 0) return "";
            byte[] bytes = r.ReadBytes(len);
            if (bytes.Length != len) throw new EndOfStreamException();
            return Encoding.UTF8.GetString(bytes);
        }

        private static float Sanitize(float v) => float.IsNaN(v) || float.IsInfinity(v) ? 0f : v;
        private static float ClampUnit(float v)
        {
            if (float.IsNaN(v) || float.IsInfinity(v)) return 0f;
            return v < -1f ? -1f : v > 1f ? 1f : v;
        }
    }
}
