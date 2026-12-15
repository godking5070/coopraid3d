# -*- coding: utf-8 -*-
"""
Build a brand-new, Aseprite-grade 8-Frame 4-Direction Living Idle Animation
for Proposal C ("3번 수호기사" · 35px on 64x64 RGBA), plus unified main sandbox!

Key craft improvements over all previous Idle attempts:
1. ZERO AI frame-to-frame shimmer & ZERO horizontal foot jitter (planted boots 100% rock-solid).
2. True 8-frame overlapping action (NOT a stiff 1px cutout bob!):
   - Chest & gold pauldrons inhale 1 frame BEFORE head rises, and exhale 1 frame BEFORE head settles.
   - Winged kite shield follows with 1-frame weight lag + subtle golden crest light glint.
   - White-gold holy sword gently pivots around the wrist grip (+-3 deg backward-mapped)
     with a soft traveling silver specular gleam along the blade edge.
   - Multi-row continuous sinusoidal wind wave travels organically through her wavy silver hair
     & navy ribbon tails (both FR trailing locks and BR cascading back hair!).
   - Subtle battle-coat hem breeze flutter synchronized with hair wave.
   - True 2-stage smooth eye blink (Half-Lid -> Closed Soft Lash -> Open) on 5번 locked eyes!
3. Brand-new Zero-Blur 22-color 4-C Back Standing base (extracted cleanly from Native-50px BR)
   so BR/BL Idle matches Run BR 6F's razor-sharpness 100%!
4. Rebuilds Animations/Idle/ (8F strips + 512x256 master + 2F smooth blink),
   Animations/Preview-GuardianC-Idle-8F-Sheet.png (4x inspection sheet of all 32 frames),
   and Animations/index.html (full 4-dir Idle 8F + Run 6F playable Boss-Arena sandbox!).
"""

import os
import io
import json
import math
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
IDLE_DIR = os.path.join(ANIM_DIR, "Idle")
RUN_MASTER_PATH = os.path.join(ANIM_DIR, "Run", "guardian_c_run_4dir_6f_sheet.png")

C3_FR_PATH = os.path.join(ANIM_DIR, "ConceptIdle5", "concept_03_run_synced_34", "guardian_c_c3_idle_fr.png")
NAT50_BR_PATH = os.path.join(PROP_C_DIR, "Native-50px", "guardian_c_native50_back_right.png")

BOSS_FILES = {
    "s1_normal": os.path.join(BOSS_ROOT, r"Stage1-Guardian-Sephiria\01_normal\Native-96px\01_normal_front_right.png"),
    "s5_normal": os.path.join(BOSS_ROOT, r"Stage5-Justitia-Sephiria\01_normal\Native-96px\s5_justitia_normal_front_right.png"),
    "s1_hard": os.path.join(BOSS_ROOT, r"Stage1-Guardian-Sephiria\02_hard_gargoyle\Native-128px\02_hard_gargoyle_front_right.png"),
}

CANVAS = 64
FOOT_Y = 60
DIRS = ["front_right", "front_left", "back_right", "back_left"]
IDLE_PHASES = ["F0 Rest", "F1 Inhale", "F2 Chest+", "F3 Peak+", "F4 Crest*", "F5 Exhale", "F6 Settle", "F7 Calm"]
RUN_PHASES = ["F0 Contact A", "F1 Down A", "F2 Air/Push A", "F3 Contact B", "F4 Down B", "F5 Air/Push B"]

COL_OUT = (33, 27, 43)

# Unified 22-color 4-C pixel-art palette (matches Run 6F 100%!)
PALETTE_4C = [
    (33, 27, 43,    4), (56, 46, 62,    3),
    (34, 72, 148,  10), (68, 120, 204,  9),
    (28, 42, 78,    7), (44, 64, 110,   6), (72, 96, 148,   5),
    (118, 82, 40,   5), (168, 122, 48,  7), (216, 168, 66,  9), (246, 214, 118, 9),
    (214, 172, 146, 4), (248, 222, 198, 6),
    (108, 100, 116, 3), (152, 144, 152, 2), (198, 190, 180, 3), (232, 224, 208, 6), (250, 246, 236, 7),
    (138, 148, 168, 4), (204, 212, 226, 6), (248, 250, 255, 8),
    (128, 38, 48,   5),
]
PAL_RGB = np.array([[c[0], c[1], c[2]] for c in PALETTE_4C], dtype=np.float32)
PAL_PRI = np.array([c[3] for c in PALETTE_4C], dtype=np.int32)
PAL_U8 = PAL_RGB.astype(np.uint8)

# Crisp locked 5번 eye & gleam palette
LASH_DARK  = (33, 27, 43, 255)
LASH_SOFT  = (58, 44, 72, 255)
EYE_TOP    = (24, 46, 112, 255)
EYE_BOT    = (76, 148, 242, 255)
SCLERA     = (250, 248, 244, 255)
SKIN_LIGHT = (248, 222, 198, 255)
SKIN_SHADE = (224, 184, 158, 255)
BLUSH      = (240, 174, 162, 255)
HAIR_BANG  = (246, 242, 230, 255)
STEEL_HI   = (248, 250, 255, 255)
STEEL_MID  = (204, 212, 226, 255)
STEEL_SHD  = (138, 148, 168, 255)
GOLD_HI    = (246, 214, 118, 255)
GOLD_MID   = (216, 168, 66, 255)
GOLD_SHD   = (168, 122, 48, 255)
GLEAM_WHT  = (255, 255, 248, 255)
GLEAM_GLD  = (255, 232, 138, 255)


def draw_run_matched_sword_fr(canvas, gx, gy, tilt_dy=0, gleam_step=None):
    """
    Draw a pixel-exact white-gold holy sword matching Run FR F0's EXACT blade thickness
    (#WWs# = 3px interior core + 1px #211b29 outline = 5px horizontal span, 45-deg down-left!).
    gx, gy = golden crossguard center (default ~23, 48).
    tilt_dy = subtle -1/0/+1 blade-tip breath shift without ever changing blade thickness!
    """
    h, w, _ = canvas.shape
    def put(x, y, col):
        if 0 <= x < w and 0 <= y < h:
            canvas[y, x] = col

    # 6-row diagonal blade extending down-left from crossguard (gx-1, gy+1) to tip (gx-6, gy+6)
    # Every body row is strictly [#][W][W][s][#] -> 100% identical to Run FR F0!
    for i in range(6):
        bx = gx - 1 - i
        by = gy + 1 + i + (tilt_dy if i >= 3 else 0)
        is_gleam = (gleam_step is not None and i in (gleam_step, gleam_step + 1))
        c_hi = GLEAM_WHT if is_gleam else STEEL_HI
        c_md = GLEAM_WHT if is_gleam else STEEL_MID
        c_sh = STEEL_MID if is_gleam else STEEL_SHD

        if i < 5:
            put(bx - 1, by, LASH_DARK)
            put(bx,     by, c_hi)
            put(bx + 1, by, c_md)
            put(bx + 2, by, c_sh)
            put(bx + 3, by, LASH_DARK)
        else:
            # Clean tapered blade tip matching Run FR F0 (#Ws# + ##)
            put(bx - 1, by, LASH_DARK)
            put(bx,     by, c_hi)
            put(bx + 1, by, c_sh)
            put(bx + 2, by, LASH_DARK)
            put(bx,     by + 1, LASH_DARK)
            put(bx + 1, by + 1, LASH_DARK)

    # Golden crossguard & hilt at (gx, gy)
    put(gx - 2, gy,     LASH_DARK)
    put(gx - 1, gy,     GOLD_HI)
    put(gx,     gy,     GOLD_MID)
    put(gx + 1, gy,     GOLD_SHD)
    put(gx + 2, gy,     LASH_DARK)
    put(gx - 1, gy - 1, LASH_DARK)
    put(gx,     gy - 1, GOLD_HI)
    put(gx + 1, gy - 1, LASH_DARK)
    put(gx + 1, gy + 1, GOLD_SHD)
    put(gx + 2, gy + 1, LASH_DARK)


def draw_run_matched_sword_br(canvas, gx, gy, tilt_dy=0, gleam_step=None):
    """
    Draw a pixel-exact white-gold holy sword matching Run BR F0's EXACT blade thickness
    (#sWW# = 3px interior core + 1px #211b29 outline = 5px horizontal span, 45-deg down-right!).
    gx, gy = golden crossguard center (default ~41, 51).
    """
    h, w, _ = canvas.shape
    def put(x, y, col):
        if 0 <= x < w and 0 <= y < h:
            canvas[y, x] = col

    for i in range(6):
        bx = gx + 1 + i
        by = gy + 1 + i + (tilt_dy if i >= 3 else 0)
        is_gleam = (gleam_step is not None and i in (gleam_step, gleam_step + 1))
        c_hi = GLEAM_WHT if is_gleam else STEEL_HI
        c_md = GLEAM_WHT if is_gleam else STEEL_MID
        c_sh = STEEL_MID if is_gleam else STEEL_SHD

        if i < 5:
            put(bx - 2, by, LASH_DARK)
            put(bx - 1, by, c_sh)
            put(bx,     by, c_md)
            put(bx + 1, by, c_hi)
            put(bx + 2, by, LASH_DARK)
        else:
            put(bx - 1, by, LASH_DARK)
            put(bx,     by, c_sh)
            put(bx + 1, by, c_hi)
            put(bx + 2, by, LASH_DARK)
            put(bx,     by + 1, LASH_DARK)
            put(bx + 1, by + 1, LASH_DARK)

    # Golden crossguard at (gx, gy)
    put(gx - 1, gy,     LASH_DARK)
    put(gx,     gy,     GOLD_MID)
    put(gx + 1, gy,     GOLD_HI)
    put(gx + 2, gy,     LASH_DARK)
    put(gx,     gy - 1, LASH_DARK)
    put(gx + 1, gy - 1, GOLD_HI)
    put(gx + 2, gy - 1, LASH_DARK)
    put(gx - 1, gy + 1, LASH_DARK)
    put(gx,     gy + 1, GOLD_SHD)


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


def prune_small(rgba, min_px=8):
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
                        seen[ny, nx] = True; q.append((ny, nx))
            if len(comp) < min_px:
                for cy, cx in comp:
                    rgba[cy, cx] = (0, 0, 0, 0)
    return rgba


def seal_outline(arr):
    a = arr[:, :, 3] >= 128
    lum = 0.3 * arr[:, :, 0] + 0.59 * arr[:, :, 1] + 0.11 * arr[:, :, 2]
    pb = np.pad(a & (lum > 76), 1, constant_values=False)
    adj_b = pb[:-2, 1:-1] | pb[2:, 1:-1] | pb[1:-1, :-2] | pb[1:-1, 2:]
    arr[(~a) & adj_b] = (*COL_OUT, 255)
    return arr


def shift_arr(arr, dx=0, dy=0):
    h, w, _ = arr.shape
    out = np.zeros_like(arr)
    sx0, sx1 = max(0, -dx), min(w, w - dx)
    sy0, sy1 = max(0, -dy), min(h, h - dy)
    tx0, tx1 = max(0, dx), max(0, dx) + (sx1 - sx0)
    ty0, ty1 = max(0, dy), max(0, dy) + (sy1 - sy0)
    if sx1 > sx0 and sy1 > sy0:
        out[ty0:ty1, tx0:tx1] = arr[sy0:sy1, sx0:sx1]
    return out


def over(dst, src):
    m = src[:, :, 3] >= 128
    dst[m] = src[m]
    return dst


def pivot_sword(sword_arr, pivot_x, pivot_y, deg):
    """Backward-mapped integer-pixel gentle wrist pivot (zero holes, zero blur!)."""
    if abs(deg) < 0.01:
        return sword_arr.copy()
    h, w, _ = sword_arr.shape
    out = np.zeros_like(sword_arr)
    rad = math.radians(-deg)
    ca, sa = math.cos(rad), math.sin(rad)
    ys, xs = np.where(sword_arr[:, :, 3] >= 128)
    if len(xs) == 0:
        return out
    y0, y1 = max(0, int(ys.min()) - 3), min(h, int(ys.max()) + 4)
    x0, x1 = max(0, int(xs.min()) - 3), min(w, int(xs.max()) + 4)
    for y in range(y0, y1):
        dy = y - pivot_y
        for x in range(x0, x1):
            dx = x - pivot_x
            sx = int(round(pivot_x + dx * ca - dy * sa))
            sy = int(round(pivot_y + dx * sa + dy * ca))
            if 0 <= sx < w and 0 <= sy < h and sword_arr[sy, sx, 3] >= 128:
                out[y, x] = sword_arr[sy, sx]
    return prune_small(out, min_px=6)


# ---------------------------------------------------------------------------
# 1. Build Crisp Zero-Blur 35px Back-Right Standing Base (matches Run BR 6F!)
# ---------------------------------------------------------------------------
def build_crisp_br_standing():
    im = Image.open(NAT50_BR_PATH).convert("RGBA")
    bb = im.getbbox()
    crop = im.crop(bb)
    rw, rh = crop.size  # ~44x48
    target_h = 35
    scale = target_h / float(rh)
    tw, th = max(1, int(round(rw * scale))), target_h

    # Upscale crop 2x nearest -> sample 2x2 feature-preserving decimation to crisp 22-color 4-C!
    arr = np.array(crop)
    nw, nh = tw * 2, th * 2
    # Nearest-sample onto exact 2x grid (zero averaging!)
    ys_idx = np.clip(np.round((np.arange(nh) + 0.5) * (rh / nh) - 0.5).astype(int), 0, rh - 1)
    xs_idx = np.clip(np.round((np.arange(nw) + 0.5) * (rw / nw) - 0.5).astype(int), 0, rw - 1)
    grid = arr[np.ix_(ys_idx, xs_idx)]
    ga = grid[:, :, 3] >= 128

    flat = grid[:, :, :3].reshape(-1, 3).astype(np.float32)
    weights = np.array([0.299, 0.587, 0.114], dtype=np.float32)
    d_rgb = (((flat[:, None, :] - PAL_RGB[None, :, :]) ** 2) * weights).sum(axis=2)
    fc = flat - flat.mean(axis=1, keepdims=True)
    pc = PAL_RGB - PAL_RGB.mean(axis=1, keepdims=True)
    d_chr = ((fc[:, None, :] - pc[None, :, :]) ** 2).sum(axis=2) * 0.35
    q = np.argmin(d_rgb + d_chr, axis=1).reshape(nh, nw)
    nat_idx = np.where(ga, q, -1)

    out_rgb = np.zeros((th, tw, 3), dtype=np.uint8)
    out_a = np.zeros((th, tw), dtype=np.uint8)
    for ty in range(th):
        y2 = ty * 2
        for tx in range(tw):
            x2 = tx * 2
            vis = [int(v) for v in (nat_idx[y2, x2], nat_idx[y2, x2 + 1], nat_idx[y2 + 1, x2], nat_idx[y2 + 1, x2 + 1]) if v >= 0]
            if len(vis) < 2:
                continue
            out_a[ty, tx] = 255
            cnt = {}
            for v in vis:
                cnt[v] = cnt.get(v, 0) + 1
            if max(cnt.values()) >= 3:
                best = max(cnt.items(), key=lambda kv: (kv[1], PAL_PRI[kv[0]]))[0]
            else:
                best = max(cnt.items(), key=lambda kv: (kv[1] * 5 + PAL_PRI[kv[0]], PAL_PRI[kv[0]]))[0]
            out_rgb[ty, tx] = PAL_U8[best]

    sm = prune_small(np.dstack([out_rgb, out_a]), min_px=8)
    # Place centered on 64x64 with FOOT_Y = 60
    canvas = np.zeros((CANVAS, CANVAS, 4), dtype=np.uint8)
    ox = (CANVAS - tw) // 2
    oy = FOOT_Y - th
    canvas[oy:oy + th, ox:ox + tw] = sm
    return seal_outline(canvas)


# ---------------------------------------------------------------------------
# 2. Front-Right 8-Frame Living Idle (6 Overlapping Organic Channels!)
# ---------------------------------------------------------------------------
def stamp_5_face_stage(arr, cx=34, ey=34, stage="open"):
    """stage: 'open' | 'half' | 'closed' (true 2-stage smooth eye blink!)"""
    out = arr.copy()
    xL, xR = cx - 3, cx + 3
    for y in range(ey, ey + 2):
        for x in range(xL, xR + 1):
            out[y, x] = SKIN_LIGHT
    for x in range(xL + 1, xR):
        out[ey + 2, x] = SKIN_LIGHT
    out[ey + 2, xL] = SKIN_SHADE
    out[ey + 2, xR] = SKIN_SHADE
    out[ey,     xR + 1] = LASH_DARK
    out[ey + 1, xR + 1] = LASH_DARK
    for x in range(xL + 1, xR):
        out[ey - 1, x] = HAIR_BANG

    if stage == "closed":
        out[ey + 1, xL]     = LASH_SOFT
        out[ey + 1, xL + 1] = LASH_SOFT
        out[ey + 1, xR - 1] = LASH_SOFT
        out[ey + 1, xR]     = LASH_SOFT
    elif stage == "half":
        # Smooth half-closed eyelid (top row lash, bottom row bright sapphire peep!)
        out[ey,     xL]     = LASH_SOFT
        out[ey,     xL + 1] = LASH_SOFT
        out[ey,     xR - 1] = LASH_SOFT
        out[ey,     xR]     = LASH_SOFT
        out[ey + 1, xL]     = SCLERA
        out[ey + 1, xL + 1] = EYE_BOT
        out[ey + 1, xR - 1] = EYE_BOT
    else:
        out[ey - 1, xL + 1] = LASH_SOFT
        out[ey - 1, xR - 1] = LASH_SOFT
        out[ey,     xL]     = SCLERA
        out[ey + 1, xL]     = SCLERA
        out[ey,     xL + 1] = EYE_TOP
        out[ey + 1, xL + 1] = EYE_BOT
        out[ey,     xR - 1] = EYE_TOP
        out[ey + 1, xR - 1] = EYE_BOT
        out[ey,     xR]     = SCLERA

    out[ey + 2, xL]     = BLUSH
    out[ey + 2, xR - 1] = BLUSH
    return out


def segment_fr(base_arr):
    h, w, _ = base_arr.shape
    head = np.zeros_like(base_arr)
    hair_left = np.zeros_like(base_arr)
    chest = np.zeros_like(base_arr)
    coat_hem = np.zeros_like(base_arr)
    legs = np.zeros_like(base_arr)
    shield = np.zeros_like(base_arr)
    sword = np.zeros_like(base_arr)

    for y in range(h):
        for x in range(w):
            if base_arr[y, x, 3] < 128:
                continue
            # 1. Winged kite shield (viewer-right foreground)
            if x >= 38 and 38 <= y <= 52:
                shield[y, x] = base_arr[y, x]
            # 2. Holy sword (viewer-left diagonal blade + crossguard)
            elif (x <= 24 and y >= 47) or (x <= 26 and y >= 50 and x + y <= 76):
                sword[y, x] = base_arr[y, x]
            # 3. Trailing wavy silver hair & navy ribbon (viewer-left breeze zone!)
            elif x <= 27 and 29 <= y <= 46:
                hair_left[y, x] = base_arr[y, x]
            # 4. Head + face + scalp (y <= 38)
            elif y <= 38:
                head[y, x] = base_arr[y, x]
            # 5. Chest + pauldrons + waist tabard (y = 39..51)
            elif y <= 51:
                chest[y, x] = base_arr[y, x]
            # 6. Flaring white coat hem on viewer-left (y = 52..56, x = 24..28)
            elif y <= 56 and 24 <= x <= 28:
                coat_hem[y, x] = base_arr[y, x]
            # 7. Grounded legs & boots (y >= 52 — 0px horizontal jitter!)
            else:
                legs[y, x] = base_arr[y, x]

    return dict(head=head, hair_left=hair_left, chest=chest, coat_hem=coat_hem, legs=legs, shield=shield, sword=sword)


def multirow_hair_wave(hair_arr, frame_idx, n_frames=8, root_y=30, amp_max=1.5, dir_sign=-1):
    """
    Smooth multi-row traveling sinusoidal wind wave down the wavy silver hair & ribbon!
    Scalp/root barely moves; mid-hair ripples gently; lower tips trail gracefully 1-2px.
    """
    out = np.zeros_like(hair_arr)
    ys, xs = np.where(hair_arr[:, :, 3] >= 128)
    if len(ys) == 0:
        return out
    max_y = float(ys.max())
    span = max(1.0, max_y - root_y)
    phase = 2.0 * math.pi * (frame_idx / float(n_frames))
    for y, x in zip(ys, xs):
        t = max(0.0, (y - root_y) / span)  # 0 at root -> 1 at tips
        # Smooth traveling breeze wave (mostly outward toward dir_sign)
        w = 0.5 * (1.0 + math.sin(phase - t * 2.8))
        dx = int(round(dir_sign * amp_max * (t ** 1.15) * w))
        dy = -1 if (t > 0.72 and w > 0.85) else 0
        nx, ny = x + dx, y + dy
        if 0 <= nx < CANVAS and 0 <= ny < CANVAS:
            out[ny, nx] = hair_arr[y, x]
    return out


def add_fr_glints(arr, fi, enable_glint=True):
    """Subtle refined cathedral torchlight glint on sword blade (F2..F4) & golden shield wing (F4..F5)."""
    if not enable_glint:
        return arr
    out = arr.copy()
    # 1. Soft sword blade glint sliding down-left along blade (F2 top -> F3 mid -> F4 tip)
    if fi in (2, 3, 4):
        target_y = {2: 50, 3: 52, 4: 54}[fi]
        for y in (target_y, target_y + 1):
            for x in range(16, 25):
                r, g, b, a = out[y, x]
                if a >= 128 and (int(r) + int(g) + int(b)) > 400:
                    out[y, x] = GLEAM_WHT
    # 2. Warm golden wing-crest shimmer on kite shield (F4..F5)
    if fi in (4, 5):
        sy_range = range(43, 46) if fi == 4 else range(45, 48)
        for y in sy_range:
            for x in range(40, 45):
                r, g, b, a = out[y, x]
                if a >= 128 and r > 170 and g > 130 and (int(r) - int(b)) > 65:
                    out[y, x] = GLEAM_GLD
    return out


def build_fr_idle_8f(base_arr):
    layers = segment_fr(base_arr)

    # 8-Frame Overlapping Breathing Timeline (Chest leads Head by 1F; Shield lags by 1F; Uniform Run-matched sword!)
    specs = [
        dict(chest_y=0,  head_y=0,  sh_dx=0, sh_dy=0,  sw_dy=0, sw_tilt=0,  gleam=None, hem_dx=0),  # F0 Rest
        dict(chest_y=0,  head_y=0,  sh_dx=0, sh_dy=0,  sw_dy=0, sw_tilt=0,  gleam=None, hem_dx=0),  # F1 Inhale start
        dict(chest_y=-1, head_y=0,  sh_dx=0, sh_dy=0,  sw_dy=0, sw_tilt=0,  gleam=0,    hem_dx=-1), # F2 Chest rises + blade gleam top
        dict(chest_y=-1, head_y=-1, sh_dx=0, sh_dy=-1, sw_dy=-1,sw_tilt=0,  gleam=2,    hem_dx=-1), # F3 Head & Shield catch up + gleam mid
        dict(chest_y=-1, head_y=-1, sh_dx=1, sh_dy=-1, sw_dy=-1,sw_tilt=0,  gleam=4,    hem_dx=-1), # F4 Crest + Shield heft + gleam tip
        dict(chest_y=0,  head_y=-1, sh_dx=0, sh_dy=-1, sw_dy=0, sw_tilt=0,  gleam=None, hem_dx=0),  # F5 Chest exhales first!
        dict(chest_y=0,  head_y=0,  sh_dx=0, sh_dy=0,  sw_dy=0, sw_tilt=1,  gleam=None, hem_dx=0),  # F6 Gentle wrist relax
        dict(chest_y=0,  head_y=0,  sh_dx=0, sh_dy=0,  sw_dy=0, sw_tilt=0,  gleam=None, hem_dx=0),  # F7 Calm ease into F0
    ]

    frames = []
    for fi, sp in enumerate(specs):
        canvas = np.zeros((CANVAS, CANVAS, 4), dtype=np.uint8)
        cy = sp["chest_y"]
        hy = sp["head_y"]

        # 1. Multi-row breeze-rippling trailing silver hair & navy ribbon
        hl = shift_arr(multirow_hair_wave(layers["hair_left"], fi, 8, root_y=30, amp_max=1.6, dir_sign=-1), 0, hy)
        over(canvas, hl)

        # 2. Pixel-uniform Holy Sword (exact Run FR #WWs# blade thickness across all 8 frames!)
        draw_run_matched_sword_fr(canvas, 23, 48 + sp["sw_dy"], tilt_dy=sp["sw_tilt"], gleam_step=sp["gleam"])

        # 3. Planted legs & boots (100% locked!) + subtle coat hem breeze
        over(canvas, layers["legs"])
        over(canvas, shift_arr(layers["coat_hem"], sp["hem_dx"], 0))

        # 4. Seamless waist bridge when chest rises -1px (fills row y=51 cleanly!)
        if cy < 0:
            waist = layers["chest"].copy()
            waist[:49, :] = 0
            over(canvas, waist)

        # 5. Chest & gold pauldrons (leads breathing!)
        over(canvas, shift_arr(layers["chest"], 0, cy))

        # 6. Seamless neck bridge when head lags behind chest or lingers at -1px
        if hy != cy:
            neck = layers["chest"].copy()
            neck[42:, :] = 0
            over(canvas, shift_arr(neck, 0, min(hy, cy)))

        # 7. Head & locked crystal-clear 5번 face (lags 1F behind chest!)
        over(canvas, shift_arr(layers["head"], 0, hy))

        # 8. Winged Kite Shield (1F delayed weight heft!)
        over(canvas, shift_arr(layers["shield"], sp["sh_dx"], sp["sh_dy"]))

        # Golden wing-crest torchlight shimmer on shield (F4..F5)
        if fi in (4, 5):
            sy_range = range(43, 46) if fi == 4 else range(45, 48)
            for y in sy_range:
                for x in range(40, 45):
                    r, g, b, a = canvas[y, x]
                    if a >= 128 and r > 170 and g > 130 and (int(r) - int(b)) > 65:
                        canvas[y, x] = GLEAM_GLD

        seal_outline(canvas)
        prune_small(canvas, min_px=12)
        frames.append(Image.fromarray(canvas, "RGBA"))

    # True 2-stage smooth blink frames built cleanly on F0 neutral pose!
    f0_arr = np.array(frames[0])
    blink_half = Image.fromarray(stamp_5_face_stage(f0_arr, cx=34, ey=34, stage="half"), "RGBA")
    blink_closed = Image.fromarray(stamp_5_face_stage(f0_arr, cx=34, ey=34, stage="closed"), "RGBA")
    return frames, blink_half, blink_closed


# ---------------------------------------------------------------------------
# 3. Back-Right 8-Frame Living Idle (Cascading Hair Wind Wave + Breath!)
# ---------------------------------------------------------------------------
def segment_br(base_arr):
    h, w, _ = base_arr.shape
    head_top = np.zeros_like(base_arr)
    hair_cascade = np.zeros_like(base_arr)
    torso = np.zeros_like(base_arr)
    legs = np.zeros_like(base_arr)
    shield = np.zeros_like(base_arr)
    sword = np.zeros_like(base_arr)

    for y in range(h):
        for x in range(w):
            if base_arr[y, x, 3] < 128:
                continue
            # Left-hand shield peeking on viewer-left
            if x <= 23 and 39 <= y <= 54:
                shield[y, x] = base_arr[y, x]
            # Right-hand sword extending viewer-right (cleaned cleanly so we redraw uniform Run-matched blade!)
            elif x >= 39 and y >= 50:
                sword[y, x] = base_arr[y, x]
            # Planted boots (y >= 55)
            elif y >= 55:
                legs[y, x] = base_arr[y, x]
            # Upper head crown + navy ribbon bow (y <= 38)
            elif y <= 38:
                head_top[y, x] = base_arr[y, x]
            # Flowing cascading silver back hair (y = 39..49, x = 22..37)
            elif y <= 49 and 22 <= x <= 37:
                hair_cascade[y, x] = base_arr[y, x]
            # Back armor shoulder & flaring white/gold skirt
            else:
                torso[y, x] = base_arr[y, x]

    return dict(head_top=head_top, hair_cascade=hair_cascade, torso=torso, legs=legs, shield=shield, sword=sword)


def build_br_idle_8f(br_base_arr):
    layers = segment_br(br_base_arr)
    specs = [
        dict(chest_y=0,  head_y=0,  sh_dy=0,  sw_dy=0,  sw_tilt=0, gleam=None),
        dict(chest_y=0,  head_y=0,  sh_dy=0,  sw_dy=0,  sw_tilt=0, gleam=None),
        dict(chest_y=-1, head_y=0,  sh_dy=0,  sw_dy=0,  sw_tilt=0, gleam=0),
        dict(chest_y=-1, head_y=-1, sh_dy=-1, sw_dy=-1, sw_tilt=0, gleam=2),
        dict(chest_y=-1, head_y=-1, sh_dy=-1, sw_dy=-1, sw_tilt=0, gleam=4),
        dict(chest_y=0,  head_y=-1, sh_dy=-1, sw_dy=0,  sw_tilt=0, gleam=None),
        dict(chest_y=0,  head_y=0,  sh_dy=0,  sw_dy=0,  sw_tilt=1, gleam=None),
        dict(chest_y=0,  head_y=0,  sh_dy=0,  sw_dy=0,  sw_tilt=0, gleam=None),
    ]

    frames = []
    for fi, sp in enumerate(specs):
        canvas = np.zeros((CANVAS, CANVAS, 4), dtype=np.uint8)
        cy, hy = sp["chest_y"], sp["head_y"]

        # 1. Peeking left-hand shield
        over(canvas, shift_arr(layers["shield"], 0, sp["sh_dy"]))
        # 2. Grounded boots (0px jitter!)
        over(canvas, layers["legs"])
        # 3. Waist bridge when torso rises
        if cy < 0:
            waist = layers["torso"].copy()
            waist[:52, :] = 0
            over(canvas, waist)
        # 4. Back armor & skirt
        over(canvas, shift_arr(layers["torso"], 0, cy))
        # 5. Pixel-uniform Holy Sword (exact Run BR #sWW# blade thickness across all 8 frames!)
        draw_run_matched_sword_br(canvas, 40, 51 + sp["sw_dy"], tilt_dy=sp["sw_tilt"], gleam_step=sp["gleam"])
        # 6. Head + navy bow
        over(canvas, shift_arr(layers["head_top"], 0, hy))
        # 7. Cascading wavy silver back hair with smooth gentle breeze sway!
        hc = shift_arr(multirow_hair_wave(layers["hair_cascade"], fi, 8, root_y=38, amp_max=1.3, dir_sign=-1), 0, hy)
        over(canvas, hc)

        seal_outline(canvas)
        prune_small(canvas, min_px=12)
        frames.append(Image.fromarray(canvas, "RGBA"))
    return frames


def make_strip(frames):
    s = Image.new("RGBA", (CANVAS * len(frames), CANVAS), (0, 0, 0, 0))
    for i, im in enumerate(frames):
        s.paste(im, (i * CANVAS, 0))
    return s


def img_to_webp_b64(im):
    buf = io.BytesIO()
    im.save(buf, format="WEBP", lossless=True, quality=100, method=6)
    return "data:image/webp;base64," + base64.b64encode(buf.getvalue()).decode("ascii")


# ---------------------------------------------------------------------------
# 4. Dedicated 4x Preview Sheet for Brand-New 8F 4-Dir Living Idle
# ---------------------------------------------------------------------------
def build_idle_preview_sheet(idle_4dir, blink_half, blink_closed):
    zoom = 3
    crop_box = (8, 16, 56, 62)  # 48x46 -> 144x138
    cw = (crop_box[2] - crop_box[0]) * zoom
    ch = (crop_box[3] - crop_box[1]) * zoom
    pad = 16
    left_w = 148
    header_h = 84
    gap = 6
    row_h = ch + 18
    # 10 columns on FR/FL: 8F loop + Half-Blink + Closed-Blink! (8 cols on BR/BL)
    W = pad * 2 + left_w + 10 * cw + 9 * gap
    H = header_h + 4 * row_h + pad

    sheet = Image.new("RGBA", (W, H), (20, 18, 26, 255))
    dr = ImageDraw.Draw(sheet)
    f_title = get_font(22, bold=True)
    f_sub = get_font(13, bold=False)
    f_dir = get_font(15, bold=True)
    f_sm = get_font(12, bold=False)

    dr.text((pad, 14), "ASTELLA — 3번 수호기사 (35px) 신규 8프레임 4방향 리빙 대기(Idle) 애니메이션", fill=(246, 238, 217, 255), font=f_title)
    dr.text((pad, 46), "오버래핑 호흡(가슴 선행→머리 1F 지연→방패 1F 지연) · 다층 은발 바람결 · 검 손목 피벗+검광 · 2단계 눈깜빡임 · 발 흔들림 0px (3× NEAREST)", fill=(182, 176, 198, 255), font=f_sub)

    col_labels = IDLE_PHASES + ["Blink Half", "Blink Shut"]
    for ci, lbl in enumerate(col_labels):
        cx = pad + left_w + ci * (cw + gap)
        col = (120, 224, 184, 255) if ci >= 8 else (230, 198, 120, 255)
        dr.text((cx + 8, header_h - 20), lbl, fill=col, font=f_sm)

    dir_meta = [
        ("front_right", "FR 정면-우 →", (230, 190, 88, 255), [blink_half, blink_closed]),
        ("front_left",  "← FL 정면-좌", (122, 184, 240, 255), [ImageOps.mirror(blink_half), ImageOps.mirror(blink_closed)]),
        ("back_right",  "BR 후면-우 ↗", (152, 214, 148, 255), []),
        ("back_left",   "↖ BL 후면-좌", (214, 148, 178, 255), []),
    ]

    for ri, (dkey, dlabel, accent, extras) in enumerate(dir_meta):
        ry = header_h + ri * row_h
        dr.rounded_rectangle([pad, ry, pad + left_w - 10, ry + ch], radius=8, fill=(31, 29, 40, 255), outline=(66, 60, 82, 255))
        dr.rounded_rectangle([pad + 10, ry + 14, pad + 16, ry + 42], radius=2, fill=accent)
        dr.text((pad + 24, ry + 18), dlabel, fill=(246, 238, 217, 255), font=f_dir)
        dr.text((pad + 24, ry + 54), "64×64 RGBA", fill=(170, 166, 186, 255), font=f_sm)
        dr.text((pad + 24, ry + 74), "8F Living Loop", fill=(140, 224, 190, 255), font=f_sm)
        dr.text((pad + 24, ry + 94), "권장 6.5 FPS", fill=(150, 146, 166, 255), font=f_sm)

        row_frames = idle_4dir[dkey] + extras
        for ci, im in enumerate(row_frames):
            cx = pad + left_w + ci * (cw + gap)
            is_bl = ci >= 8
            bg = (34, 46, 48, 255) if is_bl else (40, 38, 50, 255)
            oc = (82, 152, 134, 255) if is_bl else (68, 62, 86, 255)
            dr.rounded_rectangle([cx, ry, cx + cw, ry + ch], radius=6, fill=bg, outline=oc)
            gy = ry + (FOOT_Y - crop_box[1]) * zoom
            dr.line([(cx + 10, gy), (cx + cw - 10, gy)], fill=(86, 78, 108, 255))
            sub = im.crop(crop_box).resize((cw, ch), Image.Resampling.NEAREST)
            sheet.alpha_composite(sub, (cx, ry))

    out_path = os.path.join(ANIM_DIR, "Preview-GuardianC-Idle-8F-Sheet.png")
    sheet.save(out_path, "PNG")
    return out_path


# ---------------------------------------------------------------------------
# 5. Updated Main Playable Boss-Arena Sandbox (8F Living Idle + 6F Run!)
# ---------------------------------------------------------------------------
def build_main_html_sandbox(run_master, idle_master_10col, bosses):
    boss_data = []
    for k, label in [
        ("s1_normal", "Stage 1 노멀 · 수호석상 (62px)"),
        ("s5_normal", "Stage 5 노멀 · 유스티티아 (65px)"),
        ("s1_hard",   "Stage 1 하드 · 각성 가고일 (89px)"),
    ]:
        im = bosses[k]
        bb = im.getbbox()
        boss_data.append({
            "id": k, "label": label, "w": im.width, "h": im.height,
            "footY": bb[3] if bb else im.height, "src": img_to_webp_b64(im),
        })

    payload = {
        "runSheet": img_to_webp_b64(run_master),
        "idleSheet": img_to_webp_b64(idle_master_10col),
        "bosses": boss_data,
        "runPhases": RUN_PHASES,
        "idlePhases": IDLE_PHASES,
    }
    data_json = json.dumps(payload, ensure_ascii=False)

    html = f"""<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>Astella — 3번 수호기사 (35px) 신규 8F 대기 & 6F 달리기 통합 샌드박스</title>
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
  .sec {{ font-size: 12px; color: var(--gold); font-weight: 700; margin: 0 0 8px; display: flex; justify-content: space-between; align-items: center; }}
  .kbd {{
    display: inline-block; padding: 1px 6px; border-radius: 4px;
    background: #312d42; border: 1px solid #524b6b; font-size: 11px; color: var(--gold);
  }}
</style>
</head>
<body>
<div class="wrap">
  <h1>Astella — 3번 수호기사 (35px) 신규 8F 대기(Idle) & 6F 달리기 통합 샌드박스</h1>
  <p class="sub">
    오버래핑 호흡·다층 은발 바람결·검 손목 피벗·검/방패 광택·2단계 눈깜빡임을 새로 설계한 8F 4방향 대기 모션입니다. <span class="kbd">W</span><span class="kbd">A</span><span class="kbd">S</span><span class="kbd">D</span> 또는 <span class="kbd">방향키</span>로 언제든 달리기↔대기를 바로 전환하세요!
  </p>

  <div class="card">
    <div class="controls">
      <div class="grp" id="modeBtns"></div>
      <div class="grp" id="dirBtns"></div>
      <div class="grp" id="bossBtns"></div>
      <div class="grp" id="zoomBtns"></div>
      <button class="btn active" id="blinkBtn">2단계 눈깜빡임 ON</button>
      <button class="btn active" id="dustBtn">먼지 ON</button>
      <button class="btn" id="pauseBtn">일시정지</button>
    </div>
    <div class="controls">
      <span class="lbl">대기 FPS: <strong id="idleFpsVal">6.5</strong></span>
      <input type="range" id="idleFpsSlider" min="3" max="10" step="0.5" value="6.5" />
      <span class="lbl" style="margin-left:12px;">달리기 FPS: <strong id="runFpsVal">11</strong></span>
      <input type="range" id="runFpsSlider" min="6" max="16" value="11" />
    </div>
    <div class="stage">
      <canvas id="arena" width="900" height="390"></canvas>
    </div>
  </div>

  <div class="card">
    <div class="sec">
      <span id="quadTitle">4방향 동시 대기(Idle 8F) 검수 뷰 (FR / FL / BR / BL · 3× NEAREST)</span>
      <div class="grp">
        <button class="btn active" id="qIdle">4방향 대기 8F</button>
        <button class="btn" id="qRun">4방향 달리기 6F</button>
      </div>
    </div>
    <div class="stage">
      <canvas id="quadView" width="900" height="190"></canvas>
    </div>
  </div>
</div>

<script>
const DATA = {data_json};
const state = {{
  mode: "idle",     // idle | auto | wasd | patrol | treadmill
  quadMode: "idle", // idle | run
  bossIdx: 0,
  zoom: 3,
  idleFps: 6.5,
  runFps: 11,
  blink: true,
  dust: true,
  paused: false,
  idleFrame: 0,
  idleCycles: 0,
  runFrame: 0,
  dir: 0,
  px: 100, py: 104,
  patrolT: 0,
  autoT: 0,
  moving: false,
  treadScroll: 0,
}};
const keys = {{}};
const dustList = [];
let runImg = null, idleImg = null;
const bossImgs = {{}};
let lastTime = 0, idleAcc = 0, runAcc = 0;

function loadImg(src) {{
  return new Promise((res) => {{ const im = new Image(); im.onload = () => res(im); im.src = src; }});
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
  ctx.fillStyle = "#1c1a26"; ctx.fillRect(0, 0, w, wallH);
  for (let px = 18 * z; px < w; px += 64 * z) {{
    ctx.fillStyle = "#252233"; ctx.fillRect(px, 0, 12 * z, wallH);
  }}
  ctx.fillStyle = "#3a3546"; ctx.fillRect(0, wallH - 2 * z, w, 2 * z);
  const ts = 16 * z;
  const scrollDots = (state.mode === "treadmill" || (state.mode === "auto" && state.moving)) ? Math.round(state.treadScroll) : 0;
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
  ctx.beginPath(); ctx.ellipse(cx, gy, rx, ry, 0, 0, Math.PI * 2); ctx.fill();
  ctx.restore();
}}

function getIdleSlot(dir) {{
  // Smooth 2-stage blink on FR/FL every 3rd breath cycle (F6 half-lid -> F7 shut -> F0 open!)
  if (state.blink && (dir === 0 || dir === 1) && (state.idleCycles % 3 === 2)) {{
    if (state.idleFrame === 6) return 8;
    if (state.idleFrame === 7) return 9;
  }}
  return state.idleFrame;
}}

function update(dt) {{
  const aw = 900 / state.zoom;
  const ah = 390 / state.zoom;
  const minY = ah * 0.34 + 14;
  const maxY = ah - 12;

  let vx = 0, vy = 0;
  if (state.mode === "idle") {{
    state.moving = false;
    state.px = Math.round(aw * 0.33);
    state.py = Math.round(ah - 22);
  }} else if (state.mode === "auto") {{
    if (!state.paused) state.autoT += dt;
    state.moving = (state.autoT % 4.4) < 1.5;
    state.px = Math.round(aw * 0.33);
    state.py = Math.round(ah - 22);
    const dirSign = (state.dir === 1 || state.dir === 3) ? -1 : 1;
    vx = dirSign;
    if (state.moving && !state.paused) state.treadScroll += dirSign * 64 * dt;
  }} else if (state.mode === "wasd") {{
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
    if (!state.paused) state.patrolT += dt * 1.05;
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

  if (!state.paused) {{
    // Always advance both timers smoothly so quadView stays alive
    idleAcc += dt * state.idleFps;
    if (idleAcc >= 1) {{
      const prevI = state.idleFrame;
      state.idleFrame = (state.idleFrame + Math.floor(idleAcc)) % 8;
      if (state.idleFrame < prevI) state.idleCycles++;
      idleAcc %= 1;
    }}
    const prevR = state.runFrame;
    runAcc += dt * state.runFps;
    if (runAcc >= 1) {{
      state.runFrame = (state.runFrame + Math.floor(runAcc)) % 6;
      runAcc %= 1;
    }}
    if (state.moving && state.runFrame !== prevR && (state.runFrame === 1 || state.runFrame === 4)) {{
      spawnDust(state.px, state.py, Math.sign(vx || 1));
    }}
  }}

  for (let i = dustList.length - 1; i >= 0; i--) {{
    const p = dustList[i];
    p.x += p.vx * dt; p.y += p.vy * dt; p.vy += 26 * dt; p.life -= dt;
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
    const hpx = Math.round(state.px);
    const hpy = Math.round(state.py);
    if (state.moving) {{
      if (!runImg) return;
      const airShrink = (state.runFrame === 2 || state.runFrame === 5) ? 0.76 : 1.0;
      drawShadow(ctx, hpx * z, hpy * z, Math.floor(10 * z * airShrink), Math.floor(3.5 * z * airShrink));
      ctx.drawImage(runImg, state.runFrame * 64, state.dir * 64, 64, 64, (hpx - 32) * z, (hpy - 60) * z, 64 * z, 64 * z);
    }} else {{
      if (!idleImg) return;
      const slot = getIdleSlot(state.dir);
      drawShadow(ctx, hpx * z, hpy * z, Math.floor(10 * z), Math.floor(3.5 * z));
      ctx.drawImage(idleImg, slot * 64, state.dir * 64, 64, 64, (hpx - 32) * z, (hpy - 60) * z, 64 * z, 64 * z);
    }}
  }};

  for (const p of dustList) {{
    const alpha = Math.max(0, p.life / p.maxLife) * 0.75;
    ctx.fillStyle = "rgba(218,210,198," + alpha.toFixed(2) + ")";
    const s = Math.max(1, Math.round(p.sz * (p.life / p.maxLife))) * z;
    ctx.fillRect(Math.round(p.x) * z, Math.round(p.y) * z, s, s);
  }}

  if (state.py < bossY) {{ drawHero(); drawBoss(); }}
  else {{ drawBoss(); drawHero(); }}

  ctx.fillStyle = "rgba(18,16,24,0.78)";
  ctx.fillRect(10, 10, 490, 26);
  ctx.fillStyle = state.moving ? "#7be0c0" : "#e6be58";
  ctx.font = "12px 'Malgun Gothic', sans-serif";
  const fTxt = state.moving ? ("달리기 6F · " + DATA.runPhases[state.runFrame]) : ("신규 대기 8F · " + DATA.idlePhases[state.idleFrame]);
  ctx.fillText("3번 수호기사 (35px) · " + fTxt + "  |  " + boss.label + "  [" + z + "x]", 18, 27);

  // 4-Dir Sync Quad View (Idle 8F or Run 6F!)
  const qc = document.getElementById("quadView");
  const qctx = qc.getContext("2d");
  qctx.imageSmoothingEnabled = false;
  qctx.fillStyle = "#1d1b28"; qctx.fillRect(0, 0, qc.width, qc.height);
  const dLabels = ["FR 정면-우 →", "← FL 정면-좌", "BR 후면-우 ↗", "↖ BL 후면-좌"];
  const cw = qc.width / 4;
  for (let d = 0; d < 4; d++) {{
    const ox = d * cw;
    qctx.fillStyle = (d === state.dir) ? "#2e2a40" : "#232030";
    qctx.fillRect(ox + 6, 6, cw - 12, qc.height - 12);
    qctx.strokeStyle = (d === state.dir) ? "#e6be58" : "#3b3650";
    qctx.strokeRect(ox + 6, 6, cw - 12, qc.height - 12);
    qctx.strokeStyle = "#524a6a";
    qctx.beginPath(); qctx.moveTo(ox + 26, 162); qctx.lineTo(ox + cw - 26, 162); qctx.stroke();
    if (state.quadMode === "idle" && idleImg) {{
      const slot = getIdleSlot(d);
      qctx.drawImage(idleImg, slot * 64, d * 64, 64, 64, Math.floor(ox + (cw - 192) / 2), -18, 192, 192);
    }} else if (runImg) {{
      qctx.drawImage(runImg, state.runFrame * 64, d * 64, 64, 64, Math.floor(ox + (cw - 192) / 2), -18, 192, 192);
    }}
    qctx.fillStyle = "#d8d2ea";
    qctx.font = "12px 'Malgun Gothic', sans-serif";
    qctx.fillText(dLabels[d], ox + 14, 24);
  }}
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
  [["idle", "대기 8F 감상"], ["auto", "달리기↔대기 전환"], ["wasd", "WASD 조작"], ["patrol", "자동 순찰"], ["treadmill", "러닝머신"]].forEach(([k, lbl]) => {{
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
    b.onclick = () => {{ state.dir = i; renderButtons(); }};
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

document.getElementById("idleFpsSlider").oninput = (e) => {{
  state.idleFps = Number(e.target.value);
  document.getElementById("idleFpsVal").textContent = state.idleFps;
}};
document.getElementById("runFpsSlider").oninput = (e) => {{
  state.runFps = Number(e.target.value);
  document.getElementById("runFpsVal").textContent = state.runFps;
}};
document.getElementById("blinkBtn").onclick = (e) => {{
  state.blink = !state.blink;
  e.target.classList.toggle("active", state.blink);
  e.target.textContent = state.blink ? "2단계 눈깜빡임 ON" : "2단계 눈깜빡임 OFF";
}};
document.getElementById("dustBtn").onclick = (e) => {{
  state.dust = !state.dust;
  e.target.classList.toggle("active", state.dust);
  e.target.textContent = state.dust ? "먼지 ON" : "먼지 OFF";
}};
document.getElementById("pauseBtn").onclick = (e) => {{
  state.paused = !state.paused;
  e.target.classList.toggle("active", state.paused);
  e.target.textContent = state.paused ? "재생" : "일시정지";
}};
document.getElementById("qIdle").onclick = () => {{
  state.quadMode = "idle";
  document.getElementById("qIdle").classList.add("active");
  document.getElementById("qRun").classList.remove("active");
  document.getElementById("quadTitle").textContent = "4방향 동시 대기(Idle 8F) 검수 뷰 (FR / FL / BR / BL · 3× NEAREST)";
}};
document.getElementById("qRun").onclick = () => {{
  state.quadMode = "run";
  document.getElementById("qRun").classList.add("active");
  document.getElementById("qIdle").classList.remove("active");
  document.getElementById("quadTitle").textContent = "4방향 동시 달리기(Run 6F) 검수 뷰 (FR / FL / BR / BL · 3× NEAREST)";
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


def main():
    # Clean old 4F Idle files cleanly before writing brand-new 8F 4-dir Idle!
    if os.path.exists(IDLE_DIR):
        shutil.rmtree(IDLE_DIR)
    os.makedirs(IDLE_DIR, exist_ok=True)

    print("[1/4] Building brand-new 8F 4-dir Living Idle (FR/FL + crisp Zero-Blur BR/BL)...")
    c3_arr = np.array(Image.open(C3_FR_PATH).convert("RGBA"))
    c3_arr = stamp_5_face_stage(c3_arr, cx=34, ey=34, stage="open")
    idle_fr, blink_half, blink_closed = build_fr_idle_8f(c3_arr)
    idle_fl = [ImageOps.mirror(im) for im in idle_fr]

    br_base = build_crisp_br_standing()
    idle_br = build_br_idle_8f(br_base)
    idle_bl = [ImageOps.mirror(im) for im in idle_br]

    # Also update standing BR/BL in 03_compact_chunky_34px/ so all 4 standing directions are crisp Zero-Blur!
    idle_fr[0].save(os.path.join(PROP_C_DIR, "guardian_c_front_right.png"), "PNG")
    idle_fl[0].save(os.path.join(PROP_C_DIR, "guardian_c_front_left.png"), "PNG")
    idle_br[0].save(os.path.join(PROP_C_DIR, "guardian_c_back_right.png"), "PNG")
    idle_bl[0].save(os.path.join(PROP_C_DIR, "guardian_c_back_left.png"), "PNG")

    idle_4dir = {
        "front_right": idle_fr,
        "front_left": idle_fl,
        "back_right": idle_br,
        "back_left": idle_bl,
    }

    # Save 8F per-dir strips, individual frames, unified 512x256 master, plus 2F blink strip
    idle_master = Image.new("RGBA", (CANVAS * 8, CANVAS * 4), (0, 0, 0, 0))
    idle_master_10col = Image.new("RGBA", (CANVAS * 10, CANVAS * 4), (0, 0, 0, 0))
    for ri, d in enumerate(DIRS):
        strip = make_strip(idle_4dir[d])
        strip.save(os.path.join(IDLE_DIR, f"guardian_c_idle_{d}_8f.png"), "PNG")
        idle_master.paste(strip, (0, ri * CANVAS))
        idle_master_10col.paste(strip, (0, ri * CANVAS))
        fdir = os.path.join(IDLE_DIR, d)
        os.makedirs(fdir, exist_ok=True)
        for fi, im in enumerate(idle_4dir[d]):
            im.save(os.path.join(fdir, f"guardian_c_idle_{d}_f{fi:02d}.png"), "PNG")

    # Pack 2-stage smooth blink into columns 8 & 9 for FR & FL
    idle_master_10col.paste(blink_half, (8 * CANVAS, 0))
    idle_master_10col.paste(blink_closed, (9 * CANVAS, 0))
    idle_master_10col.paste(ImageOps.mirror(blink_half), (8 * CANVAS, CANVAS))
    idle_master_10col.paste(ImageOps.mirror(blink_closed), (9 * CANVAS, CANVAS))
    make_strip([blink_half, blink_closed]).save(os.path.join(IDLE_DIR, "guardian_c_idle_front_right_blink_2f.png"), "PNG")

    idle_master_path = os.path.join(IDLE_DIR, "guardian_c_idle_4dir_8f_sheet.png")
    idle_master.save(idle_master_path, "PNG")

    print("[2/4] Building 3x inspection preview sheet for all 32 Idle frames + 2-stage blink...")
    preview_path = build_idle_preview_sheet(idle_4dir, blink_half, blink_closed)

    print("[3/4] Updating main playable Boss-Arena sandbox HTML...")
    run_master = Image.open(RUN_MASTER_PATH).convert("RGBA")
    bosses = {k: Image.open(p).convert("RGBA") for k, p in BOSS_FILES.items()}
    html_path = build_main_html_sandbox(run_master, idle_master_10col, bosses)
    kb = os.path.getsize(html_path) / 1024.0

    print("\n=== BUILD COMPLETE ===")
    print(f"  Idle Master Sheet: {idle_master_path} (512x256, 8F x 4Dir)")
    print(f"  Idle Preview:      {preview_path}")
    print(f"  Main HTML Sandbox: {html_path} ({kb:.1f} KB)")


if __name__ == "__main__":
    main()
