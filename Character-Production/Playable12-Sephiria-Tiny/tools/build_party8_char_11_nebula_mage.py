# -*- coding: utf-8 -*-
"""Build complete 37px Party8 package for 11_nebula_mage (성운술사 · Caster 1)."""
import os
import sys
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
}

VFX_DIR = os.path.join(pe.LEGACY_ROOT, "11_nebula_mage", "Skills", "VFX")
VFX_SPECS = {
    "vfx_01_stardust_orb":    {"path": os.path.join(VFX_DIR, "vfx_01_stardust_orb", "vfx_01_stardust_orb_Sheet.png"), "frames": 24, "fps": 24, "size": 96, "pivotX": 48, "pivotY": 48, "projFlyFrames": 8, "impactStart": 8, "speed": 215},
    "vfx_03_stellar_pierce":  {"path": os.path.join(VFX_DIR, "vfx_03_stellar_pierce", "vfx_03_stellar_pierce_Sheet.png"), "frames": 24, "fps": 24, "size": 96, "pivotX": 48, "pivotY": 48, "projFlyFrames": 8, "impactStart": 8, "speed": 250},
    "vfx_05_nebula_collapse": {"path": os.path.join(VFX_DIR, "vfx_05_nebula_collapse", "vfx_05_nebula_collapse_Sheet.png"), "frames": 24, "fps": 24, "size": 96, "pivotX": 48, "pivotY": 66, "impactTriggerFrame": 6},
    "vfx_04_gravity_wave":    {"path": os.path.join(VFX_DIR, "vfx_04_gravity_wave", "vfx_04_gravity_wave_Sheet.png"), "frames": 24, "fps": 24, "size": 96, "pivotX": 48, "pivotY": 72},
}

SKILLS = [
    dict(
        slug="01_stardust_orb", key="1", ko="별가루", en="Stardust Orb",
        fps=12.0, hit_frame=2, vfx_id="vfx_01_stardust_orb", vfx_mode="projectile",
        rows=1, cols=6, recover_idx=5,
        phases=["F0 Gather", "F1 Channel", "F2 Cast!", "F3 Hold", "F4 Draw", "F5 Recover"],
        lunge_x=[0, 0, 1, 1, 0, 0], jump_y=[0, 0, 0, 0, 0, 0],
        fr_key="s1_fr", br_key="s1_br",
    ),
    dict(
        slug="02_stellar_pierce", key="2", ko="항성 관통", en="Stellar Pierce",
        fps=12.0, hit_frame=2, vfx_id="vfx_03_stellar_pierce", vfx_mode="projectile",
        rows=1, cols=6, recover_idx=5,
        phases=["F0 Focus", "F1 Charge", "F2 Beam Fire!", "F3 Recoil", "F4 Ease", "F5 Recover"],
        lunge_x=[0, -1, 1, 1, 0, 0], jump_y=[0, 0, 0, 0, 0, 0],
        fr_key="s2_fr", br_key="s2_br",
    ),
    dict(
        slug="03_nebula_collapse", key="3", ko="성운 붕괴", en="Nebula Collapse",
        fps=12.0, hit_frame=4, vfx_id="vfx_05_nebula_collapse", vfx_mode="ranged_summon",
        air_frames=[2, 3],
        rows=2, cols=4, recover_idx=7,
        phases=["F0 Focus", "F1 Lift", "F2 Levitate!", "F3 Apex", "F4 Collapse!", "F5 Hold", "F6 Rise", "F7 Recover"],
        lunge_x=[0, 0, 0, 0, 2, 1, 0, 0], jump_y=[0, -2, -6, -6, 0, 0, 0, 0],
        fr_key="s3_fr", br_key="s3_br",
    ),
    dict(
        slug="04_gravity_reverse", key="4", ko="중력 반전", en="Gravity Reverse",
        fps=12.0, hit_frame=1, vfx_id="vfx_04_gravity_wave", vfx_mode="self_feet",
        rows=1, cols=6, recover_idx=5,
        phases=["F0 Pull In", "F1 Reverse!", "F2 Hold", "F3 Settle", "F4 Draw", "F5 Recover"],
        lunge_x=[0, 0, 0, 0, 0, 0], jump_y=[0, 0, 0, 0, 0, 0],
        fr_key="s4_fr", br_key=None,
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


def apply_trails_11(arr, slug, fi, is_back):
    under = np.zeros_like(arr)
    over = np.zeros_like(arr)
    rx, ry = measure_right_tip(arr)
    tx, ty = measure_top_tip(arr)

    if slug == "01_stardust_orb":
        if fi == 2:
            pe.draw_sg_arc(over, rx + 2, ry, 5, 11, -180, 180, thick=2.0, primary="sec", add_rim=True, theme=THEME_11)
            pe.draw_star_glint(over, rx + 2, ry, radius=3, theme=THEME_11)
        elif fi == 3:
            pe.draw_sg_arc(over, rx + 4, ry, 6, 12, -180, 180, thick=1.3, primary="pri", add_rim=False, fade=True, theme=THEME_11)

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
            # Floating star-portal halo above overhead astrolabe + subtle cosmic ring under levitating boots!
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
            # Dual concentric cosmic gravity repulsion rings!
            pe.draw_sg_arc(under, 48, 76, 21, 6, -180, 180, thick=2.4, primary="pri", add_rim=True, theme=THEME_11)
            pe.draw_sg_arc(over, 48, 56, 24, 20, -180, 180, thick=2.2, primary="sec", add_rim=True, theme=THEME_11)
            pe.draw_star_glint(over, 24, 56, radius=2, theme=THEME_11)
            pe.draw_star_glint(over, 72, 56, radius=2, theme=THEME_11)
        elif fi == 2:
            pe.draw_sg_arc(under, 48, 76, 24, 6, -180, 180, thick=1.5, primary="sec", add_rim=False, fade=True, theme=THEME_11)
            pe.draw_sg_arc(over, 48, 56, 27, 22, -180, 180, thick=1.4, primary="pri", add_rim=False, fade=True, theme=THEME_11)

    return pe.composite_layers(under, arr, over)


def main():
    base_fr = pe.extract_single_standing_base(RAW["base_fr"], PAL_11, CHAR_CFG["eye_top"], CHAR_CFG["eye_bot"], CHAR_CFG["hair_bang"], is_back=False)
    base_br = pe.extract_single_standing_base(RAW["base_br"], PAL_11, CHAR_CFG["eye_top"], CHAR_CFG["eye_bot"], CHAR_CFG["hair_bang"], is_back=True)
    run_fr = pe.extract_run_strip(RAW["run_fr"], PAL_11, CHAR_CFG["eye_top"], CHAR_CFG["eye_bot"], CHAR_CFG["hair_bang"], is_back=False)
    run_br = pe.extract_run_strip(RAW["run_br"], PAL_11, CHAR_CFG["eye_top"], CHAR_CFG["eye_bot"], CHAR_CFG["hair_bang"], is_back=True)

    # Extract S1..S3 first so S4 BR can cleanly compose from S1/S3 authentic NB3 BR poses!
    extracted = {}
    for sk in SKILLS:
        fr_b = pe.extract_skill_strip(RAW[sk["fr_key"]], sk["rows"], sk["cols"], sk["recover_idx"], sk["lunge_x"], sk["jump_y"], PAL_11, CHAR_CFG["eye_top"], CHAR_CFG["eye_bot"], CHAR_CFG["hair_bang"], is_back=False)
        if sk["br_key"] is not None:
            br_b = pe.extract_skill_strip(RAW[sk["br_key"]], sk["rows"], sk["cols"], sk["recover_idx"], sk["lunge_x"], sk["jump_y"], PAL_11, CHAR_CFG["eye_top"], CHAR_CFG["eye_bot"], CHAR_CFG["hair_bang"], is_back=True)
        else:
            br_b = None
        extracted[sk["slug"]] = (fr_b, br_b)

    # Compose 04_gravity_reverse BR cleanly from authentic NB3 BR poses (F0 focus -> F1/F2 wide cosmic flare -> F3/F4 settle -> F5 recover)
    s1_br = extracted["01_stardust_orb"][1]
    s3_br = extracted["03_nebula_collapse"][1]
    extracted["04_gravity_reverse"] = (
        extracted["04_gravity_reverse"][0],
        [s3_br[0].copy(), s1_br[2].copy(), s1_br[3].copy(), s3_br[5].copy(), s1_br[4].copy(), s1_br[5].copy()],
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
