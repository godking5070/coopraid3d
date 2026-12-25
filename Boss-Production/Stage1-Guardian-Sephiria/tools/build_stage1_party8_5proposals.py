"""
Astella Stage 1 — Village Guardian (마을의 수호자) Party8-Matched 5 Redesign Proposals (A..E) Builder
Built directly to harmonize with:
  - BossMatched-37px-Party8 (37px playable party 8: #211b2b 1px outlines, 2-step clean stained-glass cel shading)
  - sq75_stage1_village_square.png (Stage 1 Village Square map: twin white gatehouse towers, golden 8-pointed compass star, warm street lanterns)

Preserves ALL existing Stage 1 boss assets 100% untouched!

Outputs exclusively to:
  Boss-Production/Stage1-Guardian-Sephiria/Proposals-Party8-5Designs/
    - Raw/s1_p8_prop_<A..E>.jpg
    - Native-96px/s1_p8_prop_<A..E>.png
    - Scaled-3x/s1_p8_prop_<A..E>_3x.png
    - Preview-Stage1-Party8-5Proposals.png
    - index.html
    - proposals_manifest.json
  Plus convenience root copy:
    - <repo_root>/보스_1맵_신캐기준_5시안_비교갤러리.html
"""
from __future__ import annotations

import base64
import io
import json
import shutil
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageOps

REPO_ROOT = Path(__file__).resolve().parents[3]
S1_TOOLS = REPO_ROOT / "Boss-Production" / "Stage1-Guardian-Sephiria" / "tools"
PART1_TOOLS = REPO_ROOT / "Boss-Production" / "Part1-AllBosses-Sephiria" / "tools"
sys.path.insert(0, str(S1_TOOLS))
sys.path.insert(0, str(PART1_TOOLS))

import build_stage1_5proposals as p5
import build_stage1_official_4c as p4c
import build_party8_style_pilot as p8

BRAIN_NEW = Path(r"C:\Users\godki\AppData\Roaming\orca\agy-sessions\895e435ec17b01778f47e9bce0096e4d\brain\0c8a3478-426a-4c3e-8d70-fe7b7a8ba5f8")
STAGE1_MAP = Path(r"C:\Users\godki\orca\workspaces\Astella\map-reasource\Map-Production\Part1-Square75-LargeTile-StyleA\Native-960x600\sq75_stage1_village_square.png")

OUT_ROOT = REPO_ROOT / "Boss-Production" / "Stage1-Guardian-Sephiria" / "Proposals-Party8-5Designs"
RAW_DIR = OUT_ROOT / "Raw"
NAT_DIR = OUT_ROOT / "Native-96px"
SC3_DIR = OUT_ROOT / "Scaled-3x"
SHEET_PATH = OUT_ROOT / "Preview-Stage1-Party8-5Proposals.png"
HTML_PATHS = [
    OUT_ROOT / "index.html",
    REPO_ROOT / "보스_1맵_신캐기준_5시안_비교갤러리.html",
]

BASELINE_PATH = REPO_ROOT / "Boss-Production/Stage1-Guardian-Sephiria/01_normal/Native-96px/01_normal_front_right.png"
CANVAS = 96
FOOT_X, FOOT_Y = 48, 86

PROPOSALS = [
    {
        "code": "A", "ko": "성문 나침반 수호기사", "en": "Compass-Star Gatekeeper Paladin",
        "desc": "1맵 광장 바닥의 황금 8각 나침반 별 대방패 · 백자 성채 견갑 · 황금 성등 철퇴 · 왕관 청광 바이저",
        "raw": BRAIN_NEW / "s1_p8_prop_a_normal_1798201192524.jpg",
        "target_h": 64, "max_w": 88, "max_colors": 26,
    },
    {
        "code": "B", "ko": "백자 사자성채 수호거신", "en": "Porcelain Lion-Citadel Colossus",
        "desc": "파티 8인 수호기사·랜스 창기사와 톤 통일 · 백금 갈기 & 사자 문장 흉갑 · 스테인드글라스 사자 대방패 · 황금 워해머",
        "raw": BRAIN_NEW / "s1_p8_prop_b_normal_1798201302556.jpg",
        "target_h": 65, "max_w": 90, "max_colors": 26,
    },
    {
        "code": "C", "ko": "성등(聖燈) 시계탑 골렘", "en": "Sanctuary Lantern-Clockwork Golem",
        "desc": "1맵 가로등 모티프 · 가슴 속 따스한 황금 스테인드글라스 성등 코어 · 아치형 황금 성등 대방패 · 발광 성등 철퇴",
        "raw": BRAIN_NEW / "s1_p8_prop_c_normal_1798201367172.jpg",
        "target_h": 65, "max_w": 88, "max_colors": 26,
    },
    {
        "code": "D", "ko": "별빛 성당 기사단장", "en": "Astral Cathedral Grand-Sentinel",
        "desc": "세련된 장신 성당 기사 실루엣 · 백자 깃털 날개 투구 & 남보라 망토 · 하늘빛 고딕 스테인드글라스 대방패 · 별 모닝스타",
        "raw": BRAIN_NEW / "s1_p8_prop_d_normal_1798201190723.jpg",
        "target_h": 66, "max_w": 90, "max_colors": 26,
    },
    {
        "code": "E", "ko": "쌍성탑 봉쇄 요새거신", "en": "Twin-Bastion Fortress Colossus",
        "desc": "1맵 성문 쌍탑 직계 진화 · 낮고 육중한 백자 성채 견갑 & 이중 성문 철갑 방패 · 묵직한 철밴드 석주 철퇴",
        "raw": REPO_ROOT / "Boss-Production/Part1-AllBosses-Sephiria/Party8-Style-Pilot/Raw/s1_normal.jpg",
        "target_h": 62, "max_w": 88, "max_colors": 25,
    },
]


def img_to_b64(im: Image.Image) -> str:
    buf = io.BytesIO()
    im.save(buf, format="PNG")
    return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode("ascii")


def load_stage1_map_crops():
    """Load real Stage 1 Village Square map crops (center compass arena + full top gatehouse strip)."""
    if not STAGE1_MAP.exists():
        fb = Image.new("RGBA", (420, 240), (74, 78, 102, 255))
        return fb, fb
    mp = Image.open(STAGE1_MAP).convert("RGBA")
    # Center square arena crop (showing cool slate tiles + golden 8-pointed compass star!)
    # Native map is 960x600; center plaza is roughly x=270..690, y=130..530
    card_bg = mp.crop((276, 148, 684, 480)).resize((410, 212), Image.Resampling.NEAREST)
    # Wide arena strip including the white twin-tower gatehouse at top + compass plaza!
    wide_bg = mp.crop((140, 32, 820, 480)).resize((1324, 300), Image.Resampling.NEAREST)
    # Darken slightly for crisp sprite readability
    ov1 = Image.new("RGBA", card_bg.size, (16, 16, 28, 36))
    ov2 = Image.new("RGBA", wide_bg.size, (14, 14, 24, 28))
    return Image.alpha_composite(card_bg, ov1), Image.alpha_composite(wide_bg, ov2)


def build_sheet(base_rec: dict, props: list[dict], heroes: dict[str, tuple[str, Image.Image]], card_bg: Image.Image, wide_bg: Image.Image):
    f_title = p5.load_font(23, bold=True)
    f_sub   = p5.load_font(13, bold=False)
    f_card  = p5.load_font(15, bold=True)
    f_tag   = p5.load_font(12, bold=True)
    f_sm    = p5.load_font(11.5, bold=False)

    cards = [base_rec] + props
    cols, rows = 3, 2
    cw, ch = 434, 330
    pad = 16
    top_h = 84
    arena_h = 344
    W = pad + cols * (cw + pad)
    H = top_h + rows * (ch + pad) + arena_h + 18

    sheet = Image.new("RGBA", (W, H), (16, 15, 25, 255))
    d = ImageDraw.Draw(sheet)

    d.text((20, 14), "ASTELLA · Stage 1 「마을의 수호자」 신캐(37px 파티 8인) + 1맵 기준 리디자인 5시안 비교", fill=(246, 214, 124, 255), font=f_title)
    d.text((20, 48), "2단계 클린 스테인드글라스 셀 셰이딩 · #211b2b 1px 외곽선 · 실제 1맵(마을 광장) 바닥 위 37px 파티 캐릭터와 1:1 비율 (2× 확대)", fill=(180, 198, 232, 255), font=f_sub)

    g_2x = ImageOps.mirror(heroes["guardian"][1]).resize((128, 128), Image.Resampling.NEAREST)
    l_2x = ImageOps.mirror(heroes["lance"][1]).resize((128, 128), Image.Resampling.NEAREST)

    for idx, card in enumerate(cards):
        r, c = divmod(idx, cols)
        x0 = pad + c * (cw + pad)
        y0 = top_h + r * (ch + pad)
        is_base = card.get("is_base", False)
        fill = (30, 28, 44, 255) if is_base else (24, 23, 36, 255)
        outl = (232, 192, 92, 255) if is_base else (104, 224, 194, 255)
        d.rounded_rectangle([x0, y0, x0 + cw, y0 + ch], radius=12, fill=fill, outline=outl, width=2 if is_base else 1)

        bcol = (238, 198, 96, 255) if is_base else (112, 236, 196, 255)
        tag = "기존 1맵" if is_base else f"시안 {card['code']}"
        d.rounded_rectangle([x0 + 12, y0 + 10, x0 + 82, y0 + 34], radius=6, fill=bcol)
        d.text((x0 + 18, y0 + 13), tag, fill=(18, 15, 28, 255), font=f_tag)
        d.text((x0 + 92, y0 + 11), card["ko"], fill=(250, 246, 254, 255), font=f_card)
        d.text((x0 + 14, y0 + 40), f"{card['en']} · {card['colors']}색 · 96×96 (#211b2b)", fill=(166, 184, 218, 255), font=f_sm)

        # Stage box using ACTUAL Stage 1 Village Square floor crop!
        bx0, by0, bw, bh = x0 + 12, y0 + 60, cw - 24, 212
        sheet.alpha_composite(card_bg.resize((bw, bh), Image.Resampling.NEAREST), (bx0, by0))
        d.rectangle([bx0, by0, bx0 + bw, by0 + bh], outline=(112, 114, 146, 255), width=1)

        gy = by0 + 186
        d.ellipse([bx0 + 68, gy - 9, bx0 + 196, gy + 9], fill=(24, 22, 36, 185))
        d.ellipse([bx0 + 258, gy - 6, bx0 + 320, gy + 6], fill=(24, 22, 36, 185))
        d.ellipse([bx0 + 332, gy - 6, bx0 + 394, gy + 6], fill=(24, 22, 36, 185))

        sp_2x = card["im"].resize((192, 192), Image.Resampling.NEAREST)
        sheet.alpha_composite(sp_2x, (bx0 + 36, gy - 172))
        sheet.alpha_composite(g_2x, (bx0 + 226, gy - 116))
        sheet.alpha_composite(l_2x, (bx0 + 300, gy - 116))

        # Native 1x preview badge in top-left
        d.rounded_rectangle([bx0 + 6, by0 + 6, bx0 + 64, by0 + 76], radius=5, fill=(24, 23, 36, 215), outline=(106, 108, 142, 255))
        d.text((bx0 + 12, by0 + 8), "1× 원본", fill=(208, 216, 236, 255), font=f_sm)
        sheet.alpha_composite(card["im"].resize((50, 50), Image.Resampling.NEAREST), (bx0 + 10, by0 + 23))

        # Labels with readable dark pill
        d.rounded_rectangle([bx0 + 242, by0 + 190, bx0 + 402, by0 + 208], radius=4, fill=(18, 17, 28, 200))
        d.text((bx0 + 250, by0 + 192), "수호기사 · 랜스 37px (1:1)", fill=(214, 236, 248, 255), font=f_sm)

        # Description wrapped cleanly into 2 balanced lines (fits strictly inside card width!)
        desc = card["desc"]
        if len(desc) > 34:
            # Find '·' closest to midpoint
            target = len(desc) // 2
            dots = [i for i, ch in enumerate(desc) if ch == "·"]
            if dots:
                mid = min(dots, key=lambda i: abs(i - target))
                l1, l2 = desc[:mid + 1].strip(), desc[mid + 1:].strip()
            else:
                l1, l2 = desc[:34].strip(), desc[34:].strip()
            d.text((x0 + 14, y0 + 282), l1, fill=(224, 230, 244, 255), font=f_sm)
            d.text((x0 + 14, y0 + 301), l2, fill=(186, 200, 224, 255), font=f_sm)
        else:
            d.text((x0 + 14, y0 + 290), desc, fill=(224, 230, 244, 255), font=f_sm)

    # Bottom Wide Arena Strip: Real Stage 1 Village Square with all 5 proposals A..E lined up + 4 Party8 37px heroes!
    ay0 = top_h + rows * (ch + pad) + 2
    aw = W - pad * 2
    d.rounded_rectangle([pad, ay0, pad + aw, ay0 + arena_h], radius=14, fill=(24, 22, 38, 255), outline=(246, 214, 124, 255), width=2)
    d.text((pad + 16, ay0 + 10), "★ 실제 1맵 「마을 광장」 인게임 배치 시뮬레이션 (좌: 37px 파티 4인  vs  우: 신규 1맵 보스 5시안 A~E · 1.5× 1:1 비율)", fill=(246, 214, 124, 255), font=f_card)

    ax0, asy0, asw, ash = pad + 14, ay0 + 38, aw - 28, 292
    sheet.alpha_composite(wide_bg.resize((asw, ash), Image.Resampling.NEAREST), (ax0, asy0))
    d.rectangle([ax0, asy0, ax0 + asw, asy0 + ash], outline=(116, 118, 152, 255), width=1)

    agy = asy0 + 252
    sc = 1.5
    hsz, hfy = int(64 * sc), int(58 * sc)
    bsz, bfy = int(96 * sc), int(86 * sc)

    for i, hk in enumerate(["guardian", "lance", "chrono", "nebula"]):
        hn, him = heroes[hk]
        hx = ax0 + 26 + i * 86
        d.ellipse([hx + 16, agy - 6, hx + 80, agy + 6], fill=(20, 18, 32, 195))
        sheet.alpha_composite(him.resize((hsz, hsz), Image.Resampling.NEAREST), (hx, agy - hfy))
        d.rounded_rectangle([hx + 16, agy + 8, hx + 82, agy + 26], radius=4, fill=(18, 17, 28, 210))
        d.text((hx + 22, agy + 10), hn, fill=(208, 232, 252, 255), font=f_sm)

    for i, pr in enumerate(props):
        bx = ax0 + 444 + i * 168
        d.ellipse([bx + 26, agy - 8, bx + 118, agy + 8], fill=(20, 18, 32, 200))
        bm = ImageOps.mirror(pr["im"]).resize((bsz, bsz), Image.Resampling.NEAREST)
        sheet.alpha_composite(bm, (bx, agy - bfy))
        d.rounded_rectangle([bx + 20, agy + 8, bx + 124, agy + 26], radius=4, fill=(18, 17, 28, 215))
        d.text((bx + 28, agy + 10), f"시안 {pr['code']} · {pr['ko'][:6]}", fill=(250, 224, 146, 255), font=f_sm)

    SHEET_PATH.parent.mkdir(parents=True, exist_ok=True)
    sheet.convert("RGB").save(SHEET_PATH)
    print(f"Saved Stage 1 Party8 5-Proposals Sheet: {SHEET_PATH} ({W}x{H})")


def build_html(base_rec: dict, props: list[dict], heroes: dict[str, tuple[str, Image.Image]], card_bg: Image.Image) -> str:
    payload = {
        "mapBg": img_to_b64(card_bg),
        "heroes": [{"id": k, "name": v[0], "src": img_to_b64(v[1])} for k, v in heroes.items()],
        "cards": [
            {
                "code": "기존", "isBase": True, "ko": base_rec["ko"], "en": base_rec["en"],
                "desc": base_rec["desc"], "colors": base_rec["colors"], "src": img_to_b64(base_rec["im"]),
            }
        ] + [
            {
                "code": pr["code"], "isBase": False, "ko": pr["ko"], "en": pr["en"],
                "desc": pr["desc"], "colors": pr["colors"], "src": img_to_b64(pr["im"]),
            }
            for pr in props
        ],
    }
    pjson = json.dumps(payload, ensure_ascii=False)

    return f"""<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=2.0" />
<title>ASTELLA · Stage 1 마을의 수호자 신캐(37px 파티 8인) 기준 리디자인 5시안</title>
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
  .wrap {{ max-width: 1460px; margin: 0 auto; }}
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
  main {{ max-width: 1460px; margin: 0 auto; padding: 16px; }}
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
  .hchip img {{ width: 30px; height: 30px; image-rendering: pixelated; }}

  .grid {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(360px, 1fr)); gap: 14px; }}
  @media (min-width: 1280px) {{ .grid {{ grid-template-columns: repeat(3, minmax(0, 1fr)); }} }}
  .card {{
    background: var(--card); border: 1px solid var(--border); border-radius: 14px;
    padding: 12px; display: flex; flex-direction: column; gap: 8px; min-width: 0;
  }}
  .card.is-base {{ border-color: rgba(244, 202, 96, 0.55); }}
  .card.selected {{ border-color: var(--mint); box-shadow: 0 0 0 2px rgba(109, 242, 180, 0.4); background: #1c282d; }}
  .card-top {{ display: flex; align-items: center; justify-content: space-between; gap: 8px; }}
  .pill {{ font-size: 11.5px; font-weight: 800; padding: 2px 9px; border-radius: 6px; background: var(--mint); color: #0e241b; }}
  .card.is-base .pill {{ background: var(--gold); color: #191522; }}
  .stage-box {{
    position: relative; width: 100%; height: 224px; border-radius: 10px; overflow: hidden;
    display: flex; align-items: flex-end; justify-content: center; gap: 2px; padding-bottom: 14px;
    border: 1px solid rgba(255,255,255,0.12); cursor: zoom-in;
    background-size: cover; background-position: center; image-rendering: pixelated;
  }}
  .bg-arena {{ background: linear-gradient(180deg, #252336 0%, #252336 74%, #312e45 74%, #2c293e 100%); }}
  .bg-stone {{ background: radial-gradient(circle at 50% 80%, #3b3837 0%, #57534f 48%, #645f5a 100%); }}
  .bg-dark  {{ background: #161522; }}
  .bg-light {{ background: #dcd9d2; }}
  .pix {{ image-rendering: pixelated; image-rendering: crisp-edges; display: block; }}
  .flip {{ transform: scaleX(-1); }}
  .card-name {{ font-size: 15px; font-weight: 800; }}
  .card-en {{ font-size: 11px; color: var(--muted); margin-top: -4px; }}
  .card-desc {{ font-size: 12px; color: #cfd6eb; flex: 1; }}
  .pick-btn {{
    width: 100%; padding: 8px; border-radius: 8px; border: 1px solid #42486e;
    background: #272b47; color: #eef2ff; font-size: 12.5px; font-weight: 700; cursor: pointer;
  }}
  .card.selected .pick-btn {{ background: var(--mint); color: #0d2419; border-color: var(--mint); }}

  .modal {{
    position: fixed; inset: 0; z-index: 100; display: none;
    background: rgba(8, 8, 16, 0.9); align-items: center; justify-content: center; padding: 14px;
  }}
  .modal.open {{ display: flex; }}
  .modal-box {{
    background: var(--panel); border: 1px solid var(--gold); border-radius: 14px;
    max-width: 660px; width: 100%; padding: 16px; text-align: center;
  }}
  .modal-stage {{
    width: 100%; height: 340px; border-radius: 10px; margin: 10px auto;
    display: flex; align-items: flex-end; justify-content: center; gap: 6px; padding-bottom: 24px;
    background-size: cover; background-position: center; image-rendering: pixelated; overflow: hidden;
  }}
  .summary-bar {{
    position: sticky; bottom: 0; z-index: 45;
    background: rgba(16, 15, 25, 0.97); backdrop-filter: blur(8px);
    border-top: 1px solid var(--border); padding: 10px 16px;
  }}
  .summary-inner {{
    max-width: 1460px; margin: 0 auto;
    display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 10px;
  }}
  .copy-btn {{
    background: var(--gold); color: #18141e; border: none; border-radius: 8px;
    padding: 8px 14px; font-size: 12.5px; font-weight: 800; cursor: pointer;
  }}
  @media (max-width: 640px) {{
    header {{ padding: 8px 10px; }}
    main {{ padding: 10px; }}
    .grid {{ grid-template-columns: 1fr; }}
    .btn {{ padding: 4px 7px; font-size: 11px; }}
  }}
</style>
</head>
<body>
<header>
  <div class="wrap hdr-top">
    <div>
      <h1>ASTELLA · Stage 1 「마을의 수호자」 신캐(37px 파티 8인) + 1맵 기준 5시안 비교</h1>
      <div class="sub">2단계 클린 스테인드글라스 · #211b2b 1px 외곽선 · 실제 1맵 마을 광장 바닥 + 37px 파티 8인 1:1 실시간 비교</div>
    </div>
    <div class="controls">
      <button class="btn active" data-bg="bg-map">★ 실제 1맵</button>
      <button class="btn" data-bg="bg-arena">아레나</button>
      <button class="btn" data-bg="bg-stone">석재</button>
      <button class="btn" data-bg="bg-dark">어둠</button>
      <button class="btn" data-bg="bg-light">밝음</button>
      <button class="btn" data-scale="1">1×</button>
      <button class="btn active" data-scale="2">2×</button>
      <button class="btn" data-scale="2.5">2.5×</button>
      <button class="btn active-mint" id="toggleDuo">파티 2인 비교</button>
    </div>
  </div>
</header>

<main>
  <div class="hero-bar" id="heroBar"></div>
  <div class="grid" id="grid"></div>
</main>

<div class="summary-bar">
  <div class="summary-inner">
    <div id="summaryText" style="font-size:12.5px;color:#dce7f7;">마음에 드는 1맵 보스 리디자인 시안을 선택하면 바로 짝꿍 하드 및 4방향 제작으로 이어집니다.</div>
    <button class="copy-btn" id="copyPick">선택 결과 복사</button>
  </div>
</div>

<div class="modal" id="zoomModal">
  <div class="modal-box">
    <div style="display:flex;justify-content:space-between;align-items:center;gap:8px;">
      <strong id="modalTitle" style="color:var(--gold);font-size:15px;"></strong>
      <button class="btn" id="closeModal">닫기 ✕</button>
    </div>
    <div class="modal-stage" id="modalStage"></div>
    <div id="modalDesc" style="font-size:12.5px;color:#d6e1f2;"></div>
  </div>
</div>

<script>
const DATA = {pjson};
let bg = "bg-map";
let sc = 2;
let duoMode = true;
let activeHero = "guardian";
let picked = localStorage.getItem("astella_s1_party8_pick_v1") || "";

function applyBg(el) {{
  el.classList.remove("bg-arena", "bg-stone", "bg-dark", "bg-light");
  if (bg === "bg-map") {{
    el.style.backgroundImage = `url(${{DATA.mapBg}})`;
  }} else {{
    el.style.backgroundImage = "";
    el.classList.add(bg);
  }}
}}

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

function renderGrid() {{
  const root = document.getElementById("grid");
  const h1 = DATA.heroes.find(h => h.id === activeHero) || DATA.heroes[0];
  const h2 = DATA.heroes.find(h => h.id !== h1.id && (h.id === "lance" || h.id === "chrono")) || DATA.heroes[1];
  const narrow = window.innerWidth < 640;
  const eff = narrow ? Math.min(sc, 1.5) : sc;
  const bsz = Math.round(96 * eff);
  const hsz = Math.round(64 * eff);
  // Exact foot alignment: boss bottom pad = (96-86)*eff = 10*eff; hero bottom pad = (64-58)*eff = 6*eff -> lift hero by 4*eff!
  const lift = Math.round(4 * eff);

  root.innerHTML = "";
  for (const c of DATA.cards) {{
    const key = c.isBase ? "기존 1맵 유지" : `시안 ${{c.code}} (${{c.ko}})`;
    const isSel = picked === key;
    const card = document.createElement("div");
    card.className = `card ${{c.isBase ? "is-base" : ""}} ${{isSel ? "selected" : ""}}`;
    card.innerHTML = `
      <div class="card-top">
        <span class="pill">${{c.isBase ? "기존 1맵 (보존)" : "신규 시안 " + c.code}}</span>
        <span style="font-size:11px;color:var(--muted);">${{c.colors}}색 · 96×96</span>
      </div>
      <div class="stage-box" title="클릭해서 3× 크게 보기">
        <img class="pix" src="${{c.src}}" style="width:${{bsz}}px;height:${{bsz}}px;" />
        <img class="pix flip" src="${{h1.src}}" style="width:${{hsz}}px;height:${{hsz}}px;margin-bottom:${{lift}}px;margin-left:-10px;" />
        ${{duoMode ? `<img class="pix flip" src="${{h2.src}}" style="width:${{hsz}}px;height:${{hsz}}px;margin-bottom:${{lift}}px;margin-left:-24px;" />` : ""}}
      </div>
      <div class="card-name">${{c.ko}}</div>
      <div class="card-en">${{c.en}}</div>
      <div class="card-desc">${{c.desc}}</div>
      <button class="pick-btn">${{isSel ? "✓ 선택됨: " + key : "이 시안으로 선택"}}</button>
    `;
    const sb = card.querySelector(".stage-box");
    applyBg(sb);
    sb.onclick = () => openZoom(c, h1, h2);
    card.querySelector(".pick-btn").onclick = () => {{
      picked = isSel ? "" : key;
      localStorage.setItem("astella_s1_party8_pick_v1", picked);
      renderAll();
    }};
    root.appendChild(card);
  }}
}}

function openZoom(c, h1, h2) {{
  document.getElementById("modalTitle").textContent = `${{c.isBase ? "기존 1맵" : "신규 시안 " + c.code}} — ${{c.ko}} (3× 1:1 확대)`;
  const ms = document.getElementById("modalStage");
  applyBg(ms);
  const narrow = window.innerWidth < 560;
  const z = narrow ? 2.0 : 3.0;
  const bsz = Math.round(96 * z), hsz = Math.round(64 * z), lift = Math.round(4 * z);
  ms.innerHTML = `
    <img class="pix" src="${{c.src}}" style="width:${{bsz}}px;height:${{bsz}}px;" />
    <img class="pix flip" src="${{h1.src}}" style="width:${{hsz}}px;height:${{hsz}}px;margin-bottom:${{lift}}px;margin-left:-12px;" />
    ${{duoMode ? `<img class="pix flip" src="${{h2.src}}" style="width:${{hsz}}px;height:${{hsz}}px;margin-bottom:${{lift}}px;margin-left:-28px;" />` : ""}}
  `;
  document.getElementById("modalDesc").textContent = `${{c.en}} · ${{c.desc}} (${{c.colors}}색 · 96×96 네이티브)`;
  document.getElementById("zoomModal").classList.add("open");
}}

function renderAll() {{
  renderHeroBar();
  renderGrid();
  document.getElementById("summaryText").innerHTML = picked
    ? `선택된 1맵 보스 디자인: <strong style="color:var(--mint);">${{picked}}</strong>`
    : "마음에 드는 1맵 보스 리디자인 시안을 선택하면 바로 짝꿍 하드 및 4방향 제작으로 이어집니다.";
}}

document.querySelectorAll("[data-bg]").forEach(btn => {{
  btn.onclick = () => {{
    document.querySelectorAll("[data-bg]").forEach(b => b.classList.remove("active"));
    btn.classList.add("active"); bg = btn.dataset.bg; renderGrid();
  }};
}});
document.querySelectorAll("[data-scale]").forEach(btn => {{
  btn.onclick = () => {{
    document.querySelectorAll("[data-scale]").forEach(b => b.classList.remove("active"));
    btn.classList.add("active"); sc = Number(btn.dataset.scale); renderGrid();
  }};
}});
document.getElementById("toggleDuo").onclick = (e) => {{
  duoMode = !duoMode;
  e.target.classList.toggle("active-mint", duoMode);
  e.target.textContent = duoMode ? "파티 2인 비교" : "파티 1인 비교";
  renderGrid();
}};
document.getElementById("closeModal").onclick = () => document.getElementById("zoomModal").classList.remove("open");
document.getElementById("zoomModal").onclick = (e) => {{ if (e.target.id === "zoomModal") e.target.classList.remove("open"); }};
document.getElementById("copyPick").onclick = () => {{
  const txt = `Stage 1 마을의 수호자 (신캐 기준 리디자인): ${{picked || "미선택"}}`;
  if (navigator.clipboard) navigator.clipboard.writeText(txt).catch(() => {{}});
  alert("선택 결과가 복사되었습니다:\\n\\n" + txt);
}};
renderAll();
</script>
</body>
</html>
"""


def main():
    for d in (RAW_DIR, NAT_DIR, SC3_DIR):
        d.mkdir(parents=True, exist_ok=True)

    heroes = {hid: (hname, p8.load_party8_hero(hpath)) for hid, hname, hpath in p8.PARTY8_HEROES}
    card_bg, wide_bg = load_stage1_map_crops()

    base_im = Image.open(BASELINE_PATH).convert("RGBA")
    base_rec = {
        "code": "기존", "is_base": True, "ko": "기존 확정 1맵 보스 (보존)",
        "en": "Current Preserved Stage 1 Boss",
        "desc": "현재 저장소의 기존 1맵 노멀본 (비교 기준선 · 100% 보존)",
        "im": base_im, "colors": p5.count_colors(base_im),
    }

    props_out = []
    manifest = {"stage": "Stage 1", "style": "Party8-StainedGlass-96px", "proposals": []}
    for sp in PROPOSALS:
        dst_raw = RAW_DIR / f"s1_p8_prop_{sp['code']}.jpg"
        if sp["raw"].exists():
            shutil.copy2(sp["raw"], dst_raw)
        elif not dst_raw.exists():
            raise FileNotFoundError(sp["raw"])

        im = p4c.extract_clean_sprite_any(
            dst_raw, CANVAS, FOOT_X, FOOT_Y,
            target_h=sp["target_h"], max_w=sp["max_w"], max_colors=sp["max_colors"],
        )
        im = p8.polish_party8_stained_glass(im)

        nat_p = NAT_DIR / f"s1_p8_prop_{sp['code']}.png"
        sc3_p = SC3_DIR / f"s1_p8_prop_{sp['code']}_3x.png"
        im.save(nat_p)
        im.resize((CANVAS * 3, CANVAS * 3), Image.Resampling.NEAREST).save(sc3_p)
        cols = p5.count_colors(im)
        props_out.append({**sp, "im": im, "colors": cols})
        manifest["proposals"].append({
            "code": sp["code"], "ko": sp["ko"], "en": sp["en"], "desc": sp["desc"], "colors": cols,
            "raw": str(dst_raw.relative_to(REPO_ROOT)).replace("\\", "/"),
            "native": str(nat_p.relative_to(REPO_ROOT)).replace("\\", "/"),
            "scaled3x": str(sc3_p.relative_to(REPO_ROOT)).replace("\\", "/"),
        })
        print(f"Extracted Stage 1 Party8 Proposal {sp['code']} ({sp['ko']}): {cols} colors")

    build_sheet(base_rec, props_out, heroes, card_bg, wide_bg)
    html = build_html(base_rec, props_out, heroes, card_bg)
    for hp in HTML_PATHS:
        hp.write_text(html, encoding="utf-8")
        print(f"Saved Stage 1 Party8 HTML: {hp} ({len(html.encode('utf-8')) / 1024:.1f} KB)")

    (OUT_ROOT / "proposals_manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    print("DONE! Stage 1 Party8 5-Proposals ready!")


if __name__ == "__main__":
    main()
