"""
Build 5 Hair-Detail Quality Variations (1 ~ 5) WITHOUT modifying any existing main 12-character assets!
Outputs strictly into Character-Production/Playable12-Sephiria-Tiny/Hair-5Qualities/.

Preserves 100% of the approved Playable12-Sephiria-Tiny/index.html base:
  - Unified 2-pixel (1x2) symmetrical eyes
  - Unified grounded legs & feet (zero jumping/floating/crouching)
  - Proposal-5 outfits, headgear & separate high-contrast weapons

Showcases Row 0 (Current Baseline) + 5 Progressive Hair Quality Tiers across 6 diverse hairstyles
(01 수호기사, 02 랜스 창기사, 03 성전 망치 기사, 05 음유시인, 08 용창사, 11 성운술사)
in BOTH Front (FR) & Back (BR) close-ups + Weapon-Equipped in-game stage + Interactive HTML Viewer!

5 Hair Quality Tiers (all 24x24, 4 diagonal directions, Idle 4F + Walk 4F):
  1. 절제된 3단 입체 음영 — 세피리아 깔끔함 유지 + 정수리/측면/밑면 3단 볼륨 음영
  2. 윤기 천사링 + 가닥 앞머리 — 선명한 아치형 천사링 하이라이트 + 얼굴 감싸는 가닥 앞머리·옆머리
  3. 풍성한 웨이브·컬 실루엣 확장 — 원화처럼 물결치는 긴 웨이브 끝단·단발 C컬·잔머리로 실루엣 업
  4. 원화 투톤 그라데이션 & 결 — 위→아래로 흐르는 파스텔 투톤(은백→라벤더, 남보라→연보라 등) 머릿결
  5. 풀 디테일 마스터 (종합 최고 퀄리티) — 천사링 + 가닥 앞·옆머리 + 풍성한 웨이브 실루엣 + 원화 투톤 그라데이션 완성형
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

REPO_ROOT = Path(__file__).resolve().parents[3]
SEPH_ROOT = REPO_ROOT / "Character-Production" / "Playable12-Sephiria-Tiny"
WEAP_NAT  = SEPH_ROOT / "Weapons" / "Native-24px"
OUT_ROOT  = SEPH_ROOT / "Hair-5Qualities"

DIRS = [
    ("front_right", "정면우"),
    ("front_left",  "정면좌"),
    ("back_left",   "후면좌"),
    ("back_right",  "후면우"),
]

OUTLINE = base12.OUTLINE
SKIN    = base12.SKIN
SKIN_SH = base12.SKIN_SH
BLUSH   = base12.BLUSH
WHITE   = base12.WHITE
WHITE_S = base12.WHITE_S
GOLD    = base12.GOLD
GOLD_H  = base12.GOLD_H
GOLD_S  = base12.GOLD_S
NAVY_C  = base12.NAVY_C
LILAC_H = base12.LILAC_H
BOOT_W  = base12.BOOT_W
BOOT_D  = base12.BOOT_D

SELECTED_SLUGS = [
    "01_guardian",
    "02_lance_knight",
    "03_hammer_knight",
    "05_bard",
    "08_dragon_lancer",
    "11_nebula_mage",
]
META_BY_SLUG = {m["slug"]: m for m in base12.ROSTER}

# Curated 5-step hue-shifted hair ramps (faithful to official Astella concept art, calm enough for #ffffff weapon pop!)
HAIR_RAMPS = {
    "01_guardian": {
        "hi":   (236, 236, 246, 255),
        "mid":  (208, 210, 224, 255),
        "sh":   (156, 160, 188, 255),
        "deep": (118, 122, 158, 255),
        "tip":  (196, 188, 228, 255),  # pearly-lilac wavy tips!
    },
    "02_lance_knight": {
        "hi":   (246, 222, 146, 255),
        "mid":  (228, 190, 106, 255),
        "sh":   (188, 140, 62, 255),
        "deep": (146, 100, 44, 255),
        "tip":  (214, 158, 76, 255),   # warm honey-gold bob tips!
    },
    "03_hammer_knight": {
        "hi":   (236, 230, 246, 255),
        "mid":  (210, 204, 224, 255),
        "sh":   (160, 152, 184, 255),
        "deep": (120, 112, 150, 255),
        "tip":  (202, 178, 228, 255),  # soft blush-lavender tips!
    },
    "05_bard": {
        "hi":   (244, 198, 182, 255),
        "mid":  (228, 162, 148, 255),
        "sh":   (188, 114, 106, 255),
        "deep": (146, 82, 82, 255),
        "tip":  (216, 130, 136, 255),  # rose-coral bob tips!
    },
    "08_dragon_lancer": {
        "hi":   (132, 118, 188, 255),
        "mid":  (84, 74, 134, 255),
        "sh":   (56, 48, 102, 255),
        "deep": (40, 34, 76, 255),
        "tip":  (174, 148, 220, 255),  # official indigo -> pastel lavender two-tone!
    },
    "11_nebula_mage": {
        "hi":   (134, 120, 194, 255),
        "mid":  (82, 72, 136, 255),
        "sh":   (54, 46, 100, 255),
        "deep": (38, 32, 74, 255),
        "tip":  (180, 154, 224, 255),  # official cosmic indigo -> soft lilac two-tone!
    },
}

WEAP_MAP = {
    "01_guardian":      ("01_guardian_mainhand_equipped.png", "01_guardian_offhand_equipped.png", [11, -3], [-6, 2], True, False),
    "02_lance_knight":  ("02_lance_knight_mainhand_equipped.png", "02_lance_knight_offhand_equipped.png", [10, -2], [-6, 2], True, False),
    "03_hammer_knight": ("03_hammer_knight_mainhand_equipped.png", None, [-2, -6], None, False, True),
    "05_bard":          ("05_bard_mainhand.png", None, [11, -1], None, False, False),
    "08_dragon_lancer": ("08_dragon_lancer_mainhand_equipped.png", None, [2, -5], None, False, True),
    "11_nebula_mage":   ("11_nebula_mage_mainhand.png", None, [13, -4], None, False, False),
}


def load_font(size: int, bold: bool = False):
    for p in (
        [r"C:\Windows\Fonts\malgunbd.ttf", r"C:\Windows\Fonts\segoeui.ttf"]
        if bold
        else [r"C:\Windows\Fonts\malgun.ttf", r"C:\Windows\Fonts\segoeui.ttf"]
    ):
        if Path(p).exists():
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def put(buf: np.ndarray, x: int, y: int, col):
    if 0 <= x < buf.shape[1] and 0 <= y < buf.shape[0]:
        buf[y, x] = col


def rect(buf: np.ndarray, x0: int, y0: int, x1: int, y1: int, col):
    x0c, x1c = max(0, x0), min(buf.shape[1], x1)
    y0c, y1c = max(0, y0), min(buf.shape[0], y1)
    if x0c < x1c and y0c < y1c:
        buf[y0c:y1c, x0c:x1c] = col


def draw_hair_tier_right(
    meta: dict,
    tier: int,
    is_back: bool,
    head_dy: int = 0,
    body_dy: int = 0,
    walk_step: int | None = None,
) -> np.ndarray:
    """
    Draw the EXACT approved Playable12-Sephiria-Tiny character (unified 2px eyes & unified feet!),
    upgrading ONLY the hair quality according to `tier` (0=current baseline, 1..5=hair quality tiers).
    """
    if tier == 0:
        return base12.draw_facing_right_34(meta, is_back=is_back, head_dy=head_dy, body_dy=body_dy, walk_step=walk_step)

    slug = meta["slug"]
    r = HAIR_RAMPS[slug]
    h_hi, h_mid, h_sh, h_deep, h_tip = r["hi"], r["mid"], r["sh"], r["deep"], r["tip"]
    eye = meta["eye"]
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

    # Feature flags per progressive hair-quality tier (1..5)
    use_3tone   = tier in (1, 2, 3, 4, 5)
    use_halo    = tier in (2, 5)
    use_bangs   = tier in (2, 5)
    use_lush    = tier in (3, 5)
    use_grad    = tier in (4, 5)

    buf = np.zeros((24, 24, 4), dtype=np.uint8)

    # ------------------------------------------------------------------
    # 1. BACK HAIR & CAPE LAYER (Upgraded by Hair Quality Tier!)
    # ------------------------------------------------------------------
    if hg == "star_cap":
        rect(buf, 5 - hair_trail, hy + 2, 9, by + 4, cape)
        put(buf, 4 - hair_trail, by + 1, cape)
        put(buf, 4 - hair_trail, by + 3, GOLD_H)

    if hs == "long":
        # Base back-hair block
        rect(buf, 7 - hair_trail, hy + 4, 9, by + 4, h_sh)
        put(buf, 7 - hair_trail, by + 2, h_mid)
        put(buf, 6 - hair_trail, by + 1, h_mid)
        put(buf, 6 - hair_trail, by + 2, h_sh)
        put(buf, 6 - hair_trail, by + 3, h_mid if slug != "08_dragon_lancer" else h_tip)

        if use_3tone:
            put(buf, 8 - hair_trail, by + 1, h_deep)
            put(buf, 7 - hair_trail, hy + 5, h_mid)

        if use_lush:
            # Billowing wavy long-hair curls expanding silhouette gracefully left & far-right!
            rect(buf, 5 - hair_trail, hy + 5, 8, by + 4, h_mid)
            put(buf, 5 - hair_trail, hy + 6, h_sh)
            put(buf, 4 - hair_trail, by + 1, h_mid)
            put(buf, 5 - hair_trail, by + 2, h_sh)
            put(buf, 5 - hair_trail, by + 4, h_tip if use_grad else h_mid)
            put(buf, 6 - hair_trail, by + 4, h_tip if use_grad else h_sh)
            # Subtle far-right wavy hair lock peeking cleanly beside right cheek/shoulder!
            if not is_back:
                put(buf, 16, hy + 6, h_mid)
                put(buf, 16, hy + 7, h_tip if use_grad else h_sh)

        if use_grad:
            # Dreamy two-tone pastel tip gradient + vertical strand rhythm!
            put(buf, 6 - hair_trail, by + 2, h_tip)
            put(buf, 6 - hair_trail, by + 3, h_tip)
            put(buf, 7 - hair_trail, by + 3, h_tip)
            put(buf, 8 - hair_trail, by + 3, h_sh)
            if use_lush:
                put(buf, 4 - hair_trail, by + 1, h_tip)
                put(buf, 5 - hair_trail, by + 3, h_tip)
                put(buf, 5 - hair_trail, by + 4, h_tip)
    else:
        # Bob hairstyles (02 Lance Knight, 05 Bard)
        put(buf, 7 - hair_trail, hy + 5, h_mid)
        put(buf, 7 - hair_trail, hy + 6, h_sh)
        if use_lush:
            # Plump curled bob C-curl flare on back-left & far-right cheek!
            put(buf, 6 - hair_trail, hy + 5, h_mid)
            put(buf, 6 - hair_trail, hy + 6, h_tip if use_grad else h_sh)
            put(buf, 7 - hair_trail, hy + 7, h_tip if use_grad else h_sh)
            if not is_back:
                put(buf, 16, hy + 5, h_mid)
                put(buf, 16, hy + 6, h_tip if use_grad else h_sh)
        if use_grad:
            put(buf, 7 - hair_trail, hy + 6, h_tip)
            if use_lush:
                put(buf, 6 - hair_trail, hy + 6, h_tip)

    if slug in ("01_guardian", "02_lance_knight", "03_hammer_knight", "08_dragon_lancer"):
        rect(buf, 7 - hair_trail, by + 1, 9, by + 5, cape)
        put(buf, 6 - hair_trail, by + 3, cape)
        put(buf, 6 - hair_trail, by + 4, GOLD)

    # ------------------------------------------------------------------
    # 2. UNIFIED FEET & LEGS (100% Identical to Approved Base!)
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
    # 3. APPROVED PROPOSAL-5 BODY (100% Identical to Main!)
    # ------------------------------------------------------------------
    rect(buf, 9, by, 15, by + 5, body)
    rect(buf, 9, by + 1, 10, by + 5, body_s)
    if not is_back:
        if slug == "01_guardian":
            rect(buf, 9, by, 15, by + 2, WHITE); rect(buf, 9, by + 1, 10, by + 2, WHITE_S)
            put(buf, 12, by, NAVY_C); put(buf, 13, by, NAVY_C)
            put(buf, 10, by + 3, WHITE); put(buf, 14, by + 3, WHITE)
            put(buf, 12, by + 2, GOLD_H); put(buf, 12, by + 3, GOLD)
        elif slug == "02_lance_knight":
            rect(buf, 8, by, 16, by + 2, WHITE); put(buf, 8, by, GOLD_H); put(buf, 15, by, GOLD_H)
            rect(buf, 9, by + 1, 10, by + 2, WHITE_S); put(buf, 12, by + 2, GOLD_H); put(buf, 12, by + 3, GOLD)
        elif slug == "03_hammer_knight":
            rect(buf, 8, by, 16, by + 2, WHITE); put(buf, 8, by + 1, WHITE_S)
            put(buf, 10, by + 1, h_mid); put(buf, 14, by + 1, h_mid)
            if use_grad:
                put(buf, 10, by + 2, h_tip); put(buf, 14, by + 2, h_tip)
            put(buf, 12, by + 2, GOLD_H); put(buf, 12, by + 3, GOLD)
        elif slug == "05_bard":
            rect(buf, 9, by, 15, by + 1, trim); rect(buf, 10, by + 1, 14, by + 2, body)
            rect(buf, 9, by + 2, 15, by + 4, body_s); rect(buf, 9, by + 4, 15, by + 5, body); put(buf, 12, by + 1, GOLD_H)
        elif slug == "08_dragon_lancer":
            put(buf, 9, by, body_s); put(buf, 14, by, body_s); rect(buf, 11, by, 14, by + 2, WHITE)
            put(buf, 12, by + 2, GOLD_H); put(buf, 12, by + 4, WHITE)
        elif slug == "11_nebula_mage":
            put(buf, 9, by + 1, WHITE); put(buf, 9, by + 2, WHITE_S)
            put(buf, 14, by + 1, WHITE); put(buf, 15, by + 2, WHITE)
            put(buf, 12, by + 1, GOLD_H); put(buf, 12, by + 3, GOLD_H); rect(buf, 9, by + 4, 15, by + 5, GOLD_H)
    else:
        rect(buf, 9, by, 15, by + 4, cape); rect(buf, 9, by + 3, 15, by + 4, trim)
        if slug == "05_bard":
            rect(buf, 11, by + 1, 13, by + 3, body_s)
        elif slug == "11_nebula_mage":
            rect(buf, 8, by, 16, by + 4, cape); rect(buf, 8, by + 3, 16, by + 4, GOLD_H)

    # ------------------------------------------------------------------
    # 4. HEAD HAIR RENDERING (Progressive 5-Tier Hair Detail Showcase!)
    # ------------------------------------------------------------------
    rect(buf, 9, hy, 15, hy + 1, h_mid)
    rect(buf, 8, hy + 1, 16, hy + 7, h_mid)
    rect(buf, 8, hy + 3, 9, hy + 7, h_sh)

    # Tier 1+: 3-Tone Spherical Hair Volume Shading
    if use_3tone:
        rect(buf, 10, hy, 14, hy + 1, h_hi)      # soft upper crown dome catchlight
        put(buf, 8, hy + 1, h_sh)
        put(buf, 8, hy + 5, h_deep); put(buf, 8, hy + 6, h_deep)  # deep lower-left curl shadow
        put(buf, 9, hy + 6, h_sh)

    # Tier 2 & 5: Glossy Curved Angel-Ring Highlight Across Crown!
    if use_halo:
        put(buf, 10, hy + 1, h_hi); put(buf, 11, hy + 1, h_hi); put(buf, 12, hy + 1, h_hi)
        put(buf, 13, hy + 1, h_hi); put(buf, 14, hy + 2, h_hi); put(buf, 9, hy + 2, h_hi)
        # Subtle shadow line directly below halo makes the glossy shine pop!
        put(buf, 11, hy + 2, h_sh); put(buf, 13, hy + 2, h_sh)

    # Tier 3 & 5: Lively Top Ahoge / Side Tufts
    if use_lush:
        if slug in ("01_guardian", "02_lance_knight", "05_bard"):
            put(buf, 11, hy - 1, h_hi); put(buf, 12, hy - 1, h_mid)  # curved lively ahoge!
        elif slug in ("08_dragon_lancer", "11_nebula_mage"):
            put(buf, 7, hy + 3, h_mid); put(buf, 7, hy + 4, h_sh)    # fuller side volume!
    elif slug in ("01_guardian", "02_lance_knight"):
        put(buf, 11, hy - 1, h_hi)

    if not is_back:
        # Exact Unified Face & 2-Pixel (1x2) Symmetrical Eyes!
        rect(buf, 10, hy + 3, 16, hy + 7, SKIN)
        put(buf, 10, hy + 6, BLUSH); put(buf, 15, hy + 6, BLUSH)
        put(buf, 11, hy + 4, OUTLINE); put(buf, 11, hy + 5, eye)
        put(buf, 14, hy + 4, OUTLINE); put(buf, 14, hy + 5, eye)

        # Bangs & Side-Locks (upgraded cleanly by tier!)
        if use_bangs:
            # Sculpted multi-strand bangs + soft temple side-locks framing cheeks (never covering eyes!)
            put(buf, 10, hy + 3, h_sh)
            put(buf, 12, hy + 3, h_mid); put(buf, 13, hy + 3, h_sh)
            put(buf, 15, hy + 3, h_mid)
            # Soft hair-lock framing left cheek (x=9) with depth + subtle right temple whisp!
            put(buf, 9, hy + 3, h_mid); put(buf, 9, hy + 4, h_mid); put(buf, 9, hy + 5, h_tip if use_grad else h_sh)
            if hs == "long":
                put(buf, 9, hy + 6, h_tip if use_grad else h_deep)
                put(buf, 9, hy + 7, h_tip if use_grad else h_sh)
        else:
            if slug == "08_dragon_lancer":
                put(buf, 10, hy + 3, h_mid); put(buf, 12, hy + 3, h_mid); put(buf, 13, hy + 3, h_sh); put(buf, 15, hy + 3, h_mid)
            elif slug == "11_nebula_mage":
                put(buf, 10, hy + 3, h_mid); put(buf, 12, hy + 3, h_mid); put(buf, 13, hy + 3, h_mid); put(buf, 15, hy + 3, h_mid)
            else:
                put(buf, 10, hy + 3, h_mid); put(buf, 13, hy + 3, h_mid); put(buf, 15, hy + 3, h_mid)

        if use_grad and not use_bangs:
            put(buf, 9, hy + 5, h_tip); put(buf, 9, hy + 6, h_tip)
    else:
        # ------------------------------------------------------------------
        # BACK-VIEW HAIR DETAIL (Huge Quality Upgrade Across Tiers 1..5!)
        # ------------------------------------------------------------------
        rect(buf, 9, hy + 5, 15, hy + 7, h_sh)
        put(buf, 15, hy + 4, SKIN_SH); put(buf, 15, hy + 5, SKIN)

        if use_halo:
            # Curved back-head angel-ring shine across upper crown!
            put(buf, 10, hy + 2, h_hi); put(buf, 11, hy + 2, h_hi); put(buf, 12, hy + 2, h_hi); put(buf, 13, hy + 2, h_hi)
            put(buf, 9, hy + 3, h_hi);  put(buf, 14, hy + 3, h_hi)

        if hs == "long":
            # Long cascading wavy back hair (y=hy+6..by+3/4)
            rect(buf, 8, hy + 6, 15, by + 3, h_mid)
            rect(buf, 9, by + 1, 14, by + 3, h_sh)
            if use_3tone:
                # Soft back-hair wave fold depth
                put(buf, 8, hy + 6, h_sh); put(buf, 11, by + 1, h_deep); put(buf, 13, by + 2, h_deep)
                put(buf, 10, hy + 7, h_hi); put(buf, 12, hy + 7, h_hi)
            if use_lush:
                # Fuller undulating wavy bottom hem (x=7..16, scalloped tips!)
                rect(buf, 7, hy + 6, 16, by + 3, h_mid)
                put(buf, 7, by + 2, h_sh); put(buf, 8, by + 3, h_mid); put(buf, 10, by + 3, h_sh)
                put(buf, 12, by + 3, h_mid); put(buf, 14, by + 3, h_sh); put(buf, 15, by + 2, h_mid)
            if use_grad:
                # Lush vertical strand stripes + dreamy two-tone pastel wavy tips!
                for sx in (8, 10, 12, 14):
                    put(buf, sx, hy + 7, h_sh if sx % 4 == 0 else h_mid)
                    put(buf, sx, by + 1, h_tip)
                    put(buf, sx, by + 2, h_tip)
                for sx in (9, 11, 13):
                    put(buf, sx, by + 2, h_tip if sx != 11 else h_sh)
                if use_lush:
                    put(buf, 7, by + 2, h_tip); put(buf, 8, by + 3, h_tip); put(buf, 12, by + 3, h_tip); put(buf, 15, by + 2, h_tip)
        else:
            # Bob back hair (02, 05) — crisp rounded bob undercut & C-curl volume!
            if use_3tone:
                put(buf, 10, hy + 5, h_mid); put(buf, 12, hy + 5, h_mid); put(buf, 9, hy + 6, h_deep); put(buf, 14, hy + 6, h_deep)
            if use_lush:
                put(buf, 7, hy + 5, h_mid); put(buf, 7, hy + 6, h_sh); put(buf, 15, hy + 6, h_sh)
            if use_grad:
                rect(buf, 9, hy + 6, 15, hy + 7, h_tip); put(buf, 11, hy + 6, h_sh)

    # ------------------------------------------------------------------
    # 5. APPROVED PROPOSAL-5 HEADGEAR (100% Identical to Main!)
    # ------------------------------------------------------------------
    if hg == "bow_navy":
        bx = 9 if not is_back else 14
        dx_t = 1 if is_back else -1
        put(buf, bx, hy + 1, NAVY_C); put(buf, bx + dx_t, hy + 1, NAVY_C); put(buf, bx + dx_t, hy + 2, NAVY_C)
        put(buf, bx, hy + 2, GOLD_H); put(buf, bx + 2 * dx_t, hy + 2, NAVY_C); put(buf, bx + 2 * dx_t, hy + 3, GOLD_H)
    elif slug == "02_lance_knight":
        px = 9 if not is_back else 14
        put(buf, px, hy + 1, GOLD_H); put(buf, px + (-1 if not is_back else 1), hy + 1, WHITE)
    elif hg == "beret":
        rect(buf, 9, hy - 3, 15, hy - 2, WHITE); rect(buf, 8, hy - 2, 16, hy + 1, WHITE); rect(buf, 8, hy, 16, hy + 1, NAVY_C)
        cx_b = 12 if not is_back else 11
        put(buf, cx_b, hy - 2, GOLD_H); put(buf, cx_b, hy - 1, GOLD); put(buf, 8 if not is_back else 16, hy + 1, WHITE)
    elif hg == "flower":
        px = 9 if not is_back else 14
        dx_f = 1 if not is_back else -1
        put(buf, px, hy, WHITE); put(buf, px, hy + 1, WHITE); put(buf, px, hy + 2, (112, 138, 86, 255))
        put(buf, px + dx_f, hy + 1, (226, 136, 128, 255)); put(buf, px - dx_f, hy + 1, (238, 154, 144, 255))
    elif hg == "dragon_horns":
        put(buf, 9, hy - 1, (54, 48, 64, 255)); put(buf, 8, hy - 2, (54, 48, 64, 255)); put(buf, 8, hy - 3, (78, 70, 96, 255)); put(buf, 9, hy, GOLD_H)
        put(buf, 15, hy - 1, (54, 48, 64, 255)); put(buf, 16, hy - 2, (54, 48, 64, 255)); put(buf, 16, hy - 3, (78, 70, 96, 255)); put(buf, 15, hy, GOLD_H)
    elif hg == "star_cap":
        rect(buf, 8, hy - 1, 16, hy + 2, (42, 50, 88, 255))
        cx_t = 12 if not is_back else 11
        put(buf, cx_t, hy - 2, GOLD_H); put(buf, cx_t - 1, hy - 1, GOLD); put(buf, cx_t + 1, hy - 1, GOLD)
        put(buf, 10, hy, GOLD_H); put(buf, 14, hy, GOLD_H)

    # 6. Sleek tucked arm
    if slug in ("01_guardian", "02_lance_knight", "03_hammer_knight"):
        sleeve_col, hand_col = WHITE, WHITE_S
    elif slug == "08_dragon_lancer":
        sleeve_col, hand_col = WHITE, (52, 46, 72, 255)
    else:
        sleeve_col, hand_col = WHITE, SKIN
    r_arm_dy = (1 if walk_step == 2 else (0 if walk_step != 0 else -1)) if walk_step is not None else 0
    put(buf, 15, by + 1 + max(0, r_arm_dy), sleeve_col)
    put(buf, 15, by + 2 + max(0, r_arm_dy), hand_col)

    return base12.apply_sephiria_outline(buf)


def render_dir(meta: dict, tier: int, dk: str, head_dy=0, body_dy=0, walk_step=None) -> Image.Image:
    is_back = dk in ("back_left", "back_right")
    arr = draw_hair_tier_right(meta, tier, is_back=is_back, head_dy=head_dy, body_dy=body_dy, walk_step=walk_step)
    if dk in ("front_left", "back_left"):
        arr = arr[:, ::-1, :].copy()
    return Image.fromarray(arr, "RGBA")


def composite_weapon(slug: str, body_im: Image.Image, dk: str, dy=0) -> Image.Image:
    eq_sz = 44
    canvas = Image.new("RGBA", (eq_sz, eq_sz), (0, 0, 0, 0))
    bx, by = 10, 14
    cx, cy = 22, 30
    facing_right = dk in ("front_right", "back_right")
    is_back = dk in ("back_left", "back_right")

    m_fn, o_fn, m_off, o_off, off_front, main_behind = WEAP_MAP[slug]
    main_im = Image.open(WEAP_NAT / m_fn).convert("RGBA")
    off_im = Image.open(WEAP_NAT / o_fn).convert("RGBA") if o_fn else None

    m_use = main_im.copy()
    if not facing_right:
        m_use = m_use.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
    ox_m, oy_m = m_off
    if not facing_right:
        ox_m = -ox_m
    mx = cx + ox_m - m_use.width // 2
    my = cy + oy_m + dy - m_use.height // 2

    o_use = None
    ox = oy = 0
    if off_im is not None and o_off is not None:
        o_use = off_im.copy()
        if not facing_right:
            o_use = o_use.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
        ox_o, oy_o = o_off
        if not facing_right:
            ox_o = -ox_o
        ox = cx + ox_o - o_use.width // 2
        oy = cy + oy_o + dy - o_use.height // 2

    if is_back:
        if main_behind:
            canvas.alpha_composite(body_im, (bx, by))
            canvas.alpha_composite(m_use, (mx, my))
        else:
            if o_use is not None:
                canvas.alpha_composite(o_use, (ox, oy))
            canvas.alpha_composite(m_use, (mx, my))
            canvas.alpha_composite(body_im, (bx, by))
    else:
        if o_use is not None and not off_front:
            canvas.alpha_composite(o_use, (ox, oy))
        if main_behind:
            canvas.alpha_composite(m_use, (mx, my))
        canvas.alpha_composite(body_im, (bx, by))
        if o_use is not None and off_front:
            canvas.alpha_composite(o_use, (ox, oy))
        if not main_behind:
            canvas.alpha_composite(m_use, (mx, my))
    return canvas


def png_b64(im: Image.Image) -> str:
    buf = io.BytesIO()
    im.save(buf, format="PNG")
    return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode("ascii")


def build_mini_stage(eq_map: dict[str, dict[str, list[Image.Image]]], fi: int = 0) -> Image.Image:
    sw, sh = 240, 60
    bg = np.zeros((sh, sw, 4), dtype=np.uint8)
    GRASS_D, GRASS_M = (74, 108, 66, 255), (94, 132, 78, 255)
    DIRT_M = (124, 90, 56, 255)
    bg[:, :] = GRASS_D
    rng = np.random.default_rng(101)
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
    dks = ["front_right", "front_right", "front_right", "front_left", "front_left", "front_left"]
    foot_y = 43
    for slug, cx, dk in zip(SELECTED_SLUGS, xs, dks):
        dr.ellipse([cx - 5, foot_y - 1, cx + 5, foot_y + 1], fill=(86, 60, 36, 255))
        sp = eq_map[slug][dk][fi]
        frame.alpha_composite(sp, (cx - 22, foot_y - 35))
    return frame


TIERS = [
    {
        "id": "기준", "tier": 0, "slug": "00_current_base",
        "title": "현재 기준본 (Playable12-Sephiria-Tiny/index.html 그대로)",
        "desc": "기존 파일은 전혀 건드리지 않았으며, 아래 1~5번 머리카락 디테일 차이를 바로 비교하기 위한 기준선입니다.",
    },
    {
        "id": "1", "tier": 1, "slug": "01_clean_3tone",
        "title": "퀄리티 1. 절제된 3단 입체 음영 (Clean 3-Tone)",
        "desc": "세피리아 깔끔함 최우선 · 정수리 밝은 톤 + 기본색 + 옆/밑 짙은 그림자 3단 볼륨으로 납작함만 자연스럽게 해소",
    },
    {
        "id": "2", "tier": 2, "slug": "02_glossy_halo_bangs",
        "title": "퀄리티 2. 윤기 천사링 + 가닥 앞·옆머리 (Glossy Halo)",
        "desc": "정수리 아치형 천사링 광택 + 이마와 뺨을 자연스럽게 감싸는 가닥 앞머리·사이드 록 + 뒷머리 빛결 추가",
    },
    {
        "id": "3", "tier": 3, "slug": "03_lush_wave_silhouette",
        "title": "퀄리티 3. 풍성한 웨이브·C컬 실루엣 확장 (Lush Silhouette)",
        "desc": "외곽 실루엣 자체를 1~2px 풍성하게 확장 · 긴머리 물결 컬·반대편 옆머리·단발 C컬·뒷머리 웨이브 밑단 강화",
    },
    {
        "id": "4", "tier": 4, "slug": "04_twotone_gradient",
        "title": "퀄리티 4. 원화 투톤 그라데이션 & 머릿결 (Two-Tone Gradient)",
        "desc": "공식 원화 특유의 파스텔 투톤(은백→라벤더, 금발→꿀금발, 남보라→연보라 등) 색감 그라데이션과 세로 결 밀도 강화",
    },
    {
        "id": "5", "tier": 5, "slug": "05_master_full_detail",
        "title": "퀄리티 5. 풀 디테일 마스터 (천사링 + 풍성 웨이브 + 투톤 결)",
        "desc": "1~4의 모든 머리카락 기법을 24×24 안에서 균형 있게 통합한 최고 밀도 버전 (정면·후면·무기 대비 모두 최적화)",
    },
]


def main():
    if OUT_ROOT.exists():
        shutil.rmtree(OUT_ROOT)
    OUT_ROOT.mkdir(parents=True, exist_ok=True)

    BOUNCE_4F = [(0, 0), (-1, -1), (0, 0), (1, 0)]
    results = []

    for t in TIERS:
        tdir = OUT_ROOT / t["slug"]
        tdir.mkdir(parents=True, exist_ok=True)
        ui_all, uw_all, ei_all, ew_all = {}, {}, {}, {}
        for slug in SELECTED_SLUGS:
            meta = META_BY_SLUG[slug]
            ui_all[slug], uw_all[slug], ei_all[slug], ew_all[slug] = {}, {}, {}, {}
            for dk, _ in DIRS:
                ui, uw, ei, ew = [], [], [], []
                for fi, (hdy, bdy) in enumerate(BOUNCE_4F):
                    im = render_dir(meta, t["tier"], dk, head_dy=hdy, body_dy=bdy, walk_step=None)
                    eim = composite_weapon(slug, im, dk, dy=bdy)
                    ui.append(im); ei.append(eim)
                    if fi == 0:
                        im.save(tdir / f"{slug}_{dk}_unarmed.png")
                        eim.save(tdir / f"{slug}_{dk}_equipped.png")
                for wi in range(4):
                    wim = render_dir(meta, t["tier"], dk, walk_step=wi)
                    weim = composite_weapon(slug, wim, dk, dy=(-1 if wi in (1, 3) else 0))
                    uw.append(wim); ew.append(weim)
                ui_all[slug][dk] = ui; uw_all[slug][dk] = uw
                ei_all[slug][dk] = ei; ew_all[slug][dk] = ew

        stage = build_mini_stage(ei_all, fi=0)
        stage.resize((stage.width * 2, stage.height * 2), Image.Resampling.NEAREST).convert("RGB").save(
            tdir / f"Preview_{t['slug']}_Stage.png"
        )
        results.append({"spec": t, "ui": ui_all, "uw": uw_all, "ei": ei_all, "ew": ew_all, "stage": stage})
        print(f"Built [{t['id']}] {t['title']}")

    # Master Comparison Poster PNG: Front (FR) + Back (BR) close-ups + Equipped Stage!
    f_title = load_font(22, bold=True)
    f_sub   = load_font(13, bold=False)
    f_ctit  = load_font(15, bold=True)
    f_cdesc = load_font(11, bold=False)
    f_lbl   = load_font(10, bold=False)

    W = 1280
    row_h = 204
    H = 76 + len(TIERS) * (row_h + 10) + 14
    poster = Image.new("RGBA", (W, H), (20, 24, 24, 255))
    dr = ImageDraw.Draw(poster)
    dr.text((18, 14), "ASTELLA · 머리카락 디테일 5단계 퀄리티 비교 (기존 메인 본체 보존 · 24×24)", fill=(246, 218, 134, 255), font=f_title)
    dr.text((18, 44), "왼쪽: 6종 정면(FR) 4× 확대  |  가운데: 3종 후면(BR) 뒷머리 결 4× 확대  |  오른쪽: 무기 장착 인게임 실감 비교", fill=(166, 204, 166, 255), font=f_sub)

    back_picks = ["01_guardian", "08_dragon_lancer", "11_nebula_mage"]

    for idx, res in enumerate(results):
        sp = res["spec"]
        y0 = 74 + idx * (row_h + 10)
        is_base = sp["tier"] == 0
        fill_c = (38, 42, 46, 255) if is_base else (30, 38, 34, 255)
        out_c  = (120, 142, 164, 255) if is_base else (78, 106, 80, 255)
        badge_c = (160, 186, 216, 255) if is_base else (242, 200, 92, 255)
        dr.rounded_rectangle([16, y0, W - 16, y0 + row_h], radius=11, fill=fill_c, outline=out_c)
        dr.rounded_rectangle([26, y0 + 9, 64, y0 + 31], radius=6, fill=badge_c)
        dr.text((31 if is_base else 40, y0 + 11), sp["id"], fill=(22, 18, 30, 255), font=f_ctit)
        dr.text((74, y0 + 10), sp["title"], fill=(248, 244, 234, 255), font=f_ctit)
        dr.text((74, y0 + 33), sp["desc"], fill=(176, 206, 174, 255), font=f_cdesc)

        # 6 Front close-ups (3x = 72x72 crisp zoom!)
        for hi, slug in enumerate(SELECTED_SLUGS):
            meta = META_BY_SLUG[slug]
            bx = 26 + hi * 82
            by = y0 + 56
            dr.rounded_rectangle([bx, by, bx + 78, by + 136], radius=6, fill=(96, 74, 48, 255), outline=(128, 102, 66, 255))
            dr.ellipse([bx + 20, by + 98, bx + 58, by + 105], fill=(72, 52, 34, 255))
            im = res["ui"][slug]["front_right"][0].resize((72, 72), Image.Resampling.NEAREST)
            poster.alpha_composite(im, (bx + 3, by + 26))
            dr.text((bx + 4, by + 4), "정면", fill=(224, 206, 176, 255), font=f_lbl)
            dr.text((bx + 4, by + 116), f"{meta['num']} {meta['ko'][:4]}", fill=(246, 236, 212, 255), font=f_lbl)

        # 3 Back hair close-ups (BR 3x = 72x72!)
        for bi, slug in enumerate(back_picks):
            meta = META_BY_SLUG[slug]
            bx = 528 + bi * 82
            by = y0 + 56
            dr.rounded_rectangle([bx, by, bx + 78, by + 136], radius=6, fill=(76, 62, 52, 255), outline=(118, 96, 80, 255))
            dr.ellipse([bx + 20, by + 98, bx + 58, by + 105], fill=(56, 44, 36, 255))
            im = res["ui"][slug]["back_right"][0].resize((72, 72), Image.Resampling.NEAREST)
            poster.alpha_composite(im, (bx + 3, by + 26))
            dr.text((bx + 4, by + 4), "후면(뒷결)", fill=(214, 198, 232, 255), font=f_lbl)
            dr.text((bx + 4, by + 116), f"{meta['num']} {meta['ko'][:4]}", fill=(246, 236, 212, 255), font=f_lbl)

        # Right: Equipped in-game stage (strict integer 2x scale: 240x60 -> 480x120!)
        st_x, st_y = 776, y0 + 64
        st_2x = res["stage"].resize((480, 120), Image.Resampling.NEAREST)
        poster.alpha_composite(st_2x, (st_x, st_y))
        dr.rounded_rectangle([st_x, st_y, st_x + 480, st_y + 120], radius=7, outline=(108, 148, 96, 255), width=2)
        dr.text((st_x + 8, st_y + 4), "무기 장착 인게임 비교 (정수 2×)", fill=(236, 248, 228, 255), font=f_lbl)

    out_poster = OUT_ROOT / "Preview-5HairQualities-Comparison.png"
    poster.convert("RGB").save(out_poster)
    print("Saved 5 Hair Qualities Comparison Poster:", out_poster)

    # Interactive HTML Viewer (Base + 5 Hair Qualities, 4-Dir FR/FL/BL/BR + Idle/Walk + Equipped ON/OFF + Zoom 4x/5x!)
    payload = []
    for res in results:
        sp = res["spec"]
        hlist = []
        for slug in SELECTED_SLUGS:
            meta = META_BY_SLUG[slug]
            hlist.append({
                "num": meta["num"], "slug": slug, "ko": meta["ko"],
                "ui": {dk: [png_b64(im) for im in res["ui"][slug][dk]] for dk, _ in DIRS},
                "uw": {dk: [png_b64(im) for im in res["uw"][slug][dk]] for dk, _ in DIRS},
                "ei": {dk: [png_b64(im) for im in res["ei"][slug][dk]] for dk, _ in DIRS},
                "ew": {dk: [png_b64(im) for im in res["ew"][slug][dk]] for dk, _ in DIRS},
            })
        payload.append({"id": sp["id"], "title": sp["title"], "desc": sp["desc"], "isBase": sp["tier"] == 0, "heroes": hlist})

    html = f"""<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=920" />
<title>Astella · 머리카락 디테일 5단계 퀄리티 비교 (기존 보존)</title>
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
  .hcell {{ background: #6f5235; border: 1px solid #8a6946; border-radius: 7px; padding: 6px 2px 5px; text-align: center; }}
  .hcell img {{ image-rendering: pixelated; image-rendering: crisp-edges; display: block; margin: 0 auto; }}
  .hlbl {{ font-size: 10.5px; color: #f4e6cc; margin-top: 3px; font-weight: 700; }}
</style>
</head>
<body>
  <h1>ASTELLA · 머리카락 디테일 5단계 퀄리티 비교 (기존 메인 본체 보존)</h1>
  <div class="sub">맨 위 '기준'은 현재 메인 본체 그대로이며, 1~5번은 머리카락 음영·천사링·웨이브 실루엣·투톤 결을 단계별로 비교합니다.</div>
  <div class="bar">
    <button class="ebtn active" data-eq="0">🧍 비무장 확대 비교</button>
    <button class="ebtn" data-eq="1">⚔️ 무기 장착 비교</button>
    <div class="sep"></div>
    <button class="mbtn active" data-m="idle">🧍 대기 (4F)</button>
    <button class="mbtn" data-m="walk">🚶 걷기 (4F)</button>
    <div class="sep"></div>
    <button class="dbtn active" data-d="front_right">정면우</button>
    <button class="dbtn" data-d="front_left">정면좌</button>
    <button class="dbtn" data-d="back_left">후면좌(뒷결)</button>
    <button class="dbtn" data-d="back_right">후면우(뒷결)</button>
    <div class="sep"></div>
    <button id="btnPlay" class="active">▶ 재생 중</button>
    <button class="bgbtn active" data-bg="#6f5235">흙길</button>
    <button class="bgbtn" data-bg="#4a6c42">잔디</button>
    <button class="bgbtn" data-bg="#1d2536">다크</button>
  </div>
  <div id="root"></div>
<script>
const TIERS = {json.dumps(payload, ensure_ascii=False)};
let equipped = false;
let mode = "idle";
let curDir = "front_right";
let playing = true;
let frameIdx = 0;

const root = document.getElementById("root");
const refs = [];
for (const c of TIERS) {{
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
  const px = equipped ? 120 : 120;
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
document.querySelectorAll(".dbtn").forEach(b => b.onclick = () => {{
  curDir = b.dataset.d;
  document.querySelectorAll(".dbtn").forEach(x => x.classList.toggle("active", x === b));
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
    print("Saved 5 Hair Qualities HTML Viewer:", OUT_ROOT / "index.html")


if __name__ == "__main__":
    main()
