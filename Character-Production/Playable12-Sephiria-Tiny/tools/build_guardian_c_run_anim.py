# -*- coding: utf-8 -*-
"""
Extract & build ULTRA-CRISP, pixel-locked 6-Frame 4-Direction Running Animation
(+ 4-Frame Idle) for Proposal C ("3번 수호기사" — 03_compact_chunky_34px, ~35px on 64x64 RGBA)
directly from gemini-nano-banana-3 1x6 FR & BR run sprite strips.

Why this pipeline stays 100% as razor-sharp as the standing sprite:
1. Detects & samples the EXACT native NB3 pixel-block grid (~3.49px -> ~69px native sprite)
   using block-center median (zero JPEG ringing, zero area-average blur!).
2. Quantizes the native ~69px sprite directly to Proposal C's EXACT high-contrast 4-C
   palette (sampled from the crisp standing FR/BR sprites + exact sapphire eye / gold /
   ivory / midnight-navy / #211b29 outline — zero muddy intermediate browns/greys!).
3. Reduces native ~69px -> ~35px via ZERO-AVERAGING 2x2 feature-preserving pixel-art
   decimation (every output pixel is an actual discrete native color; never blends
   dark seams with bright ivory into muddy grey!).
4. Locks horizontal placement to head/upper-body median X and vertical baseline to common
   GROUND_Y -> FOOT_Y=60, preserving the authentic bounce arc with zero jitter.
5. Snaps hero motion in the HTML sandbox strictly to the 1:1 native pixel grid
   (Math.round(px) * z) so dots never slide off-grid while sprinting.
"""

import os
import io
import json
import shutil
import base64
from collections import deque
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageOps

ROOT = r"C:\Users\godki\orca\workspaces\Astella\Character-resource"
BOSS_ROOT = r"C:\Users\godki\orca\workspaces\Astella\boss-reasource\Boss-Production"
PROP_C_DIR = os.path.join(
    ROOT,
    "Character-Production",
    "Playable12-Sephiria-Tiny",
    "BossMatched-5Concepts",
    "03_compact_chunky_34px",
)
ANIM_DIR = os.path.join(PROP_C_DIR, "Animations")
RAW_DIR = os.path.join(ANIM_DIR, "Raw")
RUN_DIR = os.path.join(ANIM_DIR, "Run")
IDLE_DIR = os.path.join(ANIM_DIR, "Idle")

BRAIN_DIR = r"C:\Users\godki\.gemini\antigravity-cli\brain\678d6bb0-46de-46ad-af14-e94c13850cf6"
RAW_FR_SRC = os.path.join(BRAIN_DIR, "guardian_c_run_front_right_6f_v3_1797310700785.jpg")
RAW_BR_SRC = os.path.join(BRAIN_DIR, "guardian_c_run_br_6f_fixed_1797314200280.jpg")

STANDING_FR = os.path.join(PROP_C_DIR, "guardian_c_front_right.png")
STANDING_BR = os.path.join(PROP_C_DIR, "guardian_c_back_right.png")

BOSS_FILES = {
    "s1_normal": os.path.join(BOSS_ROOT, r"Stage1-Guardian-Sephiria\01_normal\Native-96px\01_normal_front_right.png"),
    "s5_normal": os.path.join(BOSS_ROOT, r"Stage5-Justitia-Sephiria\01_normal\Native-96px\s5_justitia_normal_front_right.png"),
    "s1_hard": os.path.join(BOSS_ROOT, r"Stage1-Guardian-Sephiria\02_hard_gargoyle\Native-128px\02_hard_gargoyle_front_right.png"),
}

CANVAS = 64
FOOT_Y = 60
DIRS = ["front_right", "front_left", "back_right", "back_left"]
PHASE_NAMES = ["F0 Contact A", "F1 Down A", "F2 Air/Push A", "F3 Contact B", "F4 Down B", "F5 Air/Push B"]
COL_OUT = (33, 27, 43)  # #211b29 4-C dark-plum outline


def get_font(size=14, bold=False):
    candidates = [
        r"C:\Windows\Fonts\malgunbd.ttf" if bold else r"C:\Windows\Fonts\malgun.ttf",
        r"C:\Windows\Fonts\arialbd.ttf" if bold else r"C:\Windows\Fonts\arial.ttf",
    ]
    for p in candidates:
        if os.path.exists(p):
            try:
                return ImageFont.truetype(p, size)
            except Exception:
                pass
    return ImageFont.load_default()


# ---------------------------------------------------------------------------
# 1. Curated High-Contrast 4-C Pixel-Art Palette (Locked to Standing Idle C!)
# ---------------------------------------------------------------------------
# Each entry: (R, G, B, feature_priority)
# Higher priority wins crisp 2x2 ties so eyes, gold crest, dark seams, and bright ivory
# NEVER get washed out into dull mid-tones!
PALETTE_4C = [
    # Outlines & deep darks (crisp 1px seams without swallowing bright armor/hair on 2x2 ties)
    (33, 27, 43,    4),   # #211b29 dark-plum 1px outline
    (56, 46, 62,    3),   # deep charcoal-plum internal seam

    # Sapphire eyes (MUST stay crisp and vivid!)
    (34, 72, 148,  10),   # deep sapphire eye
    (68, 120, 204,  9),   # bright sapphire eye highlight

    # Midnight royal navy (shield field, tabard, ribbon)
    (28, 42, 78,    7),   # deep midnight navy
    (44, 64, 110,   6),   # royal navy mid
    (72, 96, 148,   5),   # royal navy highlight

    # Burnished antique gold (shield wing crest, pauldrons, trim)
    (118, 82, 40,   5),   # dark bronze shadow
    (168, 122, 48,  7),   # antique brass
    (216, 168, 66,  9),   # burnished antique gold
    (246, 214, 118, 9),   # bright gold specular glint

    # Skin (warm peach-ivory, clean separation from white hair)
    (214, 172, 146, 4),   # skin shadow
    (248, 220, 196, 6),   # warm face skin

    # Antique ivory / silver-white hair & armor (high-contrast crisp ramp!)
    (108, 100, 116, 3),   # cool lavender-slate deep shadow
    (152, 144, 152, 2),   # warm lavender-grey armor/hair shadow
    (198, 190, 180, 3),   # antique ivory mid
    (232, 224, 208, 6),   # bright ivory light
    (250, 246, 236, 7),   # pure ivory-silver specular highlight

    # Holy sword steel (clean cool steel glint)
    (138, 148, 168, 4),   # steel shade
    (204, 212, 226, 6),   # steel blade mid
    (248, 250, 255, 8),   # crisp blade highlight

    # Subtle crimson skirt underside (4-C detail)
    (128, 38, 48,   5),
]

# Crisp locked pixel-perfect Eye Style #5 ("흰자+볼터치 소프트 치비") palette
LASH_DARK  = (33, 27, 43, 255)    # #211b29 4-C dark-plum jaw outline
LASH_SOFT  = (58, 44, 72, 255)    # #3a2c48 soft dark-plum upper lash
EYE_TOP    = (24, 46, 112, 255)   # #182e70 deep sapphire pupil
EYE_BOT    = (76, 148, 242, 255)  # #4c94f2 vivid luminous sapphire iris
SCLERA     = (250, 248, 244, 255) # #faf8f4 clean eye white accent
SKIN_LIGHT = (248, 222, 198, 255) # #f8dec6 clean warm face skin
SKIN_SHADE = (224, 184, 158, 255) # #e0b89e soft chin/cheek shade
BLUSH      = (240, 174, 162, 255) # #f0aea2 gentle warm rose cheek blush
HAIR_BANG  = (246, 242, 230, 255) # #f6f2e6 crisp silver bang tip


def apply_eye_style_5(im, ey, is_idle=False, blink=False):
    """
    Stamp finalized Eye Style #5 (soft dark-plum lash + crisp sclera white +
    vivid two-tone sapphire iris + warm rose cheek blush) onto a 64x64 FR frame.
    """
    arr = np.array(im.convert("RGBA"))
    if is_idle:
        # Untouched standing FR face spans x=29..35, original eyes at x=30 & x=34, y=34..35!
        for y in range(ey, ey + 2):
            for x in range(29, 36):
                arr[y, x] = SKIN_LIGHT
        for x in range(29, 36):
            arr[ey + 2, x] = SKIN_LIGHT
        arr[ey + 2, 29] = SKIN_SHADE
        arr[ey + 2, 35] = SKIN_SHADE

        # Bangs & soft upper lash row (y=ey-1)
        arr[ey - 1, 31] = HAIR_BANG
        arr[ey - 1, 32] = HAIR_BANG
        arr[ey - 1, 33] = HAIR_BANG

        if blink:
            arr[ey - 1, 30] = HAIR_BANG
            arr[ey - 1, 34] = HAIR_BANG
            arr[ey + 1, 29] = LASH_SOFT
            arr[ey + 1, 30] = LASH_SOFT
            arr[ey + 1, 34] = LASH_SOFT
            arr[ey + 1, 35] = LASH_SOFT
        else:
            arr[ey - 1, 30] = LASH_SOFT
            arr[ey - 1, 34] = LASH_SOFT
            # Left eye (x=29 sclera, x=30 vivid sapphire) & Right eye (x=34 vivid sapphire, x=35 sclera)
            arr[ey,     29] = SCLERA
            arr[ey + 1, 29] = SCLERA
            arr[ey,     30] = EYE_TOP
            arr[ey + 1, 30] = EYE_BOT
            arr[ey,     34] = EYE_TOP
            arr[ey + 1, 34] = EYE_BOT
            arr[ey,     35] = SCLERA
            arr[ey + 1, 35] = SCLERA

        # Gentle warm rose cheek blush right under both eyes
        arr[ey + 2, 30] = BLUSH
        arr[ey + 2, 34] = BLUSH
        return Image.fromarray(arr, "RGBA")

    # Running FR face spans x=32..38, jaw outline x=39, eyes at x=33..34 & x=37..38
    for y in range(ey, ey + 2):
        for x in range(32, 39):
            arr[y, x] = SKIN_LIGHT
    for x in range(33, 38):
        arr[ey + 2, x] = SKIN_LIGHT
    arr[ey + 2, 33] = SKIN_SHADE
    arr[ey + 2, 37] = SKIN_SHADE
    arr[ey,     39] = LASH_DARK
    arr[ey + 1, 39] = LASH_DARK
    arr[ey + 2, 38] = LASH_DARK

    lx, rx = 33, 37
    arr[ey - 1, lx + 2] = HAIR_BANG
    arr[ey - 1, lx + 3] = HAIR_BANG
    arr[ey - 1, lx + 1] = LASH_SOFT
    arr[ey - 1, rx]     = LASH_SOFT
    # Left eye: crisp outer white sclera + vivid sapphire iris
    arr[ey,     lx]     = SCLERA
    arr[ey + 1, lx]     = SCLERA
    arr[ey,     lx + 1] = EYE_TOP
    arr[ey + 1, lx + 1] = EYE_BOT
    # Right eye: vivid sapphire iris + subtle outer sclera accent
    arr[ey,     rx]     = EYE_TOP
    arr[ey + 1, rx]     = EYE_BOT
    arr[ey,     rx + 1] = SCLERA

    # Subtle warm rose cheek blush right under both eyes
    arr[ey + 2, lx] = BLUSH
    arr[ey + 2, rx] = BLUSH

    return Image.fromarray(arr, "RGBA")


def lock_crisp_eyes_fr(frames_fr):
    """Apply finalized Eye Style #5 across all 6 FR run frames at exact head bounce Y."""
    eye_ys = [35, 36, 33, 34, 36, 34]
    return [apply_eye_style_5(im, ey, is_idle=False, blink=False) for im, ey in zip(frames_fr, eye_ys)]


def update_idle_with_eye_style_5(standing_fr, standing_br):
    """Update standing FR/FL and 4-frame Idle strips (including blink F3) with Eye Style #5."""
    st_fr_5 = apply_eye_style_5(standing_fr, 34, is_idle=True, blink=False)
    st_fl_5 = ImageOps.mirror(st_fr_5)
    st_fr_5.save(STANDING_FR, "PNG")
    st_fl_5.save(os.path.join(PROP_C_DIR, "guardian_c_front_left.png"), "PNG")

    # Update existing 4F Idle strip FR/FL while keeping BR/BL intact
    idle_master_path = os.path.join(IDLE_DIR, "guardian_c_idle_4dir_4f_sheet.png")
    idle_master = Image.open(idle_master_path).convert("RGBA")

    # Extract existing FR 4 frames (F0 neutral, F1 exhale +1px, F2 neutral, F3 blink)
    idle_fr_frames = []
    idle_eye_ys = [34, 35, 34, 34]
    for fi in range(4):
        f_im = idle_master.crop((fi * CANVAS, 0, (fi + 1) * CANVAS, CANVAS))
        idle_fr_frames.append(apply_eye_style_5(f_im, idle_eye_ys[fi], is_idle=True, blink=(fi == 3)))
    idle_fl_frames = [ImageOps.mirror(im) for im in idle_fr_frames]

    strip_fr = make_strip(idle_fr_frames)
    strip_fl = make_strip(idle_fl_frames)
    strip_fr.save(os.path.join(IDLE_DIR, "guardian_c_idle_front_right_4f.png"), "PNG")
    strip_fl.save(os.path.join(IDLE_DIR, "guardian_c_idle_front_left_4f.png"), "PNG")

    idle_master.paste(strip_fr, (0, 0))
    idle_master.paste(strip_fl, (0, CANVAS))
    idle_master.save(idle_master_path, "PNG")
    return st_fr_5, st_fl_5, idle_master
PAL_RGB = np.array([[c[0], c[1], c[2]] for c in PALETTE_4C], dtype=np.float32)
PAL_PRI = np.array([c[3] for c in PALETTE_4C], dtype=np.int32)
PAL_U8 = PAL_RGB.astype(np.uint8)


def remove_bg_rgba(rgb_arr, bg_rgb, bg_tol=28, pocket_tol=24):
    """Remove flat matte #5c4830 backdrop + enclosed pockets between legs/hair/sword."""
    h, w, _ = rgb_arr.shape
    diff = np.abs(rgb_arr.astype(np.float32) - bg_rgb).sum(axis=2)
    is_bg = diff <= bg_tol * 3

    visited = np.zeros((h, w), dtype=bool)
    bg_mask = np.zeros((h, w), dtype=bool)
    q = deque()

    for x in range(w):
        for y in (0, h - 1):
            if is_bg[y, x] and not visited[y, x]:
                visited[y, x] = True
                bg_mask[y, x] = True
                q.append((y, x))
    for y in range(h):
        for x in (0, w - 1):
            if is_bg[y, x] and not visited[y, x]:
                visited[y, x] = True
                bg_mask[y, x] = True
                q.append((y, x))

    while q:
        cy, cx = q.popleft()
        for ny, nx in ((cy - 1, cx), (cy + 1, cx), (cy, cx - 1), (cy, cx + 1)):
            if 0 <= ny < h and 0 <= nx < w and not visited[ny, nx] and is_bg[ny, nx]:
                visited[ny, nx] = True
                bg_mask[ny, nx] = True
                q.append((ny, nx))

    strict = diff <= pocket_tol * 3
    rem = strict & (~bg_mask)
    ys, xs = np.where(rem)
    seen = np.zeros((h, w), dtype=bool)
    for sy, sx in zip(ys, xs):
        if seen[sy, sx]:
            continue
        comp = []
        dq = deque([(sy, sx)])
        seen[sy, sx] = True
        while dq:
            cy, cx = dq.popleft()
            comp.append((cy, cx))
            for ny, nx in ((cy - 1, cx), (cy + 1, cx), (cy, cx - 1), (cy, cx + 1)):
                if 0 <= ny < h and 0 <= nx < w and rem[ny, nx] and not seen[ny, nx]:
                    seen[ny, nx] = True
                    dq.append((ny, nx))
        if len(comp) >= 8:
            for cy, cx in comp:
                bg_mask[cy, cx] = True

    padded = np.pad(bg_mask, 1, constant_values=True)
    adj_bg = padded[:-2, 1:-1] | padded[2:, 1:-1] | padded[1:-1, :-2] | padded[1:-1, 2:]
    lum = rgb_arr.astype(np.float32).mean(axis=2)
    fringe = (~bg_mask) & adj_bg & (diff <= bg_tol * 3 + 26) & (lum > 52)
    bg_mask |= fringe

    alpha = np.where(bg_mask, 0, 255).astype(np.uint8)
    return np.dstack([rgb_arr, alpha])


def prune_small_components(rgba, min_pixels=8):
    h, w, _ = rgba.shape
    mask = rgba[:, :, 3] >= 128
    seen = np.zeros((h, w), dtype=bool)
    for sy in range(h):
        for sx in range(w):
            if not mask[sy, sx] or seen[sy, sx]:
                continue
            comp = []
            q = deque([(sy, sx)])
            seen[sy, sx] = True
            while q:
                cy, cx = q.popleft()
                comp.append((cy, cx))
                for ny, nx in ((cy - 1, cx), (cy + 1, cx), (cy, cx - 1), (cy, cx + 1),
                               (cy - 1, cx - 1), (cy - 1, cx + 1), (cy + 1, cx - 1), (cy + 1, cx + 1)):
                    if 0 <= ny < h and 0 <= nx < w and mask[ny, nx] and not seen[ny, nx]:
                        seen[ny, nx] = True
                        q.append((ny, nx))
            if len(comp) < min_pixels:
                for cy, cx in comp:
                    rgba[cy, cx] = (0, 0, 0, 0)
    return rgba


def snap_to_4c_palette(rgb_arr):
    """Map an (H, W, 3) array to crisp PALETTE_4C indices using perceptual distance."""
    h, w, _ = rgb_arr.shape
    flat = rgb_arr.reshape(-1, 3).astype(np.float32)
    # Perceptual weighting (strong green & blue-red discrimination so sapphire eyes & gold never grey out)
    weights = np.array([0.299, 0.587, 0.114], dtype=np.float32)
    # Also boost chroma preservation slightly via RGB diff + luma diff
    diff = flat[:, None, :] - PAL_RGB[None, :, :]
    d_rgb = (diff ** 2 * weights).sum(axis=2)
    # Chroma difference penalty so saturated eyes/navy/gold don't snap to grey!
    flat_c = flat - flat.mean(axis=1, keepdims=True)
    pal_c = PAL_RGB - PAL_RGB.mean(axis=1, keepdims=True)
    d_chr = ((flat_c[:, None, :] - pal_c[None, :, :]) ** 2).sum(axis=2) * 0.35
    idx = np.argmin(d_rgb + d_chr, axis=1)
    return idx.reshape(h, w)


def sample_native_grid_and_reduce(rgba_raw, ground_y_raw, target_scale):
    """
    ZERO-BLUR 2-stage pixel-art extraction:
    Stage 1: Sample raw NB3 image on its exact ~3.49px native pixel grid (2x of target!)
             using center-pixel median (NO area blending across pixel borders!) and snap
             every native pixel to our discrete 22-color 4-C palette.
    Stage 2: Reduce 2x native -> 1x target (~35px) via ZERO-AVERAGING 2x2 feature-preserving
             decimation (picks discrete winning palette index per 2x2 cell, never blends!).
    """
    h, w, _ = rgba_raw.shape
    # Native grid is exactly 2x the target resolution (target_scale ~ 35/243 = 1/6.94 -> native_step ~ 3.47px!)
    tw = max(1, int(round(w * target_scale)))
    th = max(1, int(round(h * target_scale)))
    nw, nh = tw * 2, th * 2
    step_x = w / float(nw)
    step_y = h / float(nh)

    # Stage 1: Sample exact native (nh x nw) grid via inner 3x3 median around each cell center
    nat_rgb = np.zeros((nh, nw, 3), dtype=np.uint8)
    nat_a = np.zeros((nh, nw), dtype=bool)
    for ny in range(nh):
        cy = (ny + 0.5) * step_y
        y0 = max(0, int(round(cy)) - 1)
        y1 = min(h, int(round(cy)) + 2)
        for nx in range(nw):
            cx = (nx + 0.5) * step_x
            x0 = max(0, int(round(cx)) - 1)
            x1 = min(w, int(round(cx)) + 2)
            patch_a = rgba_raw[y0:y1, x0:x1, 3] >= 128
            if patch_a.mean() >= 0.45:
                nat_a[ny, nx] = True
                fg = rgba_raw[y0:y1, x0:x1, :3][patch_a]
                nat_rgb[ny, nx] = np.median(fg, axis=0).astype(np.uint8)

    # Quantize crisp native grid to exact 4-C palette indices (0..len-1, -1 = transparent)
    nat_idx = np.full((nh, nw), -1, dtype=np.int32)
    if nat_a.any():
        q_idx = snap_to_4c_palette(nat_rgb)
        nat_idx[nat_a] = q_idx[nat_a]

    # Stage 2: ZERO-AVERAGING 2x2 feature-preserving pixel-art decimation!
    out_rgb = np.zeros((th, tw, 3), dtype=np.uint8)
    out_a = np.zeros((th, tw), dtype=np.uint8)

    for ty in range(th):
        y2 = ty * 2
        for tx in range(tw):
            x2 = tx * 2
            block = [
                int(nat_idx[y2, x2]),
                int(nat_idx[y2, x2 + 1]),
                int(nat_idx[y2 + 1, x2]),
                int(nat_idx[y2 + 1, x2 + 1]),
            ]
            vis = [v for v in block if v >= 0]
            # Keep solid if >= 2 of 4 sub-pixels are opaque (preserves crisp ankles & sword tips!)
            if len(vis) < 2:
                continue

            out_a[ty, tx] = 255

            # Count occurrences of each discrete palette index in this 2x2 cell
            counts = {}
            for v in vis:
                counts[v] = counts.get(v, 0) + 1

            max_c = max(counts.values())
            # Clear majority (3 or 4 out of 4) -> crisp flat pixel cluster!
            if max_c >= 3:
                best = max(counts.items(), key=lambda kv: (kv[1], PAL_PRI[kv[0]]))[0]
            else:
                # Edge / fine detail (2v2, 2v1v1, or 1v1v1v1):
                # NEVER average! Pick the highest-impact discrete pixel-art feature!
                # Weight = count * 5 + feature_priority (so 2px of eye/gold/outline beats 1px noise,
                # and 2px vs 2px tie goes cleanly to eyes > gold > outline/ivory > mid-grey!)
                best = max(counts.items(), key=lambda kv: (kv[1] * 5 + PAL_PRI[kv[0]], PAL_PRI[kv[0]]))[0]

            out_rgb[ty, tx] = PAL_U8[best]

    small_rgba = np.dstack([out_rgb, out_a])
    small_rgba = prune_small_components(small_rgba, min_pixels=8)

    # Lock horizontal center to head/upper-body median X (top 42% -> zero horizontal jitter!)
    ys, xs = np.where(small_rgba[:, :, 3] >= 128)
    y_top, y_bot = int(ys.min()), int(ys.max())
    upper_cut = y_top + int((y_bot - y_top) * 0.42)
    ux = xs[ys <= upper_cut]
    head_cx = float(np.median(ux)) if len(ux) > 0 else (tw / 2.0)

    ground_scaled = int(round(ground_y_raw * target_scale))
    oy = FOOT_Y - ground_scaled
    ox = int(round((CANVAS / 2.0) - head_cx))

    canvas = np.zeros((CANVAS, CANVAS, 4), dtype=np.uint8)
    for y in range(th):
        ty = oy + y
        if not (0 <= ty < CANVAS):
            continue
        for x in range(tw):
            tx = ox + x
            if 0 <= tx < CANVAS and small_rgba[y, x, 3] >= 128:
                canvas[ty, tx] = small_rgba[y, x]

    # Seal any exposed bright outer silhouette pixel with crisp 1px #211b29 outline
    a = canvas[:, :, 3] >= 128
    clum = 0.3 * canvas[:, :, 0] + 0.59 * canvas[:, :, 1] + 0.11 * canvas[:, :, 2]
    bright = a & (clum > 76)
    pb = np.pad(bright, 1, constant_values=False)
    adj_b = pb[:-2, 1:-1] | pb[2:, 1:-1] | pb[1:-1, :-2] | pb[1:-1, 2:]
    need_out = (~a) & adj_b
    canvas[need_out] = (*COL_OUT, 255)

    return Image.fromarray(canvas, "RGBA")


def extract_6f_strip(jpg_path, target_contact_h=35.0):
    arr = np.array(Image.open(jpg_path).convert("RGB"))
    h, w, _ = arr.shape
    bg_rgb = np.median(arr[:20, :20].reshape(-1, 3), axis=0).astype(np.float32)

    rough_mask = np.abs(arr.astype(np.float32) - bg_rgb).sum(axis=2) > 36
    col_has = rough_mask.any(axis=0)
    spans = []
    in_s = False
    for x in range(w):
        if col_has[x] and not in_s:
            s0 = x
            in_s = True
        elif not col_has[x] and in_s:
            if x - s0 > 20:
                spans.append((s0, x))
            in_s = False
    if in_s and w - s0 > 20:
        spans.append((s0, w))

    assert len(spans) == 6, f"Expected 6 frames in {jpg_path}, found {len(spans)}"

    raw_frames = []
    bottoms = []
    contact_heights = []
    for i, (x0, x1) in enumerate(spans):
        pad_x0 = max(0, x0 - 4)
        pad_x1 = min(w, x1 + 4)
        ys = np.where(rough_mask[:, pad_x0:pad_x1].any(axis=1))[0]
        pad_y0 = max(0, int(ys.min()) - 4)
        pad_y1 = min(h, int(ys.max()) + 5)

        crop = arr[pad_y0:pad_y1, pad_x0:pad_x1]
        rgba = remove_bg_rgba(crop, bg_rgb)
        rgba = prune_small_components(rgba, min_pixels=20)

        fys, _ = np.where(rgba[:, :, 3] >= 128)
        abs_bot = pad_y0 + int(fys.max())
        fh = int(fys.max() - fys.min() + 1)
        bottoms.append(abs_bot)
        if i in (0, 3):
            contact_heights.append(fh)
        raw_frames.append((rgba, pad_y0))

    common_ground_y = int(max(bottoms))
    ref_h = float(np.mean(contact_heights))
    scale = target_contact_h / ref_h

    frames_64 = []
    for rgba, pad_y0 in raw_frames:
        local_ground_y = common_ground_y - pad_y0
        im64 = sample_native_grid_and_reduce(rgba, local_ground_y, scale)
        frames_64.append(im64)

    return frames_64


def make_strip(frames):
    strip = Image.new("RGBA", (CANVAS * len(frames), CANVAS), (0, 0, 0, 0))
    for i, im in enumerate(frames):
        strip.paste(im, (i * CANVAS, 0))
    return strip


def img_to_webp_b64(im):
    buf = io.BytesIO()
    im.save(buf, format="WEBP", lossless=True, quality=100, method=6)
    return "data:image/webp;base64," + base64.b64encode(buf.getvalue()).decode("ascii")


# ---------------------------------------------------------------------------
# 2. Preview Sheet Builder (Includes Standing Idle Reference for 1:1 Sharpness QA!)
# ---------------------------------------------------------------------------
def build_preview_sheet(run_4dir, standing_ref):
    zoom = 4
    crop_box = (8, 16, 56, 62)  # 48x46
    cw = (crop_box[2] - crop_box[0]) * zoom  # 192
    ch = (crop_box[3] - crop_box[1]) * zoom  # 184
    pad = 16
    left_w = 152
    header_h = 86
    gap = 8
    row_h = ch + 18
    # 7 columns: [Idle 기준] + [F0..F5 Run]
    W = pad * 2 + left_w + 7 * cw + 6 * gap
    H = header_h + 4 * row_h + pad

    sheet = Image.new("RGBA", (W, H), (20, 18, 26, 255))
    dr = ImageDraw.Draw(sheet)
    f_title = get_font(22, bold=True)
    f_sub = get_font(13, bold=False)
    f_dir = get_font(15, bold=True)
    f_sm = get_font(12, bold=False)

    dr.text((pad, 14), "ASTELLA — 3번 수호기사 (시안 C · 35px) 고선명 픽셀 정렬 달리기 6F × 4방향", fill=(246, 238, 217, 255), font=f_title)
    dr.text((pad, 46), "무평균(Zero-Blur) 2×2 도트 추출 + 22색 4-C 팔레트 고정  |  좌측 [Idle 정지 기준]과 선명도 1:1 직접 비교 (4× NEAREST)", fill=(182, 176, 198, 255), font=f_sub)

    col_titles = ["[기준] Idle 정지"] + PHASE_NAMES
    for ci, pn in enumerate(col_titles):
        cx = pad + left_w + ci * (cw + gap)
        col = (120, 224, 184, 255) if ci == 0 else (230, 198, 120, 255)
        dr.text((cx + 10, header_h - 22), pn, fill=col, font=f_sm)

    dir_meta = [
        ("front_right", "FR 정면-우 →", (230, 190, 88, 255)),
        ("front_left",  "← FL 정면-좌", (122, 184, 240, 255)),
        ("back_right",  "BR 후면-우 ↗", (152, 214, 148, 255)),
        ("back_left",   "↖ BL 후면-좌", (214, 148, 178, 255)),
    ]

    for ri, (dkey, dlabel, accent) in enumerate(dir_meta):
        ry = header_h + ri * row_h
        dr.rounded_rectangle([pad, ry, pad + left_w - 10, ry + ch], radius=8, fill=(31, 29, 40, 255), outline=(66, 60, 82, 255))
        dr.rounded_rectangle([pad + 10, ry + 14, pad + 16, ry + 42], radius=2, fill=accent)
        dr.text((pad + 24, ry + 18), dlabel, fill=(246, 238, 217, 255), font=f_dir)
        dr.text((pad + 24, ry + 54), "64×64 RGBA", fill=(170, 166, 186, 255), font=f_sm)
        dr.text((pad + 24, ry + 74), "Zero-Blur 2×2", fill=(140, 220, 190, 255), font=f_sm)
        dr.text((pad + 24, ry + 94), "22색 4-C 고정", fill=(150, 146, 166, 255), font=f_sm)

        frames_row = [standing_ref[dkey]] + run_4dir[dkey]
        for ci, frame in enumerate(frames_row):
            cx = pad + left_w + ci * (cw + gap)
            is_ref = (ci == 0)
            is_air = ci in (3, 6)
            bg_col = (34, 46, 48, 255) if is_ref else ((48, 44, 62, 255) if is_air else (40, 38, 50, 255))
            out_col = (88, 166, 144, 255) if is_ref else (70, 64, 88, 255)
            dr.rounded_rectangle([cx, ry, cx + cw, ry + ch], radius=6, fill=bg_col, outline=out_col)
            gy = ry + (FOOT_Y - crop_box[1]) * zoom
            dr.line([(cx + 12, gy), (cx + cw - 12, gy)], fill=(86, 78, 108, 255))
            sub = frame.crop(crop_box).resize((cw, ch), Image.Resampling.NEAREST)
            sheet.alpha_composite(sub, (cx, ry))

    out_path = os.path.join(ANIM_DIR, "Preview-GuardianC-Run-6F-Sheet.png")
    sheet.save(out_path, "PNG")
    return out_path


# ---------------------------------------------------------------------------
# 3. Playable Boss-Arena Run Sandbox HTML (Pixel-Grid Snapped Motion!)
# ---------------------------------------------------------------------------
def build_html_sandbox(run_master, idle_master, bosses):
    boss_data = []
    for k, label in [
        ("s1_normal", "Stage 1 노멀 · 수호석상 (62px)"),
        ("s5_normal", "Stage 5 노멀 · 유스티티아 (65px)"),
        ("s1_hard",   "Stage 1 하드 · 각성 가고일 (89px)"),
    ]:
        im = bosses[k]
        bb = im.getbbox()
        boss_data.append({
            "id": k,
            "label": label,
            "w": im.width,
            "h": im.height,
            "footY": bb[3] if bb else im.height,
            "src": img_to_webp_b64(im),
        })

    payload = {
        "runSheet": img_to_webp_b64(run_master),
        "idleSheet": img_to_webp_b64(idle_master),
        "bosses": boss_data,
        "phases": PHASE_NAMES,
    }
    data_json = json.dumps(payload, ensure_ascii=False)

    html = f"""<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>Astella — 3번 수호기사 (시안 C · 35px) 고선명 6F 달리기 샌드박스</title>
<style>
  :root {{
    --bg: #14131b; --panel: #1e1c28; --panel2: #272434;
    --border: #3c374e; --gold: #e6be58; --ivory: #f6eed9; --muted: #a6a0bc;
  }}
  * {{ box-sizing: border-box; }}
  body {{
    margin: 0; padding: 18px;
    background: var(--bg); color: var(--ivory);
    font-family: "Malgun Gothic", "Segoe UI", sans-serif;
  }}
  .wrap {{ max-width: 1120px; margin: 0 auto; }}
  h1 {{ margin: 0 0 6px; font-size: 20px; }}
  .sub {{ margin: 0 0 14px; font-size: 13px; color: var(--muted); }}
  .card {{
    background: var(--panel); border: 1px solid var(--border);
    border-radius: 10px; padding: 12px; margin-bottom: 14px;
  }}
  .controls {{ display: flex; flex-wrap: wrap; gap: 8px; align-items: center; margin-bottom: 10px; }}
  .grp {{ display: inline-flex; gap: 4px; flex-wrap: wrap; align-items: center; }}
  .btn {{
    background: var(--panel2); color: var(--ivory); border: 1px solid var(--border);
    border-radius: 6px; padding: 5px 10px; font-size: 12px; cursor: pointer;
  }}
  .btn.active {{ border-color: var(--gold); color: var(--gold); background: #312c42; }}
  .lbl {{ font-size: 12px; color: var(--muted); margin-right: 4px; }}
  input[type=range] {{ accent-color: var(--gold); vertical-align: middle; }}
  .stage {{
    border: 1px solid var(--border); border-radius: 8px; overflow: hidden;
    background: #181622; display: flex; justify-content: center;
  }}
  canvas {{ image-rendering: pixelated; display: block; max-width: 100%; height: auto; }}
  .sec {{ font-size: 12px; color: var(--gold); font-weight: 700; margin: 0 0 8px; }}
  .kbd {{
    display: inline-block; padding: 1px 6px; border-radius: 4px;
    background: #312d42; border: 1px solid #524b6b; font-size: 11px; color: var(--gold);
  }}
</style>
</head>
<body>
<div class="wrap">
  <h1>Astella — 3번 수호기사 (시안 C · 35px) 고선명 6F 달리기 샌드박스</h1>
  <p class="sub">
    <span class="kbd">W</span><span class="kbd">A</span><span class="kbd">S</span><span class="kbd">D</span> 또는 <span class="kbd">방향키</span>로 보스 석재 아레나를 직접 달릴 수 있습니다. (무평균 고선명 도트 추출 + 1:1 픽셀 그리드 이동 스냅 적용)
  </p>

  <div class="card">
    <div class="controls">
      <div class="grp" id="modeBtns"></div>
      <div class="grp" id="dirBtns"></div>
      <div class="grp" id="bossBtns"></div>
      <div class="grp" id="zoomBtns"></div>
      <button class="btn active" id="dustBtn">먼지 이펙트 ON</button>
      <button class="btn" id="pauseBtn">일시정지</button>
    </div>
    <div class="controls">
      <span class="lbl">속도 (FPS): <strong id="fpsVal">11</strong></span>
      <input type="range" id="fpsSlider" min="5" max="16" value="11" />
      <span class="lbl" style="margin-left:14px;">프레임 수동 확인: <strong id="frameVal">F0 Contact A</strong></span>
      <input type="range" id="frameSlider" min="0" max="5" value="0" />
    </div>
    <div class="stage">
      <canvas id="arena" width="900" height="390"></canvas>
    </div>
  </div>

  <div class="card">
    <div class="sec">4방향 동시 달리기 검수 뷰 (FR / FL / BR / BL · 3× NEAREST)</div>
    <div class="stage">
      <canvas id="quadView" width="900" height="190"></canvas>
    </div>
  </div>
</div>

<script>
const DATA = {data_json};
const state = {{
  mode: "patrol",
  bossIdx: 0,
  zoom: 3,
  fps: 11,
  dust: true,
  paused: false,
  frame: 0,
  dir: 0,
  px: 105, py: 98,
  patrolT: 0,
  moving: true,
  treadScroll: 0,
}};
const keys = {{}};
const dustList = [];
let runImg = null, idleImg = null;
const bossImgs = {{}};
let lastTime = 0, animAcc = 0;

function loadImg(src) {{
  return new Promise((res) => {{
    const im = new Image();
    im.onload = () => res(im);
    im.src = src;
  }});
}}

function spawnDust(x, y, vx) {{
  if (!state.dust) return;
  dustList.push({{
    x: x - vx * 5, y: y - 1,
    vx: -vx * 16 + (Math.random() - 0.5) * 6,
    vy: -9 - Math.random() * 7,
    life: 0.32, maxLife: 0.32, sz: 2
  }});
}}

function drawStoneArena(ctx, w, h, z) {{
  const wallH = Math.floor(h * 0.30 / z) * z;
  ctx.fillStyle = "#1c1a26";
  ctx.fillRect(0, 0, w, wallH);
  for (let px = 18 * z; px < w; px += 64 * z) {{
    ctx.fillStyle = "#252233";
    ctx.fillRect(px, 0, 12 * z, wallH);
  }}
  ctx.fillStyle = "#3a3546";
  ctx.fillRect(0, wallH - 2 * z, w, 2 * z);
  const ts = 16 * z;
  // Snap treadmill scroll strictly to integer native dot pixels!
  const scrollDots = (state.mode === "treadmill") ? Math.round(state.treadScroll) : 0;
  const scrollX = (((scrollDots * z) % ts) + ts) % ts;
  for (let gy = 0, y = wallH; y < h; gy++, y += ts) {{
    const xOff = ((gy % 2) ? (ts / 2) : 0) + scrollX;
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
  ctx.fillStyle = "rgba(10,8,16,0.46)";
  ctx.beginPath();
  ctx.ellipse(cx, gy, rx, ry, 0, 0, Math.PI * 2);
  ctx.fill();
  ctx.restore();
}}

function update(dt) {{
  const aw = 900 / state.zoom;
  const ah = 390 / state.zoom;
  const minY = ah * 0.34 + 14;
  const maxY = ah - 12;

  let vx = 0, vy = 0;
  if (state.mode === "wasd") {{
    if (keys["KeyW"] || keys["ArrowUp"]) vy -= 1;
    if (keys["KeyS"] || keys["ArrowDown"]) vy += 1;
    if (keys["KeyA"] || keys["ArrowLeft"]) vx -= 1;
    if (keys["KeyD"] || keys["ArrowRight"]) vx += 1;
    state.moving = (vx !== 0 || vy !== 0);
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
    state.moving = true;
    state.patrolT += dt * 1.05;
    const cx = aw * 0.32, cy = (minY + maxY) * 0.56;
    const rx = Math.min(72, aw * 0.22), ry = Math.min(26, (maxY - minY) * 0.34);
    const nx = cx + Math.cos(state.patrolT) * rx;
    const ny = cy + Math.sin(state.patrolT) * ry;
    vx = nx - state.px; vy = ny - state.py;
    state.px = nx; state.py = ny;
    if (vy < -0.05) state.dir = (vx < 0) ? 3 : 2;
    else state.dir = (vx < 0) ? 1 : 0;
  }} else {{
    state.moving = true;
    state.px = Math.round(aw * 0.33);
    state.py = Math.round(ah - 22);
    const dirSign = (state.dir === 1 || state.dir === 3) ? -1 : 1;
    vx = dirSign;
    if (!state.paused) state.treadScroll += dirSign * 64 * dt;
  }}

  const prevFrame = state.frame;
  if (!state.paused) {{
    const curFps = state.moving ? state.fps : 4;
    const maxF = state.moving ? 6 : 4;
    animAcc += dt * curFps;
    if (animAcc >= 1) {{
      state.frame = (state.frame + Math.floor(animAcc)) % maxF;
      animAcc %= 1;
    }}
    if (state.moving && state.frame !== prevFrame && (state.frame === 1 || state.frame === 4)) {{
      spawnDust(state.px, state.py, Math.sign(vx || 1));
    }}
  }}

  for (let i = dustList.length - 1; i >= 0; i--) {{
    const p = dustList[i];
    p.x += p.vx * dt;
    p.y += p.vy * dt;
    p.vy += 26 * dt;
    p.life -= dt;
    if (p.life <= 0) dustList.splice(i, 1);
  }}
}}

function render() {{
  const canvas = document.getElementById("arena");
  const ctx = canvas.getContext("2d");
  ctx.imageSmoothingEnabled = false;
  const z = state.zoom;
  drawStoneArena(ctx, canvas.width, canvas.height, z);

  const boss = DATA.bosses[state.bossIdx];
  const bImg = bossImgs[boss.id];
  const bossX = Math.round((canvas.width / z) * 0.72);
  const bossY = Math.round((canvas.height / z) - 20);

  const drawBoss = () => {{
    if (!bImg) return;
    drawShadow(ctx, bossX * z, bossY * z, Math.floor(boss.w * z * 0.28), Math.floor(5 * z));
    ctx.save();
    ctx.translate((bossX + Math.floor(boss.w / 2)) * z, (bossY - boss.footY) * z);
    ctx.scale(-1, 1);
    ctx.drawImage(bImg, 0, 0, boss.w, boss.h, 0, 0, boss.w * z, boss.h * z);
    ctx.restore();
  }};

  const drawHero = () => {{
    const sheet = state.moving ? runImg : idleImg;
    if (!sheet) return;
    const f = state.moving ? (state.frame % 6) : (state.frame % 4);
    const airShrink = (state.moving && (f === 2 || f === 5)) ? 0.76 : 1.0;
    // Pixel-perfect integer native-dot snapping (never slides on sub-dot fractions!)
    const hpx = Math.round(state.px);
    const hpy = Math.round(state.py);
    drawShadow(ctx, hpx * z, hpy * z, Math.floor(10 * z * airShrink), Math.floor(3.5 * z * airShrink));
    ctx.drawImage(
      sheet,
      f * 64, state.dir * 64, 64, 64,
      (hpx - 32) * z,
      (hpy - 60) * z,
      64 * z, 64 * z
    );
  }};

  for (const p of dustList) {{
    const alpha = Math.max(0, p.life / p.maxLife) * 0.75;
    ctx.fillStyle = "rgba(218,210,198," + alpha.toFixed(2) + ")";
    const s = Math.max(1, Math.round(p.sz * (p.life / p.maxLife))) * z;
    ctx.fillRect(Math.round(p.x) * z, Math.round(p.y) * z, s, s);
  }}

  if (state.py < bossY) {{ drawHero(); drawBoss(); }}
  else {{ drawBoss(); drawHero(); }}

  ctx.fillStyle = "rgba(18,16,24,0.76)";
  ctx.fillRect(10, 10, 470, 26);
  ctx.fillStyle = "#f6eed9";
  ctx.font = "12px 'Malgun Gothic', sans-serif";
  const fIdx = state.moving ? (state.frame % 6) : (state.frame % 4);
  const fTxt = state.moving ? DATA.phases[fIdx] : ("Idle F" + fIdx);
  ctx.fillText("3번 수호기사 (35px 고선명 6F) · " + fTxt + "  |  " + boss.label + "  [" + z + "x]", 18, 27);

  const qc = document.getElementById("quadView");
  const qctx = qc.getContext("2d");
  qctx.imageSmoothingEnabled = false;
  qctx.fillStyle = "#1d1b28";
  qctx.fillRect(0, 0, qc.width, qc.height);
  const dLabels = ["FR 정면-우 →", "← FL 정면-좌", "BR 후면-우 ↗", "↖ BL 후면-좌"];
  const cw = qc.width / 4;
  const rf = state.frame % 6;
  for (let d = 0; d < 4; d++) {{
    const ox = d * cw;
    qctx.fillStyle = (d === state.dir) ? "#2e2a40" : "#232030";
    qctx.fillRect(ox + 6, 6, cw - 12, qc.height - 12);
    qctx.strokeStyle = (d === state.dir) ? "#e6be58" : "#3b3650";
    qctx.strokeRect(ox + 6, 6, cw - 12, qc.height - 12);
    qctx.strokeStyle = "#524a6a";
    qctx.beginPath(); qctx.moveTo(ox + 26, 162); qctx.lineTo(ox + cw - 26, 162); qctx.stroke();
    if (runImg) {{
      qctx.drawImage(runImg, rf * 64, d * 64, 64, 64, Math.floor(ox + (cw - 192) / 2), -18, 192, 192);
    }}
    qctx.fillStyle = "#d8d2ea";
    qctx.font = "12px 'Malgun Gothic', sans-serif";
    qctx.fillText(dLabels[d], ox + 14, 24);
  }}

  document.getElementById("frameVal").textContent = DATA.phases[rf];
  document.getElementById("frameSlider").value = rf;
}}

function loop(ts) {{
  if (!lastTime) lastTime = ts;
  const dt = Math.min(0.05, (ts - lastTime) / 1000);
  lastTime = ts;
  update(dt);
  render();
  requestAnimationFrame(loop);
}}

function renderButtons() {{
  const mb = document.getElementById("modeBtns");
  mb.innerHTML = "";
  [["patrol", "자동 순찰"], ["wasd", "WASD 직접 조작"], ["treadmill", "러닝머신"]].forEach(([k, lbl]) => {{
    const b = document.createElement("button");
    b.className = "btn" + (state.mode === k ? " active" : "");
    b.textContent = lbl;
    b.onclick = () => {{ state.mode = k; renderButtons(); }};
    mb.appendChild(b);
  }});

  const db = document.getElementById("dirBtns");
  db.innerHTML = "";
  ["FR→", "←FL", "BR↗", "↖BL"].forEach((lbl, i) => {{
    const b = document.createElement("button");
    b.className = "btn" + (state.dir === i ? " active" : "");
    b.textContent = lbl;
    b.onclick = () => {{ state.dir = i; state.mode = "treadmill"; renderButtons(); }};
    db.appendChild(b);
  }});

  const bb = document.getElementById("bossBtns");
  bb.innerHTML = "";
  DATA.bosses.forEach((bo, i) => {{
    const b = document.createElement("button");
    b.className = "btn" + (state.bossIdx === i ? " active" : "");
    b.textContent = bo.label.split(" · ")[1] || bo.label;
    b.onclick = () => {{ state.bossIdx = i; renderButtons(); }};
    bb.appendChild(b);
  }});

  const zb = document.getElementById("zoomBtns");
  zb.innerHTML = "";
  [2, 3, 4].forEach((z) => {{
    const b = document.createElement("button");
    b.className = "btn" + (state.zoom === z ? " active" : "");
    b.textContent = z + "x";
    b.onclick = () => {{ state.zoom = z; renderButtons(); }};
    zb.appendChild(b);
  }});
}}

window.addEventListener("keydown", (e) => {{
  if (["KeyW","KeyA","KeyS","KeyD","ArrowUp","ArrowDown","ArrowLeft","ArrowRight"].includes(e.code)) {{
    keys[e.code] = true;
    if (state.mode !== "wasd") {{ state.mode = "wasd"; renderButtons(); }}
    e.preventDefault();
  }}
}});
window.addEventListener("keyup", (e) => {{ keys[e.code] = false; }});

document.getElementById("fpsSlider").oninput = (e) => {{
  state.fps = Number(e.target.value);
  document.getElementById("fpsVal").textContent = state.fps;
}};
document.getElementById("frameSlider").oninput = (e) => {{
  state.paused = true;
  state.moving = true;
  state.frame = Number(e.target.value);
  document.getElementById("pauseBtn").classList.add("active");
  document.getElementById("pauseBtn").textContent = "재생";
}};
document.getElementById("dustBtn").onclick = (e) => {{
  state.dust = !state.dust;
  e.target.classList.toggle("active", state.dust);
  e.target.textContent = state.dust ? "먼지 이펙트 ON" : "먼지 이펙트 OFF";
}};
document.getElementById("pauseBtn").onclick = (e) => {{
  state.paused = !state.paused;
  e.target.classList.toggle("active", state.paused);
  e.target.textContent = state.paused ? "재생" : "일시정지";
}};

async function boot() {{
  runImg = await loadImg(DATA.runSheet);
  idleImg = await loadImg(DATA.idleSheet);
  await Promise.all(DATA.bosses.map(async (b) => {{ bossImgs[b.id] = await loadImg(b.src); }}));
  renderButtons();
  requestAnimationFrame(loop);
}}
boot();
</script>
</body>
</html>
"""
    html_path = os.path.join(ANIM_DIR, "index.html")
    with open(html_path, "w", encoding="utf-8") as f:
        f.write(html)
    return html_path


def measure_sharpness(im):
    arr = np.array(im.convert("RGBA"))
    a = arr[:, :, 3] >= 128
    rgb = arr[:, :, :3].astype(np.float32)
    vis = rgb[a]
    lum = 0.3 * vis[:, 0] + 0.59 * vis[:, 1] + 0.11 * vis[:, 2]
    dx = np.abs(rgb[:, 1:] - rgb[:, :-1]).mean(axis=2)[a[:, 1:] & a[:, :-1]].mean()
    dy = np.abs(rgb[1:, :] - rgb[:-1, :]).mean(axis=2)[a[1:, :] & a[:-1, :]].mean()
    return len(vis), (lum < 55).mean() * 100, (lum > 200).mean() * 100, dx, dy


def main():
    os.makedirs(RAW_DIR, exist_ok=True)
    if os.path.exists(RUN_DIR):
        shutil.rmtree(RUN_DIR)
    os.makedirs(RUN_DIR, exist_ok=True)

    shutil.copy2(RAW_FR_SRC, os.path.join(RAW_DIR, "guardian_c_run_fr_6f_raw.jpg"))
    shutil.copy2(RAW_BR_SRC, os.path.join(RAW_DIR, "guardian_c_run_br_6f_raw.jpg"))

    print("[1/3] Extracting ZERO-BLUR crisp 6F FR & BR run cycles (2x2 feature-preserving + locked crisp eyes)...")
    run_fr = lock_crisp_eyes_fr(extract_6f_strip(RAW_FR_SRC, target_contact_h=35.0))
    run_fl = [ImageOps.mirror(im) for im in run_fr]
    run_br = extract_6f_strip(RAW_BR_SRC, target_contact_h=34.0)
    run_bl = [ImageOps.mirror(im) for im in run_br]

    run_4dir = {
        "front_right": run_fr,
        "front_left": run_fl,
        "back_right": run_br,
        "back_left": run_bl,
    }

    run_master = Image.new("RGBA", (CANVAS * 6, CANVAS * 4), (0, 0, 0, 0))
    for ri, d in enumerate(DIRS):
        strip = make_strip(run_4dir[d])
        strip.save(os.path.join(RUN_DIR, f"guardian_c_run_{d}_6f.png"), "PNG")
        run_master.paste(strip, (0, ri * CANVAS))
        fdir = os.path.join(RUN_DIR, d)
        os.makedirs(fdir, exist_ok=True)
        for fi, im in enumerate(run_4dir[d]):
            im.save(os.path.join(fdir, f"guardian_c_run_{d}_f{fi:02d}.png"), "PNG")

    run_master_path = os.path.join(RUN_DIR, "guardian_c_run_4dir_6f_sheet.png")
    run_master.save(run_master_path, "PNG")

    st_fr_raw = Image.open(STANDING_FR).convert("RGBA")
    st_br = Image.open(STANDING_BR).convert("RGBA")
    st_fr, st_fl, idle_master = update_idle_with_eye_style_5(st_fr_raw, st_br)
    standing_ref = {
        "front_right": st_fr,
        "front_left": st_fl,
        "back_right": st_br,
        "back_left": ImageOps.mirror(st_br),
    }

    # Quantitative sharpness check vs Standing Idle!
    for lbl, im in [("IDLE_standing_FR", st_fr), ("RUN_crisp_FR_F0", run_fr[0]), ("RUN_crisp_FR_F2", run_fr[2])]:
        px, dk, br, dx, dy = measure_sharpness(im)
        print(f"  {lbl:18s}: px={px:4d} dark={dk:4.1f}% bright={br:4.1f}% neighbor_diff=({dx:.1f},{dy:.1f})")

    print("[2/3] Building 4x sharpness-comparison preview sheet ([Idle] vs [F0..F5 Run])...")
    preview_path = build_preview_sheet(run_4dir, standing_ref)

    print("[3/3] Rebuilding pixel-snapped Boss-Arena HTML sandbox...")
    bosses = {k: Image.open(p).convert("RGBA") for k, p in BOSS_FILES.items()}
    html_path = build_html_sandbox(run_master, idle_master, bosses)
    kb = os.path.getsize(html_path) / 1024.0

    print("\n=== BUILD COMPLETE ===")
    print(f"  Run Master Sheet: {run_master_path} (384x256, 6F x 4Dir)")
    print(f"  Preview Sheet:    {preview_path}")
    print(f"  HTML Sandbox:     {html_path} ({kb:.1f} KB)")


if __name__ == "__main__":
    main()
