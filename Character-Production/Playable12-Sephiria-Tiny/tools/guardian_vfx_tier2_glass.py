"""
Approved Tier-2 Clean Translucent Stained-Glass (시안 2-5 · 2단계 · 밀도 40%)
Complete 8-VFX Suite for 01_guardian (수호기사 · 이지스 팔라딘)!

100% Pure Pixel Art:
  - Resolution: 96 x 96 RGBA (1:1 exact integer texel scale with 24px Sephiria Guardian, ZERO blur!)
  - Motion: 24 frames @ 24.0 fps (silky-smooth continuous eased parametric physics)
  - Visual density: Clean Tier-2 (40% density — translucent 4-petal sapphire/navy/gold glass,
    crisp gold outer rim, counter-rotating dashed cyan/lavender inner ring, 6 faceted shards)
  - Mathematically seamless 24F infinite loop on `vfx_07_dawn_citadel_glyph` (여명의 성채)
  - Seamless 8F flight loop (F0..F7) + 16F impact shatter (F8..F23) on projectiles (`vfx_03`, `vfx_05`)
"""
from __future__ import annotations

import math
import numpy as np
from PIL import Image

from build_guardian_vfx_stained5 import (
    N_FRAMES, FPS_DEFAULT, S96,
    INK, PLUM_D, VIOLET, LAVENDER, AMBER, GOLD, LEMON, CREAM, WHITE,
    NAVY_D, NAVY, SAPPH, CYAN, CYAN_W,
    clamp01, remap, ease_out_cubic, ease_out_quad, ease_in_quad, lerp, with_alpha,
    new_buf, put, add_outline, draw_disc, draw_pixel_sparkle, draw_tapered_flare,
    draw_ring_px, draw_pixel_shard, draw_stained_rose_px,
)
from build_guardian_vfx_2_5_tiers5 import (
    make_tier_impact, make_tier_glyph, make_tier_pillar,
)

VFX_RES = S96
VFX_FPS = FPS_DEFAULT
PANE_A = 0.46


def _line_px96(buf: np.ndarray, x0: int, y0: int, x1: int, y1: int, col):
    dx, dy = x1 - x0, y1 - y0
    steps = max(abs(dx), abs(dy), 1)
    for i in range(steps + 1):
        put(buf, int(round(x0 + dx * i / steps)), int(round(y0 + dy * i / steps)), col)


def _draw_t2_rose(buf: np.ndarray, cx: int, cy: int, rx: float, ry: float, rot: float, filled: bool, alpha_mul: float, inner_phase: float, cyan_mode: bool = False):
    """Exact Tier-2 Clean Translucent 4-Petal Stained-Glass Rose + counter-rotating dashed prism ring."""
    if rx < 2.0 or ry < 1.0 or alpha_mul <= 0.03:
        return
    if cyan_mode:
        core_c = (232, 254, 255, int(175 * PANE_A))
        mids = ((146, 232, 255, int(175 * PANE_A)), (72, 162, 252, int(185 * PANE_A)))
        out_c = (30, 56, 128, int(170 * PANE_A))
        r_out = [WHITE, CYAN_W, CYAN]
        r_mid = [CYAN, SAPPH]
        r_in  = [WHITE, LEMON]
        mul_c = CYAN_W
    else:
        core_c = (255, 240, 146, int(170 * PANE_A))
        mids = ((72, 162, 252, int(160 * PANE_A)), (42, 68, 142, int(175 * PANE_A)))
        out_c = (20, 30, 68, int(165 * PANE_A))
        r_out = [LEMON, GOLD]
        r_mid = [GOLD]
        r_in  = [CYAN_W, CYAN]
        mul_c = GOLD
    draw_stained_rose_px(
        buf, cx, cy, rx, ry, rot=rot, filled=filled, alpha_mul=alpha_mul * 0.88,
        core_col=core_c, mid_cols=mids, outer_col=out_c,
        ring_out_ramp=r_out, ring_mid_ramp=r_mid, ring_in_ramp=r_in,
        mullion_col=mul_c, lead_outer=None, n_sectors=4, jewel_cols=(CYAN_W, LEMON),
    )
    draw_ring_px(buf, cx, cy, rx * 0.56, ry * 0.56, 1.3, [WHITE, CYAN_W, LAVENDER] if not cyan_mode else [WHITE, LEMON, GOLD], phase=inner_phase, gaps=4, alpha_mul=alpha_mul)


def _draw_px_shield_crest(buf: np.ndarray, cx: int, cy: int, rx: float, ry: float, alpha_mul: float = 1.0):
    """
    Faithful pixel-art Stained-Glass crest of 01_guardian's official concept-art shield (`01_guardian.png`):
      - Peaked gothic ogee-arch top crown + crisp shoulder corners + tapered pointed kite bottom
      - Gold outer trim + Ivory-White inner border + top/bottom miniature gold 4-petal crosslets
      - Translucent Tier-2 sapphire-navy stained-glass inner field
      - Golden central Winged Star-Spear emblem (tall 4-point star spear + symmetrical upward angel wings)!
    """
    if rx < 5.0 or ry < 6.0 or alpha_mul <= 0.04:
        return
    x0, x1 = max(0, int(cx - rx - 2)), min(S96, int(cx + rx + 3))
    y0, y1 = max(0, int(cy - ry - 2)), min(S96, int(cy + ry + 3))

    def _shield_hw(ny: float) -> float:
        # Exact peaked-crown concave-ogee gothic kite profile from 01_guardian.png!
        if ny < -1.0 or ny > 1.0:
            return 0.0
        if ny < -0.42:
            # Tall sharp top peak -> graceful INWARD concave ogee scallop -> sharp flared shoulder corners!
            u = (ny + 1.0) / 0.58  # 0 at apex -> 1 at shoulder corner
            return max(0.08, 0.98 * (u ** 0.95) - 0.14 * math.sin(u * math.pi))
        else:
            # Long elegant gothic kite taper from flared shoulder (-0.42) to sharp pointed bottom (+1.0)
            u = (ny + 0.42) / 1.42
            return max(0.0, 0.98 * (1.0 - (u ** 1.38)))

    for y in range(y0, y1):
        ny = (y - cy) / max(ry, 1.0)
        hw = _shield_hw(ny)
        if hw <= 0.01:
            continue
        for x in range(x0, x1):
            nx = (x - cx) / max(rx, 1.0)
            ax = abs(nx)
            if ax > hw:
                continue
            # Normalized interior ratio (0 at center, 1 at outer edge)
            edge_r = ax / max(hw, 0.01)
            # Also account for vertical apex/tip distance so top & bottom borders stay even!
            v_edge = max(0.0, (-ny - 0.78) / 0.22, (ny - 0.80) / 0.20)
            d_rim = max(edge_r, v_edge)

            if d_rim >= 0.88:
                # Crisp gilded outer rim (bright lemon-gold on upper-left catchlight)
                col = LEMON if (ny < -0.15 or nx < -0.3) else GOLD
                put(buf, x, y, with_alpha(col, alpha_mul))
            elif d_rim >= 0.69:
                # Signature Ivory-White inner border with subtle gold inner pinstripe!
                if d_rim <= 0.74:
                    put(buf, x, y, with_alpha(GOLD, alpha_mul * 0.92))
                else:
                    put(buf, x, y, with_alpha(CREAM if ny < 0.2 else (228, 236, 248, 255), alpha_mul * 0.96))
            else:
                # Translucent Tier-2 sapphire-navy stained-glass interior field (46% density!)
                sheen = (nx - ny) > -0.15
                c = (72, 162, 252, int(148 * alpha_mul)) if (sheen and (ax < 0.45)) else (36, 62, 138, int(162 * alpha_mul))
                put(buf, x, y, c)

    # Top & Bottom miniature golden 4-petal crosslets on the ivory border!
    for py_n in (-0.82, 0.82):
        py_c = int(round(cy + ry * py_n))
        draw_pixel_sparkle(buf, cx, py_c, 1, LEMON, GOLD, alpha_mul=alpha_mul)

    # Center Emblem: Golden Winged Star-Spear (exact 01_guardian.png motif!)
    # 1) Central vertical golden spear shaft + top 4-point star + bottom diamond star
    y_s0 = int(round(cy - ry * 0.48))
    y_s1 = int(round(cy + ry * 0.46))
    for y in range(y_s0, y_s1 + 1):
        put(buf, cx, y, with_alpha(WHITE if y < cy - ry * 0.15 else LEMON, alpha_mul))
        if abs(y - (cy - ry * 0.24)) <= max(1, int(ry * 0.08)):
            # Upper 4-point star flare
            w_st = max(2, int(round(rx * 0.24 * (1.0 - abs(y - (cy - ry * 0.24)) / max(1.0, ry * 0.14)))))
            for dx in range(-w_st, w_st + 1):
                put(buf, cx + dx, y, with_alpha(WHITE if abs(dx) <= 1 else LEMON, alpha_mul))
        elif abs(y - (cy + ry * 0.28)) <= max(1, int(ry * 0.06)):
            # Lower small diamond star
            put(buf, cx - 1, y, with_alpha(GOLD, alpha_mul))
            put(buf, cx + 1, y, with_alpha(GOLD, alpha_mul))
        elif cy - ry * 0.22 <= y <= cy + ry * 0.26:
            put(buf, cx - 1, y, with_alpha(GOLD, alpha_mul * 0.85))
            put(buf, cx + 1, y, with_alpha(GOLD, alpha_mul * 0.85))

    # 2) Symmetrical sweeping upward-curved golden angel wings flanking the star-spear!
    for side in (-1, 1):
        for feather, f_off, f_len in [(0, -0.02, 0.44), (1, 0.12, 0.36), (2, 0.24, 0.26)]:
            steps = max(4, int(round(rx * f_len)))
            for k in range(2, steps + 1):
                u = k / max(steps, 1)
                fx = cx + side * int(round(rx * (0.14 + f_len * u)))
                fy = cy + int(round(ry * (f_off - 0.24 * (u ** 1.25) + 0.06 * feather)))
                put(buf, fx, fy, with_alpha(LEMON if (feather == 0 or u > 0.6) else GOLD, alpha_mul))
                if feather < 2:
                    put(buf, fx, fy + 1, with_alpha(GOLD, alpha_mul * 0.9))


def _draw_px_heaven_sword(buf: np.ndarray, cx: int, tip_y: float, alpha_mul: float = 1.0):
    """Crisp Tier-2 Clean Pixel-Art Stained-Glass Cathedral Greatsword pointing down (96x96)."""
    if alpha_mul <= 0.04:
        return
    # Blade from y = tip_y - 42 to tip_y
    y_top = int(round(tip_y - 44))
    y_tip = int(round(tip_y))
    for y in range(max(0, y_top), min(S96, y_tip + 1)):
        dy = y_tip - y  # 0 at tip, 44 at guard
        bw = max(1, int(round(6.2 * (dy / 12.0)))) if dy < 12 else 6
        for dx in range(-bw, bw + 1):
            ad = abs(dx)
            if ad == bw:
                c = GOLD if dy > 6 else WHITE
            elif ad <= 1:
                c = WHITE
            elif dx < 0:
                c = (146, 232, 255, int(215 * alpha_mul)) if (dy // 4) % 2 == 0 else (232, 254, 255, int(215 * alpha_mul))
            else:
                c = (72, 162, 252, int(195 * alpha_mul)) if (dy // 4) % 2 == 0 else (156, 98, 238, int(180 * alpha_mul))
            put(buf, cx + dx, y, with_alpha(c, alpha_mul) if len(c) == 4 and c[3] == 255 else c)
    # Ornate winged golden crossguard at y = y_top - 1
    gy = y_top
    for dx in range(-15, 16):
        lift = int(round((abs(dx) / 15.0) ** 1.5 * 3.0))
        put(buf, cx + dx, gy - lift, with_alpha(LEMON if abs(dx) < 6 else GOLD, alpha_mul))
        if abs(dx) < 12:
            put(buf, cx + dx, gy - lift + 1, with_alpha(GOLD, alpha_mul))
    # Grip + Pommel diamond
    for y in range(max(0, gy - 11), max(0, gy)):
        put(buf, cx, y, with_alpha(GOLD, alpha_mul))
        put(buf, cx - 1, y, with_alpha(NAVY, alpha_mul))
        put(buf, cx + 1, y, with_alpha(NAVY, alpha_mul))
    draw_disc(buf, cx, gy - 12, 2.2, with_alpha(LEMON, alpha_mul))
    put(buf, cx, gy - 12, with_alpha(WHITE, alpha_mul))
    # Center cyan gem in crossguard
    draw_disc(buf, cx, gy, 1.8, with_alpha(CYAN_W, alpha_mul))


# ==============================================================================
# 8 Guardian VFX Functions (Tier-2 Clean Stained-Glass · 96x96 · 24F @ 24fps)
# ==============================================================================

vfx_01_dawn_cross_burst = make_tier_impact(2)
vfx_07_dawn_citadel_glyph = make_tier_glyph(2)
vfx_08_first_dawn_pillar = make_tier_pillar(2)


def vfx_02_shield_slam_impact() -> list[Image.Image]:
    """2-1 방패 연격 · 3-3 심판 강타: Tier-2 Clean Ground Stained-Glass Slam + Golden Fissures + 6 Shards."""
    cx, cy = 48.0, 70.0
    fissures = [(-1.0, 0.16), (-0.75, -0.46), (0.78, -0.42), (1.0, 0.20), (0.50, 0.65), (-0.48, 0.62)]
    fs = []
    for fi in range(N_FRAMES):
        t = fi / (N_FRAMES - 1)
        u = ease_out_cubic(t)
        b = new_buf()
        # 1. Ground translucent 4-petal bastion seal + counter-rotating cyan shock ring
        if t < 0.84:
            gu = ease_out_cubic(remap(t, 0.0, 0.78))
            ga = 1.0 - ease_in_quad(remap(t, 0.42, 0.84))
            _draw_t2_rose(b, int(cx), int(cy), lerp(14.0, 35.0, gu), lerp(5.0, 13.0, gu), rot=0.2 + t * 0.7, filled=(t < 0.36), alpha_mul=ga, inner_phase=-t * 4.5)
        # 2. Glowing golden pixel ground fissures radiating cleanly
        if t < 0.70:
            fa = 1.0 - ease_in_quad(remap(t, 0.30, 0.70))
            fl = lerp(11.0, 30.0, ease_out_cubic(remap(t, 0.0, 0.34)))
            for vx, vy in fissures:
                x1, y1 = int(round(cx + vx * fl)), int(round(cy + vy * fl * 0.42))
                _line_px96(b, int(cx), int(cy), x1, y1, with_alpha(GOLD, fa))
                _line_px96(b, int(cx), int(cy), int(round(cx + vx * fl * 0.55)), int(round(cy + vy * fl * 0.24)), with_alpha(WHITE, fa))
        # 3. Clean horizontal slam flash
        if t < 0.44:
            su = ease_out_quad(remap(t, 0.0, 0.16))
            sa = 1.0 - ease_in_quad(remap(t, 0.18, 0.44))
            draw_tapered_flare(b, cx, cy - 2, 0, 32.0 * su, 3.2 * sa, [WHITE, LEMON, GOLD], alpha_mul=sa)
            draw_tapered_flare(b, cx, cy - 2, 180, 32.0 * su, 3.2 * sa, [WHITE, LEMON, GOLD], alpha_mul=sa)
            draw_tapered_flare(b, cx, cy - 2, -90, 20.0 * su, 2.8 * sa, [WHITE, CYAN_W, LAVENDER], alpha_mul=sa * 0.9)
            draw_disc(b, cx, cy - 2, 4.4 * sa, with_alpha(WHITE, sa))
        # 4. 6 upward-erupting stained-glass shards + subtle sparkles
        if t >= 0.04:
            su = ease_out_cubic(remap(t, 0.04, 0.96))
            fa = 1.0 - ease_in_quad(remap(t, 0.62, 0.96))
            for idx in range(6):
                side = -1.0 if idx % 2 == 0 else 1.0
                sx = cx + side * (7.0 + (idx // 2) * 8.5) * (0.35 + 0.75 * su)
                sy = cy - (24.0 + (idx % 3) * 8.0) * math.sin(min(1.0, su * 1.15) * math.pi * 0.72) + 6.0 * (su ** 2.1)
                spin = side * (45.0 + 160.0 * su) + idx * 28.0
                sz = lerp(4.0, 1.8, su)
                if idx % 3 == 0:
                    draw_pixel_shard(b, sx, sy, spin, sz, sz * 0.55, WHITE, CYAN_W, SAPPH, None, alpha_mul=fa)
                elif idx % 3 == 1:
                    draw_pixel_shard(b, sx, sy, spin, sz, sz * 0.55, WHITE, LEMON, GOLD, None, alpha_mul=fa)
                else:
                    draw_pixel_shard(b, sx, sy, spin, sz, sz * 0.55, WHITE, LAVENDER, VIOLET, None, alpha_mul=fa)
                if idx % 3 == 0:
                    draw_pixel_sparkle(b, sx, sy, 1, WHITE, CYAN_W, alpha_mul=fa)
        fs.append(Image.fromarray(b, "RGBA"))
    return fs


def vfx_03_sword_wave_proj() -> list[Image.Image]:
    """2-2 성검 파동 검기 (pivot (48, 48)): F0..F7 clean stained-glass crescent flight -> F8..F23 shatter burst!"""
    cx, cy = 48.0, 48.0
    fs = []
    # Part 1: Seamless 8F flight loop (facing right!) with crisp 1px dark INK outline!
    for fi in range(8):
        p = fi / 8.0
        tau = 2.0 * math.pi * p
        b = new_buf()
        # Trailing dashed cyan/lavender counter-arc behind outlined blade
        draw_ring_px(b, cx - 2, cy, 18.0, 21.0, 1.1, [CYAN_W, LAVENDER], phase=-tau, gaps=6, alpha_mul=0.55)
        # Main clean golden-sapphire stained-glass crescent wave wrapped in crisp 1px INK outline
        sp = new_buf()
        for dy in range(-21, 22):
            ny = dy / 21.0
            if abs(ny) > 1.0:
                continue
            arch = (1.0 - ny * ny) * 14.0
            thick = max(2, int(round((1.0 - ny * ny * 0.72) * 6.5)))
            for k in range(thick):
                px = int(round(cx + 8.0 + arch - k))
                py = int(round(cy + dy))
                if k == 0:
                    col = WHITE
                elif k == 1:
                    col = LEMON
                elif k <= 3:
                    band = int((dy + 24 + fi * 2) // 6) % 3
                    col = [(146, 232, 255, 255), (252, 202, 68, 255), (204, 168, 255, 255)][band]
                else:
                    col = SAPPH
                put(sp, px, py, col)
        sp = add_outline(sp, INK, alpha_thresh=40)
        yy, xx = np.nonzero(sp[:, :, 3] > 0)
        for y, x in zip(yy, xx):
            put(b, int(x), int(y), tuple(int(v) for v in sp[y, x]))
        # 3 trailing outlined pixel crystal glints
        for idx in range(3):
            u = (p + idx / 3.0) % 1.0
            env = math.sin(u * math.pi)
            sx = cx + 8.0 - 36.0 * u
            sy = cy + (-13.0 + idx * 13.0)
            draw_pixel_shard(b, sx, sy, 0.0, 2.8, 1.5, WHITE, CYAN_W if idx % 2 == 0 else LEMON, SAPPH if idx % 2 == 0 else GOLD, INK, alpha_mul=env)
        fs.append(Image.fromarray(b, "RGBA"))

    # Part 2: 16F impact cleave shatter (F8..F23)
    for j in range(16):
        t = j / 15.0
        u = ease_out_cubic(t)
        b = new_buf()
        if t < 0.62:
            ru = ease_out_cubic(remap(t, 0.0, 0.45))
            ra = 1.0 - ease_in_quad(remap(t, 0.22, 0.62))
            _draw_t2_rose(b, int(cx), int(cy), lerp(9.0, 24.0, ru), lerp(11.0, 27.0, ru), rot=t * 2.2, filled=(t < 0.34), alpha_mul=ra, inner_phase=-t * 5.0)
        if t < 0.52:
            sa = 1.0 - ease_in_quad(remap(t, 0.14, 0.52))
            draw_tapered_flare(b, cx, cy, -90, lerp(18.0, 34.0, u), 3.6 * sa, [WHITE, LEMON, GOLD], alpha_mul=sa)
            draw_tapered_flare(b, cx, cy, 90,  lerp(18.0, 34.0, u), 3.6 * sa, [WHITE, LEMON, GOLD], alpha_mul=sa)
            draw_tapered_flare(b, cx, cy, 0,   lerp(14.0, 26.0, u), 2.6 * sa, [WHITE, CYAN_W, LAVENDER], alpha_mul=sa)
            draw_tapered_flare(b, cx, cy, 180, lerp(14.0, 26.0, u), 2.6 * sa, [WHITE, CYAN_W, LAVENDER], alpha_mul=sa)
            draw_disc(b, cx, cy, 4.6 * sa, with_alpha(WHITE, sa))
        fa = 1.0 - ease_in_quad(remap(t, 0.56, 0.98))
        for idx in range(6):
            a = -100.0 + idx * 40.0
            rad = 9.0 + (22.0 + (idx % 2) * 6.0) * u
            sx, sy = cx + rad * math.cos(math.radians(a)), cy + rad * math.sin(math.radians(a))
            sz = lerp(4.0, 1.8, u)
            draw_pixel_shard(b, sx, sy, a + 90 * u, sz, sz * 0.54, WHITE, CYAN_W if idx % 3 == 0 else (LEMON if idx % 3 == 1 else LAVENDER), SAPPH if idx % 3 == 0 else (GOLD if idx % 3 == 1 else VIOLET), None, alpha_mul=fa)
            if idx % 2 == 0:
                draw_pixel_sparkle(b, sx, sy, 1, WHITE, CYAN_W, alpha_mul=fa)
        fs.append(Image.fromarray(b, "RGBA"))
    return fs


def vfx_04_judgment_heaven_sword() -> list[Image.Image]:
    """2-3 심판 연격: Clean Overhead Stained-Glass Portal -> Pixel Crystal Cathedral Greatsword Plunge!"""
    cx, cy = 48.0, 70.0
    fs = []
    for fi in range(N_FRAMES):
        t = fi / (N_FRAMES - 1)
        b = new_buf()
        tip_y = lerp(24.0, cy + 1.0, ease_in_quad(remap(t, 0.0, 0.21)))
        imp_u = ease_out_cubic(remap(t, 0.18, 0.96))

        # Overhead portal ring
        p_s = lerp(0.45, 1.0, ease_out_quad(remap(t, 0.0, 0.14))) * (1.0 - ease_in_quad(remap(t, 0.56, 0.88)))
        if p_s > 0.05:
            _draw_t2_rose(b, int(cx), 14, 20.0 * p_s, 7.0 * p_s, rot=t * 2.2, filled=(t < 0.45), alpha_mul=p_s, inner_phase=-t * 4.0)

        # Ground stained-glass judgment seal on sword impact
        if t >= 0.16:
            ga = 1.0 - ease_in_quad(remap(t, 0.62, 0.98))
            _draw_t2_rose(b, int(cx), int(cy), lerp(12.0, 34.0, imp_u), lerp(4.5, 12.5, imp_u), rot=-t * 1.6, filled=(t < 0.54), alpha_mul=ga, inner_phase=t * 4.5)

        # Crisp Pixel-Art Stained-Glass Cathedral Greatsword!
        sw_a = lerp(0.65, 1.0, ease_out_quad(remap(t, 0.0, 0.12))) * (1.0 - ease_in_quad(remap(t, 0.60, 0.92)))
        if sw_a > 0.04:
            recoil = 1.8 * math.sin(remap(t, 0.21, 0.36) * math.pi) if 0.21 <= t <= 0.36 else 0.0
            _draw_px_heaven_sword(b, int(cx), tip_y - recoil, alpha_mul=sw_a)

        # Impact horizontal flare + 6 rising crystal shards!
        if t >= 0.18:
            fl = clamp01(remap(t, 0.18, 0.24)) * (1.0 - ease_in_quad(remap(t, 0.26, 0.56)))
            if fl > 0.04:
                draw_tapered_flare(b, cx, cy - 2, 0, 34.0 * fl, 3.0 * fl, [WHITE, LEMON, GOLD], alpha_mul=fl)
                draw_tapered_flare(b, cx, cy - 2, 180, 34.0 * fl, 3.0 * fl, [WHITE, LEMON, GOLD], alpha_mul=fl)
                draw_disc(b, cx, cy - 2, 4.2 * fl, with_alpha(WHITE, fl))
            fa = 1.0 - ease_in_quad(remap(t, 0.64, 0.98))
            for idx in range(6):
                a = idx * 60.0 + 25.0
                rad = 8.0 + (22.0 + (idx % 2) * 6.0) * imp_u
                sx = cx + rad * math.cos(math.radians(a))
                sy = cy + rad * 0.38 * math.sin(math.radians(a)) - (16.0 + (idx % 3) * 8.0) * imp_u + 6.0 * (imp_u ** 2.1)
                sz = lerp(3.8, 1.8, imp_u)
                draw_pixel_shard(b, sx, sy, a + 140 * imp_u, sz, sz * 0.55, WHITE, CYAN_W if idx % 3 == 0 else (LEMON if idx % 3 == 1 else LAVENDER), SAPPH if idx % 3 == 0 else (GOLD if idx % 3 == 1 else VIOLET), None, alpha_mul=fa)
                if idx % 3 == 0:
                    draw_pixel_sparkle(b, sx, sy, 1, WHITE, CYAN_W, alpha_mul=fa)
        fs.append(Image.fromarray(b, "RGBA"))
    return fs


def vfx_05_light_spear_proj() -> list[Image.Image]:
    """
    3-1 빛창 투사체 & 관통 (pivot (48, 48)):
      - F0..F7  (8F seamless flight loop): Compact (~38px), high-detail 1px dark-outlined stained-glass javelin!
      - F8..F23 (16F pierce impact): Compact Tier-2 Clean Stained-Glass burst matching `vfx_01_dawn_cross_burst` DNA!
    """
    cx, cy = 48.0, 48.0
    iy = int(cy)
    fs = []
    # Part 1: Compact (~38px, x: 29..68) high-detail outlined Light Spear flight loop!
    for fi in range(8):
        p = fi / 8.0
        b = new_buf()
        # 1. Delicate compact sliding sonic prism rings behind spear (scaled cleanly to the compact spear!)
        for ridx in range(2):
            u = (p + ridx * 0.5) % 1.0
            rx_c = 58.0 - 28.0 * u
            draw_ring_px(b, rx_c, cy, 2.0 + 1.0 * u, 4.5 + 4.5 * u, 1.1,
                         [WHITE, CYAN_W, LAVENDER] if ridx == 0 else [WHITE, LEMON, GOLD],
                         gaps=0, alpha_mul=math.sin(u * math.pi) * 0.82)

        # 2. Compact, richly detailed Light Spear body on isolated buffer for crisp 1px INK outline!
        sp = new_buf()
        # Refined tail diamond pommel (x: 29..33)
        put(sp, 29, iy, LEMON)
        for dx, col in [(30, WHITE), (31, LEMON), (32, GOLD)]:
            put(sp, dx, iy, col)
            put(sp, dx, iy - 1, LEMON if dx == 31 else GOLD)
            put(sp, dx, iy + 1, GOLD if dx == 31 else AMBER)
        # Sleek gilded spear shaft (x: 33..54) with 2 ornate dark-navy/gold grip rings!
        for x in range(33, 55):
            if x in (39, 46):
                put(sp, x, iy - 1, GOLD)
                put(sp, x, iy, NAVY)
                put(sp, x, iy + 1, GOLD)
            else:
                put(sp, x, iy - 1, CREAM if x > 42 else LEMON)
                put(sp, x, iy, WHITE if x > 40 else LEMON)
                put(sp, x, iy + 1, GOLD if x > 38 else AMBER)
        # Compact curved cathedral winged guard (x: 49..55, ±6px — mirrors Guardian's sword guard!)
        for dy_s in (-1, 1):
            for k in range(1, 7):
                wx = 55 - int(round(k * 0.85))
                wy = iy + dy_s * k
                put(sp, wx, wy, LEMON if k <= 3 else GOLD)
                if k <= 5:
                    put(sp, wx - 1, wy, GOLD if k <= 3 else AMBER)
        # Leaf-shaped faceted stained-glass crystal spearhead (x: 55..68, 14px long x ±3.5px wide!)
        head_profile = [
            (55, 1), (56, 2), (57, 3), (58, 3), (59, 3), (60, 3),
            (61, 2), (62, 2), (63, 2), (64, 1), (65, 1), (66, 1), (67, 0), (68, 0),
        ]
        for hx, hh in head_profile:
            put(sp, hx, iy, WHITE)
            for d in range(1, hh + 1):
                # Upper facet: luminous cyan-white catchlight; Lower facet: deep sapphire + lavender glint
                put(sp, hx, iy - d, WHITE if (d == 1 and hx >= 60) else (CYAN_W if d <= 2 else CYAN))
                put(sp, hx, iy + d, CYAN if (d == 1 and hx >= 62) else (LAVENDER if (d == 1 and hx in (58, 59)) else (SAPPH if d <= 2 else NAVY)))
        # Tiny gilded root collar & central cyan jewel at (54, iy)
        put(sp, 54, iy - 1, LEMON); put(sp, 54, iy + 1, GOLD)
        put(sp, 54, iy, CYAN_W); put(sp, 55, iy, WHITE)

        # Apply crisp 1px dark weapon outline matching Guardian's sword & shield!
        sp = add_outline(sp, INK, alpha_thresh=40, thick=1)
        fg_mask = sp[:, :, 3] > 0
        b[fg_mask] = sp[fg_mask]

        # Subtle trailing speed sparks behind tail pommel
        for k in range(1, 4):
            put(b, 27 - k * 2, iy, with_alpha(CYAN_W if (fi + k) % 2 == 0 else LEMON, 0.80 - k * 0.20))
        fs.append(Image.fromarray(b, "RGBA"))

    # Part 2: 16F Compact Tier-2 Pierce Burst (F8..F23) — unified with vfx_01_dawn_cross_burst style!
    for j in range(16):
        t = j / 15.0
        u = ease_out_cubic(t)
        b = new_buf()
        # 1. Compact circular Tier-2 4-petal stained-glass ring (exact same grammar as vfx_01, ~55% scale!)
        if t < 0.62:
            ru = ease_out_quad(remap(t, 0.0, 0.42))
            ra = 1.0 - ease_in_quad(remap(t, 0.24, 0.62))
            r_c = lerp(6.0, 15.0, ru)
            _draw_t2_rose(b, int(cx), int(cy), r_c, r_c, rot=t * 1.8, filled=(t < 0.30), alpha_mul=ra * 0.90, inner_phase=-t * 4.2)
        # 2. Clean compact 4+4 star flare (gold cardinal + cyan/lavender diagonal — exact vfx_01 sibling!)
        if t < 0.50:
            su = ease_out_quad(remap(t, 0.0, 0.18))
            sa = 1.0 - ease_in_quad(remap(t, 0.16, 0.50))
            for a, L in [(0, 20.0), (180, 14.0), (-90, 15.0), (90, 15.0)]:
                draw_tapered_flare(b, cx, cy, a, L * su, 2.4 * sa, [WHITE, LEMON, GOLD], alpha_mul=sa)
            for a in (45, 135, 225, 315):
                draw_tapered_flare(b, cx, cy, a, 9.5 * su, 1.3 * sa, [WHITE, CYAN_W, LAVENDER], alpha_mul=sa * 0.85)
            draw_disc(b, cx, cy, 3.2 * sa, with_alpha(WHITE, sa))
        # 3. Only 4 small crisp flying stained-glass shards + subtle 1px sparkles (clean, never excessive!)
        fa = 1.0 - ease_in_quad(remap(t, 0.54, 0.96))
        for idx in range(4):
            a = 35.0 + idx * 90.0 + 28.0 * u
            rad = 6.0 + 16.0 * u
            sx, sy = cx + rad * math.cos(math.radians(a)), cy + rad * math.sin(math.radians(a))
            sz = lerp(3.1, 1.5, u)
            draw_pixel_shard(b, sx, sy, a + 80 * u, sz, sz * 0.55, WHITE,
                             CYAN_W if idx % 3 == 0 else (LEMON if idx % 3 == 1 else LAVENDER),
                             SAPPH if idx % 3 == 0 else (GOLD if idx % 3 == 1 else VIOLET), None, alpha_mul=fa)
            if idx % 2 == 0:
                draw_pixel_sparkle(b, sx, sy, 1, WHITE, CYAN_W, alpha_mul=fa * 0.9)
        fs.append(Image.fromarray(b, "RGBA"))
    return fs


def vfx_06_counter_impact() -> list[Image.Image]:
    """4 심판의 방패치기: Clean Sapphire Stained-Glass Aegis Kite-Shield Crest Flash + Double Counter Rings!"""
    cx, cy = 48.0, 54.0
    fs = []
    for fi in range(N_FRAMES):
        t = fi / (N_FRAMES - 1)
        u = ease_out_cubic(t)
        b = new_buf()
        # Double concentric counter-stagger rings (sapphire outer + gold inner dashed!)
        if t < 0.78:
            ru = ease_out_cubic(remap(t, 0.0, 0.74))
            ra = 1.0 - ease_in_quad(remap(t, 0.36, 0.78))
            draw_ring_px(b, cx, cy, lerp(10.0, 34.0, ru), lerp(10.0, 34.0, ru), 1.8, [WHITE, CYAN_W, SAPPH], gaps=0, alpha_mul=ra)
            draw_ring_px(b, cx, cy, lerp(7.0, 25.0, ru), lerp(7.0, 25.0, ru), 1.4, [WHITE, LEMON, GOLD], phase=-t * 5.0, gaps=4, alpha_mul=ra)
        # Clean translucent pixel stained-glass Aegis Kite-Shield Crest!
        if t < 0.56:
            su = ease_out_cubic(remap(t, 0.0, 0.24))
            sa = 1.0 - ease_in_quad(remap(t, 0.24, 0.56))
            _draw_px_shield_crest(b, int(cx), int(cy), lerp(9.0, 17.5, su), lerp(11.0, 21.0, su), alpha_mul=sa)
        # Crisp cyan-gold diamond parry cross flare!
        if t < 0.46:
            su = ease_out_quad(remap(t, 0.0, 0.16))
            sa = 1.0 - ease_in_quad(remap(t, 0.18, 0.46))
            for a, L, ramp in [
                (0, 34.0, [WHITE, CYAN_W, CYAN]), (180, 34.0, [WHITE, CYAN_W, CYAN]),
                (-90, 34.0, [WHITE, LEMON, GOLD]), (90, 30.0, [WHITE, LEMON, GOLD]),
            ]:
                draw_tapered_flare(b, cx, cy, a, L * su, 3.2 * sa, ramp, alpha_mul=sa)
            draw_disc(b, cx, cy, 4.6 * sa, with_alpha(WHITE, sa))
        # 6 sapphire/gold mirror-glass shards
        if t >= 0.10:
            su = ease_out_cubic(remap(t, 0.10, 0.96))
            fa = 1.0 - ease_in_quad(remap(t, 0.62, 0.96))
            for idx in range(6):
                a = idx * 60.0 + 30.0 + 36.0 * su
                rad = 9.0 + 25.0 * su
                sx, sy = cx + rad * math.cos(math.radians(a)), cy + rad * math.sin(math.radians(a))
                sz = lerp(4.0, 1.8, su)
                draw_pixel_shard(b, sx, sy, a + 120 * su, sz, sz * 0.54, WHITE, CYAN_W if idx % 3 != 2 else LEMON, SAPPH if idx % 3 != 2 else GOLD, None, alpha_mul=fa)
                if idx % 2 == 0:
                    draw_pixel_sparkle(b, sx, sy, 1, WHITE, CYAN_W, alpha_mul=fa)
        fs.append(Image.fromarray(b, "RGBA"))
    return fs


TIER2_GLASS_VFX_SPECS = [
    {
        "slug": "vfx_01_dawn_cross_burst",
        "ko": "십자 여명 폭발", "en": "Dawn Cross Burst",
        "skills": "1-3 여명의 검격",
        "desc": "2단계 클린 스테인드글라스(96×96·24fps): 4엽 투과 장미창 + 반시계 시안 링 + 성광 + 유리 파편 6개",
        "fn": vfx_01_dawn_cross_burst, "fps": VFX_FPS, "pivot": [48, 70], "peakFrame": 4,
        "layer": "over", "anchor": "target_hitbox_closest", "persist": False, "seamlessLoop": False,
    },
    {
        "slug": "vfx_02_shield_slam_impact",
        "ko": "방패·심판 지면 충격파", "en": "Shield Slam Impact",
        "skills": "2-1 방패 연격 · 3-3 심판 강타",
        "desc": "2단계 클린 스테인드글라스(96×96·24fps): 투과 4엽 성채 낙인 + 성광 균열 + 유리 파편 6개 분출",
        "fn": vfx_02_shield_slam_impact, "fps": VFX_FPS, "pivot": [48, 70], "peakFrame": 4,
        "layer": "over", "anchor": "target_hitbox_closest", "persist": False, "seamlessLoop": False,
    },
    {
        "slug": "vfx_03_sword_wave_proj",
        "ko": "성검 파동 검기", "en": "Holy Sword Wave Projectile",
        "skills": "2-2 성검 파동",
        "desc": "2단계 클린 스테인드글라스(96×96·24fps): F0~F7 투과 초승달 검기 비행 → F8~F23 4엽 장미창 파쇄",
        "fn": vfx_03_sword_wave_proj, "fps": VFX_FPS, "pivot": [48, 48], "peakFrame": 10,
        "layer": "over", "anchor": "projectile_to_target", "persist": False, "seamlessLoop": False, "impactStartFrame": 8,
    },
    {
        "slug": "vfx_04_judgment_heaven_sword",
        "ko": "천상 심판검 강타", "en": "Heavenly Judgment Sword",
        "skills": "2-3 심판 연격",
        "desc": "2단계 클린 스테인드글라스(96×96·24fps): 상단 포털 → 도트 크리스탈 심판 대검 강하·낙인 폭발",
        "fn": vfx_04_judgment_heaven_sword, "fps": VFX_FPS, "pivot": [48, 70], "peakFrame": 6,
        "layer": "over", "anchor": "target_hitbox_closest", "persist": False, "seamlessLoop": False,
    },
    {
        "slug": "vfx_05_light_spear_proj",
        "ko": "빛창 투사체 & 관통", "en": "Light Spear Projectile",
        "skills": "3-1 빛창 투척",
        "desc": "2단계 클린 스테인드글라스(96×96·24fps): F0~F7 콤팩트 1px 아웃라인 빛창 → F8~F23 십자 여명 통일 콤팩트 관통",
        "fn": vfx_05_light_spear_proj, "fps": VFX_FPS, "pivot": [48, 48], "peakFrame": 10,
        "layer": "over", "anchor": "projectile_to_target", "persist": False, "seamlessLoop": False, "impactStartFrame": 8,
    },
    {
        "slug": "vfx_06_counter_impact",
        "ko": "카운터 방패 충격", "en": "Counter Bash Impact",
        "skills": "4 심판의 방패치기",
        "desc": "2단계 클린 스테인드글라스(96×96·24fps): 원화 고딕 날개 방패 문장 플래시 + 이중 역회전 그로기 링",
        "fn": vfx_06_counter_impact, "fps": VFX_FPS, "pivot": [48, 54], "peakFrame": 4,
        "layer": "over", "anchor": "target_hitbox_closest", "persist": False, "seamlessLoop": False,
    },
    {
        "slug": "vfx_07_dawn_citadel_glyph",
        "ko": "여명의 성채 수호 문양", "en": "Dawn Citadel Glyph",
        "skills": "R1 여명의 성채",
        "desc": "2단계 클린 스테인드글라스(96×96·24fps): 아군(본인) 발밑 지면에 즉시 설치되는 24F 무이음 투과 4엽 성채",
        "fn": vfx_07_dawn_citadel_glyph, "fps": VFX_FPS, "pivot": [48, 70], "peakFrame": 8,
        "layer": "ground", "anchor": "ally_feet", "persist": True, "seamlessLoop": True,
    },
    {
        "slug": "vfx_08_first_dawn_pillar",
        "ko": "첫 번째 아침 천상 빛기둥", "en": "First Dawn Sky Pillar",
        "skills": "V 첫 번째 아침의 성역",
        "desc": "2단계 클린 스테인드글라스(96×96·24fps): 슬림 성광·시안 빛기둥 + 4엽 상하 포털 + 상승 링 1개",
        "fn": vfx_08_first_dawn_pillar, "fps": VFX_FPS, "pivot": [48, 70], "peakFrame": 6,
        "layer": "over", "anchor": "target_hitbox_closest", "persist": False, "seamlessLoop": False,
    },
]
