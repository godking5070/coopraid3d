"""
Build all 17 Guardian Knight (01_guardian · 수호기사 · 이지스 팔라딘) Skill Animations
in the approved Playable12-Sephiria-Tiny mainline style!

Covers the complete 9-Key Paladin kit from AegisPaladinData.cs & TANK_REDESIGN.md:
  [1] 여명의 검술 3단 콤보: 1-1 섬광 베기, 1-2 신성 교차베기, 1-3 여명의 검격
  [2] 선택형 2번 콤보: 방패 연격(기본), 성검 파동(교체), 심판 연격(교체)
  [3] 보조 기술: 빛창 투척(기본), 수호자의 손길(교체), 심판 강타(교체)
  [4] 카운터: 심판의 방패치기
  [Q] 개인 방어: 불굴의 신념
  [Space] 이동기: 방패 물러서기 (정면 시선 유지 후퇴!)
  [R] 기원 핵심 3루트: 여명의 성채(불멸의 성벽), 여명의 맹세(태양의 집행관), 거울 수호(응보의 거울방패)
  [F] 직업 보조: 여명의 부름 (도발/적개심 인계)
  [V] 필살기: 첫 번째 아침의 성역

Architecture:
- 64x64 native pixel-art skill canvas (foot pivot at (32, 47) -> Unity pivot (0.5, 0.265625))
- Reuses exact Quality-5 01_guardian unarmed body frames + exact high-contrast weapon palette
- Hand-crafted crisp 1px pixel-art weapon poses (zero blurry nearest rotation!)
- 4 canonical Sephiria diagonal directions: front_right (FR), front_left (FL), back_left (BL), back_right (BR)
- Outputs per-skill 4-Dir Unity sprite sheets, individual 64x64 frames, 3x GIFs, master preview sheets,
  skills_manifest.json, and an interactive 9-Key Combat Sandbox HTML viewer!
"""
from __future__ import annotations

import base64
import io
import json
import math
import shutil
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from guardian_vfx_tier2_glass import TIER2_GLASS_VFX_SPECS, VFX_RES

REPO_ROOT = Path(__file__).resolve().parents[3]
SEPH_ROOT = REPO_ROOT / "Character-Production" / "Playable12-Sephiria-Tiny"
CHAR_ROOT = SEPH_ROOT / "01_guardian"
WEAP_NAT = SEPH_ROOT / "Weapons" / "Native-24px"
OUT_ROOT = CHAR_ROOT / "Skills"

CANVAS = 64
BX, BY = 20, 26          # 24x24 body origin inside 64x64 -> feet bottom = y=47!
CX, CY = 32, 42          # Chest/hand center reference (mirrors build_sephiria_weapons.py offset +10,+12)
FOOT_X, FOOT_Y = 32, 47  # Ground contact center (Unity pivot = 0.5, (64-47)/64 = 0.265625)

DIRS = [
    ("front_right", "정면 오른쪽", "FR"),
    ("front_left",  "정면 왼쪽",   "FL"),
    ("back_left",   "후면 왼쪽",   "BL"),
    ("back_right",  "후면 오른쪽", "BR"),
]

# Exact Sephiria weapon & holy-dawn VFX palette
OUT    = (16, 12, 24, 255)      # #100c18 crisp pitch-dark weapon outline
BODY_O = (35, 29, 44, 255)      # #231d2c calm body outline
SHINE  = (255, 255, 255, 255)   # pure white core flash
IVORY  = (248, 244, 236, 255)
SILV   = (210, 222, 240, 255)
SILV_S = (130, 144, 174, 255)
STEEL  = (84, 94, 120, 255)
NAVY   = (42, 64, 128, 255)
NAVY_D = (24, 36, 78, 255)

# Holy Dawnlight gold ramp
DAWN_W = (255, 252, 224, 255)   # brilliant warm cream-white
GOLD_L = (255, 240, 146, 255)
GOLD   = (248, 196, 68, 255)
GOLD_M = (232, 162, 42, 255)
GOLD_S = (184, 130, 40, 255)
GOLD_D = (118, 76, 28, 255)

# Mirror / Counter sapphire-cyan & Tier-2 Stained-Glass prism ramp
CYAN_W = (232, 254, 255, 255)
CYAN_L = (166, 238, 255, 255)
BLUE_L = (124, 206, 255, 255)
BLUE   = (66, 152, 248, 255)
BLUE_D = (36, 86, 178, 255)
LAV_L  = (212, 180, 255, 255)
VIO_S  = (156, 98, 238, 255)
GLASS_SAPPH = (72, 162, 252, 88)
GLASS_NAVY  = (42, 68, 142, 98)
GLASS_GOLD  = (252, 202, 68, 86)
GLASS_LAV   = (186, 142, 248, 82)

# Dust / ground crack ramp
DUST_L = (232, 218, 194, 230)
DUST_M = (196, 174, 144, 210)
DUST_S = (146, 122, 96, 190)
CRACK  = (52, 38, 32, 240)
CAPE_W = (220, 218, 228, 255)


def load_font(size: int, bold: bool = False):
    for p in (
        [r"C:\Windows\Fonts\malgunbd.ttf", r"C:\Windows\Fonts\segoeui.ttf"]
        if bold
        else [r"C:\Windows\Fonts\malgun.ttf", r"C:\Windows\Fonts\segoeui.ttf"]
    ):
        if Path(p).exists():
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def new_buf(w: int = CANVAS, h: int = CANVAS) -> np.ndarray:
    return np.zeros((h, w, 4), dtype=np.uint8)


def put(buf: np.ndarray, x: int, y: int, col: tuple[int, int, int, int]):
    if 0 <= x < buf.shape[1] and 0 <= y < buf.shape[0]:
        if col[3] == 255 or buf[y, x, 3] == 0:
            buf[y, x] = col
        elif col[3] > 0:
            a = col[3] / 255.0
            da = buf[y, x, 3] / 255.0
            oa = a + da * (1.0 - a)
            if oa > 0:
                for c in range(3):
                    buf[y, x, c] = int(round((col[c] * a + buf[y, x, c] * da * (1.0 - a)) / oa))
                buf[y, x, 3] = int(round(oa * 255))


def rect(buf: np.ndarray, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]):
    x0c, x1c = max(0, x0), min(buf.shape[1], x1)
    y0c, y1c = max(0, y0), min(buf.shape[0], y1)
    if x0c < x1c and y0c < y1c:
        if col[3] == 255:
            buf[y0c:y1c, x0c:x1c] = col
        else:
            for yy in range(y0c, y1c):
                for xx in range(x0c, x1c):
                    put(buf, xx, yy, col)


def line_px(buf: np.ndarray, x0: int, y0: int, x1: int, y1: int, col, thick: int = 1):
    dx, dy = x1 - x0, y1 - y0
    steps = max(abs(dx), abs(dy), 1)
    for i in range(steps + 1):
        px = int(round(x0 + dx * i / steps))
        py = int(round(y0 + dy * i / steps))
        if thick <= 1:
            put(buf, px, py, col)
        else:
            for oy in range(-(thick // 2), (thick + 1) // 2):
                for ox in range(-(thick // 2), (thick + 1) // 2):
                    put(buf, px + ox, py + oy, col)


def outline_im(buf: np.ndarray, col=OUT) -> Image.Image:
    fg = buf[:, :, 3] > 0
    out = buf.copy()
    nbr = np.zeros_like(fg)
    nbr[1:, :] |= fg[:-1, :]
    nbr[:-1, :] |= fg[1:, :]
    nbr[:, 1:] |= fg[:, :-1]
    nbr[:, :-1] |= fg[:, 1:]
    out[nbr & (~fg)] = col
    return Image.fromarray(out, "RGBA")


def blit_centered(canvas: Image.Image, sprite: Image.Image, cx: int, cy: int):
    x = int(round(cx - sprite.width / 2))
    y = int(round(cy - sprite.height / 2))
    # Safe alpha_composite even when sprite partially overlaps edges
    sx0, sy0 = max(0, -x), max(0, -y)
    dx0, dy0 = max(0, x), max(0, y)
    w = min(sprite.width - sx0, canvas.width - dx0)
    h = min(sprite.height - sy0, canvas.height - dy0)
    if w > 0 and h > 0:
        crop = sprite.crop((sx0, sy0, sx0 + w, sy0 + h))
        canvas.alpha_composite(crop, (dx0, dy0))


# ==============================================================================
# 1. CRISP HAND-CRAFTED PIXEL WEAPON POSES (01_guardian exact palette!)
# ==============================================================================

def load_base_assets() -> dict:
    assets = {
        "body_fr": Image.open(CHAR_ROOT / "Native-24px" / "01_guardian_front_right.png").convert("RGBA"),
        "body_br": Image.open(CHAR_ROOT / "Native-24px" / "01_guardian_back_right.png").convert("RGBA"),
        "body_fr_walk0": Image.open(CHAR_ROOT / "Walk-4F" / "Frames-24px" / "01_guardian_walk_front_right_f00.png").convert("RGBA"),
        "body_fr_walk2": Image.open(CHAR_ROOT / "Walk-4F" / "Frames-24px" / "01_guardian_walk_front_right_f02.png").convert("RGBA"),
        "body_br_walk0": Image.open(CHAR_ROOT / "Walk-4F" / "Frames-24px" / "01_guardian_walk_back_right_f00.png").convert("RGBA"),
        "body_br_walk2": Image.open(CHAR_ROOT / "Walk-4F" / "Frames-24px" / "01_guardian_walk_back_right_f02.png").convert("RGBA"),
        "sword_idle": Image.open(WEAP_NAT / "01_guardian_mainhand.png").convert("RGBA"),
        "shield_front": Image.open(WEAP_NAT / "01_guardian_offhand.png").convert("RGBA"),
        "shield_back": Image.open(WEAP_NAT / "01_guardian_offhand_back.png").convert("RGBA"),
    }
    assets["sword_up"] = draw_sword_vertical(up=True, glow=False)
    assets["sword_up_glow"] = draw_sword_vertical(up=True, glow=True)
    assets["sword_down"] = draw_sword_vertical(up=False, glow=False)
    assets["sword_down_glow"] = draw_sword_vertical(up=False, glow=True)
    assets["sword_horiz"] = draw_sword_horizontal(glow=False)
    assets["sword_horiz_glow"] = draw_sword_horizontal(glow=True)
    assets["sword_cleave"] = draw_sword_diag_down(glow=False)
    assets["sword_cleave_glow"] = draw_sword_diag_down(glow=True)
    assets["sword_windup"] = draw_sword_windup_back(glow=False)
    assets["sword_windup_glow"] = draw_sword_windup_back(glow=True)
    assets["shield_guard"] = draw_shield_guard_big(cyan=False)
    assets["shield_guard_back"] = draw_shield_guard_back(cyan=False)
    assets["shield_mirror"] = draw_shield_guard_big(cyan=True)
    assets["shield_mirror_back"] = draw_shield_guard_back(cyan=True)
    assets["shield_bash"] = draw_shield_bash_angled()
    assets["light_spear"] = draw_light_spear()
    assets["light_spear_diag"] = draw_light_spear_diag()
    return assets


def draw_sword_vertical(up: bool = True, glow: bool = False) -> Image.Image:
    """Crisp vertical holy sword (14x24), pointing straight up or planted straight down."""
    b = new_buf(14, 24)
    c_edge = DAWN_W if glow else SHINE
    c_mid  = GOLD_L if glow else IVORY
    c_sh   = GOLD   if glow else SILV
    # Blade from y=2..15
    put(b, 6, 2, c_edge); put(b, 7, 2, c_edge)
    for y in range(3, 15):
        put(b, 5, y, c_edge)
        put(b, 6, y, c_mid if y > 4 else c_edge)
        put(b, 7, y, c_mid if y > 5 else c_edge)
        put(b, 8, y, c_sh)
    # Winged golden crossguard at y=15..17
    rect(b, 3, 15, 11, 17, GOLD)
    put(b, 3, 14, GOLD_L); put(b, 4, 15, GOLD_L); put(b, 10, 14, GOLD_L)
    put(b, 6, 15, BLUE_L); put(b, 7, 15, BLUE_L)
    put(b, 6, 16, BLUE);   put(b, 7, 16, BLUE)
    put(b, 3, 16, GOLD_S); put(b, 10, 16, GOLD_S)
    # Navy hilt + gold pommel y=17..21
    rect(b, 6, 17, 8, 20, NAVY)
    put(b, 7, 18, NAVY_D); put(b, 7, 19, NAVY_D)
    rect(b, 5, 20, 9, 22, GOLD)
    put(b, 5, 20, GOLD_L); put(b, 8, 21, GOLD_S)
    im = outline_im(b, GOLD_M if glow else OUT)
    if glow:
        im = outline_im(np.asarray(im), OUT)
    if not up:
        im = im.transpose(Image.Transpose.FLIP_TOP_BOTTOM)
    return im


def draw_sword_horizontal(glow: bool = False) -> Image.Image:
    """Crisp horizontal forward-thrusting/slashing holy sword (24x14), tip pointing right."""
    b = new_buf(24, 14)
    c_edge = DAWN_W if glow else SHINE
    c_mid  = GOLD_L if glow else IVORY
    c_sh   = GOLD   if glow else SILV
    # Pommel & hilt on left x=2..7
    rect(b, 2, 5, 4, 9, GOLD); put(b, 2, 5, GOLD_L); put(b, 3, 8, GOLD_S)
    rect(b, 4, 6, 7, 8, NAVY); put(b, 5, 7, NAVY_D)
    # Crossguard at x=7..9
    rect(b, 7, 3, 9, 11, GOLD)
    put(b, 8, 3, GOLD_L); put(b, 8, 10, GOLD_S)
    put(b, 7, 6, BLUE_L); put(b, 8, 6, BLUE_L); put(b, 8, 7, BLUE)
    # Long horizontal blade x=9..21
    for x in range(9, 21):
        put(b, x, 5, c_edge)
        put(b, x, 6, c_mid if x < 18 else c_edge)
        put(b, x, 7, c_sh if x < 19 else c_mid)
    put(b, 21, 6, c_edge); put(b, 22, 6, c_edge)
    im = outline_im(b, GOLD_M if glow else OUT)
    return im


def draw_sword_diag_down(glow: bool = False) -> Image.Image:
    """Crisp downward-forward cleaved holy sword (~-35deg pointing down-right, 24x24)."""
    b = new_buf(24, 24)
    c_edge = DAWN_W if glow else SHINE
    c_mid  = GOLD_L if glow else IVORY
    c_sh   = GOLD   if glow else SILV
    # Hilt upper-left (3..7, 4..8)
    put(b, 3, 5, GOLD_L); put(b, 4, 5, GOLD)
    put(b, 4, 6, NAVY_D); put(b, 5, 6, NAVY); put(b, 6, 7, NAVY)
    # Crossguard (6..10, 5..12)
    put(b, 9, 5, GOLD_L); put(b, 8, 6, GOLD_L); put(b, 8, 7, GOLD)
    put(b, 7, 8, BLUE_L); put(b, 8, 8, BLUE)
    put(b, 6, 9, GOLD); put(b, 6, 10, GOLD); put(b, 5, 11, GOLD_S)
    # Blade sweeping down-right to (21, 17)
    for k in range(13):
        px = 8 + k
        py = 9 + int(round(k * 0.62))
        put(b, px, py - 1, c_edge)
        put(b, px, py, c_mid if k < 10 else c_edge)
        put(b, px, py + 1, c_sh if k < 11 else c_mid)
    put(b, 21, 17, c_edge); put(b, 22, 17, c_edge)
    return outline_im(b, OUT)


def draw_sword_windup_back(glow: bool = False) -> Image.Image:
    """Sword cocked back over trailing left shoulder (~145deg up-left, 24x24) for big anticipation!"""
    im = draw_sword_diag_down(glow=glow)
    # Flip both axes: blade points up-left, hilt at bottom-right!
    return im.transpose(Image.Transpose.FLIP_LEFT_RIGHT).transpose(Image.Transpose.FLIP_TOP_BOTTOM)


def draw_shield_guard_big(cyan: bool = False) -> Image.Image:
    """Reinforced raised gothic winged-kite shield (18x20 — matches Approved Proposal 1!) for Counter, Faith, Backstep & Mirror Guard."""
    b = new_buf(18, 20)
    rim_hi  = CYAN_W if cyan else SHINE
    rim_md  = CYAN_L if cyan else IVORY
    core_a  = BLUE   if cyan else NAVY
    core_b  = BLUE_D if cyan else NAVY_D
    crest_h = CYAN_W if cyan else GOLD_L
    crest_m = CYAN_L if cyan else GOLD
    crest_s = BLUE_L if cyan else GOLD_S
    outer = {
        2:  (8, 10),
        3:  (7, 11),
        4:  (5, 13),
        5:  (4, 14),
        6:  (3, 15),
        7:  (3, 15),
        8:  (3, 15),
        9:  (4, 14),
        10: (4, 14),
        11: (5, 13),
        12: (5, 13),
        13: (6, 12),
        14: (6, 12),
        15: (7, 11),
        16: (8, 10),
    }
    for y, (x0, x1) in outer.items():
        for x in range(x0, x1):
            put(b, x, y, rim_hi if (y <= 5 or x == x0) else rim_md)
    # Gold peak, shoulder corners, bottom tip & top clover stud
    put(b, 8, 2, crest_h); put(b, 9, 2, crest_m)
    put(b, 5, 4, crest_h); put(b, 12, 4, crest_m)
    put(b, 3, 6, crest_h); put(b, 14, 6, crest_m)
    put(b, 8, 16, crest_m); put(b, 9, 16, crest_s)
    put(b, 8, 3, crest_h); put(b, 9, 3, crest_m)
    # Deep gothic arch core
    core = {
        5:  (7, 11),
        6:  (5, 13),
        7:  (4, 14),
        8:  (4, 14),
        9:  (5, 13),
        10: (5, 13),
        11: (6, 12),
        12: (6, 12),
        13: (7, 11),
        14: (8, 10),
    }
    for y, (x0, x1) in core.items():
        rect(b, x0, y, x1, y + 1, core_a if y < 12 else core_b)
    # Iconic Golden Winged Spear Crest
    for y in range(6, 14):
        put(b, 8, y, crest_h if y < 10 else crest_m)
        put(b, 9, y, crest_m if y < 11 else crest_s)
    put(b, 8, 7, SHINE); put(b, 7, 7, crest_h); put(b, 10, 7, crest_m)
    put(b, 5, 8, crest_h); put(b, 5, 9, crest_h); put(b, 6, 9, crest_m); put(b, 6, 10, crest_m); put(b, 7, 11, crest_s)
    put(b, 12, 8, crest_m); put(b, 12, 9, crest_m); put(b, 11, 9, crest_m); put(b, 11, 10, crest_s); put(b, 10, 11, crest_s)
    return outline_im(b, OUT)


def draw_shield_guard_back(cyan: bool = False) -> Image.Image:
    """Back-view raised forged-steel gothic kite shield (18x20 — silhouette-matched to Approved Proposal 1!)."""
    b = new_buf(18, 20)
    rim_hi = CYAN_L if cyan else SILV
    rim_md = BLUE_L if cyan else SILV_S
    outer = {
        2:  (8, 10),
        3:  (7, 11),
        4:  (5, 13),
        5:  (4, 14),
        6:  (3, 15),
        7:  (3, 15),
        8:  (3, 15),
        9:  (4, 14),
        10: (4, 14),
        11: (5, 13),
        12: (5, 13),
        13: (6, 12),
        14: (6, 12),
        15: (7, 11),
        16: (8, 10),
    }
    for y, (x0, x1) in outer.items():
        for x in range(x0, x1):
            col = rim_hi if (y < 7 or x == x0) else (STEEL if y > 12 else rim_md)
            put(b, x, y, col)
    inner = {
        4:  (7, 11),
        5:  (5, 13),
        6:  (4, 14),
        7:  (4, 14),
        8:  (4, 14),
        9:  (5, 13),
        10: (5, 13),
        11: (6, 12),
        12: (6, 12),
        13: (7, 11),
        14: (8, 10),
    }
    for y, (x0, x1) in inner.items():
        for x in range(x0, x1):
            put(b, x, y, STEEL if (x < 8 and y < 10) else (44, 40, 58, 255))
    # Horizontal leather forearm strap + central brass buckle
    for x in range(5, 13):
        put(b, x, 8, (194, 132, 80, 255) if 7 <= x <= 10 else (144, 88, 50, 255))
        put(b, x, 9, (144, 88, 50, 255) if 8 <= x <= 9 else (90, 52, 30, 255))
    put(b, 8, 8, GOLD); put(b, 9, 8, GOLD_L); put(b, 8, 9, GOLD_S)
    put(b, 8, 7, SILV); put(b, 9, 10, STEEL)
    return outline_im(b, OUT)


def draw_shield_bash_angled() -> Image.Image:
    """Forward-thrusting slanted gothic kite shield (18x20 — Approved Proposal 1!) with blazing leading edge for Shield Bash!"""
    b = new_buf(18, 20)
    spans = {
        2:  (9, 11),
        3:  (8, 12),
        4:  (6, 14),
        5:  (5, 15),
        6:  (4, 15),
        7:  (4, 15),
        8:  (4, 15),
        9:  (4, 14),
        10: (5, 14),
        11: (5, 13),
        12: (6, 13),
        13: (6, 12),
        14: (7, 12),
        15: (8, 11),
        16: (9, 11),
    }
    for y, (x0, x1) in spans.items():
        for x in range(x0, x1):
            put(b, x, y, SHINE if (y <= 5 or x == x0) else IVORY)
        # Blazing forward-right leading bash edge!
        put(b, x1 - 1, y, DAWN_W)
        if x1 < 17 and 4 <= y <= 13:
            put(b, x1, y, GOLD_L)
    # Navy core + winged spear emblem tilted slightly forward
    for y in range(5, 14):
        x0, x1 = spans[y]
        if x1 - x0 >= 4:
            rect(b, x0 + 1, y, x1 - 1, y + 1, NAVY if y < 12 else NAVY_D)
            mx = (x0 + x1) // 2
            put(b, mx, y, GOLD_L if y < 10 else GOLD)
            if y in (7, 8):
                put(b, mx - 2, y, GOLD_L); put(b, mx + 2, y, GOLD_L)
            elif y == 9:
                put(b, mx - 1, y, GOLD); put(b, mx + 1, y, GOLD)
    return outline_im(b, OUT)


def draw_light_spear() -> Image.Image:
    """Horizontal blazing golden-sapphire Light Spear projectile (26x11) pointing right."""
    b = new_buf(26, 11)
    # Feather wings at tail x=2..6
    put(b, 2, 3, GOLD_L); put(b, 3, 4, GOLD); put(b, 4, 4, GOLD_L)
    put(b, 2, 7, GOLD);   put(b, 3, 6, GOLD_S); put(b, 4, 6, GOLD)
    # Shaft x=3..17
    for x in range(3, 18):
        put(b, x, 4, GOLD_L if x > 10 else GOLD)
        put(b, x, 5, DAWN_W if x > 8 else GOLD_L)
        put(b, x, 6, GOLD_S if x < 12 else GOLD)
    # Sapphire crystal collar at x=16..18
    put(b, 16, 3, GOLD_L); put(b, 16, 7, GOLD)
    put(b, 17, 4, CYAN_L); put(b, 17, 5, SHINE); put(b, 17, 6, BLUE_L)
    # Broad radiant spearhead x=18..24
    rect(b, 18, 3, 20, 8, GOLD_L)
    rect(b, 18, 4, 22, 7, DAWN_W)
    rect(b, 19, 5, 24, 6, SHINE)
    put(b, 24, 5, SHINE)
    return outline_im(b, GOLD_D)


def draw_light_spear_diag() -> Image.Image:
    """Upward-aimed golden Light Spear (22x18) held overhead before throwing."""
    b = new_buf(22, 18)
    for k in range(16):
        x = 3 + k
        y = 12 - int(round(k * 0.45))
        put(b, x, y, DAWN_W if k > 6 else GOLD_L)
        put(b, x, y + 1, GOLD if k < 12 else DAWN_W)
        if k >= 12:
            put(b, x, y - 1, GOLD_L)
            put(b, x, y + 1, GOLD_L)
    put(b, 19, 5, SHINE); put(b, 20, 4, SHINE)
    put(b, 14, 5, CYAN_L); put(b, 15, 8, BLUE_L)
    put(b, 2, 11, GOLD_L); put(b, 3, 14, GOLD)
    return outline_im(b, GOLD_D)


# ==============================================================================
# 2. EXACT BODY POSE TRANSFORM (100% Preserves Quality-5 Hair & Costume!)
# ==============================================================================

def make_body_pose(
    base_im: Image.Image,
    lean_x: int = 0,
    squash_y: int = 0,
    cape_flare: int = 0,
    tint_gold: float = 0.0,
    tint_cyan: float = 0.0,
) -> Image.Image:
    """
    Create crisp pixel-accurate combat pose from 01_guardian's exact 24x24 body sprite:
    - Upper body (head + torso, y < 18) leans horizontally (`lean_x`) and drops/rises (`squash_y`)
      while boots stay anchored at y=18..21!
    - Optional fluttering white-gold cape tail (`cape_flare`) behind her back on lunges/swings!
    - Optional subtle rim luminance tint during Faith / Oath / Ultimate peaks!
    """
    src = np.asarray(base_im)
    out = np.zeros((24, 24, 4), dtype=np.uint8)

    # 1. Feet/legs anchor (y=18..23)
    out[18:24, :] = src[18:24, :]

    # 2. Upper body (y=0..18) shifted by (lean_x, squash_y)
    for y in range(0, 18):
        ny = y + squash_y
        if 0 <= ny < 24:
            for x in range(24):
                nx = x + lean_x
                if 0 <= nx < 24 and src[y, x, 3] > 0:
                    out[ny, nx] = src[y, x]

    # 3. Optional crisp fluttering cape pixels trailing behind left side (facing right)
    if cape_flare > 0:
        for i in range(cape_flare):
            cx0 = max(1, 3 - i + lean_x)
            cy0 = min(20, 16 + squash_y + (i % 2))
            if out[cy0, cx0, 3] == 0:
                out[cy0, cx0] = CAPE_W if i == 0 else GOLD_L
                if cy0 + 1 < 22 and out[cy0 + 1, cx0, 3] == 0:
                    out[cy0 + 1, cx0] = GOLD if i == 0 else BODY_O
                if cx0 - 1 >= 0 and out[cy0, cx0 - 1, 3] == 0:
                    out[cy0, cx0 - 1] = BODY_O

    # 4. Subtle holy aura rim highlight (never washes out dark outlines or 2px eyes)
    if tint_gold > 0 or tint_cyan > 0:
        fg = out[:, :, 3] > 0
        bright = (out[:, :, 0].astype(int) + out[:, :, 1].astype(int) + out[:, :, 2].astype(int)) > 160
        mask = fg & bright
        if tint_gold > 0:
            tgt = np.array([255, 242, 160], dtype=np.float32)
            for c in range(3):
                out[mask, c] = np.clip(out[mask, c] * (1 - tint_gold) + tgt[c] * tint_gold, 0, 255).astype(np.uint8)
        if tint_cyan > 0:
            tgt = np.array([180, 244, 255], dtype=np.float32)
            for c in range(3):
                out[mask, c] = np.clip(out[mask, c] * (1 - tint_cyan) + tgt[c] * tint_cyan, 0, 255).astype(np.uint8)

    return Image.fromarray(out, "RGBA")


def make_ghost_silhouette(im: Image.Image, col=(255, 232, 130), alpha: int = 110) -> Image.Image:
    """Translucent Sephiria dash/backstep afterimage silhouette."""
    arr = np.asarray(im).copy()
    fg = arr[:, :, 3] > 0
    arr[fg, 0] = col[0]
    arr[fg, 1] = col[1]
    arr[fg, 2] = col[2]
    arr[fg, 3] = alpha
    return Image.fromarray(arr, "RGBA")


# ==============================================================================
# 3. CRISP SEPHIRIA-STYLE PIXEL VFX PRIMITIVES (64x64)
# ==============================================================================

def draw_sparkle(buf: np.ndarray, cx: int, cy: int, r: int = 2, core=SHINE, edge=GOLD_L):
    put(buf, cx, cy, core)
    for k in range(1, r + 1):
        c = core if k == 1 and r >= 3 else edge
        put(buf, cx + k, cy, c); put(buf, cx - k, cy, c)
        put(buf, cx, cy + k, c); put(buf, cx, cy - k, c)


# Exact local (hilt_x, hilt_y, tip_x, tip_y, guard_r) inside each sword pose sprite
SWORD_ANCHORS = {
    "sword_idle":        (5.0,  16.0, 22.0,  6.0, 4.0),
    "sword_up":          (6.5,  19.0,  6.5,  1.5, 4.0),
    "sword_up_glow":     (6.5,  19.0,  6.5,  1.5, 4.0),
    "sword_down":        (6.5,   4.5,  6.5, 22.0, 4.0),
    "sword_down_glow":   (6.5,   4.5,  6.5, 22.0, 4.0),
    "sword_horiz":       (5.0,   6.0, 22.5,  6.0, 4.5),
    "sword_horiz_glow":  (5.0,   6.0, 22.5,  6.0, 4.5),
    "sword_cleave":      (5.0,   6.0, 22.0, 17.0, 4.5),
    "sword_cleave_glow": (5.0,   6.0, 22.0, 17.0, 4.5),
    "sword_windup":      (18.0, 17.0,  1.0,  6.0, 4.5),
    "sword_windup_glow": (18.0, 17.0,  1.0,  6.0, 4.5),
}


def get_sword_world_geom(
    assets: dict,
    sword_key: str,
    body_dx: int,
    body_dy: int,
    sword_off: tuple[int, int],
    is_back: bool,
) -> dict:
    """Compute exact 64x64 canvas coordinates of the sword hilt, tip, radius, and blade angle."""
    im = assets[sword_key]
    hx_l, hy_l, tx_l, ty_l, guard_r = SWORD_ANCHORS[sword_key]
    sw_cx = CX + body_dx + sword_off[0]
    sw_cy = CY + body_dy + sword_off[1] + (-2 if (is_back and sword_off[0] > 10) else 0)
    x0 = round(sw_cx - im.width / 2.0)
    y0 = round(sw_cy - im.height / 2.0)
    hx, hy = x0 + hx_l, y0 + hy_l
    tx, ty = x0 + tx_l, y0 + ty_l
    tip_r = math.hypot(tx - hx, ty - hy)
    ang_deg = math.degrees(math.atan2(ty - hy, tx - hx))
    return {
        "hx": hx, "hy": hy, "tx": tx, "ty": ty,
        "guard_r": guard_r, "tip_r": tip_r, "ang_deg": ang_deg,
    }


def draw_mini_glass_shard(buf: np.ndarray, cx: float, cy: float, col_hi=SHINE, col_mid=CYAN_L, col_sh=BLUE):
    """Crisp 3x3 pixel-art stained-glass diamond shard accent for Tier-2 motion effects."""
    ix, iy = int(round(cx)), int(round(cy))
    put(buf, ix, iy, col_hi)
    put(buf, ix + 1, iy, col_mid)
    put(buf, ix - 1, iy, col_mid)
    put(buf, ix, iy - 1, col_hi)
    put(buf, ix, iy + 1, col_sh)


def draw_sword_smear(
    buf: np.ndarray,
    geom: dict,
    tail_ang_deg: float,
    width_ratio: float = 0.56,
    core=SHINE,
    mid=GOLD_L,
    tail=GOLD,
    outer=(232, 162, 42, 155),
    extra_reach: float = 0.0,
    fade_mode: bool = False,
):
    """
    Tier-2 Clean Stained-Glass blade-anchored crescent smear fan centered on the sword's exact hand pivot (hx, hy)
    whose leading edge and outer rim connect PIXEL-EXACTLY to the sword blade & tip (tx, ty)!
    Features crisp translucent sapphire/gold/lavender stained-glass facets separated by 1px golden bevels
    and subtle trailing pixel crystal glints (100% pure pixel art, 40% clean density!).
    """
    hx, hy = geom["hx"], geom["hy"]
    tip_r = geom["tip_r"] + extra_reach
    guard_r = geom["guard_r"]
    lead_ang = geom["ang_deg"]
    span = lead_ang - tail_ang_deg
    steps = max(48, int(abs(span) * 1.15))

    for i in range(steps + 1):
        t = i / steps  # 0.0 = trailing tail, 1.0 = exact sword blade leading edge!
        ang = math.radians(tail_ang_deg + span * t)
        r_out = tip_r * (0.86 + 0.14 * math.sin(t * math.pi * 0.5))
        max_w = max(3.0, (tip_r - guard_r) * width_ratio)
        local_w = max_w * (t ** 0.72)
        r_in = max(guard_r + 0.5, r_out - local_w)
        if r_out - r_in < 0.45:
            px = int(round(hx + r_out * math.cos(ang)))
            py = int(round(hy + r_out * math.sin(ang)))
            put(buf, px, py, outer)
            continue

        # Clean 4-facet stained-glass divider lines along the sweep!
        facet_idx = int(t * 4.0)
        is_mullion = (abs((t * 4.0) - round(t * 4.0)) < 0.055) and (0.20 < t < 0.88)

        r_samples = max(4, int((r_out - r_in) * 2.2))
        for r in np.linspace(r_in, r_out, r_samples):
            px = int(round(hx + r * math.cos(ang)))
            py = int(round(hy + r * math.sin(ang)))
            rn = (r - r_in) / max(0.01, r_out - r_in)
            if fade_mode:
                if rn > 0.80 and t > 0.42:
                    col = CYAN_L if facet_idx % 2 == 0 else mid
                elif t > 0.24:
                    col = (146, 232, 255, 130) if facet_idx % 2 == 0 else (204, 168, 255, 115)
                else:
                    col = outer
            else:
                if (rn > 0.84 and t > 0.32) or (t > 0.86 and rn > 0.24):
                    col = core
                elif rn > 0.68 and t > 0.24:
                    col = mid
                elif is_mullion and rn > 0.18:
                    col = GOLD_L if rn > 0.45 else GOLD
                elif rn < 0.18 and t > 0.28:
                    # Crisp dashed cyan/lavender inner prism rim (Tier-2 signature!)
                    col = (166, 238, 255, 195) if (i // 5) % 2 == 0 else (212, 180, 255, 175)
                elif t > 0.22:
                    # Clean translucent stained-glass facets alternating gold / sapphire-cyan / lavender!
                    if facet_idx == 3:
                        col = (255, 240, 146, 200) if rn > 0.42 else (146, 232, 255, 175)
                    elif facet_idx == 2:
                        col = (124, 212, 255, 175) if rn > 0.38 else (72, 162, 252, 155)
                    elif facet_idx == 1:
                        col = (204, 168, 255, 155) if rn > 0.42 else (96, 152, 242, 145)
                    else:
                        col = tail
                else:
                    col = outer
            put(buf, px, py, col)

    # 2 crisp trailing stained-glass diamond shards along the outer arc on active peaks!
    if not fade_mode and abs(span) >= 55:
        for st_t, sh_c in [(0.36, CYAN_L), (0.64, LAV_L)]:
            a_sh = math.radians(tail_ang_deg + span * st_t)
            r_sh = tip_r * 0.96 + 1.5
            draw_mini_glass_shard(buf, hx + r_sh * math.cos(a_sh), hy + r_sh * math.sin(a_sh), SHINE, sh_c, BLUE)


def draw_slash_arc(
    buf: np.ndarray,
    cx: float, cy: float,
    rx: float, ry: float,
    a0_deg: float, a1_deg: float,
    thickness: float = 3.2,
    core=SHINE, mid=GOLD_L, tail=GOLD, outer=(232, 162, 42, 160),
    steps: int = 44,
):
    """Tier-2 Clean Stained-Glass tapered pixel arc (gold-white core + cyan/lavender prism bevel edge!)."""
    for i in range(steps + 1):
        t = i / steps
        ang = math.radians(a0_deg + (a1_deg - a0_deg) * t)
        local_w = thickness * math.sin(min(1.0, t * 1.15) * math.pi * 0.85)
        if local_w < 0.45:
            continue
        facet = int(t * 4.0) % 2
        for dr in np.linspace(-local_w * 0.55, local_w * 0.55, max(3, int(local_w * 2.2))):
            px = int(round(cx + (rx + dr) * math.cos(ang)))
            py = int(round(cy + (ry + dr * 0.85) * math.sin(ang)))
            if t > 0.62 and abs(dr) < local_w * 0.28:
                col = core
            elif dr > local_w * 0.24 and t > 0.24:
                col = mid
            elif dr < -local_w * 0.22 and t > 0.22:
                # Translucent sapphire-cyan / lavender stained-glass bevel on inner edge!
                col = (146, 232, 255, 195) if facet == 0 else (208, 174, 255, 175)
            elif t > 0.16:
                col = tail
            else:
                col = outer
            put(buf, px, py, col)


def draw_ground_ellipse_ring(
    buf: np.ndarray,
    cx: int, cy: int,
    rx: float, ry: float,
    col=GOLD, hi=GOLD_L, fill_rgba=None, cross: bool = False,
):
    """Tier-2 Clean Translucent 4-Petal Stained-Glass Ground Seal + dashed cyan/lavender counter-ring!"""
    if fill_rgba is not None or cross:
        # Clean translucent 4-petal sapphire/navy/gold stained-glass panes (Tier-2 40% density!)
        base_a = fill_rgba[3] if fill_rgba is not None else 72
        for y in range(int(cy - ry) - 1, int(cy + ry) + 2):
            for x in range(int(cx - rx) - 1, int(cx + rx) + 2):
                nx = (x - cx) / max(rx, 0.5)
                ny = (y - cy) / max(ry, 0.5)
                d = math.hypot(nx, ny)
                if d <= 0.94:
                    if d < 0.36:
                        put(buf, x, y, (255, 240, 146, min(115, base_a + 18)))
                    elif d < 0.72:
                        quad = ((nx >= 0) == (ny >= 0))
                        put(buf, x, y, (72, 162, 252, min(105, base_a + 10)) if quad else (42, 68, 142, min(110, base_a + 14)))
                    else:
                        put(buf, x, y, (28, 42, 92, min(95, base_a)))
    # Crisp outer gold ring
    steps = max(36, int(rx * 6))
    for i in range(steps):
        ang = 2 * math.pi * i / steps
        px = int(round(cx + rx * math.cos(ang)))
        py = int(round(cy + ry * math.sin(ang)))
        put(buf, px, py, hi if math.sin(ang) > 0.15 else col)
    # Tier-2 signature: dashed cyan/lavender counter-ring inside!
    if rx >= 8:
        irx, iry = rx * 0.58, ry * 0.58
        isteps = max(24, int(irx * 5))
        for i in range(isteps):
            ang = 2 * math.pi * i / isteps
            if math.sin(ang * 4.0) < -0.15:
                continue
            px = int(round(cx + irx * math.cos(ang)))
            py = int(round(cy + iry * math.sin(ang)))
            put(buf, px, py, CYAN_L if (i % 4 < 2) else LAV_L)
    if cross:
        # 4 clean cardinal golden mullions + inner cyan diamond
        line_px(buf, int(cx - rx + 2), cy, int(cx + rx - 2), cy, hi, 1)
        line_px(buf, cx, int(cy - ry + 1), cx, int(cy + ry - 1), hi, 1)
        drx, dry = max(2, int(rx * 0.42)), max(1, int(ry * 0.45))
        line_px(buf, cx, cy - dry, cx + drx, cy, CYAN_L, 1)
        line_px(buf, cx + drx, cy, cx, cy + dry, CYAN_L, 1)
        line_px(buf, cx, cy + dry, cx - drx, cy, LAV_L, 1)
        line_px(buf, cx - drx, cy, cx, cy - dry, LAV_L, 1)


def draw_dome_barrier(
    buf: np.ndarray,
    cx: int, cy: int,
    rx: float, ry: float,
    rim_hi=SHINE, rim=GOLD_L, fill=(248, 196, 68, 56), hex_marks: bool = True,
):
    """Tier-2 Clean Faceted Stained-Glass Prism Dome with crisp gilded rim & translucent sapphire/gold panes."""
    for y in range(int(cy - ry) - 1, int(cy + ry) + 2):
        for x in range(int(cx - rx) - 1, int(cx + rx) + 2):
            nx = (x - cx) / max(rx, 0.5)
            ny = (y - cy) / max(ry, 0.5)
            d = nx * nx + ny * ny
            if 0.80 <= d <= 1.05:
                is_top = (y < cy - ry * 0.2) or (abs(x - cx) > rx * 0.75)
                put(buf, x, y, rim_hi if is_top else rim)
            elif d < 0.80:
                # Subtle translucent stained-glass vertical rib & alternating sapphire/gold/lavender tint
                is_rib = hex_marks and (abs(nx) < 0.08 or abs(abs(nx) - 0.52) < 0.07 or abs(ny + 0.05) < 0.08)
                if is_rib and (x + y) % 2 == 0:
                    put(buf, x, y, (rim[0], rim[1], rim[2], min(150, fill[3] + 85)))
                elif hex_marks and ((x + y) % 6 == 0 and (x - y) % 6 == 0):
                    put(buf, x, y, (CYAN_W[0], CYAN_W[1], CYAN_W[2], min(165, fill[3] + 95)))
                else:
                    # Clean alternating stained-glass panes (Tier-2 light translucency!)
                    quad = ((nx >= 0) == (ny >= 0))
                    if quad:
                        put(buf, x, y, (124, 212, 255, max(20, int(fill[3] * 0.85))))
                    else:
                        put(buf, x, y, (fill[0], fill[1], fill[2], max(18, int(fill[3] * 0.78))))


def draw_holy_wings(buf: np.ndarray, cx: int, cy: int, span: int = 12, spread: float = 1.0, col_hi=SHINE, col_m=GOLD_L, col_s=GOLD):
    """Tier-2 Stained-Glass Cathedral Angel Wings (gilded frame + luminous sapphire/lavender glass feathers)."""
    glass_cols = [CYAN_W, CYAN_L, LAV_L]
    for side in (-1, 1):
        for feather in range(3):
            length = int(round((span - feather * 2.5) * spread))
            for k in range(2, max(3, length)):
                fx = cx + side * k
                fy = cy - int(round(math.sin(k / max(length, 1) * 1.45) * (5 - feather))) + feather * 2
                # Gilded top leading edge + translucent stained-glass feather pane below!
                c = col_hi if (feather == 0 and k > length * 0.45) else (col_m if feather == 0 else col_s)
                put(buf, fx, fy, c)
                if k < length - 1:
                    gc = glass_cols[feather]
                    put(buf, fx, fy + 1, (gc[0], gc[1], gc[2], 195 if feather < 2 else 165))


def draw_dust_puff(buf: np.ndarray, cx: int, cy: int, r: int = 2, fade: float = 1.0):
    c1 = (DUST_L[0], DUST_L[1], DUST_L[2], int(230 * fade))
    c2 = (DUST_M[0], DUST_M[1], DUST_M[2], int(200 * fade))
    for dy in range(-r, r + 1):
        for dx in range(-r, r + 1):
            if dx * dx + dy * dy <= r * r:
                put(buf, cx + dx, cy + dy, c1 if dy <= 0 else c2)


def draw_ground_cracks(buf: np.ndarray, cx: int, cy: int, radius: int = 12, glow: bool = True):
    """Crisp pixel fissures radiating from heavy impact point with cyan/gold stained-glass gleam."""
    rays = [(-1.0, 0.2), (-0.7, -0.5), (0.85, -0.45), (1.0, 0.25), (0.4, 0.65), (-0.5, 0.6)]
    for idx, (vx, vy) in enumerate(rays):
        x1 = int(round(cx + vx * radius))
        y1 = int(round(cy + vy * radius * 0.55))
        line_px(buf, cx, cy, x1, y1, CRACK, 1)
        if glow:
            mx = int(round(cx + vx * radius * 0.55))
            my = int(round(cy + vy * radius * 0.30))
            put(buf, mx, my, CYAN_L if idx % 2 == 0 else GOLD_L)
            put(buf, cx, cy, DAWN_W)


def draw_dawn_pillar(buf: np.ndarray, cx: int, y_bot: int, half_w: int = 8, intensity: float = 1.0):
    """Tier-2 Clean Stained-Glass Sky Pillar with rounded 2.5D elliptical base skirt & luminous collar!"""
    if half_w <= 0 or intensity <= 0:
        return
    ry_b = max(2.0, half_w * 0.38)
    for y in range(0, min(CANVAS, int(round(y_bot + ry_b + 1)))):
        skirt = max(0.0, 1.0 - max(0, y_bot - y) / 10.0)
        w_loc = half_w * (1.0 + 0.26 * skirt * skirt)
        hw_i = int(math.ceil(w_loc))
        for dx in range(-hw_i, hw_i + 1):
            ad = abs(dx) / max(w_loc, 0.5)
            if ad > 1.0:
                continue
            y_curve = y_bot + ry_b * math.sqrt(max(0.0, 1.0 - ad * ad))
            if y > y_curve:
                continue
            if y_curve - y <= 1.15:
                c = (255, 255, 248, int(235 * intensity)) if ad < 0.60 else (255, 240, 146, int(215 * intensity))
            elif ad <= 0.28:
                c = (255, 255, 248, int(235 * intensity))
            elif ad <= 0.58:
                c = (206, 246, 255, int(205 * intensity))
            elif ad < 0.90:
                c = (255, 240, 146, int(175 * intensity))
            else:
                c = (248, 196, 68, int(125 * intensity))
            put(buf, cx + dx, y, c)


def draw_cross_flash(buf: np.ndarray, cx: int, cy: int, arm: int = 9, diag: int = 6, core=SHINE, edge=GOLD_L, outer=GOLD):
    """Tier-2 Clean Stained-Glass 4+4 star burst (gold cardinal rays + cyan/lavender diagonal prism rays!)."""
    for k in range(-arm, arm + 1):
        c = core if abs(k) <= arm // 3 else (edge if abs(k) <= arm * 2 // 3 else outer)
        put(buf, cx + k, cy, c)
        put(buf, cx, cy + k, c)
    for k in range(-diag, diag + 1):
        c = core if abs(k) <= diag // 3 else (CYAN_L if abs(k) <= diag * 2 // 3 else LAV_L)
        put(buf, cx + k, cy + k, c)
        put(buf, cx + k, cy - k, c)
    rect(buf, cx - 1, cy - 1, cx + 2, cy + 2, core)


def draw_crescent_wave(buf: np.ndarray, cx: int, cy: int, h: int = 16, thick: int = 4, core=SHINE, mid=GOLD_L, tail=GOLD):
    """Tier-2 Clean Stained-Glass sword-energy wave (white edge + sapphire/gold/lavender facet bands)."""
    for dy in range(-h // 2, h // 2 + 1):
        ny = dy / max(1, h / 2)
        curve = int(round((1.0 - ny * ny) * (thick + 2.2)))
        local_t = max(1, int(round((1.0 - ny * ny * 0.75) * thick)))
        band = (dy + h) // 4 % 3
        for k in range(local_t):
            px = cx + curve - k
            py = cy + dy
            if k == 0:
                c = core
            elif k == 1:
                c = mid
            else:
                c = [CYAN_L, tail, LAV_L][band]
            put(buf, px, py, c)


# ==============================================================================
# 4. LAYERED FRAME COMPOSITOR (Exact Unity Sorting Order for FR & BR!)
# ==============================================================================

def compose_skill_frame(
    assets: dict,
    is_back: bool,
    body_dx: int = 0,
    body_dy: int = 0,
    lean_x: int = 0,
    squash_y: int = 0,
    cape_flare: int = 0,
    walk_pose: str | None = None,
    tint_gold: float = 0.0,
    tint_cyan: float = 0.0,
    sword_key: str | None = "sword_idle",
    sword_off: tuple[int, int] = (9, -3),
    sword_front: bool | None = None,
    shield_key: str | None = "shield_default",
    shield_off: tuple[int, int] | None = None,
    shield_front: bool | None = None,
    bg_vfx: np.ndarray | None = None,
    smear_vfx: np.ndarray | None = None,
    fg_vfx: np.ndarray | None = None,
    ghost_list: list[tuple[int, int, tuple[int, int, int], int]] | None = None,
) -> Image.Image:
    """
    Assemble a single 64x64 pixel-art frame facing RIGHT (`front_right` if not is_back else `back_right`).
    FL and BL are exact horizontal flips of FR and BR!
    """
    canvas = Image.new("RGBA", (CANVAS, CANVAS), (0, 0, 0, 0))

    # 1. Background VFX layer (ground glyphs, pillar back, dust, wings)
    if bg_vfx is not None:
        canvas.alpha_composite(Image.fromarray(bg_vfx, "RGBA"))

    # Select exact Quality-5 body frame
    if walk_pose == "walk0":
        raw_body = assets["body_br_walk0"] if is_back else assets["body_fr_walk0"]
    elif walk_pose == "walk2":
        raw_body = assets["body_br_walk2"] if is_back else assets["body_fr_walk2"]
    else:
        raw_body = assets["body_br"] if is_back else assets["body_fr"]

    body_im = make_body_pose(
        raw_body, lean_x=lean_x, squash_y=squash_y, cape_flare=cape_flare,
        tint_gold=tint_gold, tint_cyan=tint_cyan,
    )

    # 2. Optional dash/backstep afterimage ghosts behind body
    if ghost_list:
        for gx, gy, gcol, galpha in ghost_list:
            gh = make_ghost_silhouette(body_im, col=gcol, alpha=galpha)
            canvas.alpha_composite(gh, (BX + gx, BY + gy))

    # Resolve sword & shield sprites and default front/back layering
    sw_im = assets[sword_key] if sword_key else None
    if shield_key == "shield_default":
        sh_im = assets["shield_back"] if is_back else assets["shield_front"]
    elif shield_key is not None:
        if is_back and shield_key == "shield_front":
            sh_im = assets["shield_back"]
        elif is_back and shield_key == "shield_guard":
            sh_im = assets["shield_guard_back"]
        elif is_back and shield_key == "shield_mirror":
            sh_im = assets["shield_mirror_back"]
        else:
            sh_im = assets[shield_key]
    else:
        sh_im = None

    if shield_off is None:
        shield_off = (-7, -3) if is_back else (-6, 1)
    elif is_back and shield_key == "shield_default":
        # Preserve approved raised back-shield placement offset (-1, -5 relative to front!)
        shield_off = (shield_off[0] - 1, shield_off[1] - 4)

    # Default sortingOrder: on front views (FR/FL), the left-hand sword renders BEHIND the character body
    # so face/eyes/torso stay 100% uncovered while the shield stays cleanly in front!
    if not is_back:
        sword_front = False
    elif sword_front is None:
        sword_front = False
    if shield_front is None:
        shield_front = not is_back
    # On back views, shields held at body front stay BEHIND hair/back unless thrusting wide out front!
    if is_back and shield_key in ("shield_guard", "shield_mirror", "shield_default"):
        shield_front = False

    # When facing back_right, forward attacks sweep slightly UP (-y) in 3/4 depth!
    sw_cx = CX + body_dx + sword_off[0]
    sw_cy = CY + body_dy + sword_off[1] + (-2 if (is_back and sword_off[0] > 10) else 0)
    sh_cx = CX + body_dx + shield_off[0]
    sh_cy = CY + body_dy + shield_off[1]

    # 3. Weapons behind body (smear trail renders RIGHT BEHIND sword so blade tip is always crisp!)
    if sh_im is not None and not shield_front:
        blit_centered(canvas, sh_im, sh_cx, sh_cy)
    if sw_im is not None and not sword_front:
        if smear_vfx is not None:
            canvas.alpha_composite(Image.fromarray(smear_vfx, "RGBA"))
            smear_vfx = None
        blit_centered(canvas, sw_im, sw_cx, sw_cy)

    # 4. Exact 01_guardian Quality-5 body
    bx = BX + body_dx
    by = BY + body_dy
    sx0, sy0 = max(0, -bx), max(0, -by)
    dx0, dy0 = max(0, bx), max(0, by)
    w = min(24 - sx0, CANVAS - dx0)
    h = min(24 - sy0, CANVAS - dy0)
    if w > 0 and h > 0:
        canvas.alpha_composite(body_im.crop((sx0, sy0, sx0 + w, sy0 + h)), (dx0, dy0))

    # 5. Weapons in front of body
    if sh_im is not None and shield_front:
        blit_centered(canvas, sh_im, sh_cx, sh_cy)
    if smear_vfx is not None:
        canvas.alpha_composite(Image.fromarray(smear_vfx, "RGBA"))
    if sw_im is not None and sword_front:
        blit_centered(canvas, sw_im, sw_cx, sw_cy)

    # 6. Foreground VFX layer (slash smears, impact bursts, barrier fronts, sparks)
    if fg_vfx is not None:
        canvas.alpha_composite(Image.fromarray(fg_vfx, "RGBA"))

    return canvas


# ==============================================================================
# 5. ALL 17 GUARDIAN KNIGHT SKILL ANIMATION GENERATORS
# ==============================================================================

def anim_1_1_flash_slash(assets: dict, is_back: bool) -> list[Image.Image]:
    """[1-1] 섬광 베기 (6F, 12fps): 빠른 전방 대각 성광 일섬 (검 끝·칼날에 100% 밀착 스미어!)."""
    frames = []
    vy = -2 if is_back else 0
    for f in range(6):
        bg, sm, fg = new_buf(), new_buf(), new_buf()
        if f == 0:  # Anticipation: lean back, draw sword back over shoulder
            draw_sparkle(fg, 22, 30, 1, SHINE, GOLD_L)
            im = compose_skill_frame(assets, is_back, body_dx=-1, lean_x=-1, squash_y=1,
                sword_key="sword_windup", sword_off=(-5, -8), sword_front=False,
                shield_off=(-8, 1), bg_vfx=bg, fg_vfx=fg)
        elif f == 1:  # Fast lunge + sword-tip-anchored smear sweeping cleanly into 0-deg horizontal blade!
            sw_off = (12, -2 + vy)
            geom = get_sword_world_geom(assets, "sword_horiz_glow", 3, 0, sw_off, is_back)
            draw_sword_smear(sm, geom, tail_ang_deg=-122.0, width_ratio=0.58)
            draw_sparkle(fg, int(round(geom["tx"])), int(round(geom["ty"])), 2, SHINE, GOLD_L)
            draw_dust_puff(bg, 25, 47, 2, 0.85)
            im = compose_skill_frame(assets, is_back, body_dx=3, lean_x=1, cape_flare=2, walk_pose="walk0",
                sword_key="sword_horiz_glow", sword_off=sw_off, sword_front=True,
                shield_off=(-7, 1), bg_vfx=bg, smear_vfx=sm, fg_vfx=fg)
        elif f == 2:  # Peak cleave follow-through: smear sweeps from -85deg right into exact +33deg blade tip!
            sw_off = (11, 2 + vy)
            geom = get_sword_world_geom(assets, "sword_cleave_glow", 3, 0, sw_off, is_back)
            draw_sword_smear(sm, geom, tail_ang_deg=-86.0, width_ratio=0.64)
            draw_cross_flash(fg, int(round(geom["tx"])), int(round(geom["ty"])), arm=5, diag=3)
            draw_dust_puff(bg, 23, 47, 2, 0.55)
            im = compose_skill_frame(assets, is_back, body_dx=3, lean_x=1, cape_flare=2, walk_pose="walk0",
                sword_key="sword_cleave_glow", sword_off=sw_off, sword_front=True,
                shield_off=(-8, 2), bg_vfx=bg, smear_vfx=sm, fg_vfx=fg)
        elif f == 3:  # Afterglow dissipation anchored right behind cleaved blade
            sw_off = (10, 2 + vy)
            geom = get_sword_world_geom(assets, "sword_cleave", 2, 0, sw_off, is_back)
            draw_sword_smear(sm, geom, tail_ang_deg=-30.0, width_ratio=0.38, fade_mode=True)
            draw_sparkle(fg, int(round(geom["tx"])) - 1, int(round(geom["ty"])) - 1, 1, DAWN_W, GOLD)
            im = compose_skill_frame(assets, is_back, body_dx=2, lean_x=1, cape_flare=1,
                sword_key="sword_cleave", sword_off=sw_off, sword_front=True,
                shield_off=(-7, 2), bg_vfx=bg, smear_vfx=sm, fg_vfx=fg)
        elif f == 4:  # Recovery step back
            im = compose_skill_frame(assets, is_back, body_dx=1,
                sword_key="sword_idle", sword_off=(10, -1), shield_off=(-6, 2))
        else:         # Neutral settle
            im = compose_skill_frame(assets, is_back)
        frames.append(im)
    return frames


def anim_1_2_holy_cross(assets: dict, is_back: bool) -> list[Image.Image]:
    """[1-2] 신성 교차베기 (6F, 12fps): X자 2연속 교차 성광 참격 (상향·하향 모두 검 끝 밀착 스미어!)."""
    frames = []
    vy = -2 if is_back else 0
    for f in range(6):
        bg, sm, fg = new_buf(), new_buf(), new_buf()
        if f == 0:  # Low reverse coil
            im = compose_skill_frame(assets, is_back, body_dx=-1, lean_x=-1, squash_y=1,
                sword_key="sword_cleave", sword_off=(5, 4), shield_off=(-7, 1))
        elif f == 1:  # First upward diagonal slash (/): sweeps CCW from +42deg right up to exact -90deg vertical tip!
            sw_off = (8, -11 + vy)
            geom = get_sword_world_geom(assets, "sword_up_glow", 2, 0, sw_off, is_back)
            draw_sword_smear(sm, geom, tail_ang_deg=42.0, width_ratio=0.60)
            draw_sparkle(fg, int(round(geom["tx"])), int(round(geom["ty"])), 2, SHINE, GOLD_L)
            im = compose_skill_frame(assets, is_back, body_dx=2, lean_x=1, cape_flare=2, walk_pose="walk2",
                sword_key="sword_up_glow", sword_off=sw_off, sword_front=True,
                shield_off=(-7, 2), bg_vfx=bg, smear_vfx=sm, fg_vfx=fg)
        elif f == 2:  # Second downward cross slash (\): sweeps CW from -95deg to exact +33deg blade tip, crossing F1's trail!
            sw_off = (11, 2 + vy)
            geom = get_sword_world_geom(assets, "sword_cleave_glow", 3, 0, sw_off, is_back)
            # Lingering upward diagonal slash ribbon from Hit 1 (forming crisp X-Cross!)
            line_px(fg, 40, 49 + vy, 58, 29 + vy, GOLD, 2)
            line_px(fg, 41, 48 + vy, 58, 29 + vy, DAWN_W, 1)
            # Second downward sword-anchored smear terminating pixel-exact at sword tip!
            draw_sword_smear(sm, geom, tail_ang_deg=-96.0, width_ratio=0.62)
            # X-Cross flare right at the intersection along the blade path
            cx_hit = int(round((geom["hx"] + geom["tx"]) * 0.5 + 3))
            cy_hit = int(round((geom["hy"] + geom["ty"]) * 0.5 - 2))
            draw_cross_flash(fg, cx_hit, cy_hit, arm=6, diag=5)
            draw_sparkle(fg, int(round(geom["tx"])), int(round(geom["ty"])), 2, SHINE, GOLD_L)
            draw_dust_puff(bg, 25, 47, 2, 0.8)
            im = compose_skill_frame(assets, is_back, body_dx=3, lean_x=1, cape_flare=2, walk_pose="walk0",
                sword_key="sword_cleave_glow", sword_off=sw_off, sword_front=True,
                shield_off=(-8, 2), bg_vfx=bg, smear_vfx=sm, fg_vfx=fg)
        elif f == 3:  # Sacred X-Cross resonance glow anchored behind cleaved blade
            sw_off = (10, 2 + vy)
            geom = get_sword_world_geom(assets, "sword_cleave", 2, 0, sw_off, is_back)
            draw_sword_smear(sm, geom, tail_ang_deg=-32.0, width_ratio=0.36, fade_mode=True)
            line_px(fg, 41, 46 + vy, 54, 33 + vy, GOLD_L, 1)
            draw_cross_flash(fg, 48, 40 + vy, arm=5, diag=4, core=DAWN_W, edge=GOLD)
            im = compose_skill_frame(assets, is_back, body_dx=2, lean_x=1, cape_flare=1,
                sword_key="sword_cleave", sword_off=sw_off, sword_front=True,
                shield_off=(-7, 2), bg_vfx=bg, smear_vfx=sm, fg_vfx=fg)
        elif f == 4:  # Sparkle fade & recover
            draw_sparkle(fg, 48, 40 + vy, 2, GOLD_L, GOLD)
            draw_sparkle(fg, 53, 34 + vy, 1, SHINE, GOLD_L)
            im = compose_skill_frame(assets, is_back, body_dx=1,
                sword_key="sword_idle", sword_off=(10, -2), fg_vfx=fg)
        else:
            im = compose_skill_frame(assets, is_back)
        frames.append(im)
    return frames


def anim_1_3_dawn_blade(assets: dict, is_back: bool) -> list[Image.Image]:
    """[1-3] 여명의 검격 (8F, 12fps): 완주 피니셔 본체 모션 (십자 여명 폭발은 타겟 히트박스 최단점 분리 VFX로 스폰!)."""
    frames = []
    vy = -2 if is_back else 0
    for f in range(8):
        bg, sm, fg = new_buf(), new_buf(), new_buf()
        if f == 0:  # Crouch & charge golden dawnlight into raised sword
            draw_ground_ellipse_ring(bg, 32, 47, 10, 4, GOLD_S, GOLD)
            draw_sparkle(fg, 32, 16, 2, SHINE, GOLD_L)
            im = compose_skill_frame(assets, is_back, squash_y=1, tint_gold=0.22,
                sword_key="sword_up_glow", sword_off=(2, -13), sword_front=True,
                shield_off=(-8, 1), bg_vfx=bg, fg_vfx=fg)
        elif f == 1:  # Energetic small hop + blade blazing bright overhead!
            draw_sparkle(fg, 33, 10, 4, SHINE, GOLD_L)
            draw_sparkle(fg, 25, 16, 2, GOLD_L, GOLD)
            draw_sparkle(fg, 41, 16, 2, GOLD_L, GOLD)
            im = compose_skill_frame(assets, is_back, body_dx=1, body_dy=-4, cape_flare=2, tint_gold=0.35,
                sword_key="sword_up_glow", sword_off=(3, -15), sword_front=True,
                shield_off=(-8, 1), bg_vfx=bg, fg_vfx=fg)
        elif f == 2:  # Mid-cleave giant golden smear descending cleanly into exact 0-deg blade tip!
            sw_off = (12, -4 + vy)
            geom = get_sword_world_geom(assets, "sword_horiz_glow", 2, -2, sw_off, is_back)
            draw_sword_smear(sm, geom, tail_ang_deg=-132.0, width_ratio=0.72)
            draw_sparkle(fg, int(round(geom["tx"])), int(round(geom["ty"])), 3, SHINE, GOLD_L)
            im = compose_skill_frame(assets, is_back, body_dx=2, body_dy=-2, lean_x=1, cape_flare=2, tint_gold=0.3,
                sword_key="sword_horiz_glow", sword_off=sw_off, sword_front=True,
                shield_off=(-8, 1), bg_vfx=bg, smear_vfx=sm, fg_vfx=fg)
        elif f == 3:  # PEAK CLEAVE: crisp sword-tip-anchored giant smear (target Cross Dawn Explosion spawns on hitbox closest point!)
            sw_off = (11, 2 + vy)
            geom = get_sword_world_geom(assets, "sword_cleave_glow", 3, 0, sw_off, is_back)
            draw_sword_smear(sm, geom, tail_ang_deg=-108.0, width_ratio=0.74)
            draw_sparkle(fg, int(round(geom["tx"])), int(round(geom["ty"])), 3, SHINE, GOLD_L)
            draw_dust_puff(bg, 25, 47, 3, 0.9)
            im = compose_skill_frame(assets, is_back, body_dx=3, squash_y=1, lean_x=1, cape_flare=2, tint_gold=0.25,
                walk_pose="walk0", sword_key="sword_cleave_glow", sword_off=sw_off, sword_front=True,
                shield_off=(-9, 1), bg_vfx=bg, smear_vfx=sm, fg_vfx=fg)
        elif f == 4:  # Follow-through afterglow + self dawnlight sparks (+20 성광!)
            sw_off = (10, 2 + vy)
            geom = get_sword_world_geom(assets, "sword_cleave", 2, 0, sw_off, is_back)
            draw_sword_smear(sm, geom, tail_ang_deg=-38.0, width_ratio=0.40, fade_mode=True)
            for sx, sy in [(36, 26), (29, 29), (42, 32)]:
                draw_sparkle(fg, sx, sy + vy, 1, SHINE, GOLD_L)
            im = compose_skill_frame(assets, is_back, body_dx=2, lean_x=1, cape_flare=1,
                sword_key="sword_cleave", sword_off=sw_off, sword_front=True,
                shield_off=(-8, 1), bg_vfx=bg, smear_vfx=sm, fg_vfx=fg)
        elif f == 5:  # Rising dawnlight resource sparks absorbed into paladin
            for sx, sy in [(34, 24), (40, 28), (28, 30)]:
                draw_sparkle(fg, sx, sy, 1, GOLD_L, GOLD)
            im = compose_skill_frame(assets, is_back, body_dx=2,
                sword_key="sword_cleave", sword_off=(10, 2 + vy), shield_off=(-7, 1), bg_vfx=bg, fg_vfx=fg)
        elif f == 6:
            im = compose_skill_frame(assets, is_back, body_dx=1, sword_key="sword_idle", sword_off=(10, -2))
        else:
            im = compose_skill_frame(assets, is_back)
        frames.append(im)
    return frames


def anim_2_1_shield_combo(assets: dict, is_back: bool) -> list[Image.Image]:
    """[2 기본] 방패 연격 (8F, 12fps): 방패 강타 → 내려찍기 본체 모션 + 자기 보호막 (지면 폭발은 히트박스 최단점 분리 VFX!)."""
    frames = []
    for f in range(8):
        bg, fg = new_buf(), new_buf()
        if f == 0:  # Brace shield low
            im = compose_skill_frame(assets, is_back, body_dx=-1, squash_y=1, lean_x=-1,
                sword_key="sword_idle", sword_off=(6, -2), shield_key="shield_guard", shield_off=(-2, 1), shield_front=True)
        elif f == 1:  # Hit 1: 방패 강타 (forward shield ram!)
            draw_slash_arc(fg, 40, 41, 11, 9, -52, 52, thickness=3.4, core=SHINE, mid=GOLD_L, tail=GOLD)
            draw_dust_puff(bg, 26, 47, 2, 0.85)
            im = compose_skill_frame(assets, is_back, body_dx=3, lean_x=1, cape_flare=2, walk_pose="walk0",
                sword_key="sword_windup", sword_off=(-4, -5), sword_front=False,
                shield_key="shield_bash", shield_off=(10, 0), shield_front=True, bg_vfx=bg, fg_vfx=fg)
        elif f == 2:  # Hit 2 windup: lift shield high overhead!
            draw_sparkle(fg, 37, 20, 3, SHINE, GOLD_L)
            im = compose_skill_frame(assets, is_back, body_dx=2, body_dy=-3, tint_gold=0.2,
                sword_key="sword_idle", sword_off=(-6, -3), sword_front=False,
                shield_key="shield_guard", shield_off=(6, -12), shield_front=not is_back, bg_vfx=bg, fg_vfx=fg)
        elif f == 3:  # Hit 2/3 PEAK: 성스러운 내려찍기 / 단죄의 철퇴 slam pose (impact crack spawns on target hitbox closest point!)
            line_px(fg, 44, 24, 45, 42, GOLD_L, 2)
            line_px(fg, 44, 26, 45, 42, SHINE, 1)
            draw_sparkle(fg, 46, 44, 2, SHINE, GOLD_L)
            draw_dust_puff(bg, 29, 47, 2, 0.85)
            im = compose_skill_frame(assets, is_back, body_dx=4, squash_y=1, lean_x=1, cape_flare=2,
                sword_key="sword_cleave", sword_off=(11, 2), sword_front=False,
                shield_key="shield_bash", shield_off=(11, 4), shield_front=True, bg_vfx=bg, fg_vfx=fg)
        elif f == 4:  # Finisher Self-Shield activates around Guardian!
            draw_ground_ellipse_ring(bg, 34, 47, 14, 6, GOLD, GOLD_L)
            draw_dome_barrier(fg, 35, 38, 13, 14, rim_hi=SHINE, rim=GOLD_L, fill=(248, 196, 68, 52))
            draw_sparkle(fg, 35, 23, 2, SHINE, GOLD_L)
            im = compose_skill_frame(assets, is_back, body_dx=3, tint_gold=0.25,
                sword_key="sword_idle", sword_off=(9, -2),
                shield_key="shield_guard", shield_off=(-5, 1), shield_front=True, bg_vfx=bg, fg_vfx=fg)
        elif f == 5:  # Self-shield settles cleanly
            draw_dome_barrier(fg, 34, 38, 14, 15, rim_hi=GOLD_L, rim=GOLD, fill=(248, 196, 68, 32), hex_marks=False)
            im = compose_skill_frame(assets, is_back, body_dx=2, tint_gold=0.12,
                sword_key="sword_idle", sword_off=(9, -3),
                shield_key="shield_guard", shield_off=(-6, 1), bg_vfx=bg, fg_vfx=fg)
        elif f == 6:
            draw_sparkle(fg, 24, 32, 1, GOLD_L, GOLD); draw_sparkle(fg, 44, 34, 1, GOLD_L, GOLD)
            im = compose_skill_frame(assets, is_back, body_dx=1, fg_vfx=fg)
        else:
            im = compose_skill_frame(assets, is_back)
        frames.append(im)
    return frames


def anim_2_2_sword_wave(assets: dict, is_back: bool) -> list[Image.Image]:
    """[2 교체] 성검 파동 (6F, 12fps): 검 끝 발사 본체 모션 (비행 초승달 검기 파동은 투사체 분리 VFX로 타겟 히트박스까지 이동!)."""
    frames = []
    vy = -2 if is_back else 0
    for f in range(6):
        bg, sm, fg = new_buf(), new_buf(), new_buf()
        if f == 0:  # Windup sword horizontally behind
            draw_sparkle(fg, 22, 34, 2, SHINE, GOLD_L)
            im = compose_skill_frame(assets, is_back, body_dx=-2, lean_x=-1, squash_y=1, tint_gold=0.18,
                sword_key="sword_windup_glow", sword_off=(-6, -6), sword_front=False,
                shield_off=(-8, 1), bg_vfx=bg, fg_vfx=fg)
        elif f == 1:  # Swing & release radiant wave cleanly from exact sword tip!
            sw_off = (10, -2 + vy)
            geom = get_sword_world_geom(assets, "sword_horiz_glow", 2, 0, sw_off, is_back)
            draw_sword_smear(sm, geom, tail_ang_deg=-112.0, width_ratio=0.58)
            draw_sparkle(fg, int(round(geom["tx"])), int(round(geom["ty"])), 3, SHINE, GOLD_L)
            im = compose_skill_frame(assets, is_back, body_dx=2, lean_x=1, cape_flare=2, walk_pose="walk0",
                sword_key="sword_horiz_glow", sword_off=sw_off, sword_front=True,
                shield_off=(-7, 1), bg_vfx=bg, smear_vfx=sm, fg_vfx=fg)
        elif f == 2:  # Follow-through sword-tip smear after releasing wave projectile
            sw_off = (10, 2 + vy)
            geom = get_sword_world_geom(assets, "sword_cleave_glow", 2, 0, sw_off, is_back)
            draw_sword_smear(sm, geom, tail_ang_deg=-48.0, width_ratio=0.45, fade_mode=True)
            draw_sparkle(fg, int(round(geom["tx"])), int(round(geom["ty"])), 2, SHINE, GOLD_L)
            im = compose_skill_frame(assets, is_back, body_dx=2, lean_x=1, cape_flare=2,
                sword_key="sword_cleave_glow", sword_off=sw_off, sword_front=True,
                shield_off=(-8, 1), bg_vfx=bg, smear_vfx=sm, fg_vfx=fg)
        elif f == 3:
            im = compose_skill_frame(assets, is_back, body_dx=2, lean_x=1, cape_flare=1,
                sword_key="sword_cleave", sword_off=(10, 2 + vy), shield_off=(-7, 1))
        elif f == 4:
            im = compose_skill_frame(assets, is_back, body_dx=1, sword_key="sword_idle", sword_off=(10, -2))
        else:
            im = compose_skill_frame(assets, is_back)
        frames.append(im)
    return frames


def anim_2_3_judgment_combo(assets: dict, is_back: bool) -> list[Image.Image]:
    """[2 교체] 심판 연격 (8F, 12fps): 방패 파쇄 + 성검 내려치기 본체 모션 (천상 심판검 강타는 타겟 히트박스 최단점 분리 VFX!)."""
    frames = []
    vy = -2 if is_back else 0
    for f in range(8):
        bg, sm, fg = new_buf(), new_buf(), new_buf()
        if f == 0:  # Heavy stance with shield & blade drawn back
            im = compose_skill_frame(assets, is_back, body_dx=-1, squash_y=1,
                sword_key="sword_windup", sword_off=(-5, -7), sword_front=False,
                shield_key="shield_guard", shield_off=(-3, 1), shield_front=True)
        elif f == 1:  # Hit 1: 방패 파쇄 (crisp guard-break bash!)
            draw_slash_arc(fg, 40, 40, 11, 8, -42, 42, thickness=3.6, core=SHINE, mid=CYAN_L, tail=BLUE_L)
            im = compose_skill_frame(assets, is_back, body_dx=3, lean_x=1, cape_flare=2, walk_pose="walk0",
                sword_key="sword_windup_glow", sword_off=(-4, -8), sword_front=False,
                shield_key="shield_bash", shield_off=(10, 0), shield_front=True, bg_vfx=bg, fg_vfx=fg)
        elif f == 2:  # Raise blazing sword high to call down Heavenly Judgment!
            draw_sparkle(fg, 39, 14, 3, SHINE, GOLD_L)
            im = compose_skill_frame(assets, is_back, body_dx=1, body_dy=-2, tint_gold=0.25,
                sword_key="sword_up_glow", sword_off=(6, -13), sword_front=True,
                shield_off=(-7, 1), bg_vfx=bg, fg_vfx=fg)
        elif f == 3:  # PEAK CLEAVE: sword-tip-anchored cleave calling down Judgment Sword on target hitbox closest point!
            sw_off = (11, 2 + vy)
            geom = get_sword_world_geom(assets, "sword_cleave_glow", 3, 0, sw_off, is_back)
            draw_sword_smear(sm, geom, tail_ang_deg=-102.0, width_ratio=0.68)
            draw_sparkle(fg, int(round(geom["tx"])), int(round(geom["ty"])), 3, SHINE, GOLD_L)
            draw_dust_puff(bg, 26, 47, 2, 0.85)
            im = compose_skill_frame(assets, is_back, body_dx=3, squash_y=1, lean_x=1, cape_flare=2, tint_gold=0.28,
                walk_pose="walk0", sword_key="sword_cleave_glow", sword_off=sw_off, sword_front=True,
                shield_off=(-8, 1), bg_vfx=bg, smear_vfx=sm, fg_vfx=fg)
        elif f == 4:  # Follow-through
            sw_off = (10, 2 + vy)
            geom = get_sword_world_geom(assets, "sword_cleave", 2, 0, sw_off, is_back)
            draw_sword_smear(sm, geom, tail_ang_deg=-32.0, width_ratio=0.38, fade_mode=True)
            im = compose_skill_frame(assets, is_back, body_dx=2, lean_x=1, cape_flare=1,
                sword_key="sword_cleave", sword_off=sw_off, shield_off=(-8, 1), bg_vfx=bg, smear_vfx=sm)
        elif f == 5:
            im = compose_skill_frame(assets, is_back, body_dx=2, sword_key="sword_cleave", sword_off=(10, 2 + vy))
        elif f == 6:
            im = compose_skill_frame(assets, is_back, body_dx=1, sword_key="sword_idle", sword_off=(10, -2))
        else:
            im = compose_skill_frame(assets, is_back)
        frames.append(im)
    return frames


def anim_3_1_light_spear(assets: dict, is_back: bool) -> list[Image.Image]:
    """[3 기본] 빛창 투척 (6F, 12fps): 빛창 소환·조준·투척 본체 모션 (비행 빛창은 투사체 분리 VFX로 타겟 히트박스 적중!)."""
    frames = []
    vy = -2 if is_back else 0
    for f in range(6):
        bg, fg = new_buf(), new_buf()
        if f == 0:  # Conjure blazing Light Spear overhead
            draw_ground_ellipse_ring(bg, 30, 25 + vy, 7, 4, GOLD, GOLD_L)
            draw_sparkle(fg, 29, 24 + vy, 3, SHINE, GOLD_L)
            fg_im = Image.fromarray(fg, "RGBA")
            blit_centered(fg_im, assets["light_spear_diag"], 30, 24 + vy)
            fg = np.asarray(fg_im).copy()
            im = compose_skill_frame(assets, is_back, body_dx=-1, lean_x=-1, squash_y=1, tint_gold=0.2,
                sword_key=None, shield_key="shield_default", shield_off=(-5, 1), bg_vfx=bg, fg_vfx=fg)
        elif f == 1:  # Draw back spear to aim!
            fg_im = Image.fromarray(fg, "RGBA")
            blit_centered(fg_im, assets["light_spear"], 27, 29 + vy)
            fg = np.asarray(fg_im).copy()
            draw_sparkle(fg, 40, 29 + vy, 2, SHINE, CYAN_L)
            im = compose_skill_frame(assets, is_back, body_dx=-2, lean_x=-1, cape_flare=1, tint_gold=0.25,
                sword_key=None, shield_key="shield_guard", shield_off=(6, 0), shield_front=True, bg_vfx=bg, fg_vfx=fg)
        elif f == 2:  # LAUNCH! Release spark & throw lunge (projectile VFX rockets to target hitbox closest point!)
            line_px(fg, 30, 33 + vy, 45, 33 + vy, GOLD_L, 2)
            line_px(fg, 33, 33 + vy, 46, 33 + vy, SHINE, 1)
            draw_sparkle(fg, 46, 33 + vy, 3, SHINE, GOLD_L)
            draw_dust_puff(bg, 24, 47, 2, 0.8)
            im = compose_skill_frame(assets, is_back, body_dx=3, lean_x=1, cape_flare=2, walk_pose="walk0",
                sword_key=None, shield_key="shield_default", shield_off=(-7, 1), bg_vfx=bg, fg_vfx=fg)
        elif f == 3:  # Follow-through hand & fading release trail
            draw_sparkle(fg, 44, 33 + vy, 2, GOLD_L, GOLD)
            im = compose_skill_frame(assets, is_back, body_dx=2, lean_x=1, cape_flare=1,
                sword_key="sword_idle", sword_off=(8, -1), shield_off=(-7, 1), bg_vfx=bg, fg_vfx=fg)
        elif f == 4:
            im = compose_skill_frame(assets, is_back, body_dx=1, sword_key="sword_idle", sword_off=(9, -2))
        else:
            im = compose_skill_frame(assets, is_back)
        frames.append(im)
    return frames


def anim_3_2_guardian_hand(assets: dict, is_back: bool) -> list[Image.Image]:
    """[3 교체] 수호자의 손길 (6F, 10fps): 천사 날개 성광 수호 결계 펼치기 (자신/아군 즉발 보호막)."""
    frames = []
    for f in range(6):
        bg, fg = new_buf(), new_buf()
        if f == 0:  # Bring sword vertical before chest in prayer/oath pose
            draw_ground_ellipse_ring(bg, 32, 47, 10, 4, GOLD_S, GOLD)
            im = compose_skill_frame(assets, is_back, squash_y=1, tint_gold=0.18,
                sword_key="sword_up", sword_off=(4, -9), sword_front=True,
                shield_key="shield_guard", shield_off=(-4, 0), shield_front=True, bg_vfx=bg)
        elif f == 1:  # Wings begin to unfurl + warm golden aura expands!
            draw_holy_wings(bg, 32, 36, span=14, spread=0.75)
            draw_ground_ellipse_ring(bg, 32, 47, 14, 6, GOLD, GOLD_L, (255, 240, 146, 60))
            draw_sparkle(fg, 32, 20, 3, SHINE, GOLD_L)
            im = compose_skill_frame(assets, is_back, body_dy=-1, tint_gold=0.3,
                sword_key="sword_up_glow", sword_off=(7, -10), sword_front=True,
                shield_key="shield_guard", shield_off=(-7, 0), shield_front=True, bg_vfx=bg, fg_vfx=fg)
        elif f == 2:  # PEAK: Full angelic golden wings + luminous guardian shield ring!
            draw_holy_wings(bg, 32, 35, span=20, spread=1.0)
            draw_ground_ellipse_ring(bg, 32, 47, 18, 7, GOLD, SHINE, (255, 240, 146, 80), cross=True)
            draw_dome_barrier(fg, 32, 37, 15, 16, rim_hi=SHINE, rim=GOLD_L, fill=(255, 240, 146, 55))
            draw_cross_flash(fg, 32, 20, arm=5, diag=3)
            im = compose_skill_frame(assets, is_back, body_dy=-2, tint_gold=0.35,
                sword_key="sword_up_glow", sword_off=(9, -10), sword_front=True,
                shield_key="shield_guard", shield_off=(-9, 0), shield_front=True, bg_vfx=bg, fg_vfx=fg)
        elif f == 3:  # Warm blessing particles rise gently
            draw_holy_wings(bg, 32, 34, span=21, spread=0.92, col_hi=GOLD_L, col_m=GOLD, col_s=GOLD_S)
            draw_dome_barrier(fg, 32, 37, 16, 17, rim_hi=GOLD_L, rim=GOLD, fill=(255, 240, 146, 30), hex_marks=False)
            for sx, sy in [(20, 26), (44, 25), (32, 16), (25, 38), (39, 36)]:
                draw_sparkle(fg, sx, sy, 1, SHINE, GOLD_L)
            im = compose_skill_frame(assets, is_back, body_dy=-1, tint_gold=0.2,
                sword_key="sword_up", sword_off=(8, -9), shield_key="shield_guard", shield_off=(-8, 1), bg_vfx=bg, fg_vfx=fg)
        elif f == 4:
            draw_ground_ellipse_ring(bg, 32, 47, 14, 5, GOLD_S, GOLD)
            for sx, sy in [(22, 22), (42, 22), (32, 18)]:
                draw_sparkle(fg, sx, sy, 1, GOLD_L, GOLD)
            im = compose_skill_frame(assets, is_back, bg_vfx=bg, fg_vfx=fg)
        else:
            im = compose_skill_frame(assets, is_back)
        frames.append(im)
    return frames


def anim_3_3_judgment_slam(assets: dict, is_back: bool) -> list[Image.Image]:
    """[3 교체] 심판 강타 (6F, 12fps): 방패·성검 도약 지면 강타 본체 모션 (지면 충격파는 타겟 히트박스 최단점 분리 VFX!)."""
    frames = []
    for f in range(6):
        bg, fg = new_buf(), new_buf()
        if f == 0:  # Leap & hoist blazing shield + sword high
            draw_sparkle(fg, 35, 16, 2, SHINE, GOLD_L)
            im = compose_skill_frame(assets, is_back, body_dy=-4, cape_flare=2, tint_gold=0.25,
                sword_key="sword_up_glow", sword_off=(8, -11), sword_front=True,
                shield_key="shield_guard", shield_off=(-2, -11), shield_front=True, bg_vfx=bg, fg_vfx=fg)
        elif f == 1:  # Diving slam motion lines
            line_px(fg, 36, 18, 38, 36, GOLD_L, 2)
            line_px(fg, 44, 22, 46, 38, SHINE, 1)
            im = compose_skill_frame(assets, is_back, body_dx=2, body_dy=-1, lean_x=1, cape_flare=2,
                sword_key="sword_cleave_glow", sword_off=(12, -2), sword_front=True,
                shield_key="shield_bash", shield_off=(9, -3), shield_front=True, bg_vfx=bg, fg_vfx=fg)
        elif f == 2:  # PEAK SLAM: grounded slam poise (heavy ground shockwave spawns on target hitbox closest point!)
            draw_sparkle(fg, 44, 44, 3, SHINE, GOLD_L)
            draw_dust_puff(bg, 27, 47, 3, 0.95)
            im = compose_skill_frame(assets, is_back, body_dx=4, squash_y=1, lean_x=1, cape_flare=2, tint_gold=0.25,
                walk_pose="walk0", sword_key="sword_down_glow", sword_off=(13, 1), sword_front=True,
                shield_key="shield_bash", shield_off=(8, 4), shield_front=True, bg_vfx=bg, fg_vfx=fg)
        elif f == 3:
            draw_dust_puff(bg, 23, 46, 2, 0.65)
            im = compose_skill_frame(assets, is_back, body_dx=3, squash_y=1, lean_x=1,
                sword_key="sword_down", sword_off=(12, 1), shield_key="shield_guard", shield_off=(6, 3), bg_vfx=bg, fg_vfx=fg)
        elif f == 4:
            im = compose_skill_frame(assets, is_back, body_dx=1, sword_key="sword_idle", sword_off=(10, -2))
        else:
            im = compose_skill_frame(assets, is_back)
        frames.append(im)
    return frames


def anim_4_shield_bash(assets: dict, is_back: bool) -> list[Image.Image]:
    """[4 카운터] 심판의 방패치기 (6F, 12fps): 날개 방패 정면 강타 본체 모션 (카운터 폭발은 타겟 히트박스 최단점 분리 VFX!)."""
    frames = []
    vy = -2 if is_back else 0
    for f in range(6):
        bg, fg = new_buf(), new_buf()
        if f == 0:  # Snap shield tightly in front, blue counter gleam!
            draw_sparkle(fg, 36, 40 + vy, 3, SHINE, CYAN_L)
            im = compose_skill_frame(assets, is_back, body_dx=-1, squash_y=1, tint_cyan=0.22,
                sword_key="sword_windup", sword_off=(-5, -4), sword_front=False,
                shield_key="shield_mirror", shield_off=(3, 0), shield_front=True, bg_vfx=bg, fg_vfx=fg)
        elif f == 1:  # PEAK COUNTER BASH: shield-edge crescent gleam (counter cross shockwave spawns on target hitbox!)
            draw_slash_arc(fg, 41, 40 + vy, 12, 11, -60, 60, thickness=4.0, core=SHINE, mid=CYAN_L, tail=BLUE)
            draw_dust_puff(bg, 25, 47, 3, 0.9)
            im = compose_skill_frame(assets, is_back, body_dx=4, lean_x=1, cape_flare=2, walk_pose="walk0", tint_cyan=0.25,
                sword_key="sword_windup", sword_off=(-6, -5), sword_front=False,
                shield_key="shield_bash", shield_off=(12, 0 + vy), shield_front=True, bg_vfx=bg, fg_vfx=fg)
        elif f == 2:  # Follow-through bash arc
            draw_slash_arc(fg, 44, 40 + vy, 12, 11, -50, 50, thickness=2.6, core=CYAN_W, mid=BLUE_L, tail=BLUE)
            draw_dust_puff(bg, 23, 47, 2, 0.6)
            im = compose_skill_frame(assets, is_back, body_dx=4, lean_x=1, cape_flare=1,
                sword_key="sword_idle", sword_off=(4, -2), sword_front=False,
                shield_key="shield_bash", shield_off=(11, 0 + vy), shield_front=True, bg_vfx=bg, fg_vfx=fg)
        elif f == 3:
            im = compose_skill_frame(assets, is_back, body_dx=2,
                sword_key="sword_idle", sword_off=(8, -2),
                shield_key="shield_guard", shield_off=(5, 1), shield_front=True)
        elif f == 4:
            im = compose_skill_frame(assets, is_back, body_dx=1, sword_key="sword_idle", sword_off=(9, -3))
        else:
            im = compose_skill_frame(assets, is_back)
        frames.append(im)
    return frames


def anim_Q_unyielding_faith(assets: dict, is_back: bool) -> list[Image.Image]:
    """[Q 방어] 불굴의 신념 (6F, 10fps): 방패를 굳건히 세우고 백금·황금 성광 결계 전개 (피해 30% 감소)."""
    frames = []
    for f in range(6):
        bg, fg = new_buf(), new_buf()
        if f == 0:  # Plant boots & raise shield cleanly at chest height (keep 2px eyes visible!)
            draw_ground_ellipse_ring(bg, 32, 47, 11, 4, GOLD_S, GOLD)
            im = compose_skill_frame(assets, is_back, squash_y=1,
                sword_key="sword_up", sword_off=(9, -7), shield_key="shield_guard", shield_off=(-6, 3), bg_vfx=bg)
        elif f == 1:  # Platinum-gold barrier snaps into place!
            draw_ground_ellipse_ring(bg, 32, 47, 15, 6, GOLD, SHINE, (255, 240, 146, 65), cross=True)
            draw_dome_barrier(fg, 32, 37, 13, 14, rim_hi=SHINE, rim=GOLD_L, fill=(248, 196, 68, 52))
            im = compose_skill_frame(assets, is_back, squash_y=1, tint_gold=0.3,
                sword_key="sword_up_glow", sword_off=(10, -8),
                shield_key="shield_guard", shield_off=(-5, 3), bg_vfx=bg, fg_vfx=fg)
        elif f == 2:  # PEAK: Unyielding Faith sacred emblem floats above shield!
            draw_ground_ellipse_ring(bg, 32, 47, 17, 7, GOLD, GOLD_L, (255, 240, 146, 75), cross=True)
            draw_dome_barrier(fg, 32, 37, 15, 16, rim_hi=SHINE, rim=GOLD_L, fill=(248, 196, 68, 45))
            draw_cross_flash(fg, 32, 18, arm=6, diag=4, core=SHINE, edge=GOLD_L, outer=GOLD)
            for x in (20, 44):
                line_px(fg, x, 43, x, 29, GOLD_L, 1)
            im = compose_skill_frame(assets, is_back, tint_gold=0.32,
                sword_key="sword_up_glow", sword_off=(10, -8),
                shield_key="shield_guard", shield_off=(-5, 3), bg_vfx=bg, fg_vfx=fg)
        elif f == 3:  # Steady fortified glow
            draw_ground_ellipse_ring(bg, 32, 47, 16, 6, GOLD_M, GOLD_L)
            draw_dome_barrier(fg, 32, 37, 15, 16, rim_hi=GOLD_L, rim=GOLD, fill=(248, 196, 68, 32))
            for sx, sy in [(21, 27), (43, 27), (32, 20)]:
                draw_sparkle(fg, sx, sy, 1, SHINE, GOLD_L)
            im = compose_skill_frame(assets, is_back, tint_gold=0.2,
                sword_key="sword_up", sword_off=(10, -7),
                shield_key="shield_guard", shield_off=(-6, 3), bg_vfx=bg, fg_vfx=fg)
        elif f == 4:
            draw_dome_barrier(fg, 32, 37, 16, 17, rim_hi=GOLD, rim=GOLD_S, fill=(248, 196, 68, 18), hex_marks=False)
            im = compose_skill_frame(assets, is_back, tint_gold=0.08,
                sword_key="sword_idle", sword_off=(9, -3),
                shield_key="shield_guard", shield_off=(-3, 1), bg_vfx=bg, fg_vfx=fg)
        else:
            im = compose_skill_frame(assets, is_back)
        frames.append(im)
    return frames


def anim_Space_shield_backstep(assets: dict, is_back: bool) -> list[Image.Image]:
    """[Space 이동기] 방패 물러서기 (6F, 14fps): 바라보는 정면을 유지한 채 방패를 앞세워 뒤로 3m 급후퇴!"""
    frames = []
    # When facing RIGHT, backward retreat moves LEFT (-x)!
    # Keep shield pointed forward (+x) to guard!
    for f in range(6):
        bg, fg = new_buf(), new_buf()
        if f == 0:  # Push-off crouch with shield raised forward
            draw_dust_puff(bg, 36, 47, 2, 0.9)
            im = compose_skill_frame(assets, is_back, body_dx=2, squash_y=1, lean_x=1,
                sword_key="sword_idle", sword_off=(7, -1),
                shield_key="shield_guard", shield_off=(8, 2), bg_vfx=bg)
        elif f == 1:  # Fast backward glide (-4px) with stained-glass prism afterimage + streaks!
            draw_dust_puff(bg, 39, 47, 3, 0.95)
            line_px(fg, 35, 36, 47, 36, CYAN_L, 1)
            line_px(fg, 37, 42, 49, 42, GOLD_L, 1)
            draw_mini_glass_shard(fg, 44, 39, SHINE, CYAN_L, BLUE)
            im = compose_skill_frame(assets, is_back, body_dx=-3, body_dy=-2, lean_x=1, cape_flare=2,
                walk_pose="walk2", sword_key="sword_windup", sword_off=(-4, -4), sword_front=False,
                shield_key="shield_guard", shield_off=(9, 2),
                ghost_list=[(3, 0, (166, 238, 255), 115)], bg_vfx=bg, fg_vfx=fg)
        elif f == 2:  # Peak backward displacement (-8px) with 2 layered stained-glass afterimages!
            draw_dust_puff(bg, 34, 47, 2, 0.8); draw_dust_puff(bg, 42, 46, 2, 0.55)
            line_px(fg, 30, 34, 45, 34, GOLD_L, 1)
            line_px(fg, 32, 41, 46, 41, CYAN_W, 1)
            draw_mini_glass_shard(fg, 41, 37, SHINE, LAV_L, VIO_S)
            im = compose_skill_frame(assets, is_back, body_dx=-8, body_dy=-2, lean_x=1, cape_flare=2,
                walk_pose="walk2", sword_key="sword_windup", sword_off=(-4, -4), sword_front=False,
                shield_key="shield_guard", shield_off=(9, 2),
                ghost_list=[(-2, -1, (166, 238, 255), 120), (3, 0, (204, 168, 255), 85)], bg_vfx=bg, fg_vfx=fg)
        elif f == 3:  # Skid-brake landing at retreated spot (-9px), kicking up front dust!
            draw_dust_puff(bg, 28, 47, 3, 0.9); draw_dust_puff(bg, 36, 47, 2, 0.5)
            draw_sparkle(fg, 31, 40, 1, SHINE, GOLD_L)
            im = compose_skill_frame(assets, is_back, body_dx=-9, squash_y=1, lean_x=1, cape_flare=1,
                walk_pose="walk0", sword_key="sword_idle", sword_off=(8, -1),
                shield_key="shield_guard", shield_off=(8, 2),
                ghost_list=[(-4, -1, (255, 236, 150), 75)], bg_vfx=bg, fg_vfx=fg)
        elif f == 4:  # Stable guard slide back toward anchor for smooth loop preview
            draw_dust_puff(bg, 25, 47, 2, 0.45)
            im = compose_skill_frame(assets, is_back, body_dx=-5,
                sword_key="sword_idle", sword_off=(9, -2),
                shield_key="shield_guard", shield_off=(-2, 1), bg_vfx=bg)
        else:         # Ready combat stance
            im = compose_skill_frame(assets, is_back, body_dx=-1)
        frames.append(im)
    return frames


def anim_R1_dawn_citadel(assets: dict, is_back: bool) -> list[Image.Image]:
    """[R · 불멸의 성벽] 여명의 성채 (8F, 10fps): 성검 지면 시전 본체 모션 (성채 수호 문양은 타겟 히트박스 최단점 분리 VFX로 설치!)."""
    frames = []
    for f in range(8):
        bg, fg = new_buf(), new_buf()
        if f == 0:  # Raise blazing sword to invoke citadel glyph
            draw_sparkle(fg, 36, 16, 2, SHINE, GOLD_L)
            im = compose_skill_frame(assets, is_back, tint_gold=0.2,
                sword_key="sword_up_glow", sword_off=(5, -12), sword_front=True,
                shield_off=(-7, 1), bg_vfx=bg, fg_vfx=fg)
        elif f == 1:  # Drive sword downward to cast!
            draw_ground_ellipse_ring(bg, 32, 47, 10, 4, GOLD, GOLD_L)
            im = compose_skill_frame(assets, is_back, body_dx=2, squash_y=1, lean_x=1, tint_gold=0.25,
                sword_key="sword_down_glow", sword_off=(12, 2), sword_front=True,
                shield_key="shield_guard", shield_off=(-6, 1), bg_vfx=bg, fg_vfx=fg)
        elif f == 2:  # Cast pulse at sword tip -> Citadel Glyph blooms on target hitbox closest ground point!
            draw_ground_ellipse_ring(bg, 32, 47, 13, 5, GOLD, SHINE)
            draw_sparkle(fg, 44, 45, 3, SHINE, GOLD_L)
            im = compose_skill_frame(assets, is_back, body_dx=2, squash_y=1, lean_x=1, tint_gold=0.28,
                sword_key="sword_down_glow", sword_off=(12, 3), sword_front=True,
                shield_key="shield_guard", shield_off=(-6, 1), bg_vfx=bg, fg_vfx=fg)
        elif f in (3, 4):  # Hold cast posture with soft golden aura around Paladin
            draw_ground_ellipse_ring(bg, 32, 47, 12, 5, GOLD_M, GOLD_L)
            draw_sparkle(fg, 44, 41 - (f - 3) * 3, 1, SHINE, GOLD_L)
            im = compose_skill_frame(assets, is_back, body_dx=1, tint_gold=0.18 if f == 3 else 0.1,
                sword_key="sword_down" if f == 3 else "sword_idle",
                sword_off=(11, 2) if f == 3 else (9, -3),
                bg_vfx=bg, fg_vfx=fg)
        elif f == 5:
            im = compose_skill_frame(assets, is_back, body_dx=1, sword_key="sword_idle", sword_off=(9, -3))
        else:
            im = compose_skill_frame(assets, is_back)
        frames.append(im)
    return frames


def anim_R2_dawn_oath(assets: dict, is_back: bool) -> list[Image.Image]:
    """[R · 태양의 집행관] 여명의 맹세 (6F, 12fps): 검↔방패 태세 전환 + 태양 성광 링 폭발."""
    frames = []
    for f in range(6):
        bg, fg = new_buf(), new_buf()
        if f == 0:  # Cross sword & shield over chest (stance lock!)
            draw_ground_ellipse_ring(bg, 32, 47, 10, 4, GOLD, GOLD_L)
            im = compose_skill_frame(assets, is_back, squash_y=1, tint_gold=0.22,
                sword_key="sword_up", sword_off=(2, -6), sword_front=True,
                shield_key="shield_guard", shield_off=(-2, 0), shield_front=True, bg_vfx=bg)
        elif f == 1:  # SOLAR FLASH! Cross bursts outward into blazing Sun Ring!
            draw_ground_ellipse_ring(bg, 32, 47, 16, 7, GOLD, SHINE, (255, 240, 146, 85))
            draw_cross_flash(fg, 32, 37, arm=12, diag=9, core=SHINE, edge=GOLD_L, outer=GOLD)
            draw_slash_arc(fg, 32, 37, 16, 15, 0, 355, thickness=2.6, core=SHINE, mid=GOLD_L, tail=GOLD)
            im = compose_skill_frame(assets, is_back, body_dy=-2, tint_gold=0.45,
                sword_key="sword_up_glow", sword_off=(10, -10), sword_front=True,
                shield_key="shield_guard", shield_off=(-9, -1), shield_front=True, bg_vfx=bg, fg_vfx=fg)
        elif f == 2:  # Sun Oath Sword Stance ignited — blazing golden aura & orbiting sun sparks!
            draw_ground_ellipse_ring(bg, 32, 47, 19, 8, GOLD_M, GOLD_L)
            draw_slash_arc(fg, 32, 37, 20, 18, -140, 150, thickness=2.0, core=GOLD_L, mid=GOLD, tail=(232, 162, 42, 140))
            for sx, sy in [(18, 28), (46, 28), (32, 16), (20, 44), (44, 44)]:
                draw_sparkle(fg, sx, sy, 2, SHINE, GOLD_L)
            im = compose_skill_frame(assets, is_back, body_dy=-1, cape_flare=2, tint_gold=0.3,
                sword_key="sword_horiz_glow", sword_off=(13, -4), sword_front=True,
                shield_key="shield_guard", shield_off=(-9, 1), bg_vfx=bg, fg_vfx=fg)
        elif f == 3:  # Radiant sword poise with warm golden embers
            draw_ground_ellipse_ring(bg, 32, 47, 16, 6, GOLD_S, GOLD)
            for sx, sy in [(45, 32), (49, 37), (38, 24)]:
                draw_sparkle(fg, sx, sy, 1, SHINE, GOLD_L)
            im = compose_skill_frame(assets, is_back, tint_gold=0.18,
                sword_key="sword_idle", sword_off=(10, -4), shield_off=(-7, 2), bg_vfx=bg, fg_vfx=fg)
        elif f == 4:
            draw_sparkle(fg, 44, 34, 1, GOLD_L, GOLD)
            im = compose_skill_frame(assets, is_back, tint_gold=0.08, fg_vfx=fg)
        else:
            im = compose_skill_frame(assets, is_back)
        frames.append(im)
    return frames


def anim_R3_mirror_guard(assets: dict, is_back: bool) -> list[Image.Image]:
    """[R · 응보의 거울방패] 거울 수호 (6F, 12fps): 청백 거울 결계 전개 → 정밀 방어 0.6초 다이아몬드 플래시 & 응보 반사."""
    frames = []
    for f in range(6):
        bg, fg = new_buf(), new_buf()
        if f == 0:  # Raise crystalline mirror shield
            draw_ground_ellipse_ring(bg, 32, 47, 12, 5, BLUE, CYAN_L)
            im = compose_skill_frame(assets, is_back, squash_y=1, tint_cyan=0.22,
                sword_key="sword_idle", sword_off=(7, -2),
                shield_key="shield_mirror", shield_off=(3, 0), shield_front=True, bg_vfx=bg)
        elif f == 1:  # Crystalline hexagonal mirror barrier forms!
            draw_ground_ellipse_ring(bg, 32, 47, 15, 6, BLUE, CYAN_W, (124, 206, 255, 65))
            draw_dome_barrier(fg, 33, 37, 15, 16, rim_hi=CYAN_W, rim=CYAN_L, fill=(66, 152, 248, 48))
            # Prismatic mirror pane lines
            line_px(fg, 44, 27, 48, 37, SHINE, 2)
            line_px(fg, 48, 37, 44, 47, CYAN_L, 2)
            im = compose_skill_frame(assets, is_back, tint_cyan=0.32,
                sword_key="sword_idle", sword_off=(-8, -3), sword_front=False,
                shield_key="shield_mirror", shield_off=(8, 2), bg_vfx=bg, fg_vfx=fg)
        elif f == 2:  # PEAK JUST-GUARD FLASH! Precision 0.6s diamond retribution burst!
            draw_ground_ellipse_ring(bg, 32, 47, 18, 7, BLUE_L, SHINE, (166, 238, 255, 85))
            draw_dome_barrier(fg, 33, 37, 16, 17, rim_hi=SHINE, rim=CYAN_W, fill=(166, 238, 255, 60))
            draw_cross_flash(fg, 46, 37, arm=10, diag=7, core=SHINE, edge=CYAN_L, outer=BLUE)
            # Retribution golden-cyan counter ring shooting forward
            draw_slash_arc(fg, 40, 37, 17, 15, -65, 65, thickness=3.6, core=SHINE, mid=GOLD_L, tail=CYAN_L)
            im = compose_skill_frame(assets, is_back, body_dx=-1, tint_cyan=0.45,
                sword_key="sword_up_glow", sword_off=(-7, -8), sword_front=False,
                shield_key="shield_mirror", shield_off=(9, 2), bg_vfx=bg, fg_vfx=fg)
        elif f == 3:  # Retribution stack orb orbits behind Guardian!
            draw_dome_barrier(fg, 33, 37, 16, 17, rim_hi=CYAN_L, rim=BLUE_L, fill=(66, 152, 248, 34), hex_marks=False)
            draw_cross_flash(fg, 22, 24, arm=4, diag=3, core=SHINE, edge=GOLD_L, outer=CYAN_L)
            draw_sparkle(fg, 48, 35, 2, SHINE, CYAN_L)
            im = compose_skill_frame(assets, is_back, tint_cyan=0.2,
                sword_key="sword_idle", sword_off=(8, -2),
                shield_key="shield_mirror", shield_off=(3, 1), shield_front=True, bg_vfx=bg, fg_vfx=fg)
        elif f == 4:
            draw_sparkle(fg, 22, 24, 2, GOLD_L, CYAN_L)
            draw_sparkle(fg, 44, 38, 1, CYAN_L, BLUE_L)
            im = compose_skill_frame(assets, is_back, fg_vfx=fg)
        else:
            im = compose_skill_frame(assets, is_back)
        frames.append(im)
    return frames


def anim_F_dawns_call(assets: dict, is_back: bool) -> list[Image.Image]:
    """[F 도발/인계] 여명의 부름 (6F, 10fps): 성검을 하늘로 치켜들며 황금 도발 광륜 & 종파동 확산."""
    frames = []
    for f in range(6):
        bg, fg = new_buf(), new_buf()
        if f == 0:  # Salute preparation
            im = compose_skill_frame(assets, is_back, squash_y=1,
                sword_key="sword_up", sword_off=(7, -9), sword_front=True,
                shield_key="shield_guard", shield_off=(-6, 1))
        elif f == 1:  # Thrust blazing sword high to the sky! Beacon spark ignites at tip!
            draw_ground_ellipse_ring(bg, 32, 47, 12, 5, GOLD, GOLD_L)
            draw_cross_flash(fg, 38, 13, arm=7, diag=4, core=SHINE, edge=GOLD_L, outer=GOLD)
            im = compose_skill_frame(assets, is_back, body_dy=-1, tint_gold=0.25,
                sword_key="sword_up_glow", sword_off=(6, -15), sword_front=True,
                shield_key="shield_guard", shield_off=(-7, 1), bg_vfx=bg, fg_vfx=fg)
        elif f == 2:  # PEAK TAUNT WAVE: Twin concentric golden call ripples radiate outward!
            draw_ground_ellipse_ring(bg, 32, 47, 19, 8, GOLD, SHINE)
            draw_ground_ellipse_ring(bg, 32, 47, 11, 5, GOLD_L, SHINE)
            draw_ground_ellipse_ring(fg, 38, 14, 12, 5, GOLD_L, SHINE)
            draw_cross_flash(fg, 38, 13, arm=9, diag=5, core=SHINE, edge=GOLD_L, outer=GOLD)
            im = compose_skill_frame(assets, is_back, body_dy=-1, cape_flare=2, tint_gold=0.3,
                sword_key="sword_up_glow", sword_off=(6, -16), sword_front=True,
                shield_key="shield_guard", shield_off=(-8, 1), bg_vfx=bg, fg_vfx=fg)
        elif f == 3:  # Outer threat pulse reaches edge of canvas!
            draw_ground_ellipse_ring(bg, 32, 47, 25, 10, GOLD_M, GOLD_L)
            draw_ground_ellipse_ring(fg, 38, 14, 17, 7, GOLD, GOLD_L)
            draw_sparkle(fg, 38, 13, 3, SHINE, GOLD_L)
            im = compose_skill_frame(assets, is_back, tint_gold=0.18,
                sword_key="sword_up_glow", sword_off=(6, -15), sword_front=True,
                shield_key="shield_guard", shield_off=(-7, 1), bg_vfx=bg, fg_vfx=fg)
        elif f == 4:
            draw_ground_ellipse_ring(bg, 32, 47, 29, 11, GOLD_S, GOLD_M)
            draw_sparkle(fg, 38, 16, 1, GOLD_L, GOLD)
            im = compose_skill_frame(assets, is_back, sword_key="sword_up", sword_off=(7, -11), bg_vfx=bg, fg_vfx=fg)
        else:
            im = compose_skill_frame(assets, is_back)
        frames.append(im)
    return frames


def anim_V_first_dawn_sanctuary(assets: dict, is_back: bool) -> list[Image.Image]:
    """[V 필살기] 첫 번째 아침의 성역 (10F, 11fps): 성검·방패 하늘 교차 → 거대 여명 빛기둥 강림 → 성역 마법진 + 천사 날개 + 파티 보호막 돔!"""
    frames = []
    for f in range(10):
        bg, fg = new_buf(), new_buf()
        if f == 0:  # Crouch & gather ultimate dawn gauge
            draw_ground_ellipse_ring(bg, 32, 47, 11, 5, GOLD_S, GOLD)
            for sx, sy in [(20, 42), (44, 42), (26, 26), (38, 26)]:
                draw_sparkle(fg, sx, sy, 1, GOLD_L, GOLD)
            im = compose_skill_frame(assets, is_back, squash_y=1, tint_gold=0.2,
                sword_key="sword_up", sword_off=(4, -9), sword_front=True,
                shield_key="shield_guard", shield_off=(-4, 0), shield_front=True, bg_vfx=bg, fg_vfx=fg)
        elif f == 1:  # Lift blazing sword & shield skyward — sky beam opens!
            draw_dawn_pillar(bg, 32, 47, half_w=3, intensity=0.55)
            draw_ground_ellipse_ring(bg, 32, 47, 15, 6, GOLD, GOLD_L, (255, 240, 146, 60))
            draw_sparkle(fg, 32, 12, 4, SHINE, GOLD_L)
            im = compose_skill_frame(assets, is_back, body_dy=-2, cape_flare=2, tint_gold=0.35,
                sword_key="sword_up_glow", sword_off=(8, -14), sword_front=True,
                shield_key="shield_guard", shield_off=(-8, -4), shield_front=True, bg_vfx=bg, fg_vfx=fg)
        elif f == 2:  # Sky pillar widens & angelic wings ignite!
            draw_dawn_pillar(bg, 32, 47, half_w=7, intensity=0.82)
            draw_holy_wings(bg, 32, 34, span=18, spread=0.85)
            draw_ground_ellipse_ring(bg, 32, 47, 20, 8, GOLD, SHINE, (255, 240, 146, 85), cross=True)
            draw_cross_flash(fg, 32, 14, arm=8, diag=5)
            im = compose_skill_frame(assets, is_back, body_dy=-3, cape_flare=2, tint_gold=0.45,
                sword_key="sword_up_glow", sword_off=(9, -15), sword_front=True,
                shield_key="shield_guard", shield_off=(-9, -5), shield_front=True, bg_vfx=bg, fg_vfx=fg)
        elif f == 3:  # CLIMAX 1: Drive sword down — MASSIVE First Dawn Sanctuary Pillar explodes!
            draw_dawn_pillar(bg, 32, 48, half_w=13, intensity=1.0)
            draw_holy_wings(bg, 32, 33, span=25, spread=1.0)
            draw_ground_ellipse_ring(bg, 32, 48, 26, 11, GOLD, SHINE, (255, 250, 210, 110), cross=True)
            draw_cross_flash(fg, 32, 34, arm=15, diag=10, core=SHINE, edge=DAWN_W, outer=GOLD_L)
            draw_ground_cracks(bg, 32, 48, 18, glow=True)
            im = compose_skill_frame(assets, is_back, squash_y=1, cape_flare=2, tint_gold=0.55,
                sword_key="sword_down_glow", sword_off=(10, 1), sword_front=True,
                shield_key="shield_guard", shield_off=(-9, 1), shield_front=True, bg_vfx=bg, fg_vfx=fg)
        elif f == 4:  # CLIMAX 2: Grand Sanctuary Dome + Full Wings + Party Protection Pulse!
            draw_dawn_pillar(bg, 32, 48, half_w=10, intensity=0.85)
            draw_holy_wings(bg, 32, 33, span=25, spread=1.0)
            draw_ground_ellipse_ring(bg, 32, 48, 26, 10, GOLD, SHINE, (255, 240, 146, 90), cross=True)
            draw_dome_barrier(fg, 32, 36, 22, 19, rim_hi=SHINE, rim=GOLD_L, fill=(255, 240, 146, 52))
            for sx, sy in [(13, 22), (51, 22), (32, 11), (16, 40), (48, 40)]:
                draw_sparkle(fg, sx, sy, 2, SHINE, GOLD_L)
            im = compose_skill_frame(assets, is_back, cape_flare=2, tint_gold=0.45,
                sword_key="sword_down_glow", sword_off=(10, 1), sword_front=True,
                shield_key="shield_guard", shield_off=(-9, 1), bg_vfx=bg, fg_vfx=fg)
        elif f == 5:  # Sanctuary Dome expands cleanly with heavenly sparkles
            draw_dawn_pillar(bg, 32, 48, half_w=6, intensity=0.55)
            draw_holy_wings(bg, 32, 32, span=24, spread=0.95, col_hi=DAWN_W, col_m=GOLD_L, col_s=GOLD)
            draw_ground_ellipse_ring(bg, 32, 48, 27, 10, GOLD_M, GOLD_L, (255, 240, 146, 65), cross=True)
            draw_dome_barrier(fg, 32, 36, 24, 21, rim_hi=GOLD_L, rim=GOLD, fill=(255, 240, 146, 36))
            for sx, sy in [(16, 18), (48, 18), (24, 12), (40, 12), (32, 22)]:
                draw_sparkle(fg, sx, sy, 2, SHINE, GOLD_L)
            im = compose_skill_frame(assets, is_back, tint_gold=0.32,
                sword_key="sword_down_glow", sword_off=(10, 1), sword_front=True,
                shield_key="shield_guard", shield_off=(-9, 1), bg_vfx=bg, fg_vfx=fg)
        elif f == 6:  # Dawn motes gently ascend from sanctuary floor
            draw_holy_wings(bg, 32, 31, span=22, spread=0.85, col_hi=GOLD_L, col_m=GOLD, col_s=GOLD_S)
            draw_ground_ellipse_ring(bg, 32, 48, 26, 10, GOLD, GOLD_L, (255, 240, 146, 48), cross=True)
            draw_dome_barrier(fg, 32, 36, 25, 22, rim_hi=GOLD, rim=GOLD_S, fill=(255, 240, 146, 20), hex_marks=False)
            for sx, sy in [(18, 26), (46, 24), (28, 16), (38, 18), (14, 38), (50, 36)]:
                draw_sparkle(fg, sx, sy, 1, SHINE, GOLD_L)
            im = compose_skill_frame(assets, is_back, tint_gold=0.22,
                sword_key="sword_idle", sword_off=(10, -2),
                shield_key="shield_guard", shield_off=(-7, 1), bg_vfx=bg, fg_vfx=fg)
        elif f == 7:
            draw_ground_ellipse_ring(bg, 32, 48, 26, 10, GOLD_S, GOLD, (255, 240, 146, 28), cross=True)
            for sx, sy in [(20, 20), (44, 20), (32, 14)]:
                draw_sparkle(fg, sx, sy, 1, GOLD_L, GOLD)
            im = compose_skill_frame(assets, is_back, tint_gold=0.12, bg_vfx=bg, fg_vfx=fg)
        elif f == 8:
            draw_ground_ellipse_ring(bg, 32, 48, 22, 9, GOLD_S, GOLD_S)
            im = compose_skill_frame(assets, is_back, bg_vfx=bg)
        else:
            im = compose_skill_frame(assets, is_back)
        frames.append(im)
    return frames


# ==============================================================================
# 5B. SEPARATE WORLD / TARGET-HITBOX-CLOSEST VFX ANIMATIONS (64x64 RGBA!)
#     Unity spawns these at targetCollider.ClosestPoint(paladin.position) so
#     explosions, citadel glyphs, judgment swords, and projectiles always lock
#     onto the enemy hitbox's closest edge to the character!
# ==============================================================================

def vfx_01_dawn_cross_burst(assets: dict) -> list[Image.Image]:
    """십자 여명 폭발 (6F, 12fps, pivot 32,46): 여명의 검격(1-3) 타겟 히트박스 최단점 폭발!"""
    frames = []
    for f in range(6):
        b = new_buf()
        if f == 0:  # Impact flash spark
            draw_ground_ellipse_ring(b, 32, 46, 10, 4, GOLD, SHINE, (255, 248, 200, 110))
            draw_cross_flash(b, 32, 42, arm=9, diag=6)
        elif f == 1:  # PEAK: towering dawn flash beam + ground fissures + big sacred cross!
            draw_ground_cracks(b, 32, 46, 15, glow=True)
            draw_ground_ellipse_ring(b, 32, 46, 18, 7, GOLD, SHINE, (255, 240, 146, 95), cross=True)
            draw_dawn_pillar(b, 32, 46, half_w=6, intensity=0.95)
            draw_cross_flash(b, 32, 40, arm=14, diag=9)
        elif f == 2:  # Expanding golden cross shockwave + ascending dawnlight motes
            draw_ground_cracks(b, 32, 46, 17, glow=True)
            draw_ground_ellipse_ring(b, 32, 46, 22, 9, GOLD_M, GOLD_L, (255, 240, 146, 55), cross=True)
            draw_dawn_pillar(b, 32, 46, half_w=4, intensity=0.65)
            draw_cross_flash(b, 32, 39, arm=10, diag=6, core=DAWN_W, edge=GOLD_L, outer=GOLD)
            for sx, sy in [(22, 32), (42, 30), (32, 22), (26, 40), (38, 38)]:
                draw_sparkle(b, sx, sy, 1, SHINE, GOLD_L)
        elif f == 3:
            draw_ground_cracks(b, 32, 46, 16, glow=True)
            draw_ground_ellipse_ring(b, 32, 46, 25, 10, GOLD_S, GOLD)
            draw_dawn_pillar(b, 32, 46, half_w=2, intensity=0.38)
            for sx, sy in [(20, 26), (44, 24), (32, 16), (26, 33), (38, 31)]:
                draw_sparkle(b, sx, sy, 1, SHINE, GOLD_L)
        elif f == 4:
            draw_ground_cracks(b, 32, 46, 13, glow=False)
            for sx, sy in [(23, 20), (41, 20), (32, 13)]:
                draw_sparkle(b, sx, sy, 1, GOLD_L, GOLD)
        else:
            draw_sparkle(b, 32, 18, 1, GOLD, GOLD_S)
        frames.append(Image.fromarray(b, "RGBA"))
    return frames


def vfx_02_shield_slam_impact(assets: dict) -> list[Image.Image]:
    """방패·심판 지면 충격파 (6F, 12fps, pivot 32,46): 방패 연격(2-1) / 심판 강타(3-3) 고무력화 충격!"""
    frames = []
    for f in range(6):
        b = new_buf()
        if f == 0:
            draw_ground_ellipse_ring(b, 32, 46, 12, 5, GOLD, SHINE, (255, 240, 146, 110))
            draw_cross_flash(b, 32, 44, arm=10, diag=7)
            draw_dust_puff(b, 22, 46, 3, 0.9); draw_dust_puff(b, 42, 46, 3, 0.9)
        elif f == 1:
            draw_ground_cracks(b, 32, 46, 18, glow=True)
            draw_ground_ellipse_ring(b, 32, 46, 20, 8, GOLD, SHINE, (255, 240, 146, 85))
            draw_cross_flash(b, 32, 43, arm=12, diag=8)
            draw_dust_puff(b, 18, 45, 3, 0.95); draw_dust_puff(b, 46, 45, 3, 0.95)
        elif f == 2:
            draw_ground_cracks(b, 32, 46, 20, glow=True)
            draw_ground_ellipse_ring(b, 32, 46, 24, 10, GOLD_M, GOLD_L)
            draw_dust_puff(b, 14, 44, 2, 0.75); draw_dust_puff(b, 50, 44, 2, 0.75)
            draw_sparkle(b, 32, 34, 2, SHINE, GOLD_L)
        elif f == 3:
            draw_ground_cracks(b, 32, 46, 18, glow=True)
            draw_ground_ellipse_ring(b, 32, 46, 27, 11, GOLD_S, GOLD)
            draw_dust_puff(b, 12, 43, 2, 0.45); draw_dust_puff(b, 52, 43, 2, 0.45)
        elif f == 4:
            draw_ground_cracks(b, 32, 46, 14, glow=False)
            draw_sparkle(b, 26, 38, 1, GOLD_L, GOLD); draw_sparkle(b, 38, 38, 1, GOLD_L, GOLD)
        else:
            draw_ground_cracks(b, 32, 46, 10, glow=False)
        frames.append(Image.fromarray(b, "RGBA"))
    return frames


def vfx_03_sword_wave_proj(assets: dict) -> list[Image.Image]:
    """성검 파동 검기 (5F, 14fps, pivot 32,32): 성검 파동(2-2) 비행 초승달 검기 & 히트박스 적중 폭발!"""
    frames = []
    for f in range(5):
        b = new_buf()
        if f in (0, 1):  # Flying twin golden crescent wave (flipped horizontally when heading left)
            draw_crescent_wave(b, 33 + f, 32, h=20, thick=5, core=SHINE, mid=GOLD_L, tail=GOLD)
            draw_crescent_wave(b, 26 + f, 32, h=14, thick=3, core=GOLD_L, mid=GOLD, tail=GOLD_S)
            draw_sparkle(b, 31, 22, 1, SHINE, GOLD_L); draw_sparkle(b, 31, 42, 1, SHINE, GOLD_L)
        elif f == 2:  # Impact burst on target hitbox closest edge!
            draw_crescent_wave(b, 34, 32, h=24, thick=4, core=SHINE, mid=DAWN_W, tail=GOLD_L)
            draw_cross_flash(b, 32, 32, arm=11, diag=8)
        elif f == 3:
            draw_cross_flash(b, 32, 32, arm=8, diag=5, core=DAWN_W, edge=GOLD_L, outer=GOLD)
            for sx, sy in [(24, 24), (40, 24), (24, 40), (40, 40)]:
                draw_sparkle(b, sx, sy, 1, SHINE, GOLD_L)
        else:
            for sx, sy in [(26, 26), (38, 38), (32, 22)]:
                draw_sparkle(b, sx, sy, 1, GOLD_L, GOLD)
        frames.append(Image.fromarray(b, "RGBA"))
    return frames


def vfx_04_judgment_heaven_sword(assets: dict) -> list[Image.Image]:
    """천상 심판검 강타 (6F, 12fps, pivot 32,46): 심판 연격(2-3) 타겟 히트박스 최단점 천상 심판검 낙하!"""
    frames = []
    for f in range(6):
        b = new_buf()
        if f == 0:  # Sky-beam lock-on over target hitbox
            draw_dawn_pillar(b, 32, 46, half_w=3, intensity=0.55)
            draw_ground_ellipse_ring(b, 32, 46, 12, 5, GOLD, SHINE)
            draw_sparkle(b, 32, 10, 3, SHINE, GOLD_L)
        elif f == 1:  # PEAK: Giant heavenly golden Judgment Sword crashes straight down!
            draw_dawn_pillar(b, 32, 46, half_w=7, intensity=0.95)
            rect(b, 30, 8, 35, 42, SHINE)
            rect(b, 29, 10, 30, 41, GOLD_L); rect(b, 35, 10, 36, 41, GOLD)
            rect(b, 25, 16, 40, 19, GOLD_L); rect(b, 26, 17, 39, 18, SHINE)
            draw_ground_cracks(b, 32, 46, 16, glow=True)
            draw_ground_ellipse_ring(b, 32, 46, 18, 7, GOLD, SHINE, (255, 240, 146, 95))
            draw_cross_flash(b, 32, 44, arm=11, diag=7)
        elif f == 2:  # Embedded judgment sword + expanding stagger shockwave!
            draw_dawn_pillar(b, 32, 46, half_w=4, intensity=0.6)
            rect(b, 30, 12, 35, 44, DAWN_W)
            rect(b, 29, 14, 30, 43, GOLD); rect(b, 35, 14, 36, 43, GOLD_S)
            rect(b, 26, 19, 39, 21, GOLD_L)
            draw_ground_cracks(b, 32, 46, 19, glow=True)
            draw_ground_ellipse_ring(b, 32, 46, 23, 9, GOLD_M, GOLD_L)
            draw_dust_puff(b, 18, 46, 2, 0.85); draw_dust_puff(b, 46, 46, 2, 0.85)
        elif f == 3:
            draw_ground_cracks(b, 32, 46, 17, glow=True)
            draw_ground_ellipse_ring(b, 32, 46, 26, 10, GOLD_S, GOLD)
            for sx, sy in [(26, 24), (38, 22), (32, 14), (24, 36), (40, 36)]:
                draw_sparkle(b, sx, sy, 1, SHINE, GOLD_L)
        elif f == 4:
            draw_ground_cracks(b, 32, 46, 13, glow=False)
            draw_sparkle(b, 32, 28, 2, GOLD_L, GOLD)
        else:
            draw_ground_cracks(b, 32, 46, 9, glow=False)
        frames.append(Image.fromarray(b, "RGBA"))
    return frames


def vfx_05_light_spear_proj(assets: dict) -> list[Image.Image]:
    """빛창 투사체 & 적중 (5F, 14fps, pivot 32,32): 빛창 투척(3-1) 비행 빛창 & 히트박스 최단점 관통 섬광!"""
    frames = []
    spear = assets["light_spear"]
    for f in range(5):
        b = new_buf()
        if f in (0, 1):  # Flying blazing golden light spear + light wake
            line_px(b, 8, 32, 38, 32, GOLD, 2)
            line_px(b, 14, 32, 40, 32, DAWN_W, 1)
            im = Image.fromarray(b, "RGBA")
            blit_centered(im, spear, 34, 32)
            frames.append(im)
            continue
        elif f == 2:  # Piercing hit burst at target hitbox closest point!
            draw_cross_flash(b, 32, 32, arm=12, diag=8, core=SHINE, edge=GOLD_L, outer=CYAN_L)
            line_px(b, 18, 32, 46, 32, SHINE, 2)
        elif f == 3:
            draw_cross_flash(b, 32, 32, arm=8, diag=5, core=DAWN_W, edge=GOLD_L, outer=GOLD)
            draw_sparkle(b, 24, 24, 1, SHINE, CYAN_L); draw_sparkle(b, 40, 40, 1, SHINE, GOLD_L)
        else:
            draw_sparkle(b, 32, 32, 2, GOLD_L, GOLD)
        frames.append(Image.fromarray(b, "RGBA"))
    return frames


def vfx_06_counter_impact(assets: dict) -> list[Image.Image]:
    """카운터 방패 충격 (5F, 14fps, pivot 32,36): 심판의 방패치기(4) 히트박스 최단점 청백·황금 카운터 폭발!"""
    frames = []
    for f in range(5):
        b = new_buf()
        if f == 0:
            draw_cross_flash(b, 32, 36, arm=11, diag=8, core=SHINE, edge=CYAN_L, outer=BLUE)
            draw_slash_arc(b, 26, 36, 14, 12, -68, 68, thickness=4.5, core=SHINE, mid=CYAN_L, tail=BLUE)
        elif f == 1:
            draw_cross_flash(b, 32, 36, arm=13, diag=9, core=SHINE, edge=GOLD_L, outer=CYAN_L)
            draw_slash_arc(b, 28, 36, 17, 14, -72, 72, thickness=3.8, core=CYAN_W, mid=GOLD_L, tail=BLUE)
        elif f == 2:
            draw_slash_arc(b, 30, 36, 20, 16, -65, 65, thickness=2.5, core=CYAN_L, mid=BLUE_L, tail=BLUE)
            for sx, sy in [(22, 24), (42, 26), (24, 46), (44, 44)]:
                draw_sparkle(b, sx, sy, 2, SHINE, CYAN_L)
        elif f == 3:
            for sx, sy in [(20, 22), (44, 24), (22, 48), (44, 46)]:
                draw_sparkle(b, sx, sy, 1, GOLD_L, CYAN_L)
        else:
            draw_sparkle(b, 32, 36, 1, CYAN_L, BLUE)
        frames.append(Image.fromarray(b, "RGBA"))
    return frames


def vfx_07_dawn_citadel_glyph(assets: dict) -> list[Image.Image]:
    """여명의 성채 수호 문양 (8F, 10fps, pivot 32,46, layer=ground): R1 여명의 성채 지상 수호 문양 + 성벽 빛기둥!"""
    frames = []
    for f in range(8):
        b = new_buf()
        if f == 0:  # Initial glyph ignition
            draw_ground_ellipse_ring(b, 32, 46, 11, 5, GOLD, SHINE, (255, 240, 146, 90))
            draw_cross_flash(b, 32, 46, arm=8, diag=4)
        elif f == 1:  # Rapid bloom to full sanctuary glyph!
            draw_ground_ellipse_ring(b, 32, 46, 20, 9, GOLD, SHINE, (255, 240, 146, 95), cross=True)
            draw_cross_flash(b, 32, 46, arm=11, diag=5)
        elif f in (2, 3, 4, 5):  # Active Sanctuary Wall Glyph pulsing with rising golden barrier pillars!
            pulse = 22 if f in (3, 4) else 21
            draw_ground_ellipse_ring(b, 32, 46, pulse, 9, GOLD, GOLD_L, (255, 240, 146, 78), cross=True)
            draw_ground_ellipse_ring(b, 32, 46, pulse - 5, 6, GOLD_L, SHINE)
            wall_h = 10 + (3 if f in (3, 4) else 0)
            for wx, wy_base in [(12, 46), (22, 39), (42, 39), (52, 46), (32, 37)]:
                line_px(b, wx, wy_base, wx, wy_base - wall_h, GOLD_L, 1)
                put(b, wx, wy_base - wall_h, SHINE)
            draw_sparkle(b, 20 + (f * 3) % 24, 32 - (f - 2) * 2, 1, SHINE, GOLD_L)
            draw_sparkle(b, 44 - (f * 3) % 24, 30 - (f - 2) * 2, 1, SHINE, GOLD_L)
        elif f == 6:  # Calm persistent floor glyph state
            draw_ground_ellipse_ring(b, 32, 46, 21, 9, GOLD, GOLD_L, (255, 240, 146, 62), cross=True)
            for wx, wy_base in [(12, 46), (32, 37), (52, 46)]:
                line_px(b, wx, wy_base, wx, wy_base - 6, GOLD, 1)
                put(b, wx, wy_base - 6, GOLD_L)
        else:
            draw_ground_ellipse_ring(b, 32, 46, 20, 8, GOLD_M, GOLD_L, (255, 240, 146, 52), cross=True)
        frames.append(Image.fromarray(b, "RGBA"))
    return frames


def vfx_08_first_dawn_pillar(assets: dict) -> list[Image.Image]:
    """첫 번째 아침 천상 빛기둥 (8F, 11fps, pivot 32,46): 필살기(V) 타겟 히트박스 최단점 공격 빛기둥 강림!"""
    frames = []
    for f in range(8):
        b = new_buf()
        if f == 0:
            draw_dawn_pillar(b, 32, 46, half_w=4, intensity=0.65)
            draw_ground_ellipse_ring(b, 32, 46, 14, 6, GOLD, SHINE, (255, 240, 146, 75))
        elif f == 1:
            draw_dawn_pillar(b, 32, 46, half_w=13, intensity=1.0)
            draw_ground_cracks(b, 32, 46, 20, glow=True)
            draw_ground_ellipse_ring(b, 32, 46, 24, 10, GOLD, SHINE, (255, 252, 220, 115), cross=True)
            draw_cross_flash(b, 32, 38, arm=16, diag=11)
        elif f == 2:
            draw_dawn_pillar(b, 32, 46, half_w=11, intensity=0.92)
            draw_ground_cracks(b, 32, 46, 22, glow=True)
            draw_ground_ellipse_ring(b, 32, 46, 27, 11, GOLD, SHINE, (255, 240, 146, 90), cross=True)
            for sx, sy in [(14, 24), (50, 24), (22, 12), (42, 12), (32, 32)]:
                draw_sparkle(b, sx, sy, 2, SHINE, GOLD_L)
        elif f == 3:
            draw_dawn_pillar(b, 32, 46, half_w=7, intensity=0.72)
            draw_ground_ellipse_ring(b, 32, 46, 28, 11, GOLD_M, GOLD_L, (255, 240, 146, 62), cross=True)
            for sx, sy in [(16, 18), (48, 18), (26, 28), (38, 28)]:
                draw_sparkle(b, sx, sy, 2, SHINE, GOLD_L)
        elif f == 4:
            draw_dawn_pillar(b, 32, 46, half_w=4, intensity=0.45)
            draw_ground_ellipse_ring(b, 32, 46, 26, 10, GOLD_S, GOLD, (255, 240, 146, 36), cross=True)
            for sx, sy in [(18, 22), (46, 22), (32, 14)]:
                draw_sparkle(b, sx, sy, 1, SHINE, GOLD_L)
        elif f == 5:
            draw_ground_ellipse_ring(b, 32, 46, 24, 9, GOLD_S, GOLD)
            draw_sparkle(b, 24, 18, 1, GOLD_L, GOLD); draw_sparkle(b, 40, 18, 1, GOLD_L, GOLD)
        elif f == 6:
            draw_ground_ellipse_ring(b, 32, 46, 20, 8, GOLD_S, GOLD_S)
        else:
            draw_sparkle(b, 32, 24, 1, GOLD, GOLD_S)
        frames.append(Image.fromarray(b, "RGBA"))
    return frames


VFX_SPECS = [
    {
        "slug": "vfx_01_dawn_cross_burst",
        "ko": "십자 여명 폭발", "en": "Dawn Cross Burst",
        "skills": "1-3 여명의 검격",
        "fps": 12.0, "pivot": [32, 46], "layer": "over", "anchor": "target_hitbox_closest", "persist": False,
        "desc": "대상 히트박스 최단점에 터지는 여명 빛기둥 + 십자 성광 폭발 + 지면 균열",
        "fn": vfx_01_dawn_cross_burst,
    },
    {
        "slug": "vfx_02_shield_slam_impact",
        "ko": "방패·심판 지면 충격파", "en": "Shield Slam Impact",
        "skills": "2-1 방패 연격 · 3-3 심판 강타",
        "fps": 12.0, "pivot": [32, 46], "layer": "over", "anchor": "target_hitbox_closest", "persist": False,
        "desc": "대상 히트박스 최단점 바닥에 터지는 고무력화 황금 균열 + 충격파",
        "fn": vfx_02_shield_slam_impact,
    },
    {
        "slug": "vfx_03_sword_wave_proj",
        "ko": "성검 파동 검기", "en": "Holy Sword Wave Projectile",
        "skills": "2-2 성검 파동",
        "fps": 14.0, "pivot": [32, 32], "layer": "over", "anchor": "projectile_to_target", "persist": False,
        "desc": "검 끝에서 사출되어 대상 히트박스 최단점에 적중·폭발하는 쌍초승달 검기",
        "fn": vfx_03_sword_wave_proj,
    },
    {
        "slug": "vfx_04_judgment_heaven_sword",
        "ko": "천상 심판검 강타", "en": "Heavenly Judgment Sword",
        "skills": "2-3 심판 연격",
        "fps": 12.0, "pivot": [32, 46], "layer": "over", "anchor": "target_hitbox_closest", "persist": False,
        "desc": "대상 히트박스 최단점에 천상 황금 심판검이 내리꽂히는 고무력화 폭발",
        "fn": vfx_04_judgment_heaven_sword,
    },
    {
        "slug": "vfx_05_light_spear_proj",
        "ko": "빛창 투사체 & 관통", "en": "Light Spear Projectile",
        "skills": "3-1 빛창 투척",
        "fps": 14.0, "pivot": [32, 32], "layer": "over", "anchor": "projectile_to_target", "persist": False,
        "desc": "팔라딘 손에서 고속 비행해 대상 히트박스 최단점을 관통하는 황금 빛창",
        "fn": vfx_05_light_spear_proj,
    },
    {
        "slug": "vfx_06_counter_impact",
        "ko": "카운터 방패 충격", "en": "Counter Bash Impact",
        "skills": "4 심판의 방패치기",
        "fps": 14.0, "pivot": [32, 36], "layer": "over", "anchor": "target_hitbox_closest", "persist": False,
        "desc": "대상 히트박스 최단점에 터지는 청백·황금 정면 카운터 그로기 충격파",
        "fn": vfx_06_counter_impact,
    },
    {
        "slug": "vfx_07_dawn_citadel_glyph",
        "ko": "여명의 성채 수호 문양", "en": "Dawn Citadel Glyph",
        "skills": "R1 여명의 성채",
        "fps": 10.0, "pivot": [32, 46], "layer": "ground", "anchor": "target_hitbox_closest", "persist": True,
        "desc": "대상 히트박스 최단점 지면에 설치·유지되는 황금 십자 성채 수호 진 (최대 2개)",
        "fn": vfx_07_dawn_citadel_glyph,
    },
    {
        "slug": "vfx_08_first_dawn_pillar",
        "ko": "첫 번째 아침 천상 빛기둥", "en": "First Dawn Sky Pillar",
        "skills": "V 첫 번째 아침의 성역",
        "fps": 11.0, "pivot": [32, 46], "layer": "over", "anchor": "target_hitbox_closest", "persist": False,
        "desc": "대상 히트박스 최단점에 강림하는 필살기 거대 여명 빛기둥 + 성역 폭발",
        "fn": vfx_08_first_dawn_pillar,
    },
]


SKILLS = [
    {
        "slug": "01_key1_combo1_flash_slash",
        "key": "1", "sub": "1-1 콤보", "category": "기본 콤보 (여명의 검술)",
        "skillId": "job.aegis-paladin.slot.gcd1#1",
        "ko": "섬광 베기", "en": "Flash Slash",
        "fps": 12.0, "hitFrame": 2, "peakFrame": 2,
        "desc": "여명의 검술 1단. 빠른 전방 대각 성광 일섬 (위력 100 / 무력화 10)",
        "fn": anim_1_1_flash_slash, "vfx": None,
    },
    {
        "slug": "02_key1_combo2_holy_cross",
        "key": "1", "sub": "1-2 콤보", "category": "기본 콤보 (여명의 검술)",
        "skillId": "job.aegis-paladin.slot.gcd1#2",
        "ko": "신성 교차베기", "en": "Holy Cross Slash",
        "fps": 12.0, "hitFrame": 2, "peakFrame": 2,
        "desc": "여명의 검술 2단. 상향·하향 2연속 X자 성광 교차 베기 (위력 150 / 무력화 15)",
        "fn": anim_1_2_holy_cross, "vfx": None,
    },
    {
        "slug": "03_key1_combo3_dawn_blade",
        "key": "1", "sub": "1-3 완주", "category": "기본 콤보 (여명의 검술)",
        "skillId": "job.aegis-paladin.slot.gcd1#3",
        "ko": "여명의 검격", "en": "Dawn Blade",
        "fps": 12.0, "hitFrame": 3, "peakFrame": 3,
        "desc": "여명의 검술 완주 피니셔. 도약 내려베기 + 대상 히트박스 최단점에 십자 여명 폭발 (성광 +20)",
        "fn": anim_1_3_dawn_blade,
        "vfx": {"slug": "vfx_01_dawn_cross_burst", "anchor": "target_hitbox_closest", "triggerFrame": 3, "layer": "over"},
    },
    {
        "slug": "04_key2_shield_combo",
        "key": "2", "sub": "2 기본", "category": "선택 2번 콤보",
        "skillId": "job.aegis-paladin.slot.gcd2",
        "ko": "방패 연격", "en": "Shield Combo",
        "fps": 12.0, "hitFrame": 3, "peakFrame": 3,
        "desc": "방패 강타 → 내려찍기 → 대상 히트박스 최단점 충격파 + 자기 보호막 10% (성광 +20)",
        "fn": anim_2_1_shield_combo,
        "vfx": {"slug": "vfx_02_shield_slam_impact", "anchor": "target_hitbox_closest", "triggerFrame": 3, "layer": "over"},
    },
    {
        "slug": "05_key2_sword_wave",
        "key": "2", "sub": "2 교체", "category": "선택 2번 콤보",
        "skillId": "aegis.combo.wave",
        "ko": "성검 파동", "en": "Holy Sword Wave",
        "fps": 12.0, "hitFrame": 1, "peakFrame": 1,
        "desc": "중거리 12m 성광 초승달 검기 사출 → 대상 히트박스 최단점에 적중·폭발 (피해 80%)",
        "fn": anim_2_2_sword_wave,
        "vfx": {"slug": "vfx_03_sword_wave_proj", "anchor": "projectile_to_target", "triggerFrame": 1, "layer": "over"},
    },
    {
        "slug": "06_key2_judgment_combo",
        "key": "2", "sub": "2 교체", "category": "선택 2번 콤보",
        "skillId": "aegis.combo.judgment",
        "ko": "심판 연격", "en": "Judgment Combo",
        "fps": 12.0, "hitFrame": 3, "peakFrame": 3,
        "desc": "방패 파쇄 → 대상 히트박스 최단점에 천상 심판검 강타 (무력화 2배 강화)",
        "fn": anim_2_3_judgment_combo,
        "vfx": {"slug": "vfx_04_judgment_heaven_sword", "anchor": "target_hitbox_closest", "triggerFrame": 3, "layer": "over"},
    },
    {
        "slug": "07_key3_light_spear",
        "key": "3", "sub": "3 기본", "category": "선택 3번 보조",
        "skillId": "job.aegis-paladin.slot.offgcd1",
        "ko": "빛창 투척", "en": "Light Spear Throw",
        "fps": 12.0, "hitFrame": 2, "peakFrame": 2,
        "desc": "중거리 20m 즉발 투척. 황금 빛창이 대상 히트박스 최단점을 관통 (위력 180 / 성광 +10)",
        "fn": anim_3_1_light_spear,
        "vfx": {"slug": "vfx_05_light_spear_proj", "anchor": "projectile_to_target", "triggerFrame": 2, "layer": "over"},
    },
    {
        "slug": "08_key3_guardian_hand",
        "key": "3", "sub": "3 교체", "category": "선택 3번 보조",
        "skillId": "aegis.support.hand",
        "ko": "수호자의 손길", "en": "Guardian's Hand",
        "fps": 10.0, "hitFrame": 2, "peakFrame": 2,
        "desc": "자신 또는 지정 동료(20m)에게 성광 날개 수호 결계와 즉발 보호막 부여 (쿨타임 15초)",
        "fn": anim_3_2_guardian_hand, "vfx": None,
    },
    {
        "slug": "09_key3_judgment_slam",
        "key": "3", "sub": "3 교체", "category": "선택 3번 보조",
        "skillId": "aegis.support.slam",
        "ko": "심판 강타", "en": "Judgment Slam",
        "fps": 12.0, "hitFrame": 2, "peakFrame": 2,
        "desc": "근거리 즉발 고무력화 강타. 대상 히트박스 최단점에 지면 균열 충격파 (무력화 100)",
        "fn": anim_3_3_judgment_slam,
        "vfx": {"slug": "vfx_02_shield_slam_impact", "anchor": "target_hitbox_closest", "triggerFrame": 2, "layer": "over"},
    },
    {
        "slug": "10_key4_shield_bash",
        "key": "4", "sub": "카운터", "category": "대응 / 카운터",
        "skillId": "job.aegis-paladin.slot.counter",
        "ko": "심판의 방패치기", "en": "Judgment Shield Bash",
        "fps": 12.0, "hitFrame": 1, "peakFrame": 1,
        "desc": "전방 120° 정면 카운터. 대상 히트박스 최단점에 청백·황금 카운터 충격 (무력화 40+100)",
        "fn": anim_4_shield_bash,
        "vfx": {"slug": "vfx_06_counter_impact", "anchor": "target_hitbox_closest", "triggerFrame": 1, "layer": "over"},
    },
    {
        "slug": "11_keyQ_unyielding_faith",
        "key": "Q", "sub": "개인 방어", "category": "방어 / 기동",
        "skillId": "job.aegis-paladin.slot.job1",
        "ko": "불굴의 신념", "en": "Unyielding Faith",
        "fps": 10.0, "hitFrame": 2, "peakFrame": 2,
        "desc": "성광 무소비 개인 방어. 방패를 굳건히 세우고 6초간 받는 피해 30% 감소 (특성 시 8초)",
        "fn": anim_Q_unyielding_faith, "vfx": None,
    },
    {
        "slug": "12_keySpace_shield_backstep",
        "key": "Space", "sub": "직업 이동기", "category": "방어 / 기동",
        "skillId": "job.aegis-paladin.slot.movement",
        "ko": "방패 물러서기", "en": "Shield Backstep",
        "fps": 14.0, "hitFrame": 2, "peakFrame": 2,
        "desc": "바라보는 정면 시선을 유지한 채 방패를 앞세워 뒤로 3m 급후퇴 (0.28초 / 1충전 · 6초 회복)",
        "fn": anim_Space_shield_backstep, "vfx": None,
    },
    {
        "slug": "13_keyR1_dawn_citadel",
        "key": "R", "sub": "R · 불멸의 성벽", "category": "기원 핵심 (3루트)",
        "skillId": "aegis.origin.bulwark.identity",
        "ko": "여명의 성채", "en": "Dawn Citadel",
        "fps": 10.0, "hitFrame": 2, "peakFrame": 2,
        "desc": "불멸의 성벽 기원. 아군(본인) 발밑 지면에 성채 수호 문양 즉시 설치 (최대 2개 · 보호막 10%)",
        "fn": anim_R1_dawn_citadel,
        "vfx": {"slug": "vfx_07_dawn_citadel_glyph", "anchor": "ally_feet", "triggerFrame": 2, "layer": "ground"},
    },
    {
        "slug": "14_keyR2_dawn_oath",
        "key": "R", "sub": "R · 태양의 집행관", "category": "기원 핵심 (3루트)",
        "skillId": "aegis.origin.sun.identity",
        "ko": "여명의 맹세", "en": "Dawn Oath",
        "fps": 12.0, "hitFrame": 1, "peakFrame": 1,
        "desc": "태양의 집행관 기원. 성광 무소비 검/방패 태세 전환 및 태양 광륜 점화 (협공/선택 보호)",
        "fn": anim_R2_dawn_oath, "vfx": None,
    },
    {
        "slug": "15_keyR3_mirror_guard",
        "key": "R", "sub": "R · 응보의 거울방패", "category": "기원 핵심 (3루트)",
        "skillId": "aegis.origin.mirror.identity",
        "ko": "거울 수호", "en": "Mirror Guard",
        "fps": 12.0, "hitFrame": 2, "peakFrame": 2,
        "desc": "응보의 거울방패 기원. 성광 30 · 2초 수호 / 첫 0.6초 정밀 방어 시 응보 획득 & 반사 섬광",
        "fn": anim_R3_mirror_guard, "vfx": None,
    },
    {
        "slug": "16_keyF_dawns_call",
        "key": "F", "sub": "도발 / 인계", "category": "직업 보조 / 필살기",
        "skillId": "job.aegis-paladin.slot.job2",
        "ko": "여명의 부름", "en": "Dawn's Call",
        "fps": 10.0, "hitFrame": 2, "peakFrame": 2,
        "desc": "적 지정 시 최상위 도발 / 아군 탱커 지정 시 보스 적개심 80% 인계 (20m / 쿨타임 20초)",
        "fn": anim_F_dawns_call, "vfx": None,
    },
    {
        "slug": "17_keyV_first_dawn_sanctuary",
        "key": "V", "sub": "필살기", "category": "직업 보조 / 필살기",
        "skillId": "aegis.v.morning",
        "ko": "첫 번째 아침의 성역", "en": "Sanctuary of the First Dawn",
        "fps": 11.0, "hitFrame": 3, "peakFrame": 4,
        "desc": "필살기 게이지 100 소비. 대상 히트박스 최단점에 천상 빛기둥 강림 + 주변 파티 보호막 20%·8초",
        "fn": anim_V_first_dawn_sanctuary,
        "vfx": {"slug": "vfx_08_first_dawn_pillar", "anchor": "target_hitbox_closest", "triggerFrame": 3, "layer": "over"},
    },
]


# ==============================================================================
# 6. SHEET, GIF, OVERVIEW PNG & INTERACTIVE 9-KEY COMBAT SANDBOX BUILDER
# ==============================================================================

def to_data_uri(im: Image.Image) -> str:
    bio = io.BytesIO()
    im.save(bio, format="WEBP", lossless=True, quality=80, method=4)
    return "data:image/webp;base64," + base64.b64encode(bio.getvalue()).decode("ascii")


def pack_2row_sheet(fr_frames: list[Image.Image], br_frames: list[Image.Image]) -> Image.Image:
    n = len(fr_frames)
    sh = Image.new("RGBA", (CANVAS * n, CANVAS * 2), (0, 0, 0, 0))
    for i, im in enumerate(fr_frames):
        sh.alpha_composite(im, (i * CANVAS, 0))
    for i, im in enumerate(br_frames):
        sh.alpha_composite(im, (i * CANVAS, CANVAS))
    return sh


def save_skill_gif(frames: list[Image.Image], out_path: Path, fps: float, scale: int = 3):
    """Save crisp 3x animated GIF on warm Sephiria stone-arena backdrop."""
    bg_col = (54, 62, 76, 255)
    gif_frames = []
    for im in frames:
        w, h = im.width * scale, im.height * scale
        base = Image.new("RGBA", (w, h), bg_col)
        dr = ImageDraw.Draw(base)
        # Subtle ground shadow under (FOOT_X, FOOT_Y)
        dr.ellipse([(FOOT_X - 7) * scale, (FOOT_Y - 2) * scale, (FOOT_X + 7) * scale, (FOOT_Y + 2) * scale], fill=(34, 40, 52, 255))
        up = im.resize((w, h), Image.Resampling.NEAREST)
        base.alpha_composite(up)
        gif_frames.append(base.convert("P", palette=Image.Palette.ADAPTIVE, colors=128))
    dur_ms = int(round(1000.0 / fps))
    # Slight extra pause on last recovery frame for readable loop rhythm
    durs = [dur_ms] * len(gif_frames)
    durs[-1] = int(dur_ms * 2.2)
    gif_frames[0].save(out_path, save_all=True, append_images=gif_frames[1:], duration=durs, loop=0, disposal=2)


def build_overview_sheet(built: list[dict]):
    """Build crisp master contact sheet showing all 17 skills' key motion strips (FR, 2x)."""
    f_title = load_font(22, bold=True)
    f_sub = load_font(13, bold=False)
    f_name = load_font(14, bold=True)
    f_tag = load_font(11, bold=False)

    cols = 2
    rows = (len(built) + 1) // 2
    cw, ch = 824, 198
    W = 28 + cols * cw + 14
    H = 76 + rows * (ch + 10) + 16
    img = Image.new("RGBA", (W, H), (18, 22, 32, 255))
    dr = ImageDraw.Draw(img)
    dr.text((16, 14), "ASTELLA · 세피리아 메인라인 · 01 수호기사(이지스 팔라딘) 9키 스킬 애니메이션 17종", fill=(252, 224, 134, 255), font=f_title)
    dr.text((16, 44), "네이티브 64×64px (무크롭 2× 풀프레임 검수) · 발 피벗 (32, 47) · 4대각 방향(FR/FL/BL/BR) · Quality-5 본체 + 성광의 검 & 날개 방패", fill=(168, 198, 226, 255), font=f_sub)

    for idx, item in enumerate(built):
        c, r = idx % cols, idx // cols
        x0 = 14 + c * (cw + 14)
        y0 = 74 + r * (ch + 10)
        dr.rounded_rectangle([x0, y0, x0 + cw, y0 + ch], radius=10, fill=(28, 34, 48, 255), outline=(74, 92, 124, 255))

        # Key badge
        kcol = (242, 196, 86, 255) if item["key"] in ("1", "2", "3", "V") else ((114, 206, 252, 255) if item["key"] in ("4", "Space", "R") else (184, 214, 140, 255))
        kw = 50 if len(item["key"]) > 2 else 30
        dr.rounded_rectangle([x0 + 10, y0 + 8, x0 + 10 + kw, y0 + 28], radius=5, fill=kcol)
        dr.text((x0 + 16, y0 + 10), item["key"], fill=(18, 16, 28, 255), font=f_name)
        dr.text((x0 + 18 + kw, y0 + 9), f"{item['ko']}  ({item['sub']} · {item['frameCount']}F · {int(item['fps'])}fps)", fill=(248, 244, 236, 255), font=f_name)
        dr.text((x0 + 12, y0 + 32), item["desc"][:96], fill=(176, 194, 218, 255), font=f_tag)

        # Draw 6 representative FULL 64x64 frames at exact 2x = 128x128 (zero edge cropping!)
        fr_frames = item["_frames"]["front_right"]
        n = len(fr_frames)
        if n <= 6:
            picks = list(range(n))
        elif n == 8:
            picks = [0, 1, 2, 3, 4, 6]
        else:
            picks = [0, 1, 2, 3, 4, 6]
        box_w = 128
        for pi, fi in enumerate(picks[:6]):
            bx = x0 + 12 + pi * (box_w + 6)
            by = y0 + 52
            is_peak = (fi == item["peakFrame"])
            dr.rounded_rectangle([bx, by, bx + box_w, by + 138], radius=6,
                fill=(46, 54, 70, 255) if not is_peak else (58, 60, 76, 255),
                outline=(248, 202, 88, 255) if is_peak else (74, 88, 112, 255), width=2 if is_peak else 1)
            dr.ellipse([bx + 48, by + 92, bx + 80, by + 100], fill=(32, 38, 52, 255))
            full_2x = fr_frames[fi].resize((128, 128), Image.Resampling.NEAREST)
            img.alpha_composite(full_2x, (bx, by + 2))
            lbl = f"F{fi} ★" if is_peak else f"F{fi}"
            dr.text((bx + 5, by + 122), lbl, fill=(252, 224, 130, 255) if is_peak else (178, 192, 212, 255), font=f_tag)

    out_p = OUT_ROOT / "Preview-Guardian-Skills-All17.png"
    img.convert("RGB").save(out_p)
    print("Saved master overview sheet:", out_p)


def build_4dir_audit_sheet(built: list[dict]):
    """Build 4-direction (FR/FL/BL/BR) peak-frame audit sheet across all 17 skills (full uncropped 2x!)."""
    f_hdr = load_font(20, bold=True)
    f_name = load_font(13, bold=True)
    f_sub = load_font(11, bold=False)

    cols = 2
    rows = (len(built) + 1) // 2
    cw, ch = 710, 152
    W = 28 + cols * cw + 14
    H = 62 + rows * (ch + 8) + 14
    img = Image.new("RGBA", (W, H), (18, 22, 32, 255))
    dr = ImageDraw.Draw(img)
    dr.text((16, 14), "ASTELLA · 01 수호기사 스킬 17종 대각 4방향(FR · FL · BL · BR) 피크 프레임 검수판 (무크롭 2×)", fill=(252, 224, 134, 255), font=f_hdr)

    for idx, item in enumerate(built):
        c, r = idx % cols, idx // cols
        x0 = 14 + c * (cw + 14)
        y0 = 56 + r * (ch + 8)
        dr.rounded_rectangle([x0, y0, x0 + cw, y0 + ch], radius=8, fill=(28, 34, 48, 255), outline=(74, 92, 124, 255))
        dr.text((x0 + 12, y0 + 36), f"[{item['key']}] {item['ko']}", fill=(248, 244, 236, 255), font=f_name)
        dr.text((x0 + 12, y0 + 60), item["sub"], fill=(242, 206, 114, 255), font=f_sub)
        dr.text((x0 + 12, y0 + 80), f"{item['frameCount']}F · Peak F{item['peakFrame']}", fill=(156, 182, 212, 255), font=f_sub)

        pf = item["peakFrame"]
        for di, (dk, dko, dshort) in enumerate(DIRS):
            sx = x0 + 166 + di * 134
            dr.rounded_rectangle([sx, y0 + 8, sx + 128, y0 + 144], radius=6, fill=(46, 54, 70, 255), outline=(82, 98, 126, 255))
            full_2x = item["_frames"][dk][pf].resize((128, 128), Image.Resampling.NEAREST)
            img.alpha_composite(full_2x, (sx, y0 + 14))
            dr.text((sx + 5, y0 + 10), dshort, fill=(236, 226, 196, 255), font=f_sub)

    out_p = OUT_ROOT / "Preview-Guardian-Skills-4Dir.png"
    img.convert("RGB").save(out_p)
    print("Saved 4-dir peak audit sheet:", out_p)


def build_vfx_overview_sheet(built_vfx: list[dict]):
    """Build crisp contact sheet showing all 8 Tier-2 Clean Stained-Glass 24F VFX (8 sampled cuts each, pure pixel art!)."""
    f_title = load_font(22, bold=True)
    f_sub = load_font(13, bold=False)
    f_name = load_font(14, bold=True)
    f_tag = load_font(11, bold=False)

    cw, ch = 1090, 194
    W = 28 + cw
    H = 78 + len(built_vfx) * (ch + 10) + 16
    img = Image.new("RGBA", (W, H), (18, 22, 32, 255))
    dr = ImageDraw.Draw(img)
    dr.text((16, 14), "ASTELLA · 01 수호기사 분리 VFX 8종 — 2단계 클린 스테인드글라스 (96×96 순수 도트 · 24F)", fill=(252, 224, 134, 255), font=f_title)
    dr.text((16, 44), "캐릭터 본체(64×64)와 1:1 정수 도트 스케일 · 블러 0% · Unity Collider.ClosestPoint 기준 스폰!", fill=(168, 206, 236, 255), font=f_sub)

    for idx, item in enumerate(built_vfx):
        x0 = 14
        y0 = 76 + idx * (ch + 10)
        dr.rounded_rectangle([x0, y0, x0 + cw, y0 + ch], radius=10, fill=(28, 34, 48, 255), outline=(82, 108, 146, 255))
        acol = (132, 236, 174, 255) if item["anchor"] == "ally_feet" else ((246, 200, 86, 255) if item["anchor"] == "target_hitbox_closest" else (114, 206, 252, 255))
        atxt = "아군 발밑" if item["anchor"] == "ally_feet" else ("히트박스 최단점" if item["anchor"] == "target_hitbox_closest" else "투사체→최단점")
        dr.rounded_rectangle([x0 + 12, y0 + 10, x0 + 114, y0 + 30], radius=5, fill=acol)
        dr.text((x0 + 18, y0 + 12), atxt, fill=(18, 16, 28, 255), font=f_tag)
        dr.text((x0 + 124, y0 + 10), f"{item['ko']}  ({item['skills']} · {item['frameCount']}F · {int(item['fps'])}fps · 피벗 {item['pivot']})", fill=(248, 244, 236, 255), font=f_name)
        dr.text((x0 + 12, y0 + 34), item["desc"], fill=(176, 198, 222, 255), font=f_tag)

        frames = item["_frames"]
        res = item.get("res", VFX_RES)
        picks = [0, 3, 6, 8, 10, 13, 16, 20] if item.get("impactStartFrame") else [0, 3, 6, 9, 12, 15, 18, 21]
        for ci, fi in enumerate(picks):
            im = frames[min(fi, len(frames) - 1)]
            bx = x0 + 12 + ci * 134
            by = y0 + 54
            is_pk = (fi == item.get("peakFrame")) or (ci == 1 and item.get("peakFrame", 4) <= 5 and fi == 3)
            dr.rounded_rectangle([bx, by, bx + 128, by + 132], radius=6, fill=(40, 48, 64, 255), outline=(146, 224, 255, 220) if is_pk else (74, 92, 120, 255))
            px, py = int(round(item["pivot"][0] * 128.0 / res)), int(round(item["pivot"][1] * 128.0 / res))
            dr.line([(bx + px - 6, by + py), (bx + px + 6, by + py)], fill=(242, 108, 108, 180), width=1)
            dr.line([(bx + px, by + py - 6), (bx + px, by + py + 6)], fill=(242, 108, 108, 180), width=1)
            img.alpha_composite(im.resize((128, 128), Image.Resampling.NEAREST), (bx, by + 2))
            dr.text((bx + 5, by + 116), f"F{fi}", fill=(208, 220, 238, 255), font=f_tag)

    out_p = OUT_ROOT / "Preview-Guardian-VFX-All8.png"
    img.convert("RGB").save(out_p)
    print("Saved 8 standalone Tier-2 pure-pixel VFX overview sheet:", out_p)


def build_interactive_viewer(
    built: list[dict],
    built_vfx: list[dict],
    idle_fr: list[Image.Image],
    idle_fl: list[Image.Image],
    idle_bl: list[Image.Image],
    idle_br: list[Image.Image],
):
    """Build interactive 9-Key Combat Sandbox with exact Target-Hitbox Closest-Point VFX Spawning!"""
    payload = []
    for item in built:
        payload.append({
            "slug": item["slug"], "key": item["key"], "sub": item["sub"],
            "category": item["category"], "skillId": item["skillId"],
            "ko": item["ko"], "en": item["en"], "desc": item["desc"],
            "fps": item["fps"], "frameCount": item["frameCount"],
            "hitFrame": item["hitFrame"], "peakFrame": item["peakFrame"],
            "vfx": item.get("vfx"),
            "sheet": to_data_uri(pack_2row_sheet(item["_frames"]["front_right"], item["_frames"]["back_right"])),
        })
    vfx_payload = []
    for v in built_vfx:
        vfx_payload.append({
            "slug": v["slug"], "ko": v["ko"], "en": v["en"], "skills": v["skills"],
            "fps": v["fps"], "frameCount": v["frameCount"], "res": v["res"], "pivot": v["pivot"],
            "layer": v["layer"], "anchor": v["anchor"], "persist": v["persist"],
            "seamlessLoop": v.get("seamlessLoop", False),
            "impactStartFrame": v.get("impactStartFrame", 0),
            "desc": v["desc"],
            "sheet": to_data_uri(v["_sheet"]),
        })
    idle_sheet_uri = to_data_uri(pack_2row_sheet(idle_fr, idle_br))

    skills_json = json.dumps(payload, ensure_ascii=False)
    vfx_json = json.dumps(vfx_payload, ensure_ascii=False)
    idle_json = json.dumps(idle_sheet_uri, ensure_ascii=False)
    dirs_json = json.dumps([{"key": dk, "ko": dko, "short": ds} for dk, dko, ds in DIRS], ensure_ascii=False)

    html = f"""<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=920" />
<title>ASTELLA · 01 수호기사(이지스 팔라딘) 세피리아 9키 스킬 &amp; 히트박스 최단점 VFX</title>
<style>
  * {{ box-sizing: border-box; }}
  body {{
    margin: 0; padding: 18px 20px 36px;
    background: #121621; color: #eceef5;
    font-family: "Malgun Gothic", "Apple SD Gothic Neo", sans-serif;
    width: 920px; margin-left: auto; margin-right: auto;
  }}
  h1 {{ margin: 0 0 6px; font-size: 21px; color: #fce086; }}
  .sub {{ color: #9cb2cf; font-size: 12.5px; margin-bottom: 14px; line-height: 1.5; }}
  h2 {{ margin: 20px 0 10px; font-size: 15.5px; color: #f7d574; border-bottom: 1px solid #2b354d; padding-bottom: 5px; }}
  .panel {{
    background: #1a2132; border: 1px solid #303d5a; border-radius: 12px; padding: 14px; margin-bottom: 14px;
  }}
  .sandbox-wrap {{ display: flex; gap: 14px; align-items: stretch; }}
  .stage-col {{ flex: 0 0 440px; }}
  canvas#arena {{
    display: block; border-radius: 10px; border: 1px solid #3c4c6e;
    image-rendering: pixelated; background: #262e40; cursor: crosshair;
  }}
  .stage-hint {{ font-size: 11px; color: #95adc9; margin-top: 5px; }}
  .ctrl-col {{ flex: 1; display: flex; flex-direction: column; gap: 7px; }}
  .info-box {{
    background: #131826; border: 1px solid #2c3852; border-radius: 8px; padding: 9px 11px; min-height: 86px;
  }}
  .info-title {{ font-size: 14.5px; font-weight: 700; color: #ffe48f; margin-bottom: 3px; }}
  .info-meta {{ font-size: 11px; color: #8ec5ff; margin-bottom: 3px; }}
  .info-desc {{ font-size: 11.5px; color: #c7d4e8; line-height: 1.4; }}
  .row {{ display: flex; flex-wrap: wrap; gap: 5px; align-items: center; }}
  .lbl-sm {{ font-size: 11px; color: #9db0cc; font-weight: 700; margin-right: 2px; }}
  button {{
    background: #253049; color: #e4ebf7; border: 1px solid #3f5075; border-radius: 6px;
    padding: 4px 8px; font-size: 11.5px; cursor: pointer; font-family: inherit;
  }}
  button:hover {{ background: #314060; }}
  button.active {{ background: #e8b84a; color: #161421; border-color: #ffe38e; font-weight: 700; }}
  .hotbar {{
    display: grid; grid-template-columns: repeat(9, 1fr); gap: 6px; margin-top: 10px;
  }}
  .hk {{
    background: #1d263b; border: 1px solid #41547b; border-radius: 8px; padding: 7px 4px;
    text-align: center; cursor: pointer; transition: transform .06s;
  }}
  .hk:hover {{ background: #2b3856; border-color: #f4c658; }}
  .hk.active {{ background: #3b3524; border-color: #ffe285; box-shadow: 0 0 0 1px #ffe285 inset; }}
  .hk kbd {{
    display: inline-block; background: #f2c456; color: #151220; font-weight: 800;
    font-size: 11px; padding: 1px 6px; border-radius: 4px; margin-bottom: 4px;
  }}
  .hk .hname {{ font-size: 11px; color: #eef2fa; font-weight: 700; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }}
  .hk .hsub {{ font-size: 9.5px; color: #98aecb; margin-top: 2px; }}
  .toolbar {{
    display: flex; flex-wrap: wrap; gap: 6px; align-items: center; margin-bottom: 10px;
    background: #192030; border: 1px solid #2e3b56; padding: 8px 10px; border-radius: 9px;
  }}
  .sep {{ width: 1px; height: 20px; background: #334260; margin: 0 4px; }}
  .grid {{ display: grid; grid-template-columns: repeat(2, 1fr); gap: 10px; }}
  .card {{
    background: #1a2132; border: 1px solid #2f3c58; border-radius: 10px; padding: 10px;
  }}
  .card-hd {{ display: flex; align-items: center; gap: 6px; margin-bottom: 5px; }}
  .badge {{
    background: #f2c456; color: #161321; font-weight: 800; font-size: 11px;
    padding: 2px 7px; border-radius: 4px;
  }}
  .vbadge {{
    background: #223b57; color: #8fd2ff; border: 1px solid #3c6996;
    font-size: 10px; padding: 1px 6px; border-radius: 4px;
  }}
  .cname {{ font-size: 13.5px; font-weight: 700; color: #f6f4ec; }}
  .csub {{ font-size: 11px; color: #94aac8; margin-left: auto; }}
  .cdesc {{ font-size: 11px; color: #aebfd8; margin-bottom: 8px; line-height: 1.35; }}
  .card-body {{ display: flex; gap: 10px; align-items: center; }}
  .prev-box {{
    width: 138px; height: 138px; border-radius: 8px; border: 1px solid #3c4d70;
    display: flex; align-items: center; justify-content: center; flex-shrink: 0; position: relative;
  }}
  .prev-box img {{ image-rendering: pixelated; }}
  .fbadge {{
    position: absolute; bottom: 4px; right: 6px; font-size: 10px; color: #ffe38f;
    background: rgba(16, 20, 32, 0.78); padding: 1px 5px; border-radius: 4px;
  }}
  .strip-col {{ flex: 1; display: flex; flex-direction: column; gap: 5px; }}
  .strip {{ display: flex; flex-wrap: wrap; gap: 3px; }}
  .thumb {{
    width: 48px; height: 48px; border-radius: 5px; border: 1px solid #354463;
    display: flex; align-items: center; justify-content: center; cursor: pointer; position: relative;
  }}
  .thumb.cur {{ border-color: #ffe285; box-shadow: 0 0 0 1px #ffe285 inset; }}
  .thumb img {{ width: 44px; height: 44px; image-rendering: pixelated; }}
</style>
</head>
<body>
  <h1>ASTELLA · 01 수호기사(이지스 팔라딘) 9키 스킬 &amp; 히트박스 최단점 VFX</h1>
  <div class="sub">
    메인라인 <b>Playable12-Sephiria-Tiny</b> · 적 대상 폭발/투사체는 <b>대상 히트박스 최단점(ClosestPoint)</b>에, <b>여명의 성채</b> 같은 아군 대상 장판은 <b>아군 발밑(ally_feet)</b>에 바로 스폰합니다.<br/>
    키보드 <b>1 2 3 4 Q R F V Space</b> 시전 · <b>아레나 클릭/드래그</b>로 타겟 히트박스 이동 테스트!
  </div>

  <div class="panel">
    <div class="sandbox-wrap">
      <div class="stage-col">
        <canvas id="arena" width="440" height="270" style="width:440px;height:270px;"></canvas>
        <div class="stage-hint">💡 아레나를 클릭/드래그해 대상 위치를 옮기면 <b>★ 히트박스 최단점</b>이 자동 갱신되고 VFX가 그 지점에 스폰됩니다.</div>
      </div>
      <div class="ctrl-col">
        <div class="info-box">
          <div class="info-title" id="sbTitle">대기 상태 (Idle) — 9키 버튼이나 키보드를 눌러 시전하세요</div>
          <div class="info-meta" id="sbMeta">타겟: 대형 보스 히트박스 · ★ 최단점 스폰 활성화 · [1] 연타 3단 콤보!</div>
          <div class="info-desc" id="sbDesc">대형 보스나 허수아비 위치를 옮기며 여명의 검격(1-3 십자 폭발)과 여명의 성채(R1) 등이 히트박스 최단점에 정확히 생성되는지 확인하세요.</div>
        </div>
        <div class="row">
          <span class="lbl-sm">타겟</span>
          <button class="tbtn active" data-t="boss">대형 보스 히트박스</button>
          <button class="tbtn" data-t="dummy">소형 허수아비</button>
          <button id="btnHitbox" class="active">히트박스/최단점 표시</button>
          <button id="btnClearGlyph">성채 지우기</button>
        </div>
        <div class="row">
          <span class="lbl-sm">2번 교체</span>
          <button class="v2btn active" data-s="04_key2_shield_combo">방패 연격</button>
          <button class="v2btn" data-s="05_key2_sword_wave">성검 파동</button>
          <button class="v2btn" data-s="06_key2_judgment_combo">심판 연격</button>
        </div>
        <div class="row">
          <span class="lbl-sm">3번 교체</span>
          <button class="v3btn active" data-s="07_key3_light_spear">빛창 투척</button>
          <button class="v3btn" data-s="08_key3_guardian_hand">수호자의 손길</button>
          <button class="v3btn" data-s="09_key3_judgment_slam">심판 강타</button>
        </div>
        <div class="row">
          <span class="lbl-sm">R 기원</span>
          <button class="vrbtn active" data-s="13_keyR1_dawn_citadel">성벽(성채)</button>
          <button class="vrbtn" data-s="14_keyR2_dawn_oath">태양(맹세)</button>
          <button class="vrbtn" data-s="15_keyR3_mirror_guard">거울(수호)</button>
        </div>
        <div class="row">
          <span class="lbl-sm">방향</span>
          <button class="dbtn active" data-d="front_right">FR 정면우</button>
          <button class="dbtn" data-d="front_left">FL 정면좌</button>
          <button class="dbtn" data-d="back_left">BL 후면좌</button>
          <button class="dbtn" data-d="back_right">BR 후면우</button>
        </div>
      </div>
    </div>

    <div class="hotbar" id="hotbar">
      <div class="hk" data-slot="1"><kbd>1</kbd><div class="hname" id="hk1">섬광 베기</div><div class="hsub">3단 콤보</div></div>
      <div class="hk" data-slot="2"><kbd>2</kbd><div class="hname" id="hk2">방패 연격</div><div class="hsub">2번 콤보</div></div>
      <div class="hk" data-slot="3"><kbd>3</kbd><div class="hname" id="hk3">빛창 투척</div><div class="hsub">보조 기술</div></div>
      <div class="hk" data-slot="4"><kbd>4</kbd><div class="hname">심판의 방패치기</div><div class="hsub">카운터</div></div>
      <div class="hk" data-slot="Q"><kbd>Q</kbd><div class="hname">불굴의 신념</div><div class="hsub">개인 방어</div></div>
      <div class="hk" data-slot="R"><kbd>R</kbd><div class="hname" id="hkR">여명의 성채</div><div class="hsub">기원 핵심</div></div>
      <div class="hk" data-slot="F"><kbd>F</kbd><div class="hname">여명의 부름</div><div class="hsub">도발/인계</div></div>
      <div class="hk" data-slot="V"><kbd>V</kbd><div class="hname">첫 번째 아침</div><div class="hsub">필살기</div></div>
      <div class="hk" data-slot="Space"><kbd>Space</kbd><div class="hname">방패 물러서기</div><div class="hsub">정면유지 후퇴</div></div>
    </div>
  </div>

  <h2>1. 분리형 타겟·필드 VFX 8종 — 2단계 클린 투과 스테인드글라스 (96×96 순수 도트 · 24F @ 24fps)</h2>
  <div class="grid" id="vfxGrid"></div>

  <h2>2. 캐릭터 본체 스킬 애니메이션 17종 (클릭 시 샌드박스 즉시 재생 · 프레임 클릭 시 정지)</h2>
  <div class="toolbar">
    <button id="btnPlayAll" class="active">▶ 전체 재생</button>
    <div class="sep"></div>
    <span class="lbl-sm">카드 방향</span>
    <button class="cdbtn active" data-d="front_right">FR</button>
    <button class="cdbtn" data-d="front_left">FL</button>
    <button class="cdbtn" data-d="back_left">BL</button>
    <button class="cdbtn" data-d="back_right">BR</button>
    <div class="sep"></div>
    <span class="lbl-sm">배속</span>
    <button class="spbtn" data-sp="0.5">0.5×</button>
    <button class="spbtn active" data-sp="1">1×</button>
    <button class="spbtn" data-sp="1.5">1.5×</button>
    <div class="sep"></div>
    <span class="lbl-sm">배경</span>
    <button class="bgbtn active" data-bg="#2a3346">성소</button>
    <button class="bgbtn" data-bg="#6f5235">흙길</button>
    <button class="bgbtn" data-bg="#4a6c42">잔디</button>
    <button class="bgbtn" data-bg="#141824">다크</button>
  </div>

  <div class="grid" id="skillGrid"></div>

<script>
const SKILLS = {skills_json};
const VFXS = {vfx_json};
const IDLE_SHEET = {idle_json};
const DIRS = {dirs_json};
const BY_SLUG = Object.fromEntries(SKILLS.map(s => [s.slug, s]));
const VFX_BY_SLUG = Object.fromEntries(VFXS.map(v => [v.slug, v]));

// Preload Image objects (lossless 2-row FR+BR sprite sheets + Canvas mirror flip)
const cache = {{ idle: new Image(), skills: {{}}, vfx: {{}} }};
cache.idle.src = IDLE_SHEET;
for (const s of SKILLS) {{
  const im = new Image(); im.src = s.sheet; cache.skills[s.slug] = im;
}}
for (const v of VFXS) {{
  const s1 = new Image(); s1.src = v.sheet; cache.vfx[v.slug] = s1;
}}
function drawCharFrame(tctx, sh, dirKey, fi, dx, dy, size) {{
  if (!sh || !sh.complete || !sh.naturalWidth) return;
  const row = dirKey.startsWith("back") ? 1 : 0;
  const flip = dirKey.endsWith("left");
  tctx.save();
  tctx.imageSmoothingEnabled = false;
  if (flip) {{
    tctx.translate(dx + size, dy);
    tctx.scale(-1, 1);
    tctx.drawImage(sh, fi * 64, row * 64, 64, 64, 0, 0, size, size);
  }} else {{
    tctx.drawImage(sh, fi * 64, row * 64, 64, 64, dx, dy, size, size);
  }}
  tctx.restore();
}}

// Sandbox state
const PALADIN_X = 165, PALADIN_Y = 174;
let targetMode = "boss"; // "boss" (large elliptical hitbox) or "dummy" (small)
let targetX = 310, targetY = 162;
let showHitbox = true;
let draggingTarget = false;
let sbDir = "front_right";
let sel2 = "04_key2_shield_combo";
let sel3 = "07_key3_light_spear";
let selR = "13_keyR1_dawn_citadel";
let combo1Step = 0;
let activeSkill = null;
let activeFrame = 0;
let activeTimer = 0;
let vfxFiredThisCast = false;
let idleFrame = 0;
let idleTimer = 0;
let dummyShake = 0;
let cardDir = "front_right";
let cardBg = "#2a3346";
let playAll = true;
let speed = 1.0;

// Live spawned world/target VFX instances & persistent Dawn Citadel glyphs (max 2!)
let liveVfx = [];
let persistentGlyphs = [];

const COMBO1 = ["01_key1_combo1_flash_slash", "02_key1_combo2_holy_cross", "03_key1_combo3_dawn_blade"];

function getTargetRadius() {{
  return targetMode === "boss" ? {{ rx: 58, ry: 26 }} : {{ rx: 24, ry: 11 }};
}}

function closestPointOnTargetHitbox() {{
  // Exact closest point on target's ground ellipse hitbox to Paladin's foot position (PALADIN_X, PALADIN_Y)
  const {{ rx, ry }} = getTargetRadius();
  const dx = PALADIN_X - targetX;
  const dy = PALADIN_Y - targetY;
  const norm = Math.hypot(dx / rx, dy / ry);
  if (norm <= 1.0) return {{ x: PALADIN_X, y: PALADIN_Y }};
  return {{
    x: Math.round(targetX + (dx / norm)),
    y: Math.round(targetY + (dy / norm)),
  }};
}}

function faceTarget() {{
  const dx = targetX - PALADIN_X;
  const dy = targetY - PALADIN_Y;
  sbDir = dy >= 0 ? (dx >= 0 ? "front_right" : "front_left") : (dx >= 0 ? "back_right" : "back_left");
  document.querySelectorAll(".dbtn").forEach(b => b.classList.toggle("active", b.dataset.d === sbDir));
}}

function spawnSkillVfx(skill) {{
  if (!skill.vfx) return;
  const spec = VFX_BY_SLUG[skill.vfx.slug];
  if (!spec) return;
  const cp = closestPointOnTargetHitbox();
  if (spec.anchor === "projectile_to_target") {{
    const flip = cp.x < PALADIN_X;
    liveVfx.push({{
      spec, flip,
      x: PALADIN_X + (flip ? -26 : 26), y: PALADIN_Y - 22,
      sx: PALADIN_X + (flip ? -26 : 26), sy: PALADIN_Y - 22,
      tx: cp.x, ty: cp.y - 18,
      progress: 0, travelDur: 0.16, hit: false,
      fi: 0, acc: 0,
    }});
  }} else if (spec.anchor === "ally_feet") {{
    // Ally-targeted sanctuary (e.g., R1 여명의 성채): spawn immediately under ally/Paladin's feet!
    if (spec.persist) {{
      if (persistentGlyphs.length >= 2) persistentGlyphs.shift();
      persistentGlyphs.push({{ spec, x: PALADIN_X, y: PALADIN_Y, fi: 0, acc: 0, loopMode: false }});
    }} else {{
      liveVfx.push({{ spec, flip: false, x: PALADIN_X, y: PALADIN_Y, hit: true, fi: 0, acc: 0 }});
    }}
  }} else if (spec.persist) {{
    if (persistentGlyphs.length >= 2) persistentGlyphs.shift();
    persistentGlyphs.push({{ spec, x: cp.x, y: cp.y, fi: 0, acc: 0, loopMode: false }});
  }} else {{
    const flip = cp.x < PALADIN_X;
    liveVfx.push({{
      spec, flip, x: cp.x, y: cp.y, hit: true, fi: 0, acc: 0,
    }});
    dummyShake = 0.24;
  }}
}}

function triggerSkill(slug) {{
  const s = BY_SLUG[slug];
  if (!s) return;
  activeSkill = s;
  activeFrame = 0;
  activeTimer = 0;
  vfxFiredThisCast = false;
  const vspec = s.vfx ? VFX_BY_SLUG[s.vfx.slug] : null;
  const vtxt = !vspec ? " · 본체 자체 연출" : (vspec.anchor === "ally_feet" ? ` · 🛡 분리 VFX(${{vspec.ko}}) → 아군 발밑 즉시 설치` : ` · 🎯 분리 VFX(${{vspec.ko}}) → 히트박스 최단점`);
  document.getElementById("sbTitle").textContent = `[${{s.key}}] ${{s.ko}} (${{s.en}})`;
  document.getElementById("sbMeta").textContent = `${{s.sub}} · ${{s.frameCount}}F · ${{s.fps}}fps${{vtxt}}`;
  document.getElementById("sbDesc").textContent = s.desc;
}}

function pressSlot(slot) {{
  document.querySelectorAll(".hk").forEach(el => el.classList.toggle("active", el.dataset.slot === slot));
  if (slot === "1") {{
    const slug = COMBO1[combo1Step];
    combo1Step = (combo1Step + 1) % 3;
    document.getElementById("hk1").textContent = BY_SLUG[COMBO1[combo1Step]].ko;
    triggerSkill(slug);
  }} else if (slot === "2") triggerSkill(sel2);
  else if (slot === "3") triggerSkill(sel3);
  else if (slot === "4") triggerSkill("10_key4_shield_bash");
  else if (slot === "Q") triggerSkill("11_keyQ_unyielding_faith");
  else if (slot === "R") triggerSkill(selR);
  else if (slot === "F") triggerSkill("16_keyF_dawns_call");
  else if (slot === "V") triggerSkill("17_keyV_first_dawn_sanctuary");
  else if (slot === "Space") triggerSkill("12_keySpace_shield_backstep");
}}

// Build 8 Tier-2 pure-pixel 24F VFX cards (sheet-sliced crisp pixelated canvas player + 8 keyframe thumbs!)
const vfxGrid = document.getElementById("vfxGrid");
const vfxCardStates = [];
for (const v of VFXS) {{
  const card = document.createElement("div");
  card.className = "card";
  const atxt = v.anchor === "ally_feet" ? "🛡 아군 발밑" : (v.anchor === "target_hitbox_closest" ? "🎯 히트박스 최단점" : "🏹 투사체→최단점");
  card.innerHTML = `
    <div class="card-hd">
      <span class="vbadge">${{atxt}}</span>
      <span class="cname">${{v.ko}}</span>
      <span class="csub">${{v.skills}} · ${{v.frameCount}}F · ${{v.fps}}fps</span>
    </div>
    <div class="cdesc">${{v.desc}}</div>
    <div class="card-body">
      <div class="prev-box" style="background:${{cardBg}}"><canvas width="128" height="128" style="width:128px;height:128px;image-rendering:pixelated;"></canvas><span class="fbadge">F0</span></div>
      <div class="strip-col"><div class="strip"></div></div>
    </div>`;
  const mainCv = card.querySelector(".prev-box canvas");
  const mainCtx = mainCv.getContext("2d");
  const fbadge = card.querySelector(".fbadge");
  const prevBox = card.querySelector(".prev-box");
  const strip = card.querySelector(".strip");
  const picks = v.impactStartFrame ? [0, 3, 6, 8, 10, 13, 16, 20] : [0, 3, 6, 9, 12, 15, 18, 21];
  const st = {{ v, fi: 0, acc: 0, mainCtx, fbadge, prevBox, picks, thumbs: [] }};
  for (const pfi of picks) {{
    const th = document.createElement("div");
    th.className = "thumb";
    th.style.background = cardBg;
    const tcv = document.createElement("canvas"); tcv.width = 44; tcv.height = 44; tcv.style.width = "44px"; tcv.style.height = "44px"; tcv.style.imageRendering = "pixelated";
    th.appendChild(tcv);
    th.onclick = () => {{ playAll = false; document.getElementById("btnPlayAll").classList.remove("active"); document.getElementById("btnPlayAll").textContent = "⏸ 일시정지"; st.fi = pfi; renderVfxCard(st); }};
    strip.appendChild(th);
    st.thumbs.push({{ el: th, cv: tcv, ctx: tcv.getContext("2d"), fi: pfi }});
  }}
  vfxGrid.appendChild(card);
  vfxCardStates.push(st);
  const shImg = cache.vfx[v.slug];
  const drawThumbs = () => {{
    if (!shImg.complete || !shImg.naturalWidth) return;
    for (const t of st.thumbs) {{
      t.ctx.clearRect(0, 0, 44, 44);
      t.ctx.imageSmoothingEnabled = false;
      t.ctx.drawImage(shImg, t.fi * v.res, 0, v.res, v.res, 0, 0, 44, 44);
    }}
    renderVfxCard(st);
  }};
  shImg.addEventListener("load", drawThumbs);
  drawThumbs();
}}
function renderVfxCard(st) {{
  const shImg = cache.vfx[st.v.slug];
  st.mainCtx.clearRect(0, 0, 128, 128);
  if (shImg && shImg.complete && shImg.naturalWidth) {{
    st.mainCtx.imageSmoothingEnabled = false;
    st.mainCtx.drawImage(shImg, st.fi * st.v.res, 0, st.v.res, st.v.res, 0, 0, 128, 128);
  }}
  st.fbadge.textContent = `F${{st.fi}} / ${{st.v.frameCount}}`;
  st.thumbs.forEach(t => t.el.classList.toggle("cur", Math.abs(t.fi - st.fi) <= 1));
}}

// Build 17 skill cards
const grid = document.getElementById("skillGrid");
const cardStates = [];
for (const s of SKILLS) {{
  const card = document.createElement("div");
  card.className = "card";
  const vtag = !s.vfx ? "" : (s.vfx.anchor === "ally_feet" ? `<span class="vbadge" style="background:#1e4a3d;color:#84ecae;border-color:#3a8a6a;">🛡 아군 발밑 VFX</span>` : `<span class="vbadge">🎯 최단점 VFX</span>`);
  card.innerHTML = `
    <div class="card-hd">
      <span class="badge">${{s.key}}</span>
      <span class="cname">${{s.ko}}</span>
      ${{vtag}}
      <span class="csub">${{s.sub}} · ${{s.frameCount}}F</span>
    </div>
    <div class="cdesc">${{s.desc}}</div>
    <div class="card-body">
      <div class="prev-box" style="background:${{cardBg}}"><canvas width="128" height="128" style="width:128px;height:128px;image-rendering:pixelated;"></canvas><span class="fbadge">F0</span></div>
      <div class="strip-col">
        <div class="strip"></div>
        <div class="row"><button class="trybtn">▶ 샌드박스에서 시전</button></div>
      </div>
    </div>`;
  const mainCtx = card.querySelector(".prev-box canvas").getContext("2d");
  const fbadge = card.querySelector(".fbadge");
  const prevBox = card.querySelector(".prev-box");
  const strip = card.querySelector(".strip");
  const st = {{ s, fi: 0, acc: 0, mainCtx, fbadge, prevBox, thumbs: [] }};
  for (let i = 0; i < s.frameCount; i++) {{
    const th = document.createElement("div");
    th.className = "thumb";
    th.style.background = cardBg;
    const tcv = document.createElement("canvas");
    tcv.width = 44; tcv.height = 44; tcv.style.cssText = "width:44px;height:44px;image-rendering:pixelated;";
    th.appendChild(tcv);
    th.onclick = () => {{ playAll = false; document.getElementById("btnPlayAll").classList.remove("active"); document.getElementById("btnPlayAll").textContent = "⏸ 일시정지"; st.fi = i; renderCard(st); }};
    strip.appendChild(th);
    st.thumbs.push({{ el: th, ctx: tcv.getContext("2d"), fi: i }});
  }}
  card.querySelector(".trybtn").onclick = () => {{ triggerSkill(s.slug); window.scrollTo({{ top: 0, behavior: "smooth" }}); }};
  grid.appendChild(card);
  cardStates.push(st);
  const shImg = cache.skills[s.slug];
  const onLoad = () => {{ renderCardThumbs(st); renderCard(st); }};
  shImg.addEventListener("load", onLoad);
  onLoad();
}}

function renderCardThumbs(st) {{
  const sh = cache.skills[st.s.slug];
  for (const t of st.thumbs) {{
    t.ctx.clearRect(0, 0, 44, 44);
    drawCharFrame(t.ctx, sh, cardDir, t.fi, 0, 0, 44);
  }}
}}

function renderCard(st) {{
  st.mainCtx.clearRect(0, 0, 128, 128);
  drawCharFrame(st.mainCtx, cache.skills[st.s.slug], cardDir, st.fi, 0, 0, 128);
  st.fbadge.textContent = `F${{st.fi}}${{st.fi === st.s.peakFrame ? " ★" : ""}}`;
  st.thumbs.forEach((t, idx) => {{
    t.el.classList.toggle("cur", idx === st.fi);
  }});
}}

// Arena rendering (3x scale = 192px sprite)
const cv = document.getElementById("arena");
const ctx = cv.getContext("2d");
ctx.imageSmoothingEnabled = false;

function drawVfxSprite(vfxObj, dispSize = 288) {{
  const sh = cache.vfx[vfxObj.spec.slug];
  if (!sh || !sh.complete || !sh.naturalWidth) return;
  const fIdx = Math.max(0, Math.min(vfxObj.fi, vfxObj.spec.frameCount - 1));
  const res = vfxObj.spec.res;
  const sc = dispSize / res;
  const pvX = vfxObj.spec.pivot[0];
  const pvY = vfxObj.spec.pivot[1];
  ctx.save();
  ctx.imageSmoothingEnabled = false;
  if (vfxObj.flip) {{
    ctx.translate(Math.round(vfxObj.x), Math.round(vfxObj.y));
    ctx.scale(-1, 1);
    ctx.drawImage(sh, fIdx * res, 0, res, res, Math.round(-pvX * sc), Math.round(-pvY * sc), dispSize, dispSize);
  }} else {{
    ctx.drawImage(sh, fIdx * res, 0, res, res, Math.round(vfxObj.x - pvX * sc), Math.round(vfxObj.y - pvY * sc), dispSize, dispSize);
  }}
  ctx.restore();
}}

function drawArena() {{
  ctx.fillStyle = "#202738"; ctx.fillRect(0, 0, 440, 270);
  ctx.fillStyle = "#2b354b"; ctx.fillRect(14, 16, 412, 238);
  ctx.strokeStyle = "#394664"; ctx.lineWidth = 2;
  for (let x = 64; x < 420; x += 50) {{ ctx.beginPath(); ctx.moveTo(x, 16); ctx.lineTo(x, 254); ctx.stroke(); }}
  for (let y = 56; y < 250; y += 44) {{ ctx.beginPath(); ctx.moveTo(14, y); ctx.lineTo(426, y); ctx.stroke(); }}
  ctx.strokeStyle = "rgba(242,196,86,0.22)"; ctx.lineWidth = 2;
  ctx.beginPath(); ctx.ellipse(220, 165, 130, 50, 0, 0, Math.PI * 2); ctx.stroke();

  const {{ rx, ry }} = getTargetRadius();
  const cp = closestPointOnTargetHitbox();
  const shakeX = dummyShake > 0 ? ((Math.floor(dummyShake * 45) % 2 === 0) ? 4 : -4) : 0;

  // 1. Target ground hitbox ellipse & closest-point tether
  if (showHitbox) {{
    ctx.save();
    ctx.fillStyle = "rgba(232, 82, 104, 0.16)";
    ctx.strokeStyle = "rgba(255, 118, 134, 0.85)";
    ctx.lineWidth = 2;
    ctx.setLineDash([5, 4]);
    ctx.beginPath(); ctx.ellipse(targetX, targetY, rx, ry, 0, 0, Math.PI * 2); ctx.fill(); ctx.stroke();
    // Line from Paladin feet to closest hitbox point
    ctx.strokeStyle = "rgba(255, 224, 118, 0.55)";
    ctx.lineWidth = 1.5;
    ctx.beginPath(); ctx.moveTo(PALADIN_X, PALADIN_Y); ctx.lineTo(cp.x, cp.y); ctx.stroke();
    ctx.restore();
  }}

  // 2. Persistent ground-layer VFX (R1 여명의 성채 2단계 24F 무이음 순수 도트 · 1:1 3x = 288px!)
  for (const g of persistentGlyphs) drawVfxSprite(g, 288);
  for (const v of liveVfx) if (v.spec.layer === "ground") drawVfxSprite(v, 288);

  // 3. Y-sorted entities (Paladin vs Target Boss/Dummy)
  const drawTarget = () => {{
    ctx.fillStyle = "rgba(12,16,26,0.52)";
    ctx.beginPath(); ctx.ellipse(targetX + shakeX, targetY, rx * 0.82, ry * 0.72, 0, 0, Math.PI * 2); ctx.fill();
    if (targetMode === "boss") {{
      // Large stylized raid boss sentinel silhouette
      ctx.fillStyle = dummyShake > 0 ? "#ffe79b" : "#4a3350";
      ctx.fillRect(targetX - 34 + shakeX, targetY - 68, 68, 66);
      ctx.strokeStyle = "#140f1e"; ctx.lineWidth = 3;
      ctx.strokeRect(targetX - 34 + shakeX, targetY - 68, 68, 66);
      ctx.fillStyle = dummyShake > 0 ? "#ffffff" : "#e36b84";
      ctx.fillRect(targetX - 18 + shakeX, targetY - 46, 12, 10);
      ctx.fillRect(targetX + 6 + shakeX, targetY - 46, 12, 10);
      ctx.fillStyle = "#f2c456";
      ctx.fillRect(targetX - 12 + shakeX, targetY - 76, 24, 8);
      ctx.fillStyle = "#f0c8cf"; ctx.font = "bold 11px Malgun Gothic"; ctx.textAlign = "center";
      ctx.fillText("보스 히트박스 (드래그 이동)", targetX + shakeX, targetY - 82);
    }} else {{
      ctx.fillStyle = dummyShake > 0 ? "#ffe79b" : "#6c485c";
      ctx.fillRect(targetX - 12 + shakeX, targetY - 38, 24, 36);
      ctx.strokeStyle = "#161120"; ctx.lineWidth = 2;
      ctx.strokeRect(targetX - 12 + shakeX, targetY - 38, 24, 36);
      ctx.fillStyle = dummyShake > 0 ? "#ffffff" : "#d96c7c";
      ctx.fillRect(targetX - 5 + shakeX, targetY - 26, 10, 10);
      ctx.fillStyle = "#b4c3db"; ctx.font = "10.5px Malgun Gothic"; ctx.textAlign = "center";
      ctx.fillText("허수아비", targetX + shakeX, targetY - 44);
    }}
  }};

  const drawPaladin = () => {{
    ctx.fillStyle = "rgba(10,14,24,0.52)";
    ctx.beginPath(); ctx.ellipse(PALADIN_X, PALADIN_Y, 21, 7, 0, 0, Math.PI * 2); ctx.fill();
    const sh = activeSkill ? cache.skills[activeSkill.slug] : cache.idle;
    drawCharFrame(ctx, sh, sbDir, activeSkill ? activeFrame : idleFrame, PALADIN_X - 96, PALADIN_Y - 141, 192);
  }};

  if (targetY < PALADIN_Y) {{ drawTarget(); drawPaladin(); }}
  else {{ drawPaladin(); drawTarget(); }}

  // 4. Over-layer Target/World VFX (2단계 클린 스테인드글라스 96x96 @ 3x = 288px 1:1 정수 도트!)
  for (const v of liveVfx) if (v.spec.layer !== "ground") drawVfxSprite(v, 288);

  // 5. Closest-point marker ★ right on hitbox edge!
  if (showHitbox) {{
    ctx.fillStyle = "#ffe46b";
    ctx.strokeStyle = "#181222";
    ctx.lineWidth = 2;
    ctx.beginPath(); ctx.arc(cp.x, cp.y, 4.5, 0, Math.PI * 2); ctx.fill(); ctx.stroke();
    ctx.fillStyle = "#ffe88a"; ctx.font = "bold 10px Malgun Gothic"; ctx.textAlign = "center";
    ctx.fillText("★ 최단점", cp.x, cp.y + 15);
  }}
}}

let lastTs = performance.now();
function tick(ts) {{
  const dt = Math.min(0.08, (ts - lastTs) / 1000.0);
  lastTs = ts;
  if (dummyShake > 0) dummyShake = Math.max(0, dummyShake - dt);

  if (activeSkill) {{
    if (!vfxFiredThisCast && activeSkill.vfx && activeFrame >= activeSkill.vfx.triggerFrame) {{
      vfxFiredThisCast = true;
      spawnSkillVfx(activeSkill);
    }}
    activeTimer += dt * speed;
    const step = 1.0 / activeSkill.fps;
    if (activeTimer >= step) {{
      activeTimer -= step;
      activeFrame += 1;
      if (activeFrame === activeSkill.hitFrame && !activeSkill.vfx && !["Q", "Space", "R", "F"].includes(activeSkill.key)) {{
        dummyShake = 0.22;
      }}
      if (activeFrame >= activeSkill.frameCount) {{
        activeSkill = null;
        activeFrame = 0;
      }}
    }}
  }} else {{
    idleTimer += dt;
    if (idleTimer >= 1.0 / 6.0) {{
      idleTimer -= 1.0 / 6.0;
      idleFrame = (idleFrame + 1) % 4;
    }}
  }}

  // Advance live world/target VFX (24fps continuous + projectile flight/impact split!)
  for (let i = liveVfx.length - 1; i >= 0; i--) {{
    const v = liveVfx[i];
    if (!v.hit) {{
      v.progress += (dt * speed) / v.travelDur;
      const impStart = v.spec.impactStartFrame || 8;
      if (v.progress >= 1.0) {{
        v.progress = 1.0; v.hit = true; v.x = v.tx; v.y = v.ty; v.fi = impStart; v.acc = 0;
        dummyShake = 0.24;
      }} else {{
        v.x = v.sx + (v.tx - v.sx) * v.progress;
        v.y = v.sy + (v.ty - v.sy) * v.progress;
        v.fi = Math.min(impStart - 1, Math.floor(v.progress * impStart));
      }}
    }} else {{
      v.acc += dt * speed;
      const stepV = 1.0 / v.spec.fps;
      while (v.acc >= stepV) {{
        v.acc -= stepV;
        v.fi += 1;
        if (v.fi >= v.spec.frameCount) {{ liveVfx.splice(i, 1); break; }}
      }}
    }}
  }}

  // Advance persistent Dawn Citadel glyphs (mathematically seamless 24F @ 24fps infinite loop!)
  for (const g of persistentGlyphs) {{
    g.acc += dt * speed;
    const stepG = 1.0 / g.spec.fps;
    while (g.acc >= stepG) {{
      g.acc -= stepG;
      g.fi = (g.fi + 1) % g.spec.frameCount;
    }}
  }}

  drawArena();

  if (playAll) {{
    for (const st of vfxCardStates) {{
      st.acc += dt * speed;
      const step = 1.0 / st.v.fps;
      if (st.acc >= (st.fi === st.v.frameCount - 1 ? step * 2.2 : step)) {{
        st.acc = 0;
        st.fi = (st.fi + 1) % st.v.frameCount;
        renderVfxCard(st);
      }}
    }}
    for (const st of cardStates) {{
      st.acc += dt * speed;
      const step = 1.0 / st.s.fps;
      const hold = (st.fi === st.s.frameCount - 1) ? step * 2.4 : step;
      if (st.acc >= hold) {{
        st.acc -= hold;
        st.fi = (st.fi + 1) % st.s.frameCount;
        renderCard(st);
      }}
    }}
  }}
  requestAnimationFrame(tick);
}}
requestAnimationFrame(tick);

// Arena click/drag to reposition target hitbox
function setTargetFromEvent(e) {{
  const r = cv.getBoundingClientRect();
  targetX = Math.max(46, Math.min(394, Math.round((e.clientX - r.left) * (cv.width / r.width))));
  targetY = Math.max(76, Math.min(234, Math.round((e.clientY - r.top) * (cv.height / r.height))));
  faceTarget();
}}
cv.addEventListener("mousedown", e => {{ draggingTarget = true; setTargetFromEvent(e); }});
window.addEventListener("mousemove", e => {{ if (draggingTarget) setTargetFromEvent(e); }});
window.addEventListener("mouseup", () => {{ draggingTarget = false; }});

// UI bindings
document.querySelectorAll(".hk").forEach(el => el.onclick = () => pressSlot(el.dataset.slot));
document.querySelectorAll(".tbtn").forEach(btn => btn.onclick = () => {{
  targetMode = btn.dataset.t;
  document.querySelectorAll(".tbtn").forEach(b => b.classList.toggle("active", b === btn));
}});
document.getElementById("btnHitbox").onclick = function() {{
  showHitbox = !showHitbox;
  this.classList.toggle("active", showHitbox);
}};
document.getElementById("btnClearGlyph").onclick = () => {{ persistentGlyphs = []; }};
document.querySelectorAll(".dbtn").forEach(btn => btn.onclick = () => {{
  sbDir = btn.dataset.d;
  document.querySelectorAll(".dbtn").forEach(b => b.classList.toggle("active", b === btn));
}});
document.querySelectorAll(".v2btn").forEach(btn => btn.onclick = () => {{
  sel2 = btn.dataset.s;
  document.getElementById("hk2").textContent = BY_SLUG[sel2].ko;
  document.querySelectorAll(".v2btn").forEach(b => b.classList.toggle("active", b === btn));
  pressSlot("2");
}});
document.querySelectorAll(".v3btn").forEach(btn => btn.onclick = () => {{
  sel3 = btn.dataset.s;
  document.getElementById("hk3").textContent = BY_SLUG[sel3].ko;
  document.querySelectorAll(".v3btn").forEach(b => b.classList.toggle("active", b === btn));
  pressSlot("3");
}});
document.querySelectorAll(".vrbtn").forEach(btn => btn.onclick = () => {{
  selR = btn.dataset.s;
  document.getElementById("hkR").textContent = BY_SLUG[selR].ko;
  document.querySelectorAll(".vrbtn").forEach(b => b.classList.toggle("active", b === btn));
  pressSlot("R");
}});
document.getElementById("btnPlayAll").onclick = function() {{
  playAll = !playAll;
  this.classList.toggle("active", playAll);
  this.textContent = playAll ? "▶ 전체 재생" : "⏸ 일시정지";
}};
document.querySelectorAll(".cdbtn").forEach(btn => btn.onclick = () => {{
  cardDir = btn.dataset.d;
  document.querySelectorAll(".cdbtn").forEach(b => b.classList.toggle("active", b === btn));
  cardStates.forEach(st => {{ renderCardThumbs(st); renderCard(st); }});
}});
document.querySelectorAll(".spbtn").forEach(btn => btn.onclick = () => {{
  speed = parseFloat(btn.dataset.sp);
  document.querySelectorAll(".spbtn").forEach(b => b.classList.toggle("active", b === btn));
}});
document.querySelectorAll(".bgbtn").forEach(btn => btn.onclick = () => {{
  cardBg = btn.dataset.bg;
  document.querySelectorAll(".bgbtn").forEach(b => b.classList.toggle("active", b === btn));
  cardStates.forEach(st => {{
    st.prevBox.style.background = cardBg;
    st.thumbs.forEach(t => t.el.style.background = cardBg);
  }});
  vfxCardStates.forEach(st => {{
    st.prevBox.style.background = cardBg;
    st.thumbs.forEach(t => t.el.style.background = cardBg);
  }});
}});

window.addEventListener("keydown", e => {{
  const k = e.key.toLowerCase();
  if (["1","2","3","4"].includes(k)) pressSlot(k);
  else if (k === "q") pressSlot("Q");
  else if (k === "r") pressSlot("R");
  else if (k === "f") pressSlot("F");
  else if (k === "v") pressSlot("V");
  else if (e.code === "Space") {{ e.preventDefault(); pressSlot("Space"); }}
  else if (k === "d" || e.key === "ArrowRight") {{ sbDir = sbDir.startsWith("back") ? "back_right" : "front_right"; }}
  else if (k === "a" || e.key === "ArrowLeft")  {{ sbDir = sbDir.startsWith("back") ? "back_left" : "front_left"; }}
  else if (k === "w" || e.key === "ArrowUp")    {{ sbDir = sbDir.endsWith("right") ? "back_right" : "back_left"; }}
  else if (k === "s" || e.key === "ArrowDown")  {{ sbDir = sbDir.endsWith("right") ? "front_right" : "front_left"; }}
  document.querySelectorAll(".dbtn").forEach(b => b.classList.toggle("active", b.dataset.d === sbDir));
}});
</script>
</body>
</html>
"""
    for fn in ("index.html", "guardian-skills.html"):
        p = OUT_ROOT / fn
        p.write_text(html, encoding="utf-8")
    print("Saved interactive 9-key Guardian Skills HTML viewer:", OUT_ROOT / "index.html")


def build_equipped_idle_64(assets: dict) -> dict[str, list[Image.Image]]:
    """Build 4F equipped Idle frames inside 64x64 matching exact pivot (32, 47) for seamless Sandbox transitions."""
    idle_bob = [0, -1, 0, 1]
    res = {}
    for is_back, dk_r, dk_l in [(False, "front_right", "front_left"), (True, "back_right", "back_left")]:
        fr_list = []
        for fi in range(4):
            body_raw = Image.open(CHAR_ROOT / "Idle-4F" / "Frames-24px" / f"01_guardian_tiny_{dk_r}_f{fi:02d}.png").convert("RGBA")
            canvas = Image.new("RGBA", (CANVAS, CANVAS), (0, 0, 0, 0))
            sw = assets["sword_idle"]
            sh = assets["shield_back"] if is_back else assets["shield_front"]
            dy = idle_bob[fi]
            if is_back:
                blit_centered(canvas, sh, CX - 7, CY - 3 + dy)
                blit_centered(canvas, sw, CX + 9, CY - 3 + dy)
                canvas.alpha_composite(body_raw, (BX, BY))
            else:
                blit_centered(canvas, sw, CX + 9, CY - 3 + dy)
                canvas.alpha_composite(body_raw, (BX, BY))
                blit_centered(canvas, sh, CX - 6, CY + 1 + dy)
            fr_list.append(canvas)
        res[dk_r] = fr_list
        res[dk_l] = [im.transpose(Image.Transpose.FLIP_LEFT_RIGHT) for im in fr_list]
    return res


def main():
    if OUT_ROOT.exists():
        shutil.rmtree(OUT_ROOT)
    OUT_ROOT.mkdir(parents=True, exist_ok=True)

    assets = load_base_assets()
    idle_64 = build_equipped_idle_64(assets)

    built = []
    manifest = {
        "character": "01_guardian",
        "ko": "수호기사 (이지스 팔라딘)",
        "mainline": "Playable12-Sephiria-Tiny",
        "frameSize": [CANVAS, CANVAS],
        "footPivotPx": [FOOT_X, FOOT_Y],
        "unityPivot": [round(FOOT_X / CANVAS, 6), round((CANVAS - FOOT_Y) / CANVAS, 6)],
        "directionsOrder": [dk for dk, _, _ in DIRS],
        "skills": [],
    }

    for spec in SKILLS:
        slug = spec["slug"]
        sdir = OUT_ROOT / slug
        fdir = sdir / "Frames-64px"
        fdir.mkdir(parents=True, exist_ok=True)

        fr_frames = spec["fn"](assets, is_back=False)
        br_frames = spec["fn"](assets, is_back=True)
        fl_frames = [im.transpose(Image.Transpose.FLIP_LEFT_RIGHT) for im in fr_frames]
        bl_frames = [im.transpose(Image.Transpose.FLIP_LEFT_RIGHT) for im in br_frames]
        dir_frames = {
            "front_right": fr_frames,
            "front_left": fl_frames,
            "back_left": bl_frames,
            "back_right": br_frames,
        }
        n_frames = len(fr_frames)

        # Save individual 64x64 RGBA frames + 4-row Unity Sprite Sheet (Row 0=FR, 1=FL, 2=BL, 3=BR)
        sheet = Image.new("RGBA", (CANVAS * n_frames, CANVAS * 4), (0, 0, 0, 0))
        for ri, (dk, _, _) in enumerate(DIRS):
            for fi, im in enumerate(dir_frames[dk]):
                im.save(fdir / f"{slug}_{dk}_f{fi:02d}.png", format="PNG")
                sheet.alpha_composite(im, (fi * CANVAS, ri * CANVAS))
        sheet_path = sdir / f"{slug}_4Dir_Sheet.png"
        sheet.save(sheet_path, format="PNG")

        # Save crisp 3x animated GIF (FR preview)
        gif_path = sdir / f"{slug}_FR_3x.gif"
        save_skill_gif(fr_frames, gif_path, fps=spec["fps"], scale=3)

        entry = {
            "slug": slug,
            "key": spec["key"],
            "sub": spec["sub"],
            "category": spec["category"],
            "skillId": spec["skillId"],
            "ko": spec["ko"],
            "en": spec["en"],
            "desc": spec["desc"],
            "frameCount": n_frames,
            "fps": spec["fps"],
            "hitFrame": spec["hitFrame"],
            "peakFrame": spec["peakFrame"],
            "vfx": spec.get("vfx"),
            "sheet4Dir": f"{slug}/{slug}_4Dir_Sheet.png",
            "previewGif3x": f"{slug}/{slug}_FR_3x.gif",
        }
        manifest["skills"].append(entry)
        built.append({**entry, "_frames": dir_frames})
        print(f"  [{spec['key']:5s}] {spec['ko']} ({slug}) -> {n_frames}F x 4dir ({sheet.width}x{sheet.height})")

    # Build 8 standalone Tier-2 Clean Stained-Glass (96x96 pure pixel art · 24F @ 24fps) Target-Hitbox VFX!
    vfx_root = OUT_ROOT / "VFX"
    vfx_root.mkdir(parents=True, exist_ok=True)
    built_vfx = []
    vfx_manifest = {
        "character": "01_guardian",
        "style": "tier2_clean_stained_glass",
        "pixelArt": True,
        "frameSize": [VFX_RES, VFX_RES],
        "spawnRule": "enemy: target_hitbox_closest -> targetCollider.ClosestPoint(paladin.position) | ally: ally_feet -> allyTransform.position",
        "vfx": [],
    }
    for vspec in TIER2_GLASS_VFX_SPECS:
        vslug = vspec["slug"]
        vdir = vfx_root / vslug
        vfdir = vdir / f"Frames-{VFX_RES}px"
        vfdir.mkdir(parents=True, exist_ok=True)
        vframes = vspec["fn"]()
        vn = len(vframes)
        vsheet = Image.new("RGBA", (VFX_RES * vn, VFX_RES), (0, 0, 0, 0))
        for fi, vim in enumerate(vframes):
            vim.save(vfdir / f"{vslug}_f{fi:02d}.png", format="PNG")
            vsheet.alpha_composite(vim, (fi * VFX_RES, 0))
        vsheet.save(vdir / f"{vslug}_Sheet.png", format="PNG")
        ventry = {
            "slug": vslug, "ko": vspec["ko"], "en": vspec["en"], "skills": vspec["skills"],
            "desc": vspec["desc"], "frameCount": vn, "fps": vspec["fps"],
            "res": VFX_RES,
            "pivotPx": vspec["pivot"],
            "peakFrame": vspec["peakFrame"],
            "unityPivot": [round(vspec["pivot"][0] / VFX_RES, 6), round((VFX_RES - vspec["pivot"][1]) / VFX_RES, 6)],
            "layer": vspec["layer"], "anchor": vspec["anchor"], "persist": vspec["persist"],
            "seamlessLoop": vspec.get("seamlessLoop", False),
            "impactStartFrame": vspec.get("impactStartFrame", 0),
            "sheet": f"VFX/{vslug}/{vslug}_Sheet.png",
        }
        vfx_manifest["vfx"].append(ventry)
        built_vfx.append({**ventry, "pivot": vspec["pivot"], "_frames": vframes, "_sheet": vsheet})
        print(f"  [VFX-T2] {vspec['ko']} ({vslug}) -> {vn}F ({vsheet.width}x{vsheet.height}, 24fps, anchor={vspec['anchor']})")

    manifest["vfxManifest"] = "VFX/vfx_manifest.json"
    (vfx_root / "vfx_manifest.json").write_text(json.dumps(vfx_manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    (OUT_ROOT / "skills_manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    build_overview_sheet(built)
    build_4dir_audit_sheet(built)
    build_vfx_overview_sheet(built_vfx)
    build_interactive_viewer(built, built_vfx, idle_64["front_right"], idle_64["front_left"], idle_64["back_left"], idle_64["back_right"])
    print(f"ALL {len(SKILLS)} GUARDIAN SKILLS + {len(VFX_SPECS)} TARGET-HITBOX VFX BUILT SUCCESSFULLY!")


if __name__ == "__main__":
    main()
