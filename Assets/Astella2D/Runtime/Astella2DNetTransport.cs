using System;
using System.Collections.Generic;
using System.Net;
using System.Net.Sockets;

namespace Astella.TwoD
{
    public enum Astella2DNetMode
    {
        Offline,
        Host,
        Client
    }

    public sealed class ConnectedRemotePeer
    {
        public int Slot; // 1..3
        public IPEndPoint EndPoint;
        public byte CharacterIndex;
        public string Name = "";
        public uint LastInputSeq;
        public float LastHeardTime;
        public NetClientInput LatestInput = new NetClientInput();
        public byte PendingSkillMask; // Edge-latched skill requests consumed once per host tick
    }

    /// <summary>
    /// Simple non-blocking LAN / Localhost UDP session manager for Astella 2D test multiplayer.
    /// Polled strictly on the main thread (zero background threads, zero lock contention).
    /// </summary>
    public sealed class Astella2DNetTransport : IDisposable
    {
        public const int DefaultPort = 27720;
        public const float PeerTimeoutSeconds = 6.0f;

        public Astella2DNetMode Mode { get; private set; } = Astella2DNetMode.Offline;
        public int LocalSlot { get; private set; }
        public int BoundPort { get; private set; }
        public byte HostCharacterIndex { get; private set; }
        public bool ClientAccepted { get; private set; }
        public string StatusText { get; private set; } = "오프라인 (싱글플레이)";
        public NetLobbyState LastLobbyState { get; private set; }
        public NetWorldSnapshot LastWorldSnapshot { get; private set; }
        public uint LastSnapshotTick { get; private set; }

        private UdpClient _udp;
        private IPEndPoint _hostEndPoint;
        private readonly Dictionary<int, ConnectedRemotePeer> _peers = new Dictionary<int, ConnectedRemotePeer>();
        private uint _clientInputSeq;
        private float _now;
        private float _joinRetryTimer;
        private float _lastHostHeard;
        private byte _desiredClientChar;
        private string _desiredClientName = "Player";

        public IReadOnlyDictionary<int, ConnectedRemotePeer> Peers => _peers;

        public static string GetLocalLanAddress()
        {
            try
            {
                var entry = Dns.GetHostEntry(Dns.GetHostName());
                foreach (var ip in entry.AddressList)
                {
                    if (ip.AddressFamily == AddressFamily.InterNetwork && !IPAddress.IsLoopback(ip))
                        return ip.ToString();
                }
            }
            catch { }
            return "127.0.0.1";
        }

        public bool StartHost(int port = DefaultPort, byte hostCharacterIndex = 0)
        {
            Stop();
            try
            {
                _udp = new UdpClient(new IPEndPoint(IPAddress.Any, port));
                ConfigureSocket(_udp);
                BoundPort = ((IPEndPoint)_udp.Client.LocalEndPoint).Port;
                Mode = Astella2DNetMode.Host;
                LocalSlot = 0;
                HostCharacterIndex = (byte)(hostCharacterIndex % Astella2DNetProtocol.TotalCharacters);
                ClientAccepted = true;
                StatusText = "호스트 대기 중 · 포트 " + BoundPort + " (최대 4인)";
                return true;
            }
            catch (Exception ex)
            {
                Stop();
                StatusText = "호스트 시작 실패: " + ex.Message;
                return false;
            }
        }

        public bool StartClient(string hostAddress, int port, byte characterIndex, string playerName)
        {
            Stop();
            try
            {
                string addr = string.IsNullOrWhiteSpace(hostAddress) ? "127.0.0.1" : hostAddress.Trim();
                if (!IPAddress.TryParse(addr, out IPAddress ip))
                {
                    var ips = Dns.GetHostAddresses(addr);
                    foreach (var candidate in ips)
                        if (candidate.AddressFamily == AddressFamily.InterNetwork) { ip = candidate; break; }
                    if (ip == null) { StatusText = "잘못된 호스트 주소: " + addr; return false; }
                }

                _hostEndPoint = new IPEndPoint(ip, port > 0 ? port : DefaultPort);
                _udp = new UdpClient(0);
                ConfigureSocket(_udp);
                BoundPort = ((IPEndPoint)_udp.Client.LocalEndPoint).Port;
                Mode = Astella2DNetMode.Client;
                LocalSlot = -1;
                ClientAccepted = false;
                _desiredClientChar = characterIndex;
                _desiredClientName = string.IsNullOrEmpty(playerName) ? "P" : playerName;
                _clientInputSeq = 0;
                LastSnapshotTick = 0;
                LastWorldSnapshot = null;
                LastLobbyState = null;
                _joinRetryTimer = 0f;
                _lastHostHeard = _now;
                StatusText = "호스트 연결 중 (" + ip + ":" + _hostEndPoint.Port + ")...";
                SendJoinRequest();
                return true;
            }
            catch (Exception ex)
            {
                Stop();
                StatusText = "연결 실패: " + ex.Message;
                return false;
            }
        }

        public void SetClientDesiredCharacter(byte characterIndex)
        {
            _desiredClientChar = characterIndex;
        }

        public bool IsCharacterTakenByOtherPeer(int slot, byte characterIndex)
        {
            if (slot != 0 && HostCharacterIndex == characterIndex) return true;
            foreach (var kv in _peers)
                if (kv.Key != slot && kv.Value.CharacterIndex == characterIndex) return true;
            return false;
        }

        public bool TrySetHostCharacter(byte characterIndex)
        {
            if (characterIndex >= Astella2DNetProtocol.TotalCharacters) return false;
            if (Mode == Astella2DNetMode.Host && IsCharacterTakenByOtherPeer(0, characterIndex)) return false;
            HostCharacterIndex = characterIndex;
            return true;
        }

        public byte ResolveUniqueCharacter(int slot, byte requested, int totalCharacters = Astella2DNetProtocol.TotalCharacters)
        {
            if (totalCharacters <= 0) return 0;
            byte clamped = (byte)(requested % totalCharacters);
            if (!IsCharacterTakenByOtherPeer(slot, clamped)) return clamped;
            for (int i = 0; i < totalCharacters; i++)
            {
                byte candidate = (byte)i;
                if (!IsCharacterTakenByOtherPeer(slot, candidate)) return candidate;
            }
            return clamped;
        }

        public void Stop()
        {
            if (_udp != null)
            {
                try
                {
                    if (Mode == Astella2DNetMode.Client && ClientAccepted && _hostEndPoint != null)
                        SendRaw(Astella2DNetProtocol.EncodeDisconnect((byte)Math.Max(0, LocalSlot)), _hostEndPoint);
                    else if (Mode == Astella2DNetMode.Host)
                    {
                        byte[] bye = Astella2DNetProtocol.EncodeDisconnect(0);
                        foreach (var peer in _peers.Values) SendRaw(bye, peer.EndPoint);
                    }
                }
                catch { }
                try { _udp.Close(); } catch { }
                try { _udp.Dispose(); } catch { }
                _udp = null;
            }
            _peers.Clear();
            _hostEndPoint = null;
            Mode = Astella2DNetMode.Offline;
            LocalSlot = 0;
            BoundPort = 0;
            ClientAccepted = false;
            LastLobbyState = null;
            LastWorldSnapshot = null;
            LastSnapshotTick = 0;
            StatusText = "오프라인 (싱글플레이)";
        }

        public void Poll(float dt, Action<int> onPeerChanged = null)
        {
            _now += Math.Max(0f, dt);
            if (_udp == null || Mode == Astella2DNetMode.Offline) return;

            int budget = 64;
            while (budget-- > 0 && SafeAvailable(_udp) > 0)
            {
                IPEndPoint remote = new IPEndPoint(IPAddress.Any, 0);
                byte[] packet;
                try { packet = _udp.Receive(ref remote); }
                catch { break; }

                if (!Astella2DNetProtocol.TryPeekPacketType(packet, out var type)) continue;
                if (Mode == Astella2DNetMode.Host) HandleHostPacket(type, packet, remote, onPeerChanged);
                else if (Mode == Astella2DNetMode.Client) HandleClientPacket(type, packet, remote);
            }

            if (Mode == Astella2DNetMode.Host)
            {
                List<int> expired = null;
                foreach (var kv in _peers)
                    if (_now - kv.Value.LastHeardTime > PeerTimeoutSeconds)
                        (expired ?? (expired = new List<int>())).Add(kv.Key);
                if (expired != null)
                {
                    foreach (int slot in expired)
                    {
                        _peers.Remove(slot);
                        onPeerChanged?.Invoke(slot);
                    }
                    UpdateHostStatus();
                }
            }
            else if (Mode == Astella2DNetMode.Client)
            {
                if (!ClientAccepted)
                {
                    _joinRetryTimer += dt;
                    if (_joinRetryTimer >= .6f) { _joinRetryTimer = 0f; SendJoinRequest(); }
                    if (_now - _lastHostHeard > PeerTimeoutSeconds + 2f)
                    {
                        Stop();
                        StatusText = "호스트 응답 없음 (연결 시간 초과)";
                    }
                }
                else if (_now - _lastHostHeard > PeerTimeoutSeconds + 2f)
                {
                    Stop();
                    StatusText = "호스트와 연결이 끊어졌습니다";
                }
            }
        }

        public void BroadcastLobby(NetLobbyState lobby)
        {
            if (Mode != Astella2DNetMode.Host || _udp == null || _peers.Count == 0) return;
            byte[] payload = Astella2DNetProtocol.EncodeLobbyState(lobby);
            foreach (var peer in _peers.Values) SendRaw(payload, peer.EndPoint);
        }

        public void BroadcastSnapshot(NetWorldSnapshot snapshot)
        {
            if (Mode != Astella2DNetMode.Host || _udp == null || _peers.Count == 0) return;
            byte[] payload = Astella2DNetProtocol.EncodeWorldSnapshot(snapshot);
            foreach (var peer in _peers.Values) SendRaw(payload, peer.EndPoint);
        }

        public void SendClientInput(float moveX, float moveY, float aimX, float aimY, byte skillMask)
        {
            if (Mode != Astella2DNetMode.Client || !ClientAccepted || _udp == null || _hostEndPoint == null) return;
            var input = new NetClientInput
            {
                Sequence = ++_clientInputSeq,
                CharacterIndex = _desiredClientChar,
                MoveX = moveX,
                MoveY = moveY,
                AimX = aimX,
                AimY = aimY,
                SkillMask = skillMask
            };
            SendRaw(Astella2DNetProtocol.EncodeClientInput(input), _hostEndPoint);
        }

        public byte ConsumePendingSkills(int slot)
        {
            if (!_peers.TryGetValue(slot, out var peer)) return 0;
            byte mask = peer.PendingSkillMask;
            peer.PendingSkillMask = 0;
            return mask;
        }

        private void SendJoinRequest()
        {
            if (_udp == null || _hostEndPoint == null) return;
            SendRaw(Astella2DNetProtocol.EncodeJoinRequest(_desiredClientChar, _desiredClientName), _hostEndPoint);
        }

        private void HandleHostPacket(Astella2DNetPacketType type, byte[] packet, IPEndPoint remote, Action<int> onPeerChanged)
        {
            if (type == Astella2DNetPacketType.JoinRequest)
            {
                if (!Astella2DNetProtocol.TryDecodeJoinRequest(packet, out byte charIdx, out string name)) return;
                // Re-accept existing endpoint idempotently (no duplicate slot allocation on retry!)
                foreach (var kv in _peers)
                {
                    if (kv.Value.EndPoint.Equals(remote))
                    {
                        if (charIdx < Astella2DNetProtocol.TotalCharacters && !IsCharacterTakenByOtherPeer(kv.Key, charIdx))
                            kv.Value.CharacterIndex = charIdx;
                        kv.Value.LastHeardTime = _now;
                        SendRaw(Astella2DNetProtocol.EncodeJoinAccept(true, (byte)kv.Key, "P" + (kv.Key + 1) + " 재연결 완료"), remote);
                        return;
                    }
                }
                int freeSlot = -1;
                for (int s = 1; s < Astella2DNetProtocol.MaxPlayers; s++)
                    if (!_peers.ContainsKey(s)) { freeSlot = s; break; }
                if (freeSlot < 0)
                {
                    SendRaw(Astella2DNetProtocol.EncodeJoinAccept(false, 0, "방이 가득 찼습니다 (최대 4인)"), remote);
                    return;
                }
                byte uniqueChar = ResolveUniqueCharacter(freeSlot, charIdx);
                var peer = new ConnectedRemotePeer
                {
                    Slot = freeSlot,
                    EndPoint = remote,
                    CharacterIndex = uniqueChar,
                    Name = (string.IsNullOrWhiteSpace(name) || name == "P" || name == "Player")
                        ? ("플레이어 " + (freeSlot + 1))
                        : name,
                    LastHeardTime = _now
                };
                _peers[freeSlot] = peer;
                SendRaw(Astella2DNetProtocol.EncodeJoinAccept(true, (byte)freeSlot, "P" + (freeSlot + 1) + " 참가 완료"), remote);
                UpdateHostStatus();
                onPeerChanged?.Invoke(freeSlot);
            }
            else if (type == Astella2DNetPacketType.ClientInput)
            {
                if (!Astella2DNetProtocol.TryDecodeClientInput(packet, out var input)) return;
                ConnectedRemotePeer owner = FindPeer(remote);
                if (owner == null) return;
                owner.LastHeardTime = _now;
                // Reject out-of-order / duplicate sequence numbers
                if (input.Sequence <= owner.LastInputSeq) return;
                owner.LastInputSeq = input.Sequence;
                if (input.CharacterIndex < Astella2DNetProtocol.TotalCharacters && !IsCharacterTakenByOtherPeer(owner.Slot, input.CharacterIndex))
                    owner.CharacterIndex = input.CharacterIndex;
                owner.LatestInput = input;
                owner.PendingSkillMask |= input.SkillMask;
            }
            else if (type == Astella2DNetPacketType.Disconnect)
            {
                ConnectedRemotePeer owner = FindPeer(remote);
                if (owner == null) return;
                int slot = owner.Slot;
                _peers.Remove(slot);
                UpdateHostStatus();
                onPeerChanged?.Invoke(slot);
            }
        }

        private void HandleClientPacket(Astella2DNetPacketType type, byte[] packet, IPEndPoint remote)
        {
            if (_hostEndPoint != null && !remote.Address.Equals(_hostEndPoint.Address)) return;
            _lastHostHeard = _now;

            if (type == Astella2DNetPacketType.JoinAccept)
            {
                if (!Astella2DNetProtocol.TryDecodeJoinAccept(packet, out bool accepted, out byte slot, out string msg)) return;
                if (!accepted || slot == 0 || slot >= Astella2DNetProtocol.MaxPlayers)
                {
                    Stop();
                    StatusText = string.IsNullOrEmpty(msg) ? "참가 거절됨" : msg;
                    return;
                }
                ClientAccepted = true;
                LocalSlot = slot;
                StatusText = "연결됨 · P" + (slot + 1) + " (" + _hostEndPoint.Address + ":" + _hostEndPoint.Port + ")";
            }
            else if (type == Astella2DNetPacketType.LobbyState)
            {
                if (!Astella2DNetProtocol.TryDecodeLobbyState(packet, out var lobby)) return;
                LastLobbyState = lobby;
                if (!lobby.MatchRunning)
                {
                    LastWorldSnapshot = null;
                    LastSnapshotTick = 0;
                }
            }
            else if (type == Astella2DNetPacketType.WorldSnapshot)
            {
                if (!Astella2DNetProtocol.TryDecodeWorldSnapshot(packet, out var snap)) return;
                if (snap.Tick <= LastSnapshotTick && LastWorldSnapshot != null) return;
                LastSnapshotTick = snap.Tick;
                LastWorldSnapshot = snap;
                if (snap.Running && LastLobbyState != null) LastLobbyState.MatchRunning = true;
            }
            else if (type == Astella2DNetPacketType.Disconnect)
            {
                Stop();
                StatusText = "호스트가 방을 닫았습니다";
            }
        }

        private ConnectedRemotePeer FindPeer(IPEndPoint remote)
        {
            foreach (var peer in _peers.Values)
                if (peer.EndPoint.Equals(remote)) return peer;
            return null;
        }

        private void UpdateHostStatus()
        {
            StatusText = "호스트 활성 · 포트 " + BoundPort + " · 인원 " + (1 + _peers.Count) + "/4";
        }

        private void SendRaw(byte[] data, IPEndPoint target)
        {
            if (_udp == null || data == null || target == null) return;
            try { _udp.Send(data, data.Length, target); }
            catch { }
        }

        private static int SafeAvailable(UdpClient client)
        {
            try { return client.Available; }
            catch { return 0; }
        }

        private static void ConfigureSocket(UdpClient client)
        {
            try
            {
                // Disable Windows UDP ICMP Port Unreachable SIO_UDP_CONNRESET exception on closed remote peers.
                const int SIO_UDP_CONNRESET = -1744830452;
                client.Client.IOControl((IOControlCode)SIO_UDP_CONNRESET, new byte[] { 0, 0, 0, 0 }, null);
            }
            catch { }
        }

        public void Dispose() => Stop();
    }
}
