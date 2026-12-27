# -*- coding: utf-8 -*-
"""Build complete 37px Party8 package for 08_dragon_lancer (용창사 · Melee DPS 2) + 3 custom 24F stained-glass Dragon Lance VFX."""
import math
import os
import sys
import numpy as np
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import party8_engine as pe

PAL_08 = np.array([
    [33, 27, 43], [56, 46, 62],
    [46, 82, 196], [104, 164, 252],
    [58, 52, 114], [88, 80, 154], [134, 122, 198], [182, 168, 232],
    [42, 42, 74], [66, 66, 108], [102, 102, 144],
    [152, 108, 44], [210, 160, 62], [246, 206, 98], [254, 234, 156],
    [206, 208, 224], [234, 236, 244], [250, 250, 254],
    [224, 184, 158], [248, 222, 198], [240, 174, 162],
    [76, 148, 236], [144, 212, 254],
], dtype=np.float32)

# Character-themed 2단계 클린 스테인드글라스 palette (Sapphire-Cyan Dragon Flame + Royal Gold + Indigo)
THEME_08 = {
    "rim":  np.array([33, 27, 43, 255], dtype=np.uint8),
    "core": np.array([255, 254, 248, 255], dtype=np.uint8),
    "pri":  np.array([104, 198, 254, 255], dtype=np.uint8),  # sapphire-cyan dragon flame
    "sec":  np.array([250, 210, 94, 255], dtype=np.uint8),   # royal winged gold
    "deep": np.array([72, 96, 218, 255], dtype=np.uint8),    # deep dragoon cobalt-indigo
    "rose": np.array([196, 168, 254, 255], dtype=np.uint8),  # lavender dragon-scale highlight
}

CHAR_CFG = {
    "slug": "08_dragon_lancer",
    "ko": "용창사",
    "en": "Dragon Lancer",
    "role": "근거리 딜러",
    "face_style": pe.FACE_STYLE_LANCER,
    "eye_top": (46, 82, 196, 255),
    "eye_bot": (104, 164, 252, 255),
    "hair_bang": (88, 80, 154, 255),
}

RAW = {
    "base_fr": os.path.join(pe.BRAIN_DIR, "dragon_lancer_c_fr_v2_1797559401635.jpg"),
    "base_br": os.path.join(pe.BRAIN_DIR, "dragon_lancer_br_sprite_v3_1797559543350.jpg"),
    "run_fr":  os.path.join(pe.BRAIN_DIR, "dragon_lancer_run_fr_1x6_1797559493425.jpg"),
    "run_br":  os.path.join(pe.BRAIN_DIR, "dragon_lancer_br_run_sheet_v3_1797559673886.jpg"),
    "s1_fr":   os.path.join(pe.BRAIN_DIR, "dragon_lancer_dragon_pierce_1x6_v3_1797559589939.jpg"),
    "s1_br":   os.path.join(pe.BRAIN_DIR, "dragon_lancer_br_pierce_1x6_v3_1797559692182.jpg"),
    "s2_fr":   os.path.join(pe.BRAIN_DIR, "dragon_lancer_sky_dragon_dive_sheet_v2_1797559765580.jpg"),
    "s2_br":   os.path.join(pe.BRAIN_DIR, "dragon_lancer_sky_dragon_dive_sheet_v3_1797559829573.jpg"),
    "s3_fr":   os.path.join(pe.BRAIN_DIR, "dragon_lancer_dragon_tail_sweep_1x6_v2_1797559841573.jpg"),
    "s3_br":   os.path.join(pe.BRAIN_DIR, "dragon_lancer_tail_sweep_1x6_v3_1797559922879.jpg"),
    "s4_fr":   os.path.join(pe.BRAIN_DIR, "dl_scale_parry_sheet_1x6_v2_1797559931110.jpg"),
    "s4_br":   os.path.join(pe.BRAIN_DIR, "dragon_lancer_parry_br_1x6_v3_1797560034357.jpg"),
}


# ---------------------------------------------------------------------------
# Custom 24F 96x96 1px-outlined 2단계 클린 스테인드글라스 Dragon Lance VFX
# ---------------------------------------------------------------------------
def _outline_1px(arr, rim_col):
    out = arr.copy()
    a = arr[:, :, 3] >= 128
    h, w = a.shape
    for y in range(1, h - 1):
        for x in range(1, w - 1):
            if not a[y, x]:
                if a[y - 1, x] or a[y + 1, x] or a[y, x - 1] or a[y, x + 1]:
                    out[y, x] = rim_col
    return out


def _draw_diamond(canvas, cx, cy, rx, ry, col):
    h, w = canvas.shape[:2]
    for dy in range(-int(ry) - 1, int(ry) + 2):
        for dx in range(-int(rx) - 1, int(rx) + 2):
            if rx > 0 and ry > 0 and (abs(dx) / rx + abs(dy) / ry) <= 1.0:
                nx, ny = int(round(cx + dx)), int(round(cy + dy))
                if 0 <= nx < w and 0 <= ny < h:
                    canvas[ny, nx] = col


def build_vfx_dl_dragon_sweep(out_path):
    """24F 96x96 (2304x96) Dragon Fang Sweep Impact VFX in 1px-outlined stained glass."""
    W, H, N = 96, 96, 24
    strip = Image.new("RGBA", (W * N, H), (0, 0, 0, 0))
    for f in range(N):
        c = np.zeros((H, W, 4), dtype=np.uint8)
        t = f / float(N - 1)
        if f <= 10:
            p = f / 10.0
            rx = 12 + 24 * (1.0 - (1.0 - p) ** 2)
            ry = 10 + 18 * (1.0 - (1.0 - p) ** 2)
            thick = max(1.4, 4.6 * (1.0 - 0.55 * p))
            pe.draw_sg_arc(c, 48, 52, rx, ry, -125 + 22 * p, 52 + 28 * p, thick=thick, primary="pri", add_rim=(f <= 6), fade=(f > 6), theme=THEME_08)
            if 2 <= f <= 9:
                p2 = (f - 2) / 7.0
                pe.draw_sg_arc(c, 48, 54, rx * 0.85, ry * 0.85, -35 + 15 * p2, 138 + 18 * p2, thick=max(1.3, 3.6 * (1.0 - 0.5 * p2)), primary="sec", add_rim=(f <= 6), fade=(f > 6), theme=THEME_08)
        if 2 <= f <= 14:
            p = (f - 2) / 12.0
            # Radiating dragon-scale diamond shards
            for k in range(6):
                ang = math.radians(-145 + k * 56 + p * 22)
                dist = 8 + 30 * (p ** 0.75)
                sx = 48 + math.cos(ang) * dist
                sy = 52 + math.sin(ang) * dist * 0.78
                rad = max(1, int(round(3.2 * (1.0 - 0.65 * p))))
                col = THEME_08["core"] if f <= 5 else (THEME_08["pri"] if k % 2 == 0 else THEME_08["sec"])
                _draw_diamond(c, sx, sy, rad, rad, col)
        if 1 <= f <= 7:
            rad = 6 if f <= 3 else 4
            pe.draw_star_glint(c, 48, 52, radius=rad, theme=THEME_08)
        if 12 <= f <= 21:
            p = (f - 12) / 9.0
            for k in range(4):
                ang = math.radians(30 + k * 90 + p * 30)
                dist = 18 + 20 * p
                pe.draw_star_glint(c, int(48 + math.cos(ang) * dist), int(52 + math.sin(ang) * dist * 0.7), radius=2 if f < 17 else 1, theme=THEME_08)
        if f <= 14:
            c = _outline_1px(c, THEME_08["rim"])
        strip.paste(Image.fromarray(c, "RGBA"), (f * W, 0))
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    strip.save(out_path)


def build_vfx_dl_sky_dive(out_path):
    """24F 96x96 (2304x96) Sky Dragon Meteor Dive Slam VFX in 1px-outlined stained glass."""
    W, H, N = 96, 96, 24
    strip = Image.new("RGBA", (W * N, H), (0, 0, 0, 0))
    for f in range(N):
        c = np.zeros((H, W, 4), dtype=np.uint8)
        # Phase 1: Meteor Dragon Lance descending pillar (F0..F7)
        if f <= 7:
            p = f / 7.0
            y_top = int(6 + 22 * p)
            y_bot = int(min(70, 26 + 48 * min(1.0, p * 1.8)))
            hw = max(1.8, 5.5 * (1.0 - 0.55 * p))
            pe.draw_sg_line(c, 48, y_top, 48, y_bot, half_w=hw, primary="pri", add_rim=True, theme=THEME_08)
            pe.draw_sg_line(c, 48, y_top + 4, 48, y_bot, half_w=max(1.0, hw * 0.48), primary="sec", add_rim=False, theme=THEME_08)
        # Phase 2: Double concentric dragoon floor shockwave + rising winged crystal spikes (F3..F17)
        if 3 <= f <= 17:
            p = (f - 3) / 14.0
            r_out = 10 + 32 * (1.0 - (1.0 - p) ** 2)
            r_in = 6 + 22 * (1.0 - (1.0 - p) ** 2)
            pe.draw_sg_arc(c, 48, 68, r_out, r_out * 0.30, -180, 180, thick=max(1.4, 3.8 * (1.0 - 0.65 * p)), primary="pri", add_rim=(f <= 11), fade=(f > 11), theme=THEME_08)
            if f <= 13:
                pe.draw_sg_arc(c, 48, 68, r_in, r_in * 0.30, -180, 180, thick=max(1.2, 2.8 * (1.0 - 0.6 * p)), primary="sec", add_rim=(f <= 9), fade=(f > 9), theme=THEME_08)
        # Phase 3: 5 rising crystal dragon-flame plumes erupting upward from ground impact (F4..F15)
        if 4 <= f <= 15:
            p = (f - 4) / 11.0
            for dx, h_mul, col_k in ((-22, 0.72, "pri"), (-11, 0.92, "sec"), (0, 1.15, "pri"), (11, 0.92, "sec"), (22, 0.72, "pri")):
                rise = math.sin(min(1.0, p) * math.pi)
                sp_h = 26 * h_mul * rise
                if sp_h >= 3.0:
                    x0 = 48 + int(dx * (0.7 + 0.45 * p))
                    pe.draw_sg_line(c, x0, 68, x0 + int(dx * 0.18), int(68 - sp_h), half_w=max(1.3, 2.6 * rise), primary=col_k, add_rim=(f <= 11), theme=THEME_08)
        # Phase 4: Impact flash & rising sapphire motes (F12..F22)
        if 3 <= f <= 8:
            pe.draw_star_glint(c, 48, 66, radius=6 if f <= 5 else 4, theme=THEME_08)
        if 12 <= f <= 22:
            p = (f - 12) / 10.0
            for k, ox in enumerate((-20, -8, 6, 18)):
                sy = int(64 - 38 * p - (k % 2) * 8)
                pe.draw_star_glint(c, 48 + ox, max(10, sy), radius=2 if f < 18 else 1, theme=THEME_08)
        if f <= 15:
            c = _outline_1px(c, THEME_08["rim"])
        strip.paste(Image.fromarray(c, "RGBA"), (f * W, 0))
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    strip.save(out_path)


def build_vfx_dl_scale_parry(out_path):
    """24F 96x96 (2304x96) Dragon Scale Parry & Counter Shockwave VFX (self_feet)."""
    W, H, N = 96, 96, 24
    strip = Image.new("RGBA", (W * N, H), (0, 0, 0, 0))
    for f in range(N):
        c = np.zeros((H, W, 4), dtype=np.uint8)
        # Floor royal-gold dragon crest ring
        if f <= 18:
            p = f / 18.0
            rx = 16 + 22 * (1.0 - (1.0 - min(1.0, p * 1.4)) ** 2)
            pe.draw_sg_arc(c, 48, 72, rx, rx * 0.28, -180, 180, thick=max(1.4, 3.2 * (1.0 - 0.55 * p)), primary="sec", add_rim=(f <= 12), fade=(f > 12), theme=THEME_08)
        # Protective azure-gold dragon scale dome ring around torso -> counter burst!
        if 2 <= f <= 16:
            p = (f - 2) / 14.0
            rad = 14 + 24 * (p ** 0.75)
            pe.draw_sg_arc(c, 48, 54, rad, rad * 0.84, -180, 180, thick=max(1.3, 3.6 * (1.0 - 0.65 * p)), primary="pri", add_rim=(f <= 10), fade=(f > 10), theme=THEME_08)
        # 4 cardinal winged dragon-scale crystal diamonds orbiting/bursting outward
        if 3 <= f <= 20:
            p = (f - 3) / 17.0
            dist = 15 + 21 * (p ** 0.8)
            for k in range(4):
                ang = math.radians(k * 90 + 45 * p)
                sx = int(round(48 + math.cos(ang) * dist))
                sy = int(round(54 + math.sin(ang) * dist * 0.76))
                pe.draw_star_glint(c, sx, sy, radius=3 if f <= 12 else 2, theme=THEME_08)
        if f <= 14:
            c = _outline_1px(c, THEME_08["rim"])
        strip.paste(Image.fromarray(c, "RGBA"), (f * W, 0))
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    strip.save(out_path)


VFX_OUT_DIR = os.path.join(pe.PARTY8_DIR, "08_dragon_lancer", "Animations", "Attacks", "VFX")
VFX_SPECS = {
    "vfx_dl_dragon_sweep": {"path": os.path.join(VFX_OUT_DIR, "vfx_dl_dragon_sweep", "vfx_dl_dragon_sweep_Sheet.png"), "frames": 24, "fps": 24, "size": 96, "pivotX": 48, "pivotY": 56},
    "vfx_dl_sky_dive":     {"path": os.path.join(VFX_OUT_DIR, "vfx_dl_sky_dive", "vfx_dl_sky_dive_Sheet.png"), "frames": 24, "fps": 24, "size": 96, "pivotX": 48, "pivotY": 66},
    "vfx_dl_scale_parry":  {"path": os.path.join(VFX_OUT_DIR, "vfx_dl_scale_parry", "vfx_dl_scale_parry_Sheet.png"), "frames": 24, "fps": 24, "size": 96, "pivotX": 48, "pivotY": 72},
}

SKILLS = [
    dict(
        slug="01_dragon_pierce", key="1", ko="용아 연격", en="Dragon Pierce",
        fps=12.0, hit_frame=2, vfx_id="vfx_dl_dragon_sweep", vfx_mode="target_hitbox",
        rows=1, cols=6, recover_idx=5,
        phases=["F0 Chamber", "F1 Thrust!", "F2 Full Pierce!", "F3 Retract", "F4 Settle", "F5 Recover"],
        lunge_x=[-1, 3, 5, 2, 1, 0], jump_y=[0, 0, 0, 0, 0, 0],
        fr_key="s1_fr", br_key="s1_br",
    ),
    dict(
        slug="02_sky_dragon_dive", key="2", ko="창룡 강하", en="Sky Dragon Dive",
        fps=12.0, hit_frame=4, vfx_id="vfx_dl_sky_dive", vfx_mode="target_hitbox",
        air_frames=[2, 3],
        rows=2, cols=4, recover_idx=7,
        phases=["F0 Coil", "F1 Launch", "F2 Sky Apex!", "F3 Meteor Dive", "F4 Slam Impact!", "F5 Hold", "F6 Rise", "F7 Recover"],
        lunge_x=[0, 1, 2, 4, 5, 5, 2, 0], jump_y=[0, -5, -10, -5, 0, 0, 0, 0],
        fr_key="s2_fr", br_key="s2_br",
    ),
    dict(
        slug="03_dragon_sweep", key="3", ko="용미 회전참", en="Dragon Tail Sweep",
        fps=12.0, hit_frame=2, vfx_id="vfx_dl_dragon_sweep", vfx_mode="target_hitbox",
        rows=1, cols=6, recover_idx=5,
        phases=["F0 Coil", "F1 High Arc", "F2 Wide Cleave!", "F3 Low Follow", "F4 Rebound", "F5 Recover"],
        lunge_x=[-1, 1, 4, 3, 1, 0], jump_y=[0, 0, 0, 0, 0, 0],
        fr_key="s3_fr", br_key="s3_br",
    ),
    dict(
        slug="04_dragon_roar_parry", key="4", ko="용린 반격", en="Dragon Scale Parry",
        fps=12.0, hit_frame=2, vfx_id="vfx_dl_scale_parry", vfx_mode="self_feet",
        rows=1, cols=6, recover_idx=5,
        phases=["F0 Guard", "F1 Absorb", "F2 Roar Burst!", "F3 Hold", "F4 Ease", "F5 Recover"],
        lunge_x=[0, -1, 0, 0, 0, 0], jump_y=[0, 0, 0, 0, 0, 0],
        fr_key="s4_fr", br_key="s4_br",
    ),
]


def measure_right_tip(arr):
    a = arr[:, :, 3] >= 128
    ys, xs = np.where(a)
    if len(xs) == 0:
        return 68, 56
    mx = int(xs.max())
    my = int(round(float(ys[xs == mx].mean())))
    return mx, my


def measure_top_tip(arr):
    a = arr[:, :, 3] >= 128
    ys, xs = np.where(a)
    if len(xs) == 0:
        return 48, 22
    my = int(ys.min())
    mx = int(round(float(xs[ys == my].mean())))
    return mx, my


def apply_trails_08(arr, slug, fi, is_back):
    under = np.zeros_like(arr)
    over = np.zeros_like(arr)
    rx, ry = measure_right_tip(arr)
    tx, ty = measure_top_tip(arr)

    if slug == "01_dragon_pierce":
        if fi == 1:
            pe.draw_sg_line(over, max(48, rx - 14), ry, min(92, rx + 8), ry, half_w=2.4, primary="pri", add_rim=True, theme=THEME_08)
            pe.draw_star_glint(over, min(91, rx + 2), ry, radius=3, theme=THEME_08)
        elif fi == 2:
            # Crisp piercing dragon-fang lance tip cone right off the extended spear point!
            pe.draw_sg_line(over, max(48, rx - 12), ry, min(93, rx + 13), ry, half_w=3.2, primary="sec", add_rim=True, theme=THEME_08)
            pe.draw_sg_arc(over, min(84, rx - 2), ry, 6, 13, -180, 180, thick=2.0, primary="pri", add_rim=True, theme=THEME_08)
            pe.draw_star_glint(over, min(92, rx + 3), ry, radius=4, theme=THEME_08)
        elif fi == 3:
            pe.draw_sg_arc(over, min(84, rx), ry, 6, 12, -180, 180, thick=1.3, primary="pri", add_rim=False, fade=True, theme=THEME_08)

    elif slug == "02_sky_dragon_dive":
        if fi == 2:
            pe.draw_star_glint(over, min(90, rx), ry, radius=3, theme=THEME_08)
        elif fi == 3:
            # Steep downward meteor dive streak aligned right behind the plunging spear tip!
            pe.draw_sg_line(over, max(16, rx - 20), max(10, ry - 20), min(92, rx + 3), min(88, ry + 3), half_w=3.0, primary="pri", add_rim=True, theme=THEME_08)
            pe.draw_star_glint(over, min(91, rx + 1), min(88, ry + 1), radius=3, theme=THEME_08)
        elif fi == 4:
            # Explosive dragoon landing floor shockwave + upward spear-tip crystal flash!
            pe.draw_sg_arc(under, 56, 76, 26, 6, -180, 180, thick=2.6, primary="pri", add_rim=True, theme=THEME_08)
            pe.draw_sg_arc(over, 56, 72, 20, 16, -155, -25, thick=3.2, primary="sec", add_rim=True, theme=THEME_08)
            pe.draw_star_glint(over, min(91, rx), min(86, ry), radius=4, theme=THEME_08)
        elif fi == 5:
            pe.draw_sg_arc(under, 56, 76, 28, 7, -180, 180, thick=1.5, primary="sec", add_rim=False, fade=True, theme=THEME_08)

    elif slug == "03_dragon_sweep":
        if fi == 1:
            pe.draw_star_glint(over, min(90, rx), max(10, ry), radius=3, theme=THEME_08)
        elif fi == 2:
            # Wide sweeping stained-glass dragon-lance cleave hugging the spear tip!
            cx = 50
            cy = 56
            rad_x = max(22, min(33, (rx - cx) + 5))
            pe.draw_sg_arc(over, cx, cy, rad_x, 22, -104, 52, thick=4.0, primary="pri", add_rim=True, theme=THEME_08)
            pe.draw_star_glint(over, min(91, rx + 1), ry, radius=3, theme=THEME_08)
        elif fi == 3:
            cx = 50
            cy = 58
            rad_x = max(20, min(31, (rx - cx) + 4))
            pe.draw_sg_arc(over, cx, cy, rad_x, 18, -32, 76, thick=2.3, primary="sec", add_rim=False, fade=True, theme=THEME_08)

    elif slug == "04_dragon_roar_parry":
        if fi == 1:
            pe.draw_star_glint(over, min(88, rx), ry, radius=3, theme=THEME_08)
        elif fi == 2:
            # Regal upright Dragon Spear plant shockwave + gleaming star right at tall upright spear tip!
            pe.draw_sg_arc(under, 48, 76, 22, 6, -180, 180, thick=2.4, primary="sec", add_rim=True, theme=THEME_08)
            pe.draw_sg_arc(over, 48, 56, 24, 19, -180, 180, thick=2.2, primary="pri", add_rim=True, theme=THEME_08)
            pe.draw_star_glint(over, tx, max(6, ty), radius=4, theme=THEME_08)
        elif fi == 3:
            pe.draw_sg_arc(under, 48, 76, 25, 6, -180, 180, thick=1.4, primary="pri", add_rim=False, fade=True, theme=THEME_08)
            pe.draw_star_glint(over, tx, max(6, ty), radius=2, theme=THEME_08)

    return pe.composite_layers(under, arr, over)


def main():
    # 1. Build 3 bespoke 24F 96x96 1px-outlined stained-glass Dragon Lance VFX sheets first!
    build_vfx_dl_dragon_sweep(VFX_SPECS["vfx_dl_dragon_sweep"]["path"])
    build_vfx_dl_sky_dive(VFX_SPECS["vfx_dl_sky_dive"]["path"])
    build_vfx_dl_scale_parry(VFX_SPECS["vfx_dl_scale_parry"]["path"])
    print("  [CUSTOM VFX OK] Built 3 bespoke 24F Dragon Lance stained-glass VFX sheets.")

    # 2. Extract Base, Run, and 4 Signature Skills
    base_fr = pe.extract_single_standing_base(RAW["base_fr"], PAL_08, CHAR_CFG["eye_top"], CHAR_CFG["eye_bot"], CHAR_CFG["hair_bang"], is_back=False)
    base_br = pe.extract_single_standing_base(RAW["base_br"], PAL_08, CHAR_CFG["eye_top"], CHAR_CFG["eye_bot"], CHAR_CFG["hair_bang"], is_back=True)
    run_fr = pe.extract_run_strip(RAW["run_fr"], PAL_08, CHAR_CFG["eye_top"], CHAR_CFG["eye_bot"], CHAR_CFG["hair_bang"], is_back=False)
    run_br = pe.extract_run_strip(RAW["run_br"], PAL_08, CHAR_CFG["eye_top"], CHAR_CFG["eye_bot"], CHAR_CFG["hair_bang"], is_back=True)

    skills_results = []
    for sk in SKILLS:
        fr_b = pe.extract_skill_strip(RAW[sk["fr_key"]], sk["rows"], sk["cols"], sk["recover_idx"], sk["lunge_x"], sk["jump_y"], PAL_08, CHAR_CFG["eye_top"], CHAR_CFG["eye_bot"], CHAR_CFG["hair_bang"], is_back=False)
        br_b = pe.extract_skill_strip(RAW[sk["br_key"]], sk["rows"], sk["cols"], sk["recover_idx"], sk["lunge_x"], sk["jump_y"], PAL_08, CHAR_CFG["eye_top"], CHAR_CFG["eye_bot"], CHAR_CFG["hair_bang"], is_back=True)
        fr_v = [Image.fromarray(apply_trails_08(a, sk["slug"], fi, False), "RGBA") for fi, a in enumerate(fr_b)]
        br_v = [Image.fromarray(apply_trails_08(a, sk["slug"], fi, True), "RGBA") for fi, a in enumerate(br_b)]
        skills_results.append({
            "skill": sk,
            "fr_body": [Image.fromarray(a, "RGBA") for a in fr_b],
            "br_body": [Image.fromarray(a, "RGBA") for a in br_b],
            "fr_vfx": fr_v,
            "br_vfx": br_v,
        })

    info = pe.save_character_full_package(CHAR_CFG, base_fr, base_br, run_fr, run_br, skills_results, VFX_SPECS)
    print(f"=== 08_dragon_lancer COMPLETE === Preview: {info['preview']} | HTML: {info['html']} ({info['kb']:.1f} KB)")


if __name__ == "__main__":
    main()
