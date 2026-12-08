"""
Build 5 Pure Pixel-Art (96x96 · 1:1 Integer Texel · ZERO Blur · 24F @ 24fps)
Stained-Glass Cathedral Variations based on Proposal 2 (`02_gothic_stained_glass`)
for 01_guardian (수호기사 · 이지스 팔라딘)!

All 5 variations keep razor-sharp nearest-neighbor pixel art matching the 24px Sephiria character:
  1. 01_royal_sapphire_dawn   — 왕립 사파이어·여명 정통판 (원형 강화 · 네이비/사파이어/골드)
  2. 02_cathedral_tricolor    — 대성당 루비·사파이어·골드 3색 모자이크 (실제 성당 3원색 + 굵은 납선)
  3. 03_prismatic_dither      — 프리스매틱 베이어 디더 성광 (2x2 픽셀 디더링 투과광 + 발광 납선)
  4. 04_obsidian_gothic       — 흑요석·고딕 성유물 다크 판타지 (2px 흑요석 납선 + 첨두 아치 + 고대비)
  5. 05_celestial_kaleidoscope— 천상 만화경 이중 역회전 장미창 (외곽/내부 반대 회전 기하학 도트)

Each variation covers 3 benchmark skills (24F @ 24fps each = 360 frames total):
  - impact (십자 여명 폭발, 24F @ 24fps, zero empty F0)
  - glyph  (여명의 성채, mathematically seamless 24F @ 24fps infinite loop)
  - pillar (첫 번째 아침 빛기둥, 24F @ 24fps, zero empty F0)

Outputs to:
  Character-Production/Playable12-Sephiria-Tiny/01_guardian/VFX-StainedGlass5/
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
OUT_ROOT = GUARD_ROOT / "VFX-StainedGlass5"

N_FRAMES = 24
FPS_DEFAULT = 24.0
S96 = 96
PIVOT_96 = (48, 70)

# Pure Pixel-Art Palettes (Crisp hue-shifted ramps)
INK      = (18, 12, 32, 255)
OBSIDIAN = (14, 12, 24, 255)
PLUM_D   = (46, 22, 68, 255)
PLUM     = (86, 42, 128, 255)
VIOLET   = (156, 98, 238, 255)
LAVENDER = (214, 178, 255, 255)

RUBY_D   = (112, 22, 46, 255)
RUBY     = (204, 46, 78, 255)
RUBY_L   = (252, 118, 138, 255)

AMBER    = (244, 134, 42, 255)
GOLD_D   = (168, 108, 30, 255)
GOLD     = (252, 202, 68, 255)
LEMON    = (255, 240, 146, 255)
CREAM    = (255, 252, 224, 255)
WHITE    = (255, 255, 255, 255)

NAVY_D   = (20, 30, 68, 255)
NAVY     = (42, 68, 142, 255)
SAPPH    = (72, 162, 252, 255)
CYAN     = (146, 232, 255, 255)
CYAN_W   = (232, 254, 255, 255)

YY96, XX96 = np.mgrid[0:S96, 0:S96].astype(np.float32)
# 2x2 Bayer ordered-dither threshold matrix in [0.125 .. 0.875] for crisp retro translucency!
BAYER2 = np.array([[0.125, 0.625], [0.875, 0.375]], dtype=np.float32)
BAYER_GRID = np.tile(BAYER2, (S96 // 2, S96 // 2))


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
# Pure Crisp Pixel-Art Primitives (96x96, ZERO Blur)
# ==============================================================================

def new_buf() -> np.ndarray:
    return np.zeros((S96, S96, 4), dtype=np.uint8)


def put(buf: np.ndarray, x: int, y: int, col: tuple[int, int, int, int]):
    if 0 <= x < S96 and 0 <= y < S96:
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


def add_outline(buf: np.ndarray, col=INK, alpha_thresh: int = 36, thick: int = 1) -> np.ndarray:
    out = buf.copy()
    for _ in range(thick):
        fg = out[:, :, 3] > alpha_thresh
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
    x0, x1 = max(0, int(cx - r - 1)), min(S96, int(cx + r + 2))
    y0, y1 = max(0, int(cy - r - 1)), min(S96, int(cy + r + 2))
    if x0 >= x1 or y0 >= y1:
        return
    yy, xx = np.mgrid[y0:y1, x0:x1]
    mask = (xx - cx) ** 2 + (yy - cy) ** 2 <= r * r
    if col[3] == 255:
        buf[y0:y1, x0:x1][mask] = col
    else:
        for y, x in zip(yy[mask], xx[mask]):
            put(buf, int(x), int(y), col)


def draw_pixel_sparkle(buf: np.ndarray, cx: float, cy: float, arm: int, col_core, col_tip, alpha_mul: float = 1.0):
    """Crisp 4-point pixel star glint (100% pure pixel art!)."""
    if arm < 1 or alpha_mul <= 0.06:
        return
    ix, iy = int(round(cx)), int(round(cy))
    put(buf, ix, iy, with_alpha(col_core, alpha_mul))
    for k in range(1, arm + 1):
        c = col_core if k == 1 and arm >= 3 else col_tip
        a = alpha_mul * (1.0 - (k - 1) / (arm + 1))
        put(buf, ix + k, iy, with_alpha(c, a))
        put(buf, ix - k, iy, with_alpha(c, a))
        put(buf, ix, iy + k, with_alpha(c, a))
        put(buf, ix, iy - k, with_alpha(c, a))


def draw_tapered_flare(buf: np.ndarray, cx: float, cy: float, ang_deg: float, length: float, base_w: float, ramp: list, alpha_mul: float = 1.0):
    if length < 1.0 or base_w < 0.2 or alpha_mul <= 0.03:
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


def draw_ring_px(buf: np.ndarray, cx: float, cy: float, rx: float, ry: float, thick: float, ramp: list, phase: float = 0.0, gaps: int = 0, alpha_mul: float = 1.0):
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
            idx = min(n_r - 1, max(0, int(ad * 0.90 * n_r)))
            put(buf, px, py, with_alpha(ramp[idx], alpha_mul))


def draw_pixel_shard(buf: np.ndarray, cx: float, cy: float, ang_deg: float, rx: float, ry: float, c_hi, c_mid, c_sh, outline_col=NAVY_D, alpha_mul: float = 1.0):
    if rx < 0.7 or ry < 0.7 or alpha_mul <= 0.05:
        return
    a = math.radians(ang_deg)
    ca, sa = math.cos(a), math.sin(a)
    rad = int(max(rx, ry)) + 2
    x0, x1 = max(0, int(cx) - rad), min(S96 - 1, int(cx) + rad)
    y0, y1 = max(0, int(cy) - rad), min(S96 - 1, int(cy) + rad)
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
        if 0 <= gy < S96:
            for lx in range(w_loc):
                if tmp[ly, lx, 3] > 0:
                    gx = x0 - 1 + lx
                    if 0 <= gx < S96:
                        put(buf, gx, gy, tuple(int(v) for v in tmp[ly, lx]))


def draw_dither_disc(buf: np.ndarray, cx: float, cy: float, rx: float, ry: float, col_rgb: tuple[int, int, int], density: float = 0.65, alpha: int = 220):
    """Crisp 2x2 Bayer ordered-dither light pool — 100% pure pixel art glow with ZERO blur!"""
    if rx < 2.0 or ry < 1.0 or density <= 0.04:
        return
    x0, x1 = max(0, int(cx - rx - 1)), min(S96, int(cx + rx + 2))
    y0, y1 = max(0, int(cy - ry - 1)), min(S96, int(cy + ry + 2))
    if x0 >= x1 or y0 >= y1:
        return
    d = np.hypot((XX96[y0:y1, x0:x1] - cx) / max(rx, 0.5), (YY96[y0:y1, x0:x1] - cy) / max(ry, 0.5))
    fall = np.clip(1.0 - d, 0.0, 1.0) * density
    mask = fall > BAYER_GRID[y0:y1, x0:x1]
    if np.any(mask):
        sub = buf[y0:y1, x0:x1]
        yy, xx = np.nonzero(mask)
        c = (col_rgb[0], col_rgb[1], col_rgb[2], alpha)
        for y, x in zip(yy, xx):
            put(buf, x0 + int(x), y0 + int(y), c)


def draw_stained_rose_px(
    buf: np.ndarray, cx: int, cy: int, rx: float, ry: float, rot: float = 0.0,
    filled: bool = True, alpha_mul: float = 1.0,
    core_col=(255, 240, 146, 185),
    mid_cols=((72, 162, 252, 175), (42, 68, 142, 200)),
    outer_col=(20, 30, 68, 215),
    ring_out_ramp=None, ring_mid_ramp=None, ring_in_ramp=None,
    mullion_col=GOLD, lead_outer=None,
    jewel_cols=(CYAN_W, LEMON),
    n_sectors: int = 8,
    dither_panes: bool = False,
    specular_diag: bool = False,
    pointed_arch: bool = False,
):
    """Versatile pure pixel-art Gothic Cathedral Rose-Window renderer supporting all 5 stained-glass variations!"""
    if rx < 2.0 or ry < 1.0 or alpha_mul <= 0.03:
        return
    ring_out_ramp = ring_out_ramp or [WHITE, LEMON, GOLD]
    ring_mid_ramp = ring_mid_ramp or [LEMON, GOLD]
    ring_in_ramp  = ring_in_ramp  or [WHITE, CYAN]

    if filled:
        x0, x1 = max(0, int(cx - rx - 1)), min(S96, int(cx + rx + 2))
        y0, y1 = max(0, int(cy - ry - 1)), min(S96, int(cy + ry + 2))
        nx = (XX96[y0:y1, x0:x1] - cx) / max(rx, 0.5)
        ny = (YY96[y0:y1, x0:x1] - cy) / max(ry, 0.5)
        d = np.hypot(nx, ny)
        ang = np.arctan2(ny, nx) - rot
        # Optional gothic pointed petal scallop outer contour!
        rad_lim = 0.96 - (0.07 * np.abs(np.sin(4.0 * ang)) if pointed_arch else 0.0)
        inside = d <= rad_lim
        if dither_panes:
            # Ordered Bayer pixel dithering for translucent luminous glass panes!
            inside = inside & ((0.82 * alpha_mul) > BAYER_GRID[y0:y1, x0:x1])
        if np.any(inside):
            sector = (np.floor(((ang + math.pi) / (2.0 * math.pi)) * n_sectors).astype(np.int32)) % n_sectors
            tmp = np.zeros((y1 - y0, x1 - x0, 4), dtype=np.uint8)
            m_core = inside & (d < 0.36)
            tmp[m_core] = with_alpha(core_col, alpha_mul)
            n_mc = len(mid_cols)
            for si in range(n_mc):
                mm = inside & (d >= 0.36) & (d < 0.72) & ((sector % n_mc) == si)
                tmp[mm] = with_alpha(mid_cols[si], alpha_mul)
            m_out = inside & (d >= 0.72)
            tmp[m_out] = with_alpha(outer_col, alpha_mul)
            # Crisp 1px diagonal glass specular reflection stripe (V1/V2/V4!)
            if specular_diag:
                spec = inside & (np.abs((nx - ny) - 0.15) < 0.09)
                tmp[spec] = with_alpha(WHITE, 0.65 * alpha_mul)
            # Alpha-over onto buf
            sub = buf[y0:y1, x0:x1]
            sa = tmp[:, :, 3:4].astype(np.float32) / 255.0
            da = sub[:, :, 3:4].astype(np.float32) / 255.0
            oa = sa + da * (1.0 - sa)
            safe_oa = np.where(oa > 1e-5, oa, 1.0)
            sub[:, :, :3] = np.clip((tmp[:, :, :3].astype(np.float32) * sa + sub[:, :, :3].astype(np.float32) * da * (1.0 - sa)) / safe_oa, 0, 255).astype(np.uint8)
            sub[:, :, 3:4] = np.clip(oa * 255.0, 0, 255).astype(np.uint8)

    if lead_outer is not None:
        draw_ring_px(buf, cx, cy, rx + 1.3, ry + 1.0, 2.0, [lead_outer], gaps=0, alpha_mul=alpha_mul)
    draw_ring_px(buf, cx, cy, rx, ry, 2.3, ring_out_ramp, gaps=0, alpha_mul=alpha_mul)
    draw_ring_px(buf, cx, cy, rx * 0.70, ry * 0.70, 1.5, ring_mid_ramp, gaps=0, alpha_mul=alpha_mul)
    draw_ring_px(buf, cx, cy, rx * 0.36, ry * 0.36, 1.4, ring_in_ramp, gaps=0, alpha_mul=alpha_mul)

    for i in range(n_sectors):
        a = rot + i * (2.0 * math.pi / n_sectors)
        x1 = cx + rx * 0.96 * math.cos(a)
        y1 = cy + ry * 0.96 * math.sin(a)
        steps = max(8, int(rx))
        for k in range(steps + 1):
            tk = k / steps
            col = WHITE if (tk < 0.30 and lead_outer is None) else mullion_col
            put(buf, int(round(cx + (x1 - cx) * tk)), int(round(cy + (y1 - cy) * tk)), with_alpha(col, alpha_mul))
            if lead_outer is not None and tk > 0.32 and (k % 2 == 0):
                # Subtle dark lead shadow next to golden mullion
                put(buf, int(round(cx + (x1 - cx) * tk)) + 1, int(round(cy + (y1 - cy) * tk)), with_alpha(lead_outer, alpha_mul * 0.8))
        ja = a + math.pi / n_sectors
        jx, jy = cx + rx * 0.84 * math.cos(ja), cy + ry * 0.84 * math.sin(ja)
        draw_disc(buf, jx, jy, 1.5, with_alpha(jewel_cols[i % len(jewel_cols)], alpha_mul))


# ==============================================================================
# VARIATION 1: 01_royal_sapphire_dawn (왕립 사파이어·여명 정통판 · 원형 강화)
# ==============================================================================

def v1_impact() -> list[Image.Image]:
    cx, cy = 48.0, 50.0
    fs = []
    for fi in range(N_FRAMES):
        t = fi / (N_FRAMES - 1)
        b = new_buf()
        if t < 0.88:
            gu = ease_out_cubic(remap(t, 0.04, 0.86))
            ga = 1.0 - ease_in_quad(remap(t, 0.44, 0.88))
            draw_stained_rose_px(b, int(cx), 70, lerp(12.0, 39.0, gu), lerp(4.5, 14.0, gu), rot=t * 1.4, filled=(t < 0.36), alpha_mul=ga, lead_outer=NAVY_D, specular_diag=True)
        if t < 0.38:
            ru = ease_out_quad(remap(t, 0.0, 0.22))
            ra = 1.0 - ease_in_quad(remap(t, 0.22, 0.38))
            draw_stained_rose_px(b, int(cx), int(cy), lerp(9.0, 25.0, ru), lerp(9.0, 25.0, ru), rot=t * 1.8, filled=(t < 0.30), alpha_mul=ra, lead_outer=NAVY_D, specular_diag=True)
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
        if t >= 0.15:
            su = ease_out_cubic(remap(t, 0.15, 0.98))
            fa = 1.0 - ease_in_quad(remap(t, 0.66, 0.98))
            for idx in range(12):
                base_a = idx * 30.0 + 15.0
                rad = 10.0 + (27.0 + (idx % 3) * 8.0) * su
                sx = cx + rad * math.cos(math.radians(base_a))
                sy = cy + rad * 0.85 * math.sin(math.radians(base_a)) - 7.0 * su + 9.0 * (su ** 2.2)
                spin = base_a + (1 if idx % 2 == 0 else -1) * (165.0 * su)
                sz = lerp(5.5, 2.0, su)
                if idx % 3 == 0:
                    draw_pixel_shard(b, sx, sy, spin, sz, sz * 0.56, WHITE, CYAN, SAPPH, NAVY_D, alpha_mul=fa)
                elif idx % 3 == 1:
                    draw_pixel_shard(b, sx, sy, spin, sz * 0.95, sz * 0.56, WHITE, LEMON, GOLD, NAVY_D, alpha_mul=fa)
                else:
                    draw_pixel_shard(b, sx, sy, spin, sz * 0.88, sz * 0.55, WHITE, CREAM, NAVY, INK, alpha_mul=fa)
                if idx % 4 == 0 and t < 0.78:
                    draw_pixel_sparkle(b, sx, sy, 2, WHITE, CYAN_W, alpha_mul=fa)
        fs.append(Image.fromarray(b, "RGBA"))
    return fs


def v1_glyph() -> list[Image.Image]:
    cx, cy = PIVOT_96
    fs = []
    for fi in range(N_FRAMES):
        p = fi / N_FRAMES
        tau = 2.0 * math.pi * p
        b = new_buf()
        pulse = 1.0 + 0.03 * math.sin(tau)
        rx, ry = 36.0 * pulse, 14.0 * pulse
        draw_stained_rose_px(b, cx, cy, rx, ry, rot=p * (math.pi / 4.0), filled=True, lead_outer=NAVY_D, specular_diag=True)
        for idx in range(7):
            x = int(cx - 24 + idx * 8)
            sh = 0.65 + 0.35 * math.sin(tau + idx * 1.1)
            for y in range(cy - 24, cy - 2):
                put(b, x, y, (146, 232, 255, int(48 * sh * (1.0 - (cy - y) / 26.0))))
        for idx in range(8):
            u = (p + idx / 8.0) % 1.0
            env = math.sin(u * math.pi)
            a = tau * 0.5 + idx * (math.pi / 4.0)
            sx = cx + (rx - 4) * math.cos(a)
            sy = cy + (ry - 2) * math.sin(a) - 29.0 * u
            draw_pixel_shard(b, sx, sy, 90 + math.sin(tau + idx) * 18, 2.2, 3.8, WHITE, CYAN if idx % 2 == 0 else LEMON, SAPPH if idx % 2 == 0 else GOLD, NAVY_D, alpha_mul=env)
        fs.append(Image.fromarray(b, "RGBA"))
    return fs


def v1_pillar() -> list[Image.Image]:
    cx, cy = PIVOT_96
    fs = []
    for fi in range(N_FRAMES):
        t = fi / (N_FRAMES - 1)
        b = new_buf()
        inten = lerp(0.35, 1.0, ease_out_quad(remap(t, 0.0, 0.14))) * (1.0 - ease_in_quad(remap(t, 0.68, 0.98)))
        y_bot = int(round(lerp(18.0, cy + 1.0, ease_out_cubic(remap(t, 0.0, 0.18)))))
        portal_s = lerp(0.40, 1.0, ease_out_quad(remap(t, 0.0, 0.16))) * (1.0 - ease_in_quad(remap(t, 0.72, 0.96)))
        if portal_s > 0.05:
            draw_stained_rose_px(b, cx, 14, 24.0 * portal_s, 9.0 * portal_s, rot=t * 2.4, filled=True, alpha_mul=portal_s, lead_outer=NAVY_D)
        hw = int(round(lerp(3.0, 16.0, ease_out_cubic(remap(t, 0.04, 0.24))) * (1.0 - ease_in_quad(remap(t, 0.66, 0.96)))))
        if hw >= 1 and inten > 0.04:
            for y in range(14, min(S96, y_bot + 1)):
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
                            put(b, int(rx_c + dx), y, (146, 232, 255, int((160 if abs(dx) <= 1 else 80) * ray_a)))
        if t >= 0.08:
            gu = ease_out_cubic(remap(t, 0.08, 0.88))
            ga = 1.0 - ease_in_quad(remap(t, 0.72, 0.98))
            draw_stained_rose_px(b, cx, cy, lerp(14.0, 38.0, gu), lerp(5.0, 14.0, gu), rot=-t * 2.0, filled=(t < 0.64), alpha_mul=ga, lead_outer=NAVY_D, specular_diag=True)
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
# VARIATION 2: 02_cathedral_tricolor (대성당 루비·사파이어·황금 3색 모자이크)
# ==============================================================================

TRI_MID = ((204, 46, 78, 195), (72, 162, 252, 185), (252, 202, 68, 185), (42, 68, 142, 205))
TRI_JEWELS = (RUBY_L, CYAN_W, LEMON)


def v2_impact() -> list[Image.Image]:
    cx, cy = 48.0, 50.0
    fs = []
    for fi in range(N_FRAMES):
        t = fi / (N_FRAMES - 1)
        b = new_buf()
        if t < 0.88:
            gu = ease_out_cubic(remap(t, 0.04, 0.86))
            ga = 1.0 - ease_in_quad(remap(t, 0.44, 0.88))
            draw_stained_rose_px(b, int(cx), 70, lerp(12.0, 39.0, gu), lerp(4.5, 14.0, gu), rot=t * 1.4, filled=(t < 0.44), alpha_mul=ga,
                                 mid_cols=TRI_MID, outer_col=(36, 18, 48, 225), lead_outer=INK, jewel_cols=TRI_JEWELS, specular_diag=True)
        if t < 0.38:
            ru = ease_out_quad(remap(t, 0.0, 0.22))
            ra = 1.0 - ease_in_quad(remap(t, 0.22, 0.38))
            draw_stained_rose_px(b, int(cx), int(cy), lerp(10.0, 26.0, ru), lerp(10.0, 26.0, ru), rot=t * 1.8, filled=(t < 0.32), alpha_mul=ra,
                                 mid_cols=TRI_MID, outer_col=(36, 18, 48, 225), lead_outer=INK, jewel_cols=TRI_JEWELS, specular_diag=True)
        if t < 0.54:
            su = ease_out_quad(remap(t, 0.02, 0.18))
            sa = 1.0 - ease_in_quad(remap(t, 0.26, 0.54))
            for a, L, bw, ramp in [
                (-90, 42, 5.2, [WHITE, CREAM, LEMON, GOLD, RUBY_D]),
                (90,  25, 4.4, [WHITE, CREAM, LEMON, GOLD, RUBY_D]),
                (0,   38, 4.6, [WHITE, CYAN_W, CYAN, SAPPH, NAVY]),
                (180, 38, 4.6, [WHITE, RUBY_L, RUBY, RUBY_D, INK]),
            ]:
                draw_tapered_flare(b, cx, cy, a, L * su, bw * (0.4 + 0.6 * su), ramp, alpha_mul=sa)
            draw_disc(b, cx, cy, 6.4 * sa, with_alpha(WHITE, sa))
        if t >= 0.14:
            su = ease_out_cubic(remap(t, 0.14, 0.98))
            fa = 1.0 - ease_in_quad(remap(t, 0.66, 0.98))
            for idx in range(15):
                base_a = idx * 24.0 + 10.0
                rad = 10.0 + (27.0 + (idx % 3) * 8.0) * su
                sx = cx + rad * math.cos(math.radians(base_a))
                sy = cy + rad * 0.85 * math.sin(math.radians(base_a)) - 7.0 * su + 9.0 * (su ** 2.2)
                spin = base_a + (1 if idx % 2 == 0 else -1) * (175.0 * su)
                sz = lerp(5.4, 2.0, su)
                if idx % 3 == 0:
                    draw_pixel_shard(b, sx, sy, spin, sz, sz * 0.58, WHITE, RUBY_L, RUBY, INK, alpha_mul=fa)
                elif idx % 3 == 1:
                    draw_pixel_shard(b, sx, sy, spin, sz, sz * 0.58, WHITE, CYAN, SAPPH, INK, alpha_mul=fa)
                else:
                    draw_pixel_shard(b, sx, sy, spin, sz * 0.95, sz * 0.58, WHITE, LEMON, GOLD, INK, alpha_mul=fa)
        fs.append(Image.fromarray(b, "RGBA"))
    return fs


def v2_glyph() -> list[Image.Image]:
    cx, cy = PIVOT_96
    fs = []
    for fi in range(N_FRAMES):
        p = fi / N_FRAMES
        tau = 2.0 * math.pi * p
        b = new_buf()
        pulse = 1.0 + 0.03 * math.sin(tau)
        rx, ry = 36.0 * pulse, 14.0 * pulse
        # Exact pi/2 (4-fold) period because 4-color mosaic repeats every 4 sectors (pi/2) -> wait 8 sectors with 4 colors repeats every 4*pi/4 = pi!
        # Rotate by exact pi/2? Let's make 4 colors repeat twice around 8 sectors -> exact symmetry period is pi!
        # So p * math.pi rotates by half a full turn in 24F -> 100% seamless F23->F0!
        draw_stained_rose_px(b, cx, cy, rx, ry, rot=p * math.pi, filled=True,
                             mid_cols=TRI_MID, outer_col=(36, 18, 48, 225), lead_outer=INK, jewel_cols=TRI_JEWELS, specular_diag=True)
        for idx in range(6):
            x = int(cx - 25 + idx * 10)
            sh = 0.65 + 0.35 * math.sin(tau + idx * 1.05)
            col3 = [(252, 118, 138), (255, 240, 146), (146, 232, 255)][idx % 3]
            for y in range(cy - 24, cy - 2):
                put(b, x, y, (col3[0], col3[1], col3[2], int(54 * sh * (1.0 - (cy - y) / 26.0))))
        for idx in range(9):
            u = (p + idx / 9.0) % 1.0
            env = math.sin(u * math.pi)
            a = tau * 0.5 + idx * (2.0 * math.pi / 9.0)
            sx = cx + (rx - 4) * math.cos(a)
            sy = cy + (ry - 2) * math.sin(a) - 30.0 * u
            if idx % 3 == 0:
                draw_pixel_shard(b, sx, sy, 90, 2.2, 3.8, WHITE, RUBY_L, RUBY, INK, alpha_mul=env)
            elif idx % 3 == 1:
                draw_pixel_shard(b, sx, sy, 90, 2.2, 3.8, WHITE, CYAN, SAPPH, INK, alpha_mul=env)
            else:
                draw_pixel_shard(b, sx, sy, 90, 2.2, 3.8, WHITE, LEMON, GOLD, INK, alpha_mul=env)
        fs.append(Image.fromarray(b, "RGBA"))
    return fs


def v2_pillar() -> list[Image.Image]:
    cx, cy = PIVOT_96
    fs = []
    for fi in range(N_FRAMES):
        t = fi / (N_FRAMES - 1)
        b = new_buf()
        inten = lerp(0.35, 1.0, ease_out_quad(remap(t, 0.0, 0.14))) * (1.0 - ease_in_quad(remap(t, 0.68, 0.98)))
        y_bot = int(round(lerp(18.0, cy + 1.0, ease_out_cubic(remap(t, 0.0, 0.18)))))
        portal_s = lerp(0.40, 1.0, ease_out_quad(remap(t, 0.0, 0.16))) * (1.0 - ease_in_quad(remap(t, 0.72, 0.96)))
        if portal_s > 0.05:
            draw_stained_rose_px(b, cx, 14, 25.0 * portal_s, 9.0 * portal_s, rot=t * 2.4, filled=True, alpha_mul=portal_s,
                                 mid_cols=TRI_MID, outer_col=(36, 18, 48, 225), lead_outer=INK, jewel_cols=TRI_JEWELS)
        hw = int(round(lerp(3.0, 15.0, ease_out_cubic(remap(t, 0.04, 0.24))) * (1.0 - ease_in_quad(remap(t, 0.66, 0.96)))))
        if hw >= 1 and inten > 0.04:
            for y in range(14, min(S96, y_bot + 1)):
                for dx in range(-hw, hw + 1):
                    ad = abs(dx) / max(hw, 1)
                    col = WHITE if ad < 0.28 else (CREAM if ad < 0.56 else (LEMON if ad < 0.78 else GOLD))
                    put(b, cx + dx, y, (col[0], col[1], col[2], int(235 * inten)))
            # Cathedral Tri-Color Stained-Glass Rays: Ruby left shaft + Sapphire right shaft!
            ray_a = clamp01(remap(t, 0.12, 0.26)) * (1.0 - ease_in_quad(remap(t, 0.58, 0.88)))
            if ray_a > 0.05:
                for side, rcol in [(-1, (252, 92, 118)), (1, (124, 222, 255))]:
                    for y in range(15, min(S96, y_bot)):
                        tk = (y - 15) / max(cy - 15, 1)
                        rx_c = cx + side * (8.0 + tk * 15.0)
                        for dx in range(-3, 4):
                            put(b, int(rx_c + dx), y, (rcol[0], rcol[1], rcol[2], int((175 if abs(dx) <= 1 else 92) * ray_a)))
        if t >= 0.08:
            gu = ease_out_cubic(remap(t, 0.08, 0.88))
            ga = 1.0 - ease_in_quad(remap(t, 0.72, 0.98))
            draw_stained_rose_px(b, cx, cy, lerp(14.0, 38.0, gu), lerp(5.0, 14.0, gu), rot=-t * 2.0, filled=(t < 0.68), alpha_mul=ga,
                                 mid_cols=TRI_MID, outer_col=(36, 18, 48, 225), lead_outer=INK, jewel_cols=TRI_JEWELS, specular_diag=True)
            for idx in range(12):
                u = remap(t, 0.08 + idx * 0.022, 0.98)
                if 0.0 < u < 1.0:
                    a = idx * 0.52 + u * 5.2
                    sx = cx + (12.0 + 22.0 * u) * math.cos(a)
                    sy = cy - 4.0 - 52.0 * u
                    if idx % 3 == 0:
                        draw_pixel_shard(b, sx, sy, math.degrees(a), 3.2, 2.0, WHITE, RUBY_L, RUBY, INK, alpha_mul=math.sin(u * math.pi))
                    elif idx % 3 == 1:
                        draw_pixel_shard(b, sx, sy, math.degrees(a), 3.2, 2.0, WHITE, CYAN, SAPPH, INK, alpha_mul=math.sin(u * math.pi))
                    else:
                        draw_pixel_shard(b, sx, sy, math.degrees(a), 3.2, 2.0, WHITE, LEMON, GOLD, INK, alpha_mul=math.sin(u * math.pi))
        fs.append(Image.fromarray(b, "RGBA"))
    return fs


# ==============================================================================
# VARIATION 3: 03_prismatic_dither (프리스매틱 베이어 디더 성광 · 100% 도트 투과광!)
# ==============================================================================

PRISM_MID = ((146, 232, 255, 190), (214, 178, 255, 180), (255, 240, 146, 185), (124, 206, 255, 185))


def v3_impact() -> list[Image.Image]:
    cx, cy = 48.0, 50.0
    fs = []
    for fi in range(N_FRAMES):
        t = fi / (N_FRAMES - 1)
        u = ease_out_cubic(t)
        b = new_buf()
        e_in = lerp(0.45, 1.0, ease_out_quad(remap(t, 0.0, 0.14)))
        env = e_in * (1.0 - ease_in_quad(remap(t, 0.28, 0.96)))

        # Pure pixel Bayer-dithered prismatic light aura (ZERO blur!)
        draw_dither_disc(b, cx, cy, lerp(16.0, 40.0, u), lerp(16.0, 40.0, u), (146, 232, 255), density=0.68 * env, alpha=210)
        draw_dither_disc(b, cx, 70, lerp(16.0, 42.0, u), lerp(6.0, 15.0, u), (255, 224, 118), density=0.62 * env, alpha=210)

        # Dithered luminous stained-glass rose windows with glowing white-gold tracery!
        if t < 0.88:
            gu = ease_out_cubic(remap(t, 0.04, 0.86))
            ga = 1.0 - ease_in_quad(remap(t, 0.44, 0.88))
            draw_stained_rose_px(b, int(cx), 70, lerp(12.0, 39.0, gu), lerp(4.5, 14.0, gu), rot=t * 1.4, filled=True, alpha_mul=ga,
                                 core_col=(255, 255, 236, 200), mid_cols=PRISM_MID, outer_col=(96, 138, 235, 185),
                                 ring_out_ramp=[WHITE, CYAN_W, LEMON], ring_mid_ramp=[WHITE, LEMON, GOLD], ring_in_ramp=[WHITE, CYAN_W],
                                 mullion_col=CREAM, jewel_cols=(WHITE, CYAN_W, LAVENDER), dither_panes=True)
        if t < 0.42:
            ru = ease_out_quad(remap(t, 0.0, 0.24))
            ra = 1.0 - ease_in_quad(remap(t, 0.22, 0.42))
            draw_stained_rose_px(b, int(cx), int(cy), lerp(10.0, 26.0, ru), lerp(10.0, 26.0, ru), rot=t * 1.8, filled=True, alpha_mul=ra,
                                 core_col=(255, 255, 255, 220), mid_cols=PRISM_MID, outer_col=(112, 162, 248, 185),
                                 ring_out_ramp=[WHITE, CYAN_W, LEMON], mullion_col=WHITE, jewel_cols=(WHITE, LEMON, LAVENDER), dither_panes=True)

        # Crisp pixel anamorphic cross-flare (pure 1px-stepped pixel rays!)
        if t < 0.56:
            su = ease_out_quad(remap(t, 0.0, 0.18))
            sa = 1.0 - ease_in_quad(remap(t, 0.24, 0.56))
            for a, L, bw, ramp in [
                (0,   44, 4.4, [WHITE, CYAN_W, CYAN, LAVENDER]),
                (180, 44, 4.4, [WHITE, CYAN_W, CYAN, LAVENDER]),
                (-90, 44, 4.6, [WHITE, CREAM, LEMON, GOLD]),
                (90,  28, 3.8, [WHITE, CREAM, LEMON, GOLD]),
            ]:
                draw_tapered_flare(b, cx, cy, a, L * su, bw * (0.4 + 0.6 * su), ramp, alpha_mul=sa)
            draw_disc(b, cx, cy, 6.2 * sa, with_alpha(WHITE, sa))

        # Luminous pastel-prism glass shards + crisp pixel star glints (replacing blurry bokeh!)
        if t >= 0.12:
            su = ease_out_cubic(remap(t, 0.12, 0.98))
            fa = 1.0 - ease_in_quad(remap(t, 0.66, 0.98))
            for idx in range(14):
                base_a = idx * (360.0 / 14.0) + 12.0
                rad = 10.0 + (28.0 + (idx % 3) * 8.0) * su
                sx = cx + rad * math.cos(math.radians(base_a))
                sy = cy + rad * 0.82 * math.sin(math.radians(base_a)) - 10.0 * su + 6.0 * (su ** 2.0)
                spin = base_a + (1 if idx % 2 == 0 else -1) * (150.0 * su)
                sz = lerp(5.0, 2.0, su)
                if idx % 3 == 0:
                    draw_pixel_shard(b, sx, sy, spin, sz, sz * 0.52, WHITE, CYAN_W, CYAN, SAPPH, alpha_mul=fa)
                elif idx % 3 == 1:
                    draw_pixel_shard(b, sx, sy, spin, sz * 0.95, sz * 0.52, WHITE, CREAM, LEMON, GOLD, alpha_mul=fa)
                else:
                    draw_pixel_shard(b, sx, sy, spin, sz * 0.90, sz * 0.52, WHITE, LAVENDER, VIOLET, PLUM, alpha_mul=fa)
            for idx in range(12):
                a = idx * (2.0 * math.pi / 12.0) + 0.6 * u
                px = cx + (12.0 + 30.0 * u) * math.cos(a)
                py = cy + (10.0 + 24.0 * u) * math.sin(a) - 14.0 * u
                arm = 3 if ((fi + idx) % 4 < 2) else 1
                draw_pixel_sparkle(b, px, py, arm, WHITE, CYAN_W if idx % 2 == 0 else LEMON, alpha_mul=fa)
        fs.append(Image.fromarray(b, "RGBA"))
    return fs


def v3_glyph() -> list[Image.Image]:
    cx, cy = PIVOT_96
    fs = []
    for fi in range(N_FRAMES):
        p = fi / N_FRAMES
        tau = 2.0 * math.pi * p
        b = new_buf()
        pulse = 1.0 + 0.03 * math.sin(tau)
        rx, ry = 36.0 * pulse, 14.0 * pulse
        draw_dither_disc(b, cx, cy, rx + 5, ry + 3, (146, 232, 255), density=0.52, alpha=190)
        draw_stained_rose_px(b, cx, cy, rx, ry, rot=p * math.pi, filled=True,
                             core_col=(255, 255, 236, 200), mid_cols=PRISM_MID, outer_col=(96, 138, 235, 185),
                             ring_out_ramp=[WHITE, CYAN_W, LEMON], ring_mid_ramp=[WHITE, LEMON, GOLD], ring_in_ramp=[WHITE, CYAN_W],
                             mullion_col=CREAM, jewel_cols=(WHITE, CYAN_W, LAVENDER), dither_panes=True)
        # Pixel Bayer-dithered vertical prism curtain rising smoothly!
        for y in range(cy - 30, cy - 2):
            ty = 1.0 - (cy - y) / 30.0
            for x in range(cx - 28, cx + 29):
                tx = 1.0 - abs(x - cx) / 29.0
                dens = (tx * ty) * (0.55 + 0.15 * math.sin(tau + x * 0.22))
                if dens > BAYER_GRID[y, x]:
                    col = CYAN_W if ((x + fi) % 6 < 3) else LEMON
                    put(b, x, y, (col[0], col[1], col[2], 135))
        for idx in range(10):
            u = (p + idx / 10.0) % 1.0
            env = math.sin(u * math.pi)
            a = tau + idx * (2.0 * math.pi / 10.0)
            px = cx + (rx - 4) * math.cos(a)
            py = cy + (ry - 2) * math.sin(a) - 32.0 * u
            if idx % 2 == 0:
                draw_pixel_sparkle(b, px, py, 2 if env > 0.5 else 1, WHITE, CYAN_W if idx % 4 == 0 else LEMON, alpha_mul=env)
            else:
                draw_pixel_shard(b, px, py, 90, 2.0, 3.4, WHITE, LAVENDER if idx % 3 == 0 else CYAN_W, VIOLET if idx % 3 == 0 else CYAN, SAPPH, alpha_mul=env)
        fs.append(Image.fromarray(b, "RGBA"))
    return fs


def v3_pillar() -> list[Image.Image]:
    cx, cy = PIVOT_96
    fs = []
    for fi in range(N_FRAMES):
        t = fi / (N_FRAMES - 1)
        b = new_buf()
        inten = lerp(0.36, 1.0, ease_out_quad(remap(t, 0.0, 0.14))) * (1.0 - ease_in_quad(remap(t, 0.68, 0.98)))
        y_bot = int(round(lerp(18.0, cy + 1.0, ease_out_cubic(remap(t, 0.0, 0.18)))))
        portal_s = lerp(0.40, 1.0, ease_out_quad(remap(t, 0.0, 0.16))) * (1.0 - ease_in_quad(remap(t, 0.72, 0.96)))
        if portal_s > 0.05:
            draw_stained_rose_px(b, cx, 14, 24.0 * portal_s, 9.0 * portal_s, rot=t * 2.4, filled=True, alpha_mul=portal_s,
                                 mid_cols=PRISM_MID, outer_col=(96, 138, 235, 185), ring_out_ramp=[WHITE, CYAN_W, LEMON], mullion_col=WHITE, dither_panes=True)
        # Pixel Bayer-dithered prismatic light column (crisp retro volumetric look!)
        hw = int(round(lerp(4.0, 18.0, ease_out_cubic(remap(t, 0.04, 0.24))) * (1.0 - ease_in_quad(remap(t, 0.66, 0.96)))))
        if hw >= 1 and inten > 0.04:
            for y in range(14, min(S96, y_bot + 1)):
                for dx in range(-hw - 6, hw + 7):
                    ad = abs(dx) / max(hw, 1)
                    px = cx + dx
                    if 0 <= px < S96:
                        if ad < 0.72:
                            col = WHITE if ad < 0.28 else (CREAM if ad < 0.50 else LEMON)
                            put(b, px, y, (col[0], col[1], col[2], int(235 * inten)))
                        else:
                            # Bayer-dithered feathered prism edge!
                            fall = clamp01(1.0 - (ad - 0.72) / 0.65) * inten
                            if fall > BAYER_GRID[y, px]:
                                col = CYAN_W if (y + fi) % 4 < 2 else (LAVENDER if dx < 0 else GOLD)
                                put(b, px, y, (col[0], col[1], col[2], 210))
        if t >= 0.08:
            gu = ease_out_cubic(remap(t, 0.08, 0.88))
            ga = 1.0 - ease_in_quad(remap(t, 0.72, 0.98))
            draw_dither_disc(b, cx, cy, lerp(20.0, 44.0, gu), lerp(8.0, 16.0, gu), (255, 232, 146), density=0.58 * ga, alpha=205)
            draw_stained_rose_px(b, cx, cy, lerp(14.0, 38.0, gu), lerp(5.0, 14.0, gu), rot=-t * 2.0, filled=True, alpha_mul=ga,
                                 mid_cols=PRISM_MID, outer_col=(96, 138, 235, 185), ring_out_ramp=[WHITE, CYAN_W, LEMON], mullion_col=WHITE, dither_panes=True)
            for idx in range(14):
                u = remap(t, 0.06 + idx * 0.02, 0.98)
                if 0.0 < u < 1.0:
                    a = idx * 0.55 + u * 5.0
                    sx = cx + (12.0 + 23.0 * u) * math.cos(a)
                    sy = cy - 4.0 - 54.0 * u
                    draw_pixel_sparkle(b, sx, sy, 2 if idx % 2 == 0 else 1, WHITE, CYAN_W if idx % 3 == 0 else (LAVENDER if idx % 3 == 1 else LEMON), alpha_mul=math.sin(u * math.pi))
        fs.append(Image.fromarray(b, "RGBA"))
    return fs


# ==============================================================================
# VARIATION 4: 04_obsidian_gothic (흑요석·고딕 성유물 다크 판타지 · 고대비 타격감)
# ==============================================================================

OBS_MID = ((64, 34, 92, 230), (32, 48, 108, 230))


def v4_impact() -> list[Image.Image]:
    cx, cy = 48.0, 50.0
    fs = []
    for fi in range(N_FRAMES):
        t = fi / (N_FRAMES - 1)
        b = new_buf()
        if t < 0.88:
            gu = ease_out_cubic(remap(t, 0.04, 0.86))
            ga = 1.0 - ease_in_quad(remap(t, 0.44, 0.88))
            draw_stained_rose_px(b, int(cx), 70, lerp(13.0, 40.0, gu), lerp(5.0, 14.5, gu), rot=t * 1.4, filled=(t < 0.48), alpha_mul=ga,
                                 core_col=(252, 202, 68, 225), mid_cols=OBS_MID, outer_col=(18, 14, 34, 240),
                                 ring_out_ramp=[LEMON, GOLD, AMBER], ring_mid_ramp=[GOLD, AMBER], ring_in_ramp=[WHITE, GOLD],
                                 mullion_col=GOLD, lead_outer=OBSIDIAN, jewel_cols=(AMBER, LEMON), pointed_arch=True, specular_diag=True)
        if t < 0.36:
            ru = ease_out_quad(remap(t, 0.0, 0.20))
            ra = 1.0 - ease_in_quad(remap(t, 0.20, 0.36))
            draw_stained_rose_px(b, int(cx), int(cy), lerp(10.0, 26.0, ru), lerp(10.0, 26.0, ru), rot=t * 1.6, filled=(t < 0.30), alpha_mul=ra,
                                 core_col=(255, 240, 146, 235), mid_cols=OBS_MID, outer_col=(18, 14, 34, 245),
                                 ring_out_ramp=[WHITE, LEMON, GOLD, AMBER], mullion_col=GOLD, lead_outer=OBSIDIAN, jewel_cols=(AMBER, WHITE), pointed_arch=True)
        if t < 0.52:
            su = ease_out_quad(remap(t, 0.02, 0.16))
            sa = 1.0 - ease_in_quad(remap(t, 0.24, 0.52))
            for a, L, bw, ramp in [
                (-90, 44, 5.8, [WHITE, LEMON, GOLD, AMBER, OBSIDIAN]),
                (90,  26, 4.8, [WHITE, LEMON, GOLD, AMBER, OBSIDIAN]),
                (0,   40, 5.0, [WHITE, LEMON, GOLD, AMBER, PLUM_D]),
                (180, 40, 5.0, [WHITE, LEMON, GOLD, AMBER, PLUM_D]),
            ]:
                draw_tapered_flare(b, cx, cy, a, L * su, bw * (0.4 + 0.6 * su), ramp, alpha_mul=sa)
            draw_disc(b, cx, cy, 7.0 * sa, with_alpha(WHITE, sa))
        if t >= 0.14:
            su = ease_out_cubic(remap(t, 0.14, 0.98))
            fa = 1.0 - ease_in_quad(remap(t, 0.64, 0.98))
            for idx in range(12):
                base_a = idx * 30.0 + 15.0
                rad = 10.0 + (28.0 + (idx % 3) * 8.0) * su
                sx = cx + rad * math.cos(math.radians(base_a))
                sy = cy + rad * 0.85 * math.sin(math.radians(base_a)) - 6.0 * su + 10.0 * (su ** 2.2)
                spin = base_a + (1 if idx % 2 == 0 else -1) * (185.0 * su)
                sz = lerp(6.0, 2.2, su)
                if idx % 2 == 0:
                    draw_pixel_shard(b, sx, sy, spin, sz, sz * 0.56, WHITE, LEMON, AMBER, OBSIDIAN, alpha_mul=fa)
                else:
                    draw_pixel_shard(b, sx, sy, spin, sz * 0.94, sz * 0.58, LEMON, PLUM, NAVY_D, OBSIDIAN, alpha_mul=fa)
        # Signature heavy 1px obsidian ink outer rim for boss-fight punch!
        b = add_outline(b, with_alpha(OBSIDIAN, 1.0 - ease_in_quad(remap(t, 0.72, 0.98))), alpha_thresh=42)
        fs.append(Image.fromarray(b, "RGBA"))
    return fs


def v4_glyph() -> list[Image.Image]:
    cx, cy = PIVOT_96
    fs = []
    for fi in range(N_FRAMES):
        p = fi / N_FRAMES
        tau = 2.0 * math.pi * p
        b = new_buf()
        pulse = 1.0 + 0.028 * math.sin(tau)
        rx, ry = 36.0 * pulse, 14.0 * pulse
        draw_stained_rose_px(b, cx, cy, rx, ry, rot=p * (math.pi / 4.0), filled=True,
                             core_col=(252, 202, 68, 225), mid_cols=OBS_MID, outer_col=(18, 14, 34, 240),
                             ring_out_ramp=[LEMON, GOLD, AMBER], ring_mid_ramp=[GOLD, AMBER], ring_in_ramp=[WHITE, GOLD],
                             mullion_col=GOLD, lead_outer=OBSIDIAN, jewel_cols=(AMBER, LEMON), pointed_arch=True, specular_diag=True)
        for idx in range(8):
            u = (p + idx / 8.0) % 1.0
            env = math.sin(u * math.pi)
            a = tau * 0.5 + idx * (math.pi / 4.0)
            sx = cx + (rx - 4) * math.cos(a)
            sy = cy + (ry - 2) * math.sin(a) - 28.0 * u
            draw_pixel_shard(b, sx, sy, 90, 2.4, 4.2, WHITE if idx % 2 == 0 else LEMON, GOLD if idx % 2 == 0 else PLUM, AMBER if idx % 2 == 0 else NAVY_D, OBSIDIAN, alpha_mul=env)
        b = add_outline(b, OBSIDIAN, alpha_thresh=40)
        fs.append(Image.fromarray(b, "RGBA"))
    return fs


def v4_pillar() -> list[Image.Image]:
    cx, cy = PIVOT_96
    fs = []
    for fi in range(N_FRAMES):
        t = fi / (N_FRAMES - 1)
        b = new_buf()
        inten = lerp(0.36, 1.0, ease_out_quad(remap(t, 0.0, 0.14))) * (1.0 - ease_in_quad(remap(t, 0.68, 0.98)))
        y_bot = int(round(lerp(18.0, cy + 1.0, ease_out_cubic(remap(t, 0.0, 0.18)))))
        portal_s = lerp(0.40, 1.0, ease_out_quad(remap(t, 0.0, 0.16))) * (1.0 - ease_in_quad(remap(t, 0.72, 0.96)))
        if portal_s > 0.05:
            draw_stained_rose_px(b, cx, 14, 25.0 * portal_s, 9.0 * portal_s, rot=t * 2.4, filled=True, alpha_mul=portal_s,
                                 core_col=(252, 202, 68, 230), mid_cols=OBS_MID, outer_col=(18, 14, 34, 240),
                                 ring_out_ramp=[LEMON, GOLD, AMBER], mullion_col=GOLD, lead_outer=OBSIDIAN, pointed_arch=True)
        hw = int(round(lerp(3.5, 17.0, ease_out_cubic(remap(t, 0.04, 0.24))) * (1.0 - ease_in_quad(remap(t, 0.66, 0.96)))))
        if hw >= 1 and inten > 0.04:
            for y in range(14, min(S96, y_bot + 1)):
                for dx in range(-hw, hw + 1):
                    ad = abs(dx) / max(hw, 1)
                    # Gothic stained-glass lancet rib lines inside column!
                    rib = (abs(dx) == max(2, hw // 2)) and (y % 6 != 0)
                    col = GOLD_D if rib else (WHITE if ad < 0.25 else (LEMON if ad < 0.55 else (GOLD if ad < 0.80 else AMBER)))
                    put(b, cx + dx, y, (col[0], col[1], col[2], int(242 * inten)))
        if t >= 0.08:
            gu = ease_out_cubic(remap(t, 0.08, 0.88))
            ga = 1.0 - ease_in_quad(remap(t, 0.72, 0.98))
            draw_stained_rose_px(b, cx, cy, lerp(15.0, 39.0, gu), lerp(5.5, 14.5, gu), rot=-t * 2.0, filled=(t < 0.68), alpha_mul=ga,
                                 core_col=(252, 202, 68, 225), mid_cols=OBS_MID, outer_col=(18, 14, 34, 240),
                                 ring_out_ramp=[LEMON, GOLD, AMBER], mullion_col=GOLD, lead_outer=OBSIDIAN, pointed_arch=True)
            for idx in range(10):
                u = remap(t, 0.08 + idx * 0.025, 0.98)
                if 0.0 < u < 1.0:
                    a = idx * 0.63 + u * 5.2
                    sx = cx + (13.0 + 22.0 * u) * math.cos(a)
                    sy = cy - 4.0 - 52.0 * u
                    draw_pixel_shard(b, sx, sy, math.degrees(a), 3.4, 2.2, WHITE, LEMON if idx % 2 == 0 else PLUM, AMBER if idx % 2 == 0 else NAVY_D, OBSIDIAN, alpha_mul=math.sin(u * math.pi))
        b = add_outline(b, with_alpha(OBSIDIAN, inten), alpha_thresh=42)
        fs.append(Image.fromarray(b, "RGBA"))
    return fs


# ==============================================================================
# VARIATION 5: 05_celestial_kaleidoscope (천상 만화경 · 이중 역회전 장미창)
# ==============================================================================

KALEI_IN = ((146, 232, 255, 195), (156, 98, 238, 190))


def v5_impact() -> list[Image.Image]:
    cx, cy = 48.0, 50.0
    fs = []
    for fi in range(N_FRAMES):
        t = fi / (N_FRAMES - 1)
        b = new_buf()
        # Dual counter-rotating floor stained-glass kaleidoscope!
        if t < 0.88:
            gu = ease_out_cubic(remap(t, 0.04, 0.86))
            ga = 1.0 - ease_in_quad(remap(t, 0.44, 0.88))
            rx_g, ry_g = lerp(13.0, 40.0, gu), lerp(5.0, 14.5, gu)
            draw_stained_rose_px(b, int(cx), 70, rx_g, ry_g, rot=t * 1.6, filled=(t < 0.40), alpha_mul=ga, lead_outer=NAVY_D)
            draw_stained_rose_px(b, int(cx), 70, rx_g * 0.58, ry_g * 0.58, rot=-t * 2.4, filled=(t < 0.46), alpha_mul=ga,
                                 core_col=(232, 254, 255, 210), mid_cols=KALEI_IN, outer_col=(46, 22, 68, 195),
                                 ring_out_ramp=[WHITE, CYAN_W, CYAN], mullion_col=CYAN_W, jewel_cols=(WHITE, LAVENDER))
        # Dual counter-rotating central vertical kaleidoscope shatter!
        if t < 0.40:
            ru = ease_out_quad(remap(t, 0.0, 0.24))
            ra = 1.0 - ease_in_quad(remap(t, 0.22, 0.40))
            r_v = lerp(10.0, 27.0, ru)
            draw_stained_rose_px(b, int(cx), int(cy), r_v, r_v, rot=t * 2.2, filled=(t < 0.30), alpha_mul=ra, lead_outer=NAVY_D)
            draw_stained_rose_px(b, int(cx), int(cy), r_v * 0.60, r_v * 0.60, rot=-t * 3.2, filled=(t < 0.34), alpha_mul=ra,
                                 core_col=(255, 255, 255, 225), mid_cols=KALEI_IN, outer_col=(46, 22, 68, 200),
                                 ring_out_ramp=[WHITE, CYAN_W, LAVENDER], mullion_col=WHITE, jewel_cols=(LEMON, CYAN_W))
        # 8-point geometric star burst!
        if t < 0.56:
            su = ease_out_quad(remap(t, 0.02, 0.18))
            sa = 1.0 - ease_in_quad(remap(t, 0.26, 0.56))
            for idx in range(8):
                a = idx * 45.0 + t * 28.0
                is_card = (idx % 2 == 0)
                L = (40.0 if is_card else 26.0) * su
                bw = (4.6 if is_card else 2.8) * (0.4 + 0.6 * su)
                ramp = [WHITE, LEMON, GOLD, NAVY] if is_card else [WHITE, CYAN_W, LAVENDER, PLUM]
                draw_tapered_flare(b, cx, cy, a, L, bw, ramp, alpha_mul=sa)
            draw_disc(b, cx, cy, 6.2 * sa, with_alpha(WHITE, sa))
        # Counter-orbiting double ring of kaleidoscope crystal mirror shards!
        if t >= 0.14:
            su = ease_out_cubic(remap(t, 0.14, 0.98))
            fa = 1.0 - ease_in_quad(remap(t, 0.66, 0.98))
            for idx in range(16):
                ring_id = idx % 2
                dir_s = 1.0 if ring_id == 0 else -1.0
                base_a = idx * 22.5 + dir_s * (55.0 * su)
                rad = (12.0 if ring_id == 0 else 8.0) + (30.0 if ring_id == 0 else 20.0) * su
                sx = cx + rad * math.cos(math.radians(base_a))
                sy = cy + rad * 0.84 * math.sin(math.radians(base_a)) - 6.0 * su + 6.0 * (su ** 2.1)
                sz = lerp(5.2 if ring_id == 0 else 4.2, 2.0, su)
                if idx % 3 == 0:
                    draw_pixel_shard(b, sx, sy, base_a, sz, sz * 0.55, WHITE, CYAN_W, SAPPH, NAVY_D, alpha_mul=fa)
                elif idx % 3 == 1:
                    draw_pixel_shard(b, sx, sy, base_a, sz, sz * 0.55, WHITE, LEMON, GOLD, NAVY_D, alpha_mul=fa)
                else:
                    draw_pixel_shard(b, sx, sy, base_a, sz, sz * 0.55, WHITE, LAVENDER, VIOLET, PLUM_D, alpha_mul=fa)
                if idx % 4 == 0:
                    draw_pixel_sparkle(b, sx, sy, 2, WHITE, CYAN_W, alpha_mul=fa)
        fs.append(Image.fromarray(b, "RGBA"))
    return fs


def v5_glyph() -> list[Image.Image]:
    cx, cy = PIVOT_96
    fs = []
    for fi in range(N_FRAMES):
        p = fi / N_FRAMES
        tau = 2.0 * math.pi * p
        b = new_buf()
        pulse = 1.0 + 0.03 * math.sin(tau)
        rx, ry = 37.0 * pulse, 14.0 * pulse
        # Exact +pi/4 outer rotation & -pi/4 inner counter-rotation -> 100% seamless 24F loop!
        draw_stained_rose_px(b, cx, cy, rx, ry, rot=p * (math.pi / 4.0), filled=True, lead_outer=NAVY_D)
        draw_stained_rose_px(b, cx, cy, rx * 0.58, ry * 0.58, rot=-p * (math.pi / 4.0), filled=True,
                             core_col=(232, 254, 255, 210), mid_cols=KALEI_IN, outer_col=(46, 22, 68, 195),
                             ring_out_ramp=[WHITE, CYAN_W, LAVENDER], mullion_col=CYAN_W, jewel_cols=(WHITE, LAVENDER))
        # Counter-orbiting double helix of rising pixel mirror shards!
        for idx in range(8):
            u = (p + idx / 8.0) % 1.0
            env = math.sin(u * math.pi)
            dir_s = 1.0 if idx % 2 == 0 else -1.0
            a = dir_s * tau * 0.5 + idx * (math.pi / 4.0)
            rad_m = 0.90 if idx % 2 == 0 else 0.56
            sx = cx + rx * rad_m * math.cos(a)
            sy = cy + ry * rad_m * math.sin(a) - 31.0 * u
            if idx % 3 == 0:
                draw_pixel_shard(b, sx, sy, 90, 2.2, 3.8, WHITE, CYAN_W, SAPPH, NAVY_D, alpha_mul=env)
            elif idx % 3 == 1:
                draw_pixel_shard(b, sx, sy, 90, 2.2, 3.8, WHITE, LEMON, GOLD, NAVY_D, alpha_mul=env)
            else:
                draw_pixel_shard(b, sx, sy, 90, 2.2, 3.8, WHITE, LAVENDER, VIOLET, PLUM_D, alpha_mul=env)
        fs.append(Image.fromarray(b, "RGBA"))
    return fs


def v5_pillar() -> list[Image.Image]:
    cx, cy = PIVOT_96
    fs = []
    for fi in range(N_FRAMES):
        t = fi / (N_FRAMES - 1)
        b = new_buf()
        inten = lerp(0.36, 1.0, ease_out_quad(remap(t, 0.0, 0.14))) * (1.0 - ease_in_quad(remap(t, 0.68, 0.98)))
        y_bot = int(round(lerp(18.0, cy + 1.0, ease_out_cubic(remap(t, 0.0, 0.18)))))
        portal_s = lerp(0.40, 1.0, ease_out_quad(remap(t, 0.0, 0.16))) * (1.0 - ease_in_quad(remap(t, 0.72, 0.96)))
        if portal_s > 0.05:
            draw_stained_rose_px(b, cx, 14, 26.0 * portal_s, 9.5 * portal_s, rot=t * 2.4, filled=True, alpha_mul=portal_s, lead_outer=NAVY_D)
            draw_stained_rose_px(b, cx, 14, 15.0 * portal_s, 5.5 * portal_s, rot=-t * 3.2, filled=True, alpha_mul=portal_s,
                                 core_col=CYAN_W, mid_cols=KALEI_IN, outer_col=PLUM_D, ring_out_ramp=[WHITE, CYAN_W, LAVENDER], mullion_col=WHITE)
        hw = int(round(lerp(3.0, 16.0, ease_out_cubic(remap(t, 0.04, 0.24))) * (1.0 - ease_in_quad(remap(t, 0.66, 0.96)))))
        if hw >= 1 and inten > 0.04:
            for y in range(14, min(S96, y_bot + 1)):
                for dx in range(-hw, hw + 1):
                    ad = abs(dx) / max(hw, 1)
                    # Kaleidoscope diamond prism lattice scrolling down the pixel column!
                    lat = ((abs(dx) + (y - int(t * 36))) % 8 == 0)
                    col = WHITE if (ad < 0.26 or (lat and ad < 0.75)) else (CYAN_W if ad < 0.50 else (LEMON if ad < 0.76 else (LAVENDER if (y // 4) % 2 == 0 else GOLD)))
                    put(b, cx + dx, y, (col[0], col[1], col[2], int(238 * inten)))
        if t >= 0.08:
            gu = ease_out_cubic(remap(t, 0.08, 0.88))
            ga = 1.0 - ease_in_quad(remap(t, 0.72, 0.98))
            rx_g, ry_g = lerp(15.0, 39.0, gu), lerp(5.5, 14.5, gu)
            draw_stained_rose_px(b, cx, cy, rx_g, ry_g, rot=t * 2.0, filled=(t < 0.65), alpha_mul=ga, lead_outer=NAVY_D)
            draw_stained_rose_px(b, cx, cy, rx_g * 0.58, ry_g * 0.58, rot=-t * 2.8, filled=(t < 0.68), alpha_mul=ga,
                                 core_col=CYAN_W, mid_cols=KALEI_IN, outer_col=PLUM_D, ring_out_ramp=[WHITE, CYAN_W, LAVENDER], mullion_col=WHITE)
            # Climbing pixel kaleidoscope rings!
            for ri in range(2):
                ru = (t * 2.1 + ri * 0.5) % 1.0
                if t < 0.82:
                    ry_p = cy - 4.0 - 54.0 * ru
                    draw_ring_px(b, cx, ry_p, hw + 9.0 + 4.0 * ru, 4.5, 2.0, [WHITE, CYAN_W, LAVENDER] if ri == 0 else [WHITE, LEMON, GOLD], gaps=0, alpha_mul=math.sin(ru * math.pi) * inten)
            for idx in range(10):
                u = remap(t, 0.08 + idx * 0.025, 0.98)
                if 0.0 < u < 1.0:
                    dir_s = 1.0 if idx % 2 == 0 else -1.0
                    a = idx * 0.63 + dir_s * u * 5.6
                    sx = cx + (13.0 + 22.0 * u) * math.cos(a)
                    sy = cy - 4.0 - 52.0 * u
                    draw_pixel_shard(b, sx, sy, math.degrees(a), 3.2, 2.0, WHITE, CYAN_W if idx % 3 == 0 else (LEMON if idx % 3 == 1 else LAVENDER), SAPPH if idx % 3 == 0 else (GOLD if idx % 3 == 1 else VIOLET), NAVY_D, alpha_mul=math.sin(u * math.pi))
        fs.append(Image.fromarray(b, "RGBA"))
    return fs


PROPOSALS = [
    {
        "id": "01_royal_sapphire_dawn", "num": "시안 2-1",
        "ko": "왕립 사파이어·여명 정통판", "en": "Royal Sapphire & Dawn Gold",
        "res": S96, "pivot": PIVOT_96, "fps": FPS_DEFAULT, "accent": (118, 206, 255),
        "tag": "96×96 순수 도트 · 수호기사 원화 직계 팔레트",
        "desc": "시안 2 원형 강화판. 네이비 납선 + 사파이어·골드 8엽 장미창에 1px 대각 유리 반사광과 픽셀 반짝임을 더해 수호기사 갑주와 가장 자연스럽게 어우러집니다.",
        "impact": v1_impact, "glyph": v1_glyph, "pillar": v1_pillar,
    },
    {
        "id": "02_cathedral_tricolor", "num": "시안 2-2",
        "ko": "대성당 루비·사파이어·황금 3색 모자이크", "en": "Cathedral Tri-Color Mosaic",
        "res": S96, "pivot": PIVOT_96, "fps": FPS_DEFAULT, "accent": (252, 124, 144),
        "tag": "96×96 순수 도트 · 3원색 성당 유리 + 굵은 납선",
        "desc": "실제 대성당 장미창의 루비·사파이어·골드 3원색 유리 조각과 잉크 납선 격자! 빛기둥에서는 좌측 루비·우측 사파이어·중앙 골드 3색 채광이 쏟아집니다.",
        "impact": v2_impact, "glyph": v2_glyph, "pillar": v2_pillar,
    },
    {
        "id": "03_prismatic_dither", "num": "시안 2-3",
        "ko": "프리스매틱 베이어 디더 성광", "en": "Prismatic Bayer-Dither Stained Glass",
        "res": S96, "pivot": PIVOT_96, "fps": FPS_DEFAULT, "accent": (184, 242, 255),
        "tag": "96×96 순수 도트 · 2×2 체크 디더링 투과광",
        "desc": "블러 0%! 16비트 정통 2×2 베이어 픽셀 디더링과 발광 청백·황금 납선, 십자 픽셀 스파클만으로 영롱한 성당 빛투과를 구현한 도트 프리즘 스타일.",
        "impact": v3_impact, "glyph": v3_glyph, "pillar": v3_pillar,
    },
    {
        "id": "04_obsidian_gothic", "num": "시안 2-4",
        "ko": "흑요석·고딕 성유물 다크 판타지", "en": "Obsidian Leadwork Heavy Gothic",
        "res": S96, "pivot": PIVOT_96, "fps": FPS_DEFAULT, "accent": (252, 186, 78),
        "tag": "96×96 순수 도트 · 흑요석 납선 + 첨두 아치 + 고대비",
        "desc": "블라스퍼머스·스컬풍의 묵직한 흑요석 외곽선 + 딥 플럼·앰버 골드 유리 + 첨두 고딕 아치 장미창! 보스전 난전에서도 시인성과 타격감이 칼같이 읽힙니다.",
        "impact": v4_impact, "glyph": v4_glyph, "pillar": v4_pillar,
    },
    {
        "id": "05_celestial_kaleidoscope", "num": "시안 2-5",
        "ko": "천상 만화경 · 이중 역회전 장미창", "en": "Dual Counter-Rotating Kaleidoscope",
        "res": S96, "pivot": PIVOT_96, "fps": FPS_DEFAULT, "accent": (204, 168, 255),
        "tag": "96×96 순수 도트 · 외곽/내부 역회전 만화경 프리즘",
        "desc": "외곽 골드·사파이어 장미창(시계 회전)과 내부 시안·바이올렛 만화경(반시계 회전)이 24fps로 맞물려 돌며 다이아몬드 유리 파편과 격자 빛기둥이 펼쳐집니다.",
        "impact": v5_impact, "glyph": v5_glyph, "pillar": v5_pillar,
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
    dr.text((18, 14), "ASTELLA · 01 수호기사 [시안 2 · 순수 도트 스테인드글라스] 바레이션 5종 비교판 (24F @ 24fps)", fill=(255, 224, 128, 255), font=f_title)
    dr.text((18, 45), "100% 순수 96×96 도트 (블러 0% · 캐릭터 1:1 정수 픽셀 · 24fps 부드러운 모션) · 수호기사 & 보스 히트박스 2× 스케일 비교", fill=(176, 198, 224, 255), font=f_sub)

    skill_cols = [
        ("impact", "① 십자 여명 폭발 (24F · 24fps)", 4, "cast_impact"),
        ("glyph",  "② 여명의 성채 (24F 무이음 루프)", 8, "cast_glyph"),
        ("pillar", "③ 첫 번째 아침 빛기둥 (24F · 24fps)", 6, "cast_pillar"),
    ]

    for idx, p in enumerate(built):
        x0, y0 = 14, 80 + idx * (row_h + 12)
        acc = p["accent"]
        dr.rounded_rectangle([x0, y0, W - 14, y0 + row_h], radius=12, fill=(24, 30, 44, 255), outline=(*acc, 200), width=2)
        dr.rounded_rectangle([x0 + 12, y0 + 10, x0 + 92, y0 + 32], radius=6, fill=(*acc, 255))
        dr.text((x0 + 19, y0 + 12), p["num"], fill=(16, 14, 26, 255), font=f_name)
        dr.text((x0 + 102, y0 + 10), f"{p['ko']}  ({p['en']})", fill=(250, 246, 238, 255), font=f_name)
        dr.rounded_rectangle([W - 356, y0 + 11, W - 26, y0 + 31], radius=5, fill=(36, 46, 68, 255))
        dr.text((W - 348, y0 + 13), p["tag"], fill=(*acc, 255), font=f_sm)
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

    out_p = OUT_ROOT / "Preview-Guardian-VFX-StainedGlass5-Compare.png"
    img.convert("RGB").save(out_p)
    print("Saved 5 stained-glass variation comparison board:", out_p)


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
    dr.text((16, 14), "ASTELLA · 01 수호기사 [시안 2 도트 스테인드글라스 5종 · 십자 여명 폭발] 24F @ 24fps 전개 스트립 (F0→F22)", fill=(255, 224, 128, 255), font=f_hdr)

    for idx, p in enumerate(built):
        x0, y0 = 14, 58 + idx * (rh + 10)
        acc = p["accent"]
        dr.rounded_rectangle([x0, y0, W - 14, y0 + rh], radius=10, fill=(24, 30, 44, 255), outline=(74, 88, 118, 255))
        dr.text((x0 + 12, y0 + 7), f"{p['num']} · {p['ko']}  ({p['tag']})", fill=(*acc, 255), font=f_name)
        for pi, fi in enumerate(picks):
            im = p["_frames"]["impact"][fi]
            bx, by = x0 + 10 + pi * 99, y0 + 32
            dr.rounded_rectangle([bx, by, bx + 94, by + 98], radius=5, fill=(36, 44, 60, 255), outline=(*acc, 210) if fi == 4 else (66, 78, 102, 255))
            disp = im.resize((90, 90), Image.Resampling.NEAREST)
            img.alpha_composite(disp, (bx + 2, by + 2))
            dr.text((bx + 4, by + 84), f"F{fi} ★" if fi == 4 else f"F{fi}", fill=(*acc, 255) if fi == 4 else (182, 198, 220, 255), font=f_sm)

    out_p = OUT_ROOT / "Preview-Guardian-VFX-StainedGlass5-Strips.png"
    img.convert("RGB").save(out_p)
    print("Saved 5 stained-glass variation strips:", out_p)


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
            "sheets": {k: to_data_uri(p["_sheets"][k]) for k in ("impact", "glyph", "pillar")},
        }
        for p in built
    ]

    html = f"""<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="utf-8"/>
<meta name="viewport" content="width=920"/>
<title>ASTELLA · 01 수호기사 [시안 2 순수 도트 스테인드글라스] 바레이션 5종 비교 (24F @ 24fps)</title>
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
  .vbox canvas {{ display:block; margin:0 auto; border-radius:6px; image-rendering:pixelated; }}
  .vbox span {{ display:block; font-size:11px; color:#d4e0f2; margin-top:4px; }}
</style>
</head>
<body>
  <h1>ASTELLA · 01 수호기사 [시안 2 순수 도트 스테인드글라스] 바레이션 5종 (24F @ 24fps)</h1>
  <div class="sub">
    <b>100% 순수 96×96 도트 (블러 0% · 캐릭터와 1:1 정수 픽셀 · 24fps 부드러운 모션)</b>로 시안 2 스테인드글라스 컨셉을 5가지 개성으로 변주!<br/>
    키보드 <b>1~5</b> 바레이션 전환 · <b>A</b> 십자 여명 폭발 · <b>S</b> 여명의 성채(무이음 무한루프) · <b>D</b> 천상 빛기둥 · 보스 드래그 가능!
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

  <h2>도트 스테인드글라스 5종 동시 24fps 라이브 비교 (클릭 시 상단 아레나에서 확대 시전)</h2>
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

  // Exact 3x integer scale (288px) for 1:1 texel match with 3x Guardian (192px)!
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
  stCtx.fillText(`${{p.num}} · ${{p.ko}} (순수 1:1 도트 · ${{playFps}}fps)`, 12, 20);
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
    print("Saved 5 pure-pixel stained-glass interactive comparator:", OUT_ROOT / "index.html")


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
    manifest = {"character": "01_guardian", "baseStyle": "02_gothic_stained_glass", "pixelArt": True, "frameCount": N_FRAMES, "fps": FPS_DEFAULT, "proposals": []}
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
            "id": p["id"], "num": p["num"], "ko": p["ko"], "en": p["en"],
            "res": p["res"], "pivot": list(p["pivot"]), "frameCount": N_FRAMES, "fps": p["fps"],
            "seamlessLoopSkills": ["glyph"], "tag": p["tag"], "desc": p["desc"],
        })
        print(f"  Built {p['num']} ({p['id']}, {p['res']}x{p['res']} x 3 skills x {N_FRAMES}F @ {int(p['fps'])}fps)")

    (OUT_ROOT / "proposals_manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    build_compare_png(built, guard_cast)
    build_strips_png(built)
    build_interactive_html(built)
    print(f"ALL 5 PURE-PIXEL STAINED-GLASS VARIATIONS ({N_FRAMES}F @ {int(FPS_DEFAULT)}fps) BUILT SUCCESSFULLY!")


if __name__ == "__main__":
    main()
