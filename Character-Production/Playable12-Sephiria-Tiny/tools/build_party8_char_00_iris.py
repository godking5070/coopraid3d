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
    "run_fr":  os.path.join(pe.BRAIN_DIR, "iris_run_front_right_6f_edited_1798628718370.jpg"),
    "run_br":  os.path.join(pe.BRAIN_DIR, "iris_run_back_right_6f_edited_v2_1798628840384.jpg"),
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


def _draw_outlined_shape(canvas, pixels_with_colors, outline_col=(33, 27, 43, 255)):
    """Stamp interior pixels onto canvas and wrap them cleanly with a 1px dark outline."""
    H, W = canvas.shape[:2]
    # First stamp 1px dark 4-neighbor outline around all interior pixels
    occ = {(x, y) for (x, y, _) in pixels_with_colors}
    outl = np.array(outline_col, dtype=np.uint8)
    for x, y in occ:
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            nx, ny = x + dx, y + dy
            if (nx, ny) not in occ and 0 <= nx < W and 0 <= ny < H:
                canvas[ny, nx] = outl
    # Then stamp interior colors on top
    for x, y, col in pixels_with_colors:
        if 0 <= x < W and 0 <= y < H:
            canvas[y, x] = np.array(col, dtype=np.uint8)


def _draw_running_boot(canvas, pose, is_front_leg, hip_dy=0):
    """
    Draw one crisp 1px-outlined white fur snow boot + ankle for a given run phase:
      - 'fwd_ground'  : Front leg landed forward-right (sole at y=60)
      - 'back_ground' : Back leg trailing back-left (toe pushing off at y=59)
      - 'down_plant'  : Supporting leg planted vertically under center (sole at y=60)
      - 'down_tuck'   : Passing leg tucked neatly behind supporting leg (lifted y=56..58)
      - 'air_drive'   : Front leg bent & lifted forward-up in mid-air (y=54..58)
      - 'air_push'    : Back leg kicking back-left in mid-air (y=55..59)
    Front/near leg uses bright warm-white & light skin; back/far leg uses depth-shaded cool white & shaded skin
    so left/right alternation is 100% unmistakable!
    """
    if is_front_leg:
        skin = (248, 222, 198, 255)
        w_hi = (252, 250, 246, 255)
        w_md = (236, 238, 244, 255)
        w_sh = (206, 214, 230, 255)
        gold = (214, 164, 68, 255)
    else:
        skin = (224, 184, 158, 255)
        w_hi = (236, 238, 244, 255)
        w_md = (206, 214, 230, 255)
        w_sh = (160, 172, 198, 255)
        gold = (156, 112, 46, 255)

    px = []
    if pose == "fwd_ground":
        # Forward-right diagonal stride landing on ground (sole outline y=60 -> interior y=59)
        px = [
            (34, 55, skin), (35, 55, skin),
            (35, 56, skin), (36, 56, skin),
            (35, 57, w_hi), (36, 57, w_hi), (37, 57, w_md),
            (36, 58, w_md), (37, 58, gold), (38, 58, w_hi),
            (36, 59, w_sh), (37, 59, w_hi), (38, 59, w_hi), (39, 59, w_md),
        ]
    elif pose == "back_ground":
        # Back-left diagonal trailing stride (lifted heel, toe push-off y=58..59)
        px = [
            (30, 55, skin), (31, 55, skin),
            (29, 56, skin), (30, 56, w_hi),
            (27, 57, w_hi), (28, 57, w_hi), (29, 57, w_md),
            (26, 58, w_hi), (27, 58, gold), (28, 58, w_sh),
            (26, 59, w_sh), (27, 59, w_md),
        ]
    elif pose == "down_plant":
        # Supporting leg planted straight vertically under center (sole outline y=60 -> interior y=59)
        px = [
            (32, 56, skin), (33, 56, skin), (34, 56, skin),
            (32, 57, w_hi), (33, 57, w_hi), (34, 57, w_md),
            (32, 58, w_md), (33, 58, gold), (34, 58, w_hi),
            (32, 59, w_sh), (33, 59, w_hi), (34, 59, w_hi), (35, 59, w_md),
        ]
    elif pose == "down_tuck":
        # Passing leg tucked compactly behind & slightly lifted off ground (y=56..58)
        px = [
            (29, 56, skin), (30, 56, skin),
            (28, 57, w_hi), (29, 57, w_md), (30, 57, w_sh),
            (28, 58, w_sh), (29, 58, w_md),
        ]
    elif pose == "air_drive":
        # Mid-air forward knee-lift drive (2px above ground, interior y=54..57)
        px = [
            (34, 54, skin), (35, 54, skin),
            (35, 55, w_hi), (36, 55, w_hi), (37, 55, w_md),
            (35, 56, w_md), (36, 56, gold), (37, 56, w_hi), (38, 56, w_hi),
            (36, 57, w_sh), (37, 57, w_hi), (38, 57, w_md),
        ]
    elif pose == "air_push":
        # Mid-air back-left kick push-off (interior y=54..58)
        px = [
            (29, 54, skin), (30, 54, skin),
            (28, 55, skin), (29, 55, w_hi),
            (26, 56, w_hi), (27, 56, w_hi), (28, 56, w_md),
            (25, 57, w_hi), (26, 57, gold), (27, 57, w_sh),
            (25, 58, w_sh), (26, 58, w_md),
        ]

    _draw_outlined_shape(canvas, px)


def _draw_running_arm(canvas, side, pose, dy=0, is_back=False):
    """
    Draw one crisp 1px-outlined puffy white fur-cuffed sleeve + empty little hand!
      side: 'left' (near arm in FR / back-left arm in BR) or 'right' (far-right arm in FR / viewer-right arm in BR)
      pose: 'fwd' | 'neutral' | 'back'
    """
    skin = (248, 222, 198, 255) if (side == "left" and not is_back) or (side == "right" and is_back) else (224, 184, 158, 255)
    w_hi = (252, 250, 246, 255)
    w_md = (236, 238, 244, 255)
    w_sh = (206, 214, 230, 255)

    px = []
    if not is_back:
        if side == "left":
            if pose == "fwd":
                # Swung forward-right across chest/navy tunic!
                px = [
                    (29, 46+dy, w_hi), (30, 46+dy, w_hi),
                    (29, 47+dy, w_md), (30, 47+dy, w_hi), (31, 47+dy, w_hi), (32, 47+dy, w_hi),
                    (30, 48+dy, w_sh), (31, 48+dy, w_md), (32, 48+dy, w_hi), (33, 48+dy, skin),
                    (31, 49+dy, w_sh), (32, 49+dy, w_md), (33, 49+dy, skin),
                ]
            elif pose == "neutral":
                # Hanging naturally down at her left side
                px = [
                    (28, 46+dy, w_hi), (29, 46+dy, w_hi),
                    (27, 47+dy, w_hi), (28, 47+dy, w_hi), (29, 47+dy, w_md),
                    (27, 48+dy, w_md), (28, 48+dy, w_hi), (29, 48+dy, w_sh),
                    (27, 49+dy, skin), (28, 49+dy, w_sh),
                ]
            elif pose == "back":
                # Swung clearly back-left behind her hip!
                px = [
                    (28, 46+dy, w_hi), (29, 46+dy, w_md),
                    (26, 47+dy, w_hi), (27, 47+dy, w_hi), (28, 47+dy, w_md),
                    (25, 48+dy, w_hi), (26, 48+dy, w_md), (27, 48+dy, w_sh),
                    (24, 49+dy, skin), (25, 49+dy, skin),
                ]
        else:  # side == "right" (far-right arm in FR)
            if pose == "fwd":
                # Reaching clearly forward-right!
                px = [
                    (38, 46+dy, w_hi), (39, 46+dy, w_hi),
                    (38, 47+dy, w_md), (39, 47+dy, w_hi), (40, 47+dy, w_hi), (41, 47+dy, skin),
                    (39, 48+dy, w_sh), (40, 48+dy, w_md), (41, 48+dy, skin),
                ]
            elif pose == "neutral":
                # Neutral down on right side
                px = [
                    (38, 46+dy, w_hi), (39, 46+dy, w_md),
                    (38, 47+dy, w_md), (39, 47+dy, w_hi), (40, 47+dy, w_md),
                    (39, 48+dy, w_sh), (40, 48+dy, w_md),
                    (40, 49+dy, skin),
                ]
            elif pose == "back":
                # Tucked slightly behind right torso
                px = [
                    (38, 46+dy, w_md), (39, 46+dy, w_sh),
                    (38, 47+dy, w_sh), (39, 47+dy, w_md),
                ]
    else:  # is_back == True (BR 3/4 view)
        if side == "right":
            if pose == "fwd":
                # Viewer's right arm reaching clearly forward-right!
                px = [
                    (38, 47+dy, w_hi), (39, 47+dy, w_hi),
                    (38, 48+dy, w_md), (39, 48+dy, w_hi), (40, 48+dy, w_hi), (41, 48+dy, w_hi),
                    (39, 49+dy, w_sh), (40, 49+dy, w_md), (41, 49+dy, skin), (42, 49+dy, skin),
                ]
            elif pose == "neutral":
                # Neutral down at right side
                px = [
                    (38, 47+dy, w_hi), (39, 47+dy, w_md),
                    (38, 48+dy, w_md), (39, 48+dy, w_hi), (40, 48+dy, w_md),
                    (39, 49+dy, w_sh), (40, 49+dy, w_md),
                    (40, 50+dy, skin),
                ]
            elif pose == "back":
                # Pulled neatly back-down beside hip (tucked in!)
                px = [
                    (37, 48+dy, w_md), (38, 48+dy, w_hi),
                    (36, 49+dy, w_sh), (37, 49+dy, w_md), (38, 49+dy, w_hi),
                    (36, 50+dy, skin), (37, 50+dy, w_sh),
                ]
        else:  # side == "left" in BR (mostly behind hair, subtle back-left swing peek when pose == 'back')
            if pose == "back":
                px = [
                    (25, 49+dy, w_hi), (26, 49+dy, w_md),
                    (24, 50+dy, skin), (25, 50+dy, w_sh),
                ]

    if px:
        _draw_outlined_shape(canvas, px)


def _strip_static_legs_and_arms(base_arr, is_back=False):
    """
    Create a clean torso+head+hair base from Iris's Idle sprite with:
      1) Static standing legs (y >= 56) removed cleanly below the crisp coat hem (y=55)
      2) Static idle sleeves gently removed & replaced by clean coat shoulder/side pixels
         so the animated swinging sleeves never leave doubled ghost arms behind!
    """
    arr = base_arr.copy()
    H, W = arr.shape[:2]
    # 1. Remove standing legs strictly below coat hem y=55
    arr[56:, :, :] = 0

    outl = np.array([33, 27, 43, 255], dtype=np.uint8)
    w_hi = np.array([252, 250, 246, 255], dtype=np.uint8)
    w_md = np.array([236, 238, 244, 255], dtype=np.uint8)
    w_sh = np.array([206, 214, 230, 255], dtype=np.uint8)

    if not is_back:
        # Remove far-right static protruding cuff/hand (x >= 39, y in 46..51) and re-seal right coat edge at x=38..39
        for y in range(46, 52):
            for x in range(39, 44):
                arr[y, x] = 0
            # Seal coat outer edge at x=38 or x=39 so torso has a neat silhouette when right arm swings back
            if arr[y, 38, 3] >= 128:
                arr[y, 39] = outl
        # Remove static protruding left cuff edge sticking into hair gap (keep hair curls at x<=26 intact!)
        # For y=48..50, x=26..29 is sleeve overlapping coat; soften inside coat (x=28..30) to clean white coat
        for y in range(47, 51):
            for x in range(28, 31):
                if arr[y, x, 3] >= 128:
                    r, g, b = int(arr[y, x, 0]), int(arr[y, x, 1]), int(arr[y, x, 2])
                    # Replace sleeve interior outlines with clean flared white coat cloth
                    if (r, g, b) in ((33, 27, 43), (56, 46, 62)) and x >= 29:
                        arr[y, x] = w_md
    else:
        # In BR, remove static protruding right sleeve/hand (x >= 39, y in 47..51) so animated BR right arm swings cleanly!
        for y in range(47, 52):
            for x in range(39, 44):
                arr[y, x] = 0
            if arr[y, 38, 3] >= 128:
                arr[y, 39] = outl
    return arr


def build_deterministic_run_6f(base_fr_arr, base_br_arr):
    """
    Build a 100% deterministic, zero-jitter, mathematically symmetrical 6-frame Run cycle (FR & BR)
    with explicit per-frame choreography:
      - 3-level sinusoidal head bounce: 0 -> +1 (Down) -> -2 (Up) -> 0 -> +1 (Down) -> -2 (Up)
      - Torso squash/stretch bounce:    0 -> +1 (Down) -> -1 (Up) -> 0 -> +1 (Down) -> -1 (Up)
      - 1:1 synced FR & BR legs: Contact A -> Down A -> Air A -> Contact B -> Down B -> Air B
      - Smooth alternating arm pendulum strictly opposite to legs: L-Fwd -> Neutral -> R-Fwd -> R-Fwd -> Neutral -> L-Fwd
    """
    clean_fr = _strip_static_legs_and_arms(base_fr_arr, is_back=False)
    clean_br = _strip_static_legs_and_arms(base_br_arr, is_back=True)

    # Exact 6-frame schedule (Half A: F0..F2 | Half B: F3..F5 — exact mirror alternation!)
    # (head_dy, body_dy, hair_dx, far_leg_pose, near_leg_pose, far_is_right, l_arm, r_arm)
    # Note: In FR, Left leg is NEAR (viewer's left/front side), Right leg is FAR (viewer's right/far side)
    #       F0: Right leg fwd_ground, Left leg back_ground  | L-arm fwd, R-arm back
    #       F1: Right leg down_plant, Left leg down_tuck    | L-arm neutral, R-arm neutral
    #       F2: Right leg air_push,   Left leg air_drive    | L-arm back, R-arm fwd
    #       F3: Left leg fwd_ground,  Right leg back_ground | L-arm back, R-arm fwd
    #       F4: Left leg down_plant,  Right leg down_tuck   | L-arm neutral, R-arm neutral
    #       F5: Left leg air_push,    Right leg air_drive   | L-arm fwd, R-arm back
    schedule = [
        # fi  hdy  bdy  hdx  r_leg          l_leg          l_arm      r_arm
        (0,   0,   0,   0,  "fwd_ground",  "back_ground", "fwd",     "back"),
        (1,   1,   1,   0,  "down_plant",  "down_tuck",   "neutral", "neutral"),
        (2,  -2,  -1,   0,  "air_push",    "air_drive",   "back",    "fwd"),
        (3,   0,   0,   0,  "back_ground", "fwd_ground",  "back",    "fwd"),
        (4,   1,   1,   0,  "down_tuck",   "down_plant",  "neutral", "neutral"),
        (5,  -2,  -1,   0,  "air_drive",   "air_push",    "fwd",     "back"),
    ]

    def build_side(clean_base, is_back):
        H, W = clean_base.shape[:2]
        frames = []
        for fi, hdy, bdy, hdx, r_leg, l_leg, l_arm, r_arm in schedule:
            out = np.zeros((H, W, 4), dtype=np.uint8)

            # 1. Draw FAR arm behind torso first
            if not is_back:
                _draw_running_arm(out, "right", r_arm, dy=bdy, is_back=False)
            else:
                _draw_running_arm(out, "left", l_arm, dy=bdy, is_back=True)

            # 2. Draw LEGS behind coat hem (FAR leg first, then NEAR leg on top so depth is crystal clear!)
            if not is_back:
                # FR: Right leg is far (depth-shaded), Left leg is near (bright)
                _draw_running_boot(out, r_leg, is_front_leg=False, hip_dy=bdy)
                _draw_running_boot(out, l_leg, is_front_leg=True,  hip_dy=bdy)
            else:
                # BR: Right leg is far-right (bright/near viewer's right), Left leg is back-left
                _draw_running_boot(out, l_leg, is_front_leg=False, hip_dy=bdy)
                _draw_running_boot(out, r_leg, is_front_leg=True,  hip_dy=bdy)

            # 3. Draw TORSO + FLARED MINI-COAT (y = 43..55) shifted by bdy (zero horizontal hair split!)
            for y in range(43, 56):
                ny = y + bdy
                if not (0 <= ny < H):
                    continue
                for x in range(W):
                    if clean_base[y, x, 3] >= 128:
                        out[ny, x] = clean_base[y, x]

            # 4. Draw HEAD + VEIL + UPPER HAIR (y = 26..45) shifted by hdy (3px overlap at y=43..45 -> ZERO neck/hair gap on Air -2px!)
            for y in range(26, 46):
                ny = y + hdy
                if not (0 <= ny < H):
                    continue
                for x in range(W):
                    if clean_base[y, x, 3] >= 128:
                        out[ny, x] = clean_base[y, x]

            # 5. Draw NEAR arm in front of torso/coat so swinging white fur sleeve reads with 100% clarity!
            if not is_back:
                _draw_running_arm(out, "left", l_arm, dy=bdy, is_back=False)
            else:
                _draw_running_arm(out, "right", r_arm, dy=bdy, is_back=True)

            frames.append(Image.fromarray(out, "RGBA"))
            if not is_back:
                ys = np.where(out[:, :, 3] >= 128)[0]
                print(f"  [RIG RUN FR F{fi}] top_y={int(ys.min())}, bot_y={int(ys.max())}, hdy={hdy:+d}, bdy={bdy:+d}, L_arm={l_arm:7s}, R_arm={r_arm:7s}, R_leg={r_leg:11s}, L_leg={l_leg:11s}")
        return frames

    return build_side(clean_fr, is_back=False), build_side(clean_br, is_back=True)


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

    # 2. Build deterministic, zero-jitter, mathematically symmetrical 6F Run cycle (FR & BR 1:1 synced!)
    run_fr_imgs, run_br_imgs = build_deterministic_run_6f(base_fr_arr, base_br_arr)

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
