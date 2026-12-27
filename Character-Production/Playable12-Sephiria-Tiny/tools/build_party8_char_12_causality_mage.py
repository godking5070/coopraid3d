# -*- coding: utf-8 -*-
"""Build complete 37px Party8 package for 12_causality_mage (인과술사 · Caster 2)."""
import os
import sys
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
}

VFX_DIR = os.path.join(pe.LEGACY_ROOT, "12_causality_mage", "Skills", "VFX")
VFX_SPECS = {
    "vfx_01_glass_shard":      {"path": os.path.join(VFX_DIR, "vfx_01_glass_shard", "vfx_01_glass_shard_Sheet.png"), "frames": 24, "fps": 24, "size": 96, "pivotX": 48, "pivotY": 48, "projFlyFrames": 8, "impactStart": 8, "speed": 235},
    "vfx_03_phantom_scythe_x": {"path": os.path.join(VFX_DIR, "vfx_03_phantom_scythe_x", "vfx_03_phantom_scythe_x_Sheet.png"), "frames": 24, "fps": 24, "size": 96, "pivotX": 48, "pivotY": 54},
    "vfx_04_crystal_shatter":  {"path": os.path.join(VFX_DIR, "vfx_04_crystal_shatter", "vfx_04_crystal_shatter_Sheet.png"), "frames": 24, "fps": 24, "size": 96, "pivotX": 48, "pivotY": 62, "impactTriggerFrame": 6},
    "vfx_05_mirror_counter":   {"path": os.path.join(VFX_DIR, "vfx_05_mirror_counter", "vfx_05_mirror_counter_Sheet.png"), "frames": 24, "fps": 24, "size": 96, "pivotX": 48, "pivotY": 72},
}

SKILLS = [
    dict(
        slug="01_glass_shard", key="1", ko="유리 파편", en="Glass Shard",
        fps=12.0, hit_frame=2, vfx_id="vfx_01_glass_shard", vfx_mode="projectile",
        rows=1, cols=6, recover_idx=5,
        phases=["F0 Draw", "F1 Aim", "F2 Flick!", "F3 Hold", "F4 Ease", "F5 Recover"],
        lunge_x=[0, -1, 1, 1, 0, 0], jump_y=[0, 0, 0, 0, 0, 0],
        fr_key="s1_fr", br_key="s1_br",
    ),
    dict(
        slug="02_phantom_scythe", key="2", ko="환영 대낫", en="Phantom Scythe",
        fps=12.0, hit_frame=3, vfx_id="vfx_03_phantom_scythe_x", vfx_mode="target_hitbox",
        rows=2, cols=4, recover_idx=7,
        phases=["F0 Summon", "F1 Backswing", "F2 Apex", "F3 Reap Cleave!", "F4 Follow", "F5 Rebound", "F6 Dismiss", "F7 Recover"],
        lunge_x=[0, -1, 0, 3, 2, 1, 0, 0], jump_y=[0, 0, 0, 0, 0, 0, 0, 0],
        fr_key="s2_fr", br_key="s2_br",
    ),
    dict(
        slug="03_crystal_break", key="3", ko="결정 파쇄", en="Crystal Break",
        fps=12.0, hit_frame=2, vfx_id="vfx_04_crystal_shatter", vfx_mode="ranged_summon",
        rows=1, cols=6, recover_idx=5,
        phases=["F0 Gather", "F1 Rise", "F2 Snap!", "F3 Poise", "F4 Settle", "F5 Recover"],
        lunge_x=[0, 0, 1, 1, 0, 0], jump_y=[0, 0, 0, 0, 0, 0],
        fr_key="s3_fr", br_key="s3_br",
    ),
    dict(
        slug="04_mirror_wall", key="4", ko="반사의 거울벽", en="Mirror Wall",
        fps=12.0, hit_frame=2, vfx_id="vfx_05_mirror_counter", vfx_mode="self_feet",
        rows=1, cols=6, recover_idx=5,
        phases=["F0 Guard", "F1 Brace", "F2 Cube Wall!", "F3 Hold", "F4 Release", "F5 Recover"],
        lunge_x=[0, 0, 0, 0, 0, 0], jump_y=[0, 0, 0, 0, 0, 0],
        fr_key="s4_fr", br_key="s4_br",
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

    elif slug == "02_phantom_scythe":
        if fi == 2:
            pe.draw_star_glint(over, min(90, tx + 4), max(10, ty + 2), radius=3, theme=THEME_12)
        elif fi == 3:
            # Wide sweeping stained-glass phantom scythe reaping arc hugging the crystal blade tip!
            cx = 50
            cy = 55
            rad_x = max(20, min(32, (rx - cx) + 5))
            pe.draw_sg_arc(over, cx, cy, rad_x, 22, -98, 46, thick=4.0, primary="pri", add_rim=True, theme=THEME_12)
            pe.draw_star_glint(over, min(91, rx + 1), min(86, ry), radius=3, theme=THEME_12)
        elif fi == 4:
            cx = 50
            cy = 58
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
            # Self-centered clockwork mirror floor ring + twin prism glints flanking self!
            pe.draw_sg_arc(under, 48, 76, 20, 5, -180, 180, thick=2.2, primary="sec", add_rim=True, theme=THEME_12)
            pe.draw_star_glint(over, 28, 54, radius=3, theme=THEME_12)
            pe.draw_star_glint(over, 68, 54, radius=3, theme=THEME_12)
        elif fi == 3:
            pe.draw_sg_arc(under, 48, 76, 22, 6, -180, 180, thick=1.4, primary="pri", add_rim=False, fade=True, theme=THEME_12)

    return pe.composite_layers(under, arr, over)


def main():
    # 12_causality_mage has a floating golden halo above her crown, so target_h=39.0 locks her
    # eyes, chin, and standing body to the exact same height as Guardian (37px + 2px halo crown)!
    base_fr = pe.extract_single_standing_base(RAW["base_fr"], PAL_12, CHAR_CFG["eye_top"], CHAR_CFG["eye_bot"], CHAR_CFG["hair_bang"], is_back=False, target_h=39.0)
    base_br = pe.extract_single_standing_base(RAW["base_br"], PAL_12, CHAR_CFG["eye_top"], CHAR_CFG["eye_bot"], CHAR_CFG["hair_bang"], is_back=True, target_h=39.0)
    run_fr = pe.extract_run_strip(RAW["run_fr"], PAL_12, CHAR_CFG["eye_top"], CHAR_CFG["eye_bot"], CHAR_CFG["hair_bang"], is_back=False, target_h=39.0)
    run_br = pe.extract_run_strip(RAW["run_br"], PAL_12, CHAR_CFG["eye_top"], CHAR_CFG["eye_bot"], CHAR_CFG["hair_bang"], is_back=True, target_h=39.0)

    skills_results = []
    for sk in SKILLS:
        fr_b = pe.extract_skill_strip(RAW[sk["fr_key"]], sk["rows"], sk["cols"], sk["recover_idx"], sk["lunge_x"], sk["jump_y"], PAL_12, CHAR_CFG["eye_top"], CHAR_CFG["eye_bot"], CHAR_CFG["hair_bang"], is_back=False, target_h=39.0)
        br_b = pe.extract_skill_strip(RAW[sk["br_key"]], sk["rows"], sk["cols"], sk["recover_idx"], sk["lunge_x"], sk["jump_y"], PAL_12, CHAR_CFG["eye_top"], CHAR_CFG["eye_bot"], CHAR_CFG["hair_bang"], is_back=True, target_h=39.0)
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
