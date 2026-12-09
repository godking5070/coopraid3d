"""
Tier-2 Clean Pure-Pixel (96x96 · 1:1 Integer Texel · ZERO Blur · 24F @ 24fps)
Concept-True Bespoke VFX Library for ALL 7 Playable Characters (61 VFX total = 1,464 frames):

  - 02_lance_knight    (9 VFX): Molten Dragon-Forge Gears, Gunlance Shells, Wyrmstake Drill & Scale Ward
  - 04_chronomancer    (8 VFX): Pocket-Watch Clockwork Dials, Emerald Sprouts, Dewdrop & Worldtree Canopy
  - 05_bard            (8 VFX): Golden 5-Line Harp Staves, Rose-Gold Musical Notes & Seraphic Stage
  - 07_dual_blade      (9 VFX): Blackmoon Crescents, Outlined Amethyst Kunai, Poison Needle & Butterflies
  - 09_forest_archer   (9 VFX): Zephyr Wind Vortices, Outlined Feathered Arrows, Root Stake & Four Seasons
  - 11_nebula_mage     (9 VFX): Tilted Golden Armillary Sphere Orbits, Spiral Nebula & Outlined Meteor
  - 12_causality_mage  (9 VFX): Faceted Prism Mirror Shards, Hexagonal Mirror Wall & Phantom Crystal Scythe

Matches the exact finalized 01_guardian Tier-2 Gold Standard:
  - 100% Pure Pixel Art (96x96 RGBA, NEAREST, zero blur)
  - Smooth 24F @ 24.0fps continuous parametric animation
  - Non-empty F0 on every VFX
  - Mathematically seamless 24F infinite loop (theta = 2*pi*fi/24) on all persist=True ground zones
  - Seamless 8F flight loop (F0..F7) + compact unified 16F impact burst (F8..F23, impactStartFrame=8) on projectiles
  - Compact realistic physical projectiles (~34-42px) with crisp 1px dark INK outline and zero internal gaps
  - Exact `ally_feet` anchor on all ally-targeted heals, buffs, wards & sanctuary zones
"""
from __future__ import annotations

import math
import numpy as np
from PIL import Image

from build_guardian_vfx_stained5 import (
    N_FRAMES, FPS_DEFAULT, S96,
    INK, WHITE, CREAM, LEMON, GOLD, GOLD_D, AMBER,
    clamp01, remap, ease_out_cubic, ease_out_quad, ease_in_quad, lerp, with_alpha,
    new_buf, put, add_outline, draw_disc, draw_pixel_sparkle, draw_tapered_flare,
    draw_ring_px, draw_pixel_shard,
)

VFX_RES = S96
VFX_FPS = FPS_DEFAULT
CX96, CY_GROUND = 48, 70
CY_MID = 48

# ==============================================================================
# SHARED PURE-PIXEL 96x96 GEOMETRY & CONCEPT MOTIF HELPERS
# ==============================================================================

def _line_px(buf: np.ndarray, x0: float, y0: float, x1: float, y1: float, col, thick: int = 1):
    dx, dy = x1 - x0, y1 - y0
    steps = max(abs(int(round(dx))), abs(int(round(dy))), 1)
    r = max(0, thick - 1)
    for i in range(steps + 1):
        px = int(round(x0 + dx * i / steps))
        py = int(round(y0 + dy * i / steps))
        if r == 0:
            put(buf, px, py, col)
        else:
            for oy in range(-r, r + 1):
                for ox in range(-r, r + 1):
                    if ox * ox + oy * oy <= r * r + 1:
                        put(buf, px + ox, py + oy, col)


def _ellipse_fill(buf: np.ndarray, cx: float, cy: float, rx: float, ry: float, col):
    if rx < 0.8 or ry < 0.8 or col[3] <= 0:
        return
    x0, x1 = max(0, int(cx - rx - 1)), min(S96, int(cx + rx + 2))
    y0, y1 = max(0, int(cy - ry - 1)), min(S96, int(cy + ry + 2))
    inv_rx2 = 1.0 / max(rx * rx, 0.25)
    inv_ry2 = 1.0 / max(ry * ry, 0.25)
    for y in range(y0, y1):
        dy2 = ((y - cy) ** 2) * inv_ry2
        if dy2 > 1.0:
            continue
        for x in range(x0, x1):
            if ((x - cx) ** 2) * inv_rx2 + dy2 <= 1.0:
                put(buf, x, y, col)


def _draw_poly_fill(buf: np.ndarray, pts: list[tuple[float, float]], col):
    if len(pts) < 3 or col[3] <= 0:
        return
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    y0 = max(0, int(math.floor(min(ys))))
    y1 = min(S96 - 1, int(math.ceil(max(ys))))
    n = len(pts)
    for y in range(y0, y1 + 1):
        inter = []
        for i in range(n):
            x1, y1p = pts[i]
            x2, y2p = pts[(i + 1) % n]
            if (y1p <= y < y2p) or (y2p <= y < y1p):
                t = (y - y1p) / (y2p - y1p)
                inter.append(x1 + t * (x2 - x1))
        inter.sort()
        for j in range(0, len(inter) - 1, 2):
            xa = max(0, int(math.ceil(inter[j])))
            xb = min(S96 - 1, int(math.floor(inter[j + 1])))
            for x in range(xa, xb + 1):
                put(buf, x, y, col)


def _blit_buf(dst: np.ndarray, src: np.ndarray, alpha_mul: float = 1.0):
    if alpha_mul <= 0.02:
        return
    yy, xx = np.nonzero(src[:, :, 3] > 0)
    if alpha_mul >= 0.99:
        for y, x in zip(yy, xx):
            put(dst, int(x), int(y), tuple(int(v) for v in src[y, x]))
    else:
        for y, x in zip(yy, xx):
            c = src[y, x]
            put(dst, int(x), int(y), (int(c[0]), int(c[1]), int(c[2]), int(round(int(c[3]) * alpha_mul))))


def _draw_arc_slash(
    buf: np.ndarray, cx: float, cy: float, rx: float, ry: float,
    a0_deg: float, a1_deg: float, width: float,
    c_core, c_mid, c_edge, alpha_mul: float = 1.0,
):
    """Crisp tapered pixel crescent slash arc."""
    if rx < 2.0 or width < 0.5 or alpha_mul <= 0.04:
        return
    steps = max(36, int(abs(a1_deg - a0_deg) * 0.75))
    for i in range(steps + 1):
        t = i / steps
        ang = math.radians(lerp(a0_deg, a1_deg, t))
        env = math.sin(t * math.pi) ** 0.72
        lw = width * env
        if lw < 0.35:
            put(buf, int(round(cx + rx * math.cos(ang))), int(round(cy + ry * math.sin(ang))), with_alpha(c_edge, alpha_mul))
            continue
        samples = max(3, int(lw * 2.1))
        ratio = ry / max(rx, 1.0)
        for dv in np.linspace(-lw * 0.55, lw * 0.55, samples):
            px = int(round(cx + (rx + dv) * math.cos(ang)))
            py = int(round(cy + (ry + dv * ratio) * math.sin(ang)))
            ad = abs(dv) / max(lw * 0.55, 0.01)
            col = c_core if (ad < 0.34 and env > 0.45) else (c_mid if ad < 0.72 else c_edge)
            put(buf, px, py, with_alpha(col, alpha_mul))


def _draw_diagonal_x_cut(
    buf: np.ndarray, cx: float, cy: float, arm: float, width: float,
    c_core, c_mid, c_edge, tilt_deg: float = 0.0, alpha_mul: float = 1.0,
):
    """Crisp tapered X-slash using 4 opposing flares."""
    ramp = [c_core, c_mid, c_edge]
    for base_ang in (42.0, 222.0, 138.0, 318.0):
        draw_tapered_flare(buf, cx, cy, base_ang + tilt_deg, arm, width, ramp, alpha_mul=alpha_mul)


def _draw_pillar_t2(
    buf: np.ndarray, cx: float, y_bot: float, half_w: float, height: float,
    c_core, c_hi, c_mid, c_outer, alpha_mul: float = 1.0,
    rib_phase: float = 0.0,
):
    """
    Clean Tier-2 translucent 2.5D rounded cylinder sky pillar (ZERO flat rectangle bottom!):
      - Graceful flared bell skirt near the ground + curved elliptical bottom contour matching floor perspective
      - Bright elliptical ground contact splash pool + twin curved front-collar arcs
      - Symmetrical upward-curling splash tongues & pixel glints hugging the cylinder base!
    """
    if half_w < 1.2 or height < 4.0 or alpha_mul <= 0.04:
        return
    ry_base = max(2.8, half_w * 0.40)
    w_base = half_w * 1.32
    y0 = max(1, int(round(y_bot - height)))
    y1 = min(S96 - 1, int(round(y_bot + ry_base + 1)))
    x0 = max(0, int(round(cx - w_base - 2)))
    x1 = min(S96 - 1, int(round(cx + w_base + 2)))

    # 1. Ground impact splash pool under cylinder base
    _ellipse_fill(buf, cx, y_bot + 0.5, w_base * 1.08, ry_base * 1.15, with_alpha(c_mid, alpha_mul * 0.34))
    _ellipse_fill(buf, cx, y_bot + 0.5, w_base * 0.68, ry_base * 0.72, with_alpha(c_hi, alpha_mul * 0.46))

    # 2. Rounded cylinder column with flared bell skirt & true elliptical bottom edge!
    for y in range(y0, y1 + 1):
        vh = clamp01((y_bot - y) / max(height, 1.0))  # 0 at/below y_bot -> 1 at top
        top_fade = clamp01((1.0 - vh) * 3.8)
        # Flared impact bell skirt in bottom 22% of pillar
        skirt = clamp01(1.0 - vh / 0.24)
        w_loc = half_w * (1.0 - 0.16 * vh + 0.32 * (skirt * skirt))
        if w_loc < 0.8:
            continue
        for x in range(x0, x1 + 1):
            dx = x - cx
            ad = abs(dx) / max(w_loc, 0.5)
            if ad > 1.0:
                continue
            # Curved elliptical bottom boundary of cylinder (NEVER a flat horizontal cutoff!)
            y_curve = y_bot + ry_base * math.sqrt(max(0.0, 1.0 - ad * ad))
            if y > y_curve:
                continue
            # Distance from the curved bottom rim (0 at rim -> >0 higher up)
            d_from_rim = y_curve - y
            if d_from_rim <= 1.35:
                # Bright luminous curved base collar lip where cylinder hits the floor!
                col = with_alpha(c_core if ad < 0.58 else c_hi, alpha_mul * 0.92)
            elif ad < 0.24:
                col = with_alpha(c_core, alpha_mul * top_fade * 0.92)
            elif ad < 0.52:
                col = with_alpha(c_hi, alpha_mul * top_fade * 0.74)
            elif ad < 0.82:
                rib = ((int(y + rib_phase) + abs(int(dx))) % 7) == 0
                col = with_alpha(c_hi if rib else c_mid, alpha_mul * top_fade * (0.62 if rib else 0.44))
            else:
                col = with_alpha(c_outer, alpha_mul * top_fade * 0.70)
            put(buf, x, y, col)

    # 3. Ornate front elliptical splash collar rings & upward-curling ground light petals!
    draw_ring_px(buf, cx, y_bot, w_base * 0.98, ry_base * 0.98, 1.4, [c_core, c_hi, c_outer], phase=rib_phase * 0.18, gaps=0, alpha_mul=alpha_mul * 0.86)
    draw_ring_px(buf, cx, y_bot - 2.0, w_base * 1.18, ry_base * 1.12, 1.1, [c_core, c_hi], phase=-rib_phase * 0.25, gaps=4, alpha_mul=alpha_mul * 0.72)
    _ellipse_fill(buf, cx, y_bot, half_w * 0.48, ry_base * 0.44, with_alpha(c_core, alpha_mul * 0.78))

    # 4. Symmetrical upward-curling splash crown flames around the base rim!
    if half_w >= 4.5:
        n_petals = 6 if half_w >= 10.0 else 4
        for k in range(n_petals):
            a = math.pi * (0.08 + 0.84 * k / max(n_petals - 1, 1))  # front semicircle around base!
            px = cx + math.cos(a) * w_base * 0.96
            py = y_bot + math.sin(a) * ry_base * 0.88
            tilt_ang = -90.0 + math.cos(a) * 34.0
            p_len = (7.5 + 4.5 * math.sin(a)) * clamp01(half_w / 14.0)
            draw_tapered_flare(buf, px, py, tilt_ang, p_len, 2.2 * clamp01(half_w / 12.0), [c_core, c_hi, c_outer], alpha_mul=alpha_mul * 0.85)
        draw_pixel_sparkle(buf, cx - w_base * 0.92, y_bot - 1, 1, c_core, c_hi, alpha_mul=alpha_mul * 0.85)
        draw_pixel_sparkle(buf, cx + w_base * 0.92, y_bot - 1, 1, c_core, c_hi, alpha_mul=alpha_mul * 0.85)


def _draw_forge_gear_ring(
    buf: np.ndarray, cx: float, cy: float, rx: float, ry: float,
    rot: float, n_teeth: int, c_hi, c_mid, c_dark, fill_rgba=None, alpha_mul: float = 1.0,
):
    """02_lance_knight signature: Industrial Dragon-Forge gear & gunlance vent ring!"""
    if rx < 3.0 or alpha_mul <= 0.04:
        return
    if fill_rgba is not None:
        _ellipse_fill(buf, cx, cy, rx * 0.86, ry * 0.86, with_alpha(fill_rgba, alpha_mul))
    draw_ring_px(buf, cx, cy, rx, ry, 1.8, [c_hi, c_mid, c_dark], phase=rot, gaps=0, alpha_mul=alpha_mul)
    draw_ring_px(buf, cx, cy, rx * 0.62, ry * 0.62, 1.3, [c_hi, c_mid], phase=-rot * 2.0, gaps=4, alpha_mul=alpha_mul * 0.9)
    for k in range(n_teeth):
        a = rot + 2 * math.pi * k / n_teeth
        x0 = cx + rx * 0.92 * math.cos(a)
        y0 = cy + ry * 0.92 * math.sin(a)
        x1 = cx + (rx + 3.2) * math.cos(a)
        y1 = cy + (ry + 1.5) * math.sin(a)
        _line_px(buf, x0, y0, x1, y1, with_alpha(c_hi if k % 2 == 0 else c_mid, alpha_mul), thick=2)


def _draw_clock_dial(
    buf: np.ndarray, cx: float, cy: float, rx: float, ry: float,
    rot: float, hand_a: float, hand_b: float,
    c_hi, c_mid, c_accent, fill_rgba=None, alpha_mul: float = 1.0,
):
    """04_chronomancer signature: Celestial Pocket-Watch clock dial with 12 ticks, gear notches & moving hands!"""
    if rx < 4.0 or alpha_mul <= 0.04:
        return
    if fill_rgba is not None:
        _ellipse_fill(buf, cx, cy, rx * 0.90, ry * 0.90, with_alpha(fill_rgba, alpha_mul))
    draw_ring_px(buf, cx, cy, rx, ry, 1.6, [c_hi, c_mid], phase=0.0, gaps=0, alpha_mul=alpha_mul)
    draw_ring_px(buf, cx, cy, rx * 0.72, ry * 0.72, 1.1, [c_accent, c_mid], phase=-rot, gaps=6, alpha_mul=alpha_mul * 0.85)
    # 12 crisp clock hour ticks (cardinal ticks longer)
    for k in range(12):
        a = rot * 0.25 + 2 * math.pi * k / 12.0
        r_in = 0.78 if k % 3 == 0 else 0.86
        _line_px(buf, cx + rx * r_in * math.cos(a), cy + ry * r_in * math.sin(a),
                 cx + rx * 0.98 * math.cos(a), cy + ry * 0.98 * math.sin(a),
                 with_alpha(c_hi if k % 3 == 0 else c_mid, alpha_mul))
    # Minute & hour hands
    _line_px(buf, cx, cy, cx + rx * 0.76 * math.cos(hand_a), cy + ry * 0.76 * math.sin(hand_a), with_alpha(c_hi, alpha_mul), 1)
    _line_px(buf, cx, cy, cx + rx * 0.48 * math.cos(hand_b), cy + ry * 0.48 * math.sin(hand_b), with_alpha(c_accent, alpha_mul), 1)
    draw_disc(buf, cx, cy, 1.6, with_alpha(c_hi, alpha_mul))


def _draw_leaf_px(buf: np.ndarray, cx: float, cy: float, ang_deg: float, rx: float, ry: float, c_hi, c_mid, c_dark, alpha_mul: float = 1.0):
    """Crisp pixel botanical leaf / flower petal."""
    draw_pixel_shard(buf, cx, cy, ang_deg, rx, ry, c_hi, c_mid, c_dark, outline_col=None, alpha_mul=alpha_mul)
    a = math.radians(ang_deg)
    _line_px(buf, cx - rx * 0.7 * math.cos(a), cy - rx * 0.7 * math.sin(a),
             cx + rx * 0.7 * math.cos(a), cy + rx * 0.7 * math.sin(a),
             with_alpha(c_hi, alpha_mul * 0.9))


def _draw_music_note_px(buf: np.ndarray, cx: float, cy: float, scale: float, c_hi, c_mid, c_out=INK, double: bool = False, alpha_mul: float = 1.0):
    """Crisp 1px-outlined musical eighth note (♪) or beamed sixteenth note (♫)."""
    if alpha_mul <= 0.05:
        return
    sp = new_buf()
    ix, iy = int(round(cx)), int(round(cy))
    s = max(1, int(round(scale)))
    # Oval notehead
    draw_disc(sp, ix, iy, 2.3 * s, c_mid)
    put(sp, ix - 1, iy - 1, c_hi)
    # Stem going up
    stem_h = int(round(7.5 * s))
    _line_px(sp, ix + int(round(1.6 * s)), iy, ix + int(round(1.6 * s)), iy - stem_h, c_hi, thick=1)
    if double:
        ix2, iy2 = ix + int(round(6.5 * s)), iy - int(round(1.2 * s))
        draw_disc(sp, ix2, iy2, 2.2 * s, c_mid)
        put(sp, ix2 - 1, iy2 - 1, c_hi)
        _line_px(sp, ix2 + int(round(1.5 * s)), iy2, ix2 + int(round(1.5 * s)), iy2 - stem_h, c_hi, thick=1)
        _line_px(sp, ix + int(round(1.6 * s)), iy - stem_h, ix2 + int(round(1.5 * s)), iy2 - stem_h, c_hi, thick=2)
    else:
        # Sweeping flag
        _line_px(sp, ix + int(round(1.6 * s)), iy - stem_h, ix + int(round(5.0 * s)), iy - stem_h + int(round(2.5 * s)), c_hi, thick=2)
        _line_px(sp, ix + int(round(5.0 * s)), iy - stem_h + int(round(2.5 * s)), ix + int(round(3.8 * s)), iy - stem_h + int(round(4.8 * s)), c_mid, thick=1)
    if c_out is not None:
        sp = add_outline(sp, c_out, alpha_thresh=40)
    _blit_buf(buf, sp, alpha_mul)


def _draw_butterfly_px(buf: np.ndarray, cx: float, cy: float, flap: float, c_hi, c_mid, c_dark, alpha_mul: float = 1.0):
    """07_dual_blade signature: Crisp flapping pixel amethyst butterfly!"""
    if alpha_mul <= 0.05:
        return
    ix, iy = int(round(cx)), int(round(cy))
    w = max(1, int(round(3.2 * (0.45 + 0.55 * abs(math.sin(flap))))))
    # Upper & lower wings
    for side in (-1, 1):
        for dx in range(1, w + 1):
            put(buf, ix + side * dx, iy - 1, with_alpha(c_hi if dx == 1 else c_mid, alpha_mul))
            put(buf, ix + side * dx, iy, with_alpha(c_mid if dx < w else c_dark, alpha_mul))
            if dx <= max(1, w - 1):
                put(buf, ix + side * dx, iy - 2, with_alpha(c_mid, alpha_mul))
                put(buf, ix + side * dx, iy + 1, with_alpha(c_dark, alpha_mul))
    put(buf, ix, iy - 1, with_alpha(WHITE, alpha_mul))
    put(buf, ix, iy, with_alpha(c_hi, alpha_mul))
    put(buf, ix, iy + 1, with_alpha(c_dark, alpha_mul))


def _draw_tilted_orbit(
    buf: np.ndarray, cx: float, cy: float, rx: float, ry: float,
    tilt_deg: float, ramp: list, phase: float = 0.0, gaps: int = 0, alpha_mul: float = 1.0,
):
    """11_nebula_mage signature: Tilted elliptical Armillary Sphere golden orbit ring!"""
    if rx < 2.0 or alpha_mul <= 0.04:
        return
    ta = math.radians(tilt_deg)
    ct, st = math.cos(ta), math.sin(ta)
    steps = max(72, int(rx * 5.0))
    n_r = len(ramp)
    for i in range(steps):
        ang = 2 * math.pi * i / steps
        if gaps > 0 and (math.sin(ang * gaps + phase) * 0.5 + 0.5) < 0.25:
            continue
        lx = rx * math.cos(ang)
        ly = ry * math.sin(ang)
        px = cx + lx * ct - ly * st
        py = cy + lx * st + ly * ct
        idx = 0 if math.sin(ang + phase) > 0.2 else min(n_r - 1, 1)
        put(buf, int(round(px)), int(round(py)), with_alpha(ramp[idx], alpha_mul))
        put(buf, int(round(px)), int(round(py + 0.8)), with_alpha(ramp[min(n_r - 1, idx + 1)], alpha_mul * 0.72))


def _draw_hex_mirror_pane(
    buf: np.ndarray, cx: float, cy: float, rx: float, ry: float,
    c_rim_hi, c_rim, c_pane_hi, c_pane_lo, alpha_mul: float = 1.0, rot_deg: float = 0.0,
):
    """12_causality_mage signature: Clean translucent hexagonal/octagonal faceted mirror prism!"""
    if rx < 3.0 or ry < 3.0 or alpha_mul <= 0.04:
        return
    pts = []
    for k in range(6):
        a = math.radians(rot_deg + k * 60.0 + 30.0)
        pts.append((cx + rx * math.cos(a), cy + ry * math.sin(a)))
    _draw_poly_fill(buf, pts, with_alpha(c_pane_lo, alpha_mul))
    # Upper-left bright reflective facet triangle
    _draw_poly_fill(buf, [(cx, cy), pts[3], pts[4], pts[5]], with_alpha(c_pane_hi, alpha_mul))
    # Crisp bevel edges
    for k in range(6):
        x0, y0 = pts[k]
        x1, y1 = pts[(k + 1) % 6]
        col = c_rim_hi if k in (3, 4, 5) else c_rim
        _line_px(buf, x0, y0, x1, y1, with_alpha(col, alpha_mul), thick=1)
    # Inner specular refraction diagonal
    _line_px(buf, cx - rx * 0.45, cy - ry * 0.35, cx + rx * 0.25, cy + ry * 0.40, with_alpha(WHITE, alpha_mul * 0.65), 1)


def _draw_projectile_wrapper(flight_fn, impact_fn) -> list[Image.Image]:
    """
    Standard 24F @ 24fps projectile layout matching finalized 01_guardian:
      - F0..F7  (8F): Seamless flight loop (impactStartFrame = 8)
      - F8..F23 (16F): Compact unified impact burst on target hitbox closest point
    """
    frames = []
    for fi in range(8):
        buf = new_buf()
        flight_fn(buf, fi, fi / 8.0)
        frames.append(Image.fromarray(buf, "RGBA"))
    for fi in range(16):
        buf = new_buf()
        impact_fn(buf, fi, fi / 15.0)
        frames.append(Image.fromarray(buf, "RGBA"))
    return frames


# ==============================================================================
# 1. 02_lance_knight (랜스 창기사 · 드래곤 브레이커 — Molten Dragon-Forge & Gunlance)
# ==============================================================================

LK_W   = (255, 250, 224, 255)
LK_Y   = (255, 214, 86, 255)
LK_O   = (248, 128, 42, 255)
LK_R   = (216, 46, 52, 255)
LK_D   = (108, 22, 34, 255)
LK_IRN = (86, 94, 114, 255)
LK_STL = (176, 188, 210, 255)


def _draw_outlined_gunlance_shell(buf: np.ndarray, tip_x: int, cy: int, length: int = 38, is_wyrmstake: bool = False):
    """Compact 38-40px 1px-outlined gunlance shell / wyrmstake drill spike with ZERO internal gaps!"""
    sp = new_buf()
    tail_x = tip_x - length
    # Solid filled body: conical warhead + brass casing + rear stabilizing fins
    for x in range(tail_x, tip_x + 1):
        u = (x - tail_x) / max(length, 1)  # 0 at tail -> 1 at nose tip
        if u > 0.72:
            # Sharp armor-piercing warhead cone
            ut = (1.0 - u) / 0.28
            hw = max(0, int(round(3.6 * (ut ** 0.72))))
            c_top, c_mid, c_bot = LK_W, LK_Y, LK_O
        elif u > 0.22:
            # Cylindrical casing (or spiral wyrmstake drill ribs)
            hw = 3
            if is_wyrmstake and ((x - tail_x) % 4 < 2):
                c_top, c_mid, c_bot = LK_W, LK_Y, LK_R
            else:
                c_top, c_mid, c_bot = LK_STL, LK_IRN, LK_D
        else:
            # Flared rear stabilizing fins
            uf = 1.0 - u / 0.22
            hw = int(round(2.5 + 3.0 * uf))
            c_top, c_mid, c_bot = LK_Y, LK_O, LK_R
        for dy in range(-hw, hw + 1):
            col = c_top if dy <= -hw // 2 else (c_mid if dy <= 1 else c_bot)
            put(sp, x, cy + dy, col)
    # Glowing molten vent core band
    band_x = tail_x + int(length * 0.52)
    for dy in range(-2, 3):
        put(sp, band_x, cy + dy, LK_W if abs(dy) <= 1 else LK_Y)
        put(sp, band_x + 1, cy + dy, LK_Y if abs(dy) <= 1 else LK_O)
    sp = add_outline(sp, INK, alpha_thresh=40)
    _blit_buf(buf, sp, 1.0)


def _lk_draw_compact_forge_burst(buf: np.ndarray, cx: int, cy: int, u: float, scale: float = 1.0, gold_first: bool = False):
    """Unified Dragon-Forge impact burst (compact when scale < 0.7 for projectiles)."""
    alpha = clamp01(1.0 - ease_in_quad(remap(u, 0.56, 1.0)))
    r_grow = ease_out_cubic(min(1.0, u * 1.85))
    rx = lerp(7.0, 29.0 * scale, r_grow)
    ry = rx * 0.44
    _draw_forge_gear_ring(
        buf, cx, cy, rx, ry, rot=u * 2.2, n_teeth=8,
        c_hi=LK_W if gold_first else LK_Y, c_mid=LK_Y if gold_first else LK_O, c_dark=LK_R,
        fill_rgba=(216, 46, 52, 85), alpha_mul=alpha * 0.88,
    )
    # Sharp radial flame spikes (6 spikes, Tier-2 clean)
    fl_env = math.sin(min(1.0, u * 1.55) * math.pi)
    if fl_env > 0.05:
        ramp = [LK_W, LK_Y, LK_O, LK_R]
        for k in range(6):
            ang = k * 60.0 + u * 22.0 + (30.0 if gold_first else 0.0)
            draw_tapered_flare(buf, cx, cy - 6 * scale, ang, (14.0 + 13.0 * fl_env) * scale, 2.8 * scale * fl_env, ramp, alpha_mul=alpha)
    # Rising forge embers (6 crisp sparks)
    for k in range(6):
        a = k * 1.047 + 0.4
        dist = lerp(4.0, 26.0 * scale, ease_out_quad(u))
        px = cx + math.cos(a) * dist
        py = cy - 6 * scale + math.sin(a) * dist * 0.52 - u * 12.0 * scale
        draw_pixel_sparkle(buf, px, py, 2 if k % 2 == 0 else 1, LK_W, LK_O if k % 2 else LK_Y, alpha_mul=alpha)


def v02_01_dragonvein_burst(_=None) -> list[Image.Image]:
    """1-3 용맥 작렬 폭발 (24F): Dragon-Forge gear burst + twin claw flame slashes!"""
    frames = []
    for fi in range(N_FRAMES):
        u = fi / (N_FRAMES - 1)
        b = new_buf()
        alpha = clamp01(1.0 - ease_in_quad(remap(u, 0.58, 1.0)))
        _lk_draw_compact_forge_burst(b, CX96, CY_GROUND, u, scale=1.0, gold_first=False)
        # Signature 3 dragon-claw flame arcs across impact center
        c_env = math.sin(min(1.0, u * 1.7) * math.pi)
        if c_env > 0.06:
            for oy in (-7, 0, 7):
                _draw_arc_slash(b, CX96, CY_GROUND - 14 + oy, 22 * c_env + 5, 10 * c_env + 2,
                                -145, -25, 2.6 * c_env, LK_W, LK_Y, LK_R, alpha_mul=alpha)
        frames.append(Image.fromarray(b, "RGBA"))
    return frames


def v02_02_scatter_blast(_=None) -> list[Image.Image]:
    """2 기본 산탄 화염 폭발 (24F): Wide shotgun flame-cone scatter + forge shockwave!"""
    frames = []
    for fi in range(N_FRAMES):
        u = fi / (N_FRAMES - 1)
        b = new_buf()
        alpha = clamp01(1.0 - ease_in_quad(remap(u, 0.56, 1.0)))
        rx = lerp(10.0, 34.0, ease_out_cubic(min(1.0, u * 1.7)))
        _draw_forge_gear_ring(b, CX96, CY_GROUND, rx, rx * 0.42, rot=-u * 2.0, n_teeth=8,
                              c_hi=LK_Y, c_mid=LK_O, c_dark=LK_R, fill_rgba=(248, 128, 42, 74), alpha_mul=alpha * 0.85)
        # 5 wide shotgun shelling pellets fanning outward
        for k, ang in enumerate((-52, -26, 0, 26, 52)):
            dist = lerp(4.0, 30.0, ease_out_cubic(u))
            rad = math.radians(ang)
            px = CX96 - 10 + math.cos(rad) * dist
            py = CY_GROUND - 12 + math.sin(rad) * dist * 0.55
            draw_tapered_flare(b, px, py, ang + 180, max(4.0, 14.0 * (1.0 - u * 0.6)), 2.5 * (1.0 - u * 0.5), [LK_W, LK_Y, LK_O, LK_R], alpha_mul=alpha)
            draw_pixel_sparkle(b, px, py, 2 if k % 2 == 0 else 1, LK_W, LK_Y, alpha_mul=alpha)
        frames.append(Image.fromarray(b, "RGBA"))
    return frames


def v02_03_pierce_lance_bolt(_=None) -> list[Image.Image]:
    """2 교체 압축 관통탄 (24F): Compact 38px 1px-outlined shell flight (F0..F7) + compact pierce burst (F8..F23)!"""
    def flight(b, fi, t):
        bob = int(round(math.sin(t * 2 * math.pi) * 1.0))
        cy = CY_MID + bob
        # 1px-outlined fiery exhaust plume + sonic ring behind shell
        ex = new_buf()
        draw_tapered_flare(ex, 32, cy, 180, 18 + 3 * math.sin(t * 4 * math.pi), 3.2, [LK_W, LK_Y, LK_O, LK_R], alpha_mul=1.0)
        ex = add_outline(ex, INK, alpha_thresh=40)
        _blit_buf(b, ex, 0.92)
        ring_x = 58 - int(round((fi % 4) * 4.5))
        rg = new_buf()
        draw_ring_px(rg, ring_x, cy, 3.0, 9.2, 1.3, [LK_W, LK_Y, LK_O], alpha_mul=1.0)
        rg = add_outline(rg, INK, alpha_thresh=40)
        _blit_buf(b, rg, 0.85)
        _draw_outlined_gunlance_shell(b, 68, cy, length=38, is_wyrmstake=False)
        draw_pixel_sparkle(b, 71, cy, 2 if fi % 2 == 0 else 1, LK_W, LK_Y)

    def impact(b, fi, u):
        _lk_draw_compact_forge_burst(b, CX96, CY_MID + 8, u, scale=0.64, gold_first=True)
        # Sharp horizontal pierce line
        if u < 0.55:
            a = 1.0 - u / 0.55
            draw_tapered_flare(b, CX96 - 14, CY_MID, 0, 32 * (0.4 + 0.6 * u), 2.8 * a, [LK_W, LK_Y, LK_O], alpha_mul=a)

    return _draw_projectile_wrapper(flight, impact)


def v02_04_shatter_fissure(_=None) -> list[Image.Image]:
    """2 교체 지축 파쇄 균열 (24F): Branching incandescent molten magma cracks + flying lava shards!"""
    frames = []
    cracks = [(-30, -6), (-22, 10), (-6, 14), (16, 12), (30, -2), (18, -11), (-14, -12)]
    for fi in range(N_FRAMES):
        u = fi / (N_FRAMES - 1)
        b = new_buf()
        alpha = clamp01(1.0 - ease_in_quad(remap(u, 0.62, 1.0)))
        prog = ease_out_cubic(min(1.0, u * 2.2))
        rx = lerp(8.0, 34.0, prog)
        _ellipse_fill(b, CX96, CY_GROUND, rx * 0.85, rx * 0.34, with_alpha((96, 20, 26, 95), alpha))
        draw_ring_px(b, CX96, CY_GROUND, rx, rx * 0.38, 1.6, [LK_Y, LK_O, LK_R], phase=u * 1.5, gaps=4, alpha_mul=alpha * 0.85)
        # Jagged branching lava fissures radiating from ground pivot
        for idx, (dx, dy) in enumerate(cracks):
            ex = CX96 + dx * prog
            ey = CY_GROUND + dy * prog
            mx = CX96 + dx * 0.52 * prog + (3 if idx % 2 == 0 else -3)
            my = CY_GROUND + dy * 0.52 * prog + (-2 if idx % 2 == 0 else 2)
            _line_px(b, CX96, CY_GROUND, mx, my, with_alpha(LK_R, alpha), thick=3)
            _line_px(b, mx, my, ex, ey, with_alpha(LK_O, alpha), thick=2)
            _line_px(b, CX96, CY_GROUND, mx, my, with_alpha(LK_W if u < 0.45 else LK_Y, alpha), thick=1)
        # 5 flying molten rock shards
        for k in range(5):
            a = k * 1.25 + 0.3
            r = lerp(4.0, 26.0, ease_out_quad(u))
            sx = CX96 + math.cos(a) * r
            sy = CY_GROUND - math.sin(min(1.0, u * 1.25) * math.pi) * (16 + k * 3) + math.sin(a) * r * 0.25
            draw_pixel_shard(b, sx, sy, k * 65 + u * 220, 3.2, 1.9, LK_W, LK_O, LK_D, outline_col=INK, alpha_mul=alpha)
        frames.append(Image.fromarray(b, "RGBA"))
    return frames


def v02_05_wyrmstake_spike(_=None) -> list[Image.Image]:
    """3 교체 용격포 말뚝 폭발 (24F): 40px 1px-outlined spiraling Wyrmstake spike (F0..F7) + 2-stage molten detonation (F8..F23)!"""
    def flight(b, fi, t):
        cy = CY_MID + int(round(math.sin(t * 2 * math.pi) * 1.0))
        ex = new_buf()
        draw_tapered_flare(ex, 30, cy, 180, 19, 3.4, [LK_W, LK_Y, LK_O, LK_R], alpha_mul=1.0)
        ex = add_outline(ex, INK, alpha_thresh=40)
        _blit_buf(b, ex, 0.92)
        for off in (0, 1):
            rx_pos = 56 - ((fi * 4 + off * 14) % 26)
            rg = new_buf()
            draw_ring_px(rg, rx_pos, cy, 2.8, 8.2, 1.2, [LK_W, LK_Y, LK_R], alpha_mul=1.0)
            rg = add_outline(rg, INK, alpha_thresh=40)
            _blit_buf(b, rg, 0.80)
        _draw_outlined_gunlance_shell(b, 69, cy, length=40, is_wyrmstake=True)

    def impact(b, fi, u):
        # Stage 1 (u < 0.38): embedded glowing stake pulsing; Stage 2 (u >= 0.38): molten burst!
        if u < 0.42:
            pulse = 0.5 + 0.5 * math.sin(u * 30.0)
            _draw_outlined_gunlance_shell(b, CX96 + 16, CY_MID, length=34, is_wyrmstake=True)
            draw_disc(b, CX96 + 2, CY_MID, 4.0 + 3.0 * pulse, with_alpha(LK_W, 0.85))
            draw_ring_px(b, CX96, CY_MID, 9 + 8 * pulse, 9 + 8 * pulse, 1.4, [LK_W, LK_Y, LK_O], alpha_mul=0.82)
        if u >= 0.30:
            u2 = remap(u, 0.30, 1.0)
            _lk_draw_compact_forge_burst(b, CX96, CY_MID + 6, u2, scale=0.74, gold_first=False)

    return _draw_projectile_wrapper(flight, impact)


def v02_06_scale_ward(_=None) -> list[Image.Image]:
    """3 교체 비늘 방출 (24F, ally_feet): Translucent Dragon-Scale hexagonal chevron ward + orbiting golden scales!"""
    frames = []
    for fi in range(N_FRAMES):
        u = fi / (N_FRAMES - 1)
        b = new_buf()
        alpha = clamp01(min(1.0, (fi + 1) / 3.0) * (1.0 - ease_in_quad(remap(u, 0.68, 1.0))))
        r_grow = ease_out_cubic(min(1.0, u * 2.2))
        rx, ry = lerp(12.0, 26.0, r_grow), lerp(14.0, 27.0, r_grow)
        cy_dome = 48
        # Ground forge ring under ally feet
        _draw_forge_gear_ring(b, CX96, CY_GROUND, rx * 1.05, rx * 0.38, rot=u * 2.0, n_teeth=6,
                              c_hi=LK_Y, c_mid=LK_O, c_dark=LK_R, fill_rgba=(248, 128, 42, 46), alpha_mul=alpha * 0.8)
        # Translucent Tier-2 dome with overlapping dragon-scale chevron texture
        for y in range(max(0, int(cy_dome - ry - 1)), min(S96, int(cy_dome + ry + 2))):
            for x in range(max(0, int(CX96 - rx - 1)), min(S96, int(CX96 + rx + 2))):
                d = ((x - CX96) / max(rx, 1.0)) ** 2 + ((y - cy_dome) / max(ry, 1.0)) ** 2
                if 0.84 <= d <= 1.04:
                    col = LK_W if (y < cy_dome - ry * 0.25) else (LK_Y if y < cy_dome + ry * 0.2 else LK_O)
                    put(b, x, y, with_alpha(col, alpha * 0.92))
                elif d < 0.84:
                    # Subtle dragon-scale hexagonal lattice (40% clean density)
                    gx = (x + (y // 5) * 3) % 8
                    gy = y % 5
                    if (gx == 0 and gy <= 2) or (gx == 4 and gy >= 2) or (gy == 0 and gx in (1, 2, 3)):
                        put(b, x, y, with_alpha(LK_Y, alpha * 0.48))
                    else:
                        put(b, x, y, with_alpha((248, 128, 42, 48), alpha))
        # 4 orbiting 1px-outlined dragon scales
        for k in range(4):
            a = u * math.pi * 2.0 + k * (math.pi * 0.5)
            sx = CX96 + math.cos(a) * (rx + 4)
            sy = cy_dome + math.sin(a) * 10
            draw_pixel_shard(b, sx, sy, math.degrees(a), 3.6, 2.2, LK_W, LK_Y, LK_R, outline_col=INK, alpha_mul=alpha)
        frames.append(Image.fromarray(b, "RGBA"))
    return frames


def v02_07_chain_shell_salvo(_=None) -> list[Image.Image]:
    """R1 연쇄 포격 2연발 (24F): Sequential Gold Pierce Blast (F0..F13) -> Crimson Shatter Blast (F9..F23)!"""
    frames = []
    for fi in range(N_FRAMES):
        u = fi / (N_FRAMES - 1)
        b = new_buf()
        if u <= 0.62:
            _lk_draw_compact_forge_burst(b, CX96 - 9, CY_GROUND - 2, remap(u, 0.0, 0.62), scale=0.84, gold_first=True)
        if u >= 0.34:
            _lk_draw_compact_forge_burst(b, CX96 + 8, CY_GROUND + 1, remap(u, 0.34, 1.0), scale=0.96, gold_first=False)
        frames.append(Image.fromarray(b, "RGBA"))
    return frames


def v02_08_core_vent_eruption(_=None) -> list[Image.Image]:
    """R3 노심 잔열 장판 (24F, persist=True, seamlessLoop=True): Rotating molten forge furnace vent!"""
    frames = []
    for fi in range(N_FRAMES):
        theta = 2.0 * math.pi * fi / N_FRAMES
        b = new_buf()
        pulse = 0.5 + 0.5 * math.sin(theta)
        rx = 30.0 + 2.0 * pulse
        ry = 12.5 + 0.8 * pulse
        _draw_forge_gear_ring(b, CX96, CY_GROUND, rx, ry, rot=theta * 0.5, n_teeth=8,
                              c_hi=LK_W, c_mid=LK_O, c_dark=LK_R, fill_rgba=(186, 42, 34, 92), alpha_mul=0.92)
        # Inner molten furnace grate cross
        for k in range(4):
            a = -theta + k * math.pi * 0.5
            _line_px(b, CX96, CY_GROUND, CX96 + rx * 0.58 * math.cos(a), CY_GROUND + ry * 0.58 * math.sin(a), with_alpha(LK_Y, 0.78), 1)
        draw_disc(b, CX96, CY_GROUND, 3.2 + 1.2 * pulse, with_alpha(LK_W, 0.88))
        # 6 seamless rising embers (periodic phase wrapping cleanly at 24F)
        for k in range(6):
            p = ((fi / N_FRAMES) + k / 6.0) % 1.0
            a = k * 1.047 + theta * 0.5
            ex = CX96 + math.cos(a) * (12.0 + 12.0 * (k % 2))
            ey = CY_GROUND + math.sin(a) * 5.0 - p * 28.0
            ea = math.sin(p * math.pi)
            draw_pixel_sparkle(b, ex, ey, 2 if k % 2 == 0 else 1, LK_W, LK_Y if k % 2 == 0 else LK_O, alpha_mul=ea)
        frames.append(Image.fromarray(b, "RGBA"))
    return frames


def v02_09_twilight_end_cataclysm(_=None) -> list[Image.Image]:
    """V 황혼의 종말 대포격 (24F): Colossal Dragon-Forge flame pillar + lava fissure crater!"""
    frames = []
    for fi in range(N_FRAMES):
        u = fi / (N_FRAMES - 1)
        b = new_buf()
        alpha = clamp01(1.0 - ease_in_quad(remap(u, 0.64, 1.0)))
        env = math.sin(min(1.0, u * 1.35) * math.pi) ** 0.65
        rx = lerp(12.0, 38.0, ease_out_cubic(min(1.0, u * 1.8)))
        _draw_forge_gear_ring(b, CX96, CY_GROUND, rx, rx * 0.40, rot=u * 2.8, n_teeth=12,
                              c_hi=LK_W, c_mid=LK_Y, c_dark=LK_R, fill_rgba=(216, 46, 52, 92), alpha_mul=alpha * 0.9)
        hw = lerp(5.0, 21.0, env)
        _draw_pillar_t2(b, CX96, CY_GROUND, hw, 64.0, LK_W, LK_Y, LK_O, LK_R, alpha_mul=alpha * (0.45 + 0.55 * env), rib_phase=fi * 2.5)
        # Rising twin flame wing flares
        if env > 0.15:
            draw_tapered_flare(b, CX96, CY_GROUND - 8, -142, 30 * env, 4.5 * env, [LK_W, LK_Y, LK_O, LK_R], alpha_mul=alpha)
            draw_tapered_flare(b, CX96, CY_GROUND - 8, -38, 30 * env, 4.5 * env, [LK_W, LK_Y, LK_O, LK_R], alpha_mul=alpha)
        for k in range(6):
            p = (u * 1.4 + k / 6.0) % 1.0
            sx = CX96 + math.cos(k * 1.05 + u * 3.0) * (10 + 18 * p)
            sy = CY_GROUND - 6 - p * 52.0
            draw_pixel_sparkle(b, sx, sy, 2 if k % 2 == 0 else 1, LK_W, LK_Y, alpha_mul=alpha * math.sin(p * math.pi))
        frames.append(Image.fromarray(b, "RGBA"))
    return frames


LANCE_VFX_SPECS = [
    {"slug": "vfx_01_dragonvein_burst", "ko": "용맥 작렬 폭발", "en": "Dragonvein Burst", "skills": "1-3 용맥 장전",
     "fps": VFX_FPS, "res": VFX_RES, "pivot": [CX96, CY_GROUND], "layer": "over", "anchor": "target_hitbox_closest", "persist": False, "pixelArt": True,
     "desc": "용맥 장전 피니시 타격 시 대상 히트박스 최단점에 작렬하는 용염 기어·갈퀴 폭발 (96px 24fps)", "fn": v02_01_dragonvein_burst},
    {"slug": "vfx_02_scatter_blast", "ko": "산탄 화염 폭발", "en": "Scatter Blast", "skills": "2 기본 산탄 연격",
     "fps": VFX_FPS, "res": VFX_RES, "pivot": [CX96, CY_GROUND], "layer": "over", "anchor": "target_hitbox_closest", "persist": False, "pixelArt": True,
     "desc": "영거리 분사·산탄 폭발 시 대상 히트박스 최단점에 부채꼴로 퍼지는 산탄 화염 폭발 (96px 24fps)", "fn": v02_02_scatter_blast},
    {"slug": "vfx_03_pierce_lance_bolt", "ko": "압축 관통탄", "en": "Compressed Pierce Bolt", "skills": "2 교체 관통 연격",
     "fps": VFX_FPS, "res": VFX_RES, "pivot": [CX96, CY_MID], "layer": "over", "anchor": "projectile_to_target", "persist": False, "impactStartFrame": 8, "pixelArt": True,
     "desc": "1px 아웃라인 소형 압축 관통탄(38px) 비행 루프(F0~F7) + 최단점 용염 관통 폭발(F8~F23)", "fn": v02_03_pierce_lance_bolt},
    {"slug": "vfx_04_shatter_fissure", "ko": "지축 파쇄 균열", "en": "Shatter Magma Fissure", "skills": "2 교체 파쇄 연격",
     "fps": VFX_FPS, "res": VFX_RES, "pivot": [CX96, CY_GROUND], "layer": "ground", "anchor": "target_hitbox_closest", "persist": False, "pixelArt": True,
     "desc": "화룡 파쇄 강타 시 대상 최단점 지면에 방사형으로 갈라지는 고무력화 용암 균열 (96px 24fps)", "fn": v02_04_shatter_fissure},
    {"slug": "vfx_05_wyrmstake_spike", "ko": "용격포 말뚝 폭발", "en": "Wyrmstake Spike", "skills": "3 교체 용격포 사출",
     "fps": VFX_FPS, "res": VFX_RES, "pivot": [CX96, CY_MID], "layer": "over", "anchor": "projectile_to_target", "persist": False, "impactStartFrame": 8, "pixelArt": True,
     "desc": "1px 아웃라인 용격포 드릴 말뚝(40px) 비행(F0~F7) → 최단점 관통·2차 고열 폭발(F8~F23)", "fn": v02_05_wyrmstake_spike},
    {"slug": "vfx_06_scale_ward", "ko": "화룡 비늘 수호막", "en": "Dragon Scale Ward", "skills": "3 교체 비늘 방출",
     "fps": VFX_FPS, "res": VFX_RES, "pivot": [CX96, CY_GROUND], "layer": "over", "anchor": "ally_feet", "persist": False, "pixelArt": True,
     "desc": "아군 발밑에 즉시 전개되는 육각 화룡 비늘 보호막 & 회전 비늘 조각 (96px 24fps)", "fn": v02_06_scale_ward},
    {"slug": "vfx_07_chain_shell_salvo", "ko": "연쇄 포격 2연발", "en": "Chain Shell Salvo", "skills": "R1 연쇄 포격",
     "fps": VFX_FPS, "res": VFX_RES, "pivot": [CX96, CY_GROUND], "layer": "over", "anchor": "target_hitbox_closest", "persist": False, "pixelArt": True,
     "desc": "포격의 화신 기원. 대상 최단점에 황금 관통탄→진홍 파쇄탄 순차 연쇄 폭발 (96px 24fps)", "fn": v02_07_chain_shell_salvo},
    {"slug": "vfx_08_core_vent_eruption", "ko": "노심 잔열 장판", "en": "Core Vent Furnace Zone", "skills": "R3 노심 배출",
     "fps": VFX_FPS, "res": VFX_RES, "pivot": [CX96, CY_GROUND], "layer": "ground", "anchor": "target_hitbox_closest", "persist": True, "seamlessLoop": True, "pixelArt": True,
     "desc": "불 꺼지지 않는 가마 기원. 24F 심리스 루프로 회전하는 고온 용광로 노심 장판 (유지)", "fn": v02_08_core_vent_eruption},
    {"slug": "vfx_09_twilight_end_cataclysm", "ko": "황혼의 종말 대포격", "en": "Twilight End Cataclysm", "skills": "V 황혼의 종말",
     "fps": VFX_FPS, "res": VFX_RES, "pivot": [CX96, CY_GROUND], "layer": "over", "anchor": "target_hitbox_closest", "persist": False, "pixelArt": True,
     "desc": "필살기 황혼의 종말. 대상 최단점에 쏟아지는 초대형 용광로 화염 기둥 & 기어 폭발 (96px 24fps)", "fn": v02_09_twilight_end_cataclysm},
]


# ==============================================================================
# 2. 04_chronomancer (시간술사 · 실반 오라클 — Clockwork Pocket-Watch & Worldtree)
# ==============================================================================

CH_W   = (236, 255, 242, 255)
CH_L   = (156, 244, 184, 255)
CH_M   = (68, 206, 122, 255)
CH_D   = (28, 122, 72, 255)
CH_TW  = (224, 254, 255, 255)
CH_TL  = (124, 232, 252, 255)
CH_T   = (52, 174, 228, 255)
CH_RL  = (255, 176, 210, 255)
CH_R   = (226, 84, 134, 255)


def v04_01_worldtree_echo(_=None) -> list[Image.Image]:
    """1-3 세계수 시계 공명 (24F): Rotating golden pocket-watch dial + emerald leaf resonance!"""
    frames = []
    for fi in range(N_FRAMES):
        u = fi / (N_FRAMES - 1)
        b = new_buf()
        alpha = clamp01(1.0 - ease_in_quad(remap(u, 0.58, 1.0)))
        rx = lerp(9.0, 31.0, ease_out_cubic(min(1.0, u * 1.8)))
        _draw_clock_dial(b, CX96, CY_GROUND, rx, rx * 0.44, rot=u * 3.0, hand_a=-math.pi * 0.5 + u * 6.0, hand_b=-math.pi * 0.5 + u * 1.8,
                         c_hi=LEMON, c_mid=GOLD, c_accent=CH_L, fill_rgba=(68, 206, 122, 62), alpha_mul=alpha * 0.92)
        # Rising clockwork gear halo in mid-air
        c_env = math.sin(min(1.0, u * 1.45) * math.pi)
        if c_env > 0.08:
            _draw_clock_dial(b, CX96, CY_GROUND - 20, 14.0 * c_env + 4, 14.0 * c_env + 4,
                             rot=-u * 3.2, hand_a=u * 9.0, hand_b=u * 2.5,
                             c_hi=WHITE, c_mid=GOLD, c_accent=CH_M, fill_rgba=None, alpha_mul=alpha * 0.85)
        for k in range(6):
            a = k * 1.047 + u * 2.0
            dist = lerp(6.0, 26.0, ease_out_quad(u))
            _draw_leaf_px(b, CX96 + math.cos(a) * dist, CY_GROUND - 10 + math.sin(a) * dist * 0.45 - u * 14,
                          math.degrees(a) + 45, 3.6, 1.8, CH_W, CH_L, CH_D, alpha_mul=alpha)
        frames.append(Image.fromarray(b, "RGBA"))
    return frames


def v04_02_sprout_bloom(_=None) -> list[Image.Image]:
    """2 기본 생명의 새싹 개화 (24F, ally_feet): Grounded coiled emerald-gold sprout nest + 3 curving 1px-outlined blooming stems!"""
    frames = []
    veins = [(-25, -2), (-17, 7), (-4, 10), (13, 8), (25, -2), (15, -8), (-13, -8)]
    for fi in range(N_FRAMES):
        u = fi / (N_FRAMES - 1)
        b = new_buf()
        alpha = clamp01(min(1.0, (fi + 1) / 2.0) * (1.0 - ease_in_quad(remap(u, 0.65, 1.0))))
        erupt = ease_out_cubic(min(1.0, u * 2.05))
        rx = lerp(10.0, 29.0, erupt)
        ry = rx * 0.41

        # 1. Warm luminous emerald-gold mossy healing pool & radiating golden root-veins on the ground!
        _ellipse_fill(b, CX96, CY_GROUND, rx * 0.88, ry * 0.90, with_alpha((54, 178, 108, 96), alpha))
        _ellipse_fill(b, CX96, CY_GROUND, rx * 0.56, ry * 0.56, with_alpha((156, 244, 184, 110), alpha))
        for idx, (dx, dy) in enumerate(veins):
            ex = CX96 + dx * erupt
            ey = CY_GROUND + dy * erupt
            mx = CX96 + dx * 0.52 * erupt + (2.0 if idx % 2 == 0 else -2.0)
            my = CY_GROUND + dy * 0.52 * erupt + (-1.5 if idx % 2 == 0 else 1.5)
            _line_px(b, CX96, CY_GROUND, mx, my, with_alpha(CH_L if idx % 2 == 0 else GOLD, alpha * 0.85), thick=2)
            _line_px(b, mx, my, ex, ey, with_alpha(CH_M, alpha * 0.80), thick=1)
        draw_ring_px(b, CX96, CY_GROUND, rx, ry, 1.5, [WHITE, CH_W, CH_L], phase=u * 2.2, gaps=4, alpha_mul=alpha * 0.90)
        draw_ring_px(b, CX96, CY_GROUND, rx * 0.64, ry * 0.64, 1.1, [WHITE, LEMON, GOLD], phase=-u * 2.8, gaps=6, alpha_mul=alpha * 0.82)

        # 2. 1px-outlined coiled spring-green sprout nest collar + 3 graceful blooming living stems!
        sp = new_buf()
        # Coiled living vine-collar hugging the ground ellipse (exact organic ground weight like Thorn Vine!)
        for side_ang0, side_ang1, y_off, col_c in [
            (math.pi * 0.08, math.pi * 0.92, 1.5, CH_M),
            (math.pi * 0.14, math.pi * 0.86, -1.5, CH_L),
        ]:
            n_st = 26
            prev = None
            for k in range(n_st + 1):
                a = lerp(side_ang0, side_ang1, k / n_st)
                bx = CX96 + math.cos(a) * rx * 0.72
                by = CY_GROUND + math.sin(a) * ry * 0.78 + y_off + math.sin(k * 1.1) * 1.1
                if prev is not None:
                    _line_px(sp, prev[0], prev[1], bx, by, col_c, thick=2)
                    if k in (5, 13, 21):
                        # Tiny golden flower-bud pips along the mossy base collar
                        put(sp, int(round(bx)), int(round(by - 1)), WHITE)
                        put(sp, int(round(bx + 1)), int(round(by)), LEMON)
                prev = (bx, by)
        # 4 lush spring-mint base leaves flaring gracefully outward along the ground rim
        for lx, ly, lang in [
            (CX96 - rx * 0.64, CY_GROUND + 1, 162),
            (CX96 - rx * 0.34, CY_GROUND + 4, 145),
            (CX96 + rx * 0.34, CY_GROUND + 4, 35),
            (CX96 + rx * 0.64, CY_GROUND + 1, 18),
        ]:
            _draw_leaf_px(sp, lx, ly, lang, 5.4 * erupt + 1.2, 2.5 * erupt + 0.6, WHITE, CH_L, CH_M)

        # 3 graceful intertwining living sprout stems framing the ally cleanly (zero face overlap!) & blooming overhead!
        tip_positions = []
        for v_idx, (x_off, y_off_b, h_max, sway) in enumerate([(-16, 2, 34, -1), (10, -5, 44, -0.8), (16, 2, 33, 1)]):
            cur_h = h_max * erupt
            steps = 22
            prev = None
            last_pt = (CX96 + x_off, CY_GROUND + y_off_b)
            for k in range(steps + 1):
                s = k / steps
                vy = (CY_GROUND + y_off_b) - cur_h * s
                if v_idx == 1:
                    # Tall crown stem arches gracefully from behind right shoulder to center-top overhead!
                    vx = CX96 + lerp(x_off, 0.0, ease_out_quad(s)) + math.sin(s * 3.8 + u * 1.6) * 2.5
                else:
                    vx = CX96 + x_off * (1.0 + 0.14 * math.sin(s * math.pi)) + math.sin(s * 4.4 + v_idx * 1.5 + u * 1.8) * 3.2 * sway
                if prev is not None:
                    thick = 3 if s < 0.16 else (2 if s < 0.72 else 1)
                    vcol = CH_M if s < 0.22 else (CH_L if s < 0.72 else CH_W)
                    _line_px(sp, prev[0], prev[1], vx, vy, vcol, thick=thick)
                    # Fresh unfurling spring leaves sprouting along each stem!
                    if k in (8, 15):
                        side = -1 if (v_idx == 0 or (v_idx == 1 and k == 15)) else 1
                        _draw_leaf_px(sp, vx + side * 3.8, vy - 1.0, -32 if side > 0 else -148, 4.4 * erupt + 0.8, 2.0, WHITE, CH_L, CH_M)
                prev = (vx, vy)
                last_pt = (vx, vy)
            tip_positions.append((v_idx, last_pt[0], last_pt[1]))

        # Blooming 5-petal golden-cream & cherry-rose flowers opening cleanly at all 3 stem tips!
        if u > 0.10:
            bloom = ease_out_cubic(remap(u, 0.10, 0.56))
            for v_idx, tx, ty in tip_positions:
                f_r = (4.8 if v_idx == 1 else 3.8) * bloom + 1.0
                c_pet = LEMON if v_idx == 1 else (CH_RL if v_idx == 0 else CH_W)
                c_pet2 = GOLD if v_idx == 1 else (CH_R if v_idx == 0 else LEMON)
                for p_i in range(5):
                    pa = -math.pi * 0.5 + p_i * (2 * math.pi / 5.0) + u * 0.8
                    px = tx + math.cos(pa) * f_r
                    py = ty + math.sin(pa) * f_r
                    draw_disc(sp, px, py, max(1.4, f_r * 0.48), c_pet if p_i % 2 == 0 else c_pet2)
                draw_disc(sp, tx, ty, max(1.5, f_r * 0.42), WHITE)

        sp = add_outline(sp, INK, alpha_thresh=40)
        _blit_buf(b, sp, alpha)

        # 3. Drifting golden pollen petals & healing starlight sparkles rising out of the lush sprout bed!
        for k in range(6):
            a = math.radians(-165 + k * 33)
            r_c = lerp(6.0, 26.0, ease_out_quad(u))
            cx_p = CX96 + math.cos(a) * r_c
            cy_p = CY_GROUND - 2.0 - math.sin(min(1.0, u * 1.25) * math.pi) * (16 + (k % 3) * 6) - u * 12.0
            if k % 2 == 0:
                draw_pixel_shard(b, cx_p, cy_p, k * 55 + u * 200, 2.6, 1.6, WHITE, LEMON if k != 2 else CH_RL, GOLD, outline_col=INK, alpha_mul=alpha)
            else:
                draw_pixel_sparkle(b, cx_p, cy_p, 2 if k == 3 else 1, WHITE, CH_L, alpha_mul=alpha)
        frames.append(Image.fromarray(b, "RGBA"))
    return frames


def v04_03_forest_pulse(_=None) -> list[Image.Image]:
    """2 교체 숲의 맥박 파동 (24F, ally_feet): Concentric emerald-gold leaf healing ripples under ally feet!"""
    frames = []
    for fi in range(N_FRAMES):
        u = fi / (N_FRAMES - 1)
        b = new_buf()
        alpha = clamp01(1.0 - ease_in_quad(remap(u, 0.62, 1.0)))
        for wave in (0.0, 0.26):
            wu = remap(u, wave, min(1.0, wave + 0.74))
            if wu <= 0.0:
                continue
            wa = alpha * (1.0 - ease_in_quad(remap(wu, 0.55, 1.0)))
            rx = lerp(7.0, 35.0, ease_out_cubic(wu))
            if wave == 0.0:
                _ellipse_fill(b, CX96, CY_GROUND, rx * 0.9, rx * 0.36, with_alpha((68, 206, 122, 48), wa))
            draw_ring_px(b, CX96, CY_GROUND, rx, rx * 0.40, 1.7, [CH_W, CH_L, CH_M] if wave == 0.0 else [WHITE, LEMON, GOLD],
                         phase=u * 3.0 * (1 if wave == 0 else -1), gaps=4 if wave > 0 else 0, alpha_mul=wa)
        for k in range(6):
            a = k * 1.047 + u * 2.2
            r = lerp(8.0, 31.0, ease_out_quad(u))
            _draw_leaf_px(b, CX96 + math.cos(a) * r, CY_GROUND + math.sin(a) * r * 0.38 - u * 12,
                          math.degrees(a) + 30, 3.8, 1.8, CH_W, CH_L, CH_D, alpha_mul=alpha)
        frames.append(Image.fromarray(b, "RGBA"))
    return frames


def v04_04_morning_dew(_=None) -> list[Image.Image]:
    """2 교체 아침 이슬 투사체 (24F): 1px-outlined crystal teal dewdrop flight (F0..F7) + purifying splash (F8..F23)!"""
    def flight(b, fi, t):
        cy = CY_MID + int(round(math.sin(t * 2 * math.pi) * 2.0))
        # Cohesive 1px-outlined glistening teardrop + small outlined trailing water beads!
        sp = new_buf()
        draw_tapered_flare(sp, 48, cy, 180, 22, 3.4, [CH_TW, CH_TL, CH_T], alpha_mul=1.0)
        draw_disc(sp, 55, cy, 6.4, CH_T)
        draw_disc(sp, 54, cy - 1, 4.6, CH_TL)
        draw_disc(sp, 53, cy - 2, 2.4, CH_TW)
        put(sp, 52, cy - 3, WHITE)
        # Two small trailing dewdrop beads
        draw_disc(sp, 30 + (fi % 4) * 2, cy - 4, 1.8, CH_TL)
        draw_disc(sp, 36 - (fi % 3) * 2, cy + 4, 1.6, CH_L)
        sp = add_outline(sp, INK, alpha_thresh=40)
        _blit_buf(b, sp, 1.0)
        draw_pixel_sparkle(b, 64, cy - 2, 1, WHITE, CH_TW)

    def impact(b, fi, u):
        alpha = clamp01(1.0 - ease_in_quad(remap(u, 0.55, 1.0)))
        rx = lerp(6.0, 22.0, ease_out_cubic(u))
        draw_ring_px(b, CX96, CY_MID + 6, rx, rx * 0.46, 1.6, [WHITE, CH_TW, CH_TL, CH_T], phase=u * 2.0, alpha_mul=alpha)
        draw_ring_px(b, CX96, CY_MID + 6, rx * 0.58, rx * 0.28, 1.2, [WHITE, CH_L], phase=-u * 3.0, gaps=4, alpha_mul=alpha * 0.85)
        for k in range(5):
            a = k * 1.256 + 0.3
            r = lerp(4.0, 19.0, ease_out_quad(u))
            dx = CX96 + math.cos(a) * r
            dy = CY_MID + 2 + math.sin(a) * r * 0.45 - math.sin(u * math.pi) * 10
            draw_disc(b, dx, dy, 1.8 * (1.0 - u * 0.5), with_alpha(CH_TW if k % 2 == 0 else CH_TL, alpha))
            draw_pixel_sparkle(b, dx, dy - 3, 1, WHITE, CH_L, alpha_mul=alpha)

    return _draw_projectile_wrapper(flight, impact)


def v04_05_thorn_vine(_=None) -> list[Image.Image]:
    """3 기본 가시덩굴 무력화 (24F): Briar vines erupting out of a cracked earth-root nest, coiled ground collar & flying soil/petals!"""
    frames = []
    soil_d = (44, 32, 34, 255)
    soil_m = (84, 58, 48, 255)
    root_d = (34, 78, 46, 255)
    cracks = [(-26, -3), (-18, 8), (-4, 11), (14, 9), (26, -2), (16, -9), (-14, -9)]
    for fi in range(N_FRAMES):
        u = fi / (N_FRAMES - 1)
        b = new_buf()
        alpha = clamp01(1.0 - ease_in_quad(remap(u, 0.64, 1.0)))
        erupt = ease_out_cubic(min(1.0, u * 2.1))
        rx = lerp(10.0, 29.0, erupt)
        ry = rx * 0.42

        # 1. Dark cracked-earth impact crater & radial emerald-thorn ground fissures
        _ellipse_fill(b, CX96, CY_GROUND, rx * 0.88, ry * 0.90, with_alpha((26, 46, 36, 138), alpha))
        _ellipse_fill(b, CX96, CY_GROUND, rx * 0.56, ry * 0.56, with_alpha((18, 28, 26, 175), alpha))
        for idx, (dx, dy) in enumerate(cracks):
            ex = CX96 + dx * erupt
            ey = CY_GROUND + dy * erupt
            mx = CX96 + dx * 0.52 * erupt + (2.5 if idx % 2 == 0 else -2.5)
            my = CY_GROUND + dy * 0.52 * erupt + (-1.5 if idx % 2 == 0 else 1.5)
            _line_px(b, CX96, CY_GROUND, mx, my, with_alpha(root_d, alpha), thick=2)
            _line_px(b, mx, my, ex, ey, with_alpha(CH_D, alpha), thick=1)
            if idx % 2 == 0:
                put(b, int(round(mx)), int(round(my)), with_alpha(CH_R, alpha))
        draw_ring_px(b, CX96, CY_GROUND, rx, ry, 1.5, [CH_L, CH_M, CH_D], phase=u * 2.0, gaps=4, alpha_mul=alpha * 0.85)

        # 2. 1px-outlined coiled horizontal base root-collar + 3 intertwining thorny briar vines!
        sp = new_buf()
        # Coiled briar base nest hugging the ground ellipse (anchors vines firmly to earth!)
        for side_ang0, side_ang1, y_off, col_c in [
            (math.pi * 0.08, math.pi * 0.92, 1.5, CH_D),
            (math.pi * 0.14, math.pi * 0.86, -1.5, CH_M),
        ]:
            n_st = 26
            prev = None
            for k in range(n_st + 1):
                a = lerp(side_ang0, side_ang1, k / n_st)
                bx = CX96 + math.cos(a) * rx * 0.72
                by = CY_GROUND + math.sin(a) * ry * 0.78 + y_off + math.sin(k * 1.1) * 1.1
                if prev is not None:
                    _line_px(sp, prev[0], prev[1], bx, by, col_c, thick=2)
                    if k in (5, 13, 21):
                        _line_px(sp, bx, by, bx + math.cos(a) * 4.0, by + 2.5, CH_R, thick=1)
                prev = (bx, by)
        # 4 base bramble leaves flaring left & right right along the ground edge
        for lx, ly, lang in [
            (CX96 - rx * 0.62, CY_GROUND + 1, 162),
            (CX96 - rx * 0.34, CY_GROUND + 4, 145),
            (CX96 + rx * 0.34, CY_GROUND + 4, 35),
            (CX96 + rx * 0.62, CY_GROUND + 1, 18),
        ]:
            _draw_leaf_px(sp, lx, ly, lang, 5.2 * erupt + 1.2, 2.3 * erupt + 0.6, CH_W, CH_M, CH_D)

        # 3 erupting vertical briar vines with flared root-bases buried inside the nest!
        for v_idx, (x_off, y_off_b, h_max, sway) in enumerate([(-11, 2, 35, -1), (0, 3, 45, 1), (11, 2, 33, -1)]):
            cur_h = h_max * erupt
            steps = 22
            prev = None
            for k in range(steps + 1):
                s = k / steps
                vy = (CY_GROUND + y_off_b) - cur_h * s
                vx = CX96 + x_off * (1.0 - 0.32 * s) + math.sin(s * 5.2 + v_idx * 1.4 + u * 2.0) * 4.8 * sway
                if prev is not None:
                    thick = 3 if s < 0.18 else (2 if s < 0.72 else 1)
                    vcol = CH_D if s < 0.16 else (CH_M if s < 0.64 else CH_L)
                    _line_px(sp, prev[0], prev[1], vx, vy, vcol, thick=thick)
                    if k in (6, 12, 17):
                        side = 1 if (k + v_idx) % 2 == 0 else -1
                        _line_px(sp, vx, vy, vx + side * 4.5, vy - 2.0, CH_RL if k == 17 else CH_R, thick=1)
                prev = (vx, vy)
        sp = add_outline(sp, INK, alpha_thresh=40)
        _blit_buf(b, sp, alpha)

        # 3. Kicked-up 1px-outlined soil clods & rose petals bursting out of the root crater!
        for k in range(6):
            a = math.radians(-165 + k * 33)
            r_c = lerp(6.0, 26.0, ease_out_quad(u))
            cx_p = CX96 + math.cos(a) * r_c
            cy_p = CY_GROUND + 1.0 - math.sin(min(1.0, u * 1.35) * math.pi) * (14 + (k % 3) * 5) + math.sin(a) * 4.0
            if k % 2 == 0:
                draw_pixel_shard(b, cx_p, cy_p, k * 55 + u * 220, 2.6, 1.8, CH_RL, CH_R, CH_D, outline_col=INK, alpha_mul=alpha)
            else:
                draw_pixel_shard(b, cx_p, cy_p, k * 70 - u * 180, 2.4, 1.6, soil_m, soil_d, INK, outline_col=INK, alpha_mul=alpha)
        for k in range(4):
            draw_pixel_sparkle(b, CX96 + (-15 + k * 10), CY_GROUND - 10 - u * 24 - (k % 2) * 6, 1, CH_W, CH_RL, alpha_mul=alpha)
        frames.append(Image.fromarray(b, "RGBA"))
    return frames


def v04_06_life_sapling(_=None) -> list[Image.Image]:
    """R1 생명의 묘목 장판 (24F, ally_feet, persist=True, seamlessLoop=True): Breathing emerald Worldtree sapling!"""
    frames = []
    for fi in range(N_FRAMES):
        theta = 2.0 * math.pi * fi / N_FRAMES
        b = new_buf()
        pulse = 0.5 + 0.5 * math.sin(theta)
        rx, ry = 28.0 + 1.5 * pulse, 11.5 + 0.6 * pulse
        _ellipse_fill(b, CX96, CY_GROUND, rx * 0.9, ry * 0.9, (68, 206, 122, 46))
        draw_ring_px(b, CX96, CY_GROUND, rx, ry, 1.5, [CH_W, CH_L, CH_M], phase=theta, gaps=0, alpha_mul=0.88)
        draw_ring_px(b, CX96, CY_GROUND, rx * 0.62, ry * 0.62, 1.2, [LEMON, GOLD], phase=-theta, gaps=6, alpha_mul=0.82)
        # Breathing pixel sapling with golden crown
        sway = math.sin(theta) * 1.4
        sp = new_buf()
        _line_px(sp, CX96, CY_GROUND, CX96 + sway * 0.5, CY_GROUND - 18, CH_D, thick=2)
        _line_px(sp, CX96, CY_GROUND - 2, CX96 + sway * 0.5, CY_GROUND - 18, CH_M, thick=1)
        _draw_leaf_px(sp, CX96 - 6 + sway, CY_GROUND - 14, -145 + sway * 4, 6.5, 3.0, CH_W, CH_L, CH_D)
        _draw_leaf_px(sp, CX96 + 6 + sway, CY_GROUND - 14, -35 + sway * 4, 6.5, 3.0, CH_W, CH_L, CH_D)
        _draw_leaf_px(sp, CX96 + sway, CY_GROUND - 22, -90 + sway * 3, 5.5, 3.2, WHITE, CH_W, CH_M)
        sp = add_outline(sp, INK, alpha_thresh=40)
        _blit_buf(b, sp, 1.0)
        # 6 seamless rising healing motes
        for k in range(6):
            p = ((fi / N_FRAMES) + k / 6.0) % 1.0
            a = k * 1.047 + theta * 0.5
            draw_pixel_sparkle(b, CX96 + math.cos(a) * 18, CY_GROUND - 4 - p * 28,
                               2 if k % 2 == 0 else 1, WHITE, CH_L if k % 2 == 0 else LEMON, alpha_mul=math.sin(p * math.pi))
        frames.append(Image.fromarray(b, "RGBA"))
    return frames


def v04_07_season_flower(_=None) -> list[Image.Image]:
    """R2 계절꽃 시계 중계 (24F, ally_feet, persist=True, seamlessLoop=True): Pocket-watch clock dial + 4-season petals!"""
    frames = []
    season_cols = [(CH_RL, CH_R), (CH_W, CH_M), (LEMON, AMBER), (CH_TW, CH_T)]
    for fi in range(N_FRAMES):
        theta = 2.0 * math.pi * fi / N_FRAMES
        b = new_buf()
        _draw_clock_dial(b, CX96, CY_GROUND, 30.0, 12.5, rot=theta, hand_a=theta * 2.0, hand_b=theta,
                         c_hi=LEMON, c_mid=GOLD, c_accent=CH_L, fill_rgba=(156, 244, 184, 42), alpha_mul=0.90)
        # 4 rotating seasonal flower petals around the clock bezel
        for k in range(4):
            a = theta + k * math.pi * 0.5
            px = CX96 + math.cos(a) * 23.0
            py = CY_GROUND + math.sin(a) * 9.5 - 3.0
            c_hi, c_mid = season_cols[k]
            _draw_leaf_px(b, px, py, math.degrees(a), 4.6, 2.4, WHITE, c_hi, c_mid, alpha_mul=0.92)
            draw_pixel_sparkle(b, px, py - 5, 1, WHITE, c_hi, alpha_mul=0.75)
        frames.append(Image.fromarray(b, "RGBA"))
    return frames


def v04_08_worldtree_bloom(_=None) -> list[Image.Image]:
    """V 세계수 만개 빛기둥 (24F, ally_feet): Luminous emerald-gold sanctuary pillar + celestial clock crown!"""
    frames = []
    for fi in range(N_FRAMES):
        u = fi / (N_FRAMES - 1)
        b = new_buf()
        alpha = clamp01(1.0 - ease_in_quad(remap(u, 0.64, 1.0)))
        env = math.sin(min(1.0, u * 1.32) * math.pi) ** 0.65
        rx = lerp(12.0, 36.0, ease_out_cubic(min(1.0, u * 1.8)))
        _draw_clock_dial(b, CX96, CY_GROUND, rx, rx * 0.38, rot=u * 2.5, hand_a=u * 8.0, hand_b=u * 2.0,
                         c_hi=LEMON, c_mid=GOLD, c_accent=CH_L, fill_rgba=(68, 206, 122, 68), alpha_mul=alpha * 0.90)
        _draw_pillar_t2(b, CX96, CY_GROUND, lerp(5.0, 19.0, env), 64.0, WHITE, CH_W, CH_L, GOLD, alpha_mul=alpha * (0.45 + 0.55 * env), rib_phase=-fi * 2.0)
        # Floating celestial clock halo near top of pillar
        if env > 0.15:
            _draw_clock_dial(b, CX96, 24, 14.0 * env + 3, 14.0 * env + 3, rot=-u * 3.0, hand_a=-u * 9.0, hand_b=u * 3.0,
                             c_hi=WHITE, c_mid=LEMON, c_accent=CH_L, fill_rgba=None, alpha_mul=alpha * 0.88)
        for k in range(6):
            p = (u * 1.3 + k / 6.0) % 1.0
            a = k * 1.047 + u * 2.5
            _draw_leaf_px(b, CX96 + math.cos(a) * (10 + 16 * p), CY_GROUND - 8 - p * 50, math.degrees(a), 3.6, 1.8, CH_W, CH_L, CH_D, alpha_mul=alpha * math.sin(p * math.pi))
        frames.append(Image.fromarray(b, "RGBA"))
    return frames


CHRONO_VFX_SPECS = [
    {"slug": "vfx_01_worldtree_echo", "ko": "세계수 시계 공명", "en": "Worldtree Chrono Echo", "skills": "1-3 세계수의 울림 · R3 장미 수확",
     "fps": VFX_FPS, "res": VFX_RES, "pivot": [CX96, CY_GROUND], "layer": "over", "anchor": "target_hitbox_closest", "persist": False, "pixelArt": True,
     "desc": "대상 최단점에 회전하는 천체 회중시계 문자판과 신록 잎사귀 공명파 (96px 24fps)", "fn": v04_01_worldtree_echo},
    {"slug": "vfx_02_sprout_bloom", "ko": "생명의 새싹 개화", "en": "Life Sprout Bloom", "skills": "2 기본 생명의 새싹 · Q 개화",
     "fps": VFX_FPS, "res": VFX_RES, "pivot": [CX96, CY_GROUND], "layer": "over", "anchor": "ally_feet", "persist": False, "pixelArt": True,
     "desc": "아군 발밑에서 줄기가 솟아올라 신록 잎과 황금 꽃봉오리가 피어나는 직접 치유 (96px 24fps)", "fn": v04_02_sprout_bloom},
    {"slug": "vfx_03_forest_pulse", "ko": "숲의 맥박 파동", "en": "Forest Pulse Wave", "skills": "2 교체 숲의 맥박 · F 축복",
     "fps": VFX_FPS, "res": VFX_RES, "pivot": [CX96, CY_GROUND], "layer": "ground", "anchor": "ally_feet", "persist": False, "pixelArt": True,
     "desc": "아군 발밑으로 부드럽게 퍼져나가는 2중 신록·황금 잎사귀 치유 파동 (96px 24fps)", "fn": v04_03_forest_pulse},
    {"slug": "vfx_04_morning_dew", "ko": "아침 이슬 투사체", "en": "Morning Dew Orb", "skills": "2 교체 이슬방울 · 3 청명한 이슬",
     "fps": VFX_FPS, "res": VFX_RES, "pivot": [CX96, CY_MID], "layer": "over", "anchor": "projectile_to_target", "persist": False, "impactStartFrame": 8, "pixelArt": True,
     "desc": "1px 아웃라인 청록 이슬방울 비행(F0~F7) + 정화·치유 물방울 파동(F8~F23)", "fn": v04_04_morning_dew},
    {"slug": "vfx_05_thorn_vine", "ko": "가시덩굴 무력화", "en": "Thorn Vine Lash", "skills": "3 기본 가시덩굴",
     "fps": VFX_FPS, "res": VFX_RES, "pivot": [CX96, CY_GROUND], "layer": "over", "anchor": "target_hitbox_closest", "persist": False, "pixelArt": True,
     "desc": "대상 최단점 지면에서 1px 아웃라인 장미 가시덩굴 3줄기가 솟구치는 무력화 타격 (96px 24fps)", "fn": v04_05_thorn_vine},
    {"slug": "vfx_06_life_sapling", "ko": "생명의 묘목 장판", "en": "Life Sapling HoT", "skills": "R1 생명의 묘목",
     "fps": VFX_FPS, "res": VFX_RES, "pivot": [CX96, CY_GROUND], "layer": "ground", "anchor": "ally_feet", "persist": True, "seamlessLoop": True, "pixelArt": True,
     "desc": "아군 발밑에 자리 잡아 숨 쉬듯 24F 심리스 루프하는 지속 치유 묘목 (유지)", "fn": v04_06_life_sapling},
    {"slug": "vfx_07_season_flower", "ko": "계절꽃 시계 중계", "en": "Season Relay Flower", "skills": "R2 계절의 중계",
     "fps": VFX_FPS, "res": VFX_RES, "pivot": [CX96, CY_GROUND], "layer": "ground", "anchor": "ally_feet", "persist": True, "seamlessLoop": True, "pixelArt": True,
     "desc": "아군 발밑에 시곗바늘과 사계 꽃잎이 24F 심리스 회전하는 중계 장판 (유지)", "fn": v04_07_season_flower},
    {"slug": "vfx_08_worldtree_bloom", "ko": "세계수 만개 빛기둥", "en": "Worldtree Bloom Pillar", "skills": "V 세계수의 만개",
     "fps": VFX_FPS, "res": VFX_RES, "pivot": [CX96, CY_GROUND], "layer": "over", "anchor": "ally_feet", "persist": False, "pixelArt": True,
     "desc": "필살기 세계수의 만개. 아군 발밑 천체 시계륜과 신록 빛기둥 광역 회복 (96px 24fps)", "fn": v04_08_worldtree_bloom},
]


# ==============================================================================
# 3. 05_bard (음유시인 · 세라픽 바드 — Golden Harp Staves & Rose-Gold Musical Notes)
# ==============================================================================

BD_W   = (255, 250, 232, 255)
BD_L   = (255, 224, 134, 255)
BD_G   = (244, 182, 62, 255)
BD_PL  = (255, 194, 220, 255)
BD_P   = (238, 102, 152, 255)
BD_PD  = (156, 46, 108, 255)
BD_SKY = (154, 232, 255, 255)


def _draw_curved_staff_rings(buf: np.ndarray, cx: float, cy: float, rx: float, ry: float, phase: float, alpha_mul: float = 1.0):
    """05_bard signature: Clean 3-line golden musical stave ellipses!"""
    for idx, sc in enumerate((1.0, 0.84, 0.68)):
        col = [BD_W, BD_L] if idx == 0 else ([BD_PL, BD_P] if idx == 1 else [BD_L, BD_G])
        draw_ring_px(buf, cx, cy, rx * sc, ry * sc, 1.1, col, phase=phase * (1 if idx != 1 else -1), gaps=0 if idx == 0 else 4, alpha_mul=alpha_mul * (0.92 - idx * 0.12))


def v05_01_staccato_note(_=None) -> list[Image.Image]:
    """1-1 스타카토 음표탄 (24F): 1px-outlined golden eighth-note flight (F0..F7) + harmonic chime pop (F8..F23)!"""
    def flight(b, fi, t):
        cy = CY_MID + int(round(math.sin(t * 2 * math.pi) * 2.5))
        # Crisp 1px-outlined wavy musical ribbon behind bold eighth note
        rb = new_buf()
        for oy, col in [(-3, BD_PL), (0, BD_L), (3, BD_G)]:
            pts = [(x, cy + oy + math.sin((x * 0.18) - t * 2 * math.pi) * 2.0) for x in range(26, 52, 2)]
            for i in range(len(pts) - 1):
                _line_px(rb, pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1], col)
        rb = add_outline(rb, INK, alpha_thresh=40)
        _blit_buf(b, rb, 0.85)
        _draw_music_note_px(b, 56, cy + 4, 1.35, WHITE, BD_G, c_out=INK, double=False)
        draw_pixel_sparkle(b, 67, cy - 5, 2 if fi % 2 == 0 else 1, WHITE, BD_L)

    def impact(b, fi, u):
        alpha = clamp01(1.0 - ease_in_quad(remap(u, 0.54, 1.0)))
        rx = lerp(6.0, 21.0, ease_out_cubic(u))
        _draw_curved_staff_rings(b, CX96, CY_MID + 4, rx, rx * 0.48, u * 2.4, alpha_mul=alpha)
        for k in range(3):
            a = k * 2.09 + u * 1.4
            r = lerp(4.0, 17.0, ease_out_quad(u))
            _draw_music_note_px(b, CX96 + math.cos(a) * r, CY_MID - 2 - u * 10 + math.sin(a) * r * 0.3,
                                0.75, WHITE, BD_G if k != 1 else BD_P, c_out=INK, alpha_mul=alpha * 0.88)

    return _draw_projectile_wrapper(flight, impact)


def v05_02_piercing_treble(_=None) -> list[Image.Image]:
    """1-3 천상의 관통음 (24F): 1px-outlined golden-rose harmonic spear + beamed double-note (F0..F7) + chime burst (F8..F23)!"""
    def flight(b, fi, t):
        cy = CY_MID + int(round(math.sin(t * 2 * math.pi) * 1.2))
        # Sleek 1px-outlined golden-rose sonic spear-wave body
        sp = new_buf()
        tip_x, tail_x = 69, 27
        for x in range(tail_x, tip_x + 1):
            u = (x - tail_x) / max(tip_x - tail_x, 1)
            if u > 0.72:
                hw = max(0, int(round(4.4 * ((1.0 - u) / 0.28))))
            elif u < 0.28:
                hw = max(0, int(round(3.6 * (u / 0.28))))
            else:
                hw = 3 if u < 0.52 else 4
            for dy in range(-hw, hw + 1):
                col = WHITE if abs(dy) <= 1 and u > 0.45 else (BD_L if dy <= 0 else BD_P)
                put(sp, x, cy + dy, col)
        sp = add_outline(sp, INK, alpha_thresh=40)
        _blit_buf(b, sp, 1.0)
        # Bold 1px-outlined beamed double note riding the sonic spear!
        _draw_music_note_px(b, 47, cy + 3, 1.10, WHITE, BD_G, c_out=INK, double=True)
        draw_pixel_sparkle(b, 71, cy, 2 if fi % 2 == 0 else 1, WHITE, BD_PL)

    def impact(b, fi, u):
        alpha = clamp01(1.0 - ease_in_quad(remap(u, 0.56, 1.0)))
        rx = lerp(7.0, 24.0, ease_out_cubic(u))
        _draw_curved_staff_rings(b, CX96, CY_MID + 6, rx, rx * 0.45, -u * 3.0, alpha_mul=alpha)
        draw_tapered_flare(b, CX96 - 12, CY_MID, 0, 28 * (0.4 + 0.6 * u), 2.8 * (1.0 - u * 0.6), [WHITE, BD_L, BD_P], alpha_mul=alpha)
        for k in range(4):
            draw_pixel_sparkle(b, CX96 + math.cos(k * 1.57 + u * 2.0) * (10 + 10 * u), CY_MID - 4 + math.sin(k * 1.57) * 8,
                               2 if k % 2 == 0 else 1, WHITE, BD_L if k % 2 == 0 else BD_PL, alpha_mul=alpha)

    return _draw_projectile_wrapper(flight, impact)


def v05_03_solo_melody(_=None) -> list[Image.Image]:
    """2 기본 독주 치유 선율 (24F, ally_feet): Spiraling rose-gold notes ascending smoothly over a harp chord ring!"""
    frames = []
    for fi in range(N_FRAMES):
        u = fi / (N_FRAMES - 1)
        b = new_buf()
        alpha = clamp01(min(1.0, (fi + 1) / 2.0) * (1.0 - ease_in_quad(remap(u, 0.65, 1.0))))
        rx = lerp(10.0, 27.0, ease_out_cubic(min(1.0, u * 1.8)))
        _draw_curved_staff_rings(b, CX96, CY_GROUND, rx, rx * 0.38, u * 2.5, alpha_mul=alpha * 0.88)
        # 3 rising spiraling notes around ally
        for k in range(3):
            a = u * 4.5 + k * 2.094
            nx = CX96 + math.cos(a) * lerp(10.0, 18.0, u)
            ny = CY_GROUND - 8 - u * 28.0 - k * 5.0 + math.sin(a) * 3.0
            _draw_music_note_px(b, nx, ny, 0.88, WHITE, BD_G if k != 1 else BD_P, c_out=INK, double=(k == 1), alpha_mul=alpha)
        for k in range(4):
            a = -u * 3.0 + k * 1.57
            draw_pixel_sparkle(b, CX96 + math.cos(a) * 18, CY_GROUND - 14 - u * 16 + math.sin(a) * 6,
                               2 if k % 2 == 0 else 1, WHITE, BD_PL if k % 2 else BD_L, alpha_mul=alpha)
        frames.append(Image.fromarray(b, "RGBA"))
    return frames


def v05_04_choir_harmony(_=None) -> list[Image.Image]:
    """2 교체 합창 성가 파동 (24F, ally_feet): Wide golden-rose musical staff ripple & soaring choir duet notes!"""
    frames = []
    for fi in range(N_FRAMES):
        u = fi / (N_FRAMES - 1)
        b = new_buf()
        alpha = clamp01(1.0 - ease_in_quad(remap(u, 0.62, 1.0)))
        rx = lerp(9.0, 36.0, ease_out_cubic(min(1.0, u * 1.7)))
        _ellipse_fill(b, CX96, CY_GROUND, rx * 0.88, rx * 0.36, with_alpha((244, 182, 62, 42), alpha))
        _draw_curved_staff_rings(b, CX96, CY_GROUND, rx, rx * 0.40, u * 2.8, alpha_mul=alpha)
        for k in range(4):
            a = k * 1.57 + u * 2.4
            nx = CX96 + math.cos(a) * lerp(10.0, 26.0, ease_out_quad(u))
            ny = CY_GROUND - 6 + math.sin(a) * 8.0 - u * 20.0
            _draw_music_note_px(b, nx, ny, 0.85, WHITE, BD_P if k % 2 else BD_G, c_out=INK, double=(k % 2 == 0), alpha_mul=alpha)
        frames.append(Image.fromarray(b, "RGBA"))
    return frames


def v05_05_dissonance_burst(_=None) -> list[Image.Image]:
    """3 기본 불협화음 충격 (24F): Jagged magenta-gold sawtooth soundwave shock shattering outward!"""
    frames = []
    for fi in range(N_FRAMES):
        u = fi / (N_FRAMES - 1)
        b = new_buf()
        alpha = clamp01(1.0 - ease_in_quad(remap(u, 0.56, 1.0)))
        r_base = lerp(7.0, 30.0, ease_out_cubic(min(1.0, u * 1.8)))
        # Jagged sawtooth audio waveform ring
        pts = []
        n_pts = 24
        for k in range(n_pts):
            a = 2 * math.pi * k / n_pts + u * 1.6
            jag = 1.24 if k % 2 == 0 else 0.78
            pts.append((CX96 + r_base * jag * math.cos(a), CY_GROUND - 14 + r_base * 0.62 * jag * math.sin(a)))
        for k in range(n_pts):
            p0, p1 = pts[k], pts[(k + 1) % n_pts]
            _line_px(b, p0[0], p0[1], p1[0], p1[1], with_alpha(WHITE if k % 4 == 0 else (BD_P if k % 2 == 0 else BD_L), alpha), thick=2)
        draw_ring_px(b, CX96, CY_GROUND, r_base * 0.95, r_base * 0.38, 1.5, [BD_PL, BD_P, BD_PD], phase=-u * 3.0, gaps=4, alpha_mul=alpha * 0.85)
        for k in range(4):
            draw_tapered_flare(b, CX96, CY_GROUND - 14, k * 90 + 45 + u * 20, 16 * (1.0 - u * 0.4), 2.5 * (1.0 - u * 0.5), [WHITE, BD_PL, BD_P], alpha_mul=alpha)
        frames.append(Image.fromarray(b, "RGBA"))
    return frames


def v05_06_ensemble_sigil(_=None) -> list[Image.Image]:
    """R1 협연 지휘 문장 (24F, ally_feet): Sweeping golden conductor's baton arcs + radiant seraphic harp crest!"""
    frames = []
    for fi in range(N_FRAMES):
        u = fi / (N_FRAMES - 1)
        b = new_buf()
        alpha = clamp01(1.0 - ease_in_quad(remap(u, 0.64, 1.0)))
        rx = lerp(10.0, 28.0, ease_out_cubic(min(1.0, u * 1.8)))
        _draw_curved_staff_rings(b, CX96, CY_GROUND, rx, rx * 0.38, u * 2.2, alpha_mul=alpha * 0.88)
        # Dual sweeping baton infinity arcs above ally
        env = math.sin(min(1.0, u * 1.4) * math.pi)
        if env > 0.06:
            _draw_arc_slash(b, CX96, CY_GROUND - 22, 22 * env + 4, 12 * env + 3, -170 + u * 40, -10 + u * 40, 2.8 * env, WHITE, BD_L, BD_P, alpha_mul=alpha)
            _draw_arc_slash(b, CX96, CY_GROUND - 22, 18 * env + 3, 10 * env + 2, 10 - u * 40, 170 - u * 40, 2.4 * env, WHITE, BD_PL, BD_G, alpha_mul=alpha)
        _draw_music_note_px(b, CX96, CY_GROUND - 22 - u * 6, 1.05, WHITE, BD_G, c_out=INK, double=True, alpha_mul=alpha)
        for k in range(4):
            draw_pixel_sparkle(b, CX96 + math.cos(k * 1.57 + u * 2.8) * 20, CY_GROUND - 20 + math.sin(k * 1.57 + u * 2.8) * 10,
                               2 if k % 2 == 0 else 1, WHITE, BD_L, alpha_mul=alpha)
        frames.append(Image.fromarray(b, "RGBA"))
    return frames


def v05_07_requiem_stage(_=None) -> list[Image.Image]:
    """R3 진혼가 연주 무대 (24F, ally_feet, persist=True, seamlessLoop=True): Rotating concert stage & soaring notes!"""
    frames = []
    for fi in range(N_FRAMES):
        theta = 2.0 * math.pi * fi / N_FRAMES
        b = new_buf()
        pulse = 0.5 + 0.5 * math.sin(theta)
        rx, ry = 31.0 + 1.5 * pulse, 12.8 + 0.6 * pulse
        _ellipse_fill(b, CX96, CY_GROUND, rx * 0.92, ry * 0.92, (244, 182, 62, 42))
        _draw_curved_staff_rings(b, CX96, CY_GROUND, rx, ry, theta, alpha_mul=0.90)
        # 4 rising seamless musical notes around the stage
        for k in range(4):
            p = ((fi / N_FRAMES) + k * 0.25) % 1.0
            a = theta + k * math.pi * 0.5
            nx = CX96 + math.cos(a) * 22.0
            ny = CY_GROUND + math.sin(a) * 8.0 - 4.0 - p * 26.0
            _draw_music_note_px(b, nx, ny, 0.80, WHITE, BD_G if k % 2 == 0 else BD_P, c_out=INK, double=(k % 2 == 1), alpha_mul=math.sin(p * math.pi))
        for k in range(4):
            a = -theta + k * math.pi * 0.5
            draw_pixel_sparkle(b, CX96 + math.cos(a) * 28, CY_GROUND + math.sin(a) * 11, 2 if k % 2 == 0 else 1, WHITE, BD_PL, alpha_mul=0.82)
        frames.append(Image.fromarray(b, "RGBA"))
    return frames


def v05_08_heroic_march_pillars(_=None) -> list[Image.Image]:
    """V 영웅 행진곡 빛기둥 (24F, ally_feet): Central golden spotlight pillar flanked by twin rose-gold choir beams!"""
    frames = []
    for fi in range(N_FRAMES):
        u = fi / (N_FRAMES - 1)
        b = new_buf()
        alpha = clamp01(1.0 - ease_in_quad(remap(u, 0.64, 1.0)))
        env = math.sin(min(1.0, u * 1.32) * math.pi) ** 0.65
        rx = lerp(12.0, 38.0, ease_out_cubic(min(1.0, u * 1.8)))
        _draw_curved_staff_rings(b, CX96, CY_GROUND, rx, rx * 0.38, u * 3.0, alpha_mul=alpha * 0.90)
        # Twin flanking rose-gold choir beams
        _draw_pillar_t2(b, CX96 - 24, CY_GROUND - 2, lerp(2.0, 6.5, env), 52.0, WHITE, BD_PL, BD_P, BD_PD, alpha_mul=alpha * env * 0.78, rib_phase=-fi * 2.0)
        _draw_pillar_t2(b, CX96 + 24, CY_GROUND - 2, lerp(2.0, 6.5, env), 52.0, WHITE, BD_PL, BD_P, BD_PD, alpha_mul=alpha * env * 0.78, rib_phase=-fi * 2.0)
        # Central golden seraphic spotlight pillar
        _draw_pillar_t2(b, CX96, CY_GROUND, lerp(5.0, 16.0, env), 64.0, WHITE, BD_W, BD_L, BD_P, alpha_mul=alpha * (0.45 + 0.55 * env), rib_phase=-fi * 2.6)
        # Ascending musical notes
        for k in range(3):
            p = (u * 1.3 + k / 3.0) % 1.0
            nx = CX96 + (-14 + k * 14) + math.sin(p * 6.0 + k) * 4
            ny = CY_GROUND - 8 - p * 48
            _draw_music_note_px(b, nx, ny, 0.85, WHITE, BD_G if k == 1 else BD_P, c_out=INK, double=(k == 1), alpha_mul=alpha * math.sin(p * math.pi))
        frames.append(Image.fromarray(b, "RGBA"))
    return frames


BARD_VFX_SPECS = [
    {"slug": "vfx_01_staccato_note", "ko": "스타카토 음표탄", "en": "Staccato Note Bolt", "skills": "1-1 스타카토",
     "fps": VFX_FPS, "res": VFX_RES, "pivot": [CX96, CY_MID], "layer": "over", "anchor": "projectile_to_target", "persist": False, "impactStartFrame": 8, "pixelArt": True,
     "desc": "1px 아웃라인 황금 8분음표(♪) 비행(F0~F7) + 오선지 하모닉 착탄(F8~F23)", "fn": v05_01_staccato_note},
    {"slug": "vfx_02_piercing_treble", "ko": "천상의 관통음", "en": "Heavenly Piercing Treble", "skills": "1-3 천상의 관통음",
     "fps": VFX_FPS, "res": VFX_RES, "pivot": [CX96, CY_MID], "layer": "over", "anchor": "projectile_to_target", "persist": False, "impactStartFrame": 8, "pixelArt": True,
     "desc": "1px 아웃라인 16분연음표(♫) 고음 관통파 비행(F0~F7) + 황금·장미 착탄(F8~F23)", "fn": v05_02_piercing_treble},
    {"slug": "vfx_03_solo_melody", "ko": "독주 치유 선율", "en": "Solo Healing Melody", "skills": "2 기본 독주 · 행진 · Q 수호천사",
     "fps": VFX_FPS, "res": VFX_RES, "pivot": [CX96, CY_GROUND], "layer": "over", "anchor": "ally_feet", "persist": False, "pixelArt": True,
     "desc": "아군 발밑 하프 오선지 위로 황금·장미빛 음표가 피어오르는 직접 치유 선율 (96px 24fps)", "fn": v05_03_solo_melody},
    {"slug": "vfx_04_choir_harmony", "ko": "합창 성가 파동", "en": "Choir Harmony Wave", "skills": "2 교체 합창 선율 · F 성가대",
     "fps": VFX_FPS, "res": VFX_RES, "pivot": [CX96, CY_GROUND], "layer": "ground", "anchor": "ally_feet", "persist": False, "pixelArt": True,
     "desc": "아군 발밑에서 넓게 퍼지는 3선 황금·장미빛 오선지 합창 회복 파동 (96px 24fps)", "fn": v05_04_choir_harmony},
    {"slug": "vfx_05_dissonance_burst", "ko": "불협화음 충격", "en": "Dissonance Shock", "skills": "3 기본 불협화음",
     "fps": VFX_FPS, "res": VFX_RES, "pivot": [CX96, CY_GROUND], "layer": "over", "anchor": "target_hitbox_closest", "persist": False, "pixelArt": True,
     "desc": "대상 최단점에 터지는 톱니 음파·장미빛 고무력화 불협화음 충격파 (96px 24fps)", "fn": v05_05_dissonance_burst},
    {"slug": "vfx_06_ensemble_sigil", "ko": "협연 지휘 문장", "en": "Ensemble Sigil", "skills": "R1 협연 지휘",
     "fps": VFX_FPS, "res": VFX_RES, "pivot": [CX96, CY_GROUND], "layer": "over", "anchor": "ally_feet", "persist": False, "pixelArt": True,
     "desc": "아군 발밑 위로 황금 지휘봉 궤적과 연음표 문장이 펼쳐지는 협연 버프 (96px 24fps)", "fn": v05_06_ensemble_sigil},
    {"slug": "vfx_07_requiem_stage", "ko": "진혼가 연주 무대", "en": "Requiem Stage Zone", "skills": "R3 영웅의 진혼가",
     "fps": VFX_FPS, "res": VFX_RES, "pivot": [CX96, CY_GROUND], "layer": "ground", "anchor": "ally_feet", "persist": True, "seamlessLoop": True, "pixelArt": True,
     "desc": "아군 발밑에서 24F 심리스 회전하며 음표가 떠오르는 진혼가 연주 무대 장판 (유지)", "fn": v05_07_requiem_stage},
    {"slug": "vfx_08_heroic_march_pillars", "ko": "영웅 행진곡 빛기둥", "en": "Heroic March Pillars", "skills": "V 영웅들의 행진곡",
     "fps": VFX_FPS, "res": VFX_RES, "pivot": [CX96, CY_GROUND], "layer": "over", "anchor": "ally_feet", "persist": False, "pixelArt": True,
     "desc": "필살기 영웅들의 행진곡. 아군 발밑 중앙 황금·양측 장미빛 3연 스포트라이트 성가 (96px 24fps)", "fn": v05_08_heroic_march_pillars},
]


# ==============================================================================
# 4. 07_dual_blade (쌍검 암살자 · 나이트블레이드 — Blackmoon Crescent & Butterflies)
# ==============================================================================

DB_W   = (250, 238, 255, 255)
DB_L   = (216, 160, 255, 255)
DB_M   = (156, 78, 242, 255)
DB_D   = (76, 26, 138, 255)
DB_C   = (128, 228, 255, 255)
DB_PL  = (166, 252, 136, 255)
DB_P   = (64, 194, 72, 255)
DB_PD  = (26, 98, 42, 255)


def _draw_outlined_kunai(buf: np.ndarray, tip_x: int, cy: int, length: int = 36, poison: bool = False):
    """Compact 36px 1px-outlined amethyst kunai or emerald-violet poison needle!"""
    sp = new_buf()
    tail_x = tip_x - length
    c_hi = DB_PL if poison else DB_W
    c_mid = DB_P if poison else DB_L
    c_sh = DB_PD if poison else DB_M
    for x in range(tail_x, tip_x + 1):
        u = (x - tail_x) / max(length, 1)
        if poison:
            # Slender poison needle + feathered dart fletching
            if u > 0.25:
                hw = max(0, int(round(2.4 * (1.0 - (u - 0.25) / 0.75))))
            else:
                hw = int(round(1.5 + 2.5 * (1.0 - u / 0.25)))
        else:
            # Classic shinobi kunai: diamond blade (u>0.36) + handle + ring pommel
            if u > 0.50:
                hw = max(0, int(round(4.0 * ((1.0 - u) / 0.50))))
            elif u > 0.34:
                hw = int(round(1.4 + 2.6 * ((u - 0.34) / 0.16)))
            elif u > 0.14:
                hw = 1
            else:
                hw = 3 if (0.04 < u < 0.13) else 2
        for dy in range(-hw, hw + 1):
            if not poison and u <= 0.13 and abs(dy) <= 1 and (0.04 < u < 0.11):
                continue  # Ring pommel hole
            col = c_hi if dy < 0 else (c_mid if dy == 0 else c_sh)
            if not poison and 0.14 <= u <= 0.34:
                col = GOLD if x % 2 == 0 else DB_D
            put(sp, x, cy + dy, col)
    sp = add_outline(sp, INK, alpha_thresh=40)
    _blit_buf(buf, sp, 1.0)


def v07_01_blackmoon_x(_=None) -> list[Image.Image]:
    """1-3 흑월 X자 절개 (24F): Razor amethyst-white double X-slash + fluttering butterflies!"""
    frames = []
    for fi in range(N_FRAMES):
        u = fi / (N_FRAMES - 1)
        b = new_buf()
        alpha = clamp01(1.0 - ease_in_quad(remap(u, 0.55, 1.0)))
        env = math.sin(min(1.0, u * 1.55) * math.pi)
        rx = lerp(8.0, 28.0, ease_out_cubic(min(1.0, u * 1.9)))
        draw_ring_px(b, CX96, CY_GROUND, rx, rx * 0.38, 1.5, [DB_W, DB_L, DB_M], phase=u * 3.0, gaps=4, alpha_mul=alpha * 0.8)
        _draw_diagonal_x_cut(b, CX96, CY_GROUND - 16, lerp(10.0, 28.0, ease_out_cubic(min(1.0, u * 2.0))), 3.4 * max(0.3, env), WHITE, DB_L, DB_M, tilt_deg=u * 6.0, alpha_mul=alpha)
        # Waning blackmoon crescent flash
        if env > 0.12:
            _draw_arc_slash(b, CX96, CY_GROUND - 16, 20 * env + 4, 16 * env + 3, -155, -15, 3.2 * env, WHITE, DB_W, DB_D, alpha_mul=alpha)
        for k in range(3):
            a = k * 2.09 + u * 2.5
            r = lerp(8.0, 26.0, ease_out_quad(u))
            _draw_butterfly_px(b, CX96 + math.cos(a) * r, CY_GROUND - 18 + math.sin(a) * r * 0.5 - u * 10, fi * 0.7 + k, DB_W, DB_L, DB_D, alpha_mul=alpha)
        frames.append(Image.fromarray(b, "RGBA"))
    return frames


def v07_02_kunai_throw(_=None) -> list[Image.Image]:
    """2 비수 투척술 (24F): Compact 36px 1px-outlined amethyst kunai (F0..F7) + compact X-cut pop (F8..F23)!"""
    def flight(b, fi, t):
        cy = CY_MID + int(round(math.sin(t * 2 * math.pi) * 1.0))
        tl = new_buf()
        draw_tapered_flare(tl, 33, cy, 180, 16, 2.2, [DB_W, DB_L, DB_M, DB_D], alpha_mul=1.0)
        tl = add_outline(tl, INK, alpha_thresh=40)
        _blit_buf(b, tl, 0.88)
        _draw_outlined_kunai(b, 67, cy, length=36, poison=False)
        draw_pixel_sparkle(b, 70, cy, 2 if fi % 2 == 0 else 1, WHITE, DB_L)

    def impact(b, fi, u):
        alpha = clamp01(1.0 - ease_in_quad(remap(u, 0.54, 1.0)))
        env = math.sin(min(1.0, u * 1.6) * math.pi)
        _draw_diagonal_x_cut(b, CX96, CY_MID, lerp(8.0, 20.0, ease_out_cubic(u)), 2.5 * max(0.25, env), WHITE, DB_L, DB_M, alpha_mul=alpha)
        draw_ring_px(b, CX96, CY_MID + 6, lerp(5.0, 18.0, ease_out_cubic(u)), lerp(3.0, 8.0, ease_out_cubic(u)), 1.3, [DB_W, DB_M], phase=u * 3.0, gaps=4, alpha_mul=alpha * 0.8)
        _draw_butterfly_px(b, CX96 + 12 * u, CY_MID - 8 - 10 * u, fi * 0.8, DB_W, DB_L, DB_D, alpha_mul=alpha)

    return _draw_projectile_wrapper(flight, impact)


def v07_03_shatter_rend(_=None) -> list[Image.Image]:
    """2 파쇄 연격 (24F): Brutal gold-amethyst fracture lines + tumbling obsidian-violet shards!"""
    frames = []
    for fi in range(N_FRAMES):
        u = fi / (N_FRAMES - 1)
        b = new_buf()
        alpha = clamp01(1.0 - ease_in_quad(remap(u, 0.58, 1.0)))
        prog = ease_out_cubic(min(1.0, u * 2.0))
        rx = lerp(9.0, 30.0, prog)
        draw_ring_px(b, CX96, CY_GROUND, rx, rx * 0.40, 1.7, [LEMON, GOLD, DB_M], phase=u * 2.0, gaps=4, alpha_mul=alpha * 0.88)
        _draw_diagonal_x_cut(b, CX96, CY_GROUND - 14, lerp(10.0, 26.0, prog), 3.4 * (1.0 - u * 0.5), WHITE, LEMON, DB_M, tilt_deg=15, alpha_mul=alpha)
        for k in range(6):
            a = k * 1.047 + 0.35
            r = lerp(5.0, 27.0, ease_out_quad(u))
            draw_pixel_shard(b, CX96 + math.cos(a) * r, CY_GROUND - 14 + math.sin(a) * r * 0.55 - u * 6,
                             k * 60 + u * 260, 3.6, 1.8, WHITE, LEMON if k % 2 == 0 else DB_L, DB_D, outline_col=INK, alpha_mul=alpha)
        frames.append(Image.fromarray(b, "RGBA"))
    return frames


def v07_04_shadow_counter(_=None) -> list[Image.Image]:
    """4 그림자 반전 카운터 (24F): Inverted cyan-amethyst blackmoon parry crescent + counter flash!"""
    frames = []
    for fi in range(N_FRAMES):
        u = fi / (N_FRAMES - 1)
        b = new_buf()
        alpha = clamp01(1.0 - ease_in_quad(remap(u, 0.56, 1.0)))
        env = math.sin(min(1.0, u * 1.5) * math.pi)
        draw_ring_px(b, CX96, CY_GROUND - 16, lerp(8.0, 26.0, ease_out_cubic(u)), lerp(8.0, 26.0, ease_out_cubic(u)), 1.6, [WHITE, DB_C, DB_M], phase=-u * 4.0, gaps=4, alpha_mul=alpha * 0.85)
        if env > 0.08:
            _draw_arc_slash(b, CX96, CY_GROUND - 16, 22 * env + 4, 22 * env + 4, -120, 45, 3.6 * env, WHITE, DB_C, DB_M, alpha_mul=alpha)
        _draw_diagonal_x_cut(b, CX96, CY_GROUND - 16, lerp(10.0, 25.0, ease_out_cubic(u)), 2.8 * max(0.3, env), WHITE, DB_C, DB_L, alpha_mul=alpha)
        frames.append(Image.fromarray(b, "RGBA"))
    return frames


def v07_05_smoke_ward(_=None) -> list[Image.Image]:
    """3 연막 수호 · 4 밤의 장막 (24F, ally_feet): Translucent shadow-plum veil + 4 orbiting pixel amethyst butterflies!"""
    frames = []
    for fi in range(N_FRAMES):
        u = fi / (N_FRAMES - 1)
        b = new_buf()
        alpha = clamp01(min(1.0, (fi + 1) / 2.5) * (1.0 - ease_in_quad(remap(u, 0.68, 1.0))))
        r_grow = ease_out_cubic(min(1.0, u * 2.0))
        rx, ry = lerp(11.0, 25.0, r_grow), lerp(13.0, 26.0, r_grow)
        draw_ring_px(b, CX96, CY_GROUND, rx * 1.08, rx * 0.38, 1.5, [DB_W, DB_L, DB_M], phase=u * 2.4, gaps=4, alpha_mul=alpha * 0.85)
        _ellipse_fill(b, CX96, 48, rx * 0.92, ry * 0.92, with_alpha((76, 26, 138, 62), alpha))
        draw_ring_px(b, CX96, 48, rx, ry, 1.6, [DB_W, DB_L, DB_M], phase=-u * 2.0, gaps=0, alpha_mul=alpha * 0.88)
        for k in range(4):
            a = u * math.pi * 2.0 + k * math.pi * 0.5
            bx = CX96 + math.cos(a) * (rx + 4)
            by = 48 + math.sin(a) * 11 - math.sin(u * math.pi) * 4
            _draw_butterfly_px(b, bx, by, fi * 0.75 + k * 1.2, WHITE, DB_L, DB_M, alpha_mul=alpha)
        frames.append(Image.fromarray(b, "RGBA"))
    return frames


def v07_06_poison_needle(_=None) -> list[Image.Image]:
    """F 유도 독침 투사체 (24F): Compact 36px 1px-outlined venom needle (F0..F7) + compact toxic pop (F8..F23)!"""
    def flight(b, fi, t):
        cy = CY_MID + int(round(math.sin(t * 2 * math.pi) * 1.5))
        tl = new_buf()
        draw_tapered_flare(tl, 33, cy, 180, 15, 2.0, [DB_PL, DB_P, DB_M], alpha_mul=1.0)
        tl = add_outline(tl, INK, alpha_thresh=40)
        _blit_buf(b, tl, 0.88)
        _draw_outlined_kunai(b, 67, cy, length=36, poison=True)
        draw_pixel_sparkle(b, 42 + (fi % 4) * 4, cy - 4, 1, DB_PL, DB_P)

    def impact(b, fi, u):
        alpha = clamp01(1.0 - ease_in_quad(remap(u, 0.54, 1.0)))
        rx = lerp(6.0, 20.0, ease_out_cubic(u))
        draw_ring_px(b, CX96, CY_MID + 5, rx, rx * 0.44, 1.5, [DB_PL, DB_P, DB_M], phase=u * 3.0, gaps=4, alpha_mul=alpha)
        _draw_diagonal_x_cut(b, CX96, CY_MID, lerp(6.0, 16.0, ease_out_cubic(u)), 2.2 * (1.0 - u * 0.5), WHITE, DB_PL, DB_P, alpha_mul=alpha)
        for k in range(5):
            a = k * 1.25 + 0.5
            r = lerp(4.0, 18.0, ease_out_quad(u))
            draw_disc(b, CX96 + math.cos(a) * r, CY_MID + math.sin(a) * r * 0.5, 1.6 * (1.0 - u * 0.5), with_alpha(DB_PL if k % 2 == 0 else DB_P, alpha))

    return _draw_projectile_wrapper(flight, impact)


def v07_07_execution_mark(_=None) -> list[Image.Image]:
    """R1 종언의 처형 십자 (24F): Huge blackmoon execution X-cleave + scattering amethyst butterflies!"""
    frames = []
    for fi in range(N_FRAMES):
        u = fi / (N_FRAMES - 1)
        b = new_buf()
        alpha = clamp01(1.0 - ease_in_quad(remap(u, 0.58, 1.0)))
        env = math.sin(min(1.0, u * 1.45) * math.pi)
        rx = lerp(10.0, 34.0, ease_out_cubic(min(1.0, u * 1.8)))
        draw_ring_px(b, CX96, CY_GROUND, rx, rx * 0.38, 1.7, [WHITE, DB_L, DB_M, DB_D], phase=u * 3.0, alpha_mul=alpha * 0.88)
        _draw_diagonal_x_cut(b, CX96, CY_GROUND - 18, lerp(12.0, 35.0, ease_out_cubic(min(1.0, u * 2.0))), 4.2 * max(0.3, env), WHITE, DB_W, DB_M, alpha_mul=alpha)
        if env > 0.12:
            _draw_arc_slash(b, CX96, CY_GROUND - 18, 25 * env + 4, 21 * env + 4, -170, 15, 3.5 * env, WHITE, DB_L, DB_D, alpha_mul=alpha)
        for k in range(5):
            a = k * 1.256 + u * 2.0
            r = lerp(8.0, 30.0, ease_out_quad(u))
            _draw_butterfly_px(b, CX96 + math.cos(a) * r, CY_GROUND - 18 + math.sin(a) * r * 0.45 - u * 12, fi * 0.8 + k, WHITE, DB_L, DB_M, alpha_mul=alpha)
        frames.append(Image.fromarray(b, "RGBA"))
    return frames


def v07_08_seal_rune(_=None) -> list[Image.Image]:
    """R3 기폭 봉인 인장 (24F, persist=True, seamlessLoop=True): Dark-violet shinobi diamond detonation seal!"""
    frames = []
    for fi in range(N_FRAMES):
        theta = 2.0 * math.pi * fi / N_FRAMES
        b = new_buf()
        pulse = 0.5 + 0.5 * math.sin(theta)
        rx, ry = 29.0 + 1.5 * pulse, 12.0 + 0.6 * pulse
        _ellipse_fill(b, CX96, CY_GROUND, rx * 0.88, ry * 0.88, (76, 26, 138, 66))
        draw_ring_px(b, CX96, CY_GROUND, rx, ry, 1.6, [DB_W, DB_L, DB_M], phase=theta, gaps=4, alpha_mul=0.90)
        # Rotating inscribed diamond seal rune
        pts = [(CX96 + rx * 0.72 * math.cos(theta * 0.5 + k * math.pi * 0.5),
                CY_GROUND + ry * 0.72 * math.sin(theta * 0.5 + k * math.pi * 0.5)) for k in range(4)]
        for k in range(4):
            _line_px(b, pts[k][0], pts[k][1], pts[(k + 1) % 4][0], pts[(k + 1) % 4][1], with_alpha(WHITE if k % 2 == 0 else DB_L, 0.88), 1)
        # Central pulsing X detonation mark
        _draw_diagonal_x_cut(b, CX96, CY_GROUND, 9.0 + 2.5 * pulse, 1.8, WHITE, DB_L, DB_M, alpha_mul=0.88)
        for k in range(3):
            p = ((fi / N_FRAMES) + k / 3.0) % 1.0
            a = k * 2.094 - theta
            _draw_butterfly_px(b, CX96 + math.cos(a) * 20, CY_GROUND - 4 - p * 22, fi * 0.65 + k, DB_W, DB_L, DB_D, alpha_mul=math.sin(p * math.pi))
        frames.append(Image.fromarray(b, "RGBA"))
    return frames


def v07_09_eternal_demise(_=None) -> list[Image.Image]:
    """V 영겁의 절명 대참격 (24F): Multi-angle shadow X-slashes + colossal blackmoon violet pillar!"""
    frames = []
    for fi in range(N_FRAMES):
        u = fi / (N_FRAMES - 1)
        b = new_buf()
        alpha = clamp01(1.0 - ease_in_quad(remap(u, 0.64, 1.0)))
        env = math.sin(min(1.0, u * 1.32) * math.pi) ** 0.65
        rx = lerp(12.0, 38.0, ease_out_cubic(min(1.0, u * 1.8)))
        draw_ring_px(b, CX96, CY_GROUND, rx, rx * 0.38, 1.7, [WHITE, DB_L, DB_M, DB_D], phase=u * 3.5, alpha_mul=alpha * 0.90)
        _draw_pillar_t2(b, CX96, CY_GROUND, lerp(5.0, 19.0, env), 64.0, WHITE, DB_W, DB_M, DB_D, alpha_mul=alpha * (0.45 + 0.55 * env), rib_phase=fi * 2.8)
        if env > 0.10:
            _draw_diagonal_x_cut(b, CX96, CY_GROUND - 22, 34 * env + 6, 4.2 * env, WHITE, DB_L, DB_M, tilt_deg=u * 18.0, alpha_mul=alpha)
            _draw_arc_slash(b, CX96, CY_GROUND - 24, 28 * env + 4, 16 * env + 3, -165, -15, 3.4 * env, WHITE, DB_W, DB_M, alpha_mul=alpha)
        for k in range(5):
            p = (u * 1.4 + k / 5.0) % 1.0
            _draw_butterfly_px(b, CX96 + math.cos(k * 1.25 + u * 3.0) * (12 + 18 * p), CY_GROUND - 8 - p * 48, fi * 0.8 + k, WHITE, DB_L, DB_M, alpha_mul=alpha * math.sin(p * math.pi))
        frames.append(Image.fromarray(b, "RGBA"))
    return frames


DUAL_VFX_SPECS = [
    {"slug": "vfx_01_blackmoon_x", "ko": "흑월 X자 절개", "en": "Blackmoon Cross Rip", "skills": "1-3 흑월 절개 · 2 절개 연격 · 3 순간 절개",
     "fps": VFX_FPS, "res": VFX_RES, "pivot": [CX96, CY_GROUND], "layer": "over", "anchor": "target_hitbox_closest", "persist": False, "pixelArt": True,
     "desc": "대상 최단점에 새겨지는 흑월 초승달·자수정 X자 절개와 나비 잔광 (96px 24fps)", "fn": v07_01_blackmoon_x},
    {"slug": "vfx_02_kunai_throw", "ko": "자수정 비수 투사체", "en": "Amethyst Kunai Throw", "skills": "2 비수 투척술 · 3 급소 투척",
     "fps": VFX_FPS, "res": VFX_RES, "pivot": [CX96, CY_MID], "layer": "over", "anchor": "projectile_to_target", "persist": False, "impactStartFrame": 8, "pixelArt": True,
     "desc": "1px 아웃라인 소형 자수정 비수(36px) 비행(F0~F7) + 간결한 X자 절개 착탄(F8~F23)", "fn": v07_02_kunai_throw},
    {"slug": "vfx_03_shatter_rend", "ko": "파쇄 무력화 균열", "en": "Shatter Rend Burst", "skills": "2 파쇄 연격 · 4 힘줄 절단",
     "fps": VFX_FPS, "res": VFX_RES, "pivot": [CX96, CY_GROUND], "layer": "over", "anchor": "target_hitbox_closest", "persist": False, "pixelArt": True,
     "desc": "대상 최단점에 황금·자수정 파쇄 균열과 비산 조각이 터지는 무력화 폭발 (96px 24fps)", "fn": v07_03_shatter_rend},
    {"slug": "vfx_04_shadow_counter", "ko": "그림자 반전 카운터", "en": "Shadow Reversal Counter", "skills": "4 그림자 반전",
     "fps": VFX_FPS, "res": VFX_RES, "pivot": [CX96, CY_GROUND], "layer": "over", "anchor": "target_hitbox_closest", "persist": False, "pixelArt": True,
     "desc": "청백·자수정 역초승달 패링 궤적과 카운터 X섬광 (96px 24fps)", "fn": v07_04_shadow_counter},
    {"slug": "vfx_05_smoke_ward", "ko": "연막·밤의 장막", "en": "Shadow Veil Ward", "skills": "3 연막 수호 · 4 밤의 장막",
     "fps": VFX_FPS, "res": VFX_RES, "pivot": [CX96, CY_GROUND], "layer": "over", "anchor": "ally_feet", "persist": False, "pixelArt": True,
     "desc": "아군 발밑에 펼쳐지는 보라 그림자 장막과 날갯짓하는 자수정 나비 4마리 (96px 24fps)", "fn": v07_05_smoke_ward},
    {"slug": "vfx_06_poison_needle", "ko": "유도 독침 투사체", "en": "Homing Poison Needle", "skills": "F 유도 독침",
     "fps": VFX_FPS, "res": VFX_RES, "pivot": [CX96, CY_MID], "layer": "over", "anchor": "projectile_to_target", "persist": False, "impactStartFrame": 8, "pixelArt": True,
     "desc": "1px 아웃라인 에메랄드 독침(36px) 비행(F0~F7) + 독성 표식 착탄(F8~F23)", "fn": v07_06_poison_needle},
    {"slug": "vfx_07_execution_mark", "ko": "종언의 처형 십자", "en": "Execution Cross Burst", "skills": "R1 종언의 일격 · R2 흑월 종결",
     "fps": VFX_FPS, "res": VFX_RES, "pivot": [CX96, CY_GROUND], "layer": "over", "anchor": "target_hitbox_closest", "persist": False, "pixelArt": True,
     "desc": "대상 최단점을 가르는 초대형 흑월 처형 X자 참격과 자수정 나비 떼 (96px 24fps)", "fn": v07_07_execution_mark},
    {"slug": "vfx_08_seal_rune", "ko": "기폭 봉인 인장", "en": "Detonation Seal Rune", "skills": "R3 기폭 봉인",
     "fps": VFX_FPS, "res": VFX_RES, "pivot": [CX96, CY_GROUND], "layer": "ground", "anchor": "target_hitbox_closest", "persist": True, "seamlessLoop": True, "pixelArt": True,
     "desc": "대상 최단점 지면에 24F 심리스 회전하는 인술 마름모 기폭 봉인 장판 (유지)", "fn": v07_08_seal_rune},
    {"slug": "vfx_09_eternal_demise", "ko": "영겁의 절명 대참격", "en": "Eternal Demise Cataclysm", "skills": "V 영겁의 절명",
     "fps": VFX_FPS, "res": VFX_RES, "pivot": [CX96, CY_GROUND], "layer": "over", "anchor": "target_hitbox_closest", "persist": False, "pixelArt": True,
     "desc": "필살기 영겁의 절명. 자수정 흑월 수직 기둥과 교차 대참격 폭발 (96px 24fps)", "fn": v07_09_eternal_demise},
]


# ==============================================================================
# 5. 09_forest_archer (숲의 궁수 · 스피릿 레인저 — Zephyr Wind & Feathered Arrows)
# ==============================================================================

AR_W   = (234, 255, 226, 255)
AR_L   = (156, 244, 146, 255)
AR_M   = (66, 202, 96, 255)
AR_D   = (28, 118, 52, 255)
AR_WW  = (232, 255, 252, 255)
AR_WL  = (136, 238, 224, 255)
AR_WND = (54, 194, 182, 255)
AR_WD  = (142, 92, 54, 255)
AR_WDD = (82, 48, 28, 255)
AR_PNK = (255, 174, 204, 255)


def _draw_outlined_arrow(buf: np.ndarray, tip_x: int, cy: int, length: int = 38, style: str = "wind"):
    """Compact 36-40px 1px-outlined feathered spirit arrow (wind / gold / spirit)."""
    sp = new_buf()
    tail_x = tip_x - length
    if style == "gold":
        c_tip, c_shf, c_fletch = WHITE, LEMON, GOLD
    elif style == "spirit":
        c_tip, c_shf, c_fletch = WHITE, AR_WW, AR_WL
    else:
        c_tip, c_shf, c_fletch = WHITE, AR_WD, AR_L
    # Wooden/energy shaft (2px thick solid core)
    for x in range(tail_x + 4, tip_x - 6):
        put(sp, x, cy, c_shf)
        put(sp, x, cy + 1, AR_WDD if style == "wind" else (GOLD_D if style == "gold" else AR_WND))
    # Sharp arrowhead (zero gaps!)
    for k in range(8):
        x = tip_x - 7 + k
        hw = max(0, int(round(3.4 * (1.0 - k / 7.5))))
        for dy in range(-hw, hw + 1):
            put(sp, x, cy + dy, c_tip if dy <= 0 else (LEMON if style == "gold" else AR_L))
    # Feathered fletching at rear
    for k in range(9):
        x = tail_x + k
        hw = int(round(3.6 - k * 0.28))
        for dy in range(-hw, hw + 1):
            if abs(dy) <= 1 and k < 2:
                continue
            put(sp, x, cy + dy, c_fletch if dy <= 0 else (AMBER if style == "gold" else AR_M))
    sp = add_outline(sp, INK, alpha_thresh=40)
    _blit_buf(buf, sp, 1.0)


def _draw_wind_vortex(buf: np.ndarray, cx: float, cy: float, r: float, phase: float, c_hi, c_mid, c_edge, alpha_mul: float = 1.0):
    """09_forest_archer signature: Clean 3-arm pixel zephyr wind-knot spiral!"""
    if r < 3.0 or alpha_mul <= 0.04:
        return
    for arm in range(3):
        base = phase + arm * (2 * math.pi / 3.0)
        steps = 26
        for k in range(steps):
            s = k / (steps - 1)
            ang = base + s * 2.8
            rad = r * (0.18 + 0.82 * s)
            px = cx + math.cos(ang) * rad
            py = cy + math.sin(ang) * rad * 0.48 - s * 10.0
            col = c_hi if s < 0.35 else (c_mid if s < 0.72 else c_edge)
            put(buf, int(round(px)), int(round(py)), with_alpha(col, alpha_mul * (1.0 - s * 0.35)))
            put(buf, int(round(px + 1)), int(round(py)), with_alpha(c_mid, alpha_mul * 0.65))


def v09_01_wind_arrow(_=None) -> list[Image.Image]:
    """1-1 바람 화살 (24F): Compact 38px 1px-outlined emerald arrow (F0..F7) + crisp wind-leaf pop (F8..F23)!"""
    def flight(b, fi, t):
        cy = CY_MID + int(round(math.sin(t * 2 * math.pi) * 1.0))
        # Spiraling zephyr wind slipstream around shaft
        for x in range(20, 62, 2):
            sy = cy + math.sin(x * 0.25 - t * 2 * math.pi) * 4.2
            put(b, x, int(round(sy)), with_alpha(AR_WW if x > 42 else AR_WL, 0.80))
        _draw_outlined_arrow(b, 68, cy, length=38, style="wind")
        draw_pixel_sparkle(b, 70, cy, 2 if fi % 2 == 0 else 1, WHITE, AR_L)

    def impact(b, fi, u):
        alpha = clamp01(1.0 - ease_in_quad(remap(u, 0.54, 1.0)))
        rx = lerp(6.0, 20.0, ease_out_cubic(u))
        draw_ring_px(b, CX96, CY_MID + 4, rx, rx * 0.44, 1.5, [AR_WW, AR_L, AR_M], phase=u * 3.0, gaps=4, alpha_mul=alpha)
        for k in range(4):
            a = k * 1.57 + u * 2.5
            r = lerp(4.0, 18.0, ease_out_quad(u))
            _draw_leaf_px(b, CX96 + math.cos(a) * r, CY_MID + math.sin(a) * r * 0.5, math.degrees(a), 3.4, 1.6, AR_W, AR_L, AR_D, alpha_mul=alpha)

    return _draw_projectile_wrapper(flight, impact)


def v09_02_hawkeye_pierce(_=None) -> list[Image.Image]:
    """1-3 매의 눈 직선 관통 (24F): Sleek 1px-outlined Golden Falcon-Wing Hawkeye Arrow (F0..F7) + falcon pierce burst (F8..F23)!"""
    def flight(b, fi, t):
        cy = CY_MID
        # Sleek horizontal sonic wind-shear slipstreams flanking the falcon arrow (no bulky donut!)
        for oy, col in [(-6, AR_WW), (6, AR_L)]:
            sx = 50 - (fi % 4) * 3
            _line_px(b, sx - 16, cy + oy, sx, cy + oy * 0.72, with_alpha(col, 0.78), 1)

        # Sculpted 44px 1px-outlined Golden Falcon-Wing Hawkeye Arrow!
        sp = new_buf()
        # 1) Slender gleaming golden-white arrow shaft (x: 27..55)
        for x in range(27, 56):
            u = (x - 27) / 28.0
            put(sp, x, cy, WHITE if u > 0.45 else LEMON)
            put(sp, x, cy + 1, GOLD if u > 0.25 else AMBER)
        # 2) Sweeping notched golden-emerald tail fletching (x: 25..34)
        for k in range(10):
            x = 25 + k
            hw = int(round(4.0 - k * 0.30))
            for dy in range(-hw, hw + 1):
                if abs(dy) <= 1 and k < 2:
                    continue
                put(sp, x, cy + dy, WHITE if (abs(dy) == hw and k > 3) else (LEMON if dy <= 0 else AR_L))
        # 3) Swept-back Falcon-Wing wind-crest collar behind broadhead (x: 47..56, ±6px — razor aerodynamic silhouette!)
        for side in (-1, 1):
            for k in range(1, 7):
                wx = 56 - int(round(k * 1.45))
                wy = cy + side * k
                put(sp, wx, wy, WHITE if k <= 2 else (AR_WW if k <= 4 else AR_WL))
                put(sp, wx - 1, wy, LEMON if k <= 3 else AR_L)
                if k <= 4:
                    put(sp, wx + 1, wy, GOLD)
        # 4) Razor-sharp Golden Falcon-Beak Broadhead (x: 55..70, 16px long!)
        head_prof = [(55, 2), (56, 3), (57, 3), (58, 3), (59, 3), (60, 2), (61, 2), (62, 2), (63, 2), (64, 1), (65, 1), (66, 1), (67, 1), (68, 0), (69, 0), (70, 0)]
        for hx, hh in head_prof:
            put(sp, hx, cy, WHITE)
            for d in range(1, hh + 1):
                put(sp, hx, cy - d, WHITE if (d == 1 and hx >= 61) else (LEMON if d <= 2 else GOLD))
                put(sp, hx, cy + d, LEMON if (d == 1 and hx >= 62) else (GOLD if d <= 2 else AMBER))
        sp = add_outline(sp, INK, alpha_thresh=40)
        _blit_buf(b, sp, 1.0)
        # Sparkling golden-emerald tip & wing glints
        draw_pixel_sparkle(b, 72, cy, 2 if fi % 2 == 0 else 1, WHITE, LEMON)
        draw_pixel_sparkle(b, 42 - (fi % 3) * 3, cy - 5, 1, WHITE, AR_WW)

    def impact(b, fi, u):
        alpha = clamp01(1.0 - ease_in_quad(remap(u, 0.56, 1.0)))
        rx = lerp(7.0, 25.0, ease_out_cubic(u))
        draw_ring_px(b, CX96, CY_MID + 4, rx, rx * 0.44, 1.5, [WHITE, LEMON, GOLD, AR_L], phase=-u * 3.2, alpha_mul=alpha)
        draw_tapered_flare(b, CX96 - 14, CY_MID, 0, 34 * (0.4 + 0.6 * u), 3.0 * (1.0 - u * 0.55), [WHITE, LEMON, GOLD], alpha_mul=alpha)
        # Crisp golden Hawkeye cross-reticle burst + scattering emerald wind feathers!
        env = math.sin(min(1.0, u * 1.6) * math.pi)
        if env > 0.08:
            for ang in (45, 135, 225, 315):
                draw_tapered_flare(b, CX96, CY_MID, ang, 15 * env + 3, 2.0 * env, [WHITE, AR_WW, AR_L], alpha_mul=alpha)
        for k in range(4):
            a = k * 1.57 + u * 2.2
            r_f = lerp(6.0, 20.0, ease_out_quad(u))
            _draw_leaf_px(b, CX96 + math.cos(a) * r_f, CY_MID + math.sin(a) * r_f * 0.55, math.degrees(a), 3.4, 1.5, WHITE, LEMON if k % 2 == 0 else AR_L, GOLD, alpha_mul=alpha)

    return _draw_projectile_wrapper(flight, impact)


def v09_03_split_fan(_=None) -> list[Image.Image]:
    """2 갈래시 3갈래 확산 (24F): 3 diverging emerald-gold arrow streaks slicing through target + wind shock!"""
    frames = []
    for fi in range(N_FRAMES):
        u = fi / (N_FRAMES - 1)
        b = new_buf()
        alpha = clamp01(1.0 - ease_in_quad(remap(u, 0.56, 1.0)))
        rx = lerp(9.0, 31.0, ease_out_cubic(min(1.0, u * 1.8)))
        draw_ring_px(b, CX96, CY_GROUND, rx, rx * 0.40, 1.5, [AR_W, AR_L, AR_M], phase=u * 2.5, gaps=4, alpha_mul=alpha * 0.85)
        for idx, ang in enumerate((-28.0, 0.0, 28.0)):
            rad = math.radians(ang)
            dist = lerp(4.0, 26.0, ease_out_cubic(u))
            sx = CX96 - 14 + math.cos(rad) * dist
            sy = CY_GROUND - 14 + math.sin(rad) * dist * 0.7
            draw_tapered_flare(b, sx, sy, ang + 180, max(6.0, 22.0 * (1.0 - u * 0.45)), 2.5 * (1.0 - u * 0.4), [WHITE, AR_W if idx != 1 else LEMON, AR_L, AR_M], alpha_mul=alpha)
            draw_pixel_sparkle(b, sx, sy, 2 if idx == 1 else 1, WHITE, AR_L, alpha_mul=alpha)
        frames.append(Image.fromarray(b, "RGBA"))
    return frames


def v09_04_wind_knot(_=None) -> list[Image.Image]:
    """2 바람매듭 소용돌이 (24F): Swirling aqua-emerald zephyr cyclone + orbiting leaves!"""
    frames = []
    for fi in range(N_FRAMES):
        u = fi / (N_FRAMES - 1)
        b = new_buf()
        alpha = clamp01(1.0 - ease_in_quad(remap(u, 0.60, 1.0)))
        r = lerp(9.0, 30.0, ease_out_cubic(min(1.0, u * 1.75)))
        draw_ring_px(b, CX96, CY_GROUND, r, r * 0.40, 1.5, [AR_WW, AR_WL, AR_WND], phase=u * 4.0, gaps=3, alpha_mul=alpha * 0.88)
        _draw_wind_vortex(b, CX96, CY_GROUND - 8, r * 0.92, u * 5.2, WHITE, AR_WW, AR_WND, alpha_mul=alpha)
        for k in range(5):
            a = k * 1.256 + u * 4.2
            rr = lerp(8.0, 25.0, ease_out_quad(u))
            _draw_leaf_px(b, CX96 + math.cos(a) * rr, CY_GROUND - 10 + math.sin(a) * rr * 0.4 - u * 16,
                          math.degrees(a) + 40, 3.6, 1.7, AR_W, AR_L, AR_D, alpha_mul=alpha)
        frames.append(Image.fromarray(b, "RGBA"))
    return frames


def v09_05_homing_spirit(_=None) -> list[Image.Image]:
    """3 유도 정령시 3연발 (24F): Compact tiny launch (F0) smoothly growing & fanning out into 3 spirit arrows (F1..F7) + triple wind pop (F8..F23)!"""
    def flight(b, fi, t):
        grow = ease_out_cubic(min(1.0, fi / 4.5))  # 0.0 at F0 -> 1.0 by F5 (smooth scale-in!)
        cur_len = int(round(lerp(11.0, 26.0, grow)))
        spread_y = lerp(3.0, 8.2, grow)
        spread_x = lerp(2.0, 6.0, grow)
        # Keep tail forward near launch (F0..F2) so arrows emerge cleanly from bow tip without covering the archer!
        base_tip = int(round(lerp(56.0, 66.0, grow)))
        for idx, (sx_m, sy_m) in enumerate([(-1.0, -1.0), (0.0, 0.0), (-0.85, 1.0)]):
            ox = int(round(sx_m * spread_x))
            oy = int(round(sy_m * spread_y))
            weave = int(round(math.sin(t * 2.0 * math.pi + idx * 2.1) * lerp(0.5, 2.0, grow)))
            wy = CY_MID + oy + weave
            tip_x = base_tip + ox
            if cur_len >= 16:
                tl = new_buf()
                tl_len = int(round(lerp(5.0, 11.0, grow)))
                draw_tapered_flare(tl, tip_x - cur_len + 3, wy, 180, tl_len, lerp(1.1, 1.6, grow), [AR_WW, AR_WL, AR_L], alpha_mul=1.0)
                tl = add_outline(tl, INK, alpha_thresh=40)
                _blit_buf(b, tl, 0.78)
            _draw_outlined_arrow(b, tip_x, wy, length=cur_len, style="spirit")
        if fi <= 2:
            draw_pixel_sparkle(b, base_tip + 2, CY_MID, 2, WHITE, AR_WW, alpha_mul=1.0 - fi * 0.25)

    def impact(b, fi, u):
        alpha = clamp01(1.0 - ease_in_quad(remap(u, 0.55, 1.0)))
        for idx, (ox, oy) in enumerate([(-8, -6), (4, 0), (-4, 7)]):
            r = lerp(4.0, 14.0, ease_out_cubic(u))
            draw_ring_px(b, CX96 + ox, CY_MID + oy, r, r * 0.48, 1.3, [WHITE, AR_WW, AR_L], phase=u * 3.0 + idx, gaps=3, alpha_mul=alpha * 0.85)
            draw_pixel_sparkle(b, CX96 + ox, CY_MID + oy, 2 if idx == 1 else 1, WHITE, AR_WL, alpha_mul=alpha)

    return _draw_projectile_wrapper(flight, impact)


def v09_06_root_stake(_=None) -> list[Image.Image]:
    """3 뿌리 쐐기 말뚝 (24F): 1px-outlined wooden-gold stake arrow slamming into ground + erupting root tendrils!"""
    frames = []
    for fi in range(N_FRAMES):
        u = fi / (N_FRAMES - 1)
        b = new_buf()
        alpha = clamp01(1.0 - ease_in_quad(remap(u, 0.64, 1.0)))
        drop = ease_out_cubic(min(1.0, u * 3.2))
        stake_y = lerp(CY_GROUND - 34, CY_GROUND, drop)
        # Ground root ring erupting upon impact
        if u > 0.14:
            ru = remap(u, 0.14, 1.0)
            rx = lerp(8.0, 30.0, ease_out_cubic(min(1.0, ru * 2.0)))
            draw_ring_px(b, CX96, CY_GROUND, rx, rx * 0.38, 1.6, [LEMON, AR_L, AR_D], alpha_mul=alpha * 0.88)
            for k in range(5):
                a = math.radians(-155 + k * 78)
                _line_px(b, CX96, CY_GROUND, CX96 + math.cos(a) * rx * 0.88, CY_GROUND + math.sin(a) * rx * 0.35, with_alpha(AR_WD, alpha), thick=2)
                _line_px(b, CX96, CY_GROUND, CX96 + math.cos(a) * rx * 0.80, CY_GROUND + math.sin(a) * rx * 0.30, with_alpha(AR_L, alpha), thick=1)
        # 1px-outlined vertical root-stake arrow
        sp = new_buf()
        top_y = int(round(stake_y - 32))
        bot_y = int(round(stake_y))
        for y in range(max(2, top_y), min(S96 - 2, bot_y + 1)):
            v = (y - top_y) / max(bot_y - top_y, 1)
            hw = 4 if v < 0.22 else (2 if v < 0.78 else max(0, int(round(3.5 * (1.0 - v) / 0.22))))
            for dx in range(-hw, hw + 1):
                col = LEMON if (v < 0.22 and dx <= 0) else (AR_L if v < 0.22 else (AR_WD if dx <= 0 else AR_WDD))
                put(sp, CX96 + dx, y, col)
        sp = add_outline(sp, INK, alpha_thresh=40)
        _blit_buf(b, sp, alpha)
        frames.append(Image.fromarray(b, "RGBA"))
    return frames


def v09_07_twin_star_arrow(_=None) -> list[Image.Image]:
    """R1 쌍성 합류 관통 (24F): Dual emerald & gold star-arrows crossing in a luminous X-confluence!"""
    frames = []
    for fi in range(N_FRAMES):
        u = fi / (N_FRAMES - 1)
        b = new_buf()
        alpha = clamp01(1.0 - ease_in_quad(remap(u, 0.58, 1.0)))
        rx = lerp(9.0, 32.0, ease_out_cubic(min(1.0, u * 1.8)))
        draw_ring_px(b, CX96, CY_GROUND, rx, rx * 0.40, 1.6, [WHITE, LEMON, AR_L], phase=u * 3.0, alpha_mul=alpha * 0.88)
        env = math.sin(min(1.0, u * 1.45) * math.pi)
        # Converging Twin-Star X flares (Gold + Emerald)
        draw_tapered_flare(b, CX96, CY_GROUND - 16, 32, 30 * (0.3 + 0.7 * env), 3.4 * max(0.3, env), [WHITE, LEMON, GOLD], alpha_mul=alpha)
        draw_tapered_flare(b, CX96, CY_GROUND - 16, 212, 30 * (0.3 + 0.7 * env), 3.4 * max(0.3, env), [WHITE, LEMON, GOLD], alpha_mul=alpha)
        draw_tapered_flare(b, CX96, CY_GROUND - 16, 148, 30 * (0.3 + 0.7 * env), 3.4 * max(0.3, env), [WHITE, AR_WW, AR_M], alpha_mul=alpha)
        draw_tapered_flare(b, CX96, CY_GROUND - 16, 328, 30 * (0.3 + 0.7 * env), 3.4 * max(0.3, env), [WHITE, AR_WW, AR_M], alpha_mul=alpha)
        draw_disc(b, CX96, CY_GROUND - 16, 4.5 * max(0.3, env), with_alpha(WHITE, alpha))
        frames.append(Image.fromarray(b, "RGBA"))
    return frames


def v09_08_season_field(_=None) -> list[Image.Image]:
    """R3 사계 꽃바람 영역 (24F, ally_feet, persist=True, seamlessLoop=True): Gentle wind spiral + 4 seasonal leaves!"""
    frames = []
    seasons = [(AR_PNK, (224, 92, 142, 255)), (AR_L, AR_M), (LEMON, AMBER), (AR_WW, AR_WND)]
    for fi in range(N_FRAMES):
        theta = 2.0 * math.pi * fi / N_FRAMES
        b = new_buf()
        pulse = 0.5 + 0.5 * math.sin(theta)
        rx, ry = 31.0 + 1.5 * pulse, 12.6 + 0.6 * pulse
        _ellipse_fill(b, CX96, CY_GROUND, rx * 0.9, ry * 0.9, (136, 238, 224, 38))
        draw_ring_px(b, CX96, CY_GROUND, rx, ry, 1.5, [AR_WW, AR_L, AR_WND], phase=theta, gaps=4, alpha_mul=0.88)
        _draw_wind_vortex(b, CX96, CY_GROUND, rx * 0.76, theta, WHITE, AR_WW, AR_L, alpha_mul=0.72)
        for k in range(4):
            a = theta + k * math.pi * 0.5
            p = ((fi / N_FRAMES) + k * 0.25) % 1.0
            lx = CX96 + math.cos(a) * 24.0
            ly = CY_GROUND + math.sin(a) * 9.5 - p * 18.0
            c_hi, c_mid = seasons[k]
            _draw_leaf_px(b, lx, ly, math.degrees(a) + 35, 4.2, 2.0, WHITE, c_hi, c_mid, alpha_mul=0.88)
        frames.append(Image.fromarray(b, "RGBA"))
    return frames


def v09_09_four_seasons_end(_=None) -> list[Image.Image]:
    """V 사계의 종언 화살폭풍 (24F): Raining diagonal seasonal arrows descending through a zephyr gale pillar!"""
    frames = []
    seasons = [AR_PNK, AR_L, LEMON, AR_WL]
    for fi in range(N_FRAMES):
        u = fi / (N_FRAMES - 1)
        b = new_buf()
        alpha = clamp01(1.0 - ease_in_quad(remap(u, 0.64, 1.0)))
        env = math.sin(min(1.0, u * 1.32) * math.pi) ** 0.65
        rx = lerp(12.0, 38.0, ease_out_cubic(min(1.0, u * 1.8)))
        draw_ring_px(b, CX96, CY_GROUND, rx, rx * 0.38, 1.7, [WHITE, AR_L, GOLD], phase=u * 3.2, alpha_mul=alpha * 0.90)
        _draw_pillar_t2(b, CX96, CY_GROUND, lerp(5.0, 18.0, env), 64.0, WHITE, AR_WW, AR_L, GOLD, alpha_mul=alpha * (0.42 + 0.58 * env), rib_phase=fi * 2.5)
        # 6 sharp diagonal 1px-outlined raining seasonal arrows (pointed tip + slender shaft + V-fletching)!
        sp = new_buf()
        for k in range(6):
            p = (u * 1.9 + k / 6.0) % 1.0
            ax = CX96 - 24 + k * 9.5 + p * 8.0
            ay = 12.0 + p * 54.0
            col = seasons[k % 4]
            # Slender diagonal shaft
            _line_px(sp, ax - 5, ay - 11, ax, ay, col, thick=1)
            # Crisp sharp arrowhead tip (3px arrow point)
            put(sp, int(round(ax)), int(round(ay)), WHITE)
            put(sp, int(round(ax - 1)), int(round(ay - 1)), WHITE)
            put(sp, int(round(ax - 2)), int(round(ay - 1)), col)
            put(sp, int(round(ax)), int(round(ay - 2)), col)
            # Tiny feathered V-fletching at tail
            put(sp, int(round(ax - 6)), int(round(ay - 10)), col)
            put(sp, int(round(ax - 4)), int(round(ay - 12)), WHITE)
        sp = add_outline(sp, INK, alpha_thresh=40)
        _blit_buf(b, sp, alpha)
        for k in range(6):
            p = (u * 1.9 + k / 6.0) % 1.0
            if p > 0.78:
                ax = CX96 - 24 + k * 9.5 + p * 8.0
                draw_pixel_sparkle(b, ax, CY_GROUND - 2, 2, WHITE, seasons[k % 4], alpha_mul=alpha)
        frames.append(Image.fromarray(b, "RGBA"))
    return frames


ARCHER_VFX_SPECS = [
    {"slug": "vfx_01_wind_arrow", "ko": "바람 화살 투사체", "en": "Wind Arrow Flight", "skills": "1-1 바람 화살 · 1-2 이중 시위",
     "fps": VFX_FPS, "res": VFX_RES, "pivot": [CX96, CY_MID], "layer": "over", "anchor": "projectile_to_target", "persist": False, "impactStartFrame": 8, "pixelArt": True,
     "desc": "1px 아웃라인 에메랄드 깃털 바람 화살(38px) 비행(F0~F7) + 산뜻한 돌풍·잎사귀 착탄(F8~F23)", "fn": v09_01_wind_arrow},
    {"slug": "vfx_02_hawkeye_pierce", "ko": "매의 눈 직선 관통", "en": "Hawkeye Pierce Beam", "skills": "1-3 매의 눈 · 2 관통시",
     "fps": VFX_FPS, "res": VFX_RES, "pivot": [CX96, CY_MID], "layer": "over", "anchor": "projectile_to_target", "persist": False, "impactStartFrame": 8, "pixelArt": True,
     "desc": "1px 아웃라인 황금 관통 화살(40px) 음속링 비행(F0~F7) + 직선 관통 폭발(F8~F23)", "fn": v09_02_hawkeye_pierce},
    {"slug": "vfx_03_split_fan", "ko": "갈래시 3갈래 확산", "en": "Split Arrow Fan", "skills": "2 갈래시 · R2 질풍노도",
     "fps": VFX_FPS, "res": VFX_RES, "pivot": [CX96, CY_GROUND], "layer": "over", "anchor": "target_hitbox_closest", "persist": False, "pixelArt": True,
     "desc": "대상 최단점을 3갈래로 가르는 에메랄드·황금 부채꼴 확산 화살 궤적 (96px 24fps)", "fn": v09_03_split_fan},
    {"slug": "vfx_04_wind_knot", "ko": "바람매듭 소용돌이", "en": "Wind Knot Vortex", "skills": "2 바람매듭시 · 4 돌풍 파쇄시",
     "fps": VFX_FPS, "res": VFX_RES, "pivot": [CX96, CY_GROUND], "layer": "over", "anchor": "target_hitbox_closest", "persist": False, "pixelArt": True,
     "desc": "대상 최단점을 휘감는 3줄기 청록 바람 소용돌이와 흩날리는 숲 잎사귀 (96px 24fps)", "fn": v09_04_wind_knot},
    {"slug": "vfx_05_homing_spirit", "ko": "유도 정령시 3연발", "en": "Homing Spirit Arrows", "skills": "3 유도 정령시 · 3 귀환시",
     "fps": VFX_FPS, "res": VFX_RES, "pivot": [CX96, CY_MID], "layer": "over", "anchor": "projectile_to_target", "persist": False, "impactStartFrame": 8, "pixelArt": True,
     "desc": "1px 아웃라인 3연발 정령 화살 파동 비행(F0~F7) + 3중 바람 착탄(F8~F23)", "fn": v09_05_homing_spirit},
    {"slug": "vfx_06_root_stake", "ko": "뿌리 쐐기 말뚝", "en": "Root Stake Arrow", "skills": "3 쐐기시 · 4 뿌리 쐐기시",
     "fps": VFX_FPS, "res": VFX_RES, "pivot": [CX96, CY_GROUND], "layer": "over", "anchor": "target_hitbox_closest", "persist": False, "pixelArt": True,
     "desc": "1px 아웃라인 고목 뿌리 쐐기 화살이 지면에 깊게 박히며 뿌리가 뻗는 무력화 타격 (96px 24fps)", "fn": v09_06_root_stake},
    {"slug": "vfx_07_twin_star_arrow", "ko": "쌍성 합류 관통", "en": "Twin-Star Confluence", "skills": "R1 쌍성 관통시",
     "fps": VFX_FPS, "res": VFX_RES, "pivot": [CX96, CY_GROUND], "layer": "over", "anchor": "target_hitbox_closest", "persist": False, "pixelArt": True,
     "desc": "황금·에메랄드 쌍성 화살이 대상 최단점에서 X자로 교차 작렬하는 기원 일격 (96px 24fps)", "fn": v09_07_twin_star_arrow},
    {"slug": "vfx_08_season_field", "ko": "사계 꽃바람 영역", "en": "Four Seasons Field", "skills": "R3 계절의 발도 · F 순풍 이정표",
     "fps": VFX_FPS, "res": VFX_RES, "pivot": [CX96, CY_GROUND], "layer": "ground", "anchor": "ally_feet", "persist": True, "seamlessLoop": True, "pixelArt": True,
     "desc": "아군 발밑에 봄·여름·가을·겨울 잎사귀가 24F 심리스 순환하는 사계 바람 장판 (유지)", "fn": v09_08_season_field},
    {"slug": "vfx_09_four_seasons_end", "ko": "사계의 종언 화살폭풍", "en": "Four Seasons Arrowstorm", "skills": "V 사계의 종언",
     "fps": VFX_FPS, "res": VFX_RES, "pivot": [CX96, CY_GROUND], "layer": "over", "anchor": "target_hitbox_closest", "persist": False, "pixelArt": True,
     "desc": "필살기 사계의 종언. 대상 최단점에 쏟아지는 사계 화살비와 돌풍 기둥 (96px 24fps)", "fn": v09_09_four_seasons_end},
]


# ==============================================================================
# 6. 11_nebula_mage (성운술사 · 아스트로맨서 — Golden Armillary Sphere & Cosmos)
# ==============================================================================

NB_W   = (255, 252, 224, 255)
NB_GL  = (255, 226, 128, 255)
NB_G   = (242, 182, 62, 255)
NB_L   = (188, 154, 255, 255)
NB_M   = (114, 74, 226, 255)
NB_D   = (44, 24, 112, 255)
NB_PL  = (160, 238, 255, 255)
NB_P   = (72, 166, 248, 255)


def v11_01_stardust_orb(_=None) -> list[Image.Image]:
    """1-1 별가루·혜성 마탄 (24F): 1px-outlined golden comet orb + orbit ring (F0..F7) + constellation pop (F8..F23)!"""
    def flight(b, fi, t):
        cy = CY_MID + int(round(math.sin(t * 2 * math.pi) * 1.5))
        # Cohesive 1px-outlined comet orb + tapered starlight tail + tilted orbit!
        orb = new_buf()
        _draw_tilted_orbit(orb, 56, cy, 11.0, 4.5, -26 + fi * 10, [WHITE, NB_GL, NB_L], phase=t * 2 * math.pi, alpha_mul=1.0)
        orb = add_outline(orb, INK, alpha_thresh=40)
        _blit_buf(b, orb, 0.85)
        sp = new_buf()
        draw_tapered_flare(sp, 54, cy, 180, 29, 4.2, [WHITE, NB_GL, NB_L, NB_M], alpha_mul=1.0)
        draw_disc(sp, 56, cy, 6.0, NB_M)
        draw_disc(sp, 56, cy, 4.2, NB_GL)
        draw_disc(sp, 55, cy - 1, 2.2, WHITE)
        sp = add_outline(sp, INK, alpha_thresh=40)
        _blit_buf(b, sp, 1.0)
        draw_pixel_sparkle(b, 30 + (fi % 4) * 5, cy - 5, 1, WHITE, NB_GL)

    def impact(b, fi, u):
        alpha = clamp01(1.0 - ease_in_quad(remap(u, 0.54, 1.0)))
        r = lerp(6.0, 21.0, ease_out_cubic(u))
        _draw_tilted_orbit(b, CX96, CY_MID + 2, r, r * 0.42, -22, [WHITE, NB_GL, NB_G], phase=u * 3.0, alpha_mul=alpha)
        _draw_tilted_orbit(b, CX96, CY_MID + 2, r * 0.85, r * 0.38, 26, [WHITE, NB_L, NB_M], phase=-u * 3.0, alpha_mul=alpha * 0.85)
        for ang in (0, 90, 180, 270):
            draw_tapered_flare(b, CX96, CY_MID + 2, ang + u * 25, 14 * (1.0 - u * 0.45), 2.2 * (1.0 - u * 0.5), [WHITE, NB_GL, NB_L], alpha_mul=alpha)

    return _draw_projectile_wrapper(flight, impact)


def v11_02_pulsar_burst(_=None) -> list[Image.Image]:
    """1-3 맥동성 폭발 (24F): Radiant pulsar star + dual counter-tilted golden armillary rings!"""
    frames = []
    for fi in range(N_FRAMES):
        u = fi / (N_FRAMES - 1)
        b = new_buf()
        alpha = clamp01(1.0 - ease_in_quad(remap(u, 0.58, 1.0)))
        r = lerp(8.0, 31.0, ease_out_cubic(min(1.0, u * 1.8)))
        draw_ring_px(b, CX96, CY_GROUND, r, r * 0.38, 1.5, [WHITE, NB_PL, NB_P], phase=u * 3.0, alpha_mul=alpha * 0.85)
        _draw_tilted_orbit(b, CX96, CY_GROUND - 16, r * 0.92, r * 0.36, -26, [WHITE, NB_GL, NB_G], phase=u * 4.0, alpha_mul=alpha)
        _draw_tilted_orbit(b, CX96, CY_GROUND - 16, r * 0.92, r * 0.36, 26, [WHITE, NB_PL, NB_M], phase=-u * 4.0, alpha_mul=alpha)
        env = math.sin(min(1.0, u * 1.5) * math.pi)
        for ang in (0, 90, 180, 270):
            draw_tapered_flare(b, CX96, CY_GROUND - 16, ang + u * 18, (12 + 14 * env), 2.8 * max(0.25, env), [WHITE, NB_PL, NB_P, NB_M], alpha_mul=alpha)
        draw_disc(b, CX96, CY_GROUND - 16, 4.0 * max(0.3, env), with_alpha(WHITE, alpha))
        frames.append(Image.fromarray(b, "RGBA"))
    return frames


def v11_03_stellar_pierce(_=None) -> list[Image.Image]:
    """2 기본 항성 관통 광선 (24F): Razor-sleek 1px-outlined Shooting Starlight Ray (F0..F7) + supernova pierce (F8..F23)!"""
    def flight(b, fi, t):
        cy = CY_MID
        pulse = 0.5 + 0.5 * math.sin(t * 2.0 * math.pi)
        # Subtle cosmic stardust wake streaks & tiny orbiting star motes behind the shooting star!
        for oy, col in [(-6, NB_PL), (6, NB_L)]:
            sx = 44 - (fi % 4) * 3
            _line_px(b, sx - 12, cy + oy, sx, cy + oy * 0.7, with_alpha(col, 0.72), 1)
        # Sculpted 46px 1px-outlined Shooting Starlight Piercing Ray (needle tip + 4-point star core + razor-tapered beam tail!)
        sp = new_buf()
        star_x = 55
        # 1) Razor-tapered starlight beam tail behind core (x: 24..55)
        for x in range(24, star_x + 1):
            u = (x - 24) / float(star_x - 24)  # 0 at sharp rear tail -> 1 at star core
            hw = int(round(3.4 * (u ** 0.85)))
            for dy in range(-hw, hw + 1):
                if abs(dy) == 0 and u > 0.20:
                    col = WHITE
                elif abs(dy) <= 1 and u > 0.40:
                    col = NB_W if dy <= 0 else NB_GL
                elif dy < 0:
                    col = NB_GL if u > 0.45 else NB_PL
                else:
                    col = NB_L if u > 0.45 else NB_M
                put(sp, x, cy + dy, col)
        # 2) Needle-sharp piercing starlight nose ahead of core (x: 55..70, 15px!)
        for x in range(star_x, 71):
            u = (x - star_x) / 15.0  # 0 at core -> 1 at razor tip
            hw = max(0, int(round(3.8 * ((1.0 - u) ** 1.15))))
            for dy in range(-hw, hw + 1):
                col = WHITE if (abs(dy) <= 1 or u > 0.65) else (NB_GL if dy < 0 else NB_PL)
                put(sp, x, cy + dy, col)
        # 3) Crisp 4-point Stellar Core Star vertical flare spikes at star_x (±7..8px!)
        v_arm = int(round(7.0 + 1.5 * pulse))
        for k in range(-v_arm, v_arm + 1):
            ak = abs(k)
            hw_v = 2 if ak <= 2 else (1 if ak <= 4 else 0)
            for dx in range(-hw_v, hw_v + 1):
                col = WHITE if ak <= 3 else (NB_GL if ak <= 5 else NB_G)
                put(sp, star_x + dx, cy + k, col)
        # 4) Swept mini diagonal constellation prongs flanking the star core
        for side in (-1, 1):
            for k in range(1, 5):
                put(sp, star_x - k - 1, cy + side * (k + 1), NB_GL if k <= 2 else NB_L)
        sp = add_outline(sp, INK, alpha_thresh=40)
        _blit_buf(b, sp, 1.0)
        # Sparkling trailing stardust glints
        draw_pixel_sparkle(b, 22 + (fi % 3) * 3, cy - 4, 1, WHITE, NB_GL)
        draw_pixel_sparkle(b, 32 + (fi % 4) * 3, cy + 5, 1, WHITE, NB_PL)
        draw_pixel_sparkle(b, 72, cy, 2 if fi % 2 == 0 else 1, WHITE, NB_GL)

    def impact(b, fi, u):
        alpha = clamp01(1.0 - ease_in_quad(remap(u, 0.56, 1.0)))
        r = lerp(7.0, 25.0, ease_out_cubic(u))
        _draw_tilted_orbit(b, CX96, CY_MID + 2, r, r * 0.42, -20, [WHITE, NB_GL, NB_G], phase=u * 3.0, alpha_mul=alpha)
        _draw_tilted_orbit(b, CX96, CY_MID + 2, r * 0.80, r * 0.34, 24, [WHITE, NB_PL, NB_M], phase=-u * 3.2, alpha_mul=alpha * 0.85)
        draw_tapered_flare(b, CX96 - 14, CY_MID + 2, 0, 32 * (0.4 + 0.6 * u), 2.8 * (1.0 - u * 0.55), [WHITE, NB_GL, NB_M], alpha_mul=alpha)
        env = math.sin(min(1.0, u * 1.6) * math.pi)
        if env > 0.08:
            for ang in (0, 90, 180, 270):
                draw_tapered_flare(b, CX96, CY_MID + 2, ang, 16 * env + 3, 2.2 * env, [WHITE, NB_GL, NB_PL], alpha_mul=alpha)
        for k in range(4):
            draw_pixel_sparkle(b, CX96 + math.cos(k * 1.57 + u * 2.0) * (10 + 10 * u), CY_MID + math.sin(k * 1.57) * 9, 2 if k % 2 == 0 else 1, WHITE, NB_GL, alpha_mul=alpha)

    return _draw_projectile_wrapper(flight, impact)


def v11_04_gravity_wave(_=None) -> list[Image.Image]:
    """2 중력 파동·압쇄 (24F): Imploding -> rebounding indigo-violet gravity rings & dark singularity core!"""
    frames = []
    for fi in range(N_FRAMES):
        u = fi / (N_FRAMES - 1)
        b = new_buf()
        alpha = clamp01(1.0 - ease_in_quad(remap(u, 0.60, 1.0)))
        # Phase 1 (0..0.35): contract inward; Phase 2 (0.35..1.0): crush rebound outward!
        r = lerp(28.0, 11.0, u / 0.35) if u < 0.35 else lerp(11.0, 34.0, ease_out_cubic((u - 0.35) / 0.65))
        _ellipse_fill(b, CX96, CY_GROUND, r * 0.88, r * 0.36, with_alpha((44, 24, 112, 82), alpha))
        draw_ring_px(b, CX96, CY_GROUND, r, r * 0.40, 1.8, [WHITE if 0.28 < u < 0.48 else NB_L, NB_M, NB_D], phase=u * 4.5, alpha_mul=alpha)
        _draw_tilted_orbit(b, CX96, CY_GROUND - 14, r * 0.85, r * 0.34, 18, [NB_L, NB_M, NB_D], phase=-u * 4.5, gaps=4, alpha_mul=alpha * 0.90)
        # Singularity core
        core_r = 5.5 * (1.0 - u * 0.5)
        draw_disc(b, CX96, CY_GROUND - 14, core_r + 1.5, with_alpha(NB_L, alpha))
        draw_disc(b, CX96, CY_GROUND - 14, core_r, with_alpha(INK, alpha))
        frames.append(Image.fromarray(b, "RGBA"))
    return frames


def v11_05_nebula_collapse(_=None) -> list[Image.Image]:
    """2 교체 성운 붕괴 소용돌이 (24F): 3-arm spiral indigo-gold galaxy dust collapsing then bursting in starlight!"""
    frames = []
    for fi in range(N_FRAMES):
        u = fi / (N_FRAMES - 1)
        b = new_buf()
        alpha = clamp01(1.0 - ease_in_quad(remap(u, 0.60, 1.0)))
        r = lerp(26.0, 10.0, u / 0.32) if u < 0.32 else lerp(10.0, 32.0, ease_out_cubic((u - 0.32) / 0.68))
        _draw_wind_vortex(b, CX96, CY_GROUND - 10, r, u * 5.0, WHITE, NB_GL, NB_M, alpha_mul=alpha)
        _draw_tilted_orbit(b, CX96, CY_GROUND, r, r * 0.40, 0, [NB_GL, NB_L, NB_M], phase=-u * 3.0, gaps=3, alpha_mul=alpha * 0.85)
        for k in range(6):
            a = k * 1.047 + u * 3.2
            draw_pixel_sparkle(b, CX96 + math.cos(a) * r * 0.78, CY_GROUND - 12 + math.sin(a) * r * 0.38,
                               2 if k % 2 == 0 else 1, WHITE, NB_GL if k % 2 == 0 else NB_L, alpha_mul=alpha)
        frames.append(Image.fromarray(b, "RGBA"))
    return frames


def v11_06_starlight_ward(_=None) -> list[Image.Image]:
    """3 성진 보호 · 4 별빛 보호 (24F, ally_feet): Counter-rotating tilted golden brass armillary hoops!"""
    frames = []
    for fi in range(N_FRAMES):
        u = fi / (N_FRAMES - 1)
        b = new_buf()
        alpha = clamp01(min(1.0, (fi + 1) / 2.5) * (1.0 - ease_in_quad(remap(u, 0.68, 1.0))))
        r_grow = ease_out_cubic(min(1.0, u * 2.0))
        rx, ry = lerp(11.0, 26.0, r_grow), lerp(12.0, 26.0, r_grow)
        draw_ring_px(b, CX96, CY_GROUND, rx * 1.05, rx * 0.38, 1.4, [NB_W, NB_GL, NB_G], phase=u * 2.2, alpha_mul=alpha * 0.85)
        _ellipse_fill(b, CX96, 48, rx * 0.88, ry * 0.88, with_alpha((114, 74, 226, 46), alpha))
        # Iconic dual tilted golden Armillary Sphere orbital bands!
        _draw_tilted_orbit(b, CX96, 48, rx, ry * 0.42, -32 + u * 25, [WHITE, NB_GL, NB_G], phase=u * 3.0, alpha_mul=alpha)
        _draw_tilted_orbit(b, CX96, 48, rx, ry * 0.42, 32 - u * 25, [WHITE, NB_PL, NB_L], phase=-u * 3.0, alpha_mul=alpha)
        draw_ring_px(b, CX96, 48, rx * 0.94, ry * 0.94, 1.3, [NB_GL, NB_M], phase=u * 2.0, gaps=4, alpha_mul=alpha * 0.82)
        for k in range(4):
            a = u * math.pi * 2.0 + k * math.pi * 0.5
            draw_pixel_sparkle(b, CX96 + math.cos(a) * rx, 48 + math.sin(a) * ry * 0.42, 2 if k % 2 == 0 else 1, WHITE, NB_GL, alpha_mul=alpha)
        frames.append(Image.fromarray(b, "RGBA"))
    return frames


def v11_07_doom_meteor(_=None) -> list[Image.Image]:
    """R1 종말의 메테오 (24F): 1px-outlined burning cosmic meteor falling diagonally -> planetary burst!"""
    frames = []
    for fi in range(N_FRAMES):
        u = fi / (N_FRAMES - 1)
        b = new_buf()
        if u < 0.42:
            # Diagonal descent from upper-left to ground pivot
            p = ease_in_quad(u / 0.42)
            mx = lerp(24.0, float(CX96), p)
            my = lerp(16.0, float(CY_GROUND - 8), p)
            # Ground targeting armillary ring
            _draw_tilted_orbit(b, CX96, CY_GROUND, 22.0, 9.0, 0, [NB_GL, NB_L, NB_M], phase=u * 6.0, gaps=4, alpha_mul=0.75)
            # Plasma comet tail
            draw_tapered_flare(b, mx, my, -135, 28, 6.0, [WHITE, NB_GL, AMBER, NB_M], alpha_mul=0.92)
            # 1px-outlined craggy burning meteor rock (compact 18px)
            sp = new_buf()
            draw_disc(sp, mx, my, 7.2, NB_D)
            draw_disc(sp, mx - 1, my - 1, 5.4, NB_M)
            draw_disc(sp, mx + 1, my + 1, 3.8, AMBER)
            draw_disc(sp, mx + 2, my + 2, 2.2, NB_GL)
            put(sp, int(round(mx + 2)), int(round(my + 2)), WHITE)
            sp = add_outline(sp, INK, alpha_thresh=40)
            _blit_buf(b, sp, 1.0)
        if u >= 0.36:
            bu = remap(u, 0.36, 1.0)
            alpha = clamp01(1.0 - ease_in_quad(remap(bu, 0.56, 1.0)))
            r = lerp(9.0, 35.0, ease_out_cubic(min(1.0, bu * 1.8)))
            _ellipse_fill(b, CX96, CY_GROUND, r * 0.88, r * 0.36, with_alpha((114, 74, 226, 72), alpha))
            _draw_tilted_orbit(b, CX96, CY_GROUND, r, r * 0.40, 0, [WHITE, NB_GL, AMBER], phase=bu * 3.0, alpha_mul=alpha)
            _draw_tilted_orbit(b, CX96, CY_GROUND - 14, r * 0.82, r * 0.32, -24, [WHITE, NB_L, NB_M], phase=-bu * 3.5, alpha_mul=alpha * 0.88)
            for k in range(6):
                a = k * 1.047 + 0.3
                dist = lerp(5.0, 29.0, ease_out_quad(bu))
                draw_pixel_shard(b, CX96 + math.cos(a) * dist, CY_GROUND - 10 + math.sin(a) * dist * 0.45 - bu * 10,
                                 k * 60 + bu * 220, 3.4, 2.0, WHITE, NB_GL if k % 2 == 0 else NB_L, NB_D, outline_col=INK, alpha_mul=alpha)
        frames.append(Image.fromarray(b, "RGBA"))
    return frames


def v11_08_gravity_field(_=None) -> list[Image.Image]:
    """R3 중력 편향 장판 (24F, persist=True, seamlessLoop=True): Tilted golden Armillary gravity orbits + planet pips!"""
    frames = []
    for fi in range(N_FRAMES):
        theta = 2.0 * math.pi * fi / N_FRAMES
        b = new_buf()
        pulse = 0.5 + 0.5 * math.sin(theta)
        rx, ry = 31.0 + 1.5 * pulse, 12.8 + 0.6 * pulse
        _ellipse_fill(b, CX96, CY_GROUND, rx * 0.90, ry * 0.90, (44, 24, 112, 68))
        draw_ring_px(b, CX96, CY_GROUND, rx, ry, 1.6, [NB_GL, NB_L, NB_M], phase=theta, alpha_mul=0.90)
        _draw_tilted_orbit(b, CX96, CY_GROUND, rx * 0.78, ry * 0.78, -14, [WHITE, NB_GL, NB_G], phase=-theta, gaps=4, alpha_mul=0.86)
        # Orbiting brass-gold planetoids
        for k in range(3):
            a = theta + k * 2.094
            px = CX96 + math.cos(a) * (rx * 0.82)
            py = CY_GROUND + math.sin(a) * (ry * 0.82)
            draw_disc(b, px, py, 2.2, NB_GL if k == 0 else NB_PL)
            put(b, int(round(px)), int(round(py - 1)), WHITE)
        draw_disc(b, CX96, CY_GROUND, 2.8 + 0.8 * pulse, NB_L)
        draw_disc(b, CX96, CY_GROUND, 1.8, INK)
        frames.append(Image.fromarray(b, "RGBA"))
    return frames


def v11_09_constellation_end(_=None) -> list[Image.Image]:
    """V 성좌의 종언 대충돌 (24F): Cosmic indigo-gold starlight pillar crossed by giant Armillary rings!"""
    frames = []
    for fi in range(N_FRAMES):
        u = fi / (N_FRAMES - 1)
        b = new_buf()
        alpha = clamp01(1.0 - ease_in_quad(remap(u, 0.64, 1.0)))
        env = math.sin(min(1.0, u * 1.32) * math.pi) ** 0.65
        rx = lerp(12.0, 38.0, ease_out_cubic(min(1.0, u * 1.8)))
        draw_ring_px(b, CX96, CY_GROUND, rx, rx * 0.38, 1.7, [WHITE, NB_GL, NB_M], phase=u * 3.0, alpha_mul=alpha * 0.90)
        _draw_pillar_t2(b, CX96, CY_GROUND, lerp(5.0, 19.0, env), 64.0, WHITE, NB_GL, NB_L, NB_M, alpha_mul=alpha * (0.45 + 0.55 * env), rib_phase=-fi * 2.4)
        if env > 0.12:
            _draw_tilted_orbit(b, CX96, 36, 30 * env + 4, 10 * env + 2, -26, [WHITE, NB_GL, NB_G], phase=u * 4.0, alpha_mul=alpha)
            _draw_tilted_orbit(b, CX96, 36, 30 * env + 4, 10 * env + 2, 26, [WHITE, NB_PL, NB_L], phase=-u * 4.0, alpha_mul=alpha)
        for k in range(6):
            p = (u * 1.3 + k / 6.0) % 1.0
            draw_pixel_sparkle(b, CX96 + math.cos(k * 1.05 + u * 2.5) * (10 + 18 * p), CY_GROUND - 8 - p * 50,
                               2 if k % 2 == 0 else 1, WHITE, NB_GL if k % 2 == 0 else NB_PL, alpha_mul=alpha * math.sin(p * math.pi))
        frames.append(Image.fromarray(b, "RGBA"))
    return frames


NEBULA_VFX_SPECS = [
    {"slug": "vfx_01_stardust_orb", "ko": "별가루·혜성 마탄", "en": "Stardust Comet Orb", "skills": "1-1 별가루 · 1-2 혜성 꼬리",
     "fps": VFX_FPS, "res": VFX_RES, "pivot": [CX96, CY_MID], "layer": "over", "anchor": "projectile_to_target", "persist": False, "impactStartFrame": 8, "pixelArt": True,
     "desc": "1px 아웃라인 혼천의 혜성 마탄 비행(F0~F7) + 별자리 궤도 착탄(F8~F23)", "fn": v11_01_stardust_orb},
    {"slug": "vfx_02_pulsar_burst", "ko": "맥동성 폭발", "en": "Pulsar Star Burst", "skills": "1-3 맥동성 방출 · 3 유성 파편 · F 관측 표식",
     "fps": VFX_FPS, "res": VFX_RES, "pivot": [CX96, CY_GROUND], "layer": "over", "anchor": "target_hitbox_closest", "persist": False, "pixelArt": True,
     "desc": "대상 최단점에 교차 혼천의 궤도링과 맥동성 별빛이 터지는 천체 폭발 (96px 24fps)", "fn": v11_02_pulsar_burst},
    {"slug": "vfx_03_stellar_pierce", "ko": "항성 관통 광선", "en": "Stellar Pierce Ray", "skills": "2 기본 항성 관통",
     "fps": VFX_FPS, "res": VFX_RES, "pivot": [CX96, CY_MID], "layer": "over", "anchor": "projectile_to_target", "persist": False, "impactStartFrame": 8, "pixelArt": True,
     "desc": "황금 궤도링을 뚫고 날아가는 항성 관통 광선(F0~F7) + 초신성 착탄(F8~F23)", "fn": v11_03_stellar_pierce},
    {"slug": "vfx_04_gravity_wave", "ko": "중력 파동·압쇄", "en": "Gravity Crush Wave", "skills": "2 중력 파동 · 3 천체 충격 · 4 중력 반전/압쇄",
     "fps": VFX_FPS, "res": VFX_RES, "pivot": [CX96, CY_GROUND], "layer": "over", "anchor": "target_hitbox_closest", "persist": False, "pixelArt": True,
     "desc": "특이점으로 수축했다가 반발하는 심우주 보라 중력 파동·압쇄 충격 (96px 24fps)", "fn": v11_04_gravity_wave},
    {"slug": "vfx_05_nebula_collapse", "ko": "성운 붕괴 소용돌이", "en": "Nebula Collapse", "skills": "2 교체 성운 붕괴 · R2 별의 가속",
     "fps": VFX_FPS, "res": VFX_RES, "pivot": [CX96, CY_GROUND], "layer": "over", "anchor": "target_hitbox_closest", "persist": False, "pixelArt": True,
     "desc": "3줄기 성운 은하가 수축 후 별빛으로 폭발하는 천체 소용돌이 (96px 24fps)", "fn": v11_05_nebula_collapse},
    {"slug": "vfx_06_starlight_ward", "ko": "별빛 성진 보호막", "en": "Starlight Ward Dome", "skills": "3 성진 보호 · 4 별빛 보호 · F 별빛 호위",
     "fps": VFX_FPS, "res": VFX_RES, "pivot": [CX96, CY_GROUND], "layer": "over", "anchor": "ally_feet", "persist": False, "pixelArt": True,
     "desc": "아군 발밑 위로 역회전 황금 혼천의 궤도고리가 펼쳐지는 별빛 보호막 (96px 24fps)", "fn": v11_06_starlight_ward},
    {"slug": "vfx_07_doom_meteor", "ko": "종말의 메테오", "en": "Doomsday Meteor", "skills": "R1 종말의 영창",
     "fps": VFX_FPS, "res": VFX_RES, "pivot": [CX96, CY_GROUND], "layer": "over", "anchor": "target_hitbox_closest", "persist": False, "pixelArt": True,
     "desc": "1px 아웃라인 종말의 운석이 사선 낙하해 대상 최단점을 강타하는 메테오 폭발 (96px 24fps)", "fn": v11_07_doom_meteor},
    {"slug": "vfx_08_gravity_field", "ko": "중력 편향 장판", "en": "Gravity Deflection Field", "skills": "R3 중력 편향",
     "fps": VFX_FPS, "res": VFX_RES, "pivot": [CX96, CY_GROUND], "layer": "ground", "anchor": "target_hitbox_closest", "persist": True, "seamlessLoop": True, "pixelArt": True,
     "desc": "대상 최단점 지면에서 위성·혼천의 궤도가 24F 심리스 회전하는 중력장 (유지)", "fn": v11_08_gravity_field},
    {"slug": "vfx_09_constellation_end", "ko": "성좌의 종언 대충돌", "en": "Constellation Cataclysm", "skills": "V 성좌의 종언",
     "fps": VFX_FPS, "res": VFX_RES, "pivot": [CX96, CY_GROUND], "layer": "over", "anchor": "target_hitbox_closest", "persist": False, "pixelArt": True,
     "desc": "필살기 성좌의 종언. 교차 혼천의 고리와 은하 빛기둥이 강림하는 대충돌 (96px 24fps)", "fn": v11_09_constellation_end},
]


# ==============================================================================
# 7. 12_causality_mage (인과술사 · 미러 팬텀 — Prism Shards & Crystal Scythe)
# ==============================================================================

CM_W   = (240, 255, 255, 255)
CM_L   = (156, 244, 255, 255)
CM_M   = (68, 184, 252, 255)
CM_D   = (34, 88, 178, 255)
CM_P   = (232, 172, 255, 255)


def _draw_outlined_glass_shard(buf: np.ndarray, tip_x: int, cy: int, length: int = 34):
    """Compact 34px 1px-outlined faceted cyan-silver-lavender prism shard!"""
    sp = new_buf()
    tail_x = tip_x - length
    for x in range(tail_x, tip_x + 1):
        u = (x - tail_x) / max(length, 1)
        if u > 0.34:
            hw = max(0, int(round(4.6 * ((1.0 - u) / 0.66))))
        else:
            hw = max(0, int(round(4.6 * (u / 0.34))))
        for dy in range(-hw, hw + 1):
            col = WHITE if (dy < -1 and u > 0.30) else (CM_L if dy <= 0 else (CM_P if (u < 0.48 and dy > 1) else CM_M))
            put(sp, x, cy + dy, col)
    sp = add_outline(sp, INK, alpha_thresh=40)
    _blit_buf(buf, sp, 1.0)


def v12_01_glass_shard(_=None) -> list[Image.Image]:
    """1-1 수정 유리 파편 (24F): Compact 34px 1px-outlined prism shard (F0..F7) + glass splinter burst (F8..F23)!"""
    def flight(b, fi, t):
        cy = CY_MID + int(round(math.sin(t * 2 * math.pi) * 1.0))
        tl = new_buf()
        draw_tapered_flare(tl, 38, cy, 180, 16, 2.2, [WHITE, CM_L, CM_P, CM_M], alpha_mul=1.0)
        tl = add_outline(tl, INK, alpha_thresh=40)
        _blit_buf(b, tl, 0.86)
        _draw_outlined_glass_shard(b, 67, cy, length=34)
        draw_pixel_sparkle(b, 70, cy, 2 if fi % 2 == 0 else 1, WHITE, CM_L)

    def impact(b, fi, u):
        alpha = clamp01(1.0 - ease_in_quad(remap(u, 0.54, 1.0)))
        r = lerp(6.0, 20.0, ease_out_cubic(u))
        draw_ring_px(b, CX96, CY_MID + 4, r, r * 0.45, 1.4, [WHITE, CM_L, CM_P], phase=u * 3.0, gaps=6, alpha_mul=alpha * 0.85)
        for k in range(5):
            a = k * 1.256 + 0.25
            dist = lerp(4.0, 18.0, ease_out_quad(u))
            draw_pixel_shard(b, CX96 + math.cos(a) * dist, CY_MID + math.sin(a) * dist * 0.55,
                             k * 72 + u * 240, 3.2, 1.6, WHITE, CM_L if k % 2 == 0 else CM_P, CM_D, outline_col=INK, alpha_mul=alpha)

    return _draw_projectile_wrapper(flight, impact)


def v12_02_prism_beam(_=None) -> list[Image.Image]:
    """1-2 프리즘 광선 · 1-3 수정창 (24F): Sleek 1px-outlined Winged Crystal Prism Spear (F0..F7) + refracted burst (F8..F23)!"""
    def flight(b, fi, t):
        cy = CY_MID
        # Subtle outlined refraction halo sliding along the spear shaft
        ring_x = 52 - (fi % 4) * 5
        rg = new_buf()
        draw_ring_px(rg, ring_x, cy, 2.8, 9.2, 1.3, [WHITE, CM_L, CM_P], alpha_mul=1.0)
        rg = add_outline(rg, INK, alpha_thresh=40)
        _blit_buf(b, rg, 0.85)
        # Sculpted 42px 1px-outlined Winged Crystal Prism Spear (needle tip + swept golden crystal wings + tapered shaft!)
        sp = new_buf()
        # Slender gilded-crystal shaft (x: 27..52)
        for x in range(27, 53):
            u = (x - 27) / 25.0
            hw = 1 if u > 0.25 else 0
            for dy in range(-hw, hw + 1):
                put(sp, x, cy + dy, WHITE if (dy == 0 and u > 0.5) else (LEMON if dy <= 0 else GOLD))
        # Swept-back twin crystal-gold wing guards at x=47..54 (±6px)
        for side in (-1, 1):
            for k in range(1, 7):
                wx = 54 - int(round(k * 0.9))
                wy = cy + side * k
                put(sp, wx, wy, WHITE if k <= 2 else (CM_L if side < 0 else CM_P))
                put(sp, wx - 1, wy, GOLD if k <= 3 else (CM_M if side < 0 else CM_D))
        # Razor-sharp faceted crystal spearhead (x: 53..69, 17px long!)
        head_prof = [(53, 2), (54, 3), (55, 4), (56, 4), (57, 3), (58, 3), (59, 3), (60, 2), (61, 2), (62, 2), (63, 1), (64, 1), (65, 1), (66, 1), (67, 0), (68, 0), (69, 0)]
        for hx, hh in head_prof:
            put(sp, hx, cy, WHITE)
            for d in range(1, hh + 1):
                put(sp, hx, cy - d, WHITE if (d == 1 and hx >= 60) else (CM_L if d <= 2 else CM_M))
                put(sp, hx, cy + d, CM_P if (d == 1 and hx <= 60) else (CM_L if d == 1 else CM_D))
        put(sp, 53, cy, LEMON); put(sp, 54, cy, WHITE)
        sp = add_outline(sp, INK, alpha_thresh=40)
        _blit_buf(b, sp, 1.0)
        draw_pixel_sparkle(b, 71, cy, 2 if fi % 2 == 0 else 1, WHITE, CM_L)

    def impact(b, fi, u):
        alpha = clamp01(1.0 - ease_in_quad(remap(u, 0.55, 1.0)))
        r = lerp(7.0, 23.0, ease_out_cubic(u))
        _draw_hex_mirror_pane(b, CX96, CY_MID, r * 0.65, r * 0.65, WHITE, GOLD, (156, 244, 255, 90), (232, 172, 255, 70), alpha_mul=alpha, rot_deg=u * 45)
        draw_tapered_flare(b, CX96 - 14, CY_MID, 0, 32 * (0.4 + 0.6 * u), 2.8 * (1.0 - u * 0.55), [WHITE, CM_L, CM_P], alpha_mul=alpha)
        for k in range(4):
            a = k * 1.57 + u * 2.2
            draw_pixel_sparkle(b, CX96 + math.cos(a) * (9 + 10 * u), CY_MID + math.sin(a) * 8, 1, WHITE, CM_L if k % 2 == 0 else CM_P, alpha_mul=alpha)

    return _draw_projectile_wrapper(flight, impact)


def _draw_sweeping_scythe_arc(
    buf: np.ndarray, cx: float, cy: float, rx: float, ry: float,
    start_deg: float, end_deg: float, prog: float, width: float,
    c_core, c_mid, c_edge, alpha_mul: float = 1.0, draw_tip_blade: bool = True,
):
    """True high-speed sweeping crescent scythe reap with leading razor tip & chasing tapered tail!"""
    if prog <= 0.0 or prog >= 1.0 or alpha_mul <= 0.04:
        return
    lead_t = ease_out_cubic(min(1.0, prog * 1.65))
    tail_t = ease_in_quad(remap(prog, 0.20, 1.0))
    if lead_t - tail_t <= 0.03:
        return
    a0 = lerp(start_deg, end_deg, tail_t)
    a1 = lerp(start_deg, end_deg, lead_t)
    fade = clamp01(1.0 - ease_in_quad(remap(prog, 0.58, 1.0)))
    # Tapered crescent wake: thickest right behind the leading scythe tip!
    steps = max(36, int(abs(a1 - a0) * 0.8))
    ratio = ry / max(rx, 1.0)
    for i in range(steps + 1):
        s = i / steps  # 0 at trailing tail -> 1 at leading blade tip!
        ang = math.radians(lerp(a0, a1, s))
        lw = width * (s ** 0.72) * (1.0 - 0.25 * max(0.0, s - 0.85) / 0.15) * fade
        if lw < 0.35:
            put(buf, int(round(cx + rx * math.cos(ang))), int(round(cy + ry * math.sin(ang))), with_alpha(c_edge, alpha_mul * fade))
            continue
        for dv in np.linspace(-lw * 0.55, lw * 0.55, max(3, int(lw * 2.2))):
            px = int(round(cx + (rx + dv) * math.cos(ang)))
            py = int(round(cy + (ry + dv * ratio) * math.sin(ang)))
            ad = abs(dv) / max(lw * 0.55, 0.01)
            col = c_core if (ad < 0.35 and s > 0.38) else (c_mid if ad < 0.72 else c_edge)
            put(buf, px, py, with_alpha(col, alpha_mul * fade))
    # Glinting leading crystal scythe blade tip whipping across the front of the arc!
    if draw_tip_blade and prog < 0.65:
        la = math.radians(a1)
        tx = cx + rx * math.cos(la)
        ty = cy + ry * math.sin(la)
        # Tangent direction of swing
        sgn = 1.0 if end_deg >= start_deg else -1.0
        tang = math.degrees(math.atan2(sgn * ry * math.cos(la), -sgn * rx * math.sin(la)))
        draw_pixel_shard(buf, tx, ty, tang, 5.2, 2.2, WHITE, c_mid, c_edge, outline_col=INK, alpha_mul=alpha_mul * (1.0 - prog / 0.65))
        draw_pixel_sparkle(buf, tx, ty, 2, WHITE, c_core, alpha_mul=alpha_mul * (1.0 - prog / 0.65))


def v12_03_phantom_scythe_x(_=None) -> list[Image.Image]:
    """2 환영 대낫·유리꽃 절단 (24F): Fast twin sequential reaping scythe sweeps carving a razor X-cut!"""
    frames = []
    for fi in range(N_FRAMES):
        u = fi / (N_FRAMES - 1)
        b = new_buf()
        alpha = clamp01(1.0 - ease_in_quad(remap(u, 0.62, 1.0)))
        rx = lerp(9.0, 31.0, ease_out_cubic(min(1.0, u * 1.8)))
        draw_ring_px(b, CX96, CY_GROUND, rx, rx * 0.38, 1.5, [WHITE, CM_L, GOLD], phase=u * 3.2, gaps=6, alpha_mul=alpha * 0.85)
        # Sweep 1 (u=0.0..0.72): Overhead-left -> lower-right wide reaping swing!
        if u < 0.74:
            _draw_sweeping_scythe_arc(b, CX96, CY_GROUND - 16, 28.0, 19.0, -185.0, 20.0, remap(u, 0.0, 0.74), 4.6, WHITE, CM_L, CM_M, alpha_mul=alpha)
        # Sweep 2 (u=0.20..0.98): Reverse overhead-right -> lower-left cross reap!
        if u > 0.18:
            _draw_sweeping_scythe_arc(b, CX96, CY_GROUND - 14, 26.0, 17.0, 5.0, -195.0, remap(u, 0.18, 0.98), 4.0, WHITE, CM_P, CM_D, alpha_mul=alpha)
        # Crisp crystal X-spark at intersection peak
        if 0.18 < u < 0.72:
            xa = math.sin(remap(u, 0.18, 0.72) * math.pi)
            _draw_diagonal_x_cut(b, CX96, CY_GROUND - 16, 18.0 * xa + 4, 2.2 * xa, WHITE, CM_L, GOLD, alpha_mul=alpha * xa)
        frames.append(Image.fromarray(b, "RGBA"))
    return frames


def v12_04_crystal_shatter(_=None) -> list[Image.Image]:
    """2 파쇄 낫 · 3 결정 파쇄 (24F): Spiderweb mirror cracks + 8 tumbling faceted glass shards!"""
    frames = []
    for fi in range(N_FRAMES):
        u = fi / (N_FRAMES - 1)
        b = new_buf()
        alpha = clamp01(1.0 - ease_in_quad(remap(u, 0.58, 1.0)))
        prog = ease_out_cubic(min(1.0, u * 1.9))
        # Fracturing central mirror pane (cracks early then shatters)
        if u < 0.40:
            _draw_hex_mirror_pane(b, CX96, CY_GROUND - 16, 15.0, 17.0, WHITE, GOLD, (156, 244, 255, 110), (68, 184, 252, 85), alpha_mul=alpha * (1.0 - u / 0.40))
        draw_ring_px(b, CX96, CY_GROUND, lerp(8.0, 32.0, prog), lerp(3.5, 13.0, prog), 1.6, [WHITE, CM_L, CM_P], alpha_mul=alpha * 0.85)
        for k in range(8):
            a = k * 0.785 + 0.2
            dist = lerp(4.0, 30.0, ease_out_quad(u))
            draw_pixel_shard(b, CX96 + math.cos(a) * dist, CY_GROUND - 16 + math.sin(a) * dist * 0.55 - u * 6,
                             k * 45 + u * 280, 3.8, 1.9, WHITE, CM_L if k % 2 == 0 else CM_P, CM_D, outline_col=INK, alpha_mul=alpha)
        frames.append(Image.fromarray(b, "RGBA"))
    return frames


def _draw_iso_mirror_cube(
    buf: np.ndarray, cx: float, cy: float, r: float,
    c_rim_hi, c_rim, c_top, c_left, c_right, alpha_mul: float = 1.0,
    show_back_edges: bool = True,
):
    """True 3D Isometric Regular Cube (정육면체) Translucent Mirror Barrier for 12_causality_mage!"""
    if r < 4.0 or alpha_mul <= 0.04:
        return
    dx = r * 0.8660254
    dy = r * 0.5
    p_top = (cx, cy - r)
    p_tr  = (cx + dx, cy - dy)
    p_br  = (cx + dx, cy + dy)
    p_bot = (cx, cy + r)
    p_bl  = (cx - dx, cy + dy)
    p_tl  = (cx - dx, cy - dy)
    p_mid = (cx, cy)

    # 1. Translucent 3 isometric faces (clean Tier-2 transparency so character inside stays clear!)
    _draw_poly_fill(buf, [p_top, p_tr, p_mid, p_tl], with_alpha(c_top, alpha_mul))
    _draw_poly_fill(buf, [p_tl, p_mid, p_bot, p_bl], with_alpha(c_left, alpha_mul))
    _draw_poly_fill(buf, [p_mid, p_tr, p_br, p_bot], with_alpha(c_right, alpha_mul))

    # 2. Subtle back-interior cube wireframe edges (hollow 3D crystal cube depth!)
    if show_back_edges:
        p_back = (cx, cy)  # Isometric back vertex projects cleanly near center; offset slightly up for clear depth
        p_b_in = (cx, cy - r * 0.08)
        for p_dst in (p_top, p_bl, p_br):
            steps = max(8, int(r * 0.6))
            for k in range(0, steps, 2):
                t = k / max(steps, 1)
                put(buf, int(round(lerp(p_b_in[0], p_dst[0], t))), int(round(lerp(p_b_in[1], p_dst[1], t))), with_alpha(CM_L, alpha_mul * 0.36))

    # 3. Crisp specular glass reflection diagonal streaks across top & left faces
    _line_px(buf, cx - dx * 0.42, cy - r * 0.56, cx + dx * 0.22, cy - r * 0.24, with_alpha(WHITE, alpha_mul * 0.68), 1)
    _line_px(buf, cx - dx * 0.68, cy - dy * 0.15, cx - dx * 0.24, cy + dy * 0.62, with_alpha(WHITE, alpha_mul * 0.52), 1)

    # 4. Crisp golden-white outer 6 perimeter cube edges
    perim = [p_top, p_tr, p_br, p_bot, p_bl, p_tl]
    for k in range(6):
        col = c_rim_hi if k in (0, 4, 5) else c_rim
        _line_px(buf, perim[k][0], perim[k][1], perim[(k + 1) % 6][0], perim[(k + 1) % 6][1], with_alpha(col, alpha_mul), 1)

    # 5. Crisp front Y-ridge edges meeting at front center vertex (defines the 3D cube unmistakably!)
    _line_px(buf, p_tl[0], p_tl[1], p_mid[0], p_mid[1], with_alpha(c_rim_hi, alpha_mul * 0.96), 1)
    _line_px(buf, p_tr[0], p_tr[1], p_mid[0], p_mid[1], with_alpha(c_rim_hi, alpha_mul * 0.96), 1)
    _line_px(buf, p_bot[0], p_bot[1], p_mid[0], p_mid[1], with_alpha(c_rim, alpha_mul * 0.92), 1)
    # Corner vertex specular glints
    for vp in (p_top, p_tl, p_tr, p_mid):
        put(buf, int(round(vp[0])), int(round(vp[1])), with_alpha(WHITE, alpha_mul))


def v12_05_mirror_counter(_=None) -> list[Image.Image]:
    """4 반사의 거울벽 (24F, ally_feet): 3D Isometric Crystal Mirror Cube (정육면체) enclosing the caster with counter flash!"""
    frames = []
    for fi in range(N_FRAMES):
        u = fi / (N_FRAMES - 1)
        b = new_buf()
        alpha = clamp01(min(1.0, (fi + 1) / 2.0) * (1.0 - ease_in_quad(remap(u, 0.64, 1.0))))
        r = lerp(12.0, 26.0, ease_out_cubic(min(1.0, u * 2.4)))
        cy_cube = 49
        # Ground reflection seal right under caster's feet
        draw_ring_px(b, CX96, CY_GROUND, r * 1.08, r * 0.38, 1.5, [WHITE, CM_L, GOLD], phase=u * 3.2, gaps=0, alpha_mul=alpha * 0.85)
        draw_ring_px(b, CX96, CY_GROUND, r * 0.68, r * 0.25, 1.1, [WHITE, CM_P], phase=-u * 4.0, gaps=4, alpha_mul=alpha * 0.75)
        # 3D Isometric Regular Cube Mirror Wall enclosing the caster!
        _draw_iso_mirror_cube(
            b, CX96, cy_cube, r,
            c_rim_hi=WHITE, c_rim=GOLD,
            c_top=(230, 254, 255, 112),
            c_left=(116, 224, 255, 86),
            c_right=(172, 144, 248, 92),
            alpha_mul=alpha, show_back_edges=True,
        )
        # Sharp counter-reflection star flare bursting from the front cube vertex!
        env = math.sin(min(1.0, u * 1.75) * math.pi)
        if env > 0.08:
            for ang in (0, 90, 180, 270):
                draw_tapered_flare(b, CX96, cy_cube, ang, 23 * env + 4, 2.6 * env, [WHITE, CM_L, GOLD], alpha_mul=alpha)
            draw_pixel_sparkle(b, CX96, cy_cube, 3, WHITE, LEMON, alpha_mul=alpha)
        # 4 tiny reflecting prism glints at cube corners
        for k in range(4):
            a = u * 3.0 + k * math.pi * 0.5
            draw_pixel_sparkle(b, CX96 + math.cos(a) * (r * 0.92), cy_cube + math.sin(a) * (r * 0.52), 1, WHITE, CM_L if k % 2 == 0 else CM_P, alpha_mul=alpha)
        frames.append(Image.fromarray(b, "RGBA"))
    return frames


def v12_06_mirror_shield(_=None) -> list[Image.Image]:
    """3 반사 보호 · 4 방패 투영 (24F, ally_feet): Translucent 3D Isometric Prism Mirror Cube shield + orbiting shards!"""
    frames = []
    for fi in range(N_FRAMES):
        u = fi / (N_FRAMES - 1)
        b = new_buf()
        alpha = clamp01(min(1.0, (fi + 1) / 2.5) * (1.0 - ease_in_quad(remap(u, 0.68, 1.0))))
        r_grow = ease_out_cubic(min(1.0, u * 2.0))
        r = lerp(11.0, 25.0, r_grow)
        draw_ring_px(b, CX96, CY_GROUND, r * 1.06, r * 0.38, 1.4, [WHITE, CM_L, GOLD], phase=u * 2.4, gaps=6, alpha_mul=alpha * 0.85)
        _draw_iso_mirror_cube(
            b, CX96, 48, r,
            c_rim_hi=WHITE, c_rim=GOLD,
            c_top=(216, 252, 255, 86),
            c_left=(116, 224, 255, 64),
            c_right=(188, 152, 252, 68),
            alpha_mul=alpha, show_back_edges=True,
        )
        for k in range(3):
            a = u * math.pi * 2.0 + k * 2.094
            draw_pixel_shard(b, CX96 + math.cos(a) * (r + 4), 48 + math.sin(a) * 10, math.degrees(a), 3.4, 2.0, WHITE, CM_L, CM_P, outline_col=INK, alpha_mul=alpha)
        frames.append(Image.fromarray(b, "RGBA"))
    return frames


def v12_07_reaper_behead(_=None) -> list[Image.Image]:
    """R1 거울 재연 · R2 사신 참수 (24F): Colossal 230-deg reaping crystal scythe sweep + shattering mirror shards!"""
    frames = []
    for fi in range(N_FRAMES):
        u = fi / (N_FRAMES - 1)
        b = new_buf()
        alpha = clamp01(1.0 - ease_in_quad(remap(u, 0.62, 1.0)))
        rx = lerp(10.0, 36.0, ease_out_cubic(min(1.0, u * 1.8)))
        draw_ring_px(b, CX96, CY_GROUND, rx, rx * 0.38, 1.6, [WHITE, GOLD, CM_L], phase=u * 3.2, alpha_mul=alpha * 0.88)
        # Colossal horizontal-diagonal 230-deg reaping decapitation sweep!
        _draw_sweeping_scythe_arc(b, CX96, CY_GROUND - 20, 34.0, 22.0, -195.0, 35.0, u, 6.2, WHITE, CM_L, CM_M, alpha_mul=alpha, draw_tip_blade=True)
        # Secondary golden-lavender inner refraction wake chasing closely behind!
        if u > 0.06:
            _draw_sweeping_scythe_arc(b, CX96, CY_GROUND - 20, 25.0, 16.0, -185.0, 25.0, remap(u, 0.06, 0.96), 3.0, WHITE, LEMON, CM_P, alpha_mul=alpha * 0.9, draw_tip_blade=False)
        # Scattering prism mirror shards kicked off along the reaping arc!
        for k in range(5):
            su = remap(u, 0.14 + k * 0.04, 1.0)
            if su > 0.0:
                a = math.radians(-145.0 + k * 42.0)
                dist = lerp(16.0, 35.0, ease_out_quad(su))
                draw_pixel_shard(b, CX96 + math.cos(a) * dist, CY_GROUND - 20 + math.sin(a) * dist * 0.65,
                                 k * 55 + su * 240, 3.2, 1.6, WHITE, CM_L if k % 2 == 0 else CM_P, GOLD, outline_col=INK, alpha_mul=alpha * (1.0 - su * 0.7))
        frames.append(Image.fromarray(b, "RGBA"))
    return frames


def v12_08_prism_mirror_node(_=None) -> list[Image.Image]:
    """R3 배치 프리즘 거울 (24F, persist=True, seamlessLoop=True): Hovering rotating prism mirror crystal!"""
    frames = []
    for fi in range(N_FRAMES):
        theta = 2.0 * math.pi * fi / N_FRAMES
        b = new_buf()
        bob = math.sin(theta) * 3.0
        rx, ry = 28.0 + 1.2 * math.sin(theta), 11.5 + 0.5 * math.sin(theta)
        _ellipse_fill(b, CX96, CY_GROUND, rx * 0.86, ry * 0.86, (68, 184, 252, 46))
        draw_ring_px(b, CX96, CY_GROUND, rx, ry, 1.5, [WHITE, CM_L, GOLD], phase=theta, gaps=6, alpha_mul=0.88)
        # Hovering faceted prism mirror crystal
        _draw_hex_mirror_pane(b, CX96, CY_GROUND - 22 + bob, 11.5, 15.5, WHITE, GOLD, (240, 255, 255, 145), (156, 244, 255, 92), alpha_mul=0.95, rot_deg=math.sin(theta) * 12)
        for k in range(4):
            a = -theta + k * math.pi * 0.5
            draw_pixel_sparkle(b, CX96 + math.cos(a) * 19, CY_GROUND - 22 + bob + math.sin(a) * 8, 2 if k % 2 == 0 else 1, WHITE, CM_P if k % 2 else CM_L, alpha_mul=0.88)
        frames.append(Image.fromarray(b, "RGBA"))
    return frames


def v12_09_kaleidoscope_end(_=None) -> list[Image.Image]:
    """V 만화경 종막 대굴절 (24F): Tri-color prism crystal pillar + diamond kaleidoscope facets & scythe arcs!"""
    frames = []
    for fi in range(N_FRAMES):
        u = fi / (N_FRAMES - 1)
        b = new_buf()
        alpha = clamp01(1.0 - ease_in_quad(remap(u, 0.64, 1.0)))
        env = math.sin(min(1.0, u * 1.32) * math.pi) ** 0.65
        rx = lerp(12.0, 38.0, ease_out_cubic(min(1.0, u * 1.8)))
        draw_ring_px(b, CX96, CY_GROUND, rx, rx * 0.38, 1.7, [WHITE, CM_L, CM_P, GOLD], phase=u * 3.2, alpha_mul=alpha * 0.90)
        _draw_pillar_t2(b, CX96, CY_GROUND, lerp(5.0, 19.0, env), 64.0, WHITE, CM_L, CM_P, GOLD, alpha_mul=alpha * (0.45 + 0.55 * env), rib_phase=-fi * 2.5)
        if env > 0.12:
            _draw_hex_mirror_pane(b, CX96, 30, 16 * env + 4, 20 * env + 4, WHITE, GOLD, (240, 255, 255, 110), (232, 172, 255, 76), alpha_mul=alpha, rot_deg=u * 60)
            _draw_diagonal_x_cut(b, CX96, 34, 30 * env + 5, 3.6 * env, WHITE, CM_L, GOLD, alpha_mul=alpha)
        for k in range(6):
            p = (u * 1.35 + k / 6.0) % 1.0
            a = k * 1.05 + u * 2.6
            draw_pixel_shard(b, CX96 + math.cos(a) * (12 + 18 * p), CY_GROUND - 8 - p * 48,
                             k * 60 + u * 220, 3.4, 1.8, WHITE, CM_L if k % 2 == 0 else CM_P, GOLD, outline_col=INK, alpha_mul=alpha * math.sin(p * math.pi))
        frames.append(Image.fromarray(b, "RGBA"))
    return frames


def v12_10_refract_mark(_=None) -> list[Image.Image]:
    """F 교체 굴절 표식 (24F): Spinning 1px-outlined Prism Eye / Causality Lens Seal (F0..F7) -> Target Lock-On Reticle Stamp (F8..F23)!"""
    def flight(b, fi, t):
        cy = CY_MID + int(round(math.sin(t * 2 * math.pi) * 1.2))
        theta = 2.0 * math.pi * t
        # Short iridescent prism trail behind the flying causality seal
        tl = new_buf()
        draw_tapered_flare(tl, 43, cy, 180, 17, 2.4, [WHITE, CM_L, CM_P, CM_M], alpha_mul=1.0)
        tl = add_outline(tl, INK, alpha_thresh=40)
        _blit_buf(b, tl, 0.85)
        # Central 1px-outlined Winged Prism Eye / Causality Refraction Lens!
        sp = new_buf()
        cx_s = 53
        # Swept golden causality wing brackets flanking top & bottom of the prism lens
        for side in (-1, 1):
            for k in range(9):
                wx = cx_s + 4 - int(round(k * 1.35))
                wy = cy + side * int(round(6.5 + 3.2 * math.sin(k / 8.0 * math.pi)))
                put(sp, wx, wy, LEMON if k <= 3 else GOLD)
                put(sp, wx, wy - side, WHITE if k <= 2 else (CM_L if side < 0 else CM_P))
        # Faceted diamond-hex prism core (solid filled, zero internal gaps!)
        for dy in range(-6, 7):
            hw = 6 - abs(dy) if abs(dy) > 2 else 6 - abs(dy) // 2
            for dx in range(-hw, hw + 1):
                if abs(dx) <= 1 and abs(dy) <= 3:
                    col = WHITE  # Vertical glowing refraction eye-slit!
                elif abs(dx) <= 2 and abs(dy) <= 1:
                    col = LEMON
                elif dy < 0:
                    col = CM_L if dx <= 0 else WHITE
                else:
                    col = CM_P if dx < 0 else CM_M
                put(sp, cx_s + dx, cy + dy, col)
        # Forward golden-white targeting needle nose
        for k in range(1, 7):
            put(sp, cx_s + 6 + k, cy, WHITE if k <= 3 else LEMON)
            if k <= 3:
                put(sp, cx_s + 6 + k, cy - 1, CM_L)
                put(sp, cx_s + 6 + k, cy + 1, CM_P)
        sp = add_outline(sp, INK, alpha_thresh=40)
        _blit_buf(b, sp, 1.0)
        # Two tiny orbiting outlined prism satellites spinning smoothly around the lens!
        for k in range(2):
            a = theta + k * math.pi
            sx = cx_s + math.cos(a) * 10.5
            sy = cy + math.sin(a) * 9.5
            draw_pixel_shard(b, sx, sy, math.degrees(a), 2.6, 1.5, WHITE, CM_L if k == 0 else CM_P, GOLD, outline_col=INK, alpha_mul=0.95)
        draw_pixel_sparkle(b, cx_s + 14, cy, 2 if fi % 2 == 0 else 1, WHITE, LEMON)

    def impact(b, fi, u):
        """Tactical Lock-On Stamp: 4 golden target reticle brackets snapping inward onto a pulsing Prism Eye!"""
        alpha = clamp01(1.0 - ease_in_quad(remap(u, 0.66, 1.0)))
        snap = ease_out_cubic(min(1.0, u * 2.6))
        br_r = lerp(24.0, 12.5, snap)  # Snaps tight onto target hitbox!
        # Subtle refracted circular lens ring
        draw_ring_px(b, CX96, CY_MID, br_r * 1.15, br_r * 1.15, 1.3, [WHITE, CM_L, CM_P], phase=u * 4.0, gaps=4, alpha_mul=alpha * 0.82)
        # 4 crisp 1px-outlined golden tactical reticle corner brackets (⌜ ⌝ ⌞ ⌟)
        sp = new_buf()
        arm = 6
        for sx in (-1, 1):
            for sy in (-1, 1):
                bx = int(round(CX96 + sx * br_r))
                by = int(round(CY_MID + sy * br_r))
                for k in range(arm):
                    put(sp, bx - sx * k, by, WHITE if k <= 1 else LEMON)
                    put(sp, bx - sx * k, by - sy, GOLD)
                    put(sp, bx, by - sy * k, WHITE if k <= 1 else LEMON)
                    put(sp, bx - sx, by - sy * k, GOLD)
        # Central faceted Prism Refraction Eye stamped in the crosshair!
        eye_r = lerp(3.0, 6.5, ease_out_cubic(min(1.0, u * 2.2)))
        for dy in range(-int(eye_r), int(eye_r) + 1):
            hw = max(0, int(round(eye_r - abs(dy) * 0.9)))
            for dx in range(-hw, hw + 1):
                col = WHITE if (abs(dx) <= 1 and abs(dy) <= 2) else (CM_L if dy <= 0 else CM_P)
                put(sp, CX96 + dx, CY_MID + dy, col)
        sp = add_outline(sp, INK, alpha_thresh=40)
        _blit_buf(b, sp, alpha)
        # Crisp cardinal refraction cross glints locking in!
        fl_env = math.sin(min(1.0, u * 1.7) * math.pi)
        if fl_env > 0.08:
            for ang in (0, 90, 180, 270):
                draw_tapered_flare(b, CX96, CY_MID, ang, 16.0 * fl_env + 4, 2.0 * fl_env, [WHITE, CM_L if ang % 180 == 0 else LEMON, CM_P], alpha_mul=alpha)

    return _draw_projectile_wrapper(flight, impact)


CAUSALITY_VFX_SPECS = [
    {"slug": "vfx_01_glass_shard", "ko": "수정 유리 파편", "en": "Crystal Glass Shard", "skills": "1-1 유리 파편 · 3 파편 칼날",
     "fps": VFX_FPS, "res": VFX_RES, "pivot": [CX96, CY_MID], "layer": "over", "anchor": "projectile_to_target", "persist": False, "impactStartFrame": 8, "pixelArt": True,
     "desc": "1px 아웃라인 프리즘 유리 파편(34px) 비행(F0~F7) + 수정 비산 착탄(F8~F23)", "fn": v12_01_glass_shard},
    {"slug": "vfx_02_prism_beam", "ko": "프리즘 수정창", "en": "Prism Crystal Spear", "skills": "1-2 프리즘 광선 · 1-3 수정창",
     "fps": VFX_FPS, "res": VFX_RES, "pivot": [CX96, CY_MID], "layer": "over", "anchor": "projectile_to_target", "persist": False, "impactStartFrame": 8, "pixelArt": True,
     "desc": "1px 아웃라인 날개형 프리즘 수정창(42px) 비행(F0~F7) + 육각 굴절 착탄(F8~F23)", "fn": v12_02_prism_beam},
    {"slug": "vfx_03_phantom_scythe_x", "ko": "환영 대낫·유리꽃 절단", "en": "Phantom Scythe Slash", "skills": "2 환영 대낫 · 2 유리꽃 절단",
     "fps": VFX_FPS, "res": VFX_RES, "pivot": [CX96, CY_GROUND], "layer": "over", "anchor": "target_hitbox_closest", "persist": False, "pixelArt": True,
     "desc": "대상 최단점을 베어 가르는 청백·은빛 수정 환영 대낫 초승달 교차 참격 (96px 24fps)", "fn": v12_03_phantom_scythe_x},
    {"slug": "vfx_04_crystal_shatter", "ko": "결정 파쇄·붕쇄", "en": "Crystal Shatter", "skills": "2 파쇄 낫 · 3 결정 파쇄 · 4 결정 붕쇄",
     "fps": VFX_FPS, "res": VFX_RES, "pivot": [CX96, CY_GROUND], "layer": "over", "anchor": "target_hitbox_closest", "persist": False, "pixelArt": True,
     "desc": "육각 거울 결정이 산산이 깨지며 8조각 수정 파편이 튀는 무력화 폭발 (96px 24fps)", "fn": v12_04_crystal_shatter},
    {"slug": "vfx_05_mirror_counter", "ko": "반사의 거울벽", "en": "Reflective Mirror Wall", "skills": "4 반사의 거울벽",
     "fps": VFX_FPS, "res": VFX_RES, "pivot": [CX96, CY_GROUND], "layer": "over", "anchor": "ally_feet", "persist": False, "pixelArt": True,
     "desc": "시전자 본인을 감싸며 정면 공격을 되받아치는 3D 정육면체 프리즘 거울벽 카운터 (96px 24fps)", "fn": v12_05_mirror_counter},
    {"slug": "vfx_06_mirror_shield", "ko": "반사·방패 투영막", "en": "Mirror Shield Projection", "skills": "3 반사 보호 · 4 방패 투영",
     "fps": VFX_FPS, "res": VFX_RES, "pivot": [CX96, CY_GROUND], "layer": "over", "anchor": "ally_feet", "persist": False, "pixelArt": True,
     "desc": "아군 발밑 위로 투영되는 황금 테두리 3D 정육면체 프리즘 거울 보호막 (96px 24fps)", "fn": v12_06_mirror_shield},
    {"slug": "vfx_07_reaper_behead", "ko": "거울 재연·사신 참수", "en": "Reaper Mirror Behead", "skills": "R1 거울의 재연 · R2 사신 투영",
     "fps": VFX_FPS, "res": VFX_RES, "pivot": [CX96, CY_GROUND], "layer": "over", "anchor": "target_hitbox_closest", "persist": False, "pixelArt": True,
     "desc": "거대한 청백 수정 사신 대낫이 대상 최단점을 참수하는 기원 폭발 (96px 24fps)", "fn": v12_07_reaper_behead},
    {"slug": "vfx_08_prism_mirror_node", "ko": "배치 프리즘 거울", "en": "Placed Prism Mirror", "skills": "R3 프리즘 배치",
     "fps": VFX_FPS, "res": VFX_RES, "pivot": [CX96, CY_GROUND], "layer": "ground", "anchor": "target_hitbox_closest", "persist": True, "seamlessLoop": True, "pixelArt": True,
     "desc": "대상 최단점 위로 24F 심리스 부유·회전하는 공중 반사 프리즘 거울 (유지)", "fn": v12_08_prism_mirror_node},
    {"slug": "vfx_09_kaleidoscope_end", "ko": "만화경 종막 대굴절", "en": "Kaleidoscope Cataclysm", "skills": "V 만화경 종막",
     "fps": VFX_FPS, "res": VFX_RES, "pivot": [CX96, CY_GROUND], "layer": "over", "anchor": "target_hitbox_closest", "persist": False, "pixelArt": True,
     "desc": "필살기 만화경 종막. 3색 굴절 빛기둥과 육각 만화경·사신 참격 대폭발 (96px 24fps)", "fn": v12_09_kaleidoscope_end},
    {"slug": "vfx_10_refract_mark", "ko": "굴절 전술 표식", "en": "Refraction Tactical Mark", "skills": "F 교체 굴절 표식",
     "fps": VFX_FPS, "res": VFX_RES, "pivot": [CX96, CY_MID], "layer": "over", "anchor": "projectile_to_target", "persist": False, "impactStartFrame": 8, "pixelArt": True,
     "desc": "1px 아웃라인 날개 프리즘 렌즈 인장 비행(F0~F7) → 대상 최단점에 황금 조준괄호·굴절 표식 각인(F8~F23)", "fn": v12_10_refract_mark},
]
