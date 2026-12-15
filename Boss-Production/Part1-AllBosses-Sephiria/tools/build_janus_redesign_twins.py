"""
Astella Stage 6 — Redesigned Wingless Clocktower Janus Hard Twin Sets (R1, R2, R3) Builder
Addresses user feedback directly:
  - Standing front-3/4 Speed-Oriented Omega (firmly planted on both feet, facing front-right!)
  - Wingless, ultra-clean iconic Clocktower Astral Knight silhouettes (zero clutter!)
  - Identical awakening concept, armor trim, and glow hue across Alpha & Omega in each set
  - Side-by-side 1:1 pixel comparison with Confirmed Normal Alpha A & Normal Omega A (all front-right!)

Outputs:
  - Boss-Production/Part1-AllBosses-Sephiria/Proposals-Hard-5Designs/Twin-Janus-Redesign/
      Raw/, Native-128px/, Scaled-2x/
  - Boss-Production/Part1-AllBosses-Sephiria/Proposals-Hard-5Designs/Sheets/Compare_s6_janus_Redesign_Front_NormalVsHard.png
  - Boss-Production/Part1-AllBosses-Sephiria/Proposals-Hard-5Designs/janus_sets.html
  - <repo_root>/야누스_하드_세트_비교갤러리.html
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
PART1_TOOLS = REPO_ROOT / "Boss-Production" / "Part1-AllBosses-Sephiria" / "tools"
sys.path.insert(0, str(S1_TOOLS))
sys.path.insert(0, str(PART1_TOOLS))

import build_stage1_5proposals as p5
import build_stage1_official_4c as p4c
import build_all7_hard_5proposals as mh
import build_janus_hard_set_viewer as jv
import build_janus_unified_twins as ju

BRAIN = Path(r"C:\Users\godki\.gemini\antigravity-cli\brain\0c8a3478-426a-4c3e-8d70-fe7b7a8ba5f8")
OUT_ROOT = REPO_ROOT / "Boss-Production" / "Part1-AllBosses-Sephiria" / "Proposals-Hard-5Designs"
REDESIGN_ROOT = OUT_ROOT / "Twin-Janus-Redesign"
RAW_DIR = REDESIGN_ROOT / "Raw"
NAT_DIR = REDESIGN_ROOT / "Native-128px"
SC2_DIR = REDESIGN_ROOT / "Scaled-2x"

REDESIGN_SHEET = OUT_ROOT / "Sheets" / "Compare_s6_janus_Redesign_Front_NormalVsHard.png"
HTML_PATHS = [
    OUT_ROOT / "janus_sets.html",
    REPO_ROOT / "야누스_하드_세트_비교갤러리.html",
]

CANVAS = 128
FOOT_X, FOOT_Y = 64, 118

REDESIGN_SETS = [
    {
        "id": "redesign1", "code": "R1", "tag": "리디자인 세트 1",
        "name": "정통 시계탑 각성 쌍둥이 (True Clocktower Awakened)",
        "theme": "공통 각성: 날개 제거 · 노멀 A 원형 직계 대형 진화 · 백자-남청-황금 + 청자색 발광 시계 코어 & 바이저",
        "alpha": {
            "code": "R1", "label": "리디자인 1", "ko": "시계탑 각성 대방패 거신", "en": "Clocktower Awakened Alpha",
            "desc": "단단한 왕관 투구 & 계단식 요새 견갑 · 청자색 발광 시계 코어 · 3단 확장 육각 시계탑 대방패",
            "raw": BRAIN / "s6_redesign1_alpha_1797317868197.jpg",
            "target_h": 88, "max_w": 116,
        },
        "omega": {
            "code": "R1", "label": "리디자인 1 (정면 스피드)", "ko": "시계탑 각성 고속 창기사", "en": "Clocktower Speed-Lancer Omega",
            "desc": "두 발 기립 정면 3/4 · 알파와 완전 통일된 왕관·시계코어 · 초슬림 기동 갑주 & 남청 스카프 · 청광 열쇠 장창",
            "raw": BRAIN / "s6_redesign1_omega_1797317939268.jpg",
            "target_h": 86, "max_w": 118,
        },
    },
    {
        "id": "redesign2", "code": "R2", "tag": "리디자인 세트 2",
        "name": "심연 성광 기갑 쌍둥이 (Obsidian Astral-Mech)",
        "theme": "공통 각성: 날개 제거 · 흑요석 남청 & 선명한 황금 기갑 · 균열 백자 뿔투구 · 일렉트릭 보라 시계 코어",
        "alpha": {
            "code": "R2", "label": "리디자인 2", "ko": "심연 흑요석 시계방패 거신", "en": "Obsidian Astral Alpha",
            "desc": "묵직한 흑요석-황금 최종보스 갑주 · 균열 백자 뿔투구 & 보라 T바이저 · 로마숫자 발광 대형 시계 방패",
            "raw": BRAIN / "s6_redesign2_alpha_1797317961905.jpg",
            "target_h": 89, "max_w": 116,
        },
        "omega": {
            "code": "R2", "label": "리디자인 2 (정면 스피드)", "ko": "심연 흑요석 고속 창기사", "en": "Obsidian Speed-Lancer Omega",
            "desc": "두 발 기립 정면 3/4 · 동일 흑요석-황금 슬림 기동 갑주 & 백자 뿔투구 · 암자주 스카프 · 보라 성광 열쇠창",
            "raw": BRAIN / "s6_redesign2_omega_1797317984698.jpg",
            "target_h": 86, "max_w": 118,
        },
    },
    {
        "id": "redesign3", "code": "R3", "tag": "리디자인 세트 3",
        "name": "황금 천문 시계링 쌍둥이 (Gilded Astrolabe-Ring)",
        "theme": "공통 각성: 날개 제거 · 등 뒤 깔끔한 황금 로마숫자 시계링 광배 · 백자-사파이어 남청 + 청광 코어",
        "alpha": {
            "code": "R3", "label": "리디자인 3", "ko": "황금 시계링 대방패 거신", "en": "Astrolabe-Ring Alpha",
            "desc": "군더더기 없는 황금 로마숫자 천문링 · 백자-사파이어 중장 갑주 · 청광 수정 육각 천문 대방패",
            "raw": BRAIN / "s6_redesign3_alpha_1797318046826.jpg",
            "target_h": 90, "max_w": 116,
        },
        "omega": {
            "code": "R3", "label": "리디자인 3 (정면 스피드)", "ko": "황금 시계링 고속 창기사", "en": "Astrolabe-Ring Speed Omega",
            "desc": "두 발 기립 정면 3/4 · 동일 황금 로마숫자 천문링 & 슬림 백자-사파이어 기동 갑주 · 천문 가드 청광 장창",
            "raw": BRAIN / "s6_redesign3_omega_1797318089431.jpg",
            "target_h": 88, "max_w": 118,
        },
    },
]


def img_to_b64(im: Image.Image) -> str:
    buf = io.BytesIO()
    im.save(buf, format="PNG")
    return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode("ascii")


def extract_redesign_sets():
    for d in (RAW_DIR, NAT_DIR, SC2_DIR):
        d.mkdir(parents=True, exist_ok=True)
    out = []
    for rs in REDESIGN_SETS:
        rec = {**rs}
        for side in ("alpha", "omega"):
            info = rs[side]
            dst_raw = RAW_DIR / f"s6_{rs['id']}_{side}.jpg"
            if info["raw"].exists():
                shutil.copy2(info["raw"], dst_raw)
            elif not dst_raw.exists():
                raise FileNotFoundError(info["raw"])
            sp = p4c.extract_clean_sprite_any(
                dst_raw, CANVAS, FOOT_X, FOOT_Y,
                target_h=info["target_h"], max_w=info["max_w"], max_colors=34,
            )
            sp = mh.clean_green_fringe(sp)
            nat_p = NAT_DIR / f"s6_{rs['id']}_{side}.png"
            sc2_p = SC2_DIR / f"s6_{rs['id']}_{side}_2x.png"
            sp.save(nat_p)
            sp.resize((CANVAS * 2, CANVAS * 2), Image.Resampling.NEAREST).save(sc2_p)
            rec[side] = {
                **info, "im": sp, "colors": p5.count_colors(sp),
                "native": str(nat_p.relative_to(REPO_ROOT)).replace("\\", "/"),
                "scaled2x": str(sc2_p.relative_to(REPO_ROOT)).replace("\\", "/"),
            }
        out.append(rec)
    return out


def build_redesign_front_sheet(redesigns: list[dict], jdata: dict, hero_im: Image.Image):
    """High-res Front-Facing (ALL facing front-right, NO mirroring!) Normal 96px vs Hard 128px 1:1 sheet."""
    f_title = p5.load_font(23, bold=True)
    f_sub   = p5.load_font(13, bold=False)
    f_card  = p5.load_font(16, bold=True)
    f_tag   = p5.load_font(12, bold=True)
    f_sm    = p5.load_font(11.5, bold=False)

    pad = 18
    top_h = 84
    row_w = 1320
    row_h = 372
    W = row_w + pad * 2
    H = top_h + len(redesigns) * (row_h + 14) + 18

    sheet = Image.new("RGBA", (W, H), (14, 16, 24, 255))
    d = ImageDraw.Draw(sheet)

    d.text((20, 14), "ASTELLA · Stage 6 야누스 하드 리디자인 통일 세트 3종 (전원 정면 기립 · 노멀 1:1 비교)", fill=(246, 214, 124, 255), font=f_title)
    d.text((20, 48), "날개·과잉 장식 제거 · 오메가도 두 발로 정면 3/4를 보고 선 스피드형 자세 · 노멀(96px) vs 하드(128px) vs 플레이어(24px) 정확히 1:1 비율 (2× 확대)", fill=(172, 200, 226, 255), font=f_sub)

    # Exact 2x scale everywhere so Normal(192) vs Hard(256) vs Hero(48) are 100% true 1:1 pixel ratio!
    na2 = jdata["s6_alpha"]["normal_im"].resize((192, 192), Image.Resampling.NEAREST)
    no2 = jdata["s6_omega"]["normal_im"].resize((192, 192), Image.Resampling.NEAREST)
    h2  = hero_im.resize((48, 48), Image.Resampling.NEAREST)

    for idx, rs in enumerate(redesigns):
        x0 = pad
        y0 = top_h + idx * (row_h + 14)
        d.rounded_rectangle([x0, y0, x0 + row_w, y0 + row_h], radius=14, fill=(22, 27, 39, 255), outline=(104, 232, 186, 255), width=2)

        d.rounded_rectangle([x0 + 14, y0 + 12, x0 + 132, y0 + 38], radius=7, fill=(104, 232, 186, 255))
        d.text((x0 + 23, y0 + 16), rs["tag"], fill=(14, 22, 20, 255), font=f_tag)
        d.text((x0 + 144, y0 + 13), rs["name"], fill=(250, 246, 238, 255), font=f_card)
        d.text((x0 + 16, y0 + 44), rs["theme"], fill=(182, 212, 240, 255), font=f_sm)

        # Unified stage box at exact 2x ratio: [Normal Alpha + Normal Omega] ▶ [Hard Alpha + Hard Standing-Speed Omega + Player]
        sx0, sy0, sw, sh = x0 + 16, y0 + 66, row_w - 32, 256
        d.rounded_rectangle([sx0, sy0, sx0 + sw, sy0 + sh], radius=10, fill=(84, 80, 76, 255), outline=(126, 120, 114, 255))
        gy = sy0 + 226
        d.line([(sx0 + 14, gy), (sx0 + sw - 14, gy)], fill=(66, 62, 60, 255), width=1)

        div_x = sx0 + 446
        d.line([(div_x, sy0 + 12), (div_x, sy0 + sh - 12)], fill=(116, 112, 108, 255), width=2)
        d.text((div_x - 10, sy0 + 114), "▶", fill=(246, 214, 124, 255), font=f_title)

        # Left: Normal Alpha + Normal Omega (2x = 192x192, foot at 172)
        d.text((sx0 + 16, sy0 + 8), "확정 노멀 세트 (96px · 정면)", fill=(228, 236, 248, 255), font=f_tag)
        d.ellipse([sx0 + 48, gy - 9, sx0 + 174, gy + 9], fill=(54, 50, 48, 255))
        d.ellipse([sx0 + 248, gy - 9, sx0 + 374, gy + 9], fill=(54, 50, 48, 255))
        sheet.alpha_composite(na2, (sx0 + 16, gy - 172))
        sheet.alpha_composite(no2, (sx0 + 216, gy - 172))
        d.text((sx0 + 76, sy0 + 234), "노멀 알파 A", fill=(166, 220, 255, 255), font=f_sm)
        d.text((sx0 + 272, sy0 + 234), "노멀 오메가 A", fill=(214, 194, 255, 255), font=f_sm)

        # Right: Hard Redesign Alpha + Hard Redesign Standing-Speed Omega (2x = 256x256, foot at 236 -> top = gy - 236 = sy0 - 10, head well inside sy0+26!) + Player 48px
        rx = div_x + 28
        d.text((rx + 12, sy0 + 8), f"{rs['tag']} 하드 (128px · 알파/오메가 전원 정면 기립 · 1:1 비율)", fill=(250, 224, 146, 255), font=f_tag)
        d.ellipse([rx + 64, gy - 12, rx + 250, gy + 12], fill=(52, 48, 46, 255))
        d.ellipse([rx + 376, gy - 12, rx + 580, gy + 12], fill=(52, 48, 46, 255))
        d.ellipse([rx + 694, gy - 6, rx + 746, gy + 6], fill=(54, 50, 48, 255))

        ha2 = rs["alpha"]["im"].resize((256, 256), Image.Resampling.NEAREST)
        ho2 = rs["omega"]["im"].resize((256, 256), Image.Resampling.NEAREST)
        sheet.alpha_composite(ha2, (rx + 28, gy - 236))
        sheet.alpha_composite(ho2, (rx + 344, gy - 236))
        sheet.alpha_composite(h2,  (rx + 696, gy - 44))

        d.text((rx + 92, sy0 + 234), f"하드 알파 · {rs['alpha']['ko']}", fill=(154, 218, 255, 255), font=f_sm)
        d.text((rx + 394, sy0 + 234), f"하드 오메가 (정면) · {rs['omega']['ko']}", fill=(214, 188, 255, 255), font=f_sm)
        d.text((rx + 696, sy0 + 234), "유저 1:1", fill=(208, 238, 216, 255), font=f_sm)

        d.text((x0 + 16, y0 + 330), f"• 알파: {rs['alpha']['desc']}", fill=(198, 226, 252, 255), font=f_sm)
        d.text((x0 + 16, y0 + 348), f"• 오메가: {rs['omega']['desc']}", fill=(224, 206, 252, 255), font=f_sm)

    REDESIGN_SHEET.parent.mkdir(parents=True, exist_ok=True)
    sheet.convert("RGB").save(REDESIGN_SHEET)
    print(f"Saved Redesigned Front-Facing Normal vs Hard Sheet: {REDESIGN_SHEET} ({W}x{H})")


def build_updated_html(redesigns: list[dict], jdata: dict, hero_im: Image.Image) -> str:
    # Also load previous U1-U3 so nothing is lost in the mixer
    prev_u = []
    for us in ju.UNIFIED_SETS:
        a_p = ju.NAT_DIR / f"s6_{us['id']}_alpha.png"
        o_p = ju.NAT_DIR / f"s6_{us['id']}_omega.png"
        if a_p.exists() and o_p.exists():
            a_im = Image.open(a_p).convert("RGBA")
            o_im = Image.open(o_p).convert("RGBA")
            prev_u.append({**us, "alpha": {**us["alpha"], "im": a_im, "colors": p5.count_colors(a_im)}, "omega": {**us["omega"], "im": o_im, "colors": p5.count_colors(o_im)}})

    redesign_presets = [
        {
            "id": rs["id"], "tag": rs["tag"] + " ★NEW",
            "name": rs["name"], "alpha": rs["alpha"]["code"], "omega": rs["omega"]["code"],
            "is_redesign": True,
            "desc": f"{rs['theme']} | 전원 정면 기립 · 노멀 1:1 비교",
        }
        for rs in redesigns
    ]
    prev_presets = [
        {
            "id": us["id"], "tag": "이전 " + us["tag"],
            "name": us["name"], "alpha": us["alpha"]["code"], "omega": us["omega"]["code"],
            "is_unified": True, "desc": us["theme"],
        }
        for us in prev_u
    ] + jv.PRESET_SETS

    alpha_list = [
        {"code": rs["alpha"]["code"], "label": rs["alpha"]["label"], "ko": rs["alpha"]["ko"], "en": rs["alpha"]["en"], "desc": rs["alpha"]["desc"], "colors": rs["alpha"]["colors"], "src": img_to_b64(rs["alpha"]["im"])}
        for rs in redesigns
    ] + [
        {"code": us["alpha"]["code"], "label": us["alpha"]["label"], "ko": us["alpha"]["ko"], "en": us["alpha"]["en"], "desc": us["alpha"]["desc"], "colors": us["alpha"]["colors"], "src": img_to_b64(us["alpha"]["im"])}
        for us in prev_u
    ] + [
        {"code": k, "label": v["label"], "ko": v["ko"], "en": v["en"], "desc": v["desc"], "colors": v["colors"], "src": img_to_b64(v["im"])}
        for k, v in jdata["s6_alpha"]["items"].items()
    ]

    omega_list = [
        {"code": rs["omega"]["code"], "label": rs["omega"]["label"], "ko": rs["omega"]["ko"], "en": rs["omega"]["en"], "desc": rs["omega"]["desc"], "colors": rs["omega"]["colors"], "src": img_to_b64(rs["omega"]["im"])}
        for rs in redesigns
    ] + [
        {"code": us["omega"]["code"], "label": us["omega"]["label"], "ko": us["omega"]["ko"], "en": us["omega"]["en"], "desc": us["omega"]["desc"], "colors": us["omega"]["colors"], "src": img_to_b64(us["omega"]["im"])}
        for us in prev_u
    ] + [
        {"code": k, "label": v["label"], "ko": v["ko"], "en": v["en"], "desc": v["desc"], "colors": v["colors"], "src": img_to_b64(v["im"])}
        for k, v in jdata["s6_omega"]["items"].items()
    ]

    payload = {
        "hero": img_to_b64(hero_im),
        "alphaNormal": img_to_b64(jdata["s6_alpha"]["normal_im"]),
        "omegaNormal": img_to_b64(jdata["s6_omega"]["normal_im"]),
        "confirmedS1toS5": jv.USER_CONFIRMED_S1_TO_S5,
        "redesignPresets": redesign_presets,
        "prevPresets": prev_presets,
        "alpha": alpha_list,
        "omega": omega_list,
    }
    pjson = json.dumps(payload, ensure_ascii=False)

    return f"""<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=2.0" />
<title>ASTELLA · Stage 6 야누스 하드 리디자인 통일 세트 비교 (전원 정면 기립)</title>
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
  .wrap {{ max-width: 1460px; margin: 0 auto; }}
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
  main {{ max-width: 1460px; margin: 0 auto; padding: 16px; }}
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

  .redesign-grid {{ display: grid; grid-template-columns: 1fr; gap: 14px; }}
  .preset-grid {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(360px, 1fr)); gap: 12px; }}
  .card {{
    background: var(--card); border: 1px solid var(--border); border-radius: 12px;
    padding: 12px; display: flex; flex-direction: column; gap: 8px; min-width: 0;
  }}
  .card.is-redesign {{ border-color: rgba(109, 242, 180, 0.85); background: #172429; }}
  .card.selected {{ border-color: #6df2a4; box-shadow: 0 0 0 2px rgba(109, 242, 164, 0.5); }}
  .card-top {{ display: flex; align-items: center; justify-content: space-between; gap: 8px; flex-wrap: wrap; }}
  .pill {{ font-size: 11px; font-weight: 800; padding: 2px 8px; border-radius: 6px; background: #313c5c; color: #c8dcff; }}
  .card.is-redesign .pill {{ background: var(--mint); color: #0e231a; }}
  .card-stage {{
    border-radius: 9px; padding: 14px 8px 14px; border: 1px solid rgba(255,255,255,0.08);
    display: flex; align-items: flex-end; justify-content: center; gap: 10px; flex-wrap: wrap;
    cursor: pointer; overflow: hidden;
  }}
  .pair-grp {{ display: flex; align-items: flex-end; justify-content: center; gap: 6px; }}
  .unit {{ display: flex; flex-direction: column; align-items: center; }}
  .ulbl {{ font-size: 10.5px; margin-top: 3px; padding: 1px 6px; border-radius: 999px; background: rgba(14,17,25,0.8); white-space: nowrap; }}
  .arrow {{ font-size: 18px; color: var(--gold); align-self: center; font-weight: 800; }}
  .card-name {{ font-size: 15px; font-weight: 800; }}
  .card-sub {{ font-size: 11.5px; color: var(--muted); }}
  .card-desc {{ font-size: 12px; color: #ccd8ea; flex: 1; }}
  .pick-btn {{
    width: 100%; padding: 8px; border-radius: 8px; border: 1px solid #3f4f73;
    background: #253048; color: #eef3ff; font-size: 12px; font-weight: 700; cursor: pointer;
  }}
  .card.selected .pick-btn {{ background: var(--mint); color: #0e241a; border-color: var(--mint); }}

  /* Mixer Stage */
  .mixer-grid {{ display: grid; grid-template-columns: 1fr; gap: 14px; }}
  @media (min-width: 1040px) {{ .mixer-grid {{ grid-template-columns: 300px 1fr 300px; align-items: start; }} }}
  .picker-col {{ background: #151925; border: 1px solid #2b344d; border-radius: 12px; padding: 10px; }}
  .picker-hdr {{ font-size: 13px; font-weight: 800; margin-bottom: 8px; display: flex; justify-content: space-between; }}
  .picker-list {{ display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 6px; }}
  .pitem {{
    background: #1f2538; border: 1px solid #35415e; border-radius: 8px;
    padding: 5px; cursor: pointer; text-align: center; display: flex; flex-direction: column; align-items: center; gap: 2px;
  }}
  .pitem.sel-a {{ border-color: var(--alpha); background: #1a2d3d; box-shadow: 0 0 0 1px var(--alpha); }}
  .pitem.sel-o {{ border-color: var(--omega); background: #26203d; box-shadow: 0 0 0 1px var(--omega); }}
  .pitem img {{ width: 54px; height: 54px; }}
  .pitem-code {{ font-size: 10px; font-weight: 800; }}
  .pitem-name {{ font-size: 9.5px; color: var(--muted); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; max-width: 100%; }}
  .duo-stage {{
    border-radius: 12px; border: 1px solid rgba(255,255,255,0.12);
    min-height: 310px; padding: 16px 12px 20px;
    display: flex; flex-direction: column; align-items: center; justify-content: flex-end; gap: 10px;
    overflow: hidden;
  }}

  .summary-bar {{
    position: sticky; bottom: 0; z-index: 45;
    background: rgba(15, 19, 30, 0.97); backdrop-filter: blur(8px);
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
    .section {{ padding: 10px; }}
    .preset-grid {{ grid-template-columns: 1fr; }}
    .btn {{ padding: 4px 7px; font-size: 11px; }}
  }}
</style>
</head>
<body>
<header>
  <div class="wrap hdr-top">
    <div>
      <h1>ASTELLA · Stage 6 야누스 하드 리디자인 통일 세트 3종 (전원 정면 기립 · 노멀 1:1 비교)</h1>
      <div class="sub">날개/과잉 장식 제거 · 오메가 정면 기립 스피드형 자세 · 노멀(96px) ↔ 하드(128px) 1:1 비율 기본 표시</div>
    </div>
    <div class="controls">
      <button class="btn active" data-bg="bg-stone">석재</button>
      <button class="btn" data-bg="bg-dark">어둠</button>
      <button class="btn" data-bg="bg-light">밝음</button>
      <button class="btn" data-bg="bg-check">격자</button>
      <button class="btn" id="toggleFacing">정면 우향 통일</button>
      <button class="btn active" id="toggleNormal">확정 노멀 1:1 비교</button>
      <button class="btn active" id="toggleHero">플레이어 1:1</button>
    </div>
  </div>
</header>

<main>
  <section class="section" style="border-color:rgba(109,242,180,0.65);">
    <div class="sec-title" style="color:var(--mint);">★ 1. 신규 리디자인 통일 세트 3종 (날개 없음 · 오메가 정면 기립 스피드형)</div>
    <div class="sec-sub">알파와 오메가가 완전히 같은 시계탑 각성 컨셉으로 진화하며, 오메가도 두 발로 정면 3/4를 보고 서 있는 날렵한 스피드 창기사입니다.</div>
    <div class="redesign-grid" id="redesignGrid"></div>
  </section>

  <section class="section" id="mixerSection">
    <div class="sec-title">2. 자유 조합 스튜디오 (리디자인 3종 + 이전 시안 9종 = 12 × 12)</div>
    <div class="sec-sub">원하는 알파와 오메가를 자유롭게 조합해 노멀 1:1 비율과 함께 비교할 수 있습니다.</div>
    <div class="mixer-grid">
      <div class="picker-col">
        <div class="picker-hdr" style="color:var(--alpha)"><span>좌 · 야누스 알파 (방패)</span><span id="selAlphaTag"></span></div>
        <div class="picker-list" id="alphaPicker"></div>
      </div>
      <div>
        <div class="duo-stage bg-stone" id="mixerStage"></div>
        <div id="mixerInfo" style="margin-top:8px;font-size:12px;color:#d6e2f5;text-align:center;"></div>
        <div style="margin-top:8px;display:flex;justify-content:center;">
          <button class="btn active" id="applyMixBtn" style="padding:8px 16px;">✓ 현재 조합을 야누스 확정 세트로 선택</button>
        </div>
      </div>
      <div class="picker-col">
        <div class="picker-hdr" style="color:var(--omega)"><span>우 · 야누스 오메가 (창)</span><span id="selOmegaTag"></span></div>
        <div class="picker-list" id="omegaPicker"></div>
      </div>
    </div>
  </section>

  <section class="section">
    <div class="sec-title">3. 이전 야누스 하드 시안 세트 (보존 · 참고용)</div>
    <div class="sec-sub">이전에 제작한 통일 세트 및 5시안 조합입니다.</div>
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
let faceEachOther = false;  // Default: ALL facing front-right!
let showNormal = true;      // Default: Show 1:1 Normal comparison!
let showHero = true;
let curAlpha = "R1";
let curOmega = "R1";
let chosen = JSON.parse(localStorage.getItem("astella_janus_hard_set_v3") || "null");

function byCode(list, code) {{ return list.find(x => x.code === code) || list[0]; }}

function makeCard(ps, isLarge) {{
  const a = byCode(DATA.alpha, ps.alpha);
  const o = byCode(DATA.omega, ps.omega);
  const narrow = window.innerWidth < 640;
  const sc = isLarge ? (narrow ? 1.05 : 1.75) : (narrow ? 0.95 : 1.2);
  const hsz = Math.round(128 * sc);
  const nsz = Math.round(96 * sc);
  const psz = Math.round(24 * sc);
  const isSel = chosen && chosen.alpha === ps.alpha && chosen.omega === ps.omega;

  const card = document.createElement("div");
  card.className = `card ${{ps.is_redesign ? "is-redesign" : ""}} ${{isSel ? "selected" : ""}}`;
  const normBlock = showNormal ? `
    <div class="pair-grp">
      <div class="unit"><img class="pix" src="${{DATA.alphaNormal}}" style="width:${{nsz}}px;height:${{nsz}}px;" /><div class="ulbl" style="color:#bfe4ff">노멀 알파</div></div>
      <div class="unit"><img class="pix ${{faceEachOther ? "flip" : ""}}" src="${{DATA.omegaNormal}}" style="width:${{nsz}}px;height:${{nsz}}px;" /><div class="ulbl" style="color:#dccaff">노멀 오메가</div></div>
    </div>
    <div class="arrow">▶</div>` : "";

  card.innerHTML = `
    <div class="card-top">
      <span class="pill">${{ps.tag}}</span>
      <span style="font-size:11.5px;color:var(--muted);">알파 ${{a.label}} + 오메가 ${{o.label}}</span>
    </div>
    <div class="card-stage ${{currentBg}}" title="클릭하면 자유 조합 스튜디오로 불러옵니다">
      ${{normBlock}}
      <div class="pair-grp">
        <div class="unit"><img class="pix" src="${{a.src}}" style="width:${{hsz}}px;height:${{hsz}}px;" /><div class="ulbl" style="color:var(--alpha)">하드 알파 (${{a.ko}})</div></div>
        <div class="unit"><img class="pix ${{faceEachOther ? "flip" : ""}}" src="${{o.src}}" style="width:${{hsz}}px;height:${{hsz}}px;" /><div class="ulbl" style="color:var(--omega)">하드 오메가 (${{o.ko}})</div></div>
        ${{showHero ? `<div class="unit" style="margin-bottom:20px;"><img class="pix" src="${{DATA.hero}}" style="width:${{psz}}px;height:${{psz}}px;" /><div class="ulbl" style="color:#b8f0c8">유저</div></div>` : ""}}
      </div>
    </div>
    <div class="card-name">${{ps.name}}</div>
    <div class="card-sub">알파: ${{a.desc}}<br/>오메가: ${{o.desc}}</div>
    <button class="pick-btn">${{isSel ? "✓ 이 리디자인 세트로 선택됨" : "이 야누스 세트 선택"}}</button>
  `;
  card.querySelector(".card-stage").onclick = () => {{
    curAlpha = ps.alpha; curOmega = ps.omega;
    renderAll();
    document.getElementById("mixerSection").scrollIntoView({{ behavior: "smooth" }});
  }};
  card.querySelector(".pick-btn").onclick = () => {{
    curAlpha = ps.alpha; curOmega = ps.omega;
    chosen = {{ alpha: ps.alpha, omega: ps.omega }};
    localStorage.setItem("astella_janus_hard_set_v3", JSON.stringify(chosen));
    renderAll();
  }};
  return card;
}}

function renderPickers() {{
  const ap = document.getElementById("alphaPicker");
  const op = document.getElementById("omegaPicker");
  ap.innerHTML = DATA.alpha.map(a => `
    <div class="pitem ${{curAlpha === a.code ? "sel-a" : ""}}" data-a="${{a.code}}">
      <img class="pix" src="${{a.src}}" />
      <div class="pitem-code" style="color:${{a.code.startsWith("R") ? "var(--mint)" : "var(--alpha)"}}">${{a.label}}</div>
      <div class="pitem-name">${{a.ko}}</div>
    </div>
  `).join("");
  op.innerHTML = DATA.omega.map(o => `
    <div class="pitem ${{curOmega === o.code ? "sel-o" : ""}}" data-o="${{o.code}}">
      <img class="pix ${{faceEachOther ? "flip" : ""}}" src="${{o.src}}" />
      <div class="pitem-code" style="color:${{o.code.startsWith("R") ? "var(--mint)" : "var(--omega)"}}">${{o.label}}</div>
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
  const sc = narrow ? 1.05 : 1.75;
  const hsz = Math.round(128 * sc);
  const nsz = Math.round(96 * sc);
  const psz = Math.round(24 * sc);

  const stage = document.getElementById("mixerStage");
  stage.className = `duo-stage ${{currentBg}}`;
  const normRow = showNormal ? `
    <div class="pair-grp" style="opacity:0.9;border-bottom:1px dashed rgba(255,255,255,0.22);padding-bottom:10px;">
      <div class="unit"><img class="pix" src="${{DATA.alphaNormal}}" style="width:${{nsz}}px;height:${{nsz}}px;" /><div class="ulbl" style="color:#bfe4ff">노멀 알파 A (96px)</div></div>
      <div class="unit"><img class="pix ${{faceEachOther ? "flip" : ""}}" src="${{DATA.omegaNormal}}" style="width:${{nsz}}px;height:${{nsz}}px;" /><div class="ulbl" style="color:#dccaff">노멀 오메가 A (96px)</div></div>
    </div>` : "";
  stage.innerHTML = `
    ${{normRow}}
    <div class="pair-grp">
      <div class="unit"><img class="pix" src="${{a.src}}" style="width:${{hsz}}px;height:${{hsz}}px;" /><div class="ulbl" style="color:var(--alpha)">알파 · ${{a.label}}</div></div>
      <div class="unit"><img class="pix ${{faceEachOther ? "flip" : ""}}" src="${{o.src}}" style="width:${{hsz}}px;height:${{hsz}}px;" /><div class="ulbl" style="color:var(--omega)">오메가 · ${{o.label}}</div></div>
      ${{showHero ? `<div class="unit" style="margin-bottom:22px;"><img class="pix" src="${{DATA.hero}}" style="width:${{psz}}px;height:${{psz}}px;" /><div class="ulbl" style="color:#b8f0c8">유저 1:1</div></div>` : ""}}
    </div>`;
  document.getElementById("mixerInfo").innerHTML =
    `<strong style="color:var(--alpha)">알파 ${{a.label}}:</strong> ${{a.desc}}<br/>` +
    `<strong style="color:var(--omega)">오메가 ${{o.label}}:</strong> ${{o.desc}}`;
}}

function renderAll() {{
  const rg = document.getElementById("redesignGrid");
  const pg = document.getElementById("presetGrid");
  rg.innerHTML = ""; pg.innerHTML = "";
  for (const ps of DATA.redesignPresets) rg.appendChild(makeCard(ps, true));
  for (const ps of DATA.prevPresets) pg.appendChild(makeCard(ps, false));
  renderPickers();
  renderMixer();
  const el = document.getElementById("summaryText");
  if (!chosen) {{
    el.innerHTML = "Stage 1~5 확정: S1(E) · S2(C) · S3(C) · S4(기존) · S5(D 리컬러 완료) | <strong>야누스 리디자인 세트를 선택해 주세요</strong>";
  }} else {{
    const a = byCode(DATA.alpha, chosen.alpha);
    const o = byCode(DATA.omega, chosen.omega);
    el.innerHTML = `전체 7종 선택 완료 → S1:E · S2:C · S3:C · S4:기존 · S5:D · <strong style="color:var(--mint);">야누스 알파: ${{a.label}} (${{a.ko}}) + 오메가: ${{o.label}} (${{o.ko}})</strong>`;
  }}
}}

document.querySelectorAll("[data-bg]").forEach(btn => {{
  btn.onclick = () => {{
    document.querySelectorAll("[data-bg]").forEach(b => b.classList.remove("active"));
    btn.classList.add("active"); currentBg = btn.dataset.bg; renderAll();
  }};
}});
document.getElementById("toggleFacing").onclick = (e) => {{
  faceEachOther = !faceEachOther;
  e.target.classList.toggle("active-mint", faceEachOther);
  e.target.textContent = faceEachOther ? "대칭 마주보기" : "정면 우향 통일";
  renderAll();
}};
document.getElementById("toggleNormal").onclick = (e) => {{
  showNormal = !showNormal; e.target.classList.toggle("active", showNormal); renderAll();
}};
document.getElementById("toggleHero").onclick = (e) => {{
  showHero = !showHero; e.target.classList.toggle("active", showHero); renderAll();
}};
document.getElementById("applyMixBtn").onclick = () => {{
  chosen = {{ alpha: curAlpha, omega: curOmega }};
  localStorage.setItem("astella_janus_hard_set_v3", JSON.stringify(chosen));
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
    jdata = jv.load_janus_data()
    redesigns = extract_redesign_sets()
    build_redesign_front_sheet(redesigns, jdata, hero_im)
    html = build_updated_html(redesigns, jdata, hero_im)
    for hp in HTML_PATHS:
        hp.write_text(html, encoding="utf-8")
        print(f"Updated Janus Redesign HTML: {hp} ({len(html.encode('utf-8')) / 1024:.1f} KB)")


if __name__ == "__main__":
    main()
