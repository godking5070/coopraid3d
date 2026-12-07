"""
Build complete 9-Key Skill Animations (21 each — full 2/3/4/F/R Caster loadouts!) +
Separated Target-Hitbox-Closest VFX (9 each) for the 2 Casters in Playable12-Sephiria-Tiny:
  - 11_nebula_mage (성운술사 · 아스트로맨서 9키)
  - 12_causality_mage (인과술사 · 미러 팬텀 9키)
"""
from __future__ import annotations

import math
import numpy as np
from PIL import Image
from sephiria_skill_engine import (
    CANVAS, SHINE, IVORY, GOLD_W, GOLD_L, GOLD, GOLD_S, OUT,
    new_buf, put, rect, line_px, outline_im, blit_centered, tint_sprite,
    load_char_base, compose_frame, export_character_package,
    get_weapon_world_geom, draw_weapon_smear, draw_sparkle, draw_ground_ring,
    draw_dome_barrier, draw_star_burst, draw_sky_pillar, draw_dust_puff,
    draw_slash_x, draw_clock_gear, draw_beam_ray, draw_vortex_swirl,
    draw_prism_diamond,
)

# ==============================================================================
# CASTER 1: 11_nebula_mage (성운술사 · 아스트로맨서 9키)
# ==============================================================================

STAR_W = (255, 252, 224, 255)
STAR_L = (255, 228, 134, 255)
STAR_G = (242, 184, 68, 255)
NEB_L  = (186, 152, 255, 255)
NEB    = (114, 76, 224, 255)
NEB_D  = (48, 28, 114, 255)
PULS_L = (162, 236, 255, 255)
PULS   = (76, 168, 248, 255)


def load_11_assets() -> dict:
    a = load_char_base("11_nebula_mage")
    a["main_star"] = tint_sprite(a["main_idle"], (255, 244, 170), 0.50)
    a["main_neb"]  = tint_sprite(a["main_idle"], (180, 140, 255), 0.55)
    a["main_puls"] = tint_sprite(a["main_idle"], (156, 236, 255), 0.55)
    return a


def _c11(a, is_back, **kw):
    kw.setdefault("cape_col", (68, 56, 114, 255))
    kw.setdefault("cape_acc", STAR_L)
    kw.setdefault("main_off", (12, -4))
    kw.setdefault("main_front", False)
    return compose_frame(a, is_back, **kw)


def c11_cast(a, is_back, main_k="main_star", col_m=NEB, col_hi=STAR_L, rise=True, dome=False, dash=False):
    out = []
    out.append(_c11(a, is_back, body_dx=-1 if dash else 0, body_dy=1, squash_y=1, main_key=main_k, main_off=(11, -5)))
    for fi in range(1, 4):
        bg, fg = new_buf(), new_buf()
        peak = (fi == 2)
        dx = [0, 4, 6, 3][fi] if dash else (1 if peak else 0)
        dy = -2 if (rise and peak) else (-1 if rise and fi == 1 else 0)
        draw_ground_ring(bg, 32, 47, 15 + fi * 2, 5, col=col_m, hi=col_hi, fill_rgba=(col_m[0], col_m[1], col_m[2], 46 if peak else 26))
        if dome:
            draw_dome_barrier(fg, 32, 37, 15, 14, rim_hi=SHINE, rim=col_hi, accent=col_m, fill=(col_m[0], col_m[1], col_m[2], 48 if peak else 28))
        elif dash:
            draw_star_burst(bg, 14, 38, r=5, core=SHINE, mid=STAR_L, edge=NEB_L, outer=NEB)
            for y in (34, 40, 44):
                line_px(bg, 6, y, 26, y, STAR_L if y == 40 else NEB_L, 1)
        elif peak:
            draw_star_burst(fg, 47, 34 if not rise else 28, r=7, core=SHINE, mid=STAR_W, edge=col_hi, outer=col_m)
            draw_sparkle(fg, 20, 26, r=2, core=SHINE, edge=STAR_L)
            draw_sparkle(fg, 32, 16, r=3, core=SHINE, edge=col_hi)
        ghosts = [(-4 + dx // 2, 0, (148, 114, 255), 115), (-10 + dx // 2, 0, (255, 224, 128), 68)] if dash else None
        out.append(_c11(a, is_back, body_dx=dx, body_dy=dy, lean_x=2 if dash else (1 if peak else 0), cape_flare=2 if (peak or dash) else 1,
                        walk_pose="walk0" if (dash and fi == 1) else ("walk2" if dash and fi == 2 else None),
                        tint_rgb=col_hi[:3], tint_amt=0.28 if peak else 0.14,
                        main_key=main_k, main_off=(13, -9 if (rise and peak) else -5),
                        bg_vfx=bg, fg_vfx=fg, ghost_list=ghosts))
    out.append(_c11(a, is_back, body_dx=1 if dash else 0))
    out.append(_c11(a, is_back))
    return out


def c11_V_constellation(a, is_back):
    """[V] 성좌의 종언 (8F): 성운 혼천의를 머리 위로 띄워 행성 충돌 소환!"""
    out = []
    for fi in range(8):
        bg, fg = new_buf(), new_buf()
        if fi == 0:
            out.append(_c11(a, is_back, body_dy=1, squash_y=1, main_key="main_star", main_off=(11, -6)))
        elif fi in (1, 2, 3, 4):
            peak = fi in (3, 4)
            draw_ground_ring(bg, 32, 47, 23 if peak else 17, 7 if peak else 5, col=NEB, hi=STAR_W, fill_rgba=(114, 76, 224, 66 if peak else 40), cross=peak)
            draw_vortex_swirl(bg, 32, 22, r=12 if peak else 8, phase=fi * 0.8, c_core=SHINE, c_mid=STAR_L, c_edge=NEB)
            for sx, sy in [(14, 20), (50, 20), (16, 38), (48, 38)]:
                draw_sparkle(fg, sx, sy, r=3 if peak else 2, core=SHINE, edge=STAR_L if sx < 32 else NEB_L)
            out.append(_c11(a, is_back, body_dy=-2 if peak else -1, cape_flare=2, tint_rgb=(220, 200, 255), tint_amt=0.36 if peak else 0.22,
                            main_key="main_star" if peak else "main_neb", main_off=(13, -12 if peak else -8), bg_vfx=bg, fg_vfx=fg))
        elif fi == 5:
            draw_ground_ring(bg, 32, 47, 17, 5, col=NEB_L, hi=STAR_L)
            out.append(_c11(a, is_back, main_key="main_star", bg_vfx=bg))
        else:
            out.append(_c11(a, is_back))
    return out


# 11_nebula_mage 9 separated target VFX
def v11_01_stardust_orb(_):
    fs = []
    for fi in range(2):
        b = new_buf()
        line_px(b, 8 + fi * 4, 32, 32, 32, NEB_L, 2)
        draw_star_burst(b, 38 + fi * 4, 32, r=7, spikes=4, core=SHINE, mid=STAR_W, edge=STAR_L, outer=NEB)
        fs.append(Image.fromarray(b, "RGBA"))
    for fi, r in enumerate([13, 18, 11]):
        b = new_buf()
        draw_star_burst(b, 32, 32, r=r - 2 if fi < 2 else 6, spikes=4, core=SHINE if fi == 0 else STAR_L, mid=STAR_L, edge=NEB_L, outer=NEB)
        for sx, sy in [(18, 22), (46, 22), (18, 42), (46, 42)]:
            draw_sparkle(b, sx, sy, r=2 if fi == 1 else 1, core=SHINE, edge=STAR_L)
        fs.append(Image.fromarray(b, "RGBA"))
    return fs


def v11_02_pulsar_burst(_):
    fs = []
    for fi, r in enumerate([9, 17, 22, 16, 10]):
        b = new_buf()
        draw_ground_ring(b, 32, 46, r, max(4, r // 3), col=PULS, hi=SHINE)
        draw_star_burst(b, 32, 34, r=max(6, r - 3), spikes=4, core=SHINE, mid=PULS_L, edge=STAR_L, outer=NEB)
        fs.append(Image.fromarray(b, "RGBA"))
    return fs


def v11_03_stellar_pierce(_):
    fs = []
    for fi in range(2):
        b = new_buf()
        draw_beam_ray(b, 6 + fi * 3, 32, 54 + fi * 3, 32, half_w=3, core=SHINE, mid=STAR_L, edge=NEB)
        draw_sparkle(b, 48 + fi * 2, 32, r=4, core=SHINE, edge=STAR_W)
        fs.append(Image.fromarray(b, "RGBA"))
    for fi, r in enumerate([16, 22, 13]):
        b = new_buf()
        draw_beam_ray(b, 8, 32, 56, 32, half_w=2 if fi == 0 else 1, core=SHINE, mid=STAR_W, edge=NEB_L)
        draw_ground_ring(b, 32, 32, 7, r, col=STAR_G, hi=SHINE)
        fs.append(Image.fromarray(b, "RGBA"))
    return fs


def v11_04_gravity_wave(_):
    fs = []
    for fi in range(5):
        b = new_buf()
        r = [18, 12, 21, 25, 16][fi]
        draw_ground_ring(b, 32, 45, r, max(4, r // 3), col=NEB, hi=NEB_L if fi != 2 else SHINE, fill_rgba=(48, 28, 114, 68 if fi <= 2 else 30))
        draw_vortex_swirl(b, 32, 38, r=max(7, r - 3), phase=fi * 1.0, c_core=SHINE if fi <= 2 else NEB_L, c_mid=NEB_L, c_edge=NEB_D)
        fs.append(Image.fromarray(b, "RGBA"))
    return fs


def v11_05_nebula_collapse(_):
    fs = []
    for fi in range(6):
        b = new_buf()
        r = [14, 21, 24, 18, 13, 8][fi]
        draw_ground_ring(b, 32, 46, r, max(4, r // 3), col=NEB, hi=STAR_L, fill_rgba=(76, 42, 168, 62 if fi <= 2 else 24))
        draw_vortex_swirl(b, 32, 34, r=max(6, r - 4), phase=-fi * 0.9, c_core=SHINE, c_mid=STAR_L, c_edge=NEB)
        if fi in (1, 2):
            draw_star_burst(b, 32, 34, r=13, spikes=6, core=SHINE, mid=STAR_W, edge=NEB_L, outer=NEB_D)
        fs.append(Image.fromarray(b, "RGBA"))
    return fs


def v11_06_starlight_ward(_):
    fs = []
    for fi in range(5):
        b = new_buf()
        r = [10, 16, 19, 17, 14][fi]
        draw_ground_ring(b, 32, 46, r, max(4, r // 3), col=STAR_G, hi=SHINE)
        draw_dome_barrier(b, 32, 34, r, r - 1, rim_hi=SHINE, rim=STAR_L, accent=NEB_L, fill=(114, 76, 224, 48 if fi == 2 else 28))
        draw_sparkle(b, 32, 22, r=2, core=SHINE, edge=STAR_L)
        fs.append(Image.fromarray(b, "RGBA"))
    return fs


def v11_07_doom_meteor(_):
    """Descending Doomsday Meteor + huge cosmic crater impact (6F)."""
    fs = []
    # F0-F1: Meteor plummeting diagonally from top-right to target hitbox!
    for fi in range(2):
        b = new_buf()
        mx, my = (44, 14) if fi == 0 else (36, 28)
        draw_ground_ring(b, 32, 46, 14 + fi * 4, 5 + fi, col=NEB, hi=STAR_L)
        line_px(b, mx + 12, max(1, my - 12), mx, my, STAR_L, 3)
        draw_star_burst(b, mx, my, r=9 + fi * 2, spikes=4, core=SHINE, mid=STAR_W, edge=STAR_G, outer=NEB)
        fs.append(Image.fromarray(b, "RGBA"))
    # F2-F5: Impact explosion!
    for fi, r in enumerate([23, 27, 20, 12]):
        b = new_buf()
        draw_ground_ring(b, 32, 46, r, max(5, r // 3), col=STAR_G, hi=SHINE if fi <= 1 else NEB_L, fill_rgba=(114, 76, 224, 66 if fi == 0 else 28))
        if fi <= 2:
            draw_star_burst(b, 32, 36, r=max(8, r - 5), spikes=6, core=SHINE, mid=STAR_W, edge=STAR_G, outer=NEB)
        else:
            for sx, sy in [(20, 26), (44, 26), (26, 40), (38, 40)]:
                draw_sparkle(b, sx, sy, r=2, core=STAR_L, edge=NEB_L)
        fs.append(Image.fromarray(b, "RGBA"))
    return fs


def v11_08_gravity_field(_):
    """Persistent R3 Gravity Deflection Field (7F, loops 3..6)."""
    fs = []
    for fi in range(7):
        b = new_buf()
        r = 12 if fi == 0 else (20 if fi == 1 else 23 + (fi % 2))
        draw_ground_ring(b, 32, 46, r, max(5, r // 3), col=NEB, hi=STAR_L, fill_rgba=(48, 28, 114, 62))
        draw_vortex_swirl(b, 32, 45, r=max(8, r - 4), phase=fi * 0.65, c_core=SHINE, c_mid=NEB_L, c_edge=NEB_D)
        if fi >= 2:
            for idx, (ex, ey0) in enumerate([(20, 38), (32, 34), (44, 38)]):
                draw_sparkle(b, ex, ey0 - ((fi * 2 + idx * 3) % 10), r=1, core=SHINE, edge=STAR_L)
        fs.append(Image.fromarray(b, "RGBA"))
    return fs


def v11_09_constellation_end(_):
    """Ultimate Constellation's End: planetary collision + galaxy beam pillar (7F)."""
    fs = []
    for fi in range(7):
        b = new_buf()
        inten = [0.85, 1.0, 1.0, 0.92, 0.72, 0.48, 0.32][fi]
        draw_ground_ring(b, 32, 47, 18 + min(fi, 3) * 4, 6 + min(fi, 3), col=NEB, hi=STAR_W, fill_rgba=(114, 76, 224, int(72 * inten)))
        draw_sky_pillar(b, 32, 47, half_w=[5, 13, 17, 13, 8, 4, 2][fi], intensity=inten,
                        c0=(255, 254, 240), c1=(255, 228, 134), c2=(156, 118, 255), c3=(58, 34, 146))
        if fi in (1, 2, 3):
            draw_star_burst(b, 32, 24, r=14 if fi == 2 else 10, spikes=6, core=SHINE, mid=STAR_W, edge=NEB_L, outer=NEB)
        for sx, sy in [(10, 18), (54, 18), (12, 38), (52, 38)]:
            draw_sparkle(b, sx, sy, r=3 if fi == 2 else 1, core=SHINE, edge=STAR_L)
        fs.append(Image.fromarray(b, "RGBA"))
    return fs


def build_11_nebula_mage():
    assets = load_11_assets()
    vfx_specs = [
        {"slug": "vfx_01_stardust_orb", "ko": "별가루·혜성 마탄", "en": "Stardust Comet Orb", "skills": "1-1 별가루 · 1-2 혜성 꼬리",
         "fps": 14.0, "pivot": [32, 32], "layer": "over", "anchor": "projectile_to_target", "persist": False,
         "desc": "혼천의에서 발사되어 대상 최단점에 별빛 폭발을 일으키는 혜성 마탄", "fn": v11_01_stardust_orb},
        {"slug": "vfx_02_pulsar_burst", "ko": "맥동성·유성 폭발", "en": "Pulsar Meteor Burst", "skills": "1-3 맥동성 방출 · 3 유성 파편",
         "fps": 12.0, "pivot": [32, 46], "layer": "over", "anchor": "target_hitbox_closest", "persist": False,
         "desc": "대상 최단점에 청백·황금 성좌 맥동 폭발", "fn": v11_02_pulsar_burst},
        {"slug": "vfx_03_stellar_pierce", "ko": "항성 관통 광선", "en": "Stellar Pierce Ray", "skills": "2 기본 항성 관통",
         "fps": 14.0, "pivot": [32, 32], "layer": "over", "anchor": "projectile_to_target", "persist": False,
         "desc": "대상 최단점을 꿰뚫는 황금·성운 항성 광선", "fn": v11_03_stellar_pierce},
        {"slug": "vfx_04_gravity_wave", "ko": "중력 파동·압쇄", "en": "Gravity Crush Wave", "skills": "2 중력 파동 · 3 천체 충격 · 4 중력 반전/압쇄",
         "fps": 12.0, "pivot": [32, 45], "layer": "over", "anchor": "target_hitbox_closest", "persist": False,
         "desc": "반경 3m 중력 소용돌이 & 무력화 압쇄 충격", "fn": v11_04_gravity_wave},
        {"slug": "vfx_05_nebula_collapse", "ko": "성운 붕괴 소용돌이", "en": "Nebula Collapse", "skills": "2 교체 성운 붕괴 · R2 별의 가속",
         "fps": 12.0, "pivot": [32, 46], "layer": "over", "anchor": "target_hitbox_closest", "persist": False,
         "desc": "성운이 중심으로 수축한 뒤 별빛으로 대폭발하는 천체 마법", "fn": v11_05_nebula_collapse},
        {"slug": "vfx_06_starlight_ward", "ko": "별빛 성진 보호막", "en": "Starlight Ward Dome", "skills": "3 성진 보호 · 4 별빛 보호 · F 별빛 호위",
         "fps": 11.0, "pivot": [32, 46], "layer": "over", "anchor": "target_hitbox_closest", "persist": False,
         "desc": "지정 아군을 감싸는 황금 성좌 보호 돔", "fn": v11_06_starlight_ward},
        {"slug": "vfx_07_doom_meteor", "ko": "종말의 메테오", "en": "Doomsday Meteor", "skills": "R1 종말의 영창",
         "fps": 12.0, "pivot": [32, 46], "layer": "over", "anchor": "target_hitbox_closest", "persist": False,
         "desc": "3구간 영창 완료 시 대상 최단점에 낙하하는 종말의 별 메테오", "fn": v11_07_doom_meteor},
        {"slug": "vfx_08_gravity_field", "ko": "중력 편향 장판", "en": "Gravity Deflection Field", "skills": "R3 중력 편향",
         "fps": 10.0, "pivot": [32, 46], "layer": "ground", "anchor": "target_hitbox_closest", "persist": True,
         "desc": "12초간 대상 최단점 지면에 유지되며 압축·확산하는 중력장 (유지)", "fn": v11_08_gravity_field},
        {"slug": "vfx_09_constellation_end", "ko": "성좌의 종언 대충돌", "en": "Constellation Cataclysm", "skills": "V 성좌의 종언",
         "fps": 11.0, "pivot": [32, 47], "layer": "over", "anchor": "target_hitbox_closest", "persist": False,
         "desc": "필살기 성좌의 종언. 행성 충돌과 성운 빛기둥이 대지를 덮는 초고위력 마법", "fn": v11_09_constellation_end},
    ]
    v_o = {"slug": "vfx_01_stardust_orb", "anchor": "projectile_to_target", "triggerFrame": 2, "layer": "over"}
    v_p = {"slug": "vfx_02_pulsar_burst", "anchor": "target_hitbox_closest", "triggerFrame": 2, "layer": "over"}
    v_r = {"slug": "vfx_03_stellar_pierce", "anchor": "projectile_to_target", "triggerFrame": 2, "layer": "over"}
    v_g = {"slug": "vfx_04_gravity_wave", "anchor": "target_hitbox_closest", "triggerFrame": 2, "layer": "over"}
    v_n = {"slug": "vfx_05_nebula_collapse", "anchor": "target_hitbox_closest", "triggerFrame": 2, "layer": "over"}
    v_w = {"slug": "vfx_06_starlight_ward", "anchor": "target_hitbox_closest", "triggerFrame": 2, "layer": "over"}
    v_m = {"slug": "vfx_07_doom_meteor", "anchor": "target_hitbox_closest", "triggerFrame": 2, "layer": "over"}
    v_f = {"slug": "vfx_08_gravity_field", "anchor": "target_hitbox_closest", "triggerFrame": 2, "layer": "ground"}
    v_v = {"slug": "vfx_09_constellation_end", "anchor": "target_hitbox_closest", "triggerFrame": 3, "layer": "over"}

    skills = [
        {"slug": "01_key1_1_stardust", "key": "1", "sub": "1-1 콤보", "category": "1번 콤보 (성진술)", "skillId": "job.astromancer.nine.g1#1",
         "ko": "별가루", "en": "Stardust", "fps": 13.0, "hitFrame": 2, "peakFrame": 2, "desc": "성진술 1타. 혼천의에서 빛나는 별가루 마탄을 발사합니다.",
         "fn": lambda a, b: c11_cast(a, b, "main_star", NEB, STAR_L, False), "vfx": v_o},
        {"slug": "02_key1_2_comet_tail", "key": "1", "sub": "1-2 콤보", "category": "1번 콤보 (성진술)", "skillId": "job.astromancer.nine.g1#2",
         "ko": "혜성 꼬리", "en": "Comet Tail", "fps": 13.0, "hitFrame": 2, "peakFrame": 2, "desc": "성진술 2타. 성운 꼬리를 끌며 날아가는 혜성 마탄.",
         "fn": lambda a, b: c11_cast(a, b, "main_neb", NEB, NEB_L, False), "vfx": v_o},
        {"slug": "03_key1_3_pulsar_release", "key": "1", "sub": "1-3 완주", "category": "1번 콤보 (성진술)", "skillId": "job.astromancer.nine.g1#3",
         "ko": "맥동성 방출", "en": "Pulsar Release", "fps": 12.0, "hitFrame": 2, "peakFrame": 2, "desc": "성진술 3타. 성좌 마력 수급 + 대상 최단점 맥동성 폭발.",
         "fn": lambda a, b: c11_cast(a, b, "main_puls", PULS, PULS_L, True), "vfx": v_p},
        {"slug": "04_key2_stellar_pierce", "key": "2", "sub": "2 기본 (1.5초 시전)", "category": "2번 교체 콤보 (3선택)", "skillId": "job.astromancer.nine.g20",
         "ko": "항성 관통", "en": "Stellar Pierce", "fps": 12.0, "hitFrame": 2, "peakFrame": 2, "desc": "시전 천체 마법. 직선 황금 항성 관통 광선을 사출합니다.",
         "fn": lambda a, b: c11_cast(a, b, "main_star", STAR_G, STAR_W, True), "vfx": v_r},
        {"slug": "05_key2_gravity_wave", "key": "2", "sub": "2 교체 (무력화/범위)", "category": "2번 교체 콤보 (3선택)", "skillId": "job.astromancer.nine.g21",
         "ko": "중력 파동", "en": "Gravity Wave", "fps": 11.0, "hitFrame": 2, "peakFrame": 2, "desc": "반경 3m 중력 파동 & 무력화 강화.",
         "fn": lambda a, b: c11_cast(a, b, "main_neb", NEB, NEB_L, True), "vfx": v_g},
        {"slug": "06_key2_nebula_collapse", "key": "2", "sub": "2 교체 선택", "category": "2번 교체 콤보 (3선택)", "skillId": "job.astromancer.nine.g22",
         "ko": "성운 붕괴", "en": "Nebula Collapse", "fps": 11.0, "hitFrame": 2, "peakFrame": 2, "desc": "성운을 압축 붕괴시켜 대상 최단점을 강타합니다.",
         "fn": lambda a, b: c11_cast(a, b, "main_neb", NEB, STAR_L, True), "vfx": v_n},
        {"slug": "07_key3_meteor_shard", "key": "3", "sub": "3 기본 보조", "category": "3번 보조 기술 (3선택)", "skillId": "job.astromancer.nine.a0",
         "ko": "유성 파편", "en": "Meteor Shard", "fps": 12.0, "hitFrame": 2, "peakFrame": 2, "desc": "수동 보조 즉발 유성 파편 낙하 공격.",
         "fn": lambda a, b: c11_cast(a, b, "main_star", STAR_G, STAR_L, False), "vfx": v_p},
        {"slug": "08_key3_celestial_impact", "key": "3", "sub": "3 교체 보조", "category": "3번 보조 기술 (3선택)", "skillId": "job.astromancer.nine.a1",
         "ko": "천체 충격", "en": "Celestial Impact", "fps": 12.0, "hitFrame": 2, "peakFrame": 2, "desc": "대상 최단점에 즉발 천체 중력 충격파.",
         "fn": lambda a, b: c11_cast(a, b, "main_neb", NEB, NEB_L, False), "vfx": v_g},
        {"slug": "09_key3_star_ward", "key": "3", "sub": "3 교체 (아군보호)", "category": "3번 보조 기술 (3선택)", "skillId": "job.astromancer.nine.a2",
         "ko": "성진 보호", "en": "Starlight Protection", "fps": 11.0, "hitFrame": 2, "peakFrame": 2, "desc": "지정 동료에게 별빛 성진 보호막 부여.",
         "fn": lambda a, b: c11_cast(a, b, "main_star", STAR_G, STAR_W, True, dome=True), "vfx": v_w},
        {"slug": "10_key4_gravity_reverse", "key": "4", "sub": "4 카운터", "category": "4번 역할 선택 (3선택)", "skillId": "job.astromancer.nine.c0",
         "ko": "중력 반전", "en": "Gravity Reversal", "fps": 13.0, "hitFrame": 2, "peakFrame": 2, "desc": "신호 중 정면 적중 전방 중력 카운터 (15m).",
         "fn": lambda a, b: c11_cast(a, b, "main_puls", PULS, PULS_L, False), "vfx": v_g},
        {"slug": "11_key4_celestial_crush", "key": "4", "sub": "4 교체 (무력화)", "category": "4번 역할 선택 (3선택)", "skillId": "job.astromancer.nine.c1",
         "ko": "천체 압쇄", "en": "Celestial Crush", "fps": 11.0, "hitFrame": 2, "peakFrame": 2, "desc": "고무력화 중력 압쇄 (카운터 대체 아님).",
         "fn": lambda a, b: c11_cast(a, b, "main_neb", NEB, STAR_L, True), "vfx": v_g},
        {"slug": "12_key4_starlight_guard", "key": "4", "sub": "4 교체 (보호)", "category": "4번 역할 선택 (3선택)", "skillId": "job.astromancer.nine.c2",
         "ko": "별빛 보호", "en": "Starlight Guard", "fps": 11.0, "hitFrame": 2, "peakFrame": 2, "desc": "자신·지정 동료 보호 성좌 장막.",
         "fn": lambda a, b: c11_cast(a, b, "main_star", STAR_G, STAR_W, True, dome=True), "vfx": v_w},
        {"slug": "13_keyQ_starlight_veil", "key": "Q", "sub": "개인 방어", "category": "방어 · 이동", "skillId": "job.astromancer.nine.q",
         "ko": "별빛 장막", "en": "Starlight Veil", "fps": 11.0, "hitFrame": 2, "peakFrame": 2, "desc": "개인 피해 감소 별빛 보호 돔 (시전 중 발동 가능).",
         "fn": lambda a, b: c11_cast(a, b, "main_star", NEB, STAR_L, False, dome=True), "vfx": None},
        {"slug": "14_keySpace_interstellar_warp", "key": "Space", "sub": "이동기 (시전유지)", "category": "방어 · 이동", "skillId": "job.astromancer.nine.m",
         "ko": "성간 워프", "en": "Interstellar Warp", "fps": 14.0, "hitFrame": 1, "peakFrame": 1, "desc": "시전을 유지한 채 성간 잔상을 남기며 지상 이동합니다.",
         "fn": lambda a, b: c11_cast(a, b, "main_neb", NEB, STAR_L, False, dash=True), "vfx": None},
        {"slug": "15_keyR1_doom_chant", "key": "R", "sub": "R · 종말의 별", "category": "기원 핵심 (3루트)", "skillId": "job.astromancer.nine.r1",
         "ko": "종말의 영창", "en": "Doomsday Chant", "fps": 11.0, "hitFrame": 2, "peakFrame": 2, "desc": "마력 60 예약 3구간 영창. 완료 즉시 대상 최단점 메테오 낙하.",
         "fn": lambda a, b: c11_cast(a, b, "main_star", STAR_G, STAR_W, True), "vfx": v_m},
        {"slug": "16_keyR2_star_accel", "key": "R", "sub": "R · 유성우 지휘자", "category": "기원 핵심 (3루트)", "skillId": "job.astromancer.nine.r2",
         "ko": "별의 가속", "en": "Star Acceleration", "fps": 13.0, "hitFrame": 2, "peakFrame": 2, "desc": "마력 60 소비. 선택 2 즉발권 3회 전개 & 성운 연쇄 폭발.",
         "fn": lambda a, b: c11_cast(a, b, "main_puls", PULS, STAR_W, True), "vfx": v_n},
        {"slug": "17_keyR3_gravity_deflect", "key": "R", "sub": "R · 중력 제어자", "category": "기원 핵심 (3루트)", "skillId": "job.astromancer.nine.r3",
         "ko": "중력 편향", "en": "Gravity Deflection", "fps": 11.0, "hitFrame": 2, "peakFrame": 2, "desc": "마력 60 소비. 대상 최단점에 12초 압축·확산 중력장 설치 (유지).",
         "fn": lambda a, b: c11_cast(a, b, "main_neb", NEB, NEB_L, True), "vfx": v_f},
        {"slug": "18_keyF0_constellation_charge", "key": "F", "sub": "F 기본 (자원)", "category": "F 전술 선택 (3선택)", "skillId": "job.astromancer.nine.f0",
         "ko": "성좌 충전", "en": "Constellation Charge", "fps": 11.0, "hitFrame": 2, "peakFrame": 2, "desc": "직접 성좌 마력 보충 (황금 별빛 충전).",
         "fn": lambda a, b: c11_cast(a, b, "main_star", STAR_G, STAR_W, True), "vfx": None},
        {"slug": "19_keyF1_observe_mark", "key": "F", "sub": "F 교체 (표식)", "category": "F 전술 선택 (3선택)", "skillId": "job.astromancer.nine.f1",
         "ko": "관측 표식", "en": "Observation Mark", "fps": 12.0, "hitFrame": 2, "peakFrame": 2, "desc": "대상에게 성좌 관측 전술 표식을 새깁니다.",
         "fn": lambda a, b: c11_cast(a, b, "main_puls", PULS, PULS_L, False), "vfx": v_p},
        {"slug": "20_keyF2_starlight_escort", "key": "F", "sub": "F 교체 (보호)", "category": "F 전술 선택 (3선택)", "skillId": "job.astromancer.nine.f2",
         "ko": "별빛 호위", "en": "Starlight Escort", "fps": 11.0, "hitFrame": 2, "peakFrame": 2, "desc": "지정 동료에게 별빛 호위 보호막을 펼칩니다.",
         "fn": lambda a, b: c11_cast(a, b, "main_star", STAR_G, STAR_W, True, dome=True), "vfx": v_w},
        {"slug": "21_keyV_constellation_end", "key": "V", "sub": "필살기", "category": "필살기", "skillId": "job.astromancer.nine.v",
         "ko": "성좌의 종언", "en": "Constellation's End", "fps": 11.0, "hitFrame": 3, "peakFrame": 3, "desc": "필살기 게이지 100 소비. 대상 최단점에 행성 충돌 & 성좌 빛기둥 강림.",
         "fn": c11_V_constellation, "vfx": v_v},
    ]
    cfg = {
        "slug": "11_nebula_mage", "ko_title": "11 성운술사 (아스트로맨서)", "role": "캐스터",
        "weapon_desc": "Quality-5 본체 + 대형 성운 혼천의",
        "sandbox_desc": "성진술 3단, 항성 관통/중력 파동/성운 붕괴, 종말의 영창 메테오·중력 편향 장판·성좌의 종언을 테스트하세요.",
        "accent_rgb": (178, 152, 255), "preview_tag": "NebulaMage", "html_short": "nebula-mage",
        "idle_main_off": (12, -4), "idle_off_off": None,
        "idle_main_behind_on_front": False, "idle_off_in_front_on_front": False,
    }
    return export_character_package(cfg, assets, skills, vfx_specs)


# ==============================================================================
# CASTER 2: 12_causality_mage (인과술사 · 미러 팬텀 9키)
# ==============================================================================

PRSM_W = (238, 255, 255, 255)
PRSM_L = (158, 244, 255, 255)
PRSM   = (76, 186, 252, 255)
PRSM_D = (38, 92, 184, 255)
MIRR_P = (232, 172, 255, 255)


def draw_crystal_scythe(glow=False) -> Image.Image:
    """Hand-crafted crisp 1px #100c18 Phantom Crystal Scythe (24x24) for Mirror Phantom melee/reaper skills!"""
    b = new_buf(24, 24)
    # Long gold-ivory staff from (4, 20) up-right to (16, 6)
    for k in range(15):
        x, y = 4 + int(round(k * 0.85)), 20 - k
        put(b, x, y, GOLD if k % 3 != 0 else GOLD_L)
        put(b, x + 1, y, GOLD_S)
    # Sweeping crystal-prism crescent scythe blade curving right & downward from (15, 5) -> (22, 13)!
    for k in range(11):
        t = k / 10.0
        bx = int(round(13 + 9 * math.sin(t * math.pi * 0.65)))
        by = int(round(5 + 9 * (t ** 1.25)))
        put(b, bx, by, SHINE if glow or k > 4 else PRSM_W)
        put(b, bx - 1, by, PRSM_L if k < 8 else SHINE)
        put(b, bx - 2, by + 1, PRSM if k < 7 else PRSM_L)
    put(b, 15, 6, GOLD_L); put(b, 16, 6, SHINE)
    im = outline_im(b, PRSM if glow else OUT)
    return outline_im(np.asarray(im), OUT) if glow else im


SCYTHE_ANCHOR = (5.0, 19.0, 21.0, 13.0, 5.0)


def load_12_assets() -> dict:
    a = load_char_base("12_causality_mage")
    a["main_prism"] = tint_sprite(a["main_idle"], (170, 248, 255), 0.50)
    a["main_gold"]  = tint_sprite(a["main_idle"], (255, 244, 172), 0.50)
    a["off_prism"]  = tint_sprite(a["off_idle"],  (170, 248, 255), 0.50)
    a["scythe"] = draw_crystal_scythe(False)
    a["scythe_glow"] = draw_crystal_scythe(True)
    return a


def _c12(a, is_back, **kw):
    kw.setdefault("cape_col", (236, 240, 250, 255))
    kw.setdefault("cape_acc", PRSM_L)
    kw.setdefault("main_off", (11, -3))
    kw.setdefault("off_key", "off_idle")
    kw.setdefault("off_off", (-10, -1))
    kw.setdefault("main_front", False)
    kw.setdefault("off_front", False)
    return compose_frame(a, is_back, **kw)


def c12_prism_cast(a, is_back, col_m=PRSM, col_hi=PRSM_L, main_k="main_prism", dome=False, dash=False):
    out = []
    out.append(_c12(a, is_back, body_dx=-1 if dash else 0, body_dy=1, squash_y=1, main_key=main_k, off_key="off_prism"))
    for fi in range(1, 4):
        bg, fg = new_buf(), new_buf()
        peak = (fi == 2)
        dx = [0, 4, 6, 3][fi] if dash else (1 if peak else 0)
        draw_ground_ring(bg, 32, 47, 15 + fi * 2, 5, col=col_m, hi=SHINE if peak else col_hi)
        if dome:
            draw_dome_barrier(fg, 32, 37, 15, 14, rim_hi=SHINE, rim=col_hi, accent=GOLD_L, fill=(140, 238, 255, 48 if peak else 28))
            draw_prism_diamond(fg, 47, 36, rx=4, ry=7, core=SHINE, mid=PRSM_L, edge=PRSM)
        elif dash:
            draw_prism_diamond(bg, 14, 37, rx=5, ry=9, core=SHINE, mid=PRSM_L, edge=GOLD_L)
        elif peak:
            draw_prism_diamond(fg, 47, 35, rx=5, ry=8, core=SHINE, mid=col_hi, edge=col_m)
            draw_clock_gear(fg, 20, 36, r=5, col=GOLD, hi=SHINE, hand_deg=fi * 45)
        ghosts = [(-4 + dx // 2, 0, (158, 244, 255), 115), (-10 + dx // 2, 0, (244, 204, 118), 68)] if (dash or peak) else None
        out.append(_c12(a, is_back, body_dx=dx, body_dy=-1 if peak and not dash else 0, lean_x=2 if dash else (1 if peak else 0),
                        cape_flare=2 if (peak or dash) else 1, walk_pose="walk0" if (dash and fi == 1) else ("walk2" if dash and fi == 2 else None),
                        tint_rgb=col_hi[:3], tint_amt=0.28 if peak else 0.14, main_key=main_k, main_off=(13, -6 if peak else -4),
                        off_key="off_prism", off_off=(-11, -3), bg_vfx=bg, fg_vfx=fg, ghost_list=ghosts))
    out.append(_c12(a, is_back, body_dx=1 if dash else 0))
    out.append(_c12(a, is_back))
    return out


def c12_scythe_slash(a, is_back, heavy=False):
    """Phantom Crystal Scythe cleave with exact scythe-tip crescent smear! (6F)."""
    out = []
    out.append(_c12(a, is_back, body_dx=-2, squash_y=1, lean_x=-1, main_key="scythe", main_off=(8, -6), off_key="off_prism"))
    sm1, bg1 = new_buf(), new_buf()
    draw_ground_ring(bg1, 32, 47, 15, 5, col=PRSM, hi=PRSM_W)
    g1 = get_weapon_world_geom(a["scythe_glow"], SCYTHE_ANCHOR, 2, 0, (10, -2), is_back)
    draw_weapon_smear(sm1, g1, tail_ang_deg=-135, width_ratio=0.64, core=SHINE, mid=PRSM_L, tail=PRSM, outer=MIRR_P, extra_reach=2.5)
    out.append(_c12(a, is_back, body_dx=2, lean_x=2, cape_flare=2, walk_pose="walk0", tint_rgb=(176, 248, 255), tint_amt=0.22,
                    main_key="scythe_glow", main_off=(10, -2), off_key="off_prism", bg_vfx=bg1, smear_vfx=sm1,
                    ghost_list=[(-5, 0, (158, 244, 255), 95)]))
    sm2, fg2, bg2 = new_buf(), new_buf(), new_buf()
    draw_ground_ring(bg2, 34, 47, 19 if heavy else 16, 6, col=GOLD if heavy else PRSM, hi=SHINE)
    g2 = get_weapon_world_geom(a["scythe_glow"], SCYTHE_ANCHOR, 3, 0, (11, 0), is_back)
    draw_weapon_smear(sm2, g2, tail_ang_deg=-110, width_ratio=0.68, core=SHINE, mid=PRSM_W, tail=GOLD_L if heavy else PRSM, outer=PRSM_D, extra_reach=3.5)
    draw_slash_x(fg2, int(g2["tx"]), int(g2["ty"]) - 2, arm=10 if heavy else 7, core=SHINE, mid=PRSM_L, edge=GOLD_L if heavy else PRSM)
    out.append(_c12(a, is_back, body_dx=3, lean_x=2, squash_y=1, cape_flare=2, walk_pose="walk2", tint_rgb=(210, 252, 255), tint_amt=0.30,
                    main_key="scythe_glow", main_off=(11, 0), off_key="off_prism", bg_vfx=bg2, smear_vfx=sm2, fg_vfx=fg2,
                    ghost_list=[(-3, 0, (232, 172, 255), 85)]))
    out.append(_c12(a, is_back, body_dx=1, main_key="scythe", main_off=(10, -1)))
    out.append(_c12(a, is_back))
    out.append(_c12(a, is_back))
    return out


def c12_V_kaleidoscope(a, is_back):
    """[V] 만화경 종막 (8F): 쌍시계 고리 + 수정 거울 분신 만화경 개방!"""
    out = []
    for fi in range(8):
        bg, fg = new_buf(), new_buf()
        if fi == 0:
            out.append(_c12(a, is_back, body_dy=1, squash_y=1, main_key="main_prism", off_key="off_prism"))
        elif fi in (1, 2, 3, 4):
            peak = fi in (3, 4)
            draw_ground_ring(bg, 32, 47, 23 if peak else 17, 7 if peak else 5, col=PRSM, hi=SHINE, fill_rgba=(158, 244, 255, 62 if peak else 38), cross=peak)
            draw_clock_gear(bg, 32, 20, r=11 if peak else 8, col=GOLD, hi=SHINE, hand_deg=fi * 40)
            draw_prism_diamond(fg, 14, 30, rx=4, ry=8, core=SHINE, mid=PRSM_L, edge=MIRR_P)
            draw_prism_diamond(fg, 50, 30, rx=4, ry=8, core=SHINE, mid=GOLD_L, edge=PRSM)
            out.append(_c12(a, is_back, body_dy=-2 if peak else -1, cape_flare=2, tint_rgb=(210, 252, 255), tint_amt=0.36 if peak else 0.22,
                            main_key="scythe_glow" if peak else "main_prism", main_off=(12, -5 if peak else -6),
                            off_key="off_prism", off_off=(-11, -6), bg_vfx=bg, fg_vfx=fg,
                            ghost_list=[(-9, -1, (158, 244, 255), 100), (9, -1, (232, 172, 255), 95)]))
        elif fi == 5:
            draw_ground_ring(bg, 32, 47, 17, 5, col=GOLD, hi=PRSM_W)
            out.append(_c12(a, is_back, main_key="main_prism", bg_vfx=bg))
        else:
            out.append(_c12(a, is_back))
    return out


# 12_causality_mage 9 separated target VFX
def v12_01_glass_shard(_):
    fs = []
    for fi in range(2):
        b = new_buf()
        line_px(b, 8 + fi * 4, 32, 32, 32, PRSM_L, 2)
        draw_prism_diamond(b, 40 + fi * 4, 32, rx=7, ry=4, core=SHINE, mid=PRSM_L, edge=PRSM)
        fs.append(Image.fromarray(b, "RGBA"))
    for fi, r in enumerate([13, 18, 11]):
        b = new_buf()
        draw_slash_x(b, 32, 32, arm=r - 2, core=SHINE if fi == 0 else PRSM_L, mid=PRSM_L, edge=GOLD_L)
        fs.append(Image.fromarray(b, "RGBA"))
    return fs


def v12_02_prism_beam(_):
    fs = []
    for fi in range(2):
        b = new_buf()
        draw_beam_ray(b, 6 + fi * 3, 32, 54 + fi * 3, 32, half_w=3, core=SHINE, mid=PRSM_L, edge=MIRR_P)
        draw_beam_ray(b, 10, 29, 50, 35, half_w=1, core=GOLD_W, mid=GOLD_L, edge=PRSM)
        fs.append(Image.fromarray(b, "RGBA"))
    for fi, r in enumerate([16, 22, 13]):
        b = new_buf()
        draw_ground_ring(b, 32, 32, 7, r, col=PRSM, hi=SHINE)
        draw_prism_diamond(b, 32, 32, rx=max(4, r // 3), ry=max(7, r // 2), core=SHINE, mid=PRSM_L, edge=MIRR_P)
        fs.append(Image.fromarray(b, "RGBA"))
    return fs


def v12_03_phantom_scythe_x(_):
    fs = []
    for fi, arm in enumerate([9, 17, 21, 15, 9]):
        b = new_buf()
        draw_ground_ring(b, 32, 46, 10 + fi * 4, 4 + fi, col=PRSM, hi=GOLD_L)
        draw_slash_x(b, 32, 34, arm=arm, core=SHINE if fi <= 2 else PRSM_L, mid=PRSM_L if fi <= 2 else MIRR_P, edge=PRSM_D)
        fs.append(Image.fromarray(b, "RGBA"))
    return fs


def v12_04_crystal_shatter(_):
    fs = []
    for fi in range(5):
        b = new_buf()
        r = [10, 18, 24, 18, 12][fi]
        draw_ground_ring(b, 32, 46, r, max(4, r // 3), col=PRSM, hi=SHINE)
        if fi <= 2:
            draw_star_burst(b, 32, 34, r=max(8, r - 4), spikes=6, core=SHINE, mid=PRSM_W, edge=GOLD_L, outer=PRSM)
            for dx, dy in [(-12, -10), (12, -10), (-14, 6), (14, 6)]:
                draw_prism_diamond(b, 32 + dx, 34 + dy, rx=3, ry=4, core=SHINE, mid=PRSM_L, edge=MIRR_P)
        else:
            for sx, sy in [(16, 24), (48, 24), (20, 42), (44, 42)]:
                draw_sparkle(b, sx, sy, r=2 if fi == 3 else 1, core=PRSM_W, edge=GOLD_L)
        fs.append(Image.fromarray(b, "RGBA"))
    return fs


def v12_05_mirror_counter(_):
    fs = []
    for fi in range(5):
        b = new_buf()
        rx = [5, 9, 11, 9, 6][fi]
        ry = [11, 17, 20, 16, 11][fi]
        draw_ground_ring(b, 32, 46, rx + 7, 5, col=PRSM, hi=SHINE)
        draw_prism_diamond(b, 32, 33, rx=rx, ry=ry, core=SHINE, mid=PRSM_L, edge=GOLD_L)
        if fi in (1, 2):
            draw_sparkle(b, 32, 33, r=5, core=SHINE, edge=PRSM_L)
        fs.append(Image.fromarray(b, "RGBA"))
    return fs


def v12_06_mirror_shield(_):
    fs = []
    for fi in range(5):
        b = new_buf()
        r = [10, 16, 19, 17, 14][fi]
        draw_ground_ring(b, 32, 46, r, max(4, r // 3), col=PRSM, hi=GOLD_L)
        draw_dome_barrier(b, 32, 34, r, r - 1, rim_hi=SHINE, rim=PRSM_L, accent=GOLD_L, fill=(158, 244, 255, 52 if fi == 2 else 30))
        draw_prism_diamond(b, 32, 34, rx=4, ry=7, core=SHINE, mid=PRSM_L, edge=GOLD)
        fs.append(Image.fromarray(b, "RGBA"))
    return fs


def v12_07_reaper_behead(_):
    fs = []
    for fi in range(6):
        b = new_buf()
        r = [12, 20, 24, 19, 14, 9][fi]
        draw_ground_ring(b, 32, 46, r, max(4, r // 3), col=PRSM, hi=GOLD_W, cross=(fi <= 2))
        if fi <= 3:
            draw_slash_x(b, 32, 32, arm=min(22, r), core=SHINE, mid=PRSM_W, edge=MIRR_P)
            draw_clock_gear(b, 32, 32, r=max(6, r // 2), col=GOLD, hi=SHINE, hand_deg=fi * 55)
        else:
            for sx, sy in [(18, 22), (46, 22), (18, 44), (46, 44)]:
                draw_sparkle(b, sx, sy, r=2 if fi == 4 else 1, core=PRSM_W, edge=GOLD_L)
        fs.append(Image.fromarray(b, "RGBA"))
    return fs


def v12_08_prism_mirror_node(_):
    """Persistent R3 Placed Prism Mirror Reflector (max 2, 7F, loops 3..6)."""
    fs = []
    for fi in range(7):
        b = new_buf()
        r = 10 if fi == 0 else (16 if fi == 1 else 18 + (fi % 2))
        draw_ground_ring(b, 32, 46, r, max(4, r // 3), col=GOLD, hi=SHINE, fill_rgba=(158, 244, 255, 42))
        bob = -1 if fi % 2 == 0 else 1
        draw_prism_diamond(b, 32, 31 + bob, rx=7, ry=13, core=SHINE, mid=PRSM_L, edge=GOLD_L, fill=(158, 244, 255, 88))
        if fi >= 2:
            draw_sparkle(b, 32, 18 + bob, r=2, core=SHINE, edge=GOLD_L)
            draw_sparkle(b, 20, 32, r=1, core=PRSM_W, edge=MIRR_P)
            draw_sparkle(b, 44, 32, r=1, core=PRSM_W, edge=GOLD_L)
        fs.append(Image.fromarray(b, "RGBA"))
    return fs


def v12_09_kaleidoscope_end(_):
    """Ultimate Kaleidoscope Finale: refracted cyan-gold-violet crystal shatter pillar (7F)."""
    fs = []
    for fi in range(7):
        b = new_buf()
        inten = [0.85, 1.0, 1.0, 0.92, 0.72, 0.48, 0.32][fi]
        draw_ground_ring(b, 32, 47, 18 + min(fi, 3) * 4, 6 + min(fi, 3), col=PRSM, hi=GOLD_W, fill_rgba=(158, 244, 255, int(68 * inten)), cross=True)
        draw_sky_pillar(b, 32, 47, half_w=[5, 12, 16, 12, 8, 4, 2][fi], intensity=inten,
                        c0=(255, 255, 255), c1=(178, 248, 255), c2=(232, 172, 255), c3=(248, 196, 68))
        if fi in (1, 2, 3):
            draw_prism_diamond(b, 32, 26, rx=10 if fi == 2 else 7, ry=16 if fi == 2 else 12, core=SHINE, mid=PRSM_L, edge=GOLD_L)
            draw_slash_x(b, 32, 28, arm=18 if fi == 2 else 13, core=SHINE, mid=GOLD_L, edge=MIRR_P)
        fs.append(Image.fromarray(b, "RGBA"))
    return fs


def build_12_causality_mage():
    assets = load_12_assets()
    vfx_specs = [
        {"slug": "vfx_01_glass_shard", "ko": "수정 유리 파편", "en": "Crystal Glass Shard", "skills": "1-1 유리 파편 · 3 파편 칼날",
         "fps": 14.0, "pivot": [32, 32], "layer": "over", "anchor": "projectile_to_target", "persist": False,
         "desc": "시계 고리에서 발사되어 대상 최단점에 박히는 수정 유리 파편", "fn": v12_01_glass_shard},
        {"slug": "vfx_02_prism_beam", "ko": "프리즘 수정 광선", "en": "Prism Crystal Beam", "skills": "1-2 프리즘 광선 · 1-3 수정창 · F 굴절 표식",
         "fps": 14.0, "pivot": [32, 32], "layer": "over", "anchor": "projectile_to_target", "persist": False,
         "desc": "청백·황금·자수정으로 굴절되는 프리즘 수정 관통 광선", "fn": v12_02_prism_beam},
        {"slug": "vfx_03_phantom_scythe_x", "ko": "환영 대낫·유리꽃 절단", "en": "Phantom Scythe Slash", "skills": "2 환영 대낫 · 2 유리꽃 절단",
         "fps": 13.0, "pivot": [32, 46], "layer": "over", "anchor": "target_hitbox_closest", "persist": False,
         "desc": "대상 최단점을 베어 가르는 수정 환영 대낫 교차 참격", "fn": v12_03_phantom_scythe_x},
        {"slug": "vfx_04_crystal_shatter", "ko": "결정 파쇄·붕쇄", "en": "Crystal Shatter", "skills": "2 파쇄 낫 · 3 결정 파쇄 · 4 결정 붕쇄",
         "fps": 12.0, "pivot": [32, 46], "layer": "over", "anchor": "target_hitbox_closest", "persist": False,
         "desc": "거울 결정이 산산이 부서지며 높은 무력화 충격을 주는 폭발", "fn": v12_04_crystal_shatter},
        {"slug": "vfx_05_mirror_counter", "ko": "반사의 거울벽", "en": "Reflective Mirror Wall", "skills": "4 반사의 거울벽",
         "fps": 13.0, "pivot": [32, 46], "layer": "over", "anchor": "target_hitbox_closest", "persist": False,
         "desc": "정면 공격을 반사하는 프리즘 거울벽 카운터 섬광", "fn": v12_05_mirror_counter},
        {"slug": "vfx_06_mirror_shield", "ko": "반사·방패 투영막", "en": "Mirror Shield Projection", "skills": "3 반사 보호 · 4 방패 투영",
         "fps": 11.0, "pivot": [32, 46], "layer": "over", "anchor": "target_hitbox_closest", "persist": False,
         "desc": "지정 아군에게 투영되는 프리즘 수정 거울 보호막", "fn": v12_06_mirror_shield},
        {"slug": "vfx_07_reaper_behead", "ko": "거울 재연·사신 참수", "en": "Reaper Mirror Behead", "skills": "R1 거울의 재연 · R2 사신 투영",
         "fps": 12.0, "pivot": [32, 46], "layer": "over", "anchor": "target_hitbox_closest", "persist": False,
         "desc": "인과 시계륜과 환영 대낫이 대상 최단점을 참수하는 기원 폭발", "fn": v12_07_reaper_behead},
        {"slug": "vfx_08_prism_mirror_node", "ko": "배치 프리즘 거울", "en": "Placed Prism Mirror", "skills": "R3 프리즘 배치",
         "fps": 10.0, "pivot": [32, 46], "layer": "ground", "anchor": "target_hitbox_closest", "persist": True,
         "desc": "최대 2면 설치되어 2번 완주를 반사시키는 공중 프리즘 거울 (유지)", "fn": v12_08_prism_mirror_node},
        {"slug": "vfx_09_kaleidoscope_end", "ko": "만화경 종막 대굴절", "en": "Kaleidoscope Cataclysm", "skills": "V 만화경 종막",
         "fps": 11.0, "pivot": [32, 47], "layer": "over", "anchor": "target_hitbox_closest", "persist": False,
         "desc": "필살기 만화경 종막. 분신 대낫과 프리즘 수정 빛기둥이 터지는 최종 폭발", "fn": v12_09_kaleidoscope_end},
    ]
    v_s = {"slug": "vfx_01_glass_shard", "anchor": "projectile_to_target", "triggerFrame": 2, "layer": "over"}
    v_b = {"slug": "vfx_02_prism_beam", "anchor": "projectile_to_target", "triggerFrame": 2, "layer": "over"}
    v_x = {"slug": "vfx_03_phantom_scythe_x", "anchor": "target_hitbox_closest", "triggerFrame": 2, "layer": "over"}
    v_sh = {"slug": "vfx_04_crystal_shatter", "anchor": "target_hitbox_closest", "triggerFrame": 2, "layer": "over"}
    v_c = {"slug": "vfx_05_mirror_counter", "anchor": "target_hitbox_closest", "triggerFrame": 2, "layer": "over"}
    v_w = {"slug": "vfx_06_mirror_shield", "anchor": "target_hitbox_closest", "triggerFrame": 2, "layer": "over"}
    v_r = {"slug": "vfx_07_reaper_behead", "anchor": "target_hitbox_closest", "triggerFrame": 2, "layer": "over"}
    v_m = {"slug": "vfx_08_prism_mirror_node", "anchor": "target_hitbox_closest", "triggerFrame": 2, "layer": "ground"}
    v_v = {"slug": "vfx_09_kaleidoscope_end", "anchor": "target_hitbox_closest", "triggerFrame": 3, "layer": "over"}

    skills = [
        {"slug": "01_key1_1_glass_shard", "key": "1", "sub": "1-1 콤보", "category": "1번 콤보 (수정 마법)", "skillId": "job.mirror-phantom.nine.g1#1",
         "ko": "유리 파편", "en": "Glass Shard", "fps": 13.0, "hitFrame": 2, "peakFrame": 2, "desc": "수정 마법 1타. 황금 시계 고리에서 예리한 유리 파편을 날립니다.",
         "fn": lambda a, b: c12_prism_cast(a, b, PRSM, PRSM_L, "main_prism"), "vfx": v_s},
        {"slug": "02_key1_2_prism_ray", "key": "1", "sub": "1-2 콤보", "category": "1번 콤보 (수정 마법)", "skillId": "job.mirror-phantom.nine.g1#2",
         "ko": "프리즘 광선", "en": "Prism Ray", "fps": 13.0, "hitFrame": 2, "peakFrame": 2, "desc": "수정 마법 2타. 무지갯빛 프리즘 수정 광선을 사출합니다.",
         "fn": lambda a, b: c12_prism_cast(a, b, MIRR_P, PRSM_W, "main_prism"), "vfx": v_b},
        {"slug": "03_key1_3_crystal_spear", "key": "1", "sub": "1-3 완주", "category": "1번 콤보 (수정 마법)", "skillId": "job.mirror-phantom.nine.g1#3",
         "ko": "수정창", "en": "Crystal Spear", "fps": 12.0, "hitFrame": 2, "peakFrame": 2, "desc": "수정 마법 3타. 거울상 파편 수급 + 프리즘 수정창 관통 사출.",
         "fn": lambda a, b: c12_prism_cast(a, b, GOLD, PRSM_W, "main_gold"), "vfx": v_b},
        {"slug": "04_key2_phantom_scythe", "key": "2", "sub": "2 기본 선택", "category": "2번 교체 콤보 (3선택)", "skillId": "job.mirror-phantom.nine.g20",
         "ko": "환영 대낫", "en": "Phantom Scythe", "fps": 12.0, "hitFrame": 2, "peakFrame": 2, "desc": "수정 환영 대낫을 소환해 크게 휩쓰는 근접/투영 콤보 (낫끝 밀착 스미어).",
         "fn": lambda a, b: c12_scythe_slash(a, b, heavy=False), "vfx": v_x},
        {"slug": "05_key2_glass_flower", "key": "2", "sub": "2 교체 (범위)", "category": "2번 교체 콤보 (3선택)", "skillId": "job.mirror-phantom.nine.g21",
         "ko": "유리꽃 절단", "en": "Glass Flower Cut", "fps": 12.0, "hitFrame": 2, "peakFrame": 2, "desc": "반경 3m 유리꽃 수정 참격 (대상 최단점 X자 절단).",
         "fn": lambda a, b: c12_scythe_slash(a, b, heavy=True), "vfx": v_x},
        {"slug": "06_key2_shatter_scythe", "key": "2", "sub": "2 교체 (무력화)", "category": "2번 교체 콤보 (3선택)", "skillId": "job.mirror-phantom.nine.g22",
         "ko": "파쇄 낫", "en": "Shatter Scythe", "fps": 11.0, "hitFrame": 2, "peakFrame": 2, "desc": "무력화 강화 수정 대낫 내려찍기 (결정 파쇄 폭발).",
         "fn": lambda a, b: c12_scythe_slash(a, b, heavy=True), "vfx": v_sh},
        {"slug": "07_key3_shard_blade", "key": "3", "sub": "3 기본 보조", "category": "3번 보조 기술 (3선택)", "skillId": "job.mirror-phantom.nine.a0",
         "ko": "파편 칼날", "en": "Shard Blade", "fps": 13.0, "hitFrame": 2, "peakFrame": 2, "desc": "즉발 보조 수정 파편 투척.",
         "fn": lambda a, b: c12_prism_cast(a, b, PRSM, PRSM_L, "main_prism"), "vfx": v_s},
        {"slug": "08_key3_crystal_break", "key": "3", "sub": "3 교체 보조", "category": "3번 보조 기술 (3선택)", "skillId": "job.mirror-phantom.nine.a1",
         "ko": "결정 파쇄", "en": "Crystal Shatter", "fps": 12.0, "hitFrame": 2, "peakFrame": 2, "desc": "대상 최단점의 수정 결정을 폭발 파쇄합니다.",
         "fn": lambda a, b: c12_prism_cast(a, b, GOLD, PRSM_W, "main_gold"), "vfx": v_sh},
        {"slug": "09_key3_reflect_ward", "key": "3", "sub": "3 교체 (아군보호)", "category": "3번 보조 기술 (3선택)", "skillId": "job.mirror-phantom.nine.a2",
         "ko": "반사 보호", "en": "Reflective Ward", "fps": 11.0, "hitFrame": 2, "peakFrame": 2, "desc": "지정 동료에게 프리즘 반사 보호막 부여.",
         "fn": lambda a, b: c12_prism_cast(a, b, PRSM, PRSM_W, "main_prism", dome=True), "vfx": v_w},
        {"slug": "10_key4_mirror_wall", "key": "4", "sub": "4 카운터", "category": "4번 역할 선택 (3선택)", "skillId": "job.mirror-phantom.nine.c0",
         "ko": "반사의 거울벽", "en": "Mirror Wall Counter", "fps": 13.0, "hitFrame": 2, "peakFrame": 2, "desc": "신호 중 정면 적중 마법 거울 카운터 (15m).",
         "fn": lambda a, b: c12_prism_cast(a, b, PRSM, SHINE, "main_prism", dome=True), "vfx": v_c},
        {"slug": "11_key4_crystal_crush", "key": "4", "sub": "4 교체 (무력화)", "category": "4번 역할 선택 (3선택)", "skillId": "job.mirror-phantom.nine.c1",
         "ko": "결정 붕쇄", "en": "Crystal Crush", "fps": 12.0, "hitFrame": 2, "peakFrame": 2, "desc": "고무력화 수정 붕쇄 (카운터 대체 아님).",
         "fn": lambda a, b: c12_scythe_slash(a, b, heavy=True), "vfx": v_sh},
        {"slug": "12_key4_shield_project", "key": "4", "sub": "4 교체 (보호)", "category": "4번 역할 선택 (3선택)", "skillId": "job.mirror-phantom.nine.c2",
         "ko": "방패 투영", "en": "Shield Projection", "fps": 11.0, "hitFrame": 2, "peakFrame": 2, "desc": "자신·지정 동료에게 거울 방패 투영 보호막.",
         "fn": lambda a, b: c12_prism_cast(a, b, GOLD, PRSM_W, "main_gold", dome=True), "vfx": v_w},
        {"slug": "13_keyQ_glass_veil", "key": "Q", "sub": "개인 방어", "category": "방어 · 이동", "skillId": "job.mirror-phantom.nine.q",
         "ko": "유리 장막", "en": "Glass Veil", "fps": 11.0, "hitFrame": 2, "peakFrame": 2, "desc": "개인 피해 감소 프리즘 유리 장막 (시전 중 발동 가능).",
         "fn": lambda a, b: c12_prism_cast(a, b, PRSM, PRSM_W, "main_prism", dome=True), "vfx": None},
        {"slug": "14_keySpace_mirror_step", "key": "Space", "sub": "이동기", "category": "방어 · 이동", "skillId": "job.mirror-phantom.nine.m",
         "ko": "거울 걸음", "en": "Mirror Step", "fps": 14.0, "hitFrame": 1, "peakFrame": 1, "desc": "수정 거울 잔상을 남기며 입력 방향으로 지상 이동합니다.",
         "fn": lambda a, b: c12_prism_cast(a, b, PRSM, PRSM_L, "main_prism", dash=True), "vfx": None},
        {"slug": "15_keyR1_mirror_replay", "key": "R", "sub": "R · 환영의 군단장", "category": "기원 핵심 (3루트)", "skillId": "job.mirror-phantom.nine.r1",
         "ko": "거울의 재연", "en": "Mirror Replay", "fps": 12.0, "hitFrame": 2, "peakFrame": 2, "desc": "파편 2 + 완주 기록 2개 소비. 거울 분신이 기록한 기술을 재연합니다.",
         "fn": lambda a, b: c12_prism_cast(a, b, GOLD, SHINE, "main_gold"), "vfx": v_r},
        {"slug": "16_keyR2_reaper_behead", "key": "R", "sub": "R · 사신의 대낫", "category": "기원 핵심 (3루트)", "skillId": "job.mirror-phantom.nine.r2",
         "ko": "사신 투영·거울 참수", "en": "Reaper Projection", "fps": 12.0, "hitFrame": 2, "peakFrame": 2, "desc": "파편 1 원격 투영 / 파편 3 거울 참수 (대상 최단점 거대 대낫 참수).",
         "fn": lambda a, b: c12_scythe_slash(a, b, heavy=True), "vfx": v_r},
        {"slug": "17_keyR3_prism_place", "key": "R", "sub": "R · 거울 설계자", "category": "기원 핵심 (3루트)", "skillId": "job.mirror-phantom.nine.r3",
         "ko": "프리즘 배치", "en": "Prism Placement", "fps": 11.0, "hitFrame": 2, "peakFrame": 2, "desc": "파편 1 소비. 반사 프리즘 거울 최대 2면 설치 (대상 최단점 유지).",
         "fn": lambda a, b: c12_prism_cast(a, b, PRSM, GOLD_W, "main_gold"), "vfx": v_m},
        {"slug": "18_keyF0_shard_condense", "key": "F", "sub": "F 기본 (자원)", "category": "F 전술 선택 (3선택)", "skillId": "job.mirror-phantom.nine.f0",
         "ko": "파편 응집", "en": "Shard Condense", "fps": 11.0, "hitFrame": 2, "peakFrame": 2, "desc": "직접 거울상 파편 보충.",
         "fn": lambda a, b: c12_prism_cast(a, b, GOLD, PRSM_W, "main_gold"), "vfx": None},
        {"slug": "19_keyF1_refract_mark", "key": "F", "sub": "F 교체 (표식)", "category": "F 전술 선택 (3선택)", "skillId": "job.mirror-phantom.nine.f1",
         "ko": "굴절 표식", "en": "Refraction Mark", "fps": 12.0, "hitFrame": 2, "peakFrame": 2, "desc": "대상에게 프리즘 굴절 전술 표식을 새깁니다.",
         "fn": lambda a, b: c12_prism_cast(a, b, MIRR_P, PRSM_W, "main_prism"), "vfx": v_b},
        {"slug": "20_keyF2_afterimage_return", "key": "F", "sub": "F 교체 (귀환)", "category": "F 전술 선택 (3선택)", "skillId": "job.mirror-phantom.nine.f2",
         "ko": "잔상 귀환", "en": "Afterimage Return", "fps": 14.0, "hitFrame": 1, "peakFrame": 1, "desc": "저장한 거울 잔상 위치로 지상 경로 귀환.",
         "fn": lambda a, b: c12_prism_cast(a, b, PRSM, GOLD_W, "main_prism", dash=True), "vfx": None},
        {"slug": "21_keyV_kaleidoscope_end", "key": "V", "sub": "필살기", "category": "필살기", "skillId": "job.mirror-phantom.nine.v",
         "ko": "만화경 종막", "en": "Kaleidoscope Finale", "fps": 11.0, "hitFrame": 3, "peakFrame": 3, "desc": "필살기 게이지 100 소비. 분신 대낫과 프리즘 수정 빛기둥 대굴절 폭발.",
         "fn": c12_V_kaleidoscope, "vfx": v_v},
    ]
    cfg = {
        "slug": "12_causality_mage", "ko_title": "12 인과술사 (미러 팬텀)", "role": "캐스터",
        "weapon_desc": "Quality-5 본체 + 인과의 황금 시계 고리 & 수정 환영 대낫",
        "sandbox_desc": "수정 마법 3단, 환영 대낫/유리꽃/파쇄 낫, 거울의 재연·프리즘 배치(최대 2면)·만화경 종막을 테스트하세요.",
        "accent_rgb": (146, 238, 255), "preview_tag": "CausalityMage", "html_short": "causality-mage",
        "idle_main_off": (11, -3), "idle_off_off": (-10, -1),
        "idle_main_behind_on_front": False, "idle_off_in_front_on_front": False,
    }
    return export_character_package(cfg, assets, skills, vfx_specs)


if __name__ == "__main__":
    build_11_nebula_mage()
    build_12_causality_mage()
