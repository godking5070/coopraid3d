"""
Build 5 FRONT & BACK OUTFIT DETAIL QUALITY Tiers (1 ~ 5) directly on top of the updated
main Playable12-Sephiria-Tiny base (Quality-5 Front+Back Hair, unified 2px eyes, unified feet)!
Leaves all existing main 12-character outfits untouched; outputs strictly into Outfit-5Qualities/.

Showcases Row 0 (Current Main Outfit) + 5 Progressive Outfit Quality Tiers across 6 diverse costume types
(01 수호기사, 03 성전 망치 기사, 05 음유시인, 07 쌍검 암살자, 09 숲의 궁수, 11 성운술사)
in BOTH Front (FR) & Back (BR) close-ups + Weapon-Equipped In-Game Stage + Interactive HTML Viewer!

5 Outfit Quality Tiers (all 24x24, 4 diagonal directions, Idle 4F + Walk 4F):
  1. 3D 입체 원단 음영 — 납작한 옷/망토 면을 빛·중간·그림자 3단 원통 음영으로 부드럽게 입체화
  2. 칼라·허리선·주름 구조 — 목 칼라/리본, 허리 벨트·코르셋 경계, 치마·망토 세로 주름 결 정리
  3. 메탈릭 금장 & 직업 문양 — 수호 날개문장, 망치 십자브로치, 음유 꽃브로치, 쌍검 나비버클, 궁수 버클, 성운 별·초승달 문양
  4. 레이어드 밑단·소매·망토 안감 — 속치마 프릴, 소매 커프스, 후면 망토 안감 음영으로 다층 복식 질감 강화
  5. 마스터 판타지 의상 풀디테일 — 1~4의 기법(3D 입체음영 + 주름구조 + 금장문양 + 레이어드 밑단/안감)을 정면·후면 모두 균형 통합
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
WEAP_NAT  = SEPH_ROOT / "Weapons" / "Native-24px"
OUT_ROOT  = SEPH_ROOT / "Outfit-5Qualities"

DIRS = [
    ("front_right", "정면우"),
    ("front_left",  "정면좌"),
    ("back_left",   "후면좌"),
    ("back_right",  "후면우"),
]

SELECTED_SLUGS = [
    "01_guardian",
    "03_hammer_knight",
    "05_bard",
    "07_dual_blade",
    "09_forest_archer",
    "11_nebula_mage",
]
META_BY_SLUG = {m["slug"]: m for m in base12.ROSTER}

WEAP_MAP = {
    "01_guardian":      ("01_guardian_mainhand_equipped.png", "01_guardian_offhand_equipped.png", [11, -3], [-6, 2], True, False),
    "03_hammer_knight": ("03_hammer_knight_mainhand_equipped.png", None, [-2, -6], None, False, True),
    "05_bard":          ("05_bard_mainhand.png", None, [11, -1], None, False, False),
    "07_dual_blade":    ("07_dual_blade_mainhand_equipped.png", "07_dual_blade_offhand_equipped.png", [10, -4], [-9, -3], False, False),
    "09_forest_archer": ("09_forest_archer_mainhand.png", None, [11, -1], None, False, False),
    "11_nebula_mage":   ("11_nebula_mage_mainhand.png", None, [13, -4], None, False, False),
}

# Calm-but-rich costume rendering ramps (kept below weapon #ffffff / #fff092 so weapon separation stays razor-sharp!)
W_HI   = (238, 236, 244, 255)
W_MID  = (220, 218, 228, 255)
W_SH   = (176, 178, 196, 255)
W_DEEP = (138, 142, 168, 255)

G_HI   = (240, 210, 122, 255)
G_MID  = (210, 172, 88, 255)
G_SH   = (156, 118, 52, 255)

NV_HI  = (68, 86, 140, 255)
NV_MID = (44, 56, 98, 255)
NV_SH  = (28, 38, 70, 255)
NV_DP  = (20, 26, 52, 255)

CR_HI  = (238, 226, 210, 255)
CR_MID = (224, 212, 196, 255)
CR_SH  = (188, 172, 156, 255)
CO_HI  = (216, 134, 128, 255)
CO_MID = (194, 108, 104, 255)
CO_SH  = (154, 78, 78, 255)
SG_HI  = (136, 160, 106, 255)
SG_MID = (112, 134, 86, 255)
SG_SH  = (78, 98, 60, 255)

PL_HI  = (90, 76, 124, 255)
PL_MID = (62, 52, 90, 255)
PL_SH  = (40, 32, 62, 255)
PL_DP  = (28, 22, 46, 255)
LI_HI  = (212, 184, 244, 255)
LI_MID = (182, 148, 224, 255)
LI_SH  = (136, 104, 182, 255)

GR_HI  = (82, 138, 86, 255)
GR_MID = (58, 108, 64, 255)
GR_SH  = (40, 76, 46, 255)
GR_DP  = (28, 54, 34, 255)
WD_HI  = (174, 122, 78, 255)
WD_MID = (142, 94, 58, 255)
WD_SH  = (96, 60, 38, 255)

VL_HI  = (220, 214, 238, 255)
VL_MID = (196, 188, 216, 255)
VL_SH  = (146, 138, 176, 255)


def draw_outfit_quality_right(
    meta: dict,
    otier: int,
    is_back: bool,
    head_dy: int = 0,
    body_dy: int = 0,
    walk_step: int | None = None,
) -> np.ndarray:
    """
    Start from the EXACT updated main sprite (with Quality-5 Front+Back Hair!) and upgrade ONLY
    the interior outfit pixels (`y = by..by+4`, silhouette-locked!) across 5 progressive quality tiers (`1..5`).
    """
    base_arr = base12.draw_facing_right_34(meta, is_back=is_back, head_dy=head_dy, body_dy=body_dy, walk_step=walk_step)
    if otier == 0:
        return base_arr

    arr = base_arr.copy()
    slug = meta["slug"]
    if walk_step is not None:
        if walk_step in (0, 2):
            head_dy, body_dy = 0, 0
        else:
            head_dy, body_dy = -1, -1
    by = 14 + body_dy

    # Mask of non-outline opaque pixels strictly inside the outfit/body band (y = by..by+4, x = 6..16)
    # ALSO protect back-view hair pixels & head pixels so we NEVER overwrite Quality-5 hair!
    hair_cols = {
        tuple(meta["hair"][:3]), tuple(meta["hair_s"][:3]),
        tuple(meta["hair_hi"][:3]), tuple(meta["hair_hi2"][:3]),
        tuple(meta["hair_deep"][:3]), tuple(meta["hair_tip_l"][:3]), tuple(meta["hair_tip"][:3]),
    }
    out_rgb = tuple(base12.OUTLINE[:3])
    skin_rgb = {tuple(base12.SKIN[:3]), tuple(base12.SKIN_SH[:3])}

    def oput(x: int, y: int, col, allow_over_hair: bool = False):
        if not (0 <= x < 24 and by <= y <= by + 4):
            return
        if base_arr[y, x, 3] != 255:
            return
        rgb = tuple(int(v) for v in base_arr[y, x, :3])
        if rgb == out_rgb:
            return
        if (not allow_over_hair) and (rgb in hair_cols):
            return
        if is_back and rgb in skin_rgb:
            return
        arr[y, x] = col

    # Helper flags per outfit tier
    use_3d      = otier in (1, 5)
    use_struct  = otier in (2, 5)
    use_emblem  = otier in (3, 5)
    use_layered = otier in (4, 5)

    # ==================================================================
    # FRONT VIEW OUTFIT QUALITY TIERS (y = by..by+4)
    # ==================================================================
    if not is_back:
        if slug == "01_guardian":
            # Base: white armor top + navy dress + white split panels + gold crest
            if use_3d:
                oput(9, by, W_SH); oput(10, by, W_MID); oput(11, by, W_HI); oput(14, by, W_HI)
                oput(9, by + 1, W_DEEP); oput(10, by + 1, W_SH); oput(11, by + 1, W_MID); oput(13, by + 1, W_HI); oput(14, by + 1, W_HI)
                oput(9, by + 2, NV_DP); oput(10, by + 2, NV_SH); oput(11, by + 2, NV_MID); oput(13, by + 2, NV_HI); oput(14, by + 2, NV_MID)
                oput(9, by + 3, NV_DP); oput(11, by + 3, NV_SH); oput(13, by + 3, NV_HI)
                oput(9, by + 4, NV_DP); oput(10, by + 4, NV_SH); oput(11, by + 4, NV_MID); oput(13, by + 4, NV_HI); oput(14, by + 4, NV_MID)
            if use_struct:
                # Crisp navy cravat bow + waist belt + vertical pleated navy/white tabard!
                oput(11, by, NV_MID); oput(12, by, NV_HI); oput(13, by, NV_MID)
                oput(9, by + 2, NV_SH); oput(10, by + 2, NV_MID); oput(11, by + 2, NV_HI); oput(13, by + 2, NV_HI); oput(14, by + 2, NV_SH)
                oput(10, by + 3, W_MID); oput(11, by + 3, NV_DP); oput(13, by + 3, NV_HI); oput(14, by + 3, W_HI)
                oput(10, by + 4, W_SH);  oput(11, by + 4, NV_SH); oput(13, by + 4, NV_MID); oput(14, by + 4, W_MID)
            if use_emblem:
                # Official golden wing breastplate & tabard crest + gold hem trim!
                oput(12, by, G_HI)
                oput(11, by + 1, G_MID); oput(12, by + 1, G_HI); oput(13, by + 1, G_MID)
                oput(12, by + 2, G_HI); oput(12, by + 3, G_HI); oput(12, by + 4, G_MID)
                oput(10, by + 4, G_SH); oput(14, by + 4, G_MID)
            if use_layered:
                # Layered armored white-gold pauldrons, gauntlet cuff & ruffled white underskirt!
                oput(9, by, W_SH); oput(14, by, W_HI); oput(15, by + 1, W_HI); oput(15, by + 2, W_SH)
                oput(10, by + 3, W_HI); oput(14, by + 3, W_HI)
                oput(9, by + 4, W_SH); oput(10, by + 4, W_HI); oput(11, by + 4, W_MID); oput(13, by + 4, W_HI); oput(14, by + 4, W_HI)
                oput(12, by + 4, G_HI if use_emblem else NV_MID)

        elif slug == "03_hammer_knight":
            if use_3d:
                oput(8, by, W_SH); oput(9, by, W_MID); oput(11, by, W_HI); oput(12, by, W_HI); oput(13, by, W_HI); oput(15, by, W_HI)
                oput(8, by + 1, W_DEEP); oput(9, by + 1, W_SH); oput(11, by + 1, W_HI); oput(12, by + 1, W_HI); oput(13, by + 1, W_MID); oput(15, by + 1, W_SH)
                oput(9, by + 2, NV_DP); oput(10, by + 2, NV_SH); oput(11, by + 2, NV_MID); oput(13, by + 2, NV_HI); oput(14, by + 2, NV_MID)
                oput(9, by + 3, NV_DP); oput(10, by + 3, NV_SH); oput(11, by + 3, NV_MID); oput(13, by + 3, NV_HI); oput(14, by + 3, NV_MID)
                oput(9, by + 4, NV_DP); oput(10, by + 4, NV_SH); oput(13, by + 4, NV_HI)
            if use_struct:
                # Distinct curved shoulder capelet fold + pleated dark-navy skirt + crisp belt!
                oput(9, by + 1, W_DEEP); oput(11, by + 1, W_HI); oput(13, by + 1, W_HI); oput(15, by + 1, W_SH)
                oput(9, by + 2, NV_SH); oput(11, by + 2, NV_DP); oput(13, by + 2, NV_HI)
                oput(10, by + 3, NV_SH); oput(11, by + 3, NV_HI); oput(13, by + 3, NV_DP); oput(14, by + 3, NV_HI)
                oput(10, by + 4, NV_SH); oput(11, by + 4, NV_HI); oput(13, by + 4, NV_SH); oput(14, by + 4, NV_MID)
            if use_emblem:
                # Official Templar golden cross on chest & skirt + gold shoulder pins!
                oput(8, by, G_MID); oput(15, by, G_HI)
                oput(12, by + 1, G_HI); oput(11, by + 2, G_MID); oput(12, by + 2, G_HI); oput(13, by + 2, G_MID)
                oput(12, by + 3, G_HI); oput(12, by + 4, G_MID)
            if use_layered:
                # Layered white coat tails flanking navy skirt + gold-trimmed white capelet edge!
                oput(9, by + 3, W_SH); oput(10, by + 3, W_MID); oput(14, by + 3, W_HI)
                oput(9, by + 4, W_DEEP); oput(10, by + 4, W_HI); oput(14, by + 4, W_HI)
                oput(15, by + 1, W_HI); oput(15, by + 2, G_MID)

        elif slug == "05_bard":
            if use_3d:
                oput(9, by, SG_SH); oput(10, by, SG_MID); oput(11, by, SG_HI); oput(13, by, SG_HI); oput(14, by, SG_MID)
                oput(10, by + 1, CR_SH); oput(11, by + 1, CR_HI); oput(13, by + 1, CR_HI)
                oput(9, by + 2, CO_SH); oput(10, by + 2, CO_MID); oput(11, by + 2, CO_HI); oput(13, by + 2, CO_HI); oput(14, by + 2, CO_MID)
                oput(9, by + 3, CO_SH); oput(10, by + 3, CO_MID); oput(12, by + 3, CO_HI); oput(13, by + 3, CO_HI); oput(14, by + 3, CO_MID)
                oput(9, by + 4, CR_SH); oput(10, by + 4, CR_MID); oput(12, by + 4, CR_HI); oput(13, by + 4, CR_HI); oput(14, by + 4, CR_MID)
            if use_struct:
                # Scalloped sage collar + gathered coral skirt pleats + neat cream waistband!
                oput(9, by, SG_SH); oput(10, by, SG_HI); oput(11, by, SG_SH); oput(12, by, SG_HI); oput(13, by, SG_SH); oput(14, by, SG_HI)
                oput(9, by + 2, CO_SH); oput(10, by + 2, CO_HI); oput(11, by + 2, CO_SH); oput(12, by + 2, CO_HI); oput(13, by + 2, CO_SH); oput(14, by + 2, CO_HI)
                oput(10, by + 3, CO_HI); oput(11, by + 3, CO_SH); oput(12, by + 3, CO_HI); oput(13, by + 3, CO_SH)
            if use_emblem:
                # Golden floral neck brooch + soft coral-leaf floral motif on cream apron hem!
                oput(12, by, G_HI); oput(12, by + 1, G_HI)
                oput(11, by + 3, CR_HI); oput(12, by + 3, CO_HI); oput(13, by + 3, SG_HI)
                oput(10, by + 4, G_MID); oput(14, by + 4, G_HI)
            if use_layered:
                # Puffy cream bard sleeves + layered coral-over-cream scalloped lace hem!
                oput(9, by + 1, CR_MID); oput(14, by + 1, CR_HI); oput(15, by + 1, CR_HI)
                oput(9, by + 4, CR_SH); oput(10, by + 4, W_HI); oput(11, by + 4, CR_MID); oput(12, by + 4, W_HI); oput(13, by + 4, CR_MID); oput(14, by + 4, W_HI)

        elif slug == "07_dual_blade":
            if use_3d:
                oput(9, by, PL_DP); oput(10, by, PL_SH); oput(11, by, PL_MID); oput(13, by, PL_HI); oput(14, by, PL_MID)
                oput(9, by + 1, PL_DP); oput(10, by + 1, PL_SH); oput(12, by + 1, PL_HI); oput(13, by + 1, PL_HI); oput(14, by + 1, PL_MID)
                oput(9, by + 2, PL_DP); oput(10, by + 2, PL_SH); oput(14, by + 2, PL_MID)
                oput(9, by + 3, PL_DP); oput(10, by + 3, PL_SH); oput(12, by + 3, PL_HI); oput(13, by + 3, PL_HI); oput(14, by + 3, PL_MID)
                oput(9, by + 4, LI_SH); oput(10, by + 4, LI_MID); oput(12, by + 4, LI_HI); oput(13, by + 4, LI_HI); oput(14, by + 4, LI_MID)
            if use_struct:
                # Sleek dark halter collar + cinched corset waist + angled goth-skirt pleats!
                oput(11, by, PL_DP); oput(12, by, LI_MID); oput(13, by, PL_DP)
                oput(9, by + 2, PL_DP); oput(10, by + 2, PL_SH); oput(14, by + 2, PL_SH)
                oput(10, by + 3, PL_HI); oput(11, by + 3, PL_DP); oput(12, by + 3, PL_HI); oput(13, by + 3, PL_DP); oput(14, by + 3, PL_HI)
            if use_emblem:
                # Iconic golden-lilac butterfly waist buckle + gold dress embroidery!
                oput(12, by, G_MID)
                oput(11, by + 1, G_SH); oput(12, by + 1, G_HI); oput(13, by + 1, G_MID)
                oput(11, by + 2, LI_HI); oput(12, by + 2, G_HI); oput(13, by + 2, LI_HI)
                oput(10, by + 3, G_MID); oput(14, by + 3, G_HI)
            if use_layered:
                # Violet ruffled shoulder puffs + layered scalloped lilac underskirt frills!
                oput(9, by + 1, LI_SH); oput(14, by + 1, LI_HI); oput(15, by + 1, LI_MID)
                oput(9, by + 4, LI_SH); oput(10, by + 4, LI_HI); oput(11, by + 4, LI_SH); oput(12, by + 4, LI_HI); oput(13, by + 4, LI_SH); oput(14, by + 4, LI_HI)

        elif slug == "09_forest_archer":
            if use_3d:
                oput(9, by, GR_DP); oput(10, by, GR_SH); oput(11, by, W_MID); oput(12, by, W_HI); oput(13, by, W_HI); oput(14, by, GR_HI)
                oput(9, by + 1, GR_DP); oput(10, by + 1, GR_SH); oput(12, by + 1, GR_HI); oput(13, by + 1, GR_HI); oput(14, by + 1, GR_MID)
                oput(9, by + 2, WD_SH); oput(10, by + 2, WD_MID); oput(11, by + 2, WD_HI); oput(13, by + 2, WD_HI); oput(14, by + 2, WD_MID)
                oput(9, by + 3, GR_DP); oput(10, by + 3, GR_SH); oput(12, by + 3, GR_HI); oput(13, by + 3, GR_HI); oput(14, by + 3, GR_MID)
                oput(9, by + 4, GR_DP); oput(10, by + 4, GR_SH); oput(12, by + 4, GR_HI); oput(13, by + 4, GR_MID)
            if use_struct:
                # Layered V-collar + bold leather belt + notched ranger skirt panels!
                oput(11, by, W_HI); oput(12, by, W_HI); oput(13, by, W_MID); oput(12, by + 1, W_SH)
                oput(9, by + 2, WD_SH); oput(10, by + 2, WD_HI); oput(11, by + 2, WD_MID); oput(13, by + 2, WD_HI); oput(14, by + 2, WD_SH)
                oput(10, by + 3, GR_HI); oput(11, by + 3, GR_DP); oput(13, by + 3, GR_HI); oput(14, by + 3, GR_SH)
            if use_emblem:
                # Golden ranger leaf clasp + gleaming brass belt buckle + golden hem piping!
                oput(12, by + 1, G_HI); oput(12, by + 2, G_HI); oput(11, by + 2, G_SH)
                oput(10, by + 4, G_MID); oput(12, by + 4, G_HI); oput(14, by + 4, G_MID)
            if use_layered:
                # Cream under-blouse cuff & hem peek + dark ranger leather bracer!
                oput(9, by + 1, W_MID); oput(14, by + 1, W_HI); oput(15, by + 1, WD_MID)
                oput(11, by + 4, W_MID); oput(12, by + 4, W_HI); oput(13, by + 4, W_MID)

        elif slug == "11_nebula_mage":
            if use_3d:
                oput(9, by, NV_DP); oput(10, by, NV_SH); oput(11, by, NV_MID); oput(13, by, NV_HI); oput(14, by, NV_MID)
                oput(9, by + 1, W_SH); oput(10, by + 1, NV_SH); oput(11, by + 1, NV_MID); oput(13, by + 1, NV_HI); oput(14, by + 1, W_HI)
                oput(9, by + 2, W_DEEP); oput(10, by + 2, NV_DP); oput(11, by + 2, NV_MID); oput(13, by + 2, NV_HI); oput(14, by + 2, NV_MID)
                oput(9, by + 3, NV_DP); oput(10, by + 3, NV_SH); oput(11, by + 3, NV_MID); oput(13, by + 3, NV_HI); oput(14, by + 3, NV_MID)
                oput(9, by + 4, G_SH); oput(10, by + 4, G_MID); oput(12, by + 4, G_HI); oput(13, by + 4, G_HI); oput(14, by + 4, G_MID)
            if use_struct:
                # High starry collar + cinched cosmic waist + pleated night-sky skirt!
                oput(11, by, NV_HI); oput(12, by, NV_DP); oput(13, by, NV_HI)
                oput(10, by + 2, NV_DP); oput(11, by + 2, NV_SH); oput(13, by + 2, NV_SH); oput(14, by + 2, NV_DP)
                oput(10, by + 3, NV_HI); oput(11, by + 3, NV_DP); oput(13, by + 3, NV_HI); oput(14, by + 3, NV_SH)
            if use_emblem:
                # Official golden diamond chest star + golden crescent & constellation hem!
                oput(12, by, G_HI); oput(12, by + 1, G_HI); oput(12, by + 2, G_MID)
                oput(11, by + 3, G_MID); oput(12, by + 3, G_HI); oput(13, by + 3, G_HI)
                oput(9, by + 4, G_MID); oput(11, by + 4, G_HI); oput(13, by + 4, G_HI); oput(14, by + 4, G_MID)
            if use_layered:
                # Wide billowing white bell-sleeves + white ruffled underskirt edge!
                oput(9, by + 1, W_MID); oput(9, by + 2, W_HI); oput(14, by + 1, W_HI); oput(15, by + 1, W_HI); oput(15, by + 2, W_MID)
                oput(10, by + 4, W_HI); oput(12, by + 4, G_HI); oput(14, by + 4, W_HI)

    # ==================================================================
    # BACK VIEW OUTFIT QUALITY TIERS (Cape, Back Skirt, Sleeves — Hair 100% Protected!)
    # ==================================================================
    else:
        if slug in ("01_guardian", "03_hammer_knight"):
            # White back cape + gold hem + navy skirt peek below!
            if use_3d:
                oput(6, by + 3, W_SH); oput(7, by + 3, W_MID); oput(8, by + 3, W_MID)
                oput(9, by + 3, W_MID); oput(10, by + 3, W_HI); oput(13, by + 3, W_HI); oput(14, by + 3, W_MID)
                oput(9, by + 4, NV_DP); oput(10, by + 4, NV_SH); oput(12, by + 4, NV_HI); oput(13, by + 4, NV_HI); oput(14, by + 4, NV_MID)
            if use_struct:
                # Sculpted vertical cape drape folds & pleated back skirt!
                oput(9, by + 3, W_SH); oput(11, by + 3, W_HI); oput(12, by + 3, W_DEEP); oput(14, by + 3, W_HI)
                oput(10, by + 4, NV_HI); oput(11, by + 4, NV_DP); oput(13, by + 4, NV_HI); oput(14, by + 4, NV_SH)
            if use_emblem:
                # Radiant gold cape trim bar & fluttering cape corner gold tassel!
                oput(6, by + 4, G_HI); oput(7, by + 4, G_MID)
                oput(9, by + 3, G_MID); oput(10, by + 3, G_HI); oput(11, by + 3, G_HI); oput(12, by + 3, G_MID); oput(13, by + 3, G_HI); oput(14, by + 3, G_MID)
                oput(12, by + 4, G_HI)
            if use_layered:
                # Shaded inner cape lining + crisp cuffed back sleeve & white under-hem!
                oput(7, by + 3, W_DEEP); oput(8, by + 3, W_SH); oput(15, by + 1, W_HI); oput(15, by + 2, G_MID)
                oput(9, by + 4, W_SH); oput(10, by + 4, W_HI); oput(14, by + 4, W_HI)

        elif slug == "05_bard":
            # Back sage collar + coral dress + cream hem (all fully visible on bob-haired Bard!)
            if use_3d:
                oput(9, by, CR_SH); oput(10, by, CR_MID); oput(12, by, CR_HI); oput(13, by, CR_HI); oput(14, by, CR_MID)
                oput(9, by + 1, CR_SH); oput(10, by + 1, CR_MID); oput(11, by + 1, CO_SH); oput(12, by + 1, CO_HI); oput(13, by + 1, CR_HI); oput(14, by + 1, CR_MID)
                oput(9, by + 2, CR_SH); oput(10, by + 2, CR_MID); oput(11, by + 2, CO_SH); oput(12, by + 2, CO_HI); oput(13, by + 2, CR_HI); oput(14, by + 2, CR_MID)
                oput(9, by + 3, SG_SH); oput(10, by + 3, SG_MID); oput(12, by + 3, SG_HI); oput(13, by + 3, SG_HI); oput(14, by + 3, SG_MID)
                oput(9, by + 4, CR_SH); oput(10, by + 4, CR_MID); oput(12, by + 4, CR_HI); oput(13, by + 4, CR_HI)
            if use_struct:
                # Cute back corset-tie ribbon + pleated cream/coral back skirt!
                oput(10, by, SG_MID); oput(11, by, SG_HI); oput(12, by, SG_HI); oput(13, by, SG_MID)
                oput(10, by + 1, CO_MID); oput(11, by + 1, CO_HI); oput(12, by + 1, CO_SH); oput(13, by + 1, CO_HI)
                oput(10, by + 2, CO_HI); oput(11, by + 2, CO_SH); oput(12, by + 2, CO_HI); oput(13, by + 2, CO_SH)
                oput(10, by + 4, CR_HI); oput(11, by + 4, CR_SH); oput(12, by + 4, CR_HI); oput(13, by + 4, CR_SH)
            if use_emblem:
                # Golden back bow tie + floral accent dots on back hem!
                oput(11, by + 1, G_MID); oput(12, by + 1, G_HI)
                oput(11, by + 3, G_HI); oput(13, by + 3, CO_HI)
            if use_layered:
                # Layered scalloped cream-over-coral lace ruffle + puffy back sleeve!
                oput(14, by + 1, CR_HI); oput(15, by + 1, W_HI)
                oput(9, by + 4, W_SH); oput(10, by + 4, W_HI); oput(11, by + 4, CO_MID); oput(12, by + 4, W_HI); oput(13, by + 4, CO_MID); oput(14, by + 4, W_HI)

        elif slug == "07_dual_blade":
            if use_3d:
                oput(6, by + 3, PL_DP); oput(7, by + 3, PL_SH); oput(8, by + 3, PL_MID)
                oput(9, by + 3, LI_SH); oput(10, by + 3, LI_MID); oput(12, by + 3, LI_HI); oput(13, by + 3, LI_HI); oput(14, by + 3, LI_MID)
                oput(9, by + 4, LI_SH); oput(10, by + 4, LI_MID); oput(12, by + 4, LI_HI); oput(13, by + 4, LI_HI); oput(14, by + 4, LI_MID)
            if use_struct:
                # Pleated goth back skirt & alternating lilac frills!
                oput(9, by + 3, PL_DP); oput(10, by + 3, PL_HI); oput(11, by + 3, PL_DP); oput(13, by + 3, PL_HI); oput(14, by + 3, PL_SH)
                oput(9, by + 4, LI_SH); oput(10, by + 4, LI_HI); oput(11, by + 4, LI_SH); oput(12, by + 4, LI_HI); oput(13, by + 4, LI_SH); oput(14, by + 4, LI_HI)
            if use_emblem:
                oput(6, by + 4, G_HI); oput(9, by + 3, G_MID); oput(12, by + 3, G_HI); oput(14, by + 3, G_MID)
            if use_layered:
                oput(15, by + 1, LI_MID); oput(7, by + 3, LI_SH); oput(8, by + 4, LI_HI)

        elif slug == "09_forest_archer":
            if use_3d:
                oput(6, by + 3, GR_DP); oput(7, by + 3, GR_SH); oput(8, by + 3, GR_MID)
                oput(9, by + 3, WD_SH); oput(10, by + 3, WD_MID); oput(12, by + 3, WD_HI); oput(13, by + 3, WD_HI); oput(14, by + 3, WD_MID)
                oput(9, by + 4, GR_DP); oput(10, by + 4, GR_SH); oput(12, by + 4, GR_HI); oput(13, by + 4, GR_HI); oput(14, by + 4, GR_MID)
            if use_struct:
                oput(9, by + 3, WD_SH); oput(11, by + 3, WD_HI); oput(12, by + 3, WD_SH); oput(14, by + 3, WD_HI)
                oput(10, by + 4, GR_HI); oput(11, by + 4, GR_DP); oput(13, by + 4, GR_HI); oput(14, by + 4, GR_SH)
            if use_emblem:
                oput(6, by + 4, G_HI); oput(12, by + 3, G_HI); oput(10, by + 4, G_MID); oput(14, by + 4, G_MID)
            if use_layered:
                oput(7, by + 3, GR_DP); oput(8, by + 4, W_MID); oput(11, by + 4, W_HI); oput(13, by + 4, W_MID); oput(15, by + 1, WD_HI)

        elif slug == "11_nebula_mage":
            if use_3d:
                oput(4, by + 1, VL_SH); oput(5, by + 1, VL_MID); oput(5, by + 2, VL_SH); oput(6, by + 2, VL_MID); oput(7, by + 2, VL_HI)
                oput(8, by + 3, G_SH); oput(9, by + 3, G_MID); oput(12, by + 3, G_HI); oput(13, by + 3, G_HI); oput(15, by + 3, G_MID)
                oput(9, by + 4, NV_DP); oput(10, by + 4, NV_SH); oput(12, by + 4, NV_HI); oput(13, by + 4, NV_HI); oput(14, by + 4, NV_MID)
            if use_struct:
                oput(9, by + 4, NV_DP); oput(10, by + 4, NV_HI); oput(11, by + 4, NV_DP); oput(13, by + 4, NV_HI); oput(14, by + 4, NV_SH)
            if use_emblem:
                oput(4, by + 3, G_HI); oput(8, by + 3, G_HI); oput(10, by + 3, G_HI); oput(12, by + 3, G_HI); oput(14, by + 3, G_HI)
                oput(12, by + 4, G_HI)
            if use_layered:
                # Sheer lavender veil shimmer + wide puffy white sleeve cuff + white under-ruffle!
                oput(5, by + 1, VL_HI); oput(6, by + 2, VL_HI); oput(15, by + 1, W_HI); oput(15, by + 2, W_MID)
                oput(9, by + 4, W_SH); oput(10, by + 4, W_HI); oput(14, by + 4, W_HI)

    # Strict silhouette lock guarantee!
    assert np.array_equal(arr[:, :, 3] > 0, base_arr[:, :, 3] > 0), f"Silhouette changed on {slug} otier={otier} back={is_back}"
    return arr


def render_dir(meta: dict, otier: int, dk: str, head_dy=0, body_dy=0, walk_step=None) -> Image.Image:
    is_back = dk in ("back_left", "back_right")
    arr = draw_outfit_quality_right(meta, otier=otier, is_back=is_back, head_dy=head_dy, body_dy=body_dy, walk_step=walk_step)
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


def build_mini_stage(eq_map: dict[str, dict[str, list[Image.Image]]], fi: int = 0) -> Image.Image:
    sw, sh = 240, 60
    bg = np.zeros((sh, sw, 4), dtype=np.uint8)
    GRASS_D, GRASS_M = (74, 108, 66, 255), (94, 132, 78, 255)
    DIRT_M = (124, 90, 56, 255)
    bg[:, :] = GRASS_D
    rng = np.random.default_rng(404)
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


OTIERS = [
    {
        "id": "기준", "otier": 0, "slug": "00_current_main_outfit",
        "title": "현재 메인 의상 기준 (후면 머리 5번 적용 완료 본체)",
        "desc": "기존 메인 의상은 그대로 보존하며, 아래 1~5번은 외곽 형태를 유지한 채 정면·후면 옷 디테일만 단계별로 높인 시안입니다.",
    },
    {
        "id": "1", "otier": 1, "slug": "01_fabric_3d_volume",
        "title": "옷 퀄리티 1. 3D 입체 원단 음영 (Clean 3D Volume)",
        "desc": "정면·후면 옷과 망토에 빛·중간·그림자 3단 원통 음영만 부드럽게 넣어 깔끔한 볼륨감 형성",
    },
    {
        "id": "2", "otier": 2, "slug": "02_collar_pleats_struct",
        "title": "옷 퀄리티 2. 칼라·허리선·치마 주름 구조 (Tailored Structure)",
        "desc": "목 칼라/리본, 허리선(벨트/코르셋), 치마·망토 세로 주름 결을 정면·후면 모두 또렷하게 정리",
    },
    {
        "id": "3", "otier": 3, "slug": "03_metallic_emblems",
        "title": "옷 퀄리티 3. 메탈릭 금장 & 직업 문양 (Gold Trim & Emblems)",
        "desc": "날개문장(수호)·십자(망치)·꽃브로치(음유)·나비버클(쌍검)·버클(궁수)·별문양(성운) 등 공식 원화 장식 강조",
    },
    {
        "id": "4", "otier": 4, "slug": "04_layered_frills_cuffs",
        "title": "옷 퀄리티 4. 레이어드 밑단·소매·망토 안감 (Layered Frills & Lining)",
        "desc": "속치마 프릴, 소매 커프스, 후면 망토 안감 음영으로 다층 판타지 복식 질감 강화",
    },
    {
        "id": "5", "otier": 5, "slug": "05_master_costume_detail",
        "title": "옷 퀄리티 5. 마스터 판타지 의상 풀디테일 (종합 최고 밀도)",
        "desc": "1~4의 모든 의상 디테일(3D 입체음영 + 주름구조 + 금장문양 + 레이어드 밑단/안감)을 정면·후면 균형 통합",
    },
]


def main():
    if OUT_ROOT.exists():
        shutil.rmtree(OUT_ROOT)
    OUT_ROOT.mkdir(parents=True, exist_ok=True)

    BOUNCE_4F = [(0, 0), (-1, -1), (0, 0), (1, 0)]
    results = []

    for o in OTIERS:
        odir = OUT_ROOT / o["slug"]
        odir.mkdir(parents=True, exist_ok=True)
        ui_all, uw_all, ei_all, ew_all = {}, {}, {}, {}
        for slug in SELECTED_SLUGS:
            meta = META_BY_SLUG[slug]
            ui_all[slug], uw_all[slug], ei_all[slug], ew_all[slug] = {}, {}, {}, {}
            for dk, _ in DIRS:
                ui, uw, ei, ew = [], [], [], []
                for fi, (hdy, bdy) in enumerate(BOUNCE_4F):
                    im = render_dir(meta, o["otier"], dk, head_dy=hdy, body_dy=bdy, walk_step=None)
                    eim = composite_weapon(slug, im, dk, dy=bdy)
                    ui.append(im); ei.append(eim)
                    if fi == 0:
                        im.save(odir / f"{slug}_{dk}_unarmed.png")
                        eim.save(odir / f"{slug}_{dk}_equipped.png")
                for wi in range(4):
                    wim = render_dir(meta, o["otier"], dk, walk_step=wi)
                    weim = composite_weapon(slug, wim, dk, dy=(-1 if wi in (1, 3) else 0))
                    uw.append(wim); ew.append(weim)
                ui_all[slug][dk] = ui; uw_all[slug][dk] = uw
                ei_all[slug][dk] = ei; ew_all[slug][dk] = ew

        stage = build_mini_stage(ei_all, fi=0)
        stage.resize((stage.width * 2, stage.height * 2), Image.Resampling.NEAREST).convert("RGB").save(
            odir / f"Preview_{o['slug']}_Stage.png"
        )
        results.append({"spec": o, "ui": ui_all, "uw": uw_all, "ei": ei_all, "ew": ew_all, "stage": stage})
        print(f"Built Outfit Quality [{o['id']}] {o['title']}")

    # Master Comparison Poster PNG: 6 Front + 3 Back Close-ups (3x) + Integer 2x Equipped Stage!
    f_title = hair5.load_font(22, bold=True)
    f_sub   = hair5.load_font(13, bold=False)
    f_ctit  = hair5.load_font(15, bold=True)
    f_cdesc = hair5.load_font(11, bold=False)
    f_lbl   = hair5.load_font(10, bold=False)

    W = 1280
    row_h = 204
    H = 76 + len(OTIERS) * (row_h + 10) + 14
    poster = Image.new("RGBA", (W, H), (20, 24, 24, 255))
    dr = ImageDraw.Draw(poster)
    dr.text((18, 14), "ASTELLA · 정면·후면 옷 디테일 5단계 비교 (후면 머리 5번 적용 본체 · 형태 고정)", fill=(246, 218, 134, 255), font=f_title)
    dr.text((18, 44), "왼쪽: 6종 정면(FR) 의상 3× 확대  |  가운데: 3종 후면(BR) 망토/치마 3× 확대  |  오른쪽: 무기 장착 인게임 실감 (정수 2×)", fill=(166, 204, 166, 255), font=f_sub)

    back_picks = ["01_guardian", "05_bard", "07_dual_blade"]

    for idx, res in enumerate(results):
        sp = res["spec"]
        y0 = 74 + idx * (row_h + 10)
        is_base = sp["otier"] == 0
        fill_c = (38, 42, 46, 255) if is_base else (30, 38, 34, 255)
        out_c  = (120, 142, 164, 255) if is_base else (78, 106, 80, 255)
        badge_c = (160, 186, 216, 255) if is_base else (242, 200, 92, 255)
        dr.rounded_rectangle([16, y0, W - 16, y0 + row_h], radius=11, fill=fill_c, outline=out_c)
        dr.rounded_rectangle([26, y0 + 9, 64, y0 + 31], radius=6, fill=badge_c)
        dr.text((31 if is_base else 40, y0 + 11), sp["id"], fill=(22, 18, 30, 255), font=f_ctit)
        dr.text((74, y0 + 10), sp["title"], fill=(248, 244, 234, 255), font=f_ctit)
        dr.text((74, y0 + 33), sp["desc"], fill=(176, 206, 174, 255), font=f_cdesc)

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

        for bi, slug in enumerate(back_picks):
            meta = META_BY_SLUG[slug]
            bx = 528 + bi * 82
            by = y0 + 56
            dr.rounded_rectangle([bx, by, bx + 78, by + 136], radius=6, fill=(76, 62, 52, 255), outline=(118, 96, 80, 255))
            dr.ellipse([bx + 20, by + 98, bx + 58, by + 105], fill=(56, 44, 36, 255))
            im = res["ui"][slug]["back_right"][0].resize((72, 72), Image.Resampling.NEAREST)
            poster.alpha_composite(im, (bx + 3, by + 26))
            dr.text((bx + 4, by + 4), "후면(의상)", fill=(214, 198, 232, 255), font=f_lbl)
            dr.text((bx + 4, by + 116), f"{meta['num']} {meta['ko'][:4]}", fill=(246, 236, 212, 255), font=f_lbl)

        st_x, st_y = 776, y0 + 64
        st_2x = res["stage"].resize((480, 120), Image.Resampling.NEAREST)
        poster.alpha_composite(st_2x, (st_x, st_y))
        dr.rounded_rectangle([st_x, st_y, st_x + 480, st_y + 120], radius=7, outline=(108, 148, 96, 255), width=2)
        dr.text((st_x + 8, st_y + 4), "무기 장착 인게임 비교 (정수 2×)", fill=(236, 248, 228, 255), font=f_lbl)

    out_poster = OUT_ROOT / "Preview-5OutfitQualities-Comparison.png"
    poster.convert("RGB").save(out_poster)
    print("Saved 5 Outfit Qualities Poster:", out_poster)

    # Interactive HTML Viewer (5x zoom, Front/Back 4-dir + Idle/Walk + Equipped ON/OFF!)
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
        payload.append({"id": sp["id"], "title": sp["title"], "desc": sp["desc"], "isBase": sp["otier"] == 0, "heroes": hlist})

    html = f"""<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=920" />
<title>Astella · 정면·후면 옷 디테일 5단계 비교</title>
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
  <h1>ASTELLA · 정면·후면 옷 디테일 5단계 비교 (후면 머리 5번 적용 본체)</h1>
  <div class="sub">외곽 실루엣은 고정하고 정면·후면 의상의 입체 음영, 칼라/주름, 금장 문양, 레이어드 밑단 디테일을 5단계로 비교합니다.</div>
  <div class="bar">
    <button class="dbtn active" data-d="front_right">정면우</button>
    <button class="dbtn" data-d="front_left">정면좌</button>
    <button class="dbtn" data-d="back_right">후면우</button>
    <button class="dbtn" data-d="back_left">후면좌</button>
    <div class="sep"></div>
    <button class="ebtn active" data-eq="0">🧍 비무장 확대</button>
    <button class="ebtn" data-eq="1">⚔️ 무기 장착</button>
    <div class="sep"></div>
    <button class="mbtn active" data-m="idle">🧍 대기 (4F)</button>
    <button class="mbtn" data-m="walk">🚶 걷기 (4F)</button>
    <div class="sep"></div>
    <button id="btnPlay" class="active">▶ 재생 중</button>
    <button class="bgbtn active" data-bg="#6f5235">흙길</button>
    <button class="bgbtn" data-bg="#4a6c42">잔디</button>
    <button class="bgbtn" data-bg="#1d2536">다크</button>
  </div>
  <div id="root"></div>
<script>
const OTIERS = {json.dumps(payload, ensure_ascii=False)};
let curDir = "front_right";
let equipped = false;
let mode = "idle";
let playing = true;
let frameIdx = 0;

const root = document.getElementById("root");
const refs = [];
for (const c of OTIERS) {{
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
    print("Saved 5 Outfit Qualities HTML Viewer:", OUT_ROOT / "index.html")


if __name__ == "__main__":
    main()
