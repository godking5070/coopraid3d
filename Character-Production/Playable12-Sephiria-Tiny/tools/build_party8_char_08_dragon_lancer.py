# -*- coding: utf-8 -*-
"""Build complete 37px Party8 package for 08_dragon_lancer (용창사 · Melee DPS 2 · 8 Skills + 7 custom 24F stained-glass Dragon Lance VFX)."""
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
    "s5_fr":   os.path.join(pe.BRAIN_DIR, "dragon_lancer_skill5_spear_throw_1x6_v3_1798378336234.jpg"),
    "s5_br":   os.path.join(pe.BRAIN_DIR, "dragon_lancer_br_skill5_throw_sheet_v2_1798378851993.jpg"),
    "s6_fr":   os.path.join(pe.BRAIN_DIR, "dragon_lancer_skill6_awakening_sheet_v2_1798378660723.jpg"),
    "s6_br":   os.path.join(pe.BRAIN_DIR, "dragon_lancer_br_skill6_awakening_sheet_1798378917072.jpg"),
    "s7_fr":   os.path.join(pe.BRAIN_DIR, "dragon_lancer_skill7_heavenly_dragon_rush_sheet_1798378708978.jpg"),
    "s7_br":   os.path.join(pe.BRAIN_DIR, "dragon_lancer_skill7_sheet_v2_1798379117365.jpg"),
    "s8_fr":   os.path.join(pe.BRAIN_DIR, "dragon_lancer_skill8_ascension_sheet_1798378773143.jpg"),
    "s8_br":   os.path.join(pe.BRAIN_DIR, "dragon_lancer_br_skill8_sheet_1798379177596.jpg"),
}


# ---------------------------------------------------------------------------
# Custom 24F 96x96 1px-outlined 2단계 클린 스테인드글라스 Dragon Lance VFX (7 bespoke sheets!)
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


def build_vfx_dl_spear_throw(out_path):
    """24F 96x96 Azure Dragon Javelin Projectile (F0..F7 fly, F8..F23 azure-gold burst impact)."""
    W, H, N = 96, 96, 24
    strip = Image.new("RGBA", (W * N, H), (0, 0, 0, 0))
    for f in range(N):
        c = np.zeros((H, W, 4), dtype=np.uint8)
        if f < 8:
            # Blazing sapphire-gold flying dragon lance bolt with spinning spiral wake!
            p = f / 7.0
            pe.draw_sg_line(c, 22, 48, 72, 48, half_w=2.8, primary="pri", add_rim=True, theme=THEME_08)
            pe.draw_sg_line(c, 52, 48, 76, 48, half_w=1.8, primary="sec", add_rim=False, theme=THEME_08)
            _draw_diamond(c, 74, 48, 6, 4, THEME_08["core"])
            pe.draw_sg_arc(c, 46, 48, 7, 13, -180, 180, thick=1.8, primary="sec", add_rim=True, theme=THEME_08)
            pe.draw_star_glint(c, 74, 48, radius=4 if (f % 2 == 0) else 3, theme=THEME_08)
            c = _outline_1px(c, THEME_08["rim"])
        else:
            # Explosive azure-gold spear pierce burst on target (F8..F23)
            p = (f - 8) / 15.0
            if f <= 17:
                r = 10 + 26 * (1.0 - (1.0 - min(1.0, p * 1.4)) ** 2)
                pe.draw_sg_arc(c, 48, 48, r, r * 0.85, -180, 180, thick=max(1.4, 3.8 * (1.0 - 0.65 * p)), primary="pri", add_rim=(f <= 14), fade=(f > 14), theme=THEME_08)
                pe.draw_sg_line(c, 20, 48, 76, 48, half_w=max(1.2, 3.2 * (1.0 - p)), primary="sec", add_rim=(f <= 13), theme=THEME_08)
            for k in range(6):
                ang = math.radians(k * 60 + 20 * p)
                dist = 8 + 30 * (p ** 0.72)
                sx, sy = 48 + math.cos(ang) * dist, 48 + math.sin(ang) * dist
                rad = max(1, int(round(3.4 * (1.0 - 0.75 * p))))
                if f <= 20:
                    _draw_diamond(c, sx, sy, rad, rad, THEME_08["sec"] if k % 2 == 0 else THEME_08["pri"])
            if f <= 13:
                pe.draw_star_glint(c, 48, 48, radius=6 if f <= 10 else 4, theme=THEME_08)
            if f <= 18:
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
        if f <= 7:
            p = f / 7.0
            y_top = int(6 + 22 * p)
            y_bot = int(min(70, 26 + 48 * min(1.0, p * 1.8)))
            hw = max(1.8, 5.5 * (1.0 - 0.55 * p))
            pe.draw_sg_line(c, 48, y_top, 48, y_bot, half_w=hw, primary="pri", add_rim=True, theme=THEME_08)
            pe.draw_sg_line(c, 48, y_top + 4, 48, y_bot, half_w=max(1.0, hw * 0.48), primary="sec", add_rim=False, theme=THEME_08)
        if 3 <= f <= 17:
            p = (f - 3) / 14.0
            r_out = 10 + 32 * (1.0 - (1.0 - p) ** 2)
            r_in = 6 + 22 * (1.0 - (1.0 - p) ** 2)
            pe.draw_sg_arc(c, 48, 68, r_out, r_out * 0.30, -180, 180, thick=max(1.4, 3.8 * (1.0 - 0.65 * p)), primary="pri", add_rim=(f <= 11), fade=(f > 11), theme=THEME_08)
            if f <= 13:
                pe.draw_sg_arc(c, 48, 68, r_in, r_in * 0.30, -180, 180, thick=max(1.2, 2.8 * (1.0 - 0.6 * p)), primary="sec", add_rim=(f <= 9), fade=(f > 9), theme=THEME_08)
        if 4 <= f <= 15:
            p = (f - 4) / 11.0
            for dx, h_mul, col_k in ((-22, 0.72, "pri"), (-11, 0.92, "sec"), (0, 1.15, "pri"), (11, 0.92, "sec"), (22, 0.72, "pri")):
                rise = math.sin(min(1.0, p) * math.pi)
                sp_h = 26 * h_mul * rise
                if sp_h >= 3.0:
                    x0 = 48 + int(dx * (0.7 + 0.45 * p))
                    pe.draw_sg_line(c, x0, 68, x0 + int(dx * 0.18), int(68 - sp_h), half_w=max(1.3, 2.6 * rise), primary=col_k, add_rim=(f <= 11), theme=THEME_08)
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
        if f <= 18:
            p = f / 18.0
            rx = 16 + 22 * (1.0 - (1.0 - min(1.0, p * 1.4)) ** 2)
            pe.draw_sg_arc(c, 48, 72, rx, rx * 0.28, -180, 180, thick=max(1.4, 3.2 * (1.0 - 0.55 * p)), primary="sec", add_rim=(f <= 12), fade=(f > 12), theme=THEME_08)
        if 2 <= f <= 16:
            p = (f - 2) / 14.0
            rad = 14 + 24 * (p ** 0.75)
            pe.draw_sg_arc(c, 48, 54, rad, rad * 0.84, -180, 180, thick=max(1.3, 3.6 * (1.0 - 0.65 * p)), primary="pri", add_rim=(f <= 10), fade=(f > 10), theme=THEME_08)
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


def build_vfx_dl_dragon_aura(out_path):
    """24F 96x96 Dragon Spirit Awakening Winged Aura Surge VFX (self_feet)."""
    W, H, N = 96, 96, 24
    strip = Image.new("RGBA", (W * N, H), (0, 0, 0, 0))
    for f in range(N):
        c = np.zeros((H, W, 4), dtype=np.uint8)
        p = f / float(N - 1)
        if f <= 19:
            rx = 15 + 24 * (1.0 - (1.0 - min(1.0, p * 1.4)) ** 2)
            pe.draw_sg_arc(c, 48, 72, rx, rx * 0.28, -180, 180, thick=max(1.3, 3.4 * (1.0 - 0.55 * p)), primary="sec", add_rim=(f <= 13), fade=(f > 13), theme=THEME_08)
        # Rising twin azure dragon-wing crescents unfurling upward on left & right!
        if 2 <= f <= 17:
            pw = (f - 2) / 15.0
            w_rad = 14 + 18 * (pw ** 0.7)
            y_wing = int(58 - 16 * pw)
            pe.draw_sg_arc(c, 34, y_wing, w_rad * 0.75, w_rad * 1.15, 115, 245, thick=max(1.4, 3.6 * (1.0 - 0.6 * pw)), primary="pri", add_rim=(f <= 11), fade=(f > 11), theme=THEME_08)
            pe.draw_sg_arc(c, 62, y_wing, w_rad * 0.75, w_rad * 1.15, -65, 65, thick=max(1.4, 3.6 * (1.0 - 0.6 * pw)), primary="pri", add_rim=(f <= 11), fade=(f > 11), theme=THEME_08)
        # Rising dragon-flame spirit ribbons + star motes
        if 1 <= f <= 21:
            for k, ox in enumerate((-22, -10, 0, 10, 22)):
                sy = int(70 - 54 * p - (k % 2) * 6)
                if 10 <= sy <= 74:
                    pe.draw_star_glint(c, 48 + ox, sy, radius=3 if (f <= 10 and k == 2) else (2 if f <= 16 else 1), theme=THEME_08)
        if f <= 15:
            c = _outline_1px(c, THEME_08["rim"])
        strip.paste(Image.fromarray(c, "RGBA"), (f * W, 0))
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    strip.save(out_path)


def build_vfx_dl_fang_rush(out_path):
    """24F 96x96 Heavenly Dragon Spiral Rush Piercing Cone VFX (target_hitbox)."""
    W, H, N = 96, 96, 24
    strip = Image.new("RGBA", (W * N, H), (0, 0, 0, 0))
    for f in range(N):
        c = np.zeros((H, W, 4), dtype=np.uint8)
        p = f / float(N - 1)
        if f <= 12:
            pr = f / 12.0
            # Piercing horizontal sapphire-gold drill beam + concentric shock rings!
            pe.draw_sg_line(c, 12, 54, 84, 54, half_w=max(1.4, 4.6 * (1.0 - 0.55 * pr)), primary="pri", add_rim=(f <= 8), theme=THEME_08)
            pe.draw_sg_line(c, 22, 54, 86, 54, half_w=max(1.0, 2.4 * (1.0 - 0.5 * pr)), primary="sec", add_rim=False, theme=THEME_08)
            for rx_o, ry_o, cx_o in ((7, 15, 36 + int(16 * pr)), (9, 20, 52 + int(14 * pr))):
                pe.draw_sg_arc(c, min(80, cx_o), 54, rx_o, ry_o, -180, 180, thick=max(1.3, 2.8 * (1.0 - 0.55 * pr)), primary="sec", add_rim=(f <= 8), fade=(f > 8), theme=THEME_08)
        if 2 <= f <= 19:
            ps = (f - 2) / 17.0
            for k in range(6):
                ang = math.radians(-50 + k * 20)
                dist = 10 + 34 * (ps ** 0.72)
                sx = int(round(36 + math.cos(ang) * dist))
                sy = int(round(54 + math.sin(ang) * dist * 0.75))
                if 6 <= sx < 90 and 6 <= sy < 90:
                    _draw_diamond(c, sx, sy, max(1, int(round(3.2 * (1.0 - 0.7 * ps)))), max(1, int(round(2.4 * (1.0 - 0.7 * ps)))), THEME_08["pri"] if k % 2 == 0 else THEME_08["sec"])
        if 1 <= f <= 7:
            pe.draw_star_glint(c, 64, 54, radius=6 if f <= 3 else 4, theme=THEME_08)
        if f <= 15:
            c = _outline_1px(c, THEME_08["rim"])
        strip.paste(Image.fromarray(c, "RGBA"), (f * W, 0))
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    strip.save(out_path)


def build_vfx_dl_dragon_cataclysm(out_path):
    """24F 96x96 Ultimate Azure Dragon Ascension Cataclysm Pillar + Twin Winged Shockwaves."""
    W, H, N = 96, 96, 24
    strip = Image.new("RGBA", (W * N, H), (0, 0, 0, 0))
    for f in range(N):
        c = np.zeros((H, W, 4), dtype=np.uint8)
        # Colossal sky-splitting azure-gold dragon lance pillar (F0..F10)
        if f <= 10:
            p = f / 10.0
            hw = max(2.0, 7.2 * (1.0 - 0.55 * p))
            pe.draw_sg_line(c, 48, 4, 48, 70, half_w=hw, primary="pri", add_rim=(f <= 7), theme=THEME_08)
            pe.draw_sg_line(c, 48, 4, 48, 70, half_w=max(1.2, hw * 0.48), primary="sec", add_rim=False, theme=THEME_08)
        # Triple concentric dragoon floor shockwaves (F2..F20)
        if 2 <= f <= 20:
            p = (f - 2) / 18.0
            r1 = 12 + 34 * (1.0 - (1.0 - p) ** 2)
            r2 = 8 + 24 * (1.0 - (1.0 - p) ** 2)
            pe.draw_sg_arc(c, 48, 69, r1, r1 * 0.28, -180, 180, thick=max(1.4, 4.0 * (1.0 - 0.65 * p)), primary="pri", add_rim=(f <= 13), fade=(f > 13), theme=THEME_08)
            if f <= 16:
                pe.draw_sg_arc(c, 48, 69, r2, r2 * 0.28, -180, 180, thick=max(1.2, 3.0 * (1.0 - 0.6 * p)), primary="sec", add_rim=(f <= 11), fade=(f > 11), theme=THEME_08)
        # Twin crossed heavenly dragon-wing halos expanding mid-air (F3..F16)
        if 3 <= f <= 16:
            pw = (f - 3) / 13.0
            rx = 16 + 24 * (pw ** 0.72)
            pe.draw_sg_arc(c, 48, 46, rx, rx * 0.75, -135, 35, thick=max(1.4, 3.8 * (1.0 - 0.6 * pw)), primary="sec", add_rim=(f <= 10), fade=(f > 10), theme=THEME_08)
            pe.draw_sg_arc(c, 48, 46, rx, rx * 0.75, 145, 315, thick=max(1.4, 3.8 * (1.0 - 0.6 * pw)), primary="pri", add_rim=(f <= 10), fade=(f > 10), theme=THEME_08)
        # 7 erupting crystal dragon-flame spires (F4..F17)
        if 4 <= f <= 17:
            pe_t = (f - 4) / 13.0
            rise = math.sin(min(1.0, pe_t) * math.pi)
            for dx, hm, ck in ((-28, 0.65, "pri"), (-19, 0.85, "sec"), (-9, 1.02, "pri"), (0, 1.25, "sec"), (9, 1.02, "pri"), (19, 0.85, "sec"), (28, 0.65, "pri")):
                sp_h = 32 * hm * rise
                if sp_h >= 3.0:
                    x0 = 48 + int(dx * (0.72 + 0.4 * pe_t))
                    pe.draw_sg_line(c, x0, 69, x0 + int(dx * 0.22), int(69 - sp_h), half_w=max(1.3, 2.8 * rise), primary=ck, add_rim=(f <= 12), theme=THEME_08)
        if 2 <= f <= 9:
            pe.draw_star_glint(c, 48, 66, radius=7 if f <= 5 else 4, theme=THEME_08)
        if 13 <= f <= 23:
            pm = (f - 13) / 10.0
            for k, ox in enumerate((-26, -14, -4, 8, 18, 26)):
                sy = int(66 - 48 * pm - (k % 3) * 6)
                if 6 <= sy <= 72:
                    pe.draw_star_glint(c, 48 + ox, sy, radius=2 if f < 19 else 1, theme=THEME_08)
        if f <= 16:
            c = _outline_1px(c, THEME_08["rim"])
        strip.paste(Image.fromarray(c, "RGBA"), (f * W, 0))
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    strip.save(out_path)


VFX_OUT_DIR = os.path.join(pe.PARTY8_DIR, "08_dragon_lancer", "Animations", "Attacks", "VFX")
VFX_SPECS = {
    "vfx_dl_dragon_sweep":     {"path": os.path.join(VFX_OUT_DIR, "vfx_dl_dragon_sweep", "vfx_dl_dragon_sweep_Sheet.png"), "frames": 24, "fps": 24, "size": 96, "pivotX": 48, "pivotY": 56},
    "vfx_dl_spear_throw":      {"path": os.path.join(VFX_OUT_DIR, "vfx_dl_spear_throw", "vfx_dl_spear_throw_Sheet.png"), "frames": 24, "fps": 24, "size": 96, "pivotX": 48, "pivotY": 48, "projFlyFrames": 8, "impactStart": 8, "speed": 275},
    "vfx_dl_sky_dive":         {"path": os.path.join(VFX_OUT_DIR, "vfx_dl_sky_dive", "vfx_dl_sky_dive_Sheet.png"), "frames": 24, "fps": 24, "size": 96, "pivotX": 48, "pivotY": 66},
    "vfx_dl_scale_parry":      {"path": os.path.join(VFX_OUT_DIR, "vfx_dl_scale_parry", "vfx_dl_scale_parry_Sheet.png"), "frames": 24, "fps": 24, "size": 96, "pivotX": 48, "pivotY": 72},
    "vfx_dl_dragon_aura":      {"path": os.path.join(VFX_OUT_DIR, "vfx_dl_dragon_aura", "vfx_dl_dragon_aura_Sheet.png"), "frames": 24, "fps": 24, "size": 96, "pivotX": 48, "pivotY": 72},
    "vfx_dl_fang_rush":        {"path": os.path.join(VFX_OUT_DIR, "vfx_dl_fang_rush", "vfx_dl_fang_rush_Sheet.png"), "frames": 24, "fps": 24, "size": 96, "pivotX": 48, "pivotY": 56},
    "vfx_dl_dragon_cataclysm": {"path": os.path.join(VFX_OUT_DIR, "vfx_dl_dragon_cataclysm", "vfx_dl_dragon_cataclysm_Sheet.png"), "frames": 24, "fps": 24, "size": 96, "pivotX": 48, "pivotY": 66},
}

SKILLS = [
    dict(
        slug="01_dragon_pierce", key="1-1", ko="용아 연격", en="Dragon Pierce",
        fps=12.0, hit_frame=2, vfx_id="vfx_dl_dragon_sweep", vfx_mode="target_hitbox",
        rows=1, cols=6, recover_idx=5,
        phases=["F0 Chamber", "F1 Thrust!", "F2 Full Pierce!", "F3 Retract", "F4 Settle", "F5 Recover"],
        lunge_x=[-1, 3, 5, 2, 1, 0], jump_y=[0, 0, 0, 0, 0, 0],
        fr_key="s1_fr", br_key="s1_br",
    ),
    dict(
        slug="05_azure_spear_throw", key="1-2", ko="창룡 투창", en="Azure Spear Throw",
        fps=12.0, hit_frame=2, vfx_id="vfx_dl_spear_throw", vfx_mode="projectile",
        rows=1, cols=6, recover_idx=5,
        phases=["F0 Ready", "F1 Cock Back", "F2 Hurl Lance!", "F3 Follow", "F4 Draw", "F5 Recover"],
        lunge_x=[0, -2, 3, 3, 1, 0], jump_y=[0, 0, 0, 0, 0, 0],
        fr_key="s5_fr", br_key="s5_br",
    ),
    dict(
        slug="02_sky_dragon_dive", key="2-1", ko="창룡 강하", en="Sky Dragon Dive",
        fps=12.0, hit_frame=4, vfx_id="vfx_dl_sky_dive", vfx_mode="target_hitbox",
        air_frames=[2, 3],
        rows=2, cols=4, recover_idx=7,
        phases=["F0 Coil", "F1 Launch", "F2 Sky Apex!", "F3 Meteor Dive", "F4 Slam Impact!", "F5 Hold", "F6 Rise", "F7 Recover"],
        lunge_x=[0, 1, 2, 4, 5, 5, 2, 0], jump_y=[0, -5, -10, -5, 0, 0, 0, 0],
        fr_key="s2_fr", br_key="s2_br",
    ),
    dict(
        slug="03_dragon_sweep", key="2-2", ko="용미 회전참", en="Dragon Tail Sweep",
        fps=12.0, hit_frame=2, vfx_id="vfx_dl_dragon_sweep", vfx_mode="target_hitbox",
        rows=1, cols=6, recover_idx=5,
        phases=["F0 Coil", "F1 High Arc", "F2 Wide Cleave!", "F3 Low Follow", "F4 Rebound", "F5 Recover"],
        lunge_x=[-1, 1, 4, 3, 1, 0], jump_y=[0, 0, 0, 0, 0, 0],
        fr_key="s3_fr", br_key="s3_br",
    ),
    dict(
        slug="04_dragon_roar_parry", key="3-1", ko="용린 반격", en="Dragon Scale Parry",
        fps=12.0, hit_frame=2, vfx_id="vfx_dl_scale_parry", vfx_mode="self_feet",
        rows=1, cols=6, recover_idx=5,
        phases=["F0 Guard", "F1 Absorb", "F2 Roar Burst!", "F3 Hold", "F4 Ease", "F5 Recover"],
        lunge_x=[0, -1, 0, 0, 0, 0], jump_y=[0, 0, 0, 0, 0, 0],
        fr_key="s4_fr", br_key="s4_br",
    ),
    dict(
        slug="06_dragon_spirit_buff", key="3-2", ko="용혼 각성", en="Dragon Spirit Awakening",
        fps=12.0, hit_frame=2, vfx_id="vfx_dl_dragon_aura", vfx_mode="self_feet",
        rows=1, cols=6, recover_idx=5,
        phases=["F0 Gather", "F1 Coil Power", "F2 Skyward Roar!", "F3 Hold Aura", "F4 Lower", "F5 Recover"],
        lunge_x=[0, 0, 0, 0, 0, 0], jump_y=[0, 0, 0, 0, 0, 0],
        fr_key="s6_fr", br_key="s6_br",
    ),
    dict(
        slug="07_crimson_fang_rush", key="4-1", ko="천룡 돌진", en="Heavenly Dragon Rush",
        fps=12.0, hit_frame=2, vfx_id="vfx_dl_fang_rush", vfx_mode="target_hitbox",
        rows=1, cols=6, recover_idx=5,
        phases=["F0 Crouch Coil", "F1 Dash Drive", "F2 Spiral Impale!", "F3 Slide Brake", "F4 Rise", "F5 Recover"],
        lunge_x=[-1, 3, 7, 5, 1, 0], jump_y=[0, 0, 0, 0, 0, 0],
        fr_key="s7_fr", br_key="s7_br",
    ),
    dict(
        slug="08_azure_dragon_ascension", key="4-2", ko="창천 용신강림", en="Azure Dragon Ascension",
        fps=12.0, hit_frame=4, vfx_id="vfx_dl_dragon_cataclysm", vfx_mode="target_hitbox",
        air_frames=[1, 2, 3],
        rows=2, cols=4, recover_idx=7,
        phases=["F0 Deep Coil", "F1 Skyward Soar", "F2 Dragon Apex!", "F3 Plunge Dive", "F4 Cataclysm!", "F5 Hold", "F6 Pull Out", "F7 Recover"],
        lunge_x=[0, 1, 2, 4, 6, 6, 2, 0], jump_y=[0, -6, -11, -5, 0, 0, 0, 0],
        fr_key="s8_fr", br_key="s8_br",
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
            pe.draw_sg_line(over, max(48, rx - 12), ry, min(93, rx + 13), ry, half_w=3.2, primary="sec", add_rim=True, theme=THEME_08)
            pe.draw_sg_arc(over, min(84, rx - 2), ry, 6, 13, -180, 180, thick=2.0, primary="pri", add_rim=True, theme=THEME_08)
            pe.draw_star_glint(over, min(92, rx + 3), ry, radius=4, theme=THEME_08)
        elif fi == 3:
            pe.draw_sg_arc(over, min(84, rx), ry, 6, 12, -180, 180, thick=1.3, primary="pri", add_rim=False, fade=True, theme=THEME_08)

    elif slug == "05_azure_spear_throw":
        if fi == 1:
            pe.draw_star_glint(over, min(90, rx), max(12, ry), radius=3, theme=THEME_08)
        elif fi == 2:
            # Blazing sapphire-gold javelin launch cone right off the forward spear tip!
            pe.draw_sg_line(over, max(46, rx - 10), ry, min(93, rx + 17), ry, half_w=2.8, primary="pri", add_rim=True, theme=THEME_08)
            pe.draw_sg_arc(over, min(86, rx + 1), ry, 5, 13, -180, 180, thick=2.0, primary="sec", add_rim=True, theme=THEME_08)
            pe.draw_star_glint(over, min(92, rx + 2), ry, radius=4, theme=THEME_08)
        elif fi == 3:
            pe.draw_sg_arc(over, min(88, rx + 3), ry, 6, 14, -180, 180, thick=1.3, primary="pri", add_rim=False, fade=True, theme=THEME_08)

    elif slug == "02_sky_dragon_dive":
        if fi == 2:
            pe.draw_star_glint(over, min(90, rx), ry, radius=3, theme=THEME_08)
        elif fi == 3:
            pe.draw_sg_line(over, max(16, rx - 20), max(10, ry - 20), min(92, rx + 3), min(88, ry + 3), half_w=3.0, primary="pri", add_rim=True, theme=THEME_08)
            pe.draw_star_glint(over, min(91, rx + 1), min(88, ry + 1), radius=3, theme=THEME_08)
        elif fi == 4:
            pe.draw_sg_arc(under, 56, 76, 26, 6, -180, 180, thick=2.6, primary="pri", add_rim=True, theme=THEME_08)
            pe.draw_sg_arc(over, 56, 72, 20, 16, -155, -25, thick=3.2, primary="sec", add_rim=True, theme=THEME_08)
            pe.draw_star_glint(over, min(91, rx), min(86, ry), radius=4, theme=THEME_08)
        elif fi == 5:
            pe.draw_sg_arc(under, 56, 76, 28, 7, -180, 180, thick=1.5, primary="sec", add_rim=False, fade=True, theme=THEME_08)

    elif slug == "03_dragon_sweep":
        if fi == 1:
            pe.draw_star_glint(over, min(90, rx), max(10, ry), radius=3, theme=THEME_08)
        elif fi == 2:
            cx, cy = 50, 56
            rad_x = max(22, min(33, (rx - cx) + 5))
            pe.draw_sg_arc(over, cx, cy, rad_x, 22, -104, 52, thick=4.0, primary="pri", add_rim=True, theme=THEME_08)
            pe.draw_star_glint(over, min(91, rx + 1), ry, radius=3, theme=THEME_08)
        elif fi == 3:
            cx, cy = 50, 58
            rad_x = max(20, min(31, (rx - cx) + 4))
            pe.draw_sg_arc(over, cx, cy, rad_x, 18, -32, 76, thick=2.3, primary="sec", add_rim=False, fade=True, theme=THEME_08)

    elif slug == "04_dragon_roar_parry":
        if fi == 1:
            pe.draw_star_glint(over, min(88, rx), ry, radius=3, theme=THEME_08)
        elif fi == 2:
            pe.draw_sg_arc(under, 48, 76, 22, 6, -180, 180, thick=2.4, primary="sec", add_rim=True, theme=THEME_08)
            pe.draw_sg_arc(over, 48, 56, 24, 19, -180, 180, thick=2.2, primary="pri", add_rim=True, theme=THEME_08)
            pe.draw_star_glint(over, tx, max(6, ty), radius=4, theme=THEME_08)
        elif fi == 3:
            pe.draw_sg_arc(under, 48, 76, 25, 6, -180, 180, thick=1.4, primary="pri", add_rim=False, fade=True, theme=THEME_08)
            pe.draw_star_glint(over, tx, max(6, ty), radius=2, theme=THEME_08)

    elif slug == "06_dragon_spirit_buff":
        if fi == 1:
            pe.draw_star_glint(over, 48, 58, radius=2, theme=THEME_08)
        elif fi == 2:
            # Heroic skyward dragon-spirit beacon + royal-gold ground crest + twin azure wing glints!
            pe.draw_sg_arc(under, 48, 76, 22, 6, -180, 180, thick=2.4, primary="sec", add_rim=True, theme=THEME_08)
            pe.draw_sg_arc(over, tx, max(8, ty + 2), 9, 4, -180, 180, thick=2.0, primary="pri", add_rim=True, theme=THEME_08)
            pe.draw_star_glint(over, tx, max(6, ty), radius=4, theme=THEME_08)
            pe.draw_star_glint(over, 26, 54, radius=3, theme=THEME_08)
            pe.draw_star_glint(over, 70, 54, radius=3, theme=THEME_08)
        elif fi == 3:
            pe.draw_sg_arc(under, 48, 76, 25, 6, -180, 180, thick=1.5, primary="pri", add_rim=False, fade=True, theme=THEME_08)
            pe.draw_sg_arc(over, tx, max(8, ty + 2), 12, 4, -180, 180, thick=1.3, primary="sec", add_rim=False, fade=True, theme=THEME_08)

    elif slug == "07_crimson_fang_rush":
        if fi == 1:
            pe.draw_sg_line(over, max(44, rx - 14), ry, min(92, rx + 8), ry, half_w=2.0, primary="pri", add_rim=True, theme=THEME_08)
            pe.draw_star_glint(over, min(91, rx + 1), ry, radius=3, theme=THEME_08)
        elif fi == 2:
            # Blistering spiral dash-skewer cone + twin sapphire-gold shock rings!
            pe.draw_sg_line(over, max(42, rx - 16), ry, min(93, rx + 16), ry, half_w=3.4, primary="pri", add_rim=True, theme=THEME_08)
            pe.draw_sg_arc(over, min(84, rx - 4), ry, 6, 15, -180, 180, thick=2.2, primary="sec", add_rim=True, theme=THEME_08)
            pe.draw_star_glint(over, min(92, rx + 2), ry, radius=4, theme=THEME_08)
        elif fi == 3:
            pe.draw_sg_line(over, max(46, rx - 10), ry, min(93, rx + 11), ry, half_w=1.5, primary="sec", add_rim=False, theme=THEME_08)
            pe.draw_sg_arc(over, min(86, rx - 2), ry, 7, 14, -180, 180, thick=1.3, primary="pri", add_rim=False, fade=True, theme=THEME_08)

    elif slug == "08_azure_dragon_ascension":
        if fi == 1:
            pe.draw_sg_arc(under, 48, 76, 17, 4, -180, 180, thick=1.8, primary="pri", add_rim=True, theme=THEME_08)
            pe.draw_star_glint(over, min(90, rx), max(8, ry), radius=3, theme=THEME_08)
        elif fi == 2:
            # Twin azure-gold dragoon wing halo behind soaring overhead spear!
            pe.draw_sg_arc(under, 48, 44, 24, 20, -180, 180, thick=2.2, primary="sec", add_rim=True, theme=THEME_08)
            pe.draw_star_glint(over, min(90, rx), max(8, ry), radius=4, theme=THEME_08)
        elif fi == 3:
            # Blistering diagonal meteor dragon-lance plunge streak!
            pe.draw_sg_line(over, max(14, rx - 24), max(8, ry - 22), min(92, rx + 4), min(88, ry + 4), half_w=3.4, primary="pri", add_rim=True, theme=THEME_08)
            pe.draw_star_glint(over, min(91, rx + 1), min(88, ry + 1), radius=4, theme=THEME_08)
        elif fi == 4:
            # Cataclysmic dragoon hero-landing dual shockwave + explosive azure-gold wing arc BEHIND hero so her face shines!
            pe.draw_sg_arc(under, 56, 76, 28, 7, -180, 180, thick=2.8, primary="sec", add_rim=True, theme=THEME_08)
            pe.draw_sg_arc(under, 56, 68, 25, 20, -162, -18, thick=3.8, primary="pri", add_rim=True, theme=THEME_08)
            pe.draw_sg_arc(under, 56, 72, 20, 15, -152, -28, thick=2.4, primary="sec", add_rim=False, theme=THEME_08)
            pe.draw_star_glint(over, min(91, rx), min(86, ry), radius=4, theme=THEME_08)
        elif fi == 5:
            pe.draw_sg_arc(under, 56, 76, 30, 7, -180, 180, thick=1.6, primary="pri", add_rim=False, fade=True, theme=THEME_08)
            pe.draw_sg_arc(under, 56, 68, 27, 21, -150, -30, thick=1.6, primary="sec", add_rim=False, fade=True, theme=THEME_08)

    return pe.composite_layers(under, arr, over)


def harmonize_run_fr_faces_08(run_fr_imgs):
    """
    Unify 08_dragon_lancer Run FR faces to match Run F1 cleanly:
      - Fixes Run F5 where auto eye-lock shifted lx 1px left (lx=32 vs F0..F4 lx=33) and left
        wide skin forehead + pale-grey sclera bleed on the right eye.
      - Cleans stray pale-grey sclera-bleed dots inside the face band across F0..F5 while
        keeping every frame's authentic twin-tail bounce, stride bob, and hair silhouette intact!
    """
    arrs = [np.array(im) for im in run_fr_imgs]

    def find_eye_pos(arr):
        a = arr[:, :, 3] >= 128
        rgb = arr[:, :, :3].astype(int)
        m = a & (rgb[:, :, 0] == 46) & (rgb[:, :, 1] == 82) & (rgb[:, :, 2] == 196)
        m[46:, :] = False
        eys, exs = np.where(m)
        if len(eys) == 0:
            return None
        return int(eys.min()), int(exs.min()) - 1

    f1_pos = find_eye_pos(arrs[1])
    if f1_pos is None:
        return run_fr_imgs
    ey1, lx1 = f1_pos  # (36, 33)

    # Clean Run F1's own subtle 1px pale-grey dot at (lx1-1, ey1) into soft hair shadow for an even crisper reference
    f1_ref = arrs[1].copy()
    COL_HAIR_MID = np.array([88, 80, 154, 255], dtype=np.uint8)
    COL_HAIR_DK  = np.array([58, 52, 114, 255], dtype=np.uint8)

    # Extract Run F1's clean face+inner-bangs patch (dy=-3..+3, dx=-1..+7) anchored at (ey1, lx1)
    dy0, dy1 = -3, 3
    dx0, dx1 = -1, 7
    patch = f1_ref[ey1 + dy0:ey1 + dy1 + 1, lx1 + dx0:lx1 + dx1 + 1].copy()

    # Stamp Run F1's exact face patch onto Run F5 aligned to lx1 (=33) at F5's own vertical bob ey5!
    f5_pos = find_eye_pos(arrs[5])
    if f5_pos is not None:
        ey5, _ = f5_pos
        H, W = arrs[5].shape[:2]
        for py in range(patch.shape[0]):
            ty = ey5 + dy0 + py
            if not (0 <= ty < H):
                continue
            for px in range(patch.shape[1]):
                tx = lx1 + dx0 + px
                if 0 <= tx < W and patch[py, px, 3] >= 128:
                    arrs[5][ty, tx] = patch[py, px]
        # Ensure right side of F5's cheek (lx1+7, ey5..ey5+2) blends smoothly with indigo hair instead of stray grey
        for yy in (ey5, ey5 + 1):
            r_, g_, b_, al_ = arrs[5][yy, lx1 + 7]
            if al_ >= 128 and (int(r_), int(g_), int(b_)) in ((206, 208, 224), (234, 236, 244), (250, 250, 254)):
                arrs[5][yy, lx1 + 7] = COL_HAIR_DK

    # Also clean stray pale-grey dot between eyes on ey-1 (F0, F2) so all 6 Run frames read cleanly!
    for fi in range(len(arrs)):
        pos = find_eye_pos(arrs[fi])
        if pos is None:
            continue
        ey, lx = pos
        for bx in (lx + 2, lx + 3):
            r_, g_, b_, al_ = arrs[fi][ey - 1, bx]
            if al_ >= 128 and (int(r_), int(g_), int(b_)) in ((206, 208, 224), (234, 236, 244), (250, 250, 254)):
                arrs[fi][ey - 1, bx] = COL_HAIR_MID

    return [Image.fromarray(a, "RGBA") for a in arrs]


def main():
    # 1. Build all 7 bespoke 24F 96x96 1px-outlined stained-glass Dragon Lance VFX sheets!
    build_vfx_dl_dragon_sweep(VFX_SPECS["vfx_dl_dragon_sweep"]["path"])
    build_vfx_dl_spear_throw(VFX_SPECS["vfx_dl_spear_throw"]["path"])
    build_vfx_dl_sky_dive(VFX_SPECS["vfx_dl_sky_dive"]["path"])
    build_vfx_dl_scale_parry(VFX_SPECS["vfx_dl_scale_parry"]["path"])
    build_vfx_dl_dragon_aura(VFX_SPECS["vfx_dl_dragon_aura"]["path"])
    build_vfx_dl_fang_rush(VFX_SPECS["vfx_dl_fang_rush"]["path"])
    build_vfx_dl_dragon_cataclysm(VFX_SPECS["vfx_dl_dragon_cataclysm"]["path"])
    print("  [CUSTOM VFX OK] Built 7 bespoke 24F Dragon Lance stained-glass VFX sheets.")

    # 2. Extract Base, Run, and all 8 Signature Skills (preserving Dragon Lancer's natural beloved face!)
    base_fr = pe.extract_single_standing_base(RAW["base_fr"], PAL_08, CHAR_CFG["eye_top"], CHAR_CFG["eye_bot"], CHAR_CFG["hair_bang"], is_back=False)
    base_br = pe.extract_single_standing_base(RAW["base_br"], PAL_08, CHAR_CFG["eye_top"], CHAR_CFG["eye_bot"], CHAR_CFG["hair_bang"], is_back=True)
    run_fr = harmonize_run_fr_faces_08(pe.extract_run_strip(RAW["run_fr"], PAL_08, CHAR_CFG["eye_top"], CHAR_CFG["eye_bot"], CHAR_CFG["hair_bang"], is_back=False))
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
