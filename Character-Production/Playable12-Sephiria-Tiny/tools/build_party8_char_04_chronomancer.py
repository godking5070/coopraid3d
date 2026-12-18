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
}

VFX_DIR = os.path.join(pe.LEGACY_ROOT, "04_chronomancer", "Skills", "VFX")
VFX_SPECS = {
    "vfx_01_worldtree_echo": {"path": os.path.join(VFX_DIR, "vfx_01_worldtree_echo", "vfx_01_worldtree_echo_Sheet.png"), "frames": 24, "fps": 24, "size": 96, "pivotX": 48, "pivotY": 66, "impactTriggerFrame": 5},
    "vfx_02_sprout_bloom":   {"path": os.path.join(VFX_DIR, "vfx_02_sprout_bloom", "vfx_02_sprout_bloom_Sheet.png"), "frames": 24, "fps": 24, "size": 96, "pivotX": 48, "pivotY": 72},
    "vfx_05_thorn_vine":     {"path": os.path.join(VFX_DIR, "vfx_05_thorn_vine", "vfx_05_thorn_vine_Sheet.png"), "frames": 24, "fps": 24, "size": 96, "pivotX": 48, "pivotY": 72, "impactTriggerFrame": 5},
    "vfx_03_forest_pulse":   {"path": os.path.join(VFX_DIR, "vfx_03_forest_pulse", "vfx_03_forest_pulse_Sheet.png"), "frames": 24, "fps": 24, "size": 96, "pivotX": 48, "pivotY": 72},
}

SKILLS = [
    dict(
        slug="01_worldtree_echo", key="1", ko="세계수의 울림", en="Worldtree Echo",
        fps=12.0, hit_frame=2, vfx_id="vfx_01_worldtree_echo", vfx_mode="ranged_summon",
        rows=1, cols=6, recover_idx=5,
        phases=["F0 Gather", "F1 Channel", "F2 Echo Cast!", "F3 Hold", "F4 Draw", "F5 Recover"],
        lunge_x=[0, 0, 1, 1, 0, 0], jump_y=[0, 0, 0, 0, 0, 0],
        fr_key="s1_fr", br_key="s1_br",
    ),
    dict(
        slug="02_life_sprout", key="2", ko="생명의 새싹", en="Life Sprout",
        fps=12.0, hit_frame=2, vfx_id="vfx_02_sprout_bloom", vfx_mode="self_feet",
        rows=1, cols=6, recover_idx=5,
        phases=["F0 Prayer", "F1 Focus", "F2 Bloom!", "F3 Blessing", "F4 Lower", "F5 Recover"],
        lunge_x=[0, 0, 0, 0, 0, 0], jump_y=[0, 0, 0, 0, 0, 0],
        fr_key="s2_fr", br_key="s2_br",
    ),
    dict(
        slug="03_thorn_vine", key="3", ko="가시덩굴", en="Thorn Vine",
        fps=12.0, hit_frame=2, vfx_id="vfx_05_thorn_vine", vfx_mode="ranged_summon",
        rows=1, cols=6, recover_idx=5,
        phases=["F0 Ready", "F1 Windup", "F2 Bind Sweep!", "F3 Hold", "F4 Rise", "F5 Recover"],
        lunge_x=[0, 0, 1, 1, 0, 0], jump_y=[0, 0, 0, 0, 0, 0],
        fr_key="s3_fr", br_key="s3_br",
    ),
    dict(
        slug="04_forest_pulse", key="4", ko="숲의 맥박", en="Forest Pulse",
        fps=12.0, hit_frame=2, vfx_id="vfx_03_forest_pulse", vfx_mode="self_feet",
        rows=1, cols=6, recover_idx=5,
        phases=["F0 Ready", "F1 Lift", "F2 Sky Pulse!", "F3 Hold", "F4 Lower", "F5 Recover"],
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

    return pe.composite_layers(under, arr, over)


def main():
    base_fr = pe.extract_single_standing_base(RAW["base_fr"], PAL_04, CHAR_CFG["eye_top"], CHAR_CFG["eye_bot"], CHAR_CFG["hair_bang"], is_back=False)
    base_br = pe.extract_single_standing_base(RAW["base_br"], PAL_04, CHAR_CFG["eye_top"], CHAR_CFG["eye_bot"], CHAR_CFG["hair_bang"], is_back=True)
    run_fr = pe.extract_run_strip(RAW["run_fr"], PAL_04, CHAR_CFG["eye_top"], CHAR_CFG["eye_bot"], CHAR_CFG["hair_bang"], is_back=False)
    run_br = pe.extract_run_strip(RAW["run_br"], PAL_04, CHAR_CFG["eye_top"], CHAR_CFG["eye_bot"], CHAR_CFG["hair_bang"], is_back=True)

    skills_results = []
    for sk in SKILLS:
        fr_b = pe.extract_skill_strip(RAW[sk["fr_key"]], sk["rows"], sk["cols"], sk["recover_idx"], sk["lunge_x"], sk["jump_y"], PAL_04, CHAR_CFG["eye_top"], CHAR_CFG["eye_bot"], CHAR_CFG["hair_bang"], is_back=False)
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
