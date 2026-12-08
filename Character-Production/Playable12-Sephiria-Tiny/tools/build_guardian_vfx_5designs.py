"""
Build 5 High-Craft, Silky-Smooth 24-Frame @ 24fps VFX Art Direction Proposals
for 01_guardian (수호기사 · 이지스 팔라딘)!

Upgraded from 8F discrete steps -> 24F @ 24fps continuous eased parametric physics:
  - Continuous cubic ease-out burst & slow-out billowing dissipation (zero abrupt jumps!)
  - Continuous ballistic particle trajectories (shards, feathers, sparks, bokeh with drag + sway)
  - Continuous pixel-by-pixel core erosion & smoke drift
  - Mathematically seamless 24F infinite periodic loop on `glyph` (여명의 성채, 0px wrap seam!)
  - Smooth descending beam head -> roaring sustained column -> gradual upward evaporation on `pillar`

Each of the 5 proposals covers 3 core Guardian VFX types (24F each = 360 frames total):
  1. impact — 십자 여명 폭발 (1-3 여명의 검격, Target Hitbox Closest Burst, 24F @ 24fps)
  2. glyph  — 여명의 성채 수호 문양 (R1 여명의 성채, Seamless 24F @ 24fps Loop)
  3. pillar — 첫 번째 아침의 성역 빛기둥 (V 필살기, 24F @ 24fps)

Outputs to:
  Character-Production/Playable12-Sephiria-Tiny/01_guardian/VFX-5Designs/
    - Preview-Guardian-VFX-5Designs-Compare.png (Master comparison board across all 5 x 3 skills)
    - Preview-Guardian-VFX-5Designs-Strips.png  (12-step smooth motion strips for all 5 proposals)
    - index.html (Interactive Live 24fps/30fps Arena Comparator with 01_guardian + Boss Hitbox!)
"""
from __future__ import annotations

import base64
import io
import json
import math
import shutil
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

REPO_ROOT = Path(__file__).resolve().parents[3]
SEPH_ROOT = REPO_ROOT / "Character-Production" / "Playable12-Sephiria-Tiny"
GUARD_ROOT = SEPH_ROOT / "01_guardian"
OUT_ROOT = GUARD_ROOT / "VFX-5Designs"

N_FRAMES = 24
FPS_DEFAULT = 24.0
S96 = 96
S192 = 192
PIVOT_96 = (48, 70)
PIVOT_192 = (96, 140)

# Rich hue-shifted 7-step Dawnlight + Cathedral + Ink palettes
INK     = (22, 14, 38, 255)
PLUM    = (64, 34, 92, 255)
CRIMSON = (196, 58, 72, 255)
AMBER   = (244, 134, 42, 255)
GOLD    = (252, 202, 68, 255)
LEMON   = (255, 240, 146, 255)
CREAM   = (255, 252, 224, 255)
WHITE   = (255, 255, 255, 255)

NAVY_D  = (20, 30, 68, 255)
NAVY    = (42, 68, 142, 255)
SAPPH   = (72, 162, 252, 255)
CYAN    = (146, 232, 255, 255)
CYAN_W  = (232, 254, 255, 255)

SMOKE_D = (74, 58, 92, 240)
SMOKE_M = (138, 118, 152, 230)
SMOKE_L = (212, 196, 214, 225)
SMOKE_H = (252, 238, 210, 235)

# Precomputed grids for fast vectorized NumPy rendering
YY96, XX96 = np.mgrid[0:S96, 0:S96].astype(np.float32)
YY192, XX192 = np.mgrid[0:S192, 0:S192].astype(np.float32)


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


def ease_in_out(x: float) -> float:
    x = clamp01(x)
    return x * x * (3.0 - 2.0 * x)


def lerp(a: float, b: float, t: float) -> float:
    return a + (b - a) * clamp01(t)


def lerp_col(c0, c1, t: float):
    t = clamp01(t)
    return tuple(int(round(c0[i] + (c1[i] - c0[i]) * t)) for i in range(4))


def with_alpha(col, mul: float):
    return (col[0], col[1], col[2], int(round(col[3] * clamp01(mul))))


def load_font(size: int, bold: bool = False):
    for p in (
        [r"C:\Windows\Fonts\malgunbd.ttf", r"C:\Windows\Fonts\segoeui.ttf"]
        if bold
        else [r"C:\Windows\Fonts\malgun.ttf", r"C:\Windows\Fonts\segoeui.ttf"]
    ):
        if Path(p).exists():
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def to_data_uri(im: Image.Image) -> str:
    bio = io.BytesIO()
    im.save(bio, format="PNG", compress_level=6)
    return "data:image/png;base64," + base64.b64encode(bio.getvalue()).decode("ascii")


def new_buf(size: int = S96) -> np.ndarray:
    return np.zeros((size, size, 4), dtype=np.uint8)


def put(buf: np.ndarray, x: int, y: int, col: tuple[int, int, int, int]):
    h, w = buf.shape[:2]
    if 0 <= x < w and 0 <= y < h:
        a = col[3]
        if a <= 0:
            return
        if a == 255 or buf[y, x, 3] == 0:
            buf[y, x] = col
        else:
            af = a / 255.0
            daf = buf[y, x, 3] / 255.0
            oa = af + daf * (1.0 - af)
            if oa > 0:
                inv = 1.0 - af
                buf[y, x, 0] = int((col[0] * af + buf[y, x, 0] * daf * inv) / oa + 0.5)
                buf[y, x, 1] = int((col[1] * af + buf[y, x, 1] * daf * inv) / oa + 0.5)
                buf[y, x, 2] = int((col[2] * af + buf[y, x, 2] * daf * inv) / oa + 0.5)
                buf[y, x, 3] = int(oa * 255.0 + 0.5)


def add_outline(buf: np.ndarray, col=INK, alpha_thresh: int = 36) -> np.ndarray:
    fg = buf[:, :, 3] > alpha_thresh
    out = buf.copy()
    nbr = np.zeros_like(fg)
    nbr[1:, :] |= fg[:-1, :]
    nbr[:-1, :] |= fg[1:, :]
    nbr[:, 1:] |= fg[:, :-1]
    nbr[:, :-1] |= fg[:, 1:]
    out[nbr & (~fg)] = col
    return out


def draw_disc(buf: np.ndarray, cx: float, cy: float, r: float, col):
    if r <= 0.25 or col[3] <= 0:
        return
    h, w = buf.shape[:2]
    x0, x1 = max(0, int(cx - r - 1)), min(w, int(cx + r + 2))
    y0, y1 = max(0, int(cy - r - 1)), min(h, int(cy + r + 2))
    if x0 >= x1 or y0 >= y1:
        return
    yy, xx = np.mgrid[y0:y1, x0:x1]
    mask = (xx - cx) ** 2 + (yy - cy) ** 2 <= r * r
    if col[3] == 255:
        buf[y0:y1, x0:x1][mask] = col
    else:
        for y, x in zip(yy[mask], xx[mask]):
            put(buf, int(x), int(y), col)


def draw_tapered_flare(buf: np.ndarray, cx: float, cy: float, ang_deg: float, length: float, base_w: float, ramp: list, curve: float = 0.0, alpha_mul: float = 1.0):
    if length < 1.0 or base_w < 0.2 or alpha_mul <= 0.02:
        return
    ang = math.radians(ang_deg)
    steps = max(12, int(length * 2.0))
    n_r = len(ramp)
    for i in range(steps + 1):
        t = i / steps
        cur_a = ang + curve * (t ** 1.55)
        r = length * t
        px = cx + r * math.cos(cur_a)
        py = cy + r * math.sin(cur_a)
        nx, ny = -math.sin(cur_a), math.cos(cur_a)
        w = base_w * ((1.0 - t) ** 1.12)
        if w < 0.35:
            c = with_alpha(ramp[min(n_r - 1, int(t * n_r))], alpha_mul)
            put(buf, int(round(px)), int(round(py)), c)
            continue
        samples = max(3, int(w * 2.2))
        for dv in np.linspace(-w, w, samples):
            ad = abs(dv) / max(w, 0.01)
            idx = min(n_r - 1, int((t * 0.62 + ad * 0.58) * n_r))
            put(buf, int(round(px + nx * dv)), int(round(py + ny * dv)), with_alpha(ramp[idx], alpha_mul))


def draw_pixel_feather(buf: np.ndarray, cx: float, cy: float, ang_deg: float, size: float = 6.0, hi=WHITE, mid=LEMON, edge=GOLD, alpha_mul: float = 1.0):
    if size < 1.5 or alpha_mul <= 0.04:
        return
    a = math.radians(ang_deg)
    ux, uy = math.cos(a), math.sin(a)
    nx, ny = -uy, ux
    hs = max(1, int(round(size / 2)))
    for k in range(-hs, hs + 1):
        t = (k + hs) / max(2 * hs, 1)
        w = int(round(math.sin(t * math.pi) * min(2.0, size * 0.32)))
        px, py = int(round(cx + ux * k)), int(round(cy + uy * k))
        put(buf, px, py, with_alpha(hi if t > 0.3 else mid, alpha_mul))
        for dv in range(1, w + 1):
            put(buf, int(round(px + nx * dv)), int(round(py + ny * dv)), with_alpha(mid if dv == 1 else edge, alpha_mul))
            put(buf, int(round(px - nx * dv)), int(round(py - ny * dv)), with_alpha(edge, alpha_mul))


def draw_pixel_shard(buf: np.ndarray, cx: float, cy: float, ang_deg: float, rx: float, ry: float, c_hi, c_mid, c_sh, outline_col=INK, alpha_mul: float = 1.0):
    if rx < 0.7 or ry < 0.7 or alpha_mul <= 0.04:
        return
    a = math.radians(ang_deg)
    ca, sa = math.cos(a), math.sin(a)
    rad = int(max(rx, ry)) + 2
    x0, x1 = max(0, int(cx) - rad), min(buf.shape[1] - 1, int(cx) + rad)
    y0, y1 = max(0, int(cy) - rad), min(buf.shape[0] - 1, int(cy) + rad)
    if x0 >= x1 or y0 >= y1:
        return
    # Local compact temp buffer for ultra-fast outlining
    w_loc, h_loc = x1 - x0 + 3, y1 - y0 + 3
    tmp = np.zeros((h_loc, w_loc, 4), dtype=np.uint8)
    for y in range(y0, y1 + 1):
        dy = y - cy
        for x in range(x0, x1 + 1):
            dx = x - cx
            lx = dx * ca + dy * sa
            ly = -dx * sa + dy * ca
            if abs(lx) / max(rx, 0.5) + abs(ly) / max(ry, 0.5) <= 1.0:
                col = c_hi if (lx < 0 and ly < 0) else (c_mid if ly <= 0.2 else c_sh)
                tmp[y - y0 + 1, x - x0 + 1] = with_alpha(col, alpha_mul)
    if outline_col is not None and alpha_mul > 0.25:
        tmp = add_outline(tmp, with_alpha(outline_col, alpha_mul), alpha_thresh=24)
    for ly in range(h_loc):
        gy = y0 - 1 + ly
        if 0 <= gy < buf.shape[0]:
            for lx in range(w_loc):
                if tmp[ly, lx, 3] > 0:
                    gx = x0 - 1 + lx
                    if 0 <= gx < buf.shape[1]:
                        put(buf, gx, gy, tuple(int(v) for v in tmp[ly, lx]))


def draw_broken_shock_ring(buf: np.ndarray, cx: float, cy: float, rx: float, ry: float, thick: float, ramp: list, phase: float = 0.0, gaps: int = 4, alpha_mul: float = 1.0):
    if rx < 1.0 or thick < 0.35 or alpha_mul <= 0.03:
        return
    steps = max(72, int(rx * 5.2))
    n_r = len(ramp)
    ratio = ry / max(rx, 1.0)
    for i in range(steps):
        ang = 2 * math.pi * (i / steps)
        mod = math.sin(ang * gaps + phase) * 0.5 + 0.5 if gaps > 0 else 1.0
        if gaps > 0 and mod < 0.22:
            continue
        local_t = thick * (0.45 + 0.85 * mod) if gaps > 0 else thick
        for dr in np.linspace(-local_t * 0.5, local_t * 0.5, max(3, int(local_t * 2.2))):
            px = int(round(cx + (rx + dr) * math.cos(ang)))
            py = int(round(cy + (ry + dr * ratio) * math.sin(ang)))
            ad = abs(dr) / max(local_t * 0.55, 0.01)
            front_boost = 0.24 if math.sin(ang) > 0.1 else 0.0
            idx = min(n_r - 1, max(0, int((ad * 0.85 - front_boost) * n_r)))
            put(buf, px, py, with_alpha(ramp[idx], alpha_mul))


def draw_cloud_cluster(buf: np.ndarray, lobes: list[tuple[float, float, float]], c_hi, c_mid, c_sh, c_dark, erode_holes: list[tuple[float, float, float]] | None = None, outline_col=INK, alpha_mul: float = 1.0):
    if alpha_mul <= 0.04 or not lobes:
        return
    field = np.zeros((S96, S96), dtype=np.float32)
    light = np.zeros((S96, S96), dtype=np.float32)
    for lx, ly, lr in lobes:
        if lr <= 0.4:
            continue
        d2 = (XX96 - lx) ** 2 + (YY96 - ly) ** 2
        inside = np.clip(1.0 - d2 / (lr * lr), 0.0, 1.0)
        field = np.maximum(field, inside)
        dl2 = (XX96 - (lx - lr * 0.28)) ** 2 + (YY96 - (ly - lr * 0.30)) ** 2
        l_val = np.clip(1.0 - dl2 / ((lr * 0.92) ** 2), 0.0, 1.0)
        light = np.maximum(light, l_val * (inside > 0))
    if erode_holes:
        for hx, hy, hr in erode_holes:
            if hr <= 0.3:
                continue
            d2 = (XX96 - hx) ** 2 + (YY96 - hy) ** 2
            field[d2 < hr * hr] = 0.0
    tmp = new_buf(S96)
    m_all = field > 0.04
    if not np.any(m_all):
        return
    tmp[m_all] = with_alpha(c_dark, alpha_mul)
    tmp[m_all & ((light > 0.22) | (field > 0.36))] = with_alpha(c_sh, alpha_mul)
    tmp[m_all & ((light > 0.48) | (field > 0.62))] = with_alpha(c_mid, alpha_mul)
    tmp[m_all & ((light > 0.72) | (field > 0.84))] = with_alpha(c_hi, alpha_mul)
    if outline_col is not None and alpha_mul > 0.2:
        tmp = add_outline(tmp, with_alpha(outline_col, alpha_mul), alpha_thresh=24)
    # Alpha composite tmp onto buf vectorized
    sa = tmp[:, :, 3:4].astype(np.float32) / 255.0
    da = buf[:, :, 3:4].astype(np.float32) / 255.0
    oa = sa + da * (1.0 - sa)
    safe_oa = np.where(oa > 1e-5, oa, 1.0)
    buf[:, :, :3] = np.clip((tmp[:, :, :3].astype(np.float32) * sa + buf[:, :, :3].astype(np.float32) * da * (1.0 - sa)) / safe_oa, 0, 255).astype(np.uint8)
    buf[:, :, 3:4] = np.clip(oa * 255.0, 0, 255).astype(np.uint8)


def apply_bloom(buf: np.ndarray, radius: float = 3.2, strength: float = 0.75, tint_rgb=None) -> np.ndarray:
    arr = buf.copy()
    lum = arr[:, :, 0].astype(np.float32) * 0.3 + arr[:, :, 1].astype(np.float32) * 0.59 + arr[:, :, 2].astype(np.float32) * 0.11
    bright = np.zeros_like(arr)
    mask = (arr[:, :, 3] > 60) & (lum > 145)
    bright[mask] = arr[mask]
    if tint_rgb is not None:
        for c in range(3):
            bright[mask, c] = np.clip(bright[mask, c] * 0.65 + tint_rgb[c] * 0.35, 0, 255).astype(np.uint8)
    blurred = np.asarray(Image.fromarray(bright, "RGBA").filter(ImageFilter.GaussianBlur(radius=radius)))
    out_f = arr.astype(np.float32)
    bl_f = blurred.astype(np.float32)
    bl_a = (bl_f[:, :, 3:4] / 255.0) * strength
    out_f[:, :, :3] = np.clip(out_f[:, :, :3] + bl_f[:, :, :3] * bl_a, 0, 255)
    out_f[:, :, 3:4] = np.clip(np.maximum(out_f[:, :, 3:4], bl_f[:, :, 3:4] * strength * 1.15), 0, 255)
    return out_f.astype(np.uint8)


# ==============================================================================
# PROPOSAL 1: 01_sephiria_cluster (24F @ 24fps 정통 클러스터 도트 · 연속 연기 침식)
# ==============================================================================

P1_CLUSTER_SEEDS = [
    # (angle_deg, base_dist, speed, r_peak, drift_y)
    (-145, 7.0, 26.0, 12.0, -9.0),
    (-120, 5.5, 22.0,  9.5, -12.0),
    (-165, 8.0, 25.0,  8.5, -5.0),
    (-35,  7.0, 26.5, 11.8, -8.5),
    (-60,  5.5, 22.5,  9.2, -11.5),
    (-15,  8.0, 24.5,  8.2, -5.0),
    (-90,  6.5, 24.0, 10.5, -14.0),
    (-76,  5.0, 20.5,  8.0, -12.5),
    (145,  6.5, 20.0,  9.5,  3.5),
    (35,   6.5, 20.5,  9.5,  3.5),
    (90,   5.5, 15.0,  8.0,  5.5),
]


def p1_impact() -> list[Image.Image]:
    cx, cy = 48.0, 52.0
    ramp_holy = [WHITE, CREAM, LEMON, GOLD, AMBER, CRIMSON]
    fs = []
    for fi in range(N_FRAMES):
        t = fi / (N_FRAMES - 1)
        b = new_buf(S96)

        # 1. Ground shockwave ring (continuous ease-out expansion & smooth fade!)
        if t < 0.78:
            u = ease_out_cubic(remap(t, 0.04, 0.78))
            rx = lerp(10.0, 44.0, u)
            ry = rx * 0.34
            th = lerp(4.4, 1.0, u) * clamp01(remap(t, 0.0, 0.14))
            al = 1.0 - ease_in_quad(remap(t, 0.45, 0.78))
            ramp = [WHITE, LEMON, GOLD, AMBER, PLUM] if t < 0.35 else [GOLD, AMBER, CRIMSON, PLUM]
            draw_broken_shock_ring(b, cx, 70, rx, ry, th, ramp, phase=0.2 + t * 3.8, gaps=3 if t < 0.42 else 5, alpha_mul=al)

        # 2. Continuous volumetric fire -> billowing rim-lit pixel smoke transition with smooth core erosion!
        if t < 0.14:
            # Anticipation inward spark compression
            u = ease_in_quad(remap(t, 0.0, 0.14))
            r0 = lerp(4.0, 11.0, u)
            draw_cloud_cluster(b, [(cx, cy, r0), (cx - 4 * u, cy + 2 * u, r0 * 0.6), (cx + 4 * u, cy - 2 * u, r0 * 0.6)], WHITE, CREAM, LEMON, GOLD, outline_col=INK)
        elif t < 0.92:
            u = ease_out_cubic(remap(t, 0.14, 0.90))
            smoke_blend = ease_in_out(remap(t, 0.36, 0.62))
            fade = 1.0 - ease_in_quad(remap(t, 0.70, 0.92))
            # Smoothly interpolate fire palette -> rim-lit dawn smoke palette!
            c_hi   = lerp_col(WHITE, SMOKE_H, smoke_blend)
            c_mid  = lerp_col(LEMON, SMOKE_L, smoke_blend)
            c_sh   = lerp_col(GOLD,  SMOKE_M, smoke_blend)
            c_dark = lerp_col(AMBER, SMOKE_D, smoke_blend)
            if t > 0.62:
                c_hi   = lerp_col(SMOKE_H, SMOKE_M, remap(t, 0.62, 0.88))
                c_mid  = lerp_col(SMOKE_L, SMOKE_D, remap(t, 0.62, 0.88))
                c_sh   = lerp_col(SMOKE_M, PLUM,    remap(t, 0.62, 0.88))
                c_dark = lerp_col(SMOKE_D, INK,     remap(t, 0.62, 0.88))

            lobes = []
            # Central fireball core present during early burst, shrinks smoothly as erosion opens!
            core_r = lerp(17.5, 0.0, ease_in_quad(remap(t, 0.16, 0.44)))
            if core_r > 0.6:
                lobes.append((cx, cy - u * 3.0, core_r))
            for ang_d, bd, spd, rp, dy in P1_CLUSTER_SEEDS:
                a = math.radians(ang_d)
                dist = bd + spd * u
                # Radius swells quickly on burst, then smoothly thins as smoke dissipates!
                grow = ease_out_quad(remap(t, 0.14, 0.32))
                shrink = 1.0 - 0.72 * ease_in_quad(remap(t, 0.42, 0.92))
                r_cur = rp * grow * shrink
                lx = cx + dist * math.cos(a)
                ly = cy + dist * 0.86 * math.sin(a) + dy * (u ** 1.3)
                lobes.append((lx, ly, r_cur))

            # Smooth continuous core erosion holes (zero snap!)
            holes = []
            er_main = lerp(0.0, 21.0, ease_out_quad(remap(t, 0.24, 0.68)))
            if er_main > 0.6:
                holes.append((cx, cy + 1.0, er_main))
            er_sub = lerp(0.0, 6.2, ease_out_quad(remap(t, 0.48, 0.86)))
            if er_sub > 0.5:
                for ang_d in (-142, -38, -90):
                    a = math.radians(ang_d)
                    d_h = 12.0 + 18.0 * u
                    holes.append((cx + d_h * math.cos(a), cy + d_h * 0.85 * math.sin(a) - 6.0 * u, er_sub))
            draw_cloud_cluster(b, lobes, c_hi, c_mid, c_sh, c_dark, erode_holes=holes, outline_col=INK, alpha_mul=fade)

        # 3. Continuous tapered holy-cross energy flares (build sharply -> snap peak -> smoothly retract!)
        if t < 0.54:
            if t < 0.16:
                fl_s = ease_out_quad(remap(t, 0.0, 0.16))
                fl_a = 1.0
            else:
                fl_s = 1.0 - 0.35 * ease_in_quad(remap(t, 0.16, 0.54))
                fl_a = 1.0 - ease_in_quad(remap(t, 0.28, 0.54))
            for a, L, bw in [(0, 40, 5.2), (180, 38, 5.0), (-90, 42, 5.4), (90, 24, 4.2), (-42, 26, 3.0), (42, 24, 2.8), (138, 25, 2.8), (-138, 26, 3.0)]:
                draw_tapered_flare(b, cx, cy, a, L * fl_s, bw * (0.4 + 0.6 * fl_s), ramp_holy, curve=0.05 if abs(a) == 42 else 0.0, alpha_mul=fl_a)

        # 4. Smoothly fluttering angelic golden feathers drifting outward on sinusoidal arcs!
        if t >= 0.18:
            fu = ease_out_cubic(remap(t, 0.18, 1.0))
            fa = 1.0 - ease_in_quad(remap(t, 0.72, 1.0))
            for side, sy0, spd_x, ph in [(-1, -10, 31, 0.0), (1, -8, 30, 1.7), (-0.4, -18, 22, 3.1), (0.6, -16, 24, 4.4)]:
                fx = cx + side * (8 + spd_x * fu) + math.sin(t * 10.0 + ph) * 2.5
                fy = cy + sy0 - 22.0 * fu + math.cos(t * 7.0 + ph) * 2.0
                ang = side * (-30 + 65 * fu) + math.sin(t * 12.0 + ph) * 18.0
                draw_pixel_feather(b, fx, fy, ang, size=lerp(6.5, 4.0, fu), alpha_mul=fa)

        fs.append(Image.fromarray(b, "RGBA"))
    return fs


def p1_glyph() -> list[Image.Image]:
    """Mathematically seamless 24F @ 24fps infinite loop (0px seam between F23 and F0!)."""
    cx, cy = PIVOT_96
    fs = []
    for fi in range(N_FRAMES):
        p = fi / N_FRAMES  # exact periodic [0, 1)
        tau = 2.0 * math.pi * p
        b = new_buf(S96)
        pulse = 1.0 + 0.035 * math.sin(tau)
        rx, ry = 34.0 * pulse, 13.0 * pulse
        draw_broken_shock_ring(b, cx, cy, rx + 2, ry + 1, 2.2, [INK, PLUM], gaps=0)
        draw_broken_shock_ring(b, cx, cy, rx, ry, 3.2, [WHITE, LEMON, GOLD, AMBER], phase=tau, gaps=0)
        draw_broken_shock_ring(b, cx, cy, rx * 0.62, ry * 0.62, 2.0, [CREAM, GOLD, AMBER], phase=-tau, gaps=4)
        # Breathing inner cross
        cross_s = 0.78 + 0.08 * math.sin(tau)
        for a, L in [(0, rx * cross_s), (180, rx * cross_s), (-90, ry * cross_s), (90, ry * cross_s)]:
            draw_tapered_flare(b, cx, cy, a, L, 2.2, [WHITE, LEMON, GOLD])
        # Seamless orbiting rising wisps & swaying feathers (u wraps cleanly with smooth fade-in & fade-out!)
        for idx in range(6):
            u = (p + idx / 6.0) % 1.0
            a = tau * 0.5 + idx * (math.pi / 3.0)
            px = cx + (rx - 4) * math.cos(a)
            py = cy + (ry - 2) * math.sin(a) - 30.0 * u
            env = math.sin(u * math.pi)
            draw_cloud_cluster(b, [(px, py, 3.2 * (0.4 + 0.6 * env))], WHITE, LEMON, GOLD, AMBER, outline_col=INK, alpha_mul=env)
        for idx in range(3):
            u = (p + idx / 3.0) % 1.0
            env = math.sin(u * math.pi)
            fx = cx + math.sin(u * 2.0 * math.pi + idx * 2.1) * 20.0
            fy = cy - 4.0 - 34.0 * u
            draw_pixel_feather(b, fx, fy, math.cos(u * 2.0 * math.pi + idx) * 35.0, size=5.5, alpha_mul=env)
        fs.append(Image.fromarray(b, "RGBA"))
    return fs


def p1_pillar() -> list[Image.Image]:
    cx, cy = PIVOT_96
    fs = []
    for fi in range(N_FRAMES):
        t = fi / (N_FRAMES - 1)
        b = new_buf(S96)
        # Smooth descending beam head (F0..F3) -> roaring wide pillar (F4..F14) -> graceful narrowing (F15..F23)
        y_bot = int(round(lerp(8.0, cy + 2.0, ease_out_cubic(remap(t, 0.0, 0.16)))))
        if t < 0.24:
            hw = lerp(3.5, 21.0, ease_out_cubic(remap(t, 0.04, 0.24)))
        elif t < 0.64:
            hw = 21.0 + math.sin(t * 28.0) * 1.4 - 3.0 * remap(t, 0.24, 0.64)
        else:
            hw = lerp(18.0, 0.0, ease_in_quad(remap(t, 0.64, 0.96)))

        if hw >= 1.2:
            pil = new_buf(S96)
            wob_amp = min(2.0, hw * 0.1)
            fade_p = 1.0 - ease_in_quad(remap(t, 0.78, 0.98))
            for y in range(0, min(S96, y_bot + 1)):
                wob = math.sin(y * 0.20 - t * 18.0) * wob_amp
                flare_bot = max(0.0, (y - (cy - 18)) * 0.42) * clamp01(remap(t, 0.14, 0.26)) * (1.0 - remap(t, 0.62, 0.88))
                cur_hw = int(round(hw + flare_bot))
                for dx in range(-cur_hw, cur_hw + 1):
                    ad = abs(dx) / max(cur_hw, 1)
                    col = WHITE if ad < 0.28 else (CREAM if ad < 0.52 else (LEMON if ad < 0.72 else (GOLD if ad < 0.88 else AMBER)))
                    put(pil, int(round(cx + dx + wob)), y, with_alpha(col, fade_p))
            # Smooth upward-traveling dissolution cutouts during tail
            if t > 0.58:
                cut_w = int(round(lerp(1.0, 5.0, remap(t, 0.58, 0.92))))
                for y in range(0, min(S96, y_bot), 2):
                    gx = int(cx + math.sin(y * 0.16 - t * 16.0) * (hw * 0.55))
                    pil[y:y + 2, max(0, gx - cut_w):min(S96, gx + cut_w), 3] = 0
            pil = add_outline(pil, with_alpha(INK if t < 0.65 else PLUM, fade_p), alpha_thresh=24)
            fg = pil[:, :, 3] > 0
            b[fg] = pil[fg]

        # Ground shockwave + billowing continuous cloud base!
        if t >= 0.10:
            gu = ease_out_cubic(remap(t, 0.10, 0.92))
            ga = 1.0 - ease_in_quad(remap(t, 0.68, 0.96))
            draw_broken_shock_ring(b, cx, cy, lerp(14.0, 44.0, gu), lerp(5.0, 15.0, gu), lerp(4.2, 1.2, gu), [WHITE, LEMON, GOLD, AMBER, PLUM], phase=t * 5.0, gaps=3 if t < 0.55 else 5, alpha_mul=ga)
            # Continuous billowing base clouds smoothly transitioning fire -> rim-lit smoke!
            sb = ease_in_out(remap(t, 0.45, 0.72))
            c_hi = lerp_col(WHITE, SMOKE_H, sb); c_mid = lerp_col(LEMON, SMOKE_L, sb)
            c_sh = lerp_col(GOLD, SMOKE_M, sb);  c_dk = lerp_col(AMBER, SMOKE_D, sb)
            s = lerp(9.5, 4.0, ease_in_quad(remap(t, 0.22, 0.92))) * clamp01(remap(t, 0.12, 0.24))
            spread = 14.0 + 16.0 * gu
            lobes = [
                (cx - spread, cy - 2 - 4 * gu, s), (cx - spread - 6, cy + 1 - 2 * gu, s * 0.75), (cx - spread * 0.55, cy + 3, s * 0.85),
                (cx + spread, cy - 2 - 4 * gu, s), (cx + spread + 6, cy + 1 - 2 * gu, s * 0.75), (cx + spread * 0.55, cy + 3, s * 0.85),
                (cx, cy + 4 - 2 * gu, s * 0.82),
            ]
            holes = [(cx - spread, cy - 1 - 3 * gu, lerp(0.0, 4.5, remap(t, 0.48, 0.85))), (cx + spread, cy - 1 - 3 * gu, lerp(0.0, 4.5, remap(t, 0.48, 0.85)))]
            draw_cloud_cluster(b, lobes, c_hi, c_mid, c_sh, c_dk, erode_holes=holes, outline_col=INK, alpha_mul=ga)

        # Spiraling angelic feathers rising continuously around the pillar!
        for idx in range(6):
            u = remap(t, 0.08 + idx * 0.03, 0.98)
            if 0.0 < u < 1.0:
                ang = idx * 1.05 + u * 5.2
                fx = cx + (16.0 + 18.0 * u) * math.cos(ang)
                fy = cy - 6.0 - 52.0 * u
                draw_pixel_feather(b, fx, fy, math.degrees(ang), size=lerp(6.0, 3.8, u), alpha_mul=math.sin(u * math.pi))

        fs.append(Image.fromarray(b, "RGBA"))
    return fs


# ==============================================================================
# PROPOSAL 2: 02_gothic_stained_glass (24F @ 24fps 성당 스테인드글라스 · 회전 유리 파편)
# ==============================================================================

def draw_gothic_rose(buf: np.ndarray, cx: int, cy: int, rx: float, ry: float, rot: float = 0.0, filled: bool = True, alpha_mul: float = 1.0):
    if rx < 2.0 or ry < 1.0 or alpha_mul <= 0.03:
        return
    if filled:
        x0, x1 = max(0, int(cx - rx - 1)), min(S96, int(cx + rx + 2))
        y0, y1 = max(0, int(cy - ry - 1)), min(S96, int(cy + ry + 2))
        nx = (XX96[y0:y1, x0:x1] - cx) / max(rx, 0.5)
        ny = (YY96[y0:y1, x0:x1] - cy) / max(ry, 0.5)
        d = np.hypot(nx, ny)
        inside = d <= 0.96
        if np.any(inside):
            ang = np.arctan2(ny, nx) + rot
            sector = (((ang + math.pi) / (2.0 * math.pi)) * 8.0).astype(np.int32) % 8
            tmp = np.zeros((y1 - y0, x1 - x0, 4), dtype=np.uint8)
            m1 = inside & (d < 0.36)
            m2 = inside & (d >= 0.36) & (d < 0.72) & (sector % 2 == 0)
            m3 = inside & (d >= 0.36) & (d < 0.72) & (sector % 2 == 1)
            m4 = inside & (d >= 0.72)
            tmp[m1] = (255, 240, 146, int(175 * alpha_mul))
            tmp[m2] = (72, 162, 252, int(165 * alpha_mul))
            tmp[m3] = (42, 68, 142, int(195 * alpha_mul))
            tmp[m4] = (20, 30, 68, int(210 * alpha_mul))
            sub = buf[y0:y1, x0:x1]
            sa = tmp[:, :, 3:4].astype(np.float32) / 255.0
            da = sub[:, :, 3:4].astype(np.float32) / 255.0
            oa = sa + da * (1.0 - sa)
            safe_oa = np.where(oa > 1e-5, oa, 1.0)
            sub[:, :, :3] = np.clip((tmp[:, :, :3].astype(np.float32) * sa + sub[:, :, :3].astype(np.float32) * da * (1.0 - sa)) / safe_oa, 0, 255).astype(np.uint8)
            sub[:, :, 3:4] = np.clip(oa * 255.0, 0, 255).astype(np.uint8)
    draw_broken_shock_ring(buf, cx, cy, rx, ry, 2.3, [WHITE, LEMON, GOLD], gaps=0, alpha_mul=alpha_mul)
    draw_broken_shock_ring(buf, cx, cy, rx * 0.70, ry * 0.70, 1.5, [LEMON, GOLD], gaps=0, alpha_mul=alpha_mul)
    draw_broken_shock_ring(buf, cx, cy, rx * 0.36, ry * 0.36, 1.4, [WHITE, CYAN], gaps=0, alpha_mul=alpha_mul)
    for i in range(8):
        a = rot + i * (math.pi / 4.0)
        x1 = cx + rx * 0.96 * math.cos(a)
        y1 = cy + ry * 0.96 * math.sin(a)
        steps = max(8, int(rx))
        for k in range(steps + 1):
            tk = k / steps
            put(buf, int(round(cx + (x1 - cx) * tk)), int(round(cy + (y1 - cy) * tk)), with_alpha(WHITE if tk < 0.35 else GOLD, alpha_mul))
        jx, jy = cx + rx * 0.84 * math.cos(a + math.pi / 8.0), cy + ry * 0.84 * math.sin(a + math.pi / 8.0)
        draw_disc(buf, jx, jy, 1.5, with_alpha(CYAN_W if i % 2 == 0 else LEMON, alpha_mul))


def p2_impact() -> list[Image.Image]:
    cx, cy = 48.0, 50.0
    fs = []
    for fi in range(N_FRAMES):
        t = fi / (N_FRAMES - 1)
        b = new_buf(S96)
        # 1. Ground rose-window blooming & dissolving smoothly
        if t < 0.88:
            gu = ease_out_cubic(remap(t, 0.04, 0.86))
            ga = 1.0 - ease_in_quad(remap(t, 0.44, 0.88))
            draw_gothic_rose(b, int(cx), 70, lerp(12.0, 39.0, gu), lerp(4.5, 14.0, gu), rot=t * 1.4, filled=(t < 0.34), alpha_mul=ga)
        # 2. Central vertical stained-glass rose window locking & shattering at t=0.22!
        if t < 0.36:
            ru = ease_out_quad(remap(t, 0.0, 0.22))
            ra = 1.0 - ease_in_quad(remap(t, 0.22, 0.36))
            draw_gothic_rose(b, int(cx), int(cy), lerp(9.0, 25.0, ru), lerp(9.0, 25.0, ru), rot=t * 1.8, filled=(t < 0.28), alpha_mul=ra)
        # 3. Blazing sapphire & gold cathedral cross spear-burst!
        if t < 0.56:
            su = ease_out_quad(remap(t, 0.02, 0.18))
            sa = 1.0 - ease_in_quad(remap(t, 0.26, 0.56))
            for a, L, bw, ramp in [
                (-90, 42, 5.2, [WHITE, CREAM, LEMON, GOLD, NAVY]),
                (90,  26, 4.4, [WHITE, CREAM, LEMON, GOLD, NAVY]),
                (0,   38, 4.6, [WHITE, CYAN_W, CYAN, SAPPH, NAVY]),
                (180, 38, 4.6, [WHITE, CYAN_W, CYAN, SAPPH, NAVY]),
            ]:
                draw_tapered_flare(b, cx, cy, a, L * su, bw * (0.4 + 0.6 * su), ramp, alpha_mul=sa)
            draw_disc(b, cx, cy, 6.8 * sa, with_alpha(WHITE, sa))
        # 4. Continuous ballistic shattering stained-glass shards (smooth spin + drag + gravity/sparkle!)
        if t >= 0.16:
            su = ease_out_cubic(remap(t, 0.16, 0.98))
            fa = 1.0 - ease_in_quad(remap(t, 0.66, 0.98))
            for idx in range(12):
                base_a = idx * 30.0 + 15.0
                rad = 10.0 + (26.0 + (idx % 3) * 8.0) * su
                sx = cx + rad * math.cos(math.radians(base_a))
                sy = cy + rad * 0.85 * math.sin(math.radians(base_a)) - 7.0 * su + 9.0 * (su ** 2.2)
                spin = base_a + (1 if idx % 2 == 0 else -1) * (160.0 * su)
                sz = lerp(5.4, 2.0, su)
                if idx % 3 == 0:
                    draw_pixel_shard(b, sx, sy, spin, sz, sz * 0.56, WHITE, CYAN, SAPPH, NAVY_D, alpha_mul=fa)
                elif idx % 3 == 1:
                    draw_pixel_shard(b, sx, sy, spin, sz * 0.95, sz * 0.56, WHITE, LEMON, GOLD, INK, alpha_mul=fa)
                else:
                    draw_pixel_shard(b, sx, sy, spin, sz * 0.88, sz * 0.55, WHITE, CREAM, NAVY, INK, alpha_mul=fa)
        fs.append(Image.fromarray(b, "RGBA"))
    return fs


def p2_glyph() -> list[Image.Image]:
    """Mathematically seamless 24F @ 24fps Gothic Rose-Window Sanctum Loop (exact 1/8th rotation = 0px seam!)."""
    cx, cy = PIVOT_96
    fs = []
    for fi in range(N_FRAMES):
        p = fi / N_FRAMES
        tau = 2.0 * math.pi * p
        b = new_buf(S96)
        # Rotate by exact 2pi/8 = pi/4 over 24 frames -> 8-fold symmetry makes F23->F0 100% seamless!
        rot = p * (math.pi / 4.0)
        pulse = 1.0 + 0.03 * math.sin(tau)
        rx, ry = 36.0 * pulse, 14.0 * pulse
        draw_gothic_rose(b, cx, cy, rx, ry, rot=rot, filled=True)
        # Soft shimmering cathedral light curtain
        for idx in range(7):
            x = int(cx - 24 + idx * 8)
            shimmer = 0.65 + 0.35 * math.sin(tau + idx * 1.1)
            for y in range(cy - 24, cy - 2):
                al = int(42 * shimmer * (1.0 - (cy - y) / 26.0))
                put(b, x, y, (146, 232, 255, al))
        # Seamless orbiting rising stained-glass crystal shards!
        for idx in range(8):
            u = (p + idx / 8.0) % 1.0
            env = math.sin(u * math.pi)
            a = tau * 0.5 + idx * (math.pi / 4.0)
            sx = cx + (rx - 4) * math.cos(a)
            sy = cy + (ry - 2) * math.sin(a) - 28.0 * u
            draw_pixel_shard(b, sx, sy, 90 + math.sin(tau + idx) * 20, 2.2, 3.8, WHITE, CYAN if idx % 2 == 0 else LEMON, SAPPH if idx % 2 == 0 else GOLD, NAVY_D, alpha_mul=env)
        fs.append(Image.fromarray(b, "RGBA"))
    return fs


def p2_pillar() -> list[Image.Image]:
    cx, cy = PIVOT_96
    fs = []
    for fi in range(N_FRAMES):
        t = fi / (N_FRAMES - 1)
        b = new_buf(S96)
        inten = lerp(0.32, 1.0, ease_out_quad(remap(t, 0.0, 0.14))) * (1.0 - ease_in_quad(remap(t, 0.68, 0.98)))
        y_bot = int(round(lerp(18.0, cy + 1.0, ease_out_cubic(remap(t, 0.0, 0.18)))))
        # Floating top Gothic Rose-Window portal blooming & closing smoothly
        portal_s = lerp(0.38, 1.0, ease_out_quad(remap(t, 0.0, 0.16))) * (1.0 - ease_in_quad(remap(t, 0.72, 0.96)))
        if portal_s > 0.05:
            draw_gothic_rose(b, cx, 14, 24.0 * portal_s, 9.0 * portal_s, rot=t * 2.4, filled=True, alpha_mul=portal_s)
        # Central golden cathedral light shaft + flanking sapphire crepuscular rays
        hw = int(round(lerp(3.0, 16.0, ease_out_cubic(remap(t, 0.04, 0.24))) * (1.0 - ease_in_quad(remap(t, 0.66, 0.96)))))
        if hw >= 1 and inten > 0.04:
            for y in range(13, min(S96, y_bot + 1)):
                for dx in range(-hw, hw + 1):
                    ad = abs(dx) / max(hw, 1)
                    col = WHITE if ad < 0.28 else (CREAM if ad < 0.55 else (LEMON if ad < 0.78 else GOLD))
                    put(b, cx + dx, y, (col[0], col[1], col[2], int(235 * inten)))
            ray_a = clamp01(remap(t, 0.14, 0.28)) * (1.0 - ease_in_quad(remap(t, 0.58, 0.88)))
            if ray_a > 0.05:
                for side in (-1, 1):
                    for y in range(15, min(S96, y_bot)):
                        tk = (y - 15) / max(cy - 15, 1)
                        rx_c = cx + side * (8.0 + tk * 14.0)
                        for dx in range(-3, 4):
                            put(b, int(rx_c + dx), y, (146, 232, 255, int((155 if abs(dx) <= 1 else 78) * ray_a)))
        # Ground rose window + smoothly rising rotating glass shards
        if t >= 0.08:
            gu = ease_out_cubic(remap(t, 0.08, 0.88))
            ga = 1.0 - ease_in_quad(remap(t, 0.72, 0.98))
            draw_gothic_rose(b, cx, cy, lerp(14.0, 38.0, gu), lerp(5.0, 14.0, gu), rot=-t * 2.0, filled=(t < 0.62), alpha_mul=ga)
            for idx in range(10):
                u = remap(t, 0.10 + idx * 0.025, 0.98)
                if 0.0 < u < 1.0:
                    a = idx * 0.63 + u * 5.0
                    sx = cx + (12.0 + 22.0 * u) * math.cos(a)
                    sy = cy - 4.0 - 52.0 * u
                    draw_pixel_shard(b, sx, sy, math.degrees(a), 3.2, 2.0, WHITE, CYAN if idx % 2 == 0 else LEMON, SAPPH if idx % 2 == 0 else GOLD, NAVY_D, alpha_mul=math.sin(u * math.pi))
        fs.append(Image.fromarray(b, "RGBA"))
    return fs


# ==============================================================================
# PROPOSAL 3: 03_astral_luminous (24F @ 24fps 아스트랄 어센트 루미너스 + 연속 나선 리본)
# ==============================================================================

def draw_helical_ribbon(buf: np.ndarray, cx: float, y_top: int, y_bot: int, amp: float, phase: float, ramp: list, thick: int = 2, alpha_mul: float = 1.0):
    if y_bot <= y_top or alpha_mul <= 0.03:
        return
    for y in range(y_top, y_bot + 1):
        t = (y - y_top) / max(y_bot - y_top, 1)
        x = cx + math.sin(t * math.pi * 3.2 - phase) * amp * (0.55 + 0.45 * math.sin(t * math.pi))
        env = math.sin(t * math.pi) * alpha_mul
        for dx in range(-thick // 2, thick // 2 + 1):
            col = ramp[0] if dx == 0 else ramp[min(len(ramp) - 1, abs(dx))]
            put(buf, int(round(x + dx)), y, with_alpha(col, env))


def p3_impact() -> list[Image.Image]:
    cx, cy = 48.0, 50.0
    fs = []
    for fi in range(N_FRAMES):
        t = fi / (N_FRAMES - 1)
        b = new_buf(S96)
        if t < 0.14:
            # Smooth cyan-white inward charge ring!
            u = ease_in_quad(remap(t, 0.0, 0.14))
            draw_broken_shock_ring(b, cx, cy, lerp(22.0, 8.0, u), lerp(22.0, 8.0, u), 2.2, [WHITE, CYAN_W, CYAN], phase=t * 8.0, gaps=2)
            draw_disc(b, cx, cy, lerp(4.0, 10.0, u), WHITE)
            for a in (0, 90, 180, 270):
                draw_tapered_flare(b, cx, cy, a + t * 80.0, lerp(12.0, 22.0, u), 2.4, [WHITE, CYAN_W, CYAN])
            b = apply_bloom(b, radius=3.5, strength=0.85, tint_rgb=(150, 235, 255))
        else:
            u = ease_out_cubic(remap(t, 0.14, 0.96))
            fade = 1.0 - ease_in_quad(remap(t, 0.62, 0.98))
            # Ground shock ring + spherical curved shock ring expanding continuously!
            draw_broken_shock_ring(b, cx, 70, lerp(24.0, 44.0, u), lerp(8.0, 15.0, u), lerp(4.0, 1.0, u), [WHITE, CYAN_W if t < 0.24 else LEMON, GOLD, AMBER], phase=t * 6.0, gaps=2 if t < 0.45 else 4, alpha_mul=fade)
            if t < 0.72:
                ru = ease_out_cubic(remap(t, 0.14, 0.72))
                ra = 1.0 - ease_in_quad(remap(t, 0.42, 0.72))
                draw_broken_shock_ring(b, cx, cy, lerp(10.0, 38.0, ru), lerp(10.0, 38.0, ru), lerp(3.8, 1.0, ru), [WHITE, CYAN_W, LEMON, GOLD], phase=-t * 7.0, gaps=3, alpha_mul=ra)
            # Peak curved solar-star burst retracting smoothly
            if t < 0.46:
                su = 1.0 - 0.35 * remap(t, 0.14, 0.46)
                sa = 1.0 - ease_in_quad(remap(t, 0.22, 0.46))
                draw_disc(b, cx, cy, 13.0 * sa, with_alpha(WHITE, sa))
                for a, L, bw, curv in [
                    (0, 42, 4.8, 0.14), (180, 42, 4.8, 0.14), (-90, 44, 5.0, -0.10), (90, 26, 4.2, -0.10),
                    (-45, 30, 3.2, 0.28), (45, 30, 3.2, 0.28), (135, 30, 3.2, 0.28), (-135, 30, 3.2, 0.28),
                ]:
                    draw_tapered_flare(b, cx, cy, a + (t - 0.14) * 38.0, L * su, bw * sa, [WHITE, CREAM, LEMON, GOLD, AMBER], curve=curv, alpha_mul=sa)
            # Orbiting curved crescent ribbon arcs flying smoothly outward!
            for idx in range(6):
                a = idx * 60.0 + u * 115.0
                rad = 10.0 + 28.0 * u
                sx = cx + rad * math.cos(math.radians(a))
                sy = cy + rad * 0.88 * math.sin(math.radians(a)) - 6.0 * u
                draw_tapered_flare(b, sx, sy, a + 40.0, lerp(20.0, 6.0, u), lerp(3.2, 1.1, u), [WHITE, CYAN_W if idx % 2 == 0 else LEMON, GOLD, AMBER], curve=0.38, alpha_mul=fade)
            b = apply_bloom(b, radius=lerp(4.6, 2.5, u), strength=lerp(0.95, 0.45, u), tint_rgb=(255, 224, 128) if t < 0.65 else (160, 235, 255))
        fs.append(Image.fromarray(b, "RGBA"))
    return fs


def p3_glyph() -> list[Image.Image]:
    """Seamless 24F @ 24fps Astral Luminous Sanctum with continuously rising twin helix ribbons!"""
    cx, cy = PIVOT_96
    fs = []
    for fi in range(N_FRAMES):
        p = fi / N_FRAMES
        tau = 2.0 * math.pi * p
        b = new_buf(S96)
        pulse = 1.0 + 0.03 * math.sin(tau)
        rx, ry = 35.0 * pulse, 13.0 * pulse
        draw_broken_shock_ring(b, cx, cy, rx, ry, 2.8, [WHITE, LEMON, GOLD, AMBER], phase=tau, gaps=2)
        draw_broken_shock_ring(b, cx, cy, rx * 0.64, ry * 0.64, 2.0, [WHITE, CYAN_W, CYAN], phase=-tau, gaps=3)
        draw_helical_ribbon(b, cx, cy - 36, cy - 2, rx * 0.52, tau, [WHITE, LEMON, GOLD], thick=2)
        draw_helical_ribbon(b, cx, cy - 34, cy - 2, rx * 0.48, tau + math.pi, [WHITE, CYAN_W, CYAN], thick=2)
        for idx in range(6):
            u = (p + idx / 6.0) % 1.0
            env = math.sin(u * math.pi)
            a = tau + idx * (math.pi / 3.0)
            px = cx + rx * 0.78 * math.cos(a)
            py = cy + ry * 0.78 * math.sin(a) - 30.0 * u
            draw_disc(b, px, py, 1.6, with_alpha(WHITE if idx % 2 == 0 else CYAN_W, env))
        b = apply_bloom(b, radius=3.5, strength=0.85, tint_rgb=(255, 224, 130))
        fs.append(Image.fromarray(b, "RGBA"))
    return fs


def p3_pillar() -> list[Image.Image]:
    cx, cy = PIVOT_96
    fs = []
    for fi in range(N_FRAMES):
        t = fi / (N_FRAMES - 1)
        b = new_buf(S96)
        y_bot = int(round(lerp(8.0, cy + 1.0, ease_out_cubic(remap(t, 0.0, 0.16)))))
        if t < 0.22:
            hw = lerp(3.0, 19.0, ease_out_cubic(remap(t, 0.02, 0.22)))
        elif t < 0.64:
            hw = 19.0 + math.sin(t * 26.0) * 1.2 - 3.0 * remap(t, 0.22, 0.64)
        else:
            hw = lerp(16.0, 0.0, ease_in_quad(remap(t, 0.64, 0.96)))
        fade = 1.0 - ease_in_quad(remap(t, 0.72, 0.98))
        ihw = int(round(hw))
        if ihw >= 1:
            for y in range(0, min(S96, y_bot + 1)):
                for dx in range(-ihw, ihw + 1):
                    ad = abs(dx) / max(ihw, 1)
                    col = WHITE if ad < 0.35 else (CYAN_W if (t < 0.24 and ad < 0.65) else (LEMON if ad < 0.68 else (GOLD if ad < 0.88 else AMBER)))
                    put(b, cx + dx, y, with_alpha(col, fade))
        if t >= 0.12 and fade > 0.05:
            draw_helical_ribbon(b, cx, 4, min(cy, y_bot), hw + 9.0, t * 14.0, [WHITE, LEMON, GOLD], thick=3 if t < 0.5 else 2, alpha_mul=fade)
            draw_helical_ribbon(b, cx, 6, min(cy, y_bot), hw + 7.0, t * 14.0 + math.pi, [WHITE, CYAN_W, SAPPH], thick=2, alpha_mul=fade)
        if t >= 0.10:
            gu = ease_out_cubic(remap(t, 0.10, 0.94))
            draw_broken_shock_ring(b, cx, cy, lerp(14.0, 44.0, gu), lerp(5.0, 15.0, gu), lerp(3.8, 1.0, gu), [WHITE, CYAN_W, LEMON, GOLD], phase=t * 7.0, gaps=2 if t < 0.55 else 4, alpha_mul=fade)
            # Continuous rising horizontal shock rings climbing smoothly up the pillar!
            for ridx in range(2):
                ru = (t * 2.2 + ridx * 0.5) % 1.0
                if t < 0.78:
                    ry_p = cy - 4.0 - 58.0 * ru
                    draw_broken_shock_ring(b, cx, ry_p, hw + 10.0 + 4.0 * ru, 5.0, 2.2, [WHITE, LEMON, GOLD], gaps=0, alpha_mul=math.sin(ru * math.pi) * fade)
        b = apply_bloom(b, radius=4.4, strength=0.92 * max(0.35, fade), tint_rgb=(255, 226, 140))
        fs.append(Image.fromarray(b, "RGBA"))
    return fs


# ==============================================================================
# PROPOSAL 4: 04_hd2d_ethereal (24F @ 24fps HD-2D 옥토패스 볼류메트릭 광원 · 192x192)
# ==============================================================================

def _hd_radial(cx, cy, rx, ry, power=2.0):
    d = np.sqrt(((XX192 - cx) / max(rx, 1.0)) ** 2 + ((YY192 - cy) / max(ry, 1.0)) ** 2)
    return np.clip(1.0 - d, 0.0, 1.0) ** power


def _hd_ring(cx, cy, rx, ry, width=4.0):
    d = np.sqrt(((XX192 - cx) / max(rx, 1.0)) ** 2 + ((YY192 - cy) / max(ry, 1.0)) ** 2)
    return np.exp(-((d - 1.0) ** 2) / (2.0 * (width / max(rx, 1.0)) ** 2))


def _hd_accum(rgb, aa, mask, col_rgb, weight=1.0):
    if weight <= 0.004:
        return
    m = mask * weight
    rgb[:, :, 0] += m * col_rgb[0]
    rgb[:, :, 1] += m * col_rgb[1]
    rgb[:, :, 2] += m * col_rgb[2]
    aa += m * 255.0


def _hd_finalize(rgb, aa) -> Image.Image:
    out = np.zeros((S192, S192, 4), dtype=np.uint8)
    out[:, :, :3] = np.clip(rgb, 0, 255).astype(np.uint8)
    out[:, :, 3] = np.clip(aa, 0, 255).astype(np.uint8)
    return Image.fromarray(out, "RGBA")


def p4_impact() -> list[Image.Image]:
    cx, cy = 96.0, 102.0
    fs = []
    for fi in range(N_FRAMES):
        t = fi / (N_FRAMES - 1)
        rgb = np.zeros((S192, S192, 3), dtype=np.float32)
        aa = np.zeros((S192, S192), dtype=np.float32)
        u = ease_out_cubic(t)
        # Smooth anticipation -> explosive lens flare -> long silky golden bokeh fade!
        e_in = lerp(0.38, 1.0, ease_out_quad(remap(t, 0.0, 0.14)))
        e_out = 1.0 - ease_in_quad(remap(t, 0.22, 0.96))
        env = e_in * e_out

        r_core = lerp(20.0, 62.0, ease_out_quad(remap(t, 0.0, 0.35))) * lerp(1.0, 0.35, remap(t, 0.35, 1.0))
        _hd_accum(rgb, aa, _hd_radial(cx, cy, r_core * 1.45, r_core * 1.45, 2.3), (255, 198, 78), 0.88 * env)
        _hd_accum(rgb, aa, _hd_radial(cx, cy, r_core * 0.62, r_core * 0.62, 1.9), (255, 252, 232), 1.20 * env)

        # Smooth anamorphic cross lens flare
        fl_env = e_in * (1.0 - ease_in_quad(remap(t, 0.18, 0.62)))
        if fl_env > 0.02:
            hx = lerp(34.0, 90.0, ease_out_cubic(remap(t, 0.0, 0.20))) * (0.4 + 0.6 * fl_env)
            vy = lerp(38.0, 88.0, ease_out_cubic(remap(t, 0.0, 0.20))) * (0.4 + 0.6 * fl_env)
            _hd_accum(rgb, aa, _hd_radial(cx, cy, hx, 9.0, 2.2), (255, 244, 198), 1.1 * fl_env)
            _hd_accum(rgb, aa, _hd_radial(cx, cy, 10.0, vy, 2.2), (255, 244, 198), 1.1 * fl_env)
            _hd_accum(rgb, aa, _hd_radial(cx, cy, hx * 0.8, 3.4, 1.8), (255, 255, 255), 1.2 * fl_env)
            _hd_accum(rgb, aa, _hd_radial(cx, cy, 3.4, vy * 0.8, 1.8), (255, 255, 255), 1.2 * fl_env)
            # Expanding sapphire halo ring
            hr = lerp(14.0, 74.0, ease_out_cubic(remap(t, 0.04, 0.62)))
            _hd_accum(rgb, aa, _hd_ring(cx, cy, hr, hr, 5.2), (132, 224, 255), 0.78 * fl_env)

        # Smooth ground light pool & shockwave
        _hd_accum(rgb, aa, _hd_ring(cx, 140.0, lerp(20.0, 86.0, u), lerp(8.0, 31.0, u), 4.5), (255, 218, 114), 0.90 * env)
        _hd_accum(rgb, aa, _hd_radial(cx, 140.0, lerp(36.0, 76.0, u), lerp(14.0, 28.0, u), 2.2), (252, 184, 68), 0.45 * env)

        # Continuous drifting bokeh embers & glinting stars with smooth buoyancy & fade!
        bokeh_fade = clamp01(remap(t, 0.04, 0.16)) * (1.0 - ease_in_quad(remap(t, 0.68, 1.0)))
        for idx in range(20):
            a = idx * (2.0 * math.pi / 20.0) + 0.55 * u
            dist = (12.0 + (idx % 4) * 10.0) + (56.0 + (idx % 3) * 18.0) * u
            px = cx + dist * math.cos(a) + math.sin(t * 7.0 + idx) * 3.0
            py = cy + dist * 0.76 * math.sin(a) - 34.0 * u
            br = lerp(6.2, 2.8, u) if idx % 3 == 0 else lerp(4.0, 2.2, u)
            col = (166, 238, 255) if idx % 4 == 0 else (255, 238, 152)
            twinkle = 0.72 + 0.28 * math.sin(t * 14.0 + idx * 1.7)
            _hd_accum(rgb, aa, _hd_radial(px, py, br, br, 1.6), col, 0.95 * bokeh_fade * twinkle)
            if idx % 3 == 0:
                _hd_accum(rgb, aa, _hd_radial(px, py, br * 2.5, 1.6, 1.5), (255, 255, 255), 0.75 * bokeh_fade * twinkle)
                _hd_accum(rgb, aa, _hd_radial(px, py, 1.6, br * 2.5, 1.5), (255, 255, 255), 0.75 * bokeh_fade * twinkle)
        fs.append(_hd_finalize(rgb, aa))
    return fs


def p4_glyph() -> list[Image.Image]:
    """Seamless 24F @ 24fps HD-2D Floor Projection & Rising Bokeh Sanctum Loop!"""
    cx, cy = float(PIVOT_192[0]), float(PIVOT_192[1])
    fs = []
    for fi in range(N_FRAMES):
        p = fi / N_FRAMES
        tau = 2.0 * math.pi * p
        rgb = np.zeros((S192, S192, 3), dtype=np.float32)
        aa = np.zeros((S192, S192), dtype=np.float32)
        pulse = 1.0 + 0.045 * math.sin(tau)
        rx, ry = 70.0 * pulse, 26.0 * pulse
        _hd_accum(rgb, aa, _hd_radial(cx, cy, rx * 1.1, ry * 1.1, 2.0), (248, 186, 66), 0.48)
        _hd_accum(rgb, aa, _hd_ring(cx, cy, rx, ry, 4.5), (255, 240, 156), 1.05)
        _hd_accum(rgb, aa, _hd_ring(cx, cy, rx * 0.65, ry * 0.65, 3.0), (146, 232, 255), 0.85)
        in_x = np.clip(1.0 - ((XX192 - cx) / max(rx * 0.9, 1.0)) ** 2, 0.0, 1.0)
        in_y = np.clip(1.0 - (cy - YY192) / 76.0, 0.0, 1.0) * (YY192 <= cy)
        _hd_accum(rgb, aa, (in_x ** 0.7) * (in_y ** 2.2), (255, 232, 146), 0.36 + 0.06 * math.sin(tau))
        # Seamless orbiting rising golden & cyan bokeh!
        for idx in range(16):
            u = (p + idx / 16.0) % 1.0
            env = math.sin(u * math.pi)
            a = tau + idx * (2.0 * math.pi / 16.0)
            px = cx + rx * 0.82 * math.cos(a)
            py = cy + ry * 0.75 * math.sin(a) - 66.0 * u
            col = (158, 238, 255) if idx % 3 == 0 else (255, 244, 178)
            _hd_accum(rgb, aa, _hd_radial(px, py, 4.4, 4.4, 1.7), col, 0.95 * env)
            _hd_accum(rgb, aa, _hd_radial(px, py, 2.0, 2.0, 1.5), (255, 255, 255), 0.95 * env)
        fs.append(_hd_finalize(rgb, aa))
    return fs


def p4_pillar() -> list[Image.Image]:
    cx, cy = float(PIVOT_192[0]), float(PIVOT_192[1])
    fs = []
    for fi in range(N_FRAMES):
        t = fi / (N_FRAMES - 1)
        rgb = np.zeros((S192, S192, 3), dtype=np.float32)
        aa = np.zeros((S192, S192), dtype=np.float32)
        inten = lerp(0.35, 1.0, ease_out_quad(remap(t, 0.0, 0.14))) * (1.0 - ease_in_quad(remap(t, 0.66, 0.98)))
        y_head = lerp(24.0, cy + 8.0, ease_out_cubic(remap(t, 0.0, 0.16)))
        if t < 0.24:
            bw = lerp(12.0, 46.0, ease_out_cubic(remap(t, 0.02, 0.24)))
        elif t < 0.64:
            bw = 46.0 + math.sin(t * 22.0) * 2.5 - 8.0 * remap(t, 0.24, 0.64)
        else:
            bw = lerp(38.0, 4.0, ease_in_quad(remap(t, 0.64, 0.98)))

        y_mask = np.clip((y_head - YY192) / 18.0, 0.0, 1.0)
        outer_beam = np.exp(-((XX192 - cx) ** 2) / (2.0 * (bw * 0.82) ** 2)) * y_mask
        core_beam = np.exp(-((XX192 - cx) ** 2) / (2.0 * (bw * 0.30) ** 2)) * y_mask
        _hd_accum(rgb, aa, outer_beam, (252, 194, 72), 0.95 * inten)
        _hd_accum(rgb, aa, core_beam, (255, 254, 240), 1.25 * inten)
        # Flanking sapphire celestial shafts
        ray_env = clamp01(remap(t, 0.12, 0.26)) * (1.0 - ease_in_quad(remap(t, 0.56, 0.86)))
        for side in (-1, 1):
            s_beam = np.exp(-((XX192 - (cx + side * (bw * 0.78))) ** 2) / (2.0 * 7.5 ** 2)) * y_mask
            _hd_accum(rgb, aa, s_beam, (132, 224, 255), 0.58 * ray_env)
        # Ground bloom + continuous expanding light ripples
        if t >= 0.08:
            gu = ease_out_cubic(remap(t, 0.08, 0.94))
            _hd_accum(rgb, aa, _hd_radial(cx, cy, lerp(44.0, 86.0, gu), lerp(18.0, 32.0, gu), 2.0), (255, 224, 124), 0.85 * inten)
            for ridx in range(2):
                ru = (remap(t, 0.10, 0.96) * 1.8 + ridx * 0.5) % 1.0
                _hd_accum(rgb, aa, _hd_ring(cx, cy, lerp(24.0, 88.0, ru), lerp(9.0, 32.0, ru), 4.8), (255, 248, 200), math.sin(ru * math.pi) * inten)
            fl = clamp01(remap(t, 0.12, 0.20)) * (1.0 - ease_in_quad(remap(t, 0.32, 0.65)))
            _hd_accum(rgb, aa, _hd_radial(cx, cy - 8.0, 88.0, 8.0, 2.2), (255, 252, 220), 1.15 * fl)
        # Smooth rising bokeh motes
        for idx in range(22):
            u = remap(t, 0.06 + idx * 0.015, 0.98)
            if 0.0 < u < 1.0:
                px = cx + math.sin(idx * 2.1 + u * 5.0) * (bw + 24.0)
                py = (cy - 6.0) - 132.0 * u
                col = (168, 240, 255) if idx % 3 == 0 else (255, 244, 168)
                _hd_accum(rgb, aa, _hd_radial(px, py, 4.2, 4.2, 1.7), col, 0.95 * math.sin(u * math.pi))
        fs.append(_hd_finalize(rgb, aa))
    return fs


# ==============================================================================
# PROPOSAL 5: 05_arcade_impact (24F @ 24fps 던파·메이플 하이임팩트 액션)
# ==============================================================================

def p5_impact() -> list[Image.Image]:
    cx, cy = 48.0, 52.0
    fs = []
    for fi in range(N_FRAMES):
        t = fi / (N_FRAMES - 1)
        b = new_buf(S96)
        if t < 0.13:
            u = ease_in_quad(remap(t, 0.0, 0.13))
            for a in (-45, 45, 135, -135):
                draw_tapered_flare(b, cx, cy, a, lerp(10.0, 22.0, u), 2.6, [WHITE, LEMON, GOLD])
            draw_disc(b, cx, cy, lerp(4.0, 9.0, u), WHITE)
            b = add_outline(b, INK)
        else:
            u = ease_out_cubic(remap(t, 0.13, 0.96))
            fade = 1.0 - ease_in_quad(remap(t, 0.66, 0.98))
            # Ground shockwave + tilted air shockwave expanding smoothly!
            if t < 0.88:
                su = ease_out_cubic(remap(t, 0.13, 0.88))
                sa = 1.0 - ease_in_quad(remap(t, 0.44, 0.88))
                draw_broken_shock_ring(b, cx, 70, lerp(24.0, 44.0, su), lerp(8.0, 15.0, su), lerp(5.2, 1.4, su), [WHITE, LEMON, GOLD, AMBER, CRIMSON], phase=t * 4.5, gaps=2 if t < 0.4 else 4, alpha_mul=sa)
                draw_broken_shock_ring(b, cx, cy, lerp(16.0, 40.0, su), lerp(10.0, 27.0, su), lerp(4.6, 1.2, su), [WHITE, CREAM, GOLD, AMBER], phase=-t * 3.8, gaps=2 if t < 0.4 else 4, alpha_mul=sa)
            # Bold starburst impact frame smoothly retracting!
            if t < 0.44:
                bu = 1.0 - 0.35 * remap(t, 0.13, 0.44)
                ba = 1.0 - ease_in_quad(remap(t, 0.24, 0.44))
                for a, L, bw in [(-90, 44, 7.2), (90, 25, 5.8), (0, 42, 6.8), (180, 42, 6.8), (-40, 30, 4.4), (40, 28, 4.2), (140, 28, 4.2), (-140, 30, 4.4)]:
                    draw_tapered_flare(b, cx, cy, a, L * bu, bw * ba, [WHITE, WHITE, CREAM, LEMON, GOLD, AMBER], alpha_mul=ba)
                draw_disc(b, cx, cy, 13.0 * ba, with_alpha(WHITE, ba))
            # Glowing ground fissure rays during mid-impact
            if 0.24 < t < 0.82:
                cr_a = math.sin(remap(t, 0.24, 0.82) * math.pi)
                for vx, vy in [(-1.0, 0.2), (-0.7, -0.5), (0.85, -0.45), (1.0, 0.25), (0.4, 0.65), (-0.5, 0.6)]:
                    draw_tapered_flare(b, cx, 70, math.degrees(math.atan2(vy * 0.55, vx)), lerp(14.0, 28.0, u), 2.0, [LEMON, GOLD, AMBER], alpha_mul=cr_a)
            # Continuous ballistic diamond spark shower!
            for idx in range(12):
                a = idx * 30.0 + 15.0
                rad = 14.0 + (26.0 + (idx % 3) * 6.0) * u
                sx = cx + rad * math.cos(math.radians(a))
                sy = cy + rad * 0.80 * math.sin(math.radians(a)) - 10.0 * u
                draw_tapered_flare(b, sx, sy, a, lerp(13.0, 3.5, u), lerp(2.2, 0.9, u), [WHITE, LEMON, GOLD], alpha_mul=fade)
            b = add_outline(b, with_alpha(INK, fade), alpha_thresh=30)
        fs.append(Image.fromarray(b, "RGBA"))
    return fs


def p5_glyph() -> list[Image.Image]:
    """Seamless 24F @ 24fps High-Contrast Arcade Bastion Loop!"""
    cx, cy = PIVOT_96
    fs = []
    for fi in range(N_FRAMES):
        p = fi / N_FRAMES
        tau = 2.0 * math.pi * p
        b = new_buf(S96)
        pulse = 1.0 + 0.03 * math.sin(tau)
        rx, ry = 36.0 * pulse, 13.0 * pulse
        draw_broken_shock_ring(b, cx, cy, rx, ry, 4.2, [WHITE, LEMON, GOLD, AMBER], phase=tau, gaps=0)
        draw_broken_shock_ring(b, cx, cy, rx * 0.65, ry * 0.65, 2.4, [WHITE, CYAN_W, SAPPH], phase=-tau, gaps=4)
        for a, L in [(0, rx * 0.85), (180, rx * 0.85), (-90, ry * 0.9), (90, ry * 0.9)]:
            draw_tapered_flare(b, cx, cy, a, L, 2.5, [WHITE, LEMON, GOLD])
        for idx in range(6):
            u = (p + idx / 6.0) % 1.0
            env = math.sin(u * math.pi)
            a = tau * 0.5 + idx * (math.pi / 3.0)
            px = cx + (rx - 3) * math.cos(a)
            py = cy + (ry - 2) * math.sin(a) - 30.0 * u
            draw_tapered_flare(b, px, py, -90, 9.5 * (0.4 + 0.6 * env), 1.9, [WHITE, LEMON, GOLD], alpha_mul=env)
        b = add_outline(b, INK, alpha_thresh=32)
        fs.append(Image.fromarray(b, "RGBA"))
    return fs


def p5_pillar() -> list[Image.Image]:
    cx, cy = PIVOT_96
    fs = []
    for fi in range(N_FRAMES):
        t = fi / (N_FRAMES - 1)
        b = new_buf(S96)
        y_bot = int(round(lerp(10.0, cy + 2.0, ease_out_cubic(remap(t, 0.0, 0.16)))))
        if t < 0.22:
            hw = lerp(4.0, 22.0, ease_out_cubic(remap(t, 0.02, 0.22)))
        elif t < 0.64:
            hw = 22.0 + math.sin(t * 30.0) * 1.4 - 3.5 * remap(t, 0.22, 0.64)
        else:
            hw = lerp(18.5, 0.0, ease_in_quad(remap(t, 0.64, 0.96)))
        fade = 1.0 - ease_in_quad(remap(t, 0.72, 0.98))
        ihw = int(round(hw))
        if ihw >= 1:
            for y in range(0, min(S96, y_bot + 1)):
                for dx in range(-ihw, ihw + 1):
                    ad = abs(dx) / max(ihw, 1)
                    stripe = (abs(dx + int(t * 24.0)) % 5 == 0)
                    col = WHITE if (ad < 0.34 or (stripe and ad < 0.7)) else (CREAM if ad < 0.56 else (LEMON if ad < 0.78 else (GOLD if ad < 0.92 else AMBER)))
                    put(b, cx + dx, y, with_alpha(col, fade))
        # Continuous 3-tier shockwave rings climbing/expanding smoothly along the pillar!
        if t >= 0.10:
            gu = ease_out_cubic(remap(t, 0.10, 0.94))
            draw_broken_shock_ring(b, cx, cy, lerp(18.0, 44.0, gu), lerp(7.0, 15.0, gu), lerp(4.4, 1.4, gu), [WHITE, LEMON, GOLD, AMBER], phase=t * 6.0, gaps=2 if t < 0.55 else 4, alpha_mul=fade)
            for ri in range(3):
                ru = (t * 2.4 + ri / 3.0) % 1.0
                if t < 0.80:
                    ry_p = cy - 4.0 - 60.0 * ru
                    draw_broken_shock_ring(b, cx, ry_p, hw + 11.0 + 5.0 * ru, 5.0, 2.8, [WHITE, LEMON, GOLD, AMBER], gaps=0, alpha_mul=math.sin(ru * math.pi) * fade)
        # Continuous upward fountain of diamond speed-sparks!
        for idx in range(10):
            u = (t * 1.8 + idx / 10.0) % 1.0
            if t < 0.94:
                sx = cx + (-26.0 + idx * 5.8) + math.sin(t * 10.0 + idx) * 2.0
                sy = cy - 64.0 * u
                draw_tapered_flare(b, sx, sy, -90, 12.0 * (0.4 + 0.6 * fade), 2.0, [WHITE, LEMON, GOLD, AMBER], alpha_mul=math.sin(u * math.pi) * fade)
        b = add_outline(b, with_alpha(INK, fade), alpha_thresh=30)
        fs.append(Image.fromarray(b, "RGBA"))
    return fs


PROPOSALS = [
    {
        "id": "01_sephiria_cluster", "num": "시안 1",
        "ko": "세피리아·스컬 정통 클러스터 도트", "en": "Sephiria / Skul Dark-Rim Cluster Pixel",
        "res": S96, "pivot": PIVOT_96, "fps": FPS_DEFAULT, "accent": (252, 206, 84),
        "tag": "96×96 · 24F @ 24fps · 1:1 정수 도트 + 연속 연기 침식",
        "desc": "다크 플럼 외곽선 + 7단계 성광 화구가 24프레임 연속 이징으로 팽창·침식되며 뭉게구름 연기와 황금 깃털로 흩어집니다.",
        "impact": p1_impact, "glyph": p1_glyph, "pillar": p1_pillar,
    },
    {
        "id": "02_gothic_stained_glass", "num": "시안 2",
        "ko": "성당 스테인드글라스·고딕 성유물", "en": "Gothic Cathedral Stained-Glass Reliquary",
        "res": S96, "pivot": PIVOT_96, "fps": FPS_DEFAULT, "accent": (118, 206, 255),
        "tag": "96×96 · 24F @ 24fps · 무한 회전 장미창 + 유리 파편",
        "desc": "수호기사 원화 네이비·사파이어·골드 직계. 장미창이 끊김 없이 회전하고 사파이어/황금 유리 파편이 포물선으로 회전 비산합니다.",
        "impact": p2_impact, "glyph": p2_glyph, "pillar": p2_pillar,
    },
    {
        "id": "03_astral_luminous", "num": "시안 3",
        "ko": "아스트랄 어센트 루미너스 픽셀", "en": "Astral Ascent Luminous Bloom Pixel",
        "res": S96, "pivot": PIVOT_96, "fps": FPS_DEFAULT, "accent": (166, 238, 255),
        "tag": "96×96 · 24F @ 24fps · 가산 블룸 + 연속 쌍나선 리본",
        "desc": "청백 응축 → 크로마틱 임팩트 플래시 → 곡선 리본과 쌍나선 광류가 24fps로 매끄럽게 솟구치는 최신 액션 로그라이트 스타일.",
        "impact": p3_impact, "glyph": p3_glyph, "pillar": p3_pillar,
    },
    {
        "id": "04_hd2d_ethereal", "num": "시안 4",
        "ko": "HD-2D 옥토패스 시네마틱 파티클", "en": "HD-2D Octopath Volumetric & Bokeh Particles",
        "res": S192, "pivot": PIVOT_192, "fps": FPS_DEFAULT, "accent": (255, 224, 152),
        "tag": "192×192 · 24F @ 24fps · 고해상도 볼류메트릭 광원",
        "desc": "도트 본체 위에 24fps 고해상도 볼류메트릭 빛기둥, 아나모픽 렌즈플레어, 반짝이며 상승하는 부드러운 보케 불씨를 합성합니다.",
        "impact": p4_impact, "glyph": p4_glyph, "pillar": p4_pillar,
    },
    {
        "id": "05_arcade_impact", "num": "시안 5",
        "ko": "던파·메이플 하이임팩트 아케이드 액션", "en": "DNF / MapleStory High-Impact Action",
        "res": S96, "pivot": PIVOT_96, "fps": FPS_DEFAULT, "accent": (255, 168, 76),
        "tag": "96×96 · 24F @ 24fps · 먹선 임팩트 + 3단 연속 충격파",
        "desc": "굵은 먹선 임팩트 프레임, 연속 상승하는 3단 수평 충격파 링, 방향성 다이아몬드 스파크 폭포로 24fps 쾌속 타격감을 극대화.",
        "impact": p5_impact, "glyph": p5_glyph, "pillar": p5_pillar,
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
    dr.text((18, 14), "ASTELLA · 01 수호기사 고퀄리티 VFX 5가지 시안 비교판 (24프레임 · 24fps 부드러운 모션판)", fill=(255, 224, 128, 255), font=f_title)
    dr.text((18, 45), "기존 8F → 24F @ 24fps (3배 프레임 밀도 · 연속 이징/탄도 물리/무이음 루프) · 수호기사 & 보스 히트박스 2× 스케일 비교", fill=(176, 198, 224, 255), font=f_sub)

    skill_cols = [
        ("impact", "① 십자 여명 폭발 (24F · 24fps)", 4, "cast_impact"),
        ("glyph",  "② 여명의 성채 (24F 무이음 루프)", 8, "cast_glyph"),
        ("pillar", "③ 첫 번째 아침 빛기둥 (24F · 24fps)", 6, "cast_pillar"),
    ]

    for idx, p in enumerate(built):
        x0, y0 = 14, 80 + idx * (row_h + 12)
        acc = p["accent"]
        dr.rounded_rectangle([x0, y0, W - 14, y0 + row_h], radius=12, fill=(24, 30, 44, 255), outline=(*acc, 200), width=2)
        dr.rounded_rectangle([x0 + 12, y0 + 10, x0 + 78, y0 + 32], radius=6, fill=(*acc, 255))
        dr.text((x0 + 22, y0 + 12), p["num"], fill=(16, 14, 26, 255), font=f_name)
        dr.text((x0 + 88, y0 + 10), f"{p['ko']}  ({p['en']})", fill=(250, 246, 238, 255), font=f_name)
        dr.rounded_rectangle([W - 350, y0 + 11, W - 26, y0 + 31], radius=5, fill=(36, 46, 68, 255))
        dr.text((W - 342, y0 + 13), p["tag"], fill=(*acc, 255), font=f_sm)
        dr.text((x0 + 14, y0 + 36), p["desc"], fill=(186, 204, 226, 255), font=f_tag)

        for ci, (skey, slbl, peak_i, cast_k) in enumerate(skill_cols):
            bx, by, bw, bh = x0 + 14 + ci * 366, y0 + 58, 354, 184
            dr.rounded_rectangle([bx, by, bx + bw, by + bh], radius=8, fill=(34, 42, 58, 255), outline=(68, 82, 108, 255))
            dr.text((bx + 8, by + 5), slbl, fill=(236, 230, 212, 255), font=f_sm)
            dr.ellipse([bx + 18, by + 132, bx + 110, by + 150], fill=(24, 30, 44, 255))
            dr.ellipse([bx + 122, by + 128, bx + 230, by + 154], fill=(46, 34, 52, 255), outline=(224, 96, 118, 170))
            img.alpha_composite(guard_cast[cast_k].resize((128, 128), Image.Resampling.NEAREST), (bx + 2, by + 48))
            vim = p["_frames"][skey][peak_i]
            vdisp = vim.resize((192, 192), Image.Resampling.NEAREST) if vim.width == S96 else vim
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
                thumb = mf.resize((46, 46), Image.Resampling.NEAREST if mf.width == S96 else Image.Resampling.LANCZOS)
                img.alpha_composite(thumb, (mx + 20, my + 2))
                dr.text((mx + 3, my + 3), f"F{mfi}", fill=(*acc, 255) if mfi == peak_i else (168, 184, 206, 255), font=f_sm)

    out_p = OUT_ROOT / "Preview-Guardian-VFX-5Designs-Compare.png"
    img.convert("RGB").save(out_p)
    print("Saved 24fps comparison board:", out_p)


def build_strips_png(built: list[dict]):
    """Show 12 evenly sampled frames (F0, F2, F4, ..., F22) out of 24F so smooth progression is crystal-clear!"""
    f_hdr = load_font(20, bold=True)
    f_name = load_font(14, bold=True)
    f_sm = load_font(10, bold=False)

    picks = [0, 2, 4, 6, 8, 10, 12, 14, 16, 18, 20, 22]
    W = 1236
    rh = 140
    H = 66 + len(built) * (rh + 10) + 14
    img = Image.new("RGBA", (W, H), (14, 18, 28, 255))
    dr = ImageDraw.Draw(img)
    dr.text((16, 14), "ASTELLA · 01 수호기사 [십자 여명 폭발] 24F @ 24fps 부드러운 전개 스트립 (2프레임 간격 12컷: F0→F22)", fill=(255, 224, 128, 255), font=f_hdr)

    for idx, p in enumerate(built):
        x0, y0 = 14, 58 + idx * (rh + 10)
        acc = p["accent"]
        dr.rounded_rectangle([x0, y0, W - 14, y0 + rh], radius=10, fill=(24, 30, 44, 255), outline=(74, 88, 118, 255))
        dr.text((x0 + 12, y0 + 7), f"{p['num']} · {p['ko']}  ({p['tag']})", fill=(*acc, 255), font=f_name)
        for pi, fi in enumerate(picks):
            im = p["_frames"]["impact"][fi]
            bx, by = x0 + 10 + pi * 99, y0 + 32
            dr.rounded_rectangle([bx, by, bx + 94, by + 98], radius=5, fill=(36, 44, 60, 255), outline=(*acc, 210) if fi == 4 else (66, 78, 102, 255))
            disp = im.resize((90, 90), Image.Resampling.NEAREST if im.width == S96 else Image.Resampling.LANCZOS)
            img.alpha_composite(disp, (bx + 2, by + 2))
            dr.text((bx + 4, by + 84), f"F{fi} ★" if fi == 4 else f"F{fi}", fill=(*acc, 255) if fi == 4 else (182, 198, 220, 255), font=f_sm)

    out_p = OUT_ROOT / "Preview-Guardian-VFX-5Designs-Strips.png"
    img.convert("RGB").save(out_p)
    print("Saved 12-cut smooth strip sheet:", out_p)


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
            "id": p["id"], "num": p["num"], "ko": p["ko"], "en": p["en"],
            "tag": p["tag"], "desc": p["desc"], "res": p["res"], "pivot": list(p["pivot"]), "fps": p["fps"],
            "frameCount": N_FRAMES,
            "accent": "#{:02x}{:02x}{:02x}".format(*p["accent"]),
            "pixelated": p["res"] == S96,
            "frames": {k: [to_data_uri(im) for im in p["_frames"][k]] for k in ("impact", "glyph", "pillar")},
        }
        for p in built
    ]

    html = f"""<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="utf-8"/>
<meta name="viewport" content="width=920"/>
<title>ASTELLA · 01 수호기사 고퀄리티 VFX 5가지 시안 비교 (24F @ 24fps 부드러운 모션)</title>
<style>
  * {{ box-sizing: border-box; }}
  body {{ margin:0; padding:18px 20px 42px; width:920px; margin-left:auto; margin-right:auto;
    background:#10141f; color:#eef2f9; font-family:"Malgun Gothic","Apple SD Gothic Neo",sans-serif; }}
  h1 {{ margin:0 0 6px; font-size:21px; color:#ffdf82; }}
  .sub {{ color:#9eb4d2; font-size:12.5px; margin-bottom:14px; line-height:1.5; }}
  .panel {{ background:#192030; border:1px solid #323f5c; border-radius:12px; padding:14px; margin-bottom:14px; }}
  .top-wrap {{ display:flex; gap:14px; }}
  canvas#stage {{ border-radius:10px; border:1px solid #44557a; background:#232b3e; cursor:crosshair; flex:0 0 460px; }}
  .ctrl {{ flex:1; display:flex; flex-direction:column; gap:7px; }}
  .pbtn {{ text-align:left; background:#212b42; color:#eef2f9; border:1px solid #3c4d72; border-radius:8px;
    padding:7px 10px; cursor:pointer; font-family:inherit; }}
  .pbtn:hover {{ background:#2c3957; }}
  .pbtn.active {{ border-width:2px; background:#2d3650; }}
  .pbtn .pt {{ font-size:13px; font-weight:700; }}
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
  .ct {{ font-size:14px; font-weight:700; }}
  .ctag {{ margin-left:auto; font-size:11px; color:#9cb4d2; }}
  .cd {{ font-size:11.5px; color:#bccbe2; margin-bottom:8px; }}
  .tri {{ display:grid; grid-template-columns:repeat(3,1fr); gap:8px; }}
  .vbox {{ background:#242d42; border:1px solid #3c4c6e; border-radius:8px; padding:6px; text-align:center; cursor:pointer; }}
  .vbox:hover {{ border-color:#ffdf82; }}
  .vbox canvas {{ display:block; margin:0 auto; border-radius:6px; }}
  .vbox span {{ display:block; font-size:11px; color:#d4e0f2; margin-top:4px; }}
</style>
</head>
<body>
  <h1>ASTELLA · 01 수호기사 고퀄리티 VFX 5가지 시안 (24F @ 24fps 부드러운 모션)</h1>
  <div class="sub">
    <b>기존 8프레임 → 24프레임(3배 밀도 · 24fps/30fps)</b> 연속 물리 이징·탄도 회전·무이음(Seamless) 루프로 전면 업그레이드!<br/>
    키보드 <b>1~5</b> 시안 전환 · <b>A</b> 십자 여명 폭발 · <b>S</b> 여명의 성채(무이음 무한루프) · <b>D</b> 천상 빛기둥 · 아레나 드래그로 보스 이동!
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

  <h2>5가지 시안 동시 24fps 라이브 비교 (클릭 시 상단 아레나에서 확대 시전)</h2>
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
  for (const k of ["impact","glyph","pillar"]) imgCache.vfx[p.id][k] = p.frames[k].map(u => {{ const i = new Image(); i.src = u; return i; }});
}}

let curP = 0, curSkill = "impact", autoLoop = true, playFps = 24.0, arenaBg = "#232b3e";
let targetX = 305, targetY = 196, dragging = false;
const HERO_X = 148, HERO_Y = 204;
let gFi = 0, gAcc = 0, vFi = -1, vAcc = 0, loopPause = 0, shake = 0;
const TRIGGER = {{ impact: 2, glyph: 2, pillar: 3 }};

const pList = document.getElementById("pList");
PROPOSALS.forEach((p, idx) => {{
  const b = document.createElement("button");
  b.className = "pbtn" + (idx === 0 ? " active" : "");
  b.style.borderColor = idx === 0 ? p.accent : "#3c4d72";
  b.innerHTML = `<div class="pt" style="color:${{p.accent}}">${{p.num}} · ${{p.ko}}</div><div class="ps">${{p.tag}}</div>`;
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
  card.innerHTML = `<div class="chd"><span class="badge" style="background:${{p.accent}}">${{p.num}}</span><span class="ct">${{p.ko}}</span><span class="ctag">${{p.tag}}</span></div>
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
  const arr = imgCache.vfx[p.id][sk];
  const im = arr[Math.max(0, Math.min(fi, arr.length - 1))];
  if (!im || !im.complete) return;
  ctx.imageSmoothingEnabled = !p.pixelated;
  const sc = dispSize / p.res;
  ctx.drawImage(im, Math.round(x - p.pivot[0] * sc), Math.round(y - p.pivot[1] * sc), dispSize, dispSize);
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

  if (vFi >= 0 && curSkill === "glyph") drawVfxCentered(stCtx, p, curSkill, vFi, cp.x, cp.y, 240);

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
  stCtx.fillText(`${{p.num}} · ${{p.ko}} (${{playFps}}fps)`, 12, 20);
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
    print("Saved silky-smooth 24fps interactive comparator:", OUT_ROOT / "index.html")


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
    manifest = {"character": "01_guardian", "frameCount": N_FRAMES, "fps": FPS_DEFAULT, "proposals": []}
    for p in PROPOSALS:
        pdir = OUT_ROOT / p["id"]
        pdir.mkdir(parents=True, exist_ok=True)
        frames = {}
        for sk in ("impact", "glyph", "pillar"):
            fs = p[sk]()
            frames[sk] = fs
            sz = p["res"]
            sheet = Image.new("RGBA", (sz * len(fs), sz), (0, 0, 0, 0))
            for fi, im in enumerate(fs):
                sheet.alpha_composite(im, (fi * sz, 0))
            sheet.save(pdir / f"{p['id']}_{sk}_Sheet.png", format="PNG")
        built.append({**p, "_frames": frames})
        manifest["proposals"].append({
            "id": p["id"], "num": p["num"], "ko": p["ko"], "en": p["en"],
            "res": p["res"], "pivot": list(p["pivot"]), "frameCount": N_FRAMES, "fps": p["fps"],
            "seamlessLoopSkills": ["glyph"], "tag": p["tag"], "desc": p["desc"],
        })
        print(f"  Built {p['num']} ({p['id']}, {p['res']}x{p['res']} x 3 skills x {N_FRAMES}F @ {int(p['fps'])}fps)")

    (OUT_ROOT / "proposals_manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    build_compare_png(built, guard_cast)
    build_strips_png(built)
    build_interactive_html(built)
    print(f"ALL 5 SMOOTH {N_FRAMES}F @ {int(FPS_DEFAULT)}fps GUARDIAN VFX PROPOSALS BUILT SUCCESSFULLY!")


if __name__ == "__main__":
    main()
