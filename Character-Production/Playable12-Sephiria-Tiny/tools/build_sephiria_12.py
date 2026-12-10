"""
Build all 12 Astella Playable Characters in Sephiria-style ultra-tiny micro-pixel art (24x24 native).
UNARMED CHARACTER BODIES (Weapon-Separated Architecture: Character Sprite + Separate Weapon Sprite):
  1. front_right (정면 오른쪽 · SE)
  2. front_left  (정면 왼쪽 · SW)
  3. back_left   (후면 왼쪽 · NW)
  4. back_right  (후면 오른쪽 · NE)
Features:
- Crisp 1px plum-charcoal outer silhouette outline (#1f1928)
- Adorable unarmed 3/4 diagonal chibi bodies with subtle arm/sleeve swing and weaponSocket metadata
- 4-frame (6.0fps) Idle bounce + 4-frame (8.0fps) snappy Walk cycle
- Cozy Sephiria village diorama GIFs (Idle + Walk patrol) & interactive HTML viewer (width=920 iPad-safe)
"""
from __future__ import annotations

import base64
import io
import json
import shutil
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont

REPO_ROOT = Path(__file__).resolve().parents[3]
OUT_ROOT = REPO_ROOT / "Character-Production" / "Playable12-Sephiria-Tiny"
NATIVE = 24
FOOT_Y = 21  # Ground baseline inside 24x24 canvas (Unity pivot = 0.5, 0.125)
IDLE_FPS = 6.0
WALK_FPS = 8.0

# Exact user-requested order: 정면오른쪽, 정면왼쪽, 후면왼쪽, 후면오른쪽
DIRS = [
    ("front_right", "정면 오른쪽", "FR (SE)"),
    ("front_left",  "정면 왼쪽",   "FL (SW)"),
    ("back_left",   "후면 왼쪽",   "BL (NW)"),
    ("back_right",  "후면 오른쪽", "BR (NE)"),
]

OUTLINE = (35, 29, 44, 255)   # Soft Sephiria charcoal-plum body outline (#231d2c, calmer than weapon #100c18)
SKIN    = (248, 220, 194, 255)
SKIN_SH = (224, 180, 152, 255)
BLUSH   = (232, 166, 158, 255)
# Calm, matte body whites & antique gold so bright #ffffff / #ffe87a weapon shines POP effortlessly!
WHITE   = (220, 218, 228, 255)
WHITE_S = (178, 178, 194, 255)
GOLD    = (204, 168, 88, 255)
GOLD_H  = (228, 194, 110, 255)  # Soft warm gold accent (still calmer than weapon #fff092!)
GOLD_S  = (156, 120, 56, 255)
NAVY_C  = (40, 54, 98, 255)
LILAC_H = (188, 156, 228, 255)
CRIMSON = (164, 52, 68, 255)
BOOT_W  = (216, 210, 204, 255)
BOOT_D  = (104, 90, 102, 255)
IRON    = (188, 196, 210, 255)
IRON_S  = (124, 134, 154, 255)
WOOD    = (142, 94, 58, 255)
WOOD_S  = (94, 58, 38, 255)
CYAN    = (84, 194, 224, 255)

ROSTER = [
    {
        "num": "01", "slug": "01_guardian", "ko": "수호기사", "en": "Guardian Knight", "role": "탱커",
        "hair": (208, 210, 224, 255), "hair_s": (156, 160, 188, 255),
        "hair_hi": (236, 236, 246, 255), "hair_hi2": (246, 246, 252, 255),
        "hair_deep": (114, 118, 156, 255), "hair_tip_l": (214, 206, 238, 255), "hair_tip": (196, 188, 228, 255),
        "eye": (50, 96, 176, 255),
        "body": (44, 56, 98, 255), "body_s": (30, 38, 70, 255), "trim": GOLD, "cape": WHITE,
        "headgear": "bow_navy", "weapon": "sword_shield", "hair_style": "long",
    },
    {
        "num": "02", "slug": "02_lance_knight", "ko": "랜스 창기사", "en": "Lance Knight", "role": "탱커",
        "hair": (228, 190, 106, 255), "hair_s": (188, 140, 62, 255),
        "hair_hi": (246, 222, 146, 255), "hair_hi2": (252, 238, 178, 255),
        "hair_deep": (140, 94, 42, 255), "hair_tip_l": (224, 174, 88, 255), "hair_tip": (214, 158, 76, 255),
        "eye": (48, 98, 178, 255),
        "body": (46, 62, 106, 255), "body_s": (30, 42, 74, 255), "trim": GOLD, "cape": WHITE,
        "headgear": "none", "weapon": "lance_shield", "hair_style": "bob",
    },
    {
        "num": "03", "slug": "03_hammer_knight", "ko": "성전 망치 기사", "en": "Hammer Knight", "role": "탱커",
        "hair": (210, 204, 224, 255), "hair_s": (160, 152, 184, 255),
        "hair_hi": (236, 230, 246, 255), "hair_hi2": (246, 242, 252, 255),
        "hair_deep": (116, 108, 148, 255), "hair_tip_l": (216, 194, 236, 255), "hair_tip": (202, 178, 228, 255),
        "eye": (50, 98, 176, 255),
        "body": (44, 54, 92, 255), "body_s": (30, 38, 66, 255), "trim": GOLD, "cape": WHITE,
        "headgear": "beret", "weapon": "warhammer", "hair_style": "long",
    },
    {
        "num": "04", "slug": "04_chronomancer", "ko": "시간술사", "en": "Chronomancer", "role": "힐러/지원",
        "hair": (198, 174, 224, 255), "hair_s": (148, 122, 180, 255),
        "hair_hi": (226, 204, 244, 255), "hair_hi2": (242, 226, 252, 255),
        "hair_deep": (106, 84, 142, 255), "hair_tip_l": (192, 168, 232, 255), "hair_tip": (176, 150, 222, 255),
        "eye": (56, 118, 192, 255),
        "body": (220, 216, 214, 255), "body_s": (64, 100, 162, 255), "trim": GOLD, "cape": (206, 202, 200, 255),
        "headgear": "clock_pin", "weapon": "watch_dial", "hair_style": "bob",
    },
    {
        "num": "05", "slug": "05_bard", "ko": "음유시인", "en": "Bard", "role": "힐러/지원",
        "hair": (228, 162, 148, 255), "hair_s": (188, 114, 106, 255),
        "hair_hi": (244, 198, 182, 255), "hair_hi2": (252, 218, 202, 255),
        "hair_deep": (140, 78, 82, 255), "hair_tip_l": (226, 146, 146, 255), "hair_tip": (216, 130, 136, 255),
        "eye": (74, 138, 62, 255),
        "body": (224, 212, 196, 255), "body_s": (194, 108, 104, 255), "trim": (112, 134, 86, 255), "cape": (218, 206, 190, 255),
        "headgear": "flower", "weapon": "harp", "hair_style": "bob",
    },
    {
        "num": "06", "slug": "06_alchemist", "ko": "연금술사", "en": "Alchemist", "role": "힐러/지원",
        "hair": (124, 114, 88, 255), "hair_s": (84, 78, 58, 255),
        "hair_hi": (162, 150, 118, 255), "hair_hi2": (186, 174, 140, 255),
        "hair_deep": (58, 52, 40, 255), "hair_tip_l": (114, 104, 80, 255), "hair_tip": (104, 96, 72, 255),
        "eye": (46, 138, 146, 255),
        "body": (108, 120, 88, 255), "body_s": (76, 86, 62, 255), "trim": (214, 206, 190, 255), "cape": (134, 94, 66, 255),
        "headgear": "goggles_gold", "weapon": "flask", "hair_style": "bob",
    },
    {
        "num": "07", "slug": "07_dual_blade", "ko": "쌍검 암살자", "en": "Dual-Blade", "role": "근접 딜러",
        "hair": (208, 206, 224, 255), "hair_s": (150, 144, 178, 255),
        "hair_hi": (236, 234, 248, 255), "hair_hi2": (246, 244, 252, 255),
        "hair_deep": (110, 104, 142, 255), "hair_tip_l": (210, 194, 236, 255), "hair_tip": (192, 174, 228, 255),
        "eye": (110, 76, 176, 255),
        "body": (62, 52, 90, 255), "body_s": (40, 32, 62, 255), "trim": (156, 124, 198, 255), "cape": (50, 40, 76, 255),
        "headgear": "ribbon_violet", "weapon": "dual_blades", "hair_style": "long",
    },
    {
        "num": "08", "slug": "08_dragon_lancer", "ko": "용창사", "en": "Dragon Lancer", "role": "근접 딜러",
        "hair": (80, 70, 132, 255), "hair_s": (52, 44, 98, 255),
        "hair_hi": (134, 120, 194, 255), "hair_hi2": (172, 158, 228, 255),
        "hair_deep": (36, 30, 72, 255), "hair_tip_l": (158, 134, 218, 255), "hair_tip": (194, 168, 240, 255),
        "eye": (76, 108, 196, 255),
        "body": (46, 54, 94, 255), "body_s": (214, 210, 216, 255), "trim": GOLD, "cape": WHITE,
        "headgear": "dragon_horns", "weapon": "dragon_spear", "hair_style": "twintails",
    },
    {
        "num": "09", "slug": "09_forest_archer", "ko": "숲의 궁수", "en": "Forest Archer", "role": "원거리",
        "hair": (218, 176, 98, 255), "hair_s": (170, 124, 58, 255),
        "hair_hi": (242, 208, 136, 255), "hair_hi2": (250, 226, 166, 255),
        "hair_deep": (128, 88, 42, 255), "hair_tip_l": (216, 168, 90, 255), "hair_tip": (204, 154, 82, 255),
        "eye": (54, 128, 70, 255),
        "body": (58, 108, 64, 255), "body_s": (40, 76, 46, 255), "trim": (150, 106, 66, 255), "cape": (50, 94, 54, 255),
        "headgear": "ranger_hat", "weapon": "bow", "hair_style": "long",
    },
    {
        "num": "10", "slug": "10_machinist", "ko": "기공사", "en": "Machinist", "role": "원거리",
        "hair": (212, 210, 222, 255), "hair_s": (160, 158, 178, 255),
        "hair_hi": (238, 236, 246, 255), "hair_hi2": (248, 246, 252, 255),
        "hair_deep": (120, 118, 142, 255), "hair_tip_l": (206, 200, 224, 255), "hair_tip": (194, 186, 216, 255),
        "eye": (118, 80, 184, 255),
        "body": (148, 46, 60, 255), "body_s": (50, 54, 82, 255), "trim": GOLD, "cape": (122, 38, 50, 255),
        "headgear": "goggles_red", "weapon": "twin_pistols", "hair_style": "short",
    },
    {
        "num": "11", "slug": "11_nebula_mage", "ko": "성운술사", "en": "Nebula Mage", "role": "캐스터",
        "hair": (82, 72, 136, 255), "hair_s": (54, 46, 100, 255),
        "hair_hi": (134, 120, 194, 255), "hair_hi2": (170, 156, 226, 255),
        "hair_deep": (36, 30, 72, 255), "hair_tip_l": (150, 126, 208, 255), "hair_tip": (180, 154, 224, 255),
        "eye": (88, 96, 188, 255),
        "body": (44, 52, 88, 255), "body_s": (28, 34, 62, 255), "trim": GOLD, "cape": (196, 188, 216, 255),
        "headgear": "star_cap", "weapon": "armillary", "hair_style": "long",
    },
    {
        "num": "12", "slug": "12_causality_mage", "ko": "인과술사", "en": "Causality Mage", "role": "캐스터",
        "hair": (210, 204, 224, 255), "hair_s": (162, 154, 188, 255),
        "hair_hi": (236, 232, 246, 255), "hair_hi2": (246, 244, 252, 255),
        "hair_deep": (120, 112, 152, 255), "hair_tip_l": (212, 198, 236, 255), "hair_tip": (196, 178, 228, 255),
        "eye": (116, 86, 190, 255),
        "body": (218, 214, 214, 255), "body_s": (48, 54, 92, 255), "trim": GOLD, "cape": (166, 148, 204, 255),
        "headgear": "halo_bun", "weapon": "time_rings", "hair_style": "long",
    },
]


def load_font(size: int, bold: bool = False):
    for p in (
        [r"C:\Windows\Fonts\malgunbd.ttf", r"C:\Windows\Fonts\segoeui.ttf"]
        if bold
        else [r"C:\Windows\Fonts\malgun.ttf", r"C:\Windows\Fonts\segoeui.ttf"]
    ):
        if Path(p).exists():
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def put(buf: np.ndarray, x: int, y: int, col: tuple[int, int, int, int]):
    if 0 <= x < buf.shape[1] and 0 <= y < buf.shape[0]:
        buf[y, x] = col


def rect(buf: np.ndarray, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]):
    x0c, x1c = max(0, x0), min(buf.shape[1], x1)
    y0c, y1c = max(0, y0), min(buf.shape[0], y1)
    if x0c < x1c and y0c < y1c:
        buf[y0c:y1c, x0c:x1c] = col


def apply_sephiria_outline(buf: np.ndarray) -> np.ndarray:
    """Wrap any opaque micro-sprite in a crisp 1px 4-connected dark plum-charcoal outline (#1f1928)."""
    fg = buf[:, :, 3] > 0
    out = buf.copy()
    nbr = np.zeros_like(fg)
    nbr[1:, :] |= fg[:-1, :]
    nbr[:-1, :] |= fg[1:, :]
    nbr[:, 1:] |= fg[:, :-1]
    nbr[:, :-1] |= fg[:, 1:]
    out[nbr & (~fg)] = OUTLINE
    return out


def draw_facing_right_34(
    meta: dict,
    is_back: bool,
    head_dy: int = 0,
    body_dy: int = 0,
    weap_dy: int = 0,
    walk_step: int | None = None,
) -> np.ndarray:
    """
    Draw canonical 3/4 diagonal sprite facing RIGHT (`front_right` if not is_back, `back_right` if is_back).
    Supports both Idle (walk_step=None) and 4-frame snappy Sephiria Walk Cycle (walk_step=0..3).
    """
    buf = np.zeros((NATIVE, NATIVE, 4), dtype=np.uint8)
    hair = meta["hair"]
    hair_s = meta["hair_s"]
    hair_hi = meta["hair_hi"]
    hair_hi2 = meta["hair_hi2"]
    hair_deep = meta["hair_deep"]
    hair_tip_l = meta["hair_tip_l"]
    hair_tip = meta["hair_tip"]
    eye = meta["eye"]
    body = meta["body"]
    body_s = meta["body_s"]
    trim = meta["trim"]
    cape = meta["cape"]
    hg = meta["headgear"]
    wp = meta["weapon"]
    hs = meta["hair_style"]

    weap_dx = 0
    hair_trail = 0
    if walk_step is not None:
        # 4F snappy Sephiria walk cycle:
        # 0: Contact A (right foot forward, left lifted back)
        # 1: Passing Hop A (body+head bounce -1px, feet tucked)
        # 2: Contact B (left foot forward, right lifted back)
        # 3: Passing Hop B (body+head bounce -1px, feet tucked)
        if walk_step == 0:
            head_dy, body_dy, weap_dy, weap_dx, hair_trail = 0, 0, 0, 1, 1
        elif walk_step == 1:
            head_dy, body_dy, weap_dy, weap_dx, hair_trail = -1, -1, -1, 0, 0
        elif walk_step == 2:
            head_dy, body_dy, weap_dy, weap_dx, hair_trail = 0, 0, 0, -1, 1
        elif walk_step == 3:
            head_dy, body_dy, weap_dy, weap_dx, hair_trail = -1, -1, -1, 0, 0

    hy = 7 + head_dy   # Head top fill (y=7..13, 7px tall)
    by = 14 + body_dy  # Compact torso fill (y=14..18, 5px tall)
    fy = 19            # Feet fill (y=19..20 -> outline bottom y=21!)

    # ------------------------------------------------------------------
    # 1. BACK LAYER (Proposal-5 Silhouette Polish: Halo, Flowing Veil, Wavy Hair, Fluttering Cape)
    # ------------------------------------------------------------------
    slug = meta["slug"]
    if hg == "halo_bun":
        for hx, hy0 in [(6, hy - 1), (7, hy - 2), (8, hy - 3), (9, hy - 3), (10, hy - 3), (14, hy - 2), (15, hy - 1)]:
            put(buf, hx, hy0, GOLD_H if hy0 <= hy - 2 else GOLD)

    if hg == "star_cap":
        # Flowing translucent lavender-white veil streaming gracefully down back + golden diamond weight!
        rect(buf, 5 - hair_trail, hy + 2, 9, by + 4, cape)
        put(buf, 4 - hair_trail, by + 1, cape)
        put(buf, 4 - hair_trail, by + 3, GOLD_H)

    if hs == "twintails":
        # Official 08 Dragon Lancer: High Long Wavy Twintails (하이 롱 웨이브 양갈래)
        # Springing high from gold dragon-wing clips with clear torso air gap & deep indigo -> pastel lavender wavy tips!
        t = hair_trail
        # 1) Near-side (Left) High Long Wavy Twintail (arches out high, S-waves down into pastel lavender curls)
        put(buf, 6, hy + 1, hair_hi); put(buf, 7, hy + 1, hair)
        put(buf, 5, hy + 2, hair_hi); put(buf, 6, hy + 2, hair); put(buf, 7, hy + 2, hair_s)
        put(buf, 4, hy + 3, hair_hi); put(buf, 5, hy + 3, hair); put(buf, 6, hy + 3, hair_deep)
        put(buf, 4 - t, hy + 4, hair); put(buf, 5 - t, hy + 4, hair_s); put(buf, 6 - t, hy + 4, hair_deep)
        put(buf, 3 - t, hy + 5, hair_hi); put(buf, 4 - t, hy + 5, hair); put(buf, 5 - t, hy + 5, hair_s)
        put(buf, 3 - t, hy + 6, hair); put(buf, 4 - t, hy + 6, hair_tip_l); put(buf, 5 - t, hy + 6, hair_s)
        # Flowing lower S-wave cascading to lavender curl tips (y = by..by+4)
        put(buf, 3 - t, by,     hair_tip_l); put(buf, 4 - t, by,     hair_tip_l); put(buf, 5 - t, by,     hair)
        put(buf, 3 - t, by + 1, hair_tip);   put(buf, 4 - t, by + 1, hair_tip_l); put(buf, 5 - t, by + 1, hair_s)
        put(buf, 2,     by + 2, hair_tip);   put(buf, 3 - t, by + 2, hair_tip);   put(buf, 4 - t, by + 2, hair_tip_l)
        put(buf, 3 - t, by + 3, hair_tip);   put(buf, 4 - t, by + 3, hair_tip);   put(buf, 5 - t, by + 3, hair_tip_l)
        put(buf, 4 - t, by + 4, hair_tip)

        # 2) Far-side (Right) High Long Wavy Twintail (visible in BOTH FR and BR, swaying with walk!)
        ft = 1 if (walk_step in (0, 2)) else 0
        put(buf, 16, hy + 1, hair); put(buf, 17, hy + 1, hair_hi)
        put(buf, 16, hy + 2, hair_s); put(buf, 17, hy + 2, hair); put(buf, 18, hy + 2, hair_hi)
        put(buf, 17, hy + 3, hair_s); put(buf, 18, hy + 3, hair); put(buf, 19, hy + 3, hair_hi)
        put(buf, 17 - ft, hy + 4, hair_deep); put(buf, 18 - ft, hy + 4, hair); put(buf, 19 - ft, hy + 4, hair_hi)
        put(buf, 17 - ft, hy + 5, hair_s); put(buf, 18 - ft, hy + 5, hair_tip_l); put(buf, 19 - ft, hy + 5, hair)
        put(buf, 18 - ft, hy + 6, hair_tip_l); put(buf, 19 - ft, hy + 6, hair_tip_l)
        put(buf, 18 - ft, by,     hair_tip_l); put(buf, 19 - ft, by,     hair_tip); put(buf, 20 - ft, by, hair_tip)
        put(buf, 18 - ft, by + 1, hair_tip_l); put(buf, 19 - ft, by + 1, hair_tip); put(buf, 20 - ft, by + 1, hair_tip)
        put(buf, 18 - ft, by + 2, hair_tip);   put(buf, 19 - ft, by + 2, hair_tip)
        put(buf, 18 - ft, by + 3, hair_tip)
    elif hs == "long":
        # Quality-5 Master Hair: lush billowing wavy silhouette + two-tone pastel tip gradient!
        rect(buf, 7 - hair_trail, hy + 4, 9, by + 4, hair_s)
        put(buf, 7 - hair_trail, hy + 5, hair)
        put(buf, 8 - hair_trail, by + 1, hair_deep)
        rect(buf, 5 - hair_trail, hy + 5, 8, by + 4, hair)
        put(buf, 5 - hair_trail, hy + 6, hair_s)
        put(buf, 4 - hair_trail, by + 1, hair_tip)
        put(buf, 5 - hair_trail, by + 2, hair_s)
        put(buf, 5 - hair_trail, by + 3, hair_tip)
        put(buf, 5 - hair_trail, by + 4, hair_tip)
        put(buf, 6 - hair_trail, by + 2, hair_tip)
        put(buf, 6 - hair_trail, by + 3, hair_tip)
        put(buf, 6 - hair_trail, by + 4, hair_tip)
        put(buf, 7 - hair_trail, by + 3, hair_tip)
        if not is_back:
            # Subtle far-right wavy lock peeking cleanly beside far cheek/shoulder!
            put(buf, 16, hy + 6, hair)
            put(buf, 16, hy + 7, hair_tip)
    elif slug in ("02_lance_knight", "04_chronomancer", "05_bard", "10_machinist"):
        # Quality-5 Master Bob: plump C-curl back flare + two-tone tips!
        put(buf, 7 - hair_trail, hy + 5, hair)
        put(buf, 6 - hair_trail, hy + 5, hair)
        put(buf, 6 - hair_trail, hy + 6, hair_tip)
        put(buf, 7 - hair_trail, hy + 6, hair_tip)
        put(buf, 7 - hair_trail, hy + 7, hair_tip)
        if not is_back:
            put(buf, 16, hy + 5, hair)
            put(buf, 16, hy + 6, hair_tip)
    elif slug == "06_alchemist":
        # Official small side ponytail tied with cream ribbon + two-tone tips!
        put(buf, 7 - hair_trail, hy + 5, trim)
        put(buf, 6 - hair_trail, hy + 6, hair)
        put(buf, 6 - hair_trail, hy + 7, hair_tip)
        if not is_back:
            put(buf, 16, hy + 5, hair)
            put(buf, 16, hy + 6, hair_tip)

    if slug in ("01_guardian", "02_lance_knight", "03_hammer_knight", "07_dual_blade", "09_forest_archer", "10_machinist", "12_causality_mage"):
        rect(buf, 7 - hair_trail, by + 1, 9, by + 5, cape)
        # Subtle 1px fluttering cape/coat corner tail!
        put(buf, 6 - hair_trail, by + 3, cape)
        put(buf, 6 - hair_trail, by + 4, LILAC_H if slug == "07_dual_blade" else GOLD)
    elif slug == "08_dragon_lancer":
        # Flared white-and-gold swallowtail coat panels low at skirt (preserves crisp gap under high twintails!)
        put(buf, 8, by + 3, WHITE); put(buf, 8, by + 4, GOLD_H)
        put(buf, 15, by + 3, WHITE); put(buf, 15, by + 4, GOLD_H)

    # ------------------------------------------------------------------
    # 2. UNIFIED FEET & LEGS (100% Consistent Grounded Baseline fy=19 Across ALL 12 Chars!)
    #    Zero per-class jumping, hovering, crouching, or uneven leg stances!
    # ------------------------------------------------------------------
    if walk_step is None:
        rect(buf, 9, fy, 11, fy + 2, BOOT_W)
        rect(buf, 13, fy, 15, fy + 2, BOOT_W)
        put(buf, 9, fy, BOOT_D)
        put(buf, 13, fy, BOOT_D)
    elif walk_step == 0:
        # Left foot lifted trailing back; right foot planted forward!
        rect(buf, 8, fy - 1, 10, fy + 1, BOOT_D)
        put(buf, 8, fy, BOOT_W)
        rect(buf, 14, fy, 16, fy + 2, BOOT_W)
        put(buf, 14, fy, BOOT_D)
    elif walk_step == 1:
        # Bouncy passing hop (feet neatly tucked near center!)
        rect(buf, 10, fy - 1, 12, fy + 1, BOOT_W)
        rect(buf, 12, fy, 14, fy + 1, BOOT_D)
    elif walk_step == 2:
        # Left foot planted forward-mid; right foot lifted back/mid!
        rect(buf, 9, fy, 11, fy + 2, BOOT_W)
        put(buf, 9, fy, BOOT_D)
        rect(buf, 14, fy - 1, 16, fy + 1, BOOT_D)
        put(buf, 15, fy, BOOT_W)
    elif walk_step == 3:
        # Bouncy passing hop B
        rect(buf, 10, fy, 12, fy + 1, BOOT_D)
        rect(buf, 12, fy - 1, 14, fy + 1, BOOT_W)

    # ------------------------------------------------------------------
    # 3. CALM SEPHIRIA BODY + PROPOSAL-5 SIGNATURE OFFICIAL COSTUME EMBLEMS
    # ------------------------------------------------------------------
    rect(buf, 9, by, 15, by + 5, body)
    rect(buf, 9, by + 1, 10, by + 5, body_s)

    if not is_back:
        if slug == "01_guardian":
            # Official navy neck bow + white-gold armor mantle + split white coat panels + gold crest!
            rect(buf, 9, by, 15, by + 2, WHITE)
            rect(buf, 9, by + 1, 10, by + 2, WHITE_S)
            put(buf, 12, by, NAVY_C); put(buf, 13, by, NAVY_C)
            put(buf, 10, by + 3, WHITE); put(buf, 14, by + 3, WHITE)
            put(buf, 12, by + 2, GOLD_H); put(buf, 12, by + 3, GOLD)
        elif slug == "02_lance_knight":
            # Official gold-trimmed white knight pauldrons + navy tabard + gold crest!
            rect(buf, 8, by, 16, by + 2, WHITE)
            put(buf, 8, by, GOLD_H); put(buf, 15, by, GOLD_H)
            rect(buf, 9, by + 1, 10, by + 2, WHITE_S)
            put(buf, 12, by + 2, GOLD_H); put(buf, 12, by + 3, GOLD)
        elif slug == "03_hammer_knight":
            # Official white shoulder capelet + twin lavender front braids with two-tone tips + gold cross clasp!
            rect(buf, 8, by, 16, by + 2, WHITE); put(buf, 8, by + 1, WHITE_S)
            put(buf, 10, by + 1, hair); put(buf, 14, by + 1, hair)
            put(buf, 10, by + 2, hair_tip); put(buf, 14, by + 2, hair_tip)
            put(buf, 12, by + 2, GOLD_H); put(buf, 12, by + 3, GOLD)
        elif slug == "04_chronomancer":
            # Official cream bell-coat + blue center sash/bow + blue-white ruffled under-hem!
            rect(buf, 9, by, 15, by + 4, body)
            rect(buf, 12, by, 14, by + 4, body_s)
            put(buf, 12, by + 1, GOLD_H); put(buf, 13, by + 1, GOLD)
            rect(buf, 9, by + 4, 15, by + 5, body_s); put(buf, 12, by + 4, GOLD_H)
        elif slug == "05_bard":
            # Official sage scalloped collar + coral-cream layered floral dress hem!
            rect(buf, 9, by, 15, by + 1, trim)
            rect(buf, 10, by + 1, 14, by + 2, body)
            rect(buf, 9, by + 2, 15, by + 4, body_s)
            rect(buf, 9, by + 4, 15, by + 5, body)
            put(buf, 12, by + 1, GOLD_H)
        elif slug == "06_alchemist":
            # Official olive collar + cream apron with leaf emblem + brown leather satchel strap!
            rect(buf, 9, by, 15, by + 1, body_s)
            rect(buf, 10, by + 1, 15, by + 5, trim)
            put(buf, 10, by + 1, WOOD); put(buf, 11, by + 2, WOOD)
            put(buf, 12, by + 3, body); put(buf, 13, by + 3, body_s)
        elif slug == "07_dual_blade":
            # Official lilac butterfly waist buckle + dark dress + lilac ruffled underskirt hem!
            rect(buf, 9, by, 15, by + 4, body)
            rect(buf, 9, by + 1, 10, by + 4, body_s)
            put(buf, 11, by + 2, LILAC_H); put(buf, 12, by + 2, GOLD_H); put(buf, 13, by + 2, LILAC_H)
            rect(buf, 9, by + 4, 15, by + 5, LILAC_H)
        elif slug == "08_dragon_lancer":
            # Official white fitted bodice + navy neck bow + asymmetric gold wing pauldron + navy corset & white-gold coat hem!
            rect(buf, 10, by, 14, by + 2, WHITE)
            put(buf, 12, by, NAVY_C); put(buf, 14, by, GOLD_H)
            put(buf, 12, by + 2, GOLD_H); put(buf, 13, by + 2, CYAN)
            put(buf, 10, by + 4, WHITE); put(buf, 12, by + 4, WHITE); put(buf, 14, by + 4, WHITE)
        elif slug == "09_forest_archer":
            # Official cream-collared green ranger tunic + brown leather belt & gold buckle!
            put(buf, 11, by, WHITE); put(buf, 12, by, WHITE); put(buf, 13, by, WHITE)
            rect(buf, 9, by + 2, 15, by + 3, WOOD)
            put(buf, 12, by + 2, GOLD_H)
        elif slug == "10_machinist":
            # Official crimson engineer jacket + white collar + dark front vest + gold buckle!
            put(buf, 12, by, WHITE); put(buf, 13, by, WHITE)
            rect(buf, 12, by + 1, 14, by + 5, body_s)
            put(buf, 12, by + 2, GOLD_H); put(buf, 13, by + 4, GOLD)
        elif slug == "11_nebula_mage":
            # Official puffy white sleeves + golden crescent/star emblem + gold skirt hem!
            put(buf, 9, by + 1, WHITE); put(buf, 9, by + 2, WHITE_S)
            put(buf, 14, by + 1, WHITE); put(buf, 15, by + 2, WHITE)
            put(buf, 12, by + 1, GOLD_H); put(buf, 12, by + 3, GOLD_H)
            rect(buf, 9, by + 4, 15, by + 5, GOLD_H)
        elif slug == "12_causality_mage":
            # Official cream-gold coat + navy neck ribbon + navy-gold clock hem!
            rect(buf, 9, by, 15, by + 4, body)
            put(buf, 12, by, body_s); put(buf, 13, by, body_s)
            put(buf, 12, by + 2, GOLD_H)
            rect(buf, 9, by + 4, 15, by + 5, body_s); put(buf, 12, by + 4, GOLD_H)
    else:
        rect(buf, 9, by, 15, by + 4, cape)
        rect(buf, 9, by + 3, 15, by + 4, trim)
        if slug in ("04_chronomancer", "05_bard"):
            rect(buf, 11, by + 1, 13, by + 3, body_s)
        elif slug == "07_dual_blade":
            rect(buf, 9, by + 3, 15, by + 5, LILAC_H)
        elif slug == "09_forest_archer":
            rect(buf, 10, by, 14, by + 2, body_s)
        elif slug == "06_alchemist":
            rect(buf, 9, by + 2, 12, by + 4, WOOD)
        elif slug == "11_nebula_mage":
            rect(buf, 8, by, 16, by + 4, cape); rect(buf, 8, by + 3, 16, by + 4, GOLD_H)

    # ------------------------------------------------------------------
    # 4. QUALITY-5 MASTER HAIR + UNIFIED 2-PIXEL (1x2) SYMMETRICAL EYES!
    #    (3-Tone Volume + Curved Angel-Ring Halo + Sculpted Bangs/Side-Locks + Two-Tone Tips)
    # ------------------------------------------------------------------
    rect(buf, 9, hy, 15, hy + 1, hair)
    rect(buf, 8, hy + 1, 16, hy + 7, hair)
    rect(buf, 8, hy + 3, 9, hy + 7, hair_s)
    # 3-Tone spherical crown dome + deep lower-left curl shadow
    rect(buf, 10, hy, 14, hy + 1, hair_hi)
    put(buf, 8, hy + 1, hair_s)
    put(buf, 8, hy + 5, hair_deep); put(buf, 8, hy + 6, hair_deep)
    put(buf, 9, hy + 6, hair_s)
    # Glossy curved Angel-Ring crown highlight + contrast shadow dip below!
    put(buf, 10, hy + 1, hair_hi); put(buf, 11, hy + 1, hair_hi); put(buf, 12, hy + 1, hair_hi)
    put(buf, 13, hy + 1, hair_hi); put(buf, 14, hy + 2, hair_hi); put(buf, 9, hy + 2, hair_hi)
    put(buf, 11, hy + 2, hair_s);  put(buf, 13, hy + 2, hair_s)
    # Lively curved top ahoge / fuller side volume
    if slug in ("01_guardian", "02_lance_knight", "05_bard"):
        put(buf, 11, hy - 1, hair_hi); put(buf, 12, hy - 1, hair)
    elif slug in ("07_dual_blade", "09_forest_archer", "11_nebula_mage", "12_causality_mage"):
        put(buf, 7, hy + 3, hair); put(buf, 7, hy + 4, hair_s)

    if not is_back:
        rect(buf, 10, hy + 3, 16, hy + 7, SKIN)
        # Quality-5 Sculpted multi-strand bangs + soft temple side-locks framing cheeks!
        put(buf, 10, hy + 3, hair_s)
        put(buf, 12, hy + 3, hair); put(buf, 13, hy + 3, hair_s)
        put(buf, 15, hy + 3, hair)
        put(buf, 9, hy + 3, hair); put(buf, 9, hy + 4, hair); put(buf, 9, hy + 5, hair_tip)
        if hs == "long":
            put(buf, 9, hy + 6, hair_tip)
            put(buf, 9, hy + 7, hair_tip)
        elif hs == "twintails":
            # Signature thin cheek-framing twin front braids transitioning indigo -> lavender over white collar!
            put(buf, 9, hy + 5, hair_s)
            put(buf, 9, hy + 6, hair_tip_l)
            put(buf, 9, hy + 7, hair_tip)

        put(buf, 10, hy + 6, BLUSH)
        put(buf, 15, hy + 6, BLUSH)
        # STRICTLY UNIFIED 2-PIXEL (1x2) SYMMETRICAL SEPHIRIA EYES FOR ALL 12 CHARACTERS!
        put(buf, 11, hy + 4, OUTLINE)
        put(buf, 11, hy + 5, eye)
        put(buf, 14, hy + 4, OUTLINE)
        put(buf, 14, hy + 5, eye)
    else:
        # Quality-5 Master Back Hair (Curved Angel-Ring + Lush Scalloped Wavy Hem + Two-Tone Tips!)
        rect(buf, 9, hy + 5, 15, hy + 7, hair_s)
        put(buf, 15, hy + 4, SKIN_SH)
        put(buf, 15, hy + 5, SKIN)
        # Curved back-head angel-ring shine across upper crown!
        put(buf, 10, hy + 2, hair_hi); put(buf, 11, hy + 2, hair_hi); put(buf, 12, hy + 2, hair_hi); put(buf, 13, hy + 2, hair_hi)
        put(buf, 9, hy + 3, hair_hi);  put(buf, 14, hy + 3, hair_hi)

        if hs == "long":
            rect(buf, 7, hy + 6, 16, by + 3, hair)
            put(buf, 10, hy + 7, hair_hi); put(buf, 12, hy + 7, hair_hi)
            put(buf, 13, by + 2, hair_deep)
            for sx in (8, 10, 12, 14):
                put(buf, sx, hy + 7, hair_s if sx % 4 == 0 else hair)
                put(buf, sx, by + 1, hair_tip)
                put(buf, sx, by + 2, hair_tip)
            for sx in (9, 11, 13):
                put(buf, sx, by + 2, hair_tip if sx != 11 else hair_s)
            put(buf, 7, by + 2, hair_tip); put(buf, 8, by + 3, hair_tip); put(buf, 10, by + 3, hair_s)
            put(buf, 12, by + 3, hair_tip); put(buf, 14, by + 3, hair_s); put(buf, 15, by + 2, hair_tip)
        elif hs == "twintails":
            # High-tied twintails back-of-head: neatly gathered crown with subtle center parting & clean nape!
            put(buf, 11, hy + 3, hair_s); put(buf, 11, hy + 4, hair_deep); put(buf, 11, hy + 5, hair_deep)
            put(buf, 9, hy + 5, hair); put(buf, 10, hy + 5, hair_s); put(buf, 12, hy + 5, hair_s); put(buf, 13, hy + 5, hair)
            put(buf, 9, hy + 6, hair_deep); put(buf, 10, hy + 6, hair_s); put(buf, 11, hy + 6, hair_deep)
            put(buf, 12, hy + 6, hair_s); put(buf, 13, hy + 6, hair_s); put(buf, 14, hy + 6, hair_deep)
        else:
            put(buf, 10, hy + 5, hair); put(buf, 12, hy + 5, hair); put(buf, 9, hy + 6, hair_deep); put(buf, 14, hy + 6, hair_deep)
            put(buf, 7, hy + 5, hair); put(buf, 7, hy + 6, hair_s); put(buf, 15, hy + 6, hair_s)
            rect(buf, 9, hy + 6, 15, hy + 7, hair_tip); put(buf, 11, hy + 6, hair_s)

    # ------------------------------------------------------------------
    # 5. PROPOSAL-5 ENHANCED OFFICIAL HEADGEAR SILHOUETTES (100% Concept Faithful!)
    # ------------------------------------------------------------------
    if hg == "bow_navy":
        bx = 9 if not is_back else 14
        dx_t = 1 if is_back else -1
        put(buf, bx, hy + 1, NAVY_C)
        put(buf, bx + dx_t, hy + 1, NAVY_C)
        put(buf, bx + dx_t, hy + 2, NAVY_C)
        put(buf, bx, hy + 2, GOLD_H)
        put(buf, bx + 2 * dx_t, hy + 2, NAVY_C)
        put(buf, bx + 2 * dx_t, hy + 3, GOLD_H)
    elif slug == "02_lance_knight":
        # Subtle white-gold wing hairclip on side!
        px = 9 if not is_back else 14
        put(buf, px, hy + 1, GOLD_H); put(buf, px + (-1 if not is_back else 1), hy + 1, WHITE)
    elif hg == "beret":
        rect(buf, 9, hy - 3, 15, hy - 2, WHITE)
        rect(buf, 8, hy - 2, 16, hy + 1, WHITE)
        rect(buf, 8, hy, 16, hy + 1, NAVY_C)
        cx_b = 12 if not is_back else 11
        put(buf, cx_b, hy - 2, GOLD_H); put(buf, cx_b, hy - 1, GOLD)
        put(buf, 8 if not is_back else 16, hy + 1, WHITE)
    elif hg == "clock_pin":
        px = 9 if not is_back else 14
        dx_t = -1 if not is_back else 1
        # Cute lavender side-bun + ornate golden clock-gear ornament!
        rect(buf, min(px, px + dx_t), hy, max(px, px + dx_t) + 1, hy + 2, hair)
        put(buf, px, hy + 1, GOLD_H); put(buf, px, hy + 2, GOLD_S)
    elif hg == "flower":
        px = 9 if not is_back else 14
        dx_f = 1 if not is_back else -1
        put(buf, px, hy, WHITE)
        put(buf, px, hy + 1, WHITE)
        put(buf, px, hy + 2, (112, 138, 86, 255))
        put(buf, px + dx_f, hy + 1, (226, 136, 128, 255))
        put(buf, px - dx_f, hy + 1, (238, 154, 144, 255))
    elif hg == "goggles_gold":
        if not is_back:
            rect(buf, 9, hy, 16, hy + 1, WOOD)
            put(buf, 10, hy, GOLD_H); put(buf, 11, hy, WHITE)
            put(buf, 14, hy, WHITE); put(buf, 15, hy, GOLD_H)
        else:
            rect(buf, 8, hy, 16, hy + 1, WOOD)
            put(buf, 15, hy, GOLD_H)
    elif hg == "ribbon_violet":
        # Iconic tall pointed dark-violet butterfly ear-headpieces from official concept art!
        put(buf, 7, hy - 2, body_s); put(buf, 8, hy - 2, body); put(buf, 7, hy - 1, LILAC_H); put(buf, 8, hy - 1, GOLD_H); put(buf, 8, hy, LILAC_H)
        put(buf, 16, hy - 2, body_s); put(buf, 15, hy - 2, body); put(buf, 16, hy - 1, LILAC_H); put(buf, 15, hy - 1, GOLD_H); put(buf, 15, hy, LILAC_H)
    elif hg == "dragon_horns":
        # Official smooth 4-connected curved obsidian dragon horns + ornate gold dragon-wing hairclips anchoring high twintails!
        put(buf, 8, hy - 1, (54, 48, 68, 255)); put(buf, 8, hy - 2, (62, 56, 80, 255)); put(buf, 9, hy - 2, (48, 42, 62, 255)); put(buf, 9, hy - 3, (96, 86, 120, 255))
        put(buf, 15, hy - 1, (54, 48, 68, 255)); put(buf, 15, hy - 2, (48, 42, 62, 255)); put(buf, 16, hy - 2, (62, 56, 80, 255)); put(buf, 15, hy - 3, (96, 86, 120, 255))
        # Gold dragon-wing clips + dark ribbon knots right at both high twintail ties!
        put(buf, 8, hy, GOLD_H); put(buf, 7, hy + 1, GOLD_H); put(buf, 8, hy + 1, GOLD)
        put(buf, 15, hy, GOLD_H); put(buf, 16, hy + 1, GOLD_H); put(buf, 15, hy + 1, GOLD)
    elif hg == "ranger_hat":
        rect(buf, 7, hy, 17, hy + 1, (54, 104, 60, 255))
        rect(buf, 9, hy - 2, 15, hy, (64, 120, 70, 255))
        rect(buf, 9, hy - 1, 15, hy, WOOD)
        # Signature cream-white ranger hat feather plume!
        fx = 8 if not is_back else 15
        put(buf, fx, hy - 2, WHITE); put(buf, fx + (-1 if not is_back else 1), hy - 3, WHITE)
        put(buf, 14 if not is_back else 9, hy - 2, GOLD_H)
    elif hg == "goggles_red":
        if not is_back:
            rect(buf, 9, hy, 16, hy + 1, (148, 44, 58, 255))
            put(buf, 10, hy, GOLD_H); put(buf, 11, hy, (124, 188, 208, 255))
            put(buf, 14, hy, (124, 188, 208, 255)); put(buf, 15, hy, GOLD_H)
            # Signature crimson side-bow/feather beside goggles!
            put(buf, 8, hy - 1, CRIMSON); put(buf, 7, hy, CRIMSON); put(buf, 8, hy + 1, GOLD_H)
        else:
            rect(buf, 8, hy, 16, hy + 1, (148, 44, 58, 255))
            put(buf, 15, hy, GOLD_H); put(buf, 16, hy - 1, CRIMSON)
    elif hg == "star_cap":
        rect(buf, 8, hy - 1, 16, hy + 2, (42, 50, 88, 255))
        cx_t = 12 if not is_back else 11
        put(buf, cx_t, hy - 2, GOLD_H); put(buf, cx_t - 1, hy - 1, GOLD); put(buf, cx_t + 1, hy - 1, GOLD)
        put(buf, 10, hy, GOLD_H); put(buf, 14, hy, GOLD_H)
    elif hg == "halo_bun":
        rect(buf, 9, hy + 1, 15, hy + 2, (48, 52, 88, 255))
        bx = 9 if not is_back else 14
        rect(buf, bx - 1, hy - 1, bx + 1, hy + 1, hair)
        put(buf, bx, hy + 1, GOLD_H)

    # ------------------------------------------------------------------
    # 6. SLEEK TUCKED ARMS (Zero blocky side bumps — leaves crisp air around weapons!)
    # ------------------------------------------------------------------
    hand_col = SKIN
    if meta["slug"] in ("01_guardian", "02_lance_knight", "03_hammer_knight"):
        sleeve_col = WHITE
        hand_col = WHITE_S
    elif meta["slug"] in ("07_dual_blade", "08_dragon_lancer", "12_causality_mage"):
        sleeve_col = WHITE if meta["slug"] != "07_dual_blade" else body
        hand_col = (52, 46, 72, 255)
    elif meta["slug"] in ("04_chronomancer", "05_bard", "06_alchemist", "11_nebula_mage"):
        sleeve_col = WHITE
        hand_col = SKIN
    else:
        sleeve_col = body
        hand_col = SKIN

    r_arm_dy = (1 if walk_step == 2 else (0 if walk_step != 0 else -1)) if walk_step is not None else 0
    put(buf, 15, by + 1 + max(0, r_arm_dy), sleeve_col)
    put(buf, 15, by + 2 + max(0, r_arm_dy), hand_col)

    out = apply_sephiria_outline(buf)
    if is_back:
        # Apply approved Back-Hair Quality 5 (Master Silk-Wave Full Rendering — 100% silhouette-locked!)
        hi2, hi, mid, sh, deep, tip_l, tip = (
            meta["hair_hi2"], meta["hair_hi"], meta["hair"], meta["hair_s"],
            meta["hair_deep"], meta["hair_tip_l"], meta["hair_tip"],
        )
        orig_hair_cols = {tuple(c[:3]) for c in (hi, mid, sh, deep, tip)}
        for y in range(NATIVE):
            for x in range(NATIVE):
                if out[y, x, 3] != 255 or tuple(int(v) for v in out[y, x, :3]) not in orig_hair_cols:
                    continue
                if hs == "twintails":
                    # Only apply silk crown polish to the gathered back-of-head (x=8..15, y<=hy+6);
                    # preserve the hand-shaded indigo->lavender high long wavy twintails on left/right!
                    if not (8 <= x <= 15 and y <= hy + 6):
                        continue
                    if y <= hy:
                        col = hi if 10 <= x <= 14 else mid
                    elif y == hy + 1:
                        col = hi2 if x in (11, 12) else (hi if x in (10, 13) else (sh if x <= 8 else mid))
                    elif y == hy + 2:
                        col = hi2 if x in (10, 13) else (hi if x in (9, 11, 12, 14) else sh)
                    elif y == hy + 3:
                        col = deep if x in (8, 11) else (sh if x in (9, 14) else mid)
                    elif y == hy + 4:
                        col = deep if x == 11 else (sh if x in (8, 10, 12, 14) else mid)
                    elif y == hy + 5:
                        col = deep if x == 11 else (sh if x in (8, 10, 12, 14) else (hi if x in (9, 13) else mid))
                    else:
                        col = deep if x in (9, 11, 14) else sh
                    out[y, x] = col
                    continue
                if y <= hy:
                    col = hi if 10 <= x <= 14 else mid
                elif y == hy + 1:
                    col = hi2 if x in (11, 12) else (hi if x in (10, 13) else (sh if x <= 8 else mid))
                elif y == hy + 2:
                    col = hi2 if x in (10, 13) else (hi if x in (9, 11, 12, 14) else sh)
                elif y == hy + 3:
                    col = deep if x in (8, 11) else (sh if x in (9, 13, 14) else mid)
                elif y == hy + 4:
                    col = deep if x <= 7 else (sh if x in (8, 11, 14) else mid)
                elif y == hy + 5:
                    if hs == "long":
                        col = deep if x <= 7 else (sh if x in (8, 11, 14) else (hi if x in (10, 12) else mid))
                    else:
                        col = sh if x in (7, 8, 11, 14) else (hi if x in (10, 12, 13) else tip_l)
                else:
                    if hs == "long":
                        if y == hy + 6:
                            col = sh if x in (7, 8, 11, 15) else (hi2 if x == 12 else (hi if x in (10, 13) else mid))
                        elif y == hy + 7:
                            col = deep if x in (7, 11) else (sh if x in (8, 14) else (tip_l if x in (9, 10, 12, 13) else mid))
                        elif y == by:
                            col = deep if x <= 6 else (sh if x in (7, 10, 14) else tip_l)
                        elif y == by + 1:
                            col = sh if x in (6, 10, 13) else (tip if x in (7, 8, 11, 12, 14) else tip_l)
                        else:
                            col = sh if x in (10, 14) else (hi if (y == by + 2 and x == 12 and slug not in ("08_dragon_lancer", "11_nebula_mage")) else tip)
                    else:
                        if y == hy + 6:
                            col = deep if x in (8, 11, 14) else (tip_l if x in (9, 10, 12, 13) else tip)
                        else:
                            col = sh if x == 11 else tip
                out[y, x] = col

    # Apply approved Outfit Quality 5 (Master Fantasy Costume Full-Detail — 100% silhouette-locked & head/face/hair-protected!)
    apply_master_outfit_detail(out, meta, is_back=is_back, by=by, hy=hy)
    return out


def apply_master_outfit_detail(out: np.ndarray, meta: dict, is_back: bool, by: int, hy: int) -> None:
    """
    Upgrade interior outfit pixels (`y = by..by+4`) to approved Outfit Quality 5
    (3D fabric volume + collar/waist/pleats + metallic gold emblems + layered cuffs/frills/cape lining).
    Strictly preserves outer silhouette, outline, head/face (even during Idle F3 head squash), skin, and Quality-5 Front/Back Hair!
    """
    slug = meta["slug"]
    W_HI, W_MID, W_SH, W_DEEP = (238, 236, 244, 255), (220, 218, 228, 255), (176, 178, 196, 255), (138, 142, 168, 255)
    G_HI, G_MID, G_SH         = (240, 210, 122, 255), (210, 172, 88, 255),  (156, 118, 52, 255)
    NV_HI, NV_MID, NV_SH, NV_DP = (68, 86, 140, 255), (44, 56, 98, 255),    (28, 38, 70, 255),   (20, 26, 52, 255)
    BL_HI, BL_MID, BL_SH      = (92, 134, 206, 255),  (64, 100, 162, 255),  (42, 68, 122, 255)
    CR_HI, CR_MID, CR_SH      = (238, 226, 210, 255), (224, 212, 196, 255), (188, 172, 156, 255)
    CO_HI, CO_MID, CO_SH      = (216, 134, 128, 255), (194, 108, 104, 255), (154, 78, 78, 255)
    SG_HI, SG_MID, SG_SH      = (136, 160, 106, 255), (112, 134, 86, 255),  (78, 98, 60, 255)
    OL_HI, OL_MID, OL_SH      = (132, 146, 108, 255), (108, 120, 88, 255),  (76, 86, 62, 255)
    PL_HI, PL_MID, PL_SH, PL_DP = (90, 76, 124, 255), (62, 52, 90, 255),    (40, 32, 62, 255),   (28, 22, 46, 255)
    LI_HI, LI_MID, LI_SH      = (212, 184, 244, 255), (182, 148, 224, 255), (136, 104, 182, 255)
    GR_HI, GR_MID, GR_SH, GR_DP = (82, 138, 86, 255), (58, 108, 64, 255),   (40, 76, 46, 255),   (28, 54, 34, 255)
    WD_HI, WD_MID, WD_SH      = (174, 122, 78, 255),  (142, 94, 58, 255),   (96, 60, 38, 255)
    RM_HI, RM_MID, RM_SH, RM_DP = (182, 66, 82, 255), (148, 46, 60, 255),   (110, 32, 46, 255),  (78, 22, 34, 255)
    VL_HI, VL_MID, VL_SH      = (220, 214, 238, 255), (196, 188, 216, 255), (146, 138, 176, 255)

    snap = out.copy()
    hair_cols = {
        tuple(meta["hair"][:3]), tuple(meta["hair_s"][:3]),
        tuple(meta["hair_hi"][:3]), tuple(meta["hair_hi2"][:3]),
        tuple(meta["hair_deep"][:3]), tuple(meta["hair_tip_l"][:3]), tuple(meta["hair_tip"][:3]),
    }
    out_rgb = tuple(OUTLINE[:3])
    skin_rgb = {tuple(SKIN[:3]), tuple(SKIN_SH[:3])}
    face_rgb = {tuple(SKIN[:3]), tuple(SKIN_SH[:3]), tuple(BLUSH[:3]), tuple(meta["eye"][:3])}

    def oput(x: int, y: int, col):
        if not (0 <= x < NATIVE and by <= y <= by + 4):
            return
        # Never overwrite the head/face region (especially during Idle F3 downward squash where hy+6 == by)
        if y <= hy + 6 and 8 <= x <= 15:
            return
        if snap[y, x, 3] != 255:
            return
        rgb = tuple(int(v) for v in snap[y, x, :3])
        if rgb == out_rgb or rgb in hair_cols:
            return
        if is_back and rgb in skin_rgb:
            return
        if y <= hy + 6 and rgb in face_rgb:
            return
        out[y, x] = col

    if not is_back:
        if slug == "01_guardian":
            oput(9, by, W_SH); oput(10, by, W_MID); oput(11, by, NV_MID); oput(12, by, G_HI); oput(13, by, NV_MID); oput(14, by, W_HI)
            oput(9, by + 1, W_DEEP); oput(10, by + 1, W_SH); oput(11, by + 1, G_MID); oput(12, by + 1, G_HI); oput(13, by + 1, G_MID); oput(14, by + 1, W_HI); oput(15, by + 1, W_HI)
            oput(9, by + 2, NV_SH); oput(10, by + 2, NV_MID); oput(11, by + 2, NV_HI); oput(12, by + 2, G_HI); oput(13, by + 2, NV_HI); oput(14, by + 2, NV_SH); oput(15, by + 2, W_SH)
            oput(9, by + 3, NV_DP); oput(10, by + 3, W_HI); oput(11, by + 3, NV_DP); oput(12, by + 3, G_HI); oput(13, by + 3, NV_HI); oput(14, by + 3, W_HI)
            oput(9, by + 4, W_SH); oput(10, by + 4, W_HI); oput(11, by + 4, W_MID); oput(12, by + 4, G_HI); oput(13, by + 4, W_HI); oput(14, by + 4, W_HI)
        elif slug == "02_lance_knight":
            oput(8, by, G_MID); oput(9, by, W_SH); oput(10, by, W_MID); oput(11, by, W_HI); oput(12, by, G_HI); oput(13, by, W_HI); oput(14, by, W_HI); oput(15, by, G_HI)
            oput(8, by + 1, W_DEEP); oput(9, by + 1, W_SH); oput(10, by + 1, W_MID); oput(11, by + 1, G_MID); oput(12, by + 1, G_HI); oput(13, by + 1, G_MID); oput(14, by + 1, W_HI); oput(15, by + 1, W_HI)
            oput(9, by + 2, NV_SH); oput(10, by + 2, NV_MID); oput(11, by + 2, NV_HI); oput(12, by + 2, G_HI); oput(13, by + 2, NV_HI); oput(14, by + 2, NV_SH); oput(15, by + 2, W_SH)
            oput(9, by + 3, NV_DP); oput(10, by + 3, W_HI); oput(11, by + 3, NV_DP); oput(12, by + 3, G_HI); oput(13, by + 3, NV_HI); oput(14, by + 3, W_HI)
            oput(9, by + 4, W_SH); oput(10, by + 4, W_HI); oput(11, by + 4, NV_SH); oput(12, by + 4, G_MID); oput(13, by + 4, NV_MID); oput(14, by + 4, W_HI)
        elif slug == "03_hammer_knight":
            oput(8, by, G_MID); oput(9, by, W_MID); oput(11, by, W_HI); oput(12, by, W_HI); oput(13, by, W_HI); oput(15, by, G_HI)
            oput(8, by + 1, W_DEEP); oput(9, by + 1, W_DEEP); oput(11, by + 1, W_HI); oput(12, by + 1, G_HI); oput(13, by + 1, W_HI); oput(15, by + 1, W_HI)
            oput(9, by + 2, NV_SH); oput(10, by + 2, NV_SH); oput(11, by + 2, G_MID); oput(12, by + 2, G_HI); oput(13, by + 2, G_MID); oput(14, by + 2, NV_MID); oput(15, by + 2, G_MID)
            oput(9, by + 3, W_SH); oput(10, by + 3, W_MID); oput(11, by + 3, NV_HI); oput(12, by + 3, G_HI); oput(13, by + 3, NV_DP); oput(14, by + 3, W_HI)
            oput(9, by + 4, W_DEEP); oput(10, by + 4, W_HI); oput(11, by + 4, NV_HI); oput(12, by + 4, G_MID); oput(13, by + 4, NV_SH); oput(14, by + 4, W_HI)
        elif slug == "04_chronomancer":
            oput(9, by, CR_SH); oput(10, by, CR_MID); oput(11, by, CR_HI); oput(12, by, BL_HI); oput(13, by, BL_MID); oput(14, by, CR_HI)
            oput(9, by + 1, CR_SH); oput(10, by + 1, CR_HI); oput(11, by + 1, G_MID); oput(12, by + 1, G_HI); oput(13, by + 1, G_HI); oput(14, by + 1, CR_HI); oput(15, by + 1, W_HI)
            oput(9, by + 2, CR_SH); oput(10, by + 2, CR_MID); oput(11, by + 2, CR_HI); oput(12, by + 2, BL_HI); oput(13, by + 2, BL_SH); oput(14, by + 2, CR_HI)
            oput(9, by + 3, CR_SH); oput(10, by + 3, G_MID); oput(11, by + 3, CR_HI); oput(12, by + 3, BL_HI); oput(13, by + 3, BL_MID); oput(14, by + 3, G_HI)
            oput(9, by + 4, BL_SH); oput(10, by + 4, W_HI); oput(11, by + 4, BL_HI); oput(12, by + 4, G_HI); oput(13, by + 4, BL_HI); oput(14, by + 4, W_HI)
        elif slug == "05_bard":
            oput(9, by, SG_SH); oput(10, by, SG_HI); oput(11, by, SG_SH); oput(12, by, G_HI); oput(13, by, SG_SH); oput(14, by, SG_HI)
            oput(9, by + 1, CR_MID); oput(10, by + 1, CR_SH); oput(11, by + 1, CR_HI); oput(12, by + 1, G_HI); oput(13, by + 1, CR_HI); oput(14, by + 1, CR_HI); oput(15, by + 1, CR_HI)
            oput(9, by + 2, CO_SH); oput(10, by + 2, CO_HI); oput(11, by + 2, CO_SH); oput(12, by + 2, CO_HI); oput(13, by + 2, CO_SH); oput(14, by + 2, CO_HI)
            oput(9, by + 3, CO_SH); oput(10, by + 3, CO_HI); oput(11, by + 3, CR_HI); oput(12, by + 3, CO_HI); oput(13, by + 3, SG_HI); oput(14, by + 3, CO_MID)
            oput(9, by + 4, CR_SH); oput(10, by + 4, W_HI); oput(11, by + 4, CR_MID); oput(12, by + 4, W_HI); oput(13, by + 4, CR_MID); oput(14, by + 4, W_HI)
        elif slug == "06_alchemist":
            oput(9, by, OL_SH); oput(10, by, OL_MID); oput(11, by, OL_HI); oput(12, by, G_HI); oput(13, by, OL_HI); oput(14, by, OL_MID)
            oput(9, by + 1, OL_SH); oput(10, by + 1, WD_HI); oput(11, by + 1, CR_HI); oput(12, by + 1, CR_HI); oput(13, by + 1, CR_MID); oput(14, by + 1, W_HI); oput(15, by + 1, W_HI)
            oput(9, by + 2, OL_SH); oput(10, by + 2, CR_SH); oput(11, by + 2, WD_HI); oput(12, by + 2, G_HI); oput(13, by + 2, CR_HI); oput(14, by + 2, CR_MID)
            oput(9, by + 3, OL_SH); oput(10, by + 3, CR_MID); oput(11, by + 3, OL_HI); oput(12, by + 3, OL_SH); oput(13, by + 3, CR_HI); oput(14, by + 3, CR_MID)
            oput(9, by + 4, OL_SH); oput(10, by + 4, W_HI); oput(11, by + 4, CR_MID); oput(12, by + 4, W_HI); oput(13, by + 4, CR_MID); oput(14, by + 4, OL_HI)
        elif slug == "07_dual_blade":
            oput(9, by, PL_DP); oput(10, by, PL_SH); oput(11, by, PL_DP); oput(12, by, G_MID); oput(13, by, PL_DP); oput(14, by, PL_MID)
            oput(9, by + 1, LI_SH); oput(10, by + 1, PL_SH); oput(11, by + 1, G_SH); oput(12, by + 1, G_HI); oput(13, by + 1, G_MID); oput(14, by + 1, LI_HI); oput(15, by + 1, LI_MID)
            oput(9, by + 2, PL_DP); oput(10, by + 2, PL_SH); oput(11, by + 2, LI_HI); oput(12, by + 2, G_HI); oput(13, by + 2, LI_HI); oput(14, by + 2, PL_SH)
            oput(9, by + 3, PL_DP); oput(10, by + 3, G_MID); oput(11, by + 3, PL_DP); oput(12, by + 3, PL_HI); oput(13, by + 3, PL_DP); oput(14, by + 3, G_HI)
            oput(9, by + 4, LI_SH); oput(10, by + 4, LI_HI); oput(11, by + 4, LI_SH); oput(12, by + 4, LI_HI); oput(13, by + 4, LI_SH); oput(14, by + 4, LI_HI)
        elif slug == "08_dragon_lancer":
            # Official concept art: white puff off-shoulder bodice + navy neck ribbon + asymmetric gold wing pauldron + navy corset w/ gold star & blue-gem hip wing + white-gold swallowtail coat!
            oput(9, by, W_MID); oput(10, by, W_HI); oput(11, by, NV_SH); oput(12, by, G_HI); oput(13, by, W_HI); oput(14, by, G_HI)
            oput(9, by + 1, W_SH); oput(10, by + 1, W_HI); oput(11, by + 1, W_HI); oput(12, by + 1, W_MID); oput(13, by + 1, G_MID); oput(14, by + 1, G_HI); oput(15, by + 1, W_HI)
            oput(9, by + 2, NV_DP); oput(10, by + 2, NV_SH); oput(11, by + 2, NV_MID); oput(12, by + 2, G_HI); oput(13, by + 2, CYAN); oput(14, by + 2, G_HI)
            oput(8, by + 3, W_HI); oput(9, by + 3, W_SH); oput(10, by + 3, W_HI); oput(11, by + 3, NV_MID); oput(12, by + 3, W_HI); oput(13, by + 3, NV_DP); oput(14, by + 3, W_HI); oput(15, by + 3, W_HI)
            oput(8, by + 4, G_HI); oput(9, by + 4, W_SH); oput(10, by + 4, W_HI); oput(11, by + 4, NV_SH); oput(12, by + 4, W_HI); oput(13, by + 4, G_HI); oput(14, by + 4, W_HI); oput(15, by + 4, G_MID)
        elif slug == "09_forest_archer":
            oput(9, by, GR_DP); oput(10, by, GR_SH); oput(11, by, W_HI); oput(12, by, W_HI); oput(13, by, W_MID); oput(14, by, GR_HI)
            oput(9, by + 1, W_MID); oput(10, by + 1, GR_SH); oput(11, by + 1, GR_MID); oput(12, by + 1, G_HI); oput(13, by + 1, GR_HI); oput(14, by + 1, W_HI); oput(15, by + 1, WD_MID)
            oput(9, by + 2, WD_SH); oput(10, by + 2, WD_HI); oput(11, by + 2, G_SH); oput(12, by + 2, G_HI); oput(13, by + 2, WD_HI); oput(14, by + 2, WD_SH)
            oput(9, by + 3, GR_DP); oput(10, by + 3, GR_HI); oput(11, by + 3, GR_DP); oput(12, by + 3, GR_HI); oput(13, by + 3, GR_HI); oput(14, by + 3, GR_SH)
            oput(9, by + 4, GR_DP); oput(10, by + 4, G_MID); oput(11, by + 4, W_MID); oput(12, by + 4, W_HI); oput(13, by + 4, W_MID); oput(14, by + 4, G_MID)
        elif slug == "10_machinist":
            oput(9, by, RM_SH); oput(10, by, RM_MID); oput(11, by, RM_HI); oput(12, by, W_HI); oput(13, by, W_HI); oput(14, by, RM_HI)
            oput(9, by + 1, RM_DP); oput(10, by + 1, RM_SH); oput(11, by + 1, RM_HI); oput(12, by + 1, NV_SH); oput(13, by + 1, NV_HI); oput(14, by + 1, RM_HI); oput(15, by + 1, RM_HI)
            oput(9, by + 2, RM_DP); oput(10, by + 2, RM_SH); oput(11, by + 2, G_MID); oput(12, by + 2, G_HI); oput(13, by + 2, NV_HI); oput(14, by + 2, RM_MID)
            oput(9, by + 3, RM_DP); oput(10, by + 3, RM_HI); oput(11, by + 3, RM_DP); oput(12, by + 3, NV_DP); oput(13, by + 3, G_HI); oput(14, by + 3, RM_HI)
            oput(9, by + 4, W_SH); oput(10, by + 4, W_HI); oput(11, by + 4, G_MID); oput(12, by + 4, NV_SH); oput(13, by + 4, G_HI); oput(14, by + 4, W_HI)
        elif slug == "11_nebula_mage":
            oput(9, by, NV_DP); oput(10, by, NV_SH); oput(11, by, NV_HI); oput(12, by, G_HI); oput(13, by, NV_HI); oput(14, by, NV_MID)
            oput(9, by + 1, W_MID); oput(10, by + 1, NV_SH); oput(11, by + 1, NV_MID); oput(12, by + 1, G_HI); oput(13, by + 1, NV_HI); oput(14, by + 1, W_HI); oput(15, by + 1, W_HI)
            oput(9, by + 2, W_HI); oput(10, by + 2, NV_DP); oput(11, by + 2, NV_SH); oput(12, by + 2, G_MID); oput(13, by + 2, NV_SH); oput(14, by + 2, NV_DP); oput(15, by + 2, W_MID)
            oput(9, by + 3, NV_DP); oput(10, by + 3, NV_HI); oput(11, by + 3, G_MID); oput(12, by + 3, G_HI); oput(13, by + 3, G_HI); oput(14, by + 3, NV_SH)
            oput(9, by + 4, G_MID); oput(10, by + 4, W_HI); oput(11, by + 4, G_HI); oput(12, by + 4, G_HI); oput(13, by + 4, G_HI); oput(14, by + 4, W_HI)
        elif slug == "12_causality_mage":
            oput(9, by, W_SH); oput(10, by, W_MID); oput(11, by, W_HI); oput(12, by, NV_HI); oput(13, by, NV_MID); oput(14, by, W_HI)
            oput(9, by + 1, W_SH); oput(10, by + 1, W_MID); oput(11, by + 1, G_MID); oput(12, by + 1, G_HI); oput(13, by + 1, W_HI); oput(14, by + 1, W_HI); oput(15, by + 1, W_HI)
            oput(9, by + 2, W_DEEP); oput(10, by + 2, W_SH); oput(11, by + 2, W_HI); oput(12, by + 2, G_HI); oput(13, by + 2, W_HI); oput(14, by + 2, W_MID)
            oput(9, by + 3, W_SH); oput(10, by + 3, G_MID); oput(11, by + 3, W_HI); oput(12, by + 3, G_HI); oput(13, by + 3, W_HI); oput(14, by + 3, G_HI)
            oput(9, by + 4, NV_DP); oput(10, by + 4, G_MID); oput(11, by + 4, NV_HI); oput(12, by + 4, G_HI); oput(13, by + 4, NV_HI); oput(14, by + 4, G_HI)
    else:
        if slug in ("01_guardian", "02_lance_knight", "03_hammer_knight"):
            oput(6, by + 3, W_SH); oput(7, by + 3, W_DEEP); oput(8, by + 3, W_SH)
            oput(6, by + 4, G_HI); oput(7, by + 4, G_MID)
            oput(9, by + 3, G_MID); oput(10, by + 3, G_HI); oput(11, by + 3, G_HI); oput(12, by + 3, G_MID); oput(13, by + 3, G_HI); oput(14, by + 3, G_MID)
            oput(9, by + 4, W_SH); oput(10, by + 4, W_HI); oput(11, by + 4, NV_DP); oput(12, by + 4, G_HI); oput(13, by + 4, NV_HI); oput(14, by + 4, W_HI)
            oput(15, by + 1, W_HI); oput(15, by + 2, G_MID)
            if slug == "02_lance_knight":
                oput(9, by, W_SH); oput(10, by, W_HI); oput(11, by, G_MID); oput(12, by, G_HI); oput(13, by, W_HI); oput(14, by, W_HI)
                oput(9, by + 1, W_DEEP); oput(10, by + 1, W_MID); oput(12, by + 1, W_HI); oput(13, by + 1, W_HI); oput(14, by + 1, W_MID)
                oput(9, by + 2, W_SH); oput(10, by + 2, W_HI); oput(11, by + 2, W_DEEP); oput(13, by + 2, W_HI); oput(14, by + 2, W_MID)
        elif slug == "04_chronomancer":
            oput(9, by, CR_SH); oput(10, by, CR_MID); oput(11, by, BL_MID); oput(12, by, BL_HI); oput(13, by, CR_HI); oput(14, by, CR_MID)
            oput(9, by + 1, CR_SH); oput(10, by + 1, CR_HI); oput(11, by + 1, BL_HI); oput(12, by + 1, G_HI); oput(13, by + 1, CR_HI); oput(14, by + 1, CR_MID); oput(15, by + 1, W_HI)
            oput(9, by + 2, CR_SH); oput(10, by + 2, CR_MID); oput(11, by + 2, BL_SH); oput(12, by + 2, BL_HI); oput(13, by + 2, CR_HI); oput(14, by + 2, CR_MID)
            oput(9, by + 3, G_MID); oput(10, by + 3, G_HI); oput(11, by + 3, G_MID); oput(12, by + 3, G_HI); oput(13, by + 3, G_HI); oput(14, by + 3, G_MID)
            oput(9, by + 4, BL_SH); oput(10, by + 4, W_HI); oput(11, by + 4, BL_HI); oput(12, by + 4, W_HI); oput(13, by + 4, BL_HI); oput(14, by + 4, W_HI)
        elif slug == "05_bard":
            oput(9, by, CR_SH); oput(10, by, SG_MID); oput(11, by, SG_HI); oput(12, by, SG_HI); oput(13, by, SG_MID); oput(14, by, CR_MID)
            oput(9, by + 1, CR_SH); oput(10, by + 1, CO_MID); oput(11, by + 1, G_MID); oput(12, by + 1, G_HI); oput(13, by + 1, CO_HI); oput(14, by + 1, CR_HI); oput(15, by + 1, W_HI)
            oput(9, by + 2, CR_SH); oput(10, by + 2, CO_HI); oput(11, by + 2, CO_SH); oput(12, by + 2, CO_HI); oput(13, by + 2, CO_SH); oput(14, by + 2, CR_MID)
            oput(9, by + 3, SG_SH); oput(10, by + 3, SG_MID); oput(11, by + 3, G_HI); oput(12, by + 3, SG_HI); oput(13, by + 3, CO_HI); oput(14, by + 3, SG_MID)
            oput(9, by + 4, W_SH); oput(10, by + 4, W_HI); oput(11, by + 4, CO_MID); oput(12, by + 4, W_HI); oput(13, by + 4, CO_MID); oput(14, by + 4, W_HI)
        elif slug == "06_alchemist":
            oput(9, by, WD_SH); oput(10, by, WD_MID); oput(11, by, WD_HI); oput(12, by, WD_HI); oput(13, by, WD_MID); oput(14, by, WD_MID)
            oput(9, by + 1, WD_SH); oput(10, by + 1, WD_HI); oput(11, by + 1, WD_MID); oput(12, by + 1, WD_HI); oput(13, by + 1, WD_HI); oput(14, by + 1, WD_MID); oput(15, by + 1, W_HI)
            oput(9, by + 2, WD_SH); oput(10, by + 2, G_HI); oput(11, by + 2, WD_HI); oput(12, by + 2, WD_MID); oput(13, by + 2, WD_HI); oput(14, by + 2, WD_SH)
            oput(9, by + 3, CR_SH); oput(10, by + 3, CR_HI); oput(11, by + 3, CR_MID); oput(12, by + 3, CR_HI); oput(13, by + 3, CR_HI); oput(14, by + 3, CR_MID)
            oput(9, by + 4, OL_SH); oput(10, by + 4, OL_HI); oput(11, by + 4, OL_SH); oput(12, by + 4, OL_HI); oput(13, by + 4, OL_MID); oput(14, by + 4, OL_HI)
        elif slug == "07_dual_blade":
            oput(6, by + 3, PL_DP); oput(7, by + 3, LI_SH); oput(8, by + 3, PL_MID); oput(6, by + 4, G_HI); oput(8, by + 4, LI_HI)
            oput(9, by + 3, G_MID); oput(10, by + 3, PL_HI); oput(11, by + 3, PL_DP); oput(12, by + 3, G_HI); oput(13, by + 3, PL_HI); oput(14, by + 3, G_MID)
            oput(9, by + 4, LI_SH); oput(10, by + 4, LI_HI); oput(11, by + 4, LI_SH); oput(12, by + 4, LI_HI); oput(13, by + 4, LI_SH); oput(14, by + 4, LI_HI)
            oput(15, by + 1, LI_MID)
        elif slug == "08_dragon_lancer":
            # Full visible back outfit between high twintails: white bodice + gold wing pauldron + navy waist + white-gold swallowtail coat!
            oput(9, by, W_SH); oput(10, by, W_HI); oput(11, by, NV_SH); oput(12, by, G_HI); oput(13, by, W_HI); oput(14, by, G_HI)
            oput(9, by + 1, W_SH); oput(10, by + 1, W_HI); oput(11, by + 1, W_MID); oput(12, by + 1, W_HI); oput(13, by + 1, G_MID); oput(14, by + 1, G_HI); oput(15, by + 1, W_HI)
            oput(9, by + 2, NV_DP); oput(10, by + 2, NV_SH); oput(11, by + 2, G_MID); oput(12, by + 2, G_HI); oput(13, by + 2, NV_MID); oput(14, by + 2, NV_SH)
            oput(8, by + 3, W_HI); oput(9, by + 3, W_SH); oput(10, by + 3, W_HI); oput(11, by + 3, NV_SH); oput(12, by + 3, G_HI); oput(13, by + 3, W_HI); oput(14, by + 3, W_HI); oput(15, by + 3, W_HI)
            oput(8, by + 4, G_HI); oput(9, by + 4, W_SH); oput(10, by + 4, G_HI); oput(11, by + 4, NV_DP); oput(12, by + 4, W_HI); oput(13, by + 4, G_HI); oput(14, by + 4, W_HI); oput(15, by + 4, G_MID)
        elif slug == "09_forest_archer":
            oput(6, by + 3, GR_DP); oput(7, by + 3, GR_DP); oput(8, by + 3, GR_MID); oput(6, by + 4, G_HI); oput(8, by + 4, W_MID)
            oput(9, by + 3, WD_SH); oput(10, by + 3, WD_MID); oput(11, by + 3, WD_HI); oput(12, by + 3, G_HI); oput(13, by + 3, WD_HI); oput(14, by + 3, WD_HI)
            oput(9, by + 4, GR_DP); oput(10, by + 4, G_MID); oput(11, by + 4, W_HI); oput(12, by + 4, GR_HI); oput(13, by + 4, W_MID); oput(14, by + 4, G_MID)
            oput(15, by + 1, WD_HI)
        elif slug == "10_machinist":
            oput(6, by + 3, RM_DP); oput(7, by + 3, RM_SH); oput(8, by + 3, RM_MID); oput(6, by + 4, G_HI)
            oput(9, by, RM_SH); oput(10, by, RM_MID); oput(11, by, RM_HI); oput(12, by, RM_HI); oput(13, by, RM_HI); oput(14, by, RM_MID)
            oput(9, by + 1, RM_DP); oput(10, by + 1, RM_SH); oput(11, by + 1, RM_HI); oput(12, by + 1, RM_SH); oput(13, by + 1, RM_HI); oput(14, by + 1, RM_MID); oput(15, by + 1, RM_HI)
            oput(9, by + 2, RM_DP); oput(10, by + 2, RM_MID); oput(11, by + 2, RM_HI); oput(12, by + 2, RM_DP); oput(13, by + 2, RM_HI); oput(14, by + 2, RM_SH)
            oput(9, by + 3, G_MID); oput(10, by + 3, G_HI); oput(11, by + 3, G_MID); oput(12, by + 3, G_HI); oput(13, by + 3, G_HI); oput(14, by + 3, G_MID)
            oput(9, by + 4, RM_DP); oput(10, by + 4, W_HI); oput(11, by + 4, RM_HI); oput(12, by + 4, W_HI); oput(13, by + 4, RM_HI); oput(14, by + 4, W_HI)
        elif slug == "11_nebula_mage":
            oput(4, by + 1, VL_SH); oput(5, by + 1, VL_HI); oput(5, by + 2, VL_SH); oput(6, by + 2, VL_HI); oput(7, by + 2, VL_HI); oput(4, by + 3, G_HI)
            oput(8, by + 3, G_HI); oput(9, by + 3, G_MID); oput(10, by + 3, G_HI); oput(12, by + 3, G_HI); oput(13, by + 3, G_HI); oput(14, by + 3, G_HI); oput(15, by + 3, G_MID)
            oput(9, by + 4, W_SH); oput(10, by + 4, W_HI); oput(11, by + 4, NV_DP); oput(12, by + 4, G_HI); oput(13, by + 4, NV_HI); oput(14, by + 4, W_HI)
            oput(15, by + 1, W_HI); oput(15, by + 2, W_MID)
        elif slug == "12_causality_mage":
            oput(6, by + 3, VL_SH); oput(7, by + 3, VL_MID); oput(8, by + 3, VL_HI); oput(6, by + 4, G_HI)
            oput(9, by + 3, G_MID); oput(10, by + 3, G_HI); oput(11, by + 3, G_MID); oput(12, by + 3, G_HI); oput(13, by + 3, G_HI); oput(14, by + 3, G_MID)
            oput(9, by + 4, NV_DP); oput(10, by + 4, G_MID); oput(11, by + 4, NV_HI); oput(12, by + 4, G_HI); oput(13, by + 4, NV_HI); oput(14, by + 4, G_HI)
            oput(15, by + 1, W_HI)


def draw_character_dir(
    meta: dict,
    dk: str,
    head_dy: int = 0,
    body_dy: int = 0,
    weap_dy: int = 0,
    walk_step: int | None = None,
) -> Image.Image:
    """Render any of the 4 canonical Sephiria diagonal 3/4 directions (FR, FL, BL, BR)."""
    if dk == "front_right":
        arr = draw_facing_right_34(meta, is_back=False, head_dy=head_dy, body_dy=body_dy, weap_dy=weap_dy, walk_step=walk_step)
    elif dk == "front_left":
        arr = draw_facing_right_34(meta, is_back=False, head_dy=head_dy, body_dy=body_dy, weap_dy=weap_dy, walk_step=walk_step)[:, ::-1, :].copy()
    elif dk == "back_right":
        arr = draw_facing_right_34(meta, is_back=True, head_dy=head_dy, body_dy=body_dy, weap_dy=weap_dy, walk_step=walk_step)
    elif dk == "back_left":
        arr = draw_facing_right_34(meta, is_back=True, head_dy=head_dy, body_dy=body_dy, weap_dy=weap_dy, walk_step=walk_step)[:, ::-1, :].copy()
    else:
        raise ValueError(f"Unknown direction: {dk}")
    return Image.fromarray(arr, "RGBA")


def build_village_diorama_gif(all_frames: dict[str, dict[str, list[Image.Image]]]):
    """Build cozy Sephiria-palette mossy grass & dirt village diorama GIF showcasing all 4 diagonal directions!"""
    sw, sh = 180, 96
    bg = np.zeros((sh, sw, 4), dtype=np.uint8)
    GRASS_D = (74, 108, 66, 255)
    GRASS_M = (94, 132, 78, 255)
    DIRT_M  = (124, 90, 56, 255)
    DIRT_D  = (104, 74, 46, 255)
    DIRT_L  = (140, 104, 68, 255)
    STONE_L = (146, 152, 162, 255)
    STONE_D = (112, 118, 130, 255)
    STONE_O = (76, 82, 94, 255)

    bg[:, :] = GRASS_D
    rng = np.random.default_rng(42)
    for _ in range(180):
        gx, gy = int(rng.integers(0, sw)), int(rng.integers(0, sh))
        bg[gy, gx] = GRASS_M
    for y in range(24, 74):
        for x in range(10, 170):
            if (x < 18 or x > 162) and (y < 30 or y > 68):
                continue
            bg[y, x] = DIRT_M
    for x in range(12, 168, 3):
        dy = int((x * 7) % 3)
        bg[23:25 + dy, x:x + 2] = GRASS_M
        bg[72 - dy:75, x:x + 2] = GRASS_M
    for px0, py0 in [(34, 42), (62, 62), (96, 36), (126, 64), (146, 40), (78, 50)]:
        bg[py0:py0 + 2, px0:px0 + 3] = DIRT_D
        bg[py0, px0] = DIRT_L
    for fx, fy in [(8, 12), (16, 8), (22, 16), (156, 10), (166, 16), (14, 84), (26, 88), (154, 86), (168, 82)]:
        bg[fy, fx] = GOLD
        for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
            if 0 <= fx + dx < sw and 0 <= fy + dy < sh:
                bg[fy + dy, fx + dx] = WHITE
    for pcx in (34, 70, 106, 142):
        pcy = 49
        for yy in range(pcy - 6, pcy + 7):
            for xx in range(pcx - 7, pcx + 8):
                d2 = ((xx - pcx) / 7.2) ** 2 + ((yy - pcy) / 5.5) ** 2
                if d2 <= 1.0:
                    bg[yy, xx] = STONE_L if d2 < 0.72 else STONE_D
                    if d2 < 0.14:
                        bg[yy, xx] = STONE_O

    # Lively showcase of ALL 4 Sephiria diagonal directions (front_right, front_left, back_left, back_right)!
    placements = [
        ("05_bard",           22, 31, "front_right"),
        ("06_alchemist",      54, 31, "front_right"),
        ("07_dual_blade",     88, 31, "front_left"),
        ("08_dragon_lancer", 124, 31, "front_left"),
        ("09_forest_archer", 156, 31, "front_left"),
        ("01_guardian",       34, 49, "front_right"),
        ("02_lance_knight",   70, 49, "front_right"),
        ("03_hammer_knight", 106, 49, "front_left"),
        ("04_chronomancer",  142, 49, "front_left"),
        ("10_machinist",      36, 69, "back_right"),
        ("11_nebula_mage",    90, 69, "back_right"),
        ("12_causality_mage",144, 69, "back_left"),
    ]
    placements.sort(key=lambda t: t[2])

    gif_frames = []
    for fi in range(4):
        frame = Image.fromarray(bg.copy(), "RGBA")
        draw = ImageDraw.Draw(frame)
        for idx, (slug, cx, cy, dk) in enumerate(placements):
            pfi = (fi + (idx % 2)) % 4
            sp = all_frames[slug][dk][pfi]
            sh_col = (84, 88, 98, 255) if cy == 49 else (88, 62, 38, 255)
            draw.ellipse([cx - 5, cy - 1, cx + 5, cy + 1], fill=sh_col)
            frame.alpha_composite(sp, (cx - 12, cy - FOOT_Y))
        gif_frames.append(frame.resize((sw * 4, sh * 4), Image.Resampling.NEAREST).convert("P", palette=Image.Palette.ADAPTIVE, colors=128))

    out_gif = OUT_ROOT / "Preview-Sephiria12-Village-Diorama.gif"
    gif_frames[0].save(
        out_gif,
        save_all=True,
        append_images=gif_frames[1:],
        duration=int(round(1000 / IDLE_FPS)),
        loop=0,
        optimize=True,
    )
    static_png = OUT_ROOT / "Preview-Sephiria12-Village-Diorama.png"
    gif_frames[0].convert("RGB").save(static_png)
    print("Saved Sephiria diorama GIF:", out_gif)
    return out_gif


def build_master_sheet(all_base: dict[str, dict[str, Image.Image]], infos: list[dict]):
    """Build 4x (96px) showcase sheet of all 12 Sephiria tiny characters x 4 diagonal directions."""
    f_title = load_font(21, bold=True)
    f_sub = load_font(13, bold=False)
    f_name = load_font(15, bold=True)
    f_dir = load_font(11, bold=False)

    cols, rows = 2, 6
    cw, ch = 532, 130
    W = 32 + cols * cw + 20
    H = 74 + rows * (ch + 10) + 16
    img = Image.new("RGBA", (W, H), (22, 28, 26, 255))
    draw = ImageDraw.Draw(img)
    draw.text((20, 14), "ASTELLA · 세피리아(Sephiria) 캐릭터 본체 12종 (무기 분리형 · 대각 4방향 · 24×24)", fill=(242, 212, 130, 255), font=f_title)
    draw.text((20, 44), "정면 오른쪽(FR) · 정면 왼쪽(FL) · 후면 왼쪽(BL) · 후면 오른쪽(BR) | 무기 제거 본체 · 별도 무기 스프라이트 장착용 소켓 포함", fill=(164, 198, 162, 255), font=f_sub)

    for idx, info in enumerate(infos):
        col = idx // 6
        row = idx % 6
        x0 = 20 + col * (cw + 12)
        y0 = 74 + row * (ch + 10)
        draw.rounded_rectangle([x0, y0, x0 + cw, y0 + ch], radius=10, fill=(32, 40, 36, 255), outline=(78, 102, 76, 255))
        draw.rounded_rectangle([x0 + 10, y0 + 10, x0 + 38, y0 + 30], radius=5, fill=(238, 198, 96, 255))
        draw.text((x0 + 15, y0 + 11), info["num"], fill=(28, 22, 34, 255), font=f_name)
        draw.text((x0 + 10, y0 + 36), info["ko"], fill=(246, 242, 232, 255), font=f_name)
        draw.text((x0 + 10, y0 + 58), info["en"], fill=(166, 206, 162, 255), font=f_dir)
        draw.text((x0 + 10, y0 + 76), f"{info['role']} · {info['sharedColors']}색", fill=(180, 196, 184, 255), font=f_dir)

        for ci, (dk, dko, _dtag) in enumerate(DIRS):
            sx = x0 + 126 + ci * 100
            sy = y0 + 12
            draw.rounded_rectangle([sx, sy, sx + 96, sy + 106], radius=7, fill=(92, 72, 48, 255), outline=(124, 98, 66, 255))
            draw.ellipse([sx + 28, sy + 82, sx + 68, sy + 90], fill=(70, 52, 34, 255))
            sp = all_base[info["slug"]][dk].resize((96, 96), Image.Resampling.NEAREST)
            img.alpha_composite(sp, (sx, sy + 5))
            draw.text((sx + 5, sy + 3), dko, fill=(242, 226, 196, 255), font=f_dir)

    out_p = OUT_ROOT / "Preview-Sephiria12-All4Dir-Sheet.png"
    img.convert("RGB").save(out_p)
    print("Saved Sephiria 4-dir master sheet:", out_p)


def png_b64(im: Image.Image) -> str:
    buf = io.BytesIO()
    im.save(buf, format="PNG")
    return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode("ascii")


def build_walk_live_gif_and_strip(all_walk: dict[str, dict[str, list[Image.Image]]], infos: list[dict]):
    """Build animated Sephiria village WALK diorama GIF (12 chars patrolling!) + 4-frame walk inspection strip."""
    # 1. 4-frame walk strip for visual QA (all 12 chars x front_right F0..F3 + back_right F0..F3)
    f_hdr = load_font(18, bold=True)
    f_sub = load_font(12, bold=False)
    cw, ch = 560, 74
    W = 28 + 2 * cw + 12
    H = 62 + 6 * (ch + 6) + 12
    strip = Image.new("RGBA", (W, H), (22, 28, 26, 255))
    dr = ImageDraw.Draw(strip)
    dr.text((16, 12), "ASTELLA · 세피리아(Sephiria) 캐릭터 본체(무기 분리) 4프레임 걷기 검수판 (정면 오른쪽 F0~F3 | 후면 오른쪽 F0~F3)", fill=(242, 212, 130, 255), font=f_hdr)
    for idx, info in enumerate(infos):
        col, row = idx // 6, idx % 6
        x0 = 16 + col * (cw + 12)
        y0 = 54 + row * (ch + 6)
        dr.rounded_rectangle([x0, y0, x0 + cw, y0 + ch], radius=8, fill=(32, 40, 36, 255), outline=(74, 96, 72, 255))
        dr.text((x0 + 10, y0 + 16), f"{info['num']} {info['ko']}", fill=(246, 242, 232, 255), font=f_sub)
        dr.text((x0 + 10, y0 + 36), "FR 0..3 | BR 0..3", fill=(166, 204, 162, 255), font=f_sub)
        slug = info["slug"]
        for k, (dk, fi) in enumerate([("front_right", 0), ("front_right", 1), ("front_right", 2), ("front_right", 3), ("back_right", 0), ("back_right", 1), ("back_right", 2), ("back_right", 3)]):
            sx = x0 + 132 + k * 52 + (8 if k >= 4 else 0)
            dr.rounded_rectangle([sx, y0 + 10, sx + 48, y0 + 64], radius=5, fill=(96, 74, 48, 255), outline=(124, 98, 66, 255))
            dr.ellipse([sx + 13, y0 + 51, sx + 35, y0 + 56], fill=(74, 54, 34, 255))
            strip.alpha_composite(all_walk[slug][dk][fi].resize((48, 48), Image.Resampling.NEAREST), (sx, y0 + 12))
    out_strip = OUT_ROOT / "Preview-Sephiria12-Walk-Strip.png"
    strip.convert("RGB").save(out_strip)
    print("Saved Sephiria walk strip:", out_strip)

    # 2. Live patrolling Sephiria village WALK GIF (24 frames = smooth loop around courtyard!)
    sw, sh = 180, 96
    bg = np.zeros((sh, sw, 4), dtype=np.uint8)
    GRASS_D, GRASS_M = (74, 108, 66, 255), (94, 132, 78, 255)
    DIRT_M, DIRT_D, DIRT_L = (124, 90, 56, 255), (104, 74, 46, 255), (140, 104, 68, 255)
    STONE_L, STONE_D, STONE_O = (146, 152, 162, 255), (112, 118, 130, 255), (76, 82, 94, 255)
    bg[:, :] = GRASS_D
    rng = np.random.default_rng(42)
    for _ in range(180):
        bg[int(rng.integers(0, sh)), int(rng.integers(0, sw))] = GRASS_M
    for y in range(24, 74):
        for x in range(10, 170):
            if (x < 18 or x > 162) and (y < 30 or y > 68):
                continue
            bg[y, x] = DIRT_M
    for x in range(12, 168, 3):
        dy = int((x * 7) % 3)
        bg[23:25 + dy, x:x + 2] = GRASS_M
        bg[72 - dy:75, x:x + 2] = GRASS_M
    for px0, py0 in [(34, 42), (62, 62), (96, 36), (126, 64), (146, 40), (78, 50)]:
        bg[py0:py0 + 2, px0:px0 + 3] = DIRT_D
        bg[py0, px0] = DIRT_L
    for fx, fy in [(8, 12), (16, 8), (22, 16), (156, 10), (166, 16), (14, 84), (26, 88), (154, 86), (168, 82)]:
        bg[fy, fx] = GOLD
        for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
            if 0 <= fx + dx < sw and 0 <= fy + dy < sh:
                bg[fy + dy, fx + dx] = WHITE
    for pcx in (34, 70, 106, 142):
        pcy = 49
        for yy in range(pcy - 6, pcy + 7):
            for xx in range(pcx - 7, pcx + 8):
                d2 = ((xx - pcx) / 7.2) ** 2 + ((yy - pcy) / 5.5) ** 2
                if d2 <= 1.0:
                    bg[yy, xx] = STONE_L if d2 < 0.72 else STONE_D
                    if d2 < 0.14:
                        bg[yy, xx] = STONE_O

    # 12 characters patrolling small diamond loops (24 steps per full loop!)
    homes = [
        ("01_guardian",       34, 49), ("02_lance_knight",   70, 49),
        ("03_hammer_knight", 106, 49), ("04_chronomancer",  142, 49),
        ("05_bard",           24, 32), ("06_alchemist",      56, 32),
        ("07_dual_blade",     90, 32), ("08_dragon_lancer", 124, 32),
        ("09_forest_archer", 154, 32), ("10_machinist",      40, 67),
        ("11_nebula_mage",    92, 67), ("12_causality_mage",142, 67),
    ]
    n_steps = 24
    gframes = []
    for t in range(n_steps):
        frame = Image.fromarray(bg.copy(), "RGBA")
        drf = ImageDraw.Draw(frame)
        objs = []
        for idx, (slug, hx, hy) in enumerate(homes):
            ang = 2.0 * np.pi * ((t + idx * 2) % n_steps) / n_steps
            ang_next = 2.0 * np.pi * ((t + 1 + idx * 2) % n_steps) / n_steps
            rx, ry = 10.0, 4.0
            cx = hx + rx * np.cos(ang)
            cy = hy + ry * np.sin(ang)
            vx = np.cos(ang_next) - np.cos(ang)
            vy = np.sin(ang_next) - np.sin(ang)
            if vy >= 0:
                dk = "front_right" if vx >= 0 else "front_left"
            else:
                dk = "back_right" if vx >= 0 else "back_left"
            objs.append((cy, cx, slug, dk, (t + idx) % 4))
        objs.sort(key=lambda o: o[0])
        for cy, cx, slug, dk, wf in objs:
            ix, iy = int(round(cx)), int(round(cy))
            drf.ellipse([ix - 5, iy - 1, ix + 5, iy + 1], fill=(88, 62, 38, 255))
            frame.alpha_composite(all_walk[slug][dk][wf], (ix - 12, iy - FOOT_Y))
        gframes.append(frame.resize((sw * 4, sh * 4), Image.Resampling.NEAREST).convert("P", palette=Image.Palette.ADAPTIVE, colors=128))
    out_gif = OUT_ROOT / "Preview-Sephiria12-Walk-Live.gif"
    gframes[0].save(out_gif, save_all=True, append_images=gframes[1:], duration=int(round(1000 / WALK_FPS)), loop=0, optimize=True)
    print("Saved Sephiria walking village GIF:", out_gif)


def build_html_viewer(
    all_idle: dict[str, dict[str, list[Image.Image]]],
    all_walk: dict[str, dict[str, list[Image.Image]]],
    infos: list[dict],
):
    """Build self-contained iPad-safe (width=920) Sephiria diagonal 4-dir Idle + Walk live viewer."""
    payload = []
    for info in infos:
        slug = info["slug"]
        imap = {dk: [png_b64(im) for im in all_idle[slug][dk]] for dk, _, _ in DIRS}
        wmap = {dk: [png_b64(im) for im in all_walk[slug][dk]] for dk, _, _ in DIRS}
        payload.append({
            "num": info["num"], "slug": slug, "ko": info["ko"], "en": info["en"],
            "role": info["role"], "colors": info["sharedColors"], "idle": imap, "walk": wmap,
        })

    data_json = json.dumps(payload, ensure_ascii=False)
    dirs_json = json.dumps([{"key": dk, "ko": dko, "tag": dtag} for dk, dko, dtag in DIRS], ensure_ascii=False)

    html = f"""<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=920" />
<title>Astella · 세피리아(Sephiria) 대각 4방향 대기+걷기 초미니 도트 12캐릭터</title>
<style>
  * {{ box-sizing: border-box; }}
  body {{
    width: 900px;
    margin: 0 auto;
    padding: 16px 12px 36px;
    background: #171e1a;
    color: #f3efe4;
    font-family: 'Malgun Gothic', 'Apple SD Gothic Neo', sans-serif;
  }}
  h1 {{ margin: 0 0 6px; font-size: 21px; color: #f4d37c; }}
  .sub {{ font-size: 13px; color: #a7c5a3; margin-bottom: 14px; }}
  .bar {{
    display: flex; flex-wrap: wrap; gap: 8px; align-items: center;
    background: #222d26; border: 1px solid #425c45; border-radius: 10px;
    padding: 10px 12px; margin-bottom: 14px;
  }}
  .bar button {{
    background: #2f4034; color: #f3efe4; border: 1px solid #557658;
    border-radius: 7px; padding: 6px 11px; font-size: 13px; cursor: pointer;
  }}
  .bar button.active {{ background: #e8be5a; color: #1d1724; font-weight: 700; border-color: #ffe399; }}
  .sep {{ width: 1px; height: 22px; background: #46624a; margin: 0 2px; }}
  .stage-box {{
    background: #222d26; border: 1px solid #48644b; border-radius: 12px;
    padding: 10px; margin-bottom: 16px; text-align: center;
  }}
  .stage-title {{ font-size: 13px; color: #cde2c6; margin-bottom: 8px; text-align: left; }}
  canvas {{ image-rendering: pixelated; image-rendering: crisp-edges; border-radius: 8px; }}
  .grid {{ display: grid; grid-template-columns: repeat(2, 1fr); gap: 10px; }}
  .card {{ background: #202a24; border: 1px solid #3f5842; border-radius: 10px; padding: 10px; }}
  .card-hd {{ display: flex; align-items: center; gap: 7px; margin-bottom: 8px; }}
  .badge {{
    background: #e8be5a; color: #1d1724; font-weight: 800; font-size: 12px;
    padding: 2px 6px; border-radius: 5px;
  }}
  .cname {{ font-size: 15px; font-weight: 700; }}
  .cmeta {{ font-size: 11px; color: #9db89a; margin-left: auto; }}
  .dirs {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 5px; }}
  .cell {{
    background: #6f5235; border: 1px solid #8a6946; border-radius: 6px;
    padding: 6px 2px 5px; text-align: center;
  }}
  .cell .lbl {{ font-size: 10px; color: #f0e0c4; margin-top: 3px; }}
  .cell img {{ image-rendering: pixelated; image-rendering: crisp-edges; display: block; margin: 0 auto; }}
</style>
</head>
<body>
  <h1>ASTELLA · 세피리아(Sephiria) 캐릭터 본체 12종 (무기 분리 · 대각 4방향)</h1>
  <div class="sub">24×24 네이티브 본체 · 정면 오른쪽 / 정면 왼쪽 / 후면 왼쪽 / 후면 오른쪽 · 대기 4F(6fps) + 걷기 4F(8fps) · 별도 무기 결합용</div>

  <div class="bar">
    <button class="mbtn active" data-m="walk">🚶 걷기 (Walk 4F)</button>
    <button class="mbtn" data-m="idle">🧍 대기 (Idle 4F)</button>
    <div class="sep"></div>
    <button id="btnPlay" class="active">▶ 재생 중</button>
    <button class="zbtn" data-z="2">2×</button>
    <button class="zbtn active" data-z="3">3×</button>
    <button class="zbtn" data-z="4">4×</button>
    <div class="sep"></div>
    <button class="bgbtn active" data-bg="#6f5235">흙길</button>
    <button class="bgbtn" data-bg="#4a6c42">잔디</button>
    <button class="bgbtn" data-bg="#1d2536">다크</button>
  </div>

  <div class="stage-box">
    <div class="stage-title" id="stageTitle">세피리아 광장 라이브 디오라마 — 12캐릭터 걷기 순찰 중 (대각 4방향 자동 전환)</div>
    <canvas id="diorama" width="720" height="384" style="width:720px;height:384px;"></canvas>
  </div>

  <div class="grid" id="rosterGrid"></div>

<script>
const ROSTER = {data_json};
const DIRS = {dirs_json};
let mode = "walk";
let playing = true;
let zoom = 3;
let cellBg = "#6f5235";
let frameIdx = 0;
let patrolTick = 0;

const imgCache = {{}};
for (const ch of ROSTER) {{
  imgCache[ch.slug] = {{ idle: {{}}, walk: {{}} }};
  for (const d of DIRS) {{
    imgCache[ch.slug].idle[d.key] = ch.idle[d.key].map(src => {{ const im = new Image(); im.src = src; return im; }});
    imgCache[ch.slug].walk[d.key] = ch.walk[d.key].map(src => {{ const im = new Image(); im.src = src; return im; }});
  }}
}}

const grid = document.getElementById("rosterGrid");
const domImgs = [];
for (const ch of ROSTER) {{
  const card = document.createElement("div");
  card.className = "card";
  card.innerHTML = `<div class="card-hd"><span class="badge">${{ch.num}}</span><span class="cname">${{ch.ko}}</span><span class="cmeta">${{ch.role}} · ${{ch.colors}}색</span></div><div class="dirs"></div>`;
  const dirsEl = card.querySelector(".dirs");
  for (const d of DIRS) {{
    const cell = document.createElement("div");
    cell.className = "cell";
    const im = document.createElement("img");
    im.width = 24 * zoom;
    im.height = 24 * zoom;
    im.src = ch.walk[d.key][0];
    domImgs.push({{ el: im, idle: ch.idle[d.key], walk: ch.walk[d.key] }});
    const lbl = document.createElement("div");
    lbl.className = "lbl";
    lbl.textContent = d.ko;
    cell.appendChild(im);
    cell.appendChild(lbl);
    dirsEl.appendChild(cell);
  }}
  grid.appendChild(card);
}}

const cv = document.getElementById("diorama");
const ctx = cv.getContext("2d");
ctx.imageSmoothingEnabled = false;

const PLACES = [
  ["05_bard",           24, 32, "front_right"],
  ["06_alchemist",      56, 32, "front_right"],
  ["07_dual_blade",     90, 32, "front_left"],
  ["08_dragon_lancer", 124, 32, "front_left"],
  ["09_forest_archer", 154, 32, "front_left"],
  ["01_guardian",       34, 49, "front_right"],
  ["02_lance_knight",   70, 49, "front_right"],
  ["03_hammer_knight", 106, 49, "front_left"],
  ["04_chronomancer",  142, 49, "front_left"],
  ["10_machinist",      40, 67, "back_right"],
  ["11_nebula_mage",    92, 67, "back_right"],
  ["12_causality_mage",142, 67, "back_left"],
];

function drawDiorama() {{
  const S = 4;
  ctx.fillStyle = "#4a6c42";
  ctx.fillRect(0, 0, 720, 384);
  ctx.fillStyle = "#7c5a38";
  ctx.fillRect(10 * S, 24 * S, 160 * S, 50 * S);
  ctx.fillStyle = "#5e844e";
  for (let x = 12; x < 168; x += 3) {{
    const dy = (x * 7) % 3;
    ctx.fillRect(x * S, 23 * S, 2 * S, (2 + dy) * S);
    ctx.fillRect(x * S, (72 - dy) * S, 2 * S, (3 + dy) * S);
  }}
  const flowers = [[8,12],[16,8],[22,16],[156,10],[166,16],[14,84],[26,88],[154,86],[168,82]];
  for (const [fx, fy] of flowers) {{
    ctx.fillStyle = "#f6f4f0";
    ctx.fillRect((fx-1)*S, fy*S, 3*S, S);
    ctx.fillRect(fx*S, (fy-1)*S, S, 3*S);
    ctx.fillStyle = "#f0c860";
    ctx.fillRect(fx*S, fy*S, S, S);
  }}
  for (const pcx of [34, 70, 106, 142]) {{
    ctx.fillStyle = "#707682";
    ctx.beginPath(); ctx.ellipse(pcx*S, 49*S, 7*S, 5*S, 0, 0, Math.PI*2); ctx.fill();
    ctx.fillStyle = "#9298a2";
    ctx.beginPath(); ctx.ellipse(pcx*S, 49*S, 5.5*S, 3.8*S, 0, 0, Math.PI*2); ctx.fill();
    ctx.fillStyle = "#4c525e";
    ctx.fillRect((pcx-1)*S, 48*S, 2*S, 2*S);
  }}

  const drawList = PLACES.map(([slug, hx, hy, idleDir], idx) => {{
    if (mode === "idle") {{
      return {{ slug, cx: hx, cy: hy, dk: idleDir, fi: (frameIdx + (idx % 2)) % 4 }};
    }}
    const ang = (patrolTick * 0.14 + idx * 0.55);
    const angN = ang + 0.14;
    const cx = hx + 10 * Math.cos(ang);
    const cy = hy + 4 * Math.sin(ang);
    const vx = Math.cos(angN) - Math.cos(ang);
    const vy = Math.sin(angN) - Math.sin(ang);
    const dk = vy >= 0 ? (vx >= 0 ? "front_right" : "front_left") : (vx >= 0 ? "back_right" : "back_left");
    return {{ slug, cx, cy, dk, fi: (frameIdx + idx) % 4 }};
  }});
  drawList.sort((a, b) => a.cy - b.cy);

  for (const o of drawList) {{
    ctx.fillStyle = (mode === "idle" && o.cy === 49) ? "#545862" : "#583e26";
    ctx.beginPath(); ctx.ellipse(Math.round(o.cx)*S, Math.round(o.cy)*S, 5*S, 1.5*S, 0, 0, Math.PI*2); ctx.fill();
    const im = imgCache[o.slug][mode][o.dk][o.fi];
    if (im.complete) {{
      ctx.drawImage(im, Math.round(o.cx - 12)*S, Math.round(o.cy - 21)*S, 24*S, 24*S);
    }}
  }}
}}

let lastMs = 0;
function loop(ts) {{
  const stepMs = mode === "walk" ? 125 : 167; // 8fps walk vs 6fps idle
  if (playing && ts - lastMs >= stepMs) {{
    lastMs = ts;
    frameIdx = (frameIdx + 1) % 4;
    patrolTick += 1;
    for (const item of domImgs) item.el.src = item[mode][frameIdx];
    drawDiorama();
  }}
  requestAnimationFrame(loop);
}}
setTimeout(drawDiorama, 60);
requestAnimationFrame(loop);

document.querySelectorAll(".mbtn").forEach(btn => {{
  btn.onclick = () => {{
    mode = btn.dataset.m;
    document.querySelectorAll(".mbtn").forEach(b => b.classList.toggle("active", b === btn));
    document.getElementById("stageTitle").textContent = mode === "walk"
      ? "세피리아 광장 라이브 디오라마 — 12캐릭터 걷기 순찰 중 (대각 4방향 자동 전환)"
      : "세피리아 광장 라이브 디오라마 — 12캐릭터 제자리 대기 호흡 중";
    for (const item of domImgs) item.el.src = item[mode][frameIdx];
    drawDiorama();
  }};
}});
document.getElementById("btnPlay").onclick = function() {{
  playing = !playing;
  this.classList.toggle("active", playing);
  this.textContent = playing ? "▶ 재생 중" : "⏸ 일시정지";
}};
document.querySelectorAll(".zbtn").forEach(btn => {{
  btn.onclick = () => {{
    zoom = parseInt(btn.dataset.z, 10);
    document.querySelectorAll(".zbtn").forEach(b => b.classList.toggle("active", b === btn));
    const px = 24 * zoom;
    for (const item of domImgs) {{ item.el.width = px; item.el.height = px; }}
  }};
}});
document.querySelectorAll(".bgbtn").forEach(btn => {{
  btn.onclick = () => {{
    cellBg = btn.dataset.bg;
    document.querySelectorAll(".bgbtn").forEach(b => b.classList.toggle("active", b === btn));
    document.querySelectorAll(".cell").forEach(c => c.style.background = cellBg);
  }};
}});
</script>
</body>
</html>
"""
    for fn in ("sephiria-tiny-12chars.html", "index.html"):
        p = OUT_ROOT / fn
        p.write_text(html, encoding="utf-8")
        print("Saved Sephiria HTML viewer:", p)


def main():
    OUT_ROOT.mkdir(parents=True, exist_ok=True)
    all_base: dict[str, dict[str, Image.Image]] = {}
    all_idle: dict[str, dict[str, list[Image.Image]]] = {}
    all_walk: dict[str, dict[str, list[Image.Image]]] = {}
    infos = []

    BOUNCE_4F = [
        (0, 0, 0),    # F0: neutral
        (-1, -1, -1), # F1: snappy upward bob
        (0, 0, 0),    # F2: neutral
        (1, 0, 1),    # F3: cozy 1px head squash
    ]

    for meta in ROSTER:
        slug = meta["slug"]
        cdir = OUT_ROOT / slug
        nat_dir = cdir / "Native-24px"
        idle_dir = cdir / "Idle-4F"
        f_dir = idle_dir / "Frames-24px"
        walk_dir = cdir / "Walk-4F"
        wf_dir = walk_dir / "Frames-24px"
        for d in (nat_dir, idle_dir, walk_dir):
            if d.exists():
                shutil.rmtree(d)
        for d in (nat_dir, idle_dir, f_dir, walk_dir, wf_dir):
            d.mkdir(parents=True, exist_ok=True)

        base_map = {}
        idle_map = {}
        walk_map = {}
        sheet4 = Image.new("RGBA", (NATIVE * 4, NATIVE), (0, 0, 0, 0))
        idle_sheet = Image.new("RGBA", (NATIVE * 4, NATIVE * 4), (0, 0, 0, 0))
        walk_sheet = Image.new("RGBA", (NATIVE * 4, NATIVE * 4), (0, 0, 0, 0))
        all_cols = set()

        for ri, (dk, _dko, _dtag) in enumerate(DIRS):
            d_idle = []
            for fi, (hdy, bdy, wdy) in enumerate(BOUNCE_4F):
                im = draw_character_dir(meta, dk, head_dy=hdy, body_dy=bdy, weap_dy=wdy, walk_step=None)
                im.save(f_dir / f"{slug}_tiny_{dk}_f{fi:02d}.png", format="PNG")
                idle_sheet.alpha_composite(im, (fi * NATIVE, ri * NATIVE))
                d_idle.append(im)
                if fi == 0:
                    im.save(nat_dir / f"{slug}_{dk}.png", format="PNG")
                    sheet4.alpha_composite(im, (ri * NATIVE, 0))
                    arr = np.asarray(im)
                    fg = arr[:, :, 3] > 0
                    for c in np.unique(arr[fg][:, :3], axis=0):
                        all_cols.add(tuple(int(v) for v in c))
            base_map[dk] = d_idle[0]
            idle_map[dk] = d_idle

            d_walk = []
            for wi in range(4):
                wim = draw_character_dir(meta, dk, walk_step=wi)
                wim.save(wf_dir / f"{slug}_walk_{dk}_f{wi:02d}.png", format="PNG")
                walk_sheet.alpha_composite(wim, (wi * NATIVE, ri * NATIVE))
                d_walk.append(wim)
            walk_map[dk] = d_walk

        sheet4.save(nat_dir / f"{slug}_4Dir_Sheet.png", format="PNG")
        idle_sheet.save(idle_dir / f"{slug}_Idle_4F_Sheet.png", format="PNG")
        walk_sheet.save(walk_dir / f"{slug}_Walk_4F_Sheet.png", format="PNG")

        for anim_map, out_gif_p, fps_val in [
            (idle_map, idle_dir / f"{slug}_Idle_4x.gif", IDLE_FPS),
            (walk_map, walk_dir / f"{slug}_Walk_4x.gif", WALK_FPS),
        ]:
            gfs = []
            for fi in range(4):
                strip = Image.new("RGBA", (96 * 4, 108), (111, 82, 53, 255))
                dr = ImageDraw.Draw(strip)
                for ci, (dk, _, _) in enumerate(DIRS):
                    dr.ellipse([ci * 96 + 28, 86, ci * 96 + 68, 94], fill=(82, 58, 36, 255))
                    strip.alpha_composite(anim_map[dk][fi].resize((96, 96), Image.Resampling.NEAREST), (ci * 96, 4))
                gfs.append(strip.convert("P", palette=Image.Palette.ADAPTIVE, colors=64))
            gfs[0].save(out_gif_p, save_all=True, append_images=gfs[1:], duration=int(round(1000 / fps_val)), loop=0, optimize=True)

        info = {
            "num": meta["num"], "slug": slug, "ko": meta["ko"], "en": meta["en"],
            "role": meta["role"], "nativeSize": NATIVE, "footPivotY": FOOT_Y,
            "unarmedBodyOnly": True,
            "directions": [d[0] for d in DIRS],
            "weaponSocket": {
                "front_right": {"x": 16, "y": 16, "layer": "front"},
                "front_left":  {"x": 7,  "y": 16, "layer": "front"},
                "back_left":   {"x": 7,  "y": 15, "layer": "back"},
                "back_right":  {"x": 16, "y": 15, "layer": "back"},
            },
            "sharedColors": len(all_cols),
            "idleFps": IDLE_FPS, "idleFrames": 4,
            "walkFps": WALK_FPS, "walkFrames": 4,
        }
        (cdir / "manifest.json").write_text(json.dumps(info, ensure_ascii=False, indent=2), encoding="utf-8")
        infos.append(info)
        all_base[slug] = base_map
        all_idle[slug] = idle_map
        all_walk[slug] = walk_map
        print(f"[{info['num']}] {info['ko']}: 24x24 diagonal 4-dir Idle+Walk | {info['sharedColors']} colors")

    (OUT_ROOT / "roster_manifest.json").write_text(json.dumps(infos, ensure_ascii=False, indent=2), encoding="utf-8")
    build_master_sheet(all_base, infos)
    build_village_diorama_gif(all_idle)
    build_walk_live_gif_and_strip(all_walk, infos)
    build_html_viewer(all_idle, all_walk, infos)
    print("ALL 12 SEPHIRIA TINY CHARACTERS (IDLE + WALK) BUILT SUCCESSFULLY!")


if __name__ == "__main__":
    main()
