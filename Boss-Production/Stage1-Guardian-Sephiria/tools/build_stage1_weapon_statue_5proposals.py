# -*- coding: utf-8 -*-
"""
Stage 1 Village Guardian (Card 6 / Proposal E) — Round 2: 5 "Village Statue" Relic Weapon Proposals
====================================================================================================
Instead of generic knight weapons, all 5 proposals are iconic Village-Monument / Guardian-Statue
relics tailored specifically to Stage 1 (마을의 수호자 · 성문 · 광장 · 수호핵):

  0. Original       — 석조 플랜지 돌봉 (기준안)
  1. 성문 대열쇠    — Colossal Town-Gate Key (성문 문지기 · 봉쇄 명령 컨셉)
  2. 마을 경종봉    — Sanctuary Belltower Hammer (마을 광장 경종 · 방패 공명 컨셉)
  3. 광장 석등봉    — Village Hearth Stone-Lantern Staff (마을 어귀 수호 성화대 컨셉)
  4. 경계 석비      — Runed Village Boundary Stele (마을 입구 침입자 경계 비석 컨셉)
  5. 광장 천구봉    — Plaza Sundial / Guardian-Core Scepter (1맵 광장 황금 나침반 + 수호핵 컨셉)

Strict rules:
  - 100% identical Card 6 armored body, helmet, pauldrons, greatshield, legs (0% body change)
  - 100% exact Card 6 21-color Party8 palette (0 extra colors!)
  - Clean FR & BR idle + raised overhead preview (zero stray leg/torso pixels)
"""
from __future__ import annotations

import base64
import hashlib
import io
import json
import math
import re
import subprocess
import sys
import tempfile
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont

TOOLS_DIR = Path(__file__).resolve().parent
STAGE1_DIR = TOOLS_DIR.parent
REPO_ROOT = STAGE1_DIR.parent.parent
sys.path.insert(0, str(TOOLS_DIR))

import build_stage1_party8_sandbox as bld
import boss_party8_engine as bpe
import build_stage1_weapon_5proposals as wbase

pat_mod = bld.pat_mod

OUT_DIR = STAGE1_DIR / "Proposals-Weapon-Round2-Statue"
NATIVE_OUT = OUT_DIR / "Native-96px"
ROOT_HTML = REPO_ROOT / "보스_1맵_무기_석상컨셉_5시안.html"

# Exact Card 6 21-color Party8 Palette
C_OUT      = wbase.C_OUT
C_OUT_SOFT = wbase.C_OUT_SOFT
C_VIO_DK   = wbase.C_VIO_DK
C_SLATE_DK = wbase.C_SLATE_DK
C_VIO_MD   = wbase.C_VIO_MD
C_VIO_HI   = wbase.C_VIO_HI
C_STONE_DK = wbase.C_STONE_DK
C_SLATE_MD = wbase.C_SLATE_MD
C_SLATE_LT = wbase.C_SLATE_LT
C_SILVER   = wbase.C_SILVER
C_GOLD_DK  = wbase.C_GOLD_DK
C_GOLD_SH  = wbase.C_GOLD_SH
C_GREY_LT  = wbase.C_GREY_LT
C_PEARL_SH = wbase.C_PEARL_SH
C_PEARL_MD = wbase.C_PEARL_MD
C_GOLD_MD  = wbase.C_GOLD_MD
C_GOLD_HI  = wbase.C_GOLD_HI
C_PEARL_HI = wbase.C_PEARL_HI
C_CREAM    = wbase.C_CREAM

STATUE_PROPOSALS = [
    {
        "id": "orig", "code": "기존", "ko": "석조 플랜지 돌봉 (원본)", "en": "Stone Flanged Mace",
        "tag": "현재 기준안", "accent": "#94a3b8",
        "desc": "현재 적용 중인 원형 6날 석조 철퇴. 비교 기준용.",
        "story": "기본 석상 무기",
    },
    {
        "id": "S1_gate_key", "code": "시안 1", "ko": "성문 대열쇠", "en": "Colossal Town-Gate Key",
        "tag": "문지기 · 봉쇄 정체성 1위", "accent": "#eabf63",
        "desc": "마을 성문을 여닫고 봉쇄하는 문지기 석상의 상징! 손잡이 뒤 성채 아치형 열쇠 고리와 끝부분 성벽 톱니 날(Key Bit)이 1초 만에 문지기 정체성을 전달합니다.",
        "story": "패턴 '성문 쇄도 · 봉쇄 명령'과 세계관 100% 직결",
    },
    {
        "id": "S2_village_bell", "code": "시안 2", "ko": "마을 경종봉", "en": "Sanctuary Bell-Hammer",
        "tag": "석상 · 광장 서사 최강", "accent": "#f59e0b",
        "desc": "마을 광장 종탑의 거대한 황금·청동 경종을 철봉 끝에 매단 수호 종봉. 종 안쪽의 묵직한 강철 종추(Clapper)까지 픽셀로 살아있는 독보적 실루엣!",
        "story": "내려찍을 때마다 광장에 경종이 울리는 '방패 공명 · 광장 내려찍기' 연출",
    },
    {
        "id": "S3_plaza_lantern", "code": "시안 3", "ko": "광장 석등봉", "en": "Village Hearth Stone-Lantern",
        "tag": "따뜻한 마을 수호신 느낌", "accent": "#fb923c",
        "desc": "마을 입구와 광장을 밝히던 팔각 돌 석등(성화대)을 그대로 뽑아 든 무기. 깎인 석조 등롱 창살 안에서 따뜻한 황금 수호 등불이 은은히 빛납니다.",
        "story": "어둠으로부터 마을을 지키는 수호 석상의 상징 + 강렬한 묵직함",
    },
    {
        "id": "S4_boundary_stele", "code": "시안 4", "ko": "경계 석비봉", "en": "Runed Village Boundary Stele",
        "tag": "진짜 '돌 석상' 느낌 1위", "accent": "#a78bfa",
        "desc": "마을 어귀에 세워져 있던 '침입자 경계 비석'을 황금 결속 띠로 묶어 쥔 거대 석비 무기. 비석 표면에 새겨진 황금 수호 룬과 보라 인장이 석상 감성을 극대화합니다.",
        "story": "'침입자 징벌 · 석편 낙하 · 직선 파쇄' — 경계를 넘은 자를 경계석으로 응징",
    },
    {
        "id": "S5_astral_sundial", "code": "시안 5", "ko": "광장 천구봉", "en": "Plaza Sundial / Core Scepter",
        "tag": "아스텔라 타이틀 · 수호핵 일체", "accent": "#c084fc",
        "desc": "1맵 마을 광장 바닥의 황금 나침반(해시계) 문양과 보스의 '수호핵(보라 코어)'을 교차 황금 고리 안에 담은 웅장한 광장 수호 의장봉.",
        "story": "1맵 바닥 문양 + '수호핵 과부하' 기믹 + Astella 별자리 세계관 완결",
    },
]


def draw_statue_weapon(proposal_id: str, is_front: bool) -> np.ndarray:
    """Rasterize crisp 96x96 pixel-art Village-Statue Relic weapon using ONLY exact 21 Card 6 colors."""
    H, W = 96, 96
    canvas = np.zeros((H, W, 4), dtype=np.uint8)

    tilt = 11.0 if proposal_id == "S2_village_bell" else (5.0 if proposal_id in ("S1_gate_key", "S4_boundary_stele", "S5_astral_sundial") else 3.0)
    ox, oy, ux, uy, vx, vy, _ = wbase._make_weapon_mapper(is_front, angle_tilt=tilt)

    yy, xx = np.mgrid[0:H, 0:W].astype(np.float64)
    dx = xx - ox
    dy = yy - oy
    U = dx * ux + dy * uy
    V = dx * vx + dy * vy

    def put(m: np.ndarray, col: tuple[int, int, int, int]):
        canvas[m] = col

    def paint_shaft(u0: float, u1: float, half_w: float = 1.35):
        m = (U >= u0) & (U <= u1) & (np.abs(V) <= half_w)
        put(m, C_SLATE_DK)
        put(m & (V <= 0.2), C_SLATE_MD)
        put(m & (V <= -0.55), C_SILVER)

    if proposal_id == "S1_gate_key":
        # 1. Ornate Citadel Key Bow (ring behind/above the fist: u = -11.5..-2.2, v = -5.5..+5.5!)
        # Hollow pierced golden ring with fortress crown notches + inner violet gem collar
        r_bow = np.hypot((U + 6.6) * 0.95, V)
        bow_ring = (r_bow <= 5.4) & (r_bow >= 2.7)
        # Three little castle crown studs along the back of the key bow
        bow_crown = (U >= -12.6) & (U <= -10.5) & (
            (np.abs(V) <= 1.2) | (np.abs(np.abs(V) - 3.3) <= 1.0)
        )
        bow_all = bow_ring | bow_crown
        put(bow_all, C_GOLD_DK)
        put(bow_all & (V <= 1.8), C_GOLD_MD)
        put(bow_all & (V <= -1.2), C_GOLD_HI)
        put(bow_all & (V <= -3.2) & (U <= -6.0), C_CREAM)

        # 2. Heavy iron-and-gold cylindrical key barrel shaft (u = -2.8..+26.0)
        paint_shaft(-2.8, 25.5, 1.55)
        # Twin golden decorative collars along the barrel
        for cu0, cu1 in [(4.2, 6.0), (12.8, 14.4)]:
            col_m = (U >= cu0) & (U <= cu1) & (np.abs(V) <= 2.3)
            put(col_m, C_GOLD_DK)
            put(col_m & (V <= 0.4), C_GOLD_MD)
            put(col_m & (V <= -0.8), C_GOLD_HI)

        # 3. Heavy Castle-Battlement Key Bit (teeth protruding outward on v < 0: u = 15.2..24.8, v = -10.6..-1.3!)
        bit_base = (U >= 15.2) & (U <= 24.8) & (V >= -6.2) & (V <= -1.3)
        # Three bold fortress-gate ward teeth extending out to v = -10.6 with crisp gaps between them!
        teeth = (V >= -10.6) & (V < -5.8) & (
            ((U >= 15.2) & (U <= 17.8)) |
            ((U >= 19.2) & (U <= 21.2)) |
            ((U >= 22.4) & (U <= 24.8))
        )
        # Crossbar linking outer teeth near tip for authentic antique sanctuary key silhouette!
        ward_bar = (U >= 15.2) & (U <= 24.8) & (V >= -8.8) & (V <= -7.4) & (
            (U <= 18.2) | (U >= 22.0)
        )
        bit_all = bit_base | teeth | ward_bar
        # Steel-and-gold layered key bit
        put(bit_all, C_GOLD_DK)
        put(bit_all & (U <= 22.8), C_GOLD_MD)
        put(bit_all & (V <= -4.5) & (U <= 22.5), C_GOLD_HI)
        put(bit_all & (V <= -8.4), C_CREAM)
        # Royal violet recessed keyhole slot in middle of key bit!
        bit_inlay = (U >= 17.0) & (U <= 23.0) & (V >= -5.0) & (V <= -2.4)
        put(bit_inlay, C_VIO_DK)
        put(bit_inlay & (U <= 20.5), C_VIO_HI)

        # 4. Blunted diamond fortress key nose tip (u = 24.8..28.0)
        nose = (U >= 24.6) & (U <= 28.0) & (np.abs(V) <= np.maximum(0.0, (28.2 - U) * 0.8))
        put(nose, C_GOLD_MD)
        put(nose & (V <= 0.0), C_CREAM)
        # Small counter-spur on inner side (v = +1.4..+4.2) for visual balance
        spur = (U >= 17.5) & (U <= 22.5) & (V >= 1.4) & (V <= 4.3) & (np.abs(U - 20.0) <= (4.6 - V) * 1.1)
        put(spur, C_SLATE_MD)
        put(spur & (U <= 20.2), C_PEARL_MD)

    elif proposal_id == "S2_village_bell":
        # 1. Carved stone-iron bell-staff handle (u = -2.4..+9.6) — gripped dead-center inside closed gauntlet fist!
        paint_shaft(-2.4, 9.6, 1.35)
        # Bell suspension yoke / crown mount (u = 8.2..11.2)
        yoke = (U >= 8.2) & (U <= 11.2) & (np.abs(V) <= 3.5)
        put(yoke, C_SLATE_DK)
        put(yoke & (V <= 0.5), C_SILVER)
        put(yoke & (V <= -1.2), C_PEARL_MD)
        # Royal violet rope/tassel collar around yoke
        knot = (U >= 6.8) & (U <= 8.6) & (np.abs(V) <= 2.1)
        put(knot, C_VIO_DK); put(knot & (V <= 0.2), C_VIO_HI)

        # 2. Iconic Flared Sanctuary Bronze-Gold Bell (u = 10.8..21.6)!
        t_b = np.clip((U - 10.8) / 10.8, 0.0, 1.0)
        half_bell = 3.8 + 1.4 * t_b + 3.4 * (t_b ** 2.4)
        bell = (U >= 10.8) & (U <= 21.6) & (np.abs(V) <= half_bell)

        put(bell, C_GOLD_DK)
        put(bell & (V <= half_bell * 0.45), C_GOLD_SH)
        put(bell & (V <= half_bell * 0.12), C_GOLD_MD)
        put(bell & (V <= -half_bell * 0.22), C_GOLD_HI)
        put(bell & (V <= -half_bell * 0.55) & (U <= 20.2), C_CREAM)

        band_top = bell & (U >= 12.8) & (U <= 14.4)
        band_bot = bell & (U >= 18.8) & (U <= 20.5)
        put(band_top, C_VIO_DK); put(band_top & (V <= 0.0), C_VIO_HI)
        put(band_bot, C_SLATE_DK); put(band_bot & (V <= 0.0), C_SILVER)
        lip = bell & (U >= 20.5) & (U <= 21.6)
        put(lip, C_GOLD_MD); put(lip & (V <= 0.5), C_GOLD_HI); put(lip & (V <= -2.5), C_CREAM)

        # 3. Dark hollow bell interior shadow + Heavy Steel Bell Clapper protruding from the mouth!
        mouth = (U >= 21.1) & (U <= 23.0) & (np.abs(V) <= 6.6) & (((U - 21.4) / 1.8) ** 2 + (V / 6.6) ** 2 <= 1.0)
        put(mouth, C_OUT_SOFT)
        put(mouth & (np.abs(V) <= 4.5), C_VIO_DK)
        clapper = np.hypot(U - 23.0, V) <= 2.3
        put(clapper, C_SLATE_DK)
        put(clapper & (V <= 0.4) & (U <= 23.4), C_PEARL_MD)
        put(clapper & (V <= -0.6) & (U <= 22.6), C_CREAM)

    elif proposal_id == "S3_plaza_lantern":
        # 1. Tall stone-iron lantern pole + golden base cap
        butt = (U >= -7.8) & (U <= -5.2) & (np.abs(V) <= 2.0)
        put(butt, C_GOLD_DK); put(butt & (V <= 0.0), C_GOLD_HI)
        paint_shaft(-5.4, 12.2, 1.35)
        # Carved stone base pedestal of the lantern (u = 11.2..14.0, v = -5.6..+5.6)
        base_ped = (U >= 11.2) & (U <= 13.9) & (np.abs(V) <= np.where(U >= 12.6, 5.8, 3.8))
        put(base_ped, C_SLATE_MD)
        put(base_ped & (V <= 0.5), C_PEARL_SH)
        put(base_ped & (V <= -2.2), C_PEARL_HI)
        put(base_ped & (U >= 12.8) & (U <= 13.6), C_GOLD_MD)

        # 2. Glowing Warm Golden Hearth Flame Core inside the Stone Lantern Chamber (u = 13.8..22.4, v = -4.6..+4.6)!
        chamber = (U >= 13.8) & (U <= 22.4) & (np.abs(V) <= 4.8)
        # Warm hearth glow gradient: bronze edge -> bright golden fire -> blazing cream center!
        put(chamber, C_GOLD_DK)
        put(chamber & (np.abs(V) <= 4.0) & (U >= 14.4) & (U <= 21.8), C_GOLD_MD)
        put(chamber & (np.abs(V) <= 3.0) & (U >= 15.0) & (U <= 21.0), C_GOLD_HI)
        # Dancing flame core inside lantern
        flame = (U >= 15.4) & (U <= 20.8) & (np.abs(V) <= np.maximum(0.0, 2.3 - (U - 17.5) * 0.35))
        put(flame, C_PEARL_HI)
        put(flame & (np.abs(V) <= 1.4) & (U >= 16.2) & (U <= 19.6), C_CREAM)

        # 3. Carved Stone Cage Pillars (outer left/right + center vertical stone mullions framing the light!)
        bars = chamber & (
            (np.abs(V) >= 3.6) |
            (np.abs(V) <= 0.75)
        )
        put(bars, C_SLATE_DK)
        put(bars & (V <= 0.0), C_SLATE_MD)
        put(bars & (V <= -3.7), C_PEARL_MD)
        # Horizontal stone lattice ring across middle of lantern window
        mid_bar = chamber & (U >= 17.6) & (U <= 18.8) & (np.abs(V) <= 4.8)
        put(mid_bar, C_SLATE_DK)
        put(mid_bar & (V <= 0.0), C_SILVER)

        # 4. Pagoda / Village-Tower Stepped Stone Roof + Crenellated Eaves + Golden Finial (u = 22.2..28.5)!
        eaves = (U >= 22.2) & (U <= 24.4) & (np.abs(V) <= 7.2)
        roof_mid = (U >= 24.2) & (U <= 26.6) & (np.abs(V) <= np.maximum(0.0, 6.2 - (U - 24.2) * 1.6))
        finial = (U >= 26.2) & (U <= 28.8) & (np.abs(V) <= np.maximum(0.0, (28.9 - U) * 0.75))
        put(eaves, C_SLATE_MD); put(eaves & (V <= 0.5), C_PEARL_MD); put(eaves & (V <= -3.0), C_PEARL_HI)
        put(eaves & (U >= 22.2) & (U <= 23.0), C_GOLD_MD)
        put(roof_mid, C_VIO_DK); put(roof_mid & (V <= 0.2), C_VIO_HI); put(roof_mid & (V <= -1.8), C_SILVER)
        put(finial, C_GOLD_MD); put(finial & (V <= 0.0), C_CREAM)

    elif proposal_id == "S4_boundary_stele":
        # 1. Bound handle stub + golden pommel behind fist (u = -6.0..+6.5)
        pom = (U >= -6.0) & (U <= -2.5) & (np.abs(V) <= 2.1)
        put(pom, C_GOLD_DK); put(pom & (V <= 0.0), C_GOLD_HI)
        paint_shaft(-2.8, 7.2, 1.5)

        # 2. Heavy Carved Village Boundary Stele / Obelisk Slab (u = 6.2..28.4)!
        # Wide monumental stone tablet with stepped shoulders & chiseled gabled roof top (like a village shrine stone!)
        half_st = np.where(
            U < 9.5,
            3.0 + (U - 6.2) * 0.85,
            np.where(
                U <= 22.5,
                5.8 + (U - 9.5) * 0.06,
                np.maximum(0.0, 6.58 * (28.6 - U) / 6.1),
            ),
        )
        stele = (U >= 6.2) & (U <= 28.6) & (np.abs(V) <= half_st)

        # Authentic chiseled stone slab shading (bright beveled outer edge, carved face, deep inner shadow)
        put(stele, C_STONE_DK)
        put(stele & (V <= half_st * 0.62), C_SLATE_MD)
        put(stele & (V <= half_st * 0.22), C_GREY_LT)
        put(stele & (V <= -half_st * 0.25), C_PEARL_MD)
        put(stele & (V <= -half_st * 0.68), C_PEARL_HI)
        put(stele & (V <= -half_st * 0.82) & (U <= 25.0), C_CREAM)

        # Recessed royal-violet tablet face panel inside the stone border!
        tablet = stele & (U >= 10.2) & (U <= 23.0) & (np.abs(V) <= 3.7)
        put(tablet, C_SLATE_DK)
        put(tablet & (U >= 11.2) & (U <= 22.0) & (np.abs(V) <= 2.9), C_VIO_DK)
        put(tablet & (U >= 11.5) & (U <= 21.2) & (V <= 0.8) & (np.abs(V) <= 2.7), C_VIO_MD)

        # Glowing Golden Carved Guardian Runes / Village Seal inscribed on the stone tablet!
        # Vertical spine + 3 crossbars (classic guardian ward inscription!)
        rune_spine = tablet & (U >= 12.2) & (U <= 21.2) & (np.abs(V) <= 0.72)
        rune_bars = tablet & (
            ((U >= 13.4) & (U <= 14.5) & (np.abs(V) <= 2.2)) |
            ((U >= 16.4) & (U <= 17.5) & (np.abs(V) <= 2.4)) |
            ((U >= 19.4) & (U <= 20.5) & (np.abs(V) <= 1.7))
        )
        put(rune_spine | rune_bars, C_GOLD_MD)
        put((rune_spine | rune_bars) & (V <= 0.4), C_GOLD_HI)
        put(tablet & (U >= 16.3) & (U <= 17.6) & (np.abs(V) <= 0.8), C_CREAM)

        # Twin forged iron-and-gold binding straps holding the broken boundary stone onto the handle!
        strap1 = stele & (U >= 8.2) & (U <= 10.2)
        strap2 = stele & (U >= 22.2) & (U <= 23.8)
        put(strap1 | strap2, C_GOLD_DK)
        put((strap1 | strap2) & (V <= 1.2), C_GOLD_MD)
        put((strap1 | strap2) & (V <= -1.6), C_GOLD_HI)

    elif proposal_id == "S5_astral_sundial":
        # 1. Regal ceremonial stone-silver scepter shaft + pommel (u = -7.5..+14.0)
        pom = (np.abs(U + 6.5) + np.abs(V)) <= 2.4
        put(pom, C_GOLD_DK); put(pom & (V <= 0.0), C_GOLD_HI)
        paint_shaft(-5.0, 14.0, 1.35)
        grip = (U >= -3.8) & (U <= 2.5) & (np.abs(V) <= 1.45)
        put(grip, C_VIO_DK); put(grip & (V <= 0.0), C_VIO_HI)
        # Golden chalice collar supporting the astrolabe ring
        chalice = (U >= 11.4) & (U <= 14.4) & (np.abs(V) <= np.where(U >= 13.0, 3.6, 2.2))
        put(chalice, C_GOLD_DK); put(chalice & (V <= 0.5), C_GOLD_MD); put(chalice & (V <= -1.0), C_GOLD_HI)

        # 2. Iconic Stage-1 Plaza Golden Compass / Astrolabe Ring (center u = 20.6, v = 0, R = 7.0)!
        cu, cv = 20.6, 0.0
        dist = np.hypot(U - cu, V - cv)
        # Pierced outer golden astrolabe ring (R = 5.1..7.2) with crisp empty space inside!
        outer_ring = (dist >= 5.1) & (dist <= 7.2)
        # 4 Cardinal Compass Star Points (matching Stage 1 Plaza floor mosaic!)
        card_u = (np.abs(V) <= np.maximum(0.0, 2.2 - np.abs(U - cu - 7.0) * 0.65)) & (U >= cu + 5.8) & (U <= cu + 10.2)
        card_l = (np.abs(U - cu) <= np.maximum(0.0, 2.1 - np.abs(V + 7.0) * 0.65)) & (V <= -5.8) & (V >= -9.8)
        card_r = (np.abs(U - cu) <= np.maximum(0.0, 2.1 - np.abs(V - 7.0) * 0.65)) & (V >= 5.8) & (V <= 9.8)
        # Inner diagonal cross spokes holding the Guardian Core
        spokes = (dist <= 5.5) & ((np.abs((U - cu) - (V - cv)) <= 0.85) | (np.abs((U - cu) + (V - cv)) <= 0.85))

        put(spokes, C_SLATE_MD)
        put(spokes & (V <= 0.2), C_PEARL_MD)

        gold_all = outer_ring | card_u | card_l | card_r
        put(gold_all, C_GOLD_DK)
        put(gold_all & (V <= 2.8), C_GOLD_MD)
        put(gold_all & (V <= -0.8), C_GOLD_HI)
        put(gold_all & ((V <= -4.5) | (U >= cu + 7.6)), C_CREAM)

        # 3. Luminous Royal-Violet Guardian Core (수호핵!) suspended in the center of the compass ring!
        core_d = np.abs(U - cu) + np.abs(V - cv)
        core = core_d <= 3.3
        put(core, C_VIO_DK)
        put(core & (core_d <= 2.4), C_VIO_HI)
        put(core & (core_d <= 1.5) & (V <= 0.4), C_PEARL_MD)
        put(core & (core_d <= 0.9), C_CREAM)

    canvas = bld.ensure_1px_outline(canvas, col=C_OUT)
    return canvas


def compose_statue_variant(base_im: Image.Image, proposal_id: str, is_front: bool) -> Image.Image:
    if proposal_id == "orig":
        return base_im.copy()
    body_no_wpn, fist_ov = wbase.strip_old_weapon(base_im, is_front)
    wpn = draw_statue_weapon(proposal_id, is_front)
    out = pat_mod.composite_over(body_no_wpn, wpn)
    out = pat_mod.composite_over(out, fist_ov)
    # Paint crisp curled armored gauntlet fingers tightly wrapping OVER the shaft at the palm center!
    fim = Image.fromarray(out, "RGBA")
    fd = ImageDraw.Draw(fim)
    if is_front:
        # Closed armored fingers wrapping over handle at x=28..31, y=61..63
        fd.rectangle([28, 61, 31, 63], fill=C_PEARL_MD)
        fd.line([(28, 61), (30, 61)], fill=C_CREAM)
        fd.point((28, 63), fill=C_SILVER); fd.point((31, 63), fill=C_SLATE_DK)
        fd.line([(28, 64), (31, 64)], fill=C_OUT)
    else:
        # Back-of-hand armored gauntlet fist wrapping firmly over handle at x=64..67, y=62..64
        fd.rectangle([64, 62, 67, 64], fill=C_PEARL_MD)
        fd.line([(65, 62), (66, 62)], fill=C_CREAM)
        fd.point((67, 63), fill=C_SILVER); fd.point((67, 64), fill=C_SLATE_MD)
        fd.line([(64, 65), (67, 65)], fill=C_OUT)
    out = np.array(fim)
    out = bld.ensure_1px_outline(out, col=C_OUT)
    return Image.fromarray(out, "RGBA")


def build_raised_statue_preview(base_fr: Image.Image, base_br: Image.Image, proposal_id: str) -> tuple[Image.Image, Image.Image]:
    def build_var_rig(base_im: Image.Image, is_front: bool):
        rig = bld.build_card6_rig(base_im, is_front)
        if proposal_id == "orig":
            return rig
        old_mace = rig["mace"].copy()
        H, W = old_mace.shape[:2]
        if is_front:
            cut_m = pat_mod.poly_mask((H, W), [(10, 62), (26, 62), (28, 65), (32, 65), (32, 88), (10, 88)])
            fist_m = (old_mace[:, :, 3] >= 128) & pat_mod.poly_mask((H, W), [(25, 56), (34, 56), (34, 65), (24, 65)])
        else:
            cut_m = pat_mod.poly_mask((H, W), [(64, 66), (70, 65), (72, 63), (88, 63), (88, 88), (64, 88)])
            fist_m = (old_mace[:, :, 3] >= 128) & pat_mod.poly_mask((H, W), [(63, 57), (73, 57), (73, 66), (63, 66)])
        arm_only = old_mace.copy()
        arm_only[cut_m] = 0
        fist_ov = np.zeros_like(old_mace)
        fist_ov[fist_m] = old_mace[fist_m]

        wpn = draw_statue_weapon(proposal_id, is_front)
        mace_arr = pat_mod.composite_over(arm_only, wpn)
        mace_arr = pat_mod.composite_over(mace_arr, fist_ov)
        mace_arr = pat_mod.remove_small_components(mace_arr, 12)
        mace_core = pat_mod.strip_outer_dark_outline(mace_arr)
        mace_core = pat_mod.fill_1px_shear_cracks(pat_mod.remove_small_components(mace_core, 12))
        rig["mace"] = mace_arr
        rig["mace_core"] = mace_core
        return rig

    r_fr = build_var_rig(base_fr, True)
    r_br = build_var_rig(base_br, False)
    ang = 114.0 if proposal_id in ("S1_gate_key", "S5_astral_sundial") else 118.0
    fr_up = bld.render_card6_body(r_fr, 0, 0, -2, 0, 2, -3, -10, 0, -3, mace_rot_override=+ang)
    br_up = bld.render_card6_body(r_br, 0, 0, -2, 0, -2, -3, -10, 0, -3, mace_rot_override=-ang)
    return Image.fromarray(fr_up, "RGBA"), Image.fromarray(br_up, "RGBA")


def build_contact_sheet(variants: list[dict], out_path: Path):
    f_title = wbase.load_font(22)
    f_card  = wbase.load_font(16)
    f_sub   = wbase.load_font(12)

    S = 3
    cw, ch = 96 * S, 96 * S
    pad = 16
    card_w = cw * 2 + pad * 3
    card_h = ch + 92 + 128 * 2 + 20
    cols, rows = 3, 2
    W = pad + cols * (card_w + pad)
    H = 74 + rows * (card_h + pad) + pad

    sheet = Image.new("RGBA", (W, H), (22, 19, 31, 255))
    d = ImageDraw.Draw(sheet)
    d.text((pad, 16), "Astella Stage 1 마을의 수호자 — '마을 수호 석상' 컨셉 무기 5시안 (2차 · 본체 100% 동일 · 21색)", fill=(248, 224, 140, 255), font=f_title)
    d.text((pad, 46), "일반 기사 무기가 아닌 '마을 광장·성문·석상 유물' 컨셉  |  상단: FR/BR 3×  ·  하단: 스킬 거상 2×", fill=(180, 174, 200, 255), font=f_sub)

    for idx, v in enumerate(variants):
        pr = v["prop"]
        c = idx % cols
        r = idx // cols
        x0 = pad + c * (card_w + pad)
        y0 = 74 + r * (card_h + pad)
        acc = pr["accent"]
        d.rounded_rectangle([x0, y0, x0 + card_w, y0 + card_h], radius=12, fill=(32, 28, 44, 255), outline=acc, width=2)
        d.text((x0 + 14, y0 + 10), f"[{pr['code']}] {pr['ko']}", fill=(255, 245, 220, 255), font=f_card)
        d.text((x0 + 14, y0 + 34), f"{pr['en']}  ·  {pr['tag']}", fill=acc, font=f_sub)
        d.text((x0 + 14, y0 + 52), pr["story"], fill=(195, 190, 212, 255), font=f_sub)

        fy = y0 + 76
        for bi, (lbl, im) in enumerate([("FR 정면 3×", v["fr"]), ("BR 후면 3×", v["br"])]):
            bx = x0 + pad + bi * (cw + pad)
            d.rounded_rectangle([bx, fy, bx + cw, fy + ch], radius=8, fill=(40, 36, 54, 255), outline=(64, 58, 84, 255))
            sheet.alpha_composite(im.resize((cw, ch), Image.Resampling.NEAREST), (bx, fy))
            d.text((bx + 8, fy + 6), lbl, fill=(210, 205, 225, 255), font=f_sub)

        ry = fy + ch + 12
        rw = 256
        for bi, (lbl, im) in enumerate([("스킬 거상 FR 2×", v["fr_up"]), ("스킬 거상 BR 2×", v["br_up"])]):
            bx = x0 + pad + 16 + bi * (cw + pad)
            d.rounded_rectangle([bx, ry, bx + rw, ry + rw], radius=8, fill=(36, 32, 48, 255), outline=(58, 52, 76, 255))
            sheet.alpha_composite(im.resize((rw, rw), Image.Resampling.NEAREST), (bx, ry))
            d.text((bx + 8, ry + 6), lbl, fill=(234, 191, 99, 255), font=f_sub)

    out_path.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out_path, "PNG")
    return out_path


def build_gallery_html(variants: list[dict], out_html: Path, root_copy: Path):
    map_b64 = ""
    if bpe.STAGE1_MAP.exists():
        mp = Image.open(bpe.STAGE1_MAP).convert("RGBA")
        crop = mp.crop((200, 60, 740, 420)).resize((360, 240), Image.Resampling.NEAREST)
        map_b64 = wbase.img_to_b64(crop)

    payload = []
    for v in variants:
        pr = v["prop"]
        payload.append({
            "id": pr["id"], "code": pr["code"], "ko": pr["ko"], "en": pr["en"],
            "tag": pr["tag"], "accent": pr["accent"], "desc": pr["desc"], "story": pr["story"],
            "colors": v["colors"],
            "fr": wbase.img_to_b64(v["fr"]),
            "br": wbase.img_to_b64(v["br"]),
            "fr_up": wbase.img_to_b64(v["fr_up"]),
            "br_up": wbase.img_to_b64(v["br_up"]),
        })

    data_json = json.dumps({"items": payload, "mapBg": map_b64}, ensure_ascii=False)
    html = f"""<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>Astella — 마을을 지키는 석상 · 유물 무기 5시안 (2차)</title>
<style>
  :root {{
    --bg: #15121f; --card: #211d30; --panel: #29243b; --line: #3c3554;
    --text: #f3effa; --muted: #a9a1be; --gold: #eabf63;
  }}
  * {{ box-sizing: border-box; }}
  body {{
    margin: 0; padding: 18px; background: var(--bg); color: var(--text);
    font-family: "Malgun Gothic", "Apple SD Gothic Neo", sans-serif;
  }}
  .wrap {{ max-width: 1380px; margin: 0 auto; }}
  h1 {{ margin: 0 0 6px; font-size: 21px; color: var(--gold); }}
  .sub {{ margin: 0 0 14px; font-size: 13px; color: var(--muted); line-height: 1.5; }}
  .toolbar {{
    display: flex; flex-wrap: wrap; gap: 8px; align-items: center;
    background: var(--card); border: 1px solid var(--line); border-radius: 10px;
    padding: 10px 12px; margin-bottom: 16px;
  }}
  .lbl {{ font-size: 12px; color: var(--muted); margin-right: 4px; }}
  .btn {{
    border: 1px solid var(--line); background: var(--panel); color: var(--text);
    padding: 6px 11px; border-radius: 7px; cursor: pointer; font-size: 12px; font-weight: 700;
  }}
  .btn.active {{ background: #3b3158; border-color: var(--gold); color: var(--gold); }}
  .grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(380px, 1fr)); gap: 14px; }}
  .card {{
    background: var(--card); border: 1px solid var(--line); border-radius: 12px;
    padding: 14px; display: flex; flex-direction: column; gap: 10px;
  }}
  .card-head {{ display: flex; justify-content: space-between; align-items: flex-start; gap: 8px; }}
  .title {{ font-size: 16px; font-weight: 800; color: #fff8e6; }}
  .en {{ font-size: 11px; color: var(--muted); margin-top: 2px; }}
  .badge {{
    font-size: 11px; font-weight: 800; padding: 3px 8px; border-radius: 999px;
    border: 1px solid currentColor; white-space: nowrap;
  }}
  .stage-row {{ display: grid; grid-template-columns: 1fr 1fr; gap: 10px; }}
  .stage-box {{
    position: relative; border-radius: 9px; border: 1px solid var(--line);
    background: #231f33; overflow: hidden; display: flex; flex-direction: column; align-items: center;
    padding: 8px 4px 6px;
  }}
  .stage-box.white {{ background: #ffffff; }}
  .stage-box.map {{ background-size: cover; background-position: center; }}
  .stage-lbl {{
    position: absolute; top: 6px; left: 8px; font-size: 10px; font-weight: 700;
    padding: 2px 6px; border-radius: 5px; background: rgba(20,17,30,0.78); color: #e9e4f5;
  }}
  canvas {{ image-rendering: pixelated; image-rendering: crisp-edges; }}
  .desc {{ font-size: 12px; color: #ddd6ec; line-height: 1.5; }}
  .fit {{ font-size: 11px; color: var(--gold); background: rgba(234,191,99,0.09); padding: 6px 9px; border-radius: 7px; border: 1px solid rgba(234,191,99,0.25); }}
  .meta {{ font-size: 11px; color: var(--muted); display: flex; justify-content: space-between; }}
  @media (max-width: 600px) {{ body {{ padding: 10px; }} .grid {{ grid-template-columns: 1fr; }} }}
</style>
</head>
<body>
<div class="wrap">
  <h1>Astella — '마을을 지키는 석상' 컨셉 무기 5시안 (2차)</h1>
  <p class="sub">
    흔한 중세 기사 무기(검·도끼·망치) 대신, <strong>마을 성문·광장 종탑·석등·경계 석비·광장 해시계(수호핵)</strong> 등
    '마을을 지키는 석상'만이 들 법한 상징적 유물 5종으로 재구성했습니다. (본체·21색 팔레트 100% 동일)
  </p>

  <div class="toolbar">
    <span class="lbl">포즈:</span>
    <button class="btn active" data-pose="anim">대기 ↔ 거상 전환</button>
    <button class="btn" data-pose="idle">기본 자세 고정</button>
    <button class="btn" data-pose="raise">스킬 거상 고정</button>
    <span class="lbl" style="margin-left:8px;">배율:</span>
    <button class="btn" data-zoom="2">2×</button>
    <button class="btn active" data-zoom="3">3×</button>
    <span class="lbl" style="margin-left:8px;">배경:</span>
    <button class="btn active" data-bg="dark">어둠</button>
    <button class="btn" data-bg="map">실제 1맵</button>
    <button class="btn" data-bg="white">흰 배경</button>
  </div>

  <div class="grid" id="grid"></div>
</div>

<script>
const DATA = {data_json};
const state = {{ pose: "anim", zoom: 3, bg: "dark" }};
const imgs = {{}};
const canvases = [];

function loadImg(src) {{
  return new Promise((res) => {{ const im = new Image(); im.onload = () => res(im); im.src = src; }});
}}

function buildCards() {{
  const grid = document.getElementById("grid");
  grid.innerHTML = "";
  canvases.length = 0;
  DATA.items.forEach((it) => {{
    const card = document.createElement("div");
    card.className = "card";
    card.style.borderColor = it.id === "orig" ? "#474162" : it.accent + "88";
    card.innerHTML = `
      <div class="card-head">
        <div>
          <div class="title">[${{it.code}}] ${{it.ko}}</div>
          <div class="en">${{it.en}}</div>
        </div>
        <span class="badge" style="color:${{it.accent}}">${{it.tag}}</span>
      </div>
      <div class="stage-row">
        <div class="stage-box" data-box="1">
          <span class="stage-lbl">FR 정면</span>
          <canvas width="240" height="240"></canvas>
        </div>
        <div class="stage-box" data-box="1">
          <span class="stage-lbl">BR 후면</span>
          <canvas width="240" height="240"></canvas>
        </div>
      </div>
      <div class="desc">${{it.desc}}</div>
      <div class="fit">세계관 연결: ${{it.story}}</div>
      <div class="meta">
        <span>팔레트: ${{it.colors}}색 (Party8 원색 100%)</span>
        <span>본체 변경: 0% (무기 전용 교체)</span>
      </div>
    `;
    grid.appendChild(card);
    const cs = card.querySelectorAll("canvas");
    canvases.push({{ id: it.id, frC: cs[0], brC: cs[1] }});
  }});
  applyBg();
}}

function applyBg() {{
  document.querySelectorAll("[data-box]").forEach((el) => {{
    el.classList.remove("white", "map");
    el.style.backgroundImage = "";
    if (state.bg === "white") el.classList.add("white");
    else if (state.bg === "map" && DATA.mapBg) {{
      el.classList.add("map");
      el.style.backgroundImage = `url(${{DATA.mapBg}})`;
    }}
  }});
}}

function drawFrame(t) {{
  const phase = (t % 2400) < 1300 ? "idle" : "raise";
  const curPose = state.pose === "anim" ? phase : state.pose;
  const bob = curPose === "idle" ? Math.round(Math.sin(t / 280) * 1) : 0;
  const z = state.zoom;
  canvases.forEach((row) => {{
    const set = imgs[row.id];
    if (!set) return;
    [[row.frC, curPose === "idle" ? set.fr : set.fr_up],
     [row.brC, curPose === "idle" ? set.br : set.br_up]].forEach(([cv, im]) => {{
      const sz = 240;
      if (cv.width !== sz || cv.height !== sz) {{ cv.width = sz; cv.height = sz; }}
      const ctx = cv.getContext("2d");
      ctx.imageSmoothingEnabled = false;
      ctx.clearRect(0, 0, sz, sz);
      if (curPose === "idle") {{
        const s = z === 3 ? 2.5 : 2.0;
        const dw = Math.round(96 * s), dh = Math.round(96 * s);
        const ox = Math.round((sz - dw) / 2), oy = Math.round((sz - dh) / 2) + bob * 2;
        ctx.drawImage(im, ox, oy, dw, dh);
      }} else {{
        const s = z === 3 ? 2.0 : 1.75;
        const dw = Math.round(128 * s), dh = Math.round(128 * s);
        const ox = Math.round((sz - dw) / 2), oy = Math.round((sz - dh) / 2) - 4;
        ctx.drawImage(im, ox, oy, dw, dh);
      }}
    }});
  }});
  requestAnimationFrame(drawFrame);
}}

document.querySelectorAll("[data-pose]").forEach((b) => {{
  b.onclick = () => {{
    state.pose = b.dataset.pose;
    document.querySelectorAll("[data-pose]").forEach(x => x.classList.toggle("active", x === b));
  }};
}});
document.querySelectorAll("[data-zoom]").forEach((b) => {{
  b.onclick = () => {{
    state.zoom = Number(b.dataset.zoom);
    document.querySelectorAll("[data-zoom]").forEach(x => x.classList.toggle("active", x === b));
  }};
}});
document.querySelectorAll("[data-bg]").forEach((b) => {{
  b.onclick = () => {{
    state.bg = b.dataset.bg;
    document.querySelectorAll("[data-bg]").forEach(x => x.classList.toggle("active", x === b));
    applyBg();
  }};
}});

async function boot() {{
  buildCards();
  await Promise.all(DATA.items.map(async (it) => {{
    imgs[it.id] = {{
      fr: await loadImg(it.fr),
      br: await loadImg(it.br),
      fr_up: await loadImg(it.fr_up),
      br_up: await loadImg(it.br_up),
    }};
  }}));
  requestAnimationFrame(drawFrame);
}}
boot();
</script>
</body>
</html>"""

    out_html.parent.mkdir(parents=True, exist_ok=True)
    out_html.write_text(html, encoding="utf-8")
    root_copy.write_text(html, encoding="utf-8")

    m = re.search(r"<script>(.*)</script>", html, re.S)
    assert m, "Missing script tag"
    tmp_js = Path(tempfile.gettempdir()) / "stage1_weapon_statue_5proposals_check.js"
    tmp_js.write_text(m.group(1), encoding="utf-8")
    res = subprocess.run(["node", "--check", str(tmp_js)], capture_output=True, text=True)
    assert res.returncode == 0, f"node --check failed: {res.stderr}"
    return out_html.stat().st_size / 1024.0


def main():
    print("=== Stage 1 Guardian — Round 2: 5 Village-Statue Relic Weapons ===")
    base_fr = Image.open(bld.BASE_NATIVE / "01_normal_front_right.png").convert("RGBA")
    base_br = Image.open(bld.BASE_NATIVE / "01_normal_back_right.png").convert("RGBA")
    base_arr_fr = np.array(base_fr)
    base_arr_br = np.array(base_br)
    base_palette = set(map(tuple, base_arr_fr[base_arr_fr[:, :, 3] >= 128, :3])) | set(map(tuple, base_arr_br[base_arr_br[:, :, 3] >= 128, :3]))

    NATIVE_OUT.mkdir(parents=True, exist_ok=True)
    variants = []
    for pr in STATUE_PROPOSALS:
        pid = pr["id"]
        v_fr = compose_statue_variant(base_fr, pid, is_front=True)
        v_br = compose_statue_variant(base_br, pid, is_front=False)
        v_fr.save(NATIVE_OUT / f"{pid}_front_right.png", "PNG")
        v_br.save(NATIVE_OUT / f"{pid}_back_right.png", "PNG")
        fr_up, br_up = build_raised_statue_preview(base_fr, base_br, pid)

        a_fr = np.array(v_fr)
        a_br = np.array(v_br)
        cols = set(map(tuple, a_fr[a_fr[:, :, 3] >= 128, :3])) | set(map(tuple, a_br[a_br[:, :, 3] >= 128, :3]))
        extra = cols - base_palette
        assert not extra, f"{pid} has non-Card6 colors: {extra}"

        variants.append({
            "prop": pr, "fr": v_fr, "br": v_br, "fr_up": fr_up, "br_up": br_up, "colors": len(cols),
        })
        print(f"  [OK] {pr['code']:5s} {pid:18s} ({pr['ko']}) -> colors={len(cols)}/21 (0 extra)")

    preview_path = OUT_DIR / "Preview-Stage1-Weapon-Statue-5Proposals.png"
    build_contact_sheet(variants, preview_path)
    print(f"  [PREVIEW PNG OK] {preview_path}")

    kb = build_gallery_html(variants, OUT_DIR / "index.html", ROOT_HTML)
    h1 = hashlib.sha256((OUT_DIR / "index.html").read_bytes()).hexdigest()
    h2 = hashlib.sha256(ROOT_HTML.read_bytes()).hexdigest()
    assert h1 == h2
    print(f"  [GALLERY HTML OK] {ROOT_HTML} ({kb:.1f} KB, SHA256={h1[:12]}, node --check PASS)")
    print("=== DONE ===")


if __name__ == "__main__":
    main()
