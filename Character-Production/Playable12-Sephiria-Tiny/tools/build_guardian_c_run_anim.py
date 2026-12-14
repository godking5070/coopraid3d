# -*- coding: utf-8 -*-
"""
Build crisp, game-ready 8-Frame 4-Direction Running Animation (+ 4-Frame Idle)
for Proposal C ("3번 수호기사" — 03_compact_chunky_34px, 35px tall on 64x64 RGBA).

Features:
- True 8-frame kinematic run cycle (Contact -> Down/Squash -> Passing -> Airborne x2)
- Clean anatomical layer separation (Head/Hair-Tail, Torso/Skirt, Sword Arm, Shield Arm)
- Hand-pixelled 4-C armored running legs & boots for every stride phase (zero static-leg smear)
- Opposing sword/shield counter-swing with subtle sword tilt & delayed hair/ribbon follow-through
- Full 4 directions (FR / FL / BR / BL), unified 512x256 RGBA sprite sheet + per-dir strips
- High-res inspection preview PNG + < 100 KB playable WASD Boss-Arena HTML sandbox
"""

import os
import io
import json
import math
import base64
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
RUN_DIR = os.path.join(ANIM_DIR, "Run")
IDLE_DIR = os.path.join(ANIM_DIR, "Idle")

BOSS_FILES = {
    "s1_normal": os.path.join(BOSS_ROOT, r"Stage1-Guardian-Sephiria\01_normal\Native-96px\01_normal_front_right.png"),
    "s5_normal": os.path.join(BOSS_ROOT, r"Stage5-Justitia-Sephiria\01_normal\Native-96px\s5_justitia_normal_front_right.png"),
    "s1_hard": os.path.join(BOSS_ROOT, r"Stage1-Guardian-Sephiria\02_hard_gargoyle\Native-128px\02_hard_gargoyle_front_right.png"),
}

CANVAS = 64
FOOT_Y = 60
DIRS = ["front_right", "front_left", "back_right", "back_left"]

# Exact 4-C Proposal C palette colors for hand-pixelled running boots & cleanup
COL_OUT = (33, 27, 43, 255)       # #211b29 dark-plum 1px outline
COL_IVORY_HI = (242, 234, 214, 255)
COL_IVORY_MID = (212, 198, 174, 255)
COL_IVORY_SHD = (154, 142, 144, 255)
COL_GOLD = (210, 162, 66, 255)
COL_GOLD_SHD = (146, 104, 44, 255)
COL_NAVY = (42, 56, 94, 255)
COL_SOLE = (64, 52, 66, 255)
COL_HAIR_HI = (242, 236, 222, 255)
COL_HAIR_MID = (204, 196, 188, 255)
COL_HAIR_SHD = (138, 130, 142, 255)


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


def shift_layer(arr, dx=0, dy=0):
    """Integer-pixel shift of an RGBA numpy array without wrap-around."""
    h, w, c = arr.shape
    out = np.zeros_like(arr)
    sx0 = max(0, -dx)
    sx1 = min(w, w - dx)
    sy0 = max(0, -dy)
    sy1 = min(h, h - dy)
    tx0 = max(0, dx)
    tx1 = tx0 + (sx1 - sx0)
    ty0 = max(0, dy)
    ty1 = ty0 + (sy1 - sy0)
    if sx1 > sx0 and sy1 > sy0:
        out[ty0:ty1, tx0:tx1] = arr[sy0:sy1, sx0:sx1]
    return out


def composite_over(dst, src):
    """Alpha-composite crisp binary-alpha src over dst (both RGBA uint8)."""
    mask = src[:, :, 3] >= 128
    dst[mask] = src[mask]
    return dst


def draw_pixels(arr, pts):
    """Plot a list of (x, y, rgba) pixels safely within 64x64."""
    h, w, _ = arr.shape
    for x, y, col in pts:
        if 0 <= x < w and 0 <= y < h:
            arr[y, x] = col


def prune_stray_components(arr, min_pixels=8):
    """Remove any tiny detached stray pixel specks left by shifting/shearing."""
    from collections import deque
    h, w, _ = arr.shape
    mask = arr[:, :, 3] >= 128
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
                    arr[cy, cx] = (0, 0, 0, 0)
    return arr


def shear_sword_layer(sword_arr, pivot_x, pivot_y, tilt_step):
    """
    Crisp backward-mapped integer-pixel sword tilt around grip pivot (zero holes, zero stray specks!).
    """
    if tilt_step == 0:
        return sword_arr.copy()
    h, w, _ = sword_arr.shape
    out = np.zeros_like(sword_arr)
    angle = math.radians(tilt_step * 7.5)
    ca, sa = math.cos(-angle), math.sin(-angle)
    ys, xs = np.where(sword_arr[:, :, 3] >= 128)
    if len(xs) == 0:
        return out
    y0, y1 = max(0, int(ys.min()) - 4), min(h, int(ys.max()) + 5)
    x0, x1 = max(0, int(xs.min()) - 4), min(w, int(xs.max()) + 5)
    for y in range(y0, y1):
        dy = y - pivot_y
        for x in range(x0, x1):
            dx = x - pivot_x
            sx = int(round(pivot_x + dx * ca - dy * sa))
            sy = int(round(pivot_y + dx * sa + dy * ca))
            if 0 <= sx < w and 0 <= sy < h and sword_arr[sy, sx, 3] >= 128:
                out[y, x] = sword_arr[sy, sx]
    return prune_stray_components(out, min_pixels=6)


def seal_outer_outline(arr, outline_col=COL_OUT):
    """Ensure no bright interior pixel is left without a crisp 1px dark outline after layer shifts."""
    a = arr[:, :, 3] >= 128
    lum = (0.3 * arr[:, :, 0] + 0.59 * arr[:, :, 1] + 0.11 * arr[:, :, 2])
    bright = a & (lum > 72)
    pad_a = np.pad(a, 1, constant_values=False)
    pad_b = np.pad(bright, 1, constant_values=False)
    adj_bright = pad_b[:-2, 1:-1] | pad_b[2:, 1:-1] | pad_b[1:-1, :-2] | pad_b[1:-1, 2:]
    need = (~a) & adj_bright
    # Only seal near body bounds so we don't bloat thin tips unnecessarily?
    # Actually sealing any exposed bright pixel with 1px dark-plum keeps 100% 4-C cohesion!
    arr[need] = outline_col
    return arr


# ---------------------------------------------------------------------------
# Hand-Pixelled 4-C Running Boots (Crisp Armored Greaves + Soles)
# ---------------------------------------------------------------------------
def draw_boot_forward_fr(arr, x, y, airborne=False, shadowed=False):
    """Right-facing planted or lunging armored boot at heel anchor (x, y)."""
    c_hi = COL_IVORY_MID if shadowed else COL_IVORY_HI
    c_mid = COL_IVORY_SHD if shadowed else COL_IVORY_MID
    c_g = COL_GOLD_SHD if shadowed else COL_GOLD
    pts = [
        (x, y - 4, COL_OUT), (x + 1, y - 4, c_g), (x + 2, y - 4, c_hi), (x + 3, y - 4, COL_OUT),
        (x, y - 3, COL_OUT), (x + 1, y - 3, c_mid), (x + 2, y - 3, c_hi), (x + 3, y - 3, COL_OUT),
        (x, y - 2, COL_OUT), (x + 1, y - 2, COL_GOLD_SHD), (x + 2, y - 2, c_g), (x + 3, y - 2, COL_OUT),
        (x, y - 1, COL_OUT), (x + 1, y - 1, COL_IVORY_SHD), (x + 2, y - 1, c_mid), (x + 3, y - 1, c_hi), (x + 4, y - 1, COL_OUT),
        (x + 1, y, COL_OUT), (x + 2, y, COL_OUT), (x + 3, y, COL_OUT), (x + 4, y, COL_OUT),
    ]
    if airborne:
        pts.append((x + 4, y - 2, COL_OUT))
    draw_pixels(arr, pts)


def draw_boot_back_push_fr(arr, x, y, kicked_high=False, shadowed=False):
    """Trailing leg pushing off behind her (tilted back toward -x with sole glint)."""
    c_hi = COL_IVORY_MID if shadowed else COL_IVORY_HI
    c_mid = COL_IVORY_SHD if shadowed else COL_IVORY_MID
    c_g = COL_GOLD_SHD if shadowed else COL_GOLD
    if kicked_high:
        pts = [
            (x + 1, y - 3, COL_OUT), (x + 2, y - 3, c_mid), (x + 3, y - 3, COL_OUT),
            (x, y - 2, COL_OUT), (x + 1, y - 2, c_g), (x + 2, y - 2, c_hi), (x + 3, y - 2, COL_OUT),
            (x - 1, y - 1, COL_OUT), (x, y - 1, COL_SOLE), (x + 1, y - 1, c_mid), (x + 2, y - 1, COL_OUT),
            (x - 1, y, COL_OUT), (x, y, COL_OUT), (x + 1, y, COL_OUT),
        ]
    else:
        pts = [
            (x + 1, y - 4, COL_OUT), (x + 2, y - 4, c_mid), (x + 3, y - 4, COL_OUT),
            (x, y - 3, COL_OUT), (x + 1, y - 3, c_mid), (x + 2, y - 3, COL_GOLD_SHD), (x + 3, y - 3, COL_OUT),
            (x, y - 2, COL_OUT), (x + 1, y - 2, c_g), (x + 2, y - 2, c_hi), (x + 3, y - 2, COL_OUT),
            (x, y - 1, COL_OUT), (x + 1, y - 1, COL_SOLE), (x + 2, y - 1, c_mid), (x + 3, y - 1, COL_OUT),
            (x + 1, y, COL_OUT), (x + 2, y, COL_OUT),
        ]
    draw_pixels(arr, pts)


def draw_boot_tucked_fr(arr, x, y):
    """Passing / mid-air tucked boot under skirt."""
    pts = [
        (x, y - 3, COL_OUT), (x + 1, y - 3, COL_GOLD_SHD), (x + 2, y - 3, COL_IVORY_MID), (x + 3, y - 3, COL_OUT),
        (x, y - 2, COL_OUT), (x + 1, y - 2, COL_IVORY_SHD), (x + 2, y - 2, COL_IVORY_HI), (x + 3, y - 2, COL_OUT),
        (x, y - 1, COL_OUT), (x + 1, y - 1, COL_OUT), (x + 2, y - 1, COL_OUT), (x + 3, y - 1, COL_OUT),
    ]
    draw_pixels(arr, pts)


def draw_boot_br_sole_kick(arr, x, y):
    """Back-view boot kicking up toward camera (shows dark sole + ivory heel + gold cuff!)."""
    pts = [
        (x, y - 3, COL_OUT), (x + 1, y - 3, COL_GOLD), (x + 2, y - 3, COL_IVORY_MID), (x + 3, y - 3, COL_OUT),
        (x, y - 2, COL_OUT), (x + 1, y - 2, COL_IVORY_SHD), (x + 2, y - 2, COL_IVORY_HI), (x + 3, y - 2, COL_OUT),
        (x, y - 1, COL_OUT), (x + 1, y - 1, COL_SOLE), (x + 2, y - 1, COL_SOLE), (x + 3, y - 1, COL_OUT),
        (x + 1, y, COL_OUT), (x + 2, y, COL_OUT),
    ]
    draw_pixels(arr, pts)


def draw_boot_br_planted(arr, x, y):
    """Back-view grounded armored boot pushing forward."""
    pts = [
        (x, y - 4, COL_OUT), (x + 1, y - 4, COL_IVORY_SHD), (x + 2, y - 4, COL_IVORY_MID), (x + 3, y - 4, COL_OUT),
        (x, y - 3, COL_OUT), (x + 1, y - 3, COL_GOLD_SHD), (x + 2, y - 3, COL_GOLD), (x + 3, y - 3, COL_OUT),
        (x, y - 2, COL_OUT), (x + 1, y - 2, COL_IVORY_SHD), (x + 2, y - 2, COL_IVORY_HI), (x + 3, y - 2, COL_OUT),
        (x, y - 1, COL_OUT), (x + 1, y - 1, COL_IVORY_MID), (x + 2, y - 1, COL_IVORY_HI), (x + 3, y - 1, COL_OUT),
        (x + 1, y, COL_OUT), (x + 2, y, COL_OUT), (x + 3, y, COL_OUT),
    ]
    draw_pixels(arr, pts)


# ---------------------------------------------------------------------------
# Segment Proposal C Front-Right (FR) & Back-Right (BR) into Clean Layers
# ---------------------------------------------------------------------------
def segment_fr(im):
    arr = np.array(im.convert("RGBA"))
    h, w, _ = arr.shape

    head = np.zeros_like(arr)
    hair_left = np.zeros_like(arr)
    hair_right = np.zeros_like(arr)
    torso = np.zeros_like(arr)
    sword = np.zeros_like(arr)
    shield = np.zeros_like(arr)

    for y in range(h):
        for x in range(w):
            if arr[y, x, 3] < 128:
                continue
            # Erase static standing boots (y >= 55, x in 26..40) -> redrawn per stride frame!
            if y >= 55 and 26 <= x <= 40:
                continue

            # Right-hand holy sword (strict diagonal blade + crossguard, excluding skirt pixels!)
            if (x <= 25 and y >= 47) or (21 <= x <= 26 and y == 46):
                sword[y, x] = arr[y, x]
            # Left-hand winged kite shield (viewer-right)
            elif x >= 37 and 42 <= y <= 55:
                shield[y, x] = arr[y, x]
            # Upper head + face + top bangs + ribbon
            elif y <= 37:
                head[y, x] = arr[y, x]
            # Flowing wavy left hair behind right shoulder
            elif x <= 26 and 38 <= y <= 45:
                hair_left[y, x] = arr[y, x]
            # Flowing wavy right hair behind shield/ribbon
            elif x >= 41 and 38 <= y <= 44:
                hair_right[y, x] = arr[y, x]
            # Torso + breastplate + royal-navy tabard + white coat skirt
            else:
                torso[y, x] = arr[y, x]

    return {
        "head": head,
        "hair_left": hair_left,
        "hair_right": hair_right,
        "torso": torso,
        "sword": sword,
        "shield": shield,
    }


def segment_br(im):
    arr = np.array(im.convert("RGBA"))
    h, w, _ = arr.shape

    head_top = np.zeros_like(arr)
    hair_tail = np.zeros_like(arr)
    torso = np.zeros_like(arr)
    sword = np.zeros_like(arr)
    shield = np.zeros_like(arr)

    for y in range(h):
        for x in range(w):
            if arr[y, x, 3] < 128:
                continue
            # Erase static standing boots (y >= 55, x in 22..37) -> redrawn per stride frame!
            if y >= 55 and 22 <= x <= 37:
                continue

            # Left-hand shield peeking on viewer-left
            if x <= 23 and 40 <= y <= 54:
                shield[y, x] = arr[y, x]
            # Right-hand sword extending viewer-right
            elif x >= 37 and y >= 48:
                sword[y, x] = arr[y, x]
            # Top of head + navy bow
            elif y <= 39:
                head_top[y, x] = arr[y, x]
            # Lower cascading wavy silver back hair (over upper back)
            elif y <= 48 and 22 <= x <= 35:
                hair_tail[y, x] = arr[y, x]
            # Back armor shoulder + flaring white/gold skirt
            else:
                torso[y, x] = arr[y, x]

    return {
        "head_top": head_top,
        "hair_tail": hair_tail,
        "torso": torso,
        "sword": sword,
        "shield": shield,
    }


# ---------------------------------------------------------------------------
# 8-Frame Kinematic Run Cycle Synthesis
# ---------------------------------------------------------------------------
def build_run_fr(base_fr):
    layers = segment_fr(base_fr)

    # 8-frame run kinematics for FR (running toward viewer-right / bottom-right!)
    # Keys:
    #  by: body vertical bounce (+1 down squash, -2 airborne peak)
    #  hx: head forward lean (+1 toward right)
    #  hair_dx, hair_dy: delayed flowing hair secondary motion
    #  sw_dx, sw_dy, sw_tilt: right-hand sword swing (opposite to right leg!)
    #  sh_dx, sh_dy: left-hand shield counter-swing (opposite to sword!)
    #  legs: callback drawing the exact stride boots at y-ground=59
    specs = [
        # F0: Contact R (Right leg lunges forward, left pushes back, shield drives fwd, sword back)
        dict(name="F0 Contact R", by=0, hx=1, hair_dx=-1, hair_dy=0, sw_dx=-1, sw_dy=0, sw_tilt=-1, sh_dx=1, sh_dy=-1, leg_mode="contact_r"),
        # F1: Down / Squash R (Absorb weight +1px down, hair lags slightly up, max sword back)
        dict(name="F1 Down R",    by=1, hx=1, hair_dx=-1, hair_dy=-1, sw_dx=-2, sw_dy=1, sw_tilt=-1, sh_dx=1, sh_dy=0, leg_mode="down_r"),
        # F2: Passing R (Push through center, opposite knee passing)
        dict(name="F2 Passing R", by=0, hx=1, hair_dx=-1, hair_dy=0, sw_dx=-1, sw_dy=0, sw_tilt=0, sh_dx=0, sh_dy=0, leg_mode="pass_r"),
        # F3: High / Airborne R (Peak -2px lift, legs scissor wide, hair trails back & flares!)
        dict(name="F3 Air R",     by=-2, hx=1, hair_dx=-2, hair_dy=1, sw_dx=1, sw_dy=-1, sw_tilt=1, sh_dx=-1, sh_dy=-2, leg_mode="air_r"),
        # F4: Contact L (Left leg plants forward, right pushes back, sword swings forward, shield tucks)
        dict(name="F4 Contact L", by=0, hx=1, hair_dx=-1, hair_dy=0, sw_dx=2, sw_dy=-1, sw_tilt=1, sh_dx=-1, sh_dy=0, leg_mode="contact_l"),
        # F5: Down / Squash L (Absorb weight +1px down on left leg, hair lags)
        dict(name="F5 Down L",    by=1, hx=1, hair_dx=-1, hair_dy=-1, sw_dx=2, sw_dy=0, sw_tilt=1, sh_dx=-1, sh_dy=1, leg_mode="down_l"),
        # F6: Passing L (Left leg drives under, right knee lifts forward)
        dict(name="F6 Passing L", by=0, hx=1, hair_dx=-1, hair_dy=0, sw_dx=1, sw_dy=0, sw_tilt=0, sh_dx=0, sh_dy=0, leg_mode="pass_l"),
        # F7: High / Airborne L (Peak -2px lift, wide scissor stride, hair flares dramatically!)
        dict(name="F7 Air L",     by=-2, hx=1, hair_dx=-2, hair_dy=1, sw_dx=-1, sw_dy=-1, sw_tilt=-1, sh_dx=1, sh_dy=-2, leg_mode="air_l"),
    ]

    frames = []
    for sp in specs:
        canvas = np.zeros((CANVAS, CANVAS, 4), dtype=np.uint8)
        by = sp["by"]
        hx = sp["hx"]

        # 1. Back trailing hair (furthest back, delayed secondary motion!)
        hl = shift_layer(layers["hair_left"], sp["hair_dx"], by + sp["hair_dy"])
        hr = shift_layer(layers["hair_right"], sp["hair_dx"] + 1, by + sp["hair_dy"])
        composite_over(canvas, hl)
        composite_over(canvas, hr)

        # Connected wind-swept hair strands on Airborne frames (F3, F7)
        if sp["leg_mode"] in ("air_r", "air_l"):
            draw_pixels(canvas, [
                (22, 40 + by, COL_OUT), (23, 40 + by, COL_HAIR_MID), (24, 40 + by, COL_HAIR_HI),
                (21, 41 + by, COL_OUT), (22, 41 + by, COL_HAIR_SHD), (23, 41 + by, COL_HAIR_MID),
                (45, 40 + by, COL_HAIR_MID), (46, 40 + by, COL_OUT),
            ])

        # 2. Sword (behind right flank when swung back, crisp tilt around grip ~(25,47))
        sw_tilted = shear_sword_layer(layers["sword"], 25, 47, sp["sw_tilt"])
        sw_moved = shift_layer(sw_tilted, sp["sw_dx"], by + sp["sw_dy"])
        composite_over(canvas, sw_moved)

        # 3. Running Legs & Armored Boots (alternating bright near-leg vs shadowed far-leg depth!)
        lm = sp["leg_mode"]
        if lm == "contact_r":
            draw_boot_back_push_fr(canvas, 25, 58, kicked_high=False, shadowed=True)
            draw_boot_forward_fr(canvas, 34, 59, airborne=False, shadowed=False)
        elif lm == "down_r":
            draw_boot_tucked_fr(canvas, 26, 57)
            draw_boot_forward_fr(canvas, 32, 59, airborne=False, shadowed=False)
        elif lm == "pass_r":
            draw_boot_forward_fr(canvas, 30, 59, airborne=False, shadowed=False)
            draw_boot_tucked_fr(canvas, 33, 57)
        elif lm == "air_r":
            draw_boot_back_push_fr(canvas, 24, 56, kicked_high=True, shadowed=False)
            draw_boot_forward_fr(canvas, 36, 57, airborne=True, shadowed=True)
        elif lm == "contact_l":
            draw_boot_back_push_fr(canvas, 26, 58, kicked_high=False, shadowed=False)
            draw_boot_forward_fr(canvas, 35, 59, airborne=False, shadowed=True)
        elif lm == "down_l":
            draw_boot_tucked_fr(canvas, 27, 57)
            draw_boot_forward_fr(canvas, 31, 59, airborne=False, shadowed=True)
        elif lm == "pass_l":
            draw_boot_forward_fr(canvas, 29, 59, airborne=False, shadowed=True)
            draw_boot_tucked_fr(canvas, 33, 57)
        elif lm == "air_l":
            draw_boot_back_push_fr(canvas, 24, 56, kicked_high=True, shadowed=True)
            draw_boot_forward_fr(canvas, 36, 57, airborne=True, shadowed=False)

        # 4. Torso + Breastplate + Skirt (slight forward lean on upper half)
        torso_shifted = shift_layer(layers["torso"], 0, by)
        composite_over(canvas, torso_shifted)

        # Skirt flutter pixel accent on airborne / contact
        if lm in ("air_r", "air_l"):
            draw_pixels(canvas, [
                (26, 52 + by, COL_OUT), (27, 52 + by, COL_IVORY_MID),
                (25, 53 + by, COL_OUT), (26, 53 + by, COL_IVORY_SHD),
            ])

        # 5. Head + Face + Top Hair (leans +1px forward into the run!)
        head_shifted = shift_layer(layers["head"], hx, by)
        composite_over(canvas, head_shifted)

        # 6. Winged Kite Shield (foreground guard, opposing counter-swing!)
        sh_shifted = shift_layer(layers["shield"], sp["sh_dx"], by + sp["sh_dy"])
        composite_over(canvas, sh_shifted)

        # Clean outer 1px 4-C outline seal + prune any stray specks
        seal_outer_outline(canvas)
        prune_stray_components(canvas, min_pixels=12)
        frames.append(Image.fromarray(canvas, "RGBA"))

    return frames, [s["name"] for s in specs]


def build_run_br(base_br):
    layers = segment_br(base_br)

    # 8-frame run kinematics for BR (running away & right / top-right!)
    specs = [
        dict(by=0,  hx=1, hair_dx=-1, hair_dy=0,  sw_dx=-1, sw_dy=0,  sw_tilt=-1, sh_dx=1,  sh_dy=-1, leg_mode="contact_r"),
        dict(by=1,  hx=1, hair_dx=-1, hair_dy=-1, sw_dx=-1, sw_dy=1,  sw_tilt=-1, sh_dx=1,  sh_dy=0,  leg_mode="down_r"),
        dict(by=0,  hx=1, hair_dx=0,  hair_dy=0,  sw_dx=0,  sw_dy=0,  sw_tilt=0,  sh_dx=0,  sh_dy=0,  leg_mode="pass_r"),
        dict(by=-2, hx=1, hair_dx=-1, hair_dy=1,  sw_dx=1,  sw_dy=-1, sw_tilt=1,  sh_dx=-1, sh_dy=-2, leg_mode="air_r"),
        dict(by=0,  hx=1, hair_dx=1,  hair_dy=0,  sw_dx=1,  sw_dy=-1, sw_tilt=1,  sh_dx=-1, sh_dy=0,  leg_mode="contact_l"),
        dict(by=1,  hx=1, hair_dx=1,  hair_dy=-1, sw_dx=1,  sw_dy=0,  sw_tilt=1,  sh_dx=-1, sh_dy=1,  leg_mode="down_l"),
        dict(by=0,  hx=1, hair_dx=0,  hair_dy=0,  sw_dx=0,  sw_dy=0,  sw_tilt=0,  sh_dx=0,  sh_dy=0,  leg_mode="pass_l"),
        dict(by=-2, hx=1, hair_dx=-1, hair_dy=1,  sw_dx=-1, sw_dy=-1, sw_tilt=-1, sh_dx=1,  sh_dy=-2, leg_mode="air_l"),
    ]

    frames = []
    for sp in specs:
        canvas = np.zeros((CANVAS, CANVAS, 4), dtype=np.uint8)
        by = sp["by"]
        hx = sp["hx"]

        # 1. Left-hand shield peeking on viewer-left
        composite_over(canvas, shift_layer(layers["shield"], sp["sh_dx"], by + sp["sh_dy"]))

        # 2. Back-view running legs & kicking soles!
        lm = sp["leg_mode"]
        if lm == "contact_r":
            draw_boot_br_sole_kick(canvas, 24, 57)     # left foot kicking up toward viewer
            draw_boot_br_planted(canvas, 32, 59)       # right foot planted forward
        elif lm == "down_r":
            draw_boot_br_sole_kick(canvas, 25, 56)     # left foot tucked high
            draw_boot_br_planted(canvas, 31, 59)       # right foot absorbing weight
        elif lm == "pass_r":
            draw_boot_br_planted(canvas, 27, 58)
            draw_boot_br_planted(canvas, 31, 59)
        elif lm == "air_r":
            draw_boot_br_planted(canvas, 23, 56)       # left reaching forward-up
            draw_boot_br_sole_kick(canvas, 33, 57)     # right kicking back toward viewer!
        elif lm == "contact_l":
            draw_boot_br_planted(canvas, 24, 59)       # left foot planted
            draw_boot_br_sole_kick(canvas, 32, 57)     # right sole kicking up
        elif lm == "down_l":
            draw_boot_br_planted(canvas, 25, 59)       # left foot absorbing weight
            draw_boot_br_sole_kick(canvas, 31, 56)     # right foot tucked
        elif lm == "pass_l":
            draw_boot_br_planted(canvas, 25, 59)
            draw_boot_br_planted(canvas, 30, 58)
        elif lm == "air_l":
            draw_boot_br_sole_kick(canvas, 24, 57)     # left kicking back toward viewer!
            draw_boot_br_planted(canvas, 33, 56)       # right lunging forward-up

        # 3. Back armor & white/gold flaring skirt
        composite_over(canvas, shift_layer(layers["torso"], 0, by))

        # 4. Right-hand sword swinging dynamically on viewer-right
        sw_tilted = shear_sword_layer(layers["sword"], 37, 49, -sp["sw_tilt"])
        composite_over(canvas, shift_layer(sw_tilted, sp["sw_dx"], by + sp["sw_dy"]))

        # 5. Head + Navy Bow + Swaying Cascading Silver Back Hair!
        composite_over(canvas, shift_layer(layers["head_top"], hx, by))
        composite_over(canvas, shift_layer(layers["hair_tail"], sp["hair_dx"], by + sp["hair_dy"]))

        seal_outer_outline(canvas)
        prune_stray_components(canvas, min_pixels=12)
        frames.append(Image.fromarray(canvas, "RGBA"))

    return frames


# ---------------------------------------------------------------------------
# Bonus 4-Frame Subtle Breathing + Eye Blink Idle (for natural WASD stop/start)
# ---------------------------------------------------------------------------
def build_idle_4dir(base_fr, base_br):
    fr_layers = segment_fr(base_fr)
    br_layers = segment_br(base_br)

    # Restore static boots in base image for idle!
    fr_arr = np.array(base_fr.convert("RGBA"))
    br_arr = np.array(base_br.convert("RGBA"))

    def make_idle_fr():
        out = []
        # F0 neutral, F1 exhale (+1px upper body), F2 neutral, F3 eye blink!
        for fi in range(4):
            canvas = fr_arr.copy()
            if fi == 1:
                # Subtle 1px breathing bob of head + shield + sword
                canvas[:] = 0
                # Keep static legs from base
                canvas[54:, :] = fr_arr[54:, :]
                composite_over(canvas, shift_layer(fr_layers["hair_left"], 0, 1))
                composite_over(canvas, shift_layer(fr_layers["hair_right"], 0, 1))
                composite_over(canvas, shift_layer(fr_layers["sword"], 0, 1))
                composite_over(canvas, shift_layer(fr_layers["torso"], 0, 1))
                composite_over(canvas, shift_layer(fr_layers["head"], 0, 1))
                composite_over(canvas, shift_layer(fr_layers["shield"], 0, 1))
                seal_outer_outline(canvas)
            elif fi == 3:
                # Gentle 1-frame eye blink (replace sapphire eye pixels at y=33..34, x=28..36 with skin + dark lash!)
                for y in (33, 34):
                    for x in range(28, 37):
                        r, g, b, a = canvas[y, x]
                        if a >= 128 and (b > r + 8 or (r < 90 and g < 90 and b < 110)):
                            if y == 33:
                                canvas[y, x] = (238, 214, 188, 255)  # warm skin eyelid
                            else:
                                canvas[y, x] = COL_OUT               # closed lash line
            out.append(Image.fromarray(canvas, "RGBA"))
        return out

    def make_idle_br():
        out = []
        for fi in range(4):
            canvas = br_arr.copy()
            if fi == 1:
                canvas[:] = 0
                canvas[54:, :] = br_arr[54:, :]
                composite_over(canvas, shift_layer(br_layers["shield"], 0, 1))
                composite_over(canvas, shift_layer(br_layers["torso"], 0, 1))
                composite_over(canvas, shift_layer(br_layers["sword"], 0, 1))
                composite_over(canvas, shift_layer(br_layers["head_top"], 0, 1))
                composite_over(canvas, shift_layer(br_layers["hair_tail"], 0, 1))
                seal_outer_outline(canvas)
            out.append(Image.fromarray(canvas, "RGBA"))
        return out

    fr_f = make_idle_fr()
    br_f = make_idle_br()
    return {
        "front_right": fr_f,
        "front_left": [ImageOps.mirror(im) for im in fr_f],
        "back_right": br_f,
        "back_left": [ImageOps.mirror(im) for im in br_f],
    }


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
# Preview Sheet Builder (4 Dirs x 8 Frames at 3x NEAREST)
# ---------------------------------------------------------------------------
def build_preview_sheet(run_4dir, phase_names):
    zoom = 3
    cell = 48 * zoom   # Crop central 48x48 (x=8..56, y=14..62) so 35px sprite fills card cleanly!
    crop_box = (8, 14, 56, 62)
    pad = 16
    left_w = 138
    header_h = 84
    gap = 6
    row_h = cell + 20
    W = pad * 2 + left_w + 8 * cell + 7 * gap
    H = header_h + 4 * row_h + pad

    sheet = Image.new("RGBA", (W, H), (20, 18, 26, 255))
    dr = ImageDraw.Draw(sheet)
    f_title = get_font(22, bold=True)
    f_sub = get_font(13, bold=False)
    f_dir = get_font(15, bold=True)
    f_sm = get_font(12, bold=False)

    dr.text((pad, 14), "ASTELLA — 3번 수호기사 (시안 C · 35px) 달리기 애니메이션 8프레임 × 4방향", fill=(246, 238, 217, 255), font=f_title)
    dr.text((pad, 46), "8F 풀 스트라이드 사이클 (Contact → Down/Squash → Passing → Air × 2)  |  64×64 RGBA · 3× NEAREST · 권장 12 FPS", fill=(182, 176, 198, 255), font=f_sub)

    for fi, pn in enumerate(phase_names):
        cx = pad + left_w + fi * (cell + gap)
        dr.text((cx + 8, header_h - 20), pn, fill=(230, 198, 120, 255), font=f_sm)

    dir_meta = [
        ("front_right", "FR 정면-우", (230, 190, 88, 255)),
        ("front_left",  "FL 정면-좌", (122, 184, 240, 255)),
        ("back_right",  "BR 후면-우", (152, 214, 148, 255)),
        ("back_left",   "BL 후면-좌", (214, 148, 178, 255)),
    ]

    for ri, (dkey, dlabel, accent) in enumerate(dir_meta):
        ry = header_h + ri * row_h
        dr.rounded_rectangle([pad, ry, pad + left_w - 10, ry + cell], radius=8, fill=(31, 29, 40, 255), outline=(66, 60, 82, 255))
        dr.rounded_rectangle([pad + 10, ry + 14, pad + 16, ry + 42], radius=2, fill=accent)
        dr.text((pad + 24, ry + 18), dlabel, fill=(246, 238, 217, 255), font=f_dir)
        dr.text((pad + 24, ry + 50), "64×64 RGBA", fill=(170, 166, 186, 255), font=f_sm)
        dr.text((pad + 24, ry + 70), "8 Frames", fill=(170, 166, 186, 255), font=f_sm)
        dr.text((pad + 24, ry + 90), "Foot Y = 60", fill=(150, 146, 166, 255), font=f_sm)

        for fi, frame in enumerate(run_4dir[dkey]):
            cx = pad + left_w + fi * (cell + gap)
            is_air = fi in (3, 7)
            bg_col = (48, 44, 62, 255) if is_air else (40, 38, 50, 255)
            dr.rounded_rectangle([cx, ry, cx + cell, ry + cell], radius=6, fill=bg_col, outline=(70, 64, 88, 255))
            # Ground line reference at y=60 -> cropped y = 60 - 14 = 46 -> *3 = 138
            gy = ry + (FOOT_Y - crop_box[1]) * zoom
            dr.line([(cx + 10, gy), (cx + cell - 10, gy)], fill=(86, 78, 108, 255))
            sub = frame.crop(crop_box).resize((cell, cell), Image.Resampling.NEAREST)
            sheet.alpha_composite(sub, (cx, ry))

    out_path = os.path.join(ANIM_DIR, "Preview-GuardianC-Run-8F-Sheet.png")
    sheet.save(out_path, "PNG")
    return out_path


# ---------------------------------------------------------------------------
# Playable Boss-Arena Run Sandbox HTML (< 100 KB, Lossless WebP)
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
        "phases": ["F0 Contact R", "F1 Down R", "F2 Passing R", "F3 Air R", "F4 Contact L", "F5 Down L", "F6 Passing L", "F7 Air L"],
    }
    data_json = json.dumps(payload, ensure_ascii=False)

    html = f"""<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>Astella — 3번 수호기사 (시안 C · 35px) 달리기 애니메이션 샌드박스</title>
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
  <h1>Astella — 3번 수호기사 (시안 C · 35px) 달리기 애니메이션 샌드박스</h1>
  <p class="sub">
    <span class="kbd">W</span><span class="kbd">A</span><span class="kbd">S</span><span class="kbd">D</span> 또는 <span class="kbd">방향키</span>로 보스 석재 아레나를 직접 달릴 수 있습니다. (자동 순찰 모드 기본 ON · 1:1 실제 보스 스케일)
  </p>

  <div class="card">
    <div class="controls">
      <div class="grp" id="modeBtns"></div>
      <div class="grp" id="bossBtns"></div>
      <div class="grp" id="zoomBtns"></div>
      <button class="btn active" id="dustBtn">먼지 이펙트 ON</button>
      <button class="btn" id="pauseBtn">일시정지</button>
    </div>
    <div class="controls">
      <span class="lbl">속도 (FPS): <strong id="fpsVal">12</strong></span>
      <input type="range" id="fpsSlider" min="6" max="18" value="12" />
      <span class="lbl" style="margin-left:14px;">프레임 수동 확인: <strong id="frameVal">F0 Contact R</strong></span>
      <input type="range" id="frameSlider" min="0" max="7" value="0" />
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
  mode: "patrol",   // patrol | wasd | treadmill
  bossIdx: 0,
  zoom: 3,
  fps: 12,
  dust: true,
  paused: false,
  frame: 0,
  dir: 0,           // 0:FR, 1:FL, 2:BR, 3:BL
  px: 105, py: 98,  // hero world pos in 1:1 native pixel coords (arena 300x130)
  patrolT: 0,
  moving: true,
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
  dustList.push({{ x: x - vx * 4, y: y - 1, vx: -vx * 14 + (Math.random() - 0.5) * 8, vy: -8 - Math.random() * 8, life: 0.34, maxLife: 0.34, sz: 2 }});
}}

function drawStoneArena(ctx, w, h, z) {{
  const wallH = Math.floor(h * 0.30);
  ctx.fillStyle = "#1c1a26";
  ctx.fillRect(0, 0, w, wallH);
  for (let px = 18 * z; px < w; px += 64 * z) {{
    ctx.fillStyle = "#252233";
    ctx.fillRect(px, 0, 12 * z, wallH);
  }}
  ctx.fillStyle = "#3a3546";
  ctx.fillRect(0, wallH - 2 * z, w, 2 * z);
  const ts = 16 * z;
  const scrollX = (state.mode === "treadmill" && !state.paused) ? ((performance.now() * 0.06 * z) % ts) : 0;
  for (let gy = 0, y = wallH; y < h; gy++, y += ts) {{
    const xOff = ((gy % 2) ? (ts / 2) : 0) + scrollX;
    for (let gx = -1, x = -xOff; x < w + ts; gx++, x += ts) {{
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
      const spd = 68;
      state.px = Math.max(24, Math.min(aw - 24, state.px + vx * spd * dt));
      state.py = Math.max(minY, Math.min(maxY, state.py + vy * spd * dt));
      if (vy < -0.1) state.dir = (vx < 0) ? 3 : 2;
      else state.dir = (vx < 0) ? 1 : 0;
    }}
  }} else if (state.mode === "patrol") {{
    state.moving = true;
    state.patrolT += dt * 0.95;
    // Smooth figure-8 / oval sprint loop in front of & around the boss!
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
    state.px = aw * 0.33;
    state.py = ah - 22;
    vx = (state.dir === 1 || state.dir === 3) ? -1 : 1;
  }}

  // Advance animation frames
  const prevFrame = state.frame;
  if (!state.paused) {{
    const curFps = state.moving ? state.fps : 4;
    const maxF = state.moving ? 8 : 4;
    animAcc += dt * curFps;
    if (animAcc >= 1) {{
      state.frame = (state.frame + Math.floor(animAcc)) % maxF;
      animAcc %= 1;
    }}
    if (state.moving && state.frame !== prevFrame && (state.frame === 1 || state.frame === 5)) {{
      spawnDust(state.px, state.py, Math.sign(vx || 1));
    }}
  }}

  // Update dust particles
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
  const bossX = Math.floor((canvas.width / z) * 0.72);
  const bossY = Math.floor((canvas.height / z) - 20);

  // Depth-sort hero & boss by foot Y!
  const drawBoss = () => {{
    if (!bImg) return;
    drawShadow(ctx, bossX * z, bossY * z, Math.floor(boss.w * z * 0.28), Math.floor(5 * z));
    ctx.save();
    ctx.translate((bossX + boss.w / 2) * z, (bossY - boss.footY) * z);
    ctx.scale(-1, 1);
    ctx.drawImage(bImg, 0, 0, boss.w, boss.h, 0, 0, boss.w * z, boss.h * z);
    ctx.restore();
  }};

  const drawHero = () => {{
    const sheet = state.moving ? runImg : idleImg;
    if (!sheet) return;
    const f = state.moving ? (state.frame % 8) : (state.frame % 4);
    const airShrink = (state.moving && (f === 3 || f === 7)) ? 0.72 : 1.0;
    drawShadow(ctx, Math.floor(state.px * z), Math.floor(state.py * z), Math.floor(10 * z * airShrink), Math.floor(3.5 * z * airShrink));
    ctx.drawImage(
      sheet,
      f * 64, state.dir * 64, 64, 64,
      Math.floor((state.px - 32) * z),
      Math.floor((state.py - 60) * z),
      64 * z, 64 * z
    );
  }};

  // Dust particles
  for (const p of dustList) {{
    const alpha = Math.max(0, p.life / p.maxLife) * 0.75;
    ctx.fillStyle = "rgba(218,210,198," + alpha.toFixed(2) + ")";
    const s = Math.max(1, Math.round(p.sz * (p.life / p.maxLife))) * z;
    ctx.fillRect(Math.floor(p.x * z), Math.floor(p.y * z), s, s);
  }}

  if (state.py < bossY) {{ drawHero(); drawBoss(); }}
  else {{ drawBoss(); drawHero(); }}

  // Overlay HUD
  ctx.fillStyle = "rgba(18,16,24,0.75)";
  ctx.fillRect(10, 10, 440, 26);
  ctx.fillStyle = "#f6eed9";
  ctx.font = "12px 'Malgun Gothic', sans-serif";
  const fIdx = state.moving ? (state.frame % 8) : (state.frame % 4);
  const fTxt = state.moving ? DATA.phases[fIdx] : ("Idle F" + fIdx);
  ctx.fillText("3번 수호기사 (35px) · " + fTxt + "  |  " + boss.label + "  [" + z + "x]", 18, 27);

  // 4-Dir Sync Quad View
  const qc = document.getElementById("quadView");
  const qctx = qc.getContext("2d");
  qctx.imageSmoothingEnabled = false;
  qctx.fillStyle = "#1d1b28";
  qctx.fillRect(0, 0, qc.width, qc.height);
  const dLabels = ["FR 정면-우", "FL 정면-좌", "BR 후면-우", "BL 후면-좌"];
  const cw = qc.width / 4;
  const rf = state.frame % 8;
  for (let d = 0; d < 4; d++) {{
    const ox = d * cw;
    qctx.fillStyle = (d === state.dir) ? "#2e2a40" : "#232030";
    qctx.fillRect(ox + 6, 6, cw - 12, qc.height - 12);
    qctx.strokeStyle = (d === state.dir) ? "#e6be58" : "#3b3650";
    qctx.strokeRect(ox + 6, 6, cw - 12, qc.height - 12);
    // Ground line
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
  [["patrol", "자동 순찰"], ["wasd", "WASD 직접 조작"], ["treadmill", "러닝머신(제자리)"]].forEach(([k, lbl]) => {{
    const b = document.createElement("button");
    b.className = "btn" + (state.mode === k ? " active" : "");
    b.textContent = lbl;
    b.onclick = () => {{ state.mode = k; renderButtons(); }};
    mb.appendChild(b);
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


def main():
    os.makedirs(RUN_DIR, exist_ok=True)
    os.makedirs(IDLE_DIR, exist_ok=True)

    base_fr = Image.open(os.path.join(PROP_C_DIR, "guardian_c_front_right.png")).convert("RGBA")
    base_br = Image.open(os.path.join(PROP_C_DIR, "guardian_c_back_right.png")).convert("RGBA")

    print("[1/4] Synthesizing 8-frame 4-dir Run cycle for Proposal C (35px)...")
    run_fr, phase_names = build_run_fr(base_fr)
    run_fl = [ImageOps.mirror(im) for im in run_fr]
    run_br = build_run_br(base_br)
    run_bl = [ImageOps.mirror(im) for im in run_br]

    run_4dir = {
        "front_right": run_fr,
        "front_left": run_fl,
        "back_right": run_br,
        "back_left": run_bl,
    }

    # Save per-direction strips + individual frames + unified 512x256 sheet
    run_master = Image.new("RGBA", (CANVAS * 8, CANVAS * 4), (0, 0, 0, 0))
    for ri, d in enumerate(DIRS):
        strip = make_strip(run_4dir[d])
        strip.save(os.path.join(RUN_DIR, f"guardian_c_run_{d}_8f.png"), "PNG")
        run_master.paste(strip, (0, ri * CANVAS))
        fdir = os.path.join(RUN_DIR, d)
        os.makedirs(fdir, exist_ok=True)
        for fi, im in enumerate(run_4dir[d]):
            im.save(os.path.join(fdir, f"guardian_c_run_{d}_f{fi:02d}.png"), "PNG")
    run_master_path = os.path.join(RUN_DIR, "guardian_c_run_4dir_8f_sheet.png")
    run_master.save(run_master_path, "PNG")

    print("[2/4] Synthesizing bonus 4-frame Idle breathing+blink for WASD sandbox...")
    idle_4dir = build_idle_4dir(base_fr, base_br)
    idle_master = Image.new("RGBA", (CANVAS * 4, CANVAS * 4), (0, 0, 0, 0))
    for ri, d in enumerate(DIRS):
        strip = make_strip(idle_4dir[d])
        strip.save(os.path.join(IDLE_DIR, f"guardian_c_idle_{d}_4f.png"), "PNG")
        idle_master.paste(strip, (0, ri * CANVAS))
    idle_master.save(os.path.join(IDLE_DIR, "guardian_c_idle_4dir_4f_sheet.png"), "PNG")

    print("[3/4] Building 3x inspection preview sheet...")
    preview_path = build_preview_sheet(run_4dir, phase_names)

    print("[4/4] Building playable Boss-Arena HTML sandbox...")
    bosses = {k: Image.open(p).convert("RGBA") for k, p in BOSS_FILES.items()}
    html_path = build_html_sandbox(run_master, idle_master, bosses)
    kb = os.path.getsize(html_path) / 1024.0

    print("\n=== BUILD COMPLETE ===")
    print(f"  Run Master Sheet: {run_master_path} (512x256, 8F x 4Dir)")
    print(f"  Preview Sheet:    {preview_path}")
    print(f"  HTML Sandbox:     {html_path} ({kb:.1f} KB)")


if __name__ == "__main__":
    main()
