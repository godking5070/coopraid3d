# -*- coding: utf-8 -*-
"""Build complete 37px Party8 package for 07_dual_blade (쌍검 암살자 · Melee DPS 1)."""
import os
import sys
import numpy as np
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import party8_engine as pe

PAL_07 = np.array([
    [33, 27, 43], [56, 46, 62],
    [86, 48, 186], [156, 108, 252],
    [176, 170, 202], [216, 212, 236], [238, 236, 248], [250, 248, 254],
    [46, 40, 58], [74, 64, 92], [108, 96, 128],
    [114, 72, 182], [166, 118, 236], [208, 176, 248],
    [154, 108, 46], [208, 158, 66], [244, 204, 104],
    [158, 158, 186], [214, 218, 236], [248, 250, 254],
    [224, 184, 158], [248, 222, 198], [240, 174, 162],
], dtype=np.float32)

# Character-themed 2단계 클린 스테인드글라스 palette (Amethyst Violet + Crimson-Rose Flash + Moon Silver)
THEME_07 = {
    "rim":  np.array([33, 27, 43, 255], dtype=np.uint8),
    "core": np.array([255, 252, 255, 255], dtype=np.uint8),
    "pri":  np.array([188, 116, 254, 255], dtype=np.uint8),  # amethyst violet blade energy
    "sec":  np.array([250, 122, 188, 255], dtype=np.uint8),  # crimson-rose assassin flash
    "deep": np.array([94, 46, 168, 255], dtype=np.uint8),    # midnight shadow indigo
    "rose": np.array([224, 226, 252, 255], dtype=np.uint8),  # moon silver glint
}

CHAR_CFG = {
    "slug": "07_dual_blade",
    "ko": "쌍검 암살자",
    "en": "Dual Blade",
    "role": "근거리 딜러",
    "eye_top": (86, 48, 186, 255),
    "eye_bot": (156, 108, 252, 255),
    "hair_bang": (238, 236, 248, 255),
}

RAW = {
    "base_fr": os.path.join(pe.BRAIN_DIR, "dual_blade_c_fr_pixel_1797558850907.jpg"),
    "base_br": os.path.join(pe.BRAIN_DIR, "dual_blade_br_chibi_v2_1797558892357.jpg"),
    "run_fr":  os.path.join(pe.BRAIN_DIR, "dual_blade_run_fr_1x6_sheet_1797558948288.jpg"),
    "run_br":  os.path.join(pe.BRAIN_DIR, "dual_blade_br_run_sheet_v1_1797558972964.jpg"),
    "s1_fr":   os.path.join(pe.BRAIN_DIR, "dual_blade_shadow_slash_1x6_1797559038221.jpg"),
    "s1_br":   os.path.join(pe.BRAIN_DIR, "dual_blade_br_shadow_slash_1x6_v2_1797559061421.jpg"),
    "s2_fr":   os.path.join(pe.BRAIN_DIR, "blackmoon_rip_sheet_1797559107514.jpg"),
    "s2_br":   os.path.join(pe.BRAIN_DIR, "blackmoon_rip_br_sheet_v3_1797559181148.jpg"),
    "s3_fr":   os.path.join(pe.BRAIN_DIR, "dual_blade_kunai_throw_1x6_v2_1797559182136.jpg"),
    "s3_br":   os.path.join(pe.BRAIN_DIR, "dual_blade_br_kunai_throw_1x6_v3_1797559268494.jpg"),
    "s4_fr":   os.path.join(pe.BRAIN_DIR, "shadow_reversal_1x6_sheet_v3_1797559319977.jpg"),
    "s4_br":   os.path.join(pe.BRAIN_DIR, "dual_blade_br_shadow_reversal_1x6_v3_1797559358683.jpg"),
    "s5_fr":   os.path.join(pe.BRAIN_DIR, "poison_needle_fan_throw_sheet_1798353693506.jpg"),
    "s5_br":   os.path.join(pe.BRAIN_DIR, "dual_blade_br_needle_fan_1x6_v1_1798353944251.jpg"),
    "s6_fr":   os.path.join(pe.BRAIN_DIR, "smoke_ward_slam_1x6_sheet_v2_1798353765408.jpg"),
    "s6_br":   os.path.join(pe.BRAIN_DIR, "dual_blade_br_smoke_ward_slam_1x6_1798354006803.jpg"),
    "s7_fr":   os.path.join(pe.BRAIN_DIR, "execution_mark_lunge_sheet_1798353822828.jpg"),
    "s7_br":   os.path.join(pe.BRAIN_DIR, "dual_blade_br_execution_mark_lunge_1x6_1798354292610.jpg"),
    "s8_fr":   os.path.join(pe.BRAIN_DIR, "dual_blade_eternal_demise_sheet_1798353887789.jpg"),
    "s8_br":   os.path.join(pe.BRAIN_DIR, "eternal_demise_br_sheet_v3_1798354398117.jpg"),
}

VFX_DIR = os.path.join(pe.LEGACY_ROOT, "07_dual_blade", "Skills", "VFX")
VFX_SPECS = {
    "vfx_03_shatter_rend":   {"path": os.path.join(VFX_DIR, "vfx_03_shatter_rend", "vfx_03_shatter_rend_Sheet.png"), "frames": 24, "fps": 24, "size": 96, "pivotX": 48, "pivotY": 56},
    "vfx_06_poison_needle":  {"path": os.path.join(VFX_DIR, "vfx_06_poison_needle", "vfx_06_poison_needle_Sheet.png"), "frames": 24, "fps": 24, "size": 96, "pivotX": 48, "pivotY": 48, "projFlyFrames": 8, "impactStart": 8, "speed": 265},
    "vfx_01_blackmoon_x":    {"path": os.path.join(VFX_DIR, "vfx_01_blackmoon_x", "vfx_01_blackmoon_x_Sheet.png"), "frames": 24, "fps": 24, "size": 96, "pivotX": 48, "pivotY": 54},
    "vfx_02_kunai_throw":    {"path": os.path.join(VFX_DIR, "vfx_02_kunai_throw", "vfx_02_kunai_throw_Sheet.png"), "frames": 24, "fps": 24, "size": 96, "pivotX": 48, "pivotY": 48, "projFlyFrames": 8, "impactStart": 8, "speed": 265},
    "vfx_04_shadow_counter": {"path": os.path.join(VFX_DIR, "vfx_04_shadow_counter", "vfx_04_shadow_counter_Sheet.png"), "frames": 24, "fps": 24, "size": 96, "pivotX": 48, "pivotY": 56},
    "vfx_05_smoke_ward":     {"path": os.path.join(VFX_DIR, "vfx_05_smoke_ward", "vfx_05_smoke_ward_Sheet.png"), "frames": 24, "fps": 24, "size": 96, "pivotX": 48, "pivotY": 72},
    "vfx_07_execution_mark": {"path": os.path.join(VFX_DIR, "vfx_07_execution_mark", "vfx_07_execution_mark_Sheet.png"), "frames": 24, "fps": 24, "size": 96, "pivotX": 48, "pivotY": 56},
    "vfx_09_eternal_demise": {"path": os.path.join(VFX_DIR, "vfx_09_eternal_demise", "vfx_09_eternal_demise_Sheet.png"), "frames": 24, "fps": 24, "size": 96, "pivotX": 48, "pivotY": 56},
}

SKILLS = [
    dict(
        slug="01_shadow_slash", key="1-1", ko="그림자 베기", en="Shadow Slash",
        fps=12.0, hit_frame=2, vfx_id="vfx_03_shatter_rend", vfx_mode="target_hitbox",
        rows=1, cols=6, recover_idx=5,
        phases=["F0 Coil", "F1 Slash 1", "F2 Cross Rip!", "F3 Follow", "F4 Rise", "F5 Recover"],
        lunge_x=[0, 2, 4, 3, 1, 0], jump_y=[0, 0, 0, 0, 0, 0],
        fr_key="s1_fr", br_key="s1_br",
    ),
    dict(
        slug="05_poison_needle", key="1-2", ko="독침 난사", en="Poison Needle",
        fps=12.0, hit_frame=2, vfx_id="vfx_06_poison_needle", vfx_mode="projectile",
        rows=1, cols=6, recover_idx=5,
        phases=["F0 Coil", "F1 Crouch", "F2 Fan Throw!", "F3 Hold", "F4 Rise", "F5 Recover"],
        lunge_x=[0, -1, 2, 2, 0, 0], jump_y=[0, 0, 0, 0, 0, 0],
        fr_key="s5_fr", br_key="s5_br",
    ),
    dict(
        slug="02_blackmoon_rip", key="2-1", ko="흑월 절개", en="Blackmoon Rip",
        fps=12.0, hit_frame=4, vfx_id="vfx_01_blackmoon_x", vfx_mode="target_hitbox",
        air_frames=[2, 3],
        rows=2, cols=4, recover_idx=7,
        phases=["F0 Crouch", "F1 Spring", "F2 Air Apex!", "F3 Dive", "F4 Blackmoon X!", "F5 Low Hold", "F6 Rise", "F7 Recover"],
        lunge_x=[0, 1, 2, 3, 5, 4, 1, 0], jump_y=[0, -4, -9, -5, 0, 0, 0, 0],
        fr_key="s2_fr", br_key="s2_br",
    ),
    dict(
        slug="03_kunai_throw", key="2-2", ko="비수 투척술", en="Kunai Throw",
        fps=12.0, hit_frame=2, vfx_id="vfx_02_kunai_throw", vfx_mode="projectile",
        rows=1, cols=6, recover_idx=5,
        phases=["F0 Draw", "F1 Aim", "F2 Snap Throw!", "F3 Follow", "F4 Ready", "F5 Recover"],
        lunge_x=[-1, -1, 2, 2, 0, 0], jump_y=[0, 0, 0, 0, 0, 0],
        fr_key="s3_fr", br_key="s3_br",
    ),
    dict(
        slug="04_shadow_reversal", key="3-1", ko="그림자 반전", en="Shadow Reversal",
        fps=12.0, hit_frame=2, vfx_id="vfx_04_shadow_counter", vfx_mode="target_hitbox",
        rows=1, cols=6, recover_idx=5,
        phases=["F0 X-Guard", "F1 Parry!", "F2 Counter Burst!", "F3 Follow", "F4 Settle", "F5 Recover"],
        lunge_x=[0, -1, 3, 2, 1, 0], jump_y=[0, 0, 0, 0, 0, 0],
        fr_key="s4_fr", br_key="s4_br",
    ),
    dict(
        slug="06_smoke_ward", key="3-2", ko="연막 장막", en="Smoke Ward",
        fps=12.0, hit_frame=2, vfx_id="vfx_05_smoke_ward", vfx_mode="self_feet",
        rows=1, cols=6, recover_idx=5,
        phases=["F0 Ready", "F1 Lift", "F2 Smoke Slam!", "F3 Low Hold", "F4 Rise", "F5 Recover"],
        lunge_x=[0, 0, 1, 1, 0, 0], jump_y=[0, 0, 0, 0, 0, 0],
        fr_key="s6_fr", br_key="s6_br",
    ),
    dict(
        slug="07_execution_mark", key="4-1", ko="처형의 낙인", en="Execution Mark",
        fps=12.0, hit_frame=2, vfx_id="vfx_07_execution_mark", vfx_mode="target_hitbox",
        rows=1, cols=6, recover_idx=5,
        phases=["F0 Ready", "F1 Dash Coil", "F2 Impale!", "F3 Hold", "F4 Recoil", "F5 Recover"],
        lunge_x=[0, -2, 6, 5, 1, 0], jump_y=[0, 0, 0, 0, 0, 0],
        fr_key="s7_fr", br_key="s7_br",
    ),
    dict(
        slug="08_eternal_demise", key="4-2", ko="영원의 종말", en="Eternal Demise",
        fps=12.0, hit_frame=4, vfx_id="vfx_09_eternal_demise", vfx_mode="target_hitbox",
        air_frames=[1, 2, 3],
        rows=2, cols=4, recover_idx=7,
        phases=["F0 Crouch", "F1 Ascend", "F2 Eclipse X!", "F3 Dive", "F4 Demise Rip!", "F5 Hold", "F6 Rise", "F7 Recover"],
        lunge_x=[0, 1, 2, 4, 6, 5, 1, 0], jump_y=[0, -5, -10, -5, 0, 0, 0, 0],
        fr_key="s8_fr", br_key="s8_br",
    ),
]


def measure_right_tip(arr):
    a = arr[:, :, 3] >= 128
    ys, xs = np.where(a)
    if len(xs) == 0:
        return 66, 58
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


def apply_trails_07(arr, slug, fi, is_back):
    under = np.zeros_like(arr)
    over = np.zeros_like(arr)
    rx, ry = measure_right_tip(arr)
    tx, ty = measure_top_tip(arr)

    if slug == "01_shadow_slash":
        if fi == 1:
            pe.draw_sg_arc(over, 52, 58, 20, 15, -65, 38, thick=3.0, primary="pri", add_rim=True, theme=THEME_07)
            pe.draw_star_glint(over, min(90, rx), ry, radius=2, theme=THEME_07)
        elif fi == 2:
            pe.draw_sg_arc(over, 52, 58, 24, 18, -88, 52, thick=3.8, primary="sec", add_rim=True, theme=THEME_07)
            pe.draw_sg_arc(under, 50, 60, 21, 16, -20, 88, thick=2.4, primary="pri", add_rim=True, theme=THEME_07)
            pe.draw_star_glint(over, min(91, rx + 1), ry, radius=3, theme=THEME_07)
        elif fi == 3:
            pe.draw_sg_arc(over, 52, 60, 23, 16, -35, 65, thick=2.0, primary="pri", add_rim=False, fade=True, theme=THEME_07)

    elif slug == "02_blackmoon_rip":
        if fi == 2:
            pe.draw_star_glint(over, tx, max(8, ty + 2), radius=3, theme=THEME_07)
        elif fi == 3:
            pe.draw_sg_arc(over, 52, 50, 22, 18, -110, 15, thick=2.6, primary="pri", add_rim=True, theme=THEME_07)
        elif fi == 4:
            # Explosive twin-blade Blackmoon X-rip stained-glass twin crescents + ground shock!
            pe.draw_sg_arc(under, 52, 76, 22, 5, -180, 180, thick=2.2, primary="pri", add_rim=True, theme=THEME_07)
            pe.draw_sg_arc(over, 52, 56, 26, 21, -98, 42, thick=3.8, primary="pri", add_rim=True, theme=THEME_07)
            pe.draw_sg_arc(over, 52, 60, 24, 18, -15, 110, thick=3.2, primary="sec", add_rim=True, theme=THEME_07)
            pe.draw_star_glint(over, min(91, rx), ry, radius=3, theme=THEME_07)
        elif fi == 5:
            pe.draw_sg_arc(under, 52, 76, 24, 6, -180, 180, thick=1.3, primary="sec", add_rim=False, fade=True, theme=THEME_07)
            pe.draw_sg_arc(over, 52, 58, 25, 19, -55, 55, thick=2.0, primary="pri", add_rim=False, fade=True, theme=THEME_07)

    elif slug == "03_kunai_throw":
        if fi == 2:
            pe.draw_sg_line(over, rx, ry, min(92, rx + 16), ry, half_w=2.0, primary="pri", add_rim=True, theme=THEME_07)
            pe.draw_star_glint(over, min(91, rx + 2), ry, radius=3, theme=THEME_07)
        elif fi == 3:
            pe.draw_sg_line(over, rx + 2, ry, min(92, rx + 13), ry, half_w=1.2, primary="sec", add_rim=False, theme=THEME_07)

    elif slug == "04_shadow_reversal":
        if fi == 1:
            # Crisp parry clash flash on crossed X-guard!
            pe.draw_star_glint(over, min(88, rx - 2), ry - 2, radius=4, theme=THEME_07)
        elif fi == 2:
            pe.draw_sg_arc(under, 50, 76, 20, 5, -180, 180, thick=2.2, primary="sec", add_rim=True, theme=THEME_07)
            pe.draw_sg_arc(over, 52, 56, 25, 20, -108, 62, thick=3.8, primary="sec", add_rim=True, theme=THEME_07)
            pe.draw_star_glint(over, min(91, rx), ry, radius=3, theme=THEME_07)
        elif fi == 3:
            pe.draw_sg_arc(over, 52, 58, 26, 20, -68, 52, thick=2.0, primary="pri", add_rim=False, fade=True, theme=THEME_07)

    elif slug == "05_poison_needle":
        if fi == 2:
            # Fan burst of three razor-sharp amethyst-crimson needle streaks ahead of flicking hand!
            pe.draw_sg_line(over, rx, ry, min(92, rx + 16), max(12, ry - 6), half_w=1.4, primary="pri", add_rim=True, theme=THEME_07)
            pe.draw_sg_line(over, rx, ry, min(92, rx + 18), ry, half_w=1.8, primary="sec", add_rim=True, theme=THEME_07)
            pe.draw_sg_line(over, rx, ry, min(92, rx + 15), min(82, ry + 6), half_w=1.4, primary="pri", add_rim=True, theme=THEME_07)
            pe.draw_star_glint(over, min(91, rx + 1), ry, radius=3, theme=THEME_07)
        elif fi == 3:
            pe.draw_sg_arc(over, rx + 3, ry, 6, 12, -55, 55, thick=1.4, primary="pri", add_rim=False, fade=True, theme=THEME_07)

    elif slug == "06_smoke_ward":
        if fi == 1:
            pe.draw_star_glint(over, tx, max(12, ty + 2), radius=2, theme=THEME_07)
        elif fi == 2:
            # Explosive shadow-mist ground ring + rising violet smoke glints around shinobi crouch!
            pe.draw_sg_arc(under, 48, 76, 21, 6, -180, 180, thick=2.6, primary="pri", add_rim=True, theme=THEME_07)
            pe.draw_sg_arc(over, 48, 74, 15, 4, -20, 200, thick=1.8, primary="sec", add_rim=True, theme=THEME_07)
            pe.draw_star_glint(over, 34, 62, radius=2, theme=THEME_07)
            pe.draw_star_glint(over, 64, 62, radius=2, theme=THEME_07)
        elif fi == 3:
            pe.draw_sg_arc(under, 48, 76, 25, 6, -180, 180, thick=1.5, primary="sec", add_rim=False, fade=True, theme=THEME_07)
            for sx, sy, c in [(30, 56, THEME_07["pri"]), (66, 54, THEME_07["sec"]), (48, 46, THEME_07["rose"])]:
                pe.put_px(over, sx, sy, c)

    elif slug == "07_execution_mark":
        if fi == 1:
            pe.draw_star_glint(over, 38, 60, radius=2, theme=THEME_07)
        elif fi == 2:
            # Razor-sharp horizontal twin-blade execution pierce beam right from dagger tip!
            pe.draw_sg_line(over, max(40, rx - 8), ry, min(93, rx + 18), ry, half_w=2.4, primary="sec", add_rim=True, theme=THEME_07)
            pe.draw_sg_arc(over, min(86, rx + 2), ry, 6, 13, -180, 180, thick=2.0, primary="pri", add_rim=True, theme=THEME_07)
            pe.draw_star_glint(over, min(91, rx + 2), ry, radius=3, theme=THEME_07)
        elif fi == 3:
            pe.draw_sg_line(over, max(44, rx - 4), ry, min(93, rx + 14), ry, half_w=1.3, primary="pri", add_rim=False, theme=THEME_07)

    elif slug == "08_eternal_demise":
        if fi == 2:
            # Blazing crimson-violet moon-eclipse X halo behind airborne crossed daggers!
            pe.draw_sg_arc(under, 48, 42, 22, 22, -180, 180, thick=2.2, primary="pri", add_rim=True, theme=THEME_07)
            pe.draw_star_glint(over, tx, max(6, ty + 2), radius=4, theme=THEME_07)
        elif fi == 3:
            pe.draw_sg_arc(over, 52, 48, 23, 18, -125, 25, thick=2.8, primary="sec", add_rim=True, theme=THEME_07)
        elif fi == 4:
            # Devastating wide twin-cross moon-eclipse execution shockwave!
            pe.draw_sg_arc(under, 52, 76, 24, 6, -180, 180, thick=2.4, primary="sec", add_rim=True, theme=THEME_07)
            pe.draw_sg_arc(over, 52, 54, 27, 22, -108, 48, thick=3.8, primary="pri", add_rim=True, theme=THEME_07)
            pe.draw_sg_arc(over, 52, 58, 25, 19, -20, 118, thick=3.4, primary="sec", add_rim=True, theme=THEME_07)
            pe.draw_star_glint(over, min(91, rx), ry, radius=3, theme=THEME_07)
        elif fi == 5:
            pe.draw_sg_arc(under, 52, 76, 26, 6, -180, 180, thick=1.4, primary="pri", add_rim=False, fade=True, theme=THEME_07)
            pe.draw_sg_arc(over, 52, 56, 26, 20, -62, 58, thick=1.8, primary="sec", add_rim=False, fade=True, theme=THEME_07)

    return pe.composite_layers(under, arr, over)


COL_SIL_LT  = np.array([250, 248, 254, 255], dtype=np.uint8)
COL_SIL_MID = np.array([238, 236, 248, 255], dtype=np.uint8)
COL_SIL_SH  = np.array([216, 212, 236, 255], dtype=np.uint8)
COL_SIL_DK  = np.array([176, 170, 202, 255], dtype=np.uint8)


def find_dualblade_silver_head(arr):
    """Find largest silver-white hair component in upper body; return (head_crown, h_right, best_pts)."""
    H, W = arr.shape[:2]
    a = arr[:, :, 3] >= 128
    if not a.any():
        return None
    rgb = arr[:, :, :3].astype(np.int32)
    ys_all = np.where(a)[0]
    foot_y = int(ys_all.max())
    # Restrict head hair search to anatomical head band above waist (excludes silver daggers held low!)
    y_min = max(0, foot_y - 38)
    y_max = max(1, foot_y - 13)

    is_sil = a & (
        ((rgb[:, :, 0] == 250) & (rgb[:, :, 1] == 248) & (rgb[:, :, 2] == 254)) |
        ((rgb[:, :, 0] == 238) & (rgb[:, :, 1] == 236) & (rgb[:, :, 2] == 248)) |
        ((rgb[:, :, 0] == 216) & (rgb[:, :, 1] == 212) & (rgb[:, :, 2] == 236)) |
        ((rgb[:, :, 0] == 176) & (rgb[:, :, 1] == 170) & (rgb[:, :, 2] == 202)) |
        ((rgb[:, :, 0] == 248) & (rgb[:, :, 1] == 250) & (rgb[:, :, 2] == 254)) |
        ((rgb[:, :, 0] == 214) & (rgb[:, :, 1] == 218) & (rgb[:, :, 2] == 236))
    )
    is_sil[:y_min, :] = False
    is_sil[min(H, y_max):, :] = False

    from collections import deque
    vis = np.zeros_like(is_sil)
    best_pts = []
    for y in range(y_min, min(H, y_max)):
        for x in range(W):
            if is_sil[y, x] and not vis[y, x]:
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
                            if y_min <= ny < min(H, y_max) and 0 <= nx < W and is_sil[ny, nx] and not vis[ny, nx]:
                                vis[ny, nx] = True
                                q.append((ny, nx))
                if len(pts) > len(best_pts):
                    best_pts = pts

    if len(best_pts) < 12:
        return None

    # First row with >= 4 silver hair pixels skips raised dagger tips above head!
    row_cnt = {}
    for py, px in best_pts:
        row_cnt[py] = row_cnt.get(py, 0) + 1
    head_crown = min(row_cnt.keys())
    for yy in sorted(row_cnt.keys()):
        if row_cnt[yy] >= 4:
            head_crown = max(1, yy - 1)
            break

    cr_cols = {}
    for py, px in best_pts:
        if head_crown + 4 <= py <= head_crown + 8:
            cr_cols[px] = cr_cols.get(px, 0) + 1
    solid_cr = [x for x, c in cr_cols.items() if c >= 2]
    h_right = max(solid_cr) if solid_cr else max(cr_cols.keys())
    return head_crown, h_right, best_pts


def style_dualblade_face_bard_like(arr):
    """
    Apply the exact 05_bard / 04_chronomancer adorable curved winged-eyelash expression onto
    07_dual_blade's canonical FR head:
      - Lifts eyes 1px up to ey = head_crown + 9 (clears forehead gray 'xxx' bar & restores 5px chin!)
      - Symmetrical 1px curved outer lash wings at (lx-1, ey) and (rx+2, ey)
      - Crisp 2x2 violet 5번 eyes, soft silver side-hair, symmetrical pink blush, clean 5px chin!
    """
    out = arr.copy()
    info = find_dualblade_silver_head(out)
    if info is None:
        return out
    head_crown, h_right, _ = info
    ey = head_crown + 9
    rx = h_right - 4
    lx = rx - 4

    et_u8 = np.array(CHAR_CFG["eye_top"], dtype=np.uint8)
    eb_u8 = np.array(CHAR_CFG["eye_bot"], dtype=np.uint8)

    # Clean forehead bangs directly above eyes (erases old gray 'xxx' smudge on ey-1 / ey-2!)
    for x in range(lx - 1, rx + 4):
        pe.put_px(out, x, ey - 2, COL_SIL_LT if (x % 2 == 0) else COL_SIL_MID)
    pe.put_px(out, lx - 1, ey - 1, COL_SIL_MID)
    pe.put_px(out, lx + 2, ey - 1, COL_SIL_MID)
    pe.put_px(out, rx - 1, ey - 1, COL_SIL_MID)
    pe.put_px(out, rx + 2, ey - 1, COL_SIL_MID)
    pe.put_px(out, rx + 3, ey - 1, COL_SIL_SH)
    pe.put_px(out, rx + 4, ey - 1, pe.COL_OUTLINE)

    # Symmetrical curved winged upper lashes (exact Bard/Chronomancer arch!)
    pe.put_px(out, lx - 1, ey,     pe.COL_OUTLINE)
    pe.put_px(out, lx,     ey - 1, pe.COL_OUTLINE)
    pe.put_px(out, lx + 1, ey - 1, pe.COL_SOFT_OUT)
    pe.put_px(out, rx,     ey - 1, pe.COL_SOFT_OUT)
    pe.put_px(out, rx + 1, ey - 1, pe.COL_OUTLINE)
    pe.put_px(out, rx + 2, ey,     pe.COL_OUTLINE)

    # Soft silver side-hair framing both outer cheeks
    pe.put_px(out, rx + 3, ey,     COL_SIL_MID)
    pe.put_px(out, rx + 4, ey,     pe.COL_OUTLINE)

    pe.put_px(out, lx - 1, ey + 1, COL_SIL_MID)
    pe.put_px(out, rx + 2, ey + 1, COL_SIL_MID)
    pe.put_px(out, rx + 3, ey + 1, COL_SIL_SH)
    pe.put_px(out, rx + 4, ey + 1, pe.COL_OUTLINE)

    # Crisp 2x2 violet 5번 eyes + warm skin nose bridge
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

    # Symmetrical pink blush + soft silver cheek frame
    pe.put_px(out, lx,     ey + 2, pe.COL_BLUSH)
    pe.put_px(out, rx + 1, ey + 2, pe.COL_BLUSH)
    pe.put_px(out, rx + 2, ey + 2, COL_SIL_SH)
    pe.put_px(out, rx + 3, ey + 2, COL_SIL_DK)
    pe.put_px(out, rx + 4, ey + 2, pe.COL_OUTLINE)

    # Clean 5px warm-skin chin row [lx .. rx] cleanly above her dark assassin collar!
    for x in range(lx, rx + 1):
        pe.put_px(out, x, ey + 3, pe.COL_SKIN_LT)
    pe.put_px(out, lx - 1, ey + 3, COL_SIL_SH)
    pe.put_px(out, rx + 1, ey + 3, COL_SIL_SH)
    pe.put_px(out, rx + 2, ey + 3, COL_SIL_DK)
    pe.put_px(out, rx + 3, ey + 3, pe.COL_OUTLINE)

    return out


def extract_canonical_dualblade_head(arr):
    """Extract canonical FR head patch (twin dark-purple/gold hair ornaments, silver bangs,
    Bard-style winged violet eyes, blush, 5px chin, right side-hair) anchored at (head_crown, h_right)."""
    info = find_dualblade_silver_head(arr)
    assert info is not None, "Could not locate canonical Dual-Blade head"
    head_crown, h_right, _ = info
    H, W = arr.shape[:2]

    dy_min, dy_max = -2, 12
    dx_min, dx_max = -15, 2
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
            # Leave lower-left flowing silver ponytail free (dy >= 10 and dx <= -11)
            if dy >= 10 and dx <= -11:
                continue
            patch[dy - dy_min, dx - dx_min] = arr[sy, sx]

    return patch, dy_min, dx_min


def apply_canonical_dualblade_head(arr, canon_patch, dy_min, dx_min, preserve_top_weapons=False):
    """Stamp canonical Bard-style FR head onto every 07_dual_blade FR frame, preserving
    flowing left ponytail and any raised overhead crossed daggers (e.g. 08_eternal_demise F2)."""
    out = arr.copy()
    info = find_dualblade_silver_head(out)
    if info is None:
        return out
    head_crown, h_right, _ = info
    H, W = out.shape[:2]
    ph, pw = canon_patch.shape[:2]

    # Optionally save raised overhead crossed daggers strictly ABOVE head_crown (y <= head_crown)
    saved_top = None
    if preserve_top_weapons:
        saved_top = np.zeros_like(out)
        top_lim = max(0, head_crown + 1)
        saved_top[:top_lim, :] = out[:top_lim, :]

    # Clear old forehead/face/right-cheek pixels inside canonical head zone
    for dy in range(-2, 13):
        ty = head_crown + dy
        if not (0 <= ty < H):
            continue
        for dx in range(-11, 3):
            tx = h_right + dx
            if not (0 <= tx < W):
                continue
            if dy >= 12 and (dx <= -9 or dx >= 1):
                continue
            out[ty, tx] = (0, 0, 0, 0)

    # Stamp canonical FR head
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

    if saved_top is not None:
        m_top = saved_top[:, :, 3] >= 128
        out[m_top] = saved_top[m_top]

    return out


def main():
    # target_h=36.0 locks 1:1 onto dual_blade's native NB3 pixel grid so her slim 1px neck,
    # twin gold chest filigree buttons, and purple-gold butterfly waist brooch stay razor-sharp!
    base_fr_raw = pe.extract_single_standing_base(RAW["base_fr"], PAL_07, CHAR_CFG["eye_top"], CHAR_CFG["eye_bot"], CHAR_CFG["hair_bang"], is_back=True, target_h=36.0)
    canon_fr_src = style_dualblade_face_bard_like(base_fr_raw)
    canon_fr, fr_dy_min, fr_dx_min = extract_canonical_dualblade_head(canon_fr_src)

    base_fr = apply_canonical_dualblade_head(base_fr_raw, canon_fr, fr_dy_min, fr_dx_min)
    base_br = pe.extract_single_standing_base(RAW["base_br"], PAL_07, CHAR_CFG["eye_top"], CHAR_CFG["eye_bot"], CHAR_CFG["hair_bang"], is_back=True, target_h=36.0)

    run_fr_raw = pe.extract_run_strip(RAW["run_fr"], PAL_07, CHAR_CFG["eye_top"], CHAR_CFG["eye_bot"], CHAR_CFG["hair_bang"], is_back=True)
    run_fr = [Image.fromarray(apply_canonical_dualblade_head(np.array(im), canon_fr, fr_dy_min, fr_dx_min), "RGBA") for im in run_fr_raw]
    run_br = pe.extract_run_strip(RAW["run_br"], PAL_07, CHAR_CFG["eye_top"], CHAR_CFG["eye_bot"], CHAR_CFG["hair_bang"], is_back=True)

    skills_results = []
    for sk in SKILLS:
        fr_b_raw = pe.extract_skill_strip(RAW[sk["fr_key"]], sk["rows"], sk["cols"], sk["recover_idx"], sk["lunge_x"], sk["jump_y"], PAL_07, CHAR_CFG["eye_top"], CHAR_CFG["eye_bot"], CHAR_CFG["hair_bang"], is_back=True)
        fr_b = [
            a if (sk["slug"] == "02_blackmoon_rip" and fi == 2) else apply_canonical_dualblade_head(
                a, canon_fr, fr_dy_min, fr_dx_min,
                preserve_top_weapons=(sk["slug"] == "08_eternal_demise" and fi in (1, 2)),
            )
            for fi, a in enumerate(fr_b_raw)
        ]
        br_b = pe.extract_skill_strip(RAW[sk["br_key"]], sk["rows"], sk["cols"], sk["recover_idx"], sk["lunge_x"], sk["jump_y"], PAL_07, CHAR_CFG["eye_top"], CHAR_CFG["eye_bot"], CHAR_CFG["hair_bang"], is_back=True)
        fr_v = [Image.fromarray(apply_trails_07(a, sk["slug"], fi, False), "RGBA") for fi, a in enumerate(fr_b)]
        br_v = [Image.fromarray(apply_trails_07(a, sk["slug"], fi, True), "RGBA") for fi, a in enumerate(br_b)]
        skills_results.append({
            "skill": sk,
            "fr_body": [Image.fromarray(a, "RGBA") for a in fr_b],
            "br_body": [Image.fromarray(a, "RGBA") for a in br_b],
            "fr_vfx": fr_v,
            "br_vfx": br_v,
        })

    info = pe.save_character_full_package(CHAR_CFG, base_fr, base_br, run_fr, run_br, skills_results, VFX_SPECS)
    print(f"=== 07_dual_blade COMPLETE === Preview: {info['preview']} | HTML: {info['html']} ({info['kb']:.1f} KB)")


if __name__ == "__main__":
    main()
