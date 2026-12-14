"""
Astella Stage 6 — Janus Alpha (Shield) + Janus Omega (Spear) Hard Twin-Set Comparison Builder
Preserves ALL existing assets untouched.

Outputs:
  - Boss-Production/Part1-AllBosses-Sephiria/Proposals-Hard-5Designs/Sheets/Compare_s6_janus_Hard_TwinSets.png
  - Boss-Production/Part1-AllBosses-Sephiria/Proposals-Hard-5Designs/janus_sets.html
  - <repo_root>/야누스_하드_세트_비교갤러리.html
"""
from __future__ import annotations

import base64
import io
import json
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageOps

REPO_ROOT = Path(__file__).resolve().parents[3]
S1_TOOLS = REPO_ROOT / "Boss-Production" / "Stage1-Guardian-Sephiria" / "tools"
PART1_TOOLS = REPO_ROOT / "Boss-Production" / "Part1-AllBosses-Sephiria" / "tools"
sys.path.insert(0, str(S1_TOOLS))
sys.path.insert(0, str(PART1_TOOLS))

import build_stage1_5proposals as p5
import build_all7_hard_5proposals as mh

OUT_ROOT = REPO_ROOT / "Boss-Production" / "Part1-AllBosses-Sephiria" / "Proposals-Hard-5Designs"
SHEET_PATH = OUT_ROOT / "Sheets" / "Compare_s6_janus_Hard_TwinSets.png"
HTML_PATHS = [
    OUT_ROOT / "janus_sets.html",
    REPO_ROOT / "야누스_하드_세트_비교갤러리.html",
]

USER_CONFIRMED_S1_TO_S5 = [
    ("Stage 1 마을의 수호자 · 하드", "시안 E (고대 봉쇄 거신)"),
    ("Stage 2 플로라 기어 · 하드", "시안 C (황금 태엽 거미여왕)"),
    ("Stage 3 캄파넬라 · 하드", "시안 C (천문 대성당 오르간종)"),
    ("Stage 4 마리오네트 · 하드", "기존 하드 (보존본 유지)"),
    ("Stage 5 유스티티아 · 하드", "시안 D (대성당 아치날개 군주)"),
]

PRESET_SETS = [
    {
        "id": "base", "tag": "기존 세트", "name": "기존 하드 쌍둥이 (보존)",
        "alpha": "BASE", "omega": "BASE", "is_base": True,
        "desc": "현재 저장소의 기존 하드 알파 + 기존 하드 오메가 조합",
    },
    {
        "id": "setA", "tag": "세트 A", "name": "정통 균열 태엽 쌍둥이 (A + A)",
        "alpha": "A", "omega": "A", "is_base": False,
        "desc": "확정 노멀 A에서 가장 자연스럽게 진화 · 보라 V바이저 + 황금 나선 코일 통일",
    },
    {
        "id": "setB", "tag": "세트 B", "name": "폭주 태엽·시계광배 쌍둥이 (B + B)",
        "alpha": "B", "omega": "B", "is_base": False,
        "desc": "알파의 황금 톱니 날개 + 오메가의 황금 시계바늘 광배로 화려한 태엽 폭주 세트",
    },
    {
        "id": "setC", "tag": "세트 C", "name": "시계탑 왕실 중장 쌍둥이 (C + C)",
        "alpha": "C", "omega": "C", "is_base": False,
        "desc": "대성당 첨탑 방패 거신 + 넓은 어깨 쌍망토 창기사로 묵직한 수문장 위압감 통일",
    },
    {
        "id": "setD", "tag": "세트 D", "name": "성광 시계링·균열 황금 세트 (D + D)",
        "alpha": "D", "omega": "D", "is_base": False,
        "desc": "황금 로마숫자 시계링 광배 알파 + 보라 성광 균열 황금 창군주 오메가",
    },
    {
        "id": "setE", "tag": "세트 E", "name": "심연 공성·사신 처형 세트 (E + E)",
        "alpha": "E", "omega": "E", "is_base": False,
        "desc": "초중량 공성 요새 알파 + 하이칼라 사신 할버드 오메가의 어둡고 묵직한 최종보스 톤",
    },
    {
        "id": "bonus1", "tag": "추천 조합 1", "name": "황금 시계광배 쌍둥이 (알파 D + 오메가 B)",
        "alpha": "D", "omega": "B", "is_bonus": True,
        "desc": "★강력 추천! 둘 다 등 뒤 원형 황금 시계 광배를 지녀 진짜 쌍둥이 시계탑 보스 통일감 극대화",
    },
    {
        "id": "bonus2", "tag": "추천 조합 2", "name": "균열 성문 & 사신창 (알파 A + 오메가 E)",
        "alpha": "A", "omega": "E", "is_bonus": True,
        "desc": "단단한 정통 3단 균열 방패 거신(A) + 위압적인 왕관 사신 할버드(E)의 정석 방패·창 대비",
    },
]


def img_to_b64(im: Image.Image) -> str:
    buf = io.BytesIO()
    im.save(buf, format="PNG")
    return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode("ascii")


def load_janus_data():
    specs = {s["slug"]: s for s in mh.BOSS_SPECS}
    out = {}
    for slug in ("s6_alpha", "s6_omega"):
        sp = specs[slug]
        nat_dir = mh.NAT_ROOT / slug
        items = {}
        base_im = Image.open(sp["baseline"]).convert("RGBA")
        items["BASE"] = {
            "code": "BASE", "label": "기존 하드", "ko": sp["baseline_label"],
            "en": "Preserved Hard Baseline",
            "desc": "현재 저장소의 기존 하드본 (보존)",
            "colors": p5.count_colors(base_im),
            "im": base_im,
        }
        for code, ko, en, desc, _ in sp["proposals"]:
            im = Image.open(nat_dir / f"{slug}_hard_prop_{code}.png").convert("RGBA")
            items[code] = {
                "code": code, "label": f"시안 {code}", "ko": ko, "en": en,
                "desc": desc, "colors": p5.count_colors(im), "im": im,
            }
        norm_im = Image.open(sp["normal_ref"]).convert("RGBA")
        out[slug] = {"spec": sp, "normal_im": norm_im, "items": items}
    return out


def build_twin_sheet(jdata: dict, hero_im: Image.Image):
    f_title = p5.load_font(23, bold=True)
    f_sub   = p5.load_font(13, bold=False)
    f_card  = p5.load_font(15, bold=True)
    f_tag   = p5.load_font(12, bold=True)
    f_sm    = p5.load_font(11, bold=False)

    cols = 2
    rows = 4
    cw, ch = 640, 316
    pad = 16
    top_h = 138
    W = pad + cols * (cw + pad)
    H = top_h + rows * (ch + pad) + 16

    sheet = Image.new("RGBA", (W, H), (15, 17, 25, 255))
    d = ImageDraw.Draw(sheet)

    d.text((20, 14), "ASTELLA · Stage 6 「야누스 · 알파(방패) & 오메가(창)」 하드 쌍둥이 세트 비교 (8조합)", fill=(246, 212, 122, 255), font=f_title)
    d.text((20, 46), "시계탑 정문 쌍둥이 보스 대칭 구도(좌: 알파 방패 · 중앙: 플레이어 1:1 · 우: 오메가 창) · 기본 6세트(기존+A~E) + 시너지 추천 2조합", fill=(170, 198, 224, 255), font=f_sub)

    # Top Normal Reference Banner
    bx, by, bw, bh = 20, 74, W - 40, 54
    d.rounded_rectangle([bx, by, bx + bw, by + bh], radius=10, fill=(24, 29, 42, 255), outline=(92, 112, 148, 255))
    na_mini = jdata["s6_alpha"]["normal_im"].resize((48, 48), Image.Resampling.NEAREST)
    no_mini = ImageOps.mirror(jdata["s6_omega"]["normal_im"]).resize((48, 48), Image.Resampling.NEAREST)
    sheet.alpha_composite(na_mini, (bx + 12, by + 3))
    sheet.alpha_composite(no_mini, (bx + 62, by + 3))
    d.text((bx + 124, by + 9), "확정 노멀 야누스 세트 (96×96 기준): 알파 시안 A (시계탑 육각 수문장)  +  오메가 시안 A (열쇠창 기동 기사)", fill=(238, 244, 255, 255), font=f_tag)
    d.text((bx + 124, by + 29), "※ HTML 갤러리(야누스_하드_세트_비교갤러리.html)에서는 알파 6종 × 오메가 6종 총 36가지 자유 믹스매치 & 노멀 1:1 비교도 가능합니다.", fill=(166, 188, 214, 255), font=f_sm)

    hero_15x = hero_im.resize((36, 36), Image.Resampling.NEAREST)

    for idx, ps in enumerate(PRESET_SETS):
        r, c = divmod(idx, cols)
        x0 = pad + c * (cw + pad)
        y0 = top_h + r * (ch + pad)

        is_base = ps.get("is_base", False)
        is_bonus = ps.get("is_bonus", False)
        fill = (32, 34, 48, 255) if is_base else ((29, 26, 44, 255) if is_bonus else (23, 28, 39, 255))
        outl = (232, 192, 92, 255) if is_base else ((114, 224, 186, 255) if is_bonus else (82, 98, 130, 255))
        d.rounded_rectangle([x0, y0, x0 + cw, y0 + ch], radius=12, fill=fill, outline=outl, width=2 if (is_base or is_bonus) else 1)

        bcol = (238, 198, 96, 255) if is_base else ((104, 232, 186, 255) if is_bonus else (164, 198, 255, 255))
        tw = 82 if is_bonus else 72
        d.rounded_rectangle([x0 + 12, y0 + 10, x0 + 12 + tw, y0 + 34], radius=6, fill=bcol)
        d.text((x0 + 19, y0 + 13), ps["tag"], fill=(18, 16, 26, 255), font=f_tag)
        d.text((x0 + 20 + tw, y0 + 11), ps["name"], fill=(248, 244, 236, 255), font=f_card)

        a_item = jdata["s6_alpha"]["items"][ps["alpha"]]
        o_item = jdata["s6_omega"]["items"][ps["omega"]]
        d.text((x0 + 14, y0 + 40), f"좌(방패): {a_item['label']} {a_item['ko']}   |   우(창): {o_item['label']} {o_item['ko']}", fill=(166, 190, 220, 255), font=f_sm)

        # Stage box (612 x 214)
        sx0, sy0, sw, sh = x0 + 14, y0 + 60, cw - 28, 214
        d.rounded_rectangle([sx0, sy0, sx0 + sw, sy0 + sh], radius=9, fill=(84, 80, 76, 255), outline=(122, 116, 110, 255))

        ground_y = sy0 + 184
        d.line([(sx0 + 12, ground_y), (sx0 + sw - 12, ground_y)], fill=(68, 64, 62, 255), width=1)
        # Ground shadows
        d.ellipse([sx0 + 90, ground_y - 10, sx0 + 240, ground_y + 10], fill=(54, 50, 48, 255))
        d.ellipse([sx0 + 286, ground_y - 5, sx0 + 324, ground_y + 5], fill=(56, 52, 50, 255))
        d.ellipse([sx0 + 372, ground_y - 10, sx0 + 522, ground_y + 10], fill=(54, 50, 48, 255))

        # Alpha facing right (1.5x = 192x192, foot_y = 118*1.5 = 177)
        a_15x = a_item["im"].resize((192, 192), Image.Resampling.NEAREST)
        # Omega mirrored to face left toward center (symmetrical twin boss formation!)
        o_15x = ImageOps.mirror(o_item["im"]).resize((192, 192), Image.Resampling.NEAREST)

        sheet.alpha_composite(a_15x, (sx0 + 68, ground_y - 177))
        sheet.alpha_composite(hero_15x, (sx0 + 287, ground_y - 34))
        sheet.alpha_composite(o_15x, (sx0 + 348, ground_y - 177))

        d.text((sx0 + 122, sy0 + 194), f"알파 · {a_item['label']}", fill=(154, 216, 255, 255), font=f_sm)
        d.text((sx0 + 282, sy0 + 194), "유저 1:1", fill=(214, 236, 218, 255), font=f_sm)
        d.text((sx0 + 404, sy0 + 194), f"오메가 · {o_item['label']}", fill=(208, 186, 255, 255), font=f_sm)

        d.text((x0 + 14, y0 + 284), ps["desc"], fill=(224, 232, 244, 255), font=f_sm)

    SHEET_PATH.parent.mkdir(parents=True, exist_ok=True)
    sheet.convert("RGB").save(SHEET_PATH)
    print(f"Saved Janus Twin-Set Sheet: {SHEET_PATH} ({W}x{H})")


def build_html(jdata: dict, hero_im: Image.Image) -> str:
    payload = {
        "hero": img_to_b64(hero_im),
        "alphaNormal": img_to_b64(jdata["s6_alpha"]["normal_im"]),
        "omegaNormal": img_to_b64(jdata["s6_omega"]["normal_im"]),
        "confirmedS1toS5": USER_CONFIRMED_S1_TO_S5,
        "presets": PRESET_SETS,
        "alpha": [
            {
                "code": k, "label": v["label"], "ko": v["ko"], "en": v["en"],
                "desc": v["desc"], "colors": v["colors"], "src": img_to_b64(v["im"]),
            }
            for k, v in jdata["s6_alpha"]["items"].items()
        ],
        "omega": [
            {
                "code": k, "label": v["label"], "ko": v["ko"], "en": v["en"],
                "desc": v["desc"], "colors": v["colors"], "src": img_to_b64(v["im"]),
            }
            for k, v in jdata["s6_omega"]["items"].items()
        ],
    }
    pjson = json.dumps(payload, ensure_ascii=False)

    return f"""<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=2.0" />
<title>ASTELLA · Stage 6 야누스 알파 & 오메가 하드 쌍둥이 세트 비교</title>
<style>
  :root {{
    --bg: #0f1119; --panel: #171b27; --card: #1d2233; --border: #323c56;
    --gold: #f2ca70; --alpha: #76d0ff; --omega: #b89eff; --mint: #6df2b4;
    --text: #eef2fa; --muted: #9eb0cc;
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
    background: rgba(15, 17, 25, 0.96); backdrop-filter: blur(8px);
    border-bottom: 1px solid var(--border); padding: 12px 16px;
  }}
  .wrap {{ max-width: 1420px; margin: 0 auto; }}
  .hdr-top {{ display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 10px; }}
  h1 {{ margin: 0; font-size: clamp(16px, 2.2vw, 22px); color: var(--gold); }}
  .sub {{ font-size: 12px; color: var(--muted); margin-top: 2px; }}
  .controls {{ display: flex; flex-wrap: wrap; gap: 6px; align-items: center; }}
  .btn {{
    background: #232a3e; color: var(--text); border: 1px solid #3c4868;
    border-radius: 8px; padding: 6px 10px; font-size: 12px; cursor: pointer;
  }}
  .btn:hover {{ border-color: var(--gold); }}
  .btn.active {{ background: var(--gold); color: #16141d; border-color: var(--gold); font-weight: 700; }}
  .btn.active-mint {{ background: var(--mint); color: #0f231a; border-color: var(--mint); font-weight: 700; }}
  main {{ max-width: 1420px; margin: 0 auto; padding: 16px; }}
  .section {{
    background: var(--panel); border: 1px solid var(--border); border-radius: 14px;
    padding: 16px; margin-bottom: 18px;
  }}
  .sec-title {{ font-size: 17px; font-weight: 800; color: var(--gold); margin: 0 0 4px; }}
  .sec-sub {{ font-size: 12px; color: var(--muted); margin: 0 0 14px; }}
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
  .pix {{ image-rendering: pixelated; image-rendering: crisp-edges; display: block; }}
  .flip {{ transform: scaleX(-1); }}

  /* Mixer Stage */
  .mixer-grid {{ display: grid; grid-template-columns: 1fr; gap: 14px; }}
  @media (min-width: 980px) {{ .mixer-grid {{ grid-template-columns: 270px 1fr 270px; align-items: start; }} }}
  .picker-col {{ background: #151925; border: 1px solid #2b344d; border-radius: 12px; padding: 10px; }}
  .picker-hdr {{ font-size: 13px; font-weight: 800; margin-bottom: 8px; display: flex; justify-content: space-between; }}
  .picker-list {{ display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 6px; }}
  .pitem {{
    background: #1f2538; border: 1px solid #35415e; border-radius: 8px;
    padding: 6px; cursor: pointer; text-align: center; display: flex; flex-direction: column; align-items: center; gap: 3px;
  }}
  .pitem:hover {{ border-color: var(--gold); }}
  .pitem.sel-a {{ border-color: var(--alpha); background: #1a2d3d; box-shadow: 0 0 0 1px var(--alpha); }}
  .pitem.sel-o {{ border-color: var(--omega); background: #26203d; box-shadow: 0 0 0 1px var(--omega); }}
  .pitem img {{ width: 64px; height: 64px; }}
  .pitem-code {{ font-size: 11px; font-weight: 800; }}
  .pitem-name {{ font-size: 10.5px; color: var(--muted); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; max-width: 100%; }}

  .duo-stage {{
    border-radius: 12px; border: 1px solid rgba(255,255,255,0.12);
    min-height: 310px; padding: 16px 12px 22px;
    display: flex; flex-direction: column; align-items: center; justify-content: flex-end; gap: 10px;
    overflow: hidden;
  }}
  .duo-row {{
    display: flex; align-items: flex-end; justify-content: center; gap: 6px; width: 100%;
  }}
  .duo-unit {{ display: flex; flex-direction: column; align-items: center; }}
  .duo-lbl {{ font-size: 11px; margin-top: 4px; padding: 2px 7px; border-radius: 999px; background: rgba(15,17,25,0.78); }}

  /* Preset Cards */
  .preset-grid {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(320px, 1fr)); gap: 12px; }}
  .card {{
    background: var(--card); border: 1px solid var(--border); border-radius: 12px;
    padding: 12px; display: flex; flex-direction: column; gap: 8px; min-width: 0;
  }}
  .card.is-base {{ border-color: rgba(242, 202, 112, 0.55); }}
  .card.is-bonus {{ border-color: rgba(109, 242, 180, 0.65); background: #1a242b; }}
  .card.selected {{ border-color: #6df2a4; box-shadow: 0 0 0 2px rgba(109, 242, 164, 0.35); }}
  .card-top {{ display: flex; align-items: center; justify-content: space-between; gap: 8px; }}
  .pill {{ font-size: 11px; font-weight: 800; padding: 2px 8px; border-radius: 6px; background: #313c5c; color: #c8dcff; }}
  .card.is-base .pill {{ background: var(--gold); color: #191522; }}
  .card.is-bonus .pill {{ background: var(--mint); color: #0f241b; }}
  .card-stage {{
    border-radius: 9px; padding: 12px 6px 14px; border: 1px solid rgba(255,255,255,0.08);
    display: flex; align-items: flex-end; justify-content: center; gap: 4px; cursor: pointer;
    overflow: hidden;
  }}
  .card-name {{ font-size: 14px; font-weight: 800; }}
  .card-sub {{ font-size: 11.5px; color: var(--muted); }}
  .card-desc {{ font-size: 11.5px; color: #ccd8ea; flex: 1; }}
  .pick-btn {{
    width: 100%; padding: 8px; border-radius: 8px; border: 1px solid #3f4f73;
    background: #253048; color: #eef3ff; font-size: 12px; font-weight: 700; cursor: pointer;
  }}
  .card.selected .pick-btn {{ background: var(--mint); color: #0e241a; border-color: var(--mint); }}

  .summary-bar {{
    position: sticky; bottom: 0; z-index: 45;
    background: rgba(15, 19, 30, 0.97); backdrop-filter: blur(8px);
    border-top: 1px solid var(--border); padding: 10px 16px;
  }}
  .summary-inner {{
    max-width: 1420px; margin: 0 auto;
    display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 10px;
  }}
  .copy-btn {{
    background: var(--gold); color: #18141e; border: none; border-radius: 8px;
    padding: 8px 14px; font-size: 12.5px; font-weight: 800; cursor: pointer;
  }}
  @media (max-width: 640px) {{
    header {{ padding: 8px 10px; }}
    main {{ padding: 10px; }}
    .section {{ padding: 10px; }}
    .preset-grid {{ grid-template-columns: 1fr; }}
    .picker-list {{ grid-template-columns: repeat(3, minmax(0, 1fr)); }}
    .btn {{ padding: 4px 7px; font-size: 11px; }}
  }}
</style>
</head>
<body>
<header>
  <div class="wrap hdr-top">
    <div>
      <h1>ASTELLA · Stage 6 야누스 알파(방패) & 오메가(창) 하드 세트 비교</h1>
      <div class="sub">쌍둥이 보스 2체를 나란히 비교 · 기본 6세트 + 시너지 추천 2조합 + 36가지 자유 믹스매치</div>
    </div>
    <div class="controls">
      <button class="btn active" data-bg="bg-stone">석재</button>
      <button class="btn" data-bg="bg-dark">어둠</button>
      <button class="btn" data-bg="bg-light">밝음</button>
      <button class="btn" data-bg="bg-check">격자</button>
      <button class="btn active-mint" id="toggleFacing">대칭 마주보기</button>
      <button class="btn" id="toggleNormal">확정 노멀 세트 비교</button>
      <button class="btn active" id="toggleHero">플레이어 1:1</button>
    </div>
  </div>
</header>

<main>
  <!-- Interactive Free Mix & Match Studio -->
  <section class="section">
    <div class="sec-title">1. 자유 조합 스튜디오 (알파 6종 × 오메가 6종 = 36조합)</div>
    <div class="sec-sub">좌측에서 알파(방패), 우측에서 오메가(창)를 누르면 중앙 무대에서 실시간으로 세트 비율과 분위기를 비교할 수 있습니다.</div>
    <div class="mixer-grid">
      <div class="picker-col">
        <div class="picker-hdr" style="color:var(--alpha)"><span>좌 · 야누스 알파 (방패)</span><span id="selAlphaTag"></span></div>
        <div class="picker-list" id="alphaPicker"></div>
      </div>

      <div>
        <div class="duo-stage bg-stone" id="mixerStage"></div>
        <div id="mixerInfo" style="margin-top:8px;font-size:12px;color:#d6e2f5;text-align:center;"></div>
        <div style="margin-top:8px;display:flex;justify-content:center;gap:8px;flex-wrap:wrap;">
          <button class="btn active" id="applyMixBtn" style="padding:8px 16px;">✓ 현재 조합을 야누스 확정 세트로 선택</button>
        </div>
      </div>

      <div class="picker-col">
        <div class="picker-hdr" style="color:var(--omega)"><span>우 · 야누스 오메가 (창)</span><span id="selOmegaTag"></span></div>
        <div class="picker-list" id="omegaPicker"></div>
      </div>
    </div>
  </section>

  <!-- Preset Twin Sets Grid -->
  <section class="section">
    <div class="sec-title">2. 한눈에 보는 야누스 쌍둥이 세트 8종 (기존 + A~E + 추천 시너지 2종)</div>
    <div class="sec-sub">세트를 클릭하면 위 자유 조합 스튜디오에 바로 불러와 크게 보거나 한쪽만 바꿔볼 수 있습니다.</div>
    <div class="preset-grid" id="presetGrid"></div>
  </section>
</main>

<div class="summary-bar">
  <div class="summary-inner">
    <div id="summaryText" style="font-size:12.5px;color:#dce7f7;"></div>
    <button class="copy-btn" id="copyFinal">Stage 1~6 최종 하드 선택 복사</button>
  </div>
</div>

<script>
const DATA = {pjson};
let currentBg = "bg-stone";
let faceEachOther = true;
let showNormal = false;
let showHero = true;
let curAlpha = "D";
let curOmega = "B";
let chosen = JSON.parse(localStorage.getItem("astella_janus_hard_set_v1") || "null");

function byCode(list, code) {{ return list.find(x => x.code === code) || list[0]; }}

function renderPickers() {{
  const ap = document.getElementById("alphaPicker");
  const op = document.getElementById("omegaPicker");
  ap.innerHTML = DATA.alpha.map(a => `
    <div class="pitem ${{curAlpha === a.code ? "sel-a" : ""}}" data-a="${{a.code}}">
      <img class="pix" src="${{a.src}}" />
      <div class="pitem-code" style="color:var(--alpha)">${{a.label}}</div>
      <div class="pitem-name">${{a.ko}}</div>
    </div>
  `).join("");
  op.innerHTML = DATA.omega.map(o => `
    <div class="pitem ${{curOmega === o.code ? "sel-o" : ""}}" data-o="${{o.code}}">
      <img class="pix ${{faceEachOther ? "flip" : ""}}" src="${{o.src}}" />
      <div class="pitem-code" style="color:var(--omega)">${{o.label}}</div>
      <div class="pitem-name">${{o.ko}}</div>
    </div>
  `).join("");

  ap.querySelectorAll(".pitem").forEach(el => el.onclick = () => {{ curAlpha = el.dataset.a; renderAll(); }});
  op.querySelectorAll(".pitem").forEach(el => el.onclick = () => {{ curOmega = el.dataset.o; renderAll(); }});
}}

function renderMixer() {{
  const a = byCode(DATA.alpha, curAlpha);
  const o = byCode(DATA.omega, curOmega);
  document.getElementById("selAlphaTag").textContent = a.label;
  document.getElementById("selOmegaTag").textContent = o.label;

  const narrow = window.innerWidth < 640;
  const sc = narrow ? 1.15 : 1.85;
  const hsz = Math.round(128 * sc);
  const nsz = Math.round(96 * sc);
  const psz = Math.round(24 * sc);

  const stage = document.getElementById("mixerStage");
  stage.className = `duo-stage ${{currentBg}}`;

  let normRow = "";
  if (showNormal) {{
    normRow = `
      <div class="duo-row" style="opacity:0.86;border-bottom:1px dashed rgba(255,255,255,0.22);padding-bottom:10px;margin-bottom:4px;">
        <div class="duo-unit">
          <img class="pix" src="${{DATA.alphaNormal}}" style="width:${{nsz}}px;height:${{nsz}}px;" />
          <div class="duo-lbl" style="color:#bfe4ff;">노멀 알파 A (96px)</div>
        </div>
        <div class="duo-unit">
          <img class="pix ${{faceEachOther ? "flip" : ""}}" src="${{DATA.omegaNormal}}" style="width:${{nsz}}px;height:${{nsz}}px;" />
          <div class="duo-lbl" style="color:#dccaff;">노멀 오메가 A (96px)</div>
        </div>
      </div>`;
  }}

  stage.innerHTML = `
    ${{normRow}}
    <div class="duo-row">
      <div class="duo-unit">
        <img class="pix" src="${{a.src}}" style="width:${{hsz}}px;height:${{hsz}}px;" />
        <div class="duo-lbl" style="color:var(--alpha);">알파 · ${{a.label}} (${{a.ko}})</div>
      </div>
      ${{showHero ? `
      <div class="duo-unit" style="margin-bottom:26px;">
        <img class="pix" src="${{DATA.hero}}" style="width:${{psz}}px;height:${{psz}}px;" />
        <div class="duo-lbl" style="color:#b8f0c8;font-size:10px;">유저 1:1</div>
      </div>` : ""}}
      <div class="duo-unit">
        <img class="pix ${{faceEachOther ? "flip" : ""}}" src="${{o.src}}" style="width:${{hsz}}px;height:${{hsz}}px;" />
        <div class="duo-lbl" style="color:var(--omega);">오메가 · ${{o.label}} (${{o.ko}})</div>
      </div>
    </div>
  `;

  document.getElementById("mixerInfo").innerHTML =
    `<strong style="color:var(--alpha)">알파 ${{a.label}}:</strong> ${{a.desc}}<br/>` +
    `<strong style="color:var(--omega)">오메가 ${{o.label}}:</strong> ${{o.desc}}`;
}}

function renderPresets() {{
  const grid = document.getElementById("presetGrid");
  const narrow = window.innerWidth < 640;
  const sz = narrow ? 124 : 156;
  const psz = Math.round(sz * 24 / 128);

  grid.innerHTML = "";
  for (const ps of DATA.presets) {{
    const a = byCode(DATA.alpha, ps.alpha);
    const o = byCode(DATA.omega, ps.omega);
    const isSel = chosen && chosen.alpha === ps.alpha && chosen.omega === ps.omega;
    const card = document.createElement("div");
    card.className = `card ${{ps.is_base ? "is-base" : ""}} ${{ps.is_bonus ? "is-bonus" : ""}} ${{isSel ? "selected" : ""}}`;
    card.innerHTML = `
      <div class="card-top">
        <span class="pill">${{ps.tag}}</span>
        <span style="font-size:11px;color:var(--muted);">알파 ${{a.label}} + 오메가 ${{o.label}}</span>
      </div>
      <div class="card-stage ${{currentBg}}" title="클릭하면 위 자유 조합 스튜디오로 불러옵니다">
        <img class="pix" src="${{a.src}}" style="width:${{sz}}px;height:${{sz}}px;" />
        ${{showHero ? `<img class="pix" src="${{DATA.hero}}" style="width:${{psz}}px;height:${{psz}}px;margin-bottom:8px;" />` : ""}}
        <img class="pix ${{faceEachOther ? "flip" : ""}}" src="${{o.src}}" style="width:${{sz}}px;height:${{sz}}px;" />
      </div>
      <div class="card-name">${{ps.name}}</div>
      <div class="card-sub">알파: ${{a.ko}} · 오메가: ${{o.ko}}</div>
      <div class="card-desc">${{ps.desc}}</div>
      <button class="pick-btn">${{isSel ? "✓ 이 세트로 선택됨" : "이 야누스 세트 선택"}}</button>
    `;
    card.querySelector(".card-stage").onclick = () => {{
      curAlpha = ps.alpha; curOmega = ps.omega;
      renderAll();
      window.scrollTo({{ top: 0, behavior: "smooth" }});
    }};
    card.querySelector(".pick-btn").onclick = () => {{
      curAlpha = ps.alpha; curOmega = ps.omega;
      chosen = {{ alpha: ps.alpha, omega: ps.omega }};
      localStorage.setItem("astella_janus_hard_set_v1", JSON.stringify(chosen));
      renderAll();
    }};
    grid.appendChild(card);
  }}
}}

function renderSummary() {{
  const el = document.getElementById("summaryText");
  if (!chosen) {{
    el.innerHTML = "확정 대기 중: Stage 1(E) · Stage 2(C) · Stage 3(C) · Stage 4(기존) · Stage 5(D) | <strong>야누스 세트를 선택해 주세요</strong>";
  }} else {{
    const a = byCode(DATA.alpha, chosen.alpha);
    const o = byCode(DATA.omega, chosen.omega);
    el.innerHTML = `전체 7종 선택 완료 → S1:E · S2:C · S3:C · S4:기존 · S5:D · <strong style="color:var(--mint);">야누스 알파: ${{a.label}} (${{a.ko}}) + 오메가: ${{o.label}} (${{o.ko}})</strong>`;
  }}
}}

function renderAll() {{
  renderPickers();
  renderMixer();
  renderPresets();
  renderSummary();
}}

document.querySelectorAll("[data-bg]").forEach(btn => {{
  btn.onclick = () => {{
    document.querySelectorAll("[data-bg]").forEach(b => b.classList.remove("active"));
    btn.classList.add("active");
    currentBg = btn.dataset.bg;
    renderAll();
  }};
}});
document.getElementById("toggleFacing").onclick = (e) => {{
  faceEachOther = !faceEachOther;
  e.target.classList.toggle("active-mint", faceEachOther);
  e.target.textContent = faceEachOther ? "대칭 마주보기" : "같은 방향 보기";
  renderAll();
}};
document.getElementById("toggleNormal").onclick = (e) => {{
  showNormal = !showNormal;
  e.target.classList.toggle("active", showNormal);
  renderAll();
}};
document.getElementById("toggleHero").onclick = (e) => {{
  showHero = !showHero;
  e.target.classList.toggle("active", showHero);
  renderAll();
}};
document.getElementById("applyMixBtn").onclick = () => {{
  chosen = {{ alpha: curAlpha, omega: curOmega }};
  localStorage.setItem("astella_janus_hard_set_v1", JSON.stringify(chosen));
  renderAll();
}};
document.getElementById("copyFinal").onclick = () => {{
  const a = chosen ? byCode(DATA.alpha, chosen.alpha) : byCode(DATA.alpha, curAlpha);
  const o = chosen ? byCode(DATA.omega, chosen.omega) : byCode(DATA.omega, curOmega);
  const lines = DATA.confirmedS1toS5.map(([k, v]) => `${{k}}: ${{v}}`);
  lines.push(`Stage 6-A 야누스 · 알파 (방패) · 하드: ${{a.label}} (${{a.ko}})`);
  lines.push(`Stage 6-B 야누스 · 오메가 (창) · 하드: ${{o.label}} (${{o.ko}})`);
  const txt = lines.join("\\n");
  if (navigator.clipboard) navigator.clipboard.writeText(txt).catch(() => {{}});
  alert("Stage 1~6 최종 하드 선택 결과가 복사되었습니다:\\n\\n" + txt);
}};

renderAll();
</script>
</body>
</html>
"""


def main():
    hero_im = mh.load_hero_ref()
    jdata = load_janus_data()
    build_twin_sheet(jdata, hero_im)
    html = build_html(jdata, hero_im)
    for hp in HTML_PATHS:
        hp.write_text(html, encoding="utf-8")
        print(f"Saved Janus Hard Set HTML: {hp} ({len(html.encode('utf-8')) / 1024:.1f} KB)")


if __name__ == "__main__":
    main()
