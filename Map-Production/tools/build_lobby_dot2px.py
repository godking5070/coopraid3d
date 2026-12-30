"""
Astella Part 1 — Official Lobby (Sanctuary of Dawn) Dot 2px (2304x1296) Master & Modular Props Builder
Matches the confirmed Stage 1 Dot 2px standard (2304x1296, calm low-saturation cathedral palette, Unity Point filter):
  - At 2.40x camera zoom on 1920x1080, 1 map dot = exact 2x2 screen px (half of Hero 4.08px dot size).
  - Preserves 100% of the approved Sanctuary of Dawn layout:
      * Sharp pointed 12 o'clock V-apex with real cloned diagonal moat water reflections
      * 4 flush stone bridges (NW Boss Departure, NE Wooden Barricade, SW/SE Crypt Terraces)
      * 4 lion-head waterfalls & starry reflecting moat
      * Spacious 12x12 2:1 isometric diamond floor + 4 corner gold inlays + 8-point stone-inlaid brass compass
        rendered NATIVELY at 4608x2592 using the exact same calm low-saturation palette as Stage 1!
      * All 9 standalone transparent RGBA modular props rebuilt natively at 1.2x Dot 2px scale (zero fringe, crisp Point alpha!)

Outputs:
  - Map-Production/Part1-1920x1080-Square75-StyleA/PixelArt-2px/00_lobby_sanctuary_dot2px_2304x1296.png
  - Map-Production/Part1-1920x1080-Square75-StyleA/PixelArt-2px/00_lobby_clean_base_dot2px_2304x1296.png
  - Map-Production/Part1-1920x1080-Square75-StyleA/Astella2D-1920x1080-Export/lobby_dot2px.png
  - Map-Production/Part1-1920x1080-Square75-StyleA/Astella2D-1920x1080-Export/lobby_clean_base_dot2px.png
  - Map-Production/Part1-1920x1080-Square75-StyleA/Astella2D-1920x1080-Export/Lobby-Props-Dot2px/*.png + lobby-props-layout-dot2px.json
  - Updates Native-1920x1080/00_lobby_sanctuary.png & Astella2D-1920x1080-Export/lobby.png
"""
from __future__ import annotations

import json
import math
import random
import shutil
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter
from scipy import ndimage

TOOLS_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(TOOLS_DIR))
import build_stage1_4k_master as s1_4k
import build_stage1_pixelart_variants as s1_pix
import build_lobby_modular_1920 as lmod

OUT_ROOT = s1_4k.OUT_ROOT
DOT2PX_DIR = OUT_ROOT / "PixelArt-2px"
EXPORT_DIR = s1_4k.EXPORT_DIR
NAT_DIR = s1_4k.NAT_DIR

W4, H4 = 4608, 2592  # Internal 2x master for crisp downsampling -> 2304x1296 Dot 2px
WD, HD = 2304, 1296  # Official Dot 2px resolution (2.40x -> exact 2x2 screen px per dot)
WF, HF = 1920, 1080

# Exact measured Lobby inner diamond vertices on 1920x1080 clean base (zero lantern/bridge clipping!)
S4X = W4 / WF  # 2.4
S4Y = H4 / HF  # 2.4
N_PT = (960.0 * S4X, 273.0 * S4Y)
E_PT = (1596.0 * S4X, 592.0 * S4Y)
S_PT = (960.0 * S4X, 911.0 * S4Y)
W_PT = (324.0 * S4X, 592.0 * S4Y)

# Confirmed Candidate 1 (28% · Sat ~37%): refined subtle antique-gold centerpiece matching Sanctuary mood!
LOBBY_GOLD_PEAK = (224, 200, 149)
LOBBY_GOLD_HI = (208, 182, 128)
LOBBY_GOLD_MID = (174, 149, 102)
LOBBY_GOLD_SH = (131, 110, 76)
LOBBY_COMPASS_INK = (56, 50, 57)


def build_lobby_native_4k_floor_and_compass(clean_1920: Image.Image) -> tuple[Image.Image, Image.Image]:
    """Render Lobby's 2:1 12x12 stone diamond floor, 4 gold inlays, and central compass at 4608x2592 matching Stage 1."""
    src_arr = np.array(clean_1920.convert("RGB"), dtype=np.float32)

    bx0 = int(math.floor(W_PT[0])) - 8
    by0 = int(math.floor(N_PT[1])) - 8
    bx1 = int(math.ceil(E_PT[0])) + 8
    by1 = int(math.ceil(S_PT[1])) + 8
    bw, bh = bx1 - bx0, by1 - by0

    floor_im = Image.new("RGB", (bw, bh), (84, 88, 104))
    fd = ImageDraw.Draw(floor_im)

    def loc(pt: tuple[float, float]) -> tuple[float, float]:
        return (pt[0] - bx0, pt[1] - by0)

    grid_n = 12
    rng = random.Random(20261231)

    def sample_tile_rgb(u0: float, v0: float, u1: float, v1: float) -> tuple[int, int, int]:
        uc, vc = (u0 + u1) * 0.5, (v0 + v1) * 0.5
        px = 960.0 + (1596.0 - 960.0) * uc + (324.0 - 960.0) * vc
        py = 273.0 + (592.0 - 273.0) * uc + (592.0 - 273.0) * vc
        dist_c = math.hypot((px - 960.0) / 178.0, (py - 578.0) / 106.0)
        is_corner = (uc < 0.09 and vc < 0.09) or (uc > 0.91 and vc > 0.91) or (uc > 0.91 and vc < 0.09) or (uc < 0.09 and vc > 0.91)
        if dist_c < 1.12 or is_corner:
            base_r = 85.0 + 4.5 * (vc + uc - 1.0) * 0.5
            base_g = 88.0 + 4.5 * (vc + uc - 1.0) * 0.5
            base_b = 104.0 + 4.0 * (vc + uc - 1.0) * 0.5
        else:
            x0, x1 = max(0, int(px - 14)), min(WF, int(px + 14))
            y0, y1 = max(0, int(py - 8)), min(HF, int(py + 8))
            patch = src_arr[y0:y1, x0:x1]
            pl = patch.mean(axis=2)
            valid = patch[pl > 62]
            if len(valid) > 12:
                med = np.median(valid, axis=0)
                base_r = med[0] * 0.72 + 85.0 * 0.28
                base_g = med[1] * 0.72 + 88.0 * 0.28
                base_b = med[2] * 0.72 + 104.0 * 0.28
            else:
                base_r, base_g, base_b = 85.0, 88.0, 104.0
        jitter = rng.uniform(-3.5, 3.5)
        return (
            int(max(62, min(128, round(base_r + jitter)))),
            int(max(65, min(132, round(base_g + jitter)))),
            int(max(78, min(146, round(base_b + jitter * 0.85)))),
        )

    def wobbly_segment(p0: tuple[float, float], p1: tuple[float, float], segs: int = 4, amp: float = 1.15) -> list[tuple[float, float]]:
        pts = [p0]
        dx, dy = p1[0] - p0[0], p1[1] - p0[1]
        ln = max(1.0, math.hypot(dx, dy))
        nx, ny = -dy / ln, dx / ln
        for k in range(1, segs):
            t = k / segs
            off = rng.uniform(-amp, amp)
            pts.append((p0[0] + dx * t + nx * off, p0[1] + dy * t + ny * off))
        pts.append(p1)
        return pts

    # 1a) Base stone slabs + soft stone patina
    tile_colors = {}
    for iv in range(grid_n):
        for iu in range(grid_n):
            u0, u1 = iu / grid_n, (iu + 1) / grid_n
            v0, v1 = iv / grid_n, (iv + 1) / grid_n
            p_n = loc(s1_4k.iso_lerp(N_PT, E_PT, S_PT, W_PT, u0, v0))
            p_e = loc(s1_4k.iso_lerp(N_PT, E_PT, S_PT, W_PT, u1, v0))
            p_s = loc(s1_4k.iso_lerp(N_PT, E_PT, S_PT, W_PT, u1, v1))
            p_w = loc(s1_4k.iso_lerp(N_PT, E_PT, S_PT, W_PT, u0, v1))

            r, g, b = sample_tile_rgb(u0, v0, u1, v1)
            tile_colors[(iu, iv)] = (r, g, b)
            mid_hi = (min(255, r + 11), min(255, g + 11), min(255, b + 12))
            patch_col = (max(0, r - 11), max(0, g - 11), max(0, b - 9))

            fd.polygon([p_n, p_e, p_s, p_w], fill=(r, g, b))
            for _ in range(rng.randint(1, 2)):
                du0 = rng.uniform(0.05, 0.52) / grid_n
                dv0 = rng.uniform(0.05, 0.52) / grid_n
                du1 = min(0.95 / grid_n, du0 + rng.uniform(0.26, 0.58) / grid_n)
                dv1 = min(0.95 / grid_n, dv0 + rng.uniform(0.26, 0.58) / grid_n)
                q = [
                    loc(s1_4k.iso_lerp(N_PT, E_PT, S_PT, W_PT, u0 + du0, v0 + dv0)),
                    loc(s1_4k.iso_lerp(N_PT, E_PT, S_PT, W_PT, u0 + du1, v0 + dv0 + rng.uniform(-0.04, 0.04) / grid_n)),
                    loc(s1_4k.iso_lerp(N_PT, E_PT, S_PT, W_PT, u0 + du1 + rng.uniform(-0.04, 0.04) / grid_n, v0 + dv1)),
                    loc(s1_4k.iso_lerp(N_PT, E_PT, S_PT, W_PT, u0 + du0, v0 + dv1)),
                ]
                fd.polygon(q, fill=mid_hi if rng.random() < 0.45 else patch_col)

    soft_patina = floor_im.filter(ImageFilter.GaussianBlur(radius=14))
    floor_im = Image.blend(floor_im, soft_patina, alpha=0.82)
    fd = ImageDraw.Draw(floor_im)

    # 1b) Gentle slab bevels & subtle weathered cracks (identical style to Stage 1!)
    for iv in range(grid_n):
        for iu in range(grid_n):
            u0, u1 = iu / grid_n, (iu + 1) / grid_n
            v0, v1 = iv / grid_n, (iv + 1) / grid_n
            r, g, b = tile_colors[(iu, iv)]
            hi_col = (min(255, r + 11), min(255, g + 11), min(255, b + 11))
            mid_hi = (min(255, r + 6), min(255, g + 6), min(255, b + 6))
            sh_col = (max(0, r - 12), max(0, g - 12), max(0, b - 10))

            inset = 0.0046
            q_n = loc(s1_4k.iso_lerp(N_PT, E_PT, S_PT, W_PT, u0 + inset, v0 + inset))
            q_e = loc(s1_4k.iso_lerp(N_PT, E_PT, S_PT, W_PT, u1 - inset, v0 + inset))
            q_s = loc(s1_4k.iso_lerp(N_PT, E_PT, S_PT, W_PT, u1 - inset, v1 - inset))
            q_w = loc(s1_4k.iso_lerp(N_PT, E_PT, S_PT, W_PT, u0 + inset, v1 - inset))
            fd.line([q_w, q_n, q_e], fill=hi_col, width=3)
            fd.line([q_w, q_s, q_e], fill=sh_col, width=4)

            dist_center = math.hypot((iu + 0.5) - 6.0, (iv + 0.5) - 6.0)
            is_corner_tile = (iu in (0, 11) and iv in (0, 11))
            if not is_corner_tile and dist_center > 2.2 and rng.random() < 0.34:
                edge = rng.choice([0, 1, 2, 3])
                if edge == 0:
                    su, sv = u0 + rng.uniform(0.20, 0.80) / grid_n, v0 + 0.002
                    tu, tv = su + rng.uniform(-0.24, 0.24) / grid_n, v0 + rng.uniform(0.22, 0.55) / grid_n
                elif edge == 1:
                    su, sv = u1 - 0.002, v0 + rng.uniform(0.20, 0.80) / grid_n
                    tu, tv = u1 - rng.uniform(0.22, 0.55) / grid_n, sv + rng.uniform(-0.24, 0.24) / grid_n
                elif edge == 2:
                    su, sv = u0 + rng.uniform(0.20, 0.80) / grid_n, v1 - 0.002
                    tu, tv = su + rng.uniform(-0.24, 0.24) / grid_n, v1 - rng.uniform(0.22, 0.55) / grid_n
                else:
                    su, sv = u0 + 0.002, v0 + rng.uniform(0.20, 0.80) / grid_n
                    tu, tv = u0 + rng.uniform(0.22, 0.55) / grid_n, sv + rng.uniform(-0.24, 0.24) / grid_n
                p0 = loc(s1_4k.iso_lerp(N_PT, E_PT, S_PT, W_PT, su, sv))
                p1 = loc(s1_4k.iso_lerp(N_PT, E_PT, S_PT, W_PT, su + (tu - su) * 0.40 + rng.uniform(-0.06, 0.06) / grid_n, sv + (tv - sv) * 0.40 + rng.uniform(-0.06, 0.06) / grid_n))
                p2 = loc(s1_4k.iso_lerp(N_PT, E_PT, S_PT, W_PT, tu, tv))
                fd.line([(x + 2, y + 2) for (x, y) in [p0, p1, p2]], fill=mid_hi, width=2)
                fd.line([p0, p1], fill=s1_4k.MORTAR_INK, width=4)
                fd.line([p1, p2], fill=s1_4k.CRACK_INK, width=3)

    # 2) Calm slate mortar grid lines (matching Stage 1 Dot 2px)
    for i in range(1, grid_n):
        t = i / grid_n
        for j in range(grid_n):
            s0, s1 = j / grid_n, (j + 1) / grid_n
            a = loc(s1_4k.iso_lerp(N_PT, E_PT, S_PT, W_PT, t, s0))
            b = loc(s1_4k.iso_lerp(N_PT, E_PT, S_PT, W_PT, t, s1))
            fd.line(wobbly_segment(a, b, segs=4, amp=1.15), fill=s1_4k.MORTAR_INK, width=4)
            c = loc(s1_4k.iso_lerp(N_PT, E_PT, S_PT, W_PT, s0, t))
            e = loc(s1_4k.iso_lerp(N_PT, E_PT, S_PT, W_PT, s1, t))
            fd.line(wobbly_segment(c, e, segs=4, amp=1.15), fill=s1_4k.MORTAR_INK, width=4)

    # Subtle weathered stone grain
    f_arr = np.array(floor_im, dtype=np.float32)
    np_rng = np.random.default_rng(2080)
    mottle_large = ndimage.gaussian_filter(np_rng.normal(0.0, 22.0, size=(bh, bw, 1)).astype(np.float32), sigma=(26.0, 26.0, 0.0))
    mottle_med = ndimage.gaussian_filter(np_rng.normal(0.0, 12.0, size=(bh, bw, 1)).astype(np.float32), sigma=(7.5, 7.5, 0.0))
    flum = f_arr.mean(axis=2, keepdims=True)
    non_ink = np.clip((flum - 46.0) / 28.0, 0.0, 1.0)
    f_arr = np.clip(f_arr + (mottle_large + mottle_med) * non_ink, 0.0, 255.0)
    floor_im = Image.fromarray(f_arr.astype(np.uint8), mode="RGB").convert("RGBA")

    # 3) Subtle rim AO shadow (lighter at the 4 bridge entry bands so bridges flow seamlessly!)
    ao = Image.new("RGBA", (bw, bh), (0, 0, 0, 0))
    ad = ImageDraw.Draw(ao)
    pN, pE, pS, pW = loc(N_PT), loc(E_PT), loc(S_PT), loc(W_PT)
    for w_px, alpha in [(36, 16), (18, 28), (8, 44)]:
        ad.line([pW, pN, pE], fill=(18, 16, 30, alpha), width=w_px)
    for w_px, alpha in [(22, 14), (10, 26)]:
        ad.line([pW, pS, pE], fill=(18, 16, 30, alpha), width=w_px)
    ao = ao.filter(ImageFilter.GaussianBlur(radius=9))
    floor_im.alpha_composite(ao)

    # Calm desaturation strictly on the stone floor BEFORE compositing the warm golden inlays & compass!
    floor_rgb = ImageEnhance.Color(floor_im.convert("RGB")).enhance(0.88)
    floor_im = floor_rgb.convert("RGBA")

    # 4) 4 Corner Warm Antique-Gold Diamond Inlays (N, E, S, W)
    idraw = ImageDraw.Draw(floor_im)
    for uc, vc in [(0.5 / grid_n, 0.5 / grid_n), (11.5 / grid_n, 0.5 / grid_n), (11.5 / grid_n, 11.5 / grid_n), (0.5 / grid_n, 11.5 / grid_n)]:
        du_o, dv_o = 0.25 / grid_n, 0.25 / grid_n
        du_i, dv_i = 0.19 / grid_n, 0.19 / grid_n
        outer_pts = [
            loc(s1_4k.iso_lerp(N_PT, E_PT, S_PT, W_PT, uc - du_o, vc - dv_o)),
            loc(s1_4k.iso_lerp(N_PT, E_PT, S_PT, W_PT, uc + du_o, vc - dv_o)),
            loc(s1_4k.iso_lerp(N_PT, E_PT, S_PT, W_PT, uc + du_o, vc + dv_o)),
            loc(s1_4k.iso_lerp(N_PT, E_PT, S_PT, W_PT, uc - du_o, vc + dv_o)),
        ]
        inner_pts = [
            loc(s1_4k.iso_lerp(N_PT, E_PT, S_PT, W_PT, uc - du_i, vc - dv_i)),
            loc(s1_4k.iso_lerp(N_PT, E_PT, S_PT, W_PT, uc + du_i, vc - dv_i)),
            loc(s1_4k.iso_lerp(N_PT, E_PT, S_PT, W_PT, uc + du_i, vc + dv_i)),
            loc(s1_4k.iso_lerp(N_PT, E_PT, S_PT, W_PT, uc - du_i, vc + dv_i)),
        ]
        idraw.polygon(outer_pts, outline=LOBBY_COMPASS_INK, width=7)
        idraw.polygon(outer_pts, outline=LOBBY_GOLD_MID, width=4)
        idraw.line([outer_pts[3], outer_pts[0], outer_pts[1]], fill=LOBBY_GOLD_HI, width=2)
        idraw.polygon(inner_pts, outline=LOBBY_COMPASS_INK, width=2)

    # 5) Central 8-Point Celestial Sanctuary Emblem — 1:1 faithful geometry matching original Lobby!
    #    - Outer bezel (1.00..0.945), Second zodiac ring (0.855..0.822), Double hairline inner ring (0.625/0.558)
    #    - 16 radial gold spokes connecting outer bezel (0.95) to inner double ring (0.61)
    #    - 8 tiny hand-carved celestial glyphs tucked between the 8 star points at r=0.44
    #    - 4 bold diagonal points reaching 0.89 + 4 majestic wide cardinal points reaching outer rim 1.005
    #    - Central astrolabe hub with 24 engraved slate-channel tick marks & open slate core
    ccx = 960.0 * S4X - bx0
    ccy = 579.0 * S4Y - by0
    rx, ry = 386.0, 222.0
    ss = 2
    cw, ch = int(math.ceil(rx * 2.35)) * ss, int(math.ceil(ry * 2.35)) * ss
    comp = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    cd = ImageDraw.Draw(comp)
    ox, oy = cw / 2.0, ch / 2.0
    Rx, Ry = rx * ss, ry * ss

    def ell_box(frac: float, dy: float = 0.0) -> list[float]:
        return [ox - Rx * frac, oy + dy * ss - Ry * frac, ox + Rx * frac, oy + dy * ss + Ry * frac]

    def ell_pt(frac: float, ang_deg: float) -> tuple[float, float]:
        a = math.radians(ang_deg)
        return (ox + math.cos(a) * Rx * frac, oy + math.sin(a) * Ry * frac)

    def draw_gold_ring(outer_f: float, inner_f: float, bevel_w: int = 3, col_mid=LOBBY_GOLD_MID, col_hi=LOBBY_GOLD_HI, col_sh=LOBBY_GOLD_SH) -> None:
        ring_im = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
        rd = ImageDraw.Draw(ring_im)
        rd.ellipse(ell_box(outer_f + 0.009), fill=(*LOBBY_COMPASS_INK, 220))
        rd.ellipse(ell_box(outer_f), fill=(*col_mid, 245))
        rd.arc(ell_box(outer_f - 0.004), start=190, end=350, fill=(*col_hi, 240), width=bevel_w * ss)
        rd.arc(ell_box(outer_f - 0.004), start=15, end=175, fill=(*col_sh, 235), width=bevel_w * ss)
        rd.ellipse(ell_box(inner_f + 0.009), fill=(*LOBBY_COMPASS_INK, 215))
        cut = Image.new("L", (cw, ch), 255)
        ImageDraw.Draw(cut).ellipse(ell_box(inner_f), fill=0)
        r_a = np.minimum(np.array(ring_im.split()[3]), np.array(cut))
        ring_im.putalpha(Image.fromarray(r_a, mode="L"))
        comp.alpha_composite(ring_im)

    # Very subtle stone recess under the emblem (keeps stone tiles completely visible inside!)
    cd.ellipse(ell_box(1.01, dy=3.0), fill=(26, 26, 38, 28))

    # 16 radial antique-gold spokes connecting outer bezel (0.955) -> inner double hairline ring (0.61)
    for k in range(16):
        ang = k * 22.5
        p0, p1 = ell_pt(0.955, ang), ell_pt(0.612, ang)
        cd.line([p0, p1], fill=(*LOBBY_COMPASS_INK, 200), width=6 * ss)
        cd.line([p0, p1], fill=(*LOBBY_GOLD_MID, 235), width=3 * ss)

    # Exact 3 concentric ring groups matching original [Image #1]:
    # 1) Outer bezel ring (1.00 .. 0.942)
    draw_gold_ring(1.000, 0.942, bevel_w=4)
    # 2) Second zodiac ring right inside outer bezel (0.855 .. 0.818)
    draw_gold_ring(0.855, 0.818, bevel_w=3)
    # 3) Inner double-hairline astrolabe ring (0.625 .. 0.598 and 0.568 .. 0.545)
    draw_gold_ring(0.625, 0.598, bevel_w=2, col_mid=LOBBY_GOLD_SH, col_hi=LOBBY_GOLD_MID, col_sh=LOBBY_GOLD_SH)
    draw_gold_ring(0.568, 0.545, bevel_w=2, col_mid=LOBBY_GOLD_SH, col_hi=LOBBY_GOLD_MID, col_sh=LOBBY_GOLD_SH)

    # 8 delicate carved pale-gold celestial runes tucked between the 8 star points at r=0.45
    rune_angles = [22.5, 67.5, 112.5, 157.5, 202.5, 247.5, 292.5, 337.5]
    for ridx, rang in enumerate(rune_angles):
        rc = ell_pt(0.455, rang)
        s = 7.0 * ss
        if ridx % 4 == 0:
            pts_r = [(rc[0] - s * 0.6, rc[1] - s * 0.4), (rc[0] + s * 0.4, rc[1] - s * 0.1), (rc[0] - s * 0.2, rc[1] + s * 0.6)]
        elif ridx % 4 == 1:
            pts_r = [(rc[0] - s * 0.3, rc[1] - s * 0.6), (rc[0] + s * 0.3, rc[1]), (rc[0] - s * 0.3, rc[1] + s * 0.6)]
        elif ridx % 4 == 2:
            pts_r = [(rc[0] - s * 0.5, rc[1] - s * 0.3), (rc[0], rc[1] + s * 0.4), (rc[0] + s * 0.6, rc[1] - s * 0.2)]
        else:
            pts_r = [(rc[0] - s * 0.4, rc[1] + s * 0.4), (rc[0], rc[1] - s * 0.5), (rc[0] + s * 0.5, rc[1] + s * 0.3)]
        cd.line(pts_r, fill=(*LOBBY_COMPASS_INK, 155), width=4 * ss)
        cd.line(pts_r, fill=(*LOBBY_GOLD_HI, 210), width=2 * ss)

    # Helper to draw bold, majestic 2-facet antique-gold star points matching original [Image #1]
    def draw_needle(ang_deg: float, tip_frac: float, base_frac: float, half_span_deg: float, swap_light: bool = False) -> None:
        tip = ell_pt(tip_frac, ang_deg)
        left_b = ell_pt(base_frac, ang_deg - half_span_deg)
        right_b = ell_pt(base_frac, ang_deg + half_span_deg)
        c_pt = (ox, oy)
        sh_off = 3.5 * ss
        cd.polygon(
            [(c_pt[0], c_pt[1] + sh_off), (left_b[0], left_b[1] + sh_off), (tip[0], tip[1] + sh_off), (right_b[0], right_b[1] + sh_off)],
            fill=(22, 20, 32, 65),
        )
        c1, c2 = (LOBBY_GOLD_SH, LOBBY_GOLD_HI) if swap_light else (LOBBY_GOLD_HI, LOBBY_GOLD_SH)
        cd.polygon([c_pt, left_b, tip], fill=(*c1, 250))
        cd.polygon([c_pt, tip, right_b], fill=(*c2, 250))
        # Crisp sunlit bevel highlight on the lit facet edge
        lit_edge = [right_b, tip] if swap_light else [left_b, tip]
        cd.line(lit_edge, fill=(*LOBBY_GOLD_PEAK, 225), width=2 * ss)
        cd.line([c_pt, tip], fill=(*LOBBY_COMPASS_INK, 185), width=2 * ss)
        cd.polygon([c_pt, left_b, tip, right_b], outline=(*LOBBY_COMPASS_INK, 230), width=2 * ss)

    # 4 bold diagonal points reaching past second ring (0.895), then 4 wide majestic cardinal points reaching outer bezel (1.005)!
    for ang in (45.0, 135.0, 225.0, 315.0):
        draw_needle(ang, tip_frac=0.895, base_frac=0.255, half_span_deg=23.5, swap_light=(ang in (45.0, 135.0)))
    for ang in (0.0, 90.0, 180.0, 270.0):
        draw_needle(ang, tip_frac=1.005, base_frac=0.275, half_span_deg=26.5, swap_light=(ang in (90.0,)))

    # Central Astrolabe Hub (exact layered design from [Image #1]: gold outer rim -> ticked dark slate ring -> inner gold ring -> open slate core!)
    cd.ellipse(ell_box(0.222), fill=(*LOBBY_COMPASS_INK, 235))
    cd.ellipse(ell_box(0.206), fill=(*LOBBY_GOLD_HI, 250))
    cd.arc(ell_box(0.200), start=15, end=175, fill=(*LOBBY_GOLD_SH, 240), width=4 * ss)
    cd.ellipse(ell_box(0.174), fill=(*LOBBY_COMPASS_INK, 235))
    cd.ellipse(ell_box(0.162), fill=(58, 56, 68, 250))
    # 24 fine engraved astrolabe tick marks inside the dark slate hub channel!
    for k in range(24):
        ang = k * 15.0
        t0, t1 = ell_pt(0.158, ang), ell_pt(0.118, ang)
        cd.line([t0, t1], fill=(*LOBBY_GOLD_MID, 200), width=2 * ss)
    cd.ellipse(ell_box(0.120), fill=(*LOBBY_COMPASS_INK, 230))
    cd.ellipse(ell_box(0.108), fill=(*LOBBY_GOLD_MID, 245))
    cd.ellipse(ell_box(0.088), fill=(*LOBBY_COMPASS_INK, 225))
    cd.ellipse(ell_box(0.076), fill=(80, 84, 102, 245))

    # Downsample compass from 2x supersample straight to Dot 2px (2304x1296) resolution and quantize
    # with its OWN dedicated 16-color warm antique-gold pixel palette so MEDIANCUT on the blue/slate map
    # NEVER collapses the golden compass into gray-beige!
    comp_dot_w = max(1, int(round(cw / (ss * 2.0))))
    comp_dot_h = max(1, int(round(ch / (ss * 2.0))))
    comp_dot_rgba = comp.resize((comp_dot_w, comp_dot_h), Image.Resampling.LANCZOS)
    comp_a = comp_dot_rgba.split()[3].point(lambda v: 255 if v >= 120 else (v if v >= 40 else 0))
    comp_rgb_q = comp_dot_rgba.convert("RGB").quantize(colors=16, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE).convert("RGB")
    comp_dot_final = comp_rgb_q.convert("RGBA")
    comp_dot_final.putalpha(comp_a)
    comp_dot_pos = (
        int(round((960.0 * (WD / WF)) - comp_dot_w / 2.0)),
        int(round((579.0 * (HD / HF)) - comp_dot_h / 2.0)),
    )

    mask_full = Image.new("L", (W4, H4), 0)
    ImageDraw.Draw(mask_full).polygon([N_PT, E_PT, S_PT, W_PT], fill=255)
    mask_soft = mask_full.filter(ImageFilter.GaussianBlur(radius=3.0))

    floor_full = Image.new("RGBA", (W4, H4), (0, 0, 0, 0))
    floor_full.paste(floor_im, (bx0, by0))
    return floor_full, mask_soft, (comp_dot_final, comp_dot_pos)


def extract_dot2px_lobby_props() -> dict[str, Image.Image]:
    """Extract all 9 modular Lobby props natively at 1.2x Dot 2px pixel scale with crisp 1-bit alpha & 32-color cel pixel palette!"""
    sheet = Image.open(lmod.UNIFIED_PROPS_SRC).convert("RGB")
    sw, sh = sheet.size
    cw, ch = sw // 3, sh // 2

    raw_fl = lmod._extract_chroma_cell(sheet, (0, 0, cw, ch))
    raw_orb = lmod._extract_chroma_cell(sheet, (cw, 0, cw * 2, ch))
    raw_dum = lmod._extract_chroma_cell(sheet, (cw * 2, 0, sw, ch))
    raw_open = lmod._extract_chroma_cell(sheet, (0, ch, cw, sh))
    raw_clsd = lmod._extract_chroma_cell(sheet, (cw, ch, cw * 2, sh))
    raw_bar = lmod._extract_chroma_cell(sheet, (cw * 2, ch, sw, sh))

    def to_dot2px_prop(im_rgba: Image.Image, target_w_1080: int, flip_x: bool = False, brightness: float = 0.86, cool_tint=(0.96, 0.97, 1.02)) -> Image.Image:
        tw = int(round(target_w_1080 * (WD / WF)))  # exact 1.2x Dot 2px pixel width!
        graded = lmod._grade_and_scale_prop(im_rgba, target_w=tw, flip_x=flip_x, brightness=brightness, cool_tint=cool_tint)
        # Calm saturation match (0.88x) so props harmonize with Dot 2px floor & heroes
        rgb = ImageEnhance.Color(graded.convert("RGB")).enhance(0.88)
        # Crisp 1-bit binary pixel-art alpha (zero muddy semi-transparent fringe under Point filtering!)
        a_bin = graded.split()[3].point(lambda v: 255 if v >= 128 else 0)
        # Quantize visible prop pixels cleanly into 32 crisp pixel-art tones (no dither noise!)
        q_rgb = rgb.quantize(colors=32, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE).convert("RGB")
        out = q_rgb.convert("RGBA")
        out.putalpha(a_bin)
        return out

    return {
        "prop_flowerbed_nw": to_dot2px_prop(raw_fl, 104, False, 0.89),
        "prop_flowerbed_ne": to_dot2px_prop(raw_fl, 104, True, 0.89),
        "prop_constellation_orb": to_dot2px_prop(raw_orb, 92, False, 0.90),
        "prop_practice_dummy": to_dot2px_prop(raw_dum, 110, False, 0.88),
        "prop_coffin_open_sw": to_dot2px_prop(raw_open, 100, True, 0.84),
        "prop_coffin_open_se": to_dot2px_prop(raw_open, 100, False, 0.84),
        "prop_coffin_closed_se": to_dot2px_prop(raw_clsd, 96, False, 0.84),
        "prop_coffin_closed_sw": to_dot2px_prop(raw_clsd, 96, True, 0.84),
        "prop_wooden_barricade_ne": to_dot2px_prop(raw_bar, 108, False, 0.80, (0.94, 0.94, 1.00)),
    }


def build_lobby_dot2px_all() -> tuple[Image.Image, Image.Image]:
    DOT2PX_DIR.mkdir(parents=True, exist_ok=True)
    props_dot_dir = EXPORT_DIR / "Lobby-Props-Dot2px"
    props_dot_dir.mkdir(parents=True, exist_ok=True)

    print("[1/4] Building 4608x2592 cel-art super-res of Lobby clean base (pointed V-apex + moat + 4 bridges)...")
    clean_1920 = lmod.build_lobby_clean_base(None)
    bg_4k = s1_4k.cel_art_superres_4k(clean_1920)

    print("[2/4] Rendering native 4608x2592 Lobby 12x12 diamond floor + dedicated warm antique-gold Dot 2px compass...")
    floor_4k, mask_4k, (comp_dot_im, comp_dot_pos) = build_lobby_native_4k_floor_and_compass(clean_1920)
    clean_sharp_4k = ImageEnhance.Color(bg_4k).enhance(0.90)
    clean_sharp_4k.paste(floor_4k.convert("RGB"), (0, 0), mask_4k)

    print("[3/4] Converting Lobby stone+moat base to Dot 2px (80 colors) and compositing dedicated warm-gold pixel compass...")
    clean_dot2px = s1_pix.convert_to_clean_pixel_art(clean_sharp_4k, WD, HD, n_colors=80, bayer_strength=0.8)
    clean_rgba = clean_dot2px.convert("RGBA")
    clean_rgba.alpha_composite(comp_dot_im, comp_dot_pos)
    clean_dot2px = clean_rgba.convert("RGB")

    print("[4/4] Extracting 9 Dot 2px modular props & compositing official Lobby Dot 2px (2304x1296)...")
    props_dot = extract_dot2px_lobby_props()
    for k, pim in props_dot.items():
        pim.save(props_dot_dir / f"{k}.png", format="PNG", optimize=True)

    # Compute exact 1.2x scaled layout coordinates from canonical 1920x1080 layout
    props_1080 = lmod.extract_all_lobby_props(None)
    layout_1080 = lmod.get_default_lobby_layout(props_1080)
    scale = WD / WF  # 1.2
    layout_dot: list[dict] = []
    for it in layout_1080:
        pk = it["propKey"]
        pim = props_dot[pk]
        cx_d = int(round(it["centerX"] * scale))
        py_d = int(round(it["pivotY"] * scale))
        layout_dot.append({
            **it,
            "x": cx_d - pim.width // 2,
            "y": py_d - pim.height,
            "width": pim.width,
            "height": pim.height,
            "centerX": cx_d,
            "pivotY": py_d,
        })

    # Composite Dot 2px props onto Dot 2px clean base with crisp pixel-friendly contact shadows
    canvas = clean_dot2px.convert("RGBA")
    sh_layer = Image.new("RGBA", (WD, HD), (0, 0, 0, 0))
    glow_layer = Image.new("RGBA", (WD, HD), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow_layer)

    for it in layout_dot:
        cx, py = it["centerX"], it["pivotY"]
        px, py0 = it["x"], it["y"]
        pk = it["propKey"]
        pim = props_dot[pk]
        a_ch = pim.split()[3]
        sh_strength = 0.42 if pk == "prop_wooden_barricade_ne" else 0.54
        sh_im = Image.new("RGBA", pim.size, (14, 14, 26, 255))
        sh_im.putalpha(a_ch.point(lambda v, s=sh_strength: int(v * s)))
        dx_sh = 2 if pk != "prop_wooden_barricade_ne" else -2
        dy_sh = 5 if pk != "prop_wooden_barricade_ne" else 6
        sh_layer.alpha_composite(sh_im, (px + dx_sh, py0 + dy_sh))

        if pk == "prop_constellation_orb":
            gd.ellipse([cx - 56, py - 42, cx + 56, py + 16], fill=(90, 208, 248, 30))
        elif pk.startswith("prop_flowerbed"):
            gd.ellipse([cx - 52, py - 44, cx + 52, py + 12], fill=(82, 202, 242, 24))
        elif pk.startswith("prop_coffin_open"):
            gd.ellipse([cx - 38, py - 38, cx + 38, py + 6], fill=(82, 206, 240, 18))

    sh_layer = sh_layer.filter(ImageFilter.GaussianBlur(radius=1.5))
    glow_layer = glow_layer.filter(ImageFilter.GaussianBlur(radius=8))
    canvas.alpha_composite(sh_layer)
    canvas.alpha_composite(glow_layer)
    for it in layout_dot:
        canvas.alpha_composite(props_dot[it["propKey"]], (it["x"], it["y"]))
    comp_dot2px = canvas.convert("RGB")

    # Save Official Dot 2px Master & Unity Export files + Layout JSON + FHD preview copies
    p_clean_m = DOT2PX_DIR / "00_lobby_clean_base_dot2px_2304x1296.png"
    p_comp_m = DOT2PX_DIR / "00_lobby_sanctuary_dot2px_2304x1296.png"
    clean_dot2px.save(p_clean_m, format="PNG", optimize=True)
    comp_dot2px.save(p_comp_m, format="PNG", optimize=True)
    shutil.copy2(p_clean_m, EXPORT_DIR / "lobby_clean_base_dot2px.png")
    shutil.copy2(p_comp_m, EXPORT_DIR / "lobby_dot2px.png")

    # Update FHD standard copies as well
    comp_fhd = comp_dot2px.resize((WF, HF), Image.Resampling.LANCZOS)
    comp_fhd.save(NAT_DIR / "00_lobby_sanctuary.png", format="PNG", optimize=True)
    shutil.copy2(NAT_DIR / "00_lobby_sanctuary.png", EXPORT_DIR / "lobby.png")
    clean_dot2px.resize((WF, HF), Image.Resampling.LANCZOS).save(EXPORT_DIR / "lobby_clean_base.png", format="PNG", optimize=True)

    manifest = {
        "mapId": "00_lobby_sanctuary",
        "artStyle": "Dot 2px Fine HD Pixel Art (2304x1296, 80-color calm cathedral+moat palette, Unity Filter Mode: Point)",
        "baseImage": "lobby_clean_base_dot2px.png",
        "compositedPreview": "lobby_dot2px.png",
        "sizePx": [WD, HD],
        "unityFilterMode": "Point (no filter)",
        "propsDir": "Lobby-Props-Dot2px",
        "propSprites": {k: {"file": f"{k}.png", "sizePx": [im.width, im.height]} for k, im in props_dot.items()},
        "instances": layout_dot,
    }
    (props_dot_dir / "lobby-props-layout-dot2px.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )

    print(f"  Saved {p_clean_m.name} ({p_clean_m.stat().st_size / 1024:.1f} KB)")
    print(f"  Saved {p_comp_m.name} ({p_comp_m.stat().st_size / 1024:.1f} KB)")
    print(f"  Exported {len(props_dot)} Dot 2px Lobby Props in {props_dot_dir.name}/")
    return clean_dot2px, comp_dot2px


if __name__ == "__main__":
    build_lobby_dot2px_all()
