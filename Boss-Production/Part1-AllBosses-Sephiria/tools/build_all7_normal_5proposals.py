"""
Astella Part 1 — All 7 Bosses x 5 Normal Design Proposals (35 Total) Builder
Preserves ALL existing boss production assets 100% untouched!

Outputs exclusively to:
  Boss-Production/Part1-AllBosses-Sephiria/Proposals-Normal-5Designs/
    - Raw/<boss_slug>/<A..E>.jpg
    - Native-96px/<boss_slug>/<boss_slug>_prop_<A..E>.png
    - Scaled-3x/<boss_slug>/<boss_slug>_prop_<A..E>_3x.png
    - Sheets/Compare_<boss_slug>_5Proposals.png (7 individual boss sheets: Baseline + A..E)
    - Preview-All7Bosses-35NormalProposals.png  (Grand 7x5 Master Overview Sheet)
    - index.html                                (Standalone Mobile+PC Interactive 35-Proposal Gallery)
    - proposals_manifest.json
  Plus convenience root copy:
    - <repo_root>/보스_노멀_5시안_비교갤러리.html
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
OUT_ROOT = PART1_ROOT / "Proposals-Normal-5Designs"
RAW_ROOT = OUT_ROOT / "Raw"
NAT_ROOT = OUT_ROOT / "Native-96px"
SC3_ROOT = OUT_ROOT / "Scaled-3x"
SHEET_ROOT = OUT_ROOT / "Sheets"

BRAIN_MAIN = Path(r"C:\Users\godki\.gemini\antigravity-cli\brain\0c8a3478-426a-4c3e-8d70-fe7b7a8ba5f8")
BRAIN_S6B  = BRAIN_MAIN

CANVAS = 96
FOOT_X, FOOT_Y = 48, 86

BOSS_SPECS = [
    {
        "stage": "Stage 1", "slug": "s1_guardian",
        "ko": "마을의 수호자", "en": "Village Guardian", "arena": "마을 광장",
        "accent": "#f0c869", "target_h": 62, "max_w": 88,
        "baseline": REPO_ROOT / "Boss-Production/Stage1-Guardian-Sephiria/01_normal/Native-96px/01_normal_front_right.png",
        "baseline_label": "기존 확정 4-C (보존)",
        "proposals": [
            ("A", "성당 기사형", "Cathedral Sentinel", "고딕 첨탑 투구 · 대형 성문 타워방패 · 플랜지 돌봉",
             BRAIN_MAIN / "s1_prop_a_1797153869594.jpg"),
            ("B", "별빛 성채형", "Astral Citadel Bulwark", "사자 왕관 바이저 · 별빛 남청 흉갑 · 카이트 방패 & 태엽 해머",
             BRAIN_MAIN / "s1_prop_b_1797153890689.jpg"),
            ("C", "고대 석상형", "Ancient Weathered Relic", "균열 금상감 대리석 골렘 · 룬 석판 방패 · 팔각 석주 곤봉",
             BRAIN_MAIN / "s1_prop_c_1797153819051.jpg"),
            ("D", "황금 성광형", "Sovereign Gilded Paladin", "날개 깃장식 투구 · 화려한 금장 필리그리 · 태양 방패 & 모닝스타",
             BRAIN_MAIN / "s1_prop_d_1797153830901.jpg"),
            ("E", "중장 문지기형", "Heavy Gatekeeper Colossus", "낮고 육중한 성채 견갑 · 철제 이중 성문 방패 · 쌍테 철퇴",
             BRAIN_MAIN / "s1_prop_e_1797153845127.jpg"),
        ],
    },
    {
        "stage": "Stage 2", "slug": "s2_flora",
        "ko": "플로라 기어", "en": "Flora Gear", "arena": "기억의 유리 온실",
        "accent": "#5cd6c8", "target_h": 62, "max_w": 90,
        "baseline": REPO_ROOT / "Boss-Production/Stage2-FloraGear-Sephiria/01_normal/Native-96px/s2_flora_normal_front_right.png",
        "baseline_label": "기존 노멀본 (보존)",
        "proposals": [
            ("A", "클래식 온실 인형", "Classic Conservatory Doll", "청록 벨벳 모자 · 유리꽃 돔 · 빅토리아 인형 코트 · 황금 정원가위",
             BRAIN_MAIN / "s2_prop_a_1797153786938.jpg"),
            ("B", "황금 태엽 정원사", "Gilded Clockwork Botanist", "천문 유리 장미 돔 투구 · 주름 갑주 스커트 & 허리 톱니 · 초승달 가위",
             BRAIN_MAIN / "s2_prop_b_1797153806557.jpg"),
            ("C", "수정 유리온실 여왕", "Crystal Glasshouse Maiden", "온실 아치 수정 티아라 · 얼음청록 유리 패널 드레스 · 세공 쌍고리 가위",
             BRAIN_MAIN / "s2_prop_c_1797153816658.jpg"),
            ("D", "야생 장미 가시형", "Briar Rose Sentinel", "꽃잎 후드 & 금가시 왕관 · 호박빛 시계눈 가면 · 톱니 가시 전정가위",
             BRAIN_MAIN / "s2_prop_d_1797153836367.jpg"),
            ("E", "기계 태엽 온실지기", "Apiary Brass Keeper", "풍경 장식 꽃잎 모자 · 호박빛 유리 꿀코어 보일러 흉부 · 대형 이중기어 가위",
             BRAIN_MAIN / "s2_prop_e_apiary_brass_keeper_1797153962454.jpg"),
        ],
    },
    {
        "stage": "Stage 3", "slug": "s3_campanella",
        "ko": "캄파넬라", "en": "Campanella", "arena": "침묵의 종루",
        "accent": "#8cb8ff", "target_h": 62, "max_w": 90,
        "baseline": REPO_ROOT / "Boss-Production/Stage3-Campanella-Sephiria/01_normal/Native-96px/s3_campanella_normal_front_right.png",
        "baseline_label": "기존 노멀본 (보존)",
        "proposals": [
            ("A", "성좌 종루 거미", "Astral Belfry Arachnid", "백자·황금 성당종 몸통 · 별 나침반 후드 망토 · 6족 거미다리 & 황동 종추",
             BRAIN_MAIN / "s3_prop_a_1797153793173.jpg"),
            ("B", "고딕 첨탑 성당종", "Gothic Spire Bell-Golem", "뾰족한 고딕 첨탑 모자 · 쌍성 눈빛 · 성당 아치형 6족 & 대형 청동 종망치",
             BRAIN_MAIN / "s3_prop_b_1797153806747.jpg"),
            ("C", "천문 시계종", "Celestial Orrery Chime", "등 뒤 회전 황금 천구의 광배 · 성좌 케이프 · 가는 침형 6족 & 수정 종추",
             BRAIN_MAIN / "s3_prop_c_1797153827498.jpg"),
            ("D", "균열 고대종", "Cracked Relic Bell-Walker", "푸른 공명 균열 고대 종갑각 · 헤진 남청 망토 · 묵직한 갑각 6족 & 사슬 종추",
             BRAIN_MAIN / "s3_prop_d_1797153838482.jpg"),
            ("E", "성가대 오르간종", "Choir Organ Automaton", "어깨 양측 파이프오르간 차임 날개 · 성가대 가면 · 태엽 6족 & 이중링 종지팡이",
             BRAIN_MAIN / "s3_prop_e_1797153848648.jpg"),
        ],
    },
    {
        "stage": "Stage 4", "slug": "s4_marionette",
        "ko": "기억의 인형사 마리오네트", "en": "Marionette", "arena": "버려진 오페라 극장",
        "accent": "#c896ff", "target_h": 64, "max_w": 90,
        "baseline": REPO_ROOT / "Boss-Production/Stage4-Marionette-Sephiria/01_normal/Native-96px/s4_marionette_normal_front_right.png",
        "baseline_label": "기존 노멀본 (보존)",
        "proposals": [
            ("A", "희비 분할 가면", "Split Comedy-Tragedy", "웃음·울음 분할 백자 가면 · 남청 오페라 코트 · 4구체관절 팔 & 쌍 조종십자",
             BRAIN_MAIN / "s4_prop_a_1797153783942.jpg"),
            ("B", "오페라 유령 지휘자", "Grand Opera Maestro", "깃털 바이콘 모자 & 엘리자베스 러플 칼라 · 긴 연미복 망토 · 4팔 지휘 십자",
             BRAIN_MAIN / "s4_prop_b_1797153793206.jpg"),
            ("C", "태엽 발레리나 인형", "Clockwork Porcelain Prima", "금관 균열 인형 얼굴 · 대형 황동 태엽 열쇠 · 튜튜 플레이트 스커트 & 4팔",
             BRAIN_MAIN / "s4_prop_c_1797153804588.jpg"),
            ("D", "암막 극장 귀족", "Velvet Curtain Aristocrat", "베네치아 광대왕관 가면 · 비대칭 자주빛 암막 망토 · 샹들리에형 4팔 조종십자",
             BRAIN_MAIN / "s4_prop_d_v2_1797153851753.jpg"),
            ("E", "별빛 극장 마법사", "Astral Stage Illusionist", "초승달·별빛 극장 후광 · 별무늬 밤하늘 케이프 · 4팔 푸른 성광 인형실",
             BRAIN_MAIN / "s4_prop_e_1797153826586.jpg"),
        ],
    },
    {
        "stage": "Stage 5", "slug": "s5_justitia",
        "ko": "유스티티아", "en": "Justitia", "arena": "성채 재판소",
        "accent": "#ff9e8a", "target_h": 64, "max_w": 90,
        "baseline": REPO_ROOT / "Boss-Production/Stage5-Justitia-Sephiria/01_normal/Native-96px/s5_justitia_normal_front_right.png",
        "baseline_label": "기존 노멀본 (보존)",
        "proposals": [
            ("A", "고결한 안대 재판관", "Blindfolded Royal Arbiter", "휘날리는 백금 안대 리본 · 월계관 · 날개 천칭 가로대 · 수직 심판 대검",
             BRAIN_MAIN / "s5_prop_a_1797153778883.jpg"),
            ("B", "대성당 천칭 수호기사", "Cathedral Scale Paladin", "안대 감긴 날개 왕관 투구 · 중첩 성당 견갑 · 등 뒤 아치 천칭 · 클레이모어",
             BRAIN_MAIN / "s5_prop_b_1797153982772.jpg"),
            ("C", "성광 대법관", "Radiant High Justiciar", "남청 사법 후드 망토 · 태양 광배 · 진홍 안감 배틀 스커트 · 성광 대검",
             BRAIN_MAIN / "s5_prop_c_1797153807233.jpg"),
            ("D", "석상 날개 심판관", "Winged Marble Adjudicator", "진홍 안대 & 허리띠 · 석상 깃털 날개 끝에 매달린 쌍천칭 · 처형 대검",
             BRAIN_MAIN / "s5_prop_d_1797153855085.jpg"),
            ("E", "기계 천칭 심판기사", "Clockwork Tribunal Knight", "푸른 빛줄기 황금 안대 바이저 · 각진 백자 판금 · 등 뒤 태엽 기어 천칭",
             BRAIN_MAIN / "s5_prop_e_1797153879204.jpg"),
        ],
    },
    {
        "stage": "Stage 6-A", "slug": "s6_alpha",
        "ko": "야누스 · 알파 (방패)", "en": "Janus Alpha", "arena": "시계탑 정문",
        "accent": "#76d0ff", "target_h": 63, "max_w": 90,
        "baseline": REPO_ROOT / "Boss-Production/Stage6-JanusAlpha-Sephiria/01_normal/Native-96px/s6_alpha_normal_front_right.png",
        "baseline_label": "기존 노멀본 (보존)",
        "proposals": [
            ("A", "시계탑 육각 수문장", "Clocktower Hex-Bulwark", "푸른 수평 바이저 · 로마숫자 시계 흉갑 · 거대 육각 시계문자판 타워방패",
             BRAIN_MAIN / "s6a_prop_a_1797153777771.jpg"),
            ("B", "태양문 중장 거신", "Solar-Gate Juggernaut", "왕관 성채 투구 & T자 청광 바이저 · 이중 대형 견갑 · 아치형 태양문 대방패",
             BRAIN_MAIN / "s6a_prop_b_v2_1797153865128.jpg"),
            ("C", "천문 나침반 방패기사", "Astrolabe Bastion", "황금 천문링 목장식 · 별무늬 남청 서코트 · 거대 원형 아스트롤라베 대방패",
             BRAIN_MAIN / "s6a_prop_c_1797153799803.jpg"),
            ("D", "성문 요새 골렘", "Gatehouse Armored Sentinel", "성벽 흉벽 견갑 & 육중한 요새 실루엣 · 분할 철판 리벳 열쇠구멍 공성 방패",
             BRAIN_MAIN / "s6a_prop_d_v2_1797153844231.jpg"),
            ("E", "별빛 수호 방패기사", "Starlight Aegis Warden", "백금 깃털 크레스트 투구 · 비대칭 청색 망토 · 수정 상감 카이트 대방패",
             BRAIN_MAIN / "s6a_prop_e_1797153820773.jpg"),
        ],
    },
    {
        "stage": "Stage 6-B", "slug": "s6_omega",
        "ko": "야누스 · 오메가 (창)", "en": "Janus Omega", "arena": "시계탑 정문",
        "accent": "#a898ff", "target_h": 63, "max_w": 90,
        "baseline": REPO_ROOT / "Boss-Production/Stage6-JanusOmega-Sephiria/01_normal/Native-96px/s6_omega_normal_front_right.png",
        "baseline_label": "기존 노멀본 (보존)",
        "proposals": [
            ("A", "열쇠창 기동 기사", "Keyblade Clockwork Lancer", "날렵한 첨탑 바이저 투구 · 비대칭 남보라 어깨 망토 · 황금 열쇠날 장창",
             BRAIN_S6B / "s6b_prop_a_1797153786689.jpg"),
            ("B", "별빛 용기사 창병", "Astral Dragoon Sentinel", "뒤로 젖힌 날개 크레스트 용기사 투구 · 망토 없는 경쾌 판금 · 쌍날 파르티잔",
             BRAIN_S6B / "s6b_prop_b_1797153800924.jpg"),
            ("C", "초승달 시계바늘 기사", "Crescent Hand-Blade Knight", "남보라 후드 망토 & 매끈한 백자 가면 · 비대칭 견갑 · 초승달 시계바늘 글레이브",
             BRAIN_S6B / "s6b_prop_c_1797153828865.jpg"),
            ("D", "황금 태엽 돌격창병", "Gilded Clock-Spire Charger", "유선형 살렛 투구 · 황금 톱니 견갑 & 쌍리본 · 태엽 핸드가드 나선 마상창",
             BRAIN_S6B / "s6b_prop_d_v2_1797153886564.jpg"),
            ("E", "성좌 쌍날 창기사", "Constellation Twin-Spear", "왕관형 세장 투구 · 백자·남청 롱코트 아머 · 푸른 수정 코어 양날 열쇠 할버드",
             BRAIN_S6B / "s6b_prop_e_v2_1797153903484.jpg"),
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


def build_boss_sheet(boss_rec: dict, hero_im: Image.Image, out_path: Path):
    f_title = p5.load_font(22, bold=True)
    f_sub   = p5.load_font(13, bold=False)
    f_card  = p5.load_font(15, bold=True)
    f_tag   = p5.load_font(12, bold=True)
    f_sm    = p5.load_font(11, bold=False)

    cards = [
        {
            "code": "기존", "title": boss_rec["baseline_label"],
            "en": "Current Preserved Baseline",
            "desc": "현재 제작된 기존 노멀본 (비교 기준선 · 원본 그대로 보존)",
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
    cw, ch = 410, 316
    pad = 16
    top_h = 78
    W = pad + cols * (cw + pad)
    H = top_h + rows * (ch + pad) + 12

    sheet = Image.new("RGBA", (W, H), (18, 21, 28, 255))
    d = ImageDraw.Draw(sheet)
    d.text((20, 14), f"ASTELLA · {boss_rec['stage']} 「{boss_rec['ko']} ({boss_rec['en']})」 노멀 5종 시안 비교", fill=(246, 216, 132, 255), font=f_title)
    d.text((20, 46), f"아레나: {boss_rec['arena']} | Stage 1 4-C 로열 아스트랄(96×96 네이티브) 톤 통일 · 24×24 세피리아 플레이어 1:1 비율 동시 표시", fill=(168, 194, 216, 255), font=f_sub)

    hero_2x = hero_im.resize((48, 48), Image.Resampling.NEAREST)

    for idx, card in enumerate(cards):
        r, c = divmod(idx, cols)
        x0 = pad + c * (cw + pad)
        y0 = top_h + r * (ch + pad)
        is_base = card["is_base"]
        fill = (32, 36, 48, 255) if is_base else (26, 31, 40, 255)
        outl = (232, 192, 92, 255) if is_base else (78, 96, 120, 255)
        d.rounded_rectangle([x0, y0, x0 + cw, y0 + ch], radius=12, fill=fill, outline=outl, width=2 if is_base else 1)

        bcol = (238, 198, 96, 255) if is_base else (142, 202, 246, 255)
        d.rounded_rectangle([x0 + 12, y0 + 10, x0 + 82, y0 + 34], radius=6, fill=bcol)
        d.text((x0 + 20, y0 + 13), card["code"], fill=(20, 18, 28, 255), font=f_tag)
        d.text((x0 + 92, y0 + 11), card["title"], fill=(248, 244, 236, 255), font=f_card)
        d.text((x0 + 14, y0 + 40), f"{card['en']} · {card['colors']}색 · 96×96", fill=(156, 178, 202, 255), font=f_sm)

        # Sprite preview box (2x native = 192x192 + 1:1 hero!)
        bx0, by0, bw, bh = x0 + 14, y0 + 60, cw - 28, 204
        d.rounded_rectangle([bx0, by0, bx0 + bw, by0 + bh], radius=8, fill=(84, 80, 76, 255), outline=(118, 112, 106, 255))
        # Subtle ground shadow
        d.ellipse([bx0 + 102, by0 + 166, bx0 + 228, by0 + 186], fill=(56, 52, 50, 255))
        d.ellipse([bx0 + 278, by0 + 174, bx0 + 318, by0 + 184], fill=(56, 52, 50, 255))

        sp_2x = card["im"].resize((192, 192), Image.Resampling.NEAREST)
        sheet.alpha_composite(sp_2x, (bx0 + 68, by0 + 6))
        sheet.alpha_composite(hero_2x, (bx0 + 274, by0 + 136))
        d.text((bx0 + 266, by0 + 186), "플레이어 1:1", fill=(214, 224, 212, 255), font=f_sm)

        # Native 1x thumbnail in top-left corner of box
        d.rounded_rectangle([bx0 + 6, by0 + 6, bx0 + 66, by0 + 82], radius=5, fill=(44, 46, 56, 255), outline=(92, 98, 114, 255))
        d.text((bx0 + 12, by0 + 8), "1× 원본", fill=(196, 206, 220, 255), font=f_sm)
        sheet.alpha_composite(card["im"].resize((54, 54), Image.Resampling.NEAREST), (bx0 + 9, by0 + 24))

        # Description line wrapped cleanly
        desc = card["desc"]
        if len(desc) > 38:
            mid = desc.rfind("·", 0, 38)
            if mid > 10:
                line1, line2 = desc[:mid + 1].strip(), desc[mid + 1:].strip()
            else:
                line1, line2 = desc[:38], desc[38:]
            d.text((x0 + 14, y0 + 272), line1, fill=(216, 224, 236, 255), font=f_sm)
            d.text((x0 + 14, y0 + 290), line2, fill=(186, 200, 218, 255), font=f_sm)
        else:
            d.text((x0 + 14, y0 + 278), desc, fill=(216, 224, 236, 255), font=f_sm)

    out_path.parent.mkdir(parents=True, exist_ok=True)
    sheet.convert("RGB").save(out_path)


def build_grand_overview(boss_records: list[dict], out_path: Path):
    f_title = p5.load_font(24, bold=True)
    f_sub   = p5.load_font(13, bold=False)
    f_boss  = p5.load_font(15, bold=True)
    f_sm    = p5.load_font(11, bold=False)

    pad_l = 226
    cell = 192
    gap = 10
    row_h = cell + 42
    top_h = 84
    W = pad_l + 6 * (cell + gap) + 16
    H = top_h + len(boss_records) * (row_h + 10) + 16

    im = Image.new("RGBA", (W, H), (16, 19, 26, 255))
    d = ImageDraw.Draw(im)
    d.text((20, 14), "ASTELLA Part 1 · 전체 7종 보스 노멀 5시안 마스터 일람표 (기준본 + 시안 A~E · 총 35종)", fill=(246, 216, 132, 255), font=f_title)
    d.text((20, 48), "모든 시안은 Stage 1 4-C(로열 아스트랄 · Sephiria-Tiny 도트) 96×96 규격 정면 3/4 시점으로 제작 · 기존 작업본 100% 보존", fill=(168, 196, 218, 255), font=f_sub)

    col_headers = ["기존본 (보존)", "시안 A", "시안 B", "시안 C", "시안 D", "시안 E"]
    for ci, ch in enumerate(col_headers):
        cx = pad_l + ci * (cell + gap)
        col = (242, 200, 96, 255) if ci == 0 else (154, 208, 246, 255)
        d.text((cx + 66, top_h - 22), ch, fill=col, font=f_boss)

    for ri, br in enumerate(boss_records):
        y0 = top_h + ri * (row_h + 10)
        d.rounded_rectangle([14, y0, W - 14, y0 + row_h], radius=10, fill=(24, 28, 38, 255), outline=(64, 76, 98, 255))
        d.text((24, y0 + 22), br["stage"], fill=(242, 200, 96, 255), font=f_sm)
        d.text((24, y0 + 42), br["ko"], fill=(248, 244, 236, 255), font=f_boss)
        d.text((24, y0 + 66), br["en"], fill=(156, 178, 202, 255), font=f_sm)
        d.text((24, y0 + 88), f"아레나: {br['arena']}", fill=(138, 162, 186, 255), font=f_sm)

        row_items = [("기존본", br["baseline_im"], True)] + [(p["ko"], p["im"], False) for p in br["proposals"]]
        for ci, (lbl, sp_im, is_b) in enumerate(row_items):
            cx = pad_l + ci * (cell + gap)
            bg_c = (74, 70, 68, 255) if is_b else (84, 80, 76, 255)
            out_c = (224, 184, 86, 255) if is_b else (106, 114, 128, 255)
            d.rounded_rectangle([cx, y0 + 8, cx + cell, y0 + 8 + cell], radius=8, fill=bg_c, outline=out_c, width=2 if is_b else 1)
            d.ellipse([cx + 42, y0 + 166, cx + 150, y0 + 184], fill=(54, 50, 48, 255))
            im.alpha_composite(sp_im.resize((192, 192), Image.Resampling.NEAREST), (cx, y0 + 4))
            d.text((cx + 8, y0 + cell + 14), lbl[:16], fill=(224, 230, 242, 255), font=f_sm)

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
            "baseline": {
                "code": "기존",
                "ko": br["baseline_label"],
                "en": "Preserved Baseline",
                "desc": "현재 저장소에 제작되어 있는 기존 노멀본 (비교 기준선)",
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
<title>ASTELLA · 보스 7종 노멀 5시안 비교 갤러리 (총 35종)</title>
<style>
  :root {{
    --bg: #10131b;
    --panel: #181d29;
    --card: #1d2332;
    --border: #313b52;
    --gold: #f2ca70;
    --cyan: #7fd4ff;
    --text: #eef2f9;
    --muted: #9eb0c9;
  }}
  * {{ box-sizing: border-box; }}
  body {{
    margin: 0; padding: 0;
    background: var(--bg); color: var(--text);
    font-family: "Pretendard", "Malgun Gothic", -apple-system, BlinkMacSystemFont, sans-serif;
    line-height: 1.45;
  }}
  header {{
    position: sticky; top: 0; z-index: 50;
    background: rgba(16, 19, 27, 0.95);
    backdrop-filter: blur(8px);
    border-bottom: 1px solid var(--border);
    padding: 12px 16px 10px;
  }}
  .hdr-top {{
    display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 10px;
    max-width: 1460px; margin: 0 auto 10px;
  }}
  h1 {{ margin: 0; font-size: clamp(16px, 2.4vw, 22px); color: var(--gold); letter-spacing: -0.02em; }}
  .sub {{ font-size: 12px; color: var(--muted); margin-top: 2px; }}
  .controls {{
    display: flex; flex-wrap: wrap; gap: 6px; align-items: center;
  }}
  .btn {{
    background: #242c3f; color: var(--text); border: 1px solid #3c4864;
    border-radius: 8px; padding: 6px 10px; font-size: 12px; cursor: pointer;
    transition: all 0.12s;
  }}
  .btn:hover {{ border-color: var(--gold); }}
  .btn.active {{ background: var(--gold); color: #16141d; border-color: var(--gold); font-weight: 700; }}
  .tabs {{
    display: flex; gap: 6px; overflow-x: auto; padding-bottom: 2px;
    max-width: 1460px; margin: 0 auto;
    scrollbar-width: thin;
  }}
  .tab {{
    flex: 0 0 auto;
    background: #1a202f; color: var(--muted); border: 1px solid var(--border);
    border-radius: 999px; padding: 6px 13px; font-size: 12.5px; cursor: pointer;
    white-space: nowrap;
  }}
  .tab.active {{ background: #2c3752; color: #fff; border-color: var(--gold); font-weight: 700; }}
  .tab .picked-badge {{
    display: inline-block; margin-left: 5px; padding: 1px 6px; border-radius: 999px;
    background: var(--gold); color: #17151f; font-size: 10.5px; font-weight: 800;
  }}
  main {{ max-width: 1460px; margin: 0 auto; padding: 16px; }}
  .boss-section {{
    background: var(--panel); border: 1px solid var(--border); border-radius: 14px;
    padding: 16px; margin-bottom: 20px;
  }}
  .boss-hdr {{
    display: flex; flex-wrap: wrap; align-items: baseline; justify-content: space-between; gap: 8px;
    margin-bottom: 14px; padding-bottom: 10px; border-bottom: 1px solid #283146;
  }}
  .boss-title {{ font-size: 18px; font-weight: 800; }}
  .boss-meta {{ font-size: 12px; color: var(--muted); }}
  .grid {{
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(220px, 1fr));
    gap: 12px;
  }}
  @media (min-width: 1280px) {{
    .grid {{ grid-template-columns: repeat(6, 1fr); }}
  }}
  .card {{
    background: var(--card); border: 1px solid var(--border); border-radius: 12px;
    padding: 10px; display: flex; flex-direction: column; gap: 8px;
    transition: transform 0.12s, border-color 0.12s, box-shadow 0.12s;
  }}
  .card.is-base {{ border-color: rgba(242, 202, 112, 0.55); }}
  .card.selected {{
    border-color: #6df2a4; box-shadow: 0 0 0 2px rgba(109, 242, 164, 0.35);
    background: #1f2b2e;
  }}
  .card-top {{ display: flex; align-items: center; justify-content: space-between; gap: 6px; }}
  .code-pill {{
    font-size: 11px; font-weight: 800; padding: 2px 8px; border-radius: 6px;
    background: #2d3c59; color: var(--cyan);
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
  .bg-stone {{ background: radial-gradient(circle at 50% 78%, #3c3a39 0%, #585450 45%, #65605b 100%); }}
  .bg-dark  {{ background: #1d1f29; }}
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
    position: relative; display: flex; align-items: flex-end; justify-content: center;
  }}
  .sprite-img {{
    image-rendering: pixelated; image-rendering: crisp-edges;
    display: block;
  }}
  .hero-img {{
    image-rendering: pixelated; image-rendering: crisp-edges;
    position: absolute; right: -10px; bottom: 8%;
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
    background: rgba(18, 23, 34, 0.96); backdrop-filter: blur(8px);
    border-top: 1px solid var(--border); padding: 10px 16px;
  }}
  .summary-inner {{
    max-width: 1460px; margin: 0 auto;
    display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 10px;
  }}
  .summary-text {{ font-size: 12.5px; color: #dce7f7; }}
  .copy-btn {{
    background: var(--gold); color: #18141e; border: none; border-radius: 8px;
    padding: 8px 14px; font-size: 12.5px; font-weight: 800; cursor: pointer;
  }}
  .modal {{
    position: fixed; inset: 0; z-index: 100; display: none;
    background: rgba(8, 10, 16, 0.88); align-items: center; justify-content: center; padding: 16px;
  }}
  .modal.open {{ display: flex; }}
  .modal-box {{
    background: var(--panel); border: 1px solid var(--gold); border-radius: 14px;
    max-width: 520px; width: 100%; padding: 16px; text-align: center;
  }}
  .modal-stage {{
    width: 320px; height: 320px; max-width: 82vw; max-height: 82vw;
    margin: 10px auto; border-radius: 10px;
    display: flex; align-items: center; justify-content: center; position: relative;
  }}
</style>
</head>
<body>
<header>
  <div class="hdr-top">
    <div>
      <h1>ASTELLA · Part 1 보스 7종 노멀 5시안 비교 갤러리 (총 35종)</h1>
      <div class="sub">Stage 1 4-C 로열 아스트랄(96×96) 톤 통일 · 기존 제작본 100% 보존 · 카드를 클릭하면 확대, [이 시안 선택]으로 보스별 확정안 조합 가능</div>
    </div>
    <div class="controls">
      <span style="font-size:11.5px;color:var(--muted);">배경:</span>
      <button class="btn active" data-bg="bg-stone">석재</button>
      <button class="btn" data-bg="bg-dark">어둠</button>
      <button class="btn" data-bg="bg-light">밝음</button>
      <button class="btn" data-bg="bg-check">투명격자</button>
      <span style="font-size:11.5px;color:var(--muted);margin-left:6px;">크기:</span>
      <button class="btn" data-scale="1">1×</button>
      <button class="btn active" data-scale="2">2×</button>
      <button class="btn" data-scale="3">3×</button>
      <button class="btn active" id="toggleHero">플레이어 1:1</button>
    </div>
  </div>
  <div class="tabs" id="bossTabs"></div>
</header>

<main id="content"></main>

<div class="summary-bar">
  <div class="summary-inner">
    <div class="summary-text" id="summaryText">각 보스에서 마음에 드는 시안을 클릭하면 여기 선택 요약이 정리됩니다.</div>
    <button class="copy-btn" id="copyPicks">선택 결과 복사</button>
  </div>
</div>

<div class="modal" id="zoomModal">
  <div class="modal-box">
    <div style="display:flex;justify-content:space-between;align-items:center;">
      <strong id="modalTitle" style="color:var(--gold);font-size:15px;"></strong>
      <button class="btn" id="closeModal">닫기 ✕</button>
    </div>
    <div class="modal-stage bg-stone" id="modalStage">
      <img id="modalImg" class="sprite-img" style="width:288px;height:288px;" />
      <img id="modalHero" class="hero-img" style="width:72px;height:72px;right:18px;bottom:28px;" />
    </div>
    <div id="modalDesc" style="font-size:12.5px;color:#d6e1f2;"></div>
  </div>
</div>

<script>
const DATA = {payload_json};
let activeTab = "all";
let currentBg = "bg-stone";
let currentScale = 2;
let showHero = true;
const picks = JSON.parse(localStorage.getItem("astella_normal_5picks_v1") || "{{}}");

function savePicks() {{
  localStorage.setItem("astella_normal_5picks_v1", JSON.stringify(picks));
}}

function renderTabs() {{
  const el = document.getElementById("bossTabs");
  let html = `<button class="tab ${{activeTab === "all" ? "active" : ""}}" data-tab="all">전체 7종 보기 (35시안)</button>`;
  for (const b of DATA.bosses) {{
    const pk = picks[b.slug];
    const badge = pk ? `<span class="picked-badge">${{pk}}</span>` : "";
    html += `<button class="tab ${{activeTab === b.slug ? "active" : ""}}" data-tab="${{b.slug}}">${{b.stage}} ${{b.ko}}${{badge}}</button>`;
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
    el.textContent = "각 보스에서 마음에 드는 시안을 클릭하면 여기 선택 요약이 정리됩니다.";
  }} else {{
    el.textContent = `선택 완료 (${{lines.length}}/7): ` + lines.join(" | ");
  }}
}}

function makeCard(boss, item, isBase) {{
  const key = isBase ? "기존" : `시안 ${{item.code}}`;
  const selected = picks[boss.slug] === key;
  const px = 96 * currentScale;
  const hpx = 24 * currentScale;
  const card = document.createElement("div");
  card.className = `card ${{isBase ? "is-base" : ""}} ${{selected ? "selected" : ""}}`;
  card.innerHTML = `
    <div class="card-top">
      <span class="code-pill">${{key}}</span>
      <span class="colors-pill">${{item.colors}}색 · 96px</span>
    </div>
    <div class="stage-box ${{currentBg}}" title="클릭해서 크게 보기">
      <div class="sprite-wrap">
        <img class="sprite-img" src="${{item.src}}" style="width:${{px}}px;height:${{px}}px;max-width:100%;max-height:100%;object-fit:contain;" />
        ${{showHero ? `<img class="hero-img" src="${{DATA.hero}}" style="width:${{hpx}}px;height:${{hpx}}px;" />` : ""}}
      </div>
    </div>
    <div class="card-name">${{item.ko}}</div>
    <div class="card-en">${{item.en}}</div>
    <div class="card-desc">${{item.desc}}</div>
    <button class="pick-btn">${{selected ? "✓ 선택됨 (" + key + ")" : "이 시안 선택"}}</button>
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
  document.getElementById("modalTitle").textContent = `${{boss.stage}} ${{boss.ko}} · ${{key}} — ${{item.ko}}`;
  document.getElementById("modalImg").src = item.src;
  const mh = document.getElementById("modalHero");
  mh.src = DATA.hero;
  mh.style.display = showHero ? "block" : "none";
  document.getElementById("modalStage").className = `modal-stage ${{currentBg}}`;
  document.getElementById("modalDesc").textContent = `${{item.en}} · ${{item.desc}} (${{item.colors}}색, 96×96 네이티브 → 3× 확대)`;
  document.getElementById("zoomModal").classList.add("open");
}}

function renderContent() {{
  const root = document.getElementById("content");
  root.innerHTML = "";
  const list = activeTab === "all" ? DATA.bosses : DATA.bosses.filter(b => b.slug === activeTab);
  for (const boss of list) {{
    const sec = document.createElement("section");
    sec.className = "boss-section";
    sec.innerHTML = `
      <div class="boss-hdr">
        <div class="boss-title" style="color:${{boss.accent}}">${{boss.stage}} · ${{boss.ko}} <span style="color:var(--muted);font-weight:500;font-size:14px;">(${{boss.en}})</span></div>
        <div class="boss-meta">아레나: ${{boss.arena}} · 기존본 1종 + 신규 노멀 시안 5종 (A~E)</div>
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
  alert("선택 결과가 복사되었습니다:\\n\\n" + txt);
}};

renderAll();
</script>
</body>
</html>
"""


def main():
    for d in (RAW_ROOT, NAT_ROOT, SC3_ROOT, SHEET_ROOT):
        d.mkdir(parents=True, exist_ok=True)

    hero_im = load_hero_ref()
    boss_records = []
    manifest = {"totalBosses": len(BOSS_SPECS), "proposalsPerBoss": 5, "totalProposals": 0, "bosses": []}

    for spec in BOSS_SPECS:
        slug = spec["slug"]
        raw_dir = RAW_ROOT / slug
        nat_dir = NAT_ROOT / slug
        sc3_dir = SC3_ROOT / slug
        for d in (raw_dir, nat_dir, sc3_dir):
            d.mkdir(parents=True, exist_ok=True)

        base_im = Image.open(spec["baseline"]).convert("RGBA")
        base_colors = p5.count_colors(base_im)

        props_out = []
        props_man = []
        for code, ko, en, desc, src_path in spec["proposals"]:
            dst_raw = raw_dir / f"{slug}_prop_{code}.jpg"
            if src_path.exists():
                shutil.copy2(src_path, dst_raw)
            elif not dst_raw.exists():
                raise FileNotFoundError(f"Missing raw image for {slug} {code}: {src_path}")

            sp_im = p4c.extract_clean_sprite_any(
                dst_raw, CANVAS, FOOT_X, FOOT_Y,
                target_h=spec["target_h"], max_w=spec["max_w"], max_colors=30,
            )
            nat_path = nat_dir / f"{slug}_prop_{code}.png"
            sc3_path = sc3_dir / f"{slug}_prop_{code}_3x.png"
            sp_im.save(nat_path)
            sp_im.resize((CANVAS * 3, CANVAS * 3), Image.Resampling.NEAREST).save(sc3_path)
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
                "scaled3x": str(sc3_path.relative_to(REPO_ROOT)).replace("\\", "/"),
            })
            manifest["totalProposals"] += 1

        rec = {
            **spec,
            "baseline_im": base_im,
            "baseline_colors": base_colors,
            "proposals": props_out,
        }
        boss_records.append(rec)

        sheet_path = SHEET_ROOT / f"Compare_{slug}_5Proposals.png"
        build_boss_sheet(rec, hero_im, sheet_path)
        print(f"Built {spec['stage']} {spec['ko']} (5 proposals) -> {sheet_path.name}")

        manifest["bosses"].append({
            "stage": spec["stage"], "slug": slug, "ko": spec["ko"], "en": spec["en"],
            "arena": spec["arena"],
            "sheet": str(sheet_path.relative_to(REPO_ROOT)).replace("\\", "/"),
            "proposals": props_man,
        })

    grand_path = OUT_ROOT / "Preview-All7Bosses-35NormalProposals.png"
    build_grand_overview(boss_records, grand_path)
    print(f"Saved Grand 35-Proposal Master Sheet: {grand_path}")

    html = build_html_gallery(boss_records, hero_im)
    html_targets = [
        OUT_ROOT / "index.html",
        REPO_ROOT / "보스_노멀_5시안_비교갤러리.html",
    ]
    for hp in html_targets:
        hp.write_text(html, encoding="utf-8")
        print(f"Saved Mobile+PC 35-Proposal HTML Gallery: {hp} ({len(html.encode('utf-8')) / 1024:.1f} KB)")

    man_path = OUT_ROOT / "proposals_manifest.json"
    man_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"DONE! Exported {manifest['totalProposals']} Normal proposals across {manifest['totalBosses']} bosses!")


if __name__ == "__main__":
    main()
