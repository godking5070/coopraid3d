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
}

VFX_DIR = os.path.join(pe.LEGACY_ROOT, "07_dual_blade", "Skills", "VFX")
VFX_SPECS = {
    "vfx_03_shatter_rend":   {"path": os.path.join(VFX_DIR, "vfx_03_shatter_rend", "vfx_03_shatter_rend_Sheet.png"), "frames": 24, "fps": 24, "size": 96, "pivotX": 48, "pivotY": 56},
    "vfx_01_blackmoon_x":    {"path": os.path.join(VFX_DIR, "vfx_01_blackmoon_x", "vfx_01_blackmoon_x_Sheet.png"), "frames": 24, "fps": 24, "size": 96, "pivotX": 48, "pivotY": 54},
    "vfx_02_kunai_throw":    {"path": os.path.join(VFX_DIR, "vfx_02_kunai_throw", "vfx_02_kunai_throw_Sheet.png"), "frames": 24, "fps": 24, "size": 96, "pivotX": 48, "pivotY": 48, "projFlyFrames": 8, "impactStart": 8, "speed": 265},
    "vfx_04_shadow_counter": {"path": os.path.join(VFX_DIR, "vfx_04_shadow_counter", "vfx_04_shadow_counter_Sheet.png"), "frames": 24, "fps": 24, "size": 96, "pivotX": 48, "pivotY": 56},
}

SKILLS = [
    dict(
        slug="01_shadow_slash", key="1", ko="그림자 베기", en="Shadow Slash",
        fps=12.0, hit_frame=2, vfx_id="vfx_03_shatter_rend", vfx_mode="target_hitbox",
        rows=1, cols=6, recover_idx=5,
        phases=["F0 Coil", "F1 Slash 1", "F2 Cross Rip!", "F3 Follow", "F4 Rise", "F5 Recover"],
        lunge_x=[0, 2, 4, 3, 1, 0], jump_y=[0, 0, 0, 0, 0, 0],
        fr_key="s1_fr", br_key="s1_br",
    ),
    dict(
        slug="02_blackmoon_rip", key="2", ko="흑월 절개", en="Blackmoon Rip",
        fps=12.0, hit_frame=4, vfx_id="vfx_01_blackmoon_x", vfx_mode="target_hitbox",
        air_frames=[2, 3],
        rows=2, cols=4, recover_idx=7,
        phases=["F0 Crouch", "F1 Spring", "F2 Air Apex!", "F3 Dive", "F4 Blackmoon X!", "F5 Low Hold", "F6 Rise", "F7 Recover"],
        lunge_x=[0, 1, 2, 3, 5, 4, 1, 0], jump_y=[0, -4, -9, -5, 0, 0, 0, 0],
        fr_key="s2_fr", br_key="s2_br",
    ),
    dict(
        slug="03_kunai_throw", key="3", ko="비수 투척술", en="Kunai Throw",
        fps=12.0, hit_frame=2, vfx_id="vfx_02_kunai_throw", vfx_mode="projectile",
        rows=1, cols=6, recover_idx=5,
        phases=["F0 Draw", "F1 Aim", "F2 Snap Throw!", "F3 Follow", "F4 Ready", "F5 Recover"],
        lunge_x=[-1, -1, 2, 2, 0, 0], jump_y=[0, 0, 0, 0, 0, 0],
        fr_key="s3_fr", br_key="s3_br",
    ),
    dict(
        slug="04_shadow_reversal", key="4", ko="그림자 반전", en="Shadow Reversal",
        fps=12.0, hit_frame=2, vfx_id="vfx_04_shadow_counter", vfx_mode="target_hitbox",
        rows=1, cols=6, recover_idx=5,
        phases=["F0 X-Guard", "F1 Parry!", "F2 Counter Burst!", "F3 Follow", "F4 Settle", "F5 Recover"],
        lunge_x=[0, -1, 3, 2, 1, 0], jump_y=[0, 0, 0, 0, 0, 0],
        fr_key="s4_fr", br_key="s4_br",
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

    return pe.composite_layers(under, arr, over)


def main():
    # target_h=36.0 locks 1:1 onto dual_blade's native NB3 pixel grid so her slim 1px neck,
    # twin gold chest filigree buttons, and purple-gold butterfly waist brooch stay razor-sharp!
    base_fr = pe.extract_single_standing_base(RAW["base_fr"], PAL_07, CHAR_CFG["eye_top"], CHAR_CFG["eye_bot"], CHAR_CFG["hair_bang"], is_back=False, target_h=36.0)
    base_br = pe.extract_single_standing_base(RAW["base_br"], PAL_07, CHAR_CFG["eye_top"], CHAR_CFG["eye_bot"], CHAR_CFG["hair_bang"], is_back=True, target_h=36.0)
    run_fr = pe.extract_run_strip(RAW["run_fr"], PAL_07, CHAR_CFG["eye_top"], CHAR_CFG["eye_bot"], CHAR_CFG["hair_bang"], is_back=False)
    run_br = pe.extract_run_strip(RAW["run_br"], PAL_07, CHAR_CFG["eye_top"], CHAR_CFG["eye_bot"], CHAR_CFG["hair_bang"], is_back=True)

    skills_results = []
    for sk in SKILLS:
        fr_b = pe.extract_skill_strip(RAW[sk["fr_key"]], sk["rows"], sk["cols"], sk["recover_idx"], sk["lunge_x"], sk["jump_y"], PAL_07, CHAR_CFG["eye_top"], CHAR_CFG["eye_bot"], CHAR_CFG["hair_bang"], is_back=False)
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
