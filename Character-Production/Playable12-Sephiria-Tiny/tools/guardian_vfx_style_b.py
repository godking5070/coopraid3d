"""
Approved Style B (02_cathedral_prism_hd2d — HD-2D 시네마틱 성당 프리즘)
Complete 8-VFX Suite for 01_guardian (수호기사 · 이지스 팔라딘)!

All 8 separated target-hitbox / projectile VFX rendered at:
  - Resolution: 192 x 192 RGBA
  - Motion: 24 frames @ 24.0 fps (silky-smooth continuous eased parametric physics)
  - Zero empty F0 frames across all 8 VFX
  - Mathematically seamless 24F infinite loop on `vfx_07_dawn_citadel_glyph` (여명의 성채)
  - Clean flight loop (F0..F7) + impact shatter (F8..F23) on projectiles (`vfx_03`, `vfx_05`)
  - 50:50 Fusion of High-Def Translucent Cathedral Stained-Glass + HD-2D Volumetric God-Rays & Prism Bokeh
"""
from __future__ import annotations

import math
import numpy as np
from PIL import Image

VFX_RES = 192
N_FRAMES = 24
VFX_FPS = 24.0

YY192, XX192 = np.mgrid[0:VFX_RES, 0:VFX_RES].astype(np.float32)


def clamp01(x: float) -> float:
    return 0.0 if x <= 0.0 else (1.0 if x >= 1.0 else x)


def remap(t: float, a: float, b: float) -> float:
    return clamp01((t - a) / max(b - a, 1e-6))


def ease_out_cubic(x: float) -> float:
    x = clamp01(x)
    return 1.0 - (1.0 - x) ** 3


def ease_out_quad(x: float) -> float:
    x = clamp01(x)
    return 1.0 - (1.0 - x) ** 2


def ease_in_quad(x: float) -> float:
    x = clamp01(x)
    return x * x


def lerp(a: float, b: float, t: float) -> float:
    return a + (b - a) * clamp01(t)


# ==============================================================================
# Core HD-2D Cathedral Prism Primitives (Style B Engine)
# ==============================================================================

def _hd_radial(cx: float, cy: float, rx: float, ry: float, power: float = 2.0) -> np.ndarray:
    d = np.sqrt(((XX192 - cx) / max(rx, 1.0)) ** 2 + ((YY192 - cy) / max(ry, 1.0)) ** 2)
    return np.clip(1.0 - d, 0.0, 1.0) ** power


def _hd_ring(cx: float, cy: float, rx: float, ry: float, width: float = 4.0) -> np.ndarray:
    d = np.sqrt(((XX192 - cx) / max(rx, 1.0)) ** 2 + ((YY192 - cy) / max(ry, 1.0)) ** 2)
    return np.exp(-((d - 1.0) ** 2) / (2.0 * (width / max(rx, 1.0)) ** 2))


def _hd_accum(rgb: np.ndarray, aa: np.ndarray, mask: np.ndarray, col_rgb: tuple[float, float, float], weight: float = 1.0):
    if weight <= 0.004:
        return
    m = mask * weight
    rgb[:, :, 0] += m * col_rgb[0]
    rgb[:, :, 1] += m * col_rgb[1]
    rgb[:, :, 2] += m * col_rgb[2]
    aa += m * 255.0


def _hd_finalize(rgb: np.ndarray, aa: np.ndarray) -> Image.Image:
    out = np.zeros((VFX_RES, VFX_RES, 4), dtype=np.uint8)
    out[:, :, :3] = np.clip(rgb, 0, 255).astype(np.uint8)
    out[:, :, 3] = np.clip(aa, 0, 255).astype(np.uint8)
    return Image.fromarray(out, "RGBA")


def _alpha_over_rgba(dst: Image.Image, src: Image.Image) -> Image.Image:
    out = dst.copy()
    out.alpha_composite(src)
    return out


def _add_glow_over(base_im: Image.Image, glow_rgb: np.ndarray, glow_aa: np.ndarray) -> Image.Image:
    b = np.array(base_im, dtype=np.float32)
    out = np.zeros_like(b)
    out[:, :, :3] = np.clip(b[:, :, :3] + glow_rgb, 0.0, 255.0)
    ba = b[:, :, 3] / 255.0
    ga = np.clip(glow_aa / 255.0, 0.0, 1.0)
    out[:, :, 3] = np.clip((ba + ga * (1.0 - ba)) * 255.0, 0.0, 255.0)
    return Image.fromarray(out.astype(np.uint8), "RGBA")


def _hd_seg_glow(rgb: np.ndarray, aa: np.ndarray, x0: float, y0: float, x1: float, y1: float, width: float, col_rgb: tuple[float, float, float], weight: float = 1.0):
    """Smooth antialiased glowing line segment (for ground fissures, spear shafts, crossguards)."""
    if weight <= 0.005 or width <= 0.2:
        return
    dx, dy = x1 - x0, y1 - y0
    l2 = dx * dx + dy * dy
    if l2 < 1e-4:
        return
    pad = int(width * 3.5) + 4
    bx0, bx1 = max(0, int(min(x0, x1)) - pad), min(VFX_RES, int(max(x0, x1)) + pad + 1)
    by0, by1 = max(0, int(min(y0, y1)) - pad), min(VFX_RES, int(max(y0, y1)) + pad + 1)
    if bx0 >= bx1 or by0 >= by1:
        return
    px = XX192[by0:by1, bx0:bx1] - x0
    py = YY192[by0:by1, bx0:bx1] - y0
    proj = np.clip((px * dx + py * dy) / l2, 0.0, 1.0)
    dist2 = (px - proj * dx) ** 2 + (py - proj * dy) ** 2
    taper = 1.0 - 0.55 * proj
    w_loc = np.maximum(width * taper, 0.6)
    m = np.exp(-dist2 / (2.0 * (w_loc * 0.55) ** 2)) * weight
    rgb[by0:by1, bx0:bx1, 0] += m * col_rgb[0]
    rgb[by0:by1, bx0:bx1, 1] += m * col_rgb[1]
    rgb[by0:by1, bx0:bx1, 2] += m * col_rgb[2]
    aa[by0:by1, bx0:bx1] += m * 255.0


def _hd_glass_rose(
    cx: float, cy: float, rx: float, ry: float, rot: float = 0.0,
    alpha_mul: float = 1.0, glow_boost: float = 1.0, cyan_tint: float = 0.0
) -> Image.Image:
    """High-definition 192x192 Cathedral Stained-Glass Rose Window (Style B signature!)."""
    out = np.zeros((VFX_RES, VFX_RES, 4), dtype=np.float32)
    if rx < 3.0 or ry < 1.5 or alpha_mul <= 0.02:
        return Image.fromarray(out.astype(np.uint8), "RGBA")

    nx = (XX192 - cx) / max(rx, 1.0)
    ny = (YY192 - cy) / max(ry, 1.0)
    d = np.hypot(nx, ny)
    ang = np.arctan2(ny, nx) - rot
    p8 = np.abs(np.sin(4.0 * ang))
    sector_wave = np.sin(4.0 * ang)
    edge_aa = np.clip((1.02 - d) / 0.05, 0.0, 1.0)

    pane_core = np.clip((0.36 - d) / 0.06, 0.0, 1.0)
    pane_mid = np.clip((0.72 - d) / 0.05, 0.0, 1.0) * (1.0 - pane_core)
    pane_outer = edge_aa * (1.0 - np.clip((0.72 - d) / 0.05, 0.0, 1.0))

    is_bright = np.clip(sector_wave * 4.0 + 0.5, 0.0, 1.0)
    mid_r = is_bright * (78.0 + 40.0 * cyan_tint) + (1.0 - is_bright) * 36.0
    mid_g = is_bright * (176.0 + 44.0 * cyan_tint) + (1.0 - is_bright) * (68.0 + 30.0 * cyan_tint)
    mid_b = is_bright * 255.0 + (1.0 - is_bright) * (158.0 + 42.0 * cyan_tint)
    petal_arch = np.exp(-((d - (0.78 + 0.14 * p8)) ** 2) / (2.0 * 0.032 ** 2)) * edge_aa

    sheen = np.clip(0.55 + 0.45 * np.sin(nx * 2.2 - ny * 1.8), 0.35, 1.15)
    core_r = lerp(255.0, 196.0, cyan_tint)
    core_g = lerp(238.0, 246.0, cyan_tint)
    core_b = lerp(144.0, 255.0, cyan_tint)
    pane_r = (pane_core * core_r + pane_mid * mid_r + pane_outer * 26.0) * sheen
    pane_g = (pane_core * core_g + pane_mid * mid_g + pane_outer * 44.0) * sheen
    pane_b = (pane_core * core_b + pane_mid * mid_b + pane_outer * 102.0) * sheen
    pane_a = (pane_core * 0.78 + pane_mid * 0.68 + pane_outer * 0.72) * alpha_mul

    rw = 2.6 / max(rx, 1.0)
    r_out = np.exp(-((d - 0.97) ** 2) / (2.0 * (rw * 1.15) ** 2))
    r_mid = np.exp(-((d - 0.71) ** 2) / (2.0 * (rw * 0.90) ** 2))
    r_in  = np.exp(-((d - 0.36) ** 2) / (2.0 * (rw * 0.85) ** 2))
    mullion = np.exp(-((p8 * np.maximum(d, 0.15)) ** 2) / (2.0 * (2.2 / max(rx, 1.0)) ** 2)) * edge_aa
    tracery = np.clip(np.maximum.reduce([r_out, r_mid * 0.9, petal_arch * 0.82, mullion * 0.92]), 0.0, 1.0)
    dark_rim = np.exp(-((d - 1.03) ** 2) / (2.0 * (rw * 1.0) ** 2)) * 0.75 * alpha_mul

    rgb_r = dark_rim * 18.0 + pane_r * (1.0 - tracery * 0.5)
    rgb_g = dark_rim * 28.0 + pane_g * (1.0 - tracery * 0.5)
    rgb_b = dark_rim * 64.0 + pane_b * (1.0 - tracery * 0.5)

    tr_r = lerp(255.0, 215.0, cyan_tint * 0.5)
    tr_g = lerp(228.0, 244.0, cyan_tint * 0.5)
    tr_b = lerp(124.0, 255.0, cyan_tint * 0.5)
    rgb_r += tracery * tr_r * glow_boost + r_in * 190.0 * glow_boost
    rgb_g += tracery * tr_g * glow_boost + r_in * 246.0 * glow_boost
    rgb_b += tracery * tr_b * glow_boost + r_in * 255.0 * glow_boost

    jewel_m = np.zeros_like(d)
    jewel_c = np.zeros_like(d)
    for i in range(8):
        ja = rot + (i + 0.5) * (math.pi / 4.0)
        jx = cx + rx * 0.84 * math.cos(ja)
        jy = cy + ry * 0.84 * math.sin(ja)
        jm = _hd_radial(jx, jy, max(3.6, rx * 0.08), max(2.2, ry * 0.08), 1.8)
        if i % 2 == 0:
            jewel_c += jm
        else:
            jewel_m += jm
    rgb_r += jewel_m * 255.0 + jewel_c * 180.0
    rgb_g += jewel_m * 242.0 + jewel_c * 244.0
    rgb_b += jewel_m * 155.0 + jewel_c * 255.0

    tot_a = np.clip(np.maximum.reduce([dark_rim, pane_a, (tracery + r_in * 0.9 + (jewel_m + jewel_c) * 0.85) * alpha_mul]), 0.0, 1.0)
    out[:, :, 0] = np.clip(rgb_r, 0, 255)
    out[:, :, 1] = np.clip(rgb_g, 0, 255)
    out[:, :, 2] = np.clip(rgb_b, 0, 255)
    out[:, :, 3] = np.clip(tot_a * 255.0, 0, 255)
    return Image.fromarray(out.astype(np.uint8), "RGBA")


def _hd_crystal_shard(
    rgb: np.ndarray, aa: np.ndarray, cx: float, cy: float, ang_deg: float,
    rx: float, ry: float, col_core: tuple[float, float, float], col_edge: tuple[float, float, float],
    weight: float = 1.0, glint: bool = True
):
    if rx < 1.2 or ry < 0.8 or weight <= 0.03:
        return
    a = math.radians(ang_deg)
    ca, sa = math.cos(a), math.sin(a)
    pad = int(max(rx, ry) * 2.2) + 8
    x0, x1 = max(0, int(cx) - pad), min(VFX_RES, int(cx) + pad + 1)
    y0, y1 = max(0, int(cy) - pad), min(VFX_RES, int(cy) + pad + 1)
    if x0 < x1 and y0 < y1:
        dx = XX192[y0:y1, x0:x1] - cx
        dy = YY192[y0:y1, x0:x1] - cy
        lx = dx * ca + dy * sa
        ly = -dx * sa + dy * ca
        dist = np.abs(lx) / max(rx, 0.5) + np.abs(ly) / max(ry, 0.5)
        body = np.clip((1.05 - dist) / 0.18, 0.0, 1.0)
        rim = np.exp(-((dist - 0.92) ** 2) / (2.0 * 0.11 ** 2))
        facet = np.where((lx < 0) & (ly < 0), 1.25, np.where(ly <= 0, 0.95, 0.65))
        w_body = body * weight
        rgb[y0:y1, x0:x1, 0] += w_body * col_core[0] * facet + rim * weight * col_edge[0] * 0.85
        rgb[y0:y1, x0:x1, 1] += w_body * col_core[1] * facet + rim * weight * col_edge[1] * 0.85
        rgb[y0:y1, x0:x1, 2] += w_body * col_core[2] * facet + rim * weight * col_edge[2] * 0.85
        aa[y0:y1, x0:x1] += np.clip(w_body + rim * weight * 0.7, 0.0, 1.0) * 255.0
    if glint:
        _hd_accum(rgb, aa, _hd_radial(cx, cy, rx * 1.45, 2.0, 1.8), (255, 255, 255), 0.55 * weight)
        _hd_accum(rgb, aa, _hd_radial(cx, cy, 2.0, rx * 1.45, 1.8), (255, 255, 255), 0.55 * weight)


def _hd_shield_crest(cx: float, cy: float, rx: float, ry: float, alpha_mul: float = 1.0, glow_boost: float = 1.15) -> Image.Image:
    """High-def gothic kite-shield stained-glass crest for Counter Bash Impact (vfx_06)!"""
    out = np.zeros((VFX_RES, VFX_RES, 4), dtype=np.float32)
    if rx < 4.0 or ry < 4.0 or alpha_mul <= 0.02:
        return Image.fromarray(out.astype(np.uint8), "RGBA")
    nx = (XX192 - cx) / max(rx, 1.0)
    ny = (YY192 - cy) / max(ry, 1.0)
    # Peaked gothic kite shield signed distance approximation
    top_bound = -0.95 + 0.18 * (nx ** 2)
    half_w = np.where(ny < 0.0, 0.96 - 0.06 * (ny + 0.5) ** 2, np.maximum(0.05, 0.96 * (1.0 - (np.maximum(0.0, ny) / 1.06) ** 1.45)))
    dx_n = np.abs(nx) / np.maximum(half_w, 0.05)
    dy_top = (top_bound - ny) * 2.2
    dy_bot = (ny - 1.04) * 2.2
    d_shape = np.maximum.reduce([dx_n, 1.0 + dy_top, 1.0 + dy_bot])
    inside = np.clip((1.02 - d_shape) / 0.06, 0.0, 1.0)
    bevel = np.exp(-((d_shape - 0.96) ** 2) / (2.0 * 0.055 ** 2))
    inner_bevel = np.exp(-((d_shape - 0.72) ** 2) / (2.0 * 0.038 ** 2)) * inside
    cross_v = np.exp(-(nx ** 2) / (2.0 * 0.085 ** 2)) * inside
    cross_h = np.exp(-((ny + 0.16) ** 2) / (2.0 * 0.095 ** 2)) * inside
    cross = np.clip(np.maximum(cross_v, cross_h), 0.0, 1.0)
    # Faceted sapphire/navy stained glass panes inside shield!
    quad = np.where((nx * (ny + 0.16)) >= 0, 1.0, 0.0)
    pane_r = quad * 86.0 + (1.0 - quad) * 34.0
    pane_g = quad * 204.0 + (1.0 - quad) * 84.0
    pane_b = quad * 255.0 + (1.0 - quad) * 188.0
    sheen = np.clip(0.65 + 0.45 * np.sin(nx * 2.5 - ny * 2.0), 0.4, 1.2)
    rgb_r = inside * pane_r * sheen + (bevel + inner_bevel * 0.7) * 255.0 * glow_boost + cross * 235.0 * glow_boost
    rgb_g = inside * pane_g * sheen + (bevel + inner_bevel * 0.7) * 232.0 * glow_boost + cross * 250.0 * glow_boost
    rgb_b = inside * pane_b * sheen + (bevel + inner_bevel * 0.7) * 140.0 * glow_boost + cross * 255.0 * glow_boost
    tot_a = np.clip(np.maximum.reduce([inside * 0.76, bevel * 0.98, cross * 0.95]) * alpha_mul, 0.0, 1.0)
    out[:, :, 0] = np.clip(rgb_r, 0, 255)
    out[:, :, 1] = np.clip(rgb_g, 0, 255)
    out[:, :, 2] = np.clip(rgb_b, 0, 255)
    out[:, :, 3] = np.clip(tot_a * 255.0, 0, 255)
    return Image.fromarray(out.astype(np.uint8), "RGBA")


def _hd_heaven_sword(cx: float, tip_y: float, scale: float, alpha_mul: float = 1.0) -> Image.Image:
    """High-def faceted cathedral stained-glass Judgment Greatsword pointing straight down!"""
    out = np.zeros((VFX_RES, VFX_RES, 4), dtype=np.float32)
    if scale <= 0.1 or alpha_mul <= 0.02:
        return Image.fromarray(out.astype(np.uint8), "RGBA")
    # Local coordinates relative to tip_y (blade goes UP from tip_y to tip_y - 118*scale)
    dx = (XX192 - cx) / max(scale, 0.1)
    dy = (YY192 - tip_y) / max(scale, 0.1)  # 0 at tip, negative going up

    # Blade: y in [-92, 0]; tapers from tip (0) to width 14 at y=-22, then 13 to guard at y=-88
    blade_y = (dy <= 1.0) & (dy >= -90.0)
    bw = np.where(dy > -24.0, np.maximum(0.5, 14.5 * (np.maximum(0.0, -dy) / 24.0) ** 0.85), 14.5 - 2.0 * (np.maximum(0.0, -dy - 24.0) / 66.0))
    blade_d = np.abs(dx) / np.maximum(bw, 0.5)
    blade_m = np.where(blade_y, np.clip((1.04 - blade_d) / 0.12, 0.0, 1.0), 0.0)
    blade_core = np.where(blade_y, np.exp(-(dx ** 2) / (2.0 * 3.8 ** 2)), 0.0) * blade_m
    blade_rim = np.where(blade_y, np.exp(-((blade_d - 0.92) ** 2) / (2.0 * 0.12 ** 2)), 0.0)
    # Stained-glass chevron facets along blade
    chevron = 0.5 + 0.5 * np.sin((dy * 0.28) + np.abs(dx) * 0.35)
    left_facet = np.where(dx <= 0, 1.15, 0.75)

    # Ornate winged cathedral crossguard at dy in [-98, -84], width 38
    g_dx = np.abs(dx) / 38.0
    g_cy = -90.0 - 4.0 * (g_dx ** 1.6)
    g_h = 6.0 * (1.0 - 0.55 * g_dx)
    guard_m = np.where(g_dx <= 1.02, np.clip((1.0 - np.abs(dy - g_cy) / np.maximum(g_h, 1.0)) / 0.22, 0.0, 1.0), 0.0)
    # Grip + Pommel diamond at dy in [-124, -96]
    grip_m = np.where((dy <= -95.0) & (dy >= -116.0), np.clip((4.2 - np.abs(dx)) / 1.2, 0.0, 1.0), 0.0)
    pom_d = np.abs(dx) / 8.0 + np.abs(dy + 120.0) / 8.0
    pom_m = np.clip((1.05 - pom_d) / 0.18, 0.0, 1.0)
    # Center sapphire gem in crossguard
    gem_m = np.exp(-((dx ** 2) + ((dy + 90.0) ** 2)) / (2.0 * 4.5 ** 2))

    # Color composition: sapphire-and-white faceted blade + gilded crossguard/pommel!
    br = blade_m * (78.0 + 95.0 * chevron) * left_facet + blade_core * 255.0 + blade_rim * 255.0
    bg = blade_m * (172.0 + 70.0 * chevron) * left_facet + blade_core * 252.0 + blade_rim * 242.0
    bb = blade_m * 255.0 * left_facet + blade_core * 228.0 + blade_rim * 172.0

    gold_m = np.clip(np.maximum.reduce([guard_m, grip_m * 0.85, pom_m]), 0.0, 1.0)
    rgb_r = br * (1.0 - gold_m * 0.85) + gold_m * 255.0 + gem_m * 160.0
    rgb_g = bg * (1.0 - gold_m * 0.85) + gold_m * 218.0 + gem_m * 242.0
    rgb_b = bb * (1.0 - gold_m * 0.85) + gold_m * 92.0 + gem_m * 255.0

    tot_a = np.clip(np.maximum.reduce([blade_m * 0.94, blade_rim * 0.92, gold_m * 0.98, gem_m]) * alpha_mul, 0.0, 1.0)
    out[:, :, 0] = np.clip(rgb_r, 0, 255)
    out[:, :, 1] = np.clip(rgb_g, 0, 255)
    out[:, :, 2] = np.clip(rgb_b, 0, 255)
    out[:, :, 3] = np.clip(tot_a * 255.0, 0, 255)
    return Image.fromarray(out.astype(np.uint8), "RGBA")


# ==============================================================================
# 8 Complete Guardian VFX Functions (Style B · 192x192 · 24F @ 24fps)
# ==============================================================================

def vfx_01_dawn_cross_burst() -> list[Image.Image]:
    """1-3 여명의 검격: Approved Style B Cathedral Prism Cross Burst!"""
    cx, cy = 96.0, 100.0
    fs = []
    for fi in range(N_FRAMES):
        t = fi / (N_FRAMES - 1)
        u = ease_out_cubic(t)
        e_in = lerp(0.42, 1.0, ease_out_quad(remap(t, 0.0, 0.14)))
        env = e_in * (1.0 - ease_in_quad(remap(t, 0.24, 0.96)))

        bg_rgb = np.zeros((VFX_RES, VFX_RES, 3), dtype=np.float32)
        bg_aa = np.zeros((VFX_RES, VFX_RES), dtype=np.float32)
        _hd_accum(bg_rgb, bg_aa, _hd_radial(cx, cy, lerp(34.0, 78.0, u), lerp(34.0, 78.0, u), 2.2), (108, 200, 255), 0.58 * env)
        _hd_accum(bg_rgb, bg_aa, _hd_radial(cx, cy, lerp(18.0, 52.0, u), lerp(18.0, 52.0, u), 2.0), (255, 214, 102), 0.72 * env)
        _hd_accum(bg_rgb, bg_aa, _hd_ring(cx, 140.0, lerp(24.0, 84.0, u), lerp(9.0, 30.0, u), 4.5), (255, 224, 126), 0.78 * env)
        base = _hd_finalize(bg_rgb, bg_aa)

        if t < 0.88:
            gu = ease_out_cubic(remap(t, 0.04, 0.86))
            ga = 1.0 - ease_in_quad(remap(t, 0.46, 0.88))
            base = _alpha_over_rgba(base, _hd_glass_rose(cx, 140.0, lerp(24.0, 78.0, gu), lerp(9.0, 28.0, gu), rot=t * 1.4, alpha_mul=ga))
        if t < 0.42:
            ru = ease_out_quad(remap(t, 0.0, 0.24))
            ra = 1.0 - ease_in_quad(remap(t, 0.22, 0.42))
            base = _alpha_over_rgba(base, _hd_glass_rose(cx, cy, lerp(18.0, 52.0, ru), lerp(18.0, 52.0, ru), rot=t * 1.8, alpha_mul=ra, glow_boost=1.15))

        fg_rgb = np.zeros((VFX_RES, VFX_RES, 3), dtype=np.float32)
        fg_aa = np.zeros((VFX_RES, VFX_RES), dtype=np.float32)
        fl_env = e_in * (1.0 - ease_in_quad(remap(t, 0.20, 0.58)))
        if fl_env > 0.02:
            hx = lerp(32.0, 88.0, ease_out_cubic(remap(t, 0.0, 0.20))) * (0.42 + 0.58 * fl_env)
            vy = lerp(36.0, 86.0, ease_out_cubic(remap(t, 0.0, 0.20))) * (0.42 + 0.58 * fl_env)
            _hd_accum(fg_rgb, fg_aa, _hd_radial(cx, cy, hx, 8.0, 2.2), (146, 232, 255), 0.92 * fl_env)
            _hd_accum(fg_rgb, fg_aa, _hd_radial(cx, cy, 9.0, vy, 2.2), (255, 240, 170), 1.05 * fl_env)
            _hd_accum(fg_rgb, fg_aa, _hd_radial(cx, cy, hx * 0.85, 3.0, 1.8), (255, 255, 255), 1.15 * fl_env)
            _hd_accum(fg_rgb, fg_aa, _hd_radial(cx, cy, 3.2, vy * 0.85, 1.8), (255, 255, 255), 1.15 * fl_env)
            hr = lerp(18.0, 74.0, ease_out_cubic(remap(t, 0.04, 0.58)))
            _hd_accum(fg_rgb, fg_aa, _hd_ring(cx, cy, hr, hr, 4.2), (146, 232, 255), 0.65 * fl_env)

        if t >= 0.14:
            su = ease_out_cubic(remap(t, 0.14, 0.98))
            fa = 1.0 - ease_in_quad(remap(t, 0.66, 0.98))
            for idx in range(14):
                base_a = idx * (360.0 / 14.0) + 12.0
                rad = 18.0 + (52.0 + (idx % 3) * 16.0) * su
                sx = cx + rad * math.cos(math.radians(base_a))
                sy = cy + rad * 0.82 * math.sin(math.radians(base_a)) - 14.0 * su + 18.0 * (su ** 2.2)
                spin = base_a + (1 if idx % 2 == 0 else -1) * (175.0 * su)
                sz = lerp(10.5, 4.2, su)
                if idx % 2 == 0:
                    _hd_crystal_shard(fg_rgb, fg_aa, sx, sy, spin, sz, sz * 0.55, (124, 214, 255), (255, 255, 255), weight=0.95 * fa, glint=(idx % 4 == 0))
                else:
                    _hd_crystal_shard(fg_rgb, fg_aa, sx, sy, spin, sz * 0.95, sz * 0.55, (255, 224, 114), (255, 252, 224), weight=0.95 * fa, glint=(idx % 4 == 1))

        bf = clamp01(remap(t, 0.06, 0.16)) * (1.0 - ease_in_quad(remap(t, 0.68, 1.0)))
        for idx in range(16):
            a = idx * (2.0 * math.pi / 16.0) + 0.5 * u
            dist = (16.0 + (idx % 4) * 10.0) + (54.0 + (idx % 3) * 14.0) * u
            px = cx + dist * math.cos(a)
            py = cy + dist * 0.76 * math.sin(a) - 32.0 * u
            col = (158, 236, 255) if idx % 2 == 0 else (255, 238, 152)
            tw = 0.72 + 0.28 * math.sin(t * 14.0 + idx * 1.7)
            _hd_accum(fg_rgb, fg_aa, _hd_radial(px, py, lerp(5.2, 2.6, u), lerp(5.2, 2.6, u), 1.6), col, 0.78 * bf * tw)

        fs.append(_add_glow_over(base, fg_rgb, fg_aa))
    return fs


def vfx_02_shield_slam_impact() -> list[Image.Image]:
    """2-1 방패 연격 · 3-3 심판 강타: Heavy Cathedral Ground Slam Seal + Golden Fissures + Prism Shockwave!"""
    cx, cy = 96.0, 140.0
    fissure_dirs = [(-1.0, 0.15), (-0.78, -0.45), (-0.30, -0.78), (0.35, -0.75), (0.82, -0.40), (1.0, 0.20), (0.55, 0.68), (-0.52, 0.65)]
    fs = []
    for fi in range(N_FRAMES):
        t = fi / (N_FRAMES - 1)
        u = ease_out_cubic(t)
        e_in = lerp(0.48, 1.0, ease_out_quad(remap(t, 0.0, 0.10)))
        env = e_in * (1.0 - ease_in_quad(remap(t, 0.26, 0.96)))

        # 1. Warm-gold ground impact pool + double expanding prism shock rings
        bg_rgb = np.zeros((VFX_RES, VFX_RES, 3), dtype=np.float32)
        bg_aa = np.zeros((VFX_RES, VFX_RES), dtype=np.float32)
        _hd_accum(bg_rgb, bg_aa, _hd_radial(cx, cy, lerp(34.0, 86.0, u), lerp(14.0, 34.0, u), 2.0), (252, 198, 72), 0.72 * env)
        _hd_accum(bg_rgb, bg_aa, _hd_ring(cx, cy, lerp(20.0, 90.0, u), lerp(8.0, 34.0, u), 5.6), (255, 224, 114), 0.95 * env)
        u2 = ease_out_cubic(remap(t, 0.06, 0.94))
        _hd_accum(bg_rgb, bg_aa, _hd_ring(cx, cy, lerp(14.0, 72.0, u2), lerp(6.0, 26.0, u2), 4.0), (128, 222, 255), 0.80 * env)
        base = _hd_finalize(bg_rgb, bg_aa)

        # 2. Ground stained-glass bastion seal stamped sharply on slam!
        if t < 0.88:
            gu = ease_out_cubic(remap(t, 0.0, 0.72))
            ga = 1.0 - ease_in_quad(remap(t, 0.44, 0.88))
            base = _alpha_over_rgba(base, _hd_glass_rose(cx, cy, lerp(32.0, 80.0, gu), lerp(12.0, 29.0, gu), rot=0.18 + t * 0.65, alpha_mul=ga, glow_boost=1.10))

        # 3. Glowing cathedral ground fissures + upward shock cone + erupting glass shards & golden dust bokeh!
        fg_rgb = np.zeros((VFX_RES, VFX_RES, 3), dtype=np.float32)
        fg_aa = np.zeros((VFX_RES, VFX_RES), dtype=np.float32)
        # Radial glowing ground fissures
        f_env = e_in * (1.0 - ease_in_quad(remap(t, 0.36, 0.84)))
        if f_env > 0.02:
            f_len = lerp(26.0, 74.0, ease_out_cubic(remap(t, 0.0, 0.35)))
            for idx, (vx, vy) in enumerate(fissure_dirs):
                L = f_len * (0.82 + 0.25 * (idx % 2))
                x1, y1 = cx + vx * L, cy + vy * L * 0.42
                _hd_seg_glow(fg_rgb, fg_aa, cx, cy, x1, y1, lerp(5.5, 2.2, u), (255, 214, 96), 0.90 * f_env)
                _hd_seg_glow(fg_rgb, fg_aa, cx, cy, x1, y1, lerp(2.4, 1.0, u), (255, 255, 232), 1.05 * f_env)

        # Horizontal slam flash + rising impact dome
        fl_env = e_in * (1.0 - ease_in_quad(remap(t, 0.16, 0.50)))
        if fl_env > 0.02:
            _hd_accum(fg_rgb, fg_aa, _hd_radial(cx, cy - 4.0, lerp(36.0, 92.0, ease_out_cubic(remap(t, 0.0, 0.22))), 9.0, 2.0), (255, 246, 198), 1.15 * fl_env)
            _hd_accum(fg_rgb, fg_aa, _hd_radial(cx, cy - 4.0, lerp(28.0, 82.0, ease_out_cubic(remap(t, 0.0, 0.22))), 3.4, 1.7), (255, 255, 255), 1.25 * fl_env)
            # Upward cathedral energy crown dome
            dome_h = lerp(22.0, 68.0, ease_out_cubic(remap(t, 0.0, 0.36)))
            in_x = np.clip(1.0 - ((XX192 - cx) / lerp(28.0, 56.0, u)) ** 2, 0.0, 1.0)
            in_y = np.clip(1.0 - (cy - YY192) / max(dome_h, 1.0), 0.0, 1.0) * (YY192 <= cy)
            _hd_accum(fg_rgb, fg_aa, (in_x ** 0.9) * (in_y ** 1.8), (255, 234, 148), 0.62 * fl_env)

        # Heavy upward fountain of stained-glass shards & warm bokeh!
        su = ease_out_cubic(remap(t, 0.04, 0.98))
        fa = 1.0 - ease_in_quad(remap(t, 0.64, 0.98))
        for idx in range(12):
            side = -1.0 if idx % 2 == 0 else 1.0
            spread = (14.0 + (idx // 2) * 11.5) * side * (0.35 + 0.75 * su)
            peak_h = 46.0 + (idx % 4) * 18.0
            sx = cx + spread
            sy = cy - peak_h * math.sin(min(1.0, su * 1.15) * math.pi * 0.72) + 12.0 * (su ** 2.2)
            spin = side * (45.0 + 180.0 * su) + idx * 25.0
            sz = lerp(9.5, 4.0, su)
            if idx % 3 == 0:
                _hd_crystal_shard(fg_rgb, fg_aa, sx, sy, spin, sz, sz * 0.56, (124, 218, 255), (255, 255, 255), weight=0.95 * fa, glint=(idx % 6 == 0))
            else:
                _hd_crystal_shard(fg_rgb, fg_aa, sx, sy, spin, sz, sz * 0.56, (255, 218, 102), (255, 252, 224), weight=0.95 * fa, glint=(idx % 6 == 1))

        for idx in range(14):
            a = idx * (2.0 * math.pi / 14.0)
            px = cx + (18.0 + 58.0 * u) * math.cos(a)
            py = cy + (7.0 + 22.0 * u) * math.sin(a) - (20.0 + (idx % 4) * 14.0) * u
            _hd_accum(fg_rgb, fg_aa, _hd_radial(px, py, lerp(4.8, 2.4, u), lerp(4.8, 2.4, u), 1.6), (255, 236, 146) if idx % 3 else (154, 234, 255), 0.78 * fa)

        fs.append(_add_glow_over(base, fg_rgb, fg_aa))
    return fs


def vfx_03_sword_wave_proj() -> list[Image.Image]:
    """
    2-2 성검 파동 검기 (pivot (96, 96)):
      - F0..F7  (8F seamless flight loop): Twin crystalline sapphire/gold stained-glass crescent blades gliding right!
      - F8..F23 (16F impact burst): Shattering crescent wave flash + faceted crystal shards & prism bokeh!
    """
    cx, cy = 96.0, 96.0
    fs = []
    # --- Part 1: Flight Loop F0..F7 ---
    for fi in range(8):
        p = fi / 8.0
        tau = 2.0 * math.pi * p
        rgb = np.zeros((VFX_RES, VFX_RES, 3), dtype=np.float32)
        aa = np.zeros((VFX_RES, VFX_RES), dtype=np.float32)

        # Parametric twin crescent blades (facing right!)
        # Outer main blade centered around (cx - 12, cy), radius ~54; cutout centered slightly left so right arc forms crescent
        d_out = np.hypot((XX192 - (cx - 10.0)) / 56.0, (YY192 - cy) / 68.0)
        d_in  = np.hypot((XX192 - (cx - 26.0)) / 48.0, (YY192 - cy) / 56.0)
        ang = np.arctan2((YY192 - cy) / 68.0, (XX192 - (cx - 10.0)) / 56.0)
        arc_mask = np.clip((1.05 - d_out) / 0.08, 0.0, 1.0) * np.clip((d_in - 0.86) / 0.14, 0.0, 1.0) * np.clip((1.35 - np.abs(ang)) / 0.35, 0.0, 1.0)
        # Stained-glass facet bands along the crescent blade!
        facet_band = 0.5 + 0.5 * np.sin(ang * 10.0 - tau)
        edge_glint = np.exp(-((d_out - 0.97) ** 2) / (2.0 * 0.032 ** 2)) * np.clip((1.30 - np.abs(ang)) / 0.30, 0.0, 1.0)

        # Outer volumetric aura behind crescent
        glow_arc = np.exp(-((d_out - 0.92) ** 2) / (2.0 * 0.14 ** 2)) * np.clip((1.40 - np.abs(ang)) / 0.35, 0.0, 1.0)
        _hd_accum(rgb, aa, glow_arc, (108, 206, 255), 0.72 + 0.10 * math.sin(tau))
        _hd_accum(rgb, aa, arc_mask * (0.65 + 0.35 * facet_band), (255, 224, 114), 0.98)
        _hd_accum(rgb, aa, arc_mask * (1.0 - facet_band * 0.6), (132, 226, 255), 0.55)
        _hd_accum(rgb, aa, edge_glint, (255, 255, 246), 1.30)

        # Secondary inner trailing sapphire crescent blade
        d_out2 = np.hypot((XX192 - (cx - 26.0)) / 44.0, (YY192 - cy) / 54.0)
        d_in2  = np.hypot((XX192 - (cx - 38.0)) / 38.0, (YY192 - cy) / 45.0)
        ang2 = np.arctan2((YY192 - cy) / 54.0, (XX192 - (cx - 26.0)) / 44.0)
        arc2 = np.clip((1.03 - d_out2) / 0.08, 0.0, 1.0) * np.clip((d_in2 - 0.88) / 0.12, 0.0, 1.0) * np.clip((1.22 - np.abs(ang2)) / 0.32, 0.0, 1.0)
        _hd_accum(rgb, aa, arc2, (134, 224, 255), 0.88)

        # Horizontal prism wake streaks & trailing stained-glass sparks (seamless 8F phase!)
        for idx in range(8):
            u = (p + idx / 8.0) % 1.0
            env = math.sin(u * math.pi)
            yy = cy + (-44.0 + idx * 12.5)
            xx = (cx + 24.0) - 96.0 * u
            _hd_seg_glow(rgb, aa, xx, yy, xx - 22.0, yy, 2.6, (255, 240, 158) if idx % 2 == 0 else (146, 232, 255), 0.72 * env)
            if idx % 2 == 0:
                _hd_crystal_shard(rgb, aa, xx, yy, 0.0, 6.0, 3.0, (142, 228, 255), (255, 255, 255), weight=0.85 * env, glint=False)
        fs.append(_hd_finalize(rgb, aa))

    # --- Part 2: Impact Shatter F8..F23 (16F) ---
    for j in range(16):
        t = j / 15.0
        u = ease_out_cubic(t)
        env = 1.0 - ease_in_quad(remap(t, 0.20, 0.98))

        bg_rgb = np.zeros((VFX_RES, VFX_RES, 3), dtype=np.float32)
        bg_aa = np.zeros((VFX_RES, VFX_RES), dtype=np.float32)
        _hd_accum(bg_rgb, bg_aa, _hd_radial(cx, cy, lerp(30.0, 74.0, u), lerp(44.0, 82.0, u), 2.1), (124, 218, 255), 0.65 * env)
        _hd_accum(bg_rgb, bg_aa, _hd_radial(cx, cy, lerp(22.0, 56.0, u), lerp(28.0, 60.0, u), 1.9), (255, 224, 118), 0.82 * env)
        base = _hd_finalize(bg_rgb, bg_aa)

        # Shattering stained-glass rose seal perpendicular to slash impact!
        if t < 0.60:
            ru = ease_out_cubic(remap(t, 0.0, 0.45))
            ra = 1.0 - ease_in_quad(remap(t, 0.18, 0.60))
            base = _alpha_over_rgba(base, _hd_glass_rose(cx, cy, lerp(20.0, 58.0, ru), lerp(26.0, 64.0, ru), rot=t * 2.2, alpha_mul=ra, glow_boost=1.18))

        fg_rgb = np.zeros((VFX_RES, VFX_RES, 3), dtype=np.float32)
        fg_aa = np.zeros((VFX_RES, VFX_RES), dtype=np.float32)
        fl = 1.0 - ease_in_quad(remap(t, 0.08, 0.55))
        if fl > 0.02:
            # Big diagonal/vertical crescent cleave flare!
            _hd_accum(fg_rgb, fg_aa, _hd_radial(cx, cy, 12.0, lerp(48.0, 92.0, u), 2.0), (255, 246, 198), 1.15 * fl)
            _hd_accum(fg_rgb, fg_aa, _hd_radial(cx, cy, lerp(40.0, 84.0, u), 9.0, 2.0), (146, 232, 255), 0.95 * fl)
            _hd_accum(fg_rgb, fg_aa, _hd_radial(cx, cy, 3.6, lerp(44.0, 86.0, u), 1.7), (255, 255, 255), 1.25 * fl)
            _hd_accum(fg_rgb, fg_aa, _hd_ring(cx, cy, lerp(20.0, 78.0, u), lerp(20.0, 78.0, u), 4.2), (255, 238, 152), 0.80 * fl)

        fa = 1.0 - ease_in_quad(remap(t, 0.58, 0.98))
        for idx in range(12):
            a = -110.0 + idx * 20.0
            rad = 16.0 + (54.0 + (idx % 3) * 14.0) * u
            sx = cx + rad * math.cos(math.radians(a))
            sy = cy + rad * math.sin(math.radians(a))
            spin = a + (1 if idx % 2 == 0 else -1) * 140.0 * u
            sz = lerp(10.0, 3.8, u)
            _hd_crystal_shard(fg_rgb, fg_aa, sx, sy, spin, sz, sz * 0.52, (132, 222, 255) if idx % 2 == 0 else (255, 226, 118), (255, 255, 255), weight=0.95 * fa, glint=(idx % 4 == 0))
        for idx in range(14):
            a = idx * (2.0 * math.pi / 14.0) + 0.4 * u
            px = cx + (14.0 + 62.0 * u) * math.cos(a)
            py = cy + (14.0 + 62.0 * u) * math.sin(a)
            _hd_accum(fg_rgb, fg_aa, _hd_radial(px, py, lerp(4.8, 2.2, u), lerp(4.8, 2.2, u), 1.6), (255, 240, 158) if idx % 2 == 0 else (156, 236, 255), 0.80 * fa)
        fs.append(_add_glow_over(base, fg_rgb, fg_aa))
    return fs


def vfx_04_judgment_heaven_sword() -> list[Image.Image]:
    """2-3 심판 연격: Overhead Stained-Glass Portal -> Colossal Cathedral Crystal Greatsword Plunge & Shatter!"""
    cx, cy = 96.0, 140.0
    fs = []
    for fi in range(N_FRAMES):
        t = fi / (N_FRAMES - 1)
        # Plunge phase F0..F5 (t: 0..0.22), Impaled impact & shatter F5..F23 (t: 0.22..1.0)
        tip_y = lerp(42.0, cy + 4.0, ease_in_quad(remap(t, 0.0, 0.21)))
        imp_u = ease_out_cubic(remap(t, 0.18, 0.96))

        base = Image.new("RGBA", (VFX_RES, VFX_RES), (0, 0, 0, 0))
        # Overhead portal halo blooms early & fades smoothly
        p_s = lerp(0.45, 1.0, ease_out_quad(remap(t, 0.0, 0.14))) * (1.0 - ease_in_quad(remap(t, 0.56, 0.88)))
        if p_s > 0.04:
            base = _alpha_over_rgba(base, _hd_glass_rose(cx, 24.0, 44.0 * p_s, 14.0 * p_s, rot=t * 2.4, alpha_mul=p_s, glow_boost=1.12))

        # Ground stained-glass judgment seal erupts on sword impact!
        if t >= 0.16:
            ga = 1.0 - ease_in_quad(remap(t, 0.62, 0.98))
            base = _alpha_over_rgba(base, _hd_glass_rose(cx, cy, lerp(26.0, 82.0, imp_u), lerp(10.0, 29.0, imp_u), rot=-t * 1.6, alpha_mul=ga, glow_boost=1.10))

        # Colossal Cathedral Stained-Glass Greatsword!
        sw_a = lerp(0.65, 1.0, ease_out_quad(remap(t, 0.0, 0.12))) * (1.0 - ease_in_quad(remap(t, 0.58, 0.92)))
        if sw_a > 0.03:
            # Slight squash impact recoil right after F5
            recoil = 3.0 * math.sin(remap(t, 0.21, 0.36) * math.pi) if 0.21 <= t <= 0.36 else 0.0
            base = _alpha_over_rgba(base, _hd_heaven_sword(cx, tip_y - recoil, scale=0.92, alpha_mul=sw_a))

        # Volumetric descent trail + impact flash + ground shock rings + upward shards & bokeh!
        fg_rgb = np.zeros((VFX_RES, VFX_RES, 3), dtype=np.float32)
        fg_aa = np.zeros((VFX_RES, VFX_RES), dtype=np.float32)
        # Vertical golden-sapphire beam around blade
        b_env = lerp(0.45, 1.0, ease_out_quad(remap(t, 0.0, 0.16))) * (1.0 - ease_in_quad(remap(t, 0.48, 0.86)))
        ym = np.clip((tip_y + 4.0 - YY192) / 14.0, 0.0, 1.0) * np.clip((YY192 - 18.0) / 10.0, 0.0, 1.0)
        _hd_accum(fg_rgb, fg_aa, np.exp(-((XX192 - cx) ** 2) / (2.0 * 14.0 ** 2)) * ym, (255, 224, 118), 0.55 * b_env)
        _hd_accum(fg_rgb, fg_aa, np.exp(-((XX192 - cx) ** 2) / (2.0 * 5.0 ** 2)) * ym, (255, 254, 240), 0.72 * b_env)

        if t >= 0.18:
            fl = clamp01(remap(t, 0.18, 0.24)) * (1.0 - ease_in_quad(remap(t, 0.28, 0.62)))
            _hd_accum(fg_rgb, fg_aa, _hd_radial(cx, cy - 4.0, 92.0, 9.5, 2.0), (255, 244, 186), 1.20 * fl)
            _hd_accum(fg_rgb, fg_aa, _hd_radial(cx, cy - 4.0, 82.0, 3.4, 1.7), (255, 255, 255), 1.25 * fl)
            _hd_accum(fg_rgb, fg_aa, _hd_ring(cx, cy, lerp(20.0, 88.0, imp_u), lerp(8.0, 32.0, imp_u), 5.0), (255, 232, 134), (1.0 - ease_in_quad(remap(t, 0.56, 0.96))) * 0.95)
            _hd_accum(fg_rgb, fg_aa, _hd_ring(cx, cy, lerp(14.0, 70.0, imp_u), lerp(5.0, 25.0, imp_u), 3.6), (138, 228, 255), (1.0 - ease_in_quad(remap(t, 0.52, 0.92))) * 0.85)

            fa = 1.0 - ease_in_quad(remap(t, 0.66, 0.98))
            for idx in range(12):
                a = idx * 30.0 + 15.0
                rad = 14.0 + (46.0 + (idx % 3) * 14.0) * imp_u
                sx = cx + rad * math.cos(math.radians(a))
                sy = cy + rad * 0.38 * math.sin(math.radians(a)) - (32.0 + (idx % 4) * 16.0) * imp_u + 12.0 * (imp_u ** 2.2)
                spin = a + (1 if idx % 2 == 0 else -1) * 170.0 * imp_u
                sz = lerp(9.0, 3.8, imp_u)
                _hd_crystal_shard(fg_rgb, fg_aa, sx, sy, spin, sz, sz * 0.54, (132, 224, 255) if idx % 2 == 0 else (255, 224, 112), (255, 255, 255), weight=0.92 * fa, glint=(idx % 4 == 0))
            for idx in range(16):
                u_b = remap(t, 0.20 + idx * 0.015, 0.98)
                if 0.0 < u_b < 1.0:
                    px = cx + math.sin(idx * 2.1 + u_b * 4.5) * (16.0 + 38.0 * u_b)
                    py = cy - 116.0 * u_b
                    _hd_accum(fg_rgb, fg_aa, _hd_radial(px, py, 3.8, 3.8, 1.7), (156, 238, 255) if idx % 2 == 0 else (255, 242, 168), 0.85 * math.sin(u_b * math.pi))

        fs.append(_add_glow_over(base, fg_rgb, fg_aa))
    return fs


def vfx_05_light_spear_proj() -> list[Image.Image]:
    """
    3-1 빛창 투사체 & 관통 (pivot (96, 96)):
      - F0..F7  (8F seamless flight loop): High-speed crystalline cathedral javelin + gilded winged collar + prism slipstream!
      - F8..F23 (16F piercing impact): Horizontal pierce starburst + vertical prism shock-ring + forward glass shard spray!
    """
    cx, cy = 96.0, 96.0
    fs = []
    # --- Part 1: Flight Loop F0..F7 ---
    for fi in range(8):
        p = fi / 8.0
        tau = 2.0 * math.pi * p
        rgb = np.zeros((VFX_RES, VFX_RES, 3), dtype=np.float32)
        aa = np.zeros((VFX_RES, VFX_RES), dtype=np.float32)

        # Volumetric golden-cyan slipstream halo around javelin
        _hd_accum(rgb, aa, _hd_radial(cx + 6.0, cy, 82.0, 22.0, 2.2), (118, 212, 255), 0.52 + 0.08 * math.sin(tau))
        _hd_accum(rgb, aa, _hd_radial(cx + 16.0, cy, 62.0, 12.0, 2.0), (255, 224, 118), 0.78)
        # Main celestial spear shaft (x from 24 to 146)
        _hd_seg_glow(rgb, aa, 20.0, cy, 152.0, cy, 6.2, (255, 218, 102), 0.95)
        _hd_seg_glow(rgb, aa, 30.0, cy, 158.0, cy, 2.8, (255, 255, 246), 1.30)
        # Faceted crystalline sapphire-white spearhead at right (cx+44, cy)
        _hd_crystal_shard(rgb, aa, cx + 48.0, cy, 0.0, 30.0, 11.5, (142, 232, 255), (255, 255, 255), weight=1.05, glint=True)
        _hd_crystal_shard(rgb, aa, cx + 48.0, cy, 0.0, 20.0, 5.5, (255, 255, 246), (255, 244, 178), weight=1.10, glint=False)
        # Gilded cathedral winged cross-collar behind spearhead
        _hd_seg_glow(rgb, aa, cx + 22.0, cy, cx + 8.0, cy - 22.0, 4.2, (255, 222, 108), 0.95)
        _hd_seg_glow(rgb, aa, cx + 22.0, cy, cx + 8.0, cy + 22.0, 4.2, (255, 222, 108), 0.95)
        # Animated sonic prism rings sliding backwards along the shaft (seamless 8F!)
        for ridx in range(2):
            u = (p + ridx * 0.5) % 1.0
            rx_c = (cx + 42.0) - 94.0 * u
            _hd_accum(rgb, aa, _hd_ring(rx_c, cy, 5.5 + 3.0 * u, 14.0 + 14.0 * u, 3.0), (146, 232, 255) if ridx == 0 else (255, 236, 152), math.sin(u * math.pi) * 0.85)
        for idx in range(6):
            u = (p + idx / 6.0) % 1.0
            env = math.sin(u * math.pi)
            px = (cx + 30.0) - 102.0 * u
            py = cy + (-18.0 + idx * 7.2)
            _hd_accum(rgb, aa, _hd_radial(px, py, 3.4, 3.4, 1.7), (255, 244, 172) if idx % 2 == 0 else (158, 238, 255), 0.82 * env)
        fs.append(_hd_finalize(rgb, aa))

    # --- Part 2: Piercing Impact F8..F23 (16F) ---
    for j in range(16):
        t = j / 15.0
        u = ease_out_cubic(t)
        env = 1.0 - ease_in_quad(remap(t, 0.20, 0.98))

        bg_rgb = np.zeros((VFX_RES, VFX_RES, 3), dtype=np.float32)
        bg_aa = np.zeros((VFX_RES, VFX_RES), dtype=np.float32)
        _hd_accum(bg_rgb, bg_aa, _hd_radial(cx, cy, lerp(34.0, 84.0, u), lerp(20.0, 56.0, u), 2.1), (124, 218, 255), 0.65 * env)
        _hd_accum(bg_rgb, bg_aa, _hd_radial(cx, cy, lerp(24.0, 62.0, u), lerp(16.0, 44.0, u), 1.9), (255, 224, 114), 0.82 * env)
        base = _hd_finalize(bg_rgb, bg_aa)

        # Pierced vertical stained-glass rose seal (foreshortened side-view ellipse!)
        if t < 0.64:
            ru = ease_out_cubic(remap(t, 0.0, 0.50))
            ra = 1.0 - ease_in_quad(remap(t, 0.22, 0.64))
            base = _alpha_over_rgba(base, _hd_glass_rose(cx - 8.0, cy, lerp(10.0, 26.0, ru), lerp(26.0, 66.0, ru), rot=t * 2.4, alpha_mul=ra, glow_boost=1.18))

        fg_rgb = np.zeros((VFX_RES, VFX_RES, 3), dtype=np.float32)
        fg_aa = np.zeros((VFX_RES, VFX_RES), dtype=np.float32)
        fl = 1.0 - ease_in_quad(remap(t, 0.08, 0.54))
        if fl > 0.02:
            # Long piercing horizontal anamorphic lance-flash!
            _hd_accum(fg_rgb, fg_aa, _hd_radial(cx + 8.0, cy, lerp(52.0, 94.0, u), 9.0, 2.0), (255, 242, 180), 1.20 * fl)
            _hd_accum(fg_rgb, fg_aa, _hd_radial(cx + 8.0, cy, lerp(48.0, 90.0, u), 3.4, 1.7), (255, 255, 255), 1.30 * fl)
            _hd_accum(fg_rgb, fg_aa, _hd_radial(cx, cy, 8.0, lerp(34.0, 74.0, u), 2.1), (146, 232, 255), 0.95 * fl)
            _hd_accum(fg_rgb, fg_aa, _hd_ring(cx - 8.0, cy, lerp(10.0, 28.0, u), lerp(28.0, 76.0, u), 4.0), (146, 232, 255), 0.90 * fl)

        fa = 1.0 - ease_in_quad(remap(t, 0.56, 0.98))
        for idx in range(12):
            a = -75.0 + idx * 13.6
            rad = 14.0 + (58.0 + (idx % 3) * 16.0) * u
            sx = cx - 6.0 + rad * math.cos(math.radians(a))
            sy = cy + rad * 0.78 * math.sin(math.radians(a))
            sz = lerp(9.5, 3.8, u)
            _hd_crystal_shard(fg_rgb, fg_aa, sx, sy, a, sz * 1.15, sz * 0.46, (132, 226, 255) if idx % 2 == 0 else (255, 226, 118), (255, 255, 255), weight=0.95 * fa, glint=(idx % 4 == 0))
        for idx in range(12):
            a = -80.0 + idx * 14.5
            px = cx + (12.0 + 68.0 * u) * math.cos(math.radians(a))
            py = cy + (12.0 + 58.0 * u) * math.sin(math.radians(a))
            _hd_accum(fg_rgb, fg_aa, _hd_radial(px, py, lerp(4.4, 2.0, u), lerp(4.4, 2.0, u), 1.6), (156, 238, 255) if idx % 2 == 0 else (255, 240, 158), 0.80 * fa)
        fs.append(_add_glow_over(base, fg_rgb, fg_aa))
    return fs


def vfx_06_counter_impact() -> list[Image.Image]:
    """4 심판의 방패치기: Sapphire Cathedral Aegis Shield Crest Flash + Double Counter Stagger Rings + Mirror Shards!"""
    cx, cy = 96.0, 108.0
    fs = []
    for fi in range(N_FRAMES):
        t = fi / (N_FRAMES - 1)
        u = ease_out_cubic(t)
        e_in = lerp(0.50, 1.0, ease_out_quad(remap(t, 0.0, 0.10)))
        env = e_in * (1.0 - ease_in_quad(remap(t, 0.22, 0.96)))

        # Sapphire-dominant radiant parry halo + double concentric counter shockwave rings!
        bg_rgb = np.zeros((VFX_RES, VFX_RES, 3), dtype=np.float32)
        bg_aa = np.zeros((VFX_RES, VFX_RES), dtype=np.float32)
        _hd_accum(bg_rgb, bg_aa, _hd_radial(cx, cy, lerp(30.0, 78.0, u), lerp(30.0, 78.0, u), 2.1), (96, 198, 255), 0.72 * env)
        _hd_accum(bg_rgb, bg_aa, _hd_ring(cx, cy, lerp(18.0, 86.0, u), lerp(18.0, 86.0, u), 5.0), (146, 236, 255), 0.98 * env)
        u2 = ease_out_cubic(remap(t, 0.07, 0.94))
        _hd_accum(bg_rgb, bg_aa, _hd_ring(cx, cy, lerp(14.0, 68.0, u2), lerp(14.0, 68.0, u2), 3.6), (255, 232, 134), 0.86 * env)
        base = _hd_finalize(bg_rgb, bg_aa)

        # Crisp cyan-tinted cathedral rose behind + Gothic Stained-Glass Aegis Shield Crest upfront!
        if t < 0.64:
            ru = ease_out_cubic(remap(t, 0.0, 0.48))
            ra = (1.0 - ease_in_quad(remap(t, 0.24, 0.64))) * 0.82
            base = _alpha_over_rgba(base, _hd_glass_rose(cx, cy, lerp(20.0, 58.0, ru), lerp(20.0, 58.0, ru), rot=t * 2.0, alpha_mul=ra, glow_boost=1.15, cyan_tint=0.75))
        if t < 0.56:
            su = ease_out_cubic(remap(t, 0.0, 0.26))
            sa = 1.0 - ease_in_quad(remap(t, 0.22, 0.56))
            base = _alpha_over_rgba(base, _hd_shield_crest(cx, cy, lerp(18.0, 42.0, su), lerp(22.0, 50.0, su), alpha_mul=sa, glow_boost=1.20))

        # High-impact cyan-white anamorphic diamond parry flash + flying mirror-glass shards!
        fg_rgb = np.zeros((VFX_RES, VFX_RES, 3), dtype=np.float32)
        fg_aa = np.zeros((VFX_RES, VFX_RES), dtype=np.float32)
        fl = e_in * (1.0 - ease_in_quad(remap(t, 0.14, 0.52)))
        if fl > 0.02:
            hx = lerp(38.0, 92.0, ease_out_cubic(remap(t, 0.0, 0.20)))
            _hd_accum(fg_rgb, fg_aa, _hd_radial(cx, cy, hx, 9.5, 2.0), (156, 238, 255), 1.15 * fl)
            _hd_accum(fg_rgb, fg_aa, _hd_radial(cx, cy, 9.5, hx * 0.95, 2.0), (255, 240, 168), 1.05 * fl)
            _hd_accum(fg_rgb, fg_aa, _hd_radial(cx, cy, hx * 0.88, 3.2, 1.7), (255, 255, 255), 1.30 * fl)
            _hd_accum(fg_rgb, fg_aa, _hd_radial(cx, cy, 3.2, hx * 0.85, 1.7), (255, 255, 255), 1.30 * fl)

        fa = 1.0 - ease_in_quad(remap(t, 0.62, 0.98))
        for idx in range(14):
            a = idx * (360.0 / 14.0) + 10.0
            rad = 18.0 + (54.0 + (idx % 3) * 14.0) * u
            sx = cx + rad * math.cos(math.radians(a))
            sy = cy + rad * math.sin(math.radians(a))
            spin = a + (1 if idx % 2 == 0 else -1) * 165.0 * u
            sz = lerp(10.0, 3.8, u)
            if idx % 3 != 2:
                _hd_crystal_shard(fg_rgb, fg_aa, sx, sy, spin, sz, sz * 0.54, (142, 232, 255), (255, 255, 255), weight=0.98 * fa, glint=(idx % 4 == 0))
            else:
                _hd_crystal_shard(fg_rgb, fg_aa, sx, sy, spin, sz * 0.92, sz * 0.54, (255, 226, 118), (255, 252, 224), weight=0.92 * fa, glint=(idx % 4 == 1))
        for idx in range(14):
            a = idx * (2.0 * math.pi / 14.0) - 0.45 * u
            px = cx + (16.0 + 60.0 * u) * math.cos(a)
            py = cy + (16.0 + 60.0 * u) * math.sin(a)
            _hd_accum(fg_rgb, fg_aa, _hd_radial(px, py, lerp(4.8, 2.2, u), lerp(4.8, 2.2, u), 1.6), (166, 242, 255) if idx % 3 != 2 else (255, 240, 158), 0.82 * fa)

        fs.append(_add_glow_over(base, fg_rgb, fg_aa))
    return fs


def vfx_07_dawn_citadel_glyph() -> list[Image.Image]:
    """R1 여명의 성채: Approved Style B Seamless 24F Infinite Loop Cathedral Rose Sanctum!"""
    cx, cy = 96.0, 140.0
    fs = []
    for fi in range(N_FRAMES):
        p = fi / N_FRAMES
        tau = 2.0 * math.pi * p
        pulse = 1.0 + 0.035 * math.sin(tau)
        rx, ry = 72.0 * pulse, 27.0 * pulse

        bg_rgb = np.zeros((VFX_RES, VFX_RES, 3), dtype=np.float32)
        bg_aa = np.zeros((VFX_RES, VFX_RES), dtype=np.float32)
        _hd_accum(bg_rgb, bg_aa, _hd_radial(cx, cy, rx * 1.15, ry * 1.15, 2.0), (248, 192, 72), 0.45)
        _hd_accum(bg_rgb, bg_aa, _hd_ring(cx, cy, rx * 1.03, ry * 1.03, 5.0), (146, 232, 255), 0.55)
        base = _hd_finalize(bg_rgb, bg_aa)

        base = _alpha_over_rgba(base, _hd_glass_rose(cx, cy, rx, ry, rot=p * (math.pi / 4.0), alpha_mul=0.96))

        fg_rgb = np.zeros((VFX_RES, VFX_RES, 3), dtype=np.float32)
        fg_aa = np.zeros((VFX_RES, VFX_RES), dtype=np.float32)
        in_x = np.clip(1.0 - ((XX192 - cx) / (rx * 0.88)) ** 2, 0.0, 1.0)
        in_y = np.clip(1.0 - (cy - YY192) / 76.0, 0.0, 1.0) * (YY192 <= cy)
        _hd_accum(fg_rgb, fg_aa, (in_x ** 0.75) * (in_y ** 2.1), (156, 230, 255), 0.28 + 0.05 * math.sin(tau))
        for idx in range(5):
            sx_c = cx + (-44.0 + idx * 22.0)
            sh = 0.6 + 0.4 * math.sin(tau + idx * 1.25)
            beam = np.exp(-((XX192 - sx_c) ** 2) / (2.0 * 4.2 ** 2)) * in_y
            _hd_accum(fg_rgb, fg_aa, beam, (255, 240, 174) if idx % 2 == 0 else (150, 234, 255), 0.28 * sh)
        for idx in range(8):
            u = (p + idx / 8.0) % 1.0
            env = math.sin(u * math.pi)
            a = tau * 0.5 + idx * (math.pi / 4.0)
            sx = cx + (rx - 8.0) * math.cos(a)
            sy = cy + (ry - 4.0) * math.sin(a) - 62.0 * u
            if idx % 2 == 0:
                _hd_crystal_shard(fg_rgb, fg_aa, sx, sy, 90 + math.sin(tau + idx) * 18, 4.2, 6.8, (140, 224, 255), (255, 255, 255), weight=0.88 * env, glint=False)
            else:
                _hd_crystal_shard(fg_rgb, fg_aa, sx, sy, 90 + math.sin(tau + idx) * 18, 4.0, 6.4, (255, 230, 128), (255, 252, 224), weight=0.88 * env, glint=False)
        for idx in range(12):
            u = (p + idx / 12.0) % 1.0
            env = math.sin(u * math.pi)
            a = -tau + idx * (2.0 * math.pi / 12.0)
            px = cx + rx * 0.74 * math.cos(a)
            py = cy + ry * 0.72 * math.sin(a) - 66.0 * u
            _hd_accum(fg_rgb, fg_aa, _hd_radial(px, py, 3.8, 3.8, 1.7), (255, 246, 184) if idx % 3 else (158, 238, 255), 0.78 * env)
        fs.append(_add_glow_over(base, fg_rgb, fg_aa))
    return fs


def vfx_08_first_dawn_pillar() -> list[Image.Image]:
    """V 첫 번째 아침의 성역: Approved Style B Cathedral Sky Portal + Volumetric Gold & Sapphire God-Rays!"""
    cx, cy = 96.0, 140.0
    fs = []
    for fi in range(N_FRAMES):
        t = fi / (N_FRAMES - 1)
        inten = lerp(0.36, 1.0, ease_out_quad(remap(t, 0.0, 0.14))) * (1.0 - ease_in_quad(remap(t, 0.66, 0.98)))
        y_head = lerp(28.0, cy + 6.0, ease_out_cubic(remap(t, 0.0, 0.16)))
        bw = (lerp(14.0, 40.0, ease_out_cubic(remap(t, 0.02, 0.24))) if t < 0.24 else
              (40.0 + math.sin(t * 22.0) * 2.0 - 7.0 * remap(t, 0.24, 0.64) if t < 0.64 else
               lerp(33.0, 4.0, ease_in_quad(remap(t, 0.64, 0.98)))))

        base = Image.new("RGBA", (VFX_RES, VFX_RES), (0, 0, 0, 0))
        if t >= 0.06:
            gu = ease_out_cubic(remap(t, 0.06, 0.90))
            ga = 1.0 - ease_in_quad(remap(t, 0.70, 0.98))
            base = _alpha_over_rgba(base, _hd_glass_rose(cx, cy, lerp(28.0, 78.0, gu), lerp(10.0, 28.0, gu), rot=-t * 2.0, alpha_mul=ga))
        portal_s = lerp(0.42, 1.0, ease_out_quad(remap(t, 0.0, 0.16))) * (1.0 - ease_in_quad(remap(t, 0.72, 0.96)))
        if portal_s > 0.05:
            base = _alpha_over_rgba(base, _hd_glass_rose(cx, 26.0, 50.0 * portal_s, 17.0 * portal_s, rot=t * 2.4, alpha_mul=portal_s, glow_boost=1.1))

        fg_rgb = np.zeros((VFX_RES, VFX_RES, 3), dtype=np.float32)
        fg_aa = np.zeros((VFX_RES, VFX_RES), dtype=np.float32)
        ym = np.clip((y_head - YY192) / 16.0, 0.0, 1.0) * np.clip((YY192 - 22.0) / 10.0, 0.0, 1.0)
        _hd_accum(fg_rgb, fg_aa, np.exp(-((XX192 - cx) ** 2) / (2.0 * (bw * 0.80) ** 2)) * ym, (252, 198, 76), 0.90 * inten)
        _hd_accum(fg_rgb, fg_aa, np.exp(-((XX192 - cx) ** 2) / (2.0 * (bw * 0.28) ** 2)) * ym, (255, 254, 240), 1.22 * inten)
        ray_env = clamp01(remap(t, 0.12, 0.26)) * (1.0 - ease_in_quad(remap(t, 0.58, 0.88)))
        tk_y = np.clip((YY192 - 24.0) / max(cy - 24.0, 1.0), 0.0, 1.0)
        for side in (-1, 1):
            ray_x = cx + side * (16.0 + tk_y * 34.0)
            s_beam = np.exp(-((XX192 - ray_x) ** 2) / (2.0 * 7.5 ** 2)) * ym
            _hd_accum(fg_rgb, fg_aa, s_beam, (124, 222, 255), 0.65 * ray_env)
        if t >= 0.08:
            for ridx in range(2):
                ru = (remap(t, 0.08, 0.96) * 1.8 + ridx * 0.5) % 1.0
                _hd_accum(fg_rgb, fg_aa, _hd_ring(cx, cy, lerp(26.0, 86.0, ru), lerp(10.0, 31.0, ru), 4.2), (255, 246, 192), math.sin(ru * math.pi) * inten * 0.85)
            fl = clamp01(remap(t, 0.12, 0.20)) * (1.0 - ease_in_quad(remap(t, 0.32, 0.64)))
            _hd_accum(fg_rgb, fg_aa, _hd_radial(cx, cy - 6.0, 86.0, 7.0, 2.2), (255, 252, 224), 1.05 * fl)
        for idx in range(10):
            u = remap(t, 0.10 + idx * 0.024, 0.98)
            if 0.0 < u < 1.0:
                a = idx * 0.63 + u * 5.2
                sx = cx + (24.0 + 44.0 * u) * math.cos(a)
                sy = (cy - 8.0) - 108.0 * u
                _hd_crystal_shard(fg_rgb, fg_aa, sx, sy, math.degrees(a), 6.2, 3.6, (140, 226, 255) if idx % 2 == 0 else (255, 232, 134), (255, 255, 255), weight=0.90 * math.sin(u * math.pi), glint=False)
        for idx in range(16):
            u = remap(t, 0.06 + idx * 0.018, 0.98)
            if 0.0 < u < 1.0:
                px = cx + math.sin(idx * 2.1 + u * 5.0) * (bw + 24.0)
                py = (cy - 6.0) - 124.0 * u
                _hd_accum(fg_rgb, fg_aa, _hd_radial(px, py, 3.8, 3.8, 1.7), (168, 240, 255) if idx % 3 == 0 else (255, 244, 168), 0.82 * math.sin(u * math.pi))
        fs.append(_add_glow_over(base, fg_rgb, fg_aa))
    return fs


STYLE_B_VFX_SPECS = [
    {
        "slug": "vfx_01_dawn_cross_burst",
        "ko": "십자 여명 폭발", "en": "Dawn Cross Burst",
        "skills": "1-3 여명의 검격",
        "desc": "시안 B 성당 프리즘: 대상 히트박스 최단점에 터지는 고해상도 장미창 파쇄 + 아나모픽 십자 섬광 + 유리 파편",
        "fn": vfx_01_dawn_cross_burst, "fps": VFX_FPS, "pivot": [96, 140], "peakFrame": 4,
        "layer": "over", "anchor": "target_hitbox_closest", "persist": False, "seamlessLoop": False,
    },
    {
        "slug": "vfx_02_shield_slam_impact",
        "ko": "방패·심판 지면 충격파", "en": "Shield Slam Impact",
        "skills": "2-1 방패 연격 · 3-3 심판 강타",
        "desc": "시안 B 성당 프리즘: 대상 히트박스 최단점 지면에 찍히는 스테인드글라스 성채 낙인 + 성광 균열 + 유리 파편 분출",
        "fn": vfx_02_shield_slam_impact, "fps": VFX_FPS, "pivot": [96, 140], "peakFrame": 4,
        "layer": "over", "anchor": "target_hitbox_closest", "persist": False, "seamlessLoop": False,
    },
    {
        "slug": "vfx_03_sword_wave_proj",
        "ko": "성검 파동 검기", "en": "Holy Sword Wave Projectile",
        "skills": "2-2 성검 파동",
        "desc": "시안 B 성당 프리즘: F0~F7 쌍초승달 크리스탈 검기 비행 루프 → F8~F23 대상 히트박스 최단점 파쇄 폭발",
        "fn": vfx_03_sword_wave_proj, "fps": VFX_FPS, "pivot": [96, 96], "peakFrame": 10,
        "layer": "over", "anchor": "projectile_to_target", "persist": False, "seamlessLoop": False, "impactStartFrame": 8,
    },
    {
        "slug": "vfx_04_judgment_heaven_sword",
        "ko": "천상 심판검 강타", "en": "Heavenly Judgment Sword",
        "skills": "2-3 심판 연격",
        "desc": "시안 B 성당 프리즘: 공중 장미창 포털에서 거대 크리스탈 심판 대검 강하 → 지면 성당 낙인 폭발",
        "fn": vfx_04_judgment_heaven_sword, "fps": VFX_FPS, "pivot": [96, 140], "peakFrame": 6,
        "layer": "over", "anchor": "target_hitbox_closest", "persist": False, "seamlessLoop": False,
    },
    {
        "slug": "vfx_05_light_spear_proj",
        "ko": "빛창 투사체 & 관통", "en": "Light Spear Projectile",
        "skills": "3-1 빛창 투척",
        "desc": "시안 B 성당 프리즘: F0~F7 크리스탈 투창·황금 날개 비행 루프 → F8~F23 히트박스 최단점 관통 섬광",
        "fn": vfx_05_light_spear_proj, "fps": VFX_FPS, "pivot": [96, 96], "peakFrame": 10,
        "layer": "over", "anchor": "projectile_to_target", "persist": False, "seamlessLoop": False, "impactStartFrame": 8,
    },
    {
        "slug": "vfx_06_counter_impact",
        "ko": "카운터 방패 충격", "en": "Counter Bash Impact",
        "skills": "4 심판의 방패치기",
        "desc": "시안 B 성당 프리즘: 사파이어 스테인드글라스 이지스 방패 문장 플래시 + 이중 그로기 충격파 + 거울 파편",
        "fn": vfx_06_counter_impact, "fps": VFX_FPS, "pivot": [96, 108], "peakFrame": 4,
        "layer": "over", "anchor": "target_hitbox_closest", "persist": False, "seamlessLoop": False,
    },
    {
        "slug": "vfx_07_dawn_citadel_glyph",
        "ko": "여명의 성채 수호 문양", "en": "Dawn Citadel Glyph",
        "skills": "R1 여명의 성채",
        "desc": "시안 B 성당 프리즘: 24F 무이음 무한 회전 스테인드글라스 성채 + 프리즘 빛 커튼 + 상승 크리스탈 파편",
        "fn": vfx_07_dawn_citadel_glyph, "fps": VFX_FPS, "pivot": [96, 140], "peakFrame": 8,
        "layer": "ground", "anchor": "target_hitbox_closest", "persist": True, "seamlessLoop": True,
    },
    {
        "slug": "vfx_08_first_dawn_pillar",
        "ko": "첫 번째 아침 천상 빛기둥", "en": "First Dawn Sky Pillar",
        "skills": "V 첫 번째 아침의 성역",
        "desc": "시안 B 성당 프리즘: 상단 장미창 포털 + 황금·사파이어 God-rays + 이중 바닥 파동 + 나선 크리스탈",
        "fn": vfx_08_first_dawn_pillar, "fps": VFX_FPS, "pivot": [96, 140], "peakFrame": 6,
        "layer": "over", "anchor": "target_hitbox_closest", "persist": False, "seamlessLoop": False,
    },
]
