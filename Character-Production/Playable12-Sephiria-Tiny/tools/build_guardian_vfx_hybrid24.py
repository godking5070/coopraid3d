"""
Build 4 High-Craft, Silky-Smooth 24F @ 24fps Hybrid VFX Proposals blending
Proposal 2 (Gothic Cathedral Stained-Glass Reliquary) + Proposal 4 (HD-2D Octopath Volumetric & Bokeh)
for 01_guardian (수호기사 · 이지스 팔라딘)!

4 Distinct Blend Ratios & Art Directions (all 192x192, 24F @ 24fps, zero empty F0, seamless 24F glyph loop):
  A. 01_pixel_stained_aura     — 픽셀 성유물 + HD-2D 은은한 후광 (시안2 70% : 시안4 30%)
  B. 02_cathedral_prism_hd2d   — HD-2D 시네마틱 성당 프리즘 (시안2 50% : 시안4 50%)
  C. 03_celestial_filigree     — 천상 볼류메트릭 + 고딕 황금 각인 (시안2 30% : 시안4 70%)
  D. 04_aegis_radiant_shatter  — 이지스 유리 파쇄 + 발광 트레일 (시안2 55% : 시안4 45%, 타격감 특화)

Outputs to:
  Character-Production/Playable12-Sephiria-Tiny/01_guardian/VFX-Hybrid24/
    - Preview-Guardian-VFX-Hybrid24-Compare.png
    - Preview-Guardian-VFX-Hybrid24-Strips.png
    - index.html (Interactive 4-way 12/24/30fps Live Arena Comparator)
    - proposals_manifest.json
"""
from __future__ import annotations

import base64
import io
import json
import math
import shutil
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont

REPO_ROOT = Path(__file__).resolve().parents[3]
SEPH_ROOT = REPO_ROOT / "Character-Production" / "Playable12-Sephiria-Tiny"
GUARD_ROOT = SEPH_ROOT / "01_guardian"
OUT_ROOT = GUARD_ROOT / "VFX-Hybrid24"

N_FRAMES = 24
FPS_DEFAULT = 24.0
S96 = 96
S192 = 192
PIVOT_96 = (48, 70)
PIVOT_192 = (96, 140)

# Palette
INK     = (22, 14, 38, 255)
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


def lerp(a: float, b: float, t: float) -> float:
    return a + (b - a) * clamp01(t)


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


# ==============================================================================
# PART 1: Crisp 96x96 Pixel-Art Stained-Glass Primitives (2x nearest onto 192px)
# ==============================================================================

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


def draw_tapered_flare(buf: np.ndarray, cx: float, cy: float, ang_deg: float, length: float, base_w: float, ramp: list, alpha_mul: float = 1.0):
    if length < 1.0 or base_w < 0.2 or alpha_mul <= 0.02:
        return
    ang = math.radians(ang_deg)
    steps = max(12, int(length * 2.0))
    n_r = len(ramp)
    for i in range(steps + 1):
        t = i / steps
        r = length * t
        px = cx + r * math.cos(ang)
        py = cy + r * math.sin(ang)
        nx, ny = -math.sin(ang), math.cos(ang)
        w = base_w * ((1.0 - t) ** 1.12)
        if w < 0.35:
            put(buf, int(round(px)), int(round(py)), with_alpha(ramp[min(n_r - 1, int(t * n_r))], alpha_mul))
            continue
        samples = max(3, int(w * 2.2))
        for dv in np.linspace(-w, w, samples):
            ad = abs(dv) / max(w, 0.01)
            idx = min(n_r - 1, int((t * 0.62 + ad * 0.58) * n_r))
            put(buf, int(round(px + nx * dv)), int(round(py + ny * dv)), with_alpha(ramp[idx], alpha_mul))


def draw_pixel_shard(buf: np.ndarray, cx: float, cy: float, ang_deg: float, rx: float, ry: float, c_hi, c_mid, c_sh, outline_col=NAVY_D, alpha_mul: float = 1.0):
    if rx < 0.7 or ry < 0.7 or alpha_mul <= 0.04:
        return
    a = math.radians(ang_deg)
    ca, sa = math.cos(a), math.sin(a)
    rad = int(max(rx, ry)) + 2
    x0, x1 = max(0, int(cx) - rad), min(buf.shape[1] - 1, int(cx) + rad)
    y0, y1 = max(0, int(cy) - rad), min(buf.shape[0] - 1, int(cy) + rad)
    if x0 >= x1 or y0 >= y1:
        return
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
    if outline_col is not None and alpha_mul > 0.22:
        tmp = add_outline(tmp, with_alpha(outline_col, alpha_mul), alpha_thresh=24)
    for ly in range(h_loc):
        gy = y0 - 1 + ly
        if 0 <= gy < buf.shape[0]:
            for lx in range(w_loc):
                if tmp[ly, lx, 3] > 0:
                    gx = x0 - 1 + lx
                    if 0 <= gx < buf.shape[1]:
                        put(buf, gx, gy, tuple(int(v) for v in tmp[ly, lx]))


def draw_broken_shock_ring(buf: np.ndarray, cx: float, cy: float, rx: float, ry: float, thick: float, ramp: list, phase: float = 0.0, gaps: int = 0, alpha_mul: float = 1.0):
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


def draw_gothic_rose_px(buf: np.ndarray, cx: int, cy: int, rx: float, ry: float, rot: float = 0.0, filled: bool = True, alpha_mul: float = 1.0):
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
            tmp[m1] = (255, 240, 146, int(170 * alpha_mul))
            tmp[m2] = (72, 162, 252, int(160 * alpha_mul))
            tmp[m3] = (42, 68, 142, int(190 * alpha_mul))
            tmp[m4] = (20, 30, 68, int(205 * alpha_mul))
            sub = buf[y0:y1, x0:x1]
            sa = tmp[:, :, 3:4].astype(np.float32) / 255.0
            da = sub[:, :, 3:4].astype(np.float32) / 255.0
            oa = sa + da * (1.0 - sa)
            safe_oa = np.where(oa > 1e-5, oa, 1.0)
            sub[:, :, :3] = np.clip((tmp[:, :, :3].astype(np.float32) * sa + sub[:, :, :3].astype(np.float32) * da * (1.0 - sa)) / safe_oa, 0, 255).astype(np.uint8)
            sub[:, :, 3:4] = np.clip(oa * 255.0, 0, 255).astype(np.uint8)
    draw_broken_shock_ring(buf, cx, cy, rx, ry, 2.2, [WHITE, LEMON, GOLD], gaps=0, alpha_mul=alpha_mul)
    draw_broken_shock_ring(buf, cx, cy, rx * 0.70, ry * 0.70, 1.4, [LEMON, GOLD], gaps=0, alpha_mul=alpha_mul)
    draw_broken_shock_ring(buf, cx, cy, rx * 0.36, ry * 0.36, 1.3, [WHITE, CYAN], gaps=0, alpha_mul=alpha_mul)
    for i in range(8):
        a = rot + i * (math.pi / 4.0)
        x1 = cx + rx * 0.96 * math.cos(a)
        y1 = cy + ry * 0.96 * math.sin(a)
        steps = max(8, int(rx))
        for k in range(steps + 1):
            tk = k / steps
            put(buf, int(round(cx + (x1 - cx) * tk)), int(round(cy + (y1 - cy) * tk)), with_alpha(WHITE if tk < 0.35 else GOLD, alpha_mul))
        jx, jy = cx + rx * 0.84 * math.cos(a + math.pi / 8.0), cy + ry * 0.84 * math.sin(a + math.pi / 8.0)
        draw_disc(buf, jx, jy, 1.4, with_alpha(CYAN_W if i % 2 == 0 else LEMON, alpha_mul))


# ==============================================================================
# PART 2: Smooth 192x192 HD-2D Volumetric & High-Def Stained-Glass Engine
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


def _alpha_over_rgba(dst: Image.Image, src: Image.Image) -> Image.Image:
    out = dst.copy()
    out.alpha_composite(src)
    return out


def _add_glow_over(base_im: Image.Image, glow_rgb: np.ndarray, glow_aa: np.ndarray) -> Image.Image:
    """Additive optical glow (bloom/flares/bokeh) composited smoothly on top of a crisp RGBA layer."""
    b = np.array(base_im, dtype=np.float32)
    out = np.zeros_like(b)
    # Screen-like additive RGB + smooth alpha union so glow never muddies crisp stained glass
    out[:, :, :3] = np.clip(b[:, :, :3] + glow_rgb, 0.0, 255.0)
    ba = b[:, :, 3] / 255.0
    ga = np.clip(glow_aa / 255.0, 0.0, 1.0)
    out[:, :, 3] = np.clip((ba + ga * (1.0 - ba)) * 255.0, 0.0, 255.0)
    return Image.fromarray(out.astype(np.uint8), "RGBA")


def _hd_glass_rose(
    cx: float, cy: float, rx: float, ry: float, rot: float = 0.0,
    mode: str = "solid_glass", alpha_mul: float = 1.0, glow_boost: float = 1.0
) -> Image.Image:
    """
    High-definition 192x192 Cathedral Stained-Glass Rose Window!
      - mode="solid_glass": translucent sapphire/navy/gold glass panes + gilded leadwork + jewel nodes
      - mode="filigree": ethereal luminous golden/cyan etched light filigree (transparent panes!)
    """
    out = np.zeros((S192, S192, 4), dtype=np.float32)
    if rx < 3.0 or ry < 1.5 or alpha_mul <= 0.02:
        return Image.fromarray(out.astype(np.uint8), "RGBA")

    nx = (XX192 - cx) / max(rx, 1.0)
    ny = (YY192 - cy) / max(ry, 1.0)
    d = np.hypot(nx, ny)
    ang = np.arctan2(ny, nx) - rot
    # 8-fold cathedral petal symmetry (periodic in pi/4!)
    p8 = np.abs(np.sin(4.0 * ang))           # 0 on the 8 main mullions, 1 mid-petal
    p8_cos = np.cos(8.0 * ang)               # +1 on even wedges, -1 on odd
    sector_wave = np.sin(4.0 * ang)          # alternates sign across 8 sectors
    edge_aa = np.clip((1.02 - d) / 0.05, 0.0, 1.0)

    if mode == "solid_glass":
        # Rich translucent cathedral stained-glass panes with radial luminosity!
        pane_core = np.clip((0.36 - d) / 0.06, 0.0, 1.0)
        pane_mid = np.clip((0.72 - d) / 0.05, 0.0, 1.0) * (1.0 - pane_core)
        pane_outer = edge_aa * (1.0 - np.clip((0.72 - d) / 0.05, 0.0, 1.0))

        # Alternating sapphire & deep royal navy glass petals in middle ring + warm amber-gold core!
        is_bright = np.clip(sector_wave * 4.0 + 0.5, 0.0, 1.0)
        mid_r = is_bright * 78.0 + (1.0 - is_bright) * 36.0
        mid_g = is_bright * 176.0 + (1.0 - is_bright) * 68.0
        mid_b = is_bright * 255.0 + (1.0 - is_bright) * 158.0
        # Outer stained ring: deep indigo-sapphire with warm gold jewel arcs
        petal_arch = np.exp(-((d - (0.78 + 0.14 * p8)) ** 2) / (2.0 * 0.032 ** 2)) * edge_aa

        # Subtle diagonal specular glass sheen
        sheen = np.clip(0.55 + 0.45 * np.sin(nx * 2.2 - ny * 1.8), 0.35, 1.15)
        pane_r = (pane_core * 255.0 + pane_mid * mid_r + pane_outer * 26.0) * sheen
        pane_g = (pane_core * 238.0 + pane_mid * mid_g + pane_outer * 44.0) * sheen
        pane_b = (pane_core * 144.0 + pane_mid * mid_b + pane_outer * 102.0) * sheen
        pane_a = (pane_core * 0.78 + pane_mid * 0.68 + pane_outer * 0.72) * alpha_mul

        # Crisp gilded leadwork rings + 8 tapered radial mullions + gothic petal arches
        rw = 2.6 / max(rx, 1.0)
        r_out = np.exp(-((d - 0.97) ** 2) / (2.0 * (rw * 1.15) ** 2))
        r_mid = np.exp(-((d - 0.71) ** 2) / (2.0 * (rw * 0.90) ** 2))
        r_in  = np.exp(-((d - 0.36) ** 2) / (2.0 * (rw * 0.85) ** 2))
        # Radial mullions (width normalized in arc distance)
        mullion = np.exp(-((p8 * np.maximum(d, 0.15)) ** 2) / (2.0 * (2.2 / max(rx, 1.0)) ** 2)) * edge_aa
        tracery = np.clip(np.maximum.reduce([r_out, r_mid * 0.9, petal_arch * 0.82, mullion * 0.92]), 0.0, 1.0)

        # Dark navy bevel just outside outer ring for crisp readability
        dark_rim = np.exp(-((d - 1.03) ** 2) / (2.0 * (rw * 1.0) ** 2)) * 0.75 * alpha_mul

        # Composite dark rim -> glass panes -> glowing gilded tracery -> inner cyan ring
        rgb_r = dark_rim * 18.0 + pane_r * (1.0 - tracery * 0.5)
        rgb_g = dark_rim * 28.0 + pane_g * (1.0 - tracery * 0.5)
        rgb_b = dark_rim * 64.0 + pane_b * (1.0 - tracery * 0.5)

        rgb_r += tracery * 255.0 * glow_boost + r_in * 190.0 * glow_boost
        rgb_g += tracery * 228.0 * glow_boost + r_in * 246.0 * glow_boost
        rgb_b += tracery * 124.0 * glow_boost + r_in * 255.0 * glow_boost

        # 8 glowing crown jewels between mullions!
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
    else:
        # "filigree": delicate luminous etched golden & sapphire cathedral light lines (Proposal C!)
        rw = 2.1 / max(rx, 1.0)
        r_out = np.exp(-((d - 0.97) ** 2) / (2.0 * (rw * 1.1) ** 2))
        r_mid = np.exp(-((d - 0.68) ** 2) / (2.0 * (rw * 0.85) ** 2))
        r_in  = np.exp(-((d - 0.34) ** 2) / (2.0 * (rw * 0.85) ** 2))
        petal_arch = np.exp(-((d - (0.72 + 0.20 * p8)) ** 2) / (2.0 * 0.026 ** 2)) * edge_aa
        mullion = np.exp(-((p8 * np.maximum(d, 0.14)) ** 2) / (2.0 * (1.7 / max(rx, 1.0)) ** 2)) * edge_aa
        gold_lines = np.clip(np.maximum.reduce([r_out, r_mid * 0.85, petal_arch * 0.85, mullion * 0.78]), 0.0, 1.0)
        # Soft translucent sapphire wash inside alternating petals
        wash = edge_aa * (0.20 + 0.14 * np.clip(p8_cos, 0.0, 1.0)) * (1.0 - d * 0.35)
        rgb_r = (gold_lines * 255.0 + r_in * 175.0 + wash * 90.0) * glow_boost
        rgb_g = (gold_lines * 232.0 + r_in * 242.0 + wash * 195.0) * glow_boost
        rgb_b = (gold_lines * 136.0 + r_in * 255.0 + wash * 255.0) * glow_boost
        tot_a = np.clip((gold_lines * 0.95 + r_in * 0.9 + wash * 0.65) * alpha_mul, 0.0, 1.0)
        out[:, :, 0] = np.clip(rgb_r, 0, 255)
        out[:, :, 1] = np.clip(rgb_g, 0, 255)
        out[:, :, 2] = np.clip(rgb_b, 0, 255)
        out[:, :, 3] = np.clip(tot_a * 255.0, 0, 255)

    return Image.fromarray(out.astype(np.uint8), "RGBA")


def _hd_crystal_shard(
    rgb: np.ndarray, aa: np.ndarray, cx: float, cy: float, ang_deg: float,
    rx: float, ry: float, col_core, col_edge, weight: float = 1.0,
    glint: bool = True, trail_vec: tuple[float, float] | None = None
):
    """High-def faceted stained-glass crystal shard with optional luminous comet trail & specular glint."""
    if rx < 1.2 or ry < 0.8 or weight <= 0.03:
        return
    a = math.radians(ang_deg)
    ca, sa = math.cos(a), math.sin(a)
    pad = int(max(rx, ry) * 2.2) + 8
    x0, x1 = max(0, int(cx) - pad), min(S192, int(cx) + pad + 1)
    y0, y1 = max(0, int(cy) - pad), min(S192, int(cy) + pad + 1)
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
    if trail_vec is not None:
        tvx, tvy = trail_vec
        for k in range(1, 5):
            tk = k / 5.0
            tx, ty = cx - tvx * tk, cy - tvy * tk
            tr = lerp(ry * 1.15, 1.8, tk)
            _hd_accum(rgb, aa, _hd_radial(tx, ty, tr, tr, 1.8), col_edge, weight * (1.0 - tk) * 0.42)


# ==============================================================================
# HYBRID A: 01_pixel_stained_aura (시안2 70% 픽셀 성유물 + 시안4 30% HD-2D 후광)
# ==============================================================================

def ha_impact() -> list[Image.Image]:
    cx96, cy96 = 48.0, 50.0
    cx, cy = 96.0, 100.0
    fs = []
    for fi in range(N_FRAMES):
        t = fi / (N_FRAMES - 1)
        u = ease_out_cubic(t)
        # 1. Soft HD-2D volumetric backdrop aura (30% Proposal 4)
        bg_rgb = np.zeros((S192, S192, 3), dtype=np.float32)
        bg_aa = np.zeros((S192, S192), dtype=np.float32)
        e_in = lerp(0.40, 1.0, ease_out_quad(remap(t, 0.0, 0.14)))
        env = e_in * (1.0 - ease_in_quad(remap(t, 0.24, 0.96)))
        _hd_accum(bg_rgb, bg_aa, _hd_radial(cx, cy, lerp(28.0, 74.0, u), lerp(28.0, 74.0, u), 2.3), (112, 206, 255), 0.44 * env)
        _hd_accum(bg_rgb, bg_aa, _hd_radial(cx, 140.0, lerp(34.0, 80.0, u), lerp(14.0, 29.0, u), 2.1), (252, 198, 84), 0.42 * env)
        base = _hd_finalize(bg_rgb, bg_aa)

        # 2. Crisp 96px Stained-Glass Pixel Art scaled 2x NEAREST (70% Proposal 2)
        b = new_buf(S96)
        if t < 0.88:
            gu = ease_out_cubic(remap(t, 0.04, 0.86))
            ga = 1.0 - ease_in_quad(remap(t, 0.44, 0.88))
            draw_gothic_rose_px(b, int(cx96), 70, lerp(12.0, 39.0, gu), lerp(4.5, 14.0, gu), rot=t * 1.4, filled=(t < 0.34), alpha_mul=ga)
        if t < 0.36:
            ru = ease_out_quad(remap(t, 0.0, 0.22))
            ra = 1.0 - ease_in_quad(remap(t, 0.22, 0.36))
            draw_gothic_rose_px(b, int(cx96), int(cy96), lerp(9.0, 24.0, ru), lerp(9.0, 24.0, ru), rot=t * 1.8, filled=(t < 0.28), alpha_mul=ra)
        if t < 0.56:
            su = ease_out_quad(remap(t, 0.02, 0.18))
            sa = 1.0 - ease_in_quad(remap(t, 0.26, 0.56))
            for a, L, bw, ramp in [
                (-90, 41, 5.0, [WHITE, CREAM, LEMON, GOLD, NAVY]),
                (90,  25, 4.2, [WHITE, CREAM, LEMON, GOLD, NAVY]),
                (0,   37, 4.4, [WHITE, CYAN_W, CYAN, SAPPH, NAVY]),
                (180, 37, 4.4, [WHITE, CYAN_W, CYAN, SAPPH, NAVY]),
            ]:
                draw_tapered_flare(b, cx96, cy96, a, L * su, bw * (0.4 + 0.6 * su), ramp, alpha_mul=sa)
            draw_disc(b, cx96, cy96, 6.2 * sa, with_alpha(WHITE, sa))
        if t >= 0.15:
            su = ease_out_cubic(remap(t, 0.15, 0.98))
            fa = 1.0 - ease_in_quad(remap(t, 0.66, 0.98))
            for idx in range(12):
                base_a = idx * 30.0 + 15.0
                rad = 10.0 + (26.0 + (idx % 3) * 8.0) * su
                sx = cx96 + rad * math.cos(math.radians(base_a))
                sy = cy96 + rad * 0.85 * math.sin(math.radians(base_a)) - 7.0 * su + 9.0 * (su ** 2.2)
                spin = base_a + (1 if idx % 2 == 0 else -1) * (160.0 * su)
                sz = lerp(5.4, 2.0, su)
                if idx % 3 == 0:
                    draw_pixel_shard(b, sx, sy, spin, sz, sz * 0.56, WHITE, CYAN, SAPPH, NAVY_D, alpha_mul=fa)
                elif idx % 3 == 1:
                    draw_pixel_shard(b, sx, sy, spin, sz * 0.95, sz * 0.56, WHITE, LEMON, GOLD, INK, alpha_mul=fa)
                else:
                    draw_pixel_shard(b, sx, sy, spin, sz * 0.88, sz * 0.55, WHITE, CREAM, NAVY, INK, alpha_mul=fa)
        px_im = Image.fromarray(b, "RGBA").resize((S192, S192), Image.Resampling.NEAREST)
        comp = _alpha_over_rgba(base, px_im)

        # 3. Delicate foreground anamorphic glint + soft bokeh motes (Proposal 4 finish)
        fg_rgb = np.zeros((S192, S192, 3), dtype=np.float32)
        fg_aa = np.zeros((S192, S192), dtype=np.float32)
        fl_env = e_in * (1.0 - ease_in_quad(remap(t, 0.18, 0.52)))
        if fl_env > 0.02:
            hx = lerp(26.0, 82.0, ease_out_cubic(remap(t, 0.0, 0.18))) * (0.45 + 0.55 * fl_env)
            _hd_accum(fg_rgb, fg_aa, _hd_radial(cx, cy, hx, 3.8, 1.9), (255, 250, 224), 0.72 * fl_env)
            _hd_accum(fg_rgb, fg_aa, _hd_radial(cx, cy, 4.0, hx * 0.95, 1.9), (255, 250, 224), 0.72 * fl_env)
        bf = clamp01(remap(t, 0.06, 0.18)) * (1.0 - ease_in_quad(remap(t, 0.68, 1.0)))
        for idx in range(14):
            a = idx * (2.0 * math.pi / 14.0) + 0.45 * u
            dist = (18.0 + (idx % 3) * 12.0) + (52.0 + (idx % 4) * 12.0) * u
            px = cx + dist * math.cos(a)
            py = cy + dist * 0.78 * math.sin(a) - 28.0 * u
            col = (156, 234, 255) if idx % 2 == 0 else (255, 236, 148)
            tw = 0.72 + 0.28 * math.sin(t * 14.0 + idx * 1.9)
            _hd_accum(fg_rgb, fg_aa, _hd_radial(px, py, 3.6, 3.6, 1.7), col, 0.62 * bf * tw)
        fs.append(_add_glow_over(comp, fg_rgb, fg_aa))
    return fs


def ha_glyph() -> list[Image.Image]:
    cx96, cy96 = PIVOT_96
    cx, cy = float(PIVOT_192[0]), float(PIVOT_192[1])
    fs = []
    for fi in range(N_FRAMES):
        p = fi / N_FRAMES
        tau = 2.0 * math.pi * p
        pulse = 1.0 + 0.03 * math.sin(tau)
        # Soft HD-2D golden/sapphire aura behind
        bg_rgb = np.zeros((S192, S192, 3), dtype=np.float32)
        bg_aa = np.zeros((S192, S192), dtype=np.float32)
        _hd_accum(bg_rgb, bg_aa, _hd_radial(cx, cy, 80.0 * pulse, 30.0 * pulse, 2.2), (248, 196, 82), 0.36)
        _hd_accum(bg_rgb, bg_aa, _hd_ring(cx, cy, 74.0 * pulse, 28.0 * pulse, 5.5), (132, 224, 255), 0.45)
        in_x = np.clip(1.0 - ((XX192 - cx) / 64.0) ** 2, 0.0, 1.0)
        in_y = np.clip(1.0 - (cy - YY192) / 68.0, 0.0, 1.0) * (YY192 <= cy)
        _hd_accum(bg_rgb, bg_aa, (in_x ** 0.8) * (in_y ** 2.3), (150, 228, 255), 0.24 + 0.05 * math.sin(tau))
        base = _hd_finalize(bg_rgb, bg_aa)

        # Crisp 2x pixel gothic rose window + orbiting shards
        b = new_buf(S96)
        rot = p * (math.pi / 4.0)
        rx, ry = 36.0 * pulse, 14.0 * pulse
        draw_gothic_rose_px(b, cx96, cy96, rx, ry, rot=rot, filled=True)
        for idx in range(8):
            u = (p + idx / 8.0) % 1.0
            env = math.sin(u * math.pi)
            a = tau * 0.5 + idx * (math.pi / 4.0)
            sx = cx96 + (rx - 4) * math.cos(a)
            sy = cy96 + (ry - 2) * math.sin(a) - 28.0 * u
            draw_pixel_shard(b, sx, sy, 90 + math.sin(tau + idx) * 18, 2.2, 3.6, WHITE, CYAN if idx % 2 == 0 else LEMON, SAPPH if idx % 2 == 0 else GOLD, NAVY_D, alpha_mul=env)
        comp = _alpha_over_rgba(base, Image.fromarray(b, "RGBA").resize((S192, S192), Image.Resampling.NEAREST))

        # Subtle rising bokeh overlay
        fg_rgb = np.zeros((S192, S192, 3), dtype=np.float32)
        fg_aa = np.zeros((S192, S192), dtype=np.float32)
        for idx in range(10):
            u = (p + idx / 10.0) % 1.0
            env = math.sin(u * math.pi)
            a = -tau + idx * (2.0 * math.pi / 10.0)
            px = cx + 60.0 * math.cos(a)
            py = cy + 20.0 * math.sin(a) - 62.0 * u
            col = (158, 238, 255) if idx % 2 == 0 else (255, 242, 168)
            _hd_accum(fg_rgb, fg_aa, _hd_radial(px, py, 3.4, 3.4, 1.7), col, 0.65 * env)
        fs.append(_add_glow_over(comp, fg_rgb, fg_aa))
    return fs


def ha_pillar() -> list[Image.Image]:
    cx96, cy96 = PIVOT_96
    cx, cy = float(PIVOT_192[0]), float(PIVOT_192[1])
    fs = []
    for fi in range(N_FRAMES):
        t = fi / (N_FRAMES - 1)
        inten = lerp(0.35, 1.0, ease_out_quad(remap(t, 0.0, 0.14))) * (1.0 - ease_in_quad(remap(t, 0.68, 0.98)))
        y_head = lerp(24.0, cy + 6.0, ease_out_cubic(remap(t, 0.0, 0.18)))

        # Soft HD-2D volumetric outer halo behind crisp pixel pillar
        bg_rgb = np.zeros((S192, S192, 3), dtype=np.float32)
        bg_aa = np.zeros((S192, S192), dtype=np.float32)
        bw = lerp(16.0, 46.0, ease_out_cubic(remap(t, 0.02, 0.24))) * (1.0 - ease_in_quad(remap(t, 0.66, 0.98)))
        ym = np.clip((y_head - YY192) / 18.0, 0.0, 1.0) * np.clip((YY192 - 14.0) / 14.0, 0.0, 1.0)
        _hd_accum(bg_rgb, bg_aa, np.exp(-((XX192 - cx) ** 2) / (2.0 * max(bw, 4.0) ** 2)) * ym, (252, 200, 82), 0.56 * inten)
        for side in (-1, 1):
            _hd_accum(bg_rgb, bg_aa, np.exp(-((XX192 - (cx + side * bw * 0.78)) ** 2) / (2.0 * 9.0 ** 2)) * ym, (124, 218, 255), 0.42 * inten)
        if t >= 0.08:
            gu = ease_out_cubic(remap(t, 0.08, 0.92))
            _hd_accum(bg_rgb, bg_aa, _hd_radial(cx, cy, lerp(44.0, 88.0, gu), lerp(16.0, 32.0, gu), 2.1), (255, 224, 128), 0.52 * inten)
        base = _hd_finalize(bg_rgb, bg_aa)

        # Crisp 2x pixel cathedral portal + column + ground rose + shards
        b = new_buf(S96)
        y_bot = int(round(lerp(18.0, cy96 + 1.0, ease_out_cubic(remap(t, 0.0, 0.18)))))
        portal_s = lerp(0.38, 1.0, ease_out_quad(remap(t, 0.0, 0.16))) * (1.0 - ease_in_quad(remap(t, 0.72, 0.96)))
        if portal_s > 0.05:
            draw_gothic_rose_px(b, cx96, 14, 24.0 * portal_s, 9.0 * portal_s, rot=t * 2.4, filled=True, alpha_mul=portal_s)
        hw = int(round(lerp(3.0, 15.0, ease_out_cubic(remap(t, 0.04, 0.24))) * (1.0 - ease_in_quad(remap(t, 0.66, 0.96)))))
        if hw >= 1 and inten > 0.04:
            for y in range(14, min(S96, y_bot + 1)):
                for dx in range(-hw, hw + 1):
                    ad = abs(dx) / max(hw, 1)
                    col = WHITE if ad < 0.30 else (CREAM if ad < 0.58 else (LEMON if ad < 0.80 else GOLD))
                    put(b, cx96 + dx, y, (col[0], col[1], col[2], int(225 * inten)))
        if t >= 0.08:
            gu = ease_out_cubic(remap(t, 0.08, 0.88))
            ga = 1.0 - ease_in_quad(remap(t, 0.72, 0.98))
            draw_gothic_rose_px(b, cx96, cy96, lerp(14.0, 38.0, gu), lerp(5.0, 14.0, gu), rot=-t * 2.0, filled=(t < 0.62), alpha_mul=ga)
            for idx in range(10):
                u = remap(t, 0.10 + idx * 0.025, 0.98)
                if 0.0 < u < 1.0:
                    a = idx * 0.63 + u * 5.0
                    sx = cx96 + (12.0 + 22.0 * u) * math.cos(a)
                    sy = cy96 - 4.0 - 52.0 * u
                    draw_pixel_shard(b, sx, sy, math.degrees(a), 3.1, 2.0, WHITE, CYAN if idx % 2 == 0 else LEMON, SAPPH if idx % 2 == 0 else GOLD, NAVY_D, alpha_mul=math.sin(u * math.pi))
        comp = _alpha_over_rgba(base, Image.fromarray(b, "RGBA").resize((S192, S192), Image.Resampling.NEAREST))

        # Foreground horizontal impact flash + delicate rising bokeh
        fg_rgb = np.zeros((S192, S192, 3), dtype=np.float32)
        fg_aa = np.zeros((S192, S192), dtype=np.float32)
        fl = clamp01(remap(t, 0.12, 0.20)) * (1.0 - ease_in_quad(remap(t, 0.32, 0.62)))
        _hd_accum(fg_rgb, fg_aa, _hd_radial(cx, cy - 6.0, 86.0, 6.0, 2.2), (255, 252, 224), 0.78 * fl)
        for idx in range(14):
            u = remap(t, 0.06 + idx * 0.02, 0.98)
            if 0.0 < u < 1.0:
                px = cx + math.sin(idx * 2.2 + u * 5.0) * (bw + 20.0)
                py = (cy - 8.0) - 126.0 * u
                col = (162, 238, 255) if idx % 3 == 0 else (255, 242, 166)
                _hd_accum(fg_rgb, fg_aa, _hd_radial(px, py, 3.4, 3.4, 1.7), col, 0.65 * math.sin(u * math.pi))
        fs.append(_add_glow_over(comp, fg_rgb, fg_aa))
    return fs


# ==============================================================================
# HYBRID B: 02_cathedral_prism_hd2d (시안2 50% 고해상도 성당 유리 + 시안4 50% HD-2D 광줄기)
# ==============================================================================

def hb_impact() -> list[Image.Image]:
    cx, cy = 96.0, 100.0
    fs = []
    for fi in range(N_FRAMES):
        t = fi / (N_FRAMES - 1)
        u = ease_out_cubic(t)
        e_in = lerp(0.42, 1.0, ease_out_quad(remap(t, 0.0, 0.14)))
        env = e_in * (1.0 - ease_in_quad(remap(t, 0.24, 0.96)))

        # 1. Volumetric cathedral glow backdrop
        bg_rgb = np.zeros((S192, S192, 3), dtype=np.float32)
        bg_aa = np.zeros((S192, S192), dtype=np.float32)
        _hd_accum(bg_rgb, bg_aa, _hd_radial(cx, cy, lerp(34.0, 78.0, u), lerp(34.0, 78.0, u), 2.2), (108, 200, 255), 0.58 * env)
        _hd_accum(bg_rgb, bg_aa, _hd_radial(cx, cy, lerp(18.0, 52.0, u), lerp(18.0, 52.0, u), 2.0), (255, 214, 102), 0.72 * env)
        _hd_accum(bg_rgb, bg_aa, _hd_ring(cx, 140.0, lerp(24.0, 84.0, u), lerp(9.0, 30.0, u), 4.5), (255, 224, 126), 0.78 * env)
        base = _hd_finalize(bg_rgb, bg_aa)

        # 2. High-definition 192px Cathedral Stained-Glass Rose Windows (ground + vertical core!)
        if t < 0.88:
            gu = ease_out_cubic(remap(t, 0.04, 0.86))
            ga = 1.0 - ease_in_quad(remap(t, 0.46, 0.88))
            base = _alpha_over_rgba(base, _hd_glass_rose(cx, 140.0, lerp(24.0, 78.0, gu), lerp(9.0, 28.0, gu), rot=t * 1.4, mode="solid_glass", alpha_mul=ga))
        if t < 0.42:
            ru = ease_out_quad(remap(t, 0.0, 0.24))
            ra = 1.0 - ease_in_quad(remap(t, 0.22, 0.42))
            base = _alpha_over_rgba(base, _hd_glass_rose(cx, cy, lerp(18.0, 52.0, ru), lerp(18.0, 52.0, ru), rot=t * 1.8, mode="solid_glass", alpha_mul=ra, glow_boost=1.15))

        # 3. Additive HD-2D Anamorphic Cross Flares + Rotating Faceted Crystal Shards + Prism Bokeh!
        fg_rgb = np.zeros((S192, S192, 3), dtype=np.float32)
        fg_aa = np.zeros((S192, S192), dtype=np.float32)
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


def hb_glyph() -> list[Image.Image]:
    cx, cy = float(PIVOT_192[0]), float(PIVOT_192[1])
    fs = []
    for fi in range(N_FRAMES):
        p = fi / N_FRAMES
        tau = 2.0 * math.pi * p
        pulse = 1.0 + 0.035 * math.sin(tau)
        rx, ry = 72.0 * pulse, 27.0 * pulse

        # Soft golden-sapphire cathedral floor aura
        bg_rgb = np.zeros((S192, S192, 3), dtype=np.float32)
        bg_aa = np.zeros((S192, S192), dtype=np.float32)
        _hd_accum(bg_rgb, bg_aa, _hd_radial(cx, cy, rx * 1.15, ry * 1.15, 2.0), (248, 192, 72), 0.45)
        _hd_accum(bg_rgb, bg_aa, _hd_ring(cx, cy, rx * 1.03, ry * 1.03, 5.0), (146, 232, 255), 0.55)
        base = _hd_finalize(bg_rgb, bg_aa)

        # Seamless high-def solid stained-glass rose window (exact pi/4 rotation!)
        base = _alpha_over_rgba(base, _hd_glass_rose(cx, cy, rx, ry, rot=p * (math.pi / 4.0), mode="solid_glass", alpha_mul=0.96))

        # Volumetric cathedral light curtain + orbiting faceted crystal shards + rising bokeh
        fg_rgb = np.zeros((S192, S192, 3), dtype=np.float32)
        fg_aa = np.zeros((S192, S192), dtype=np.float32)
        in_x = np.clip(1.0 - ((XX192 - cx) / (rx * 0.88)) ** 2, 0.0, 1.0)
        in_y = np.clip(1.0 - (cy - YY192) / 76.0, 0.0, 1.0) * (YY192 <= cy)
        _hd_accum(fg_rgb, fg_aa, (in_x ** 0.75) * (in_y ** 2.1), (156, 230, 255), 0.28 + 0.05 * math.sin(tau))
        # Shimmering vertical prism shafts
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


def hb_pillar() -> list[Image.Image]:
    cx, cy = float(PIVOT_192[0]), float(PIVOT_192[1])
    fs = []
    for fi in range(N_FRAMES):
        t = fi / (N_FRAMES - 1)
        inten = lerp(0.36, 1.0, ease_out_quad(remap(t, 0.0, 0.14))) * (1.0 - ease_in_quad(remap(t, 0.66, 0.98)))
        y_head = lerp(28.0, cy + 6.0, ease_out_cubic(remap(t, 0.0, 0.16)))
        bw = (lerp(14.0, 40.0, ease_out_cubic(remap(t, 0.02, 0.24))) if t < 0.24 else
              (40.0 + math.sin(t * 22.0) * 2.0 - 7.0 * remap(t, 0.24, 0.64) if t < 0.64 else
               lerp(33.0, 4.0, ease_in_quad(remap(t, 0.64, 0.98)))))

        # 1. Ground stained-glass rose window + overhead floating rose portal!
        base = Image.new("RGBA", (S192, S192), (0, 0, 0, 0))
        if t >= 0.06:
            gu = ease_out_cubic(remap(t, 0.06, 0.90))
            ga = 1.0 - ease_in_quad(remap(t, 0.70, 0.98))
            base = _alpha_over_rgba(base, _hd_glass_rose(cx, cy, lerp(28.0, 78.0, gu), lerp(10.0, 28.0, gu), rot=-t * 2.0, mode="solid_glass", alpha_mul=ga))
        portal_s = lerp(0.42, 1.0, ease_out_quad(remap(t, 0.0, 0.16))) * (1.0 - ease_in_quad(remap(t, 0.72, 0.96)))
        if portal_s > 0.05:
            base = _alpha_over_rgba(base, _hd_glass_rose(cx, 26.0, 50.0 * portal_s, 17.0 * portal_s, rot=t * 2.4, mode="solid_glass", alpha_mul=portal_s, glow_boost=1.1))

        # 2. Volumetric cathedral beam + twin angled sapphire prism God-rays + ground ripples + crystal shards + bokeh!
        fg_rgb = np.zeros((S192, S192, 3), dtype=np.float32)
        fg_aa = np.zeros((S192, S192), dtype=np.float32)
        ym = np.clip((y_head - YY192) / 16.0, 0.0, 1.0) * np.clip((YY192 - 22.0) / 10.0, 0.0, 1.0)
        _hd_accum(fg_rgb, fg_aa, np.exp(-((XX192 - cx) ** 2) / (2.0 * (bw * 0.80) ** 2)) * ym, (252, 198, 76), 0.90 * inten)
        _hd_accum(fg_rgb, fg_aa, np.exp(-((XX192 - cx) ** 2) / (2.0 * (bw * 0.28) ** 2)) * ym, (255, 254, 240), 1.22 * inten)
        # Angled cathedral stained-glass God-rays flaring outward as they descend!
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


# ==============================================================================
# HYBRID C: 03_celestial_filigree (시안2 30% 고딕 각인 + 시안4 70% 천상 볼류메트릭)
# ==============================================================================

def hc_impact() -> list[Image.Image]:
    cx, cy = 96.0, 102.0
    fs = []
    for fi in range(N_FRAMES):
        t = fi / (N_FRAMES - 1)
        u = ease_out_cubic(t)
        e_in = lerp(0.40, 1.0, ease_out_quad(remap(t, 0.0, 0.14)))
        env = e_in * (1.0 - ease_in_quad(remap(t, 0.22, 0.96)))

        # 1. Dreamy HD-2D volumetric light + floor pool (70% Proposal 4)
        rgb = np.zeros((S192, S192, 3), dtype=np.float32)
        aa = np.zeros((S192, S192), dtype=np.float32)
        r_core = lerp(22.0, 64.0, ease_out_quad(remap(t, 0.0, 0.35))) * lerp(1.0, 0.35, remap(t, 0.35, 1.0))
        _hd_accum(rgb, aa, _hd_radial(cx, cy, r_core * 1.48, r_core * 1.48, 2.3), (255, 198, 78), 0.86 * env)
        _hd_accum(rgb, aa, _hd_radial(cx, cy, r_core * 1.10, r_core * 1.10, 2.2), (118, 212, 255), 0.42 * env)
        _hd_accum(rgb, aa, _hd_radial(cx, cy, r_core * 0.62, r_core * 0.62, 1.9), (255, 252, 236), 1.18 * env)
        _hd_accum(rgb, aa, _hd_ring(cx, 140.0, lerp(22.0, 86.0, u), lerp(8.0, 31.0, u), 4.6), (255, 220, 120), 0.86 * env)
        _hd_accum(rgb, aa, _hd_radial(cx, 140.0, lerp(36.0, 78.0, u), lerp(14.0, 28.0, u), 2.2), (252, 186, 72), 0.48 * env)
        base = _hd_finalize(rgb, aa)

        # 2. Delicate light-etched Gothic Filigree Rose Window (30% Proposal 2)
        if t < 0.86:
            gu = ease_out_cubic(remap(t, 0.04, 0.84))
            ga = (1.0 - ease_in_quad(remap(t, 0.44, 0.86))) * 0.78
            base = _alpha_over_rgba(base, _hd_glass_rose(cx, 140.0, lerp(22.0, 78.0, gu), lerp(8.0, 28.0, gu), rot=t * 1.2, mode="filigree", alpha_mul=ga))
        if t < 0.48:
            ru = ease_out_cubic(remap(t, 0.0, 0.34))
            ra = (1.0 - ease_in_quad(remap(t, 0.24, 0.48))) * 0.82
            base = _alpha_over_rgba(base, _hd_glass_rose(cx, cy, lerp(16.0, 56.0, ru), lerp(16.0, 56.0, ru), rot=-t * 1.5, mode="filigree", alpha_mul=ra, glow_boost=1.15))

        # 3. Grand anamorphic lens flare + abundant twinkling bokeh + delicate luminous crystal glints
        fg_rgb = np.zeros((S192, S192, 3), dtype=np.float32)
        fg_aa = np.zeros((S192, S192), dtype=np.float32)
        fl_env = e_in * (1.0 - ease_in_quad(remap(t, 0.18, 0.62)))
        if fl_env > 0.02:
            hx = lerp(34.0, 90.0, ease_out_cubic(remap(t, 0.0, 0.20))) * (0.4 + 0.6 * fl_env)
            vy = lerp(38.0, 88.0, ease_out_cubic(remap(t, 0.0, 0.20))) * (0.4 + 0.6 * fl_env)
            _hd_accum(fg_rgb, fg_aa, _hd_radial(cx, cy, hx, 9.0, 2.2), (255, 244, 198), 1.05 * fl_env)
            _hd_accum(fg_rgb, fg_aa, _hd_radial(cx, cy, 10.0, vy, 2.2), (255, 244, 198), 1.05 * fl_env)
            _hd_accum(fg_rgb, fg_aa, _hd_radial(cx, cy, hx * 0.85, 3.2, 1.8), (255, 255, 255), 1.20 * fl_env)
            _hd_accum(fg_rgb, fg_aa, _hd_radial(cx, cy, 3.2, vy * 0.85, 1.8), (255, 255, 255), 1.20 * fl_env)
            hr = lerp(16.0, 76.0, ease_out_cubic(remap(t, 0.04, 0.62)))
            _hd_accum(fg_rgb, fg_aa, _hd_ring(cx, cy, hr, hr, 5.0), (138, 228, 255), 0.78 * fl_env)

        bf = clamp01(remap(t, 0.04, 0.16)) * (1.0 - ease_in_quad(remap(t, 0.68, 1.0)))
        for idx in range(20):
            a = idx * (2.0 * math.pi / 20.0) + 0.55 * u
            dist = (14.0 + (idx % 4) * 10.0) + (56.0 + (idx % 3) * 16.0) * u
            px = cx + dist * math.cos(a) + math.sin(t * 7.0 + idx) * 3.0
            py = cy + dist * 0.76 * math.sin(a) - 34.0 * u
            br = lerp(6.0, 2.6, u) if idx % 3 == 0 else lerp(3.8, 2.0, u)
            col = (162, 238, 255) if idx % 3 == 0 else (255, 238, 152)
            tw = 0.72 + 0.28 * math.sin(t * 14.0 + idx * 1.7)
            if idx % 5 == 0 and t >= 0.14:
                _hd_crystal_shard(fg_rgb, fg_aa, px, py, math.degrees(a) + 90 * u, lerp(7.2, 3.2, u), lerp(4.0, 1.8, u), col, (255, 255, 255), weight=0.80 * bf, glint=True)
            else:
                _hd_accum(fg_rgb, fg_aa, _hd_radial(px, py, br, br, 1.6), col, 0.92 * bf * tw)
                if idx % 3 == 0:
                    _hd_accum(fg_rgb, fg_aa, _hd_radial(px, py, br * 2.4, 1.5, 1.5), (255, 255, 255), 0.72 * bf * tw)
                    _hd_accum(fg_rgb, fg_aa, _hd_radial(px, py, 1.5, br * 2.4, 1.5), (255, 255, 255), 0.72 * bf * tw)
        fs.append(_add_glow_over(base, fg_rgb, fg_aa))
    return fs


def hc_glyph() -> list[Image.Image]:
    cx, cy = float(PIVOT_192[0]), float(PIVOT_192[1])
    fs = []
    for fi in range(N_FRAMES):
        p = fi / N_FRAMES
        tau = 2.0 * math.pi * p
        pulse = 1.0 + 0.04 * math.sin(tau)
        rx, ry = 72.0 * pulse, 27.0 * pulse

        # Soft dreamy HD-2D light pool + mist
        rgb = np.zeros((S192, S192, 3), dtype=np.float32)
        aa = np.zeros((S192, S192), dtype=np.float32)
        _hd_accum(rgb, aa, _hd_radial(cx, cy, rx * 1.12, ry * 1.12, 2.0), (248, 188, 68), 0.50)
        _hd_accum(rgb, aa, _hd_ring(cx, cy, rx, ry, 4.8), (255, 240, 156), 0.95)
        _hd_accum(rgb, aa, _hd_ring(cx, cy, rx * 0.64, ry * 0.64, 3.2), (146, 232, 255), 0.80)
        in_x = np.clip(1.0 - ((XX192 - cx) / max(rx * 0.9, 1.0)) ** 2, 0.0, 1.0)
        in_y = np.clip(1.0 - (cy - YY192) / 78.0, 0.0, 1.0) * (YY192 <= cy)
        _hd_accum(rgb, aa, (in_x ** 0.7) * (in_y ** 2.1), (255, 234, 152), 0.36 + 0.06 * math.sin(tau))
        base = _hd_finalize(rgb, aa)

        # Delicate rotating golden/sapphire Gothic filigree etched inside the aura!
        base = _alpha_over_rgba(base, _hd_glass_rose(cx, cy, rx * 0.98, ry * 0.98, rot=p * (math.pi / 4.0), mode="filigree", alpha_mul=0.82))

        fg_rgb = np.zeros((S192, S192, 3), dtype=np.float32)
        fg_aa = np.zeros((S192, S192), dtype=np.float32)
        for idx in range(16):
            u = (p + idx / 16.0) % 1.0
            env = math.sin(u * math.pi)
            a = tau + idx * (2.0 * math.pi / 16.0)
            px = cx + rx * 0.82 * math.cos(a)
            py = cy + ry * 0.75 * math.sin(a) - 68.0 * u
            col = (158, 238, 255) if idx % 3 == 0 else (255, 244, 178)
            if idx % 4 == 0:
                _hd_crystal_shard(fg_rgb, fg_aa, px, py, 90, 3.2, 5.2, col, (255, 255, 255), weight=0.78 * env, glint=False)
            else:
                _hd_accum(fg_rgb, fg_aa, _hd_radial(px, py, 4.4, 4.4, 1.7), col, 0.92 * env)
                _hd_accum(fg_rgb, fg_aa, _hd_radial(px, py, 2.0, 2.0, 1.5), (255, 255, 255), 0.92 * env)
        fs.append(_add_glow_over(base, fg_rgb, fg_aa))
    return fs


def hc_pillar() -> list[Image.Image]:
    cx, cy = float(PIVOT_192[0]), float(PIVOT_192[1])
    fs = []
    for fi in range(N_FRAMES):
        t = fi / (N_FRAMES - 1)
        inten = lerp(0.36, 1.0, ease_out_quad(remap(t, 0.0, 0.14))) * (1.0 - ease_in_quad(remap(t, 0.66, 0.98)))
        y_head = lerp(24.0, cy + 8.0, ease_out_cubic(remap(t, 0.0, 0.16)))
        bw = (lerp(14.0, 46.0, ease_out_cubic(remap(t, 0.02, 0.24))) if t < 0.24 else
              (46.0 + math.sin(t * 22.0) * 2.5 - 8.0 * remap(t, 0.24, 0.64) if t < 0.64 else
               lerp(38.0, 4.0, ease_in_quad(remap(t, 0.64, 0.98)))))

        # Delicate filigree halos overhead & on ground
        base = Image.new("RGBA", (S192, S192), (0, 0, 0, 0))
        if t >= 0.06:
            gu = ease_out_cubic(remap(t, 0.06, 0.92))
            ga = (1.0 - ease_in_quad(remap(t, 0.70, 0.98))) * 0.82
            base = _alpha_over_rgba(base, _hd_glass_rose(cx, cy, lerp(28.0, 80.0, gu), lerp(10.0, 29.0, gu), rot=-t * 1.8, mode="filigree", alpha_mul=ga))
        portal_s = lerp(0.40, 1.0, ease_out_quad(remap(t, 0.0, 0.16))) * (1.0 - ease_in_quad(remap(t, 0.72, 0.96)))
        if portal_s > 0.05:
            base = _alpha_over_rgba(base, _hd_glass_rose(cx, 24.0, 48.0 * portal_s, 16.0 * portal_s, rot=t * 2.0, mode="filigree", alpha_mul=portal_s * 0.85, glow_boost=1.15))

        # Majestic HD-2D volumetric light shaft + double ripples + abundant bokeh
        fg_rgb = np.zeros((S192, S192, 3), dtype=np.float32)
        fg_aa = np.zeros((S192, S192), dtype=np.float32)
        ym = np.clip((y_head - YY192) / 18.0, 0.0, 1.0)
        _hd_accum(fg_rgb, fg_aa, np.exp(-((XX192 - cx) ** 2) / (2.0 * (bw * 0.82) ** 2)) * ym, (252, 194, 72), 0.95 * inten)
        _hd_accum(fg_rgb, fg_aa, np.exp(-((XX192 - cx) ** 2) / (2.0 * (bw * 0.30) ** 2)) * ym, (255, 254, 240), 1.25 * inten)
        ray_env = clamp01(remap(t, 0.12, 0.26)) * (1.0 - ease_in_quad(remap(t, 0.56, 0.86)))
        for side in (-1, 1):
            _hd_accum(fg_rgb, fg_aa, np.exp(-((XX192 - (cx + side * bw * 0.78)) ** 2) / (2.0 * 7.5 ** 2)) * ym, (132, 224, 255), 0.60 * ray_env)
        if t >= 0.08:
            gu = ease_out_cubic(remap(t, 0.08, 0.94))
            _hd_accum(fg_rgb, fg_aa, _hd_radial(cx, cy, lerp(44.0, 86.0, gu), lerp(18.0, 32.0, gu), 2.0), (255, 224, 124), 0.82 * inten)
            for ridx in range(2):
                ru = (remap(t, 0.10, 0.96) * 1.8 + ridx * 0.5) % 1.0
                _hd_accum(fg_rgb, fg_aa, _hd_ring(cx, cy, lerp(24.0, 88.0, ru), lerp(9.0, 32.0, ru), 4.8), (255, 248, 200), math.sin(ru * math.pi) * inten)
            fl = clamp01(remap(t, 0.12, 0.20)) * (1.0 - ease_in_quad(remap(t, 0.32, 0.65)))
            _hd_accum(fg_rgb, fg_aa, _hd_radial(cx, cy - 8.0, 88.0, 8.0, 2.2), (255, 252, 220), 1.15 * fl)
        for idx in range(22):
            u = remap(t, 0.06 + idx * 0.015, 0.98)
            if 0.0 < u < 1.0:
                px = cx + math.sin(idx * 2.1 + u * 5.0) * (bw + 24.0)
                py = (cy - 6.0) - 132.0 * u
                col = (168, 240, 255) if idx % 3 == 0 else (255, 244, 168)
                _hd_accum(fg_rgb, fg_aa, _hd_radial(px, py, 4.2, 4.2, 1.7), col, 0.95 * math.sin(u * math.pi))
        fs.append(_add_glow_over(base, fg_rgb, fg_aa))
    return fs


# ==============================================================================
# HYBRID D: 04_aegis_radiant_shatter (시안2 55% 고대비 유리 파쇄 + 시안4 45% 발광 트레일·이중 충격파)
# ==============================================================================

def hd_impact() -> list[Image.Image]:
    cx, cy = 96.0, 100.0
    fs = []
    for fi in range(N_FRAMES):
        t = fi / (N_FRAMES - 1)
        u = ease_out_cubic(t)
        e_in = lerp(0.45, 1.0, ease_out_quad(remap(t, 0.0, 0.12)))
        env = e_in * (1.0 - ease_in_quad(remap(t, 0.22, 0.96)))

        # 1. Punchy dual volumetric shockwaves + dark-navy-framed crystal rose lock & shatter!
        bg_rgb = np.zeros((S192, S192, 3), dtype=np.float32)
        bg_aa = np.zeros((S192, S192), dtype=np.float32)
        # Double staggered volumetric ground shock rings
        _hd_accum(bg_rgb, bg_aa, _hd_ring(cx, 140.0, lerp(22.0, 88.0, u), lerp(8.0, 32.0, u), 5.2), (255, 214, 96), 0.92 * env)
        u2 = ease_out_cubic(remap(t, 0.08, 0.94))
        _hd_accum(bg_rgb, bg_aa, _hd_ring(cx, 140.0, lerp(16.0, 74.0, u2), lerp(6.0, 26.0, u2), 3.6), (124, 224, 255), 0.80 * env)
        base = _hd_finalize(bg_rgb, bg_aa)

        # High-contrast solid stained-glass ground emblem + brief snapping central rose shatter!
        if t < 0.86:
            gu = ease_out_cubic(remap(t, 0.04, 0.84))
            ga = 1.0 - ease_in_quad(remap(t, 0.44, 0.86))
            base = _alpha_over_rgba(base, _hd_glass_rose(cx, 140.0, lerp(24.0, 76.0, gu), lerp(9.0, 27.0, gu), rot=t * 1.8, mode="solid_glass", alpha_mul=ga, glow_boost=1.08))
        if t < 0.30:
            # Snappy inward lock (0..0.12) -> sudden explosive burst (0.12..0.30)!
            if t < 0.12:
                ru = ease_in_quad(remap(t, 0.0, 0.12))
                rad = lerp(34.0, 22.0, ru)
                ra = lerp(0.65, 1.0, ru)
            else:
                ru = ease_out_cubic(remap(t, 0.12, 0.30))
                rad = lerp(22.0, 58.0, ru)
                ra = 1.0 - ease_in_quad(remap(t, 0.16, 0.30))
            base = _alpha_over_rgba(base, _hd_glass_rose(cx, cy, rad, rad, rot=t * 3.0, mode="solid_glass", alpha_mul=ra, glow_boost=1.25))

        # 2. Crisp pixel-art navy-outlined glass shards (for ultra-clear combat readability!)
        if t >= 0.12:
            b = new_buf(S96)
            su = ease_out_cubic(remap(t, 0.12, 0.99))
            fa = 1.0 - ease_in_quad(remap(t, 0.66, 0.99))
            for idx in range(12):
                base_a = idx * 30.0 + 15.0
                rad = 10.0 + (28.0 + (idx % 3) * 8.0) * su
                sx = 48.0 + rad * math.cos(math.radians(base_a))
                sy = 50.0 + rad * 0.84 * math.sin(math.radians(base_a)) - 6.0 * su + 8.0 * (su ** 2.1)
                spin = base_a + (1 if idx % 2 == 0 else -1) * (190.0 * su)
                sz = lerp(5.6, 2.1, su)
                if idx % 2 == 0:
                    draw_pixel_shard(b, sx, sy, spin, sz, sz * 0.54, WHITE, CYAN, SAPPH, NAVY_D, alpha_mul=fa)
                else:
                    draw_pixel_shard(b, sx, sy, spin, sz * 0.95, sz * 0.54, WHITE, LEMON, GOLD, INK, alpha_mul=fa)
            base = _alpha_over_rgba(base, Image.fromarray(b, "RGBA").resize((S192, S192), Image.Resampling.NEAREST))

        # 3. High-impact anamorphic burst flash + luminous comet trails behind each flying shard!
        fg_rgb = np.zeros((S192, S192, 3), dtype=np.float32)
        fg_aa = np.zeros((S192, S192), dtype=np.float32)
        fl_env = clamp01(remap(t, 0.08, 0.14)) * (1.0 - ease_in_quad(remap(t, 0.18, 0.52)))
        if t < 0.12:
            # Anticipation bright cyan star-lock
            _hd_accum(fg_rgb, fg_aa, _hd_radial(cx, cy, 24.0, 24.0, 2.0), (168, 242, 255), 0.78 * e_in)
            _hd_accum(fg_rgb, fg_aa, _hd_radial(cx, cy, 42.0, 3.0, 1.8), (255, 255, 255), 0.85 * e_in)
            _hd_accum(fg_rgb, fg_aa, _hd_radial(cx, cy, 3.0, 42.0, 1.8), (255, 255, 255), 0.85 * e_in)
        if fl_env > 0.02:
            hx = lerp(42.0, 92.0, ease_out_cubic(remap(t, 0.10, 0.24)))
            _hd_accum(fg_rgb, fg_aa, _hd_radial(cx, cy, hx, 10.0, 2.1), (255, 232, 148), 1.15 * fl_env)
            _hd_accum(fg_rgb, fg_aa, _hd_radial(cx, cy, 11.0, hx * 0.92, 2.1), (146, 232, 255), 1.05 * fl_env)
            _hd_accum(fg_rgb, fg_aa, _hd_radial(cx, cy, hx * 0.90, 3.4, 1.7), (255, 255, 255), 1.30 * fl_env)
            _hd_accum(fg_rgb, fg_aa, _hd_radial(cx, cy, 3.4, hx * 0.85, 1.7), (255, 255, 255), 1.30 * fl_env)
            # Air spherical shock ring
            ar = lerp(18.0, 76.0, ease_out_cubic(remap(t, 0.12, 0.52)))
            _hd_accum(fg_rgb, fg_aa, _hd_ring(cx, cy, ar, ar, 4.4), (255, 242, 174), 0.85 * fl_env)
        if t >= 0.12:
            su = ease_out_cubic(remap(t, 0.12, 0.99))
            fa = 1.0 - ease_in_quad(remap(t, 0.66, 0.99))
            for idx in range(12):
                base_a = idx * 30.0 + 15.0
                rad = 20.0 + (56.0 + (idx % 3) * 16.0) * su
                ca, sa = math.cos(math.radians(base_a)), math.sin(math.radians(base_a))
                sx = cx + rad * ca
                sy = cy + rad * 0.84 * sa - 12.0 * su + 16.0 * (su ** 2.1)
                tvx, tvy = ca * 24.0 * (1.0 - 0.5 * su), sa * 20.0 * (1.0 - 0.5 * su)
                tcol = (132, 224, 255) if idx % 2 == 0 else (255, 224, 112)
                for k in range(1, 5):
                    tk = k / 5.0
                    _hd_accum(fg_rgb, fg_aa, _hd_radial(sx - tvx * tk, sy - tvy * tk, lerp(4.8, 2.0, tk), lerp(4.8, 2.0, tk), 1.8), tcol, fa * (1.0 - tk) * 0.55)
        fs.append(_add_glow_over(base, fg_rgb, fg_aa))
    return fs


def hd_glyph() -> list[Image.Image]:
    cx, cy = float(PIVOT_192[0]), float(PIVOT_192[1])
    fs = []
    for fi in range(N_FRAMES):
        p = fi / N_FRAMES
        tau = 2.0 * math.pi * p
        pulse = 1.0 + 0.032 * math.sin(tau)
        rx, ry = 74.0 * pulse, 27.0 * pulse

        # Sharp pulsing volumetric outer rim
        bg_rgb = np.zeros((S192, S192, 3), dtype=np.float32)
        bg_aa = np.zeros((S192, S192), dtype=np.float32)
        _hd_accum(bg_rgb, bg_aa, _hd_ring(cx, cy, rx * 1.04, ry * 1.04, 5.2), (124, 222, 255), 0.72)
        _hd_accum(bg_rgb, bg_aa, _hd_radial(cx, cy, rx * 1.08, ry * 1.08, 2.2), (248, 192, 68), 0.40)
        base = _hd_finalize(bg_rgb, bg_aa)

        # High-contrast stained glass + counter-rotating inner filigree sigil!
        base = _alpha_over_rgba(base, _hd_glass_rose(cx, cy, rx, ry, rot=p * (math.pi / 4.0), mode="solid_glass", alpha_mul=0.98, glow_boost=1.08))
        base = _alpha_over_rgba(base, _hd_glass_rose(cx, cy, rx * 0.56, ry * 0.56, rot=-p * (math.pi / 4.0), mode="filigree", alpha_mul=0.72, glow_boost=1.2))

        # Crisp rising pixel shards + luminous comet tails!
        b = new_buf(S96)
        fg_rgb = np.zeros((S192, S192, 3), dtype=np.float32)
        fg_aa = np.zeros((S192, S192), dtype=np.float32)
        for idx in range(8):
            u = (p + idx / 8.0) % 1.0
            env = math.sin(u * math.pi)
            a = tau * 0.5 + idx * (math.pi / 4.0)
            sx96 = 48.0 + 33.0 * math.cos(a)
            sy96 = 70.0 + 11.5 * math.sin(a) - 30.0 * u
            draw_pixel_shard(b, sx96, sy96, 90, 2.1, 3.6, WHITE, CYAN if idx % 2 == 0 else LEMON, SAPPH if idx % 2 == 0 else GOLD, NAVY_D, alpha_mul=env)
            sx, sy = sx96 * 2.0, sy96 * 2.0
            tcol = (146, 232, 255) if idx % 2 == 0 else (255, 232, 134)
            for k in range(1, 4):
                _hd_accum(fg_rgb, fg_aa, _hd_radial(sx, sy + k * 5.0, 3.4 - k * 0.5, 4.6 - k * 0.6, 1.8), tcol, env * (0.58 - k * 0.14))
        base = _alpha_over_rgba(base, Image.fromarray(b, "RGBA").resize((S192, S192), Image.Resampling.NEAREST))
        fs.append(_add_glow_over(base, fg_rgb, fg_aa))
    return fs


def hd_pillar() -> list[Image.Image]:
    cx, cy = float(PIVOT_192[0]), float(PIVOT_192[1])
    fs = []
    for fi in range(N_FRAMES):
        t = fi / (N_FRAMES - 1)
        inten = lerp(0.38, 1.0, ease_out_quad(remap(t, 0.0, 0.12))) * (1.0 - ease_in_quad(remap(t, 0.66, 0.98)))
        y_head = lerp(26.0, cy + 6.0, ease_out_cubic(remap(t, 0.0, 0.14)))
        bw = (lerp(12.0, 42.0, ease_out_cubic(remap(t, 0.02, 0.22))) if t < 0.22 else
              (42.0 + math.sin(t * 26.0) * 2.4 - 7.0 * remap(t, 0.22, 0.64) if t < 0.64 else
               lerp(35.0, 4.0, ease_in_quad(remap(t, 0.64, 0.98)))))

        base = Image.new("RGBA", (S192, S192), (0, 0, 0, 0))
        if t >= 0.06:
            gu = ease_out_cubic(remap(t, 0.06, 0.88))
            ga = 1.0 - ease_in_quad(remap(t, 0.70, 0.98))
            base = _alpha_over_rgba(base, _hd_glass_rose(cx, cy, lerp(28.0, 80.0, gu), lerp(10.0, 29.0, gu), rot=-t * 2.2, mode="solid_glass", alpha_mul=ga, glow_boost=1.08))
        portal_s = lerp(0.42, 1.0, ease_out_quad(remap(t, 0.0, 0.14))) * (1.0 - ease_in_quad(remap(t, 0.72, 0.96)))
        if portal_s > 0.05:
            base = _alpha_over_rgba(base, _hd_glass_rose(cx, 24.0, 52.0 * portal_s, 18.0 * portal_s, rot=t * 2.6, mode="solid_glass", alpha_mul=portal_s, glow_boost=1.15))

        # Crisp rising pixel shards around column
        b = new_buf(S96)
        if t >= 0.08:
            for idx in range(10):
                u = remap(t, 0.08 + idx * 0.024, 0.98)
                if 0.0 < u < 1.0:
                    a = idx * 0.63 + u * 5.6
                    sx = 48.0 + (14.0 + 22.0 * u) * math.cos(a)
                    sy = 70.0 - 4.0 - 54.0 * u
                    draw_pixel_shard(b, sx, sy, math.degrees(a), 3.0, 1.9, WHITE, CYAN if idx % 2 == 0 else LEMON, SAPPH if idx % 2 == 0 else GOLD, NAVY_D, alpha_mul=math.sin(u * math.pi))
        base = _alpha_over_rgba(base, Image.fromarray(b, "RGBA").resize((S192, S192), Image.Resampling.NEAREST))

        # Punchy volumetric beam + 2 climbing shockwave rings + intense impact flare + trailing bokeh!
        fg_rgb = np.zeros((S192, S192, 3), dtype=np.float32)
        fg_aa = np.zeros((S192, S192), dtype=np.float32)
        ym = np.clip((y_head - YY192) / 14.0, 0.0, 1.0) * np.clip((YY192 - 20.0) / 10.0, 0.0, 1.0)
        _hd_accum(fg_rgb, fg_aa, np.exp(-((XX192 - cx) ** 2) / (2.0 * (bw * 0.76) ** 2)) * ym, (255, 200, 74), 0.96 * inten)
        _hd_accum(fg_rgb, fg_aa, np.exp(-((XX192 - cx) ** 2) / (2.0 * (bw * 0.28) ** 2)) * ym, (255, 255, 244), 1.28 * inten)
        for side in (-1, 1):
            _hd_accum(fg_rgb, fg_aa, np.exp(-((XX192 - (cx + side * bw * 0.85)) ** 2) / (2.0 * 6.2 ** 2)) * ym, (124, 224, 255), 0.72 * inten)

        # Climbing horizontal volumetric shock rings along the pillar!
        if t >= 0.10 and t < 0.84:
            for ridx in range(2):
                ru = (t * 2.2 + ridx * 0.5) % 1.0
                ry_p = cy - 8.0 - 110.0 * ru
                _hd_accum(fg_rgb, fg_aa, _hd_ring(cx, ry_p, bw + 18.0 + 12.0 * ru, 9.5, 4.2), (146, 232, 255) if ridx == 0 else (255, 238, 152), math.sin(ru * math.pi) * inten * 0.92)
        if t >= 0.08:
            for ridx in range(2):
                ru = (remap(t, 0.08, 0.96) * 1.9 + ridx * 0.5) % 1.0
                _hd_accum(fg_rgb, fg_aa, _hd_ring(cx, cy, lerp(26.0, 88.0, ru), lerp(10.0, 32.0, ru), 4.6), (255, 244, 184), math.sin(ru * math.pi) * inten * 0.95)
            fl = clamp01(remap(t, 0.10, 0.18)) * (1.0 - ease_in_quad(remap(t, 0.28, 0.60)))
            _hd_accum(fg_rgb, fg_aa, _hd_radial(cx, cy - 6.0, 90.0, 8.5, 2.0), (255, 254, 230), 1.25 * fl)
        for idx in range(14):
            u = remap(t, 0.06 + idx * 0.02, 0.98)
            if 0.0 < u < 1.0:
                px = cx + math.sin(idx * 2.3 + u * 5.2) * (bw + 22.0)
                py = (cy - 6.0) - 126.0 * u
                _hd_accum(fg_rgb, fg_aa, _hd_radial(px, py, 3.6, 3.6, 1.7), (156, 238, 255) if idx % 2 == 0 else (255, 240, 158), 0.78 * math.sin(u * math.pi))
        fs.append(_add_glow_over(base, fg_rgb, fg_aa))
    return fs


PROPOSALS = [
    {
        "id": "01_pixel_stained_aura", "num": "시안 A",
        "ko": "픽셀 성유물 + HD-2D 은은한 후광", "en": "Pixel Stained-Glass + Soft HD-2D Halo",
        "ratio": "시안2 70% : 시안4 30%",
        "res": S192, "pivot": PIVOT_192, "fps": FPS_DEFAULT, "accent": (118, 210, 255),
        "tag": "2× 도트 성유물 + 은은한 볼류메트릭 후광·보케",
        "desc": "도트 캐릭터와 가장 자연스럽게 어우러지는 2× 정수 도트 장미창·유리 파편을 전면에 세우고, HD-2D 후광과 아나모픽 섬광·보케로 고급스러움을 더했습니다.",
        "impact": ha_impact, "glyph": ha_glyph, "pillar": ha_pillar,
    },
    {
        "id": "02_cathedral_prism_hd2d", "num": "시안 B",
        "ko": "HD-2D 시네마틱 성당 프리즘", "en": "HD-2D Cathedral Prism & God-Rays",
        "ratio": "시안2 50% : 시안4 50%",
        "res": S192, "pivot": PIVOT_192, "fps": FPS_DEFAULT, "accent": (152, 232, 255),
        "tag": "고해상도 스테인드글라스 + 사파이어 빛줄기",
        "desc": "장미창과 유리 파편 자체를 고해상도 반투명 스테인드글라스로 승격하고, 창문 사이로 볼류메트릭 성광과 프리즘 보케가 쏟아지는 정통 50:50 융합.",
        "impact": hb_impact, "glyph": hb_glyph, "pillar": hb_pillar,
    },
    {
        "id": "03_celestial_filigree", "num": "시안 C",
        "ko": "천상 볼류메트릭 + 고딕 황금 각인", "en": "Celestial Volumetric + Gothic Filigree",
        "ratio": "시안2 30% : 시안4 70%",
        "res": S192, "pivot": PIVOT_192, "fps": FPS_DEFAULT, "accent": (255, 226, 142),
        "tag": "몽환적 HD-2D 광원 + 빛으로 새긴 장미창 각인",
        "desc": "시안 4의 부드러운 볼류메트릭 광원·렌즈플레어·보케를 메인으로 살리되, 시안 2의 고딕 장미창을 섬세한 황금·사파이어 필리그리 빛 각인으로 녹여냈습니다.",
        "impact": hc_impact, "glyph": hc_glyph, "pillar": hc_pillar,
    },
    {
        "id": "04_aegis_radiant_shatter", "num": "시안 D",
        "ko": "이지스 유리 파쇄 + 발광 트레일", "en": "Aegis Radiant Shatter & Luminous Trails",
        "ratio": "시안2 55% : 시안4 45%",
        "res": S192, "pivot": PIVOT_192, "fps": FPS_DEFAULT, "accent": (255, 198, 92),
        "tag": "타격감 특화 · 고대비 파쇄 + 발광 꼬리·이중 충격파",
        "desc": "보스전 시인성과 타격감에 집중! 고대비 스테인드글라스가 아나모픽 플래시와 함께 산산조각 나고, 픽셀 유리 파편마다 발광 꼬리와 이중 충격파가 퍼집니다.",
        "impact": hd_impact, "glyph": hd_glyph, "pillar": hd_pillar,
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
    dr.text((18, 14), "ASTELLA · 01 수호기사 [시안 2 × 시안 4] 하이브리드 4종 비교판 (24프레임 · 24fps)", fill=(255, 224, 128, 255), font=f_title)
    dr.text((18, 45), "고딕 스테인드글라스(시안 2) + HD-2D 볼류메트릭·보케(시안 4) 비율별 4종 조합 · 수호기사 & 보스 히트박스 2× 스케일 비교", fill=(176, 198, 224, 255), font=f_sub)

    skill_cols = [
        ("impact", "① 십자 여명 폭발 (24F · 24fps)", 4, "cast_impact"),
        ("glyph",  "② 여명의 성채 (24F 무이음 루프)", 8, "cast_glyph"),
        ("pillar", "③ 첫 번째 아침 빛기둥 (24F · 24fps)", 6, "cast_pillar"),
    ]

    for idx, p in enumerate(built):
        x0, y0 = 14, 80 + idx * (row_h + 12)
        acc = p["accent"]
        dr.rounded_rectangle([x0, y0, W - 14, y0 + row_h], radius=12, fill=(24, 30, 44, 255), outline=(*acc, 200), width=2)
        dr.rounded_rectangle([x0 + 12, y0 + 10, x0 + 82, y0 + 32], radius=6, fill=(*acc, 255))
        dr.text((x0 + 21, y0 + 12), p["num"], fill=(16, 14, 26, 255), font=f_name)
        dr.text((x0 + 92, y0 + 10), f"{p['ko']}  ({p['ratio']})", fill=(250, 246, 238, 255), font=f_name)
        dr.rounded_rectangle([W - 362, y0 + 11, W - 26, y0 + 31], radius=5, fill=(36, 46, 68, 255))
        dr.text((W - 354, y0 + 13), p["tag"], fill=(*acc, 255), font=f_sm)
        dr.text((x0 + 14, y0 + 36), p["desc"], fill=(186, 204, 226, 255), font=f_tag)

        for ci, (skey, slbl, peak_i, cast_k) in enumerate(skill_cols):
            bx, by, bw, bh = x0 + 14 + ci * 366, y0 + 58, 354, 184
            dr.rounded_rectangle([bx, by, bx + bw, by + bh], radius=8, fill=(34, 42, 58, 255), outline=(68, 82, 108, 255))
            dr.text((bx + 8, by + 5), slbl, fill=(236, 230, 212, 255), font=f_sm)
            dr.ellipse([bx + 18, by + 132, bx + 110, by + 150], fill=(24, 30, 44, 255))
            dr.ellipse([bx + 122, by + 128, bx + 230, by + 154], fill=(46, 34, 52, 255), outline=(224, 96, 118, 170))
            img.alpha_composite(guard_cast[cast_k].resize((128, 128), Image.Resampling.NEAREST), (bx + 2, by + 48))
            vdisp = p["_frames"][skey][peak_i]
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
                thumb = mf.resize((46, 46), Image.Resampling.LANCZOS)
                img.alpha_composite(thumb, (mx + 20, my + 2))
                dr.text((mx + 3, my + 3), f"F{mfi}", fill=(*acc, 255) if mfi == peak_i else (168, 184, 206, 255), font=f_sm)

    out_p = OUT_ROOT / "Preview-Guardian-VFX-Hybrid24-Compare.png"
    img.convert("RGB").save(out_p)
    print("Saved hybrid comparison board:", out_p)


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
    dr.text((16, 14), "ASTELLA · 01 수호기사 [시안 2×4 하이브리드 · 십자 여명 폭발] 24F @ 24fps 전개 스트립 (F0→F22)", fill=(255, 224, 128, 255), font=f_hdr)

    for idx, p in enumerate(built):
        x0, y0 = 14, 58 + idx * (rh + 10)
        acc = p["accent"]
        dr.rounded_rectangle([x0, y0, W - 14, y0 + rh], radius=10, fill=(24, 30, 44, 255), outline=(74, 88, 118, 255))
        dr.text((x0 + 12, y0 + 7), f"{p['num']} · {p['ko']}  [{p['ratio']}]  ({p['tag']})", fill=(*acc, 255), font=f_name)
        for pi, fi in enumerate(picks):
            im = p["_frames"]["impact"][fi]
            bx, by = x0 + 10 + pi * 99, y0 + 32
            dr.rounded_rectangle([bx, by, bx + 94, by + 98], radius=5, fill=(36, 44, 60, 255), outline=(*acc, 210) if fi == 4 else (66, 78, 102, 255))
            disp = im.resize((90, 90), Image.Resampling.LANCZOS)
            img.alpha_composite(disp, (bx + 2, by + 2))
            dr.text((bx + 4, by + 84), f"F{fi} ★" if fi == 4 else f"F{fi}", fill=(*acc, 255) if fi == 4 else (182, 198, 220, 255), font=f_sm)

    out_p = OUT_ROOT / "Preview-Guardian-VFX-Hybrid24-Strips.png"
    img.convert("RGB").save(out_p)
    print("Saved hybrid strip sheet:", out_p)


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
            "id": p["id"], "num": p["num"], "ko": p["ko"], "en": p["en"], "ratio": p["ratio"],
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
<title>ASTELLA · 01 수호기사 [시안 2 × 시안 4] 하이브리드 4종 라이브 비교 (24F @ 24fps)</title>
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
    padding:8px 10px; cursor:pointer; font-family:inherit; }}
  .pbtn:hover {{ background:#2c3957; }}
  .pbtn.active {{ border-width:2px; background:#2d3650; }}
  .pbtn .pt {{ font-size:13px; font-weight:700; display:flex; justify-content:space-between; align-items:center; }}
  .pbtn .pr {{ font-size:10.5px; opacity:0.85; font-weight:600; }}
  .pbtn .ps {{ font-size:10.5px; color:#9eb4d2; margin-top:2px; }}
  .row {{ display:flex; flex-wrap:wrap; gap:5px; align-items:center; }}
  button.sm {{ background:#25314b; color:#e6eef8; border:1px solid #41547c; border-radius:6px;
    padding:5px 8px; font-size:11px; cursor:pointer; font-family:inherit; }}
  button.sm:hover {{ background:#324264; }}
  button.sm.active {{ background:#f2c456; color:#151220; border-color:#fff2b8; font-weight:700; }}
  h2 {{ margin:18px 0 10px; font-size:15.5px; color:#ffd778; border-bottom:1px solid #2d3852; padding-bottom:5px; }}
  .all4 {{ display:grid; grid-template-columns:repeat(1,1fr); gap:10px; }}
  .card {{ background:#192030; border:1px solid #303d5a; border-radius:10px; padding:10px 12px; }}
  .chd {{ display:flex; align-items:center; gap:8px; margin-bottom:6px; }}
  .badge {{ font-weight:800; font-size:11.5px; color:#151220; padding:2px 8px; border-radius:5px; }}
  .rbadge {{ font-size:11px; background:#273452; color:#cbe2ff; padding:2px 7px; border-radius:5px; border:1px solid #435784; }}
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
  <h1>ASTELLA · 01 수호기사 [시안 2 × 시안 4] 하이브리드 4종 (24F @ 24fps)</h1>
  <div class="sub">
    <b>고딕 스테인드글라스(시안 2)</b>의 장미창·유리 파편 정체성과 <b>HD-2D 볼류메트릭(시안 4)</b>의 빛줄기·렌즈플레어·보케를 4가지 비율로 융합!<br/>
    키보드 <b>1~4</b> 시안 전환 · <b>A</b> 십자 여명 폭발 · <b>S</b> 여명의 성채(무이음 루프) · <b>D</b> 천상 빛기둥 · 보스 드래그 가능!
  </div>

  <div class="panel">
    <div class="top-wrap">
      <canvas id="stage" width="460" height="290" style="width:460px;height:290px;"></canvas>
      <div class="ctrl">
        <div id="pList" style="display:flex;flex-direction:column;gap:6px;"></div>
        <div class="row" style="margin-top:4px;">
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

  <h2>하이브리드 4종 동시 24fps 라이브 비교 (클릭 시 상단 아레나에서 확대 시전)</h2>
  <div class="all4" id="all4"></div>

<script>
const PROPOSALS = {json.dumps(payload, ensure_ascii=False)};
const G_IDLE = {json.dumps(idle_fr)};
const G_CASTS = {json.dumps(g_casts)};

const imgCache = {{ gIdle: [], gCast: {{}}, vfx: {{}} }};
imgCache.gIdle = G_IDLE.map(u => {{ const i = new Image(); i.src = u; return i; }});
for (const k of ["impact","glyph","pillar"]) imgCache.gCast[k] = G_CASTS[k].map(u => {{ const i = new Image(); i.src = u; return i; }});
for (const p of PROPOSALS) {{
  imgCache.vfx[p.id] = {{}};
  for (const k of ["impact","glyph","pillar"]) {{
    const i = new Image(); i.src = p.sheets[k]; imgCache.vfx[p.id][k] = i;
  }}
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
  b.innerHTML = `<div class="pt" style="color:${{p.accent}}"><span>${{p.num}} · ${{p.ko}}</span><span class="pr">${{p.ratio}}</span></div><div class="ps">${{p.tag}}</div>`;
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

const all4 = document.getElementById("all4");
const miniCtxs = [];
const SK_LABELS = [["impact","① 십자 여명 폭발 (24F)"],["glyph","② 여명의 성채 (24F 무이음)"],["pillar","③ 천상 빛기둥 (24F)"]];
PROPOSALS.forEach((p, idx) => {{
  const card = document.createElement("div"); card.className = "card";
  card.innerHTML = `<div class="chd"><span class="badge" style="background:${{p.accent}}">${{p.num}}</span><span class="ct">${{p.ko}}</span><span class="rbadge">${{p.ratio}}</span><span class="ctag">${{p.tag}}</span></div>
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
  all4.appendChild(card);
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
  ctx.imageSmoothingEnabled = true;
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
  stCtx.fillText(`${{p.num}} · ${{p.ko}} (${{p.ratio}} · ${{playFps}}fps)`, 12, 20);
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
  if (["1","2","3","4"].includes(k)) selectProposal(parseInt(k) - 1);
  else if (k === "a") selectProposal(curP, "impact");
  else if (k === "s") selectProposal(curP, "glyph");
  else if (k === "d") selectProposal(curP, "pillar");
}});
</script>
</body>
</html>"""
    (OUT_ROOT / "index.html").write_text(html, encoding="utf-8")
    print("Saved 4-way hybrid interactive comparator:", OUT_ROOT / "index.html")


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
    manifest = {"character": "01_guardian", "hybridSource": ["02_gothic_stained_glass", "04_hd2d_ethereal"], "frameCount": N_FRAMES, "fps": FPS_DEFAULT, "proposals": []}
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
            "id": p["id"], "num": p["num"], "ko": p["ko"], "en": p["en"], "ratio": p["ratio"],
            "res": p["res"], "pivot": list(p["pivot"]), "frameCount": N_FRAMES, "fps": p["fps"],
            "seamlessLoopSkills": ["glyph"], "tag": p["tag"], "desc": p["desc"],
        })
        print(f"  Built {p['num']} ({p['id']}, {p['ratio']}, {p['res']}x{p['res']} x 3 skills x {N_FRAMES}F @ {int(p['fps'])}fps)")

    (OUT_ROOT / "proposals_manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    build_compare_png(built, guard_cast)
    build_strips_png(built)
    build_interactive_html(built)
    print(f"ALL 4 HYBRID (2x4) {N_FRAMES}F @ {int(FPS_DEFAULT)}fps GUARDIAN VFX PROPOSALS BUILT SUCCESSFULLY!")


if __name__ == "__main__":
    main()
