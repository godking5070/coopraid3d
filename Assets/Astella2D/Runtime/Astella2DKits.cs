using System;
using System.Collections.Generic;

namespace Astella.TwoD
{
    public enum PixelRole
    {
        Tank,
        Healer,
        Melee,
        Ranged,
        Caster
    }

    /// <summary>One authored 2D raid skill. Every nonzero field is an effect applied in order.</summary>
    public sealed class SkillSpec
    {
        public string Name = "", Description = "";
        public float Cooldown, Range, Damage;
        public float Stagger;          // Stagger damage contributed during purple Stagger Checks.
        public bool IsCounter;         // Interrupts boss gold/cyan Counter Charge when struck from the front.
        public bool IsTaunt;           // Pulls boss aggro immediately (Tanks).
        public bool BackAttackBonus;   // Gains 1.15x positional bonus when hitting boss from behind.
        public float Delay;            // Delayed area damage, shown as a friendly marker.
        public float PartyHeal;        // Fraction of each living member's maximum health.
        public float SelfHeal;         // Fraction of the user's maximum health.
        public bool Revive;            // Raises fallen allies at ReviveHealth.
        public float Guard, GuardTime; // Damage reduction fraction and seconds.
        public bool GuardParty;
        public float Empower, EmpowerTime; // Bonus damage fraction and seconds.
        public float Leap;             // Backstep distance away from the boss, invulnerable.
        public bool NeedsRange => Damage > 0;
    }

    public sealed class RoleKit
    {
        public string CharacterId = "";
        public PixelRole Role;
        public string RoleName = "", WeaponTag = "", Summary = "";
        public float MaxHp, AllyDamage, AllyInterval, AllyDistance;
        public bool Ranged;
        public SkillSpec Basic = new SkillSpec(), Primary = new SkillSpec(), Utility = new SkillSpec(), Ultimate = new SkillSpec(), Counter = new SkillSpec();

        /// <summary>Slots: 0 basic (J/LMB), 1 Q, 2 E, 3 R ultimate, 5 F counter. Slot 4 is the shared dash.</summary>
        public SkillSpec Skill(int slot)
        {
            switch (slot)
            {
                case 0: return Basic;
                case 1: return Primary;
                case 2: return Utility;
                case 3: return Ultimate;
                case 5: return Counter;
                default: throw new ArgumentOutOfRangeException(nameof(slot), slot, "Only slots 0-3 and 5 (counter) are kit skills.");
            }
        }
    }

    public static class Astella2DKits
    {
        public const float DashCooldown = 2.2f;
        public const float DashTime = .24f;
        public const float DashSpeed = 13.4f;
        public const float MoveSpeed = 5.6f;
        public const float UltimateCost = 100f;
        public const float UltimatePerSecond = 1.4f;
        public const float UltimatePerBasic = 1.2f;
        public const float UltimatePerPrimary = 5.5f;
        public const float UltimatePerCounter = 12f;
        public const float ReviveHealth = .45f;
        public const float BackAttackMultiplier = 1.15f;
        public const float GroggyDamageMultiplier = 1.35f;

        // 13 bespoke class kits tailored to each character's Sephiria weapon & concept design.
        private static readonly RoleKit[] CharacterKits =
        {
            // ---- TANKS (3) ----
            new RoleKit
            {
                CharacterId = "guardian", Role = PixelRole.Tank, RoleName = "수호", WeaponTag = "성검 · 대형 방패",
                MaxHp = 1800, AllyDamage = 62, AllyInterval = 1.15f, AllyDistance = 2.4f, Ranged = false,
                Summary = "성검과 대형 방패로 어그로를 고정하고 파티 전체를 방벽으로 지킵니다.",
                Basic = new SkillSpec { Name = "여명 검격", Description = "성검 근접 베기 · 무력화 하", Cooldown = .55f, Range = 3.6f, Damage = 145, Stagger = 14 },
                Primary = new SkillSpec { Name = "수호 강타", Description = "강타 + 3.5초간 피해 40% 감소 · 무력화 중", Cooldown = 4.8f, Range = 3.9f, Damage = 410, Stagger = 48, Guard = .40f, GuardTime = 3.5f },
                Utility = new SkillSpec { Name = "결속의 방벽", Description = "4.5초간 파티 전원 피해 50% 감소", Cooldown = 13f, Guard = .50f, GuardTime = 4.5f, GuardParty = true },
                Ultimate = new SkillSpec { Name = "여명의 성역", Description = "성광 대일격 + 3.5초간 파티 피해 80% 감소", Range = 4.6f, Damage = 2000, Stagger = 110, Guard = .80f, GuardTime = 3.5f, GuardParty = true },
                Counter = new SkillSpec { Name = "심판 방패치기", Description = "정면 카운터 + 도발 · 무력화 중", Cooldown = 6f, Range = 4.4f, Damage = 240, Stagger = 52, IsCounter = true, IsTaunt = true }
            },
            new RoleKit
            {
                CharacterId = "lance-knight", Role = PixelRole.Tank, RoleName = "수호", WeaponTag = "기병 랜스 · 팔방패",
                MaxHp = 1720, AllyDamage = 68, AllyInterval = 1.10f, AllyDistance = 2.7f, Ranged = false,
                Summary = "긴 기병 창으로 한 발 먼저 찌르고 돌파 창격으로 보스를 제압합니다.",
                Basic = new SkillSpec { Name = "기병 찌르기", Description = "긴 사거리 랜스 찌르기 · 무력화 하", Cooldown = .52f, Range = 4.2f, Damage = 155, Stagger = 15 },
                Primary = new SkillSpec { Name = "돌격 창격", Description = "관통 돌격 + 3초간 피해 35% 감소 · 무력화 중", Cooldown = 4.6f, Range = 4.5f, Damage = 450, Stagger = 50, Guard = .35f, GuardTime = 3f },
                Utility = new SkillSpec { Name = "기사의 진형", Description = "4초간 파티 피해 45% 감소 + 자가 10% 회복", Cooldown = 13f, Guard = .45f, GuardTime = 4f, GuardParty = true, SelfHeal = .10f },
                Ultimate = new SkillSpec { Name = "여명 돌파", Description = "거대 창기 돌파 + 3초간 파티 피해 75% 감소", Range = 5.0f, Damage = 2200, Stagger = 115, Guard = .75f, GuardTime = 3f, GuardParty = true },
                Counter = new SkillSpec { Name = "방패 창반격", Description = "긴 정면 카운터 + 도발 · 무력화 중", Cooldown = 5.8f, Range = 4.8f, Damage = 260, Stagger = 50, IsCounter = true, IsTaunt = true }
            },
            new RoleKit
            {
                CharacterId = "hammer-knight", Role = PixelRole.Tank, RoleName = "수호", WeaponTag = "성전 대형 망치",
                MaxHp = 1850, AllyDamage = 66, AllyInterval = 1.25f, AllyDistance = 2.3f, Ranged = false,
                Summary = "묵직한 성전 망치로 보스의 무력화 게이지를 최속으로 파괴합니다.",
                Basic = new SkillSpec { Name = "성전 분쇄", Description = "묵직한 망치 타격 · 무력화 중", Cooldown = .65f, Range = 3.6f, Damage = 175, Stagger = 24 },
                Primary = new SkillSpec { Name = "심판 내려찍기", Description = "대지 강타 + 피해 35% 감소 · 무력화 최상", Cooldown = 5.2f, Range = 3.9f, Damage = 480, Stagger = 82, Guard = .35f, GuardTime = 3f },
                Utility = new SkillSpec { Name = "축성 보호막", Description = "4초간 파티 피해 50% 감소", Cooldown = 13.5f, Guard = .50f, GuardTime = 4f, GuardParty = true },
                Ultimate = new SkillSpec { Name = "천벌의 철퇴", Description = "초대형 망치 심판 · 최상 무력화 + 파티 방벽", Range = 4.5f, Damage = 2150, Stagger = 160, Guard = .75f, GuardTime = 3f, GuardParty = true },
                Counter = new SkillSpec { Name = "대지 퍼올리기", Description = "정면 카운터 + 도발 · 무력화 상", Cooldown = 6.2f, Range = 4.4f, Damage = 280, Stagger = 75, IsCounter = true, IsTaunt = true }
            },

            // ---- HEALERS (3) ----
            new RoleKit
            {
                CharacterId = "chronomancer", Role = PixelRole.Healer, RoleName = "치유", WeaponTag = "회중시계 · 시공간 구체",
                MaxHp = 1220, AllyDamage = 44, AllyInterval = 1.25f, AllyDistance = 5.0f, Ranged = true,
                Summary = "시간을 되감아 파티의 상처를 회복하고 위기 시 동료를 소생시킵니다.",
                Basic = new SkillSpec { Name = "시간 화살", Description = "원거리 시공간 탄환 · 무력화 하", Cooldown = .50f, Range = 9.5f, Damage = 105, Stagger = 10 },
                Primary = new SkillSpec { Name = "역행의 맥동", Description = "공격하며 파티 체력 15% 회복 · 무력화 중", Cooldown = 4.8f, Range = 9.5f, Damage = 310, Stagger = 36, PartyHeal = .15f },
                Utility = new SkillSpec { Name = "시간 정지장", Description = "파티 체력 42% 회복 + 쓰러진 동료 소생 + 피해 20% 감소", Cooldown = 12f, PartyHeal = .42f, Revive = true, Guard = .20f, GuardTime = 3f, GuardParty = true },
                Ultimate = new SkillSpec { Name = "영겁의 회귀", Description = "파티 완전 회복·전원 소생 + 시공간 폭격", Range = 99f, Damage = 1350, Stagger = 85, PartyHeal = 1f, Revive = true },
                Counter = new SkillSpec { Name = "시간 정지 반격", Description = "중거리 정면 카운터 · 무력화 중", Cooldown = 6.5f, Range = 6.4f, Damage = 190, Stagger = 42, IsCounter = true }
            },
            new RoleKit
            {
                CharacterId = "bard", Role = PixelRole.Healer, RoleName = "치유", WeaponTag = "황금 하프",
                MaxHp = 1180, AllyDamage = 42, AllyInterval = 1.20f, AllyDistance = 5.2f, Ranged = true,
                Summary = "하프 선율로 보호막과 공격력 강화, 안정적인 광역 치유를 조율합니다.",
                Basic = new SkillSpec { Name = "공명의 선율", Description = "음파 투사체 공격 · 무력화 하", Cooldown = .48f, Range = 9.5f, Damage = 100, Stagger = 10 },
                Primary = new SkillSpec { Name = "수호의 합창", Description = "공격 + 파티 12% 회복 + 3초간 피해 25% 감소", Cooldown = 5.0f, Range = 9.5f, Damage = 290, Stagger = 34, PartyHeal = .12f, Guard = .25f, GuardTime = 3f, GuardParty = true },
                Utility = new SkillSpec { Name = "발키리의 찬가", Description = "파티 38% 회복 + 동료 소생 + 5초간 공격력 30% 증가", Cooldown = 12f, PartyHeal = .38f, Revive = true, Empower = .30f, EmpowerTime = 5f },
                Ultimate = new SkillSpec { Name = "영웅들의 교향곡", Description = "파티 완전 회복·전원 소생 + 4초 보호막", Range = 99f, Damage = 1250, Stagger = 80, PartyHeal = 1f, Revive = true, Guard = .50f, GuardTime = 4f, GuardParty = true },
                Counter = new SkillSpec { Name = "포르티시모", Description = "중거리 음파 정면 카운터 · 무력화 중", Cooldown = 6.2f, Range = 6.6f, Damage = 185, Stagger = 46, IsCounter = true }
            },
            new RoleKit
            {
                CharacterId = "alchemist", Role = PixelRole.Healer, RoleName = "치유", WeaponTag = "비약 플라스크",
                MaxHp = 1240, AllyDamage = 48, AllyInterval = 1.20f, AllyDistance = 4.8f, Ranged = true,
                Summary = "산성 비약으로 높은 무력화를 지원하며 강력한 회복 연무로 파티를 지탱합니다.",
                Basic = new SkillSpec { Name = "산성 투척", Description = "비약 투척 공격 · 무력화 하", Cooldown = .50f, Range = 9.0f, Damage = 112, Stagger = 14 },
                Primary = new SkillSpec { Name = "부식·치유 비약", Description = "강한 비약 타격 + 파티 14% 회복 · 무력화 상", Cooldown = 4.8f, Range = 9.0f, Damage = 340, Stagger = 54, PartyHeal = .14f },
                Utility = new SkillSpec { Name = "만병통치 연무", Description = "파티 45% 회복 + 쓰러진 동료 소생", Cooldown = 11.5f, PartyHeal = .45f, Revive = true },
                Ultimate = new SkillSpec { Name = "현자의 붉은 돌", Description = "파티 완전 회복·소생 + 고무력화 연금 폭발", Range = 99f, Damage = 1550, Stagger = 110, PartyHeal = 1f, Revive = true },
                Counter = new SkillSpec { Name = "마비 약초탄", Description = "중거리 정면 카운터 · 무력화 중", Cooldown = 6.2f, Range = 6.4f, Damage = 205, Stagger = 48, IsCounter = true }
            },

            // ---- MELEE DPS (2) ----
            new RoleKit
            {
                CharacterId = "dual-blade", Role = PixelRole.Melee, RoleName = "근접", WeaponTag = "쌍검 암살 단검",
                MaxHp = 1260, AllyDamage = 84, AllyInterval = 1.00f, AllyDistance = 2.4f, Ranged = false,
                Summary = "빠른 쌍검 연격과 보스 후방 백어택으로 폭발적인 단일 피해를 입힙니다.",
                Basic = new SkillSpec { Name = "그림자 연격", Description = "초고속 쌍검 베기 · 백어택 +15%", Cooldown = .40f, Range = 3.5f, Damage = 155, Stagger = 12, BackAttackBonus = true },
                Primary = new SkillSpec { Name = "급소 절개", Description = "고화력 교차 참격 · 백어택 +15% · 무력화 중", Cooldown = 4.5f, Range = 3.9f, Damage = 700, Stagger = 46, BackAttackBonus = true },
                Utility = new SkillSpec { Name = "연막 집중", Description = "6초간 피해 50% 증가 + 18% 자가 회복 + 피해 25% 감소", Cooldown = 14f, Empower = .50f, EmpowerTime = 6f, SelfHeal = .18f, Guard = .25f, GuardTime = 2.5f },
                Ultimate = new SkillSpec { Name = "흑월 영겁참", Description = "초고속 난무 일섬 · 백어택 +15%", Range = 4.4f, Damage = 3100, Stagger = 105, BackAttackBonus = true },
                Counter = new SkillSpec { Name = "그림자 반전", Description = "빠른 정면 카운터 · 무력화 중", Cooldown = 5.5f, Range = 4.4f, Damage = 280, Stagger = 48, IsCounter = true }
            },
            new RoleKit
            {
                CharacterId = "dragon-lancer", Role = PixelRole.Melee, RoleName = "근접", WeaponTag = "청룡 장창",
                MaxHp = 1320, AllyDamage = 82, AllyInterval = 1.08f, AllyDistance = 2.8f, Ranged = false,
                Summary = "긴 청룡 장창으로 안정적인 사거리와 뇌룡 무력화·카운터를 겸비합니다.",
                Basic = new SkillSpec { Name = "질풍 창격", Description = "긴 근접 장창 찌르기 · 백어택 +15%", Cooldown = .46f, Range = 4.1f, Damage = 168, Stagger = 16, BackAttackBonus = true },
                Primary = new SkillSpec { Name = "뇌전 나선창", Description = "강력한 뇌전 관통 · 백어택 +15% · 무력화 상", Cooldown = 4.8f, Range = 4.5f, Damage = 690, Stagger = 66, BackAttackBonus = true },
                Utility = new SkillSpec { Name = "폭풍 각인", Description = "6초간 공격력 45% 증가 + 18% 자가 회복", Cooldown = 14f, Empower = .45f, EmpowerTime = 6f, SelfHeal = .18f },
                Ultimate = new SkillSpec { Name = "천뢰 강림", Description = "청룡 뇌전 대일격 · 고무력화", Range = 4.8f, Damage = 3000, Stagger = 135, BackAttackBonus = true },
                Counter = new SkillSpec { Name = "뇌룡 파쇄창", Description = "긴 정면 카운터 · 무력화 상", Cooldown = 5.6f, Range = 5.0f, Damage = 310, Stagger = 64, IsCounter = true }
            },

            // ---- RANGED DPS (2) ----
            new RoleKit
            {
                CharacterId = "forest-archer", Role = PixelRole.Ranged, RoleName = "원거리", WeaponTag = "숲의 장궁",
                MaxHp = 1120, AllyDamage = 76, AllyInterval = 1.08f, AllyDistance = 5.4f, Ranged = true,
                Summary = "먼 거리에서 끊임없이 사격하며 후퇴 도약으로 장판을 회피합니다.",
                Basic = new SkillSpec { Name = "바람 화살", Description = "빠른 원거리 연사 · 백어택 +15%", Cooldown = .38f, Range = 10.5f, Damage = 108, Stagger = 10, BackAttackBonus = true },
                Primary = new SkillSpec { Name = "관통 파쇄시", Description = "강한 직선 관통 사격 · 무력화 중", Cooldown = 4.6f, Range = 10.5f, Damage = 580, Stagger = 48, BackAttackBonus = true },
                Utility = new SkillSpec { Name = "후퇴 사격", Description = "보스 반대로 무적 도약하며 사격", Cooldown = 8.5f, Range = 10.5f, Damage = 300, Stagger = 24, Leap = 3.5f },
                Ultimate = new SkillSpec { Name = "사계의 유성우", Description = "하늘에서 쏟아지는 광역 화살비", Range = 99f, Damage = 2650, Stagger = 105 },
                Counter = new SkillSpec { Name = "돌풍 파쇄시", Description = "중거리 정면 카운터 · 무력화 중", Cooldown = 6.0f, Range = 7.2f, Damage = 230, Stagger = 50, IsCounter = true }
            },
            new RoleKit
            {
                CharacterId = "machinist", Role = PixelRole.Ranged, RoleName = "원거리", WeaponTag = "마도 화포 · 은탄총",
                MaxHp = 1160, AllyDamage = 78, AllyInterval = 1.15f, AllyDistance = 5.2f, Ranged = true,
                Summary = "충격 유탄과 화포 사격으로 원거리 최고 수준의 무력화를 제공합니다.",
                Basic = new SkillSpec { Name = "은탄 속사", Description = "안정적인 원거리 사격 · 무력화 하", Cooldown = .42f, Range = 10.0f, Damage = 114, Stagger = 14 },
                Primary = new SkillSpec { Name = "충격 유탄", Description = "폭발 유탄 사격 · 무력화 최상", Cooldown = 5.0f, Range = 10.0f, Damage = 610, Stagger = 84 },
                Utility = new SkillSpec { Name = "전술 회피 포격", Description = "무적 후퇴 도약 + 포격", Cooldown = 9.0f, Range = 10.0f, Damage = 320, Stagger = 38, Leap = 3.4f },
                Ultimate = new SkillSpec { Name = "오버드라이브 일제사격", Description = "전탄 포격 · 최상 무력화", Range = 99f, Damage = 2750, Stagger = 155 },
                Counter = new SkillSpec { Name = "피스키퍼 산탄", Description = "중거리 정면 카운터 · 무력화 상", Cooldown = 6.0f, Range = 7.0f, Damage = 250, Stagger = 64, IsCounter = true }
            },

            // ---- CASTERS (3) ----
            new RoleKit
            {
                CharacterId = "nebula-mage", Role = PixelRole.Caster, RoleName = "마법", WeaponTag = "천구의 아스트롤라베",
                MaxHp = 1080, AllyDamage = 78, AllyInterval = 1.20f, AllyDistance = 5.2f, Ranged = true,
                Summary = "지연 성운 폭발과 종말의 메테오로 압도적인 한 방 화력을 꽂아 넣습니다.",
                Basic = new SkillSpec { Name = "성진 탄환", Description = "원거리 별빛 구체 · 무력화 하", Cooldown = .52f, Range = 9.5f, Damage = 104, Stagger = 12 },
                Primary = new SkillSpec { Name = "성운 폭발", Description = "0.65초 뒤 터지는 거대 성운 폭발 · 무력화 상", Cooldown = 5.5f, Range = 9.5f, Damage = 920, Stagger = 66, Delay = .65f },
                Utility = new SkillSpec { Name = "별빛 장막", Description = "4.5초간 받는 피해 60% 감소", Cooldown = 12f, Guard = .60f, GuardTime = 4.5f },
                Ultimate = new SkillSpec { Name = "종말의 메테오", Description = "0.85초 뒤 낙하하는 초대형 운석", Range = 99f, Damage = 3250, Stagger = 130, Delay = .85f },
                Counter = new SkillSpec { Name = "중력 반전", Description = "중거리 정면 카운터 · 무력화 중", Cooldown = 6.2f, Range = 6.8f, Damage = 220, Stagger = 50, IsCounter = true }
            },
            new RoleKit
            {
                CharacterId = "causality-mage", Role = PixelRole.Caster, RoleName = "마법", WeaponTag = "황금 인과 고리",
                MaxHp = 1080, AllyDamage = 76, AllyInterval = 1.18f, AllyDistance = 5.0f, Ranged = true,
                Summary = "인과 왜곡과 프리즘 거울벽으로 공방 일체의 안정적 마법 딜링을 펼칩니다.",
                Basic = new SkillSpec { Name = "프리즘 파편", Description = "수정 광선 사격 · 무력화 하", Cooldown = .50f, Range = 9.5f, Damage = 102, Stagger = 12 },
                Primary = new SkillSpec { Name = "운명 역전", Description = "0.6초 뒤 터지는 인과 붕괴 · 무력화 상", Cooldown = 5.2f, Range = 9.5f, Damage = 880, Stagger = 62, Delay = .60f },
                Utility = new SkillSpec { Name = "인과의 거울벽", Description = "4초간 피해 65% 감소 + 12% 자가 회복", Cooldown = 12.5f, Guard = .65f, GuardTime = 4f, SelfHeal = .12f },
                Ultimate = new SkillSpec { Name = "만화경 종막", Description = "0.8초 뒤 폭발하는 다중 수정 심판", Range = 99f, Damage = 3150, Stagger = 125, Delay = .80f },
                Counter = new SkillSpec { Name = "반사의 거울벽", Description = "중거리 정면 카운터 · 무력화 중", Cooldown = 5.8f, Range = 6.8f, Damage = 235, Stagger = 52, IsCounter = true }
            },
            new RoleKit
            {
                CharacterId = "iris", Role = PixelRole.Caster, RoleName = "마법", WeaponTag = "성광 천구의",
                MaxHp = 1120, AllyDamage = 78, AllyInterval = 1.18f, AllyDistance = 5.2f, Ranged = true,
                Summary = "성광 공명으로 강한 지연 폭발을 일으키며 파티에 보조 치유와 보호를 더합니다.",
                Basic = new SkillSpec { Name = "별빛 광탄", Description = "성광 구체 투사 · 무력화 하", Cooldown = .50f, Range = 9.5f, Damage = 104, Stagger = 12 },
                Primary = new SkillSpec { Name = "성광 공명", Description = "0.65초 뒤 폭발 + 파티 8% 회복 · 무력화 상", Cooldown = 5.4f, Range = 9.5f, Damage = 860, Stagger = 60, Delay = .65f, PartyHeal = .08f },
                Utility = new SkillSpec { Name = "성소의 가호", Description = "4초간 파티 피해 40% 감소 + 자신 60% 감소", Cooldown = 12.5f, Guard = .45f, GuardTime = 4f, GuardParty = true },
                Ultimate = new SkillSpec { Name = "별의 심판", Description = "0.85초 뒤 낙하하는 성광 대폭발", Range = 99f, Damage = 3150, Stagger = 125, Delay = .85f },
                Counter = new SkillSpec { Name = "성광 역전", Description = "중거리 정면 카운터 · 무력화 중", Cooldown = 6.0f, Range = 6.8f, Damage = 225, Stagger = 52, IsCounter = true }
            }
        };

        private static readonly RoleKit[] RoleDefaults =
        {
            CharacterKits[0], // Tank
            CharacterKits[3], // Healer
            CharacterKits[6], // Melee
            CharacterKits[8], // Ranged
            CharacterKits[10] // Caster
        };

        public static RoleKit For(PixelRole role)
        {
            foreach (var kit in RoleDefaults) if (kit.Role == role) return kit;
            throw new ArgumentOutOfRangeException(nameof(role), role, "No 2D kit for this role.");
        }

        public static RoleKit ForCharacter(string characterId, PixelRole fallbackRole = PixelRole.Tank)
        {
            if (!string.IsNullOrEmpty(characterId))
                foreach (var kit in CharacterKits)
                    if (string.Equals(kit.CharacterId, characterId, StringComparison.Ordinal)) return kit;
            return For(fallbackRole);
        }

        public static IReadOnlyList<RoleKit> All => RoleDefaults;
        public static IReadOnlyList<RoleKit> AllCharacters => CharacterKits;
    }

    public enum BossPattern
    {
        TargetCircle,
        Donut,
        TripleLine,
        Cone,
        StarFall,
        ChaseCircles,
        RotatingBeams,
        InOut,
        Cross,
        // FF14 x Lost Ark Raid Mechanics
        HalfCleave,      // FF14 180-degree Left/Right Half-Room Cleave
        CounterCharge,   // Lost Ark Gold/Cyan Front Counter Charge -> 5s Groggy on hit
        StackShare,      // FF14 Gold Stack/Share marker splitting total damage across allies inside
        PartySpread,     // FF14 4-player personal spread circles
        TowerSoak,       // FF14/Lost Ark 4-quadrant golden resonance towers to soak
        TetherBreak,     // FF14 stretchable golden tether between party members
        SafeZoneWipe,    // Stage 2 Flora Gear full-arena blast with 2 cyan safe-zone seeds (+20% atk)
        ScaleBalance,    // Stage 5 Justitia Left/Right courtroom scale balance (2:2)
        StaggerCheck     // Lost Ark purple stagger gauge check -> 6s Groggy or raid-wide shockwave
    }

    public sealed class EncounterSpec
    {
        public string Name = "", Phase2Name = "", Title = "", Summary = "";
        public string BossId = "stage1_guardian", TwinBossId = "";
        public string ArenaResource = "Astella2D/Sephiria/Arenas/iso_stage1";
        public float BossHp, HazardDamage, CastScale, Interval, EnragedInterval;
        public float Phase2Threshold = .50f;
        public float StaggerRequired = 260f;
        public float TintR = 1, TintG = 1, TintB = 1;
        public BossPattern Phase2Gimmick = BossPattern.StaggerCheck;
        public BossPattern[] Patterns = Array.Empty<BossPattern>();
        public bool IsTwinBoss => !string.IsNullOrEmpty(TwinBossId);
    }

    public static class Astella2DEncounters
    {
        public const int Count = 6;

        private static readonly EncounterSpec[] Specs =
        {
            new EncounterSpec
            {
                Name = "마을 수호 석상", Phase2Name = "각성 · 가고일 타이탄",
                Title = "Stage 1 · 마을 광장",
                Summary = "방패 십자 · 성문 쇄도(⚔ 카운터) · 공명 집합(쉐어) · 50% 가고일 변신 무력화",
                BossId = "stage1_guardian", ArenaResource = "Astella2D/Sephiria/Arenas/iso_stage1",
                BossHp = 32000, HazardDamage = 260, CastScale = 1.0f,
                Interval = 3.5f, EnragedInterval = 2.7f, Phase2Threshold = .50f, StaggerRequired = 240f,
                Phase2Gimmick = BossPattern.StaggerCheck,
                Patterns = new[]
                {
                    BossPattern.TargetCircle, BossPattern.Cross, BossPattern.CounterCharge,
                    BossPattern.StackShare, BossPattern.InOut, BossPattern.Donut
                }
            },
            new EncounterSpec
            {
                Name = "플로라 기어", Phase2Name = "각성 · 포식형 온실지기",
                Title = "Stage 2 · 기억의 유리 온실",
                Summary = "가위 반면 베기 · 가지치기(⚔ 카운터) · 꽃잎 산개 · 태엽 덩굴 사슬 · 50% 안전지대 전멸기",
                BossId = "stage2_floragear", ArenaResource = "Astella2D/Sephiria/Arenas/iso_stage2",
                BossHp = 40000, HazardDamage = 285, CastScale = .96f,
                Interval = 3.3f, EnragedInterval = 2.6f, Phase2Threshold = .50f, StaggerRequired = 280f,
                Phase2Gimmick = BossPattern.SafeZoneWipe,
                Patterns = new[]
                {
                    BossPattern.TargetCircle, BossPattern.HalfCleave, BossPattern.PartySpread,
                    BossPattern.CounterCharge, BossPattern.TetherBreak, BossPattern.StackShare, BossPattern.TripleLine
                }
            },
            new EncounterSpec
            {
                Name = "캄파넬라", Phase2Name = "각성 · 침묵의 종루 거신",
                Title = "Stage 3 · 침묵의 종루",
                Summary = "침묵의 조율(4타워 밟기) · 청동다리 반면 · 사슬 폭주(⚔ 카운터) · 45% 강제 타종 무력화",
                BossId = "stage3_campanella", ArenaResource = "Astella2D/Sephiria/Arenas/iso_stage3",
                BossHp = 48000, HazardDamage = 310, CastScale = .93f,
                Interval = 3.2f, EnragedInterval = 2.5f, Phase2Threshold = .45f, StaggerRequired = 310f,
                Phase2Gimmick = BossPattern.StaggerCheck,
                Patterns = new[]
                {
                    BossPattern.TargetCircle, BossPattern.HalfCleave, BossPattern.TowerSoak,
                    BossPattern.CounterCharge, BossPattern.StackShare, BossPattern.InOut, BossPattern.RotatingBeams, BossPattern.ChaseCircles
                }
            },
            new EncounterSpec
            {
                Name = "마리오네트", Phase2Name = "각성 · 4손 대역인형",
                Title = "Stage 4 · 버려진 오페라 극장",
                Summary = "반쪽의 막(반면) · 추적 조명 산개 · 관객의 박수(쉐어) · 무대 돌진(⚔ 카운터) · 45% 인형극 무력화",
                BossId = "stage4_marionette", ArenaResource = "Astella2D/Sephiria/Arenas/iso_stage4",
                BossHp = 54000, HazardDamage = 330, CastScale = .90f,
                Interval = 3.1f, EnragedInterval = 2.4f, Phase2Threshold = .45f, StaggerRequired = 340f,
                Phase2Gimmick = BossPattern.StaggerCheck,
                Patterns = new[]
                {
                    BossPattern.TargetCircle, BossPattern.HalfCleave, BossPattern.PartySpread,
                    BossPattern.StackShare, BossPattern.CounterCharge, BossPattern.Cross, BossPattern.TetherBreak, BossPattern.StarFall, BossPattern.ChaseCircles
                }
            },
            new EncounterSpec
            {
                Name = "유스티티아", Phase2Name = "각성 · 성광 날개 심판자",
                Title = "Stage 5 · 성채 재판소",
                Summary = "천칭의 심판(좌·우 2:2 균형) · 편향된 참격(반면) · 연대 책임(쉐어) · 45% 판결문 무력화",
                BossId = "stage5_justitia", ArenaResource = "Astella2D/Sephiria/Arenas/iso_stage5",
                BossHp = 60000, HazardDamage = 350, CastScale = .88f,
                Interval = 3.0f, EnragedInterval = 2.35f, Phase2Threshold = .45f, StaggerRequired = 370f,
                Phase2Gimmick = BossPattern.StaggerCheck,
                Patterns = new[]
                {
                    BossPattern.TargetCircle, BossPattern.HalfCleave, BossPattern.ScaleBalance,
                    BossPattern.CounterCharge, BossPattern.StackShare, BossPattern.PartySpread, BossPattern.InOut, BossPattern.RotatingBeams, BossPattern.Cross, BossPattern.Cone
                }
            },
            new EncounterSpec
            {
                Name = "야누스 · 알파 & 오메가", Phase2Name = "각성 · 쌍둥이 시계탑 거신",
                Title = "Stage 6 · 시계탑 정문 (트윈 보스)",
                Summary = "방패 알파 + 창 오메가 동시전 · 네 말뚝 4타워 협동 · 합동 카운터 · 50% 쌍둥이 동시 각성",
                BossId = "stage6_alpha", TwinBossId = "stage6_omega", ArenaResource = "Astella2D/Sephiria/Arenas/iso_stage6",
                BossHp = 68000, HazardDamage = 370, CastScale = .86f,
                Interval = 2.95f, EnragedInterval = 2.3f, Phase2Threshold = .50f, StaggerRequired = 400f,
                Phase2Gimmick = BossPattern.TowerSoak,
                Patterns = new[]
                {
                    BossPattern.TargetCircle, BossPattern.HalfCleave, BossPattern.TowerSoak,
                    BossPattern.CounterCharge, BossPattern.StackShare, BossPattern.PartySpread, BossPattern.TripleLine,
                    BossPattern.InOut, BossPattern.RotatingBeams, BossPattern.Cross, BossPattern.StarFall
                }
            }
        };

        public static EncounterSpec Get(int encounter)
        {
            if (encounter < 0 || encounter >= Specs.Length)
                throw new ArgumentOutOfRangeException(nameof(encounter), encounter, "Encounters are 0-5.");
            return Specs[encounter];
        }

        /// <summary>The first cast of every encounter is the targeted circle; later casts never repeat the previous one.</summary>
        public static BossPattern Next(EncounterSpec spec, int castIndex, BossPattern previous, Random random)
        {
            if (spec == null) throw new ArgumentNullException(nameof(spec));
            if (random == null) throw new ArgumentNullException(nameof(random));
            if (castIndex <= 0 || spec.Patterns.Length < 2) return spec.Patterns.Length > 0 ? spec.Patterns[0] : BossPattern.TargetCircle;
            BossPattern next;
            do next = spec.Patterns[random.Next(spec.Patterns.Length)];
            while (next == previous);
            return next;
        }
    }

    public sealed class Blessing
    {
        public int Id;
        public string Name = "", Description = "";
    }

    /// <summary>Run-long raid tactics / bonuses chosen between stages.</summary>
    public sealed class RunModifiers
    {
        public float Damage = 1, Health = 1, DashCooldown = 1, UltimateGain = 1, DamageTaken = 1, AllyDamage = 1, Cooldown = 1;
        public int ExtraRevives;

        public void Apply(int blessing)
        {
            switch (blessing)
            {
                case 0: Damage *= 1.25f; break;
                case 1: Health *= 1.3f; break;
                case 2: DashCooldown *= .75f; break;
                case 3: UltimateGain *= 1.4f; break;
                case 4: DamageTaken *= .8f; break;
                case 5: ExtraRevives += 1; break;
                case 6: AllyDamage *= 1.4f; break;
                case 7: Cooldown *= .8f; break;
                default: throw new ArgumentOutOfRangeException(nameof(blessing), blessing, "Unknown blessing.");
            }
        }
    }

    public static class Astella2DBlessings
    {
        public const int StartingRevives = 2;

        private static readonly Blessing[] Catalog =
        {
            new Blessing { Id = 0, Name = "별빛의 칼날", Description = "공격력 +25% · 무력화 강화" },
            new Blessing { Id = 1, Name = "은빛 생명", Description = "최대 체력 +30%" },
            new Blessing { Id = 2, Name = "공명의 발걸음", Description = "대시 대기시간 -25%" },
            new Blessing { Id = 3, Name = "공명 가속", Description = "궁극기 충전 +40%" },
            new Blessing { Id = 4, Name = "수정 갑주", Description = "받는 피해 -20%" },
            new Blessing { Id = 5, Name = "별의 가호", Description = "레이드마다 부활 +1회" },
            new Blessing { Id = 6, Name = "원정대의 결의", Description = "동료 공격력 +40%" },
            new Blessing { Id = 7, Name = "신속한 조율", Description = "기술·카운터 대기시간 -20%" }
        };

        public static IReadOnlyList<Blessing> All => Catalog;

        /// <summary>Draws distinct blessings in random order.</summary>
        public static Blessing[] Draw(Random random, int count)
        {
            if (random == null) throw new ArgumentNullException(nameof(random));
            if (count < 0 || count > Catalog.Length) throw new ArgumentOutOfRangeException(nameof(count));
            var pool = new List<Blessing>(Catalog);
            var result = new Blessing[count];
            for (int i = 0; i < count; i++)
            {
                int pick = random.Next(pool.Count);
                result[i] = pool[pick];
                pool.RemoveAt(pick);
            }
            return result;
        }
    }

    public static class Astella2DDamage
    {
        /// <summary>Incoming damage after the strongest active guard and run modifiers. Never negative.</summary>
        public static float Incoming(float amount, float guard, float damageTaken)
        {
            if (float.IsNaN(amount) || float.IsInfinity(amount) || amount <= 0) return 0;
            float g = float.IsNaN(guard) ? 0 : Math.Max(0, Math.Min(.95f, guard));
            float t = float.IsNaN(damageTaken) || damageTaken < 0 ? 1 : damageTaken;
            return amount * (1 - g) * t;
        }
    }
}
