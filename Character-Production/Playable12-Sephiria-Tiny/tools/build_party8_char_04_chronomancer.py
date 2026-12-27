# -*- coding: utf-8 -*-
"""Build complete 37px Party8 package for 04_chronomancer (시간술사 · Healer 1)."""
import os
import sys
import numpy as np
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import party8_engine as pe

PAL_04 = np.array([
    [33, 27, 43], [56, 46, 62],
    [32, 62, 148], [78, 144, 242],
    [34, 58, 122], [58, 92, 168], [96, 134, 206],
    [138, 96, 44], [192, 144, 62], [234, 192, 92], [254, 228, 146],
    [244, 236, 252], [214, 202, 238], [176, 160, 212], [134, 118, 174],
    [224, 184, 158], [248, 222, 198], [240, 174, 162],
    [122, 114, 134], [172, 164, 178], [218, 212, 208], [242, 238, 228], [252, 250, 244],
    [250, 248, 244],
], dtype=np.float32)

# Character-themed 2단계 클린 스테인드글라스 palette (Emerald-Life + Temporal Gold + Lavender!)
THEME_04 = {
    "rim":  np.array([33, 27, 43, 255], dtype=np.uint8),
    "core": np.array([255, 254, 244, 255], dtype=np.uint8),
    "pri":  np.array([126, 236, 168, 255], dtype=np.uint8),  # restorative emerald mint
    "sec":  np.array([248, 212, 102, 255], dtype=np.uint8),  # clockwork gold
    "deep": np.array([56, 164, 126, 255], dtype=np.uint8),   # deep forest jade
    "rose": np.array([204, 166, 252, 255], dtype=np.uint8),  # temporal lavender accent
}

CHAR_CFG = {
    "slug": "04_chronomancer",
    "ko": "시간술사",
    "en": "Chronomancer",
    "role": "힐러/지원",
    "face_style": pe.FACE_STYLE_HEALER,
    "eye_top": (32, 62, 148, 255),
    "eye_bot": (78, 144, 242, 255),
    "hair_bang": (214, 202, 238, 255),
}

RAW = {
    "base_fr": os.path.join(pe.BRAIN_DIR, "chronomancer_fr_pixel_v3_1797541614548.jpg"),
    "base_br": os.path.join(pe.BRAIN_DIR, "chronomancer_br_sprite_v3_1797541669408.jpg"),
    "run_fr":  os.path.join(pe.BRAIN_DIR, "chronomancer_run_fr_6f_1797541762426.jpg"),
    "run_br":  os.path.join(pe.BRAIN_DIR, "chronomancer_run_br_sheet_v3_1797541795242.jpg"),
    "s1_fr":   os.path.join(pe.BRAIN_DIR, "chronomancer_worldtree_echo_sheet_final_1797541873522.jpg"),
    "s1_br":   os.path.join(pe.BRAIN_DIR, "chronomancer_worldtree_echo_br_sheet_v2_1797541883006.jpg"),
    "s2_fr":   os.path.join(pe.BRAIN_DIR, "chronomancer_life_sprout_sheet_1797541915614.jpg"),
    "s2_br":   os.path.join(pe.BRAIN_DIR, "chronomancer_life_sprout_br_sheet_1797541938565.jpg"),
    "s3_fr":   os.path.join(pe.BRAIN_DIR, "chronomancer_thorn_vine_6f_v2_1797542017814.jpg"),
    "s3_br":   os.path.join(pe.BRAIN_DIR, "chronomancer_br_thorn_vine_6f_1797541993939.jpg"),
    "s4_fr":   os.path.join(pe.BRAIN_DIR, "chronomancer_forest_pulse_6f_sheet_v2_1797542067252.jpg"),
    "s4_br":   os.path.join(pe.BRAIN_DIR, "chronomancer_forest_pulse_br_sheet_1797542069170.jpg"),
    "s5_fr":   os.path.join(pe.BRAIN_DIR, "chronomancer_morning_dew_launch_1x6_1798202497881.jpg"),
    "s5_br":   os.path.join(pe.BRAIN_DIR, "chronomancer_morning_dew_br_sheet_v1_1798202623959.jpg"),
    "s6_fr":   os.path.join(pe.BRAIN_DIR, "chronomancer_life_sapling_1x6_1798202498913.jpg"),
    "s6_br":   os.path.join(pe.BRAIN_DIR, "chronomancer_life_sapling_plant_br_sheet_1798202622868.jpg"),
    "s7_fr":   os.path.join(pe.BRAIN_DIR, "chronomancer_season_relay_flourish_sheet_1798202565714.jpg"),
    "s7_br":   os.path.join(pe.BRAIN_DIR, "chronomancer_season_relay_br_sheet_1798202679748.jpg"),
    "s8_fr":   os.path.join(pe.BRAIN_DIR, "worldtree_bloom_ultimate_sheet_1798202563097.jpg"),
    "s8_br":   os.path.join(pe.BRAIN_DIR, "chronomancer_worldtree_bloom_br_sheet_1798202684427.jpg"),
}

VFX_DIR = os.path.join(pe.LEGACY_ROOT, "04_chronomancer", "Skills", "VFX")
VFX_SPECS = {
    "vfx_01_worldtree_echo":  {"path": os.path.join(VFX_DIR, "vfx_01_worldtree_echo", "vfx_01_worldtree_echo_Sheet.png"), "frames": 24, "fps": 24, "size": 96, "pivotX": 48, "pivotY": 66, "impactTriggerFrame": 5},
    "vfx_04_morning_dew":     {"path": os.path.join(VFX_DIR, "vfx_04_morning_dew", "vfx_04_morning_dew_Sheet.png"), "frames": 24, "fps": 24, "size": 96, "pivotX": 48, "pivotY": 48, "projFlyFrames": 8, "impactStart": 8, "speed": 210},
    "vfx_02_sprout_bloom":    {"path": os.path.join(VFX_DIR, "vfx_02_sprout_bloom", "vfx_02_sprout_bloom_Sheet.png"), "frames": 24, "fps": 24, "size": 96, "pivotX": 48, "pivotY": 72},
    "vfx_03_forest_pulse":    {"path": os.path.join(VFX_DIR, "vfx_03_forest_pulse", "vfx_03_forest_pulse_Sheet.png"), "frames": 24, "fps": 24, "size": 96, "pivotX": 48, "pivotY": 72},
    "vfx_05_thorn_vine":      {"path": os.path.join(VFX_DIR, "vfx_05_thorn_vine", "vfx_05_thorn_vine_Sheet.png"), "frames": 24, "fps": 24, "size": 96, "pivotX": 48, "pivotY": 72, "impactTriggerFrame": 5},
    "vfx_06_life_sapling":    {"path": os.path.join(VFX_DIR, "vfx_06_life_sapling", "vfx_06_life_sapling_Sheet.png"), "frames": 24, "fps": 24, "size": 96, "pivotX": 48, "pivotY": 72},
    "vfx_07_season_flower":   {"path": os.path.join(VFX_DIR, "vfx_07_season_flower", "vfx_07_season_flower_Sheet.png"), "frames": 24, "fps": 24, "size": 96, "pivotX": 48, "pivotY": 72},
    "vfx_08_worldtree_bloom": {"path": os.path.join(VFX_DIR, "vfx_08_worldtree_bloom", "vfx_08_worldtree_bloom_Sheet.png"), "frames": 24, "fps": 24, "size": 96, "pivotX": 48, "pivotY": 72},
}

SKILLS = [
    dict(
        slug="01_worldtree_echo", key="1-1", ko="세계수의 울림", en="Worldtree Echo",
        fps=12.0, hit_frame=2, vfx_id="vfx_01_worldtree_echo", vfx_mode="ranged_summon",
        rows=1, cols=6, recover_idx=5,
        phases=["F0 Gather", "F1 Channel", "F2 Echo Cast!", "F3 Hold", "F4 Draw", "F5 Recover"],
        lunge_x=[0, 0, 1, 1, 0, 0], jump_y=[0, 0, 0, 0, 0, 0],
        fr_key="s1_fr", br_key="s1_br",
    ),
    dict(
        slug="05_morning_dew", key="1-2", ko="이슬방울", en="Morning Dew",
        fps=12.0, hit_frame=2, vfx_id="vfx_04_morning_dew", vfx_mode="projectile",
        rows=1, cols=6, recover_idx=5,
        phases=["F0 Gather", "F1 Cup", "F2 Dew Cast!", "F3 Follow", "F4 Draw", "F5 Recover"],
        lunge_x=[0, -1, 2, 2, 0, 0], jump_y=[0, 0, 0, 0, 0, 0],
        fr_key="s5_fr", br_key="s5_br",
    ),
    dict(
        slug="02_life_sprout", key="2-1", ko="생명의 새싹", en="Life Sprout",
        fps=12.0, hit_frame=2, vfx_id="vfx_02_sprout_bloom", vfx_mode="self_feet",
        rows=1, cols=6, recover_idx=5,
        phases=["F0 Prayer", "F1 Focus", "F2 Bloom!", "F3 Blessing", "F4 Lower", "F5 Recover"],
        lunge_x=[0, 0, 0, 0, 0, 0], jump_y=[0, 0, 0, 0, 0, 0],
        fr_key="s2_fr", br_key="s2_br",
    ),
    dict(
        slug="04_forest_pulse", key="2-2", ko="숲의 맥박", en="Forest Pulse",
        fps=12.0, hit_frame=2, vfx_id="vfx_03_forest_pulse", vfx_mode="self_feet",
        rows=1, cols=6, recover_idx=5,
        phases=["F0 Ready", "F1 Lift", "F2 Sky Pulse!", "F3 Hold", "F4 Lower", "F5 Recover"],
        lunge_x=[0, 0, 0, 0, 0, 0], jump_y=[0, 0, 0, 0, 0, 0],
        fr_key="s4_fr", br_key="s4_br",
    ),
    dict(
        slug="03_thorn_vine", key="3-1", ko="가시덩굴", en="Thorn Vine",
        fps=12.0, hit_frame=2, vfx_id="vfx_05_thorn_vine", vfx_mode="ranged_summon",
        rows=1, cols=6, recover_idx=5,
        phases=["F0 Ready", "F1 Windup", "F2 Bind Sweep!", "F3 Hold", "F4 Rise", "F5 Recover"],
        lunge_x=[0, 0, 1, 1, 0, 0], jump_y=[0, 0, 0, 0, 0, 0],
        fr_key="s3_fr", br_key="s3_br",
    ),
    dict(
        slug="06_life_sapling", key="3-2", ko="생명의 묘목", en="Life Sapling",
        fps=11.0, hit_frame=2, vfx_id="vfx_06_life_sapling", vfx_mode="self_feet",
        rows=1, cols=6, recover_idx=5,
        phases=["F0 Ready", "F1 Kneel", "F2 Plant Seed!", "F3 Nurture", "F4 Stand", "F5 Recover"],
        lunge_x=[0, 0, 1, 1, 0, 0], jump_y=[0, 0, 0, 0, 0, 0],
        fr_key="s6_fr", br_key="s6_br",
    ),
    dict(
        slug="07_season_relay", key="4-1", ko="계절의 중계", en="Season Relay",
        fps=12.0, hit_frame=2, vfx_id="vfx_07_season_flower", vfx_mode="self_feet",
        rows=1, cols=6, recover_idx=5,
        phases=["F0 Poise", "F1 Gather", "F2 Flourish!", "F3 Sway", "F4 Settle", "F5 Recover"],
        lunge_x=[0, -1, 1, 1, 0, 0], jump_y=[0, 0, 0, -2, 0, 0],
        air_frames=[3],
        fr_key="s7_fr", br_key="s7_br",
    ),
    dict(
        slug="08_worldtree_bloom", key="4-2", ko="세계수의 만개", en="Worldtree Bloom",
        fps=11.0, hit_frame=3, vfx_id="vfx_08_worldtree_bloom", vfx_mode="self_feet",
        rows=2, cols=4, recover_idx=7,
        phases=["F0 Prayer", "F1 Charge", "F2 Ascend", "F3 Bloom Peak!", "F4 Radiance", "F5 Descend", "F6 Land", "F7 Recover"],
        lunge_x=[0, 0, 0, 0, 0, 0, 0, 0], jump_y=[0, 0, -5, -10, -9, -5, 0, 0],
        air_frames=[2, 3, 4, 5],
        fr_key="s8_fr", br_key="s8_br",
    ),
]


def measure_right_tip(arr):
    a = arr[:, :, 3] >= 128
    ys, xs = np.where(a)
    if len(xs) == 0:
        return 66, 56
    mx = int(xs.max())
    my = int(round(float(ys[xs == mx].mean())))
    return mx, my


def measure_top_tip(arr):
    a = arr[:, :, 3] >= 128
    ys, xs = np.where(a)
    if len(xs) == 0:
        return 48, 30
    my = int(ys.min())
    mx = int(round(float(xs[ys == my].mean())))
    return mx, my


def apply_trails_04(arr, slug, fi, is_back):
    under = np.zeros_like(arr)
    over = np.zeros_like(arr)
    rx, ry = measure_right_tip(arr)
    tx, ty = measure_top_tip(arr)

    if slug == "01_worldtree_echo":
        if fi == 2:
            # Temporal clock-dial cast ring right off outstretched hand!
            pe.draw_sg_arc(over, rx + 2, ry, 5, 11, -180, 180, thick=2.0, primary="sec", add_rim=True, theme=THEME_04)
            pe.draw_sg_arc(over, rx + 6, ry, 7, 14, -64, 64, thick=2.6, primary="pri", add_rim=True, theme=THEME_04)
            pe.draw_star_glint(over, rx + 2, ry, radius=3, theme=THEME_04)
        elif fi == 3:
            pe.draw_sg_arc(over, rx + 4, ry, 6, 13, -180, 180, thick=1.4, primary="pri", add_rim=False, fade=True, theme=THEME_04)

    elif slug == "02_life_sprout":
        if fi == 2:
            # Restorative emerald-gold bloom ring beneath boots + gentle sparkles!
            pe.draw_sg_arc(under, 48, 76, 18, 5, -180, 180, thick=2.2, primary="pri", add_rim=True, theme=THEME_04)
            pe.draw_star_glint(over, 34, 48, radius=2, theme=THEME_04)
            pe.draw_star_glint(over, 62, 48, radius=2, theme=THEME_04)
            for sx, sy, c in [(40, 38, THEME_04["pri"]), (56, 38, THEME_04["sec"]), (48, 34, THEME_04["rose"])]:
                pe.put_px(over, sx, sy, c)
        elif fi == 3:
            pe.draw_sg_arc(under, 48, 76, 21, 6, -180, 180, thick=1.5, primary="sec", add_rim=False, fade=True, theme=THEME_04)
            for sx, sy, c in [(36, 44, THEME_04["pri"]), (60, 44, THEME_04["sec"]), (48, 32, THEME_04["core"])]:
                pe.put_px(over, sx, sy, c)

    elif slug == "03_thorn_vine":
        if fi == 1:
            pe.draw_star_glint(over, rx, ry, radius=2, theme=THEME_04)
        elif fi == 2:
            # Downward emerald-gold bind sweep arc ahead of sweeping hand!
            pe.draw_sg_arc(over, 50, 56, 21, 18, -58, 54, thick=3.2, primary="pri", add_rim=True, theme=THEME_04)
            pe.draw_star_glint(over, rx + 2, ry + 2, radius=3, theme=THEME_04)
        elif fi == 3:
            pe.draw_sg_arc(over, 52, 57, 22, 18, -32, 52, thick=1.5, primary="sec", add_rim=False, fade=True, theme=THEME_04)

    elif slug == "04_forest_pulse":
        if fi == 1:
            pe.draw_star_glint(over, tx, ty, radius=2, theme=THEME_04)
        elif fi == 2:
            # Skyward pocket-watch golden-emerald healing beacon + ground pulse ring!
            pe.draw_sg_arc(under, 48, 76, 18, 5, -180, 180, thick=2.2, primary="sec", add_rim=True, theme=THEME_04)
            pe.draw_sg_arc(over, tx, max(10, ty - 2), 9, 3, -180, 180, thick=1.6, primary="pri", add_rim=True, theme=THEME_04)
            pe.draw_sg_line(over, tx, ty, tx, max(4, ty - 16), half_w=1.6, primary="sec", add_rim=True, theme=THEME_04)
            pe.draw_star_glint(over, tx, ty, radius=3, theme=THEME_04)
        elif fi == 3:
            pe.draw_sg_arc(under, 48, 76, 22, 6, -180, 180, thick=1.4, primary="pri", add_rim=False, fade=True, theme=THEME_04)
            pe.draw_star_glint(over, tx, ty, radius=2, theme=THEME_04)

    elif slug == "05_morning_dew":
        if fi == 1:
            pe.draw_star_glint(over, rx, ry, radius=2, theme=THEME_04)
        elif fi == 2:
            # Crisp emerald-mint dewdrop launch ripple right at outstretched fingertips!
            pe.draw_sg_arc(over, rx + 2, ry, 5, 10, -78, 78, thick=2.6, primary="pri", add_rim=True, theme=THEME_04)
            pe.draw_star_glint(over, rx + 3, ry, radius=3, theme=THEME_04)
            for sx, sy, c in [(rx + 7, ry - 5, THEME_04["core"]), (rx + 8, ry + 4, THEME_04["sec"])]:
                pe.put_px(over, sx, sy, c)
        elif fi == 3:
            pe.draw_sg_arc(over, rx + 4, ry, 6, 11, -60, 60, thick=1.4, primary="sec", add_rim=False, fade=True, theme=THEME_04)
            pe.draw_star_glint(over, rx + 2, ry - 2, radius=2, theme=THEME_04)

    elif slug == "06_life_sapling":
        if fi == 2:
            # Grounded earth-blessing ring around planting hand + rising sprout glints!
            pe.draw_sg_arc(under, 53, 76, 17, 5, -180, 180, thick=2.2, primary="pri", add_rim=True, theme=THEME_04)
            pe.draw_star_glint(over, min(88, rx + 2), min(76, ry + 2), radius=3, theme=THEME_04)
            for sx, sy, c in [(58, 62, THEME_04["pri"]), (63, 56, THEME_04["sec"]), (54, 54, THEME_04["core"])]:
                pe.put_px(over, sx, sy, c)
        elif fi == 3:
            pe.draw_sg_arc(under, 52, 76, 21, 6, -180, 180, thick=1.5, primary="sec", add_rim=False, fade=True, theme=THEME_04)
            pe.draw_star_glint(over, min(88, rx + 2), max(24, ry - 4), radius=2, theme=THEME_04)
            for sx, sy, c in [(56, 52, THEME_04["pri"]), (62, 46, THEME_04["rose"]), (48, 44, THEME_04["sec"])]:
                pe.put_px(over, sx, sy, c)

    elif slug == "07_season_relay":
        if fi == 1:
            pe.draw_star_glint(over, rx, ry, radius=2, theme=THEME_04)
        elif fi == 2:
            # Sweeping seasonal petal-gold conductor ribbon arc + gentle breeze ring!
            pe.draw_sg_arc(under, 48, 76, 18, 5, -180, 180, thick=2.0, primary="sec", add_rim=True, theme=THEME_04)
            pe.draw_sg_arc(over, 50, 50, 22, 16, -110, 32, thick=2.8, primary="pri", add_rim=True, theme=THEME_04)
            pe.draw_star_glint(over, rx + 1, ry, radius=3, theme=THEME_04)
        elif fi == 3:
            pe.draw_sg_arc(under, 48, 76, 22, 6, -180, 180, thick=1.4, primary="pri", add_rim=False, fade=True, theme=THEME_04)
            pe.draw_sg_arc(over, 50, 48, 23, 16, -70, 40, thick=1.4, primary="sec", add_rim=False, fade=True, theme=THEME_04)
            pe.draw_star_glint(over, rx + 2, ry - 2, radius=2, theme=THEME_04)

    elif slug == "08_worldtree_bloom":
        if fi == 2:
            pe.draw_sg_arc(under, 48, 76, 16, 4, -180, 180, thick=1.8, primary="pri", add_rim=True, theme=THEME_04)
            pe.draw_star_glint(over, 32, 44, radius=2, theme=THEME_04)
            pe.draw_star_glint(over, 64, 44, radius=2, theme=THEME_04)
        elif fi == 3:
            # Grand celestial clock-halo behind levitating oracle + wide ground sanctuary ring!
            pe.draw_sg_arc(under, 48, 44, 22, 22, -180, 180, thick=2.4, primary="sec", add_rim=True, theme=THEME_04)
            pe.draw_sg_arc(under, 48, 76, 22, 6, -180, 180, thick=2.2, primary="pri", add_rim=True, theme=THEME_04)
            pe.draw_star_glint(over, 26, 36, radius=3, theme=THEME_04)
            pe.draw_star_glint(over, 70, 36, radius=3, theme=THEME_04)
            pe.draw_star_glint(over, 48, 18, radius=3, theme=THEME_04)
        elif fi == 4:
            pe.draw_sg_arc(under, 48, 44, 24, 24, -180, 180, thick=1.6, primary="pri", add_rim=False, fade=True, theme=THEME_04)
            pe.draw_sg_arc(under, 48, 76, 24, 6, -180, 180, thick=1.5, primary="sec", add_rim=False, fade=True, theme=THEME_04)
            for sx, sy, c in [(28, 34, THEME_04["sec"]), (68, 34, THEME_04["pri"]), (48, 17, THEME_04["core"]), (38, 24, THEME_04["rose"]), (58, 24, THEME_04["rose"])]:
                pe.put_px(over, sx, sy, c)
        elif fi == 5:
            pe.draw_sg_arc(under, 48, 76, 19, 5, -180, 180, thick=1.2, primary="pri", add_rim=False, fade=True, theme=THEME_04)
            pe.draw_star_glint(over, 34, 42, radius=2, theme=THEME_04)
            pe.draw_star_glint(over, 62, 42, radius=2, theme=THEME_04)

    return pe.composite_layers(under, arr, over)


COL_LAV_LT  = np.array([244, 236, 252, 255], dtype=np.uint8)
COL_LAV_MID = np.array([214, 202, 238, 255], dtype=np.uint8)
COL_LAV_SH  = np.array([176, 160, 212, 255], dtype=np.uint8)
COL_LAV_DK  = np.array([134, 118, 174, 255], dtype=np.uint8)


def find_chrono_lavender_head(arr):
    """Find largest lavender hair component; return (head_crown, h_right, best_pts)."""
    H, W = arr.shape[:2]
    a = arr[:, :, 3] >= 128
    if not a.any():
        return None
    rgb = arr[:, :, :3].astype(np.int32)
    is_lav = a & (
        ((rgb[:, :, 0] == 244) & (rgb[:, :, 1] == 236) & (rgb[:, :, 2] == 252)) |
        ((rgb[:, :, 0] == 214) & (rgb[:, :, 1] == 202) & (rgb[:, :, 2] == 238)) |
        ((rgb[:, :, 0] == 176) & (rgb[:, :, 1] == 160) & (rgb[:, :, 2] == 212)) |
        ((rgb[:, :, 0] == 134) & (rgb[:, :, 1] == 118) & (rgb[:, :, 2] == 174))
    )
    from collections import deque
    vis = np.zeros_like(is_lav)
    best_pts = []
    for y in range(H):
        for x in range(W):
            if is_lav[y, x] and not vis[y, x]:
                q = deque([(y, x)])
                vis[y, x] = True
                pts = []
                while q:
                    cy, cx = q.popleft()
                    pts.append((cy, cx))
                    for dy in (-1, 0, 1):
                        for dx in (-1, 0, 1):
                            if dy == 0 and dx == 0:
                                continue
                            ny, nx = cy + dy, cx + dx
                            if 0 <= ny < H and 0 <= nx < W and is_lav[ny, nx] and not vis[ny, nx]:
                                vis[ny, nx] = True
                                q.append((ny, nx))
                if len(pts) > len(best_pts):
                    best_pts = pts
    if len(best_pts) < 12:
        return None
    hys = [p[0] for p in best_pts]
    head_crown = max(1, min(hys) - 1)
    cr_cols = {}
    for py, px in best_pts:
        if head_crown + 4 <= py <= head_crown + 8:
            cr_cols[px] = cr_cols.get(px, 0) + 1
    solid_cr_xs = [x for x, cnt in cr_cols.items() if cnt >= 2]
    h_right = max(solid_cr_xs) if solid_cr_xs else max(cr_cols.keys())
    return head_crown, h_right, best_pts


def style_chrono_face_bard_like(arr):
    """
    Apply the exact 05_bard adorable curved winged-eyelash expression onto 04_chronomancer's
    canonical FR head:
      - Symmetrical curved outer lash wings at (lx-1, ey) and (rx+2, ey)
      - Replaces the heavy 2px black wall ('##') on the right eye/cheek with soft lavender side-hair
        and a clean 1px dark outer silhouette
      - Crisp 2x2 blue 5번 eyes, symmetrical pink blush, and clean 5px warm-skin chin [lx..rx]!
    """
    out = arr.copy()
    info = find_chrono_lavender_head(out)
    if info is None:
        return out
    head_crown, h_right, _ = info
    ey = head_crown + 10
    rx = h_right - 4
    lx = rx - 4

    et_u8 = np.array(CHAR_CFG["eye_top"], dtype=np.uint8)
    eb_u8 = np.array(CHAR_CFG["eye_bot"], dtype=np.uint8)

    # Clean forehead bangs directly above eyes & between lashes
    pe.put_px(out, lx + 2, ey - 1, COL_LAV_MID)
    pe.put_px(out, rx - 1, ey - 1, COL_LAV_MID)
    pe.put_px(out, rx + 2, ey - 1, COL_LAV_MID)
    pe.put_px(out, rx + 3, ey - 1, COL_LAV_LT)
    pe.put_px(out, rx + 4, ey - 1, pe.COL_OUTLINE)

    # Symmetrical curved winged upper lashes (exact 05_bard arch!)
    pe.put_px(out, lx - 1, ey,     pe.COL_OUTLINE)
    pe.put_px(out, lx,     ey - 1, pe.COL_OUTLINE)
    pe.put_px(out, lx + 1, ey - 1, pe.COL_SOFT_OUT)
    pe.put_px(out, rx,     ey - 1, pe.COL_SOFT_OUT)
    pe.put_px(out, rx + 1, ey - 1, pe.COL_OUTLINE)
    pe.put_px(out, rx + 2, ey,     pe.COL_OUTLINE)

    # Soft lavender side-hair framing right eye/cheek (replaces old thick 2px '##' wall!)
    pe.put_px(out, rx + 3, ey,     COL_LAV_MID)
    pe.put_px(out, rx + 4, ey,     pe.COL_OUTLINE)

    pe.put_px(out, lx - 1, ey + 1, COL_LAV_MID)
    pe.put_px(out, rx + 2, ey + 1, COL_LAV_MID)
    pe.put_px(out, rx + 3, ey + 1, COL_LAV_SH)
    pe.put_px(out, rx + 4, ey + 1, pe.COL_OUTLINE)

    # Crisp 2x2 blue 5번 eyes + warm skin nose bridge
    for x in range(lx, rx + 2):
        pe.put_px(out, x, ey,     pe.COL_SKIN_LT)
        pe.put_px(out, x, ey + 1, pe.COL_SKIN_LT)
        pe.put_px(out, x, ey + 2, pe.COL_SKIN_LT)
    pe.put_px(out, lx,     ey,     pe.COL_SCLERA)
    pe.put_px(out, lx + 1, ey,     et_u8)
    pe.put_px(out, lx,     ey + 1, pe.COL_SCLERA)
    pe.put_px(out, lx + 1, ey + 1, eb_u8)

    pe.put_px(out, rx,     ey,     et_u8)
    pe.put_px(out, rx + 1, ey,     pe.COL_SCLERA)
    pe.put_px(out, rx,     ey + 1, eb_u8)
    pe.put_px(out, rx + 1, ey + 1, pe.COL_SCLERA)

    # Symmetrical pink blush + soft lavender cheek frame
    pe.put_px(out, lx,     ey + 2, pe.COL_BLUSH)
    pe.put_px(out, rx + 1, ey + 2, pe.COL_BLUSH)
    pe.put_px(out, rx + 2, ey + 2, COL_LAV_SH)
    pe.put_px(out, rx + 3, ey + 2, COL_LAV_MID)
    pe.put_px(out, rx + 4, ey + 2, pe.COL_OUTLINE)

    # Clean 5px warm-skin chin row [lx .. rx] + soft lavender right-chin lock
    for x in range(lx, rx + 1):
        pe.put_px(out, x, ey + 3, pe.COL_SKIN_LT)
    pe.put_px(out, lx - 1, ey + 3, COL_LAV_LT)
    pe.put_px(out, rx + 1, ey + 3, COL_LAV_SH)
    pe.put_px(out, rx + 2, ey + 3, COL_LAV_MID)
    pe.put_px(out, rx + 3, ey + 3, pe.COL_OUTLINE)

    return out


def extract_canonical_chrono_head(arr):
    """
    Extract canonical FR head patch (crown, bangs, gold hairpin, Bard-style winged eyes,
    blush, 5px chin, right side-hair) anchored at (head_crown, h_right), preserving each
    frame's dynamic flowing left ponytail outside dx < -14!
    """
    info = find_chrono_lavender_head(arr)
    assert info is not None, "Could not locate canonical Chronomancer head"
    head_crown, h_right, _ = info
    H, W = arr.shape[:2]

    dy_min, dy_max = 0, 13
    dx_min, dx_max = -15, 1
    ph = dy_max - dy_min + 1
    pw = dx_max - dx_min + 1
    patch = np.zeros((ph, pw, 4), dtype=np.uint8)

    for dy in range(dy_min, dy_max + 1):
        sy = head_crown + dy
        if not (0 <= sy < H):
            continue
        for dx in range(dx_min, dx_max + 1):
            sx = h_right + dx
            if not (0 <= sx < W) or arr[sy, sx, 3] < 128:
                continue
            # Leave lower-left ponytail free (dy >= 11 and dx <= -12) so dynamic ponytail blends naturally!
            if dy >= 11 and dx <= -12:
                continue
            patch[dy - dy_min, dx - dx_min] = arr[sy, sx]

    return patch, dy_min, dx_min


def apply_canonical_chrono_head(arr, canon_patch, dy_min, dx_min):
    """
    Stamp the unified Bard-style canonical FR head onto every 04_chronomancer FR frame,
    anchored cleanly to the frame's own (head_crown, h_right) while preserving flowing
    left ponytail hair and any raised foreground golden pocket-watch/arm!
    """
    out = arr.copy()
    info = find_chrono_lavender_head(out)
    if info is None:
        return out
    head_crown, h_right, _ = info
    H, W = out.shape[:2]
    ph, pw = canon_patch.shape[:2]

    # Save any foreground raised golden pocket-watch pixels on the far right (e.g. 04_forest_pulse F2/F3)
    rgb = out[:, :, :3].astype(np.int32)
    a = out[:, :, 3] >= 128
    is_gold = a & (
        ((rgb[:, :, 0] == 138) & (rgb[:, :, 1] == 96) & (rgb[:, :, 2] == 44)) |
        ((rgb[:, :, 0] == 192) & (rgb[:, :, 1] == 144) & (rgb[:, :, 2] == 62)) |
        ((rgb[:, :, 0] == 234) & (rgb[:, :, 1] == 192) & (rgb[:, :, 2] == 92)) |
        ((rgb[:, :, 0] == 254) & (rgb[:, :, 1] == 228) & (rgb[:, :, 2] == 146))
    )
    watch_seed = is_gold.copy()
    watch_seed[:, :max(0, h_right - 1)] = False
    watch_seed[min(H, head_crown + 15):, :] = False
    watch_keep = watch_seed.copy()
    if watch_seed.any():
        wy, wx = np.where(watch_seed)
        for y, x in zip(wy, wx):
            for oy in (-1, 0, 1):
                for ox in (-1, 0, 1):
                    ny, nx = y + oy, x + ox
                    if 0 <= ny < H and max(0, h_right - 1) <= nx < W and a[ny, nx]:
                        watch_keep[ny, nx] = True
    saved_watch = np.zeros_like(out)
    saved_watch[watch_keep] = out[watch_keep]

    # Clear old jittery forehead/face/right-cheek pixels inside canonical head zone
    for dy in range(-1, 14):
        ty = head_crown + dy
        if not (0 <= ty < H):
            continue
        for dx in range(-11, 3):
            tx = h_right + dx
            if not (0 <= tx < W) or watch_keep[ty, tx]:
                continue
            if dy >= 13 and dx <= -9:
                continue
            # Keep collar gold/navy below chin if outside canonical patch
            if dy >= 13 and (dx >= 1):
                continue
            out[ty, tx] = (0, 0, 0, 0)

    # Stamp canonical Bard-style FR head
    oy = head_crown + dy_min
    ox = h_right + dx_min
    for py in range(ph):
        ty = oy + py
        if not (0 <= ty < H):
            continue
        for px in range(pw):
            tx = ox + px
            if 0 <= tx < W and canon_patch[py, px, 3] >= 128:
                out[ty, tx] = canon_patch[py, px]

    if watch_keep.any():
        out[watch_keep] = saved_watch[watch_keep]

    return out


def main():
    base_fr_raw = pe.extract_single_standing_base(RAW["base_fr"], PAL_04, CHAR_CFG["eye_top"], CHAR_CFG["eye_bot"], CHAR_CFG["hair_bang"], is_back=True)
    canon_fr_src = style_chrono_face_bard_like(base_fr_raw)
    canon_fr, fr_dy_min, fr_dx_min = extract_canonical_chrono_head(canon_fr_src)

    base_fr = apply_canonical_chrono_head(base_fr_raw, canon_fr, fr_dy_min, fr_dx_min)
    base_br = pe.extract_single_standing_base(RAW["base_br"], PAL_04, CHAR_CFG["eye_top"], CHAR_CFG["eye_bot"], CHAR_CFG["hair_bang"], is_back=True)

    run_fr_raw = pe.extract_run_strip(RAW["run_fr"], PAL_04, CHAR_CFG["eye_top"], CHAR_CFG["eye_bot"], CHAR_CFG["hair_bang"], is_back=True)
    run_fr = [Image.fromarray(apply_canonical_chrono_head(np.array(im), canon_fr, fr_dy_min, fr_dx_min), "RGBA") for im in run_fr_raw]
    run_br = pe.extract_run_strip(RAW["run_br"], PAL_04, CHAR_CFG["eye_top"], CHAR_CFG["eye_bot"], CHAR_CFG["hair_bang"], is_back=True)

    skills_results = []
    for sk in SKILLS:
        fr_b_raw = pe.extract_skill_strip(RAW[sk["fr_key"]], sk["rows"], sk["cols"], sk["recover_idx"], sk["lunge_x"], sk["jump_y"], PAL_04, CHAR_CFG["eye_top"], CHAR_CFG["eye_bot"], CHAR_CFG["hair_bang"], is_back=True)
        fr_b = [apply_canonical_chrono_head(a, canon_fr, fr_dy_min, fr_dx_min) for a in fr_b_raw]
        br_b = pe.extract_skill_strip(RAW[sk["br_key"]], sk["rows"], sk["cols"], sk["recover_idx"], sk["lunge_x"], sk["jump_y"], PAL_04, CHAR_CFG["eye_top"], CHAR_CFG["eye_bot"], CHAR_CFG["hair_bang"], is_back=True)
        fr_v = [Image.fromarray(apply_trails_04(a, sk["slug"], fi, False), "RGBA") for fi, a in enumerate(fr_b)]
        br_v = [Image.fromarray(apply_trails_04(a, sk["slug"], fi, True), "RGBA") for fi, a in enumerate(br_b)]
        skills_results.append({
            "skill": sk,
            "fr_body": [Image.fromarray(a, "RGBA") for a in fr_b],
            "br_body": [Image.fromarray(a, "RGBA") for a in br_b],
            "fr_vfx": fr_v,
            "br_vfx": br_v,
        })

    info = pe.save_character_full_package(CHAR_CFG, base_fr, base_br, run_fr, run_br, skills_results, VFX_SPECS)
    print(f"=== 04_chronomancer COMPLETE === Preview: {info['preview']} | HTML: {info['html']} ({info['kb']:.1f} KB)")


if __name__ == "__main__":
    main()
