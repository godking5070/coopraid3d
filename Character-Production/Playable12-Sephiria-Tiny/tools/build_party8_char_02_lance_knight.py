# -*- coding: utf-8 -*-
"""Build complete 37px Party8 package for 02_lance_knight (랜스 창기사 · Tank +1)."""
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
        if fi == 1:
            pe.draw_sg_arc(over, 50, 56, 22, 20, -68, 48, thick=3.4, primary="pri", add_rim=True, theme=THEME_02)
            pe.draw_star_glint(over, rx, ry, radius=2, theme=THEME_02)
        elif fi == 2:
            pe.draw_star_glint(over, tx, ty, radius=3, theme=THEME_02)
        elif fi == 3:
            pe.draw_sg_arc(over, 48, 52, 27, 25, -108, 36, thick=4.0, primary="pri", add_rim=True, theme=THEME_02)
            pe.draw_star_glint(over, rx, ry, radius=2, theme=THEME_02)
        elif fi == 4:
            # Ground blast ring under hero + crisp scatter fan ahead of slammed lance tip!
            gx = min(76, max(58, rx))
            pe.draw_sg_arc(under, gx - 2, 75, 19, 5, -180, 180, thick=2.4, primary="sec", add_rim=True, theme=THEME_02)
            pe.draw_sg_arc(over, gx - 10, ry - 4, 15, 13, -54, 48, thick=3.4, primary="pri", add_rim=True, theme=THEME_02)
            pe.draw_star_glint(over, rx, ry, radius=3, theme=THEME_02)
        elif fi == 5:
            gx = min(76, max(58, rx))
            pe.draw_sg_arc(under, gx - 2, 75, 22, 6, -180, 180, thick=1.5, primary="pri", add_rim=False, fade=True, theme=THEME_02)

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
    run_br = pe.extract_run_strip(RAW["run_br"], PAL_02, CHAR_CFG["eye_top"], CHAR_CFG["eye_bot"], CHAR_CFG["hair_bang"], is_back=True)

    skills_results = []
    for sk in SKILLS:
        fr_b = pe.extract_skill_strip(RAW[sk["fr_key"]], sk["rows"], sk["cols"], sk["recover_idx"], sk["lunge_x"], sk["jump_y"], PAL_02, CHAR_CFG["eye_top"], CHAR_CFG["eye_bot"], CHAR_CFG["hair_bang"], is_back=False)
        br_b = pe.extract_skill_strip(RAW[sk["br_key"]], sk["rows"], sk["cols"], sk["recover_idx"], sk["lunge_x"], sk["jump_y"], PAL_02, CHAR_CFG["eye_top"], CHAR_CFG["eye_bot"], CHAR_CFG["hair_bang"], is_back=True)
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
