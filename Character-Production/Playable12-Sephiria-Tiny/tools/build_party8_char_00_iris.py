# -*- coding: utf-8 -*-
"""
Build complete 33px Boss-Matched Basic-Motion package for 00_iris (이리스 · 성소 안내자 · NPC).
- Boss-Resource-Grade Surgical Articulated Rig (4x Scale2x EPX RotSprite + ensure_1px_outline):
  * 4-Dir Smooth Idle 8F + 2-Stage Smooth Blink (planted boots, 1F head follow-through, gentle hair/sleeve wave)
  * 4-Dir Smooth Run 12F @ 15 FPS (1px/frame sinusoidal bounce, continuous 12-step figure-8 snow-boot stride,
    opposite fur-sleeve pendulum, billowing back-hair 2F follow-through, flared coat hem sway, ZERO pixel boiling!)
- Empty hands (props reserved for future VFX/events)
- FACE_STYLE_HEALER curved winged-lash eyes matching 04_chronomancer & 05_bard
- Pure #FF00FF chroma-magenta extraction preserving 100% of white veil, fur cuffs, coat, and snow boots!
"""
import os
import sys
import math
from collections import deque
import numpy as np
from PIL import Image, ImageDraw, ImageOps

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import party8_engine as pe

# Dedicated Zero-Blur Iris Palette (dark purple outline + cream-to-peach hair + white veil/coat + navy tunic + gold + sky-blue flower + teal-emerald eyes)
PAL_00_IRIS = np.array([
    [33, 27, 43],    # 0  #211B2B dark purple outline
    [56, 46, 62],    # 1  #382E3E soft dark lash/inner outline
    # Teal-emerald starry eyes
    [24, 118, 134],  # 2  eye top (deep teal)
    [56, 202, 178],  # 3  eye bottom (bright emerald-teal)
    # Cream-blonde -> soft peach-pink hair ramp
    [254, 244, 218], # 4  bright cream highlight
    [250, 224, 190], # 5  warm cream blonde
    [244, 194, 174], # 6  soft peach midtone
    [226, 152, 146], # 7  peach-pink tips / shade
    [176, 108, 112], # 8  warm deep rose-brown hair shadow
    # Skin & cheek blush
    [248, 222, 198], # 9  warm pale skin
    [224, 184, 158], # 10 skin shade
    [240, 174, 162], # 11 soft pink cheek blush
    # White veil / coat / fur cuffs / snow boots (cool crisp white ramp)
    [252, 250, 246], # 12 crisp pure white
    [236, 238, 244], # 13 soft cool white
    [206, 214, 230], # 14 light blue-grey cloth shadow
    [160, 172, 198], # 15 deeper veil/coat shadow
    # Navy central tunic, headband & boot straps
    [46, 58, 94],    # 16 navy base
    [70, 88, 132],   # 17 navy highlight
    [34, 42, 70],    # 18 deep navy shadow
    # Sky-blue flower pin & clover motifs
    [104, 164, 224], # 19 sky blue flower base
    [152, 202, 244], # 20 sky blue flower highlight
    [72, 120, 182],  # 21 sky blue shadow
    # Gold buttons, cross & hem trim
    [248, 214, 112], # 22 bright gold
    [214, 164, 68],  # 23 warm gold mid
    [156, 112, 46],  # 24 dark gold shadow
    # Sclera pure white
    [250, 248, 244], # 25 sclera white
], dtype=np.float32)

TARGET_H = 33.0  # Adorable 2.0-head petite NPC height (4px shorter than 37px playable chars, ~16px head + ~11px short coat + ~6px boots!)

CHAR_CFG = {
    "slug": "00_iris",
    "ko": "이리스",
    "en": "Iris",
    "role": "성소 안내자 · NPC",
    "height_px": int(TARGET_H),
    "run_frames": 12,
    "run_fps": 14,
    "run_air_frames": [],
    "run_phases": [
        "F0 Step A", "F1 Plant A", "F2 Pull A", "F3 Pass A", "F4 Push A", "F5 Reach A",
        "F6 Step B", "F7 Plant B", "F8 Pull B", "F9 Pass B", "F10 Push B", "F11 Reach B",
    ],
    "face_style": pe.FACE_STYLE_HEALER,
    "eye_top": (24, 118, 134, 255),
    "eye_bot": (56, 202, 178, 255),
    "hair_bang": (250, 224, 190, 255),
}

RAW = {
    "base_fr": os.path.join(pe.BRAIN_DIR, "iris_slim_petite_fr_idle_v1_1798631735419.jpg"),
    "base_br": os.path.join(pe.BRAIN_DIR, "iris_slim_petite_br_idle_v1_1798631819148.jpg"),
}


def extract_magenta_components(img_path, rows, cols, min_area=1800):
    """
    Extract (rows * cols) connected foreground components from a pure #FF00FF chroma-magenta
    background, preserving 100% of pure-white outfits (veil, coat, fur sleeves, snow boots)
    and despilling 1px JPEG magenta edge ringing cleanly.
    """
    rgb_arr = np.array(Image.open(img_path).convert("RGB"))
    H, W, _ = rgb_arr.shape
    r = rgb_arr[:, :, 0].astype(np.int32)
    g = rgb_arr[:, :, 1].astype(np.int32)
    b = rgb_arr[:, :, 2].astype(np.int32)

    # Pure chroma magenta & its JPEG fringe: high R and high B, much lower G
    is_mag = (r >= 150) & (b >= 150) & (np.minimum(r, b) - g >= 58)

    # Flood-fill exterior magenta from image borders
    ext_bg = np.zeros((H, W), dtype=bool)
    q = deque()
    for x in range(W):
        if is_mag[0, x]:
            ext_bg[0, x] = True; q.append((0, x))
        if is_mag[H - 1, x]:
            ext_bg[H - 1, x] = True; q.append((H - 1, x))
    for y in range(H):
        if is_mag[y, 0] and not ext_bg[y, 0]:
            ext_bg[y, 0] = True; q.append((y, 0))
        if is_mag[y, W - 1] and not ext_bg[y, W - 1]:
            ext_bg[y, W - 1] = True; q.append((y, W - 1))
    while q:
        cy, cx = q.popleft()
        for dy, dx in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            ny, nx = cy + dy, cx + dx
            if 0 <= ny < H and 0 <= nx < W and not ext_bg[ny, nx] and is_mag[ny, nx]:
                ext_bg[ny, nx] = True
                q.append((ny, nx))

    # Also punch out any interior enclosed pure-magenta pockets (between legs, under sleeves)
    interior_mag = (~ext_bg) & (r >= 185) & (b >= 185) & (g <= 90) & (np.minimum(r, b) - g >= 105)
    fg = (~ext_bg) & (~interior_mag)

    # Strip 1px soft JPEG magenta-tinted border pixels sitting immediately next to background
    bg = ~fg
    pad_bg = np.pad(bg, 1, mode="constant", constant_values=True)
    adj_bg = pad_bg[:-2, 1:-1] | pad_bg[2:, 1:-1] | pad_bg[1:-1, :-2] | pad_bg[1:-1, 2:]
    mag_fringe = fg & adj_bg & (np.minimum(r, b) - g >= 34) & (b - g >= 34)
    fg = fg & (~mag_fringe)

    expected = rows * cols
    if expected == 1:
        ys, xs = np.where(fg)
        assert len(ys) > 100, f"Empty foreground in {img_path}"
        y0, y1 = int(ys.min()), int(ys.max()) + 1
        x0, x1 = int(xs.min()), int(xs.max()) + 1
        return [(rgb_arr[y0:y1, x0:x1].copy(), fg[y0:y1, x0:x1].copy(), (x0, y0, x1, y1))]

    # Connected components for 1x6 run sheets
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
    assert len(mains) == expected, f"Expected {expected} sprites in {img_path}, got {len(mains)}"
    mains.sort(key=lambda c: (c[1] + c[3]) / 2.0)

    results = []
    for lbl, x0, y0, x1, y1, _ in mains:
        sub_mask = (labels[y0:y1, x0:x1] == lbl)
        sub_rgb = rgb_arr[y0:y1, x0:x1].copy()
        results.append((sub_rgb, sub_mask, (x0, y0, x1, y1)))
    return results


def place_in_canvas(spr_arr, canvas_sz=64, cx=32, foot_y=60, dx=0, dy=0, anchor_head=True):
    """Center sprite horizontally (by head center when anchor_head=True so head never jitters!) and anchor bottom at foot_y + dy."""
    a = spr_arr[:, :, 3] >= 128
    ys, xs = np.where(a)
    y0, y1 = int(ys.min()), int(ys.max()) + 1
    x0, x1 = int(xs.min()), int(xs.max()) + 1
    crop = spr_arr[y0:y1, x0:x1]
    ch, cw = crop.shape[:2]
    if anchor_head and ch >= 14:
        ha = crop[3:13, :, 3] >= 128
        _, hxs = np.where(ha)
        med_x = int(round((int(hxs.min()) + int(hxs.max())) / 2.0)) if len(hxs) > 0 else int(round(float(np.median(xs - x0))))
    else:
        med_x = int(round(float(np.median(xs - x0))))
    px0 = cx - med_x + dx
    py0 = foot_y - ch + 1 + dy
    out = np.zeros((canvas_sz, canvas_sz, 4), dtype=np.uint8)
    for y in range(ch):
        ty = py0 + y
        if not (0 <= ty < canvas_sz):
            continue
        for x in range(cw):
            tx = px0 + x
            if 0 <= tx < canvas_sz and crop[y, x, 3] >= 128:
                out[ty, tx] = crop[y, x]
    return out


def find_iris_eyes(arr):
    """Locate Iris's exact teal-emerald eyes strictly inside the anatomical face band (excluding sky-blue flower pin!)."""
    a = arr[:, :, 3] >= 128
    ys_all, _ = np.where(a)
    top_y = int(ys_all.min())
    rgb = arr[:, :, :3].astype(np.int32)
    # Exact teal-emerald eyes ([24,118,134] / [56,202,178]): high G, low R, B-G <= 28 (excludes sky-blue flower where B-G >= 55!)
    is_teal = a & (rgb[:, :, 0] <= 68) & (rgb[:, :, 1] >= 105) & ((rgb[:, :, 2] - rgb[:, :, 1]) <= 28)
    is_teal[:top_y + 5, :] = False
    is_teal[top_y + 15:, :] = False
    eys, exs = np.where(is_teal)
    assert len(eys) >= 2, f"Could not locate Iris's teal-emerald eyes (top_y={top_y})"
    ey = int(eys.min())
    med_x = float(np.median(exs))
    left_xs = exs[exs <= med_x]
    right_xs = exs[exs > med_x]
    if len(left_xs) > 0 and len(right_xs) > 0:
        lx_det = int(left_xs.max()) - 1
        rx_det = int(right_xs.min())
        mid = int(round((lx_det + 1 + rx_det) / 2.0))
        lx = mid - 3
    else:
        lx = int(round(med_x)) - 3
    return ey, lx


def polish_iris_healer_face(arr, force_ey=None, force_lx=None):
    """
    Apply crisp symmetrical FACE_STYLE_HEALER curved winged-lash eyes + teal-emerald irises
    + clean mouthless warm skin + soft pink cheek blush, preserving Iris's cream-blonde bangs.
    Thoroughly clears any stray old lash, teal, or pale-blue pixels in the eye/under-eye zone.
    """
    out = arr.copy()
    H, W = out.shape[:2]
    if force_ey is None or force_lx is None:
        ey_auto, lx_auto = find_iris_eyes(out)
        ey = force_ey if force_ey is not None else ey_auto
        lx = force_lx if force_lx is not None else lx_auto
    else:
        ey, lx = force_ey, force_lx
    rx = lx + 4

    et = np.array(CHAR_CFG["eye_top"], dtype=np.uint8)
    eb = np.array(CHAR_CFG["eye_bot"], dtype=np.uint8)
    skin = np.array([248, 222, 198, 255], dtype=np.uint8)
    blush = np.array([240, 174, 162, 255], dtype=np.uint8)
    sclera = np.array([250, 248, 244, 255], dtype=np.uint8)
    bang = np.array([250, 224, 190, 255], dtype=np.uint8)
    outl = np.array([33, 27, 43, 255], dtype=np.uint8)
    soft = np.array([56, 46, 62, 255], dtype=np.uint8)

    def _is_dark(r, g, b):
        return r <= 75 and g <= 65 and b <= 95

    def _is_teal_or_blue(r, g, b):
        return (g >= 100 and b >= 115 and r <= 125) or (b >= 175 and r <= 170)

    # 1. Clean old lash / stray dark / teal / rose-shadow pixels across wider span [lx-2 .. rx+3]
    #    (eliminates the stray raw left-eye dark pixel at lx-2 that made a droopy 3px sad lash!)
    def _is_dark_or_rose(r, g, b):
        return _is_dark(r, g, b) or (r == 176 and g == 108 and b == 112)

    for y in (ey - 2, ey - 1):
        for x in range(lx - 2, rx + 3):
            if 0 <= y < H and 0 <= x < W and out[y, x, 3] >= 128:
                pr, pg, pb = int(out[y, x, 0]), int(out[y, x, 1]), int(out[y, x, 2])
                if _is_dark_or_rose(pr, pg, pb) or _is_teal_or_blue(pr, pg, pb):
                    out[y, x] = bang

    # 2. Clean eye rows (ey, ey+1) cleanly to warm pale skin inside [lx .. rx+1] and clean outer sides [lx-2, lx-1, rx+2]
    for y in (ey, ey + 1):
        for x in range(lx, rx + 2):
            if 0 <= y < H and 0 <= x < W:
                out[y, x] = skin
        for sx in (lx - 2, lx - 1, rx + 2):
            if 0 <= y < H and 0 <= sx < W and out[y, sx, 3] >= 128:
                pr, pg, pb = int(out[y, sx, 0]), int(out[y, sx, 1]), int(out[y, sx, 2])
                if _is_teal_or_blue(pr, pg, pb) or _is_dark_or_rose(pr, pg, pb):
                    out[y, sx] = bang

    # 3. Clean under-eye / cheek / 1px chibi chin rows (ey+2, ey+3) while preserving crisp outer #211B2B dark outlines!
    for x in range(lx - 1, rx + 3):
        if 0 <= ey + 2 < H and 0 <= x < W and out[ey + 2, x, 3] >= 128:
            pr, pg, pb = int(out[ey + 2, x, 0]), int(out[ey + 2, x, 1]), int(out[ey + 2, x, 2])
            if lx <= x <= rx + 1:
                out[ey + 2, x] = skin
            elif _is_teal_or_blue(pr, pg, pb):
                out[ey + 2, x] = bang
    for x in range(lx, rx + 1):
        if 0 <= ey + 3 < H and 0 <= x < W and out[ey + 3, x, 3] >= 128:
            pr, pg, pb = int(out[ey + 3, x, 0]), int(out[ey + 3, x, 1]), int(out[ey + 3, x, 2])
            if not _is_dark(pr, pg, pb):
                out[ey + 3, x] = skin

    # 4. Stamp symmetrical FACE_STYLE_HEALER curved winged upper lashes (matching 05_bard / 04_chronomancer!)
    pe.put_px(out, lx - 1, ey,     outl)
    pe.put_px(out, lx,     ey - 1, outl)
    pe.put_px(out, lx + 1, ey - 1, soft)
    pe.put_px(out, rx,     ey - 1, soft)
    pe.put_px(out, rx + 1, ey - 1, outl)
    pe.put_px(out, rx + 2, ey,     outl)

    # 5. Stamp crisp 2x2 teal-emerald healer eyes
    pe.put_px(out, lx,     ey,     sclera)
    pe.put_px(out, lx + 1, ey,     et)
    pe.put_px(out, lx,     ey + 1, sclera)
    pe.put_px(out, lx + 1, ey + 1, eb)

    pe.put_px(out, rx,     ey,     et)
    pe.put_px(out, rx + 1, ey,     sclera)
    pe.put_px(out, rx,     ey + 1, eb)
    pe.put_px(out, rx + 1, ey + 1, sclera)

    # 6. Symmetrical soft pink cheek blush
    pe.put_px(out, lx,     ey + 2, blush)
    pe.put_px(out, rx + 1, ey + 2, blush)

    return out, ey, lx


def reinforce_dark_silhouette_border(arr):
    """
    Preserve uniform 1px dark-purple (#211B2B) outer outline around the entire silhouette
    so Iris reads razor-sharp on BOTH pure-white RGB and dark dungeon backgrounds.
    """
    out = arr.copy()
    a = out[:, :, 3] >= 128
    pad_a = np.pad(a, 1, mode="constant", constant_values=False)
    adj_trans = (~pad_a[:-2, 1:-1]) | (~pad_a[2:, 1:-1]) | (~pad_a[1:-1, :-2]) | (~pad_a[1:-1, 2:])
    border_ys, border_xs = np.where(a & adj_trans)
    outl = np.array([33, 27, 43, 255], dtype=np.uint8)
    for y, x in zip(border_ys, border_xs):
        r, g, b = int(out[y, x, 0]), int(out[y, x, 1]), int(out[y, x, 2])
        if r >= 225 and g >= 225 and b >= 220:
            out[y, x] = outl
    return out


def harmonize_iris_run_faces(run_fr_arrs, base_fr_arr, base_ey, base_lx):
    """
    Ensure every Run FR frame (F0..F5) has an identical, rock-solid healer face locked at
    constant vertical offset relative to head crown and matching Idle's horizontal eye position.
    """
    out_arrs = []
    # Measure median natural eye offset dy = ey - top_y and lx across the 6 Run frames
    dys, lxs = [], []
    for arr in run_fr_arrs:
        ty = int(np.where(arr[:, :, 3] >= 128)[0].min())
        try:
            ey_a, lx_a = find_iris_eyes(arr)
            dys.append(ey_a - ty); lxs.append(lx_a)
        except AssertionError:
            pass
    locked_dy = int(round(float(np.median(dys)))) if dys else 10
    locked_lx = int(round(float(np.median(lxs)))) if lxs else base_lx
    print(f"  [RUN FR AUTO] dys={dys} -> locked_dy={locked_dy}, lxs={lxs} -> locked_lx={locked_lx}")

    for fi, arr in enumerate(run_fr_arrs):
        top_y = int(np.where(arr[:, :, 3] >= 128)[0].min())
        target_ey = top_y + locked_dy
        pol, ey, lx = polish_iris_healer_face(arr, force_ey=target_ey, force_lx=locked_lx)
        out_arrs.append(pol)
        print(f"  [RUN FR F{fi}] top_y={top_y}, eye_y={ey}, locked_lx={lx}")
    return out_arrs


# =============================================================================
# BOSS-RESOURCE-GRADE PIXEL ARTICULATION ENGINE (Ported from boss-reasource!)
# 4x Scale2x (EPX) RotSprite + Anti-Thickening 1px Outline Lock + Shear Repair
# =============================================================================
C_OUT = (33, 27, 43, 255)


def _poly_mask(hw, pts):
    im = Image.new("L", (hw[1], hw[0]), 0)
    ImageDraw.Draw(im).polygon(pts, fill=255)
    return np.array(im) > 0


def _composite_over(dst, src):
    out = dst.copy()
    m = src[:, :, 3] >= 128
    out[m] = src[m]
    return out


def _shift_part(arr, dx, dy):
    dx, dy = int(round(dx)), int(round(dy))
    if dx == 0 and dy == 0:
        return arr.copy()
    h, w = arr.shape[:2]
    out = np.zeros_like(arr)
    ys, xs = np.where(arr[:, :, 3] >= 128)
    ny, nx = ys + dy, xs + dx
    ok = (ny >= 0) & (ny < h) & (nx >= 0) & (nx < w)
    out[ny[ok], nx[ok]] = arr[ys[ok], xs[ok]]
    return out


def _scale2x_np(arr):
    """Vectorized Scale2x (EPX) pixel-art upscaler preserving crisp diagonals & curves."""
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


def _fill_1px_shear_cracks(arr):
    """Bridge isolated 1px internal holes created by small-angle pixel rotation."""
    out = arr.copy()
    h, w = out.shape[:2]
    a = out[:, :, 3] >= 128
    for y in range(1, h - 1):
        for x in range(1, w - 1):
            if a[y, x]:
                continue
            nbs = []
            for dy, dx in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                if a[y + dy, x + dx]:
                    nbs.append(out[y + dy, x + dx])
            if len(nbs) >= 3:
                out[y, x] = nbs[0]
    return out


def _prune_1px_spikes(arr):
    """Prune isolated 1px jagged peninsula spikes protruding off rotated pixel limbs."""
    out = arr.copy()
    a = (out[:, :, 3] >= 128).astype(np.int32)
    c4 = np.zeros_like(a)
    c4[1:-1, 1:-1] = a[:-2, 1:-1] + a[2:, 1:-1] + a[1:-1, :-2] + a[1:-1, 2:]
    out[(a == 1) & (c4 <= 1)] = (0, 0, 0, 0)
    return out


def _strip_outer_dark_outline(arr):
    """Strip ONLY outermost 1px dark outline pixels touching transparency so RotSprite rotates clean solid limbs."""
    out = arr.copy()
    a = out[:, :, 3] >= 128
    edge = np.zeros_like(a)
    edge[1:, :] |= ~a[:-1, :]; edge[:-1, :] |= ~a[1:, :]
    edge[:, 1:] |= ~a[:, :-1]; edge[:, :-1] |= ~a[:, 1:]
    lum = 0.299 * out[:, :, 0] + 0.587 * out[:, :, 1] + 0.114 * out[:, :, 2]
    out[a & edge & (lum < 64.0)] = (0, 0, 0, 0)
    return out


def _ensure_1px_outline(arr, skip_center=None, skip_r=0.0, col=C_OUT):
    """
    Seals ONLY exposed bright/non-outline pixels touching transparency with crisp 1px #211B2B outline.
    NEVER thickens an existing 1px dark outline into 2px/3px (exact boss-reasource Rule)!
    """
    out = arr.copy()
    a = out[:, :, 3] >= 128
    lum = 0.299 * out[:, :, 0] + 0.587 * out[:, :, 1] + 0.114 * out[:, :, 2]
    bright = a & (lum >= 64.0)
    dil = np.zeros_like(a)
    dil[1:, :] |= bright[:-1, :]
    dil[:-1, :] |= bright[1:, :]
    dil[:, 1:] |= bright[:, :-1]
    dil[:, :-1] |= bright[:, 1:]
    ring = dil & (~a)
    if skip_center is not None and skip_r > 0:
        h, w = a.shape
        yy, xx = np.mgrid[0:h, 0:w]
        near = ((xx - skip_center[0]) ** 2 + (yy - skip_center[1]) ** 2) <= (skip_r ** 2)
        ring &= ~near
    out[ring] = col
    return out


def _rotate_rotsprite(arr, piv_x, piv_y, deg, dx=0.0, dy=0.0):
    """
    4x Scale2x (EPX) RotSprite rotation around (piv_x, piv_y) with sub-pixel translation (dx, dy).
    Preserves crisp pixel-art diagonals, boots, fur sleeves, and flowing hair curls with ZERO blur!
    """
    if abs(deg) < 0.25 and abs(dx - round(dx)) < 0.15 and abs(dy - round(dy)) < 0.15:
        return _shift_part(arr, dx, dy)
    h, w = arr.shape[:2]
    up = _scale2x_np(_scale2x_np(arr))  # 4x EPX
    uh, uw = up.shape[:2]
    rad = math.radians(deg)
    ca, sa = math.cos(rad), math.sin(rad)

    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    tx = (xx - dx - piv_x)
    ty = (yy - dy - piv_y)
    # Inverse rotation mapping output -> source
    sx = (ca * tx + sa * ty) + piv_x
    sy = (-sa * tx + ca * ty) + piv_y

    ux = np.round((sx + 0.5) * 4.0 - 0.5).astype(np.int32)
    uy = np.round((sy + 0.5) * 4.0 - 0.5).astype(np.int32)
    ok = (ux >= 0) & (ux < uw) & (uy >= 0) & (uy < uh)
    out = np.zeros_like(arr)
    out[ok] = up[uy[ok], ux[ok]]
    out = _fill_1px_shear_cracks(out)
    out = _prune_1px_spikes(out)
    return out


def _shade_far_limb(arr):
    """Gentle 1-step depth shade for the far/back limb (keeps white boots bright-cool white, never dark slate!)."""
    out = arr.copy()
    m = out[:, :, 3] >= 128
    remap = {
        (252, 250, 246): (236, 238, 244),
        (236, 238, 244): (206, 214, 230),
        (248, 222, 198): (224, 184, 158),
        (248, 214, 112): (214, 164, 68),
    }
    ys, xs = np.where(m)
    for y, x in zip(ys, xs):
        k = (int(out[y, x, 0]), int(out[y, x, 1]), int(out[y, x, 2]))
        if k in remap:
            out[y, x, :3] = remap[k]
    return out


def build_iris_rig(base_arr, is_back=False):
    """
    Surgical Pixel-Calibrated Articulated Rig for SLIM 33px Iris (FR & BR), calibrated directly
    to iris_slim_rig_grid_12x.png:
      - head       : Unmodified crisp head + veil + blue clover pin + healer face (ZERO face boiling!)
      - hair_tail  : Graceful wavy peach-blond flowing back-hair tail (RotSprite 2F wave!)
      - torso      : Slender pinched navy corset waist (7px!) + white capelet + gold trim + crisp A-line mini-skirt
      - arm_near / arm_far : Real native slender white sleeves + tiny hands (ZERO bulky widening!)
      - leg_a / leg_b      : Real native slim legs + petite white snow boots (harmonic 12-step stride!)
    """
    arr = base_arr.copy()
    H, W = arr.shape[:2]
    a = arr[:, :, 3] >= 128

    skin_c = np.array([248, 222, 198, 255], dtype=np.uint8)
    w_hi   = np.array([252, 250, 246, 255], dtype=np.uint8)
    w_md   = np.array([236, 238, 244, 255], dtype=np.uint8)
    w_sh   = np.array([206, 214, 230, 255], dtype=np.uint8)
    navy_c = np.array([46, 58, 94, 255], dtype=np.uint8)
    outl   = np.array([33, 27, 43, 255], dtype=np.uint8)

    # 1. Exact Native Slim Legs + Matched Petite Snow Boot Core (identical clean boot shape on both legs!)
    leg_a_m = a & _poly_mask((H, W), [(28, 54), (33, 54), (33, 62), (28, 62)])
    leg_b_m = a & _poly_mask((H, W), [(34, 54), (39, 54), (39, 62), (34, 62)])

    def make_clean_boot_core(x_center):
        """Crisp symmetric 2px-wide slim leg + white snow boot core centered at x_center (y=53..59), zero stray toe dots!"""
        core = np.zeros_like(arr)
        c0, c1 = x_center - 1, x_center
        # Warm skin upper leg/knee (y=53..55)
        for y in (53, 54, 55):
            core[y, c0] = skin_c
            core[y, c1] = skin_c
        # White fur boot cuff + shaft (y=56..59)
        core[56, c0] = w_sh; core[56, c1] = w_md
        core[57, c0] = w_md; core[57, c1] = w_hi
        core[58, c0] = w_hi; core[58, c1] = w_hi
        core[59, c0] = w_md; core[59, c1] = w_hi
        return core

    leg_a_core = make_clean_boot_core(31)
    leg_b_core = make_clean_boot_core(36)
    leg_a_raw = np.where(leg_a_m[:, :, None], arr, 0).astype(np.uint8)
    leg_b_raw = np.where(leg_b_m[:, :, None], arr, 0).astype(np.uint8)

    # Exact RGB classification so ZERO hair, gold trim, or navy corset pixels ever leak into sleeves!
    HAIR_RGBS = {
        (254, 244, 218), (250, 224, 190), (244, 194, 174), (226, 152, 146), (176, 108, 112),
    }
    TRIM_NAVY_RGBS = {
        (46, 58, 94), (70, 88, 132), (34, 42, 70),
        (248, 214, 112), (214, 164, 68), (156, 112, 46),
    }
    is_hair_px = np.zeros((H, W), dtype=bool)
    is_trim_navy_px = np.zeros((H, W), dtype=bool)
    ys_a, xs_a = np.where(a)
    for y, x in zip(ys_a, xs_a):
        k = (int(arr[y, x, 0]), int(arr[y, x, 1]), int(arr[y, x, 2]))
        if k in HAIR_RGBS:
            is_hair_px[y, x] = True
        elif k in TRIM_NAVY_RGBS:
            is_trim_navy_px[y, x] = True

    # 2. Separate Hair Tail, Slender Torso+Skirt (strictly zero old sleeve stubs!), and Crisp Native Head
    if not is_back:
        # FR: Wavy back hair tail strictly above old hand row (y=41..48, excluding y>=49 old hand pixels!)
        hair_tail_m = a & (np.arange(H)[:, None] >= 41) & (np.arange(H)[:, None] <= 48) & _poly_mask((H, W), [(21, 41), (29, 41), (29, 48), (21, 48)]) & (is_hair_px | _poly_mask((H, W), [(21, 41), (26, 41), (25, 48), (21, 48)]))
        hair_tail_raw = np.where(hair_tail_m[:, :, None], arr, 0).astype(np.uint8)
        hair_tail_core = _prune_1px_spikes(_strip_outer_dark_outline(hair_tail_raw))

        # Upper head + veil + bangs + healer face (y=28..44, excluding lower back hair left of x=27)
        head_m = a & (np.arange(H)[:, None] <= 44) & (~(hair_tail_m & (np.arange(H)[:, None] >= 42) & (np.arange(W)[None, :] <= 27)))
        head_arr = np.where(head_m[:, :, None], arr, 0).astype(np.uint8)

        # Slender Torso: strictly pinched 7px navy waist (x=30..38 for y=46..49) + crisp A-line skirt (y=50..53),
        # ZERO leftover old sleeve/hand pixels sticking out on either side!
        torso_band = _poly_mask((H, W), [(29, 43), (39, 43), (39, 46), (38, 46), (38, 50), (40, 50), (40, 54), (28, 54), (28, 50), (30, 50), (30, 46), (29, 46)])
        torso_m = a & torso_band & (~hair_tail_m) & (~leg_a_m) & (~leg_b_m)
        torso_arr = np.where(torso_m[:, :, None], arr, 0).astype(np.uint8)
        for y in (46, 47, 48, 49):
            if torso_arr[y, 31, 3] >= 128:
                torso_arr[y, 30] = outl
            if torso_arr[y, 37, 3] >= 128:
                torso_arr[y, 38] = outl
        # Crisp unbroken 1px dark dividing line under white skirt hem (y=53 -> outline at y=54) separating skirt from legs!
        for x in range(29, 40):
            if torso_arr[53, x, 3] >= 128 and int(torso_arr[53, x, 0]) > 60:
                torso_arr[54, x] = outl

        return {
            "is_back": False,
            "full": arr,
            "head": head_arr,
            "hair_tail": hair_tail_core, "hair_piv": (28.5, 41.5),
            "torso": torso_arr,
            "leg_a": leg_a_core, "leg_a_raw": leg_a_raw, "leg_a_piv": (31.0, 54.0),
            "leg_b": leg_b_core, "leg_b_raw": leg_b_raw, "leg_b_piv": (36.0, 54.0),
        }
    else:
        # BR: Lush flowing back hair below white veil strictly above old hand row (y=41..48!)
        hair_tail_m = a & (np.arange(H)[:, None] >= 41) & (np.arange(H)[:, None] <= 48) & _poly_mask((H, W), [(21, 41), (36, 41), (34, 48), (21, 48)]) & (is_hair_px | _poly_mask((H, W), [(21, 41), (33, 41), (31, 48), (21, 48)]))

        hair_tail_raw = np.where(hair_tail_m[:, :, None], arr, 0).astype(np.uint8)
        hair_tail_core = _prune_1px_spikes(_strip_outer_dark_outline(hair_tail_raw))

        # Upper head + white veil + right-side blue clover flower pin (y=28..42)
        head_m = a & (np.arange(H)[:, None] <= 42)
        head_arr = np.where(head_m[:, :, None], arr, 0).astype(np.uint8)

        # Slender Back Torso: strictly pinched waist (x=30..38 for y=46..49) + crisp A-line skirt (y=50..53),
        # ZERO leftover old sleeve/hand pixels!
        torso_band = _poly_mask((H, W), [(29, 43), (39, 43), (39, 46), (38, 46), (38, 50), (40, 50), (40, 54), (28, 54), (28, 50), (30, 50), (30, 46), (29, 46)])
        torso_m = a & torso_band & (~hair_tail_m) & (~leg_a_m) & (~leg_b_m)
        torso_arr = np.where(torso_m[:, :, None], arr, 0).astype(np.uint8)
        for y in (46, 47, 48, 49):
            if torso_arr[y, 37, 3] >= 128:
                torso_arr[y, 38] = outl
            if torso_arr[y, 31, 3] >= 128:
                torso_arr[y, 30] = outl
        # Crisp unbroken 1px dark dividing line under white skirt hem (y=53 -> outline at y=54) separating skirt from legs!
        for x in range(29, 40):
            if torso_arr[53, x, 3] >= 128 and int(torso_arr[53, x, 0]) > 60:
                torso_arr[54, x] = outl

        return {
            "is_back": True,
            "full": arr,
            "head": head_arr,
            "hair_tail": hair_tail_core, "hair_piv": (30.0, 41.5),
            "torso": torso_arr,
            "leg_a": leg_a_core, "leg_a_raw": leg_a_raw, "leg_a_piv": (31.0, 54.0),
            "leg_b": leg_b_core, "leg_b_raw": leg_b_raw, "leg_b_piv": (36.0, 54.0),
        }


def _make_slim_arm_layer(H, W, side, pose, is_back=False, dy=0):
    """
    Hand-crafted, 100% 4-connected pixel-perfect slender white sleeve + tiny peach hand
    for every swing pose ('far_back', 'mid_back', 'neutral', 'mid_fwd', 'far_fwd').
    Eliminates ALL RotSprite shearing, forked double-hands, and detached floating hands on 3x5 chibi arms!
    """
    out = np.zeros((H, W, 4), dtype=np.uint8)
    is_near = (side == "near")
    w_hi = np.array([252, 250, 246, 255] if is_near else [236, 238, 244, 255], dtype=np.uint8)
    w_md = np.array([236, 238, 244, 255] if is_near else [206, 214, 230, 255], dtype=np.uint8)
    w_sh = np.array([206, 214, 230, 255] if is_near else [160, 172, 198, 255], dtype=np.uint8)
    sk   = np.array([248, 222, 198, 255] if is_near else [224, 184, 158, 255], dtype=np.uint8)

    # Pixel lists: (x, y, color) — EVERY pose is strictly 4-connected from shoulder socket to hand!
    pts = []
    if not is_back:
        if side == "near":  # FR Left Arm (shoulder socket x=29..30, y=46)
            if pose == "far_back":
                pts = [
                    (29,46,w_hi),(30,46,w_hi),
                    (28,47,w_hi),(29,47,w_hi),
                    (27,48,w_hi),(28,48,w_md),
                    (26,49,w_md),(27,49,w_sh),
                    (25,50,sk),  (26,50,sk),
                ]
            elif pose == "mid_back":
                pts = [
                    (29,46,w_hi),(30,46,w_hi),
                    (28,47,w_hi),(29,47,w_hi),
                    (28,48,w_hi),(29,48,w_md),
                    (27,49,w_md),(28,49,w_sh),
                    (26,50,sk),  (27,50,sk),
                ]
            elif pose == "neutral":
                pts = [
                    (29,46,w_hi),(30,46,w_hi),
                    (29,47,w_hi),(30,47,w_md),
                    (28,48,w_hi),(29,48,w_md),
                    (28,49,w_md),(29,49,w_sh),
                    (27,50,sk),  (28,50,sk),
                ]
            elif pose == "mid_fwd":
                pts = [
                    (29,46,w_hi),(30,46,w_hi),
                    (29,47,w_hi),(30,47,w_hi),
                    (29,48,w_md),(30,48,w_hi),
                    (30,49,w_md),(31,49,w_hi),
                    (31,50,sk),  (32,50,sk),
                ]
            elif pose == "far_fwd":
                pts = [
                    (29,46,w_hi),(30,46,w_hi),
                    (30,47,w_hi),(31,47,w_hi),
                    (30,48,w_md),(31,48,w_hi),(32,48,w_hi),
                    (31,49,w_sh),(32,49,sk),  (33,49,sk),
                ]
        else:  # FR Right Arm (far side, shoulder socket x=38, y=46)
            if pose == "far_back":
                pts = [
                    (38,46,w_hi),
                    (38,47,w_md),(39,47,w_sh),
                    (38,48,w_sh),(39,48,w_md),
                    (39,49,sk),
                ]
            elif pose == "mid_back":
                pts = [
                    (38,46,w_hi),
                    (38,47,w_hi),(39,47,w_md),
                    (38,48,w_md),(39,48,w_sh),
                    (39,49,w_sh),(39,50,sk),
                ]
            elif pose == "neutral":
                pts = [
                    (38,46,w_hi),
                    (38,47,w_hi),(39,47,w_md),
                    (39,48,w_hi),(40,48,w_md),
                    (39,49,w_sh),(40,49,w_md),
                    (40,50,sk),  (41,50,sk),
                ]
            elif pose == "mid_fwd":
                pts = [
                    (38,46,w_hi),(39,46,w_hi),
                    (39,47,w_hi),(40,47,w_md),
                    (40,48,w_hi),(41,48,w_md),
                    (41,49,sk),  (42,49,sk),
                ]
            elif pose == "far_fwd":
                pts = [
                    (38,46,w_hi),(39,46,w_hi),
                    (39,47,w_hi),(40,47,w_hi),(41,47,w_md),
                    (40,48,w_sh),(41,48,w_md),(42,48,sk),
                    (42,49,sk),
                ]
    else:  # is_back == True (BR 3/4 view)
        if side == "near":  # BR Right Arm (viewer's right, shoulder socket x=38, y=46)
            if pose == "far_back":
                pts = [
                    (38,46,w_hi),
                    (38,47,w_hi),(39,47,w_md),
                    (38,48,w_hi),(39,48,w_md),
                    (38,49,w_md),(39,49,w_sh),
                    (38,50,sk),  (39,50,sk),
                ]
            elif pose == "mid_back":
                pts = [
                    (38,46,w_hi),
                    (38,47,w_hi),(39,47,w_hi),
                    (38,48,w_md),(39,48,w_hi),
                    (39,49,w_md),(40,49,w_sh),
                    (39,50,sk),  (40,50,sk),
                ]
            elif pose == "neutral":
                pts = [
                    (38,46,w_hi),
                    (38,47,w_hi),(39,47,w_hi),
                    (39,48,w_hi),(40,48,w_md),
                    (39,49,w_sh),(40,49,w_hi),
                    (41,50,sk),  (40,50,sk),
                ]
            elif pose == "mid_fwd":
                pts = [
                    (38,46,w_hi),(39,46,w_hi),
                    (39,47,w_hi),(40,47,w_hi),
                    (40,48,w_hi),(41,48,w_md),
                    (41,49,sk),  (42,49,sk),
                ]
            elif pose == "far_fwd":
                pts = [
                    (38,46,w_hi),(39,46,w_hi),
                    (39,47,w_hi),(40,47,w_hi),(41,47,w_md),
                    (40,48,w_sh),(41,48,w_md),(42,48,sk),
                    (42,49,sk),
                ]
        else:  # BR Left Arm (far side behind hair, shoulder socket x=29, y=47)
            if pose == "far_back":
                pts = [
                    (29,47,w_md),(28,48,w_hi),(29,48,w_md),
                    (27,49,w_md),(28,49,w_sh),
                    (26,50,sk),  (27,50,sk),
                ]
            elif pose == "mid_back":
                pts = [
                    (29,47,w_md),(28,48,w_md),(29,48,w_sh),
                    (28,49,w_sh),(27,50,sk),  (28,50,sk),
                ]
            elif pose == "neutral":
                pts = [
                    (29,48,w_md),(28,49,w_md),(29,49,w_sh),
                    (28,50,sk),
                ]
            elif pose in ("mid_fwd", "far_fwd"):
                pts = [(29,48,w_sh),(29,49,w_sh)]

    for x, y, col in pts:
        ny = y + dy
        if 0 <= x < W and 0 <= ny < H:
            out[ny, x] = col
    return _ensure_1px_outline(out)


def _make_slim_leg_layer(H, W, phase_idx, is_far=False, stand_mode=None, x_off=0):
    """
    Hand-crafted, 100% 4-connected slim leg + Lance-Knight-inspired shaped chibi snow boot
    for BOTH Idle & all 12 Run phases:
      - Slender 2px thigh/knee/cuff/ankle tapering into a cute 3px flared boot vamp & flat sole
        (referencing 02_lance_knight's crisp 3/4 angled chibi boot silhouette!)
      - Preserves Iris's signature Idle snow-boot palette:
        peach thigh (#F8DEC6) + cream knee (#FEF4DA) + slate-blue cuff (#A0ACC6)
        + white upper (#FCFAF6) + cool crease (#CED6E6) + sky-navy strap (#4878B6).
    """
    out = np.zeros((H, W, 4), dtype=np.uint8)
    sk    = np.array([224, 184, 158, 255] if is_far else [248, 222, 198, 255], dtype=np.uint8)
    sk_hi = np.array([248, 222, 198, 255] if is_far else [254, 244, 218, 255], dtype=np.uint8)
    cuff  = np.array([160, 172, 198, 255], dtype=np.uint8)   # #A0ACC6 signature boot cuff
    w_hi  = np.array([236, 238, 244, 255] if is_far else [252, 250, 246, 255], dtype=np.uint8)
    w_md  = np.array([206, 214, 230, 255] if is_far else [236, 238, 244, 255], dtype=np.uint8)
    w_sh  = np.array([206, 214, 230, 255], dtype=np.uint8)   # #CED6E6 cool ankle crease
    strap = np.array([72, 120, 182, 255], dtype=np.uint8)    # #4878B6 signature sky-navy strap

    toe_dir = "right"
    if stand_mode == "fr_left":
        # Clean straight 2px standing left leg (matching Party8 3/4 FR art style like 05_bard!)
        toe_dir = "right"
        rows = [
            (53, 30, 31, "sk"),
            (54, 30, 31, "sk"),
            (55, 30, 31, "sk_hi"),
            (56, 30, 31, "cuff"),
            (57, 30, 31, "upper"),
            (58, 30, 31, "vamp"),
            (59, 30, 31, "sole"),
        ]
    elif stand_mode == "fr_right":
        # Lance Knight FR Right Boot: 2px ankle (35..36) -> 3px vamp (35..37) -> 3px sole pointing 3/4 right (36..38)!
        toe_dir = "right"
        rows = [
            (53, 35, 36, "sk"),
            (54, 35, 36, "sk"),
            (55, 35, 36, "sk_hi"),
            (56, 35, 36, "cuff"),
            (57, 35, 36, "upper"),
            (58, 35, 37, "vamp"),
            (59, 36, 38, "sole"),
        ]
    elif stand_mode == "br_left":
        # Lance Knight BR Far-Left Heel: compact 2px back-view heel ending 1px higher (y=58 -> outline y=59) for 3/4 depth!
        toe_dir = "back"
        rows = [
            (53, 30, 31, "sk"),
            (54, 30, 31, "sk"),
            (55, 30, 31, "sk_hi"),
            (56, 30, 31, "cuff"),
            (57, 30, 31, "upper"),
            (58, 30, 31, "sole"),
        ]
    elif stand_mode == "br_right":
        # Lance Knight BR Near-Right Boot: 2px ankle (35..36) -> 3px flared foot outward-right (35..37) grounded at y=59!
        toe_dir = "right"
        rows = [
            (53, 35, 36, "sk"),
            (54, 35, 36, "sk"),
            (55, 35, 36, "sk_hi"),
            (56, 35, 36, "cuff"),
            (57, 35, 36, "upper"),
            (58, 35, 37, "vamp"),
            (59, 35, 37, "sole"),
        ]
    else:
        # 12-phase constant-velocity harmonic pendulum stride (1px..2px smooth step EVERY frame!):
        # Extended decisive forward reach (p10/p11/p0) + natural 3/4 hip x_off (+1px for right leg)
        # so the far-right leg extends cleanly forward in stride, with full 2px flesh thighs!
        specs = {
            # --- Stance phase (p0..p5, grounded y=59, smooth backward sweep 38.0 -> 31.0, full 2px thigh y=53..55) ---
            0:  [(53,34,35,"sk"),(54,34,35,"sk"),(55,34,35,"sk_hi"),(56,35,36,"cuff"),(57,36,37,"upper"),(58,36,38,"vamp"),(59,37,39,"sole")],
            1:  [(53,34,35,"sk"),(54,34,35,"sk"),(55,34,35,"sk_hi"),(56,35,36,"cuff"),(57,35,36,"upper"),(58,35,37,"vamp"),(59,36,38,"sole")],
            2:  [(53,33,34,"sk"),(54,33,34,"sk"),(55,33,34,"sk_hi"),(56,34,35,"cuff"),(57,34,35,"upper"),(58,34,36,"vamp"),(59,34,36,"sole")],
            3:  [(53,32,33,"sk"),(54,32,33,"sk"),(55,32,33,"sk_hi"),(56,32,33,"cuff"),(57,32,33,"upper"),(58,32,34,"vamp"),(59,33,35,"sole")],
            4:  [(53,32,33,"sk"),(54,32,33,"sk"),(55,32,33,"sk_hi"),(56,31,32,"cuff"),(57,31,32,"upper"),(58,31,33,"vamp"),(59,31,33,"sole")],
            5:  [(53,31,32,"sk"),(54,31,32,"sk"),(55,31,32,"sk_hi"),(56,30,31,"cuff"),(57,30,31,"upper"),(58,30,32,"vamp"),(59,30,32,"sole")],
            # --- Swing phase (p6..p11, lifted y=58->57->58, smooth forward pendulum 30.5 -> 38.0, full 2px thigh!) ---
            6:  [(53,31,32,"sk"),(54,31,32,"sk"),(55,31,32,"sk_hi"),(56,30,31,"cuff"),(57,29,31,"vamp"),(58,30,31,"sole")],
            7:  [(53,31,32,"sk"),(54,31,32,"sk_hi"),(55,31,32,"cuff"),(56,31,33,"vamp"),(57,31,32,"sole")],
            8:  [(53,32,33,"sk"),(54,32,33,"sk_hi"),(55,32,33,"cuff"),(56,32,34,"vamp"),(57,32,34,"sole")],
            9:  [(53,33,34,"sk"),(54,33,34,"sk_hi"),(55,34,35,"cuff"),(56,34,36,"vamp"),(57,34,36,"sole")],
            10: [(53,34,35,"sk"),(54,34,35,"sk_hi"),(55,35,36,"cuff"),(56,36,38,"vamp"),(57,36,38,"sole")],
            11: [(53,34,35,"sk"),(54,34,35,"sk"),(55,34,35,"sk_hi"),(56,35,36,"cuff"),(57,36,38,"vamp"),(58,37,39,"sole")],
        }
        p_mod = phase_idx % 12
        rows = specs[p_mod]

    for y, x0_raw, x1_raw, role in rows:
        if not (0 <= y < H):
            continue
        x0, x1 = x0_raw + x_off, x1_raw + x_off
        for x in range(x0, x1 + 1):
            if not (0 <= x < W):
                continue
            if role == "sk":
                col = sk
            elif role == "sk_hi":
                col = sk_hi
            elif role == "cuff":
                col = cuff
            elif role == "upper":
                col = w_hi if (x == x1 if toe_dir != "left" else x == x0) else w_md
            elif role == "vamp":
                if toe_dir == "left":
                    col = strap if (x == x0) else (w_hi if x == x0 + 1 else w_sh)
                else:
                    col = strap if (x == x1) else (w_hi if x == x1 - 1 else w_sh)
            else:  # sole
                if toe_dir == "left":
                    col = w_hi if (x < x1) else w_sh
                elif toe_dir == "back":
                    col = w_md if (x == x0) else w_hi
                else:
                    col = w_sh if (x == x0 and x1 > x0) else w_hi
            out[y, x] = col
    return _ensure_1px_outline(out)


def render_iris_rig_frame(
    rig,
    torso_dx=0, torso_dy=0,
    head_dx=0, head_dy=0,
    hair_deg=0.0, hair_dx=0.0, hair_dy=0.0,
    arm_near_pose="neutral",
    arm_far_pose="neutral",
    leg_a_phase=0, leg_b_phase=6,
    static_legs=False,
):
    """Compose one crisp 64x64 RGBA slender Iris frame with unbroken 1px #211B2B outline & pixel-perfect limbs."""
    H, W = rig["full"].shape[:2]
    is_b = rig["is_back"]
    out = np.zeros((H, W, 4), dtype=np.uint8)

    # 1. Far Arm (behind torso/hair — pixel-perfect 4-connected slim sleeve!)
    af = _make_slim_arm_layer(H, W, "far", arm_far_pose, is_back=is_b, dy=torso_dy)
    if torso_dx != 0:
        af = _shift_part(af, torso_dx, 0)
    out = _composite_over(out, af)

    # 2. Slim Legs / Lance-Knight-Inspired Shaped Snow Boots (unified across BOTH Idle & 12F Run!)
    if static_legs:
        la = _make_slim_leg_layer(H, W, 0, is_far=is_b, stand_mode=("br_left" if is_b else "fr_left"))
        lb = _make_slim_leg_layer(H, W, 0, is_far=(not is_b), stand_mode=("br_right" if is_b else "fr_right"))
    else:
        # In FR: leg_a (Left) is NEAR (bright, on top), leg_b (Right) is FAR (cool-shaded, behind, +1px 3/4 right hip offset)
        # In BR: leg_b (Right) is NEAR (bright, on top, +1px 3/4 right hip offset), leg_a (Left) is FAR (cool-shaded, behind)
        la = _make_slim_leg_layer(H, W, leg_a_phase, is_far=is_b, x_off=0)
        lb = _make_slim_leg_layer(H, W, leg_b_phase, is_far=(not is_b), x_off=1)
    if is_b:
        out = _composite_over(out, la)
        out = _composite_over(out, lb)
    else:
        out = _composite_over(out, lb)
        out = _composite_over(out, la)

    # 3. Flowing Back Hair Tail (behind torso on FR; OVER upper back & under veil on BR!)
    hx, hy = rig["hair_piv"]
    ht = _rotate_rotsprite(rig["hair_tail"], hx, hy, hair_deg, head_dx + hair_dx, head_dy + hair_dy)
    ht = _ensure_1px_outline(ht, skip_center=(hx + head_dx + hair_dx, hy + head_dy + hair_dy), skip_r=2.8)
    if not is_b:
        out = _composite_over(out, ht)

    # 4. Slender Torso + Pinched Navy Corset + Crisp Unwarped A-line Mini-Skirt!
    torso = _shift_part(rig["torso"], torso_dx, torso_dy)
    out = _composite_over(out, torso)

    # 5. Near Slender Arm (pixel-perfect 4-connected swinging white sleeve, ZERO forks or floating hands!)
    an = _make_slim_arm_layer(H, W, "near", arm_near_pose, is_back=is_b, dy=torso_dy)
    if torso_dx != 0:
        an = _shift_part(an, torso_dx, 0)
    out = _composite_over(out, an)

    # 6. Flowing Back Hair Tail (on BR, drapes cleanly over upper capelet back!)
    if is_b:
        out = _composite_over(out, ht)

    # 7. Crisp Unmodified Native Head + Veil + Face (ZERO boiling, ZERO blur!)
    head = _shift_part(rig["head"], head_dx, head_dy)
    out = _composite_over(out, head)

    # 8. Prune any isolated 1px detached specks from rotation & seal crisp 1px #211B2B silhouette!
    out = pe.prune_small(out, min_px=6)
    out = _ensure_1px_outline(out)
    return out


def build_iris_smooth_idle_8f(rig_fr, rig_br, base_fr_arr):
    """
    Boss-grade 12F living Idle (@ 9.5 FPS) for slender Iris: rock-solid planted boots,
    locked head+torso 12-step breath (ZERO neck phase split!), zero hair flicker,
    crisp pixel-perfect neutral sleeves, and 3-step smooth blink!
    """
    chest_dy = [0, 0, 0, -1, -1, -1, -1, -1, 0, 0, 0, 0]
    head_dy  = [0, 0, 0, -1, -1, -1, -1, -1, 0, 0, 0, 0]
    hair_deg = [0] * 12

    def anim(rig):
        frames = []
        for fi in range(12):
            arr = render_iris_rig_frame(
                rig,
                torso_dy=chest_dy[fi],
                head_dy=head_dy[fi],
                hair_deg=float(hair_deg[fi]),
                arm_near_pose="neutral",
                arm_far_pose="neutral",
                static_legs=True,
            )
            frames.append(Image.fromarray(arr, "RGBA"))
        return frames

    fr_frames = anim(rig_fr)
    br_frames = anim(rig_br)
    idle_by_dir = {
        "front_right": fr_frames,
        "front_left":  [ImageOps.mirror(im) for im in fr_frames],
        "back_right":  br_frames,
        "back_left":   [ImageOps.mirror(im) for im in br_frames],
    }
    bh, bc = pe.build_blink_2f(np.array(fr_frames[0]), CHAR_CFG["eye_top"], CHAR_CFG["eye_bot"], CHAR_CFG["hair_bang"])
    return idle_by_dir, (bh, bc)


def build_iris_smooth_run_12f(rig_fr, rig_br):
    """
    Pixel-Perfect 12-Frame Smooth Walk/Trot Cycle (@ 14 FPS) for Slender 33px Iris:
      - Unbroken 2px-wide pixel-exact legs (`_make_slim_leg_layer`) with ZERO RotSprite twigs,
        ZERO dead-center stacking, ZERO F5->F6/F11->F0 vertical snaps, and 100% consistent near/far leg tracking!
      - Head & torso locked 1:1 (ZERO neck phase split!)
      - Pixel-perfect 5-pose opposite arm pendulum (strictly opposite to legs!)
      - Subtle 2°..4° flowing hair wave & 100% FR/BR synchronization!
    """
    torso_dy = [0, 0, -1, -1, -1, 0,  0, 0, -1, -1, -1, 0]
    head_dy  = [0, 0, -1, -1, -1, 0,  0, 0, -1, -1, -1, 0]

    # Exact 12-frame symmetric opposite arm schedule!
    # At F0 (Leg R front p0, Leg L back p6): Left arm = far_fwd, Right arm = far_back!
    left_arm_poses  = ["far_fwd",  "far_fwd",  "mid_fwd",  "neutral", "mid_back", "far_back",
                       "far_back", "far_back", "mid_back", "neutral", "mid_fwd",  "far_fwd"]
    right_arm_poses = ["far_back", "far_back", "mid_back", "neutral", "mid_fwd",  "far_fwd",
                       "far_fwd",  "far_fwd",  "mid_fwd",  "neutral", "mid_back", "far_back"]

    def build_side(rig):
        is_b = rig["is_back"]
        frames = []
        for fi in range(12):
            th = (2.0 * math.pi * fi) / 12.0
            # Leg R (leg_b) at phase fi (0..11), Leg L (leg_a) exactly 6 frames opposite ((fi+6)%12)!
            leg_b_p = fi
            leg_a_p = (fi + 6) % 12
            h_deg = 3.0 + 1.0 * math.sin(2.0 * th - math.pi * 0.25)

            if not is_b:
                an_pose, af_pose = left_arm_poses[fi], right_arm_poses[fi]
            else:
                an_pose, af_pose = right_arm_poses[fi], left_arm_poses[fi]

            arr = render_iris_rig_frame(
                rig,
                torso_dx=0, torso_dy=torso_dy[fi],
                head_dx=0,  head_dy=head_dy[fi],
                hair_deg=h_deg,
                arm_near_pose=an_pose,
                arm_far_pose=af_pose,
                leg_a_phase=leg_a_p,
                leg_b_phase=leg_b_p,
                static_legs=False,
            )
            ys = np.where(arr[:, :, 3] >= 128)[0]
            if not is_b:
                print(f"  [SLIM 12F FR F{fi:02d}] top_y={int(ys.min())}, bot_y={int(ys.max())}, L_leg=p{leg_a_p:02d}, R_leg=p{leg_b_p:02d}, L_arm={an_pose:8s}")
            frames.append(Image.fromarray(arr, "RGBA"))
        return frames

    return build_side(rig_fr), build_side(rig_br)


def main():
    print(f"=== Building 00_iris (이리스 · 성소 안내자 · NPC · {int(TARGET_H)}px Boss-Grade 12F Run + Smooth 8F Idle) ===")
    # 1. Extract & Zero-Blur Resample Base Idle FR & BR to 33px 2.0-head petite height
    fr_comp = extract_magenta_components(RAW["base_fr"], 1, 1)[0]
    br_comp = extract_magenta_components(RAW["base_br"], 1, 1)[0]

    step_fr = fr_comp[1].shape[0] / TARGET_H
    step_br = br_comp[1].shape[0] / TARGET_H
    fr_q = pe.resample_native_block_grid(fr_comp[0], fr_comp[1], step_fr, PAL_00_IRIS)
    br_q = pe.resample_native_block_grid(br_comp[0], br_comp[1], step_br, PAL_00_IRIS)

    fr_q = reinforce_dark_silhouette_border(pe.seal_outline(fr_q))
    br_q = reinforce_dark_silhouette_border(pe.seal_outline(br_q))

    base_fr_arr = place_in_canvas(fr_q, canvas_sz=64, cx=32, foot_y=60)
    base_br_arr = place_in_canvas(br_q, canvas_sz=64, cx=32, foot_y=60)
    idle_top_y = int(np.where(base_fr_arr[:, :, 3] >= 128)[0].min())
    ey_auto, lx_auto = find_iris_eyes(base_fr_arr)
    print(f"  [IDLE RAW DETECT] top_y={idle_top_y}, ey_auto={ey_auto} (dy={ey_auto-idle_top_y}), lx_auto={lx_auto}")
    base_fr_arr, base_ey, base_lx = polish_iris_healer_face(base_fr_arr, force_ey=ey_auto, force_lx=lx_auto)
    print(f"  [IDLE BASE] FR h={int(np.ptp(np.where(base_fr_arr[:,:,3]>=128)[0]))+1}px (ey={base_ey}, lx={base_lx}), "
          f"BR h={int(np.ptp(np.where(base_br_arr[:,:,3]>=128)[0]))+1}px")

    # 2. Build Surgical Articulated Rigs (FR & BR) calibrated to Iris's exact native pixels
    rig_fr = build_iris_rig(base_fr_arr, is_back=False)
    rig_br = build_iris_rig(base_br_arr, is_back=True)

    # 3. Build Smooth 8F Idle (planted boots + 1F head follow-through + soft hair/sleeve wave) & 12F Smooth Run (@ 15 FPS!)
    idle_override = build_iris_smooth_idle_8f(rig_fr, rig_br, base_fr_arr)
    run_fr_imgs, run_br_imgs = build_iris_smooth_run_12f(rig_fr, rig_br)

    # Remove stale legacy 6f run files so Run/ cleanly holds ONLY the new 12F sheets
    run_dir = os.path.join(pe.PARTY8_DIR, CHAR_CFG["slug"], "Animations", "Run")
    if os.path.isdir(run_dir):
        for fn in os.listdir(run_dir):
            if "_6f" in fn and fn.endswith(".png"):
                os.remove(os.path.join(run_dir, fn))

    # 4. Save full basic-motion package (Idle 8F+Blink, Run 12F, 4-Dir sheets, Preview PNG, Sandbox HTML!)
    pkg = pe.save_character_full_package(
        CHAR_CFG,
        base_fr_arr,
        base_br_arr,
        run_fr_imgs,
        run_br_imgs,
        skills_results=[],
        vfx_specs={},
        idle_override=idle_override,
    )
    print(f"=== 00_iris COMPLETE === Preview: {pkg['preview']} | HTML: {pkg['html']} ({pkg['kb']:.1f} KB)")


if __name__ == "__main__":
    main()
