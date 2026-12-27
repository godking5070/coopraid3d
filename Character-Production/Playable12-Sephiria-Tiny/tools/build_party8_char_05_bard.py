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
    [38, 118, 62], [108, 204, 96],
    [82, 102, 72], [118, 140, 98], [156, 174, 126],
    [142, 98, 46], [198, 152, 68], [238, 198, 98], [254, 230, 152],
    [255, 212, 200], [244, 166, 158], [206, 118, 114], [158, 78, 82],
    [224, 184, 158], [248, 222, 198],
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
    "face_style": pe.FACE_STYLE_HEALER,
    "eye_top": (38, 118, 62, 255),
    "eye_bot": (108, 204, 96, 255),
    "hair_bang": (244, 166, 158, 255),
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
    "s5_fr":   os.path.join(pe.BRAIN_DIR, "bard_choir_harmony_melody_sheet_1798202780845.jpg"),
    "s5_br":   os.path.join(pe.BRAIN_DIR, "bard_back_right_choir_harmony_6frames_v2_1798202951900.jpg"),
    "s6_fr":   os.path.join(pe.BRAIN_DIR, "bard_ensemble_conduct_sheet_1798202777800.jpg"),
    "s6_br":   os.path.join(pe.BRAIN_DIR, "bard_back_right_ensemble_conduct_6frames_v2_1798203025957.jpg"),
    "s7_fr":   os.path.join(pe.BRAIN_DIR, "heroic_requiem_1x6_sheet_v2_1798202895154.jpg"),
    "s7_br":   os.path.join(pe.BRAIN_DIR, "bard_back_right_heroic_requiem_6frames_1798203163110.jpg"),
    "s8_fr":   os.path.join(pe.BRAIN_DIR, "bard_heroic_march_ultimate_sheet_1798202853339.jpg"),
    "s8_br":   os.path.join(pe.BRAIN_DIR, "bard_back_right_heroic_march_ultimate_8frames_1798203113294.jpg"),
}

VFX_DIR = os.path.join(pe.LEGACY_ROOT, "05_bard", "Skills", "VFX")
VFX_SPECS = {
    "vfx_01_staccato_note":       {"path": os.path.join(VFX_DIR, "vfx_01_staccato_note", "vfx_01_staccato_note_Sheet.png"), "frames": 24, "fps": 24, "size": 96, "pivotX": 48, "pivotY": 48, "projFlyFrames": 8, "impactStart": 8, "speed": 210},
    "vfx_02_piercing_treble":     {"path": os.path.join(VFX_DIR, "vfx_02_piercing_treble", "vfx_02_piercing_treble_Sheet.png"), "frames": 24, "fps": 24, "size": 96, "pivotX": 48, "pivotY": 48, "projFlyFrames": 8, "impactStart": 8, "speed": 240},
    "vfx_03_solo_melody":         {"path": os.path.join(VFX_DIR, "vfx_03_solo_melody", "vfx_03_solo_melody_Sheet.png"), "frames": 24, "fps": 24, "size": 96, "pivotX": 48, "pivotY": 72},
    "vfx_04_choir_harmony":       {"path": os.path.join(VFX_DIR, "vfx_04_choir_harmony", "vfx_04_choir_harmony_Sheet.png"), "frames": 24, "fps": 24, "size": 96, "pivotX": 48, "pivotY": 72},
    "vfx_05_dissonance_burst":    {"path": os.path.join(VFX_DIR, "vfx_05_dissonance_burst", "vfx_05_dissonance_burst_Sheet.png"), "frames": 24, "fps": 24, "size": 96, "pivotX": 48, "pivotY": 66, "impactTriggerFrame": 4},
    "vfx_06_ensemble_sigil":      {"path": os.path.join(VFX_DIR, "vfx_06_ensemble_sigil", "vfx_06_ensemble_sigil_Sheet.png"), "frames": 24, "fps": 24, "size": 96, "pivotX": 48, "pivotY": 72},
    "vfx_07_requiem_stage":       {"path": os.path.join(VFX_DIR, "vfx_07_requiem_stage", "vfx_07_requiem_stage_Sheet.png"), "frames": 24, "fps": 24, "size": 96, "pivotX": 48, "pivotY": 72},
    "vfx_08_heroic_march_pillars": {"path": os.path.join(VFX_DIR, "vfx_08_heroic_march_pillars", "vfx_08_heroic_march_pillars_Sheet.png"), "frames": 24, "fps": 24, "size": 96, "pivotX": 48, "pivotY": 72},
}

SKILLS = [
    dict(
        slug="01_staccato_note", key="1-1", ko="스타카토", en="Staccato Note",
        fps=12.0, hit_frame=2, vfx_id="vfx_01_staccato_note", vfx_mode="projectile",
        rows=1, cols=6, recover_idx=5,
        phases=["F0 Ready", "F1 Draw", "F2 Pluck!", "F3 Flick", "F4 Return", "F5 Recover"],
        lunge_x=[0, 0, 1, 1, 0, 0], jump_y=[0, 0, 0, 0, 0, 0],
        fr_key="s1_fr", br_key="s1_br",
    ),
    dict(
        slug="03_piercing_treble", key="1-2", ko="천상의 관통음", en="Piercing Treble",
        fps=12.0, hit_frame=2, vfx_id="vfx_02_piercing_treble", vfx_mode="projectile",
        rows=1, cols=6, recover_idx=5,
        phases=["F0 Brace", "F1 Draw", "F2 Release!", "F3 Hold", "F4 Lower", "F5 Recover"],
        lunge_x=[0, -1, 2, 2, 1, 0], jump_y=[0, 0, 0, 0, 0, 0],
        fr_key="s3_fr", br_key="s3_br",
    ),
    dict(
        slug="02_solo_melody", key="2-1", ko="독주 선율", en="Solo Melody",
        fps=12.0, hit_frame=2, vfx_id="vfx_03_solo_melody", vfx_mode="self_feet",
        rows=1, cols=6, recover_idx=5,
        phases=["F0 Cradle", "F1 Lift", "F2 Strum!", "F3 Sway", "F4 Settle", "F5 Recover"],
        lunge_x=[0, 0, 0, 0, 0, 0], jump_y=[0, 0, 0, 0, 0, 0],
        fr_key="s2_fr", br_key="s2_br",
    ),
    dict(
        slug="05_choir_melody", key="2-2", ko="합창 선율", en="Choir Melody",
        fps=12.0, hit_frame=2, vfx_id="vfx_04_choir_harmony", vfx_mode="self_feet",
        rows=1, cols=6, recover_idx=5,
        phases=["F0 Cradle", "F1 Breath", "F2 Grand Strum!", "F3 Sway", "F4 Lower", "F5 Recover"],
        lunge_x=[0, 0, 1, 0, 0, 0], jump_y=[0, 0, 0, 0, 0, 0],
        fr_key="s5_fr", br_key="s5_br",
    ),
    dict(
        slug="04_dissonance_burst", key="3-1", ko="불협화음", en="Dissonance Burst",
        fps=12.0, hit_frame=2, vfx_id="vfx_05_dissonance_burst", vfx_mode="ranged_summon",
        rows=1, cols=6, recover_idx=5,
        phases=["F0 Coil", "F1 Lift", "F2 Chord Slam!", "F3 Reverb", "F4 Rise", "F5 Recover"],
        lunge_x=[0, 0, 1, 1, 0, 0], jump_y=[0, 0, 0, 0, 0, 0],
        fr_key="s4_fr", br_key="s4_br",
    ),
    dict(
        slug="06_ensemble_conduct", key="3-2", ko="협연 지휘", en="Ensemble Conduct",
        fps=12.0, hit_frame=2, vfx_id="vfx_06_ensemble_sigil", vfx_mode="self_feet",
        rows=1, cols=6, recover_idx=5,
        phases=["F0 Poise", "F1 Upbeat", "F2 Conduct!", "F3 Resonance", "F4 Draw", "F5 Recover"],
        lunge_x=[0, 0, 1, 1, 0, 0], jump_y=[0, 0, 0, 0, 0, 0],
        fr_key="s6_fr", br_key="s6_br",
    ),
    dict(
        slug="07_heroic_requiem", key="4-1", ko="영웅의 진혼가", en="Heroic Requiem",
        fps=11.0, hit_frame=2, vfx_id="vfx_07_requiem_stage", vfx_mode="self_feet",
        rows=1, cols=6, recover_idx=5,
        phases=["F0 Revere", "F1 Kneel", "F2 Requiem!", "F3 Rise", "F4 Stand", "F5 Recover"],
        lunge_x=[0, 0, 0, 0, 0, 0], jump_y=[0, 0, 0, 0, 0, 0],
        fr_key="s7_fr", br_key="s7_br",
    ),
    dict(
        slug="08_heroic_march", key="4-2", ko="영웅들의 행진곡", en="Heroic March",
        fps=11.0, hit_frame=3, vfx_id="vfx_08_heroic_march_pillars", vfx_mode="self_feet",
        rows=2, cols=4, recover_idx=7,
        phases=["F0 Ready", "F1 Crouch", "F2 Ascend", "F3 Finale Peak!", "F4 Chorus", "F5 Descend", "F6 Land", "F7 Recover"],
        lunge_x=[0, 0, 0, 0, 0, 0, 0, 0], jump_y=[0, 0, -5, -10, -9, -5, 0, 0],
        air_frames=[2, 3, 4, 5],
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

    elif slug == "05_choir_melody":
        if fi == 1:
            pe.draw_star_glint(over, rx, max(24, ry - 6), radius=2, theme=THEME_05)
        elif fi == 2:
            # Joyful wide choir harmony ring + melodic gold strum arc off her harp!
            pe.draw_sg_arc(under, 48, 76, 20, 5, -180, 180, thick=2.2, primary="pri", add_rim=True, theme=THEME_05)
            pe.draw_sg_arc(over, rx - 2, ry, 10, 14, -72, 60, thick=2.4, primary="sec", add_rim=True, theme=THEME_05)
            pe.draw_star_glint(over, rx + 2, max(22, ry - 6), radius=3, theme=THEME_05)
            pe.draw_star_glint(over, 34, 42, radius=2, theme=THEME_05)
        elif fi == 3:
            pe.draw_sg_arc(under, 48, 76, 24, 6, -180, 180, thick=1.5, primary="sec", add_rim=False, fade=True, theme=THEME_05)
            for sx, sy, c in [(32, 42, THEME_05["pri"]), (64, 40, THEME_05["sec"]), (48, 32, THEME_05["rose"])]:
                pe.put_px(over, sx, sy, c)

    elif slug == "06_ensemble_conduct":
        if fi == 1:
            pe.draw_star_glint(over, rx, max(20, ry - 2), radius=3, theme=THEME_05)
        elif fi == 2:
            # Expressive golden-rose conductor sweep arc + resonant ensemble sigil ring!
            pe.draw_sg_arc(under, 48, 76, 18, 5, -180, 180, thick=2.0, primary="sec", add_rim=True, theme=THEME_05)
            pe.draw_sg_arc(over, 50, 50, 22, 15, -96, 32, thick=2.8, primary="pri", add_rim=True, theme=THEME_05)
            pe.draw_star_glint(over, rx + 2, ry, radius=3, theme=THEME_05)
        elif fi == 3:
            pe.draw_sg_arc(under, 48, 76, 22, 6, -180, 180, thick=1.4, primary="pri", add_rim=False, fade=True, theme=THEME_05)
            pe.draw_sg_arc(over, 52, 50, 22, 15, -60, 38, thick=1.4, primary="sec", add_rim=False, fade=True, theme=THEME_05)

    elif slug == "07_heroic_requiem":
        if fi == 1:
            pe.draw_star_glint(over, rx, ry, radius=2, theme=THEME_05)
        elif fi == 2:
            # Solemn kneeling requiem stage ring + delicate chord glow!
            pe.draw_sg_arc(under, 48, 76, 20, 6, -180, 180, thick=2.2, primary="pri", add_rim=True, theme=THEME_05)
            pe.draw_sg_arc(over, rx + 1, ry, 6, 11, -72, 72, thick=2.0, primary="sec", add_rim=True, theme=THEME_05)
            pe.draw_star_glint(over, rx + 2, ry - 3, radius=3, theme=THEME_05)
        elif fi == 3:
            # Rising solemn golden-rose aura halo behind standing bard!
            pe.draw_sg_arc(under, 48, 52, 19, 19, -180, 180, thick=1.5, primary="sec", add_rim=False, fade=True, theme=THEME_05)
            pe.draw_sg_arc(under, 48, 76, 24, 6, -180, 180, thick=1.5, primary="pri", add_rim=False, fade=True, theme=THEME_05)
            pe.draw_star_glint(over, rx + 1, max(24, ry - 4), radius=2, theme=THEME_05)

    elif slug == "08_heroic_march":
        if fi == 2:
            pe.draw_sg_arc(under, 48, 76, 16, 4, -180, 180, thick=1.8, primary="sec", add_rim=True, theme=THEME_05)
            pe.draw_star_glint(over, 32, 44, radius=2, theme=THEME_05)
            pe.draw_star_glint(over, 64, 40, radius=2, theme=THEME_05)
        elif fi == 3:
            # Grand celestial rose-gold symphony halo behind levitating bard + wide stage ring!
            pe.draw_sg_arc(under, 48, 44, 22, 22, -180, 180, thick=2.4, primary="pri", add_rim=True, theme=THEME_05)
            pe.draw_sg_arc(under, 48, 76, 23, 6, -180, 180, thick=2.2, primary="sec", add_rim=True, theme=THEME_05)
            pe.draw_star_glint(over, min(88, rx + 2), max(14, ry - 4), radius=3, theme=THEME_05)
            pe.draw_star_glint(over, 28, 38, radius=3, theme=THEME_05)
            pe.draw_star_glint(over, 48, 18, radius=3, theme=THEME_05)
        elif fi == 4:
            pe.draw_sg_arc(under, 48, 44, 24, 24, -180, 180, thick=1.6, primary="sec", add_rim=False, fade=True, theme=THEME_05)
            pe.draw_sg_arc(under, 48, 76, 25, 6, -180, 180, thick=1.5, primary="pri", add_rim=False, fade=True, theme=THEME_05)
            for sx, sy, c in [(28, 36, THEME_05["pri"]), (68, 34, THEME_05["sec"]), (48, 17, THEME_05["core"]), (38, 24, THEME_05["rose"]), (58, 24, THEME_05["rose"])]:
                pe.put_px(over, sx, sy, c)
        elif fi == 5:
            pe.draw_sg_arc(under, 48, 76, 19, 5, -180, 180, thick=1.2, primary="sec", add_rim=False, fade=True, theme=THEME_05)
            pe.draw_star_glint(over, 34, 42, radius=2, theme=THEME_05)
            pe.draw_star_glint(over, 62, 42, radius=2, theme=THEME_05)

    return pe.composite_layers(under, arr, over)


COL_PINK_LT  = np.array([255, 212, 200, 255], dtype=np.uint8)
COL_PINK_MID = np.array([244, 166, 158, 255], dtype=np.uint8)
COL_PINK_SH  = np.array([206, 118, 114, 255], dtype=np.uint8)


def find_bard_pink_head(arr):
    """Find largest pastel-pink hair component in anatomical head band; return (head_crown, h_left, h_right, best_pts)."""
    H, W = arr.shape[:2]
    a = arr[:, :, 3] >= 128
    if not a.any():
        return None
    rgb = arr[:, :, :3].astype(np.int32)
    ys_all = np.where(a)[0]
    foot_y = int(ys_all.max())
    head_y_max = max(1, foot_y - 13)
    head_y_min = max(0, foot_y - 38)

    is_pink = a & (
        ((rgb[:, :, 0] == 255) & (rgb[:, :, 1] == 212) & (rgb[:, :, 2] == 200)) |
        ((rgb[:, :, 0] == 244) & (rgb[:, :, 1] == 166) & (rgb[:, :, 2] == 158)) |
        ((rgb[:, :, 0] == 206) & (rgb[:, :, 1] == 118) & (rgb[:, :, 2] == 114)) |
        ((rgb[:, :, 0] == 158) & (rgb[:, :, 1] == 78) & (rgb[:, :, 2] == 82))
    )
    is_pink[:head_y_min, :] = False
    is_pink[min(H, head_y_max):, :] = False

    from collections import deque
    vis = np.zeros_like(is_pink)
    best_pts = []
    for y in range(head_y_min, min(H, head_y_max)):
        for x in range(W):
            if is_pink[y, x] and not vis[y, x]:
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
                            if head_y_min <= ny < min(H, head_y_max) and 0 <= nx < W and is_pink[ny, nx] and not vis[ny, nx]:
                                vis[ny, nx] = True
                                q.append((ny, nx))
                if len(pts) > len(best_pts):
                    best_pts = pts

    if len(best_pts) < 12:
        return None

    # Skip any 1-3px top ahoge spike by finding the first row with >= 4 pink hair pixels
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
    h_left = min(solid_cr) if solid_cr else min(cr_cols.keys())
    return head_crown, h_left, h_right, best_pts


def stamp_05_bard_ahoge(arr, head_crown, ax):
    """
    Clean any broken/gray top tuft above head_crown and stamp the exact crisp pink ahoge
    matching 06_ensemble_conduct (Image #2):
        y = head_crown - 2:  # # #   (at ax-1, ax, ax+1 — cute leftward-curving tip)
        y = head_crown - 1:    # p # (bright pink at ax)
        y = head_crown + 0:    # P # (medium pink root at ax)
    """
    H, W = arr.shape[:2]
    # Clear any old gray/dark/broken ahoge pixels strictly above head_crown around [ax-4 .. ax+4]
    # (Avoid touching raised golden harp pixels!)
    for y in range(max(0, head_crown - 4), head_crown):
        for x in range(max(0, ax - 4), min(W, ax + 5)):
            if arr[y, x, 3] >= 128:
                pr, pg, pb = int(arr[y, x, 0]), int(arr[y, x, 1]), int(arr[y, x, 2])
                is_gold = (pr >= 180 and pg >= 140 and pb <= 120)
                if not is_gold:
                    arr[y, x] = (0, 0, 0, 0)

    # Stamp crisp 06_ensemble_conduct ahoge
    pe.put_px(arr, ax - 1, head_crown - 2, pe.COL_OUTLINE)
    pe.put_px(arr, ax,     head_crown - 2, pe.COL_OUTLINE)
    pe.put_px(arr, ax + 1, head_crown - 2, pe.COL_OUTLINE)

    pe.put_px(arr, ax - 1, head_crown - 1, pe.COL_OUTLINE)
    pe.put_px(arr, ax,     head_crown - 1, COL_PINK_LT)
    pe.put_px(arr, ax + 1, head_crown - 1, pe.COL_OUTLINE)

    pe.put_px(arr, ax - 1, head_crown,     pe.COL_OUTLINE)
    pe.put_px(arr, ax,     head_crown,     COL_PINK_MID)
    pe.put_px(arr, ax + 1, head_crown,     pe.COL_OUTLINE)
    return arr


def lock_05_bard_back_ahoge(arr):
    """Add matching crisp pink ahoge (꽁지머리) to every 05_bard BR frame so front & back match 100%."""
    out = arr.copy()
    info = find_bard_pink_head(out)
    if info is None:
        return out
    head_crown, h_left, h_right, _ = info
    # Match FR ahoge placement: slightly right of crown center (h_right - 4 = center + 2..3)
    ax = h_right - 4
    return stamp_05_bard_ahoge(out, head_crown, ax)


def lock_05_bard_face(arr):
    """
    Surgical, pink-hair-anchored face & ahoge lock strictly for 05_bard FR frames.
    Unifies Idle, Run, and all 8 skills to exact 06_ensemble_conduct (Image #2) parity:
      - Exact crisp pink ahoge (꽁지머리) on top of head crown
      - Exact eye row ey = head_crown + 9, horizontal rx = h_right - 4, lx = rx - 4
      - Exact Image #1/#2 curved winged upper lashes (lx-1, ey & rx+2, ey)
      - Clean right-cheek pink hair framing (zero dark-red R / gray x / stray skin blobs)
      - Clean 5px warm-skin chin row [lx .. rx] matching 06_ensemble_conduct!
    """
    out = arr.copy()
    H, W = out.shape[:2]
    info = find_bard_pink_head(out)
    if info is None:
        return out

    head_crown, h_left, h_right, _ = info
    a = out[:, :, 3] >= 128
    rgb = out[:, :, :3].astype(np.int32)

    # Exact coordinates matching 06_ensemble_conduct F0:
    ey = head_crown + 9
    rx = h_right - 4
    lx = rx - 4

    # Stamp crisp pink ahoge at exact 06_ensemble_conduct column (rx + 1 = h_right - 3)
    stamp_05_bard_ahoge(out, head_crown, rx + 1)

    r, g, b = rgb[:, :, 0], rgb[:, :, 1], rgb[:, :, 2]
    is_skin = a & (np.abs(r - 248) <= 8) & (np.abs(g - 222) <= 8) & (np.abs(b - 198) <= 8)
    is_blush = a & (np.abs(r - 240) <= 8) & (np.abs(g - 174) <= 8) & (np.abs(b - 162) <= 8)
    is_eye_c = a & (
        ((np.abs(r - 38) <= 32) & (np.abs(g - 118) <= 38) & (np.abs(b - 62) <= 38)) |
        ((np.abs(r - 108) <= 36) & (np.abs(g - 204) <= 38) & (np.abs(b - 96) <= 38))
    )
    is_pale_white = a & (r >= 220) & (g >= 210) & (b >= 200)

    hb = np.array(CHAR_CFG["hair_bang"], dtype=np.uint8)
    et_u8 = np.array(CHAR_CFG["eye_top"], dtype=np.uint8)
    eb_u8 = np.array(CHAR_CFG["eye_bot"], dtype=np.uint8)

    # 2. Clean old stray lashes / green iris / wide white sclera / mouth dots / right-cheek smudges
    for y in range(max(0, ey - 2), min(H, ey + 4)):
        for x in range(max(0, lx - 2), min(W, rx + 6)):
            if out[y, x, 3] < 128:
                continue
            pr, pg, pb = int(out[y, x, 0]), int(out[y, x, 1]), int(out[y, x, 2])
            is_dark = (pr <= 68 and pg <= 58 and pb <= 85)
            is_iris_res = bool(is_eye_c[y, x])
            is_gray_aa = (abs(pr - 138) <= 12 and abs(pg - 122) <= 12 and abs(pb - 128) <= 12) or \
                         (abs(pr - 186) <= 12 and abs(pg - 172) <= 12 and abs(pb - 172) <= 12)
            is_dark_red = (pr == 158 and pg == 78 and pb == 82)
            is_skin_sh = (pr == 224 and pg == 184 and pb == 158)
            if y == ey - 2:
                if lx <= x <= rx + 1 and (is_dark or is_iris_res or is_gray_aa):
                    out[y, x] = hb
            elif y == ey - 1:
                if lx + 2 <= x <= rx - 1:
                    if is_dark or is_iris_res or is_gray_aa or bool(is_skin[y, x]):
                        out[y, x] = hb
                elif x in (lx - 2, lx - 1, rx + 2, rx + 3):
                    if is_iris_res or is_gray_aa or (is_dark and x in (lx - 1, rx + 2)):
                        out[y, x] = hb
            elif y in (ey, ey + 1):
                if lx <= x <= rx + 1:
                    out[y, x] = pe.COL_SKIN_LT
                elif x == lx - 1:
                    if is_iris_res or bool(is_pale_white[y, x]) or is_gray_aa or bool(is_skin[y, x]):
                        out[y, x] = hb
                elif x == rx + 2:
                    if y == ey + 1:
                        # Clean right-cheek pink lock right beneath outer lash wing (matches 06_ensemble_conduct: 'P')
                        if is_iris_res or bool(is_pale_white[y, x]) or is_gray_aa or bool(is_skin[y, x]) or is_dark or is_dark_red:
                            out[y, x] = COL_PINK_MID
                elif x == rx + 3:
                    # Clean right-side hair lock (matches 06_ensemble_conduct: ey='P', ey+1='r' — never skin ',' or dark red 'R'!)
                    if is_skin_sh or bool(is_skin[y, x]) or is_gray_aa or is_iris_res or is_dark_red:
                        out[y, x] = COL_PINK_MID if y == ey else COL_PINK_SH
                    elif y == ey and is_dark and (rx + 4 < W and out[y, rx + 4, 3] >= 128):
                        out[y, x] = COL_PINK_MID
                elif x == rx + 4:
                    # Clean outer right hair silhouette edge (never dark-red 'R' or gray 'x' smudge!)
                    if is_dark_red or is_gray_aa:
                        out[y, x] = pe.COL_OUTLINE
            elif y == ey + 2:
                if lx <= x <= rx + 1:
                    out[y, x] = pe.COL_SKIN_LT
                elif x == lx - 1 and (is_iris_res or bool(is_blush[y, x]) or bool(is_pale_white[y, x])):
                    out[y, x] = hb
                elif x == rx + 2 and (is_iris_res or bool(is_blush[y, x]) or bool(is_pale_white[y, x]) or is_dark):
                    out[y, x] = COL_PINK_SH
                elif x == rx + 3 and (is_dark_red or is_gray_aa or is_skin_sh):
                    out[y, x] = COL_PINK_MID
            elif y == ey + 3:
                # Exact 5px warm-skin chin row [lx .. rx] matching 06_ensemble_conduct (Image #2)!
                if lx <= x <= rx:
                    out[y, x] = pe.COL_SKIN_LT
                elif x == rx + 1 and (is_iris_res or bool(is_blush[y, x]) or is_dark or is_gray_aa):
                    out[y, x] = COL_PINK_SH

    # 3. Stamp symmetrical curved upper lashes (exact Image #1/#2 winged lash arch!)
    pe.put_px(out, lx - 1, ey,     pe.COL_OUTLINE)
    pe.put_px(out, lx,     ey - 1, pe.COL_OUTLINE)
    pe.put_px(out, lx + 1, ey - 1, pe.COL_SOFT_OUT)
    pe.put_px(out, rx,     ey - 1, pe.COL_SOFT_OUT)
    pe.put_px(out, rx + 1, ey - 1, pe.COL_OUTLINE)
    pe.put_px(out, rx + 2, ey,     pe.COL_OUTLINE)

    # 4. Stamp crisp 5번 2x2 emerald eyes
    pe.put_px(out, lx,     ey,     pe.COL_SCLERA)
    pe.put_px(out, lx + 1, ey,     et_u8)
    pe.put_px(out, lx,     ey + 1, pe.COL_SCLERA)
    pe.put_px(out, lx + 1, ey + 1, eb_u8)

    pe.put_px(out, rx,     ey,     et_u8)
    pe.put_px(out, rx + 1, ey,     pe.COL_SCLERA)
    pe.put_px(out, rx,     ey + 1, eb_u8)
    pe.put_px(out, rx + 1, ey + 1, pe.COL_SCLERA)

    # 5. Stamp symmetrical pink cheek blush on ey+2 outer corners (lx & rx+1)
    pe.put_px(out, lx,     ey + 2, pe.COL_BLUSH)
    pe.put_px(out, rx + 1, ey + 2, pe.COL_BLUSH)

    return out


def extract_canonical_head(arr, is_back=False):
    """
    Extract the exact clean canonical head sprite (ahoge + bob hair + hairpin + face + chin)
    anchored at (head_crown, head_cx) so EVERY frame of Idle, Run, and all 8 skills shares
    the exact same rock-solid head silhouette & expression (06_ensemble_conduct F0 for FR,
    Idle BR F0 for BR)!
    """
    info = find_bard_pink_head(arr)
    assert info is not None, "Could not locate canonical Bard head"
    head_crown, h_left, h_right, _ = info
    head_cx = (h_left + h_right) // 2
    H, W = arr.shape[:2]

    # Cut a clean RGBA patch spanning dy in [-3 .. +13] (FR) or [-3 .. +14] (BR), dx in [-10 .. +9]
    dy_min = -3
    dy_max = 14 if is_back else 13
    dx_min = -10
    dx_max = 9
    ph = dy_max - dy_min + 1
    pw = dx_max - dx_min + 1
    patch = np.zeros((ph, pw, 4), dtype=np.uint8)

    for dy in range(dy_min, dy_max + 1):
        sy = head_crown + dy
        if not (0 <= sy < H):
            continue
        for dx in range(dx_min, dx_max + 1):
            sx = head_cx + dx
            if not (0 <= sx < W) or arr[sy, sx, 3] < 128:
                continue
            # Exclude harp/collar pixels at bottom-right edge of patch
            pr, pg, pb = int(arr[sy, sx, 0]), int(arr[sy, sx, 1]), int(arr[sy, sx, 2])
            is_gold = (pr >= 180 and pg >= 135 and pb <= 120) or (pr == 142 and pg == 98 and pb == 46)
            if dy >= 12 and dx >= 6:
                continue
            if is_back and dy >= 13 and dx >= 8:
                continue
            if (not is_back) and dy >= 13 and (dx < -4 or dx > 5):
                continue
            if (not is_back) and dy >= 12 and is_gold:
                continue
            patch[dy - dy_min, dx - dx_min] = arr[sy, sx]

    # Polish 2 tiny stray gray pixels on 06_ensemble_conduct F0 canonical FR head
    if not is_back:
        # Clean stray gray 'x' on right side-hair at dy=8, dx=7..8 and '%' at dy=12, dx=7
        for dy_c, dx_c in ((8, 7), (8, 8), (12, 7)):
            py_c, px_c = dy_c - dy_min, dx_c - dx_min
            if 0 <= py_c < ph and 0 <= px_c < pw and patch[py_c, px_c, 3] >= 128:
                pr, pg, pb = int(patch[py_c, px_c, 0]), int(patch[py_c, px_c, 1]), int(patch[py_c, px_c, 2])
                if (abs(pr - 138) <= 14 and abs(pg - 122) <= 14) or (pr <= 68 and pg <= 58 and pb <= 85 and dy_c == 12):
                    patch[py_c, px_c] = COL_PINK_MID
    else:
        # Seal 1px right-side outline gap on Idle BR F0 canonical head (dy=2,10 at outer right edge)
        patch = pe.seal_outline(patch)

    return patch, dy_min, dx_min


def apply_canonical_bard_head(arr, canon_patch, dy_min, dx_min, is_back=False):
    """
    Replace the frame's jittery NB3 head/hair/face with the exact canonical head template
    anchored smoothly to the frame's own (head_crown, head_cx) motion trajectory, while
    preserving any foreground raised golden harp (e.g. 04_dissonance_burst F1)!
    """
    out = arr.copy()
    info = find_bard_pink_head(out)
    if info is None:
        return out
    head_crown, h_left, h_right, _ = info
    head_cx = (h_left + h_right) // 2
    H, W = out.shape[:2]
    ph, pw = canon_patch.shape[:2]

    # 1. Detect foreground raised golden harp pixels overlapping the upper-right head zone
    #    (e.g. 04_dissonance_burst F1 where harp rises high right beside her head)
    rgb = out[:, :, :3].astype(np.int32)
    a = out[:, :, 3] >= 128
    is_gold = a & (
        ((rgb[:, :, 0] == 142) & (rgb[:, :, 1] == 98) & (rgb[:, :, 2] == 46)) |
        ((rgb[:, :, 0] == 198) & (rgb[:, :, 1] == 152) & (rgb[:, :, 2] == 68)) |
        ((rgb[:, :, 0] == 238) & (rgb[:, :, 1] == 198) & (rgb[:, :, 2] == 98)) |
        ((rgb[:, :, 0] == 254) & (rgb[:, :, 1] == 230) & (rgb[:, :, 2] == 152))
    )
    # Only preserve harp pixels strictly to the RIGHT of her face (x >= head_cx + 4) so flower pin center (left) is NOT saved!
    harp_seed = is_gold.copy()
    harp_seed[:, :max(0, head_cx + 4)] = False
    harp_seed[:max(0, head_crown - 12), :] = False
    harp_seed[min(H, head_crown + 15):, :] = False

    # Dilate harp seed by 1px to include harp strings & 1px dark outline (excluding pink hair!)
    is_pink_any = a & (
        ((rgb[:, :, 0] == 255) & (rgb[:, :, 1] == 212) & (rgb[:, :, 2] == 200)) |
        ((rgb[:, :, 0] == 244) & (rgb[:, :, 1] == 166) & (rgb[:, :, 2] == 158)) |
        ((rgb[:, :, 0] == 206) & (rgb[:, :, 1] == 118) & (rgb[:, :, 2] == 114))
    )
    harp_keep = harp_seed.copy()
    if harp_seed.any():
        hy, hx = np.where(harp_seed)
        for y, x in zip(hy, hx):
            for oy in (-1, 0, 1):
                for ox in (-1, 0, 1):
                    ny, nx = y + oy, x + ox
                    if 0 <= ny < H and max(0, head_cx + 4) <= nx < W and a[ny, nx] and not is_pink_any[ny, nx]:
                        harp_keep[ny, nx] = True
        # Also keep bright white harp strings directly enclosed between golden frame pixels
        for y in range(max(0, head_crown - 10), min(H, head_crown + 14)):
            xs_h = np.where(harp_keep[y])[0]
            if len(xs_h) >= 2:
                for x in range(int(xs_h.min()), int(xs_h.max()) + 1):
                    if a[y, x] and not is_pink_any[y, x]:
                        harp_keep[y, x] = True

    saved_harp = np.zeros_like(out)
    saved_harp[harp_keep] = out[harp_keep]

    # 2. Clear the old frame's head/hair/ribbon pixels cleanly in the head bounding zone
    #    (keep torso/dress/collar below head_crown + 12 and keep raised harp!)
    clear_y0 = max(0, head_crown - 4)
    clear_y1 = min(H - 1, head_crown + (13 if is_back else 12))
    clear_x0 = max(0, head_cx - 11)
    clear_x1 = min(W - 1, head_cx + 10)
    for y in range(clear_y0, clear_y1 + 1):
        for x in range(clear_x0, clear_x1 + 1):
            if harp_keep[y, x]:
                continue
            if y >= head_crown + 11:
                # Near neck/collar/shoulders: only clear pink hair, face skin, blush, eyes, or floating outline
                # so her sage collar/gold dress trim remains untouched!
                pr, pg, pb = int(out[y, x, 0]), int(out[y, x, 1]), int(out[y, x, 2])
                is_collar_sage = (pr in (82, 118, 156) and pg in (102, 140, 174))
                is_collar_gold = (pr in (142, 198, 238, 254) and pg in (98, 152, 198, 230))
                if is_collar_sage or is_collar_gold:
                    continue
            out[y, x] = (0, 0, 0, 0)

    # 3. Stamp canonical head cleanly at (head_crown, head_cx)
    oy = head_crown + dy_min
    ox = head_cx + dx_min
    for py in range(ph):
        ty = oy + py
        if not (0 <= ty < H):
            continue
        for px in range(pw):
            tx = ox + px
            if 0 <= tx < W and canon_patch[py, px, 3] >= 128:
                out[ty, tx] = canon_patch[py, px]

    # 4. Re-composite any raised foreground golden harp cleanly over the right side of the head
    if harp_keep.any():
        out[harp_keep] = saved_harp[harp_keep]

    # 5. Prune any tiny detached old fluttering-ribbon specks left outside the cleared head box
    out = pe.prune_small(out, min_px=12)

    return out


def main():
    # First build the canonical FR head (from 06_ensemble_conduct F0, the user's exact target!)
    # and the canonical BR head (from Idle BR F0 with crisp pink ahoge!)
    s6_fr_raw = pe.extract_skill_strip(RAW["s6_fr"], 1, 6, 5, [0, 0, 1, 1, 0, 0], [0, 0, 0, 0, 0, 0], PAL_05, CHAR_CFG["eye_top"], CHAR_CFG["eye_bot"], CHAR_CFG["hair_bang"], is_back=True)
    canon_fr_src = lock_05_bard_face(s6_fr_raw[0])
    canon_fr, fr_dy_min, fr_dx_min = extract_canonical_head(canon_fr_src, is_back=False)

    base_br_raw = pe.extract_single_standing_base(RAW["base_br"], PAL_05, CHAR_CFG["eye_top"], CHAR_CFG["eye_bot"], CHAR_CFG["hair_bang"], is_back=True)
    canon_br_src = lock_05_bard_back_ahoge(base_br_raw)
    canon_br, br_dy_min, br_dx_min = extract_canonical_head(canon_br_src, is_back=True)

    # Apply unified canonical FR & BR heads to Idle, Run, and all 8 skills!
    base_fr_raw = pe.extract_single_standing_base(RAW["base_fr"], PAL_05, CHAR_CFG["eye_top"], CHAR_CFG["eye_bot"], CHAR_CFG["hair_bang"], is_back=True)
    base_fr = apply_canonical_bard_head(base_fr_raw, canon_fr, fr_dy_min, fr_dx_min, is_back=False)
    base_br = apply_canonical_bard_head(base_br_raw, canon_br, br_dy_min, br_dx_min, is_back=True)

    run_fr_raw = pe.extract_run_strip(RAW["run_fr"], PAL_05, CHAR_CFG["eye_top"], CHAR_CFG["eye_bot"], CHAR_CFG["hair_bang"], is_back=True)
    run_fr = [Image.fromarray(apply_canonical_bard_head(np.array(im), canon_fr, fr_dy_min, fr_dx_min, is_back=False), "RGBA") for im in run_fr_raw]
    run_br_raw = pe.extract_run_strip(RAW["run_br"], PAL_05, CHAR_CFG["eye_top"], CHAR_CFG["eye_bot"], CHAR_CFG["hair_bang"], is_back=True)
    run_br = [Image.fromarray(apply_canonical_bard_head(np.array(im), canon_br, br_dy_min, br_dx_min, is_back=True), "RGBA") for im in run_br_raw]

    skills_results = []
    for sk in SKILLS:
        fr_b_raw = pe.extract_skill_strip(RAW[sk["fr_key"]], sk["rows"], sk["cols"], sk["recover_idx"], sk["lunge_x"], sk["jump_y"], PAL_05, CHAR_CFG["eye_top"], CHAR_CFG["eye_bot"], CHAR_CFG["hair_bang"], is_back=True)
        fr_b = [apply_canonical_bard_head(a, canon_fr, fr_dy_min, fr_dx_min, is_back=False) for a in fr_b_raw]
        br_b_raw = pe.extract_skill_strip(RAW[sk["br_key"]], sk["rows"], sk["cols"], sk["recover_idx"], sk["lunge_x"], sk["jump_y"], PAL_05, CHAR_CFG["eye_top"], CHAR_CFG["eye_bot"], CHAR_CFG["hair_bang"], is_back=True)
        br_b = [apply_canonical_bard_head(a, canon_br, br_dy_min, br_dx_min, is_back=True) for a in br_b_raw]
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
