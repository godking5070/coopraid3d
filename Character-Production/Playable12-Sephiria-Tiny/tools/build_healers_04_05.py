"""
Build complete 9-Key Skill Animations (17 each) + Separated Target/Ally Hitbox VFX (8 each)
for the 2 Healers in Playable12-Sephiria-Tiny:
  - 04_chronomancer (시간술사 · 실반 오라클 9키)
  - 05_bard (음유시인 · 세라픽 바드 9키)
"""
from __future__ import annotations

import math
from PIL import Image
from sephiria_skill_engine import (
    CANVAS, SHINE, IVORY, GOLD_W, GOLD_L, GOLD, GOLD_S, GOLD_D, OUT,
    new_buf, put, rect, line_px, outline_im, blit_centered, tint_sprite,
    load_char_base, compose_frame, export_character_package,
    draw_sparkle, draw_ground_ring, draw_dome_barrier, draw_star_burst,
    draw_sky_pillar, draw_dust_puff, draw_music_note, draw_clock_gear,
    draw_leaf_petal, draw_beam_ray,
)

# ==============================================================================
# HEALER 1: 04_chronomancer (시간술사 · 실반 오라클 9키)
# ==============================================================================

MINT_W = (232, 255, 240, 255)
MINT_L = (154, 244, 182, 255)
MINT   = (74, 212, 128, 255)
MINT_D = (36, 134, 82, 255)
TEAL_L = (146, 238, 255, 255)
TEAL   = (68, 186, 236, 255)
ROSE_L = (255, 174, 206, 255)
ROSE   = (232, 88, 134, 255)


def load_04_assets() -> dict:
    a = load_char_base("04_chronomancer")
    a["main_glow"] = tint_sprite(a["main_idle"], (170, 255, 200), 0.48)
    a["main_gold"] = tint_sprite(a["main_idle"], (255, 238, 150), 0.52)
    a["main_cyan"] = tint_sprite(a["main_idle"], (150, 242, 255), 0.55)
    a["main_rose"] = tint_sprite(a["main_idle"], (255, 150, 195), 0.50)
    a["off_glow"] = tint_sprite(a["off_idle"], (255, 244, 170), 0.45)
    return a


def _c04(a, is_back, **kw):
    kw.setdefault("cape_col", (212, 200, 240, 255))
    kw.setdefault("cape_acc", GOLD_L)
    kw.setdefault("main_off", (12, -4))
    kw.setdefault("off_key", "off_idle")
    kw.setdefault("off_off", (-11, -3))
    kw.setdefault("main_front", False)
    kw.setdefault("off_front", False)
    return compose_frame(a, is_back, **kw)


def c04_1_1_light_leaf(a, is_back):
    """[1-1] 빛의 잎사귀 (6F): 시계 마법진 전개 후 청록 잎사귀 마탄 발사!"""
    out = []
    fg0 = new_buf()
    draw_sparkle(fg0, 44, 37, r=2, core=SHINE, edge=MINT_L)
    out.append(_c04(a, is_back, body_dx=-1, squash_y=1, main_key="main_glow", main_off=(10, -5), fg_vfx=fg0))

    fg1 = new_buf()
    draw_clock_gear(fg1, 45, 36, r=7, col=MINT, hi=MINT_W, hand_deg=-20)
    draw_leaf_petal(fg1, 52, 34, col=MINT, hi=MINT_W)
    draw_leaf_petal(fg1, 50, 39, col=GOLD, hi=GOLD_W)
    out.append(_c04(a, is_back, body_dx=2, lean_x=1, cape_flare=1, main_key="main_glow", main_off=(13, -5), off_key="off_glow", fg_vfx=fg1))

    fg2 = new_buf()
    draw_sparkle(fg2, 54, 35, r=3, core=SHINE, edge=MINT_L)
    draw_leaf_petal(fg2, 56, 33, col=MINT_L, hi=SHINE)
    line_px(fg2, 46, 36, 58, 34, MINT_W, 1)
    out.append(_c04(a, is_back, body_dx=2, lean_x=1, main_key="main_glow", main_off=(14, -5), fg_vfx=fg2))

    fg3 = new_buf()
    draw_sparkle(fg3, 52, 36, r=2, core=MINT_L, edge=GOLD_L)
    out.append(_c04(a, is_back, body_dx=1, main_key="main_idle", main_off=(13, -4), fg_vfx=fg3))
    out.append(_c04(a, is_back, body_dx=0, main_key="main_idle"))
    out.append(_c04(a, is_back, body_dx=0, main_key="main_idle"))
    return out


def c04_1_2_spirit_breath(a, is_back):
    """[1-2] 정령의 숨결 (6F): 회중시계와 마법진 공명, 에메랄드 정령 기류 방출!"""
    out = []
    fg0 = new_buf()
    draw_clock_gear(fg0, 21, 38, r=5, col=GOLD, hi=GOLD_W, hand_deg=-90)
    out.append(_c04(a, is_back, body_dx=-1, squash_y=1, main_key="main_glow", off_key="off_glow", off_off=(-11, -5), fg_vfx=fg0))

    bg1, fg1 = new_buf(), new_buf()
    draw_ground_ring(bg1, 32, 47, 13, 4, col=MINT, hi=MINT_W)
    draw_clock_gear(fg1, 46, 36, r=8, col=MINT, hi=SHINE, hand_deg=15)
    for oy in (-5, 0, 5):
        line_px(fg1, 44, 36 + oy, 59, 36 + oy // 2, MINT_W if oy == 0 else MINT_L, 1)
    out.append(_c04(a, is_back, body_dx=1, lean_x=1, cape_flare=2, tint_rgb=(160, 255, 200), tint_amt=0.18,
                    main_key="main_glow", main_off=(14, -6), off_key="off_glow", off_off=(-12, -5), bg_vfx=bg1, fg_vfx=fg1))

    bg2, fg2 = new_buf(), new_buf()
    draw_ground_ring(bg2, 32, 47, 16, 5, col=MINT_L, hi=SHINE)
    for lx, ly in [(50, 30), (56, 35), (52, 41)]:
        draw_leaf_petal(fg2, lx, ly, col=MINT, hi=MINT_W)
    draw_sparkle(fg2, 56, 36, r=3, core=SHINE, edge=MINT_L)
    out.append(_c04(a, is_back, body_dx=2, lean_x=1, cape_flare=2, tint_rgb=(160, 255, 200), tint_amt=0.22,
                    main_key="main_glow", main_off=(14, -5), off_key="off_glow", bg_vfx=bg2, fg_vfx=fg2))

    fg3 = new_buf()
    draw_sparkle(fg3, 50, 34, r=2, core=MINT_L, edge=GOLD_L)
    out.append(_c04(a, is_back, body_dx=1, main_key="main_idle", fg_vfx=fg3))
    out.append(_c04(a, is_back, body_dx=0))
    out.append(_c04(a, is_back, body_dx=0))
    return out


def c04_1_3_worldtree_echo(a, is_back):
    """[1-3] 세계수의 울림 (7F): 양손 시계 마법진을 높이 들어 황금-신록 공명파 발동! (타겟 폭발 VFX 분리)"""
    out = []
    out.append(_c04(a, is_back, body_dy=1, squash_y=1, main_key="main_gold", main_off=(11, -7), off_key="off_glow", off_off=(-10, -7)))
    bg1, fg1 = new_buf(), new_buf()
    draw_ground_ring(bg1, 32, 47, 14, 5, col=GOLD, hi=MINT_W, fill_rgba=(74, 212, 128, 45))
    draw_clock_gear(fg1, 32, 20, r=8, col=GOLD, hi=SHINE, hand_deg=-60)
    out.append(_c04(a, is_back, body_dy=-1, tint_rgb=(210, 255, 200), tint_amt=0.22,
                    main_key="main_gold", main_off=(12, -10), off_key="off_glow", off_off=(-11, -10), bg_vfx=bg1, fg_vfx=fg1))

    bg2, fg2 = new_buf(), new_buf()
    draw_ground_ring(bg2, 32, 47, 19, 6, col=MINT, hi=SHINE, fill_rgba=(154, 244, 182, 58))
    draw_clock_gear(fg2, 32, 19, r=10, col=GOLD_L, hi=SHINE, hand_deg=30)
    draw_sparkle(fg2, 18, 28, r=3, core=SHINE, edge=MINT_L)
    draw_sparkle(fg2, 46, 28, r=3, core=SHINE, edge=GOLD_L)
    out.append(_c04(a, is_back, body_dy=-2, cape_flare=2, tint_rgb=(220, 255, 200), tint_amt=0.30,
                    main_key="main_gold", main_off=(13, -11), off_key="off_glow", off_off=(-12, -11), bg_vfx=bg2, fg_vfx=fg2))

    bg3, fg3 = new_buf(), new_buf()
    draw_ground_ring(bg3, 32, 47, 16, 5, col=MINT_L, hi=GOLD_W)
    for lx, ly in [(20, 32), (44, 30), (32, 22)]:
        draw_leaf_petal(fg3, lx, ly, col=MINT, hi=SHINE)
    out.append(_c04(a, is_back, body_dy=-1, tint_rgb=(190, 255, 210), tint_amt=0.16,
                    main_key="main_glow", main_off=(12, -7), off_key="off_glow", off_off=(-11, -6), bg_vfx=bg3, fg_vfx=fg3))
    out.append(_c04(a, is_back, main_key="main_idle"))
    out.append(_c04(a, is_back, main_key="main_idle"))
    out.append(_c04(a, is_back, main_key="main_idle"))
    return out


def c04_heal_cast(a, is_back, col_m=MINT, col_hi=MINT_W, main_k="main_glow", rise_y=-9):
    """Reusable crisp healer casting curve customized per spell palette."""
    out = []
    out.append(_c04(a, is_back, body_dy=1, squash_y=1, main_key=main_k, main_off=(10, -4), off_key="off_glow", off_off=(-10, -4)))
    bg1, fg1 = new_buf(), new_buf()
    draw_ground_ring(bg1, 32, 47, 14, 5, col=col_m, hi=col_hi, fill_rgba=(col_m[0], col_m[1], col_m[2], 42))
    draw_sparkle(fg1, 44, 32, r=3, core=SHINE, edge=col_hi)
    out.append(_c04(a, is_back, body_dy=-1, tint_rgb=col_hi[:3], tint_amt=0.20,
                    main_key=main_k, main_off=(12, rise_y), off_key="off_glow", off_off=(-11, rise_y + 2), bg_vfx=bg1, fg_vfx=fg1))
    bg2, fg2 = new_buf(), new_buf()
    draw_ground_ring(bg2, 32, 47, 18, 6, col=col_m, hi=SHINE, fill_rgba=(col_m[0], col_m[1], col_m[2], 58))
    draw_clock_gear(fg2, 46, 34, r=7, col=col_m, hi=SHINE, hand_deg=45)
    for sx, sy in [(20, 28), (44, 24), (32, 20)]:
        draw_sparkle(fg2, sx, sy, r=2, core=SHINE, edge=col_hi)
    out.append(_c04(a, is_back, body_dx=1, body_dy=-1, cape_flare=2, tint_rgb=col_hi[:3], tint_amt=0.28,
                    main_key=main_k, main_off=(14, rise_y - 1), off_key="off_glow", off_off=(-11, rise_y + 1), bg_vfx=bg2, fg_vfx=fg2))
    bg3, fg3 = new_buf(), new_buf()
    draw_ground_ring(bg3, 32, 47, 15, 5, col=col_m, hi=col_hi)
    draw_leaf_petal(fg3, 46, 30, col=col_m, hi=col_hi)
    out.append(_c04(a, is_back, tint_rgb=col_hi[:3], tint_amt=0.14, main_key=main_k, main_off=(13, -6), bg_vfx=bg3, fg_vfx=fg3))
    out.append(_c04(a, is_back))
    out.append(_c04(a, is_back))
    return out


def c04_4_ancient_root(a, is_back):
    """[4 카운터] 고목의 뿌리 (6F): 정면 시계·청백 뿌리 방벽 카운터!"""
    out = []
    fg0 = new_buf()
    draw_sparkle(fg0, 44, 38, r=3, core=SHINE, edge=TEAL_L)
    out.append(_c04(a, is_back, body_dx=-1, squash_y=1, main_key="main_cyan", main_off=(11, -3), fg_vfx=fg0))
    bg1, fg1 = new_buf(), new_buf()
    draw_ground_ring(bg1, 34, 47, 16, 5, col=TEAL, hi=SHINE)
    draw_clock_gear(fg1, 47, 36, r=9, col=TEAL, hi=SHINE, hand_deg=0)
    line_px(fg1, 46, 46, 56, 30, MINT_L, 2); line_px(fg1, 49, 46, 58, 38, TEAL_L, 2)
    draw_sparkle(fg1, 52, 34, r=4, core=SHINE, edge=TEAL_L)
    out.append(_c04(a, is_back, body_dx=2, lean_x=2, cape_flare=2, tint_rgb=(170, 245, 255), tint_amt=0.28,
                    main_key="main_cyan", main_off=(14, -4), off_key="off_glow", bg_vfx=bg1, fg_vfx=fg1))
    bg2, fg2 = new_buf(), new_buf()
    draw_ground_ring(bg2, 34, 47, 19, 6, col=TEAL_L, hi=SHINE)
    line_px(fg2, 48, 46, 57, 31, MINT, 1); draw_sparkle(fg2, 54, 34, r=3, core=SHINE, edge=MINT_L)
    out.append(_c04(a, is_back, body_dx=1, lean_x=1, tint_rgb=(170, 245, 255), tint_amt=0.16,
                    main_key="main_cyan", main_off=(13, -4), bg_vfx=bg2, fg_vfx=fg2))
    out.append(_c04(a, is_back, body_dx=1, main_key="main_idle"))
    out.append(_c04(a, is_back))
    out.append(_c04(a, is_back))
    return out


def c04_Space_windwalk(a, is_back):
    """[Space] 바람걸음 (6F): 꽃잎·시계 바람 지상 이동 (잔상 2겹)!"""
    out = []
    out.append(_c04(a, is_back, body_dx=-2, squash_y=1, lean_x=1, main_key="main_glow"))
    bg1 = new_buf()
    draw_dust_puff(bg1, 20, 47, r=3, fade=0.85, col_hi=MINT_W, col_lo=MINT_L)
    for y in (34, 39, 44):
        line_px(bg1, 8, y, 26, y, MINT_W if y == 39 else MINT_L, 1)
    draw_leaf_petal(bg1, 14, 36, col=MINT, hi=SHINE)
    out.append(_c04(a, is_back, body_dx=4, lean_x=2, cape_flare=2, walk_pose="walk0", main_key="main_glow",
                    bg_vfx=bg1, ghost_list=[(-4, 0, (140, 244, 180), 115), (-10, 0, (100, 210, 240), 65)]))
    bg2 = new_buf()
    draw_dust_puff(bg2, 24, 47, r=2, fade=0.7, col_hi=MINT_W, col_lo=MINT_L)
    draw_leaf_petal(bg2, 20, 35, col=GOLD, hi=GOLD_W)
    out.append(_c04(a, is_back, body_dx=5, lean_x=2, cape_flare=2, walk_pose="walk2", main_key="main_glow",
                    bg_vfx=bg2, ghost_list=[(-1, 0, (140, 244, 180), 95), (-7, 0, (100, 210, 240), 50)]))
    out.append(_c04(a, is_back, body_dx=2, squash_y=1, main_key="main_idle"))
    out.append(_c04(a, is_back, body_dx=1))
    out.append(_c04(a, is_back))
    return out


def c04_F_or_V_grand(a, is_back, is_ult: bool = False):
    """[F] 대자연의 축복 (6F) / [V] 세계수의 만개 (8F): 거대 천체 시계륜 & 신록 광륜!"""
    out = []
    n = 8 if is_ult else 6
    for fi in range(n):
        bg, fg = new_buf(), new_buf()
        if fi == 0:
            draw_ground_ring(bg, 32, 47, 13, 4, col=MINT, hi=MINT_W)
            out.append(_c04(a, is_back, body_dy=1, squash_y=1, main_key="main_gold", main_off=(11, -6), off_key="off_glow", off_off=(-11, -6), bg_vfx=bg))
        elif fi in (1, 2) or (is_ult and fi in (3, 4)):
            peak = (fi == 2 and not is_ult) or (is_ult and fi in (3, 4))
            rad = 22 if peak else 17
            draw_ground_ring(bg, 32, 47, rad, max(6, rad // 3), col=MINT if not peak else GOLD, hi=SHINE, fill_rgba=(120, 240, 168, 56 if peak else 38), cross=peak)
            draw_clock_gear(bg, 32, 22, r=12 if peak else 9, col=GOLD, hi=SHINE, hand_deg=fi * 35)
            if peak:
                draw_dome_barrier(fg, 32, 37, 16, 15, rim_hi=SHINE, rim=MINT_W, accent=GOLD_L, fill=(140, 248, 178, 38))
                for sx, sy in [(14, 26), (50, 26), (32, 10)]:
                    draw_sparkle(fg, sx, sy, r=3, core=SHINE, edge=GOLD_L)
            out.append(_c04(a, is_back, body_dy=-2 if peak else -1, cape_flare=2, tint_rgb=(215, 255, 215), tint_amt=0.32 if peak else 0.20,
                            main_key="main_gold", main_off=(13, -11 if peak else -8), off_key="off_glow", off_off=(-12, -10 if peak else -7), bg_vfx=bg, fg_vfx=fg))
        elif fi == n - 3:
            draw_ground_ring(bg, 32, 47, 16, 5, col=MINT_L, hi=GOLD_L)
            draw_leaf_petal(fg, 20, 30, col=MINT, hi=SHINE); draw_leaf_petal(fg, 44, 28, col=GOLD, hi=GOLD_W)
            out.append(_c04(a, is_back, tint_rgb=(200, 255, 215), tint_amt=0.12, main_key="main_glow", bg_vfx=bg, fg_vfx=fg))
        else:
            out.append(_c04(a, is_back))
    return out


# 04_chronomancer 8 separated target/ally VFX
def v04_01_worldtree_echo(_):
    fs = []
    for fi, r in enumerate([8, 15, 19, 14, 9]):
        b = new_buf()
        if fi < 4:
            draw_ground_ring(b, 32, 46, r, max(4, r // 3), col=MINT, hi=SHINE, fill_rgba=(120, 240, 170, 56 if fi == 1 else 28))
            draw_clock_gear(b, 32, 34, r=max(5, r - 4), col=GOLD, hi=SHINE, hand_deg=fi * 40)
            for sx, sy in [(32 - r + 2, 30), (32 + r - 2, 30)]:
                draw_sparkle(b, sx, sy, r=2, core=SHINE, edge=MINT_L)
        else:
            for sx, sy in [(22, 32), (42, 30), (32, 24), (32, 42)]:
                draw_sparkle(b, sx, sy, r=2, core=MINT_W, edge=GOLD_L)
        fs.append(Image.fromarray(b, "RGBA"))
    return fs


def v04_02_sprout_bloom(_):
    fs = []
    for fi in range(5):
        b = new_buf()
        r = [9, 14, 18, 16, 12][fi]
        draw_ground_ring(b, 32, 46, r, max(4, r // 3), col=MINT, hi=MINT_W, fill_rgba=(134, 242, 174, 52 if fi == 2 else 28))
        h = [4, 10, 16, 14, 9][fi]
        line_px(b, 32, 46, 32, 46 - h, MINT_D, 2)
        draw_leaf_petal(b, 32 - 4, 46 - h + 3, col=MINT, hi=MINT_W, flip=True)
        draw_leaf_petal(b, 32 + 4, 46 - h + 2, col=MINT, hi=MINT_W)
        if fi >= 1:
            draw_star_burst(b, 32, 46 - h, r=5 if fi == 2 else 3, core=SHINE, mid=GOLD_W, edge=MINT_L, outer=MINT)
        fs.append(Image.fromarray(b, "RGBA"))
    return fs


def v04_03_forest_pulse(_):
    fs = []
    for fi, r in enumerate([10, 18, 24, 27, 20]):
        b = new_buf()
        draw_ground_ring(b, 32, 46, r, max(4, r // 3), col=MINT, hi=SHINE if fi <= 2 else MINT_L,
                         fill_rgba=(92, 224, 146, 56 if fi == 1 else (36 if fi == 2 else 0)), cross=(fi in (1, 2)))
        for ang_d in range(0, 360, 72):
            a = math.radians(ang_d + fi * 24)
            draw_leaf_petal(b, int(32 + (r - 3) * math.cos(a)), int(44 + (r * 0.35) * math.sin(a) - fi * 2), col=MINT_L, hi=SHINE)
        fs.append(Image.fromarray(b, "RGBA"))
    return fs


def v04_04_morning_dew(_):
    fs = []
    # F0-F1 traveling dewdrop orb; F2-F4 splash heal
    for fi in range(2):
        b = new_buf()
        line_px(b, 10 + fi * 2, 32, 32, 32, TEAL_L, 2)
        draw_star_burst(b, 38 + fi * 3, 32, r=7, spikes=4, core=SHINE, mid=TEAL_L, edge=TEAL, outer=MINT)
        fs.append(Image.fromarray(b, "RGBA"))
    for fi, r in enumerate([13, 18, 12]):
        b = new_buf()
        draw_ground_ring(b, 32, 44, r, max(4, r // 3), col=TEAL, hi=SHINE)
        if fi == 0:
            draw_star_burst(b, 32, 34, r=12, core=SHINE, mid=TEAL_L, edge=MINT_L, outer=TEAL)
        else:
            for sx, sy in [(20, 28), (44, 28), (26, 20), (38, 20)]:
                draw_sparkle(b, sx, sy, r=2 if fi == 1 else 1, core=SHINE, edge=TEAL_L)
        fs.append(Image.fromarray(b, "RGBA"))
    return fs


def v04_05_thorn_vine(_):
    fs = []
    for fi in range(5):
        b = new_buf()
        r = [10, 16, 19, 17, 13][fi]
        draw_ground_ring(b, 32, 46, r, max(4, r // 3), col=MINT_D, hi=MINT_L)
        h = [8, 18, 22, 16, 9][fi]
        for ox in (-8, 0, 8):
            line_px(b, 32 + ox, 46, 32 + ox + (3 if fi % 2 == 0 else -3), 46 - h, MINT_D if ox != 0 else MINT, 2)
            put(b, 32 + ox, 46 - h, GOLD_L if fi <= 2 else MINT_L)
        if fi in (1, 2):
            draw_sparkle(b, 32, 46 - h, r=3, core=SHINE, edge=GOLD_L)
        fs.append(Image.fromarray(b, "RGBA"))
    return fs


def v04_06_life_sapling(_):
    """Persistent growing sapling HoT at target/ally (7F, loops 3..6)."""
    fs = []
    for fi in range(7):
        b = new_buf()
        r = 11 if fi == 0 else (17 if fi == 1 else 20 + (fi % 2))
        draw_ground_ring(b, 32, 46, r, max(4, r // 3), col=MINT, hi=GOLD_L, fill_rgba=(84, 222, 140, 44))
        h = 5 if fi == 0 else (12 if fi == 1 else 18)
        line_px(b, 32, 46, 32, 46 - h, MINT_D, 2)
        draw_leaf_petal(b, 26, 46 - h + 4, col=MINT, hi=MINT_W, flip=True)
        draw_leaf_petal(b, 38, 46 - h + 4, col=MINT, hi=MINT_W)
        if fi >= 2:
            draw_star_burst(b, 32, 46 - h, r=5 + (fi % 2), core=SHINE, mid=GOLD_W, edge=MINT_L, outer=MINT)
            for idx, (ex, ey0) in enumerate([(20, 38), (44, 38), (26, 32), (38, 32)]):
                draw_sparkle(b, ex, ey0 - ((fi * 2 + idx * 3) % 8), r=1, core=SHINE, edge=MINT_L)
        fs.append(Image.fromarray(b, "RGBA"))
    return fs


def v04_07_season_flower(_):
    """Persistent Season-Relay Chrono Flower field zone (7F, loops 3..6)."""
    fs = []
    for fi in range(7):
        b = new_buf()
        r = 12 if fi == 0 else (20 if fi == 1 else 23 + (fi % 2))
        draw_ground_ring(b, 32, 46, r, max(5, r // 3), col=GOLD, hi=SHINE, fill_rgba=(154, 244, 182, 46))
        draw_clock_gear(b, 32, 42, r=max(6, r // 2), col=GOLD, hi=GOLD_W, hand_deg=fi * 30)
        if fi >= 2:
            for ang_d in range(0, 360, 60):
                a = math.radians(ang_d + fi * 12)
                px, py = int(32 + 12 * math.cos(a)), int(42 + 5 * math.sin(a))
                draw_sparkle(b, px, py, r=2 if ang_d % 120 == 0 else 1, core=SHINE, edge=ROSE_L if ang_d % 120 == 0 else MINT_L)
        fs.append(Image.fromarray(b, "RGBA"))
    return fs


def v04_08_worldtree_bloom(_):
    """Ultimate World Tree & Celestial Clock Sanctuary Pillar (7F)."""
    fs = []
    for fi in range(7):
        b = new_buf()
        hw = [5, 12, 16, 13, 9, 5, 3][fi]
        inten = [0.85, 1.0, 1.0, 0.9, 0.72, 0.48, 0.35][fi]
        draw_ground_ring(b, 32, 47, 16 + min(fi, 3) * 4, 6 + min(fi, 3), col=MINT, hi=GOLD_W, fill_rgba=(134, 246, 178, int(68 * inten)))
        draw_sky_pillar(b, 32, 47, half_w=hw, intensity=inten, c0=(248, 255, 248), c1=(182, 255, 206), c2=(96, 224, 148), c3=(248, 196, 68))
        if fi in (1, 2, 3):
            draw_clock_gear(b, 32, 24, r=12 if fi == 2 else 9, col=GOLD, hi=SHINE, hand_deg=fi * 45)
        for sx, sy in [(14, 22), (50, 22), (18, 38), (46, 38)]:
            draw_sparkle(b, sx, sy - fi, r=2 if fi <= 3 else 1, core=SHINE, edge=GOLD_L)
        fs.append(Image.fromarray(b, "RGBA"))
    return fs


def build_04_chronomancer():
    assets = load_04_assets()
    vfx_specs = [
        {"slug": "vfx_01_worldtree_echo", "ko": "세계수 시계 공명", "en": "Worldtree Chrono Echo", "skills": "1-3 세계수의 울림",
         "fps": 12.0, "pivot": [32, 46], "layer": "over", "anchor": "target_hitbox_closest", "persist": False,
         "desc": "신록의 주문 3타 적중 시 대상 히트박스 최단점에 터지는 시계·신록 공명파", "fn": v04_01_worldtree_echo},
        {"slug": "vfx_02_sprout_bloom", "ko": "생명의 새싹 개화", "en": "Life Sprout Bloom", "skills": "2 기본 생명의 새싹 · Q 개화",
         "fps": 11.0, "pivot": [32, 46], "layer": "over", "anchor": "target_hitbox_closest", "persist": False,
         "desc": "대상/아군 위치에 피어나는 치유의 새싹과 황금 꽃봉오리", "fn": v04_02_sprout_bloom},
        {"slug": "vfx_03_forest_pulse", "ko": "숲의 맥박 파동", "en": "Forest Pulse Wave", "skills": "2 교체 숲의 맥박 · F 축복",
         "fps": 11.0, "pivot": [32, 46], "layer": "ground", "anchor": "target_hitbox_closest", "persist": False,
         "desc": "아군 발밑으로 퍼져나가는 신록 잎사귀 치유 파동", "fn": v04_03_forest_pulse},
        {"slug": "vfx_04_morning_dew", "ko": "아침 이슬 투사체", "en": "Morning Dew Orb", "skills": "2 교체 이슬방울 · 3 청명한 이슬",
         "fps": 13.0, "pivot": [32, 32], "layer": "over", "anchor": "projectile_to_target", "persist": False,
         "desc": "맑은 청록 이슬 방울이 날아가 아군/대상 최단점에서 정화·치유 물결로 확산", "fn": v04_04_morning_dew},
        {"slug": "vfx_05_thorn_vine", "ko": "가시덩굴 무력화", "en": "Thorn Vine Lash", "skills": "3 기본 가시덩굴",
         "fps": 12.0, "pivot": [32, 46], "layer": "over", "anchor": "target_hitbox_closest", "persist": False,
         "desc": "대상 히트박스 최단점 지면에서 솟아오르는 가시덩굴 무력화 타격", "fn": v04_05_thorn_vine},
        {"slug": "vfx_06_life_sapling", "ko": "생명의 묘목 장판", "en": "Life Sapling HoT", "skills": "R1 생명의 묘목",
         "fps": 10.0, "pivot": [32, 46], "layer": "ground", "anchor": "target_hitbox_closest", "persist": True,
         "desc": "대상 위치에 자리 잡아 성장하는 지속 치유 묘목 (샌드박스 유지)", "fn": v04_06_life_sapling},
        {"slug": "vfx_07_season_flower", "ko": "계절꽃 시계 중계", "en": "Season Relay Flower", "skills": "R2 계절의 중계",
         "fps": 10.0, "pivot": [32, 46], "layer": "ground", "anchor": "target_hitbox_closest", "persist": True,
         "desc": "최대 2곳 설치되어 2번 완주를 중계하는 황금 시계 계절꽃 장판", "fn": v04_07_season_flower},
        {"slug": "vfx_08_worldtree_bloom", "ko": "세계수 만개 빛기둥", "en": "Worldtree Bloom Pillar", "skills": "V 세계수의 만개",
         "fps": 11.0, "pivot": [32, 47], "layer": "over", "anchor": "target_hitbox_closest", "persist": False,
         "desc": "필살기 세계수의 만개. 천체 시계륜과 신록 빛기둥이 대지를 감싸는 광역 회복", "fn": v04_08_worldtree_bloom},
    ]
    skills = [
        {"slug": "01_key1_1_light_leaf", "key": "1", "sub": "1-1 콤보", "category": "1번 콤보 (신록의 주문)",
         "skillId": "job.sylvan-oracle.nine.g1#1", "ko": "빛의 잎사귀", "en": "Light Leaf", "fps": 12.0, "hitFrame": 1, "peakFrame": 1,
         "desc": "신록의 주문 1타. 천체 시계 마법진에서 빛나는 잎사귀 마탄을 날립니다.", "fn": c04_1_1_light_leaf, "vfx": None},
        {"slug": "02_key1_2_spirit_breath", "key": "1", "sub": "1-2 콤보", "category": "1번 콤보 (신록의 주문)",
         "skillId": "job.sylvan-oracle.nine.g1#2", "ko": "정령의 숨결", "en": "Spirit Breath", "fps": 12.0, "hitFrame": 2, "peakFrame": 2,
         "desc": "신록의 주문 2타. 회중시계와 마법진을 공명시켜 에메랄드 정령 기류를 방출합니다.", "fn": c04_1_2_spirit_breath, "vfx": None},
        {"slug": "03_key1_3_worldtree_echo", "key": "1", "sub": "1-3 완주", "category": "1번 콤보 (신록의 주문)",
         "skillId": "job.sylvan-oracle.nine.g1#3", "ko": "세계수의 울림", "en": "Worldtree Echo", "fps": 11.0, "hitFrame": 2, "peakFrame": 2,
         "desc": "신록의 주문 3타. 유효 적중 시 꽃봉오리 자원 획득 + 대상 최단점 시계 공명 폭발.", "fn": c04_1_3_worldtree_echo,
         "vfx": {"slug": "vfx_01_worldtree_echo", "anchor": "target_hitbox_closest", "triggerFrame": 2, "layer": "over"}},
        {"slug": "04_key2_life_sprout", "key": "2", "sub": "2 기본 치유", "category": "2번 치유 콤보 (3선택)",
         "skillId": "job.sylvan-oracle.nine.g20", "ko": "생명의 새싹", "en": "Life Sprout", "fps": 11.0, "hitFrame": 2, "peakFrame": 2,
         "desc": "싹틔우기→잎새 감싸기→생명의 꽃. 단일 직접 치유 & 완주 꽃봉오리 수급.",
         "fn": lambda a, b: c04_heal_cast(a, b, MINT, MINT_W, "main_glow", -9),
         "vfx": {"slug": "vfx_02_sprout_bloom", "anchor": "target_hitbox_closest", "triggerFrame": 2, "layer": "over"}},
        {"slug": "05_key2_forest_pulse", "key": "2", "sub": "2 교체 치유", "category": "2번 치유 콤보 (3선택)",
         "skillId": "job.sylvan-oracle.nine.g21", "ko": "숲의 맥박", "en": "Forest Pulse", "fps": 11.0, "hitFrame": 2, "peakFrame": 2,
         "desc": "풀잎의 파동→뿌리의 고동→숲의 숨결. 넓은 신록 치유 파동 전개.",
         "fn": lambda a, b: c04_heal_cast(a, b, GOLD, GOLD_W, "main_gold", -10),
         "vfx": {"slug": "vfx_03_forest_pulse", "anchor": "target_hitbox_closest", "triggerFrame": 2, "layer": "ground"}},
        {"slug": "06_key2_morning_dew", "key": "2", "sub": "2 교체 치유", "category": "2번 치유 콤보 (3선택)",
         "skillId": "job.sylvan-oracle.nine.g22", "ko": "이슬방울", "en": "Morning Dew", "fps": 12.0, "hitFrame": 2, "peakFrame": 2,
         "desc": "아침 이슬→맑은 물결→새벽의 샘. 장거리(30m) 이슬 방울 투사체 치유.",
         "fn": lambda a, b: c04_heal_cast(a, b, TEAL, TEAL_L, "main_cyan", -8),
         "vfx": {"slug": "vfx_04_morning_dew", "anchor": "projectile_to_target", "triggerFrame": 2, "layer": "over"}},
        {"slug": "07_key3_thorn_vine", "key": "3", "sub": "3 기본 보조", "category": "3번 보조 기술 (3선택)",
         "skillId": "job.sylvan-oracle.nine.a0", "ko": "가시덩굴", "en": "Thorn Vine", "fps": 12.0, "hitFrame": 2, "peakFrame": 2,
         "desc": "원거리 공격·무력화 (카운터 아님). 대상 최단점에서 가시덩굴 솟구침.",
         "fn": lambda a, b: c04_heal_cast(a, b, MINT_D, MINT_L, "main_glow", -6),
         "vfx": {"slug": "vfx_05_thorn_vine", "anchor": "target_hitbox_closest", "triggerFrame": 2, "layer": "over"}},
        {"slug": "08_key3_bark_ward", "key": "3", "sub": "3 교체 보조", "category": "3번 보조 기술 (3선택)",
         "skillId": "job.sylvan-oracle.nine.a1", "ko": "나무껍질", "en": "Bark Ward", "fps": 10.0, "hitFrame": 2, "peakFrame": 2,
         "desc": "자신/지정 동료에게 짧은 피해 감소 보호막을 부여합니다.",
         "fn": lambda a, b: c04_heal_cast(a, b, GOLD, GOLD_W, "main_gold", -8), "vfx": None},
        {"slug": "09_key3_clear_dew", "key": "3", "sub": "3 교체 보조", "category": "3번 보조 기술 (3선택)",
         "skillId": "job.sylvan-oracle.nine.a2", "ko": "청명한 이슬", "en": "Clear Dew", "fps": 11.0, "hitFrame": 2, "peakFrame": 2,
         "desc": "정화 가능한 디버프 1개 해제 + 작은 지속 회복 부여.",
         "fn": lambda a, b: c04_heal_cast(a, b, TEAL, TEAL_L, "main_cyan", -9),
         "vfx": {"slug": "vfx_04_morning_dew", "anchor": "projectile_to_target", "triggerFrame": 2, "layer": "over"}},
        {"slug": "10_key4_ancient_root", "key": "4", "sub": "카운터", "category": "대응 · 긴급 · 이동",
         "skillId": "job.sylvan-oracle.nine.c", "ko": "고목의 뿌리", "en": "Ancient Root", "fps": 13.0, "hitFrame": 1, "peakFrame": 1,
         "desc": "카운터 신호 중 정면 적중 카운터 (15m · 자원 무소비).", "fn": c04_4_ancient_root, "vfx": None},
        {"slug": "11_keyQ_life_bloom", "key": "Q", "sub": "긴급 회복 (2충전)", "category": "대응 · 긴급 · 이동",
         "skillId": "job.sylvan-oracle.nine.q", "ko": "생명의 개화", "en": "Life Bloom", "fps": 11.0, "hitFrame": 2, "peakFrame": 2,
         "desc": "단일 긴급 직접 회복 + 정화 1개 (기본 2충전 · 시전 중 발동 가능).",
         "fn": lambda a, b: c04_heal_cast(a, b, MINT, SHINE, "main_gold", -11),
         "vfx": {"slug": "vfx_02_sprout_bloom", "anchor": "target_hitbox_closest", "triggerFrame": 2, "layer": "over"}},
        {"slug": "12_keySpace_windwalk", "key": "Space", "sub": "이동기", "category": "대응 · 긴급 · 이동",
         "skillId": "job.sylvan-oracle.nine.m", "ko": "바람걸음", "en": "Windwalk", "fps": 14.0, "hitFrame": 1, "peakFrame": 1,
         "desc": "꽃바람과 시계 잔상을 남기며 입력 방향으로 지상 이동합니다.", "fn": c04_Space_windwalk, "vfx": None},
        {"slug": "13_keyR1_life_sapling", "key": "R", "sub": "R · 세계수의 대리자", "category": "기원 핵심 (3루트)",
         "skillId": "job.sylvan-oracle.nine.r1", "ko": "생명의 묘목", "en": "Life Sapling", "fps": 11.0, "hitFrame": 2, "peakFrame": 2,
         "desc": "꽃봉오리 1 소비. 성장형 HoT 묘목 설치 (대상 최단점 유지 장판).",
         "fn": lambda a, b: c04_heal_cast(a, b, MINT, MINT_W, "main_glow", -10),
         "vfx": {"slug": "vfx_06_life_sapling", "anchor": "target_hitbox_closest", "triggerFrame": 2, "layer": "ground"}},
        {"slug": "14_keyR2_season_relay", "key": "R", "sub": "R · 계절의 인도자", "category": "기원 핵심 (3루트)",
         "skillId": "job.sylvan-oracle.nine.r2", "ko": "계절의 중계", "en": "Season Relay", "fps": 11.0, "hitFrame": 2, "peakFrame": 2,
         "desc": "꽃봉오리 1 소비. 2번 완주를 중계하는 계절꽃 최대 2곳 설치.",
         "fn": lambda a, b: c04_heal_cast(a, b, GOLD, GOLD_W, "main_gold", -11),
         "vfx": {"slug": "vfx_07_season_flower", "anchor": "target_hitbox_closest", "triggerFrame": 2, "layer": "ground"}},
        {"slug": "15_keyR3_rose_harvest", "key": "R", "sub": "R · 가시나무 마녀", "category": "기원 핵심 (3루트)",
         "skillId": "job.sylvan-oracle.nine.r3", "ko": "장미 수확", "en": "Rose Harvest", "fps": 12.0, "hitFrame": 2, "peakFrame": 2,
         "desc": "꽃봉오리 1 소비. 1·2 직접 시전으로 성장시킨 장미 에너지를 수확합니다.",
         "fn": lambda a, b: c04_heal_cast(a, b, ROSE, ROSE_L, "main_rose", -10),
         "vfx": {"slug": "vfx_01_worldtree_echo", "anchor": "target_hitbox_closest", "triggerFrame": 2, "layer": "over"}},
        {"slug": "16_keyF_nature_blessing", "key": "F", "sub": "광역 회복", "category": "직업 보조 / 필살기",
         "skillId": "job.sylvan-oracle.nine.f", "ko": "대자연의 축복", "en": "Nature's Blessing", "fps": 10.0, "hitFrame": 2, "peakFrame": 2,
         "desc": "파티 광역 직접 회복 + 후속 치유 효과 (자원 무소비 · 쿨타임 20초).",
         "fn": lambda a, b: c04_F_or_V_grand(a, b, is_ult=False),
         "vfx": {"slug": "vfx_03_forest_pulse", "anchor": "target_hitbox_closest", "triggerFrame": 2, "layer": "ground"}},
        {"slug": "17_keyV_worldtree_bloom", "key": "V", "sub": "필살기", "category": "직업 보조 / 필살기",
         "skillId": "job.sylvan-oracle.nine.v", "ko": "세계수의 만개", "en": "Worldtree Bloom", "fps": 11.0, "hitFrame": 3, "peakFrame": 3,
         "desc": "필살기 게이지 100 소비. 천체 시계륜과 신록 빛기둥으로 파티 대량 광역 회복.",
         "fn": lambda a, b: c04_F_or_V_grand(a, b, is_ult=True),
         "vfx": {"slug": "vfx_08_worldtree_bloom", "anchor": "target_hitbox_closest", "triggerFrame": 3, "layer": "over"}},
    ]
    cfg = {
        "slug": "04_chronomancer", "ko_title": "04 시간술사 (실반 오라클)", "role": "힐러 / 지원",
        "weapon_desc": "Quality-5 본체 + 황금 회중시계 & 천체 시계 마법진",
        "sandbox_desc": "신록의 주문 3단 콤보, 치유 3선택(새싹/맥박/이슬), R 기원 묘목·계절꽃 설치 및 세계수의 만개 빛기둥을 확인하세요.",
        "accent_rgb": (132, 236, 174), "preview_tag": "Chronomancer", "html_short": "chronomancer",
        "idle_main_off": (12, -4), "idle_off_off": (-11, -3),
        "idle_main_behind_on_front": False, "idle_off_in_front_on_front": False,
    }
    return export_character_package(cfg, assets, skills, vfx_specs)


# ==============================================================================
# HEALER 2: 05_bard (음유시인 · 세라픽 바드 9키)
# ==============================================================================

SERA_W = (255, 250, 224, 255)
SERA_L = (255, 226, 126, 255)
SERA_G = (246, 184, 62, 255)
PINK_L = (255, 188, 214, 255)
PINK   = (242, 108, 156, 255)
SKY_L  = (166, 234, 255, 255)
SKY    = (74, 172, 248, 255)


def load_05_assets() -> dict:
    a = load_char_base("05_bard")
    a["main_glow"] = tint_sprite(a["main_idle"], (255, 246, 178), 0.50)
    a["main_pink"] = tint_sprite(a["main_idle"], (255, 178, 212), 0.50)
    a["main_sky"]  = tint_sprite(a["main_idle"], (158, 234, 255), 0.52)
    return a


def _c05(a, is_back, **kw):
    kw.setdefault("cape_col", (252, 228, 236, 255))
    kw.setdefault("cape_acc", PINK_L)
    kw.setdefault("main_off", (11, -1))
    kw.setdefault("main_front", False)
    return compose_frame(a, is_back, **kw)


def c05_1_1_staccato(a, is_back):
    """[1-1] 스타카토 (6F): 하프 현을 경쾌하게 튕겨 황금 음표 화살 발사!"""
    out = []
    fg0 = new_buf()
    draw_sparkle(fg0, 43, 40, r=2, core=SHINE, edge=SERA_L)
    out.append(_c05(a, is_back, body_dx=-1, squash_y=1, main_key="main_glow", main_off=(10, -2), fg_vfx=fg0))
    fg1 = new_buf()
    draw_music_note(fg1, 48, 36, col=SERA_G, hi=SHINE, double=False)
    line_px(fg1, 43, 39, 55, 36, SERA_W, 1)
    out.append(_c05(a, is_back, body_dx=2, lean_x=1, cape_flare=1, main_key="main_glow", main_off=(13, -3), fg_vfx=fg1))
    fg2 = new_buf()
    draw_music_note(fg2, 54, 34, col=PINK_L, hi=SHINE, double=False)
    draw_sparkle(fg2, 50, 38, r=2, core=SHINE, edge=SERA_L)
    out.append(_c05(a, is_back, body_dx=2, lean_x=1, main_key="main_glow", main_off=(13, -2), fg_vfx=fg2))
    out.append(_c05(a, is_back, body_dx=1))
    out.append(_c05(a, is_back))
    out.append(_c05(a, is_back))
    return out


def c05_1_2_crescendo(a, is_back):
    """[1-2] 크레센도 (6F): 2연음 음표와 황금 화음 파동 전개!"""
    out = []
    out.append(_c05(a, is_back, body_dx=-1, squash_y=1, main_key="main_glow", main_off=(10, -3)))
    bg1, fg1 = new_buf(), new_buf()
    draw_ground_ring(bg1, 32, 47, 14, 4, col=SERA_G, hi=SHINE)
    draw_music_note(fg1, 46, 35, col=SERA_L, hi=SHINE, double=True)
    draw_ground_ring(fg1, 46, 38, 6, 9, col=PINK_L, hi=SHINE)
    out.append(_c05(a, is_back, body_dx=1, lean_x=1, cape_flare=2, tint_rgb=(255, 240, 180), tint_amt=0.20,
                    main_key="main_glow", main_off=(13, -4), bg_vfx=bg1, fg_vfx=fg1))
    bg2, fg2 = new_buf(), new_buf()
    draw_ground_ring(bg2, 32, 47, 18, 6, col=PINK_L, hi=SERA_W)
    draw_music_note(fg2, 51, 32, col=SERA_G, hi=SHINE, double=True)
    draw_sparkle(fg2, 54, 38, r=3, core=SHINE, edge=PINK_L)
    out.append(_c05(a, is_back, body_dx=2, lean_x=1, cape_flare=2, tint_rgb=(255, 232, 196), tint_amt=0.24,
                    main_key="main_pink", main_off=(13, -4), bg_vfx=bg2, fg_vfx=fg2))
    out.append(_c05(a, is_back, body_dx=1, main_key="main_idle"))
    out.append(_c05(a, is_back))
    out.append(_c05(a, is_back))
    return out


def c05_1_3_piercing_treble(a, is_back):
    """[1-3] 천상의 관통음 (7F): 하프 고음 음파 발사! (관통음 투사체 VFX 분리)"""
    out = []
    out.append(_c05(a, is_back, body_dx=-1, squash_y=1, main_key="main_glow", main_off=(10, -4)))
    fg1 = new_buf()
    draw_star_burst(fg1, 44, 35, r=6, core=SHINE, mid=SERA_W, edge=SERA_L, outer=PINK_L)
    out.append(_c05(a, is_back, body_dx=0, body_dy=-1, tint_rgb=(255, 245, 190), tint_amt=0.24,
                    main_key="main_glow", main_off=(12, -6), fg_vfx=fg1))
    bg2, fg2 = new_buf(), new_buf()
    draw_ground_ring(bg2, 32, 47, 17, 5, col=SERA_G, hi=SHINE)
    draw_beam_ray(fg2, 44, 36, 61, 36, half_w=2, core=SHINE, mid=SERA_L, edge=PINK_L)
    draw_music_note(fg2, 48, 30, col=SERA_G, hi=SHINE, double=True)
    out.append(_c05(a, is_back, body_dx=2, lean_x=2, cape_flare=2, tint_rgb=(255, 245, 190), tint_amt=0.32,
                    main_key="main_glow", main_off=(13, -5), bg_vfx=bg2, fg_vfx=fg2))
    fg3 = new_buf()
    draw_sparkle(fg3, 52, 36, r=3, core=SHINE, edge=SERA_L)
    out.append(_c05(a, is_back, body_dx=1, main_key="main_glow", main_off=(12, -3), fg_vfx=fg3))
    out.append(_c05(a, is_back))
    out.append(_c05(a, is_back))
    out.append(_c05(a, is_back))
    return out


def c05_song_cast(a, is_back, col_m=SERA_G, col_hi=SERA_W, main_k="main_glow", wings=False, dome=False):
    out = []
    out.append(_c05(a, is_back, body_dy=1, squash_y=1, main_key=main_k, main_off=(10, -2)))
    bg1, fg1 = new_buf(), new_buf()
    draw_ground_ring(bg1, 32, 47, 14, 5, col=col_m, hi=col_hi, fill_rgba=(col_m[0], col_m[1], col_m[2], 42))
    draw_music_note(fg1, 44, 32, col=col_m, hi=SHINE, double=False)
    out.append(_c05(a, is_back, body_dy=-1, tint_rgb=col_hi[:3], tint_amt=0.20,
                    main_key=main_k, main_off=(12, -5), bg_vfx=bg1, fg_vfx=fg1))
    bg2, fg2 = new_buf(), new_buf()
    draw_ground_ring(bg2, 32, 47, 19, 6, col=col_m, hi=SHINE, fill_rgba=(col_m[0], col_m[1], col_m[2], 54))
    if wings:
        for side in (-1, 1):
            for f in range(3):
                for k in range(3, 13 - f * 2):
                    put(bg2, 32 + side * k, 33 - int(math.sin(k / 12.0 * 1.5) * (5 - f)) + f * 2, SHINE if f == 0 else SERA_L)
    if dome:
        draw_dome_barrier(fg2, 32, 37, 15, 14, rim_hi=SHINE, rim=col_hi, accent=col_m, fill=(col_m[0], col_m[1], col_m[2], 44))
    draw_music_note(fg2, 20, 28, col=PINK_L, hi=SHINE, double=False)
    draw_music_note(fg2, 46, 26, col=col_m, hi=SHINE, double=True)
    draw_sparkle(fg2, 32, 18, r=3, core=SHINE, edge=col_hi)
    out.append(_c05(a, is_back, body_dy=-2, cape_flare=2, tint_rgb=col_hi[:3], tint_amt=0.30,
                    main_key=main_k, main_off=(13, -7), bg_vfx=bg2, fg_vfx=fg2))
    bg3, fg3 = new_buf(), new_buf()
    draw_ground_ring(bg3, 32, 47, 15, 5, col=col_m, hi=col_hi)
    draw_music_note(fg3, 46, 28, col=col_hi, hi=SHINE)
    out.append(_c05(a, is_back, body_dy=-1, tint_rgb=col_hi[:3], tint_amt=0.14, main_key=main_k, main_off=(12, -4), bg_vfx=bg3, fg_vfx=fg3))
    out.append(_c05(a, is_back))
    out.append(_c05(a, is_back))
    return out


def c05_4_fortissimo(a, is_back):
    """[4 카운터] 포르티시모 (6F): 정면 청백·황금 강음파 카운터!"""
    out = []
    fg0 = new_buf()
    draw_sparkle(fg0, 44, 38, r=3, core=SHINE, edge=SKY_L)
    out.append(_c05(a, is_back, body_dx=-1, squash_y=1, main_key="main_sky", main_off=(10, -2), fg_vfx=fg0))
    bg1, fg1 = new_buf(), new_buf()
    draw_ground_ring(bg1, 34, 47, 16, 5, col=SKY, hi=SHINE)
    for rx, ry in [(4, 8), (7, 13)]:
        draw_ground_ring(fg1, 49, 37, rx, ry, col=SKY, hi=SHINE)
    draw_music_note(fg1, 52, 33, col=SKY_L, hi=SHINE, double=True)
    out.append(_c05(a, is_back, body_dx=2, lean_x=2, cape_flare=2, tint_rgb=(176, 240, 255), tint_amt=0.30,
                    main_key="main_sky", main_off=(13, -3), bg_vfx=bg1, fg_vfx=fg1))
    bg2, fg2 = new_buf(), new_buf()
    draw_ground_ring(bg2, 34, 47, 19, 6, col=SKY_L, hi=SHINE)
    draw_ground_ring(fg2, 52, 37, 6, 14, col=SKY_L, hi=SERA_W)
    out.append(_c05(a, is_back, body_dx=1, lean_x=1, main_key="main_sky", main_off=(12, -2), bg_vfx=bg2, fg_vfx=fg2))
    out.append(_c05(a, is_back, body_dx=1))
    out.append(_c05(a, is_back))
    out.append(_c05(a, is_back))
    return out


def c05_Space_glissando(a, is_back):
    """[Space] 글리산도 스텝 (6F): 음계 선율 리본과 음표 잔상 지상 이동!"""
    out = []
    out.append(_c05(a, is_back, body_dx=-2, squash_y=1, lean_x=1, main_key="main_glow"))
    bg1 = new_buf()
    for y in (34, 38, 42, 46):
        line_px(bg1, 6, y, 28, y, SERA_L if y in (38, 42) else PINK_L, 1)
    draw_music_note(bg1, 14, 39, col=SHINE, hi=SERA_W)
    out.append(_c05(a, is_back, body_dx=4, lean_x=2, cape_flare=2, walk_pose="walk0", main_key="main_glow",
                    bg_vfx=bg1, ghost_list=[(-4, 0, (255, 224, 130), 115), (-10, 0, (242, 132, 174), 65)]))
    bg2 = new_buf()
    draw_music_note(bg2, 20, 38, col=SERA_L, hi=SHINE, double=True)
    out.append(_c05(a, is_back, body_dx=5, lean_x=2, cape_flare=2, walk_pose="walk2", main_key="main_glow",
                    bg_vfx=bg2, ghost_list=[(-1, 0, (255, 224, 130), 95), (-7, 0, (242, 132, 174), 50)]))
    out.append(_c05(a, is_back, body_dx=2, squash_y=1))
    out.append(_c05(a, is_back, body_dx=1))
    out.append(_c05(a, is_back))
    return out


def c05_V_heroic_march(a, is_back):
    """[V] 영웅들의 행진곡 (8F): 천사 날개 + 황금 하프 최강 성가 연주! (7음계 빛기둥 VFX 분리)"""
    out = []
    for fi in range(8):
        bg, fg = new_buf(), new_buf()
        if fi == 0:
            out.append(_c05(a, is_back, body_dy=1, squash_y=1, main_key="main_glow", main_off=(10, -3)))
        elif fi in (1, 2, 3, 4):
            peak = fi in (3, 4)
            draw_ground_ring(bg, 32, 47, 23 if peak else 17, 7 if peak else 5, col=SERA_G, hi=SHINE, fill_rgba=(255, 224, 124, 62 if peak else 40))
            for side in (-1, 1):
                for f in range(3):
                    for k in range(3, (15 if peak else 11) - f * 2):
                        put(bg, 32 + side * k, 32 - int(math.sin(k / 14.0 * 1.5) * (6 - f)) + f * 2, SHINE if f == 0 else SERA_L)
            draw_music_note(fg, 16, 26 - (fi % 2) * 2, col=PINK_L, hi=SHINE, double=True)
            draw_music_note(fg, 48, 24 - (fi % 2) * 2, col=SERA_L, hi=SHINE, double=True)
            if peak:
                draw_sparkle(fg, 32, 12, r=4, core=SHINE, edge=SERA_L)
            out.append(_c05(a, is_back, body_dy=-2 if peak else -1, cape_flare=2, tint_rgb=(255, 244, 188), tint_amt=0.35 if peak else 0.22,
                            main_key="main_glow", main_off=(13, -8 if peak else -5), bg_vfx=bg, fg_vfx=fg))
        elif fi == 5:
            draw_ground_ring(bg, 32, 47, 16, 5, col=PINK_L, hi=SERA_W)
            out.append(_c05(a, is_back, main_key="main_glow", bg_vfx=bg))
        else:
            out.append(_c05(a, is_back))
    return out


# 05_bard 8 separated target/ally VFX
def v05_01_staccato_note(_):
    fs = []
    for fi in range(2):
        b = new_buf()
        line_px(b, 10 + fi * 3, 32, 32, 32, SERA_L, 2)
        draw_music_note(b, 38 + fi * 3, 34, col=SERA_G, hi=SHINE, double=False)
        fs.append(Image.fromarray(b, "RGBA"))
    for fi, r in enumerate([13, 18, 11]):
        b = new_buf()
        draw_ground_ring(b, 32, 32, r // 2, r, col=SERA_G, hi=SHINE)
        if fi == 0:
            draw_star_burst(b, 32, 32, r=11, core=SHINE, mid=SERA_W, edge=SERA_L, outer=PINK)
        else:
            for sx, sy in [(20, 22), (44, 22), (20, 42), (44, 42)]:
                draw_sparkle(b, sx, sy, r=2 if fi == 1 else 1, core=SHINE, edge=PINK_L)
        fs.append(Image.fromarray(b, "RGBA"))
    return fs


def v05_02_piercing_treble(_):
    fs = []
    for fi in range(2):
        b = new_buf()
        draw_beam_ray(b, 8 + fi * 4, 32, 52 + fi * 3, 32, half_w=3, core=SHINE, mid=SERA_L, edge=PINK_L)
        draw_music_note(b, 42, 28, col=SHINE, hi=SERA_W, double=True)
        fs.append(Image.fromarray(b, "RGBA"))
    for fi, r in enumerate([16, 21, 14]):
        b = new_buf()
        draw_ground_ring(b, 32, 32, 7, r, col=SERA_G, hi=SHINE)
        draw_star_burst(b, 32, 32, r=max(6, r - 6), core=SHINE, mid=SERA_W, edge=PINK_L, outer=SERA_G)
        fs.append(Image.fromarray(b, "RGBA"))
    return fs


def v05_03_solo_melody(_):
    fs = []
    for fi, r in enumerate([10, 15, 19, 17, 13]):
        b = new_buf()
        draw_ground_ring(b, 32, 46, r, max(4, r // 3), col=SERA_G, hi=SHINE, fill_rgba=(255, 224, 130, 52 if fi == 2 else 28))
        draw_music_note(b, 26, 38 - fi * 3, col=SERA_L, hi=SHINE)
        draw_music_note(b, 38, 36 - fi * 3, col=PINK_L, hi=SHINE, double=(fi >= 2))
        if fi in (1, 2):
            draw_sparkle(b, 32, 26, r=3, core=SHINE, edge=SERA_L)
        fs.append(Image.fromarray(b, "RGBA"))
    return fs


def v05_04_choir_harmony(_):
    fs = []
    for fi, r in enumerate([12, 19, 25, 28, 22]):
        b = new_buf()
        draw_ground_ring(b, 32, 46, r, max(5, r // 3), col=PINK_L, hi=SHINE, fill_rgba=(255, 206, 148, 52 if fi <= 2 else 22))
        draw_ground_ring(b, 32, 46, max(6, r - 8), max(3, (r - 8) // 3), col=SERA_G, hi=SERA_W)
        for nx, ny in [(18, 34 - fi * 2), (32, 28 - fi * 2), (46, 34 - fi * 2)]:
            draw_music_note(b, nx, ny, col=SERA_L if nx == 32 else PINK_L, hi=SHINE)
        fs.append(Image.fromarray(b, "RGBA"))
    return fs


def v05_05_dissonance_burst(_):
    fs = []
    for fi, r in enumerate([9, 17, 22, 16, 10]):
        b = new_buf()
        draw_ground_ring(b, 32, 46, r, max(4, r // 3), col=PINK, hi=SHINE)
        if fi <= 2:
            draw_star_burst(b, 32, 34, r=max(7, r - 3), spikes=6, core=SHINE, mid=PINK_L, edge=PINK, outer=SERA_G)
        else:
            for sx, sy in [(18, 26), (46, 26), (22, 40), (42, 40)]:
                draw_sparkle(b, sx, sy, r=2 if fi == 3 else 1, core=PINK_L, edge=SERA_G)
        fs.append(Image.fromarray(b, "RGBA"))
    return fs


def v05_06_ensemble_sigil(_):
    fs = []
    for fi in range(5):
        b = new_buf()
        r = [11, 17, 21, 19, 15][fi]
        draw_ground_ring(b, 32, 46, r, max(4, r // 3), col=SERA_G, hi=SHINE, cross=True)
        draw_dome_barrier(b, 32, 34, max(8, r - 4), max(8, r - 5), rim_hi=SHINE, rim=SERA_L, accent=PINK_L, fill=(255, 218, 128, 42))
        draw_music_note(b, 32, 26, col=SHINE, hi=SERA_W, double=True)
        fs.append(Image.fromarray(b, "RGBA"))
    return fs


def v05_07_requiem_stage(_):
    """Persistent Seraphic Requiem musical stage (7F, loops 3..6)."""
    fs = []
    for fi in range(7):
        b = new_buf()
        r = 12 if fi == 0 else (20 if fi == 1 else 24 + (fi % 2))
        draw_ground_ring(b, 32, 46, r, max(5, r // 3), col=SERA_G, hi=SHINE, fill_rgba=(246, 184, 62, 44), cross=True)
        draw_ground_ring(b, 32, 46, max(6, r - 9), max(3, (r - 9) // 3), col=PINK_L, hi=SERA_W)
        if fi >= 2:
            for idx, nx in enumerate([18, 32, 46]):
                ny = 38 - ((fi * 3 + idx * 4) % 14)
                draw_music_note(b, nx, ny, col=SERA_L if idx == 1 else PINK_L, hi=SHINE)
        fs.append(Image.fromarray(b, "RGBA"))
    return fs


def v05_08_heroic_march_pillars(_):
    """Ultimate Seven-Tone Heavenly Trumpet Light Pillars (7F)."""
    fs = []
    for fi in range(7):
        b = new_buf()
        inten = [0.85, 1.0, 1.0, 0.92, 0.72, 0.48, 0.32][fi]
        draw_ground_ring(b, 32, 47, 18 + min(fi, 3) * 4, 6 + min(fi, 3), col=SERA_G, hi=SHINE, fill_rgba=(255, 224, 130, int(64 * inten)))
        # Center grand golden pillar + flanking rose-gold harmonic pillars!
        draw_sky_pillar(b, 32, 47, half_w=[4, 10, 13, 10, 6, 4, 2][fi], intensity=inten,
                        c0=(255, 255, 245), c1=(255, 232, 136), c2=(246, 184, 62), c3=(242, 108, 156))
        if fi in (1, 2, 3, 4):
            draw_sky_pillar(b, 14, 45, half_w=3 if fi <= 3 else 2, intensity=inten * 0.85,
                            c0=(255, 245, 250), c1=(255, 198, 222), c2=(242, 108, 156), c3=(196, 80, 132))
            draw_sky_pillar(b, 50, 45, half_w=3 if fi <= 3 else 2, intensity=inten * 0.85,
                            c0=(255, 245, 250), c1=(255, 198, 222), c2=(242, 108, 156), c3=(196, 80, 132))
            draw_music_note(b, 22, 22 - fi, col=SHINE, hi=SERA_W)
            draw_music_note(b, 42, 20 - fi, col=SHINE, hi=PINK_L, double=True)
        fs.append(Image.fromarray(b, "RGBA"))
    return fs


def build_05_bard():
    assets = load_05_assets()
    vfx_specs = [
        {"slug": "vfx_01_staccato_note", "ko": "스타카토 음표탄", "en": "Staccato Note Bolt", "skills": "1-1 스타카토",
         "fps": 13.0, "pivot": [32, 32], "layer": "over", "anchor": "projectile_to_target", "persist": False,
         "desc": "하프에서 튕겨져 대상 히트박스 최단점에 작렬하는 황금 스타카토 음표 투사체", "fn": v05_01_staccato_note},
        {"slug": "vfx_02_piercing_treble", "ko": "천상의 관통음", "en": "Heavenly Piercing Treble", "skills": "1-3 천상의 관통음",
         "fps": 13.0, "pivot": [32, 32], "layer": "over", "anchor": "projectile_to_target", "persist": False,
         "desc": "고음 음파 광선이 대상 최단점을 관통하며 공명음 자원을 울립니다.", "fn": v05_02_piercing_treble},
        {"slug": "vfx_03_solo_melody", "ko": "독주 치유 선율", "en": "Solo Healing Melody", "skills": "2 기본 독주 선율 · Q 수호천사",
         "fps": 11.0, "pivot": [32, 46], "layer": "over", "anchor": "target_hitbox_closest", "persist": False,
         "desc": "단일 아군 위로 황금·장미빛 음표가 피어오르는 직접 치유 선율", "fn": v05_03_solo_melody},
        {"slug": "vfx_04_choir_harmony", "ko": "합창 성가 파동", "en": "Choir Harmony Wave", "skills": "2 교체 합창 선율 · F 성가대",
         "fps": 11.0, "pivot": [32, 46], "layer": "ground", "anchor": "target_hitbox_closest", "persist": False,
         "desc": "넓은 황금·장미빛 오선지 파동이 파티를 감싸는 합창 회복", "fn": v05_04_choir_harmony},
        {"slug": "vfx_05_dissonance_burst", "ko": "불협화음 충격", "en": "Dissonance Shock", "skills": "3 기본 불협화음",
         "fps": 12.0, "pivot": [32, 46], "layer": "over", "anchor": "target_hitbox_closest", "persist": False,
         "desc": "대상 히트박스 최단점에 터지는 장미빛 고무력화 불협화음 충격파", "fn": v05_05_dissonance_burst},
        {"slug": "vfx_06_ensemble_sigil", "ko": "협연 지휘 문장", "en": "Ensemble Sigil", "skills": "R1 협연 지휘",
         "fps": 11.0, "pivot": [32, 46], "layer": "over", "anchor": "target_hitbox_closest", "persist": False,
         "desc": "동료와 화답을 연결하는 황금 지휘 수호 문장", "fn": v05_06_ensemble_sigil},
        {"slug": "vfx_07_requiem_stage", "ko": "진혼가 연주 무대", "en": "Requiem Stage Zone", "skills": "R3 영웅의 진혼가",
         "fps": 10.0, "pivot": [32, 46], "layer": "ground", "anchor": "target_hitbox_closest", "persist": True,
         "desc": "악절 연주 중 음표가 떠오르는 황금·장미빛 진혼가 장판 (유지)", "fn": v05_07_requiem_stage},
        {"slug": "vfx_08_heroic_march_pillars", "ko": "영웅 행진곡 빛기둥", "en": "Heroic March Pillars", "skills": "V 영웅들의 행진곡",
         "fps": 11.0, "pivot": [32, 47], "layer": "over", "anchor": "target_hitbox_closest", "persist": False,
         "desc": "필살기 영웅들의 행진곡. 황금·장미빛 화음 빛기둥이 내려오는 광역 성가", "fn": v05_08_heroic_march_pillars},
    ]
    skills = [
        {"slug": "01_key1_1_staccato", "key": "1", "sub": "1-1 콤보", "category": "1번 콤보 (천상의 음률)",
         "skillId": "job.seraphic-bard.nine.g1#1", "ko": "스타카토", "en": "Staccato", "fps": 12.0, "hitFrame": 1, "peakFrame": 1,
         "desc": "천상의 음률 1타. 하프를 경쾌하게 튕겨 황금 음표탄을 발사합니다.", "fn": c05_1_1_staccato,
         "vfx": {"slug": "vfx_01_staccato_note", "anchor": "projectile_to_target", "triggerFrame": 1, "layer": "over"}},
        {"slug": "02_key1_2_crescendo", "key": "1", "sub": "1-2 콤보", "category": "1번 콤보 (천상의 음률)",
         "skillId": "job.seraphic-bard.nine.g1#2", "ko": "크레센도", "en": "Crescendo", "fps": 12.0, "hitFrame": 2, "peakFrame": 2,
         "desc": "천상의 음률 2타. 점점 커지는 황금·장미빛 2연음 화음 파동.", "fn": c05_1_2_crescendo, "vfx": None},
        {"slug": "03_key1_3_piercing_treble", "key": "1", "sub": "1-3 완주", "category": "1번 콤보 (천상의 음률)",
         "skillId": "job.seraphic-bard.nine.g1#3", "ko": "천상의 관통음", "en": "Piercing Treble", "fps": 12.0, "hitFrame": 2, "peakFrame": 2,
         "desc": "천상의 음률 3타. 유효 적중 시 공명음 수급 + 고음 음파 광선 발사.", "fn": c05_1_3_piercing_treble,
         "vfx": {"slug": "vfx_02_piercing_treble", "anchor": "projectile_to_target", "triggerFrame": 2, "layer": "over"}},
        {"slug": "04_key2_solo_melody", "key": "2", "sub": "2 기본 치유", "category": "2번 치유 콤보 (3선택)",
         "skillId": "job.seraphic-bard.nine.g20", "ko": "독주 선율", "en": "Solo Melody", "fps": 11.0, "hitFrame": 2, "peakFrame": 2,
         "desc": "첫 음→감싸는 선율→독주 종결. 단일 직접 치유 & 완주 공명음 수급.",
         "fn": lambda a, b: c05_song_cast(a, b, SERA_G, SERA_W, "main_glow"),
         "vfx": {"slug": "vfx_03_solo_melody", "anchor": "target_hitbox_closest", "triggerFrame": 2, "layer": "over"}},
        {"slug": "05_key2_choir_melody", "key": "2", "sub": "2 교체 치유", "category": "2번 치유 콤보 (3선택)",
         "skillId": "job.seraphic-bard.nine.g21", "ko": "합창 선율", "en": "Choir Melody", "fps": 11.0, "hitFrame": 2, "peakFrame": 2,
         "desc": "낮은 화음→퍼지는 성가→합창 종결. 파티 범위 합창 회복 파동.",
         "fn": lambda a, b: c05_song_cast(a, b, PINK, PINK_L, "main_pink"),
         "vfx": {"slug": "vfx_04_choir_harmony", "anchor": "target_hitbox_closest", "triggerFrame": 2, "layer": "ground"}},
        {"slug": "06_key2_march_melody", "key": "2", "sub": "2 교체 치유", "category": "2번 치유 콤보 (3선택)",
         "skillId": "job.seraphic-bard.nine.g22", "ko": "행진 선율", "en": "March Melody", "fps": 11.0, "hitFrame": 2, "peakFrame": 2,
         "desc": "발맞춤→순풍의 선율→행진 종결. 기동 지원과 함께하는 경쾌한 치유 선율.",
         "fn": lambda a, b: c05_song_cast(a, b, SKY, SKY_L, "main_sky"),
         "vfx": {"slug": "vfx_03_solo_melody", "anchor": "target_hitbox_closest", "triggerFrame": 2, "layer": "over"}},
        {"slug": "07_key3_dissonance", "key": "3", "sub": "3 기본 보조", "category": "3번 보조 기술 (3선택)",
         "skillId": "job.seraphic-bard.nine.a0", "ko": "불협화음", "en": "Dissonance", "fps": 12.0, "hitFrame": 2, "peakFrame": 2,
         "desc": "즉발 공격·무력화 (카운터 아님). 대상 최단점에 불협화음 충격파.",
         "fn": lambda a, b: c05_song_cast(a, b, PINK, PINK_L, "main_pink"),
         "vfx": {"slug": "vfx_05_dissonance_burst", "anchor": "target_hitbox_closest", "triggerFrame": 2, "layer": "over"}},
        {"slug": "08_key3_encore", "key": "3", "sub": "3 교체 보조", "category": "3번 보조 기술 (3선택)",
         "skillId": "job.seraphic-bard.nine.a1", "ko": "앙코르", "en": "Encore", "fps": 11.0, "hitFrame": 2, "peakFrame": 2,
         "desc": "직전 자기 Q/F의 기본 즉시 회복을 메아리 선율로 한 번 더 재현합니다.",
         "fn": lambda a, b: c05_song_cast(a, b, SERA_G, SHINE, "main_glow", wings=True), "vfx": None},
        {"slug": "09_key3_tailwind_march", "key": "3", "sub": "3 교체 보조", "category": "3번 보조 기술 (3선택)",
         "skillId": "job.seraphic-bard.nine.a2", "ko": "순풍의 행진", "en": "Tailwind March", "fps": 11.0, "hitFrame": 2, "peakFrame": 2,
         "desc": "주변 동료의 이동 속도를 높여주는 산뜻한 순풍 음률 전개.",
         "fn": lambda a, b: c05_song_cast(a, b, SKY, SKY_L, "main_sky"), "vfx": None},
        {"slug": "10_key4_fortissimo", "key": "4", "sub": "카운터", "category": "대응 · 긴급 · 이동",
         "skillId": "job.seraphic-bard.nine.c", "ko": "포르티시모", "en": "Fortissimo", "fps": 13.0, "hitFrame": 1, "peakFrame": 1,
         "desc": "카운터 신호 중 정면 강음파 카운터 (15m · 자원 무소비).", "fn": c05_4_fortissimo, "vfx": None},
        {"slug": "11_keyQ_guardian_solo", "key": "Q", "sub": "긴급 회복 (2충전)", "category": "대응 · 긴급 · 이동",
         "skillId": "job.seraphic-bard.nine.q", "ko": "수호천사의 독주", "en": "Guardian Angel Solo", "fps": 11.0, "hitFrame": 2, "peakFrame": 2,
         "desc": "단일 긴급 회복 + 정화 1개 (천사 날개 전개 · 기본 2충전).",
         "fn": lambda a, b: c05_song_cast(a, b, SERA_G, SHINE, "main_glow", wings=True),
         "vfx": {"slug": "vfx_03_solo_melody", "anchor": "target_hitbox_closest", "triggerFrame": 2, "layer": "over"}},
        {"slug": "12_keySpace_glissando", "key": "Space", "sub": "이동기", "category": "대응 · 긴급 · 이동",
         "skillId": "job.seraphic-bard.nine.m", "ko": "글리산도 스텝", "en": "Glissando Step", "fps": 14.0, "hitFrame": 1, "peakFrame": 1,
         "desc": "황금 오선지 잔상을 남기며 입력 방향으로 매끄럽게 지상 이동합니다.", "fn": c05_Space_glissando, "vfx": None},
        {"slug": "13_keyR1_ensemble", "key": "R", "sub": "R · 용맹의 지휘자", "category": "기원 핵심 (3루트)",
         "skillId": "job.seraphic-bard.nine.r1", "ko": "협연 지휘", "en": "Ensemble Conduct", "fps": 11.0, "hitFrame": 2, "peakFrame": 2,
         "desc": "공명음 1 소비. 동료와 협연을 요청하고 다음 2완주에 화답 폭발.",
         "fn": lambda a, b: c05_song_cast(a, b, SERA_G, SHINE, "main_glow"),
         "vfx": {"slug": "vfx_06_ensemble_sigil", "anchor": "target_hitbox_closest", "triggerFrame": 2, "layer": "over"}},
        {"slug": "14_keyR2_guardian_phrase", "key": "R", "sub": "R · 성역의 수호성가", "category": "기원 핵심 (3루트)",
         "skillId": "job.seraphic-bard.nine.r2", "ko": "수호 악절", "en": "Guardian Phrase", "fps": 11.0, "hitFrame": 2, "peakFrame": 2,
         "desc": "공명음 2 소비. 파티 3층 수호 성가 보호막 전개 & 잔량 회복 전환.",
         "fn": lambda a, b: c05_song_cast(a, b, SERA_G, SERA_W, "main_glow", dome=True), "vfx": None},
        {"slug": "15_keyR3_hero_requiem", "key": "R", "sub": "R · 영웅의 진혼곡", "category": "기원 핵심 (3루트)",
         "skillId": "job.seraphic-bard.nine.r3", "ko": "영웅의 진혼가", "en": "Heroic Requiem", "fps": 11.0, "hitFrame": 2, "peakFrame": 2,
         "desc": "이동 가능 토글 연주. 최대 3악절 진혼가 무대 전개 (장판 유지).",
         "fn": lambda a, b: c05_song_cast(a, b, PINK, SERA_W, "main_pink", wings=True),
         "vfx": {"slug": "vfx_07_requiem_stage", "anchor": "target_hitbox_closest", "triggerFrame": 2, "layer": "ground"}},
        {"slug": "16_keyF_choir_chorus", "key": "F", "sub": "광역 회복", "category": "직업 보조 / 필살기",
         "skillId": "job.seraphic-bard.nine.f", "ko": "성가대의 합창", "en": "Choir Chorus", "fps": 10.0, "hitFrame": 2, "peakFrame": 2,
         "desc": "파티 광역 직접 회복 + 천상의 성가 화음 (자원 무소비 · 쿨타임 20초).",
         "fn": lambda a, b: c05_song_cast(a, b, PINK, SHINE, "main_pink", wings=True),
         "vfx": {"slug": "vfx_04_choir_harmony", "anchor": "target_hitbox_closest", "triggerFrame": 2, "layer": "ground"}},
        {"slug": "17_keyV_heroic_march", "key": "V", "sub": "필살기", "category": "직업 보조 / 필살기",
         "skillId": "job.seraphic-bard.nine.v", "ko": "영웅들의 행진곡", "en": "Heroic March", "fps": 11.0, "hitFrame": 3, "peakFrame": 3,
         "desc": "필살기 게이지 100 소비. 황금·장미빛 화음 빛기둥이 쏟아지는 광역 대성가.",
         "fn": c05_V_heroic_march,
         "vfx": {"slug": "vfx_08_heroic_march_pillars", "anchor": "target_hitbox_closest", "triggerFrame": 3, "layer": "over"}},
    ]
    cfg = {
        "slug": "05_bard", "ko_title": "05 음유시인 (세라픽 바드)", "role": "힐러 / 지원",
        "weapon_desc": "Quality-5 본체 + 꽃장식 황금 하프",
        "sandbox_desc": "스타카토/관통음 음표 투사체, 독주/합창/행진 선율, 영웅의 진혼가 무대와 영웅들의 행진곡 빛기둥을 확인하세요.",
        "accent_rgb": (255, 206, 132), "preview_tag": "Bard", "html_short": "bard",
        "idle_main_off": (11, -1), "idle_off_off": None,
        "idle_main_behind_on_front": False, "idle_off_in_front_on_front": False,
    }
    return export_character_package(cfg, assets, skills, vfx_specs)


if __name__ == "__main__":
    build_04_chronomancer()
    build_05_bard()
