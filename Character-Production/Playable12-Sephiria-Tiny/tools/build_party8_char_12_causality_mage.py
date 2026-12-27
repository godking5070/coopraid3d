# -*- coding: utf-8 -*-
"""Build complete 37px Party8 package for 12_causality_mage (인과술사 · Caster 2 · 8 Skills + Healer Face Lock)."""
import os
import sys
from collections import deque
import numpy as np
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import party8_engine as pe

PAL_12 = np.array([
    [33, 27, 43], [56, 46, 62],
    [68, 52, 176], [128, 110, 248],
    [162, 152, 198], [204, 196, 232], [232, 228, 248], [248, 246, 254],
    [52, 42, 82], [84, 68, 126], [124, 106, 164],
    [152, 106, 44], [208, 156, 62], [244, 202, 96], [254, 232, 154],
    [206, 202, 218], [248, 246, 240], [252, 250, 246],
    [224, 184, 158], [248, 222, 198], [240, 174, 162],
    [112, 204, 248], [178, 232, 254], [194, 154, 244], [234, 196, 254],
], dtype=np.float32)

# Character-themed 2단계 클린 스테인드글라스 palette (Prismatic Glass Cyan + Clockwork Gold + Causality Amethyst)
THEME_12 = {
    "rim":  np.array([33, 27, 43, 255], dtype=np.uint8),
    "core": np.array([255, 254, 248, 255], dtype=np.uint8),
    "pri":  np.array([128, 224, 254, 255], dtype=np.uint8),  # prismatic glass cyan
    "sec":  np.array([250, 212, 98, 255], dtype=np.uint8),   # clockwork gold
    "deep": np.array([126, 94, 214, 255], dtype=np.uint8),   # causality amethyst
    "rose": np.array([242, 176, 252, 255], dtype=np.uint8),  # prism pink-lavender
}

CHAR_CFG = {
    "slug": "12_causality_mage",
    "ko": "인과술사",
    "en": "Causality Mage",
    "role": "캐스터",
    "face_style": pe.FACE_STYLE_HEALER,
    "eye_top": (68, 52, 176, 255),
    "eye_bot": (128, 110, 248, 255),
    "hair_bang": (232, 228, 248, 255),
}

RAW = {
    "base_fr": os.path.join(pe.BRAIN_DIR, "causality_mage_fr_sprite_v3_1797558350141.jpg"),
    "base_br": os.path.join(pe.BRAIN_DIR, "causality_mage_br_v3_1797558318402.jpg"),
    "run_fr":  os.path.join(pe.BRAIN_DIR, "causality_mage_run_fr_1x6_v2_1797558472413.jpg"),
    "run_br":  os.path.join(pe.BRAIN_DIR, "causality_mage_br_run_1x6_1797558436332.jpg"),
    "s1_fr":   os.path.join(pe.BRAIN_DIR, "causality_mage_glass_shard_1x6_v2_1797558562754.jpg"),
    "s1_br":   os.path.join(pe.BRAIN_DIR, "causality_mage_br_attack_1x6_v2_1797558626601.jpg"),
    "s2_fr":   os.path.join(pe.BRAIN_DIR, "causality_mage_scythe_swing_2x4_v3_1797558700242.jpg"),
    "s2_br":   os.path.join(pe.BRAIN_DIR, "causality_mage_scythe_attack_br_v2_1797558687687.jpg"),
    "s3_fr":   os.path.join(pe.BRAIN_DIR, "causality_mage_crystal_break_1x6_1797558727901.jpg"),
    "s3_br":   os.path.join(pe.BRAIN_DIR, "causality_mage_br_crystal_break_1x6_v2_1797558773615.jpg"),
    "s4_fr":   os.path.join(pe.BRAIN_DIR, "causality_mage_mirror_wall_1x6_1797558771564.jpg"),
    "s4_br":   os.path.join(pe.BRAIN_DIR, "causality_mage_br_mirror_wall_sheet_1797558813312.jpg"),
    "s5_fr":   os.path.join(pe.BRAIN_DIR, "causality_mage_prism_spear_1x6_v3_1798366631612.jpg"),
    "s5_br":   os.path.join(pe.BRAIN_DIR, "causality_mage_br_prism_spear_sheet_v2_1798366983437.jpg"),
    "s6_fr":   os.path.join(pe.BRAIN_DIR, "causality_mage_skill6_mirror_shield_sheet_v2_1798366699561.jpg"),
    "s6_br":   os.path.join(pe.BRAIN_DIR, "causality_mage_br_skill6_mirror_shield_1798367025411.jpg"),
    "s7_fr":   os.path.join(pe.BRAIN_DIR, "causality_mage_skill7_reaper_projection_1x6_1798366818004.jpg"),
    "s7_br":   os.path.join(pe.BRAIN_DIR, "causality_mage_br_reaper_projection_1x6_1798367076541.jpg"),
    "s8_fr":   os.path.join(pe.BRAIN_DIR, "causality_mage_skill8_kaleidoscope_end_sheet_1798366899686.jpg"),
    "s8_br":   os.path.join(pe.BRAIN_DIR, "causality_mage_br_kaleidoscope_end_sheet_v2_1798367148902.jpg"),
}

VFX_DIR = os.path.join(pe.LEGACY_ROOT, "12_causality_mage", "Skills", "VFX")
VFX_SPECS = {
    "vfx_01_glass_shard":      {"path": os.path.join(VFX_DIR, "vfx_01_glass_shard", "vfx_01_glass_shard_Sheet.png"), "frames": 24, "fps": 24, "size": 96, "pivotX": 48, "pivotY": 48, "projFlyFrames": 8, "impactStart": 8, "speed": 235},
    "vfx_02_prism_beam":       {"path": os.path.join(VFX_DIR, "vfx_02_prism_beam", "vfx_02_prism_beam_Sheet.png"), "frames": 24, "fps": 24, "size": 96, "pivotX": 48, "pivotY": 48, "projFlyFrames": 8, "impactStart": 8, "speed": 265},
    "vfx_03_phantom_scythe_x": {"path": os.path.join(VFX_DIR, "vfx_03_phantom_scythe_x", "vfx_03_phantom_scythe_x_Sheet.png"), "frames": 24, "fps": 24, "size": 96, "pivotX": 48, "pivotY": 54},
    "vfx_04_crystal_shatter":  {"path": os.path.join(VFX_DIR, "vfx_04_crystal_shatter", "vfx_04_crystal_shatter_Sheet.png"), "frames": 24, "fps": 24, "size": 96, "pivotX": 48, "pivotY": 62, "impactTriggerFrame": 6},
    "vfx_05_mirror_counter":   {"path": os.path.join(VFX_DIR, "vfx_05_mirror_counter", "vfx_05_mirror_counter_Sheet.png"), "frames": 24, "fps": 24, "size": 96, "pivotX": 48, "pivotY": 72},
    "vfx_06_mirror_shield":    {"path": os.path.join(VFX_DIR, "vfx_06_mirror_shield", "vfx_06_mirror_shield_Sheet.png"), "frames": 24, "fps": 24, "size": 96, "pivotX": 48, "pivotY": 72},
    "vfx_07_reaper_behead":    {"path": os.path.join(VFX_DIR, "vfx_07_reaper_behead", "vfx_07_reaper_behead_Sheet.png"), "frames": 24, "fps": 24, "size": 96, "pivotX": 48, "pivotY": 54},
    "vfx_09_kaleidoscope_end": {"path": os.path.join(VFX_DIR, "vfx_09_kaleidoscope_end", "vfx_09_kaleidoscope_end_Sheet.png"), "frames": 24, "fps": 24, "size": 96, "pivotX": 48, "pivotY": 66, "impactTriggerFrame": 6},
}

SKILLS = [
    dict(
        slug="01_glass_shard", key="1-1", ko="유리 파편", en="Glass Shard",
        fps=12.0, hit_frame=2, vfx_id="vfx_01_glass_shard", vfx_mode="projectile",
        rows=1, cols=6, recover_idx=5,
        phases=["F0 Draw", "F1 Aim", "F2 Flick!", "F3 Hold", "F4 Ease", "F5 Recover"],
        lunge_x=[0, -1, 1, 1, 0, 0], jump_y=[0, 0, 0, 0, 0, 0],
        fr_key="s1_fr", br_key="s1_br",
    ),
    dict(
        slug="05_prism_beam", key="1-2", ko="프리즘 수정창", en="Prism Spear",
        fps=12.0, hit_frame=2, vfx_id="vfx_02_prism_beam", vfx_mode="projectile",
        rows=1, cols=6, recover_idx=5,
        phases=["F0 Draw", "F1 Align", "F2 Spear Launch!", "F3 Recoil", "F4 Ease", "F5 Recover"],
        lunge_x=[0, -1, 2, 2, 0, 0], jump_y=[0, 0, 0, 0, 0, 0],
        fr_key="s5_fr", br_key="s5_br",
    ),
    dict(
        slug="02_phantom_scythe", key="2-1", ko="환영 대낫", en="Phantom Scythe",
        fps=12.0, hit_frame=3, vfx_id="vfx_03_phantom_scythe_x", vfx_mode="target_hitbox",
        rows=2, cols=4, recover_idx=7,
        phases=["F0 Summon", "F1 Backswing", "F2 Apex", "F3 Reap Cleave!", "F4 Follow", "F5 Rebound", "F6 Dismiss", "F7 Recover"],
        lunge_x=[0, -1, 0, 3, 2, 1, 0, 0], jump_y=[0, 0, 0, 0, 0, 0, 0, 0],
        fr_key="s2_fr", br_key="s2_br",
    ),
    dict(
        slug="03_crystal_break", key="2-2", ko="결정 파쇄", en="Crystal Break",
        fps=12.0, hit_frame=2, vfx_id="vfx_04_crystal_shatter", vfx_mode="ranged_summon",
        rows=1, cols=6, recover_idx=5,
        phases=["F0 Gather", "F1 Rise", "F2 Snap!", "F3 Poise", "F4 Settle", "F5 Recover"],
        lunge_x=[0, 0, 1, 1, 0, 0], jump_y=[0, 0, 0, 0, 0, 0],
        fr_key="s3_fr", br_key="s3_br",
    ),
    dict(
        slug="04_mirror_wall", key="3-1", ko="반사의 거울벽", en="Mirror Wall",
        fps=12.0, hit_frame=2, vfx_id="vfx_05_mirror_counter", vfx_mode="self_feet",
        rows=1, cols=6, recover_idx=5,
        phases=["F0 Guard", "F1 Brace", "F2 Cube Wall!", "F3 Hold", "F4 Release", "F5 Recover"],
        lunge_x=[0, 0, 0, 0, 0, 0], jump_y=[0, 0, 0, 0, 0, 0],
        fr_key="s4_fr", br_key="s4_br",
    ),
    dict(
        slug="06_mirror_shield", key="3-2", ko="반사 보호막", en="Mirror Shield",
        fps=12.0, hit_frame=2, vfx_id="vfx_06_mirror_shield", vfx_mode="self_feet",
        rows=1, cols=6, recover_idx=5,
        phases=["F0 Gather", "F1 Pray", "F2 Project Shield!", "F3 Hold Ward", "F4 Lower", "F5 Recover"],
        lunge_x=[0, 0, 0, 0, 0, 0], jump_y=[0, 0, -2, -2, 0, 0],
        fr_key="s6_fr", br_key="s6_br",
    ),
    dict(
        slug="07_reaper_behead", key="4-1", ko="사신 투영", en="Reaper Projection",
        fps=12.0, hit_frame=2, vfx_id="vfx_07_reaper_behead", vfx_mode="target_hitbox",
        rows=1, cols=6, recover_idx=5,
        phases=["F0 Manifest", "F1 Overhead", "F2 Reaper Cleave!", "F3 Follow", "F4 Dismiss", "F5 Recover"],
        lunge_x=[0, -1, 4, 3, 0, 0], jump_y=[0, 0, 0, 0, 0, 0],
        fr_key="s7_fr", br_key="s7_br",
    ),
    dict(
        slug="08_kaleidoscope_end", key="4-2", ko="만화경 종막", en="Kaleidoscope End",
        fps=12.0, hit_frame=4, vfx_id="vfx_09_kaleidoscope_end", vfx_mode="ranged_summon",
        air_frames=[1, 2, 3],
        rows=2, cols=4, recover_idx=7,
        phases=["F0 Gather", "F1 Ascend", "F2 Prism Apex!", "F3 Charge", "F4 Cataclysm!", "F5 Release", "F6 Settle", "F7 Recover"],
        lunge_x=[0, 0, 0, 0, 4, 3, 1, 0], jump_y=[0, -4, -7, -8, 0, 0, 0, 0],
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


def apply_trails_12(arr, slug, fi, is_back):
    under = np.zeros_like(arr)
    over = np.zeros_like(arr)
    rx, ry = measure_right_tip(arr)
    tx, ty = measure_top_tip(arr)

    if slug == "01_glass_shard":
        if fi == 2:
            pe.draw_sg_arc(over, rx + 1, ry, 5, 11, -180, 180, thick=2.0, primary="pri", add_rim=True, theme=THEME_12)
            pe.draw_star_glint(over, rx + 2, ry, radius=3, theme=THEME_12)
        elif fi == 3:
            pe.draw_sg_arc(over, rx + 3, ry, 6, 12, -180, 180, thick=1.3, primary="sec", add_rim=False, fade=True, theme=THEME_12)

    elif slug == "05_prism_beam":
        if fi == 1:
            pe.draw_star_glint(over, min(90, rx), ry, radius=3, theme=THEME_12)
        elif fi == 2:
            # Twin-ring focused prismatic spear beam firing cleanly from aligned golden rings!
            pe.draw_sg_arc(over, min(86, rx + 1), ry, 5, 13, -180, 180, thick=2.2, primary="sec", add_rim=True, theme=THEME_12)
            pe.draw_sg_line(over, min(84, rx + 1), ry, min(93, rx + 19), ry, half_w=2.2, primary="pri", add_rim=True, theme=THEME_12)
            pe.draw_star_glint(over, min(91, rx + 2), ry, radius=3, theme=THEME_12)
        elif fi == 3:
            pe.draw_sg_arc(over, min(88, rx + 3), ry, 6, 14, -180, 180, thick=1.4, primary="pri", add_rim=False, fade=True, theme=THEME_12)

    elif slug == "02_phantom_scythe":
        if fi == 2:
            pe.draw_star_glint(over, min(90, tx + 4), max(10, ty + 2), radius=3, theme=THEME_12)
        elif fi == 3:
            cx, cy = 50, 55
            rad_x = max(20, min(32, (rx - cx) + 5))
            pe.draw_sg_arc(over, cx, cy, rad_x, 22, -98, 46, thick=4.0, primary="pri", add_rim=True, theme=THEME_12)
            pe.draw_star_glint(over, min(91, rx + 1), min(86, ry), radius=3, theme=THEME_12)
        elif fi == 4:
            cx, cy = 50, 58
            rad_x = max(18, min(30, (rx - cx) + 4))
            pe.draw_sg_arc(over, cx, cy, rad_x, 18, -32, 82, thick=2.4, primary="sec", add_rim=False, fade=True, theme=THEME_12)
            pe.draw_star_glint(over, min(91, rx), min(88, ry), radius=2, theme=THEME_12)

    elif slug == "03_crystal_break":
        if fi == 2:
            pe.draw_sg_arc(over, rx + 1, ry, 6, 14, -180, 180, thick=2.2, primary="sec", add_rim=True, theme=THEME_12)
            pe.draw_star_glint(over, rx + 2, ry - 5, radius=3, theme=THEME_12)
            pe.draw_star_glint(over, rx + 2, ry + 5, radius=2, theme=THEME_12)
        elif fi == 3:
            pe.draw_sg_arc(over, rx + 3, ry, 7, 15, -180, 180, thick=1.4, primary="pri", add_rim=False, fade=True, theme=THEME_12)

    elif slug == "04_mirror_wall":
        if fi == 2:
            pe.draw_sg_arc(under, 48, 76, 20, 5, -180, 180, thick=2.2, primary="sec", add_rim=True, theme=THEME_12)
            pe.draw_star_glint(over, 28, 54, radius=3, theme=THEME_12)
            pe.draw_star_glint(over, 68, 54, radius=3, theme=THEME_12)
        elif fi == 3:
            pe.draw_sg_arc(under, 48, 76, 22, 6, -180, 180, thick=1.4, primary="pri", add_rim=False, fade=True, theme=THEME_12)

    elif slug == "06_mirror_shield":
        if fi == 1:
            pe.draw_star_glint(over, 48, 58, radius=2, theme=THEME_12)
        elif fi == 2:
            # Golden prism projection floor ring + twin radiant prism ward glints flanking lifted hands!
            pe.draw_sg_arc(under, 48, 76, 21, 5, -180, 180, thick=2.4, primary="sec", add_rim=True, theme=THEME_12)
            pe.draw_sg_arc(over, 48, 54, 24, 18, -180, 180, thick=1.8, primary="pri", add_rim=True, theme=THEME_12)
            pe.draw_star_glint(over, 25, 50, radius=3, theme=THEME_12)
            pe.draw_star_glint(over, 71, 50, radius=3, theme=THEME_12)
        elif fi == 3:
            pe.draw_sg_arc(under, 48, 76, 24, 6, -180, 180, thick=1.5, primary="pri", add_rim=False, fade=True, theme=THEME_12)
            pe.draw_sg_arc(over, 48, 54, 27, 20, -180, 180, thick=1.3, primary="sec", add_rim=False, fade=True, theme=THEME_12)

    elif slug == "07_reaper_behead":
        if fi == 1:
            pe.draw_star_glint(over, max(18, tx - 4), max(10, ty + 2), radius=3, theme=THEME_12)
        elif fi == 2:
            # Giant sweeping cyan-gold reaper scythe execution crescent + ground shock!
            cx, cy = 50, 56
            rad_x = max(22, min(33, (rx - cx) + 4))
            pe.draw_sg_arc(under, 50, 76, 21, 5, -180, 180, thick=2.2, primary="sec", add_rim=True, theme=THEME_12)
            pe.draw_sg_arc(over, cx, cy, rad_x, 22, -106, 48, thick=4.0, primary="pri", add_rim=True, theme=THEME_12)
            pe.draw_star_glint(over, min(91, rx), min(86, ry), radius=4, theme=THEME_12)
        elif fi == 3:
            cx, cy = 50, 59
            rad_x = max(20, min(31, (rx - cx) + 3))
            pe.draw_sg_arc(over, cx, cy, rad_x, 18, -30, 82, thick=2.2, primary="sec", add_rim=False, fade=True, theme=THEME_12)
            pe.draw_star_glint(over, min(91, rx), min(88, ry), radius=2, theme=THEME_12)

    elif slug == "08_kaleidoscope_end":
        if fi == 1:
            pe.draw_sg_arc(under, 48, 76, 17, 4, -180, 180, thick=1.8, primary="pri", add_rim=True, theme=THEME_12)
        elif fi in (2, 3):
            # Majestic levitating twin kaleidoscope prism rings + golden resonance stars!
            pe.draw_sg_arc(under, 48, 75, 21, 5, -180, 180, thick=2.2, primary="sec", add_rim=True, theme=THEME_12)
            pe.draw_sg_arc(under, 48, 46, 25, 19, -180, 180, thick=2.0, primary="pri", add_rim=True, theme=THEME_12)
            pe.draw_star_glint(over, 24, 42, radius=3, theme=THEME_12)
            pe.draw_star_glint(over, 72, 42, radius=3, theme=THEME_12)
        elif fi == 4:
            # Grand Kaleidoscope Cataclysm burst: refraction shockwave + twin prismatic arcs!
            pe.draw_sg_arc(under, 52, 76, 25, 6, -180, 180, thick=2.6, primary="sec", add_rim=True, theme=THEME_12)
            pe.draw_sg_arc(over, 52, 55, 26, 21, -108, 48, thick=3.8, primary="pri", add_rim=True, theme=THEME_12)
            pe.draw_sg_arc(over, 52, 58, 23, 18, -24, 112, thick=2.8, primary="sec", add_rim=True, theme=THEME_12)
            pe.draw_star_glint(over, min(91, rx + 2), ry, radius=4, theme=THEME_12)
        elif fi == 5:
            pe.draw_sg_arc(under, 52, 76, 28, 7, -180, 180, thick=1.5, primary="pri", add_rim=False, fade=True, theme=THEME_12)
            pe.draw_sg_arc(over, 52, 56, 27, 20, -64, 54, thick=1.8, primary="sec", add_rim=False, fade=True, theme=THEME_12)

    return pe.composite_layers(under, arr, over)


COL_LAV_LT  = np.array([248, 246, 254, 255], dtype=np.uint8)
COL_LAV_MID = np.array([232, 228, 248, 255], dtype=np.uint8)
COL_LAV_SH  = np.array([204, 196, 232, 255], dtype=np.uint8)
COL_LAV_DK  = np.array([162, 152, 198, 255], dtype=np.uint8)


def find_causality_fr_face_anchor(arr):
    """
    Locate 12_causality_mage's FR face anchor (ey, lx, rx) using her floating golden halo
    + exact raw violet eye / face-skin cluster strictly beneath the halo.
      - Immune to floating back-left hair (fixes S8 F3!)
      - Immune to warm-cream chest dress below ey+3 (fixes Run/S6/S7!)
      - Anchors to the frame's ACTUAL raw eye row ey (eliminates 2px forehead jitter!)
    """
    H, W = arr.shape[:2]
    a = arr[:, :, 3] >= 128
    if not a.any():
        return None
    ys_all = np.where(a)[0]
    foot_y = int(ys_all.max())
    rgb = arr[:, :, :3].astype(np.int32)

    # 1. Locate floating golden halo in upper band [foot_y - 42 .. foot_y - 28]
    y_h0 = max(0, foot_y - 42)
    y_h1 = max(1, foot_y - 28)
    is_gold = a & (
        ((rgb[:, :, 0] == 152) & (rgb[:, :, 1] == 106) & (rgb[:, :, 2] == 44)) |
        ((rgb[:, :, 0] == 208) & (rgb[:, :, 1] == 156) & (rgb[:, :, 2] == 62)) |
        ((rgb[:, :, 0] == 244) & (rgb[:, :, 1] == 202) & (rgb[:, :, 2] == 96)) |
        ((rgb[:, :, 0] == 254) & (rgb[:, :, 1] == 232) & (rgb[:, :, 2] == 154))
    )
    halo_mask = is_gold.copy()
    halo_mask[:y_h0, :] = False
    halo_mask[min(H, y_h1):, :] = False
    # Exclude scythe gold trim directly adjacent to cyan crystal blade (e.g. S7 F0) without clipping the halo!
    is_cyan_h = a & (
        ((rgb[:, :, 0] == 112) & (rgb[:, :, 1] == 204) & (rgb[:, :, 2] == 248)) |
        ((rgb[:, :, 0] == 178) & (rgb[:, :, 1] == 232) & (rgb[:, :, 2] == 254))
    )
    if is_cyan_h.any():
        cy_dil = is_cyan_h.copy()
        for _ in range(2):
            nxt = cy_dil.copy()
            nxt[1:, :] |= cy_dil[:-1, :]; nxt[:-1, :] |= cy_dil[1:, :]
            nxt[:, 1:] |= cy_dil[:, :-1]; nxt[:, :-1] |= cy_dil[:, 1:]
            cy_dil = nxt
        halo_mask &= ~cy_dil

    # Pick widest golden component in halo band (wide oval halo beats any narrow scythe gold trim)
    vis = np.zeros_like(halo_mask)
    best_halo = []
    best_span = 0
    for y in range(y_h0, min(H, y_h1)):
        for x in range(W):
            if halo_mask[y, x] and not vis[y, x]:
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
                            if y_h0 <= ny < min(H, y_h1) and 0 <= nx < W and halo_mask[ny, nx] and not vis[ny, nx]:
                                vis[ny, nx] = True
                                q.append((ny, nx))
                xs_p = [p[1] for p in pts]
                span = (max(xs_p) - min(xs_p) + 1) if xs_p else 0
                if span > best_span or (span == best_span and len(pts) > len(best_halo)):
                    best_span = span
                    best_halo = pts

    if best_halo and best_span >= 8:
        halo_top = min(p[0] for p in best_halo)
        halo_x0 = min(p[1] for p in best_halo)
        halo_x1 = max(p[1] for p in best_halo)
        halo_cx = 0.5 * (halo_x0 + halo_x1)
    else:
        halo_top = max(0, foot_y - 38)
        halo_cx = float(W // 2 - 2)

    # 2. Search for exact raw violet eyes strictly inside head eye-band [halo_top+10 .. halo_top+17]
    # across the full upper-body x span (so scythe tilt on the halo never clips the right eye, e.g. S2 F1!).
    is_eye = a & (
        ((rgb[:, :, 0] == 68) & (rgb[:, :, 1] == 52) & (rgb[:, :, 2] == 176)) |
        ((rgb[:, :, 0] == 128) & (rgb[:, :, 1] == 110) & (rgb[:, :, 2] == 248))
    )
    is_skin = a & (
        ((rgb[:, :, 0] == 248) & (rgb[:, :, 1] == 222) & (rgb[:, :, 2] == 198)) |
        ((rgb[:, :, 0] == 224) & (rgb[:, :, 1] == 184) & (rgb[:, :, 2] == 158)) |
        ((rgb[:, :, 0] == 240) & (rgb[:, :, 1] == 174) & (rgb[:, :, 2] == 162))
    )

    y_e0 = max(0, halo_top + 10)
    y_e1 = min(H, halo_top + 17)
    x_body_lo = max(0, W // 2 - 10)
    x_body_hi = min(W, W // 2 + 14)

    sub_ey, sub_ex = np.where(is_eye[y_e0:y_e1, x_body_lo:x_body_hi])
    if len(sub_ey) >= 1:
        ey = y_e0 + int(sub_ey.min())
        ey = max(halo_top + 11, min(halo_top + 15, ey))
    else:
        ey = halo_top + 13

    # Trust actual both-eye midpoint directly whenever both eyes are visible (zero halo-tilt drift!)
    if len(sub_ex) >= 2 and 3 <= (int(sub_ex.max()) - int(sub_ex.min())) <= 6:
        cx = x_body_lo + 0.5 * (int(sub_ex.min()) + int(sub_ex.max()))
        lx = int(round(cx - 2.5))
    else:
        x_lo = max(0, int(round(halo_cx - 1)))
        x_hi_skin = min(W, int(round(halo_cx + 8)))
        sub_fy, sub_fx = np.where((is_skin | is_eye)[max(0, ey):min(H, ey + 4), x_lo:x_hi_skin])
        if len(sub_fx) >= 5:
            cx = x_lo + float(np.median(sub_fx))
            lx = int(round(cx - 2.5))
            lx = max(int(round(halo_cx - 1)), min(int(round(halo_cx + 2)), lx))
        else:
            lx = int(round(halo_cx))
    rx = lx + 4
    return ey, lx, rx


def clean_halo_and_ring_white(arr):
    """
    Universally punch out trapped white/cream JPEG background pixels inside:
      1) Her floating tilted golden halo (원반) at the top of the sprite (FR & BR!)
      2) Her two small floating golden magic rings near her hands (FR & BR!)
    Safe for white dress & lavender hair because it strictly requires golden-ring boundary dominance!
    """
    out = arr.copy()
    H, W = out.shape[:2]
    a = out[:, :, 3] >= 128
    if not a.any():
        return out
    ys_all = np.where(a)[0]
    top_y = int(ys_all.min())
    rgb = out[:, :, :3].astype(np.int32)

    is_gold = a & (
        ((rgb[:, :, 0] == 152) & (rgb[:, :, 1] == 106) & (rgb[:, :, 2] == 44)) |
        ((rgb[:, :, 0] == 208) & (rgb[:, :, 1] == 156) & (rgb[:, :, 2] == 62)) |
        ((rgb[:, :, 0] == 244) & (rgb[:, :, 1] == 202) & (rgb[:, :, 2] == 96)) |
        ((rgb[:, :, 0] == 254) & (rgb[:, :, 1] == 232) & (rgb[:, :, 2] == 154))
    )
    is_outline = a & (
        ((rgb[:, :, 0] == 33) & (rgb[:, :, 1] == 27) & (rgb[:, :, 2] == 43)) |
        ((rgb[:, :, 0] == 56) & (rgb[:, :, 1] == 46) & (rgb[:, :, 2] == 62))
    )
    # Candidate trapped background tones (pure white, warm cream, pale ivory, faint lavender bleed)
    is_cand = a & (
        ((rgb[:, :, 0] == 252) & (rgb[:, :, 1] == 250) & (rgb[:, :, 2] == 246)) |
        ((rgb[:, :, 0] == 248) & (rgb[:, :, 1] == 246) & (rgb[:, :, 2] == 240)) |
        ((rgb[:, :, 0] == 248) & (rgb[:, :, 1] == 246) & (rgb[:, :, 2] == 254)) |
        ((rgb[:, :, 0] == 248) & (rgb[:, :, 1] == 222) & (rgb[:, :, 2] == 198)) |
        ((rgb[:, :, 0] == 232) & (rgb[:, :, 1] == 228) & (rgb[:, :, 2] == 248))
    )

    vis = np.zeros_like(is_cand)
    for y in range(H):
        for x in range(W):
            if not is_cand[y, x] or vis[y, x]:
                continue
            q = deque([(y, x)])
            vis[y, x] = True
            pts = []
            bdr = set()
            touches_ext = False
            while q:
                cy, cx = q.popleft()
                pts.append((cy, cx))
                for dy, dx in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                    ny, nx = cy + dy, cx + dx
                    if not (0 <= ny < H and 0 <= nx < W) or not a[ny, nx]:
                        touches_ext = True
                    elif is_cand[ny, nx] and not vis[ny, nx]:
                        vis[ny, nx] = True
                        q.append((ny, nx))
                    elif not is_cand[ny, nx]:
                        bdr.add((ny, nx))
            if not bdr:
                continue
            gold_cnt = sum(1 for by, bx in bdr if is_gold[by, bx])
            g_or_o = sum(1 for by, bx in bdr if (is_gold[by, bx] or is_outline[by, bx]))
            gold_frac = gold_cnt / float(len(bdr))
            go_frac = g_or_o / float(len(bdr))
            min_py = min(p[0] for p in pts)
            max_py = max(p[0] for p in pts)

            # Case 1: Trapped white/cream pocket inside the floating golden halo (원반) at top of sprite!
            in_halo_zone = (min_py <= top_y + 4) and (max_py <= top_y + 9) and (len(pts) <= 45)
            # Case 2: Trapped tiny white/cream hole inside a floating golden magic ring!
            in_small_ring = (not touches_ext) and (len(pts) <= 10) and (gold_frac >= 0.45) and (go_frac >= 0.72)

            if (in_halo_zone and gold_frac >= 0.42 and go_frac >= 0.62) or in_small_ring:
                for py, px in pts:
                    out[py, px] = (0, 0, 0, 0)

    # Extra direct check: any single/small pale-cream/white pixel strictly INSIDE top 6 rows of halo
    # that has gold directly above AND gold/outline below within 4px (catches halo pockets touching hair crown!)
    a2 = out[:, :, 3] >= 128
    rgb2 = out[:, :, :3].astype(np.int32)
    is_gold2 = a2 & (
        ((rgb2[:, :, 0] == 152) & (rgb2[:, :, 1] == 106) & (rgb2[:, :, 2] == 44)) |
        ((rgb2[:, :, 0] == 208) & (rgb2[:, :, 1] == 156) & (rgb2[:, :, 2] == 62)) |
        ((rgb2[:, :, 0] == 244) & (rgb2[:, :, 1] == 202) & (rgb2[:, :, 2] == 96)) |
        ((rgb2[:, :, 0] == 254) & (rgb2[:, :, 1] == 232) & (rgb2[:, :, 2] == 154))
    )
    for py in range(top_y + 1, min(H, top_y + 7)):
        for px in range(W):
            if not a2[py, px]:
                continue
            r_, g_, b_ = int(rgb2[py, px, 0]), int(rgb2[py, px, 1]), int(rgb2[py, px, 2])
            if (r_, g_, b_) in ((252, 250, 246), (248, 246, 240), (248, 222, 198)):
                has_gold_above = any(is_gold2[yy, px] for yy in range(max(0, top_y), py))
                has_gold_or_out_below = any(
                    (is_gold2[yy, px] or (a2[yy, px] and int(rgb2[yy, px, 0]) <= 60))
                    for yy in range(py + 1, min(H, py + 5))
                )
                if has_gold_above and has_gold_or_out_below:
                    out[py, px] = (0, 0, 0, 0)

    return out


def style_causality_face_healer(arr):
    """
    Sculpt 12_causality_mage's canonical FR head to match 04_chronomancer & her official concept art:
      - Wispy, shaded pale-lavender forehead bangs (soft depth, NOT a flat white brick!)
      - Official FACE_STYLE_HEALER curved winged lashes + 5번 violet-blue eyes + symmetrical blush
      - Smooth tapering pale-lavender side-hair & delicate 5px rounded chin (NO heavy 5px black chin bar!)
    """
    out = arr.copy()
    anc = find_causality_fr_face_anchor(out)
    if anc is None:
        return out
    ey, lx, rx = anc  # base_fr: ey=34, lx=30, rx=34

    # Sculpt natural wispy parted pale-lavender bangs on ey-3 & ey-2 (matching 04_chronomancer depth!)
    pe.put_px(out, lx - 1, ey - 3, COL_LAV_MID)
    pe.put_px(out, lx,     ey - 3, COL_LAV_LT)
    pe.put_px(out, lx + 1, ey - 3, COL_LAV_SH)
    pe.put_px(out, lx + 2, ey - 3, COL_LAV_LT)
    pe.put_px(out, rx - 1, ey - 3, COL_LAV_LT)
    pe.put_px(out, rx,     ey - 3, COL_LAV_SH)
    pe.put_px(out, rx + 1, ey - 3, COL_LAV_LT)
    pe.put_px(out, rx + 2, ey - 3, COL_LAV_MID)

    pe.put_px(out, lx - 2, ey - 2, COL_LAV_SH)
    pe.put_px(out, lx - 1, ey - 2, COL_LAV_MID)
    pe.put_px(out, lx,     ey - 2, COL_LAV_LT)
    pe.put_px(out, lx + 1, ey - 2, COL_LAV_SH)
    pe.put_px(out, lx + 2, ey - 2, COL_LAV_LT)
    pe.put_px(out, rx - 1, ey - 2, COL_LAV_MID)
    pe.put_px(out, rx,     ey - 2, COL_LAV_SH)
    pe.put_px(out, rx + 1, ey - 2, COL_LAV_LT)
    pe.put_px(out, rx + 2, ey - 2, COL_LAV_MID)
    pe.put_px(out, rx + 3, ey - 2, COL_LAV_SH)

    # Soft lavender bangs wisps between eyes on ey-1
    pe.put_px(out, lx + 2, ey - 1, COL_LAV_MID)
    pe.put_px(out, rx - 1, ey - 1, COL_LAV_SH)

    # Stamp official Healer soft curved winged-lash expression preset!
    pe.stamp_face_style_preset(
        out, ey, lx, rx,
        CHAR_CFG["eye_top"], CHAR_CFG["eye_bot"],
        COL_LAV_MID, COL_LAV_SH,
        style=pe.FACE_STYLE_HEALER,
    )

    # Soft pale-lavender side-hair gently framing cheeks & tapering smoothly to chin (exact 04_chronomancer curve!)
    pe.put_px(out, lx - 2, ey - 1, COL_LAV_SH)
    pe.put_px(out, lx - 2, ey,     COL_LAV_MID)
    pe.put_px(out, lx - 2, ey + 1, COL_LAV_MID)
    pe.put_px(out, lx - 2, ey + 2, COL_LAV_SH)
    pe.put_px(out, lx - 1, ey + 3, COL_LAV_MID)

    pe.put_px(out, rx + 3, ey - 1, COL_LAV_LT)
    pe.put_px(out, rx + 4, ey - 1, pe.COL_OUTLINE)
    pe.put_px(out, rx + 3, ey,     COL_LAV_MID)
    pe.put_px(out, rx + 4, ey,     pe.COL_OUTLINE)
    pe.put_px(out, rx + 3, ey + 1, COL_LAV_SH)
    pe.put_px(out, rx + 4, ey + 1, pe.COL_OUTLINE)
    pe.put_px(out, rx + 2, ey + 2, COL_LAV_SH)
    pe.put_px(out, rx + 3, ey + 2, COL_LAV_MID)
    pe.put_px(out, rx + 4, ey + 2, pe.COL_OUTLINE)
    pe.put_px(out, rx + 1, ey + 3, COL_LAV_SH)
    pe.put_px(out, rx + 2, ey + 3, COL_LAV_MID)
    pe.put_px(out, rx + 3, ey + 3, pe.COL_OUTLINE)

    return out


def extract_canonical_causality_face(arr):
    """
    Extract COMPLETE rigid FR head patch (lavender hair crown + wispy bangs + Healer curved eyes +
    blush + 5px rounded chin + tapering right side-hair) stopping cleanly at dy_max=3 (ey+3)
    so each frame's natural slim neck & gold collar sit gently underneath (NO solid 5px black chin bar!).
    """
    anc = find_causality_fr_face_anchor(arr)
    assert anc is not None, "Could not locate canonical Causality Mage face"
    ey, lx, rx = anc
    H, W = arr.shape[:2]

    dy_min, dy_max = -8, 3
    dx_min, dx_max = -3, 8
    ph = dy_max - dy_min + 1
    pw = dx_max - dx_min + 1
    patch = np.zeros((ph, pw, 4), dtype=np.uint8)

    for dy in range(dy_min, dy_max + 1):
        sy = ey + dy
        if not (0 <= sy < H):
            continue
        for dx in range(dx_min, dx_max + 1):
            sx = lx + dx
            if not (0 <= sx < W) or arr[sy, sx, 3] < 128:
                continue
            r_, g_, b_ = int(arr[sy, sx, 0]), int(arr[sy, sx, 1]), int(arr[sy, sx, 2])
            if dy <= -5 and (r_, g_, b_) in ((152, 106, 44), (208, 156, 62), (244, 202, 96), (254, 232, 154)):
                continue
            if dy <= -7 and (dx <= -2 or dx >= 6):
                continue
            if dy == 3 and dx >= 8:
                continue
            patch[dy - dy_min, dx - dx_min] = arr[sy, sx]

    return patch, dy_min, dx_min


def apply_canonical_causality_face(arr, canon_patch, dy_min, dx_min, preserve_scythe=False):
    """
    Stamp complete rigid Healer-style FR head+face onto every 12_causality_mage FR frame.
    Clears stray old hair pixels protruding past the right hair outline (eliminating double-outline seams!)
    while preserving floating golden halo, floating golden rings, dynamic back-left hair, and cyan scythe!
    """
    out = arr.copy()
    anc = find_causality_fr_face_anchor(out)
    if anc is None:
        return out
    ey, lx, rx = anc
    H, W = out.shape[:2]
    ph, pw = canon_patch.shape[:2]

    rgb = out[:, :, :3].astype(np.int32)
    a = out[:, :, 3] >= 128
    is_gold = a & (
        ((rgb[:, :, 0] == 152) & (rgb[:, :, 1] == 106) & (rgb[:, :, 2] == 44)) |
        ((rgb[:, :, 0] == 208) & (rgb[:, :, 1] == 156) & (rgb[:, :, 2] == 62)) |
        ((rgb[:, :, 0] == 244) & (rgb[:, :, 1] == 202) & (rgb[:, :, 2] == 96)) |
        ((rgb[:, :, 0] == 254) & (rgb[:, :, 1] == 232) & (rgb[:, :, 2] == 154))
    )
    # Save golden halo pixels strictly above forehead (y <= ey - 5) AND any floating golden ring on far right (x >= lx + 8)
    saved_gold = np.zeros_like(out)
    halo_cut = max(0, ey - 5)
    saved_gold[:halo_cut, :][is_gold[:halo_cut, :]] = out[:halo_cut, :][is_gold[:halo_cut, :]]
    ring_x = min(W, lx + 8)
    saved_gold[:, ring_x:][is_gold[:, ring_x:]] = out[:, ring_x:][is_gold[:, ring_x:]]

    # Optionally save foreground cyan crystal scythe blade/shaft crossing in front of head
    saved_fg = None
    if preserve_scythe:
        is_cyan = a & (
            ((rgb[:, :, 0] == 112) & (rgb[:, :, 1] == 204) & (rgb[:, :, 2] == 248)) |
            ((rgb[:, :, 0] == 178) & (rgb[:, :, 1] == 232) & (rgb[:, :, 2] == 254))
        )
        if is_cyan.any():
            fg_mask = is_cyan.copy()
            for dy in (-1, 0, 1):
                for dx in (-1, 0, 1):
                    if dy == 0 and dx == 0:
                        continue
                    shifted = np.zeros_like(is_cyan)
                    sy0, sy1 = max(0, -dy), min(H, H - dy)
                    sx0, sx1 = max(0, -dx), min(W, W - dx)
                    dy0, dy1 = max(0, dy), min(H, H + dy)
                    dx0, dx1 = max(0, dx), min(W, W + dx)
                    shifted[dy0:dy1, dx0:dx1] = is_cyan[sy0:sy1, sx0:sx1]
                    fg_mask |= (shifted & a)
            saved_fg = np.zeros_like(out)
            saved_fg[fg_mask] = out[fg_mask]

    # Clear old head silhouette pixels inside dx in [-2 .. +10], dy in [-8 .. +3] so NO stray old hair
    # sticks out to the right of the canonical 1px #211b2b hair outline (fixes S5 F0 double-outline seam!)
    for dy in range(-8, 4):
        ty = ey + dy
        if not (0 <= ty < H):
            continue
        for dx in range(-2, 11):
            tx = lx + dx
            if not (0 <= tx < W):
                continue
            # Don't erase raised gloves/sleeves or floating rings at dy >= 1, dx >= 9
            if dy >= 1 and dx >= 9:
                continue
            if not is_gold[ty, tx]:
                out[ty, tx] = (0, 0, 0, 0)

    oy = ey + dy_min
    ox = lx + dx_min
    for py in range(ph):
        ty = oy + py
        if not (0 <= ty < H):
            continue
        for px in range(pw):
            tx = ox + px
            if 0 <= tx < W and canon_patch[py, px, 3] >= 128:
                out[ty, tx] = canon_patch[py, px]

    m_gold = saved_gold[:, :, 3] >= 128
    out[m_gold] = saved_gold[m_gold]

    if saved_fg is not None:
        m = saved_fg[:, :, 3] >= 128
        out[m] = saved_fg[m]

    return out


def shift_rgba(arr, dx, dy):
    if dx == 0 and dy == 0:
        return arr.copy()
    H, W = arr.shape[:2]
    out = np.zeros_like(arr)
    sx0, sx1 = max(0, -dx), min(W, W - dx)
    sy0, sy1 = max(0, -dy), min(H, H - dy)
    dx0, dx1 = max(0, dx), min(W, W + dx)
    dy0, dy1 = max(0, dy), min(H, H + dy)
    if sx1 > sx0 and sy1 > sy0:
        out[dy0:dy1, dx0:dx1] = arr[sy0:sy1, sx0:sx1]
    return out


def extract_s5_fr_clean(path, sk, target_h=39.0):
    """
    Clean explicit 6-column slice extractor for s5_fr (where F2 & F3 touch by 1px and F5's
    floating golden ring sits detached on the right, which confused generic CC slicing).
    Uses exact valley cuts [0, 214, 439, 675, 910, 1120, W] + pe.extract_ordered_components(..., 1, 1)
    so golden halo & floating ring interior holes are punched out identically to all other skills!
    """
    im = Image.open(path).convert("RGB")
    rgb = np.array(im)
    cuts = [0, 214, 439, 675, 910, 1120, rgb.shape[1]]
    cells = []
    for i in range(6):
        gx0, gx1 = cuts[i], cuts[i + 1]
        sub_rgb, sub_mask, _ = pe.extract_ordered_components(rgb[:, gx0:gx1].copy(), 1, 1)[0]
        cells.append((sub_rgb, sub_mask))

    # Measure native pixel step from recover frame (F5) height = target_h
    rec_h = cells[sk["recover_idx"]][1].shape[0]
    step = float(rec_h) / float(target_h)

    frames = []
    for fi, (sub_rgb, sub_mask) in enumerate(cells):
        sp = pe.resample_native_block_grid(sub_rgb, sub_mask, step, PAL_12)
        # Clear any trapped warm-white JPEG fill strictly inside the floating golden halo (top 7 rows of sprite)
        if fi == 2:
            sh, sw = sp.shape[:2]
            for py in range(min(8, sh)):
                for px in range(sw):
                    if sp[py, px, 3] >= 128:
                        r_, g_, b_ = int(sp[py, px, 0]), int(sp[py, px, 1]), int(sp[py, px, 2])
                        if (r_, g_, b_) in ((248, 246, 240), (252, 250, 246), (248, 246, 254), (248, 222, 198), (232, 228, 248)):
                            # Only erase if surrounded above/below by halo (not connected to hair below py>=6)
                            if py <= 5:
                                sp[py, px] = (0, 0, 0, 0)
        # Anchor horizontally by center of feet/lower-body mass, vertically to ground y=76
        canvas = np.zeros((96, 96, 4), dtype=np.uint8)
        a = sp[:, :, 3] >= 128
        ys, xs = np.where(a)
        if len(ys) > 0:
            foot_y = int(ys.max())
            low_xs = xs[ys >= foot_y - 6]
            cx = int(round(float(np.median(low_xs)))) if len(low_xs) else int(round(float(xs.mean())))
            ox = 48 + sk["lunge_x"][fi] - cx
            oy = 76 + sk["jump_y"][fi] - foot_y
            sh, sw = sp.shape[:2]
            for py in range(sh):
                ty = oy + py
                if 0 <= ty < 96:
                    for px in range(sw):
                        tx = ox + px
                        if 0 <= tx < 96 and sp[py, px, 3] >= 128:
                            canvas[ty, tx] = sp[py, px]
        frames.append(canvas)
    return frames


def main():
    # 12_causality_mage has a floating golden halo above her crown, so target_h=39.0 locks her
    # eyes, chin, and standing body to the exact same height as Guardian (37px + 2px halo crown)!
    base_fr_raw = clean_halo_and_ring_white(pe.extract_single_standing_base(RAW["base_fr"], PAL_12, CHAR_CFG["eye_top"], CHAR_CFG["eye_bot"], CHAR_CFG["hair_bang"], is_back=True, target_h=39.0))
    canon_fr_src = style_causality_face_healer(base_fr_raw)
    canon_fr, fr_dy_min, fr_dx_min = extract_canonical_causality_face(canon_fr_src)

    base_fr = clean_halo_and_ring_white(apply_canonical_causality_face(base_fr_raw, canon_fr, fr_dy_min, fr_dx_min))
    base_br = clean_halo_and_ring_white(pe.extract_single_standing_base(RAW["base_br"], PAL_12, CHAR_CFG["eye_top"], CHAR_CFG["eye_bot"], CHAR_CFG["hair_bang"], is_back=True, target_h=39.0))

    run_fr_raw = pe.extract_run_strip(RAW["run_fr"], PAL_12, CHAR_CFG["eye_top"], CHAR_CFG["eye_bot"], CHAR_CFG["hair_bang"], is_back=True, target_h=39.0)
    # Smooth Run vertical bob from jarring 4px hop (top_y 20..24) to silky 2px chibi bob (21..23)!
    run_dy = [0, -1, +1, 0, -1, +1]
    run_fr = [
        Image.fromarray(shift_rgba(clean_halo_and_ring_white(apply_canonical_causality_face(clean_halo_and_ring_white(np.array(im)), canon_fr, fr_dy_min, fr_dx_min)), 0, run_dy[fi]), "RGBA")
        for fi, im in enumerate(run_fr_raw)
    ]
    run_br_raw = pe.extract_run_strip(RAW["run_br"], PAL_12, CHAR_CFG["eye_top"], CHAR_CFG["eye_bot"], CHAR_CFG["hair_bang"], is_back=True, target_h=39.0)
    run_br = [Image.fromarray(shift_rgba(clean_halo_and_ring_white(np.array(im)), 0, run_dy[fi]), "RGBA") for fi, im in enumerate(run_br_raw)]

    skills_results = []
    for sk in SKILLS:
        if sk["slug"] == "05_prism_beam":
            fr_raw = extract_s5_fr_clean(RAW[sk["fr_key"]], sk, target_h=39.0)
            # Re-center F2 wide lunge slightly (-3px) so head moves smoothly instead of jumping +5px!
            fr_raw[2] = shift_rgba(fr_raw[2], -3, 0)
        else:
            fr_raw = pe.extract_skill_strip(RAW[sk["fr_key"]], sk["rows"], sk["cols"], sk["recover_idx"], sk["lunge_x"], sk["jump_y"], PAL_12, CHAR_CFG["eye_top"], CHAR_CFG["eye_bot"], CHAR_CFG["hair_bang"], is_back=True, target_h=39.0)
        fr_raw = [clean_halo_and_ring_white(a) for a in fr_raw]
        is_scythe = sk["slug"] in ("02_phantom_scythe", "07_reaper_behead")
        # On 08_kaleidoscope_end F3, both dark-gloved hands are clasped directly in front of her right eye —
        # keep the authentic raised-hands charge frame cleanly intact instead of stamping over her hands!
        fr_b = [
            a if (sk["slug"] == "08_kaleidoscope_end" and fi == 3)
            else clean_halo_and_ring_white(apply_canonical_causality_face(a, canon_fr, fr_dy_min, fr_dx_min, preserve_scythe=is_scythe))
            for fi, a in enumerate(fr_raw)
        ]
        br_raw = pe.extract_skill_strip(RAW[sk["br_key"]], sk["rows"], sk["cols"], sk["recover_idx"], sk["lunge_x"], sk["jump_y"], PAL_12, CHAR_CFG["eye_top"], CHAR_CFG["eye_bot"], CHAR_CFG["hair_bang"], is_back=True, target_h=39.0)
        br_b = [clean_halo_and_ring_white(a) for a in br_raw]
        fr_v = [Image.fromarray(apply_trails_12(a, sk["slug"], fi, False), "RGBA") for fi, a in enumerate(fr_b)]
        br_v = [Image.fromarray(apply_trails_12(a, sk["slug"], fi, True), "RGBA") for fi, a in enumerate(br_b)]
        skills_results.append({
            "skill": sk,
            "fr_body": [Image.fromarray(a, "RGBA") for a in fr_b],
            "br_body": [Image.fromarray(a, "RGBA") for a in br_b],
            "fr_vfx": fr_v,
            "br_vfx": br_v,
        })

    info = pe.save_character_full_package(CHAR_CFG, base_fr, base_br, run_fr, run_br, skills_results, VFX_SPECS)
    print(f"=== 12_causality_mage COMPLETE === Preview: {info['preview']} | HTML: {info['html']} ({info['kb']:.1f} KB)")


if __name__ == "__main__":
    main()
