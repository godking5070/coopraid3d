"""
Astella Part 1 — Stage 1 (Village Square) 1920x1080 (Full HD 16:9) Playable-Area Scale Proposals
Style A (Clean Stained-Glass Cathedral · Party8 Unified · #211b2b outlines)
75-degree high top-down TRUE SQUARE (no-fence, low raised stone step, intact 4 corners).

Constructs 3 exact apple-to-apple 1920x1080 scale proposals directly from our confirmed
Style A Stage 1 modular architecture (zero AI drift, exact 1920x1080 crispness, sin 75° = 0.966):
  - Proposal A (Wide Standard 8x8):    864 x 835 px square (77.3% H, 45.0% W, 8x8 slabs)
  - Proposal B (Ultra-Wide 10x10):     960 x 927 px square (85.8% H, 50.0% W, 10x10 slabs) [Recommended]
  - Proposal C (Max-Space 12x12):     1032 x 997 px square (92.3% H, 53.8% W, 12x12 slabs)

Outputs:
  Map-Production/Stage1-1920x1080-Scale-Proposals/
    - Native-1920x1080/s1_1920_prop{A,B,C}_*.png   (exact 1920x1080 lossless PNG)
    - Preview-Stage1-1920x1080-3Proposals.png
    - index.html
  Plus root convenience copy:
    - <repo_root>/맵_스테이지1_1920x1080_플레이영역_3시안_비교갤러리.html
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter

TOOLS_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(TOOLS_DIR))
import build_part1_all7_maps as m7

REPO_ROOT = m7.REPO_ROOT
BRAIN_DIR = m7.BRAIN_DIR
SRC_RAW = BRAIN_DIR / "sq75_nf_stage1_village_square_1797951680439.jpg"

OUT_ROOT = REPO_ROOT / "Map-Production" / "Stage1-1920x1080-Scale-Proposals"
NAT_DIR = OUT_ROOT / "Native-1920x1080"
SHEET_PATH = OUT_ROOT / "Preview-Stage1-1920x1080-3Proposals.png"
HTML_PATHS = [
    OUT_ROOT / "index.html",
    REPO_ROOT / "맵_스테이지1_1920x1080_플레이영역_3시안_비교갤러리.html",
]

W, H = 1920, 1080
SIN75 = math.sin(math.radians(75))  # 0.9659258

# Exact measured source geometry on SRC_RAW (1344x756):
# Inner 6x6 floor: x=420..924 (504px = 6*84), y=161..647 (486px = 6*81)
SX0, SY0 = 420, 161
STW, STH = 84, 81

PROPOSALS = [
    {
        "key": "propA",
        "id": "s1_1920_propA_864_8x8",
        "tag": "시안 A · 8×8 넓은 표준형",
        "title": "864×835 px 정사각형 (8×8 대형 타일)",
        "en": "Wide Standard · 77.3% Height · 45.0% Width",
        "grid_n": 8,
        "sq_w": 864,       # 8 * 108
        "top_y": 146,      # leaves 146px top for full twin-tower gatehouse, 99px bottom for stairs
        "emblem_frac": 0.285,
        "rim_scale": 1.25,
        "gate_mode": "full",
        "desc": "기존 6×6 대비 타일 수 1.78배 · 픽셀 면적 4.7배 확대. 북쪽 쌍탑 성문과 남쪽 계단, 4코너 오벨리스크와 좌우 마을 광장이 가장 균형 있게 보존되는 표준 확대형.",
        "pros": "성문·계단·배경 랜드마크 완벽 보존 · 대형 석판 108px의 묵직한 질감 · 도넛/십자 여유 확보",
        "tradeoff": "좌우 마을 배경 여백이 528px씩 남아 화면 가로 기준 중앙 집중형",
    },
    {
        "key": "propB",
        "id": "s1_1920_propB_960_10x10",
        "tag": "시안 B · 10×10 초광폭 전장 (추천)",
        "title": "960×927 px 정사각형 (10×10 대형 타일)",
        "en": "Ultra-Wide Arena · 85.8% Height · 50.0% Width",
        "grid_n": 10,
        "sq_w": 960,       # 10 * 96 (exact half of 1920!)
        "top_y": 98,       # 98px top for compact twin-tower gatehouse, 55px bottom for low stairs
        "emblem_frac": 0.26,
        "rim_scale": 1.12,
        "gate_mode": "compact",
        "desc": "화면 세로의 86%, 가로의 정확히 50%(960px)를 차지하는 10×10 초광폭 전장. 기존 6×6 대비 타일 수 2.78배 · 픽셀 면적 5.8배로 4인 파티+하드 보스 산개·기믹 공간이 압도적.",
        "pros": "성문·계단·4오벨리스크를 모두 살리면서도 전장이 체감상 2배 이상 광활해짐 (가장 이상적 밸런스)",
        "tradeoff": "상단 쌍탑 성문이 컴팩트하게 배치됨",
    },
    {
        "key": "propC",
        "id": "s1_1920_propC_1032_12x12",
        "tag": "시안 C · 12×12 풀스크린 극한형",
        "title": "1032×997 px 정사각형 (12×12 대형 타일)",
        "en": "Max-Space Arena · 92.3% Height · 53.8% Width",
        "grid_n": 12,
        "sq_w": 1032,      # 12 * 86
        "top_y": 50,       # 50px top for sleek gate arch threshold, 33px bottom for step+top stairs
        "emblem_frac": 0.24,
        "rim_scale": 1.00,
        "gate_mode": "sleek",
        "desc": "1920×1080 화면 세로의 92.3%까지 극한으로 확장한 12×12 초대형 레이드 전장. 기존 6×6 대비 타일 수 정확히 4.0배 · 픽셀 면적 6.7배로 원거리 산개·광역 패턴에 최대 공간 제공.",
        "pros": "1920×1080에서 정사각형이 확보할 수 있는 최대 물리 면적 · 압도적 기동 공간",
        "tradeoff": "북쪽 성문 상단부와 남쪽 계단 하단이 화면 끝선에 바짝 닿음",
    },
]


def extract_alpha_prop(im: Image.Image, box: tuple[int, int, int, int], thresh_bright: float = 95.0, border_pad: int = 2) -> Image.Image:
    """
    Extract a light stone / gold prop (gatehouse or golden obelisk) cleanly from dark cobblestone background
    using connected-component exterior flood fill on low-luminance dark cobblestone pixels.
    """
    crop = im.crop(box).convert("RGB")
    arr = np.array(crop, dtype=np.float32)
    h, w, _ = arr.shape
    lum = arr.mean(axis=2)
    # Dark purple-slate cobblestone background has lum < thresh_bright and low saturation (B >= R)
    # Keep bright pearl stone, gold, lantern glow, and crisp dark outlines immediately bordering stone!
    is_bg_cand = (lum < thresh_bright) & ((arr[:, :, 0] - arr[:, :, 2]) < 14)

    # Flood fill from outer border (excluding bottom edge for gatehouse/obelisk where it meets ground)
    visited = np.zeros((h, w), dtype=bool)
    stack: list[tuple[int, int]] = []
    for x in range(w):
        if is_bg_cand[0, x]:
            stack.append((0, x))
            visited[0, x] = True
    for y in range(h):
        for x in (0, w - 1):
            if is_bg_cand[y, x] and not visited[y, x]:
                stack.append((y, x))
                visited[y, x] = True

    while stack:
        cy, cx = stack.pop()
        for ny, nx in ((cy - 1, cx), (cy + 1, cx), (cy, cx - 1), (cy, cx + 1)):
            if 0 <= ny < h and 0 <= nx < w and not visited[ny, nx] and is_bg_cand[ny, nx]:
                visited[ny, nx] = True
                stack.append((ny, nx))

    # Erode background mask by border_pad px so the crisp 1-2px #211b2b outline of the stone prop stays 100% intact!
    fg = (~visited).astype(np.uint8) * 255
    mask_im = Image.fromarray(fg, mode="L")
    if border_pad > 0:
        mask_im = mask_im.filter(ImageFilter.MaxFilter(border_pad * 2 + 1))

    rgba = crop.convert("RGBA")
    rgba.putalpha(mask_im)
    return rgba


def build_outer_plaza_backdrop(src: Image.Image) -> Image.Image:
    """
    Build a seamless, rich 1920x1080 medieval cathedral village cobblestone plaza backdrop
    preserving the authentic left/right stone walls, mossy cobblestone, and warm street lanterns
    from SRC_RAW (1344x756) at crisp native pixel scale!
    """
    # Scale the clean left wing (x=0..364, y=0..756) and right wing (x=980..1344, y=0..756)
    # vertically to 1080 (exact 1.4286x) while keeping natural aspect ratio (width 364 -> 520px each)!
    scale_y = H / src.height  # 1080 / 756 = 1.42857
    wing_w = int(round(364 * scale_y))  # 520px

    left_wing = src.crop((0, 0, 364, src.height)).resize((wing_w, H), Image.Resampling.LANCZOS)
    right_wing = src.crop((1344 - 364, 0, 1344, src.height)).resize((wing_w, H), Image.Resampling.LANCZOS)

    # Center cobblestone fill (behind arena + top/bottom margins): tile clean cobblestone strip from x=220..364
    cob_strip = src.crop((220, 150, 360, 620))
    cw_s = int(round(cob_strip.width * scale_y))
    ch_s = int(round(cob_strip.height * scale_y))
    cob_tile = cob_strip.resize((cw_s, ch_s), Image.Resampling.LANCZOS)

    bg = Image.new("RGB", (W, H), (28, 30, 48))
    # Tile clean cobblestone across the center band
    for y in range(0, H, ch_s):
        for x in range(wing_w - 40, W - wing_w + 40, cw_s):
            bg.paste(cob_tile, (x, y))

    # Paste authentic left & right lantern-lit village courtyard wings with smooth 32px horizontal feather
    lw_arr = np.array(left_wing, dtype=np.float32)
    rw_arr = np.array(right_wing, dtype=np.float32)
    arr = np.array(bg, dtype=np.float32)
    f_w = 32
    arr[:, :wing_w - f_w] = lw_arr[:, :wing_w - f_w]
    for i in range(f_w):
        a = 1.0 - (i + 1) / (f_w + 1)
        arr[:, wing_w - f_w + i] = a * lw_arr[:, wing_w - f_w + i] + (1.0 - a) * arr[:, wing_w - f_w + i]
    rx0 = W - wing_w
    arr[:, rx0 + f_w:] = rw_arr[:, f_w:]
    for i in range(f_w):
        a = (i + 1) / (f_w + 1)
        arr[:, rx0 + i] = a * rw_arr[:, i] + (1.0 - a) * arr[:, rx0 + i]

    # Also paste the authentic top stone approach path (centered at W/2) and bottom stone approach path
    top_road = src.crop((600, 0, 744, 60)).resize((int(round(144 * scale_y)), int(round(60 * scale_y))), Image.Resampling.LANCZOS)
    bot_road = src.crop((600, 696, 744, 756)).resize((int(round(144 * scale_y)), int(round(60 * scale_y))), Image.Resampling.LANCZOS)
    bg_im = Image.fromarray(np.clip(np.round(arr), 0, 255).astype(np.uint8), mode="RGB")
    bg_im.paste(top_road, ((W - top_road.width) // 2, 0))
    bg_im.paste(bot_road, ((W - bot_road.width) // 2, H - bot_road.height))

    # Slightly darken & cool the outer backdrop (~90% brightness) so the central playable square pops unmistakably!
    bg_im = ImageEnhance.Brightness(bg_im).enhance(0.90)
    return bg_im


def build_stage1_proposal(src: Image.Image, bg_base: Image.Image, cfg: dict) -> Image.Image:
    grid_n = cfg["grid_n"]
    sq_w = cfg["sq_w"]
    sq_h = int(round(sq_w * SIN75))
    x1 = (W - sq_w) // 2
    x2 = x1 + sq_w
    y1 = cfg["top_y"]
    y2 = y1 + sq_h
    cx = W // 2
    cy = (y1 + y2) // 2
    rim_sc = cfg["rim_scale"]

    canvas = bg_base.copy().convert("RGBA")

    # ------------------------------------------------------------------
    # 1. Extract all 36 original 84x81 tiles from SRC_RAW
    # ------------------------------------------------------------------
    def get_slab(c: int, r: int, inset: int = 0) -> Image.Image:
        return src.crop((SX0 + c * STW + inset, SY0 + r * STH + inset, SX0 + (c + 1) * STW - inset, SY0 + (r + 1) * STH - inset))

    # Strictly clean, 100% prop-free interior slabs (inset 3px to trim any 2px neighbor rune tips):
    # Exclude 4 corner rune slabs, 2x2 center emblem + its 8 immediate neighbors,
    # and (2,0)/(3,0) directly under the North gatehouse base!
    clean_coords = [
        (1, 0), (4, 0),
        (0, 1), (1, 1), (4, 1), (5, 1),
        (0, 2), (5, 2),
        (0, 3), (5, 3),
        (0, 4), (1, 4), (4, 4), (5, 4),
        (1, 5), (2, 5), (3, 5), (4, 5),
    ]
    raw_clean = [get_slab(c, r, inset=3) for c, r in clean_coords]
    # Gently harmonize per-slab brightness (65% toward global mean) so no single slab looks overly dark
    means = [np.array(s, dtype=np.float32).mean(axis=(0, 1)) for s in raw_clean]
    global_mean = np.mean(means, axis=0)
    clean_slabs = []
    for s, m in zip(raw_clean, means):
        arr_s = np.array(s, dtype=np.float32)
        target_m = 0.35 * m + 0.65 * global_mean
        arr_s = np.clip(arr_s * (target_m / np.maximum(m, 1.0)), 0, 255)
        clean_slabs.append(Image.fromarray(arr_s.astype(np.uint8), mode="RGB"))
    corner_tl = get_slab(0, 0)
    corner_tr = get_slab(5, 0)
    corner_bl = get_slab(0, 5)
    corner_br = get_slab(5, 5)

    # ------------------------------------------------------------------
    # 2. Build exact NxN playable stone slab floor at target resolution (sq_w x sq_h)
    # ------------------------------------------------------------------
    floor_im = Image.new("RGB", (sq_w, sq_h), (68, 72, 98))
    xs = [int(round(sq_w * i / grid_n)) for i in range(grid_n + 1)]
    ys = [int(round(sq_h * i / grid_n)) for i in range(grid_n + 1)]

    # Deterministic non-repeating hash assignment so adjacent slabs never repeat!
    for r in range(grid_n):
        for c in range(grid_n):
            tw = xs[c + 1] - xs[c]
            th = ys[r + 1] - ys[r]
            if r == 0 and c == 0:
                slab = corner_tl
            elif r == 0 and c == grid_n - 1:
                slab = corner_tr
            elif r == grid_n - 1 and c == 0:
                slab = corner_bl
            elif r == grid_n - 1 and c == grid_n - 1:
                slab = corner_br
            else:
                idx = (r * 7 + c * 11 + (r // 2) * 3 + (c // 3) * 5) % len(clean_slabs)
                slab = clean_slabs[idx]
                # Subtle horizontal flip on odd hash for organic crack diversity (preserves top lighting!)
                if ((r * 3 + c * 5) % 4) == 2:
                    slab = slab.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
            slab_r = slab.resize((tw, th), Image.Resampling.LANCZOS)
            floor_im.paste(slab_r, (xs[c], ys[r]))

    # Re-sharpen crisp 1-2px mortar joints uniformly along all NxN slab seams
    fd = ImageDraw.Draw(floor_im)
    for c in range(1, grid_n):
        gx = xs[c]
        fd.line([(gx - 1, 0), (gx - 1, sq_h)], fill=(38, 36, 54), width=2)
    for r in range(1, grid_n):
        gy = ys[r]
        fd.line([(0, gy - 1), (sq_w, gy - 1)], fill=(38, 36, 54), width=2)

    # ------------------------------------------------------------------
    # 3. Composite the authentic center golden Village Guardian compass seal
    #    seamlessly onto the exact center of the NxN floor!
    # ------------------------------------------------------------------
    emb_src = src.crop((SX0 + 2 * STW, SY0 + 2 * STH, SX0 + 4 * STW, SY0 + 4 * STH))  # 168x162
    emb_w = int(round(sq_w * cfg["emblem_frac"]))
    emb_h = int(round(emb_w * (emb_src.height / emb_src.width)))
    emb_r = emb_src.resize((emb_w, emb_h), Image.Resampling.LANCZOS)

    # Create radial alpha mask that keeps 100% of the golden ring + compass star and smoothly feathers outer slate!
    ey, ex = np.ogrid[:emb_h, :emb_w]
    nx = (ex - emb_w / 2.0) / (emb_w * 0.485)
    ny = (ey - emb_h / 2.0) / (emb_h * 0.485)
    rad = np.sqrt(nx * nx + ny * ny)
    # Hard keep inside gold outer ring (rad <= 0.90), smooth feather 0.90..1.00
    emb_alpha = np.clip((1.00 - rad) / 0.10, 0.0, 1.0)
    # Also keep crisp dark outline around ring
    emb_rgba = emb_r.convert("RGBA")
    emb_rgba.putalpha(Image.fromarray((emb_alpha * 255).astype(np.uint8), mode="L"))
    floor_rgba = floor_im.convert("RGBA")
    floor_rgba.alpha_composite(emb_rgba, ((sq_w - emb_w) // 2, (sq_h - emb_h) // 2))

    # ------------------------------------------------------------------
    # 4. Draw soft ambient drop shadow under the raised stone platform (단차)
    # ------------------------------------------------------------------
    rim_w = max(10, int(round(12 * rim_sc)))
    step_h = max(16, int(round(22 * rim_sc)))
    sh_ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sh_d = ImageDraw.Draw(sh_ov)
    sh_d.rectangle(
        [x1 - rim_w - 10, y1 - rim_w + 8, x2 + rim_w + 10, min(H - 1, y2 + rim_w + step_h + 14)],
        fill=(14, 12, 24, 145),
    )
    sh_ov = sh_ov.filter(ImageFilter.GaussianBlur(radius=6))
    canvas.alpha_composite(sh_ov)

    # ------------------------------------------------------------------
    # 5. Assemble authentic raised pearl-stone step rim (단차) & front golden-cracked step face
    # ------------------------------------------------------------------
    # Top rim (horizontal strip from x=430..580, y=148..161 -> tiled across sq_w)
    top_seg = src.crop((430, 148, 580, 161))
    bot_seg = src.crop((430, 647, 580, 659))
    left_seg = src.crop((408, 180, 420, 340))
    right_seg = src.crop((924, 180, 936, 340))
    # Front step face with glowing golden seal cracks (left half x=420..592, y=659..681 + right half x=752..924, y=659..681)
    step_l = src.crop((420, 659, 592, 681))
    step_r = src.crop((752, 659, 924, 681))

    def tile_h(seg: Image.Image, target_w: int, target_h: int) -> Image.Image:
        sh_w = max(16, int(round(seg.width * (target_h / seg.height))))
        s_r = seg.resize((sh_w, target_h), Image.Resampling.LANCZOS)
        out = Image.new("RGB", (target_w, target_h))
        for xx in range(0, target_w, sh_w):
            out.paste(s_r, (xx, 0))
        return out

    def tile_v(seg: Image.Image, target_w: int, target_h: int) -> Image.Image:
        sv_h = max(16, int(round(seg.height * (target_w / seg.width))))
        s_r = seg.resize((target_w, sv_h), Image.Resampling.LANCZOS)
        out = Image.new("RGB", (target_w, target_h))
        for yy in range(0, target_h, sv_h):
            out.paste(s_r, (0, yy))
        return out

    top_bar = tile_h(top_seg, sq_w, rim_w)
    bot_bar = tile_h(bot_seg, sq_w, rim_w)
    left_bar = tile_v(left_seg, rim_w, sq_h)
    right_bar = tile_v(right_seg, rim_w, sq_h)

    # Front step face (left & right symmetrical golden cracks spanning full platform width)
    full_step_w = sq_w + 2 * rim_w
    half_w = full_step_w // 2
    step_left_bar = tile_h(step_l, half_w, step_h)
    step_right_bar = tile_h(step_r, full_step_w - half_w, step_h)

    canvas.paste(top_bar, (x1, y1 - rim_w))
    canvas.paste(bot_bar, (x1, y2))
    canvas.paste(left_bar, (x1 - rim_w, y1))
    canvas.paste(right_bar, (x2, y1))

    # Crisp mitered corner cap blocks from original corners
    for src_box, dst_xy in [
        ((408, 148, 420, 161), (x1 - rim_w, y1 - rim_w)),
        ((924, 148, 936, 161), (x2, y1 - rim_w)),
        ((408, 647, 420, 659), (x1 - rim_w, y2)),
        ((924, 647, 936, 659), (x2, y2)),
    ]:
        cb = src.crop(src_box).resize((rim_w, rim_w), Image.Resampling.LANCZOS)
        canvas.paste(cb, dst_xy)

    # Paste front golden-cracked step drop-off face right below bottom rim
    step_y = y2 + rim_w
    if step_y < H:
        step_comb = Image.new("RGB", (full_step_w, step_h))
        step_comb.paste(step_left_bar, (0, 0))
        step_comb.paste(step_right_bar, (half_w, 0))
        canvas.paste(step_comb, (x1 - rim_w, step_y))

    # Paste main NxN floor!
    canvas.paste(floor_rgba.convert("RGB"), (x1, y1))

    # Subtle 1px crisp #211b2b perimeter outline around rim & step
    cd = ImageDraw.Draw(canvas)
    cd.rectangle([x1 - rim_w, y1 - rim_w, x2 + rim_w - 1, min(H - 1, step_y + step_h - 1)], outline=(33, 27, 43, 255), width=2)
    cd.rectangle([x1, y1, x2 - 1, y2 - 1], outline=(33, 27, 43, 230), width=2)

    # ------------------------------------------------------------------
    # 6. Place South Low Stone Entry Stairs (centered cleanly on bottom step edge)
    # ------------------------------------------------------------------
    stairs_src = src.crop((596, 648, 748, 702))  # 152x54 crisp front steps
    if cfg["gate_mode"] == "full":
        st_sc = 1.25
    elif cfg["gate_mode"] == "compact":
        st_sc = 1.02
    else:
        st_sc = 0.85
    st_w = int(round(stairs_src.width * st_sc))
    st_h = int(round(stairs_src.height * st_sc))
    stairs_r = stairs_src.resize((st_w, st_h), Image.Resampling.LANCZOS)
    canvas.paste(stairs_r, (cx - st_w // 2, y2))

    # ------------------------------------------------------------------
    # 7. Place North Twin-Tower Sealed Gatehouse strictly ABOVE the top rim
    # ------------------------------------------------------------------
    gate_rgba = extract_alpha_prop(src, (592, 52, 752, 166), thresh_bright=98.0, border_pad=2)
    if cfg["gate_mode"] == "full":
        g_sc = 1.24  # 198 x 141 px -> fits cleanly inside top_y=146!
        gw, gh = int(round(gate_rgba.width * g_sc)), int(round(gate_rgba.height * g_sc))
        gate_r = gate_rgba.resize((gw, gh), Image.Resampling.LANCZOS)
        gy = y1 - gh + int(round(5 * rim_sc))
    elif cfg["gate_mode"] == "compact":
        g_sc = 0.94  # 150 x 107 px -> sits flush on y1=98, top crenellation near y=0!
        gw, gh = int(round(gate_rgba.width * g_sc)), int(round(gate_rgba.height * g_sc))
        gate_r = gate_rgba.resize((gw, gh), Image.Resampling.LANCZOS)
        gy = max(0, y1 - gh + int(round(4 * rim_sc)))
    else:
        # Sleek top-edge gatehouse arch for 12x12 Max-Space (y1=50): crop upper crenellation naturally at top screen edge!
        g_sc = 0.86
        gw, gh = int(round(gate_rgba.width * g_sc)), int(round(gate_rgba.height * g_sc))
        gate_r = gate_rgba.resize((gw, gh), Image.Resampling.LANCZOS)
        gy = y1 - gh + int(round(4 * rim_sc))  # top part gently crops at y=0, showing full arched gate & lower towers!

    # Safely alpha-composite even if gy < 0
    if gy < 0:
        gate_crop = gate_r.crop((0, -gy, gw, gh))
        canvas.alpha_composite(gate_crop, (cx - gw // 2, 0))
    else:
        canvas.alpha_composite(gate_r, (cx - gw // 2, gy))

    # ------------------------------------------------------------------
    # 8. Place 4 Outer Corner Golden Pyramid Obelisks strictly OUTSIDE the 4 corners
    # ------------------------------------------------------------------
    ob_tl = extract_alpha_prop(src, (366, 86, 408, 156), thresh_bright=96.0, border_pad=2)
    ob_tr = extract_alpha_prop(src, (936, 86, 978, 156), thresh_bright=96.0, border_pad=2)
    ob_bl = extract_alpha_prop(src, (366, 620, 408, 690), thresh_bright=96.0, border_pad=2)
    ob_br = extract_alpha_prop(src, (936, 620, 978, 690), thresh_bright=96.0, border_pad=2)

    ob_sc = rim_sc * 0.96
    ow, oh = int(round(ob_tl.width * ob_sc)), int(round(ob_tl.height * ob_sc))
    pad_x = max(14, int(round(14 * rim_sc)))
    # Top obelisks sit right outside NW/NE corners (clamped >= 4px from screen top)
    ob_top_y = max(4, y1 - rim_w - oh + int(round(12 * rim_sc)))
    ob_bot_y = min(H - oh - 4, y2 + rim_w + step_h - oh + int(round(4 * rim_sc)))
    for ob_im, ox, oy in [
        (ob_tl, x1 - rim_w - pad_x - ow, ob_top_y),
        (ob_tr, x2 + rim_w + pad_x, ob_top_y),
        (ob_bl, x1 - rim_w - pad_x - ow, ob_bot_y),
        (ob_br, x2 + rim_w + pad_x, ob_bot_y),
    ]:
        canvas.alpha_composite(ob_im.resize((ow, oh), Image.Resampling.LANCZOS), (ox, oy))

    # Final crisp pixel-art sharpness & clean 128-color quantization (keeps FHD razor crisp, zero mud!)
    rgb = canvas.convert("RGB")
    rgb = ImageEnhance.Sharpness(rgb).enhance(1.14)
    q = rgb.quantize(colors=128, method=Image.Quantize.FASTOCTREE, dither=Image.Dither.NONE)
    return q.convert("RGB")


def composite_preview(
    map_im: Image.Image,
    cfg: dict,
    heroes: dict[str, Image.Image],
    boss_im: Image.Image,
    boss_fx: int,
    boss_fy: int,
    spr_scale: float = 2.0,
) -> Image.Image:
    canvas = map_im.convert("RGBA")
    sq_w = cfg["sq_w"]
    sq_h = int(round(sq_w * SIN75))
    x1 = (W - sq_w) // 2
    y1 = cfg["top_y"]
    cx = W // 2
    cy = y1 + sq_h // 2

    def scale_spr(im: Image.Image, sc: float) -> Image.Image:
        if abs(sc - 1.0) < 0.01:
            return im
        return im.resize((int(round(im.width * sc)), int(round(im.height * sc))), Image.Resampling.NEAREST)

    b_s = scale_spr(boss_im, spr_scale)
    ents = [(cy - int(sq_h * 0.08), "boss", b_s, cx, cy - int(sq_h * 0.08), int(round(boss_fx * spr_scale)), int(round(boss_fy * spr_scale)))]

    hero_pos = [
        ("guardian", cx - int(sq_w * 0.24), cy + int(sq_h * 0.14), False),
        ("lance", cx + int(sq_w * 0.24), cy + int(sq_h * 0.14), True),
        ("chrono", cx - int(sq_w * 0.34), cy + int(sq_h * 0.30), False),
        ("nebula", cx + int(sq_w * 0.34), cy + int(sq_h * 0.30), True),
    ]
    for hk, hx, hy, flip in hero_pos:
        him = heroes[hk]
        if flip:
            him = him.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
        hs = scale_spr(him, spr_scale)
        ents.append((hy, "hero", hs, hx, hy, int(round(32 * spr_scale)), int(round(58 * spr_scale))))

    ents.sort(key=lambda e: e[0])
    for _, kind, spr, px, py, fx, fy in ents:
        if kind == "boss":
            m7.draw_ground_shadow(canvas, px, py, int(28 * spr_scale), int(12 * spr_scale), alpha=130)
        else:
            m7.draw_ground_shadow(canvas, px, py, int(11 * spr_scale), int(5 * spr_scale), alpha=115)
        canvas.alpha_composite(spr, (px - fx, py - fy))
    return canvas


def build_comparison_sheet(
    maps: dict[str, Image.Image],
    heroes: dict[str, Image.Image],
    boss_norm: tuple[Image.Image, int, int],
) -> None:
    f_title = m7.load_font(28, bold=True)
    f_sub = m7.load_font(15, bold=False)
    f_card = m7.load_font(18, bold=True)
    f_tag = m7.load_font(14, bold=True)
    f_sm = m7.load_font(13, bold=False)

    pad = 26
    gap = 20
    cw, ch = 1280, 720  # crisp 16:9 preview per proposal (stacked vertically so full 1920x1080 proportions are crystal clear!)
    # Actually 3 cards stacked cleanly at 1280x720 -> total height ~2600px, super readable!
    foot_h = 84
    card_h = ch + foot_h + 44
    W_s = pad * 2 + cw
    top_h = 98
    H_s = top_h + 3 * (card_h + gap) + 12

    sheet = Image.new("RGBA", (W_s, H_s), (14, 13, 23, 255))
    d = ImageDraw.Draw(sheet)

    d.text(
        (pad, 16),
        "ASTELLA STAGE 1 (마을 광장) · 1920×1080 플레이 영역 넓이·스케일 3시안 비교 (75° 정사각형)",
        fill=(246, 214, 124, 255),
        font=f_title,
    )
    d.text(
        (pad, 54),
        "확정 시안 A (울타리 제거 낮은 단차 · 4모서리 직각 보존) · 1920×1080 FHD 기준 · Party8 4인(2× 74px) & 수호 석상(2× 192px) 실배치",
        fill=(182, 198, 232, 255),
        font=f_sub,
    )

    for idx, cfg in enumerate(PROPOSALS):
        x0 = pad
        y0 = top_h + idx * (card_h + gap)
        outline_col = (109, 242, 180, 230) if cfg["key"] == "propB" else (158, 128, 228, 200)
        d.rounded_rectangle([x0, y0, x0 + cw, y0 + card_h], radius=12, fill=(23, 22, 37, 255), outline=outline_col, width=2)

        tag_w = int(d.textlength(cfg["tag"], font=f_tag)) + 22
        pill_col = (109, 242, 180, 255) if cfg["key"] == "propB" else (200, 155, 255, 255)
        d.rounded_rectangle([x0 + 14, y0 + 9, x0 + 14 + tag_w, y0 + 35], radius=6, fill=pill_col)
        d.text((x0 + 25, y0 + 12), cfg["tag"], fill=(16, 14, 26, 255), font=f_tag)
        d.text((x0 + 26 + tag_w, y0 + 10), f"{cfg['title']}   ({cfg['en']})", fill=(248, 246, 254, 255), font=f_card)

        comp = composite_preview(maps[cfg["id"]], cfg, heroes, boss_norm[0], boss_norm[1], boss_norm[2], spr_scale=2.0)
        thumb = comp.resize((cw - 4, ch), Image.Resampling.LANCZOS)
        sheet.paste(thumb, (x0 + 2, y0 + 42))

        fy = y0 + 42 + ch + 10
        d.text((x0 + 16, fy), m7.fit_text(d, f"구성 · {cfg['desc']}", f_sm, cw - 32), fill=(224, 226, 244, 255), font=f_sm)
        d.text((x0 + 16, fy + 24), m7.fit_text(d, f"장점 · {cfg['pros']}", f_sm, cw - 32), fill=(118, 232, 186, 255), font=f_sm)
        d.text((x0 + 16, fy + 48), m7.fit_text(d, f"트레이드오프 · {cfg['tradeoff']}   |   Native: {cfg['id']}.png (1920×1080)", f_sm, cw - 32), fill=(164, 170, 204, 255), font=f_sm)

    sheet.convert("RGB").save(SHEET_PATH, format="PNG", optimize=True)
    print(f"Saved 3-Proposal Sheet: {SHEET_PATH} ({W_s}x{H_s})")


def build_html_gallery(
    maps: dict[str, Image.Image],
    heroes: dict[str, Image.Image],
    bosses: dict[str, tuple[Image.Image, int, int]],
) -> None:
    map_uris = {pid: m7.pil_to_webp_uri(im, quality=92) for pid, im in maps.items()}
    hero_uris = {hk: m7.pil_to_data_uri(im) for hk, im in heroes.items()}
    boss_uris = {bk: m7.pil_to_data_uri(im) for bk, (im, _, _) in bosses.items()}

    client_props = []
    for cfg in PROPOSALS:
        sq_w = cfg["sq_w"]
        sq_h = int(round(sq_w * SIN75))
        x1 = (W - sq_w) // 2
        y1 = cfg["top_y"]
        client_props.append({
            "key": cfg["key"],
            "id": cfg["id"],
            "tag": cfg["tag"],
            "title": cfg["title"],
            "en": cfg["en"],
            "grid_n": cfg["grid_n"],
            "sq_box": [x1, y1, x1 + sq_w, y1 + sq_h],
            "desc": cfg["desc"],
            "pros": cfg["pros"],
            "tradeoff": cfg["tradeoff"],
        })

    payload = {
        "proposals": client_props,
        "mapUris": map_uris,
        "heroUris": hero_uris,
        "bossUris": boss_uris,
        "bossMeta": {
            bk: {"fx": fx, "fy": fy, "label": m7.BOSS_SPECS[bk]["label"]}
            for bk, (_, fx, fy) in bosses.items()
        },
    }
    data_json = json.dumps(payload, ensure_ascii=False)

    html = f"""<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=2.5" />
<title>ASTELLA Stage 1 · 1920×1080 플레이 영역 넓이 3시안 비교 갤러리</title>
<style>
  :root {{
    --bg: #0e0d17; --panel: #161524; --card: #1d1c30; --border: #353258;
    --gold: #f4ca60; --mint: #6df2b4; --violet: #c89bff; --cyan: #67d8ff; --rose: #ff7c94;
    --text: #f4f3fc; --muted: #a6a7c8;
  }}
  * {{ box-sizing: border-box; }}
  html, body {{
    margin: 0; padding: 0; max-width: 100%; overflow-x: clip;
    background: var(--bg); color: var(--text);
    font-family: "Pretendard", "Malgun Gothic", -apple-system, BlinkMacSystemFont, sans-serif;
    line-height: 1.45;
  }}
  header {{
    position: sticky; top: 0; z-index: 40;
    background: rgba(14, 13, 23, 0.96); backdrop-filter: blur(10px);
    border-bottom: 1px solid var(--border); padding: 12px 16px;
  }}
  .wrap {{ max-width: 1720px; margin: 0 auto; }}
  .hdr-top {{ display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 10px; }}
  h1 {{ margin: 0; font-size: clamp(16px, 2vw, 22px); color: var(--gold); }}
  .sub {{ font-size: 12px; color: var(--muted); margin-top: 2px; }}
  .toolbar {{
    display: flex; flex-wrap: wrap; gap: 8px; align-items: center;
    margin-top: 10px; padding-top: 10px; border-top: 1px solid rgba(255,255,255,0.07);
  }}
  .grp {{ display: flex; flex-wrap: wrap; align-items: center; gap: 5px; margin-right: 10px; }}
  .grp-lbl {{ font-size: 11px; color: var(--muted); font-weight: 700; margin-right: 2px; }}
  .btn {{
    background: #23213a; color: var(--text); border: 1px solid #3f3b64;
    border-radius: 8px; padding: 5px 10px; font-size: 12px; cursor: pointer;
    transition: all 0.14s ease;
  }}
  .btn:hover {{ border-color: #8278c2; background: #2d2a49; }}
  .btn.active {{ background: var(--gold); color: #161321; border-color: var(--gold); font-weight: 800; }}
  .btn.active-mint {{ background: var(--mint); color: #0a2016; border-color: var(--mint); font-weight: 800; }}
  .btn.active-violet {{ background: var(--violet); color: #1a1029; border-color: var(--violet); font-weight: 800; }}
  .btn.active-rose {{ background: var(--rose); color: #260a12; border-color: var(--rose); font-weight: 800; }}
  .btn.active-cyan {{ background: var(--cyan); color: #091d28; border-color: var(--cyan); font-weight: 800; }}

  main {{ max-width: 1720px; margin: 0 auto; padding: 16px; }}
  .grid-1 {{ display: grid; grid-template-columns: 1fr; gap: 18px; }}
  .grid-3 {{ display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 14px; }}
  @media (max-width: 1200px) {{ .grid-3 {{ grid-template-columns: 1fr; }} }}

  .map-card {{
    background: var(--card); border: 1px solid var(--border); border-radius: 14px;
    overflow: hidden; display: flex; flex-direction: column;
  }}
  .map-card.rec {{ border-color: rgba(109, 242, 180, 0.85); box-shadow: 0 0 0 1px rgba(109,242,180,0.22); }}
  .card-hdr {{
    padding: 11px 14px; display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 8px;
    background: rgba(255,255,255,0.02); border-bottom: 1px solid rgba(255,255,255,0.07);
  }}
  .title-wrap {{ display: flex; align-items: center; gap: 8px; flex-wrap: wrap; }}
  .pill {{ font-size: 11px; font-weight: 800; padding: 3px 9px; border-radius: 999px; background: var(--violet); color: #191026; }}
  .pill.rec {{ background: var(--mint); color: #0b2217; }}
  .map-title {{ font-size: 16px; font-weight: 800; }}
  .map-en {{ font-size: 12px; color: var(--muted); }}
  .zoom-btn {{
    background: rgba(255,255,255,0.08); color: var(--text); border: 1px solid rgba(255,255,255,0.16);
    border-radius: 6px; padding: 4px 10px; font-size: 11.5px; cursor: pointer;
  }}
  .zoom-btn:hover {{ background: var(--gold); color: #161321; border-color: var(--gold); font-weight: 700; }}

  .canvas-wrap {{
    position: relative; width: 100%; background: #090810; cursor: zoom-in;
    display: flex; justify-content: center; align-items: center; overflow: auto;
  }}
  canvas.map-cv {{
    display: block; width: 100%; height: auto;
    image-rendering: pixelated; image-rendering: crisp-edges;
  }}
  .card-foot {{ padding: 12px 14px; display: flex; flex-direction: column; gap: 5px; font-size: 12.5px; }}
  .desc-line {{ color: #d9dbf2; }}
  .pros-line {{ color: var(--mint); font-size: 12px; }}
  .trade-line {{ color: var(--muted); font-size: 11.5px; }}

  .modal {{
    position: fixed; inset: 0; z-index: 100; display: none;
    background: rgba(8, 7, 15, 0.96); backdrop-filter: blur(8px);
    flex-direction: column; padding: 14px;
  }}
  .modal.open {{ display: flex; }}
  .modal-bar {{
    max-width: 1680px; width: 100%; margin: 0 auto 10px;
    display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 8px;
    background: var(--panel); border: 1px solid var(--border); border-radius: 10px; padding: 8px 12px;
  }}
  .modal-body {{
    flex: 1; overflow: auto; display: flex; align-items: center; justify-content: center; padding: 8px;
  }}
  #modalCanvas {{
    image-rendering: pixelated; image-rendering: crisp-edges;
    border: 1px solid rgba(255,255,255,0.18); border-radius: 8px;
  }}
</style>
</head>
<body>
<header>
  <div class="wrap">
    <div class="hdr-top">
      <div>
        <h1>ASTELLA Stage 1 (마을 광장) · 1920×1080 플레이 영역 넓이·스케일 3시안 비교</h1>
        <div class="sub">75° 하이 탑다운 1:1 정사각형(울타리 제거 · 낮은 단차 · 4모서리 직각) · 시안 A(8×8 · 864px) / 시안 B(10×10 · 960px) / 시안 C(12×12 · 1032px)</div>
      </div>
      <div class="grp">
        <button class="btn active" id="viewStackBtn" onclick="setView('stack')">1열 크게 보기</button>
        <button class="btn" id="viewSideBtn" onclick="setView('side')">3열 나란히 비교</button>
      </div>
    </div>
    <div class="toolbar">
      <div class="grp">
        <span class="grp-lbl">캐릭터·보스 배율 (1920×1080 기준)</span>
        <button class="btn" data-sc="1" onclick="setSprScale(1)">1× 초광활 (37px / 96px)</button>
        <button class="btn" data-sc="1.5" onclick="setSprScale(1.5)">1.5× 중형 (56px / 144px)</button>
        <button class="btn active-mint" data-sc="2" onclick="setSprScale(2)">2× FHD 표준 (74px / 192px)</button>
      </div>
      <div class="grp">
        <span class="grp-lbl">전투 검증</span>
        <button class="btn active-mint" id="togHeroes" onclick="toggleOpt('heroes')">파티 4인</button>
        <button class="btn active-violet" id="togBoss" onclick="toggleOpt('boss')">보스</button>
        <button class="btn" id="togHard" onclick="toggleOpt('hard')">하드 각성 (128px×배율)</button>
        <button class="btn active-cyan" id="togTelegraph" onclick="toggleOpt('telegraph')">십자·도넛 장판</button>
        <button class="btn" id="togGrid" onclick="toggleOpt('grid')">정사각 타일 그리드</button>
      </div>
    </div>
  </div>
</header>

<main>
  <div id="galleryRoot"></div>
</main>

<div class="modal" id="modal">
  <div class="modal-bar">
    <div>
      <strong id="modalTitle" style="color:var(--gold);font-size:15px;"></strong>
      <span id="modalSub" style="color:var(--muted);font-size:12px;margin-left:10px;"></span>
    </div>
    <div style="display:flex;gap:6px;flex-wrap:wrap;">
      <button class="btn" onclick="stepModal(-1)">◀ 이전</button>
      <button class="btn" onclick="stepModal(1)">다음 ▶</button>
      <button class="btn" onclick="setSprScale(1)">1×</button>
      <button class="btn" onclick="setSprScale(1.5)">1.5×</button>
      <button class="btn" onclick="setSprScale(2)">2×</button>
      <button class="btn" onclick="toggleOpt('hard')">노멀↔하드</button>
      <button class="btn" onclick="toggleOpt('telegraph')">장판</button>
      <button class="btn" onclick="setModalZoom(0.65)">맞춤</button>
      <button class="btn" onclick="setModalZoom(1.0)">1920×1080 원배율</button>
      <button class="btn" onclick="closeModal()">닫기 (ESC)</button>
    </div>
  </div>
  <div class="modal-body" onclick="if(event.target===this)closeModal()">
    <canvas id="modalCanvas" width="1920" height="1080"></canvas>
  </div>
</div>

<script>
const DATA = {data_json};
const state = {{
  view: 'stack',
  sprScale: 2,
  heroes: true,
  boss: true,
  hard: false,
  telegraph: true,
  grid: false,
  modalIdx: -1,
  modalZoom: 0.72,
}};
const imgCache = {{ maps: {{}}, heroes: {{}}, bosses: {{}} }};

function loadImg(src) {{
  return new Promise(res => {{ const im = new Image(); im.onload = () => res(im); im.src = src; }});
}}

async function preloadAll() {{
  const tasks = [];
  for (const [k, v] of Object.entries(DATA.mapUris)) tasks.push(loadImg(v).then(im => imgCache.maps[k] = im));
  for (const [k, v] of Object.entries(DATA.heroUris)) tasks.push(loadImg(v).then(im => imgCache.heroes[k] = im));
  for (const [k, v] of Object.entries(DATA.bossUris)) tasks.push(loadImg(v).then(im => imgCache.bosses[k] = im));
  await Promise.all(tasks);
  renderGallery();
}}

function drawEllipse(ctx, cx, cy, rx, ry, fill, stroke, lw = 3) {{
  ctx.save();
  ctx.beginPath();
  ctx.ellipse(cx, cy, rx, ry, 0, 0, Math.PI * 2);
  if (fill) {{ ctx.fillStyle = fill; ctx.fill(); }}
  if (stroke) {{ ctx.strokeStyle = stroke; ctx.lineWidth = lw; ctx.stroke(); }}
  ctx.restore();
}}

function drawComposite(canvas, p) {{
  const ctx = canvas.getContext('2d');
  ctx.imageSmoothingEnabled = false;
  ctx.clearRect(0, 0, 1920, 1080);

  const mapImg = imgCache.maps[p.id];
  if (mapImg) ctx.drawImage(mapImg, 0, 0, 1920, 1080);

  const [x1, y1, x2, y2] = p.sq_box;
  const sw = x2 - x1, sh = y2 - y1;
  const cx = (x1 + x2) / 2, cy = (y1 + y2) / 2;

  if (state.grid) {{
    ctx.save();
    ctx.strokeStyle = 'rgba(109, 242, 180, 0.85)';
    ctx.lineWidth = 3;
    ctx.strokeRect(x1, y1, sw, sh);
    ctx.strokeStyle = 'rgba(103, 216, 255, 0.45)';
    ctx.lineWidth = 1.5;
    for (let i = 1; i < p.grid_n; i++) {{
      const gx = x1 + sw * i / p.grid_n;
      const gy = y1 + sh * i / p.grid_n;
      ctx.beginPath(); ctx.moveTo(gx, y1); ctx.lineTo(gx, y2); ctx.stroke();
      ctx.beginPath(); ctx.moveTo(x1, gy); ctx.lineTo(x2, gy); ctx.stroke();
    }}
    ctx.restore();
  }}

  if (state.telegraph) {{
    ctx.save();
    // Center circle -> outer donut + straight cardinal shockwave cross scaled to actual square size
    const rCenter = sw * 0.19;
    const rDonutOut = sw * 0.44;
    const crossHalf = sw * 0.055;
    // Cardinal cross AoE
    ctx.fillStyle = 'rgba(235, 52, 68, 0.22)';
    ctx.strokeStyle = 'rgba(255, 108, 116, 0.90)';
    ctx.lineWidth = 2.5;
    ctx.fillRect(x1 + 12, cy - crossHalf, sw - 24, crossHalf * 2);
    ctx.strokeRect(x1 + 12, cy - crossHalf, sw - 24, crossHalf * 2);
    ctx.fillRect(cx - crossHalf, y1 + 12, crossHalf * 2, sh - 24);
    ctx.strokeRect(cx - crossHalf, y1 + 12, crossHalf * 2, sh - 24);
    // Center ring + counter gold arc
    drawEllipse(ctx, cx, cy, rCenter, rCenter * 0.966, 'rgba(235, 52, 68, 0.26)', 'rgba(255, 118, 126, 0.96)', 3);
    drawEllipse(ctx, cx, cy, rDonutOut, rDonutOut * 0.966, null, 'rgba(255, 118, 126, 0.55)', 2.5);
    drawEllipse(ctx, cx, cy + sh * 0.14, 48 * state.sprScale / 1.5, 42 * state.sprScale / 1.5, 'rgba(244, 202, 96, 0.24)', 'rgba(255, 224, 112, 0.95)', 3);
    ctx.restore();
  }}

  const sc = state.sprScale;
  const ents = [];
  if (state.boss) {{
    const bk = state.hard ? 's1_hard' : 's1_normal';
    const bm = DATA.bossMeta[bk];
    const bim = imgCache.bosses[bk];
    if (bim) {{
      ents.push({{ y: cy - sh * 0.06, kind: 'boss', img: bim, x: cx, fx: bm.fx, fy: bm.fy, flip: false }});
    }}
  }}
  if (state.heroes) {{
    const hlist = [
      ['guardian', cx - sw * 0.24, cy + sh * 0.15, false],
      ['lance', cx + sw * 0.24, cy + sh * 0.15, true],
      ['chrono', cx - sw * 0.34, cy + sh * 0.30, false],
      ['nebula', cx + sw * 0.34, cy + sh * 0.30, true],
    ];
    for (const [hk, hx, hy, flip] of hlist) {{
      if (imgCache.heroes[hk]) {{
        ents.push({{ y: hy, kind: 'hero', img: imgCache.heroes[hk], x: hx, fx: 32, fy: 58, flip }});
      }}
    }}
  }}

  ents.sort((a, b) => a.y - b.y);
  for (const e of ents) {{
    if (e.kind === 'boss') {{
      drawEllipse(ctx, e.x, e.y, (state.hard ? 34 : 26) * sc, (state.hard ? 15 : 11) * sc, 'rgba(14,10,24,0.52)', null);
    }} else {{
      drawEllipse(ctx, e.x, e.y, 11 * sc, 5 * sc, 'rgba(14,10,24,0.48)', null);
    }}
    ctx.save();
    ctx.imageSmoothingEnabled = false;
    const dw = e.img.width * sc, dh = e.img.height * sc;
    if (e.flip) {{
      ctx.translate(e.x, e.y - e.fy * sc);
      ctx.scale(-1, 1);
      ctx.drawImage(e.img, -e.fx * sc, 0, dw, dh);
    }} else {{
      ctx.drawImage(e.img, e.x - e.fx * sc, e.y - e.fy * sc, dw, dh);
    }}
    ctx.restore();
  }}
}}

function renderGallery() {{
  const root = document.getElementById('galleryRoot');
  const cls = state.view === 'side' ? 'grid-3' : 'grid-1';
  root.innerHTML = `<div class="${{cls}}">` + DATA.proposals.map((p, idx) => {{
    const isRec = p.key === 'propB';
    const [x1, y1, x2, y2] = p.sq_box;
    const ratioHero = ((x2 - x1) / (37 * state.sprScale)).toFixed(1);
    return `
      <article class="map-card ${{isRec ? 'rec' : ''}}">
        <div class="card-hdr">
          <div class="title-wrap">
            <span class="pill ${{isRec ? 'rec' : ''}}">${{p.tag}}</span>
            <span class="map-title">${{p.title}}</span>
            <span class="map-en">${{p.en}} · 캐릭터 신장 대비 폭 ${{ratioHero}}배</span>
          </div>
          <button class="zoom-btn" onclick="openModal(${{idx}})">1920×1080 확대 검사</button>
        </div>
        <div class="canvas-wrap" onclick="openModal(${{idx}})">
          <canvas class="map-cv" id="cv_${{p.id}}" width="1920" height="1080"></canvas>
        </div>
        <div class="card-foot">
          <div class="desc-line"><strong>구성 ·</strong> ${{p.desc}}</div>
          <div class="pros-line"><strong>장점 ·</strong> ${{p.pros}}</div>
          <div class="trade-line"><strong>참고 ·</strong> ${{p.tradeoff}} | Native: Native-1920x1080/${{p.id}}.png (1920×1080)</div>
        </div>
      </article>`;
  }}).join('') + `</div>`;
  redrawAll();
}}

function redrawAll() {{
  for (const p of DATA.proposals) {{
    const cv = document.getElementById('cv_' + p.id);
    if (cv) drawComposite(cv, p);
  }}
  if (state.modalIdx >= 0) drawModal();
}}

function setView(v) {{
  state.view = v;
  document.getElementById('viewStackBtn').classList.toggle('active', v === 'stack');
  document.getElementById('viewSideBtn').classList.toggle('active', v === 'side');
  renderGallery();
}}

function setSprScale(sc) {{
  state.sprScale = sc;
  document.querySelectorAll('[data-sc]').forEach(b => b.classList.toggle('active-mint', parseFloat(b.dataset.sc) === sc));
  renderGallery();
}}

function toggleOpt(k) {{
  state[k] = !state[k];
  const cfg = {{
    heroes: ['togHeroes', 'active-mint'],
    boss: ['togBoss', 'active-violet'],
    hard: ['togHard', 'active-rose'],
    telegraph: ['togTelegraph', 'active-cyan'],
    grid: ['togGrid', 'active'],
  }};
  const [id, cls] = cfg[k];
  document.getElementById(id).classList.toggle(cls, state[k]);
  redrawAll();
}}

function openModal(idx) {{
  state.modalIdx = idx;
  document.getElementById('modal').classList.add('open');
  drawModal();
}}

function stepModal(delta) {{
  if (state.modalIdx < 0) return;
  state.modalIdx = (state.modalIdx + delta + DATA.proposals.length) % DATA.proposals.length;
  drawModal();
}}

function setModalZoom(z) {{
  state.modalZoom = z;
  drawModal();
}}

function drawModal() {{
  const p = DATA.proposals[state.modalIdx];
  if (!p) return;
  document.getElementById('modalTitle').textContent = `[${{p.tag}}] ${{p.title}}`;
  document.getElementById('modalSub').textContent = `스프라이트 ${{state.sprScale}}× · ${{state.hard ? '하드 각성 보스' : '노멀 보스'}}`;
  const cv = document.getElementById('modalCanvas');
  cv.style.width = Math.round(1920 * state.modalZoom) + 'px';
  cv.style.height = Math.round(1080 * state.modalZoom) + 'px';
  drawComposite(cv, p);
}}

function closeModal() {{
  state.modalIdx = -1;
  document.getElementById('modal').classList.remove('open');
}}

window.addEventListener('keydown', (e) => {{
  if (state.modalIdx < 0) return;
  if (e.key === 'Escape') closeModal();
  else if (e.key === 'ArrowLeft') stepModal(-1);
  else if (e.key === 'ArrowRight') stepModal(1);
}});

preloadAll();
</script>
</body>
</html>
"""

    for path in HTML_PATHS:
        path.write_text(html, encoding="utf-8")
        print(f"Saved HTML Gallery: {path} ({path.stat().st_size / 1024:.1f} KB)")


def main() -> None:
    if not SRC_RAW.exists():
        raise FileNotFoundError(f"Missing source Stage 1 raw: {SRC_RAW}")

    NAT_DIR.mkdir(parents=True, exist_ok=True)
    src = Image.open(SRC_RAW).convert("RGB")
    bg_base = build_outer_plaza_backdrop(src)

    heroes = {k: m7.load_party8_hero(p) for k, p in m7.HERO_PATHS.items()}
    bosses = {
        k: (Image.open(m7.BOSS_SPECS[k]["path"]).convert("RGBA"), m7.BOSS_SPECS[k]["fx"], m7.BOSS_SPECS[k]["fy"])
        for k in ("s1_normal", "s1_hard")
    }

    built: dict[str, Image.Image] = {}
    for cfg in PROPOSALS:
        im = build_stage1_proposal(src, bg_base, cfg)
        out_p = NAT_DIR / f"{cfg['id']}.png"
        im.save(out_p, format="PNG", optimize=True)
        built[cfg["id"]] = im
        sq_h = int(round(cfg["sq_w"] * SIN75))
        print(f"Built {out_p.name} ({im.size[0]}x{im.size[1]}) — playable square: {cfg['sq_w']}x{sq_h} ({cfg['grid_n']}x{cfg['grid_n']})")

    build_comparison_sheet(built, heroes, bosses["s1_normal"])
    build_html_gallery(built, heroes, bosses)
    print("DONE: Stage 1 1920x1080 3 scale proposals + showcase sheet + interactive HTML gallery built.")


if __name__ == "__main__":
    main()
