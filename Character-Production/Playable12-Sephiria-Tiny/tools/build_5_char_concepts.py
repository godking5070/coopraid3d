"""
Build 5 Character-Trait Enhancement Proposals (1 ~ 5) DIRECTLY ON TOP OF the approved
Playable12-Sephiria-Tiny/index.html (build_sephiria_12.py) 24x24 character base!

Zero character redesigns — 100% faithful to our approved 24x24 Sephiria tiny base + official Astella concept art.
Includes Row 0 (Current Base) directly above Proposals 1~5 for instant A/B comparison across 6 diverse heroes:
  01 수호기사, 03 성전 망치 기사, 05 음유시인, 07 쌍검 암살자, 08 용창사, 11 성운술사

5 Proposals (all 24x24, 4 diagonal directions, Idle 4F + Walk 4F, Unarmed & Weapon-Equipped):
  1. 헤어·머리장식 실루엣 특화 — 원화의 웨이브 긴머리/땋은머리/나비귀 리본/용뿔/별빛 베일 실루엣을 1~2px 섬세하게 강조
  2. 눈매·표정 개성 특화 — 직업별 눈빛(당당한 빛·순한 눈매·날카로운 암살자 눈·몽환적 별눈)과 앞머리 분위기 차별화
  3. 의상·시그니처 장식 특화 — 가슴 리본·어깨 망토·나비 허리장식·라일락 프릴·퍼프 소매·성운 문양을 깔끔하게 반영
  4. 직업별 포즈·동세 개성 — 기사 위엄·암살자 낮은 스탠스·음유시인 경쾌함·성운술사 공중 부유 등 자세/움직임 차별화
  5. 밸런스 통합 완성형 — 1~4의 과하지 않은 핵심 포인트만 캐릭터당 1~2px씩 정교하게 조합 (무기 분리 대비 100% 유지)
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
OUT_ROOT  = SEPH_ROOT / "Concept-5Styles"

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
GOLD_S  = base12.GOLD_S
BOOT_W  = base12.BOOT_W
BOOT_D  = base12.BOOT_D
WOOD    = base12.WOOD
SHINE   = (248, 246, 250, 255)   # Subtle soft character highlight (calmer than weapon #ffffff)
GOLD_H  = (232, 198, 114, 255)
NAVY_C  = (40, 54, 98, 255)
LILAC_H = (190, 158, 232, 255)
TIGHT_D = (62, 54, 78, 255)

SELECTED_SLUGS = [
    "01_guardian",
    "03_hammer_knight",
    "05_bard",
    "07_dual_blade",
    "08_dragon_lancer",
    "11_nebula_mage",
]
META_BY_SLUG = {m["slug"]: m for m in base12.ROSTER}

WEAP_MAP = {
    "01_guardian":      ("01_guardian_mainhand_equipped.png", "01_guardian_offhand_equipped.png", [11, -3], [-6, 2], True, False),
    "03_hammer_knight": ("03_hammer_knight_mainhand_equipped.png", None, [-2, -6], None, False, True),
    "05_bard":          ("05_bard_mainhand.png", None, [11, -1], None, False, False),
    "07_dual_blade":    ("07_dual_blade_mainhand_equipped.png", "07_dual_blade_offhand_equipped.png", [10, -4], [-9, -3], False, False),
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


def draw_variant_right(
    meta: dict,
    variant: str,
    is_back: bool,
    head_dy: int = 0,
    body_dy: int = 0,
    walk_step: int | None = None,
) -> np.ndarray:
    """
    Draw the EXACT build_sephiria_12.py 24x24 base sprite and layer controlled, clean character-trait
    enhancements according to `variant` ('base', 'v1_hair', 'v2_eyes', 'v3_outfit', 'v4_stance', 'v5_balanced').
    """
    if variant == "base":
        return base12.draw_facing_right_34(meta, is_back=is_back, head_dy=head_dy, body_dy=body_dy, walk_step=walk_step)

    slug = meta["slug"]
    hair = meta["hair"]
    hair_s = meta["hair_s"]
    eye = meta["eye"]
    body = meta["body"]
    body_s = meta["body_s"]
    trim = meta["trim"]
    cape = meta["cape"]
    hg = meta["headgear"]
    hs = meta["hair_style"]

    use_hair   = variant in ("v1_hair", "v5_balanced")
    use_eyes   = variant in ("v2_eyes", "v5_balanced")
    use_outfit = variant in ("v3_outfit", "v5_balanced")
    use_stance = variant in ("v4_stance", "v5_balanced")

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

    # Variant 4 / 5: subtle class-specific vertical stance personality!
    stance_dx = 0
    hover_dy = 0
    crouch_dy = 0
    if use_stance:
        if slug == "11_nebula_mage":
            hover_dy = -1  # Graceful caster levitation (1px float!)
        elif slug == "07_dual_blade":
            crouch_dy = 1 if (walk_step is None and head_dy == 0) else 0  # Nimble low assassin crouch!
        elif slug == "05_bard":
            hover_dy = -1 if (head_dy < 0 or walk_step in (1, 3)) else 0

    hy = 7 + head_dy + hover_dy + crouch_dy
    by = 14 + body_dy + hover_dy + crouch_dy
    fy = 19 + hover_dy

    buf = np.zeros((24, 24, 4), dtype=np.uint8)

    # ------------------------------------------------------------------
    # 1. BACK LAYER (Hair volume, veil, cape — enriched in v1 / v4 / v5!)
    # ------------------------------------------------------------------
    if hg == "star_cap":
        rect(buf, 6 - hair_trail, hy + 2, 9, hy + 7, cape)
        put(buf, 5 - hair_trail, hy + 4, cape)
        if use_hair or use_stance:
            # Flowing translucent lavender-white veil streaming gracefully down back!
            rect(buf, 5 - hair_trail, hy + 3, 8, by + 4, cape)
            put(buf, 4 - hair_trail, by + 1, cape)
            put(buf, 4 - hair_trail, by + 3, GOLD_H)  # golden diamond veil weight from official art!

    if hs == "long":
        rect(buf, 7 - hair_trail, hy + 4, 9, by + 4, hair_s)
        put(buf, 7 - hair_trail, by + 2, hair)
        if use_hair:
            # Soft billowing wavy long-hair curl (faithful to official wavy hair volume!)
            put(buf, 6 - hair_trail, by + 1, hair)
            put(buf, 6 - hair_trail, by + 2, hair_s)
            put(buf, 6 - hair_trail, by + 3, hair)
            if slug == "08_dragon_lancer":
                # Signature indigo -> pastel lavender hair-tip gradient from official concept art!
                put(buf, 6 - hair_trail, by + 2, hair_s)
                put(buf, 7 - hair_trail, by + 3, hair_s)
    elif use_hair and slug == "05_bard":
        # Cute bouncy bob-hair curl flare on back-left!
        put(buf, 7 - hair_trail, hy + 5, hair)
        put(buf, 7 - hair_trail, hy + 6, hair_s)

    if slug in ("01_guardian", "03_hammer_knight", "07_dual_blade", "08_dragon_lancer"):
        rect(buf, 7 - hair_trail, by + 1, 9, by + 5, cape)
        if use_stance:
            # Subtle 1px fluttering cape tail corner on knights/lancer/assassin!
            put(buf, 6 - hair_trail, by + 3, cape)
            put(buf, 6 - hair_trail, by + 4, GOLD if slug != "07_dual_blade" else LILAC_H)

    # ------------------------------------------------------------------
    # 2. FEET (Base + class-specific boot/tights & stance width in v3/v4!)
    # ------------------------------------------------------------------
    boot_main = BOOT_W
    boot_sh   = BOOT_D
    if use_outfit and slug == "07_dual_blade":
        boot_main = (64, 54, 86, 255)   # Official dark purple assassin boots!
        boot_sh   = (42, 34, 60, 255)

    if walk_step is None:
        if use_stance and slug in ("03_hammer_knight", "07_dual_blade"):
            # Wide grounded heavy-hammer / agile assassin combat stance!
            rect(buf, 8, fy, 10, fy + 2, boot_main); put(buf, 8, fy, boot_sh)
            rect(buf, 14, fy, 16, fy + 2, boot_main); put(buf, 14, fy, boot_sh)
        elif use_stance and slug == "05_bard":
            # Light jaunty musical step stance (back toe lightly lifted!)
            rect(buf, 9, fy, 11, fy + 2, boot_main); put(buf, 9, fy, boot_sh)
            rect(buf, 13, fy, 15, fy + 1, boot_main); put(buf, 14, fy + 1, boot_sh)
        else:
            rect(buf, 9, fy, 11, fy + 2, boot_main); put(buf, 9, fy, boot_sh)
            rect(buf, 13, fy, 15, fy + 2, boot_main); put(buf, 13, fy, boot_sh)
    elif walk_step == 0:
        rect(buf, 8, fy - 1, 10, fy + 1, boot_sh); put(buf, 8, fy, boot_main)
        rect(buf, 14, fy, 16, fy + 2, boot_main); put(buf, 14, fy, boot_sh)
    elif walk_step == 1:
        rect(buf, 10, fy - 1, 12, fy + 1, boot_main); rect(buf, 12, fy, 14, fy + 1, boot_sh)
    elif walk_step == 2:
        rect(buf, 9, fy, 11, fy + 2, boot_main); put(buf, 9, fy, boot_sh)
        rect(buf, 14, fy - 1, 16, fy + 1, boot_sh); put(buf, 15, fy, boot_main)
    elif walk_step == 3:
        rect(buf, 10, fy, 12, fy + 1, boot_sh); rect(buf, 12, fy - 1, 14, fy + 1, boot_main)

    # ------------------------------------------------------------------
    # 3. COMPACT SEPHIRIA BODY (Base 6px torso + clean signature outfit cues in v3/v5!)
    # ------------------------------------------------------------------
    rect(buf, 9, by, 15, by + 5, body)
    rect(buf, 9, by + 1, 10, by + 5, body_s)

    if not is_back:
        if slug in ("01_guardian", "03_hammer_knight", "08_dragon_lancer"):
            rect(buf, 9, by, 15, by + 2, WHITE)
            rect(buf, 9, by + 1, 10, by + 2, WHITE_S)
            put(buf, 12, by + 2, GOLD)
            if use_outfit:
                if slug == "01_guardian":
                    # Official navy neck bow + split white coat side-panels + golden tabard crest!
                    put(buf, 12, by, NAVY_C); put(buf, 13, by, NAVY_C)
                    put(buf, 10, by + 3, WHITE); put(buf, 14, by + 3, WHITE)
                    put(buf, 12, by + 3, GOLD_H)
                elif slug == "03_hammer_knight":
                    # Official white shoulder capelet + twin front braids resting on white armor!
                    rect(buf, 8, by, 16, by + 2, WHITE); put(buf, 8, by + 1, WHITE_S)
                    put(buf, 10, by + 1, hair); put(buf, 14, by + 1, hair)
                    put(buf, 12, by + 2, GOLD_H); put(buf, 12, by + 3, GOLD)
                elif slug == "08_dragon_lancer":
                    # Official high white collar breastplate + dark armored shoulders + gold belt gem!
                    put(buf, 9, by, body_s); put(buf, 14, by, body_s)
                    rect(buf, 11, by, 14, by + 2, WHITE)
                    put(buf, 12, by + 2, GOLD_H); put(buf, 12, by + 4, WHITE)
        elif slug == "05_bard":
            rect(buf, 10, by, 15, by + 1, trim)
            rect(buf, 9, by + 2, 15, by + 5, body_s)
            put(buf, 12, by + 1, GOLD)
            if use_outfit:
                # Official sage scalloped collar + cream layered apron/hem!
                rect(buf, 9, by, 15, by + 1, trim)
                rect(buf, 10, by + 1, 14, by + 2, body)
                put(buf, 12, by + 1, GOLD_H)
                rect(buf, 9, by + 4, 15, by + 5, body)
        elif slug == "07_dual_blade":
            rect(buf, 12, by + 1, 14, by + 4, trim)
            if use_outfit:
                # Official lilac butterfly waist clasp + lilac ruffled underskirt hem!
                rect(buf, 9, by, 15, by + 4, body)
                rect(buf, 9, by + 1, 10, by + 4, body_s)
                put(buf, 11, by + 2, LILAC_H); put(buf, 12, by + 2, GOLD_H); put(buf, 13, by + 2, LILAC_H)
                rect(buf, 9, by + 4, 15, by + 5, LILAC_H)
        elif slug == "11_nebula_mage":
            rect(buf, 9, by + 4, 15, by + 5, GOLD)
            if use_outfit:
                # Official puffy white sleeves + golden crescent/star chest & skirt emblem!
                put(buf, 9, by + 1, WHITE); put(buf, 9, by + 2, WHITE_S)
                put(buf, 14, by + 1, WHITE); put(buf, 15, by + 2, WHITE)
                put(buf, 12, by + 1, GOLD_H); put(buf, 12, by + 3, GOLD_H)
                rect(buf, 9, by + 4, 15, by + 5, GOLD_H)
    else:
        rect(buf, 9, by, 15, by + 4, cape)
        rect(buf, 9, by + 3, 15, by + 4, trim)
        if slug == "05_bard":
            rect(buf, 11, by + 1, 13, by + 3, body_s)
        elif use_outfit and slug == "07_dual_blade":
            rect(buf, 9, by + 3, 15, by + 5, LILAC_H)
        elif use_outfit and slug == "11_nebula_mage":
            rect(buf, 8, by, 16, by + 4, cape); rect(buf, 8, by + 3, 16, by + 4, GOLD_H)

    # ------------------------------------------------------------------
    # 4. ADORABLE SEPHIRIA 8px HEAD + EXPRESSIVE EYES (v2 / v5!)
    # ------------------------------------------------------------------
    rect(buf, 9, hy, 15, hy + 1, hair)
    rect(buf, 8, hy + 1, 16, hy + 7, hair)
    rect(buf, 8, hy + 3, 9, hy + 7, hair_s)
    if use_hair:
        # Subtle soft hair crown shine & cute side hair strands (1-2px!)
        hl = tuple(min(255, c + 18) for c in hair[:3]) + (255,)
        put(buf, 11, hy + 1, hl); put(buf, 12, hy + 1, hl)
        if slug == "01_guardian":
            put(buf, 11, hy - 1, hl)  # tiny soft wavy ahoge from official art!

    if not is_back:
        rect(buf, 10, hy + 3, 16, hy + 7, SKIN)
        # Bangs framing forehead (character-specific in v2/v5!)
        if use_eyes:
            if slug == "07_dual_blade":
                # Sleek asymmetrical cool assassin side-bangs!
                put(buf, 10, hy + 3, hair); put(buf, 11, hy + 3, hair_s); put(buf, 15, hy + 3, hair)
            elif slug == "08_dragon_lancer":
                # Sharp split dragon-knight bangs!
                put(buf, 10, hy + 3, hair); put(buf, 12, hy + 3, hair); put(buf, 13, hy + 3, hair_s); put(buf, 15, hy + 3, hair)
            elif slug == "11_nebula_mage":
                # Soft arched starry bangs!
                put(buf, 10, hy + 3, hair); put(buf, 12, hy + 3, hair); put(buf, 13, hy + 3, hair); put(buf, 15, hy + 3, hair)
            else:
                put(buf, 10, hy + 3, hair); put(buf, 13, hy + 3, hair); put(buf, 15, hy + 3, hair)
        else:
            put(buf, 10, hy + 3, hair); put(buf, 13, hy + 3, hair); put(buf, 15, hy + 3, hair)

        put(buf, 10, hy + 6, BLUSH)
        put(buf, 15, hy + 6, BLUSH)

        # Symmetrical 1x2 Sephiria Eyes — enriched with subtle character-specific mood in v2/v5!
        if not use_eyes:
            put(buf, 11, hy + 4, OUTLINE); put(buf, 11, hy + 5, eye)
            put(buf, 14, hy + 4, OUTLINE); put(buf, 14, hy + 5, eye)
        else:
            eye_bright = tuple(min(255, c + 48) for c in eye[:3]) + (255,)
            if slug == "01_guardian":
                # Noble bright knight eyes with crisp subtle star-glint!
                put(buf, 11, hy + 4, OUTLINE); put(buf, 11, hy + 5, eye_bright)
                put(buf, 14, hy + 4, OUTLINE); put(buf, 14, hy + 5, eye_bright)
                put(buf, 10, hy + 4, SHINE);   put(buf, 13, hy + 4, SHINE)
            elif slug == "03_hammer_knight":
                # Gentle soft droopy-cute eyes + warm blush (official art shy-sweet expression!)
                put(buf, 11, hy + 4, eye); put(buf, 11, hy + 5, OUTLINE)
                put(buf, 14, hy + 4, eye); put(buf, 14, hy + 5, OUTLINE)
                put(buf, 10, hy + 5, BLUSH); put(buf, 15, hy + 5, BLUSH)
            elif slug == "05_bard":
                # Sunny sparkling emerald bard eyes (clean warm blush on cheeks, zero stray chin dot!)
                put(buf, 11, hy + 4, OUTLINE); put(buf, 11, hy + 5, eye_bright)
                put(buf, 14, hy + 4, OUTLINE); put(buf, 14, hy + 5, eye_bright)
                put(buf, 10, hy + 5, BLUSH);   put(buf, 15, hy + 5, BLUSH)
            elif slug == "07_dual_blade":
                # Cool sharp cat-like assassin gaze (subtle outer upper lash!)
                put(buf, 10, hy + 4, OUTLINE); put(buf, 11, hy + 4, OUTLINE); put(buf, 11, hy + 5, eye_bright)
                put(buf, 15, hy + 4, OUTLINE); put(buf, 14, hy + 4, OUTLINE); put(buf, 14, hy + 5, eye_bright)
            elif slug == "08_dragon_lancer":
                # Proud fierce dragon-lancer eyes with crisp intense blue iris!
                put(buf, 11, hy + 4, OUTLINE); put(buf, 11, hy + 5, eye_bright)
                put(buf, 14, hy + 4, OUTLINE); put(buf, 14, hy + 5, eye_bright)
                put(buf, 11, hy + 3, hair_s);  put(buf, 14, hy + 3, hair_s)
            elif slug == "11_nebula_mage":
                # Dreamy starry cosmic eyes (crisp soft white twinkle beside luminous indigo-violet iris!)
                put(buf, 11, hy + 4, OUTLINE); put(buf, 11, hy + 5, eye_bright)
                put(buf, 14, hy + 4, OUTLINE); put(buf, 14, hy + 5, eye_bright)
                put(buf, 10, hy + 4, SHINE);   put(buf, 13, hy + 4, SHINE)
    else:
        rect(buf, 9, hy + 5, 15, hy + 7, hair_s)
        put(buf, 15, hy + 4, SKIN_SH); put(buf, 15, hy + 5, SKIN)
        if hs == "long":
            rect(buf, 8, hy + 7, 15, by + 3, hair)
            rect(buf, 9, by + 1, 14, by + 3, hair_s)

    # ------------------------------------------------------------------
    # 5. ICONIC HEADGEAR (Base + extra recognizable silhouette in v1 / v5!)
    # ------------------------------------------------------------------
    if hg == "bow_navy":
        bx = 9 if not is_back else 14
        put(buf, bx, hy + 1, NAVY_C)
        put(buf, bx + (1 if is_back else -1), hy + 2, NAVY_C)
        put(buf, bx, hy + 2, GOLD)
        if use_hair:
            # Official trailing navy-gold star ribbon tails streaming gently!
            dx_t = 1 if is_back else -1
            put(buf, bx + dx_t, hy + 1, NAVY_C)
            put(buf, bx + 2 * dx_t, hy + 2, NAVY_C)
            put(buf, bx + 2 * dx_t, hy + 3, GOLD_H)
    elif hg == "beret":
        rect(buf, 8, hy - 2, 16, hy + 1, WHITE)
        rect(buf, 8, hy, 16, hy + 1, NAVY_C)
        put(buf, 12 if not is_back else 11, hy - 1, GOLD)
        if use_hair:
            # Rounder plush beret crown + clear gold cross + side ribbon!
            rect(buf, 9, hy - 3, 15, hy - 2, WHITE)
            put(buf, 12 if not is_back else 11, hy - 2, GOLD_H)
            put(buf, 8 if not is_back else 16, hy + 1, WHITE)
    elif hg == "flower":
        px = 9 if not is_back else 14
        put(buf, px, hy + 1, WHITE)
        put(buf, px, hy + 2, (112, 138, 86, 255))
        put(buf, px + (1 if not is_back else -1), hy + 1, (226, 136, 128, 255))
        if use_hair:
            # Larger crisp floral hairpin + leaf!
            put(buf, px, hy, WHITE); put(buf, px + (-1 if not is_back else 1), hy + 1, (238, 154, 144, 255))
    elif hg == "ribbon_violet":
        put(buf, 8, hy, (156, 120, 200, 255)); put(buf, 8, hy - 1, GOLD)
        put(buf, 15, hy, (156, 120, 200, 255)); put(buf, 15, hy - 1, GOLD)
        if use_hair:
            # Iconic tall pointed dark-violet butterfly ear-headpieces from official concept art!
            put(buf, 7, hy - 2, body_s); put(buf, 8, hy - 2, body); put(buf, 7, hy - 1, LILAC_H); put(buf, 8, hy, LILAC_H)
            put(buf, 16, hy - 2, body_s); put(buf, 15, hy - 2, body); put(buf, 16, hy - 1, LILAC_H); put(buf, 15, hy, LILAC_H)
    elif hg == "dragon_horns":
        put(buf, 9, hy - 1, (54, 48, 64, 255)); put(buf, 8, hy - 2, (54, 48, 64, 255))
        put(buf, 15, hy - 1, (54, 48, 64, 255)); put(buf, 16, hy - 2, (54, 48, 64, 255))
        if use_hair:
            # Slightly taller curved dragon horns + golden horn rings!
            put(buf, 8, hy - 3, (78, 70, 96, 255)); put(buf, 9, hy, GOLD_H)
            put(buf, 16, hy - 3, (78, 70, 96, 255)); put(buf, 15, hy, GOLD_H)
    elif hg == "star_cap":
        rect(buf, 8, hy - 1, 16, hy + 2, (42, 50, 88, 255))
        put(buf, 12 if not is_back else 11, hy - 1, GOLD)
        put(buf, 10, hy, GOLD); put(buf, 14, hy, GOLD)
        if use_hair:
            # Iconic golden star-peak tiara crown!
            cx_t = 12 if not is_back else 11
            put(buf, cx_t, hy - 2, GOLD_H); put(buf, cx_t - 1, hy - 1, GOLD); put(buf, cx_t + 1, hy - 1, GOLD)

    # ------------------------------------------------------------------
    # 6. SLEEK TUCKED ARM (Unchanged clean weapon-ready silhouette)
    # ------------------------------------------------------------------
    if slug in ("01_guardian", "03_hammer_knight"):
        sleeve_col, hand_col = WHITE, WHITE_S
    elif slug in ("07_dual_blade", "08_dragon_lancer"):
        sleeve_col = WHITE if slug != "07_dual_blade" else body
        hand_col = (52, 46, 72, 255)
    else:
        sleeve_col, hand_col = WHITE, SKIN

    r_arm_dy = (1 if walk_step == 2 else (0 if walk_step != 0 else -1)) if walk_step is not None else 0
    put(buf, 15, by + 1 + max(0, r_arm_dy), sleeve_col)
    put(buf, 15, by + 2 + max(0, r_arm_dy), hand_col)

    return base12.apply_sephiria_outline(buf)


def render_dir(meta: dict, variant: str, dk: str, head_dy=0, body_dy=0, walk_step=None) -> Image.Image:
    is_back = dk in ("back_left", "back_right")
    arr = draw_variant_right(meta, variant, is_back=is_back, head_dy=head_dy, body_dy=body_dy, walk_step=walk_step)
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
    sw, sh = 276, 60
    bg = np.zeros((sh, sw, 4), dtype=np.uint8)
    GRASS_D, GRASS_M = (74, 108, 66, 255), (94, 132, 78, 255)
    DIRT_M = (124, 90, 56, 255)
    bg[:, :] = GRASS_D
    rng = np.random.default_rng(101)
    for _ in range(130):
        bg[int(rng.integers(0, sh)), int(rng.integers(0, sw))] = GRASS_M
    bg[14:52, 8:sw - 8] = DIRT_M
    for x in range(10, sw - 10, 3):
        dy = (x * 7) % 3
        bg[13:15 + dy, x:x + 2] = GRASS_M
        bg[50 - dy:53, x:x + 2] = GRASS_M

    frame = Image.fromarray(bg, "RGBA")
    dr = ImageDraw.Draw(frame)
    xs = [26, 70, 114, 158, 204, 248]
    dks = ["front_right", "front_right", "front_right", "front_left", "front_left", "front_left"]
    foot_y = 43
    for slug, cx, dk in zip(SELECTED_SLUGS, xs, dks):
        dr.ellipse([cx - 5, foot_y - 1, cx + 5, foot_y + 1], fill=(86, 60, 36, 255))
        sp = eq_map[slug][dk][fi]
        frame.alpha_composite(sp, (cx - 22, foot_y - 35))
    return frame


PROPOSALS = [
    {
        "id": "기준", "slug": "00_current_base", "variant": "base",
        "title": "현재 기준본 (Playable12-Sephiria-Tiny/index.html)",
        "desc": "현재 마음에 들어하신 기본 24×24 세피리아 본체 그대로 — 아래 1~5번 시안과의 변화 폭을 바로 비교하는 기준선입니다.",
    },
    {
        "id": "1", "slug": "01_hair_silhouette", "variant": "v1_hair",
        "title": "시안 1. 헤어·머리장식 실루엣 특화",
        "desc": "기본 얼굴/몸통 유지 + 수호 웨이브·별리본 꼬리, 망치 둥근 베레모, 음유 꽃장식, 쌍검 뾰족 나비귀 리본, 용창 긴 뿔, 성운 티아라·긴 베일 강조",
    },
    {
        "id": "2", "slug": "02_eyes_expression", "variant": "v2_eyes",
        "title": "시안 2. 눈매·표정 개성 특화",
        "desc": "기본 실루엣 유지 + 수호 반짝눈, 망치 순둥한 처진눈·홍조, 음유 명랑눈, 쌍검 날카로운 고양이눈·사선앞머리, 용창 강한 눈빛, 성운 별빛 몽환눈",
    },
    {
        "id": "3", "slug": "03_costume_emblem", "variant": "v3_outfit",
        "title": "시안 3. 의상·시그니처 장식 특화",
        "desc": "기본 얼굴 유지 + 수호 남색 가슴리본·갑옷, 망치 흰 어깨망토·땋은머리, 음유 풀색카라, 쌍검 나비허리·라일락 프릴·어두운 부츠, 용창 화이트칼라, 성운 퍼프소매",
    },
    {
        "id": "4", "slug": "04_stance_motion", "variant": "v4_stance",
        "title": "시안 4. 직업별 포즈·동세 개성",
        "desc": "기본 외형 유지 + 수호/용창 흩날리는 망토, 망치 묵직한 넓은 보폭, 음유 경쾌한 스텝, 쌍검 낮은 암살자 자세, 성운술사 1px 공중 부유",
    },
    {
        "id": "5", "slug": "05_balanced_all", "variant": "v5_balanced",
        "title": "시안 5. 밸런스 통합 완성형 (1+2+3+4 핵심 조합)",
        "desc": "기존 index.html의 깔끔함·무기 대비는 100% 지키면서 헤어·눈매·의상·포즈의 핵심 개성만 1~2px씩 조화롭게 모두 반영",
    },
]


def main():
    if OUT_ROOT.exists():
        shutil.rmtree(OUT_ROOT)
    OUT_ROOT.mkdir(parents=True, exist_ok=True)

    BOUNCE_4F = [(0, 0), (-1, -1), (0, 0), (1, 0)]
    results = []

    for prop in PROPOSALS:
        cdir = OUT_ROOT / prop["slug"]
        cdir.mkdir(parents=True, exist_ok=True)
        ui_all, uw_all, ei_all, ew_all = {}, {}, {}, {}
        for slug in SELECTED_SLUGS:
            meta = META_BY_SLUG[slug]
            ui_all[slug], uw_all[slug], ei_all[slug], ew_all[slug] = {}, {}, {}, {}
            for dk, _ in DIRS:
                ui, uw, ei, ew = [], [], [], []
                for fi, (hdy, bdy) in enumerate(BOUNCE_4F):
                    im = render_dir(meta, prop["variant"], dk, head_dy=hdy, body_dy=bdy, walk_step=None)
                    eim = composite_weapon(slug, im, dk, dy=bdy)
                    ui.append(im); ei.append(eim)
                    if fi == 0:
                        im.save(cdir / f"{slug}_{dk}_unarmed.png")
                        eim.save(cdir / f"{slug}_{dk}_equipped.png")
                for wi in range(4):
                    wim = render_dir(meta, prop["variant"], dk, walk_step=wi)
                    weim = composite_weapon(slug, wim, dk, dy=(-1 if wi in (1, 3) else 0))
                    uw.append(wim); ew.append(weim)
                ui_all[slug][dk] = ui; uw_all[slug][dk] = uw
                ei_all[slug][dk] = ei; ew_all[slug][dk] = ew

        stage = build_mini_stage(ei_all, fi=0)
        stage.resize((stage.width * 2, stage.height * 2), Image.Resampling.NEAREST).convert("RGB").save(
            cdir / f"Preview_{prop['slug']}_Stage.png"
        )
        results.append({"spec": prop, "ui": ui_all, "uw": uw_all, "ei": ei_all, "ew": ew_all, "stage": stage})
        print(f"Built [{prop['id']}] {prop['title']}")

    # Master Side-by-Side Comparison Poster PNG (Current Base + 5 Proposals!)
    f_title = load_font(22, bold=True)
    f_sub   = load_font(13, bold=False)
    f_ctit  = load_font(15, bold=True)
    f_cdesc = load_font(11, bold=False)
    f_lbl   = load_font(10, bold=False)

    W = 1236
    row_h = 192
    H = 76 + len(PROPOSALS) * (row_h + 10) + 14
    poster = Image.new("RGBA", (W, H), (20, 24, 24, 255))
    dr = ImageDraw.Draw(poster)
    dr.text((18, 14), "ASTELLA · 현재 세피리아 본체(index.html) 기반 캐릭터 특성 강화 5가지 시안 비교", fill=(246, 218, 134, 255), font=f_title)
    dr.text((18, 44), "맨 위 '기준'이 현재 index.html 캐릭터이며, 1~5번은 컨셉과 비율을 그대로 지키면서 캐릭터 개성만 한 스푼씩 더한 시안입니다.", fill=(166, 204, 166, 255), font=f_sub)

    for idx, res in enumerate(results):
        sp = res["spec"]
        y0 = 74 + idx * (row_h + 10)
        is_base = sp["variant"] == "base"
        fill_c = (38, 42, 46, 255) if is_base else (30, 38, 34, 255)
        out_c  = (120, 142, 164, 255) if is_base else (78, 106, 80, 255)
        badge_c = (160, 186, 216, 255) if is_base else (242, 200, 92, 255)
        dr.rounded_rectangle([16, y0, W - 16, y0 + row_h], radius=11, fill=fill_c, outline=out_c)
        dr.rounded_rectangle([26, y0 + 9, 64, y0 + 31], radius=6, fill=badge_c)
        dr.text((31 if is_base else 40, y0 + 11), sp["id"], fill=(22, 18, 30, 255), font=f_ctit)
        dr.text((74, y0 + 10), sp["title"], fill=(248, 244, 234, 255), font=f_ctit)
        dr.text((74, y0 + 33), sp["desc"], fill=(176, 206, 174, 255), font=f_cdesc)

        # Left 6 unarmed close-up boxes (4x = 96x96 crisp zoom!)
        for hi, slug in enumerate(SELECTED_SLUGS):
            meta = META_BY_SLUG[slug]
            bx = 26 + hi * 102
            by = y0 + 54
            dr.rounded_rectangle([bx, by, bx + 96, by + 128], radius=7, fill=(96, 74, 48, 255), outline=(128, 102, 66, 255))
            dr.ellipse([bx + 26, by + 92, bx + 70, by + 100], fill=(72, 52, 34, 255))
            im = res["ui"][slug]["front_right"][0].resize((96, 96), Image.Resampling.NEAREST)
            poster.alpha_composite(im, (bx, by + 12))
            dr.text((bx + 5, by + 110), f"{meta['num']} {meta['ko']}", fill=(246, 236, 212, 255), font=f_lbl)

        # Right: Sephiria in-game equipped stage (276x60 scaled 2x -> 552x120!)
        st_x, st_y = 650, y0 + 56
        st_2x = res["stage"].resize((552, 120), Image.Resampling.NEAREST)
        poster.alpha_composite(st_2x, (st_x, st_y))
        dr.rounded_rectangle([st_x, st_y, st_x + 552, st_y + 120], radius=7, outline=(108, 148, 96, 255), width=2)
        dr.text((st_x + 8, st_y + 4), "무기 장착 인게임 비교 (6종)", fill=(236, 248, 228, 255), font=f_lbl)

    out_poster = OUT_ROOT / "Preview-5Concepts-Comparison.png"
    poster.convert("RGB").save(out_poster)
    print("Saved Base + 5 Trait Proposals Poster:", out_poster)

    # Interactive HTML Viewer (Base + 1~5 with Idle/Walk + Equipped ON/OFF + 4-Dir!)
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
        payload.append({"id": sp["id"], "title": sp["title"], "desc": sp["desc"], "isBase": sp["variant"] == "base", "heroes": hlist})

    html = f"""<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=920" />
<title>Astella · 현재 세피리아 본체 기반 캐릭터 특성 강화 5가지 시안 비교</title>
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
  <h1>ASTELLA · 현재 세피리아 본체(index.html) 기반 캐릭터 특성 강화 5가지 시안</h1>
  <div class="sub">맨 위 '기준'이 현재 본체이며, 1~5번은 컨셉과 비율은 그대로 지키고 개성만 한 스푼씩 더한 시안입니다.</div>
  <div class="bar">
    <button class="ebtn active" data-eq="0">🧍 비무장 본체 비교</button>
    <button class="ebtn" data-eq="1">⚔️ 무기 장착 비교</button>
    <div class="sep"></div>
    <button class="mbtn active" data-m="idle">🧍 대기 (4F)</button>
    <button class="mbtn" data-m="walk">🚶 걷기 (4F)</button>
    <div class="sep"></div>
    <button class="dbtn active" data-d="front_right">정면우</button>
    <button class="dbtn" data-d="front_left">정면좌</button>
    <button class="dbtn" data-d="back_left">후면좌</button>
    <button class="dbtn" data-d="back_right">후면우</button>
    <div class="sep"></div>
    <button id="btnPlay" class="active">▶ 재생 중</button>
    <button class="bgbtn active" data-bg="#6f5235">흙길</button>
    <button class="bgbtn" data-bg="#4a6c42">잔디</button>
    <button class="bgbtn" data-bg="#1d2536">다크</button>
  </div>
  <div id="root"></div>
<script>
const PROPOSALS = {json.dumps(payload, ensure_ascii=False)};
let equipped = false;
let mode = "idle";
let curDir = "front_right";
let playing = true;
let frameIdx = 0;

const root = document.getElementById("root");
const refs = [];
for (const c of PROPOSALS) {{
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
  const px = equipped ? 120 : 96;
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
    print("Saved Base + 5 Trait Proposals HTML Viewer:", OUT_ROOT / "index.html")


if __name__ == "__main__":
    main()
