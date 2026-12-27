# -*- coding: utf-8 -*-
"""
Astella Stage 1 Boss — 5 Distinct Pixel-Art VFX Style Proposals (A~E)
All VFX are 100% separated Under/Over layers composited live over the pure 21-color Body sprites!

Styles:
  A. 물리 암석·먼지 타격 (Physical Stone & Dust — Heavy Golem / Blasphemous feel)
     - Cel-shaded billowing dust clouds, branching stone fissures, flying jagged rubble, steel-white weapon smear
  B. 다크 고딕 파편 스테인드글라스 (Dark Gothic Crystal Shards — Castlevania / Sephiria Dark feel)
     - Angular fractured ruby/obsidian crystal shards, jagged diamond facets, sharp gothic cross-fissures
  C. 칠흑 먹물·적혈 브러시 참격 (Black-Ink & Crimson Brush Slash — Dead Cells / Hades feel)
     - High-contrast pitch-black ink core + blazing crimson edge brush strokes, ink splatters, dynamic speed smears
  D. 고대 성채 황금·적동 룬 (Ancient Fortress Relic Runes — Segmented Octagonal Seal & Forged Amber)
     - Octagonal crenellated fortress seals (matching Card 6's twin towers!), etched rune ticks, forged ember bursts
  E. 심연 균열·암흑 번개 (Abyssal Rift & Jagged Lightning — Corrupted Raid Boss feel)
     - Serrated dark-violet/crimson lightning arcs, floating obsidian rift cracks, ominous pulsing energy shreds
"""
from __future__ import annotations

import base64
import io
import json
import math
import random
import re
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

TOOLS_DIR = Path(__file__).resolve().parent
STAGE1_DIR = TOOLS_DIR.parent
REPO_ROOT = STAGE1_DIR.parent.parent
PART1_TOOLS = STAGE1_DIR.parent / "Part1-AllBosses-Sephiria" / "tools"
for _p in (TOOLS_DIR, PART1_TOOLS):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

import boss_party8_engine as bpe

BODY_ROOT = STAGE1_DIR / "Party8-Sandbox" / "Patterns" / "Body"
OUT_DIR = STAGE1_DIR / "Party8-Sandbox" / "VFX-5Styles"
ROOT_HTML = REPO_ROOT / "보스_1맵_이펙트_5시안_비교.html"

SZ = 128
PX, PY = 64, 106
OUT_COL = (33, 27, 43, 255)


# ---------------------------------------------------------------------------
# Hand-Crafted Pixel-Art VFX Drawing Primitives (ZERO sterile MS-Paint ovals!)
# ---------------------------------------------------------------------------
def add_1px_outline(arr: np.ndarray, col=OUT_COL) -> np.ndarray:
    out = arr.copy()
    a = arr[:, :, 3] >= 128
    h, w = a.shape
    pad = np.pad(a, 1, mode="constant", constant_values=False)
    nb = pad[:-2, 1:-1] | pad[2:, 1:-1] | pad[1:-1, :-2] | pad[1:-1, 2:]
    ring = nb & (~a)
    out[ring] = col
    return out


def draw_dust_cloud(arr: np.ndarray, puffs: list[tuple[int, int, int]], pal: tuple):
    """Cel-shaded lumpy pixel-art smoke/dust cloud cluster (hi, mid, sh, out)."""
    hi, mid, sh, out_c = pal
    tmp = Image.new("RGBA", (SZ, SZ), (0, 0, 0, 0))
    d = ImageDraw.Draw(tmp)
    # 1) Shaded base mass
    for cx, cy, r in puffs:
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=sh)
    # 2) Midtone upper-left body
    for cx, cy, r in puffs:
        rr = max(1, r - 1)
        d.ellipse([cx - rr, cy - rr - 1, cx + rr - 1, cy + rr - 1], fill=mid)
    # 3) Crisp top highlight cap
    for cx, cy, r in puffs:
        if r >= 4:
            hr = max(1, r - 2)
            d.ellipse([cx - hr, cy - r + 1, cx + hr - 2, cy - 1], fill=hi)
    cloud = add_1px_outline(np.array(tmp), out_c)
    m = cloud[:, :, 3] >= 128
    arr[m] = cloud[m]


def draw_cracks(arr: np.ndarray, cx: int, cy: int, rad: float, seed: int, core_c, edge_c, n_arms=6):
    """Asymmetric branching pixel-art ground fracture cracks."""
    rng = random.Random(seed)
    tmp = Image.new("RGBA", (SZ, SZ), (0, 0, 0, 0))
    d = ImageDraw.Draw(tmp)
    for k in range(n_arms):
        ang = (k / n_arms) * 2 * math.pi + rng.uniform(-0.22, 0.22)
        x, y = float(cx), float(cy)
        segs = 4
        for s in range(segs):
            step = (rad / segs) * rng.uniform(0.75, 1.25)
            ang += rng.uniform(-0.42, 0.42)
            nx = x + math.cos(ang) * step
            ny = y + math.sin(ang) * step * 0.36
            w = 3 if s == 0 else (2 if s == 1 else 1)
            d.line([(int(x), int(y)), (int(nx), int(ny))], fill=edge_c, width=w + 2)
            d.line([(int(x), int(y)), (int(nx), int(ny))], fill=core_c, width=w)
            if s == 1 and rng.random() < 0.7:
                ba = ang + rng.choice([-0.65, 0.65])
                bx = nx + math.cos(ba) * (rad * 0.32)
                by = ny + math.sin(ba) * (rad * 0.14)
                d.line([(int(nx), int(ny)), (int(bx), int(by))], fill=edge_c, width=2)
                d.line([(int(nx), int(ny)), (int(bx), int(by))], fill=core_c, width=1)
            x, y = nx, ny
    ca = np.array(tmp)
    m = ca[:, :, 3] >= 128
    arr[m] = ca[m]


def draw_jagged_slash(
    arr: np.ndarray, cx: float, cy: float, rx: float, ry: float,
    deg0: float, deg1: float, max_w: float,
    cols: tuple, seed: int = 1, jagged: float = 0.25, ink_core: bool = False,
    add_outline: bool = True, sparks: int = 8,
):
    """
    Dynamic tapered pixel-art slash smear with serrated trailing edge + flying sparks!
    cols = (core, hi, mid, dark, outline)
    """
    c_core, c_hi, c_mid, c_dk, c_out = cols
    rng = random.Random(seed)
    h, w = arr.shape[:2]
    a0, a1 = math.radians(deg0), math.radians(deg1)
    if a1 < a0:
        a0, a1 = a1, a0
    span = max(0.08, a1 - a0)

    # Precompute serrated inner edge noise along angle buckets
    nb = 28
    noise = [rng.uniform(-jagged, jagged) for _ in range(nb + 1)]

    layer = np.zeros((h, w, 4), dtype=np.uint8)
    x_min = max(1, int(cx - rx - max_w - 4))
    x_max = min(w - 2, int(cx + rx + max_w + 4))
    y_min = max(1, int(cy - ry - max_w - 4))
    y_max = min(h - 2, int(cy + ry + max_w + 4))

    for y in range(y_min, y_max + 1):
        dy = (y - cy) / max(1.0, ry)
        for x in range(x_min, x_max + 1):
            dx = (x - cx) / max(1.0, rx)
            rad = math.hypot(dx, dy)
            if rad < 0.25 or rad > 1.35:
                continue
            ang = math.atan2(dy, dx)
            while ang < a0 - 1e-6:
                ang += 2 * math.pi
            if ang > a1 + 1e-6:
                continue
            u = max(0.0, min(1.0, (ang - a0) / span))
            # Asymmetric whip taper: razor sharp leading tip (u->1), wispy torn tail (u->0)
            taper = (max(0.0, math.sin(u * math.pi)) ** 0.55) * (0.45 + 0.65 * u)
            bi = min(nb - 1, int(u * nb))
            serr = 1.0 + noise[bi] * (1.2 - 0.5 * u)
            local_w = max(1.2, max_w * taper * serr)
            r_px = (rad - 1.0) * math.sqrt(rx * ry)
            if -local_w <= r_px <= 1.0:
                rel = (r_px + local_w) / (local_w + 1.0)  # 1.0 = leading outer blade, 0.0 = inner torn tail
                # Torn gaps in far trailing tail
                if rel < 0.22 and ((x * 7 + y * 13 + seed) % 5 == 0):
                    continue
                if ink_core:
                    # Dead Cells / Hades ink-brush: blazing bright outer rim -> PITCH BLACK ink core -> crimson torn tail!
                    if rel > 0.80:
                        col = c_core
                    elif rel > 0.56:
                        col = c_hi
                    elif rel > 0.24:
                        col = c_mid  # pitch black ink body!
                    else:
                        col = c_dk
                else:
                    if rel > 0.78:
                        col = c_core
                    elif rel > 0.52:
                        col = c_hi
                    elif rel > 0.26:
                        col = c_mid
                    else:
                        col = c_dk
                layer[y, x] = col

    if add_outline:
        layer = add_1px_outline(layer, c_out)

    # Dynamic flying motion sparks / droplets along leading arc!
    for _ in range(sparks):
        u = rng.uniform(0.25, 1.02)
        ang = a0 + u * span
        ro = rng.uniform(-max_w * 0.6, 5.5)
        sx = int(round(cx + math.cos(ang) * (rx + ro)))
        sy = int(round(cy + math.sin(ang) * (ry + ro * 0.65)))
        if 1 <= sx < w - 1 and 1 <= sy < h - 1:
            scol = c_core if rng.random() < 0.45 else c_hi
            layer[sy, sx] = scol
            if rng.random() < 0.55:
                # 2px directional streak
                tx = sx + int(round(-math.sin(ang)))
                ty = sy + int(round(math.cos(ang)))
                if 0 <= tx < w and 0 <= ty < h:
                    layer[ty, tx] = c_dk if ink_core else c_mid

    m = layer[:, :, 3] >= 128
    arr[m] = layer[m]


def draw_rubble(arr: np.ndarray, cx: int, cy: int, r: int, seed: int, pal: tuple):
    """Angular hand-faceted stone/crystal chunk (hi, mid, sh, accent, out)."""
    hi, mid, sh, acc, out_c = pal
    rng = random.Random(seed)
    tmp = Image.new("RGBA", (SZ, SZ), (0, 0, 0, 0))
    d = ImageDraw.Draw(tmp)
    n = 6
    pts = []
    for k in range(n):
        a = (k / n) * 2 * math.pi + rng.uniform(-0.25, 0.25)
        rr = r * rng.uniform(0.75, 1.15)
        pts.append((int(round(cx + math.cos(a) * rr)), int(round(cy + math.sin(a) * rr))))
    d.polygon(pts, fill=sh)
    # Upper-left lit facet
    d.polygon([pts[0], pts[1], pts[2], (cx, cy)], fill=mid)
    d.polygon([pts[1], pts[2], (cx, cy - 1)], fill=hi)
    if acc is not None:
        d.line([pts[0], (cx, cy), pts[3]], fill=acc, width=1)
    ch = add_1px_outline(np.array(tmp), out_c)
    m = ch[:, :, 3] >= 128
    arr[m] = ch[m]


def draw_crystal_shard(arr: np.ndarray, cx: int, cy: int, h_len: int, w_half: int, angle_deg: float, pal: tuple):
    """Razor-sharp Gothic stained-glass diamond shard (core, hi, mid, dk, out)."""
    c_core, c_hi, c_mid, c_dk, c_out = pal
    rad = math.radians(angle_deg)
    ca, sa = math.cos(rad), math.sin(rad)

    def rot(x, y):
        return (int(round(cx + x * ca - y * sa)), int(round(cy + x * sa + y * ca)))

    tmp = Image.new("RGBA", (SZ, SZ), (0, 0, 0, 0))
    d = ImageDraw.Draw(tmp)
    p_top = rot(0, -h_len)
    p_r = rot(w_half, 0)
    p_bot = rot(0, int(h_len * 0.65))
    p_l = rot(-w_half, 0)
    p_c = (cx, cy)
    d.polygon([p_top, p_r, p_bot, p_l], fill=c_dk)
    d.polygon([p_top, p_c, p_l], fill=c_hi)
    d.polygon([p_top, p_r, p_c], fill=c_mid)
    d.line([p_top, p_c], fill=c_core, width=1)
    sh = add_1px_outline(np.array(tmp), c_out)
    m = sh[:, :, 3] >= 128
    arr[m] = sh[m]


def draw_octagon_rune_seal(arr: np.ndarray, cx: int, cy: int, rx: float, ry: float, pal: tuple, ticks=True, double=False):
    """Segmented Octagonal Fortress Seal (matching Stage 1's Fortress Colossus battlements!)."""
    c_core, c_hi, c_mid, c_dk, c_out = pal
    tmp = Image.new("RGBA", (SZ, SZ), (0, 0, 0, 0))
    d = ImageDraw.Draw(tmp)

    def oct_pts(r_x, r_y, phase=22.5):
        return [
            (int(round(cx + math.cos(math.radians(phase + k * 45)) * r_x)),
             int(round(cy + math.sin(math.radians(phase + k * 45)) * r_y)))
            for k in range(8)
        ]

    pts = oct_pts(rx, ry)
    for k in range(8):
        p0, p1 = pts[k], pts[(k + 1) % 8]
        d.line([p0, p1], fill=c_dk, width=3)
        d.line([p0, p1], fill=c_hi if k % 2 == 0 else c_mid, width=2)
    if ticks:
        # Battlement corner notches (4 cardinal + 4 diagonal ticks!)
        for k, (px, py) in enumerate(pts):
            a = math.radians(22.5 + k * 45)
            ox = int(round(px + math.cos(a) * 4))
            oy = int(round(py + math.sin(a) * 2))
            d.line([(px, py), (ox, oy)], fill=c_core if k % 2 == 0 else c_hi, width=2)
    if double:
        ipts = oct_pts(rx * 0.62, ry * 0.62, phase=0.0)
        for k in range(8):
            d.line([ipts[k], ipts[(k + 1) % 8]], fill=c_core if k % 2 == 0 else c_mid, width=1)
    seal = add_1px_outline(np.array(tmp), c_out)
    m = seal[:, :, 3] >= 128
    arr[m] = seal[m]


def draw_lightning_bolt(arr: np.ndarray, x0: int, y0: int, x1: int, y1: int, seed: int, pal: tuple, amp=5.0):
    """Crackling jagged pixel-art lightning / abyssal rift arc."""
    c_core, c_hi, c_mid, c_dk, c_out = pal
    rng = random.Random(seed)
    tmp = Image.new("RGBA", (SZ, SZ), (0, 0, 0, 0))
    d = ImageDraw.Draw(tmp)
    segs = 6
    vx, vy = x1 - x0, y1 - y0
    L = max(1.0, math.hypot(vx, vy))
    nx, ny = -vy / L, vx / L
    pts = [(x0, y0)]
    for i in range(1, segs):
        t = i / segs
        jit = rng.uniform(-amp, amp) * math.sin(t * math.pi)
        pts.append((int(round(x0 + vx * t + nx * jit)), int(round(y0 + vy * t + ny * jit))))
    pts.append((x1, y1))
    for i in range(len(pts) - 1):
        d.line([pts[i], pts[i + 1]], fill=c_mid, width=3)
        d.line([pts[i], pts[i + 1]], fill=c_hi, width=2)
        d.line([pts[i], pts[i + 1]], fill=c_core, width=1)
    bolt = add_1px_outline(np.array(tmp), c_out)
    m = bolt[:, :, 3] >= 128
    arr[m] = bolt[m]


# ---------------------------------------------------------------------------
# 5 Radically Distinct Style Renderers (Pure Separated Under / Over Layers!)
# ---------------------------------------------------------------------------
def render_vfx_style(style_id: str, pat_slug: str, fi: int) -> tuple[np.ndarray, np.ndarray]:
    under = np.zeros((SZ, SZ, 4), dtype=np.uint8)
    over = np.zeros((SZ, SZ, 4), dtype=np.uint8)
    ix = 88  # Punishment FR slam point

    # ==================== STYLE A: 물리 암석·먼지 타격 ====================
    if style_id == "A":
        DUST = ((238, 228, 212, 255), (192, 178, 166, 255), (132, 118, 114, 255), OUT_COL)
        STONE = ((214, 206, 202, 255), (154, 144, 152, 255), (96, 86, 102, 255), (255, 164, 92, 255), OUT_COL)
        SMEAR = ((255, 252, 244, 255), (232, 224, 214, 255), (166, 154, 158, 255), (108, 96, 108, 255), OUT_COL)
        if pat_slug == "01_punishment":
            if fi == 3:
                draw_cracks(under, ix, PY + 1, 16, 11, (224, 104, 72, 255), OUT_COL, n_arms=4)
            elif fi == 4:
                draw_cracks(under, ix, PY + 1, 28, 12, (255, 156, 82, 255), OUT_COL, n_arms=7)
                draw_jagged_slash(over, PX + 2, PY - 30, 28, 44, -108, 22, 6.2, SMEAR, seed=10, jagged=0.32, sparks=10)
                draw_dust_cloud(over, [(ix - 12, PY - 2, 7), (ix, PY - 5, 9), (ix + 12, PY - 2, 7), (ix + 5, PY + 1, 6)], DUST)
                draw_rubble(over, ix - 16, PY - 18, 4, 21, STONE)
                draw_rubble(over, ix + 15, PY - 16, 5, 22, STONE)
                draw_rubble(over, ix + 4, PY - 26, 3, 23, STONE)
            elif fi == 5:
                draw_cracks(under, ix, PY + 1, 32, 12, (168, 118, 92, 255), OUT_COL, n_arms=7)
                draw_dust_cloud(over, [(ix - 18, PY - 6, 8), (ix - 6, PY - 10, 7), (ix + 14, PY - 7, 8), (ix + 22, PY - 2, 5)], DUST)
                draw_rubble(over, ix - 22, PY - 24, 4, 21, STONE)
                draw_rubble(over, ix + 22, PY - 22, 4, 22, STONE)
            elif fi == 6:
                draw_dust_cloud(over, [(ix - 22, PY - 10, 5), (ix + 18, PY - 11, 5), (ix + 26, PY - 5, 4)], DUST)
        elif pat_slug == "02_sweep":
            if fi == 4:
                draw_jagged_slash(over, PX + 4, PY - 22, 50, 21, -20, 174, 7.0, SMEAR, seed=31, jagged=0.36, sparks=12)
                draw_dust_cloud(under, [(26, PY - 1, 6), (44, PY + 2, 7), (86, PY + 2, 7), (104, PY - 2, 6)], DUST)
                draw_rubble(over, 108, PY - 14, 4, 32, STONE)
            elif fi == 5:
                draw_jagged_slash(over, PX + 5, PY - 21, 49, 19, 18, 172, 4.2, SMEAR, seed=33, jagged=0.40, sparks=7)
                draw_dust_cloud(under, [(20, PY - 3, 5), (96, PY - 1, 6), (112, PY - 4, 5)], DUST)
            elif fi == 6:
                draw_dust_cloud(under, [(106, PY - 5, 4), (116, PY - 7, 3)], DUST)
        elif pat_slug == "03_falling_stone":
            drops = [(22, PY - 5, 7), (106, PY - 6, 8), (92, PY + 2, 6)]
            if fi in (4, 5, 6):
                draw_cracks(under, PX, PY + 1, 18 + (fi - 4) * 5, 40, (216, 136, 86, 255), OUT_COL, n_arms=5)
            elif fi == 7:
                draw_cracks(under, PX, PY + 1, 28, 40, (186, 128, 96, 255), OUT_COL, n_arms=5)
                for i, (bx, by, br) in enumerate(drops):
                    draw_cracks(under, bx, by + br, 13, 50 + i, (238, 102, 68, 255), OUT_COL, n_arms=4)
            elif fi == 8:
                for i, (bx, by, br) in enumerate(drops):
                    draw_cracks(under, bx, by + br, 13, 50 + i, (238, 102, 68, 255), OUT_COL, n_arms=4)
                for i, (bx, by, br) in enumerate([(22, 44, 7), (106, 40, 8), (92, 54, 6), (36, 28, 5)]):
                    draw_dust_cloud(over, [(bx, by - br - 5, 3), (bx, by - br - 11, 2)], DUST)
                    draw_rubble(over, bx, by, br, 60 + i, STONE)
            elif fi == 9:
                for i, (bx, by, br) in enumerate(drops):
                    draw_cracks(under, bx, by + br, 16, 50 + i, (255, 142, 76, 255), OUT_COL, n_arms=5)
                    draw_rubble(over, bx, by, br, 60 + i, STONE)
                    draw_dust_cloud(over, [(bx - 7, by + 2, 5), (bx + 7, by + 2, 5), (bx, by - 1, 4)], DUST)
            elif fi == 10:
                for i, (bx, by, br) in enumerate(drops):
                    draw_rubble(over, bx, by + 1, br - 1, 60 + i, STONE)
                    draw_dust_cloud(over, [(bx - 10, by - 2, 4), (bx + 10, by - 2, 4)], DUST)

    # ==================== STYLE B: 다크 고딕 파편 스테인드글라스 ====================
    elif style_id == "B":
        GOTH = ((255, 224, 232, 255), (242, 64, 96, 255), (156, 32, 76, 255), (76, 22, 58, 255), OUT_COL)
        if pat_slug == "01_punishment":
            if fi in (2, 3):
                r = 14 if fi == 2 else 19
                draw_crystal_shard(under, ix - r, PY + 1, 5, 3, -90, GOTH)
                draw_crystal_shard(under, ix + r, PY + 1, 5, 3, 90, GOTH)
                draw_crystal_shard(under, ix, PY - 4, 4, 3, 0, GOTH)
                draw_crystal_shard(under, ix, PY + 6, 4, 3, 180, GOTH)
            elif fi == 4:
                draw_cracks(under, ix, PY + 1, 28, 102, (242, 64, 96, 255), OUT_COL, n_arms=6)
                draw_jagged_slash(over, PX + 2, PY - 30, 28, 44, -110, 24, 6.4, GOTH, seed=101, jagged=0.45, sparks=10)
                for ang, ox, oy, hl in [(-45, -14, -10, 11), (0, 0, -14, 13), (45, 14, -9, 10), (-75, -18, 0, 8), (75, 18, 0, 8)]:
                    draw_crystal_shard(over, ix + ox, PY + oy, hl, 4, ang, GOTH)
            elif fi == 5:
                draw_cracks(under, ix, PY + 1, 32, 102, (156, 32, 76, 255), OUT_COL, n_arms=6)
                draw_jagged_slash(over, PX + 2, PY - 28, 27, 40, -56, 24, 3.6, GOTH, seed=103, jagged=0.45, sparks=6)
                for ang, ox, oy, hl in [(-55, -20, -16, 8), (15, 6, -22, 9), (60, 22, -14, 8)]:
                    draw_crystal_shard(over, ix + ox, PY + oy, hl, 3, ang, GOTH)
            elif fi == 6:
                for ang, ox, oy in [(-55, -24, -22), (55, 25, -20)]:
                    draw_crystal_shard(over, ix + ox, PY + oy, 5, 2, ang, GOTH)
        elif pat_slug == "02_sweep":
            if fi == 4:
                draw_jagged_slash(over, PX + 4, PY - 22, 50, 21, -20, 174, 6.8, GOTH, seed=111, jagged=0.45, sparks=14)
                for sx, sy, ang in [(24, PY - 12, -115), (56, PY - 6, -95), (92, PY - 8, 95), (112, PY - 18, 70)]:
                    draw_crystal_shard(over, sx, sy, 9, 3, ang, GOTH)
            elif fi == 5:
                draw_jagged_slash(over, PX + 5, PY - 21, 49, 19, 18, 172, 4.0, GOTH, seed=112, jagged=0.48, sparks=8)
                for sx, sy, ang in [(88, PY - 10, 85), (114, PY - 22, 65)]:
                    draw_crystal_shard(over, sx, sy, 6, 2, ang, GOTH)
            elif fi == 6:
                draw_jagged_slash(over, PX + 5, PY - 20, 47, 18, 60, 168, 2.2, GOTH, seed=113, jagged=0.50, sparks=4)
        elif pat_slug == "03_falling_stone":
            drops = [(22, PY - 5, 7), (106, PY - 6, 8), (92, PY + 2, 6)]
            if fi in (4, 5, 6):
                r = 22 + (fi - 4) * 6
                for k in range(4):
                    a = k * 90 + (fi * 15)
                    sx = int(PX + math.cos(math.radians(a)) * r)
                    sy = int(PY + 1 + math.sin(math.radians(a)) * (r * 0.34))
                    draw_crystal_shard(under, sx, sy, 6, 3, a + 90, GOTH)
            elif fi == 7:
                for bx, by, br in drops:
                    draw_crystal_shard(under, bx - 9, by + br, 5, 2, -90, GOTH)
                    draw_crystal_shard(under, bx + 9, by + br, 5, 2, 90, GOTH)
                    draw_crystal_shard(under, bx, by + br - 4, 4, 2, 0, GOTH)
                    draw_crystal_shard(under, bx, by + br + 4, 4, 2, 180, GOTH)
            elif fi == 8:
                for bx, by, br in drops:
                    draw_crystal_shard(under, bx - 9, by + br, 5, 2, -90, GOTH)
                    draw_crystal_shard(under, bx + 9, by + br, 5, 2, 90, GOTH)
                for bx, by, hl in [(22, 42, 14), (106, 38, 16), (92, 52, 12), (36, 26, 10)]:
                    draw_crystal_shard(over, bx, by, hl, 5, 180, GOTH)
            elif fi == 9:
                for bx, by, br in drops:
                    draw_cracks(under, bx, by + br, 14, bx, (242, 64, 96, 255), OUT_COL, n_arms=4)
                    draw_crystal_shard(over, bx, by - 4, 13, 5, 180, GOTH)
                    draw_crystal_shard(over, bx - 7, by - 1, 7, 3, -55, GOTH)
                    draw_crystal_shard(over, bx + 7, by - 1, 7, 3, 55, GOTH)
            elif fi == 10:
                for bx, by, br in drops:
                    draw_crystal_shard(over, bx - 10, by - 6, 5, 2, -65, GOTH)
                    draw_crystal_shard(over, bx + 10, by - 6, 5, 2, 65, GOTH)

    # ==================== STYLE C: 칠흑 먹물·적혈 브러시 참격 ====================
    elif style_id == "C":
        INK = ((255, 240, 236, 255), (255, 58, 76, 255), (26, 20, 34, 255), (176, 28, 56, 255), (20, 14, 28, 255))
        INK_CLOUD = ((255, 72, 88, 255), (42, 26, 46, 255), (22, 16, 30, 255), (16, 12, 22, 255))
        if pat_slug == "01_punishment":
            if fi in (2, 3):
                w = 14 if fi == 2 else 22
                bpe.draw_sg_line(under, ix - w, PY + 1, ix + w, PY + 1, half_w=2.0, primary="pri", add_rim=True, theme=bpe.BOSS_SG_THEME)
            elif fi == 4:
                draw_cracks(under, ix, PY + 1, 30, 201, (255, 58, 76, 255), (20, 14, 28, 255), n_arms=6)
                draw_jagged_slash(over, PX + 2, PY - 30, 30, 46, -116, 26, 9.2, INK, seed=202, jagged=0.38, ink_core=True, sparks=16)
                draw_dust_cloud(over, [(ix - 10, PY - 2, 6), (ix + 2, PY - 5, 8), (ix + 12, PY - 1, 6)], INK_CLOUD)
            elif fi == 5:
                draw_cracks(under, ix, PY + 1, 34, 201, (176, 28, 56, 255), (20, 14, 28, 255), n_arms=6)
                draw_jagged_slash(over, PX + 2, PY - 28, 29, 42, -60, 26, 5.4, INK, seed=203, jagged=0.44, ink_core=True, sparks=10)
                draw_dust_cloud(over, [(ix - 16, PY - 6, 5), (ix + 16, PY - 6, 6)], INK_CLOUD)
            elif fi == 6:
                draw_jagged_slash(over, PX + 2, PY - 26, 28, 38, -16, 24, 2.8, INK, seed=204, jagged=0.48, ink_core=True, sparks=6)
        elif pat_slug == "02_sweep":
            if fi == 4:
                draw_jagged_slash(over, PX + 4, PY - 22, 52, 22, -24, 178, 9.8, INK, seed=211, jagged=0.36, ink_core=True, sparks=18)
            elif fi == 5:
                draw_jagged_slash(over, PX + 5, PY - 21, 51, 20, 16, 176, 5.6, INK, seed=212, jagged=0.44, ink_core=True, sparks=12)
            elif fi == 6:
                draw_jagged_slash(over, PX + 5, PY - 20, 49, 18, 62, 172, 2.8, INK, seed=213, jagged=0.50, ink_core=True, sparks=6)
        elif pat_slug == "03_falling_stone":
            drops = [(22, PY - 5, 7), (106, PY - 6, 8), (92, PY + 2, 6)]
            if fi in (4, 5, 6):
                draw_jagged_slash(under, PX, PY + 1, 26 + (fi - 4) * 5, 9 + (fi - 4) * 2, 0, 355, 4.2, INK, seed=220 + fi, jagged=0.35, ink_core=True, sparks=6)
            elif fi == 7:
                for i, (bx, by, br) in enumerate(drops):
                    draw_jagged_slash(under, bx, by + br, 12, 4, 0, 355, 3.0, INK, seed=230 + i, jagged=0.35, ink_core=True, sparks=3)
            elif fi == 8:
                for i, (bx, by, br) in enumerate(drops):
                    draw_jagged_slash(under, bx, by + br, 12, 4, 0, 355, 3.0, INK, seed=230 + i, jagged=0.35, ink_core=True, sparks=3)
                for i, (bx, by, br) in enumerate([(22, 44, 7), (106, 40, 8), (92, 54, 6), (36, 28, 5)]):
                    draw_lightning_bolt(over, bx, max(4, by - 26), bx, by - br, 240 + i, INK, amp=2.2)
                    draw_rubble(over, bx, by, br, 250 + i, ((255, 72, 88, 255), (56, 36, 62, 255), (26, 20, 34, 255), (255, 224, 220, 255), OUT_COL))
            elif fi == 9:
                for i, (bx, by, br) in enumerate(drops):
                    draw_cracks(under, bx, by + br, 16, 260 + i, (255, 58, 76, 255), OUT_COL, n_arms=5)
                    draw_dust_cloud(over, [(bx - 6, by, 6), (bx + 6, by, 6), (bx, by - 4, 5)], INK_CLOUD)
            elif fi == 10:
                for i, (bx, by, br) in enumerate(drops):
                    draw_dust_cloud(over, [(bx - 9, by - 3, 4), (bx + 9, by - 3, 4)], INK_CLOUD)

    # ==================== STYLE D: 고대 성채 황금·적동 룬 ====================
    elif style_id == "D":
        RUNE = ((255, 248, 220, 255), (255, 184, 54, 255), (218, 98, 42, 255), (118, 42, 34, 255), OUT_COL)
        STONE_G = ((255, 214, 118, 255), (178, 128, 86, 255), (96, 66, 62, 255), (255, 244, 200, 255), OUT_COL)
        if pat_slug == "01_punishment":
            if fi in (2, 3):
                draw_octagon_rune_seal(under, ix, PY + 1, 14 if fi == 2 else 19, 5 if fi == 2 else 7, RUNE, ticks=(fi == 3))
            elif fi == 4:
                draw_octagon_rune_seal(under, ix, PY + 1, 24, 9, RUNE, ticks=True, double=True)
                draw_jagged_slash(over, PX + 2, PY - 30, 28, 44, -108, 24, 6.2, RUNE, seed=301, jagged=0.22, sparks=10)
            elif fi == 5:
                draw_octagon_rune_seal(under, ix, PY + 1, 29, 11, RUNE, ticks=True, double=False)
                draw_jagged_slash(over, PX + 2, PY - 28, 27, 40, -58, 24, 3.6, RUNE, seed=302, jagged=0.25, sparks=6)
            elif fi == 6:
                draw_octagon_rune_seal(under, ix, PY + 1, 32, 12, RUNE, ticks=False, double=False)
        elif pat_slug == "02_sweep":
            if fi == 4:
                draw_octagon_rune_seal(under, PX + 4, PY + 1, 46, 14, RUNE, ticks=True)
                draw_jagged_slash(over, PX + 4, PY - 22, 50, 21, -20, 174, 6.4, RUNE, seed=311, jagged=0.20, sparks=12)
            elif fi == 5:
                draw_octagon_rune_seal(under, PX + 4, PY + 1, 50, 15, RUNE, ticks=False)
                draw_jagged_slash(over, PX + 5, PY - 21, 49, 19, 18, 172, 3.8, RUNE, seed=312, jagged=0.24, sparks=7)
            elif fi == 6:
                draw_jagged_slash(over, PX + 5, PY - 20, 47, 18, 56, 168, 2.2, RUNE, seed=313, jagged=0.26, sparks=4)
        elif pat_slug == "03_falling_stone":
            drops = [(22, PY - 5, 7), (106, PY - 6, 8), (92, PY + 2, 6)]
            if fi in (4, 5, 6):
                draw_octagon_rune_seal(under, PX, PY + 1, 26 + (fi - 4) * 6, 9 + (fi - 4) * 2, RUNE, ticks=(fi >= 5), double=(fi == 6))
            elif fi == 7:
                draw_octagon_rune_seal(under, PX, PY + 1, 40, 13, RUNE, ticks=False)
                for bx, by, br in drops:
                    draw_octagon_rune_seal(under, bx, by + br, 12, 5, RUNE, ticks=True)
            elif fi == 8:
                for bx, by, br in drops:
                    draw_octagon_rune_seal(under, bx, by + br, 12, 5, RUNE, ticks=True)
                for i, (bx, by, br) in enumerate([(22, 44, 7), (106, 40, 8), (92, 54, 6), (36, 28, 5)]):
                    bpe.draw_sg_line(over, bx, max(4, by - 22), bx, by - br, half_w=1.5, primary="pri", add_rim=True, theme={"rim": np.array(OUT_COL, np.uint8), "core": np.array(RUNE[0], np.uint8), "pri": np.array(RUNE[1], np.uint8), "sec": np.array(RUNE[2], np.uint8), "deep": np.array(RUNE[3], np.uint8), "rose": np.array(RUNE[1], np.uint8)})
                    draw_rubble(over, bx, by, br, 340 + i, STONE_G)
            elif fi == 9:
                for i, (bx, by, br) in enumerate(drops):
                    draw_octagon_rune_seal(under, bx, by + br, 16, 6, RUNE, ticks=True, double=True)
                    draw_rubble(over, bx, by, br, 340 + i, STONE_G)
            elif fi == 10:
                for i, (bx, by, br) in enumerate(drops):
                    draw_octagon_rune_seal(under, bx, by + br, 18, 7, RUNE, ticks=False)
                    draw_rubble(over, bx, by + 1, br - 1, 340 + i, STONE_G)

    # ==================== STYLE E: 심연 균열·암흑 번개 ====================
    elif style_id == "E":
        RIFT = ((255, 224, 255, 255), (218, 76, 255, 255), (156, 36, 138, 255), (68, 20, 92, 255), OUT_COL)
        BOLT = ((255, 232, 248, 255), (255, 72, 136, 255), (148, 42, 224, 255), (64, 20, 96, 255), OUT_COL)
        if pat_slug == "01_punishment":
            if fi in (2, 3):
                draw_cracks(under, ix, PY + 1, 14 if fi == 2 else 20, 401, (218, 76, 255, 255), OUT_COL, n_arms=5)
                if fi == 3:
                    draw_lightning_bolt(over, ix - 8, PY - 18, ix, PY + 1, 402, BOLT, amp=4.5)
            elif fi == 4:
                draw_cracks(under, ix, PY + 1, 30, 403, (255, 72, 136, 255), OUT_COL, n_arms=7)
                draw_jagged_slash(over, PX + 2, PY - 30, 29, 45, -112, 26, 7.2, RIFT, seed=404, jagged=0.45, sparks=14)
                draw_lightning_bolt(over, ix - 16, PY - 28, ix, PY + 1, 405, BOLT, amp=5.5)
                draw_lightning_bolt(over, ix + 18, PY - 22, ix, PY + 1, 406, BOLT, amp=5.5)
            elif fi == 5:
                draw_cracks(under, ix, PY + 1, 34, 403, (156, 36, 138, 255), OUT_COL, n_arms=7)
                draw_jagged_slash(over, PX + 2, PY - 28, 28, 41, -56, 25, 4.2, RIFT, seed=407, jagged=0.48, sparks=9)
                draw_lightning_bolt(over, ix - 20, PY - 10, ix + 20, PY - 6, 408, BOLT, amp=5.0)
            elif fi == 6:
                draw_lightning_bolt(over, ix - 14, PY - 4, ix + 14, PY - 14, 409, BOLT, amp=4.0)
        elif pat_slug == "02_sweep":
            if fi == 4:
                draw_jagged_slash(over, PX + 4, PY - 22, 51, 21, -22, 176, 7.6, RIFT, seed=411, jagged=0.46, sparks=16)
                draw_lightning_bolt(over, 20, PY - 18, 110, PY - 20, 412, BOLT, amp=6.0)
            elif fi == 5:
                draw_jagged_slash(over, PX + 5, PY - 21, 50, 19, 18, 174, 4.4, RIFT, seed=413, jagged=0.48, sparks=10)
                draw_lightning_bolt(over, 44, PY - 12, 114, PY - 24, 414, BOLT, amp=5.0)
            elif fi == 6:
                draw_lightning_bolt(over, 76, PY - 14, 112, PY - 22, 415, BOLT, amp=4.0)
        elif pat_slug == "03_falling_stone":
            drops = [(22, PY - 5, 7), (106, PY - 6, 8), (92, PY + 2, 6)]
            if fi in (4, 5, 6):
                draw_cracks(under, PX, PY + 1, 22 + (fi - 4) * 6, 420, (218, 76, 255, 255), OUT_COL, n_arms=6)
                if fi >= 5:
                    draw_lightning_bolt(over, PX - 18, PY - 4, PX + 18, PY - 4, 421 + fi, BOLT, amp=4.5)
            elif fi == 7:
                for i, (bx, by, br) in enumerate(drops):
                    draw_cracks(under, bx, by + br, 13, 430 + i, (255, 72, 136, 255), OUT_COL, n_arms=5)
            elif fi == 8:
                for i, (bx, by, br) in enumerate(drops):
                    draw_cracks(under, bx, by + br, 13, 430 + i, (255, 72, 136, 255), OUT_COL, n_arms=5)
                for i, (bx, by, br) in enumerate([(22, 44, 7), (106, 40, 8), (92, 54, 6), (36, 28, 5)]):
                    draw_lightning_bolt(over, bx, 4, bx, by, 440 + i, BOLT, amp=4.0)
                    draw_rubble(over, bx, by, br, 450 + i, ((255, 198, 255, 255), (156, 52, 196, 255), (56, 24, 82, 255), (255, 72, 136, 255), OUT_COL))
            elif fi == 9:
                for i, (bx, by, br) in enumerate(drops):
                    draw_cracks(under, bx, by + br, 16, 430 + i, (255, 72, 136, 255), OUT_COL, n_arms=6)
                    draw_lightning_bolt(over, bx, by - 26, bx, by + 2, 460 + i, BOLT, amp=5.0)
                    draw_rubble(over, bx, by, br, 450 + i, ((255, 198, 255, 255), (156, 52, 196, 255), (56, 24, 82, 255), (255, 72, 136, 255), OUT_COL))
            elif fi == 10:
                for i, (bx, by, br) in enumerate(drops):
                    draw_lightning_bolt(over, bx - 8, by - 4, bx + 8, by + 2, 470 + i, BOLT, amp=3.5)

    return under, over


def img_to_webp_b64(pil_img: Image.Image) -> str:
    buf = io.BytesIO()
    pil_img.save(buf, format="WEBP", lossless=True, quality=100, method=6)
    return "data:image/webp;base64," + base64.b64encode(buf.getvalue()).decode("ascii")


def main():
    print("=== Stage 1 Boss VFX 5-Style Live Proposal Builder ===")
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    styles = [
        {"id": "A", "ko": "시안 A · 물리 암석 & 먼지 타격", "en": "Physical Stone, Cracks & Cel-Dust", "tag": "마법 링 배제 · 묵직한 암석 파편·먼지 구름·철제 궤적", "accent": "#e8a264"},
        {"id": "B", "ko": "시안 B · 다크 고딕 수정 파편", "en": "Dark Gothic Shattered Crystal", "tag": "날카로운 루비·흑요석 수정 파편·고딕 마름모 균열", "accent": "#f24868"},
        {"id": "C", "ko": "시안 C · 칠흑 먹물·적혈 브러시", "en": "Black-Ink & Crimson Brush Slash", "tag": "데드셀/하데스풍 칠흑 코어 + 적혈 브러시 참격·먹물 비산", "accent": "#ff4a5e"},
        {"id": "D", "ko": "시안 D · 고대 성채 팔각 룬 인장", "en": "Ancient Fortress Octagonal Relic Runes", "tag": "쌍성탑 컨셉 일치 · 팔각 성곽 룬 인장·황금 적동 불꽃", "accent": "#ffb836"},
        {"id": "E", "ko": "시안 E · 심연 균열 & 암흑 번개", "en": "Abyssal Rift & Jagged Lightning", "tag": "레이드 보스 전용 · 보라·마젠타 지그재그 번개·균열 파편", "accent": "#d45cff"},
    ]
    pats = [
        {"slug": "01_punishment", "ko": "[1] 침입자 징벌", "n": 10, "hit": 4},
        {"slug": "02_sweep", "ko": "[2] 돌봉 휩쓸기", "n": 10, "hit": 4},
        {"slug": "03_falling_stone", "ko": "[3] 석편 낙하", "n": 12, "hit": 9},
    ]

    # Load pure Body FR strips (0% VFX!)
    body_strips = {}
    for pt in pats:
        p = BODY_ROOT / pt["slug"] / f"{pt['slug']}_body_front_right.png"
        im = Image.open(p).convert("RGBA")
        body_strips[pt["slug"]] = im

    # Build separated Under/Over VFX strips for every style x pattern
    vfx_data = {}
    peak_imgs = {}  # (style_id, slug) -> PIL composite & vfx-only at hit frame
    for st in styles:
        sid = st["id"]
        vfx_data[sid] = {}
        for pt in pats:
            slug, n, hf = pt["slug"], pt["n"], pt["hit"]
            u_frames, o_frames = [], []
            for fi in range(n):
                u_arr, o_arr = render_vfx_style(sid, slug, fi)
                u_frames.append(Image.fromarray(u_arr, "RGBA"))
                o_frames.append(Image.fromarray(o_arr, "RGBA"))
                if fi == hf:
                    b_im = body_strips[slug].crop((fi * SZ, 0, (fi + 1) * SZ, SZ))
                    comp = Image.fromarray(bpe.composite_layers(u_arr, np.array(b_im), o_arr), "RGBA")
                    vonly = Image.fromarray(bpe.composite_layers(u_arr, np.zeros((SZ, SZ, 4), np.uint8), o_arr), "RGBA")
                    peak_imgs[(sid, slug)] = (comp, vonly)
            vfx_data[sid][slug] = {
                "under": img_to_webp_b64(bpe.make_strip(u_frames)),
                "over":  img_to_webp_b64(bpe.make_strip(o_frames)),
            }
        print(f"  [STYLE {sid} OK] {st['ko']}")

    # 1. Build 2x Side-by-Side Contact Sheet PNG (5 Styles x 3 Signature Patterns, Peak Impact + VFX-Only inset)
    cell = 224
    pad = 14
    lbl_w = 240
    hdr_h = 68
    W = lbl_w + 3 * (cell + 10) + pad * 2
    H = hdr_h + 5 * (cell + 12) + pad * 2
    sheet = Image.new("RGBA", (W, H), (20, 18, 28, 255))
    dr = ImageDraw.Draw(sheet)
    f_t = bpe.get_font(20, True)
    f_s = bpe.get_font(12, False)
    f_l = bpe.get_font(14, True)
    dr.text((pad + 4, 12), "ASTELLA — 1맵 보스 전용 이펙트(VFX) 5가지 스타일 시안 비교 (본체/이펙트 100% 분리)", fill=(246, 238, 217, 255), font=f_t)
    dr.text((pad + 4, 42), "각 시안별 대표 타격 프레임: [1] 침입자 징벌(F4) · [2] 돌봉 휩쓸기(F4) · [3] 석편 낙하(F9) | 1.75× NEAREST", fill=(172, 166, 198, 255), font=f_s)

    for ri, st in enumerate(styles):
        ry = hdr_h + ri * (cell + 12)
        acc = tuple(int(st["accent"][i:i + 2], 16) for i in (1, 3, 5)) + (255,)
        dr.rounded_rectangle([pad, ry, pad + lbl_w - 10, ry + cell], radius=8, fill=(30, 27, 42, 255), outline=acc, width=2)
        dr.text((pad + 14, ry + 18), st["ko"], fill=acc, font=f_l)
        dr.text((pad + 14, ry + 44), st["en"], fill=(220, 214, 238, 255), font=f_s)
        # Wrap short Korean tag
        tag = st["tag"]
        dr.text((pad + 14, ry + 72), tag[:19], fill=(176, 170, 198, 255), font=f_s)
        if len(tag) > 19:
            dr.text((pad + 14, ry + 90), tag[19:], fill=(176, 170, 198, 255), font=f_s)
        for ci, pt in enumerate(pats):
            cx = pad + lbl_w + ci * (cell + 10)
            dr.rounded_rectangle([cx, ry, cx + cell, ry + cell], radius=8, fill=(28, 26, 40, 255), outline=(60, 54, 82, 255))
            comp, _ = peak_imgs[(st["id"], pt["slug"])]
            sheet.alpha_composite(comp.resize((cell, cell), Image.Resampling.NEAREST), (cx, ry))
            dr.text((cx + 8, ry + 6), f"{pt['ko']} (F{pt['hit']})", fill=(214, 208, 234, 255), font=f_s)

    png_path = OUT_DIR / "Preview-Stage1-VFX-5Styles.png"
    sheet.save(png_path, "PNG")
    print(f"  [PREVIEW PNG OK] {png_path}")

    # 2. Build Interactive Live-Animated 5-Style VFX Comparison HTML!
    map_b64 = ""
    if bpe.STAGE1_MAP.exists():
        mp = Image.open(bpe.STAGE1_MAP).convert("RGBA")
        crop = mp.crop((240, 120, 620, 380)).resize((256, 176), Image.Resampling.NEAREST)
        map_b64 = img_to_webp_b64(crop)

    payload = {
        "styles": styles,
        "pats": pats,
        "bodies": {slug: img_to_webp_b64(im) for slug, im in body_strips.items()},
        "vfx": vfx_data,
        "mapBg": map_b64,
    }
    data_json = json.dumps(payload, ensure_ascii=False)

    html = f"""<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>Astella — 1맵 보스 전용 이펙트(VFX) 5가지 스타일 실시간 비교</title>
<style>
  :root {{ --bg:#13121a; --panel:#1d1b27; --panel2:#262335; --border:#3b3650; --gold:#f4ca60; --ivory:#f6eed9; --muted:#a8a2be; }}
  * {{ box-sizing:border-box; }}
  body {{ margin:0; padding:14px; background:var(--bg); color:var(--ivory); font-family:"Malgun Gothic","Segoe UI",sans-serif; }}
  .wrap {{ max-width:1280px; margin:0 auto; }}
  h1 {{ margin:0 0 6px; font-size:clamp(16px,2.2vw,21px); color:var(--gold); }}
  .sub {{ margin:0 0 12px; font-size:12.5px; color:var(--muted); }}
  .bar {{ display:flex; flex-wrap:wrap; gap:8px; align-items:center; background:var(--panel); border:1px solid var(--border); border-radius:10px; padding:10px 12px; margin-bottom:12px; }}
  .grp {{ display:inline-flex; gap:5px; flex-wrap:wrap; align-items:center; }}
  .btn {{ background:var(--panel2); color:var(--ivory); border:1px solid var(--border); border-radius:6px; padding:6px 11px; font-size:12px; cursor:pointer; }}
  .btn.active {{ border-color:var(--gold); color:var(--gold); background:#342e48; font-weight:700; }}
  .grid {{ display:grid; grid-template-columns:repeat(auto-fit, minmax(360px, 1fr)); gap:12px; }}
  .card {{ background:var(--panel); border:1px solid var(--border); border-radius:10px; padding:11px; }}
  .card-hd {{ display:flex; justify-content:space-between; align-items:center; margin-bottom:6px; gap:8px; }}
  .card-title {{ font-size:14px; font-weight:700; }}
  .card-tag {{ font-size:11.5px; color:var(--muted); margin-bottom:8px; }}
  .stage {{ display:flex; justify-content:center; border:1px solid var(--border); border-radius:8px; overflow:hidden; background:#181622; }}
  canvas {{ image-rendering:pixelated; image-rendering:crisp-edges; display:block; }}
</style>
</head>
<body>
<div class="wrap">
  <h1>Astella — 1맵 보스 전용 이펙트(VFX) 5가지 스타일 실시간 비교</h1>
  <p class="sub">모든 시안은 <strong>순수 본체(21색) + 분리된 Under/Over VFX</strong>를 실시간 합성합니다. 마음에 드는 스타일(A~E)을 골라주시면 9개 패턴 전체에 적용합니다!</p>

  <div class="bar">
    <div class="grp" id="patBtns"></div>
    <div class="grp" id="layerBtns"></div>
    <div class="grp" id="bgBtns"></div>
    <button class="btn" id="pauseBtn">일시정지</button>
    <span style="font-size:12px;color:var(--muted);margin-left:6px;">FPS: <strong id="fpsVal">12</strong></span>
    <input type="range" id="fpsSlider" min="4" max="18" value="12" style="accent-color:var(--gold);" />
  </div>

  <div class="grid" id="cards"></div>
</div>

<script>
const DATA = {data_json};
const st = {{ patIdx: 0, layer: "both", bg: "dark", fps: 12, paused: false, frame: 0 }};
const bodyImgs = {{}}, vfxImgs = {{}};
let mapImg = null, lastTs = 0, acc = 0, hold = 0;

function loadImg(src) {{ return new Promise(r => {{ if (!src) {{ r(null); return; }} const i = new Image(); i.onload = () => r(i); i.src = src; }}); }}

function buildCards() {{
  const box = document.getElementById("cards"); box.innerHTML = "";
  DATA.styles.forEach(s => {{
    const el = document.createElement("div"); el.className = "card";
    el.style.borderColor = s.accent + "88";
    el.innerHTML = `<div class="card-hd"><span class="card-title" style="color:${{s.accent}}">${{s.ko}}</span><span style="font-size:11px;color:#bfb8d4">${{s.en}}</span></div>
      <div class="card-tag">${{s.tag}}</div>
      <div class="stage"><canvas id="cv_${{s.id}}" width="320" height="256"></canvas></div>`;
    box.appendChild(el);
  }});
}}

function renderBtns() {{
  const pb = document.getElementById("patBtns"); pb.innerHTML = "";
  DATA.pats.forEach((p, i) => {{
    const b = document.createElement("button"); b.className = "btn" + (st.patIdx === i ? " active" : ""); b.textContent = p.ko;
    b.onclick = () => {{ st.patIdx = i; st.frame = 0; acc = 0; hold = 0; renderBtns(); }}; pb.appendChild(b);
  }});
  const lb = document.getElementById("layerBtns"); lb.innerHTML = "";
  [["both", "본체+이펙트"], ["vfx", "이펙트만 보기"], ["body", "본체만"]].forEach(([k, lbl]) => {{
    const b = document.createElement("button"); b.className = "btn" + (st.layer === k ? " active" : ""); b.textContent = lbl;
    b.onclick = () => {{ st.layer = k; renderBtns(); }}; lb.appendChild(b);
  }});
  const bgb = document.getElementById("bgBtns"); bgb.innerHTML = "";
  [["dark", "다크 아레나"], ["map", "실제 1맵"], ["white", "흰 배경"]].forEach(([k, lbl]) => {{
    const b = document.createElement("button"); b.className = "btn" + (st.bg === k ? " active" : ""); b.textContent = lbl;
    b.onclick = () => {{ st.bg = k; renderBtns(); }}; bgb.appendChild(b);
  }});
  const pBtn = document.getElementById("pauseBtn");
  pBtn.textContent = st.paused ? "재생" : "일시정지";
  pBtn.classList.toggle("active", st.paused);
}}

function drawAll() {{
  const pat = DATA.pats[st.patIdx];
  const f = Math.min(pat.n - 1, st.frame);
  const bImg = bodyImgs[pat.slug];
  DATA.styles.forEach(s => {{
    const cv = document.getElementById("cv_" + s.id);
    if (!cv) return;
    const ctx = cv.getContext("2d");
    ctx.imageSmoothingEnabled = false;
    if (st.bg === "white") {{ ctx.fillStyle = "#ffffff"; ctx.fillRect(0, 0, cv.width, cv.height); }}
    else if (st.bg === "map" && mapImg) {{
      ctx.drawImage(mapImg, 0, 0, cv.width, cv.height);
      ctx.fillStyle = "rgba(12,10,20,0.22)"; ctx.fillRect(0, 0, cv.width, cv.height);
    }} else {{
      ctx.fillStyle = "#1a1826"; ctx.fillRect(0, 0, cv.width, cv.height);
      ctx.strokeStyle = "#342f48"; ctx.beginPath(); ctx.moveTo(20, 212); ctx.lineTo(300, 212); ctx.stroke();
    }}
    const ox = 32, oy = 0, sz = 256;
    const pair = vfxImgs[s.id][pat.slug];
    if ((st.layer === "both" || st.layer === "vfx") && pair.under) ctx.drawImage(pair.under, f * 128, 0, 128, 128, ox, oy, sz, sz);
    if ((st.layer === "both" || st.layer === "body") && bImg) ctx.drawImage(bImg, f * 128, 0, 128, 128, ox, oy, sz, sz);
    if ((st.layer === "both" || st.layer === "vfx") && pair.over) ctx.drawImage(pair.over, f * 128, 0, 128, 128, ox, oy, sz, sz);
    ctx.fillStyle = "rgba(16,14,24,0.78)"; ctx.fillRect(8, 8, 114, 22);
    ctx.fillStyle = (f === pat.hit) ? s.accent : "#d8d2ea";
    ctx.font = "12px 'Malgun Gothic', sans-serif";
    ctx.fillText("F" + f + " / F" + (pat.n - 1) + (f === pat.hit ? " HIT★" : ""), 14, 23);
  }});
}}

function tick(ts) {{
  if (!lastTs) lastTs = ts;
  const dt = Math.min(0.05, (ts - lastTs) / 1000); lastTs = ts;
  const pat = DATA.pats[st.patIdx];
  if (!st.paused) {{
    if (hold > 0) {{ hold -= dt; }}
    else {{
      acc += dt * st.fps;
      if (acc >= 1) {{
        st.frame += Math.floor(acc); acc %= 1;
        if (st.frame >= pat.n) {{ st.frame = 0; hold = 0.45; }}
      }}
    }}
  }}
  drawAll();
  requestAnimationFrame(tick);
}}

document.getElementById("pauseBtn").onclick = () => {{ st.paused = !st.paused; renderBtns(); }};
document.getElementById("fpsSlider").oninput = e => {{ st.fps = Number(e.target.value); document.getElementById("fpsVal").textContent = st.fps; }};

async function boot() {{
  buildCards(); renderBtns();
  mapImg = await loadImg(DATA.mapBg);
  await Promise.all(DATA.pats.map(async p => {{ bodyImgs[p.slug] = await loadImg(DATA.bodies[p.slug]); }}));
  for (const s of DATA.styles) {{
    vfxImgs[s.id] = {{}};
    for (const p of DATA.pats) {{
      vfxImgs[s.id][p.slug] = {{
        under: await loadImg(DATA.vfx[s.id][p.slug].under),
        over:  await loadImg(DATA.vfx[s.id][p.slug].over),
      }};
    }}
  }}
  requestAnimationFrame(tick);
}}
boot();
</script>
</body>
</html>
"""
    out_html = OUT_DIR / "index.html"
    out_html.write_text(html, encoding="utf-8")
    ROOT_HTML.write_text(html, encoding="utf-8")
    m = re.search(r"<script>(.*)</script>", html, re.S)
    tmp_js = Path(tempfile.gettempdir()) / "boss_vfx_5styles_check.js"
    tmp_js.write_text(m.group(1), encoding="utf-8")
    res = subprocess.run(["node", "--check", str(tmp_js)], capture_output=True, text=True)
    assert res.returncode == 0, f"node --check failed: {res.stderr}"
    print(f"  [5-STYLE HTML OK] {ROOT_HTML} ({ROOT_HTML.stat().st_size / 1024:.1f} KB, node --check PASS)")


if __name__ == "__main__":
    main()
