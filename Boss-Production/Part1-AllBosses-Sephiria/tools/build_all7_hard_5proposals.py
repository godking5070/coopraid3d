"""
Astella Part 1 — All 7 Bosses x 5 Enlarged Hard Design Proposals (35 Total) Builder
Preserves ALL existing Normal & Hard boss production assets 100% untouched!

Outputs exclusively to:
  Boss-Production/Part1-AllBosses-Sephiria/Proposals-Hard-5Designs/
    - Raw/<boss_slug>/<boss_slug>_hard_prop_<A..E>.jpg
    - Native-128px/<boss_slug>/<boss_slug>_hard_prop_<A..E>.png
    - Scaled-2x/<boss_slug>/<boss_slug>_hard_prop_<A..E>_2x.png
    - Sheets/Compare_<boss_slug>_Hard_5Proposals.png  (7 individual boss sheets: Existing Hard + A..E + 1:1 Normal & Hero)
    - Preview-All7Bosses-35HardProposals.png         (Grand 7x6 Master Overview Sheet)
    - index.html                                     (Standalone Mobile+PC Interactive 35-Proposal Hard Gallery)
    - proposals_manifest.json
  Plus convenience root copy:
    - <repo_root>/보스_하드_5시안_비교갤러리.html
"""
from __future__ import annotations

import base64
import io
import json
import shutil
import sys
from pathlib import Path
from PIL import Image, ImageDraw

REPO_ROOT = Path(__file__).resolve().parents[3]
S1_TOOLS = REPO_ROOT / "Boss-Production" / "Stage1-Guardian-Sephiria" / "tools"
sys.path.insert(0, str(S1_TOOLS))

import build_stage1_5proposals as p5
import build_stage1_official_4c as p4c

PART1_ROOT = REPO_ROOT / "Boss-Production" / "Part1-AllBosses-Sephiria"
OUT_ROOT   = PART1_ROOT / "Proposals-Hard-5Designs"
RAW_ROOT   = OUT_ROOT / "Raw"
NAT_ROOT   = OUT_ROOT / "Native-128px"
SC2_ROOT   = OUT_ROOT / "Scaled-2x"
SHEET_ROOT = OUT_ROOT / "Sheets"

BRAIN_MAIN = Path(r"C:\Users\godki\.gemini\antigravity-cli\brain\0c8a3478-426a-4c3e-8d70-fe7b7a8ba5f8")

CANVAS = 128
FOOT_X, FOOT_Y = 64, 118

BOSS_SPECS = [
    {
        "stage": "Stage 1", "slug": "s1_guardian",
        "ko": "마을의 수호자 · 하드", "en": "Awakened Village Guardian", "arena": "마을 광장",
        "accent": "#f0c869", "target_h": 89, "max_w": 116,
        "normal_ref": REPO_ROOT / "Boss-Production/Stage1-Guardian-Sephiria/01_normal/Native-96px/01_normal_front_right.png",
        "normal_ref_label": "확정 노멀 (시안 E · 중장 문지기형)",
        "extra_ref": None,
        "extra_ref_label": "",
        "baseline": REPO_ROOT / "Boss-Production/Stage1-Guardian-Sephiria/02_hard_gargoyle/Native-128px/02_hard_gargoyle_front_right.png",
        "baseline_label": "기존 하드 가고일 (보존)",
        "proposals": [
            ("A", "성채 날개 가고일", "Battlement Winged Gargoyle",
             "노멀 E 성채 견갑 계승 · 보라 안광 가고일 면부 · 낫형 석상 날개 · 태엽 나선 코어 & 철갑 클로",
             BRAIN_MAIN / "s1_hard_prop_a_1797256261521.jpg"),
            ("B", "이중 성문 거신", "Twin-Gate Iron-Wing Titan",
             "거대 이중 철제 성문 날개 · 고지대 성벽 목갑 속 청자색 용광로 안광 · 중장 철밴드 분쇄 주먹",
             BRAIN_MAIN / "s1_hard_prop_b_v2_1797256349001.jpg"),
            ("C", "태엽 각성 수호거신", "Overclocked Astral Colossus",
             "균열 백자 갑주에서 드러난 황금 태엽 & 보라 성광 균열 · 골격형 황동-남청 기계 낫날개 · 발광 클로",
             BRAIN_MAIN / "s1_hard_prop_c_v2_1797256363540.jpg"),
            ("D", "황금 성광 대가고일", "Sovereign Gilded Arch-Gargoyle",
             "왕관·쌍뿔 백자 가고일 투구 · 다층 성당 필리그리 대날개 · 남청 금장 타바드 & 자수정 흉부 코어",
             BRAIN_MAIN / "s1_hard_prop_d_v2_1797256376796.jpg"),
            ("E", "고대 봉쇄 거신", "Monolithic Lockdown Behemoth",
             "날개 대신 쌍성채 석탑 견갑 & 황금 봉인 사슬 · 보라-황금 봉쇄 룬 코어 · 초대형 철밴드 석주 공성 주먹",
             BRAIN_MAIN / "s1_hard_prop_e_v3_1797256900052.jpg"),
        ],
    },
    {
        "stage": "Stage 2", "slug": "s2_flora",
        "ko": "플로라 기어 · 하드", "en": "Awakened Flora Gear", "arena": "기억의 유리 온실",
        "accent": "#5cd6c8", "target_h": 89, "max_w": 118,
        "normal_ref": REPO_ROOT / "Boss-Production/Stage2-FloraGear-Sephiria/01_normal/Native-96px/s2_flora_normal_front_right.png",
        "normal_ref_label": "확정 노멀 (시안 C · 수정 유리온실 여왕)",
        "extra_ref": None,
        "extra_ref_label": "",
        "baseline": REPO_ROOT / "Boss-Production/Stage2-FloraGear-Sephiria/02_hard/Native-128px/s2_flora_hard_front_right.png",
        "baseline_label": "기존 하드본 (보존)",
        "proposals": [
            ("A", "사족 수정 거미여왕", "Quadruped Crystal Arachne",
             "노멀 C 수정 티아라 상체 + 얼음청록·금장 수정 거미하체 · 등 뒤 대형 황금 실타래 & 리본 · 세공 가위",
             BRAIN_MAIN / "s2_hard_prop_a_1797256479464.jpg"),
            ("B", "파쇄 유리온실 포식자", "Shattered Greenhouse Stalker",
             "등 뒤 깨진 아치형 유리온실 날개 · 발광 수정 코르셋 · 백자·금 덩굴 거미다리 · 쌍고리 톱니 대가위",
             BRAIN_MAIN / "s2_hard_prop_b_1797256492551.jpg"),
            ("C", "황금 태엽 거미여왕", "Clockwork Brass Weaver",
             "회전 황금 천문기어 광배 · 얼음청록 태엽 심장 · 황동 관절 6족 거미하체 & 남청 유리 복부 · 초대형 금강 가위",
             BRAIN_MAIN / "s2_hard_prop_c_1797256616366.jpg"),
            ("D", "빙정 가시 유리온실 군주", "Frost-Briar Crystal Sovereign",
             "거대 빙정 첨탑 왕관 & 금가시 광배 · 파쇄 서리유리 드레스 파편 · 6족 수정 가시다리 · 서리 톱니 쌍가위",
             BRAIN_MAIN / "s2_hard_prop_d_1797256645456.jpg"),
            ("E", "대형 태엽 온실거신", "Grand Clockwork Glasshouse",
             "등 뒤 거대 스테인드글라스 온실 돔 & 어깨 돔 · 피스톤 양팔의 초대형 이중기어 포획 가위 · 중장 기어 다리",
             BRAIN_MAIN / "s2_hard_prop_e_v2_1797256317923.jpg"),
        ],
    },
    {
        "stage": "Stage 3", "slug": "s3_campanella",
        "ko": "캄파넬라 · 하드", "en": "Awakened Campanella", "arena": "침묵의 종루",
        "accent": "#8cb8ff", "target_h": 89, "max_w": 118,
        "normal_ref": REPO_ROOT / "Boss-Production/Stage3-Campanella-Sephiria/01_normal/Native-96px/s3_campanella_normal_front_right.png",
        "normal_ref_label": "확정 노멀 (시안 E · 성가대 오르간종)",
        "extra_ref": None,
        "extra_ref_label": "",
        "baseline": REPO_ROOT / "Boss-Production/Stage3-Campanella-Sephiria/02_hard/Native-128px/s3_campanella_hard_front_right.png",
        "baseline_label": "기존 하드본 (보존)",
        "proposals": [
            ("A", "성가대 대오르간 거신", "Grand Pipe-Organ Behemoth",
             "노멀 E 계승 초대형 쌍성당 파이프오르간 · 균열 성가대 가면 & 청광 안광 · 이빨 집게발 · 별종추 & 6족 중장다리",
             BRAIN_MAIN / "s3_hard_prop_a_v2_1797256595430.jpg"),
            ("B", "포식 종루 거미거신", "Fanged Belfry Devourer",
             "종루 목재 들보 & 찢어진 성좌 망토 · 파열된 청광 공명 아가리 · 대형 쌍이빨 앞집게 · 사슬 별종추 & 6족 거미다리",
             BRAIN_MAIN / "s3_hard_prop_b_1797256496094.jpg"),
            ("C", "천문 대성당 오르간종", "Astral Cathedral Chime-Lord",
             "고딕 첨탑 관 & 거대 황금 파이프오르간 태양 광배 · 회전 천문 나침반 링 · 6족 버트레스 다리 & 별종추 지팡이",
             BRAIN_MAIN / "s3_hard_prop_c_v2_1797256619913.jpg"),
            ("D", "파열된 공명 거신", "Resonant Shattered Carillon",
             "전면이 갈라져 황금·청광 종심장이 드러난 공명 갑각 · 연기 뿜는 파손 오르간관 · 사슬 가시장갑 & 6족 공성다리",
             BRAIN_MAIN / "s3_hard_prop_d_1797256538987.jpg"),
            ("E", "심연 성가대 합창거신", "Choir-Winged Bell Sovereign",
             "세라핌형 황금 오르간 날개 · 삼중 성가대 가면 왕관 & 가시 광배 · 6족 금장 칼날다리 · 초대형 이중링 별종 해머",
             BRAIN_MAIN / "s3_hard_prop_e_v2_1797256632156.jpg"),
        ],
    },
    {
        "stage": "Stage 4", "slug": "s4_marionette",
        "ko": "마리오네트 · 하드", "en": "Awakened Marionette", "arena": "버려진 오페라 극장",
        "accent": "#c896ff", "target_h": 90, "max_w": 116,
        "normal_ref": REPO_ROOT / "Boss-Production/Stage4-Marionette-Sephiria/01_normal/Native-96px/s4_marionette_normal_front_right.png",
        "normal_ref_label": "확정 노멀 (시안 D · 암막 극장 귀족)",
        "extra_ref": None,
        "extra_ref_label": "",
        "baseline": REPO_ROOT / "Boss-Production/Stage4-Marionette-Sephiria/02_hard/Native-128px/s4_marionette_hard_front_right.png",
        "baseline_label": "기존 하드본 (보존)",
        "proposals": [
            ("A", "열린 태엽 흉곽 귀족", "Split-Mask Clockwork Sovereign",
             "노멀 D 광대왕관 가면이 수직 분할되어 보라 시계눈 노출 · 찢어진 암막 망토 속 황금 태엽 흉곽 · 4갈고리 팔",
             BRAIN_MAIN / "s4_hard_prop_a_1797256346431.jpg"),
            ("B", "거대 샹들리에 꼭두각시", "Grand Chandelier Puppeteer",
             "어깨 뒤 보라 불꽃 초대형 황금 샹들리에 조종 아치 · 균열 광대왕관 · 노출 태엽 갈비뼈 · 보라 인형실 4팔",
             BRAIN_MAIN / "s4_hard_prop_b_1797256271580.jpg"),
            ("C", "폭주 태엽 오페라 거신", "Overclocked Opera Automaton",
             "중장 백자-남청 오페라 갑주 거신 · 활짝 열린 황동 흉곽 속 회전 태엽 & 자수정 심장 · 대형 4철갑 발톱팔",
             BRAIN_MAIN / "s4_hard_prop_c_1797256284360.jpg"),
            ("D", "암막 극장 유령왕", "Phantom Curtain Colossus",
             "날개처럼 펼쳐진 자주빛 벨벳 암막 커튼 망토 & 금술 · 분할 턱 가면 & 보라 안광 · 오르간 갈비뼈 코어 & 4팔",
             BRAIN_MAIN / "s4_hard_prop_d_1797256368911.jpg"),
            ("E", "별빛 비극 대역인형", "Astral Tragedy Stand-In",
             "파손된 쌍가면 왕관 · 밤하늘 성좌 비극 망토 & 빛나는 보라 인형실 격자 · 노출 태엽 심장 & 4조종십자 팔",
             BRAIN_MAIN / "s4_hard_prop_e_1797256318383.jpg"),
        ],
    },
    {
        "stage": "Stage 5", "slug": "s5_justitia",
        "ko": "유스티티아 · 하드", "en": "Awakened Justitia", "arena": "성채 재판소",
        "accent": "#ff9e8a", "target_h": 90, "max_w": 118,
        "normal_ref": REPO_ROOT / "Boss-Production/Stage5-Justitia-Sephiria/01_normal/Native-96px/s5_justitia_normal_front_right.png",
        "normal_ref_label": "확정 노멀 (시안 C · 성광 대법관)",
        "extra_ref": REPO_ROOT / "Boss-Production/Stage5-Justitia-Sephiria/Hard-Candidate-PropD/s5_justitia_hard_base_propD_96px.png",
        "extra_ref_label": "하드 업그레이드 기반 (보관 시안 D · 석상 날개 심판관)",
        "baseline": REPO_ROOT / "Boss-Production/Stage5-Justitia-Sephiria/02_hard/Native-128px/s5_justitia_hard_front_right.png",
        "baseline_label": "기존 하드본 (보존)",
        "proposals": [
            ("A", "각성 석상날개 대심판관", "Awakened Winged Adjudicator",
             "보관 시안 D 정통 진화 · 확장된 대리석-황금 석상 날개 · 사자문장 성기사 견갑 · 진홍 안대 · 처형 대검 & 발광 천칭",
             BRAIN_MAIN / "s5_hard_prop_a_1797256272286.jpg"),
            ("B", "성광 세라핌 대법관", "Radiant Seraph Justiciar",
             "시안 D 기반 4단 세라핌 석상-금장 날개 · 작열하는 태양 광배 · 발키리 백자 갑주 & 진홍-남청 타바드 · 성광 클레이모어",
             BRAIN_MAIN / "s5_hard_prop_b_1797256393655.jpg"),
            ("C", "균열 석상 폭주 심판관", "Cracked Marble Berserk Arbiter",
             "시안 D 석상 갑주와 날개 전체에 황금-보라 균열 폭주 · 휘날리는 은백 갈기 & 찢어진 진홍 안대 · 초대형 톱니 대검",
             BRAIN_MAIN / "s5_hard_prop_c_1797256317856.jpg"),
            ("D", "대성당 아치날개 군주", "Cathedral Arch-Winged Sovereign",
             "시안 D 날개를 고딕 아치·남청 스테인드 창틀 날개로 승격 · 날개 끝 대형 쌍천칭 현수 · 제왕관 & 룬 처형 대검",
             BRAIN_MAIN / "s5_hard_prop_d_1797256407130.jpg"),
            ("E", "태엽 날개 재판 거신", "Clockwork-Winged Tribunal Titan",
             "시안 D 석상 날개에 황동 태엽 깃털날 & 회전 기어 광배 결합 · 확장 성채 견갑 · 기어 크로스가드 대검 & 재판 천칭",
             BRAIN_MAIN / "s5_hard_prop_e_1797256421602.jpg"),
        ],
    },
    {
        "stage": "Stage 6-A", "slug": "s6_alpha",
        "ko": "야누스 · 알파 (방패) · 하드", "en": "Awakened Janus Alpha", "arena": "시계탑 정문",
        "accent": "#76d0ff", "target_h": 89, "max_w": 116,
        "normal_ref": REPO_ROOT / "Boss-Production/Stage6-JanusAlpha-Sephiria/01_normal/Native-96px/s6_alpha_normal_front_right.png",
        "normal_ref_label": "확정 노멀 (시안 A · 시계탑 육각 수문장)",
        "extra_ref": None,
        "extra_ref_label": "",
        "baseline": REPO_ROOT / "Boss-Production/Stage6-JanusAlpha-Sephiria/02_hard/Native-128px/s6_alpha_hard_front_right.png",
        "baseline_label": "기존 하드본 (보존)",
        "proposals": [
            ("A", "3단 균열 성문 거신", "Tri-Fractured Gate Colossus",
             "노멀 A 정통 진화 · 갈라진 보라 V바이저 · 노출 황금 나선 태엽 흉갑 · 상단이 솟아오른 3단 균열 경첩 대방패",
             BRAIN_MAIN / "s6a_hard_prop_a_1797256264116.jpg"),
            ("B", "폭주 태엽 육각 타이탄", "Overclocked Hex-Gear Titan",
             "어깨 뒤 거대 황금 태엽 톱니 날개 · 바이저와 흉부 코어의 보라 폭주 균열 · 톱니 테두리 육각 시계 대방패",
             BRAIN_MAIN / "s6a_hard_prop_b_1797256276780.jpg"),
            ("C", "시계탑 쌍방패 요새거신", "Dual-Gate Fortress Juggernaut",
             "대성당 첨탑 견갑 & 왕관 투구 · 자수정-황금 용광로 태엽 흉부 · 보라 로마숫자가 빛나는 쌍문형 성당 대방패",
             BRAIN_MAIN / "s6a_hard_prop_c_1797256294330.jpg"),
            ("D", "성광 시계추 수문거신", "Astral Pendulum Bulwark",
             "투구 뒤 부유하는 황금 로마숫자 시계링 광배 · 흉부 코어 아래 매달린 황금 시계추 · 균열 육각 성광수정 대방패",
             BRAIN_MAIN / "s6a_hard_prop_d_1797256305426.jpg"),
            ("E", "심연 태엽 공성 거신", "Abyssal Clockwork Siege-Golem",
             "초중량 웅크린 요새 공성 거신 실루엣 · 중첩 철갑 성벽 견갑 · 육중한 균열 성문 공성 방패 & 폭주 보라 심장",
             BRAIN_MAIN / "s6a_hard_prop_e_1797256318730.jpg"),
        ],
    },
    {
        "stage": "Stage 6-B", "slug": "s6_omega",
        "ko": "야누스 · 오메가 (창) · 하드", "en": "Awakened Janus Omega", "arena": "시계탑 정문",
        "accent": "#a898ff", "target_h": 89, "max_w": 118,
        "normal_ref": REPO_ROOT / "Boss-Production/Stage6-JanusOmega-Sephiria/01_normal/Native-96px/s6_omega_normal_front_right.png",
        "normal_ref_label": "확정 노멀 (시안 A · 열쇠창 기동 기사)",
        "extra_ref": None,
        "extra_ref_label": "",
        "baseline": REPO_ROOT / "Boss-Production/Stage6-JanusOmega-Sephiria/02_hard/Native-128px/s6_omega_hard_front_right.png",
        "baseline_label": "기존 하드본 (보존)",
        "proposals": [
            ("A", "쌍날 초승달 할버드 군주", "Twin-Crescent Halberd Overlord",
             "노멀 A 정통 진화 · 갈라진 보라 바이저 · 노출 황금 스프링 태엽 흉부 · 찢어진 남보라 망토 · 쌍초승달 태엽 할버드",
             BRAIN_MAIN / "s6b_hard_prop_a_1797256262816.jpg"),
            ("B", "폭주 시계바늘 용기사", "Overclocked Clock-Hand Dragoon",
             "뒤로 젖힌 날개형 용기사 투구 & 보라 안광 · 어깨 뒤 황동 시계바늘-기어 광배 · 쌍갈래 초승달 열쇠 할버드",
             BRAIN_MAIN / "s6b_hard_prop_b_1797256290217.jpg"),
            ("C", "성좌 쌍초승달 돌격수", "Constellation Crescent Lancer",
             "넓은 어깨 갑주 & 별무늬 쌍남보라 망토 · 자수정-황금 태엽 코어 · 황금 기어링 가드 초승달 열쇠 장창",
             BRAIN_MAIN / "s6b_hard_prop_c_1797256316366.jpg"),
            ("D", "균열 황금 태엽 창군주", "Fractured Gilded Glaive Titan",
             "보라 성광 균열이 퍼진 백자-고금 갑주 · 날카롭게 솟은 이중 견갑 · 노출 태엽 흉부 · 양날 초승달 열쇠 글레이브",
             BRAIN_MAIN / "s6b_hard_prop_d_1797256332108.jpg"),
            ("E", "시계탑 각성 사신창기사", "Clocktower Executioner Lancer",
             "왕관형 분할 보라 바이저 투구 · 하이칼라 남보라 처형 망토 · 황금 코일 흉갑 · 비대칭 보라빛 초승달 사신 할버드",
             BRAIN_MAIN / "s6b_hard_prop_e_1797256344532.jpg"),
        ],
    },
]


def img_to_b64(im: Image.Image) -> str:
    buf = io.BytesIO()
    im.save(buf, format="PNG")
    return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode("ascii")


def load_hero_ref() -> Image.Image:
    heroes = p5.load_reference_heroes()
    if heroes:
        return heroes[0][1]
    return Image.new("RGBA", (24, 24), (0, 0, 0, 0))


def clean_green_fringe(im: Image.Image) -> Image.Image:
    """Remove any lingering neon-green chroma-key spill pixels on outer edges without harming ice-teal/cyan."""
    out = im.copy()
    px = out.load()
    w, h = out.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a == 0:
                continue
            # Pure chroma-key green spill: G strongly dominates both R and B (unlike cyan/teal where B is high!)
            if g > 130 and g - r > 55 and g - b > 65:
                # Check if touches transparency
                near_alpha = False
                for dy in (-1, 0, 1):
                    for dx in (-1, 0, 1):
                        nx, ny = x + dx, y + dy
                        if 0 <= nx < w and 0 <= ny < h and px[nx, ny][3] == 0:
                            near_alpha = True
                            break
                    if near_alpha:
                        break
                if near_alpha:
                    px[x, y] = (0, 0, 0, 0)
                else:
                    # Desaturate green tint to warm stone/gold neutral
                    lum = int(0.45 * r + 0.35 * g + 0.20 * b)
                    px[x, y] = (min(255, lum + 10), lum, min(255, lum + 8), a)
    return out


def build_boss_sheet(boss_rec: dict, hero_im: Image.Image, out_path: Path):
    f_title = p5.load_font(22, bold=True)
    f_sub   = p5.load_font(13, bold=False)
    f_card  = p5.load_font(15, bold=True)
    f_tag   = p5.load_font(12, bold=True)
    f_sm    = p5.load_font(11, bold=False)

    cards = [
        {
            "code": "기존 하드", "title": boss_rec["baseline_label"],
            "en": "Current Preserved Hard Baseline",
            "desc": "현재 저장소에 제작된 기존 하드본 (비교 기준선 · 원본 그대로 보존)",
            "im": boss_rec["baseline_im"], "colors": boss_rec["baseline_colors"],
            "is_base": True,
        }
    ] + [
        {
            "code": f"시안 {p['code']}", "title": p["ko"], "en": p["en"],
            "desc": p["desc"], "im": p["im"], "colors": p["colors"],
            "is_base": False,
        }
        for p in boss_rec["proposals"]
    ]

    cols = 3
    rows = 2
    cw, ch = 448, 344
    pad = 16
    top_h = 84
    W = pad + cols * (cw + pad)
    H = top_h + rows * (ch + pad) + 14

    sheet = Image.new("RGBA", (W, H), (16, 18, 26, 255))
    d = ImageDraw.Draw(sheet)
    d.text((20, 14), f"ASTELLA · {boss_rec['stage']} 「{boss_rec['ko']} ({boss_rec['en']})」 하드 5종 시안 비교", fill=(246, 206, 118, 255), font=f_title)
    extra_note = f" · ★업그레이드 기반: {boss_rec['extra_ref_label']}" if boss_rec["extra_ref_im"] is not None else ""
    d.text((20, 48), f"아레나: {boss_rec['arena']} | 대형 128×128 네이티브 · 진화 기준: {boss_rec['normal_ref_label']}{extra_note}", fill=(170, 198, 224, 255), font=f_sub)

    # 1:1 exact pixel ratio at 1.5x scale: Hard 128 -> 192, Normal 96 -> 144, Hero 24 -> 36!
    norm_15x = (boss_rec["extra_ref_im"] or boss_rec["normal_ref_im"]).resize((144, 144), Image.Resampling.NEAREST)
    norm_lbl = "기반 D (1:1)" if boss_rec["extra_ref_im"] is not None else "확정노멀 1:1"
    hero_15x = hero_im.resize((36, 36), Image.Resampling.NEAREST)

    for idx, card in enumerate(cards):
        r, c = divmod(idx, cols)
        x0 = pad + c * (cw + pad)
        y0 = top_h + r * (ch + pad)
        is_base = card["is_base"]
        fill = (32, 34, 48, 255) if is_base else (24, 29, 40, 255)
        outl = (232, 192, 92, 255) if is_base else (86, 102, 134, 255)
        d.rounded_rectangle([x0, y0, x0 + cw, y0 + ch], radius=12, fill=fill, outline=outl, width=2 if is_base else 1)

        bcol = (238, 198, 96, 255) if is_base else (200, 152, 255, 255)
        bw_tag = 76 if is_base else 68
        d.rounded_rectangle([x0 + 12, y0 + 10, x0 + 12 + bw_tag, y0 + 34], radius=6, fill=bcol)
        d.text((x0 + 19, y0 + 13), card["code"], fill=(20, 16, 28, 255), font=f_tag)
        d.text((x0 + 20 + bw_tag, y0 + 11), card["title"], fill=(248, 244, 236, 255), font=f_card)
        d.text((x0 + 14, y0 + 40), f"{card['en']} · {card['colors']}색 · 128×128 대형 하드", fill=(162, 182, 210, 255), font=f_sm)

        # Preview box: left = 1:1 Normal/PropD reference (144px), center-right = Hard 1.5x (192px), far-right = Hero 1.5x (36px)
        bx0, by0, bw, bh = x0 + 12, y0 + 60, cw - 24, 224
        d.rounded_rectangle([bx0, by0, bx0 + bw, by0 + bh], radius=8, fill=(84, 80, 76, 255), outline=(120, 114, 108, 255))

        # Common ground baseline at y = by0 + 192 (foot_y for Hard 118*1.5=177 -> top at by0+15; Normal 86*1.5=129 -> top at by0+63; Hero ~22*1.5=33 -> top at by0+159)
        ground_y = by0 + 192
        d.line([(bx0 + 10, ground_y), (bx0 + bw - 10, ground_y)], fill=(68, 64, 62, 255), width=1)
        d.ellipse([bx0 + 22, ground_y - 8, bx0 + 120, ground_y + 8], fill=(56, 52, 50, 255))
        d.ellipse([bx0 + 178, ground_y - 10, bx0 + 324, ground_y + 10], fill=(54, 50, 48, 255))
        d.ellipse([bx0 + 364, ground_y - 5, bx0 + 400, ground_y + 5], fill=(56, 52, 50, 255))

        # Paste 1:1 Normal/PropD ref on left
        sheet.alpha_composite(norm_15x, (bx0 + 2, ground_y - 129))
        d.text((bx0 + 32, by0 + 204), norm_lbl, fill=(214, 224, 238, 255), font=f_sm)

        # Arrow Normal -> Hard
        d.text((bx0 + 132, by0 + 126), "▶", fill=(246, 214, 126, 255), font=f_card)

        # Paste Hard sprite 1.5x (192x192)
        sp_15x = card["im"].resize((192, 192), Image.Resampling.NEAREST)
        sheet.alpha_composite(sp_15x, (bx0 + 154, ground_y - 177))
        d.text((bx0 + 222, by0 + 204), "하드 128px", fill=(250, 224, 146, 255), font=f_sm)

        # Paste Hero 1.5x (36x36)
        sheet.alpha_composite(hero_15x, (bx0 + 364, ground_y - 34))
        d.text((bx0 + 356, by0 + 204), "유저 1:1", fill=(208, 232, 214, 255), font=f_sm)

        # Description line wrapped cleanly (2 lines)
        desc = card["desc"]
        if len(desc) > 42:
            mid = desc.rfind("·", 0, 42)
            if mid > 10:
                line1, line2 = desc[:mid + 1].strip(), desc[mid + 1:].strip()
            else:
                line1, line2 = desc[:42], desc[42:]
            d.text((x0 + 14, y0 + 294), line1, fill=(220, 228, 240, 255), font=f_sm)
            d.text((x0 + 14, y0 + 313), line2, fill=(186, 200, 220, 255), font=f_sm)
        else:
            d.text((x0 + 14, y0 + 300), desc, fill=(220, 228, 240, 255), font=f_sm)

    out_path.parent.mkdir(parents=True, exist_ok=True)
    sheet.convert("RGB").save(out_path)


def build_grand_overview(boss_records: list[dict], out_path: Path):
    f_title = p5.load_font(24, bold=True)
    f_sub   = p5.load_font(13, bold=False)
    f_boss  = p5.load_font(15, bold=True)
    f_sm    = p5.load_font(11, bold=False)

    pad_l = 248
    cell = 192
    gap = 10
    row_h = cell + 44
    top_h = 86
    W = pad_l + 6 * (cell + gap) + 18
    H = top_h + len(boss_records) * (row_h + 10) + 16

    im = Image.new("RGBA", (W, H), (14, 17, 24, 255))
    d = ImageDraw.Draw(im)
    d.text((20, 14), "ASTELLA Part 1 · 전체 7종 보스 대형 하드 5시안 마스터 일람표 (기존 하드 + 시안 A~E · 총 35종)", fill=(246, 208, 120, 255), font=f_title)
    d.text((20, 48), "모든 하드 시안은 확정 노멀(Stage 5는 보관 시안 D)에서 진화한 128×128 대형 4-C 로열 아스트랄 규격 · 기존 노멀/하드 100% 보존", fill=(172, 198, 224, 255), font=f_sub)

    col_headers = ["기존 하드 (보존)", "하드 시안 A", "하드 시안 B", "하드 시안 C", "하드 시안 D", "하드 시안 E"]
    for ci, ch in enumerate(col_headers):
        cx = pad_l + ci * (cell + gap)
        col = (242, 200, 96, 255) if ci == 0 else (206, 168, 255, 255)
        d.text((cx + 46, top_h - 22), ch, fill=col, font=f_boss)

    for ri, br in enumerate(boss_records):
        y0 = top_h + ri * (row_h + 10)
        d.rounded_rectangle([14, y0, W - 14, y0 + row_h], radius=10, fill=(22, 26, 37, 255), outline=(68, 80, 108, 255))
        d.text((24, y0 + 16), br["stage"], fill=(242, 200, 96, 255), font=f_sm)
        d.text((24, y0 + 34), br["ko"], fill=(248, 244, 236, 255), font=f_boss)
        d.text((24, y0 + 58), br["en"], fill=(158, 180, 208, 255), font=f_sm)
        d.text((24, y0 + 78), f"아레나: {br['arena']}", fill=(138, 162, 186, 255), font=f_sm)

        # Mini confirmed Normal (or Prop D for S5) thumbnail in left panel!
        ref_im = br["extra_ref_im"] or br["normal_ref_im"]
        ref_lbl = "기반: 보관 시안 D" if br["extra_ref_im"] is not None else "기반: 확정 노멀"
        d.rounded_rectangle([24, y0 + 102, 126, y0 + 220], radius=6, fill=(68, 64, 62, 255), outline=(112, 108, 106, 255))
        im.alpha_composite(ref_im.resize((96, 96), Image.Resampling.NEAREST), (27, y0 + 106))
        d.text((30, y0 + 203), ref_lbl, fill=(236, 224, 186, 255), font=f_sm)

        row_items = [("기존 하드본", br["baseline_im"], True)] + [(p["ko"], p["im"], False) for p in br["proposals"]]
        for ci, (lbl, sp_im, is_b) in enumerate(row_items):
            cx = pad_l + ci * (cell + gap)
            bg_c = (74, 70, 68, 255) if is_b else (84, 80, 76, 255)
            out_c = (224, 184, 86, 255) if is_b else (112, 118, 138, 255)
            d.rounded_rectangle([cx, y0 + 8, cx + cell, y0 + 8 + cell], radius=8, fill=bg_c, outline=out_c, width=2 if is_b else 1)
            d.ellipse([cx + 34, y0 + 172, cx + 158, y0 + 190], fill=(54, 50, 48, 255))
            im.alpha_composite(sp_im.resize((192, 192), Image.Resampling.NEAREST), (cx, y0 + 6))
            d.text((cx + 8, y0 + cell + 15), lbl[:16], fill=(228, 232, 244, 255), font=f_sm)

    im.convert("RGB").save(out_path)


def build_html_gallery(boss_records: list[dict], hero_im: Image.Image) -> str:
    hero_b64 = img_to_b64(hero_im)
    data = []
    for br in boss_records:
        data.append({
            "stage": br["stage"],
            "slug": br["slug"],
            "ko": br["ko"],
            "en": br["en"],
            "arena": br["arena"],
            "accent": br["accent"],
            "normalRef": {
                "label": br["normal_ref_label"],
                "src": img_to_b64(br["normal_ref_im"]),
            },
            "extraRef": {
                "label": br["extra_ref_label"],
                "src": img_to_b64(br["extra_ref_im"]),
            } if br["extra_ref_im"] is not None else None,
            "baseline": {
                "code": "기존 하드",
                "ko": br["baseline_label"],
                "en": "Preserved Hard Baseline",
                "desc": "현재 저장소에 제작되어 있는 기존 하드본 (비교 기준선 · 100% 보존)",
                "colors": br["baseline_colors"],
                "src": img_to_b64(br["baseline_im"]),
            },
            "proposals": [
                {
                    "code": p["code"],
                    "ko": p["ko"],
                    "en": p["en"],
                    "desc": p["desc"],
                    "colors": p["colors"],
                    "src": img_to_b64(p["im"]),
                }
                for p in br["proposals"]
            ],
        })

    payload_json = json.dumps({"hero": hero_b64, "bosses": data}, ensure_ascii=False)

    return f"""<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=2.0" />
<title>ASTELLA · 보스 7종 대형 하드 5시안 비교 갤러리 (총 35종)</title>
<style>
  :root {{
    --bg: #0f1119;
    --panel: #171b27;
    --card: #1d2233;
    --border: #323c56;
    --gold: #f2ca70;
    --purple: #c89bff;
    --cyan: #7fd4ff;
    --text: #eef2fa;
    --muted: #9eb0cc;
  }}
  * {{ box-sizing: border-box; }}
  html, body {{
    margin: 0; padding: 0; max-width: 100%; overflow-x: clip;
    background: var(--bg); color: var(--text);
    font-family: "Pretendard", "Malgun Gothic", -apple-system, BlinkMacSystemFont, sans-serif;
    line-height: 1.45;
  }}
  header {{
    position: sticky; top: 0; z-index: 50;
    background: rgba(15, 17, 25, 0.95);
    backdrop-filter: blur(8px);
    border-bottom: 1px solid var(--border);
    padding: 12px 16px 10px;
  }}
  .hdr-top {{
    display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 10px;
    max-width: 1500px; margin: 0 auto 10px;
  }}
  .hdr-top > div {{ min-width: 0; }}
  h1 {{ margin: 0; font-size: clamp(16px, 2.3vw, 22px); color: var(--gold); letter-spacing: -0.02em; }}
  .sub {{ font-size: 12px; color: var(--muted); margin-top: 2px; }}
  .controls {{
    display: flex; flex-wrap: wrap; gap: 6px; align-items: center;
  }}
  .btn {{
    background: #232a3e; color: var(--text); border: 1px solid #3c4868;
    border-radius: 8px; padding: 6px 10px; font-size: 12px; cursor: pointer;
    transition: all 0.12s;
  }}
  .btn:hover {{ border-color: var(--gold); }}
  .btn.active {{ background: var(--gold); color: #16141d; border-color: var(--gold); font-weight: 700; }}
  .btn.active-purple {{ background: var(--purple); color: #161224; border-color: var(--purple); font-weight: 700; }}
  .tabs {{
    display: flex; gap: 6px; overflow-x: auto; padding-bottom: 2px;
    max-width: 1500px; margin: 0 auto;
    scrollbar-width: thin;
  }}
  .tab {{
    flex: 0 0 auto;
    background: #191f2e; color: var(--muted); border: 1px solid var(--border);
    border-radius: 999px; padding: 6px 13px; font-size: 12.5px; cursor: pointer;
    white-space: nowrap;
  }}
  .tab.active {{ background: #2d3554; color: #fff; border-color: var(--gold); font-weight: 700; }}
  .tab .picked-badge {{
    display: inline-block; margin-left: 5px; padding: 1px 6px; border-radius: 999px;
    background: var(--gold); color: #17151f; font-size: 10.5px; font-weight: 800;
  }}
  main {{ max-width: 1500px; margin: 0 auto; padding: 16px; }}
  .boss-section {{
    background: var(--panel); border: 1px solid var(--border); border-radius: 14px;
    padding: 16px; margin-bottom: 20px;
  }}
  .boss-hdr {{
    display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 10px;
    margin-bottom: 14px; padding-bottom: 12px; border-bottom: 1px solid #283148;
  }}
  .boss-title {{ font-size: 18px; font-weight: 800; }}
  .boss-meta {{ font-size: 12px; color: var(--muted); margin-top: 2px; }}
  .ref-strip {{
    display: flex; flex-wrap: wrap; gap: 8px; align-items: center;
  }}
  .ref-chip {{
    display: flex; align-items: center; gap: 8px;
    background: #202638; border: 1px solid #3c4866; border-radius: 10px;
    padding: 5px 10px 5px 6px; font-size: 11.5px; color: #d9e4f5;
  }}
  .ref-chip.special {{
    border-color: rgba(255, 158, 138, 0.7); background: #2a2130; color: #ffe0d6;
  }}
  .ref-chip img {{
    width: 44px; height: 44px; image-rendering: pixelated; image-rendering: crisp-edges;
    background: #55514e; border-radius: 6px; border: 1px solid rgba(255,255,255,0.12);
  }}
  .grid {{
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(225px, 1fr));
    gap: 12px;
  }}
  @media (min-width: 1320px) {{
    .grid {{ grid-template-columns: repeat(6, minmax(0, 1fr)); }}
  }}
  @media (max-width: 640px) {{
    header {{ padding: 8px 10px; }}
    .hdr-top {{ gap: 6px; margin-bottom: 6px; }}
    .sub {{ font-size: 11px; }}
    .btn {{ padding: 4px 7px; font-size: 11px; }}
    .tab {{ padding: 5px 10px; font-size: 11.5px; }}
    main {{ padding: 10px; }}
    .boss-section {{ padding: 10px; margin-bottom: 14px; }}
    .boss-title {{ font-size: 15.5px; }}
    .grid {{ grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 8px; }}
    .card {{ padding: 7px; gap: 5px; }}
    .card-name {{ font-size: 12.5px; }}
    .card-desc {{ font-size: 10.5px; }}
    .pick-btn {{ padding: 6px 5px; font-size: 11px; }}
    .summary-bar {{ padding: 8px 10px; }}
    .summary-text {{ font-size: 11.5px; }}
    .copy-btn {{ padding: 6px 10px; font-size: 11.5px; }}
  }}
  .card {{
    background: var(--card); border: 1px solid var(--border); border-radius: 12px;
    padding: 10px; display: flex; flex-direction: column; gap: 8px; min-width: 0;
    transition: transform 0.12s, border-color 0.12s, box-shadow 0.12s;
  }}
  .card.is-base {{ border-color: rgba(242, 202, 112, 0.55); }}
  .card.selected {{
    border-color: #6df2a4; box-shadow: 0 0 0 2px rgba(109, 242, 164, 0.35);
    background: #1d2b2e;
  }}
  .card-top {{ display: flex; align-items: center; justify-content: space-between; gap: 6px; }}
  .code-pill {{
    font-size: 11px; font-weight: 800; padding: 2px 8px; border-radius: 6px;
    background: #362c54; color: var(--purple);
  }}
  .card.is-base .code-pill {{ background: var(--gold); color: #1a1622; }}
  .colors-pill {{ font-size: 10.5px; color: var(--muted); }}
  .stage-box {{
    position: relative; width: 100%; aspect-ratio: 1 / 1;
    border-radius: 9px; overflow: hidden;
    display: flex; align-items: center; justify-content: center;
    cursor: zoom-in;
    border: 1px solid rgba(255,255,255,0.08);
  }}
  .bg-stone {{ background: radial-gradient(circle at 50% 80%, #3b3837 0%, #57534f 48%, #645f5a 100%); }}
  .bg-dark  {{ background: #1c1e28; }}
  .bg-light {{ background: #d4d0c8; }}
  .bg-check {{
    background-color: #5b5e68;
    background-image: linear-gradient(45deg, #4b4e58 25%, transparent 25%),
      linear-gradient(-45deg, #4b4e58 25%, transparent 25%),
      linear-gradient(45deg, transparent 75%, #4b4e58 75%),
      linear-gradient(-45deg, transparent 75%, #4b4e58 75%);
    background-size: 16px 16px;
    background-position: 0 0, 0 8px, 8px -8px, -8px 0;
  }}
  .sprite-wrap {{
    position: relative; width: 100%; height: 100%;
    display: flex; align-items: flex-end; justify-content: center; padding-bottom: 6%;
  }}
  .sprite-img {{
    image-rendering: pixelated; image-rendering: crisp-edges;
    display: block; flex: 0 0 auto;
  }}
  .norm-ghost {{
    image-rendering: pixelated; image-rendering: crisp-edges;
    margin-right: -12px; opacity: 0.96; filter: drop-shadow(0 0 2px rgba(0,0,0,0.5));
    pointer-events: none; flex: 0 0 auto;
  }}
  .hero-img {{
    image-rendering: pixelated; image-rendering: crisp-edges;
    position: absolute; right: 6px; bottom: 8%;
    pointer-events: none;
  }}
  .card-name {{ font-size: 13.5px; font-weight: 700; color: #fff; }}
  .card-en {{ font-size: 11px; color: var(--muted); margin-top: -4px; }}
  .card-desc {{ font-size: 11.5px; color: #cad6e8; flex: 1; }}
  .pick-btn {{
    width: 100%; padding: 7px 8px; border-radius: 8px; border: 1px solid #3e4c6b;
    background: #252f44; color: #e2eaf8; font-size: 12px; font-weight: 700; cursor: pointer;
  }}
  .card.selected .pick-btn {{ background: #44d987; color: #102418; border-color: #44d987; }}
  .summary-bar {{
    position: sticky; bottom: 0; z-index: 45;
    background: rgba(16, 20, 31, 0.96); backdrop-filter: blur(8px);
    border-top: 1px solid var(--border); padding: 10px 16px;
  }}
  .summary-inner {{
    max-width: 1500px; margin: 0 auto;
    display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 10px;
  }}
  .summary-text {{ font-size: 12.5px; color: #dce7f7; }}
  .copy-btn {{
    background: var(--gold); color: #18141e; border: none; border-radius: 8px;
    padding: 8px 14px; font-size: 12.5px; font-weight: 800; cursor: pointer;
  }}
  .modal {{
    position: fixed; inset: 0; z-index: 100; display: none;
    background: rgba(8, 10, 16, 0.9); align-items: center; justify-content: center; padding: 14px;
  }}
  .modal.open {{ display: flex; }}
  .modal-box {{
    background: var(--panel); border: 1px solid var(--gold); border-radius: 14px;
    max-width: 640px; width: 100%; padding: 16px; text-align: center;
  }}
  .modal-stage {{
    width: 100%; height: 340px; max-height: 62vh;
    margin: 10px auto; border-radius: 10px; overflow: hidden;
    display: flex; align-items: flex-end; justify-content: center; gap: 6px;
    padding: 12px 12px 24px; position: relative;
  }}
  .modal-legend {{
    display: flex; justify-content: center; gap: 14px; flex-wrap: wrap;
    font-size: 11.5px; color: var(--muted); margin-bottom: 6px;
  }}
</style>
</head>
<body>
<header>
  <div class="hdr-top">
    <div>
      <h1>ASTELLA · Part 1 보스 7종 대형 하드 5시안 비교 갤러리 (총 35종)</h1>
      <div class="sub">128×128 대형 하드 4-C 규격 · 확정 노멀(Stage 5는 보관 시안 D) 기반 진화 · 기존 노멀/하드 100% 보존 · 카드 클릭 시 노멀↔하드 1:1 확대 비교</div>
    </div>
    <div class="controls">
      <span style="font-size:11.5px;color:var(--muted);">배경:</span>
      <button class="btn active" data-bg="bg-stone">석재</button>
      <button class="btn" data-bg="bg-dark">어둠</button>
      <button class="btn" data-bg="bg-light">밝음</button>
      <button class="btn" data-bg="bg-check">투명격자</button>
      <span style="font-size:11.5px;color:var(--muted);margin-left:4px;">크기:</span>
      <button class="btn" data-scale="1">1×</button>
      <button class="btn active" data-scale="1.5">1.5×</button>
      <button class="btn" data-scale="2">2×</button>
      <button class="btn" id="toggleNormal">노멀 1:1 비교</button>
      <button class="btn active" id="toggleHero">플레이어 1:1</button>
    </div>
  </div>
  <div class="tabs" id="bossTabs"></div>
</header>

<main id="content"></main>

<div class="summary-bar">
  <div class="summary-inner">
    <div class="summary-text" id="summaryText">각 보스에서 마음에 드는 하드 시안을 클릭하면 여기 선택 요약이 정리됩니다.</div>
    <button class="copy-btn" id="copyPicks">하드 선택 결과 복사</button>
  </div>
</div>

<div class="modal" id="zoomModal">
  <div class="modal-box">
    <div style="display:flex;justify-content:space-between;align-items:center;gap:8px;">
      <strong id="modalTitle" style="color:var(--gold);font-size:15px;text-align:left;"></strong>
      <button class="btn" id="closeModal">닫기 ✕</button>
    </div>
    <div class="modal-stage bg-stone" id="modalStage">
      <img id="modalNorm" class="sprite-img" style="width:192px;height:192px;margin-bottom:4px;" />
      <img id="modalImg" class="sprite-img" style="width:256px;height:256px;" />
      <img id="modalHero" class="sprite-img" style="width:48px;height:48px;margin-bottom:6px;" />
    </div>
    <div class="modal-legend" id="modalLegend"></div>
    <div id="modalDesc" style="font-size:12.5px;color:#d6e1f2;"></div>
  </div>
</div>

<script>
const DATA = {payload_json};
let activeTab = "all";
let currentBg = "bg-stone";
let currentScale = 1.5;
let showNormal = false;
let showHero = true;
const picks = JSON.parse(localStorage.getItem("astella_hard_5picks_v1") || "{{}}");

function savePicks() {{
  localStorage.setItem("astella_hard_5picks_v1", JSON.stringify(picks));
}}

function renderTabs() {{
  const el = document.getElementById("bossTabs");
  let html = `<button class="tab ${{activeTab === "all" ? "active" : ""}}" data-tab="all">전체 7종 보기 (35하드)</button>`;
  for (const b of DATA.bosses) {{
    const pk = picks[b.slug];
    const badge = pk ? `<span class="picked-badge">${{pk}}</span>` : "";
    html += `<button class="tab ${{activeTab === b.slug ? "active" : ""}}" data-tab="${{b.slug}}">${{b.stage}} ${{b.ko.replace(" · 하드","")}}${{badge}}</button>`;
  }}
  el.innerHTML = html;
  el.querySelectorAll(".tab").forEach(btn => {{
    btn.onclick = () => {{ activeTab = btn.dataset.tab; renderAll(); }};
  }});
}}

function renderSummary() {{
  const lines = [];
  for (const b of DATA.bosses) {{
    if (picks[b.slug]) lines.push(`${{b.stage}} ${{b.ko}}: ${{picks[b.slug]}}`);
  }}
  const el = document.getElementById("summaryText");
  if (!lines.length) {{
    el.textContent = "각 보스에서 마음에 드는 하드 시안을 클릭하면 여기 선택 요약이 정리됩니다.";
  }} else {{
    el.textContent = `하드 선택 완료 (${{lines.length}}/7): ` + lines.join(" | ");
  }}
}}

function makeCard(boss, item, isBase) {{
  const key = isBase ? "기존 하드" : `시안 ${{item.code}}`;
  const selected = picks[boss.slug] === key;
  const effScale = showNormal ? Math.min(currentScale, 1.15) : currentScale;
  const px = Math.round(128 * effScale);
  const npx = Math.round(96 * effScale);
  const hpx = Math.round(24 * effScale);
  const baseRef = boss.extraRef || boss.normalRef;

  const card = document.createElement("div");
  card.className = `card ${{isBase ? "is-base" : ""}} ${{selected ? "selected" : ""}}`;
  card.innerHTML = `
    <div class="card-top">
      <span class="code-pill">${{key}}</span>
      <span class="colors-pill">${{item.colors}}색 · 128px</span>
    </div>
    <div class="stage-box ${{currentBg}}" title="클릭해서 노멀↔하드 1:1 확대 비교">
      <div class="sprite-wrap">
        ${{showNormal ? `<img class="norm-ghost" src="${{baseRef.src}}" style="width:${{npx}}px;height:${{npx}}px;max-width:44%;object-fit:contain;" title="${{baseRef.label}}" />` : ""}}
        <img class="sprite-img" src="${{item.src}}" style="width:${{px}}px;height:${{px}}px;max-width:${{showNormal ? "64%" : "96%"}};max-height:94%;object-fit:contain;" />
        ${{showHero ? `<img class="hero-img" src="${{DATA.hero}}" style="width:${{hpx}}px;height:${{hpx}}px;" />` : ""}}
      </div>
    </div>
    <div class="card-name">${{item.ko}}</div>
    <div class="card-en">${{item.en}}</div>
    <div class="card-desc">${{item.desc}}</div>
    <button class="pick-btn">${{selected ? "✓ 선택됨 (" + key + ")" : "이 하드 시안 선택"}}</button>
  `;
  card.querySelector(".stage-box").onclick = () => openZoom(boss, item, key);
  card.querySelector(".pick-btn").onclick = () => {{
    if (picks[boss.slug] === key) delete picks[boss.slug];
    else picks[boss.slug] = key;
    savePicks();
    renderAll();
  }};
  return card;
}}

function openZoom(boss, item, key) {{
  const baseRef = boss.extraRef || boss.normalRef;
  document.getElementById("modalTitle").textContent = `${{boss.stage}} ${{boss.ko}} · ${{key}} — ${{item.ko}}`;
  const mn = document.getElementById("modalNorm");
  const mi = document.getElementById("modalImg");
  const mh = document.getElementById("modalHero");
  mn.src = baseRef.src;
  mi.src = item.src;
  mh.src = DATA.hero;
  mh.style.display = showHero ? "block" : "none";
  // Responsive 2x exact 1:1 ratio on desktop (Normal 192px : Hard 256px : Hero 48px)
  const narrow = window.innerWidth < 560;
  const sc = narrow ? 1.25 : 2.0;
  mn.style.width = `${{Math.round(96 * sc)}}px`; mn.style.height = `${{Math.round(96 * sc)}}px`;
  mi.style.width = `${{Math.round(128 * sc)}}px`; mi.style.height = `${{Math.round(128 * sc)}}px`;
  mh.style.width = `${{Math.round(24 * sc)}}px`; mh.style.height = `${{Math.round(24 * sc)}}px`;

  document.getElementById("modalStage").className = `modal-stage ${{currentBg}}`;
  document.getElementById("modalLegend").innerHTML =
    `<span>좌: ${{baseRef.label}} (96px)</span><span>중앙: 하드 ${{key}} (128px · ~1.44× 대형화)</span>` +
    (showHero ? `<span>우: 플레이어 (24px)</span>` : "");
  document.getElementById("modalDesc").textContent = `${{item.en}} · ${{item.desc}} (${{item.colors}}색, 128×128 네이티브)`;
  document.getElementById("zoomModal").classList.add("open");
}}

function renderContent() {{
  const root = document.getElementById("content");
  root.innerHTML = "";
  const list = activeTab === "all" ? DATA.bosses : DATA.bosses.filter(b => b.slug === activeTab);
  for (const boss of list) {{
    const sec = document.createElement("section");
    sec.className = "boss-section";
    const extraHtml = boss.extraRef ? `
      <div class="ref-chip special">
        <img src="${{boss.extraRef.src}}" alt="${{boss.extraRef.label}}" />
        <div><strong>★ ${{boss.extraRef.label}}</strong><br/><span style="font-size:10.5px;opacity:0.85;">이 시안을 직접 대형 하드로 업그레이드</span></div>
      </div>` : "";
    sec.innerHTML = `
      <div class="boss-hdr">
        <div>
          <div class="boss-title" style="color:${{boss.accent}}">${{boss.stage}} · ${{boss.ko}} <span style="color:var(--muted);font-weight:500;font-size:14px;">(${{boss.en}})</span></div>
          <div class="boss-meta">아레나: ${{boss.arena}} · 기존 하드 1종(보존) + 신규 대형 하드 시안 5종 (A~E · 128×128)</div>
        </div>
        <div class="ref-strip">
          <div class="ref-chip">
            <img src="${{boss.normalRef.src}}" alt="${{boss.normalRef.label}}" />
            <div><strong>${{boss.normalRef.label}}</strong><br/><span style="font-size:10.5px;color:var(--muted);">96×96 확정 노멀 기준</span></div>
          </div>
          ${{extraHtml}}
        </div>
      </div>
      <div class="grid"></div>
    `;
    const grid = sec.querySelector(".grid");
    grid.appendChild(makeCard(boss, boss.baseline, true));
    for (const p of boss.proposals) {{
      grid.appendChild(makeCard(boss, p, false));
    }}
    root.appendChild(sec);
  }}
}}

function renderAll() {{
  renderTabs();
  renderContent();
  renderSummary();
}}

document.querySelectorAll("[data-bg]").forEach(btn => {{
  btn.onclick = () => {{
    document.querySelectorAll("[data-bg]").forEach(b => b.classList.remove("active"));
    btn.classList.add("active");
    currentBg = btn.dataset.bg;
    renderContent();
  }};
}});
document.querySelectorAll("[data-scale]").forEach(btn => {{
  btn.onclick = () => {{
    document.querySelectorAll("[data-scale]").forEach(b => b.classList.remove("active"));
    btn.classList.add("active");
    currentScale = Number(btn.dataset.scale);
    renderContent();
  }};
}});
document.getElementById("toggleNormal").onclick = (e) => {{
  showNormal = !showNormal;
  e.target.classList.toggle("active-purple", showNormal);
  renderContent();
}};
document.getElementById("toggleHero").onclick = (e) => {{
  showHero = !showHero;
  e.target.classList.toggle("active", showHero);
  renderContent();
}};
document.getElementById("closeModal").onclick = () => document.getElementById("zoomModal").classList.remove("open");
document.getElementById("zoomModal").onclick = (e) => {{ if (e.target.id === "zoomModal") e.target.classList.remove("open"); }};
document.getElementById("copyPicks").onclick = () => {{
  const lines = DATA.bosses.map(b => `${{b.stage}} ${{b.ko}}: ${{picks[b.slug] || "미선택"}}`);
  const txt = lines.join("\\n");
  if (navigator.clipboard) navigator.clipboard.writeText(txt).catch(() => {{}});
  alert("하드 시안 선택 결과가 복사되었습니다:\\n\\n" + txt);
}};

renderAll();
</script>
</body>
</html>
"""


def main():
    for d in (RAW_ROOT, NAT_ROOT, SC2_ROOT, SHEET_ROOT):
        d.mkdir(parents=True, exist_ok=True)

    hero_im = load_hero_ref()
    boss_records = []
    manifest = {
        "mode": "Hard-128px",
        "totalBosses": len(BOSS_SPECS),
        "proposalsPerBoss": 5,
        "totalProposals": 0,
        "bosses": [],
    }

    for spec in BOSS_SPECS:
        slug = spec["slug"]
        raw_dir = RAW_ROOT / slug
        nat_dir = NAT_ROOT / slug
        sc2_dir = SC2_ROOT / slug
        for d in (raw_dir, nat_dir, sc2_dir):
            d.mkdir(parents=True, exist_ok=True)

        base_im = Image.open(spec["baseline"]).convert("RGBA")
        base_colors = p5.count_colors(base_im)
        norm_im = Image.open(spec["normal_ref"]).convert("RGBA")
        extra_im = Image.open(spec["extra_ref"]).convert("RGBA") if spec["extra_ref"] else None

        props_out = []
        props_man = []
        for code, ko, en, desc, src_path in spec["proposals"]:
            dst_raw = raw_dir / f"{slug}_hard_prop_{code}.jpg"
            if src_path.exists():
                shutil.copy2(src_path, dst_raw)
            elif not dst_raw.exists():
                raise FileNotFoundError(f"Missing raw image for {slug} Hard {code}: {src_path}")

            sp_im = p4c.extract_clean_sprite_any(
                dst_raw, CANVAS, FOOT_X, FOOT_Y,
                target_h=spec["target_h"], max_w=spec["max_w"], max_colors=34,
            )
            sp_im = clean_green_fringe(sp_im)

            nat_path = nat_dir / f"{slug}_hard_prop_{code}.png"
            sc2_path = sc2_dir / f"{slug}_hard_prop_{code}_2x.png"
            sp_im.save(nat_path)
            sp_im.resize((CANVAS * 2, CANVAS * 2), Image.Resampling.NEAREST).save(sc2_path)
            cols = p5.count_colors(sp_im)

            props_out.append({
                "code": code, "ko": ko, "en": en, "desc": desc,
                "im": sp_im, "colors": cols,
                "nativePath": str(nat_path.relative_to(REPO_ROOT)).replace("\\", "/"),
            })
            props_man.append({
                "code": code, "ko": ko, "en": en, "desc": desc, "colors": cols,
                "raw": str(dst_raw.relative_to(REPO_ROOT)).replace("\\", "/"),
                "native": str(nat_path.relative_to(REPO_ROOT)).replace("\\", "/"),
                "scaled2x": str(sc2_path.relative_to(REPO_ROOT)).replace("\\", "/"),
            })
            manifest["totalProposals"] += 1

        rec = {
            **spec,
            "baseline_im": base_im,
            "baseline_colors": base_colors,
            "normal_ref_im": norm_im,
            "extra_ref_im": extra_im,
            "proposals": props_out,
        }
        boss_records.append(rec)

        sheet_path = SHEET_ROOT / f"Compare_{slug}_Hard_5Proposals.png"
        build_boss_sheet(rec, hero_im, sheet_path)
        print(f"Built {spec['stage']} {spec['ko']} (5 Hard proposals) -> {sheet_path.name}")

        manifest["bosses"].append({
            "stage": spec["stage"], "slug": slug, "ko": spec["ko"], "en": spec["en"],
            "arena": spec["arena"],
            "normalRef": str(spec["normal_ref"].relative_to(REPO_ROOT)).replace("\\", "/"),
            "extraRef": str(spec["extra_ref"].relative_to(REPO_ROOT)).replace("\\", "/") if spec["extra_ref"] else None,
            "sheet": str(sheet_path.relative_to(REPO_ROOT)).replace("\\", "/"),
            "proposals": props_man,
        })

    grand_path = OUT_ROOT / "Preview-All7Bosses-35HardProposals.png"
    build_grand_overview(boss_records, grand_path)
    print(f"Saved Grand 35-Hard-Proposal Master Sheet: {grand_path}")

    html = build_html_gallery(boss_records, hero_im)
    html_targets = [
        OUT_ROOT / "index.html",
        REPO_ROOT / "보스_하드_5시안_비교갤러리.html",
    ]
    for hp in html_targets:
        hp.write_text(html, encoding="utf-8")
        print(f"Saved Mobile+PC 35-Hard-Proposal HTML Gallery: {hp} ({len(html.encode('utf-8')) / 1024:.1f} KB)")

    man_path = OUT_ROOT / "proposals_manifest.json"
    man_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"DONE! Exported {manifest['totalProposals']} Hard proposals across {manifest['totalBosses']} bosses!")


if __name__ == "__main__":
    main()
