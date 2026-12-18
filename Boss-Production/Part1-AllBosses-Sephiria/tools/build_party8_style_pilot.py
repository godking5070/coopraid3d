"""
Astella Part 1 — Party8-Matched "Clean 2-Step Stained-Glass" Pilot (5 Representative Bosses) Builder
Adapts 5 representative confirmed bosses (S1 Normal E, S1 Hard E, S2 Flora Normal C,
S5 Justitia Normal C, S5 Justitia Hard D) to harmonize with the new 37px Party8 playable characters
(BossMatched-37px-Party8: #211b2b 1px outlines, clean 2-step stained-glass cel-shading,
luminous pearl-white / royal violet-indigo / celestial gold palette) while keeping boss-scale proportions!

Preserves ALL existing boss production assets 100% untouched!

Outputs exclusively to:
  Boss-Production/Part1-AllBosses-Sephiria/Party8-Style-Pilot/
    - Raw/<id>.jpg
    - Native/<id>.png (96x96 for Normal, 128x128 for Hard)
    - Scaled-2x/<id>_2x.png
    - Preview-Party8Style-5Pilots-Compare.png
    - index.html
  Plus convenience root copy:
    - <repo_root>/보스_신캐화풍_파일럿_비교갤러리.html
"""
from __future__ import annotations

import base64
import io
import json
import shutil
import sys
from collections import Counter
from pathlib import Path
from PIL import Image, ImageDraw, ImageOps

REPO_ROOT = Path(__file__).resolve().parents[3]
CHAR_ROOT = Path(r"C:\Users\godki\orca\workspaces\Astella\Character-resource\Character-Production\Playable12-Sephiria-Tiny")
S1_TOOLS = REPO_ROOT / "Boss-Production" / "Stage1-Guardian-Sephiria" / "tools"
PART1_TOOLS = REPO_ROOT / "Boss-Production" / "Part1-AllBosses-Sephiria" / "tools"
sys.path.insert(0, str(S1_TOOLS))
sys.path.insert(0, str(PART1_TOOLS))

import build_stage1_5proposals as p5
import build_stage1_official_4c as p4c
import build_all7_hard_5proposals as mh

BRAIN = Path(r"C:\Users\godki\.gemini\antigravity-cli\brain\0c8a3478-426a-4c3e-8d70-fe7b7a8ba5f8")
OUT_ROOT = REPO_ROOT / "Boss-Production" / "Part1-AllBosses-Sephiria" / "Party8-Style-Pilot"
RAW_DIR = OUT_ROOT / "Raw"
NAT_DIR = OUT_ROOT / "Native"
SC2_DIR = OUT_ROOT / "Scaled-2x"
SHEET_PATH = OUT_ROOT / "Preview-Party8Style-5Pilots-Compare.png"
HTML_PATHS = [
    OUT_ROOT / "index.html",
    REPO_ROOT / "보스_신캐화풍_파일럿_비교갤러리.html",
]

PARTY8_OUTLINE = (33, 27, 43)  # #211b2b exact Party8 1px outline!

PARTY8_HEROES = [
    ("guardian",   "수호기사",   CHAR_ROOT / "BossMatched-5Concepts/03_compact_chunky_34px/Animations/Idle/front_right/guardian_c_idle_front_right_f00.png"),
    ("lance",      "랜스 창기사", CHAR_ROOT / "BossMatched-37px-Party8/02_lance_knight/Animations/Idle/02_lance_knight_idle_front_right_8f.png"),
    ("chrono",     "시간술사",   CHAR_ROOT / "BossMatched-37px-Party8/04_chronomancer/Animations/Idle/04_chronomancer_idle_front_right_8f.png"),
    ("bard",       "음유시인",   CHAR_ROOT / "BossMatched-37px-Party8/05_bard/Animations/Idle/05_bard_idle_front_right_8f.png"),
    ("nebula",     "성운술사",   CHAR_ROOT / "BossMatched-37px-Party8/11_nebula_mage/Animations/Idle/11_nebula_mage_idle_front_right_8f.png"),
    ("causality",  "인과술사",   CHAR_ROOT / "BossMatched-37px-Party8/12_causality_mage/Animations/Idle/12_causality_mage_idle_front_right_8f.png"),
    ("dualblade",  "쌍검 암살자", CHAR_ROOT / "BossMatched-37px-Party8/07_dual_blade/Animations/Idle/07_dual_blade_idle_front_right_8f.png"),
    ("dragon",     "용창사",     CHAR_ROOT / "BossMatched-37px-Party8/08_dragon_lancer/Animations/Idle/08_dragon_lancer_idle_front_right_8f.png"),
]

PILOT_SPECS = [
    {
        "id": "s1_normal", "stage": "Stage 1 · 노멀", "ko": "마을의 수호자 (시안 E)",
        "en": "Village Guardian Normal", "role": "중장 기갑 노멀 대표",
        "canvas": 96, "foot_x": 48, "foot_y": 86, "target_h": 62, "max_w": 88, "max_colors": 26,
        "accent": "#f4ca60", "pair_hero": "dualblade",
        "before": REPO_ROOT / "Boss-Production/Stage1-Guardian-Sephiria/01_normal/Native-96px/01_normal_front_right.png",
        "raw": BRAIN / "pilot_p8_s1_normal_1797570666538.jpg",
        "note": "석재 노이즈 제거 · 밝은 진주화이트 갑주 + 라벤더-실버 1단 그림자 + 선명한 보라남청 방패 & 맑은 황금 테두리",
    },
    {
        "id": "s1_hard", "stage": "Stage 1 · 하드", "ko": "고대 봉쇄 거신 (시안 E)",
        "en": "Monolithic Lockdown Behemoth", "role": "중장 기갑 대형 하드 대표",
        "canvas": 128, "foot_x": 64, "foot_y": 118, "target_h": 89, "max_w": 116, "max_colors": 28,
        "accent": "#c89bff", "pair_hero": "lance",
        "before": REPO_ROOT / "Boss-Production/Part1-AllBosses-Sephiria/Proposals-Hard-5Designs/Native-128px/s1_guardian/s1_guardian_hard_prop_E.png",
        "raw": BRAIN / "pilot_p8_s1_hard_1797570713344.jpg",
        "note": "회갈색 거친 질감 제거 · 깨끗한 대리석 백자 쌍성탑 + 밝은 황금 봉인 사슬 + 선명한 성광 보라 코어",
    },
    {
        "id": "s2_flora_normal", "stage": "Stage 2 · 노멀", "ko": "플로라 기어 (시안 C)",
        "en": "Flora Gear Normal", "role": "인간형 수정·파스텔 노멀 대표",
        "canvas": 96, "foot_x": 48, "foot_y": 86, "target_h": 62, "max_w": 90, "max_colors": 26,
        "accent": "#6ce8e0", "pair_hero": "chrono",
        "before": REPO_ROOT / "Boss-Production/Stage2-FloraGear-Sephiria/01_normal/Native-96px/s2_flora_normal_front_right.png",
        "raw": BRAIN / "pilot_p8_s2_flora_normal_1797570752190.jpg",
        "note": "인형 얼굴·티아라를 신캐 애니메 판타지 감성으로 정돈 · 맑은 파스텔 수정 스테인드글라스 치마 & 밝은 황금 세공",
    },
    {
        "id": "s5_justitia_normal", "stage": "Stage 5 · 노멀", "ko": "유스티티아 (시안 C)",
        "en": "Justitia Normal", "role": "인간형 성광·남청·진홍 노멀 대표",
        "canvas": 96, "foot_x": 48, "foot_y": 86, "target_h": 64, "max_w": 90, "max_colors": 26,
        "accent": "#ff9e8a", "pair_hero": "nebula",
        "before": REPO_ROOT / "Boss-Production/Stage5-Justitia-Sephiria/01_normal/Native-96px/s5_justitia_normal_front_right.png",
        "raw": BRAIN / "pilot_p8_s5_justitia_normal_1797570773366.jpg",
        "note": "신캐 톤의 선명한 로열 보라남청 후드·배틀스커트 + 맑은 진홍 안감 + 밝은 성광 황금 광배·천칭",
    },
    {
        "id": "s5_justitia_hard", "stage": "Stage 5 · 하드", "ko": "대성당 아치날개 군주 (시안 D)",
        "en": "Justitia Hard (Prop D)", "role": "인간형 날개 대형 하드 대표",
        "canvas": 128, "foot_x": 64, "foot_y": 118, "target_h": 90, "max_w": 118, "max_colors": 28,
        "accent": "#ff88a8", "pair_hero": "causality",
        "before": REPO_ROOT / "Boss-Production/Part1-AllBosses-Sephiria/Proposals-Hard-5Designs/Native-128px/s5_justitia/s5_justitia_hard_prop_D.png",
        "raw": BRAIN / "pilot_p8_s5_justitia_hard_1797570820777.jpg",
        "note": "유스티티아 노멀과 100% 통일된 라벤더 음영 백자 날개 + 보라남청 아치 패널 + 선명한 황금 천칭·진홍 안대",
    },
]


def img_to_b64(im: Image.Image) -> str:
    buf = io.BytesIO()
    im.save(buf, format="PNG")
    return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode("ascii")


def load_party8_hero(path: Path) -> Image.Image:
    """Load first frame of a 37px Party8 hero sprite and crop/normalize to a crisp 64x64 foot-aligned canvas (foot at y=58)."""
    im = Image.open(path).convert("RGBA")
    # If horizontal strip (e.g., 768x64 or 512x64 for 8 frames), take frame 0!
    if im.width >= im.height * 4:
        fw = im.width // 8
        im = im.crop((0, 0, fw, im.height))
    bb = im.getbbox()
    if not bb:
        return Image.new("RGBA", (64, 64), (0, 0, 0, 0))
    crop = im.crop(bb)
    out = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
    # Center horizontally, place bottom foot at y=58
    ox = (64 - crop.width) // 2
    oy = 58 - crop.height
    out.alpha_composite(crop, (max(0, ox), max(0, oy)))
    return out


def polish_party8_stained_glass(im: Image.Image) -> Image.Image:
    """Enforce Party8's exact #211b2b outline & remove stray 1px interior dither speckles for crisp cel blocks."""
    out = mh.clean_green_fringe(im)
    px = out.load()
    w, h = out.size

    # 1. Snap near-black/outline border pixels to exact Party8 #211b2b
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a == 0:
                continue
            lum = 0.299 * r + 0.587 * g + 0.114 * b
            if lum < 52:
                # Check if touching transparency (outer outline)
                touches_bg = False
                for dy, dx in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                    nx, ny = x + dx, y + dy
                    if nx < 0 or ny < 0 or nx >= w or ny >= h or px[nx, ny][3] == 0:
                        touches_bg = True
                        break
                if touches_bg or (r < 45 and g < 38 and b < 56):
                    px[x, y] = (*PARTY8_OUTLINE, 255)

    # 2. Gentle 1px isolated interior speckle cleanup (preserves outlines & thin details!)
    snap = out.copy()
    spx = snap.load()
    for y in range(1, h - 1):
        for x in range(1, w - 1):
            c = spx[x, y]
            if c[3] == 0 or c[:3] == PARTY8_OUTLINE:
                continue
            n4 = [spx[x - 1, y], spx[x + 1, y], spx[x, y - 1], spx[x, y + 1]]
            if any(nb[3] == 0 for nb in n4):
                continue
            if c in n4:
                continue
            # Also check 8-neighbors so thin diagonals aren't broken
            n8 = n4 + [spx[x - 1, y - 1], spx[x + 1, y - 1], spx[x - 1, y + 1], spx[x + 1, y + 1]]
            if c in n8:
                continue
            cnt = Counter(nb for nb in n4 if nb[:3] != PARTY8_OUTLINE)
            if cnt:
                top_col, top_n = cnt.most_common(1)[0]
                if top_n >= 3:
                    # Only merge if color isn't a bright contrasting highlight jewel/eye
                    dr = abs(c[0] - top_col[0]) + abs(c[1] - top_col[1]) + abs(c[2] - top_col[2])
                    if dr < 130:
                        px[x, y] = top_col
    return out


def build_pilot_sheet(pilots: list[dict], heroes: dict[str, tuple[str, Image.Image]]):
    f_title = p5.load_font(23, bold=True)
    f_sub   = p5.load_font(13, bold=False)
    f_card  = p5.load_font(16, bold=True)
    f_tag   = p5.load_font(12, bold=True)
    f_sm    = p5.load_font(11.5, bold=False)

    # 5 pilot comparison rows + 1 bottom Party8 Squad vs Bosses arena strip!
    pad = 18
    top_h = 84
    W = 1360
    row_h = 286
    arena_h = 280
    H = top_h + len(pilots) * (row_h + 12) + arena_h + 24

    sheet = Image.new("RGBA", (W, H), (16, 15, 25, 255))
    d = ImageDraw.Draw(sheet)

    d.text((22, 14), "ASTELLA · 새 37px 파티 8인 화풍(2단계 클린 스테인드글라스) 보스 리파인 파일럿 5종 비교", fill=(246, 214, 124, 255), font=f_title)
    d.text((22, 48), "기존 보스 크기(노멀 96px · 하드 128px) 유지 + Party8 화풍(#211b2b 1px 외곽선 · 클린 2단 셀 셰이딩 · 밝은 진주/보라남청/황금 톤) · 37px 신캐와 1:1 비율 (2× 확대)", fill=(182, 198, 232, 255), font=f_sub)

    for idx, rec in enumerate(pilots):
        x0 = pad
        y0 = top_h + idx * (row_h + 12)
        rw = W - pad * 2
        is_hard = rec["canvas"] == 128
        outl = (188, 152, 255, 255) if is_hard else (112, 212, 240, 255)
        d.rounded_rectangle([x0, y0, x0 + rw, y0 + row_h], radius=14, fill=(24, 23, 36, 255), outline=outl, width=2)

        bcol = (202, 160, 255, 255) if is_hard else (118, 224, 242, 255)
        d.rounded_rectangle([x0 + 14, y0 + 12, x0 + 132, y0 + 36], radius=6, fill=bcol)
        d.text((x0 + 22, y0 + 15), rec["stage"], fill=(20, 16, 30, 255), font=f_tag)
        d.text((x0 + 144, y0 + 12), f"{rec['ko']} ({rec['en']}) — {rec['role']}", fill=(248, 246, 254, 255), font=f_card)
        d.text((x0 + 16, y0 + 42), f"변경 포인트: {rec['note']}  |  색상 수: 기존 {rec['before_colors']}색 ▶ 리파인 {rec['after_colors']}색", fill=(182, 198, 228, 255), font=f_sm)

        # Comparison stage (2x exact scale for BOTH boss & 37px heroes! Dark slate-violet arena matching Party8 hub!)
        sx0, sy0, sw, sh = x0 + 16, y0 + 64, rw - 32, 208
        # Match Party8 index.html dark violet-stone arena floor look!
        d.rounded_rectangle([sx0, sy0, sx0 + sw, sy0 + sh], radius=10, fill=(38, 36, 52, 255), outline=(88, 84, 114, 255))
        gy = sy0 + 186
        d.rectangle([sx0 + 2, gy - 20, sx0 + sw - 2, sy0 + sh - 2], fill=(48, 45, 64, 255))
        d.line([(sx0 + 2, gy - 20), (sx0 + sw - 2, gy - 20)], fill=(74, 68, 98, 255), width=1)

        # Divider
        div_x = sx0 + sw // 2 - 40
        d.line([(div_x, sy0 + 10), (div_x, sy0 + sh - 10)], fill=(96, 90, 126, 255), width=2)
        d.text((div_x - 10, sy0 + 88), "▶", fill=(246, 214, 124, 255), font=f_title)

        # Scale: Normal(96) at 2x=192 (foot=172), Hard(128) at 1.5x=192 (foot=177) so BOTH fit cleanly inside 208px height with exact 1:1 matching hero scale!
        sc = 1.5 if is_hard else 2.0
        bsz = int(rec["canvas"] * sc)
        bfy = int(rec["foot_y"] * sc)
        hsz = int(64 * sc)
        hfy = int(58 * sc)

        b_bef = rec["before_im"].resize((bsz, bsz), Image.Resampling.NEAREST)
        b_aft = rec["after_im"].resize((bsz, bsz), Image.Resampling.NEAREST)

        h_name, h_im = heroes[rec["pair_hero"]]
        h_s = h_im.resize((hsz, hsz), Image.Resampling.NEAREST)
        # Also put Guardian Knight (facing right) + pair hero (facing right) next to the After boss!
        g_name, g_im = heroes["guardian"]
        g_s = g_im.resize((hsz, hsz), Image.Resampling.NEAREST)
        # Mirror boss to face left toward heroes OR keep both facing right? Keep boss facing front-right (standard showcase!) and heroes facing left toward boss!
        h_s_left = ImageOps.mirror(h_s)
        g_s_left = ImageOps.mirror(g_s)

        # LEFT HALF: Before + Guardian Knight 1:1
        d.text((sx0 + 14, sy0 + 8), f"기존 보스 ({rec['canvas']}px · {sc:g}× 확대)", fill=(196, 200, 218, 255), font=f_tag)
        d.ellipse([sx0 + 132, gy - 9, sx0 + 276, gy + 9], fill=(28, 26, 38, 255))
        d.ellipse([sx0 + 368, gy - 6, sx0 + 436, gy + 6], fill=(28, 26, 38, 255))
        sheet.alpha_composite(b_bef, (sx0 + 110, gy - bfy))
        sheet.alpha_composite(g_s_left, (sx0 + 354, gy - hfy))
        d.text((sx0 + 170, sy0 + 188), "기존 보스", fill=(196, 202, 220, 255), font=f_sm)
        d.text((sx0 + 370, sy0 + 188), "수호기사 37px", fill=(186, 220, 242, 255), font=f_sm)

        # RIGHT HALF: After (Party8 Stained-Glass) + 2 Party8 37px heroes 1:1!
        rx = div_x + 26
        d.text((rx + 8, sy0 + 8), f"★ 신캐 화풍 리파인 (2단계 클린 스테인드글라스 · #211b2b · {sc:g}×)", fill=(124, 244, 198, 255), font=f_tag)
        d.ellipse([rx + 96, gy - 9, rx + 244, gy + 9], fill=(28, 26, 38, 255))
        d.ellipse([rx + 332, gy - 6, rx + 402, gy + 6], fill=(28, 26, 38, 255))
        d.ellipse([rx + 438, gy - 6, rx + 508, gy + 6], fill=(28, 26, 38, 255))
        sheet.alpha_composite(b_aft, (rx + 74, gy - bfy))
        sheet.alpha_composite(g_s_left, (rx + 318, gy - hfy))
        sheet.alpha_composite(h_s_left, (rx + 424, gy - hfy))
        d.text((rx + 124, sy0 + 188), "신캐톤 보스", fill=(250, 224, 146, 255), font=f_sm)
        d.text((rx + 336, sy0 + 188), "수호기사", fill=(186, 220, 242, 255), font=f_sm)
        d.text((rx + 444, sy0 + 188), f"{h_name}", fill=(224, 206, 252, 255), font=f_sm)

    # Bottom Arena Mockup: Full Party 4 heroes (37px) vs Refined S1 Hard (128px) & Refined S5 Hard (128px) at exact 1.5x 1:1!
    ay0 = top_h + len(pilots) * (row_h + 12) + 4
    aw = W - pad * 2
    d.rounded_rectangle([pad, ay0, pad + aw, ay0 + arena_h], radius=14, fill=(24, 22, 38, 255), outline=(246, 214, 124, 255), width=2)
    d.text((pad + 16, ay0 + 12), "★ 인게임 전투 화면 비율 시뮬레이션 (37px 새 파티 4인 vs 리파인 보스 4종 · 동일 1.5× 1:1 비율)", fill=(246, 214, 124, 255), font=f_card)

    ax0, asy0, asw, ash = pad + 16, ay0 + 44, aw - 32, arena_h - 58
    d.rounded_rectangle([ax0, asy0, ax0 + asw, asy0 + ash], radius=10, fill=(32, 30, 48, 255), outline=(92, 86, 122, 255))
    agy = asy0 + 194
    d.rectangle([ax0 + 2, agy - 26, ax0 + asw - 2, asy0 + ash - 2], fill=(44, 41, 62, 255))
    d.line([(ax0 + 2, agy - 26), (ax0 + asw - 2, agy - 26)], fill=(78, 72, 108, 255), width=1)

    sc = 1.5
    hsz, hfy = int(64 * sc), int(58 * sc)
    # 4 Party heroes on left facing RIGHT
    for i, hk in enumerate(["guardian", "lance", "chrono", "nebula"]):
        hn, him = heroes[hk]
        hx = ax0 + 36 + i * 96
        d.ellipse([hx + 16, agy - 5, hx + 80, agy + 5], fill=(24, 22, 34, 255))
        sheet.alpha_composite(him.resize((hsz, hsz), Image.Resampling.NEAREST), (hx, agy - hfy))
        d.text((hx + 22, asy0 + 200), hn, fill=(198, 224, 248, 255), font=f_sm)

    # 3 Refined Bosses on right facing LEFT toward the party! (S2 Flora Normal 96px, S1 Normal 96px, S5 Justitia Hard 128px, S1 Hard 128px)
    boss_lineup = [
        (pilots[2], ax0 + 490),  # S2 Flora Normal
        (pilots[0], ax0 + 650),  # S1 Normal
        (pilots[4], ax0 + 830),  # S5 Hard
        (pilots[1], ax0 + 1055), # S1 Hard
    ]
    for prec, bx in boss_lineup:
        bsz = int(prec["canvas"] * sc)
        bfy = int(prec["foot_y"] * sc)
        d.ellipse([bx + bsz // 6, agy - 9, bx + bsz * 5 // 6, agy + 9], fill=(24, 22, 34, 255))
        bm = ImageOps.mirror(prec["after_im"]).resize((bsz, bsz), Image.Resampling.NEAREST)
        sheet.alpha_composite(bm, (bx, agy - bfy))
        d.text((bx + bsz // 2 - 44, asy0 + 200), prec["stage"], fill=(250, 224, 146, 255), font=f_sm)

    SHEET_PATH.parent.mkdir(parents=True, exist_ok=True)
    sheet.convert("RGB").save(SHEET_PATH)
    print(f"Saved Party8-Style Pilot Sheet: {SHEET_PATH} ({W}x{H})")


def build_html(pilots: list[dict], heroes: dict[str, tuple[str, Image.Image]]) -> str:
    payload = {
        "heroes": [
            {"id": k, "name": v[0], "src": img_to_b64(v[1])}
            for k, v in heroes.items()
        ],
        "pilots": [
            {
                "id": p["id"], "stage": p["stage"], "ko": p["ko"], "en": p["en"],
                "role": p["role"], "canvas": p["canvas"], "footY": p["foot_y"],
                "accent": p["accent"], "note": p["note"], "pairHero": p["pair_hero"],
                "beforeSrc": img_to_b64(p["before_im"]),
                "afterSrc": img_to_b64(p["after_im"]),
                "beforeColors": p["before_colors"],
                "afterColors": p["after_colors"],
            }
            for p in pilots
        ],
    }
    pjson = json.dumps(payload, ensure_ascii=False)

    return f"""<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=2.0" />
<title>ASTELLA · 새 37px 파티 화풍 보스 파일럿 비교 (5종)</title>
<style>
  :root {{
    --bg: #100f19; --panel: #181726; --card: #1f1e31; --border: #363354;
    --gold: #f4ca60; --mint: #6df2b4; --text: #f2f1fa; --muted: #a4a2c4;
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
    background: rgba(16, 15, 25, 0.96); backdrop-filter: blur(8px);
    border-bottom: 1px solid var(--border); padding: 12px 16px;
  }}
  .wrap {{ max-width: 1420px; margin: 0 auto; }}
  .hdr-top {{ display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 10px; }}
  h1 {{ margin: 0; font-size: clamp(16px, 2.2vw, 22px); color: var(--gold); }}
  .sub {{ font-size: 12px; color: var(--muted); margin-top: 2px; }}
  .controls {{ display: flex; flex-wrap: wrap; gap: 6px; align-items: center; }}
  .btn {{
    background: #25233b; color: var(--text); border: 1px solid #423e66;
    border-radius: 8px; padding: 6px 10px; font-size: 12px; cursor: pointer;
  }}
  .btn.active {{ background: var(--gold); color: #181422; border-color: var(--gold); font-weight: 700; }}
  .btn.active-mint {{ background: var(--mint); color: #0e231a; border-color: var(--mint); font-weight: 700; }}
  main {{ max-width: 1420px; margin: 0 auto; padding: 16px; }}
  .hero-bar {{
    background: var(--panel); border: 1px solid var(--border); border-radius: 12px;
    padding: 10px 12px; margin-bottom: 16px;
    display: flex; flex-wrap: wrap; align-items: center; gap: 8px;
  }}
  .hchip {{
    display: flex; align-items: center; gap: 6px; padding: 4px 9px 4px 5px;
    background: #232138; border: 1px solid #3c385e; border-radius: 999px;
    cursor: pointer; font-size: 11.5px; color: #d8d6f0;
  }}
  .hchip.active {{ border-color: var(--mint); background: #1e3136; color: #fff; font-weight: 700; }}
  .hchip img {{ width: 32px; height: 32px; image-rendering: pixelated; }}

  .pilot-card {{
    background: var(--panel); border: 1px solid var(--border); border-radius: 14px;
    padding: 14px; margin-bottom: 16px;
  }}
  .p-hdr {{ display: flex; flex-wrap: wrap; justify-content: space-between; align-items: baseline; gap: 8px; margin-bottom: 10px; }}
  .p-title {{ font-size: 17px; font-weight: 800; }}
  .p-note {{ font-size: 12px; color: var(--muted); }}
  .compare-grid {{ display: grid; grid-template-columns: 1fr; gap: 12px; }}
  @media (min-width: 820px) {{ .compare-grid {{ grid-template-columns: 1fr 1fr; }} }}
  .stage-box {{
    border-radius: 10px; border: 1px solid rgba(255,255,255,0.1);
    padding: 14px 10px 16px; display: flex; flex-direction: column; align-items: center; gap: 8px;
    overflow: hidden;
  }}
  .stage-box.after-box {{ border-color: rgba(109, 242, 180, 0.55); }}
  .bg-arena {{ background: linear-gradient(180deg, #252336 0%, #252336 74%, #312e45 74%, #2c293e 100%); }}
  .bg-stone {{ background: radial-gradient(circle at 50% 80%, #3b3837 0%, #57534f 48%, #645f5a 100%); }}
  .bg-dark  {{ background: #171622; }}
  .bg-light {{ background: #dcd9d2; }}
  .row {{ display: flex; align-items: flex-end; justify-content: center; gap: 10px; }}
  .pix {{ image-rendering: pixelated; image-rendering: crisp-edges; display: block; }}
  .flip {{ transform: scaleX(-1); }}
  .badge {{ font-size: 11px; font-weight: 800; padding: 2px 9px; border-radius: 999px; background: #2c2a44; color: #c8c6e4; }}
  .after-box .badge {{ background: var(--mint); color: #0e241b; }}
  @media (max-width: 640px) {{
    header {{ padding: 8px 10px; }}
    main {{ padding: 10px; }}
    .btn {{ padding: 4px 7px; font-size: 11px; }}
  }}
</style>
</head>
<body>
<header>
  <div class="wrap hdr-top">
    <div>
      <h1>ASTELLA · 새 37px 파티 화풍 보스 리파인 파일럿 (5종 Before / After)</h1>
      <div class="sub">2단계 클린 스테인드글라스 셀 셰이딩 · #211b2b 1px 외곽선 · 현재 보스 크기 유지 · 파티 8인 37px 캐릭터 1:1 실시간 비교</div>
    </div>
    <div class="controls">
      <button class="btn active" data-bg="bg-arena">아레나</button>
      <button class="btn" data-bg="bg-stone">석재</button>
      <button class="btn" data-bg="bg-dark">어둠</button>
      <button class="btn" data-bg="bg-light">밝음</button>
      <button class="btn" data-scale="1">1×</button>
      <button class="btn active" data-scale="2">2×</button>
      <button class="btn" data-scale="3">3×</button>
      <button class="btn active-mint" id="toggleFace">대치 구도</button>
    </div>
  </div>
</header>

<main>
  <div class="hero-bar" id="heroBar"></div>
  <div id="content"></div>
</main>

<script>
const DATA = {pjson};
let bg = "bg-arena";
let sc = 2;
let faceHero = true;
let activeHero = "guardian";

function renderHeroBar() {{
  const bar = document.getElementById("heroBar");
  bar.innerHTML = `<span style="font-size:12px;color:var(--gold);font-weight:700;">1:1 비교할 37px 파티 캐릭터:</span>` +
    DATA.heroes.map(h => `
      <div class="hchip ${{activeHero === h.id ? "active" : ""}}" data-h="${{h.id}}">
        <img src="${{h.src}}" /><span>${{h.name}}</span>
      </div>
    `).join("");
  bar.querySelectorAll(".hchip").forEach(el => el.onclick = () => {{ activeHero = el.dataset.h; renderAll(); }});
}}

function renderPilots() {{
  const root = document.getElementById("content");
  const hero = DATA.heroes.find(h => h.id === activeHero) || DATA.heroes[0];
  const narrow = window.innerWidth < 640;
  const eff = narrow ? Math.min(sc, 1.5) : sc;

  root.innerHTML = "";
  for (const p of DATA.pilots) {{
    const bsz = Math.round(p.canvas * eff);
    const hsz = Math.round(64 * eff);
    // Align ground foot_y cleanly: Boss bottom margin = (canvas - footY)*eff, Hero bottom margin = (64 - 58)*eff = 6*eff
    const bPad = Math.round((p.canvas - p.footY) * eff);
    const hPad = Math.round(6 * eff);
    const diff = bPad - hPad; // lift hero by diff if boss has larger bottom padding!

    const card = document.createElement("section");
    card.className = "pilot-card";
    card.innerHTML = `
      <div class="p-hdr">
        <div class="p-title" style="color:${{p.accent}}">${{p.stage}} · ${{p.ko}} <span style="color:var(--muted);font-size:13px;font-weight:500;">(${{p.role}} · ${{p.canvas}}×${{p.canvas}})</span></div>
        <div class="p-note">색상: 기존 ${{p.beforeColors}}색 ▶ 신캐톤 ${{p.afterColors}}색</div>
      </div>
      <div class="p-note" style="margin-bottom:10px;">${{p.note}}</div>
      <div class="compare-grid">
        <div class="stage-box ${{bg}}">
          <span class="badge">기존 보스 (Before)</span>
          <div class="row">
            <img class="pix" src="${{p.beforeSrc}}" style="width:${{bsz}}px;height:${{bsz}}px;" />
            <img class="pix ${{faceHero ? "flip" : ""}}" src="${{hero.src}}" style="width:${{hsz}}px;height:${{hsz}}px;margin-bottom:${{Math.max(0, diff)}}px;" />
          </div>
        </div>
        <div class="stage-box after-box ${{bg}}">
          <span class="badge">★ 신캐 화풍 리파인 (After · Party8 톤)</span>
          <div class="row">
            <img class="pix" src="${{p.afterSrc}}" style="width:${{bsz}}px;height:${{bsz}}px;" />
            <img class="pix ${{faceHero ? "flip" : ""}}" src="${{hero.src}}" style="width:${{hsz}}px;height:${{hsz}}px;margin-bottom:${{Math.max(0, diff)}}px;" />
          </div>
        </div>
      </div>
    `;
    root.appendChild(card);
  }}
}}

function renderAll() {{ renderHeroBar(); renderPilots(); }}

document.querySelectorAll("[data-bg]").forEach(btn => {{
  btn.onclick = () => {{
    document.querySelectorAll("[data-bg]").forEach(b => b.classList.remove("active"));
    btn.classList.add("active"); bg = btn.dataset.bg; renderPilots();
  }};
}});
document.querySelectorAll("[data-scale]").forEach(btn => {{
  btn.onclick = () => {{
    document.querySelectorAll("[data-scale]").forEach(b => b.classList.remove("active"));
    btn.classList.add("active"); sc = Number(btn.dataset.scale); renderPilots();
  }};
}});
document.getElementById("toggleFace").onclick = (e) => {{
  faceHero = !faceHero;
  e.target.classList.toggle("active-mint", faceHero);
  e.target.textContent = faceHero ? "대치 구도" : "같은 방향";
  renderPilots();
}};
renderAll();
</script>
</body>
</html>
"""


def main():
    for d in (RAW_DIR, NAT_DIR, SC2_DIR):
        d.mkdir(parents=True, exist_ok=True)

    heroes = {}
    for hid, hname, hpath in PARTY8_HEROES:
        heroes[hid] = (hname, load_party8_hero(hpath))

    pilots_out = []
    for sp in PILOT_SPECS:
        dst_raw = RAW_DIR / f"{sp['id']}.jpg"
        if sp["raw"].exists():
            shutil.copy2(sp["raw"], dst_raw)
        elif not dst_raw.exists():
            raise FileNotFoundError(sp["raw"])

        before_im = Image.open(sp["before"]).convert("RGBA")
        after_im = p4c.extract_clean_sprite_any(
            dst_raw, sp["canvas"], sp["foot_x"], sp["foot_y"],
            target_h=sp["target_h"], max_w=sp["max_w"], max_colors=sp["max_colors"],
        )
        after_im = polish_party8_stained_glass(after_im)

        nat_p = NAT_DIR / f"{sp['id']}.png"
        sc2_p = SC2_DIR / f"{sp['id']}_2x.png"
        after_im.save(nat_p)
        after_im.resize((sp["canvas"] * 2, sp["canvas"] * 2), Image.Resampling.NEAREST).save(sc2_p)

        pilots_out.append({
            **sp,
            "before_im": before_im,
            "after_im": after_im,
            "before_colors": p5.count_colors(before_im),
            "after_colors": p5.count_colors(after_im),
        })
        print(f"Extracted pilot {sp['id']} ({sp['canvas']}px): {p5.count_colors(before_im)} -> {p5.count_colors(after_im)} colors")

    build_pilot_sheet(pilots_out, heroes)
    html = build_html(pilots_out, heroes)
    for hp in HTML_PATHS:
        hp.write_text(html, encoding="utf-8")
        print(f"Saved Party8-Style Pilot HTML: {hp} ({len(html.encode('utf-8')) / 1024:.1f} KB)")


if __name__ == "__main__":
    main()
