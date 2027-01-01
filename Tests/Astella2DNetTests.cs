using System;
using System.Collections.Generic;
using System.Net;
using System.Net.Sockets;
using System.Threading;
using Astella.TwoD;

static class Astella2DNetTests
{
    static int _failures;

    static void Assert(bool condition, string message)
    {
        if (condition) return;
        Console.Error.WriteLine("FAIL: " + message);
        _failures++;
    }

    static bool Near(float a, float b, float eps = .001f) => Math.Abs(a - b) <= eps;

    static void TestProtocolRoundTrips()
    {
        // 1. JoinRequest & Korean UTF-8 safe truncation
        byte[] jr = Astella2DNetProtocol.EncodeJoinRequest(12, "이리스테스터긴이름테스트문자열입니다");
        Assert(Astella2DNetProtocol.TryPeekPacketType(jr, out var t) && t == Astella2DNetPacketType.JoinRequest, "JoinRequest peek");
        Assert(Astella2DNetProtocol.TryDecodeJoinRequest(jr, out byte ci, out string name), "JoinRequest decode");
        Assert(ci == 12 && name.StartsWith("이리스", StringComparison.Ordinal) && !name.Contains("\uFFFD"), "JoinRequest UTF-8 preserved without broken surrogates");

        // 2. JoinAccept
        byte[] ja = Astella2DNetProtocol.EncodeJoinAccept(true, 2, "P3 참가 완료");
        Assert(Astella2DNetProtocol.TryDecodeJoinAccept(ja, out bool ok, out byte slot, out string msg), "JoinAccept decode");
        Assert(ok && slot == 2 && msg == "P3 참가 완료", "JoinAccept values");

        // 3. Disconnect
        byte[] dc = Astella2DNetProtocol.EncodeDisconnect(3);
        Assert(Astella2DNetProtocol.TryDecodeDisconnect(dc, out byte dSlot) && dSlot == 3, "Disconnect round-trip");

        // 4. LobbyState (including Host star role, IsAi flag, and 4-player readiness gate)
        var lobby = new NetLobbyState { SelectedStage = 0, SingleStageMode = false, MatchRunning = false };
        lobby.Slots[0].Occupied = true; lobby.Slots[0].IsHost = true; lobby.Slots[0].IsAi = false; lobby.Slots[0].CharacterIndex = 7; lobby.Slots[0].Name = "방장";
        lobby.Slots[1].Occupied = true; lobby.Slots[1].IsHost = false; lobby.Slots[1].IsAi = false; lobby.Slots[1].CharacterIndex = 12; lobby.Slots[1].Name = "이리스";
        lobby.Slots[2].Occupied = true; lobby.Slots[2].IsHost = false; lobby.Slots[2].IsAi = true; lobby.Slots[2].CharacterIndex = 0; lobby.Slots[2].Name = "AI 동료";
        Assert(Astella2DNetProtocol.CountFilledLobbySlots(lobby) == 3 && !Astella2DNetProtocol.CanHostStartRoom(lobby), "Room with 3/4 slots cannot start yet");
        byte[] lb = Astella2DNetProtocol.EncodeLobbyState(lobby);
        Assert(Astella2DNetProtocol.TryDecodeLobbyState(lb, out var dl), "LobbyState decode");
        Assert(dl.SelectedStage == 0 && !dl.SingleStageMode && !dl.MatchRunning, "LobbyState defaults to Stage 1");
        Assert(dl.Slots[0].Occupied && dl.Slots[0].IsHost && !dl.Slots[0].IsAi && dl.Slots[0].Name == "방장", "LobbyState slot 0 Host");
        Assert(dl.Slots[1].Occupied && !dl.Slots[1].IsHost && !dl.Slots[1].IsAi && dl.Slots[1].CharacterIndex == 12 && dl.Slots[1].Name == "이리스", "LobbyState slot 1 human");
        Assert(dl.Slots[2].Occupied && !dl.Slots[2].IsHost && dl.Slots[2].IsAi && dl.Slots[2].Name == "AI 동료", "LobbyState slot 2 AI");
        Assert(!dl.Slots[3].Occupied, "LobbyState slot 3 open");
        dl.Slots[3].Occupied = true;
        Assert(Astella2DNetProtocol.CountFilledLobbySlots(dl) == 4 && Astella2DNetProtocol.CanHostStartRoom(dl), "Room with 4/4 slots enables Game Start");

        // 5. ClientInput with NaN / Inf / out-of-range sanitization
        byte[] inpBytes = Astella2DNetProtocol.EncodeClientInput(new NetClientInput
        {
            Sequence = 42,
            CharacterIndex = 12,
            MoveX = float.NaN,
            MoveY = 9.5f,
            AimX = float.PositiveInfinity,
            AimY = -3.2f,
            SkillMask = 0b0010_0101
        });
        Assert(Astella2DNetProtocol.TryDecodeClientInput(inpBytes, out var dinp), "ClientInput decode");
        Assert(dinp.Sequence == 42 && dinp.CharacterIndex == 12 && dinp.SkillMask == 0b0010_0101, "ClientInput fields");
        Assert(Near(dinp.MoveX, 0f) && Near(dinp.MoveY, 1f) && Near(dinp.AimX, 0f) && Near(dinp.AimY, -1f), "ClientInput NaN/Inf/ClampUnit");

        // 6. WorldSnapshot (Twin Boss + Phase 2 + all 6 gimmicks + hazards + towers)
        var snap = new NetWorldSnapshot
        {
            Tick = 777, Encounter = 5, Running = true, Finished = false, Won = false, Phase2 = true,
            RevivesLeft = 2, AggroIndex = 1, BossHp = 12345.5f, BossMaxHp = 24000f,
            BossX = -2.4f, BossY = .85f, BossFacingX = .7f, BossFacingY = -.7f, BossMoving = true, GroggyTime = 3.2f,
            HasTwin = true, TwinX = 2.6f, TwinY = .75f, TwinFacingX = -.6f, TwinFacingY = -.8f, TwinMoving = true,
            CounterActive = true, CounterDirX = 0f, CounterDirY = -1f, CounterTime = 1.1f, CounterDuration = 1.6f,
            StaggerActive = true, StaggerProgress = .65f, StaggerTime = 4.2f, StaggerDuration = 7.5f,
            StackActive = true, StackX = 1.2f, StackY = -1.5f, StackRadius = 2.6f, StackRatio = .4f, StackTime = 1.8f, StackDuration = 3.0f,
            SafeZoneActive = true, SafeProgress = .5f, SafeTime = 2.0f, SafeDuration = 4.0f, SafeRadius = 2.4f, SafeX0 = -4f, SafeY0 = 1f, SafeX1 = 4f, SafeY1 = -1f,
            TetherActive = true, TetherAX = -3f, TetherAY = 0f, TetherBX = 3f, TetherBY = 0f, TetherRatio = .8f, TetherTime = 2.5f,
            ScaleActive = true, ScaleLeft = 2, ScaleRight = 2, ScaleCenter = 0, ScaleTime = 3.1f, ScaleDuration = 5.0f,
            CountersLanded = 3, StaggersCleared = 2, BackAttacksLanded = 11, GimmicksCleared = 7,
            Notice = "⚔ 카운터 성공! 그로기 5초", ResultTitle = "", ResultSummary = ""
        };
        for (int i = 0; i < 4; i++)
        {
            snap.Party[i].Present = true;
            snap.Party[i].IsHuman = i < 2;
            snap.Party[i].CharacterIndex = (byte)(i * 3);
            snap.Party[i].X = i - 1.5f; snap.Party[i].Y = -2f;
            snap.Party[i].Hp = 800f + i * 50f; snap.Party[i].MaxHp = 1000f;
            snap.Party[i].Ultimate = 75f; snap.Party[i].Cd1 = 2.5f; snap.Party[i].Dur1 = 5.0f;
        }
        snap.Hazards.Add(new NetHazardSnapshot { Shape = 4, CenterX = 0, CenterY = 0, DirX = 1, DirY = 0, Radius = 14f, Time = 1.2f, Duration = 2.0f, Name = "반쪽의 막" });
        snap.Towers.Add(new NetTowerSnapshot { X = -4f, Y = 1.5f, Radius = 1.5f, Soaked = true });
        snap.Towers.Add(new NetTowerSnapshot { X = 4f, Y = -1.5f, Radius = 1.5f, Soaked = false });

        byte[] sb = Astella2DNetProtocol.EncodeWorldSnapshot(snap);
        Assert(sb.Length < Astella2DNetProtocol.MaxPacketBytes, "WorldSnapshot fits inside MaxPacketBytes");
        Assert(Astella2DNetProtocol.TryDecodeWorldSnapshot(sb, out var ds), "WorldSnapshot decode");
        Assert(ds.Tick == 777 && ds.Encounter == 5 && ds.Running && ds.Phase2 && ds.HasTwin && ds.AggroIndex == 1, "WorldSnapshot core flags");
        Assert(Near(ds.BossHp, 12345.5f) && Near(ds.TwinX, 2.6f) && Near(ds.GroggyTime, 3.2f), "WorldSnapshot boss + twin");
        Assert(ds.CounterActive && ds.StaggerActive && ds.StackActive && ds.SafeZoneActive && ds.TetherActive && ds.ScaleActive, "WorldSnapshot all 6 gimmicks");
        Assert(ds.ScaleLeft == 2 && ds.ScaleRight == 2 && ds.CountersLanded == 3 && ds.BackAttacksLanded == 11, "WorldSnapshot counters & scale");
        Assert(ds.Notice == "⚔ 카운터 성공! 그로기 5초", "WorldSnapshot Korean notice");
        Assert(ds.Party[1].IsHuman && !ds.Party[2].IsHuman && ds.Party[1].CharacterIndex == 3 && Near(ds.Party[1].Cd1, 2.5f), "WorldSnapshot party slots");
        Assert(ds.Hazards.Count == 1 && ds.Hazards[0].Shape == 4 && ds.Hazards[0].Name == "반쪽의 막", "WorldSnapshot hazards");
        Assert(ds.Towers.Count == 2 && ds.Towers[0].Soaked && !ds.Towers[1].Soaked, "WorldSnapshot towers");
    }

    static void TestMalformedPackets()
    {
        Assert(!Astella2DNetProtocol.TryPeekPacketType(null, out _), "null packet rejected");
        Assert(!Astella2DNetProtocol.TryPeekPacketType(new byte[0], out _), "empty packet rejected");
        Assert(!Astella2DNetProtocol.TryPeekPacketType(new byte[] { 0x00, 0x00, 1, 1 }, out _), "bad magic rejected");
        Assert(!Astella2DNetProtocol.TryPeekPacketType(new byte[] { 0xD1, 0xA2, 99, 1 }, out _), "bad version rejected");
        Assert(!Astella2DNetProtocol.TryPeekPacketType(new byte[] { 0xD1, 0xA2, 1, 250 }, out _), "unknown packet type rejected");
        Assert(!Astella2DNetProtocol.TryPeekPacketType(new byte[Astella2DNetProtocol.MaxPacketBytes + 1], out _), "oversized packet rejected");

        // Truncated valid header
        byte[] truncated = new byte[] { 0xD1, 0xA2, 1, (byte)Astella2DNetPacketType.WorldSnapshot, 0, 1 };
        Assert(!Astella2DNetProtocol.TryDecodeWorldSnapshot(truncated, out _), "truncated snapshot rejected");

        // Wrong packet type decode
        byte[] dc = Astella2DNetProtocol.EncodeDisconnect(1);
        Assert(!Astella2DNetProtocol.TryDecodeClientInput(dc, out _), "mismatched packet type rejected");
    }

    static void Pump(params Astella2DNetTransport[] nodes)
    {
        for (int step = 0; step < 25; step++)
        {
            foreach (var n in nodes) n.Poll(.016f);
            Thread.Sleep(2);
        }
    }

    static void TestLiveUdpLoopbackSession()
    {
        var peerEvents = new List<int>();
        using (var host = new Astella2DNetTransport())
        using (var c1 = new Astella2DNetTransport())
        using (var c2 = new Astella2DNetTransport())
        {
            Assert(host.StartHost(0), "Host starts on ephemeral UDP port");
            Assert(host.BoundPort > 0 && host.Mode == Astella2DNetMode.Host && host.LocalSlot == 0, "Host state initialized");

            Assert(c1.StartClient("127.0.0.1", host.BoundPort, 12, "이리스P2"), "Client 1 starts");
            Assert(c2.StartClient("127.0.0.1", host.BoundPort, 7, "용창사P3"), "Client 2 starts");

            for (int step = 0; step < 30; step++)
            {
                host.Poll(.016f, slot => peerEvents.Add(slot));
                c1.Poll(.016f);
                c2.Poll(.016f);
                if (c1.ClientAccepted && c2.ClientAccepted && host.Peers.Count == 2) break;
                Thread.Sleep(4);
            }

            Assert(c1.ClientAccepted && c2.ClientAccepted, "Both clients accepted by Host over live UDP");
            Assert(host.Peers.Count == 2, "Host tracks 2 remote peers");
            Assert(c1.LocalSlot != c2.LocalSlot && c1.LocalSlot >= 1 && c2.LocalSlot >= 1, "Clients received distinct slots 1..2");

            // Idempotent JoinRequest retry from same UDP socket should NOT consume a 3rd slot!
            int beforePeers = host.Peers.Count;
            using (var rawClient = new UdpClient(0))
            {
                // Send malformed garbage to Host — must be silently ignored without crashing or altering peers.
                byte[] garbage = { 0xFF, 0x00, 0x13, 0x37, 0x99 };
                rawClient.Send(garbage, garbage.Length, new IPEndPoint(IPAddress.Loopback, host.BoundPort));
            }
            Pump(host, c1, c2);
            Assert(host.Peers.Count == beforePeers, "Garbage UDP packet does not corrupt Host peers");

            // Client 1 sends input with skill bits -> Host latches PendingSkillMask and consumes once
            c1.SendClientInput(.5f, -.5f, 1f, 0f, (byte)((1 << 1) | (1 << 5))); // Q + Counter F
            Pump(host, c1, c2);
            byte latched = host.ConsumePendingSkills(c1.LocalSlot);
            Assert((latched & (1 << 1)) != 0 && (latched & (1 << 5)) != 0, "Host latched Client 1 Q & Counter skill bits");
            Assert(host.ConsumePendingSkills(c1.LocalSlot) == 0, "PendingSkillMask cleared after single consumption");

            // Host broadcasts WorldSnapshot tick 10 -> both clients receive it
            var snap10 = new NetWorldSnapshot { Tick = 10, Encounter = 2, Running = true, BossHp = 15000f, BossMaxHp = 20000f };
            snap10.Party[0].Present = true; snap10.Party[0].IsHuman = true;
            snap10.Party[c1.LocalSlot].Present = true; snap10.Party[c1.LocalSlot].IsHuman = true; snap10.Party[c1.LocalSlot].CharacterIndex = 12;
            host.BroadcastSnapshot(snap10);
            Pump(host, c1, c2);
            Assert(c1.LastWorldSnapshot != null && c1.LastWorldSnapshot.Tick == 10 && Near(c1.LastWorldSnapshot.BossHp, 15000f), "Client 1 received snapshot tick 10");
            Assert(c2.LastWorldSnapshot != null && c2.LastWorldSnapshot.Tick == 10, "Client 2 received snapshot tick 10");

            // Out-of-order older snapshot tick 5 must be rejected by clients!
            var snap5 = new NetWorldSnapshot { Tick = 5, Encounter = 2, Running = true, BossHp = 19999f, BossMaxHp = 20000f };
            host.BroadcastSnapshot(snap5);
            Pump(host, c1, c2);
            Assert(c1.LastSnapshotTick == 10 && Near(c1.LastWorldSnapshot.BossHp, 15000f), "Stale snapshot tick 5 rejected by Client 1");

            // Host returns to lobby (MatchRunning = false) -> clients clear stale WorldSnapshot and see LobbyState!
            var returnLobby = new NetLobbyState { SelectedStage = 3, MatchRunning = false };
            host.BroadcastLobby(returnLobby);
            Pump(host, c1, c2);
            Assert(c1.LastLobbyState != null && c1.LastLobbyState.SelectedStage == 3 && c1.LastWorldSnapshot == null, "Client 1 cleared stale snapshot upon Host lobby return");

            // Client 2 disconnects cleanly -> Host frees Client 2's slot and triggers onPeerChanged for AI takeover!
            int c2Slot = c2.LocalSlot;
            peerEvents.Clear();
            c2.Stop();
            for (int step = 0; step < 25; step++)
            {
                host.Poll(.016f, slot => peerEvents.Add(slot));
                if (!host.Peers.ContainsKey(c2Slot)) break;
                Thread.Sleep(4);
            }
            Assert(!host.Peers.ContainsKey(c2Slot) && host.Peers.Count == 1, "Host removed disconnected Client 2 cleanly");
            Assert(peerEvents.Contains(c2Slot), "Host fired onPeerChanged for AI replacement handoff");
        }

        // Verify 4-player max room cap: Host + 3 clients accepted, 4th client (5th player) rejected cleanly!
        using (var host = new Astella2DNetTransport())
        using (var p2 = new Astella2DNetTransport())
        using (var p3 = new Astella2DNetTransport())
        using (var p4 = new Astella2DNetTransport())
        using (var p5 = new Astella2DNetTransport())
        {
            Assert(host.StartHost(0), "4P cap test host starts");
            Assert(p2.StartClient("127.0.0.1", host.BoundPort, 1, "P"), "P2 joins");
            Assert(p3.StartClient("127.0.0.1", host.BoundPort, 2, "P"), "P3 joins");
            Assert(p4.StartClient("127.0.0.1", host.BoundPort, 3, "P"), "P4 joins");
            Pump(host, p2, p3, p4);
            Assert(p2.ClientAccepted && p3.ClientAccepted && p4.ClientAccepted && host.Peers.Count == 3, "Host accepts up to 4 total players (Host + 3 guests)");

            Assert(p5.StartClient("127.0.0.1", host.BoundPort, 4, "P"), "P5 attempts join");
            Pump(host, p2, p3, p4, p5);
            Assert(!p5.ClientAccepted && p5.Mode == Astella2DNetMode.Offline && host.Peers.Count == 3, "5th player rejected cleanly when room is full (4/4)");
        }
    }

    static void TestNoDuplicateClassSelection()
    {
        // Pure protocol helper checks
        var lobby = new NetLobbyState();
        lobby.Slots[0].Occupied = true; lobby.Slots[0].IsHost = true; lobby.Slots[0].CharacterIndex = 0;
        lobby.Slots[1].Occupied = true; lobby.Slots[1].IsHost = false; lobby.Slots[1].CharacterIndex = 7;
        lobby.Slots[2].Occupied = true; lobby.Slots[2].IsAi = true; lobby.Slots[2].CharacterIndex = 3; // AI slot does NOT block human picking 3
        Assert(Astella2DNetProtocol.IsCharacterTakenByOther(lobby, 1, 0), "P2 sees Host's class 0 as taken");
        Assert(!Astella2DNetProtocol.IsCharacterTakenByOther(lobby, 1, 7), "P2's own class 7 is not taken by other");
        Assert(!Astella2DNetProtocol.IsCharacterTakenByOther(lobby, 1, 3), "AI placeholder class 3 can be taken by human");
        Assert(Astella2DNetProtocol.FindFirstAvailableCharacter(lobby, 2, 0) == 1, "Fallback skips taken class 0 -> assigns 1");

        // Live UDP host-authoritative duplicate prevention
        using (var host = new Astella2DNetTransport())
        using (var p2 = new Astella2DNetTransport())
        using (var p3 = new Astella2DNetTransport())
        {
            Assert(host.StartHost(0, 0), "Host starts with Guardian (0)");
            // P2 requests Guardian (0) which Host already owns -> Host must auto-assign a unique free class != 0!
            Assert(p2.StartClient("127.0.0.1", host.BoundPort, 0, "P2"), "P2 joins requesting duplicate class 0");
            Pump(host, p2);
            Assert(p2.ClientAccepted && host.Peers.ContainsKey(p2.LocalSlot), "P2 accepted");
            byte p2Char = host.Peers[p2.LocalSlot].CharacterIndex;
            Assert(p2Char != 0, "Host auto-assigned P2 a non-duplicate class (!= 0), got " + p2Char);

            // Host cannot switch to P2's class!
            Assert(!host.TrySetHostCharacter(p2Char), "Host blocked from duplicating P2's class");
            Assert(host.HostCharacterIndex == 0, "Host keeps original class 0");

            // P3 joins requesting P2's class -> Host assigns another distinct class (!= 0 && != p2Char)
            Assert(p3.StartClient("127.0.0.1", host.BoundPort, p2Char, "P3"), "P3 joins requesting P2's class");
            Pump(host, p2, p3);
            Assert(p3.ClientAccepted && host.Peers.ContainsKey(p3.LocalSlot), "P3 accepted");
            byte p3Char = host.Peers[p3.LocalSlot].CharacterIndex;
            Assert(p3Char != 0 && p3Char != p2Char, "Host assigned P3 a third distinct class");

            // P3 tries to spoof ClientInput switching to Host's class (0) or P2's class -> strictly rejected!
            p3.SetClientDesiredCharacter(0);
            p3.SendClientInput(0, 0, 1, 0, 0);
            Pump(host, p2, p3);
            Assert(host.Peers[p3.LocalSlot].CharacterIndex == p3Char, "Host rejected P3 switch to Host's class 0");

            p3.SetClientDesiredCharacter(p2Char);
            p3.SendClientInput(0, 0, 1, 0, 0);
            Pump(host, p2, p3);
            Assert(host.Peers[p3.LocalSlot].CharacterIndex == p3Char, "Host rejected P3 switch to P2's class");

            // P3 switches to free class 12 (Iris) -> accepted!
            p3.SetClientDesiredCharacter(12);
            p3.SendClientInput(0, 0, 1, 0, 0);
            Pump(host, p2, p3);
            Assert(host.Peers[p3.LocalSlot].CharacterIndex == 12, "Host accepted P3 switch to free class 12 (Iris)");

            // P2 tries to take 12 while P3 owns it -> rejected!
            p2.SetClientDesiredCharacter(12);
            p2.SendClientInput(0, 0, 1, 0, 0);
            Pump(host, p2, p3);
            Assert(host.Peers[p2.LocalSlot].CharacterIndex == p2Char, "Host rejected P2 taking P3's class 12");

            // P3 disconnects -> class 12 becomes available, P2 can now take 12!
            p3.Stop();
            Pump(host, p2);
            p2.SetClientDesiredCharacter(12);
            p2.SendClientInput(0, 0, 1, 0, 0);
            Pump(host, p2);
            Assert(host.Peers[p2.LocalSlot].CharacterIndex == 12, "P2 can select class 12 after P3 disconnected");
        }
    }

    static int Main()
    {
        TestProtocolRoundTrips();
        TestMalformedPackets();
        TestLiveUdpLoopbackSession();
        TestNoDuplicateClassSelection();
        if (_failures > 0)
        {
            Console.Error.WriteLine(_failures + " Astella 2D multiplayer check(s) failed.");
            return 1;
        }
        Console.WriteLine("Astella 2D multiplayer protocol & live UDP loopback checks passed.");
        return 0;
    }
}
