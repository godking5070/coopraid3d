"""
Astella Part 1 — Confirmed Normal (96px) vs Confirmed Hard (128px) Front-Facing 1:1 Comparison Builder
Highlights Stage 6 Janus Unified Set 3 (Platinum Gale-Astrolabe Twins) with BOTH Alpha & Omega facing
front-right (unmirrored) side-by-side with Confirmed Normal Alpha & Normal Omega at exact 1:1 pixel ratio,
plus the complete Part 1 All 7 Bosses Confirmed Normal vs Confirmed Hard lineup!

Outputs:
  - Boss-Production/Part1-AllBosses-Sephiria/Proposals-Hard-5Designs/Sheets/Compare_s6_janus_Set3_NormalVsHard_Front.png
  - Boss-Production/Part1-AllBosses-Sephiria/Proposals-Hard-5Designs/Preview-All7Bosses-Confirmed-NormalVsHard.png
  - Boss-Production/Part1-AllBosses-Sephiria/Proposals-Hard-5Designs/confirmed_normal_vs_hard.html
  - <repo_root>/보스_최종확정_노멀하드_비교갤러리.html
"""
from __future__ import annotations

import base64
import io
import json
import sys
from pathlib import Path
from PIL import Image, ImageDraw

REPO_ROOT = Path(__file__).resolve().parents[3]
S1_TOOLS = REPO_ROOT / "Boss-Production" / "Stage1-Guardian-Sephiria" / "tools"
PART1_TOOLS = REPO_ROOT / "Boss-Production" / "Part1-AllBosses-Sephiria" / "tools"
sys.path.insert(0, str(S1_TOOLS))
sys.path.insert(0, str(PART1_TOOLS))

import build_stage1_5proposals as p5
import build_all7_hard_5proposals as mh

OUT_ROOT = REPO_ROOT / "Boss-Production" / "Part1-AllBosses-Sephiria" / "Proposals-Hard-5Designs"
SET3_SHEET = OUT_ROOT / "Sheets" / "Compare_s6_janus_Set3_NormalVsHard_Front.png"
ALL7_SHEET = OUT_ROOT / "Preview-All7Bosses-Confirmed-NormalVsHard.png"
HTML_PATHS = [
    OUT_ROOT / "confirmed_normal_vs_hard.html",
    REPO_ROOT / "보스_최종확정_노멀하드_비교갤러리.html",
]

CONFIRMED_7 = [
    {
        "stage": "Stage 1", "slug": "s1_guardian",
        "ko": "마을의 수호자", "en": "Village Guardian", "arena": "마을 광장", "accent": "#f0c869",
        "norm_pick": "시안 E · 중장 문지기형",
        "norm_path": REPO_ROOT / "Boss-Production/Stage1-Guardian-Sephiria/01_normal/Native-96px/01_normal_front_right.png",
        "hard_pick": "시안 E · 고대 봉쇄 거신",
        "hard_path": OUT_ROOT / "Native-128px/s1_guardian/s1_guardian_hard_prop_E.png",
    },
    {
        "stage": "Stage 2", "slug": "s2_flora",
        "ko": "플로라 기어", "en": "Flora Gear", "arena": "기억의 유리 온실", "accent": "#5cd6c8",
        "norm_pick": "시안 C · 수정 유리온실 여왕",
        "norm_path": REPO_ROOT / "Boss-Production/Stage2-FloraGear-Sephiria/01_normal/Native-96px/s2_flora_normal_front_right.png",
        "hard_pick": "시안 C · 황금 태엽 거미여왕",
        "hard_path": OUT_ROOT / "Native-128px/s2_flora/s2_flora_hard_prop_C.png",
    },
    {
        "stage": "Stage 3", "slug": "s3_campanella",
        "ko": "캄파넬라", "en": "Campanella", "arena": "침묵의 종루", "accent": "#8cb8ff",
        "norm_pick": "시안 E · 성가대 오르간종",
        "norm_path": REPO_ROOT / "Boss-Production/Stage3-Campanella-Sephiria/01_normal/Native-96px/s3_campanella_normal_front_right.png",
        "hard_pick": "시안 C · 천문 대성당 오르간종",
        "hard_path": OUT_ROOT / "Native-128px/s3_campanella/s3_campanella_hard_prop_C.png",
    },
    {
        "stage": "Stage 4", "slug": "s4_marionette",
        "ko": "마리오네트", "en": "Marionette", "arena": "버려진 오페라 극장", "accent": "#c896ff",
        "norm_pick": "시안 D · 암막 극장 귀족",
        "norm_path": REPO_ROOT / "Boss-Production/Stage4-Marionette-Sephiria/01_normal/Native-96px/s4_marionette_normal_front_right.png",
        "hard_pick": "기존 하드 유지 (각성 인형사)",
        "hard_path": REPO_ROOT / "Boss-Production/Stage4-Marionette-Sephiria/02_hard/Native-128px/s4_marionette_hard_front_right.png",
    },
    {
        "stage": "Stage 5", "slug": "s5_justitia",
        "ko": "유스티티아", "en": "Justitia", "arena": "성채 재판소", "accent": "#ff9e8a",
        "norm_pick": "시안 C · 성광 대법관",
        "norm_path": REPO_ROOT / "Boss-Production/Stage5-Justitia-Sephiria/01_normal/Native-96px/s5_justitia_normal_front_right.png",
        "hard_pick": "시안 D · 대성당 아치날개 군주 (보관 시안 D 업그레이드)",
        "hard_path": OUT_ROOT / "Native-128px/s5_justitia/s5_justitia_hard_prop_D.png",
    },
    {
        "stage": "Stage 6-A", "slug": "s6_alpha",
        "ko": "야누스 · 알파 (방패)", "en": "Janus Alpha", "arena": "시계탑 정문", "accent": "#76d0ff",
        "norm_pick": "시안 A · 시계탑 육각 수문장",
        "norm_path": REPO_ROOT / "Boss-Production/Stage6-JanusAlpha-Sephiria/01_normal/Native-96px/s6_alpha_normal_front_right.png",
        "hard_pick": "통일 세트 3 · 백금 천구 대방패 거신",
        "hard_path": OUT_ROOT / "Twin-Janus-Unified/Native-128px/s6_unified3_alpha.png",
    },
    {
        "stage": "Stage 6-B", "slug": "s6_omega",
        "ko": "야누스 · 오메가 (창)", "en": "Janus Omega", "arena": "시계탑 정문", "accent": "#a898ff",
        "norm_pick": "시안 A · 열쇠창 기동 기사",
        "norm_path": REPO_ROOT / "Boss-Production/Stage6-JanusOmega-Sephiria/01_normal/Native-96px/s6_omega_normal_front_right.png",
        "hard_pick": "통일 세트 3 · 백금 질풍 용기사 창병 (스피드형)",
        "hard_path": OUT_ROOT / "Twin-Janus-Unified/Native-128px/s6_unified3_omega.png",
    },
]


def img_to_b64(im: Image.Image) -> str:
    buf = io.BytesIO()
    im.save(buf, format="PNG")
    return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode("ascii")


def build_janus_set3_front_sheet(records: list[dict], hero_im: Image.Image):
    """Dedicated crisp 2x & 1:1 comparison sheet for Stage 6 Janus Unified Set 3 (ALL facing front-right!)."""
    alpha = next(r for r in records if r["slug"] == "s6_alpha")
    omega = next(r for r in records if r["slug"] == "s6_omega")

    f_title = p5.load_font(23, bold=True)
    f_sub   = p5.load_font(13, bold=False)
    f_sec   = p5.load_font(16, bold=True)
    f_tag   = p5.load_font(12, bold=True)
    f_sm    = p5.load_font(12, bold=False)

    W, H = 1320, 880
    im = Image.new("RGBA", (W, H), (14, 17, 25, 255))
    d = ImageDraw.Draw(im)

    d.text((22, 16), "ASTELLA · Stage 6 「야누스 통일 세트 3 (백금 질풍 천구 쌍둥이)」 노멀 vs 하드 정면 1:1 비교", fill=(246, 214, 124, 255), font=f_title)
    d.text((22, 48), "알파(방패) · 오메가(창) 모두 정면 우향(앞을 바라보는 원본 시점) 통일 · 노멀 96×96 vs 하드 128×128 vs 플레이어 24×24 정확히 1:1 픽셀 비율 (2× 확대)", fill=(172, 200, 226, 255), font=f_sub)

    # Exact 2x scale: Normal 96 -> 192 (foot_y 86 -> 172), Hard 128 -> 256 (foot_y 118 -> 236), Hero 24 -> 48 (foot ~22 -> 44)
    na2 = alpha["norm_im"].resize((192, 192), Image.Resampling.NEAREST)
    no2 = omega["norm_im"].resize((192, 192), Image.Resampling.NEAREST)
    ha2 = alpha["hard_im"].resize((256, 256), Image.Resampling.NEAREST)
    ho2 = omega["hard_im"].resize((256, 256), Image.Resampling.NEAREST)
    h2  = hero_im.resize((48, 48), Image.Resampling.NEAREST)

    # Row 1: Side-by-side Individual Evolution (Alpha Left, Omega Right — BOTH facing front-right!)
    y1 = 84
    card_w, card_h = 630, 366
    for ci, (rec, n2, hd2, col_acc, role) in enumerate([
        (alpha, na2, ha2, (118, 208, 255, 255), "Stage 6-A · 알파 (중장 방패 거신)"),
        (omega, no2, ho2, (186, 158, 255, 255), "Stage 6-B · 오메가 (스피드 돌격 창기사)"),
    ]):
        x0 = 20 + ci * (card_w + 20)
        d.rounded_rectangle([x0, y1, x0 + card_w, y1 + card_h], radius=14, fill=(22, 27, 39, 255), outline=(88, 108, 142, 255), width=2)
        d.text((x0 + 16, y1 + 12), role, fill=col_acc, font=f_sec)
        d.text((x0 + 16, y1 + 36), f"노멀: {rec['norm_pick']}  ▶  하드: {rec['hard_pick']}", fill=(214, 226, 244, 255), font=f_sm)

        sx0, sy0, sw, sh = x0 + 14, y1 + 62, card_w - 28, 288
        d.rounded_rectangle([sx0, sy0, sx0 + sw, sy0 + sh], radius=10, fill=(84, 80, 76, 255), outline=(124, 118, 112, 255))
        gy = sy0 + 252
        d.line([(sx0 + 14, gy), (sx0 + sw - 14, gy)], fill=(66, 62, 60, 255), width=1)
        d.ellipse([sx0 + 44, gy - 9, sx0 + 166, gy + 9], fill=(54, 50, 48, 255))
        d.ellipse([sx0 + 266, gy - 12, sx0 + 454, gy + 12], fill=(52, 48, 46, 255))
        d.ellipse([sx0 + 520, gy - 6, sx0 + 572, gy + 6], fill=(54, 50, 48, 255))

        # Paste at exact same ground line gy (NO mirror on Omega!)
        im.alpha_composite(n2, (sx0 + 10, gy - 172))
        d.text((sx0 + 204, gy - 98), "▶", fill=(246, 214, 124, 255), font=f_title)
        im.alpha_composite(hd2, (sx0 + 234, gy - 236))
        im.alpha_composite(h2, (sx0 + 522, gy - 44))

        d.text((sx0 + 54, sy0 + 264), "확정 노멀 (96px)", fill=(224, 232, 246, 255), font=f_sm)
        d.text((sx0 + 306, sy0 + 264), "통일 세트 3 하드 (128px)", fill=(250, 224, 146, 255), font=f_sm)
        d.text((sx0 + 518, sy0 + 264), "유저 1:1", fill=(208, 238, 216, 255), font=f_sm)

    # Row 2: Full Twin Lineup Comparison (Normal Duo vs Hard Set 3 Duo — ALL facing front-right!)
    y2 = 468
    bh = 392
    d.rounded_rectangle([20, y2, W - 20, y2 + bh], radius=14, fill=(22, 27, 39, 255), outline=(104, 224, 184, 255), width=2)
    d.rounded_rectangle([36, y2 + 14, 182, y2 + 40], radius=7, fill=(104, 232, 186, 255))
    d.text((46, y2 + 18), "세트 동시 비교 (정면)", fill=(14, 22, 20, 255), font=f_tag)
    d.text((196, y2 + 15), "노멀 야누스 쌍둥이(96px)  ▶  하드 통일 세트 3 쌍둥이(128px)  ·  알파/오메가 모두 정면 우향 배치", fill=(248, 244, 236, 255), font=f_sec)

    sx0, sy0, sw, sh = 36, y2 + 54, W - 72, 320
    d.rounded_rectangle([sx0, sy0, sx0 + sw, sy0 + sh], radius=10, fill=(84, 80, 76, 255), outline=(126, 120, 114, 255))
    gy = sy0 + 276
    d.line([(sx0 + 16, gy), (sx0 + sw - 16, gy)], fill=(66, 62, 60, 255), width=1)

    # Divider between Normal Duo (left) and Hard Set 3 Duo (right)
    div_x = sx0 + 468
    d.line([(div_x, sy0 + 14), (div_x, sy0 + sh - 14)], fill=(116, 112, 108, 255), width=2)
    d.text((div_x - 10, sy0 + 146), "▶", fill=(246, 214, 124, 255), font=f_title)

    # Left: Normal Alpha + Normal Omega (both facing right!) + Hero
    d.text((sx0 + 20, sy0 + 12), "확정 노멀 세트 (96×96 · 시안 A + A)", fill=(230, 236, 246, 255), font=f_tag)
    d.ellipse([sx0 + 58, gy - 9, sx0 + 182, gy + 9], fill=(54, 50, 48, 255))
    d.ellipse([sx0 + 244, gy - 9, sx0 + 368, gy + 9], fill=(54, 50, 48, 255))
    d.ellipse([sx0 + 392, gy - 6, sx0 + 444, gy + 6], fill=(54, 50, 48, 255))
    im.alpha_composite(na2, (sx0 + 24, gy - 172))
    im.alpha_composite(no2, (sx0 + 210, gy - 172))
    im.alpha_composite(h2,  (sx0 + 394, gy - 44))
    d.text((sx0 + 82, sy0 + 290), "노멀 알파", fill=(166, 220, 255, 255), font=f_sm)
    d.text((sx0 + 266, sy0 + 290), "노멀 오메가", fill=(214, 194, 255, 255), font=f_sm)
    d.text((sx0 + 396, sy0 + 290), "유저", fill=(208, 238, 216, 255), font=f_sm)

    # Right: Hard Set 3 Alpha + Hard Set 3 Omega (BOTH facing front-right!) + Hero
    rx = div_x + 28
    d.text((rx + 12, sy0 + 12), "확정 하드 통일 세트 3 (128×128 · 백금 질풍 천구 쌍둥이 · 전원 정면 우향)", fill=(250, 224, 146, 255), font=f_tag)
    d.ellipse([rx + 56, gy - 12, rx + 244, gy + 12], fill=(52, 48, 46, 255))
    d.ellipse([rx + 364, gy - 12, rx + 566, gy + 12], fill=(52, 48, 46, 255))
    d.ellipse([rx + 648, gy - 6, rx + 700, gy + 6], fill=(54, 50, 48, 255))
    im.alpha_composite(ha2, (rx + 24, gy - 236))
    im.alpha_composite(ho2, (rx + 332, gy - 236))
    im.alpha_composite(h2,  (rx + 650, gy - 44))
    d.text((rx + 88, sy0 + 290), "하드 알파 (중장 방패)", fill=(154, 218, 255, 255), font=f_sm)
    d.text((rx + 396, sy0 + 290), "하드 오메가 (스피드 창 · 정면)", fill=(214, 188, 255, 255), font=f_sm)
    d.text((rx + 650, sy0 + 290), "유저 1:1", fill=(208, 238, 216, 255), font=f_sm)

    SET3_SHEET.parent.mkdir(parents=True, exist_ok=True)
    im.convert("RGB").save(SET3_SHEET)
    print(f"Saved Stage 6 Set 3 Front Comparison Sheet: {SET3_SHEET} ({W}x{H})")


def build_all7_confirmed_sheet(records: list[dict], hero_im: Image.Image):
    """Master 7-boss Confirmed Normal (96px) vs Confirmed Hard (128px) lineup (ALL facing front-right!)."""
    f_title = p5.load_font(23, bold=True)
    f_sub   = p5.load_font(13, bold=False)
    f_card  = p5.load_font(15, bold=True)
    f_sm    = p5.load_font(11.5, bold=False)

    cols = 2
    cw, ch = 640, 274
    pad = 16
    top_h = 84
    rows = 4
    W = pad + cols * (cw + pad)
    H = top_h + rows * (ch + pad) + 12

    im = Image.new("RGBA", (W, H), (14, 17, 25, 255))
    d = ImageDraw.Draw(im)
    d.text((20, 14), "ASTELLA Part 1 · 전체 7종 보스 최종 확정 라인업 (노멀 96px ▶ 하드 128px · 전원 정면 우향 1:1)", fill=(246, 214, 124, 255), font=f_title)
    d.text((20, 48), "확정 조합: S1(E→E) · S2(C→C) · S3(E→C) · S4(D→기존하드) · S5(C→보관D업글 D) · S6-A/B(A→통일세트3 백금질풍천구)", fill=(172, 200, 226, 255), font=f_sub)

    h15 = hero_im.resize((36, 36), Image.Resampling.NEAREST)

    for idx, rec in enumerate(records):
        r, c = divmod(idx, cols)
        x0 = pad + c * (cw + pad)
        y0 = top_h + r * (ch + pad)
        is_s6 = rec["slug"] in ("s6_alpha", "s6_omega")
        outl = (104, 224, 184, 255) if is_s6 else (78, 96, 128, 255)
        d.rounded_rectangle([x0, y0, x0 + cw, y0 + ch], radius=12, fill=(22, 27, 39, 255), outline=outl, width=2 if is_s6 else 1)

        d.text((x0 + 14, y0 + 10), f"{rec['stage']} · {rec['ko']} ({rec['en']})", fill=(248, 244, 236, 255), font=f_card)
        d.text((x0 + 14, y0 + 34), f"노멀: {rec['norm_pick']}   ▶   하드: {rec['hard_pick']}", fill=(172, 202, 232, 255), font=f_sm)

        sx0, sy0, sw, sh = x0 + 14, y0 + 58, cw - 28, 202
        d.rounded_rectangle([sx0, sy0, sx0 + sw, sy0 + sh], radius=9, fill=(84, 80, 76, 255), outline=(120, 114, 108, 255))
        gy = sy0 + 180
        d.line([(sx0 + 12, gy), (sx0 + sw - 12, gy)], fill=(66, 62, 60, 255), width=1)
        d.ellipse([sx0 + 44, gy - 8, sx0 + 146, gy + 8], fill=(54, 50, 48, 255))
        d.ellipse([sx0 + 278, gy - 10, sx0 + 426, gy + 10], fill=(52, 48, 46, 255))
        d.ellipse([sx0 + 528, gy - 5, sx0 + 568, gy + 5], fill=(54, 50, 48, 255))

        n15 = rec["norm_im"].resize((144, 144), Image.Resampling.NEAREST)
        hd15 = rec["hard_im"].resize((192, 192), Image.Resampling.NEAREST)
        im.alpha_composite(n15, (sx0 + 24, gy - 129))
        d.text((sx0 + 200, gy - 72), "▶", fill=(246, 214, 124, 255), font=f_card)
        im.alpha_composite(hd15, (sx0 + 256, gy - 177))
        im.alpha_composite(h15, (sx0 + 530, gy - 34))

        d.text((sx0 + 54, sy0 + 184), "노멀 96px", fill=(216, 226, 240, 255), font=f_sm)
        d.text((sx0 + 318, sy0 + 184), "하드 128px", fill=(250, 224, 146, 255), font=f_sm)
        d.text((sx0 + 524, sy0 + 184), "유저 1:1", fill=(208, 238, 216, 255), font=f_sm)

    # 8th slot summary card (Stage 6 Twin Set 3 front-facing mini showcase!)
    x0 = pad + 1 * (cw + pad)
    y0 = top_h + 3 * (ch + pad)
    d.rounded_rectangle([x0, y0, x0 + cw, y0 + ch], radius=12, fill=(22, 34, 38, 255), outline=(104, 232, 186, 255), width=2)
    d.text((x0 + 14, y0 + 10), "★ Stage 6 최종 야누스 쌍둥이 세트 (통일 세트 3 · 전원 정면 우향)", fill=(124, 242, 194, 255), font=f_card)
    d.text((x0 + 14, y0 + 34), "알파(백금 천구 대방패) + 오메가(백금 질풍 용기사 · 정면) 동시 비교", fill=(198, 236, 224, 255), font=f_sm)
    sx0, sy0, sw, sh = x0 + 14, y0 + 58, cw - 28, 202
    d.rounded_rectangle([sx0, sy0, sx0 + sw, sy0 + sh], radius=9, fill=(84, 80, 76, 255), outline=(120, 114, 108, 255))
    gy = sy0 + 180
    d.line([(sx0 + 12, gy), (sx0 + sw - 12, gy)], fill=(66, 62, 60, 255), width=1)
    a15 = records[5]["hard_im"].resize((192, 192), Image.Resampling.NEAREST)
    o15 = records[6]["hard_im"].resize((192, 192), Image.Resampling.NEAREST)
    d.ellipse([sx0 + 62, gy - 10, sx0 + 210, gy + 10], fill=(52, 48, 46, 255))
    d.ellipse([sx0 + 302, gy - 10, sx0 + 462, gy + 10], fill=(52, 48, 46, 255))
    d.ellipse([sx0 + 530, gy - 5, sx0 + 570, gy + 5], fill=(54, 50, 48, 255))
    im.alpha_composite(a15, (sx0 + 40, gy - 177))
    im.alpha_composite(o15, (sx0 + 280, gy - 177))
    im.alpha_composite(h15, (sx0 + 532, gy - 34))
    d.text((sx0 + 96, sy0 + 184), "하드 알파 (정면)", fill=(154, 218, 255, 255), font=f_sm)
    d.text((sx0 + 328, sy0 + 184), "하드 오메가 (정면)", fill=(214, 188, 255, 255), font=f_sm)
    d.text((sx0 + 528, sy0 + 184), "유저 1:1", fill=(208, 238, 216, 255), font=f_sm)

    im.convert("RGB").save(ALL7_SHEET)
    print(f"Saved All-7 Confirmed Normal vs Hard Sheet: {ALL7_SHEET} ({W}x{H})")


def build_html(records: list[dict], hero_im: Image.Image) -> str:
    payload = {
        "hero": img_to_b64(hero_im),
        "bosses": [
            {
                "stage": r["stage"], "slug": r["slug"], "ko": r["ko"], "en": r["en"],
                "arena": r["arena"], "accent": r["accent"],
                "normPick": r["norm_pick"], "hardPick": r["hard_pick"],
                "normSrc": img_to_b64(r["norm_im"]),
                "hardSrc": img_to_b64(r["hard_im"]),
                "normColors": p5.count_colors(r["norm_im"]),
                "hardColors": p5.count_colors(r["hard_im"]),
            }
            for r in records
        ],
    }
    pjson = json.dumps(payload, ensure_ascii=False)

    return f"""<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=2.0" />
<title>ASTELLA · 최종 확정 7종 보스 노멀 vs 하드 1:1 비교 (전원 정면)</title>
<style>
  :root {{
    --bg: #0f1119; --panel: #171b27; --card: #1d2233; --border: #323c56;
    --gold: #f2ca70; --mint: #6df2b4; --alpha: #76d0ff; --omega: #b89eff;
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
  .btn.active {{ background: var(--gold); color: #16141d; border-color: var(--gold); font-weight: 700; }}
  main {{ max-width: 1420px; margin: 0 auto; padding: 16px; }}
  .section {{
    background: var(--panel); border: 1px solid var(--border); border-radius: 14px;
    padding: 16px; margin-bottom: 18px;
  }}
  .sec-title {{ font-size: 17px; font-weight: 800; color: var(--mint); margin: 0 0 4px; }}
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

  .janus-stage {{
    border-radius: 12px; border: 1px solid rgba(255,255,255,0.12);
    padding: 16px 12px 18px;
    display: grid; grid-template-columns: 1fr; gap: 16px;
  }}
  @media (min-width: 960px) {{ .janus-stage {{ grid-template-columns: 1fr auto 1.25fr; align-items: center; }} }}
  .pair-box {{ display: flex; flex-direction: column; align-items: center; gap: 8px; }}
  .pair-row {{ display: flex; align-items: flex-end; justify-content: center; gap: 8px; flex-wrap: nowrap; }}
  .unit {{ display: flex; flex-direction: column; align-items: center; }}
  .ulbl {{ font-size: 11px; margin-top: 4px; padding: 2px 8px; border-radius: 999px; background: rgba(14,17,25,0.8); white-space: nowrap; }}

  .grid {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(400px, 1fr)); gap: 14px; }}
  .card {{
    background: var(--card); border: 1px solid var(--border); border-radius: 12px;
    padding: 12px; display: flex; flex-direction: column; gap: 8px; min-width: 0;
  }}
  .card.hl {{ border-color: rgba(109, 242, 180, 0.7); }}
  .stage {{
    border-radius: 10px; padding: 14px 8px 16px; border: 1px solid rgba(255,255,255,0.08);
    display: flex; align-items: flex-end; justify-content: center; gap: 10px; overflow: hidden;
  }}
  .arrow {{ font-size: 20px; color: var(--gold); align-self: center; font-weight: 800; }}
  @media (max-width: 640px) {{
    header {{ padding: 8px 10px; }}
    main {{ padding: 10px; }}
    .section {{ padding: 10px; }}
    .grid {{ grid-template-columns: 1fr; }}
    .btn {{ padding: 4px 7px; font-size: 11px; }}
  }}
</style>
</head>
<body>
<header>
  <div class="wrap hdr-top">
    <div>
      <h1>ASTELLA · Part 1 최종 확정 7종 보스 — 노멀(96px) vs 하드(128px) 정면 1:1 비교</h1>
      <div class="sub">Stage 6 야누스 통일 세트 3 (백금 질풍 천구 쌍둥이) · 오메가 포함 전원 정면 우향(앞을 바라보는 시점) 통일</div>
    </div>
    <div class="controls">
      <button class="btn active" data-bg="bg-stone">석재</button>
      <button class="btn" data-bg="bg-dark">어둠</button>
      <button class="btn" data-bg="bg-light">밝음</button>
      <button class="btn" data-bg="bg-check">격자</button>
      <button class="btn" data-scale="1">1×</button>
      <button class="btn active" data-scale="1.5">1.5×</button>
      <button class="btn" data-scale="2">2×</button>
      <button class="btn active" id="toggleHero">플레이어 1:1</button>
    </div>
  </div>
</header>

<main>
  <section class="section" style="border-color:rgba(109,242,180,0.6);">
    <div class="sec-title">★ Stage 6 야누스 통일 세트 3 (백금 질풍 천구 쌍둥이) — 노멀 vs 하드 정면 1:1 비교</div>
    <div class="sec-sub">알파(중장 방패)와 오메가(스피드 창기사) 모두 반전 없는 정면 우향 시점으로 노멀 96×96 ↔ 하드 128×128 비율을 정확히 비교합니다.</div>
    <div class="janus-stage bg-stone" id="janusBox"></div>
  </section>

  <section class="section">
    <div class="sec-title" style="color:var(--gold);">Part 1 전체 7종 보스 최종 확정 라인업 (노멀 96px ▶ 하드 128px)</div>
    <div class="sec-sub">S1(E→E) · S2(C→C) · S3(E→C) · S4(D→기존하드) · S5(C→보관D업글 D) · S6-A/B(A→통일세트3)</div>
    <div class="grid" id="allGrid"></div>
  </section>
</main>

<script>
const DATA = {pjson};
let bg = "bg-stone";
let sc = 1.5;
let showHero = true;

function render() {{
  const narrow = window.innerWidth < 640;
  const eff = narrow ? Math.min(sc, 1.05) : sc;
  const nsz = Math.round(96 * eff);
  const hsz = Math.round(128 * eff);
  const psz = Math.round(24 * eff);

  const a = DATA.bosses.find(b => b.slug === "s6_alpha");
  const o = DATA.bosses.find(b => b.slug === "s6_omega");
  const jb = document.getElementById("janusBox");
  jb.className = `janus-stage ${{bg}}`;
  jb.innerHTML = `
    <div class="pair-box">
      <div style="font-size:12px;font-weight:700;color:#dbe6f8;">확정 노멀 세트 (96×96 · 정면 우향)</div>
      <div class="pair-row">
        <div class="unit">
          <img class="pix" src="${{a.normSrc}}" style="width:${{nsz}}px;height:${{nsz}}px;" />
          <div class="ulbl" style="color:var(--alpha)">노멀 알파 A</div>
        </div>
        <div class="unit">
          <img class="pix" src="${{o.normSrc}}" style="width:${{nsz}}px;height:${{nsz}}px;" />
          <div class="ulbl" style="color:var(--omega)">노멀 오메가 A (정면)</div>
        </div>
      </div>
    </div>
    <div class="arrow" style="text-align:center;">▶</div>
    <div class="pair-box">
      <div style="font-size:12px;font-weight:700;color:var(--gold);">확정 하드 통일 세트 3 (128×128 · 정면 우향)</div>
      <div class="pair-row">
        <div class="unit">
          <img class="pix" src="${{a.hardSrc}}" style="width:${{hsz}}px;height:${{hsz}}px;" />
          <div class="ulbl" style="color:var(--alpha)">하드 알파 (중장 방패)</div>
        </div>
        <div class="unit">
          <img class="pix" src="${{o.hardSrc}}" style="width:${{hsz}}px;height:${{hsz}}px;" />
          <div class="ulbl" style="color:var(--omega)">하드 오메가 (스피드 창 · 정면)</div>
        </div>
        ${{showHero ? `
        <div class="unit" style="margin-bottom:24px;">
          <img class="pix" src="${{DATA.hero}}" style="width:${{psz}}px;height:${{psz}}px;" />
          <div class="ulbl" style="color:#b8f0c8;font-size:10px;">유저 1:1</div>
        </div>` : ""}}
      </div>
    </div>
  `;

  const grid = document.getElementById("allGrid");
  grid.innerHTML = "";
  for (const b of DATA.bosses) {{
    const card = document.createElement("div");
    card.className = `card ${{b.slug.startsWith("s6_") ? "hl" : ""}}`;
    card.innerHTML = `
      <div style="display:flex;justify-content:space-between;align-items:baseline;gap:8px;">
        <strong style="color:${{b.accent}};font-size:15px;">${{b.stage}} · ${{b.ko}}</strong>
        <span style="font-size:11px;color:var(--muted);">${{b.arena}}</span>
      </div>
      <div style="font-size:11.5px;color:#cbd8ea;">노멀: ${{b.normPick}}<br/>하드: <strong style="color:var(--gold);">${{b.hardPick}}</strong></div>
      <div class="stage ${{bg}}">
        <div class="unit">
          <img class="pix" src="${{b.normSrc}}" style="width:${{nsz}}px;height:${{nsz}}px;" />
          <div class="ulbl">노멀 96px</div>
        </div>
        <div class="arrow">▶</div>
        <div class="unit">
          <img class="pix" src="${{b.hardSrc}}" style="width:${{hsz}}px;height:${{hsz}}px;" />
          <div class="ulbl" style="color:var(--gold)">하드 128px</div>
        </div>
        ${{showHero ? `
        <div class="unit" style="margin-bottom:22px;">
          <img class="pix" src="${{DATA.hero}}" style="width:${{psz}}px;height:${{psz}}px;" />
          <div class="ulbl" style="color:#b8f0c8;font-size:10px;">유저</div>
        </div>` : ""}}
      </div>
    `;
    grid.appendChild(card);
  }}
}}

document.querySelectorAll("[data-bg]").forEach(btn => {{
  btn.onclick = () => {{
    document.querySelectorAll("[data-bg]").forEach(b => b.classList.remove("active"));
    btn.classList.add("active");
    bg = btn.dataset.bg; render();
  }};
}});
document.querySelectorAll("[data-scale]").forEach(btn => {{
  btn.onclick = () => {{
    document.querySelectorAll("[data-scale]").forEach(b => b.classList.remove("active"));
    btn.classList.add("active");
    sc = Number(btn.dataset.scale); render();
  }};
}});
document.getElementById("toggleHero").onclick = (e) => {{
  showHero = !showHero;
  e.target.classList.toggle("active", showHero);
  render();
}};
render();
</script>
</body>
</html>
"""


def main():
    hero_im = mh.load_hero_ref()
    records = []
    for item in CONFIRMED_7:
        records.append({
            **item,
            "norm_im": Image.open(item["norm_path"]).convert("RGBA"),
            "hard_im": Image.open(item["hard_path"]).convert("RGBA"),
        })
    build_janus_set3_front_sheet(records, hero_im)
    build_all7_confirmed_sheet(records, hero_im)
    html = build_html(records, hero_im)
    for hp in HTML_PATHS:
        hp.write_text(html, encoding="utf-8")
        print(f"Saved Confirmed Normal vs Hard HTML: {hp} ({len(html.encode('utf-8')) / 1024:.1f} KB)")


if __name__ == "__main__":
    main()
