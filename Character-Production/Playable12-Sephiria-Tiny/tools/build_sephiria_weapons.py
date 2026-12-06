"""
Build all 12 Astella Playable Character Weapons in authentic Sephiria.wiki pixel-art grammar (24x24 native).
- Learned directly from sephiria.wiki/weapon (17x20 logical scale inside 24x24, crisp 1px dark outline #14101c,
  6-11 punchy high-contrast colors, pure white specular edge shines, vertical upright melee / horizontal ranged).
- 100% faithful to each character's official Astella concept art (01_수호기사 .. 12_인과술사).
- Exports separate mainhand/offhand PNGs + Sephiria-wiki style catalog + live equipped preview composited
  dynamically onto the unarmed Sephiria character bodies!
"""
from __future__ import annotations

import base64
import io
import json
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont

REPO_ROOT = Path(__file__).resolve().parents[3]
SEPH_ROOT = REPO_ROOT / "Character-Production" / "Playable12-Sephiria-Tiny"
WEAP_ROOT = SEPH_ROOT / "Weapons"
NAT_DIR = WEAP_ROOT / "Native-24px"
W_SIZE = 24

# Sephiria-wiki crisp pure-dark outline & rich high-contrast palette
OUT   = (20, 16, 28, 255)      # #14101c (matches sephiria.wiki bold 1px outline)
SHINE = (252, 252, 250, 255)   # specular white edge shine
IVORY = (242, 236, 224, 255)
SILV  = (196, 206, 222, 255)
SILV_S= (124, 136, 162, 255)
STEEL = (78, 86, 110, 255)
NAVY  = (42, 60, 114, 255)
NAVY_D= (26, 38, 76, 255)
GOLD_L= (254, 228, 132, 255)
GOLD  = (238, 190, 82, 255)
GOLD_S= (176, 126, 44, 255)
BLUE_L= (132, 214, 254, 255)
BLUE  = (68, 152, 236, 255)
BLUE_D= (38, 84, 168, 255)
CYAN_L= (166, 246, 254, 255)
CYAN  = (72, 206, 242, 255)
VIOL_L= (210, 174, 252, 255)
VIOL  = (146, 100, 218, 255)
VIOL_D= (88, 54, 152, 255)
WOOD_L= (184, 126, 78, 255)
WOOD  = (138, 86, 50, 255)
WOOD_D= (88, 52, 32, 255)
CORAL = (244, 142, 136, 255)
LEAF  = (112, 162, 86, 255)
AMBR_L= (254, 234, 146, 255)
AMBR  = (244, 190, 74, 255)
MINT  = (96, 218, 198, 255)
DARK_G= (46, 42, 58, 255)


def load_font(size: int, bold: bool = False):
    for p in (
        [r"C:\Windows\Fonts\malgunbd.ttf", r"C:\Windows\Fonts\segoeui.ttf"]
        if bold
        else [r"C:\Windows\Fonts\malgun.ttf", r"C:\Windows\Fonts\segoeui.ttf"]
    ):
        if Path(p).exists():
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def new_buf() -> np.ndarray:
    return np.zeros((W_SIZE, W_SIZE, 4), dtype=np.uint8)


def put(buf: np.ndarray, x: int, y: int, col):
    if 0 <= x < W_SIZE and 0 <= y < W_SIZE:
        buf[y, x] = col


def rect(buf: np.ndarray, x0: int, y0: int, x1: int, y1: int, col):
    x0c, x1c = max(0, x0), min(W_SIZE, x1)
    y0c, y1c = max(0, y0), min(W_SIZE, y1)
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
    """01 수호기사: 성광의 검 (Slender ivory-silver blade, winged gold crossguard + sapphire gem, navy grip)."""
    b = new_buf()
    # Slender radiant holy blade (y=3..14, x=11..12)
    put(b, 11, 3, SHINE)
    put(b, 12, 3, IVORY)
    for y in range(4, 15):
        put(b, 11, y, SHINE if y < 12 else IVORY)
        put(b, 12, y, GOLD_L if y in (12, 13) else SILV)
    # Ornate winged gold crossguard (y=14..16, x=8..15) + sapphire diamond core
    rect(b, 9, 15, 15, 16, GOLD)
    put(b, 8, 14, GOLD_L); put(b, 15, 14, GOLD_L)
    put(b, 9, 14, GOLD);   put(b, 14, 14, GOLD)
    put(b, 10, 16, GOLD_S); put(b, 13, 16, GOLD_S)
    put(b, 11, 15, BLUE_L); put(b, 12, 15, BLUE)
    # Dark-navy wrapped grip & gold pommel (y=16..20)
    rect(b, 11, 16, 13, 20, NAVY)
    put(b, 12, 17, NAVY_D); put(b, 12, 18, NAVY_D)
    rect(b, 11, 20, 13, 21, GOLD)
    put(b, 11, 20, GOLD_L)
    return outline(b)


def draw_01_shield() -> Image.Image:
    """01 수호기사 / 02 랜스 창기사: 성광 날개 방패 (White-gold rimmed navy kite shield with golden wing crest)."""
    b = new_buf()
    # Outer white-and-gold kite shield silhouette (x=7..16, y=5..19)
    rect(b, 9, 5, 15, 6, GOLD_L)
    rect(b, 8, 6, 16, 15, IVORY)
    rect(b, 9, 15, 15, 17, IVORY)
    rect(b, 10, 17, 14, 19, GOLD)
    rect(b, 11, 19, 13, 20, GOLD_S)
    # Gold outer border highlights
    rect(b, 7, 7, 8, 14, GOLD)
    rect(b, 16, 7, 17, 14, GOLD_S)
    put(b, 11, 5, GOLD); put(b, 12, 5, GOLD_L)
    # Deep royal-navy interior
    rect(b, 9, 7, 15, 15, NAVY)
    rect(b, 10, 15, 14, 17, NAVY_D)
    # Golden winged spearhead crest inside shield!
    for y in range(8, 16):
        put(b, 11, y, GOLD_L if y < 12 else GOLD)
        put(b, 12, y, GOLD if y < 13 else GOLD_S)
    put(b, 10, 11, GOLD_L); put(b, 13, 11, GOLD)
    put(b, 10, 12, GOLD);   put(b, 13, 12, GOLD)
    put(b, 10, 13, GOLD_S); put(b, 13, 13, GOLD_S)
    return outline(b)


def draw_02_lance() -> Image.Image:
    """02 랜스 창기사: 성전 콘 랜스 (White conical jousting lance with 2 gold bands, navy-clover guard, navy shaft)."""
    b = new_buf()
    # Sharp white conical lance tip -> wide cone base (y=2..12)
    put(b, 11, 2, SHINE); put(b, 12, 2, IVORY)
    put(b, 11, 3, SHINE); put(b, 12, 3, IVORY)
    rect(b, 10, 4, 14, 6, IVORY); put(b, 11, 4, SHINE); put(b, 13, 5, SILV)
    # First gold ring band (y=6)
    rect(b, 10, 6, 14, 7, GOLD); put(b, 10, 6, GOLD_L); put(b, 13, 6, GOLD_S)
    # Mid white cone (y=7..9)
    rect(b, 9, 7, 15, 10, IVORY); rect(b, 10, 7, 12, 10, SHINE); rect(b, 14, 7, 15, 10, SILV)
    # Second gold band (y=10)
    rect(b, 9, 10, 15, 11, GOLD); put(b, 9, 10, GOLD_L); put(b, 14, 10, GOLD_S)
    # Scalloped gold guard + royal-navy arch with tiny white clover (y=11..13)
    rect(b, 8, 11, 16, 13, GOLD)
    rect(b, 10, 11, 14, 13, NAVY)
    put(b, 11, 12, SHINE); put(b, 12, 12, IVORY)
    rect(b, 8, 13, 16, 14, GOLD_S); put(b, 9, 13, GOLD_L)
    # Dark-navy shaft + gold counterweight + white bottom spike (y=14..21)
    rect(b, 11, 14, 13, 19, NAVY_D); put(b, 11, 15, NAVY); put(b, 11, 17, NAVY)
    rect(b, 10, 19, 14, 20, GOLD)
    put(b, 11, 20, IVORY); put(b, 12, 20, SILV)
    put(b, 11, 21, SHINE)
    return outline(b)


def draw_03_warhammer() -> Image.Image:
    """03 성전 망치 기사: 성전 대망치 (Massive white-navy-gold chamfered hammer head with blue star core + long navy shaft)."""
    b = new_buf()
    # Heavy chamfered hammer head (y=3..11, x=4..19)
    rect(b, 5, 3, 19, 11, IVORY)
    rect(b, 4, 4, 20, 10, IVORY)
    # Thick outer gold side caps
    rect(b, 4, 4, 6, 10, GOLD);  put(b, 4, 5, GOLD_L); put(b, 5, 9, GOLD_S)
    rect(b, 18, 4, 20, 10, GOLD_S); put(b, 19, 5, GOLD); put(b, 18, 9, GOLD_S)
    # Dark-navy inner vertical bands flanking white center face
    rect(b, 6, 3, 8, 11, NAVY);   rect(b, 7, 8, 8, 11, NAVY_D)
    rect(b, 16, 3, 18, 11, NAVY); rect(b, 17, 8, 18, 11, NAVY_D)
    # Crisp white marble face + specular top shine
    rect(b, 8, 3, 16, 5, SHINE)
    # Ornate gold 4-point cross + bright sapphire star crystal core!
    for y in range(5, 10):
        put(b, 11, y, GOLD_L if y < 7 else GOLD)
        put(b, 12, y, GOLD)
    for x in range(9, 15):
        put(b, x, 7, GOLD_L if x < 11 else GOLD)
    put(b, 11, 7, BLUE_L); put(b, 12, 7, BLUE)
    # Gold neck socket + long dark-navy wrapped shaft + faceted gold pommel (y=11..21)
    rect(b, 10, 11, 14, 13, GOLD); put(b, 10, 11, GOLD_L)
    rect(b, 11, 13, 13, 20, NAVY_D); put(b, 11, 14, NAVY); put(b, 11, 16, GOLD); put(b, 11, 18, NAVY)
    rect(b, 10, 20, 14, 21, GOLD); put(b, 11, 20, GOLD_L)
    return outline(b)


def draw_04_pocket_watch() -> Image.Image:
    """04 시간술사 보조: 열린 황금 회중시계 (Compact crisp open gold pocket watch with hinged lid & ivory dial)."""
    b = new_buf()
    # Top gold loop (y=6..8)
    rect(b, 11, 6, 13, 8, GOLD_L)
    # Hinged open lid upper-left (x=7..9, y=8..11)
    rect(b, 7, 8, 9, 11, GOLD); put(b, 8, 8, GOLD_L)
    # Compact round gold watch body (x=9..16, y=9..17)
    rect(b, 10, 9, 15, 17, GOLD)
    rect(b, 9, 10, 16, 16, GOLD)
    put(b, 15, 11, GOLD_S); put(b, 15, 14, GOLD_S)
    # Ivory watch face + crisp dark clock hands
    rect(b, 10, 11, 15, 15, SHINE)
    put(b, 12, 11, OUT); put(b, 12, 12, OUT); put(b, 12, 13, OUT); put(b, 13, 13, NAVY)
    return outline(b)


def draw_04_clock_dial() -> Image.Image:
    """04 시간술사 주무기: 부유 푸른 시계 마법진 (Compact luminous cyan-blue floating magic clock dial + gold gears)."""
    b = new_buf()
    # Compact glowing gold circular rim (x=8..16, y=8..16)
    rect(b, 10, 8, 15, 17, GOLD)
    rect(b, 8, 10, 17, 15, GOLD)
    rect(b, 9, 9, 16, 16, GOLD)
    put(b, 10, 8, GOLD_L); put(b, 15, 15, GOLD_S)
    # Luminous cyan-blue dial face
    rect(b, 10, 10, 15, 15, CYAN)
    rect(b, 10, 10, 13, 13, CYAN_L)
    # Radiant gold clock hands
    put(b, 12, 10, SHINE); put(b, 12, 11, GOLD_L); put(b, 12, 12, SHINE); put(b, 13, 12, GOLD_L); put(b, 14, 11, GOLD)
    # Tiny floating gold gear spark
    put(b, 17, 8, GOLD_L)
    return outline(b)


def draw_05_harp() -> Image.Image:
    """05 음유시인: 꽃장식 황금 하프 (Compact curved golden harp, white strings, coral-white flower & leaf)."""
    b = new_buf()
    # Curved golden harp frame (x=8..16, y=7..18)
    rect(b, 8, 7, 12, 9, GOLD_L)
    rect(b, 11, 8, 15, 10, GOLD)
    rect(b, 8, 8, 10, 18, GOLD); rect(b, 8, 8, 9, 16, GOLD_L)
    rect(b, 14, 10, 16, 16, GOLD_S); put(b, 14, 11, GOLD)
    rect(b, 8, 16, 15, 18, GOLD); rect(b, 9, 17, 14, 18, GOLD_S)
    # Crisp luminous strings (x=11, 13)
    for y in range(9, 16):
        put(b, 11, y, SHINE)
        if y >= 10:
            put(b, 13, y, IVORY)
    # White & coral blossom + sage leaf on upper-right arch
    rect(b, 14, 7, 17, 10, SHINE)
    put(b, 15, 8, CORAL)
    put(b, 13, 7, LEAF); put(b, 16, 10, LEAF)
    return outline(b)


def draw_06_flask() -> Image.Image:
    """06 연금술사 주무기: 연금술 플라스크 (Compact round glass flask filled with golden elixir + glass stirring rod)."""
    b = new_buf()
    # Glass stirring rod sticking out top-right (y=5..9)
    put(b, 14, 5, SHINE); put(b, 13, 6, SHINE); put(b, 13, 7, IVORY)
    # Flask neck & rim (y=8..11)
    rect(b, 10, 8, 14, 9, SHINE)
    rect(b, 11, 9, 13, 11, IVORY)
    # Compact round glass bulb (x=8..16, y=11..18)
    rect(b, 9, 11, 15, 18, IVORY)
    rect(b, 8, 12, 16, 17, IVORY)
    rect(b, 9, 11, 15, 14, SHINE)
    # Glowing golden-amber elixir liquid (y=14..18)
    rect(b, 8, 14, 16, 17, AMBR)
    rect(b, 9, 17, 15, 18, GOLD_S)
    rect(b, 9, 14, 14, 15, AMBR_L)
    put(b, 10, 15, SHINE); put(b, 13, 15, SHINE)
    return outline(b)


def draw_06_vials() -> Image.Image:
    """06 연금술사 보조: 포션 바이알 2종 (Compact amber & mint corked vials)."""
    b = new_buf()
    rect(b, 8, 9, 10, 11, WOOD_L); rect(b, 7, 11, 11, 18, IVORY); rect(b, 7, 13, 11, 18, AMBR); put(b, 8, 14, AMBR_L)
    rect(b, 14, 9, 16, 11, WOOD_L); rect(b, 13, 11, 17, 18, IVORY); rect(b, 13, 13, 17, 18, MINT); put(b, 14, 14, SHINE)
    return outline(b)


def draw_07_dagger() -> Image.Image:
    """07 쌍검 암살자: 자수정 나비 단검 (Sleek white-edged violet-fuller blade + gold-violet butterfly guard)."""
    b = new_buf()
    # Sharp sleek dagger blade (y=3..14)
    put(b, 11, 3, SHINE); put(b, 12, 3, IVORY)
    for y in range(4, 15):
        put(b, 10, y, SHINE if y < 12 else IVORY)
        put(b, 11, y, VIOL_L if y < 8 else VIOL)
        put(b, 12, y, VIOL if y < 11 else VIOL_D)
        put(b, 13, y, SILV)
    # Ornate butterfly-wing crossguard (gold rim + lavender-violet wings + glowing gem!)
    rect(b, 7, 14, 17, 16, GOLD)
    put(b, 7, 13, VIOL_L); put(b, 8, 14, VIOL_L); put(b, 9, 15, VIOL)
    put(b, 16, 13, VIOL_L); put(b, 15, 14, VIOL_L); put(b, 14, 15, VIOL)
    put(b, 11, 14, SHINE); put(b, 12, 14, VIOL_L); put(b, 11, 15, VIOL); put(b, 12, 15, VIOL_D)
    # Dark-plum grip & gold pommel (y=16..20)
    rect(b, 11, 16, 13, 19, DARK_G)
    rect(b, 11, 19, 13, 21, GOLD); put(b, 11, 19, GOLD_L)
    return outline(b)


def draw_08_dragon_spear() -> Image.Image:
    """08 용창사: 백익 용창 (White leaf spearhead with gold ridge, winged gold dragon guard + sky-blue gem, dark shaft)."""
    b = new_buf()
    # White leaf spearhead (y=2..9)
    put(b, 11, 2, SHINE); put(b, 12, 2, IVORY)
    rect(b, 11, 3, 13, 5, SHINE); put(b, 12, 4, GOLD_L)
    rect(b, 10, 5, 14, 9, IVORY); rect(b, 10, 5, 11, 8, SHINE); rect(b, 13, 6, 14, 9, SILV)
    put(b, 11, 6, GOLD_L); put(b, 12, 6, GOLD); put(b, 11, 7, GOLD); put(b, 12, 7, GOLD_S)
    # Upturned golden dragon-wing guard + sky-blue diamond core (y=8..11)
    put(b, 7, 8, GOLD_L); put(b, 8, 9, GOLD_L); put(b, 9, 10, GOLD)
    put(b, 16, 8, GOLD_L); put(b, 15, 9, GOLD); put(b, 14, 10, GOLD_S)
    rect(b, 9, 9, 15, 11, GOLD)
    put(b, 11, 9, BLUE_L); put(b, 12, 9, BLUE); put(b, 11, 10, BLUE); put(b, 12, 10, BLUE_D)
    # Dark charcoal-navy shaft + gold bands + white diamond butt spike (y=11..21)
    rect(b, 11, 11, 13, 19, NAVY_D); put(b, 11, 12, STEEL); put(b, 11, 15, GOLD); put(b, 12, 15, GOLD_S); put(b, 11, 17, STEEL)
    rect(b, 10, 19, 14, 20, GOLD)
    put(b, 11, 20, SHINE); put(b, 12, 20, IVORY); put(b, 11, 21, IVORY)
    return outline(b)


def draw_09_bow() -> Image.Image:
    """09 숲의 궁수: 황금 잎 장궁 & 화살 (Curved wooden recurve bow with golden leaf tips + nocked arrow, pointing right)."""
    b = new_buf()
    # Curved wooden bow limbs facing RIGHT (x=8..15, y=4..19)
    # Top golden leaf tip
    rect(b, 8, 4, 11, 6, GOLD_L); put(b, 10, 5, GOLD)
    # Upper curved wood limb
    rect(b, 11, 5, 13, 7, WOOD_L); rect(b, 12, 7, 14, 9, WOOD); rect(b, 13, 9, 15, 11, WOOD_D)
    # Central grip
    rect(b, 13, 11, 15, 14, GOLD_S); put(b, 14, 12, GOLD)
    # Lower curved wood limb
    rect(b, 13, 14, 15, 16, WOOD_D); rect(b, 12, 16, 14, 18, WOOD); rect(b, 11, 18, 13, 20, WOOD_L)
    # Bottom golden leaf tip
    rect(b, 8, 19, 11, 21, GOLD); put(b, 8, 20, GOLD_L)
    # Taut ivory bowstring (x=9, y=6..18)
    for y in range(6, 19):
        put(b, 9, y, IVORY if y % 2 == 0 else SILV)
    # Nocked arrow pointing right (y=12, x=6..20)
    rect(b, 7, 12, 18, 13, WOOD_L)
    # White arrow fletching on left
    put(b, 5, 11, SHINE); put(b, 6, 11, IVORY); put(b, 5, 13, SHINE); put(b, 6, 13, IVORY)
    # Crisp diamond silver-gold arrowhead on right!
    rect(b, 17, 11, 19, 14, SILV); put(b, 18, 12, SHINE); put(b, 19, 12, SHINE); put(b, 17, 12, GOLD_L)
    return outline(b)


def draw_10_hand_cannon() -> Image.Image:
    """10 기공사 주무기: 마도 핸드캐논 (Crisp dark-iron & gold-banded magitech blunderbuss with violet crystal chamber)."""
    b = new_buf()
    # Gold muzzle rim on RIGHT (x=17..19, y=9..14)
    rect(b, 17, 9, 20, 14, GOLD); put(b, 17, 9, GOLD_L); put(b, 18, 9, GOLD_L); put(b, 19, 13, GOLD_S)
    # Dark-iron barrel + mid gold band (x=11..17, y=10..13)
    rect(b, 11, 10, 17, 13, DARK_G); rect(b, 11, 10, 17, 11, STEEL)
    rect(b, 14, 10, 15, 13, GOLD); put(b, 14, 10, GOLD_L)
    # Receiver with glowing violet crystal chamber & gold gear accent (x=7..12, y=10..14)
    rect(b, 7, 10, 12, 14, DARK_G)
    rect(b, 9, 10, 11, 13, VIOL); put(b, 10, 10, VIOL_L); put(b, 10, 11, SHINE)
    rect(b, 7, 12, 9, 14, GOLD); put(b, 8, 13, DARK_G)
    # Pistol grip + gold butt (x=6..8, y=14..17)
    rect(b, 6, 14, 8, 17, DARK_G); rect(b, 5, 17, 8, 18, GOLD)
    return outline(b)


def draw_10_gear_core() -> Image.Image:
    """10 기공사 보조: 자수정 마도 기어 코어 (Compact brass cogwheel ring encasing faceted violet crystal)."""
    b = new_buf()
    rect(b, 9, 8, 15, 16, GOLD); rect(b, 8, 9, 16, 15, GOLD)
    put(b, 11, 7, GOLD_L); put(b, 12, 7, GOLD_L); put(b, 11, 16, GOLD_S); put(b, 12, 16, GOLD_S)
    put(b, 7, 11, GOLD_L); put(b, 7, 12, GOLD_L); put(b, 16, 11, GOLD_S); put(b, 16, 12, GOLD_S)
    rect(b, 10, 10, 14, 14, VIOL); put(b, 10, 10, SHINE); put(b, 11, 10, VIOL_L); put(b, 13, 13, VIOL_D)
    return outline(b)


def draw_11_armillary() -> Image.Image:
    """11 성운술사: 성운 혼천의 (Compact interlocking golden astrolabe rings around glowing nebula orb + floating star)."""
    b = new_buf()
    # Floating tiny 4-point golden star upper-right
    put(b, 16, 5, SHINE); put(b, 16, 4, GOLD_L); put(b, 16, 6, GOLD); put(b, 15, 5, GOLD_L); put(b, 17, 5, GOLD)
    # Compact outer golden ring (x=8..16, y=8..16)
    for x in range(10, 15):
        put(b, x, 8, GOLD_L if x < 12 else GOLD)
        put(b, x, 16, GOLD if x < 12 else GOLD_S)
    for y in range(10, 15):
        put(b, 8, y, GOLD_L if y < 12 else GOLD)
        put(b, 16, y, GOLD if y < 12 else GOLD_S)
    put(b, 9, 9, GOLD_L); put(b, 15, 9, GOLD); put(b, 9, 15, GOLD); put(b, 15, 15, GOLD_S)
    # Glowing cosmic nebula orb (x=10..14, y=10..14)
    rect(b, 10, 10, 15, 15, BLUE_D); rect(b, 11, 10, 14, 14, BLUE); put(b, 11, 11, SHINE); put(b, 13, 13, VIOL_L)
    # Diagonal equatorial golden ring
    for k in range(5):
        put(b, 10 + k, 14 - k, GOLD_L if k < 3 else GOLD)
    rect(b, 11, 17, 13, 19, GOLD)
    return outline(b)


def draw_12_time_ring() -> Image.Image:
    """12 인과술사: 인과의 황금 시계 고리 (Compact luminous golden clock-tick magic halo ring + violet gems)."""
    b = new_buf()
    for x in range(9, 15):
        put(b, x, 9, GOLD_L if x < 12 else GOLD)
        put(b, x, 15, GOLD if x < 12 else GOLD_S)
    for y in range(11, 14):
        put(b, 7, y, GOLD_L); put(b, 16, y, GOLD_S)
    put(b, 8, 10, GOLD_L); put(b, 15, 10, GOLD); put(b, 8, 14, GOLD); put(b, 15, 14, GOLD_S)
    put(b, 8, 12, VIOL_L); put(b, 15, 12, VIOL_L)
    put(b, 11, 12, SHINE); put(b, 12, 12, GOLD_L)
    return outline(b)


def compose_pair_icon(main_im: Image.Image, off_im: Image.Image, diagonal: bool = False) -> Image.Image:
    """Compose a Sephiria.wiki-style dual-weapon pair icon (cleanly separated with zero muddy overlap!)."""
    canvas = Image.new("RGBA", (W_SIZE, W_SIZE), (0, 0, 0, 0))
    def tight(im: Image.Image) -> Image.Image:
        arr = np.array(im)
        ys, xs = np.where(arr[:, :, 3] > 0)
        return im.crop((int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1))

    m = tight(main_im)
    o = tight(off_im)
    if diagonal:
        # Asymmetric diagonal float (e.g. 12 Causality twin rings!)
        canvas.alpha_composite(o, (2, 11))
        canvas.alpha_composite(m, (11, 3))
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
        "grip_pivot": [12, 18], "off_pivot": [12, 12], "equip_angle": 0, "equip_offset": [8, -2], "off_offset": [-7, 0],
    },
    {
        "num": "02", "slug": "02_lance_knight", "ko": "랜스 창기사", "w_ko": "성전 콘 랜스 & 방패", "w_en": "Crusader Cone Lance & Shield",
        "main_fn": draw_02_lance, "off_fn": draw_01_shield,
        "grip_pivot": [12, 17], "off_pivot": [12, 12], "equip_angle": 0, "equip_offset": [8, -2], "off_offset": [-7, 0],
    },
    {
        "num": "03", "slug": "03_hammer_knight", "ko": "성전 망치 기사", "w_ko": "성전 대망치", "w_en": "Crusader Warhammer",
        "main_fn": draw_03_warhammer, "off_fn": None,
        "grip_pivot": [12, 18], "off_pivot": None, "equip_angle": 0, "equip_offset": [9, -2], "off_offset": None,
    },
    {
        "num": "04", "slug": "04_chronomancer", "ko": "시간술사", "w_ko": "황금 회중시계 & 푸른 시계판", "w_en": "Pocket Watch & Magic Clock",
        "main_fn": draw_04_clock_dial, "off_fn": draw_04_pocket_watch,
        "grip_pivot": [12, 12], "off_pivot": [12, 13], "equip_angle": 0, "equip_offset": [8, -1], "off_offset": [-8, 1],
    },
    {
        "num": "05", "slug": "05_bard", "ko": "음유시인", "w_ko": "꽃장식 황금 하프", "w_en": "Floral Golden Harp",
        "main_fn": draw_05_harp, "off_fn": None,
        "grip_pivot": [10, 15], "off_pivot": None, "equip_angle": 0, "equip_offset": [8, -1], "off_offset": None,
    },
    {
        "num": "06", "slug": "06_alchemist", "ko": "연금술사", "w_ko": "연금술 플라스크 & 바이알", "w_en": "Alchemy Flask & Vials",
        "main_fn": draw_06_flask, "off_fn": draw_06_vials,
        "grip_pivot": [12, 15], "off_pivot": [12, 14], "equip_angle": 0, "equip_offset": [8, 0], "off_offset": [-8, 1],
    },
    {
        "num": "07", "slug": "07_dual_blade", "ko": "쌍검 암살자", "w_ko": "자수정 나비 쌍검", "w_en": "Amethyst Butterfly Twin Blades",
        "main_fn": draw_07_dagger, "off_fn": draw_07_dagger,
        "grip_pivot": [12, 18], "off_pivot": [12, 18], "equip_angle": 0, "equip_offset": [8, -1], "off_offset": [-7, 0],
    },
    {
        "num": "08", "slug": "08_dragon_lancer", "ko": "용창사", "w_ko": "백익 용창", "w_en": "White-Wing Dragon Spear",
        "main_fn": draw_08_dragon_spear, "off_fn": None,
        "grip_pivot": [12, 16], "off_pivot": None, "equip_angle": 0, "equip_offset": [8, -2], "off_offset": None,
    },
    {
        "num": "09", "slug": "09_forest_archer", "ko": "숲의 궁수", "w_ko": "황금 잎 장궁 & 화살", "w_en": "Golden-Leaf Recurve Bow",
        "main_fn": draw_09_bow, "off_fn": None,
        "grip_pivot": [14, 12], "off_pivot": None, "equip_angle": 0, "equip_offset": [7, -1], "off_offset": None,
    },
    {
        "num": "10", "slug": "10_machinist", "ko": "기공사", "w_ko": "마도 핸드캐논 & 기어 코어", "w_en": "Magitech Cannon & Gear Core",
        "main_fn": draw_10_hand_cannon, "off_fn": draw_10_gear_core,
        "grip_pivot": [7, 15], "off_pivot": [12, 12], "equip_angle": 0, "equip_offset": [7, 0], "off_offset": [-8, 1],
    },
    {
        "num": "11", "slug": "11_nebula_mage", "ko": "성운술사", "w_ko": "성운 혼천의", "w_en": "Celestial Nebula Armillary",
        "main_fn": draw_11_armillary, "off_fn": None,
        "grip_pivot": [12, 18], "off_pivot": None, "equip_angle": 0, "equip_offset": [8, -1], "off_offset": None,
    },
    {
        "num": "12", "slug": "12_causality_mage", "ko": "인과술사", "w_ko": "인과의 황금 시계 고리", "w_en": "Causality Golden Time Rings",
        "main_fn": draw_12_time_ring, "off_fn": draw_12_time_ring,
        "grip_pivot": [12, 12], "off_pivot": [12, 12], "equip_angle": 0, "equip_offset": [8, -2], "off_offset": [-8, 2],
    },
]


def rotate_pixel_weapon(im: Image.Image, angle_deg: float) -> Image.Image:
    if abs(angle_deg) < 1e-3:
        return im
    return im.rotate(angle_deg, resample=Image.Resampling.NEAREST, expand=False)


def composite_equipped(body_im: Image.Image, w_spec: dict, main_im: Image.Image, off_im: Image.Image | None, dk: str, dy: int = 0) -> Image.Image:
    """
    Composite separate weapon sprite(s) cleanly beside an unarmed 24x24 Sephiria body on a roomy 36x36 canvas
    so ZERO weapons ever obscure the character's face/eyes!
    """
    canvas = Image.new("RGBA", (36, 36), (0, 0, 0, 0))
    # Place 24x24 body centered at (6, 6) -> feet at y=27
    bx, by = 6, 6
    facing_right = dk in ("front_right", "back_right")
    is_back = dk in ("back_left", "back_right")

    m_rot = rotate_pixel_weapon(main_im, w_spec["equip_angle"])
    if not facing_right:
        m_rot = m_rot.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
    ox_m, oy_m = w_spec["equip_offset"]
    if not facing_right:
        ox_m = -ox_m
    mx = 18 + ox_m - 12
    my = 22 + oy_m + dy - 12

    o_im = None
    ox, oy = 0, 0
    if off_im is not None and w_spec["off_offset"] is not None:
        o_rot = off_im.copy()
        if not facing_right:
            o_rot = o_rot.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
        o_im = o_rot
        ox_o, oy_o = w_spec["off_offset"]
        if not facing_right:
            ox_o = -ox_o
        ox = 18 + ox_o - 12
        oy = 22 + oy_o + dy - 12

    if is_back:
        if o_im is not None:
            canvas.alpha_composite(o_im, (ox, oy))
        canvas.alpha_composite(m_rot, (mx, my))
        canvas.alpha_composite(body_im, (bx, by))
    else:
        if o_im is not None:
            canvas.alpha_composite(o_im, (ox, oy))
        canvas.alpha_composite(body_im, (bx, by))
        canvas.alpha_composite(m_rot, (mx, my))

    return canvas


def build_weapons_catalog(built: list[dict]):
    """Build a crisp Sephiria.wiki-style 6x2 Weapon Catalog PNG (5x = 120px display!)."""
    f_title = load_font(22, bold=True)
    f_sub = load_font(13, bold=False)
    f_name = load_font(14, bold=True)
    f_tag = load_font(11, bold=False)

    cols, rows = 4, 3
    cw, ch = 250, 206
    W = 28 + cols * cw + (cols - 1) * 12
    H = 76 + rows * (ch + 12) + 16
    img = Image.new("RGBA", (W, H), (22, 28, 26, 255))
    dr = ImageDraw.Draw(img)
    dr.text((16, 14), "ASTELLA · 세피리아(Sephiria) 스타일 별도 무기 도트 12세트 (24×24 네이티브)", fill=(242, 212, 130, 255), font=f_title)
    dr.text((16, 44), "sephiria.wiki/weapon 스타일(1px #14101c 외곽선 · 고대비 6~11색 · 직립/수평 피벗) + 공식 컨셉아트 충실 반영", fill=(164, 198, 162, 255), font=f_sub)

    for idx, item in enumerate(built):
        c, r = idx % cols, idx // cols
        x0 = 14 + c * (cw + 12)
        y0 = 74 + r * (ch + 12)
        dr.rounded_rectangle([x0, y0, x0 + cw, y0 + ch], radius=10, fill=(32, 40, 36, 255), outline=(78, 102, 76, 255))
        dr.rounded_rectangle([x0 + 10, y0 + 10, x0 + 36, y0 + 28], radius=5, fill=(238, 198, 96, 255))
        dr.text((x0 + 15, y0 + 11), item["num"], fill=(24, 18, 30, 255), font=f_tag)
        dr.text((x0 + 42, y0 + 11), item["ko"], fill=(246, 242, 232, 255), font=f_name)

        # Left box: Weapon Icon (Sephiria wiki style 4x = 96px)
        wx, wy = x0 + 12, y0 + 36
        dr.rounded_rectangle([wx, wy, wx + 106, wy + 112], radius=8, fill=(92, 72, 48, 255), outline=(128, 102, 68, 255))
        icon = Image.open(NAT_DIR / f"{item['slug']}_weapon_icon.png").convert("RGBA")
        img.alpha_composite(icon.resize((96, 96), Image.Resampling.NEAREST), (wx + 5, wy + 12))
        dr.text((wx + 5, wy + 3), "무기 단독", fill=(236, 224, 198, 255), font=f_tag)

        # Right box: Equipped live preview (Unarmed Body + Separate Weapon composited at 3x = 108px!)
        ex, ey = x0 + 124, y0 + 36
        dr.rounded_rectangle([ex, ey, ex + 114, ey + 112], radius=8, fill=(74, 106, 66, 255), outline=(104, 144, 92, 255))
        dr.ellipse([ex + 36, ey + 86, ex + 78, ey + 95], fill=(54, 78, 48, 255))
        eq_im = item["_eq_fr"]
        img.alpha_composite(eq_im.resize((108, 108), Image.Resampling.NEAREST), (ex + 3, ey + 4))
        dr.text((ex + 5, ey + 3), "장착 결합", fill=(230, 246, 224, 255), font=f_tag)

        dr.text((x0 + 12, y0 + 156), item["w_ko"], fill=(244, 218, 140, 255), font=f_tag)
        parts_lbl = "주무기 + 보조무기" if item["hasOffhand"] else "단일 무기"
        dr.text((x0 + 12, y0 + 176), f"{parts_lbl} · {item['colors']}색 · 피벗 {item['gripPivot']}", fill=(168, 198, 170, 255), font=f_tag)

    out_p = WEAP_ROOT / "Preview-Sephiria12-Weapons-Catalog.png"
    img.convert("RGB").save(out_p)
    print("Saved Sephiria weapons catalog:", out_p)


def build_equipped_walk_gif(built: list[dict]):
    """Build animated GIF showing all 12 unarmed characters walking with their separate weapons attached!"""
    cols, rows = 4, 3
    cw, ch = 152, 162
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
        dr.text((16, 42), "비무장 24×24 본체 + 별도 24×24 무기 스프라이트 실시간 레이어 결합", fill=(164, 198, 162, 255), font=f_sub)
        for idx, item in enumerate(built):
            c, r = idx % cols, idx // cols
            x0 = 12 + c * (cw + 10)
            y0 = 66 + r * (ch + 10)
            dr.rounded_rectangle([x0, y0, x0 + cw, y0 + ch], radius=9, fill=(32, 40, 36, 255), outline=(74, 98, 74, 255))
            dr.rounded_rectangle([x0 + 10, y0 + 10, x0 + cw - 10, y0 + 114], radius=7, fill=(104, 78, 50, 255))
            dr.ellipse([x0 + 52, y0 + 92, x0 + 100, y0 + 101], fill=(76, 56, 36, 255))
            eq_f = item["_eq_walk"][fi]
            canvas.alpha_composite(eq_f.resize((108, 108), Image.Resampling.NEAREST), (x0 + 22, y0 + 6))
            dr.text((x0 + 12, y0 + 120), f"{item['num']} {item['ko']}", fill=(246, 242, 232, 255), font=f_name)
            dr.text((x0 + 12, y0 + 140), item["w_ko"][:16], fill=(236, 206, 128, 255), font=f_sub)
        gframes.append(canvas.convert("P", palette=Image.Palette.ADAPTIVE, colors=192))

    out_gif = WEAP_ROOT / "Preview-Sephiria12-Equipped-Walk.gif"
    gframes[0].save(out_gif, save_all=True, append_images=gframes[1:], duration=125, loop=0, optimize=True)
    print("Saved Sephiria equipped walk GIF:", out_gif)


def png_b64(im: Image.Image) -> str:
    buf = io.BytesIO()
    im.save(buf, format="PNG")
    return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode("ascii")


def update_sephiria_viewer_with_weapons(built: list[dict]):
    """Upgrade sephiria-tiny-12chars.html & index.html with live Weapon ON/OFF equipping + Weapon Catalog!"""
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

        payload.append({
            "num": info["num"], "slug": slug, "ko": info["ko"], "en": info["en"],
            "role": info["role"], "colors": info["sharedColors"],
            "w_ko": wb["w_ko"], "w_en": wb["w_en"], "w_colors": wb["colors"],
            "hasOffhand": wb["hasOffhand"],
            "weaponIcon": png_b64(Image.open(NAT_DIR / f"{slug}_weapon_icon.png").convert("RGBA")),
            "weaponMain": png_b64(Image.open(NAT_DIR / f"{slug}_mainhand.png").convert("RGBA")),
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
  .cell {{ background: #6f5235; border: 1px solid #8a6946; border-radius: 6px; padding: 5px 2px 4px; text-align: center; }}
  .cell .lbl {{ font-size: 10px; color: #f0e0c4; margin-top: 2px; }}
  .cell img {{ image-rendering: pixelated; image-rendering: crisp-edges; display: block; margin: 0 auto; }}
  .wgrid {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 9px; }}
  .wcard {{ background: #202a24; border: 1px solid #3f5842; border-radius: 10px; padding: 9px; text-align: center; }}
  .wbox {{ background: #5e4730; border: 1px solid #8a6946; border-radius: 7px; padding: 8px 4px; margin: 6px 0; display: flex; justify-content: center; gap: 6px; align-items: center; }}
  .wbox img {{ image-rendering: pixelated; image-rendering: crisp-edges; }}
  .wname {{ font-size: 12px; font-weight: 700; color: #f4d37c; }}
  .wmeta {{ font-size: 10.5px; color: #a7c5a3; margin-top: 2px; }}
</style>
</head>
<body>
  <h1>ASTELLA · 세피리아(Sephiria) 본체 + 별도 무기 도트 12세트</h1>
  <div class="sub">24×24 비무장 본체(대각 4방향 · 대기+걷기) + 별도 24×24 무기 스프라이트(sephiria.wiki/weapon 문법 + 공식 컨셉아트 충실 반영)</div>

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

// Build weapon catalog grid
const wgrid = document.getElementById("weaponGrid");
for (const ch of ROSTER) {{
  const wc = document.createElement("div");
  wc.className = "wcard";
  const partsHtml = ch.hasOffhand
    ? `<img src="${{ch.weaponMain}}" width="72" height="72" title="주무기" /><img src="${{ch.weaponOff}}" width="72" height="72" title="보조무기" />`
    : `<img src="${{ch.weaponMain}}" width="72" height="72" title="주무기" />`;
  wc.innerHTML = `<div style="display:flex;align-items:center;gap:5px;justify-content:center;"><span class="badge">${{ch.num}}</span><span style="font-size:12.5px;font-weight:700;">${{ch.ko}}</span></div><div class="wbox">${{partsHtml}}</div><div class="wname">${{ch.w_ko}}</div><div class="wmeta">${{ch.hasOffhand ? '주무기 + 보조무기' : '단일 무기'}} · ${{ch.w_colors}}색</div>`;
  wgrid.appendChild(wc);
}}

// Build 12-char 4-dir grid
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
    im.width = 32 * zoom;
    im.height = 32 * zoom;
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
  const px = (equipped ? 36 : 24) * zoom;
  for (const item of domImgs) {{
    item.el.width = Math.min(px, 96);
    item.el.height = Math.min(px, 96);
    item.el.src = getSet(item.ch)[item.dk][frameIdx];
  }}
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
  ctx.fillStyle = "#4a6c42"; ctx.fillRect(0, 0, 720, 384);
  ctx.fillStyle = "#7c5a38"; ctx.fillRect(10 * S, 24 * S, 160 * S, 50 * S);
  ctx.fillStyle = "#5e844e";
  for (let x = 12; x < 168; x += 3) {{
    const dy = (x * 7) % 3;
    ctx.fillRect(x * S, 23 * S, 2 * S, (2 + dy) * S);
    ctx.fillRect(x * S, (72 - dy) * S, 2 * S, (3 + dy) * S);
  }}
  for (const [fx, fy] of [[8,12],[16,8],[22,16],[156,10],[166,16],[14,84],[26,88],[154,86],[168,82]]) {{
    ctx.fillStyle = "#f6f4f0"; ctx.fillRect((fx-1)*S, fy*S, 3*S, S); ctx.fillRect(fx*S, (fy-1)*S, S, 3*S);
    ctx.fillStyle = "#f0c860"; ctx.fillRect(fx*S, fy*S, S, S);
  }}
  for (const pcx of [34, 70, 106, 142]) {{
    ctx.fillStyle = "#707682"; ctx.beginPath(); ctx.ellipse(pcx*S, 49*S, 7*S, 5*S, 0, 0, Math.PI*2); ctx.fill();
    ctx.fillStyle = "#9298a2"; ctx.beginPath(); ctx.ellipse(pcx*S, 49*S, 5.5*S, 3.8*S, 0, 0, Math.PI*2); ctx.fill();
    ctx.fillStyle = "#4c525e"; ctx.fillRect((pcx-1)*S, 48*S, 2*S, 2*S);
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
    ctx.fillStyle = (mode === "idle" && o.cy === 49) ? "#545862" : "#583e26";
    ctx.beginPath(); ctx.ellipse(Math.round(o.cx)*S, Math.round(o.cy)*S, 5*S, 1.5*S, 0, 0, Math.PI*2); ctx.fill();
    const im = imgCache[o.slug][key][o.dk][o.fi];
    if (im.complete) {{
      if (equipped) ctx.drawImage(im, Math.round(o.cx - 18)*S, Math.round(o.cy - 27)*S, 36*S, 36*S);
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

        # Count unique colors across weapon sprite(s)
        cols = set()
        for im_c in ([main_im, off_im] if off_im is not None else [main_im]):
            arr = np.asarray(im_c)
            fg = arr[:, :, 3] > 0
            for c in np.unique(arr[fg][:, :3], axis=0):
                cols.add(tuple(int(v) for v in c))

        # Precompute live equipped Idle + Walk frames across all 4 diagonal dirs (32x32 runtime composite!)
        eq_idle_all, eq_walk_all = {}, {}
        idle_bob = [0, -1, 0, 1]
        walk_bob = [0, -1, 0, -1]
        for dk in dirs:
            eq_idle_all[dk] = [
                composite_equipped(
                    Image.open(SEPH_ROOT / slug / "Idle-4F" / "Frames-24px" / f"{slug}_tiny_{dk}_f{fi:02d}.png").convert("RGBA"),
                    spec, main_im, off_im, dk, dy=idle_bob[fi]
                )
                for fi in range(4)
            ]
            eq_walk_all[dk] = [
                composite_equipped(
                    Image.open(SEPH_ROOT / slug / "Walk-4F" / "Frames-24px" / f"{slug}_walk_{dk}_f{fi:02d}.png").convert("RGBA"),
                    spec, main_im, off_im, dk, dy=walk_bob[fi]
                )
                for fi in range(4)
            ]

        entry = {
            "num": spec["num"], "slug": slug, "ko": spec["ko"],
            "w_ko": spec["w_ko"], "w_en": spec["w_en"],
            "nativeSize": W_SIZE, "colors": len(cols),
            "hasOffhand": off_im is not None,
            "gripPivot": spec["grip_pivot"],
            "offPivot": spec["off_pivot"],
            "equipAngle": spec["equip_angle"],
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
        print(f"[{spec['num']}] {spec['ko']} -> {spec['w_ko']} ({len(cols)} colors, offhand={off_im is not None})")

    (WEAP_ROOT / "weapons_manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    build_weapons_catalog(built)
    build_equipped_walk_gif(built)
    update_sephiria_viewer_with_weapons(built)
    print("ALL 12 SEPHIRIA WEAPONS BUILT & EQUIPPED SUCCESSFULLY!")


if __name__ == "__main__":
    main()
