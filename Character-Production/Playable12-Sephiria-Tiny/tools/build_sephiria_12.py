"""
Build all 12 Astella Playable Characters in Sephiria-style ultra-tiny micro-pixel art (24x24 native).
- Crisp 1px plum-charcoal outer silhouette outline (#1f1928)
- Adorable 11-13px wide x 14-16px tall body, symmetrical 1x2px Sephiria dot-eyes, flat 2-tone micro shading
- 4 directions (SOUTH, EAST, NORTH, WEST) + snappy 4-frame (6.0fps) Sephiria idle bounce
- Cozy Sephiria-palette mossy grass & dirt village diorama GIF + interactive HTML viewer (width=920 iPad-safe)
"""
from __future__ import annotations

import base64
import io
import json
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont

REPO_ROOT = Path(__file__).resolve().parents[3]
OUT_ROOT = REPO_ROOT / "Character-Production" / "Playable12-Sephiria-Tiny"
NATIVE = 24
FOOT_Y = 21  # Ground baseline inside 24x24 canvas (Unity pivot = 0.5, 0.125)
IDLE_FPS = 6.0
DIRS = [("south", "정면 S"), ("east", "동쪽 E"), ("north", "후면 N"), ("west", "서쪽 W")]

OUTLINE = (31, 25, 40, 255)   # Sephiria dark plum-charcoal outline (#1f1928)
SKIN    = (252, 224, 198, 255)
SKIN_SH = (232, 186, 158, 255)
BLUSH   = (238, 162, 152, 255)
WHITE   = (246, 244, 240, 255)
WHITE_S = (206, 206, 216, 255)
GOLD    = (240, 200, 96, 255)
GOLD_S  = (186, 140, 58, 255)
BOOT_W  = (240, 234, 224, 255)
BOOT_D  = (110, 96, 108, 255)
IRON    = (210, 220, 232, 255)
IRON_S  = (132, 144, 166, 255)
WOOD    = (148, 96, 58, 255)
WOOD_S  = (98, 60, 38, 255)

ROSTER = [
    {
        "num": "01", "slug": "01_guardian", "ko": "수호기사", "en": "Guardian Knight", "role": "탱커",
        "hair": (222, 224, 236, 255), "hair_s": (162, 166, 190, 255),
        "eye": (64, 118, 204, 255),
        "body": (42, 56, 104, 255), "body_s": (28, 38, 74, 255), "trim": GOLD, "cape": WHITE,
        "headgear": "bow_navy", "weapon": "sword_shield", "hair_style": "long",
    },
    {
        "num": "02", "slug": "02_lance_knight", "ko": "랜스 창기사", "en": "Lance Knight", "role": "탱커",
        "hair": (246, 204, 108, 255), "hair_s": (206, 150, 62, 255),
        "eye": (58, 120, 206, 255),
        "body": (44, 62, 112, 255), "body_s": (28, 40, 78, 255), "trim": GOLD, "cape": WHITE,
        "headgear": "none", "weapon": "lance_shield", "hair_style": "bob",
    },
    {
        "num": "03", "slug": "03_hammer_knight", "ko": "성전 망치 기사", "en": "Hammer Knight", "role": "탱커",
        "hair": (226, 218, 236, 255), "hair_s": (170, 160, 188, 255),
        "eye": (64, 120, 206, 255),
        "body": (42, 54, 96, 255), "body_s": (28, 36, 68, 255), "trim": GOLD, "cape": WHITE,
        "headgear": "beret", "weapon": "warhammer", "hair_style": "long",
    },
    {
        "num": "04", "slug": "04_chronomancer", "ko": "시간술사", "en": "Chronomancer", "role": "힐러/지원",
        "hair": (212, 184, 238, 255), "hair_s": (158, 128, 192, 255),
        "eye": (76, 146, 224, 255),
        "body": (244, 240, 232, 255), "body_s": (64, 108, 178, 255), "trim": GOLD, "cape": (232, 228, 220, 255),
        "headgear": "clock_pin", "weapon": "watch_dial", "hair_style": "bob",
    },
    {
        "num": "05", "slug": "05_bard", "ko": "음유시인", "en": "Bard", "role": "힐러/지원",
        "hair": (246, 172, 158, 255), "hair_s": (204, 122, 114, 255),
        "eye": (98, 168, 76, 255),
        "body": (246, 236, 218, 255), "body_s": (212, 118, 112, 255), "trim": (122, 146, 94, 255), "cape": (244, 234, 214, 255),
        "headgear": "flower", "weapon": "harp", "hair_style": "bob",
    },
    {
        "num": "06", "slug": "06_alchemist", "ko": "연금술사", "en": "Alchemist", "role": "힐러/지원",
        "hair": (132, 122, 92, 255), "hair_s": (88, 82, 60, 255),
        "eye": (58, 166, 174, 255),
        "body": (118, 130, 96, 255), "body_s": (82, 92, 66, 255), "trim": (242, 234, 214, 255), "cape": (146, 102, 70, 255),
        "headgear": "goggles_gold", "weapon": "flask", "hair_style": "bob",
    },
    {
        "num": "07", "slug": "07_dual_blade", "ko": "쌍검 암살자", "en": "Dual-Blade", "role": "근접 딜러",
        "hair": (224, 222, 238, 255), "hair_s": (156, 148, 184, 255),
        "eye": (136, 98, 204, 255),
        "body": (68, 56, 98, 255), "body_s": (44, 34, 68, 255), "trim": (176, 138, 224, 255), "cape": (54, 42, 82, 255),
        "headgear": "ribbon_violet", "weapon": "dual_blades", "hair_style": "long",
    },
    {
        "num": "08", "slug": "08_dragon_lancer", "ko": "용창사", "en": "Dragon Lancer", "role": "근접 딜러",
        "hair": (88, 76, 142, 255), "hair_s": (166, 136, 206, 255),
        "eye": (96, 118, 212, 255),
        "body": (48, 54, 96, 255), "body_s": (238, 234, 228, 255), "trim": GOLD, "cape": (42, 46, 82, 255),
        "headgear": "dragon_horns", "weapon": "dragon_spear", "hair_style": "long",
    },
    {
        "num": "09", "slug": "09_forest_archer", "ko": "숲의 궁수", "en": "Forest Archer", "role": "원거리",
        "hair": (236, 190, 104, 255), "hair_s": (184, 134, 62, 255),
        "eye": (66, 152, 84, 255),
        "body": (62, 118, 68, 255), "body_s": (42, 82, 48, 255), "trim": (164, 114, 68, 255), "cape": (54, 102, 58, 255),
        "headgear": "ranger_hat", "weapon": "bow", "hair_style": "long",
    },
    {
        "num": "10", "slug": "10_machinist", "ko": "기공사", "en": "Machinist", "role": "원거리",
        "hair": (228, 226, 234, 255), "hair_s": (170, 168, 184, 255),
        "eye": (146, 100, 212, 255),
        "body": (162, 48, 62, 255), "body_s": (52, 56, 86, 255), "trim": GOLD, "cape": (132, 38, 52, 255),
        "headgear": "goggles_red", "weapon": "twin_pistols", "hair_style": "short",
    },
    {
        "num": "11", "slug": "11_nebula_mage", "ko": "성운술사", "en": "Nebula Mage", "role": "캐스터",
        "hair": (86, 74, 146, 255), "hair_s": (174, 144, 212, 255),
        "eye": (112, 118, 216, 255),
        "body": (44, 52, 92, 255), "body_s": (28, 34, 66, 255), "trim": GOLD, "cape": (218, 210, 238, 255),
        "headgear": "star_cap", "weapon": "armillary", "hair_style": "long",
    },
    {
        "num": "12", "slug": "12_causality_mage", "ko": "인과술사", "en": "Causality Mage", "role": "캐스터",
        "hair": (224, 218, 238, 255), "hair_s": (172, 162, 198, 255),
        "eye": (142, 108, 218, 255),
        "body": (244, 238, 228, 255), "body_s": (48, 54, 96, 255), "trim": GOLD, "cape": (182, 162, 222, 255),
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
    h, w, _ = buf.shape
    fg = buf[:, :, 3] > 0
    out = buf.copy()
    nbr = np.zeros_like(fg)
    nbr[1:, :] |= fg[:-1, :]
    nbr[:-1, :] |= fg[1:, :]
    nbr[:, 1:] |= fg[:, :-1]
    nbr[:, :-1] |= fg[:, 1:]
    border = nbr & (~fg)
    out[border] = OUTLINE
    return out


def draw_character_base(meta: dict, dk: str, head_dy: int = 0, body_dy: int = 0, weap_dy: int = 0) -> Image.Image:
    """Hand-craft a crisp 24x24 Sephiria-style micro-sprite with 1px outline and iconic silhouette."""
    buf = np.zeros((NATIVE, NATIVE, 4), dtype=np.uint8)
    hair = meta["hair"]
    hair_s = meta["hair_s"]
    eye = meta["eye"]
    body = meta["body"]
    body_s = meta["body_s"]
    trim = meta["trim"]
    cape = meta["cape"]
    hg = meta["headgear"]
    wp = meta["weapon"]
    hs = meta["hair_style"]

    # Base vertical coordinates (feet bottom = 20 inside fill -> outline at y=21 = FOOT_Y!)
    hy = 7 + head_dy    # head top fill (y=7..13, 7px tall)
    by = 14 + body_dy   # torso fill (y=14..18, 5px tall)
    fy = 19             # feet fill (y=19..20 -> outline bottom = 21!)

    # ------------------------------------------------------------------
    # 1. BACK LAYER (giant halo, sheer veil, back hair, back cape)
    # ------------------------------------------------------------------
    if hg == "halo_bun":
        # Tiny iconic diagonal golden halo arc behind head!
        if dk == "south":
            for hx, hy0 in [(6, hy - 2), (7, hy - 3), (8, hy - 3), (9, hy - 3), (10, hy - 3), (15, hy - 2), (16, hy - 1), (17, hy), (17, hy + 1), (6, hy - 1), (5, hy)]:
                put(buf, hx, hy0, GOLD)
            put(buf, 8, hy - 3, (172, 126, 232, 255))
        elif dk == "north":
            for hx, hy0 in [(6, hy), (6, hy - 1), (7, hy - 2), (13, hy - 3), (14, hy - 3), (15, hy - 3), (16, hy - 3), (17, hy - 2), (17, hy - 1)]:
                put(buf, hx, hy0, GOLD)
            put(buf, 15, hy - 3, (172, 126, 232, 255))
        elif dk == "east":
            for hx, hy0 in [(5, hy - 1), (6, hy - 2), (7, hy - 2), (8, hy - 1), (5, hy), (6, hy + 1), (7, hy + 2)]:
                put(buf, hx, hy0, GOLD)
        else:
            for hx, hy0 in [(18, hy - 1), (17, hy - 2), (16, hy - 2), (15, hy - 1), (18, hy), (17, hy + 1), (16, hy + 2)]:
                put(buf, hx, hy0, GOLD)

    if hg == "star_cap":
        # Soft sheer lavender veil behind head/shoulders
        if dk in ("south", "north"):
            rect(buf, 6, hy + 1, 18, hy + 7, cape)
        elif dk == "east":
            rect(buf, 5, hy + 1, 10, hy + 7, cape)
            put(buf, 4, hy + 3, cape)
            put(buf, 4, hy + 4, cape)
        else:
            rect(buf, 14, hy + 1, 19, hy + 7, cape)
            put(buf, 19, hy + 3, cape)
            put(buf, 19, hy + 4, cape)

    # Flowing cape / long back hair behind torso
    if dk in ("east", "west"):
        sign = 1 if dk == "east" else -1
        # Back hair / cape flaring behind
        if hs == "long":
            bx0 = 7 if dk == "east" else 14
            rect(buf, bx0, hy + 3, bx0 + 3, by + 4, hair_s)
            put(buf, bx0 + (0 if dk == "east" else 2), by + 3, hair)
        if meta["slug"] in ("01_guardian", "02_lance_knight", "03_hammer_knight", "07_dual_blade", "09_forest_archer"):
            cx0 = 7 if dk == "east" else 15
            rect(buf, cx0, by + 1, cx0 + 2, by + 5, cape)
            put(buf, cx0 + (0 if dk == "east" else 1), by + 4, trim)

    # ------------------------------------------------------------------
    # 2. FEET (Planted solidly at y=19..20 -> outline at y=21!)
    # ------------------------------------------------------------------
    if dk in ("south", "north"):
        # Left foot (x=9..10) & Right foot (x=13..14)
        rect(buf, 9, fy, 11, fy + 2, BOOT_W)
        rect(buf, 13, fy, 15, fy + 2, BOOT_W)
        put(buf, 9, fy, BOOT_D)
        put(buf, 14, fy, BOOT_D)
    else:
        # Compact side boot centered
        fx = 11 if dk == "east" else 10
        rect(buf, fx, fy, fx + 3, fy + 2, BOOT_W)
        put(buf, fx + (0 if dk == "east" else 2), fy, BOOT_D)

    # ------------------------------------------------------------------
    # 3. COMPACT SEPHIRIA BODY / ARMOR / DRESS (y=by..by+5)
    # ------------------------------------------------------------------
    if dk in ("south", "north"):
        # Main tunic/dress block (x=8..16, 8px wide x 5px tall)
        rect(buf, 8, by, 16, by + 5, body)
        # Soft side shading
        rect(buf, 8, by + 1, 9, by + 5, body_s)
        rect(buf, 15, by + 1, 16, by + 5, body_s)
        # Skirt hem trim
        rect(buf, 8, by + 4, 16, by + 5, trim)
        # Chest emblem / apron / coat front
        if dk == "south":
            rect(buf, 11, by + 1, 13, by + 4, trim)
            put(buf, 11, by, WHITE)
            put(buf, 12, by, WHITE)
            if meta["slug"] in ("01_guardian", "02_lance_knight", "03_hammer_knight", "08_dragon_lancer"):
                # Crisp neck collar shadow + white armored chest + navy tabard
                rect(buf, 9, by, 15, by + 2, WHITE)
                rect(buf, 10, by, 14, by + 1, body_s)
                rect(buf, 11, by + 2, 13, by + 4, body)
                put(buf, 11, by + 2, GOLD)
                put(buf, 12, by + 2, GOLD)
            elif meta["slug"] in ("04_chronomancer", "12_causality_mage"):
                # White coat with crisp dark collar + navy center ribbon & gold trim
                rect(buf, 9, by, 15, by + 4, body)
                rect(buf, 10, by, 14, by + 1, body_s)
                rect(buf, 11, by + 1, 13, by + 4, body_s)
                put(buf, 10, by + 3, GOLD)
                put(buf, 13, by + 3, GOLD)
            elif meta["slug"] == "05_bard":
                # Coral-rose pinafore bodice + olive ribbon collar + cream skirt
                rect(buf, 10, by, 14, by + 1, trim)
                rect(buf, 10, by + 1, 14, by + 4, body_s)
                put(buf, 11, by + 1, GOLD)
                put(buf, 12, by + 1, GOLD)
            elif meta["slug"] == "06_alchemist":
                # Dark olive collar tie + cream apron front with leaf dot
                rect(buf, 10, by, 14, by + 1, body_s)
                rect(buf, 10, by + 2, 14, by + 5, trim)
                put(buf, 11, by + 3, body)
                put(buf, 12, by + 3, body)
            elif meta["slug"] == "11_nebula_mage":
                # Starry gold crescent & stars on dark navy dress
                put(buf, 11, by + 3, GOLD)
                put(buf, 12, by + 3, GOLD)
                put(buf, 9, by + 2, GOLD)
                put(buf, 14, by + 2, GOLD)
        else:
            # Back view cape/bow accent
            rect(buf, 9, by, 15, by + 3, cape)
            rect(buf, 10, by + 2, 14, by + 3, trim)
            if meta["slug"] in ("04_chronomancer", "05_bard"):
                rect(buf, 11, by + 1, 13, by + 3, body_s)
    else:
        # Side view compact bell-body (x=9..15, 6px wide x 5px tall)
        rect(buf, 9, by, 15, by + 5, body)
        rect(buf, 9, by + 4, 15, by + 5, trim)
        if meta["slug"] in ("01_guardian", "02_lance_knight", "03_hammer_knight", "08_dragon_lancer"):
            rect(buf, 10, by, 14, by + 2, WHITE)
            rect(buf, 10, by, 14, by + 1, body_s)
            put(buf, 11 if dk == "east" else 12, by + 1, GOLD)
        elif meta["slug"] in ("04_chronomancer", "12_causality_mage"):
            rect(buf, 10, by, 14, by + 1, body_s)
            rect(buf, 10, by + 2, 13, by + 4, body_s)
            put(buf, 11, by + 3, GOLD)
        elif meta["slug"] == "05_bard":
            rect(buf, 10, by, 14, by + 1, trim)
            rect(buf, 10, by + 1, 14, by + 4, body_s)
        elif meta["slug"] == "06_alchemist":
            rect(buf, 10, by, 14, by + 1, body_s)
            rect(buf, 11 if dk == "east" else 10, by + 2, 14 if dk == "east" else 13, by + 5, trim)
        elif meta["slug"] == "11_nebula_mage":
            put(buf, 11, by + 2, GOLD)
            put(buf, 13, by + 3, GOLD)

    # ------------------------------------------------------------------
    # 4. BIG ADORABLE SEPHIRIA HEAD & SYMMETRICAL DOT EYES (y=hy..hy+6)
    # ------------------------------------------------------------------
    if dk == "south":
        # Hair outer dome (x=7..17, 10px wide x 7px tall)
        rect(buf, 8, hy, 16, hy + 2, hair)
        rect(buf, 7, hy + 1, 17, hy + 7, hair)
        # Side hair shade & long waves if long hair
        rect(buf, 7, hy + 4, 8, hy + 7, hair_s)
        rect(buf, 16, hy + 4, 17, hy + 7, hair_s)
        if hs == "long":
            rect(buf, 7, hy + 7, 9, by + 3, hair_s)
            rect(buf, 15, hy + 7, 17, by + 3, hair_s)
            put(buf, 7, by + 2, hair)
            put(buf, 16, by + 2, hair)

        # Clean Sephiria cream-peach face (x=9..15, y=hy+3..hy+7 -> 6px wide x 4px tall!)
        rect(buf, 9, hy + 3, 15, hy + 7, SKIN)
        # Bangs fringe peeking softly at top of forehead
        put(buf, 9, hy + 3, hair)
        put(buf, 11, hy + 3, hair_s)
        put(buf, 12, hy + 3, hair)
        put(buf, 14, hy + 3, hair)
        # Subtle chin shade
        put(buf, 9, hy + 6, BLUSH)
        put(buf, 14, hy + 6, BLUSH)

        # 100% SYMMETRICAL SEPHIRIA 1x2 DOT-EYES (x=10 and x=13 -> 2px clean skin gap!)
        put(buf, 10, hy + 4, OUTLINE)
        put(buf, 10, hy + 5, eye)
        put(buf, 13, hy + 4, OUTLINE)
        put(buf, 13, hy + 5, eye)

    elif dk == "north":
        # Full lush back hair dome (x=7..17)
        rect(buf, 8, hy, 16, hy + 2, hair)
        rect(buf, 7, hy + 1, 17, hy + 7, hair)
        rect(buf, 8, hy + 5, 16, hy + 7, hair_s)
        if hs == "long":
            rect(buf, 8, hy + 7, 16, by + 3, hair)
            rect(buf, 9, by + 1, 15, by + 3, hair_s)
            put(buf, 10, by + 2, hair)
            put(buf, 13, by + 2, hair)

    elif dk == "east":
        # Facing RIGHT: hair dome x=8..16, face x=12..16
        rect(buf, 9, hy, 15, hy + 2, hair)
        rect(buf, 8, hy + 1, 16, hy + 7, hair)
        rect(buf, 8, hy + 4, 10, hy + 7, hair_s)
        # Clean side face (x=12..16, y=hy+3..hy+7)
        rect(buf, 12, hy + 3, 16, hy + 7, SKIN)
        put(buf, 12, hy + 3, hair)
        put(buf, 13, hy + 3, hair)
        put(buf, 15, hy + 3, hair_s)
        # Cute side blush & crisp 1x2 Sephiria eye at x=14
        put(buf, 13, hy + 6, BLUSH)
        put(buf, 14, hy + 4, OUTLINE)
        put(buf, 14, hy + 5, eye)

    elif dk == "west":
        # Facing LEFT: exact mirror of EAST! Hair dome x=8..16, face x=8..12
        rect(buf, 9, hy, 15, hy + 2, hair)
        rect(buf, 8, hy + 1, 16, hy + 7, hair)
        rect(buf, 14, hy + 4, 16, hy + 7, hair_s)
        rect(buf, 8, hy + 3, 12, hy + 7, SKIN)
        put(buf, 11, hy + 3, hair)
        put(buf, 10, hy + 3, hair)
        put(buf, 8, hy + 3, hair_s)
        put(buf, 10, hy + 6, BLUSH)
        put(buf, 9, hy + 4, OUTLINE)
        put(buf, 9, hy + 5, eye)

    # ------------------------------------------------------------------
    # 5. ICONIC HEADGEAR (Hats, Beret, Horns, Goggles, Crown, Bow)
    # ------------------------------------------------------------------
    if hg == "bow_navy":
        bx = 15 if dk == "south" else (8 if dk == "north" else (9 if dk == "east" else 14))
        put(buf, bx, hy + 1, (38, 52, 98, 255))
        put(buf, bx + (1 if dk in ("south", "west") else -1), hy + 2, (38, 52, 98, 255))
        put(buf, bx, hy + 2, GOLD)
    elif hg == "beret":
        rect(buf, 8, hy - 2, 16, hy + 1, WHITE)
        rect(buf, 8, hy, 16, hy + 1, (40, 52, 96, 255))
        put(buf, 11, hy - 1, GOLD)
        put(buf, 12, hy - 1, GOLD)
    elif hg == "clock_pin":
        px = 15 if dk in ("south", "west") else (8 if dk == "north" else 9)
        put(buf, px, hy + 1, GOLD)
        put(buf, px, hy + 2, GOLD_S)
    elif hg == "flower":
        px = 8 if dk in ("south", "east") else 15
        put(buf, px, hy + 1, WHITE)
        put(buf, px, hy + 2, (122, 152, 96, 255))
        put(buf, px + (1 if px == 8 else -1), hy + 1, (242, 146, 138, 255))
    elif hg == "goggles_gold":
        if dk in ("south", "north"):
            rect(buf, 8, hy, 16, hy + 1, WOOD)
            put(buf, 9, hy, GOLD); put(buf, 10, hy, WHITE)
            put(buf, 13, hy, WHITE); put(buf, 14, hy, GOLD)
        elif dk == "east":
            rect(buf, 10, hy, 16, hy + 1, WOOD)
            put(buf, 13, hy, GOLD); put(buf, 14, hy, WHITE)
        else:
            rect(buf, 8, hy, 14, hy + 1, WOOD)
            put(buf, 10, hy, GOLD); put(buf, 9, hy, WHITE)
    elif hg == "ribbon_violet":
        put(buf, 8, hy, (176, 134, 224, 255)); put(buf, 8, hy - 1, GOLD)
        put(buf, 15, hy, (176, 134, 224, 255)); put(buf, 15, hy - 1, GOLD)
    elif hg == "dragon_horns":
        if dk in ("south", "north"):
            put(buf, 8, hy - 1, (54, 48, 64, 255)); put(buf, 7, hy - 2, (54, 48, 64, 255))
            put(buf, 15, hy - 1, (54, 48, 64, 255)); put(buf, 16, hy - 2, (54, 48, 64, 255))
            put(buf, 7, hy + 1, GOLD); put(buf, 16, hy + 1, GOLD)
        elif dk == "east":
            put(buf, 11, hy - 1, (54, 48, 64, 255)); put(buf, 10, hy - 2, (54, 48, 64, 255))
            put(buf, 13, hy - 1, (54, 48, 64, 255))
            put(buf, 9, hy + 1, GOLD); put(buf, 9, hy + 2, GOLD)
        else:
            put(buf, 12, hy - 1, (54, 48, 64, 255)); put(buf, 13, hy - 2, (54, 48, 64, 255))
            put(buf, 10, hy - 1, (54, 48, 64, 255))
            put(buf, 14, hy + 1, GOLD); put(buf, 14, hy + 2, GOLD)
    elif hg == "ranger_hat":
        rect(buf, 7, hy, 17, hy + 1, (56, 112, 62, 255))
        rect(buf, 9, hy - 2, 15, hy, (66, 128, 72, 255))
        rect(buf, 9, hy - 1, 15, hy, WOOD)
        put(buf, 14 if dk != "north" else 9, hy - 2, GOLD)
    elif hg == "goggles_red":
        if dk in ("south", "north"):
            rect(buf, 8, hy, 16, hy + 1, (162, 46, 62, 255))
            put(buf, 9, hy, GOLD); put(buf, 10, hy, (132, 204, 224, 255))
            put(buf, 13, hy, (132, 204, 224, 255)); put(buf, 14, hy, GOLD)
        elif dk == "east":
            rect(buf, 10, hy, 16, hy + 1, (162, 46, 62, 255))
            put(buf, 13, hy, GOLD); put(buf, 14, hy, (132, 204, 224, 255))
        else:
            rect(buf, 8, hy, 14, hy + 1, (162, 46, 62, 255))
            put(buf, 10, hy, GOLD); put(buf, 9, hy, (132, 204, 224, 255))
    elif hg == "star_cap":
        rect(buf, 8, hy - 1, 16, hy + 2, (42, 50, 92, 255))
        put(buf, 11, hy - 1, GOLD); put(buf, 12, hy - 1, GOLD)
        put(buf, 9, hy, GOLD); put(buf, 14, hy, GOLD)
    elif hg == "halo_bun":
        # Thin dark hairband + cute side bun
        rect(buf, 9, hy + 1, 15, hy + 2, (48, 52, 92, 255))
        bx = 15 if dk in ("south", "west") else 8
        rect(buf, bx - 1, hy - 1, bx + 1, hy + 1, hair)
        put(buf, bx, hy + 1, GOLD)

    # ------------------------------------------------------------------
    # 6. SIGNATURE MINIATURE WEAPON / PROP (Held cleanly on side!)
    # ------------------------------------------------------------------
    wy = by + weap_dy
    if wp == "sword_shield":
        if dk == "south":
            # Sword viewer's LEFT, shield viewer's RIGHT
            for k in range(5):
                put(buf, 6 - (k // 2), wy + 1 + k, IRON if k < 4 else WHITE)
            put(buf, 6, wy + 1, GOLD)
            rect(buf, 16, wy + 1, 19, wy + 5, (42, 56, 104, 255))
            put(buf, 17, wy + 2, GOLD); put(buf, 17, wy + 3, GOLD)
        elif dk == "north":
            rect(buf, 5, wy + 1, 8, wy + 5, (42, 56, 104, 255))
            put(buf, 6, wy + 2, GOLD)
            for k in range(5):
                put(buf, 17 + (k // 2), wy + 1 + k, IRON)
            put(buf, 17, wy + 1, GOLD)
        elif dk == "east":
            # Sword pointing forward-right!
            rect(buf, 15, wy + 2, 20, wy + 3, IRON)
            put(buf, 19, wy + 2, WHITE); put(buf, 15, wy + 1, GOLD); put(buf, 15, wy + 3, GOLD)
        else:
            # Shield facing left + sword tip peeking!
            rect(buf, 6, wy + 1, 9, wy + 5, (42, 56, 104, 255))
            put(buf, 7, wy + 2, GOLD); put(buf, 7, wy + 3, GOLD)
            rect(buf, 4, wy + 3, 6, wy + 4, IRON)

    elif wp == "lance_shield":
        if dk == "south":
            # Tall white-gold conical lance LEFT, shield RIGHT
            for yk in range(hy - 2, fy + 1):
                put(buf, 5, yk, (46, 54, 86, 255))
            rect(buf, 4, hy, 7, hy + 5, WHITE)
            put(buf, 5, hy - 2, WHITE); put(buf, 5, hy - 1, WHITE)
            rect(buf, 4, hy + 4, 7, hy + 5, GOLD)
            rect(buf, 16, wy + 1, 19, wy + 5, (44, 62, 112, 255))
            put(buf, 17, wy + 2, GOLD)
        elif dk == "north":
            rect(buf, 5, wy + 1, 8, wy + 5, (44, 62, 112, 255))
            put(buf, 6, wy + 2, GOLD)
            for yk in range(hy - 2, fy + 1):
                put(buf, 18, yk, (46, 54, 86, 255))
            rect(buf, 17, hy, 20, hy + 5, WHITE)
            put(buf, 18, hy - 2, WHITE); put(buf, 18, hy - 1, WHITE)
            rect(buf, 17, hy + 4, 20, hy + 5, GOLD)
        elif dk == "east":
            for yk in range(hy - 2, fy + 1):
                put(buf, 17, yk, (46, 54, 86, 255))
            rect(buf, 16, hy, 19, hy + 5, WHITE)
            put(buf, 17, hy - 2, WHITE); put(buf, 17, hy - 1, WHITE)
            rect(buf, 16, hy + 4, 19, hy + 5, GOLD)
        else:
            for yk in range(hy - 2, fy + 1):
                put(buf, 6, yk, (46, 54, 86, 255))
            rect(buf, 5, hy, 8, hy + 5, WHITE)
            put(buf, 6, hy - 2, WHITE); put(buf, 6, hy - 1, WHITE)
            rect(buf, 5, hy + 4, 8, hy + 5, GOLD)
            rect(buf, 8, wy + 1, 11, wy + 5, (44, 62, 112, 255))
            put(buf, 9, wy + 2, GOLD)

    elif wp == "warhammer":
        # Heavy white-navy-gold cross hammer resting solidly on ground!
        hx = 5 if dk in ("south", "west") else 18
        for yk in range(wy - 2, fy - 2):
            put(buf, hx, yk, (42, 52, 86, 255))
        put(buf, hx, wy - 2, GOLD)
        rect(buf, hx - 2, fy - 2, hx + 3, fy + 2, WHITE)
        rect(buf, hx - 2, fy - 2, hx - 1, fy + 2, GOLD)
        rect(buf, hx + 2, fy - 2, hx + 3, fy + 2, GOLD)
        put(buf, hx, fy, GOLD)

    elif wp == "watch_dial":
        CYAN = (84, 214, 246, 255)
        if dk == "south":
            # Gold watch LEFT, glowing cyan clock orb RIGHT
            rect(buf, 5, wy + 1, 7, wy + 3, GOLD); put(buf, 6, wy + 2, WHITE)
            rect(buf, 17, wy, 20, wy + 3, GOLD); put(buf, 18, wy + 1, CYAN)
        elif dk == "north":
            rect(buf, 4, wy, 7, wy + 3, GOLD); put(buf, 5, wy + 1, CYAN)
            rect(buf, 17, wy + 1, 19, wy + 3, GOLD); put(buf, 18, wy + 2, WHITE)
        elif dk == "east":
            rect(buf, 16, wy, 19, wy + 3, GOLD); put(buf, 17, wy + 1, WHITE)
        else:
            rect(buf, 5, wy, 8, wy + 3, GOLD); put(buf, 6, wy + 1, CYAN)

    elif wp == "harp":
        hx = 16 if dk in ("south", "east") else 5
        rect(buf, hx, wy - 1, hx + 3, wy + 4, GOLD)
        # Open harp curve + crisp strings
        put(buf, hx + 1, wy, WHITE); put(buf, hx + 1, wy + 1, WHITE); put(buf, hx + 1, wy + 2, WHITE)
        put(buf, hx + (2 if dk in ("south", "east") else 0), wy - 1, (244, 152, 146, 255))
        put(buf, hx + (2 if dk in ("south", "east") else 0), wy + 1, (0, 0, 0, 0))

    elif wp == "flask":
        fx0 = 16 if dk in ("south", "east") else 5
        rect(buf, fx0, wy + 1, fx0 + 3, wy + 4, (248, 212, 108, 255))
        put(buf, fx0 + 1, wy, WHITE); put(buf, fx0 + 1, wy + 1, WHITE)

    elif wp == "dual_blades":
        if dk in ("south", "north"):
            for k in range(4):
                put(buf, 6 - (k // 2), wy + 2 + k, IRON)
                put(buf, 17 + (k // 2), wy + 2 + k, IRON)
            put(buf, 6, wy + 2, (176, 134, 224, 255))
            put(buf, 17, wy + 2, (176, 134, 224, 255))
        elif dk == "east":
            rect(buf, 15, wy + 2, 20, wy + 3, IRON); put(buf, 19, wy + 2, WHITE)
            rect(buf, 6, wy + 3, 9, wy + 4, IRON_S)
        else:
            rect(buf, 4, wy + 2, 9, wy + 3, IRON); put(buf, 4, wy + 2, WHITE)
            rect(buf, 15, wy + 3, 18, wy + 4, IRON_S)

    elif wp == "dragon_spear":
        sx = 5 if dk in ("south", "west") else 18
        top_y = max(2, hy - 2)
        for yk in range(top_y, fy + 1):
            put(buf, sx, yk, (44, 48, 76, 255))
        put(buf, sx, top_y, WHITE); put(buf, sx, top_y + 1, WHITE); put(buf, sx, top_y + 2, WHITE)
        put(buf, sx - 1, top_y + 3, GOLD); put(buf, sx + 1, top_y + 3, GOLD); put(buf, sx, top_y + 3, (98, 168, 232, 255))
        put(buf, sx, fy, WHITE)

    elif wp == "bow":
        bx0 = 5 if dk in ("south", "west") else 17
        for dyk in range(-1, 5):
            put(buf, bx0 + (0 if 0 <= dyk <= 3 else (1 if bx0 < 12 else -1)), wy + dyk, WOOD)
        for dyk in range(0, 4):
            put(buf, bx0 + (1 if bx0 < 12 else -1), wy + dyk, WHITE_S)

    elif wp == "twin_pistols":
        if dk in ("south", "north"):
            rect(buf, 5, wy + 1, 8, wy + 3, GOLD_S); put(buf, 5, wy + 1, IRON)
            rect(buf, 16, wy + 1, 19, wy + 3, GOLD_S); put(buf, 18, wy + 1, IRON)
        elif dk == "east":
            rect(buf, 15, wy + 1, 19, wy + 3, IRON); put(buf, 15, wy + 2, GOLD)
        else:
            rect(buf, 5, wy + 1, 9, wy + 3, IRON); put(buf, 8, wy + 2, GOLD)

    elif wp == "armillary":
        ox = 17 if dk in ("south", "east") else 5
        rect(buf, ox, wy, ox + 3, wy + 3, GOLD)
        put(buf, ox + 1, wy + 1, (96, 128, 238, 255))
        put(buf, ox + 1, wy - 2, GOLD)  # tiny floating star!

    elif wp == "time_rings":
        RING_V = (164, 126, 228, 255)
        if dk == "south":
            rect(buf, 5, wy - 1, 7, wy + 1, GOLD); put(buf, 5, wy, RING_V)
            rect(buf, 17, wy + 2, 19, wy + 4, GOLD); put(buf, 18, wy + 3, RING_V)
        elif dk == "north":
            rect(buf, 5, wy + 2, 7, wy + 4, GOLD); put(buf, 5, wy + 3, RING_V)
            rect(buf, 17, wy - 1, 19, wy + 1, GOLD); put(buf, 18, wy, RING_V)
        elif dk == "east":
            rect(buf, 16, wy, 19, wy + 3, GOLD); put(buf, 17, wy + 1, (0, 0, 0, 0)); put(buf, 18, wy + 1, RING_V)
        else:
            rect(buf, 5, wy, 8, wy + 3, GOLD); put(buf, 6, wy + 1, (0, 0, 0, 0)); put(buf, 5, wy + 1, RING_V)

    outlined = apply_sephiria_outline(buf)
    return Image.fromarray(outlined, "RGBA")


def build_village_diorama_gif(all_frames: dict[str, dict[str, list[Image.Image]]]):
    """Build a cozy Sephiria-palette mossy grass & dirt village diorama animated GIF featuring all 12 characters!"""
    # Native 180x96 low-res pixel scene scaled 4x -> 720x384 crisp nearest-neighbor!
    sw, sh = 180, 96
    bg = np.zeros((sh, sw, 4), dtype=np.uint8)
    GRASS_D = (74, 108, 66, 255)
    GRASS_M = (94, 132, 78, 255)
    GRASS_L = (122, 160, 92, 255)
    DIRT_M  = (124, 90, 56, 255)
    DIRT_D  = (104, 74, 46, 255)
    DIRT_L  = (140, 104, 68, 255)
    STONE_L = (146, 152, 162, 255)
    STONE_D = (112, 118, 130, 255)
    STONE_O = (76, 82, 94, 255)

    # Fill mossy grass
    bg[:, :] = GRASS_D
    # Textured grass tufts
    rng = np.random.default_rng(42)
    for _ in range(180):
        gx, gy = int(rng.integers(0, sw)), int(rng.integers(0, sh))
        bg[gy, gx] = GRASS_M
    # Cozy dirt courtyard path (y=24..74, rounded edges like Sephiria!)
    for y in range(24, 74):
        for x in range(10, 170):
            if (x < 18 or x > 162) and (y < 30 or y > 68):
                continue
            bg[y, x] = DIRT_M
    # Jagged grassy borders along top/bottom of dirt path
    for x in range(12, 168, 3):
        dy = int((x * 7) % 3)
        bg[23:25 + dy, x:x + 2] = GRASS_M
        bg[72 - dy:75, x:x + 2] = GRASS_M
    # Dirt pebbles
    for px0, py0 in [(34, 42), (62, 62), (96, 36), (126, 64), (146, 40), (78, 50)]:
        bg[py0:py0 + 2, px0:px0 + 3] = DIRT_D
        bg[py0, px0] = DIRT_L
    # Tiny Sephiria white-and-yellow wildflowers in grass corners!
    for fx, fy in [(8, 12), (16, 8), (22, 16), (156, 10), (166, 16), (14, 84), (26, 88), (154, 86), (168, 82)]:
        bg[fy, fx] = GOLD
        for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
            if 0 <= fx + dx < sw and 0 <= fy + dy < sh:
                bg[fy + dy, fx + dx] = WHITE
    # 4 circular stone pedestals along center line (Sephiria plaza nod!)
    for pcx in (34, 70, 106, 142):
        pcy = 49
        for yy in range(pcy - 6, pcy + 7):
            for xx in range(pcx - 7, pcx + 8):
                d2 = ((xx - pcx) / 7.2) ** 2 + ((yy - pcy) / 5.5) ** 2
                if d2 <= 1.0:
                    bg[yy, xx] = STONE_L if d2 < 0.72 else STONE_D
                    if d2 < 0.14:
                        bg[yy, xx] = STONE_O

    # Place all 12 Astella characters across the Sephiria plaza (mix of S, E, W facing!)
    placements = [
        ("01_guardian",       34, 49, "south"),
        ("02_lance_knight",   70, 49, "east"),
        ("03_hammer_knight", 106, 49, "west"),
        ("04_chronomancer",  142, 49, "south"),
        ("05_bard",           22, 31, "east"),
        ("06_alchemist",      54, 31, "south"),
        ("07_dual_blade",     88, 31, "west"),
        ("08_dragon_lancer", 124, 31, "south"),
        ("09_forest_archer", 156, 31, "west"),
        ("10_machinist",      36, 69, "east"),
        ("11_nebula_mage",    90, 69, "south"),
        ("12_causality_mage",144, 69, "west"),
    ]
    placements.sort(key=lambda t: t[2])  # y-sort

    gif_frames = []
    for fi in range(4):
        frame = Image.fromarray(bg.copy(), "RGBA")
        draw = ImageDraw.Draw(frame)
        for idx, (slug, cx, cy, dk) in enumerate(placements):
            # Subtle phase offset so the village feels alive!
            pfi = (fi + (idx % 2)) % 4
            sp = all_frames[slug][dk][pfi]
            # Cozy soft warm-brown/slate Sephiria ground shadow under feet (never harsh black!)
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
    print("Saved Sephiria diorama GIF:", out_gif)
    # Also save frame 0 as static PNG for instant visual inspection
    static_png = OUT_ROOT / "Preview-Sephiria12-Village-Diorama.png"
    gif_frames[0].convert("RGB").save(static_png)
    return out_gif


def build_master_sheet(all_base: dict[str, dict[str, Image.Image]], infos: list[dict]):
    """Build 4x (96px) showcase sheet of all 12 Sephiria tiny characters x 4 directions."""
    f_title = load_font(22, bold=True)
    f_sub = load_font(13, bold=False)
    f_name = load_font(15, bold=True)
    f_dir = load_font(11, bold=False)

    cols, rows = 2, 6
    cw, ch = 520, 128
    W = 32 + cols * cw + 20
    H = 74 + rows * (ch + 10) + 16
    img = Image.new("RGBA", (W, H), (22, 28, 26, 255))
    draw = ImageDraw.Draw(img)
    draw.text((20, 14), "ASTELLA · 세피리아(Sephiria) 스타일 초미니 도트 12캐릭터 (24×24 네이티브 · 4배 표시)", fill=(242, 212, 130, 255), font=f_title)
    draw.text((20, 44), "1px 진자주 외곽선(#1f1928) · 대칭 1×2 점눈 · 11~13×14~16px 미니 체형 · 4방향(S/E/N/W) + 4F 아이들 바운스", fill=(164, 198, 162, 255), font=f_sub)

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

        for ci, (dk, _dl) in enumerate(DIRS):
            sx = x0 + 122 + ci * 98
            sy = y0 + 14
            draw.rounded_rectangle([sx, sy, sx + 94, sy + 102], radius=7, fill=(92, 72, 48, 255), outline=(124, 98, 66, 255))
            draw.ellipse([sx + 27, sy + 78, sx + 67, sy + 88], fill=(32, 24, 24, 115))
            sp = all_base[info["slug"]][dk].resize((96, 96), Image.Resampling.NEAREST)
            img.alpha_composite(sp, (sx - 1, sy + 2))
            draw.text((sx + 5, sy + 3), dk.upper(), fill=(236, 222, 196, 255), font=f_dir)

    out_p = OUT_ROOT / "Preview-Sephiria12-All4Dir-Sheet.png"
    img.convert("RGB").save(out_p)
    print("Saved Sephiria 4-dir master sheet:", out_p)


def png_b64(im: Image.Image) -> str:
    buf = io.BytesIO()
    im.save(buf, format="PNG")
    return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode("ascii")


def build_html_viewer(all_frames: dict[str, dict[str, list[Image.Image]]], infos: list[dict]):
    """Build self-contained iPad-safe (width=920) Sephiria tiny pixel roster & live diorama viewer."""
    payload = []
    for info in infos:
        slug = info["slug"]
        fmap = {}
        for dk, _ in DIRS:
            fmap[dk] = [png_b64(im) for im in all_frames[slug][dk]]
        payload.append({
            "num": info["num"], "slug": slug, "ko": info["ko"], "en": info["en"],
            "role": info["role"], "colors": info["sharedColors"], "frames": fmap,
        })

    data_json = json.dumps(payload, ensure_ascii=False)
    html = f"""<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=920" />
<title>Astella · 세피리아(Sephiria) 초미니 도트 12캐릭터</title>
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
  .stage-box {{
    background: #222d26; border: 1px solid #48644b; border-radius: 12px;
    padding: 10px; margin-bottom: 16px; text-align: center;
  }}
  .stage-title {{ font-size: 13px; color: #cde2c6; margin-bottom: 8px; text-align: left; }}
  canvas {{ image-rendering: pixelated; image-rendering: crisp-edges; border-radius: 8px; }}
  .grid {{
    display: grid; grid-template-columns: repeat(3, 1fr); gap: 10px;
  }}
  .card {{
    background: #202a24; border: 1px solid #3f5842; border-radius: 10px; padding: 10px;
  }}
  .card-hd {{ display: flex; align-items: center; gap: 7px; margin-bottom: 8px; }}
  .badge {{
    background: #e8be5a; color: #1d1724; font-weight: 800; font-size: 12px;
    padding: 2px 6px; border-radius: 5px;
  }}
  .cname {{ font-size: 15px; font-weight: 700; }}
  .cmeta {{ font-size: 11px; color: #9db89a; margin-left: auto; }}
  .dirs {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 4px; }}
  .cell {{
    background: #6f5235; border: 1px solid #8a6946; border-radius: 6px;
    padding: 6px 2px 4px; text-align: center;
  }}
  .cell .lbl {{ font-size: 10px; color: #eadbc2; margin-top: 2px; }}
  .cell img {{
    image-rendering: pixelated; image-rendering: crisp-edges;
    display: block; margin: 0 auto;
  }}
</style>
</head>
<body>
  <h1>ASTELLA · 세피리아(Sephiria) 스타일 초미니 도트 12캐릭터</h1>
  <div class="sub">24×24 네이티브 · 1px 진자주 외곽선(#1f1928) · 대칭 1×2 점눈 · 4방향(S·E·N·W) + 4F(6fps) 아이들 바운스</div>

  <div class="bar">
    <button id="btnPlay" class="active">▶ 재생 중</button>
    <button class="zbtn" data-z="2">2× (48px)</button>
    <button class="zbtn active" data-z="3">3× (72px)</button>
    <button class="zbtn" data-z="4">4× (96px)</button>
    <button class="bgbtn active" data-bg="#6f5235">흙길</button>
    <button class="bgbtn" data-bg="#4a6c42">잔디</button>
    <button class="bgbtn" data-bg="#1d2536">다크</button>
  </div>

  <div class="stage-box">
    <div class="stage-title">세피리아 광장 라이브 디오라마 (12캐릭터 동시 바운스 · 4× 도트 배율)</div>
    <canvas id="diorama" width="720" height="384" style="width:720px;height:384px;"></canvas>
  </div>

  <div class="grid" id="rosterGrid"></div>

<script>
const ROSTER = {data_json};
const DIRS = ["south", "east", "north", "west"];
let playing = true;
let zoom = 3;
let cellBg = "#6f5235";
let frameIdx = 0;

// Preload images for diorama canvas
const imgCache = {{}};
for (const ch of ROSTER) {{
  imgCache[ch.slug] = {{}};
  for (const dk of DIRS) {{
    imgCache[ch.slug][dk] = ch.frames[dk].map(src => {{
      const im = new Image();
      im.src = src;
      return im;
    }});
  }}
}}

// Build roster cards
const grid = document.getElementById("rosterGrid");
const domImgs = [];
for (const ch of ROSTER) {{
  const card = document.createElement("div");
  card.className = "card";
  card.innerHTML = `<div class="card-hd"><span class="badge">${{ch.num}}</span><span class="cname">${{ch.ko}}</span><span class="cmeta">${{ch.role}} · ${{ch.colors}}색</span></div><div class="dirs"></div>`;
  const dirsEl = card.querySelector(".dirs");
  for (const dk of DIRS) {{
    const cell = document.createElement("div");
    cell.className = "cell";
    const im = document.createElement("img");
    im.width = 24 * zoom;
    im.height = 24 * zoom;
    im.src = ch.frames[dk][0];
    domImgs.push({{ el: im, frames: ch.frames[dk] }});
    const lbl = document.createElement("div");
    lbl.className = "lbl";
    lbl.textContent = dk.toUpperCase();
    cell.appendChild(im);
    cell.appendChild(lbl);
    dirsEl.appendChild(cell);
  }}
  grid.appendChild(card);
}}

// Diorama canvas renderer (180x96 scaled 4x -> 720x384)
const cv = document.getElementById("diorama");
const ctx = cv.getContext("2d");
ctx.imageSmoothingEnabled = false;

const PLACES = [
  ["05_bard",           22, 31, "east"],
  ["06_alchemist",      54, 31, "south"],
  ["07_dual_blade",     88, 31, "west"],
  ["08_dragon_lancer", 124, 31, "south"],
  ["09_forest_archer", 156, 31, "west"],
  ["01_guardian",       34, 49, "south"],
  ["02_lance_knight",   70, 49, "east"],
  ["03_hammer_knight", 106, 49, "west"],
  ["04_chronomancer",  142, 49, "south"],
  ["10_machinist",      36, 69, "east"],
  ["11_nebula_mage",    90, 69, "south"],
  ["12_causality_mage",144, 69, "west"],
];

function drawDiorama() {{
  const S = 4;
  ctx.fillStyle = "#4a6c42";
  ctx.fillRect(0, 0, 720, 384);
  ctx.fillStyle = "#7c5a38";
  ctx.fillRect(10 * S, 24 * S, 160 * S, 50 * S);
  // Grassy jagged border
  ctx.fillStyle = "#5e844e";
  for (let x = 12; x < 168; x += 3) {{
    const dy = (x * 7) % 3;
    ctx.fillRect(x * S, 23 * S, 2 * S, (2 + dy) * S);
    ctx.fillRect(x * S, (72 - dy) * S, 2 * S, (3 + dy) * S);
  }}
  // Wildflowers
  const flowers = [[8,12],[16,8],[22,16],[156,10],[166,16],[14,84],[26,88],[154,86],[168,82]];
  for (const [fx, fy] of flowers) {{
    ctx.fillStyle = "#f6f4f0";
    ctx.fillRect((fx-1)*S, fy*S, 3*S, S);
    ctx.fillRect(fx*S, (fy-1)*S, S, 3*S);
    ctx.fillStyle = "#f0c860";
    ctx.fillRect(fx*S, fy*S, S, S);
  }}
  // 4 Stone pedestals
  for (const pcx of [34, 70, 106, 142]) {{
    ctx.fillStyle = "#707682";
    ctx.beginPath(); ctx.ellipse(pcx*S, 49*S, 7*S, 5*S, 0, 0, Math.PI*2); ctx.fill();
    ctx.fillStyle = "#9298a2";
    ctx.beginPath(); ctx.ellipse(pcx*S, 49*S, 5.5*S, 3.8*S, 0, 0, Math.PI*2); ctx.fill();
    ctx.fillStyle = "#4c525e";
    ctx.fillRect((pcx-1)*S, 48*S, 2*S, 2*S);
  }}
  // Characters
  PLACES.forEach(([slug, cx, cy, dk], idx) => {{
    const fi = (frameIdx + (idx % 2)) % 4;
    ctx.fillStyle = "rgba(32, 24, 24, 0.42)";
    ctx.beginPath(); ctx.ellipse(cx*S, cy*S, 5*S, 1.8*S, 0, 0, Math.PI*2); ctx.fill();
    const im = imgCache[slug][dk][fi];
    if (im.complete) {{
      ctx.drawImage(im, (cx - 12)*S, (cy - 21)*S, 24*S, 24*S);
    }}
  }});
}}

function tick() {{
  if (playing) {{
    frameIdx = (frameIdx + 1) % 4;
    for (const item of domImgs) item.el.src = item.frames[frameIdx];
  }}
  drawDiorama();
}}
setInterval(tick, Math.round(1000 / 6));
setTimeout(drawDiorama, 60);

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
    all_frames: dict[str, dict[str, list[Image.Image]]] = {}
    infos = []

    # 4-frame snappy Sephiria bounce spec: (head_dy, body_dy, weap_dy)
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
        for d in (nat_dir, idle_dir, f_dir):
            d.mkdir(parents=True, exist_ok=True)

        base_map = {}
        frame_map = {}
        sheet4 = Image.new("RGBA", (NATIVE * 4, NATIVE), (0, 0, 0, 0))
        idle_sheet = Image.new("RGBA", (NATIVE * 4, NATIVE * 4), (0, 0, 0, 0))
        all_cols = set()

        for ri, (dk, _dl) in enumerate(DIRS):
            d_frames = []
            for fi, (hdy, bdy, wdy) in enumerate(BOUNCE_4F):
                im = draw_character_base(meta, dk, head_dy=hdy, body_dy=bdy, weap_dy=wdy)
                im.save(f_dir / f"{slug}_tiny_{dk}_f{fi:02d}.png", format="PNG")
                idle_sheet.alpha_composite(im, (fi * NATIVE, ri * NATIVE))
                d_frames.append(im)
                if fi == 0:
                    im.save(nat_dir / f"{slug}_{dk}.png", format="PNG")
                    sheet4.alpha_composite(im, (ri * NATIVE, 0))
                    arr = np.asarray(im)
                    fg = arr[:, :, 3] > 0
                    for c in np.unique(arr[fg][:, :3], axis=0):
                        all_cols.add(tuple(int(v) for v in c))
            base_map[dk] = d_frames[0]
            frame_map[dk] = d_frames

        sheet4.save(nat_dir / f"{slug}_4Dir_Sheet.png", format="PNG")
        idle_sheet.save(idle_dir / f"{slug}_Idle_4F_Sheet.png", format="PNG")

        # 4x per-character GIF
        gfs = []
        for fi in range(4):
            strip = Image.new("RGBA", (96 * 4, 108), (111, 82, 53, 255))
            dr = ImageDraw.Draw(strip)
            for ci, (dk, _) in enumerate(DIRS):
                dr.ellipse([ci * 96 + 28, 84, ci * 96 + 68, 94], fill=(32, 24, 24, 110))
                strip.alpha_composite(frame_map[dk][fi].resize((96, 96), Image.Resampling.NEAREST), (ci * 96, 4))
            gfs.append(strip.convert("P", palette=Image.Palette.ADAPTIVE, colors=64))
        gfs[0].save(idle_dir / f"{slug}_Idle_4x.gif", save_all=True, append_images=gfs[1:], duration=int(round(1000 / IDLE_FPS)), loop=0, optimize=True)

        info = {
            "num": meta["num"], "slug": slug, "ko": meta["ko"], "en": meta["en"],
            "role": meta["role"], "nativeSize": NATIVE, "footPivotY": FOOT_Y,
            "sharedColors": len(all_cols), "idleFps": IDLE_FPS, "idleFrames": 4,
        }
        (cdir / "manifest.json").write_text(json.dumps(info, ensure_ascii=False, indent=2), encoding="utf-8")
        infos.append(info)
        all_base[slug] = base_map
        all_frames[slug] = frame_map
        print(f"[{info['num']}] {info['ko']}: 24x24 | {info['sharedColors']} colors")

    (OUT_ROOT / "roster_manifest.json").write_text(json.dumps(infos, ensure_ascii=False, indent=2), encoding="utf-8")
    build_master_sheet(all_base, infos)
    build_village_diorama_gif(all_frames)
    build_html_viewer(all_frames, infos)
    print("ALL 12 SEPHIRIA TINY CHARACTERS BUILT SUCCESSFULLY!")


if __name__ == "__main__":
    main()
