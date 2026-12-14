"""
Extract, de-JPEG, grid-snap, and package all 12 Nano Banana 3 (gemini-nano-banana-3)
Mid-Resolution (~1.8-head chibi, 62..72px tall on exact 5.25px / 256x144 grid) 4-direction
RPG character sprites into crisp 80x80 transparent RGBA PNGs, master sheets, and an
interactive lightweight HTML viewer (< 350 KB lossless WebP).
"""
from __future__ import annotations

import base64
import io
import json
import shutil
from collections import deque
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont

REPO_ROOT = Path(__file__).resolve().parents[3]
SEPH_ROOT = REPO_ROOT / "Character-Production" / "Playable12-Sephiria-Tiny"
OUT_ROOT = SEPH_ROOT / "NB3-MidRes12"
RAW_DIR = OUT_ROOT / "Raw"
BRAIN_DIR = Path(r"C:\Users\godki\.gemini\antigravity-cli\brain\678d6bb0-46de-46ad-af14-e94c13850cf6")

CANVAS = 80
FOOT_Y = 76  # Ground baseline (bottom outline pixel rests at y = 76)
CELL_P = 5.25  # Exact 256x144 pixel-art grid inside 1344x756 NB3 mid-res output!
DIRS = [
    ("front_right", "정면 오른쪽", "FR"),
    ("front_left",  "정면 왼쪽",   "FL"),
    ("back_left",   "후면 왼쪽",   "BL"),
    ("back_right",  "후면 오른쪽", "BR"),
]

ROSTER = [
    ("01", "01_guardian",       "수호기사",      "Guardian Knight", "탱커",    "01_guardian_knight_4dir_pixel_1797256186421.jpg"),
    ("02", "02_lance_knight",   "랜스 창기사",   "Lance Knight",    "탱커",    "02_lance_knight_4dir_pixel_1797256242410.jpg"),
    ("03", "03_hammer_knight",  "성전 망치 기사", "Hammer Knight",   "탱커",    "03_hammer_knight_4dir_pixel_1797256298555.jpg"),
    ("04", "04_chronomancer",   "시간술사",      "Chronomancer",    "힐러/지원", "04_chronomancer_4dir_pixel_1797256357698.jpg"),
    ("05", "05_bard",           "음유시인",      "Bard",            "힐러/지원", "05_bard_4dir_pixel_1797256411615.jpg"),
    ("06", "06_alchemist",      "연금술사",      "Alchemist",       "힐러/지원", "06_alchemist_4dir_pixel_1797256466660.jpg"),
    ("07", "07_dual_blade",     "쌍검 암살자",   "Dual-Blade",      "근접 딜러", "07_dual_blade_4dir_pixel_1797256517237.jpg"),
    ("08", "08_dragon_lancer",  "용창사",        "Dragon Lancer",   "근접 딜러", "08_dragon_lancer_4dir_pixel_v2_1797248090670.jpg"),
    ("09", "09_forest_archer",  "숲의 궁수",     "Forest Archer",   "원거리",   "09_forest_archer_4dir_sheet_1797251492122.jpg"),
    ("10", "10_machinist",      "기공사",        "Machinist",       "원거리",   "10_machinist_4dir_pixel_1797256648223.jpg"),
    ("11", "11_nebula_mage",    "성운술사",      "Nebula Mage",     "캐스터",   "11_nebula_mage_4dir_pixel_1797256706418.jpg"),
    ("12", "12_causality_mage", "인과술사",      "Causality Mage",  "캐스터",   "12_causality_mage_4dir_pixel_1797256760070.jpg"),
]


def load_font(size: int, bold: bool = False):
    for p in (
        [r"C:\Windows\Fonts\malgunbd.ttf", r"C:\Windows\Fonts\segoeui.ttf"]
        if bold
        else [r"C:\Windows\Fonts\malgun.ttf", r"C:\Windows\Fonts\segoeui.ttf"]
    ):
        if Path(p).exists():
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def to_webp_uri(im: Image.Image) -> str:
    bio = io.BytesIO()
    im.save(bio, format="WEBP", lossless=True, quality=80, method=4)
    return "data:image/webp;base64," + base64.b64encode(bio.getvalue()).decode("ascii")


def extract_fg_mask(rgb: np.ndarray, tol_outer: int = 24, tol_hole: int = 16, min_hole_px: int = 36) -> tuple[np.ndarray, np.ndarray]:
    """
    Remove outer uniform background via border flood-fill, PLUS remove enclosed background
    pockets (like inside 12_causality_mage's halo ring or between hair & legs) whose color
    strictly matches bg within `tol_hole` and spans at least `min_hole_px` raw pixels.
    """
    H, W, _ = rgb.shape
    bg = np.median(
        np.concatenate([
            rgb[:16, :16].reshape(-1, 3),
            rgb[:16, -16:].reshape(-1, 3),
            rgb[-16:, :16].reshape(-1, 3),
            rgb[-16:, -16:].reshape(-1, 3),
        ], axis=0),
        axis=0,
    ).astype(np.int16)
    diff = np.abs(rgb.astype(np.int16) - bg).max(axis=2)

    # 1. Outer flood-fill from image border
    is_outer_bg = diff <= tol_outer
    bg_mask = np.zeros((H, W), dtype=bool)
    q = deque()
    for x in range(W):
        if is_outer_bg[0, x]:
            bg_mask[0, x] = True; q.append((0, x))
        if is_outer_bg[H - 1, x]:
            bg_mask[H - 1, x] = True; q.append((H - 1, x))
    for y in range(H):
        if is_outer_bg[y, 0] and not bg_mask[y, 0]:
            bg_mask[y, 0] = True; q.append((y, 0))
        if is_outer_bg[y, W - 1] and not bg_mask[y, W - 1]:
            bg_mask[y, W - 1] = True; q.append((y, W - 1))

    while q:
        cy, cx = q.popleft()
        for ny, nx in ((cy - 1, cx), (cy + 1, cx), (cy, cx - 1), (cy, cx + 1)):
            if 0 <= ny < H and 0 <= nx < W and not bg_mask[ny, nx] and is_outer_bg[ny, nx]:
                bg_mask[ny, nx] = True
                q.append((ny, nx))

    # 2. Enclosed background pockets (tight tolerance + minimum raw pixel area)
    hole_cand = (~bg_mask) & (diff <= tol_hole)
    seen = np.zeros((H, W), dtype=bool)
    ys, xs = np.where(hole_cand)
    for y0, x0 in zip(ys.tolist(), xs.tolist()):
        if seen[y0, x0]:
            continue
        comp = []
        cq = deque([(y0, x0)])
        seen[y0, x0] = True
        while cq:
            cy, cx = cq.popleft()
            comp.append((cy, cx))
            for ny, nx in ((cy - 1, cx), (cy + 1, cx), (cy, cx - 1), (cy, cx + 1)):
                if 0 <= ny < H and 0 <= nx < W and not seen[ny, nx] and hole_cand[ny, nx]:
                    seen[ny, nx] = True
                    cq.append((ny, nx))
        if len(comp) >= min_hole_px:
            for cy, cx in comp:
                bg_mask[cy, cx] = True

    return (~bg_mask), bg


def segment_4_sprites(fg: np.ndarray) -> list[tuple[int, int, int, int]]:
    cols = fg.any(axis=0)
    runs = []
    in_run = False
    s = 0
    for x in range(len(cols)):
        if cols[x] and not in_run:
            s = x; in_run = True
        elif not cols[x] and in_run:
            if x - s > 40:
                runs.append((s, x))
            in_run = False
    if in_run and len(cols) - s > 40:
        runs.append((s, len(cols)))

    while len(runs) < 4:
        widest_i = max(range(len(runs)), key=lambda i: runs[i][1] - runs[i][0])
        a, b = runs[widest_i]
        mid_lo = a + int((b - a) * 0.42)
        mid_hi = a + int((b - a) * 0.58)
        split_x = mid_lo + int(np.argmin(fg[:, mid_lo:mid_hi].sum(axis=0)))
        runs = runs[:widest_i] + [(a, split_x), (split_x, b)] + runs[widest_i + 1:]

    if len(runs) > 4:
        runs = sorted(sorted(runs, key=lambda r: r[1] - r[0], reverse=True)[:4], key=lambda r: r[0])

    boxes = []
    for a, b in runs:
        sub = fg[:, a:b]
        ys = np.where(sub.any(axis=1))[0]
        xs = np.where(sub.any(axis=0))[0]
        boxes.append((a + int(xs[0]), int(ys[0]), a + int(xs[-1]) + 1, int(ys[-1]) + 1))
    return boxes


def snap_sprite_to_80(rgb: np.ndarray, fg: np.ndarray, bg_ref: np.ndarray, box: tuple[int, int, int, int], cell_p: float = CELL_P) -> Image.Image:
    """
    Snap one Mid-Res sprite onto an exact 80x80 transparent RGBA canvas using the exact global
    5.25px (256x144) pixel-art grid + center-region median RGB sampling.
    """
    x0, y0, x1, y1 = box
    H_img, W_img, _ = rgb.shape
    gx0 = max(0, int(np.floor(x0 / cell_p)))
    gx1 = min(int(round(W_img / cell_p)), int(np.ceil(x1 / cell_p)))
    gy0 = max(0, int(np.floor(y0 / cell_p)))
    gy1 = min(int(round(H_img / cell_p)), int(np.ceil(y1 / cell_p)))
    gw = max(1, gx1 - gx0)
    gh = max(1, gy1 - gy0)

    grid = np.zeros((gh, gw, 4), dtype=np.uint8)
    for j in range(gh):
        cy0 = (gy0 + j + 0.22) * cell_p
        cy1 = (gy0 + j + 0.78) * cell_p
        iy0 = max(0, int(np.floor(cy0)))
        iy1 = min(H_img, max(iy0 + 1, int(np.ceil(cy1))))
        for i in range(gw):
            cx0 = (gx0 + i + 0.22) * cell_p
            cx1 = (gx0 + i + 0.78) * cell_p
            ix0 = max(0, int(np.floor(cx0)))
            ix1 = min(W_img, max(ix0 + 1, int(np.ceil(cx1))))

            fg_patch = fg[iy0:iy1, ix0:ix1]
            if fg_patch.mean() < 0.45:
                continue
            rgb_patch = rgb[iy0:iy1, ix0:ix1][fg_patch]
            med = np.median(rgb_patch, axis=0).astype(np.int16)
            if np.abs(med - bg_ref).max() <= 16:
                continue
            grid[j, i] = (int(med[0]), int(med[1]), int(med[2]), 255)

    alpha = grid[:, :, 3] > 0
    if not alpha.any():
        return Image.new("RGBA", (CANVAS, CANVAS), (0, 0, 0, 0))
    ys = np.where(alpha.any(axis=1))[0]
    xs = np.where(alpha.any(axis=0))[0]
    trimmed = grid[ys[0]:ys[-1] + 1, xs[0]:xs[-1] + 1]
    th, tw, _ = trimmed.shape
    if th > FOOT_Y + 1:
        trimmed = trimmed[th - (FOOT_Y + 1):, :]
        th = FOOT_Y + 1
    if tw > CANVAS:
        cut = (tw - CANVAS) // 2
        trimmed = trimmed[:, cut:cut + CANVAS]
        tw = CANVAS

    canvas = Image.new("RGBA", (CANVAS, CANVAS), (0, 0, 0, 0))
    dx = (CANVAS - tw) // 2
    dy = max(0, FOOT_Y + 1 - th)
    canvas.alpha_composite(Image.fromarray(trimmed, "RGBA"), (dx, dy))
    return canvas


def build_master_sheet(extracted: dict[str, dict[str, Image.Image]], infos: list[dict]):
    f_title = load_font(22, bold=True)
    f_sub = load_font(13, bold=False)
    f_name = load_font(15, bold=True)
    f_dir = load_font(11, bold=False)

    cols, rows = 2, 6
    cw, ch = 804, 196
    W = 32 + cols * cw + 20
    H = 78 + rows * (ch + 10) + 16
    img = Image.new("RGBA", (W, H), (20, 24, 34, 255))
    dr = ImageDraw.Draw(img)
    dr.text((20, 14), "ASTELLA · Nano Banana 3 중해상도 치비 캐릭터 12종 (80×80 RGBA 투명 · 대각 4방향)", fill=(252, 224, 134, 255), font=f_title)
    dr.text((20, 46), "gemini-nano-banana-3 (1.8등신 · 62~72px 네이티브 도트 · 256×144 1:1 그리드 스냅 · 배경 투명화) · FR · FL · BL · BR", fill=(172, 206, 232, 255), font=f_sub)

    for idx, info in enumerate(infos):
        col = idx // 6
        row = idx % 6
        x0 = 20 + col * (cw + 14)
        y0 = 76 + row * (ch + 10)
        dr.rounded_rectangle([x0, y0, x0 + cw, y0 + ch], radius=10, fill=(30, 36, 48, 255), outline=(78, 96, 128, 255))
        dr.rounded_rectangle([x0 + 10, y0 + 10, x0 + 38, y0 + 30], radius=5, fill=(246, 202, 92, 255))
        dr.text((x0 + 15, y0 + 11), info["num"], fill=(24, 20, 32, 255), font=f_name)
        dr.text((x0 + 10, y0 + 40), info["ko"], fill=(248, 244, 236, 255), font=f_name)
        dr.text((x0 + 10, y0 + 62), info["en"], fill=(166, 206, 236, 255), font=f_dir)
        dr.text((x0 + 10, y0 + 82), f"{info['role']}", fill=(180, 198, 218, 255), font=f_dir)
        dr.text((x0 + 10, y0 + 102), f"{info['spritePx'][0]}×{info['spritePx'][1]}px", fill=(142, 236, 180, 255), font=f_dir)

        for ci, (dk, dko, _ds) in enumerate(DIRS):
            sx = x0 + 132 + ci * 166
            sy = y0 + 10
            dr.rounded_rectangle([sx, sy, sx + 160, sy + 176], radius=7, fill=(44, 52, 68, 255), outline=(84, 102, 134, 255))
            dr.ellipse([sx + 46, sy + 154, sx + 114, sy + 166], fill=(24, 28, 40, 190))
            sp = extracted[info["slug"]][dk].resize((160, 160), Image.Resampling.NEAREST)
            img.alpha_composite(sp, (sx, sy + 12))
            dr.text((sx + 6, sy + 3), dko, fill=(238, 228, 198, 255), font=f_dir)

    out_p = OUT_ROOT / "Preview-NB3-MidRes12-All4Dir-Sheet.png"
    img.convert("RGB").save(out_p)
    print("Saved master NB3 MidRes 12 sheet:", out_p)


def build_compare_sheet(extracted: dict[str, dict[str, Image.Image]], infos: list[dict]):
    f_title = load_font(22, bold=True)
    f_sub = load_font(13, bold=False)
    f_name = load_font(14, bold=True)
    f_tag = load_font(11, bold=False)

    cols, rows = 2, 6
    cw, ch = 684, 184
    W = 32 + cols * cw + 20
    H = 78 + rows * (ch + 10) + 16
    img = Image.new("RGBA", (W, H), (20, 24, 34, 255))
    dr = ImageDraw.Draw(img)
    dr.text((20, 14), "ASTELLA · 기존 초미니 24×24 vs Nano Banana 3 중해상도 80×80 12인 비교 (FR · BR)", fill=(252, 224, 134, 255), font=f_title)
    dr.text((20, 46), "좌측 2칸: 기존 세피리아 24×24 초미니 (4×)  |  우측 2칸: NB3 중해상도 1.8등신 치비 (2× = 160px)", fill=(172, 206, 232, 255), font=f_sub)

    for idx, info in enumerate(infos):
        col = idx // 6
        row = idx % 6
        x0 = 20 + col * (cw + 14)
        y0 = 76 + row * (ch + 10)
        slug = info["slug"]
        dr.rounded_rectangle([x0, y0, x0 + cw, y0 + ch], radius=10, fill=(30, 36, 48, 255), outline=(74, 92, 124, 255))
        dr.rounded_rectangle([x0 + 10, y0 + 10, x0 + 36, y0 + 28], radius=5, fill=(246, 202, 92, 255))
        dr.text((x0 + 14, y0 + 10), info["num"], fill=(24, 20, 32, 255), font=f_name)
        dr.text((x0 + 10, y0 + 36), info["ko"], fill=(248, 244, 236, 255), font=f_name)
        dr.text((x0 + 10, y0 + 58), info["role"], fill=(166, 202, 232, 255), font=f_tag)
        dr.text((x0 + 10, y0 + 78), f"NB3 {info['spritePx'][0]}×{info['spritePx'][1]}", fill=(142, 236, 180, 255), font=f_tag)

        old_fr = Image.open(SEPH_ROOT / slug / "Native-24px" / f"{slug}_front_right.png").convert("RGBA")
        old_br = Image.open(SEPH_ROOT / slug / "Native-24px" / f"{slug}_back_right.png").convert("RGBA")
        new_fr = extracted[slug]["front_right"]
        new_br = extracted[slug]["back_right"]

        # Left 2 boxes: existing 24x24 at 4x (96px inside 106px box)
        for ci, (lbl, sp) in enumerate([("초미니 FR", old_fr), ("초미니 BR", old_br)]):
            sx = x0 + 114 + ci * 110
            sy = y0 + 12
            dr.rounded_rectangle([sx, sy, sx + 104, sy + 160], radius=7, fill=(84, 68, 48, 255), outline=(120, 98, 70, 255))
            dr.ellipse([sx + 26, sy + 134, sx + 78, sy + 142], fill=(54, 42, 28, 190))
            img.alpha_composite(sp.resize((96, 96), Image.Resampling.NEAREST), (sx + 4, sy + 52))
            dr.text((sx + 6, sy + 4), lbl, fill=(244, 234, 206, 255), font=f_tag)

        # Right 2 boxes: NB3 MidRes 80x80 at 2x (160px inside 164px box)
        for ci, (lbl, sp) in enumerate([("중해상도 FR", new_fr), ("중해상도 BR", new_br)]):
            sx = x0 + 344 + ci * 168
            sy = y0 + 12
            dr.rounded_rectangle([sx, sy, sx + 162, sy + 160], radius=7, fill=(44, 58, 52, 255), outline=(108, 184, 134, 255))
            dr.ellipse([sx + 48, sy + 144, sx + 114, sy + 154], fill=(24, 34, 28, 190))
            img.alpha_composite(sp.resize((160, 160), Image.Resampling.NEAREST), (sx + 1, sy - 2))
            dr.text((sx + 6, sy + 4), lbl, fill=(196, 248, 212, 255), font=f_tag)

    out_p = OUT_ROOT / "Preview-NB3-MidRes12-vs-Tiny24.png"
    img.convert("RGB").save(out_p)
    print("Saved side-by-side MidRes vs Tiny24 comparison sheet:", out_p)


def build_html_viewer(extracted: dict[str, dict[str, Image.Image]], infos: list[dict]):
    payload = []
    for info in infos:
        slug = info["slug"]
        mid_sheet = Image.new("RGBA", (CANVAS * 4, CANVAS), (0, 0, 0, 0))
        for ci, (dk, _, _) in enumerate(DIRS):
            mid_sheet.alpha_composite(extracted[slug][dk], (ci * CANVAS, 0))
        payload.append({
            "num": info["num"], "slug": slug, "ko": info["ko"], "en": info["en"],
            "role": info["role"], "px": info["spritePx"],
            "sheet": to_webp_uri(mid_sheet),
        })

    html = f"""<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=920" />
<title>ASTELLA · Nano Banana 3 중해상도 12캐릭터 4방향 뷰어</title>
<style>
  * {{ box-sizing: border-box; }}
  body {{
    width: 900px; margin: 0 auto; padding: 16px 12px 36px;
    background: #141822; color: #f0f2f8;
    font-family: 'Malgun Gothic', 'Apple SD Gothic Neo', sans-serif;
  }}
  h1 {{ margin: 0 0 6px; font-size: 20px; color: #fce086; }}
  .sub {{ font-size: 12.5px; color: #a4b8d4; margin-bottom: 12px; line-height: 1.5; }}
  .bar {{
    display: flex; flex-wrap: wrap; gap: 6px; align-items: center;
    background: #1d2434; border: 1px solid #384664; border-radius: 10px;
    padding: 9px 12px; margin-bottom: 14px;
  }}
  button {{
    background: #28334c; color: #e8eef8; border: 1px solid #44567d;
    border-radius: 6px; padding: 5px 10px; font-size: 12px; cursor: pointer; font-family: inherit;
  }}
  button.active {{ background: #f2c456; color: #161320; font-weight: 700; border-color: #fff0a8; }}
  .sep {{ width: 1px; height: 20px; background: #3b4b6d; margin: 0 3px; }}
  .stage {{
    background: #1b2232; border: 1px solid #364564; border-radius: 10px;
    padding: 10px; margin-bottom: 14px; text-align: center;
  }}
  .stage-hd {{ font-size: 12px; color: #b8cde8; text-align: left; margin-bottom: 6px; }}
  canvas {{ image-rendering: pixelated; }}
  .grid {{ display: grid; grid-template-columns: repeat(2, 1fr); gap: 10px; }}
  .card {{ background: #1a2030; border: 1px solid #32405e; border-radius: 10px; padding: 10px; }}
  .card-hd {{ display: flex; align-items: center; gap: 7px; margin-bottom: 8px; }}
  .badge {{ background: #f2c456; color: #181422; font-weight: 800; font-size: 11.5px; padding: 2px 6px; border-radius: 5px; }}
  .cname {{ font-size: 14.5px; font-weight: 700; }}
  .cmeta {{ font-size: 11px; color: #9db2ce; margin-left: auto; }}
  .dirs {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 5px; }}
  .cell {{
    background: #2a3346; border: 1px solid #425272; border-radius: 6px;
    padding: 5px 2px 4px; text-align: center;
  }}
  .cell canvas {{ display: block; margin: 0 auto; }}
  .lbl {{ font-size: 10px; color: #d8e4f6; margin-top: 3px; }}
  .link-back {{ float: right; font-size: 11.5px; color: #9fd4ff; text-decoration: none; border: 1px solid #3c5478; padding: 3px 9px; border-radius: 6px; }}
</style>
</head>
<body>
  <a class="link-back" href="../index.html">← 기존 24×24 뷰어</a>
  <h1>ASTELLA · Nano Banana 3 중해상도 치비 12캐릭터 4방향 뷰어</h1>
  <div class="sub">
    <b>gemini-nano-banana-3</b> 생성 · 1.8등신 중해상도 도트(80×80 RGBA 투명 · 1:1 픽셀 그리드 스냅) · 12캐릭터 전체 비율·눈 스타일·4방향 회전 통일!
  </div>

  <div class="bar">
    <button class="zbtn" data-z="1">1× (80px)</button>
    <button class="zbtn active" data-z="1.25">1.25× (100px)</button>
    <button class="zbtn" data-z="2">2× (160px)</button>
    <div class="sep"></div>
    <button class="bgbtn active" data-bg="#2a3346">성소</button>
    <button class="bgbtn" data-bg="#5c4830">흙길</button>
    <button class="bgbtn" data-bg="#4a6c42">잔디</button>
    <button class="bgbtn" data-bg="#141824">다크</button>
    <div class="sep"></div>
    <button class="dbtn active" data-d="0">광장 FR</button>
    <button class="dbtn" data-d="1">광장 FL</button>
    <button class="dbtn" data-d="2">광장 BL</button>
    <button class="dbtn" data-d="3">광장 BR</button>
  </div>

  <div class="stage">
    <div class="stage-hd">12인 단체 라인업 프리뷰 (동일 스케일 · 2× = 160px · 위 버튼으로 4방향 일괄 회전)</div>
    <canvas id="lineup" width="852" height="276" style="width:852px;height:276px;border-radius:8px;"></canvas>
  </div>

  <div class="grid" id="grid"></div>

<script>
const ROSTER = {json.dumps(payload, ensure_ascii=False)};
const DIRS = ["정면우 FR", "정면좌 FL", "후면좌 BL", "후면우 BR"];
let zoom = 1.25, bg = "#2a3346", lineupDir = 0;
const imgs = {{}};
for (const ch of ROSTER) {{
  const im = new Image(); im.src = ch.sheet;
  imgs[ch.slug] = im;
}}

const grid = document.getElementById("grid");
const cells = [];
for (const ch of ROSTER) {{
  const card = document.createElement("div");
  card.className = "card";
  card.innerHTML = `<div class="card-hd"><span class="badge">${{ch.num}}</span><span class="cname">${{ch.ko}}</span><span class="cmeta">${{ch.role}} · ${{ch.px[0]}}×${{ch.px[1]}}px</span></div><div class="dirs"></div>`;
  const dirsEl = card.querySelector(".dirs");
  for (let di = 0; di < 4; di++) {{
    const cell = document.createElement("div");
    cell.className = "cell";
    const cv = document.createElement("canvas");
    cell.appendChild(cv);
    const lbl = document.createElement("div");
    lbl.className = "lbl"; lbl.textContent = DIRS[di];
    cell.appendChild(lbl);
    dirsEl.appendChild(cell);
    cells.push({{ slug: ch.slug, di, cell, cv, ctx: cv.getContext("2d") }});
  }}
  grid.appendChild(card);
  imgs[ch.slug].addEventListener("load", () => renderAll());
}}

const lcv = document.getElementById("lineup"), lctx = lcv.getContext("2d");

function renderLineup() {{
  lctx.fillStyle = bg; lctx.fillRect(0, 0, lcv.width, lcv.height);
  lctx.imageSmoothingEnabled = false;
  ROSTER.forEach((ch, idx) => {{
    const r = Math.floor(idx / 6), c = idx % 6;
    const x = 18 + c * 138, y = 4 + r * 134;
    lctx.fillStyle = "rgba(10,14,22,0.38)";
    lctx.beginPath(); lctx.ellipse(x + 64, y + 122, 26, 7, 0, 0, Math.PI * 2); lctx.fill();
    const im = imgs[ch.slug];
    if (im && im.complete && im.naturalWidth) {{
      lctx.drawImage(im, lineupDir * 80, 0, 80, 80, x, y, 128, 128);
    }}
  }});
}}

function renderAll() {{
  const px = Math.round(80 * zoom);
  for (const c of cells) {{
    c.cell.style.background = bg;
    c.cv.width = px; c.cv.height = px;
    c.cv.style.width = px + "px"; c.cv.style.height = px + "px";
    c.ctx.clearRect(0, 0, px, px);
    c.ctx.imageSmoothingEnabled = false;
    const im = imgs[c.slug];
    if (im && im.complete && im.naturalWidth) {{
      c.ctx.drawImage(im, c.di * 80, 0, 80, 80, 0, 0, px, px);
    }}
  }}
  renderLineup();
}}

document.querySelectorAll(".zbtn").forEach(b => b.onclick = () => {{
  zoom = parseFloat(b.dataset.z);
  document.querySelectorAll(".zbtn").forEach(x => x.classList.toggle("active", x === b));
  renderAll();
}});
document.querySelectorAll(".bgbtn").forEach(b => b.onclick = () => {{
  bg = b.dataset.bg;
  document.querySelectorAll(".bgbtn").forEach(x => x.classList.toggle("active", x === b));
  renderAll();
}});
document.querySelectorAll(".dbtn").forEach(b => b.onclick = () => {{
  lineupDir = parseInt(b.dataset.d, 10);
  document.querySelectorAll(".dbtn").forEach(x => x.classList.toggle("active", x === b));
  renderLineup();
}});
renderAll();
</script>
</body>
</html>
"""
    (OUT_ROOT / "index.html").write_text(html, encoding="utf-8")
    print(f"Saved NB3 MidRes 12 HTML viewer: {OUT_ROOT / 'index.html'} ({len(html.encode('utf-8')) / 1024:.1f} KB)")


def main():
    if OUT_ROOT.exists():
        shutil.rmtree(OUT_ROOT)
    RAW_DIR.mkdir(parents=True, exist_ok=True)

    extracted: dict[str, dict[str, Image.Image]] = {}
    infos: list[dict] = []

    for num, slug, ko, en, role, fn in ROSTER:
        src = BRAIN_DIR / fn
        raw_dst = RAW_DIR / f"{slug}_nb3_midres_raw.jpg"
        shutil.copy2(src, raw_dst)

        rgb = np.asarray(Image.open(raw_dst).convert("RGB"))
        fg, bg_ref = extract_fg_mask(rgb)
        boxes = segment_4_sprites(fg)

        cdir = OUT_ROOT / slug
        cdir.mkdir(parents=True, exist_ok=True)
        sheet4 = Image.new("RGBA", (CANVAS * 4, CANVAS), (0, 0, 0, 0))
        dmap = {}
        max_w, max_h = 0, 0
        for ci, (dk, _, _) in enumerate(DIRS):
            sp = snap_sprite_to_80(rgb, fg, bg_ref, boxes[ci], CELL_P)
            sp.save(cdir / f"{slug}_midres_{dk}.png", format="PNG")
            sheet4.alpha_composite(sp, (ci * CANVAS, 0))
            dmap[dk] = sp
            bb = sp.getbbox()
            if bb:
                max_w = max(max_w, bb[2] - bb[0])
                max_h = max(max_h, bb[3] - bb[1])
        sheet4.save(cdir / f"{slug}_midres_4Dir_Sheet.png", format="PNG")

        extracted[slug] = dmap
        info = {
            "num": num, "slug": slug, "ko": ko, "en": en, "role": role,
            "canvas": [CANVAS, CANVAS], "footY": FOOT_Y,
            "cellPx": CELL_P,
            "spritePx": [max_w, max_h],
            "sheet4Dir": f"{slug}/{slug}_midres_4Dir_Sheet.png",
            "rawJpg": f"Raw/{slug}_nb3_midres_raw.jpg",
        }
        infos.append(info)
        print(f"[{num}] {ko:8s} | snapped={max_w:2d}x{max_h:2d}px")

    (OUT_ROOT / "manifest.json").write_text(json.dumps(infos, ensure_ascii=False, indent=2), encoding="utf-8")
    build_master_sheet(extracted, infos)
    build_compare_sheet(extracted, infos)
    build_html_viewer(extracted, infos)
    print("ALL 12 NB3 MID-RES CHARACTERS EXTRACTED & PACKAGED SUCCESSFULLY!")


if __name__ == "__main__":
    main()
