# -*- coding: utf-8 -*-
"""
Build complete 37px Boss-Matched Basic-Motion package for 00_iris (이리스 · 성소 안내자 · NPC).
- 4-Dir Idle 8F + 2-Stage Smooth Blink (FR/FL/BR/BL)
- 4-Dir Run 6F (FR/FL/BR/BL)
- Empty hands (props reserved for future VFX/events)
- FACE_STYLE_HEALER curved winged-lash eyes matching 04_chronomancer & 05_bard
- Pure #FF00FF chroma-magenta extraction preserving 100% of white veil, fur cuffs, coat, and snow boots!
"""
import os
import sys
import math
from collections import deque
import numpy as np
from PIL import Image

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


def place_by_head_top(spr_arr, target_top_y, canvas_sz=64, cx=32, max_foot_y=60):
    """
    Place sprite centered horizontally by head center (zero horizontal jitter!) and anchored
    vertically to exact target_top_y (locking the 3-level sinusoidal bounce wave 28->29->26!),
    clamping bottom row <= max_foot_y so ground boots never sink below the floor line.
    """
    a = spr_arr[:, :, 3] >= 128
    ys, xs = np.where(a)
    y0, y1 = int(ys.min()), int(ys.max()) + 1
    x0, x1 = int(xs.min()), int(xs.max()) + 1
    crop = spr_arr[y0:y1, x0:x1]
    ch, cw = crop.shape[:2]
    ha = crop[3:13, :, 3] >= 128
    _, hxs = np.where(ha)
    med_x = int(round((int(hxs.min()) + int(hxs.max())) / 2.0)) if len(hxs) > 0 else int(round(float(np.median(xs - x0))))
    px0 = cx - med_x
    py0 = min(target_top_y, max_foot_y - ch + 1)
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


def build_organic_run_6f(base_fr_arr, base_ey, base_lx):
    """
    Extract & Zero-Blur resample organic Chrono-matched NB3 6F Run sheets (FR & BR) with:
      - Exact 3-level head bounce wave locked identically on FR & BR:
        Mid(28) -> Low Squash(29) -> High Air(26) -> Mid(28) -> Low Squash(29) -> High Air(26)
      - Consistent 33px scale & head-centered alignment (zero horizontal wobble!)
      - Unified FACE_STYLE_HEALER eyes locked at (top_y + dy, lx=32) across all 6 FR frames
    """
    run_fr_comps = extract_magenta_components(RAW["run_fr"], 1, 6, min_area=1400)
    run_br_comps = extract_magenta_components(RAW["run_br"], 1, 6, min_area=1400)

    # Use Contact frames (F0, F3) median height -> 33px so Down (F1, F4) naturally squashes ~31-32px!
    ref_h_fr = float(np.median([run_fr_comps[0][1].shape[0], run_fr_comps[3][1].shape[0]]))
    ref_h_br = float(np.median([run_br_comps[0][1].shape[0], run_br_comps[3][1].shape[0]]))
    step_rfr = ref_h_fr / TARGET_H
    step_rbr = ref_h_br / TARGET_H

    # Exact 3-level sinusoidal bounce wave matching 04_chronomancer: Mid(28) -> Down(29) -> Air(26) x 2!
    target_tops = [28, 29, 26, 28, 29, 26]

    run_fr_arrs = []
    for fi, (srgb, smask, _) in enumerate(run_fr_comps):
        q = pe.resample_native_block_grid(srgb, smask, step_rfr, PAL_00_IRIS)
        q = reinforce_dark_silhouette_border(pe.seal_outline(q))
        placed = place_by_head_top(q, target_tops[fi], canvas_sz=64, cx=32, max_foot_y=60)
        run_fr_arrs.append(placed)

    run_fr_arrs = harmonize_iris_run_faces(run_fr_arrs, base_fr_arr, base_ey, base_lx)
    run_fr_imgs = [Image.fromarray(a, "RGBA") for a in run_fr_arrs]

    run_br_imgs = []
    for fi, (srgb, smask, _) in enumerate(run_br_comps):
        q = pe.resample_native_block_grid(srgb, smask, step_rbr, PAL_00_IRIS)
        q = reinforce_dark_silhouette_border(pe.seal_outline(q))
        placed = place_by_head_top(q, target_tops[fi], canvas_sz=64, cx=32, max_foot_y=60)
        ys = np.where(placed[:, :, 3] >= 128)[0]
        print(f"  [RUN BR F{fi}] top_y={int(ys.min())}, bot_y={int(ys.max())}, h={int(ys.max()-ys.min()+1)}px")
        run_br_imgs.append(Image.fromarray(placed, "RGBA"))

    return run_fr_imgs, run_br_imgs


def main():
    print(f"=== Building 00_iris (이리스 · 성소 안내자 · NPC · {int(TARGET_H)}px 2.0등신 기본 모션) ===")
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

    # 2. Build organic, Chrono-matched 6F Run cycle with locked 3-level head bounce (28->29->26 x 2)
    run_fr_imgs, run_br_imgs = build_organic_run_6f(base_fr_arr, base_ey, base_lx)

    # 3. Save full basic-motion package (Idle 8F+Blink, Run 6F, 4-Dir sheets, Preview PNG, Sandbox HTML!)
    pkg = pe.save_character_full_package(
        CHAR_CFG,
        base_fr_arr,
        base_br_arr,
        run_fr_imgs,
        run_br_imgs,
        skills_results=[],
        vfx_specs={},
    )
    print(f"=== 00_iris COMPLETE === Preview: {pkg['preview']} | HTML: {pkg['html']} ({pkg['kb']:.1f} KB)")


if __name__ == "__main__":
    main()
