"""
Stage 1 Village Guardian — Complete Official 14-Pattern Articulated Pixel Animation Builder
Matches 100% of the real in-game patterns from Assets/Scripts/GuardianNormalData.cs,
BossGuardianNormal.cs, and BossGuardianHard.cs:

  [Stage 1 Normal · 128x128 · 9 Official Patterns]
    01_punishment       : 침입자 징벌 (Punishment) — Overhead mace raise -> violent vertical slam
    02_sweep            : 돌봉 휩쓸기 (Sweep) — Far backswing -> 180° sweeping cleave arc
    03_falling_stone    : 석편 낙하 (FallingStone) — Skyward mace summon -> falling boulder barrage
    04_plaza_slam       : 광장 내려찍기 (PlazaSlam) — Airborne leap -> meteor plaza shockwave slam
    05_gate_charge      : 성문 쇄도 (GateCharge) — Shield plant + gold counter glint -> high-speed charge
    06_resonance        : 방패 공명 (Resonance) — Grounded greatshield -> pulsing gold resonance rings
    07_shield_push      : 방패 충격파 (ShieldPush) — Blue-gold charge -> shield bash + cross(+) shockwave
    08_line_fracture    : 돌봉 직선 파쇄 (LineFracture) — Aim lock -> ground smash + straight fracture spikes
    09_overload_groggy  : 수호핵 과부하 & 그로기 (Overload/Groggy) — Core overload -> stagger break -> kneel & stun stars

  [Stage 1 Hard Gargoyle · 160x160 · 5 Official Hard Patterns]
    01_lockdown             : 봉쇄 명령 (Lockdown) — Stone wall pillars rise -> aim beam -> breach fracture
    02_transformation_clash : 거대 가고일 변신 · 힘겨루기 (Transformation & Clash, 8F) — Leap -> Gargoyle awaken -> Clash counter & hold!
    03_twisted_execution    : 뒤틀린 집행 (TwistedExecution, 8F) — Left Sweep -> Right Sweep -> Center Slam -> Outer Donut!
    04_aerial_charge        : 공중 도약 · 외곽 연속 돌진 (AerialCharge) — High wing leap -> mid-air lock -> supersonic dive slash!
    05_full_lockdown        : 완전 봉쇄 (FullLockdown) — Full crimson-violet seal -> twin wing breach -> interior erasure nova!

Articulates actual mace arm, shield arm, torso crouch/leap, twin wing-scythes, and gauntlets internally
so every single pattern has genuine limb/weapon/wing motion — exported as crisp 4-Dir single composite sheets!
"""
from __future__ import annotations

import json
import math
import shutil
import sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw

REPO_ROOT = Path(__file__).resolve().parents[3]
S1_ROOT = REPO_ROOT / "Boss-Production" / "Stage1-Guardian-Sephiria"
S1_TOOLS = S1_ROOT / "tools"
sys.path.insert(0, str(S1_TOOLS))

import build_stage1_5proposals as p5
import build_stage1_official_p4 as p4
import stage1_sprites as sp

NORM_PAT_SZ = 128
NORM_PX, NORM_PY = 64, 106   # Foot anchor inside 128x128 pattern frame
HARD_PAT_SZ = 160
HARD_PX, HARD_PY = 80, 138   # Foot anchor inside 160x160 pattern frame

OUTLINE    = (35, 29, 44, 255)
GOLD_HI    = (255, 236, 152, 255)
GOLD_MD    = (232, 184, 92, 255)
GOLD_DK    = (164, 114, 52, 255)
WHITE_GLOW = (255, 254, 242, 255)
BLUE_GLOW  = (142, 212, 255, 255)
BLUE_DEEP  = (54, 118, 206, 255)
VIOLET_HI  = (224, 156, 255, 255)
VIOLET_MD  = (158, 72, 224, 255)
CRIMSON_HI = (255, 96, 108, 255)
CRIMSON_DK = (176, 36, 56, 255)
STONE_HI   = (216, 206, 194, 255)
STONE_MD   = (152, 140, 146, 255)
STONE_DK   = (86, 76, 94, 255)
DUST_LT    = (232, 222, 206, 215)
DUST_MD    = (184, 172, 162, 185)


# =============================================================================
# SELF-CONTAINED PIXEL RIGGING & VFX PRIMITIVES
# =============================================================================
def poly_mask(hw: tuple[int, int], pts: list[tuple[int, int]]) -> np.ndarray:
    im = Image.new("L", (hw[1], hw[0]), 0)
    ImageDraw.Draw(im).polygon(pts, fill=255)
    return np.array(im) > 0


def composite_over(dst: np.ndarray, src: np.ndarray) -> np.ndarray:
    out = dst.copy()
    m = src[:, :, 3] > 0
    out[m] = src[m]
    return out


def add_outline(arr: np.ndarray, col=OUTLINE) -> np.ndarray:
    out = arr.copy()
    a = out[:, :, 3] > 0
    dil = np.zeros_like(a)
    dil[1:, :] |= a[:-1, :]; dil[:-1, :] |= a[1:, :]
    dil[:, 1:] |= a[:, :-1]; dil[:, :-1] |= a[:, 1:]
    lum = 0.299 * out[:, :, 0] + 0.587 * out[:, :, 1] + 0.114 * out[:, :, 2]
    br = a & (lum > 72)
    bd = np.zeros_like(a)
    bd[1:, :] |= br[:-1, :]; bd[:-1, :] |= br[1:, :]
    bd[:, 1:] |= br[:, :-1]; bd[:, :-1] |= br[:, 1:]
    out[dil & (~a) & bd] = col
    return out


def _scale2x_np(arr: np.ndarray) -> np.ndarray:
    """Fast vectorized Scale2x (EPX) pixel-art upscaler preserving clean diagonals & circles."""
    h, w, c = arr.shape
    P = arr
    A = np.pad(P, ((1, 0), (0, 0), (0, 0)), mode="edge")[:-1, :]
    B = np.pad(P, ((0, 0), (0, 1), (0, 0)), mode="edge")[:, 1:]
    C = np.pad(P, ((0, 0), (1, 0), (0, 0)), mode="edge")[:, :-1]
    D = np.pad(P, ((0, 1), (0, 0), (0, 0)), mode="edge")[1:, :]

    def eq(x, y):
        return np.all(x == y, axis=-1)

    valid = (~eq(C, B)) & (~eq(A, D))
    e0 = np.where((valid & eq(C, A))[:, :, None], C, P)
    e1 = np.where((valid & eq(A, B))[:, :, None], B, P)
    e2 = np.where((valid & eq(D, C))[:, :, None], C, P)
    e3 = np.where((valid & eq(B, D))[:, :, None], B, P)

    out = np.empty((h * 2, w * 2, c), dtype=np.uint8)
    out[0::2, 0::2] = e0
    out[0::2, 1::2] = e1
    out[1::2, 0::2] = e2
    out[1::2, 1::2] = e3
    return out


def prune_1px_spikes(arr: np.ndarray) -> np.ndarray:
    """Prunes isolated 1px jagged peninsula spikes protruding off rotated pixel-art limbs/weapons."""
    out = arr.copy()
    a = (out[:, :, 3] > 0).astype(np.int32)
    c4 = np.zeros_like(a)
    c4[1:-1, 1:-1] = a[:-2, 1:-1] + a[2:, 1:-1] + a[1:-1, :-2] + a[1:-1, 2:]
    out[(a == 1) & (c4 <= 1)] = (0, 0, 0, 0)
    return out


def strip_outer_dark_outline(arr: np.ndarray) -> np.ndarray:
    """Strips only outermost 1px dark outline pixels touching transparency so RotSprite rotates clean solid limbs."""
    out = arr.copy()
    a = out[:, :, 3] > 0
    # Pixels touching transparent background (4-neighbor)
    edge = np.zeros_like(a)
    edge[1:, :] |= ~a[:-1, :]; edge[:-1, :] |= ~a[1:, :]
    edge[:, 1:] |= ~a[:, :-1]; edge[:, :-1] |= ~a[:, 1:]
    lum = 0.299 * out[:, :, 0] + 0.587 * out[:, :, 1] + 0.114 * out[:, :, 2]
    out[a & edge & (lum < 62)] = (0, 0, 0, 0)
    return out


def add_limb_outline(arr: np.ndarray, skip_center: tuple[float, float] | None = None, skip_r: float = 0.0, col=OUTLINE) -> np.ndarray:
    """Adds a crisp unbroken 1px dark outline around a rotated limb/weapon so it separates cleanly over torso/legs."""
    out = arr.copy()
    a = out[:, :, 3] > 0
    dil = np.zeros_like(a)
    dil[1:, :] |= a[:-1, :]; dil[:-1, :] |= a[1:, :]
    dil[:, 1:] |= a[:, :-1]; dil[:, :-1] |= a[:, 1:]
    ring = dil & (~a)
    if skip_center is not None and skip_r > 0:
        h, w = a.shape
        yy, xx = np.mgrid[0:h, 0:w]
        near = ((xx - skip_center[0]) ** 2 + (yy - skip_center[1]) ** 2) <= (skip_r ** 2)
        ring &= ~near
    out[ring] = col
    return out


def rotate_nearest(part: np.ndarray, cx: float, cy: float, deg: float, dx: float = 0.0, dy: float = 0.0) -> np.ndarray:
    """RotSprite-style 4x Scale2x rotation with majority-vote exact palette downsampling (zero jagged horns/spikes!)."""
    h, w = part.shape[:2]
    if abs(deg) < 0.5:
        if abs(dx) < 0.5 and abs(dy) < 0.5:
            return part.copy()
        return shift_part(part, int(round(dx)), int(round(dy)))

    # 1) 4x Scale2x upscaling (preserves crisp round mace heads & diagonal armor curves without blur)
    up = _scale2x_np(_scale2x_np(part))
    uh, uw = up.shape[:2]
    rad = math.radians(deg)
    ca, sa = math.cos(rad), math.sin(rad)

    # 2) Rotate cleanly at 4x resolution
    yy, xx = np.mgrid[0:uh, 0:uw]
    # Center of pixel (x, y) in 4x space maps to (cx*4 + 1.5, cy*4 + 1.5)
    ucx, ucy = cx * 4.0 + 1.5, cy * 4.0 + 1.5
    tx = xx - (ucx + dx * 4.0)
    ty = yy - (ucy + dy * 4.0)
    sx = np.rint(ca * tx + sa * ty + ucx).astype(np.int32)
    sy = np.rint(-sa * tx + ca * ty + ucy).astype(np.int32)
    ok = (sx >= 0) & (sx < uw) & (sy >= 0) & (sy < uh)
    rot4 = np.zeros_like(up)
    rot4[ok] = up[sy[ok], sx[ok]]

    # 3) Majority-vote exact-palette downsample back to 1x (eliminates 1px horns & staircase noise!)
    blocks = rot4.reshape(h, 4, w, 4, 4).transpose(0, 2, 1, 3, 4).reshape(h, w, 16, 4)
    opaque = blocks[:, :, :, 3] > 0
    cnt = opaque.sum(axis=2)
    keep = cnt >= 8
    out = np.zeros_like(part)
    ky, kx = np.where(keep)
    if len(ky) > 0:
        b = blocks[ky, kx]  # (N, 16, 4)
        op = b[:, :, 3] > 0
        # Pack RGBA to uint32 for instant exact mode selection across the 16 subpixels
        packed = (
            b[:, :, 0].astype(np.uint32)
            | (b[:, :, 1].astype(np.uint32) << 8)
            | (b[:, :, 2].astype(np.uint32) << 16)
            | (b[:, :, 3].astype(np.uint32) << 24)
        )
        # Mask out transparent slots with 0 and compute frequency among opaque slots
        eq = (packed[:, :, None] == packed[:, None, :]) & op[:, :, None] & op[:, None, :]
        freq = eq.sum(axis=2) * op  # (N, 16)
        best = freq.argmax(axis=1)
        out[ky, kx] = b[np.arange(len(ky)), best]

    # 4) Prune any single 1px protruding peninsula spike & seal 1px pinholes
    out = prune_1px_spikes(out)
    a = (out[:, :, 3] > 0).astype(np.int32)
    c4 = np.zeros_like(a)
    c4[1:-1, 1:-1] = a[:-2, 1:-1] + a[2:, 1:-1] + a[1:-1, :-2] + a[1:-1, 2:]
    hy, hx = np.where((a == 0) & (c4 >= 3))
    for y, x in zip(hy, hx):
        for ny, nx in ((y - 1, x), (y + 1, x), (y, x - 1), (y, x + 1)):
            if out[ny, nx, 3] > 0:
                out[y, x] = out[ny, nx]; break
    return out


def shift_part(part: np.ndarray, dx: int, dy: int) -> np.ndarray:
    h, w = part.shape[:2]
    out = np.zeros_like(part)
    ys, xs = np.where(part[:, :, 3] > 0)
    ny, nx = ys + dy, xs + dx
    ok = (ny >= 0) & (ny < h) & (nx >= 0) & (nx < w)
    out[ny[ok], nx[ok]] = part[ys[ok], xs[ok]]
    return out


def place_on_pat(src_arr: np.ndarray, src_fx: int, src_fy: int, pat_sz: int, pat_fx: int, pat_fy: int, dx: int = 0, dy: int = 0) -> np.ndarray:
    out = np.zeros((pat_sz, pat_sz, 4), dtype=np.uint8)
    ox = pat_fx - src_fx + dx
    oy = pat_fy - src_fy + dy
    ys, xs = np.where(src_arr[:, :, 3] > 0)
    ny, nx = ys + oy, xs + ox
    ok = (ny >= 0) & (ny < pat_sz) & (nx >= 0) & (nx < pat_sz)
    out[ny[ok], nx[ok]] = src_arr[ys[ok], xs[ok]]
    return out


def tint_glow(arr: np.ndarray, rgb: tuple[int, int, int], strength: float) -> np.ndarray:
    out = arr.copy()
    m = out[:, :, 3] > 0
    for c in range(3):
        out[m, c] = np.clip(np.rint(out[m, c] * (1.0 - strength) + rgb[c] * strength), 0, 255).astype(np.uint8)
    return out


# =============================================================================
# CRISP PIXEL-ART VFX HELPERS (Arcs, Shockwaves, Cracks, Stones, Counter Star!)
# =============================================================================
def draw_shadow(im: Image.Image, cx: int, cy: int, rx: int, ry: int, alpha: int = 135):
    d = ImageDraw.Draw(im)
    d.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=(28, 24, 38, alpha))


def draw_star(d: ImageDraw.Draw, cx: int, cy: int, r: int, col_out=GOLD_MD, col_in=WHITE_GLOW):
    d.line([(cx - r, cy), (cx + r, cy)], fill=col_out, width=2)
    d.line([(cx, cy - r), (cx, cy + r)], fill=col_out, width=2)
    d.line([(cx - r // 2, cy - r // 2), (cx + r // 2, cy + r // 2)], fill=col_out, width=1)
    d.line([(cx - r // 2, cy + r // 2), (cx + r // 2, cy - r // 2)], fill=col_out, width=1)
    d.line([(cx - r + 2, cy), (cx + r - 2, cy)], fill=col_in, width=1)
    d.line([(cx, cy - r + 2), (cx, cy + r - 2)], fill=col_in, width=1)
    d.rectangle([cx - 1, cy - 1, cx + 1, cy + 1], fill=col_in)


def draw_shock_ring(im: Image.Image, cx: int, cy: int, rx: int, ry: int, col_out, col_in=WHITE_GLOW, width: int = 3, fill_rgba=None):
    d = ImageDraw.Draw(im)
    if fill_rgba is not None:
        d.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=fill_rgba)
    d.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], outline=col_out, width=width)
    if width >= 2 and rx > 4 and ry > 2:
        d.ellipse([cx - rx + 1, cy - ry + 1, cx + rx - 1, cy + ry - 1], outline=col_in, width=1)


def draw_slash_arc(im: Image.Image, cx: int, cy: int, rx: int, ry: int, deg0: float, deg1: float, col_outer, col_mid, col_core=WHITE_GLOW, thickness: int = 7):
    """Draws a sharp tapered pixel-art weapon slash smear arc."""
    d = ImageDraw.Draw(im)
    steps = 44
    pts_outer, pts_inner = [], []
    for i in range(steps + 1):
        t = i / steps
        ang = math.radians(deg0 + (deg1 - deg0) * t)
        taper = math.sin(t * math.pi)  # pointed ends, thick middle!
        th = max(1.0, thickness * taper)
        xo = cx + math.cos(ang) * rx
        yo = cy + math.sin(ang) * ry
        xi = cx + math.cos(ang) * max(2, rx - th * 1.45)
        yi = cy + math.sin(ang) * max(2, ry - th)
        pts_outer.append((int(round(xo)), int(round(yo))))
        pts_inner.append((int(round(xi)), int(round(yi))))
    poly = pts_outer + list(reversed(pts_inner))
    if len(poly) >= 3:
        d.polygon(poly, fill=col_outer)
    # Inner hot core band
    pts_c1, pts_c2 = [], []
    for i in range(2, steps - 1):
        t = i / steps
        ang = math.radians(deg0 + (deg1 - deg0) * t)
        taper = math.sin(t * math.pi)
        th = max(0.8, thickness * 0.48 * taper)
        pts_c1.append((int(round(cx + math.cos(ang) * (rx - 1))), int(round(cy + math.sin(ang) * (ry - 1)))))
        pts_c2.append((int(round(cx + math.cos(ang) * (rx - 1 - th * 1.3))), int(round(cy + math.sin(ang) * (ry - 1 - th)))))
    if len(pts_c1) >= 2:
        d.polygon(pts_c1 + list(reversed(pts_c2)), fill=col_mid)
        d.line(pts_c1, fill=col_core, width=1)


def draw_ground_cracks(d: ImageDraw.Draw, cx: int, cy: int, rad: int, col=OUTLINE, hi=GOLD_MD):
    for ang_d in (-150, -110, -45, 15, 75, 140):
        ang = math.radians(ang_d)
        x1 = int(cx + math.cos(ang) * rad * 0.55)
        y1 = int(cy + math.sin(ang) * rad * 0.24)
        x2 = int(cx + math.cos(ang + 0.16) * rad)
        y2 = int(cy + math.sin(ang + 0.16) * rad * 0.42)
        d.line([(cx, cy), (x1, y1), (x2, y2)], fill=col, width=2)
        d.line([(cx, cy), (x1, y1)], fill=hi, width=1)


def draw_stone_boulder(d: ImageDraw.Draw, cx: int, cy: int, r: int):
    pts = [(cx - r, cy), (cx - r // 2, cy - r), (cx + r // 2, cy - r + 1), (cx + r, cy), (cx + r // 2, cy + r), (cx - r // 2, cy + r - 1)]
    d.polygon(pts, fill=STONE_MD, outline=OUTLINE)
    d.polygon([(cx - r + 1, cy - 1), (cx - r // 2, cy - r + 1), (cx + r // 3, cy - r + 2), (cx, cy)], fill=STONE_HI)
    d.line([(cx - r // 2, cy + r - 1), (cx + r // 2, cy + r - 1)], fill=STONE_DK)


def draw_stone_pillar(d: ImageDraw.Draw, cx: int, base_y: int, w: int, h: int, glow=VIOLET_HI):
    x0, x1 = cx - w // 2, cx + w // 2
    y0 = base_y - h
    d.polygon([(x0, base_y), (x0 + 1, y0 + 2), (cx, y0), (x1 - 1, y0 + 2), (x1, base_y)], fill=STONE_MD, outline=OUTLINE)
    d.rectangle([x0 + 1, y0 + 3, cx, base_y - 1], fill=STONE_HI)
    d.line([(cx, y0 + 2), (cx, base_y - 2)], fill=glow, width=1)


# =============================================================================
# INTERNAL RIG DECOMPOSITION (FOR LIVE LIMB ARTICULATION INSIDE PATTERNS!)
# =============================================================================
from collections import deque

def remove_small_components(arr: np.ndarray, min_pixels: int = 14) -> np.ndarray:
    """Removes any tiny detached orphan pixel islands sheared off during limb segmentation/rotation."""
    out = arr.copy()
    fg = out[:, :, 3] > 0
    H, W = fg.shape
    vis = np.zeros_like(fg)
    for y in range(H):
        for x in range(W):
            if fg[y, x] and not vis[y, x]:
                q = deque([(y, x)]); vis[y, x] = True; pts = []
                while q:
                    cy, cx = q.popleft(); pts.append((cy, cx))
                    for ny, nx in ((cy-1,cx),(cy+1,cx),(cy,cx-1),(cy,cx+1)):
                        if 0 <= ny < H and 0 <= nx < W and fg[ny, nx] and not vis[ny, nx]:
                            vis[ny, nx] = True; q.append((ny, nx))
                if len(pts) < min_pixels:
                    for py, px in pts:
                        out[py, px] = (0, 0, 0, 0)
    return out


def fill_1px_shear_cracks(arr: np.ndarray) -> np.ndarray:
    """Seals any 1px internal transparent crack caused by nearest-neighbor limb rotation/translation."""
    out = arr.copy()
    for _ in range(2):
        a = (out[:, :, 3] > 0).astype(np.int32)
        h, w = a.shape
        c4 = np.zeros_like(a)
        c4[1:-1, 1:-1] = a[:-2, 1:-1] + a[2:, 1:-1] + a[1:-1, :-2] + a[1:-1, 2:]
        # Also catch horizontal 1px slit (both top & bottom opaque) or vertical 1px slit (both left & right opaque)
        v_slit = np.zeros_like(a, dtype=bool)
        v_slit[1:-1, :] = (a[:-2, :] == 1) & (a[2:, :] == 1)
        h_slit = np.zeros_like(a, dtype=bool)
        h_slit[:, 1:-1] = (a[:, :-2] == 1) & (a[:, 2:] == 1)
        holes = (a == 0) & ((c4 >= 3) | (v_slit & (c4 >= 2)) | (h_slit & (c4 >= 2)))
        hy, hx = np.where(holes)
        if len(hy) == 0:
            break
        for y, x in zip(hy, hx):
            for ny, nx in ((y - 1, x), (y + 1, x), (y, x - 1), (y, x + 1)):
                if 0 <= ny < h and 0 <= nx < w and out[ny, nx, 3] > 0:
                    out[y, x] = out[ny, nx]
                    break
    return out


def draw_arm_bridge(arr: np.ndarray, p0: tuple[int, int], p1: tuple[int, int], r: int = 3) -> np.ndarray:
    """Draws a crisp shaded porcelain/steel armored connector between shoulder/elbow and a shifted limb."""
    im = Image.fromarray(arr, "RGBA")
    d = ImageDraw.Draw(im)
    d.line([p0, p1], fill=OUTLINE, width=r * 2 + 2)
    d.line([p0, p1], fill=(194, 178, 172, 255), width=r * 2)
    d.line([(p0[0], p0[1] - 1), (p1[0], p1[1] - 1)], fill=(234, 220, 196, 255), width=max(1, r))
    return np.array(im)


def build_normal_rig(im: Image.Image, is_front: bool) -> dict:
    """
    Separates Stage 1 Normal (96x96) cleanly into intact, un-notched parts with ZERO leftover border strips:
      - Complete un-notched Greatshield (occluded top-right corner on BR fully reconstructed + zero border stuck on torso!)
      - Clean sculpted left arm reconstructed behind FR shield so shifting shield NEVER leaves a floating gap!
      - Clean right mace arm + shoulder socket overlap so overhead rotation NEVER tears!
    """
    arr = np.array(im.convert("RGBA"))
    H, W = arr.shape[:2]
    a = arr[:, :, 3] > 0

    IVORY_HI = (238, 222, 197, 255)
    IVORY_MD = (223, 208, 189, 255)
    IVORY_SH = (194, 178, 172, 255)
    IVORY_DK = (158, 144, 154, 255)
    STEEL_MD = (127, 114, 131, 255)
    STEEL_DK = (88, 78, 96, 255)
    GOLD_LT  = (225, 188, 122, 255)
    GOLD_MD  = (188, 136, 91, 255)
    GOLD_DK  = (132, 92, 62, 255)

    if is_front:
        mace_m   = a & poly_mask((H, W), [(15, 44), (35, 44), (34, 56), (31, 63), (28, 70), (28, 82), (15, 82)])
        shield_m = a & poly_mask((H, W), [(59, 40), (79, 43), (79, 66), (72, 77), (65, 73), (59, 61)])
        mace_piv = (33, 46)
        shld_piv = (67, 56)
        shld_sh  = (60, 48)
    else:
        mace_m   = a & poly_mask((H, W), [(61, 44), (79, 44), (79, 82), (65, 82), (65, 71), (61, 63), (60, 56)])
        # Include FULL right gold border of back shield (up to x=35) EXCEPT left pauldron & hip/gauntlet!
        pauldron_br = poly_mask((H, W), [(28, 34), (40, 34), (40, 48), (28, 48)])
        left_arm_br = poly_mask((H, W), [(27, 46), (35, 46), (35, 76), (31, 76), (31, 63), (26, 63)])
        shield_m = a & poly_mask((H, W), [(17, 38), (35, 42), (35, 64), (29, 75), (22, 74), (17, 64)]) & (~pauldron_br) & (~left_arm_br)
        mace_piv = (62, 46)
        shld_piv = (27, 56)
        shld_sh  = (33, 48)

    # Extract clean shield & completely reconstruct any occluded corner / arm stripe!
    shield_arr = np.zeros_like(arr)
    shield_arr[shield_m] = arr[shield_m]
    if not is_front:
        # Fill the occluded top-right corner & inner arm stripe on the BACK shield cleanly!
        s_im = Image.fromarray(shield_arr, "RGBA")
        sd = ImageDraw.Draw(s_im)
        # Complete top-right gold arch + brushed steel backing behind left pauldron & forearm
        sd.polygon([(25, 40), (34, 43), (34, 64), (24, 68), (23, 43)], fill=IVORY_DK)
        sd.polygon([(26, 42), (32, 44), (32, 62), (25, 65)], fill=STEEL_MD)
        sd.line([(28, 46), (28, 62)], fill=STEEL_DK, width=2)
        sd.rectangle([24, 53, 32, 55], fill=GOLD_DK)
        # Continuous crisp top & right gold border (zero notch!)
        sd.line([(26, 39), (34, 43), (34, 63), (29, 73)], fill=GOLD_MD, width=2)
        sd.line([(26, 39), (33, 43)], fill=GOLD_LT, width=1)
        shield_arr = np.array(s_im)
        shield_arr[shield_m] = arr[shield_m]
    shield_arr = add_outline(remove_small_components(shield_arr, 20))

    # Extract clean mace arm + solid armored gauntlet/deltoid core!
    # Keep exact native mace for 0-deg poses, and also build an outline-stripped core for RotSprite rotation
    # so narrow hand/wrist pixels NEVER get chewed up by diagonal outline rotation, then re-outlined crisply!
    mace_arr = np.zeros_like(arr)
    mace_arr[mace_m] = arr[mace_m]
    m_im = Image.fromarray(mace_arr, "RGBA")
    md = ImageDraw.Draw(m_im)
    md.ellipse([mace_piv[0] - 4, mace_piv[1] - 4, mace_piv[0] + 4, mace_piv[1] + 4], fill=IVORY_SH)
    md.ellipse([mace_piv[0] - 3, mace_piv[1] - 3, mace_piv[0] + 2, mace_piv[1] + 2], fill=IVORY_MD)
    md.ellipse([mace_piv[0] - 2, mace_piv[1] - 3, mace_piv[0] + 1, mace_piv[1]], fill=IVORY_HI)
    mace_arr = np.array(m_im)
    mace_arr[mace_m] = arr[mace_m]
    mace_arr = remove_small_components(mace_arr, 20)

    # Build solid outline-free mace core (with reinforced wrist/gauntlet hand block) for clean rotated frames
    mace_core = strip_outer_dark_outline(mace_arr)
    mc_im = Image.fromarray(mace_core, "RGBA")
    mcd = ImageDraw.Draw(mc_im)
    if is_front:
        # Reinforce gauntlet fist & wrist grip on FR (x=25..31, y=56..63) so -40°/-44° slam hand stays 100% solid & crisp!
        mcd.polygon([(26, 56), (32, 56), (31, 62), (25, 62)], fill=IVORY_SH)
        mcd.polygon([(27, 57), (31, 57), (30, 61), (26, 61)], fill=IVORY_MD)
        mcd.line([(26, 59), (31, 59)], fill=STEEL_DK, width=1)
        mcd.line([(28, 61), (26, 67)], fill=IVORY_MD, width=2)
    else:
        mcd.polygon([(63, 56), (69, 56), (70, 62), (64, 62)], fill=IVORY_SH)
        mcd.polygon([(64, 57), (68, 57), (69, 61), (65, 61)], fill=IVORY_MD)
        mcd.line([(64, 59), (69, 59)], fill=STEEL_DK, width=1)
        mcd.line([(67, 61), (69, 67)], fill=IVORY_MD, width=2)
    mace_core = fill_1px_shear_cracks(remove_small_components(np.array(mc_im), 20))

    # Keep full groin tabard attached to torso (never split onto legs!) & zero internal cut-line outline!
    tabard_m = poly_mask((H, W), [(42, 64), (53, 64), (53, 76), (42, 76)]) if is_front else np.zeros((H, W), dtype=bool)
    legs_m  = a & (np.arange(H)[:, None] >= 71) & (~mace_m) & (~shield_m) & (~tabard_m)
    torso_m = a & (~mace_m) & (~shield_m) & (~legs_m)
    torso_arr = np.zeros_like(arr)
    torso_arr[torso_m] = arr[torso_m]

    NAVY_DK = (36, 52, 86, 255)
    NAVY_MD = (50, 74, 118, 255)

    if is_front:
        # Strip any leftover shield top-edge overhang on FR torso (x>=63, y<=44)
        torso_arr[38:45, 63:] = 0

        # Extract BOTH flexing shoulder pauldrons so shoulder armor tilts naturally with arm & shield motion!
        pm_m = (torso_arr[:, :, 3] > 0) & poly_mask((H, W), [(25, 30), (41, 30), (41, 46), (25, 46)])
        pauldron_m = np.zeros_like(arr)
        pauldron_m[pm_m] = torso_arr[pm_m]
        pauldron_m_piv = (38, 39)

        # Reconstruct FULL sculpted left (shield-side) pauldron so lowering/shifting shield NEVER exposes an empty shoulder!
        ps_orig_m = (torso_arr[:, :, 3] > 0) & poly_mask((H, W), [(54, 31), (68, 31), (68, 47), (54, 47)])
        pauldron_s = np.zeros_like(arr)
        ys_p, xs_p = np.where(pm_m)
        for y, x in zip(ys_p, xs_p):
            # Mirror right pauldron across torso center with 3/4 perspective foreshortening (~0.84x)
            nx = int(round(55 + (40 - x) * 0.84))
            ny = y + 1
            if 54 <= nx < 69 and 31 <= ny < 48:
                pauldron_s[ny, nx] = pauldron_m[y, x]
        pauldron_s = fill_1px_shear_cracks(pauldron_s)
        # Preserve original visible left pauldron pixels crisply on top
        pauldron_s[ps_orig_m] = torso_arr[ps_orig_m]
        pauldron_s = add_outline(remove_small_components(pauldron_s, 15))
        pauldron_s_piv = (56, 39)

        # Remove outer pauldron wings from static torso (prevents double-pauldron ghost when tilting!)
        # and paint solid inner shoulder/collar armor underneath so tilting NEVER creates a gap!
        torso_arr[30:46, 25:38] = 0
        torso_arr[31:46, 58:68] = 0
        t_im = Image.fromarray(torso_arr, "RGBA")
        td = ImageDraw.Draw(t_im)
        # Solid right & left inner shoulder/collar sockets under pauldrons
        td.ellipse([33, 36, 42, 46], fill=NAVY_DK, outline=OUTLINE)
        td.ellipse([34, 37, 41, 44], fill=IVORY_SH)
        td.ellipse([54, 36, 65, 48], fill=NAVY_DK, outline=OUTLINE)
        td.ellipse([55, 38, 64, 47], fill=IVORY_SH)
        # Solid armored left upper-arm + armpit extending right up into the left shoulder socket (ZERO hollow gap above shield!)
        td.polygon([(55, 41), (67, 42), (68, 56), (64, 62), (55, 62)], fill=IVORY_SH, outline=OUTLINE)
        td.polygon([(57, 43), (65, 44), (66, 55), (58, 56)], fill=IVORY_MD)
        td.line([(56, 45), (56, 59)], fill=NAVY_DK, width=2)
        torso_arr = np.array(t_im)
        # Keep original crisp chest/collar/neck pixels strictly on top
        chest_keep = torso_m & poly_mask((H, W), [(38, 22), (57, 22), (57, 76), (38, 76)])
        torso_arr[chest_keep] = arr[chest_keep]

        # Mirror sculpted right forearm cleanly behind where the shield sits so shifting shield reveals a real arm!
        r_arm = a & poly_mask((H, W), [(24, 44), (35, 44), (34, 55), (31, 62), (24, 62)])
        ys, xs = np.where(r_arm)
        l_arm = np.zeros_like(arr)
        for y, x in zip(ys, xs):
            nx = int(round(94 - x))
            if 57 <= nx < W:
                l_arm[y, nx] = arr[y, x]
        torso_arr = composite_over(torso_arr, remove_small_components(l_arm, 15))
    else:
        # Strip ANY remaining 1-2px brown shield-border column at x=34..37, y=46..68 on BR torso!
        for y in range(46, 68):
            for x in range(34, 38):
                r, g, b, al = torso_arr[y, x]
                if al > 0 and int(r) > int(b) + 25 and int(r) > 130:
                    torso_arr[y, x] = (0, 0, 0, 0)
        # Strip dangling dark outline pixels under BR right armpit (x=58..65, y=47..70)
        for y in range(47, 70):
            for x in range(58, 65):
                r, g, b, al = torso_arr[y, x]
                if al > 0 and int(r) < 85 and int(g) < 85 and int(b) < 95:
                    torso_arr[y, x] = (0, 0, 0, 0)

        # Extract BOTH flexing shoulder pauldrons on BR too!
        pm_m = (torso_arr[:, :, 3] > 0) & poly_mask((H, W), [(53, 30), (69, 30), (69, 46), (53, 46)])
        pauldron_m = np.zeros_like(arr)
        pauldron_m[pm_m] = torso_arr[pm_m]
        pauldron_m_piv = (56, 39)

        ps_m = (torso_arr[:, :, 3] > 0) & poly_mask((H, W), [(27, 32), (41, 32), (41, 46), (27, 46)])
        pauldron_s = np.zeros_like(arr)
        pauldron_s[ps_m] = torso_arr[ps_m]
        pauldron_s_piv = (39, 39)

        # Remove outer pauldron wings from static BR torso & fill clean back-shoulder sockets underneath
        torso_arr[30:46, 57:70] = 0
        torso_arr[32:46, 27:36] = 0
        t_im = Image.fromarray(torso_arr, "RGBA")
        td = ImageDraw.Draw(t_im)
        td.ellipse([54, 36, 63, 46], fill=IVORY_SH, outline=OUTLINE)
        td.ellipse([32, 36, 41, 46], fill=IVORY_SH, outline=OUTLINE)
        torso_arr = np.array(t_im)
        back_keep = torso_m & poly_mask((H, W), [(37, 22), (56, 22), (56, 76), (37, 76)])
        torso_arr[back_keep] = arr[back_keep]

    # No add_outline on torso/legs internal waist cut (final sprite gets unified add_outline in render_normal_pose!)
    legs_arr = remove_small_components(np.where(legs_m[:, :, None], arr, 0).astype(np.uint8), 15)
    torso_arr = remove_small_components(torso_arr, 20)

    return {
        "full": arr, "legs": legs_arr, "torso": torso_arr,
        "pauldron_m": remove_small_components(pauldron_m, 15),
        "pauldron_s": remove_small_components(pauldron_s, 15),
        "pauldron_m_piv": pauldron_m_piv,
        "pauldron_s_piv": pauldron_s_piv,
        "mace": mace_arr, "mace_core": mace_core, "shield": shield_arr,
        "mace_piv": mace_piv, "shld_piv": shld_piv, "shld_sh": shld_sh,
        "is_front": is_front,
    }


def render_normal_pose(
    rig: dict,
    body_dx: int = 0, body_dy: int = 0,
    torso_dy: int = 0,
    mace_deg: float = 0.0, mace_dx: int = 0, mace_dy: int = 0,
    shld_deg: float = 0.0, shld_dx: int = 0, shld_dy: int = 0,
    kneel: bool = False,
    core_glow: tuple[int, int, int] | None = None,
    glow_amt: float = 0.0,
) -> np.ndarray:
    """Renders Stage 1 Normal at 128x128 with flexing pauldrons, solid shoulders, RotSprite rotation & exact depth!"""
    is_f = rig["is_front"]
    sgn = 1.0 if is_f else -1.0
    mx, my = rig["mace_piv"]
    sx, sy = rig["shld_piv"]
    ssx, ssy = rig["shld_sh"]
    pmx, pmy = rig["pauldron_m_piv"]
    psx, psy = rig["pauldron_s_piv"]

    # Keep shoulder pivots anatomically seated inside their sockets (NEVER rip arm 6px out of shoulder!)
    mace_dx = max(-2, min(3, mace_dx))
    mace_dy = max(-3, min(2, mace_dy))
    shld_dx = max(-4, min(5, shld_dx))
    shld_dy = max(-3, min(3, shld_dy))
    eff_tdy = torso_dy + (5 if kneel else 0)

    # Flex BOTH pauldrons naturally in response to arm raise/slam & shield tilt!
    pm_deg = max(-18.0, min(38.0, mace_deg * 0.36))
    pm_dy = -2 if mace_deg >= 85 else (-1 if mace_deg >= 40 else (1 if mace_deg <= -30 else 0))
    # Positive ps_deg tilts FR shield-side pauldron DOWNWARD when shield tilts/drops forward (shld_deg > 0)
    ps_deg = max(-14.0, min(16.0, shld_deg * 0.55 + shld_dy * 1.8))
    ps_dy = -1 if shld_dy <= -2 else (1 if shld_dy >= 2 else 0)

    legs = rig["legs"].copy()
    if eff_tdy < 0:
        # Bridge waist/thigh upward smoothly so rising torso NEVER creates a 1px crack above legs!
        top_legs = legs.copy()
        top_legs[75:, :] = 0
        legs = composite_over(legs, shift_part(top_legs, 0, eff_tdy))

    torso = shift_part(rig["torso"], 0, eff_tdy)
    pauldron_m = rotate_nearest(rig["pauldron_m"], pmx, pmy, sgn * pm_deg, 0, eff_tdy + pm_dy)
    pauldron_s = rotate_nearest(rig["pauldron_s"], psx, psy, sgn * ps_deg, 0, eff_tdy + ps_dy)
    if abs(mace_deg) >= 0.5:
        # Rotate outline-free solid arm/gauntlet/mace core via RotSprite, then apply ONE razor-crisp 1px limb outline!
        mace = rotate_nearest(rig["mace_core"], mx, my, sgn * mace_deg, mace_dx, mace_dy + eff_tdy)
        mace = add_limb_outline(mace, skip_center=(mx + mace_dx, my + mace_dy + eff_tdy - 2), skip_r=4.2)
    else:
        mace = shift_part(rig["mace"], mace_dx, mace_dy + eff_tdy)
        mace = add_limb_outline(mace, skip_center=(mx + mace_dx, my + mace_dy + eff_tdy - 2), skip_r=4.2)
    # Keep rotated pauldrons crisply outlined along their outer/lower rims too
    if abs(pm_deg) >= 0.5:
        pauldron_m = add_limb_outline(pauldron_m, skip_center=(pmx + (2 if is_f else -2), pmy + eff_tdy + pm_dy), skip_r=3.5)
    if abs(ps_deg) >= 0.5:
        pauldron_s = add_limb_outline(pauldron_s, skip_center=(psx + (-2 if is_f else 2), psy + eff_tdy + ps_dy), skip_r=3.5)
    shld = rotate_nearest(rig["shield"], sx, sy, sgn * shld_deg, shld_dx, shld_dy + eff_tdy)

    # Only bridge shield grip when shield thrusts noticeably forward (arm stays seated directly under pauldron!)
    shld_conn = np.zeros_like(rig["full"])
    if abs(shld_dx) >= 3 or abs(shld_dy) >= 3:
        shld_conn = draw_arm_bridge(shld_conn, (ssx, ssy + eff_tdy), (sx + shld_dx - (4 if is_f else -4), sy + shld_dy + eff_tdy), r=3)

    if core_glow is not None and glow_amt > 0:
        torso = tint_glow(torso, core_glow, glow_amt)
        pauldron_m = tint_glow(pauldron_m, core_glow, glow_amt)
        pauldron_s = tint_glow(pauldron_s, core_glow, glow_amt)

    c = np.zeros_like(rig["full"])
    c = composite_over(c, legs)
    c = composite_over(c, shld_conn)
    if is_f:
        if mace_deg < 0:
            # Forward / downward swing: right arm & mace pass IN FRONT of torso/legs, capped by flexing right pauldron!
            c = composite_over(c, torso)
            c = composite_over(c, pauldron_s)
            c = composite_over(c, mace)
            c = composite_over(c, pauldron_m)
            c = composite_over(c, shld)
        else:
            # Neutral / overhead windup: arm tucks cleanly beneath flexing right pauldron!
            c = composite_over(c, mace)
            c = composite_over(c, torso)
            c = composite_over(c, pauldron_m)
            c = composite_over(c, pauldron_s)
            c = composite_over(c, shld)
    else:
        c = composite_over(c, shld)
        c = composite_over(c, mace)
        c = composite_over(c, torso)
        c = composite_over(c, pauldron_m)
        c = composite_over(c, pauldron_s)

    c = add_outline(fill_1px_shear_cracks(remove_small_components(c, 12)))
    return place_on_pat(c, 48, 86, NORM_PAT_SZ, NORM_PX, NORM_PY, body_dx, body_dy)


def build_hard_rig(im: Image.Image, is_front: bool) -> dict:
    """Separates Stage 1 Hard Gargoyle (128x128) cleanly with full wing capture, elbow caps & zero cut-lines!"""
    arr = np.array(im.convert("RGBA"))
    H, W = arr.shape[:2]
    a = arr[:, :, 3] > 0

    # Tight body contour so 100% of wing outlines & tips belong to lw_m/rw_m (zero ghost arcs/feathers on torso!)
    body_keep = poly_mask((H, W), [
        (50, 44), (78, 44), (82, 54), (92, 56), (92, 75), (108, 81),
        (108, 122), (28, 122), (28, 75), (37, 72), (37, 56), (47, 54)
    ])
    lw_m = a & poly_mask((H, W), [(8, 22), (59, 22), (59, 55), (37, 56), (34, 83), (8, 83)]) & (~body_keep)
    rw_m = a & poly_mask((H, W), [(76, 22), (122, 22), (122, 84), (93, 84), (91, 56), (76, 55)]) & (~body_keep)

    # Direction-exact forearm/gauntlet polygons (stops cleanly at y=100 on BR so zero left-shin pixels are ever captured!)
    if is_front:
        la_m = a & poly_mask((H, W), [(28, 73), (48, 73), (48, 95), (46, 108), (28, 108)]) & (~lw_m)
        ra_m = a & poly_mask((H, W), [(85, 74), (100, 74), (108, 84), (108, 106), (88, 106), (84, 90)]) & (~rw_m)
        lapiv, rapiv = (41, 75), (91, 76)
    else:
        la_m = a & poly_mask((H, W), [(28, 74), (48, 74), (47, 92), (45, 100), (28, 100)]) & (~lw_m)
        ra_m = a & poly_mask((H, W), [(82, 75), (99, 75), (106, 86), (106, 105), (86, 105), (82, 92)]) & (~rw_m)
        lapiv, rapiv = (40, 76), (89, 78)

    # Keep full blue groin tabard on torso (never split across legs!) & omit internal waist cut-line outline!
    tabard_h = poly_mask((H, W), [(57, 84), (73, 84), (73, 106), (57, 106)])
    legs_m = a & (np.arange(H)[:, None] >= 96) & (~la_m) & (~ra_m) & (~tabard_h)
    torso_m = a & (~lw_m) & (~rw_m) & (~la_m) & (~ra_m) & (~legs_m)

    def _clean_part(m, min_px=25, outline=True):
        p = np.zeros_like(arr); p[m] = arr[m]
        p = remove_small_components(p, min_px)
        return add_outline(p) if outline else p

    la = _clean_part(la_m, 40, outline=True)
    ra = _clean_part(ra_m, 40, outline=True)
    # Stamp solid armored elbow ball-joint caps onto forearms so rotation NEVER creates a gap!
    for arm_arr, piv in ((la, lapiv), (ra, rapiv)):
        aim = Image.fromarray(arm_arr, "RGBA")
        ad = ImageDraw.Draw(aim)
        ad.ellipse([piv[0] - 5, piv[1] - 5, piv[0] + 5, piv[1] + 5], fill=(214, 198, 186, 255), outline=OUTLINE)
        ad.ellipse([piv[0] - 3, piv[1] - 3, piv[0] + 2, piv[1] + 2], fill=(238, 226, 206, 255))
        arm_arr[:, :, :] = np.array(aim)

    return {
        "full": arr,
        "legs": _clean_part(legs_m, 25, outline=False),
        "torso": _clean_part(torso_m, 30, outline=False),
        "lw": _clean_part(lw_m, 40, outline=True),
        "rw": _clean_part(rw_m, 40, outline=True),
        "la": la, "ra": ra,
        "lpiv": (51, 52), "rpiv": (81, 52), "lapiv": lapiv, "rapiv": rapiv,
        "is_front": is_front,
    }


def render_hard_pose(
    rig: dict,
    body_dx: int = 0, body_dy: int = 0,
    torso_dy: int = 0,
    lw_deg: float = 0.0, rw_deg: float = 0.0,
    la_deg: float = 0.0, ra_deg: float = 0.0,
    glow_rgb: tuple[int, int, int] | None = None,
    glow_amt: float = 0.0,
) -> np.ndarray:
    """Renders Stage 1 Hard Gargoyle on 160x160 with seamless elbow/waist joints & zero floating specks!"""
    lw = rotate_nearest(rig["lw"], *rig["lpiv"], +lw_deg, 0, torso_dy)
    rw = rotate_nearest(rig["rw"], *rig["rpiv"], -rw_deg, 0, torso_dy)
    la = rotate_nearest(rig["la"], *rig["lapiv"], +la_deg, 0, torso_dy)
    ra = rotate_nearest(rig["ra"], *rig["rapiv"], -ra_deg, 0, torso_dy)
    torso = shift_part(rig["torso"], 0, torso_dy)
    legs = rig["legs"].copy()
    if torso_dy < 0:
        top_legs = legs.copy()
        top_legs[101:, :] = 0
        legs = composite_over(legs, shift_part(top_legs, 0, torso_dy))

    c = np.zeros_like(rig["full"])
    c = composite_over(c, lw)
    c = composite_over(c, rw)
    c = composite_over(c, legs)
    c = composite_over(c, torso)
    c = composite_over(c, la)
    c = composite_over(c, ra)
    c = add_outline(fill_1px_shear_cracks(remove_small_components(c, 16)))
    if glow_rgb is not None and glow_amt > 0:
        c = tint_glow(c, glow_rgb, glow_amt)
    return place_on_pat(c, 64, 118, HARD_PAT_SZ, HARD_PX, HARD_PY, body_dx, body_dy)


# =============================================================================
# ALL 9 OFFICIAL STAGE 1 NORMAL PATTERNS (128x128, 6F each)
# =============================================================================
def gen_normal_patterns(rig_fr: dict, rig_br: dict) -> list[dict]:
    patterns = []

    def make_4dir(fn):
        fr_fs = fn(rig_fr)
        br_fs = fn(rig_br)
        return {
            "front_right": fr_fs,
            "front_left":  [im.transpose(Image.Transpose.FLIP_LEFT_RIGHT) for im in fr_fs],
            "back_left":   [im.transpose(Image.Transpose.FLIP_LEFT_RIGHT) for im in br_fs],
            "back_right":  br_fs,
        }

    # 1. 침입자 징벌 (Punishment): Overhead mace raise -> violent vertical slam!
    def p_punishment(rig):
        is_f = rig["is_front"]
        specs = [
            (0,  0, -1, +55, 0, -1, -6, 0, -2),                    # F0: raise mace high + flexing pauldron
            (-2, 0, -2, +106, 1 if is_f else -1, -2, -10, 0, -2),  # F1: max overhead + flexing pauldron + target glint
            (4,  0,  3, -40, 2 if is_f else -2,  2, +8, 2 if is_f else -2, 2), # F2: VIOLENT SLAM (arm seated cleanly in shoulder!)
            (3,  0,  4, -44, 2 if is_f else -2,  2, +6, 2 if is_f else -2, 2), # F3: impact shockwave
            (1,  0,  2, -14, 1 if is_f else -1,  1, +2, 0, 1),     # F4: lift mace
            (0,  0,  0,   0, 0, 0,   0, 0, 0),                     # F5: ready
        ]
        out = []
        for fi, (bdx, bdy, tdy, md, mdx, mdy, sd, sdx, sdy) in enumerate(specs):
            fr = Image.new("RGBA", (NORM_PAT_SZ, NORM_PAT_SZ), (0, 0, 0, 0))
            draw_shadow(fr, NORM_PX + bdx, NORM_PY + 2, 26, 7)
            d = ImageDraw.Draw(fr)
            ix = NORM_PX + (18 if is_f else -18)
            if fi == 1:
                draw_shock_ring(fr, ix, NORM_PY + 2, 16, 6, CRIMSON_HI, GOLD_HI, 2)
            elif fi in (2, 3):
                rad = 24 if fi == 2 else 30
                draw_shock_ring(fr, ix, NORM_PY + 2, rad, rad // 3, CRIMSON_HI if fi == 2 else GOLD_MD, WHITE_GLOW, 3)
                draw_ground_cracks(d, ix, NORM_PY + 2, rad - 2, OUTLINE, GOLD_HI)
            pose = render_normal_pose(rig, bdx, bdy, tdy, md, mdx, mdy, sd, sdx, sdy, core_glow=CRIMSON_HI if fi == 1 else None, glow_amt=0.14 if fi == 1 else 0)
            fr.alpha_composite(Image.fromarray(pose, "RGBA"))
            d = ImageDraw.Draw(fr)
            if fi == 1:
                draw_star(d, NORM_PX + (-14 if is_f else 14), NORM_PY - 64, 9, CRIMSON_HI, WHITE_GLOW)
            elif fi == 2:
                draw_slash_arc(fr, NORM_PX + (4 if is_f else -4), NORM_PY - 26, 36, 40, -100 if is_f else -80, 25 if is_f else -205, GOLD_MD, GOLD_HI, WHITE_GLOW, 8)
                draw_star(d, ix, NORM_PY - 2, 10, GOLD_HI, WHITE_GLOW)
            out.append(fr)
        return out

    # 2. 돌봉 휩쓸기 (Sweep): Deep backswing -> huge 180° horizontal cleave arc!
    def p_sweep(rig):
        is_f = rig["is_front"]
        specs = [
            (-3, 0,  0, +42, -1 if is_f else 1, -1, -8, -2 if is_f else 2, 0),
            (-5, 0,  1, +72, -2 if is_f else 2, -2, -12, -3 if is_f else 3, 0),
            (5,  0,  2, -56,  3 if is_f else -3, 1, +14, 3 if is_f else -3, 1),
            (4,  0,  2, -38,  2 if is_f else -2, 1, +10, 2 if is_f else -2, 1),
            (1,  0,  1, -12,  1 if is_f else -1, 0, +4,  0, 0),
            (0,  0,  0,   0,  0, 0, 0, 0, 0),
        ]
        out = []
        for fi, (bdx, bdy, tdy, md, mdx, mdy, sd, sdx, sdy) in enumerate(specs):
            fr = Image.new("RGBA", (NORM_PAT_SZ, NORM_PAT_SZ), (0, 0, 0, 0))
            draw_shadow(fr, NORM_PX + bdx, NORM_PY + 2, 27, 7)
            pose = render_normal_pose(rig, bdx, bdy, tdy, md, mdx, mdy, sd, sdx, sdy)
            fr.alpha_composite(Image.fromarray(pose, "RGBA"))
            d = ImageDraw.Draw(fr)
            if fi == 1:
                draw_star(d, NORM_PX + (-28 if is_f else 28), NORM_PY - 28, 8, GOLD_HI, WHITE_GLOW)
            elif fi == 2:
                draw_slash_arc(fr, NORM_PX + (2 if is_f else -2), NORM_PY - 22, 48, 20, -15 if is_f else 195, 175 if is_f else 5, GOLD_DK, GOLD_HI, WHITE_GLOW, 10)
            elif fi == 3:
                draw_slash_arc(fr, NORM_PX + (4 if is_f else -4), NORM_PY - 20, 44, 18, 20 if is_f else 160, 170 if is_f else 10, GOLD_MD, GOLD_HI, WHITE_GLOW, 6)
            out.append(fr)
        return out

    # 3. 석편 낙하 (FallingStone): Skyward mace summon -> falling boulders raining down!
    def p_falling_stone(rig):
        is_f = rig["is_front"]
        specs = [
            (0, 0, -1, +65, 0, -4, -6, 0, -2),
            (0, 0, -2, +115, 0, -8, -10, 0, -4),
            (0, 0,  2, +95, 0, -6,  4, 0,  2),
            (0, 0,  3, +20, 0,  0,  4, 0,  2),
            (0, 0,  1,  +6, 0,  0,  1, 0,  0),
            (0, 0,  0,   0, 0,  0,  0, 0,  0),
        ]
        out = []
        for fi, (bdx, bdy, tdy, md, mdx, mdy, sd, sdx, sdy) in enumerate(specs):
            fr = Image.new("RGBA", (NORM_PAT_SZ, NORM_PAT_SZ), (0, 0, 0, 0))
            draw_shadow(fr, NORM_PX, NORM_PY + 2, 26, 7)
            if fi in (1, 2):
                draw_shock_ring(fr, NORM_PX, NORM_PY + 2, 34, 11, GOLD_MD, GOLD_HI, 2)
            pose = render_normal_pose(rig, bdx, bdy, tdy, md, mdx, mdy, sd, sdx, sdy, core_glow=GOLD_HI if fi in (1, 2) else None, glow_amt=0.14 if fi in (1, 2) else 0)
            fr.alpha_composite(Image.fromarray(pose, "RGBA"))
            d = ImageDraw.Draw(fr)
            if fi == 1:
                draw_star(d, NORM_PX + (-10 if is_f else 10), NORM_PY - 74, 9, GOLD_HI, WHITE_GLOW)
            elif fi == 2:
                # Falling boulders descending from sky!
                for bx, by, br in [(22, 36, 6), (104, 28, 7), (38, 18, 5), (92, 46, 6)]:
                    d.line([(bx, max(2, by - 16)), (bx, by - br)], fill=GOLD_HI, width=1)
                    draw_stone_boulder(d, bx, by, br)
            elif fi == 3:
                # Boulders impacting around plaza!
                for bx, by, br in [(22, NORM_PY - 4, 6), (104, NORM_PY - 6, 7), (92, NORM_PY + 4, 5)]:
                    draw_shock_ring(fr, bx, by + br, br + 6, 4, GOLD_MD, WHITE_GLOW, 2)
                    draw_stone_boulder(d, bx, by, br)
            elif fi == 4:
                for bx, by in [(22, NORM_PY), (104, NORM_PY - 2)]:
                    d.ellipse([bx - 8, by - 3, bx + 8, by + 3], fill=DUST_MD)
            out.append(fr)
        return out

    # 4. 광장 내려찍기 (PlazaSlam): Airborne leap -> meteor slam -> 8m circular shockwave!
    def p_plaza_slam(rig):
        is_f = rig["is_front"]
        specs = [
            (0,   0,  3, +35, 0, -2, -6, 0, -2),   # F0: crouch coil
            (0, -16, -2, +105, 0, -6, -14, 0, -4), # F1: AIRBORNE APEX!
            (0,   2,  5, -36, 4 if is_f else -4, 6, +10, 0, 4), # F2: METEOR SLAM!
            (0,   2,  4, -40, 4 if is_f else -4, 6,  +8, 0, 3), # F3: Expanding 8m wave!
            (0,   0,  2, -12, 0, 2,  +2, 0, 1),    # F4: Stand up
            (0,   0,  0,   0, 0, 0,   0, 0, 0),    # F5: Ready
        ]
        out = []
        for fi, (bdx, bdy, tdy, md, mdx, mdy, sd, sdx, sdy) in enumerate(specs):
            fr = Image.new("RGBA", (NORM_PAT_SZ, NORM_PAT_SZ), (0, 0, 0, 0))
            sh_r = 16 if fi == 1 else 28
            draw_shadow(fr, NORM_PX, NORM_PY + 2, sh_r, 5 if fi == 1 else 8)
            d = ImageDraw.Draw(fr)
            if fi == 2:
                draw_shock_ring(fr, NORM_PX, NORM_PY + 2, 42, 14, GOLD_HI, WHITE_GLOW, 3, fill_rgba=(245, 200, 96, 48))
                draw_ground_cracks(d, NORM_PX, NORM_PY + 2, 36, OUTLINE, GOLD_HI)
            elif fi == 3:
                draw_shock_ring(fr, NORM_PX, NORM_PY + 2, 56, 18, GOLD_MD, GOLD_HI, 3)
                draw_shock_ring(fr, NORM_PX, NORM_PY + 2, 34, 11, WHITE_GLOW, GOLD_HI, 1)
                draw_ground_cracks(d, NORM_PX, NORM_PY + 2, 44, OUTLINE, GOLD_MD)
            pose = render_normal_pose(rig, bdx, bdy, tdy, md, mdx, mdy, sd, sdx, sdy)
            fr.alpha_composite(Image.fromarray(pose, "RGBA"))
            d = ImageDraw.Draw(fr)
            if fi == 2:
                for rx, ry in [(26, NORM_PY - 14), (102, NORM_PY - 16), (40, NORM_PY - 26), (88, NORM_PY - 22)]:
                    draw_stone_boulder(d, rx, ry, 4)
            out.append(fr)
        return out

    # 5. 성문 쇄도 (GateCharge): Shield-forward bull charge with GOLDEN COUNTER GLINT (F1)!
    def p_gate_charge(rig):
        is_f = rig["is_front"]
        fwd = 1 if is_f else -1
        specs = [
            (-4 * fwd, 0,  2, -16, -2 * fwd, 1, -6,  4 * fwd, -2), # F0: lower shield brace
            (-6 * fwd, 0,  3, -24, -3 * fwd, 2, -8,  6 * fwd, -3), # F1: COUNTER WINDOW GOLD GLINT!
            (10 * fwd, -1, 3, -30, -4 * fwd, 2, +6, 10 * fwd, -1), # F2: HIGH-SPEED CHARGE!
            (14 * fwd,  0, 3, -32, -4 * fwd, 2, +8, 11 * fwd,  0), # F3: FULL CHARGE IMPACT!
            (6  * fwd,  0, 2, -12, -1 * fwd, 1, +4,  4 * fwd,  1), # F4: heavy skid halt
            (0,         0, 0,   0,  0,       0,  0,  0,        0), # F5: ready
        ]
        out = []
        for fi, (bdx, bdy, tdy, md, mdx, mdy, sd, sdx, sdy) in enumerate(specs):
            fr = Image.new("RGBA", (NORM_PAT_SZ, NORM_PAT_SZ), (0, 0, 0, 0))
            draw_shadow(fr, NORM_PX + bdx, NORM_PY + 2, 28, 7)
            d = ImageDraw.Draw(fr)
            if fi in (2, 3):
                # Horizontal charge speedlines trailing behind!
                for ly in (NORM_PY - 46, NORM_PY - 30, NORM_PY - 16, NORM_PY - 4):
                    x_tail = NORM_PX + bdx - fwd * 54
                    x_head = NORM_PX + bdx - fwd * 14
                    d.line([(x_tail, ly), (x_head, ly)], fill=GOLD_HI if ly % 4 == 0 else WHITE_GLOW, width=2)
                d.ellipse([NORM_PX + bdx - fwd * 30 - 10, NORM_PY - 6, NORM_PX + bdx - fwd * 30 + 10, NORM_PY + 6], fill=DUST_LT)
            pose = render_normal_pose(rig, bdx, bdy, tdy, md, mdx, mdy, sd, sdx, sdy, core_glow=GOLD_HI if fi == 1 else None, glow_amt=0.22 if fi == 1 else 0)
            fr.alpha_composite(Image.fromarray(pose, "RGBA"))
            d = ImageDraw.Draw(fr)
            if fi == 1:
                # Iconic golden Counter-Window star on chest/shield!
                draw_star(d, NORM_PX + bdx + fwd * 8, NORM_PY - 36, 13, GOLD_MD, WHITE_GLOW)
            elif fi == 3:
                draw_star(d, NORM_PX + bdx + fwd * 28, NORM_PY - 26, 10, GOLD_HI, WHITE_GLOW)
            out.append(fr)
        return out

    # 6. 방패 공명 (Resonance): Plants greatshield -> pulsing concentric golden resonance rings!
    def p_resonance(rig):
        is_f = rig["is_front"]
        fwd = 1 if is_f else -1
        specs = [
            (0, 0,  0, +10, 0, 0, -8,  2 * fwd, -3),
            (0, 0,  2,  +5, 0, 1, +2,  4 * fwd,  4),  # plant shield into ground
            (0, 0,  2,  +5, 0, 1, +2,  4 * fwd,  5),  # ring wave 1
            (0, 0,  1,  +5, 0, 1, +2,  4 * fwd,  5),  # ring wave 2
            (0, 0,  1,  +4, 0, 0,  0,  2 * fwd,  2),  # ring wave 3
            (0, 0,  0,   0, 0, 0,  0,  0,        0),
        ]
        out = []
        for fi, (bdx, bdy, tdy, md, mdx, mdy, sd, sdx, sdy) in enumerate(specs):
            fr = Image.new("RGBA", (NORM_PAT_SZ, NORM_PAT_SZ), (0, 0, 0, 0))
            draw_shadow(fr, NORM_PX, NORM_PY + 2, 26, 7)
            if fi in (2, 3, 4):
                r1 = 22 + (fi - 2) * 14
                draw_shock_ring(fr, NORM_PX, NORM_PY + 2, r1, r1 // 3, GOLD_HI, WHITE_GLOW, 3, fill_rgba=(250, 212, 92, 42 if fi == 2 else 22))
                if fi >= 3:
                    r2 = r1 - 16
                    draw_shock_ring(fr, NORM_PX, NORM_PY + 2, r2, r2 // 3, GOLD_MD, GOLD_HI, 2)
            pose = render_normal_pose(rig, bdx, bdy, tdy, md, mdx, mdy, sd, sdx, sdy, core_glow=GOLD_HI if fi in (2, 3) else None, glow_amt=0.18 if fi in (2, 3) else 0)
            fr.alpha_composite(Image.fromarray(pose, "RGBA"))
            d = ImageDraw.Draw(fr)
            if fi in (2, 3):
                sx = NORM_PX + fwd * 22
                draw_star(d, sx, NORM_PY - 30, 9 if fi == 2 else 7, GOLD_HI, WHITE_GLOW)
            out.append(fr)
        return out

    # 7. 방패 충격파 (ShieldPush): Blue-gold shield charge -> forward bash + CROSS (+) ground shockwave!
    def p_shield_push(rig):
        is_f = rig["is_front"]
        fwd = 1 if is_f else -1
        specs = [
            (-2 * fwd, 0, 1, -8,  0, 0, -10, -2 * fwd, -3),
            (-3 * fwd, 0, 2, -12, 0, 0, -12, -3 * fwd, -4),
            ( 5 * fwd, 0, 2, -18, 0, 1,  +8,  9 * fwd,  0),  # SHIELD BASH + CROSS WAVE!
            ( 4 * fwd, 0, 2, -14, 0, 1,  +6,  8 * fwd,  1),
            ( 1 * fwd, 0, 1,  -6, 0, 0,  +2,  3 * fwd,  0),
            ( 0,       0, 0,   0, 0, 0,   0,  0,        0),
        ]
        out = []
        for fi, (bdx, bdy, tdy, md, mdx, mdy, sd, sdx, sdy) in enumerate(specs):
            fr = Image.new("RGBA", (NORM_PAT_SZ, NORM_PAT_SZ), (0, 0, 0, 0))
            draw_shadow(fr, NORM_PX + bdx, NORM_PY + 2, 26, 7)
            d = ImageDraw.Draw(fr)
            if fi in (2, 3):
                # Cross-shaped (+) shockwave matching BossGuardianNormal.cs ShieldPush!
                arm = 44 if fi == 2 else 54
                w_c = 6 if fi == 2 else 4
                cx, cy = NORM_PX + bdx, NORM_PY + 2
                d.line([(cx - arm, cy), (cx + arm, cy)], fill=BLUE_DEEP, width=w_c + 2)
                d.line([(cx - arm, cy), (cx + arm, cy)], fill=BLUE_GLOW, width=w_c)
                d.line([(cx, cy - arm // 3), (cx, cy + arm // 3)], fill=BLUE_DEEP, width=w_c + 2)
                d.line([(cx, cy - arm // 3), (cx, cy + arm // 3)], fill=BLUE_GLOW, width=w_c)
                d.line([(cx - arm + 4, cy), (cx + arm - 4, cy)], fill=WHITE_GLOW, width=1)
            pose = render_normal_pose(rig, bdx, bdy, tdy, md, mdx, mdy, sd, sdx, sdy, core_glow=BLUE_GLOW if fi in (1, 2) else None, glow_amt=0.18 if fi in (1, 2) else 0)
            fr.alpha_composite(Image.fromarray(pose, "RGBA"))
            d = ImageDraw.Draw(fr)
            if fi == 1:
                draw_star(d, NORM_PX + bdx + fwd * 18, NORM_PY - 30, 8, BLUE_GLOW, WHITE_GLOW)
            elif fi == 2:
                draw_star(d, NORM_PX + bdx + fwd * 28, NORM_PY - 26, 11, BLUE_GLOW, WHITE_GLOW)
            out.append(fr)
        return out

    # 8. 돌봉 직선 파쇄 (LineFracture): Lock aim -> mace drives earth -> straight rock fissure & spikes!
    def p_line_fracture(rig):
        is_f = rig["is_front"]
        fwd = 1 if is_f else -1
        specs = [
            (-2 * fwd, 0, -1, +50, -2 * fwd, -2, -4, 0, 0),
            (-4 * fwd, 0, -2, +96, -3 * fwd, -5, -8, 0, -2),
            ( 4 * fwd, 0,  3, -38,  6 * fwd,  5, +6, 2 * fwd, 2),
            ( 3 * fwd, 0,  3, -40,  5 * fwd,  5, +4, 1 * fwd, 2),
            ( 1 * fwd, 0,  1, -14,  2 * fwd,  2, +1, 0, 1),
            ( 0,       0,  0,   0,  0,        0,  0, 0, 0),
        ]
        out = []
        for fi, (bdx, bdy, tdy, md, mdx, mdy, sd, sdx, sdy) in enumerate(specs):
            fr = Image.new("RGBA", (NORM_PAT_SZ, NORM_PAT_SZ), (0, 0, 0, 0))
            draw_shadow(fr, NORM_PX + bdx, NORM_PY + 2, 26, 7)
            d = ImageDraw.Draw(fr)
            if fi == 1:
                # Straight locked aim line ahead!
                d.line([(NORM_PX, NORM_PY + 2), (NORM_PX + fwd * 58, NORM_PY + 2)], fill=CRIMSON_HI, width=3)
                d.line([(NORM_PX, NORM_PY + 2), (NORM_PX + fwd * 58, NORM_PY + 2)], fill=GOLD_HI, width=1)
            elif fi in (2, 3):
                # Jagged straight fracture fissure + erupting stone spikes!
                x0 = NORM_PX + fwd * 12
                x1 = NORM_PX + fwd * (44 if fi == 2 else 60)
                d.line([(x0, NORM_PY + 2), (x1, NORM_PY + 2)], fill=OUTLINE, width=6)
                d.line([(x0, NORM_PY + 2), (x1, NORM_PY + 2)], fill=GOLD_HI, width=2)
                for step in (20, 34, 48):
                    sx = NORM_PX + fwd * step
                    if (fi == 2 and step <= 34) or fi == 3:
                        sh = 14 if step == 34 else 10
                        d.polygon([(sx - 4, NORM_PY + 2), (sx, NORM_PY + 2 - sh), (sx + 4, NORM_PY + 2)], fill=STONE_HI, outline=OUTLINE)
            pose = render_normal_pose(rig, bdx, bdy, tdy, md, mdx, mdy, sd, sdx, sdy)
            fr.alpha_composite(Image.fromarray(pose, "RGBA"))
            out.append(fr)
        return out

    # 9. 수호핵 과부하 & 그로기 (Overload / Groggy): Core stagger cast -> break -> kneel with stun stars!
    def p_overload_groggy(rig):
        is_f = rig["is_front"]
        specs = [
            (0, 0, -1, +25, 0, -2, -10, -2, -2, False, VIOLET_HI, 0.16), # F0: core open pulse 1
            (0, 0, -2, +38, 0, -3, -14, -3, -3, False, CRIMSON_HI, 0.24),# F1: overload peak!
            (-3, 0, 2, -18, 0,  2,  +8,  2,  2, False, WHITE_GLOW, 0.38),# F2: STAGGER BREAK FLASH!
            (0, 0,  4, -22, 0,  4, +12,  2,  4, True,  None, 0.0),       # F3: KNEEL GROGGY 1
            (0, 0,  5, -24, 0,  5, +14,  2,  5, True,  None, 0.0),       # F4: KNEEL GROGGY 2
            (0, 0,  2,  -8, 0,  2,  +4,  0,  2, False, None, 0.0),       # F5: staggered stand up
        ]
        out = []
        for fi, (bdx, bdy, tdy, md, mdx, mdy, sd, sdx, sdy, kneel, cg, ga) in enumerate(specs):
            fr = Image.new("RGBA", (NORM_PAT_SZ, NORM_PAT_SZ), (0, 0, 0, 0))
            draw_shadow(fr, NORM_PX + bdx, NORM_PY + 2, 28 if kneel else 26, 8)
            if fi in (0, 1):
                draw_shock_ring(fr, NORM_PX, NORM_PY + 2, 30 + fi * 8, 10 + fi * 2, VIOLET_HI if fi == 0 else CRIMSON_HI, GOLD_HI, 2)
            elif fi == 2:
                draw_shock_ring(fr, NORM_PX, NORM_PY - 20, 32, 32, GOLD_HI, WHITE_GLOW, 3)
            pose = render_normal_pose(rig, bdx, bdy, tdy, md, mdx, mdy, sd, sdx, sdy, kneel=kneel, core_glow=cg, glow_amt=ga)
            fr.alpha_composite(Image.fromarray(pose, "RGBA"))
            d = ImageDraw.Draw(fr)
            if fi in (0, 1):
                draw_star(d, NORM_PX, NORM_PY - 36, 7 + fi * 3, VIOLET_HI, WHITE_GLOW)
            elif fi in (3, 4):
                # Orbiting pixel stun stars above bowed helmet!
                ang0 = 0.0 if fi == 3 else 1.1
                for k in range(3):
                    a = ang0 + k * 2.09
                    sx = int(NORM_PX + math.cos(a) * 16)
                    sy = int(NORM_PY - 58 + math.sin(a) * 4)
                    draw_star(d, sx, sy, 4, GOLD_HI, WHITE_GLOW)
            out.append(fr)
        return out

    defs = [
        ("01_punishment",      "침입자 징벌",       "Punishment",   "단일 대상 붉은 표식 · 돌봉 머리 위 강타 내려찍기", 8.0, p_punishment),
        ("02_sweep",           "돌봉 휩쓸기",       "Sweep",        "전방 180° 반면 대형 돌봉 횡베기", 8.0, p_sweep),
        ("03_falling_stone",   "석편 낙하",         "FallingStone", "하늘로 돌봉을 들어 석편 낙석 연속 소환", 7.5, p_falling_stone),
        ("04_plaza_slam",      "광장 내려찍기",     "PlazaSlam",    "공중 도약 후 중앙 8m 원형 충격파 강타", 8.0, p_plaza_slam),
        ("05_gate_charge",     "성문 쇄도",         "GateCharge",   "황금 카운터 약점(F1) 후 방패 직선 돌진", 8.5, p_gate_charge),
        ("06_resonance",       "방패 공명",         "Resonance",    "대방패를 꽂아 노란 집합 원 공명 파동 방사", 7.0, p_resonance),
        ("07_shield_push",     "방패 충격파",       "ShieldPush",   "대방패 전방 밀치기 · 십자(+) 지면 충격파", 8.0, p_shield_push),
        ("08_line_fracture",   "돌봉 직선 파쇄",    "LineFracture", "직선 조준 고정 후 24m 일직선 암석 파쇄", 8.0, p_line_fracture),
        ("09_overload_groggy", "수호핵 과부하/그로기","Overload",   "무력화 시전 -> 파괴 섬광 -> 무릎 꿇기 그로기", 6.5, p_overload_groggy),
    ]
    for folder, ko, en, desc, fps, fn in defs:
        patterns.append({"folder": folder, "ko": ko, "en": en, "desc": desc, "fps": fps, "frames": make_4dir(fn)})
    return patterns


# =============================================================================
# ALL 5 OFFICIAL STAGE 1 HARD GARGOYLE PATTERNS (160x160, 6F-8F each)
# =============================================================================
def gen_hard_patterns(rig_fr: dict, rig_br: dict, norm_fr: dict, norm_br: dict) -> list[dict]:
    patterns = []

    def make_4dir(fn):
        fr_fs = fn(rig_fr, norm_fr)
        br_fs = fn(rig_br, norm_br)
        return {
            "front_right": fr_fs,
            "front_left":  [im.transpose(Image.Transpose.FLIP_LEFT_RIGHT) for im in fr_fs],
            "back_left":   [im.transpose(Image.Transpose.FLIP_LEFT_RIGHT) for im in br_fs],
            "back_right":  br_fs,
        }

    # 1. 봉쇄 명령 (Lockdown): Stone barrier pillars rise -> crimson lock -> breach line fracture!
    def h_lockdown(rig, _n):
        is_f = rig["is_front"]
        fwd = 1 if is_f else -1
        specs = [
            (0, 0, -2, +16, +16, +26, +26, None, 0.0),
            (0, 0,  4, -18, -18, -20, -20, VIOLET_HI, 0.14), # F1: SLAM -> WALLS RISE!
            (-3 * fwd, 0, 1, +20, +20, +16, +16, CRIMSON_HI, 0.18), # F2: aim lock beam
            ( 6 * fwd, 0, 3, -24, -24, -24, -24, CRIMSON_HI, 0.24), # F3: BREACH BEAM!
            ( 3 * fwd, 0, 2, -10, -10, -10, -10, None, 0.0),
            ( 0,       0, 0,   0,   0,   0,   0, None, 0.0),
        ]
        out = []
        for fi, (bdx, bdy, tdy, lw, rw, la, ra, gr, ga) in enumerate(specs):
            fr = Image.new("RGBA", (HARD_PAT_SZ, HARD_PAT_SZ), (0, 0, 0, 0))
            draw_shadow(fr, HARD_PX + bdx, HARD_PY + 3, 40, 10)
            d = ImageDraw.Draw(fr)
            if 1 <= fi <= 4:
                # Stone barrier wall pillars erupting in F1..F3, sinking in F4, gone in F5!
                ph = 18 if fi == 1 else (28 if fi in (2, 3) else 14)
                for px in (22, 40, 120, 138):
                    draw_stone_pillar(d, px, HARD_PY + 2, 10, ph, VIOLET_HI if fi < 3 else CRIMSON_HI)
            if fi == 2:
                d.line([(HARD_PX, HARD_PY - 20), (HARD_PX + fwd * 74, HARD_PY - 20)], fill=CRIMSON_HI, width=3)
            elif fi == 3:
                d.line([(HARD_PX, HARD_PY - 20), (HARD_PX + fwd * 76, HARD_PY - 20)], fill=CRIMSON_DK, width=10)
                d.line([(HARD_PX, HARD_PY - 20), (HARD_PX + fwd * 76, HARD_PY - 20)], fill=VIOLET_HI, width=5)
                d.line([(HARD_PX, HARD_PY - 20), (HARD_PX + fwd * 76, HARD_PY - 20)], fill=WHITE_GLOW, width=2)
            pose = render_hard_pose(rig, bdx, bdy, tdy, lw, rw, la, ra, gr, ga)
            fr.alpha_composite(Image.fromarray(pose, "RGBA"))
            out.append(fr)
        return out

    # 2. 거대 가고일 변신 · 힘겨루기 (Transformation & Clash, 8F!)
    def h_transform_clash(rig, nrig):
        is_f = rig["is_front"]
        fwd = 1 if is_f else -1
        out = []
        for fi in range(8):
            fr = Image.new("RGBA", (HARD_PAT_SZ, HARD_PAT_SZ), (0, 0, 0, 0))
            d = ImageDraw.Draw(fr)
            if fi == 0:
                # Normal statue crouching with violet lightning!
                draw_shadow(fr, HARD_PX, HARD_PY + 2, 26, 7)
                n_arr = place_on_pat(tint_glow(nrig["full"], VIOLET_HI, 0.25), 48, 86, HARD_PAT_SZ, HARD_PX, HARD_PY, 0, 2)
                fr.alpha_composite(Image.fromarray(n_arr, "RGBA"))
                draw_shock_ring(fr, HARD_PX, HARD_PY + 2, 34, 10, VIOLET_HI, WHITE_GLOW, 2)
            elif fi == 1:
                # Leaping skyward in blinding violet cocoon!
                draw_shadow(fr, HARD_PX, HARD_PY + 2, 16, 5)
                n_arr = place_on_pat(tint_glow(nrig["full"], VIOLET_HI, 0.55), 48, 86, HARD_PAT_SZ, HARD_PX, HARD_PY, 0, -24)
                fr.alpha_composite(Image.fromarray(n_arr, "RGBA"))
                draw_star(ImageDraw.Draw(fr), HARD_PX, HARD_PY - 58, 22, VIOLET_HI, WHITE_GLOW)
            elif fi == 2:
                # GARGOYLE AWAKENS MID-AIR — GIANT WINGS BURST WIDE OPEN!
                draw_shadow(fr, HARD_PX, HARD_PY + 2, 26, 7)
                pose = render_hard_pose(rig, 0, -18, -2, +26, +26, +22, +22, VIOLET_HI, 0.30)
                fr.alpha_composite(Image.fromarray(pose, "RGBA"))
                draw_shock_ring(fr, HARD_PX, HARD_PY - 64, 52, 52, VIOLET_HI, WHITE_GLOW, 3)
            elif fi == 3:
                # METEOR LANDING SLAM!
                draw_shadow(fr, HARD_PX, HARD_PY + 3, 46, 12)
                draw_shock_ring(fr, HARD_PX, HARD_PY + 2, 66, 20, VIOLET_MD, GOLD_HI, 3, fill_rgba=(160, 72, 224, 48))
                pose = render_hard_pose(rig, 0, 2, 5, -22, -22, -24, -24, GOLD_HI, 0.14)
                fr.alpha_composite(Image.fromarray(pose, "RGBA"))
            elif fi == 4:
                # CLASH COUNTER WINDOW (Golden Counter Star!)
                draw_shadow(fr, HARD_PX - 4 * fwd, HARD_PY + 3, 42, 11)
                pose = render_hard_pose(rig, -4 * fwd, 0, 2, +18, +18, +26, +26, GOLD_HI, 0.22)
                fr.alpha_composite(Image.fromarray(pose, "RGBA"))
                draw_star(ImageDraw.Draw(fr), HARD_PX + 10 * fwd, HARD_PY - 48, 16, GOLD_MD, WHITE_GLOW)
            elif fi in (5, 6):
                # FORWARD CLASH HOLD STRUGGLE + RADIATING PULSE WAVES!
                dx = (8 if fi == 5 else 11) * fwd
                draw_shadow(fr, HARD_PX + dx, HARD_PY + 3, 44, 11)
                draw_shock_ring(fr, HARD_PX + dx + 18 * fwd, HARD_PY - 36, 22 + (fi - 5) * 14, 34 + (fi - 5) * 10, GOLD_HI if fi == 5 else VIOLET_HI, WHITE_GLOW, 3)
                pose = render_hard_pose(rig, dx, 0, 3, -12, -12, -20, -20, GOLD_HI if fi == 5 else VIOLET_HI, 0.14)
                fr.alpha_composite(Image.fromarray(pose, "RGBA"))
                draw_star(ImageDraw.Draw(fr), HARD_PX + dx + 34 * fwd, HARD_PY - 38, 12, GOLD_HI, WHITE_GLOW)
            else:
                # F7: Clash success opening stagger!
                draw_shadow(fr, HARD_PX - 6 * fwd, HARD_PY + 3, 40, 10)
                pose = render_hard_pose(rig, -6 * fwd, 0, 4, +10, +10, +8, +8)
                fr.alpha_composite(Image.fromarray(pose, "RGBA"))
            out.append(fr)
        return out

    # 3. 뒤틀린 집행 (TwistedExecution, 8F): Left Sweep -> Right Sweep -> Center Slam -> Outer Donut!
    def h_twisted_execution(rig, _n):
        out = []
        # 8 frames covering all 4 phases of BossGuardianHard.cs TwistedExecution!
        specs = [
            (-5, 0,  1, +26,  -8, +22,  -6), # F0: Left wing-scythe coil
            ( 6, 0,  2, -30, +10, -24,  +8), # F1: LEFT SWEEP!
            ( 5, 0,  1,  -8, +26,  -6, +22), # F2: Right wing-scythe coil
            (-6, 0,  2, +10, -30,  +8, -24), # F3: RIGHT SWEEP!
            ( 0, -10,-2,+24, +24, +32, +32), # F4: Rise for Center Slam
            ( 0,  2, 5, -24, -24, -26, -26), # F5: CENTER PLAZA SLAM!
            ( 0,  0, 2, +28, +28, +16, +16), # F6: Core flares outward
            ( 0,  0, 3, -14, -14, -12, -12), # F7: OUTER DONUT EXPLOSION!
        ]
        for fi, (bdx, bdy, tdy, lw, rw, la, ra) in enumerate(specs):
            fr = Image.new("RGBA", (HARD_PAT_SZ, HARD_PAT_SZ), (0, 0, 0, 0))
            draw_shadow(fr, HARD_PX + bdx, HARD_PY + 3, 32 if fi == 4 else 42, 10)
            if fi == 5:
                # Inner Circle Slam!
                draw_shock_ring(fr, HARD_PX, HARD_PY + 2, 46, 15, CRIMSON_HI, WHITE_GLOW, 3, fill_rgba=(240, 72, 92, 60))
                draw_ground_cracks(ImageDraw.Draw(fr), HARD_PX, HARD_PY + 2, 38, OUTLINE, GOLD_HI)
            elif fi == 7:
                # Outer Donut Ring (hollow safe center + blazing outer ring!)
                draw_shock_ring(fr, HARD_PX, HARD_PY + 2, 74, 24, VIOLET_HI, WHITE_GLOW, 5)
                draw_shock_ring(fr, HARD_PX, HARD_PY + 2, 58, 18, CRIMSON_HI, GOLD_HI, 3)
                draw_shock_ring(fr, HARD_PX, HARD_PY + 2, 34, 11, (90, 220, 150, 180), WHITE_GLOW, 1)  # inner safe boundary hint
            pose = render_hard_pose(rig, bdx, bdy, tdy, lw, rw, la, ra, VIOLET_HI if fi in (1, 3, 7) else (CRIMSON_HI if fi == 5 else None), 0.16 if fi in (1, 3, 5, 7) else 0)
            fr.alpha_composite(Image.fromarray(pose, "RGBA"))
            if fi == 1:
                draw_slash_arc(fr, HARD_PX - 12, HARD_PY - 40, 62, 26, 95, 265, VIOLET_MD, VIOLET_HI, WHITE_GLOW, 11)
            elif fi == 3:
                draw_slash_arc(fr, HARD_PX + 12, HARD_PY - 40, 62, 26, -85, 85, VIOLET_MD, VIOLET_HI, WHITE_GLOW, 11)
            out.append(fr)
        return out

    # 4. 공중 도약 · 외곽 연속 돌진 (AerialCharge, 6F): High wing leap -> mid-air lock -> supersonic dive slash!
    def h_aerial_charge(rig, _n):
        is_f = rig["is_front"]
        fwd = 1 if is_f else -1
        specs = [
            (0,   0,  4, +24, +24, +14, +14, None, 0.0),      # F0: crouch wing spread
            (-4 * fwd, -26, -2, +30, +30, +24, +24, VIOLET_HI, 0.18), # F1: HIGH AIRBORNE!
            (-8 * fwd, -28, -2, +26, +26, +26, +26, CRIMSON_HI, 0.24),# F2: MID-AIR AIM LOCK!
            (10 * fwd, -10,  2, -32, -32, -22, -22, VIOLET_HI, 0.26), # F3: SUPERSONIC DIVE SLASH!
            (14 * fwd,   2,  4, -26, -26, -20, -20, GOLD_HI, 0.18),   # F4: IMPACT SKID!
            ( 0,         0,  0,   0,   0,   0,   0, None, 0.0),       # F5: Ready
        ]
        out = []
        for fi, (bdx, bdy, tdy, lw, rw, la, ra, gr, ga) in enumerate(specs):
            fr = Image.new("RGBA", (HARD_PAT_SZ, HARD_PAT_SZ), (0, 0, 0, 0))
            sh_r = 18 if fi in (1, 2) else 42
            draw_shadow(fr, HARD_PX + bdx, HARD_PY + 3, sh_r, 5 if fi in (1, 2) else 10)
            d = ImageDraw.Draw(fr)
            if fi == 3:
                # Diagonal supersonic dive wind-blades!
                for off in (-24, -8, 8):
                    d.line([(HARD_PX - fwd * 58, HARD_PY - 96 + off), (HARD_PX + fwd * 40, HARD_PY - 24 + off)], fill=VIOLET_HI, width=3)
                    d.line([(HARD_PX - fwd * 52, HARD_PY - 92 + off), (HARD_PX + fwd * 36, HARD_PY - 26 + off)], fill=WHITE_GLOW, width=1)
            elif fi == 4:
                draw_shock_ring(fr, HARD_PX + bdx, HARD_PY + 2, 54, 16, GOLD_HI, WHITE_GLOW, 3)
            pose = render_hard_pose(rig, bdx, bdy, tdy, lw, rw, la, ra, gr, ga)
            fr.alpha_composite(Image.fromarray(pose, "RGBA"))
            if fi == 2:
                draw_star(ImageDraw.Draw(fr), HARD_PX + bdx + fwd * 12, HARD_PY + bdy - 46, 14, CRIMSON_HI, WHITE_GLOW)
            elif fi == 3:
                draw_slash_arc(fr, HARD_PX + bdx + fwd * 10, HARD_PY + bdy - 36, 56, 36, -65 if is_f else 115, 70 if is_f else 245, VIOLET_MD, GOLD_HI, WHITE_GLOW, 10)
            out.append(fr)
        return out

    # 5. 완전 봉쇄 (FullLockdown, 6F): Full crimson-violet arena seal -> twin breach -> erasure nova!
    def h_full_lockdown(rig, _n):
        specs = [
            (0,  0,  2, +20, +20, +18, +18, VIOLET_HI, 0.16),
            (0, -6, -2, +30, +30, +26, +26, CRIMSON_HI, 0.24),
            (0, -4,  0, -28, +22, -18, +18, VIOLET_HI, 0.26),
            (0, -4,  0, +22, -28, +18, -18, CRIMSON_HI, 0.26),
            (0,  2,  4, +32, +32, -24, -24, CRIMSON_HI, 0.34), # ERASURE NOVA!
            (0,  0,  1,   0,   0,   0,   0, None, 0.0),
        ]
        out = []
        for fi, (bdx, bdy, tdy, lw, rw, la, ra, gr, ga) in enumerate(specs):
            fr = Image.new("RGBA", (HARD_PAT_SZ, HARD_PAT_SZ), (0, 0, 0, 0))
            draw_shadow(fr, HARD_PX, HARD_PY + 3, 42, 10)
            d = ImageDraw.Draw(fr)
            if fi in (1, 2, 3, 4):
                for px in (16, 34, 126, 144):
                    draw_stone_pillar(d, px, HARD_PY + 2, 10, 30 if fi < 4 else 18, CRIMSON_HI)
            if fi == 4:
                draw_shock_ring(fr, HARD_PX, HARD_PY - 20, 74, 48, CRIMSON_HI, WHITE_GLOW, 4, fill_rgba=(196, 36, 86, 55))
                draw_shock_ring(fr, HARD_PX, HARD_PY - 20, 52, 32, VIOLET_HI, GOLD_HI, 3)
            pose = render_hard_pose(rig, bdx, bdy, tdy, lw, rw, la, ra, gr, ga)
            fr.alpha_composite(Image.fromarray(pose, "RGBA"))
            if fi == 2:
                draw_slash_arc(fr, HARD_PX - 10, HARD_PY - 46, 62, 30, 105, 260, CRIMSON_DK, VIOLET_HI, WHITE_GLOW, 10)
            elif fi == 3:
                draw_slash_arc(fr, HARD_PX + 10, HARD_PY - 46, 62, 30, -80, 75, CRIMSON_DK, CRIMSON_HI, WHITE_GLOW, 10)
            elif fi == 4:
                draw_star(ImageDraw.Draw(fr), HARD_PX, HARD_PY - 48, 20, CRIMSON_HI, WHITE_GLOW)
            out.append(fr)
        return out

    defs = [
        ("01_lockdown",             "봉쇄 명령",              "Lockdown",        "외곽 석벽 봉쇄 -> 직선 조준 -> 파쇄 빔", 7.5, h_lockdown),
        ("02_transformation_clash", "거대 가고일 변신/힘겨루기","Transformation",  "공중 변신 도약 -> 착지 충격파 -> 탱커 힘겨루기 카운터", 7.5, h_transform_clash),
        ("03_twisted_execution",    "뒤틀린 집행 (4연격)",     "TwistedExecution","좌 휩쓸기 -> 우 휩쓸기 -> 중심 강타 -> 외곽 도넛 폭발", 7.5, h_twisted_execution),
        ("04_aerial_charge",        "공중 도약/외곽 돌진",     "AerialCharge",    "쌍날개 공중 도약 -> 조준 고정 -> 대각 급강하 연속 돌진", 8.5, h_aerial_charge),
        ("05_full_lockdown",        "완전 봉쇄",              "FullLockdown",    "전역 붉은 봉쇄 -> 쌍날개 교차 파쇄 -> 내부 소거 폭발", 7.5, h_full_lockdown),
    ]
    for folder, ko, en, desc, fps, fn in defs:
        patterns.append({"folder": folder, "ko": ko, "en": en, "desc": desc, "fps": fps, "frames": make_4dir(fn)})
    return patterns


def export_pattern_suite(pat_root: Path, patterns: list[dict], canvas_sz: int):
    if pat_root.exists():
        shutil.rmtree(pat_root)
    pat_root.mkdir(parents=True, exist_ok=True)
    man = []
    for p in patterns:
        pdir = pat_root / p["folder"]
        fdir = pdir / f"Frames-{canvas_sz}px"
        fdir.mkdir(parents=True, exist_ok=True)
        frames_4d = p["frames"]
        n = len(frames_4d["front_right"])
        for dk, _, _ in sp.DIRS:
            for fi, im in enumerate(frames_4d[dk]):
                im.save(fdir / f"{p['folder']}_{dk}_f0{fi}.png")
        p4.save_4dir_sheet(frames_4d, pdir / f"{p['folder']}_4Dir_Sheet.png")
        p4.save_gif(frames_4d["front_right"], pdir / f"{p['folder']}_FR_2x.gif", p["fps"], scale=2)
        man.append({
            "folder": p["folder"], "ko": p["ko"], "en": p["en"],
            "desc": p["desc"], "frames": n, "fps": p["fps"], "canvasSize": canvas_sz,
        })
    (pat_root / "patterns_manifest.json").write_text(json.dumps(man, ensure_ascii=False, indent=2), encoding="utf-8")


def build_stage1_patterns_contact_sheet(norm_pats: list[dict], hard_pats: list[dict]):
    """Renders a crystal-clear overview contact sheet showing key impact frames of ALL 14 Stage 1 patterns!"""
    f_title = p5.load_font(22, bold=True)
    f_sub   = p5.load_font(12, bold=False)
    f_lbl   = p5.load_font(13, bold=True)
    f_sm    = p5.load_font(11, bold=False)

    W, H = 1400, 980
    img = Image.new("RGBA", (W, H), (18, 22, 28, 255))
    d = ImageDraw.Draw(img)
    d.text((22, 14), "STAGE 1 마을 수호 석상 · 공식 인게임 패턴 14종 도트 애니메이션 마스터 시트 (노멀 9종 + 하드 5종)", fill=(246, 214, 128, 255), font=f_title)
    d.text((22, 44), "Assets/Scripts/BossGuardianNormal.cs & BossGuardianHard.cs 공식 패턴 1:1 매칭 · 4방향(FR/FL/BL/BR) + 6F~8F 완비", fill=(168, 208, 186, 255), font=f_sub)

    # Normal 9 patterns (3 rows x 3 cols, showing Windup F1 + Impact F2 side by side!)
    d.text((22, 74), "▶ 노멀 9종 (128×128 · 각 패턴 준비 F1 + 타격 F2)", fill=(248, 224, 142, 255), font=f_lbl)
    for idx, p in enumerate(norm_pats):
        col, row = idx % 3, idx // 3
        x0 = 22 + col * 456
        y0 = 100 + row * 176
        d.rounded_rectangle([x0, y0, x0 + 444, y0 + 166], radius=9, fill=(28, 34, 42, 255), outline=(76, 92, 112, 255))
        d.text((x0 + 10, y0 + 7), f"N{idx+1}. {p['ko']} ({p['en']})", fill=(248, 240, 220, 255), font=f_lbl)
        d.text((x0 + 10, y0 + 25), p["desc"], fill=(168, 184, 202, 255), font=f_sm)
        fs = p["frames"]["front_right"]
        for k, fi in enumerate((1, 2, 3)):
            bx = x0 + 10 + k * 142
            by = y0 + 44
            d.rounded_rectangle([bx, by, bx + 136, by + 114], radius=6, fill=(72, 66, 78, 255))
            sc = fs[min(fi, len(fs) - 1)].resize((112, 112), Image.Resampling.NEAREST)
            img.alpha_composite(sc, (bx + 12, by + 1))

    # Hard 5 patterns (bottom row of 5 large cards!)
    hy0 = 640
    d.text((22, hy0), "▶ 대형 하드 가고일 5종 (160×160 · 핵심 타격 프레임)", fill=(216, 174, 255, 255), font=f_lbl)
    for idx, p in enumerate(hard_pats):
        x0 = 22 + idx * 273
        y0 = hy0 + 26
        d.rounded_rectangle([x0, y0, x0 + 263, y0 + 298], radius=9, fill=(32, 28, 44, 255), outline=(124, 98, 158, 255))
        d.text((x0 + 10, y0 + 8), f"H{idx+1}. {p['ko']}", fill=(242, 222, 255, 255), font=f_lbl)
        d.text((x0 + 10, y0 + 28), p["en"] + f" ({len(p['frames']['front_right'])}F)", fill=(176, 198, 218, 255), font=f_sm)
        fs = p["frames"]["front_right"]
        # Top showcase (key impact frame) + bottom mini-pair
        key_i = 3 if idx in (0, 3) else (5 if idx == 1 else (7 if idx == 2 else 4))
        d.rounded_rectangle([x0 + 10, y0 + 48, x0 + 253, y0 + 200], radius=6, fill=(64, 54, 78, 255))
        img.alpha_composite(fs[min(key_i, len(fs) - 1)].resize((152, 152), Image.Resampling.NEAREST), (x0 + 55, y0 + 48))
        for k, fi in enumerate((1, 2)):
            bx = x0 + 10 + k * 124
            by = y0 + 206
            d.rounded_rectangle([bx, by, bx + 118, by + 84], radius=6, fill=(52, 46, 66, 255))
            img.alpha_composite(fs[min(fi, len(fs) - 1)].resize((84, 84), Image.Resampling.NEAREST), (bx + 17, by))

    out_p = S1_ROOT / "Preview-Stage1-All14Patterns.png"
    img.convert("RGB").save(out_p)
    print("Saved Stage 1 14-Pattern Master Sheet:", out_p)


def main():
    n_fr = Image.open(S1_ROOT / "01_normal/Native-96px/01_normal_front_right.png").convert("RGBA")
    n_br = Image.open(S1_ROOT / "01_normal/Native-96px/01_normal_back_right.png").convert("RGBA")
    h_fr = Image.open(S1_ROOT / "02_hard_gargoyle/Native-128px/02_hard_gargoyle_front_right.png").convert("RGBA")
    h_br = Image.open(S1_ROOT / "02_hard_gargoyle/Native-128px/02_hard_gargoyle_back_right.png").convert("RGBA")

    rig_nfr, rig_nbr = build_normal_rig(n_fr, True), build_normal_rig(n_br, False)
    rig_hfr, rig_hbr = build_hard_rig(h_fr, True), build_hard_rig(h_br, False)

    print("Building ALL 9 Official Stage 1 Normal Patterns (128x128, 4-Dir)...")
    norm_pats = gen_normal_patterns(rig_nfr, rig_nbr)
    export_pattern_suite(S1_ROOT / "01_normal" / "Patterns", norm_pats, NORM_PAT_SZ)

    print("Building ALL 5 Official Stage 1 Hard Gargoyle Patterns (160x160, 4-Dir)...")
    hard_pats = gen_hard_patterns(rig_hfr, rig_hbr, rig_nfr, rig_nbr)
    export_pattern_suite(S1_ROOT / "02_hard_gargoyle" / "Patterns", hard_pats, HARD_PAT_SZ)

    build_stage1_patterns_contact_sheet(norm_pats, hard_pats)
    print("DONE! All 14 Official Stage 1 Village Guardian Pattern Animations exported cleanly!")


if __name__ == "__main__":
    main()
