# -*- coding: utf-8 -*-
"""Build complete 37px Party8 package for 02_lance_knight (랜스 창기사 · Tank +1)."""
import math
import os
import sys
import numpy as np
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import party8_engine as pe

PAL_02 = np.array([
    [33, 27, 43], [56, 46, 62],
    [24, 46, 112], [68, 128, 224],
    [28, 46, 92], [44, 68, 124], [74, 102, 162],
    [136, 92, 44], [186, 134, 58], [228, 180, 82], [250, 218, 124],
    [255, 232, 176], [244, 202, 130], [216, 158, 86], [174, 116, 60],
    [224, 184, 158], [248, 222, 198], [240, 174, 162],
    [116, 108, 126], [164, 158, 168], [208, 202, 196], [238, 234, 224], [252, 250, 244],
    [250, 248, 244],
], dtype=np.float32)

# Character-themed 2단계 클린 스테인드글라스 palette (Dragon-Flame Amber Gold + Royal Cyan!)
THEME_02 = {
    "rim":  np.array([33, 27, 43, 255], dtype=np.uint8),
    "core": np.array([255, 253, 240, 255], dtype=np.uint8),
    "pri":  np.array([252, 186, 68, 255], dtype=np.uint8),
    "sec":  np.array([255, 116, 78, 255], dtype=np.uint8),
    "deep": np.array([196, 68, 56, 255], dtype=np.uint8),
    "rose": np.array([124, 232, 255, 255], dtype=np.uint8),
}

CHAR_CFG = {
    "slug": "02_lance_knight",
    "ko": "랜스 창기사",
    "en": "Lance Knight",
    "role": "탱커",
    "eye_top": (24, 46, 112, 255),
    "eye_bot": (68, 128, 224, 255),
    "hair_bang": (244, 202, 130, 255),
}

RAW = {
    "base_fr": os.path.join(pe.BRAIN_DIR, "lance_knight_fr_chibi_pixel_1797540925027.jpg"),
    "base_br": os.path.join(pe.BRAIN_DIR, "lance_knight_br_pixel_1797540930355.jpg"),
    "run_fr":  os.path.join(pe.BRAIN_DIR, "lance_knight_run_6f_sheet_1797541174853.jpg"),
    "run_br":  os.path.join(pe.BRAIN_DIR, "lance_knight_br_run_sheet_v3_1797541216474.jpg"),
    "s1_fr":   os.path.join(pe.BRAIN_DIR, "lance_knight_dragonfang_thrust_6f_1797541222827.jpg"),
    "s1_br":   os.path.join(pe.BRAIN_DIR, "lance_knight_br_dragonfang_thrust_sheet_v3_1797541305723.jpg"),
    "s2_fr":   os.path.join(pe.BRAIN_DIR, "lance_knight_scatter_blast_combo_sheet_v3_1797541327410.jpg"),
    "s2_br":   os.path.join(pe.BRAIN_DIR, "lance_knight_scatter_blast_combo_br_final_1797541403147.jpg"),
    "s3_fr":   os.path.join(pe.BRAIN_DIR, "lance_knight_wyrmstake_cannon_sheet_1797541381614.jpg"),
    "s3_br":   os.path.join(pe.BRAIN_DIR, "lance_knight_wyrmstake_cannon_br_sheet_v2_1797541450254.jpg"),
    "s4_fr":   os.path.join(pe.BRAIN_DIR, "lance_knight_counter_guard_sheet_v3_1797541515483.jpg"),
    "s4_br":   os.path.join(pe.BRAIN_DIR, "lance_knight_br_shield_counter_sheet_v3_1797541556369.jpg"),
}

VFX_DIR = os.path.join(pe.LEGACY_ROOT, "02_lance_knight", "Skills", "VFX")
VFX_SPECS = {
    "vfx_01_dragonvein_burst": {"path": os.path.join(VFX_DIR, "vfx_01_dragonvein_burst", "vfx_01_dragonvein_burst_Sheet.png"), "frames": 24, "fps": 24, "size": 96, "pivotX": 48, "pivotY": 66},
    "vfx_02_scatter_blast":    {"path": os.path.join(VFX_DIR, "vfx_02_scatter_blast", "vfx_02_scatter_blast_Sheet.png"), "frames": 24, "fps": 24, "size": 96, "pivotX": 48, "pivotY": 66},
    "vfx_05_wyrmstake_spike":  {"path": os.path.join(VFX_DIR, "vfx_05_wyrmstake_spike", "vfx_05_wyrmstake_spike_Sheet.png"), "frames": 24, "fps": 24, "size": 96, "pivotX": 48, "pivotY": 48, "projFlyFrames": 8, "impactStart": 8, "speed": 235},
    "vfx_06_scale_ward":       {"path": os.path.join(VFX_DIR, "vfx_06_scale_ward", "vfx_06_scale_ward_Sheet.png"), "frames": 24, "fps": 24, "size": 96, "pivotX": 48, "pivotY": 72},
}

SKILLS = [
    dict(
        slug="01_dragonfang_thrust", key="1", ko="용아 찌르기", en="Dragonfang Thrust",
        fps=12.0, hit_frame=2, vfx_id="vfx_01_dragonvein_burst", vfx_mode="target_hitbox",
        rows=1, cols=6, recover_idx=5,
        phases=["F0 Brace", "F1 Level", "F2 Thrust!", "F3 Hold", "F4 Draw", "F5 Recover"],
        lunge_x=[-1, 1, 5, 4, 2, 0], jump_y=[0, 0, 0, 0, 0, 0],
        fr_key="s1_fr", br_key="s1_br",
    ),
    dict(
        slug="02_scatter_blast", key="2", ko="산탄 연격", en="Scatter Blast Combo",
        fps=12.0, hit_frame=4, vfx_id="vfx_02_scatter_blast", vfx_mode="target_hitbox",
        rows=2, cols=4, recover_idx=7,
        phases=["F0 Coil", "F1 Upper!", "F2 Raise", "F3 Plunge", "F4 Blast Slam!", "F5 Guard", "F6 Rise", "F7 Recover"],
        lunge_x=[0, 2, 1, 3, 4, 3, 1, 0], jump_y=[0, 0, 0, 0, 0, 0, 0, 0],
        fr_key="s2_fr", br_key="s2_br",
    ),
    dict(
        slug="03_wyrmstake_cannon", key="3", ko="용격포 사출", en="Wyrmstake Cannon",
        fps=12.0, hit_frame=2, vfx_id="vfx_05_wyrmstake_spike", vfx_mode="projectile",
        rows=1, cols=6, recover_idx=5,
        phases=["F0 Brace", "F1 Aim", "F2 Fire!", "F3 Recoil", "F4 Lower", "F5 Recover"],
        lunge_x=[0, 0, -1, -1, 0, 0], jump_y=[0, 0, 0, 0, 0, 0],
        fr_key="s3_fr", br_key="s3_br",
    ),
    dict(
        slug="04_reverse_scale", key="4", ko="용의 역린", en="Dragon's Reverse Scale",
        fps=12.0, hit_frame=1, vfx_id="vfx_06_scale_ward", vfx_mode="self_feet",
        rows=1, cols=6, recover_idx=5,
        phases=["F0 Guard", "F1 Counter!", "F2 Fortress", "F3 Absorb", "F4 Relax", "F5 Recover"],
        lunge_x=[0, 2, 2, 1, 0, 0], jump_y=[0, 0, 0, 0, 0, 0],
        fr_key="s4_fr", br_key="s4_br",
    ),
]


def measure_right_tip(arr):
    a = arr[:, :, 3] >= 128
    ys, xs = np.where(a)
    if len(xs) == 0:
        return 68, 58
    mx = int(xs.max())
    my = int(round(float(ys[xs == mx].mean())))
    return mx, my


def measure_top_tip(arr):
    a = arr[:, :, 3] >= 128
    ys, xs = np.where(a)
    if len(xs) == 0:
        return 48, 34
    my = int(ys.min())
    mx = int(round(float(xs[ys == my].mean())))
    return mx, my


def trim_short_bob_fr(arr):
    """
    Trim over-long streaming hair tails on FR lunge/slam frames back to Lance Knight's authentic
    short-bob length (matching Idle FR's lx_iris-7 bob + a crisp 1-2px short-bob wind-flutter!),
    leaving her white cape, armor, and shield 100% untouched.
    """
    out = arr.copy()
    H, W = out.shape[:2]
    COL_OUT = np.array([33, 27, 43, 255], dtype=np.uint8)
    HAIR_COLS = {(255, 232, 176), (244, 202, 130), (216, 158, 86), (174, 116, 60), (228, 180, 82), (186, 134, 58), (136, 92, 44)}
    OUT_COLS = {(33, 27, 43), (56, 46, 62)}
    GREY_COLS = {(116, 108, 126), (164, 158, 168)}

    r, g, b, a = out[:, :, 0].astype(int), out[:, :, 1].astype(int), out[:, :, 2].astype(int), out[:, :, 3] >= 128
    eye = a & (r == 68) & (g == 128) & (b == 224)
    eys, exs = np.where(eye)
    if len(exs) == 0:
        return out
    lx_iris = int(exs.min())
    ey = int(eys.min()) - 1

    # Short-bob left contour relative to lx_iris (Idle bob ends at lx_iris-7; peak wind flutter = max lx_iris-9!)
    cut_offsets = {
        -11: 2, -10: 2, -9: 5, -8: 6, -7: 6, -6: 7, -5: 7,
        -4: 8,  # crisp short upper bob tip
        -3: 7,
        -2: 9,  # crisp short middle bob tip (2px wind flutter!)
        -1: 8,
        0: 8,
        1: 7,   # compact short-bob hem cleanly above shoulder/cape
        2: 6,
    }

    trimmed_hair_mask = np.zeros((H, W), dtype=bool)
    for dy, off in cut_offsets.items():
        y = ey + dy
        if not (0 <= y < H):
            continue
        x_cut = lx_iris - off
        for x in range(max(0, lx_iris - 16), max(0, x_cut)):
            if out[y, x, 3] < 128:
                continue
            rgb = (int(out[y, x, 0]), int(out[y, x, 1]), int(out[y, x, 2]))
            is_upper_speck = (dy <= -5) and (rgb in {(224, 184, 158), (248, 222, 198), (240, 174, 162)})
            if rgb in HAIR_COLS or rgb in GREY_COLS or is_upper_speck:
                out[y, x] = 0
                trimmed_hair_mask[y, x] = True

    # Also erase orphaned dark outline pixels that only outlined the erased hair tail (NOT cape/shield!)
    for _ in range(2):
        to_del = []
        for dy in range(-11, 4):
            y = ey + dy
            if not (1 <= y < H - 1):
                continue
            off = cut_offsets.get(dy, 6)
            x_cut = lx_iris - off
            for x in range(max(1, lx_iris - 17), max(1, x_cut)):
                if out[y, x, 3] < 128:
                    continue
                rgb = (int(out[y, x, 0]), int(out[y, x, 1]), int(out[y, x, 2]))
                if rgb not in OUT_COLS:
                    continue
                # Check if it touches any remaining NON-outline pixel (like white cape or remaining hair)
                touches_solid = False
                for ndy, ndx in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                    if out[y + ndy, x + ndx, 3] >= 128:
                        nrgb = (int(out[y + ndy, x + ndx, 0]), int(out[y + ndy, x + ndx, 1]), int(out[y + ndy, x + ndx, 2]))
                        if nrgb not in OUT_COLS:
                            touches_solid = True
                            break
                if not touches_solid:
                    to_del.append((y, x))
        if not to_del:
            break
        for y, x in to_del:
            out[y, x] = 0

    # Re-wrap newly exposed left-edge short-bob hair pixels in crisp 1px #211b2b outline
    for dy, off in cut_offsets.items():
        y = ey + dy
        if not (1 <= y < H - 1):
            continue
        x_cut = lx_iris - off
        for x in range(max(1, x_cut), min(W - 1, x_cut + 3)):
            if out[y, x, 3] < 128:
                continue
            rgb = (int(out[y, x, 0]), int(out[y, x, 1]), int(out[y, x, 2]))
            if rgb in HAIR_COLS:
                for ndy, ndx in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                    ny, nx = y + ndy, x + ndx
                    if out[ny, nx, 3] < 128:
                        out[ny, nx] = COL_OUT

    # Prune any disconnected 1-7px floating specks left over after trimming long hair tips
    out = pe.prune_small(out, min_px=8)
    return out


def polish_02_s1_hair(arr, fi, is_back):
    """
    1) FR f01..f03: strip muddy grey anti-alias fringe pixels (116,108,126 / 164,158,168)
       along the back/top of her blonde hair so the hair silhouette is pure gold + crisp 1px #211b2b outline.
    2) BR f01..f03: add dynamic windswept streaming golden hair locks + swept ahoge during the forward thrust
       so back-right hair motion matches the energy of front-right!
    """
    out = arr.copy()
    H, W = out.shape[:2]
    COL_OUT = np.array([33, 27, 43, 255], dtype=np.uint8)
    COL_H_LT = np.array([255, 232, 176, 255], dtype=np.uint8)
    COL_H_MID = np.array([244, 202, 130, 255], dtype=np.uint8)
    COL_H_SH = np.array([216, 158, 86, 255], dtype=np.uint8)
    COL_H_DK = np.array([174, 116, 60, 255], dtype=np.uint8)

    if not is_back:
        if fi in (1, 2, 3):
            # Locate head/hair top and left bounds
            ys, xs = np.where(out[:, :, 3] >= 128)
            if len(ys) == 0:
                return out
            top_y = int(ys.min())
            # Hair region: y in [top_y .. top_y + 14], left-to-mid hair x <= 57
            GREY_COLS = {(116, 108, 126), (164, 158, 168)}
            OUT_COLS = {(33, 27, 43), (56, 46, 62)}
            HAIR_COLS = {(255, 232, 176), (244, 202, 130), (216, 158, 86), (174, 116, 60), (228, 180, 82), (186, 134, 58), (136, 92, 44)}

            # Pass 1: clean grey pixels in the blonde hair zone (do not touch white sclera or metal lance/shield)
            for y in range(max(0, top_y), min(H - 1, top_y + 14)):
                for x in range(1, min(W - 1, 58)):
                    if out[y, x, 3] < 128:
                        continue
                    rgb = (int(out[y, x, 0]), int(out[y, x, 1]), int(out[y, x, 2]))
                    if rgb not in GREY_COLS:
                        continue
                    # Count 4-neighbors
                    n_bg = 0
                    n_hair = 0
                    n_out = 0
                    for dy, dx in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                        if out[y + dy, x + dx, 3] < 128:
                            n_bg += 1
                        else:
                            nrgb = (int(out[y + dy, x + dx, 0]), int(out[y + dy, x + dx, 1]), int(out[y + dy, x + dx, 2]))
                            if nrgb in HAIR_COLS:
                                n_hair += 1
                            elif nrgb in OUT_COLS:
                                n_out += 1
                    if n_bg >= 1 and n_hair == 0:
                        # Floating outer grey fringe pixel outside the dark outline -> erase completely!
                        out[y, x] = 0
                    elif n_bg >= 1 and n_hair >= 1:
                        # Exposed contour gap where grey stood in for outline -> crisp dark outline!
                        out[y, x] = COL_OUT
                    elif n_hair >= 1:
                        # Muddy grey pixel nestled between dark outline and golden hair -> warm golden hair shade!
                        out[y, x] = COL_H_SH if n_out >= 2 else COL_H_MID

            # Pass 2: remove any orphaned 1px dark/grey nub sticking out on upper-left hair edge (y <= top_y + 8)
            for y in range(max(1, top_y), min(H - 1, top_y + 10)):
                for x in range(1, min(W - 1, 56)):
                    if out[y, x, 3] < 128:
                        continue
                    rgb = (int(out[y, x, 0]), int(out[y, x, 1]), int(out[y, x, 2]))
                    if rgb in GREY_COLS:
                        out[y, x] = 0
                    elif rgb in OUT_COLS:
                        # If dark pixel has 0 hair 4-neighbors and >= 2 bg 4-neighbors, trim stray spike nub
                        n_bg = sum(1 for dy, dx in ((-1, 0), (1, 0), (0, -1), (0, 1)) if out[y + dy, x + dx, 3] < 128)
                        n_h8 = 0
                        for dy in (-1, 0, 1):
                            for dx in (-1, 0, 1):
                                if dy == 0 and dx == 0:
                                    continue
                                if out[y + dy, x + dx, 3] >= 128:
                                    nrgb = (int(out[y + dy, x + dx, 0]), int(out[y + dy, x + dx, 1]), int(out[y + dy, x + dx, 2]))
                                    if nrgb in HAIR_COLS:
                                        n_h8 += 1
                        if n_bg >= 3 and n_h8 == 0:
                            out[y, x] = 0
            if fi == 2:
                out = trim_short_bob_fr(out)
        return out

    # BACK-RIGHT:
    #   - f00 & f01: replace the blank pale-cream/skin "faceless face" patch in the lower-back of her head
    #                with authentic golden back-of-head bob hair matching Idle BR & f02..f05!
    #   - f01..f03: clean stray grey ahoge fringe + add dynamic windswept streaming golden hair locks!
    if fi not in (0, 1, 2, 3):
        return out

    GREY_COLS = {(116, 108, 126), (164, 158, 168)}
    OUT_COLS = {(33, 27, 43), (56, 46, 62)}
    HAIR_COLS = {(255, 232, 176), (244, 202, 130), (216, 158, 86), (174, 116, 60), (228, 180, 82), (186, 134, 58), (136, 92, 44)}
    COL_H_STRAND = np.array([228, 180, 82, 255], dtype=np.uint8)

    ys_all, _ = np.where(out[:, :, 3] >= 128)
    if len(ys_all) == 0:
        return out
    hy_top = int(ys_all.min())

    # 1) Fix blank faceless pale-cream/skin patch on BR F0 and F1 (convert to solid golden back-hair bob!)
    if fi in (0, 1):
        FACE_PATCH_COLS = {(255, 232, 176), (248, 222, 198), (224, 184, 158)}
        y_patch_start = hy_top + 11
        y_patch_end = min(H - 1, hy_top + 16)
        x_patch_start = 45 if fi == 0 else 47
        x_patch_end = 54 if fi == 0 else 56
        for y in range(y_patch_start, y_patch_end + 1):
            for x in range(x_patch_start, min(W, x_patch_end + 1)):
                if out[y, x, 3] < 128:
                    continue
                rgb = (int(out[y, x, 0]), int(out[y, x, 1]), int(out[y, x, 2]))
                if rgb in FACE_PATCH_COLS:
                    if y >= hy_top + 15:
                        # Bottom hem of back-hair bob (warm shaded hair strands matching Idle BR / F5)
                        out[y, x] = COL_H_SH if (x % 3 == 0) else COL_H_STRAND
                    elif y == hy_top + 14:
                        out[y, x] = COL_H_STRAND if (x % 2 == 0) else COL_H_MID
                    else:
                        out[y, x] = COL_H_MID
                elif rgb == (164, 158, 168) and y >= hy_top + 14:
                    # Stray grey outline speck next to chin on F1 -> crisp dark outline
                    out[y, x] = COL_OUT
        if fi == 0:
            return out

    # Clean stray grey pixels on BR ahoge / crown (y <= hy_top + 4)
    for y in range(max(0, hy_top), min(H - 1, hy_top + 5)):
        for x in range(1, W - 1):
            if out[y, x, 3] >= 128 and (int(out[y, x, 0]), int(out[y, x, 1]), int(out[y, x, 2])) in GREY_COLS:
                out[y, x] = COL_H_SH

    # Locate the TRUE back-left edge of her round head hair mass strictly at y in [hy_top + 5 .. hy_top + 10]
    # (strictly ABOVE her shield/shoulder at y >= hy_top + 12!)
    r = out[:, :, 0].astype(int)
    g = out[:, :, 1].astype(int)
    b = out[:, :, 2].astype(int)
    a = out[:, :, 3] >= 128
    is_head_hair = a & (r >= 200) & (g >= 145) & (b <= 185) & (np.arange(H)[:, None] >= hy_top + 5) & (np.arange(H)[:, None] <= hy_top + 10)
    hys, hxs = np.where(is_head_hair)
    if len(hys) == 0:
        return out
    # Anchor right onto the main left contour of her back hair (row hy_top + 8)
    row8_xs = hxs[hys == (hy_top + 8)]
    ax = int(row8_xs.min()) if len(row8_xs) else int(hxs.min())
    ay = hy_top

    new_hair_pts = []

    def add_lock(pts):
        for (px, py, col) in pts:
            if 1 <= px < W - 1 and 1 <= py < H - 1:
                out[py, px] = col
                new_hair_pts.append((px, py))

    def open_left_wall(y_start, y_end, x_col):
        """Convert dark vertical hair outline at x_col..x_col-1 to golden hair so streaming locks merge seamlessly!"""
        for y_w in range(y_start, y_end + 1):
            for x_w in (x_col - 1, x_col):
                if 0 <= y_w < H and 0 <= x_w < W and out[y_w, x_w, 3] >= 128:
                    rgb = (int(out[y_w, x_w, 0]), int(out[y_w, x_w, 1]), int(out[y_w, x_w, 2]))
                    if rgb in OUT_COLS:
                        out[y_w, x_w] = COL_H_MID

    if fi == 1:
        # Subtle short-bob wind lift (1-2px crisp bob flutter matching short hair!)
        open_left_wall(ay + 6, ay + 10, ax)
        add_lock([
            (ax - 1, ay + 6, COL_H_MID),
            (ax - 2, ay + 7, COL_H_MID), (ax - 1, ay + 7, COL_H_MID),
            (ax - 1, ay + 8, COL_H_MID),
            (ax - 2, ay + 9, COL_H_SH),  (ax - 1, ay + 9, COL_H_MID),
            (ax - 1, ay + 10, COL_H_SH),
        ])
    elif fi == 2:
        # Peak thrust sleek pointed short-bob wind-flip (NO puffy round ear bump, NO trapped dark dot!)
        # Clear any trapped dark inner-notch pixel inside the raw back-hair edge (y=ay+6..ay+10)
        for y_c in range(ay + 6, ay + 11):
            for x_c in range(ax - 1, ax + 3):
                if 0 <= y_c < H and 0 <= x_c < W and out[y_c, x_c, 3] >= 128:
                    rgb = (int(out[y_c, x_c, 0]), int(out[y_c, x_c, 1]), int(out[y_c, x_c, 2]))
                    if rgb in OUT_COLS:
                        out[y_c, x_c] = COL_H_MID
        # Trim any overly puffy upper-left raw nub at y=ay+5..ay+6, x <= ax-3
        for y_t in (ay + 5, ay + 6):
            for x_t in range(max(0, ax - 5), max(0, ax - 1)):
                if 0 <= y_t < H and out[y_t, x_t, 3] >= 128:
                    out[y_t, x_t] = 0
        # Sculpt 2 crisp, sleek, tapered short-bob wind-flutter spikes (matching trimmed FR F2!)
        add_lock([
            # Upper sleek pointed tip (tapers sharply to 1px point at ax-3, ay+7)
            (ax - 2, ay + 6, COL_H_MID), (ax - 1, ay + 6, COL_H_MID), (ax, ay + 6, COL_H_MID),
            (ax - 3, ay + 7, COL_H_MID), (ax - 2, ay + 7, COL_H_MID), (ax - 1, ay + 7, COL_H_MID), (ax, ay + 7, COL_H_MID),
            (ax - 1, ay + 8, COL_H_MID), (ax, ay + 8, COL_H_MID),
            # Lower sleek pointed bob tip (tapers cleanly to 1px point at ax-3, ay+9)
            (ax - 3, ay + 9, COL_H_SH),  (ax - 2, ay + 9, COL_H_MID), (ax - 1, ay + 9, COL_H_MID), (ax, ay + 9, COL_H_MID),
            (ax - 2, ay + 10, COL_H_SH), (ax - 1, ay + 10, COL_H_SH), (ax, ay + 10, COL_H_MID),
            (ax - 1, ay + 11, COL_H_DK), (ax, ay + 11, COL_H_SH),
        ])
    elif fi == 3:
        # Gentle short-bob settle (1-2px flutter)
        open_left_wall(ay + 6, ay + 10, ax)
        add_lock([
            (ax - 1, ay + 6, COL_H_MID), (ax, ay + 6, COL_H_MID),
            (ax - 2, ay + 7, COL_H_MID), (ax - 1, ay + 7, COL_H_MID),
            (ax - 2, ay + 8, COL_H_MID), (ax - 1, ay + 8, COL_H_MID),
            (ax - 1, ay + 9, COL_H_SH),  (ax, ay + 9, COL_H_MID),
            (ax - 1, ay + 10, COL_H_SH),
        ])

    # Wrap all newly added hair lock pixels in crisp 1px #211b2b outline ONLY on transparent neighbors
    for (px, py) in new_hair_pts:
        for dy, dx in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            nx, ny = px + dx, py + dy
            if 0 <= nx < W and 0 <= ny < H and out[ny, nx, 3] < 128:
                out[ny, nx] = COL_OUT

    return out


def polish_02_run_fr_f1(run_fr_imgs):
    """
    Fix Run FR F1's tangled single-boot leg silhouette by grafting a clean opposite-stride
    2-boot lower-leg silhouette from Run FR F4 (strictly below waist y=53..60, x=24..37),
    preserving F1's authentic upper body, head, lance, shield, and white cape!
    """
    f1 = np.array(run_fr_imgs[1]).copy()
    f4 = np.array(run_fr_imgs[4])
    # Clear tangled lower leg zone under skirt on F1 (y=53..61, x=25..37 -> safely left of shield at x>=38!)
    f1[53:62, 25:38] = 0
    # Copy F4's crisp 2-boot stride mirrored horizontally around x=31 (opposite leg forward!)
    for y in range(53, 62):
        for x in range(25, 38):
            src_x = 62 - x  # mirrors x=25..37 <-> 37..25 around center x=31
            if 0 <= src_x < 64 and f4[y, src_x, 3] >= 128:
                f1[y, x] = f4[y, src_x]
    # Re-ensure crisp 1px dark outline along bottom/sides of newly grafted boots
    COL_OUT = np.array([33, 27, 43, 255], dtype=np.uint8)
    f1 = pe.prune_small(f1, min_px=6)
    a = f1[:, :, 3] >= 128
    for y in range(53, 62):
        for x in range(25, 38):
            if not a[y, x]:
                if any(0 <= y + dy < 64 and 0 <= x + dx < 64 and a[y + dy, x + dx] for dy, dx in ((-1, 0), (1, 0), (0, -1), (0, 1))):
                    # Only seal outer boot edges (avoid filling clean gap between the two legs if already outlined)
                    pass
    out_list = list(run_fr_imgs)
    out_list[1] = Image.fromarray(f1, "RGBA")
    return out_list


def polish_02_s2_br_shield(arr, fi):
    """
    On 02_scatter_blast BR (F0, F4, F5, F7), the tower shield on her left arm showed its bright golden
    FRONT dragon-emblem facing backward at the camera, clashing with F1/F2/F3/F6 where the shield faces
    forward toward the boss (showing its dark-navy inner back surface!).
    Convert the shield interior on F0/F4/F5/F7 to the authentic dark-navy inner back-of-shield surface
    with crisp golden outer rim and subtle dark arm-strap, keeping all 8 frames 100% consistent!
    """
    if fi not in (0, 4, 5, 7):
        return arr
    out = arr.copy()
    H, W = out.shape[:2]
    SHIELD_BLUE = {(28, 46, 92), (44, 68, 124), (24, 46, 112), (74, 102, 162)}
    SHIELD_GOLD = {(250, 218, 124), (228, 180, 82), (186, 134, 58), (136, 92, 44), (255, 232, 176), (244, 202, 130), (216, 158, 86), (174, 116, 60)}
    OUT_COLS = {(33, 27, 43), (56, 46, 62)}

    COL_BACK_DK = np.array([28, 46, 92, 255], dtype=np.uint8)
    COL_BACK_MD = np.array([44, 68, 124, 255], dtype=np.uint8)
    COL_STRAP   = np.array([56, 46, 62, 255], dtype=np.uint8)
    COL_BUCKLE  = np.array([136, 92, 44, 255], dtype=np.uint8)

    # Locate the left-side tower shield connected blue region (x in [28..45], y in [54..75])
    from collections import deque
    is_sb = np.zeros((H, W), dtype=bool)
    for y in range(53, min(H, 76)):
        for x in range(28, 46):
            if out[y, x, 3] >= 128:
                rgb = (int(out[y, x, 0]), int(out[y, x, 1]), int(out[y, x, 2]))
                if rgb in SHIELD_BLUE:
                    is_sb[y, x] = True

    sby, sbx = np.where(is_sb)
    if len(sbx) < 12:
        return out
    sx0, sx1 = int(sbx.min()), int(sbx.max())
    sy0, sy1 = int(sby.min()), int(sby.max())
    scx = int(round(0.5 * (sx0 + sx1)))
    scy = int(round(0.5 * (sy0 + sy1)))

    # Inside the shield interior bounding box [sx0..sx1, sy0..sy1], replace golden front-emblem pixels
    # with dark-navy inner steel (PRESERVING the 1px outer gold rim touching dark outline/bg!).
    for y in range(sy0, sy1 + 1):
        for x in range(sx0, sx1 + 1):
            if out[y, x, 3] < 128:
                continue
            rgb = (int(out[y, x, 0]), int(out[y, x, 1]), int(out[y, x, 2]))
            if rgb not in SHIELD_GOLD:
                continue
            # Check if this gold pixel is part of the OUTER rim (4-adjacent to outline or bg)
            is_outer_rim = False
            for dy, dx in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                ny, nx = y + dy, x + dx
                if not (0 <= ny < H and 0 <= nx < W) or out[ny, nx, 3] < 128:
                    is_outer_rim = True
                    break
                nrgb = (int(out[ny, nx, 0]), int(out[ny, nx, 1]), int(out[ny, nx, 2]))
                if nrgb in OUT_COLS:
                    is_outer_rim = True
                    break
            if not is_outer_rim:
                # Interior front emblem -> dark-navy back-of-shield surface!
                out[y, x] = COL_BACK_MD if (x <= scx and y <= scy) else COL_BACK_DK

    # Add a clean subtle inner shield arm-strap across center (matching inner side of a knight's tower shield)
    for x in range(sx0 + 1, sx1):
        if 0 <= scy < H and out[scy, x, 3] >= 128:
            rgb = (int(out[scy, x, 0]), int(out[scy, x, 1]), int(out[scy, x, 2]))
            if rgb in SHIELD_BLUE:
                out[scy, x] = COL_BUCKLE if abs(x - scx) <= 0 else COL_STRAP

    return out


def apply_trails_02(arr, slug, fi, is_back):
    under = np.zeros_like(arr)
    over = np.zeros_like(arr)
    rx, ry = measure_right_tip(arr)
    tx, ty = measure_top_tip(arr)

    if slug == "01_dragonfang_thrust":
        if fi == 2:
            # Piercing dragon-lance horizontal thrust cone locked dead-on exact lance tip (rx, ry)!
            pe.draw_sg_line(over, max(50, rx - 14), ry, min(91, rx + 12), ry, half_w=2.4, primary="pri", add_rim=True, theme=THEME_02)
            pe.draw_sg_arc(over, rx - 5, ry, 6, 13, -72, 72, thick=3.2, primary="sec", add_rim=True, theme=THEME_02)
            pe.draw_star_glint(over, rx, ry, radius=3, theme=THEME_02)
        elif fi == 3:
            pe.draw_sg_arc(over, rx - 3, ry, 7, 14, -56, 56, thick=1.6, primary="pri", add_rim=False, fade=True, theme=THEME_02)
            pe.draw_star_glint(over, rx, ry, radius=2, theme=THEME_02)

    elif slug == "02_scatter_blast":
        # Pivot center near shoulder/hand so circular arc endpoints land DEAD-ON exact lance tip (rx, ry)!
        cx_p, cy_p = 48.0, 56.0
        tip_ang = math.degrees(math.atan2(ry - cy_p, rx - cx_p))
        tip_rad = max(14.0, math.hypot(rx - cx_p, ry - cy_p))
        if fi == 1:
            # Upward uppercut swing: trail sweeps from below-right UP TO exact lance tip (rx, ry)!
            # Placed on `under` so the lance blade rides cleanly ON TOP of the leading end of the effect!
            pe.draw_sg_arc(under, cx_p, cy_p, tip_rad, tip_rad, tip_ang, tip_ang + 92.0, thick=3.6, primary="pri", add_rim=True, theme=THEME_02)
            pe.draw_star_glint(over, rx, ry, radius=2, theme=THEME_02)
        elif fi == 2:
            pe.draw_star_glint(over, tx, ty, radius=3, theme=THEME_02)
        elif fi == 3:
            # Downward plunge cleave (1-indexed F4): sweeps from high overhead ALL THE WAY DOWN to exact lance tip (rx, ry)!
            # Placed on `under` so the plunging lance tip sits cleanly at the leading end of the crescent!
            pe.draw_sg_arc(under, cx_p, cy_p, tip_rad, tip_rad, tip_ang - 138.0, tip_ang, thick=4.2, primary="pri", add_rim=True, theme=THEME_02)
            pe.draw_star_glint(over, rx, ry, radius=3, theme=THEME_02)
        elif fi == 4:
            # Impact slam (1-indexed F5): ground blast ring & scatter fan locked dead-on slammed lance tip (rx, ry)!
            gx = min(76, max(58, rx - 2))
            pe.draw_sg_arc(under, gx, 75, 19, 5, -180, 180, thick=2.4, primary="sec", add_rim=True, theme=THEME_02)
            pe.draw_sg_arc(over, rx - 12, ry - 4, 13, 12, -58, 38, thick=3.2, primary="pri", add_rim=True, theme=THEME_02)
            pe.draw_star_glint(over, rx, ry, radius=3, theme=THEME_02)
        elif fi == 5:
            gx = min(76, max(58, rx - 2))
            pe.draw_sg_arc(under, gx, 75, 22, 6, -180, 180, thick=1.5, primary="pri", add_rim=False, fade=True, theme=THEME_02)

    elif slug == "03_wyrmstake_cannon":
        if fi == 1:
            pe.draw_star_glint(over, rx, ry, radius=3, theme=THEME_02)
        elif fi == 2:
            # Muzzle blast ring & speed streaks dead-on conical lance tip!
            pe.draw_sg_arc(over, rx, ry, 5, 12, -180, 180, thick=2.2, primary="sec", add_rim=True, theme=THEME_02)
            pe.draw_sg_line(over, rx, ry, min(92, rx + 16), ry, half_w=2.0, primary="pri", add_rim=True, theme=THEME_02)
            pe.draw_star_glint(over, rx + 2, ry, radius=3, theme=THEME_02)
        elif fi == 3:
            pe.draw_sg_arc(over, rx + 2, ry, 6, 13, -180, 180, thick=1.4, primary="pri", add_rim=False, fade=True, theme=THEME_02)

    elif slug == "04_reverse_scale":
        if fi == 1:
            # Fortress tower-shield counter shockwave + golden ground guard ring!
            pe.draw_sg_arc(under, 48, 76, 17, 5, -180, 180, thick=2.2, primary="pri", add_rim=True, theme=THEME_02)
            pe.draw_sg_arc(over, rx - 10, ry, 14, 17, -68, 68, thick=4.0, primary="sec", add_rim=True, theme=THEME_02)
            pe.draw_star_glint(over, rx, ry, radius=3, theme=THEME_02)
        elif fi == 2:
            pe.draw_sg_arc(under, 48, 76, 19, 5, -180, 180, thick=1.6, primary="pri", add_rim=False, fade=True, theme=THEME_02)
            pe.draw_sg_arc(over, rx - 8, ry, 17, 18, -56, 56, thick=1.8, primary="pri", add_rim=False, fade=True, theme=THEME_02)

    return pe.composite_layers(under, arr, over)


def main():
    base_fr = pe.extract_single_standing_base(RAW["base_fr"], PAL_02, CHAR_CFG["eye_top"], CHAR_CFG["eye_bot"], CHAR_CFG["hair_bang"], is_back=False)
    base_br = pe.extract_single_standing_base(RAW["base_br"], PAL_02, CHAR_CFG["eye_top"], CHAR_CFG["eye_bot"], CHAR_CFG["hair_bang"], is_back=True)
    run_fr = pe.extract_run_strip(RAW["run_fr"], PAL_02, CHAR_CFG["eye_top"], CHAR_CFG["eye_bot"], CHAR_CFG["hair_bang"], is_back=False)
    run_fr = polish_02_run_fr_f1(run_fr)
    run_br = pe.extract_run_strip(RAW["run_br"], PAL_02, CHAR_CFG["eye_top"], CHAR_CFG["eye_bot"], CHAR_CFG["hair_bang"], is_back=True)

    skills_results = []
    for sk in SKILLS:
        fr_b = pe.extract_skill_strip(RAW[sk["fr_key"]], sk["rows"], sk["cols"], sk["recover_idx"], sk["lunge_x"], sk["jump_y"], PAL_02, CHAR_CFG["eye_top"], CHAR_CFG["eye_bot"], CHAR_CFG["hair_bang"], is_back=False)
        br_b = pe.extract_skill_strip(RAW[sk["br_key"]], sk["rows"], sk["cols"], sk["recover_idx"], sk["lunge_x"], sk["jump_y"], PAL_02, CHAR_CFG["eye_top"], CHAR_CFG["eye_bot"], CHAR_CFG["hair_bang"], is_back=True)
        if sk["slug"] == "01_dragonfang_thrust":
            fr_b = [polish_02_s1_hair(a, fi, False) for fi, a in enumerate(fr_b)]
            br_b = [polish_02_s1_hair(a, fi, True) for fi, a in enumerate(br_b)]
        elif sk["slug"] == "02_scatter_blast":
            fr_b = [trim_short_bob_fr(a) if fi in (3, 4) else a for fi, a in enumerate(fr_b)]
            br_b = [polish_02_s2_br_shield(a, fi) for fi, a in enumerate(br_b)]
        fr_v = [Image.fromarray(apply_trails_02(a, sk["slug"], fi, False), "RGBA") for fi, a in enumerate(fr_b)]
        br_v = [Image.fromarray(apply_trails_02(a, sk["slug"], fi, True), "RGBA") for fi, a in enumerate(br_b)]
        skills_results.append({
            "skill": sk,
            "fr_body": [Image.fromarray(a, "RGBA") for a in fr_b],
            "br_body": [Image.fromarray(a, "RGBA") for a in br_b],
            "fr_vfx": fr_v,
            "br_vfx": br_v,
        })

    info = pe.save_character_full_package(CHAR_CFG, base_fr, base_br, run_fr, run_br, skills_results, VFX_SPECS)
    print(f"=== 02_lance_knight COMPLETE === Preview: {info['preview']} | HTML: {info['html']} ({info['kb']:.1f} KB)")


if __name__ == "__main__":
    main()
