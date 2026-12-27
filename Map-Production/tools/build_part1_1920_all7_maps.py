"""
Astella Part 1 — Official 1920x1080 (Full HD 16:9) Complete 7-Map Resource Pack
Style A (Clean Stained-Glass Cathedral · Party8 Unified · #211b2b outlines)
Confirmed Specification:
  - Canvas: 1920x1080 (16:9 Full HD)
  - Boss Arenas (Stages 1~6): Proposal B Ultra-Wide 10x10 75-degree TRUE SQUARE
      * Stage 1 (Village Square):      960x927 px (10x10) — TOP NORTH GATEHOUSE REMOVED!
      * Stage 2 (Glasshouse):          960x927 px (10x10)
      * Stage 3 (Bell Tower):          960x927 px (10x10)
      * Stage 4 (Opera Theater):       940x908 px (10x10)
      * Stage 5 (Courthouse):          928x896 px (10x10)
      * Stage 6 (Clocktower Main Gate):880x850 px (10x10)
  - Lobby (Sanctuary of Dawn): 1920x1080 expanded diamond (~940x470 px playable width, North arch removed!)

Outputs:
  Map-Production/Part1-1920x1080-Square75-StyleA/
    - Native-1920x1080/00..06*.png         (exact 1920x1080 lossless PNG)
    - Astella2D-1920x1080-Export/{lobby,stage1..6}.png + part1-1920-map-manifest.json
    - Preview-Part1-1920x1080-All7Maps.png
    - index.html
  Plus root convenience copy:
    - <repo_root>/맵_파트1_1920x1080_전체7종_최종갤러리.html
"""
from __future__ import annotations

import json
import math
import shutil
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter

TOOLS_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(TOOLS_DIR))
import build_part1_all7_maps as m7
import build_stage1_1920_scale_proposals as s1p

REPO_ROOT = m7.REPO_ROOT
BRAIN_DIR = m7.BRAIN_DIR

OUT_ROOT = REPO_ROOT / "Map-Production" / "Part1-1920x1080-Square75-StyleA"
NAT_DIR = OUT_ROOT / "Native-1920x1080"
EXPORT_DIR = OUT_ROOT / "Astella2D-1920x1080-Export"
SHEET_PATH = OUT_ROOT / "Preview-Part1-1920x1080-All7Maps.png"
HTML_PATHS = [
    OUT_ROOT / "index.html",
    REPO_ROOT / "맵_파트1_1920x1080_전체7종_최종갤러리.html",
]

W, H = 1920, 1080
SIN75 = math.sin(math.radians(75))  # 0.9659258

RAW_SRCS = {
    "lobby": BRAIN_DIR / "00_lobby_v3_no_arch.jpg",
    "stage1": BRAIN_DIR / "sq75_nf_stage1_village_square_1797951680439.jpg",
    "stage2": BRAIN_DIR / "sq75_nf_stage2_glasshouse_1797951830183.jpg",
    "stage3": BRAIN_DIR / "sq75_nf_stage3_bell_tower_1797951841452.jpg",
    "stage4": BRAIN_DIR / "sq75_nf_stage4_v2_natural_wings_1798201057323.jpg",
    "stage5": BRAIN_DIR / "sq75_nf_stage5_courthouse_1798201310094.jpg",
    "stage6": BRAIN_DIR / "sq75_nf_stage6_clocktower_gate_1798201181912.jpg",
}


# ==============================================================================
# Shared Modular Helpers
# ==============================================================================
def finalize_pixel_hd(canvas: Image.Image, colors: int = 144, sharp: float = 1.14) -> Image.Image:
    rgb = canvas.convert("RGB")
    rgb = ImageEnhance.Sharpness(rgb).enhance(sharp)
    q = rgb.quantize(colors=colors, method=Image.Quantize.FASTOCTREE, dither=Image.Dither.NONE)
    return q.convert("RGB")


def tile_h(seg: Image.Image, target_w: int, target_h: int) -> Image.Image:
    sh_w = max(16, int(round(seg.width * (target_h / max(1, seg.height)))))
    s_r = seg.resize((sh_w, target_h), Image.Resampling.LANCZOS)
    out = Image.new("RGB", (target_w, target_h))
    for xx in range(0, target_w, sh_w):
        out.paste(s_r, (xx, 0))
    return out


def tile_v(seg: Image.Image, target_w: int, target_h: int) -> Image.Image:
    sv_h = max(16, int(round(seg.height * (target_w / max(1, seg.width)))))
    s_r = seg.resize((target_w, sv_h), Image.Resampling.LANCZOS)
    out = Image.new("RGB", (target_w, target_h))
    for yy in range(0, target_h, sv_h):
        out.paste(s_r, (0, yy))
    return out


def feather_wings(bg: Image.Image, left_wing: Image.Image, right_wing: Image.Image, f_w: int = 32) -> Image.Image:
    lw_arr = np.array(left_wing, dtype=np.float32)
    rw_arr = np.array(right_wing, dtype=np.float32)
    arr = np.array(bg, dtype=np.float32)
    lw_w = left_wing.width
    rw_w = right_wing.width
    arr[:, :lw_w - f_w] = lw_arr[:, :lw_w - f_w]
    for i in range(f_w):
        a = 1.0 - (i + 1) / (f_w + 1)
        arr[:, lw_w - f_w + i] = a * lw_arr[:, lw_w - f_w + i] + (1.0 - a) * arr[:, lw_w - f_w + i]
    rx0 = W - rw_w
    arr[:, rx0 + f_w:] = rw_arr[:, f_w:]
    for i in range(f_w):
        a = (i + 1) / (f_w + 1)
        arr[:, rx0 + i] = a * rw_arr[:, i] + (1.0 - a) * arr[:, rx0 + i]
    return Image.fromarray(np.clip(np.round(arr), 0, 255).astype(np.uint8), mode="RGB")


def harmonize_slabs(slabs: list[Image.Image], strength: float = 0.65) -> list[Image.Image]:
    means = [np.array(s, dtype=np.float32).mean(axis=(0, 1)) for s in slabs]
    gmean = np.mean(means, axis=0)
    out = []
    for s, m in zip(slabs, means):
        arr = np.array(s, dtype=np.float32)
        t = (1.0 - strength) * m + strength * gmean
        arr = np.clip(arr * (t / np.maximum(m, 1.0)), 0, 255)
        out.append(Image.fromarray(arr.astype(np.uint8), mode="RGB"))
    return out


def paste_radial_emblem(floor_rgba: Image.Image, emb_src: Image.Image, cx: int, cy: int, emb_w: int, hard_r: float = 0.88, outer_r: float = 0.99) -> None:
    emb_h = int(round(emb_w * (emb_src.height / emb_src.width)))
    emb_r = emb_src.resize((emb_w, emb_h), Image.Resampling.LANCZOS)
    ey, ex = np.ogrid[:emb_h, :emb_w]
    nx = (ex - emb_w / 2.0) / (emb_w * 0.50)
    ny = (ey - emb_h / 2.0) / (emb_h * 0.50)
    rad = np.sqrt(nx * nx + ny * ny)
    alpha = np.clip((outer_r - rad) / max(0.01, outer_r - hard_r), 0.0, 1.0)
    emb_rgba = emb_r.convert("RGBA")
    emb_rgba.putalpha(Image.fromarray((alpha * 255).astype(np.uint8), mode="L"))
    floor_rgba.alpha_composite(emb_rgba, (cx - emb_w // 2, cy - emb_h // 2))


def draw_platform_shadow(canvas: Image.Image, x1: int, y1: int, x2: int, y2: int, pad: int = 12, alpha: int = 145) -> None:
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    d.rectangle([max(0, x1 - pad), max(0, y1 + 6), min(W - 1, x2 + pad), min(H - 1, y2 + pad + 4)], fill=(12, 10, 22, alpha))
    ov = ov.filter(ImageFilter.GaussianBlur(radius=6))
    canvas.alpha_composite(ov)


def paste_alpha_safe(canvas: Image.Image, prop_rgba: Image.Image, x: int, y: int) -> None:
    pw, ph = prop_rgba.size
    sx0 = max(0, -x)
    sy0 = max(0, -y)
    sx1 = min(pw, W - x)
    sy1 = min(ph, H - y)
    if sx1 <= sx0 or sy1 <= sy0:
        return
    crop = prop_rgba.crop((sx0, sy0, sx1, sy1))
    canvas.alpha_composite(crop, (max(0, x), max(0, y)))


def assemble_stone_rim(
    canvas: Image.Image,
    src: Image.Image,
    x1: int, y1: int, x2: int, y2: int,
    rim_w: int,
    top_box: tuple[int, int, int, int],
    bot_box: tuple[int, int, int, int],
    left_box: tuple[int, int, int, int],
    right_box: tuple[int, int, int, int],
    tl_box: tuple[int, int, int, int],
    tr_box: tuple[int, int, int, int],
    bl_box: tuple[int, int, int, int],
    br_box: tuple[int, int, int, int],
) -> None:
    sq_w, sq_h = x2 - x1, y2 - y1
    canvas.paste(tile_h(src.crop(top_box), sq_w, rim_w), (x1, y1 - rim_w))
    canvas.paste(tile_h(src.crop(bot_box), sq_w, rim_w), (x1, y2))
    canvas.paste(tile_v(src.crop(left_box), rim_w, sq_h), (x1 - rim_w, y1))
    canvas.paste(tile_v(src.crop(right_box), rim_w, sq_h), (x2, y1))
    for sbox, dst in [(tl_box, (x1 - rim_w, y1 - rim_w)), (tr_box, (x2, y1 - rim_w)), (bl_box, (x1 - rim_w, y2)), (br_box, (x2, y2))]:
        canvas.paste(src.crop(sbox).resize((rim_w, rim_w), Image.Resampling.LANCZOS), dst)


# ==============================================================================
# 0. LOBBY — Sanctuary of Dawn (1920x1080, Arch-Free, MASSIVE Expanded 1360x680 20x20 Diamond!)
# ==============================================================================
def _extract_lobby_prop_alpha(
    src_arr: np.ndarray,
    box: tuple[int, int, int, int],
    bg_rgb: tuple[float, float, float] = (64.0, 69.0, 96.0),
    thresh: float = 22.0,
    pad: int = 1,
    extra_bg_fn=None,
) -> Image.Image:
    x0, y0, x1, y1 = box
    patch = src_arr[y0:y1, x0:x1].copy()
    h, w, _ = patch.shape
    bg = np.array(bg_rgb, dtype=np.float32)

    d_floor = np.linalg.norm(patch - bg, axis=2)
    lum = patch.mean(axis=2)
    is_bg = (d_floor < thresh) | ((lum < 68) & ((patch[:, :, 2] - patch[:, :, 0]) > 10) & (lum > 24))

    forced = None
    if extra_bg_fn is not None:
        yy, xx = np.mgrid[:h, :w]
        forced = extra_bg_fn(x0 + xx, y0 + yy)
        is_bg = is_bg | forced

    visited = np.zeros((h, w), dtype=bool)
    stack: list[tuple[int, int]] = []
    for x in range(w):
        for y in (0, h - 1):
            if is_bg[y, x] and not visited[y, x]:
                visited[y, x] = True
                stack.append((y, x))
    for y in range(h):
        for x in (0, w - 1):
            if is_bg[y, x] and not visited[y, x]:
                visited[y, x] = True
                stack.append((y, x))
    if forced is not None:
        fy, fx = np.where(forced)
        for y, x in zip(fy, fx):
            if not visited[y, x]:
                visited[y, x] = True
                stack.append((int(y), int(x)))

    while stack:
        cy, cx = stack.pop()
        for ny, nx in ((cy - 1, cx), (cy + 1, cx), (cy, cx - 1), (cy, cx + 1)):
            if 0 <= ny < h and 0 <= nx < w and not visited[ny, nx] and is_bg[ny, nx]:
                visited[ny, nx] = True
                stack.append((ny, nx))

    fg = (~visited).astype(np.uint8) * 255
    mask = Image.fromarray(fg, mode="L")
    if pad > 0:
        mask = mask.filter(ImageFilter.MaxFilter(pad * 2 + 1))
    if forced is not None:
        m_arr = np.array(mask, dtype=np.uint8)
        m_arr[forced] = 0
        mask = Image.fromarray(m_arr, mode="L")

    rgba = Image.fromarray(patch.astype(np.uint8), mode="RGB").convert("RGBA")
    rgba.putalpha(mask)
    return rgba


def _extract_single_closed_coffin(src_arr: np.ndarray) -> Image.Image:
    """Extract 100% unclipped, strictly single-component Master Closed Coffin (Coffin #3)."""
    x0, y0, x1, y1 = 774, 414, 852, 480
    patch = src_arr[y0:y1, x0:x1].copy()
    h, w, _ = patch.shape
    bg = np.array([64.0, 69.0, 96.0], dtype=np.float32)

    d_floor = np.linalg.norm(patch - bg, axis=2)
    lum = patch.mean(axis=2)
    blue_excess = patch[:, :, 2] - patch[:, :, 0]
    is_slate = (d_floor < 16.0) | ((lum < 64.0) & (blue_excess > 14.0))

    # Strict 2:1 diagonal aisle fences isolating Coffin #3 cleanly from Coffin #4 (top-right) & Coffin #2 (bottom-left)
    yy_m, xx_m = np.mgrid[:h, :w]
    aisle_tr = (xx_m - 2.0 * yy_m) > 15.0
    aisle_bl = (2.0 * yy_m - xx_m) > 84.0
    is_slate = is_slate | aisle_tr | aisle_bl

    fg_cand = ~is_slate
    visited = np.zeros((h, w), dtype=bool)
    cy0, cx0 = h // 2, w // 2
    stack = [(cy0, cx0)]
    visited[cy0, cx0] = True
    while stack:
        cy, cx = stack.pop()
        for ny, nx in ((cy - 1, cx), (cy + 1, cx), (cy, cx - 1), (cy, cx + 1)):
            if 0 <= ny < h and 0 <= nx < w and not visited[ny, nx] and fg_cand[ny, nx]:
                visited[ny, nx] = True
                stack.append((ny, nx))

    mask_im = Image.fromarray((visited.astype(np.uint8) * 255), mode="L").filter(ImageFilter.MaxFilter(3))
    m_arr = np.array(mask_im, dtype=bool)
    # Fill any tiny interior 1px holes
    ext = np.zeros((h, w), dtype=bool)
    st = []
    for x in range(w):
        for y in (0, h - 1):
            if not m_arr[y, x] and not ext[y, x]:
                ext[y, x] = True
                st.append((y, x))
    for y in range(h):
        for x in (0, w - 1):
            if not m_arr[y, x] and not ext[y, x]:
                ext[y, x] = True
                st.append((y, x))
    while st:
        cy, cx = st.pop()
        for ny, nx in ((cy - 1, cx), (cy + 1, cx), (cy, cx - 1), (cy, cx + 1)):
            if 0 <= ny < h and 0 <= nx < w and not ext[ny, nx] and not m_arr[ny, nx]:
                ext[ny, nx] = True
                st.append((ny, nx))

    solid_mask = Image.fromarray(((~ext).astype(np.uint8) * 255), mode="L")
    rgba = Image.fromarray(patch.astype(np.uint8), mode="RGB").convert("RGBA")
    rgba.putalpha(solid_mask)
    return rgba


def _build_open_coffin(closed_rgba: Image.Image) -> Image.Image:
    """
    Craft a matching Style A OPEN Stasis Coffin from the intact Master Closed Coffin:
    - Exact same marble plinth & walls, carved deep hollow recessed interior trough with
      subtle pale cyan-blue awakened stasis glow, plus carved marble lid slid neatly open behind!
    """
    cw, ch = closed_rgba.size
    ow, oh = 96, 80
    ox, oy = 6, 12

    c_arr = np.array(closed_rgba, dtype=np.uint8)
    yy, xx = np.mgrid[:ch, :cw]
    dx, dy = xx - 38.0, yy - 22.0
    inv = 1.0 / (1.0 + 0.25) ** 0.5
    u = (dx + 0.5 * dy) * inv
    v = (-0.5 * dx + dy) * inv

    def capsule_pts(u_half: float, v_rad: float, u_off: float = 0.0, v_off: float = 0.0, n: int = 36):
        pts = []
        for i in range(n):
            ang = 2.0 * np.pi * i / n
            ca, sa = np.cos(ang), np.sin(ang)
            uu = u_off + (u_half if ca >= 0 else -u_half) + (v_rad * 1.15) * ca
            vv = v_off + v_rad * sa
            pts.append((38.0 + (uu - 0.5 * vv) * inv, 22.0 + (0.5 * uu + vv) * inv))
        return pts

    cap_d = (np.maximum(0.0, np.abs(u) - 13.5) / 11.0) ** 2 + (v / 8.8) ** 2
    in_lid = (cap_d <= 1.0) & (c_arr[:, :, 3] > 128)
    lid_arr = c_arr.copy()
    lid_arr[~in_lid, 3] = 0
    lid_im = Image.fromarray(lid_arr, mode="RGBA")
    lid_dil = lid_im.split()[3].filter(ImageFilter.MaxFilter(3))
    lid_out = Image.new("RGBA", (cw, ch), (33, 27, 43, 255))
    lid_out.putalpha(lid_dil)
    lid_out.alpha_composite(lid_im)

    body = closed_rgba.copy()
    bd = ImageDraw.Draw(body)
    bd.polygon(capsule_pts(14.0, 9.2, -0.5, -0.2), fill=(178, 174, 196, 255), outline=(33, 27, 43, 255))
    bd.polygon(capsule_pts(13.2, 8.3, -0.5, -0.4), fill=(216, 214, 228, 255), outline=(142, 138, 164, 255))

    hole_pts = capsule_pts(11.4, 5.8, -0.5, 0.0)
    hole_mask = Image.new("L", (cw, ch), 0)
    ImageDraw.Draw(hole_mask).polygon(hole_pts, fill=255)

    trough = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    td = ImageDraw.Draw(trough)
    td.polygon(hole_pts, fill=(72, 74, 102, 255))
    td.polygon([(px, py + 4.0) for (px, py) in hole_pts], fill=(26, 28, 52, 255), outline=(33, 27, 43, 255))
    td.polygon([(px, py + 4.6) for (px, py) in capsule_pts(8.8, 3.6, -0.5, 0.0)], fill=(58, 128, 176, 165))
    td.polygon([(px, py + 5.2) for (px, py) in capsule_pts(6.2, 2.0, -0.5, 0.0)], fill=(124, 214, 244, 145))

    body.paste(trough, (0, 0), hole_mask)
    ImageDraw.Draw(body).polygon(hole_pts, outline=(33, 27, 43, 255))

    out = Image.new("RGBA", (ow, oh), (0, 0, 0, 0))
    lid_dx, lid_dy = ox + 11, oy - 8
    sh_alpha = lid_out.split()[3].point(lambda a: int(a * 0.45))
    sh_fill = Image.new("RGBA", (cw, ch), (14, 12, 26, 255))
    sh_fill.putalpha(sh_alpha)
    out.alpha_composite(sh_fill, (lid_dx, lid_dy + 4))
    out.alpha_composite(lid_out, (lid_dx, lid_dy))
    out.alpha_composite(body, (ox, oy))
    return out


def build_lobby_1920(src: Image.Image) -> Image.Image:
    """
    Build the MASSIVE expanded 1920x1080 Sanctuary of Dawn Lobby:
      - Expands playable 2:1 Sanctuary diamond from cramped ~890x445 -> spacious 1360x680 (20x20 tiles, ~3.8x free walkable space!)
      - Preserves arch-free North bridge, upper golden cathedral doorway, all 4 big waterfalls + 4 small spouts,
        South bridge, and continuous starry reflection moat around all 4 sides!
      - Places all 5 authentic Lobby landmarks at crisp natural scale with generous walking room around each!
    """
    orig = np.array(src, dtype=np.float32)

    cw, ch = 1180, 664
    cx0 = (src.width - cw) // 2   # 82
    cy0 = 38                      # diamond center (672, 404) -> (960, 595)
    scale = W / cw                # 1.62712
    base_im = src.crop((cx0, cy0, cx0 + cw, cy0 + ch)).resize((W, H), Image.Resampling.LANCZOS)
    canvas = base_im.convert("RGBA")

    CX, CY = 960, int(round((404 - cy0) * scale))  # (960, 595)
    RX, RY = 680, 340                              # 1360 x 680 px playable diamond (20x20 tiles!)
    WALL_H = 44

    # Equalized 2x2 spotless slate tile swatch -> uniform 20x20 diamond floor (zero diagonal stripe!)
    ux, uy = 21.583, 10.917
    vx, vy = -21.625, 10.875
    ox, oy = 801.5, 335.3
    q_means = {}
    for su in (0, 1):
        for sv in (0, 1):
            pts = [
                orig[int(round(oy + iu * uy + iv * vy)), int(round(ox + iu * ux + iv * vx))]
                for iu in np.linspace(su + 0.15, su + 0.85, 12)
                for iv in np.linspace(sv + 0.15, sv + 0.85, 12)
            ]
            q_means[(su, sv)] = np.mean(pts, axis=0)
    g_tile_mean = np.mean(list(q_means.values()), axis=0)
    q_scale = {k: g_tile_mean / np.maximum(v, 1.0) for k, v in q_means.items()}

    fl_w, fl_h = RX * 2, RY * 2
    yy_f, xx_f = np.mgrid[:fl_h, :fl_w]
    dx = xx_f - RX
    dy = yy_f - RY
    in_diam = (np.abs(dx) / float(RX) + np.abs(dy) / float(RY)) <= 1.0

    dx_n, dy_n = dx, dy + RY
    u = 10.0 * (dx_n / float(RX) + dy_n / float(RY))
    v = 10.0 * (-dx_n / float(RX) + dy_n / float(RY))
    u_mod, v_mod = u % 2.0, v % 2.0
    su_idx, sv_idx = (u_mod >= 1.0).astype(int), (v_mod >= 1.0).astype(int)

    sx = np.clip(np.round(ox + u_mod * ux + v_mod * vx).astype(int), 0, orig.shape[1] - 1)
    sy = np.clip(np.round(oy + u_mod * uy + v_mod * vy).astype(int), 0, orig.shape[0] - 1)
    fl_rgb = orig[sy, sx].copy()
    for su in (0, 1):
        for sv in (0, 1):
            fl_rgb[(su_idx == su) & (sv_idx == sv)] *= q_scale[(su, sv)]

    r_norm = np.sqrt((dx / float(RX)) ** 2 + (dy / float(RY)) ** 2)
    vig = 1.03 - 0.08 * np.clip(r_norm, 0.0, 1.0)
    fl_rgb = np.clip(fl_rgb * vig[:, :, None], 0, 255).astype(np.uint8)
    floor_rgba = Image.fromarray(np.dstack([fl_rgb, (in_diam.astype(np.uint8) * 255)]), mode="RGBA")

    # SW/SE stone masonry walls + water ripples + beveled pearl-stone coping
    wall_layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    wd = ImageDraw.Draw(wall_layer)
    p_w, p_n, p_e, p_s = (CX - RX, CY), (CX, CY - RY), (CX + RX, CY), (CX, CY + RY)

    for off, col in [(WALL_H + 14, (14, 18, 40, 130)), (WALL_H + 7, (18, 24, 50, 175))]:
        wd.line([(p_w[0] - 8, p_w[1] + off), (p_s[0], p_s[1] + off)], fill=col, width=10)
        wd.line([(p_s[0], p_s[1] + off), (p_e[0] + 8, p_e[1] + off)], fill=col, width=10)

    sw_poly = [(p_w[0] - 10, p_w[1] + 2), (p_s[0], p_s[1] + 8), (p_s[0], p_s[1] + 8 + WALL_H), (p_w[0] - 10, p_w[1] + 2 + WALL_H)]
    se_poly = [(p_s[0], p_s[1] + 8), (p_e[0] + 10, p_e[1] + 2), (p_e[0] + 10, p_e[1] + 2 + WALL_H), (p_s[0], p_s[1] + 8 + WALL_H)]
    wd.polygon(sw_poly, fill=(70, 74, 98, 255), outline=(33, 27, 43, 255))
    wd.polygon(se_poly, fill=(58, 62, 86, 255), outline=(33, 27, 43, 255))

    for course_i, dy_c in enumerate([13, 26, 39]):
        wd.line([(p_w[0] - 9, p_w[1] + 2 + dy_c), (p_s[0], p_s[1] + 8 + dy_c)], fill=(33, 27, 43, 235), width=2)
        wd.line([(p_w[0] - 9, p_w[1] + 4 + dy_c), (p_s[0], p_s[1] + 10 + dy_c)], fill=(86, 92, 118, 120), width=1)
        wd.line([(p_s[0], p_s[1] + 8 + dy_c), (p_e[0] + 9, p_e[1] + 2 + dy_c)], fill=(33, 27, 43, 235), width=2)
        wd.line([(p_s[0], p_s[1] + 10 + dy_c), (p_e[0] + 9, p_e[1] + 4 + dy_c)], fill=(74, 78, 104, 120), width=1)
        y_top_c, y_bot_c = 2 + (dy_c - 13), 2 + dy_c
        stagger = (course_i % 2) * 20
        for step_x in range(28 + stagger, RX - 10, 42):
            jx = p_w[0] + step_x
            jy_base = p_w[1] + int(round(0.5 * step_x))
            wd.line([(jx, jy_base + y_top_c), (jx, jy_base + y_bot_c)], fill=(33, 27, 43, 220), width=2)
            jx2 = p_e[0] - step_x
            wd.line([(jx2, jy_base + y_top_c), (jx2, jy_base + y_bot_c)], fill=(33, 27, 43, 220), width=2)

    for step_x in range(10, RX - 6, 48):
        jx = p_w[0] + step_x
        jy = p_w[1] + int(round(0.5 * step_x)) + WALL_H + 5
        wd.line([(jx, jy), (jx + 26, jy + 13)], fill=(120, 165, 215, 130), width=2)
        jx2 = p_e[0] - step_x
        wd.line([(jx2, jy), (jx2 - 26, jy + 13)], fill=(120, 165, 215, 130), width=2)

    cop_out = [(p_n[0], p_n[1] - 9), (p_e[0] + 16, p_e[1]), (p_s[0], p_s[1] + 9), (p_w[0] - 16, p_w[1])]
    wd.polygon(cop_out, fill=(116, 120, 146, 255), outline=(33, 27, 43, 255))
    wd.line([(p_w[0] - 14, p_w[1]), (p_n[0], p_n[1] - 8), (p_e[0] + 14, p_e[1])], fill=(154, 158, 184, 255), width=3)
    wd.line([(p_w[0] - 14, p_w[1] + 1), (p_s[0], p_s[1] + 8), (p_e[0] + 14, p_e[1] + 1)], fill=(96, 100, 126, 255), width=3)
    for s in range(34, RX, 34):
        wd.line([(p_w[0] - 14 + s, p_w[1] - s // 2), (p_w[0] + s, p_w[1] - s // 2 + 5)], fill=(33, 27, 43, 210), width=2)
        wd.line([(p_e[0] + 14 - s, p_e[1] - s // 2), (p_e[0] - s, p_e[1] - s // 2 + 5)], fill=(33, 27, 43, 210), width=2)
        wd.line([(p_w[0] - 14 + s, p_w[1] + s // 2), (p_w[0] + s, p_w[1] + s // 2 - 4)], fill=(33, 27, 43, 210), width=2)
        wd.line([(p_e[0] + 14 - s, p_e[1] + s // 2), (p_e[0] - s, p_e[1] + s // 2 - 4)], fill=(33, 27, 43, 210), width=2)

    canvas.alpha_composite(wall_layer)
    canvas.alpha_composite(floor_rgba, (CX - RX, CY - RY))
    ImageDraw.Draw(canvas).polygon([p_n, p_e, p_s, p_w], outline=(33, 27, 43, 255), width=2)

    # Seamless North & South bridge docks
    nb_strip = base_im.crop((868, 175, 1052, 305))
    nb_arr = np.array(nb_strip, dtype=np.uint8)
    nby, nbx = np.mgrid[:nb_arr.shape[0], :nb_arr.shape[1]]
    above_nv = (175 + nby) <= (CY - RY + 0.5 * np.abs((868 + nbx) - CX))
    canvas.alpha_composite(Image.fromarray(np.dstack([nb_arr, (above_nv.astype(np.uint8) * 255)]), mode="RGBA"), (868, 175))

    water_bg = (28.0, 38.0, 74.0)
    nl_pier = _extract_lobby_prop_alpha(orig, (610, 238, 628, 274), bg_rgb=water_bg, thresh=26.0, pad=1)
    nr_pier = _extract_lobby_prop_alpha(orig, (716, 238, 734, 274), bg_rgb=water_bg, thresh=26.0, pad=1)
    pw, ph = int(round(nl_pier.width * scale)), int(round(nl_pier.height * scale))
    canvas.alpha_composite(nl_pier.resize((pw, ph), Image.Resampling.LANCZOS), (850, 303 - ph + 4))
    canvas.alpha_composite(nr_pier.resize((pw, ph), Image.Resampling.LANCZOS), (1070 - pw, 303 - ph + 4))

    sb_strip = base_im.crop((868, 886, 1052, 1080))
    sb_arr = np.array(sb_strip, dtype=np.uint8)
    sby, sbx = np.mgrid[:sb_arr.shape[0], :sb_arr.shape[1]]
    below_sv = (886 + sby) >= (CY + RY - 0.5 * np.abs((868 + sbx) - CX))
    canvas.alpha_composite(Image.fromarray(np.dstack([sb_arr, (below_sv.astype(np.uint8) * 255)]), mode="RGBA"), (868, 886))

    sl_post = _extract_lobby_prop_alpha(orig, (611, 521, 631, 558), bg_rgb=(64.0, 69.0, 96.0), thresh=22.0, pad=1)
    sr_post = _extract_lobby_prop_alpha(orig, (713, 521, 733, 558), bg_rgb=(64.0, 69.0, 96.0), thresh=22.0, pad=1)
    spw, sph = int(round(sl_post.width * scale)), int(round(sl_post.height * scale))
    canvas.alpha_composite(sl_post.resize((spw, sph), Image.Resampling.LANCZOS), (851, 876))
    canvas.alpha_composite(sr_post.resize((spw, sph), Image.Resampling.LANCZOS), (1069 - spw, 876))

    cd = ImageDraw.Draw(canvas)
    cd.line([(868, 301), (960, 255), (1052, 301)], fill=(33, 27, 43, 255), width=3)
    cd.line([(868, 889), (960, 935), (1052, 889)], fill=(33, 27, 43, 255), width=3)

    # All 5 Authentic Lobby Prop Groups placed spaciously at crisp natural scale!
    prop_sc = 1.24
    slate_bg = (64.0, 69.0, 96.0)

    # 1) Central 12-Hour Golden Clockface (322x180)
    clk_raw = src.crop((550, 336, 794, 472))
    clk_w, clk_h = int(round(clk_raw.width * 1.32)), int(round(clk_raw.height * 1.32))
    clk_r = clk_raw.resize((clk_w, clk_h), Image.Resampling.LANCZOS)
    ey, ex = np.ogrid[:clk_h, :clk_w]
    rad = np.sqrt(((ex - clk_w / 2.0) / (clk_w * 0.47)) ** 2 + ((ey - clk_h / 2.0) / (clk_h * 0.47)) ** 2)
    clk_rgba = clk_r.convert("RGBA")
    clk_rgba.putalpha(Image.fromarray((np.clip((1.00 - rad) / 0.08, 0.0, 1.0) * 255).astype(np.uint8), mode="L"))
    canvas.alpha_composite(clk_rgba, (CX - clk_w // 2, CY - clk_h // 2))

    # 2) Constellation Pedestal Orb (NW quadrant)
    orb_rgba = _extract_lobby_prop_alpha(
        orig, (546, 250, 616, 338), slate_bg, thresh=22.0, pad=1,
        extra_bg_fn=lambda wx, wy: (wx < 566) & (wy < 306),
    )
    ow, oh = int(round(orb_rgba.width * prop_sc)), int(round(orb_rgba.height * prop_sc))
    canvas.alpha_composite(orb_rgba.resize((ow, oh), Image.Resampling.LANCZOS), (685, 382))

    # 3) 4 Blue Memorial Flowerbeds (NW edge — I~IV시 4 fallen heroes!)
    flw_rgba = _extract_lobby_prop_alpha(
        orig, (392, 322, 516, 454), slate_bg, thresh=22.0, pad=1,
        extra_bg_fn=lambda wx, wy: wy > (404.0 + 0.5 * (wx - 360.0) - 6.0),
    )
    fw, fh = int(round(flw_rgba.width * prop_sc)), int(round(flw_rgba.height * prop_sc))
    canvas.alpha_composite(flw_rgba.resize((fw, fh), Image.Resampling.LANCZOS), (425, 472))

    # 4) 8 Pearl-Amethyst Stasis Coffins (Lore: 4 OPEN awakened heroes on SW wing + 4 CLOSED sleeping heroes on SE wing!)
    closed_master = _extract_single_closed_coffin(orig)
    open_master_se = _build_open_coffin(closed_master)
    open_master_sw = open_master_se.transpose(Image.Transpose.FLIP_LEFT_RIGHT)

    cl_w, cl_h = int(round(closed_master.width * prop_sc)), int(round(closed_master.height * prop_sc))
    op_w, op_h = int(round(open_master_sw.width * prop_sc)), int(round(open_master_sw.height * prop_sc))
    closed_r = closed_master.resize((cl_w, cl_h), Image.Resampling.LANCZOS)
    open_sw_r = open_master_sw.resize((op_w, op_h), Image.Resampling.LANCZOS)

    # 4 CLOSED sleeping coffins cleanly aligned along SE wing (back-to-front painter's order: top-right -> bottom-left)
    se_closed_pos = [(1234, 636), (1164, 671), (1094, 706), (1024, 741)]
    for cx_c, cy_c in se_closed_pos:
        canvas.alpha_composite(closed_r, (cx_c, cy_c))

    # 4 OPEN awakened coffins cleanly mirrored along SW wing (back-to-front painter's order: top-left -> bottom-right)
    # Note: open_sw_r has lid behind-left and base anchor offset at (15px, 15px) inside (op_w, op_h)
    sw_open_pos = [(578, 621), (648, 656), (718, 691), (788, 726)]
    for cx_o, cy_o in sw_open_pos:
        canvas.alpha_composite(open_sw_r, (cx_o, cy_o))

    # 5) Straw Practice Dummy on Woven Mat (spacious East training corner, strictly exclude East coping!)
    dum_rgba = _extract_lobby_prop_alpha(
        orig, (894, 342, 966, 438), slate_bg, thresh=22.0, pad=1,
        extra_bg_fn=lambda wx, wy: wy > (560.0 - 0.5 * (wx - 672.0) - 10.0),
    )
    dw, dh = int(round(dum_rgba.width * prop_sc)), int(round(dum_rgba.height * prop_sc))
    canvas.alpha_composite(dum_rgba.resize((dw, dh), Image.Resampling.LANCZOS), (1440, 535))

    return finalize_pixel_hd(canvas, colors=144, sharp=1.16)


# ==============================================================================
# 1. STAGE 1 — Village Square (1920x1080, Proposal B 960x927 10x10, NO TOP GATEHOUSE!)
# ==============================================================================
def build_stage1_1920(src: Image.Image) -> Image.Image:
    bg_base = s1p.build_outer_plaza_backdrop(src)
    # Build exact Proposal B (960x927, 10x10) WITHOUT the North Gatehouse!
    grid_n = 10
    sq_w = 960
    sq_h = int(round(sq_w * SIN75))  # 927
    x1, y1 = (W - sq_w) // 2, 98
    x2, y2 = x1 + sq_w, y1 + sq_h
    cx = W // 2
    rim_sc = 1.12
    rim_w = max(10, int(round(12 * rim_sc)))
    step_h = max(16, int(round(22 * rim_sc)))

    canvas = bg_base.copy().convert("RGBA")

    # Fix top cobblestone road cleanly (crop y=0..48 ONLY to exclude the 6 white battlement dots at y=52..60!)
    scale_y = H / src.height
    clean_top_road = src.crop((600, 0, 744, 48)).resize((int(round(144 * scale_y)), int(round(48 * scale_y))), Image.Resampling.LANCZOS)
    clean_top_road = ImageEnhance.Brightness(clean_top_road).enhance(0.90)
    road_x = (W - clean_top_road.width) // 2
    canvas.paste(clean_top_road, (road_x, 0))
    canvas.paste(clean_top_road, (road_x, clean_top_road.height))

    SX0, SY0, STW, STH = 420, 161, 84, 81
    def get_slab(c: int, r: int, inset: int = 0) -> Image.Image:
        return src.crop((SX0 + c * STW + inset, SY0 + r * STH + inset, SX0 + (c + 1) * STW - inset, SY0 + (r + 1) * STH - inset))

    clean_coords = [
        (1, 0), (4, 0), (0, 1), (1, 1), (4, 1), (5, 1),
        (0, 2), (5, 2), (0, 3), (5, 3),
        (0, 4), (1, 4), (4, 4), (5, 4), (1, 5), (2, 5), (3, 5), (4, 5),
    ]
    clean_slabs = harmonize_slabs([get_slab(c, r, inset=3) for c, r in clean_coords], 0.65)
    corners = {(0, 0): get_slab(0, 0), (grid_n - 1, 0): get_slab(5, 0), (0, grid_n - 1): get_slab(0, 5), (grid_n - 1, grid_n - 1): get_slab(5, 5)}

    floor_im = Image.new("RGB", (sq_w, sq_h), (68, 72, 98))
    xs = [int(round(sq_w * i / grid_n)) for i in range(grid_n + 1)]
    ys = [int(round(sq_h * i / grid_n)) for i in range(grid_n + 1)]
    for r in range(grid_n):
        for c in range(grid_n):
            tw, th = xs[c + 1] - xs[c], ys[r + 1] - ys[r]
            if (c, r) in corners:
                slab = corners[(c, r)]
            else:
                slab = clean_slabs[(r * 7 + c * 11 + (r // 2) * 3 + (c // 3) * 5) % len(clean_slabs)]
                if ((r * 3 + c * 5) % 4) == 2:
                    slab = slab.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
            floor_im.paste(slab.resize((tw, th), Image.Resampling.LANCZOS), (xs[c], ys[r]))

    fd = ImageDraw.Draw(floor_im)
    for c in range(1, grid_n):
        fd.line([(xs[c] - 1, 0), (xs[c] - 1, sq_h)], fill=(38, 36, 54), width=2)
    for r in range(1, grid_n):
        fd.line([(0, ys[r] - 1), (sq_w, ys[r] - 1)], fill=(38, 36, 54), width=2)

    floor_rgba = floor_im.convert("RGBA")
    emb_src = src.crop((SX0 + 2 * STW, SY0 + 2 * STH, SX0 + 4 * STW, SY0 + 4 * STH))
    paste_radial_emblem(floor_rgba, emb_src, sq_w // 2, sq_h // 2, int(round(sq_w * 0.26)), hard_r=0.90, outer_r=1.00)

    draw_platform_shadow(canvas, x1 - rim_w, y1 - rim_w, x2 + rim_w, y2 + rim_w + step_h)
    assemble_stone_rim(
        canvas, src, x1, y1, x2, y2, rim_w,
        (430, 148, 580, 161), (430, 647, 580, 659),
        (408, 180, 420, 340), (924, 180, 936, 340),
        (408, 148, 420, 161), (924, 148, 936, 161),
        (408, 647, 420, 659), (924, 647, 936, 659),
    )

    # Golden-cracked front step face
    full_step_w = sq_w + 2 * rim_w
    half_w = full_step_w // 2
    step_comb = Image.new("RGB", (full_step_w, step_h))
    step_comb.paste(tile_h(src.crop((420, 659, 592, 681)), half_w, step_h), (0, 0))
    step_comb.paste(tile_h(src.crop((752, 659, 924, 681)), full_step_w - half_w, step_h), (half_w, 0))
    canvas.paste(step_comb, (x1 - rim_w, y2 + rim_w))

    canvas.paste(floor_rgba.convert("RGB"), (x1, y1))
    cd = ImageDraw.Draw(canvas)
    cd.rectangle([x1 - rim_w, y1 - rim_w, x2 + rim_w - 1, min(H - 1, y2 + rim_w + step_h - 1)], outline=(33, 27, 43, 255), width=2)
    cd.rectangle([x1, y1, x2 - 1, y2 - 1], outline=(33, 27, 43, 230), width=2)

    # ------------------------------------------------------------------
    # 4-Way Pearl-Stone Entry Stairs (South, North, West, East) — unified Style A!
    # ------------------------------------------------------------------
    cy = (y1 + y2) // 2
    # Source South stairs from SRC_RAW: x=597..747 (150px wide), y=647..699 (52px tall)
    # (includes left/right low pearl-stone cheek curbs + 4 horizontal pearl-stone steps)
    st_south_raw = src.crop((597, 647, 747, 700))
    st_w = int(round(st_south_raw.width * 1.04))   # 156px wide
    st_h = int(round(st_south_raw.height * 1.04))  # 55px tall
    st_south = st_south_raw.resize((st_w, st_h), Image.Resampling.LANCZOS)

    # 1) South stairs (bottom center)
    canvas.paste(st_south, (cx - st_w // 2, y2))

    # 2) North stairs (top center — stepping down northward onto top cobblestone road!)
    # Take the 4 pearl-stone steps + flat cheek curbs (exclude bottom front drop-off y=690..700), flip vertically
    st_north_raw = src.crop((597, 647, 747, 691)).transpose(Image.Transpose.FLIP_TOP_BOTTOM)
    nh = int(round(st_north_raw.height * 1.02))  # 45px tall (authentic 75-deg foreshortened North stairs)
    st_north = st_north_raw.resize((st_w, nh), Image.Resampling.LANCZOS)
    # Subtle soft drop shadow behind top edge of North stairs + crisp #211b2b outline
    n_x0 = cx - st_w // 2
    n_y0 = y1 - rim_w - nh + 12  # flush landing with top rim & inner slate edge
    sh_n = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(sh_n).rectangle([n_x0 - 4, max(0, n_y0 - 5), n_x0 + st_w + 4, n_y0 + nh], fill=(14, 12, 24, 125))
    canvas.alpha_composite(sh_n.filter(ImageFilter.GaussianBlur(radius=3)))
    canvas.paste(st_north, (n_x0, n_y0))
    ImageDraw.Draw(canvas).rectangle([n_x0, n_y0, n_x0 + st_w - 1, n_y0 + nh - 1], outline=(33, 27, 43, 255), width=2)

    # 3) West & East stairs (left & right center — stepping down onto horizontal cobblestone walkways!)
    # Build West stair treads cleanly by rotating the 4 pearl-stone steps 90 deg CW (ROTATE_270):
    #   top of South stairs (platform level) -> right side (flush with platform's left rim)
    #   bottom of South stairs (lowest step) -> left side (stepping down onto West cobblestone!)
    # Keep 75-deg overhead lighting physically consistent: bright flat top cheek curb + shaded bottom front drop-off face!
    side_span = st_w          # 156px vertical height (exact match to North/South stair width!)
    side_proj = 48            # 48px horizontal projection outside rim
    drop_face_h = 10          # front vertical stone drop-off face under bottom cheek curb (matches 75-deg lighting!)
    curb_t = 11               # cheek curb thickness

    # Extract pure interior 4-step treads (x=609..735, y=648..690) and rotate 90 deg CW for West
    treads_src = src.crop((609, 648, 735, 690)).transpose(Image.Transpose.ROTATE_270)
    treads_w = treads_src.resize((side_proj, side_span - 2 * curb_t), Image.Resampling.LANCZOS)

    # Build a crisp reusable West stair sprite (RGBA, size: side_proj x (side_span + drop_face_h))
    west_im = Image.new("RGBA", (side_proj, side_span + drop_face_h), (0, 0, 0, 0))
    west_im.paste(treads_w.convert("RGBA"), (0, curb_t))
    # Top pearl-stone cheek curb (bright overhead stone from horizontal top rim segment)
    top_curb = tile_h(src.crop((430, 148, 560, 160)), side_proj, curb_t)
    west_im.paste(top_curb.convert("RGBA"), (0, 0))
    # Bottom pearl-stone cheek curb (flat top + cool-shaded vertical front drop-off face below!)
    bot_curb_top = tile_h(src.crop((430, 647, 560, 658)), side_proj, curb_t)
    bot_curb_face = Image.new("RGB", (side_proj, drop_face_h), (104, 106, 128))
    bfd = ImageDraw.Draw(bot_curb_face)
    bfd.rectangle([0, 0, side_proj - 1, drop_face_h - 1], fill=(104, 106, 128))
    bfd.line([(0, 0), (side_proj - 1, 0)], fill=(128, 130, 152), width=1)
    bfd.line([(0, drop_face_h - 2), (side_proj - 1, drop_face_h - 2)], fill=(72, 74, 96), width=2)
    west_im.paste(bot_curb_top.convert("RGBA"), (0, side_span - curb_t))
    west_im.paste(bot_curb_face.convert("RGBA"), (0, side_span))

    # Crisp #211b2b outlines on West stair curbs & outer edge
    wd = ImageDraw.Draw(west_im)
    wd.rectangle([0, 0, side_proj - 1, curb_t - 1], outline=(33, 27, 43, 255), width=2)
    wd.rectangle([0, side_span - curb_t, side_proj - 1, side_span - 1], outline=(33, 27, 43, 255), width=2)
    wd.rectangle([0, side_span - 1, side_proj - 1, side_span + drop_face_h - 1], outline=(33, 27, 43, 255), width=2)
    wd.line([(0, 0), (0, side_span + drop_face_h - 1)], fill=(33, 27, 43, 255), width=2)
    wd.line([(1, curb_t), (1, side_span - curb_t)], fill=(33, 27, 43, 220), width=1)

    # East stair = exact horizontal mirror of West stair (keeps bright top curb & shaded bottom drop-off face!)
    east_im = west_im.transpose(Image.Transpose.FLIP_LEFT_RIGHT)

    w_x0 = x1 - rim_w - side_proj + 12  # flush onto left rim
    e_x0 = x2 + rim_w - 12              # flush onto right rim
    s_y0 = cy - side_span // 2

    # Soft cast shadows beneath West & East stairs on cobblestone walkways
    sh_s = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    shd = ImageDraw.Draw(sh_s)
    shd.rectangle([w_x0 - 6, s_y0 + 4, w_x0 + side_proj, s_y0 + side_span + drop_face_h + 7], fill=(14, 12, 24, 140))
    shd.rectangle([e_x0, s_y0 + 4, e_x0 + side_proj + 6, s_y0 + side_span + drop_face_h + 7], fill=(14, 12, 24, 140))
    canvas.alpha_composite(sh_s.filter(ImageFilter.GaussianBlur(radius=4)))

    canvas.alpha_composite(west_im, (w_x0, s_y0))
    canvas.alpha_composite(east_im, (e_x0, s_y0))

    # 4 Outer Corner Golden Pyramid Obelisks
    ob_sc = rim_sc * 0.96
    ob_boxes = [(366, 86, 408, 156), (936, 86, 978, 156), (366, 620, 408, 690), (936, 620, 978, 690)]
    obs = [s1p.extract_alpha_prop(src, b, thresh_bright=96.0, border_pad=2) for b in ob_boxes]
    ow, oh = int(round(obs[0].width * ob_sc)), int(round(obs[0].height * ob_sc))
    pad_x = max(14, int(round(14 * rim_sc)))
    ob_top_y = max(4, y1 - rim_w - oh + int(round(12 * rim_sc)))
    ob_bot_y = min(H - oh - 4, y2 + rim_w + step_h - oh + int(round(4 * rim_sc)))
    for ob_im, ox, oy in [
        (obs[0], x1 - rim_w - pad_x - ow, ob_top_y),
        (obs[1], x2 + rim_w + pad_x, ob_top_y),
        (obs[2], x1 - rim_w - pad_x - ow, ob_bot_y),
        (obs[3], x2 + rim_w + pad_x, ob_bot_y),
    ]:
        canvas.alpha_composite(ob_im.resize((ow, oh), Image.Resampling.LANCZOS), (ox, oy))

    return finalize_pixel_hd(canvas, colors=136)


# ==============================================================================
# 2. STAGE 2 — Glasshouse of Memory (1920x1080, Proposal B 960x927 10x10)
# ==============================================================================
def build_stage2_1920(src: Image.Image) -> Image.Image:
    # Inner 6x6 glass floor in SRC (1344x756): x=422..922 (500px), y=162..646 (484px)
    grid_n = 10
    sq_w = 960
    sq_h = int(round(sq_w * SIN75))  # 927
    x1, y1 = (W - sq_w) // 2, 98
    x2, y2 = x1 + sq_w, y1 + sq_h
    cx, cy = W // 2, (y1 + y2) // 2
    rim_w = 14
    scale_y = H / src.height

    # Lush garden backdrop: clean left garden (x=0..370) & right garden (x=1092..1344 mirrored/extended)
    lw_w = int(round(370 * scale_y))  # 529
    left_wing = src.crop((0, 0, 370, src.height)).resize((lw_w, H), Image.Resampling.LANCZOS)
    # Mirror clean left garden onto right so no leftover Iris Balcony artifact sits in the background!
    right_wing = left_wing.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
    bg = Image.new("RGB", (W, H), (22, 32, 36))
    # Tile lush dark foliage center behind arena
    fol = src.crop((240, 0, 368, 220)).resize((int(round(128 * scale_y)), int(round(220 * scale_y))), Image.Resampling.LANCZOS)
    for yy in range(0, H, fol.height):
        for xx in range(lw_w - 40, W - lw_w + 40, fol.width):
            bg.paste(fol, (xx, yy))
    bg = feather_wings(bg, left_wing, right_wing, f_w=30)
    # Top & bottom stone garden paths
    top_path = src.crop((600, 0, 744, 62)).resize((180, 78), Image.Resampling.LANCZOS)
    bot_path = src.crop((600, 700, 744, 756)).resize((180, 70), Image.Resampling.LANCZOS)
    bg.paste(top_path, (cx - top_path.width // 2, 0))
    bg.paste(bot_path, (cx - bot_path.width // 2, H - bot_path.height))
    bg = ImageEnhance.Brightness(bg).enhance(0.92)
    canvas = bg.convert("RGBA")

    # Build 10x10 smoked glass floor!
    # Clean smoked glass pane donor: corner glass panes (424..503, 165..242), (841..920, 165..242), etc.
    pane_coords = [(426, 166, 501, 240), (508, 166, 583, 240), (761, 166, 836, 240), (843, 166, 918, 240),
                   (426, 568, 501, 642), (508, 568, 583, 642), (761, 568, 836, 642), (843, 568, 918, 642)]
    panes = [src.crop(b) for b in pane_coords]

    floor_im = Image.new("RGB", (sq_w, sq_h), (24, 42, 54))
    xs = [int(round(sq_w * i / grid_n)) for i in range(grid_n + 1)]
    ys = [int(round(sq_h * i / grid_n)) for i in range(grid_n + 1)]
    for r in range(grid_n):
        for c in range(grid_n):
            tw, th = xs[c + 1] - xs[c], ys[r + 1] - ys[r]
            p = panes[(r * 3 + c * 5) % len(panes)]
            floor_im.paste(p.resize((tw, th), Image.Resampling.LANCZOS), (xs[c], ys[r]))

    # Composite the glowing cyan memory roots + central brass clockwork compass UNDER the 10x10 brass grid!
    # Extract glowing cyan roots + brass compass from original full glass interior (422..922, 162..646 -> 500x484)
    # Using luminance/cyan glow mask so ONLY the glowing roots & brass clockwork transfer cleanly (not old 6x6 grid bars!)
    orig_glass = src.crop((422, 162, 922, 646)).resize((sq_w, sq_h), Image.Resampling.LANCZOS)
    og_arr = np.array(orig_glass, dtype=np.float32)
    fl_arr = np.array(floor_im, dtype=np.float32)

    # Identify glowing cyan roots (high B & G over R) and central brass compass/gears (inside radial region R < 0.34, warm gold R > B + 8)
    yy_g, xx_g = np.mgrid[:sq_h, :sq_w]
    rx = (xx_g - sq_w / 2.0) / (sq_w * 0.5)
    ry = (yy_g - sq_h / 2.0) / (sq_h * 0.5)
    rad = np.sqrt(rx * rx + ry * ry)

    # Selective glowing cyan root mask: ONLY blazing electric-cyan roots (excludes dim 6x6 glass pane bevel reflections!)
    cyan_excess = (og_arr[:, :, 1] + og_arr[:, :, 2]) * 0.5 - og_arr[:, :, 0]
    cyan_score = np.clip((cyan_excess - 48.0) / 36.0, 0.0, 1.0) * np.clip((og_arr[:, :, 2] - 128.0) / 52.0, 0.0, 1.0)
    is_gold = (og_arr[:, :, 0] - og_arr[:, :, 2]) > 8.0
    root_mask = cyan_score * (~is_gold).astype(np.float32) * np.clip((0.92 - rad) / 0.15, 0.0, 1.0)
    # Central brass clockface + surrounding golden gears (rad <= 0.31)
    compass_mask = np.clip((0.305 - rad) / 0.055, 0.0, 1.0)
    # Blend roots additively/screened into smoked glass floor, and blend center clockwork cleanly
    m_blend = np.clip(np.maximum(root_mask * 0.92, compass_mask), 0.0, 1.0)[:, :, None]
    merged = np.clip(m_blend * og_arr + (1.0 - m_blend) * fl_arr, 0, 255).astype(np.uint8)
    floor_im = Image.fromarray(merged, mode="RGB")

    # Draw crisp 10x10 antique brass glass mullions ON TOP of the glowing roots (around outer perimeter of compass too!)
    fd = ImageDraw.Draw(floor_im)
    for c in range(1, grid_n):
        gx = xs[c]
        fd.line([(gx - 3, 0), (gx - 3, sq_h)], fill=(33, 27, 43), width=1)
        fd.line([(gx - 2, 0), (gx - 2, sq_h)], fill=(158, 128, 72), width=3)
        fd.line([(gx + 1, 0), (gx + 1, sq_h)], fill=(96, 76, 44), width=1)
        fd.line([(gx + 2, 0), (gx + 2, sq_h)], fill=(33, 27, 43), width=1)
    for r in range(1, grid_n):
        gy = ys[r]
        fd.line([(0, gy - 3), (sq_w, gy - 3)], fill=(33, 27, 43), width=1)
        fd.line([(0, gy - 2), (sq_w, gy - 2)], fill=(158, 128, 72), width=3)
        fd.line([(0, gy + 1), (sq_w, gy + 1)], fill=(96, 76, 44), width=1)
        fd.line([(0, gy + 2), (sq_w, gy + 2)], fill=(33, 27, 43), width=1)
    # Re-composite center brass clockwork emblem cleanly ON TOP of center mullion intersection!
    floor_rgba = floor_im.convert("RGBA")
    clock_src = src.crop((574, 308, 770, 500))  # 196x192 center brass clockface
    paste_radial_emblem(floor_rgba, clock_src, sq_w // 2, sq_h // 2, int(round(sq_w * 0.255)), hard_r=0.86, outer_r=0.98)

    # Low brass step rim + drop shadow
    draw_platform_shadow(canvas, x1 - rim_w, y1 - rim_w, x2 + rim_w, y2 + rim_w + 10)
    assemble_stone_rim(
        canvas, src, x1, y1, x2, y2, rim_w,
        (430, 146, 580, 161), (430, 646, 580, 661),
        (407, 175, 422, 340), (922, 175, 937, 340),
        (407, 146, 422, 161), (922, 146, 937, 161),
        (407, 646, 422, 661), (922, 646, 937, 661),
    )
    canvas.paste(floor_rgba.convert("RGB"), (x1, y1))
    cd = ImageDraw.Draw(canvas)
    cd.rectangle([x1 - rim_w, y1 - rim_w, x2 + rim_w - 1, y2 + rim_w - 1], outline=(33, 27, 43, 255), width=2)
    cd.rectangle([x1, y1, x2 - 1, y2 - 1], outline=(33, 27, 43, 240), width=2)

    # 4-way low stone stairs (North, South, West, East)
    n_st = src.crop((598, 114, 746, 152)).resize((170, 44), Image.Resampling.LANCZOS)
    s_st = src.crop((598, 656, 746, 704)).resize((170, 54), Image.Resampling.LANCZOS)
    w_st = src.crop((374, 346, 412, 466)).resize((46, 144), Image.Resampling.LANCZOS)
    e_st = src.crop((932, 346, 970, 466)).resize((46, 144), Image.Resampling.LANCZOS)
    canvas.paste(n_st, (cx - n_st.width // 2, y1 - rim_w - n_st.height + 6))
    canvas.paste(s_st, (cx - s_st.width // 2, y2 + rim_w - 4))
    canvas.paste(w_st, (x1 - rim_w - w_st.width + 6, cy - w_st.height // 2))
    canvas.paste(e_st, (x2 + rim_w - 6, cy - e_st.height // 2))

    # Top twin blue memorial flowerbeds (strictly above top rim!)
    fl_l = src.crop((416, 60, 594, 144)).resize((200, 82), Image.Resampling.LANCZOS)
    fl_r = src.crop((750, 60, 928, 144)).resize((200, 82), Image.Resampling.LANCZOS)
    canvas.paste(fl_l, (x1 + 36, y1 - rim_w - fl_l.height + 2))
    canvas.paste(fl_r, (x2 - 36 - fl_r.width, y1 - rim_w - fl_r.height + 2))

    # Upper-right EMPTY Iris Balcony placed cleanly outside NE corner!
    bal = src.crop((936, 108, 1098, 304)).resize((204, 246), Image.Resampling.LANCZOS)
    canvas.paste(bal, (x2 + rim_w + 6, y1 - 14))

    return finalize_pixel_hd(canvas, colors=144)


# ==============================================================================
# 3. STAGE 3 — Bell Tower of Silence (1920x1080, Proposal B 960x927 10x10)
# ==============================================================================
def build_stage3_1920(src: Image.Image) -> Image.Image:
    # Inner 6x6 rooftop floor in SRC (1344x756): x=421..923 (502px), y=163..647 (484px)
    grid_n = 10
    sq_w = 960
    sq_h = int(round(sq_w * SIN75))  # 927
    x1, y1 = (W - sq_w) // 2, 98
    x2, y2 = x1 + sq_w, y1 + sq_h
    cx = W // 2
    rim_w = 14
    scale_y = H / src.height

    # Atmospheric gothic spires, twilight sky & mist backdrop!
    lw_w = int(round(405 * scale_y))  # 579
    left_sky = src.crop((0, 0, 405, src.height)).resize((lw_w, H), Image.Resampling.LANCZOS)
    right_sky = src.crop((1344 - 405, 0, 1344, src.height)).resize((lw_w, H), Image.Resampling.LANCZOS)
    # Dark starry twilight center fill
    sky_fill = src.crop((40, 0, 340, 240)).resize((W, H), Image.Resampling.LANCZOS)
    bg = feather_wings(sky_fill, left_sky, right_sky, f_w=36)
    canvas = bg.convert("RGBA")

    # Wait: the left/right diagonal chains & fluttering torn blue cloaks sit on x=0..405 and x=939..1344,
    # anchored at x=405 -> x=579 on 1920! Notice our 10x10 square left edge is x1=480 (so x1-rim_w = 466),
    # which means left_sky needs to end cleanly right against x=466 so the diagonal chains & cloaks connect
    # DIRECTLY to the left/right edges of the 10x10 rooftop!
    left_edge_x = x1 - rim_w  # 466
    right_edge_x = x2 + rim_w  # 1454
    left_chain_wing = src.crop((0, 0, 408, src.height)).resize((left_edge_x + 4, H), Image.Resampling.LANCZOS)
    right_chain_wing = src.crop((936, 0, 1344, src.height)).resize((W - right_edge_x + 4, H), Image.Resampling.LANCZOS)
    canvas.paste(left_chain_wing, (0, 0))
    canvas.paste(right_chain_wing, (right_edge_x - 4, 0))

    # Extract spotless clean gothic rooftop stone slabs (avoiding the 4 golden resonance plates & center rings!)
    SX0, SY0, STW, STH = 421, 163, 83.67, 80.67
    def get_slab(c: int, r: int, inset: int = 3) -> Image.Image:
        return src.crop((
            int(round(SX0 + c * STW)) + inset,
            int(round(SY0 + r * STH)) + inset,
            int(round(SX0 + (c + 1) * STW)) - inset,
            int(round(SY0 + (r + 1) * STH)) - inset,
        ))

    # Strictly 100% plate-free outer slabs (excludes (0,1),(5,1),(0,4),(5,4) which grazed the golden plates!)
    clean_coords = [
        (0, 0), (1, 0), (4, 0), (5, 0),
        (0, 2), (5, 2),
        (0, 3), (5, 3),
        (0, 5), (1, 5), (4, 5), (5, 5),
    ]
    clean_slabs = harmonize_slabs([get_slab(c, r, inset=6) for c, r in clean_coords], 0.60)

    floor_im = Image.new("RGB", (sq_w, sq_h), (104, 108, 126))
    xs = [int(round(sq_w * i / grid_n)) for i in range(grid_n + 1)]
    ys = [int(round(sq_h * i / grid_n)) for i in range(grid_n + 1)]
    for r in range(grid_n):
        for c in range(grid_n):
            tw, th = xs[c + 1] - xs[c], ys[r + 1] - ys[r]
            slab = clean_slabs[(r * 5 + c * 7 + (r // 2) * 3) % len(clean_slabs)]
            if ((r + c * 3) % 4) == 2:
                slab = slab.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
            floor_im.paste(slab.resize((tw, th), Image.Resampling.LANCZOS), (xs[c], ys[r]))

    fd = ImageDraw.Draw(floor_im)
    for c in range(1, grid_n):
        fd.line([(xs[c] - 1, 0), (xs[c] - 1, sq_h)], fill=(48, 46, 64), width=2)
    for r in range(1, grid_n):
        fd.line([(0, ys[r] - 1), (sq_w, ys[r] - 1)], fill=(48, 46, 64), width=2)

    floor_rgba = floor_im.convert("RGBA")

    # Place authentic 4 Quadrant Golden Resonance Plates (I~IV) cleanly in the 4 quadrants!
    plate_boxes = [
        ((498, 232, 596, 330), (int(sq_w * 0.25), int(sq_h * 0.25))),
        ((748, 232, 846, 330), (int(sq_w * 0.75), int(sq_h * 0.25))),
        ((498, 476, 596, 574), (int(sq_w * 0.25), int(sq_h * 0.75))),
        ((748, 476, 846, 574), (int(sq_w * 0.75), int(sq_h * 0.75))),
    ]
    plate_d = int(round(sq_w * 0.165))
    for pbox, (px, py) in plate_boxes:
        paste_radial_emblem(floor_rgba, src.crop(pbox), px, py, plate_d, hard_r=0.88, outer_r=0.98)

    # Subtle concentric golden acoustic center rings
    ring_ov = Image.new("RGBA", (sq_w, sq_h), (0, 0, 0, 0))
    rd = ImageDraw.Draw(ring_ov)
    for rad_f, lw in [(0.145, 3), (0.112, 2), (0.072, 2)]:
        rr = int(round(sq_w * rad_f))
        ry = int(round(rr * SIN75))
        rd.ellipse([sq_w // 2 - rr, sq_h // 2 - ry, sq_w // 2 + rr, sq_h // 2 + ry], outline=(218, 184, 102, 215), width=lw)
    floor_rgba.alpha_composite(ring_ov)

    # Rooftop front masonry wall drop-off (below y2 + rim_w): clean ring-free stone + JUST 2 symmetrical bronze rings!
    wall_y = y2 + rim_w
    wall_h = max(1, H - wall_y)
    wall_seg = src.crop((414, 666, 482, 756))
    wall_full = tile_h(wall_seg, sq_w + 2 * rim_w, wall_h)
    canvas.paste(wall_full, (x1 - rim_w, wall_y))
    ring_l = src.crop((484, 666, 534, 756)).resize((56, wall_h), Image.Resampling.LANCZOS)
    ring_r = src.crop((810, 666, 860, 756)).resize((56, wall_h), Image.Resampling.LANCZOS)
    canvas.paste(ring_l, (x1 + 140, wall_y))
    canvas.paste(ring_r, (x2 - 140 - 56, wall_y))

    # Raised pearl-stone rooftop rim
    assemble_stone_rim(
        canvas, src, x1, y1, x2, y2, rim_w,
        (430, 148, 580, 162), (430, 648, 580, 662),
        (408, 175, 421, 340), (923, 175, 936, 340),
        (408, 148, 421, 162), (923, 148, 936, 162),
        (408, 648, 421, 662), (923, 648, 936, 662),
    )
    canvas.paste(floor_rgba.convert("RGB"), (x1, y1))
    cd = ImageDraw.Draw(canvas)
    cd.rectangle([x1 - rim_w, y1 - rim_w, x2 + rim_w - 1, y2 + rim_w - 1], outline=(33, 27, 43, 255), width=2)
    cd.rectangle([x1, y1, x2 - 1, y2 - 1], outline=(33, 27, 43, 230), width=2)

    # North Gothic sky-bridge arch cleanly anchored at y=0..y1+6!
    arch_src = src.crop((596, 0, 748, 174))
    arch_h = y1 + 10
    arch_w = int(round(arch_src.width * (arch_h / arch_src.height) * 1.15))
    arch_rgba = s1p.extract_alpha_prop(src, (596, 0, 748, 174), thresh_bright=82.0, border_pad=2)
    paste_alpha_safe(canvas, arch_rgba.resize((arch_w, arch_h), Image.Resampling.LANCZOS), cx - arch_w // 2, 0)

    # South rooftop stairs (y2..H)
    st_src = src.crop((596, 648, 748, 756))
    st_h = H - y2
    st_w = int(round(st_src.width * 1.25))
    canvas.paste(st_src.resize((st_w, st_h), Image.Resampling.LANCZOS), (cx - st_w // 2, y2))

    return finalize_pixel_hd(canvas, colors=144)


# ==============================================================================
# 4. STAGE 4 — Abandoned Opera Theater (1920x1080, Proposal B 940x908 10x10)
# ==============================================================================
def build_stage4_1920(src: Image.Image) -> Image.Image:
    # Inner 6x6 checkered marble stage in SRC (1344x756): x=435..909 (474px), y=203..660 (457px)
    grid_n = 10
    sq_w = 940
    sq_h = int(round(sq_w * SIN75))  # 908
    x1, y1 = (W - sq_w) // 2, 132
    x2, y2 = x1 + sq_w, y1 + sq_h
    cx = W // 2
    rim_w = 13

    # Build full Opera Theater auditorium backdrop:
    # - Top Puppet Theater stage & stained-glass gallery across y=0..y1+8!
    # - Left & right inward-facing 75-degree gothic velvet opera boxes + candelabras + lower front-facing red seats!
    top_band = src.crop((0, 0, src.width, 192)).resize((W, y1 + 2), Image.Resampling.LANCZOS)
    bg = Image.new("RGB", (W, H), (36, 38, 52))
    bg.paste(top_band, (0, 0))

    # Left wing (x=0..422, y=192..756) scaled to fit cleanly on x=0..x1-rim_w (width=477, height=H-y1=948)
    left_w = x1 - rim_w
    left_wing = src.crop((0, 192, 422, src.height)).resize((left_w, H - y1), Image.Resampling.LANCZOS)
    right_wing = src.crop((922, 192, src.width, src.height)).resize((W - (x2 + rim_w), H - y1), Image.Resampling.LANCZOS)
    bg.paste(left_wing, (0, y1))
    bg.paste(right_wing, (x2 + rim_w, y1))

    # Dark floor strip below stage (y2..H)
    bot_fl = src.crop((300, 690, 422, 756)).resize((sq_w + 40, H - y2), Image.Resampling.LANCZOS)
    bg.paste(bot_fl, (x1 - 20, y2))
    canvas = bg.convert("RGBA")

    # Build exact 10x10 alternating checkered marble stage (light pearl & dark slate tiles with gold corner inlays!)
    # Extract clean light tile (col 0, row 0: 436..513, 204..278) & clean dark tile (col 1, row 0: 515..592, 204..278)
    # Plus additional clean light/dark variations so it feels naturally hand-painted!
    SX0, SY0, STW, STH = 435, 203, 79.0, 76.17
    def get_tile(c: int, r: int, inset: int = 3) -> Image.Image:
        return src.crop((
            int(round(SX0 + c * STW)) + inset,
            int(round(SY0 + r * STH)) + inset,
            int(round(SX0 + (c + 1) * STW)) - inset,
            int(round(SY0 + (r + 1) * STH)) - inset,
        ))

    # Use ONLY clean rows 0, 1, 2, 4 (excludes row 5 which had front footlight glow dots!)
    light_tiles = [get_tile(c, r, 4) for c, r in [(0, 0), (2, 0), (4, 0), (1, 1), (5, 1), (0, 2), (0, 4), (4, 4)]]
    dark_tiles = [get_tile(c, r, 4) for c, r in [(1, 0), (3, 0), (5, 0), (0, 1), (4, 1), (5, 2), (1, 4), (5, 4)]]

    floor_im = Image.new("RGB", (sq_w, sq_h), (88, 92, 112))
    xs = [int(round(sq_w * i / grid_n)) for i in range(grid_n + 1)]
    ys = [int(round(sq_h * i / grid_n)) for i in range(grid_n + 1)]
    for r in range(grid_n):
        for c in range(grid_n):
            tw, th = xs[c + 1] - xs[c], ys[r + 1] - ys[r]
            pool = light_tiles if ((r + c) % 2 == 0) else dark_tiles
            tile = pool[(r * 3 + c * 5) % len(pool)]
            floor_im.paste(tile.resize((tw, th), Image.Resampling.LANCZOS), (xs[c], ys[r]))

    fd = ImageDraw.Draw(floor_im)
    for c in range(1, grid_n):
        fd.line([(xs[c] - 1, 0), (xs[c] - 1, sq_h)], fill=(42, 40, 56), width=2)
    for r in range(1, grid_n):
        fd.line([(0, ys[r] - 1), (sq_w, ys[r] - 1)], fill=(42, 40, 56), width=2)

    floor_rgba = floor_im.convert("RGBA")
    # Center Golden Sun-Mask Emblem
    sun_src = src.crop((592, 355, 752, 509))
    paste_radial_emblem(floor_rgba, sun_src, sq_w // 2, sq_h // 2, int(round(sq_w * 0.25)), hard_r=0.90, outer_r=0.99)

    # Raised marble stage step rim + warm footlights along front edge!
    step_h = 20
    draw_platform_shadow(canvas, x1 - rim_w, y1 - rim_w, x2 + rim_w, y2 + rim_w + step_h)
    assemble_stone_rim(
        canvas, src, x1, y1, x2, y2, rim_w,
        (450, 191, 580, 203), (450, 659, 580, 672),
        (423, 220, 435, 380), (909, 220, 921, 380),
        (423, 191, 435, 203), (909, 191, 921, 203),
        (423, 659, 435, 672), (909, 659, 921, 672),
    )
    # Front stage vertical apron (672..690)
    apron = tile_h(src.crop((440, 672, 580, 690)), sq_w + 2 * rim_w, step_h)
    canvas.paste(apron, (x1 - rim_w, y2 + rim_w))
    canvas.paste(floor_rgba.convert("RGB"), (x1, y1))

    # Warm golden stage footlights along front edge (left & right of red carpet stairs)
    fl_ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    fld = ImageDraw.Draw(fl_ov)
    for fx in [x1 + 58, x1 + 148, x1 + 238, x1 + 328, x2 - 328, x2 - 238, x2 - 148, x2 - 58]:
        fld.ellipse([fx - 18, y2 - 14, fx + 18, y2 + 10], fill=(255, 222, 128, 70))
        fld.ellipse([fx - 7, y2 - 5, fx + 7, y2 + 5], fill=(255, 242, 185, 215))
    canvas.alpha_composite(fl_ov)

    cd = ImageDraw.Draw(canvas)
    cd.rectangle([x1 - rim_w, y1 - rim_w, x2 + rim_w - 1, min(H - 1, y2 + rim_w + step_h - 1)], outline=(33, 27, 43, 255), width=2)
    cd.rectangle([x1, y1, x2 - 1, y2 - 1], outline=(33, 27, 43, 230), width=2)

    # South red-carpet stairs (y2..H)
    st_src = src.crop((588, 660, 756, 756))
    st_h = H - y2
    st_w = int(round(st_src.width * 1.15))
    canvas.paste(st_src.resize((st_w, st_h), Image.Resampling.LANCZOS), (cx - st_w // 2, y2))

    return finalize_pixel_hd(canvas, colors=144)


# ==============================================================================
# 5. STAGE 5 — Citadel Courthouse (1920x1080, Proposal B 928x896 10x10)
# ==============================================================================
def build_stage5_1920(src: Image.Image) -> Image.Image:
    # Inner 6x6 courtroom floor in SRC (1344x756): x=437..907 (470px), y=205..660 (455px)
    grid_n = 10
    sq_w = 928
    sq_h = int(round(sq_w * SIN75))  # 896
    x1, y1 = (W - sq_w) // 2, 144
    x2, y2 = x1 + sq_w, y1 + sq_h
    cx = W // 2
    rim_w = 13

    # Build Courthouse cathedral backdrop with 100% seamless full-height left/right colonnade wings!
    # - Left & right marble colonnades + stained-glass windows + 6 Marble Juror Statues span FULL HEIGHT y=0..H!
    # - Center top Judge's Bench + Hanging Golden Scales + stained glass sits cleanly across x=left_w..W-right_w, y=0..y1+4!
    bg = Image.new("RGB", (W, H), (36, 38, 52))
    left_w = x1 - rim_w
    right_w = W - (x2 + rim_w)
    left_wing = src.crop((0, 0, 422, src.height)).resize((left_w, H), Image.Resampling.LANCZOS)
    right_wing = src.crop((922, 0, src.width, src.height)).resize((right_w, H), Image.Resampling.LANCZOS)
    bg.paste(left_wing, (0, 0))
    bg.paste(right_wing, (x2 + rim_w, 0))

    top_center = src.crop((422, 0, 922, 193)).resize((sq_w + 2 * rim_w, y1 + 4), Image.Resampling.LANCZOS)
    bg.paste(top_center, (left_w, 0))

    bot_fl = src.crop((240, 690, 420, 756)).resize((sq_w + 2 * rim_w, H - y2), Image.Resampling.LANCZOS)
    bg.paste(bot_fl, (left_w, y2))
    canvas = bg.convert("RGBA")

    # Build 10x10 slate courtroom slabs!
    SX0, SY0, STW, STH = 437, 205, 78.33, 75.83
    def get_slab(c: int, r: int, inset: int = 6) -> Image.Image:
        return src.crop((
            int(round(SX0 + c * STW)) + inset,
            int(round(SY0 + r * STH)) + inset,
            int(round(SX0 + (c + 1) * STW)) - inset,
            int(round(SY0 + (r + 1) * STH)) - inset,
        ))

    # Strictly 100% scale-free slabs (scale circles span rows 2..3 across cols 0..5, so use ONLY rows 0, 1, 4, 5 outer corners!)
    clean_coords = [
        (0, 0), (1, 0), (4, 0), (5, 0),
        (0, 1), (5, 1),
        (0, 4), (5, 4),
        (0, 5), (1, 5), (4, 5), (5, 5),
    ]
    clean_slabs = harmonize_slabs([get_slab(c, r, inset=6) for c, r in clean_coords], 0.60)

    floor_im = Image.new("RGB", (sq_w, sq_h), (74, 80, 108))
    xs = [int(round(sq_w * i / grid_n)) for i in range(grid_n + 1)]
    ys = [int(round(sq_h * i / grid_n)) for i in range(grid_n + 1)]
    for r in range(grid_n):
        for c in range(grid_n):
            tw, th = xs[c + 1] - xs[c], ys[r + 1] - ys[r]
            slab = clean_slabs[(r * 5 + c * 9 + (r // 2) * 3) % len(clean_slabs)]
            if ((r * 3 + c) % 4) == 2:
                slab = slab.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
            floor_im.paste(slab.resize((tw, th), Image.Resampling.LANCZOS), (xs[c], ys[r]))

    fd = ImageDraw.Draw(floor_im)
    for c in range(1, grid_n):
        fd.line([(xs[c] - 1, 0), (xs[c] - 1, sq_h)], fill=(42, 42, 62), width=2)
    for r in range(1, grid_n):
        fd.line([(0, ys[r] - 1), (sq_w, ys[r] - 1)], fill=(42, 42, 62), width=2)

    floor_rgba = floor_im.convert("RGBA")

    # Center vertical ornate gold X=0 forbidden dividing strip (authentic from SRC x=661..683, y=210..652!)
    div_seg = src.crop((661, 212, 683, 650))
    div_w = 24
    div_bar = tile_v(div_seg, div_w, sq_h)
    floor_rgba.paste(div_bar, (sq_w // 2 - div_w // 2, 0))

    # Left & Right Golden Balance Scale Emblems cleanly centered in each 5x10 half!
    scale_l = src.crop((485, 362, 623, 496))
    scale_r = src.crop((721, 362, 859, 496))
    sc_w = int(round(sq_w * 0.23))
    paste_radial_emblem(floor_rgba, scale_l, sq_w // 4, sq_h // 2, sc_w, hard_r=0.88, outer_r=0.98)
    paste_radial_emblem(floor_rgba, scale_r, (sq_w * 3) // 4, sq_h // 2, sc_w, hard_r=0.88, outer_r=0.98)

    # Raised marble rim & front drop-off step
    step_h = 18
    draw_platform_shadow(canvas, x1 - rim_w, y1 - rim_w, x2 + rim_w, y2 + rim_w + step_h)
    assemble_stone_rim(
        canvas, src, x1, y1, x2, y2, rim_w,
        (450, 192, 560, 204), (440, 660, 518, 672),
        (424, 220, 436, 380), (908, 220, 920, 380),
        (424, 192, 436, 204), (908, 192, 920, 204),
        (424, 660, 436, 672), (908, 660, 920, 672),
    )
    apron = tile_h(src.crop((440, 672, 518, 690)), sq_w + 2 * rim_w, step_h)
    canvas.paste(apron, (x1 - rim_w, y2 + rim_w))
    canvas.paste(floor_rgba.convert("RGB"), (x1, y1))

    cd = ImageDraw.Draw(canvas)
    cd.rectangle([x1 - rim_w, y1 - rim_w, x2 + rim_w - 1, min(H - 1, y2 + rim_w + step_h - 1)], outline=(33, 27, 43, 255), width=2)
    cd.rectangle([x1, y1, x2 - 1, y2 - 1], outline=(33, 27, 43, 230), width=2)

    # Re-composite the Judge's Bench steps cleanly overlapping the top rim center
    bench = s1p.extract_alpha_prop(src, (536, 118, 808, 208), thresh_bright=82.0, border_pad=2)
    bw = int(round(bench.width * 1.15))
    bh = int(round(bench.height * 1.15))
    paste_alpha_safe(canvas, bench.resize((bw, bh), Image.Resampling.LANCZOS), cx - bw // 2, y1 - bh + 12)

    # South red-carpet stairs (y2..H) + Glowing Law Book pedestal beside SW stairs
    st_src = src.crop((600, 660, 744, 756))
    st_h = H - y2
    st_w = int(round(st_src.width * 1.18))
    canvas.paste(st_src.resize((st_w, st_h), Image.Resampling.LANCZOS), (cx - st_w // 2, y2))

    book = s1p.extract_alpha_prop(src, (530, 658, 594, 738), thresh_bright=75.0, border_pad=2)
    bk_w, bk_h = int(round(book.width * 0.92)), int(round(book.height * 0.92))
    paste_alpha_safe(canvas, book.resize((bk_w, bk_h), Image.Resampling.LANCZOS), cx - st_w // 2 - bk_w - 14, min(H - bk_h - 2, y2 - 12))

    return finalize_pixel_hd(canvas, colors=144)


# ==============================================================================
# 6. STAGE 6 — Clocktower Main Gate (1920x1080, Proposal B 880x850 10x10)
# ==============================================================================
def build_stage6_1920(src: Image.Image) -> Image.Image:
    # Inner 6x6 stone plaza in SRC (1344x756): x=454..889 (435px), y=259..680 (421px)
    grid_n = 10
    sq_w = 880
    sq_h = int(round(sq_w * SIN75))  # 850
    x1, y1 = (W - sq_w) // 2, 198
    x2, y2 = x1 + sq_w, y1 + sq_h
    cx = W // 2
    rim_w = 13

    # Build starry sky, misty clouds, submerged giant golden gears & monumental Celestial Armillary Clocktower!
    # Scale outer wings FULL HEIGHT (y=0..756 -> y=0..H) with split vertical mapping:
    #   - Upper citadel zone (y=0..248 -> y=0..y1) matches central Armillary Clocktower (y=0..248 -> y=0..y1)!
    #   - Lower chasm + giant golden gears (y=248..756 -> y=y1..H) continues seamlessly below y1 with ZERO horizontal kink!
    bg = Image.new("RGB", (W, H), (22, 24, 48))
    left_w = x1 - rim_w   # 507
    right_w = W - (x2 + rim_w)  # 507

    # Exact split-y continuous mapping on left & right wings (0..440 -> 0..507, 904..1344 -> 1413..1920):
    bg.paste(src.crop((0, 0, 440, 248)).resize((left_w, y1), Image.Resampling.LANCZOS), (0, 0))
    bg.paste(src.crop((0, 248, 440, src.height)).resize((left_w, H - y1), Image.Resampling.LANCZOS), (0, y1))
    bg.paste(src.crop((904, 0, src.width, 248)).resize((right_w, y1), Image.Resampling.LANCZOS), (x2 + rim_w, 0))
    bg.paste(src.crop((904, 248, src.width, src.height)).resize((right_w, H - y1), Image.Resampling.LANCZOS), (x2 + rim_w, y1))

    # Central Monumental Celestial Armillary Clocktower + Welded Gate & 3 Red Seal Chains (440..904 -> left_w..W-right_w!)
    cit_center = src.crop((440, 0, 904, 248)).resize((sq_w + 2 * rim_w, y1 + 2), Image.Resampling.LANCZOS)
    bg.paste(cit_center, (left_w, 0))

    # Dark stone foundation below South rim (y2..H)
    bot_wall = tile_h(src.crop((454, 704, 594, 756)), sq_w + 2 * rim_w, H - y2)
    bg.paste(bot_wall, (x1 - rim_w, y2))
    canvas = bg.convert("RGBA")

    # Build 10x10 dark monumental stone slabs (inset=5 for spotless mortar cleanliness!)
    SX0, SY0, STW, STH = 454, 259, 72.5, 70.17
    def get_slab(c: int, r: int, inset: int = 5) -> Image.Image:
        return src.crop((
            int(round(SX0 + c * STW)) + inset,
            int(round(SY0 + r * STH)) + inset,
            int(round(SX0 + (c + 1) * STW)) - inset,
            int(round(SY0 + (r + 1) * STH)) - inset,
        ))

    clean_coords = [
        (0, 0), (1, 0), (2, 0), (3, 0), (4, 0), (5, 0),
        (0, 1), (1, 1), (2, 1), (3, 1), (4, 1), (5, 1),
        (0, 2), (5, 2),
        (0, 3), (5, 3),
    ]
    clean_slabs = harmonize_slabs([get_slab(c, r, inset=5) for c, r in clean_coords], 0.55)

    floor_im = Image.new("RGB", (sq_w, sq_h), (64, 72, 92))
    xs = [int(round(sq_w * i / grid_n)) for i in range(grid_n + 1)]
    ys = [int(round(sq_h * i / grid_n)) for i in range(grid_n + 1)]
    for r in range(grid_n):
        for c in range(grid_n):
            tw, th = xs[c + 1] - xs[c], ys[r + 1] - ys[r]
            slab = clean_slabs[(r * 5 + c * 7 + (r // 2) * 3) % len(clean_slabs)]
            if ((r * 3 + c) % 4) == 2:
                slab = slab.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
            floor_im.paste(slab.resize((tw, th), Image.Resampling.LANCZOS), (xs[c], ys[r]))

    fd = ImageDraw.Draw(floor_im)
    for c in range(1, grid_n):
        fd.line([(xs[c] - 1, 0), (xs[c] - 1, sq_h)], fill=(38, 40, 56), width=2)
    for r in range(1, grid_n):
        fd.line([(0, ys[r] - 1), (sq_w, ys[r] - 1)], fill=(38, 40, 56), width=2)

    floor_rgba = floor_im.convert("RGBA")

    # Center Golden Zodiac Clockface Compass
    zodiac = src.crop((594, 398, 750, 550))
    paste_radial_emblem(floor_rgba, zodiac, sq_w // 2, int(sq_h * 0.48), int(round(sq_w * 0.25)), hard_r=0.90, outer_r=0.99)

    # 4 Authentic Winch Stakes with Red Seal Rings placed cleanly in lower half!
    stake_src = s1p.extract_alpha_prop(src, (486, 542, 542, 608), thresh_bright=88.0, border_pad=2)
    sk_w, sk_h = int(round(stake_src.width * 1.15)), int(round(stake_src.height * 1.15))
    stake_r = stake_src.resize((sk_w, sk_h), Image.Resampling.LANCZOS)
    for sx_f, sy_f in [(0.14, 0.72), (0.34, 0.84), (0.66, 0.84), (0.86, 0.72)]:
        px = int(round(sq_w * sx_f)) - sk_w // 2
        py = int(round(sq_h * sy_f)) - sk_h // 2
        floor_rgba.alpha_composite(stake_r, (px, py))

    # Raised stone step rim
    draw_platform_shadow(canvas, x1 - rim_w, y1 - rim_w, x2 + rim_w, y2 + rim_w + 8)
    assemble_stone_rim(
        canvas, src, x1, y1, x2, y2, rim_w,
        (460, 245, 570, 258), (460, 681, 570, 695),
        (440, 280, 453, 440), (890, 280, 903, 440),
        (440, 245, 453, 258), (890, 245, 903, 258),
        (440, 681, 453, 695), (890, 681, 903, 695),
    )
    canvas.paste(floor_rgba.convert("RGB"), (x1, y1))

    cd = ImageDraw.Draw(canvas)
    cd.rectangle([x1 - rim_w, y1 - rim_w, x2 + rim_w - 1, y2 + rim_w - 1], outline=(33, 27, 43, 255), width=2)
    cd.rectangle([x1, y1, x2 - 1, y2 - 1], outline=(33, 27, 43, 230), width=2)

    # South stone entry stairs (y2..H)
    st_src = src.crop((596, 680, 748, 756))
    st_h = H - y2
    st_w = int(round(st_src.width * 1.15))
    canvas.paste(st_src.resize((st_w, st_h), Image.Resampling.LANCZOS), (cx - st_w // 2, y2))

    return finalize_pixel_hd(canvas, colors=144)


# ==============================================================================
# Stage Metadata & Showcase + Interactive HTML Gallery
# ==============================================================================
MAPS_META = [
    {
        "id": "00_lobby_sanctuary",
        "export_name": "lobby",
        "key": "lobby",
        "stage_tag": "대기실 · 1920×1080",
        "title": "여명의 성소",
        "en": "Sanctuary of Dawn",
        "boss_title": "원정 준비 · 4인 파티 집결지",
        "projection": "2:1 Isometric Diamond (20x20 Expanded)",
        "grid_n": 0,
        "playable_box": [280, 255, 1640, 935],  # massive 1360x680 (20x20 tiles!)
        "story": "북쪽 독립 아치 제거 · 중앙 마름모 대확장(1360×680 · 20×20) · 12시 시계판 · 4푸른 헌화 + 열린 4수정관(각성 4인) + 닫힌 4수정관(잠든 4인) = 12영웅 구성",
        "gimmick_desc": "남쪽 진입교 → 북쪽 개방 진출교 & 상단 대성당 아치문 · 북서쪽 별자리 조율대 · 동쪽 넓은 허수아비 전투 연습장",
        "bosses_normal": [],
        "bosses_hard": [],
        "heroes": [
            ("guardian", 740, 565, False),
            ("lance", 895, 650, False),
            ("chrono", 1045, 625, True),
            ("nebula", 1220, 535, True),
        ],
    },
    {
        "id": "01_stage1_village_square",
        "export_name": "stage1",
        "key": "stage1",
        "stage_tag": "Stage 1 · 10×10 정사각",
        "title": "마을 광장",
        "en": "Village Square",
        "boss_title": "마을 수호 석상 → 고대 봉쇄 거신",
        "projection": "75° High Top-Down True Square",
        "grid_n": 10,
        "playable_box": [480, 98, 1440, 1025],
        "story": "시안 B 확정(960×927 px · 10×10) · 상단 북쪽 성문 제거 · 동서남북 4방향 석조 계단 · 중앙 황금 수호 문양 · 단차 황금 균열 · 4코너 오벨리스크",
        "gimmick_desc": "방패 충격파 정십자 · 중심 원→외곽 도넛 · [카운터] 성문 쇄도 · 70%/25% 봉쇄 석벽",
        "bosses_normal": [("s1_normal", 960, 505, False)],
        "bosses_hard": [("s1_hard", 960, 512, False)],
        "heroes": [
            ("guardian", 730, 690, False),
            ("lance", 1190, 690, True),
            ("chrono", 630, 840, False),
            ("nebula", 1290, 840, True),
        ],
    },
    {
        "id": "02_stage2_glasshouse",
        "export_name": "stage2",
        "key": "stage2",
        "stage_tag": "Stage 2 · 10×10 정사각",
        "title": "기억의 유리 온실",
        "en": "Glasshouse of Memory",
        "boss_title": "플로라 기어 → 황금 태엽 거미여왕",
        "projection": "75° High Top-Down True Square",
        "grid_n": 10,
        "playable_box": [480, 98, 1440, 1025],
        "story": "시안 B (960×927 px · 10×10 스모크 유리 바닥) · 발광 푸른 뿌리 & 중앙 황동 태엽 나침반 · 4방향 계단 · 우상단 빈 이리스 발코니",
        "gimmick_desc": "시곗바늘 반면 가위질 · 기생 태엽 덩굴(12m 절단) · 50% 이리스 씨앗 청록 안전지대 2곳",
        "bosses_normal": [("s2_normal", 960, 505, False)],
        "bosses_hard": [("s2_hard", 960, 512, False)],
        "heroes": [
            ("guardian", 730, 690, False),
            ("lance", 1190, 690, True),
            ("chrono", 630, 840, False),
            ("nebula", 1290, 840, True),
        ],
    },
    {
        "id": "03_stage3_bell_tower",
        "export_name": "stage3",
        "key": "stage3",
        "stage_tag": "Stage 3 · 10×10 정사각",
        "title": "침묵의 종루",
        "en": "Bell Tower of Silence",
        "boss_title": "울리지 않는 대종 캄파넬라 → 천문 오르간종",
        "projection": "75° High Top-Down True Square",
        "grid_n": 10,
        "playable_box": [480, 98, 1440, 1025],
        "story": "시안 B (960×927 px · 10×10 고딕 종루 옥상) · 4사분면 황금 공명판(I~IV) · 외곽 청동 사슬 & 푸른 망토 · 북쪽 천공 아치",
        "gimmick_desc": "침묵의 조율(I→II→III→IV 공명판 순차 밟기) · [카운터] 사슬 폭주 · 40% 강제 타종 무력화",
        "bosses_normal": [("s3_normal", 960, 505, False)],
        "bosses_hard": [("s3_hard", 960, 512, False)],
        "heroes": [
            ("guardian", 730, 690, False),
            ("lance", 1190, 690, True),
            ("chrono", 630, 840, False),
            ("nebula", 1290, 840, True),
        ],
    },
    {
        "id": "04_stage4_opera_theater",
        "export_name": "stage4",
        "key": "stage4",
        "stage_tag": "Stage 4 · 10×10 정사각",
        "title": "버려진 오페라 극장",
        "en": "Abandoned Opera Theater",
        "boss_title": "기억의 인형사 마리오네트 → 각성 4손 대역인형",
        "projection": "75° High Top-Down True Square",
        "grid_n": 10,
        "playable_box": [490, 132, 1430, 1040],
        "story": "시안 B (940×908 px · 10×10 체크 대리석) · 태양 가면 중앙 문양 · 75° 내측 지향 측랑 & 하단 객석 · 북쪽 인형극 무대 · 무대 각광",
        "gimmick_desc": "배역 지정(등 뒤 황금 실 파괴 구출) · 추적 조명 산개 · 30% 과거 인형극 무력화 & 관리자 방화벽",
        "bosses_normal": [("s4_normal", 960, 535, False)],
        "bosses_hard": [("s4_hard", 960, 542, False)],
        "heroes": [
            ("guardian", 735, 715, False),
            ("lance", 1185, 715, True),
            ("chrono", 640, 865, False),
            ("nebula", 1280, 865, True),
        ],
    },
    {
        "id": "05_stage5_courthouse",
        "export_name": "stage5",
        "key": "stage5",
        "stage_tag": "Stage 5 · 10×10 정사각",
        "title": "성채 재판소",
        "en": "Citadel Courthouse",
        "boss_title": "죄업의 천칭 유스티티아 → 대성당 아치날개 군주",
        "projection": "75° High Top-Down True Square",
        "grid_n": 10,
        "playable_box": [496, 144, 1424, 1040],
        "story": "시안 B (928×896 px · 10×10 재판소) · 중앙 X=0 황금 경계선 & 좌/우 천칭 문양 · 북쪽 판사석 · 6인 석상 배심원 · 등가교환 법전",
        "gimmick_desc": "수평 심판(좌/우 천칭 질량 합계 일치 · 중앙 띠 금지) · [카운터] 집행 돌진 · 35% 판결문 무력화",
        "bosses_normal": [("s5_normal", 960, 530, False)],
        "bosses_hard": [("s5_hard", 960, 538, False)],
        "heroes": [
            ("guardian", 690, 680, False),
            ("chrono", 770, 845, False),
            ("lance", 1230, 680, True),
            ("nebula", 1150, 845, True),
        ],
    },
    {
        "id": "06_stage6_clocktower_gate",
        "export_name": "stage6",
        "key": "stage6",
        "stage_tag": "Stage 6 · 10×10 FINALE",
        "title": "시계탑 정문",
        "en": "Clocktower Main Gate",
        "boss_title": "쌍둥이 문지기 야누스 알파 & 오메가 (공유 HP)",
        "projection": "75° High Top-Down True Square",
        "grid_n": 10,
        "playable_box": [520, 198, 1400, 1048],
        "story": "시안 B (880×850 px · 10×10 광장) · 북쪽 거대 천구 아밀러리 시계탑(측면 육교 없음) · 3줄 붉은 사슬 용접 정문 · 4개 쇠말뚝 · 침잠 태엽",
        "gimmick_desc": "60% 네 말뚝 4인 동시 당기기(2초 겹침) · 쌍둥이 푸른 더블 카운터(서로 다른 2인 정면 차단)",
        "bosses_normal": [
            ("s6_alpha_normal", 800, 575, False),
            ("s6_omega_normal", 1120, 575, True),
        ],
        "bosses_hard": [
            ("s6_alpha_hard", 790, 585, False),
            ("s6_omega_hard", 1130, 585, True),
        ],
        "heroes": [
            ("guardian", 680, 740, False),
            ("lance", 1240, 740, True),
            ("chrono", 820, 895, False),
            ("nebula", 1100, 895, True),
        ],
    },
]


def composite_1920_preview(
    map_im: Image.Image,
    m: dict,
    heroes: dict[str, Image.Image],
    bosses: dict[str, tuple[Image.Image, int, int]],
    spr_scale: float = 2.0,
) -> Image.Image:
    canvas = map_im.convert("RGBA")

    def scale_spr(im: Image.Image, sc: float) -> Image.Image:
        return im.resize((int(round(im.width * sc)), int(round(im.height * sc))), Image.Resampling.NEAREST)

    ents = []
    for bid, bx, by, flip in m["bosses_normal"]:
        bim, fx, fy = bosses[bid]
        if flip:
            bim = bim.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
        ents.append((by, "boss", scale_spr(bim, spr_scale), bx, by, int(round(fx * spr_scale)), int(round(fy * spr_scale))))
    for hk, hx, hy, flip in m["heroes"]:
        him = heroes[hk]
        if flip:
            him = him.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
        ents.append((hy, "hero", scale_spr(him, spr_scale), hx, hy, int(round(32 * spr_scale)), int(round(58 * spr_scale))))

    ents.sort(key=lambda e: e[0])
    for _, kind, spr, px, py, fx, fy in ents:
        if kind == "boss":
            m7.draw_ground_shadow(canvas, px, py, int(28 * spr_scale), int(12 * spr_scale), alpha=130)
        else:
            m7.draw_ground_shadow(canvas, px, py, int(11 * spr_scale), int(5 * spr_scale), alpha=115)
        canvas.alpha_composite(spr, (px - fx, py - fy))
    return canvas


def build_master_sheet(
    maps: dict[str, Image.Image],
    heroes: dict[str, Image.Image],
    bosses: dict[str, tuple[Image.Image, int, int]],
) -> None:
    f_title = m7.load_font(28, bold=True)
    f_sub = m7.load_font(15, bold=False)
    f_card = m7.load_font(17, bold=True)
    f_tag = m7.load_font(13, bold=True)
    f_sm = m7.load_font(13, bold=False)

    pad = 26
    gap = 20
    cw, ch = 768, 432  # exact 16:9
    foot_h = 72
    card_h = ch + foot_h + 40
    W_s = pad * 2 + cw * 2 + gap
    top_h = 98
    H_s = top_h + 4 * (card_h + gap) + 14

    sheet = Image.new("RGBA", (W_s, H_s), (14, 13, 23, 255))
    d = ImageDraw.Draw(sheet)

    d.text((pad, 16), "ASTELLA PART 1 · 1920×1080 초광폭 시안 B (10×10 75° 정사각형) 전체 7개 맵 완전체", fill=(246, 214, 124, 255), font=f_title)
    d.text((pad, 54), "확정 시안 A · Stage 1 북쪽 성문 제거 · 대기실 북쪽 아치 제거 & 확대 · 1920×1080 FHD · Party8 2×(74px) & 보스 2×(192px) 실배치", fill=(182, 198, 232, 255), font=f_sub)

    def draw_card(x0: int, y0: int, m: dict) -> None:
        d.rounded_rectangle([x0, y0, x0 + cw, y0 + card_h], radius=12, fill=(23, 22, 37, 255), outline=(109, 242, 180, 210), width=2)
        tag_w = int(d.textlength(m["stage_tag"], font=f_tag)) + 20
        d.rounded_rectangle([x0 + 12, y0 + 8, x0 + 12 + tag_w, y0 + 32], radius=6, fill=(109, 242, 180, 255))
        d.text((x0 + 22, y0 + 11), m["stage_tag"], fill=(14, 24, 20, 255), font=f_tag)
        tx = x0 + 22 + tag_w
        title_fit = m7.fit_text(d, f"{m['title']} ({m['en']})", f_card, cw - (tx - x0) - 220)
        d.text((tx, y0 + 9), title_fit, fill=(248, 246, 254, 255), font=f_card)
        avail_bw = max(120, (x0 + cw - 14) - (tx + d.textlength(title_fit, font=f_card) + 14))
        blbl = m7.fit_text(d, m["boss_title"], f_sm, avail_bw)
        d.text((x0 + cw - d.textlength(blbl, font=f_sm) - 14, y0 + 12), blbl, fill=(244, 202, 96, 255), font=f_sm)

        comp = composite_1920_preview(maps[m["id"]], m, heroes, bosses, spr_scale=2.0)
        sheet.paste(comp.resize((cw - 4, ch), Image.Resampling.LANCZOS), (x0 + 2, y0 + 38))

        bx1, by1, bx2, by2 = m["playable_box"]
        fy = y0 + 38 + ch + 8
        d.text((x0 + 14, fy), m7.fit_text(d, f"구조 · {m['story']}", f_sm, cw - 28), fill=(216, 220, 240, 255), font=f_sm)
        d.text((x0 + 14, fy + 24), m7.fit_text(d, f"기믹 · {m['gimmick_desc']}", f_sm, cw - 28), fill=(118, 232, 186, 255), font=f_sm)
        d.text((x0 + 14, fy + 48), f"Export: {m['export_name']}.png (1920×1080)  |  실제 이동 영역: {bx2-bx1}×{by2-by1} px", fill=(142, 148, 182, 255), font=f_sm)

    # Row 0: Lobby (left) + Spec Card (right)
    draw_card(pad, top_h, MAPS_META[0])
    rx0, ry0 = pad + cw + gap, top_h
    d.rounded_rectangle([rx0, ry0, rx0 + cw, ry0 + card_h], radius=12, fill=(22, 21, 36, 255), outline=(244, 202, 96, 190), width=2)
    d.text((rx0 + 24, ry0 + 22), "ASTELLA PART 1 · 1920×1080 시안 B 공식 제작 규격", fill=(244, 202, 96, 255), font=f_card)
    specs = [
        ("해상도 / 비율", "1920×1080 (16:9 Full HD · 크롭 없는 네이티브 FHD)"),
        ("플레이 영역", "시안 B 확정 — 75° 1:1 정사각형 10×10 대형 타일 (880~960px, 화면 세로 79~86%)"),
        ("경계 디자인", "울타리·난간 전면 제거 · 낮은 석재/황동/대리석 단차 · 4모서리 직각 100% 보존"),
        ("Stage 1 반영", "요청 사항 반영 — 북쪽 상단 쌍탑 성문 완전 제거, 개방형 상단 단차 적용"),
        ("대기실 반영", "북쪽 아치 제거 + 성소 마름모 1360×680(20×20) 대확장 · 실제 이동 공간 ~3.8배"),
        ("화풍 통일", "확정 시안 A (클린 스테인드글라스 · #211b2b 외곽선 · Party8 신캐/보스 통일)"),
        ("", ""),
        ("스테이지별 실제 이동 영역 (1920×1080 기준)", ""),
        ("  대기실", "여명의 성소 — 1360×680 px 2:1 마름모 (20×20 타일 · 개방형 북/남 성소 다리)"),
        ("  Stage 1~3", "마을 광장 · 유리 온실 · 침묵의 종루 — 960×927 px (10×10 · 세로 85.8%)"),
        ("  Stage 4", "버려진 오페라 극장 — 940×908 px (10×10 · 세로 84.1% · 인형극 무대 보존)"),
        ("  Stage 5", "성채 재판소 — 928×896 px (10×10 · 세로 83.0% · 판사석 & 천칭 보존)"),
        ("  Stage 6", "시계탑 정문 — 880×850 px (10×10 · 세로 78.7% · 천구 시계탑 & 용접 정문 보존)"),
    ]
    ly = ry0 + 60
    for k, v in specs:
        if not k and not v:
            ly += 10
            continue
        if not v:
            d.text((rx0 + 24, ly), k, fill=(200, 155, 255, 255), font=f_card)
            ly += 28
            continue
        d.text((rx0 + 24, ly), k, fill=(109, 242, 180, 255), font=f_tag)
        d.text((rx0 + 136, ly), m7.fit_text(d, v, f_sm, cw - 160), fill=(224, 226, 244, 255), font=f_sm)
        ly += 31

    # Rows 1..3: Stages 1~6
    for idx, m in enumerate(MAPS_META[1:]):
        r = 1 + idx // 2
        c = idx % 2
        draw_card(pad + c * (cw + gap), top_h + r * (card_h + gap), m)

    sheet.convert("RGB").save(SHEET_PATH, format="PNG", optimize=True)
    print(f"Saved Master 7-Map 1920x1080 Showcase: {SHEET_PATH} ({W_s}x{H_s})")


def build_html_gallery(
    maps: dict[str, Image.Image],
    heroes: dict[str, Image.Image],
    bosses: dict[str, tuple[Image.Image, int, int]],
) -> None:
    map_uris = {mid: m7.pil_to_webp_uri(im, quality=88) for mid, im in maps.items()}
    hero_uris = {hk: m7.pil_to_data_uri(im) for hk, im in heroes.items()}
    boss_uris = {bk: m7.pil_to_data_uri(im) for bk, (im, _, _) in bosses.items()}

    payload = {
        "maps": MAPS_META,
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
<title>ASTELLA PART 1 · 1920×1080 시안 B 전체 7종 최종 갤러리</title>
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
  .grid-2 {{ display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 16px; }}
  .grid-1 {{ display: grid; grid-template-columns: 1fr; gap: 18px; }}
  @media (max-width: 1120px) {{ .grid-2 {{ grid-template-columns: 1fr; }} }}

  .map-card {{
    background: var(--card); border: 1px solid var(--border); border-radius: 14px;
    overflow: hidden; display: flex; flex-direction: column;
  }}
  .map-card:hover {{ border-color: rgba(109, 242, 180, 0.85); }}
  .map-card.wide-hero {{ grid-column: 1 / -1; }}
  .card-hdr {{
    padding: 11px 14px; display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 8px;
    background: rgba(255,255,255,0.02); border-bottom: 1px solid rgba(255,255,255,0.07);
  }}
  .title-wrap {{ display: flex; align-items: center; gap: 8px; flex-wrap: wrap; }}
  .pill {{ font-size: 11px; font-weight: 800; padding: 3px 9px; border-radius: 999px; background: var(--mint); color: #0b2217; }}
  .map-title {{ font-size: 16px; font-weight: 800; }}
  .map-en {{ font-size: 12px; color: var(--muted); }}
  .boss-tag {{ font-size: 12px; color: var(--gold); font-weight: 700; }}
  .zoom-btn {{
    background: rgba(255,255,255,0.08); color: var(--text); border: 1px solid rgba(255,255,255,0.16);
    border-radius: 6px; padding: 4px 10px; font-size: 11.5px; cursor: pointer;
  }}
  .zoom-btn:hover {{ background: var(--gold); color: #161321; border-color: var(--gold); font-weight: 700; }}

  .canvas-wrap {{
    position: relative; width: 100%; background: #090810; cursor: zoom-in;
    display: flex; justify-content: center; align-items: center;
  }}
  canvas.map-cv {{
    display: block; width: 100%; height: auto;
    image-rendering: pixelated; image-rendering: crisp-edges;
  }}
  .card-foot {{ padding: 11px 14px; display: flex; flex-direction: column; gap: 5px; font-size: 12.5px; }}
  .story-line {{ color: #d5d7f0; }}
  .gimmick-line {{ color: var(--mint); font-size: 12px; }}
  .meta-line {{ font-size: 11px; color: var(--muted); display: flex; justify-content: space-between; flex-wrap: wrap; gap: 8px; }}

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
        <h1>ASTELLA PART 1 · 1920×1080 시안 B (10×10 75° 정사각형) 전체 7개 맵 최종 갤러리</h1>
        <div class="sub">확정 시안 A · Stage 1 상단 성문 제거 · 대기실 북쪽 아치 제거 & 확대 · 1920×1080 Full HD · 대기실 + Stage 1~6 완전체</div>
      </div>
      <div class="grp">
        <button class="btn active" id="viewGridBtn" onclick="setView('grid')">2열 갤러리</button>
        <button class="btn" id="viewSingleBtn" onclick="setView('single')">1열 크게 보기</button>
      </div>
    </div>
    <div class="toolbar">
      <div class="grp">
        <span class="grp-lbl">맵 이동</span>
        <button class="btn active" data-map="all" onclick="setFilter('all')">전체 7맵</button>
        <button class="btn" data-map="lobby" onclick="setFilter('lobby')">대기실</button>
        <button class="btn" data-map="stage1" onclick="setFilter('stage1')">S1 광장</button>
        <button class="btn" data-map="stage2" onclick="setFilter('stage2')">S2 온실</button>
        <button class="btn" data-map="stage3" onclick="setFilter('stage3')">S3 종루</button>
        <button class="btn" data-map="stage4" onclick="setFilter('stage4')">S4 극장</button>
        <button class="btn" data-map="stage5" onclick="setFilter('stage5')">S5 재판소</button>
        <button class="btn" data-map="stage6" onclick="setFilter('stage6')">S6 정문</button>
      </div>
      <div class="grp">
        <span class="grp-lbl">배율</span>
        <button class="btn" data-sc="1" onclick="setScale(1)">1× (37px)</button>
        <button class="btn" data-sc="1.5" onclick="setScale(1.5)">1.5× (56px)</button>
        <button class="btn active-mint" data-sc="2" onclick="setScale(2)">2× FHD (74px)</button>
      </div>
      <div class="grp">
        <span class="grp-lbl">전투 검증</span>
        <button class="btn active-mint" id="togHeroes" onclick="toggleOpt('heroes')">파티 4인</button>
        <button class="btn active-violet" id="togBoss" onclick="toggleOpt('boss')">보스</button>
        <button class="btn" id="togHard" onclick="toggleOpt('hard')">하드 각성</button>
        <button class="btn active-cyan" id="togTelegraph" onclick="toggleOpt('telegraph')">고유 기믹 · 장판</button>
        <button class="btn" id="togGrid" onclick="toggleOpt('grid')">10×10 그리드</button>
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
      <span id="modalDesc" style="color:var(--muted);font-size:12px;margin-left:10px;"></span>
    </div>
    <div style="display:flex;gap:6px;flex-wrap:wrap;">
      <button class="btn" onclick="stepModal(-1)">◀ 이전</button>
      <button class="btn" onclick="stepModal(1)">다음 ▶</button>
      <button class="btn" onclick="setScale(1)">1×</button>
      <button class="btn" onclick="setScale(1.5)">1.5×</button>
      <button class="btn" onclick="setScale(2)">2×</button>
      <button class="btn" onclick="toggleOpt('hard')">노멀↔하드</button>
      <button class="btn" onclick="toggleOpt('telegraph')">장판</button>
      <button class="btn" onclick="setModalZoom(0.68)">맞춤</button>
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
  filter: 'all',
  view: 'grid',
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

function drawTelegraphs(ctx, m) {{
  const [x1, y1, x2, y2] = m.playable_box;
  const sw = x2 - x1, sh = y2 - y1;
  const cx = (x1 + x2) / 2, cy = (y1 + y2) / 2;
  ctx.save();
  if (m.key === 'lobby') {{
    drawEllipse(ctx, 960, 295, 92, 46, 'rgba(109,242,180,0.22)', 'rgba(109,242,180,0.92)', 3);
    drawEllipse(ctx, 728, 468, 66, 33, 'rgba(103,216,255,0.22)', 'rgba(103,216,255,0.92)', 3);
    drawEllipse(ctx, 1485, 615, 76, 38, 'rgba(244,202,96,0.22)', 'rgba(244,202,96,0.92)', 3);
  }} else if (m.key === 'stage1') {{
    const cw = sw * 0.055;
    ctx.fillStyle = 'rgba(235,52,68,0.22)'; ctx.strokeStyle = 'rgba(255,108,116,0.90)'; ctx.lineWidth = 2.5;
    ctx.fillRect(x1 + 12, cy - cw, sw - 24, cw * 2); ctx.strokeRect(x1 + 12, cy - cw, sw - 24, cw * 2);
    ctx.fillRect(cx - cw, y1 + 12, cw * 2, sh - 24); ctx.strokeRect(cx - cw, y1 + 12, cw * 2, sh - 24);
    drawEllipse(ctx, cx, cy, sw * 0.19, sw * 0.19 * 0.966, 'rgba(235,52,68,0.25)', 'rgba(255,118,126,0.95)', 3);
    drawEllipse(ctx, cx, cy, sw * 0.44, sw * 0.44 * 0.966, null, 'rgba(255,118,126,0.55)', 2.5);
  }} else if (m.key === 'stage2') {{
    ctx.fillStyle = 'rgba(235,52,68,0.20)'; ctx.strokeStyle = 'rgba(255,105,115,0.88)'; ctx.lineWidth = 3;
    ctx.fillRect(cx, y1 + 8, sw / 2 - 8, sh - 16); ctx.strokeRect(cx, y1 + 8, sw / 2 - 8, sh - 16);
    drawEllipse(ctx, cx - sw * 0.25, cy, 88, 85, 'rgba(72,240,255,0.25)', 'rgba(130,250,255,0.95)', 3);
    drawEllipse(ctx, cx + sw * 0.25, cy, 88, 85, 'rgba(72,240,255,0.25)', 'rgba(130,250,255,0.95)', 3);
  }} else if (m.key === 'stage3') {{
    const pts = [[x1+sw*0.25, y1+sh*0.25, true], [x1+sw*0.75, y1+sh*0.25, false], [x1+sw*0.75, y1+sh*0.75, false], [x1+sw*0.25, y1+sh*0.75, false]];
    for (const [px, py, act] of pts) drawEllipse(ctx, px, py, 86, 83, act ? 'rgba(244,202,96,0.30)' : 'rgba(109,242,180,0.18)', act ? '#ffe070' : '#6df2b4', 3);
    drawEllipse(ctx, cx, cy, 150, 145, 'rgba(176,104,255,0.20)', 'rgba(210,152,255,0.95)', 3);
  }} else if (m.key === 'stage4') {{
    ctx.fillStyle = 'rgba(235,52,68,0.20)'; ctx.strokeStyle = 'rgba(255,105,115,0.88)'; ctx.lineWidth = 3;
    ctx.fillRect(x1 + 8, y1 + 8, sw / 2 - 8, sh - 16); ctx.strokeRect(x1 + 8, y1 + 8, sw / 2 - 8, sh - 16);
    for (const [, hx, hy] of m.heroes) drawEllipse(ctx, hx, hy, 56, 54, 'rgba(244,202,96,0.20)', 'rgba(255,216,104,0.92)', 3);
    ctx.strokeStyle = 'rgba(103,216,255,0.95)'; ctx.lineWidth = 6;
    ctx.beginPath(); ctx.moveTo(x1 + 24, y1 + 18); ctx.lineTo(x2 - 24, y1 + 18); ctx.stroke();
  }} else if (m.key === 'stage5') {{
    drawEllipse(ctx, x1 + sw * 0.25, cy, 132, 127, 'rgba(103,216,255,0.18)', 'rgba(130,225,255,0.92)', 3);
    drawEllipse(ctx, x1 + sw * 0.75, cy, 132, 127, 'rgba(244,202,96,0.18)', 'rgba(255,218,112,0.92)', 3);
    ctx.fillStyle = 'rgba(235,52,68,0.28)'; ctx.fillRect(cx - 14, y1 + 4, 28, sh - 8);
  }} else if (m.key === 'stage6') {{
    const stakes = [[x1+sw*0.14, y1+sh*0.72], [x1+sw*0.34, y1+sh*0.84], [x1+sw*0.66, y1+sh*0.84], [x1+sw*0.86, y1+sh*0.72]];
    for (const [sx, sy] of stakes) drawEllipse(ctx, sx, sy, 52, 50, 'rgba(255,112,126,0.22)', 'rgba(255,148,156,0.95)', 3);
    drawEllipse(ctx, 800, 645, 72, 69, 'rgba(72,185,255,0.26)', 'rgba(128,225,255,0.98)', 3.5);
    drawEllipse(ctx, 1120, 645, 72, 69, 'rgba(72,185,255,0.26)', 'rgba(128,225,255,0.98)', 3.5);
  }}
  ctx.restore();
}}

function drawComposite(canvas, m) {{
  const ctx = canvas.getContext('2d');
  ctx.imageSmoothingEnabled = false;
  ctx.clearRect(0, 0, 1920, 1080);
  const mapImg = imgCache.maps[m.id];
  if (mapImg) ctx.drawImage(mapImg, 0, 0, 1920, 1080);

  if (state.grid && m.grid_n > 0) {{
    const [x1, y1, x2, y2] = m.playable_box;
    const sw = x2 - x1, sh = y2 - y1;
    ctx.save();
    ctx.strokeStyle = 'rgba(109, 242, 180, 0.90)'; ctx.lineWidth = 3;
    ctx.strokeRect(x1, y1, sw, sh);
    ctx.strokeStyle = 'rgba(103, 216, 255, 0.45)'; ctx.lineWidth = 1.5;
    for (let i = 1; i < m.grid_n; i++) {{
      const gx = x1 + sw * i / m.grid_n, gy = y1 + sh * i / m.grid_n;
      ctx.beginPath(); ctx.moveTo(gx, y1); ctx.lineTo(gx, y2); ctx.stroke();
      ctx.beginPath(); ctx.moveTo(x1, gy); ctx.lineTo(x2, gy); ctx.stroke();
    }}
    ctx.restore();
  }}
  if (state.telegraph) drawTelegraphs(ctx, m);

  const sc = state.sprScale;
  const ents = [];
  const bList = state.hard ? m.bosses_hard : m.bosses_normal;
  if (state.boss && bList) {{
    for (const [bid, bx, by, flip] of bList) {{
      if (imgCache.bosses[bid]) {{
        const bm = DATA.bossMeta[bid];
        ents.push({{ y: by, kind: 'boss', img: imgCache.bosses[bid], x: bx, fx: bm.fx, fy: bm.fy, flip }});
      }}
    }}
  }}
  if (state.heroes) {{
    for (const [hk, hx, hy, flip] of m.heroes) {{
      if (imgCache.heroes[hk]) ents.push({{ y: hy, kind: 'hero', img: imgCache.heroes[hk], x: hx, fx: 32, fy: 58, flip }});
    }}
  }}
  ents.sort((a, b) => a.y - b.y);
  for (const e of ents) {{
    if (e.kind === 'boss') drawEllipse(ctx, e.x, e.y, (state.hard ? 34 : 26) * sc, (state.hard ? 15 : 11) * sc, 'rgba(14,10,24,0.52)', null);
    else drawEllipse(ctx, e.x, e.y, 11 * sc, 5 * sc, 'rgba(14,10,24,0.48)', null);
    ctx.save();
    ctx.imageSmoothingEnabled = false;
    const dw = e.img.width * sc, dh = e.img.height * sc;
    if (e.flip) {{ ctx.translate(e.x, e.y - e.fy * sc); ctx.scale(-1, 1); ctx.drawImage(e.img, -e.fx * sc, 0, dw, dh); }}
    else ctx.drawImage(e.img, e.x - e.fx * sc, e.y - e.fy * sc, dw, dh);
    ctx.restore();
  }}
}}

function renderGallery() {{
  const root = document.getElementById('galleryRoot');
  const visible = state.filter === 'all' ? DATA.maps : DATA.maps.filter(m => m.key === state.filter);
  const cls = state.view === 'grid' && state.filter === 'all' ? 'grid-2' : 'grid-1';
  root.innerHTML = `<div class="${{cls}}">` + visible.map(m => {{
    const idx = DATA.maps.findIndex(x => x.id === m.id);
    const wide = (state.filter === 'all' && state.view === 'grid' && m.key === 'lobby') ? 'wide-hero' : '';
    const [x1, y1, x2, y2] = m.playable_box;
    return `
      <article class="map-card ${{wide}}">
        <div class="card-hdr">
          <div class="title-wrap">
            <span class="pill">${{m.stage_tag}}</span>
            <span class="map-title">${{m.title}}</span>
            <span class="map-en">(${{m.en}}) · 이동 영역 ${{x2-x1}}×${{y2-y1}} px</span>
          </div>
          <div style="display:flex;align-items:center;gap:10px;flex-wrap:wrap;">
            <span class="boss-tag">${{m.boss_title}}</span>
            <button class="zoom-btn" onclick="openModal(${{idx}})">1920×1080 확대 검사</button>
          </div>
        </div>
        <div class="canvas-wrap" onclick="openModal(${{idx}})">
          <canvas class="map-cv" id="cv_${{m.id}}" width="1920" height="1080"></canvas>
        </div>
        <div class="card-foot">
          <div class="story-line"><strong>구조 ·</strong> ${{m.story}}</div>
          <div class="gimmick-line"><strong>기믹 ·</strong> ${{m.gimmick_desc}}</div>
          <div class="meta-line">
            <span>Native: Native-1920x1080/${{m.id}}.png (1920×1080)</span>
            <span>Export: Astella2D-1920x1080-Export/${{m.export_name}}.png</span>
          </div>
        </div>
      </article>`;
  }}).join('') + `</div>`;
  redrawAll();
}}

function redrawAll() {{
  const visible = state.filter === 'all' ? DATA.maps : DATA.maps.filter(m => m.key === state.filter);
  for (const m of visible) {{
    const cv = document.getElementById('cv_' + m.id);
    if (cv) drawComposite(cv, m);
  }}
  if (state.modalIdx >= 0) drawModal();
}}

function setFilter(k) {{
  state.filter = k;
  document.querySelectorAll('[data-map]').forEach(b => b.classList.toggle('active', b.dataset.map === k));
  renderGallery();
}}
function setView(v) {{
  state.view = v;
  document.getElementById('viewGridBtn').classList.toggle('active', v === 'grid');
  document.getElementById('viewSingleBtn').classList.toggle('active', v === 'single');
  renderGallery();
}}
function setScale(sc) {{
  state.sprScale = sc;
  document.querySelectorAll('[data-sc]').forEach(b => b.classList.toggle('active-mint', parseFloat(b.dataset.sc) === sc));
  redrawAll();
}}
function toggleOpt(k) {{
  state[k] = !state[k];
  const cfg = {{ heroes:['togHeroes','active-mint'], boss:['togBoss','active-violet'], hard:['togHard','active-rose'], telegraph:['togTelegraph','active-cyan'], grid:['togGrid','active'] }};
  const [id, cls] = cfg[k];
  document.getElementById(id).classList.toggle(cls, state[k]);
  redrawAll();
}}
function openModal(idx) {{ state.modalIdx = idx; document.getElementById('modal').classList.add('open'); drawModal(); }}
function stepModal(d) {{ if (state.modalIdx < 0) return; state.modalIdx = (state.modalIdx + d + DATA.maps.length) % DATA.maps.length; drawModal(); }}
function setModalZoom(z) {{ state.modalZoom = z; drawModal(); }}
function drawModal() {{
  const m = DATA.maps[state.modalIdx]; if (!m) return;
  document.getElementById('modalTitle').textContent = `[${{m.stage_tag}}] ${{m.title}} — ${{state.hard ? '하드 각성' : '노멀'}} (${{state.sprScale}}×)`;
  document.getElementById('modalDesc').textContent = m.gimmick_desc;
  const cv = document.getElementById('modalCanvas');
  cv.style.width = Math.round(1920 * state.modalZoom) + 'px';
  cv.style.height = Math.round(1080 * state.modalZoom) + 'px';
  drawComposite(cv, m);
}}
function closeModal() {{ state.modalIdx = -1; document.getElementById('modal').classList.remove('open'); }}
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
    for p in HTML_PATHS:
        p.write_text(html, encoding="utf-8")
        print(f"Saved 1920x1080 All-7-Maps HTML Gallery: {p} ({p.stat().st_size / 1024:.1f} KB)")


def main() -> None:
    NAT_DIR.mkdir(parents=True, exist_ok=True)
    EXPORT_DIR.mkdir(parents=True, exist_ok=True)

    builders = {
        "lobby": build_lobby_1920,
        "stage1": build_stage1_1920,
        "stage2": build_stage2_1920,
        "stage3": build_stage3_1920,
        "stage4": build_stage4_1920,
        "stage5": build_stage5_1920,
        "stage6": build_stage6_1920,
    }

    heroes = {k: m7.load_party8_hero(p) for k, p in m7.HERO_PATHS.items()}
    bosses = {
        k: (Image.open(spec["path"]).convert("RGBA"), spec["fx"], spec["fy"])
        for k, spec in m7.BOSS_SPECS.items()
    }

    built: dict[str, Image.Image] = {}
    manifest_entries = []
    for m in MAPS_META:
        key = m["key"]
        src_p = RAW_SRCS[key]
        if not src_p.exists():
            raise FileNotFoundError(f"Missing raw source: {src_p}")
        src = Image.open(src_p).convert("RGB")
        im = builders[key](src)
        nat_p = NAT_DIR / f"{m['id']}.png"
        exp_p = EXPORT_DIR / f"{m['export_name']}.png"
        im.save(nat_p, format="PNG", optimize=True)
        shutil.copy2(nat_p, exp_p)
        built[m["id"]] = im
        bx1, by1, bx2, by2 = m["playable_box"]
        print(f"Built {nat_p.name} ({im.size[0]}x{im.size[1]}) — playable={bx2-bx1}x{by2-by1}")
        manifest_entries.append({
            "id": m["id"],
            "exportFile": f"{m['export_name']}.png",
            "stageTag": m["stage_tag"],
            "titleKo": m["title"],
            "titleEn": m["en"],
            "projection": m["projection"],
            "sizePx": [W, H],
            "gridN": m["grid_n"],
            "playableBoxPx": m["playable_box"],
            "playableSizePx": [bx2 - bx1, by2 - by1],
            "story": m["story"],
            "gimmick": m["gimmick_desc"],
        })

    manifest = {
        "style": "Style A — Clean Stained-Glass Cathedral (Party8 Unified, #211b2b outline)",
        "standard": "Proposal B Ultra-Wide 10x10 75-degree True Square (No Fence, Low Step) + Expanded Arch-Free Lobby",
        "sizePx": [W, H],
        "maps": manifest_entries,
    }
    (EXPORT_DIR / "part1-1920-map-manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )

    build_master_sheet(built, heroes, bosses)
    build_html_gallery(built, heroes, bosses)
    print("DONE: All 7 Part 1 1920x1080 Style A maps, exports, manifest, showcase sheet, and interactive gallery built.")


if __name__ == "__main__":
    main()
