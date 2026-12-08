"""
Build 5 High-Craft Studio-Grade VFX Art Direction Proposals for 01_guardian (수호기사 · 이지스 팔라딘)!

Each of the 5 proposals demonstrates 3 core Guardian VFX types side-by-side:
  1. impact  — 십자 여명 폭발 (1-3 여명의 검격, Target Hitbox Closest Burst, 8F)
  2. glyph   — 여명의 성채 수호 문양 (R1 여명의 성채, Persistent Ground Magic Zone, 8F)
  3. pillar  — 첫 번째 아침의 성역 빛기둥 (V 필살기, Grand Ultimate Sky Pillar, 8F)

The 5 Distinct Proposals:
  01_sephiria_cluster    — 시안 1: 세피리아·스컬 정통 클러스터 도트 (96x96 정수 픽셀 + 다크림·연기 침식·황금 깃털)
  02_gothic_stained_glass — 시안 2: 성당 스테인드글라스·고딕 성유물 (96x96 장미창·네이비/사파이어 유리 파편·성창 문장)
  03_astral_luminous     — 시안 3: 아스트랄 어센트 루미너스 픽셀 (96x96 크리스프 픽셀 코어 + 가산 발광 블룸 + 나선 리본)
  04_hd2d_ethereal       — 시안 4: HD-2D 옥토패스 시네마틱 파티클 (192x192 볼류메트릭 빛기둥·보케 불씨·렌즈플레어)
  05_arcade_impact       — 시안 5: 던파·메이플 하이임팩트 액션 (96x96 먹선 임팩트 프레임·다중 충격파 링·스파크 폭포)

Outputs to:
  Character-Production/Playable12-Sephiria-Tiny/01_guardian/VFX-5Designs/
    - Preview-Guardian-VFX-5Designs-Compare.png (Master comparison board across all 5 x 3 skills)
    - Preview-Guardian-VFX-5Designs-Strips.png  (Frame-by-frame motion strips for all 5 proposals)
    - index.html (Interactive Live Arena Comparator with 01_guardian + Boss Hitbox!)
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

S96 = 96
S192 = 192
PIVOT_96 = (48, 70)   # Ground contact pivot inside 96x96 (32,47 in 64px scaled cleanly with generous headroom!)
PIVOT_192 = (96, 140) # Exact 2x matching pivot for HD-2D 192x192!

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
    im.save(bio, format="PNG", optimize=True)
    return "data:image/png;base64," + base64.b64encode(bio.getvalue()).decode("ascii")


def new_buf(size: int = S96) -> np.ndarray:
    return np.zeros((size, size, 4), dtype=np.uint8)


def put(buf: np.ndarray, x: int, y: int, col: tuple[int, int, int, int]):
    h, w = buf.shape[:2]
    if 0 <= x < w and 0 <= y < h:
        a = col[3]
        if a == 255 or buf[y, x, 3] == 0:
            buf[y, x] = col
        elif a > 0:
            af = a / 255.0
            daf = buf[y, x, 3] / 255.0
            oa = af + daf * (1.0 - af)
            if oa > 0:
                for c in range(3):
                    buf[y, x, c] = int(round((col[c] * af + buf[y, x, c] * daf * (1.0 - af)) / oa))
                buf[y, x, 3] = int(round(oa * 255))


def blend_add(dst: np.ndarray, src: np.ndarray, gain: float = 1.0):
    """Additive blend of RGBA uint8 src onto dst in-place."""
    a = (src[:, :, 3:4].astype(np.float32) / 255.0) * gain
    dst_rgb = dst[:, :, :3].astype(np.float32)
    src_rgb = src[:, :, :3].astype(np.float32)
    out_rgb = np.clip(dst_rgb + src_rgb * a, 0, 255)
    out_a = np.clip(dst[:, :, 3:4].astype(np.float32) + src[:, :, 3:4].astype(np.float32) * gain, 0, 255)
    dst[:, :, :3] = out_rgb.astype(np.uint8)
    dst[:, :, 3:4] = out_a.astype(np.uint8)


def add_outline(buf: np.ndarray, col=INK) -> np.ndarray:
    fg = buf[:, :, 3] > 28
    out = buf.copy()
    nbr = np.zeros_like(fg)
    nbr[1:, :] |= fg[:-1, :]
    nbr[:-1, :] |= fg[1:, :]
    nbr[:, 1:] |= fg[:, :-1]
    nbr[:, :-1] |= fg[:, 1:]
    out[nbr & (~fg)] = col
    return out


def draw_disc(buf: np.ndarray, cx: float, cy: float, r: float, col):
    if r <= 0:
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


def draw_tapered_flare(buf: np.ndarray, cx: float, cy: float, ang_deg: float, length: float, base_w: float, ramp: list, curve: float = 0.0):
    """Hand-sculpted tapered pixel energy spike/blade (thick sculpted base tapering to razor 1px tip!)."""
    ang = math.radians(ang_deg)
    steps = max(14, int(length * 2.2))
    for i in range(steps + 1):
        t = i / steps
        cur_a = ang + curve * (t ** 1.6)
        r = length * t
        px = cx + r * math.cos(cur_a)
        py = cy + r * math.sin(cur_a)
        nx, ny = -math.sin(cur_a), math.cos(cur_a)
        w = base_w * ((1.0 - t) ** 1.15)
        if w < 0.35:
            put(buf, int(round(px)), int(round(py)), ramp[min(len(ramp) - 1, int(t * len(ramp)))])
            continue
        samples = max(3, int(w * 2.4))
        for dv in np.linspace(-w, w, samples):
            ad = abs(dv) / max(w, 0.01)
            # Core near center & base is brightest; edges & tip hue-shift smoothly down the ramp!
            idx = min(len(ramp) - 1, int((t * 0.62 + ad * 0.58) * len(ramp)))
            put(buf, int(round(px + nx * dv)), int(round(py + ny * dv)), ramp[idx])


def draw_pixel_feather(buf: np.ndarray, cx: int, cy: int, ang_deg: float, size: int = 6, hi=WHITE, mid=LEMON, edge=GOLD):
    """Crisp pixel-art angelic dawn feather drifting through the air."""
    a = math.radians(ang_deg)
    ux, uy = math.cos(a), math.sin(a)
    nx, ny = -uy, ux
    for k in range(-size // 2, size // 2 + 1):
        t = (k + size / 2) / max(size, 1)
        w = int(round(math.sin(t * math.pi) * 1.8))
        px, py = int(round(cx + ux * k)), int(round(cy + uy * k))
        put(buf, px, py, hi if t > 0.3 else mid)
        for dv in range(1, w + 1):
            put(buf, int(round(px + nx * dv)), int(round(py + ny * dv)), mid if dv == 1 else edge)
            put(buf, int(round(px - nx * dv)), int(round(py - ny * dv)), edge)


def draw_pixel_shard(buf: np.ndarray, cx: float, cy: float, ang_deg: float, rx: float, ry: float, c_hi, c_mid, c_sh, outline_col=INK):
    """Crisp faceted diamond/stained-glass shard with directional lighting & dark rim."""
    a = math.radians(ang_deg)
    ca, sa = math.cos(a), math.sin(a)
    tmp = new_buf(buf.shape[0])
    rad = int(max(rx, ry)) + 2
    for dy in range(-rad, rad + 1):
        for dx in range(-rad, rad + 1):
            lx = dx * ca + dy * sa
            ly = -dx * sa + dy * ca
            d = abs(lx) / max(rx, 0.5) + abs(ly) / max(ry, 0.5)
            if d <= 1.0:
                col = c_hi if (lx < 0 and ly < 0) else (c_mid if ly <= 0.2 else c_sh)
                put(tmp, int(round(cx + dx)), int(round(cy + dy)), col)
    if outline_col is not None:
        tmp = add_outline(tmp, outline_col)
    fg = tmp[:, :, 3] > 0
    buf[fg] = tmp[fg]


def draw_broken_shock_ring(buf: np.ndarray, cx: float, cy: float, rx: float, ry: float, thick: float, ramp: list, phase: float = 0.0, gaps: int = 4):
    """Organic fractured energy shockwave ring (varying thickness + gaps + specular peaks — NEVER a plain 1px ellipse!)."""
    steps = max(72, int(rx * 5))
    for i in range(steps):
        t = i / steps
        ang = 2 * math.pi * t
        # Modulate thickness smoothly with dynamic gaps
        mod = math.sin(ang * gaps + phase) * 0.5 + 0.5
        if gaps > 0 and mod < 0.22:
            continue
        local_t = thick * (0.45 + 0.85 * mod)
        for dr in np.linspace(-local_t * 0.5, local_t * 0.5, max(3, int(local_t * 2.2))):
            px = int(round(cx + (rx + dr) * math.cos(ang)))
            py = int(round(cy + (ry + dr * (ry / max(rx, 1.0))) * math.sin(ang)))
            ad = abs(dr) / max(local_t * 0.55, 0.01)
            front_boost = 0.25 if math.sin(ang) > 0.1 else 0.0
            idx = min(len(ramp) - 1, max(0, int((ad * 0.85 - front_boost) * len(ramp))))
            put(buf, px, py, ramp[idx])


def draw_cloud_cluster(buf: np.ndarray, lobes: list[tuple[float, float, float]], c_hi, c_mid, c_sh, c_dark, erode_holes: list[tuple[float, float, float]] | None = None, outline_col=INK):
    """
    Studio-grade pixel-art volumetric cloud / fire / explosion cluster (Skul / Metal Slug / Sephiria technique):
    Evaluates union of metaball lobes -> computes directional light from top-left -> quantizes to crisp 4-step cluster shading -> punches optional erosion holes -> adds 1px dark rim!
    """
    h, w = buf.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    field = np.zeros((h, w), dtype=np.float32)
    light = np.zeros((h, w), dtype=np.float32)
    for lx, ly, lr in lobes:
        if lr <= 0:
            continue
        d2 = (xx - lx) ** 2 + (yy - ly) ** 2
        inside = np.clip(1.0 - d2 / (lr * lr), 0.0, 1.0)
        field = np.maximum(field, inside)
        # Top-left directional rim highlight inside each lobe!
        dl2 = (xx - (lx - lr * 0.28)) ** 2 + (yy - (ly - lr * 0.30)) ** 2
        l_val = np.clip(1.0 - dl2 / ((lr * 0.92) ** 2), 0.0, 1.0)
        light = np.maximum(light, l_val * (inside > 0))
    if erode_holes:
        for hx, hy, hr in erode_holes:
            if hr <= 0:
                continue
            d2 = (xx - hx) ** 2 + (yy - hy) ** 2
            field[d2 < hr * hr] = 0.0
    tmp = new_buf(w)
    m_all = field > 0.04
    tmp[m_all] = c_dark
    tmp[m_all & ((light > 0.22) | (field > 0.36))] = c_sh
    tmp[m_all & ((light > 0.48) | (field > 0.62))] = c_mid
    tmp[m_all & ((light > 0.72) | (field > 0.84))] = c_hi
    if outline_col is not None:
        tmp = add_outline(tmp, outline_col)
    fg = tmp[:, :, 3] > 0
    buf[fg] = tmp[fg]


def apply_bloom(buf: np.ndarray, radius: float = 3.2, strength: float = 0.75, tint_rgb=None) -> np.ndarray:
    """Clean luminous bloom halo around high-luminance pixels (Astral Ascent / Dead Cells style)."""
    arr = buf.copy()
    lum = (arr[:, :, 0].astype(np.float32) * 0.3 + arr[:, :, 1].astype(np.float32) * 0.59 + arr[:, :, 2].astype(np.float32) * 0.11)
    bright = np.zeros_like(arr)
    mask = (arr[:, :, 3] > 80) & (lum > 155)
    bright[mask] = arr[mask]
    if tint_rgb is not None:
        bright[mask, 0] = np.clip(bright[mask, 0] * 0.65 + tint_rgb[0] * 0.35, 0, 255).astype(np.uint8)
        bright[mask, 1] = np.clip(bright[mask, 1] * 0.65 + tint_rgb[1] * 0.35, 0, 255).astype(np.uint8)
        bright[mask, 2] = np.clip(bright[mask, 2] * 0.65 + tint_rgb[2] * 0.35, 0, 255).astype(np.uint8)
    blurred = np.asarray(Image.fromarray(bright, "RGBA").filter(ImageFilter.GaussianBlur(radius=radius)))
    out = arr.copy()
    # Place bloom softly behind & additively onto edges while keeping crisp pixel core intact!
    out_f = out.astype(np.float32)
    bl_f = blurred.astype(np.float32)
    bl_a = (bl_f[:, :, 3:4] / 255.0) * strength
    out_f[:, :, :3] = np.clip(out_f[:, :, :3] + bl_f[:, :, :3] * bl_a, 0, 255)
    out_f[:, :, 3:4] = np.clip(np.maximum(out_f[:, :, 3:4], bl_f[:, :, 3:4] * strength * 1.15), 0, 255)
    return out_f.astype(np.uint8)


# ==============================================================================
# PROPOSAL 1: 01_sephiria_cluster (세피리아·스컬 정통 다크림 클러스터 도트 · 96x96)
# ==============================================================================

def p1_impact() -> list[Image.Image]:
    """십자 여명 폭발 — 다크림 클러스터 화구 + 비대칭 테이퍼 성광 갈퀴 + 연기 침식 + 황금 깃털!"""
    cx, cy = 48, 52
    ramp_holy = [WHITE, CREAM, LEMON, GOLD, AMBER, CRIMSON]
    fs = []
    for fi in range(8):
        b = new_buf(S96)
        if fi == 0:
            # F0: Crisp dark-rimmed compression spark + converging cross glints
            draw_broken_shock_ring(b, cx, 70, 14, 5, 2.2, [CREAM, GOLD, AMBER, PLUM], phase=0.4, gaps=3)
            draw_cloud_cluster(b, [(cx, cy, 8), (cx - 4, cy + 2, 5), (cx + 4, cy - 2, 5)], WHITE, LEMON, GOLD, AMBER, outline_col=INK)
            for a in (0, 90, 180, 270):
                draw_tapered_flare(b, cx, cy, a, 16, 2.2, [WHITE, LEMON, GOLD, AMBER])
        elif fi == 1:
            # F1: IMPACT HIT-FLASH! Huge asymmetric dawn starburst + fractured ground shockwave + thick tapered cross!
            draw_broken_shock_ring(b, cx, 70, 26, 9, 4.0, [WHITE, LEMON, GOLD, AMBER, PLUM], phase=0.2, gaps=3)
            lobes = [(cx, cy, 17), (cx - 11, cy - 5, 11), (cx + 12, cy - 4, 10), (cx - 8, cy + 9, 10), (cx + 9, cy + 8, 11), (cx, cy - 13, 10)]
            draw_cloud_cluster(b, lobes, WHITE, CREAM, LEMON, GOLD, outline_col=INK)
            for a, L, bw in [(0, 38, 5.2), (180, 36, 5.0), (-90, 40, 5.4), (90, 24, 4.2), (-42, 26, 3.2), (42, 24, 3.0), (138, 25, 3.0), (-138, 26, 3.2)]:
                draw_tapered_flare(b, cx, cy, a, L, bw, ramp_holy, curve=0.06 if abs(a) == 42 else 0.0)
        elif fi == 2:
            # F2: Expanding fiery-gold cluster + dark-rimmed smoke clouds bursting outward + golden feathers!
            draw_broken_shock_ring(b, cx, 70, 33, 11, 3.8, [CREAM, GOLD, AMBER, CRIMSON, PLUM], phase=0.9, gaps=4)
            lobes = [(cx, cy - 2, 20), (cx - 14, cy - 7, 13), (cx + 15, cy - 6, 12), (cx - 11, cy + 10, 11), (cx + 12, cy + 9, 12), (cx + 2, cy - 16, 11)]
            holes = [(cx, cy, 6)]
            draw_cloud_cluster(b, lobes, WHITE, LEMON, GOLD, AMBER, erode_holes=holes, outline_col=INK)
            for a, L, bw in [(0, 34, 4.0), (180, 32, 3.8), (-90, 36, 4.2), (90, 21, 3.2)]:
                draw_tapered_flare(b, cx, cy, a, L, bw, ramp_holy)
            draw_pixel_feather(b, cx - 22, cy - 16, -35, 6); draw_pixel_feather(b, cx + 24, cy - 14, 30, 6)
        elif fi == 3:
            # F3: Dramatic core erosion! Explosion splits into rim-lit cloud ring + soaring ember chunks!
            draw_broken_shock_ring(b, cx, 70, 38, 13, 3.0, [GOLD, AMBER, CRIMSON, PLUM], phase=1.6, gaps=5)
            lobes = [(cx - 17, cy - 9, 13), (cx + 18, cy - 8, 12), (cx - 14, cy + 11, 11), (cx + 15, cy + 10, 12), (cx, cy - 19, 11), (cx, cy + 14, 9)]
            holes = [(cx, cy, 13), (cx - 10, cy - 3, 6), (cx + 10, cy + 2, 6)]
            draw_cloud_cluster(b, lobes, CREAM, GOLD, AMBER, CRIMSON, erode_holes=holes, outline_col=INK)
            for a in (-35, 35, 145, -145):
                draw_tapered_flare(b, cx + 18 * math.cos(math.radians(a)), cy + 14 * math.sin(math.radians(a)), a, 14, 2.2, [LEMON, GOLD, AMBER])
            draw_pixel_feather(b, cx - 28, cy - 22, -25, 6); draw_pixel_feather(b, cx + 28, cy - 20, 40, 6)
        elif fi == 4:
            # F4: Organic multi-lobe billowing pixel smoke puffs (each puff = 3 overlapping irregular sub-lobes!) + drifting feathers!
            draw_broken_shock_ring(b, cx, 70, 41, 14, 2.0, [AMBER, CRIMSON, PLUM], phase=2.2, gaps=6)
            lobes = [
                # Upper-left billowing cloud cluster
                (cx - 21, cy - 11, 9), (cx - 15, cy - 15, 7), (cx - 25, cy - 7, 6),
                # Upper-right billowing cloud cluster
                (cx + 21, cy - 10, 9), (cx + 16, cy - 14, 7), (cx + 26, cy - 6, 5.5),
                # Top rising plume
                (cx - 2, cy - 22, 8), (cx + 4, cy - 20, 6.5), (cx - 7, cy - 19, 5.5),
                # Lower flanking wisps
                (cx - 17, cy + 11, 7), (cx - 12, cy + 13, 5.5),
                (cx + 18, cy + 10, 7.5), (cx + 13, cy + 13, 5.5),
            ]
            holes = [(cx - 19, cy - 9, 4.5), (cx + 20, cy - 8, 4.5), (cx, cy - 19, 4.0)]
            draw_cloud_cluster(b, lobes, SMOKE_H, SMOKE_L, SMOKE_M, SMOKE_D, erode_holes=holes, outline_col=INK)
            for sx, sy in [(cx - 28, cy - 22), (cx + 28, cy - 20), (cx - 14, cy - 30), (cx + 16, cy + 16)]:
                draw_pixel_shard(b, sx, sy, 25, 2.6, 2.6, WHITE, LEMON, GOLD, INK)
            draw_pixel_feather(b, cx - 32, cy - 25, -18, 6); draw_pixel_feather(b, cx + 31, cy - 23, 48, 6)
        elif fi == 5:
            lobes = [
                (cx - 24, cy - 14, 7.5), (cx - 18, cy - 18, 5.5), (cx - 28, cy - 10, 4.5),
                (cx + 24, cy - 13, 7.5), (cx + 19, cy - 17, 5.5), (cx + 28, cy - 9, 4.5),
                (cx - 1, cy - 26, 6.5), (cx + 4, cy - 24, 5.0),
                (cx - 19, cy + 13, 5.0), (cx + 20, cy + 12, 5.0),
            ]
            holes = [(cx - 23, cy - 13, 4.2), (cx + 23, cy - 12, 4.2), (cx, cy - 24, 3.8)]
            draw_cloud_cluster(b, lobes, SMOKE_L, SMOKE_M, SMOKE_D, PLUM, erode_holes=holes, outline_col=INK)
            draw_pixel_feather(b, cx - 34, cy - 28, -5, 5); draw_pixel_feather(b, cx + 34, cy - 26, 65, 5)
        elif fi == 6:
            lobes = [
                (cx - 27, cy - 18, 5.5), (cx - 22, cy - 21, 4.0),
                (cx + 27, cy - 17, 5.5), (cx + 22, cy - 20, 4.0),
                (cx + 2, cy - 29, 4.8), (cx - 3, cy - 27, 3.5),
            ]
            holes = [(cx - 26, cy - 18, 3.0), (cx + 26, cy - 17, 3.0)]
            draw_cloud_cluster(b, lobes, SMOKE_M, SMOKE_D, PLUM, INK, erode_holes=holes, outline_col=INK)
            draw_pixel_feather(b, cx - 35, cy - 31, 10, 5); draw_pixel_feather(b, cx + 35, cy - 29, 75, 5)
        else:
            for fx, fy, fa in [(cx - 33, cy - 33, 20), (cx + 33, cy - 31, 82), (cx + 4, cy - 32, -30)]:
                draw_pixel_feather(b, fx, fy, fa, 4, hi=CREAM, mid=GOLD, edge=AMBER)
        fs.append(Image.fromarray(b, "RGBA"))
    return fs


def p1_glyph() -> list[Image.Image]:
    """여명의 성채 — 정통 클러스터 픽셀 수호 성소(이중 금장 룬 + 상승 황금 깃털 & 성광 불씨!)."""
    cx, cy = PIVOT_96
    fs = []
    for fi in range(8):
        b = new_buf(S96)
        grow = min(1.0, (fi + 1) / 3.0)
        rx, ry = 34 * grow, 13 * grow
        # Dark rimmed ground sanctum base
        draw_broken_shock_ring(b, cx, cy, rx + 2, ry + 1, 2.2, [INK, PLUM], gaps=0)
        draw_broken_shock_ring(b, cx, cy, rx, ry, 3.2, [WHITE, LEMON, GOLD, AMBER], phase=fi * 0.5, gaps=0)
        draw_broken_shock_ring(b, cx, cy, rx * 0.62, ry * 0.62, 2.0, [CREAM, GOLD, AMBER], phase=-fi * 0.6, gaps=4)
        # Sculpted inner cross & diamond bastion emblem
        if grow > 0.6:
            draw_tapered_flare(b, cx, cy, 0, rx * 0.82, 2.2, [WHITE, LEMON, GOLD])
            draw_tapered_flare(b, cx, cy, 180, rx * 0.82, 2.2, [WHITE, LEMON, GOLD])
            draw_tapered_flare(b, cx, cy, -90, ry * 0.85, 2.0, [WHITE, LEMON, GOLD])
            draw_tapered_flare(b, cx, cy, 90, ry * 0.85, 2.0, [WHITE, LEMON, GOLD])
        # Corner bastion pillars & rising curling dawn wisps + golden feathers!
        if fi >= 2:
            for idx, ang_d in enumerate([30, 150, 210, 330]):
                a = math.radians(ang_d + fi * 10)
                px, py = int(cx + (rx - 4) * math.cos(a)), int(cy + (ry - 2) * math.sin(a))
                lift = ((fi * 4 + idx * 7) % 24)
                draw_cloud_cluster(b, [(px, py - lift, 3.2)], WHITE, LEMON, GOLD, AMBER, outline_col=INK)
            draw_pixel_feather(b, cx - 16 + (fi % 4) * 2, cy - 10 - (fi * 3) % 26, -20 + fi * 12, 5)
            draw_pixel_feather(b, cx + 18 - (fi % 4) * 2, cy - 18 - ((fi + 3) * 3) % 26, 25 - fi * 10, 5)
        fs.append(Image.fromarray(b, "RGBA"))
    return fs


def p1_pillar() -> list[Image.Image]:
    """첫 번째 아침의 성역 — 스컬/세피리아풍 다크림 거대 성광 기둥 + 바닥 화구 구름 + 천사 깃털 폭풍!"""
    cx, cy = PIVOT_96
    fs = []
    for fi in range(8):
        b = new_buf(S96)
        hw = [5, 16, 21, 18, 13, 9, 5, 2][fi]
        # Sculpted jagged energy pillar with dark plum-navy outer silhouette!
        if hw >= 2:
            pil = new_buf(S96)
            for y in range(0, cy + 2):
                wob = math.sin(y * 0.22 + fi * 1.4) * (1.8 if hw > 8 else 0.8)
                flare_bot = int(max(0, (y - (cy - 16)) * 0.45)) if fi in (1, 2, 3) else 0
                cur_hw = hw + flare_bot
                for dx in range(-cur_hw, cur_hw + 1):
                    ad = abs(dx) / max(cur_hw, 1)
                    col = WHITE if ad < 0.28 else (CREAM if ad < 0.52 else (LEMON if ad < 0.72 else (GOLD if ad < 0.88 else AMBER)))
                    put(pil, int(round(cx + dx + wob)), y, col)
            # Carve swirling energy ribbons / negative space cutouts in dissipation frames!
            if fi >= 4:
                for y in range(0, cy, 2):
                    gap_x = int(cx + math.sin(y * 0.18 + fi) * (hw * 0.5))
                    pil[y:y + 2, max(0, gap_x - 2):min(S96, gap_x + 2), 3] = 0
            pil = add_outline(pil, INK if fi <= 4 else PLUM)
            fg = pil[:, :, 3] > 0
            b[fg] = pil[fg]
        # Base impact cloud ring & billowing ground smoke!
        draw_broken_shock_ring(b, cx, cy, 18 + min(fi, 4) * 6, 7 + min(fi, 4) * 2, 3.8 if fi <= 3 else 2.2, [WHITE, LEMON, GOLD, AMBER, PLUM], phase=fi * 0.7, gaps=3 if fi <= 3 else 5)
        if fi in (1, 2, 3, 4):
            s = max(4.5, 9.5 - fi * 1.1)
            lobes = [
                (cx - 16 - fi * 2, cy - 2, s), (cx - 22 - fi * 2, cy + 1, s * 0.72), (cx - 10 - fi, cy + 3, s * 0.85),
                (cx + 16 + fi * 2, cy - 2, s), (cx + 22 + fi * 2, cy + 1, s * 0.72), (cx + 10 + fi, cy + 3, s * 0.85),
                (cx, cy + 4, s * 0.85), (cx - 5, cy - 1, s * 0.65), (cx + 5, cy - 1, s * 0.65),
            ]
            holes = [(cx - 16 - fi * 2, cy - 1, 3.5), (cx + 16 + fi * 2, cy - 1, 3.5)] if fi >= 3 else None
            draw_cloud_cluster(b, lobes, WHITE if fi <= 2 else SMOKE_H, LEMON if fi <= 2 else SMOKE_L, GOLD if fi <= 2 else SMOKE_M, AMBER if fi <= 2 else SMOKE_D, erode_holes=holes, outline_col=INK)
        for idx in range(4):
            ang = math.radians(idx * 90 + fi * 25)
            fx = int(cx + (20 + fi * 3) * math.cos(ang))
            fy = int(42 - fi * 3 + 12 * math.sin(ang))
            draw_pixel_feather(b, fx, fy, idx * 40 + fi * 15, 6 if fi <= 4 else 4)
        fs.append(Image.fromarray(b, "RGBA"))
    return fs


# ==============================================================================
# PROPOSAL 2: 02_gothic_stained_glass (성당 스테인드글라스·고딕 성유물 · 96x96)
# ==============================================================================

def draw_gothic_rose(buf: np.ndarray, cx: int, cy: int, rx: float, ry: float, rot: float = 0.0, filled: bool = True):
    """Intricate Gothic Cathedral Rose-Window Magic Circle (navy glass + sapphire panes + golden arches + spear crest!)."""
    if filled:
        h, w = buf.shape[:2]
        x0, x1 = max(0, int(cx - rx - 1)), min(w, int(cx + rx + 2))
        y0, y1 = max(0, int(cy - ry - 1)), min(h, int(cy + ry + 2))
        for y in range(y0, y1):
            for x in range(x0, x1):
                nx = (x - cx) / max(rx, 0.5)
                ny = (y - cy) / max(ry, 0.5)
                d = math.hypot(nx, ny)
                if d <= 0.96:
                    ang = math.atan2(ny, nx) + rot
                    sector = int(((ang + math.pi) / (2 * math.pi)) * 8) % 8
                    if d < 0.36:
                        col = (255, 240, 146, 175)
                    elif d < 0.72:
                        col = (72, 162, 252, 165) if sector % 2 == 0 else (42, 68, 142, 195)
                    else:
                        col = (20, 30, 68, 210)
                    put(buf, x, y, col)
    # Double ornate golden tracery rims + 8 rose-window petals!
    draw_broken_shock_ring(buf, cx, cy, rx, ry, 2.4, [WHITE, LEMON, GOLD], gaps=0)
    draw_broken_shock_ring(buf, cx, cy, rx * 0.70, ry * 0.70, 1.6, [LEMON, GOLD], gaps=0)
    draw_broken_shock_ring(buf, cx, cy, rx * 0.36, ry * 0.36, 1.5, [WHITE, CYAN], gaps=0)
    for i in range(8):
        a = rot + i * (math.pi / 4)
        x1 = int(round(cx + rx * 0.96 * math.cos(a)))
        y1 = int(round(cy + ry * 0.96 * math.sin(a)))
        steps = max(8, int(rx))
        for k in range(steps + 1):
            t = k / steps
            put(buf, int(round(cx + (x1 - cx) * t)), int(round(cy + (y1 - cy) * t)), WHITE if t < 0.35 else GOLD)
        # Gothic cusp trefoil jewel on outer rim
        jx, jy = int(round(cx + rx * 0.84 * math.cos(a + math.pi / 8))), int(round(cy + ry * 0.84 * math.sin(a + math.pi / 8)))
        draw_disc(buf, jx, jy, 1.6, CYAN_W if i % 2 == 0 else LEMON)


def p2_impact() -> list[Image.Image]:
    """십자 여명 폭발 — 스테인드글라스 장미창 점화 후 사파이어·황금 유리 파편 & 성창 십자 파열!"""
    cx, cy = 48, 50
    fs = []
    for fi in range(8):
        b = new_buf(S96)
        if fi == 0:
            draw_gothic_rose(b, cx, cy, 14, 14, rot=0.1, filled=True)
            draw_tapered_flare(b, cx, cy, -90, 22, 2.8, [WHITE, CYAN_W, SAPPH])
            draw_tapered_flare(b, cx, cy, 90, 18, 2.4, [WHITE, LEMON, GOLD])
        elif fi == 1:
            # PEAK Cathedral Shatter Flash! Rose-window + blazing golden-sapphire winged spear cross!
            draw_gothic_rose(b, cx, 70, 28, 10, rot=0.3, filled=True)
            draw_gothic_rose(b, cx, cy, 22, 22, rot=0.25, filled=True)
            for a, L, bw, ramp in [
                (-90, 42, 5.2, [WHITE, CREAM, LEMON, GOLD, NAVY]),
                (90, 26, 4.4, [WHITE, CREAM, LEMON, GOLD, NAVY]),
                (0, 38, 4.6, [WHITE, CYAN_W, CYAN, SAPPH, NAVY]),
                (180, 38, 4.6, [WHITE, CYAN_W, CYAN, SAPPH, NAVY]),
            ]:
                draw_tapered_flare(b, cx, cy, a, L, bw, ramp)
            draw_disc(b, cx, cy, 6.5, WHITE)
        elif fi == 2:
            # Stained-glass explodes into crisp rotating sapphire/gold/ivory shards!
            draw_gothic_rose(b, cx, 70, 33, 12, rot=0.5, filled=False)
            draw_broken_shock_ring(b, cx, cy, 24, 24, 2.6, [WHITE, CYAN, SAPPH, NAVY], phase=0.5, gaps=4)
            for a, L in [(-90, 34), (90, 20), (0, 30), (180, 30)]:
                draw_tapered_flare(b, cx, cy, a, L, 3.0, [WHITE, LEMON, GOLD, SAPPH])
            for idx in range(10):
                a = idx * 36 + 18
                rad = 18 + (idx % 3) * 6
                sx = cx + rad * math.cos(math.radians(a))
                sy = cy + rad * math.sin(math.radians(a))
                if idx % 3 == 0:
                    draw_pixel_shard(b, sx, sy, a, 5.5, 3.0, WHITE, CYAN, SAPPH, NAVY_D)
                elif idx % 3 == 1:
                    draw_pixel_shard(b, sx, sy, a, 5.0, 2.8, WHITE, LEMON, GOLD, INK)
                else:
                    draw_pixel_shard(b, sx, sy, a, 4.5, 2.5, WHITE, CREAM, NAVY, INK)
        elif fi in (3, 4, 5):
            k = fi - 2
            draw_broken_shock_ring(b, cx, 70, 34 + k * 3, 12 + k, max(1.2, 2.6 - k * 0.5), [LEMON, GOLD, SAPPH, NAVY], phase=k * 0.8, gaps=5)
            for idx in range(10):
                a = idx * 36 + 18 + k * 14
                rad = 22 + k * 7 + (idx % 3) * 4
                sx = cx + rad * math.cos(math.radians(a))
                sy = cy + rad * math.sin(math.radians(a)) - k * 2
                sz = max(2.2, 5.2 - k * 0.9)
                if idx % 2 == 0:
                    draw_pixel_shard(b, sx, sy, a + k * 25, sz, sz * 0.58, WHITE, CYAN, SAPPH, NAVY_D)
                else:
                    draw_pixel_shard(b, sx, sy, a - k * 20, sz, sz * 0.58, WHITE, LEMON, GOLD, INK)
        else:
            k = fi - 5
            for idx in range(6):
                a = idx * 60 + 25 + k * 20
                sx = cx + (34 + k * 4) * math.cos(math.radians(a))
                sy = cy + (26 + k * 3) * math.sin(math.radians(a)) - 6
                draw_pixel_shard(b, sx, sy, a, 2.4 - k * 0.5, 1.6, WHITE, CYAN if idx % 2 == 0 else LEMON, SAPPH if idx % 2 == 0 else GOLD, NAVY_D)
        fs.append(Image.fromarray(b, "RGBA"))
    return fs


def p2_glyph() -> list[Image.Image]:
    """여명의 성채 — 지면에 펼쳐지는 대형 고딕 스테인드글라스 장미창 성소 + 부유 유리 조각!"""
    cx, cy = PIVOT_96
    fs = []
    for fi in range(8):
        b = new_buf(S96)
        grow = min(1.0, (fi + 1) / 3.0)
        rx, ry = 36 * grow, 14 * grow
        draw_gothic_rose(b, cx, cy, rx, ry, rot=fi * 0.14, filled=True)
        # Rising stained-glass sapphire & gold prism shards hovering around the rose window!
        if fi >= 2:
            for idx in range(6):
                a = math.radians(idx * 60 + fi * 16)
                sx = cx + (rx - 4) * math.cos(a)
                sy = cy + (ry - 2) * math.sin(a) - 6 - ((fi * 3 + idx * 5) % 20)
                draw_pixel_shard(b, sx, sy, 90, 2.2, 3.8, WHITE, CYAN if idx % 2 == 0 else LEMON, SAPPH if idx % 2 == 0 else GOLD, NAVY_D)
            # Subtle vertical cathedral light veil inside perimeter
            for x in range(int(cx - rx * 0.7), int(cx + rx * 0.7), 6):
                for y in range(cy - 22, cy - 2):
                    put(b, x, y, (146, 232, 255, int(45 * (1.0 - (cy - y) / 24.0))))
        fs.append(Image.fromarray(b, "RGBA"))
    return fs


def p2_pillar() -> list[Image.Image]:
    """첫 번째 아침의 성역 — 고딕 장미창에서 쏟아지는 성당 빛줄기(crepuscular shafts) + 유리 파편 기둥!"""
    cx, cy = PIVOT_96
    fs = []
    for fi in range(8):
        b = new_buf(S96)
        inten = [0.7, 1.0, 1.0, 0.92, 0.78, 0.58, 0.40, 0.25][fi]
        # Top floating cathedral rose-window portal!
        if fi <= 5:
            draw_gothic_rose(b, cx, 14, 24 if fi in (1, 2, 3) else 16, 9 if fi in (1, 2, 3) else 6, rot=fi * 0.22, filled=True)
        # Layered cathedral shafts: central blazing gold spear beam + twin angled sapphire rays!
        hw = [5, 13, 16, 13, 9, 6, 4, 2][fi]
        for y in range(12, cy + 1):
            for dx in range(-hw, hw + 1):
                ad = abs(dx) / max(hw, 1)
                col = WHITE if ad < 0.28 else (CREAM if ad < 0.55 else (LEMON if ad < 0.78 else GOLD))
                put(b, cx + dx, y, (col[0], col[1], col[2], int(235 * inten)))
        if fi in (1, 2, 3, 4):
            for side in (-1, 1):
                for y in range(14, cy):
                    t = (y - 14) / max(cy - 14, 1)
                    rx_c = cx + side * (8 + t * 14)
                    for dx in range(-3, 4):
                        put(b, int(rx_c + dx), y, (146, 232, 255, int((155 if abs(dx) <= 1 else 80) * inten)))
        # Ground stained-glass rose window + shattering shards!
        draw_gothic_rose(b, cx, cy, 18 + min(fi, 3) * 6, 7 + min(fi, 3) * 2, rot=-fi * 0.18, filled=(fi <= 4))
        for idx in range(8):
            a = idx * 45 + fi * 18
            sx = cx + (14 + fi * 3.5) * math.cos(math.radians(a))
            sy = cy - 8 - ((fi * 6 + idx * 9) % 42)
            draw_pixel_shard(b, sx, sy, a, 3.2, 2.0, WHITE, CYAN if idx % 2 == 0 else LEMON, SAPPH if idx % 2 == 0 else GOLD, NAVY_D)
        fs.append(Image.fromarray(b, "RGBA"))
    return fs


# ==============================================================================
# PROPOSAL 3: 03_astral_luminous (아스트랄 어센트 루미너스 픽셀 + 가산 블룸 · 96x96)
# ==============================================================================

def draw_helical_ribbon(buf: np.ndarray, cx: float, y_top: int, y_bot: int, amp: float, phase: float, ramp: list, thick: int = 2):
    for y in range(y_top, y_bot + 1):
        t = (y - y_top) / max(y_bot - y_top, 1)
        x = cx + math.sin(t * math.pi * 3.2 + phase) * amp * (0.55 + 0.45 * math.sin(t * math.pi))
        for dx in range(-thick // 2, thick // 2 + 1):
            col = ramp[0] if dx == 0 else ramp[min(len(ramp) - 1, abs(dx))]
            put(buf, int(round(x + dx)), y, col)


def p3_impact() -> list[Image.Image]:
    """십자 여명 폭발 — 1프레임 시안-화이트 히트플래시 + 곡선 에너지 리본 + 가산 발광 블룸!"""
    cx, cy = 48, 50
    fs = []
    for fi in range(8):
        b = new_buf(S96)
        if fi == 0:
            draw_broken_shock_ring(b, cx, cy, 18, 18, 2.0, [CYAN_W, CYAN, SAPPH], phase=0.2, gaps=2)
            draw_disc(b, cx, cy, 7, WHITE)
            for a in (0, 90, 180, 270):
                draw_tapered_flare(b, cx, cy, a, 18, 2.2, [WHITE, CYAN_W, CYAN])
            b = apply_bloom(b, radius=3.5, strength=0.85, tint_rgb=(150, 235, 255))
        elif fi == 1:
            # CHROMATIC IMPACT POP! Blinding white-cyan-gold curved star + high-energy electric arcs!
            draw_broken_shock_ring(b, cx, 70, 30, 10, 3.8, [WHITE, CYAN_W, LEMON, GOLD], phase=0.0, gaps=2)
            draw_disc(b, cx, cy, 13, WHITE)
            for a, L, bw, curv in [
                (0, 42, 4.8, 0.14), (180, 42, 4.8, 0.14), (-90, 44, 5.0, -0.10), (90, 26, 4.2, -0.10),
                (-45, 30, 3.2, 0.28), (45, 30, 3.2, 0.28), (135, 30, 3.2, 0.28), (-135, 30, 3.2, 0.28),
            ]:
                draw_tapered_flare(b, cx, cy, a, L, bw, [WHITE, CREAM, LEMON, GOLD, AMBER], curve=curv)
            b = apply_bloom(b, radius=4.8, strength=1.0, tint_rgb=(255, 224, 128))
        elif fi in (2, 3, 4):
            k = fi - 1
            draw_broken_shock_ring(b, cx, 70, 30 + k * 4, 10 + k * 1.4, max(1.5, 3.6 - k * 0.7), [WHITE, LEMON, GOLD, AMBER], phase=k * 0.9, gaps=3)
            draw_broken_shock_ring(b, cx, cy, 14 + k * 8, 14 + k * 8, max(1.4, 3.4 - k * 0.6), [WHITE, CYAN_W, GOLD, AMBER], phase=-k * 1.1, gaps=3)
            for idx in range(6):
                a = idx * 60 + k * 28
                sx = cx + (12 + k * 8) * math.cos(math.radians(a))
                sy = cy + (12 + k * 8) * math.sin(math.radians(a))
                draw_tapered_flare(b, sx, sy, a + 25, max(8, 22 - k * 4), max(1.5, 3.2 - k * 0.6), [WHITE, LEMON, GOLD, AMBER], curve=0.35)
            b = apply_bloom(b, radius=4.0, strength=0.85 - k * 0.12, tint_rgb=(255, 210, 100))
        else:
            k = fi - 4
            draw_broken_shock_ring(b, cx, 70, 42, 14, 1.4, [GOLD, AMBER, PLUM], phase=k * 1.2, gaps=6)
            for idx in range(8):
                a = math.radians(idx * 45 + k * 24)
                sx = int(cx + (26 + k * 6) * math.cos(a))
                sy = int(cy + (22 + k * 4) * math.sin(a) - k * 3)
                draw_tapered_flare(b, sx, sy, math.degrees(a) + 65, max(4, 10 - k * 2), 1.4, [WHITE, CYAN_W if idx % 2 == 0 else LEMON, GOLD])
            b = apply_bloom(b, radius=2.8, strength=0.65 - k * 0.12, tint_rgb=(160, 235, 255))
        fs.append(Image.fromarray(b, "RGBA"))
    return fs


def p3_glyph() -> list[Image.Image]:
    """여명의 성채 — 가산 발광 룬 링 + 쌍나선 에너지 리본이 피어오르는 루미너스 성채!"""
    cx, cy = PIVOT_96
    fs = []
    for fi in range(8):
        b = new_buf(S96)
        grow = min(1.0, (fi + 1) / 3.0)
        rx, ry = 35 * grow, 13 * grow
        draw_broken_shock_ring(b, cx, cy, rx, ry, 2.8, [WHITE, LEMON, GOLD, AMBER], phase=fi * 0.5, gaps=2)
        draw_broken_shock_ring(b, cx, cy, rx * 0.64, ry * 0.64, 2.0, [WHITE, CYAN_W, CYAN], phase=-fi * 0.7, gaps=3)
        if fi >= 2:
            draw_helical_ribbon(b, cx, cy - 34, cy - 2, rx * 0.52, fi * 0.85, [WHITE, LEMON, GOLD], thick=2)
            draw_helical_ribbon(b, cx, cy - 30, cy - 2, rx * 0.48, fi * 0.85 + math.pi, [WHITE, CYAN_W, CYAN], thick=2)
            for idx in range(5):
                a = math.radians(idx * 72 + fi * 18)
                px, py = int(cx + rx * 0.78 * math.cos(a)), int(cy + ry * 0.78 * math.sin(a) - ((fi * 4 + idx * 6) % 24))
                draw_disc(b, px, py, 1.5, WHITE)
        b = apply_bloom(b, radius=3.6, strength=0.85, tint_rgb=(255, 224, 130))
        fs.append(Image.fromarray(b, "RGBA"))
    return fs


def p3_pillar() -> list[Image.Image]:
    """첫 번째 아침의 성역 — 루미너스 성광 빔 + 이중 나선 에너지 리본 + 충격 링!"""
    cx, cy = PIVOT_96
    fs = []
    for fi in range(8):
        b = new_buf(S96)
        hw = [4, 15, 19, 15, 11, 7, 4, 2][fi]
        for y in range(0, cy + 1):
            for dx in range(-hw, hw + 1):
                ad = abs(dx) / max(hw, 1)
                col = WHITE if ad < 0.35 else (CYAN_W if (fi == 1 and ad < 0.65) else (LEMON if ad < 0.68 else (GOLD if ad < 0.88 else AMBER)))
                put(b, cx + dx, y, col)
        if fi in (1, 2, 3, 4, 5):
            draw_helical_ribbon(b, cx, 4, cy, hw + 9, fi * 0.9, [WHITE, LEMON, GOLD], thick=3 if fi <= 3 else 2)
            draw_helical_ribbon(b, cx, 6, cy, hw + 7, fi * 0.9 + math.pi, [WHITE, CYAN_W, SAPPH], thick=2)
        draw_broken_shock_ring(b, cx, cy, 18 + min(fi, 4) * 6, 7 + min(fi, 4) * 2, 3.6 if fi <= 3 else 2.0, [WHITE, CYAN_W, LEMON, GOLD], phase=fi * 0.8, gaps=2)
        if fi in (1, 2, 3):
            draw_broken_shock_ring(b, cx, cy - 16 - fi * 8, hw + 11, 5, 2.4, [WHITE, LEMON, GOLD], phase=fi, gaps=0)
        b = apply_bloom(b, radius=4.6, strength=0.95, tint_rgb=(255, 226, 140))
        fs.append(Image.fromarray(b, "RGBA"))
    return fs


# ==============================================================================
# PROPOSAL 4: 04_hd2d_ethereal (HD-2D 옥토패스 시네마틱 광원 파티클 · 192x192)
# ==============================================================================

def _hd_radial(yy, xx, cx, cy, rx, ry, power=2.0):
    d = np.sqrt(((xx - cx) / max(rx, 1.0)) ** 2 + ((yy - cy) / max(ry, 1.0)) ** 2)
    return np.clip(1.0 - d, 0.0, 1.0) ** power


def _hd_ring(yy, xx, cx, cy, rx, ry, width=4.0):
    d = np.sqrt(((xx - cx) / max(rx, 1.0)) ** 2 + ((yy - cy) / max(ry, 1.0)) ** 2)
    return np.exp(-((d - 1.0) ** 2) / (2.0 * (width / max(rx, 1.0)) ** 2))


def _hd_accum(rgb_acc, a_acc, mask, col_rgb, weight=1.0):
    m = mask * weight
    rgb_acc[:, :, 0] += m * col_rgb[0]
    rgb_acc[:, :, 1] += m * col_rgb[1]
    rgb_acc[:, :, 2] += m * col_rgb[2]
    a_acc += m * 255.0


def _hd_finalize(rgb_acc, a_acc) -> Image.Image:
    out = np.zeros((S192, S192, 4), dtype=np.uint8)
    # Soft tone-mapping so overlapping additive lights bloom cleanly to pure white without harsh banding!
    out[:, :, :3] = np.clip(rgb_acc, 0, 255).astype(np.uint8)
    out[:, :, 3] = np.clip(a_acc, 0, 255).astype(np.uint8)
    return Image.fromarray(out, "RGBA")


def p4_impact() -> list[Image.Image]:
    """십자 여명 폭발 — HD-2D 옥토패스풍 아나모픽 렌즈플레어 + 부드러운 보케 불씨 + 천사 깃털!"""
    yy, xx = np.mgrid[0:S192, 0:S192].astype(np.float32)
    cx, cy = 96.0, 102.0
    fs = []
    for fi in range(8):
        rgb = np.zeros((S192, S192, 3), dtype=np.float32)
        aa = np.zeros((S192, S192), dtype=np.float32)
        # Soft radiant bloom envelope
        e_scale = [0.45, 1.0, 0.92, 0.72, 0.52, 0.36, 0.22, 0.12][fi]
        r_core = [22, 48, 56, 52, 44, 34, 24, 16][fi]
        _hd_accum(rgb, aa, _hd_radial(yy, xx, cx, cy, r_core * 1.4, r_core * 1.4, 2.4), (255, 198, 78), 0.85 * e_scale)
        _hd_accum(rgb, aa, _hd_radial(yy, xx, cx, cy, r_core * 0.65, r_core * 0.65, 2.0), (255, 252, 232), 1.15 * e_scale)
        # Smooth anamorphic holy cross lens flare!
        if fi <= 4:
            hx = [42, 88, 76, 56, 36][fi]
            vy = [46, 86, 72, 50, 30][fi]
            _hd_accum(rgb, aa, _hd_radial(yy, xx, cx, cy, hx, 9.0, 2.2), (255, 244, 198), 1.1 * e_scale)
            _hd_accum(rgb, aa, _hd_radial(yy, xx, cx, cy, 10.0, vy, 2.2), (255, 244, 198), 1.1 * e_scale)
            _hd_accum(rgb, aa, _hd_radial(yy, xx, cx, cy, hx * 0.8, 3.5, 1.8), (255, 255, 255), 1.2 * e_scale)
            _hd_accum(rgb, aa, _hd_radial(yy, xx, cx, cy, 3.5, vy * 0.8, 1.8), (255, 255, 255), 1.2 * e_scale)
            # Subtle sapphire halo ring around core
            _hd_accum(rgb, aa, _hd_ring(yy, xx, cx, cy, 18 + fi * 14, 18 + fi * 14, 5.5), (132, 224, 255), 0.72 * e_scale)
        # Soft ground light pool & shockwave
        _hd_accum(rgb, aa, _hd_ring(yy, xx, cx, 140, 24 + fi * 9, 9 + fi * 3, 4.5), (255, 218, 114), 0.85 * e_scale)
        _hd_accum(rgb, aa, _hd_radial(yy, xx, cx, 140, 48 + fi * 5, 18 + fi * 2, 2.2), (252, 184, 68), 0.45 * e_scale)
        # Shimmering bokeh embers & bright floating golden motes (stay crisp & visible through F7!)
        for idx in range(20):
            a = idx * (2 * math.pi / 20.0) + 0.22 * fi
            dist = (14 + (idx % 4) * 11) + fi * (8 + (idx % 3) * 3)
            px = cx + dist * math.cos(a)
            py = cy + dist * 0.78 * math.sin(a) - fi * 4.5
            br = max(2.8, (6.2 - fi * 0.35) if idx % 3 == 0 else 3.6)
            col = (166, 238, 255) if idx % 4 == 0 else (255, 238, 152)
            _hd_accum(rgb, aa, _hd_radial(yy, xx, px, py, br, br, 1.6), col, max(0.45, 1.05 - fi * 0.08))
            if idx % 3 == 0:
                _hd_accum(rgb, aa, _hd_radial(yy, xx, px, py, br * 2.6, 1.7, 1.5), (255, 255, 255), max(0.35, 0.85 - fi * 0.07))
                _hd_accum(rgb, aa, _hd_radial(yy, xx, px, py, 1.7, br * 2.6, 1.5), (255, 255, 255), max(0.35, 0.85 - fi * 0.07))
        fs.append(_hd_finalize(rgb, aa))
    return fs


def p4_glyph() -> list[Image.Image]:
    """여명의 성채 — HD-2D 바닥 투영 신성 성소 룬 + 부드러운 상승 보케 광입자!"""
    yy, xx = np.mgrid[0:S192, 0:S192].astype(np.float32)
    cx, cy = PIVOT_192
    fs = []
    for fi in range(8):
        rgb = np.zeros((S192, S192, 3), dtype=np.float32)
        aa = np.zeros((S192, S192), dtype=np.float32)
        grow = min(1.0, (fi + 1) / 3.0)
        pulse = 1.0 + 0.06 * math.sin(fi * 1.4)
        rx, ry = 70.0 * grow * pulse, 26.0 * grow * pulse
        _hd_accum(rgb, aa, _hd_radial(yy, xx, cx, cy, rx * 1.1, ry * 1.1, 2.0), (248, 186, 66), 0.46)
        _hd_accum(rgb, aa, _hd_ring(yy, xx, cx, cy, rx, ry, 4.5), (255, 240, 156), 1.05)
        _hd_accum(rgb, aa, _hd_ring(yy, xx, cx, cy, rx * 0.65, ry * 0.65, 3.0), (146, 232, 255), 0.85)
        # Soft translucent vertical sanctuary mist curtain
        in_x = np.clip(1.0 - ((xx - cx) / max(rx * 0.9, 1.0)) ** 2, 0.0, 1.0)
        in_y = np.clip(1.0 - (cy - yy) / 72.0, 0.0, 1.0) * (yy <= cy)
        _hd_accum(rgb, aa, (in_x ** 0.7) * (in_y ** 2.2), (255, 232, 146), 0.38)
        # Floating golden & cyan bokeh sparkles rising smoothly!
        for idx in range(14):
            a = idx * (2 * math.pi / 14.0) + fi * 0.22
            px = cx + rx * 0.82 * math.cos(a)
            py = cy + ry * 0.75 * math.sin(a) - ((fi * 8 + idx * 13) % 58)
            col = (158, 238, 255) if idx % 3 == 0 else (255, 244, 178)
            _hd_accum(rgb, aa, _hd_radial(yy, xx, px, py, 4.2, 4.2, 1.8), col, 0.9)
            _hd_accum(rgb, aa, _hd_radial(yy, xx, px, py, 2.0, 2.0, 1.5), (255, 255, 255), 0.9)
        fs.append(_hd_finalize(rgb, aa))
    return fs


def p4_pillar() -> list[Image.Image]:
    """첫 번째 아침의 성역 — HD-2D 시네마틱 천상 볼류메트릭 빛기둥 + 보케 빛가루 폭포!"""
    yy, xx = np.mgrid[0:S192, 0:S192].astype(np.float32)
    cx, cy = PIVOT_192
    fs = []
    for fi in range(8):
        rgb = np.zeros((S192, S192, 3), dtype=np.float32)
        aa = np.zeros((S192, S192), dtype=np.float32)
        inten = [0.55, 1.0, 1.0, 0.92, 0.76, 0.56, 0.36, 0.20][fi]
        bw = [14.0, 38.0, 46.0, 38.0, 28.0, 20.0, 13.0, 8.0][fi]
        # Volumetric vertical beam with smooth Gaussian falloff & bright core shaft
        y_mask = np.clip((cy + 6 - yy) / 14.0, 0.0, 1.0)
        outer_beam = np.exp(-((xx - cx) ** 2) / (2.0 * (bw * 0.82) ** 2)) * y_mask
        core_beam = np.exp(-((xx - cx) ** 2) / (2.0 * (bw * 0.30) ** 2)) * y_mask
        _hd_accum(rgb, aa, outer_beam, (252, 194, 72), 0.95 * inten)
        _hd_accum(rgb, aa, core_beam, (255, 254, 240), 1.25 * inten)
        # Flanking soft sapphire celestial shafts
        if fi in (1, 2, 3, 4):
            for side in (-1, 1):
                s_beam = np.exp(-((xx - (cx + side * (bw * 0.78))) ** 2) / (2.0 * 7.5 ** 2)) * y_mask
                _hd_accum(rgb, aa, s_beam, (132, 224, 255), 0.55 * inten)
        # Radiant ground sanctuary bloom + concentric light ripples
        _hd_accum(rgb, aa, _hd_radial(yy, xx, cx, cy, 62 + fi * 5, 24 + fi * 2, 2.0), (255, 224, 124), 0.85 * inten)
        _hd_accum(rgb, aa, _hd_ring(yy, xx, cx, cy, 32 + fi * 10, 12 + fi * 3.5, 5.0), (255, 248, 200), 1.0 * inten)
        # Anamorphic flare at impact point
        if fi in (1, 2, 3):
            _hd_accum(rgb, aa, _hd_radial(yy, xx, cx, cy - 8, 86, 8, 2.2), (255, 252, 220), 1.15 * inten)
        # Rising bokeh dust motes
        for idx in range(20):
            px = cx + math.sin(idx * 2.1 + fi * 0.5) * (bw + 24)
            py = (cy - 10) - ((fi * 14 + idx * 17) % 126)
            col = (168, 240, 255) if idx % 3 == 0 else (255, 244, 168)
            _hd_accum(rgb, aa, _hd_radial(yy, xx, px, py, 4.0, 4.0, 1.8), col, 0.9 * max(0.35, inten))
        fs.append(_hd_finalize(rgb, aa))
    return fs


# ==============================================================================
# PROPOSAL 5: 05_arcade_impact (던파·메이플 하이임팩트 아케이드 액션 · 96x96)
# ==============================================================================

def p5_impact() -> list[Image.Image]:
    """십자 여명 폭발 — 먹선 임팩트 프레임 + 굵은 캘리그래피 초승달 충격파 + 스파크 폭포!"""
    cx, cy = 48, 52
    fs = []
    for fi in range(8):
        b = new_buf(S96)
        if fi == 0:
            # F0: Razor black-gold anticipation X-lock!
            for a in (-45, 45, 135, -135):
                draw_tapered_flare(b, cx, cy, a, 20, 2.6, [WHITE, LEMON, GOLD, INK])
            draw_disc(b, cx, cy, 6, WHITE)
            b = add_outline(b, INK)
        elif fi == 1:
            # F1: VISCERAL DNF IMPACT FRAME! High-contrast black-gold-white explosion silhouette!
            draw_broken_shock_ring(b, cx, 70, 32, 11, 5.2, [WHITE, LEMON, GOLD, AMBER, INK], phase=0.2, gaps=2)
            # Bold black comic-action silhouette star behind pure white-gold flash
            for a, L, bw in [(-90, 44, 7.2), (90, 25, 5.8), (0, 42, 6.8), (180, 42, 6.8), (-40, 30, 4.4), (40, 28, 4.2), (140, 28, 4.2), (-140, 30, 4.4)]:
                draw_tapered_flare(b, cx, cy, a, L, bw, [WHITE, WHITE, CREAM, LEMON, GOLD, AMBER])
            draw_disc(b, cx, cy, 13, WHITE)
            b = add_outline(b, INK)
        elif fi == 2:
            # F2: Twin tilted thick crescent shockwaves + directional spark shower!
            draw_broken_shock_ring(b, cx, 70, 38, 13, 5.0, [WHITE, LEMON, GOLD, AMBER, CRIMSON], phase=0.8, gaps=3)
            draw_broken_shock_ring(b, cx, cy, 26, 17, 4.4, [WHITE, CREAM, GOLD, AMBER], phase=-0.4, gaps=2)
            for a, L, bw in [(-90, 38, 5.2), (0, 35, 4.6), (180, 35, 4.6), (90, 20, 3.8)]:
                draw_tapered_flare(b, cx, cy, a, L, bw, [WHITE, LEMON, GOLD, AMBER, CRIMSON])
            # Dense directional speed-sparks!
            for idx in range(12):
                a = idx * 30 + 15
                rad = 20 + (idx % 3) * 6
                draw_tapered_flare(b, cx + rad * math.cos(math.radians(a)), cy + rad * math.sin(math.radians(a)), a, 12, 2.0, [WHITE, LEMON, GOLD])
            b = add_outline(b, INK)
        elif fi in (3, 4):
            k = fi - 2
            draw_broken_shock_ring(b, cx, 70, 38 + k * 4, 13 + k * 1.2, max(2.2, 4.2 - k), [LEMON, GOLD, AMBER, CRIMSON], phase=k * 1.1, gaps=4)
            draw_broken_shock_ring(b, cx, cy, 26 + k * 7, 17 + k * 5, max(1.8, 3.6 - k), [CREAM, GOLD, AMBER, PLUM], phase=k * 0.7, gaps=4)
            # Ground impact cracks + rising flame-gold sparks
            for vx, vy in [(-1.0, 0.2), (-0.7, -0.5), (0.85, -0.45), (1.0, 0.25), (0.4, 0.65), (-0.5, 0.6)]:
                draw_tapered_flare(b, cx, 70, math.degrees(math.atan2(vy * 0.55, vx)), 22 + k * 4, 2.0, [LEMON, GOLD, INK])
            for idx in range(10):
                a = idx * 36 + k * 18
                rad = 24 + k * 7 + (idx % 2) * 5
                draw_tapered_flare(b, cx + rad * math.cos(math.radians(a)), cy + rad * 0.8 * math.sin(math.radians(a)) - k * 3, a, max(6, 12 - k * 2), 1.8, [WHITE, LEMON, GOLD])
            b = add_outline(b, INK)
        else:
            k = fi - 4
            for idx in range(8):
                a = idx * 45 + 15 + k * 10
                rad = 32 + k * 4
                sx = cx + rad * math.cos(math.radians(a))
                sy = cy + rad * 0.7 * math.sin(math.radians(a)) - k * 4
                draw_pixel_shard(b, sx, sy, a, max(1.8, 3.6 - k * 0.6), max(1.2, 2.0 - k * 0.3), WHITE, LEMON, GOLD, INK)
        fs.append(Image.fromarray(b, "RGBA"))
    return fs


def p5_glyph() -> list[Image.Image]:
    """여명의 성채 — 선명한 먹선+황금 아케이드 방어 결계 링 + 다중 상승 스파크!"""
    cx, cy = PIVOT_96
    fs = []
    for fi in range(8):
        b = new_buf(S96)
        grow = min(1.0, (fi + 1) / 3.0)
        rx, ry = 36 * grow, 13 * grow
        draw_broken_shock_ring(b, cx, cy, rx, ry, 4.2, [WHITE, LEMON, GOLD, AMBER], phase=fi * 0.6, gaps=0)
        draw_broken_shock_ring(b, cx, cy, rx * 0.65, ry * 0.65, 2.4, [WHITE, CYAN_W, SAPPH], phase=-fi * 0.7, gaps=4)
        # Bold directional bastion arrows on the 4 compass points!
        if grow > 0.6:
            for a, L in [(0, rx * 0.85), (180, rx * 0.85), (-90, ry * 0.9), (90, ry * 0.9)]:
                draw_tapered_flare(b, cx, cy, a, L, 2.6, [WHITE, LEMON, GOLD])
        if fi >= 2:
            for idx in range(6):
                a = math.radians(idx * 60 + fi * 20)
                px = cx + (rx - 3) * math.cos(a)
                py = cy + (ry - 2) * math.sin(a) - ((fi * 5 + idx * 7) % 24)
                draw_tapered_flare(b, px, py, -90, 9, 1.8, [WHITE, LEMON, GOLD])
        b = add_outline(b, INK)
        fs.append(Image.fromarray(b, "RGBA"))
    return fs


def p5_pillar() -> list[Image.Image]:
    """첫 번째 아침의 성역 — 던파 각성기급 굵은 황금 빛기둥 + 3단 수평 충격파 링 + 수직 상승 스파크 폭포!"""
    cx, cy = PIVOT_96
    fs = []
    for fi in range(8):
        b = new_buf(S96)
        hw = [6, 18, 22, 18, 13, 9, 5, 2][fi]
        # Solid bold core beam with vertical speed-lines
        for y in range(0, cy + 2):
            for dx in range(-hw, hw + 1):
                ad = abs(dx) / max(hw, 1)
                stripe = (abs(dx + fi * 2) % 5 == 0)
                col = WHITE if (ad < 0.34 or (stripe and ad < 0.7)) else (CREAM if ad < 0.56 else (LEMON if ad < 0.78 else (GOLD if ad < 0.92 else AMBER)))
                put(b, cx + dx, y, col)
        # 3 stacked bold horizontal shock-rings slamming downward / expanding along the pillar!
        if fi in (1, 2, 3, 4):
            for ri, ry_pos in enumerate([cy, cy - 18 - fi * 3, cy - 38 - fi * 2]):
                rrx = (24 + fi * 6) if ri == 0 else (hw + 12 + ri * 2)
                rry = (10 + fi * 2) if ri == 0 else 5
                draw_broken_shock_ring(b, cx, ry_pos, rrx, rry, 4.2 if ri == 0 else 2.8, [WHITE, LEMON, GOLD, AMBER], phase=fi * 0.9 + ri, gaps=0 if ri > 0 else 2)
        else:
            draw_broken_shock_ring(b, cx, cy, 18 + min(fi, 5) * 5, 7 + min(fi, 5) * 1.6, 2.4, [GOLD, AMBER, CRIMSON], phase=fi, gaps=4)
        # Rising vertical diamond speed-sparks blasting skyward!
        for idx in range(8):
            sx = cx + (-26 + idx * 7.5) + math.sin(fi + idx) * 2
            sy = cy - ((fi * 9 + idx * 13) % 56)
            draw_tapered_flare(b, sx, sy, -90, 12 if fi <= 4 else 7, 2.0 if fi <= 4 else 1.2, [WHITE, LEMON, GOLD, AMBER])
        b = add_outline(b, INK)
        fs.append(Image.fromarray(b, "RGBA"))
    return fs


PROPOSALS = [
    {
        "id": "01_sephiria_cluster",
        "num": "시안 1",
        "ko": "세피리아·스컬 정통 클러스터 도트",
        "en": "Sephiria / Skul Dark-Rim Cluster Pixel",
        "res": S96, "pivot": PIVOT_96, "fps": 12.0,
        "accent": (252, 206, 84),
        "tag": "96×96 정수 도트 · 본체와 1:1 픽셀 밀도 일치",
        "desc": "다크 플럼 외곽선(#160e26) + 7단계 색조 시프트 화구/성광 클러스터 + 연기 침식(Erosion) + 흩날리는 황금 깃털. 세피리아·스컬 본연의 도트 감성 극대화!",
        "impact": p1_impact, "glyph": p1_glyph, "pillar": p1_pillar,
    },
    {
        "id": "02_gothic_stained_glass",
        "num": "시안 2",
        "ko": "성당 스테인드글라스·고딕 성유물",
        "en": "Gothic Cathedral Stained-Glass Reliquary",
        "res": S96, "pivot": PIVOT_96, "fps": 11.0,
        "accent": (118, 206, 255),
        "tag": "96×96 컨셉아트 네이비·사파이어·골드 직계",
        "desc": "수호기사 공식 원화의 고딕 아치·네이비·황금 팔레트를 이펙트화! 8분할 장미창 마법진, 깨지며 회전하는 사파이어/황금 유리 파편, 성당 빛줄기 연출.",
        "impact": p2_impact, "glyph": p2_glyph, "pillar": p2_pillar,
    },
    {
        "id": "03_astral_luminous",
        "num": "시안 3",
        "ko": "아스트랄 어센트 루미너스 픽셀",
        "en": "Astral Ascent Luminous Bloom Pixel",
        "res": S96, "pivot": PIVOT_96, "fps": 13.0,
        "accent": (166, 238, 255),
        "tag": "96×96 크리스프 픽셀 코어 + 가산 발광 블룸",
        "desc": "예리한 픽셀 코어 위에 가산 발광(Additive Bloom) 후광, 1프레임 청백 임팩트 플래시, 꼬이며 치솟는 쌍나선 에너지 리본을 결합한 최신 액션 로그라이트 스타일.",
        "impact": p3_impact, "glyph": p3_glyph, "pillar": p3_pillar,
    },
    {
        "id": "04_hd2d_ethereal",
        "num": "시안 4",
        "ko": "HD-2D 옥토패스 시네마틱 파티클",
        "en": "HD-2D Octopath Volumetric & Bokeh Particles",
        "res": S192, "pivot": PIVOT_192, "fps": 12.0,
        "accent": (255, 224, 152),
        "tag": "192×192 고해상도 광원 · 도트 본체와 극적 대비",
        "desc": "도트 캐릭터는 그대로 유지하면서 이펙트만 옥토패스 트래블러식 볼류메트릭 빛기둥, 아나모픽 렌즈플레어, 부드러운 보케 불씨와 성소 투영광으로 업그레이드!",
        "impact": p4_impact, "glyph": p4_glyph, "pillar": p4_pillar,
    },
    {
        "id": "05_arcade_impact",
        "num": "시안 5",
        "ko": "던파·메이플 하이임팩트 아케이드 액션",
        "en": "DNF / MapleStory High-Impact Action",
        "res": S96, "pivot": PIVOT_96, "fps": 13.0,
        "accent": (255, 168, 76),
        "tag": "96×96 먹선 임팩트 프레임 · 4~8인 레이드 최강 시인성",
        "desc": "굵은 먹선 실루엣 + 강렬한 화이트-골드 임팩트 프레임 + 3단 수평 충격파 링 + 방향성 스파크 폭포로 8인 보스 레이드에서도 타격감이 즉시 읽히는 액션 스타일.",
        "impact": p5_impact, "glyph": p5_glyph, "pillar": p5_pillar,
    },
]


def build_compare_png(built: list[dict], guard_cast: dict[str, Image.Image]):
    """Build crisp master comparison PNG showing all 5 proposals x 3 skills at peak impact + motion previews!"""
    f_title = load_font(22, bold=True)
    f_sub = load_font(13, bold=False)
    f_name = load_font(15, bold=True)
    f_tag = load_font(11.5 if False else 12, bold=False)
    f_sm = load_font(11, bold=False)

    W = 1140
    row_h = 252
    H = 82 + len(built) * (row_h + 12) + 16
    img = Image.new("RGBA", (W, H), (14, 18, 28, 255))
    dr = ImageDraw.Draw(img)
    dr.text((18, 14), "ASTELLA · 01 수호기사(이지스 팔라딘) 고퀄리티 파티클 VFX 5가지 시안 비교판", fill=(255, 224, 128, 255), font=f_title)
    dr.text((18, 45), "동일한 3개 핵심 스킬(십자 여명 폭발 · 여명의 성채 · 첫 번째 아침 빛기둥)을 실제 수호기사 & 보스 히트박스 스케일(2×)로 비교", fill=(176, 198, 224, 255), font=f_sub)

    skill_cols = [
        ("impact", "① 십자 여명 폭발 (1-3 타격)", 1, "cast_impact"),
        ("glyph",  "② 여명의 성채 (R1 수호 문양)", 4, "cast_glyph"),
        ("pillar", "③ 첫 번째 아침 빛기둥 (V 필살기)", 2, "cast_pillar"),
    ]

    for idx, p in enumerate(built):
        x0, y0 = 14, 80 + idx * (row_h + 12)
        acc = p["accent"]
        dr.rounded_rectangle([x0, y0, W - 14, y0 + row_h], radius=12, fill=(24, 30, 44, 255), outline=(*acc, 200), width=2)
        dr.rounded_rectangle([x0 + 12, y0 + 10, x0 + 78, y0 + 32], radius=6, fill=(*acc, 255))
        dr.text((x0 + 22, y0 + 12), p["num"], fill=(16, 14, 26, 255), font=f_name)
        dr.text((x0 + 88, y0 + 10), f"{p['ko']}  ({p['en']})", fill=(250, 246, 238, 255), font=f_name)
        dr.rounded_rectangle([W - 315, y0 + 11, W - 26, y0 + 31], radius=5, fill=(36, 46, 68, 255))
        dr.text((W - 306, y0 + 13), p["tag"], fill=(*acc, 255), font=f_sm)
        dr.text((x0 + 14, y0 + 36), p["desc"], fill=(186, 204, 226, 255), font=f_tag)

        for ci, (skey, slbl, peak_i, cast_k) in enumerate(skill_cols):
            bx = x0 + 14 + ci * 366
            by = y0 + 58
            bw, bh = 354, 184
            dr.rounded_rectangle([bx, by, bx + bw, by + bh], radius=8, fill=(34, 42, 58, 255), outline=(68, 82, 108, 255))
            dr.text((bx + 8, by + 5), slbl, fill=(236, 230, 212, 255), font=f_sm)

            # Left half of sub-card: Live composition (Guardian + VFX at exact 2x scale = 192px VFX!)
            # Ground ellipse & subtle arena floor
            dr.ellipse([bx + 18, by + 132, bx + 110, by + 150], fill=(24, 30, 44, 255))
            dr.ellipse([bx + 122, by + 128, bx + 230, by + 154], fill=(46, 34, 52, 255), outline=(224, 96, 118, 170))
            # Guardian sprite (64x64 scaled 2x = 128x128, feet at (64, 94) -> aligned to y=141!)
            gim = guard_cast[cast_k].resize((128, 128), Image.Resampling.NEAREST)
            img.alpha_composite(gim, (bx + 2, by + 48))
            # VFX Peak frame (scaled to 192x192 display box; 96px -> 2x NEAREST, 192px -> 1x!)
            vim = p["_frames"][skey][peak_i]
            vdisp = vim.resize((192, 192), Image.Resampling.NEAREST) if vim.width == S96 else vim
            # Center VFX pivot (96, 140 in 192px) at (bx + 176, by + 141) -> top-left = (bx + 80, by + 1)
            crop_top = max(0, (by + 1) - (by + 20))
            v_y = by + 1
            # Clip cleanly inside sub-card!
            sub_y0 = by + 20
            sy0 = max(0, sub_y0 - v_y)
            sh = min(192 - sy0, (by + bh - 2) - max(v_y, sub_y0))
            if sh > 0:
                img.alpha_composite(vdisp.crop((0, sy0, 192, sy0 + sh)), (bx + 78, max(v_y, sub_y0)))

            # Right column inside sub-card: 3 mini motion progression frames (F0 / Peak / Dissipation)
            picks = [0, peak_i, min(7, peak_i + 3)]
            for mi, mfi in enumerate(picks):
                mx, my = bx + 276, by + 22 + mi * 53
                dr.rounded_rectangle([mx, my, mx + 70, my + 49], radius=4, fill=(24, 30, 44, 255), outline=(*acc, 180) if mfi == peak_i else (62, 74, 98, 255))
                mf = p["_frames"][skey][mfi]
                thumb = mf.resize((46, 46), Image.Resampling.NEAREST if mf.width == S96 else Image.Resampling.LANCZOS)
                img.alpha_composite(thumb, (mx + 20, my + 2))
                dr.text((mx + 3, my + 3), f"F{mfi}", fill=(*acc, 255) if mfi == peak_i else (168, 184, 206, 255), font=f_sm)

    out_p = OUT_ROOT / "Preview-Guardian-VFX-5Designs-Compare.png"
    img.convert("RGB").save(out_p)
    print("Saved 5-design comparison board:", out_p)


def build_strips_png(built: list[dict]):
    """Build 8-frame impact-explosion motion strip sheet comparing all 5 proposals frame-by-frame!"""
    f_hdr = load_font(20, bold=True)
    f_name = load_font(14, bold=True)
    f_sm = load_font(11, bold=False)

    W = 1160
    rh = 176
    H = 66 + len(built) * (rh + 10) + 14
    img = Image.new("RGBA", (W, H), (14, 18, 28, 255))
    dr = ImageDraw.Draw(img)
    dr.text((16, 14), "ASTELLA · 01 수호기사 [십자 여명 폭발] 5가지 시안 8프레임 전개 비교 (F0→F7)", fill=(255, 224, 128, 255), font=f_hdr)

    for idx, p in enumerate(built):
        x0, y0 = 14, 58 + idx * (rh + 10)
        acc = p["accent"]
        dr.rounded_rectangle([x0, y0, W - 14, y0 + rh], radius=10, fill=(24, 30, 44, 255), outline=(74, 88, 118, 255))
        dr.text((x0 + 12, y0 + 8), f"{p['num']} · {p['ko']}  ({p['tag']})", fill=(*acc, 255), font=f_name)
        for fi, im in enumerate(p["_frames"]["impact"]):
            bx, by = x0 + 12 + fi * 139, y0 + 34
            dr.rounded_rectangle([bx, by, bx + 132, by + 132], radius=6, fill=(36, 44, 60, 255), outline=(*acc, 210) if fi == 1 else (66, 78, 102, 255))
            disp = im.resize((128, 128), Image.Resampling.NEAREST if im.width == S96 else Image.Resampling.LANCZOS)
            img.alpha_composite(disp, (bx + 2, by + 2))
            dr.text((bx + 5, by + 116), f"F{fi} ★" if fi == 1 else f"F{fi}", fill=(*acc, 255) if fi == 1 else (182, 198, 220, 255), font=f_sm)

    out_p = OUT_ROOT / "Preview-Guardian-VFX-5Designs-Strips.png"
    img.convert("RGB").save(out_p)
    print("Saved 8-frame strip sheet:", out_p)


def build_interactive_html(built: list[dict]):
    """Build interactive Live Comparator HTML with real 01_guardian casting animations + draggable Boss Hitbox!"""
    sroot = GUARD_ROOT / "Skills"
    idle_fr = [to_data_uri(Image.open(GUARD_ROOT / "Skills" / "01_key1_combo1_flash_slash" / "Frames-64px" / "01_key1_combo1_flash_slash_front_right_f05.png").convert("RGBA"))]
    g_casts = {
        "impact": [to_data_uri(Image.open(sroot / "03_key1_combo3_dawn_blade/Frames-64px" / f"03_key1_combo3_dawn_blade_front_right_f{i:02d}.png").convert("RGBA")) for i in range(8)],
        "glyph":  [to_data_uri(Image.open(sroot / "13_keyR1_dawn_citadel/Frames-64px" / f"13_keyR1_dawn_citadel_front_right_f{i:02d}.png").convert("RGBA")) for i in range(8)],
        "pillar": [to_data_uri(Image.open(sroot / "17_keyV_first_dawn_sanctuary/Frames-64px" / f"17_keyV_first_dawn_sanctuary_front_right_f{i:02d}.png").convert("RGBA")) for i in range(10)],
    }
    payload = [
        {
            "id": p["id"], "num": p["num"], "ko": p["ko"], "en": p["en"],
            "tag": p["tag"], "desc": p["desc"], "res": p["res"], "pivot": list(p["pivot"]), "fps": p["fps"],
            "accent": "#{:02x}{:02x}{:02x}".format(*p["accent"]),
            "pixelated": p["res"] == S96,
            "frames": {
                k: [to_data_uri(im) for im in p["_frames"][k]]
                for k in ("impact", "glyph", "pillar")
            },
        }
        for p in built
    ]

    html = f"""<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="utf-8"/>
<meta name="viewport" content="width=920"/>
<title>ASTELLA · 01 수호기사 고퀄리티 VFX 5가지 시안 비교 뷰어</title>
<style>
  * {{ box-sizing: border-box; }}
  body {{ margin:0; padding:18px 20px 42px; width:920px; margin-left:auto; margin-right:auto;
    background:#10141f; color:#eef2f9; font-family:"Malgun Gothic","Apple SD Gothic Neo",sans-serif; }}
  h1 {{ margin:0 0 6px; font-size:21px; color:#ffdf82; }}
  .sub {{ color:#9eb4d2; font-size:12.5px; margin-bottom:14px; line-height:1.5; }}
  .panel {{ background:#192030; border:1px solid #323f5c; border-radius:12px; padding:14px; margin-bottom:14px; }}
  .top-wrap {{ display:flex; gap:14px; }}
  canvas#stage {{ border-radius:10px; border:1px solid #44557a; background:#232b3e; cursor:crosshair; flex:0 0 460px; }}
  .ctrl {{ flex:1; display:flex; flex-direction:column; gap:8px; }}
  .pbtn {{ text-align:left; background:#212b42; color:#eef2f9; border:1px solid #3c4d72; border-radius:8px;
    padding:7px 10px; cursor:pointer; font-family:inherit; }}
  .pbtn:hover {{ background:#2c3957; }}
  .pbtn.active {{ border-width:2px; background:#2d3650; }}
  .pbtn .pt {{ font-size:13px; font-weight:700; }}
  .pbtn .ps {{ font-size:10.5px; color:#9eb4d2; margin-top:2px; }}
  .row {{ display:flex; flex-wrap:wrap; gap:6px; align-items:center; }}
  button.sm {{ background:#25314b; color:#e6eef8; border:1px solid #41547c; border-radius:6px;
    padding:5px 9px; font-size:11.5px; cursor:pointer; font-family:inherit; }}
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
  <h1>ASTELLA · 01 수호기사 고퀄리티 파티클 VFX 5가지 시안 비교</h1>
  <div class="sub">
    위 라이브 아레나에서 <b>시안 1~5</b>를 전환하며 실제 수호기사 모션 + 보스 히트박스 최단점 스폰을 즉시 비교하세요.<br/>
    키보드 <b>1~5</b> 시안 전환 · <b>A</b> 십자 여명 폭발 · <b>S</b> 여명의 성채 · <b>D</b> 첫 번째 아침 빛기둥 · 아레나 드래그로 보스 이동!
  </div>

  <div class="panel">
    <div class="top-wrap">
      <canvas id="stage" width="460" height="290" style="width:460px;height:290px;"></canvas>
      <div class="ctrl">
        <div id="pList" style="display:flex;flex-direction:column;gap:5px;"></div>
        <div class="row" style="margin-top:4px;">
          <button class="sm active" id="btnImpact">A · 십자 여명 폭발</button>
          <button class="sm" id="btnGlyph">S · 여명의 성채</button>
          <button class="sm" id="btnPillar">D · 천상 빛기둥</button>
        </div>
        <div class="row">
          <button class="sm active" id="btnAuto">🔁 자동 반복</button>
          <button class="sm" data-sp="0.5">0.5× 슬로우</button>
          <button class="sm active" data-sp="1">1×</button>
          <button class="sm" data-bg="#232b3e">성소</button>
          <button class="sm" data-bg="#4a6c42">잔디</button>
          <button class="sm" data-bg="#121520">다크</button>
        </div>
      </div>
    </div>
  </div>

  <h2>5가지 시안 동시 라이브 애니메이션 비교 (클릭 시 상단 아레나에서 확대 시전)</h2>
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

let curP = 0, curSkill = "impact", autoLoop = true, speed = 1.0, arenaBg = "#232b3e";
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
function restartCast() {{ gFi = 0; gAcc = 0; vFi = -1; vAcc = 0; loopPause = 0; }}

// Build 5 simultaneous animated cards
const all5 = document.getElementById("all5");
const miniCtxs = [];
const SK_LABELS = [["impact","① 십자 여명 폭발"],["glyph","② 여명의 성채"],["pillar","③ 천상 빛기둥"]];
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

  // Hitbox
  stCtx.save();
  stCtx.fillStyle = "rgba(232,82,104,0.16)"; stCtx.strokeStyle = "rgba(255,118,134,0.8)";
  stCtx.lineWidth = 2; stCtx.setLineDash([5, 4]);
  stCtx.beginPath(); stCtx.ellipse(targetX, targetY, 56, 24, 0, 0, Math.PI * 2); stCtx.fill(); stCtx.stroke();
  stCtx.restore();

  // Ground VFX (glyph)
  if (vFi >= 0 && curSkill === "glyph") drawVfxCentered(stCtx, p, curSkill, vFi, cp.x, cp.y, 240);

  // Boss silhouette
  stCtx.fillStyle = "rgba(10,14,24,0.5)";
  stCtx.beginPath(); stCtx.ellipse(targetX + shX, targetY, 44, 16, 0, 0, Math.PI * 2); stCtx.fill();
  stCtx.fillStyle = shake > 0 ? "#ffeaa8" : "#493352";
  stCtx.fillRect(targetX - 32 + shX, targetY - 66, 64, 64);
  stCtx.strokeStyle = "#140f1e"; stCtx.lineWidth = 3; stCtx.strokeRect(targetX - 32 + shX, targetY - 66, 64, 64);
  stCtx.fillStyle = shake > 0 ? "#ffffff" : "#e36b84";
  stCtx.fillRect(targetX - 16 + shX, targetY - 44, 10, 9); stCtx.fillRect(targetX + 6 + shX, targetY - 44, 10, 9);

  // Guardian Knight (64x64 scaled 3x = 192px)
  stCtx.fillStyle = "rgba(10,14,24,0.5)";
  stCtx.beginPath(); stCtx.ellipse(HERO_X, HERO_Y, 21, 7, 0, 0, Math.PI * 2); stCtx.fill();
  stCtx.imageSmoothingEnabled = false;
  const gArr = imgCache.gCast[curSkill];
  const gim = gFi < gArr.length ? gArr[gFi] : imgCache.gIdle[0];
  if (gim && gim.complete) stCtx.drawImage(gim, HERO_X - 96, HERO_Y - 141, 192, 192);

  // Over VFX (impact / pillar) — exact 1:1 texel scale with 3x Guardian (96*3 = 288px)!
  if (vFi >= 0 && curSkill !== "glyph") drawVfxCentered(stCtx, p, curSkill, vFi, cp.x, cp.y, 288);

  // Closest point marker
  stCtx.fillStyle = p.accent; stCtx.strokeStyle = "#140f1e"; stCtx.lineWidth = 2;
  stCtx.beginPath(); stCtx.arc(cp.x, cp.y, 4, 0, Math.PI * 2); stCtx.fill(); stCtx.stroke();
  stCtx.fillStyle = p.accent; stCtx.font = "bold 11px Malgun Gothic"; stCtx.textAlign = "left";
  stCtx.fillText(`${{p.num}} · ${{p.ko}}`, 12, 20);
}}

let lastTs = performance.now();
function tick(ts) {{
  const dt = Math.min(0.08, (ts - lastTs) / 1000.0); lastTs = ts;
  if (shake > 0) shake = Math.max(0, shake - dt);
  const p = PROPOSALS[curP], gArr = imgCache.gCast[curSkill];
  if (loopPause > 0) {{
    loopPause -= dt * speed;
    if (loopPause <= 0 && autoLoop) restartCast();
  }} else {{
    gAcc += dt * speed;
    if (gAcc >= 1.0 / 11.0) {{
      gAcc -= 1.0 / 11.0;
      if (gFi < gArr.length) gFi++;
      if (vFi < 0 && gFi >= TRIGGER[curSkill]) {{ vFi = 0; vAcc = 0; if (curSkill !== "glyph") shake = 0.25; }}
    }}
    if (vFi >= 0) {{
      vAcc += dt * speed;
      if (vAcc >= 1.0 / p.fps) {{
        vAcc -= 1.0 / p.fps; vFi++;
        if (vFi >= 8) {{ vFi = -1; loopPause = 0.55; }}
      }}
    }}
  }}
  drawStage();

  // Animate all 15 mini comparison canvases simultaneously!
  for (const m of miniCtxs) {{
    m.acc += dt * speed;
    const hold = (m.fi === 7) ? (1.0 / m.p.fps) * 2.5 : (1.0 / m.p.fps);
    if (m.acc >= hold) {{ m.acc = 0; m.fi = (m.fi + 1) % 8; }}
    const c = m.ctx;
    c.fillStyle = arenaBg; c.fillRect(0, 0, 216, 180);
    c.fillStyle = "rgba(10,14,24,0.45)";
    c.beginPath(); c.ellipse(108, 138, 42, 13, 0, 0, Math.PI * 2); c.fill();
    drawVfxCentered(c, m.p, m.sk, m.fi, 108, 138, 192);
    c.fillStyle = "rgba(255,255,255,0.65)"; c.font = "10px Malgun Gothic";
    c.fillText(`F${{m.fi}}`, 6, 14);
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
document.querySelectorAll("[data-sp]").forEach(b => b.onclick = () => {{ speed = parseFloat(b.dataset.sp); document.querySelectorAll("[data-sp]").forEach(x => x.classList.toggle("active", x === b)); }});
document.querySelectorAll("[data-bg]").forEach(b => b.onclick = () => {{ arenaBg = b.dataset.bg; }});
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
    print("Saved interactive 5-design VFX comparator:", OUT_ROOT / "index.html")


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
    manifest = {"character": "01_guardian", "proposals": []}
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
            "res": p["res"], "pivot": list(p["pivot"]), "fps": p["fps"], "tag": p["tag"], "desc": p["desc"],
        })
        print(f"  Built {p['num']} ({p['id']}, {p['res']}x{p['res']} x 3 skills x 8F)")

    (OUT_ROOT / "proposals_manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    build_compare_png(built, guard_cast)
    build_strips_png(built)
    build_interactive_html(built)
    print("ALL 5 GUARDIAN VFX PROPOSALS BUILT SUCCESSFULLY!")


if __name__ == "__main__":
    main()
