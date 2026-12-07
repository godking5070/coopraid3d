"""
Build complete 9-Key Skill Animations (21 each — full 2/3/4/F/R DPS loadouts!) +
Separated Target-Hitbox-Closest VFX (9 each) for the 2 Dealers in Playable12-Sephiria-Tiny:
  - 07_dual_blade (쌍검 암살자 · 나이트블레이드 9키)
  - 09_forest_archer (숲의 궁수 · 스피릿 레인저 9키)
"""
from __future__ import annotations

import math
import numpy as np
from PIL import Image
from sephiria_skill_engine import (
    CANVAS, SHINE, IVORY, SILV, STEEL, GOLD_W, GOLD_L, GOLD, GOLD_S, OUT,
    new_buf, put, rect, line_px, outline_im, blit_centered, tint_sprite,
    load_char_base, compose_frame, export_character_package,
    get_weapon_world_geom, draw_weapon_smear, draw_sparkle, draw_ground_ring,
    draw_dome_barrier, draw_star_burst, draw_sky_pillar, draw_dust_puff,
    draw_slash_x, draw_leaf_petal, draw_beam_ray, draw_vortex_swirl,
)

# ==============================================================================
# DEALER 1: 07_dual_blade (쌍검 암살자 · 나이트블레이드 9키)
# ==============================================================================

AMET_W = (248, 236, 255, 255)
AMET_L = (212, 162, 255, 255)
AMET   = (156, 86, 242, 255)
AMET_D = (84, 34, 148, 255)
SHAD_D = (34, 20, 56, 235)
CYAN_W = (224, 254, 255, 255)
CYAN_L = (132, 224, 255, 255)
CYAN   = (66, 158, 248, 255)
POIS_L = (162, 252, 134, 255)
POIS   = (76, 198, 72, 255)


def draw_dag_horiz(glow=False) -> Image.Image:
    b = new_buf(20, 10)
    c0, c1, c2 = (AMET_W, AMET_L, AMET) if glow else (SHINE, AMET_L, AMET)
    rect(b, 2, 4, 5, 6, GOLD); rect(b, 5, 3, 7, 7, AMET_D); put(b, 6, 3, GOLD_L); put(b, 6, 6, GOLD_S)
    for x in range(7, 17):
        put(b, x, 4, c0 if x > 11 else c1)
        put(b, x, 5, c1 if x > 12 else c2)
    put(b, 17, 4, c0); put(b, 18, 4, c0)
    im = outline_im(b, AMET if glow else OUT)
    return outline_im(np.asarray(im), OUT) if glow else im


def draw_dag_cleave(glow=False) -> Image.Image:
    b = new_buf(18, 18)
    c0, c1, c2 = (AMET_W, AMET_L, AMET) if glow else (SHINE, AMET_L, AMET)
    put(b, 2, 3, GOLD_L); put(b, 3, 4, AMET_D); put(b, 4, 3, GOLD); put(b, 3, 5, GOLD_S)
    for k in range(12):
        x, y = 4 + k, 4 + k
        put(b, x, y, c0 if k > 5 else c1)
        put(b, x, y + 1, c2)
        if k < 10:
            put(b, x + 1, y, c1)
    put(b, 16, 16, c0)
    im = outline_im(b, AMET if glow else OUT)
    return outline_im(np.asarray(im), OUT) if glow else im


def draw_dag_up(glow=False) -> Image.Image:
    b = new_buf(12, 20)
    c0, c1, c2 = (AMET_W, AMET_L, AMET) if glow else (SHINE, AMET_L, AMET)
    rect(b, 5, 15, 7, 18, GOLD); rect(b, 3, 13, 9, 15, AMET_D); put(b, 3, 13, GOLD_L); put(b, 8, 13, GOLD_L)
    for y in range(3, 13):
        put(b, 5, y, c0 if y < 8 else c1)
        put(b, 6, y, c1 if y < 9 else c2)
    put(b, 5, 2, c0); put(b, 6, 2, c0)
    im = outline_im(b, AMET if glow else OUT)
    return outline_im(np.asarray(im), OUT) if glow else im


DAG_ANCHORS = {
    "dag_horiz":       (3.5, 4.5, 18.0, 4.5, 3.0),
    "dag_horiz_glow":  (3.5, 4.5, 18.0, 4.5, 3.0),
    "dag_cleave":      (3.0, 4.0, 16.0, 16.0, 3.0),
    "dag_cleave_glow": (3.0, 4.0, 16.0, 16.0, 3.0),
    "dag_up":          (5.5, 16.0, 5.5, 2.0, 3.0),
    "dag_up_glow":     (5.5, 16.0, 5.5, 2.0, 3.0),
}


def load_07_assets() -> dict:
    a = load_char_base("07_dual_blade")
    a["main_glow"] = tint_sprite(a["main_idle"], (232, 182, 255), 0.50)
    a["off_glow"]  = tint_sprite(a["off_idle"],  (232, 182, 255), 0.50)
    a["dag_horiz"] = draw_dag_horiz(False)
    a["dag_horiz_glow"] = draw_dag_horiz(True)
    a["dag_cleave"] = draw_dag_cleave(False)
    a["dag_cleave_glow"] = draw_dag_cleave(True)
    a["dag_up"] = draw_dag_up(False)
    a["dag_up_glow"] = draw_dag_up(True)
    return a


def _c07(a, is_back, **kw):
    kw.setdefault("cape_col", (214, 198, 240, 255))
    kw.setdefault("cape_acc", AMET_L)
    kw.setdefault("main_off", (10, -4))
    kw.setdefault("off_key", "off_idle")
    kw.setdefault("off_off", (-9, -3))
    kw.setdefault("main_front", False)  # Face-safe front layering!
    kw.setdefault("off_front", not is_back)
    return compose_frame(a, is_back, **kw)


def c07_slash(a, is_back, style="horiz", core=SHINE, mid=AMET_L, tail=AMET, outer=(84, 34, 148, 175), x_cross=False, lunge=3):
    """Crisp twin-blade melee slash with pixel-exact dagger-tip crescent smear!"""
    out = []
    # F0: Low shadow crouch coil
    out.append(_c07(a, is_back, body_dx=-2, body_dy=1, lean_x=-1, squash_y=1,
                    main_key="dag_up_glow", main_off=(6, -9), off_key="off_glow", off_off=(-10, -2)))
    # F1: Fast strike 1 with tip-anchored smear
    sm1, bg1 = new_buf(), new_buf()
    draw_dust_puff(bg1, 22, 47, r=2, fade=0.8)
    dk1 = "dag_horiz_glow" if style != "up" else "dag_up_glow"
    off1 = (11, -2) if style != "up" else (10, -9)
    g1 = get_weapon_world_geom(a[dk1], DAG_ANCHORS[dk1], lunge, 0, off1, is_back)
    draw_weapon_smear(sm1, g1, tail_ang_deg=-130 if style != "up" else 45, width_ratio=0.62, core=core, mid=mid, tail=tail, outer=outer, extra_reach=2.0)
    out.append(_c07(a, is_back, body_dx=lunge, lean_x=2, cape_flare=2, walk_pose="walk0", tint_rgb=mid[:3], tint_amt=0.18,
                    main_key=dk1, main_off=off1, off_key="off_glow", off_off=(-8, 0), bg_vfx=bg1, smear_vfx=sm1,
                    ghost_list=[(-3, 0, (156, 86, 242), 95)]))
    # F2: Peak twin-blade cleave / cross-rip!
    sm2, fg2, bg2 = new_buf(), new_buf(), new_buf()
    draw_ground_ring(bg2, 34, 47, 15, 5, col=tail, hi=mid)
    dk2 = "dag_cleave_glow" if style in ("cleave", "cross") else "dag_horiz_glow"
    off2 = (11, 2) if dk2 == "dag_cleave_glow" else (12, -2)
    g2 = get_weapon_world_geom(a[dk2], DAG_ANCHORS[dk2], lunge + 1, 0, off2, is_back)
    draw_weapon_smear(sm2, g2, tail_ang_deg=-105, width_ratio=0.66, core=core, mid=mid, tail=tail, outer=outer, extra_reach=3.0)
    if x_cross:
        draw_slash_x(fg2, int(g2["tx"]), int(g2["ty"]) - 2, arm=9, core=core, mid=mid, edge=tail)
    else:
        draw_sparkle(fg2, int(g2["tx"]), int(g2["ty"]), r=3, core=core, edge=mid)
    out.append(_c07(a, is_back, body_dx=lunge + 1, lean_x=2, squash_y=1, cape_flare=2, walk_pose="walk2", tint_rgb=mid[:3], tint_amt=0.26,
                    main_key=dk2, main_off=off2, off_key="off_glow", off_off=(-9, 0),
                    bg_vfx=bg2, smear_vfx=sm2, fg_vfx=fg2, ghost_list=[(-2, 0, (156, 86, 242), 75)]))
    # F3: Fading smear follow-through
    sm3 = new_buf()
    g3 = get_weapon_world_geom(a[dk2], DAG_ANCHORS[dk2], lunge, 0, off2, is_back)
    draw_weapon_smear(sm3, g3, tail_ang_deg=-35, width_ratio=0.38, core=mid, mid=tail, tail=outer, outer=outer, fade_mode=True)
    out.append(_c07(a, is_back, body_dx=lunge, lean_x=1, main_key=dk2.replace("_glow", ""), main_off=off2, smear_vfx=sm3))
    out.append(_c07(a, is_back, body_dx=1))
    out.append(_c07(a, is_back))
    return out


def c07_throw(a, is_back, col_m=AMET, col_hi=AMET_L):
    """Throwing kunai / poison needle pose (6F)."""
    out = []
    out.append(_c07(a, is_back, body_dx=-2, squash_y=1, lean_x=-1, main_key="dag_up_glow", main_off=(7, -8)))
    fg1 = new_buf()
    line_px(fg1, 44, 38, 60, 38, col_hi, 2)
    draw_sparkle(fg1, 56, 38, r=3, core=SHINE, edge=col_m)
    out.append(_c07(a, is_back, body_dx=2, lean_x=2, cape_flare=2, walk_pose="walk0", tint_rgb=col_hi[:3], tint_amt=0.22,
                    main_key="dag_horiz_glow", main_off=(12, -2), fg_vfx=fg1))
    fg2 = new_buf()
    draw_sparkle(fg2, 54, 36, r=2, core=SHINE, edge=col_hi)
    out.append(_c07(a, is_back, body_dx=2, lean_x=1, main_key="dag_horiz", main_off=(11, -2), fg_vfx=fg2))
    out.append(_c07(a, is_back, body_dx=1))
    out.append(_c07(a, is_back))
    out.append(_c07(a, is_back))
    return out


def c07_smoke_cloak(a, is_back, col_hi=AMET_L, col_m=AMET, dash=False):
    """[Q] 연막 외투 / [Space] 사각 스텝 / [3/4/F] 연막 수호·밤의 장막·야행로 (6F)."""
    out = []
    out.append(_c07(a, is_back, body_dx=-1, squash_y=1, main_key="main_glow", off_key="off_glow"))
    for fi in range(1, 4):
        bg, fg = new_buf(), new_buf()
        dx = [0, 4, 6, 3][fi] if dash else 0
        draw_ground_ring(bg, 32, 47, 14 + fi * 2, 5, col=col_m, hi=col_hi)
        draw_dust_puff(bg, 22 if dash else 20, 44, r=4 if fi == 2 else 3, fade=0.88, col_hi=(116, 86, 158, 225), col_lo=SHAD_D)
        draw_dust_puff(bg, 42 if not dash else 16, 42, r=3, fade=0.82, col_hi=(132, 98, 178, 215), col_lo=SHAD_D)
        if not dash and fi == 2:
            draw_dome_barrier(fg, 32, 37, 15, 14, rim_hi=SHINE, rim=col_hi, accent=col_m, fill=(84, 34, 148, 52))
        ghosts = [(-4 + dx // 2, 0, (156, 86, 242), 120), (-10 + dx // 2, 0, (84, 34, 148), 72)] if (dash or fi == 2) else None
        out.append(_c07(a, is_back, body_dx=dx, lean_x=2 if dash else 0, cape_flare=2, walk_pose="walk0" if (dash and fi == 1) else ("walk2" if dash and fi == 2 else None),
                        tint_rgb=col_hi[:3], tint_amt=0.25 if fi == 2 else 0.14, main_key="main_glow", off_key="off_glow",
                        bg_vfx=bg, fg_vfx=fg, ghost_list=ghosts))
    out.append(_c07(a, is_back, body_dx=1 if dash else 0))
    out.append(_c07(a, is_back))
    return out


def c07_V_eternal_demise(a, is_back):
    """[V] 영겁의 절명 (8F): 그림자 분신 난무 후 보라·백열 대절명!"""
    out = []
    out.append(_c07(a, is_back, body_dx=-2, squash_y=2, main_key="dag_up_glow", main_off=(6, -8), off_key="off_glow"))
    for fi in range(1, 5):
        bg, sm, fg = new_buf(), new_buf(), new_buf()
        peak = fi in (3, 4)
        draw_ground_ring(bg, 32, 47, 22 if peak else 16, 7 if peak else 5, col=AMET, hi=SHINE, fill_rgba=(126, 54, 212, 58 if peak else 34))
        dk = "dag_cleave_glow" if fi % 2 == 0 else "dag_horiz_glow"
        off = (11, 2) if dk == "dag_cleave_glow" else (11, -2)
        g = get_weapon_world_geom(a[dk], DAG_ANCHORS[dk], 2 if peak else 0, 0, off, is_back)
        draw_weapon_smear(sm, g, tail_ang_deg=-140 if fi % 2 == 1 else -105, width_ratio=0.68, core=SHINE, mid=AMET_W, tail=AMET, outer=AMET_D, extra_reach=3.5)
        if peak:
            draw_slash_x(fg, int(g["tx"]), int(g["ty"]) - 2, arm=12, core=SHINE, mid=AMET_L, edge=AMET)
        out.append(_c07(a, is_back, body_dx=2 if peak else 0, lean_x=2, cape_flare=2, tint_rgb=(232, 188, 255), tint_amt=0.35 if peak else 0.22,
                        main_key=dk, main_off=off, off_key="off_glow", off_off=(-9, -1),
                        bg_vfx=bg, smear_vfx=sm, fg_vfx=fg,
                        ghost_list=[(-8, -2, (176, 108, 255), 110), (8, -2, (116, 56, 206), 95)]))
    out.append(_c07(a, is_back, body_dx=1, main_key="main_glow"))
    out.append(_c07(a, is_back))
    out.append(_c07(a, is_back))
    return out


# 07_dual_blade 9 separated target VFX
def v07_01_blackmoon_x(_):
    fs = []
    for fi, arm in enumerate([8, 16, 19, 13, 8]):
        b = new_buf()
        if fi <= 3:
            draw_ground_ring(b, 32, 46, 10 + fi * 4, 4 + fi, col=AMET, hi=AMET_L)
            draw_slash_x(b, 32, 34, arm=arm, core=SHINE if fi <= 2 else AMET_L, mid=AMET_L if fi <= 2 else AMET, edge=AMET_D)
        else:
            for sx, sy in [(20, 22), (44, 22), (20, 44), (44, 44)]:
                draw_sparkle(b, sx, sy, r=2, core=AMET_W, edge=AMET)
        fs.append(Image.fromarray(b, "RGBA"))
    return fs


def v07_02_kunai_throw(_):
    fs = []
    for fi in range(2):
        b = new_buf()
        line_px(b, 8 + fi * 4, 32, 34, 32, AMET_L, 2)
        for k in range(16):
            hw = max(0, int(round((1.0 - k / 16.0) * 3.2)))
            for dy in range(-hw, hw + 1):
                put(b, 34 + k, 32 + dy, SHINE if abs(dy) == 0 else (AMET_L if abs(dy) == 1 else AMET))
        fs.append(Image.fromarray(b, "RGBA"))
    for fi, r in enumerate([13, 17, 10]):
        b = new_buf()
        draw_slash_x(b, 32, 32, arm=r, core=SHINE if fi == 0 else AMET_L, mid=AMET_L, edge=AMET_D)
        fs.append(Image.fromarray(b, "RGBA"))
    return fs


def v07_03_shatter_rend(_):
    fs = []
    for fi in range(5):
        b = new_buf()
        r = [11, 19, 24, 18, 12][fi]
        draw_ground_ring(b, 32, 46, r, max(4, r // 3), col=AMET, hi=GOLD_L if fi <= 2 else AMET_L)
        if fi <= 2:
            draw_star_burst(b, 32, 36, r=max(8, r - 4), spikes=6, core=SHINE, mid=GOLD_W, edge=AMET_L, outer=AMET_D)
        else:
            for sx, sy in [(18, 30), (46, 30), (26, 22), (38, 22)]:
                draw_sparkle(b, sx, sy, r=2 if fi == 3 else 1, core=GOLD_L, edge=AMET)
        fs.append(Image.fromarray(b, "RGBA"))
    return fs


def v07_04_shadow_counter(_):
    fs = []
    for fi, arm in enumerate([9, 17, 14, 9, 6]):
        b = new_buf()
        draw_ground_ring(b, 32, 46, 12 + fi * 3, 4 + fi, col=CYAN, hi=SHINE)
        draw_slash_x(b, 32, 34, arm=arm, core=SHINE, mid=CYAN_L, edge=AMET)
        fs.append(Image.fromarray(b, "RGBA"))
    return fs


def v07_05_smoke_ward(_):
    fs = []
    for fi in range(5):
        b = new_buf()
        r = [10, 16, 19, 17, 14][fi]
        draw_ground_ring(b, 32, 46, r, max(4, r // 3), col=AMET, hi=AMET_L)
        draw_dome_barrier(b, 32, 34, r, r - 1, rim_hi=SHINE, rim=AMET_L, accent=AMET, fill=(84, 34, 148, 54 if fi == 2 else 30))
        fs.append(Image.fromarray(b, "RGBA"))
    return fs


def v07_06_poison_needle(_):
    fs = []
    for fi in range(2):
        b = new_buf()
        draw_beam_ray(b, 10 + fi * 4, 32, 48 + fi * 3, 32, half_w=2, core=SHINE, mid=POIS_L, edge=POIS)
        fs.append(Image.fromarray(b, "RGBA"))
    for fi, r in enumerate([13, 18, 12]):
        b = new_buf()
        draw_ground_ring(b, 32, 44, r, max(4, r // 3), col=POIS, hi=POIS_L)
        draw_star_burst(b, 32, 32, r=max(6, r - 4), spikes=4, core=SHINE, mid=POIS_L, edge=POIS, outer=AMET_D)
        fs.append(Image.fromarray(b, "RGBA"))
    return fs


def v07_07_execution_mark(_):
    fs = []
    for fi in range(6):
        b = new_buf()
        r = [12, 20, 24, 19, 14, 9][fi]
        draw_ground_ring(b, 32, 46, r, max(4, r // 3), col=AMET, hi=SHINE if fi <= 2 else AMET_L, cross=(fi <= 2))
        if fi <= 3:
            draw_slash_x(b, 32, 32, arm=min(22, r), core=SHINE, mid=AMET_W, edge=AMET)
            line_px(b, 32, 8, 32, 52, SHINE if fi == 1 else AMET_L, 2 if fi in (1, 2) else 1)
        else:
            for sx, sy in [(18, 22), (46, 22), (18, 44), (46, 44)]:
                draw_sparkle(b, sx, sy, r=2 if fi == 4 else 1, core=AMET_W, edge=AMET)
        fs.append(Image.fromarray(b, "RGBA"))
    return fs


def v07_08_seal_rune(_):
    """Persistent R3 Detonation Seal Rune at target hitbox closest point (7F, loops 3..6)."""
    fs = []
    for fi in range(7):
        b = new_buf()
        r = 11 if fi == 0 else (18 if fi == 1 else 21 + (fi % 2))
        draw_ground_ring(b, 32, 46, r, max(4, r // 3), col=AMET, hi=SHINE, fill_rgba=(126, 54, 212, 48), cross=True)
        draw_slash_x(b, 32, 46, arm=max(5, r // 3), core=SHINE, mid=AMET_L, edge=AMET)
        if fi >= 2:
            for idx, (ex, ey0) in enumerate([(20, 38), (32, 34), (44, 38)]):
                draw_sparkle(b, ex, ey0 - ((fi * 2 + idx * 3) % 10), r=1, core=SHINE, edge=AMET_L)
        fs.append(Image.fromarray(b, "RGBA"))
    return fs


def v07_09_eternal_demise(_):
    """Ultimate Eternal Demise: multi-slash shadow storm + violet cataclysm pillar (7F)."""
    fs = []
    for fi in range(7):
        b = new_buf()
        inten = [0.85, 1.0, 1.0, 0.92, 0.72, 0.50, 0.32][fi]
        draw_ground_ring(b, 32, 47, 18 + min(fi, 3) * 4, 6 + min(fi, 3), col=AMET, hi=SHINE, fill_rgba=(132, 54, 224, int(68 * inten)))
        draw_sky_pillar(b, 32, 47, half_w=[4, 12, 16, 12, 8, 4, 2][fi], intensity=inten,
                        c0=(255, 248, 255), c1=(224, 174, 255), c2=(156, 86, 242), c3=(84, 34, 148))
        if fi in (1, 2, 3):
            draw_slash_x(b, 32, 30, arm=22 if fi == 2 else 16, core=SHINE, mid=AMET_W, edge=AMET)
        for sx, sy in [(12, 18), (52, 18), (14, 40), (50, 40)]:
            draw_sparkle(b, sx, sy, r=3 if fi == 2 else 1, core=SHINE, edge=AMET_L)
        fs.append(Image.fromarray(b, "RGBA"))
    return fs


def build_07_dual_blade():
    assets = load_07_assets()
    vfx_specs = [
        {"slug": "vfx_01_blackmoon_x", "ko": "흑월 X자 절개", "en": "Blackmoon Cross Rip", "skills": "1-3 흑월 절개 · 2 절개 연격 · 3 순간 절개",
         "fps": 13.0, "pivot": [32, 46], "layer": "over", "anchor": "target_hitbox_closest", "persist": False,
         "desc": "대상 히트박스 최단점에 새겨지는 자수정 X자 쌍검 교차 참격", "fn": v07_01_blackmoon_x},
        {"slug": "vfx_02_kunai_throw", "ko": "자수정 비수 투사체", "en": "Amethyst Kunai Throw", "skills": "2 비수 투척술 · 3 급소 투척",
         "fps": 14.0, "pivot": [32, 32], "layer": "over", "anchor": "projectile_to_target", "persist": False,
         "desc": "중거리(15m) 자수정 비수가 대상 최단점에 꽂히며 X자 섬광 폭발", "fn": v07_02_kunai_throw},
        {"slug": "vfx_03_shatter_rend", "ko": "파쇄 무력화 균열", "en": "Shatter Rend Burst", "skills": "2 파쇄 연격 · 4 힘줄 절단",
         "fps": 12.0, "pivot": [32, 46], "layer": "over", "anchor": "target_hitbox_closest", "persist": False,
         "desc": "대상 최단점에 높은 무력화 충격을 주는 황금·자수정 파쇄 폭발", "fn": v07_03_shatter_rend},
        {"slug": "vfx_04_shadow_counter", "ko": "그림자 반전 카운터", "en": "Shadow Reversal Counter", "skills": "4 그림자 반전",
         "fps": 13.0, "pivot": [32, 46], "layer": "over", "anchor": "target_hitbox_closest", "persist": False,
         "desc": "청백·자수정 정면 카운터 X섬광", "fn": v07_04_shadow_counter},
        {"slug": "vfx_05_smoke_ward", "ko": "연막·밤의 장막", "en": "Shadow Veil Ward", "skills": "3 연막 수호 · 4 밤의 장막",
         "fps": 11.0, "pivot": [32, 46], "layer": "over", "anchor": "target_hitbox_closest", "persist": False,
         "desc": "지정 아군을 감싸는 자수정 그림자 수호 장막", "fn": v07_05_smoke_ward},
        {"slug": "vfx_06_poison_needle", "ko": "유도 독침 투사체", "en": "Homing Poison Needle", "skills": "F 유도 독침",
         "fps": 14.0, "pivot": [32, 32], "layer": "over", "anchor": "projectile_to_target", "persist": False,
         "desc": "적에게 날아가 독성 표식을 새기는 유도 독침 투사체", "fn": v07_06_poison_needle},
        {"slug": "vfx_07_execution_mark", "ko": "종언의 처형 십자", "en": "Execution Cross Burst", "skills": "R1 종언의 일격 · R2 흑월 종결",
         "fps": 12.0, "pivot": [32, 46], "layer": "over", "anchor": "target_hitbox_closest", "persist": False,
         "desc": "인장·박자를 소비해 대상 히트박스 최단점을 가르는 초대형 처형 참격", "fn": v07_07_execution_mark},
        {"slug": "vfx_08_seal_rune", "ko": "기폭 봉인 인장", "en": "Detonation Seal Rune", "skills": "R3 기폭 봉인",
         "fps": 10.0, "pivot": [32, 46], "layer": "ground", "anchor": "target_hitbox_closest", "persist": True,
         "desc": "대상 최단점 지면에 부착되어 조건 기폭을 대기하는 그림자 봉인 장판", "fn": v07_08_seal_rune},
        {"slug": "vfx_09_eternal_demise", "ko": "영겁의 절명 대참격", "en": "Eternal Demise Cataclysm", "skills": "V 영겁의 절명",
         "fps": 12.0, "pivot": [32, 47], "layer": "over", "anchor": "target_hitbox_closest", "persist": False,
         "desc": "필살기 영겁의 절명. 자수정 그림자 난무와 수직 대참격 폭발", "fn": v07_09_eternal_demise},
    ]
    v_x = {"slug": "vfx_01_blackmoon_x", "anchor": "target_hitbox_closest", "triggerFrame": 2, "layer": "over"}
    v_k = {"slug": "vfx_02_kunai_throw", "anchor": "projectile_to_target", "triggerFrame": 1, "layer": "over"}
    v_sh = {"slug": "vfx_03_shatter_rend", "anchor": "target_hitbox_closest", "triggerFrame": 2, "layer": "over"}
    v_c = {"slug": "vfx_04_shadow_counter", "anchor": "target_hitbox_closest", "triggerFrame": 1, "layer": "over"}
    v_w = {"slug": "vfx_05_smoke_ward", "anchor": "target_hitbox_closest", "triggerFrame": 2, "layer": "over"}
    v_p = {"slug": "vfx_06_poison_needle", "anchor": "projectile_to_target", "triggerFrame": 1, "layer": "over"}
    v_e = {"slug": "vfx_07_execution_mark", "anchor": "target_hitbox_closest", "triggerFrame": 2, "layer": "over"}
    v_s = {"slug": "vfx_08_seal_rune", "anchor": "target_hitbox_closest", "triggerFrame": 2, "layer": "ground"}
    v_v = {"slug": "vfx_09_eternal_demise", "anchor": "target_hitbox_closest", "triggerFrame": 3, "layer": "over"}

    skills = [
        {"slug": "01_key1_1_shadow_slash", "key": "1", "sub": "1-1 콤보", "category": "1번 콤보 (암영 검술)", "skillId": "job.nightblade.nine.g1#1",
         "ko": "그림자 베기", "en": "Shadow Slash", "fps": 13.0, "hitFrame": 1, "peakFrame": 2, "desc": "암영 검술 1타. 자수정 쌍검 고속 수평 베기 (단검 끝 밀착 스미어).",
         "fn": lambda a, b: c07_slash(a, b, "horiz"), "vfx": None},
        {"slug": "02_key1_2_crescent_cross", "key": "1", "sub": "1-2 콤보", "category": "1번 콤보 (암영 검술)", "skillId": "job.nightblade.nine.g1#2",
         "ko": "초승달 교차", "en": "Crescent Cross", "fps": 13.0, "hitFrame": 2, "peakFrame": 2, "desc": "암영 검술 2타. 양손 쌍검을 교차시켜 초승달 X자 참격을 긋습니다.",
         "fn": lambda a, b: c07_slash(a, b, "cross", x_cross=True), "vfx": None},
        {"slug": "03_key1_3_blackmoon_rip", "key": "1", "sub": "1-3 완주", "category": "1번 콤보 (암영 검술)", "skillId": "job.nightblade.nine.g1#3",
         "ko": "흑월 절개", "en": "Blackmoon Rip", "fps": 12.0, "hitFrame": 2, "peakFrame": 2, "desc": "암영 검술 3타. 그림자 인장 수급 + 대상 최단점 흑월 X자 절개 폭발.",
         "fn": lambda a, b: c07_slash(a, b, "cleave", x_cross=True, lunge=4), "vfx": v_x},
        {"slug": "04_key2_rend_combo", "key": "2", "sub": "2 기본 선택", "category": "2번 교체 콤보 (3선택)", "skillId": "job.nightblade.nine.g20",
         "ko": "절개 연격", "en": "Rend Combo", "fps": 13.0, "hitFrame": 2, "peakFrame": 2, "desc": "근거리 고속 쌍검 절개 연격 (대상 최단점 X자 참격).",
         "fn": lambda a, b: c07_slash(a, b, "cross", x_cross=True), "vfx": v_x},
        {"slug": "05_key2_kunai_combo", "key": "2", "sub": "2 교체 (중거리)", "category": "2번 교체 콤보 (3선택)", "skillId": "job.nightblade.nine.g21",
         "ko": "비수 투척술", "en": "Kunai Barrage", "fps": 13.0, "hitFrame": 1, "peakFrame": 1, "desc": "중거리(15m) 자수정 비수 투척 콤보 (투사체→최단점).",
         "fn": lambda a, b: c07_throw(a, b, AMET, AMET_L), "vfx": v_k},
        {"slug": "06_key2_shatter_combo", "key": "2", "sub": "2 교체 (무력화)", "category": "2번 교체 콤보 (3선택)", "skillId": "job.nightblade.nine.g22",
         "ko": "파쇄 연격", "en": "Shatter Combo", "fps": 12.0, "hitFrame": 2, "peakFrame": 2, "desc": "무력화 강화 쌍검 강타 콤보 (황금·자수정 파쇄 폭발).",
         "fn": lambda a, b: c07_slash(a, b, "cleave", core=SHINE, mid=GOLD_L, tail=AMET, outer=AMET_D), "vfx": v_sh},
        {"slug": "07_key3_flash_rend", "key": "3", "sub": "3 기본 보조", "category": "3번 보조 기술 (3선택)", "skillId": "job.nightblade.nine.a0",
         "ko": "순간 절개", "en": "Instant Rend", "fps": 14.0, "hitFrame": 2, "peakFrame": 2, "desc": "수동 보조 고속 근접 쌍검 절개.",
         "fn": lambda a, b: c07_slash(a, b, "horiz", x_cross=True, lunge=4), "vfx": v_x},
        {"slug": "08_key3_vital_throw", "key": "3", "sub": "3 교체 보조", "category": "3번 보조 기술 (3선택)", "skillId": "job.nightblade.nine.a1",
         "ko": "급소 투척", "en": "Vital Throw", "fps": 14.0, "hitFrame": 1, "peakFrame": 1, "desc": "원거리(20m) 급소 암기 투척 (투사체→최단점).",
         "fn": lambda a, b: c07_throw(a, b, GOLD, GOLD_L), "vfx": v_k},
        {"slug": "09_key3_smoke_guard", "key": "3", "sub": "3 교체 (아군보호)", "category": "3번 보조 기술 (3선택)", "skillId": "job.nightblade.nine.a2",
         "ko": "연막 수호", "en": "Smoke Guard", "fps": 11.0, "hitFrame": 2, "peakFrame": 2, "desc": "지정 동료 보호막 (자원 무소비 · 대상 위치 연막 장막).",
         "fn": lambda a, b: c07_smoke_cloak(a, b, AMET_L, AMET, False), "vfx": v_w},
        {"slug": "10_key4_shadow_reversal", "key": "4", "sub": "4 카운터", "category": "4번 역할 선택 (3선택)", "skillId": "job.nightblade.nine.c0",
         "ko": "그림자 반전", "en": "Shadow Reversal", "fps": 14.0, "hitFrame": 1, "peakFrame": 2, "desc": "신호 중 정면 적중 카운터 (청백·자수정 반전 섬광).",
         "fn": lambda a, b: c07_slash(a, b, "up", core=SHINE, mid=CYAN_L, tail=CYAN, outer=AMET_D, x_cross=True), "vfx": v_c},
        {"slug": "11_key4_tendon_cut", "key": "4", "sub": "4 교체 (무력화)", "category": "4번 역할 선택 (3선택)", "skillId": "job.nightblade.nine.c1",
         "ko": "힘줄 절단", "en": "Tendon Sever", "fps": 12.0, "hitFrame": 2, "peakFrame": 2, "desc": "고무력화 하단 절단 (카운터 대체 아님).",
         "fn": lambda a, b: c07_slash(a, b, "cleave", core=SHINE, mid=GOLD_L, tail=AMET, outer=AMET_D), "vfx": v_sh},
        {"slug": "12_key4_night_veil", "key": "4", "sub": "4 교체 (보호)", "category": "4번 역할 선택 (3선택)", "skillId": "job.nightblade.nine.c2",
         "ko": "밤의 장막", "en": "Night Veil", "fps": 11.0, "hitFrame": 2, "peakFrame": 2, "desc": "자신·지정 동료 보호 장막 (카운터 대체 아님).",
         "fn": lambda a, b: c07_smoke_cloak(a, b, CYAN_L, AMET, False), "vfx": v_w},
        {"slug": "13_keyQ_smoke_cloak", "key": "Q", "sub": "개인 방어", "category": "방어 · 이동", "skillId": "job.nightblade.nine.q",
         "ko": "연막 외투", "en": "Smoke Cloak", "fps": 11.0, "hitFrame": 2, "peakFrame": 2, "desc": "개인 피해 감소 (시전 중 발동 가능 · 보라 연막 장막).",
         "fn": lambda a, b: c07_smoke_cloak(a, b, AMET_L, AMET, False), "vfx": None},
        {"slug": "14_keySpace_blindspot_step", "key": "Space", "sub": "이동기", "category": "방어 · 이동", "skillId": "job.nightblade.nine.m",
         "ko": "사각 스텝", "en": "Blindspot Step", "fps": 15.0, "hitFrame": 1, "peakFrame": 1, "desc": "자수정 그림자 잔상을 남기며 빠르게 지상 이동합니다.",
         "fn": lambda a, b: c07_smoke_cloak(a, b, AMET_L, AMET, True), "vfx": None},
        {"slug": "15_keyR1_final_strike", "key": "R", "sub": "R · 사각의 집행자", "category": "기원 핵심 (3루트)", "skillId": "job.nightblade.nine.r1",
         "ko": "종언의 일격", "en": "Final Execution", "fps": 12.0, "hitFrame": 2, "peakFrame": 2, "desc": "인장 2 소비. 약점 정보 추가 소비로 대상 최단점 초대형 처형 참격.",
         "fn": lambda a, b: c07_slash(a, b, "cleave", core=SHINE, mid=AMET_W, tail=AMET, outer=AMET_D, x_cross=True, lunge=4), "vfx": v_e},
        {"slug": "16_keyR2_blackmoon_finale", "key": "R", "sub": "R · 무한 그림자 춤", "category": "기원 핵심 (3루트)", "skillId": "job.nightblade.nine.r2",
         "ko": "흑월 종결", "en": "Blackmoon Finale", "fps": 13.0, "hitFrame": 2, "peakFrame": 2, "desc": "박자 전부 소비 GCD 종결 쌍검 난무 (대상 최단점 종결 참격).",
         "fn": lambda a, b: c07_slash(a, b, "cross", core=SHINE, mid=AMET_L, tail=AMET, outer=AMET_D, x_cross=True, lunge=3), "vfx": v_e},
        {"slug": "17_keyR3_detonation_seal", "key": "R", "sub": "R · 인술의 달인", "category": "기원 핵심 (3루트)", "skillId": "job.nightblade.nine.r3",
         "ko": "기폭 봉인", "en": "Detonation Seal", "fps": 12.0, "hitFrame": 2, "peakFrame": 2, "desc": "인장 2 소비. 대상 최단점 지면에 조건 기폭 그림자 봉인 인장 설치.",
         "fn": lambda a, b: c07_throw(a, b, AMET, SHINE), "vfx": v_s},
        {"slug": "18_keyF0_dagger_pouch", "key": "F", "sub": "F 기본 (자원)", "category": "F 전술 선택 (3선택)", "skillId": "job.nightblade.nine.f0",
         "ko": "암기 주머니", "en": "Dagger Pouch", "fps": 12.0, "hitFrame": 2, "peakFrame": 2, "desc": "직접 그림자 인장 보충 (보라 섬광 재정비).",
         "fn": lambda a, b: c07_smoke_cloak(a, b, GOLD_L, AMET, False), "vfx": None},
        {"slug": "19_keyF1_poison_needle", "key": "F", "sub": "F 교체 (표식)", "category": "F 전술 선택 (3선택)", "skillId": "job.nightblade.nine.f1",
         "ko": "유도 독침", "en": "Homing Needle", "fps": 13.0, "hitFrame": 1, "peakFrame": 1, "desc": "적에게 유도 독침을 투척해 전술 지원을 부여합니다.",
         "fn": lambda a, b: c07_throw(a, b, POIS, POIS_L), "vfx": v_p},
        {"slug": "20_keyF2_night_path", "key": "F", "sub": "F 교체 (지원)", "category": "F 전술 선택 (3선택)", "skillId": "job.nightblade.nine.f2",
         "ko": "야행로", "en": "Night Path", "fps": 13.0, "hitFrame": 1, "peakFrame": 1, "desc": "전술 기동 지원 장막 전개.",
         "fn": lambda a, b: c07_smoke_cloak(a, b, CYAN_L, AMET, True), "vfx": None},
        {"slug": "21_keyV_eternal_demise", "key": "V", "sub": "필살기", "category": "필살기", "skillId": "job.nightblade.nine.v",
         "ko": "영겁의 절명", "en": "Eternal Demise", "fps": 12.0, "hitFrame": 3, "peakFrame": 4, "desc": "필살기 게이지 100 소비. 그림자 분신 난무 후 대상 최단점 대절명 폭발.",
         "fn": c07_V_eternal_demise, "vfx": v_v},
    ]
    cfg = {
        "slug": "07_dual_blade", "ko_title": "07 쌍검 암살자 (나이트블레이드)", "role": "근접 딜러",
        "weapon_desc": "Quality-5 본체 + 자수정 나비 쌍검 (단검 끝 밀착 스미어)",
        "sandbox_desc": "암영 검술 3단, 2/3/4/F/R 전체 21스킬 교체, 자수정 비수·독침 투사체 및 기폭 봉인·영겁의 절명을 테스트하세요.",
        "accent_rgb": (198, 138, 255), "preview_tag": "DualBlade", "html_short": "dual-blade",
        "idle_main_off": (10, -4), "idle_off_off": (-9, -3),
        "idle_main_behind_on_front": False, "idle_off_in_front_on_front": False,
    }
    return export_character_package(cfg, assets, skills, vfx_specs)


# ==============================================================================
# DEALER 2: 09_forest_archer (숲의 궁수 · 스피릿 레인저 9키)
# ==============================================================================

LEAF_W = (232, 255, 224, 255)
LEAF_L = (158, 244, 146, 255)
LEAF   = (72, 206, 98, 255)
LEAF_D = (34, 126, 56, 255)
WIND_W = (236, 255, 252, 255)
WIND_L = (144, 238, 224, 255)
WIND   = (66, 198, 186, 255)
WOOD   = (146, 96, 54, 255)
WOOD_L = (196, 142, 86, 255)


def draw_bow_drawn(glow=False, sky=False) -> Image.Image:
    b = new_buf(24, 24)
    c_ar = LEAF_W if glow else GOLD_L
    c_tip = SHINE if glow else LEAF_L
    if not sky:
        # Curved wooden-gold recurve limbs at x=12..17, y=3..20
        for y in range(4, 20):
            curve = int(round(math.sin((y - 3) / 17.0 * math.pi) * 5.0))
            x = 12 + curve
            put(b, x, y, WOOD_L if y < 12 else WOOD)
            put(b, x - 1, y, GOLD_L if y in (4, 5, 18, 19) else (LEAF if y in (7, 16) else WOOD))
        # Drawn bowstring pulled back to x=5, y=12!
        line_px(b, 12, 4, 5, 12, IVORY, 1)
        line_px(b, 5, 12, 12, 19, IVORY, 1)
        # Nocked gleaming arrow x=5..21, y=12
        line_px(b, 5, 12, 20, 12, c_ar, 1)
        put(b, 5, 11, LEAF_L); put(b, 5, 13, LEAF_L)
        put(b, 19, 11, c_tip); put(b, 19, 13, c_tip); put(b, 20, 12, SHINE); put(b, 21, 12, SHINE)
    else:
        # Skyward-tilted recurve bow aiming up-right (~45 deg) for Arrow Rain / Volley!
        for k in range(15):
            x = 6 + k
            y = 18 - k
            bow_off = int(round(math.sin(k / 14.0 * math.pi) * 4.5))
            put(b, x + bow_off, y + bow_off, WOOD_L if k < 8 else GOLD_L)
        line_px(b, 6, 18, 8, 10, IVORY, 1)
        line_px(b, 8, 10, 20, 4, IVORY, 1)
        line_px(b, 8, 10, 21, 3, c_ar, 1)
        put(b, 20, 2, c_tip); put(b, 21, 3, SHINE); put(b, 21, 4, c_tip)
    im = outline_im(b, LEAF if glow else OUT)
    return outline_im(np.asarray(im), OUT) if glow else im


def draw_arrow_sprite(col_hi=SHINE, col_m=LEAF_L, col_e=LEAF) -> Image.Image:
    b = new_buf(22, 9)
    put(b, 2, 3, col_m); put(b, 3, 3, col_e); put(b, 2, 5, col_m); put(b, 3, 5, col_e)
    line_px(b, 3, 4, 17, 4, col_hi, 1)
    put(b, 16, 3, col_m); put(b, 16, 5, col_m)
    put(b, 17, 3, col_hi); put(b, 17, 5, col_hi)
    put(b, 18, 4, SHINE); put(b, 19, 4, SHINE)
    return outline_im(b, LEAF_D)


def load_09_assets() -> dict:
    a = load_char_base("09_forest_archer")
    a["main_glow"] = tint_sprite(a["main_idle"], (170, 255, 170), 0.45)
    a["bow_draw"] = draw_bow_drawn(False, False)
    a["bow_draw_glow"] = draw_bow_drawn(True, False)
    a["bow_sky"] = draw_bow_drawn(True, True)
    a["arrow_emerald"] = draw_arrow_sprite(SHINE, LEAF_L, LEAF)
    a["arrow_gold"] = draw_arrow_sprite(SHINE, GOLD_L, GOLD)
    return a


def _c09(a, is_back, **kw):
    kw.setdefault("cape_col", (124, 188, 114, 255))
    kw.setdefault("cape_acc", GOLD_L)
    kw.setdefault("main_off", (11, -1))
    kw.setdefault("main_front", False)
    return compose_frame(a, is_back, **kw)


def c09_shoot(a, is_back, charged=False, sky=False, col_hi=LEAF_W, col_m=LEAF):
    """Crisp archer draw -> glowing release -> follow-through (6F)."""
    out = []
    # F0: Lean back drawing recurve bowstring!
    fg0 = new_buf()
    if charged:
        draw_sparkle(fg0, 48, 39, r=3, core=SHINE, edge=col_hi)
    out.append(_c09(a, is_back, body_dx=-2, squash_y=1, lean_x=-1,
                    main_key="bow_sky" if sky else ("bow_draw_glow" if charged else "bow_draw"),
                    main_off=(10, -4 if sky else -1), fg_vfx=fg0))
    # F1: Hold peak draw (extra charge ring if charged)
    fg1, bg1 = new_buf(), new_buf()
    if charged or sky:
        draw_ground_ring(bg1, 32, 47, 15, 5, col=col_m, hi=col_hi)
        draw_sparkle(fg1, 48 if not sky else 49, 39 if not sky else 29, r=4, core=SHINE, edge=col_hi)
    out.append(_c09(a, is_back, body_dx=-1, squash_y=1 if not sky else 0, lean_x=0, tint_rgb=col_hi[:3], tint_amt=0.22 if charged else 0.12,
                    main_key="bow_sky" if sky else "bow_draw_glow", main_off=(11, -5 if sky else -1), bg_vfx=bg1, fg_vfx=fg1))
    # F2: RELEASE! Wind-flash bursts directly from arrow tip!
    fg2, bg2 = new_buf(), new_buf()
    draw_dust_puff(bg2, 22, 47, r=2, fade=0.8)
    if sky:
        line_px(fg2, 46, 30, 58, 16, SHINE, 2)
        draw_sparkle(fg2, 54, 20, r=3, core=SHINE, edge=col_hi)
        draw_leaf_petal(fg2, 48, 26, col=col_m, hi=col_hi)
    else:
        draw_beam_ray(fg2, 46, 39, 61, 39, half_w=2 if charged else 1, core=SHINE, mid=col_hi, edge=col_m)
        draw_ground_ring(fg2, 49, 39, 3, 6 if charged else 4, col=col_m, hi=SHINE)
        draw_leaf_petal(fg2, 52, 34, col=col_m, hi=col_hi)
    out.append(_c09(a, is_back, body_dx=1, lean_x=1, cape_flare=2, tint_rgb=col_hi[:3], tint_amt=0.25 if charged else 0.14,
                    main_key="main_glow", main_off=(12, -2 if not sky else -4), bg_vfx=bg2, fg_vfx=fg2))
    # F3: Recoil breeze
    fg3 = new_buf()
    draw_leaf_petal(fg3, 50, 36, col=GOLD, hi=GOLD_W)
    out.append(_c09(a, is_back, body_dx=0, main_key="main_idle", main_off=(11, -1), fg_vfx=fg3))
    out.append(_c09(a, is_back))
    out.append(_c09(a, is_back))
    return out


def c09_wind_step(a, is_back, dome=False):
    """[Q] 바람의 장막 / [Space] 윈드 워커 / [3/4/F] 방어·위장·이정표 (6F)."""
    out = []
    out.append(_c09(a, is_back, body_dx=-2 if not dome else 0, squash_y=1, main_key="main_glow"))
    for fi in range(1, 4):
        bg, fg = new_buf(), new_buf()
        dx = [0, 4, 6, 3][fi] if not dome else 0
        draw_ground_ring(bg, 32, 47, 14 + fi * 2, 5, col=WIND, hi=WIND_W)
        if dome:
            draw_dome_barrier(fg, 32, 37, 15, 14, rim_hi=SHINE, rim=WIND_L, accent=LEAF_L, fill=(116, 232, 186, 46 if fi == 2 else 28))
            draw_leaf_petal(fg, 18, 30, col=LEAF, hi=SHINE); draw_leaf_petal(fg, 46, 30, col=GOLD, hi=GOLD_W)
        else:
            for y in (34, 40, 45):
                line_px(bg, 6, y, 26, y, WIND_W if y == 40 else LEAF_L, 1)
            draw_leaf_petal(bg, 14, 36, col=LEAF, hi=SHINE)
        ghosts = [(-4 + dx // 2, 0, (144, 240, 178), 115), (-10 + dx // 2, 0, (82, 206, 186), 65)] if not dome else None
        out.append(_c09(a, is_back, body_dx=dx, lean_x=2 if not dome else 0, cape_flare=2,
                        walk_pose="walk0" if (not dome and fi == 1) else ("walk2" if not dome and fi == 2 else None),
                        tint_rgb=(176, 255, 224), tint_amt=0.22 if fi == 2 else 0.12,
                        main_key="main_glow", bg_vfx=bg, fg_vfx=fg, ghost_list=ghosts))
    out.append(_c09(a, is_back, body_dx=1 if not dome else 0))
    out.append(_c09(a, is_back))
    return out


def c09_V_four_seasons(a, is_back):
    """[V] 사계의 종언 (8F): 사계 풍압을 활에 응축해 천공으로 발사! (초대형 사계 화살비 VFX 분리)"""
    out = []
    for fi in range(8):
        bg, fg = new_buf(), new_buf()
        if fi == 0:
            out.append(_c09(a, is_back, body_dx=-1, squash_y=1, main_key="bow_sky", main_off=(10, -4)))
        elif fi in (1, 2):
            draw_ground_ring(bg, 32, 47, 16 + fi * 3, 5 + fi, col=LEAF if fi == 1 else GOLD, hi=SHINE, fill_rgba=(132, 242, 166, 52))
            draw_star_burst(fg, 48, 28, r=5 + fi * 2, core=SHINE, mid=GOLD_W, edge=LEAF_L, outer=WIND)
            out.append(_c09(a, is_back, body_dx=-1, body_dy=-1, cape_flare=2, tint_rgb=(210, 255, 200), tint_amt=0.28,
                            main_key="bow_sky", main_off=(10, -5), bg_vfx=bg, fg_vfx=fg))
        elif fi in (3, 4):
            draw_ground_ring(bg, 32, 47, 24, 8, col=GOLD, hi=SHINE, fill_rgba=(158, 244, 146, 62))
            draw_beam_ray(fg, 44, 30, 60, 10, half_w=3 if fi == 3 else 2, core=SHINE, mid=GOLD_L, edge=LEAF_L)
            for lx, ly in [(16, 26), (48, 22), (24, 18)]:
                draw_leaf_petal(fg, lx, ly, col=GOLD if lx == 48 else LEAF, hi=SHINE)
            out.append(_c09(a, is_back, body_dx=1, body_dy=-2, lean_x=1, cape_flare=2, tint_rgb=(230, 255, 196), tint_amt=0.38,
                            main_key="main_glow", main_off=(12, -5), bg_vfx=bg, fg_vfx=fg))
        elif fi == 5:
            draw_ground_ring(bg, 32, 47, 18, 6, col=WIND, hi=LEAF_W)
            out.append(_c09(a, is_back, main_key="main_glow", bg_vfx=bg))
        else:
            out.append(_c09(a, is_back))
    return out


# 09_forest_archer 9 separated target VFX
def v09_01_wind_arrow(a):
    fs = []
    ar = a["arrow_emerald"]
    for fi in range(2):
        c = Image.new("RGBA", (CANVAS, CANVAS), (0, 0, 0, 0))
        b = new_buf(); line_px(b, 8 + fi * 4, 32, 28, 32, WIND_L, 2)
        c.alpha_composite(Image.fromarray(b, "RGBA")); blit_centered(c, ar, 38 + fi * 3, 32)
        fs.append(c)
    for fi, r in enumerate([13, 18, 11]):
        b = new_buf()
        draw_ground_ring(b, 32, 32, 6, r, col=LEAF, hi=SHINE)
        if fi == 0:
            draw_star_burst(b, 32, 32, r=11, core=SHINE, mid=LEAF_W, edge=LEAF_L, outer=WIND)
        else:
            for sx, sy in [(20, 24), (44, 24), (20, 40), (44, 40)]:
                draw_leaf_petal(b, sx, sy, col=LEAF, hi=SHINE)
        fs.append(Image.fromarray(b, "RGBA"))
    return fs


def v09_02_hawkeye_pierce(a):
    fs = []
    ar = a["arrow_gold"]
    for fi in range(2):
        c = Image.new("RGBA", (CANVAS, CANVAS), (0, 0, 0, 0))
        b = new_buf(); draw_beam_ray(b, 6 + fi * 3, 32, 52 + fi * 3, 32, half_w=2, core=SHINE, mid=GOLD_L, edge=LEAF)
        c.alpha_composite(Image.fromarray(b, "RGBA")); blit_centered(c, ar, 42 + fi * 2, 32)
        fs.append(c)
    for fi, r in enumerate([16, 22, 13]):
        b = new_buf()
        draw_beam_ray(b, 8, 32, 56, 32, half_w=2 if fi == 0 else 1, core=SHINE, mid=GOLD_W, edge=LEAF_L)
        draw_ground_ring(b, 32, 32, 7, r, col=GOLD, hi=SHINE)
        fs.append(Image.fromarray(b, "RGBA"))
    return fs


def v09_03_split_fan(_):
    fs = []
    for fi in range(5):
        b = new_buf()
        r = [10, 18, 23, 17, 11][fi]
        draw_ground_ring(b, 32, 46, r, max(4, r // 3), col=LEAF, hi=GOLD_L)
        if fi <= 2:
            for oy in (-10, 0, 10):
                line_px(b, 14, 34 + oy // 2, 50, 34 + oy, SHINE if oy == 0 else LEAF_L, 2 if oy == 0 else 1)
                draw_sparkle(b, 46, 34 + oy, r=3 if fi == 1 else 2, core=SHINE, edge=GOLD_L)
        else:
            for sx, sy in [(20, 26), (44, 26), (32, 40)]:
                draw_leaf_petal(b, sx, sy, col=LEAF, hi=SHINE)
        fs.append(Image.fromarray(b, "RGBA"))
    return fs


def v09_04_wind_knot(_):
    fs = []
    for fi in range(5):
        b = new_buf()
        r = [10, 16, 19, 16, 11][fi]
        draw_ground_ring(b, 32, 46, r, max(4, r // 3), col=WIND, hi=SHINE)
        draw_vortex_swirl(b, 32, 36, r=r, phase=fi * 0.9, c_core=SHINE, c_mid=WIND_L, c_edge=LEAF)
        fs.append(Image.fromarray(b, "RGBA"))
    return fs


def v09_05_homing_spirit(a):
    fs = []
    ar = a["arrow_emerald"]
    for fi in range(2):
        c = Image.new("RGBA", (CANVAS, CANVAS), (0, 0, 0, 0))
        blit_centered(c, ar, 34 + fi * 3, 24)
        blit_centered(c, ar, 40 + fi * 3, 32)
        blit_centered(c, ar, 34 + fi * 3, 40)
        fs.append(c)
    for fi, r in enumerate([15, 20, 12]):
        b = new_buf()
        for cx, cy in [(26, 26), (38, 32), (28, 40)]:
            draw_star_burst(b, cx, cy, r=max(4, r // 2 - fi), core=SHINE, mid=LEAF_W, edge=WIND_L, outer=LEAF)
        fs.append(Image.fromarray(b, "RGBA"))
    return fs


def v09_06_root_stake(_):
    fs = []
    for fi in range(5):
        b = new_buf()
        r = [10, 17, 21, 16, 11][fi]
        draw_ground_ring(b, 32, 46, r, max(4, r // 3), col=LEAF_D, hi=GOLD_L)
        h = [10, 20, 22, 16, 10][fi]
        line_px(b, 32, 46, 32, 46 - h, GOLD_L if fi <= 2 else LEAF, 3 if fi <= 2 else 2)
        line_px(b, 24, 46, 20, 46 - h + 6, LEAF_D, 2)
        line_px(b, 40, 46, 44, 46 - h + 6, LEAF_D, 2)
        draw_sparkle(b, 32, 46 - h, r=3 if fi <= 2 else 1, core=SHINE, edge=GOLD_L)
        fs.append(Image.fromarray(b, "RGBA"))
    return fs


def v09_07_twin_star_arrow(_):
    fs = []
    for fi in range(6):
        b = new_buf()
        r = [12, 20, 24, 19, 14, 9][fi]
        draw_ground_ring(b, 32, 46, r, max(4, r // 3), col=GOLD, hi=SHINE)
        if fi <= 3:
            draw_star_burst(b, 26, 32, r=max(6, r // 2), core=SHINE, mid=GOLD_W, edge=LEAF_L, outer=LEAF)
            draw_star_burst(b, 38, 32, r=max(6, r // 2), core=SHINE, mid=WIND_W, edge=WIND_L, outer=GOLD)
        else:
            for sx, sy in [(20, 24), (44, 24), (24, 42), (40, 42)]:
                draw_sparkle(b, sx, sy, r=2 if fi == 4 else 1, core=GOLD_W, edge=LEAF_L)
        fs.append(Image.fromarray(b, "RGBA"))
    return fs


def v09_08_season_field(_):
    """Persistent Four-Seasons Arrow/Wind Field (7F, loops 3..6)."""
    fs = []
    cols = [(255, 174, 206, 255), LEAF_L, GOLD_L, WIND_L]
    for fi in range(7):
        b = new_buf()
        r = 12 if fi == 0 else (20 if fi == 1 else 23 + (fi % 2))
        c = cols[fi % 4]
        draw_ground_ring(b, 32, 46, r, max(5, r // 3), col=LEAF, hi=c, fill_rgba=(116, 224, 152, 44), cross=True)
        for idx in range(4):
            a = math.radians(idx * 90 + fi * 24)
            draw_leaf_petal(b, int(32 + 13 * math.cos(a)), int(44 + 5 * math.sin(a) - (fi % 3) * 2), col=cols[idx], hi=SHINE)
        fs.append(Image.fromarray(b, "RGBA"))
    return fs


def v09_09_four_seasons_end(_):
    """Ultimate Four-Seasons Arrow Storm & Wind Cataclysm Pillar (7F)."""
    fs = []
    for fi in range(7):
        b = new_buf()
        inten = [0.85, 1.0, 1.0, 0.92, 0.72, 0.48, 0.32][fi]
        draw_ground_ring(b, 32, 47, 18 + min(fi, 3) * 4, 6 + min(fi, 3), col=LEAF, hi=GOLD_W, fill_rgba=(132, 236, 162, int(66 * inten)))
        draw_sky_pillar(b, 32, 47, half_w=[5, 12, 16, 12, 7, 4, 2][fi], intensity=inten,
                        c0=(252, 255, 245), c1=(186, 255, 198), c2=(102, 224, 146), c3=(248, 196, 68))
        # Descending diagonal rain of seasonal arrows!
        if fi <= 4:
            for ox in (-16, -6, 6, 16):
                y0 = max(2, 6 + (fi * 6 + abs(ox)) % 22)
                line_px(b, 32 + ox - 4, y0, 32 + ox, y0 + 10, SHINE if abs(ox) < 10 else GOLD_L, 2 if abs(ox) < 10 else 1)
        fs.append(Image.fromarray(b, "RGBA"))
    return fs


def build_09_forest_archer():
    assets = load_09_assets()
    vfx_specs = [
        {"slug": "vfx_01_wind_arrow", "ko": "바람 화살 투사체", "en": "Wind Arrow Flight", "skills": "1-1 바람 화살 · 1-2 이중 시위",
         "fps": 14.0, "pivot": [32, 32], "layer": "over", "anchor": "projectile_to_target", "persist": False,
         "desc": "장궁에서 발사되어 대상 최단점에 적중하는 에메랄드 바람 화살", "fn": v09_01_wind_arrow},
        {"slug": "vfx_02_hawkeye_pierce", "ko": "매의 눈 직선 관통", "en": "Hawkeye Pierce Beam", "skills": "1-3 매의 눈 · 2 관통시",
         "fps": 14.0, "pivot": [32, 32], "layer": "over", "anchor": "projectile_to_target", "persist": False,
         "desc": "폭 1.2m 직선 관통 황금 화살 광선 (투사체→최단점 관통)", "fn": v09_02_hawkeye_pierce},
        {"slug": "vfx_03_split_fan", "ko": "갈래시 3갈래 확산", "en": "Split Arrow Fan", "skills": "2 갈래시 · R2 질풍노도",
         "fps": 13.0, "pivot": [32, 46], "layer": "over", "anchor": "target_hitbox_closest", "persist": False,
         "desc": "반경 3m 범위로 퍼지는 다중 갈래 화살 충격파", "fn": v09_03_split_fan},
        {"slug": "vfx_04_wind_knot", "ko": "바람매듭 소용돌이", "en": "Wind Knot Vortex", "skills": "2 바람매듭시 · 4 돌풍 파쇄시",
         "fps": 12.0, "pivot": [32, 46], "layer": "over", "anchor": "target_hitbox_closest", "persist": False,
         "desc": "대상 최단점을 감싸는 청록 돌풍 소용돌이 타격", "fn": v09_04_wind_knot},
        {"slug": "vfx_05_homing_spirit", "ko": "유도 정령시 3연발", "en": "Homing Spirit Arrows", "skills": "3 유도 정령시 · 3 귀환시",
         "fps": 14.0, "pivot": [32, 32], "layer": "over", "anchor": "projectile_to_target", "persist": False,
         "desc": "3발의 정령 화살이 일제히 대상 최단점을 추적 타격", "fn": v09_05_homing_spirit},
        {"slug": "vfx_06_root_stake", "ko": "뿌리 쐐기 말뚝", "en": "Root Stake Arrow", "skills": "3 쐐기시 · 4 뿌리 쐐기시",
         "fps": 12.0, "pivot": [32, 46], "layer": "over", "anchor": "target_hitbox_closest", "persist": False,
         "desc": "대상 최단점 지면에 깊게 박히는 고무력화 황금·뿌리 쐐기", "fn": v09_06_root_stake},
        {"slug": "vfx_07_twin_star_arrow", "ko": "쌍성 합류 관통", "en": "Twin-Star Confluence", "skills": "R1 쌍성 관통시",
         "fps": 12.0, "pivot": [32, 46], "layer": "over", "anchor": "target_hitbox_closest", "persist": False,
         "desc": "풍압 40 + 합류 소비. 쌍성 화살이 최단점에서 동시 작렬", "fn": v09_07_twin_star_arrow},
        {"slug": "vfx_08_season_field", "ko": "사계 꽃바람 영역", "en": "Four Seasons Field", "skills": "R3 계절의 발도 · F 순풍 이정표",
         "fps": 10.0, "pivot": [32, 46], "layer": "ground", "anchor": "target_hitbox_closest", "persist": True,
         "desc": "봄·여름·가을·겨울 잎사귀가 순환하는 사계 영역 장판 (유지)", "fn": v09_08_season_field},
        {"slug": "vfx_09_four_seasons_end", "ko": "사계의 종언 화살폭풍", "en": "Four Seasons Arrowstorm", "skills": "V 사계의 종언",
         "fps": 11.0, "pivot": [32, 47], "layer": "over", "anchor": "target_hitbox_closest", "persist": False,
         "desc": "필살기 사계의 종언. 대상 최단점에 쏟아지는 사계 관통 화살비와 폭풍 기둥", "fn": v09_09_four_seasons_end},
    ]
    v_w = {"slug": "vfx_01_wind_arrow", "anchor": "projectile_to_target", "triggerFrame": 2, "layer": "over"}
    v_h = {"slug": "vfx_02_hawkeye_pierce", "anchor": "projectile_to_target", "triggerFrame": 2, "layer": "over"}
    v_sp = {"slug": "vfx_03_split_fan", "anchor": "target_hitbox_closest", "triggerFrame": 2, "layer": "over"}
    v_kn = {"slug": "vfx_04_wind_knot", "anchor": "target_hitbox_closest", "triggerFrame": 2, "layer": "over"}
    v_ho = {"slug": "vfx_05_homing_spirit", "anchor": "projectile_to_target", "triggerFrame": 2, "layer": "over"}
    v_st = {"slug": "vfx_06_root_stake", "anchor": "target_hitbox_closest", "triggerFrame": 2, "layer": "over"}
    v_tw = {"slug": "vfx_07_twin_star_arrow", "anchor": "target_hitbox_closest", "triggerFrame": 2, "layer": "over"}
    v_se = {"slug": "vfx_08_season_field", "anchor": "target_hitbox_closest", "triggerFrame": 2, "layer": "ground"}
    v_v = {"slug": "vfx_09_four_seasons_end", "anchor": "target_hitbox_closest", "triggerFrame": 3, "layer": "over"}

    skills = [
        {"slug": "01_key1_1_wind_arrow", "key": "1", "sub": "1-1 콤보", "category": "1번 콤보 (바람 궁술)", "skillId": "job.spirit-ranger.nine.g1#1",
         "ko": "바람 화살", "en": "Wind Arrow", "fps": 13.0, "hitFrame": 2, "peakFrame": 2, "desc": "바람 궁술 1타. 장궁을 당겨 산뜻한 에메랄드 바람 화살을 발사합니다.",
         "fn": lambda a, b: c09_shoot(a, b, False, False, LEAF_W, LEAF), "vfx": v_w},
        {"slug": "02_key1_2_double_string", "key": "1", "sub": "1-2 콤보", "category": "1번 콤보 (바람 궁술)", "skillId": "job.spirit-ranger.nine.g1#2",
         "ko": "이중 시위", "en": "Double Bowstring", "fps": 13.0, "hitFrame": 2, "peakFrame": 2, "desc": "바람 궁술 2타. 이중 시위를 당겨 연속 바람 화살을 쏩니다.",
         "fn": lambda a, b: c09_shoot(a, b, True, False, WIND_W, WIND), "vfx": v_w},
        {"slug": "03_key1_3_hawkeye_pierce", "key": "1", "sub": "1-3 완주", "category": "1번 콤보 (바람 궁술)", "skillId": "job.spirit-ranger.nine.g1#3",
         "ko": "매의 눈 관통", "en": "Hawkeye Pierce", "fps": 12.0, "hitFrame": 2, "peakFrame": 2, "desc": "바람 궁술 3타. 풍압 수급 + 황금 직선 관통 화살 발사.",
         "fn": lambda a, b: c09_shoot(a, b, True, False, GOLD_W, GOLD), "vfx": v_h},
        {"slug": "04_key2_pierce_arrow", "key": "2", "sub": "2 기본 (직선관통)", "category": "2번 교체 콤보 (3선택)", "skillId": "job.spirit-ranger.nine.g20",
         "ko": "관통시", "en": "Piercing Arrow", "fps": 12.0, "hitFrame": 2, "peakFrame": 2, "desc": "발사 위치 기준 폭 1.2m 직선 관통 사격 콤보.",
         "fn": lambda a, b: c09_shoot(a, b, True, False, GOLD_W, GOLD), "vfx": v_h},
        {"slug": "05_key2_split_arrow", "key": "2", "sub": "2 교체 (무력화/범위)", "category": "2번 교체 콤보 (3선택)", "skillId": "job.spirit-ranger.nine.g21",
         "ko": "갈래시", "en": "Split Arrow", "fps": 12.0, "hitFrame": 2, "peakFrame": 2, "desc": "반경 3m 범위 확산 & 무력화 강화 3갈래 화살.",
         "fn": lambda a, b: c09_shoot(a, b, True, True, LEAF_W, LEAF), "vfx": v_sp},
        {"slug": "06_key2_wind_knot", "key": "2", "sub": "2 교체 선택", "category": "2번 교체 콤보 (3선택)", "skillId": "job.spirit-ranger.nine.g22",
         "ko": "바람매듭시", "en": "Wind-Knot Arrow", "fps": 12.0, "hitFrame": 2, "peakFrame": 2, "desc": "대상 최단점에 돌풍 소용돌이를 묶는 바람매듭 사격.",
         "fn": lambda a, b: c09_shoot(a, b, True, False, WIND_W, WIND), "vfx": v_kn},
        {"slug": "07_key3_homing_spirit", "key": "3", "sub": "3 기본 보조", "category": "3번 보조 기술 (3선택)", "skillId": "job.spirit-ranger.nine.a0",
         "ko": "유도 정령시", "en": "Homing Spirit Arrow", "fps": 13.0, "hitFrame": 2, "peakFrame": 2, "desc": "대상을 추적하는 정령 화살 다발 발사.",
         "fn": lambda a, b: c09_shoot(a, b, False, True, LEAF_W, LEAF), "vfx": v_ho},
        {"slug": "08_key3_stake_arrow", "key": "3", "sub": "3 교체 보조", "category": "3번 보조 기술 (3선택)", "skillId": "job.spirit-ranger.nine.a1",
         "ko": "쐐기시", "en": "Stake Arrow", "fps": 12.0, "hitFrame": 2, "peakFrame": 2, "desc": "대상 최단점 지면에 쐐기 화살을 박아 지속 타격.",
         "fn": lambda a, b: c09_shoot(a, b, True, False, GOLD_W, LEAF_D), "vfx": v_st},
        {"slug": "09_key3_return_arrow", "key": "3", "sub": "3 교체 보조", "category": "3번 보조 기술 (3선택)", "skillId": "job.spirit-ranger.nine.a2",
         "ko": "귀환시", "en": "Returning Arrow", "fps": 13.0, "hitFrame": 2, "peakFrame": 2, "desc": "부메랑처럼 되돌아오며 베는 정령 귀환 화살.",
         "fn": lambda a, b: c09_shoot(a, b, False, False, WIND_W, WIND), "vfx": v_ho},
        {"slug": "10_key4_gust_counter", "key": "4", "sub": "4 카운터", "category": "4번 역할 선택 (3선택)", "skillId": "job.spirit-ranger.nine.c0",
         "ko": "돌풍 파쇄시", "en": "Gust Counter Arrow", "fps": 14.0, "hitFrame": 2, "peakFrame": 2, "desc": "신호 중 정면 적중 원거리 돌풍 카운터 (15m).",
         "fn": lambda a, b: c09_shoot(a, b, True, False, WIND_W, WIND), "vfx": v_kn},
        {"slug": "11_key4_root_stake", "key": "4", "sub": "4 교체 (무력화)", "category": "4번 역할 선택 (3선택)", "skillId": "job.spirit-ranger.nine.c1",
         "ko": "뿌리 쐐기시", "en": "Root Stake Counter", "fps": 12.0, "hitFrame": 2, "peakFrame": 2, "desc": "강력한 무력화 뿌리 쐐기 사격 (카운터 대체 아님).",
         "fn": lambda a, b: c09_shoot(a, b, True, False, GOLD_W, LEAF_D), "vfx": v_st},
        {"slug": "12_key4_guardian_feather", "key": "4", "sub": "4 교체 (보호)", "category": "4번 역할 선택 (3선택)", "skillId": "job.spirit-ranger.nine.c2",
         "ko": "수호 깃털", "en": "Guardian Feather", "fps": 11.0, "hitFrame": 2, "peakFrame": 2, "desc": "자신·지정 동료에게 수호 깃털 장막을 펼칩니다.",
         "fn": lambda a, b: c09_wind_step(a, b, dome=True), "vfx": None},
        {"slug": "13_keyQ_wind_veil", "key": "Q", "sub": "개인 방어", "category": "방어 · 이동", "skillId": "job.spirit-ranger.nine.q",
         "ko": "바람의 장막", "en": "Wind Veil", "fps": 11.0, "hitFrame": 2, "peakFrame": 2, "desc": "개인 피해 감소 바람 장막 (시전 중 발동 가능).",
         "fn": lambda a, b: c09_wind_step(a, b, dome=True), "vfx": None},
        {"slug": "14_keySpace_wind_walker", "key": "Space", "sub": "이동기", "category": "방어 · 이동", "skillId": "job.spirit-ranger.nine.m",
         "ko": "윈드 워커", "en": "Wind Walker", "fps": 14.0, "hitFrame": 1, "peakFrame": 1, "desc": "신록 바람 잔상을 남기며 입력 방향으로 지상 이동합니다.",
         "fn": lambda a, b: c09_wind_step(a, b, dome=False), "vfx": None},
        {"slug": "15_keyR1_twin_star", "key": "R", "sub": "R · 천궁의 명사수", "category": "기원 핵심 (3루트)", "skillId": "job.spirit-ranger.nine.r1",
         "ko": "쌍성 관통시", "en": "Twin-Star Pierce", "fps": 12.0, "hitFrame": 2, "peakFrame": 2, "desc": "풍압 40 + 합류 소비. 쌍성 화살이 최단점에서 동시 작렬.",
         "fn": lambda a, b: c09_shoot(a, b, True, False, GOLD_W, GOLD), "vfx": v_tw},
        {"slug": "16_keyR2_gale_storm", "key": "R", "sub": "R · 질풍의 연사수", "category": "기원 핵심 (3루트)", "skillId": "job.spirit-ranger.nine.r2",
         "ko": "질풍노도", "en": "Gale Barrage", "fps": 14.0, "hitFrame": 2, "peakFrame": 2, "desc": "풍압 50 소비. 고속 연사 묶음과 후속 2회 강화 연사.",
         "fn": lambda a, b: c09_shoot(a, b, True, True, WIND_W, LEAF), "vfx": v_sp},
        {"slug": "17_keyR3_season_draw", "key": "R", "sub": "R · 사계의 마궁사", "category": "기원 핵심 (3루트)", "skillId": "job.spirit-ranger.nine.r3",
         "ko": "계절의 발도", "en": "Season Draw", "fps": 12.0, "hitFrame": 2, "peakFrame": 2, "desc": "봄→여름→가을→겨울 순환 발도 (대상 최단점 사계 꽃바람 영역 설치).",
         "fn": lambda a, b: c09_shoot(a, b, True, True, GOLD_W, LEAF), "vfx": v_se},
        {"slug": "18_keyF0_feather_charge", "key": "F", "sub": "F 기본 (자원)", "category": "F 전술 선택 (3선택)", "skillId": "job.spirit-ranger.nine.f0",
         "ko": "깃털 축전", "en": "Feather Charge", "fps": 11.0, "hitFrame": 2, "peakFrame": 2, "desc": "직접 풍압 보충 (바람 깃털 충전).",
         "fn": lambda a, b: c09_wind_step(a, b, dome=True), "vfx": None},
        {"slug": "19_keyF1_tailwind_beacon", "key": "F", "sub": "F 교체 (지원)", "category": "F 전술 선택 (3선택)", "skillId": "job.spirit-ranger.nine.f1",
         "ko": "순풍의 이정표", "en": "Tailwind Beacon", "fps": 11.0, "hitFrame": 2, "peakFrame": 2, "desc": "동료 기동·전술 지원을 여는 사계 순풍 이정표 설치.",
         "fn": lambda a, b: c09_shoot(a, b, False, True, WIND_W, WIND), "vfx": v_se},
        {"slug": "20_keyF2_forest_camo", "key": "F", "sub": "F 교체 (보호)", "category": "F 전술 선택 (3선택)", "skillId": "job.spirit-ranger.nine.f2",
         "ko": "숲의 위장막", "en": "Forest Camouflage", "fps": 11.0, "hitFrame": 2, "peakFrame": 2, "desc": "아군 보호용 숲의 위장 장막 전개.",
         "fn": lambda a, b: c09_wind_step(a, b, dome=True), "vfx": None},
        {"slug": "21_keyV_four_seasons_end", "key": "V", "sub": "필살기", "category": "필살기", "skillId": "job.spirit-ranger.nine.v",
         "ko": "사계의 종언", "en": "End of Four Seasons", "fps": 11.0, "hitFrame": 3, "peakFrame": 3, "desc": "필살기 게이지 100 소비. 대상 최단점에 쏟아지는 사계 관통 화살 폭풍.",
         "fn": c09_V_four_seasons, "vfx": v_v},
    ]
    cfg = {
        "slug": "09_forest_archer", "ko_title": "09 숲의 궁수 (스피릿 레인저)", "role": "원거리 딜러",
        "weapon_desc": "Quality-5 본체 + 황금 잎 장궁 & 사계 바람 화살",
        "sandbox_desc": "바람 궁술 3단, 관통시/갈래시/바람매듭시, 4·F 전술 선택 및 사계 발도·사계의 종언 화살비를 확인하세요.",
        "accent_rgb": (136, 236, 148), "preview_tag": "ForestArcher", "html_short": "forest-archer",
        "idle_main_off": (11, -1), "idle_off_off": None,
        "idle_main_behind_on_front": False, "idle_off_in_front_on_front": False,
    }
    return export_character_package(cfg, assets, skills, vfx_specs)


if __name__ == "__main__":
    build_07_dual_blade()
    build_09_forest_archer()
