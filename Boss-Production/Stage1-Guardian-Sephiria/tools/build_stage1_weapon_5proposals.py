# -*- coding: utf-8 -*-
"""
Stage 1 Village Guardian (Card 6 / Proposal E) — 5 Weapon-Only Design Proposals
=============================================================================
Keeps 100% of the approved Card 6 armored body, helmet, crenellated pauldrons,
greatshield, legs, and exact 21-color Party8 palette pixel-for-pixel identical,
swapping ONLY the right-hand weapon across 5 distinct silhouettes (FR & BR):

  0. Original — 석조 플랜지 돌봉 (Flanged Stone Mace, Baseline)
  A. 성채 대망치 (Fortress Siege Warhammer)
  B. 수호자 할버드 (Royal Sentinel Halberd)
  C. 심판의 대검 (Bastion Relic Greatsword)
  D. 금장 파성 석주봉 (Gilded Pillar Maul)
  E. 성채 사슬철퇴 (Crowned Chain Flail)

Outputs:
  Boss-Production/Stage1-Guardian-Sephiria/Proposals-Weapon-5Designs/
    - Native-96px/  (FR + BR native 96x96 PNGs for Orig + A..E)
    - Preview-Stage1-Weapon-5Proposals.png  (3x comparison sheet: FR + BR + Raised)
    - index.html    (Interactive mobile-friendly gallery with live Idle & Raise motion!)
  보스_1맵_무기_5시안_비교갤러리.html (identical root copy)
"""
from __future__ import annotations

import base64
import hashlib
import io
import json
import math
import subprocess
import sys
import tempfile
import re
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageOps

TOOLS_DIR = Path(__file__).resolve().parent
STAGE1_DIR = TOOLS_DIR.parent
REPO_ROOT = STAGE1_DIR.parent.parent
sys.path.insert(0, str(TOOLS_DIR))

import build_stage1_party8_sandbox as bld
import boss_party8_engine as bpe
pat_mod = bld.pat_mod

OUT_DIR = STAGE1_DIR / "Proposals-Weapon-5Designs"
NATIVE_OUT = OUT_DIR / "Native-96px"
ROOT_HTML = REPO_ROOT / "보스_1맵_무기_5시안_비교갤러리.html"

# Exact Card 6 21-color Party8 Palette (0% drift!)
C_OUT      = (33, 27, 43, 255)     # #211b2b crisp 1px outline
C_OUT_SOFT = (47, 40, 62, 255)     # #2f283e inner dark crease
C_VIO_DK   = (56, 49, 92, 255)     # #38315c deep royal violet
C_SLATE_DK = (73, 62, 84, 255)     # #493e54 deep cool slate
C_VIO_MD   = (79, 70, 110, 255)    # #4f466e mid violet
C_VIO_HI   = (83, 72, 124, 255)    # #53487c vivid royal violet
C_STONE_DK = (107, 94, 111, 255)   # #6b5e6f cool stone crease
C_SLATE_MD = (109, 103, 128, 255)  # #6d6780 slate mid
C_SLATE_LT = (119, 113, 143, 255)  # #77718f lavender-slate
C_SILVER   = (137, 131, 158, 255)  # #89839e cool lavender-silver
C_GOLD_DK  = (156, 115, 93, 255)   # #9c735d shaded gold-bronze
C_GOLD_SH  = (172, 141, 123, 255)  # #ac8d7b warm antique gold
C_GREY_LT  = (175, 162, 165, 255)  # #afa2a5 pale lavender-grey
C_PEARL_SH = (191, 182, 186, 255)  # #bfb6ba bright silver-lavender
C_PEARL_MD = (221, 213, 208, 255)  # #ddd5d0 pearl armor plate
C_GOLD_MD  = (230, 184, 90, 255)   # #e6b85a celestial gold mid
C_GOLD_HI  = (234, 191, 99, 255)   # #eabf63 bright celestial gold
C_PEARL_HI = (237, 229, 214, 255)  # #ede5d6 warm pearl highlight
C_CREAM    = (251, 245, 233, 255)  # #fbf5e9 crisp specular white

PROPOSALS = [
    {
        "id": "orig", "code": "기존", "ko": "석조 플랜지 돌봉 (원본)", "en": "Stone Flanged Mace",
        "tag": "현재 기준안", "accent": "#94a3b8",
        "desc": "현재 적용 중인 원형 6날 석조 철퇴. 묵직한 석상 컨셉에 충실한 기본 실루엣.",
        "fit": "내려찍기 · 석편 낙하 중심의 묵직한 타격감",
    },
    {
        "id": "A_warhammer", "code": "시안 A", "ko": "성채 대망치", "en": "Fortress Siege Warhammer",
        "tag": "갑옷 통일감 최강", "accent": "#eabf63",
        "desc": "견갑·대방패의 성가퀴(성벽 요철) 문양을 그대로 옮긴 사각 성탑형 워해머 + 금장 띠 + 후면 파갑 피크.",
        "fit": "광장 내려찍기·침입자 징벌·직선 파쇄의 묵직한 파괴력 극대화",
    },
    {
        "id": "B_halberd", "code": "시안 B", "ko": "수호자 할버드", "en": "Royal Sentinel Halberd",
        "tag": "리치 · 휩쓸기 특화", "accent": "#a78bfa",
        "desc": "은백 초승달 도끼날 + 상단 창끝 + 후면 갈고리가 결합된 근위 거신용 장병기.",
        "fit": "돌봉 휩쓸기(180° 반면 베기)·직선 파쇄·평타의 넓은 리치와 날카로운 가독성",
    },
    {
        "id": "C_greatsword", "code": "시안 C", "ko": "심판의 대검", "en": "Bastion Relic Greatsword",
        "tag": "정통 수호기사 왕도", "accent": "#f59e0b",
        "desc": "성채 뿔 형태의 황금 십자 코등이와 깊은 보라 혈조(풀러)를 새긴 육중한 은철 대검.",
        "fit": "정통 기사단 수호자 위엄 · 베기/내려찍기 양쪽 모두 깔끔한 실루엣",
    },
    {
        "id": "D_pillar_maul", "code": "시안 D", "ko": "금장 파성 석주봉", "en": "Gilded Pillar Maul",
        "tag": "돌봉 고급 업그레이드", "accent": "#fb923c",
        "desc": "신전 팔각 석조 기둥을 3중 황금 띠와 강철 징으로 동여맨 듯한 거대 파성추.",
        "fit": "기존 돌봉 정체성을 유지하면서 고급감·위압감·직선 파쇄 존재감 대폭 강화",
    },
    {
        "id": "E_chain_flail", "code": "시안 E", "ko": "성채 사슬철퇴", "en": "Crowned Chain Flail",
        "tag": "실루엣 차별화 1위", "accent": "#f472b6",
        "desc": "금장 자루 끝에 강철 사슬 3마디로 연결된 황금 십자띠 + 6방향 강철 가시 철구.",
        "fit": "다른 보스들과 완전히 차별화되는 파격적 실루엣 · 회전 휩쓸기 임팩트 최강",
    },
]


def strip_old_weapon(base_im: Image.Image, is_front: bool) -> tuple[np.ndarray, np.ndarray]:
    """
    Remove ONLY the old stone mace shaft & head below/outside the gauntlet fist,
    returning (body_without_weapon, fist_overlay_mask_arr) so the new weapon handle
    passes cleanly BEHIND the gripping gauntlet fingers!
    """
    arr = np.array(base_im.convert("RGBA"))
    H, W = arr.shape[:2]
    a = arr[:, :, 3] >= 128

    if is_front:
        # Remove ALL old mace head + dark shaft pixels right below/left of the bright silver gauntlet knuckles!
        # (Bright gauntlet fingers sit at x=27..33, y=60..62; old dark shaft stub hung at x=27..32, y=63..68)
        weapon_cut = pat_mod.poly_mask((H, W), [
            (2, 60), (26, 60), (27, 63), (33, 63), (33, 67), (31, 70), (30, 88), (2, 88),
        ])
        # ONLY the bright armored gauntlet cuff & curled fingers (y=57..62) composite OVER the weapon shaft!
        fist_m = a & pat_mod.poly_mask((H, W), [
            (27, 57), (34, 57), (34, 62), (31, 63), (27, 62),
        ]) & (~weapon_cut)
    else:
        # BR bright pearl-silver gauntlet fist sits at x=64..67, y=61..64; old handle exited at y>=65 & x>=68!
        weapon_cut = pat_mod.poly_mask((H, W), [
            (64, 65), (68, 65), (68, 61), (92, 61), (92, 88), (64, 88),
        ])
        fist_m = a & pat_mod.poly_mask((H, W), [
            (63, 58), (68, 58), (68, 64), (63, 64),
        ]) & (~weapon_cut)

    body = arr.copy()
    body[weapon_cut] = 0
    # Restore clean 1px outline on exposed bottom edge of fist/leg if cut touched it
    body = bld.ensure_1px_outline(pat_mod.remove_small_components(body, 12))

    fist_ov = np.zeros_like(arr)
    fist_ov[fist_m] = arr[fist_m]
    return body, fist_ov


def _make_weapon_mapper(is_front: bool, angle_tilt: float = 0.0):
    """
    Create local-to-pixel mapper (u, v) -> (x, y) centered at gauntlet grip.
      u > 0 : forward down along the weapon toward the head
      u < 0 : backward up behind the fist (pommel/butt end)
      v < 0 : outer side (away from legs, left on FR, right on BR)
      v > 0 : inner side (toward legs, right on FR, left on BR)
    """
    if is_front:
        ox, oy = 29.0, 62.5
        ang = math.radians(119.5 + angle_tilt)  # down-left
        ux, uy = math.cos(ang), math.sin(ang)
        # Outer side = left/up-left (-uy, +ux) -> wait: for ang=120° (ux=-0.5, uy=+0.866):
        # (+uy, -ux) = (+0.866, +0.5) points RIGHT-DOWN (inner toward legs!) -> so v>0 = inner, v<0 = outer!
        vx, vy = uy, -ux
    else:
        ox, oy = 65.8, 63.5
        ang = math.radians(60.5 - angle_tilt)   # down-right (mirror of 119.5°)
        ux, uy = math.cos(ang), math.sin(ang)
        # For ang=60° (ux=+0.5, uy=+0.866):
        # (-uy, +ux) = (-0.866, +0.5) points LEFT-DOWN (inner toward legs!) -> v>0 = inner, v<0 = outer!
        vx, vy = -uy, ux

    def to_xy(u: float, v: float) -> tuple[float, float]:
        return (ox + u * ux + v * vx, oy + u * uy + v * vy)

    return ox, oy, ux, uy, vx, vy, to_xy


def draw_weapon_pixel_art(proposal_id: str, is_front: bool) -> np.ndarray:
    """
    Rasterize crisp pixel-art weapon onto 96x96 RGBA canvas using exact 21-color palette
    with directional top-left lighting and crisp 1px #211b2b outline!
    """
    H, W = 96, 96
    canvas = np.zeros((H, W, 4), dtype=np.uint8)

    # Slight outward angle adjustment for long weapons so they never clip y >= 85
    tilt = 6.0 if proposal_id in ("B_halberd", "C_greatsword") else (4.0 if proposal_id == "D_pillar_maul" else 2.0)
    ox, oy, ux, uy, vx, vy, to_xy = _make_weapon_mapper(is_front, angle_tilt=tilt)

    # Evaluate per-pixel in local (u, v) coordinates for razor-sharp pixel bevels & zero polygon gaps!
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float64)
    dx = xx - ox
    dy = yy - oy
    U = dx * ux + dy * uy
    V = dx * vx + dy * vy

    def set_mask(m: np.ndarray, col: tuple[int, int, int, int]):
        canvas[m] = col

    # Helper for shaft shading (v < 0 is outer/top-lit edge, v > 0 is inner/shadow edge)
    def paint_shaft(u0: float, u1: float, half_w: float = 1.25):
        m = (U >= u0) & (U <= u1) & (np.abs(V) <= half_w)
        set_mask(m, C_SLATE_DK)
        set_mask(m & (V <= 0.15), C_SLATE_MD)
        set_mask(m & (V <= -0.55), C_SILVER)

    if proposal_id == "A_warhammer":
        # 1. Pommel behind fist (u = -6.5..-2.5)
        pom = (U >= -6.5) & (U <= -2.5) & (np.abs(V) <= 2.2) & (np.abs(U + 4.5) + np.abs(V) <= 3.4)
        set_mask(pom, C_GOLD_DK)
        set_mask(pom & (V <= 0.2), C_GOLD_MD)
        set_mask(pom & (V <= -0.8) & (U <= -4.0), C_GOLD_HI)

        # 2. Heavy iron shaft + golden collar rings
        paint_shaft(-3.0, 14.0, 1.35)
        ring1 = (U >= 7.5) & (U <= 9.2) & (np.abs(V) <= 1.85)
        set_mask(ring1, C_GOLD_DK)
        set_mask(ring1 & (V <= 0.3), C_GOLD_MD)
        set_mask(ring1 & (V <= -0.6), C_GOLD_HI)

        # 3. Massive Fortress Siege Warhammer Head (u = 13..24.5, v = -8.5..+7.5)
        # Main crenellated block (outer face at v = -8.5..-6.5 has castle battlements!)
        head_core = (U >= 13.0) & (U <= 24.5) & (V >= -7.2) & (V <= 5.8)
        # Outer crenellated strike face (3 heavy battlements along u!)
        crenel = (V >= -9.3) & (V < -7.0) & (
            ((U >= 13.0) & (U <= 15.8)) |
            ((U >= 17.5) & (U <= 20.3)) |
            ((U >= 22.0) & (U <= 24.5))
        )
        # Rear armor-piercing beak spike (v = +5.5..+9.5, tapering toward tip at u = 18.8)
        beak = (V >= 5.5) & (V <= 9.6) & (np.abs(U - 18.8 - (V - 5.5) * 0.25) <= (9.8 - V) * 0.72)

        # Base stone-steel body
        set_mask(head_core, C_SLATE_MD)
        set_mask(head_core & (U <= 19.5), C_PEARL_SH)
        set_mask(head_core & (V <= -2.0) & (U <= 21.0), C_PEARL_MD)
        set_mask(head_core & (V <= -4.5) & (U <= 19.0), C_PEARL_HI)
        set_mask(head_core & (U >= 22.0), C_SLATE_DK)
        set_mask(head_core & (V >= 3.2), C_SLATE_DK)

        # Battlements specular strike face
        set_mask(crenel, C_PEARL_MD)
        set_mask(crenel & (U <= 21.0), C_PEARL_HI)
        set_mask(crenel & (V <= -8.2), C_CREAM)

        # Royal violet fortress emblem inset + golden frame bands!
        vio_band = (U >= 15.8) & (U <= 21.8) & (V >= -3.8) & (V <= 2.4)
        gold_frame = (U >= 14.7) & (U <= 22.9) & (V >= -5.0) & (V <= 3.6) & (~vio_band)
        set_mask(gold_frame, C_GOLD_DK)
        set_mask(gold_frame & (V <= 0.5), C_GOLD_MD)
        set_mask(gold_frame & (V <= -2.5) & (U <= 20.5), C_GOLD_HI)
        set_mask(vio_band, C_VIO_DK)
        set_mask(vio_band & (V <= 0.5) & (U <= 20.2), C_VIO_HI)
        # Tiny gold cross pip at center of hammer face
        cross_pip = (U >= 18.0) & (U <= 19.6) & (V >= -1.2) & (V <= 0.4)
        set_mask(cross_pip, C_GOLD_HI)

        # Rear beak shading
        set_mask(beak, C_SLATE_DK)
        set_mask(beak & (U <= 19.4), C_SILVER)
        set_mask(beak & (U <= 18.5) & (V >= 6.8), C_PEARL_MD)

        # Top finial spike protruding past hammer top (u = 24.5..27.0)
        finial = (U >= 24.3) & (U <= 27.4) & (np.abs(V + 0.8) <= (27.6 - U) * 0.75)
        set_mask(finial, C_GOLD_MD)
        set_mask(finial & (V <= -0.8), C_GOLD_HI)

    elif proposal_id == "B_halberd":
        # 1. Long polearm butt with violet grip wrap + golden endcap
        paint_shaft(-9.0, 21.0, 1.15)
        wrap = (U >= -7.0) & (U <= -2.8) & (np.abs(V) <= 1.45)
        set_mask(wrap, C_VIO_DK)
        set_mask(wrap & (V <= 0.0), C_VIO_HI)
        butt = (U >= -9.8) & (U <= -7.2) & (np.abs(V) <= 1.8)
        set_mask(butt, C_GOLD_DK)
        set_mask(butt & (V <= 0.0), C_GOLD_HI)

        # 2. Golden mounting socket collar (u = 11.5..18.5)
        sock = (U >= 11.5) & (U <= 18.5) & (np.abs(V) <= 2.15)
        set_mask(sock, C_GOLD_DK)
        set_mask(sock & (V <= 0.4), C_GOLD_MD)
        set_mask(sock & (V <= -0.8), C_GOLD_HI)

        # 3. Broad Crescent Sentinel Axe Blade (outer side v = -11.8..-1.5, u = 10.5..24.2)
        # Outer arc centered around (u=17.4, v=+1.5), radius ~12.8; inner cutouts top & bottom!
        r_outer = np.hypot((U - 17.4) * 1.45, V - 1.2)
        cut_top = np.hypot((U - 10.2) * 1.1, V + 4.8) < 4.2
        cut_bot = np.hypot((U - 24.4) * 1.1, V + 4.8) < 4.0
        axe = (V <= -1.2) & (V >= -11.6) & (U >= 10.5) & (U <= 24.2) & (r_outer <= 12.7) & (~cut_top) & (~cut_bot)

        # Layered metallic blade bevel: violet fuller -> steel body -> bright razor edge!
        set_mask(axe, C_SLATE_MD)
        set_mask(axe & (r_outer >= 7.8), C_PEARL_SH)
        set_mask(axe & (r_outer >= 9.6), C_PEARL_MD)
        set_mask(axe & (r_outer >= 10.9), C_PEARL_HI)
        set_mask(axe & (r_outer >= 11.6) & (U <= 21.5), C_CREAM)
        # Violet royal inlay near socket
        axe_inlay = axe & (r_outer >= 4.2) & (r_outer <= 7.2) & (U >= 13.8) & (U <= 20.6)
        set_mask(axe_inlay, C_VIO_DK)
        set_mask(axe_inlay & (U <= 18.2), C_VIO_HI)
        # Gold trim rim along inlay
        axe_gold = axe & (r_outer >= 7.1) & (r_outer <= 8.1) & (U >= 13.2) & (U <= 21.2)
        set_mask(axe_gold, C_GOLD_MD)

        # 4. Rear armor-piercing hook (inner side v = +1.5..+7.5, u = 13.5..19.2)
        hook = (V >= 1.4) & (V <= 7.6) & (np.abs(U - (15.5 + (V - 1.4) * 0.45)) <= (8.0 - V) * 0.48)
        set_mask(hook, C_SLATE_DK)
        set_mask(hook & (U <= 16.5 + (V - 1.4) * 0.35), C_SILVER)
        set_mask(hook & (V >= 5.2), C_PEARL_MD)

        # 5. Tall diamond spearhead tip (u = 18.5..29.2)
        half_spear = np.where(U <= 21.5, 1.3 + (U - 18.5) * 0.45, np.maximum(0.0, 2.65 * (29.2 - U) / 7.7))
        spear = (U >= 18.5) & (U <= 29.2) & (np.abs(V) <= half_spear)
        set_mask(spear, C_SLATE_MD)
        set_mask(spear & (V <= 0.4), C_PEARL_MD)
        set_mask(spear & (V <= -0.35), C_CREAM)

    elif proposal_id == "C_greatsword":
        # 1. Violet wrapped grip + golden diamond pommel behind fist (u = -8.5..-2.0)
        paint_shaft(-6.0, 3.0, 1.25)
        grip = (U >= -5.5) & (U <= -1.8) & (np.abs(V) <= 1.35)
        set_mask(grip, C_VIO_DK)
        set_mask(grip & (V <= 0.0), C_VIO_HI)
        pom = (np.abs(U + 7.2) * 0.95 + np.abs(V)) <= 2.7
        set_mask(pom, C_GOLD_DK)
        set_mask(pom & (V <= 0.2), C_GOLD_MD)
        set_mask(pom & (V <= -0.7), C_GOLD_HI)
        set_mask((np.abs(U + 7.2) <= 0.9) & (np.abs(V) <= 0.9), C_VIO_HI)

        # 2. Crenellated Golden Bastion Crossguard (outer v = -7.8, inner v = +6.2 so it never clips thigh armor!)
        u_guard_c = 3.6 + np.abs(V) * 0.22
        guard = (V >= -7.8) & (V <= 6.2) & (np.abs(U - u_guard_c) <= np.where(np.abs(V) <= 3.0, 2.0, 1.55))
        # Castle horn tips at ends of crossguard
        guard_tips = (((V >= -8.2) & (V <= -6.2)) | ((V >= 4.8) & (V <= 6.5))) & (U >= 4.2) & (U <= 7.0)
        g_all = guard | guard_tips
        set_mask(g_all, C_GOLD_DK)
        set_mask(g_all & (V <= 2.5), C_GOLD_MD)
        set_mask(g_all & ((V <= -1.5) | (U <= u_guard_c - 0.3)), C_GOLD_HI)
        set_mask(g_all & (V <= -5.0) & (U <= 5.0), C_CREAM)
        # Royal violet shield gem at crossguard center
        gem = (U >= 2.6) & (U <= 5.2) & (np.abs(V) <= 1.7)
        set_mask(gem, C_VIO_DK)
        set_mask(gem & (V <= 0.3), C_VIO_HI)

        # 3. Broad Knightly Greatsword Blade (u = 5.2..29.2)
        # Slightly wider ricasso, bold broad blade (half-w = 3.8..3.3), clean diamond tip (u = 22.8..29.2)
        half_bw = np.where(
            U <= 22.8,
            3.95 - (U - 5.2) * 0.035,
            np.maximum(0.0, 3.35 * (29.2 - U) / 6.4),
        )
        blade = (U >= 5.2) & (U <= 29.2) & (np.abs(V) <= half_bw)
        # Right (shadow) half vs Left (bright) half bevel!
        set_mask(blade, C_SLATE_LT)
        set_mask(blade & (V >= 1.5), C_SLATE_MD)
        set_mask(blade & (V <= 0.3), C_PEARL_MD)
        set_mask(blade & (V <= -1.5), C_PEARL_HI)
        set_mask(blade & (V <= -2.35), C_CREAM)
        # Deep royal violet fuller channel running down center of blade!
        fuller = blade & (U >= 6.2) & (U <= 21.5) & (np.abs(V) <= 1.05)
        set_mask(fuller, C_VIO_DK)
        set_mask(fuller & (V <= 0.0), C_VIO_HI)
        # Gold collar rune bar near ricasso
        ric_gold = blade & (U >= 6.0) & (U <= 7.2) & (np.abs(V) <= 3.6)
        set_mask(ric_gold, C_GOLD_MD)
        set_mask(ric_gold & (V <= 0.0), C_GOLD_HI)

    elif proposal_id == "D_pillar_maul":
        # 1. Pommel + short heavy shaft (u = -6.0..+8.0)
        pom = (U >= -6.2) & (U <= -2.5) & (np.abs(V) <= 2.3)
        set_mask(pom, C_GOLD_DK)
        set_mask(pom & (V <= 0.0), C_GOLD_HI)
        paint_shaft(-2.8, 8.5, 1.45)

        # 2. Tapered Octagonal Temple-Pillar Stone Maul (u = 7.5..26.5)
        # Flared width from 2.4 -> 6.2 with beveled flat impact cap!
        half_pw = np.where(
            U <= 23.8,
            2.4 + (U - 7.5) * 0.235,
            np.maximum(0.0, 6.23 - (U - 23.8) * 1.45),
        )
        pillar = (U >= 7.5) & (U <= 26.8) & (np.abs(V) <= half_pw)

        # Octagonal multi-facet stone shading (bright top-outer facet, mid center, dark inner shadow!)
        set_mask(pillar, C_SLATE_MD)
        set_mask(pillar & (V <= half_pw * 0.55), C_SILVER)
        set_mask(pillar & (V <= half_pw * 0.12), C_GREY_LT)
        set_mask(pillar & (V <= -half_pw * 0.25), C_PEARL_MD)
        set_mask(pillar & (V <= -half_pw * 0.62), C_PEARL_HI)
        set_mask(pillar & (V >= half_pw * 0.68), C_SLATE_DK)

        # Recessed royal violet fluted stone channels between gold bands!
        flute = pillar & (np.abs(V) <= 1.2) & (
            ((U >= 11.8) & (U <= 16.5)) | ((U >= 19.2) & (U <= 22.8))
        )
        set_mask(flute, C_VIO_DK)
        set_mask(flute & (V <= 0.1), C_VIO_HI)

        # Triple Gilded Fortress Iron Bands + Iron Studs protruding on sides!
        bands = pillar & (
            ((U >= 9.0) & (U <= 11.2)) |
            ((U >= 16.8) & (U <= 18.8)) |
            ((U >= 22.8) & (U <= 25.0))
        )
        set_mask(bands, C_GOLD_DK)
        set_mask(bands & (V <= half_pw * 0.35), C_GOLD_MD)
        set_mask(bands & (V <= -half_pw * 0.25), C_GOLD_HI)
        set_mask(bands & (V <= -half_pw * 0.65), C_CREAM)

        # Protruding forged steel studs along the two outer edges!
        for su, sv_off in [(13.5, 4.4), (17.8, 5.6), (21.2, 6.4), (24.0, 6.8)]:
            for sgn_v in (-1.0, 1.0):
                stud = (np.hypot(U - su, V - sgn_v * sv_off) <= 1.45)
                set_mask(stud, C_SLATE_DK if sgn_v > 0 else C_PEARL_MD)
                if sgn_v < 0:
                    set_mask(stud & (U <= su), C_CREAM)
        # Crown spike on flat top
        cap_sp = (U >= 25.5) & (U <= 28.4) & (np.abs(V) <= (28.5 - U) * 0.72)
        set_mask(cap_sp, C_GOLD_MD)
        set_mask(cap_sp & (V <= 0.0), C_CREAM)

    elif proposal_id == "E_chain_flail":
        # 1. Compact gilded war-handle (u = -5.5..+11.0)
        pom = (U >= -5.8) & (U <= -2.4) & (np.abs(V) <= 2.1)
        set_mask(pom, C_GOLD_DK)
        set_mask(pom & (V <= 0.0), C_GOLD_HI)
        paint_shaft(-2.6, 9.2, 1.35)
        grip = (U >= -2.2) & (U <= 2.5) & (np.abs(V) <= 1.45)
        set_mask(grip, C_VIO_DK)
        set_mask(grip & (V <= 0.0), C_VIO_HI)
        # Golden chain-anchor crown at end of handle (u = 8.5..11.2)
        collar = (U >= 8.4) & (U <= 11.2) & (np.abs(V) <= 2.2)
        set_mask(collar, C_GOLD_DK)
        set_mask(collar & (V <= 0.3), C_GOLD_MD)
        set_mask(collar & (V <= -0.8), C_GOLD_HI)

        # 2. Taut Forged Steel Chain Links (u = 11.0..17.6, alternating thick/ring links!)
        for lu, rw, rh in [(12.2, 1.8, 1.7), (14.4, 1.7, 1.2), (16.4, 1.8, 1.7)]:
            ring_out = ((U - lu) / rw) ** 2 + (V / rh) ** 2 <= 1.0
            ring_in  = ((U - lu) / (rw * 0.42)) ** 2 + (V / (rh * 0.38)) ** 2 <= 1.0
            link = ring_out & (~ring_in if rh > 1.4 else True)
            set_mask(link, C_SLATE_DK)
            set_mask(link & (V <= 0.3), C_SILVER)
            set_mask(link & (V <= -0.5), C_PEARL_HI)

        # 3. Crowned Spiked Iron Flail Sphere (center u = 22.0, v = 0.0, radius = 5.4)
        cu, cv, r_ball = 22.0, 0.0, 5.4
        dist = np.hypot(U - cu, V - cv)
        ball = dist <= r_ball

        # 6 Forged Steel Spikes radiating from the sphere!
        for k in range(6):
            sa = math.radians(k * 60.0 + 30.0)
            su, sv = math.cos(sa), math.sin(sa)
            pu, pv = -sv, su
            along = (U - cu) * su + (V - cv) * sv
            perp = np.abs((U - cu) * pu + (V - cv) * pv)
            spike = (along >= r_ball - 1.2) & (along <= r_ball + 3.7) & (perp <= (r_ball + 3.9 - along) * 0.44)
            set_mask(spike, C_SLATE_MD)
            set_mask(spike & (((U - cu) * pu + (V - cv) * pv) <= 0.3), C_PEARL_MD)
            set_mask(spike & (along >= r_ball + 1.4), C_CREAM)

        # Spherical shading on iron ball (lit from upper-outer side u<cu, v<cv)
        set_mask(ball, C_VIO_DK)
        set_mask(ball & (dist <= r_ball - 0.6) & ((U - cu) * 0.4 + (V - cv) * 0.8 <= 2.4), C_SLATE_DK)
        set_mask(ball & (np.hypot(U - (cu - 1.4), V - (cv - 1.6)) <= 4.3), C_SLATE_MD)
        set_mask(ball & (np.hypot(U - (cu - 1.8), V - (cv - 2.0)) <= 2.9), C_SILVER)
        set_mask(ball & (np.hypot(U - (cu - 2.2), V - (cv - 2.2)) <= 1.5), C_PEARL_HI)

        # Golden Cross Straps wrapping around the iron sphere!
        strap = ball & ((np.abs(U - cu) <= 1.05) | (np.abs(V - cv) <= 1.05))
        set_mask(strap, C_GOLD_DK)
        set_mask(strap & ((V - cv) <= 1.2) & ((U - cu) <= 2.0), C_GOLD_MD)
        set_mask(strap & ((V - cv) <= -0.6) & ((U - cu) <= 0.8), C_GOLD_HI)
        # Center bright rivet on ball
        set_mask(ball & (dist <= 1.15), C_CREAM)

    # Seal crisp 1px #211b2b outline around the entire pixel-art weapon
    canvas = bld.ensure_1px_outline(canvas, col=C_OUT)
    return canvas


def compose_weapon_variant(base_im: Image.Image, proposal_id: str, is_front: bool) -> Image.Image:
    if proposal_id == "orig":
        return base_im.copy()
    body_no_wpn, fist_ov = strip_old_weapon(base_im, is_front)
    wpn = draw_weapon_pixel_art(proposal_id, is_front)
    # Composite: body -> new weapon -> gripping gauntlet hand OVER weapon shaft!
    out = pat_mod.composite_over(body_no_wpn, wpn)
    out = pat_mod.composite_over(out, fist_ov)
    out = bld.ensure_1px_outline(out, col=C_OUT)
    return Image.fromarray(out, "RGBA")


def build_raised_preview(base_fr: Image.Image, base_br: Image.Image, proposal_id: str) -> tuple[Image.Image, Image.Image]:
    """Render raised-overhead pose (like FallingStone F3) cleanly with ZERO stray weapon pixels in legs/torso!"""
    def build_var_rig(base_im: Image.Image, is_front: bool):
        rig = bld.build_card6_rig(base_im, is_front)
        if proposal_id == "orig":
            return rig
        # Strip old mace shaft+head ONLY from rig["mace"], then composite the new weapon onto the armored arm+fist!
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

        wpn = draw_weapon_pixel_art(proposal_id, is_front)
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
    ang = 114.0 if proposal_id in ("B_halberd", "C_greatsword", "E_chain_flail") else 120.0
    fr_up = bld.render_card6_body(r_fr, 0, 0, -2, 0, 2, -3, -10, 0, -3, mace_rot_override=+ang)
    br_up = bld.render_card6_body(r_br, 0, 0, -2, 0, -2, -3, -10, 0, -3, mace_rot_override=-ang)
    return Image.fromarray(fr_up, "RGBA"), Image.fromarray(br_up, "RGBA")


def img_to_b64(im: Image.Image) -> str:
    buf = io.BytesIO()
    im.save(buf, format="PNG")
    return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode("ascii")


def load_font(size: int):
    for p in (r"C:\Windows\Fonts\malgunbd.ttf", r"C:\Windows\Fonts\malgun.ttf", r"C:\Windows\Fonts\arialbd.ttf"):
        if Path(p).exists():
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def build_contact_sheet(variants: list[dict], out_path: Path):
    """Build crisp 3x contact sheet: 6 cards (Orig + A..E) showing FR Idle, BR Idle, and FR Raised!"""
    f_title = load_font(22)
    f_card  = load_font(16)
    f_sub   = load_font(12)

    S = 3
    cw, ch = 96 * S, 96 * S   # 288x288
    pad = 16
    card_w = cw * 2 + pad * 3  # FR + BR side by side (624px) -> 3 cols x 2 rows = 1920px wide!
    card_h = ch + 92 + 128 * 2 + 20  # FR+BR (288) + Raised FR/BR (256) + header!
    cols, rows = 3, 2
    W = pad + cols * (card_w + pad)
    H = 74 + rows * (card_h + pad) + pad

    sheet = Image.new("RGBA", (W, H), (22, 19, 31, 255))
    d = ImageDraw.Draw(sheet)
    d.text((pad, 16), "Astella Stage 1 마을의 수호자 — 무기 교체 5시안 비교 (6번 시안 E · 본체 100% 동일 · 21색 규격)", fill=(248, 224, 140, 255), font=f_title)
    d.text((pad, 46), "상단: 정면(FR) & 후면(BR) 기본 자세 3×  |  하단: 무기 거상(스킬 준비) 정면 & 후면 2×", fill=(180, 174, 200, 255), font=f_sub)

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
        d.text((x0 + 14, y0 + 52), pr["desc"][:46] + ("…" if len(pr["desc"]) > 46 else ""), fill=(195, 190, 212, 255), font=f_sub)

        # Top row: FR 3x + BR 3x
        fy = y0 + 76
        for bi, (lbl, im) in enumerate([("FR 정면 3×", v["fr"]), ("BR 후면 3×", v["br"])]):
            bx = x0 + pad + bi * (cw + pad)
            d.rounded_rectangle([bx, fy, bx + cw, fy + ch], radius=8, fill=(40, 36, 54, 255), outline=(64, 58, 84, 255))
            sheet.alpha_composite(im.resize((cw, ch), Image.Resampling.NEAREST), (bx, fy))
            d.text((bx + 8, fy + 6), lbl, fill=(210, 205, 225, 255), font=f_sub)

        # Bottom row: Raised FR 2x + Raised BR 2x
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
    # Load Stage 1 plaza background snippet if present
    map_b64 = ""
    if bpe.STAGE1_MAP.exists():
        mp = Image.open(bpe.STAGE1_MAP).convert("RGBA")
        crop = mp.crop((200, 60, 740, 420)).resize((360, 240), Image.Resampling.NEAREST)
        map_b64 = img_to_b64(crop)

    payload = []
    for v in variants:
        pr = v["prop"]
        payload.append({
            "id": pr["id"], "code": pr["code"], "ko": pr["ko"], "en": pr["en"],
            "tag": pr["tag"], "accent": pr["accent"], "desc": pr["desc"], "fit": pr["fit"],
            "colors": v["colors"],
            "fr": img_to_b64(v["fr"]),
            "br": img_to_b64(v["br"]),
            "fr_up": img_to_b64(v["fr_up"]),
            "br_up": img_to_b64(v["br_up"]),
        })

    data_json = json.dumps({"items": payload, "mapBg": map_b64}, ensure_ascii=False)
    html = f"""<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>Astella — Stage 1 마을의 수호자 무기 교체 5시안 비교 갤러리</title>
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
  .grid {{
    display: grid; grid-template-columns: repeat(auto-fit, minmax(380px, 1fr)); gap: 14px;
  }}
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
  @media (max-width: 600px) {{
    body {{ padding: 10px; }}
    .grid {{ grid-template-columns: 1fr; }}
  }}
</style>
</head>
<body>
<div class="wrap">
  <h1>Astella — Stage 1 마을의 수호자 · 무기 교체 5시안 비교</h1>
  <p class="sub">
    6번 시안 E 본체(투구·견갑·대방패·갑옷·21색 팔레트)는 <strong>100% 픽셀 단위 동일 유지</strong>하고, <strong>오른손 무기만 5가지 방향</strong>으로 교체했습니다.
    기본 자세와 스킬 거상(들어올리기) 동작을 실시간으로 비교해 보세요.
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
          <canvas width="288" height="288"></canvas>
        </div>
        <div class="stage-box" data-box="1">
          <span class="stage-lbl">BR 후면</span>
          <canvas width="288" height="288"></canvas>
        </div>
      </div>
      <div class="desc">${{it.desc}}</div>
      <div class="fit">패턴 궁합: ${{it.fit}}</div>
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
  const dim = curPose === "idle" ? 96 * z : 128 * (z === 3 ? 2 : 2);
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

    # Validate JS syntax with node --check
    m = re.search(r"<script>(.*)</script>", html, re.S)
    assert m, "Missing script tag"
    tmp_js = Path(tempfile.gettempdir()) / "stage1_weapon_5proposals_check.js"
    tmp_js.write_text(m.group(1), encoding="utf-8")
    res = subprocess.run(["node", "--check", str(tmp_js)], capture_output=True, text=True)
    assert res.returncode == 0, f"node --check failed: {res.stderr}"
    return out_html.stat().st_size / 1024.0


def main():
    print("=== Stage 1 Guardian — 5 Weapon-Only Design Proposals ===")
    base_fr = Image.open(bld.BASE_NATIVE / "01_normal_front_right.png").convert("RGBA")
    base_br = Image.open(bld.BASE_NATIVE / "01_normal_back_right.png").convert("RGBA")
    base_arr_fr = np.array(base_fr)
    base_arr_br = np.array(base_br)
    base_palette = set(map(tuple, base_arr_fr[base_arr_fr[:, :, 3] >= 128, :3])) | set(map(tuple, base_arr_br[base_arr_br[:, :, 3] >= 128, :3]))

    NATIVE_OUT.mkdir(parents=True, exist_ok=True)
    variants = []
    for pr in PROPOSALS:
        pid = pr["id"]
        v_fr = compose_weapon_variant(base_fr, pid, is_front=True)
        v_br = compose_weapon_variant(base_br, pid, is_front=False)
        v_fr.save(NATIVE_OUT / f"{pid}_front_right.png", "PNG")
        v_br.save(NATIVE_OUT / f"{pid}_back_right.png", "PNG")
        fr_up, br_up = build_raised_preview(base_fr, base_br, pid)

        # Verify 100% exact palette compliance (0 extra colors outside Card 6's 21 colors!)
        a_fr = np.array(v_fr)
        a_br = np.array(v_br)
        cols = set(map(tuple, a_fr[a_fr[:, :, 3] >= 128, :3])) | set(map(tuple, a_br[a_br[:, :, 3] >= 128, :3]))
        extra = cols - base_palette
        assert not extra, f"{pid} has non-Card6 colors: {extra}"

        variants.append({
            "prop": pr, "fr": v_fr, "br": v_br, "fr_up": fr_up, "br_up": br_up, "colors": len(cols),
        })
        print(f"  [OK] {pr['code']:5s} {pid:14s} ({pr['ko']}) -> colors={len(cols)}/21 (0 extra)")

    preview_path = OUT_DIR / "Preview-Stage1-Weapon-5Proposals.png"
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
