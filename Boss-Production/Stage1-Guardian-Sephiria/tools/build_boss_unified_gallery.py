"""
Build Standalone Mobile-First + Desktop All-in-One Boss Resource Gallery HTML:
  - Outputs:
      * <repo_root>/보스_리소스_통합갤러리.html (100% self-contained single HTML file for phone/PC!)
      * Boss-Production/index.html (copy)
      * Boss-Production/Stage1-Guardian-Sephiria/보스_리소스_통합갤러리.html (copy)
      * Boss-Production/Stage1-Guardian-Sephiria/Preview-Stage1-All-Overview-Mobile.png (vertical mobile-friendly summary PNG!)
  - Features:
      1. Tab 1 [한눈에 비교]: Existing Approved Proposal 4 + P4 Refinements (4-A ~ 4-E) + Round-1 Proposals (#01, #02, #03, #05)
         - Every card shows Normal & Hard side-by-side at crisp nearest-neighbor pixel rendering
         - Interactive Normal/Hard Favorite Picker ("내 선택 조합" — copyable summary!)
         - Tap any card -> Fullscreen Mobile Swipe Lightbox (Normal / Hard / 1:1 Party Scale view, AoE, Background switcher)
      2. Tab 2 [확정 시안4 · 4방향 & 패턴]: Live interactive player for Approved P4 (FR/FL/BL/BR, Idle 4F, Walk 4F, all 12 Patterns)
      3. Tab 3 [1:1 플레이어 스케일]: Live interactive 1:1 pixel density stage comparing 24x24 Sephiria heroes vs ANY boss proposal
      4. Tab 4 [공식 원화 기준]: Inline compressed concept art references (p1-s1-normal / p1-s1-hard)
"""
from __future__ import annotations

import base64
import io
import json
from pathlib import Path
from PIL import Image, ImageDraw

import build_stage1_5proposals as p5
import stage1_sprites as sp
import stage1_patterns as pt

REPO_ROOT = Path(__file__).resolve().parents[3]
STAGE1_ROOT = REPO_ROOT / "Boss-Production" / "Stage1-Guardian-Sephiria"
P5_ROOT = STAGE1_ROOT / "Proposals-5Styles"
P4R_ROOT = STAGE1_ROOT / "Proposals-P4-Refinements-5Styles"
CONCEPT_REF_DIR = Path(r"C:\Users\godki\.gemini\antigravity-cli\brain\0c8a3478-426a-4c3e-8d70-fe7b7a8ba5f8\scratch\boss-ref")


def png_b64_path(path: Path) -> str:
    im = Image.open(path).convert("RGBA")
    buf = io.BytesIO()
    im.save(buf, format="PNG", optimize=True)
    return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode("ascii")


def jpg_b64_resized(path: Path, max_w: int = 960, quality: int = 82) -> str:
    im = Image.open(path).convert("RGB")
    if im.width > max_w:
        nh = int(round(im.height * (max_w / im.width)))
        im = im.resize((max_w, nh), Image.Resampling.LANCZOS)
    buf = io.BytesIO()
    im.save(buf, format="JPEG", quality=quality, optimize=True)
    return "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode("ascii")


def collect_all_candidates() -> list[dict]:
    """Collect Existing Approved P4 + 5 P4 Refinements (4-A..4-E) + 4 other Round-1 Proposals (#01,#02,#03,#05)."""
    cands = []

    # 0. Final Approved Official Proposal 4-C (Normal 96px + Enlarged Hard 128px!)
    n0 = STAGE1_ROOT / "01_normal" / "Native-96px" / "01_normal_front_right.png"
    h0 = STAGE1_ROOT / "02_hard_gargoyle" / "Native-128px" / "02_hard_gargoyle_front_right.png"
    cands.append({
        "id": "p4c_official",
        "group": "p4",
        "code": "최종 4-C",
        "title": "최종 확정 시안 4-C · 대방패·쌍날개 타이탄 (하드 대형화)",
        "tag": "최종 확정 · 하드 128px",
        "desc": "노멀 96×96(키 ~61px) · 대형 하드 128×128(키 ~88px · 날개폭 ~114px, 1.44배 대형화) · 4방향 & 12패턴 완비.",
        "normSize": 96, "normFy": 86, "hardSize": 128, "hardFy": 118,
        "normH": 61, "hardH": 88,
        "normColors": p5.count_colors(Image.open(n0).convert("RGBA")),
        "hardColors": p5.count_colors(Image.open(h0).convert("RGBA")),
        "normalPath": n0, "hardPath": h0,
        "normal": png_b64_path(n0), "hard": png_b64_path(h0),
        "isOfficial": True,
    })

    # 0B. Preserved Prior P4 Baseline (96x96)
    p4_n = P5_ROOT / "Native-96px" / "04_royal_astral_normal_96px.png"
    p4_h = P5_ROOT / "Native-96px" / "04_royal_astral_hard_96px.png"
    cands.append({
        "id": "p4_prev_baseline",
        "group": "p4",
        "code": "기존 시안4",
        "title": "이전 시안 4 · 로얄 성광 백자 석상 (보존)",
        "tag": "이전 시안 보존",
        "desc": "시안 4 계열의 원형 기준선 (노멀 96×96 ~56px / 하드 96×96 ~66px).",
        "normSize": 96, "normFy": 86, "hardSize": 96, "hardFy": 86,
        "normH": 56, "hardH": 66,
        "normColors": p5.count_colors(Image.open(p4_n).convert("RGBA")),
        "hardColors": p5.count_colors(Image.open(p4_h).convert("RGBA")),
        "normalPath": p4_n, "hardPath": p4_h,
        "normal": png_b64_path(p4_n), "hard": png_b64_path(p4_h),
        "isOfficial": False,
    })

    # 1. P4-Direction Refinements (4-A, 4-B, 4-D, 4-E — 4-C is promoted to Official above!)
    p4r_man = json.loads((P4R_ROOT / "proposals_manifest.json").read_text(encoding="utf-8"))
    for p in p4r_man["proposals"]:
        if p["code"] == "4-C":
            continue
        np_path = P4R_ROOT / p["normalNative"]
        hp_path = P4R_ROOT / p["hardNative"]
        nh = 52 if p["code"] == "4-D" else 56
        hh = 62 if p["code"] == "4-D" else 66
        cands.append({
            "id": p["slug"],
            "group": "p4",
            "code": p["code"],
            "title": p["title"],
            "tag": p["tag"],
            "desc": p["desc"],
            "normSize": 96, "normFy": 86, "hardSize": 96, "hardFy": 86,
            "normH": nh, "hardH": hh,
            "normColors": p["normColors"], "hardColors": p["hardColors"],
            "normalPath": np_path, "hardPath": hp_path,
            "normal": png_b64_path(np_path), "hard": png_b64_path(hp_path),
            "isOfficial": False,
        })

    # 2. Round-1 Archive Proposals (#01, #02, #03, #05)
    p5_man = json.loads((P5_ROOT / "proposals_manifest.json").read_text(encoding="utf-8"))
    h_map = {"01": (50, 62), "02": (60, 68), "03": (58, 68), "05": (44, 54)}
    for p in p5_man["proposals"]:
        if p["num"] == "04":
            continue
        np_path = P5_ROOT / p["normalNative"]
        hp_path = P5_ROOT / p["hardNative"]
        nh, hh = h_map[p["num"]]
        cands.append({
            "id": f"r1_{p['slug']}",
            "group": "r1",
            "code": f"1차 #{p['num']}",
            "title": p["title"],
            "tag": p["tag"],
            "desc": p["desc"],
            "normSize": 96, "normFy": 86, "hardSize": 96, "hardFy": 86,
            "normH": nh, "hardH": hh,
            "normColors": p["normColors"], "hardColors": p["hardColors"],
            "normalPath": np_path, "hardPath": hp_path,
            "normal": png_b64_path(np_path), "hard": png_b64_path(hp_path),
            "isOfficial": False,
        })

    return cands


def collect_official_animations() -> dict:
    """Collect approved Proposal 4-C 4-dir Idle, Walk, and 12 Patterns dynamically supporting 96px/128px/160px."""
    out = {}
    for fk, folder in [("normal", "01_normal"), ("hard", "02_hard_gargoyle")]:
        fdir = STAGE1_ROOT / folder
        man = json.loads((fdir / "manifest.json").read_text(encoding="utf-8"))
        nsz = int(man["nativeSize"])
        psz = int(man["patternCanvasSize"])
        base = {dk: png_b64_path(fdir / f"Native-{nsz}px" / f"{folder}_{dk}.png") for dk, _, _ in sp.DIRS}
        idle = {dk: [png_b64_path(fdir / "Idle-4F" / f"Frames-{nsz}px" / f"{folder}_idle_{dk}_f0{i}.png") for i in range(4)] for dk, _, _ in sp.DIRS}
        walk = {dk: [png_b64_path(fdir / "Walk-4F" / f"Frames-{nsz}px" / f"{folder}_walk_{dk}_f0{i}.png") for i in range(4)] for dk, _, _ in sp.DIRS}
        pats = []
        for pm in man["patterns"]:
            pid = pm["id"]
            n_f = pm["frames"]
            fr = [png_b64_path(fdir / "Patterns" / pid / f"Frames-{psz}px" / f"{pid}_front_right_f0{i}.png") for i in range(n_f)]
            br = [png_b64_path(fdir / "Patterns" / pid / f"Frames-{psz}px" / f"{pid}_back_right_f0{i}.png") for i in range(n_f)]
            pats.append({
                "id": pid, "ko": pm["ko"], "en": pm["en"], "fps": pm["fps"], "desc": pm["desc"],
                "fr": fr, "br": br,
            })
        out[fk] = {
            "ko": man["ko"], "subtitle": man["subtitle"],
            "nativeSize": nsz, "footY": man["footPivot"]["y"],
            "patSize": psz, "patFootY": man["patternFootPivot"]["y"],
            "base": base, "idle": idle, "walk": walk, "patterns": pats,
        }
    return out


def build_mobile_overview_png(cands: list[dict]):
    """Build vertical phone-friendly (760px wide) overview image showing P4 Official + 4-A ~ 4-E cleanly at a glance."""
    f_title = p5.load_font(22, bold=True)
    f_sub   = p5.load_font(13, bold=False)
    f_name  = p5.load_font(16, bold=True)
    f_sm    = p5.load_font(12, bold=False)

    p4_list = [c for c in cands if c["group"] == "p4"]
    W = 760
    card_h = 250
    H = 92 + len(p4_list) * (card_h + 12) + 18
    img = Image.new("RGBA", (W, H), (18, 22, 26, 255))
    draw = ImageDraw.Draw(img)

    draw.text((20, 16), "ASTELLA · 1스테이지 보스 시안 4 계열 한눈에 보기 (모바일 최적화)", fill=(246, 214, 128, 255), font=f_title)
    draw.text((20, 48), "기존 확정 시안 4(보존) + 심화 5종 (4-A ~ 4-E) · 노멀 & 하드 나란히 비교", fill=(168, 202, 180, 255), font=f_sub)

    for idx, c in enumerate(p4_list):
        y0 = 84 + idx * (card_h + 12)
        is_off = c["isOfficial"]
        draw.rounded_rectangle([18, y0, W - 18, y0 + card_h], radius=12, fill=(32, 37, 46, 255) if is_off else (26, 32, 38, 255), outline=(232, 190, 88, 255) if is_off else (76, 94, 114, 255), width=2 if is_off else 1)
        bcol = (242, 198, 92, 255) if is_off else (146, 200, 240, 255)
        bw = 98 if len(c["code"]) > 4 else 54
        draw.rounded_rectangle([32, y0 + 12, 32 + bw, y0 + 36], radius=6, fill=bcol)
        draw.text((40, y0 + 14), c["code"], fill=(20, 18, 28, 255), font=f_name)
        draw.text((40 + bw, y0 + 13), c["title"], fill=(248, 244, 236, 255), font=f_name)
        draw.text((32, y0 + 42), f"{c['tag']} · 노멀 ~{c['normH']}px({c['normColors']}색) / 하드 ~{c['hardH']}px({c['hardColors']}색)", fill=(168, 198, 212, 255), font=f_sm)

        # Normal tile (left) & Hard tile (right) — render at TRUE 1.8x relative scale for 96px vs 128px!
        nim_raw = Image.open(c["normalPath"]).convert("RGBA")
        him_raw = Image.open(c["hardPath"]).convert("RGBA")
        n_sz = 144 if nim_raw.width == 96 else 172
        h_sz = 192 if him_raw.width == 128 else 144
        nim = nim_raw.resize((n_sz, n_sz), Image.Resampling.NEAREST)
        him = him_raw.resize((h_sz, h_sz), Image.Resampling.NEAREST)

        nx, ny = 32, y0 + 66
        draw.rounded_rectangle([nx, ny, nx + 340, ny + 172], radius=8, fill=(84, 70, 54, 255), outline=(124, 104, 78, 255))
        draw.text((nx + 10, ny + 6), f"노멀 ({nim_raw.width}px · ~{c['normH']}px)", fill=(244, 228, 194, 255), font=f_sm)
        draw.ellipse([nx + 116, ny + 146, nx + 224, ny + 162], fill=(58, 46, 36, 185))
        img.alpha_composite(nim, (nx + (340 - n_sz) // 2, ny + 158 - int(n_sz * (86 / 96))))

        hx, hy = 388, y0 + 66
        draw.rounded_rectangle([hx, hy, hx + 340, hy + 172], radius=8, fill=(64, 56, 76, 255), outline=(112, 96, 138, 255))
        draw.text((hx + 10, hy + 6), f"하드 ({him_raw.width}px · ~{c['hardH']}px)", fill=(232, 212, 252, 255), font=f_sm)
        draw.ellipse([hx + 96, ny + 146, hx + 244, ny + 162], fill=(42, 36, 54, 185))
        h_fy = 118 / 128 if him_raw.width == 128 else 86 / 96
        img.alpha_composite(him, (hx + (340 - h_sz) // 2, hy + 158 - int(h_sz * h_fy)))

    out_p = STAGE1_ROOT / "Preview-Stage1-All-Overview-Mobile.png"
    img.convert("RGB").save(out_p, optimize=True)
    print("Saved mobile overview PNG:", out_p)


def main():
    cands = collect_all_candidates()
    build_mobile_overview_png(cands)

    anim_data = collect_official_animations()
    heroes = p5.load_reference_heroes()
    heroes_payload = [{"slug": slug, "src": p5.png_b64(im)} for slug, im in heroes]

    # Inline concept art references (compact JPEG so total HTML stays fast on mobile!)
    ref_normal_b64 = jpg_b64_resized(CONCEPT_REF_DIR / "p1-s1-normal.png", max_w=960, quality=80) if (CONCEPT_REF_DIR / "p1-s1-normal.png").exists() else ""
    ref_hard_b64   = jpg_b64_resized(CONCEPT_REF_DIR / "p1-s1-hard.png",   max_w=960, quality=80) if (CONCEPT_REF_DIR / "p1-s1-hard.png").exists() else ""

    cands_json = [
        {k: v for k, v in c.items() if k not in ("normalPath", "hardPath")}
        for c in cands
    ]

    payload = {
        "candidates": cands_json,
        "official": anim_data,
        "dirs": [{"key": dk, "ko": dko, "tag": dtag} for dk, dko, dtag in sp.DIRS],
        "heroes": heroes_payload,
        "refs": {"normal": ref_normal_b64, "hard": ref_hard_b64},
    }
    data_json = json.dumps(payload, ensure_ascii=False)

    html = f"""<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0, viewport-fit=cover" />
<title>ASTELLA · 보스 리소스 통합 갤러리 (모바일 · PC 공용)</title>
<style>
  :root {{
    --bg: #13171d;
    --panel: #1c222b;
    --panel2: #242c37;
    --border: #364456;
    --gold: #f2c968;
    --gold-dark: #1d1726;
    --purple: #be94fa;
    --mint: #9ec8b0;
    --text: #f3efe6;
    --muted: #9eb2c4;
    --stage-bg: #7a736e;
  }}
  * {{ box-sizing: border-box; -webkit-tap-highlight-color: transparent; }}
  html, body {{
    margin: 0; padding: 0; width: 100%; overflow-x: hidden;
    background: var(--bg); color: var(--text);
    font-family: 'Malgun Gothic', 'Apple SD Gothic Neo', -apple-system, BlinkMacSystemFont, sans-serif;
  }}
  .wrap {{ max-width: 1120px; width: 100%; min-width: 0; margin: 0 auto; padding: 14px 14px 56px; }}
  .hero, .panel, .card, .toolbar, .pick-bar {{ max-width: 100%; min-width: 0; overflow-wrap: break-word; }}

  /* Header */
  .hero {{
    background: linear-gradient(135deg, #1d2430 0%, #171c25 100%);
    border: 1px solid var(--border); border-radius: 14px;
    padding: 16px 16px 14px; margin-bottom: 12px;
  }}
  .hero h1 {{ margin: 0 0 6px; font-size: 20px; color: var(--gold); line-height: 1.3; }}
  .hero .sub {{ font-size: 12.5px; color: var(--mint); line-height: 1.5; }}
  .stats {{ display: flex; flex-wrap: wrap; gap: 8px; margin-top: 10px; }}
  .stat {{
    background: rgba(255,255,255,0.04); border: 1px solid #354354;
    border-radius: 8px; padding: 6px 10px; font-size: 11.5px; color: #d6e2ec;
  }}
  .stat strong {{ color: var(--gold); font-size: 13px; margin-right: 4px; }}

  /* Sticky Tabs */
  .nav-wrap {{
    position: sticky; top: 0; z-index: 30;
    background: rgba(19, 23, 29, 0.94); backdrop-filter: blur(8px);
    padding: 8px 0 8px; margin-bottom: 10px; border-bottom: 1px solid #2b3644;
  }}
  .tabs {{
    display: flex; gap: 6px; overflow-x: auto; padding-bottom: 2px;
    scrollbar-width: none;
  }}
  .tabs::-webkit-scrollbar {{ display: none; }}
  .tab-btn {{
    flex: 0 0 auto; min-height: 38px; padding: 7px 13px;
    border-radius: 9px; border: 1px solid #415266;
    background: var(--panel2); color: var(--text);
    font-size: 13px; font-weight: 600; cursor: pointer; white-space: nowrap;
  }}
  .tab-btn.active {{ background: var(--gold); color: var(--gold-dark); border-color: #ffe399; font-weight: 800; }}

  /* Toolbar */
  .toolbar {{
    display: flex; flex-wrap: wrap; gap: 6px; align-items: center;
    background: var(--panel); border: 1px solid var(--border);
    border-radius: 10px; padding: 9px 10px; margin-bottom: 12px;
  }}
  .tbtn {{
    min-height: 34px; padding: 5px 10px; border-radius: 7px;
    border: 1px solid #47586c; background: #27313d; color: var(--text);
    font-size: 12px; cursor: pointer;
  }}
  .tbtn.active {{ background: var(--gold); color: var(--gold-dark); border-color: #ffe399; font-weight: 700; }}
  .tbtn.hard-active {{ background: var(--purple); color: #191324; border-color: #e0c8ff; font-weight: 700; }}
  .sep {{ width: 1px; height: 20px; background: #3f4f63; margin: 0 2px; }}

  /* Favorite Pick Bar */
  .pick-bar {{
    display: flex; flex-wrap: wrap; align-items: center; gap: 8px;
    background: #1f2733; border: 1px solid #4b5d74; border-radius: 10px;
    padding: 9px 12px; margin-bottom: 12px; font-size: 12.5px;
  }}
  .pick-chip {{
    background: #2b3646; border: 1px solid #536780; border-radius: 7px;
    padding: 4px 9px; color: #f6e7c4; font-weight: 600;
  }}
  .copy-btn {{
    margin-left: auto; min-height: 32px; padding: 5px 11px; border-radius: 7px;
    border: 1px solid var(--gold); background: rgba(242,201,104,0.16); color: var(--gold);
    font-size: 12px; font-weight: 700; cursor: pointer;
  }}

  /* Comparison Grid */
  .sec-title {{
    font-size: 14px; font-weight: 700; color: var(--gold);
    margin: 14px 0 8px; display: flex; align-items: center; gap: 8px;
  }}
  .sec-title span {{ font-size: 11.5px; color: var(--muted); font-weight: 400; }}
  .grid {{
    display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 12px;
  }}
  .card {{
    background: var(--panel); border: 1px solid var(--border);
    border-radius: 12px; padding: 11px; display: flex; flex-direction: column; gap: 8px;
    transition: border-color .15s;
  }}
  .card.official {{ border: 2px solid var(--gold); background: #212734; }}
  .card-hd {{ display: flex; flex-wrap: wrap; align-items: center; gap: 6px; }}
  .badge {{
    background: #8cc4f0; color: #161822; font-weight: 800; font-size: 11.5px;
    padding: 2px 7px; border-radius: 5px;
  }}
  .card.official .badge {{ background: var(--gold); }}
  .ctitle {{ font-size: 14px; font-weight: 700; color: #faf6ee; }}
  .ctag {{
    font-size: 10.5px; padding: 2px 6px; border-radius: 4px;
    border: 1px solid #526a82; color: #b8d8f4; margin-left: auto;
  }}
  .card.official .ctag {{ border-color: var(--gold); color: var(--gold); }}
  .cdesc {{ font-size: 11.5px; color: var(--muted); line-height: 1.45; }}

  .pair {{
    display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 8px;
  }}
  .spr-box {{
    position: relative; border-radius: 9px; padding: 22px 4px 8px;
    background: var(--stage-bg); border: 1px solid rgba(255,255,255,0.14);
    text-align: center; cursor: pointer; overflow: hidden;
  }}
  .spr-box.hard-tint {{ box-shadow: inset 0 0 0 1px rgba(190,148,250,0.22); }}
  .spr-lbl {{
    position: absolute; top: 5px; left: 7px; font-size: 10.5px;
    background: rgba(16, 18, 26, 0.72); color: #f4ead6;
    padding: 1px 6px; border-radius: 4px; font-weight: 600;
  }}
  .spr-box img {{
    width: 100%; max-width: 176px; aspect-ratio: 1 / 1; height: auto;
    image-rendering: pixelated; image-rendering: crisp-edges; display: block; margin: 0 auto;
    transition: transform .15s;
  }}
  body.flipped .spr-box img {{ transform: scaleX(-1); }}
  .aoe-ring {{
    display: none; position: absolute; left: 50%; bottom: 10%;
    width: 78%; height: 22%; transform: translateX(-50%);
    border-radius: 50%; background: rgba(228, 58, 62, 0.34);
    border: 2px solid rgba(255, 122, 118, 0.88); pointer-events: none;
  }}
  body.show-aoe .aoe-ring {{ display: block; }}

  .card-foot {{
    display: flex; flex-wrap: wrap; align-items: center; gap: 6px; padding-top: 2px;
  }}
  .cmeta {{ font-size: 11px; color: #9ab0c4; }}
  .pick-btns {{ display: flex; gap: 5px; margin-left: auto; }}
  .pbtn {{
    min-height: 30px; padding: 4px 8px; border-radius: 6px;
    border: 1px solid #495b70; background: #26313e; color: #e8eef4;
    font-size: 11px; cursor: pointer; font-weight: 600;
  }}
  .pbtn.picked-n {{ background: var(--gold); color: var(--gold-dark); border-color: #ffe399; }}
  .pbtn.picked-h {{ background: var(--purple); color: #191324; border-color: #e2caff; }}

  /* Sections */
  .view-sec {{ display: none; }}
  .view-sec.active {{ display: block; }}

  /* Official Player Layout */
  .anim-layout {{ display: grid; grid-template-columns: 1.05fr 1fr; gap: 12px; }}
  .panel {{ background: var(--panel); border: 1px solid var(--border); border-radius: 12px; padding: 12px; }}
  .panel-hd {{ display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 6px; margin-bottom: 10px; }}
  .panel-title {{ font-size: 14.5px; font-weight: 700; color: var(--gold); }}
  .panel-meta {{ font-size: 11.5px; color: var(--muted); }}
  canvas {{
    image-rendering: pixelated; image-rendering: crisp-edges;
    border-radius: 9px; display: block; margin: 0 auto; max-width: 100%; height: auto;
  }}
  .dir-grid {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 6px; margin-top: 10px; }}
  .dir-cell {{
    border-radius: 8px; padding: 5px 2px; text-align: center; cursor: pointer;
    border: 2px solid transparent; background: var(--stage-bg);
  }}
  .dir-cell.selected {{ border-color: var(--gold); }}
  .dir-cell img {{ width: 100%; max-width: 78px; aspect-ratio: 1/1; image-rendering: pixelated; display: block; margin: 0 auto; }}
  .dir-cell .lbl {{ font-size: 10.5px; color: #f6ebd4; margin-top: 2px; font-weight: 600; }}
  .pat-list {{ display: grid; grid-template-columns: 1fr; gap: 6px; }}
  .pat-btn {{
    text-align: left; background: #242e39; border: 1px solid #3f5062; border-radius: 8px;
    padding: 9px 10px; color: var(--text); cursor: pointer;
  }}
  .pat-btn.active {{ border-color: var(--gold); background: #303a47; }}
  .pat-btn .pname {{ font-size: 13px; font-weight: 700; }}
  .pat-btn .pdesc {{ font-size: 11px; color: #a9bccf; margin-top: 3px; line-height: 1.4; }}
  .strip {{ display: flex; gap: 6px; overflow-x: auto; padding-top: 8px; }}
  .strip .fbox {{
    background: #26303b; border: 1px solid #445568; border-radius: 6px;
    padding: 4px; text-align: center; flex: 0 0 auto; cursor: pointer;
  }}
  .strip .fbox.cur {{ border-color: var(--gold); background: #333e4c; }}
  .strip .fbox img {{ width: 64px; height: 64px; image-rendering: pixelated; display: block; }}
  .strip .fbox span {{ font-size: 10px; color: #c4d2e0; }}

  /* Scale Stage Selector */
  .cand-pills {{ display: flex; flex-wrap: wrap; gap: 6px; margin-bottom: 10px; }}
  .ref-grid {{ display: grid; grid-template-columns: 1fr 1fr; gap: 12px; }}
  .ref-card {{ background: var(--panel); border: 1px solid var(--border); border-radius: 12px; padding: 12px; }}
  .ref-card img {{ width: 100%; height: auto; border-radius: 8px; display: block; margin-top: 8px; }}

  /* Fullscreen Mobile Swipe Lightbox */
  .lb {{
    display: none; position: fixed; inset: 0; z-index: 100;
    background: rgba(10, 12, 17, 0.96); flex-direction: column;
    padding: env(safe-area-inset-top, 10px) 10px env(safe-area-inset-bottom, 12px);
  }}
  .lb.open {{ display: flex; }}
  .lb-top {{ display: flex; align-items: center; justify-content: space-between; gap: 8px; padding: 6px 4px 8px; }}
  .lb-title {{ font-size: 15px; font-weight: 700; color: var(--gold); }}
  .lb-close {{
    min-width: 38px; min-height: 38px; border-radius: 8px;
    border: 1px solid #54667a; background: #26303d; color: #fff; font-size: 16px; cursor: pointer;
  }}
  .lb-body {{
    flex: 1; display: flex; flex-direction: column; align-items: center; justify-content: center;
    position: relative; overflow: hidden;
  }}
  .lb-stage {{
    width: 100%; max-width: 560px; display: flex; flex-direction: column; align-items: center; gap: 10px;
  }}
  .lb-nav {{
    position: absolute; top: 50%; transform: translateY(-50%);
    width: 38px; height: 52px; border-radius: 10px; border: 1px solid #4e6176;
    background: rgba(30, 38, 48, 0.84); color: #fff; font-size: 20px; cursor: pointer;
  }}
  .lb-prev {{ left: 4px; }}
  .lb-next {{ right: 4px; }}
  .lb-desc {{ font-size: 12px; color: #c4d2e0; text-align: center; max-width: 520px; line-height: 1.45; }}

  /* Mobile Responsive Rules (<= 740px) */
  @media (max-width: 740px) {{
    .wrap {{ padding: 10px 10px 44px; }}
    .hero {{ padding: 12px 11px; }}
    .hero h1 {{ font-size: 16px; }}
    .hero .sub {{ font-size: 11.5px; }}
    .stats {{ gap: 6px; }}
    .stat {{ flex: 1 1 calc(50% - 6px); font-size: 11px; padding: 5px 8px; }}
    .tabs {{ display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 6px; overflow-x: visible; }}
    .tab-btn {{ width: 100%; min-height: 36px; padding: 6px 6px; font-size: 12px; text-align: center; }}
    .toolbar {{ gap: 5px; padding: 8px; }}
    .tbtn {{ min-height: 32px; padding: 5px 8px; font-size: 11.5px; }}
    .sep {{ display: none; }}
    .sec-title {{ flex-direction: column; align-items: flex-start; gap: 2px; font-size: 13.5px; }}
    .grid {{ grid-template-columns: minmax(0, 1fr); gap: 10px; }}
    .anim-layout {{ grid-template-columns: minmax(0, 1fr); }}
    .ref-grid {{ grid-template-columns: minmax(0, 1fr); }}
    .ctitle {{ font-size: 13px; }}
    .ctag {{ margin-left: 0; }}
    .spr-box {{ padding: 20px 2px 6px; }}
    .spr-box img {{ max-width: 140px; }}
    .pick-bar {{ font-size: 11.5px; padding: 8px 10px; gap: 6px; }}
    .copy-btn {{ width: 100%; margin-left: 0; }}
    .lb-nav {{ width: 32px; height: 44px; font-size: 17px; }}
  }}
</style>
</head>
<body>
<div class="wrap">
  <div class="hero">
    <h1>ASTELLA · 1스테이지 보스 「마을 수호 석상」 통합 갤러리</h1>
    <div class="sub">
      휴대폰 · 태블릿 · PC 단독 실행 HTML (외부 이미지 불필요 · 100% 인라인) · 시안 4 확정본(보존) + 심화 5종(4-A~4-E) + 1차 시안 + 4방향/12패턴 애니 + 1:1 플레이어 스케일
    </div>
    <div class="stats">
      <div class="stat"><strong>10종</strong>전체 비교 시안 (노멀+하드)</div>
      <div class="stat"><strong>96 / 128</strong>노멀 96px · 대형 하드 128px</div>
      <div class="stat"><strong>24×24</strong>플레이어 1:1 밀도</div>
      <div class="stat"><strong>12종</strong>최종 4-C 패턴 애니</div>
    </div>
  </div>

  <div class="nav-wrap">
    <div class="tabs">
      <button class="tab-btn active" data-tab="compare">🏆 한눈에 비교 (10종)</button>
      <button class="tab-btn" data-tab="anim">🎬 최종 4-C · 4방향 &amp; 패턴</button>
      <button class="tab-btn" data-tab="scale">⚔️ 1:1 플레이어 스케일</button>
      <button class="tab-btn" data-tab="refs">🎨 공식 원화 기준</button>
    </div>
  </div>

  <!-- TAB 1: ALL PROPOSALS AT A GLANCE -->
  <section id="sec-compare" class="view-sec active">
    <div class="toolbar">
      <button class="tbtn active" data-filter="p4">⭐ 시안4 계열만 (6종)</button>
      <button class="tbtn" data-filter="all">📋 전체 보기 (10종)</button>
      <div class="sep"></div>
      <button class="tbtn bgbtn active" data-bg="#7a736e">석판</button>
      <button class="tbtn bgbtn" data-bg="#6f5235">흙길</button>
      <button class="tbtn bgbtn" data-bg="#4a6c42">잔디</button>
      <button class="tbtn bgbtn" data-bg="#222634">다크</button>
      <div class="sep"></div>
      <button class="tbtn" id="btnAoe">🔴 장판</button>
      <button class="tbtn" id="btnFlip">↔ 반전</button>
    </div>

    <div class="pick-bar">
      <span>내 선택 조합:</span>
      <span class="pick-chip" id="pickNormal">노멀: 최종 4-C</span>
      <span class="pick-chip" id="pickHard">하드: 최종 4-C</span>
      <button class="copy-btn" id="btnCopyPick">📋 선택 조합 복사</button>
    </div>

    <div id="compareRoot"></div>
  </section>

  <!-- TAB 2: OFFICIAL P4 4-DIR & 12 PATTERNS -->
  <section id="sec-anim" class="view-sec">
    <div class="toolbar">
      <button class="tbtn fbtn active" data-form="normal">🛡 노멀 · 마을 수호 석상</button>
      <button class="tbtn fbtn" data-form="hard">🪽 하드 · 거대 가고일</button>
      <div class="sep"></div>
      <button class="tbtn mbtn active" data-mode="idle">🧍 대기 4F</button>
      <button class="tbtn mbtn" data-mode="walk">🚶 이동 4F</button>
      <div class="sep"></div>
      <button class="tbtn active" id="btnPlay">▶ 재생</button>
      <button class="tbtn" id="btnStep">⏭ +1F</button>
      <button class="tbtn" id="btnAnimAoe">🔴 장판</button>
    </div>

    <div class="anim-layout">
      <div class="panel">
        <div class="panel-hd">
          <span class="panel-title" id="animTitle">노멀 · 대기 (Idle 4F)</span>
          <span class="panel-meta" id="animMeta">96×96 · 5fps</span>
        </div>
        <canvas id="animCanvas" width="320" height="320"></canvas>
        <div class="strip" id="frameStrip"></div>
        <div class="dir-grid" id="dirGrid"></div>
      </div>
      <div class="panel">
        <div class="panel-hd">
          <span class="panel-title" id="patTitle">노멀 시그니처 패턴 (6종)</span>
          <span class="panel-meta">탭하여 즉시 재생</span>
        </div>
        <div class="pat-list" id="patList"></div>
      </div>
    </div>
  </section>

  <!-- TAB 3: 1:1 PLAYER SCALE STAGE -->
  <section id="sec-scale" class="view-sec">
    <div class="panel">
      <div class="panel-hd">
        <span class="panel-title">⚔️ 24×24 세피리아 플레이어 4인 vs 보스 1:1 픽셀 배율 비교</span>
        <span class="panel-meta" id="scaleMeta">현재: 확정 시안4</span>
      </div>
      <div class="cand-pills" id="scalePills"></div>
      <canvas id="scaleCanvas" width="600" height="270"></canvas>
      <div style="font-size:11.5px;color:#9eb2c4;margin-top:8px;text-align:center;">
        플레이어(24×24 · 키 ~18px)와 보스(96×96)를 동일한 정수 배율(2×)로 배치한 실제 인게임 비율입니다.
      </div>
    </div>
  </section>

  <!-- TAB 4: OFFICIAL CONCEPT ART REFERENCE -->
  <section id="sec-refs" class="view-sec">
    <div class="ref-grid">
      <div class="ref-card">
        <div class="panel-title">1스테이지 노멀 공식 원화 (p1-s1-normal)</div>
        <div class="panel-meta">돌봉 + 마을 문장 방패 · 아이보리/남색/금장 석상</div>
        <img id="refNormalImg" alt="Stage 1 Normal Concept Art" />
      </div>
      <div class="ref-card">
        <div class="panel-title">1스테이지 하드 공식 원화 (p1-s1-hard)</div>
        <div class="panel-meta">40% 변신 · 가슴 태엽 코어 + 성문 부조 주먹 + 가고일 날개</div>
        <img id="refHardImg" alt="Stage 1 Hard Concept Art" />
      </div>
    </div>
  </section>
</div>

<!-- FULLSCREEN SWIPE LIGHTBOX -->
<div class="lb" id="lightbox">
  <div class="lb-top">
    <span class="lb-title" id="lbTitle">시안 상세</span>
    <button class="lb-close" id="lbClose">✕</button>
  </div>
  <div class="toolbar" style="margin-bottom:8px;justify-content:center;">
    <button class="tbtn lb-mode active" data-lm="both">노멀+하드</button>
    <button class="tbtn lb-mode" data-lm="normal">노멀 크게</button>
    <button class="tbtn lb-mode" data-lm="hard">하드 크게</button>
    <button class="tbtn lb-mode" data-lm="scale">1:1 스케일</button>
  </div>
  <div class="lb-body" id="lbTouchArea">
    <button class="lb-nav lb-prev" id="lbPrev">‹</button>
    <div class="lb-stage">
      <canvas id="lbCanvas" width="480" height="300"></canvas>
      <div class="lb-desc" id="lbDesc"></div>
    </div>
    <button class="lb-nav lb-next" id="lbNext">›</button>
  </div>
</div>

<script>
const DATA = {data_json};
const imgCache = new Map();
function getImg(src) {{
  if (!imgCache.has(src)) {{ const im = new Image(); im.src = src; imgCache.set(src, im); }}
  return imgCache.get(src);
}}

// Preload core sprites
DATA.candidates.forEach(c => {{ getImg(c.normal); getImg(c.hard); }});
DATA.heroes.forEach(h => getImg(h.src));
['normal','hard'].forEach(fk => {{
  const o = DATA.official[fk];
  DATA.dirs.forEach(d => {{ getImg(o.base[d.key]); o.idle[d.key].forEach(getImg); o.walk[d.key].forEach(getImg); }});
  o.patterns.forEach(p => {{ p.fr.forEach(getImg); p.br.forEach(getImg); }});
}});
if (DATA.refs.normal) document.getElementById('refNormalImg').src = DATA.refs.normal;
if (DATA.refs.hard)   document.getElementById('refHardImg').src   = DATA.refs.hard;

let ui = {{
  tab: 'compare',
  filter: 'p4',
  bg: '#7a736e',
  aoe: false,
  flip: false,
  pickN: '최종 4-C',
  pickH: '최종 4-C',
  scaleId: 'p4c_official',
  lbIdx: 0,
  lbMode: 'both',
}};

let anim = {{
  form: 'normal',
  mode: 'idle',
  patIdx: 0,
  dir: 'front_right',
  playing: true,
  aoe: false,
  frame: 0,
  lastTs: 0,
}};

// Tabs
document.querySelectorAll('.tab-btn').forEach(b => b.onclick = () => {{
  ui.tab = b.dataset.tab;
  document.querySelectorAll('.tab-btn').forEach(x => x.classList.toggle('active', x === b));
  document.querySelectorAll('.view-sec').forEach(s => s.classList.remove('active'));
  document.getElementById('sec-' + ui.tab).classList.add('active');
  if (ui.tab === 'scale') drawScaleStage();
  if (ui.tab === 'anim') rebuildAnimUI();
}});

// Compare Filters & BG
document.querySelectorAll('[data-filter]').forEach(b => b.onclick = () => {{
  ui.filter = b.dataset.filter;
  document.querySelectorAll('[data-filter]').forEach(x => x.classList.toggle('active', x === b));
  renderCompare();
}});
document.querySelectorAll('.bgbtn').forEach(b => b.onclick = () => {{
  ui.bg = b.dataset.bg;
  document.documentElement.style.setProperty('--stage-bg', ui.bg);
  document.querySelectorAll('.bgbtn').forEach(x => x.classList.toggle('active', x === b));
  if (ui.tab === 'scale') drawScaleStage();
  if (document.getElementById('lightbox').classList.contains('open')) drawLightbox();
}});
document.getElementById('btnAoe').onclick = e => {{
  ui.aoe = !ui.aoe;
  document.body.classList.toggle('show-aoe', ui.aoe);
  e.target.classList.toggle('active', ui.aoe);
}};
document.getElementById('btnFlip').onclick = e => {{
  ui.flip = !ui.flip;
  document.body.classList.toggle('flipped', ui.flip);
  e.target.classList.toggle('active', ui.flip);
}};
document.getElementById('btnCopyPick').onclick = async () => {{
  const txt = `1스테이지 보스 선택 — 노멀: ${{ui.pickN}} / 하드: ${{ui.pickH}}`;
  try {{ await navigator.clipboard.writeText(txt); document.getElementById('btnCopyPick').textContent = '✅ 복사됨!'; setTimeout(() => document.getElementById('btnCopyPick').textContent = '📋 선택 조합 복사', 1500); }}
  catch {{ alert(txt); }}
}};

function visibleCandidates() {{
  return ui.filter === 'p4' ? DATA.candidates.filter(c => c.group === 'p4') : DATA.candidates;
}}

function renderCompare() {{
  const root = document.getElementById('compareRoot');
  root.innerHTML = '';
  const groups = ui.filter === 'p4'
    ? [{{ title: '⭐ 시안 4 확정본(보존) & 심화 5종 (4-A ~ 4-E)', sub: '카드를 탭하면 휴대폰 전체화면 확대·스와이프 비교', items: DATA.candidates.filter(c => c.group === 'p4') }}]
    : [
        {{ title: '⭐ 시안 4 확정본(보존) & 심화 5종 (4-A ~ 4-E)', sub: '로얄 성광 백자 석상 방향', items: DATA.candidates.filter(c => c.group === 'p4') }},
        {{ title: '📦 1차 탐색 시안 보관 (#01 · #02 · #03 · #05)', sub: '초기 화풍 탐색본 참고용', items: DATA.candidates.filter(c => c.group === 'r1') }},
      ];

  groups.forEach(g => {{
    const h = document.createElement('div');
    h.className = 'sec-title';
    h.innerHTML = `${{g.title}} <span>${{g.sub}}</span>`;
    root.appendChild(h);

    const grid = document.createElement('div');
    grid.className = 'grid';
    g.items.forEach(c => {{
      const globalIdx = DATA.candidates.indexOf(c);
      const card = document.createElement('div');
      card.className = 'card' + (c.isOfficial ? ' official' : '');
      card.innerHTML = `
        <div class="card-hd">
          <span class="badge">${{c.code}}</span>
          <span class="ctitle">${{c.title}}</span>
          <span class="ctag">${{c.tag}}</span>
        </div>
        <div class="cdesc">${{c.desc}}</div>
        <div class="pair">
          <div class="spr-box" data-open="${{globalIdx}}" data-lm="normal">
            <span class="spr-lbl">노멀 ~${{c.normH}}px</span>
            <div class="aoe-ring"></div>
            <img src="${{c.normal}}" alt="${{c.code}} Normal" />
          </div>
          <div class="spr-box hard-tint" data-open="${{globalIdx}}" data-lm="hard">
            <span class="spr-lbl">하드 ~${{c.hardH}}px</span>
            <div class="aoe-ring"></div>
            <img src="${{c.hard}}" alt="${{c.code}} Hard" />
          </div>
        </div>
        <div class="card-foot">
          <span class="cmeta">노멀 ${{c.normColors}}색 · 하드 ${{c.hardColors}}색</span>
          <div class="pick-btns">
            <button class="pbtn ${{ui.pickN === c.code ? 'picked-n' : ''}}" data-pn="${{c.code}}">노멀 찜</button>
            <button class="pbtn ${{ui.pickH === c.code ? 'picked-h' : ''}}" data-ph="${{c.code}}">하드 찜</button>
            <button class="pbtn" data-open="${{globalIdx}}" data-lm="scale">1:1</button>
          </div>
        </div>`;
      grid.appendChild(card);
    }});
    root.appendChild(grid);
  }});

  root.querySelectorAll('[data-open]').forEach(el => el.onclick = () => {{
    ui.lbIdx = parseInt(el.dataset.open, 10);
    ui.lbMode = el.dataset.lm || 'both';
    openLightbox();
  }});
  root.querySelectorAll('[data-pn]').forEach(el => el.onclick = e => {{
    e.stopPropagation();
    ui.pickN = el.dataset.pn;
    document.getElementById('pickNormal').textContent = '노멀: ' + ui.pickN;
    renderCompare();
  }});
  root.querySelectorAll('[data-ph]').forEach(el => el.onclick = e => {{
    e.stopPropagation();
    ui.pickH = el.dataset.ph;
    document.getElementById('pickHard').textContent = '하드: ' + ui.pickH;
    renderCompare();
  }});
}}

// Lightbox
function openLightbox() {{
  document.getElementById('lightbox').classList.add('open');
  document.querySelectorAll('.lb-mode').forEach(b => b.classList.toggle('active', b.dataset.lm === ui.lbMode));
  drawLightbox();
}}
function closeLightbox() {{ document.getElementById('lightbox').classList.remove('open'); }}
document.getElementById('lbClose').onclick = closeLightbox;
document.getElementById('lbPrev').onclick = () => {{ ui.lbIdx = (ui.lbIdx - 1 + DATA.candidates.length) % DATA.candidates.length; drawLightbox(); }};
document.getElementById('lbNext').onclick = () => {{ ui.lbIdx = (ui.lbIdx + 1) % DATA.candidates.length; drawLightbox(); }};
document.querySelectorAll('.lb-mode').forEach(b => b.onclick = () => {{
  ui.lbMode = b.dataset.lm;
  document.querySelectorAll('.lb-mode').forEach(x => x.classList.toggle('active', x === b));
  drawLightbox();
}});

// Touch swipe inside lightbox for phone!
let touchX0 = null;
const lbArea = document.getElementById('lbTouchArea');
lbArea.addEventListener('touchstart', e => {{ touchX0 = e.touches[0].clientX; }}, {{ passive: true }});
lbArea.addEventListener('touchend', e => {{
  if (touchX0 === null) return;
  const dx = e.changedTouches[0].clientX - touchX0;
  touchX0 = null;
  if (Math.abs(dx) > 42) {{
    ui.lbIdx = dx < 0 ? (ui.lbIdx + 1) % DATA.candidates.length : (ui.lbIdx - 1 + DATA.candidates.length) % DATA.candidates.length;
    drawLightbox();
  }}
}}, {{ passive: true }});

function drawBossVsParty(ctx, W, H, c, nIm, hIm, S) {{
  ctx.imageSmoothingEnabled = false;
  ctx.fillStyle = '#4a6c42'; ctx.fillRect(0, 0, W, H);
  ctx.fillStyle = ui.bg === '#4a6c42' ? '#6f5235' : ui.bg;
  ctx.fillRect(14, 14, W - 28, H - 28);
  ctx.strokeStyle = '#d8ae52'; ctx.lineWidth = 2;
  ctx.strokeRect(14, 14, W - 28, H - 28);

  const nsz = c.normSize || 96, nfy = c.normFy || 86;
  const hsz = c.hardSize || 96, hfy = c.hardFy || 86;
  const by = Math.floor(H * 0.84);
  const nx = Math.floor(W * 0.31), hx = Math.floor(W * 0.68);
  ctx.fillStyle = 'rgba(20,16,28,0.34)';
  ctx.beginPath(); ctx.ellipse(nx, by, (nsz*0.24)*S, 5*S, 0, 0, Math.PI*2); ctx.fill();
  ctx.beginPath(); ctx.ellipse(hx, by, (hsz*0.28)*S, 6*S, 0, 0, Math.PI*2); ctx.fill();
  if (nIm.complete) ctx.drawImage(nIm, nx - (nsz/2)*S, by - nfy*S, nsz*S, nsz*S);
  if (hIm.complete) {{
    ctx.save(); ctx.translate(hx + (hsz/2)*S, by - hfy*S); ctx.scale(-1, 1);
    ctx.drawImage(hIm, 0, 0, hsz*S, hsz*S); ctx.restore();
  }}
  const hxs = [W*0.09, W*0.17, W*0.47, W*0.91];
  const hys = [by+2, by+10, by+8, by+2];
  DATA.heroes.forEach((h, i) => {{
    const hi = getImg(h.src);
    ctx.fillStyle = 'rgba(20,16,28,0.36)';
    ctx.beginPath(); ctx.ellipse(hxs[i], hys[i], 6*S, 2*S, 0, 0, Math.PI*2); ctx.fill();
    if (hi.complete) ctx.drawImage(hi, Math.round(hxs[i] - 12*S), Math.round(hys[i] - 21*S), 24*S, 24*S);
  }});
}}

function drawLightbox() {{
  const c = DATA.candidates[ui.lbIdx];
  document.getElementById('lbTitle').textContent = `[${{c.code}}] ${{c.title}}`;
  document.getElementById('lbDesc').textContent = `${{c.desc}} (노멀 ~${{c.normH}}px · ${{c.normColors}}색 / 하드 ~${{c.hardH}}px · ${{c.hardColors}}색)`;
  const cv = document.getElementById('lbCanvas');
  const ctx = cv.getContext('2d');
  const nIm = getImg(c.normal), hIm = getImg(c.hard);
  if (!nIm.complete || !hIm.complete) {{ nIm.onload = drawLightbox; hIm.onload = drawLightbox; }}

  ctx.imageSmoothingEnabled = false;
  if (ui.lbMode === 'scale') {{
    cv.width = 560; cv.height = 280;
    drawBossVsParty(ctx, 560, 280, c, nIm, hIm, 2);
  }} else if (ui.lbMode === 'both') {{
    cv.width = 480; cv.height = 270;
    ctx.fillStyle = ui.bg; ctx.fillRect(0, 0, 480, 270);
    const nsz = (c.normSize || 96) * 1.8, hsz = (c.hardSize || 96) * 1.8;
    const by = 240;
    ctx.fillStyle = 'rgba(20,16,28,0.32)';
    ctx.beginPath(); ctx.ellipse(120, by, 44, 11, 0, 0, Math.PI*2); ctx.fill();
    ctx.beginPath(); ctx.ellipse(340, by, 62, 14, 0, 0, Math.PI*2); ctx.fill();
    if (nIm.complete) ctx.drawImage(nIm, Math.round(120 - nsz/2), Math.round(by - (c.normFy||86)*1.8), Math.round(nsz), Math.round(nsz));
    if (hIm.complete) ctx.drawImage(hIm, Math.round(340 - hsz/2), Math.round(by - (c.hardFy||86)*1.8), Math.round(hsz), Math.round(hsz));
    ctx.fillStyle = '#f4e6c8'; ctx.font = 'bold 12px sans-serif';
    ctx.fillText(`노멀 ~${{c.normH}}px`, 82, 22);
    ctx.fillText(`하드 ~${{c.hardH}}px`, 306, 22);
  }} else {{
    cv.width = 320; cv.height = 320;
    ctx.fillStyle = ui.bg; ctx.fillRect(0, 0, 320, 320);
    ctx.fillStyle = 'rgba(20,16,28,0.32)';
    ctx.beginPath(); ctx.ellipse(160, 282, 76, 18, 0, 0, Math.PI*2); ctx.fill();
    const im = ui.lbMode === 'normal' ? nIm : hIm;
    if (im.complete) ctx.drawImage(im, 16, 16, 288, 288);
  }}
}}

// Tab 3: Scale Stage
function buildScalePills() {{
  const box = document.getElementById('scalePills');
  box.innerHTML = '';
  DATA.candidates.forEach(c => {{
    const b = document.createElement('button');
    b.className = 'tbtn' + (c.id === ui.scaleId ? ' active' : '');
    b.textContent = c.code;
    b.onclick = () => {{ ui.scaleId = c.id; buildScalePills(); drawScaleStage(); }};
    box.appendChild(b);
  }});
}}
function drawScaleStage() {{
  const c = DATA.candidates.find(x => x.id === ui.scaleId) || DATA.candidates[0];
  document.getElementById('scaleMeta').textContent = `현재: ${{c.code}} (노멀 ~${{c.normH}}px / 하드 ~${{c.hardH}}px)`;
  const cv = document.getElementById('scaleCanvas');
  cv.width = 620; cv.height = 290;
  const ctx = cv.getContext('2d');
  const nIm = getImg(c.normal), hIm = getImg(c.hard);
  if (!nIm.complete || !hIm.complete) {{ nIm.onload = drawScaleStage; hIm.onload = drawScaleStage; }}
  drawBossVsParty(ctx, cv.width, cv.height, c, nIm, hIm, 2);
}}

// Tab 2: Official 4-C Animation Player
function currentAnimSpec() {{
  const f = DATA.official[anim.form];
  if (anim.mode === 'idle') return {{ list: f.idle[anim.dir], mirror: false, fps: 5, size: f.nativeSize, fy: f.footY, title: `${{f.ko}} · 대기 4F` }};
  if (anim.mode === 'walk') return {{ list: f.walk[anim.dir], mirror: false, fps: 6, size: f.nativeSize, fy: f.footY, title: `${{f.ko}} · 이동 4F` }};
  const p = f.patterns[anim.patIdx];
  const isBack = (anim.dir === 'back_left' || anim.dir === 'back_right');
  const mirror = (anim.dir === 'front_left' || anim.dir === 'back_left');
  return {{ list: isBack ? p.br : p.fr, mirror, fps: p.fps, size: f.patSize, fy: f.patFootY, title: `${{f.ko}} · ${{p.ko}}` }};
}}

function rebuildAnimUI() {{
  const f = DATA.official[anim.form];
  const dg = document.getElementById('dirGrid');
  dg.innerHTML = '';
  DATA.dirs.forEach(d => {{
    const cell = document.createElement('div');
    cell.className = 'dir-cell' + (anim.dir === d.key ? ' selected' : '');
    cell.innerHTML = `<img src="${{f.base[d.key]}}" /><div class="lbl">${{d.ko}}</div>`;
    cell.onclick = () => {{ anim.dir = d.key; rebuildAnimUI(); }};
    dg.appendChild(cell);
  }});
  document.getElementById('patTitle').textContent = (anim.form === 'normal' ? '노멀' : '하드') + ' 시그니처 패턴 (6종 · 128×128)';
  const pl = document.getElementById('patList');
  pl.innerHTML = '';
  f.patterns.forEach((p, idx) => {{
    const btn = document.createElement('button');
    btn.className = 'pat-btn' + (anim.mode === 'pattern' && anim.patIdx === idx ? ' active' : '');
    btn.innerHTML = `<div class="pname">${{idx + 1}}. ${{p.ko}} <span style="color:#9eb6c8;font-weight:400;">(${{p.fr.length}}F · ${{p.fps}}fps)</span></div><div class="pdesc">${{p.desc}}</div>`;
    btn.onclick = () => {{
      anim.mode = 'pattern'; anim.patIdx = idx; anim.frame = 0;
      document.querySelectorAll('.mbtn').forEach(x => x.classList.remove('active'));
      rebuildAnimUI();
    }};
    pl.appendChild(btn);
  }});
  const cur = currentAnimSpec();
  document.getElementById('animTitle').textContent = cur.title;
  document.getElementById('animMeta').textContent = `${{cur.size}}×${{cur.size}} · ${{cur.list.length}}F · ${{cur.fps}}fps`;
  const st = document.getElementById('frameStrip');
  st.innerHTML = '';
  cur.list.forEach((src, fi) => {{
    const box = document.createElement('div');
    box.className = 'fbox' + (fi === (anim.frame % cur.list.length) ? ' cur' : '');
    box.innerHTML = `<img src="${{src}}" style="${{cur.mirror ? 'transform:scaleX(-1);' : ''}}" /><span>F${{fi}}</span>`;
    box.onclick = () => {{ anim.playing = false; anim.frame = fi; document.getElementById('btnPlay').textContent = '⏸ 정지'; document.getElementById('btnPlay').classList.remove('active'); rebuildAnimUI(); }};
    st.appendChild(box);
  }});
}}

document.querySelectorAll('.fbtn').forEach(b => b.onclick = () => {{
  anim.form = b.dataset.form; anim.frame = 0;
  document.querySelectorAll('.fbtn').forEach(x => x.classList.remove('active','hard-active'));
  b.classList.add(anim.form === 'hard' ? 'hard-active' : 'active');
  rebuildAnimUI();
}});
document.querySelectorAll('.mbtn').forEach(b => b.onclick = () => {{
  anim.mode = b.dataset.mode; anim.frame = 0;
  document.querySelectorAll('.mbtn').forEach(x => x.classList.remove('active'));
  b.classList.add('active'); rebuildAnimUI();
}});
document.getElementById('btnPlay').onclick = e => {{
  anim.playing = !anim.playing;
  e.target.textContent = anim.playing ? '▶ 재생' : '⏸ 정지';
  e.target.classList.toggle('active', anim.playing);
}};
document.getElementById('btnStep').onclick = () => {{
  anim.playing = false; document.getElementById('btnPlay').textContent = '⏸ 정지';
  document.getElementById('btnPlay').classList.remove('active'); anim.frame++; rebuildAnimUI();
}};
document.getElementById('btnAnimAoe').onclick = e => {{ anim.aoe = !anim.aoe; e.target.classList.toggle('active', anim.aoe); }};

const animCv = document.getElementById('animCanvas');
const animCtx = animCv.getContext('2d');

function tick(ts) {{
  if (ui.tab === 'anim') {{
    const cur = currentAnimSpec();
    if (anim.playing && ts - anim.lastTs >= 1000 / Math.max(cur.fps, 1)) {{
      anim.lastTs = ts;
      anim.frame = (anim.frame + 1) % cur.list.length;
      document.querySelectorAll('#frameStrip .fbox').forEach((el, i) => el.classList.toggle('cur', i === anim.frame));
    }}
    animCtx.imageSmoothingEnabled = false;
    animCtx.fillStyle = ui.bg;
    animCtx.fillRect(0, 0, animCv.width, animCv.height);
    const drawSz = cur.size <= 96 ? 288 : (cur.size <= 128 ? 256 : 288);
    const ox = Math.floor((animCv.width - drawSz) / 2);
    const oy = Math.floor((animCv.height - drawSz) / 2);
    const footRatio = cur.fy / cur.size;
    if (anim.aoe) {{
      animCtx.fillStyle = 'rgba(225,58,62,0.34)'; animCtx.strokeStyle = 'rgba(255,118,112,0.9)'; animCtx.lineWidth = 2;
      animCtx.beginPath(); animCtx.ellipse(animCv.width/2, oy + drawSz*footRatio, drawSz*0.42, drawSz*0.13, 0, 0, Math.PI*2); animCtx.fill(); animCtx.stroke();
    }}
    animCtx.fillStyle = 'rgba(20,16,28,0.32)';
    animCtx.beginPath(); animCtx.ellipse(animCv.width/2, oy + drawSz*footRatio, drawSz*0.24, drawSz*0.06, 0, 0, Math.PI*2); animCtx.fill();
    const im = getImg(cur.list[anim.frame % cur.list.length]);
    if (im.complete) {{
      animCtx.save();
      if (cur.mirror) {{ animCtx.translate(animCv.width, 0); animCtx.scale(-1, 1); }}
      animCtx.drawImage(im, ox, oy, drawSz, drawSz);
      animCtx.restore();
    }}
  }}
  requestAnimationFrame(tick);
}}

renderCompare();
buildScalePills();
rebuildAnimUI();
requestAnimationFrame(tick);
</script>
</body>
</html>
"""

    targets = [
        REPO_ROOT / "보스_리소스_통합갤러리.html",
        REPO_ROOT / "Boss-Production" / "index.html",
        STAGE1_ROOT / "보스_리소스_통합갤러리.html",
    ]
    for tp in targets:
        tp.parent.mkdir(parents=True, exist_ok=True)
        tp.write_text(html, encoding="utf-8")
        print(f"Saved unified mobile+PC gallery: {tp} ({tp.stat().st_size / 1024:.1f} KB)")


if __name__ == "__main__":
    main()
