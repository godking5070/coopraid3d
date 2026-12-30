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
    "run_fps": 15,
    "run_air_frames": [3, 4, 9, 10],
    "face_style": pe.FACE_STYLE_HEALER,
    "eye_top": (24, 118, 134, 255),
    "eye_bot": (56, 202, 178, 255),
    "hair_bang": (250, 224, 190, 255),
}

RAW = {
    "base_fr": os.path.join(pe.BRAIN_DIR, "iris_petite_chibi_fr_idle_v3_1798596742938.jpg"),
    "base_br": os.path.join(pe.BRAIN_DIR, "iris_petite_chibi_br_idle_v3_1798596900059.jpg"),
    "run_fr":  os.path.join(pe.BRAIN_DIR, "iris_petite_chibi_run_fr_6f_arms_fixed_v2_1798630070632.jpg"),
    "run_br":  os.path.join(pe.BRAIN_DIR, "iris_petite_chibi_run_br_6f_v2_1798630183001.jpg"),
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
    """Subtly depth-shade the far/back limb onto Iris's own cool shadow ramp so left/right stride reads clearly."""
    out = arr.copy()
    m = out[:, :, 3] >= 128
    # Map bright white -> cool soft shadow white, warm skin -> shaded skin, preserving #211B2B outline
    remap = {
        (252, 250, 246): (236, 238, 244),
        (236, 238, 244): (206, 214, 230),
        (206, 214, 230): (160, 172, 198),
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
    Surgical Pixel-Calibrated Articulated Rig for 33px Iris (FR & BR), modeled directly on
    boss-reasource's Card 6 rig (`build_card6_rig`):
      - head       : Unmodified crisp head + veil + blue clover pin + healer face (ZERO face boiling!)
      - hair_tail  : Lush wavy peach-blond flowing back-hair tail (RotSprite 2F secondary follow-through!)
      - torso      : Navy bodice + gold brooch + fur collar with clean sealed shoulder backing (ZERO ghost arms!)
      - coat_skirt : Flared white/gold mini-coat skirt hem (y=50..55, subtle stride sway!)
      - arm_near / arm_far : Real native puffy white fur sleeves + tiny hands (RotSprite opposite swing!)
      - leg_a / leg_b      : Real native white fur snow boots + warm skin ankles (RotSprite 12-step figure-8 gait!)
    """
    arr = base_arr.copy()
    H, W = arr.shape[:2]
    a = arr[:, :, 3] >= 128

    skin_c = np.array([248, 222, 198, 255], dtype=np.uint8)
    w_hi   = np.array([252, 250, 246, 255], dtype=np.uint8)
    w_md   = np.array([236, 238, 244, 255], dtype=np.uint8)
    w_sh   = np.array([206, 214, 230, 255], dtype=np.uint8)
    outl   = np.array([33, 27, 43, 255], dtype=np.uint8)

    # 1. Exact Native Snow Boots + Reinforced Skin Ankle Roots (identical coords on FR & BR!)
    leg_a_m = a & _poly_mask((H, W), [(27, 55), (33, 55), (33, 62), (27, 62)])
    leg_b_m = a & _poly_mask((H, W), [(33, 55), (40, 55), (40, 62), (33, 62)])

    def make_leg_core(mask, x_center):
        la = np.zeros_like(arr)
        la[mask] = arr[mask]
        core = _strip_outer_dark_outline(la)
        # Reinforce 2px warm skin upper-leg root (y=54..55) so boot never detaches under flared skirt on high kicks!
        for y in (54, 55):
            for x in (x_center - 1, x_center, x_center + 1):
                if 0 <= x < W:
                    core[y, x] = skin_c
        return core

    leg_a_core = make_leg_core(leg_a_m, 30)
    leg_b_core = make_leg_core(leg_b_m, 36)
    leg_a_raw = np.where(leg_a_m[:, :, None], arr, 0).astype(np.uint8)
    leg_b_raw = np.where(leg_b_m[:, :, None], arr, 0).astype(np.uint8)

    # 2. Separate Flowing Back Hair Tail, Sleeves, Torso, Skirt, and Crisp Native Head
    if not is_back:
        # FR: Left/back flowing hair tail strictly left of shoulder (x=20..27, y=41..51) + 2px root overlap at x=28..29
        hair_tail_m = a & _poly_mask((H, W), [(19, 41), (29, 41), (27, 51), (19, 51)])
        # Near (left) puffy fur sleeve + hand (x=25..31, y=46..51)
        arm_near_m = a & _poly_mask((H, W), [(24, 46), (31, 45), (31, 51), (24, 51)]) & (~_poly_mask((H, W), [(19, 41), (25, 41), (24, 51), (19, 51)]))
        # Far (right) puffy fur sleeve + hand (x=37..43, y=45..52)
        arm_far_m = a & _poly_mask((H, W), [(37, 45), (43, 45), (43, 52), (37, 52)])

        # Clean arm cores (outline-stripped + reinforced shoulder root so sleeve never gaps!)
        arm_near_raw = np.where(arm_near_m[:, :, None], arr, 0).astype(np.uint8)
        arm_near_core = _strip_outer_dark_outline(arm_near_raw)
        for y in (46, 47):
            for x in (29, 30):
                arm_near_core[y, x] = w_hi
        arm_near_core[48, 29] = w_md
        # Make near cuff + tiny warm hand crisp & readable!
        arm_near_core[49, 26] = skin_c
        arm_near_core[49, 27] = w_hi

        arm_far_raw = np.where(arm_far_m[:, :, None], arr, 0).astype(np.uint8)
        arm_far_core = _strip_outer_dark_outline(arm_far_raw)
        for y in (46, 47):
            for x in (37, 38):
                arm_far_core[y, x] = w_md
        arm_far_core[49, 40] = skin_c
        arm_far_core = _shade_far_limb(arm_far_core)

        # Hair tail core (strip outer outline only at outer tips so RotSprite stays fluffy!)
        hair_tail_raw = np.where(hair_tail_m[:, :, None], arr, 0).astype(np.uint8)
        hair_tail_core = _strip_outer_dark_outline(hair_tail_raw)

        # Upper head + veil + bangs + healer face (y=28..45, excluding lower hair_tail left of x=27 below y=42)
        head_m = a & (np.arange(H)[:, None] <= 44) & (~(hair_tail_m & (np.arange(H)[:, None] >= 42) & (np.arange(W)[None, :] <= 26)))
        head_arr = np.where(head_m[:, :, None], arr, 0).astype(np.uint8)

        # Torso (y=43..51) with cleanly painted shoulder/coat backing where sleeves were excised!
        torso_m = a & (np.arange(H)[:, None] >= 43) & (np.arange(H)[:, None] <= 51) & (~hair_tail_m) & (~arm_far_m)
        torso_arr = np.where(torso_m[:, :, None], arr, 0).astype(np.uint8)
        # Cleanly paint white coat shoulder backing behind near sleeve & right edge behind far sleeve
        for y in range(46, 51):
            for x in range(25, 29):
                torso_arr[y, x] = 0
            torso_arr[y, 28] = outl
            torso_arr[y, 29] = w_md
            torso_arr[y, 30] = w_hi
            torso_arr[y, 38] = w_md
            torso_arr[y, 39] = outl
            for x in range(40, 43):
                torso_arr[y, x] = 0

        # Flared Coat Skirt Hem (y=50..55)
        skirt_m = a & (np.arange(H)[:, None] >= 50) & (np.arange(H)[:, None] <= 55) & (~leg_a_m) & (~leg_b_m)
        skirt_arr = np.where(skirt_m[:, :, None], arr, 0).astype(np.uint8)

        return {
            "is_back": False,
            "full": arr,
            "head": head_arr,
            "hair_tail": hair_tail_core, "hair_piv": (28.0, 41.5),
            "torso": torso_arr,
            "skirt": skirt_arr, "skirt_piv": (33.5, 50.5),
            "arm_near": arm_near_core, "arm_near_piv": (29.8, 46.2),
            "arm_far":  arm_far_core,  "arm_far_piv":  (37.5, 46.5),
            "leg_a": leg_a_core, "leg_a_raw": leg_a_raw, "leg_a_piv": (30.5, 55.0),
            "leg_b": leg_b_core, "leg_b_raw": leg_b_raw, "leg_b_piv": (35.5, 55.0),
        }
    else:
        # BR: Lush flowing back hair mass below veil (y=42..51, x=20..36)
        hair_tail_m = a & _poly_mask((H, W), [(19, 42), (37, 42), (36, 51), (19, 51)])
        # Viewer-right sleeve + hand (her Right arm, x=36..43, y=46..52)
        arm_near_m = a & _poly_mask((H, W), [(36, 46), (43, 46), (43, 52), (36, 52)])
        arm_near_raw = np.where(arm_near_m[:, :, None], arr, 0).astype(np.uint8)
        arm_near_core = _strip_outer_dark_outline(arm_near_raw)
        for y in (47, 48):
            for x in (37, 38):
                arm_near_core[y, x] = w_hi
        arm_near_core[50, 41] = 0
        arm_near_core[50, 40] = skin_c

        # Viewer-left far sleeve core (peeking cleanly behind hair when her Left arm swings back!)
        arm_far_core = np.zeros_like(arr)
        for y, x, col in [
            (47, 27, w_md), (47, 28, w_md),
            (48, 26, w_md), (48, 27, w_hi), (48, 28, w_sh),
            (49, 25, w_sh), (49, 26, w_md), (49, 27, w_sh),
            (50, 25, skin_c), (50, 26, skin_c),
        ]:
            arm_far_core[y, x] = col
        arm_far_core = _shade_far_limb(arm_far_core)

        hair_tail_raw = np.where(hair_tail_m[:, :, None], arr, 0).astype(np.uint8)
        hair_tail_core = _strip_outer_dark_outline(hair_tail_raw)

        # Upper head + white veil + blue clover pin (y=28..44)
        head_m = a & (np.arange(H)[:, None] <= 43)
        head_arr = np.where(head_m[:, :, None], arr, 0).astype(np.uint8)

        # Back coat torso (y=44..51, clean sealed right edge where arm_near was excised!)
        torso_m = a & (np.arange(H)[:, None] >= 44) & (np.arange(H)[:, None] <= 51) & (~hair_tail_m) & (~arm_near_m)
        torso_arr = np.where(torso_m[:, :, None], arr, 0).astype(np.uint8)
        for y in range(47, 51):
            torso_arr[y, 37] = w_hi
            torso_arr[y, 38] = w_md
            torso_arr[y, 39] = outl
            for x in range(40, 43):
                torso_arr[y, x] = 0

        # Flared Back Coat Skirt Hem (y=50..55)
        skirt_m = a & (np.arange(H)[:, None] >= 50) & (np.arange(H)[:, None] <= 55) & (~leg_a_m) & (~leg_b_m)
        skirt_arr = np.where(skirt_m[:, :, None], arr, 0).astype(np.uint8)

        return {
            "is_back": True,
            "full": arr,
            "head": head_arr,
            "hair_tail": hair_tail_core, "hair_piv": (30.0, 42.5),
            "torso": torso_arr,
            "skirt": skirt_arr, "skirt_piv": (33.0, 50.5),
            "arm_near": arm_near_core, "arm_near_piv": (37.5, 46.8),
            "arm_far":  arm_far_core,  "arm_far_piv":  (28.0, 47.0),
            "leg_a": leg_a_core, "leg_a_raw": leg_a_raw, "leg_a_piv": (30.5, 55.0),
            "leg_b": leg_b_core, "leg_b_raw": leg_b_raw, "leg_b_piv": (35.5, 55.0),
        }


def render_iris_rig_frame(
    rig,
    torso_dx=0, torso_dy=0,
    head_dx=0, head_dy=0,
    hair_deg=0.0, hair_dx=0.0, hair_dy=0.0,
    skirt_deg=0.0, skirt_dx=0.0, skirt_dy=0.0,
    arm_near_deg=0.0, arm_near_dx=0.0, arm_near_dy=0.0,
    arm_far_deg=0.0,  arm_far_dx=0.0,  arm_far_dy=0.0,
    leg_a_spec=(0.0, 0.0, 0.0, False),  # (dx, dy, deg, is_far_shaded)
    leg_b_spec=(0.0, 0.0, 0.0, False),
    static_legs=False,
):
    """Compose one crisp 64x64 RGBA Iris frame from articulated native parts with unbroken 1px #211B2B outline."""
    H, W = rig["full"].shape[:2]
    is_b = rig["is_back"]
    out = np.zeros((H, W, 4), dtype=np.uint8)

    # 1. Far Arm (behind torso/hair)
    afx, afy = rig["arm_far_piv"]
    af = _rotate_rotsprite(rig["arm_far"], afx, afy, arm_far_deg, torso_dx + arm_far_dx, torso_dy + arm_far_dy)
    af = _ensure_1px_outline(af, skip_center=(afx + torso_dx + arm_far_dx, afy + torso_dy + arm_far_dy), skip_r=2.0)
    out = _composite_over(out, af)

    # 2. Legs / Snow Boots (far/receding leg drawn first, near/front leg drawn on top!)
    if static_legs:
        la = rig["leg_a_raw"].copy()
        lb = rig["leg_b_raw"].copy()
        # Bridge 1px ankle seam when torso lifts on Idle inhale (exact boss_party8_engine technique!)
        if torso_dy < 0:
            for lraw in (la, lb):
                top_r = np.zeros_like(lraw)
                top_r[55, :] = lraw[55, :]
                out = _composite_over(out, _shift_part(top_r, 0, -1))
        out = _composite_over(out, la)
        out = _composite_over(out, lb)
    else:
        def mk_leg(core, piv, spec):
            ldx, ldy, ldeg, is_far = spec
            src = _shade_far_limb(core) if is_far else core
            rot = _rotate_rotsprite(src, piv[0], piv[1], ldeg, torso_dx + ldx, ldy)
            # Clamp sole strictly to <= y=59 so its 1px dark outline lands cleanly on floor y=60!
            rot[60:, :, :] = 0
            return _ensure_1px_outline(rot, skip_center=(piv[0] + torso_dx + ldx, piv[1] + ldy - 1), skip_r=1.8)

        la = mk_leg(rig["leg_a"], rig["leg_a_piv"], leg_a_spec)
        lb = mk_leg(rig["leg_b"], rig["leg_b_piv"], leg_b_spec)
        # Draw far-shaded leg underneath near-bright leg
        if leg_b_spec[3] and not leg_a_spec[3]:
            out = _composite_over(out, lb)
            out = _composite_over(out, la)
        else:
            out = _composite_over(out, la)
            out = _composite_over(out, lb)

    # 3. Flowing Back Hair Tail (behind torso/coat on FR; OVER upper torso & under veil on BR!)
    hx, hy = rig["hair_piv"]
    ht = _rotate_rotsprite(rig["hair_tail"], hx, hy, hair_deg, head_dx + hair_dx, head_dy + hair_dy)
    ht = _ensure_1px_outline(ht, skip_center=(hx + head_dx + hair_dx, hy + head_dy + hair_dy), skip_r=3.2)
    if not is_b:
        out = _composite_over(out, ht)

    # 4. Flared Coat Skirt Hem + Upper Torso
    skx, sky = rig["skirt_piv"]
    skirt = _rotate_rotsprite(rig["skirt"], skx, sky, skirt_deg, torso_dx + skirt_dx, torso_dy + skirt_dy)
    skirt = _ensure_1px_outline(skirt, skip_center=(skx + torso_dx + skirt_dx, sky + torso_dy + skirt_dy - 1), skip_r=3.5)
    torso = _shift_part(rig["torso"], torso_dx, torso_dy)
    out = _composite_over(out, skirt)
    out = _composite_over(out, torso)

    # 5. Near Arm (front puffy fur sleeve swinging cleanly over coat!)
    anx, any_ = rig["arm_near_piv"]
    an = _rotate_rotsprite(rig["arm_near"], anx, any_, arm_near_deg, torso_dx + arm_near_dx, torso_dy + arm_near_dy)
    an = _ensure_1px_outline(an, skip_center=(anx + torso_dx + arm_near_dx, any_ + torso_dy + arm_near_dy), skip_r=2.2)
    out = _composite_over(out, an)

    # 6. Flowing Back Hair Tail (on BR, drapes smoothly over upper coat back!)
    if is_b:
        out = _composite_over(out, ht)

    # 7. Crisp Unmodified Native Head + Veil + Face (ZERO boiling, ZERO blur!)
    head = _shift_part(rig["head"], head_dx, head_dy)
    out = _composite_over(out, head)

    # 8. Prune any isolated 1px detached specks from small-angle rotation & seal crisp 1px #211B2B silhouette!
    out = pe.prune_small(out, min_px=6)
    out = _ensure_1px_outline(out)
    return out


def build_iris_smooth_idle_8f(rig_fr, rig_br, base_fr_arr):
    """
    Boss-grade 8F living Idle with rock-solid planted snow boots, 1-frame head follow-through,
    gentle Scale2x billowing hair breeze, and soft breathing sleeve sway (ZERO hair splitting!).
    """
    chest_dy = [0,  0, -1, -1, -1,  0,  0,  0]
    head_dy  = [0,  0,  0, -1, -1, -1,  0,  0]
    hair_deg = [0,  1,  3,  5,  5,  3,  1,  0]
    arm_deg  = [0,  1,  3,  4,  3,  1,  0, -1]

    def anim(rig):
        frames = []
        for fi in range(8):
            arr = render_iris_rig_frame(
                rig,
                torso_dy=chest_dy[fi],
                head_dy=head_dy[fi],
                hair_deg=float(hair_deg[fi]),
                skirt_dy=chest_dy[fi],
                arm_near_deg=float(arm_deg[fi]),
                arm_far_deg=float(-arm_deg[fi]),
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
    bh, bc = pe.build_blink_2f(base_fr_arr, CHAR_CFG["eye_top"], CHAR_CFG["eye_bot"], CHAR_CFG["hair_bang"])
    return idle_by_dir, (bh, bc)


def build_iris_smooth_run_12f(rig_fr, rig_br):
    """
    Boss-Resource-Grade 12-Frame Smooth Run Cycle (@ 15 FPS · 6 micro-frames per step x 2 symmetric steps):
      - Max 1px vertical step per frame: top_y = [28, 29, 28, 27, 26, 27] x 2 (ZERO 3px snaps!)
      - Continuous 12-step figure-8 running snow-boot gait (Contact->Down->Pass->Push->Peak->Reach)
      - Smooth 12-step opposite puffy fur-sleeve pendulum via 4x Scale2x EPX RotSprite
      - Flowing wavy back-hair tail with 2-frame follow-through lag & flared coat hem sway
      - 100% anatomically synchronized between FR (3/4 front-right) and BR (3/4 back-right)
    """
    # Exact 12-frame continuous vertical & forward lean wave (at most 1px delta per frame!)
    torso_dy = [ 0,  1,  0, -1, -2, -1,   0,  1,  0, -1, -2, -1]
    head_dy  = [ 0,  1,  0, -1, -2, -1,   0,  1,  0, -1, -2, -1]
    torso_dx = [ 0,  0,  0,  1,  1,  0,   0,  0,  0,  1,  1,  0]
    head_dx  = [ 0,  0,  1,  1,  1,  0,   0,  0,  1,  1,  1,  0]

    # Flowing hair secondary wave (2-frame phase lag behind vertical bounce!)
    hair_deg = [ 8.0, 12.0, 14.0,  7.0,  2.0,  4.0,   8.0, 12.0, 14.0,  7.0,  2.0,  4.0]
    skirt_deg = [-4.0, -2.0,  0.0,  3.0,  5.0,  2.0,   4.0,  2.0,  0.0, -3.0, -5.0, -2.0]
    skirt_dy = [ 0,  1,  1,  0, -1, -1,   0,  1,  1,  0, -1, -1]

    # Continuous 12-step figure-8 gait in ABSOLUTE HIP-CENTER coordinates (hip_cx = 33.0)!
    # Because leg_a rests at x=30.5 and leg_b rests at x=35.5, converting (target_x -> actual_dx)
    # guarantees 100.0% IDENTICAL symmetrical strides on Half A (F0..F5) and Half B (F6..F11)!
    # Each tuple: (target_x_from_hip33, dy, deg)
    # Negative deg = foot swung forward-right (CCW); Positive deg = foot kicked back-left (CW)!
    HIP_CX = 33.0
    half_stance_push = [
        ( 4.2,  0.8, -24.0),  # F0 Contact: front foot landed forward-right on floor (y=60)
        ( 2.0,  0.4,  -9.0),  # F1 Down: planted under front weight on floor (y=60)
        (-0.2,  0.2,   4.0),  # F2 Pass: supporting straight under center hip (y=60)
        (-2.4, -0.4,  18.0),  # F3 Push-off: driving back-left off toe
        (-4.4, -1.8,  32.0),  # F4 Air Peak: full back-left kick in mid-air
        (-4.0, -1.2,  28.0),  # F5 Reach: trailing back-left descending
    ]
    half_swing_drive = [
        (-4.0, -0.6,  26.0),  # F0 Contact: back foot pushing/trailing back-left
        (-3.6, -1.8,  30.0),  # F1 Down: lifting heel up behind
        (-1.2, -2.2,  10.0),  # F2 Pass: passing tucked neatly underneath skirt
        ( 1.6, -2.5, -14.0),  # F3 Push-off: driving knee forward-up
        ( 4.2, -2.4, -28.0),  # F4 Air Peak: high forward knee lift in mid-air
        ( 4.4, -0.8, -26.0),  # F5 Reach: extending forward-down toward Contact B!
    ]
    # Leg R (leg_b, rest x=35.5) leads on Half A (F0..F5), swings on Half B (F6..F11)
    leg_r_traj = half_stance_push + half_swing_drive
    # Leg L (leg_a, rest x=30.5) trails/swings on Half A (F0..F5), leads on Half B (F6..F11)
    leg_l_traj = half_swing_drive + half_stance_push

    # Opposite arm pendulum (12-step smooth cosine wave; negative = forward-right, positive = back-left!)
    # At F0, Leg R is forward -> Left arm swings FORWARD (-30°), Right arm swings BACK (+24°)!
    left_arm_deg  = [-30.0, -24.0, -10.0,  10.0,  24.0,  30.0,   30.0,  24.0,  10.0, -10.0, -24.0, -30.0]
    right_arm_deg = [ 24.0,  18.0,   6.0,  -8.0, -20.0, -26.0,  -26.0, -20.0,  -6.0,   8.0,  20.0,  24.0]

    def build_side(rig):
        is_b = rig["is_back"]
        rest_ax = rig["leg_a_piv"][0]
        rest_bx = rig["leg_b_piv"][0]
        frames = []
        for fi in range(12):
            tx_l, ldy_l, ldeg_l = leg_l_traj[fi]
            tx_r, ldy_r, ldeg_r = leg_r_traj[fi]
            # Convert hip-centered target_x into each leg's exact pixel offset!
            ldx_l = (HIP_CX + tx_l) - rest_ax
            ldx_r = (HIP_CX + tx_r) - rest_bx
            # Depth shading: in FR, Right leg (leg_b) is far; in BR, Left leg (leg_a) is far!
            leg_a_spec = (ldx_l, ldy_l, ldeg_l, is_b)
            leg_b_spec = (ldx_r, ldy_r, ldeg_r, not is_b)

            if not is_b:
                # FR: arm_near = Left arm, arm_far = Right arm
                an_deg = left_arm_deg[fi]
                af_deg = right_arm_deg[fi]
                an_dx  = 1.0 if an_deg < -16 else (-0.6 if an_deg > 16 else 0.0)
                af_dx  = 0.8 if af_deg < -14 else (-0.5 if af_deg > 14 else 0.0)
            else:
                # BR: arm_near = Right arm (viewer's right!), arm_far = Left arm (viewer's left!)
                an_deg = right_arm_deg[fi]
                af_deg = left_arm_deg[fi]
                an_dx  = 0.8 if an_deg < -16 else (-0.6 if an_deg > 16 else 0.0)
                af_dx  = -0.8 if af_deg > 16 else 0.4

            arr = render_iris_rig_frame(
                rig,
                torso_dx=torso_dx[fi], torso_dy=torso_dy[fi],
                head_dx=head_dx[fi],   head_dy=head_dy[fi],
                hair_deg=hair_deg[fi], hair_dx=-0.5 if head_dx[fi] > 0 else 0.0,
                skirt_deg=skirt_deg[fi], skirt_dy=skirt_dy[fi],
                arm_near_deg=an_deg, arm_near_dx=an_dx,
                arm_far_deg=af_deg,  arm_far_dx=af_dx,
                leg_a_spec=leg_a_spec,
                leg_b_spec=leg_b_spec,
                static_legs=False,
            )
            ys = np.where(arr[:, :, 3] >= 128)[0]
            if not is_b:
                print(f"  [12F RUN FR F{fi:02d}] top_y={int(ys.min())}, bot_y={int(ys.max())}, hdy={head_dy[fi]:+d}, L_arm={an_deg:+5.1f}°, R_tx={tx_r:+.1f}, L_tx={tx_l:+.1f}")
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
