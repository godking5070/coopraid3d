# -*- coding: utf-8 -*-
"""
Shared 37px Proposal-C ("3번 수호기사" Grade) Production Engine for Astella Playable Party8.
Provides:
  - Connected-component raw sheet extraction & Zero-Blur native grid sampling
  - Custom per-character 24-color palette quantization + seal_outline (zero grey halo)
  - Universal 5번 chibi eye lock (custom official iris colors per character, zero double eyes!)
  - Living 8-Frame 4-Dir Idle + 2-Stage Smooth Blink generator (zero waist crack, zero foot jitter!)
  - 6-Frame 4-Dir Run builder
  - 4-Skill Core Combat Pack builder (96x96, 4-Dir, 2단계 클린 스테인드글라스 character-themed trails)
  - Unified Playable Boss-Arena Combat Sandbox HTML generator (< 350 KB, exact integer physical pixels,
    3x Quad View, Frame-by-Frame Inspector, Melee/Projectile/RangedSummon/AllySelf VFX!)
"""

import os
import io
import json
import math
import base64
import shutil
import subprocess
import tempfile
import re
from collections import deque
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageOps

ROOT = r"C:\Users\godki\orca\workspaces\Astella\Character-resource"
BOSS_ROOT = r"C:\Users\godki\orca\workspaces\Astella\boss-reasource\Boss-Production"
_BRAIN_CANDIDATES = [
    r"C:\Users\godki\AppData\Roaming\orca\agy-sessions\fd2ade56d112b01dc233c2e4d01fdcbb\brain\678d6bb0-46de-46ad-af14-e94c13850cf6",
    r"C:\Users\godki\.gemini\antigravity-cli\brain\678d6bb0-46de-46ad-af14-e94c13850cf6",
]
BRAIN_DIR = next((p for p in _BRAIN_CANDIDATES if os.path.isdir(p)), _BRAIN_CANDIDATES[0])
PARTY8_DIR = os.path.join(ROOT, "Character-Production", "Playable12-Sephiria-Tiny", "BossMatched-37px-Party8")
LEGACY_ROOT = os.path.join(ROOT, "Character-Production", "Playable12-Sephiria-Tiny")

BOSS_FILES = {
    "s1_normal": os.path.join(BOSS_ROOT, r"Stage1-Guardian-Sephiria\01_normal\Native-96px\01_normal_front_right.png"),
    "s5_normal": os.path.join(BOSS_ROOT, r"Stage5-Justitia-Sephiria\01_normal\Native-96px\s5_justitia_normal_front_right.png"),
    "s1_hard":   os.path.join(BOSS_ROOT, r"Stage1-Guardian-Sephiria\02_hard_gargoyle\Native-128px\02_hard_gargoyle_front_right.png"),
}

DIRS = ["front_right", "front_left", "back_right", "back_left"]
IDLE_CANVAS = 64
IDLE_FOOT_Y = 60
ATK_CANVAS = 96
ATK_CENTER_X = 48
ATK_FOOT_Y = 76

COL_OUTLINE = np.array([33, 27, 43, 255], dtype=np.uint8)
COL_SOFT_OUT = np.array([56, 46, 62, 255], dtype=np.uint8)
COL_SKIN_LT = np.array([248, 222, 198, 255], dtype=np.uint8)
COL_SKIN_SH = np.array([224, 184, 158, 255], dtype=np.uint8)
COL_BLUSH   = np.array([240, 174, 162, 255], dtype=np.uint8)
COL_SCLERA  = np.array([250, 248, 244, 255], dtype=np.uint8)

# Default Stained-Glass Tier-2 Palette (can be overridden per character via sg_theme dict!)
DEFAULT_SG_THEME = {
    "rim":  np.array([33, 27, 43, 255], dtype=np.uint8),
    "core": np.array([255, 253, 242, 255], dtype=np.uint8),
    "pri":  np.array([248, 206, 86, 255], dtype=np.uint8),   # primary lead-gold
    "sec":  np.array([124, 232, 255, 255], dtype=np.uint8),  # secondary cathedral cyan
    "deep": np.array([52, 128, 236, 255], dtype=np.uint8),   # deep sapphire edge
    "rose": np.array([246, 156, 220, 255], dtype=np.uint8),  # stained-glass rose accent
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
# 1. Connected-Component Raw Extraction & Zero-Blur Native Grid Decimation
# ---------------------------------------------------------------------------
def extract_ordered_components(rgb_arr, rows, cols, min_area=1000):
    """Extract exact (rows * cols) connected foreground components from a pure white background."""
    H, W, _ = rgb_arr.shape
    is_near_white = (rgb_arr[:, :, 0] > 235) & (rgb_arr[:, :, 1] > 235) & (rgb_arr[:, :, 2] > 235)
    ext_bg = np.zeros((H, W), dtype=bool)
    q = deque()
    for x in range(W):
        if is_near_white[0, x]:
            ext_bg[0, x] = True; q.append((0, x))
        if is_near_white[H - 1, x]:
            ext_bg[H - 1, x] = True; q.append((H - 1, x))
    for y in range(H):
        if is_near_white[y, 0] and not ext_bg[y, 0]:
            ext_bg[y, 0] = True; q.append((y, 0))
        if is_near_white[y, W - 1] and not ext_bg[y, W - 1]:
            ext_bg[y, W - 1] = True; q.append((y, W - 1))

    while q:
        cy, cx = q.popleft()
        for dy, dx in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            ny, nx = cy + dy, cx + dx
            if 0 <= ny < H and 0 <= nx < W and not ext_bg[ny, nx] and is_near_white[ny, nx]:
                ext_bg[ny, nx] = True
                q.append((ny, nx))

    fg = ~ext_bg

    # Punch out enclosed pure-white (#FFFFFF) background pockets trapped inside dark/gold outlines
    # (e.g. gaps between weapon & head/body, inside golden halos/clock rings, inside harp frames, between twin-tails!).
    # Operates directly on connected components of `int_nw = fg & is_near_white` (NO unbounded flood-fill from tiny
    # pure-white speckles!) so white hair, white veils, white capes, white dresses, and narrow white weapon tips
    # (whose `int_nw` components are off-white/tinted or narrow) are 100% preserved:
    #   1) Scale-aware size in chibi pixels (rejects 1x1 speculars and thin 1px weapon-tip slivers)
    #   2) Whole `int_nw` component is predominantly pure neutral white (p250 >= 0.66, exact255 >= 0.16, neutral median)
    #   3) Direct 1px enclosing boundary is >= 88% solid wall (dark outline or saturated gold/color, never pale shading)
    int_nw = fg & is_near_white
    if int_nw.any():
        fys_all = np.where(fg)[0]
        sprite_h_est = (int(fys_all.max()) - int(fys_all.min()) + 1) / max(1, rows) if len(fys_all) else 200.0
        chibi_px = max(3.0, sprite_h_est / 38.0)
        min_hole_area = max(65, int(1.8 * chibi_px * chibi_px))
        min_hole_span = max(6, int(0.65 * chibi_px))
        large_halo_area = int(12.0 * chibi_px * chibi_px)

        pure250 = (rgb_arr[:, :, 0] >= 250) & (rgb_arr[:, :, 1] >= 250) & (rgb_arr[:, :, 2] >= 250)
        lum = 0.299 * rgb_arr[:, :, 0] + 0.587 * rgb_arr[:, :, 1] + 0.114 * rgb_arr[:, :, 2]
        sat = np.max(rgb_arr, axis=2).astype(np.int32) - np.min(rgb_arr, axis=2).astype(np.int32)
        is_wall = (lum < 190.0) | (sat > 38)
        vis_h = np.zeros((H, W), dtype=bool)
        hole_mask = np.zeros((H, W), dtype=bool)
        for y in range(H):
            for x in range(W):
                if int_nw[y, x] and not vis_h[y, x]:
                    hq = deque([(y, x)])
                    vis_h[y, x] = True
                    pts = []
                    bdr = []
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
                    area = len(pts)
                    if area < min_hole_area:
                        continue
                    pys = [p[0] for p in pts]
                    pxs = [p[1] for p in pts]
                    pw_w = max(pxs) - min(pxs) + 1
                    pw_h = max(pys) - min(pys) + 1
                    if min(pw_w, pw_h) < min_hole_span:
                        continue
                    vals = rgb_arr[pys, pxs]
                    med = np.median(vals, axis=0)
                    min_med_req = 252.0 if area >= large_halo_area else 252.5
                    if float(med.min()) < min_med_req or float(med.max() - med.min()) > 2.5:
                        continue
                    p250_frac = float(pure250[pys, pxs].mean())
                    ex255_frac = float(((vals[:, 0] == 255) & (vals[:, 1] == 255) & (vals[:, 2] == 255)).mean())
                    if p250_frac < 0.66 or ex255_frac < 0.16:
                        continue
                    wall_hits = 0
                    for by, bx in bdr:
                        y0, y1 = max(0, by - 1), min(H, by + 2)
                        x0, x1 = max(0, bx - 1), min(W, bx + 2)
                        if is_wall[y0:y1, x0:x1].any():
                            wall_hits += 1
                    if wall_hits / max(1, len(bdr)) >= 0.88:
                        hole_mask[pys, pxs] = True
        if hole_mask.any():
            fg[hole_mask] = False

    expected = rows * cols
    # If expected == 1 (single character sprite), absorb floating props (like clock dials / orbs) into 1 bbox!
    if expected == 1:
        ys, xs = np.where(fg)
        assert len(ys) > 100, "Empty foreground in single-sprite image"
        y0, y1 = int(ys.min()), int(ys.max()) + 1
        x0, x1 = int(xs.min()), int(xs.max()) + 1
        return [(rgb_arr[y0:y1, x0:x1].copy(), fg[y0:y1, x0:x1].copy(), (x0, y0, x1, y1))]

    # For multi-frame sheets, group into grid cells FIRST if floating accessories exist (clock dials/butterflies/orbs)
    # Try connected components first; if count != expected, use smart grid-cell projection clustering!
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
        # Sort mains into row-major order and absorb small floating satellites (clock dials, floating orbs, sparkles)
        # into their nearest main component!
        if rows == 1:
            mains.sort(key=lambda c: (c[1] + c[3]) / 2.0)
        else:
            mains.sort(key=lambda c: (c[2] + c[4]) / 2.0)
            ordered = []
            for r in range(rows):
                ordered.extend(sorted(mains[r * cols:(r + 1) * cols], key=lambda c: (c[1] + c[3]) / 2.0))
            mains = ordered

        # Assign any satellite component within 45px of a main's bbox to that main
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
            if best_i >= 0 and best_d <= 55:
                mb = m_boxes[best_i]
                mb[1] = min(mb[1], x0); mb[2] = min(mb[2], y0)
                mb[3] = max(mb[3], x1); mb[4] = max(mb[4], y1)
                mb[5].add(lbl)

        results = []
        for _, x0, y0, x1, y1, lbl_set in m_boxes:
            sub_mask = np.isin(labels[y0:y1, x0:x1], list(lbl_set))
            sub_rgb = rgb_arr[y0:y1, x0:x1].copy()
            results.append((sub_rgb, sub_mask, (x0, y0, x1, y1)))
        return results

    # Fallback: clean equal grid slicing when floating parts or close spacing differ from strict CC count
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
    """Zero-Blur pixel-block sampler: samples the inner median core of each native NB3 pixel cell."""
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
    """Strip stray 1px JPEG-ringing halo specks sitting strictly OUTSIDE the dark outline."""
    h, w, _ = arr.shape
    out = arr.copy()
    OUTLINE_COLS = {(33, 27, 43), (56, 46, 62)}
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
                    abs(rgb[0] - rgb[1]) <= 18 and abs(rgb[1] - rgb[2]) <= 18 and rgb[0] >= 95
                )
                if len(nbs) <= 1 and rgb[0] > 215 and rgb[1] > 215 and rgb[2] > 215:
                    to_clear.append((y, x))
                elif bg_cnt >= 2 and is_pale and len(nbs) >= 1 and all(c in OUTLINE_COLS for c in nbs):
                    to_clear.append((y, x))
        if not to_clear:
            break
        for y, x in to_clear:
            out[y, x] = 0
    return out


def prune_small(arr, min_px=10):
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
# 2. Universal 5번 Eye Lock (Custom Character Eye Color & Hair Bangs!)
# ---------------------------------------------------------------------------
def lock_5_eyes_universal(arr, eye_top, eye_bot, hair_bang, foot_y_exclude=11):
    """
    Surgical 5번 eye lock for ANY 37px chibi character on 64x64 or 96x96 FR frames:
      - Seeds face strictly from warm bright skin (248,222,198 ± 8) — NEVER pink blush/hair!
      - Picks the largest skin cluster inside the anatomical head band (immune to pink hair, hands, tall halos/spears)
      - Preserves the chin skin row below blush (ey = fy1 - 3 when face height >= 5, matching Guardian & Lance Knight!)
      - Preserves natural hair/bangs shading (never overwrites forehead hair outside the 2px eye columns)
      - Stamps crisp symmetrical 2px upper lashes + 2x2 eyes (sclera + custom iris) + cute pink blush!
    """
    H, W = arr.shape[:2]
    out = arr.copy()
    a = out[:, :, 3] >= 128
    ys_all, xs_all = np.where(a)
    if len(ys_all) == 0:
        return out
    foot_y = int(ys_all.max())
    top_y = int(ys_all.min())

    r = out[:, :, 0].astype(int)
    g = out[:, :, 1].astype(int)
    b = out[:, :, 2].astype(int)

    # STRICT warm light skin match (tolerant +/- 8 so 248,222,198 & 250,224,200 both match,
    # while pink hair like Bard's (240,174,162) or (242,164,154) is 100% excluded!)
    is_skin_light = a & (np.abs(r - 248) <= 8) & (np.abs(g - 222) <= 8) & (np.abs(b - 198) <= 8)
    is_skin_shade = a & (np.abs(r - 224) <= 10) & (np.abs(g - 184) <= 10) & (np.abs(b - 158) <= 10)
    is_blush      = a & (np.abs(r - 240) <= 8) & (np.abs(g - 174) <= 8) & (np.abs(b - 162) <= 8)

    # Anatomical head band relative to planted feet (works even with tall halos/spears above head!)
    # Standing head crown is ~foot_y-36, face skin sits in [foot_y-31 .. foot_y-16].
    # For crouching frames (shorter total body), allow down to foot_y-13.
    band_top = max(0, foot_y - 34)
    band_bot = max(band_top + 8, foot_y - 13)
    if foot_y - top_y < 26:
        band_top = top_y
        band_bot = foot_y - 8

    # Estimate head horizontal center from upper torso/head band
    m_head_body = (ys_all >= max(0, foot_y - 34)) & (ys_all <= max(0, foot_y - 16))
    exp_cx = float(np.median(xs_all[m_head_body])) if m_head_body.any() else float(np.median(xs_all))
    exp_cy = float(foot_y - 23)

    # Seed connected components STRICTLY from is_skin_light inside head band
    # (NEVER walk through is_skin_shade so face cluster NEVER leaks down into neck/collar!)
    seed_m = is_skin_light.copy()
    seed_m[:band_top, :] = False
    seed_m[min(H, band_bot + 1):, :] = False

    vis = np.zeros_like(seed_m)
    clusters = []
    for y in range(band_top, min(H, band_bot + 1)):
        for x in range(W):
            if seed_m[y, x] and not vis[y, x]:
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
                            if band_top <= ny <= min(H - 1, band_bot) and 0 <= nx < W:
                                if not vis[ny, nx] and seed_m[ny, nx]:
                                    vis[ny, nx] = True
                                    q.append((ny, nx))
                n_light = len(pts)
                if n_light >= 5:
                    ys_c = [p[0] for p in pts]
                    xs_c = [p[1] for p in pts]
                    mcx = float(np.mean(xs_c))
                    mcy = float(np.mean(ys_c))
                    dist = math.hypot(mcx - exp_cx, (mcy - exp_cy) * 1.4)
                    score = n_light * 2.2 - dist * 2.5
                    clusters.append((score, n_light, min(ys_c), max(ys_c), min(xs_c), max(xs_c), pts))

    if not clusters:
        return out

    clusters.sort(key=lambda c: -c[0])
    _, _, fy0, fy1, fx0, fx1, face_pts = clusters[0]

    # Clamp abnormal vertical spill (e.g. skin touching exposed neck/shoulder) to max 7px tall
    if fy1 - fy0 > 6:
        # Keep the densest 6-row span inside the cluster
        y_counts = {}
        for py, px in face_pts:
            y_counts[py] = y_counts.get(py, 0) + 1
        best_y0, best_sum = fy0, -1
        for y_try in range(fy0, fy1 - 4):
            s = sum(y_counts.get(yy, 0) for yy in range(y_try, y_try + 6))
            if s > best_sum:
                best_sum = s
                best_y0 = y_try
        fy0 = best_y0
        fy1 = min(fy1, fy0 + 5)

    # Also compute face horizontal center strictly from the cheek/jaw rows (lower 3 rows of face cluster)
    # so bangs hanging asymmetrically don't pull cx sideways!
    jaw_xs = [px for (py, px) in face_pts if fy1 - 2 <= py <= fy1]
    if len(jaw_xs) >= 4:
        jaw_x0, jaw_x1 = min(jaw_xs), max(jaw_xs)
        cx_jaw = int(round(0.5 * (jaw_x0 + jaw_x1) - 0.15))
    else:
        jaw_x0, jaw_x1 = fx0, fx1
        cx_jaw = int(round(0.5 * (fx0 + fx1)))

    # Tight eye-iris detection strictly inside face box [fy0-1..fy1-1, jaw_x0-1..jaw_x1+1]
    # Uses tight RGB distance (< 36) AND excludes skin/blush/white so dark hair NEVER masquerades as eyes!
    et = np.array(eye_top[:3], dtype=np.float32)
    eb = np.array(eye_bot[:3], dtype=np.float32)
    hb_f = np.array(hair_bang[:3], dtype=np.float32)
    rgb_f = out[:, :, :3].astype(np.float32)
    d_eye = np.minimum(
        np.linalg.norm(rgb_f - et[None, None, :], axis=2),
        np.linalg.norm(rgb_f - eb[None, None, :], axis=2),
    )
    d_hair = np.linalg.norm(rgb_f - hb_f[None, None, :], axis=2)
    # Exclude pixels closer to hair_bang than to eye colors
    is_eye_pix = a & (d_eye < 42.0) & (d_eye < d_hair + 8.0) & (~is_skin_light) & (~is_blush)

    ey_search_y0 = max(0, fy0 - 1)
    ey_search_y1 = max(ey_search_y0, fy1 - 1)
    ey_search_x0 = max(0, jaw_x0 - 1)
    ey_search_x1 = min(W - 1, jaw_x1 + 1)

    sub_e = np.zeros_like(is_eye_pix)
    sub_e[ey_search_y0:ey_search_y1 + 1, ey_search_x0:ey_search_x1 + 1] = is_eye_pix[
        ey_search_y0:ey_search_y1 + 1, ey_search_x0:ey_search_x1 + 1
    ]
    bys, bxs = np.where(sub_e)

    # Determine horizontal eye center cx & exact raw eye row raw_ey
    has_raw_eyes = False
    if len(bxs) >= 2 and (int(bxs.max()) - int(bxs.min())) <= 6:
        cx = int(round(0.5 * (int(bxs.min()) + int(bxs.max())) - 0.5))
        if abs(cx - cx_jaw) > 2:
            cx = cx_jaw
        raw_ey = int(bys.min())
        has_raw_eyes = True
    else:
        cx = cx_jaw
        raw_ey = fy1 - 3

    # CRITICAL CHIN PRESERVATION (matches 01_guardian & 02_lance_knight!):
    # Prefer raw_ey when NB3 drew eyes cleanly at fy1-3 (leaving full chin row ey+3 = fy1!)
    # or at fy1-2 on compact 4px faces, never drifting outside [fy1-3 .. fy1-2].
    face_h = fy1 - fy0 + 1
    if has_raw_eyes and (fy1 - 3 <= raw_ey <= fy1 - 2):
        ey = raw_ey
    elif face_h >= 4:
        ey = fy1 - 3
    else:
        ey = fy1 - 2

    # Clamp ey safely inside face
    ey = max(max(1, fy0 - 1), min(fy1 - 2, ey))

    lx = cx - 2
    rx = cx + 2
    # Keep 6px eye span [lx..rx+1] cleanly centered inside jaw cheeks [jaw_x0..jaw_x1]
    if rx + 1 > jaw_x1 + 1:
        shift = (rx + 1) - (jaw_x1 + 1)
        lx -= shift; rx -= shift
    if lx < jaw_x0 - 1:
        shift = (jaw_x0 - 1) - lx
        lx += shift; rx += shift

    hb = np.array(hair_bang, dtype=np.uint8)
    et_u8 = np.array(eye_top, dtype=np.uint8)
    eb_u8 = np.array(eye_bot, dtype=np.uint8)

    # Surgical cleanup: ONLY clean stray dark-lash / iris pixels directly inside the eye columns,
    # NEVER wiping natural hair highlights or bangs shading!
    eye_cols = (lx, lx + 1, rx, rx + 1)
    for y in range(max(0, ey - 2), min(H, ey + 3)):
        for x in range(max(0, lx - 1), min(W, rx + 3)):
            if out[y, x, 3] < 128:
                continue
            pr, pg, pb = int(out[y, x, 0]), int(out[y, x, 1]), int(out[y, x, 2])
            is_dark_lash = (pr <= 68 and pg <= 58 and pb <= 85)
            is_iris_res = bool(is_eye_pix[y, x])
            if y == ey - 2:
                # Only clean old stray eye/lash pixels strictly above the two eyes
                if x in eye_cols and (is_iris_res or is_dark_lash):
                    out[y, x] = hb
            elif y == ey - 1:
                # Between eyes on lash row: keep natural hair bangs! Only clean stray dark lash/iris
                if lx + 2 <= x <= rx - 1:
                    if is_iris_res or is_dark_lash:
                        out[y, x] = hb
                elif x not in eye_cols:
                    if is_iris_res:
                        out[y, x] = hb
            elif y in (ey, ey + 1):
                if lx <= x <= rx + 1:
                    out[y, x] = COL_SKIN_LT
                elif is_iris_res:
                    out[y, x] = COL_SKIN_LT
            elif y == ey + 2:
                # Inner cheeks between blush points: clean to warm skin (preserve dark chin outline if any)
                if lx + 1 <= x <= rx and not is_dark_lash:
                    out[y, x] = COL_SKIN_LT
                elif is_iris_res:
                    out[y, x] = COL_SKIN_LT

    # Symmetrical 2px upper lashes
    put_px(out, lx,     ey - 1, COL_OUTLINE)
    put_px(out, lx + 1, ey - 1, COL_SOFT_OUT)
    put_px(out, rx,     ey - 1, COL_SOFT_OUT)
    put_px(out, rx + 1, ey - 1, COL_OUTLINE)

    # Crisp 2x2 eyes: sclera + custom character iris!
    put_px(out, lx,     ey,     COL_SCLERA)
    put_px(out, lx + 1, ey,     et_u8)
    put_px(out, lx,     ey + 1, COL_SCLERA)
    put_px(out, lx + 1, ey + 1, eb_u8)

    put_px(out, rx,     ey,     et_u8)
    put_px(out, rx + 1, ey,     COL_SCLERA)
    put_px(out, rx,     ey + 1, eb_u8)
    put_px(out, rx + 1, ey + 1, COL_SCLERA)

    # Trim any stray 3rd outer lash or extra-wide white sclera pixel right outside the 2px eyes
    # (e.g. when a raw eye sat 1px wider than our locked 2px eye, making one eye look 3px wide!).
    hair_is_white = float(np.linalg.norm(hb_f - np.array([250.0, 248.0, 244.0], dtype=np.float32))) <= 55.0
    for side_x in (lx - 1, rx + 2):
        if not (0 <= side_x < W):
            continue
        # Check if an extra 3rd upper lash pixel sits horizontally beside our 2px lash
        had_extra_lash = False
        if 0 <= ey - 1 < H and out[ey - 1, side_x, 3] >= 128:
            pr, pg, pb = int(out[ey - 1, side_x, 0]), int(out[ey - 1, side_x, 1]), int(out[ey - 1, side_x, 2])
            if pr <= 68 and pg <= 58 and pb <= 85:
                # Only trim if pixel below is NOT dark silhouette outline (i.e. it's a horizontal brow/lash extension)
                below_is_outline = False
                if 0 <= ey < H and out[ey, side_x, 3] >= 128:
                    br, bg, bb = int(out[ey, side_x, 0]), int(out[ey, side_x, 1]), int(out[ey, side_x, 2])
                    below_is_outline = (br <= 68 and bg <= 58 and bb <= 85)
                if not below_is_outline:
                    out[ey - 1, side_x] = hb
                    had_extra_lash = True
        # Clean stray white sclera pixel at (side_x, ey / ey+1) for non-white-haired characters
        if not hair_is_white:
            below_is_skin = False
            if 0 <= ey + 2 < H and out[ey + 2, side_x, 3] >= 128:
                sr, sg, sb = int(out[ey + 2, side_x, 0]), int(out[ey + 2, side_x, 1]), int(out[ey + 2, side_x, 2])
                below_is_skin = (abs(sr - 248) <= 10 and abs(sg - 222) <= 10 and abs(sb - 198) <= 10)
            fill_col = COL_SKIN_LT if below_is_skin else hb
            for sy in (ey, ey + 1):
                if 0 <= sy < H and out[sy, side_x, 3] >= 128:
                    pr, pg, pb = int(out[sy, side_x, 0]), int(out[sy, side_x, 1]), int(out[sy, side_x, 2])
                    if pr >= 235 and pg >= 235 and pb >= 230:
                        out[sy, side_x] = fill_col

    # Cute pink blush on outer cheeks (only on skin/non-outline pixels so side-hair & chin outline stay crisp!)
    if ey + 2 < H:
        for bx in (lx, rx + 1):
            if 0 <= bx < W and out[ey + 2, bx, 3] >= 128:
                br, bg, bb = int(out[ey + 2, bx, 0]), int(out[ey + 2, bx, 1]), int(out[ey + 2, bx, 2])
                if not (br <= 68 and bg <= 58 and bb <= 85):
                    out[ey + 2, bx] = COL_BLUSH

    return out


# ---------------------------------------------------------------------------
# 2B. Official 2-Preset Face Style System (Healer vs Lancer)
# ---------------------------------------------------------------------------
# - FACE_STYLE_HEALER ("healer" · 힐러형 · 부드러운 곡선 눈매):
#     ey-1:  H  #  %  H  H  %  #  H    (2px compact upper lash)
#     ey+0:  #  W  E  .  .  E  W  #    (1px gentle diagonal outer lash wing)
#     ey+3:  H  .  .  .  .  .  H  H    (soft rounded 5px chin)
#   -> Used by: 04_chronomancer (시간술사), 05_bard (음유시인), 12_causality_mage (인과술사)
#
# - FACE_STYLE_LANCER ("lancer" · 창술사형 · 시크한 3px L자 아이라인):
#     ey-1:  #  #  %  H  H  %  #  #    (3px extended upper liner -> sharp cat-eye corner!)
#     ey+0:  #  W  E  .  .  E  W  #    (crisp L-shaped outer corner eyeliner)
#     ey+3:  H  H  .  .  .  .  H  H    (sleek tapered 4px chin)
#   -> Used by: 08_dragon_lancer (용창사), 07_dual_blade (쌍검 암살자),
#               02_lance_knight (랜스 창기사), 01_guardian (수호기사), 11_nebula_mage (성운술사)
FACE_STYLE_HEALER = "healer"
FACE_STYLE_LANCER = "lancer"


def stamp_face_style_preset(out, ey, lx, rx, eye_top, eye_bot, hair_mid, hair_sh, style=FACE_STYLE_HEALER):
    """
    Stamp either the Healer curved-arch expression ("healer") or the Lancer sharp 3px
    L-corner fighter expression ("lancer") cleanly onto `out` at (ey, lx, rx).
    """
    et_u8 = np.array(eye_top, dtype=np.uint8)
    eb_u8 = np.array(eye_bot, dtype=np.uint8)
    hm_u8 = np.array(hair_mid, dtype=np.uint8)
    hs_u8 = np.array(hair_sh, dtype=np.uint8)

    # 1. Upper lashes (ey-1) & outer wing corners (ey)
    put_px(out, lx,     ey - 1, COL_OUTLINE)
    put_px(out, lx + 1, ey - 1, COL_SOFT_OUT)
    put_px(out, rx,     ey - 1, COL_SOFT_OUT)
    put_px(out, rx + 1, ey - 1, COL_OUTLINE)
    put_px(out, lx - 1, ey,     COL_OUTLINE)
    put_px(out, rx + 2, ey,     COL_OUTLINE)

    if style == FACE_STYLE_LANCER:
        # Sharp 3px extended cat-eye upper eyeliner (exact 08_dragon_lancer silhouette!)
        put_px(out, lx - 1, ey - 1, COL_OUTLINE)
        put_px(out, rx + 2, ey - 1, COL_OUTLINE)
    else:
        # Soft healer style: hair sits gently above the diagonal outer lash corners
        put_px(out, lx - 1, ey - 1, hm_u8)
        put_px(out, rx + 2, ey - 1, hm_u8)

    # 2. Clean 2x2 5번 eyes + warm-skin bridge & cheeks
    for x in range(lx, rx + 2):
        put_px(out, x, ey,     COL_SKIN_LT)
        put_px(out, x, ey + 1, COL_SKIN_LT)
        put_px(out, x, ey + 2, COL_SKIN_LT)
    put_px(out, lx,     ey,     COL_SCLERA)
    put_px(out, lx + 1, ey,     et_u8)
    put_px(out, lx,     ey + 1, COL_SCLERA)
    put_px(out, lx + 1, ey + 1, eb_u8)

    put_px(out, rx,     ey,     et_u8)
    put_px(out, rx + 1, ey,     COL_SCLERA)
    put_px(out, rx,     ey + 1, eb_u8)
    put_px(out, rx + 1, ey + 1, COL_SCLERA)

    # 3. Soft side-hair directly below outer corners + symmetrical blush
    put_px(out, lx - 1, ey + 1, hm_u8)
    put_px(out, rx + 2, ey + 1, hm_u8)
    put_px(out, lx,     ey + 2, COL_BLUSH)
    put_px(out, rx + 1, ey + 2, COL_BLUSH)

    # 4. Chin row (ey+3): 5px soft rounded chin for Healer, sleek 4px tapered chin for Lancer
    if style == FACE_STYLE_LANCER:
        put_px(out, lx, ey + 3, hs_u8)
        for x in range(lx + 1, rx + 1):
            put_px(out, x, ey + 3, COL_SKIN_LT)
        put_px(out, rx + 1, ey + 3, hs_u8)
    else:
        for x in range(lx, rx + 1):
            put_px(out, x, ey + 3, COL_SKIN_LT)
        put_px(out, rx + 1, ey + 3, hs_u8)

    return out


# ---------------------------------------------------------------------------
# 3. Living 8-Frame 4-Direction Idle + 2-Stage Smooth Blink Builder
# ---------------------------------------------------------------------------
def build_blink_2f(fr_arr, eye_top, eye_bot, hair_bang):
    """Create 2-stage smooth blink frames (Half-Lid, Closed Soft Lash) directly from locked FR Idle F0."""
    H, W = fr_arr.shape[:2]
    ys_all, _ = np.where(fr_arr[:, :, 3] >= 128)
    foot_y = int(ys_all.max()) if len(ys_all) else H - 1
    et = np.array(eye_top[:3], dtype=np.int32)
    eb = np.array(eye_bot[:3], dtype=np.int32)
    rgb = fr_arr[:, :, :3].astype(np.int32)
    m_iris = (fr_arr[:, :, 3] >= 128) & (
        ((rgb[:, :, 0] == et[0]) & (rgb[:, :, 1] == et[1]) & (rgb[:, :, 2] == et[2])) |
        ((rgb[:, :, 0] == eb[0]) & (rgb[:, :, 1] == eb[1]) & (rgb[:, :, 2] == eb[2]))
    )
    # Restrict iris lookup strictly to the anatomical head band [foot_y-33 .. foot_y-16]
    m_iris[:max(0, foot_y - 33), :] = False
    m_iris[min(H, foot_y - 15):, :] = False
    ys, xs = np.where(m_iris)
    half = fr_arr.copy()
    shut = fr_arr.copy()
    if len(ys) < 2:
        return Image.fromarray(half, "RGBA"), Image.fromarray(shut, "RGBA")

    # Filter to the exact 2x2 eye pair (vertical pair of 2 rows where 2 irises sit 3px apart: x_left and x_left+3)
    best_pair = None
    for y in range(int(ys.min()), int(ys.max())):
        row_xs = sorted(set(int(x) for yy, x in zip(ys, xs) if yy == y))
        for x in row_xs:
            if (x + 3) in row_xs and m_iris[y + 1, x] and m_iris[y + 1, x + 3]:
                best_pair = (y, x - 1, x + 3)
                break
        if best_pair is not None:
            break

    if best_pair is not None:
        ey, lx, rx = best_pair
    else:
        ey = int(ys.min())
        x_min, x_max = int(xs.min()), int(xs.max())
        lx = x_min - 1
        rx = x_max

    # Half-Lid: lower top lashes 1px onto ey, skin replaces old ey-1 lash!
    hb_u8 = np.array(hair_bang, dtype=np.uint8)
    for x in (lx, lx + 1, rx, rx + 1):
        put_px(half, x, ey - 1, COL_SKIN_LT)
    # Clean any extended Lancer 3px upper liner pixel at (lx-1, ey-1) / (rx+2, ey-1) during blink
    for ox in (lx - 1, rx + 2):
        if 0 <= ox < W and 0 <= ey - 1 < H and half[ey - 1, ox, 3] >= 128:
            pr, pg, pb = int(half[ey - 1, ox, 0]), int(half[ey - 1, ox, 1]), int(half[ey - 1, ox, 2])
            if pr <= 50 and pg <= 45 and pb <= 65:
                put_px(half, ox, ey - 1, hb_u8)
                put_px(shut, ox, ey - 1, hb_u8)
    put_px(half, lx,     ey, COL_OUTLINE)
    put_px(half, lx + 1, ey, COL_SOFT_OUT)
    put_px(half, rx,     ey, COL_SOFT_OUT)
    put_px(half, rx + 1, ey, COL_OUTLINE)

    # Closed Soft Lash: clean smiling/calm lash line on ey+1, skin on ey-1 & ey!
    for y in (ey - 1, ey):
        for x in (lx, lx + 1, rx, rx + 1):
            put_px(shut, x, y, COL_SKIN_LT)
    # On closed eye, soften outer winged corner lash at (lx-1, ey) / (rx+2, ey) back to hair_bang if present
    for ox in (lx - 1, rx + 2):
        if 0 <= ox < W and shut[ey, ox, 3] >= 128:
            pr, pg, pb = int(shut[ey, ox, 0]), int(shut[ey, ox, 1]), int(shut[ey, ox, 2])
            if pr <= 50 and pg <= 45 and pb <= 65:
                put_px(shut, ox, ey, hb_u8)
    put_px(shut, lx,     ey + 1, COL_SOFT_OUT)
    put_px(shut, lx + 1, ey + 1, COL_OUTLINE)
    put_px(shut, rx,     ey + 1, COL_OUTLINE)
    put_px(shut, rx + 1, ey + 1, COL_SOFT_OUT)

    return Image.fromarray(half, "RGBA"), Image.fromarray(shut, "RGBA")


def build_living_idle_8f(base_fr_arr, base_br_arr, eye_top, eye_bot, hair_bang):
    """
    Pixel-preserving 8-frame living Idle animation (FR/FL/BR/BL) with ZERO waist crack,
    ZERO hair pixel dropout, rock-solid planted boots, overlapping chest/head breath,
    gentle pixel-preserving hair breeze shear, and 2-stage smooth blink!
    """
    # Overlapping breathing schedule:
    # Chest rises 1px on F2,F3,F4; Head rises 1px on F3,F4,F5 (classic 1-frame follow-through!)
    # Keep hair_sh=0: horizontal x-shear on x < cx - 7 splits long twin-tails/ponytails at x = cx - 8 on F3..F5.
    chest_dy = [0, 0, -1, -1, -1,  0, 0, 0]
    head_dy  = [0, 0,  0, -1, -1, -1, 0, 0]
    hair_sh  = [0, 0,  0,  0,  0,  0, 0, 0]

    def animate_side(arr, is_back):
        H, W = arr.shape[:2]
        a = arr[:, :, 3] >= 128
        ys, xs = np.where(a)
        top_y = int(ys.min())
        foot_y = int(ys.max())
        # Anatomical splits scaled proportionally to sprite height (37px -> head_cut=foot-19, waist_y=foot-9; 32px -> head_cut=foot-16, waist_y=foot-8)
        spr_h = max(20, foot_y - top_y + 1)
        head_cut = foot_y - int(round(spr_h * 0.51))
        waist_y  = foot_y - int(round(spr_h * 0.24))
        cx = int(round(float(np.median(xs))))

        frames = []
        for fi in range(8):
            cdy = chest_dy[fi]
            hdy = head_dy[fi]
            hsh = hair_sh[fi]
            out = np.zeros_like(arr)

            # 1. Rock-solid lower legs/boots + waist backing (y >= waist_y - 2) -> ZERO waist seam crack!
            out[waist_y - 2:, :] = arr[waist_y - 2:, :]

            # 2. Upper torso / arms / weapon / skirt (head_cut <= y <= waist_y) shifted by cdy
            for y in range(head_cut, waist_y + 1):
                ny = y + cdy
                if 0 <= ny < H:
                    for x in range(W):
                        if arr[y, x, 3] >= 128:
                            out[ny, x] = arr[y, x]

            # 3. Head / face / crown (y < head_cut) shifted by hdy + gentle hair-tail horizontal shear (dy=0!)
            for y in range(top_y, head_cut + 2):
                ny = y + hdy
                if 0 <= ny < H:
                    for x in range(W):
                        if arr[y, x, 3] >= 128:
                            # Gentle 1px pixel-preserving breeze shear strictly on far-back hair tail (x < cx - 7)
                            sx = x + (hsh if (x < cx - 7 and y >= top_y + 8) else 0)
                            if 0 <= sx < W:
                                out[ny, sx] = arr[y, x]

            # Fill any 1px horizontal shear bridge cleanly so hair never splits!
            if hsh != 0:
                bx = cx - 7
                for y in range(top_y + 8, head_cut + 1):
                    ny = y + hdy
                    if 0 <= ny < H and out[ny, bx, 3] < 128 and arr[y, bx, 3] >= 128:
                        out[ny, bx] = arr[y, bx]

            frames.append(Image.fromarray(out, "RGBA"))
        return frames

    fr_frames = animate_side(base_fr_arr, is_back=False)
    br_frames = animate_side(base_br_arr, is_back=True)
    fl_frames = [ImageOps.mirror(im) for im in fr_frames]
    bl_frames = [ImageOps.mirror(im) for im in br_frames]
    bh, bc = build_blink_2f(base_fr_arr, eye_top, eye_bot, hair_bang)
    return {"front_right": fr_frames, "front_left": fl_frames, "back_right": br_frames, "back_left": bl_frames}, (bh, bc)


# ---------------------------------------------------------------------------
# 4. 2단계 클린 스테인드글라스 Motion Trail Drawing Primitives (Theme-Aware!)
# ---------------------------------------------------------------------------
def draw_sg_arc(canvas, cx, cy, rx, ry, deg_start, deg_end, thick=3.6, primary="pri", add_rim=True, fade=False, theme=None):
    th = theme or DEFAULT_SG_THEME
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
            if rad < 0.25 or rad > 1.35:
                continue
            ang = math.atan2(dy, dx)
            while ang < a0 - 1e-6:
                ang += 2 * math.pi
            if ang > a1 + 1e-6:
                continue
            u = (ang - a0) / span
            taper = math.sin(max(0.0, min(1.0, u)) * math.pi) ** 0.55 if span < 5.8 else 1.0
            local_t = max(1.0, thick * taper)
            r_px = (rad - 1.0) * math.sqrt(rx * ry)
            if -local_t <= r_px <= 0.6:
                fill_mask[y, x] = True
                rel = (r_px + local_t) / (local_t + 0.6)
                if fade:
                    col = t_core if rel > 0.72 else (t_pri if rel > 0.35 else t_sec)
                else:
                    if rel > 0.72:
                        col = t_core
                    elif rel > 0.48:
                        col = t_pri
                    elif rel > 0.24:
                        col = t_sec
                    else:
                        col = t_rose if ((x + y) % 5 == 0 and u > 0.65) else t_deep
                canvas[y, x] = col

    if add_rim:
        ys, xs = np.where(fill_mask)
        for y, x in zip(ys, xs):
            for dy, dx in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                ny, nx = y + dy, x + dx
                if 0 <= ny < h and 0 <= nx < w and not fill_mask[ny, nx] and canvas[ny, nx, 3] < 128:
                    canvas[ny, nx] = t_rim


def draw_sg_line(canvas, x0, y0, x1, y1, half_w=2.0, primary="pri", add_rim=True, theme=None):
    th = theme or DEFAULT_SG_THEME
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
            hw = max(0.75, half_w * taper)
            if d <= hw:
                fill_mask[y, x] = True
                rel = 1.0 - (d / max(0.01, hw))
                canvas[y, x] = t_core if rel > 0.55 else (t_pri if rel > 0.25 else t_sec)

    if add_rim:
        ys, xs = np.where(fill_mask)
        for y, x in zip(ys, xs):
            for dy, dx in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                ry, rx = y + dy, x + dx
                if 0 <= ry < h and 0 <= rx < w and not fill_mask[ry, rx] and canvas[ry, rx, 3] < 128:
                    canvas[ry, rx] = t_rim


def draw_star_glint(canvas, cx, cy, radius=3, theme=None):
    th = theme or DEFAULT_SG_THEME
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
# 5. Standardized Character Processing Pipeline (Base, Idle, Run, 4 Skills)
# ---------------------------------------------------------------------------
def extract_single_standing_base(raw_path, palette_rgb, eye_top, eye_bot, hair_bang, is_back=False, target_h=37.0):
    """Extract a single standing base sprite to exact target_h height centered on 64x64 (FOOT_Y=60)."""
    im = Image.open(raw_path).convert("RGB")
    comps = extract_ordered_components(np.array(im), 1, 1)
    sub_rgb, sub_mask, _ = comps[0]
    raw_h = sub_mask.shape[0]
    step = raw_h / float(target_h)
    g = resample_native_block_grid(sub_rgb, sub_mask, step, palette_rgb)
    ys, xs = np.where(g[:, :, 3] >= 128)
    fl = int(ys.max())
    cx = int(round(float(np.median(xs))))
    canvas = np.zeros((IDLE_CANVAS, IDLE_CANVAS, 4), dtype=np.uint8)
    ox = int(round(32 - cx))
    oy = int(round(IDLE_FOOT_Y - fl))
    gh, gw = g.shape[:2]
    for y in range(gh):
        ny = oy + y
        if 0 <= ny < IDLE_CANVAS:
            for x in range(gw):
                nx = ox + x
                if 0 <= nx < IDLE_CANVAS and g[y, x, 3] >= 128:
                    canvas[ny, nx] = g[y, x]
    canvas = seal_outline(canvas)
    canvas = prune_small(canvas, min_px=10)
    if not is_back:
        canvas = lock_5_eyes_universal(canvas, eye_top, eye_bot, hair_bang)
    return canvas


def extract_run_strip(raw_path, palette_rgb, eye_top, eye_bot, hair_bang, is_back=False, target_h=37.0):
    """Extract 1x6 Run strip to 64x64 RGBA at exact 37px scale with rock-solid head/torso anchor."""
    im = Image.open(raw_path).convert("RGB")
    comps = extract_ordered_components(np.array(im), 1, 6)
    # Calibrate step from median standing/contact height (F0 & F3)
    hs = sorted(c[1].shape[0] for c in comps)
    ref_h = float(np.median(hs[1:5]))
    step = ref_h / target_h
    jump_y = [0, 0, -2, 0, 0, -2]

    out_frames = []
    for fi, (sub_rgb, sub_mask, _) in enumerate(comps):
        g = resample_native_block_grid(sub_rgb, sub_mask, step, palette_rgb)
        ys, xs = np.where(g[:, :, 3] >= 128)
        fl = int(ys.max())
        # Anchor strictly to head/upper-torso median X (top 14px)
        m_top = ys <= int(ys.min()) + 14
        cx = int(round(float(np.median(xs[m_top])))) if m_top.any() else int(round(float(np.median(xs))))
        canvas = np.zeros((IDLE_CANVAS, IDLE_CANVAS, 4), dtype=np.uint8)
        ox = int(round(32 - cx))
        oy = int(round(IDLE_FOOT_Y + jump_y[fi] - fl))
        gh, gw = g.shape[:2]
        for y in range(gh):
            ny = oy + y
            if 0 <= ny < IDLE_CANVAS:
                for x in range(gw):
                    nx = ox + x
                    if 0 <= nx < IDLE_CANVAS and g[y, x, 3] >= 128:
                        canvas[ny, nx] = g[y, x]
        canvas = seal_outline(canvas)
        canvas = prune_small(canvas, min_px=10)
        if not is_back:
            canvas = lock_5_eyes_universal(canvas, eye_top, eye_bot, hair_bang)
        out_frames.append(Image.fromarray(canvas, "RGBA"))
    return out_frames


def extract_skill_strip(raw_path, rows, cols, recover_idx, lunge_x, jump_y, palette_rgb, eye_top, eye_bot, hair_bang, is_back=False, anchor_mode="head_crown", target_h=37.0):
    """Extract 1x6 or 2x4 skill sheet to 96x96 RGBA (FOOT=(48, 76)) at exact 37px recover height."""
    im = Image.open(raw_path).convert("RGB")
    comps = extract_ordered_components(np.array(im), rows, cols)
    rec_h = comps[recover_idx][1].shape[0]
    step = rec_h / target_h

    frames_body = []
    for fi, (sub_rgb, sub_mask, _) in enumerate(comps):
        g = resample_native_block_grid(sub_rgb, sub_mask, step, palette_rgb)
        ys, xs = np.where(g[:, :, 3] >= 128)
        if len(ys) == 0:
            frames_body.append(np.zeros((ATK_CANVAS, ATK_CANVAS, 4), dtype=np.uint8))
            continue
        fl = int(ys.max())
        if anchor_mode == "head_crown":
            # Exclude weapons raised high above head by anchoring to y in [fl - 36 .. fl - 22]
            m_h = (ys >= fl - 36) & (ys <= fl - 22)
            best_cx = int(round(float(np.median(xs[m_h])))) if m_h.any() else int(round(float(np.median(xs))))
        elif anchor_mode == "torso":
            m_t = (ys >= fl - 26) & (ys <= fl - 12)
            best_cx = int(round(float(np.median(xs[m_t])))) if m_t.any() else int(round(float(np.median(xs))))
        else:
            m_h = ys <= int(ys.min()) + 14
            best_cx = int(round(float(np.median(xs[m_h])))) if m_h.any() else int(round(float(np.median(xs))))

        canvas = np.zeros((ATK_CANVAS, ATK_CANVAS, 4), dtype=np.uint8)
        ox = int(round(ATK_CENTER_X + lunge_x[fi] - best_cx))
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
        canvas = prune_small(canvas, min_px=10)
        if not is_back:
            canvas = lock_5_eyes_universal(canvas, eye_top, eye_bot, hair_bang)
        frames_body.append(canvas)
    return frames_body


def build_skills_preview_png(char_ko, char_role, all_results, out_path):
    """Build a crisp 2x inspection preview sheet for a character's 4 Core Skills (FR & BR)."""
    cell_w, cell_h = 160, 160
    max_cols = max(len(r["fr_vfx"]) for r in all_results)
    lbl_w = 195
    pad = 14
    header_h = 68
    n_rows = len(all_results) * 2
    W = lbl_w + max_cols * (cell_w + 8) + pad * 2
    H = header_h + n_rows * (cell_h + 10) + pad * 2

    im = Image.new("RGBA", (W, H), (22, 20, 30, 255))
    dr = ImageDraw.Draw(im)
    f_title = get_font(20, True)
    f_sub = get_font(12, False)
    f_lbl = get_font(14, True)
    f_sm = get_font(11, False)

    names = " · ".join(f"{r['skill']['key']} {r['skill']['ko']}({len(r['fr_vfx'])}F)" for r in all_results)
    dr.text((pad + 6, 12), f"ASTELLA — {char_ko} ({char_role} · 37px) 핵심 스킬 {len(all_results)}종 (96×96 · 2단계 클린 스테인드글라스)", fill=(246, 238, 217, 255), font=f_title)
    dr.text((pad + 6, 40), f"{names} | 제로-블러 전용 팔레트 + 5번 눈 고정 (2× NEAREST)", fill=(172, 166, 198, 255), font=f_sub)

    row_i = 0
    accents = [(230, 190, 88, 255), (122, 212, 248, 255), (242, 162, 218, 255), (132, 224, 168, 255)]
    for si, res in enumerate(all_results):
        sk = res["skill"]
        acc = accents[si % len(accents)]
        for dir_tag, frames in [("FR 정면-우 →", res["fr_vfx"]), ("BR 후면-우 ↗", res["br_vfx"])]:
            ry = header_h + row_i * (cell_h + 10)
            dr.rounded_rectangle([pad, ry, pad + lbl_w - 10, ry + cell_h], radius=8, fill=(32, 29, 44, 255), outline=(64, 58, 86, 255))
            dr.rectangle([pad + 8, ry + 14, pad + 14, ry + 48], fill=acc)
            dr.text((pad + 22, ry + 14), f"[{sk['key']}] {sk['ko']}", fill=acc, font=f_lbl)
            dr.text((pad + 22, ry + 36), dir_tag, fill=(235, 230, 245, 255), font=f_sm)
            dr.text((pad + 22, ry + 58), f"96×96 · {len(frames)}F · {int(sk['fps'])} FPS", fill=(160, 154, 184, 255), font=f_sm)
            dr.text((pad + 22, ry + 78), f"Hit: F{sk['hit_frame']}", fill=(140, 224, 200, 255), font=f_sm)
            if sk.get("vfx_id"):
                dr.text((pad + 22, ry + 98), f"+ {sk['vfx_id']}", fill=(230, 190, 88, 255), font=f_sm)

            for fi, fimg in enumerate(frames):
                cx = pad + lbl_w + fi * (cell_w + 8)
                is_hit = (fi == sk["hit_frame"])
                bg = (40, 34, 56, 255) if is_hit else (30, 28, 42, 255)
                bd = acc if is_hit else (58, 54, 78, 255)
                dr.rounded_rectangle([cx, ry, cx + cell_w, ry + cell_h], radius=6, fill=bg, outline=bd, width=2 if is_hit else 1)
                crop = fimg.crop((8, 10, 88, 90)).resize((cell_w, cell_h), Image.Resampling.NEAREST)
                im.alpha_composite(crop, (cx, ry))
                dr.text((cx + 6, ry + 5), sk["phases"][fi], fill=acc if is_hit else (190, 184, 212, 255), font=f_sm)
            row_i += 1

    im.save(out_path, "PNG")
    return out_path


# ---------------------------------------------------------------------------
# 6. Unified Playable Boss-Arena Combat Sandbox HTML Generator (< 350 KB!)
# ---------------------------------------------------------------------------
def build_character_sandbox_html(char_cfg, anim_dir, vfx_specs, back_href="../../index.html"):
    """
    Build `<anim_dir>/index.html` identical in UX & exact-integer-pixel quality across all 9 characters:
      - Idle 8F or 12F + 2-Stage/3-Stage Smooth Blink
      - Run 6F or 12F + Periodic Run Blink
      - Signature Class Skills (6F/8F or Boss-Grade 10F/12F, Hotkeys 1-4 + Combo Loop + WASD + Patrol)
      - Supports Melee (`target_hitbox`), Projectile (`projectile`), Ranged Summon (`ranged_summon`),
        and Ally/Self-Feet Heal/Guard (`self_feet`) VFX!
      - Automatically validates `node --check` exit 0!
    """
    slug = char_cfg["slug"]
    idle_prefix = char_cfg.get("file_prefix", slug)
    idle_path_12 = os.path.join(anim_dir, "Idle", f"{idle_prefix}_idle_4dir_12f_sheet.png")
    idle_path_8  = os.path.join(anim_dir, "Idle", f"{idle_prefix}_idle_4dir_8f_sheet.png")
    idle_sheet_path = idle_path_12 if os.path.exists(idle_path_12) else idle_path_8
    idle_master = Image.open(idle_sheet_path).convert("RGBA")
    idle_count = max(1, idle_master.width // IDLE_CANVAS)

    blink2 = Image.open(os.path.join(anim_dir, "Idle", f"{idle_prefix}_idle_front_right_blink_2f.png")).convert("RGBA")
    bh = blink2.crop((0, 0, 64, 64))
    bc = blink2.crop((64, 0, 128, 64))
    idle_embed = Image.new("RGBA", (64 * (idle_count + 2), 64 * 4), (0, 0, 0, 0))
    idle_embed.paste(idle_master, (0, 0))
    idle_embed.paste(bh, (idle_count * 64, 0)); idle_embed.paste(bc, ((idle_count + 1) * 64, 0))
    idle_embed.paste(ImageOps.mirror(bh), (idle_count * 64, 64)); idle_embed.paste(ImageOps.mirror(bc), ((idle_count + 1) * 64, 64))

    default_idle_phases = (
        ["F0 Rest", "F1 Calm", "F2 Inhale", "F3 Chest+", "F4 Rise+", "F5 Peak+",
         "F6 Crest★", "F7 Hold+", "F8 Exhale", "F9 Soft", "F10 Settle", "F11 Calm"]
        if idle_count == 12 else
        ["F0 Rest", "F1 Inhale", "F2 Chest+", "F3 Peak+", "F4 Crest★", "F5 Exhale", "F6 Settle", "F7 Calm"]
    )
    idle_fps_default = float(char_cfg.get("idle_fps", 9.5 if idle_count >= 12 else 6.5))

    run_path_12 = os.path.join(anim_dir, "Run", f"{idle_prefix}_run_4dir_12f_sheet.png")
    run_path_6  = os.path.join(anim_dir, "Run", f"{idle_prefix}_run_4dir_6f_sheet.png")
    run_sheet_path = run_path_12 if os.path.exists(run_path_12) else run_path_6
    run_sheet = Image.open(run_sheet_path).convert("RGBA")
    run_count = max(1, run_sheet.width // IDLE_CANVAS)
    run_blink_map = {}
    run_sheet_embed = run_sheet
    for nb, targets in ((3, [6, 7, 8]), (2, [4, 5])):
        rb_path = os.path.join(anim_dir, "Run", f"{idle_prefix}_run_front_right_blink_{nb}f.png")
        if os.path.exists(rb_path) and max(targets) < run_count:
            rb_im = Image.open(rb_path).convert("RGBA")
            run_sheet_embed = Image.new("RGBA", (IDLE_CANVAS * (run_count + nb), IDLE_CANVAS * 4), (0, 0, 0, 0))
            run_sheet_embed.paste(run_sheet, (0, 0))
            for bi, tgt_f in enumerate(targets):
                bf = rb_im.crop((bi * IDLE_CANVAS, 0, (bi + 1) * IDLE_CANVAS, IDLE_CANVAS))
                slot_idx = run_count + bi
                run_sheet_embed.paste(bf, (slot_idx * IDLE_CANVAS, 0))
                run_sheet_embed.paste(ImageOps.mirror(bf), (slot_idx * IDLE_CANVAS, IDLE_CANVAS))
                run_blink_map[str(tgt_f)] = slot_idx
            break
    default_run_phases = (
        ["F0 Contact A", "F1 Absorb A", "F2 Down A", "F3 Push A", "F4 Apex A", "F5 Land A",
         "F6 Contact B", "F7 Absorb B", "F8 Down B", "F9 Push B", "F10 Apex B", "F11 Land B"]
        if run_count == 12 else
        (["F0 Contact A", "F1 Down A", "F2 Air A", "F3 Contact B", "F4 Down B", "F5 Air B"]
         if run_count == 6 else [f"F{i}" for i in range(run_count)])
    )
    default_run_air = [3, 4, 5, 9, 10, 11] if run_count == 12 else ([2, 5] if run_count == 6 else [])
    run_fps_default = int(char_cfg.get("run_fps", 14 if run_count >= 10 else 11))
    atk_dir = os.path.join(anim_dir, "Attacks")
    with open(os.path.join(atk_dir, "attacks_manifest.json"), "r", encoding="utf-8") as f:
        atk_manifest = json.load(f)

    attacks_data = []
    for sk in atk_manifest["skills"]:
        sh_im = Image.open(os.path.join(atk_dir, sk["sheet4Dir"])).convert("RGBA")
        attacks_data.append({
            "slug": sk["slug"],
            "key": sk["key"],
            "ko": sk["ko"],
            "en": sk["en"],
            "frameCount": sk["frameCount"],
            "fps": sk["fps"],
            "hitFrame": sk["hitFrame"],
            "vfxId": sk["vfxId"],
            "vfxMode": sk.get("vfxMode", "target_hitbox"),
            "airFrames": sk.get("airFrames", []),
            "phases": sk["phases"],
            "sheet": img_to_webp_b64(sh_im),
        })

    default_atk_fps = int(round(max((a["fps"] for a in attacks_data), default=12.0)))

    vfx_data = {}
    for vid, meta in vfx_specs.items():
        if os.path.exists(meta["path"]):
            im = Image.open(meta["path"]).convert("RGBA")
            sz = meta.get("size", im.height)
            n_f = meta.get("frames", im.width // sz)
            entry = {
                "frames": n_f,
                "fps": meta.get("fps", 24),
                "size": sz,
                "pivotX": meta.get("pivotX", sz // 2),
                "pivotY": meta.get("pivotY", int(sz * 0.72)),
                "sheet": img_to_webp_b64(im),
            }
            for opt in ("projFlyFrames", "impactStart", "speed", "startFrame", "impactTriggerFrame"):
                if opt in meta:
                    entry[opt] = meta[opt]
            vfx_data[vid] = entry

    boss_meta = {
        "s1_normal": ("Stage 1 노멀 · 수호석상 (62px)", 78, 22),
        "s5_normal": ("Stage 5 노멀 · 유스티티아 (62px)", 78, 22),
        "s1_hard":   ("Stage 1 하드 · 왜곡된 집행자 (89px)", 110, 30),
    }
    boss_list = []
    for k, p in BOSS_FILES.items():
        im = Image.open(p).convert("RGBA")
        lbl, foot_y, hb_r = boss_meta[k]
        boss_list.append({
            "id": k, "label": lbl, "w": im.width, "h": im.height,
            "footY": foot_y, "hitboxR": hb_r,
            "src": img_to_webp_b64(im),
        })

    data = {
        "charKo": char_cfg["ko"],
        "charEn": char_cfg["en"],
        "charRole": char_cfg["role"],
        "heroHeightPx": char_cfg.get("height_px", 37),
        "backHref": back_href,
        "runSheet": img_to_webp_b64(run_sheet_embed),
        "idleSheet": img_to_webp_b64(idle_embed),
        "idleCount": idle_count,
        "idleFps": idle_fps_default,
        "idlePhases": char_cfg.get("idle_phases", default_idle_phases),
        "runCount": run_count,
        "runFps": run_fps_default,
        "runAirFrames": char_cfg.get("run_air_frames", default_run_air),
        "runBlinkMap": run_blink_map,
        "runPhases": char_cfg.get("run_phases", default_run_phases),
        "defaultAtkFps": default_atk_fps,
        "attacks": attacks_data,
        "vfx": vfx_data,
        "bosses": boss_list,
    }
    return render_sandbox_html_from_data(data, os.path.join(anim_dir, "index.html"), tag=char_cfg["slug"])


def render_sandbox_html_from_data(data, html_path, tag="sandbox"):
    """Render unified character animation sandbox HTML from serialized DATA dict."""
    data_json = json.dumps(data, ensure_ascii=False)
    attacks_data = data["attacks"]
    has_attacks = len(attacks_data) > 0
    first_slug = attacks_data[0]["slug"] if has_attacks else "idle"
    init_mode = "combat" if has_attacks else "idle"
    init_attacking = "true" if has_attacks else "false"
    init_combo = "true" if has_attacks else "false"
    char_ko = data["charKo"]
    char_role = data["charRole"]
    hero_h = data.get("heroHeightPx", 37)
    back_href = data.get("backHref", "../../index.html")
    idle_n = int(data.get("idleCount", 8))
    idle_fps_init = float(data.get("idleFps", 9.5 if idle_n >= 12 else 6.5))
    run_n = int(data.get("runCount", 6))
    run_fps_init = int(data.get("runFps", 14 if run_n >= 10 else 11))
    atk_fps_init = int(data.get("defaultAtkFps", 12))
    page_title = (
        f"Astella — {char_ko} ({char_role} · {hero_h}px) 대기 {idle_n}F · 달리기 {run_n}F · 핵심 스킬 {len(attacks_data)}종 통합 샌드박스"
        if has_attacks else
        f"Astella — {char_ko} ({char_role} · {hero_h}px) 기본 모션 (대기 {idle_n}F + 눈깜빡임 · 달리기 {run_n}F) 샌드박스"
    )
    h1_title = (
        f"Astella — {char_ko} ({char_role} · {hero_h}px) 통합 전투 샌드박스"
        if has_attacks else
        f"Astella — {char_ko} ({char_role} · {hero_h}px) 기본 모션 샌드박스"
    )
    sub_prefix = (
        f'<span class="kbd">1</span><span class="kbd">2</span><span class="kbd">3</span><span class="kbd">4</span> 핵심 스킬 {len(attacks_data)}종 즉시 발동(연타 시 콤보 전환) ·\n    '
        if has_attacks else
        f"대기 {idle_n}F + 눈깜빡임 · 달리기 {run_n}F ({run_fps_init} FPS · 4방향 · 빈손 기준) ·\n    "
    )
    skill_bar_style = "" if has_attacks else ' style="display:none;"'
    atk_fps_style = "" if has_attacks else ' style="display:none;"'

    html = f"""<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="UTF-8" />
<title>{page_title}</title>
<style>
  :root {{
    --bg: #14131b; --panel: #1e1c28; --panel2: #272434;
    --border: #3c374e; --gold: #e6be58; --cyan: #7ae6ff; --ivory: #f6eed9; --muted: #a6a0bc;
  }}
  * {{ box-sizing: border-box; }}
  body {{
    margin: 0; padding: 16px;
    background: var(--bg); color: var(--ivory);
    font-family: "Malgun Gothic", "Segoe UI", sans-serif;
  }}
  .wrap {{ max-width: 1120px; margin: 0 auto; }}
  .top-bar {{ display: flex; flex-wrap: wrap; align-items: center; gap: 10px; margin-bottom: 6px; }}
  .back-btn {{
    display: inline-flex; align-items: center; gap: 5px;
    padding: 5px 11px; border-radius: 7px;
    background: #252f46; border: 1px solid #5578a8;
    color: #dff4ff; text-decoration: none; font-size: 12.5px; font-weight: 700;
    transition: border-color 0.12s, color 0.12s, background 0.12s;
  }}
  .back-btn:hover {{ border-color: var(--gold); color: var(--gold); background: #312c42; }}
  h1 {{ margin: 0; font-size: 19px; }}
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
  .btn.active {{ border-color: var(--gold); color: var(--gold); background: #312c42; }}
  .btn.skill {{ border-color: #4f6b8a; color: #b8e8ff; background: #202a3b; font-weight: 700; }}
  .btn.skill:hover {{ border-color: var(--cyan); color: #fff; }}
  .btn.skill.active {{ border-color: var(--gold); color: var(--gold); background: #382f46; }}
  .lbl {{ font-size: 12px; color: var(--muted); margin-right: 4px; }}
  .rgb-bar {{
    display: inline-flex; align-items: center; gap: 5px; flex-wrap: wrap;
    background: var(--panel2); border: 1px solid var(--border); border-radius: 6px; padding: 3px 7px;
  }}
  .rgb-bar input[type=color] {{
    width: 24px; height: 22px; padding: 0; border: 1px solid #6b638a; border-radius: 4px;
    background: transparent; cursor: pointer;
  }}
  .rgb-lbl {{ display: inline-flex; align-items: center; gap: 2px; font-size: 11px; color: var(--muted); font-weight: 700; }}
  .rgb-lbl input[type=number] {{
    width: 46px; padding: 2px 4px; border-radius: 4px; border: 1px solid var(--border);
    background: #181622; color: var(--ivory); font-size: 11.5px; text-align: center;
  }}
  .rgb-presets {{ display: inline-flex; gap: 4px; align-items: center; margin-left: 2px; }}
  .swatch {{
    width: 16px; height: 16px; border-radius: 4px; border: 1px solid #8a82a6;
    cursor: pointer; padding: 0; flex-shrink: 0;
  }}
  .swatch:hover {{ transform: scale(1.12); border-color: var(--gold); }}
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
  a.hub {{ color: var(--cyan); text-decoration: none; font-size: 12px; margin-left: 10px; }}
  a.hub:hover {{ text-decoration: underline; }}
</style>
</head>
<body>
<div class="wrap">
  <div class="top-bar">
    <a class="back-btn" href="{back_href}">← 전체 캐릭터</a>
    <h1>{h1_title}</h1>
  </div>
  <p class="sub">
    {sub_prefix}<span class="kbd">W</span><span class="kbd">A</span><span class="kbd">S</span><span class="kbd">D</span> 이동 ·
    <span class="kbd">[</span><span class="kbd">]</span> 프레임 1칸 이동 · <span class="kbd">Space</span> 정지/재생
  </p>

  <div class="card">
    <div class="controls"{skill_bar_style}>
      <span class="lbl">전투 스킬:</span>
      <div class="grp" id="skillActionBtns"></div>
      <button class="btn" id="loopSkillBtn">스킬 반복 ON</button>
    </div>
    <div class="controls">
      <div class="grp" id="modeBtns"></div>
      <div class="grp" id="dirBtns"></div>
      <div class="grp" id="bossBtns"></div>
      <div class="grp" id="zoomBtns"></div>
      <button class="btn active" id="blinkBtn">눈깜빡임 ON</button>
      <button class="btn" id="pauseBtn">일시정지</button>
    </div>
    <div class="controls">
      <span class="lbl"{atk_fps_style}>스킬 FPS: <strong id="atkFpsVal">{atk_fps_init}</strong></span>
      <input type="range" id="atkFpsSlider" min="6" max="24" value="{atk_fps_init}"{atk_fps_style} />
      <span class="lbl" style="margin-left:10px;">대기 FPS: <strong id="idleFpsVal">{idle_fps_init:g}</strong></span>
      <input type="range" id="idleFpsSlider" min="4" max="16" step="0.5" value="{idle_fps_init:g}" />
      <span class="lbl" style="margin-left:10px;">달리기 FPS: <strong id="runFpsVal">{run_fps_init}</strong></span>
      <input type="range" id="runFpsSlider" min="6" max="24" value="{run_fps_init}" />
      <span class="lbl" style="margin-left:10px;">배경:</span>
      <div class="grp" id="bgBtns"></div>
      <div class="rgb-bar" id="rgbBar" title="RGB 배경색 지정 (0~255)">
        <input type="color" id="bgColorPicker" value="#ffffff" title="색상 선택" />
        <label class="rgb-lbl">R<input type="number" id="bgR" min="0" max="255" value="255" /></label>
        <label class="rgb-lbl">G<input type="number" id="bgG" min="0" max="255" value="255" /></label>
        <label class="rgb-lbl">B<input type="number" id="bgB" min="0" max="255" value="255" /></label>
        <span class="rgb-presets" id="rgbPresets"></span>
      </div>
    </div>
    <div class="stage" id="arenaStage">
      <canvas id="arena" width="840" height="384"></canvas>
    </div>
  </div>

  <div class="card">
    <div class="sec">
      <span>4방향 동시 검수 뷰 (FR / FL / BR / BL · 3× EXACT)</span>
      <div class="grp" id="quadModeBtns"></div>
    </div>
    <div class="stage">
      <canvas id="quadView" width="840" height="224"></canvas>
    </div>
  </div>

  <div class="card">
    <div class="sec">
      <span>프레임별 상세 검수 (클릭 시 해당 프레임 고정 · <span class="kbd">[</span> <span class="kbd">]</span> 이동 · <span class="kbd">Space</span> 재생/정지)</span>
      <div class="grp">
        <button class="btn" id="prevFrameBtn">◀ 이전</button>
        <span class="lbl" id="curFrameLabel" style="margin:0 6px;color:#e6be58;font-weight:700;">F0</span>
        <button class="btn" id="nextFrameBtn">다음 ▶</button>
        <button class="btn" id="resumeFrameBtn">▶ 자동 재생</button>
      </div>
    </div>
    <div class="controls" id="framePillBtns" style="margin-bottom:8px;"></div>
    <div class="stage">
      <canvas id="frameStrip" width="840" height="148" style="cursor:pointer;"></canvas>
    </div>
  </div>
</div>

<script>
const DATA = {data_json};
const state = {{
  mode: "{init_mode}",
  quadMode: "{first_slug}",
  bossIdx: 0,
  zoom: 3,
  bgMode: "dungeon",
  bgRgb: [255, 255, 255],
  idleFps: {idle_fps_init:g},
  runFps: {run_fps_init},
  atkFps: {atk_fps_init},
  blink: true,
  paused: false,
  loopSkill: true,
  forcedIdleSlot: null,
  idleFrame: 0,
  idleCycles: 0,
  runFrame: 0,
  runCycles: 0,
  atkIdx: 0,
  atkFrame: 0,
  attacking: {init_attacking},
  comboQueue: DATA.attacks.map((_, i) => i),
  comboPos: 0,
  comboLoopActive: {init_combo},
  hitTriggeredFrame: -1,
  bossFlashT: 0,
  bossShakeT: 0,
  dir: 0,
  px: 120, py: 106,
  patrolT: 0,
  moving: false,
}};
const keys = {{}};
const activeVfx = [];
const activeProjs = [];
let runImg = null, idleImg = null;
const atkImgs = {{}};
const vfxImgs = {{}};
const bossImgs = {{}};
let lastTime = 0, idleAcc = 0, runAcc = 0, atkAcc = 0, comboGapT = 0;

const ARENA_CSS_W = 840, ARENA_CSS_H = 384;
const QUAD_CSS_W = 840, QUAD_CSS_H = 224;
const STRIP_CSS_W = 840, STRIP_CSS_H = 148;
const IDLE_N = DATA.idleCount || 8;
const IDLE_SLOT_LABELS = [...(DATA.idlePhases || []), "Blink Half", "Blink Shut"];
let curDpr = 1;

function loadImg(src) {{
  return new Promise((res) => {{ const im = new Image(); im.onload = () => res(im); im.src = src; }});
}}

function syncCanvasDPI() {{
  curDpr = window.devicePixelRatio || 1;
  [["arena", ARENA_CSS_W, ARENA_CSS_H], ["quadView", QUAD_CSS_W, QUAD_CSS_H], ["frameStrip", STRIP_CSS_W, STRIP_CSS_H]].forEach(([id, cw, ch]) => {{
    const el = document.getElementById(id);
    const pw = Math.round(cw * curDpr), ph = Math.round(ch * curDpr);
    if (el.width !== pw || el.height !== ph) {{ el.width = pw; el.height = ph; }}
    el.style.width = cw + "px";
    el.style.height = ch + "px";
  }});
}}

function getPhysZoom(baseZoom) {{
  return Math.max(1, Math.round(baseZoom * curDpr));
}}

function getAttackBySlug(slug) {{
  return DATA.attacks.find((a) => a.slug === slug) || null;
}}

function getIdleSlot(dir) {{
  if (state.forcedIdleSlot !== null) {{
    if (state.forcedIdleSlot >= IDLE_N && dir >= 2) return 0;
    return state.forcedIdleSlot;
  }}
  if (state.blink && (dir === 0 || dir === 1) && (state.idleCycles % 3 === 2)) {{
    if (IDLE_N >= 12) {{
      if (state.idleFrame === IDLE_N - 3 || state.idleFrame === IDLE_N - 1) return IDLE_N;
      if (state.idleFrame === IDLE_N - 2) return IDLE_N + 1;
    }} else {{
      if (state.idleFrame === IDLE_N - 2) return IDLE_N;
      if (state.idleFrame === IDLE_N - 1) return IDLE_N + 1;
    }}
  }}
  return state.idleFrame;
}}

function getRunSlot(dir) {{
  if (!state.paused && state.blink && (dir === 0 || dir === 1) && DATA.runBlinkMap && (state.runCycles % 4 === 3)) {{
    const mapped = DATA.runBlinkMap[String(state.runFrame)];
    if (mapped !== undefined) return mapped;
  }}
  return state.runFrame;
}}

function triggerSkill(idx, isComboChain = false) {{
  state.paused = false;
  state.forcedIdleSlot = null;
  state.attacking = true;
  state.atkIdx = idx;
  state.atkFrame = 0;
  atkAcc = 0;
  comboGapT = 0;
  state.hitTriggeredFrame = -1;
  state.comboLoopActive = isComboChain;
  if (isComboChain) {{
    state.comboPos = 0;
    state.atkIdx = state.comboQueue[0];
  }}
  state.quadMode = DATA.attacks[state.atkIdx].slug;
  if (state.mode === "idle" || state.mode === "patrol") state.mode = "combat";
  renderButtons();
  syncPauseUI();
}}

function spawnSkillVfx(sk, previewPeak = false) {{
  const arena = document.getElementById("arena");
  const z = getPhysZoom(state.zoom);
  const boss = DATA.bosses[state.bossIdx];
  const bossX = Math.round((arena.width / z) * 0.67);
  const bossY = Math.round((arena.height / z) - 20);
  const dx = state.px - bossX;
  const dy = state.py - bossY;
  const dist = Math.max(1, Math.hypot(dx, dy));
  const hitX = Math.round(bossX + (dx / dist) * boss.hitboxR);
  const hitY = Math.round(bossY + (dy / dist) * Math.min(8, boss.hitboxR * 0.35));

  if (sk.vfxMode === "self_feet" && sk.vfxId && DATA.vfx[sk.vfxId]) {{
    const meta = DATA.vfx[sk.vfxId];
    const baseF = meta.startFrame || 0;
    if (previewPeak) {{ activeVfx.length = 0; activeProjs.length = 0; }}
    activeVfx.push({{ id: sk.vfxId, x: Math.round(state.px), y: Math.round(state.py), frame: previewPeak ? Math.min(meta.frames - 1, baseF + 4) : baseF, acc: 0, impactDone: true }});
    return;
  }}

  if (sk.vfxMode === "projectile" && sk.vfxId && DATA.vfx[sk.vfxId]) {{
    const meta = DATA.vfx[sk.vfxId];
    const facingLeft = (state.dir === 1 || state.dir === 3);
    const startX = Math.round(state.px + (facingLeft ? -16 : 16));
    const startY = Math.round(state.py - 18);
    const targetY = Math.round(bossY - 22);
    if (previewPeak) {{
      activeVfx.length = 0; activeProjs.length = 0;
      activeProjs.push({{ id: sk.vfxId, x: Math.round((startX + hitX) * 0.52), y: Math.round((startY + targetY) * 0.5), tx: hitX, ty: targetY, flipX: facingLeft, frame: 2, acc: 0, speed: meta.speed || 200 }});
      activeVfx.push({{ id: sk.vfxId, x: hitX, y: targetY, frame: (meta.impactStart || 8) + 2, acc: 0, impactDone: true }});
    }} else {{
      activeProjs.push({{ id: sk.vfxId, x: startX, y: startY, tx: hitX, ty: targetY, flipX: facingLeft, frame: 0, acc: 0, speed: meta.speed || 200 }});
    }}
    return;
  }}

  if (sk.vfxMode === "ranged_summon" && sk.vfxId && DATA.vfx[sk.vfxId]) {{
    const meta = DATA.vfx[sk.vfxId];
    if (previewPeak) {{
      activeVfx.length = 0; activeProjs.length = 0;
      state.bossFlashT = 0.12; state.bossShakeT = 0.14;
      activeVfx.push({{ id: sk.vfxId, x: hitX, y: hitY, frame: meta.impactTriggerFrame || 4, acc: 0, impactDone: true }});
    }} else {{
      activeVfx.push({{ id: sk.vfxId, x: hitX, y: hitY, frame: 0, acc: 0, impactDone: false }});
    }}
    return;
  }}

  state.bossFlashT = 0.10;
  state.bossShakeT = 0.14;
  if (sk.vfxId && DATA.vfx[sk.vfxId]) {{
    const meta = DATA.vfx[sk.vfxId];
    const baseF = meta.startFrame || 0;
    if (previewPeak) {{ activeVfx.length = 0; activeProjs.length = 0; }}
    activeVfx.push({{ id: sk.vfxId, x: hitX, y: hitY, frame: previewPeak ? Math.min(meta.frames - 1, baseF + 4) : baseF, acc: 0, impactDone: true }});
  }}
}}

function clampByte(v) {{
  const n = parseInt(v, 10);
  return Number.isFinite(n) ? Math.max(0, Math.min(255, n)) : 0;
}}
function rgbToHex(rgb) {{
  return "#" + rgb.map((c) => clampByte(c).toString(16).padStart(2, "0")).join("");
}}
function hexToRgb(hex) {{
  const m = /^#?([0-9a-f]{{6}})$/i.exec(String(hex || "").trim());
  if (!m) return [255, 255, 255];
  const n = parseInt(m[1], 16);
  return [(n >> 16) & 255, (n >> 8) & 255, n & 255];
}}
function getBgCss() {{
  return "rgb(" + state.bgRgb[0] + "," + state.bgRgb[1] + "," + state.bgRgb[2] + ")";
}}
function isBgLight() {{
  return (0.299 * state.bgRgb[0] + 0.587 * state.bgRgb[1] + 0.114 * state.bgRgb[2]) >= 145;
}}
function saveBgPrefs() {{
  try {{ localStorage.setItem("astella_viewer_bg", JSON.stringify({{ bgMode: state.bgMode, bgRgb: state.bgRgb }})); }} catch (_) {{}}
}}
function loadBgPrefs() {{
  try {{
    const raw = localStorage.getItem("astella_viewer_bg");
    if (!raw) return;
    const p = JSON.parse(raw);
    if (p && (p.bgMode === "dungeon" || p.bgMode === "rgb")) state.bgMode = p.bgMode;
    else if (p && p.bgMode === "white") state.bgMode = "rgb";
    if (p && Array.isArray(p.bgRgb) && p.bgRgb.length === 3) state.bgRgb = p.bgRgb.map(clampByte);
  }} catch (_) {{}}
}}
function syncBgControls() {{
  const pk = document.getElementById("bgColorPicker");
  const rEl = document.getElementById("bgR");
  const gEl = document.getElementById("bgG");
  const bEl = document.getElementById("bgB");
  if (pk) pk.value = rgbToHex(state.bgRgb);
  if (rEl && document.activeElement !== rEl) rEl.value = state.bgRgb[0];
  if (gEl && document.activeElement !== gEl) gEl.value = state.bgRgb[1];
  if (bEl && document.activeElement !== bEl) bEl.value = state.bgRgb[2];
  const aStage = document.getElementById("arenaStage");
  if (aStage) aStage.style.background = (state.bgMode === "rgb") ? getBgCss() : "#181622";
}}
function applyRgbColor(rgb, activate) {{
  state.bgRgb = rgb.map(clampByte);
  if (activate) state.bgMode = "rgb";
  saveBgPrefs();
  renderButtons();
}}

function drawStoneArena(ctx, w, h, z) {{
  if (state.bgMode === "rgb") {{
    ctx.fillStyle = getBgCss();
    ctx.fillRect(0, 0, w, h);
    return;
  }}
  const wallH = Math.floor(h * 0.30 / z) * z;
  ctx.fillStyle = "#1c1a26"; ctx.fillRect(0, 0, w, wallH);
  for (let px = 18 * z; px < w; px += 64 * z) {{
    ctx.fillStyle = "#252233"; ctx.fillRect(px, 0, 12 * z, wallH);
  }}
  ctx.fillStyle = "#3a3546"; ctx.fillRect(0, wallH - 2 * z, w, 2 * z);
  const ts = 16 * z;
  for (let gy = 0, y = wallH; y < h; gy++, y += ts) {{
    const xOff = (gy % 2) ? (ts / 2) : 0;
    for (let gx = -2, x = -xOff; x < w + ts * 2; gx++, x += ts) {{
      const v = ((Math.abs(gx) * 7 + gy * 13) % 7) - 3;
      ctx.fillStyle = "rgb(" + (46 + v) + "," + (43 + v) + "," + (54 + v) + ")";
      ctx.fillRect(x, y, ts, ts);
      ctx.fillStyle = "#1f1d28";
      ctx.fillRect(x, y + ts - z, ts, z);
      ctx.fillRect(x + ts - z, y, z, ts);
    }}
  }}
}}

function drawShadow(ctx, cx, gy, rx, ry) {{
  ctx.save();
  ctx.fillStyle = (state.bgMode === "rgb" && isBgLight()) ? "rgba(20,18,30,0.22)" : "rgba(10,8,16,0.46)";
  ctx.beginPath(); ctx.ellipse(cx, gy, rx, ry, 0, 0, Math.PI * 2); ctx.fill();
  ctx.restore();
}}

function update(dt) {{
  syncCanvasDPI();
  const arena = document.getElementById("arena");
  const z = getPhysZoom(state.zoom);
  const aw = arena.width / z;
  const ah = arena.height / z;
  const minY = ah * 0.34 + 14;
  const maxY = ah - 12;

  if (state.bossFlashT > 0) state.bossFlashT = Math.max(0, state.bossFlashT - dt);
  if (state.bossShakeT > 0) state.bossShakeT = Math.max(0, state.bossShakeT - dt);

  let vx = 0, vy = 0;
  if (state.mode === "wasd") {{
    if (keys["KeyW"] || keys["ArrowUp"]) vy -= 1;
    if (keys["KeyS"] || keys["ArrowDown"]) vy += 1;
    if (keys["KeyA"] || keys["ArrowLeft"]) vx -= 1;
    if (keys["KeyD"] || keys["ArrowRight"]) vx += 1;
    state.moving = !state.attacking && (vx !== 0 || vy !== 0);
    if (state.moving) {{
      const len = Math.hypot(vx, vy);
      vx /= len; vy /= len;
      const spd = 72;
      state.px = Math.max(24, Math.min(aw - 24, state.px + vx * spd * dt));
      state.py = Math.max(minY, Math.min(maxY, state.py + vy * spd * dt));
      if (vy < -0.1) state.dir = (vx < 0) ? 3 : 2;
      else state.dir = (vx < 0) ? 1 : 0;
    }}
  }} else if (state.mode === "patrol") {{
    state.attacking = false; state.moving = true;
    if (!state.paused) state.patrolT += dt * 1.05;
    const cx = aw * 0.35, cy = (minY + maxY) * 0.56;
    const rx = Math.min(68, aw * 0.20), ry = Math.min(24, (maxY - minY) * 0.32);
    const nx = cx + Math.cos(state.patrolT) * rx;
    const ny = cy + Math.sin(state.patrolT) * ry;
    vx = nx - state.px; vy = ny - state.py;
    state.px = nx; state.py = ny;
    if (vy < -0.05) state.dir = (vx < 0) ? 3 : 2;
    else state.dir = (vx < 0) ? 1 : 0;
  }} else if (state.mode === "combat") {{
    state.moving = false;
    const curSk = DATA.attacks[state.atkIdx] || getAttackBySlug(state.quadMode);
    const isRanged = curSk && (curSk.vfxMode === "projectile" || curSk.vfxMode === "ranged_summon" || curSk.vfxMode === "self_feet");
    state.px = Math.round(aw * (isRanged ? 0.31 : 0.45));
    state.py = Math.round(ah - 20);
  }} else {{
    state.attacking = false; state.moving = false;
    state.px = Math.round(aw * 0.36); state.py = Math.round(ah - 20);
  }}

  if (!state.paused) {{
    idleAcc += dt * state.idleFps;
    if (idleAcc >= 1) {{
      const prevI = state.idleFrame;
      state.idleFrame = (state.idleFrame + Math.floor(idleAcc)) % IDLE_N;
      if (state.idleFrame < prevI) state.idleCycles++;
      idleAcc %= 1;
    }}
    runAcc += dt * state.runFps;
    if (runAcc >= 1) {{
      const runN = DATA.runCount || 6;
      const prevR = state.runFrame;
      state.runFrame = (state.runFrame + Math.floor(runAcc)) % runN;
      if (state.runFrame < prevR) state.runCycles++;
      runAcc %= 1;
    }}

    if (state.attacking) {{
      const sk = DATA.attacks[state.atkIdx];
      if (state.atkFrame === sk.hitFrame && state.hitTriggeredFrame !== sk.hitFrame) {{
        state.hitTriggeredFrame = sk.hitFrame;
        spawnSkillVfx(sk, false);
      }}
      atkAcc += dt * state.atkFps;
      if (atkAcc >= 1) {{
        state.atkFrame += Math.floor(atkAcc);
        atkAcc %= 1;
        if (state.atkFrame >= sk.frameCount) {{
          if (state.comboLoopActive) {{
            state.comboPos++;
            if (state.comboPos < state.comboQueue.length) {{
              state.atkIdx = state.comboQueue[state.comboPos];
              state.atkFrame = 0; state.hitTriggeredFrame = -1;
              state.quadMode = DATA.attacks[state.atkIdx].slug;
              renderButtons();
            }} else if (state.loopSkill && state.mode === "combat") {{
              state.attacking = false; comboGapT = 0.65;
            }} else {{
              state.attacking = false; state.comboLoopActive = false;
            }}
          }} else if (state.loopSkill && state.mode === "combat") {{
            state.attacking = false; comboGapT = 0.50;
          }} else {{
            state.attacking = false;
          }}
        }}
      }}
    }} else if (state.mode === "combat" && state.loopSkill) {{
      comboGapT -= dt;
      if (comboGapT <= 0) {{
        if (state.comboLoopActive) {{ state.comboPos = 0; state.atkIdx = state.comboQueue[0]; }}
        state.attacking = true; state.atkFrame = 0; state.hitTriggeredFrame = -1;
        state.quadMode = DATA.attacks[state.atkIdx].slug;
        renderButtons();
      }}
    }}

    for (let i = activeProjs.length - 1; i >= 0; i--) {{
      const p = activeProjs[i];
      const meta = DATA.vfx[p.id];
      const flyF = meta.projFlyFrames || 8;
      p.acc += dt * meta.fps;
      if (p.acc >= 1) {{ p.frame = (p.frame + Math.floor(p.acc)) % flyF; p.acc %= 1; }}
      const dx = p.tx - p.x, dy = p.ty - p.y, d = Math.hypot(dx, dy);
      const step = p.speed * dt;
      if (d <= step + 4) {{
        state.bossFlashT = 0.12; state.bossShakeT = 0.15;
        activeVfx.push({{ id: p.id, x: p.tx, y: p.ty, frame: meta.impactStart || 8, acc: 0, impactDone: true }});
        activeProjs.splice(i, 1);
      }} else {{
        p.x += (dx / d) * step; p.y += (dy / d) * step;
      }}
    }}

    for (let i = activeVfx.length - 1; i >= 0; i--) {{
      const v = activeVfx[i];
      const meta = DATA.vfx[v.id];
      v.acc += dt * meta.fps;
      if (v.acc >= 1) {{ v.frame += Math.floor(v.acc); v.acc %= 1; }}
      if (!v.impactDone && meta.impactTriggerFrame && v.frame >= meta.impactTriggerFrame) {{
        v.impactDone = true; state.bossFlashT = 0.12; state.bossShakeT = 0.15;
      }}
      if (v.frame >= meta.frames) activeVfx.splice(i, 1);
    }}
  }}
}}

function render() {{
  const canvas = document.getElementById("arena");
  const ctx = canvas.getContext("2d");
  ctx.imageSmoothingEnabled = false;
  const z = getPhysZoom(state.zoom);
  drawStoneArena(ctx, canvas.width, canvas.height, z);

  const boss = DATA.bosses[state.bossIdx];
  const bImg = bossImgs[boss.id];
  const shakeX = state.bossShakeT > 0 ? ((Math.floor(state.bossShakeT * 60) % 2 === 0) ? 1 : -1) : 0;
  const bossX = Math.round((canvas.width / z) * 0.67) + shakeX;
  const bossY = Math.round((canvas.height / z) - 20);

  const drawBoss = () => {{
    if (!bImg) return;
    drawShadow(ctx, bossX * z, bossY * z, Math.floor(boss.w * z * 0.28), Math.floor(5 * z));
    ctx.save();
    ctx.translate((bossX + Math.floor(boss.w / 2)) * z, (bossY - boss.footY) * z);
    ctx.scale(-1, 1);
    if (state.bossFlashT > 0) ctx.filter = "brightness(1.45)";
    ctx.drawImage(bImg, 0, 0, boss.w, boss.h, 0, 0, boss.w * z, boss.h * z);
    ctx.restore();
  }};

  const drawHero = () => {{
    const hpx = Math.round(state.px), hpy = Math.round(state.py);
    const inspectedAtk = getAttackBySlug(state.quadMode);
    if (state.attacking || (state.paused && inspectedAtk)) {{
      const sk = state.attacking ? DATA.attacks[state.atkIdx] : inspectedAtk;
      const aim = atkImgs[sk.slug];
      if (!aim) return;
      const f = Math.min(sk.frameCount - 1, Math.max(0, state.atkFrame));
      const shadowScale = (sk.airFrames && sk.airFrames.includes(f)) ? 0.65 : 1.0;
      drawShadow(ctx, hpx * z, hpy * z, Math.floor(11 * z * shadowScale), Math.floor(3.5 * z * shadowScale));
      ctx.drawImage(aim, f * 96, state.dir * 96, 96, 96, (hpx - 48) * z, (hpy - 76) * z, 96 * z, 96 * z);
    }} else if (state.moving) {{
      if (!runImg) return;
      const runAir = DATA.runAirFrames || [2, 5];
      const airShrink = runAir.includes(state.runFrame) ? 0.76 : 1.0;
      drawShadow(ctx, hpx * z, hpy * z, Math.floor(10 * z * airShrink), Math.floor(3.5 * z * airShrink));
      ctx.drawImage(runImg, getRunSlot(state.dir) * 64, state.dir * 64, 64, 64, (hpx - 32) * z, (hpy - 60) * z, 64 * z, 64 * z);
    }} else {{
      if (!idleImg) return;
      const slot = getIdleSlot(state.dir);
      drawShadow(ctx, hpx * z, hpy * z, Math.floor(10 * z), Math.floor(3.5 * z));
      ctx.drawImage(idleImg, slot * 64, state.dir * 64, 64, 64, (hpx - 32) * z, (hpy - 60) * z, 64 * z, 64 * z);
    }}
  }};

  if (state.py < bossY) {{ drawHero(); drawBoss(); }}
  else {{ drawBoss(); drawHero(); }}

  for (const p of activeProjs) {{
    const meta = DATA.vfx[p.id], vim = vfxImgs[p.id];
    if (!vim) continue;
    const px = Math.round(p.x), py = Math.round(p.y);
    ctx.save();
    if (p.flipX) {{
      ctx.translate(px * z, py * z); ctx.scale(-1, 1);
      ctx.drawImage(vim, p.frame * meta.size, 0, meta.size, meta.size, -meta.pivotX * z, -meta.pivotY * z, meta.size * z, meta.size * z);
    }} else {{
      ctx.drawImage(vim, p.frame * meta.size, 0, meta.size, meta.size, (px - meta.pivotX) * z, (py - meta.pivotY) * z, meta.size * z, meta.size * z);
    }}
    ctx.restore();
  }}

  for (const v of activeVfx) {{
    const meta = DATA.vfx[v.id], vim = vfxImgs[v.id];
    if (!vim) continue;
    ctx.drawImage(vim, v.frame * meta.size, 0, meta.size, meta.size, (v.x - meta.pivotX) * z, (v.y - meta.pivotY) * z, meta.size * z, meta.size * z);
  }}

  const hudPad = Math.round(10 * curDpr), hudW = Math.round(620 * curDpr), hudH = Math.round(26 * curDpr);
  ctx.fillStyle = "rgba(18,16,24,0.82)"; ctx.fillRect(hudPad, hudPad, hudW, hudH);
  const inspectedAtk = getAttackBySlug(state.quadMode);
  let fTxt = "", colTxt = "#e6be58";
  if (state.attacking || (state.paused && inspectedAtk)) {{
    const sk = state.attacking ? DATA.attacks[state.atkIdx] : inspectedAtk;
    const f = Math.min(sk.frameCount - 1, state.atkFrame);
    fTxt = "[" + sk.key + "] " + sk.ko + " · " + sk.phases[f];
    colTxt = "#7ae6ff";
  }} else if (state.moving) {{
    fTxt = "달리기 " + (DATA.runCount || 6) + "F · " + DATA.runPhases[state.runFrame]; colTxt = "#7be0c0";
  }} else {{
    fTxt = "대기 " + IDLE_N + "F · " + (IDLE_SLOT_LABELS[getIdleSlot(state.dir)] || DATA.idlePhases[state.idleFrame]);
  }}
  ctx.fillStyle = colTxt;
  ctx.font = Math.round(12 * curDpr) + "px 'Malgun Gothic', sans-serif";
  ctx.fillText(DATA.charKo + " (" + DATA.charRole + " · " + (DATA.heroHeightPx || 37) + "px) · " + fTxt + "  |  " + boss.label + "  [" + state.zoom + "x]", Math.round(18 * curDpr), Math.round(27 * curDpr));

  const rgbBgActive = (state.bgMode === "rgb");
  const rgbBgCss = getBgCss();
  const rgbLight = isBgLight();

  const qc = document.getElementById("quadView");
  const qctx = qc.getContext("2d");
  qctx.imageSmoothingEnabled = false;
  qctx.fillStyle = "#1d1b28"; qctx.fillRect(0, 0, qc.width, qc.height);
  const dLabels = ["FR 정면-우 →", "← FL 정면-좌", "BR 후면-우 ↗", "↖ BL 후면-좌"];
  const cw = qc.width / 4;
  const qAtk = getAttackBySlug(state.quadMode);
  const qz = getPhysZoom(3);
  const groundY = Math.round(196 * curDpr);
  const pad = Math.round(6 * curDpr);
  for (let d = 0; d < 4; d++) {{
    const ox = Math.round(d * cw), cardW = Math.round(cw) - pad * 2;
    qctx.fillStyle = rgbBgActive ? rgbBgCss : ((d === state.dir) ? "#2e2a40" : "#232030");
    qctx.fillRect(ox + pad, pad, cardW, qc.height - pad * 2);
    qctx.strokeStyle = (d === state.dir) ? "#e6be58" : (rgbBgActive ? (rgbLight ? "rgba(24,22,34,0.35)" : "rgba(255,255,255,0.28)") : "#3b3650");
    qctx.lineWidth = Math.max(1, Math.round(((d === state.dir && rgbBgActive) ? 2 : 1) * curDpr));
    qctx.strokeRect(ox + pad + 0.5, pad + 0.5, cardW - 1, qc.height - pad * 2 - 1);
    qctx.strokeStyle = rgbBgActive ? (rgbLight ? "rgba(24,22,34,0.25)" : "rgba(255,255,255,0.25)") : "#524a6a";
    qctx.beginPath(); qctx.moveTo(ox + Math.round(22 * curDpr), groundY); qctx.lineTo(ox + Math.round(cw) - Math.round(22 * curDpr), groundY); qctx.stroke();

    qctx.save(); qctx.beginPath();
    qctx.rect(ox + pad + 1, pad + 1, cardW - 2, qc.height - pad * 2 - 2); qctx.clip();
    if (qAtk && atkImgs[qAtk.slug]) {{
      const sprSz = 96 * qz, dx = Math.round(ox + (cw - sprSz) / 2), dy = groundY - 76 * qz;
      const f = Math.min(qAtk.frameCount - 1, state.atkFrame);
      qctx.drawImage(atkImgs[qAtk.slug], f * 96, d * 96, 96, 96, dx, dy, sprSz, sprSz);
    }} else if (state.quadMode === "idle" && idleImg) {{
      const sprSz = 64 * qz, dx = Math.round(ox + (cw - sprSz) / 2), dy = groundY - 60 * qz;
      qctx.drawImage(idleImg, getIdleSlot(d) * 64, d * 64, 64, 64, dx, dy, sprSz, sprSz);
    }} else if (runImg) {{
      const sprSz = 64 * qz, dx = Math.round(ox + (cw - sprSz) / 2), dy = groundY - 60 * qz;
      qctx.drawImage(runImg, getRunSlot(d) * 64, d * 64, 64, 64, dx, dy, sprSz, sprSz);
    }}
    qctx.restore();
    qctx.fillStyle = rgbBgActive ? (rgbLight ? "#181622" : "#f2eefc") : "#d8d2ea";
    qctx.font = Math.round(12 * curDpr) + "px 'Malgun Gothic', sans-serif";
    qctx.fillText(dLabels[d], ox + Math.round(14 * curDpr), Math.round(24 * curDpr));
  }}

  const sc = document.getElementById("frameStrip");
  const sctx = sc.getContext("2d");
  sctx.imageSmoothingEnabled = false;
  sctx.fillStyle = "#1d1b28"; sctx.fillRect(0, 0, sc.width, sc.height);
  const runN = DATA.runCount || 6;
  const totalSlots = qAtk ? qAtk.frameCount : (state.quadMode === "idle" ? ((state.dir < 2) ? (IDLE_N + 2) : IDLE_N) : runN);
  const activeSlot = qAtk ? Math.min(qAtk.frameCount - 1, state.atkFrame) : (state.quadMode === "idle" ? getIdleSlot(state.dir) : (state.runFrame % runN));
  const cellW = sc.width / totalSlots;
  const sz = getPhysZoom(qAtk ? (totalSlots >= 11 ? 1.25 : 1.5) : (totalSlots >= 12 ? 1.35 : 2));
  const sGround = Math.round(128 * curDpr), sPad = Math.round(3 * curDpr);
  for (let i = 0; i < totalSlots; i++) {{
    const cx0 = Math.round(i * cellW), cw0 = Math.round(cellW) - sPad * 2;
    const isSel = (i === activeSlot), isHit = qAtk && (i === qAtk.hitFrame), isBlink = (state.quadMode === "idle") && i >= IDLE_N;
    sctx.fillStyle = rgbBgActive ? rgbBgCss : (isSel ? "#342f4a" : (isHit ? "#2c2440" : (isBlink ? "#1c2d2c" : "#242132")));
    sctx.fillRect(cx0 + sPad, sPad, cw0, sc.height - sPad * 2);
    sctx.strokeStyle = isSel ? "#e6be58" : (isHit ? (rgbBgActive && rgbLight ? "#1d4ed8" : "#7ae6ff") : (isBlink ? "#4d8a7e" : (rgbBgActive ? (rgbLight ? "rgba(24,22,34,0.30)" : "rgba(255,255,255,0.28)") : "#3a354e")));
    sctx.lineWidth = Math.max(1, Math.round((isSel ? 2 : 1) * curDpr));
    sctx.strokeRect(cx0 + sPad + 0.5, sPad + 0.5, cw0 - 1, sc.height - sPad * 2 - 1);

    sctx.save(); sctx.beginPath();
    sctx.rect(cx0 + sPad + 1, sPad + 1, cw0 - 2, sc.height - sPad * 2 - 2); sctx.clip();
    if (qAtk && atkImgs[qAtk.slug]) {{
      const sSpr = 96 * sz, dx = Math.round(cx0 + (cellW - sSpr) / 2), dy = sGround - 76 * sz;
      sctx.drawImage(atkImgs[qAtk.slug], i * 96, state.dir * 96, 96, 96, dx, dy, sSpr, sSpr);
    }} else if (state.quadMode === "idle" && idleImg) {{
      const sSpr = 64 * sz, dx = Math.round(cx0 + (cellW - sSpr) / 2), dy = sGround - 60 * sz;
      sctx.drawImage(idleImg, i * 64, state.dir * 64, 64, 64, dx, dy, sSpr, sSpr);
    }} else if (runImg) {{
      const sSpr = 64 * sz, dx = Math.round(cx0 + (cellW - sSpr) / 2), dy = sGround - 60 * sz;
      sctx.drawImage(runImg, i * 64, state.dir * 64, 64, 64, dx, dy, sSpr, sSpr);
    }}
    sctx.restore();
    sctx.fillStyle = rgbBgActive
      ? (rgbLight ? (isSel ? "#9a5b00" : (isHit ? "#1d4ed8" : "#181622")) : (isSel ? "#ffe082" : (isHit ? "#7ae6ff" : "#f2eefc")))
      : (isSel ? "#e6be58" : (isHit ? "#7ae6ff" : (isBlink ? "#9ae0d2" : "#bfb8d4")));
    sctx.font = Math.round(10 * curDpr) + "px 'Malgun Gothic', sans-serif";
    const lbl = qAtk ? ("F" + i + (isHit ? "★" : "")) : (state.quadMode === "idle" ? (i < IDLE_N ? ("F" + i) : (i === IDLE_N ? "Half" : "Shut")) : ("F" + i));
    sctx.fillText(lbl, cx0 + Math.round(7 * curDpr), Math.round(17 * curDpr));
  }}

  const curLbl = qAtk ? ("[" + qAtk.key + "] " + qAtk.phases[activeSlot] + " (" + (activeSlot + 1) + "/" + totalSlots + ")")
    : (state.quadMode === "idle" ? (IDLE_SLOT_LABELS[activeSlot] + " (" + (activeSlot + 1) + "/" + totalSlots + ")") : (DATA.runPhases[activeSlot] + " (" + (activeSlot + 1) + "/" + runN + ")"));
  const lblEl = document.getElementById("curFrameLabel");
  if (lblEl && lblEl.textContent !== curLbl) lblEl.textContent = curLbl;
  document.querySelectorAll("#framePillBtns .btn").forEach((p, idx) => p.classList.toggle("active", idx === activeSlot));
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
  const lb = document.getElementById("loopSkillBtn");
  lb.classList.toggle("active", state.loopSkill); lb.textContent = state.loopSkill ? "스킬 반복 ON" : "스킬 반복 OFF";
}}

function selectInspectFrame(slot) {{
  state.paused = true;
  const qAtk = getAttackBySlug(state.quadMode);
  if (qAtk) {{
    const s = ((slot % qAtk.frameCount) + qAtk.frameCount) % qAtk.frameCount;
    state.atkIdx = DATA.attacks.indexOf(qAtk); state.atkFrame = s; state.attacking = true;
    if (s === qAtk.hitFrame) spawnSkillVfx(qAtk, true);
    else {{ activeVfx.length = 0; activeProjs.length = 0; }}
  }} else if (state.quadMode === "idle") {{
    const maxS = (state.dir < 2) ? (IDLE_N + 2) : IDLE_N;
    const s = ((slot % maxS) + maxS) % maxS;
    state.forcedIdleSlot = s; if (s < IDLE_N) state.idleFrame = s; state.attacking = false;
  }} else {{
    const runN = DATA.runCount || 6;
    state.runFrame = ((slot % runN) + runN) % runN; state.attacking = false;
  }}
  syncPauseUI();
}}

function stepInspectFrame(delta) {{
  const qAtk = getAttackBySlug(state.quadMode);
  if (qAtk) selectInspectFrame(state.atkFrame + delta);
  else if (state.quadMode === "idle") selectInspectFrame(getIdleSlot(state.dir) + delta);
  else selectInspectFrame(state.runFrame + delta);
}}

function renderFramePills() {{
  const box = document.getElementById("framePillBtns");
  if (!box) return;
  box.innerHTML = "";
  const qAtk = getAttackBySlug(state.quadMode);
  const labels = qAtk ? qAtk.phases : (state.quadMode === "idle" ? IDLE_SLOT_LABELS.slice(0, state.dir < 2 ? (IDLE_N + 2) : IDLE_N) : DATA.runPhases);
  labels.forEach((lbl, idx) => {{
    const b = document.createElement("button"); b.className = "btn"; b.textContent = lbl;
    b.onclick = () => selectInspectFrame(idx); box.appendChild(b);
  }});
}}

function renderButtons() {{
  const sb = document.getElementById("skillActionBtns"); sb.innerHTML = "";
  if (DATA.attacks.length > 0) {{
    const cb = document.createElement("button");
    cb.className = "btn skill" + (state.comboLoopActive && state.attacking ? " active" : "");
    cb.textContent = "전체 " + DATA.attacks.length + "스킬 연쇄";
    cb.onclick = () => triggerSkill(0, true);
    sb.appendChild(cb);
    DATA.attacks.forEach((sk, idx) => {{
      const b = document.createElement("button");
      b.className = "btn skill" + (!state.comboLoopActive && state.attacking && state.atkIdx === idx ? " active" : "");
      b.textContent = "[" + sk.key + "] " + sk.ko;
      b.onclick = () => triggerSkill(idx, false);
      sb.appendChild(b);
    }});
  }}

  const mb = document.getElementById("modeBtns"); mb.innerHTML = "";
  const modeList = DATA.attacks.length > 0
    ? [["combat", "보스 전투 시연"], ["wasd", "WASD 직접조작"], ["idle", "대기 " + IDLE_N + "F"], ["patrol", "자동 순찰"]]
    : [["idle", "대기 " + IDLE_N + "F"], ["patrol", "자동 순찰"], ["wasd", "WASD 직접조작"]];
  modeList.forEach(([k, lbl]) => {{
    const b = document.createElement("button"); b.className = "btn" + (state.mode === k ? " active" : ""); b.textContent = lbl;
    b.onclick = () => {{ state.mode = k; if (k === "idle") {{ state.attacking = false; state.quadMode = "idle"; }} if (k === "patrol") {{ state.attacking = false; state.quadMode = "run"; }} renderButtons(); }};
    mb.appendChild(b);
  }});

  const db = document.getElementById("dirBtns"); db.innerHTML = "";
  ["FR→", "←FL", "BR↗", "↖BL"].forEach((lbl, i) => {{
    const b = document.createElement("button"); b.className = "btn" + (state.dir === i ? " active" : ""); b.textContent = lbl;
    b.onclick = () => {{ state.dir = i; renderButtons(); }}; db.appendChild(b);
  }});

  const bb = document.getElementById("bossBtns"); bb.innerHTML = "";
  DATA.bosses.forEach((bo, i) => {{
    const b = document.createElement("button"); b.className = "btn" + (state.bossIdx === i ? " active" : "");
    b.textContent = bo.label.split(" · ")[1] || bo.label;
    b.onclick = () => {{ state.bossIdx = i; renderButtons(); }}; bb.appendChild(b);
  }});

  const zb = document.getElementById("zoomBtns"); zb.innerHTML = "";
  [2, 3, 4].forEach((z) => {{
    const b = document.createElement("button"); b.className = "btn" + (state.zoom === z ? " active" : ""); b.textContent = z + "x";
    b.onclick = () => {{ state.zoom = z; renderButtons(); }}; zb.appendChild(b);
  }});

  const bgb = document.getElementById("bgBtns");
  if (bgb) {{
    bgb.innerHTML = "";
    [["dungeon", "던전 배경"], ["rgb", "RGB 배경"]].forEach(([k, lbl]) => {{
      const b = document.createElement("button"); b.className = "btn" + (state.bgMode === k ? " active" : ""); b.textContent = lbl;
      b.onclick = () => {{ state.bgMode = k; saveBgPrefs(); renderButtons(); }}; bgb.appendChild(b);
    }});
  }}
  syncBgControls();

  const qb = document.getElementById("quadModeBtns"); qb.innerHTML = "";
  [["idle", "대기 " + IDLE_N + "F"], ["run", "달리기 " + (DATA.runCount || 6) + "F"], ...DATA.attacks.map((sk) => [sk.slug, "[" + sk.key + "] " + sk.ko])].forEach(([k, lbl]) => {{
    const b = document.createElement("button"); b.className = "btn" + (state.quadMode === k ? " active" : ""); b.textContent = lbl;
    b.onclick = () => {{
      state.quadMode = k; state.forcedIdleSlot = null;
      const aIdx = DATA.attacks.findIndex((a) => a.slug === k);
      if (aIdx >= 0) {{ state.atkIdx = aIdx; state.atkFrame = 0; state.attacking = true; state.comboLoopActive = false; }}
      else state.attacking = false;
      renderButtons();
    }};
    qb.appendChild(b);
  }});
  renderFramePills();
}}

window.addEventListener("keydown", (e) => {{
  if (e.target && (e.target.tagName === "INPUT" || e.target.tagName === "TEXTAREA")) return;
  if (["KeyW","KeyA","KeyS","KeyD","ArrowUp","ArrowDown","ArrowLeft","ArrowRight"].includes(e.code)) {{
    keys[e.code] = true; state.forcedIdleSlot = null;
    if (state.paused) {{ state.paused = false; syncPauseUI(); }}
    if (state.mode !== "wasd") {{ state.mode = "wasd"; renderButtons(); }}
    e.preventDefault();
  }} else if (["Digit1","Digit2","Digit3","Digit4"].includes(e.code)) {{
    const kNum = e.code.slice(-1);
    const grp = DATA.attacks.map((a, i) => [a, i]).filter(([a]) => String(a.key).startsWith(kNum)).map(([, i]) => i);
    if (grp.length > 0) {{
      const curPos = state.attacking ? grp.indexOf(state.atkIdx) : -1;
      const nextIdx = (curPos >= 0) ? grp[(curPos + 1) % grp.length] : grp[0];
      triggerSkill(nextIdx, false);
    }}
  }} else if (e.code === "BracketLeft" || e.code === "Comma") {{ stepInspectFrame(-1); e.preventDefault(); }}
  else if (e.code === "BracketRight" || e.code === "Period") {{ stepInspectFrame(1); e.preventDefault(); }}
  else if (e.code === "Space") {{ state.paused = !state.paused; if (!state.paused) state.forcedIdleSlot = null; syncPauseUI(); e.preventDefault(); }}
}});
window.addEventListener("keyup", (e) => {{ keys[e.code] = false; }});

document.getElementById("atkFpsSlider").oninput = (e) => {{ state.atkFps = Number(e.target.value); document.getElementById("atkFpsVal").textContent = state.atkFps; }};
document.getElementById("idleFpsSlider").oninput = (e) => {{ state.idleFps = Number(e.target.value); document.getElementById("idleFpsVal").textContent = state.idleFps; }};
document.getElementById("runFpsSlider").oninput = (e) => {{ state.runFps = Number(e.target.value); document.getElementById("runFpsVal").textContent = state.runFps; }};
document.getElementById("blinkBtn").onclick = (e) => {{ state.blink = !state.blink; e.target.classList.toggle("active", state.blink); e.target.textContent = state.blink ? "눈깜빡임 ON" : "눈깜빡임 OFF"; }};
document.getElementById("loopSkillBtn").onclick = () => {{ state.loopSkill = !state.loopSkill; syncPauseUI(); }};
document.getElementById("pauseBtn").onclick = () => {{ state.paused = !state.paused; if (!state.paused) state.forcedIdleSlot = null; syncPauseUI(); }};
document.getElementById("prevFrameBtn").onclick = () => stepInspectFrame(-1);
document.getElementById("nextFrameBtn").onclick = () => stepInspectFrame(1);
document.getElementById("resumeFrameBtn").onclick = () => {{ state.paused = !state.paused; if (!state.paused) state.forcedIdleSlot = null; syncPauseUI(); }};
document.getElementById("frameStrip").onclick = (e) => {{
  const rect = e.target.getBoundingClientRect();
  const relX = Math.max(0, Math.min(0.9999, (e.clientX - rect.left) / rect.width));
  const qAtk = getAttackBySlug(state.quadMode);
  const totalSlots = qAtk ? qAtk.frameCount : (state.quadMode === "idle" ? ((state.dir < 2) ? (IDLE_N + 2) : IDLE_N) : (DATA.runCount || 6));
  selectInspectFrame(Math.floor(relX * totalSlots));
}};

const BG_PRESETS = [
  [[255, 255, 255], "흰색 (255,255,255)"],
  [[0, 255, 0], "크로마 그린 (0,255,0)"],
  [[255, 0, 255], "마젠타 (255,0,255)"],
  [[0, 216, 255], "시안 (0,216,255)"],
  [[128, 128, 128], "중회색 (128,128,128)"],
  [[0, 0, 0], "검정 (0,0,0)"],
];
(function initRgbControls() {{
  const pk = document.getElementById("bgColorPicker");
  const rEl = document.getElementById("bgR");
  const gEl = document.getElementById("bgG");
  const bEl = document.getElementById("bgB");
  if (pk) pk.oninput = (e) => applyRgbColor(hexToRgb(e.target.value), true);
  const onNum = () => applyRgbColor([rEl.value, gEl.value, bEl.value], true);
  if (rEl) rEl.oninput = onNum;
  if (gEl) gEl.oninput = onNum;
  if (bEl) bEl.oninput = onNum;
  const pre = document.getElementById("rgbPresets");
  if (pre) {{
    BG_PRESETS.forEach(([rgb, title]) => {{
      const s = document.createElement("button");
      s.type = "button"; s.className = "swatch"; s.title = title;
      s.style.background = "rgb(" + rgb.join(",") + ")";
      s.onclick = () => applyRgbColor(rgb, true);
      pre.appendChild(s);
    }});
  }}
}})();

async function boot() {{
  loadBgPrefs();
  syncCanvasDPI();
  runImg = await loadImg(DATA.runSheet);
  idleImg = await loadImg(DATA.idleSheet);
  await Promise.all(DATA.attacks.map(async (sk) => {{ atkImgs[sk.slug] = await loadImg(sk.sheet); }}));
  await Promise.all(Object.keys(DATA.vfx).map(async (k) => {{ vfxImgs[k] = await loadImg(DATA.vfx[k].sheet); }}));
  await Promise.all(DATA.bosses.map(async (b) => {{ bossImgs[b.id] = await loadImg(b.src); }}));
  renderButtons(); syncPauseUI(); requestAnimationFrame(loop);
}}
boot();
</script>
</body>
</html>
"""
    with open(html_path, "w", encoding="utf-8") as f:
        f.write(html)
    kb = os.path.getsize(html_path) / 1024.0

    # Validate JS syntax via node --check
    m = re.search(r"<script>(.*)</script>", html, re.S)
    assert m, "No script tag found"
    tmp_js = os.path.join(tempfile.gettempdir(), f"{tag}_sandbox_check.js")
    with open(tmp_js, "w", encoding="utf-8") as f:
        f.write(m.group(1))
    res = subprocess.run(["node", "--check", tmp_js], capture_output=True, text=True)
    assert res.returncode == 0, f"node --check failed for {tag}: {res.stderr}"
    assert kb < 650.0, f"HTML budget exceeded ({kb:.1f} KB >= 650 KB) for {tag}"
    print(f"  [SANDBOX OK] {html_path} ({kb:.1f} KB, node --check 0)")
    return html_path, kb


def save_character_full_package(char_cfg, base_fr_arr, base_br_arr, run_fr, run_br, skills_results, vfx_specs, idle_override=None):
    """Persist Idle 8F+Blink, Run (6F or 12F), Attacks 4-Dir sheets & frames, Manifest, Preview PNG, and Sandbox HTML."""
    cdir = os.path.join(PARTY8_DIR, char_cfg["slug"])
    anim_dir = os.path.join(cdir, "Animations")
    idle_dir = os.path.join(anim_dir, "Idle")
    run_dir  = os.path.join(anim_dir, "Run")
    atk_dir  = os.path.join(anim_dir, "Attacks")
    os.makedirs(idle_dir, exist_ok=True)
    os.makedirs(run_dir, exist_ok=True)
    os.makedirs(atk_dir, exist_ok=True)

    # 1. Idle (dynamic 8F or 12F) + 2F Blink
    if idle_override is not None:
        idle_by_dir, (bh, bc) = idle_override
    else:
        idle_by_dir, (bh, bc) = build_living_idle_8f(
            base_fr_arr, base_br_arr, char_cfg["eye_top"], char_cfg["eye_bot"], char_cfg["hair_bang"]
        )
    n_idle = len(idle_by_dir["front_right"])
    idle_sheet = Image.new("RGBA", (IDLE_CANVAS * n_idle, IDLE_CANVAS * 4), (0, 0, 0, 0))
    for ri, d in enumerate(DIRS):
        strip = make_strip(idle_by_dir[d])
        strip.save(os.path.join(idle_dir, f"{char_cfg['slug']}_idle_{d}_{n_idle}f.png"), "PNG")
        idle_sheet.paste(strip, (0, ri * IDLE_CANVAS))
    idle_sheet.save(os.path.join(idle_dir, f"{char_cfg['slug']}_idle_4dir_{n_idle}f_sheet.png"), "PNG")
    make_strip([bh, bc]).save(os.path.join(idle_dir, f"{char_cfg['slug']}_idle_front_right_blink_2f.png"), "PNG")

    # 2. Run (dynamic frame count: 6F standard or 12F boss-grade smooth!)
    n_run = len(run_fr)
    run_by_dir = {
        "front_right": run_fr,
        "front_left":  [ImageOps.mirror(im) for im in run_fr],
        "back_right":  run_br,
        "back_left":   [ImageOps.mirror(im) for im in run_br],
    }
    run_sheet = Image.new("RGBA", (IDLE_CANVAS * n_run, IDLE_CANVAS * 4), (0, 0, 0, 0))
    for ri, d in enumerate(DIRS):
        strip = make_strip(run_by_dir[d])
        strip.save(os.path.join(run_dir, f"{char_cfg['slug']}_run_{d}_{n_run}f.png"), "PNG")
        run_sheet.paste(strip, (0, ri * IDLE_CANVAS))
    run_sheet.save(os.path.join(run_dir, f"{char_cfg['slug']}_run_4dir_{n_run}f_sheet.png"), "PNG")
    # 2b. Moving/Run Blink frames (natural 3-step Half->Shut->Half for 12F, 2-step Half->Shut for 6F!)
    if n_run >= 10:
        rb0_h, _ = build_blink_2f(np.array(run_fr[6].convert("RGBA")), char_cfg["eye_top"], char_cfg["eye_bot"], char_cfg["hair_bang"])
        _, rb1_s = build_blink_2f(np.array(run_fr[7].convert("RGBA")), char_cfg["eye_top"], char_cfg["eye_bot"], char_cfg["hair_bang"])
        rb2_h, _ = build_blink_2f(np.array(run_fr[8].convert("RGBA")), char_cfg["eye_top"], char_cfg["eye_bot"], char_cfg["hair_bang"])
        make_strip([rb0_h, rb1_s, rb2_h]).save(os.path.join(run_dir, f"{char_cfg['slug']}_run_front_right_blink_3f.png"), "PNG")
    elif n_run >= 6:
        rb0_h, _ = build_blink_2f(np.array(run_fr[4].convert("RGBA")), char_cfg["eye_top"], char_cfg["eye_bot"], char_cfg["hair_bang"])
        _, rb1_s = build_blink_2f(np.array(run_fr[5].convert("RGBA")), char_cfg["eye_top"], char_cfg["eye_bot"], char_cfg["hair_bang"])
        make_strip([rb0_h, rb1_s]).save(os.path.join(run_dir, f"{char_cfg['slug']}_run_front_right_blink_2f.png"), "PNG")

    # 3. 4 Core Skills (4-Dir)
    manifest_skills = []
    for res in skills_results:
        sk = res["skill"]
        s_slug = sk["slug"]
        sdir = os.path.join(atk_dir, s_slug)
        os.makedirs(sdir, exist_ok=True)
        fr_vfx = res["fr_vfx"]; br_vfx = res["br_vfx"]
        fr_body = res["fr_body"]; br_body = res["br_body"]
        n_f = len(fr_vfx)

        by_dir_v = {
            "front_right": fr_vfx,
            "front_left":  [ImageOps.mirror(im) for im in fr_vfx],
            "back_right":  br_vfx,
            "back_left":   [ImageOps.mirror(im) for im in br_vfx],
        }
        by_dir_b = {
            "front_right": fr_body,
            "front_left":  [ImageOps.mirror(im) for im in fr_body],
            "back_right":  br_body,
            "back_left":   [ImageOps.mirror(im) for im in br_body],
        }
        sh_v = Image.new("RGBA", (ATK_CANVAS * n_f, ATK_CANVAS * 4), (0, 0, 0, 0))
        sh_b = Image.new("RGBA", (ATK_CANVAS * n_f, ATK_CANVAS * 4), (0, 0, 0, 0))
        for ri, d in enumerate(DIRS):
            sv = make_strip(by_dir_v[d]); sb = make_strip(by_dir_b[d])
            sv.save(os.path.join(sdir, f"{s_slug}_{d}.png"), "PNG")
            sh_v.paste(sv, (0, ri * ATK_CANVAS)); sh_b.paste(sb, (0, ri * ATK_CANVAS))
            fdir = os.path.join(sdir, d); os.makedirs(fdir, exist_ok=True)
            for fi, im in enumerate(by_dir_v[d]):
                im.save(os.path.join(fdir, f"{s_slug}_{d}_f{fi:02d}.png"), "PNG")
        sh_v.save(os.path.join(sdir, f"{s_slug}_4dir_sheet.png"), "PNG")
        sh_b.save(os.path.join(sdir, f"{s_slug}_body_4dir_sheet.png"), "PNG")

        manifest_skills.append({
            "slug": s_slug, "key": sk["key"], "ko": sk["ko"], "en": sk["en"],
            "frameCount": n_f, "fps": sk["fps"], "hitFrame": sk["hit_frame"],
            "vfxId": sk.get("vfx_id"), "vfxMode": sk.get("vfx_mode", "target_hitbox"),
            "airFrames": sk.get("air_frames", []), "phases": sk["phases"],
            "frameSize": [ATK_CANVAS, ATK_CANVAS], "footPivotPx": [ATK_CENTER_X, ATK_FOOT_Y],
            "sheet4Dir": f"{s_slug}/{s_slug}_4dir_sheet.png",
            "sheetBody4Dir": f"{s_slug}/{s_slug}_body_4dir_sheet.png",
        })

    with open(os.path.join(atk_dir, "attacks_manifest.json"), "w", encoding="utf-8") as f:
        json.dump({
            "character": char_cfg["slug"], "ko": char_cfg["ko"], "role": char_cfg["role"],
            "heroHeightPx": char_cfg.get("height_px", 37),
            "idleFrameCount": n_idle,
            "idleFps": float(char_cfg.get("idle_fps", 9.5 if n_idle >= 12 else 6.5)),
            "runFrameCount": n_run,
            "runFps": int(char_cfg.get("run_fps", 14 if n_run >= 10 else 11)),
            "directions": DIRS, "skills": manifest_skills,
        }, f, ensure_ascii=False, indent=2)

    if len(skills_results) > 0:
        prev_path = build_skills_preview_png(
            char_cfg["ko"], char_cfg["role"], skills_results,
            os.path.join(anim_dir, f"Preview-{char_cfg['slug']}-Core4Skills.png"),
        )
    else:
        prev_path = build_basic_motions_preview_png(
            char_cfg["ko"], char_cfg["role"],
            idle_by_dir["front_right"], idle_by_dir["back_right"], bh, bc,
            run_fr, run_br,
            os.path.join(anim_dir, f"Preview-{char_cfg['slug']}-BasicMotions.png"),
            hero_h=char_cfg.get("height_px", 37),
        )
    html_path, kb = build_character_sandbox_html(char_cfg, anim_dir, vfx_specs)
    return {"anim_dir": anim_dir, "preview": prev_path, "html": html_path, "kb": kb}


def build_basic_motions_preview_png(char_ko, char_role, idle_fr, idle_br, bh, bc, run_fr, run_br, out_path, hero_h=37):
    """Build a crisp inspection preview sheet for Idle (8F/12F) + Blink + Run (6F/12F, FR & BR)."""
    n_idle = len(idle_fr)
    n_run = len(run_fr)
    scale = 2 if max(n_idle, n_run) >= 10 else 3
    cw, ch = 64 * scale, 64 * scale
    lbl_w, pad, hdr = 175, 14, 68
    rows_spec = [
        (f"대기 FR ({n_idle}F+Blink)", idle_fr[:n_idle] + [bh, bc], (230, 190, 88, 255)),
        (f"대기 BR ({n_idle}F)",       idle_br[:n_idle],            (188, 174, 238, 255)),
        (f"달리기 FR ({n_run}F)",      run_fr[:n_run],              (122, 230, 255, 255)),
        (f"달리기 BR ({n_run}F)",      run_br[:n_run],              (132, 224, 168, 255)),
    ]
    max_cols = max(len(r[1]) for r in rows_spec)
    W = lbl_w + max_cols * (cw + 6) + pad * 2
    H = hdr + len(rows_spec) * (ch + 10) + pad * 2
    im = Image.new("RGBA", (W, H), (22, 20, 30, 255))
    dr = ImageDraw.Draw(im)
    f_t, f_s, f_l, f_sm = get_font(20, True), get_font(12, False), get_font(14, True), get_font(11, False)
    dr.text((pad + 6, 12), f"ASTELLA — {char_ko} ({char_role} · {hero_h}px) 기본 모션 (대기 {n_idle}F+눈깜빡임 · 달리기 {n_run}F)", fill=(246, 238, 217, 255), font=f_t)
    dr.text((pad + 6, 40), f"4방향 · {hero_h}px 규격 · 힐러형 곡선 눈매 · 빈손 기준 ({scale}× NEAREST)", fill=(172, 166, 198, 255), font=f_s)
    for ri, (title, frames, acc) in enumerate(rows_spec):
        ry = hdr + ri * (ch + 10)
        dr.rounded_rectangle([pad, ry, pad + lbl_w - 10, ry + ch], radius=8, fill=(32, 29, 44, 255), outline=(64, 58, 86, 255))
        dr.rectangle([pad + 8, ry + 14, pad + 14, ry + 48], fill=acc)
        dr.text((pad + 22, ry + 18), title, fill=acc, font=f_l)
        is_idle_row = (ri == 0)
        for fi, fr in enumerate(frames):
            rx = pad + lbl_w + fi * (cw + 6)
            dr.rounded_rectangle([rx, ry, rx + cw, ry + ch], radius=6, fill=(36, 33, 50, 255), outline=(60, 54, 82, 255))
            im.alpha_composite(fr.resize((cw, ch), Image.Resampling.NEAREST), (rx, ry))
            tag = ("Half" if fi == n_idle else "Shut") if (is_idle_row and fi >= n_idle) else f"F{fi}"
            dr.text((rx + 6, ry + 6), tag, fill=(210, 204, 230, 255), font=f_sm)
    im.save(out_path, "PNG")
    return out_path
