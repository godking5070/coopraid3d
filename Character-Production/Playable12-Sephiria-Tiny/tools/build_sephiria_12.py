"""
Build all 12 Astella Playable Characters in Sephiria-style ultra-tiny micro-pixel art (24x24 native).
Canonical Sephiria 4 Diagonal 3/4 Directions:
  1. front_right (정면 오른쪽 · SE)
  2. front_left  (정면 왼쪽 · SW)
  3. back_left   (후면 왼쪽 · NW)
  4. back_right  (후면 오른쪽 · NE)
Features:
- Crisp 1px plum-charcoal outer silhouette outline (#1f1928)
- Adorable 11-13px wide x 14-16px tall 3/4 diagonal body, symmetrical shifted 1x2px Sephiria dot-eyes
- 4-frame (6.0fps) snappy Sephiria idle bounce
- Cozy Sephiria-palette mossy grass & dirt village diorama GIF + interactive HTML viewer (width=920 iPad-safe)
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

# Exact user-requested order: 정면오른쪽, 정면왼쪽, 후면왼쪽, 후면오른쪽
DIRS = [
    ("front_right", "정면 오른쪽", "FR (SE)"),
    ("front_left",  "정면 왼쪽",   "FL (SW)"),
    ("back_left",   "후면 왼쪽",   "BL (NW)"),
    ("back_right",  "후면 오른쪽", "BR (NE)"),
]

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
CYAN    = (84, 214, 246, 255)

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
    fg = buf[:, :, 3] > 0
    out = buf.copy()
    nbr = np.zeros_like(fg)
    nbr[1:, :] |= fg[:-1, :]
    nbr[:-1, :] |= fg[1:, :]
    nbr[:, 1:] |= fg[:, :-1]
    nbr[:, :-1] |= fg[:, 1:]
    out[nbr & (~fg)] = OUTLINE
    return out


def draw_facing_right_34(meta: dict, is_back: bool, head_dy: int = 0, body_dy: int = 0, weap_dy: int = 0) -> np.ndarray:
    """
    Draw canonical 3/4 diagonal sprite facing RIGHT (`front_right` if not is_back, `back_right` if is_back).
    `front_left` and `back_left` are produced by crisp horizontal mirroring of this exact 3/4 rig,
    guaranteeing 100% left-right symmetry and authentic Sephiria diagonal charm!
    """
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

    hy = 7 + head_dy   # Head top fill (y=7..13, 7px tall)
    by = 14 + body_dy  # Compact torso fill (y=14..18, 5px tall)
    fy = 19            # Feet fill (y=19..20 -> outline bottom y=21!)

    # ------------------------------------------------------------------
    # 1. BACK LAYER (Halo, Veil, Trailing Back-Left Hair / Cape)
    # ------------------------------------------------------------------
    if hg == "halo_bun":
        # Iconic diagonal golden halo arc floating cleanly behind back-left & upper crown
        for hx, hy0 in [(5, hy), (5, hy - 1), (6, hy - 2), (7, hy - 3), (8, hy - 3), (9, hy - 3), (10, hy - 3), (15, hy - 2), (16, hy - 1), (6, hy + 1)]:
            put(buf, hx, hy0, GOLD)
        put(buf, 8, hy - 3, (172, 126, 232, 255))

    if hg == "star_cap":
        # Flowing sheer lavender veil trailing back-left in 3/4 angle!
        rect(buf, 5, hy + 1, 10, hy + 7, cape)
        put(buf, 4, hy + 3, cape)
        put(buf, 4, hy + 4, cape)
        put(buf, 16, hy + 2, cape)
        put(buf, 16, hy + 3, cape)

    # Trailing long hair / cape on back-left (x=6..9) to sell the 3/4 rightward turn!
    if hs == "long":
        rect(buf, 6, hy + 4, 9, by + 4, hair_s)
        put(buf, 6, by + 2, hair)
        put(buf, 7, by + 3, hair)
    if meta["slug"] in ("01_guardian", "02_lance_knight", "03_hammer_knight", "07_dual_blade", "09_forest_archer"):
        rect(buf, 6, by + 1, 9, by + 5, cape)
        put(buf, 6, by + 4, trim)
        put(buf, 7, by + 4, trim)

    # ------------------------------------------------------------------
    # 2. FEET (Stepped slightly right for natural 3/4 diagonal stance!)
    # ------------------------------------------------------------------
    # Back-left foot (x=9..10) & front-right foot (x=13..14)
    rect(buf, 9, fy, 11, fy + 2, BOOT_W)
    rect(buf, 13, fy, 15, fy + 2, BOOT_W)
    put(buf, 9, fy, BOOT_D)
    put(buf, 13, fy, BOOT_D)

    # ------------------------------------------------------------------
    # 3. COMPACT 3/4 BODY / ARMOR / DRESS (x=8..16, y=by..by+5)
    # ------------------------------------------------------------------
    rect(buf, 8, by, 16, by + 5, body)
    # Back-left side shadow (2px on left edge sells 3/4 turn!)
    rect(buf, 8, by + 1, 10, by + 5, body_s)
    # Bottom skirt/coat trim
    rect(buf, 8, by + 4, 16, by + 5, trim)

    if not is_back:
        # 3/4 FRONT RIGHT chest shifted +1px right (x=12..14)
        rect(buf, 12, by + 1, 14, by + 4, trim)
        if meta["slug"] in ("01_guardian", "02_lance_knight", "03_hammer_knight", "08_dragon_lancer"):
            rect(buf, 9, by, 16, by + 2, WHITE)
            rect(buf, 10, by, 15, by + 1, body_s)
            rect(buf, 12, by + 2, 14, by + 4, body)
            put(buf, 12, by + 2, GOLD)
            put(buf, 13, by + 2, GOLD)
        elif meta["slug"] in ("04_chronomancer", "12_causality_mage"):
            rect(buf, 9, by, 16, by + 4, body)
            rect(buf, 10, by, 15, by + 1, body_s)
            rect(buf, 12, by + 1, 14, by + 4, body_s)
            put(buf, 10, by + 3, GOLD)
            put(buf, 14, by + 3, GOLD)
        elif meta["slug"] == "05_bard":
            rect(buf, 10, by, 15, by + 1, trim)
            rect(buf, 11, by + 1, 15, by + 4, body_s)
            put(buf, 12, by + 1, GOLD)
            put(buf, 13, by + 1, GOLD)
        elif meta["slug"] == "06_alchemist":
            rect(buf, 10, by, 15, by + 1, body_s)
            rect(buf, 11, by + 2, 15, by + 5, trim)
            put(buf, 12, by + 3, body)
            put(buf, 13, by + 3, body)
        elif meta["slug"] == "11_nebula_mage":
            put(buf, 12, by + 3, GOLD)
            put(buf, 13, by + 3, GOLD)
            put(buf, 10, by + 2, GOLD)
            put(buf, 15, by + 2, GOLD)
    else:
        # 3/4 BACK RIGHT cape/coat back (clearly shows back drape turned right!)
        rect(buf, 8, by, 15, by + 3, cape)
        rect(buf, 8, by + 2, 14, by + 3, trim)
        if meta["slug"] in ("04_chronomancer", "05_bard"):
            rect(buf, 10, by + 1, 13, by + 3, body_s)
        elif meta["slug"] == "09_forest_archer":
            # Cute tiny leather arrow quiver diagonally on back!
            put(buf, 10, by, WOOD); put(buf, 11, by + 1, WOOD); put(buf, 10, by - 1, WHITE)
        elif meta["slug"] == "06_alchemist":
            # Cute tiny brown satchel on back-left!
            rect(buf, 8, by + 2, 11, by + 4, WOOD)
            put(buf, 9, by + 2, GOLD)
        elif meta["slug"] == "11_nebula_mage":
            put(buf, 10, by + 3, GOLD); put(buf, 13, by + 3, GOLD)

    # ------------------------------------------------------------------
    # 4. ADORABLE SEPHIRIA 3/4 HEAD & SHIFTED SYMMETRICAL DOT EYES
    # ------------------------------------------------------------------
    # Rounded head dome (x=7..17, y=hy..hy+7)
    rect(buf, 8, hy, 16, hy + 2, hair)
    rect(buf, 7, hy + 1, 17, hy + 7, hair)
    # Back-left curved hair volume & shading
    rect(buf, 7, hy + 3, 9, hy + 7, hair_s)

    if not is_back:
        # 3/4 FRONT RIGHT FACE: shifted +1px toward the right edge (x=10..16, 6px wide)!
        # Matches Sephiria's exact adorable 3/4 turned head with BOTH 1x2 dot eyes clearly visible!
        rect(buf, 10, hy + 3, 16, hy + 7, SKIN)
        # Bangs softly framing forehead
        put(buf, 10, hy + 3, hair)
        put(buf, 12, hy + 3, hair_s)
        put(buf, 13, hy + 3, hair)
        put(buf, 15, hy + 3, hair)
        # Cute rosy blush pixels at cheek edges
        put(buf, 10, hy + 6, BLUSH)
        put(buf, 15, hy + 6, BLUSH)
        # BOTH symmetrical 1x2 Sephiria dot eyes shifted +1px right: x=11 and x=14 (2px clean skin gap!)
        put(buf, 11, hy + 4, OUTLINE)
        put(buf, 11, hy + 5, eye)
        put(buf, 14, hy + 4, OUTLINE)
        put(buf, 14, hy + 5, eye)
        # Right front hair strand framing far cheek slightly on long hair
        if hs == "long":
            put(buf, 16, hy + 6, hair)
            put(buf, 16, hy + 7, hair_s)
    else:
        # 3/4 BACK RIGHT HEAD: lush back hair turned up-right (NO eyes!), subtle 1px far-right cheek/ear hint!
        rect(buf, 8, hy + 5, 16, hy + 7, hair_s)
        # Subtle far-right cheek/ear edge pixel at x=16, y=hy+4..5 so the rightward 3/4 turn reads INSTANTLY!
        put(buf, 16, hy + 4, SKIN_SH)
        put(buf, 16, hy + 5, SKIN)
        if hs == "long":
            rect(buf, 7, hy + 7, 15, by + 3, hair)
            rect(buf, 8, by + 1, 14, by + 3, hair_s)
            put(buf, 9, by + 2, hair)
            put(buf, 12, by + 2, hair)

    # ------------------------------------------------------------------
    # 5. ICONIC HEADGEAR (Angled cleanly in 3/4 rightward turn!)
    # ------------------------------------------------------------------
    if hg == "bow_navy":
        bx = 8 if not is_back else 14
        put(buf, bx, hy + 1, (38, 52, 98, 255))
        put(buf, bx + (1 if is_back else -1), hy + 2, (38, 52, 98, 255))
        put(buf, bx, hy + 2, GOLD)
    elif hg == "beret":
        rect(buf, 8, hy - 2, 16, hy + 1, WHITE)
        rect(buf, 8, hy, 16, hy + 1, (40, 52, 96, 255))
        put(buf, 12 if not is_back else 11, hy - 1, GOLD)
        put(buf, 13 if not is_back else 12, hy - 1, GOLD)
    elif hg == "clock_pin":
        px = 9 if not is_back else 14
        put(buf, px, hy + 1, GOLD)
        put(buf, px, hy + 2, GOLD_S)
    elif hg == "flower":
        px = 9 if not is_back else 14
        put(buf, px, hy + 1, WHITE)
        put(buf, px, hy + 2, (122, 152, 96, 255))
        put(buf, px + (1 if not is_back else -1), hy + 1, (242, 146, 138, 255))
    elif hg == "goggles_gold":
        if not is_back:
            rect(buf, 9, hy, 16, hy + 1, WOOD)
            put(buf, 10, hy, GOLD); put(buf, 11, hy, WHITE)
            put(buf, 14, hy, WHITE); put(buf, 15, hy, GOLD)
        else:
            rect(buf, 8, hy, 16, hy + 1, WOOD)
            put(buf, 15, hy, GOLD)
    elif hg == "ribbon_violet":
        put(buf, 8, hy, (176, 134, 224, 255)); put(buf, 8, hy - 1, GOLD)
        put(buf, 15, hy, (176, 134, 224, 255)); put(buf, 15, hy - 1, GOLD)
    elif hg == "dragon_horns":
        put(buf, 9, hy - 1, (54, 48, 64, 255)); put(buf, 8, hy - 2, (54, 48, 64, 255))
        put(buf, 15, hy - 1, (54, 48, 64, 255)); put(buf, 16, hy - 2, (54, 48, 64, 255))
        put(buf, 8, hy + 1, GOLD); put(buf, 16 if not is_back else 9, hy + 1, GOLD)
    elif hg == "ranger_hat":
        rect(buf, 7, hy, 17, hy + 1, (56, 112, 62, 255))
        rect(buf, 9, hy - 2, 15, hy, (66, 128, 72, 255))
        rect(buf, 9, hy - 1, 15, hy, WOOD)
        put(buf, 14 if not is_back else 9, hy - 2, GOLD)
    elif hg == "goggles_red":
        if not is_back:
            rect(buf, 9, hy, 16, hy + 1, (162, 46, 62, 255))
            put(buf, 10, hy, GOLD); put(buf, 11, hy, (132, 204, 224, 255))
            put(buf, 14, hy, (132, 204, 224, 255)); put(buf, 15, hy, GOLD)
        else:
            rect(buf, 8, hy, 16, hy + 1, (162, 46, 62, 255))
            put(buf, 15, hy, GOLD)
    elif hg == "star_cap":
        rect(buf, 8, hy - 1, 16, hy + 2, (42, 50, 92, 255))
        put(buf, 12 if not is_back else 11, hy - 1, GOLD)
        put(buf, 13 if not is_back else 12, hy - 1, GOLD)
        put(buf, 10, hy, GOLD); put(buf, 15, hy, GOLD)
    elif hg == "halo_bun":
        rect(buf, 9, hy + 1, 15, hy + 2, (48, 52, 92, 255))
        bx = 9 if not is_back else 14
        rect(buf, bx - 1, hy - 1, bx + 1, hy + 1, hair)
        put(buf, bx, hy + 1, GOLD)

    # ------------------------------------------------------------------
    # 6. SIGNATURE MINIATURE WEAPON / PROP (Held forward-right in 3/4!)
    # ------------------------------------------------------------------
    wy = by + weap_dy
    if wp == "sword_shield":
        if not is_back:
            # Sword pointing cleanly forward-right + kite shield angled on left/front!
            rect(buf, 16, wy + 2, 21, wy + 3, IRON)
            put(buf, 20, wy + 2, WHITE)
            put(buf, 16, wy + 1, GOLD); put(buf, 16, wy + 3, GOLD)
            rect(buf, 6, wy + 1, 9, wy + 5, (42, 56, 104, 255))
            put(buf, 7, wy + 2, GOLD); put(buf, 7, wy + 3, GOLD)
        else:
            # Sword peeking forward-right, shield angled on back-left
            rect(buf, 16, wy + 1, 20, wy + 2, IRON); put(buf, 19, wy + 1, WHITE)
            put(buf, 16, wy + 2, GOLD)
            rect(buf, 6, wy + 1, 9, wy + 5, (42, 56, 104, 255))
            put(buf, 7, wy + 2, GOLD)

    elif wp == "lance_shield":
        # Tall white-gold conical lance held upright forward-right + shield on left
        for yk in range(max(2, hy - 2), fy + 1):
            put(buf, 18, yk, (46, 54, 86, 255))
        rect(buf, 17, hy, 20, hy + 5, WHITE)
        put(buf, 18, max(2, hy - 2), WHITE); put(buf, 18, max(3, hy - 1), WHITE)
        rect(buf, 17, hy + 4, 20, hy + 5, GOLD)
        rect(buf, 6, wy + 1, 9, wy + 5, (44, 62, 112, 255))
        put(buf, 7, wy + 2, GOLD)

    elif wp == "warhammer":
        # Heavy white-navy-gold cross hammer resting solidly on ground forward-right!
        hx = 18
        for yk in range(wy - 2, fy - 2):
            put(buf, hx, yk, (42, 52, 86, 255))
        put(buf, hx, wy - 2, GOLD)
        rect(buf, hx - 2, fy - 2, hx + 3, fy + 2, WHITE)
        rect(buf, hx - 2, fy - 2, hx - 1, fy + 2, GOLD)
        rect(buf, hx + 2, fy - 2, hx + 3, fy + 2, GOLD)
        put(buf, hx, fy, GOLD)

    elif wp == "watch_dial":
        # Floating glowing cyan clock orb forward-right & golden pocket watch back-left!
        rect(buf, 17, wy, 20, wy + 3, GOLD); put(buf, 18, wy + 1, CYAN)
        rect(buf, 5, wy + 1, 7, wy + 3, GOLD); put(buf, 6, wy + 2, WHITE)

    elif wp == "harp":
        # Golden open-frame harp held forward-right!
        hx = 16
        rect(buf, hx, wy - 1, hx + 3, wy + 4, GOLD)
        put(buf, hx + 1, wy, WHITE); put(buf, hx + 1, wy + 1, WHITE); put(buf, hx + 1, wy + 2, WHITE)
        put(buf, hx + 2, wy - 1, (244, 152, 146, 255))
        put(buf, hx + 2, wy + 1, (0, 0, 0, 0))

    elif wp == "flask":
        # Glowing yellow alchemy flask held forward-right!
        fx0 = 16
        rect(buf, fx0, wy + 1, fx0 + 3, wy + 4, (248, 212, 108, 255))
        put(buf, fx0 + 1, wy, WHITE); put(buf, fx0 + 1, wy + 1, WHITE)

    elif wp == "dual_blades":
        # Forward-right silver blade + trailing back-left dagger!
        rect(buf, 16, wy + 2, 21, wy + 3, IRON); put(buf, 20, wy + 2, WHITE)
        put(buf, 16, wy + 1, (176, 134, 224, 255))
        rect(buf, 4, wy + 3, 8, wy + 4, IRON_S); put(buf, 7, wy + 2, (176, 134, 224, 255))

    elif wp == "dragon_spear":
        # Tall white-gold winged dragon spear upright forward-right!
        sx = 18
        top_y = max(2, hy - 2)
        for yk in range(top_y, fy + 1):
            put(buf, sx, yk, (44, 48, 76, 255))
        put(buf, sx, top_y, WHITE); put(buf, sx, top_y + 1, WHITE); put(buf, sx, top_y + 2, WHITE)
        put(buf, sx - 1, top_y + 3, GOLD); put(buf, sx + 1, top_y + 3, GOLD); put(buf, sx, top_y + 3, (98, 168, 232, 255))
        put(buf, sx, fy, WHITE)

    elif wp == "bow":
        # Curved wooden archer bow held forward-right!
        bx0 = 17
        for dyk in range(-1, 5):
            put(buf, bx0 + (0 if 0 <= dyk <= 3 else -1), wy + dyk, WOOD)
        for dyk in range(0, 4):
            put(buf, bx0 - 1, wy + dyk, WHITE_S)

    elif wp == "twin_pistols":
        # Twin brass-steel pistols aimed forward-right & ready left!
        rect(buf, 16, wy + 1, 20, wy + 3, IRON); put(buf, 16, wy + 2, GOLD)
        rect(buf, 5, wy + 2, 8, wy + 4, GOLD_S); put(buf, 5, wy + 2, IRON)

    elif wp == "armillary":
        # Golden armillary nebula sphere + floating tiny gold star forward-right!
        ox = 17
        rect(buf, ox, wy, ox + 3, wy + 3, GOLD)
        put(buf, ox + 1, wy + 1, (96, 128, 238, 255))
        put(buf, ox + 1, wy - 2, GOLD)

    elif wp == "time_rings":
        # Asymmetric glowing golden-violet time rings (higher forward-right, lower back-left)!
        RING_V = (164, 126, 228, 255)
        rect(buf, 17, wy - 1, 20, wy + 2, GOLD)
        put(buf, 18, wy, (0, 0, 0, 0)); put(buf, 19, wy, RING_V)
        rect(buf, 5, wy + 2, 7, wy + 4, GOLD); put(buf, 5, wy + 3, RING_V)

    return apply_sephiria_outline(buf)


def draw_character_dir(meta: dict, dk: str, head_dy: int = 0, body_dy: int = 0, weap_dy: int = 0) -> Image.Image:
    """Render any of the 4 canonical Sephiria diagonal 3/4 directions (FR, FL, BL, BR)."""
    if dk == "front_right":
        arr = draw_facing_right_34(meta, is_back=False, head_dy=head_dy, body_dy=body_dy, weap_dy=weap_dy)
    elif dk == "front_left":
        arr = draw_facing_right_34(meta, is_back=False, head_dy=head_dy, body_dy=body_dy, weap_dy=weap_dy)[:, ::-1, :].copy()
    elif dk == "back_right":
        arr = draw_facing_right_34(meta, is_back=True, head_dy=head_dy, body_dy=body_dy, weap_dy=weap_dy)
    elif dk == "back_left":
        arr = draw_facing_right_34(meta, is_back=True, head_dy=head_dy, body_dy=body_dy, weap_dy=weap_dy)[:, ::-1, :].copy()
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
    draw.text((20, 14), "ASTELLA · 세피리아(Sephiria) 스타일 대각 4방향 초미니 도트 12캐릭터 (24×24 · 4배)", fill=(242, 212, 130, 255), font=f_title)
    draw.text((20, 44), "정면 오른쪽(FR) · 정면 왼쪽(FL) · 후면 왼쪽(BL) · 후면 오른쪽(BR) | 1px 외곽선(#1f1928) · 대칭 1×2 점눈 · 4F 바운스", fill=(164, 198, 162, 255), font=f_sub)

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


def build_html_viewer(all_frames: dict[str, dict[str, list[Image.Image]]], infos: list[dict]):
    """Build self-contained iPad-safe (width=920) Sephiria diagonal 4-dir tiny pixel viewer."""
    payload = []
    for info in infos:
        slug = info["slug"]
        fmap = {dk: [png_b64(im) for im in all_frames[slug][dk]] for dk, _, _ in DIRS}
        payload.append({
            "num": info["num"], "slug": slug, "ko": info["ko"], "en": info["en"],
            "role": info["role"], "colors": info["sharedColors"], "frames": fmap,
        })

    data_json = json.dumps(payload, ensure_ascii=False)
    dirs_json = json.dumps([{"key": dk, "ko": dko, "tag": dtag} for dk, dko, dtag in DIRS], ensure_ascii=False)

    html = f"""<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=920" />
<title>Astella · 세피리아(Sephiria) 대각 4방향 초미니 도트 12캐릭터</title>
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
  <h1>ASTELLA · 세피리아(Sephiria) 대각 4방향 초미니 도트 12캐릭터</h1>
  <div class="sub">24×24 네이티브 · 정면 오른쪽(FR) / 정면 왼쪽(FL) / 후면 왼쪽(BL) / 후면 오른쪽(BR) · 4F(6fps) 바운스</div>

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
    <div class="stage-title">세피리아 광장 라이브 디오라마 (대각 4방향 동시 바운스 · 4× 도트 배율)</div>
    <canvas id="diorama" width="720" height="384" style="width:720px;height:384px;"></canvas>
  </div>

  <div class="grid" id="rosterGrid"></div>

<script>
const ROSTER = {data_json};
const DIRS = {dirs_json};
let playing = true;
let zoom = 3;
let cellBg = "#6f5235";
let frameIdx = 0;

const imgCache = {{}};
for (const ch of ROSTER) {{
  imgCache[ch.slug] = {{}};
  for (const d of DIRS) {{
    imgCache[ch.slug][d.key] = ch.frames[d.key].map(src => {{
      const im = new Image();
      im.src = src;
      return im;
    }});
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
    im.src = ch.frames[d.key][0];
    domImgs.push({{ el: im, frames: ch.frames[d.key] }});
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
  ["05_bard",           22, 31, "front_right"],
  ["06_alchemist",      54, 31, "front_right"],
  ["07_dual_blade",     88, 31, "front_left"],
  ["08_dragon_lancer", 124, 31, "front_left"],
  ["09_forest_archer", 156, 31, "front_left"],
  ["01_guardian",       34, 49, "front_right"],
  ["02_lance_knight",   70, 49, "front_right"],
  ["03_hammer_knight", 106, 49, "front_left"],
  ["04_chronomancer",  142, 49, "front_left"],
  ["10_machinist",      36, 69, "back_right"],
  ["11_nebula_mage",    90, 69, "back_right"],
  ["12_causality_mage",144, 69, "back_left"],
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
  PLACES.forEach(([slug, cx, cy, dk], idx) => {{
    const fi = (frameIdx + (idx % 2)) % 4;
    ctx.fillStyle = cy === 49 ? "#545862" : "#583e26";
    ctx.beginPath(); ctx.ellipse(cx*S, cy*S, 5*S, 1.5*S, 0, 0, Math.PI*2); ctx.fill();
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

    BOUNCE_4F = [
        (0, 0, 0),    # F0: neutral
        (-1, -1, -1), # F1: snappy upward bob
        (0, 0, 0),    # F2: neutral
        (1, 0, 1),    # F3: cozy 1px head squash
    ]

    for meta in ROSTER:
        slug = meta["slug"]
        cdir = OUT_ROOT / slug
        # Clean previous cardinal files so ONLY canonical diagonal 4-dir assets remain
        if cdir.exists():
            shutil.rmtree(cdir)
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

        for ri, (dk, _dko, _dtag) in enumerate(DIRS):
            d_frames = []
            for fi, (hdy, bdy, wdy) in enumerate(BOUNCE_4F):
                im = draw_character_dir(meta, dk, head_dy=hdy, body_dy=bdy, weap_dy=wdy)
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

        gfs = []
        for fi in range(4):
            strip = Image.new("RGBA", (96 * 4, 108), (111, 82, 53, 255))
            dr = ImageDraw.Draw(strip)
            for ci, (dk, _, _) in enumerate(DIRS):
                dr.ellipse([ci * 96 + 28, 86, ci * 96 + 68, 94], fill=(82, 58, 36, 255))
                strip.alpha_composite(frame_map[dk][fi].resize((96, 96), Image.Resampling.NEAREST), (ci * 96, 4))
            gfs.append(strip.convert("P", palette=Image.Palette.ADAPTIVE, colors=64))
        gfs[0].save(idle_dir / f"{slug}_Idle_4x.gif", save_all=True, append_images=gfs[1:], duration=int(round(1000 / IDLE_FPS)), loop=0, optimize=True)

        info = {
            "num": meta["num"], "slug": slug, "ko": meta["ko"], "en": meta["en"],
            "role": meta["role"], "nativeSize": NATIVE, "footPivotY": FOOT_Y,
            "directions": [d[0] for d in DIRS],
            "sharedColors": len(all_cols), "idleFps": IDLE_FPS, "idleFrames": 4,
        }
        (cdir / "manifest.json").write_text(json.dumps(info, ensure_ascii=False, indent=2), encoding="utf-8")
        infos.append(info)
        all_base[slug] = base_map
        all_frames[slug] = frame_map
        print(f"[{info['num']}] {info['ko']}: 24x24 diagonal 4-dir | {info['sharedColors']} colors")

    (OUT_ROOT / "roster_manifest.json").write_text(json.dumps(infos, ensure_ascii=False, indent=2), encoding="utf-8")
    build_master_sheet(all_base, infos)
    build_village_diorama_gif(all_frames)
    build_html_viewer(all_frames, infos)
    print("ALL 12 SEPHIRIA DIAGONAL-4DIR TINY CHARACTERS BUILT SUCCESSFULLY!")


if __name__ == "__main__":
    main()
