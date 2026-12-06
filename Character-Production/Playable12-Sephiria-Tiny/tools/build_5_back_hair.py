"""
Build 5 Distinct BACK-VIEW HAIR COMPOSITIONS (뒷태 머리카락 5가지 스타일) on top of the approved
Tier-5 Front Hair Quality (Hair-5Qualities/05_master_full_detail)!
Leaves all existing main 12-character assets untouched; outputs strictly into Hair-Back-5Styles/.

5 Back-View Hair Compositions (compared directly against Row 0 = current Tier-5 flat back hair):
  1. A라인 V컷 웨이브 — 네모 벽 탈피! 어깨·망토가 양옆으로 살짝 보이며 중앙으로 우아하게 모이는 V컷 웨이브 끝단
  2. 양갈래 트윈 웨이브 — 뒷머리가 양옆 두 갈래로 풍성하게 갈라져 중앙 등 카라/리본/망토 장식이 살짝 드러나는 구성
  3. 대각선 3/4 바람 흩날림 — 후면 우/좌 대각선 시선에 맞춰 S곡선으로 자연스럽게 바람에 흩날리는 웨이브 흐름
  4. 3단 계단식 볼륨 컬 — 정수리 천사링 → 목선 잘록한 허리 → 풍성한 3단 물결 컬 레이어로 입체감 극대화
  5. 직업별 맞춤 시그니처 뒷머리 — 수호(프린세스 웨이브+별리본), 창기사(C컬 단발+견갑), 망치(양갈래 땋은머리+베레 리본),
     음유(꽃리본 단발), 용창(투톤 용꼬리 웨이브), 성운(반투명 별빛 베일+금 다이아 추)
"""
from __future__ import annotations

import base64
import io
import json
import shutil
import sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont

TOOLS_DIR = Path(__file__).resolve().parent
if str(TOOLS_DIR) not in sys.path:
    sys.path.insert(0, str(TOOLS_DIR))

import build_sephiria_12 as base12
import build_5_hair_qualities as hair5

REPO_ROOT = Path(__file__).resolve().parents[3]
SEPH_ROOT = REPO_ROOT / "Character-Production" / "Playable12-Sephiria-Tiny"
OUT_ROOT  = SEPH_ROOT / "Hair-Back-5Styles"

DIRS = [
    ("back_right",  "후면우"),
    ("back_left",   "후면좌"),
    ("front_right", "정면우(5번)"),
    ("front_left",  "정면좌(5번)"),
]

OUTLINE = base12.OUTLINE
SKIN    = base12.SKIN
SKIN_SH = base12.SKIN_SH
WHITE   = base12.WHITE
WHITE_S = base12.WHITE_S
GOLD    = base12.GOLD
GOLD_H  = base12.GOLD_H
NAVY_C  = base12.NAVY_C
BOOT_W  = base12.BOOT_W
BOOT_D  = base12.BOOT_D

SELECTED_SLUGS = hair5.SELECTED_SLUGS
META_BY_SLUG   = hair5.META_BY_SLUG
HAIR_RAMPS     = hair5.HAIR_RAMPS


def put(buf: np.ndarray, x: int, y: int, col):
    if 0 <= x < buf.shape[1] and 0 <= y < buf.shape[0]:
        buf[y, x] = col


def rect(buf: np.ndarray, x0: int, y0: int, x1: int, y1: int, col):
    x0c, x1c = max(0, x0), min(buf.shape[1], x1)
    y0c, y1c = max(0, y0), min(buf.shape[0], y1)
    if x0c < x1c and y0c < y1c:
        buf[y0c:y1c, x0c:x1c] = col


def draw_back_hair_style_right(
    meta: dict,
    bstyle: int,
    head_dy: int = 0,
    body_dy: int = 0,
    walk_step: int | None = None,
) -> np.ndarray:
    """
    Draw `back_right` sprite with one of 5 crafted back-hair compositions (`bstyle = 1..5`),
    or `bstyle = 0` for the current Tier-5 baseline back view.
    """
    if bstyle == 0:
        return hair5.draw_hair_tier_right(meta, tier=5, is_back=True, head_dy=head_dy, body_dy=body_dy, walk_step=walk_step)

    slug = meta["slug"]
    r = HAIR_RAMPS[slug]
    h_hi, h_mid, h_sh, h_deep, h_tip = r["hi"], r["mid"], r["sh"], r["deep"], r["tip"]
    body = meta["body"]
    body_s = meta["body_s"]
    trim = meta["trim"]
    cape = meta["cape"]
    hg = meta["headgear"]
    hs = meta["hair_style"]

    hair_trail = 0
    if walk_step is not None:
        if walk_step == 0:
            head_dy, body_dy, hair_trail = 0, 0, 1
        elif walk_step == 1:
            head_dy, body_dy, hair_trail = -1, -1, 0
        elif walk_step == 2:
            head_dy, body_dy, hair_trail = 0, 0, 1
        elif walk_step == 3:
            head_dy, body_dy, hair_trail = -1, -1, 0

    hy = 7 + head_dy
    by = 14 + body_dy
    fy = 19

    buf = np.zeros((24, 24, 4), dtype=np.uint8)

    # ------------------------------------------------------------------
    # 1. UNIFIED FEET & LEGS (100% Consistent!)
    # ------------------------------------------------------------------
    if walk_step is None:
        rect(buf, 9, fy, 11, fy + 2, BOOT_W); put(buf, 9, fy, BOOT_D)
        rect(buf, 13, fy, 15, fy + 2, BOOT_W); put(buf, 13, fy, BOOT_D)
    elif walk_step == 0:
        rect(buf, 8, fy - 1, 10, fy + 1, BOOT_D); put(buf, 8, fy, BOOT_W)
        rect(buf, 14, fy, 16, fy + 2, BOOT_W); put(buf, 14, fy, BOOT_D)
    elif walk_step == 1:
        rect(buf, 10, fy - 1, 12, fy + 1, BOOT_W); rect(buf, 12, fy, 14, fy + 1, BOOT_D)
    elif walk_step == 2:
        rect(buf, 9, fy, 11, fy + 2, BOOT_W); put(buf, 9, fy, BOOT_D)
        rect(buf, 14, fy - 1, 16, fy + 1, BOOT_D); put(buf, 15, fy, BOOT_W)
    elif walk_step == 3:
        rect(buf, 10, fy, 12, fy + 1, BOOT_D); rect(buf, 12, fy - 1, 14, fy + 1, BOOT_W)

    # ------------------------------------------------------------------
    # 2. CLEAN BACK BODY / CAPE / COLLAR (Shows nicely around shaped back hair!)
    # ------------------------------------------------------------------
    rect(buf, 9, by, 15, by + 5, body)
    rect(buf, 9, by + 1, 10, by + 5, body_s)
    rect(buf, 9, by, 15, by + 4, cape)
    rect(buf, 9, by + 3, 15, by + 4, trim)
    if slug == "02_lance_knight":
        # Distinct white-gold knight pauldrons on back shoulders!
        put(buf, 8, by, GOLD_H); put(buf, 8, by + 1, WHITE)
        put(buf, 15, by, GOLD_H); put(buf, 15, by + 1, WHITE)
    elif slug == "03_hammer_knight":
        rect(buf, 8, by, 16, by + 2, WHITE); put(buf, 8, by + 1, WHITE_S)
    elif slug == "05_bard":
        rect(buf, 9, by, 15, by + 1, trim)  # sage green collar!
        rect(buf, 10, by + 1, 14, by + 4, body_s)
        rect(buf, 9, by + 4, 15, by + 5, body)
    elif slug == "08_dragon_lancer":
        rect(buf, 9, by, 15, by + 2, WHITE); put(buf, 9, by, body_s); put(buf, 14, by, body_s)
        rect(buf, 9, by + 3, 15, by + 4, GOLD)
    elif slug == "11_nebula_mage":
        rect(buf, 9, by, 15, by + 4, body); rect(buf, 9, by + 4, 15, by + 5, GOLD_H)
        put(buf, 8, by + 1, WHITE); put(buf, 15, by + 1, WHITE)  # puffy white sleeves peeking out!

    # Sleek back-right arm
    if slug in ("01_guardian", "02_lance_knight", "03_hammer_knight"):
        sleeve_col, hand_col = WHITE, WHITE_S
    elif slug == "08_dragon_lancer":
        sleeve_col, hand_col = WHITE, (52, 46, 72, 255)
    else:
        sleeve_col, hand_col = WHITE, SKIN
    r_arm_dy = (1 if walk_step == 2 else (0 if walk_step != 0 else -1)) if walk_step is not None else 0
    put(buf, 15, by + 1 + max(0, r_arm_dy), sleeve_col)
    put(buf, 15, by + 2 + max(0, r_arm_dy), hand_col)

    # ------------------------------------------------------------------
    # 3. ROUNDED BACK HEAD DOME + ANGEL-RING CROWN SHINE (Shared Tier-5 Top Quality!)
    # ------------------------------------------------------------------
    rect(buf, 9, hy, 15, hy + 1, h_hi)
    rect(buf, 8, hy + 1, 16, hy + 6, h_mid)
    rect(buf, 8, hy + 2, 9, hy + 6, h_sh)
    put(buf, 10, hy + 2, h_hi); put(buf, 11, hy + 2, h_hi); put(buf, 12, hy + 2, h_hi); put(buf, 13, hy + 2, h_hi)
    put(buf, 9, hy + 3, h_hi);  put(buf, 14, hy + 3, h_hi)
    put(buf, 11, hy + 3, h_sh); put(buf, 13, hy + 3, h_sh)
    # Subtle far-right cheek/ear hint so 3/4 back_right turn reads cleanly!
    put(buf, 15, hy + 4, SKIN_SH); put(buf, 15, hy + 5, SKIN)
    if slug in ("01_guardian", "02_lance_knight", "05_bard"):
        put(buf, 11, hy - 1, h_hi); put(buf, 12, hy - 1, h_mid)

    # ------------------------------------------------------------------
    # 4. FIVE DISTINCT BACK-HAIR COMPOSITIONS (bstyle = 1..5!)
    # ------------------------------------------------------------------
    t = hair_trail

    if bstyle == 1:
        # 1. A라인 우아한 V컷 웨이브 (Graceful Tapered V-Wave — shoulders & cape peek cleanly on both sides!)
        if hs == "long":
            # Soft rounded mid-back tapering cleanly to a graceful V-point at x=10..13!
            rect(buf, 8, hy + 5, 15, hy + 7, h_mid)
            put(buf, 8, hy + 5, h_sh); put(buf, 14, hy + 5, h_sh)
            rect(buf, 9 - t, by, 14, by + 2, h_mid)
            put(buf, 9 - t, by + 1, h_sh); put(buf, 11, by, h_hi); put(buf, 12, by, h_hi)
            rect(buf, 10 - t, by + 2, 13, by + 3, h_tip)
            put(buf, 11 - t, by + 3, h_tip); put(buf, 11 - t, by + 2, h_sh)
            put(buf, 10 - t, by + 1, h_deep); put(buf, 13 - t, by + 1, h_sh)
        else:
            # Bob: sleek V-tapered nape curve showing collar & shoulders!
            rect(buf, 8, hy + 5, 15, hy + 6, h_mid)
            rect(buf, 9, hy + 6, 14, hy + 7, h_tip)
            put(buf, 9, hy + 6, h_sh); put(buf, 11, hy + 7, h_tip); put(buf, 12, hy + 7, h_sh)

    elif bstyle == 2:
        # 2. 양갈래 트윈 웨이브 + 중앙 가르마 (Split Twin-Wave Drape revealing back collar/clasp!)
        if hs == "long":
            # Crown nape softly parts at center x=11..12 so collar/cape peeks in the middle!
            rect(buf, 8, hy + 5, 15, hy + 6, h_mid)
            put(buf, 11, hy + 5, h_deep); put(buf, 12, hy + 5, h_sh)
            # Left lush wavy wing cascading down x=6..10
            rect(buf, 7 - t, hy + 6, 11, by + 2, h_mid)
            put(buf, 6 - t, by + 1, h_mid); put(buf, 7 - t, by + 2, h_tip); put(buf, 8 - t, by + 3, h_tip)
            put(buf, 9 - t, by + 2, h_sh); put(buf, 7 - t, hy + 6, h_sh); put(buf, 9, hy + 6, h_hi)
            # Right lush wavy wing cascading down x=12..16
            rect(buf, 12, hy + 6, 16, by + 2, h_mid)
            put(buf, 15, by + 1, h_sh); put(buf, 14, by + 2, h_tip); put(buf, 13, by + 3, h_tip)
            put(buf, 13, hy + 6, h_hi)
            # Cute gold/cape back detail peeking cleanly in center gap (x=11, y=by..by+1)!
            put(buf, 11, by, GOLD_H if slug != "05_bard" else trim)
        else:
            # Bob: fluffy parted twin C-curl cheek puffs with crisp center nape notch!
            rect(buf, 7 - t, hy + 5, 11, hy + 7, h_mid); put(buf, 7 - t, hy + 6, h_tip); put(buf, 8 - t, hy + 7, h_tip)
            rect(buf, 12, hy + 5, 16, hy + 7, h_mid); put(buf, 15, hy + 6, h_tip); put(buf, 14, hy + 7, h_tip)
            put(buf, 11, hy + 5, h_deep)

    elif bstyle == 3:
        # 3. 대각선 3/4 바람 흩날림 웨이브 (Wind-Swept Diagonal S-Curve matching 3/4 BR/BL turn!)
        if hs == "long":
            # Sweeps smoothly down-left in a graceful S-wave trailing away from rightward turn!
            rect(buf, 8, hy + 5, 15, hy + 7, h_mid)
            put(buf, 8, hy + 5, h_sh); put(buf, 12, hy + 5, h_hi); put(buf, 14, hy + 6, h_sh)
            # Mid diagonal sweep shifting left (x=6..13)
            rect(buf, 7 - t, by, 14, by + 2, h_mid)
            put(buf, 6 - t, by + 1, h_mid); put(buf, 9 - t, by, h_hi); put(buf, 11 - t, by + 1, h_sh); put(buf, 13, by, h_deep)
            # Lower fluttering wavy tail tips sweeping gracefully left (x=4..11, y=by+2..by+3)!
            rect(buf, 5 - t, by + 2, 12 - t, by + 3, h_tip)
            put(buf, 4 - t, by + 2, h_tip); put(buf, 6 - t, by + 3, h_tip); put(buf, 9 - t, by + 3, h_tip)
            put(buf, 8 - t, by + 2, h_sh); put(buf, 11 - t, by + 2, h_deep)
        else:
            # Bob: jaunty wind-blown diagonal bob flick sweeping left!
            rect(buf, 7 - t, hy + 5, 15, hy + 7, h_mid)
            put(buf, 6 - t, hy + 5, h_mid); put(buf, 5 - t, hy + 6, h_tip); put(buf, 7 - t, hy + 6, h_tip)
            put(buf, 10, hy + 6, h_sh); put(buf, 13, hy + 6, h_deep)

    elif bstyle == 4:
        # 4. 3단 계단식 볼륨 웨이브 레이어 (3-Tier Sculpted Ribbon Curls: Crown -> Pinched Waist -> Scalloped Curls!)
        if hs == "long":
            # Tier 1->2: softly pinched shoulder waist (narrower x=9..14 at neck/hy+6!)
            rect(buf, 9, hy + 5, 15, hy + 7, h_sh)
            rect(buf, 10, hy + 5, 14, hy + 7, h_mid)
            put(buf, 11, hy + 5, h_hi); put(buf, 12, hy + 5, h_hi)
            # Tier 2: sculpted mid-back curl shelf (flares out x=7..15 with bright highlight ridge!)
            rect(buf, 7 - t, by, 15, by + 2, h_mid)
            put(buf, 8 - t, by, h_hi); put(buf, 10, by, h_hi); put(buf, 13, by, h_hi)
            put(buf, 7 - t, by + 1, h_sh); put(buf, 11, by + 1, h_deep); put(buf, 14, by + 1, h_sh)
            # Tier 3: plush 3-lobe scalloped lower curls (clear gaps between waves -> zero flat box!)
            put(buf, 6 - t, by + 2, h_tip); put(buf, 7 - t, by + 2, h_tip); put(buf, 7 - t, by + 3, h_tip)
            put(buf, 10 - t, by + 2, h_tip); put(buf, 11 - t, by + 2, h_tip); put(buf, 11 - t, by + 3, h_tip)
            put(buf, 14, by + 2, h_tip); put(buf, 15, by + 2, h_sh); put(buf, 14, by + 3, h_tip)
        else:
            # Bob: plush 2-tier rounded marshmallow bob with tucked shadow & bright lower curl rim!
            rect(buf, 8, hy + 5, 15, hy + 6, h_sh)
            rect(buf, 7 - t, hy + 6, 16, hy + 7, h_mid)
            put(buf, 8 - t, hy + 6, h_hi); put(buf, 11, hy + 6, h_hi); put(buf, 14, hy + 6, h_tip)
            put(buf, 7 - t, hy + 7, h_tip); put(buf, 10, hy + 7, h_sh); put(buf, 13, hy + 7, h_tip)

    elif bstyle == 5:
        # 5. 직업별 맞춤 시그니처 뒷머리 (Class-Custom Official Art Back Hair!)
        if slug == "01_guardian":
            # Princess wavy A-line flare + sweeping navy-gold star ribbon tails cascading down right-back!
            rect(buf, 8, hy + 5, 15, hy + 7, h_mid)
            rect(buf, 7 - t, by, 15, by + 2, h_mid)
            put(buf, 6 - t, by + 2, h_tip); put(buf, 8 - t, by + 2, h_tip); put(buf, 8 - t, by + 3, h_tip)
            put(buf, 11, by + 2, h_tip); put(buf, 12, by + 3, h_tip); put(buf, 14, by + 2, h_tip)
            put(buf, 9, by, h_hi); put(buf, 12, by, h_hi); put(buf, 10, by + 1, h_deep)
        elif slug == "02_lance_knight":
            # Crisp layered blonde short bob with airy curled tips exposing her white-gold pauldrons!
            rect(buf, 8, hy + 5, 15, hy + 6, h_mid)
            put(buf, 7 - t, hy + 6, h_tip); put(buf, 9, hy + 6, h_hi); put(buf, 11, hy + 6, h_tip)
            put(buf, 13, hy + 6, h_sh); put(buf, 15, hy + 6, h_tip)
            put(buf, 8, hy + 7, h_tip); put(buf, 13, hy + 7, h_sh)
        elif slug == "03_hammer_knight":
            # Soft central wavy cascade framed by twin delicate lavender braids + white beret back ribbon!
            rect(buf, 9, hy + 5, 15, by + 2, h_mid)
            put(buf, 10, by + 2, h_tip); put(buf, 11, by + 3, h_tip); put(buf, 12, by + 3, h_tip); put(buf, 13, by + 2, h_tip)
            # Twin sculpted braids peeking cleanly at x=8 and x=15!
            for y_b in (hy + 5, hy + 6, by, by + 1):
                put(buf, 8, y_b, h_hi if y_b % 2 == 0 else h_sh)
                put(buf, 15, y_b, h_hi if y_b % 2 == 0 else h_sh)
            put(buf, 8, by + 2, GOLD_H); put(buf, 15, by + 2, GOLD_H)  # tiny golden braid ties!
            # White back beret bow fluttering at nape!
            put(buf, 11, hy + 4, WHITE); put(buf, 12, hy + 4, WHITE); put(buf, 11, hy + 5, WHITE_S)
        elif slug == "05_bard":
            # Adorable curved peach bob + fluttering white-pink ribbon tails draping over sage collar!
            rect(buf, 8, hy + 5, 15, hy + 7, h_mid)
            put(buf, 7 - t, hy + 6, h_tip); put(buf, 9, hy + 6, h_tip); put(buf, 12, hy + 6, h_sh); put(buf, 15, hy + 6, h_tip)
            # Cute fluttering ribbon bow & tails at right-back!
            put(buf, 13, hy + 4, WHITE); put(buf, 14, hy + 4, (238, 154, 144, 255))
            put(buf, 13, hy + 5, (226, 136, 128, 255)); put(buf, 14, hy + 6, WHITE)
        elif slug == "08_dragon_lancer":
            # Dramatic two-tone dragon-wave twin-split hair (deep indigo upper -> sweeping pastel lavender tails!)
            rect(buf, 8, hy + 5, 15, hy + 7, h_mid); put(buf, 11, hy + 6, h_deep)
            # Left dramatic sweeping lavender wave tail!
            rect(buf, 6 - t, by, 10, by + 2, h_mid); put(buf, 5 - t, by + 1, h_tip)
            put(buf, 6 - t, by + 2, h_tip); put(buf, 7 - t, by + 3, h_tip); put(buf, 9 - t, by + 2, h_tip)
            # Right dramatic sweeping lavender wave tail!
            rect(buf, 12, by, 15, by + 2, h_mid); put(buf, 13, by + 2, h_tip); put(buf, 14, by + 3, h_tip); put(buf, 15, by + 1, h_tip)
            put(buf, 11, by + 1, GOLD_H)  # golden armor back clasp peeking in split!
        elif slug == "11_nebula_mage":
            # Deep indigo wavy hair tucked gracefully UNDER a flowing sheer lavender-white starry veil with twin gold diamond drops!
            rect(buf, 8, hy + 5, 15, by + 2, h_mid)
            put(buf, 9, by + 2, h_tip); put(buf, 11, by + 3, h_tip); put(buf, 13, by + 2, h_tip)
            # Billowing translucent veil framing BOTH sides like graceful angel wings + twin gold diamond weights!
            rect(buf, 6 - t, hy + 2, 9, by + 3, cape); put(buf, 5 - t, by + 1, cape); put(buf, 5 - t, by + 2, cape)
            put(buf, 5 - t, by + 3, GOLD_H)
            rect(buf, 14, hy + 3, 17, by + 2, cape); put(buf, 16, by + 2, GOLD_H)
            # Soft sheer veil drape bar across upper back!
            put(buf, 9, hy + 4, cape); put(buf, 11, hy + 4, cape); put(buf, 13, hy + 4, cape)

    # ------------------------------------------------------------------
    # 5. APPROVED PROPOSAL-5 HEADGEAR ON BACK VIEW
    # ------------------------------------------------------------------
    if hg == "bow_navy":
        bx = 14
        put(buf, bx, hy + 1, NAVY_C); put(buf, bx + 1, hy + 1, NAVY_C); put(buf, bx + 1, hy + 2, NAVY_C)
        put(buf, bx, hy + 2, GOLD_H); put(buf, bx + 2, hy + 2, NAVY_C); put(buf, bx + 2, hy + 3, GOLD_H)
        if bstyle == 5:
            put(buf, bx + 1, hy + 3, NAVY_C); put(buf, bx + 1, hy + 4, GOLD_H)
    elif slug == "02_lance_knight":
        put(buf, 14, hy + 1, GOLD_H); put(buf, 15, hy + 1, WHITE)
    elif hg == "beret":
        rect(buf, 9, hy - 3, 15, hy - 2, WHITE); rect(buf, 8, hy - 2, 16, hy + 1, WHITE); rect(buf, 8, hy, 16, hy + 1, NAVY_C)
        put(buf, 11, hy - 2, GOLD_H); put(buf, 11, hy - 1, GOLD); put(buf, 16, hy + 1, WHITE)
    elif hg == "flower":
        put(buf, 14, hy, WHITE); put(buf, 14, hy + 1, WHITE); put(buf, 14, hy + 2, (112, 138, 86, 255))
        put(buf, 13, hy + 1, (226, 136, 128, 255)); put(buf, 15, hy + 1, (238, 154, 144, 255))
    elif hg == "dragon_horns":
        put(buf, 9, hy - 1, (54, 48, 64, 255)); put(buf, 8, hy - 2, (54, 48, 64, 255)); put(buf, 8, hy - 3, (78, 70, 96, 255)); put(buf, 9, hy, GOLD_H)
        put(buf, 15, hy - 1, (54, 48, 64, 255)); put(buf, 16, hy - 2, (54, 48, 64, 255)); put(buf, 16, hy - 3, (78, 70, 96, 255)); put(buf, 15, hy, GOLD_H)
    elif hg == "star_cap":
        rect(buf, 8, hy - 1, 16, hy + 2, (42, 50, 88, 255))
        put(buf, 11, hy - 2, GOLD_H); put(buf, 10, hy - 1, GOLD); put(buf, 12, hy - 1, GOLD)
        put(buf, 10, hy, GOLD_H); put(buf, 14, hy, GOLD_H)

    return base12.apply_sephiria_outline(buf)


def render_dir(meta: dict, bstyle: int, dk: str, head_dy=0, body_dy=0, walk_step=None) -> Image.Image:
    if dk in ("front_right", "front_left"):
        # Front stays 100% locked to user's loved Tier-5!
        arr = hair5.draw_hair_tier_right(meta, tier=5, is_back=False, head_dy=head_dy, body_dy=body_dy, walk_step=walk_step)
    else:
        arr = draw_back_hair_style_right(meta, bstyle=bstyle, head_dy=head_dy, body_dy=body_dy, walk_step=walk_step)
    if dk in ("front_left", "back_left"):
        arr = arr[:, ::-1, :].copy()
    return Image.fromarray(arr, "RGBA")


def build_back_stage(eq_map: dict[str, dict[str, list[Image.Image]]], fi: int = 0) -> Image.Image:
    sw, sh = 240, 60
    bg = np.zeros((sh, sw, 4), dtype=np.uint8)
    GRASS_D, GRASS_M = (74, 108, 66, 255), (94, 132, 78, 255)
    DIRT_M = (124, 90, 56, 255)
    bg[:, :] = GRASS_D
    rng = np.random.default_rng(202)
    for _ in range(115):
        bg[int(rng.integers(0, sh)), int(rng.integers(0, sw))] = GRASS_M
    bg[14:52, 6:sw - 6] = DIRT_M
    for x in range(8, sw - 8, 3):
        dy = (x * 7) % 3
        bg[13:15 + dy, x:x + 2] = GRASS_M
        bg[50 - dy:53, x:x + 2] = GRASS_M

    frame = Image.fromarray(bg, "RGBA")
    dr = ImageDraw.Draw(frame)
    xs = [22, 60, 100, 140, 180, 218]
    dks = ["back_right", "back_right", "back_right", "back_left", "back_left", "back_left"]
    foot_y = 43
    for slug, cx, dk in zip(SELECTED_SLUGS, xs, dks):
        dr.ellipse([cx - 5, foot_y - 1, cx + 5, foot_y + 1], fill=(86, 60, 36, 255))
        sp = eq_map[slug][dk][fi]
        frame.alpha_composite(sp, (cx - 22, foot_y - 35))
    return frame


STYLES = [
    {
        "id": "기준", "bstyle": 0, "slug": "00_tier5_current_back",
        "title": "현재 5번 뒷태 기준 (네모 커튼형 — 개선 전)",
        "desc": "정면은 5번 그대로 유지하고, 아래 1~5번 뒷머리 실루엣·구성의 변화를 바로 비교하는 기준선입니다.",
    },
    {
        "id": "1", "bstyle": 1, "slug": "01_tapered_vwave",
        "title": "뒷태 1. A라인 우아한 V컷 웨이브 (Tapered V-Wave)",
        "desc": "어깨와 망토 라인이 양옆으로 살짝 드러나며 등 중앙으로 우아하게 모아지는 V컷 웨이브 끝단 (깔끔·단정)",
    },
    {
        "id": "2", "bstyle": 2, "slug": "02_split_twin_wave",
        "title": "뒷태 2. 양갈래 트윈 웨이브 + 중앙 가르마 (Split Twin-Wave)",
        "desc": "뒷머리가 양옆 두 갈래로 풍성하게 갈라져 중앙 등 장식·카라가 살짝 보이고 걸을 때 경쾌하게 흔들림",
    },
    {
        "id": "3", "bstyle": 3, "slug": "03_diagonal_wind_flow",
        "title": "뒷태 3. 대각선 3/4 바람 흩날림 (Diagonal Wind Flow)",
        "desc": "후면 대각 방향(BR/BL)에 맞춰 머리카락이 S곡선으로 비스듬히 흐르며 살아 움직이는 느낌 극대화",
    },
    {
        "id": "4", "bstyle": 4, "slug": "04_3tier_ribbon_curls",
        "title": "뒷태 4. 3단 계단식 볼륨 컬 (3-Tier Volume Curls)",
        "desc": "천사링 정수리 → 잘록한 목선 → 3갈래 물결 끝단 컬로 입체적인 3단 웨이브 볼륨 형성",
    },
    {
        "id": "5", "bstyle": 5, "slug": "05_class_signature_back",
        "title": "뒷태 5. 직업별 맞춤 시그니처 뒷머리 (Class-Custom Signature)",
        "desc": "수호(리본+웨이브)·창기사(C컬+견갑)·망치(양갈래 땋은머리+베레리본)·음유(꽃리본 단발)·용창(투톤 용웨이브)·성운(별빛 베일+금추)",
    },
]


def main():
    if OUT_ROOT.exists():
        shutil.rmtree(OUT_ROOT)
    OUT_ROOT.mkdir(parents=True, exist_ok=True)

    BOUNCE_4F = [(0, 0), (-1, -1), (0, 0), (1, 0)]
    results = []

    for st in STYLES:
        sdir = OUT_ROOT / st["slug"]
        sdir.mkdir(parents=True, exist_ok=True)
        ui_all, uw_all, ei_all, ew_all = {}, {}, {}, {}
        for slug in SELECTED_SLUGS:
            meta = META_BY_SLUG[slug]
            ui_all[slug], uw_all[slug], ei_all[slug], ew_all[slug] = {}, {}, {}, {}
            for dk, _ in DIRS:
                ui, uw, ei, ew = [], [], [], []
                for fi, (hdy, bdy) in enumerate(BOUNCE_4F):
                    im = render_dir(meta, st["bstyle"], dk, head_dy=hdy, body_dy=bdy, walk_step=None)
                    eim = hair5.composite_weapon(slug, im, dk, dy=bdy)
                    ui.append(im); ei.append(eim)
                    if fi == 0:
                        im.save(sdir / f"{slug}_{dk}_unarmed.png")
                        eim.save(sdir / f"{slug}_{dk}_equipped.png")
                for wi in range(4):
                    wim = render_dir(meta, st["bstyle"], dk, walk_step=wi)
                    weim = hair5.composite_weapon(slug, wim, dk, dy=(-1 if wi in (1, 3) else 0))
                    uw.append(wim); ew.append(weim)
                ui_all[slug][dk] = ui; uw_all[slug][dk] = uw
                ei_all[slug][dk] = ei; ew_all[slug][dk] = ew

        stage = build_back_stage(ei_all, fi=0)
        stage.resize((stage.width * 2, stage.height * 2), Image.Resampling.NEAREST).convert("RGB").save(
            sdir / f"Preview_{st['slug']}_BackStage.png"
        )
        results.append({"spec": st, "ui": ui_all, "uw": uw_all, "ei": ei_all, "ew": ew_all, "stage": stage})
        print(f"Built Back Hair [{st['id']}] {st['title']}")

    # Master Comparison Poster PNG: 6 Back-View Close-ups (4x = 96x96!) + Back Weapon-Equipped Stage (integer 2x)!
    f_title = hair5.load_font(22, bold=True)
    f_sub   = hair5.load_font(13, bold=False)
    f_ctit  = hair5.load_font(15, bold=True)
    f_cdesc = hair5.load_font(11, bold=False)
    f_lbl   = hair5.load_font(10, bold=False)

    W = 1236
    row_h = 196
    H = 76 + len(STYLES) * (row_h + 10) + 14
    poster = Image.new("RGBA", (W, H), (20, 24, 24, 255))
    dr = ImageDraw.Draw(poster)
    dr.text((18, 14), "ASTELLA · 5번 정면 유지 · 뒷태 머리카락 5가지 스타일 비교 (24×24)", fill=(246, 218, 134, 255), font=f_title)
    dr.text((18, 44), "왼쪽: 6종 후면 오른쪽(BR) 4× 확대 비교  |  오른쪽: 후면(BR·BL) 무기 장착 인게임 실감 (정수 2×)", fill=(166, 204, 166, 255), font=f_sub)

    for idx, res in enumerate(results):
        sp = res["spec"]
        y0 = 74 + idx * (row_h + 10)
        is_base = sp["bstyle"] == 0
        fill_c = (38, 42, 46, 255) if is_base else (30, 38, 34, 255)
        out_c  = (120, 142, 164, 255) if is_base else (78, 106, 80, 255)
        badge_c = (160, 186, 216, 255) if is_base else (242, 200, 92, 255)
        dr.rounded_rectangle([16, y0, W - 16, y0 + row_h], radius=11, fill=fill_c, outline=out_c)
        dr.rounded_rectangle([26, y0 + 9, 64, y0 + 31], radius=6, fill=badge_c)
        dr.text((31 if is_base else 40, y0 + 11), sp["id"], fill=(22, 18, 30, 255), font=f_ctit)
        dr.text((74, y0 + 10), sp["title"], fill=(248, 244, 234, 255), font=f_ctit)
        dr.text((74, y0 + 33), sp["desc"], fill=(176, 206, 174, 255), font=f_cdesc)

        # 6 Back-Right close-ups at 4x (96x96!)
        for hi, slug in enumerate(SELECTED_SLUGS):
            meta = META_BY_SLUG[slug]
            bx = 26 + hi * 102
            by = y0 + 54
            dr.rounded_rectangle([bx, by, bx + 96, by + 132], radius=7, fill=(84, 66, 52, 255), outline=(122, 98, 76, 255))
            dr.ellipse([bx + 26, by + 94, bx + 70, by + 102], fill=(62, 48, 36, 255))
            im = res["ui"][slug]["back_right"][0].resize((96, 96), Image.Resampling.NEAREST)
            poster.alpha_composite(im, (bx, by + 14))
            dr.text((bx + 5, by + 114), f"{meta['num']} {meta['ko'][:5]}", fill=(246, 236, 212, 255), font=f_lbl)

        # Right: Back Weapon-Equipped Stage (integer 2x = 480x120!)
        st_x, st_y = 656, y0 + 60
        st_2x = res["stage"].resize((480, 120), Image.Resampling.NEAREST)
        poster.alpha_composite(st_2x, (st_x, st_y))
        dr.rounded_rectangle([st_x, st_y, st_x + 480, st_y + 120], radius=7, outline=(108, 148, 96, 255), width=2)
        dr.text((st_x + 8, st_y + 4), "후면 무기 장착 인게임 (BR · BL)", fill=(236, 248, 228, 255), font=f_lbl)

        # Plus 1 mini Front-Right reference stamp (01) on far right to confirm front=Tier5 continuity!
        fx, fy_box = 1146, y0 + 60
        dr.rounded_rectangle([fx, fy_box, fx + 64, fy_box + 120], radius=6, fill=(72, 60, 44, 255), outline=(112, 94, 68, 255))
        dr.text((fx + 8, fy_box + 5), "정면5번", fill=(232, 214, 178, 255), font=f_lbl)
        fr01 = res["ui"]["01_guardian"]["front_right"][0].resize((48, 48), Image.Resampling.NEAREST)
        fr11 = res["ui"]["11_nebula_mage"]["front_right"][0].resize((48, 48), Image.Resampling.NEAREST)
        poster.alpha_composite(fr01, (fx + 8, fy_box + 20))
        poster.alpha_composite(fr11, (fx + 8, fy_box + 68))

    out_poster = OUT_ROOT / "Preview-5BackHair-Comparison.png"
    poster.convert("RGB").save(out_poster)
    print("Saved 5 Back-Hair Styles Poster:", out_poster)

    # Interactive HTML Viewer (Defaults to BACK_RIGHT + Walk/Idle + Equipped ON/OFF + Front toggle!)
    payload = []
    for res in results:
        sp = res["spec"]
        hlist = []
        for slug in SELECTED_SLUGS:
            meta = META_BY_SLUG[slug]
            hlist.append({
                "num": meta["num"], "slug": slug, "ko": meta["ko"],
                "ui": {dk: [hair5.png_b64(im) for im in res["ui"][slug][dk]] for dk, _ in DIRS},
                "uw": {dk: [hair5.png_b64(im) for im in res["uw"][slug][dk]] for dk, _ in DIRS},
                "ei": {dk: [hair5.png_b64(im) for im in res["ei"][slug][dk]] for dk, _ in DIRS},
                "ew": {dk: [hair5.png_b64(im) for im in res["ew"][slug][dk]] for dk, _ in DIRS},
            })
        payload.append({"id": sp["id"], "title": sp["title"], "desc": sp["desc"], "isBase": sp["bstyle"] == 0, "heroes": hlist})

    html = f"""<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=920" />
<title>Astella · 5번 정면 유지 · 뒷태 머리카락 5가지 스타일 비교</title>
<style>
  * {{ box-sizing: border-box; }}
  body {{ width: 900px; margin: 0 auto; padding: 16px 12px 40px; background: #161d19; color: #f3efe4; font-family: 'Malgun Gothic', 'Apple SD Gothic Neo', sans-serif; }}
  h1 {{ margin: 0 0 6px; font-size: 19.5px; color: #f4d37c; }}
  .sub {{ font-size: 12.5px; color: #a7c5a3; margin-bottom: 12px; }}
  .bar {{ display: flex; flex-wrap: wrap; gap: 7px; align-items: center; background: #222d26; border: 1px solid #425c45; border-radius: 10px; padding: 9px 11px; margin-bottom: 14px; }}
  .bar button {{ background: #2f4034; color: #f3efe4; border: 1px solid #557658; border-radius: 7px; padding: 6px 10px; font-size: 12.5px; cursor: pointer; }}
  .bar button.active {{ background: #e8be5a; color: #1d1724; font-weight: 700; border-color: #ffe399; }}
  .sep {{ width: 1px; height: 22px; background: #46624a; margin: 0 2px; }}
  .ccard {{ background: #202a24; border: 1px solid #425e46; border-radius: 12px; padding: 11px; margin-bottom: 12px; }}
  .ccard.base {{ background: #242930; border-color: #6b8099; }}
  .chd {{ display: flex; align-items: center; gap: 8px; margin-bottom: 4px; }}
  .badge {{ background: #e8be5a; color: #1d1724; font-weight: 800; font-size: 12px; padding: 2px 8px; border-radius: 6px; }}
  .ccard.base .badge {{ background: #9cb6d6; }}
  .ctit {{ font-size: 14.5px; font-weight: 700; }}
  .cdesc {{ font-size: 11.5px; color: #bdd4ba; margin-bottom: 9px; }}
  .hgrid {{ display: grid; grid-template-columns: repeat(6, 1fr); gap: 6px; }}
  .hcell {{ background: #5a4636; border: 1px solid #8a6946; border-radius: 7px; padding: 6px 2px 5px; text-align: center; }}
  .hcell img {{ image-rendering: pixelated; image-rendering: crisp-edges; display: block; margin: 0 auto; }}
  .hlbl {{ font-size: 10.5px; color: #f4e6cc; margin-top: 3px; font-weight: 700; }}
</style>
</head>
<body>
  <h1>ASTELLA · 5번 정면 유지 · 뒷태 머리카락 5가지 스타일 비교</h1>
  <div class="sub">기본 화면이 후면(뒷태) 기준이며, 걷기 시 뒷머리 흔들림과 무기 장착 후면 시야까지 실시간 비교할 수 있습니다.</div>
  <div class="bar">
    <button class="dbtn active" data-d="back_right">후면우 (뒷태)</button>
    <button class="dbtn" data-d="back_left">후면좌 (뒷태)</button>
    <button class="dbtn" data-d="front_right">정면우 (5번)</button>
    <button class="dbtn" data-d="front_left">정면좌 (5번)</button>
    <div class="sep"></div>
    <button class="ebtn active" data-eq="0">🧍 비무장 확대</button>
    <button class="ebtn" data-eq="1">⚔️ 무기 장착</button>
    <div class="sep"></div>
    <button class="mbtn active" data-m="walk">🚶 걷기 (4F)</button>
    <button class="mbtn" data-m="idle">🧍 대기 (4F)</button>
    <div class="sep"></div>
    <button id="btnPlay" class="active">▶ 재생 중</button>
    <button class="bgbtn active" data-bg="#5a4636">흙길</button>
    <button class="bgbtn" data-bg="#4a6c42">잔디</button>
    <button class="bgbtn" data-bg="#1d2536">다크</button>
  </div>
  <div id="root"></div>
<script>
const STYLES = {json.dumps(payload, ensure_ascii=False)};
let curDir = "back_right";
let equipped = false;
let mode = "walk";
let playing = true;
let frameIdx = 0;

const root = document.getElementById("root");
const refs = [];
for (const c of STYLES) {{
  const card = document.createElement("div");
  card.className = "ccard" + (c.isBase ? " base" : "");
  card.innerHTML = `<div class="chd"><span class="badge">${{c.id}}</span><span class="ctit">${{c.title}}</span></div><div class="cdesc">${{c.desc}}</div><div class="hgrid"></div>`;
  const hg = card.querySelector(".hgrid");
  for (const h of c.heroes) {{
    const cell = document.createElement("div");
    cell.className = "hcell";
    const im = document.createElement("img");
    cell.appendChild(im);
    const lbl = document.createElement("div");
    lbl.className = "hlbl";
    lbl.textContent = `${{h.num}} ${{h.ko}}`;
    cell.appendChild(lbl);
    hg.appendChild(cell);
    refs.push({{ el: im, h }});
  }}
  root.appendChild(card);
}}

function refresh() {{
  const key = (equipped ? "e" : "u") + (mode === "walk" ? "w" : "i");
  const px = 120;
  for (const r of refs) {{
    r.el.width = px;
    r.el.height = px;
    r.el.src = r.h[key][curDir][frameIdx];
  }}
}}
refresh();

let lastMs = 0;
function loop(ts) {{
  const stepMs = mode === "walk" ? 125 : 167;
  if (playing && ts - lastMs >= stepMs) {{
    lastMs = ts;
    frameIdx = (frameIdx + 1) % 4;
    refresh();
  }}
  requestAnimationFrame(loop);
}}
requestAnimationFrame(loop);

document.querySelectorAll(".dbtn").forEach(b => b.onclick = () => {{
  curDir = b.dataset.d;
  document.querySelectorAll(".dbtn").forEach(x => x.classList.toggle("active", x === b));
  refresh();
}});
document.querySelectorAll(".ebtn").forEach(b => b.onclick = () => {{
  equipped = b.dataset.eq === "1";
  document.querySelectorAll(".ebtn").forEach(x => x.classList.toggle("active", x === b));
  refresh();
}});
document.querySelectorAll(".mbtn").forEach(b => b.onclick = () => {{
  mode = b.dataset.m;
  document.querySelectorAll(".mbtn").forEach(x => x.classList.toggle("active", x === b));
  refresh();
}});
document.getElementById("btnPlay").onclick = function() {{
  playing = !playing;
  this.classList.toggle("active", playing);
  this.textContent = playing ? "▶ 재생 중" : "⏸ 일시정지";
}};
document.querySelectorAll(".bgbtn").forEach(b => b.onclick = () => {{
  document.querySelectorAll(".bgbtn").forEach(x => x.classList.toggle("active", x === b));
  document.querySelectorAll(".hcell").forEach(x => x.style.background = b.dataset.bg);
}});
</script>
</body>
</html>
"""
    (OUT_ROOT / "index.html").write_text(html, encoding="utf-8")
    print("Saved 5 Back-Hair Styles HTML Viewer:", OUT_ROOT / "index.html")


if __name__ == "__main__":
    main()
