"""
Astella Stage 6 — Unified Janus Alpha (Heavy Fortress) & Omega (Speed Lancer) Twin Sets Builder
Extracts the 3 completed unified twin sets (6 sprites) + bonus Gear Alpha to 128x128 4-C pixel art,
builds a dedicated high-res Unified Speed-Omega Twin Comparison Sheet, and updates the interactive
Janus Hard Twin-Set HTML gallery so the 3 unified sets appear right at the top (plus full mix-and-match).
Preserves ALL existing production & proposal assets 100% untouched!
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
import build_all7_hard_5proposals as mh
import build_janus_hard_set_viewer as jv

BRAIN = Path(r"C:\Users\godki\.gemini\antigravity-cli\brain\0c8a3478-426a-4c3e-8d70-fe7b7a8ba5f8")
OUT_ROOT = REPO_ROOT / "Boss-Production" / "Part1-AllBosses-Sephiria" / "Proposals-Hard-5Designs"
UNIFIED_ROOT = OUT_ROOT / "Twin-Janus-Unified"
RAW_DIR = UNIFIED_ROOT / "Raw"
NAT_DIR = UNIFIED_ROOT / "Native-128px"
SC2_DIR = UNIFIED_ROOT / "Scaled-2x"

UNIFIED_SHEET = OUT_ROOT / "Sheets" / "Compare_s6_janus_Unified_SpeedSets.png"
HTML_PATHS = [
    OUT_ROOT / "janus_sets.html",
    REPO_ROOT / "야누스_하드_세트_비교갤러리.html",
]

CANVAS = 128
FOOT_X, FOOT_Y = 64, 118

UNIFIED_SETS = [
    {
        "id": "unified1", "code": "U1", "tag": "통일 세트 1",
        "name": "성광 시계광배 쌍둥이 (Astral Clock-Halo Twins)",
        "theme": "공통 각성: 황금 로마숫자 시계 광배 · 백자-남청 금장 갑주 · 보라·청광 안광 & 코어",
        "alpha": {
            "code": "U1", "label": "통일 1", "ko": "성광 시계광배 방패거신", "en": "Astral Clock-Halo Alpha",
            "desc": "중장 방패 거신 · 초대형 황금 로마숫자 시계 광배 · 시계추 태엽 코어 · 균열 육각 시계 대방패",
            "raw": BRAIN / "s6_twin1_alpha_1797258468005.jpg",
            "target_h": 89, "max_w": 116,
        },
        "omega": {
            "code": "U1", "label": "통일 1 (스피드)", "ko": "성광 시계광배 고속창기사", "en": "Astral Clock-Halo Speed Omega",
            "desc": "낮은 돌격 크라우칭 자세 · 기울어진 황금 시계광배 & 쌍남청 속도 스카프 · 초슬림 쌍시계바늘 초승달 장창",
            "raw": BRAIN / "s6_twin1_omega_1797258620479.jpg",
            "target_h": 84, "max_w": 120,
        },
    },
    {
        "id": "unified2", "code": "U2", "tag": "통일 세트 2",
        "name": "시계탑 심연 처형자 쌍둥이 (Abyssal Clock-Executioner Twins)",
        "theme": "공통 각성: 흑요석-남청 고딕 갑주 · 균열 백자 투구 · 자수정 보라 안광 & 찢어진 암막 망토",
        "alpha": {
            "code": "U2", "label": "통일 2", "ko": "심연 첨탑 대방패 수문장", "en": "Abyssal Executioner Alpha",
            "desc": "중장 고딕 성당 수문장 · 첨탑 견갑 & 자수정 용광로 코어 · 보라 로마숫자 이중 흑요석 대방패",
            "raw": BRAIN / "s6_twin4_alpha_1797258492418.jpg",
            "target_h": 90, "max_w": 116,
        },
        "omega": {
            "code": "U2", "label": "통일 2 (스피드)", "ko": "심연 질주 사신창기사", "en": "Abyssal Wind-Runner Omega",
            "desc": "초슬림 전방 질주 자세 · 뒤로 젖힌 고딕 가시 투구 · 수평으로 휘날리는 암막 망토 · 세장 초승달 낫창",
            "raw": BRAIN / "s6_twin4_omega_1797258513282.jpg",
            "target_h": 84, "max_w": 120,
        },
    },
    {
        "id": "unified3", "code": "U3", "tag": "통일 세트 3",
        "name": "백금 질풍 천구 쌍둥이 (Platinum Gale-Astrolabe Twins)",
        "theme": "공통 각성: 백금-샴페인골드 성광 갑주 · 사파이어 청광 천구 코어 · 깃털 칼날 날개",
        "alpha": {
            "code": "U3", "label": "통일 3", "ko": "백금 천구 대방패 거신", "en": "Platinum Astrolabe Alpha",
            "desc": "중장 백금 천구 요새 · 성당 날개 아치 견갑 & 사파이어 천구 심장 · 초대형 아치형 천구 대방패",
            "raw": BRAIN / "s6_twin5_alpha_1797258533591.jpg",
            "target_h": 90, "max_w": 116,
        },
        "omega": {
            "code": "U3", "label": "통일 3 (스피드)", "ko": "백금 질풍 용기사 창병", "en": "Platinum Falcon-Dragoon Omega",
            "desc": "초음속 저공 활강 돌격 자세 · 매 부리형 유선 투구 · 뒤로 접힌 칼날 깃털 날개 · 백금-사파이어 천구 돌격창",
            "raw": BRAIN / "s6_twin5_omega_1797258565582.jpg",
            "target_h": 84, "max_w": 120,
        },
    },
]


def img_to_b64(im: Image.Image) -> str:
    buf = io.BytesIO()
    im.save(buf, format="PNG")
    return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode("ascii")


def extract_unified_sets():
    for d in (RAW_DIR, NAT_DIR, SC2_DIR):
        d.mkdir(parents=True, exist_ok=True)

    extracted = []
    for us in UNIFIED_SETS:
        rec = {**us}
        for side in ("alpha", "omega"):
            info = us[side]
            dst_raw = RAW_DIR / f"s6_{us['id']}_{side}.jpg"
            if info["raw"].exists():
                shutil.copy2(info["raw"], dst_raw)
            elif not dst_raw.exists():
                raise FileNotFoundError(info["raw"])

            sp = p4c.extract_clean_sprite_any(
                dst_raw, CANVAS, FOOT_X, FOOT_Y,
                target_h=info["target_h"], max_w=info["max_w"], max_colors=34,
            )
            sp = mh.clean_green_fringe(sp)
            nat_p = NAT_DIR / f"s6_{us['id']}_{side}.png"
            sc2_p = SC2_DIR / f"s6_{us['id']}_{side}_2x.png"
            sp.save(nat_p)
            sp.resize((CANVAS * 2, CANVAS * 2), Image.Resampling.NEAREST).save(sc2_p)

            rec[side] = {
                **info,
                "im": sp,
                "colors": p5.count_colors(sp),
                "native": str(nat_p.relative_to(REPO_ROOT)).replace("\\", "/"),
                "scaled2x": str(sc2_p.relative_to(REPO_ROOT)).replace("\\", "/"),
            }
        extracted.append(rec)
    return extracted


def build_unified_sheet(extracted: list[dict], jdata: dict, hero_im: Image.Image):
    f_title = p5.load_font(23, bold=True)
    f_sub   = p5.load_font(13, bold=False)
    f_card  = p5.load_font(16, bold=True)
    f_tag   = p5.load_font(12, bold=True)
    f_sm    = p5.load_font(11.5, bold=False)

    # 3 wide high-detail rows (one per Unified Twin Set) showing:
    # [Confirmed Normal Pair 1:1] ▶ [Unified Hard Alpha (2x=256) | Player (2x=48) | Unified Speed Omega (2x=256, mirrored)]
    pad = 18
    top_h = 84
    row_w = 1220
    row_h = 342
    W = row_w + pad * 2
    H = top_h + len(extracted) * (row_h + 14) + 18

    sheet = Image.new("RGBA", (W, H), (14, 16, 24, 255))
    d = ImageDraw.Draw(sheet)

    d.text((20, 14), "ASTELLA · Stage 6 야누스 신규 통일 트윈 세트 3종 (중장 방패 알파 ↔ 스피드 특화 창 오메가)", fill=(246, 214, 124, 255), font=f_title)
    d.text((20, 48), "같은 각성 컨셉·색감·모티프로 동시 진화 + 알파(중장 방패 거신) vs 오메가(저자세 초고속 돌격 창기사) 체형·자세 극대화 (2× 확대 · 1:1 비율)", fill=(172, 200, 226, 255), font=f_sub)

    na_15 = jdata["s6_alpha"]["normal_im"].resize((144, 144), Image.Resampling.NEAREST)
    no_15 = ImageOps.mirror(jdata["s6_omega"]["normal_im"]).resize((144, 144), Image.Resampling.NEAREST)
    hero_2x = hero_im.resize((48, 48), Image.Resampling.NEAREST)

    for idx, us in enumerate(extracted):
        x0 = pad
        y0 = top_h + idx * (row_h + 14)
        d.rounded_rectangle([x0, y0, x0 + row_w, y0 + row_h], radius=14, fill=(22, 27, 39, 255), outline=(104, 224, 184, 255), width=2)

        # Header row
        d.rounded_rectangle([x0 + 14, y0 + 12, x0 + 106, y0 + 38], radius=7, fill=(104, 232, 186, 255))
        d.text((x0 + 23, y0 + 16), us["tag"], fill=(14, 22, 20, 255), font=f_tag)
        d.text((x0 + 118, y0 + 13), us["name"], fill=(250, 246, 238, 255), font=f_card)
        d.text((x0 + 16, y0 + 44), us["theme"], fill=(182, 212, 240, 255), font=f_sm)

        # Left mini box: Confirmed Normal Twin reference (1.5x)
        nx0, ny0, nw, nh = x0 + 16, y0 + 68, 286, 226
        d.rounded_rectangle([nx0, ny0, nx0 + nw, ny0 + nh], radius=10, fill=(72, 68, 66, 255), outline=(110, 106, 102, 255))
        d.text((nx0 + 10, ny0 + 8), "확정 노멀 세트 (96px · 진화 전)", fill=(232, 236, 244, 255), font=f_sm)
        ng = ny0 + 190
        d.ellipse([nx0 + 30, ng - 7, nx0 + 126, ng + 7], fill=(50, 46, 44, 255))
        d.ellipse([nx0 + 158, ng - 7, nx0 + 254, ng + 7], fill=(50, 46, 44, 255))
        sheet.alpha_composite(na_15, (nx0 + 8, ng - 129))
        sheet.alpha_composite(no_15, (nx0 + 134, ng - 129))
        d.text((nx0 + 42, ny0 + 202), "노멀 알파 A", fill=(166, 220, 255, 255), font=f_sm)
        d.text((nx0 + 170, ny0 + 202), "노멀 오메가 A", fill=(214, 194, 255, 255), font=f_sm)

        d.text((x0 + 312, y0 + 164), "▶", fill=(246, 214, 126, 255), font=f_title)

        # Main right showcase stage (2x crisp native = 256x256 for Alpha & Speed-Omega + 48x48 Player!)
        sx0, sy0, sw, sh = x0 + 344, y0 + 68, row_w - 360, 226
        d.rounded_rectangle([sx0, sy0, sx0 + sw, sy0 + sh], radius=10, fill=(84, 80, 76, 255), outline=(126, 120, 114, 255))
        gy = sy0 + 204
        d.line([(sx0 + 16, gy), (sx0 + sw - 16, gy)], fill=(66, 62, 60, 255), width=1)
        # Shadows
        d.ellipse([sx0 + 136, gy - 11, sx0 + 320, gy + 11], fill=(52, 48, 46, 255))
        d.ellipse([sx0 + 402, gy - 6, sx0 + 452, gy + 6], fill=(54, 50, 48, 255))
        d.ellipse([sx0 + 530, gy - 11, sx0 + 730, gy + 11], fill=(52, 48, 46, 255))

        a_2x = us["alpha"]["im"].resize((256, 256), Image.Resampling.NEAREST)
        o_2x = ImageOps.mirror(us["omega"]["im"]).resize((256, 256), Image.Resampling.NEAREST)

        # Note: foot_y=118 -> 2x is 236, so top = gy - 236 (slightly above sy0? Check: gy = sy0+204, 204-236=-32 -> top transparent margin is ~26px*2=52px so sprite head stays inside sy0+20!)
        # Actually let's use exact bounding-box check or 1.75x (224px, foot=206 -> gy-206 stays strictly inside sy0!)
        a_175 = us["alpha"]["im"].resize((224, 224), Image.Resampling.NEAREST)
        o_175 = ImageOps.mirror(us["omega"]["im"]).resize((224, 224), Image.Resampling.NEAREST)
        h_175 = hero_im.resize((42, 42), Image.Resampling.NEAREST)

        sheet.alpha_composite(a_175, (sx0 + 116, gy - 206))
        sheet.alpha_composite(h_175, (sx0 + 406, gy - 40))
        sheet.alpha_composite(o_175, (sx0 + 514, gy - 206))

        d.text((sx0 + 132, sy0 + 206), f"알파 (중장 방패) · {us['alpha']['ko']}", fill=(154, 218, 255, 255), font=f_sm)
        d.text((sx0 + 404, sy0 + 206), "유저 1:1", fill=(214, 240, 220, 255), font=f_sm)
        d.text((sx0 + 530, sy0 + 206), f"오메가 (스피드 창) · {us['omega']['ko']}", fill=(212, 188, 255, 255), font=f_sm)

        # Bottom detail descriptions
        d.text((x0 + 16, y0 + 301), f"• 알파: {us['alpha']['desc']}", fill=(198, 226, 252, 255), font=f_sm)
        d.text((x0 + 16, y0 + 319), f"• 오메가: {us['omega']['desc']}", fill=(224, 206, 252, 255), font=f_sm)

    UNIFIED_SHEET.parent.mkdir(parents=True, exist_ok=True)
    sheet.convert("RGB").save(UNIFIED_SHEET)
    print(f"Saved Unified Speed-Omega Twin Sheet: {UNIFIED_SHEET} ({W}x{H})")


def build_updated_html(extracted: list[dict], jdata: dict, hero_im: Image.Image) -> str:
    # Prepend the 3 NEW Unified Speed-Omega sets to both presets & mixer lists!
    unified_presets = [
        {
            "id": us["id"], "tag": us["tag"] + " ★NEW",
            "name": us["name"], "alpha": us["alpha"]["code"], "omega": us["omega"]["code"],
            "is_unified": True,
            "desc": f"{us['theme']} | 오메가 스피드 특화 자세 적용",
        }
        for us in extracted
    ]
    all_presets = unified_presets + jv.PRESET_SETS

    alpha_list = [
        {
            "code": us["alpha"]["code"], "label": us["alpha"]["label"],
            "ko": us["alpha"]["ko"], "en": us["alpha"]["en"],
            "desc": us["alpha"]["desc"], "colors": us["alpha"]["colors"],
            "src": img_to_b64(us["alpha"]["im"]),
        }
        for us in extracted
    ] + [
        {
            "code": k, "label": v["label"], "ko": v["ko"], "en": v["en"],
            "desc": v["desc"], "colors": v["colors"], "src": img_to_b64(v["im"]),
        }
        for k, v in jdata["s6_alpha"]["items"].items()
    ]

    omega_list = [
        {
            "code": us["omega"]["code"], "label": us["omega"]["label"],
            "ko": us["omega"]["ko"], "en": us["omega"]["en"],
            "desc": us["omega"]["desc"], "colors": us["omega"]["colors"],
            "src": img_to_b64(us["omega"]["im"]),
        }
        for us in extracted
    ] + [
        {
            "code": k, "label": v["label"], "ko": v["ko"], "en": v["en"],
            "desc": v["desc"], "colors": v["colors"], "src": img_to_b64(v["im"]),
        }
        for k, v in jdata["s6_omega"]["items"].items()
    ]

    payload = {
        "hero": img_to_b64(hero_im),
        "alphaNormal": img_to_b64(jdata["s6_alpha"]["normal_im"]),
        "omegaNormal": img_to_b64(jdata["s6_omega"]["normal_im"]),
        "confirmedS1toS5": jv.USER_CONFIRMED_S1_TO_S5,
        "presets": all_presets,
        "alpha": alpha_list,
        "omega": omega_list,
    }
    pjson = json.dumps(payload, ensure_ascii=False)

    return f"""<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=2.0" />
<title>ASTELLA · Stage 6 야누스 통일 컨셉 & 스피드 오메가 트윈 세트 비교</title>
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
  .wrap {{ max-width: 1440px; margin: 0 auto; }}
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
  main {{ max-width: 1440px; margin: 0 auto; padding: 16px; }}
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

  .preset-grid {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(360px, 1fr)); gap: 12px; }}
  .unified-grid {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(410px, 1fr)); gap: 14px; }}
  .card {{
    background: var(--card); border: 1px solid var(--border); border-radius: 12px;
    padding: 12px; display: flex; flex-direction: column; gap: 8px; min-width: 0;
  }}
  .card.is-unified {{ border-color: rgba(109, 242, 180, 0.85); background: #172429; }}
  .card.is-base {{ border-color: rgba(242, 202, 112, 0.55); }}
  .card.is-bonus {{ border-color: rgba(118, 208, 255, 0.55); }}
  .card.selected {{ border-color: #6df2a4; box-shadow: 0 0 0 2px rgba(109, 242, 164, 0.45); }}
  .card-top {{ display: flex; align-items: center; justify-content: space-between; gap: 8px; }}
  .pill {{ font-size: 11px; font-weight: 800; padding: 2px 8px; border-radius: 6px; background: #313c5c; color: #c8dcff; }}
  .card.is-unified .pill {{ background: var(--mint); color: #0e231a; }}
  .card.is-base .pill {{ background: var(--gold); color: #191522; }}
  .card-stage {{
    border-radius: 9px; padding: 12px 6px 14px; border: 1px solid rgba(255,255,255,0.08);
    display: flex; align-items: flex-end; justify-content: center; gap: 6px; cursor: pointer;
    overflow: hidden;
  }}
  .card-name {{ font-size: 14.5px; font-weight: 800; }}
  .card-sub {{ font-size: 11.5px; color: var(--muted); }}
  .card-desc {{ font-size: 11.5px; color: #ccd8ea; flex: 1; }}
  .pick-btn {{
    width: 100%; padding: 8px; border-radius: 8px; border: 1px solid #3f4f73;
    background: #253048; color: #eef3ff; font-size: 12px; font-weight: 700; cursor: pointer;
  }}
  .card.selected .pick-btn {{ background: var(--mint); color: #0e241a; border-color: var(--mint); }}

  /* Mixer Stage */
  .mixer-grid {{ display: grid; grid-template-columns: 1fr; gap: 14px; }}
  @media (min-width: 1020px) {{ .mixer-grid {{ grid-template-columns: 290px 1fr 290px; align-items: start; }} }}
  .picker-col {{ background: #151925; border: 1px solid #2b344d; border-radius: 12px; padding: 10px; }}
  .picker-hdr {{ font-size: 13px; font-weight: 800; margin-bottom: 8px; display: flex; justify-content: space-between; }}
  .picker-list {{ display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 6px; }}
  .pitem {{
    background: #1f2538; border: 1px solid #35415e; border-radius: 8px;
    padding: 5px; cursor: pointer; text-align: center; display: flex; flex-direction: column; align-items: center; gap: 2px;
  }}
  .pitem:hover {{ border-color: var(--gold); }}
  .pitem.sel-a {{ border-color: var(--alpha); background: #1a2d3d; box-shadow: 0 0 0 1px var(--alpha); }}
  .pitem.sel-o {{ border-color: var(--omega); background: #26203d; box-shadow: 0 0 0 1px var(--omega); }}
  .pitem img {{ width: 58px; height: 58px; }}
  .pitem-code {{ font-size: 10.5px; font-weight: 800; }}
  .pitem-name {{ font-size: 10px; color: var(--muted); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; max-width: 100%; }}
  .duo-stage {{
    border-radius: 12px; border: 1px solid rgba(255,255,255,0.12);
    min-height: 310px; padding: 16px 12px 22px;
    display: flex; flex-direction: column; align-items: center; justify-content: flex-end; gap: 10px;
    overflow: hidden;
  }}
  .duo-row {{ display: flex; align-items: flex-end; justify-content: center; gap: 6px; width: 100%; }}
  .duo-unit {{ display: flex; flex-direction: column; align-items: center; }}
  .duo-lbl {{ font-size: 11px; margin-top: 4px; padding: 2px 7px; border-radius: 999px; background: rgba(15,17,25,0.78); }}

  .summary-bar {{
    position: sticky; bottom: 0; z-index: 45;
    background: rgba(15, 19, 30, 0.97); backdrop-filter: blur(8px);
    border-top: 1px solid var(--border); padding: 10px 16px;
  }}
  .summary-inner {{
    max-width: 1440px; margin: 0 auto;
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
    .unified-grid, .preset-grid {{ grid-template-columns: 1fr; }}
    .btn {{ padding: 4px 7px; font-size: 11px; }}
  }}
</style>
</head>
<body>
<header>
  <div class="wrap hdr-top">
    <div>
      <h1>ASTELLA · Stage 6 야누스 통일 각성 & 스피드 오메가 트윈 세트 비교</h1>
      <div class="sub">★신규 통일 트윈 세트 3종(알파 중장 방패 ↔ 오메가 스피드 돌격창) + 기존 시안 자유 조합(9×9 = 81조합)</div>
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
  <!-- 1. NEW Unified Speed-Omega Twin Sets -->
  <section class="section" style="border-color:rgba(109,242,180,0.55);">
    <div class="sec-title" style="color:var(--mint);">★ 1. 신규 통일 컨셉 트윈 세트 3종 (알파 중장 방패 ↔ 오메가 스피드 특화 창)</div>
    <div class="sec-sub">두 보스가 완전히 동일한 각성 컨셉·색감·모티프로 동시 진화하되, 오메가는 낮고 날렵한 초고속 돌격 창기사 체형/자세로 새로 제작했습니다.</div>
    <div class="unified-grid" id="unifiedGrid"></div>
  </section>

  <!-- 2. Interactive Free Mix & Match Studio -->
  <section class="section" id="mixerSection">
    <div class="sec-title">2. 자유 조합 스튜디오 (통일 3종 + 기존 6종 = 9 × 9 = 81조합)</div>
    <div class="sec-sub">신규 통일 세트와 기존 시안을 자유롭게 섞어 중앙 무대에서 실시간으로 비교할 수 있습니다.</div>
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

  <!-- 3. Previous Preset Twin Sets -->
  <section class="section">
    <div class="sec-title">3. 기존 하드 시안 쌍둥이 세트 8종 (참고 · 보존)</div>
    <div class="sec-sub">이전 5시안에서 조합한 기본 6세트 + 시너지 2조합입니다.</div>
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
let curAlpha = "U1";
let curOmega = "U1";
let chosen = JSON.parse(localStorage.getItem("astella_janus_hard_set_v2") || "null");

function byCode(list, code) {{ return list.find(x => x.code === code) || list[0]; }}

function makePresetCard(ps, sz) {{
  const a = byCode(DATA.alpha, ps.alpha);
  const o = byCode(DATA.omega, ps.omega);
  const psz = Math.round(sz * 24 / 128);
  const isSel = chosen && chosen.alpha === ps.alpha && chosen.omega === ps.omega;
  const card = document.createElement("div");
  card.className = `card ${{ps.is_unified ? "is-unified" : ""}} ${{ps.is_base ? "is-base" : ""}} ${{ps.is_bonus ? "is-bonus" : ""}} ${{isSel ? "selected" : ""}}`;
  card.innerHTML = `
    <div class="card-top">
      <span class="pill">${{ps.tag}}</span>
      <span style="font-size:11px;color:var(--muted);">알파 ${{a.label}} + 오메가 ${{o.label}}</span>
    </div>
    <div class="card-stage ${{currentBg}}" title="클릭하면 아래 자유 조합 스튜디오로 불러옵니다">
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
    document.getElementById("mixerSection").scrollIntoView({{ behavior: "smooth" }});
  }};
  card.querySelector(".pick-btn").onclick = () => {{
    curAlpha = ps.alpha; curOmega = ps.omega;
    chosen = {{ alpha: ps.alpha, omega: ps.omega }};
    localStorage.setItem("astella_janus_hard_set_v2", JSON.stringify(chosen));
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
      <div class="pitem-code" style="color:${{a.code.startsWith("U") ? "var(--mint)" : "var(--alpha)"}}">${{a.label}}</div>
      <div class="pitem-name">${{a.ko}}</div>
    </div>
  `).join("");
  op.innerHTML = DATA.omega.map(o => `
    <div class="pitem ${{curOmega === o.code ? "sel-o" : ""}}" data-o="${{o.code}}">
      <img class="pix ${{faceEachOther ? "flip" : ""}}" src="${{o.src}}" />
      <div class="pitem-code" style="color:${{o.code.startsWith("U") ? "var(--mint)" : "var(--omega)"}}">${{o.label}}</div>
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
  const ugrid = document.getElementById("unifiedGrid");
  const pgrid = document.getElementById("presetGrid");
  const narrow = window.innerWidth < 640;
  ugrid.innerHTML = "";
  pgrid.innerHTML = "";
  for (const ps of DATA.presets) {{
    if (ps.is_unified) ugrid.appendChild(makePresetCard(ps, narrow ? 132 : 176));
    else pgrid.appendChild(makePresetCard(ps, narrow ? 124 : 154));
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
  renderPresets();
  renderPickers();
  renderMixer();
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
  localStorage.setItem("astella_janus_hard_set_v2", JSON.stringify(chosen));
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
    extracted = extract_unified_sets()
    build_unified_sheet(extracted, jdata, hero_im)
    html = build_updated_html(extracted, jdata, hero_im)
    for hp in HTML_PATHS:
        hp.write_text(html, encoding="utf-8")
        print(f"Updated Janus Hard Set HTML: {hp} ({len(html.encode('utf-8')) / 1024:.1f} KB)")


if __name__ == "__main__":
    main()
