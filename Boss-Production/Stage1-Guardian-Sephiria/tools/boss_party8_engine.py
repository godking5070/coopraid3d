# -*- coding: utf-8 -*-
"""
Astella Boss Party8-Grade Animation Engine (Learned directly from Character-resource/party8_engine.py)
Provides:
  - Connected-component multi-frame sheet extraction (1x6 / 2x4 on #FFFFFF) + enclosed-hole cutout
  - Zero-Blur native block grid sampling + fixed Boss 21-color palette quantization + #211b2b seal_outline
  - Living 8-Frame 4-Dir Boss Idle (overlapping chest/head breathing, rock-solid grounded boots)
  - 6-Frame 4-Dir Boss Heavy March Walk
  - 2단계 클린 스테인드글라스 Motion Trails, Ground Shockwave Rings, and Counter/Impact Glints
  - 4-Dir Body-only (`*_body_4dir_sheet.png`) + Trail-composited (`*_4dir_sheet.png`) exports
  - 2x Frame-by-Frame Contact Preview PNG (FR + BR parity rows)
  - Interactive Boss Combat Sandbox HTML (lossless WebP < 400 KB, real Stage 1 Village Square / Dungeon / White bg,
    37px Party8 Heroes 1:1 sparring partner, Hotkeys 1-4 + Combo, WASD, 4-Dir Quad View, Frame Inspector)
"""
from __future__ import annotations

import base64
import io
import json
import math
import os
import re
import subprocess
import tempfile
from collections import deque
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageOps

REPO_ROOT = Path(__file__).resolve().parents[3]
CHAR_ROOT = Path(r"C:\Users\godki\orca\workspaces\Astella\Character-resource\Character-Production\Playable12-Sephiria-Tiny")
STAGE1_MAP = Path(r"C:\Users\godki\orca\workspaces\Astella\map-reasource\Map-Production\Part1-Square75-LargeTile-StyleA\Native-960x600\sq75_stage1_village_square.png")

DIRS = ["front_right", "front_left", "back_right", "back_left"]
IDLE_CANVAS = 96
IDLE_FOOT_X = 48
IDLE_FOOT_Y = 86

ATK_CANVAS = 128
ATK_CENTER_X = 64
ATK_FOOT_Y = 106

COL_OUTLINE = np.array([33, 27, 43, 255], dtype=np.uint8)
COL_SOFT_OUT = np.array([47, 40, 62, 255], dtype=np.uint8)

# Stage 1 Village Guardian (Card 6 / Proposal E) Exact 21-Color Party8 Palette
PAL_S1_NORMAL_E = np.array([
    [33, 27, 43],    # #211b2b crisp 1px outline
    [47, 40, 62],    # #2f283e soft inner dark
    [56, 49, 92],    # #38315c deep royal violet-indigo
    [73, 62, 84],    # #493e54 deep cool slate
    [79, 70, 110],   # #4f466e shaded indigo
    [83, 72, 124],   # #53487c vivid royal violet-indigo
    [86, 77, 120],   # #564d78 mid royal violet-indigo
    [107, 94, 111],  # #6b5e6f cool stone crease
    [109, 103, 128], # #6d6780 slate shadow
    [119, 113, 143], # #77718f lavender-slate mid
    [137, 131, 158], # #89839e cool lavender-silver
    [156, 115, 93],  # #9c735d shaded gold-bronze
    [172, 141, 123], # #ac8d7b warm antique gold
    [175, 162, 165], # #afa2a5 pale lavender-grey
    [191, 182, 186], # #bfb6ba bright silver-lavender
    [221, 213, 208], # #ddd5d0 light pearl marble
    [222, 210, 191], # #ded2bf warm pearl highlight
    [230, 184, 90],  # #e6b85a celestial gold mid
    [234, 191, 99],  # #eabf63 celestial gold bright
    [237, 229, 214], # #ede5d6 bright ivory pearl
    [251, 245, 233], # #fbf5e9 pure luminous pearl highlight
], dtype=np.float32)

# Stage 1 Village Guardian Boss-Exclusive Threat VFX Palette (Zero overlap with Playable Party Cyan/Blue!)
BOSS_SG_THEME = {
    "rim":  np.array([33, 27, 43, 255], dtype=np.uint8),
    "core": np.array([255, 232, 220, 255], dtype=np.uint8),  # hot ember cream
    "pri":  np.array([255, 77, 90, 255], dtype=np.uint8),    # boss threat crimson
    "sec":  np.array([204, 42, 74, 255], dtype=np.uint8),    # blood ruby glass
    "deep": np.array([104, 24, 52, 255], dtype=np.uint8),    # dark crimson shadow
    "rose": np.array([255, 138, 76, 255], dtype=np.uint8),   # magma ember accent
}


def get_font(size=14, bold=False):
    for p in (
        r"C:\Windows\Fonts\malgunbd.ttf" if bold else r"C:\Windows\Fonts\malgun.ttf",
        r"C:\Windows\Fonts\arialbd.ttf" if bold else r"C:\Windows\Fonts\arial.ttf",
    ):
        if os.path.exists(p):
            try:
                return ImageFont.truetype(p, size)
            except Exception:
                pass
    return ImageFont.load_default()


def put_px(arr, x, y, col):
    h, w = arr.shape[:2]
    if 0 <= x < w and 0 <= y < h:
        arr[y, x] = col


def make_strip(imgs):
    w, h = imgs[0].size
    out = Image.new("RGBA", (w * len(imgs), h), (0, 0, 0, 0))
    for i, im in enumerate(imgs):
        out.paste(im, (i * w, 0))
    return out


def img_to_webp_b64(pil_img):
    buf = io.BytesIO()
    pil_img.save(buf, format="WEBP", lossless=True, quality=100, method=6)
    return "data:image/webp;base64," + base64.b64encode(buf.getvalue()).decode("ascii")


# ---------------------------------------------------------------------------
# 1. Connected-Component Multi-Frame Extraction + Zero-Blur Native Grid
# ---------------------------------------------------------------------------
def extract_ordered_components(rgb_arr, rows, cols, min_area=1200):
    """Extract exact (rows * cols) boss frames from pure white #FFFFFF background (auto-supports green fallback too!)."""
    H, W, _ = rgb_arr.shape
    # Detect whether background is pure white or chroma-key green from 4 corners
    corners = np.array([rgb_arr[2, 2], rgb_arr[2, W - 3], rgb_arr[H - 3, 2], rgb_arr[H - 3, W - 3]], dtype=np.int32)
    is_green_bg = bool((corners[:, 1] > 180).all() and (corners[:, 0] < 90).all() and (corners[:, 2] < 90).all())
    if is_green_bg:
        is_bg_pix = (rgb_arr[:, :, 1].astype(np.int32) > 150) & (rgb_arr[:, :, 1].astype(np.int32) - rgb_arr[:, :, 0].astype(np.int32) > 55) & (rgb_arr[:, :, 1].astype(np.int32) - rgb_arr[:, :, 2].astype(np.int32) > 55)
    else:
        is_bg_pix = (rgb_arr[:, :, 0] > 236) & (rgb_arr[:, :, 1] > 236) & (rgb_arr[:, :, 2] > 236)

    ext_bg = np.zeros((H, W), dtype=bool)
    q = deque()
    for x in range(W):
        if is_bg_pix[0, x]:
            ext_bg[0, x] = True; q.append((0, x))
        if is_bg_pix[H - 1, x]:
            ext_bg[H - 1, x] = True; q.append((H - 1, x))
    for y in range(H):
        if is_bg_pix[y, 0] and not ext_bg[y, 0]:
            ext_bg[y, 0] = True; q.append((y, 0))
        if is_bg_pix[y, W - 1] and not ext_bg[y, W - 1]:
            ext_bg[y, W - 1] = True; q.append((y, W - 1))

    while q:
        cy, cx = q.popleft()
        for dy, dx in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            ny, nx = cy + dy, cx + dx
            if 0 <= ny < H and 0 <= nx < W and not ext_bg[ny, nx] and is_bg_pix[ny, nx]:
                ext_bg[ny, nx] = True
                q.append((ny, nx))

    fg = ~ext_bg

    # Punch out enclosed pure-white (#FFFFFF) background pockets trapped between mace/shield/legs
    if not is_green_bg:
        int_nw = fg & is_bg_pix
        if int_nw.any():
            fys_all = np.where(fg)[0]
            sprite_h_est = (int(fys_all.max()) - int(fys_all.min()) + 1) / max(1, rows) if len(fys_all) else 240.0
            px_u = max(2.5, sprite_h_est / 62.0)
            min_hole_area = max(55, int(2.2 * px_u * px_u))
            min_hole_span = max(5, int(0.8 * px_u))
            pure250 = (rgb_arr[:, :, 0] >= 250) & (rgb_arr[:, :, 1] >= 250) & (rgb_arr[:, :, 2] >= 250)
            lum = 0.299 * rgb_arr[:, :, 0] + 0.587 * rgb_arr[:, :, 1] + 0.114 * rgb_arr[:, :, 2]
            sat = np.max(rgb_arr, axis=2).astype(np.int32) - np.min(rgb_arr, axis=2).astype(np.int32)
            is_wall = (lum < 185.0) | (sat > 38)
            vis_h = np.zeros((H, W), dtype=bool)
            hole_mask = np.zeros((H, W), dtype=bool)
            for y in range(H):
                for x in range(W):
                    if int_nw[y, x] and not vis_h[y, x]:
                        hq = deque([(y, x)])
                        vis_h[y, x] = True
                        pts, bdr = [], []
                        while hq:
                            cy, cx = hq.popleft()
                            pts.append((cy, cx))
                            for dy, dx in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                                ny, nx = cy + dy, cx + dx
                                if 0 <= ny < H and 0 <= nx < W:
                                    if int_nw[ny, nx] and not vis_h[ny, nx]:
                                        vis_h[ny, nx] = True
                                        hq.append((ny, nx))
                                    elif not int_nw[ny, nx]:
                                        bdr.append((ny, nx))
                        if len(pts) < min_hole_area:
                            continue
                        pys = [p[0] for p in pts]; pxs = [p[1] for p in pts]
                        if min(max(pxs) - min(pxs) + 1, max(pys) - min(pys) + 1) < min_hole_span:
                            continue
                        vals = rgb_arr[pys, pxs]
                        med = np.median(vals, axis=0)
                        if float(med.min()) < 252.0 or float(med.max() - med.min()) > 3.0:
                            continue
                        if float(pure250[pys, pxs].mean()) < 0.68:
                            continue
                        wall_hits = sum(
                            1 for by, bx in bdr
                            if is_wall[max(0, by - 1):min(H, by + 2), max(0, bx - 1):min(W, bx + 2)].any()
                        )
                        if wall_hits / max(1, len(bdr)) >= 0.86:
                            hole_mask[pys, pxs] = True
            if hole_mask.any():
                fg[hole_mask] = False

    expected = rows * cols
    if expected == 1:
        ys, xs = np.where(fg)
        y0, y1 = int(ys.min()), int(ys.max()) + 1
        x0, x1 = int(xs.min()), int(xs.max()) + 1
        return [(rgb_arr[y0:y1, x0:x1].copy(), fg[y0:y1, x0:x1].copy(), (x0, y0, x1, y1))]

    # Connected-components check first
    labels = np.zeros((H, W), dtype=np.int32)
    cur_lbl = 0
    comps = []
    for y in range(H):
        for x in range(W):
            if fg[y, x] and labels[y, x] == 0:
                cur_lbl += 1
                cq = deque([(y, x)])
                labels[y, x] = cur_lbl
                ys, xs = [y], [x]
                while cq:
                    cy, cx = cq.popleft()
                    for dy in (-1, 0, 1):
                        for dx in (-1, 0, 1):
                            if dy == 0 and dx == 0:
                                continue
                            ny, nx = cy + dy, cx + dx
                            if 0 <= ny < H and 0 <= nx < W and fg[ny, nx] and labels[ny, nx] == 0:
                                labels[ny, nx] = cur_lbl
                                cq.append((ny, nx))
                                ys.append(ny); xs.append(nx)
                comps.append((cur_lbl, min(xs), min(ys), max(xs) + 1, max(ys) + 1, len(ys)))

    mains = [c for c in comps if c[5] >= min_area]
    if len(mains) == expected:
        if rows == 1:
            mains.sort(key=lambda c: (c[1] + c[3]) / 2.0)
        else:
            mains.sort(key=lambda c: (c[2] + c[4]) / 2.0)
            ordered = []
            for r in range(rows):
                ordered.extend(sorted(mains[r * cols:(r + 1) * cols], key=lambda c: (c[1] + c[3]) / 2.0))
            mains = ordered
        m_boxes = [[c[0], c[1], c[2], c[3], c[4], {c[0]}] for c in mains]
        for lbl, x0, y0, x1, y1, area in comps:
            if area >= min_area or area < 15:
                continue
            scx, scy = (x0 + x1) / 2.0, (y0 + y1) / 2.0
            best_i, best_d = -1, 1e9
            for i, mb in enumerate(m_boxes):
                dx = max(0.0, mb[1] - scx, scx - mb[3])
                dy = max(0.0, mb[2] - scy, scy - mb[4])
                d = math.hypot(dx, dy)
                if d < best_d:
                    best_d = d; best_i = i
            if best_i >= 0 and best_d <= 48:
                mb = m_boxes[best_i]
                mb[1] = min(mb[1], x0); mb[2] = min(mb[2], y0)
                mb[3] = max(mb[3], x1); mb[4] = max(mb[4], y1)
                mb[5].add(lbl)
        return [
            (rgb_arr[y0:y1, x0:x1].copy(), np.isin(labels[y0:y1, x0:x1], list(lbl_set)), (x0, y0, x1, y1))
            for _, x0, y0, x1, y1, lbl_set in m_boxes
        ]

    # Clean equal-grid fallback
    cell_w = W / float(cols)
    cell_h = H / float(rows)
    results = []
    for r in range(rows):
        for c in range(cols):
            gx0 = int(round(c * cell_w)); gx1 = int(round((c + 1) * cell_w))
            gy0 = int(round(r * cell_h)); gy1 = int(round((r + 1) * cell_h))
            sm = fg[gy0:gy1, gx0:gx1]
            ys, xs = np.where(sm)
            assert len(ys) > 50, f"Empty cell ({r},{c}) in grid fallback"
            y0, y1 = gy0 + int(ys.min()), gy0 + int(ys.max()) + 1
            x0, x1 = gx0 + int(xs.min()), gx0 + int(xs.max()) + 1
            results.append((rgb_arr[y0:y1, x0:x1].copy(), fg[y0:y1, x0:x1].copy(), (x0, y0, x1, y1)))
    return results


def quantize_rgb_to_palette(rgb_arr, mask, palette_rgb):
    h, w, _ = rgb_arr.shape
    out = np.zeros((h, w, 4), dtype=np.uint8)
    ys, xs = np.where(mask)
    if len(ys) == 0:
        return out
    pix = rgb_arr[ys, xs].astype(np.float32)
    weights = np.array([2.2, 4.0, 3.0], dtype=np.float32)
    diff = pix[:, None, :] - palette_rgb[None, :, :]
    dist = np.sum((diff ** 2) * weights[None, None, :], axis=2)
    idx = np.argmin(dist, axis=1)
    out[ys, xs, :3] = palette_rgb[idx].astype(np.uint8)
    out[ys, xs, 3] = 255
    return out


def resample_native_block_grid(sub_rgb, sub_mask, step, palette_rgb):
    h, w = sub_mask.shape
    gw = max(1, int(round(w / step)))
    gh = max(1, int(round(h / step)))
    sampled_rgb = np.zeros((gh, gw, 3), dtype=np.uint8)
    sampled_mask = np.zeros((gh, gw), dtype=bool)
    for gy in range(gh):
        yc = (gy + 0.5) * step
        ya = max(0, int(math.floor(yc - step * 0.28)))
        yb = min(h, max(ya + 1, int(math.ceil(yc + step * 0.28))))
        for gx in range(gw):
            xc = (gx + 0.5) * step
            xa = max(0, int(math.floor(xc - step * 0.28)))
            xb = min(w, max(xa + 1, int(math.ceil(xc + step * 0.28))))
            m_blk = sub_mask[ya:yb, xa:xb]
            if m_blk.mean() >= 0.45:
                pix = sub_rgb[ya:yb, xa:xb][m_blk]
                sampled_rgb[gy, gx] = np.median(pix, axis=0).astype(np.uint8)
                sampled_mask[gy, gx] = True
    return quantize_rgb_to_palette(sampled_rgb, sampled_mask, palette_rgb)


def seal_outline(arr):
    """Strip 1px JPEG halo specks sitting outside the #211b2b outline."""
    h, w, _ = arr.shape
    out = arr.copy()
    OUTLINE_COLS = {(33, 27, 43), (47, 40, 62)}
    for _ in range(2):
        alpha = out[:, :, 3] >= 128
        to_clear = []
        for y in range(1, h - 1):
            for x in range(1, w - 1):
                if not alpha[y, x]:
                    continue
                rgb = (int(out[y, x, 0]), int(out[y, x, 1]), int(out[y, x, 2]))
                if rgb in OUTLINE_COLS:
                    continue
                nbs = []
                bg_cnt = 0
                for dy, dx in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                    if alpha[y + dy, x + dx]:
                        nbs.append((int(out[y + dy, x + dx, 0]), int(out[y + dy, x + dx, 1]), int(out[y + dy, x + dx, 2])))
                    else:
                        bg_cnt += 1
                is_pale = (rgb[0] >= 180 and rgb[1] >= 175 and rgb[2] >= 175) or (
                    abs(rgb[0] - rgb[1]) <= 22 and abs(rgb[1] - rgb[2]) <= 22 and rgb[0] >= 100
                )
                if len(nbs) <= 1 and rgb[0] > 210 and rgb[1] > 210 and rgb[2] > 210:
                    to_clear.append((y, x))
                elif bg_cnt >= 2 and is_pale and len(nbs) >= 1 and all(c in OUTLINE_COLS for c in nbs):
                    to_clear.append((y, x))
        if not to_clear:
            break
        for y, x in to_clear:
            out[y, x] = 0
    return out


def prune_small(arr, min_px=12):
    h, w, _ = arr.shape
    vis = np.zeros((h, w), dtype=bool)
    for y in range(h):
        for x in range(w):
            if arr[y, x, 3] >= 128 and not vis[y, x]:
                q = deque([(y, x)])
                vis[y, x] = True
                pts = []
                while q:
                    cy, cx = q.popleft()
                    pts.append((cy, cx))
                    for dy in (-1, 0, 1):
                        for dx in (-1, 0, 1):
                            if dy == 0 and dx == 0:
                                continue
                            ny, nx = cy + dy, cx + dx
                            if 0 <= ny < h and 0 <= nx < w and arr[ny, nx, 3] >= 128 and not vis[ny, nx]:
                                vis[ny, nx] = True
                                q.append((ny, nx))
                if len(pts) < min_px:
                    for py, px in pts:
                        arr[py, px] = 0
    return arr


# ---------------------------------------------------------------------------
# 2. Living 8-Frame 4-Dir Boss Idle & 6-Frame 4-Dir Heavy Knight Walk
# ---------------------------------------------------------------------------
def build_boss_living_idle_8f(base_fr: Image.Image, base_br: Image.Image, p4c_mod) -> dict[str, list[Image.Image]]:
    """
    8-Frame living boss Idle with overlapping torso/shoulder-collar breath and rock-solid planted boots!
    Chest/arms/weapons rise -1px on F2,F3,F4; Collar/Helm rises -1px on F3,F4,F5 (classic 1F follow-through).
    Feet stay 100% anchored using p4c's exact foot corridor mask!
    """
    chest_dy = [0, 0, -1, -1, -1,  0, 0, 0]
    head_dy  = [0, 0,  0, -1, -1, -1, 0, 0]

    def anim_one(im: Image.Image, dir_key: str) -> list[Image.Image]:
        arr = np.array(im)
        H, W = arr.shape[:2]
        fg = arr[:, :, 3] >= 128
        ys, _ = np.where(fg)
        foot_y = int(ys.max())
        head_cut = foot_y - 38   # top collar & helm crown region
        foot_mask, foot_comps = p4c_mod.get_boss_foot_masks(arr, "s1_guardian", False, dir_key, mode="idle")
        body_mask = fg & (~foot_mask)

        frames = []
        for fi in range(8):
            cdy = chest_dy[fi]
            hdy = head_dy[fi]
            out = np.zeros_like(arr)
            # 1) Planted boots rock-solid
            out[foot_mask] = arr[foot_mask]
            # 2) Bridge top ankle row on rise so legs never split
            if cdy < 0:
                for cm in foot_comps:
                    fys = np.where(cm)[0]
                    if len(fys) > 0:
                        ay = int(fys.min())
                        top_row = cm & (np.arange(H)[:, None] == ay)
                        br = p4c_mod._shift_masked(arr, top_row, 0, -1)
                        out[br[:, :, 3] > 0] = br[br[:, :, 3] > 0]
            # 3) Torso, arms, mace, shield shift by cdy
            lower_body = body_mask & (np.arange(H)[:, None] >= head_cut)
            sh_b = p4c_mod._shift_masked(arr, lower_body, 0, cdy)
            out[sh_b[:, :, 3] > 0] = sh_b[sh_b[:, :, 3] > 0]
            # 4) Upper collar/helm shifts by hdy (1-frame follow-through!)
            upper_head = body_mask & (np.arange(H)[:, None] < head_cut + 2)
            # Keep backing row when head rises higher than chest
            if hdy < cdy:
                neck_row = body_mask & (np.arange(H)[:, None] == head_cut)
                sh_n = p4c_mod._shift_masked(arr, neck_row, 0, cdy)
                out[sh_n[:, :, 3] > 0] = sh_n[sh_n[:, :, 3] > 0]
            sh_h = p4c_mod._shift_masked(arr, upper_head, 0, hdy)
            out[sh_h[:, :, 3] > 0] = sh_h[sh_h[:, :, 3] > 0]
            # 5) Subtle golden shield/tabard glint on peak F4
            if fi == 4:
                sub = out[foot_y - 42:foot_y - 14, 24:74]
                r, g, b, a = sub[:, :, 0].astype(int), sub[:, :, 1].astype(int), sub[:, :, 2].astype(int), sub[:, :, 3]
                gm = (a > 0) & (r > 220) & (g > 175) & (b < 115)
                gys, gxs = np.where(gm)
                if len(gxs) > 0:
                    mid = len(gxs) // 2
                    out[int(gys[mid]) + (foot_y - 42), int(gxs[mid]) + 24] = (255, 253, 242, 255)
            frames.append(Image.fromarray(out, "RGBA"))
        return frames

    fr = anim_one(base_fr, "front_right")
    br = anim_one(base_br, "back_right")
    return {
        "front_right": fr,
        "front_left":  [ImageOps.mirror(x) for x in fr],
        "back_right":  br,
        "back_left":   [ImageOps.mirror(x) for x in br],
    }


def build_boss_walk_6f(base_fr: Image.Image, base_br: Image.Image, p4c_mod) -> dict[str, list[Image.Image]]:
    """6-Frame heavy armored knight march (Contact A, Down A, Pass A, Contact B, Down B, Pass B)."""
    # (a_dx, a_dy, b_dx, b_dy, u_dx, u_dy)
    sched = [
        ( 2,  0, -1, -2,  1,  0),  # F0 Contact A
        ( 1,  0, -1,  0,  0,  1),  # F1 Heavy Down A
        ( 0, -1,  0, -1,  0, -1),  # F2 Lift Pass A
        (-1, -2,  2,  0, -1,  0),  # F3 Contact B
        (-1,  0,  1,  0,  0,  1),  # F4 Heavy Down B
        ( 0, -1,  0, -1,  0, -1),  # F5 Lift Pass B
    ]

    def anim_one(im: Image.Image, dir_key: str) -> list[Image.Image]:
        arr = np.array(im)
        H, W = arr.shape[:2]
        fg = arr[:, :, 3] >= 128
        leg_mask, leg_comps = p4c_mod.get_boss_foot_masks(arr, "s1_guardian", False, dir_key, mode="walk")
        upper_mask = fg & (~leg_mask)
        group_a = np.zeros((H, W), dtype=bool)
        group_b = np.zeros((H, W), dtype=bool)
        for i, cm in enumerate(leg_comps):
            if i % 2 == 0:
                group_a |= cm
            else:
                group_b |= cm

        frames = []
        for a_dx, a_dy, b_dx, b_dy, u_dx, u_dy in sched:
            out = np.zeros_like(arr)
            la = p4c_mod._shift_masked(arr, group_a, a_dx, a_dy)
            lb = p4c_mod._shift_masked(arr, group_b, b_dx, b_dy)
            if a_dy < b_dy:
                out[lb[:, :, 3] > 0] = lb[lb[:, :, 3] > 0]
                out[la[:, :, 3] > 0] = la[la[:, :, 3] > 0]
            else:
                out[la[:, :, 3] > 0] = la[la[:, :, 3] > 0]
                out[lb[:, :, 3] > 0] = lb[lb[:, :, 3] > 0]
            # Bridge top ankle when body lifts
            if u_dy < 0:
                for cm in leg_comps:
                    ys = np.where(cm)[0]
                    if len(ys) > 0:
                        top_r = cm & (np.arange(H)[:, None] == int(ys.min()))
                        br = p4c_mod._shift_masked(arr, top_r, 0, -1)
                        out[br[:, :, 3] > 0] = br[br[:, :, 3] > 0]
            up = p4c_mod._shift_masked(arr, upper_mask, u_dx, u_dy)
            out[up[:, :, 3] > 0] = up[up[:, :, 3] > 0]
            frames.append(Image.fromarray(out, "RGBA"))
        return frames

    fr = anim_one(base_fr, "front_right")
    br = anim_one(base_br, "back_right")
    return {
        "front_right": fr,
        "front_left":  [ImageOps.mirror(x) for x in fr],
        "back_right":  br,
        "back_left":   [ImageOps.mirror(x) for x in br],
    }


# ---------------------------------------------------------------------------
# 3. 2단계 클린 스테인드글라스 Boss Trail & Shockwave VFX Primitives
# ---------------------------------------------------------------------------
def draw_sg_arc(canvas, cx, cy, rx, ry, deg_start, deg_end, thick=4.8, primary="pri", add_rim=True, fade=False, theme=None):
    th = theme or BOSS_SG_THEME
    h, w = canvas.shape[:2]
    t_core = th["core"]
    t_pri  = th["pri"] if primary == "pri" else th["sec"]
    t_sec  = th["sec"] if primary == "pri" else th["pri"]
    t_deep = th["deep"]
    t_rose = th["rose"]
    t_rim  = th["rim"]

    a0, a1 = math.radians(deg_start), math.radians(deg_end)
    if a1 < a0:
        a0, a1 = a1, a0
    span = max(0.05, a1 - a0)

    x_min = max(1, int(math.floor(cx - rx - thick - 2)))
    x_max = min(w - 2, int(math.ceil(cx + rx + thick + 2)))
    y_min = max(1, int(math.floor(cy - ry - thick - 2)))
    y_max = min(h - 2, int(math.ceil(cy + ry + thick + 2)))

    fill_mask = np.zeros((h, w), dtype=bool)
    for y in range(y_min, y_max + 1):
        dy = (y - cy) / max(1.0, float(ry))
        for x in range(x_min, x_max + 1):
            dx = (x - cx) / max(1.0, float(rx))
            rad = math.hypot(dx, dy)
            if rad < 0.22 or rad > 1.38:
                continue
            ang = math.atan2(dy, dx)
            while ang < a0 - 1e-6:
                ang += 2 * math.pi
            if ang > a1 + 1e-6:
                continue
            u = (ang - a0) / span
            taper = math.sin(max(0.0, min(1.0, u)) * math.pi) ** 0.55 if span < 5.8 else 1.0
            local_t = max(1.2, thick * taper)
            r_px = (rad - 1.0) * math.sqrt(rx * ry)
            if -local_t <= r_px <= 0.7:
                fill_mask[y, x] = True
                rel = (r_px + local_t) / (local_t + 0.7)
                if fade:
                    col = t_core if rel > 0.74 else (t_pri if rel > 0.38 else t_sec)
                else:
                    if rel > 0.74:
                        col = t_core
                    elif rel > 0.48:
                        col = t_pri
                    elif rel > 0.24:
                        col = t_sec
                    else:
                        col = t_rose if ((x + y) % 5 == 0 and u > 0.62) else t_deep
                canvas[y, x] = col

    if add_rim:
        ys, xs = np.where(fill_mask)
        for y, x in zip(ys, xs):
            for dy, dx in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                ny, nx = y + dy, x + dx
                if 0 <= ny < h and 0 <= nx < w and not fill_mask[ny, nx] and canvas[ny, nx, 3] < 128:
                    canvas[ny, nx] = t_rim


def draw_sg_line(canvas, x0, y0, x1, y1, half_w=2.4, primary="pri", add_rim=True, theme=None):
    th = theme or BOSS_SG_THEME
    h, w = canvas.shape[:2]
    t_core = th["core"]
    t_pri  = th["pri"] if primary == "pri" else th["sec"]
    t_sec  = th["sec"] if primary == "pri" else th["pri"]
    t_rim  = th["rim"]

    vx, vy = float(x1 - x0), float(y1 - y0)
    length = max(1.0, math.hypot(vx, vy))
    ux, uy = vx / length, vy / length
    nx, ny = -uy, ux

    bx0 = max(1, int(math.floor(min(x0, x1) - half_w - 2)))
    bx1 = min(w - 2, int(math.ceil(max(x0, x1) + half_w + 2)))
    by0 = max(1, int(math.floor(min(y0, y1) - half_w - 2)))
    by1 = min(h - 2, int(math.ceil(max(y0, y1) + half_w + 2)))

    fill_mask = np.zeros((h, w), dtype=bool)
    for y in range(by0, by1 + 1):
        for x in range(bx0, bx1 + 1):
            px, py = x - x0, y - y0
            t = (px * ux + py * uy) / length
            if t < -0.02 or t > 1.02:
                continue
            d = abs(px * nx + py * ny)
            taper = math.sin(max(0.0, min(1.0, t)) * math.pi) ** 0.45
            hw = max(0.85, half_w * taper)
            if d <= hw:
                fill_mask[y, x] = True
                rel = 1.0 - (d / max(0.01, hw))
                canvas[y, x] = t_core if rel > 0.56 else (t_pri if rel > 0.25 else t_sec)

    if add_rim:
        ys, xs = np.where(fill_mask)
        for y, x in zip(ys, xs):
            for dy, dx in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                ry, rx = y + dy, x + dx
                if 0 <= ry < h and 0 <= rx < w and not fill_mask[ry, rx] and canvas[ry, rx, 3] < 128:
                    canvas[ry, rx] = t_rim


def draw_star_glint(canvas, cx, cy, radius=4, theme=None):
    th = theme or BOSS_SG_THEME
    put_px(canvas, cx, cy, th["core"])
    for d in range(1, radius + 1):
        c = th["pri"] if d < radius else th["sec"]
        put_px(canvas, cx - d, cy, c)
        put_px(canvas, cx + d, cy, c)
        put_px(canvas, cx, cy - d, c)
        put_px(canvas, cx, cy + d, c)


def composite_layers(under, body, over):
    out = under.copy()
    m_b = body[:, :, 3] >= 128
    out[m_b] = body[m_b]
    m_o = over[:, :, 3] >= 128
    out[m_o] = over[m_o]
    return out


# ---------------------------------------------------------------------------
# 4. Multi-Frame Boss Pattern Sheet Extraction (128x128, FOOT=(64, 108))
# ---------------------------------------------------------------------------
def extract_boss_pattern_strip(
    raw_path, rows, cols, recover_idx, lunge_x, jump_y, palette_rgb,
    target_h=62.0, max_w=108.0,
):
    """Extract 1x6 or 2x4 boss pattern sheet to 128x128 RGBA calibrated to exact recover standing height."""
    im = Image.open(raw_path).convert("RGB")
    comps = extract_ordered_components(np.array(im), rows, cols)
    rec_h = comps[recover_idx][1].shape[0]
    step = rec_h / float(target_h)

    frames_body = []
    for fi, (sub_rgb, sub_mask, _) in enumerate(comps):
        # Prevent extremely wide lunge frame from overflowing 128px canvas
        f_step = step
        if sub_mask.shape[1] / f_step > max_w:
            f_step = sub_mask.shape[1] / max_w
        g = resample_native_block_grid(sub_rgb, sub_mask, f_step, palette_rgb)
        ys, xs = np.where(g[:, :, 3] >= 128)
        if len(ys) == 0:
            frames_body.append(np.zeros((ATK_CANVAS, ATK_CANVAS, 4), dtype=np.uint8))
            continue
        fl = int(ys.max())
        # Anchor horizontally to central torso band [fl-44 .. fl-16] so extended mace/shield swings don't jerk torso!
        m_t = (ys >= fl - 44) & (ys <= fl - 16)
        cx = int(round(float(np.median(xs[m_t])))) if m_t.any() else int(round(float(np.median(xs))))

        canvas = np.zeros((ATK_CANVAS, ATK_CANVAS, 4), dtype=np.uint8)
        ox = int(round(ATK_CENTER_X + lunge_x[fi] - cx))
        oy = int(round(ATK_FOOT_Y + jump_y[fi] - fl))
        gh, gw = g.shape[:2]
        for y in range(gh):
            ny = oy + y
            if 0 <= ny < ATK_CANVAS:
                for x in range(gw):
                    nx = ox + x
                    if 0 <= nx < ATK_CANVAS and g[y, x, 3] >= 128:
                        canvas[ny, nx] = g[y, x]
        canvas = seal_outline(canvas)
        canvas = prune_small(canvas, min_px=12)
        frames_body.append(canvas)
    return frames_body


def build_patterns_preview_png(boss_ko, all_results, out_path, mode="comp"):
    """Build crisp inspection sheet (mode: 'comp' | 'body' | 'vfx') with FR + BR rows."""
    key_fr = "fr_vfx" if mode == "comp" else ("fr_body" if mode == "body" else "fr_vfx_only")
    key_br = "br_vfx" if mode == "comp" else ("br_body" if mode == "body" else "br_vfx_only")
    max_cols = max(len(r[key_fr]) for r in all_results)
    cell_w, cell_h = (144, 144) if max_cols >= 11 else ((160, 160) if max_cols >= 9 else (192, 192))
    lbl_w = 216
    pad = 14
    header_h = 70
    n_rows = len(all_results) * 2
    W = lbl_w + max_cols * (cell_w + 6) + pad * 2
    H = header_h + n_rows * (cell_h + 10) + pad * 2

    im = Image.new("RGBA", (W, H), (22, 20, 30, 255))
    dr = ImageDraw.Draw(im)
    f_title = get_font(20, True)
    f_sub = get_font(12, False)
    f_lbl = get_font(14, True)
    f_sm = get_font(11, False)

    mode_ko = "본체+이펙트 합성 미리보기 (시안 A · 물리 암석·먼지)" if mode == "comp" else ("순수 본체 전용 (Unity Body · 이펙트/틴트 0%)" if mode == "body" else "순수 이펙트 전용 (Unity VFX · 시안 A 물리 암석·먼지)")
    names = " · ".join(f"[{r['pattern']['key']}] {r['pattern']['ko']}({len(r[key_fr])}F)" for r in all_results)
    dr.text((pad + 6, 12), f"ASTELLA — {boss_ko} (6번 시안 E · 21색) 공식 패턴 {len(all_results)}종 — {mode_ko}", fill=(246, 238, 217, 255), font=f_title)
    dr.text((pad + 6, 42), f"{names[:135]}{'...' if len(names) > 135 else ''} | Unity 본체/이펙트 완전 분리 · #211b2b 외곽선", fill=(172, 166, 198, 255), font=f_sub)

    row_i = 0
    accents = [
        (255, 86, 98, 255),    # 1 Punishment
        (255, 108, 84, 255),   # 2 Sweep
        (255, 142, 68, 255),   # 3 FallingStone
        (255, 116, 62, 255),   # 4 PlazaSlam
        (255, 184, 58, 255),   # 5 GateCharge
        (255, 174, 52, 255),   # 6 Resonance
        (196, 92, 255, 255),   # 7 ShieldPush (+)
        (255, 118, 72, 255),   # 8 LineFracture
        (212, 82, 196, 255),   # 9 Overload/Groggy
        (224, 212, 194, 255),  # 10 AutoAttack
        (255, 152, 76, 255),   # 11 PlazaDonut (외파)
        (178, 118, 255, 255),  # 12 ShieldPushX (교차 ×)
        (255, 74, 74, 255),    # 13 EnrageCollapse (광장 붕괴)
        (164, 156, 184, 255),  # 14 Death (처치 붕괴)
    ]
    for si, res in enumerate(all_results):
        pt = res["pattern"]
        acc = accents[si % len(accents)]
        for dir_tag, frames in [("FR 정면-우 →", res[key_fr]), ("BR 후면-우 ↗", res[key_br])]:
            ry = header_h + row_i * (cell_h + 10)
            dr.rounded_rectangle([pad, ry, pad + lbl_w - 10, ry + cell_h], radius=8, fill=(32, 29, 44, 255), outline=(64, 58, 86, 255))
            dr.rectangle([pad + 8, ry + 14, pad + 14, ry + 52], fill=acc)
            dr.text((pad + 22, ry + 14), f"[{pt['key']}] {pt['ko']}", fill=acc, font=f_lbl)
            dr.text((pad + 22, ry + 38), dir_tag, fill=(235, 230, 245, 255), font=f_sm)
            dr.text((pad + 22, ry + 60), f"128×128 · {len(frames)}F · {int(pt['fps'])} FPS", fill=(160, 154, 184, 255), font=f_sm)
            dr.text((pad + 22, ry + 82), f"Hit: F{pt['hit_frame']}", fill=(140, 224, 200, 255), font=f_sm)
            dr.text((pad + 22, ry + 104), pt["en"], fill=(146, 142, 174, 255), font=f_sm)

            for fi, fimg in enumerate(frames):
                cx = pad + lbl_w + fi * (cell_w + 6)
                is_hit = (fi == pt["hit_frame"])
                bg = (42, 36, 60, 255) if is_hit else (30, 28, 42, 255)
                bd = acc if is_hit else (58, 54, 78, 255)
                dr.rounded_rectangle([cx, ry, cx + cell_w, ry + cell_h], radius=6, fill=bg, outline=bd, width=2 if is_hit else 1)
                im.alpha_composite(fimg.resize((cell_w, cell_h), Image.Resampling.NEAREST), (cx, ry))
                dr.text((cx + 6, ry + 5), pt["phases"][fi], fill=acc if is_hit else (190, 184, 212, 255), font=f_sm)
            row_i += 1

    Path(out_path).parent.mkdir(parents=True, exist_ok=True)
    im.save(out_path, "PNG")
    return out_path


# ---------------------------------------------------------------------------
# 5. Playable Boss Combat Sandbox HTML (Party8-Grade UX + Real Stage 1 Map!)
# ---------------------------------------------------------------------------
def build_boss_sandbox_html(boss_cfg, anim_dir: Path, root_copy: Path | None = None):
    idle_sheet = Image.open(anim_dir / "Idle-8F" / f"{boss_cfg['slug']}_idle_4dir_8f_sheet.png").convert("RGBA")
    walk_sheet = Image.open(anim_dir / "Walk-6F" / f"{boss_cfg['slug']}_walk_4dir_6f_sheet.png").convert("RGBA")
    pat_dir = anim_dir / "Patterns"
    man = json.loads((pat_dir / "patterns_manifest.json").read_text(encoding="utf-8"))

    patterns_data = []
    for pt in man["patterns"]:
        body_im = Image.open(pat_dir / pt["bodySheet4Dir"]).convert("RGBA")
        vu_im = Image.open(pat_dir / pt["vfxUnderSheet4Dir"]).convert("RGBA")
        vo_im = Image.open(pat_dir / pt["vfxOverSheet4Dir"]).convert("RGBA")
        patterns_data.append({
            "slug": pt["slug"], "key": pt["key"], "ko": pt["ko"], "en": pt["en"],
            "frameCount": pt["frameCount"], "fps": pt["fps"], "hitFrame": pt["hitFrame"],
            "airFrames": pt.get("airFrames", []), "phases": pt["phases"],
            "bodySheet": img_to_webp_b64(body_im),
            "vfxUnderSheet": img_to_webp_b64(vu_im),
            "vfxOverSheet": img_to_webp_b64(vo_im),
        })

    # Load 37px Party8 sparring heroes (Guardian Knight + Lance Knight + Chronomancer + Nebula Mage)
    import build_party8_style_pilot as p8
    heroes_data = []
    for hid, hname, hpath in p8.PARTY8_HEROES[:4]:
        him = p8.load_party8_hero(hpath)
        heroes_data.append({"id": hid, "name": hname, "src": img_to_webp_b64(him)})

    map_b64 = ""
    if STAGE1_MAP.exists():
        mp = Image.open(STAGE1_MAP).convert("RGBA")
        crop = mp.crop((140, 32, 820, 460)).resize((420, 264), Image.Resampling.NEAREST)
        map_b64 = img_to_webp_b64(crop)

    data = {
        "bossKo": boss_cfg["ko"],
        "bossEn": boss_cfg["en"],
        "idleSheet": img_to_webp_b64(idle_sheet),
        "walkSheet": img_to_webp_b64(walk_sheet),
        "idlePhases": ["F0 Rest", "F1 Inhale", "F2 Chest+", "F3 Peak+", "F4 Crest★", "F5 Exhale", "F6 Settle", "F7 Calm"],
        "walkPhases": ["F0 Contact A", "F1 Down A", "F2 Pass A", "F3 Contact B", "F4 Down B", "F5 Pass B"],
        "patterns": patterns_data,
        "heroes": heroes_data,
        "mapBg": map_b64,
    }
    data_json = json.dumps(data, ensure_ascii=False)
    first_slug = patterns_data[0]["slug"]

    html = f"""<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>Astella — {boss_cfg['ko']} (6번 시안 E · Party8 규격) 전투 패턴 통합 샌드박스</title>
<style>
  :root {{
    --bg: #14131b; --panel: #1e1c28; --panel2: #272434;
    --border: #3c374e; --gold: #f4ca60; --cyan: #7ce8ff; --ivory: #f6eed9; --muted: #a6a0bc;
  }}
  * {{ box-sizing: border-box; }}
  body {{
    margin: 0; padding: 14px; background: var(--bg); color: var(--ivory);
    font-family: "Malgun Gothic", "Segoe UI", sans-serif;
  }}
  .wrap {{ max-width: 1120px; margin: 0 auto; }}
  h1 {{ margin: 0 0 6px; font-size: clamp(16px, 2.2vw, 20px); color: var(--gold); }}
  .sub {{ margin: 0 0 12px; font-size: 12.5px; color: var(--muted); line-height: 1.5; }}
  .card {{
    background: var(--panel); border: 1px solid var(--border);
    border-radius: 10px; padding: 12px; margin-bottom: 12px;
  }}
  .controls {{ display: flex; flex-wrap: wrap; gap: 7px; align-items: center; margin-bottom: 8px; }}
  .grp {{ display: inline-flex; gap: 4px; flex-wrap: wrap; align-items: center; }}
  .btn {{
    background: var(--panel2); color: var(--ivory); border: 1px solid var(--border);
    border-radius: 6px; padding: 5px 10px; font-size: 12px; cursor: pointer;
  }}
  .btn:hover {{ border-color: #6b638a; }}
  .btn.active {{ border-color: var(--gold); color: var(--gold); background: #312c42; font-weight: 700; }}
  .btn.skill {{ border-color: #4f6b8a; color: #b8e8ff; background: #202a3b; font-weight: 700; }}
  .btn.skill.active {{ border-color: var(--gold); color: var(--gold); background: #382f46; }}
  .lbl {{ font-size: 12px; color: var(--muted); margin-right: 4px; }}
  input[type=range] {{ accent-color: var(--gold); vertical-align: middle; }}
  .stage {{
    border: 1px solid var(--border); border-radius: 8px; overflow-x: auto; overflow-y: hidden;
    background: #181622; display: flex; justify-content: center;
  }}
  canvas {{ image-rendering: pixelated; image-rendering: crisp-edges; display: block; flex-shrink: 0; }}
  .sec {{ font-size: 12px; color: var(--gold); font-weight: 700; margin: 0 0 8px; display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 6px; }}
  .kbd {{
    display: inline-block; padding: 1px 6px; border-radius: 4px;
    background: #312d42; border: 1px solid #524b6b; font-size: 11px; color: var(--gold);
  }}
</style>
</head>
<body>
<div class="wrap">
  <h1>Astella — {boss_cfg['ko']} (6번 시안 E · 21색 Party8 규격) 전투 패턴 샌드박스</h1>
  <p class="sub">
    <span class="kbd">1</span>~<span class="kbd">9</span>·<span class="kbd">0</span>·<span class="kbd">Z</span><span class="kbd">X</span><span class="kbd">C</span><span class="kbd">V</span> 보스 공식 14모션 즉시 발동 ·
    <span class="kbd">W</span><span class="kbd">A</span><span class="kbd">S</span><span class="kbd">D</span> 보스 직접 이동 ·
    <span class="kbd">[</span><span class="kbd">]</span> 프레임 1칸 이동 · <span class="kbd">Space</span> 정지/재생 · Unity 분리 레이어 (본체 / Under-VFX / Over-VFX 실시간 합성)
  </p>

  <div class="card">
    <div class="controls">
      <span class="lbl">보스 패턴:</span>
      <div class="grp" id="patActionBtns"></div>
      <button class="btn active" id="loopPatBtn">패턴 반복 ON</button>
    </div>
    <div class="controls">
      <span class="lbl">Unity 분리 레이어:</span>
      <div class="grp" id="layerBtns"></div>
      <div class="grp" id="modeBtns"></div>
      <div class="grp" id="dirBtns"></div>
      <div class="grp" id="zoomBtns"></div>
      <div class="grp" id="bgBtns"></div>
      <button class="btn" id="pauseBtn">일시정지</button>
    </div>
    <div class="controls">
      <span class="lbl">패턴 FPS: <strong id="atkFpsVal">13</strong></span>
      <input type="range" id="atkFpsSlider" min="6" max="20" value="13" />
      <span class="lbl" style="margin-left:10px;">대기 8F FPS: <strong id="idleFpsVal">6.5</strong></span>
      <input type="range" id="idleFpsSlider" min="3" max="10" step="0.5" value="6.5" />
      <span class="lbl" style="margin-left:10px;">행진 6F FPS: <strong id="walkFpsVal">8</strong></span>
      <input type="range" id="walkFpsSlider" min="4" max="14" value="8" />
    </div>
    <div class="stage" id="arenaStage">
      <canvas id="arena" width="840" height="420"></canvas>
    </div>
  </div>

  <div class="card">
    <div class="sec">
      <span>4방향 동시 검수 뷰 (FR / FL / BR / BL · 2× EXACT)</span>
      <div class="grp" id="quadModeBtns"></div>
    </div>
    <div class="stage">
      <canvas id="quadView" width="840" height="272"></canvas>
    </div>
  </div>

  <div class="card">
    <div class="sec">
      <span>프레임별 정밀 검수 (클릭 시 고정 · <span class="kbd">[</span> <span class="kbd">]</span> 이동 · <span class="kbd">Space</span> 재생/정지)</span>
      <div class="grp">
        <button class="btn" id="prevFrameBtn">◀ 이전</button>
        <span class="lbl" id="curFrameLabel" style="margin:0 6px;color:#f4ca60;font-weight:700;">F0</span>
        <button class="btn" id="nextFrameBtn">다음 ▶</button>
        <button class="btn" id="resumeFrameBtn">▶ 자동 재생</button>
      </div>
    </div>
    <div class="controls" id="framePillBtns" style="margin-bottom:8px;"></div>
    <div class="stage">
      <canvas id="frameStrip" width="840" height="176" style="cursor:pointer;"></canvas>
    </div>
  </div>
</div>

<script>
const DATA = {data_json};
const state = {{
  mode: "combat",
  quadMode: "{first_slug}",
  zoom: 2,
  bgMode: "map",
  idleFps: 6.5,
  walkFps: 8,
  atkFps: 13,
  paused: false,
  loopPat: true,
  layerMode: "both",
  idleFrame: 0,
  walkFrame: 0,
  patIdx: 0,
  patFrame: 0,
  attacking: true,
  comboLoop: true,
  comboPos: 0,
  heroShakeT: 0,
  dir: 0,
  bx: 150, by: 162,
  patrolT: 0,
  moving: false,
}};
const keys = {{}};
let idleImg = null, walkImg = null, mapImg = null;
const patBodyImgs = {{}};
const patVfxUnderImgs = {{}};
const patVfxOverImgs = {{}};
const heroImgs = {{}};
let lastTime = 0, idleAcc = 0, walkAcc = 0, atkAcc = 0, gapT = 0, hitDone = -1;
let curDpr = 1;

function drawPatternLayered(ctx, slug, f, dir, dx, dy, sz) {{
  const vu = patVfxUnderImgs[slug], bd = patBodyImgs[slug], vo = patVfxOverImgs[slug];
  if ((state.layerMode === "both" || state.layerMode === "vfx") && vu) {{
    ctx.drawImage(vu, f * 128, dir * 128, 128, 128, dx, dy, sz, sz);
  }}
  if ((state.layerMode === "both" || state.layerMode === "body") && bd) {{
    ctx.drawImage(bd, f * 128, dir * 128, 128, 128, dx, dy, sz, sz);
  }}
  if ((state.layerMode === "both" || state.layerMode === "vfx") && vo) {{
    ctx.drawImage(vo, f * 128, dir * 128, 128, 128, dx, dy, sz, sz);
  }}
}}

const ARENA_W = 840, ARENA_H = 420, QUAD_W = 840, QUAD_H = 272, STRIP_W = 840, STRIP_H = 176;

function loadImg(src) {{
  return new Promise((res) => {{ if (!src) {{ res(null); return; }} const im = new Image(); im.onload = () => res(im); im.src = src; }});
}}
function syncDPI() {{
  curDpr = window.devicePixelRatio || 1;
  [["arena", ARENA_W, ARENA_H], ["quadView", QUAD_W, QUAD_H], ["frameStrip", STRIP_W, STRIP_H]].forEach(([id, cw, ch]) => {{
    const el = document.getElementById(id);
    const pw = Math.round(cw * curDpr), ph = Math.round(ch * curDpr);
    if (el.width !== pw || el.height !== ph) {{ el.width = pw; el.height = ph; }}
    el.style.width = cw + "px"; el.style.height = ch + "px";
  }});
}}
function physZ(z) {{ return Math.max(1, Math.round(z * curDpr)); }}
function getPat(slug) {{ return DATA.patterns.find(p => p.slug === slug) || null; }}

function triggerPat(idx, chain = false) {{
  state.paused = false; state.attacking = true; state.patIdx = idx; state.patFrame = 0;
  atkAcc = 0; gapT = 0; hitDone = -1; state.comboLoop = chain;
  if (chain) {{ state.comboPos = 0; state.patIdx = 0; }}
  state.quadMode = DATA.patterns[state.patIdx].slug;
  if (state.mode === "idle" || state.mode === "patrol") state.mode = "combat";
  renderButtons(); syncPauseUI();
}}

function drawBg(ctx, w, h, z) {{
  if (state.bgMode === "white") {{ ctx.fillStyle = "#ffffff"; ctx.fillRect(0, 0, w, h); return; }}
  if (state.bgMode === "map" && mapImg) {{
    ctx.drawImage(mapImg, 0, 0, w, h);
    ctx.fillStyle = "rgba(12,12,22,0.16)"; ctx.fillRect(0, 0, w, h);
    return;
  }}
  const wallH = Math.floor(h * 0.28 / z) * z;
  ctx.fillStyle = "#1c1a26"; ctx.fillRect(0, 0, w, wallH);
  ctx.fillStyle = "#3a3546"; ctx.fillRect(0, wallH - 2 * z, w, 2 * z);
  const ts = 16 * z;
  for (let gy = 0, y = wallH; y < h; gy++, y += ts) {{
    const xOff = (gy % 2) ? (ts / 2) : 0;
    for (let gx = -2, x = -xOff; x < w + ts * 2; gx++, x += ts) {{
      const v = ((Math.abs(gx) * 7 + gy * 13) % 7) - 3;
      ctx.fillStyle = "rgb(" + (46 + v) + "," + (43 + v) + "," + (54 + v) + ")";
      ctx.fillRect(x, y, ts, ts);
      ctx.fillStyle = "#1f1d28";
      ctx.fillRect(x, y + ts - z, ts, z); ctx.fillRect(x + ts - z, y, z, ts);
    }}
  }}
}}

function drawShadow(ctx, cx, gy, rx, ry) {{
  ctx.save();
  ctx.fillStyle = (state.bgMode === "white") ? "rgba(20,18,30,0.2)" : "rgba(10,8,18,0.48)";
  ctx.beginPath(); ctx.ellipse(cx, gy, rx, ry, 0, 0, Math.PI * 2); ctx.fill();
  ctx.restore();
}}

function update(dt) {{
  syncDPI();
  const arena = document.getElementById("arena");
  const z = physZ(state.zoom);
  const aw = arena.width / z, ah = arena.height / z;
  if (state.heroShakeT > 0) state.heroShakeT = Math.max(0, state.heroShakeT - dt);

  let vx = 0, vy = 0;
  if (state.mode === "wasd") {{
    if (keys["KeyW"] || keys["ArrowUp"]) vy -= 1;
    if (keys["KeyS"] || keys["ArrowDown"]) vy += 1;
    if (keys["KeyA"] || keys["ArrowLeft"]) vx -= 1;
    if (keys["KeyD"] || keys["ArrowRight"]) vx += 1;
    state.moving = !state.attacking && (vx !== 0 || vy !== 0);
    if (state.moving) {{
      const len = Math.hypot(vx, vy); vx /= len; vy /= len;
      state.bx = Math.max(36, Math.min(aw - 36, state.bx + vx * 56 * dt));
      state.by = Math.max(ah * 0.42, Math.min(ah - 14, state.by + vy * 56 * dt));
      state.dir = (vy < -0.1) ? (vx < 0 ? 3 : 2) : (vx < 0 ? 1 : 0);
    }}
  }} else if (state.mode === "patrol") {{
    state.attacking = false; state.moving = true;
    if (!state.paused) state.patrolT += dt * 0.85;
    const nx = aw * 0.36 + Math.cos(state.patrolT) * Math.min(72, aw * 0.18);
    const ny = ah * 0.72 + Math.sin(state.patrolT) * 20;
    vx = nx - state.bx; vy = ny - state.by; state.bx = nx; state.by = ny;
    state.dir = (vy < -0.05) ? (vx < 0 ? 3 : 2) : (vx < 0 ? 1 : 0);
  }} else if (state.mode === "combat") {{
    state.moving = false; state.bx = Math.round(aw * 0.38); state.by = Math.round(ah * 0.80);
  }} else {{
    state.attacking = false; state.moving = false; state.bx = Math.round(aw * 0.38); state.by = Math.round(ah * 0.80);
  }}

  if (!state.paused) {{
    idleAcc += dt * state.idleFps;
    if (idleAcc >= 1) {{ state.idleFrame = (state.idleFrame + Math.floor(idleAcc)) % 8; idleAcc %= 1; }}
    walkAcc += dt * state.walkFps;
    if (walkAcc >= 1) {{ state.walkFrame = (state.walkFrame + Math.floor(walkAcc)) % 6; walkAcc %= 1; }}
    if (state.attacking) {{
      const pt = DATA.patterns[state.patIdx];
      if (state.patFrame === pt.hitFrame && hitDone !== pt.hitFrame) {{
        hitDone = pt.hitFrame; state.heroShakeT = 0.18;
      }}
      atkAcc += dt * state.atkFps;
      if (atkAcc >= 1) {{
        state.patFrame += Math.floor(atkAcc); atkAcc %= 1;
        if (state.patFrame >= pt.frameCount) {{
          if (state.comboLoop) {{
            state.comboPos++;
            if (state.comboPos < DATA.patterns.length) {{
              state.patIdx = state.comboPos; state.patFrame = 0; hitDone = -1;
              state.quadMode = DATA.patterns[state.patIdx].slug; renderButtons();
            }} else if (state.loopPat && state.mode === "combat") {{
              state.attacking = false; gapT = 0.65;
            }} else {{ state.attacking = false; state.comboLoop = false; }}
          }} else if (state.loopPat && state.mode === "combat") {{
            state.attacking = false; gapT = 0.55;
          }} else {{ state.attacking = false; }}
        }}
      }}
    }} else if (state.mode === "combat" && state.loopPat) {{
      gapT -= dt;
      if (gapT <= 0) {{
        if (state.comboLoop) {{ state.comboPos = 0; state.patIdx = 0; }}
        state.attacking = true; state.patFrame = 0; hitDone = -1;
        state.quadMode = DATA.patterns[state.patIdx].slug; renderButtons();
      }}
    }}
  }}
}}

function render() {{
  const arena = document.getElementById("arena");
  const ctx = arena.getContext("2d");
  ctx.imageSmoothingEnabled = false;
  const z = physZ(state.zoom);
  drawBg(ctx, arena.width, arena.height, z);

  // Draw 37px Party8 sparring squad on right (exact 1:1 pixel ratio!)
  const aw = arena.width / z, ah = arena.height / z;
  const shk = state.heroShakeT > 0 ? ((Math.floor(state.heroShakeT * 60) % 2 === 0) ? 2 : -2) : 0;
  const baseHx = Math.round(aw * 0.65) + shk;
  const baseHy = Math.round(ah * 0.80);
  DATA.heroes.forEach((h, i) => {{
    const him = heroImgs[h.id];
    if (!him) return;
    const hx = baseHx + i * 26, hy = baseHy + (i % 2 === 0 ? 0 : -12);
    drawShadow(ctx, hx * z, hy * z, Math.floor(11 * z), Math.floor(3.5 * z));
    ctx.save();
    ctx.translate((hx + 32) * z, (hy - 56) * z); ctx.scale(-1, 1);
    if (state.heroShakeT > 0 && i === 0) ctx.filter = "brightness(1.45)";
    ctx.drawImage(him, 0, 0, 64, 64, 0, 0, 64 * z, 64 * z);
    ctx.restore();
  }});

  // Draw Stage 1 Boss
  const bx = Math.round(state.bx), by = Math.round(state.by);
  const insp = getPat(state.quadMode);
  if (state.attacking || (state.paused && insp)) {{
    const pt = state.attacking ? DATA.patterns[state.patIdx] : insp;
    if (patBodyImgs[pt.slug]) {{
      const f = Math.min(pt.frameCount - 1, Math.max(0, state.patFrame));
      const air = (pt.airFrames && pt.airFrames.includes(f)) ? 0.62 : 1.0;
      if (state.layerMode !== "vfx") drawShadow(ctx, bx * z, by * z, Math.floor(26 * z * air), Math.floor(6 * z * air));
      drawPatternLayered(ctx, pt.slug, f, state.dir, (bx - 64) * z, (by - 106) * z, 128 * z);
    }}
  }} else if (state.moving && walkImg) {{
    drawShadow(ctx, bx * z, by * z, Math.floor(25 * z), Math.floor(6 * z));
    ctx.drawImage(walkImg, state.walkFrame * 96, state.dir * 96, 96, 96, (bx - 48) * z, (by - 86) * z, 96 * z, 96 * z);
  }} else if (idleImg) {{
    drawShadow(ctx, bx * z, by * z, Math.floor(25 * z), Math.floor(6 * z));
    ctx.drawImage(idleImg, state.idleFrame * 96, state.dir * 96, 96, 96, (bx - 48) * z, (by - 86) * z, 96 * z, 96 * z);
  }}

  // HUD
  const hp = Math.round(10 * curDpr);
  ctx.fillStyle = "rgba(18,16,26,0.84)"; ctx.fillRect(hp, hp, Math.round(560 * curDpr), Math.round(26 * curDpr));
  let txt = "";
  if (state.attacking || (state.paused && insp)) {{
    const pt = state.attacking ? DATA.patterns[state.patIdx] : insp;
    txt = "[" + pt.key + "] " + pt.ko + " · " + pt.phases[Math.min(pt.frameCount - 1, state.patFrame)];
  }} else if (state.moving) txt = "행진 6F · " + DATA.walkPhases[state.walkFrame];
  else txt = "대기 8F · " + DATA.idlePhases[state.idleFrame];
  ctx.fillStyle = "#f4ca60";
  ctx.font = Math.round(12 * curDpr) + "px 'Malgun Gothic', sans-serif";
  ctx.fillText(DATA.bossKo + " (6번 시안 E · 21색) · " + txt + "  |  37px 파티 1:1 [" + state.zoom + "x]", Math.round(18 * curDpr), Math.round(27 * curDpr));

  // Quad 4-Dir View (2x EXACT)
  const qc = document.getElementById("quadView"), qctx = qc.getContext("2d");
  qctx.imageSmoothingEnabled = false;
  qctx.fillStyle = "#1d1b28"; qctx.fillRect(0, 0, qc.width, qc.height);
  const dLabels = ["FR 정면-우 →", "← FL 정면-좌", "BR 후면-우 ↗", "↖ BL 후면-좌"];
  const cw = qc.width / 4, qPat = getPat(state.quadMode), qz = physZ(2);
  const gY = Math.round(244 * curDpr), pad = Math.round(6 * curDpr);
  for (let d = 0; d < 4; d++) {{
    const ox = Math.round(d * cw), cardW = Math.round(cw) - pad * 2;
    qctx.fillStyle = (d === state.dir) ? "#2e2a40" : "#232030";
    qctx.fillRect(ox + pad, pad, cardW, qc.height - pad * 2);
    qctx.strokeStyle = (d === state.dir) ? "#f4ca60" : "#3b3650";
    qctx.lineWidth = Math.max(1, Math.round(curDpr));
    qctx.strokeRect(ox + pad + 0.5, pad + 0.5, cardW - 1, qc.height - pad * 2 - 1);
    qctx.strokeStyle = "#524a6a";
    qctx.beginPath(); qctx.moveTo(ox + Math.round(18 * curDpr), gY); qctx.lineTo(ox + Math.round(cw) - Math.round(18 * curDpr), gY); qctx.stroke();

    qctx.save(); qctx.beginPath(); qctx.rect(ox + pad + 1, pad + 1, cardW - 2, qc.height - pad * 2 - 2); qctx.clip();
    if (qPat && patBodyImgs[qPat.slug]) {{
      const s = 128 * qz, dx = Math.round(ox + (cw - s) / 2), dy = gY - 106 * qz;
      const f = Math.min(qPat.frameCount - 1, state.patFrame);
      drawPatternLayered(qctx, qPat.slug, f, d, dx, dy, s);
    }} else if (state.quadMode === "idle" && idleImg) {{
      const s = 96 * qz, dx = Math.round(ox + (cw - s) / 2), dy = gY - 86 * qz;
      qctx.drawImage(idleImg, state.idleFrame * 96, d * 96, 96, 96, dx, dy, s, s);
    }} else if (walkImg) {{
      const s = 96 * qz, dx = Math.round(ox + (cw - s) / 2), dy = gY - 86 * qz;
      qctx.drawImage(walkImg, state.walkFrame * 96, d * 96, 96, 96, dx, dy, s, s);
    }}
    qctx.restore();
    qctx.fillStyle = "#d8d2ea"; qctx.font = Math.round(12 * curDpr) + "px 'Malgun Gothic', sans-serif";
    qctx.fillText(dLabels[d], ox + Math.round(14 * curDpr), Math.round(24 * curDpr));
  }}

  // Frame Strip Inspector
  const sc = document.getElementById("frameStrip"), sctx = sc.getContext("2d");
  sctx.imageSmoothingEnabled = false;
  sctx.fillStyle = "#1d1b28"; sctx.fillRect(0, 0, sc.width, sc.height);
  const total = qPat ? qPat.frameCount : (state.quadMode === "idle" ? 8 : 6);
  const active = qPat ? Math.min(qPat.frameCount - 1, state.patFrame) : (state.quadMode === "idle" ? state.idleFrame : state.walkFrame);
  const cellW = sc.width / total, sPad = Math.round(3 * curDpr);
  const sG = Math.round(154 * curDpr);
  for (let i = 0; i < total; i++) {{
    const cx0 = Math.round(i * cellW), cw0 = Math.round(cellW) - sPad * 2;
    const isSel = i === active, isHit = qPat && i === qPat.hitFrame;
    sctx.fillStyle = isSel ? "#342f4a" : (isHit ? "#2c2440" : "#242132");
    sctx.fillRect(cx0 + sPad, sPad, cw0, sc.height - sPad * 2);
    sctx.strokeStyle = isSel ? "#f4ca60" : (isHit ? "#7ce8ff" : "#3a354e");
    sctx.lineWidth = Math.max(1, Math.round((isSel ? 2 : 1) * curDpr));
    sctx.strokeRect(cx0 + sPad + 0.5, sPad + 0.5, cw0 - 1, sc.height - sPad * 2 - 1);
    sctx.save(); sctx.beginPath(); sctx.rect(cx0 + sPad + 1, sPad + 1, cw0 - 2, sc.height - sPad * 2 - 2); sctx.clip();
    if (qPat && patBodyImgs[qPat.slug]) {{
      const scF = (total >= 11) ? 0.78 : ((total >= 9) ? 0.90 : 1.15);
      const s = Math.round(128 * curDpr * scF), dx = Math.round(cx0 + (cellW - s) / 2), dy = sG - Math.round(106 * curDpr * scF);
      drawPatternLayered(sctx, qPat.slug, i, state.dir, dx, dy, s);
    }} else if (state.quadMode === "idle" && idleImg) {{
      const s = Math.round(96 * curDpr * 1.35), dx = Math.round(cx0 + (cellW - s) / 2), dy = sG - Math.round(86 * curDpr * 1.35);
      sctx.drawImage(idleImg, i * 96, state.dir * 96, 96, 96, dx, dy, s, s);
    }} else if (walkImg) {{
      const s = Math.round(96 * curDpr * 1.35), dx = Math.round(cx0 + (cellW - s) / 2), dy = sG - Math.round(86 * curDpr * 1.35);
      sctx.drawImage(walkImg, i * 96, state.dir * 96, 96, 96, dx, dy, s, s);
    }}
    sctx.restore();
    sctx.fillStyle = isSel ? "#f4ca60" : (isHit ? "#7ce8ff" : "#bfb8d4");
    sctx.font = Math.round(10 * curDpr) + "px 'Malgun Gothic', sans-serif";
    sctx.fillText("F" + i + (isHit ? "★" : ""), cx0 + Math.round(7 * curDpr), Math.round(17 * curDpr));
  }}
  const curLbl = qPat ? ("[" + qPat.key + "] " + qPat.phases[active] + " (" + (active + 1) + "/" + total + ")")
    : (state.quadMode === "idle" ? (DATA.idlePhases[active] + " (" + (active + 1) + "/8)") : (DATA.walkPhases[active] + " (" + (active + 1) + "/6)"));
  const el = document.getElementById("curFrameLabel");
  if (el && el.textContent !== curLbl) el.textContent = curLbl;
  document.querySelectorAll("#framePillBtns .btn").forEach((p, idx) => p.classList.toggle("active", idx === active));
}}

function loop(ts) {{
  if (!lastTime) lastTime = ts;
  const dt = Math.min(0.05, (ts - lastTime) / 1000);
  lastTime = ts; update(dt); render();
  requestAnimationFrame(loop);
}}

function syncPauseUI() {{
  const pb = document.getElementById("pauseBtn");
  pb.classList.toggle("active", state.paused); pb.textContent = state.paused ? "재생" : "일시정지";
  const rb = document.getElementById("resumeFrameBtn");
  rb.classList.toggle("active", !state.paused); rb.textContent = state.paused ? "▶ 자동 재생" : "⏸ 재생 중";
  const lb = document.getElementById("loopPatBtn");
  lb.classList.toggle("active", state.loopPat); lb.textContent = state.loopPat ? "패턴 반복 ON" : "패턴 반복 OFF";
}}

function selectInspectFrame(slot) {{
  state.paused = true;
  const qPat = getPat(state.quadMode);
  if (qPat) {{
    const s = ((slot % qPat.frameCount) + qPat.frameCount) % qPat.frameCount;
    state.patIdx = DATA.patterns.indexOf(qPat); state.patFrame = s; state.attacking = true;
  }} else if (state.quadMode === "idle") {{
    state.idleFrame = ((slot % 8) + 8) % 8; state.attacking = false;
  }} else {{ state.walkFrame = ((slot % 6) + 6) % 6; state.attacking = false; }}
  syncPauseUI();
}}

function stepFrame(d) {{
  const qPat = getPat(state.quadMode);
  if (qPat) selectInspectFrame(state.patFrame + d);
  else if (state.quadMode === "idle") selectInspectFrame(state.idleFrame + d);
  else selectInspectFrame(state.walkFrame + d);
}}

function renderFramePills() {{
  const box = document.getElementById("framePillBtns"); box.innerHTML = "";
  const qPat = getPat(state.quadMode);
  const labels = qPat ? qPat.phases : (state.quadMode === "idle" ? DATA.idlePhases : DATA.walkPhases);
  labels.forEach((lbl, idx) => {{
    const b = document.createElement("button"); b.className = "btn"; b.textContent = lbl;
    b.onclick = () => selectInspectFrame(idx); box.appendChild(b);
  }});
}}

function renderButtons() {{
  const pb = document.getElementById("patActionBtns"); pb.innerHTML = "";
  const cb = document.createElement("button");
  cb.className = "btn skill" + (state.comboLoop && state.attacking ? " active" : "");
  cb.textContent = "전체 " + DATA.patterns.length + "패턴 연쇄";
  cb.onclick = () => triggerPat(0, true); pb.appendChild(cb);
  DATA.patterns.forEach((pt, idx) => {{
    const b = document.createElement("button");
    b.className = "btn skill" + (!state.comboLoop && state.attacking && state.patIdx === idx ? " active" : "");
    b.textContent = "[" + pt.key + "] " + pt.ko;
    b.onclick = () => triggerPat(idx, false); pb.appendChild(b);
  }});

  const lyb = document.getElementById("layerBtns"); lyb.innerHTML = "";
  [["both", "본체+이펙트 (합성)"], ["body", "본체 전용 (Body)"], ["vfx", "이펙트 전용 (VFX)"]].forEach(([k, lbl]) => {{
    const b = document.createElement("button"); b.className = "btn" + (state.layerMode === k ? " active" : ""); b.textContent = lbl;
    b.onclick = () => {{ state.layerMode = k; renderButtons(); }};
    lyb.appendChild(b);
  }});

  const mb = document.getElementById("modeBtns"); mb.innerHTML = "";
  [["combat", "전투 시연"], ["wasd", "WASD 이동"], ["idle", "대기 8F"], ["patrol", "자동 순찰"]].forEach(([k, lbl]) => {{
    const b = document.createElement("button"); b.className = "btn" + (state.mode === k ? " active" : ""); b.textContent = lbl;
    b.onclick = () => {{ state.mode = k; if (k === "idle") {{ state.attacking = false; state.quadMode = "idle"; }} if (k === "patrol") {{ state.attacking = false; state.quadMode = "walk"; }} renderButtons(); }};
    mb.appendChild(b);
  }});

  const db = document.getElementById("dirBtns"); db.innerHTML = "";
  ["FR→", "←FL", "BR↗", "↖BL"].forEach((lbl, i) => {{
    const b = document.createElement("button"); b.className = "btn" + (state.dir === i ? " active" : ""); b.textContent = lbl;
    b.onclick = () => {{ state.dir = i; renderButtons(); }}; db.appendChild(b);
  }});

  const zb = document.getElementById("zoomBtns"); zb.innerHTML = "";
  [1.5, 2, 3].forEach((z) => {{
    const b = document.createElement("button"); b.className = "btn" + (state.zoom === z ? " active" : ""); b.textContent = z + "x";
    b.onclick = () => {{ state.zoom = z; renderButtons(); }}; zb.appendChild(b);
  }});

  const bgb = document.getElementById("bgBtns"); bgb.innerHTML = "";
  [["map", "★ 실제 1맵"], ["dungeon", "던전"], ["white", "흰 배경"]].forEach(([k, lbl]) => {{
    const b = document.createElement("button"); b.className = "btn" + (state.bgMode === k ? " active" : ""); b.textContent = lbl;
    b.onclick = () => {{ state.bgMode = k; renderButtons(); }}; bgb.appendChild(b);
  }});
  document.getElementById("arenaStage").style.background = (state.bgMode === "white") ? "#ffffff" : "#181622";

  const qb = document.getElementById("quadModeBtns"); qb.innerHTML = "";
  [["idle", "대기 8F"], ["walk", "행진 6F"], ...DATA.patterns.map(pt => [pt.slug, "[" + pt.key + "] " + pt.ko])].forEach(([k, lbl]) => {{
    const b = document.createElement("button"); b.className = "btn" + (state.quadMode === k ? " active" : ""); b.textContent = lbl;
    b.onclick = () => {{
      state.quadMode = k;
      const idx = DATA.patterns.findIndex(p => p.slug === k);
      if (idx >= 0) {{ state.patIdx = idx; state.patFrame = 0; state.attacking = true; state.comboLoop = false; }}
      else state.attacking = false;
      renderButtons();
    }};
    qb.appendChild(b);
  }});
  renderFramePills();
}}

window.addEventListener("keydown", (e) => {{
  if (["KeyW","KeyA","KeyS","KeyD","ArrowUp","ArrowDown","ArrowLeft","ArrowRight"].includes(e.code)) {{
    keys[e.code] = true;
    if (state.paused) {{ state.paused = false; syncPauseUI(); }}
    if (state.mode !== "wasd") {{ state.mode = "wasd"; renderButtons(); }}
    e.preventDefault();
  }} else if (["Digit1","Digit2","Digit3","Digit4","Digit5","Digit6","Digit7","Digit8","Digit9","Digit0","KeyZ","KeyX","KeyC","KeyV"].includes(e.code)) {{
    const keyMap = {{ Digit1:0, Digit2:1, Digit3:2, Digit4:3, Digit5:4, Digit6:5, Digit7:6, Digit8:7, Digit9:8, Digit0:9, KeyZ:10, KeyX:11, KeyC:12, KeyV:13 }};
    const idx = keyMap[e.code];
    if (idx !== undefined && idx >= 0 && idx < DATA.patterns.length) triggerPat(idx, false);
  }} else if (e.code === "BracketLeft" || e.code === "Comma") {{ stepFrame(-1); e.preventDefault(); }}
  else if (e.code === "BracketRight" || e.code === "Period") {{ stepFrame(1); e.preventDefault(); }}
  else if (e.code === "Space") {{ state.paused = !state.paused; syncPauseUI(); e.preventDefault(); }}
}});
window.addEventListener("keyup", (e) => {{ keys[e.code] = false; }});

document.getElementById("atkFpsSlider").oninput = (e) => {{ state.atkFps = Number(e.target.value); document.getElementById("atkFpsVal").textContent = state.atkFps; }};
document.getElementById("idleFpsSlider").oninput = (e) => {{ state.idleFps = Number(e.target.value); document.getElementById("idleFpsVal").textContent = state.idleFps; }};
document.getElementById("walkFpsSlider").oninput = (e) => {{ state.walkFps = Number(e.target.value); document.getElementById("walkFpsVal").textContent = state.walkFps; }};
document.getElementById("loopPatBtn").onclick = () => {{ state.loopPat = !state.loopPat; syncPauseUI(); }};
document.getElementById("pauseBtn").onclick = () => {{ state.paused = !state.paused; syncPauseUI(); }};
document.getElementById("prevFrameBtn").onclick = () => stepFrame(-1);
document.getElementById("nextFrameBtn").onclick = () => stepFrame(1);
document.getElementById("resumeFrameBtn").onclick = () => {{ state.paused = !state.paused; syncPauseUI(); }};
document.getElementById("frameStrip").onclick = (e) => {{
  const rect = e.target.getBoundingClientRect();
  const rel = Math.max(0, Math.min(0.9999, (e.clientX - rect.left) / rect.width));
  const qPat = getPat(state.quadMode);
  const total = qPat ? qPat.frameCount : (state.quadMode === "idle" ? 8 : 6);
  selectInspectFrame(Math.floor(rel * total));
}};

async function boot() {{
  syncDPI();
  idleImg = await loadImg(DATA.idleSheet);
  walkImg = await loadImg(DATA.walkSheet);
  mapImg  = await loadImg(DATA.mapBg);
  await Promise.all(DATA.patterns.map(async (pt) => {{
    patBodyImgs[pt.slug] = await loadImg(pt.bodySheet);
    patVfxUnderImgs[pt.slug] = await loadImg(pt.vfxUnderSheet);
    patVfxOverImgs[pt.slug] = await loadImg(pt.vfxOverSheet);
  }}));
  await Promise.all(DATA.heroes.map(async (h) => {{ heroImgs[h.id] = await loadImg(h.src); }}));
  renderButtons(); syncPauseUI(); requestAnimationFrame(loop);
}}
boot();
</script>
</body>
</html>
"""
    html_path = anim_dir / "index.html"
    html_path.write_text(html, encoding="utf-8")
    if root_copy:
        root_copy.write_text(html, encoding="utf-8")

    # Validate JS syntax via node --check
    m = re.search(r"<script>(.*)</script>", html, re.S)
    assert m, "No script tag found"
    tmp_js = Path(tempfile.gettempdir()) / f"{boss_cfg['slug']}_boss_sandbox_check.js"
    tmp_js.write_text(m.group(1), encoding="utf-8")
    res = subprocess.run(["node", "--check", str(tmp_js)], capture_output=True, text=True)
    assert res.returncode == 0, f"node --check failed: {res.stderr}"
    kb = html_path.stat().st_size / 1024.0
    print(f"  [BOSS SANDBOX OK] {html_path} ({kb:.1f} KB, node --check PASS)")
    return html_path, kb
