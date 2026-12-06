"""
Build 5 BRAND-NEW Iconic, High-Charm Character Concepts (V2 · D-Evolved, 1~5) for Astella Sephiria-style pixel art.
Completely discards tall boxy doll proportions and noisy tiny anime faces!
Instead, applies true indie-masterpiece tiny-sprite principles (Sephiria uploaded_media_0, Vivi FF9, Hollow Knight,
Tunic, Zelda Minish Cap, Meta Knight / Shovel Knight):
  - Squat, chunky 1:1 / wide A-line silhouettes (~11-13px wide x 11-13px tall!)
  - Huge iconic silhouette hooks (wide-brim hats, deep hoods, glowing eyes, plush giant scarves, fluttering helm crests)
  - Ultra-clean, uncluttered eyes (crisp 1x2 dark eyes OR luminous glowing gem eyes — ZERO muddy 4-color noise!)
  - Cozy sunlit-top + rich plum-cocoa shading so separate high-contrast weapons pop effortlessly!

5 Concepts:
  1. 세피리아 스쿼트 모험가 (Sephiria Squat Adventurer — direct study of uploaded_media_0!)
  2. 섀도우 후드 & 빛나는 눈 (Shadow-Hood Glowing Eyes — Vivi / Hollow Knight / Journey iconic charm!)
  3. 동화풍 둥근 볼 모자 요정 (Fairytale Plump Hat-Sprite — wide squishy Ghibli/Minish Cap cheeks + huge floppy hats!)
  4. 치비 투구·가면 히어로 (Plush Helm & Mask Hero — Meta Knight / Shovel Knight / Fox-Mask iconic crests!)
  5. D안 업그레이드: 거대 머플러 & 종형 망토 (Cozy Big-Scarf Bell-Cloak — chunky 1:1 evolution of user's favorite D!)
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

# Warm, cohesive storybook & Sephiria palettes
OUT_SEPH  = (34, 28, 46, 255)    # Sephiria slate-plum outline
OUT_WARM  = (44, 28, 38, 255)    # Warm cocoa-plum storybook outline
VOID_FACE = (26, 20, 38, 255)    # Deep velvety shadow hood interior (Concept 2)
VOID_SH   = (42, 34, 58, 255)    # Soft dark cheek shade under wide brim (Concept 1)

SHINE     = (255, 255, 255, 255)
SKIN_L    = (254, 232, 208, 255)
SKIN      = (244, 214, 186, 255)
SKIN_SH   = (208, 168, 144, 255)
SKIN_DIM  = (186, 174, 194, 255)  # Cool shadowed face tone under dark hat (exact uploaded_media_0 vibe!)
BLUSH     = (236, 148, 142, 255)
WHITE_L   = (244, 240, 236, 255)
WHITE     = (222, 218, 228, 255)
WHITE_S   = (166, 164, 186, 255)
GOLD_L    = (250, 224, 134, 255)
GOLD      = (222, 178, 84, 255)
GOLD_S    = (156, 114, 48, 255)
BOOT_D    = (64, 52, 72, 255)

HEROES = [
    {
        "num": "01", "slug": "01_guardian", "ko": "수호기사",
        "cloak_l": (72, 92, 148, 255), "cloak": (48, 62, 112, 255), "cloak_s": (30, 40, 76, 255),
        "hat_l": (240, 238, 244, 255), "hat": (60, 76, 128, 255), "hat_s": (36, 46, 86, 255),
        "scarf_l": (244, 102, 96, 255), "scarf": (206, 62, 72, 255), "scarf_s": (146, 38, 52, 255),
        "hair_l": (236, 238, 246, 255), "hair": (204, 208, 224, 255), "hair_s": (146, 152, 180, 255),
        "glow": (122, 226, 255, 255), "glow_l": (224, 252, 255, 255),
        "trim": GOLD_L, "trim_s": GOLD,
        "weap_main": "01_guardian_mainhand_equipped.png",
        "weap_off":  "01_guardian_offhand_equipped.png",
        "off_front": True, "main_behind": False,
        "m_off": [11, -2], "o_off": [-6, 2],
    },
    {
        "num": "03", "slug": "03_hammer_knight", "ko": "성전 망치 기사",
        "cloak_l": (242, 238, 234, 255), "cloak": (216, 212, 220, 255), "cloak_s": (152, 152, 174, 255),
        "hat_l": (248, 244, 238, 255), "hat": (224, 220, 228, 255), "hat_s": (52, 66, 112, 255),
        "scarf_l": (94, 134, 214, 255), "scarf": (52, 78, 146, 255), "scarf_s": (32, 48, 96, 255),
        "hair_l": (238, 232, 246, 255), "hair": (208, 200, 224, 255), "hair_s": (150, 142, 176, 255),
        "glow": (254, 214, 102, 255), "glow_l": (255, 248, 204, 255),
        "trim": GOLD_L, "trim_s": GOLD,
        "weap_main": "03_hammer_knight_mainhand_equipped.png",
        "weap_off":  None,
        "off_front": False, "main_behind": True,
        "m_off": [-2, -5], "o_off": None,
    },
    {
        "num": "07", "slug": "07_dual_blade", "ko": "쌍검 암살자",
        "cloak_l": (92, 76, 132, 255), "cloak": (62, 48, 96, 255), "cloak_s": (38, 28, 64, 255),
        "hat_l": (112, 92, 158, 255), "hat": (72, 56, 112, 255), "hat_s": (44, 34, 74, 255),
        "scarf_l": (214, 154, 250, 255), "scarf": (164, 102, 218, 255), "scarf_s": (106, 62, 156, 255),
        "hair_l": (234, 230, 246, 255), "hair": (202, 198, 222, 255), "hair_s": (140, 134, 172, 255),
        "glow": (222, 140, 255, 255), "glow_l": (248, 220, 255, 255),
        "trim": (206, 156, 246, 255), "trim_s": (136, 86, 188, 255),
        "weap_main": "07_dual_blade_mainhand_equipped.png",
        "weap_off":  "07_dual_blade_offhand_equipped.png",
        "off_front": False, "main_behind": False,
        "m_off": [10, -3], "o_off": [-9, -2],
    },
    {
        "num": "11", "slug": "11_nebula_mage", "ko": "성운술사",
        "cloak_l": (76, 84, 148, 255), "cloak": (48, 56, 108, 255), "cloak_s": (30, 34, 72, 255),
        "hat_l": (88, 96, 164, 255), "hat": (52, 60, 116, 255), "hat_s": (32, 36, 76, 255),
        "scarf_l": (224, 214, 246, 255), "scarf": (176, 164, 216, 255), "scarf_s": (122, 110, 166, 255),
        "hair_l": (156, 134, 212, 255), "hair": (88, 74, 144, 255), "hair_s": (52, 44, 96, 255),
        "glow": (132, 236, 255, 255), "glow_l": (236, 254, 255, 255),
        "trim": GOLD_L, "trim_s": GOLD,
        "weap_main": "11_nebula_mage_mainhand.png",
        "weap_off":  None,
        "off_front": False, "main_behind": False,
        "m_off": [13, -3], "o_off": None,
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


def apply_outline(buf: np.ndarray, out_col=OUT_SEPH) -> np.ndarray:
    fg = buf[:, :, 3] > 0
    out = buf.copy()
    nbr = np.zeros_like(fg)
    nbr[1:, :] |= fg[:-1, :]
    nbr[:-1, :] |= fg[1:, :]
    nbr[:, 1:] |= fg[:, :-1]
    nbr[:, :-1] |= fg[:, 1:]
    out[nbr & (~fg)] = out_col
    return out


def walk_step_vals(walk_step: int | None, head_dy=0, body_dy=0):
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


def draw_squat_feet(b: np.ndarray, fy: int, walk_step: int | None, col=BOOT_D):
    """Subtle tucked squat feet (1px peek under hem — exact Sephiria uploaded_media_0 charm!)."""
    if walk_step is None:
        rect(b, 9, fy, 11, fy + 1, col)
        rect(b, 13, fy, 15, fy + 1, col)
    elif walk_step == 0:
        rect(b, 8, fy, 10, fy + 1, col)
        rect(b, 14, fy, 16, fy + 1, col)
    elif walk_step == 2:
        rect(b, 9, fy, 11, fy + 1, col)
        rect(b, 15, fy, 17, fy + 1, col)
    else:
        rect(b, 10, fy - 1, 14, fy, col)


# ==============================================================================
# CONCEPT 1: 세피리아 오리지널 스쿼트 모험가 (Direct study of uploaded_media_0!)
# Ultra-squat 12x11 silhouette: wide dramatic hat/hood + 3px shadowed face + crisp 1x2 eyes + bold vivid scarf!
# ==============================================================================
def draw_v2_1(h: dict, is_back: bool, head_dy=0, body_dy=0, walk_step=None) -> np.ndarray:
    head_dy, body_dy, trail = walk_step_vals(walk_step, head_dy, body_dy)
    b = np.zeros((24, 24, 4), dtype=np.uint8)
    hy = 10 + head_dy   # SQUAT! Starts at y=10 (no tall forehead tower!)
    by = 16 + body_dy   # Compact 4px chunky cloak body (y=16..20!)
    fy = 20

    draw_squat_feet(b, fy, walk_step, h["cloak_s"])

    # Short chunky cloak body (x=8..16, y=by..by+4) — exact uploaded_media_0 squat block!
    rect(b, 8, by, 16, by + 4, h["cloak"])
    rect(b, 8, by + 1, 10, by + 4, h["cloak_s"])
    rect(b, 7 - trail, by + 2, 9, by + 4, h["cloak_s"])
    if not is_back:
        # BOLD vivid L-shaped hero scarf draping cleanly down front (exact uploaded_media_0 red-scarf magic!)
        rect(b, 10, by, 15, by + 1, h["scarf_l"])
        rect(b, 11, by + 1, 13, by + 4, h["scarf"])
        put(b, 11, by + 3, h["scarf_s"])
    else:
        rect(b, 8, by, 16, by + 3, h["cloak_l"])
        rect(b, 8, by + 2, 16, by + 3, h["scarf"])

    # Compact 3px-tall face tucked directly under wide hat brim (x=9..15, y=hy+3..hy+6)
    if not is_back:
        rect(b, 9, hy + 3, 16, hy + 6, SKIN_L if h["slug"] != "07_dual_blade" else SKIN_DIM)
        # Soft hat brim shadow cast across top of brow/cheeks!
        rect(b, 9, hy + 3, 10, hy + 6, SKIN_SH if h["slug"] != "07_dual_blade" else VOID_SH)
        # Ultra-clean crisp 1x2 dark eyes (x=11 and x=14 — ZERO pixel noise!)
        put(b, 11, hy + 3, OUT_SEPH); put(b, 11, hy + 4, OUT_SEPH)
        put(b, 14, hy + 3, OUT_SEPH); put(b, 14, hy + 4, OUT_SEPH)
        put(b, 10, hy + 5, BLUSH); put(b, 15, hy + 5, BLUSH)
    else:
        rect(b, 9, hy + 3, 16, hy + 6, h["hair_s"])
        rect(b, 10, hy + 3, 15, hy + 5, h["hair"])

    # HUGE WIDE ICONIC SEPHIRIA HEADGEAR (dominates silhouette with 12-14px width!)
    slug = h["slug"]
    if slug == "01_guardian":
        # Wide stylish adventurer cavalier hat with bold crimson band & bright ribbon!
        rect(b, 6, hy + 1, 18, hy + 3, h["hat"])
        rect(b, 7, hy + 1, 17, hy + 2, h["cloak_l"])
        rect(b, 8, hy - 2, 16, hy + 1, h["hat"])
        rect(b, 9, hy - 2, 15, hy - 1, h["cloak_l"])
        rect(b, 8, hy, 16, hy + 1, h["scarf_l"])  # vivid crimson hatband!
        put(b, 14, hy - 2, GOLD_L); put(b, 15, hy - 1, h["scarf_l"])  # bright hat feather/knot!
    elif slug == "03_hammer_knight":
        # Wide tilted puffy white crusade cap/beret with navy band & gold cross!
        rect(b, 6, hy, 17, hy + 3, h["hat"])
        rect(b, 7, hy - 2, 16, hy + 1, h["hat_l"])
        rect(b, 8, hy + 2, 16, hy + 3, h["hat_s"])
        rect(b, 12, hy - 1, 14, hy + 1, GOLD_L)
    elif slug == "07_dual_blade":
        # Wide sharp shadowed assassin hood-hat with violet ribbon wings!
        rect(b, 6, hy + 1, 18, hy + 3, h["hat"])
        rect(b, 7, hy - 1, 17, hy + 2, h["hat_l"])
        rect(b, 8, hy - 2, 15, hy, h["hat"])
        rect(b, 8, hy, 16, hy + 1, h["scarf_l"])
        put(b, 6, hy, h["scarf_l"]); put(b, 7, hy - 1, GOLD_L)
    else:
        # Wide sweeping starry astrologer brimmed witch hat!
        rect(b, 5, hy + 1, 19, hy + 3, h["hat"])
        rect(b, 7, hy - 1, 16, hy + 1, h["hat_l"])
        rect(b, 8, hy - 3, 14, hy - 1, h["hat"])
        rect(b, 7, hy - 4, 11, hy - 3, h["hat_l"])
        rect(b, 8, hy, 16, hy + 1, GOLD_L)
        put(b, 7, hy - 4, GOLD_L); put(b, 12, hy - 2, GOLD_L)

    return apply_outline(b, OUT_SEPH)


# ==============================================================================
# CONCEPT 2: 섀도우 후드 & 빛나는 눈 (Vivi FF9 / Hollow Knight / Journey iconic!)
# Deep mysterious shadowed face with 2 LUMINOUS GEM EYES + wide bell cloak + huge hood/hat!
# ==============================================================================
def draw_v2_2(h: dict, is_back: bool, head_dy=0, body_dy=0, walk_step=None) -> np.ndarray:
    head_dy, body_dy, trail = walk_step_vals(walk_step, head_dy, body_dy)
    b = np.zeros((24, 24, 4), dtype=np.uint8)
    hy = 9 + head_dy
    by = 15 + body_dy
    fy = 20

    draw_squat_feet(b, fy, walk_step, BOOT_D)

    # Sweeping wide A-line bell travel cloak (flares gracefully 7px -> 12px!)
    rect(b, 8, by, 16, by + 2, h["cloak"])
    rect(b, 7, by + 2, 17, by + 4, h["cloak"])
    rect(b, 6 - trail, by + 3, 18, by + 5, h["cloak"])
    rect(b, 6 - trail, by + 2, 9, by + 5, h["cloak_s"])
    rect(b, 14, by + 1, 16, by + 4, h["cloak_l"])  # sunlit front cloak fold!
    rect(b, 6 - trail, by + 4, 18, by + 5, h["trim_s"])
    rect(b, 11, by + 4, 17, by + 5, h["trim"])
    if not is_back:
        # Cozy draped collar/mantle framing the dark hood face!
        rect(b, 8, by, 16, by + 2, h["scarf"])
        rect(b, 10, by, 15, by + 1, h["scarf_l"])
        put(b, 12, by + 1, GOLD_L)
    else:
        rect(b, 7, by, 17, by + 3, h["scarf"])
        rect(b, 7, by + 2, 17, by + 3, h["trim"])

    # Deep mysterious rounded hood dome (x=7..17, y=hy..hy+7)
    rect(b, 8, hy, 16, hy + 1, h["hat_l"])
    rect(b, 7, hy + 1, 17, hy + 7, h["hat"])
    rect(b, 7, hy + 2, 9, hy + 7, h["hat_s"])
    rect(b, 10, hy + 1, 15, hy + 2, h["hat_l"])

    if not is_back:
        # Velvety pitch-dark shadowed face interior + TWO LUMINOUS GLOWING GEM EYES!
        rect(b, 9, hy + 2, 16, hy + 6, VOID_FACE)
        rect(b, 10, hy + 6, 15, hy + 7, VOID_FACE)
        # Iconic glowing eyes (1x2 vertical luminous almond glow — Vivi / Hollow Knight magic!)
        put(b, 11, hy + 3, h["glow_l"]); put(b, 11, hy + 4, h["glow"])
        put(b, 14, hy + 3, h["glow_l"]); put(b, 14, hy + 4, h["glow"])
    else:
        # Pointed cozy hood tail draping cleanly down back!
        rect(b, 8, hy + 4, 16, hy + 7, h["hat_s"])
        rect(b, 9, hy + 6, 15, by + 2, h["hat"])

    # Iconic class silhouette crown/brim on top of hood!
    slug = h["slug"]
    if slug == "01_guardian":
        # Golden halo-wing crest + bold ribbon ears!
        put(b, 7, hy, GOLD_L); put(b, 6, hy - 1, GOLD_L); put(b, 6, hy - 2, WHITE_L)
        put(b, 16, hy, GOLD_L); put(b, 17, hy - 1, GOLD_L); put(b, 17, hy - 2, WHITE_L)
        rect(b, 10, hy - 1, 14, hy + 1, h["scarf_l"])
    elif slug == "03_hammer_knight":
        # Tall puffy crusade hood-beret with golden Templar cross!
        rect(b, 7, hy - 2, 16, hy + 1, WHITE_L); rect(b, 8, hy, 16, hy + 1, h["hat_s"])
        put(b, 12, hy - 2, GOLD_L); put(b, 12, hy - 1, GOLD); put(b, 11, hy - 1, GOLD_L); put(b, 13, hy - 1, GOLD)
    elif slug == "07_dual_blade":
        # Pointed dark cat-eared assassin hood (super cute & deadly!)
        rect(b, 7, hy - 2, 10, hy + 1, h["hat"]); put(b, 8, hy - 2, h["hat_l"]); put(b, 8, hy - 1, h["scarf_l"])
        rect(b, 14, hy - 2, 17, hy + 1, h["hat"]); put(b, 15, hy - 2, h["hat_l"]); put(b, 15, hy - 1, h["scarf_l"])
    else:
        # Sweeping crooked midnight wizard hat brim + hanging gold star!
        rect(b, 5, hy + 1, 19, hy + 2, h["hat"])
        rect(b, 8, hy - 2, 15, hy + 1, h["hat_l"])
        rect(b, 9, hy - 4, 13, hy - 2, h["hat"])
        put(b, 8, hy - 4, GOLD_L); put(b, 7, hy - 3, SHINE)

    return apply_outline(b, OUT_SEPH)


# ==============================================================================
# CONCEPT 3: 동화풍 둥근 볼 모자 요정 (Ghibli / Zelda Minish Cap / Sanrio-plump!)
# Wide squishy horizontal oval face + widely-spaced clean dot eyes + huge floppy hat + flared poncho!
# ==============================================================================
def draw_v2_3(h: dict, is_back: bool, head_dy=0, body_dy=0, walk_step=None) -> np.ndarray:
    head_dy, body_dy, trail = walk_step_vals(walk_step, head_dy, body_dy)
    b = np.zeros((24, 24, 4), dtype=np.uint8)
    hy = 9 + head_dy
    by = 16 + body_dy
    fy = 20

    draw_squat_feet(b, fy, walk_step, BOOT_D)

    # Cozy flared bell-poncho (flares wide 8px -> 12px with cute scallop hem & gold buttons!)
    rect(b, 8, by, 16, by + 2, h["cloak"])
    rect(b, 7 - trail, by + 2, 17, by + 4, h["cloak"])
    rect(b, 7 - trail, by + 1, 9, by + 4, h["cloak_s"])
    rect(b, 7 - trail, by + 3, 17, by + 4, h["trim"])
    if not is_back:
        # Cute scalloped white/scarf Peter-Pan collar + central gold button!
        rect(b, 9, by, 15, by + 1, WHITE_L if h["slug"] != "07_dual_blade" else h["scarf_l"])
        put(b, 12, by + 1, GOLD_L); put(b, 12, by + 2, GOLD)
    else:
        rect(b, 8, by, 16, by + 2, h["scarf"])

    # WIDE SQUISHY HORIZONTAL OVAL HEAD (11px wide x 6px tall -> irresistible plump mochi fairy!)
    rect(b, 8, hy + 1, 16, hy + 7, h["hair"])
    rect(b, 7, hy + 2, 17, hy + 6, h["hair"])
    rect(b, 7, hy + 3, 9, hy + 6, h["hair_s"])
    if not is_back:
        # Plump warm sunlit cheeks (wide 8px face: x=9..17, y=hy+2..hy+6!)
        rect(b, 9, hy + 2, 17, hy + 6, SKIN_L)
        rect(b, 10, hy + 6, 16, hy + 7, SKIN)
        # Soft curved bangs framing only the top edge (zero face clutter!)
        put(b, 9, hy + 2, h["hair"]); put(b, 13, hy + 2, h["hair"]); put(b, 16, hy + 2, h["hair"])
        # WIDELY-SPACED ADORABLE CLEAN DOT EYES (x=10 and x=15 -> 4px soft warm cheek bridge between!)
        # Classic Ghibli / Sanrio / Zelda fairy appeal: simple clean dark 1x2 dots + rosy wide cheeks!
        put(b, 10, hy + 3, OUT_WARM); put(b, 10, hy + 4, OUT_WARM)
        put(b, 15, hy + 3, OUT_WARM); put(b, 15, hy + 4, OUT_WARM)
        put(b, 9, hy + 5, BLUSH); put(b, 16, hy + 5, BLUSH)
    else:
        rect(b, 8, hy + 4, 16, hy + 7, h["hair_s"])
        put(b, 16, hy + 4, SKIN)

    # HUGE FLOPPY FAIRYTALE HATS & BONNETS!
    slug = h["slug"]
    if slug == "01_guardian":
        # Big cozy wide-brim blue adventurer cap with oversized red-gold side bow!
        rect(b, 6, hy, 18, hy + 2, h["hat"])
        rect(b, 7, hy - 2, 17, hy + 1, h["cloak_l"])
        rect(b, 6, hy - 1, 10, hy + 2, h["scarf_l"]); put(b, 8, hy, GOLD_L); put(b, 6, hy + 1, h["scarf"])
    elif slug == "03_hammer_knight":
        # Oversized fluffy white cloud-beret flopping gently to the left!
        rect(b, 5, hy - 2, 16, hy + 2, WHITE_L); rect(b, 7, hy - 3, 15, hy - 1, WHITE_L)
        rect(b, 7, hy + 1, 16, hy + 2, h["hat_s"]); put(b, 12, hy - 1, GOLD_L); put(b, 13, hy - 1, GOLD)
    elif slug == "07_dual_blade":
        # Cute oversized floppy violet cat-ear hood wrapping plump face!
        rect(b, 6, hy - 1, 17, hy + 2, h["hat_l"]); rect(b, 7, hy - 3, 10, hy, h["hat"]); rect(b, 14, hy - 3, 17, hy, h["hat"])
        put(b, 8, hy - 2, h["scarf_l"]); put(b, 15, hy - 2, h["scarf_l"])
    else:
        # Giant whimsical drooping starry mushroom/witch hat!
        rect(b, 5, hy, 19, hy + 2, h["hat"])
        rect(b, 6, hy - 2, 16, hy + 1, h["hat_l"])
        rect(b, 8, hy - 4, 14, hy - 2, h["hat"])
        put(b, 6, hy - 3, GOLD_L); put(b, 11, hy - 1, GOLD_L); put(b, 14, hy, GOLD_L)

    return apply_outline(b, OUT_WARM)


# ==============================================================================
# CONCEPT 4: 치비 투구·가면 히어로 (Meta Knight / Shovel Knight / Soul Knight!)
# Adorable round armored helm / fox-mask / crescent-visor + fluttering plume/crest + wide cape!
# ==============================================================================
def draw_v2_4(h: dict, is_back: bool, head_dy=0, body_dy=0, walk_step=None) -> np.ndarray:
    head_dy, body_dy, trail = walk_step_vals(walk_step, head_dy, body_dy)
    b = np.zeros((24, 24, 4), dtype=np.uint8)
    hy = 9 + head_dy
    by = 16 + body_dy
    fy = 20

    draw_squat_feet(b, fy, walk_step, BOOT_D)

    # Bold fluttering hero cape tail streaming behind!
    rect(b, 5 - trail, by, 10, by + 4, h["scarf"])
    put(b, 4 - trail, by + 2, h["scarf_l"]); put(b, 5 - trail, by + 3, h["scarf_s"])

    # Chunky wide armored torso/mantle (x=8..16, y=by..by+4)
    rect(b, 8, by, 16, by + 4, h["cloak"])
    rect(b, 8, by + 1, 10, by + 4, h["cloak_s"])
    rect(b, 8, by + 3, 16, by + 4, h["trim"])
    if not is_back:
        rect(b, 9, by, 16, by + 2, WHITE_L if h["slug"] != "07_dual_blade" else h["scarf"])
        put(b, 12, by + 1, GOLD_L); put(b, 13, by + 1, GOLD)
    else:
        rect(b, 8, by, 16, by + 4, h["scarf"])
        rect(b, 8, by + 3, 16, by + 4, GOLD)

    # ICONIC ROUND CHUNKY HELM / MASK / VISOR HEAD (10x7 round sphere -> Meta Knight / Soul Knight charm!)
    slug = h["slug"]
    if slug == "01_guardian":
        # Cute glossy silver-white Paladin Round Helm with sweeping crimson plume & glowing blue visor eyes!
        rect(b, 8, hy, 16, hy + 7, WHITE); rect(b, 7, hy + 1, 17, hy + 6, WHITE)
        rect(b, 9, hy, 15, hy + 2, WHITE_L); rect(b, 7, hy + 3, 9, hy + 6, WHITE_S)
        # Golden wing ear-crests + huge fluttering crimson plume!
        rect(b, 6, hy - 2, 11, hy, h["scarf_l"]); put(b, 5 - trail, hy - 1, h["scarf"]); put(b, 11, hy - 1, GOLD_L)
        put(b, 7, hy + 2, GOLD_L); put(b, 6, hy + 1, GOLD_L)
        if not is_back:
            rect(b, 10, hy + 2, 16, hy + 5, VOID_FACE)
            put(b, 11, hy + 3, h["glow_l"]); put(b, 11, hy + 4, h["glow"])
            put(b, 14, hy + 3, h["glow_l"]); put(b, 14, hy + 4, h["glow"])
            put(b, 13, hy + 1, GOLD_L)
    elif slug == "03_hammer_knight":
        # Chunky White-Gold Templar Greathelm with vertical gold cross-visor & navy feather crest!
        rect(b, 8, hy, 16, hy + 7, WHITE); rect(b, 7, hy + 1, 17, hy + 6, WHITE)
        rect(b, 9, hy, 15, hy + 2, WHITE_L); rect(b, 7, hy + 3, 9, hy + 6, WHITE_S)
        rect(b, 7, hy - 2, 13, hy, h["scarf_l"]); put(b, 6 - trail, hy - 1, h["scarf"])
        if not is_back:
            rect(b, 10, hy + 2, 16, hy + 5, VOID_FACE)
            rect(b, 12, hy + 1, 14, hy + 6, GOLD_L)  # iconic vertical T-cross bar!
            put(b, 11, hy + 3, h["glow_l"]); put(b, 14, hy + 3, h["glow_l"])
    elif slug == "07_dual_blade":
        # Sleek Violet Ninja Hood + Cute White Kitsune/Fox Half-Mask!
        rect(b, 8, hy, 16, hy + 7, h["hat"]); rect(b, 7, hy + 1, 17, hy + 6, h["hat"])
        rect(b, 7, hy - 2, 10, hy + 1, WHITE_L); put(b, 8, hy - 1, h["scarf_l"])  # fox mask ears!
        rect(b, 14, hy - 2, 17, hy + 1, WHITE_L); put(b, 15, hy - 1, h["scarf_l"])
        if not is_back:
            rect(b, 10, hy + 1, 16, hy + 6, WHITE_L)
            put(b, 11, hy + 3, OUT_SEPH); put(b, 11, hy + 4, h["glow"])
            put(b, 14, hy + 3, OUT_SEPH); put(b, 14, hy + 4, h["glow"])
            put(b, 10, hy + 5, h["scarf_l"]); put(b, 15, hy + 5, h["scarf_l"])  # kitsune cheek markings!
    else:
        # Cosmic Midnight Hood + Golden Crescent-Moon Porcelain Mask & Starry Crown!
        rect(b, 8, hy, 16, hy + 7, h["hat"]); rect(b, 7, hy + 1, 17, hy + 6, h["hat"])
        rect(b, 8, hy - 2, 15, hy, h["hat_l"]); put(b, 12, hy - 3, GOLD_L); put(b, 11, hy - 2, GOLD_L); put(b, 13, hy - 2, GOLD)
        if not is_back:
            rect(b, 10, hy + 2, 16, hy + 6, WHITE_L)
            rect(b, 10, hy + 2, 16, hy + 3, GOLD_L)  # golden brow circlet!
            put(b, 11, hy + 3, OUT_SEPH); put(b, 11, hy + 4, h["glow"])
            put(b, 14, hy + 3, OUT_SEPH); put(b, 14, hy + 4, h["glow"])
            put(b, 12, hy + 2, SHINE); put(b, 13, hy + 2, GOLD_L)

    return apply_outline(b, OUT_SEPH)


# ==============================================================================
# CONCEPT 5: D안 정통 업그레이드 — 거대 머플러 & 종형 망토 (Cozy Big-Scarf Bell-Cloak!)
# Takes user's favorite D from round 1 and fixes its proportions: chunky 1:1 squat ratio,
# HUGE plush muffler wrapping lower chin + waving scarf tail + super-clean dark dot eyes + warm sunlit shading!
# ==============================================================================
def draw_v2_5(h: dict, is_back: bool, head_dy=0, body_dy=0, walk_step=None) -> np.ndarray:
    head_dy, body_dy, trail = walk_step_vals(walk_step, head_dy, body_dy)
    b = np.zeros((24, 24, 4), dtype=np.uint8)
    hy = 9 + head_dy    # 2px shorter & chunkier than Round-1 D!
    by = 15 + body_dy   # Wide sweeping bell-cloak body!
    fy = 20

    draw_squat_feet(b, fy, walk_step, BOOT_D)

    # Waving plush muffler tail streaming warmly out back-left!
    rect(b, 5 - trail, by, 9, by + 2, h["scarf"])
    put(b, 4 - trail, by + 1, h["scarf_l"]); put(b, 5 - trail, by + 2, h["scarf_s"])

    # Wide A-line fairytale bell cloak (8px -> 12px!) with rich warm sunlit highlights
    rect(b, 8, by, 16, by + 2, h["cloak"])
    rect(b, 7, by + 2, 17, by + 4, h["cloak"])
    rect(b, 6 - trail, by + 3, 18, by + 5, h["cloak"])
    rect(b, 6 - trail, by + 2, 9, by + 5, h["cloak_s"])
    rect(b, 14, by + 2, 17, by + 4, h["cloak_l"])
    rect(b, 6 - trail, by + 4, 18, by + 5, h["trim_s"])
    rect(b, 10, by + 4, 17, by + 5, h["trim"])

    # HUGE PLUSH WRAPPED MUFFLER / SCARF hugging chin (2px tall, wide 10px!)
    rect(b, 7, by, 17, by + 2, h["scarf"])
    rect(b, 9, by, 16, by + 1, h["scarf_l"])
    rect(b, 7, by + 1, 9, by + 2, h["scarf_s"])
    if not is_back:
        put(b, 13, by + 2, h["scarf_l"]); put(b, 14, by + 2, h["scarf"])
        put(b, 13, by + 3, h["scarf"])

    # Soft rounded cozy storybook head (9x6 compact, tucked warmly into muffler!)
    rect(b, 8, hy, 16, hy + 1, h["hair"])
    rect(b, 7, hy + 1, 17, hy + 6, h["hair"])
    rect(b, 10, hy + 1, 15, hy + 2, h["hair_l"])
    rect(b, 7, hy + 3, 9, hy + 6, h["hair_s"])

    if not is_back:
        # Clean warm face peeking out above giant plush muffler (ZERO clutter, ZERO weird white eye-dots!)
        rect(b, 10, hy + 2, 16, hy + 6, SKIN_L)
        put(b, 10, hy + 2, h["hair"]); put(b, 15, hy + 2, h["hair"])
        # Pure crisp 1x2 espresso-dark storybook eyes (simple, soulful, 100% charming!)
        put(b, 11, hy + 3, OUT_WARM); put(b, 11, hy + 4, OUT_WARM)
        put(b, 14, hy + 3, OUT_WARM); put(b, 14, hy + 4, OUT_WARM)
        put(b, 10, hy + 5, BLUSH); put(b, 15, hy + 5, BLUSH)
    else:
        rect(b, 8, hy + 4, 16, hy + 6, h["hair_s"])
        put(b, 16, hy + 4, SKIN)

    # Big iconic fairytale headgear (evolved from D!)
    slug = h["slug"]
    if slug == "01_guardian":
        # Oversized navy-gold ribbon beret/bow perched jauntily on top-left!
        rect(b, 6, hy - 2, 11, hy + 1, h["hat"]); put(b, 8, hy - 1, GOLD_L); put(b, 6, hy, h["scarf_l"])
        rect(b, 10, hy - 1, 15, hy + 1, h["hat_l"]); put(b, 12, hy - 1, GOLD_L)
    elif slug == "03_hammer_knight":
        # Big fluffy tilted white-gold templar beret!
        rect(b, 6, hy - 3, 15, hy, WHITE_L); rect(b, 7, hy - 4, 14, hy - 2, WHITE_L)
        rect(b, 7, hy, 16, hy + 1, h["hat_s"]); put(b, 11, hy - 2, GOLD_L); put(b, 12, hy - 2, GOLD_L)
    elif slug == "07_dual_blade":
        # Big dramatic violet hood-ears + twin golden ribbons!
        rect(b, 6, hy - 2, 10, hy + 1, h["scarf"]); put(b, 8, hy - 1, GOLD_L)
        rect(b, 14, hy - 2, 18, hy + 1, h["scarf"]); put(b, 15, hy - 1, GOLD_L)
    else:
        # Sweeping crooked fairytale witch-astrologer hat with golden star!
        rect(b, 6, hy, 18, hy + 2, h["hat"])
        rect(b, 7, hy - 2, 15, hy, h["hat_l"])
        rect(b, 9, hy - 4, 13, hy - 2, h["hat"])
        put(b, 8, hy - 4, GOLD_L); put(b, 12, hy - 1, GOLD_L); put(b, 10, hy + 1, GOLD_L)

    return apply_outline(b, OUT_WARM)


CONCEPTS = [
    {
        "id": "1", "slug": "01_sephiria_squat",
        "title": "1. 세피리아 스쿼트 모험가",
        "en": "Sephiria Original Squat Style",
        "fn": draw_v2_1,
        "desc": "올려주신 세피리아 검방패 스샷 직계 비율! 넓고 묵직한 모자 + 그림자 진 3px 얼굴 + 굵은 머플러 + 1:1 납작 덩어리감",
    },
    {
        "id": "2", "slug": "02_shadow_hood_glow",
        "title": "2. 섀도우 후드 & 빛나는 눈",
        "en": "Vivi / Hollow Knight Shadow Hood",
        "fn": draw_v2_2,
        "desc": "어두운 후드/챙 아래로 보석처럼 빛나는 두 눈 + 넓게 퍼지는 종형 여행 망토! 도트 특유의 신비감·카리스마·귀여움 극대화",
    },
    {
        "id": "3", "slug": "03_fairytale_plump",
        "title": "3. 동화풍 둥근볼 큰모자 요정",
        "en": "Ghibli / Minish Cap Plump Sprite",
        "fn": draw_v2_3,
        "desc": "가로로 둥글고 말랑한 볼 + 넓게 벌린 깔끔한 점눈 + 푹 눌러쓴 거대 모자·판초! 지브리/젤다 동화 피규어 감성",
    },
    {
        "id": "4", "slug": "04_plush_helm_mask",
        "title": "4. 치비 투구·여우가면 히어로",
        "en": "Meta Knight / Soul Knight Helm & Mask",
        "fn": draw_v2_4,
        "desc": "둥근 기사 투구·십자 헬름·여우가면·초승달 가면 + 휘날리는 깃털/망토! 작은 도트에서도 실루엣 개성이 가장 압도적",
    },
    {
        "id": "5", "slug": "05_cozy_big_scarf_D",
        "title": "5. D안 정통 진화: 거대 머플러 & 종형 망토",
        "en": "Upgraded Concept D (Squat Big-Scarf)",
        "fn": draw_v2_5,
        "desc": "골라주신 D안을 1:1 통통 비율로 다듬고, 턱까지 감싸는 푹신한 거대 머플러·휘날리는 꼬리·깔끔한 인형눈으로 완성도 업!",
    },
]


def render_dir(c_spec: dict, hero: dict, dk: str, head_dy=0, body_dy=0, walk_step=None) -> Image.Image:
    is_back = dk in ("back_left", "back_right")
    arr = c_spec["fn"](hero, is_back=is_back, head_dy=head_dy, body_dy=body_dy, walk_step=walk_step)
    if dk in ("front_left", "back_left"):
        arr = arr[:, ::-1, :].copy()
    return Image.fromarray(arr, "RGBA")


def composite_weapon(hero: dict, body_im: Image.Image, dk: str, dy=0) -> Image.Image:
    eq_sz = 44
    canvas = Image.new("RGBA", (eq_sz, eq_sz), (0, 0, 0, 0))
    bx, by = 10, 14
    cx, cy = 22, 31  # Slightly lower center matching squat 1:1 bodies!
    facing_right = dk in ("front_right", "back_right")
    is_back = dk in ("back_left", "back_right")

    main_im = Image.open(WEAP_NAT / hero["weap_main"]).convert("RGBA")
    off_im = Image.open(WEAP_NAT / hero["weap_off"]).convert("RGBA") if hero["weap_off"] else None

    m_use = main_im.copy()
    if not facing_right:
        m_use = m_use.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
    ox_m, oy_m = hero["m_off"]
    if not facing_right:
        ox_m = -ox_m
    mx = cx + ox_m - m_use.width // 2
    my = cy + oy_m + dy - m_use.height // 2

    o_use = None
    ox = oy = 0
    if off_im is not None and hero["o_off"] is not None:
        o_use = off_im.copy()
        if not facing_right:
            o_use = o_use.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
        ox_o, oy_o = hero["o_off"]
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


def build_mini_stage(eq_map: dict[str, dict[str, list[Image.Image]]], fi: int = 0) -> Image.Image:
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
    for h, cx, dk in zip(HEROES, xs, dks):
        dr.ellipse([cx - 6, foot_y - 2, cx + 6, foot_y + 1], fill=(86, 60, 36, 255))
        sp = eq_map[h["slug"]][dk][fi]
        frame.alpha_composite(sp, (cx - 22, foot_y - 35))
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
        ui_all, uw_all, ei_all, ew_all = {}, {}, {}, {}
        for h in HEROES:
            slug = h["slug"]
            ui_all[slug], uw_all[slug], ei_all[slug], ew_all[slug] = {}, {}, {}, {}
            for dk, _ in DIRS:
                ui, uw, ei, ew = [], [], [], []
                for fi, (hdy, bdy) in enumerate(BOUNCE_4F):
                    im = render_dir(c_spec, h, dk, head_dy=hdy, body_dy=bdy, walk_step=None)
                    eim = composite_weapon(h, im, dk, dy=bdy)
                    ui.append(im); ei.append(eim)
                    if fi == 0:
                        im.save(cdir / f"{slug}_{dk}_unarmed.png")
                        eim.save(cdir / f"{slug}_{dk}_equipped.png")
                for wi in range(4):
                    wim = render_dir(c_spec, h, dk, walk_step=wi)
                    weim = composite_weapon(h, wim, dk, dy=(-1 if wi in (1, 3) else 0))
                    uw.append(wim); ew.append(weim)
                ui_all[slug][dk] = ui; uw_all[slug][dk] = uw
                ei_all[slug][dk] = ei; ew_all[slug][dk] = ew

        stage = build_mini_stage(ei_all, fi=0)
        stage.resize((stage.width * 3, stage.height * 3), Image.Resampling.NEAREST).convert("RGB").save(
            cdir / f"Preview_{c_spec['slug']}_Stage.png"
        )
        results.append({"spec": c_spec, "ui": ui_all, "uw": uw_all, "ei": ei_all, "ew": ew_all, "stage": stage})
        print(f"Built V2 Concept {c_spec['id']}: {c_spec['title']}")

    # Master Comparison Poster PNG
    f_title = load_font(22, bold=True)
    f_sub   = load_font(13, bold=False)
    f_ctit  = load_font(16, bold=True)
    f_cdesc = load_font(12, bold=False)
    f_lbl   = load_font(11, bold=False)

    W = 1200
    row_h = 224
    H = 78 + 5 * (row_h + 12) + 16
    poster = Image.new("RGBA", (W, H), (20, 24, 24, 255))
    dr = ImageDraw.Draw(poster)
    dr.text((18, 14), "ASTELLA · D안 방향 진화 캐릭터 컨셉 5종 재제안 (V2 · 1~5)", fill=(246, 218, 134, 255), font=f_title)
    dr.text((18, 44), "긴 네모 인형 탈피 → 세피리아/동화/섀도우후드 특유의 1:1 통통 실루엣 + 큼직한 모자·망토·머플러 + 깔끔한 눈매 (24×24)", fill=(166, 204, 166, 255), font=f_sub)

    for idx, res in enumerate(results):
        sp = res["spec"]
        y0 = 76 + idx * (row_h + 12)
        dr.rounded_rectangle([16, y0, W - 16, y0 + row_h], radius=12, fill=(30, 36, 34, 255), outline=(78, 106, 80, 255))
        dr.rounded_rectangle([28, y0 + 10, 56, y0 + 34], radius=6, fill=(242, 200, 92, 255))
        dr.text((37, y0 + 12), sp["id"], fill=(24, 18, 32, 255), font=f_ctit)
        dr.text((66, y0 + 11), f"{sp['title']}  (24×24)", fill=(248, 244, 234, 255), font=f_ctit)
        dr.text((66, y0 + 35), sp["desc"], fill=(176, 206, 174, 255), font=f_cdesc)

        for hi, h in enumerate(HEROES):
            bx = 28 + hi * 124
            by = y0 + 62
            dr.rounded_rectangle([bx, by, bx + 114, by + 148], radius=8, fill=(96, 74, 48, 255), outline=(132, 104, 68, 255))
            dr.ellipse([bx + 32, by + 110, bx + 82, by + 120], fill=(72, 52, 34, 255))
            im = res["ui"][h["slug"]]["front_right"][0]
            im_s = im.resize((24 * 4, 24 * 4), Image.Resampling.NEAREST)
            poster.alpha_composite(im_s, (bx + (114 - 96) // 2, by + 116 - 21 * 4))
            dr.text((bx + 6, by + 128), f"{h['num']} {h['ko']}", fill=(246, 236, 212, 255), font=f_lbl)

        st_x, st_y = 534, y0 + 60
        st_crop = res["stage"].crop((0, 6, 212, 56)).resize((636, 150), Image.Resampling.NEAREST)
        poster.alpha_composite(st_crop, (st_x, st_y))
        dr.rounded_rectangle([st_x, st_y, st_x + 636, st_y + 150], radius=8, outline=(108, 148, 96, 255), width=2)
        dr.text((st_x + 8, st_y + 5), "무기 장착 인게임 실감 (FR · FL)", fill=(236, 248, 228, 255), font=f_lbl)

    out_poster = OUT_ROOT / "Preview-5Concepts-Comparison.png"
    poster.convert("RGB").save(out_poster)
    print("Saved V2 5-Concept Poster:", out_poster)

    # Interactive HTML Viewer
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
        payload.append({"id": sp["id"], "title": sp["title"], "en": sp["en"], "desc": sp["desc"], "heroes": hlist})

    html = f"""<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=920" />
<title>Astella · D안 방향 진화 캐릭터 컨셉 5종 비교 (V2 · 1~5)</title>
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
  <h1>ASTELLA · D안 방향 진화 캐릭터 컨셉 5종 재제안 (V2 · 1~5)</h1>
  <div class="sub">1:1 통통한 실루엣 · 큼직한 모자/후드/망토/머플러 · 깔끔한 눈매 중심으로 5가지 매력 컨셉을 실시간 비교하세요.</div>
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
  card.innerHTML = `<div class="chd"><span class="badge">${{c.id}}</span><span class="ctit">${{c.title}}</span><span class="csize">${{c.en}} · 24×24</span></div><div class="cdesc">${{c.desc}}</div><div class="hgrid"></div>`;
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
  const px = equipped ? 132 : 96;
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
    print("Saved V2 5-Concept HTML Viewer:", OUT_ROOT / "index.html")


if __name__ == "__main__":
    main()
