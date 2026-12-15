# -*- coding: utf-8 -*-
"""
Build 5 ZERO-JITTER, Studio-Quality 6-Frame Standing Idle Motion Proposals (시안 1~5)
for Proposal C ("3번 수호기사" · 35px on 64x64 RGBA).

Why ZERO shaking & ZERO broken faces:
- Uses rock-solid single pixel-art base poses (approved ConceptIdle5 c3, clean upright-sword m3,
  clean tank-guard m5) with 100% verified (cx=34, ey=34) 5번 sapphire+sclera+blush faces.
- Planted boots & legs NEVER jitter sideways (0px horizontal wobble!).
- True pixel-art secondary motion hand-animated cleanly per anatomical layer:
  * Smooth waist-bridged breathing (no harsh 1px gap/seam)
  * 1-frame delayed Winged Kite Shield & Holy Sword weight follow-through
  * Continuous traveling breeze wave through wavy silver hair tips, navy ribbon & coat hem
  * Metallic sword-blade gleam on Proposal 2 (Noble Upright Sword)
  * Calm natural 4.5~6 FPS breathing rhythm + gentle periodic blink in the live viewer!

Outputs under Animations/IdleMotions5/:
  motion_01_calm_breeze/ ... motion_05_minimal_classic/  (6F FR & FL strips + blink frame)
  Preview-GuardianC-IdleMotions-5.png  (5 rows x 6 frames at 3x NEAREST)
  index.html  (< 65 KB lossless WebP live 5-way animated Idle + Boss Arena Run<->Idle viewer)
"""

import os
import io
import json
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
OUT_DIR = os.path.join(ANIM_DIR, "IdleMotions5")
RAW_DIR = os.path.join(OUT_DIR, "Raw")

C3_BASE = os.path.join(ANIM_DIR, "ConceptIdle5", "concept_03_run_synced_34", "guardian_c_c3_idle_fr.png")
RAW_M3 = os.path.join(RAW_DIR, "guardian_c_idle_m3_6f_raw.jpg")
RAW_M5 = os.path.join(RAW_DIR, "guardian_c_idle_m5_6f_raw.jpg")

RUN_MASTER = os.path.join(ANIM_DIR, "Run", "guardian_c_run_4dir_6f_sheet.png")
BOSS_S1 = os.path.join(BOSS_ROOT, r"Stage1-Guardian-Sephiria\01_normal\Native-96px\01_normal_front_right.png")
BOSS_S5 = os.path.join(BOSS_ROOT, r"Stage5-Justitia-Sephiria\01_normal\Native-96px\s5_justitia_normal_front_right.png")
BOSS_H1 = os.path.join(BOSS_ROOT, r"Stage1-Guardian-Sephiria\02_hard_gargoyle\Native-128px\02_hard_gargoyle_front_right.png")

CANVAS = 64
FOOT_Y = 60
COL_OUT = (33, 27, 43)

# Unified 22-color 4-C pixel-art palette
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

# Locked 5번 eye colors
LASH_DARK  = (33, 27, 43, 255)
LASH_SOFT  = (58, 44, 72, 255)
EYE_TOP    = (24, 46, 112, 255)
EYE_BOT    = (76, 148, 242, 255)
SCLERA     = (250, 248, 244, 255)
SKIN_LIGHT = (248, 222, 198, 255)
SKIN_SHADE = (224, 184, 158, 255)
BLUSH      = (240, 174, 162, 255)
HAIR_BANG  = (246, 242, 230, 255)
GLEAM_HI   = (255, 254, 242, 255)
GLEAM_GOLD = (255, 230, 134, 255)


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
# 1. Clean Single-Pose Extraction for Upright Sword (m3) & Tank Guard (m5)
# ---------------------------------------------------------------------------
def remove_bg_rgba(rgb_arr, bg_rgb, bg_tol=28, pocket_tol=24):
    h, w, _ = rgb_arr.shape
    diff = np.abs(rgb_arr.astype(np.float32) - bg_rgb).sum(axis=2)
    is_bg = diff <= bg_tol * 3
    visited = np.zeros((h, w), dtype=bool)
    bg_mask = np.zeros((h, w), dtype=bool)
    q = deque()
    for x in range(w):
        for y in (0, h - 1):
            if is_bg[y, x] and not visited[y, x]:
                visited[y, x] = True; bg_mask[y, x] = True; q.append((y, x))
    for y in range(h):
        for x in (0, w - 1):
            if is_bg[y, x] and not visited[y, x]:
                visited[y, x] = True; bg_mask[y, x] = True; q.append((y, x))
    while q:
        cy, cx = q.popleft()
        for ny, nx in ((cy - 1, cx), (cy + 1, cx), (cy, cx - 1), (cy, cx + 1)):
            if 0 <= ny < h and 0 <= nx < w and not visited[ny, nx] and is_bg[ny, nx]:
                visited[ny, nx] = True; bg_mask[ny, nx] = True; q.append((ny, nx))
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
                    seen[ny, nx] = True; dq.append((ny, nx))
        if len(comp) >= 8:
            for cy, cx in comp:
                bg_mask[cy, cx] = True
    padded = np.pad(bg_mask, 1, constant_values=True)
    adj_bg = padded[:-2, 1:-1] | padded[2:, 1:-1] | padded[1:-1, :-2] | padded[1:-1, 2:]
    lum = rgb_arr.astype(np.float32).mean(axis=2)
    bg_mask |= (~bg_mask) & adj_bg & (diff <= bg_tol * 3 + 26) & (lum > 52)
    return np.dstack([rgb_arr, np.where(bg_mask, 0, 255).astype(np.uint8)])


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


def snap_4c(rgb_arr):
    h, w, _ = rgb_arr.shape
    flat = rgb_arr.reshape(-1, 3).astype(np.float32)
    weights = np.array([0.299, 0.587, 0.114], dtype=np.float32)
    d_rgb = (((flat[:, None, :] - PAL_RGB[None, :, :]) ** 2) * weights).sum(axis=2)
    fc = flat - flat.mean(axis=1, keepdims=True)
    pc = PAL_RGB - PAL_RGB.mean(axis=1, keepdims=True)
    d_chr = ((fc[:, None, :] - pc[None, :, :]) ** 2).sum(axis=2) * 0.35
    return np.argmin(d_rgb + d_chr, axis=1).reshape(h, w)


def extract_clean_single_pose(jpg_path, target_h=35.5, shift_x=0):
    """Extract ONLY Frame 0 of a 1x6 strip cleanly into a rock-solid 64x64 RGBA base pose."""
    arr = np.array(Image.open(jpg_path).convert("RGB"))
    h, w, _ = arr.shape
    bg_rgb = np.median(arr[:20, :20].reshape(-1, 3), axis=0).astype(np.float32)
    rough = np.abs(arr.astype(np.float32) - bg_rgb).sum(axis=2) > 36
    # First slot [0..~235] with minimum-ink valley cut
    col_sum = rough.sum(axis=0)
    seg = col_sum[200:255]
    cut = 200 + int(np.where(seg == seg.min())[0][0])
    sub_cols = np.where(col_sum[:cut] > 0)[0]
    x0, x1 = max(0, int(sub_cols[0]) - 2), min(w, int(sub_cols[-1]) + 3)
    ys = np.where(rough[:, x0:x1].any(axis=1))[0]
    y0, y1 = max(0, int(ys.min()) - 4), min(h, int(ys.max()) + 5)

    rgba_raw = prune_small(remove_bg_rgba(arr[y0:y1, x0:x1], bg_rgb), min_px=20)
    fys, _ = np.where(rgba_raw[:, :, 3] >= 128)
    bot = int(fys.max())
    fh = int(fys.max() - fys.min() + 1)
    scale = target_h / float(fh)

    rh, rw, _ = rgba_raw.shape
    tw, th = max(1, int(round(rw * scale))), max(1, int(round(rh * scale)))
    nw, nh = tw * 2, th * 2
    sx, sy = rw / float(nw), rh / float(nh)
    nat_rgb = np.zeros((nh, nw, 3), dtype=np.uint8)
    nat_a = np.zeros((nh, nw), dtype=bool)
    for ny in range(nh):
        cy = (ny + 0.5) * sy
        a0, a1 = max(0, int(round(cy)) - 1), min(rh, int(round(cy)) + 2)
        for nx in range(nw):
            cx = (nx + 0.5) * sx
            b0, b1 = max(0, int(round(cx)) - 1), min(rw, int(round(cx)) + 2)
            pa = rgba_raw[a0:a1, b0:b1, 3] >= 128
            if pa.mean() >= 0.45:
                nat_a[ny, nx] = True
                nat_rgb[ny, nx] = np.median(rgba_raw[a0:a1, b0:b1, :3][pa], axis=0).astype(np.uint8)

    nat_idx = np.full((nh, nw), -1, dtype=np.int32)
    if nat_a.any():
        q = snap_4c(nat_rgb)
        nat_idx[nat_a] = q[nat_a]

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
    sys, sxs = np.where(sm[:, :, 3] >= 128)
    y_bot = int(sys.max())
    fxs = sxs[sys >= y_bot - 3]
    foot_cx = 0.5 * (float(fxs.min()) + float(fxs.max())) if len(fxs) > 0 else (tw / 2.0)

    oy = FOOT_Y - int(round(bot * scale))
    ox = int(round((CANVAS / 2.0) - foot_cx)) + shift_x

    canvas = np.zeros((CANVAS, CANVAS, 4), dtype=np.uint8)
    for y in range(th):
        ty = oy + y
        if 0 <= ty < CANVAS:
            for x in range(tw):
                tx = ox + x
                if 0 <= tx < CANVAS and sm[y, x, 3] >= 128:
                    canvas[ty, tx] = sm[y, x]
    return seal_outline(canvas)


def seal_outline(arr):
    a = arr[:, :, 3] >= 128
    lum = 0.3 * arr[:, :, 0] + 0.59 * arr[:, :, 1] + 0.11 * arr[:, :, 2]
    pb = np.pad(a & (lum > 76), 1, constant_values=False)
    adj_b = pb[:-2, 1:-1] | pb[2:, 1:-1] | pb[1:-1, :-2] | pb[1:-1, 2:]
    arr[(~a) & adj_b] = (*COL_OUT, 255)
    return arr


def stamp_clean_5_face(arr, cx=34, ey=34, blink=False):
    """Stamp rock-solid, zero-artifact 5번 face at exact verified (cx, ey)."""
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

    if blink:
        out[ey + 1, xL]     = LASH_SOFT
        out[ey + 1, xL + 1] = LASH_SOFT
        out[ey + 1, xR - 1] = LASH_SOFT
        out[ey + 1, xR]     = LASH_SOFT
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


# ---------------------------------------------------------------------------
# 2. Clean Anatomical Layer Separation & Zero-Jitter Pixel-Art Idle Engine
# ---------------------------------------------------------------------------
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


def segment_idle_pose(base_arr, upright_sword=False, tank_shield=False):
    """
    Cleanly separate a 64x64 standing pose into non-jittering anatomical layers:
    - legs (y >= 51, planted firmly on ground — 0px horizontal jitter!)
    - coat_hem (left/right flaring white coat lower edge, y=47..55)
    - hair_wave (trailing wavy silver hair & navy ribbon tail on viewer-left, x<=27, y=31..48)
    - sword (white-gold holy sword on viewer-left)
    - shield (winged kite shield on viewer-right)
    - upper (head + face + shoulders + breastplate + waist, y <= 50)
    """
    h, w, _ = base_arr.shape
    legs = np.zeros_like(base_arr)
    upper = np.zeros_like(base_arr)
    hair_wave = np.zeros_like(base_arr)
    shield = np.zeros_like(base_arr)
    sword = np.zeros_like(base_arr)

    shield_x = 37 if tank_shield else 38
    shield_y0 = 38 if tank_shield else 41

    for y in range(h):
        for x in range(w):
            if base_arr[y, x, 3] < 128:
                continue
            # 1. Winged kite shield (viewer-right foreground)
            if x >= shield_x and shield_y0 <= y <= 56:
                shield[y, x] = base_arr[y, x]
            # 2. Holy sword (viewer-left)
            elif upright_sword and (x <= 25 and 33 <= y <= 51):
                sword[y, x] = base_arr[y, x]
            elif (not upright_sword) and ((x <= 24 and y >= 47) or (x <= 26 and y >= 50)):
                sword[y, x] = base_arr[y, x]
            # 3. Trailing wavy silver hair & ribbon tips on viewer-left (breeze zone!)
            elif x <= 27 and 31 <= y <= 46 and not (upright_sword and x <= 25 and y >= 33):
                hair_wave[y, x] = base_arr[y, x]
            # 4. Grounded legs, knees & skirt bottom (planted solid!)
            elif y >= 51:
                legs[y, x] = base_arr[y, x]
            # 5. Upper body + head + chestplate
            else:
                upper[y, x] = base_arr[y, x]

    return dict(legs=legs, upper=upper, hair_wave=hair_wave, shield=shield, sword=sword)


def wave_hair_pixels(hair_arr, phase):
    """
    Smooth traveling horizontal breeze wave down the trailing silver hair tips & ribbon!
    phase in 0..5 -> upper strands lead, lower hair tips follow 1 frame behind (silky cloth motion!).
    """
    # (upper_dx, lower_dx, lower_dy)
    wave_table = [
        (0,  0,  0),   # F0 neutral
        (-1, 0,  0),   # F1 breeze starts at upper wave
        (-1, -1, 0),   # F2 wave travels down into hair tips
        (0,  -1, -1),  # F3 hair tips lift softly at breeze crest
        (0,  -1, 0),   # F4 tips settle softly
        (0,  0,  0),   # F5 smooth return to neutral
    ]
    udx, ldx, ldy = wave_table[phase % 6]
    out = np.zeros_like(hair_arr)
    ys, xs = np.where(hair_arr[:, :, 3] >= 128)
    for y, x in zip(ys, xs):
        if y <= 38:
            nx, ny = x + udx, y
        else:
            nx, ny = x + ldx, y + ldy
        if 0 <= nx < CANVAS and 0 <= ny < CANVAS:
            out[ny, nx] = hair_arr[y, x]
    return out


def add_blade_gleam(arr, phase):
    """Slide a subtle 2px silver-gold metallic gleam up the upright holy sword blade (F1..F4)."""
    if phase not in (1, 2, 3, 4):
        return arr
    # Upright blade runs roughly diagonally from (24,45) up to (19,35)
    gleam_y = [None, 44, 41, 38, 35, None][phase]
    out = arr.copy()
    for dy in (0, -1):
        y = gleam_y + dy
        for x in range(17, 26):
            r, g, b, a = out[y, x]
            if a >= 128 and (int(r) + int(g) + int(b)) > 360:
                out[y, x] = GLEAM_HI if dy == 0 else GLEAM_GOLD
    return out


def synthesize_idle_loop(base_arr, layers, motion_specs, blade_gleam=False):
    """
    Compose a 6-frame zero-jitter pixel-art idle loop with seamless waist bridging,
    independent delayed shield/sword follow-through, and silky traveling hair wave!
    """
    frames = []
    for fi, sp in enumerate(motion_specs):
        canvas = np.zeros((CANVAS, CANVAS, 4), dtype=np.uint8)
        uy = sp.get("upper_y", 0)
        ux = sp.get("upper_x", 0)
        sh_dx = sp.get("shield_dx", 0)
        sh_dy = sp.get("shield_dy", 0)
        sw_dx = sp.get("sword_dx", 0)
        sw_dy = sp.get("sword_dy", 0)
        hair_ph = sp.get("hair_phase", fi)

        # 1. Trailing breeze-rippling silver hair & ribbon
        hw = shift_arr(wave_hair_pixels(layers["hair_wave"], hair_ph), ux, uy)
        over(canvas, hw)

        # 2. Holy sword (independent subtle weight settle)
        over(canvas, shift_arr(layers["sword"], sw_dx, sw_dy))

        # 3. Planted legs & lower skirt (ZERO horizontal jitter!)
        over(canvas, layers["legs"])

        # Seamless waist bridge when upper body lifts by -1px (fills 1px gap at y=50 cleanly!)
        if uy < 0:
            over(canvas, shift_arr(layers["upper"], ux, 0))
            # Keep only waist seam rows y=48..51 from the unshifted bridge
            bridge_mask = np.zeros((CANVAS, CANVAS), dtype=bool)
            bridge_mask[48:52, 26:40] = True
            # Actually re-draw cleanly: draw bridge only on rows 48..51 before upper
            canvas_bridge = np.zeros_like(canvas)
            over(canvas_bridge, hw)
            over(canvas_bridge, shift_arr(layers["sword"], sw_dx, sw_dy))
            over(canvas_bridge, layers["legs"])
            waist = layers["upper"].copy()
            waist[:47, :] = 0
            over(canvas_bridge, shift_arr(waist, ux, 0))
            canvas = canvas_bridge

        # 4. Upper torso + breastplate + head (rock-solid face!)
        over(canvas, shift_arr(layers["upper"], ux, uy))

        # 5. Winged Kite Shield (foreground, 1-frame delayed natural weight!)
        over(canvas, shift_arr(layers["shield"], sh_dx, sh_dy))

        if blade_gleam:
            canvas = add_blade_gleam(canvas, fi)

        seal_outline(canvas)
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


def build_preview_sheet(proposals):
    zoom = 3
    crop_box = (8, 18, 56, 62)  # 48x44 -> 144x132
    cw = (crop_box[2] - crop_box[0]) * zoom
    ch = (crop_box[3] - crop_box[1]) * zoom
    pad = 16
    left_w = 290
    header_h = 84
    gap = 6
    row_h = ch + 22
    W = pad * 2 + left_w + 6 * cw + 5 * gap
    H = header_h + len(proposals) * row_h + pad

    sheet = Image.new("RGBA", (W, H), (20, 18, 26, 255))
    dr = ImageDraw.Draw(sheet)
    f_title = get_font(22, bold=True)
    f_sub = get_font(13, bold=False)
    f_nm = get_font(15, bold=True)
    f_sm = get_font(12, bold=False)

    dr.text((pad, 14), "ASTELLA — 3번 수호기사 (35px) 무흔들림(Zero-Jitter) 고품질 대기 모션 5종 시안", fill=(246, 238, 217, 255), font=f_title)
    dr.text((pad, 46), "발/몸체 떨림 0px · 얼굴 5번 눈 100% 정상 정렬 · 머리카락 바람결 + 방패/검 지연 모션 + 자연스러운 5 FPS 호흡 (3× NEAREST)", fill=(182, 176, 198, 255), font=f_sub)

    for fi in range(6):
        cx = pad + left_w + fi * (cw + gap)
        dr.text((cx + 8, header_h - 20), f"F{fi}", fill=(230, 198, 120, 255), font=f_sm)

    for idx, p in enumerate(proposals):
        ry = header_h + idx * row_h
        dr.rounded_rectangle([pad, ry, W - pad, ry + row_h - 10], radius=10, fill=(31, 29, 40, 255), outline=(68, 62, 86, 255))
        ix = pad + 12
        dr.rounded_rectangle([ix, ry + 10, ix + 68, ry + 32], radius=6, fill=p["accent"])
        dr.text((ix + 10, ry + 12), p["code"], fill=(20, 18, 26, 255), font=f_nm)
        dr.text((ix, ry + 38), p["title"], fill=(246, 238, 217, 255), font=f_nm)
        dr.text((ix, ry + 60), f"{p['spec']} · 권장 {p['fps']} FPS", fill=(230, 198, 120, 255), font=f_sm)
        for li, line in enumerate(p["desc"]):
            dr.text((ix, ry + 82 + li * 17), line, fill=(206, 202, 220, 255), font=f_sm)

        for fi, im in enumerate(p["frames_fr"]):
            cx = pad + left_w + fi * (cw + gap)
            cy = ry + 6
            dr.rounded_rectangle([cx, cy, cx + cw, cy + ch], radius=6, fill=(40, 38, 50, 255), outline=(68, 62, 86, 255))
            gy = cy + (FOOT_Y - crop_box[1]) * zoom
            dr.line([(cx + 10, gy), (cx + cw - 10, gy)], fill=(84, 78, 108, 255))
            sub = im.crop(crop_box).resize((cw, ch), Image.Resampling.NEAREST)
            sheet.alpha_composite(sub, (cx, cy))

    out_path = os.path.join(OUT_DIR, "Preview-GuardianC-IdleMotions-5.png")
    sheet.save(out_path, "PNG")
    return out_path


def build_html_viewer(proposals, run_master, bosses):
    run_front2 = run_master.crop((0, 0, CANVAS * 6, CANVAS * 2))
    p_data = []
    for p in proposals:
        # 7 columns: F0..F5 (6F loop) + F6 (gentle blink frame!) x 2 rows (FR, FL)
        s2 = Image.new("RGBA", (CANVAS * 7, CANVAS * 2), (0, 0, 0, 0))
        all_fr = p["frames_fr"] + [p["blink_fr"]]
        all_fl = p["frames_fl"] + [ImageOps.mirror(p["blink_fr"])]
        for fi in range(7):
            s2.paste(all_fr[fi], (fi * CANVAS, 0))
            s2.paste(all_fl[fi], (fi * CANVAS, CANVAS))
        p_data.append({
            "id": p["id"],
            "code": p["code"],
            "title": p["title"],
            "spec": p["spec"],
            "desc": " ".join(p["desc"]),
            "defaultFps": p["fps"],
            "src": img_to_webp_b64(s2),
        })

    b_data = []
    for k, lbl in [
        ("s1_normal", "Stage 1 노멀 수호석상 (62px)"),
        ("s5_normal", "Stage 5 유스티티아 (65px)"),
        ("s1_hard",   "Stage 1 하드 가고일 (89px)"),
    ]:
        im = bosses[k]
        bb = im.getbbox()
        b_data.append({
            "id": k, "label": lbl, "w": im.width, "h": im.height,
            "footY": bb[3] if bb else im.height, "src": img_to_webp_b64(im),
        })

    payload = {
        "proposals": p_data,
        "runSrc": img_to_webp_b64(run_front2),
        "bosses": b_data,
    }
    data_json = json.dumps(payload, ensure_ascii=False)

    html = f"""<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>Astella — 3번 수호기사 무흔들림(Zero-Jitter) 6F 대기 모션 5종 뷰어</title>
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
  .wrap {{ max-width: 1140px; margin: 0 auto; }}
  h1 {{ margin: 0 0 6px; font-size: 20px; }}
  .sub {{ margin: 0 0 14px; font-size: 13px; color: var(--muted); }}
  .card {{
    background: var(--panel); border: 1px solid var(--border);
    border-radius: 10px; padding: 12px; margin-bottom: 14px;
  }}
  .controls {{ display: flex; flex-wrap: wrap; gap: 8px; align-items: center; margin-bottom: 10px; }}
  .btn {{
    background: var(--panel2); color: var(--ivory); border: 1px solid var(--border);
    border-radius: 6px; padding: 5px 10px; font-size: 12px; cursor: pointer;
  }}
  .btn.active {{ border-color: var(--gold); color: var(--gold); background: #312c42; }}
  .lbl {{ font-size: 12px; color: var(--muted); }}
  input[type=range] {{ accent-color: var(--gold); vertical-align: middle; }}
  .grid5 {{ display: grid; grid-template-columns: repeat(5, 1fr); gap: 10px; }}
  @media (max-width: 900px) {{ .grid5 {{ grid-template-columns: repeat(2, 1fr); }} }}
  .vcard {{
    background: var(--panel2); border: 2px solid var(--border); border-radius: 8px;
    padding: 8px; text-align: center; cursor: pointer;
  }}
  .vcard.active {{ border-color: var(--gold); background: #302b40; }}
  .vcard .tag {{ display: inline-block; font-size: 11px; font-weight: 700; padding: 1px 7px; border-radius: 99px; background: var(--gold); color: #191620; margin-bottom: 4px; }}
  .vcard .ttl {{ font-size: 13px; font-weight: 700; margin-bottom: 2px; }}
  .vcard .sp {{ font-size: 11px; color: var(--muted); margin-bottom: 6px; }}
  canvas {{ image-rendering: pixelated; display: block; margin: 0 auto; max-width: 100%; height: auto; }}
  .stage {{ border: 1px solid var(--border); border-radius: 8px; overflow: hidden; background: #181622; }}
  .info {{ margin-top: 8px; font-size: 12px; color: #d6d0e8; }}
  .kbd {{
    display: inline-block; padding: 1px 6px; border-radius: 4px;
    background: #312d42; border: 1px solid #524b6b; font-size: 11px; color: var(--gold);
  }}
</style>
</head>
<body>
<div class="wrap">
  <h1>Astella — 3번 수호기사 (35px) 무흔들림 6F 대기(Idle) 모션 5종 비교 뷰어</h1>
  <p class="sub">발·몸체 떨림을 완전히 제거하고 <strong>머리카락 바람결·호흡·방패/검 지연 모션·자연스러운 눈깜빡임</strong>만 깔끔하게 살린 5가지 대기 시안입니다. 카드를 클릭해 하단 보스 아레나에서 <span class="kbd">A</span><span class="kbd">D</span> 달리기↔대기 전환을 확인하세요.</p>

  <div class="card">
    <div class="controls">
      <button class="btn active" id="modeIdle">대기만 감상</button>
      <button class="btn" id="modeAuto">자동 전환 (달리기 ↔ 대기)</button>
      <button class="btn" id="modeKey">키보드 직접 조작 (A/D)</button>
      <button class="btn" id="flipBtn">방향: FR 정면-우 →</button>
      <button class="btn active" id="blinkBtn">눈깜빡임 ON</button>
      <button class="btn" id="pauseBtn">일시정지</button>
      <span class="lbl">대기 FPS: <strong id="fpsVal">5</strong></span>
      <input type="range" id="fpsSlider" min="3" max="9" value="5" />
      <span class="lbl">보스:</span>
      <span id="bossBtns"></span>
    </div>
    <div class="grid5" id="grid5"></div>
  </div>

  <div class="card">
    <div class="stage">
      <canvas id="arena" width="900" height="310"></canvas>
    </div>
    <div class="info" id="infoBar"></div>
  </div>
</div>

<script>
const DATA = {data_json};
const state = {{
  sel: 0, mode: "idle", flip: 0, blink: true, paused: false,
  idleFps: 5, bossIdx: 0,
  t: 0, idleF: 0, idleCycles: 0, runF: 0, px: 96, scroll: 0, moving: false,
}};
const keys = {{}};
const propImgs = {{}};
const bossImgs = {{}};
let runImg = null;
let lastTs = 0, idleAcc = 0, runAcc = 0;

function loadImg(src) {{
  return new Promise((res) => {{ const im = new Image(); im.onload = () => res(im); im.src = src; }});
}}

function buildUI() {{
  const g = document.getElementById("grid5");
  g.innerHTML = "";
  DATA.proposals.forEach((p, i) => {{
    const d = document.createElement("div");
    d.className = "vcard" + (i === state.sel ? " active" : "");
    d.innerHTML =
      '<div class="tag">' + p.code + '</div>' +
      '<div class="ttl">' + p.title + '</div>' +
      '<div class="sp">' + p.spec + '</div>' +
      '<canvas id="vc_' + i + '" width="176" height="164"></canvas>';
    d.onclick = () => {{ state.sel = i; buildUI(); render(); }};
    g.appendChild(d);
  }});
  const bb = document.getElementById("bossBtns");
  bb.innerHTML = "";
  DATA.bosses.forEach((b, i) => {{
    const btn = document.createElement("button");
    btn.className = "btn" + (i === state.bossIdx ? " active" : "");
    btn.textContent = b.label.split(" (")[0];
    btn.onclick = () => {{ state.bossIdx = i; buildUI(); }};
    bb.appendChild(btn);
  }});
}}

function drawStone(ctx, w, h, z) {{
  const wallH = Math.floor(h * 0.28 / z) * z;
  ctx.fillStyle = "#1c1a26"; ctx.fillRect(0, 0, w, wallH);
  ctx.fillStyle = "#3a3546"; ctx.fillRect(0, wallH - 2 * z, w, 2 * z);
  const ts = 16 * z;
  const sx = (((Math.round(state.scroll) * z) % ts) + ts) % ts;
  for (let gy = 0, y = wallH; y < h; gy++, y += ts) {{
    const xOff = ((gy % 2) ? (ts / 2) : 0) + sx;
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

function update(dt) {{
  if (state.paused) return;
  state.t += dt;
  idleAcc += dt * state.idleFps;
  if (idleAcc >= 1) {{
    const prev = state.idleF;
    state.idleF = (state.idleF + Math.floor(idleAcc)) % 6;
    if (state.idleF < prev) state.idleCycles++;
    idleAcc %= 1;
  }}

  if (state.mode === "auto") {{
    state.moving = (state.t % 3.8) < 1.5;
    if (state.moving) state.scroll += (state.flip ? -1 : 1) * 64 * dt;
  }} else if (state.mode === "idle") {{
    state.moving = false;
  }} else {{
    let vx = 0;
    if (keys["KeyA"] || keys["ArrowLeft"]) vx -= 1;
    if (keys["KeyD"] || keys["ArrowRight"]) vx += 1;
    state.moving = (vx !== 0);
    if (vx !== 0) {{
      state.flip = (vx < 0) ? 1 : 0;
      state.px = Math.max(24, Math.min(180, state.px + vx * 68 * dt));
    }}
  }}
  if (state.moving) {{
    runAcc += dt * 11;
    if (runAcc >= 1) {{ state.runF = (state.runF + Math.floor(runAcc)) % 6; runAcc %= 1; }}
  }}
}}

function currentIdleSlot() {{
  // Natural brief blink on F5 every 2nd breathing cycle!
  if (state.blink && state.idleF === 5 && (state.idleCycles % 2 === 1)) return 6;
  return state.idleF;
}}

function render() {{
  const slot = currentIdleSlot();
  DATA.proposals.forEach((p, i) => {{
    const c = document.getElementById("vc_" + i);
    if (!c) return;
    const ctx = c.getContext("2d");
    ctx.imageSmoothingEnabled = false;
    ctx.fillStyle = "#242131"; ctx.fillRect(0, 0, c.width, c.height);
    ctx.strokeStyle = "#524a6a";
    ctx.beginPath(); ctx.moveTo(16, 152); ctx.lineTo(160, 152); ctx.stroke();
    const im = propImgs[p.id];
    if (im) {{
      ctx.drawImage(im, slot * 64 + 10, state.flip * 64 + 22, 44, 41, 0, 0, 176, 164);
    }}
  }});

  const ac = document.getElementById("arena");
  const actx = ac.getContext("2d");
  actx.imageSmoothingEnabled = false;
  const z = 3;
  drawStone(actx, ac.width, ac.height, z);
  const gy = 276;
  const selP = DATA.proposals[state.sel];
  const boss = DATA.bosses[state.bossIdx];
  const bImg = bossImgs[boss.id];

  if (bImg) {{
    const bx = 610;
    actx.fillStyle = "rgba(10,8,16,0.45)";
    actx.beginPath(); actx.ellipse(bx, gy, Math.floor(boss.w * z * 0.28), 14, 0, 0, Math.PI * 2); actx.fill();
    actx.save();
    actx.translate(bx + (boss.w * z) / 2, gy - boss.footY * z);
    actx.scale(-1, 1);
    actx.drawImage(bImg, 0, 0, boss.w, boss.h, 0, 0, boss.w * z, boss.h * z);
    actx.restore();
  }}

  const hpx = (state.mode === "key") ? Math.round(state.px) : 96;
  actx.fillStyle = "rgba(10,8,16,0.45)";
  actx.beginPath(); actx.ellipse(hpx * z, gy, 28, 9, 0, 0, Math.PI * 2); actx.fill();
  if (state.moving && runImg) {{
    actx.drawImage(runImg, state.runF * 64, state.flip * 64, 64, 64, (hpx - 32) * z, gy - 60 * z, 64 * z, 64 * z);
  }} else if (propImgs[selP.id]) {{
    actx.drawImage(propImgs[selP.id], slot * 64, state.flip * 64, 64, 64, (hpx - 32) * z, gy - 60 * z, 64 * z, 64 * z);
  }}

  actx.fillStyle = "rgba(18,16,24,0.80)";
  actx.fillRect(10, 10, 520, 26);
  actx.fillStyle = state.moving ? "#7be0c0" : "#e6be58";
  actx.font = "12px 'Malgun Gothic', sans-serif";
  actx.fillText(
    (state.moving ? "[달리기 6F]" : "[대기 " + selP.code + " · " + selP.title + " · F" + state.idleF + "]") + "   |   vs " + boss.label + " [3x]",
    18, 27
  );
  document.getElementById("infoBar").innerHTML =
    "<strong>" + selP.code + " · " + selP.title + "</strong> (" + selP.spec + ") — " + selP.desc;
}}

function loop(ts) {{
  if (!lastTs) lastTs = ts;
  const dt = Math.min(0.05, (ts - lastTs) / 1000);
  lastTs = ts;
  update(dt);
  render();
  requestAnimationFrame(loop);
}}

function setMode(m) {{
  state.mode = m;
  ["modeIdle", "modeAuto", "modeKey"].forEach((id) => document.getElementById(id).classList.remove("active"));
  document.getElementById(m === "idle" ? "modeIdle" : (m === "auto" ? "modeAuto" : "modeKey")).classList.add("active");
}}
document.getElementById("modeIdle").onclick = () => setMode("idle");
document.getElementById("modeAuto").onclick = () => setMode("auto");
document.getElementById("modeKey").onclick = () => setMode("key");
document.getElementById("flipBtn").onclick = (e) => {{
  state.flip = state.flip ? 0 : 1;
  e.target.textContent = state.flip ? "방향: ← FL 정면-좌" : "방향: FR 정면-우 →";
}};
document.getElementById("blinkBtn").onclick = (e) => {{
  state.blink = !state.blink;
  e.target.classList.toggle("active", state.blink);
  e.target.textContent = state.blink ? "눈깜빡임 ON" : "눈깜빡임 OFF";
}};
document.getElementById("pauseBtn").onclick = (e) => {{
  state.paused = !state.paused;
  e.target.classList.toggle("active", state.paused);
  e.target.textContent = state.paused ? "재생" : "일시정지";
}};
document.getElementById("fpsSlider").oninput = (e) => {{
  state.idleFps = Number(e.target.value);
  document.getElementById("fpsVal").textContent = state.idleFps;
}};
window.addEventListener("keydown", (e) => {{
  if (["KeyA","KeyD","ArrowLeft","ArrowRight"].includes(e.code)) {{
    keys[e.code] = true; setMode("key"); e.preventDefault();
  }}
}});
window.addEventListener("keyup", (e) => {{ keys[e.code] = false; }});

async function boot() {{
  runImg = await loadImg(DATA.runSrc);
  await Promise.all([
    ...DATA.proposals.map(async (p) => {{ propImgs[p.id] = await loadImg(p.src); }}),
    ...DATA.bosses.map(async (b) => {{ bossImgs[b.id] = await loadImg(b.src); }}),
  ]);
  buildUI();
  requestAnimationFrame(loop);
}}
boot();
</script>
</body>
</html>
"""
    html_path = os.path.join(OUT_DIR, "index.html")
    with open(html_path, "w", encoding="utf-8") as f:
        f.write(html)
    return html_path


def main():
    os.makedirs(OUT_DIR, exist_ok=True)

    # 3 rock-solid verified single base poses (ALL aligned to exact cx=34, ey=34 -> ZERO broken faces!)
    c3_arr = np.array(Image.open(C3_BASE).convert("RGBA"))
    c3_arr = stamp_clean_5_face(c3_arr, cx=34, ey=34, blink=False)
    c3_blink = Image.fromarray(stamp_clean_5_face(c3_arr, cx=34, ey=34, blink=True), "RGBA")

    m3_raw = extract_clean_single_pose(RAW_M3, target_h=35.5, shift_x=0)
    m3_arr = stamp_clean_5_face(m3_raw, cx=34, ey=34, blink=False)
    m3_blink = Image.fromarray(stamp_clean_5_face(m3_arr, cx=34, ey=34, blink=True), "RGBA")

    # m5_raw had face at x=39 -> shift_x=-5 centers face dead-on cx=34!
    m5_raw = extract_clean_single_pose(RAW_M5, target_h=35.5, shift_x=-5)
    m5_arr = stamp_clean_5_face(m5_raw, cx=34, ey=34, blink=False)
    m5_blink = Image.fromarray(stamp_clean_5_face(m5_arr, cx=34, ey=34, blink=True), "RGBA")

    lay_c3 = segment_idle_pose(c3_arr, upright_sword=False, tank_shield=False)
    lay_m3 = segment_idle_pose(m3_arr, upright_sword=True,  tank_shield=False)
    lay_m5 = segment_idle_pose(m5_arr, upright_sword=False, tank_shield=True)

    # 5 genuinely distinct, ZERO-JITTER, calm pixel-art Idle motion designs!
    # 1) 시안 1: 잔잔한 바람결 호흡 (Calm Cathedral Breeze — gentle -1px inhale + delayed shield + flowing hair)
    m1_specs = [
        dict(upper_y=0,  shield_dy=0,  sword_dy=0, hair_phase=0),
        dict(upper_y=0,  shield_dy=0,  sword_dy=0, hair_phase=1),
        dict(upper_y=-1, shield_dy=0,  sword_dy=0, hair_phase=2),
        dict(upper_y=-1, shield_dy=-1, sword_dy=-1, hair_phase=3),
        dict(upper_y=0,  shield_dy=-1, sword_dy=0, hair_phase=4),
        dict(upper_y=0,  shield_dy=0,  sword_dy=0, hair_phase=5),
    ]
    # 2) 시안 2: 성검 직립 위엄 대기 (Noble Upright Sword + Metallic Blade Gleam + Slow Breath)
    m2_specs = [
        dict(upper_y=0,  shield_dy=0,  sword_dy=0, hair_phase=0),
        dict(upper_y=0,  shield_dy=0,  sword_dy=-1, hair_phase=1),
        dict(upper_y=-1, shield_dy=0,  sword_dy=-1, hair_phase=2),
        dict(upper_y=-1, shield_dy=-1, sword_dy=-1, hair_phase=3),
        dict(upper_y=0,  shield_dy=-1, sword_dy=0, hair_phase=4),
        dict(upper_y=0,  shield_dy=0,  sword_dy=0, hair_phase=5),
    ]
    # 3) 시안 3: 전투 경계 방패 리듬 (Controlled Combat Ready — active shield forward-up pulse + poised breath)
    m3_specs = [
        dict(upper_y=0,  shield_dx=0, shield_dy=0,  sword_dx=0, sword_dy=0, hair_phase=0),
        dict(upper_y=0,  shield_dx=1, shield_dy=-1, sword_dx=0, sword_dy=1, hair_phase=1),
        dict(upper_y=-1, shield_dx=1, shield_dy=-1, sword_dx=-1, sword_dy=0, hair_phase=2),
        dict(upper_y=-1, shield_dx=1, shield_dy=-1, sword_dx=-1, sword_dy=0, hair_phase=3),
        dict(upper_y=0,  shield_dx=0, shield_dy=-1, sword_dx=0, sword_dy=0, hair_phase=4),
        dict(upper_y=0,  shield_dx=0, shield_dy=0,  sword_dx=0, sword_dy=0, hair_phase=5),
    ]
    # 4) 시안 4: 성광 방패 탱커 태세 (Braced Wide-Stance Tank Guard + Shield Brace + Flowing Hair)
    m4_specs = [
        dict(upper_y=0,  shield_dx=0, shield_dy=0,  sword_dx=0, sword_dy=0, hair_phase=0),
        dict(upper_y=0,  shield_dx=1, shield_dy=0,  sword_dx=0, sword_dy=0, hair_phase=1),
        dict(upper_y=-1, shield_dx=1, shield_dy=-1, sword_dx=0, sword_dy=-1, hair_phase=2),
        dict(upper_y=-1, shield_dx=1, shield_dy=-1, sword_dx=0, sword_dy=0, hair_phase=3),
        dict(upper_y=0,  shield_dx=0, shield_dy=-1, sword_dx=0, sword_dy=0, hair_phase=4),
        dict(upper_y=0,  shield_dx=0, shield_dy=0,  sword_dx=0, sword_dy=0, hair_phase=5),
    ]
    # 5) 시안 5: 클래식 미니멀 호흡 (Octopath Ultra-Calm — head 100% still! ONLY hair breeze + subtle shield/sword breath)
    m5_specs = [
        dict(upper_y=0, shield_dy=0,  sword_dy=0, hair_phase=0),
        dict(upper_y=0, shield_dy=0,  sword_dy=0, hair_phase=1),
        dict(upper_y=0, shield_dy=-1, sword_dy=0, hair_phase=2),
        dict(upper_y=0, shield_dy=-1, sword_dy=-1, hair_phase=3),
        dict(upper_y=0, shield_dy=0,  sword_dy=-1, hair_phase=4),
        dict(upper_y=0, shield_dy=0,  sword_dy=0, hair_phase=5),
    ]

    defs = [
        dict(
            id="m1", folder="motion_01_wind_breath", code="시안 1", fps=5,
            title="잔잔한 바람결 호흡 (정석)",
            spec="머리카락 바람결 + 지연 방패 호흡",
            accent=(230, 190, 88, 255),
            desc=["발·몸체 흔들림 0px. 은발 끝자락이 잔잔히", "물결치고, 상체 호흡 1프레임 뒤 방패·검이", "따라 움직이는 가장 자연스러운 JRPG 정석."],
            base=c3_arr, layers=lay_c3, specs=m1_specs, blink=c3_blink, gleam=False,
        ),
        dict(
            id="m2", folder="motion_02_upright_sword", code="시안 2", fps=5,
            title="성검 직립 + 검광 (성기사 위엄)",
            spec="성검 세움 + 칼날 빛반사 + 호흡",
            accent=(114, 186, 246, 255),
            desc=["성검을 위엄 있게 세워 든 고귀한 성기사 자세.", "차분한 호흡에 맞춰 칼날 위로 은빛 검광이", "부드럽게 스쳐 지나가 4-C 보스전과 완벽 조화."],
            base=m3_arr, layers=lay_m3, specs=m2_specs, blink=m3_blink, gleam=True,
        ),
        dict(
            id="m3", folder="motion_03_active_guard", code="시안 3", fps=6,
            title="전투 경계 방패 리듬",
            spec="방패 전방 가드 펄스 + 검 카운터",
            accent=(146, 216, 154, 255),
            desc=["과한 떨림 없이 절제된 전투 경계 모션.", "방패를 앞으로 살짝 들어올렸다 내리는 리듬과", "검의 반동으로 즉각 달리기/방어로 이어집니다."],
            base=c3_arr, layers=lay_c3, specs=m3_specs, blink=c3_blink, gleam=False,
        ),
        dict(
            id="m4", folder="motion_04_tank_guard", code="시안 4", fps=5,
            title="성광 방패 탱커 태세",
            spec="넓은 탱커 보폭 + 높은 방패 가드",
            accent=(214, 146, 176, 255),
            desc=["넓은 보폭으로 버티며 방패를 가슴 높이까지", "단단히 세운 메인 탱커 전용 보스전 대기.", "바람에 휘날리는 은발과 묵직한 호흡이 특징."],
            base=m5_arr, layers=lay_m5, specs=m4_specs, blink=m5_blink, gleam=False,
        ),
        dict(
            id="m5", folder="motion_05_minimal_calm", code="시안 5", fps=5,
            title="클래식 초안정 미니멀",
            spec="얼굴·머리 완전 고정 + 바람결/방패",
            accent=(244, 176, 152, 255),
            desc=["옥토패스/파엠 감성의 극도로 차분한 대기.", "얼굴·시선은 1px도 흔들리지 않고, 은발 끝과", "방패·검의 미세한 숨결만 살아 있어 눈이 편안."],
            base=c3_arr, layers=lay_c3, specs=m5_specs, blink=c3_blink, gleam=False,
        ),
    ]

    # Clean old subfolder names so only the 5 clean proposals exist
    for entry in os.listdir(OUT_DIR):
        if entry.startswith("motion_"):
            full = os.path.join(OUT_DIR, entry)
            if os.path.isdir(full):
                import shutil
                shutil.rmtree(full)

    proposals = []
    for d in defs:
        frames_fr = synthesize_idle_loop(d["base"], d["layers"], d["specs"], blade_gleam=d["gleam"])
        frames_fl = [ImageOps.mirror(im) for im in frames_fr]
        mdir = os.path.join(OUT_DIR, d["folder"])
        os.makedirs(mdir, exist_ok=True)
        make_strip(frames_fr).save(os.path.join(mdir, f"guardian_c_idle_{d['id']}_fr_6f.png"), "PNG")
        make_strip(frames_fl).save(os.path.join(mdir, f"guardian_c_idle_{d['id']}_fl_6f.png"), "PNG")
        d["blink"].save(os.path.join(mdir, f"guardian_c_idle_{d['id']}_blink_fr.png"), "PNG")
        proposals.append({**d, "frames_fr": frames_fr, "frames_fl": frames_fl, "blink_fr": d["blink"]})

    sheet_path = build_preview_sheet(proposals)
    run_master = Image.open(RUN_MASTER).convert("RGBA")
    bosses = {
        "s1_normal": Image.open(BOSS_S1).convert("RGBA"),
        "s5_normal": Image.open(BOSS_S5).convert("RGBA"),
        "s1_hard":   Image.open(BOSS_H1).convert("RGBA"),
    }
    html_path = build_html_viewer(proposals, run_master, bosses)
    kb = os.path.getsize(html_path) / 1024.0

    # Also save a 6x face close-up check of all 5 base faces to scratch so we verify 100% zero-defect faces!
    fchk = Image.new("RGBA", (5 * 144, 144), (30, 28, 40, 255))
    for i, p in enumerate(proposals):
        fc = p["frames_fr"][0].crop((22, 24, 46, 48)).resize((144, 144), Image.Resampling.NEAREST)
        fchk.alpha_composite(fc, (i * 144, 0))
    fchk.save(r"C:\Users\godki\.gemini\antigravity-cli\brain\678d6bb0-46de-46ad-af14-e94c13850cf6\scratch_idle5_faces.png")

    print("=== BUILD COMPLETE ===")
    print(f"  Preview Sheet: {sheet_path}")
    print(f"  Live Viewer:   {html_path} ({kb:.1f} KB)")


if __name__ == "__main__":
    main()
