"""
Build all 12 Astella Playable Character Weapons in authentic Sephiria.wiki pixel-art grammar.
- Learned directly from sephiria.wiki/weapon (1px dark outline #14101c, punchy 6-12 colors, pure white edge shines,
  tall 32px polearms like chilled_sword/assault_spear, crisp horizontal guns like bounty_hunter).
- 100% faithful to each character's official Astella concept art (01_수호기사 .. 12_인과술사).
- Implements all user-directed weapon ergonomics:
  * 01/02: Shield renders IN FRONT of body on front_right & front_left!
  * 03: Heavy warhammer carried backward over trailing shoulder (greatsword-style heavy swing stance)!
  * 04: Completely redesigned jewel-like ornate golden pocket watch + delicate circular celestial clock magic dial!
  * 06: Both alchemy flask & rear potion vials lifted cleanly to chest/hand height!
  * 07: Hand-crafted crisp 45-deg diagonal twin butterfly daggers raised to combat grip height!
  * 08: Tall, majestic 32px winged dragon spear (slender long spearhead + long dark shaft)!
  * 10: Unmistakable horizontal L-grip magitech hand-cannon with trigger guard & crystal chamber (ambiguous rear prop removed)!
  * 11: Larger, grander celestial nebula armillary sphere!
  * 12: Larger, radiant golden-violet clockwork magic halo rings!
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
WEAP_ROOT = SEPH_ROOT / "Weapons"
NAT_DIR = WEAP_ROOT / "Native-24px"
W_SIZE = 24
EQ_SIZE = 44  # Roomy 44x44 equipped canvas (generous open-air weapon projection & zero clipping!)

# High-luminance Sephiria weapon palette (pure #ffffff shine & pitch-deep #100c18 outline POP against calm body!)
OUT   = (16, 12, 24, 255)      # #100c18 crisp pitch-dark outline
SHINE = (255, 255, 255, 255)   # pure white specular shine reserved for weapons!
IVORY = (248, 244, 236, 255)
SILV  = (210, 222, 240, 255)
SILV_S= (130, 144, 174, 255)
STEEL = (84, 94, 120, 255)
NAVY  = (42, 64, 128, 255)
NAVY_D= (24, 36, 78, 255)
GOLD_L= (255, 240, 146, 255)
GOLD  = (248, 196, 68, 255)
GOLD_S= (184, 130, 40, 255)
BLUE_L= (146, 226, 255, 255)
BLUE  = (66, 162, 248, 255)
BLUE_D= (36, 86, 178, 255)
CYAN_L= (212, 252, 255, 255)
CYAN  = (72, 224, 255, 255)
CYAN_D= (32, 134, 200, 255)
VIOL_L= (232, 194, 255, 255)
VIOL  = (162, 108, 238, 255)
VIOL_D= (94, 56, 164, 255)
WOOD_L= (194, 132, 80, 255)
WOOD  = (144, 88, 50, 255)
WOOD_D= (90, 52, 30, 255)
CORAL = (252, 146, 140, 255)
LEAF  = (114, 174, 88, 255)
AMBR_L= (255, 242, 152, 255)
AMBR  = (252, 198, 66, 255)
MINT  = (92, 234, 208, 255)
DARK_G= (44, 40, 58, 255)


def load_font(size: int, bold: bool = False):
    for p in (
        [r"C:\Windows\Fonts\malgunbd.ttf", r"C:\Windows\Fonts\segoeui.ttf"]
        if bold
        else [r"C:\Windows\Fonts\malgun.ttf", r"C:\Windows\Fonts\segoeui.ttf"]
    ):
        if Path(p).exists():
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def new_buf(w: int = W_SIZE, h: int = W_SIZE) -> np.ndarray:
    return np.zeros((h, w, 4), dtype=np.uint8)


def put(buf: np.ndarray, x: int, y: int, col):
    if 0 <= x < buf.shape[1] and 0 <= y < buf.shape[0]:
        buf[y, x] = col


def rect(buf: np.ndarray, x0: int, y0: int, x1: int, y1: int, col):
    x0c, x1c = max(0, x0), min(buf.shape[1], x1)
    y0c, y1c = max(0, y0), min(buf.shape[0], y1)
    if x0c < x1c and y0c < y1c:
        buf[y0c:y1c, x0c:x1c] = col


def outline(buf: np.ndarray) -> Image.Image:
    """Apply Sephiria-wiki crisp 1px 4-connected dark outline."""
    fg = buf[:, :, 3] > 0
    out = buf.copy()
    nbr = np.zeros_like(fg)
    nbr[1:, :] |= fg[:-1, :]
    nbr[:-1, :] |= fg[1:, :]
    nbr[:, 1:] |= fg[:, :-1]
    nbr[:, :-1] |= fg[:, 1:]
    out[nbr & (~fg)] = OUT
    return Image.fromarray(out, "RGBA")


# ======================================================================
# 12 OFFICIAL CONCEPT-FAITHFUL SEPHIRIA-STYLE WEAPON PIXEL ART RECIPES
# ======================================================================

def draw_01_sword() -> Image.Image:
    """01 수호기사: 성광의 검."""
    b = new_buf()
    put(b, 11, 3, SHINE); put(b, 12, 3, IVORY)
    for y in range(4, 15):
        put(b, 11, y, SHINE if y < 12 else IVORY)
        put(b, 12, y, GOLD_L if y in (12, 13) else SILV)
    rect(b, 9, 15, 15, 16, GOLD)
    put(b, 8, 14, GOLD_L); put(b, 15, 14, GOLD_L)
    put(b, 9, 14, GOLD);   put(b, 14, 14, GOLD)
    put(b, 10, 16, GOLD_S); put(b, 13, 16, GOLD_S)
    put(b, 11, 15, BLUE_L); put(b, 12, 15, BLUE)
    rect(b, 11, 16, 13, 20, NAVY)
    put(b, 12, 17, NAVY_D); put(b, 12, 18, NAVY_D)
    rect(b, 11, 20, 13, 21, GOLD); put(b, 11, 20, GOLD_L)
    return outline(b)


def draw_01_sword_equipped() -> Image.Image:
    """
    01 수호기사 장착용: 세피리아 레퍼런스처럼 몸 바깥쪽 사선(~32도)으로 당당하게 뻗은 성광의 검!
    Projects boldly outward into open air (NEVER glued vertical against body!) with gleaming white edge.
    """
    b = new_buf(24, 24)
    # Gleaming broad angled holy blade from guard (8, 14) outward-up-right to sharp tip (21, 6)!
    for k in range(13):
        px = 8 + k
        py = 14 - int(round(k * 0.62))
        put(b, px, py - 1, SHINE)
        put(b, px, py, IVORY if k < 10 else SHINE)
        put(b, px, py + 1, SILV if k < 11 else IVORY)
    put(b, 21, 6, SHINE); put(b, 22, 6, SHINE)
    # Winged golden crossguard perpendicular at (6..10, 11..17) + sapphire center jewel
    put(b, 6, 11, GOLD_L); put(b, 7, 12, GOLD_L); put(b, 7, 13, GOLD)
    put(b, 8, 14, BLUE_L); put(b, 8, 15, BLUE)
    put(b, 9, 15, GOLD);   put(b, 9, 16, GOLD);   put(b, 10, 17, GOLD_S)
    # Navy hilt + faceted gold pommel extending down-left toward hand (3..7, 15..18)
    put(b, 6, 15, NAVY); put(b, 5, 16, NAVY); put(b, 5, 17, NAVY_D); put(b, 4, 17, NAVY_D)
    put(b, 3, 18, GOLD_L); put(b, 4, 18, GOLD)
    return outline(b)


def draw_01_shield() -> Image.Image:
    """01 수호기사 / 02 랜스 창기사: 성광 날개 방패 (Standalone icon)."""
    b = new_buf()
    rect(b, 9, 6, 15, 7, GOLD_L)
    rect(b, 8, 7, 16, 14, SHINE)
    rect(b, 9, 14, 15, 16, IVORY)
    rect(b, 10, 16, 14, 18, GOLD)
    rect(b, 11, 18, 13, 19, GOLD_S)
    rect(b, 7, 8, 8, 13, GOLD); rect(b, 16, 8, 17, 13, GOLD_S)
    rect(b, 9, 8, 15, 14, NAVY); rect(b, 10, 14, 14, 16, NAVY_D)
    for y in range(9, 15):
        put(b, 11, y, GOLD_L if y < 12 else GOLD)
        put(b, 12, y, GOLD if y < 13 else GOLD_S)
    put(b, 10, 11, GOLD_L); put(b, 13, 11, GOLD)
    put(b, 10, 12, GOLD);   put(b, 13, 12, GOLD_S)
    return outline(b)


def draw_01_shield_equipped() -> Image.Image:
    """
    01/02 장착용 콤팩트 전면 방패 (16x16): 세피리아 레퍼런스처럼 순백 테두리 + 진한 외곽선으로
    캐릭터 얼굴/눈은 전혀 가리지 않고 앞가슴~하단 코너에 또렷하게 분리 배치!
    """
    b = new_buf(16, 16)
    # Pure white gleaming outer rim (8x10 compact kite shield -> 10x12 with dark outline!)
    rect(b, 5, 3, 11, 4, SHINE)
    rect(b, 4, 4, 12, 10, SHINE)
    rect(b, 5, 10, 11, 12, IVORY)
    rect(b, 6, 12, 10, 13, GOLD)
    rect(b, 7, 13, 9, 14, GOLD_S)
    # Crisp wing gold corners
    put(b, 4, 4, GOLD_L); put(b, 11, 4, GOLD)
    # Deep royal navy core + radiant golden cross inside (maximum contrast against pure-white rim!)
    rect(b, 5, 5, 11, 10, NAVY)
    rect(b, 6, 10, 10, 11, NAVY_D)
    for y in range(5, 11):
        put(b, 7, y, GOLD_L if y < 8 else GOLD)
        put(b, 8, y, GOLD if y < 9 else GOLD_S)
    put(b, 6, 7, GOLD_L); put(b, 9, 7, GOLD)
    return outline(b)


def draw_02_lance() -> Image.Image:
    """02 랜스 창기사: 성전 콘 랜스 (Standalone icon)."""
    b = new_buf()
    put(b, 11, 2, SHINE); put(b, 12, 2, IVORY)
    put(b, 11, 3, SHINE); put(b, 12, 3, IVORY)
    rect(b, 10, 4, 14, 6, IVORY); put(b, 11, 4, SHINE); put(b, 13, 5, SILV)
    rect(b, 10, 6, 14, 7, GOLD); put(b, 10, 6, GOLD_L); put(b, 13, 6, GOLD_S)
    rect(b, 9, 7, 15, 10, IVORY); rect(b, 10, 7, 12, 10, SHINE); rect(b, 14, 7, 15, 10, SILV)
    rect(b, 9, 10, 15, 11, GOLD); put(b, 9, 10, GOLD_L); put(b, 14, 10, GOLD_S)
    rect(b, 8, 11, 16, 13, GOLD)
    rect(b, 10, 11, 14, 13, NAVY)
    put(b, 11, 12, SHINE); put(b, 12, 12, IVORY)
    rect(b, 8, 13, 16, 14, GOLD_S); put(b, 9, 13, GOLD_L)
    rect(b, 11, 14, 13, 19, NAVY_D); put(b, 11, 15, NAVY); put(b, 11, 17, NAVY)
    rect(b, 10, 19, 14, 20, GOLD)
    put(b, 11, 20, IVORY); put(b, 12, 20, SILV); put(b, 11, 21, SHINE)
    return outline(b)


def draw_02_lance_equipped() -> Image.Image:
    """
    02 랜스 창기사 장착용 (24x20): 전방 사선(~24도)으로 힘차게 겨눈 백금 원뿔형 마상창!
    Projects boldly forward-outward into open air with unmistakably wide flared golden knuckle cup.
    """
    b = new_buf(24, 20)
    # Flared gold & navy knuckle-cup guard on left (x=5..10, y=10..16)
    for k in range(5):
        put(b, 5 + k // 2, 10 + k, GOLD_L if k < 2 else GOLD)
        put(b, 6 + k // 2, 10 + k, NAVY if 1 <= k <= 3 else GOLD)
        put(b, 7 + k // 2, 10 + k, GOLD if k < 3 else GOLD_S)
    # Navy grip & gold butt extending down-left (x=2..5, y=14..17)
    put(b, 4, 14, NAVY_D); put(b, 5, 14, NAVY); put(b, 3, 15, NAVY_D); put(b, 4, 15, NAVY)
    put(b, 2, 16, GOLD_L); put(b, 3, 16, GOLD)
    # Tapered gleaming white-gold conical lance barrel extending boldly out-right to tip (22, 5)!
    for k in range(15):
        px = 8 + k
        py = 12 - int(round(k * 0.48))
        half_w = 2 if k < 4 else (1 if k < 11 else 0)
        for dy in range(-half_w, half_w + 1):
            if k in (3, 7):
                col = GOLD_L if dy < 0 else (GOLD if dy == 0 else GOLD_S)
            else:
                col = SHINE if dy <= 0 else (IVORY if dy == 1 else SILV)
            put(b, px, py + dy, col)
    put(b, 22, 5, SHINE)
    return outline(b)


def draw_03_warhammer() -> Image.Image:
    """03 성전 망치 기사: 성전 대망치 (Standalone upright icon)."""
    b = new_buf()
    rect(b, 5, 3, 19, 11, IVORY); rect(b, 4, 4, 20, 10, IVORY)
    rect(b, 4, 4, 6, 10, GOLD);  put(b, 4, 5, GOLD_L); put(b, 5, 9, GOLD_S)
    rect(b, 18, 4, 20, 10, GOLD_S); put(b, 19, 5, GOLD)
    rect(b, 6, 3, 8, 11, NAVY);   rect(b, 7, 8, 8, 11, NAVY_D)
    rect(b, 16, 3, 18, 11, NAVY); rect(b, 17, 8, 18, 11, NAVY_D)
    rect(b, 8, 3, 16, 5, SHINE)
    for y in range(5, 10):
        put(b, 11, y, GOLD_L if y < 7 else GOLD); put(b, 12, y, GOLD)
    for x in range(9, 15):
        put(b, x, 7, GOLD_L if x < 11 else GOLD)
    put(b, 11, 7, BLUE_L); put(b, 12, 7, BLUE)
    rect(b, 10, 11, 14, 13, GOLD); put(b, 10, 11, GOLD_L)
    rect(b, 11, 13, 13, 20, NAVY_D); put(b, 11, 14, NAVY); put(b, 11, 16, GOLD); put(b, 11, 18, NAVY)
    rect(b, 10, 20, 14, 21, GOLD); put(b, 11, 20, GOLD_L)
    return outline(b)


def draw_03_warhammer_shoulder() -> Image.Image:
    """
    03 성전 망치 기사 장착용 (34x30): 세피리아 대검/둔기 레퍼런스처럼 캐릭터 등 뒤를 대각선으로
    완전히 가로지르는 초대형 성전 대망치!
    - 우하단 손잡이 끝(폼멜)이 몸 반대편 밖으로 또렷하게 돌출
    - 좌상단 거대 순백·남색·황금 십자 망치 머리가 어깨 뒤 허공으로 웅장하게 솟아 캐릭터와 100% 분리!
    """
    b = new_buf(34, 30)
    # Full-span diagonal heavy shaft from lower-right grip (28, 25) all the way up-left to neck (12, 11)
    for k in range(17):
        x = 28 - k
        y = 25 - int(round(k * 0.86))
        put(b, x, y, NAVY_D)
        put(b, x + 1, y, NAVY if k % 2 == 0 else NAVY_D)
        put(b, x, y - 1, STEEL if k % 3 == 0 else NAVY)
        if k in (4, 10, 15):
            put(b, x, y, GOLD); put(b, x + 1, y, GOLD_L); put(b, x, y - 1, GOLD_L)
    # Bold chunky faceted gold pommel visibly peeking out bottom-right (x=28..32, y=24..28)!
    rect(b, 28, 24, 32, 28, GOLD)
    put(b, 28, 24, GOLD_L); put(b, 29, 24, SHINE); put(b, 31, 27, GOLD_S)
    put(b, 29, 25, NAVY); put(b, 30, 26, NAVY_D)
    # Gold collar socket at hammer neck (10..14, 9..13)
    rect(b, 10, 9, 14, 13, GOLD); put(b, 10, 9, GOLD_L)
    # MASSIVE chunky diagonal chamfered Crusader Hammerhead at upper-left (centered at 9, 8)!
    for u in range(-7, 8):      # bold wide hammerhead span (15px!)
        for v in range(-4, 5):  # thick heavy impact depth (9px!)
            px = int(round(9 + u * 0.72 + v * 0.72))
            py = int(round(8 - u * 0.72 + v * 0.72))
            if abs(u) == 7 and abs(v) >= 3:
                continue
            if abs(u) >= 6:
                col = GOLD_L if v < 0 else (GOLD if u < 0 else GOLD_S)
            elif abs(u) in (4, 5):
                col = NAVY if v <= 0 else NAVY_D
            else:
                col = SHINE if v <= -1 else (IVORY if v <= 1 else SILV)
            put(b, px, py, col)
    # Bold radiant golden cross + sapphire star core on hammer face!
    for d in (-2, -1, 0, 1, 2):
        put(b, 9 + d, 8, GOLD_L if d < 0 else GOLD)
        put(b, 9, 8 + d, GOLD_L if d < 0 else GOLD)
    put(b, 9, 8, BLUE_L); put(b, 10, 8, BLUE); put(b, 9, 9, BLUE)
    return outline(b)


def draw_04_pocket_watch() -> Image.Image:
    """04 시간술사 보조: 정교한 열린 황금 회중시계 (Delicate jewel-like open pocket watch, zero blocky bricks!)."""
    b = new_buf()
    # Delicate arched gold bow-ring crown on top (y=4..7, hollow 1px loop!)
    put(b, 11, 4, GOLD_L); put(b, 12, 4, GOLD_L)
    put(b, 10, 5, GOLD);   put(b, 13, 5, GOLD_S)
    put(b, 11, 6, GOLD);   put(b, 12, 6, GOLD_S)
    # Slender hinged open gold cover tilted gracefully up-left (x=6..9, y=6..10)
    put(b, 7, 6, GOLD_L); put(b, 6, 7, GOLD_L); put(b, 7, 7, GOLD); put(b, 8, 8, GOLD); put(b, 7, 9, GOLD_S); put(b, 8, 9, GOLD)
    # True smooth round watch casing (9x9 circle: x=8..16, y=8..16)
    circle_pts = [
        (10, 8), (11, 8), (12, 8), (13, 8), (14, 8),
        (9, 9), (15, 9),
        (8, 10), (8, 11), (8, 12), (8, 13), (8, 14),
        (16, 10), (16, 11), (16, 12), (16, 13), (16, 14),
        (9, 15), (15, 15),
        (10, 16), (11, 16), (12, 16), (13, 16), (14, 16),
    ]
    for x, y in circle_pts:
        col = GOLD_L if (x + y) <= 22 else (GOLD if (x + y) <= 26 else GOLD_S)
        put(b, x, y, col)
    # Luminous snow-white round porcelain face inside!
    rect(b, 10, 9, 15, 16, SHINE)
    rect(b, 9, 10, 16, 15, SHINE)
    rect(b, 10, 14, 15, 15, IVORY)
    # Delicate dark-navy clock hands (10:10 / 12:20) + gold center pin
    put(b, 12, 10, NAVY_D); put(b, 12, 11, NAVY_D)
    put(b, 12, 12, GOLD_S); put(b, 13, 12, NAVY); put(b, 14, 13, NAVY_D)
    # Subtle 3/6/9 dial ticks
    put(b, 10, 12, SILV); put(b, 12, 14, SILV)
    # Tiny dangling gold chain pearl at bottom
    put(b, 12, 17, GOLD_S); put(b, 13, 18, GOLD_L)
    return outline(b)


def draw_04_clock_dial() -> Image.Image:
    """04 시간술사 주무기: 정교한 천체 시계 마법진 (Delicate luminous circular celestial clockwork magic halo!)."""
    b = new_buf()
    # Thin, graceful 1px circular filigree gold ring (13x13 true circle centered at 12,12!)
    ring = [
        (10, 6), (11, 6), (12, 6), (13, 6), (14, 6),
        (8, 7), (9, 7), (15, 7), (16, 7),
        (7, 8), (17, 8),
        (7, 9), (17, 9),
        (6, 10), (6, 11), (6, 12), (6, 13), (6, 14),
        (18, 10), (18, 11), (18, 12), (18, 13), (18, 14),
        (7, 15), (17, 15),
        (7, 16), (17, 16),
        (8, 17), (9, 17), (15, 17), (16, 17),
        (10, 18), (11, 18), (12, 18), (13, 18), (14, 18),
    ]
    # Luminous deep-azure -> glowing cyan-ice inner glass magic disc
    for y in range(7, 18):
        for x in range(7, 18):
            d2 = (x - 12) ** 2 + (y - 12) ** 2
            if d2 <= 28:
                if d2 <= 5:
                    put(b, x, y, CYAN_L)
                elif d2 <= 15:
                    put(b, x, y, CYAN)
                else:
                    put(b, x, y, CYAN_D)
    # Draw delicate filigree gold outer ring over disc edge
    for x, y in ring:
        col = GOLD_L if (x + y) <= 22 else (GOLD if (x + y) <= 27 else GOLD_S)
        put(b, x, y, col)
    # Ornate cardinal diamond spokes (12, 3, 6, 9 o'clock)
    put(b, 12, 5, GOLD_L); put(b, 12, 19, GOLD_S); put(b, 5, 12, GOLD_L); put(b, 19, 12, GOLD)
    put(b, 12, 7, SHINE);  put(b, 12, 17, GOLD_L); put(b, 7, 12, SHINE);  put(b, 17, 12, GOLD_L)
    # Crisp luminous white-gold clock hands (pointing cleanly 10:15!)
    put(b, 10, 10, SHINE); put(b, 11, 11, SHINE); put(b, 12, 12, GOLD_L)
    put(b, 13, 12, SHINE); put(b, 14, 12, GOLD_L); put(b, 15, 12, GOLD_L)
    # Twinkling floating star-gear motes outside ring (concept art sparkle!)
    put(b, 18, 5, SHINE); put(b, 19, 6, GOLD_L); put(b, 5, 18, GOLD_L)
    return outline(b)


def draw_05_harp() -> Image.Image:
    """05 음유시인: 꽃장식 황금 하프."""
    b = new_buf()
    rect(b, 8, 7, 12, 9, GOLD_L); rect(b, 11, 8, 15, 10, GOLD)
    rect(b, 8, 8, 10, 18, GOLD); rect(b, 8, 8, 9, 16, GOLD_L)
    rect(b, 14, 10, 16, 16, GOLD_S); put(b, 14, 11, GOLD)
    rect(b, 8, 16, 15, 18, GOLD); rect(b, 9, 17, 14, 18, GOLD_S)
    for y in range(9, 16):
        put(b, 11, y, SHINE)
        if y >= 10:
            put(b, 13, y, IVORY)
    rect(b, 14, 7, 17, 10, SHINE); put(b, 15, 8, CORAL)
    put(b, 13, 7, LEAF); put(b, 16, 10, LEAF)
    return outline(b)


def draw_06_flask() -> Image.Image:
    """06 연금술사 주무기: 연금술 플라스크."""
    b = new_buf()
    put(b, 14, 5, SHINE); put(b, 13, 6, SHINE); put(b, 13, 7, IVORY)
    rect(b, 10, 8, 14, 9, SHINE); rect(b, 11, 9, 13, 11, IVORY)
    rect(b, 9, 11, 15, 18, IVORY); rect(b, 8, 12, 16, 17, IVORY)
    rect(b, 9, 11, 15, 14, SHINE)
    rect(b, 8, 14, 16, 17, AMBR); rect(b, 9, 17, 15, 18, GOLD_S)
    rect(b, 9, 14, 14, 15, AMBR_L)
    put(b, 10, 15, SHINE); put(b, 13, 15, SHINE)
    return outline(b)


def draw_06_vials() -> Image.Image:
    """06 연금술사 보조: 포션 바이알 2종."""
    b = new_buf()
    rect(b, 8, 9, 10, 11, WOOD_L); rect(b, 7, 11, 11, 18, IVORY); rect(b, 7, 13, 11, 18, AMBR); put(b, 8, 14, AMBR_L)
    rect(b, 14, 9, 16, 11, WOOD_L); rect(b, 13, 11, 17, 18, IVORY); rect(b, 13, 13, 17, 18, MINT); put(b, 14, 14, SHINE)
    return outline(b)


def draw_07_dagger() -> Image.Image:
    """07 쌍검 암살자: 자수정 나비 단검 (Upright icon)."""
    b = new_buf()
    put(b, 11, 3, SHINE); put(b, 12, 3, IVORY)
    for y in range(4, 15):
        put(b, 10, y, SHINE if y < 12 else IVORY)
        put(b, 11, y, VIOL_L if y < 8 else VIOL)
        put(b, 12, y, VIOL if y < 11 else VIOL_D)
        put(b, 13, y, SILV)
    rect(b, 7, 14, 17, 16, GOLD)
    put(b, 7, 13, VIOL_L); put(b, 8, 14, VIOL_L); put(b, 9, 15, VIOL)
    put(b, 16, 13, VIOL_L); put(b, 15, 14, VIOL_L); put(b, 14, 15, VIOL)
    put(b, 11, 14, SHINE); put(b, 12, 14, VIOL_L); put(b, 11, 15, VIOL); put(b, 12, 15, VIOL_D)
    rect(b, 11, 16, 13, 19, DARK_G)
    rect(b, 11, 19, 13, 21, GOLD); put(b, 11, 19, GOLD_L)
    return outline(b)


def draw_07_dagger_diag_fwd() -> Image.Image:
    """07 쌍검 암살자 장착용(앞손): 45도 대각선으로 날카롭게 겨눈 자수정 나비 단검!"""
    b = new_buf()
    # Sleek 45-deg blade pointing UP-RIGHT from guard (10, 14) to tip (19, 5)
    for k in range(10):
        x, y = 10 + k, 14 - k
        put(b, x, y, VIOL_L if k > 4 else VIOL)
        put(b, x, y - 1, SHINE if k > 2 else IVORY)
        if k < 8:
            put(b, x + 1, y, SILV if k > 3 else VIOL_D)
    put(b, 20, 4, SHINE)
    # Butterfly crossguard perpendicular along (8,12)..(12,16)
    put(b, 7, 11, VIOL_L); put(b, 8, 12, GOLD_L); put(b, 9, 13, VIOL_L)
    put(b, 10, 14, SHINE); put(b, 11, 15, VIOL); put(b, 12, 16, GOLD); put(b, 13, 17, VIOL_L)
    put(b, 8, 13, GOLD);   put(b, 11, 16, GOLD_S)
    # Grip extending down-left into her hand (6..9, 15..18)
    for k in range(1, 4):
        put(b, 10 - k, 14 + k, DARK_G)
        put(b, 9 - k, 14 + k, DARK_G)
    put(b, 6, 18, GOLD_L); put(b, 5, 19, GOLD)
    return outline(b)


def draw_07_dagger_diag_back() -> Image.Image:
    """07 쌍검 암살자 장착용(뒷손): 반대 각도로 쥔 역수/교차 자수정 나비 단검!"""
    # Mirror horizontally so back-left blade angles outward-left in classic dual-blade assassin stance!
    im = draw_07_dagger_diag_fwd()
    return im.transpose(Image.Transpose.FLIP_LEFT_RIGHT)


def draw_08_dragon_spear() -> Image.Image:
    """
    08 용창사: 길쭉한 백익 용창 (20x32 native! Tall slender spear matching Sephiria's 32px polearms!).
    Long sharp white leaf spearhead + sweeping golden dragon-wing guard + long dark shaft + white diamond butt.
    """
    b = new_buf(20, 32)
    # Tall slender white leaf spearhead with gold center ridge (y=1..10, x=8..11)
    put(b, 9, 1, SHINE); put(b, 10, 1, IVORY)
    rect(b, 9, 2, 11, 5, SHINE); put(b, 10, 3, GOLD_L); put(b, 10, 4, IVORY)
    rect(b, 8, 5, 12, 10, IVORY); rect(b, 8, 5, 10, 9, SHINE); rect(b, 11, 6, 12, 10, SILV)
    for y in range(5, 10):
        put(b, 9, y, GOLD_L if y < 7 else GOLD)
        put(b, 10, y, GOLD if y < 8 else GOLD_S)
    # Sweeping upturned golden dragon-wing crossguard + sapphire diamond gem (y=8..12)
    put(b, 5, 8, GOLD_L);  put(b, 6, 9, GOLD_L);  put(b, 7, 10, GOLD);   put(b, 8, 11, GOLD_S)
    put(b, 14, 8, GOLD_L); put(b, 13, 9, GOLD);   put(b, 12, 10, GOLD_S); put(b, 11, 11, GOLD_S)
    rect(b, 7, 10, 13, 12, GOLD)
    put(b, 9, 10, BLUE_L); put(b, 10, 10, BLUE); put(b, 9, 11, BLUE); put(b, 10, 11, BLUE_D)
    # Long slender dark-navy polearm shaft with gold collar bands (y=12..27 -> 16px long shaft!)
    rect(b, 9, 12, 11, 28, NAVY_D)
    for y in range(13, 27, 2):
        put(b, 9, y, STEEL)
    # Ornate gold grip bands along the long shaft
    rect(b, 9, 16, 11, 17, GOLD); put(b, 9, 16, GOLD_L)
    rect(b, 9, 22, 11, 23, GOLD); put(b, 9, 22, GOLD_L)
    # Gold bottom finial & white diamond spear butt (y=27..30)
    rect(b, 8, 27, 12, 28, GOLD); put(b, 8, 27, GOLD_L)
    rect(b, 9, 28, 11, 30, IVORY); put(b, 9, 28, SHINE); put(b, 9, 30, SHINE)
    return outline(b)


def draw_08_dragon_spear_equipped() -> Image.Image:
    """
    08 용창사 장착용 (32x34): 가늘고 긴 창대 + 날렵한 순백 잎 창날이 돋보이는 대각선(~36도) 장대 백익 용창!
    (Longer slender polearm shaft + sharper narrow leaf spearhead so it reads 100% as a SPEAR, never a sword!)
    """
    b = new_buf(32, 34)
    # Extra-long slender dark-navy polearm shaft from bottom-left (3, 30) all the way up-right to (22, 9) (22px shaft!)
    for k in range(22):
        px = 3 + int(round(k * 0.90))
        py = 30 - k
        put(b, px, py, NAVY_D)
        if k % 2 == 0:
            put(b, px + 1, py, STEEL if k % 4 == 0 else NAVY)
        if k in (5, 12, 18):
            put(b, px, py, GOLD_L); put(b, px + 1, py, GOLD)
    # White diamond spear butt peeking cleanly out bottom-left (x=1..4, y=30..32)!
    put(b, 3, 30, GOLD_L); put(b, 4, 31, GOLD)
    put(b, 2, 31, SHINE); put(b, 2, 32, IVORY); put(b, 1, 32, SHINE)
    # Sweeping upturned golden dragon-wing guard around (22, 9) + sapphire gem!
    for dx, dy, col in [
        (-3, -3, GOLD_L), (-2, -2, GOLD_L), (-1, -1, GOLD),
        (3, 3, GOLD_S), (2, 2, GOLD), (1, 1, GOLD_L),
    ]:
        put(b, 22 + dx, 9 + dy, col)
    put(b, 22, 9, BLUE_L); put(b, 23, 9, BLUE)
    # Sleek, narrow gleaming white-gold leaf spearhead soaring up-right from (23, 8) to needle tip (30, 1)!
    for k in range(8):
        px = 23 + k
        py = 8 - k
        put(b, px, py, GOLD_L if k < 4 else SHINE)
        put(b, px - 1, py, SHINE if k < 6 else IVORY)
        if k < 4:
            put(b, px, py + 1, IVORY if k < 2 else SILV)
    put(b, 30, 1, SHINE)
    return outline(b)


def draw_09_bow() -> Image.Image:
    """09 숲의 궁수: 황금 잎 장궁 & 화살."""
    b = new_buf()
    rect(b, 8, 4, 11, 6, GOLD_L); put(b, 10, 5, GOLD)
    rect(b, 11, 5, 13, 7, WOOD_L); rect(b, 12, 7, 14, 9, WOOD); rect(b, 13, 9, 15, 11, WOOD_D)
    rect(b, 13, 11, 15, 14, GOLD_S); put(b, 14, 12, GOLD)
    rect(b, 13, 14, 15, 16, WOOD_D); rect(b, 12, 16, 14, 18, WOOD); rect(b, 11, 18, 13, 20, WOOD_L)
    rect(b, 8, 19, 11, 21, GOLD); put(b, 8, 20, GOLD_L)
    for y in range(6, 19):
        put(b, 9, y, IVORY if y % 2 == 0 else SILV)
    rect(b, 7, 12, 18, 13, WOOD_L)
    put(b, 5, 11, SHINE); put(b, 6, 11, IVORY); put(b, 5, 13, SHINE); put(b, 6, 13, IVORY)
    rect(b, 17, 11, 19, 14, SILV); put(b, 18, 12, SHINE); put(b, 19, 12, SHINE); put(b, 17, 12, GOLD_L)
    return outline(b)


def draw_10_hand_cannon() -> Image.Image:
    """
    10 기공사: 한눈에 총으로 읽히는 마도 핸드캐논 (Unmistakable L-shape pistol/hand-cannon silhouette!).
    - Long horizontal dark-iron barrel with flared gold muzzle & iron front sight
    - Glowing amethyst-violet energy cylinder in receiver (concept art faithful!)
    - Clear angled pistol grip + open trigger guard gap underneath so it reads 100% as a GUN!
    """
    b = new_buf()
    # Front iron sight pip on top of barrel muzzle
    put(b, 19, 6, GOLD_L)
    # Flared gold cannon muzzle on RIGHT (x=19..21, y=7..12)
    rect(b, 19, 7, 22, 12, GOLD); rect(b, 19, 7, 21, 9, GOLD_L); rect(b, 20, 11, 22, 12, GOLD_S)
    # Long clean horizontal iron gun barrel (x=10..19, y=8..11 -> 10px unmistakable barrel!)
    rect(b, 10, 8, 19, 11, DARK_G)
    rect(b, 10, 8, 19, 9, STEEL)   # top metallic barrel shine
    rect(b, 11, 8, 18, 9, SILV)    # crisp specular highlight line!
    # Gold barrel reinforcement collar (x=15..16)
    rect(b, 15, 8, 17, 11, GOLD); put(b, 15, 8, GOLD_L); put(b, 16, 10, GOLD_S)
    # Receiver housing + glowing violet crystal cylinder (x=5..12, y=7..13)
    rect(b, 5, 8, 12, 13, DARK_G)
    rect(b, 6, 7, 11, 9, GOLD)     # top brass rail/hammer
    put(b, 5, 7, GOLD_L)           # rear hammer spur!
    # Glowing amethyst crystal energy core in receiver!
    rect(b, 8, 9, 11, 12, VIOL); put(b, 9, 9, SHINE); put(b, 10, 9, VIOL_L); put(b, 10, 11, VIOL_D)
    # Gold clover rivet on rear side
    put(b, 6, 10, GOLD_L); put(b, 6, 11, GOLD)
    # Clear L-shaped angled pistol grip (x=3..7, y=12..18) + distinct trigger guard loop!
    rect(b, 5, 13, 8, 15, DARK_G)
    rect(b, 4, 15, 7, 18, DARK_G); put(b, 5, 15, STEEL); put(b, 5, 16, STEEL)
    rect(b, 3, 18, 7, 19, GOLD); put(b, 3, 18, GOLD_L)  # brass grip pommel
    # Crisp open trigger guard loop in front of grip (x=8..11, y=13..15) with empty gap inside!
    put(b, 9, 13, GOLD_S)          # tiny trigger!
    put(b, 8, 15, GOLD); put(b, 9, 15, GOLD); put(b, 10, 15, GOLD_S); put(b, 11, 14, GOLD_S); put(b, 11, 13, GOLD)
    return outline(b)


def draw_11_armillary() -> Image.Image:
    """11 성운술사: 크고 웅장한 성운 혼천의 (Grand 18x22 celestial armillary sphere + swirling nebula + floating star!)."""
    b = new_buf()
    # Floating bright 4-point celestial star at upper-right (y=1..5, x<=20 so outline stays inside 24px!)
    put(b, 18, 3, SHINE)
    put(b, 18, 1, GOLD_L); put(b, 18, 2, GOLD_L); put(b, 18, 4, GOLD); put(b, 18, 5, GOLD_S)
    put(b, 16, 3, GOLD_L); put(b, 17, 3, GOLD_L); put(b, 19, 3, GOLD); put(b, 20, 3, GOLD_S)
    # Grand circular outer golden armillary ring (15x15 circle centered at (11, 12), radius 7!)
    for y in range(4, 21):
        for x in range(3, 20):
            d = ((x - 11) ** 2 + (y - 12) ** 2) ** 0.5
            if 6.1 <= d <= 7.4:
                col = GOLD_L if (x + y) <= 21 else (GOLD if (x + y) <= 26 else GOLD_S)
                put(b, x, y, col)
    # Cardinal finials on outer ring
    put(b, 11, 4, SHINE); put(b, 3, 12, GOLD_L); put(b, 19, 12, GOLD)
    # Large luminous swirling cosmic nebula orb (9x9 circle centered at 11, 12!)
    for y in range(8, 17):
        for x in range(7, 16):
            d2 = (x - 11) ** 2 + (y - 12) ** 2
            if d2 <= 18:
                if d2 <= 3:
                    put(b, x, y, BLUE_L)
                elif d2 <= 9:
                    put(b, x, y, BLUE if (x + y) % 3 != 0 else VIOL)
                else:
                    put(b, x, y, BLUE_D if y >= 12 else VIOL_D)
    put(b, 10, 10, SHINE); put(b, 11, 10, SHINE); put(b, 13, 13, VIOL_L); put(b, 9, 13, BLUE_L)
    # Bold diagonal golden interlocking equatorial orbit crossing across the nebula orb!
    for k in range(-6, 7):
        px = 11 + k
        py = 12 - int(round(k * 0.72))
        put(b, px, py, GOLD_L if k < 0 else GOLD)
        if abs(k) <= 4:
            put(b, px, py + 1, GOLD_S)
    # Ornate golden bottom handle/finial (y=19..22)
    rect(b, 10, 19, 13, 21, GOLD); put(b, 10, 19, GOLD_L)
    put(b, 11, 21, GOLD_S); put(b, 11, 22, GOLD)
    return outline(b)


def draw_12_time_ring() -> Image.Image:
    """12 인과술사: 크고 화려한 인과의 황금 시계 고리 (Large 17x15 luminous golden clock-tick magic halo ring!)."""
    b = new_buf()
    # Large crisp oval-circle golden clock halo (rx=7.5, ry=6.0 centered at 12,12!)
    for y in range(5, 20):
        for x in range(3, 21):
            d = (((x - 12) / 7.5) ** 2 + ((y - 12) / 6.0) ** 2) ** 0.5
            if 0.80 <= d <= 1.08:
                col = GOLD_L if (x + y) <= 22 else (GOLD if (x + y) <= 27 else GOLD_S)
                put(b, x, y, col)
    # Inner golden clock tick spokes at 12, 3, 6, 9 o'clock + diagonal ticks
    put(b, 12, 7, SHINE); put(b, 12, 8, GOLD_L)
    put(b, 12, 16, GOLD); put(b, 12, 17, GOLD_S)
    put(b, 6, 12, SHINE); put(b, 7, 12, GOLD_L)
    put(b, 17, 12, GOLD_L); put(b, 18, 12, GOLD)
    # Glowing faceted violet-amethyst gems embedded on ring (concept art exact!)
    rect(b, 4, 11, 6, 14, VIOL_L); put(b, 5, 12, SHINE)
    rect(b, 18, 11, 20, 14, VIOL); put(b, 19, 12, VIOL_L)
    put(b, 12, 5, VIOL_L); put(b, 12, 19, VIOL)
    # Radiant golden-violet star core mote floating in center of ring!
    put(b, 12, 12, SHINE)
    put(b, 11, 12, GOLD_L); put(b, 13, 12, GOLD_L); put(b, 12, 11, VIOL_L); put(b, 12, 13, VIOL_L)
    return outline(b)


def compose_pair_icon(main_im: Image.Image, off_im: Image.Image, diagonal: bool = False) -> Image.Image:
    """Compose a clean 24x24 Sephiria.wiki-style pair icon."""
    canvas = Image.new("RGBA", (W_SIZE, W_SIZE), (0, 0, 0, 0))
    def tight(im: Image.Image) -> Image.Image:
        arr = np.array(im)
        ys, xs = np.where(arr[:, :, 3] > 0)
        return im.crop((int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1))

    m, o = tight(main_im), tight(off_im)
    if diagonal:
        # Scale down slightly for icon thumbnail only? No, keep crisp pixel overlap with clean diagonal offset!
        ox = max(0, 1)
        oy = max(0, 23 - o.height)
        mx = max(0, 23 - m.width)
        my = max(0, 1)
        canvas.alpha_composite(o, (ox, oy))
        canvas.alpha_composite(m, (mx, my))
        return canvas
    total_w = o.width + m.width
    if total_w <= 22:
        ox = (24 - total_w) // 2
        mx = ox + o.width
    else:
        ox = 1
        mx = max(ox + 6, 23 - m.width)
    oy = (24 - o.height) // 2
    my = (24 - m.height) // 2
    canvas.alpha_composite(o, (ox, oy))
    canvas.alpha_composite(m, (mx, my))
    return canvas


WEAPONS_SPEC = [
    {
        "num": "01", "slug": "01_guardian", "ko": "수호기사", "w_ko": "성광의 검 & 날개 방패", "w_en": "Holy Sword & Wing Shield",
        "main_fn": draw_01_sword, "off_fn": draw_01_shield,
        "equip_main_fn": draw_01_sword_equipped, "equip_off_fn": draw_01_shield_equipped,
        "grip_pivot": [12, 18], "off_pivot": [12, 12],
        # Sword projects boldly outward ~32deg into open air; compact bright-rimmed shield cleanly in front-lower corner!
        "equip_offset": [11, -3], "off_offset": [-6, 2],
        "off_in_front_on_front": True,
        "main_behind_on_front": False,
    },
    {
        "num": "02", "slug": "02_lance_knight", "ko": "랜스 창기사", "w_ko": "성전 콘 랜스 & 방패", "w_en": "Crusader Cone Lance & Shield",
        "main_fn": draw_02_lance, "off_fn": draw_01_shield,
        "equip_main_fn": draw_02_lance_equipped, "equip_off_fn": draw_01_shield_equipped,
        "grip_pivot": [12, 17], "off_pivot": [12, 12],
        # Forward-poised conical lance projecting into open air + proud compact front shield!
        "equip_offset": [10, -2], "off_offset": [-6, 2],
        "off_in_front_on_front": True,
        "main_behind_on_front": False,
    },
    {
        "num": "03", "slug": "03_hammer_knight", "ko": "성전 망치 기사", "w_ko": "성전 대망치 (대검식 어깨 파지)", "w_en": "Crusader Greathammer",
        "main_fn": draw_03_warhammer, "off_fn": None,
        "equip_main_fn": draw_03_warhammer_shoulder, "equip_off_fn": None,
        "grip_pivot": [12, 18], "off_pivot": None,
        # Full-span 45deg Crusader Greathammer crossing behind body (pommel bottom-right, giant head upper-left!)
        "equip_offset": [-2, -6], "off_offset": None,
        "off_in_front_on_front": False,
        "main_behind_on_front": True,
    },
    {
        "num": "04", "slug": "04_chronomancer", "ko": "시간술사", "w_ko": "황금 회중시계 & 천체 마법진", "w_en": "Ornate Pocket Watch & Celestial Clock",
        "main_fn": draw_04_clock_dial, "off_fn": draw_04_pocket_watch,
        "equip_main_fn": None, "equip_off_fn": None,
        "grip_pivot": [12, 12], "off_pivot": [12, 12],
        # Floating cleanly in open air on both sides (zero face/hair overlap!)
        "equip_offset": [12, -4], "off_offset": [-11, -3],
        "off_in_front_on_front": False,
        "main_behind_on_front": False,
    },
    {
        "num": "05", "slug": "05_bard", "ko": "음유시인", "w_ko": "꽃장식 황금 하프", "w_en": "Floral Golden Harp",
        "main_fn": draw_05_harp, "off_fn": None,
        "equip_main_fn": None, "equip_off_fn": None,
        "grip_pivot": [10, 15], "off_pivot": None,
        "equip_offset": [11, -1], "off_offset": None,
        "off_in_front_on_front": False,
        "main_behind_on_front": False,
    },
    {
        "num": "06", "slug": "06_alchemist", "ko": "연금술사", "w_ko": "연금술 플라스크 & 포션", "w_en": "Alchemy Flask & Potion Vials",
        "main_fn": draw_06_flask, "off_fn": draw_06_vials,
        "equip_main_fn": None, "equip_off_fn": None,
        "grip_pivot": [12, 15], "off_pivot": [12, 14],
        "equip_offset": [11, -4], "off_offset": [-11, -4],
        "off_in_front_on_front": False,
        "main_behind_on_front": False,
    },
    {
        "num": "07", "slug": "07_dual_blade", "ko": "쌍검 암살자", "w_ko": "자수정 나비 쌍검 (교차)", "w_en": "Amethyst Butterfly Twin Blades",
        "main_fn": draw_07_dagger, "off_fn": draw_07_dagger,
        "equip_main_fn": draw_07_dagger_diag_fwd, "equip_off_fn": draw_07_dagger_diag_back,
        "grip_pivot": [12, 18], "off_pivot": [12, 18],
        "equip_offset": [10, -4], "off_offset": [-9, -3],
        "off_in_front_on_front": False,
        "main_behind_on_front": False,
    },
    {
        "num": "08", "slug": "08_dragon_lancer", "ko": "용창사", "w_ko": "장대 백익 용창 (사선 파지)", "w_en": "Long White-Wing Dragon Spear",
        "main_fn": draw_08_dragon_spear, "off_fn": None,
        "equip_main_fn": draw_08_dragon_spear_equipped, "equip_off_fn": None,
        "grip_pivot": [10, 20], "off_pivot": None,
        # Graceful diagonal polearm sweeping across behind shoulder (spearhead high up-right, butt bottom-left!)
        "equip_offset": [2, -5], "off_offset": None,
        "off_in_front_on_front": False,
        "main_behind_on_front": True,
    },
    {
        "num": "09", "slug": "09_forest_archer", "ko": "숲의 궁수", "w_ko": "황금 잎 장궁 & 화살", "w_en": "Golden-Leaf Recurve Bow",
        "main_fn": draw_09_bow, "off_fn": None,
        "equip_main_fn": None, "equip_off_fn": None,
        "grip_pivot": [14, 12], "off_pivot": None,
        "equip_offset": [11, -1], "off_offset": None,
        "off_in_front_on_front": False,
        "main_behind_on_front": False,
    },
    {
        "num": "10", "slug": "10_machinist", "ko": "기공사", "w_ko": "마도 핸드캐논", "w_en": "Magitech Hand Cannon",
        "main_fn": draw_10_hand_cannon, "off_fn": None,
        "equip_main_fn": None, "equip_off_fn": None,
        "grip_pivot": [6, 15], "off_pivot": None,
        "equip_offset": [12, 0], "off_offset": None,
        "off_in_front_on_front": False,
        "main_behind_on_front": False,
    },
    {
        "num": "11", "slug": "11_nebula_mage", "ko": "성운술사", "w_ko": "대형 성운 혼천의", "w_en": "Grand Celestial Nebula Armillary",
        "main_fn": draw_11_armillary, "off_fn": None,
        "equip_main_fn": None, "equip_off_fn": None,
        "grip_pivot": [11, 20], "off_pivot": None,
        "equip_offset": [13, -4], "off_offset": None,
        "off_in_front_on_front": False,
        "main_behind_on_front": False,
    },
    {
        "num": "12", "slug": "12_causality_mage", "ko": "인과술사", "w_ko": "대형 인과의 시계 고리", "w_en": "Grand Causality Time Rings",
        "main_fn": draw_12_time_ring, "off_fn": draw_12_time_ring,
        "equip_main_fn": None, "equip_off_fn": None,
        "grip_pivot": [12, 12], "off_pivot": [12, 12],
        "equip_offset": [12, -3], "off_offset": [-12, -1],
        "off_in_front_on_front": False,
        "main_behind_on_front": False,
    },
]


def composite_equipped(
    body_im: Image.Image,
    w_spec: dict,
    main_im: Image.Image,
    off_im: Image.Image | None,
    dk: str,
    dy: int = 0,
) -> Image.Image:
    """
    Composite separate weapon sprite(s) onto an unarmed 24x24 Sephiria body inside a roomy 44x44 canvas.
    Body sits at (10, 14) -> feet bottom = y=35 (14px headroom + 10px side wings for zero clipping!).
    """
    canvas = Image.new("RGBA", (EQ_SIZE, EQ_SIZE), (0, 0, 0, 0))
    bx, by = 10, 14
    cx, cy = 22, 30  # Character chest/hand center reference inside 44x44
    facing_right = dk in ("front_right", "back_right")
    is_back = dk in ("back_left", "back_right")

    m_use = main_im.copy()
    if not facing_right:
        m_use = m_use.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
    ox_m, oy_m = w_spec["equip_offset"]
    if not facing_right:
        ox_m = -ox_m
    mx = cx + ox_m - m_use.width // 2
    my = cy + oy_m + dy - m_use.height // 2

    o_use = None
    ox = oy = 0
    if off_im is not None and w_spec["off_offset"] is not None:
        o_use = off_im.copy()
        if not facing_right:
            o_use = o_use.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
        ox_o, oy_o = w_spec["off_offset"]
        if not facing_right:
            ox_o = -ox_o
        ox = cx + ox_o - o_use.width // 2
        oy = cy + oy_o + dy - o_use.height // 2

    # Exact Unity-style sortingOrder layering per direction!
    if is_back:
        # On back views: weapons held behind the body except shoulder-rested greatsword-hammer (03) which rests ON her back!
        if w_spec.get("main_behind_on_front"):
            # 03 Hammer resting across her back -> visible ON TOP of her back when viewed from behind!
            canvas.alpha_composite(body_im, (bx, by))
            canvas.alpha_composite(m_use, (mx, my))
        else:
            if o_use is not None:
                canvas.alpha_composite(o_use, (ox, oy))
            canvas.alpha_composite(m_use, (mx, my))
            canvas.alpha_composite(body_im, (bx, by))
    else:
        # On front views (`front_right` / `front_left`):
        # - 01/02 shields render IN FRONT of body (`off_in_front_on_front=True`)!
        # - 03 shoulder hammer renders BEHIND shoulder (`main_behind_on_front=True`)!
        if o_use is not None and not w_spec.get("off_in_front_on_front"):
            canvas.alpha_composite(o_use, (ox, oy))
        if w_spec.get("main_behind_on_front"):
            canvas.alpha_composite(m_use, (mx, my))
        canvas.alpha_composite(body_im, (bx, by))
        if o_use is not None and w_spec.get("off_in_front_on_front"):
            canvas.alpha_composite(o_use, (ox, oy))
        if not w_spec.get("main_behind_on_front"):
            canvas.alpha_composite(m_use, (mx, my))

    return canvas


def build_weapons_catalog(built: list[dict]):
    """Build crisp 4x3 Weapon Catalog PNG showing standalone Sephiria weapon + live 40x40 equipped preview."""
    f_title = load_font(22, bold=True)
    f_sub = load_font(13, bold=False)
    f_name = load_font(14, bold=True)
    f_tag = load_font(11, bold=False)

    cols, rows = 4, 3
    cw, ch = 266, 224
    W = 28 + cols * cw + (cols - 1) * 12
    H = 76 + rows * (ch + 12) + 16
    img = Image.new("RGBA", (W, H), (22, 28, 26, 255))
    dr = ImageDraw.Draw(img)
    dr.text((16, 14), "ASTELLA · 세피리아(Sephiria) 스타일 별도 무기 도트 12세트 (캐릭터-무기 분리 대비 강화판)", fill=(242, 212, 130, 255), font=f_title)
    dr.text((16, 44), "차분한 2블록 본체 대비 · #ffffff 고휘도 무기 하이라이트 + #100c18 외곽선 · 바깥 사선 돌출(01·02·03·07·08) · 허공 이격 배치(04·05·06·10·11·12)", fill=(164, 198, 162, 255), font=f_sub)

    for idx, item in enumerate(built):
        c, r = idx % cols, idx // cols
        x0 = 14 + c * (cw + 12)
        y0 = 74 + r * (ch + 12)
        dr.rounded_rectangle([x0, y0, x0 + cw, y0 + ch], radius=10, fill=(32, 40, 36, 255), outline=(78, 102, 76, 255))
        dr.rounded_rectangle([x0 + 10, y0 + 10, x0 + 36, y0 + 28], radius=5, fill=(238, 198, 96, 255))
        dr.text((x0 + 15, y0 + 11), item["num"], fill=(24, 18, 30, 255), font=f_tag)
        dr.text((x0 + 42, y0 + 11), item["ko"], fill=(246, 242, 232, 255), font=f_name)

        # Left box: Standalone Weapon Icon
        wx, wy = x0 + 10, y0 + 36
        dr.rounded_rectangle([wx, wy, wx + 112, wy + 130], radius=8, fill=(92, 72, 48, 255), outline=(128, 102, 68, 255))
        icon = Image.open(NAT_DIR / f"{item['slug']}_weapon_icon.png").convert("RGBA")
        # Scale cleanly (3x for 32px spear, 4x for 24px icons)
        sc = 3 if max(icon.width, icon.height) > 24 else 4
        ir = icon.resize((icon.width * sc, icon.height * sc), Image.Resampling.NEAREST)
        img.alpha_composite(ir, (wx + (112 - ir.width) // 2, wy + 18 + (108 - ir.height) // 2))
        dr.text((wx + 5, wy + 3), f"무기 ({icon.width}×{icon.height})", fill=(236, 224, 198, 255), font=f_tag)

        # Right box: Live Equipped Preview (44x44 scaled 3x = 132px, centered cleanly inside 128px box!)
        ex, ey = x0 + 128, y0 + 36
        dr.rounded_rectangle([ex, ey, ex + 128, ey + 130], radius=8, fill=(74, 106, 66, 255), outline=(104, 144, 92, 255))
        dr.ellipse([ex + 44, ey + 106, ex + 84, ey + 114], fill=(54, 78, 48, 255))
        eq_im = item["_eq_fr"].resize((EQ_SIZE * 3, EQ_SIZE * 3), Image.Resampling.NEAREST)
        img.alpha_composite(eq_im, (ex + (128 - eq_im.width) // 2, ey + 5))
        dr.text((ex + 5, ey + 3), "장착 결합 (FR)", fill=(230, 246, 224, 255), font=f_tag)

        dr.text((x0 + 12, y0 + 174), item["w_ko"], fill=(244, 218, 140, 255), font=f_tag)
        parts_lbl = "주무기 + 보조무기" if item["hasOffhand"] else "단일 무기"
        dr.text((x0 + 12, y0 + 194), f"{parts_lbl} · {item['colors']}색 · 피벗 {item['gripPivot']}", fill=(168, 198, 170, 255), font=f_tag)

    out_p = WEAP_ROOT / "Preview-Sephiria12-Weapons-Catalog.png"
    img.convert("RGB").save(out_p)
    print("Saved Sephiria weapons catalog:", out_p)


def build_equipped_4dir_audit(built: list[dict]):
    """Build 4-direction equipped visual audit sheet (FR, FL, BL, BR) for all 12 characters (zero text clipping!)."""
    f_hdr = load_font(20, bold=True)
    f_name = load_font(13, bold=True)
    f_sub = load_font(11, bold=False)
    dirs = [("front_right", "정면우"), ("front_left", "정면좌"), ("back_left", "후면좌"), ("back_right", "후면우")]
    cw, ch = 540, 112
    W = 28 + 2 * cw + 12
    H = 62 + 6 * (ch + 8) + 12
    img = Image.new("RGBA", (W, H), (22, 28, 26, 255))
    dr = ImageDraw.Draw(img)
    dr.text((16, 14), "ASTELLA · 세피리아 본체-무기 분리 대비 강화 대각 4방향 장착 검수판 (FR · FL · BL · BR)", fill=(242, 212, 130, 255), font=f_hdr)
    for idx, item in enumerate(built):
        col, row = idx // 6, idx % 6
        x0 = 14 + col * (cw + 12)
        y0 = 56 + row * (ch + 8)
        dr.rounded_rectangle([x0, y0, x0 + cw, y0 + ch], radius=8, fill=(32, 40, 36, 255), outline=(74, 98, 74, 255))
        dr.text((x0 + 10, y0 + 24), f"{item['num']} {item['ko']}", fill=(246, 242, 232, 255), font=f_name)
        dr.text((x0 + 10, y0 + 50), item["w_ko"][:18], fill=(236, 206, 128, 255), font=f_sub)
        for ci, (dk, dko) in enumerate(dirs):
            sx = x0 + 150 + ci * 96
            dr.rounded_rectangle([sx, y0 + 8, sx + 92, y0 + 104], radius=6, fill=(96, 74, 48, 255), outline=(126, 100, 68, 255))
            dr.ellipse([sx + 31, y0 + 83, sx + 61, y0 + 89], fill=(72, 52, 34, 255))
            sp = item["_eq_idle_all"][dk][0].resize((EQ_SIZE * 2, EQ_SIZE * 2), Image.Resampling.NEAREST)
            img.alpha_composite(sp, (sx + 2, y0 + 16))
            dr.text((sx + 5, y0 + 10), dko, fill=(242, 228, 198, 255), font=f_sub)
    out_p = WEAP_ROOT / "Preview-Sephiria12-Equipped-4Dir.png"
    img.convert("RGB").save(out_p)
    print("Saved 4-dir equipped audit:", out_p)


def build_equipped_village_diorama(built: list[dict]):
    """Build cozy Sephiria-palette in-world diorama PNG (4x) to directly verify character-vs-weapon readability on grass & dirt!"""
    sw, sh = 216, 112
    bg = np.zeros((sh, sw, 4), dtype=np.uint8)
    GRASS_D, GRASS_M = (74, 108, 66, 255), (94, 132, 78, 255)
    DIRT_M, DIRT_D, DIRT_L = (124, 90, 56, 255), (104, 74, 46, 255), (140, 104, 68, 255)
    STONE_L, STONE_D, STONE_O = (146, 152, 162, 255), (112, 118, 130, 255), (76, 82, 94, 255)
    bg[:, :] = GRASS_D
    rng = np.random.default_rng(77)
    for _ in range(220):
        bg[int(rng.integers(0, sh)), int(rng.integers(0, sw))] = GRASS_M
    for y in range(26, 86):
        for x in range(10, sw - 10):
            if (x < 18 or x > sw - 18) and (y < 32 or y > 80):
                continue
            bg[y, x] = DIRT_M
    for x in range(12, sw - 12, 3):
        dy = int((x * 7) % 3)
        bg[25:27 + dy, x:x + 2] = GRASS_M
        bg[84 - dy:87, x:x + 2] = GRASS_M
    for pcx in (38, 86, 134, 182):
        pcy = 58
        for yy in range(pcy - 7, pcy + 8):
            for xx in range(pcx - 8, pcx + 9):
                d2 = ((xx - pcx) / 8.0) ** 2 + ((yy - pcy) / 6.0) ** 2
                if d2 <= 1.0:
                    bg[yy, xx] = STONE_L if d2 < 0.72 else STONE_D
                    if d2 < 0.14:
                        bg[yy, xx] = STONE_O
    for fx, fy in [(10, 12), (20, 8), (196, 10), (204, 18), (16, 98), (198, 96)]:
        bg[fy, fx] = GOLD
        for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
            bg[fy + dy, fx + dx] = IVORY

    by_slug = {b["slug"]: b for b in built}
    placements = [
        ("05_bard",           28, 36, "front_right"),
        ("06_alchemist",      74, 36, "front_right"),
        ("07_dual_blade",    122, 36, "front_left"),
        ("08_dragon_lancer", 174, 36, "front_left"),
        ("01_guardian",       38, 58, "front_right"),
        ("02_lance_knight",   86, 58, "front_right"),
        ("03_hammer_knight", 134, 58, "front_left"),
        ("04_chronomancer",  182, 58, "front_left"),
        ("09_forest_archer",  36, 82, "front_right"),
        ("10_machinist",      84, 82, "front_right"),
        ("11_nebula_mage",   134, 82, "front_left"),
        ("12_causality_mage",184, 82, "front_left"),
    ]
    frame = Image.fromarray(bg, "RGBA")
    dr = ImageDraw.Draw(frame)
    for slug, cx, cy, dk in sorted(placements, key=lambda t: t[2]):
        sh_col = (84, 88, 98, 255) if cy == 58 else (88, 62, 38, 255)
        dr.ellipse([cx - 5, cy - 1, cx + 5, cy + 1], fill=sh_col)
        sp = by_slug[slug]["_eq_idle_all"][dk][0]
        frame.alpha_composite(sp, (cx - EQ_SIZE // 2, cy - 35))

    out_p = WEAP_ROOT / "Preview-Sephiria12-Equipped-Diorama.png"
    frame.resize((sw * 4, sh * 4), Image.Resampling.NEAREST).convert("RGB").save(out_p)
    print("Saved Sephiria equipped in-world diorama:", out_p)


def build_equipped_walk_gif(built: list[dict]):
    """Build animated GIF showing all 12 unarmed characters walking with their separate weapons attached."""
    cols, rows = 4, 3
    cw, ch = 166, 178
    W = 24 + cols * cw + (cols - 1) * 10
    H = 68 + rows * (ch + 10) + 14
    f_hdr = load_font(20, bold=True)
    f_name = load_font(13, bold=True)
    f_sub = load_font(11, bold=False)

    gframes = []
    for fi in range(4):
        canvas = Image.new("RGBA", (W, H), (22, 28, 26, 255))
        dr = ImageDraw.Draw(canvas)
        dr.text((16, 14), "ASTELLA · 세피리아 본체 + 별도 무기 결합 걷기 미리보기 (4F · 8fps)", fill=(242, 212, 130, 255), font=f_hdr)
        dr.text((16, 42), "차분한 본체 대비 + 사선/허공 돌출 무기 스프라이트 실시간 결합", fill=(164, 198, 162, 255), font=f_sub)
        for idx, item in enumerate(built):
            c, r = idx % cols, idx // cols
            x0 = 12 + c * (cw + 10)
            y0 = 66 + r * (ch + 10)
            dr.rounded_rectangle([x0, y0, x0 + cw, y0 + ch], radius=9, fill=(32, 40, 36, 255), outline=(74, 98, 74, 255))
            dr.rounded_rectangle([x0 + 8, y0 + 8, x0 + cw - 8, y0 + 132], radius=7, fill=(104, 78, 50, 255))
            dr.ellipse([x0 + 59, y0 + 109, x0 + 107, y0 + 117], fill=(76, 56, 36, 255))
            eq_f = item["_eq_walk"][fi].resize((EQ_SIZE * 3, EQ_SIZE * 3), Image.Resampling.NEAREST)
            canvas.alpha_composite(eq_f, (x0 + (cw - eq_f.width) // 2, y0 + 4))
            dr.text((x0 + 12, y0 + 138), f"{item['num']} {item['ko']}", fill=(246, 242, 232, 255), font=f_name)
            dr.text((x0 + 12, y0 + 157), item["w_ko"][:16], fill=(236, 206, 128, 255), font=f_sub)
        gframes.append(canvas.convert("P", palette=Image.Palette.ADAPTIVE, colors=192))

    out_gif = WEAP_ROOT / "Preview-Sephiria12-Equipped-Walk.gif"
    gframes[0].save(out_gif, save_all=True, append_images=gframes[1:], duration=125, loop=0, optimize=True)
    print("Saved Sephiria equipped walk GIF:", out_gif)


def png_b64(im: Image.Image) -> str:
    buf = io.BytesIO()
    im.save(buf, format="PNG")
    return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode("ascii")


def update_sephiria_viewer_with_weapons(built: list[dict]):
    """Upgrade sephiria-tiny-12chars.html & index.html with updated 40x40 equipped sprites + Weapon Catalog."""
    roster_info = json.loads((SEPH_ROOT / "roster_manifest.json").read_text(encoding="utf-8"))
    dirs_meta = [
        {"key": "front_right", "ko": "정면 오른쪽", "tag": "FR (SE)"},
        {"key": "front_left",  "ko": "정면 왼쪽",   "tag": "FL (SW)"},
        {"key": "back_left",   "ko": "후면 왼쪽",   "tag": "BL (NW)"},
        {"key": "back_right",  "ko": "후면 오른쪽", "tag": "BR (NE)"},
    ]
    w_by_slug = {b["slug"]: b for b in built}

    payload = []
    for info in roster_info:
        slug = info["slug"]
        wb = w_by_slug[slug]
        idle_u, walk_u, idle_e, walk_e = {}, {}, {}, {}
        for d in dirs_meta:
            dk = d["key"]
            idle_u[dk] = [png_b64(Image.open(SEPH_ROOT / slug / "Idle-4F" / "Frames-24px" / f"{slug}_tiny_{dk}_f{fi:02d}.png").convert("RGBA")) for fi in range(4)]
            walk_u[dk] = [png_b64(Image.open(SEPH_ROOT / slug / "Walk-4F" / "Frames-24px" / f"{slug}_walk_{dk}_f{fi:02d}.png").convert("RGBA")) for fi in range(4)]
            idle_e[dk] = [png_b64(im) for im in wb["_eq_idle_all"][dk]]
            walk_e[dk] = [png_b64(im) for im in wb["_eq_walk_all"][dk]]

        main_im = Image.open(NAT_DIR / f"{slug}_mainhand.png").convert("RGBA")
        payload.append({
            "num": info["num"], "slug": slug, "ko": info["ko"], "en": info["en"],
            "role": info["role"], "colors": info["sharedColors"],
            "w_ko": wb["w_ko"], "w_en": wb["w_en"], "w_colors": wb["colors"],
            "w_size": f"{main_im.width}×{main_im.height}",
            "hasOffhand": wb["hasOffhand"],
            "weaponIcon": png_b64(Image.open(NAT_DIR / f"{slug}_weapon_icon.png").convert("RGBA")),
            "weaponMain": png_b64(main_im),
            "weaponMainW": main_im.width, "weaponMainH": main_im.height,
            "weaponOff": png_b64(Image.open(NAT_DIR / f"{slug}_offhand.png").convert("RGBA")) if wb["hasOffhand"] else "",
            "idleU": idle_u, "walkU": walk_u,
            "idleE": idle_e, "walkE": walk_e,
        })

    data_json = json.dumps(payload, ensure_ascii=False)
    dirs_json = json.dumps(dirs_meta, ensure_ascii=False)

    html = f"""<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=920" />
<title>Astella · 세피리아(Sephiria) 캐릭터 본체 + 별도 무기 12세트</title>
<style>
  * {{ box-sizing: border-box; }}
  body {{
    width: 900px; margin: 0 auto; padding: 16px 12px 42px;
    background: #171e1a; color: #f3efe4;
    font-family: 'Malgun Gothic', 'Apple SD Gothic Neo', sans-serif;
  }}
  h1 {{ margin: 0 0 6px; font-size: 20px; color: #f4d37c; }}
  h2 {{ margin: 22px 0 10px; font-size: 16px; color: #f4d37c; border-bottom: 1px solid #3c5440; padding-bottom: 6px; }}
  .sub {{ font-size: 12.5px; color: #a7c5a3; margin-bottom: 12px; }}
  .bar {{
    display: flex; flex-wrap: wrap; gap: 7px; align-items: center;
    background: #222d26; border: 1px solid #425c45; border-radius: 10px;
    padding: 9px 11px; margin-bottom: 14px;
  }}
  .bar button {{
    background: #2f4034; color: #f3efe4; border: 1px solid #557658;
    border-radius: 7px; padding: 6px 10px; font-size: 12.5px; cursor: pointer;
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
  .badge {{ background: #e8be5a; color: #1d1724; font-weight: 800; font-size: 11.5px; padding: 2px 6px; border-radius: 5px; }}
  .cname {{ font-size: 14.5px; font-weight: 700; }}
  .cmeta {{ font-size: 11px; color: #9db89a; margin-left: auto; }}
  .dirs {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 5px; }}
  .cell {{ background: #6f5235; border: 1px solid #8a6946; border-radius: 6px; padding: 4px 2px 4px; text-align: center; }}
  .cell .lbl {{ font-size: 10px; color: #f0e0c4; margin-top: 2px; }}
  .cell img {{ image-rendering: pixelated; image-rendering: crisp-edges; display: block; margin: 0 auto; }}
  .wgrid {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 9px; }}
  .wcard {{ background: #202a24; border: 1px solid #3f5842; border-radius: 10px; padding: 9px; text-align: center; }}
  .wbox {{ background: #5e4730; border: 1px solid #8a6946; border-radius: 7px; height: 108px; padding: 6px 4px; margin: 6px 0; display: flex; justify-content: center; gap: 6px; align-items: center; }}
  .wbox img {{ image-rendering: pixelated; image-rendering: crisp-edges; }}
  .wname {{ font-size: 11.5px; font-weight: 700; color: #f4d37c; }}
  .wmeta {{ font-size: 10.5px; color: #a7c5a3; margin-top: 2px; }}
</style>
</head>
<body>
  <h1>ASTELLA · 세피리아(Sephiria) 본체 + 별도 무기 도트 12세트</h1>
  <div class="sub">24×24 비무장 본체(대각 4방향 · 대기+걷기) + 별도 무기 스프라이트(sephiria.wiki/weapon 문법 + 공식 컨셉아트 충실 반영)</div>

  <div class="bar">
    <button class="ebtn active" data-eq="1">⚔️ 무기 장착 ON</button>
    <button class="ebtn" data-eq="0">🧍 비무장 본체만</button>
    <div class="sep"></div>
    <button class="mbtn active" data-m="walk">🚶 걷기 (4F)</button>
    <button class="mbtn" data-m="idle">🧍 대기 (4F)</button>
    <div class="sep"></div>
    <button id="btnPlay" class="active">▶ 재생 중</button>
    <button class="zbtn" data-z="2">2×</button>
    <button class="zbtn active" data-z="3">3×</button>
    <div class="sep"></div>
    <button class="bgbtn active" data-bg="#6f5235">흙길</button>
    <button class="bgbtn" data-bg="#4a6c42">잔디</button>
    <button class="bgbtn" data-bg="#1d2536">다크</button>
  </div>

  <div class="stage-box">
    <div class="stage-title" id="stageTitle">세피리아 광장 라이브 디오라마 — 본체 + 별도 무기 결합 순찰 중</div>
    <canvas id="diorama" width="720" height="384" style="width:720px;height:384px;"></canvas>
  </div>

  <h2>1. 별도 무기 도트 12세트 (sephiria.wiki/weapon 스타일 · 주무기 / 보조무기 분리)</h2>
  <div class="wgrid" id="weaponGrid"></div>

  <h2>2. 캐릭터별 대각 4방향 (무기 장착 ON/OFF 실시간 비교)</h2>
  <div class="grid" id="rosterGrid"></div>

<script>
const ROSTER = {data_json};
const DIRS = {dirs_json};
let equipped = true;
let mode = "walk";
let playing = true;
let zoom = 3;
let cellBg = "#6f5235";
let frameIdx = 0;
let patrolTick = 0;

function getSet(ch) {{
  if (equipped) return mode === "walk" ? ch.walkE : ch.idleE;
  return mode === "walk" ? ch.walkU : ch.idleU;
}}

const imgCache = {{}};
for (const ch of ROSTER) {{
  imgCache[ch.slug] = {{ idleU: {{}}, walkU: {{}}, idleE: {{}}, walkE: {{}} }};
  for (const d of DIRS) {{
    for (const k of ["idleU", "walkU", "idleE", "walkE"]) {{
      imgCache[ch.slug][k][d.key] = ch[k][d.key].map(src => {{ const im = new Image(); im.src = src; return im; }});
    }}
  }}
}}

const wgrid = document.getElementById("weaponGrid");
for (const ch of ROSTER) {{
  const wc = document.createElement("div");
  wc.className = "wcard";
  const mw = ch.weaponMainW * 3;
  const mh = ch.weaponMainH * 3;
  const partsHtml = ch.hasOffhand
    ? `<img src="${{ch.weaponOff}}" width="72" height="72" title="보조무기" /><img src="${{ch.weaponMain}}" width="${{mw}}" height="${{mh}}" title="주무기" />`
    : `<img src="${{ch.weaponMain}}" width="${{mw}}" height="${{mh}}" title="주무기" />`;
  wc.innerHTML = `<div style="display:flex;align-items:center;gap:5px;justify-content:center;"><span class="badge">${{ch.num}}</span><span style="font-size:12.5px;font-weight:700;">${{ch.ko}}</span></div><div class="wbox">${{partsHtml}}</div><div class="wname">${{ch.w_ko}}</div><div class="wmeta">${{ch.hasOffhand ? '주무기 + 보조무기' : '단일 무기'}} · ${{ch.w_size}} · ${{ch.w_colors}}색</div>`;
  wgrid.appendChild(wc);
}}

const grid = document.getElementById("rosterGrid");
const domImgs = [];
for (const ch of ROSTER) {{
  const card = document.createElement("div");
  card.className = "card";
  card.innerHTML = `<div class="card-hd"><span class="badge">${{ch.num}}</span><span class="cname">${{ch.ko}}</span><span class="cmeta">${{ch.w_ko}}</span></div><div class="dirs"></div>`;
  const dirsEl = card.querySelector(".dirs");
  for (const d of DIRS) {{
    const cell = document.createElement("div");
    cell.className = "cell";
    const im = document.createElement("img");
    im.width = 96;
    im.height = 96;
    im.src = getSet(ch)[d.key][0];
    domImgs.push({{ el: im, ch, dk: d.key }});
    const lbl = document.createElement("div");
    lbl.className = "lbl";
    lbl.textContent = d.ko;
    cell.appendChild(im);
    cell.appendChild(lbl);
    dirsEl.appendChild(cell);
  }}
  grid.appendChild(card);
}}

function refreshCards() {{
  const px = equipped ? Math.min({EQ_SIZE} * zoom, 100) : 24 * zoom;
  for (const item of domImgs) {{
    item.el.width = px;
    item.el.height = px;
    item.el.src = getSet(item.ch)[item.dk][frameIdx];
  }}
}}

const cv = document.getElementById("diorama");
const ctx = cv.getContext("2d");
ctx.imageSmoothingEnabled = false;

const PLACES = [
  ["05_bard",           24, 34, "front_right"],
  ["06_alchemist",      56, 34, "front_right"],
  ["07_dual_blade",     90, 34, "front_left"],
  ["08_dragon_lancer", 124, 34, "front_left"],
  ["09_forest_archer", 154, 34, "front_left"],
  ["01_guardian",       34, 51, "front_right"],
  ["02_lance_knight",   70, 51, "front_right"],
  ["03_hammer_knight", 106, 51, "front_left"],
  ["04_chronomancer",  142, 51, "front_left"],
  ["10_machinist",      40, 69, "back_right"],
  ["11_nebula_mage",    92, 69, "back_right"],
  ["12_causality_mage",142, 69, "back_left"],
];

function drawDiorama() {{
  const S = 4;
  ctx.fillStyle = "#4a6c42"; ctx.fillRect(0, 0, 720, 384);
  ctx.fillStyle = "#7c5a38"; ctx.fillRect(10 * S, 24 * S, 160 * S, 52 * S);
  ctx.fillStyle = "#5e844e";
  for (let x = 12; x < 168; x += 3) {{
    const dy = (x * 7) % 3;
    ctx.fillRect(x * S, 23 * S, 2 * S, (2 + dy) * S);
    ctx.fillRect(x * S, (74 - dy) * S, 2 * S, (3 + dy) * S);
  }}
  for (const [fx, fy] of [[8,12],[16,8],[22,16],[156,10],[166,16],[14,86],[26,90],[154,88],[168,84]]) {{
    ctx.fillStyle = "#f6f4f0"; ctx.fillRect((fx-1)*S, fy*S, 3*S, S); ctx.fillRect(fx*S, (fy-1)*S, S, 3*S);
    ctx.fillStyle = "#f0c860"; ctx.fillRect(fx*S, fy*S, S, S);
  }}
  for (const pcx of [34, 70, 106, 142]) {{
    ctx.fillStyle = "#707682"; ctx.beginPath(); ctx.ellipse(pcx*S, 51*S, 7*S, 5*S, 0, 0, Math.PI*2); ctx.fill();
    ctx.fillStyle = "#9298a2"; ctx.beginPath(); ctx.ellipse(pcx*S, 51*S, 5.5*S, 3.8*S, 0, 0, Math.PI*2); ctx.fill();
    ctx.fillStyle = "#4c525e"; ctx.fillRect((pcx-1)*S, 50*S, 2*S, 2*S);
  }}

  const key = (mode === "walk" ? "walk" : "idle") + (equipped ? "E" : "U");
  const drawList = PLACES.map(([slug, hx, hy, idleDir], idx) => {{
    if (mode === "idle") return {{ slug, cx: hx, cy: hy, dk: idleDir, fi: (frameIdx + (idx % 2)) % 4 }};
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
    ctx.fillStyle = (mode === "idle" && o.cy === 51) ? "#545862" : "#583e26";
    ctx.beginPath(); ctx.ellipse(Math.round(o.cx)*S, Math.round(o.cy)*S, 5*S, 1.5*S, 0, 0, Math.PI*2); ctx.fill();
    const im = imgCache[o.slug][key][o.dk][o.fi];
    if (im.complete) {{
      if (equipped) ctx.drawImage(im, Math.round(o.cx - {EQ_SIZE // 2})*S, Math.round(o.cy - 35)*S, {EQ_SIZE}*S, {EQ_SIZE}*S);
      else ctx.drawImage(im, Math.round(o.cx - 12)*S, Math.round(o.cy - 21)*S, 24*S, 24*S);
    }}
  }}
}}

let lastMs = 0;
function loop(ts) {{
  const stepMs = mode === "walk" ? 125 : 167;
  if (playing && ts - lastMs >= stepMs) {{
    lastMs = ts;
    frameIdx = (frameIdx + 1) % 4;
    patrolTick += 1;
    refreshCards();
    drawDiorama();
  }}
  requestAnimationFrame(loop);
}}
setTimeout(() => {{ refreshCards(); drawDiorama(); }}, 60);
requestAnimationFrame(loop);

function updateTitle() {{
  const eqTxt = equipped ? "본체 + 별도 무기 결합" : "비무장 본체 단독";
  const mTxt = mode === "walk" ? "걷기 순찰 중" : "제자리 대기 호흡 중";
  document.getElementById("stageTitle").textContent = `세피리아 광장 라이브 디오라마 — ${{eqTxt}} · ${{mTxt}}`;
}}

document.querySelectorAll(".ebtn").forEach(btn => {{
  btn.onclick = () => {{
    equipped = btn.dataset.eq === "1";
    document.querySelectorAll(".ebtn").forEach(b => b.classList.toggle("active", b === btn));
    updateTitle(); refreshCards(); drawDiorama();
  }};
}});
document.querySelectorAll(".mbtn").forEach(btn => {{
  btn.onclick = () => {{
    mode = btn.dataset.m;
    document.querySelectorAll(".mbtn").forEach(b => b.classList.toggle("active", b === btn));
    updateTitle(); refreshCards(); drawDiorama();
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
    refreshCards();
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
        p = SEPH_ROOT / fn
        p.write_text(html, encoding="utf-8")
        print("Updated Sephiria HTML viewer with Weapons:", p)


def main():
    # Clean NAT_DIR so removed offhands (like 10_machinist_offhand.png) don't linger!
    if NAT_DIR.exists():
        shutil.rmtree(NAT_DIR)
    NAT_DIR.mkdir(parents=True, exist_ok=True)
    built = []
    manifest = []
    dirs = ["front_right", "front_left", "back_left", "back_right"]

    for spec in WEAPONS_SPEC:
        slug = spec["slug"]
        main_im = spec["main_fn"]()
        main_im.save(NAT_DIR / f"{slug}_mainhand.png", format="PNG")
        off_im = spec["off_fn"]() if spec["off_fn"] is not None else None
        if off_im is not None:
            off_im.save(NAT_DIR / f"{slug}_offhand.png", format="PNG")
            icon_im = compose_pair_icon(main_im, off_im, diagonal=(slug == "12_causality_mage"))
        else:
            icon_im = main_im.copy()
        icon_im.save(NAT_DIR / f"{slug}_weapon_icon.png", format="PNG")

        # Also save dedicated angled/carry variants if defined (03 shoulder hammer, 07 diagonal daggers!)
        eq_main_im = spec["equip_main_fn"]() if spec["equip_main_fn"] is not None else main_im
        eq_off_im = spec["equip_off_fn"]() if spec["equip_off_fn"] is not None else off_im
        if spec["equip_main_fn"] is not None:
            eq_main_im.save(NAT_DIR / f"{slug}_mainhand_equipped.png", format="PNG")
        if spec["equip_off_fn"] is not None:
            eq_off_im.save(NAT_DIR / f"{slug}_offhand_equipped.png", format="PNG")

        cols = set()
        for im_c in ([main_im, off_im] if off_im is not None else [main_im]):
            arr = np.asarray(im_c)
            fg = arr[:, :, 3] > 0
            for c in np.unique(arr[fg][:, :3], axis=0):
                cols.add(tuple(int(v) for v in c))

        eq_idle_all, eq_walk_all = {}, {}
        idle_bob = [0, -1, 0, 1]
        walk_bob = [0, -1, 0, -1]
        for dk in dirs:
            eq_idle_all[dk] = [
                composite_equipped(
                    Image.open(SEPH_ROOT / slug / "Idle-4F" / "Frames-24px" / f"{slug}_tiny_{dk}_f{fi:02d}.png").convert("RGBA"),
                    spec, eq_main_im, eq_off_im, dk, dy=idle_bob[fi]
                )
                for fi in range(4)
            ]
            eq_walk_all[dk] = [
                composite_equipped(
                    Image.open(SEPH_ROOT / slug / "Walk-4F" / "Frames-24px" / f"{slug}_walk_{dk}_f{fi:02d}.png").convert("RGBA"),
                    spec, eq_main_im, eq_off_im, dk, dy=walk_bob[fi]
                )
                for fi in range(4)
            ]

        entry = {
            "num": spec["num"], "slug": slug, "ko": spec["ko"],
            "w_ko": spec["w_ko"], "w_en": spec["w_en"],
            "nativeSize": [main_im.width, main_im.height],
            "colors": len(cols),
            "hasOffhand": off_im is not None,
            "offInFrontOnFrontView": spec.get("off_in_front_on_front", False),
            "mainBehindOnFrontView": spec.get("main_behind_on_front", False),
            "gripPivot": spec["grip_pivot"],
            "offPivot": spec["off_pivot"],
            "mainhandPng": f"Weapons/Native-24px/{slug}_mainhand.png",
            "offhandPng": f"Weapons/Native-24px/{slug}_offhand.png" if off_im is not None else None,
            "iconPng": f"Weapons/Native-24px/{slug}_weapon_icon.png",
        }
        manifest.append(entry)
        built.append({
            **entry,
            "_eq_fr": eq_idle_all["front_right"][0],
            "_eq_walk": eq_walk_all["front_right"],
            "_eq_idle_all": eq_idle_all,
            "_eq_walk_all": eq_walk_all,
        })
        print(f"[{spec['num']}] {spec['ko']} -> {spec['w_ko']} ({main_im.width}x{main_im.height}, {len(cols)} colors, offhand={off_im is not None})")

    (WEAP_ROOT / "weapons_manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    build_weapons_catalog(built)
    build_equipped_4dir_audit(built)
    build_equipped_village_diorama(built)
    build_equipped_walk_gif(built)
    update_sephiria_viewer_with_weapons(built)
    print("ALL 12 SEPHIRIA HIGH-SEPARATION WEAPONS BUILT & EQUIPPED SUCCESSFULLY!")


if __name__ == "__main__":
    main()
