"""
Build 5 Distinct Charming Character Art-Direction Concepts (A ~ E) for Astella Sephiria-style pixel art.
Showcases 4 representative classes (01 수호기사, 03 성전 망치 기사, 07 쌍검 암살자, 11 성운술사)
across all 4 diagonal directions (FR, FL, BL, BR), Idle 4F + Walk 4F, BOTH Unarmed & Weapon-Equipped!

5 Concepts:
  A. 세피리아 수인 마스코트형 (24x24) — Sephiria Plush Kemono Mascot (bunny/bear/fox/fennec ears + Sephiria white-glint eyes)
  B. 말랑 둥근볼 반짝눈 빈 치비형 (24x24) — Squishy Mochi Bean Chibi (rounded circle head + sparkling 2x2 anime eyes + tiny bean body)
  C. 세련된 32x32 JRPG 미니 영웅형 (32x32) — Crisp 32x32 Stylish Mini-Hero (sculpted flowing hair, jewel 2x3 eyes, layered fantasy attire)
  D. 동화풍 큰 망토/스카프 인형형 (24x24) — Cozy Storybook Bell-Cloak Toy (A-line flared cloak, oversized iconic hats, warm fairytale palette)
  E. 로그라이트 톡톡 팝 치비형 (28x28) — Spunky Action-Roguelite Pop-Chibi (dynamic combat lean, wind-swept hair/scarf, lively brows)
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
SEPH_ROOT = REPO_ROOT / "Character-Production" / "Playable12-Sephiria-Tiny"
WEAP_NAT  = SEPH_ROOT / "Weapons" / "Native-24px"
OUT_ROOT  = SEPH_ROOT / "Concept-5Styles"

DIRS = [
    ("front_right", "정면우"),
    ("front_left",  "정면좌"),
    ("back_left",   "후면좌"),
    ("back_right",  "후면우"),
]

OUT_DARK  = (33, 25, 43, 255)   # Soft warm plum-charcoal body outline
OUT_WARM  = (46, 30, 42, 255)   # Warm storybook cocoa-plum outline (Concept D)
SHINE     = (255, 255, 255, 255)
SKIN_L    = (255, 232, 208, 255)
SKIN      = (248, 218, 190, 255)
SKIN_SH   = (222, 176, 148, 255)
BLUSH     = (244, 152, 152, 255)
BLUSH_W   = (242, 166, 144, 255)
EAR_PINK  = (244, 184, 186, 255)
WHITE     = (226, 224, 234, 255)
WHITE_L   = (242, 240, 246, 255)
WHITE_S   = (178, 178, 196, 255)
GOLD      = (216, 178, 92, 255)
GOLD_L    = (242, 214, 128, 255)
GOLD_S    = (160, 122, 54, 255)
BOOT_L    = (220, 214, 208, 255)
BOOT_D    = (88, 76, 94, 255)

# 4 Representative Astella Heroes covering Light Tank, Heavy Greathammer, Dark Assassin, Cosmic Caster!
HEROES = [
    {
        "num": "01", "slug": "01_guardian", "ko": "수호기사",
        "hair_l": (236, 238, 246, 255), "hair": (206, 210, 226, 255), "hair_s": (146, 152, 180, 255),
        "eye_l": (118, 186, 252, 255),  "eye": (48, 102, 196, 255),
        "body": (44, 58, 106, 255), "body_s": (28, 38, 74, 255),
        "cape": WHITE, "cape_s": WHITE_S, "accent": (66, 128, 224, 255), "scarf": (208, 72, 86, 255),
        "kemono": "bunny", "fur_l": (244, 242, 248, 255), "fur": (224, 222, 236, 255), "fur_s": (176, 176, 200, 255),
        "headgear": "bow_navy",
        "weap_main": "01_guardian_mainhand_equipped.png",
        "weap_off":  "01_guardian_offhand_equipped.png",
        "off_front": True, "main_behind": False,
        "off_24": ([11, -3], [-6, 2]), "off_28": ([12, -3], [-7, 2]), "off_32": ([13, -3], [-8, 3]),
    },
    {
        "num": "03", "slug": "03_hammer_knight", "ko": "성전 망치 기사",
        "hair_l": (238, 232, 246, 255), "hair": (210, 202, 226, 255), "hair_s": (152, 144, 178, 255),
        "eye_l": (122, 188, 252, 255),  "eye": (50, 104, 194, 255),
        "body": (42, 54, 96, 255), "body_s": (26, 34, 68, 255),
        "cape": WHITE, "cape_s": WHITE_S, "accent": GOLD, "scarf": (64, 102, 178, 255),
        "kemono": "bear", "fur_l": (250, 236, 214, 255), "fur": (234, 212, 184, 255), "fur_s": (190, 162, 134, 255),
        "headgear": "beret",
        "weap_main": "03_hammer_knight_mainhand_equipped.png",
        "weap_off":  None,
        "off_front": False, "main_behind": True,
        "off_24": ([-2, -6], None), "off_28": ([-2, -7], None), "off_32": ([-2, -8], None),
    },
    {
        "num": "07", "slug": "07_dual_blade", "ko": "쌍검 암살자",
        "hair_l": (234, 230, 246, 255), "hair": (204, 200, 224, 255), "hair_s": (140, 134, 172, 255),
        "eye_l": (196, 146, 252, 255),  "eye": (118, 72, 196, 255),
        "body": (62, 50, 92, 255), "body_s": (38, 28, 62, 255),
        "cape": (52, 40, 80, 255), "cape_s": (34, 24, 56, 255), "accent": (178, 132, 232, 255), "scarf": (158, 102, 218, 255),
        "kemono": "fox", "fur_l": (238, 234, 248, 255), "fur": (208, 200, 228, 255), "fur_s": (150, 140, 182, 255),
        "headgear": "ribbon_violet",
        "weap_main": "07_dual_blade_mainhand_equipped.png",
        "weap_off":  "07_dual_blade_offhand_equipped.png",
        "off_front": False, "main_behind": False,
        "off_24": ([10, -4], [-9, -3]), "off_28": ([11, -4], [-10, -3]), "off_32": ([12, -4], [-11, -3]),
    },
    {
        "num": "11", "slug": "11_nebula_mage", "ko": "성운술사",
        "hair_l": (156, 134, 212, 255), "hair": (86, 74, 144, 255), "hair_s": (52, 44, 96, 255),
        "eye_l": (148, 196, 255, 255),  "eye": (82, 104, 212, 255),
        "body": (44, 52, 92, 255), "body_s": (28, 34, 64, 255),
        "cape": (198, 190, 222, 255), "cape_s": (148, 138, 184, 255), "accent": GOLD_L, "scarf": (106, 136, 224, 255),
        "kemono": "fennec", "fur_l": (244, 232, 216, 255), "fur": (222, 202, 184, 255), "fur_s": (176, 152, 138, 255),
        "headgear": "star_cap",
        "weap_main": "11_nebula_mage_mainhand.png",
        "weap_off":  None,
        "off_front": False, "main_behind": False,
        "off_24": ([13, -4], None), "off_28": ([14, -4], None), "off_32": ([15, -5], None),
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


def put(buf: np.ndarray, x: int, y: int, col):
    if 0 <= x < buf.shape[1] and 0 <= y < buf.shape[0]:
        buf[y, x] = col


def rect(buf: np.ndarray, x0: int, y0: int, x1: int, y1: int, col):
    x0c, x1c = max(0, x0), min(buf.shape[1], x1)
    y0c, y1c = max(0, y0), min(buf.shape[0], y1)
    if x0c < x1c and y0c < y1c:
        buf[y0c:y1c, x0c:x1c] = col


def apply_outline(buf: np.ndarray, out_col=OUT_DARK) -> np.ndarray:
    fg = buf[:, :, 3] > 0
    out = buf.copy()
    nbr = np.zeros_like(fg)
    nbr[1:, :] |= fg[:-1, :]
    nbr[:-1, :] |= fg[1:, :]
    nbr[:, 1:] |= fg[:, :-1]
    nbr[:, :-1] |= fg[:, 1:]
    out[nbr & (~fg)] = out_col
    return out


def walk_kinematics(walk_step: int | None, head_dy: int = 0, body_dy: int = 0):
    trail = 0
    if walk_step is not None:
        if walk_step == 0:
            head_dy, body_dy, trail = 0, 0, 1
        elif walk_step == 1:
            head_dy, body_dy, trail = -1, -1, 0
        elif walk_step == 2:
            head_dy, body_dy, trail = 0, 0, 1
        elif walk_step == 3:
            head_dy, body_dy, trail = -1, -1, 0
    return head_dy, body_dy, trail


# ==============================================================================
# CONCEPT A: 세피리아 수인 마스코트형 (24x24) — Sephiria Plush Kemono Mascot
# Authentic Sephiria adorable animal-eared heroes with sparkling white-glint eyes!
# ==============================================================================
def draw_concept_A(h: dict, is_back: bool, head_dy=0, body_dy=0, walk_step=None) -> np.ndarray:
    head_dy, body_dy, trail = walk_kinematics(walk_step, head_dy, body_dy)
    b = np.zeros((24, 24, 4), dtype=np.uint8)
    hy = 8 + head_dy
    by = 15 + body_dy
    fy = 19
    fur_l, fur, fur_s = h["fur_l"], h["fur"], h["fur_s"]
    body, body_s, cape, acc = h["body"], h["body_s"], h["cape"], h["accent"]
    km = h["kemono"]

    # Cute fluffy animal tail peeking out back-left!
    if km == "fox":
        rect(b, 6 - trail, by + 2, 9, by + 4, fur); put(b, 5 - trail, by + 2, SHINE); put(b, 6 - trail, by + 3, fur_s)
    elif km in ("bunny", "bear"):
        rect(b, 7 - trail, by + 2, 9, by + 4, fur_l)
    elif km == "fennec":
        rect(b, 6 - trail, by + 2, 9, by + 4, fur); put(b, 6 - trail, by + 2, fur_s)

    # Compact stubby mascot feet
    if walk_step is None:
        rect(b, 9, fy, 11, fy + 2, BOOT_D); put(b, 10, fy + 1, BOOT_L)
        rect(b, 13, fy, 15, fy + 2, BOOT_D); put(b, 14, fy + 1, BOOT_L)
    elif walk_step == 0:
        rect(b, 8, fy - 1, 10, fy + 1, BOOT_D); rect(b, 14, fy, 16, fy + 2, BOOT_L)
    elif walk_step == 2:
        rect(b, 9, fy, 11, fy + 2, BOOT_L); rect(b, 14, fy - 1, 16, fy + 1, BOOT_D)
    else:
        rect(b, 10, fy - 1, 14, fy + 1, BOOT_D); put(b, 11, fy, BOOT_L)

    # Cozy compact Sephiria 2-block tunic (x=9..15, y=by..by+4)
    rect(b, 9, by, 15, by + 4, body)
    rect(b, 9, by + 1, 10, by + 4, body_s)
    if not is_back:
        if h["slug"] in ("01_guardian", "03_hammer_knight"):
            rect(b, 9, by, 15, by + 2, WHITE)
            put(b, 12, by + 2, GOLD_L)
        elif h["slug"] == "07_dual_blade":
            rect(b, 9, by, 15, by + 1, h["scarf"])
            put(b, 13, by + 1, h["scarf"]); put(b, 13, by + 2, acc)
        else:
            rect(b, 9, by + 3, 15, by + 4, GOLD)
            put(b, 12, by + 1, acc)
    else:
        rect(b, 9, by, 15, by + 3, cape)
        rect(b, 9, by + 2, 15, by + 3, GOLD if h["slug"] != "07_dual_blade" else acc)

    # Iconic Fluffy Animal Ears (the heart of Sephiria mascot charm!)
    if km == "bunny":
        # Tall perky Sephiria bunny ears (2px wide x 5px tall with soft pink inner ear!)
        rect(b, 9, hy - 4, 11, hy + 1, fur); put(b, 9, hy - 3, EAR_PINK); put(b, 9, hy - 2, EAR_PINK); put(b, 10, hy - 4, fur_l)
        rect(b, 13, hy - 4, 15, hy + 1, fur); put(b, 14, hy - 3, EAR_PINK); put(b, 14, hy - 2, EAR_PINK); put(b, 13, hy - 4, fur_l)
        # Cute visible navy-gold knight bow tucked proudly beside left ear!
        rect(b, 7, hy - 1, 10, hy + 1, body); put(b, 8, hy, GOLD_L)
    elif km == "bear":
        # Clearly visible round cream bear ears poking cleanly OUT beside tilted white-navy crusade beret!
        rect(b, 7, hy - 2, 10, hy + 1, fur); put(b, 8, hy - 1, EAR_PINK); put(b, 7, hy - 2, fur_l)
        rect(b, 14, hy - 2, 17, hy + 1, fur); put(b, 15, hy - 1, EAR_PINK); put(b, 16, hy - 2, fur_l)
        rect(b, 9, hy - 3, 15, hy, WHITE_L); rect(b, 9, hy - 1, 15, hy, body); put(b, 12, hy - 2, GOLD_L)
    elif km == "fox":
        # Sharp adorable silver-violet fox/cat ears + violet ribbon!
        put(b, 8, hy - 3, fur_s); rect(b, 8, hy - 2, 10, hy + 1, fur); put(b, 9, hy - 1, EAR_PINK)
        put(b, 15, hy - 3, fur_s); rect(b, 14, hy - 2, 16, hy + 1, fur); put(b, 14, hy - 1, EAR_PINK)
        put(b, 10, hy - 1, acc); put(b, 13, hy - 1, acc)
    elif km == "fennec":
        # Wide adorable fennec ears sticking sideways out under midnight star cap!
        rect(b, 6, hy - 1, 9, hy + 2, fur); put(b, 7, hy, EAR_PINK)
        rect(b, 15, hy - 1, 18, hy + 2, fur); put(b, 16, hy, EAR_PINK)
        rect(b, 8, hy - 2, 16, hy + 1, body); put(b, 12, hy - 2, GOLD_L); put(b, 10, hy - 1, GOLD)

    # Rounded plush mascot head (x=8..16, y=hy..hy+7)
    rect(b, 9, hy, 15, hy + 7, fur)
    rect(b, 8, hy + 1, 16, hy + 6, fur)
    rect(b, 9, hy, 15, hy + 2, fur_l)
    rect(b, 8, hy + 2, 9, hy + 6, fur_s)

    if not is_back:
        # Authentic Sephiria sparkling mascot eyes: 1px pure WHITE shine right beside crisp 1x2 dark eye!
        put(b, 10, hy + 3, SHINE); put(b, 11, hy + 3, OUT_DARK); put(b, 11, hy + 4, h["eye"])
        put(b, 13, hy + 3, SHINE); put(b, 14, hy + 3, OUT_DARK); put(b, 14, hy + 4, h["eye"])
        # Warm rosy mascot cheeks & cute tiny nose dot!
        put(b, 10, hy + 5, BLUSH); put(b, 15, hy + 5, BLUSH)
        put(b, 12, hy + 4, BLUSH_W)
    else:
        rect(b, 9, hy + 4, 15, hy + 6, fur_s)

    return apply_outline(b, OUT_DARK)


# ==============================================================================
# CONCEPT B: 말랑 둥근볼 반짝눈 빈(Bean) 치비형 (24x24) — Squishy Mochi Bean Chibi
# True circular squishy human head, glossy 2x2 sparkling jewel eyes, bouncing ahoge, tiny 4px bean body!
# ==============================================================================
def draw_concept_B(h: dict, is_back: bool, head_dy=0, body_dy=0, walk_step=None) -> np.ndarray:
    head_dy, body_dy, trail = walk_kinematics(walk_step, head_dy, body_dy)
    b = np.zeros((24, 24, 4), dtype=np.uint8)
    hy = 6 + head_dy   # Big cute mochi head (y=6..15, 9px tall!)
    by = 15 + body_dy  # Super cute stubby 4px bean torso!
    fy = 19
    hl, hr, hs = h["hair_l"], h["hair"], h["hair_s"]
    body, body_s, cape, acc = h["body"], h["body_s"], h["cape"], h["accent"]

    # Flowing side/back long hair lock behind bean body
    rect(b, 6 - trail, hy + 5, 9, by + 3, hs); put(b, 6 - trail, by + 1, hr)

    # Adorable tiny stubby bean feet (2x2 nubs)
    if walk_step is None:
        rect(b, 9, fy, 11, fy + 2, BOOT_L); put(b, 9, fy, BOOT_D)
        rect(b, 13, fy, 15, fy + 2, BOOT_L); put(b, 13, fy, BOOT_D)
    elif walk_step == 0:
        rect(b, 8, fy - 1, 10, fy + 1, BOOT_D); rect(b, 14, fy, 16, fy + 2, BOOT_L)
    elif walk_step == 2:
        rect(b, 9, fy, 11, fy + 2, BOOT_L); rect(b, 14, fy - 1, 16, fy + 1, BOOT_D)
    else:
        rect(b, 10, fy - 1, 14, fy + 1, BOOT_L)

    # Ultra-cute flared 4px bean body (narrow shoulders x=9..15, cute flared bottom x=8..16)
    rect(b, 9, by, 15, by + 4, body)
    rect(b, 8, by + 2, 16, by + 4, body)
    rect(b, 8, by + 2, 10, by + 4, body_s)
    if not is_back:
        if h["slug"] in ("01_guardian", "03_hammer_knight"):
            rect(b, 9, by, 15, by + 2, WHITE_L); put(b, 12, by + 1, GOLD_L)
        elif h["slug"] == "07_dual_blade":
            rect(b, 9, by, 15, by + 1, h["scarf"]); put(b, 12, by + 2, acc)
        else:
            rect(b, 8, by + 3, 16, by + 4, GOLD_L); put(b, 12, by + 1, acc)
    else:
        rect(b, 8, by, 16, by + 3, cape); rect(b, 8, by + 2, 16, by + 3, GOLD if h["slug"] != "07_dual_blade" else acc)

    # TRUE ROUNDED MOCHI HEAD (chamfered corners: 10px wide x 9px tall -> plump, squishy, NOT a box!)
    rect(b, 9, hy, 15, hy + 1, hr)
    rect(b, 8, hy + 1, 16, hy + 2, hr)
    rect(b, 7, hy + 2, 17, hy + 8, hr)
    rect(b, 8, hy + 8, 16, hy + 9, hr)
    # Glossy anime hair highlight arc across crown + cute bouncing ahoge hair curl!
    rect(b, 10, hy + 1, 14, hy + 2, hl); put(b, 9, hy + 2, hl); put(b, 14, hy + 2, hl)
    put(b, 11, hy - 1, hl); put(b, 12, hy - 1, hr)  # cute bouncing ahoge!
    rect(b, 7, hy + 4, 9, hy + 8, hs)

    if not is_back:
        # Plump rounded squishy face (x=9..16, y=hy+3..hy+9)
        rect(b, 9, hy + 3, 16, hy + 8, SKIN)
        rect(b, 10, hy + 8, 15, hy + 9, SKIN)
        # Soft framing bangs dipping gently between big glossy eyes
        put(b, 9, hy + 3, hr); put(b, 12, hy + 3, hs); put(b, 13, hy + 3, hr); put(b, 15, hy + 3, hr)
        # BIG SPARKLING 2x2 ANIME JEWEL EYES (x=10..11 & x=14..15, y=hy+4..hy+5)!
        # [SHINE, DARK] on top + [eye_l, eye] on bottom -> crisp dark right-edge contrast on ALL hair colors + cute forward gaze!
        put(b, 10, hy + 4, SHINE);     put(b, 11, hy + 4, OUT_DARK)
        put(b, 10, hy + 5, h["eye_l"]); put(b, 11, hy + 5, h["eye"])
        put(b, 14, hy + 4, SHINE);     put(b, 15, hy + 4, OUT_DARK)
        put(b, 14, hy + 5, h["eye_l"]); put(b, 15, hy + 5, h["eye"])
        # Rosy mochi cheek blush pixels!
        put(b, 9, hy + 6, BLUSH); put(b, 10, hy + 6, BLUSH_W)
        put(b, 15, hy + 6, BLUSH)
    else:
        rect(b, 8, hy + 6, 16, hy + 9, hs)
        put(b, 16, hy + 5, SKIN)

    # Cute Headgear scaled nicely on mochi head
    if h["headgear"] == "bow_navy":
        bx = 8 if not is_back else 14
        rect(b, bx, hy + 1, bx + 2, hy + 3, body); put(b, bx + 1, hy + 2, GOLD_L)
    elif h["headgear"] == "beret":
        rect(b, 8, hy - 1, 16, hy + 2, WHITE_L); rect(b, 8, hy + 1, 16, hy + 2, body); put(b, 12, hy, GOLD_L)
    elif h["headgear"] == "ribbon_violet":
        put(b, 8, hy + 1, acc); put(b, 8, hy, GOLD_L); put(b, 15, hy + 1, acc); put(b, 15, hy, GOLD_L)
    elif h["headgear"] == "star_cap":
        rect(b, 8, hy - 1, 16, hy + 2, body); put(b, 12, hy - 1, GOLD_L); put(b, 10, hy + 1, GOLD); put(b, 14, hy + 1, GOLD)

    return apply_outline(b, OUT_DARK)


# ==============================================================================
# CONCEPT C: 세련된 32x32 JRPG 미니 영웅형 (32x32) — Crisp 32x32 Stylish Mini-Hero
# Sculpted hair locks, gorgeous 2x3 jewel eyes, layered fantasy attire, visible gloves & boots!
# ==============================================================================
def draw_concept_C(h: dict, is_back: bool, head_dy=0, body_dy=0, walk_step=None) -> np.ndarray:
    head_dy, body_dy, trail = walk_kinematics(walk_step, head_dy, body_dy)
    b = np.zeros((32, 32, 4), dtype=np.uint8)
    hy = 6 + head_dy   # Refined 12px-tall sculpted anime head (y=6..17)
    by = 18 + body_dy  # Graceful 7px-tall layered hero torso/skirt (y=18..24)
    fy = 25            # Crisp knight boots (y=25..28 -> outline y=29!)
    hl, hr, hs = h["hair_l"], h["hair"], h["hair_s"]
    body, body_s, cape, cape_s, acc = h["body"], h["body_s"], h["cape"], h["cape_s"], h["accent"]

    # Sweeping back cape & cascading long hair behind hero
    rect(b, 8 - trail, hy + 8, 12, by + 6, hs)
    rect(b, 9 - trail, hy + 9, 12, by + 4, hr)
    rect(b, 9 - trail, by + 1, 13, by + 7, cape_s)
    rect(b, 10 - trail, by + 1, 13, by + 6, cape)
    put(b, 9 - trail, by + 6, GOLD)

    # Distinct stylish JRPG boots + subtle knee socks
    if walk_step is None:
        rect(b, 12, fy, 15, fy + 3, BOOT_L); rect(b, 12, fy + 2, 15, fy + 3, BOOT_D); put(b, 13, fy, GOLD)
        rect(b, 17, fy, 20, fy + 3, BOOT_L); rect(b, 17, fy + 2, 20, fy + 3, BOOT_D); put(b, 18, fy, GOLD)
    elif walk_step == 0:
        rect(b, 10, fy - 1, 13, fy + 2, BOOT_D); put(b, 11, fy, BOOT_L)
        rect(b, 18, fy, 21, fy + 3, BOOT_L); rect(b, 18, fy + 2, 21, fy + 3, BOOT_D)
    elif walk_step == 2:
        rect(b, 12, fy, 15, fy + 3, BOOT_L); rect(b, 12, fy + 2, 15, fy + 3, BOOT_D)
        rect(b, 19, fy - 1, 22, fy + 2, BOOT_D); put(b, 20, fy, BOOT_L)
    else:
        rect(b, 13, fy - 1, 16, fy + 2, BOOT_L); rect(b, 16, fy, 19, fy + 2, BOOT_D)

    # Layered fantasy JRPG torso & pleated skirt/coat (x=11..21, y=by..by+7)
    rect(b, 12, by, 20, by + 4, body)
    rect(b, 11, by + 3, 21, by + 7, body)
    rect(b, 11, by + 2, 13, by + 7, body_s)
    rect(b, 11, by + 6, 21, by + 7, GOLD if h["slug"] != "07_dual_blade" else acc)
    if not is_back:
        if h["slug"] in ("01_guardian", "03_hammer_knight"):
            # Crisp shoulder mantle + gold-trimmed chestplate + pleated skirt highlight
            rect(b, 11, by, 21, by + 3, WHITE_L)
            rect(b, 11, by + 2, 14, by + 3, WHITE_S)
            rect(b, 15, by + 1, 18, by + 3, body)
            put(b, 16, by + 2, GOLD_L); put(b, 17, by + 2, GOLD)
            rect(b, 15, by + 4, 18, by + 6, acc if h["slug"] == "01_guardian" else GOLD_S)
        elif h["slug"] == "07_dual_blade":
            # Flowing violet assassin scarf + corset waist + diamond clasp
            rect(b, 12, by, 20, by + 2, h["scarf"])
            rect(b, 16, by + 1, 19, by + 4, acc)
            put(b, 17, by + 1, SHINE)
        else:
            # Starry astrologer capelet + golden star emblem
            rect(b, 11, by, 21, by + 2, cape)
            put(b, 16, by + 2, GOLD_L); put(b, 17, by + 2, GOLD_L)
            put(b, 15, by + 4, GOLD); put(b, 18, by + 4, GOLD)
        # Visible cute forward hand ready to hold separate weapon!
        put(b, 21, by + 2, WHITE if h["slug"] != "07_dual_blade" else body)
        put(b, 21, by + 3, SKIN if h["slug"] != "07_dual_blade" else BOOT_D)
    else:
        rect(b, 11, by, 21, by + 5, cape)
        rect(b, 11, by + 3, 14, by + 5, cape_s)
        rect(b, 11, by + 4, 21, by + 5, GOLD if h["slug"] != "07_dual_blade" else acc)

    # Sculpted rounded 32px Anime-Chibi Head (x=10..22, y=hy..hy+12)
    rect(b, 12, hy, 20, hy + 1, hr)
    rect(b, 11, hy + 1, 21, hy + 2, hr)
    rect(b, 10, hy + 2, 22, hy + 10, hr)
    rect(b, 11, hy + 10, 21, hy + 12, hr)
    # Glossy curved anime hair halo highlight + soft shadow on back-left
    rect(b, 13, hy + 2, 19, hy + 3, hl); put(b, 12, hy + 3, hl); put(b, 19, hy + 3, hl)
    rect(b, 10, hy + 5, 12, hy + 11, hs)
    put(b, 14, hy - 1, hl); put(b, 15, hy - 1, hr)  # lively top strand!

    if not is_back:
        # Expressive delicate 3/4 anime face (x=13..21, y=hy+5..hy+12, softly tapered chin!)
        rect(b, 13, hy + 5, 21, hy + 11, SKIN)
        rect(b, 14, hy + 11, 20, hy + 12, SKIN)
        rect(b, 13, hy + 5, 21, hy + 6, SKIN_L)
        # Sculpted sweeping bangs + framing side-locks
        rect(b, 13, hy + 5, 16, hy + 6, hr); put(b, 14, hy + 6, hr); put(b, 17, hy + 5, hr); put(b, 19, hy + 5, hl); put(b, 20, hy + 5, hr)
        put(b, 12, hy + 10, hr); put(b, 12, hy + 11, hs); put(b, 21, hy + 9, hr); put(b, 21, hy + 10, hs)
        # GORGEOUS 2x3 JEWEL ANIME EYES (x=14..15 & x=18..19, y=hy+7..hy+9)!
        for ex in (14, 18):
            put(b, ex, hy + 7, OUT_DARK); put(b, ex + 1, hy + 7, OUT_DARK)  # crisp upper lash
            put(b, ex, hy + 8, SHINE);    put(b, ex + 1, hy + 8, OUT_DARK)  # bright specular catchlight + deep pupil!
            put(b, ex, hy + 9, h["eye_l"]); put(b, ex + 1, hy + 9, h["eye"]) # glowing lower jewel iris!
        # Soft rosy blush
        put(b, 13, hy + 10, BLUSH); put(b, 20, hy + 10, BLUSH)
    else:
        rect(b, 11, hy + 8, 21, hy + 12, hs)
        rect(b, 10, hy + 11, 20, by + 3, hr); rect(b, 11, by + 1, 19, by + 3, hs)
        put(b, 21, hy + 7, SKIN_SH); put(b, 21, hy + 8, SKIN)

    # Refined Headgear
    if h["headgear"] == "bow_navy":
        bx = 11 if not is_back else 18
        rect(b, bx, hy + 2, bx + 3, hy + 5, body); put(b, bx + 1, hy + 3, GOLD_L); put(b, bx, hy + 4, body_s)
    elif h["headgear"] == "beret":
        rect(b, 11, hy - 2, 21, hy + 2, WHITE_L); rect(b, 12, hy - 3, 20, hy - 1, WHITE_L)
        rect(b, 11, hy + 1, 21, hy + 2, body); rect(b, 16, hy - 1, 18, hy + 1, GOLD_L)
    elif h["headgear"] == "ribbon_violet":
        rect(b, 10, hy + 1, 12, hy + 3, acc); put(b, 11, hy, GOLD_L)
        rect(b, 20, hy + 1, 22, hy + 3, acc); put(b, 20, hy, GOLD_L)
    elif h["headgear"] == "star_cap":
        rect(b, 11, hy - 2, 21, hy + 3, body); rect(b, 13, hy - 3, 19, hy - 1, body)
        put(b, 16, hy - 2, GOLD_L); put(b, 13, hy, GOLD_L); put(b, 19, hy, GOLD)

    return apply_outline(b, OUT_DARK)


# ==============================================================================
# CONCEPT D: 동화풍 큰 망토/스카프 인형형 (24x24) — Cozy Storybook Bell-Cloak Toy
# Warm fairytale palette, wide A-line bell cloak, oversized plush collar/scarf & expressive oval dark eyes!
# ==============================================================================
def draw_concept_D(h: dict, is_back: bool, head_dy=0, body_dy=0, walk_step=None) -> np.ndarray:
    head_dy, body_dy, trail = walk_kinematics(walk_step, head_dy, body_dy)
    b = np.zeros((24, 24, 4), dtype=np.uint8)
    hy = 7 + head_dy
    by = 14 + body_dy
    fy = 19
    hl, hr, hs = h["hair_l"], h["hair"], h["hair_s"]
    body, body_s, cape, cape_s, acc, scarf = h["body"], h["body_s"], h["cape"], h["cape_s"], h["accent"], h["scarf"]

    # Chunky tiny wooden-toy boots peeking under bell cloak
    if walk_step is None:
        rect(b, 9, fy, 11, fy + 2, BOOT_D); rect(b, 13, fy, 15, fy + 2, BOOT_D)
    elif walk_step == 0:
        rect(b, 8, fy - 1, 10, fy + 1, BOOT_D); rect(b, 14, fy, 16, fy + 2, BOOT_D)
    elif walk_step == 2:
        rect(b, 9, fy, 11, fy + 2, BOOT_D); rect(b, 14, fy - 1, 16, fy + 1, BOOT_D)
    else:
        rect(b, 10, fy - 1, 14, fy + 1, BOOT_D)

    # Signature WIDE A-LINE BELL CLOAK (flares gracefully 6px -> 10px like Tunic/Fairytale figurine!)
    rect(b, 9, by, 15, by + 2, body)
    rect(b, 8, by + 2, 16, by + 4, body)
    rect(b, 7 - trail, by + 3, 17, by + 5, body)
    rect(b, 7 - trail, by + 3, 10, by + 5, body_s)
    rect(b, 7 - trail, by + 4, 17, by + 5, GOLD_L if h["slug"] != "07_dual_blade" else acc)

    if not is_back:
        # Big cozy oversized wrapped scarf / plush mantle right under chin!
        rect(b, 8, by, 16, by + 2, scarf if h["slug"] in ("01_guardian", "07_dual_blade") else WHITE_L)
        put(b, 13, by + 2, scarf if h["slug"] in ("01_guardian", "07_dual_blade") else GOLD_L)
        put(b, 14, by + 2, scarf if h["slug"] in ("01_guardian", "07_dual_blade") else GOLD)
    else:
        rect(b, 8, by, 16, by + 4, cape)
        rect(b, 7 - trail, by + 3, 17, by + 4, cape_s)
        rect(b, 8, by, 16, by + 1, scarf if h["slug"] in ("01_guardian", "07_dual_blade") else GOLD)

    # Soft rounded storybook doll head (x=8..16, y=hy..hy+7)
    rect(b, 9, hy, 15, hy + 1, hr)
    rect(b, 8, hy + 1, 16, hy + 7, hr)
    rect(b, 10, hy + 1, 14, hy + 2, hl)
    rect(b, 8, hy + 3, 9, hy + 7, hs)

    if not is_back:
        # Clean porcelain-warm face with LARGE expressive dark oval doll eyes (maximum fairytale appeal!)
        rect(b, 10, hy + 3, 16, hy + 7, SKIN_L)
        put(b, 10, hy + 3, hr); put(b, 15, hy + 3, hr)
        # Glossy large high-contrast storybook eyes (2px tall rich dark espresso + top white dot!)
        put(b, 11, hy + 4, OUT_WARM); put(b, 11, hy + 5, OUT_WARM); put(b, 10, hy + 4, SHINE)
        put(b, 14, hy + 4, OUT_WARM); put(b, 14, hy + 5, OUT_WARM); put(b, 15, hy + 4, SHINE)
        put(b, 10, hy + 6, BLUSH_W); put(b, 15, hy + 6, BLUSH_W)
    else:
        rect(b, 9, hy + 5, 15, hy + 7, hs)
        put(b, 16, hy + 4, SKIN)

    # OVERSIZED ICONIC STORYBOOK HEADGEAR (big readable silhouettes like vinyl pins!)
    if h["headgear"] == "bow_navy":
        # Big fluttering fairytale knight ribbon on top-left!
        rect(b, 6, hy - 1, 10, hy + 2, body); put(b, 8, hy, GOLD_L); put(b, 6, hy + 1, acc)
    elif h["headgear"] == "beret":
        # Big puffy tilted white-gold templar beret with cute side-poof silhouette!
        rect(b, 6, hy - 3, 15, hy, WHITE_L); rect(b, 7, hy - 4, 14, hy - 2, WHITE_L)
        rect(b, 7, hy, 16, hy + 1, body); put(b, 11, hy - 2, GOLD_L); put(b, 12, hy - 2, GOLD_L)
    elif h["headgear"] == "ribbon_violet":
        # Big dramatic pointed hood ears / twin ribbons!
        rect(b, 7, hy - 2, 10, hy + 1, acc); put(b, 8, hy - 1, GOLD_L)
        rect(b, 14, hy - 2, 17, hy + 1, acc); put(b, 15, hy - 1, GOLD_L)
    elif h["headgear"] == "star_cap":
        # Iconic crooked fairytale astrologer witch-cap with golden star tip!
        rect(b, 7, hy, 17, hy + 2, body)
        rect(b, 8, hy - 2, 15, hy, body)
        rect(b, 9, hy - 4, 13, hy - 2, body)
        put(b, 8, hy - 4, GOLD_L); put(b, 12, hy - 1, GOLD_L); put(b, 10, hy + 1, GOLD)

    return apply_outline(b, OUT_WARM)


# ==============================================================================
# CONCEPT E: 로그라이트 톡톡 팝 치비형 (28x28) — Spunky Action-Roguelite Pop-Chibi
# Dynamic forward-leaning combat stance, wind-swept hair & trailing scarf, expressive spirited eyes!
# ==============================================================================
def draw_concept_E(h: dict, is_back: bool, head_dy=0, body_dy=0, walk_step=None) -> np.ndarray:
    head_dy, body_dy, trail = walk_kinematics(walk_step, head_dy, body_dy)
    b = np.zeros((28, 28, 4), dtype=np.uint8)
    hy = 7 + head_dy   # Energetic 9px head leaning slightly forward (+1px right!)
    by = 16 + body_dy  # Athletic 6px torso
    fy = 22            # Wide heroic action-stance feet (y=22..24 -> outline y=25!)
    hl, hr, hs = h["hair_l"], h["hair"], h["hair_s"]
    body, body_s, cape, acc, scarf = h["body"], h["body_s"], h["cape"], h["accent"], h["scarf"]

    # DYNAMIC WIND-SWEPT TRAILING SCARF / CAPE STREAMING BACK-LEFT (Skul / Dungreed energy!)
    t_off = 1 if (walk_step in (0, 2) or head_dy < 0) else 0
    rect(b, 5 - t_off, by + 1, 11, by + 3, scarf)
    rect(b, 4 - t_off, by + 2, 8, by + 4, scarf)
    put(b, 4 - t_off, by + 1, acc); put(b, 6 - t_off, by + 3, body_s)

    # Spirited wide action-ready stance feet (front foot forward-right, back foot braced!)
    if walk_step is None:
        rect(b, 10, fy, 13, fy + 2, BOOT_D); put(b, 11, fy, BOOT_L)
        rect(b, 16, fy, 19, fy + 2, BOOT_L); put(b, 16, fy + 1, BOOT_D)
    elif walk_step == 0:
        rect(b, 9, fy - 1, 12, fy + 1, BOOT_D); rect(b, 17, fy, 20, fy + 2, BOOT_L)
    elif walk_step == 2:
        rect(b, 11, fy, 14, fy + 2, BOOT_L); rect(b, 16, fy - 1, 19, fy + 1, BOOT_D)
    else:
        rect(b, 12, fy - 1, 17, fy + 1, BOOT_L); put(b, 14, fy, BOOT_D)

    # Athletic forward-leaning compact torso (x=11..18, y=by..by+6)
    rect(b, 11, by, 18, by + 6, body)
    rect(b, 11, by + 1, 13, by + 6, body_s)
    if not is_back:
        # Crisp energetic scarf collar + angled hero belt/trim!
        rect(b, 11, by, 18, by + 2, scarf if h["slug"] != "03_hammer_knight" else WHITE_L)
        rect(b, 11, by + 4, 18, by + 5, GOLD_L if h["slug"] != "07_dual_blade" else acc)
        put(b, 15, by + 2, GOLD_L if h["slug"] != "07_dual_blade" else SHINE)
        # Forward punchy fist!
        put(b, 19, by + 2, SKIN if h["slug"] != "07_dual_blade" else BOOT_D)
    else:
        rect(b, 10, by, 18, by + 4, cape)
        rect(b, 10, by + 3, 18, by + 4, GOLD if h["slug"] != "07_dual_blade" else acc)

    # Spunky sculpted 28px head shifted +1px forward (x=10..20, y=hy..hy+9) with wind-swept hair spikes!
    rect(b, 11, hy, 19, hy + 1, hr)
    rect(b, 10, hy + 1, 20, hy + 8, hr)
    rect(b, 11, hy + 8, 19, hy + 9, hr)
    # Wind-blown back hair tufts streaming left!
    put(b, 8 - t_off, hy + 3, hr); put(b, 9 - t_off, hy + 4, hs); put(b, 9, hy + 2, hl)
    put(b, 8 - t_off, hy + 6, hs); put(b, 9, hy + 6, hr)
    # Crisp pop highlight streak
    rect(b, 13, hy + 1, 17, hy + 2, hl)
    rect(b, 10, hy + 4, 12, hy + 8, hs)

    if not is_back:
        # Expressive confident roguelite face (x=13..20, y=hy+3..hy+9)
        rect(b, 13, hy + 3, 20, hy + 8, SKIN)
        rect(b, 14, hy + 8, 19, hy + 9, SKIN)
        # Dynamic spiky bangs + determined cute eyebrows!
        put(b, 13, hy + 3, hr); put(b, 15, hy + 3, hs); put(b, 16, hy + 3, hr); put(b, 19, hy + 3, hr)
        # Expressive sparkling action eyes ([SHINE, DARK] top + [eye_l, eye] bottom -> bold crisp gaze!)
        put(b, 14, hy + 4, SHINE);     put(b, 15, hy + 4, OUT_DARK)
        put(b, 14, hy + 5, h["eye_l"]); put(b, 15, hy + 5, h["eye"])
        put(b, 18, hy + 4, SHINE);     put(b, 19, hy + 4, OUT_DARK)
        put(b, 18, hy + 5, h["eye_l"]); put(b, 19, hy + 5, h["eye"])
        put(b, 13, hy + 6, BLUSH); put(b, 19, hy + 6, BLUSH)
    else:
        rect(b, 11, hy + 6, 19, hy + 9, hs)
        put(b, 20, hy + 5, SKIN)

    # Punchy roguelite headgear
    if h["headgear"] == "bow_navy":
        bx = 10 if not is_back else 17
        rect(b, bx, hy, bx + 3, hy + 2, body); put(b, bx + 1, hy + 1, GOLD_L)
    elif h["headgear"] == "beret":
        rect(b, 10, hy - 2, 19, hy + 1, WHITE_L); rect(b, 10, hy, 19, hy + 1, body); put(b, 15, hy - 1, GOLD_L)
    elif h["headgear"] == "ribbon_violet":
        put(b, 10, hy, acc); put(b, 10, hy - 1, GOLD_L); put(b, 19, hy, acc); put(b, 19, hy - 1, GOLD_L)
    elif h["headgear"] == "star_cap":
        rect(b, 10, hy - 2, 19, hy + 2, body); put(b, 15, hy - 2, GOLD_L); put(b, 12, hy, GOLD); put(b, 18, hy, GOLD)

    return apply_outline(b, OUT_DARK)


CONCEPTS = [
    {
        "id": "A", "slug": "A_sephiria_kemono",
        "title": "A. 세피리아 수인 마스코트형",
        "en": "Sephiria Plush Kemono Mascot",
        "size": 24, "eq_size": 44, "foot_y": 21, "eq_body": (10, 14), "eq_center": (22, 30), "eq_foot": 35,
        "off_key": "off_24", "fn": draw_concept_A,
        "desc": "토끼·곰·여우·사막여우 귀 + 세피리아식 흰 눈반짝이! 압도적인 마스코트 매력과 최강 무기 대비",
    },
    {
        "id": "B", "slug": "B_mochi_bean_chibi",
        "title": "B. 말랑 둥근볼 반짝눈 빈 치비형",
        "en": "Squishy Mochi Bean Chibi",
        "size": 24, "eq_size": 44, "foot_y": 21, "eq_body": (10, 14), "eq_center": (22, 30), "eq_foot": 35,
        "off_key": "off_24", "fn": draw_concept_B,
        "desc": "인간 원형 유지 + 각진 박스 탈피! 둥근 모찌 얼굴·2×2 반짝 큰눈·더듬이 머리·미니 빈 몸통",
    },
    {
        "id": "C", "slug": "C_stylish_32px_hero",
        "title": "C. 세련된 32×32 JRPG 미니 영웅형",
        "en": "Crisp 32×32 Stylish Mini-Hero",
        "size": 32, "eq_size": 52, "foot_y": 29, "eq_body": (10, 14), "eq_center": (26, 36), "eq_foot": 43,
        "off_key": "off_32", "fn": draw_concept_C,
        "desc": "해상도 한 단계 확장(32×32)! 입체 머릿결·2×3 보석눈·레이어드 복장·손/부츠 디테일과 높은 미형도",
    },
    {
        "id": "D", "slug": "D_storybook_cloak_toy",
        "title": "D. 동화풍 큰 망토/스카프 인형형",
        "en": "Cozy Storybook Bell-Cloak Toy",
        "size": 24, "eq_size": 44, "foot_y": 21, "eq_body": (10, 14), "eq_center": (22, 30), "eq_foot": 35,
        "off_key": "off_24", "fn": draw_concept_D,
        "desc": "튀닉/동화 피규어 감성! A라인 종형 망토·큼직한 목도리/모자 실루엣·따뜻한 코코아 외곽선·큰 인형눈",
    },
    {
        "id": "E", "slug": "E_roguelite_pop_chibi",
        "title": "E. 로그라이트 톡톡 팝 치비형",
        "en": "Spunky Action-Roguelite Pop-Chibi",
        "size": 28, "eq_size": 48, "foot_y": 25, "eq_body": (10, 14), "eq_center": (24, 33), "eq_foot": 39,
        "off_key": "off_28", "fn": draw_concept_E,
        "desc": "스컬/던그리드 액션 감성(28×28)! 전방 전투 기울임 포즈·바람에 휘날리는 머리카락/머플러·생동감 눈빛",
    },
]


def render_dir(c_spec: dict, hero: dict, dk: str, head_dy=0, body_dy=0, walk_step=None) -> Image.Image:
    is_back = dk in ("back_left", "back_right")
    arr = c_spec["fn"](hero, is_back=is_back, head_dy=head_dy, body_dy=body_dy, walk_step=walk_step)
    if dk in ("front_left", "back_left"):
        arr = arr[:, ::-1, :].copy()
    return Image.fromarray(arr, "RGBA")


def composite_weapon(c_spec: dict, hero: dict, body_im: Image.Image, dk: str, dy=0) -> Image.Image:
    eq_sz = c_spec["eq_size"]
    canvas = Image.new("RGBA", (eq_sz, eq_sz), (0, 0, 0, 0))
    bx, by = c_spec["eq_body"]
    cx, cy = c_spec["eq_center"]
    facing_right = dk in ("front_right", "back_right")
    is_back = dk in ("back_left", "back_right")

    main_im = Image.open(WEAP_NAT / hero["weap_main"]).convert("RGBA")
    off_im = Image.open(WEAP_NAT / hero["weap_off"]).convert("RGBA") if hero["weap_off"] else None
    m_off, o_off = hero[c_spec["off_key"]]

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
        if hero["main_behind"]:
            canvas.alpha_composite(body_im, (bx, by))
            canvas.alpha_composite(m_use, (mx, my))
        else:
            if o_use is not None:
                canvas.alpha_composite(o_use, (ox, oy))
            canvas.alpha_composite(m_use, (mx, my))
            canvas.alpha_composite(body_im, (bx, by))
    else:
        if o_use is not None and not hero["off_front"]:
            canvas.alpha_composite(o_use, (ox, oy))
        if hero["main_behind"]:
            canvas.alpha_composite(m_use, (mx, my))
        canvas.alpha_composite(body_im, (bx, by))
        if o_use is not None and hero["off_front"]:
            canvas.alpha_composite(o_use, (ox, oy))
        if not hero["main_behind"]:
            canvas.alpha_composite(m_use, (mx, my))

    return canvas


def png_b64(im: Image.Image) -> str:
    buf = io.BytesIO()
    im.save(buf, format="PNG")
    return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode("ascii")


def build_mini_stage(c_spec: dict, eq_map: dict[str, dict[str, list[Image.Image]]], fi: int = 0) -> Image.Image:
    """Render a roomy Sephiria grass & dirt mini-plaza showing all 4 heroes equipped with clean breathing room."""
    sw, sh = 212, 64
    bg = np.zeros((sh, sw, 4), dtype=np.uint8)
    GRASS_D, GRASS_M = (74, 108, 66, 255), (94, 132, 78, 255)
    DIRT_M = (124, 90, 56, 255)
    bg[:, :] = GRASS_D
    rng = np.random.default_rng(101)
    for _ in range(105):
        bg[int(rng.integers(0, sh)), int(rng.integers(0, sw))] = GRASS_M
    bg[16:54, 8:sw - 8] = DIRT_M
    for x in range(10, sw - 10, 3):
        dy = (x * 7) % 3
        bg[15:17 + dy, x:x + 2] = GRASS_M
        bg[52 - dy:55, x:x + 2] = GRASS_M
    for fx, fy in [(10, 7), (198, 9), (16, 59), (192, 58)]:
        bg[fy, fx] = GOLD_L
        for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
            bg[fy + dy, fx + dx] = WHITE_L

    frame = Image.fromarray(bg, "RGBA")
    dr = ImageDraw.Draw(frame)
    xs = [30, 80, 130, 182]
    dks = ["front_right", "front_right", "front_left", "front_left"]
    foot_y = 45
    eq_sz = c_spec["eq_size"]
    eq_foot = c_spec["eq_foot"]
    for h, cx, dk in zip(HEROES, xs, dks):
        dr.ellipse([cx - 6, foot_y - 2, cx + 6, foot_y + 1], fill=(86, 60, 36, 255))
        sp = eq_map[h["slug"]][dk][fi]
        frame.alpha_composite(sp, (cx - eq_sz // 2, foot_y - eq_foot))
    return frame


def main():
    if OUT_ROOT.exists():
        shutil.rmtree(OUT_ROOT)
    OUT_ROOT.mkdir(parents=True, exist_ok=True)

    BOUNCE_4F = [(0, 0), (-1, -1), (0, 0), (1, 0)]
    results = []

    for c_spec in CONCEPTS:
        cdir = OUT_ROOT / c_spec["slug"]
        cdir.mkdir(parents=True, exist_ok=True)
        unarmed_idle, unarmed_walk = {}, {}
        equipped_idle, equipped_walk = {}, {}
        for h in HEROES:
            slug = h["slug"]
            unarmed_idle[slug], unarmed_walk[slug] = {}, {}
            equipped_idle[slug], equipped_walk[slug] = {}, {}
            for dk, _ in DIRS:
                ui, uw, ei, ew = [], [], [], []
                for fi, (hdy, bdy) in enumerate(BOUNCE_4F):
                    im = render_dir(c_spec, h, dk, head_dy=hdy, body_dy=bdy, walk_step=None)
                    eim = composite_weapon(c_spec, h, im, dk, dy=bdy)
                    ui.append(im); ei.append(eim)
                    if fi == 0:
                        im.save(cdir / f"{slug}_{dk}_unarmed.png")
                        eim.save(cdir / f"{slug}_{dk}_equipped.png")
                for wi in range(4):
                    wim = render_dir(c_spec, h, dk, walk_step=wi)
                    weim = composite_weapon(c_spec, h, wim, dk, dy=(-1 if wi in (1, 3) else 0))
                    uw.append(wim); ew.append(weim)
                unarmed_idle[slug][dk] = ui
                unarmed_walk[slug][dk] = uw
                equipped_idle[slug][dk] = ei
                equipped_walk[slug][dk] = ew

        stage = build_mini_stage(c_spec, equipped_idle, fi=0)
        stage.resize((stage.width * 3, stage.height * 3), Image.Resampling.NEAREST).convert("RGB").save(
            cdir / f"Preview_{c_spec['slug']}_Stage.png"
        )
        results.append({
            "spec": c_spec,
            "ui": unarmed_idle, "uw": unarmed_walk,
            "ei": equipped_idle, "ew": equipped_walk,
            "stage": stage,
        })
        print(f"Built Concept {c_spec['id']}: {c_spec['title']} ({c_spec['size']}x{c_spec['size']})")

    # --------------------------------------------------------------------------
    # MASTER SIDE-BY-SIDE 5-CONCEPT COMPARISON POSTER PNG
    # --------------------------------------------------------------------------
    f_title = load_font(22, bold=True)
    f_sub   = load_font(13, bold=False)
    f_ctit  = load_font(16, bold=True)
    f_cdesc = load_font(12, bold=False)
    f_lbl   = load_font(11, bold=False)

    W = 1200
    row_h = 224
    H = 78 + 5 * (row_h + 12) + 16
    poster = Image.new("RGBA", (W, H), (20, 26, 24, 255))
    dr = ImageDraw.Draw(poster)
    dr.text((18, 14), "ASTELLA · 캐릭터 매력도 강화 5가지 컨셉 시안 비교판 (A ~ E)", fill=(246, 218, 134, 255), font=f_title)
    dr.text((18, 44), "왼쪽: 비무장 캐릭터 본체 클로즈업 4인(수호·망치·쌍검·성운)  |  오른쪽: 세피리아 광장 별도 무기 장착 인게임 실감 비교", fill=(166, 204, 166, 255), font=f_sub)

    for idx, res in enumerate(results):
        sp = res["spec"]
        y0 = 76 + idx * (row_h + 12)
        dr.rounded_rectangle([16, y0, W - 16, y0 + row_h], radius=12, fill=(30, 38, 34, 255), outline=(78, 106, 80, 255))
        dr.rounded_rectangle([28, y0 + 10, 56, y0 + 34], radius=6, fill=(242, 200, 92, 255))
        dr.text((37, y0 + 12), sp["id"], fill=(24, 18, 32, 255), font=f_ctit)
        dr.text((66, y0 + 11), f"{sp['title']}  ({sp['size']}×{sp['size']})", fill=(248, 244, 234, 255), font=f_ctit)
        dr.text((66, y0 + 35), sp["desc"], fill=(176, 206, 174, 255), font=f_cdesc)

        # Left 4 unarmed close-up boxes (uniform ~112px height visual presentation!)
        scale = 4 if sp["size"] == 24 else (4 if sp["size"] == 28 else 3)
        for hi, h in enumerate(HEROES):
            bx = 28 + hi * 124
            by = y0 + 62
            dr.rounded_rectangle([bx, by, bx + 114, by + 148], radius=8, fill=(96, 74, 48, 255), outline=(132, 104, 68, 255))
            dr.ellipse([bx + 32, by + 112, bx + 82, by + 122], fill=(72, 52, 34, 255))
            im = res["ui"][h["slug"]]["front_right"][0]
            im_s = im.resize((im.width * scale, im.height * scale), Image.Resampling.NEAREST)
            # Align feet consistently onto shadow line (by + 118)!
            foot_px = sp["foot_y"] * scale
            poster.alpha_composite(im_s, (bx + (114 - im_s.width) // 2, by + 118 - foot_px))
            dr.text((bx + 6, by + 128), f"{h['num']} {h['ko']}", fill=(246, 236, 212, 255), font=f_lbl)

        # Right: Sephiria in-game equipped stage (212x64 scaled 3x -> 636x150 crop!)
        st_x, st_y = 534, y0 + 60
        st_crop = res["stage"].crop((0, 6, 212, 56)).resize((636, 150), Image.Resampling.NEAREST)
        poster.alpha_composite(st_crop, (st_x, st_y))
        dr.rounded_rectangle([st_x, st_y, st_x + 636, st_y + 150], radius=8, outline=(108, 148, 96, 255), width=2)
        dr.text((st_x + 8, st_y + 5), "무기 장착 인게임 실감 (FR · FL)", fill=(236, 248, 228, 255), font=f_lbl)

    out_poster = OUT_ROOT / "Preview-5Concepts-Comparison.png"
    poster.convert("RGB").save(out_poster)
    print("Saved 5-Concept Master Comparison Poster:", out_poster)

    # --------------------------------------------------------------------------
    # INTERACTIVE HTML COMPARISON VIEWER (Idle/Walk + Equipped ON/OFF + 4-Dir!)
    # --------------------------------------------------------------------------
    payload = []
    for res in results:
        sp = res["spec"]
        hlist = []
        for h in HEROES:
            slug = h["slug"]
            hlist.append({
                "num": h["num"], "slug": slug, "ko": h["ko"],
                "ui": {dk: [png_b64(im) for im in res["ui"][slug][dk]] for dk, _ in DIRS},
                "uw": {dk: [png_b64(im) for im in res["uw"][slug][dk]] for dk, _ in DIRS},
                "ei": {dk: [png_b64(im) for im in res["ei"][slug][dk]] for dk, _ in DIRS},
                "ew": {dk: [png_b64(im) for im in res["ew"][slug][dk]] for dk, _ in DIRS},
            })
        payload.append({
            "id": sp["id"], "title": sp["title"], "en": sp["en"], "desc": sp["desc"],
            "size": sp["size"], "eqSize": sp["eq_size"], "heroes": hlist,
        })

    html = f"""<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=920" />
<title>Astella · 캐릭터 매력도 5가지 컨셉 시안 비교 (A~E)</title>
<style>
  * {{ box-sizing: border-box; }}
  body {{ width: 900px; margin: 0 auto; padding: 16px 12px 40px; background: #161d19; color: #f3efe4; font-family: 'Malgun Gothic', 'Apple SD Gothic Neo', sans-serif; }}
  h1 {{ margin: 0 0 6px; font-size: 20px; color: #f4d37c; }}
  .sub {{ font-size: 12.5px; color: #a7c5a3; margin-bottom: 12px; }}
  .bar {{ display: flex; flex-wrap: wrap; gap: 7px; align-items: center; background: #222d26; border: 1px solid #425c45; border-radius: 10px; padding: 9px 11px; margin-bottom: 14px; }}
  .bar button {{ background: #2f4034; color: #f3efe4; border: 1px solid #557658; border-radius: 7px; padding: 6px 10px; font-size: 12.5px; cursor: pointer; }}
  .bar button.active {{ background: #e8be5a; color: #1d1724; font-weight: 700; border-color: #ffe399; }}
  .sep {{ width: 1px; height: 22px; background: #46624a; margin: 0 2px; }}
  .ccard {{ background: #202a24; border: 1px solid #425e46; border-radius: 12px; padding: 12px; margin-bottom: 14px; }}
  .chd {{ display: flex; align-items: center; gap: 8px; margin-bottom: 4px; }}
  .badge {{ background: #e8be5a; color: #1d1724; font-weight: 800; font-size: 13px; padding: 2px 8px; border-radius: 6px; }}
  .ctit {{ font-size: 15.5px; font-weight: 700; }}
  .csize {{ font-size: 11.5px; color: #9ec09c; margin-left: auto; }}
  .cdesc {{ font-size: 12px; color: #bdd4ba; margin-bottom: 10px; }}
  .hgrid {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 8px; }}
  .hcell {{ background: #6f5235; border: 1px solid #8a6946; border-radius: 8px; padding: 8px 4px 6px; text-align: center; }}
  .hcell img {{ image-rendering: pixelated; image-rendering: crisp-edges; display: block; margin: 0 auto; }}
  .hlbl {{ font-size: 11px; color: #f4e6cc; margin-top: 4px; font-weight: 700; }}
</style>
</head>
<body>
  <h1>ASTELLA · 캐릭터 매력도 5가지 컨셉 시안 비교 (A ~ E)</h1>
  <div class="sub">각 컨셉의 대각 4방향 · 걷기/대기 애니메이션 · 무기 장착 ON/OFF를 실시간으로 비교해 마음에 드는 방향을 고르세요.</div>
  <div class="bar">
    <button class="ebtn active" data-eq="1">⚔️ 무기 장착 ON</button>
    <button class="ebtn" data-eq="0">🧍 비무장 본체만</button>
    <div class="sep"></div>
    <button class="mbtn active" data-m="walk">🚶 걷기 (4F)</button>
    <button class="mbtn" data-m="idle">🧍 대기 (4F)</button>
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
const CONCEPTS = {json.dumps(payload, ensure_ascii=False)};
let equipped = true;
let mode = "walk";
let curDir = "front_right";
let playing = true;
let frameIdx = 0;

const root = document.getElementById("root");
const refs = [];
for (const c of CONCEPTS) {{
  const card = document.createElement("div");
  card.className = "ccard";
  card.innerHTML = `<div class="chd"><span class="badge">${{c.id}}</span><span class="ctit">${{c.title}}</span><span class="csize">${{c.en}} · ${{c.size}}×${{c.size}}</span></div><div class="cdesc">${{c.desc}}</div><div class="hgrid"></div>`;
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
    refs.push({{ el: im, c, h }});
  }}
  root.appendChild(card);
}}

function refresh() {{
  const key = (equipped ? "e" : "u") + (mode === "walk" ? "w" : "i");
  for (const r of refs) {{
    const px = equipped ? Math.min(r.c.eqSize * 3, 144) : Math.min(r.c.size * 4, 128);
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
    print("Saved 5-Concept Interactive HTML Viewer:", OUT_ROOT / "index.html")


if __name__ == "__main__":
    main()
