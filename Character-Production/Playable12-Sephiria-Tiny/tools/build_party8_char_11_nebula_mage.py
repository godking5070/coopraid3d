# -*- coding: utf-8 -*-
"""Build complete 37px Party8 package for 11_nebula_mage (성운술사 · Caster 1 · 8 Skills + Lancer Face Unification)."""
import os
import sys
from collections import deque
import numpy as np
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import party8_engine as pe

PAL_11 = np.array([
    [33, 27, 43], [56, 46, 62],
    [58, 56, 178], [126, 128, 252],
    [42, 38, 86], [68, 60, 128], [104, 92, 168], [148, 132, 206], [192, 174, 232],
    [138, 96, 44], [194, 148, 62], [238, 198, 94], [254, 230, 152],
    [76, 62, 102], [116, 102, 144],
    [224, 184, 158], [248, 222, 198], [240, 174, 162],
    [136, 128, 154], [184, 178, 198], [224, 220, 228], [244, 240, 236], [252, 250, 246],
    [250, 248, 244],
], dtype=np.float32)

# Character-themed 2단계 클린 스테인드글라스 palette (Cosmic Indigo + Star Gold + Nebula Cyan-Violet!)
THEME_11 = {
    "rim":  np.array([33, 27, 43, 255], dtype=np.uint8),
    "core": np.array([255, 253, 244, 255], dtype=np.uint8),
    "pri":  np.array([154, 134, 252, 255], dtype=np.uint8),  # cosmic violet-indigo
    "sec":  np.array([252, 214, 102, 255], dtype=np.uint8),  # starlight gold
    "deep": np.array([76, 68, 188, 255], dtype=np.uint8),    # deep nebula indigo
    "rose": np.array([128, 228, 255, 255], dtype=np.uint8),  # celestial cyan star
}

CHAR_CFG = {
    "slug": "11_nebula_mage",
    "ko": "성운술사",
    "en": "Nebula Mage",
    "role": "캐스터",
    "face_style": pe.FACE_STYLE_LANCER,
    "eye_top": (58, 56, 178, 255),
    "eye_bot": (126, 128, 252, 255),
    "hair_bang": (68, 60, 128, 255),
}

RAW = {
    "base_fr": os.path.join(pe.BRAIN_DIR, "nebula_mage_chibi_fr_sprite_final_1797542745349.jpg"),
    "base_br": os.path.join(pe.BRAIN_DIR, "nebula_mage_br_pixel_37px_1797542741858.jpg"),
    "run_fr":  os.path.join(pe.BRAIN_DIR, "nebula_mage_chibi_run_fr_sheet_v2_1797542857198.jpg"),
    "run_br":  os.path.join(pe.BRAIN_DIR, "nebula_mage_br_run_sheet_6f_v3_1797542871191.jpg"),
    "s1_fr":   os.path.join(pe.BRAIN_DIR, "nebula_mage_stardust_orb_cast_sheet_1797542907508.jpg"),
    "s1_br":   os.path.join(pe.BRAIN_DIR, "nebula_mage_br_cast_6f_1797542922514.jpg"),
    "s2_fr":   os.path.join(pe.BRAIN_DIR, "nebula_mage_stellar_pierce_sheet_1797542958978.jpg"),
    "s2_br":   os.path.join(pe.BRAIN_DIR, "nebula_mage_br_stellar_pierce_sheet_1797542980820.jpg"),
    "s3_fr":   os.path.join(pe.BRAIN_DIR, "nebula_mage_collapse_sheet_v3_1797543061695.jpg"),
    "s3_br":   os.path.join(pe.BRAIN_DIR, "nebula_mage_br_collapse_8frames_1797543049461.jpg"),
    "s4_fr":   os.path.join(pe.BRAIN_DIR, "nebula_mage_gravity_reverse_sheet_1797543092907.jpg"),
    "s5_fr":   os.path.join(pe.BRAIN_DIR, "nebula_mage_skill5_pulsar_burst_sheet_v3_1798360963991.jpg"),
    "s6_fr":   os.path.join(pe.BRAIN_DIR, "nebula_mage_skill6_starlight_ward_sheet_1798360816217.jpg"),
    "s7_fr":   os.path.join(pe.BRAIN_DIR, "nebula_mage_skill7_doomsday_meteor_sheet_v2_1798361032327.jpg"),
}

VFX_DIR = os.path.join(pe.LEGACY_ROOT, "11_nebula_mage", "Skills", "VFX")
VFX_SPECS = {
    "vfx_01_stardust_orb":      {"path": os.path.join(VFX_DIR, "vfx_01_stardust_orb", "vfx_01_stardust_orb_Sheet.png"), "frames": 24, "fps": 24, "size": 96, "pivotX": 48, "pivotY": 48, "projFlyFrames": 8, "impactStart": 8, "speed": 215},
    "vfx_02_pulsar_burst":      {"path": os.path.join(VFX_DIR, "vfx_02_pulsar_burst", "vfx_02_pulsar_burst_Sheet.png"), "frames": 24, "fps": 24, "size": 96, "pivotX": 48, "pivotY": 66},
    "vfx_03_stellar_pierce":    {"path": os.path.join(VFX_DIR, "vfx_03_stellar_pierce", "vfx_03_stellar_pierce_Sheet.png"), "frames": 24, "fps": 24, "size": 96, "pivotX": 48, "pivotY": 48, "projFlyFrames": 8, "impactStart": 8, "speed": 250},
    "vfx_05_nebula_collapse":   {"path": os.path.join(VFX_DIR, "vfx_05_nebula_collapse", "vfx_05_nebula_collapse_Sheet.png"), "frames": 24, "fps": 24, "size": 96, "pivotX": 48, "pivotY": 66, "impactTriggerFrame": 6},
    "vfx_04_gravity_wave":      {"path": os.path.join(VFX_DIR, "vfx_04_gravity_wave", "vfx_04_gravity_wave_Sheet.png"), "frames": 24, "fps": 24, "size": 96, "pivotX": 48, "pivotY": 72},
    "vfx_06_starlight_ward":    {"path": os.path.join(VFX_DIR, "vfx_06_starlight_ward", "vfx_06_starlight_ward_Sheet.png"), "frames": 24, "fps": 24, "size": 96, "pivotX": 48, "pivotY": 72},
    "vfx_07_doom_meteor":       {"path": os.path.join(VFX_DIR, "vfx_07_doom_meteor", "vfx_07_doom_meteor_Sheet.png"), "frames": 24, "fps": 24, "size": 96, "pivotX": 48, "pivotY": 66, "impactTriggerFrame": 6},
    "vfx_09_constellation_end": {"path": os.path.join(VFX_DIR, "vfx_09_constellation_end", "vfx_09_constellation_end_Sheet.png"), "frames": 24, "fps": 24, "size": 96, "pivotX": 48, "pivotY": 66, "impactTriggerFrame": 6},
}

SKILLS = [
    dict(
        slug="01_stardust_orb", key="1-1", ko="별가루", en="Stardust Orb",
        fps=12.0, hit_frame=2, vfx_id="vfx_01_stardust_orb", vfx_mode="projectile",
        rows=1, cols=6, recover_idx=5,
        phases=["F0 Gather", "F1 Channel", "F2 Cast!", "F3 Hold", "F4 Draw", "F5 Recover"],
        lunge_x=[0, 0, 1, 1, 0, 0], jump_y=[0, 0, 0, 0, 0, 0],
        fr_key="s1_fr", br_key="s1_br",
    ),
    dict(
        slug="05_pulsar_burst", key="1-2", ko="맥동성 방출", en="Pulsar Burst",
        fps=12.0, hit_frame=2, vfx_id="vfx_02_pulsar_burst", vfx_mode="ranged_summon",
        rows=1, cols=6, recover_idx=5,
        phases=["F0 Gather", "F1 Wind-Up", "F2 Pulsar Burst!", "F3 Follow", "F4 Ease", "F5 Recover"],
        lunge_x=[0, -1, 2, 2, 0, 0], jump_y=[0, 0, 0, 0, 0, 0],
        fr_key="s5_fr", br_key=None,
    ),
    dict(
        slug="02_stellar_pierce", key="2-1", ko="항성 관통", en="Stellar Pierce",
        fps=12.0, hit_frame=2, vfx_id="vfx_03_stellar_pierce", vfx_mode="projectile",
        rows=1, cols=6, recover_idx=5,
        phases=["F0 Focus", "F1 Charge", "F2 Beam Fire!", "F3 Recoil", "F4 Ease", "F5 Recover"],
        lunge_x=[0, -1, 1, 1, 0, 0], jump_y=[0, 0, 0, 0, 0, 0],
        fr_key="s2_fr", br_key="s2_br",
    ),
    dict(
        slug="03_nebula_collapse", key="2-2", ko="성운 붕괴", en="Nebula Collapse",
        fps=12.0, hit_frame=4, vfx_id="vfx_05_nebula_collapse", vfx_mode="ranged_summon",
        air_frames=[2, 3],
        rows=2, cols=4, recover_idx=7,
        phases=["F0 Focus", "F1 Lift", "F2 Levitate!", "F3 Apex", "F4 Collapse!", "F5 Hold", "F6 Rise", "F7 Recover"],
        lunge_x=[0, 0, 0, 0, 2, 1, 0, 0], jump_y=[0, -2, -6, -6, 0, 0, 0, 0],
        fr_key="s3_fr", br_key="s3_br",
    ),
    dict(
        slug="04_gravity_reverse", key="3-1", ko="중력 반전", en="Gravity Reverse",
        fps=12.0, hit_frame=1, vfx_id="vfx_04_gravity_wave", vfx_mode="self_feet",
        rows=1, cols=6, recover_idx=5,
        phases=["F0 Pull In", "F1 Reverse!", "F2 Hold", "F3 Settle", "F4 Draw", "F5 Recover"],
        lunge_x=[0, 0, 0, 0, 0, 0], jump_y=[0, 0, 0, 0, 0, 0],
        fr_key="s4_fr", br_key=None,
    ),
    dict(
        slug="06_starlight_ward", key="3-2", ko="성진 보호", en="Starlight Ward",
        fps=12.0, hit_frame=2, vfx_id="vfx_06_starlight_ward", vfx_mode="self_feet",
        rows=1, cols=6, recover_idx=5,
        phases=["F0 Ready", "F1 Pray", "F2 Ward Unfurl!", "F3 Hold Ward", "F4 Lower", "F5 Recover"],
        lunge_x=[0, 0, 0, 0, 0, 0], jump_y=[0, 0, -2, -2, 0, 0],
        fr_key="s6_fr", br_key=None,
    ),
    dict(
        slug="07_doom_meteor", key="4-1", ko="종말의 영창", en="Doomsday Meteor",
        fps=12.0, hit_frame=2, vfx_id="vfx_07_doom_meteor", vfx_mode="ranged_summon",
        rows=1, cols=6, recover_idx=5,
        phases=["F0 Chant", "F1 Sky Call", "F2 Meteor Drop!", "F3 Hold", "F4 Rise", "F5 Recover"],
        lunge_x=[0, 0, 3, 2, 0, 0], jump_y=[0, -2, 0, 0, 0, 0],
        fr_key="s7_fr", br_key=None,
    ),
    dict(
        slug="08_constellation_end", key="4-2", ko="성좌의 종언", en="Constellation End",
        fps=12.0, hit_frame=4, vfx_id="vfx_09_constellation_end", vfx_mode="ranged_summon",
        air_frames=[1, 2, 3],
        rows=2, cols=4, recover_idx=7,
        phases=["F0 Gather", "F1 Ascend", "F2 Cosmic Apex!", "F3 Charge", "F4 Cataclysm!", "F5 Hold", "F6 Settle", "F7 Recover"],
        lunge_x=[0, 0, 0, 0, 4, 3, 1, 0], jump_y=[0, -4, -7, -8, 0, 0, 0, 0],
        fr_key=None, br_key=None,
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


def measure_left_tip(arr):
    a = arr[:, :, 3] >= 128
    ys, xs = np.where(a)
    if len(xs) == 0:
        return 30, 48
    # Focus on upper half so held-back wand tip wins over trailing robe hem
    foot_y = int(ys.max())
    m = a.copy()
    m[max(0, foot_y - 16):, :] = False
    ys2, xs2 = np.where(m)
    if len(xs2) == 0:
        ys2, xs2 = ys, xs
    mx = int(xs2.min())
    my = int(round(float(ys2[xs2 == mx].mean())))
    return mx, my


def apply_trails_11(arr, slug, fi, is_back):
    under = np.zeros_like(arr)
    over = np.zeros_like(arr)
    rx, ry = measure_right_tip(arr)
    lx_t, ly_t = measure_left_tip(arr)
    tx, ty = measure_top_tip(arr)

    if slug == "01_stardust_orb":
        if fi == 2:
            pe.draw_sg_arc(over, rx + 2, ry, 5, 11, -180, 180, thick=2.0, primary="sec", add_rim=True, theme=THEME_11)
            pe.draw_star_glint(over, rx + 2, ry, radius=3, theme=THEME_11)
        elif fi == 3:
            pe.draw_sg_arc(over, rx + 4, ry, 6, 12, -180, 180, thick=1.3, primary="pri", add_rim=False, fade=True, theme=THEME_11)

    elif slug == "05_pulsar_burst":
        if fi == 1:
            # In F1 wind-up, FR holds the astrolabe up-left while BR draws back right — glint right on the wand orb!
            gx, gy = (rx, ry) if is_back else (lx_t + 2, ly_t + 1)
            pe.draw_star_glint(over, gx, gy, radius=3, theme=THEME_11)
        elif fi == 2:
            # Wide whipping cosmic pulsar arc + cyan-gold star core at astrolabe tip!
            pe.draw_sg_arc(over, 50, 56, 24, 18, -92, 42, thick=3.2, primary="pri", add_rim=True, theme=THEME_11)
            pe.draw_sg_arc(over, min(88, rx + 2), ry, 6, 12, -180, 180, thick=2.0, primary="sec", add_rim=True, theme=THEME_11)
            pe.draw_star_glint(over, min(90, rx + 2), ry, radius=4, theme=THEME_11)
        elif fi == 3:
            pe.draw_sg_arc(over, 50, 56, 26, 19, -65, 38, thick=1.6, primary="sec", add_rim=False, fade=True, theme=THEME_11)

    elif slug == "02_stellar_pierce":
        if fi == 1:
            pe.draw_star_glint(over, rx, ry, radius=3, theme=THEME_11)
        elif fi == 2:
            pe.draw_sg_arc(over, rx + 1, ry, 5, 13, -180, 180, thick=2.2, primary="pri", add_rim=True, theme=THEME_11)
            pe.draw_sg_line(over, rx + 1, ry, min(92, rx + 18), ry, half_w=2.2, primary="sec", add_rim=True, theme=THEME_11)
            pe.draw_star_glint(over, rx + 2, ry, radius=3, theme=THEME_11)
        elif fi == 3:
            pe.draw_sg_arc(over, rx + 3, ry, 6, 14, -180, 180, thick=1.4, primary="sec", add_rim=False, fade=True, theme=THEME_11)

    elif slug == "03_nebula_collapse":
        if fi in (2, 3):
            pe.draw_sg_arc(under, 48, 75, 15, 4, -180, 180, thick=1.8, primary="pri", add_rim=True, theme=THEME_11)
            pe.draw_sg_arc(over, tx, max(8, ty - 2), 11, 3, -180, 180, thick=1.8, primary="sec", add_rim=True, theme=THEME_11)
            pe.draw_star_glint(over, tx, ty, radius=3, theme=THEME_11)
        elif fi == 4:
            pe.draw_sg_arc(under, 50, 76, 20, 5, -180, 180, thick=2.4, primary="pri", add_rim=True, theme=THEME_11)
            pe.draw_sg_arc(over, 50, 56, 22, 19, -72, 54, thick=3.4, primary="sec", add_rim=True, theme=THEME_11)
            pe.draw_star_glint(over, rx + 2, ry, radius=3, theme=THEME_11)
        elif fi == 5:
            pe.draw_sg_arc(under, 50, 76, 23, 6, -180, 180, thick=1.4, primary="sec", add_rim=False, fade=True, theme=THEME_11)

    elif slug == "04_gravity_reverse":
        if fi == 1:
            pe.draw_sg_arc(under, 48, 76, 21, 6, -180, 180, thick=2.4, primary="pri", add_rim=True, theme=THEME_11)
            pe.draw_sg_arc(over, 48, 56, 24, 20, -180, 180, thick=2.2, primary="sec", add_rim=True, theme=THEME_11)
            pe.draw_star_glint(over, 24, 56, radius=2, theme=THEME_11)
            pe.draw_star_glint(over, 72, 56, radius=2, theme=THEME_11)
        elif fi == 2:
            pe.draw_sg_arc(under, 48, 76, 24, 6, -180, 180, thick=1.5, primary="sec", add_rim=False, fade=True, theme=THEME_11)
            pe.draw_sg_arc(over, 48, 56, 27, 22, -180, 180, thick=1.4, primary="pri", add_rim=False, fade=True, theme=THEME_11)

    elif slug == "06_starlight_ward":
        if fi == 1:
            pe.draw_star_glint(over, rx, ry, radius=2, theme=THEME_11)
        elif fi == 2:
            # Golden armillary ward rings unfurling around feet & raised astrolabe!
            pe.draw_sg_arc(under, 48, 76, 20, 5, -180, 180, thick=2.2, primary="sec", add_rim=True, theme=THEME_11)
            pe.draw_sg_arc(over, min(86, rx), max(10, ry - 2), 10, 4, -180, 180, thick=2.0, primary="sec", add_rim=True, theme=THEME_11)
            pe.draw_star_glint(over, min(88, rx), max(10, ry - 2), radius=3, theme=THEME_11)
            pe.draw_star_glint(over, 28, 54, radius=2, theme=THEME_11)
        elif fi == 3:
            pe.draw_sg_arc(under, 48, 76, 23, 6, -180, 180, thick=1.5, primary="pri", add_rim=False, fade=True, theme=THEME_11)
            pe.draw_sg_arc(over, min(86, rx), max(10, ry - 2), 13, 4, -180, 180, thick=1.3, primary="sec", add_rim=False, fade=True, theme=THEME_11)

    elif slug == "07_doom_meteor":
        if fi == 1:
            # High celestial star-beacon aloft at raised astrolabe tip!
            pe.draw_sg_arc(over, min(86, rx), max(8, ry), 9, 4, -180, 180, thick=2.0, primary="sec", add_rim=True, theme=THEME_11)
            pe.draw_star_glint(over, min(88, rx), max(8, ry), radius=4, theme=THEME_11)
        elif fi == 2:
            # Fierce downward diagonal meteor-pull slash arc + cosmic ground impact ring!
            pe.draw_sg_arc(under, 52, 76, 21, 5, -180, 180, thick=2.2, primary="pri", add_rim=True, theme=THEME_11)
            pe.draw_sg_arc(over, 52, 54, 25, 20, -108, 46, thick=3.6, primary="sec", add_rim=True, theme=THEME_11)
            pe.draw_star_glint(over, min(90, rx + 1), ry, radius=3, theme=THEME_11)
        elif fi == 3:
            pe.draw_sg_arc(under, 52, 76, 24, 6, -180, 180, thick=1.4, primary="sec", add_rim=False, fade=True, theme=THEME_11)
            pe.draw_sg_arc(over, 52, 56, 26, 20, -68, 52, thick=1.6, primary="pri", add_rim=False, fade=True, theme=THEME_11)

    elif slug == "08_constellation_end":
        if fi == 1:
            pe.draw_sg_arc(under, 48, 76, 16, 4, -180, 180, thick=1.8, primary="pri", add_rim=True, theme=THEME_11)
            pe.draw_star_glint(over, min(88, rx), max(8, ry), radius=3, theme=THEME_11)
        elif fi in (2, 3):
            # Grand twin crossed celestial armillary rings around levitating mage + constellation crown!
            pe.draw_sg_arc(under, 48, 75, 20, 5, -180, 180, thick=2.2, primary="sec", add_rim=True, theme=THEME_11)
            pe.draw_sg_arc(under, 48, 46, 24, 18, -180, 180, thick=2.0, primary="pri", add_rim=True, theme=THEME_11)
            pe.draw_sg_arc(over, tx, max(7, ty - 2), 12, 3, -180, 180, thick=2.0, primary="sec", add_rim=True, theme=THEME_11)
            pe.draw_star_glint(over, tx, max(7, ty), radius=4, theme=THEME_11)
        elif fi == 4:
            # Cataclysmic constellation descent wave + twin sweeping golden-violet arcs!
            pe.draw_sg_arc(under, 52, 76, 25, 6, -180, 180, thick=2.6, primary="sec", add_rim=True, theme=THEME_11)
            pe.draw_sg_arc(over, 52, 54, 27, 22, -112, 50, thick=3.8, primary="pri", add_rim=True, theme=THEME_11)
            pe.draw_sg_arc(over, 52, 58, 24, 18, -22, 114, thick=3.0, primary="sec", add_rim=True, theme=THEME_11)
            pe.draw_star_glint(over, min(91, rx + 1), ry, radius=4, theme=THEME_11)
        elif fi == 5:
            pe.draw_sg_arc(under, 52, 76, 28, 7, -180, 180, thick=1.5, primary="pri", add_rim=False, fade=True, theme=THEME_11)
            pe.draw_sg_arc(over, 52, 56, 27, 20, -64, 54, thick=1.8, primary="sec", add_rim=False, fade=True, theme=THEME_11)

    return pe.composite_layers(under, arr, over)


COL_IND_DK  = np.array([42, 38, 86, 255], dtype=np.uint8)
COL_IND_MID = np.array([68, 60, 128, 255], dtype=np.uint8)
COL_IND_LT  = np.array([104, 92, 168, 255], dtype=np.uint8)


def find_nebula_fr_face_anchor(arr):
    """
    Locate 11_nebula_mage's FR face anchor (ey, lx, rx) using the largest connected
    face-skin + sclera cluster inside the anatomical head band [foot_y - 34 .. foot_y - 16].
    Immune to raised overhead astrolabe wands and billowing back veils/hair!
    """
    H, W = arr.shape[:2]
    a = arr[:, :, 3] >= 128
    if not a.any():
        return None
    ys_all = np.where(a)[0]
    foot_y = int(ys_all.max())
    y_min = max(0, foot_y - 34)
    y_max = max(1, foot_y - 16)

    rgb = arr[:, :, :3].astype(np.int32)
    is_skin = a & (
        ((rgb[:, :, 0] == 248) & (rgb[:, :, 1] == 222) & (rgb[:, :, 2] == 198)) |
        ((rgb[:, :, 0] == 224) & (rgb[:, :, 1] == 184) & (rgb[:, :, 2] == 158)) |
        ((rgb[:, :, 0] == 240) & (rgb[:, :, 1] == 174) & (rgb[:, :, 2] == 162))
    )
    is_eye = a & (
        ((rgb[:, :, 0] == 58) & (rgb[:, :, 1] == 56) & (rgb[:, :, 2] == 178)) |
        ((rgb[:, :, 0] == 126) & (rgb[:, :, 1] == 128) & (rgb[:, :, 2] == 252))
    )
    mask = is_skin | is_eye
    mask[:y_min, :] = False
    mask[min(H, y_max):, :] = False

    # Exclude tiny far-right wand orb/hand clusters by scoring connected components with skin pixels
    vis = np.zeros_like(mask)
    best_pts = []
    best_skin_cnt = 0
    for y in range(y_min, min(H, y_max)):
        for x in range(W):
            if mask[y, x] and not vis[y, x]:
                q = deque([(y, x)])
                vis[y, x] = True
                pts = []
                sc = 0
                while q:
                    cy, cx = q.popleft()
                    pts.append((cy, cx))
                    if is_skin[cy, cx]:
                        sc += 1
                    for dy in (-1, 0, 1):
                        for dx in (-1, 0, 1):
                            if dy == 0 and dx == 0:
                                continue
                            ny, nx = cy + dy, cx + dx
                            if y_min <= ny < min(H, y_max) and 0 <= nx < W and mask[ny, nx] and not vis[ny, nx]:
                                vis[ny, nx] = True
                                q.append((ny, nx))
                if sc > best_skin_cnt or (sc == best_skin_cnt and len(pts) > len(best_pts)):
                    best_skin_cnt = sc
                    best_pts = pts

    if best_skin_cnt < 6:
        return None

    # Measure exact chin bottom (bottommost skin row of the face component) & face horizontal center
    skin_pts = [(py, px) for py, px in best_pts if is_skin[py, px]]
    row_xs = {}
    for py, px in skin_pts:
        row_xs.setdefault(py, []).append(px)
    solid_rows = [y for y, xs in row_xs.items() if len(xs) >= 3]
    chin_y = max(solid_rows) if solid_rows else max(py for py, _ in skin_pts)
    ey = chin_y - 3

    # Horizontal center of lower face (cheek + chin rows ey+1..chin_y)
    lower_xs = [px for py, px in skin_pts if ey + 1 <= py <= chin_y]
    if not lower_xs:
        lower_xs = [px for _, px in skin_pts]
    cx = float(np.median(lower_xs))
    # For base_fr: lower_xs spans 31..37 -> median 34.0..34.5 -> lx = int(round(cx - 2.5)) = 32, rx = 36!
    lx = int(round(cx - 2.5))
    rx = lx + 4
    return ey, lx, rx


def style_nebula_face_lancer(arr):
    """
    Apply the official Lancer face preset (FACE_STYLE_LANCER · 창술사형 3px L자 아이라인 + 4px 날렵한 턱)
    onto 11_nebula_mage's canonical FR base head:
      - Cleans uneven stray forehead skin/blush pixels on ey-2 into crisp deep-indigo bangs
      - Stamps 3px extended upper eyeliner ('##%' / '%##') + L-corner outer eyeliner + 5번 violet eyes
      - Frames cheeks cleanly with deep-indigo side hair & 1px #211b2b outline!
    """
    out = arr.copy()
    anc = find_nebula_fr_face_anchor(out)
    if anc is None:
        return out
    ey, lx, rx = anc  # base_fr: ey=36, lx=32, rx=36

    # Clean forehead bangs directly above eyes (erases stray blush/skin noise on ey-2!)
    for x in range(lx - 1, rx + 3):
        pe.put_px(out, x, ey - 2, COL_IND_LT if (x in (lx + 1, rx)) else COL_IND_MID)
    pe.put_px(out, lx - 2, ey - 2, COL_IND_DK)
    pe.put_px(out, rx + 3, ey - 2, COL_IND_DK)

    # Bangs center bridge on ey-1
    pe.put_px(out, lx + 2, ey - 1, COL_IND_MID)
    pe.put_px(out, rx - 1, ey - 1, COL_IND_MID)

    # Stamp official Lancer sharp 3px L-corner expression preset!
    pe.stamp_face_style_preset(
        out, ey, lx, rx,
        CHAR_CFG["eye_top"], CHAR_CFG["eye_bot"],
        COL_IND_MID, COL_IND_DK,
        style=pe.FACE_STYLE_LANCER,
    )

    # Clean indigo side-hair & outer 1px #211b2b outline framing both cheeks and chin
    pe.put_px(out, lx - 2, ey - 1, COL_IND_DK)
    pe.put_px(out, lx - 2, ey,     COL_IND_MID)
    pe.put_px(out, lx - 2, ey + 1, COL_IND_DK)
    pe.put_px(out, lx - 2, ey + 2, COL_IND_DK)
    pe.put_px(out, lx - 1, ey + 3, COL_IND_DK)

    pe.put_px(out, rx + 3, ey - 1, COL_IND_MID)
    pe.put_px(out, rx + 4, ey - 1, pe.COL_OUTLINE)
    pe.put_px(out, rx + 3, ey,     COL_IND_MID)
    pe.put_px(out, rx + 4, ey,     pe.COL_OUTLINE)
    pe.put_px(out, rx + 3, ey + 1, COL_IND_DK)
    pe.put_px(out, rx + 4, ey + 1, pe.COL_OUTLINE)
    pe.put_px(out, rx + 2, ey + 2, COL_IND_DK)
    pe.put_px(out, rx + 3, ey + 2, pe.COL_OUTLINE)
    pe.put_px(out, rx + 2, ey + 3, pe.COL_OUTLINE)

    # Crisp 4px chin bottom outline on ey+4 (y=40)
    for x in range(lx + 1, rx + 1):
        pe.put_px(out, x, ey + 4, pe.COL_OUTLINE)

    return out


def extract_canonical_nebula_head(arr):
    """Extract canonical FR head patch (navy cap + gold cross tiara + indigo bangs + Lancer eyes + 4px chin)
    anchored strictly at (ey, lx)."""
    anc = find_nebula_fr_face_anchor(arr)
    assert anc is not None, "Could not locate canonical Nebula Mage head"
    ey, lx, rx = anc
    H, W = arr.shape[:2]

    # Relative to (ey, lx): tiara crown is ey-12, chin outline is ey+4,
    # cap/bangs span lx-8..lx+8 (leaving flowing far-left white veil & hair dynamic!)
    dy_min, dy_max = -12, 4
    dx_min, dx_max = -8, 8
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
            # Leave lower-left flowing veil/hair & lower-right wand/sleeve free!
            if dy >= -1 and dx <= -4:
                continue
            if dy >= 2 and dx >= 7:
                continue
            if dy >= 4 and (dx <= -1 or dx >= 6):
                continue
            patch[dy - dy_min, dx - dx_min] = arr[sy, sx]

    return patch, dy_min, dx_min


def apply_canonical_nebula_head(arr, canon_patch, dy_min, dx_min, wand_mode="none"):
    """
    Stamp canonical Lancer-style FR head onto every 11_nebula_mage FR frame, preserving
    flowing left veil/hair and raised astrolabe wands without leaving double-tiara ghosts:
      - wand_mode == "overhead": preserve pixels strictly above crown (y < ey - 12) for 03_nebula_collapse levitation
      - wand_mode == "right":    preserve pixels strictly right of head (x >= lx + 7) for 06_starlight_ward & 07_doom_meteor,
                                 while clearing up to ey - 16 directly above the head so tilted old tiara never ghosts!
      - wand_mode == "none":     clear up to ey - 15 above crown so shifted tiara pixels never leave stray dots.
    """
    out = arr.copy()
    anc = find_nebula_fr_face_anchor(out)
    if anc is None:
        return out
    ey, lx, rx = anc
    H, W = out.shape[:2]
    ph, pw = canon_patch.shape[:2]

    saved_wand = None
    if wand_mode == "overhead":
        saved_wand = np.zeros_like(out)
        top_lim = max(0, ey - 12)
        saved_wand[:top_lim, :] = out[:top_lim, :]
        right_lim = min(W, lx + 8)
        saved_wand[:, right_lim:] = out[:, right_lim:]
    elif wand_mode == "right":
        saved_wand = np.zeros_like(out)
        right_lim = min(W, lx + 8)
        saved_wand[:, right_lim:] = out[:, right_lim:]

    # Clear old head interior (tiara + forehead + face + right cheek) before stamping canonical head
    clear_top = -12 if wand_mode == "overhead" else -16
    for dy in range(clear_top, 4):
        ty = ey + dy
        if not (0 <= ty < H):
            continue
        for dx in range(-6, 8):
            tx = lx + dx
            if not (0 <= tx < W):
                continue
            if dy >= 2 and dx >= 7:
                continue
            if dy >= -1 and dx <= -3:
                continue
            # Preserve far-left flowing white veil below tiara band
            if dy >= -6 and dx <= -5:
                continue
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

    if saved_wand is not None:
        m = saved_wand[:, :, 3] >= 128
        out[m] = saved_wand[m]

    return out


def main():
    base_fr_raw = pe.extract_single_standing_base(RAW["base_fr"], PAL_11, CHAR_CFG["eye_top"], CHAR_CFG["eye_bot"], CHAR_CFG["hair_bang"], is_back=True)
    canon_fr_src = style_nebula_face_lancer(base_fr_raw)
    canon_fr, fr_dy_min, fr_dx_min = extract_canonical_nebula_head(canon_fr_src)

    base_fr = apply_canonical_nebula_head(base_fr_raw, canon_fr, fr_dy_min, fr_dx_min, wand_mode="none")
    base_br = pe.extract_single_standing_base(RAW["base_br"], PAL_11, CHAR_CFG["eye_top"], CHAR_CFG["eye_bot"], CHAR_CFG["hair_bang"], is_back=True)

    run_fr_raw = pe.extract_run_strip(RAW["run_fr"], PAL_11, CHAR_CFG["eye_top"], CHAR_CFG["eye_bot"], CHAR_CFG["hair_bang"], is_back=True)
    run_fr = [Image.fromarray(apply_canonical_nebula_head(np.array(im), canon_fr, fr_dy_min, fr_dx_min, wand_mode="none"), "RGBA") for im in run_fr_raw]
    run_br = pe.extract_run_strip(RAW["run_br"], PAL_11, CHAR_CFG["eye_top"], CHAR_CFG["eye_bot"], CHAR_CFG["hair_bang"], is_back=True)

    # Extract all available NB3 FR & BR skill strips first (with is_back=True so canonical Lancer face owns FR eyes!)
    extracted = {}
    for sk in SKILLS:
        fr_b = None
        if sk["fr_key"] is not None:
            fr_raw = pe.extract_skill_strip(RAW[sk["fr_key"]], sk["rows"], sk["cols"], sk["recover_idx"], sk["lunge_x"], sk["jump_y"], PAL_11, CHAR_CFG["eye_top"], CHAR_CFG["eye_bot"], CHAR_CFG["hair_bang"], is_back=True)
            if sk["slug"] == "03_nebula_collapse":
                wm = "overhead"
            elif sk["slug"] in ("06_starlight_ward", "07_doom_meteor"):
                wm = "right"
            else:
                wm = "none"
            fr_b = [apply_canonical_nebula_head(a, canon_fr, fr_dy_min, fr_dx_min, wand_mode=wm) for a in fr_raw]
        br_b = None
        if sk["br_key"] is not None:
            br_b = pe.extract_skill_strip(RAW[sk["br_key"]], sk["rows"], sk["cols"], sk["recover_idx"], sk["lunge_x"], sk["jump_y"], PAL_11, CHAR_CFG["eye_top"], CHAR_CFG["eye_bot"], CHAR_CFG["hair_bang"], is_back=True)
        extracted[sk["slug"]] = (fr_b, br_b)

    s1_br = extracted["01_stardust_orb"][1]
    s2_br = extracted["02_stellar_pierce"][1]
    s3_br = extracted["03_nebula_collapse"][1]
    s3_fr = extracted["03_nebula_collapse"][0]
    s5_fr = extracted["05_pulsar_burst"][0]
    s6_fr = extracted["06_starlight_ward"][0]
    s7_fr = extracted["07_doom_meteor"][0]

    # Compose matching BR strips from authentic NB3 BR poses for S4, S5, S6, S7
    extracted["04_gravity_reverse"] = (
        extracted["04_gravity_reverse"][0],
        [s3_br[0].copy(), s1_br[2].copy(), s1_br[3].copy(), s3_br[5].copy(), s1_br[4].copy(), s1_br[5].copy()],
    )
    extracted["05_pulsar_burst"] = (
        s5_fr,
        [s2_br[0].copy(), s2_br[1].copy(), shift_rgba(s2_br[2], 1, 0), shift_rgba(s1_br[3], 1, 0), s2_br[4].copy(), s2_br[5].copy()],
    )
    extracted["06_starlight_ward"] = (
        s6_fr,
        [s3_br[0].copy(), s3_br[1].copy(), shift_rgba(s3_br[2], 0, 4), shift_rgba(s3_br[3], 0, 4), s3_br[6].copy(), s3_br[7].copy()],
    )
    extracted["07_doom_meteor"] = (
        s7_fr,
        [s3_br[1].copy(), shift_rgba(s3_br[2], 0, 4), shift_rgba(s3_br[4], 1, 0), shift_rgba(s3_br[5], 1, 0), s3_br[6].copy(), s3_br[7].copy()],
    )

    # Compose 08_constellation_end (8F Ultimate FR + BR) combining highest-drama prayer, sky-call, levitation apex, and cataclysm slam!
    extracted["08_constellation_end"] = (
        [
            s6_fr[1].copy(),                      # F0 Gather (prayer dip)
            shift_rgba(s7_fr[1], 0, -2),          # F1 Ascend (tiptoe sky-call lifting off!)
            shift_rgba(s3_fr[2], 0, -1),          # F2 Cosmic Apex (full levitation!)
            shift_rgba(s3_fr[3], 0, -2),          # F3 Celestial Charge (highest apex!)
            shift_rgba(s7_fr[2], 1, 0),           # F4 Cataclysm! (fierce downward slam lunge!)
            shift_rgba(s7_fr[3], 1, 0),           # F5 Hold Release (veil billowing!)
            shift_rgba(s5_fr[4], 1, 0),           # F6 Settle (graceful upright draw)
            s7_fr[5].copy(),                      # F7 Recover (clean standing reference)
        ],
        [
            s3_br[0].copy(),                      # F0 Gather
            shift_rgba(s3_br[1], 0, -2),          # F1 Ascend
            shift_rgba(s3_br[2], 0, -1),          # F2 Cosmic Apex
            shift_rgba(s3_br[3], 0, -2),          # F3 Celestial Charge
            shift_rgba(s3_br[4], 2, 0),           # F4 Cataclysm!
            shift_rgba(s3_br[5], 2, 0),           # F5 Hold Release
            shift_rgba(s3_br[6], 1, 0),           # F6 Settle
            s3_br[7].copy(),                      # F7 Recover
        ],
    )

    skills_results = []
    for sk in SKILLS:
        fr_b, br_b = extracted[sk["slug"]]
        fr_v = [Image.fromarray(apply_trails_11(a, sk["slug"], fi, False), "RGBA") for fi, a in enumerate(fr_b)]
        br_v = [Image.fromarray(apply_trails_11(a, sk["slug"], fi, True), "RGBA") for fi, a in enumerate(br_b)]
        skills_results.append({
            "skill": sk,
            "fr_body": [Image.fromarray(a, "RGBA") for a in fr_b],
            "br_body": [Image.fromarray(a, "RGBA") for a in br_b],
            "fr_vfx": fr_v,
            "br_vfx": br_v,
        })

    info = pe.save_character_full_package(CHAR_CFG, base_fr, base_br, run_fr, run_br, skills_results, VFX_SPECS)
    print(f"=== 11_nebula_mage COMPLETE === Preview: {info['preview']} | HTML: {info['html']} ({info['kb']:.1f} KB)")


if __name__ == "__main__":
    main()
