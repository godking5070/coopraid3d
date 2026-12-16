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


def draw_run_matched_sword_fr(canvas, gx, gy, gleam_step=None):
    """
    Draw a pixel-exact white-gold holy sword matching Run FR F0's EXACT blade thickness
    (#WWs# = 3px interior core + 1px #211b29 outline = 5px horizontal span, 45-deg down-left!).
    Always 100% unbroken across every frame (zero mid-blade split!).
    """
    h, w, _ = canvas.shape
    def put(x, y, col):
        if 0 <= x < w and 0 <= y < h:
            canvas[y, x] = col

    for i in range(6):
        bx = gx - 1 - i
        by = gy + 1 + i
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


def draw_run_matched_sword_br(canvas, gx, gy, gleam_step=None):
    """
    Draw a pixel-exact white-gold holy sword matching Run BR F0's EXACT blade thickness
    (#sWW# = 3px interior core + 1px #211b29 outline = 5px horizontal span, 45-deg down-right!).
    Always 100% unbroken across every frame (zero mid-blade split!).
    """
    h, w, _ = canvas.shape
    def put(x, y, col):
        if 0 <= x < w and 0 <= y < h:
            canvas[y, x] = col

    for i in range(6):
        bx = gx + 1 + i
        by = gy + 1 + i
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
    for x in range(xL, xR):
        out[ey - 1, x] = HAIR_BANG

    # Left eye shifted +1px right (lx = xL+1 = 32..33, rx = xR-1 = 36..37 -> 2px nose bridge matching Run FR!)
    lx = xL + 1
    rx = xR - 1
    if stage == "closed":
        out[ey + 1, lx]     = LASH_SOFT
        out[ey + 1, lx + 1] = LASH_SOFT
        out[ey + 1, rx]     = LASH_SOFT
        out[ey + 1, rx + 1] = LASH_SOFT
    elif stage == "half":
        out[ey,     lx]     = LASH_SOFT
        out[ey,     lx + 1] = LASH_SOFT
        out[ey,     rx]     = LASH_SOFT
        out[ey,     rx + 1] = LASH_SOFT
        out[ey + 1, lx]     = SCLERA
        out[ey + 1, lx + 1] = EYE_BOT
        out[ey + 1, rx]     = EYE_BOT
    else:
        out[ey - 1, lx]     = LASH_DARK
        out[ey - 1, lx + 1] = LASH_SOFT
        out[ey - 1, rx]     = LASH_SOFT
        out[ey,     lx]     = SCLERA
        out[ey + 1, lx]     = SCLERA
        out[ey,     lx + 1] = EYE_TOP
        out[ey + 1, lx + 1] = EYE_BOT
        out[ey,     rx]     = EYE_TOP
        out[ey + 1, rx]     = EYE_BOT
        out[ey,     rx + 1] = SCLERA

    out[ey + 2, lx] = BLUSH
    out[ey + 2, rx] = BLUSH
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


def multirow_hair_wave(hair_arr, frame_idx, n_frames=8, root_y=30, amp_max=1.4, dir_sign=-1, bridge_x=None):
    """
    Pixel-preserving multi-row traveling sinusoidal wind wave down the wavy silver hair!
    Pure horizontal row shear (dy=0, |dx(y)-dx(y-1)|<=1) guarantees ZERO overwritten rows,
    ZERO vanished hair pixels, and optional root-edge bridge so hair never detaches.
    """
    out = np.zeros_like(hair_arr)
    ys, xs = np.where(hair_arr[:, :, 3] >= 128)
    if len(ys) == 0:
        return out
    min_y, max_y = int(ys.min()), int(ys.max())
    span = max(1.0, float(max_y - root_y))
    phase = 2.0 * math.pi * (frame_idx / float(n_frames))

    # Compute smooth per-row horizontal shear (clamped so adjacent rows differ by at most 1px)
    row_dx = {}
    prev_dx = 0
    for y in range(min_y, max_y + 1):
        t = max(0.0, (y - root_y) / span)  # 0 at root -> 1 at tips
        w = 0.5 * (1.0 + math.sin(phase - t * 2.4))
        dx = int(round(dir_sign * amp_max * (t ** 1.15) * w))
        if y > min_y:
            if dx > prev_dx + 1:
                dx = prev_dx + 1
            elif dx < prev_dx - 1:
                dx = prev_dx - 1
        row_dx[y] = dx
        prev_dx = dx

    for y, x in zip(ys, xs):
        dx = row_dx[int(y)]
        nx = x + dx
        if 0 <= nx < CANVAS:
            out[y, nx] = hair_arr[y, x]

    # Seamless root-edge bridge when swaying outward (prevents 1px vertical tear next to head/shoulder)
    if bridge_x is not None:
        for y in range(min_y, max_y + 1):
            dx = row_dx[y]
            if dx != 0 and hair_arr[y, bridge_x, 3] >= 128:
                step = 1 if dx > 0 else -1
                for bx in range(bridge_x, bridge_x + dx, step):
                    if 0 <= bx < CANVAS and out[y, bx, 3] < 128:
                        out[y, bx] = hair_arr[y, bridge_x]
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

    # 8-Frame Overlapping Breathing Timeline (Chest leads Head by 1F; Shield lags by 1F; Unbroken Run-matched sword!)
    specs = [
        dict(chest_y=0,  head_y=0,  sh_dx=0, sh_dy=0,  sw_dy=0,  gleam=None, hem_dx=0),  # F0 Rest
        dict(chest_y=0,  head_y=0,  sh_dx=0, sh_dy=0,  sw_dy=0,  gleam=None, hem_dx=0),  # F1 Inhale start
        dict(chest_y=-1, head_y=0,  sh_dx=0, sh_dy=0,  sw_dy=0,  gleam=0,    hem_dx=-1), # F2 Chest rises + blade gleam top
        dict(chest_y=-1, head_y=-1, sh_dx=0, sh_dy=-1, sw_dy=-1, gleam=2,    hem_dx=-1), # F3 Head & Shield catch up + gleam mid
        dict(chest_y=-1, head_y=-1, sh_dx=1, sh_dy=-1, sw_dy=-1, gleam=4,    hem_dx=-1), # F4 Crest + Shield heft + gleam tip
        dict(chest_y=0,  head_y=-1, sh_dx=0, sh_dy=-1, sw_dy=0,  gleam=None, hem_dx=0),  # F5 Chest exhales first!
        dict(chest_y=0,  head_y=0,  sh_dx=0, sh_dy=0,  sw_dy=1,  gleam=None, hem_dx=0),  # F6 Gentle unbroken exhale settle
        dict(chest_y=0,  head_y=0,  sh_dx=0, sh_dy=0,  sw_dy=0,  gleam=None, hem_dx=0),  # F7 Calm ease into F0
    ]

    frames = []
    for fi, sp in enumerate(specs):
        canvas = np.zeros((CANVAS, CANVAS, 4), dtype=np.uint8)
        cy = sp["chest_y"]
        hy = sp["head_y"]

        # 1. Multi-row breeze-rippling trailing silver hair & navy ribbon (pixel-preserving, 0 missing hair dots!)
        hl = shift_arr(multirow_hair_wave(layers["hair_left"], fi, 8, root_y=30, amp_max=1.4, dir_sign=-1, bridge_x=27), 0, hy)
        over(canvas, hl)

        # 2. Pixel-uniform Unbroken Holy Sword (exact Run FR #WWs# blade thickness across all 8 frames!)
        draw_run_matched_sword_fr(canvas, 23, 48 + sp["sw_dy"], gleam_step=sp["gleam"])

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
        dict(chest_y=0,  head_y=0,  sh_dy=0,  sw_dy=0,  gleam=None),
        dict(chest_y=0,  head_y=0,  sh_dy=0,  sw_dy=0,  gleam=None),
        dict(chest_y=-1, head_y=0,  sh_dy=0,  sw_dy=0,  gleam=0),
        dict(chest_y=-1, head_y=-1, sh_dy=-1, sw_dy=-1, gleam=2),
        dict(chest_y=-1, head_y=-1, sh_dy=-1, sw_dy=-1, gleam=4),
        dict(chest_y=0,  head_y=-1, sh_dy=-1, sw_dy=0,  gleam=None),
        dict(chest_y=0,  head_y=0,  sh_dy=0,  sw_dy=1,  gleam=None),
        dict(chest_y=0,  head_y=0,  sh_dy=0,  sw_dy=0,  gleam=None),
    ]

    # Build unbroken inner waist/back backing so hair sway or head-chest breath lag NEVER creates a waist gap!
    waist_back = np.zeros_like(br_base_arr)
    for y in range(44, 55):
        for x in range(24, 38):
            if br_base_arr[y, x, 3] >= 128:
                waist_back[y, x] = br_base_arr[y, x]

    frames = []
    for fi, sp in enumerate(specs):
        canvas = np.zeros((CANVAS, CANVAS, 4), dtype=np.uint8)
        cy, hy = sp["chest_y"], sp["head_y"]

        # 1. Peeking left-hand shield
        over(canvas, shift_arr(layers["shield"], 0, sp["sh_dy"]))
        # 2. Grounded boots (0px jitter!)
        over(canvas, layers["legs"])
        # 3. Seamless solid waist & lower-back backing (prevents any horizontal crack on F3/F4/F5/F6!)
        over(canvas, waist_back)
        if cy < 0:
            over(canvas, shift_arr(waist_back, 0, cy))
        # 4. Back armor & skirt
        over(canvas, shift_arr(layers["torso"], 0, cy))
        # 5. Pixel-uniform Unbroken Holy Sword (exact Run BR #sWW# blade thickness across all 8 frames!)
        draw_run_matched_sword_br(canvas, 40, 51 + sp["sw_dy"], gleam_step=sp["gleam"])
        # 6. Head + navy bow
        over(canvas, shift_arr(layers["head_top"], 0, hy))
        # 7. Cascading wavy silver back hair with smooth gentle breeze sway (pixel-preserving, 0 waist split!)
        hc = shift_arr(multirow_hair_wave(layers["hair_cascade"], fi, 8, root_y=38, amp_max=1.1, dir_sign=-1), 0, hy)
        over(canvas, hc)

        # Fill any 1px internal vertical gap across the waist (y=46..53) before sealing outline
        for y in range(46, 54):
            for x in range(24, 38):
                if canvas[y, x, 3] < 128 and canvas[y - 1, x, 3] >= 128 and canvas[y + 1, x, 3] >= 128:
                    canvas[y, x] = canvas[y - 1, x]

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
    border: 1px solid var(--border); border-radius: 8px; overflow-x: auto; overflow-y: hidden;
    background: #181622; display: flex; justify-content: center;
  }}
  canvas {{ image-rendering: pixelated; image-rendering: crisp-edges; display: block; flex-shrink: 0; }}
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
      <canvas id="arena" width="840" height="384"></canvas>
    </div>
  </div>

  <div class="card">
    <div class="sec">
      <span id="quadTitle">4방향 동시 대기(Idle 8F) 검수 뷰 (FR / FL / BR / BL · 3× EXACT)</span>
      <div class="grp">
        <button class="btn active" id="qIdle">4방향 대기 8F</button>
        <button class="btn" id="qRun">4방향 달리기 6F</button>
      </div>
    </div>
    <div class="stage">
      <canvas id="quadView" width="840" height="192"></canvas>
    </div>
  </div>

  <div class="card">
    <div class="sec">
      <span id="stripTitle">프레임별 상세 검수 (클릭 시 해당 프레임 고정 · <span class="kbd">[</span> <span class="kbd">]</span> 이동 · <span class="kbd">Space</span> 재생/정지)</span>
      <div class="grp">
        <button class="btn" id="prevFrameBtn">◀ 이전</button>
        <span class="lbl" id="curFrameLabel" style="margin:0 6px;color:#e6be58;font-weight:700;">F0 Rest</span>
        <button class="btn" id="nextFrameBtn">다음 ▶</button>
        <button class="btn" id="resumeFrameBtn">▶ 자동 재생</button>
      </div>
    </div>
    <div class="controls" id="framePillBtns" style="margin-bottom:8px;"></div>
    <div class="stage">
      <canvas id="frameStrip" width="840" height="146" style="cursor:pointer;"></canvas>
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
  forcedIdleSlot: null, // null | 0..9 (allows inspecting Blink Half / Blink Shut directly!)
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
  if (state.forcedIdleSlot !== null) {{
    if (state.forcedIdleSlot >= 8 && dir >= 2) return 0; // BR/BL has no front eyes -> show F0
    return state.forcedIdleSlot;
  }}
  // Smooth 2-stage blink on FR/FL every 3rd breath cycle (F6 half-lid -> F7 shut -> F0 open!)
  if (state.blink && (dir === 0 || dir === 1) && (state.idleCycles % 3 === 2)) {{
    if (state.idleFrame === 6) return 8;
    if (state.idleFrame === 7) return 9;
  }}
  return state.idleFrame;
}}

const ARENA_CSS_W = 840, ARENA_CSS_H = 384;
const QUAD_CSS_W = 840, QUAD_CSS_H = 192;
const STRIP_CSS_W = 840, STRIP_CSS_H = 146;
const IDLE_SLOT_LABELS = ["F0 Rest", "F1 Inhale", "F2 Chest+", "F3 Peak+", "F4 Crest★", "F5 Exhale", "F6 Settle", "F7 Calm", "Blink Half", "Blink Shut"];
let curDpr = 1;

function syncCanvasDPI() {{
  curDpr = window.devicePixelRatio || 1;
  const arena = document.getElementById("arena");
  const aw = Math.round(ARENA_CSS_W * curDpr);
  const ah = Math.round(ARENA_CSS_H * curDpr);
  if (arena.width !== aw || arena.height !== ah) {{
    arena.width = aw; arena.height = ah;
  }}
  arena.style.width = ARENA_CSS_W + "px";
  arena.style.height = ARENA_CSS_H + "px";

  const quad = document.getElementById("quadView");
  const qw = Math.round(QUAD_CSS_W * curDpr);
  const qh = Math.round(QUAD_CSS_H * curDpr);
  if (quad.width !== qw || quad.height !== qh) {{
    quad.width = qw; quad.height = qh;
  }}
  quad.style.width = QUAD_CSS_W + "px";
  quad.style.height = QUAD_CSS_H + "px";

  const strip = document.getElementById("frameStrip");
  const sw = Math.round(STRIP_CSS_W * curDpr);
  const sh = Math.round(STRIP_CSS_H * curDpr);
  if (strip.width !== sw || strip.height !== sh) {{
    strip.width = sw; strip.height = sh;
  }}
  strip.style.width = STRIP_CSS_W + "px";
  strip.style.height = STRIP_CSS_H + "px";
}}

function getPhysZoom(baseZoom) {{
  return Math.max(1, Math.round(baseZoom * curDpr));
}}

function update(dt) {{
  syncCanvasDPI();
  const arena = document.getElementById("arena");
  const z = getPhysZoom(state.zoom);
  const aw = arena.width / z;
  const ah = arena.height / z;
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
  const z = getPhysZoom(state.zoom);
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

  const hudPad = Math.round(10 * curDpr);
  const hudW = Math.round(520 * curDpr);
  const hudH = Math.round(26 * curDpr);
  ctx.fillStyle = "rgba(18,16,24,0.78)";
  ctx.fillRect(hudPad, hudPad, hudW, hudH);
  ctx.fillStyle = state.moving ? "#7be0c0" : "#e6be58";
  ctx.font = Math.round(12 * curDpr) + "px 'Malgun Gothic', sans-serif";
  const curIdleLbl = IDLE_SLOT_LABELS[getIdleSlot(state.dir)] || DATA.idlePhases[state.idleFrame];
  const fTxt = state.moving ? ("달리기 6F · " + DATA.runPhases[state.runFrame]) : ("신규 대기 8F · " + curIdleLbl);
  ctx.fillText("3번 수호기사 (35px) · " + fTxt + "  |  " + boss.label + "  [" + state.zoom + "x · 1:" + z + "px]", Math.round(18 * curDpr), Math.round(27 * curDpr));

  // 4-Dir Sync Quad View (Idle 8F or Run 6F!) — Exact integer physical pixels matching Arena!
  const qc = document.getElementById("quadView");
  const qctx = qc.getContext("2d");
  qctx.imageSmoothingEnabled = false;
  qctx.fillStyle = "#1d1b28"; qctx.fillRect(0, 0, qc.width, qc.height);
  const dLabels = ["FR 정면-우 →", "← FL 정면-좌", "BR 후면-우 ↗", "↖ BL 후면-좌"];
  const cw = qc.width / 4;
  const qz = getPhysZoom(3);
  const sprSz = 64 * qz;
  const groundY = Math.round(166 * curDpr);
  const pad = Math.round(6 * curDpr);
  for (let d = 0; d < 4; d++) {{
    const ox = Math.round(d * cw);
    const cardW = Math.round(cw) - pad * 2;
    qctx.fillStyle = (d === state.dir) ? "#2e2a40" : "#232030";
    qctx.fillRect(ox + pad, pad, cardW, qc.height - pad * 2);
    qctx.strokeStyle = (d === state.dir) ? "#e6be58" : "#3b3650";
    qctx.lineWidth = Math.max(1, Math.round(curDpr));
    qctx.strokeRect(ox + pad + 0.5, pad + 0.5, cardW - 1, qc.height - pad * 2 - 1);
    qctx.strokeStyle = "#524a6a";
    qctx.beginPath(); qctx.moveTo(ox + Math.round(24 * curDpr), groundY); qctx.lineTo(ox + Math.round(cw) - Math.round(24 * curDpr), groundY); qctx.stroke();
    const dx = Math.round(ox + (cw - sprSz) / 2);
    const dy = groundY - 60 * qz;
    if (state.quadMode === "idle" && idleImg) {{
      const slot = getIdleSlot(d);
      qctx.drawImage(idleImg, slot * 64, d * 64, 64, 64, dx, dy, sprSz, sprSz);
    }} else if (runImg) {{
      qctx.drawImage(runImg, state.runFrame * 64, d * 64, 64, 64, dx, dy, sprSz, sprSz);
    }}
    qctx.fillStyle = "#d8d2ea";
    qctx.font = Math.round(12 * curDpr) + "px 'Malgun Gothic', sans-serif";
    qctx.fillText(dLabels[d], ox + Math.round(14 * curDpr), Math.round(24 * curDpr));
  }}

  // Frame-by-Frame Inspector Strip (all frames of active quadMode & dir, exact integer pixels!)
  const sc = document.getElementById("frameStrip");
  const sctx = sc.getContext("2d");
  sctx.imageSmoothingEnabled = false;
  sctx.fillStyle = "#1d1b28"; sctx.fillRect(0, 0, sc.width, sc.height);
  const isIdleStrip = (state.quadMode === "idle");
  const totalSlots = isIdleStrip ? ((state.dir < 2) ? 10 : 8) : 6;
  const activeSlot = isIdleStrip ? getIdleSlot(state.dir) : state.runFrame;
  const cellW = sc.width / totalSlots;
  const sz = getPhysZoom(2);
  const sSpr = 64 * sz;
  const sGround = Math.round(124 * curDpr);
  const sPad = Math.round(3 * curDpr);
  for (let i = 0; i < totalSlots; i++) {{
    const cx0 = Math.round(i * cellW);
    const cw0 = Math.round(cellW) - sPad * 2;
    const isSel = (i === activeSlot);
    const isBlinkSlot = isIdleStrip && i >= 8;
    sctx.fillStyle = isSel ? "#342f4a" : (isBlinkSlot ? "#1c2d2c" : "#242132");
    sctx.fillRect(cx0 + sPad, sPad, cw0, sc.height - sPad * 2);
    sctx.strokeStyle = isSel ? "#e6be58" : (isBlinkSlot ? "#4d8a7e" : "#3a354e");
    sctx.lineWidth = Math.max(1, Math.round((isSel ? 2 : 1) * curDpr));
    sctx.strokeRect(cx0 + sPad + 0.5, sPad + 0.5, cw0 - 1, sc.height - sPad * 2 - 1);
    const dx = Math.round(cx0 + (cellW - sSpr) / 2);
    const dy = sGround - 60 * sz;
    if (isIdleStrip && idleImg) {{
      sctx.drawImage(idleImg, i * 64, state.dir * 64, 64, 64, dx, dy, sSpr, sSpr);
    }} else if (runImg) {{
      sctx.drawImage(runImg, i * 64, state.dir * 64, 64, 64, dx, dy, sSpr, sSpr);
    }}
    sctx.fillStyle = isSel ? "#e6be58" : (isBlinkSlot ? "#9ae0d2" : "#bfb8d4");
    sctx.font = Math.round(10 * curDpr) + "px 'Malgun Gothic', sans-serif";
    const lbl = isIdleStrip ? (i < 8 ? ("F" + i) : (i === 8 ? "Half" : "Shut")) : ("F" + i);
    sctx.fillText(lbl, cx0 + Math.round(7 * curDpr), Math.round(17 * curDpr));
  }}
  const curLbl = isIdleStrip ? (IDLE_SLOT_LABELS[activeSlot] + " (" + (activeSlot + 1) + "/" + totalSlots + ")") : (DATA.runPhases[activeSlot] + " (" + (activeSlot + 1) + "/6)");
  const lblEl = document.getElementById("curFrameLabel");
  if (lblEl && lblEl.textContent !== curLbl) lblEl.textContent = curLbl;
  const pills = document.querySelectorAll("#framePillBtns .btn");
  pills.forEach((p, idx) => p.classList.toggle("active", idx === activeSlot));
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

  renderFramePills();
}}

function syncPauseUI() {{
  const pb = document.getElementById("pauseBtn");
  pb.classList.toggle("active", state.paused);
  pb.textContent = state.paused ? "재생" : "일시정지";
  const rb = document.getElementById("resumeFrameBtn");
  rb.classList.toggle("active", !state.paused);
  rb.textContent = state.paused ? "▶ 자동 재생" : "⏸ 재생 중";
}}

function selectInspectFrame(slot) {{
  state.paused = true;
  if (state.quadMode === "idle") {{
    const maxS = (state.dir < 2) ? 10 : 8;
    const s = ((slot % maxS) + maxS) % maxS;
    state.forcedIdleSlot = s;
    if (s < 8) state.idleFrame = s;
    if (state.mode !== "idle") {{ state.mode = "idle"; renderButtons(); }}
  }} else {{
    const s = ((slot % 6) + 6) % 6;
    state.runFrame = s;
    if (state.mode === "idle") {{ state.mode = "treadmill"; renderButtons(); }}
  }}
  syncPauseUI();
}}

function stepInspectFrame(delta) {{
  if (state.quadMode === "idle") {{
    const cur = getIdleSlot(state.dir);
    selectInspectFrame(cur + delta);
  }} else {{
    selectInspectFrame(state.runFrame + delta);
  }}
}}

function renderFramePills() {{
  const box = document.getElementById("framePillBtns");
  if (!box) return;
  box.innerHTML = "";
  const isIdle = (state.quadMode === "idle");
  const labels = isIdle ? IDLE_SLOT_LABELS.slice(0, state.dir < 2 ? 10 : 8) : DATA.runPhases;
  labels.forEach((lbl, idx) => {{
    const b = document.createElement("button");
    b.className = "btn";
    b.textContent = lbl;
    b.onclick = () => selectInspectFrame(idx);
    box.appendChild(b);
  }});
}}

window.addEventListener("keydown", (e) => {{
  if (["KeyW","KeyA","KeyS","KeyD","ArrowUp","ArrowDown","ArrowLeft","ArrowRight"].includes(e.code)) {{
    keys[e.code] = true;
    state.forcedIdleSlot = null;
    if (state.paused) {{ state.paused = false; syncPauseUI(); }}
    if (state.mode !== "wasd") {{ state.mode = "wasd"; renderButtons(); }}
    e.preventDefault();
  }} else if (e.code === "BracketLeft" || e.code === "Comma") {{
    stepInspectFrame(-1);
    e.preventDefault();
  }} else if (e.code === "BracketRight" || e.code === "Period") {{
    stepInspectFrame(1);
    e.preventDefault();
  }} else if (e.code === "Space") {{
    state.paused = !state.paused;
    if (!state.paused) state.forcedIdleSlot = null;
    syncPauseUI();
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
document.getElementById("pauseBtn").onclick = () => {{
  state.paused = !state.paused;
  if (!state.paused) state.forcedIdleSlot = null;
  syncPauseUI();
}};
document.getElementById("prevFrameBtn").onclick = () => stepInspectFrame(-1);
document.getElementById("nextFrameBtn").onclick = () => stepInspectFrame(1);
document.getElementById("resumeFrameBtn").onclick = () => {{
  state.paused = !state.paused;
  if (!state.paused) state.forcedIdleSlot = null;
  syncPauseUI();
}};
document.getElementById("frameStrip").onclick = (e) => {{
  const rect = e.target.getBoundingClientRect();
  const relX = Math.max(0, Math.min(0.9999, (e.clientX - rect.left) / rect.width));
  const totalSlots = (state.quadMode === "idle") ? ((state.dir < 2) ? 10 : 8) : 6;
  selectInspectFrame(Math.floor(relX * totalSlots));
}};
document.getElementById("qIdle").onclick = () => {{
  state.quadMode = "idle";
  state.forcedIdleSlot = null;
  document.getElementById("qIdle").classList.add("active");
  document.getElementById("qRun").classList.remove("active");
  document.getElementById("quadTitle").textContent = "4방향 동시 대기(Idle 8F) 검수 뷰 (FR / FL / BR / BL · 3× EXACT)";
  renderFramePills();
}};
document.getElementById("qRun").onclick = () => {{
  state.quadMode = "run";
  state.forcedIdleSlot = null;
  document.getElementById("qRun").classList.add("active");
  document.getElementById("qIdle").classList.remove("active");
  document.getElementById("quadTitle").textContent = "4방향 동시 달리기(Run 6F) 검수 뷰 (FR / FL / BR / BL · 3× EXACT)";
  renderFramePills();
}};

async function boot() {{
  syncCanvasDPI();
  runImg = await loadImg(DATA.runSheet);
  idleImg = await loadImg(DATA.idleSheet);
  await Promise.all(DATA.bosses.map(async (b) => {{ bossImgs[b.id] = await loadImg(b.src); }}));
  renderButtons();
  syncPauseUI();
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


def thicken_fr_left_leg(arr):
    """
    Thicken the viewer-left leg (y=57..60) of Idle FR from 1px toothpick ankle/boot to a sturdy
    2px greave + 3px gold-trimmed boot matching the viewer-right leg (x=35..38)!
    """
    out = arr.copy()
    OUT  = np.array([33, 27, 43, 255], dtype=np.uint8)
    GOLD = np.array([168, 122, 48, 255], dtype=np.uint8)
    BRZ  = np.array([118, 82, 40, 255], dtype=np.uint8)
    GRY  = np.array([152, 144, 152, 255], dtype=np.uint8)
    IVR  = np.array([198, 190, 180, 255], dtype=np.uint8)
    WHT  = np.array([250, 246, 236, 255], dtype=np.uint8)

    # Clear old 1px ankle/boot area cleanly first
    for y in range(57, 61):
        for x in range(27, 32):
            out[y, x] = 0

    # Sturdy 2px shin (y=57) -> gold boot cuff (y=58) -> solid 3px ivory boot (y=59) -> flat sole (y=60)
    leg_px = [
        # y=57: 2px sturdy greave (x=29..30)
        (28, 57, OUT), (29, 57, IVR),  (30, 57, BRZ),  (31, 57, OUT),
        # y=58: gold boot cuff (x=28..30)
        (27, 58, OUT), (28, 58, GOLD), (29, 58, GOLD), (30, 58, BRZ), (31, 58, OUT),
        # y=59: 3px solid ivory boot (x=28..30)
        (27, 59, OUT), (28, 59, GRY),  (29, 59, WHT),  (30, 59, IVR), (31, 59, OUT),
        # y=60: 3px flat grounded sole (x=28..30)
        (28, 60, OUT), (29, 60, OUT),  (30, 60, OUT),
    ]
    for x, y, c in leg_px:
        out[y, x] = c
    return out


def main():
    # Clean old 4F Idle files cleanly before writing brand-new 8F 4-dir Idle!
    if os.path.exists(IDLE_DIR):
        shutil.rmtree(IDLE_DIR)
    os.makedirs(IDLE_DIR, exist_ok=True)

    print("[1/4] Building brand-new 8F 4-dir Living Idle (FR/FL + crisp Zero-Blur BR/BL)...")
    c3_arr = np.array(Image.open(C3_FR_PATH).convert("RGBA"))
    c3_arr = stamp_5_face_stage(c3_arr, cx=34, ey=34, stage="open")
    c3_arr = thicken_fr_left_leg(c3_arr)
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
