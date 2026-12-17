# -*- coding: utf-8 -*-
"""Build complete 37px Party8 package for 05_bard (음유시인 · Healer 2)."""
import os
import sys
import numpy as np
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import party8_engine as pe

PAL_05 = np.array([
    [33, 27, 43], [56, 46, 62],
    [42, 108, 62], [116, 198, 92],
    [82, 102, 72], [118, 140, 98], [156, 174, 126],
    [142, 98, 46], [198, 152, 68], [238, 198, 98], [254, 230, 152],
    [255, 212, 200], [242, 164, 154], [206, 118, 114], [158, 78, 82],
    [224, 184, 158], [248, 222, 198], [240, 174, 162],
    [138, 122, 128], [186, 172, 172], [224, 214, 204], [244, 238, 226], [252, 250, 244],
    [250, 248, 244],
], dtype=np.float32)

# Character-themed 2단계 클린 스테인드글라스 palette (Rose Blossom Pink + Warm Harp Gold + Sage Emerald!)
THEME_05 = {
    "rim":  np.array([33, 27, 43, 255], dtype=np.uint8),
    "core": np.array([255, 253, 244, 255], dtype=np.uint8),
    "pri":  np.array([252, 158, 192, 255], dtype=np.uint8),  # blossom rose pink
    "sec":  np.array([250, 216, 104, 255], dtype=np.uint8),  # golden harp melody
    "deep": np.array([204, 96, 134, 255], dtype=np.uint8),   # deep rose
    "rose": np.array([138, 226, 152, 255], dtype=np.uint8),  # spring emerald note
}

CHAR_CFG = {
    "slug": "05_bard",
    "ko": "음유시인",
    "en": "Bard",
    "role": "힐러/지원",
    "eye_top": (42, 108, 62, 255),
    "eye_bot": (116, 198, 92, 255),
    "hair_bang": (242, 164, 154, 255),
}

RAW = {
    "base_fr": os.path.join(pe.BRAIN_DIR, "bard_chibi_sprite_fr_v2_1797542233502.jpg"),
    "base_br": os.path.join(pe.BRAIN_DIR, "bard_back_right_37px_pixel_v2_1797542178559.jpg"),
    "run_fr":  os.path.join(pe.BRAIN_DIR, "bard_run_6f_sheet_v2_1797542348441.jpg"),
    "run_br":  os.path.join(pe.BRAIN_DIR, "bard_br_run_sheet_v3_1797542376696.jpg"),
    "s1_fr":   os.path.join(pe.BRAIN_DIR, "bard_staccato_6f_sheet_1797542400779.jpg"),
    "s1_br":   os.path.join(pe.BRAIN_DIR, "bard_back_right_staccato_6f_sheet_v2_1797542462024.jpg"),
    "s2_fr":   os.path.join(pe.BRAIN_DIR, "bard_healing_harp_serenade_sheet_v3_1797542489437.jpg"),
    "s2_br":   os.path.join(pe.BRAIN_DIR, "bard_back_right_harp_serenade_6frames_v2_1797542540741.jpg"),
    "s3_fr":   os.path.join(pe.BRAIN_DIR, "bard_piercing_treble_fr_sheet_v2_1797542561163.jpg"),
    "s3_br":   os.path.join(pe.BRAIN_DIR, "bard_back_right_piercing_treble_6f_1797542586589.jpg"),
    "s4_fr":   os.path.join(pe.BRAIN_DIR, "bard_dissonance_burst_sheet_v2_1797542628030.jpg"),
    "s4_br":   os.path.join(pe.BRAIN_DIR, "bard_back_right_dissonance_burst_6f_1797542642444.jpg"),
}

VFX_DIR = os.path.join(pe.LEGACY_ROOT, "05_bard", "Skills", "VFX")
VFX_SPECS = {
    "vfx_01_staccato_note":    {"path": os.path.join(VFX_DIR, "vfx_01_staccato_note", "vfx_01_staccato_note_Sheet.png"), "frames": 24, "fps": 24, "size": 96, "pivotX": 48, "pivotY": 48, "projFlyFrames": 8, "impactStart": 8, "speed": 210},
    "vfx_03_solo_melody":      {"path": os.path.join(VFX_DIR, "vfx_03_solo_melody", "vfx_03_solo_melody_Sheet.png"), "frames": 24, "fps": 24, "size": 96, "pivotX": 48, "pivotY": 72},
    "vfx_02_piercing_treble":  {"path": os.path.join(VFX_DIR, "vfx_02_piercing_treble", "vfx_02_piercing_treble_Sheet.png"), "frames": 24, "fps": 24, "size": 96, "pivotX": 48, "pivotY": 48, "projFlyFrames": 8, "impactStart": 8, "speed": 240},
    "vfx_05_dissonance_burst": {"path": os.path.join(VFX_DIR, "vfx_05_dissonance_burst", "vfx_05_dissonance_burst_Sheet.png"), "frames": 24, "fps": 24, "size": 96, "pivotX": 48, "pivotY": 66, "impactTriggerFrame": 4},
}

SKILLS = [
    dict(
        slug="01_staccato_note", key="1", ko="스타카토", en="Staccato Note",
        fps=12.0, hit_frame=2, vfx_id="vfx_01_staccato_note", vfx_mode="projectile",
        rows=1, cols=6, recover_idx=5,
        phases=["F0 Ready", "F1 Draw", "F2 Pluck!", "F3 Flick", "F4 Return", "F5 Recover"],
        lunge_x=[0, 0, 1, 1, 0, 0], jump_y=[0, 0, 0, 0, 0, 0],
        fr_key="s1_fr", br_key="s1_br",
    ),
    dict(
        slug="02_solo_melody", key="2", ko="독주 선율", en="Solo Melody",
        fps=12.0, hit_frame=2, vfx_id="vfx_03_solo_melody", vfx_mode="self_feet",
        rows=1, cols=6, recover_idx=5,
        phases=["F0 Cradle", "F1 Lift", "F2 Strum!", "F3 Sway", "F4 Settle", "F5 Recover"],
        lunge_x=[0, 0, 0, 0, 0, 0], jump_y=[0, 0, 0, 0, 0, 0],
        fr_key="s2_fr", br_key="s2_br",
    ),
    dict(
        slug="03_piercing_treble", key="3", ko="천상의 관통음", en="Piercing Treble",
        fps=12.0, hit_frame=2, vfx_id="vfx_02_piercing_treble", vfx_mode="projectile",
        rows=1, cols=6, recover_idx=5,
        phases=["F0 Brace", "F1 Draw", "F2 Release!", "F3 Hold", "F4 Lower", "F5 Recover"],
        lunge_x=[0, -1, 2, 2, 1, 0], jump_y=[0, 0, 0, 0, 0, 0],
        fr_key="s3_fr", br_key="s3_br",
    ),
    dict(
        slug="04_dissonance_burst", key="4", ko="불협화음", en="Dissonance Burst",
        fps=12.0, hit_frame=2, vfx_id="vfx_05_dissonance_burst", vfx_mode="ranged_summon",
        rows=1, cols=6, recover_idx=5,
        phases=["F0 Coil", "F1 Lift", "F2 Chord Slam!", "F3 Reverb", "F4 Rise", "F5 Recover"],
        lunge_x=[0, 0, 1, 1, 0, 0], jump_y=[0, 0, 0, 0, 0, 0],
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


def apply_trails_05(arr, slug, fi, is_back):
    under = np.zeros_like(arr)
    over = np.zeros_like(arr)
    rx, ry = measure_right_tip(arr)

    if slug == "01_staccato_note":
        if fi == 2:
            pe.draw_sg_arc(over, rx + 2, ry, 5, 11, -72, 72, thick=2.6, primary="pri", add_rim=True, theme=THEME_05)
            pe.draw_star_glint(over, rx + 2, ry, radius=3, theme=THEME_05)
        elif fi == 3:
            pe.draw_sg_arc(over, rx + 4, ry, 6, 12, -55, 55, thick=1.4, primary="sec", add_rim=False, fade=True, theme=THEME_05)

    elif slug == "02_solo_melody":
        if fi == 2:
            # Melodic rose-gold restorative wave ring around her boots + floating harp sparkles!
            pe.draw_sg_arc(under, 48, 76, 18, 5, -180, 180, thick=2.2, primary="pri", add_rim=True, theme=THEME_05)
            pe.draw_sg_arc(over, rx - 4, ry, 10, 12, -62, 58, thick=2.2, primary="sec", add_rim=True, theme=THEME_05)
            pe.draw_star_glint(over, rx + 2, ry - 6, radius=2, theme=THEME_05)
            pe.draw_star_glint(over, 36, 44, radius=2, theme=THEME_05)
        elif fi == 3:
            pe.draw_sg_arc(under, 48, 76, 22, 6, -180, 180, thick=1.4, primary="sec", add_rim=False, fade=True, theme=THEME_05)

    elif slug == "03_piercing_treble":
        if fi == 1:
            pe.draw_star_glint(over, rx, ry - 4, radius=3, theme=THEME_05)
        elif fi == 2:
            pe.draw_sg_arc(over, rx + 2, ry, 5, 13, -180, 180, thick=2.2, primary="sec", add_rim=True, theme=THEME_05)
            pe.draw_sg_line(over, rx + 2, ry, min(92, rx + 17), ry, half_w=2.0, primary="pri", add_rim=True, theme=THEME_05)
            pe.draw_star_glint(over, rx + 3, ry, radius=3, theme=THEME_05)
        elif fi == 3:
            pe.draw_sg_arc(over, rx + 4, ry, 6, 14, -180, 180, thick=1.4, primary="pri", add_rim=False, fade=True, theme=THEME_05)

    elif slug == "04_dissonance_burst":
        if fi == 1:
            pe.draw_star_glint(over, 50, 34, radius=3, theme=THEME_05)
        elif fi == 2:
            pe.draw_sg_arc(under, 50, 76, 18, 5, -180, 180, thick=2.2, primary="pri", add_rim=True, theme=THEME_05)
            pe.draw_sg_arc(over, 50, 56, 21, 18, -68, 58, thick=3.2, primary="sec", add_rim=True, theme=THEME_05)
            pe.draw_star_glint(over, rx + 2, ry, radius=3, theme=THEME_05)
        elif fi == 3:
            pe.draw_sg_arc(under, 50, 76, 22, 6, -180, 180, thick=1.4, primary="sec", add_rim=False, fade=True, theme=THEME_05)

    return pe.composite_layers(under, arr, over)


def main():
    base_fr = pe.extract_single_standing_base(RAW["base_fr"], PAL_05, CHAR_CFG["eye_top"], CHAR_CFG["eye_bot"], CHAR_CFG["hair_bang"], is_back=False)
    base_br = pe.extract_single_standing_base(RAW["base_br"], PAL_05, CHAR_CFG["eye_top"], CHAR_CFG["eye_bot"], CHAR_CFG["hair_bang"], is_back=True)
    run_fr = pe.extract_run_strip(RAW["run_fr"], PAL_05, CHAR_CFG["eye_top"], CHAR_CFG["eye_bot"], CHAR_CFG["hair_bang"], is_back=False)
    run_br = pe.extract_run_strip(RAW["run_br"], PAL_05, CHAR_CFG["eye_top"], CHAR_CFG["eye_bot"], CHAR_CFG["hair_bang"], is_back=True)

    skills_results = []
    for sk in SKILLS:
        fr_b = pe.extract_skill_strip(RAW[sk["fr_key"]], sk["rows"], sk["cols"], sk["recover_idx"], sk["lunge_x"], sk["jump_y"], PAL_05, CHAR_CFG["eye_top"], CHAR_CFG["eye_bot"], CHAR_CFG["hair_bang"], is_back=False)
        br_b = pe.extract_skill_strip(RAW[sk["br_key"]], sk["rows"], sk["cols"], sk["recover_idx"], sk["lunge_x"], sk["jump_y"], PAL_05, CHAR_CFG["eye_top"], CHAR_CFG["eye_bot"], CHAR_CFG["hair_bang"], is_back=True)
        fr_v = [Image.fromarray(apply_trails_05(a, sk["slug"], fi, False), "RGBA") for fi, a in enumerate(fr_b)]
        br_v = [Image.fromarray(apply_trails_05(a, sk["slug"], fi, True), "RGBA") for fi, a in enumerate(br_b)]
        skills_results.append({
            "skill": sk,
            "fr_body": [Image.fromarray(a, "RGBA") for a in fr_b],
            "br_body": [Image.fromarray(a, "RGBA") for a in br_b],
            "fr_vfx": fr_v,
            "br_vfx": br_v,
        })

    info = pe.save_character_full_package(CHAR_CFG, base_fr, base_br, run_fr, run_br, skills_results, VFX_SPECS)
    print(f"=== 05_bard COMPLETE === Preview: {info['preview']} | HTML: {info['html']} ({info['kb']:.1f} KB)")


if __name__ == "__main__":
    main()
