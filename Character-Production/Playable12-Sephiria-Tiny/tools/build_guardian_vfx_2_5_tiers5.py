"""
Build 5 Quality / Visual-Density Tiers (Tier 1 Minimal -> Tier 5 Full 2-5)
of Pure Pixel-Art (96x96 · 1:1 Integer Texel · ZERO Blur · 24F @ 24fps)
Style 2-5 (`05_celestial_kaleidoscope` — Dual Counter-Rotating Stained-Glass Kaleidoscope)
for 01_guardian (수호기사 · 이지스 팔라딘)!

5-Tier Visual Density & Readability Ladder (all 96x96 pure pixel art, 24F @ 24fps):
  - Tier 1 (20%): 01_tier1_minimal    — 미니멀 성좌 라인 (초간결 · 보스장판/파티전 100% 시인성)
  - Tier 2 (40%): 02_tier2_clean      — 클린 투과 글라스 (절제된 반투명 스테인드글라스 · 실전 쾌적형)
  - Tier 3 (60%): 03_tier3_balanced   — 밸런스 만화경 (이중 역회전 핵심 매력 + 과밀 정돈 · 스윗스팟)
  - Tier 4 (80%): 04_tier4_rich       — 리치 프리즘 만화경 (풍부한 납선·격자 빛기둥 · 하이디테일)
  - Tier 5 (100%): 05_tier5_full      — 풀 만화경 맥스 (기존 시안 2-5 원형 100% 기준선)

Outputs to:
  Character-Production/Playable12-Sephiria-Tiny/01_guardian/VFX-2-5-Tiers5/
"""
from __future__ import annotations

import json
import math
import shutil
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw

from build_guardian_vfx_stained5 import (
    GUARD_ROOT, N_FRAMES, FPS_DEFAULT, S96, PIVOT_96,
    INK, PLUM_D, PLUM, VIOLET, LAVENDER, GOLD, LEMON, CREAM, WHITE,
    NAVY_D, NAVY, SAPPH, CYAN, CYAN_W, KALEI_IN,
    clamp01, remap, ease_out_cubic, ease_out_quad, ease_in_quad, lerp, with_alpha,
    load_font, to_data_uri, new_buf, put, draw_disc, draw_pixel_sparkle,
    draw_tapered_flare, draw_ring_px, draw_pixel_shard, draw_stained_rose_px,
    v5_impact, v5_glyph, v5_pillar,
)

OUT_ROOT = GUARD_ROOT / "VFX-2-5-Tiers5"


def draw_kaleido_ring_minimal(
    buf: np.ndarray, cx: int, cy: int, rx: float, ry: float,
    rot_out: float, rot_in: float, alpha_mul: float = 1.0,
    outer_thick: float = 1.4, inner_thick: float = 1.1,
    n_spokes: int = 4, show_jewels: bool = True,
):
    """Ultra-clean wireframe counter-rotating stained-glass ring (Tier 1 signature — zero pane clutter!)."""
    if rx < 2.0 or ry < 1.0 or alpha_mul <= 0.03:
        return
    draw_ring_px(buf, cx, cy, rx, ry, outer_thick, [LEMON, GOLD], gaps=0, alpha_mul=alpha_mul)
    draw_ring_px(buf, cx, cy, rx * 0.56, ry * 0.56, inner_thick, [WHITE, CYAN_W, LAVENDER], gaps=0, alpha_mul=alpha_mul * 0.92)
    # Minimal 4 cardinal gold ticks on outer ring + 4 counter-rotating cyan/violet diamonds on inner ring!
    for i in range(n_spokes):
        a = rot_out + i * (2.0 * math.pi / n_spokes)
        x0, y0 = cx + rx * 0.62 * math.cos(a), cy + ry * 0.62 * math.sin(a)
        x1, y1 = cx + rx * 0.96 * math.cos(a), cy + ry * 0.96 * math.sin(a)
        steps = max(4, int(rx * 0.35))
        for k in range(steps + 1):
            tk = k / steps
            put(buf, int(round(lerp(x0, x1, tk))), int(round(lerp(y0, y1, tk))), with_alpha(GOLD if tk > 0.3 else LEMON, alpha_mul * 0.9))
    if show_jewels:
        for i in range(4):
            a = rot_in + i * (math.pi / 2.0) + math.pi / 4.0
            jx, jy = cx + rx * 0.56 * math.cos(a), cy + ry * 0.56 * math.sin(a)
            put(buf, int(round(jx)), int(round(jy)), with_alpha(WHITE if i % 2 == 0 else LAVENDER, alpha_mul))


def make_tier_impact(tier: int):
    if tier == 5:
        return v5_impact

    def _fn() -> list[Image.Image]:
        cx, cy = 48.0, 50.0
        # Tier-controlled visual density parameters (strictly monotonic 1 -> 4!)
        scale_r   = {1: 0.72, 2: 0.82, 3: 0.90, 4: 0.96}[tier]
        pane_a    = {1: 0.00, 2: 0.48, 3: 0.72, 4: 0.88}[tier]
        lead_col  = {1: None, 2: None, 3: NAVY_D, 4: NAVY_D}[tier]
        n_rays    = {1: 4, 2: 4, 3: 8, 4: 8}[tier]
        ray_scale = {1: 0.64, 2: 0.76, 3: 0.86, 4: 0.94}[tier]
        n_shards  = {1: 4, 2: 6, 3: 10, 4: 12}[tier]
        shard_sz  = {1: 3.4, 2: 4.0, 3: 4.5, 4: 4.9}[tier]
        v_max_t   = {1: 0.28, 2: 0.32, 3: 0.36, 4: 0.38}[tier]
        g_max_t   = {1: 0.76, 2: 0.82, 3: 0.86, 4: 0.88}[tier]

        fs = []
        for fi in range(N_FRAMES):
            t = fi / (N_FRAMES - 1)
            b = new_buf()

            # 1. Floor counter-rotating emblem
            if t < g_max_t:
                gu = ease_out_cubic(remap(t, 0.04, g_max_t - 0.02))
                ga = (1.0 - ease_in_quad(remap(t, 0.40, g_max_t))) * (0.86 if tier == 1 else 1.0)
                rx_g = lerp(11.0, 39.0 * scale_r, gu)
                ry_g = lerp(4.0, 14.0 * scale_r, gu)
                if tier == 1:
                    draw_kaleido_ring_minimal(b, int(cx), 70, rx_g, ry_g, t * 1.4, -t * 2.0, alpha_mul=ga)
                elif tier == 2:
                    draw_stained_rose_px(b, int(cx), 70, rx_g, ry_g, rot=t * 1.5, filled=(t < 0.30), alpha_mul=ga * 0.85,
                                         core_col=(255, 240, 146, int(170 * pane_a)),
                                         mid_cols=((72, 162, 252, int(160 * pane_a)), (42, 68, 142, int(175 * pane_a))),
                                         outer_col=(20, 30, 68, int(165 * pane_a)),
                                         ring_out_ramp=[LEMON, GOLD], ring_mid_ramp=[GOLD], ring_in_ramp=[CYAN_W, CYAN],
                                         mullion_col=GOLD, lead_outer=None, n_sectors=4, jewel_cols=(CYAN_W, LEMON))
                    draw_ring_px(b, int(cx), 70, rx_g * 0.56, ry_g * 0.56, 1.3, [WHITE, CYAN_W, LAVENDER], phase=-t * 4.0, gaps=4, alpha_mul=ga)
                else:
                    draw_stained_rose_px(b, int(cx), 70, rx_g, ry_g, rot=t * 1.5, filled=(t < 0.36), alpha_mul=ga * (0.90 if tier == 3 else 0.96),
                                         core_col=(255, 240, 146, int(185 * pane_a)),
                                         mid_cols=((72, 162, 252, int(175 * pane_a)), (42, 68, 142, int(195 * pane_a))),
                                         outer_col=(20, 30, 68, int(205 * pane_a)),
                                         lead_outer=lead_col, n_sectors=8)
                    draw_stained_rose_px(b, int(cx), 70, rx_g * 0.56, ry_g * 0.56, rot=-t * 2.3, filled=(t < 0.40), alpha_mul=ga * (0.85 if tier == 3 else 0.96),
                                         core_col=(232, 254, 255, int(195 * pane_a)),
                                         mid_cols=((146, 232, 255, int(185 * pane_a)), (156, 98, 238, int(180 * pane_a))),
                                         outer_col=(46, 22, 68, int(180 * pane_a)),
                                         ring_out_ramp=[WHITE, CYAN_W, LAVENDER], mullion_col=CYAN_W, n_sectors=4 if tier == 3 else 8, jewel_cols=(WHITE, LAVENDER))

            # 2. Central vertical shatter emblem
            if t < v_max_t:
                ru = ease_out_quad(remap(t, 0.0, v_max_t * 0.60))
                ra = 1.0 - ease_in_quad(remap(t, v_max_t * 0.52, v_max_t))
                r_v = lerp(8.0, 26.0 * scale_r, ru)
                if tier == 1:
                    draw_kaleido_ring_minimal(b, int(cx), int(cy), r_v, r_v, t * 1.8, -t * 2.6, alpha_mul=ra, outer_thick=1.6, inner_thick=1.2)
                elif tier == 2:
                    draw_stained_rose_px(b, int(cx), int(cy), r_v, r_v, rot=t * 2.0, filled=(t < 0.22), alpha_mul=ra * 0.90,
                                         core_col=(255, 252, 224, int(190 * pane_a)),
                                         mid_cols=((146, 232, 255, int(175 * pane_a)), (156, 98, 238, int(165 * pane_a))),
                                         outer_col=(32, 48, 108, int(175 * pane_a)),
                                         ring_out_ramp=[WHITE, LEMON, GOLD], ring_mid_ramp=[CYAN_W, CYAN], ring_in_ramp=[WHITE, LAVENDER],
                                         mullion_col=LEMON, lead_outer=None, n_sectors=4)
                else:
                    draw_stained_rose_px(b, int(cx), int(cy), r_v, r_v, rot=t * 2.1, filled=(t < 0.26), alpha_mul=ra * (0.90 if tier == 3 else 0.96),
                                         core_col=(255, 240, 146, int(185 * pane_a)),
                                         mid_cols=((72, 162, 252, int(175 * pane_a)), (42, 68, 142, int(195 * pane_a))),
                                         outer_col=(20, 30, 68, int(205 * pane_a)),
                                         lead_outer=lead_col, n_sectors=8)
                    draw_stained_rose_px(b, int(cx), int(cy), r_v * 0.58, r_v * 0.58, rot=-t * 3.0, filled=(t < 0.30), alpha_mul=ra * (0.88 if tier == 3 else 0.96),
                                         core_col=(255, 255, 255, int(210 * pane_a)),
                                         mid_cols=((146, 232, 255, int(185 * pane_a)), (156, 98, 238, int(180 * pane_a))),
                                         outer_col=(46, 22, 68, int(185 * pane_a)),
                                         ring_out_ramp=[WHITE, CYAN_W, LAVENDER], mullion_col=WHITE, n_sectors=4 if tier == 3 else 8, jewel_cols=(LEMON, CYAN_W))

            # 3. Central star cross flare
            if t < 0.48 + tier * 0.02:
                su = ease_out_quad(remap(t, 0.02, 0.17))
                sa = 1.0 - ease_in_quad(remap(t, 0.22, 0.48 + tier * 0.02))
                for idx in range(n_rays):
                    a = idx * (360.0 / n_rays) + (t * 22.0 if tier >= 3 else 0.0)
                    is_card = (n_rays == 4) or (idx % 2 == 0)
                    L = (38.0 if is_card else 22.0) * ray_scale * su
                    bw = ((3.2 if tier == 1 else (3.8 if tier == 2 else 4.3)) if is_card else (2.2 if tier == 3 else 2.6)) * (0.4 + 0.6 * su)
                    ramp = [WHITE, LEMON, GOLD] if (is_card and tier <= 2) else ([WHITE, LEMON, GOLD, NAVY] if is_card else [WHITE, CYAN_W, LAVENDER, PLUM])
                    draw_tapered_flare(b, cx, cy, a, L, bw, ramp, alpha_mul=sa)
                # Tier 2 gets tiny crisp 45-deg accent glint rays
                if tier == 2:
                    for a in (45, 135, 225, 315):
                        draw_tapered_flare(b, cx, cy, a, 13.0 * su, 1.5, [WHITE, CYAN_W, LAVENDER], alpha_mul=sa * 0.85)
                draw_disc(b, cx, cy, (4.2 + tier * 0.45) * sa, with_alpha(WHITE, sa))

            # 4. Flying stained-glass shards (cleanly scaled count & size!)
            if t >= 0.14:
                su = ease_out_cubic(remap(t, 0.14, 0.96))
                fa = 1.0 - ease_in_quad(remap(t, 0.62, 0.96))
                for idx in range(n_shards):
                    ring_id = (idx % 2) if tier >= 3 else 0
                    dir_s = (1.0 if ring_id == 0 else -1.0) if tier >= 3 else 1.0
                    base_a = idx * (360.0 / n_shards) + (45.0 if tier == 1 else 20.0) + dir_s * (38.0 if tier <= 2 else 50.0) * su
                    rad = (9.0 if ring_id == 0 else 6.5) + ((26.0 * scale_r) if ring_id == 0 else (18.0 * scale_r)) * su
                    sx = cx + rad * math.cos(math.radians(base_a))
                    sy = cy + rad * 0.84 * math.sin(math.radians(base_a)) - 5.0 * su + 5.0 * (su ** 2.1)
                    sz = lerp(shard_sz if ring_id == 0 else shard_sz * 0.82, 1.8, su)
                    out_c = None if tier == 1 else (NAVY_D if idx % 3 != 2 else PLUM_D)
                    if idx % 3 == 0:
                        draw_pixel_shard(b, sx, sy, base_a, sz, sz * 0.55, WHITE, CYAN_W, SAPPH, out_c, alpha_mul=fa)
                    elif idx % 3 == 1:
                        draw_pixel_shard(b, sx, sy, base_a, sz, sz * 0.55, WHITE, LEMON, GOLD, out_c, alpha_mul=fa)
                    else:
                        draw_pixel_shard(b, sx, sy, base_a, sz, sz * 0.55, WHITE, LAVENDER, VIOLET, out_c, alpha_mul=fa)
                    if tier >= 2 and idx % (3 if tier <= 3 else 4) == 0:
                        draw_pixel_sparkle(b, sx, sy, 1 if tier <= 2 else 2, WHITE, CYAN_W, alpha_mul=fa * 0.9)

            fs.append(Image.fromarray(b, "RGBA"))
        return fs
    return _fn


def make_tier_glyph(tier: int):
    if tier == 5:
        return v5_glyph

    def _fn() -> list[Image.Image]:
        cx, cy = PIVOT_96
        scale_r = {1: 0.78, 2: 0.86, 3: 0.92, 4: 0.97}[tier]
        pane_a  = {1: 0.00, 2: 0.46, 3: 0.70, 4: 0.88}[tier]
        n_motes = {1: 4, 2: 4, 3: 6, 4: 8}[tier]
        fs = []
        for fi in range(N_FRAMES):
            p = fi / N_FRAMES
            tau = 2.0 * math.pi * p
            b = new_buf()
            pulse = 1.0 + 0.025 * math.sin(tau)
            rx, ry = 37.0 * scale_r * pulse, 14.0 * scale_r * pulse

            if tier == 1:
                draw_kaleido_ring_minimal(b, cx, cy, rx, ry, p * (math.pi / 2.0), -p * (math.pi / 2.0), alpha_mul=0.92, outer_thick=1.5, inner_thick=1.2)
            elif tier == 2:
                draw_stained_rose_px(b, cx, cy, rx, ry, rot=p * (math.pi / 2.0), filled=True, alpha_mul=0.88,
                                     core_col=(255, 240, 146, int(170 * pane_a)),
                                     mid_cols=((72, 162, 252, int(160 * pane_a)), (42, 68, 142, int(175 * pane_a))),
                                     outer_col=(20, 30, 68, int(165 * pane_a)),
                                     ring_out_ramp=[LEMON, GOLD], ring_mid_ramp=[GOLD], ring_in_ramp=[CYAN_W, CYAN],
                                     mullion_col=GOLD, lead_outer=None, n_sectors=4, jewel_cols=(CYAN_W, LEMON))
                draw_ring_px(b, cx, cy, rx * 0.56, ry * 0.56, 1.3, [WHITE, CYAN_W, LAVENDER], phase=-tau, gaps=4, alpha_mul=0.92)
            else:
                draw_stained_rose_px(b, cx, cy, rx, ry, rot=p * (math.pi / 4.0), filled=True, alpha_mul=0.92 if tier == 3 else 0.97,
                                     core_col=(255, 240, 146, int(185 * pane_a)),
                                     mid_cols=((72, 162, 252, int(175 * pane_a)), (42, 68, 142, int(195 * pane_a))),
                                     outer_col=(20, 30, 68, int(205 * pane_a)),
                                     lead_outer=NAVY_D, n_sectors=8)
                draw_stained_rose_px(b, cx, cy, rx * 0.56, ry * 0.56, rot=-p * (math.pi / 4.0), filled=True, alpha_mul=0.88 if tier == 3 else 0.97,
                                     core_col=(232, 254, 255, int(195 * pane_a)),
                                     mid_cols=((146, 232, 255, int(185 * pane_a)), (156, 98, 238, int(180 * pane_a))),
                                     outer_col=(46, 22, 68, int(180 * pane_a)),
                                     ring_out_ramp=[WHITE, CYAN_W, LAVENDER], mullion_col=CYAN_W, n_sectors=4 if tier == 3 else 8, jewel_cols=(WHITE, LAVENDER))

            for idx in range(n_motes):
                u = (p + idx / n_motes) % 1.0
                env = math.sin(u * math.pi)
                dir_s = 1.0 if idx % 2 == 0 else -1.0
                a = dir_s * tau * 0.5 + idx * (2.0 * math.pi / n_motes)
                rad_m = 0.88 if idx % 2 == 0 else 0.55
                sx = cx + rx * rad_m * math.cos(a)
                sy = cy + ry * rad_m * math.sin(a) - (22.0 + tier * 2.2) * u
                if tier == 1:
                    draw_pixel_sparkle(b, sx, sy, 1, WHITE, CYAN_W if idx % 2 == 0 else LEMON, alpha_mul=env * 0.9)
                else:
                    sz_w = 1.6 if tier == 2 else (1.9 if tier == 3 else 2.1)
                    sz_h = 2.8 if tier == 2 else (3.3 if tier == 3 else 3.6)
                    out_c = None if tier == 2 else (NAVY_D if idx % 3 != 2 else PLUM_D)
                    if idx % 3 == 0:
                        draw_pixel_shard(b, sx, sy, 90, sz_w, sz_h, WHITE, CYAN_W, SAPPH, out_c, alpha_mul=env)
                    elif idx % 3 == 1:
                        draw_pixel_shard(b, sx, sy, 90, sz_w, sz_h, WHITE, LEMON, GOLD, out_c, alpha_mul=env)
                    else:
                        draw_pixel_shard(b, sx, sy, 90, sz_w, sz_h, WHITE, LAVENDER, VIOLET, out_c, alpha_mul=env)
            fs.append(Image.fromarray(b, "RGBA"))
        return fs
    return _fn


def make_tier_pillar(tier: int):
    if tier == 5:
        return v5_pillar

    def _fn() -> list[Image.Image]:
        cx, cy = PIVOT_96
        max_hw   = {1: 8.0, 2: 11.0, 3: 13.0, 4: 15.0}[tier]
        scale_r  = {1: 0.74, 2: 0.82, 3: 0.90, 4: 0.96}[tier]
        pane_a   = {1: 0.00, 2: 0.45, 3: 0.70, 4: 0.88}[tier]
        n_rings  = {1: 0, 2: 1, 3: 1, 4: 2}[tier]
        n_shards = {1: 4, 2: 5, 3: 6, 4: 8}[tier]
        fs = []
        for fi in range(N_FRAMES):
            t = fi / (N_FRAMES - 1)
            b = new_buf()
            inten = lerp(0.36, 1.0, ease_out_quad(remap(t, 0.0, 0.14))) * (1.0 - ease_in_quad(remap(t, 0.68, 0.98)))
            y_bot = int(round(lerp(18.0, cy + 1.0, ease_out_cubic(remap(t, 0.0, 0.18)))))
            portal_s = lerp(0.40, 1.0, ease_out_quad(remap(t, 0.0, 0.16))) * (1.0 - ease_in_quad(remap(t, 0.72, 0.96)))

            # 1. Overhead portal halo
            if portal_s > 0.05:
                if tier == 1:
                    draw_kaleido_ring_minimal(b, cx, 14, 18.0 * portal_s, 6.0 * portal_s, t * 2.0, -t * 2.6, alpha_mul=portal_s * 0.9, show_jewels=False)
                elif tier == 2:
                    draw_stained_rose_px(b, cx, 14, 21.0 * portal_s, 7.5 * portal_s, rot=t * 2.2, filled=True, alpha_mul=portal_s * 0.85,
                                         core_col=(255, 240, 146, int(170 * pane_a)),
                                         mid_cols=((72, 162, 252, int(160 * pane_a)), (42, 68, 142, int(175 * pane_a))),
                                         outer_col=(20, 30, 68, int(165 * pane_a)),
                                         ring_out_ramp=[LEMON, GOLD], ring_mid_ramp=[CYAN_W, CYAN], n_sectors=4)
                else:
                    draw_stained_rose_px(b, cx, 14, 24.0 * scale_r * portal_s, 9.0 * scale_r * portal_s, rot=t * 2.4, filled=True, alpha_mul=portal_s * 0.92,
                                         core_col=(255, 240, 146, int(185 * pane_a)),
                                         mid_cols=((72, 162, 252, int(175 * pane_a)), (42, 68, 142, int(195 * pane_a))),
                                         outer_col=(20, 30, 68, int(205 * pane_a)), lead_outer=NAVY_D)
                    if tier >= 4:
                        draw_stained_rose_px(b, cx, 14, 14.0 * portal_s, 5.2 * portal_s, rot=-t * 3.0, filled=True, alpha_mul=portal_s * 0.92,
                                             core_col=CYAN_W, mid_cols=KALEI_IN, outer_col=PLUM_D, ring_out_ramp=[WHITE, CYAN_W, LAVENDER], mullion_col=WHITE)

            # 2. Central beam column with rounded 2.5D elliptical base skirt & luminous ground splash collar!
            hw = int(round(lerp(2.5, max_hw, ease_out_cubic(remap(t, 0.04, 0.24))) * (1.0 - ease_in_quad(remap(t, 0.66, 0.96)))))
            if hw >= 1 and inten > 0.04:
                al = int((205 if tier == 1 else (218 if tier == 2 else (228 if tier == 3 else 235))) * inten)
                ry_base = max(2.8, hw * 0.42)
                w_base = hw * 1.30
                y_max_b = min(S96 - 1, int(round(y_bot + ry_base + 1)))
                for y in range(14, y_max_b + 1):
                    vh = clamp01((y_bot - y) / max(float(y_bot - 14), 1.0))
                    skirt = clamp01(1.0 - vh / 0.24)
                    w_loc = hw * (1.0 + 0.30 * (skirt * skirt))
                    hw_i = int(math.ceil(w_loc))
                    for dx in range(-hw_i, hw_i + 1):
                        ad = abs(dx) / max(w_loc, 0.5)
                        if ad > 1.0:
                            continue
                        y_curve = y_bot + ry_base * math.sqrt(max(0.0, 1.0 - ad * ad))
                        if y > y_curve:
                            continue
                        d_rim = y_curve - y
                        lat = (tier >= 3) and ((abs(dx) + (y - int(t * 32))) % (10 if tier == 3 else 8) == 0) and (ad < 0.72)
                        if d_rim <= 1.35:
                            col = WHITE if ad < 0.58 else LEMON
                        elif ad < 0.28 or lat:
                            col = WHITE
                        elif ad < 0.56:
                            col = CYAN_W if tier >= 2 else CREAM
                        elif ad < 0.80:
                            col = LEMON
                        else:
                            col = LAVENDER if (tier >= 3 and (y // 5) % 2 == 0) else GOLD
                        put(b, cx + dx, y, (col[0], col[1], col[2], al))
                # Ornate curved cathedral splash collar & upward crystal light tongues at cylinder foot!
                draw_ring_px(b, cx, y_bot, w_base * 0.98, ry_base * 0.98, 1.4, [WHITE, LEMON, GOLD], phase=t * 4.0, gaps=0, alpha_mul=inten * 0.92)
                draw_ring_px(b, cx, y_bot - 2.0, w_base * 1.18, ry_base * 1.12, 1.1, [WHITE, CYAN_W, LAVENDER], phase=-t * 5.0, gaps=4, alpha_mul=inten * 0.78)
                if hw >= 4:
                    for k in range(6):
                        a = math.pi * (0.08 + 0.84 * k / 5.0)
                        px = cx + math.cos(a) * w_base * 0.96
                        py = y_bot + math.sin(a) * ry_base * 0.88
                        draw_tapered_flare(b, px, py, -90.0 + math.cos(a) * 32.0, (7.0 + 4.0 * math.sin(a)) * clamp01(hw / 12.0),
                                           2.1 * clamp01(hw / 10.0), [WHITE, CYAN_W if k % 2 == 0 else LEMON, GOLD], alpha_mul=inten * 0.88)

            # 3. Ground emblem + climbing rings + rising motes
            if t >= 0.08:
                gu = ease_out_cubic(remap(t, 0.08, 0.88))
                ga = 1.0 - ease_in_quad(remap(t, 0.72, 0.98))
                rx_g, ry_g = lerp(13.0, 39.0 * scale_r, gu), lerp(4.8, 14.5 * scale_r, gu)
                if tier == 1:
                    draw_kaleido_ring_minimal(b, cx, cy, rx_g, ry_g, t * 1.6, -t * 2.2, alpha_mul=ga * 0.92)
                elif tier == 2:
                    draw_stained_rose_px(b, cx, cy, rx_g, ry_g, rot=t * 1.8, filled=(t < 0.56), alpha_mul=ga * 0.88,
                                         core_col=(255, 240, 146, int(170 * pane_a)),
                                         mid_cols=((72, 162, 252, int(160 * pane_a)), (42, 68, 142, int(175 * pane_a))),
                                         outer_col=(20, 30, 68, int(165 * pane_a)),
                                         ring_out_ramp=[LEMON, GOLD], ring_mid_ramp=[GOLD], ring_in_ramp=[CYAN_W, CYAN],
                                         mullion_col=GOLD, n_sectors=4)
                    draw_ring_px(b, cx, cy, rx_g * 0.56, ry_g * 0.56, 1.3, [WHITE, CYAN_W, LAVENDER], phase=-t * 4.5, gaps=4, alpha_mul=ga)
                else:
                    draw_stained_rose_px(b, cx, cy, rx_g, ry_g, rot=t * 1.9, filled=(t < 0.62), alpha_mul=ga * (0.90 if tier == 3 else 0.96),
                                         core_col=(255, 240, 146, int(185 * pane_a)),
                                         mid_cols=((72, 162, 252, int(175 * pane_a)), (42, 68, 142, int(195 * pane_a))),
                                         outer_col=(20, 30, 68, int(205 * pane_a)), lead_outer=NAVY_D)
                    draw_stained_rose_px(b, cx, cy, rx_g * 0.56, ry_g * 0.56, rot=-t * 2.6, filled=(t < 0.64), alpha_mul=ga * (0.86 if tier == 3 else 0.96),
                                         core_col=CYAN_W, mid_cols=((146, 232, 255, int(185 * pane_a)), (156, 98, 238, int(180 * pane_a))),
                                         outer_col=(46, 22, 68, int(180 * pane_a)),
                                         ring_out_ramp=[WHITE, CYAN_W, LAVENDER], mullion_col=WHITE, n_sectors=4 if tier == 3 else 8)

                for ri in range(n_rings):
                    ru = (t * 1.9 + ri * 0.5) % 1.0
                    if t < 0.80:
                        ry_p = cy - 4.0 - 52.0 * ru
                        draw_ring_px(b, cx, ry_p, hw + 7.5 + 3.5 * ru, 4.0, 1.5 if tier <= 3 else 1.8,
                                     [WHITE, CYAN_W, LAVENDER] if ri == 0 else [WHITE, LEMON, GOLD], gaps=0, alpha_mul=math.sin(ru * math.pi) * inten * 0.88)

                for idx in range(n_shards):
                    u = remap(t, 0.08 + idx * 0.03, 0.98)
                    if 0.0 < u < 1.0:
                        dir_s = 1.0 if idx % 2 == 0 else -1.0
                        a = idx * (2.0 * math.pi / n_shards) + dir_s * u * 5.0
                        sx = cx + (10.0 + 19.0 * scale_r * u) * math.cos(a)
                        sy = cy - 4.0 - 50.0 * u
                        if tier == 1:
                            draw_pixel_sparkle(b, sx, sy, 1, WHITE, CYAN_W if idx % 2 == 0 else LEMON, alpha_mul=math.sin(u * math.pi))
                        else:
                            sz_r = 2.4 if tier == 2 else (2.8 if tier == 3 else 3.0)
                            out_c = None if tier == 2 else NAVY_D
                            draw_pixel_shard(b, sx, sy, math.degrees(a), sz_r, sz_r * 0.62, WHITE,
                                             CYAN_W if idx % 3 == 0 else (LEMON if idx % 3 == 1 else LAVENDER),
                                             SAPPH if idx % 3 == 0 else (GOLD if idx % 3 == 1 else VIOLET),
                                             out_c, alpha_mul=math.sin(u * math.pi))

            fs.append(Image.fromarray(b, "RGBA"))
        return fs
    return _fn


PROPOSALS = [
    {
        "id": "01_tier1_minimal", "num": "1단계", "density": "밀도 20%",
        "ko": "미니멀 성좌 라인 (초간결 레이드 최적화)", "en": "Tier 1 · Minimal Celestial Wireframe",
        "res": S96, "pivot": PIVOT_96, "fps": FPS_DEFAULT, "accent": (152, 234, 255),
        "tag": "96×96 순수 도트 · 유리 채움 없음 · 파편 4개",
        "desc": "유리 채움과 무거운 외곽을 완전히 덜어내고 얇은 골드·시안 역회전 성좌 링과 소수 파편만 남긴 초경량 도트. 4인 보스전 시인성 최우선!",
        "impact": make_tier_impact(1), "glyph": make_tier_glyph(1), "pillar": make_tier_pillar(1),
    },
    {
        "id": "02_tier2_clean", "num": "2단계", "density": "밀도 40%",
        "ko": "클린 투과 스테인드글라스 (실전 쾌적형)", "en": "Tier 2 · Clean Translucent Glass",
        "res": S96, "pivot": PIVOT_96, "fps": FPS_DEFAULT, "accent": (124, 208, 255),
        "tag": "96×96 순수 도트 · 4엽 반투명 유리 · 파편 6개",
        "desc": "은은한 반투명 4엽 스테인드글라스 + 내부 시안 점선 역회전 링 + 파편 6개. 스테인드글라스 개성을 깔끔하게 챙기면서 눈 피로도를 최소화했습니다.",
        "impact": make_tier_impact(2), "glyph": make_tier_glyph(2), "pillar": make_tier_pillar(2),
    },
    {
        "id": "03_tier3_balanced", "num": "3단계", "density": "밀도 60%",
        "ko": "밸런스 만화경 (추천 스윗스팟)", "en": "Tier 3 · Balanced Kaleidoscope",
        "res": S96, "pivot": PIVOT_96, "fps": FPS_DEFAULT, "accent": (182, 198, 255),
        "tag": "96×96 순수 도트 · 이중 역회전(8엽+4엽) · 파편 10개",
        "desc": "2-5의 핵심 매력인 외곽 골드·사파이어 + 내부 시안·바이올렛 이중 역회전을 유지하면서, 내부 4엽 단순화와 적정 투명도로 과밀감만 걷어낸 균형점!",
        "impact": make_tier_impact(3), "glyph": make_tier_glyph(3), "pillar": make_tier_pillar(3),
    },
    {
        "id": "04_tier4_rich", "num": "4단계", "density": "밀도 80%",
        "ko": "리치 프리즘 만화경 (하이디테일 액션)", "en": "Tier 4 · Rich Prism Kaleidoscope",
        "res": S96, "pivot": PIVOT_96, "fps": FPS_DEFAULT, "accent": (204, 168, 255),
        "tag": "96×96 순수 도트 · 이중 8엽 역회전 · 격자 빛기둥",
        "desc": "외곽·내부 모두 8엽 이중 역회전 + 다이아몬드 격자 빛기둥 + 2단 상승 링 + 파편 12개. 2-5의 화려함을 거의 유지하되 외곽 팽창만 살짝 절제했습니다.",
        "impact": make_tier_impact(4), "glyph": make_tier_glyph(4), "pillar": make_tier_pillar(4),
    },
    {
        "id": "05_tier5_full", "num": "5단계", "density": "밀도 100%",
        "ko": "풀 만화경 맥스 (기존 2-5 원형 기준선)", "en": "Tier 5 · Full 2-5 Maximum Spec",
        "res": S96, "pivot": PIVOT_96, "fps": FPS_DEFAULT, "accent": (255, 212, 118),
        "tag": "96×96 순수 도트 · 기존 2-5 풀 스펙 · 파편 16개",
        "desc": "기존 시안 2-5 원형 100% 그대로(풀 채움 이중 8엽 만화경 + 파편 16개 + 풀 8방향 성광 + 이중 포털 빛기둥). 1~4단계 절제 수준을 비교하는 기준선입니다.",
        "impact": make_tier_impact(5), "glyph": make_tier_glyph(5), "pillar": make_tier_pillar(5),
    },
]


def build_compare_png(built: list[dict], guard_cast: dict[str, Image.Image]):
    f_title = load_font(22, bold=True)
    f_sub = load_font(13, bold=False)
    f_name = load_font(15, bold=True)
    f_tag = load_font(12, bold=False)
    f_sm = load_font(11, bold=False)

    W = 1140
    row_h = 252
    H = 82 + len(built) * (row_h + 12) + 16
    img = Image.new("RGBA", (W, H), (14, 18, 28, 255))
    dr = ImageDraw.Draw(img)
    dr.text((18, 14), "ASTELLA · 01 수호기사 [시안 2-5 천상 만화경] 퀄리티·시각밀도 1단계 → 5단계 비교판 (24F @ 24fps)", fill=(255, 224, 128, 255), font=f_title)
    dr.text((18, 45), "1단계(초간결 20%) → 2단계(클린 40%) → 3단계(밸런스 60%) → 4단계(리치 80%) → 5단계(기존 2-5 원형 100%) · 순수 96×96 도트", fill=(176, 198, 224, 255), font=f_sub)

    skill_cols = [
        ("impact", "① 십자 여명 폭발 (24F · 24fps)", 4, "cast_impact"),
        ("glyph",  "② 여명의 성채 (24F 무이음 루프)", 8, "cast_glyph"),
        ("pillar", "③ 첫 번째 아침 빛기둥 (24F · 24fps)", 6, "cast_pillar"),
    ]

    for idx, p in enumerate(built):
        x0, y0 = 14, 80 + idx * (row_h + 12)
        acc = p["accent"]
        dr.rounded_rectangle([x0, y0, W - 14, y0 + row_h], radius=12, fill=(24, 30, 44, 255), outline=(*acc, 200), width=2)
        dr.rounded_rectangle([x0 + 12, y0 + 10, x0 + 76, y0 + 32], radius=6, fill=(*acc, 255))
        dr.text((x0 + 21, y0 + 12), p["num"], fill=(16, 14, 26, 255), font=f_name)
        dr.rounded_rectangle([x0 + 84, y0 + 11, x0 + 154, y0 + 31], radius=5, fill=(40, 50, 74, 255))
        dr.text((x0 + 91, y0 + 13), p["density"], fill=(*acc, 255), font=f_sm)
        dr.text((x0 + 164, y0 + 10), f"{p['ko']}", fill=(250, 246, 238, 255), font=f_name)
        dr.rounded_rectangle([W - 360, y0 + 11, W - 26, y0 + 31], radius=5, fill=(36, 46, 68, 255))
        dr.text((W - 352, y0 + 13), p["tag"], fill=(*acc, 255), font=f_sm)
        dr.text((x0 + 14, y0 + 36), p["desc"], fill=(186, 204, 226, 255), font=f_tag)

        for ci, (skey, slbl, peak_i, cast_k) in enumerate(skill_cols):
            bx, by, bw, bh = x0 + 14 + ci * 366, y0 + 58, 354, 184
            dr.rounded_rectangle([bx, by, bx + bw, by + bh], radius=8, fill=(34, 42, 58, 255), outline=(68, 82, 108, 255))
            dr.text((bx + 8, by + 5), slbl, fill=(236, 230, 212, 255), font=f_sm)
            dr.ellipse([bx + 18, by + 132, bx + 110, by + 150], fill=(24, 30, 44, 255))
            dr.ellipse([bx + 122, by + 128, bx + 230, by + 154], fill=(46, 34, 52, 255), outline=(224, 96, 118, 170))
            img.alpha_composite(guard_cast[cast_k].resize((128, 128), Image.Resampling.NEAREST), (bx + 2, by + 48))
            vdisp = p["_frames"][skey][peak_i].resize((192, 192), Image.Resampling.NEAREST)
            v_y, sub_y0 = by + 1, by + 20
            sy0 = max(0, sub_y0 - v_y)
            sh = min(192 - sy0, (by + bh - 2) - max(v_y, sub_y0))
            if sh > 0:
                img.alpha_composite(vdisp.crop((0, sy0, 192, sy0 + sh)), (bx + 78, max(v_y, sub_y0)))
            picks = [1, peak_i, min(23, peak_i + 9)]
            for mi, mfi in enumerate(picks):
                mx, my = bx + 276, by + 22 + mi * 53
                dr.rounded_rectangle([mx, my, mx + 70, my + 49], radius=4, fill=(24, 30, 44, 255), outline=(*acc, 180) if mfi == peak_i else (62, 74, 98, 255))
                mf = p["_frames"][skey][mfi]
                thumb = mf.resize((46, 46), Image.Resampling.NEAREST)
                img.alpha_composite(thumb, (mx + 20, my + 2))
                dr.text((mx + 3, my + 3), f"F{mfi}", fill=(*acc, 255) if mfi == peak_i else (168, 184, 206, 255), font=f_sm)

    out_p = OUT_ROOT / "Preview-Guardian-VFX-2-5-Tiers5-Compare.png"
    img.convert("RGB").save(out_p)
    print("Saved 5-tier comparison board:", out_p)


def build_strips_png(built: list[dict]):
    f_hdr = load_font(20, bold=True)
    f_name = load_font(14, bold=True)
    f_sm = load_font(10, bold=False)

    picks = [0, 2, 4, 6, 8, 10, 12, 14, 16, 18, 20, 22]
    W = 1236
    rh = 140
    H = 66 + len(built) * (rh + 10) + 14
    img = Image.new("RGBA", (W, H), (14, 18, 28, 255))
    dr = ImageDraw.Draw(img)
    dr.text((16, 14), "ASTELLA · 01 수호기사 [시안 2-5 천상 만화경 1~5단계 · 십자 여명 폭발] 24F @ 24fps 전개 스트립 (F0→F22)", fill=(255, 224, 128, 255), font=f_hdr)

    for idx, p in enumerate(built):
        x0, y0 = 14, 58 + idx * (rh + 10)
        acc = p["accent"]
        dr.rounded_rectangle([x0, y0, W - 14, y0 + rh], radius=10, fill=(24, 30, 44, 255), outline=(74, 88, 118, 255))
        dr.text((x0 + 12, y0 + 7), f"{p['num']} ({p['density']}) · {p['ko']}  ({p['tag']})", fill=(*acc, 255), font=f_name)
        for pi, fi in enumerate(picks):
            im = p["_frames"]["impact"][fi]
            bx, by = x0 + 10 + pi * 99, y0 + 32
            dr.rounded_rectangle([bx, by, bx + 94, by + 98], radius=5, fill=(36, 44, 60, 255), outline=(*acc, 210) if fi == 4 else (66, 78, 102, 255))
            disp = im.resize((90, 90), Image.Resampling.NEAREST)
            img.alpha_composite(disp, (bx + 2, by + 2))
            dr.text((bx + 4, by + 84), f"F{fi} ★" if fi == 4 else f"F{fi}", fill=(*acc, 255) if fi == 4 else (182, 198, 220, 255), font=f_sm)

    out_p = OUT_ROOT / "Preview-Guardian-VFX-2-5-Tiers5-Strips.png"
    img.convert("RGB").save(out_p)
    print("Saved 5-tier strip sheet:", out_p)


def build_interactive_html(built: list[dict]):
    sroot = GUARD_ROOT / "Skills"
    idle_fr = [to_data_uri(Image.open(sroot / "01_key1_combo1_flash_slash/Frames-64px/01_key1_combo1_flash_slash_front_right_f05.png").convert("RGBA"))]
    g_casts = {
        "impact": [to_data_uri(Image.open(sroot / "03_key1_combo3_dawn_blade/Frames-64px" / f"03_key1_combo3_dawn_blade_front_right_f{i:02d}.png").convert("RGBA")) for i in range(8)],
        "glyph":  [to_data_uri(Image.open(sroot / "13_keyR1_dawn_citadel/Frames-64px" / f"13_keyR1_dawn_citadel_front_right_f{i:02d}.png").convert("RGBA")) for i in range(8)],
        "pillar": [to_data_uri(Image.open(sroot / "17_keyV_first_dawn_sanctuary/Frames-64px" / f"17_keyV_first_dawn_sanctuary_front_right_f{i:02d}.png").convert("RGBA")) for i in range(10)],
    }
    payload = [
        {
            "id": p["id"], "num": p["num"], "density": p["density"], "ko": p["ko"], "en": p["en"],
            "tag": p["tag"], "desc": p["desc"], "res": p["res"], "pivot": list(p["pivot"]), "fps": p["fps"],
            "frameCount": N_FRAMES,
            "accent": "#{:02x}{:02x}{:02x}".format(*p["accent"]),
            "sheets": {k: to_data_uri(p["_sheets"][k]) for k in ("impact", "glyph", "pillar")},
        }
        for p in built
    ]

    html = f"""<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="utf-8"/>
<meta name="viewport" content="width=920"/>
<title>ASTELLA · 01 수호기사 [시안 2-5 천상 만화경] 1단계~5단계 비교 (24F @ 24fps)</title>
<style>
  * {{ box-sizing: border-box; }}
  body {{ margin:0; padding:18px 20px 42px; width:920px; margin-left:auto; margin-right:auto;
    background:#10141f; color:#eef2f9; font-family:"Malgun Gothic","Apple SD Gothic Neo",sans-serif; }}
  h1 {{ margin:0 0 6px; font-size:21px; color:#ffdf82; }}
  .sub {{ color:#9eb4d2; font-size:12.5px; margin-bottom:14px; line-height:1.5; }}
  .panel {{ background:#192030; border:1px solid #323f5c; border-radius:12px; padding:14px; margin-bottom:14px; }}
  .top-wrap {{ display:flex; gap:14px; }}
  canvas#stage {{ border-radius:10px; border:1px solid #44557a; background:#232b3e; cursor:crosshair; flex:0 0 460px; image-rendering:pixelated; }}
  .ctrl {{ flex:1; display:flex; flex-direction:column; gap:7px; }}
  .pbtn {{ text-align:left; background:#212b42; color:#eef2f9; border:1px solid #3c4d72; border-radius:8px;
    padding:7px 10px; cursor:pointer; font-family:inherit; }}
  .pbtn:hover {{ background:#2c3957; }}
  .pbtn.active {{ border-width:2px; background:#2d3650; }}
  .pbtn .pt {{ font-size:13px; font-weight:700; display:flex; justify-content:space-between; }}
  .pbtn .pd {{ font-size:10.5px; opacity:0.85; font-weight:600; }}
  .pbtn .ps {{ font-size:10.5px; color:#9eb4d2; margin-top:2px; }}
  .row {{ display:flex; flex-wrap:wrap; gap:5px; align-items:center; }}
  button.sm {{ background:#25314b; color:#e6eef8; border:1px solid #41547c; border-radius:6px;
    padding:5px 8px; font-size:11px; cursor:pointer; font-family:inherit; }}
  button.sm:hover {{ background:#324264; }}
  button.sm.active {{ background:#f2c456; color:#151220; border-color:#fff2b8; font-weight:700; }}
  h2 {{ margin:18px 0 10px; font-size:15.5px; color:#ffd778; border-bottom:1px solid #2d3852; padding-bottom:5px; }}
  .all5 {{ display:grid; grid-template-columns:repeat(1,1fr); gap:10px; }}
  .card {{ background:#192030; border:1px solid #303d5a; border-radius:10px; padding:10px 12px; }}
  .chd {{ display:flex; align-items:center; gap:8px; margin-bottom:6px; }}
  .badge {{ font-weight:800; font-size:11.5px; color:#151220; padding:2px 8px; border-radius:5px; }}
  .dbadge {{ font-size:11px; background:#273452; color:#cbe2ff; padding:2px 7px; border-radius:5px; border:1px solid #435784; }}
  .ct {{ font-size:14px; font-weight:700; }}
  .ctag {{ margin-left:auto; font-size:11px; color:#9cb4d2; }}
  .cd {{ font-size:11.5px; color:#bccbe2; margin-bottom:8px; }}
  .tri {{ display:grid; grid-template-columns:repeat(3,1fr); gap:8px; }}
  .vbox {{ background:#242d42; border:1px solid #3c4c6e; border-radius:8px; padding:6px; text-align:center; cursor:pointer; }}
  .vbox:hover {{ border-color:#ffdf82; }}
  .vbox canvas {{ display:block; margin:0 auto; border-radius:6px; image-rendering:pixelated; }}
  .vbox span {{ display:block; font-size:11px; color:#d4e0f2; margin-top:4px; }}
</style>
</head>
<body>
  <h1>ASTELLA · 01 수호기사 [시안 2-5 천상 만화경] 퀄리티 1단계 → 5단계 (24F @ 24fps)</h1>
  <div class="sub">
    <b>1단계(초간결 20%) → 2단계(클린 40%) → 3단계(밸런스 60%) → 4단계(리치 80%) → 5단계(기존 2-5 풀 스펙 100%)</b><br/>
    키보드 <b>1~5</b> 단계 전환 · <b>A</b> 십자 여명 폭발 · <b>S</b> 여명의 성채(무이음 루프) · <b>D</b> 천상 빛기둥 · 보스 드래그 가능!
  </div>

  <div class="panel">
    <div class="top-wrap">
      <canvas id="stage" width="460" height="290" style="width:460px;height:290px;"></canvas>
      <div class="ctrl">
        <div id="pList" style="display:flex;flex-direction:column;gap:5px;"></div>
        <div class="row" style="margin-top:3px;">
          <button class="sm active" id="btnImpact">A · 십자 여명 폭발</button>
          <button class="sm" id="btnGlyph">S · 여명의 성채</button>
          <button class="sm" id="btnPillar">D · 천상 빛기둥</button>
        </div>
        <div class="row">
          <button class="sm active" id="btnAuto">🔁 자동 반복</button>
          <button class="sm" data-fps="12">12fps (0.5×)</button>
          <button class="sm active" data-fps="24">24fps (표준)</button>
          <button class="sm" data-fps="30">30fps (쾌속)</button>
        </div>
        <div class="row">
          <button class="sm active" data-bg="#232b3e">성소</button>
          <button class="sm" data-bg="#4a6c42">잔디</button>
          <button class="sm" data-bg="#6f5235">흙길</button>
          <button class="sm" data-bg="#121520">다크</button>
        </div>
      </div>
    </div>
  </div>

  <h2>1단계 → 5단계 동시 24fps 라이브 비교 (클릭 시 상단 아레나에서 확대 시전)</h2>
  <div class="all5" id="all5"></div>

<script>
const PROPOSALS = {json.dumps(payload, ensure_ascii=False)};
const G_IDLE = {json.dumps(idle_fr)};
const G_CASTS = {json.dumps(g_casts)};

const imgCache = {{ gIdle: [], gCast: {{}}, vfx: {{}} }};
imgCache.gIdle = G_IDLE.map(u => {{ const i = new Image(); i.src = u; return i; }});
for (const k of ["impact","glyph","pillar"]) imgCache.gCast[k] = G_CASTS[k].map(u => {{ const i = new Image(); i.src = u; return i; }});
for (const p of PROPOSALS) {{
  imgCache.vfx[p.id] = {{}};
  for (const k of ["impact","glyph","pillar"]) {{ const i = new Image(); i.src = p.sheets[k]; imgCache.vfx[p.id][k] = i; }}
}}

let curP = 2, curSkill = "impact", autoLoop = true, playFps = 24.0, arenaBg = "#232b3e";
let targetX = 305, targetY = 196, dragging = false;
const HERO_X = 148, HERO_Y = 204;
let gFi = 0, gAcc = 0, vFi = -1, vAcc = 0, loopPause = 0, shake = 0;
const TRIGGER = {{ impact: 2, glyph: 2, pillar: 3 }};

const pList = document.getElementById("pList");
PROPOSALS.forEach((p, idx) => {{
  const b = document.createElement("button");
  b.className = "pbtn" + (idx === curP ? " active" : "");
  b.style.borderColor = idx === curP ? p.accent : "#3c4d72";
  b.innerHTML = `<div class="pt" style="color:${{p.accent}}"><span>${{p.num}} · ${{p.ko}}</span><span class="pd">${{p.density}}</span></div><div class="ps">${{p.tag}}</div>`;
  b.onclick = () => selectProposal(idx);
  pList.appendChild(b);
}});

function selectProposal(idx, skillKey) {{
  curP = idx;
  if (skillKey) curSkill = skillKey;
  document.querySelectorAll(".pbtn").forEach((el, i) => {{
    el.classList.toggle("active", i === curP);
    el.style.borderColor = i === curP ? PROPOSALS[i].accent : "#3c4d72";
  }});
  document.getElementById("btnImpact").classList.toggle("active", curSkill === "impact");
  document.getElementById("btnGlyph").classList.toggle("active", curSkill === "glyph");
  document.getElementById("btnPillar").classList.toggle("active", curSkill === "pillar");
  restartCast();
}}
function restartCast() {{ gFi = 0; gAcc = 0; vFi = curSkill === "glyph" ? 0 : -1; vAcc = 0; loopPause = 0; }}

const all5 = document.getElementById("all5");
const miniCtxs = [];
const SK_LABELS = [["impact","① 십자 여명 폭발 (24F)"],["glyph","② 여명의 성채 (24F 무이음)"],["pillar","③ 천상 빛기둥 (24F)"]];
PROPOSALS.forEach((p, idx) => {{
  const card = document.createElement("div"); card.className = "card";
  card.innerHTML = `<div class="chd"><span class="badge" style="background:${{p.accent}}">${{p.num}}</span><span class="dbadge">${{p.density}}</span><span class="ct">${{p.ko}}</span><span class="ctag">${{p.tag}}</span></div>
    <div class="cd">${{p.desc}}</div><div class="tri"></div>`;
  const tri = card.querySelector(".tri");
  SK_LABELS.forEach(([sk, lbl]) => {{
    const box = document.createElement("div"); box.className = "vbox";
    const cv = document.createElement("canvas"); cv.width = 216; cv.height = 180; cv.style.width = "216px"; cv.style.height = "180px";
    const sp = document.createElement("span"); sp.textContent = lbl;
    box.appendChild(cv); box.appendChild(sp);
    box.onclick = () => {{ selectProposal(idx, sk); window.scrollTo({{ top:0, behavior:"smooth" }}); }};
    tri.appendChild(box);
    miniCtxs.push({{ p, sk, ctx: cv.getContext("2d"), fi: 0, acc: 0 }});
  }});
  all5.appendChild(card);
}});

const stCv = document.getElementById("stage"), stCtx = stCv.getContext("2d");
function closestPt() {{
  const rx = 56, ry = 24, dx = HERO_X - targetX, dy = HERO_Y - targetY;
  const n = Math.hypot(dx / rx, dy / ry);
  return n <= 1 ? {{ x: HERO_X, y: HERO_Y }} : {{ x: Math.round(targetX + dx / n), y: Math.round(targetY + dy / n) }};
}}
function drawVfxCentered(ctx, p, sk, fi, x, y, dispSize) {{
  const sheet = imgCache.vfx[p.id][sk];
  if (!sheet || !sheet.complete || !sheet.naturalWidth) return;
  const fIdx = Math.max(0, Math.min(fi, p.frameCount - 1));
  ctx.imageSmoothingEnabled = false;
  const sc = dispSize / p.res;
  ctx.drawImage(sheet, fIdx * p.res, 0, p.res, p.res, Math.round(x - p.pivot[0] * sc), Math.round(y - p.pivot[1] * sc), dispSize, dispSize);
}}
function drawStage() {{
  stCtx.fillStyle = arenaBg; stCtx.fillRect(0, 0, 460, 290);
  stCtx.strokeStyle = "rgba(255,255,255,0.06)"; stCtx.lineWidth = 2;
  for (let x = 40; x < 460; x += 50) {{ stCtx.beginPath(); stCtx.moveTo(x, 0); stCtx.lineTo(x, 290); stCtx.stroke(); }}
  for (let y = 40; y < 290; y += 44) {{ stCtx.beginPath(); stCtx.moveTo(0, y); stCtx.lineTo(460, y); stCtx.stroke(); }}
  const cp = closestPt(), p = PROPOSALS[curP];
  const shX = shake > 0 ? ((Math.floor(shake * 50) % 2 === 0) ? 4 : -4) : 0;

  stCtx.save();
  stCtx.fillStyle = "rgba(232,82,104,0.16)"; stCtx.strokeStyle = "rgba(255,118,134,0.8)";
  stCtx.lineWidth = 2; stCtx.setLineDash([5, 4]);
  stCtx.beginPath(); stCtx.ellipse(targetX, targetY, 56, 24, 0, 0, Math.PI * 2); stCtx.fill(); stCtx.stroke();
  stCtx.restore();

  if (vFi >= 0 && curSkill === "glyph") drawVfxCentered(stCtx, p, curSkill, vFi, cp.x, cp.y, 288);

  stCtx.fillStyle = "rgba(10,14,24,0.5)";
  stCtx.beginPath(); stCtx.ellipse(targetX + shX, targetY, 44, 16, 0, 0, Math.PI * 2); stCtx.fill();
  stCtx.fillStyle = shake > 0 ? "#ffeaa8" : "#493352";
  stCtx.fillRect(targetX - 32 + shX, targetY - 66, 64, 64);
  stCtx.strokeStyle = "#140f1e"; stCtx.lineWidth = 3; stCtx.strokeRect(targetX - 32 + shX, targetY - 66, 64, 64);
  stCtx.fillStyle = shake > 0 ? "#ffffff" : "#e36b84";
  stCtx.fillRect(targetX - 16 + shX, targetY - 44, 10, 9); stCtx.fillRect(targetX + 6 + shX, targetY - 44, 10, 9);

  stCtx.fillStyle = "rgba(10,14,24,0.5)";
  stCtx.beginPath(); stCtx.ellipse(HERO_X, HERO_Y, 21, 7, 0, 0, Math.PI * 2); stCtx.fill();
  stCtx.imageSmoothingEnabled = false;
  const gArr = imgCache.gCast[curSkill];
  const gim = gFi < gArr.length ? gArr[gFi] : imgCache.gIdle[0];
  if (gim && gim.complete) stCtx.drawImage(gim, HERO_X - 96, HERO_Y - 141, 192, 192);

  if (vFi >= 0 && curSkill !== "glyph") drawVfxCentered(stCtx, p, curSkill, vFi, cp.x, cp.y, 288);

  stCtx.fillStyle = p.accent; stCtx.strokeStyle = "#140f1e"; stCtx.lineWidth = 2;
  stCtx.beginPath(); stCtx.arc(cp.x, cp.y, 4, 0, Math.PI * 2); stCtx.fill(); stCtx.stroke();
  stCtx.fillStyle = p.accent; stCtx.font = "bold 11px Malgun Gothic"; stCtx.textAlign = "left";
  stCtx.fillText(`${{p.num}} (${{p.density}}) · ${{p.ko}} · ${{playFps}}fps`, 12, 20);
}}

let lastTs = performance.now();
function tick(ts) {{
  const dt = Math.min(0.06, (ts - lastTs) / 1000.0); lastTs = ts;
  if (shake > 0) shake = Math.max(0, shake - dt);
  const p = PROPOSALS[curP], gArr = imgCache.gCast[curSkill];
  const stepV = 1.0 / playFps;

  if (curSkill === "glyph") {{
    gAcc += dt * (playFps / 24.0);
    if (gAcc >= 1.0 / 12.0) {{ gAcc -= 1.0 / 12.0; if (gFi < gArr.length) gFi++; }}
    vAcc += dt;
    while (vAcc >= stepV) {{ vAcc -= stepV; vFi = (vFi + 1) % p.frameCount; }}
  }} else if (loopPause > 0) {{
    loopPause -= dt * (playFps / 24.0);
    if (loopPause <= 0 && autoLoop) restartCast();
  }} else {{
    gAcc += dt * (playFps / 24.0);
    if (gAcc >= 1.0 / 12.0) {{
      gAcc -= 1.0 / 12.0;
      if (gFi < gArr.length) gFi++;
      if (vFi < 0 && gFi >= TRIGGER[curSkill]) {{ vFi = 0; vAcc = 0; shake = 0.22; }}
    }}
    if (vFi >= 0) {{
      vAcc += dt;
      while (vAcc >= stepV) {{
        vAcc -= stepV; vFi++;
        if (vFi >= p.frameCount) {{ vFi = -1; loopPause = 0.38; break; }}
      }}
    }}
  }}
  drawStage();

  for (const m of miniCtxs) {{
    m.acc += dt;
    const isLoop = (m.sk === "glyph");
    const hold = (!isLoop && m.fi === m.p.frameCount - 1) ? stepV * 4.0 : stepV;
    if (m.acc >= hold) {{ m.acc -= hold; m.fi = (m.fi + 1) % m.p.frameCount; }}
    const c = m.ctx;
    c.fillStyle = arenaBg; c.fillRect(0, 0, 216, 180);
    c.fillStyle = "rgba(10,14,24,0.45)";
    c.beginPath(); c.ellipse(108, 138, 42, 13, 0, 0, Math.PI * 2); c.fill();
    drawVfxCentered(c, m.p, m.sk, m.fi, 108, 138, 192);
    c.fillStyle = "rgba(255,255,255,0.65)"; c.font = "10px Malgun Gothic";
    c.fillText(`F${{m.fi}} / 24`, 6, 14);
  }}
  requestAnimationFrame(tick);
}}
requestAnimationFrame(tick);

function mvTarget(e) {{
  const r = stCv.getBoundingClientRect();
  targetX = Math.max(190, Math.min(410, Math.round((e.clientX - r.left) * (stCv.width / r.width))));
  targetY = Math.max(120, Math.min(250, Math.round((e.clientY - r.top) * (stCv.height / r.height))));
}}
stCv.addEventListener("mousedown", e => {{ dragging = true; mvTarget(e); }});
window.addEventListener("mousemove", e => {{ if (dragging) mvTarget(e); }});
window.addEventListener("mouseup", () => {{ dragging = false; }});

document.getElementById("btnImpact").onclick = () => selectProposal(curP, "impact");
document.getElementById("btnGlyph").onclick = () => selectProposal(curP, "glyph");
document.getElementById("btnPillar").onclick = () => selectProposal(curP, "pillar");
document.getElementById("btnAuto").onclick = function() {{ autoLoop = !autoLoop; this.classList.toggle("active", autoLoop); if (autoLoop) restartCast(); }};
document.querySelectorAll("[data-fps]").forEach(b => b.onclick = () => {{ playFps = parseFloat(b.dataset.fps); document.querySelectorAll("[data-fps]").forEach(x => x.classList.toggle("active", x === b)); }});
document.querySelectorAll("[data-bg]").forEach(b => b.onclick = () => {{ arenaBg = b.dataset.bg; document.querySelectorAll("[data-bg]").forEach(x => x.classList.toggle("active", x === b)); }});
window.addEventListener("keydown", e => {{
  const k = e.key.toLowerCase();
  if (["1","2","3","4","5"].includes(k)) selectProposal(parseInt(k) - 1);
  else if (k === "a") selectProposal(curP, "impact");
  else if (k === "s") selectProposal(curP, "glyph");
  else if (k === "d") selectProposal(curP, "pillar");
}});
</script>
</body>
</html>"""
    (OUT_ROOT / "index.html").write_text(html, encoding="utf-8")
    print("Saved 5-tier 2-5 interactive comparator:", OUT_ROOT / "index.html")


def main():
    if OUT_ROOT.exists():
        shutil.rmtree(OUT_ROOT)
    OUT_ROOT.mkdir(parents=True, exist_ok=True)

    sroot = GUARD_ROOT / "Skills"
    guard_cast = {
        "cast_impact": Image.open(sroot / "03_key1_combo3_dawn_blade/Frames-64px/03_key1_combo3_dawn_blade_front_right_f03.png").convert("RGBA"),
        "cast_glyph":  Image.open(sroot / "13_keyR1_dawn_citadel/Frames-64px/13_keyR1_dawn_citadel_front_right_f02.png").convert("RGBA"),
        "cast_pillar": Image.open(sroot / "17_keyV_first_dawn_sanctuary/Frames-64px/17_keyV_first_dawn_sanctuary_front_right_f02.png").convert("RGBA"),
    }

    built = []
    manifest = {"character": "01_guardian", "baseStyle": "05_celestial_kaleidoscope", "pixelArt": True, "frameCount": N_FRAMES, "fps": FPS_DEFAULT, "proposals": []}
    for p in PROPOSALS:
        pdir = OUT_ROOT / p["id"]
        pdir.mkdir(parents=True, exist_ok=True)
        frames = {}
        sheets = {}
        for sk in ("impact", "glyph", "pillar"):
            fs = p[sk]()
            frames[sk] = fs
            sz = p["res"]
            sheet = Image.new("RGBA", (sz * len(fs), sz), (0, 0, 0, 0))
            for fi, im in enumerate(fs):
                sheet.alpha_composite(im, (fi * sz, 0))
            sheet.save(pdir / f"{p['id']}_{sk}_Sheet.png", format="PNG")
            sheets[sk] = sheet
        built.append({**p, "_frames": frames, "_sheets": sheets})
        manifest["proposals"].append({
            "id": p["id"], "num": p["num"], "density": p["density"], "ko": p["ko"], "en": p["en"],
            "res": p["res"], "pivot": list(p["pivot"]), "frameCount": N_FRAMES, "fps": p["fps"],
            "seamlessLoopSkills": ["glyph"], "tag": p["tag"], "desc": p["desc"],
        })
        print(f"  Built {p['num']} ({p['id']}, {p['density']}, {p['res']}x{p['res']} x 3 skills x {N_FRAMES}F @ {int(p['fps'])}fps)")

    (OUT_ROOT / "proposals_manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    build_compare_png(built, guard_cast)
    build_strips_png(built)
    build_interactive_html(built)
    print(f"ALL 5 QUALITY TIERS OF 2-5 ({N_FRAMES}F @ {int(FPS_DEFAULT)}fps) BUILT SUCCESSFULLY!")


if __name__ == "__main__":
    main()
