"""
Build all 17 Lance Knight (02_lance_knight · 랜스 창기사 · 드래곤 브레이커) Skill Animations
+ 9 Separated Target-Hitbox-Closest VFX Sheets in the approved Playable12-Sephiria-Tiny mainline style!

Covers the complete 9-Key Dragon Breaker kit from NineKeyTankData.cs & TANK_REDESIGN.md:
  [1] 용아 창술 3단 콤보: 1-1 용아 찌르기, 1-2 화염 할퀴기, 1-3 용맥 장전
  [2] 선택형 2번 콤보: 산탄 연격(기본), 관통 연격(교체), 파쇄 연격(교체)
  [3] 보조 기술: 긴급 장전(기본), 용격포 사출(교체), 비늘 방출(교체)
  [4] 카운터: 용의 역린 (근거리 전방 용염 카운터)
  [Q] 개인 방어: 화룡의 비늘 갑주 (자기 피해 감소 30% · 6초)
  [Space] 이동기: 화염 추진 (입력 방향 지상 화염 제트 이동)
  [R] 기원 핵심 3루트: 연쇄 포격(포격의 화신), 황혼의 연무(홍련의 연속검), 노심 배출(불 꺼지지 않는 가마)
  [F] 직업 보조: 황혼의 도전 (도발/적개심 인계)
  [V] 필살기: 황혼의 종말 (강력한 용염 포격 + 무력화)

Architecture:
- 64x64 native pixel-art skill canvas (foot pivot at (32, 47) -> Unity pivot (0.5, 0.265625))
- Reuses exact Quality-5 02_lance_knight unarmed body frames + exact approved Proposal-1 winged kite shield
- Hand-crafted crisp 1px #100c18 outlined conical lance poses (zero blurry nearest rotation!)
- Every slash smear, thrust cone & gunlance muzzle blast is anchored PIXEL-EXACT to the lance tip (LANCE_ANCHORS)
- 9 standalone 64x64 target/world VFX sheets spawned at `target_hitbox_closest` (Unity Collider.ClosestPoint)
- 4 canonical Sephiria diagonal directions: front_right (FR), front_left (FL), back_left (BL), back_right (BR)
- Outputs per-skill 4-Dir Unity sprite sheets, individual 64x64 frames, 3x GIFs, standalone VFX sheets,
  uncropped 2x master preview sheets, manifests, and an interactive 9-Key Combat Sandbox HTML viewer!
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
from tier2_concept_vfx_lib import LANCE_VFX_SPECS

REPO_ROOT = Path(__file__).resolve().parents[3]
SEPH_ROOT = REPO_ROOT / "Character-Production" / "Playable12-Sephiria-Tiny"
CHAR_ROOT = SEPH_ROOT / "02_lance_knight"
WEAP_NAT = SEPH_ROOT / "Weapons" / "Native-24px"
OUT_ROOT = CHAR_ROOT / "Skills"

CANVAS = 64
BX, BY = 20, 26          # 24x24 body origin inside 64x64 -> feet bottom = y=47!
CX, CY = 32, 42          # Chest/hand center reference (matches build_sephiria_weapons.py)
FOOT_X, FOOT_Y = 32, 47  # Ground contact center (Unity pivot = 0.5, (64-47)/64 = 0.265625)

DIRS = [
    ("front_right", "정면 오른쪽", "FR"),
    ("front_left",  "정면 왼쪽",   "FL"),
    ("back_left",   "후면 왼쪽",   "BL"),
    ("back_right",  "후면 오른쪽", "BR"),
]

# Exact Sephiria 02_lance_knight weapon & Twilight Dragonflame (황혼·용염) VFX palette
OUT    = (16, 12, 24, 255)      # #100c18 crisp pitch-dark weapon outline
BODY_O = (35, 29, 44, 255)      # #231d2c calm body outline
SHINE  = (255, 255, 255, 255)   # pure white core flash
IVORY  = (248, 244, 236, 255)
SILV   = (210, 222, 240, 255)
SILV_S = (130, 144, 174, 255)
STEEL  = (84, 94, 120, 255)
NAVY   = (42, 64, 128, 255)
NAVY_D = (24, 36, 78, 255)

# Crusader Gold ramp (matches 02_lance_knight lance bands & Proposal-1 shield crest)
GOLD_W = (255, 250, 212, 255)
GOLD_L = (255, 236, 138, 255)
GOLD   = (248, 194, 66, 255)
GOLD_S = (186, 130, 38, 255)
GOLD_D = (118, 74, 26, 255)

# Twilight Dragonflame ramp (황혼 용염: 백열 → 황금호박 → 주홍불꽃 → 진홍황혼)
FLAME_W = (255, 252, 226, 255)  # white-hot dragonflame core
FLAME_Y = (255, 224, 108, 255)  # blazing amber-gold
FLAME_O = (248, 132, 44, 255)   # vivid fiery orange
FLAME_R = (224, 62, 46, 255)    # vermilion crimson
FLAME_D = (146, 28, 44, 255)    # deep twilight scarlet
SMOKE_L = (232, 226, 236, 220)  # cooling steam / vent mist
SMOKE_M = (176, 168, 184, 190)

# Counter / Cooling sapphire-cyan accent
CYAN_W = (234, 254, 255, 255)
CYAN_L = (162, 236, 255, 255)
BLUE_L = (114, 198, 255, 255)
BLUE   = (62, 142, 244, 255)

# Dust / ground crack ramp
DUST_L = (232, 218, 194, 230)
DUST_M = (196, 174, 144, 210)
CRACK  = (52, 34, 30, 245)
CAPE_W = (240, 236, 232, 255)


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
    sx0, sy0 = max(0, -x), max(0, -y)
    dx0, dy0 = max(0, x), max(0, y)
    w = min(sprite.width - sx0, canvas.width - dx0)
    h = min(sprite.height - sy0, canvas.height - dy0)
    if w > 0 and h > 0:
        crop = sprite.crop((sx0, sy0, sx0 + w, sy0 + h))
        canvas.alpha_composite(crop, (dx0, dy0))


# ==============================================================================
# 1. CRISP HAND-CRAFTED CONICAL LANCE & PROPOSAL-1 SHIELD POSES (02_lance_knight)
# ==============================================================================

def load_base_assets() -> dict:
    assets = {
        "body_fr": Image.open(CHAR_ROOT / "Native-24px" / "02_lance_knight_front_right.png").convert("RGBA"),
        "body_br": Image.open(CHAR_ROOT / "Native-24px" / "02_lance_knight_back_right.png").convert("RGBA"),
        "body_fr_walk0": Image.open(CHAR_ROOT / "Walk-4F" / "Frames-24px" / "02_lance_knight_walk_front_right_f00.png").convert("RGBA"),
        "body_fr_walk2": Image.open(CHAR_ROOT / "Walk-4F" / "Frames-24px" / "02_lance_knight_walk_front_right_f02.png").convert("RGBA"),
        "body_br_walk0": Image.open(CHAR_ROOT / "Walk-4F" / "Frames-24px" / "02_lance_knight_walk_back_right_f00.png").convert("RGBA"),
        "body_br_walk2": Image.open(CHAR_ROOT / "Walk-4F" / "Frames-24px" / "02_lance_knight_walk_back_right_f02.png").convert("RGBA"),
        "lance_idle": Image.open(WEAP_NAT / "02_lance_knight_mainhand.png").convert("RGBA"),
        "shield_front": Image.open(WEAP_NAT / "02_lance_knight_offhand.png").convert("RGBA"),
        "shield_back": Image.open(WEAP_NAT / "02_lance_knight_offhand_back.png").convert("RGBA"),
    }
    assets["lance_horiz"] = draw_lance_horizontal(glow=False)
    assets["lance_horiz_glow"] = draw_lance_horizontal(glow=True)
    assets["lance_up"] = draw_lance_vertical(up=True, glow=False)
    assets["lance_up_glow"] = draw_lance_vertical(up=True, glow=True)
    assets["lance_down"] = draw_lance_vertical(up=False, glow=False)
    assets["lance_down_glow"] = draw_lance_vertical(up=False, glow=True)
    assets["lance_slam"] = draw_lance_diag_down(glow=False)
    assets["lance_slam_glow"] = draw_lance_diag_down(glow=True)
    assets["lance_windup"] = draw_lance_windup(glow=False)
    assets["lance_windup_glow"] = draw_lance_windup(glow=True)
    assets["lance_breech"] = draw_lance_breech_open()
    assets["shield_guard"] = draw_shield_guard_big(cyan=False)
    assets["shield_guard_back"] = draw_shield_guard_back(cyan=False)
    assets["shield_counter"] = draw_shield_guard_big(cyan=True)
    assets["shield_counter_back"] = draw_shield_guard_back(cyan=True)
    assets["shield_bash"] = draw_shield_bash_angled()
    assets["wyrmstake"] = draw_wyrmstake_sprite()
    return assets


def draw_lance_horizontal(glow: bool = False) -> Image.Image:
    """Crisp horizontal jousting/gunlance barrel (28x14) pointing right, tip at (26, 6)."""
    b = new_buf(28, 14)
    c_hi  = FLAME_W if glow else SHINE
    c_mid = FLAME_Y if glow else IVORY
    c_sh  = FLAME_O if glow else SILV
    c_bd  = FLAME_R if glow else GOLD

    # Pommel & navy grip x=2..6, y=5..8
    rect(b, 2, 5, 4, 8, GOLD)
    put(b, 2, 5, GOLD_L); put(b, 3, 7, GOLD_S)
    rect(b, 4, 6, 7, 8, NAVY); put(b, 5, 7, NAVY_D)

    # Flared gold-navy conical knuckle cup guard x=7..10, y=3..10
    rect(b, 7, 3, 10, 10, GOLD)
    rect(b, 8, 4, 9, 9, NAVY)
    put(b, 7, 3, GOLD_L); put(b, 8, 3, GOLD_L); put(b, 9, 3, GOLD_L)
    put(b, 7, 9, GOLD_S); put(b, 9, 9, GOLD_S)
    if glow:
        put(b, 9, 5, FLAME_W); put(b, 9, 6, FLAME_Y); put(b, 9, 7, FLAME_O)

    # Tapered gleaming conical barrel x=10..26, centered on y=6
    for k in range(17):
        x = 10 + k
        hw = 2 if k < 6 else (1 if k < 13 else 0)
        for dy in range(-hw, hw + 1):
            if k in (4, 10):
                col = GOLD_L if dy < 0 else (c_bd if dy == 0 else GOLD_S)
            elif glow and k in (2, 7, 12) and dy == 0:
                col = FLAME_W
            else:
                col = c_hi if dy < 0 else (c_mid if dy == 0 else c_sh)
            put(b, x, 6 + dy, col)
    put(b, 26, 6, c_hi)
    im = outline_im(b, FLAME_R if glow else OUT)
    if glow:
        im = outline_im(np.asarray(im), OUT)
    return im


def draw_lance_vertical(up: bool = True, glow: bool = False) -> Image.Image:
    """Crisp vertical conical lance (14x26), pointing straight up or straight down."""
    b = new_buf(14, 26)
    c_hi  = FLAME_W if glow else SHINE
    c_mid = FLAME_Y if glow else IVORY
    c_sh  = FLAME_O if glow else SILV

    # Cone barrel y=2..17 (tip at y=2, wide at y=16..17)
    for k in range(16):
        y = 17 - k
        hw = 2 if k < 5 else (1 if k < 12 else 0)
        for dx in range(-hw, hw + 1):
            if k in (4, 10):
                col = GOLD_L if dx < 0 else (FLAME_R if (glow and dx == 0) else (GOLD if dx <= 0 else GOLD_S))
            else:
                col = c_hi if dx < 0 else (c_mid if dx == 0 else c_sh)
            put(b, 6 + dx, y, col)
            if hw == 0:
                put(b, 7, y, c_mid)
    put(b, 6, 2, c_hi); put(b, 7, 2, c_hi)

    # Flared gold-navy knuckle cup y=17..20
    rect(b, 3, 17, 11, 20, GOLD)
    rect(b, 4, 18, 10, 19, NAVY)
    put(b, 3, 17, GOLD_L); put(b, 10, 17, GOLD_L)
    put(b, 3, 19, GOLD_S); put(b, 10, 19, GOLD_S)
    if glow:
        put(b, 6, 17, FLAME_W); put(b, 7, 17, FLAME_Y)

    # Navy grip & gold pommel y=20..24
    rect(b, 6, 20, 8, 23, NAVY); put(b, 7, 21, NAVY_D)
    rect(b, 5, 23, 9, 25, GOLD); put(b, 5, 23, GOLD_L); put(b, 8, 24, GOLD_S)

    im = outline_im(b, FLAME_R if glow else OUT)
    if glow:
        im = outline_im(np.asarray(im), OUT)
    if not up:
        im = im.transpose(Image.Transpose.FLIP_TOP_BOTTOM)
    return im


def draw_lance_diag_down(glow: bool = False) -> Image.Image:
    """Crisp downward-forward conical lance slam (~+28deg down-right, 26x22)."""
    b = new_buf(26, 22)
    c_hi  = FLAME_W if glow else SHINE
    c_mid = FLAME_Y if glow else IVORY
    c_sh  = FLAME_O if glow else SILV

    # Grip & pommel upper-left (2..6, 3..7)
    put(b, 2, 4, GOLD_L); put(b, 3, 4, GOLD)
    put(b, 3, 5, NAVY);   put(b, 4, 5, NAVY); put(b, 4, 6, NAVY_D)

    # Flared gold-navy knuckle cup (5..9, 4..10)
    for k in range(5):
        put(b, 5 + k // 2, 9 - k, GOLD_L if k > 2 else GOLD)
        put(b, 6 + k // 2, 9 - k, NAVY if 1 <= k <= 3 else GOLD)
        put(b, 7 + k // 2, 9 - k, GOLD if k > 1 else GOLD_S)

    # Tapered conical lance extending down-right from (8, 8) to (24, 16)
    for k in range(17):
        px = 8 + k
        py = 8 + int(round(k * 0.48))
        hw = 2 if k < 5 else (1 if k < 12 else 0)
        for dy in range(-hw, hw + 1):
            if k in (4, 10):
                col = GOLD_L if dy < 0 else (FLAME_R if (glow and dy == 0) else (GOLD if dy == 0 else GOLD_S))
            else:
                col = c_hi if dy < 0 else (c_mid if dy == 0 else c_sh)
            put(b, px, py + dy, col)
    put(b, 24, 16, c_hi)
    im = outline_im(b, FLAME_R if glow else OUT)
    if glow:
        im = outline_im(np.asarray(im), OUT)
    return im


def draw_lance_windup(glow: bool = False) -> Image.Image:
    """Conical lance cocked behind shoulder / pointing back-left (~-152deg, 26x20) for sweep windup & jet dash!"""
    b = new_buf(26, 20)
    c_hi  = FLAME_W if glow else SHINE
    c_mid = FLAME_Y if glow else IVORY
    c_sh  = FLAME_O if glow else SILV

    # Grip & pommel on lower-right (20..24, 13..17)
    put(b, 23, 16, GOLD_L); put(b, 22, 16, GOLD)
    put(b, 21, 15, NAVY);   put(b, 20, 14, NAVY); put(b, 21, 14, NAVY_D)

    # Knuckle cup (16..20, 10..15)
    for k in range(5):
        put(b, 19 - k // 2, 10 + k, GOLD_L if k < 2 else GOLD)
        put(b, 18 - k // 2, 10 + k, NAVY if 1 <= k <= 3 else GOLD)
        put(b, 17 - k // 2, 10 + k, GOLD if k < 3 else GOLD_S)

    # Tapered conical barrel pointing up-left to (2, 5)
    for k in range(16):
        px = 17 - k
        py = 12 - int(round(k * 0.45))
        hw = 2 if k < 5 else (1 if k < 11 else 0)
        for dy in range(-hw, hw + 1):
            if k in (4, 10):
                col = GOLD_L if dy < 0 else (GOLD if dy == 0 else GOLD_S)
            else:
                col = c_hi if dy <= 0 else (c_mid if dy == 1 else c_sh)
            put(b, px, py + dy, col)
    put(b, 2, 5, c_hi)
    im = outline_im(b, FLAME_R if glow else OUT)
    if glow:
        im = outline_im(np.asarray(im), OUT)
    return im


def draw_lance_breech_open() -> Image.Image:
    """Gunlance reload pose (24x20): hinged open breech venting glowing golden-amber dragonflame core!"""
    b = new_buf(24, 20)
    # Grip + knuckle guard on left
    put(b, 2, 16, GOLD_L); put(b, 3, 16, GOLD)
    put(b, 3, 15, NAVY_D); put(b, 4, 15, NAVY); put(b, 4, 14, NAVY); put(b, 5, 14, NAVY)
    for k in range(5):
        put(b, 5 + k // 2, 10 + k, GOLD_L if k < 2 else GOLD)
        put(b, 6 + k // 2, 10 + k, NAVY if 1 <= k <= 3 else GOLD)
        put(b, 7 + k // 2, 10 + k, GOLD if k < 3 else GOLD_S)
    # Exposed glowing dragonflame shell chamber right behind the cracked barrel!
    rect(b, 8, 9, 11, 13, FLAME_O)
    rect(b, 9, 10, 11, 12, FLAME_W)
    put(b, 8, 9, FLAME_Y); put(b, 10, 12, FLAME_R)
    # Forward cracked-open conical barrel tilted slightly higher
    for k in range(12):
        px = 11 + k
        py = 9 - int(round(k * 0.44))
        hw = 2 if k < 3 else (1 if k < 9 else 0)
        for dy in range(-hw, hw + 1):
            if k in (2, 7):
                col = GOLD_L if dy < 0 else (GOLD if dy == 0 else GOLD_S)
            else:
                col = SHINE if dy <= 0 else (IVORY if dy == 1 else SILV)
            put(b, px, py + dy, col)
    put(b, 22, 4, SHINE)
    return outline_im(b, OUT)


def draw_shield_guard_big(cyan: bool = False) -> Image.Image:
    """Reinforced defensive Proposal-1 winged kite shield (18x20) — Fiery Gold-Amber (Q) or Sapphire Counter (4)!"""
    b = new_buf(18, 20)
    outer = {
        2:  (8, 10), 3:  (7, 11), 4:  (5, 13), 5:  (4, 14), 6:  (3, 15),
        7:  (3, 15), 8:  (3, 15), 9:  (4, 14), 10: (4, 14), 11: (5, 13),
        12: (5, 13), 13: (6, 12), 14: (6, 12), 15: (7, 11), 16: (8, 10),
    }
    rim_hi = CYAN_W if cyan else FLAME_W
    rim_md = CYAN_L if cyan else IVORY
    acc_hi = BLUE_L if cyan else GOLD_L
    acc_md = BLUE   if cyan else FLAME_O
    for y, (x0, x1) in outer.items():
        for x in range(x0, x1):
            put(b, x, y, rim_hi if (y <= 4 or x == x0) else rim_md)
    put(b, 8, 2, acc_hi); put(b, 9, 2, acc_md)
    put(b, 5, 4, acc_hi); put(b, 12, 4, acc_md)
    put(b, 3, 6, acc_hi); put(b, 14, 6, acc_md)
    put(b, 8, 16, acc_md); put(b, 9, 16, GOLD_S)
    core = {
        5:  (6, 12), 6:  (5, 13), 7:  (5, 13), 8:  (5, 13),
        9:  (5, 13), 10: (6, 12), 11: (6, 12), 12: (7, 11),
        13: (7, 11), 14: (8, 10),
    }
    for y, (x0, x1) in core.items():
        rect(b, x0, y, x1, y + 1, (36, 78, 148, 255) if (cyan and y < 11) else (NAVY if y < 12 else NAVY_D))
    put(b, 8, 4, NAVY); put(b, 9, 4, NAVY)
    # Winged Spear Crest
    for y in range(5, 14):
        put(b, 8, y, acc_hi if y < 9 else GOLD)
        put(b, 9, y, GOLD if y < 11 else GOLD_S)
    put(b, 8, 6, SHINE); put(b, 7, 6, acc_hi); put(b, 10, 6, GOLD)
    put(b, 6, 7, acc_hi); put(b, 6, 8, acc_hi); put(b, 7, 9, GOLD); put(b, 7, 10, GOLD_S)
    put(b, 11, 7, GOLD);  put(b, 11, 8, GOLD);  put(b, 10, 9, GOLD); put(b, 10, 10, GOLD_S)
    return outline_im(b, OUT)


def draw_shield_guard_back(cyan: bool = False) -> Image.Image:
    """Forged-steel back of reinforced Proposal-1 gothic shield (18x20) for BL/BR views."""
    b = new_buf(18, 20)
    outer = {
        2:  (8, 10), 3:  (7, 11), 4:  (5, 13), 5:  (4, 14), 6:  (3, 15),
        7:  (3, 15), 8:  (3, 15), 9:  (4, 14), 10: (4, 14), 11: (5, 13),
        12: (5, 13), 13: (6, 12), 14: (6, 12), 15: (7, 11), 16: (8, 10),
    }
    rim_hi = CYAN_L if cyan else SILV
    rim_md = BLUE_L if cyan else SILV_S
    for y, (x0, x1) in outer.items():
        for x in range(x0, x1):
            col = rim_hi if (y < 7 or x == x0) else (STEEL if y > 12 else rim_md)
            put(b, x, y, col)
    inner = {
        4:  (7, 11), 5:  (5, 13), 6:  (4, 14), 7:  (4, 14), 8:  (4, 14),
        9:  (5, 13), 10: (5, 13), 11: (6, 12), 12: (6, 12), 13: (7, 11), 14: (8, 10),
    }
    for y, (x0, x1) in inner.items():
        for x in range(x0, x1):
            put(b, x, y, STEEL if (x < 8 and y < 10) else (44, 40, 58, 255))
    for x in range(5, 13):
        put(b, x, 8, (194, 132, 80, 255) if 7 <= x <= 10 else (144, 88, 50, 255))
        put(b, x, 9, (144, 88, 50, 255) if 8 <= x <= 9 else (90, 52, 30, 255))
    put(b, 8, 8, GOLD); put(b, 9, 8, GOLD_L); put(b, 8, 9, GOLD_S)
    return outline_im(b, OUT)


def draw_shield_bash_angled() -> Image.Image:
    """Forward-braced slanted Proposal-1 gothic shield (18x20) with blazing fiery-gold edge."""
    b = new_buf(18, 20)
    spans = {
        2:  (9, 11), 3:  (8, 12), 4:  (6, 14), 5:  (5, 15), 6:  (4, 15),
        7:  (4, 15), 8:  (4, 15), 9:  (4, 14), 10: (5, 14), 11: (5, 13),
        12: (6, 13), 13: (6, 12), 14: (7, 12), 15: (8, 11), 16: (9, 11),
    }
    for y, (x0, x1) in spans.items():
        for x in range(x0, x1):
            put(b, x, y, SHINE if (y <= 5 or x == x0) else IVORY)
        put(b, x1 - 1, y, FLAME_W)
        if x1 < 17 and 4 <= y <= 13:
            put(b, x1, y, FLAME_O)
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


def draw_wyrmstake_sprite() -> Image.Image:
    """Blazing superheated Dragon-Stake pile-driver projectile (24x11) pointing right."""
    b = new_buf(24, 11)
    # Trailing flame fins x=2..6
    put(b, 2, 3, FLAME_R); put(b, 3, 4, FLAME_O); put(b, 4, 4, FLAME_Y)
    put(b, 2, 7, FLAME_R); put(b, 3, 6, FLAME_O); put(b, 4, 6, FLAME_Y)
    # Molten core shaft x=4..16
    for x in range(4, 17):
        put(b, x, 4, FLAME_O if x < 10 else FLAME_Y)
        put(b, x, 5, FLAME_W)
        put(b, x, 6, FLAME_R if x < 11 else FLAME_O)
        if x in (8, 12):
            put(b, x, 3, GOLD_L); put(b, x, 7, GOLD)
    # Superheated barbed drill head x=16..22
    rect(b, 16, 3, 19, 8, FLAME_Y)
    rect(b, 17, 4, 21, 7, FLAME_W)
    rect(b, 18, 5, 23, 6, SHINE)
    return outline_im(b, FLAME_D)


# ==============================================================================
# 2. EXACT BODY POSE TRANSFORM (100% Preserves 02_lance_knight Quality-5 Sprite!)
# ==============================================================================

def make_body_pose(
    base_im: Image.Image,
    lean_x: int = 0,
    squash_y: int = 0,
    cape_flare: int = 0,
    tint_flame: float = 0.0,
    tint_cyan: float = 0.0,
) -> Image.Image:
    src = np.asarray(base_im)
    out = np.zeros((24, 24, 4), dtype=np.uint8)
    # Anchor boots/feet at y=18..23
    out[18:24, :] = src[18:24, :]
    # Shift upper body (y=0..18)
    for y in range(0, 18):
        ny = y + squash_y
        if 0 <= ny < 24:
            for x in range(24):
                nx = x + lean_x
                if 0 <= nx < 24 and src[y, x, 3] > 0:
                    out[ny, nx] = src[y, x]
    # Fluttering ivory-gold cape pixels behind back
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
    if tint_flame > 0 or tint_cyan > 0:
        fg = out[:, :, 3] > 0
        bright = (out[:, :, 0].astype(int) + out[:, :, 1].astype(int) + out[:, :, 2].astype(int)) > 160
        mask = fg & bright
        if tint_flame > 0:
            tgt = np.array([255, 194, 112], dtype=np.float32)
            for c in range(3):
                out[mask, c] = np.clip(out[mask, c] * (1 - tint_flame) + tgt[c] * tint_flame, 0, 255).astype(np.uint8)
        if tint_cyan > 0:
            tgt = np.array([178, 240, 255], dtype=np.float32)
            for c in range(3):
                out[mask, c] = np.clip(out[mask, c] * (1 - tint_cyan) + tgt[c] * tint_cyan, 0, 255).astype(np.uint8)
    return Image.fromarray(out, "RGBA")


def make_ghost_silhouette(im: Image.Image, col=(255, 186, 88), alpha: int = 115) -> Image.Image:
    arr = np.asarray(im).copy()
    fg = arr[:, :, 3] > 0
    arr[fg, 0], arr[fg, 1], arr[fg, 2], arr[fg, 3] = col[0], col[1], col[2], alpha
    return Image.fromarray(arr, "RGBA")


# ==============================================================================
# 3. LANCE-TIP-ANCHORED SEPHIRIA VFX PRIMITIVES (PIXEL-EXACT ATTACHMENT!)
# ==============================================================================

# Exact local (hilt_x, hilt_y, tip_x, tip_y, guard_r) inside each lance pose sprite
LANCE_ANCHORS = {
    "lance_idle":        ( 4.0, 15.0, 22.0,  5.0, 5.0),
    "lance_horiz":       ( 4.5,  6.5, 26.5,  6.5, 5.5),
    "lance_horiz_glow":  ( 4.5,  6.5, 26.5,  6.5, 5.5),
    "lance_up":          ( 6.5, 22.0,  6.5,  1.5, 5.0),
    "lance_up_glow":     ( 6.5, 22.0,  6.5,  1.5, 5.0),
    "lance_down":        ( 6.5,  3.5,  6.5, 24.0, 5.0),
    "lance_down_glow":   ( 6.5,  3.5,  6.5, 24.0, 5.0),
    "lance_slam":        ( 4.0,  5.5, 24.5, 16.5, 5.0),
    "lance_slam_glow":   ( 4.0,  5.5, 24.5, 16.5, 5.0),
    "lance_windup":      (21.5, 15.0,  1.5,  5.0, 5.0),
    "lance_windup_glow": (21.5, 15.0,  1.5,  5.0, 5.0),
    "lance_breech":      ( 4.0, 15.0, 22.0,  4.0, 5.0),
}


def get_lance_world_geom(
    assets: dict,
    lance_key: str,
    body_dx: int,
    body_dy: int,
    lance_off: tuple[int, int],
    is_back: bool,
) -> dict:
    """Compute exact 64x64 canvas coordinates of the conical lance grip, tip, radius, and barrel angle."""
    im = assets[lance_key]
    hx_l, hy_l, tx_l, ty_l, guard_r = LANCE_ANCHORS[lance_key]
    lw_cx = CX + body_dx + lance_off[0]
    lw_cy = CY + body_dy + lance_off[1] + (-2 if (is_back and lance_off[0] > 10) else 0)
    x0 = round(lw_cx - im.width / 2.0)
    y0 = round(lw_cy - im.height / 2.0)
    hx, hy = x0 + hx_l, y0 + hy_l
    tx, ty = x0 + tx_l, y0 + ty_l
    tip_r = math.hypot(tx - hx, ty - hy)
    ang_deg = math.degrees(math.atan2(ty - hy, tx - hx))
    return {"hx": hx, "hy": hy, "tx": tx, "ty": ty, "guard_r": guard_r, "tip_r": tip_r, "ang_deg": ang_deg}


def draw_lance_smear(
    buf: np.ndarray,
    geom: dict,
    tail_ang_deg: float,
    width_ratio: float = 0.54,
    core=FLAME_W,
    mid=FLAME_Y,
    tail=FLAME_O,
    outer=(224, 62, 46, 165),
    extra_reach: float = 0.0,
    fade_mode: bool = False,
):
    """Crescent smear fan anchored PIXEL-EXACT to the conical lance grip & tip (tx, ty)!"""
    hx, hy = geom["hx"], geom["hy"]
    tip_r = geom["tip_r"] + extra_reach
    guard_r = geom["guard_r"]
    lead_ang = geom["ang_deg"]
    span = lead_ang - tail_ang_deg
    steps = max(48, int(abs(span) * 1.15))
    for i in range(steps + 1):
        t = i / steps
        ang = math.radians(tail_ang_deg + span * t)
        r_out = tip_r * (0.86 + 0.14 * math.sin(t * math.pi * 0.5))
        max_w = max(3.0, (tip_r - guard_r) * width_ratio)
        local_w = max_w * (t ** 0.72)
        r_in = max(guard_r + 0.5, r_out - local_w)
        if r_out - r_in < 0.45:
            put(buf, int(round(hx + r_out * math.cos(ang))), int(round(hy + r_out * math.sin(ang))), outer)
            continue
        r_samples = max(4, int((r_out - r_in) * 2.2))
        for r in np.linspace(r_in, r_out, r_samples):
            px = int(round(hx + r * math.cos(ang)))
            py = int(round(hy + r * math.sin(ang)))
            rn = (r - r_in) / max(0.01, r_out - r_in)
            if fade_mode:
                col = mid if (rn > 0.78 and t > 0.45) else (tail if t > 0.25 else outer)
            else:
                is_rib = (abs(t - 0.34) < 0.032) or (abs(t - 0.66) < 0.032)
                if (rn > 0.80 and t > 0.32) or (t > 0.86 and rn > 0.22):
                    col = core
                elif is_rib and rn > 0.16:
                    col = core if rn > 0.56 else mid
                elif (rn > 0.42 and t > 0.26) or t > 0.62:
                    col = mid
                elif t > 0.16:
                    col = tail
                else:
                    col = outer
            put(buf, px, py, col)
    # Tier-2 Forge ember trailing glints along crescent arc
    if not fade_mode:
        for t_gl, r_mul in ((0.24, 0.94), (0.56, 1.04)):
            ag = math.radians(tail_ang_deg + span * t_gl)
            gx = int(round(hx + tip_r * r_mul * math.cos(ag)))
            gy = int(round(hy + tip_r * r_mul * math.sin(ag)))
            put(buf, gx, gy, core)
            put(buf, gx + 1, gy, mid)
            put(buf, gx, gy - 1, mid)


def draw_lance_thrust_cone(
    buf: np.ndarray,
    geom: dict,
    ahead: float = 12.0,
    back_wrap: float = 8.0,
    half_w: float = 4.2,
    core=FLAME_W,
    mid=FLAME_Y,
    tail=FLAME_O,
    outer=(224, 62, 46, 175),
):
    """
    Piercing conical thrust trail anchored PIXEL-EXACT to the lance tip (tx, ty),
    wrapping cleanly back along the cone and projecting to a razor-sharp fiery point ahead!
    """
    tx, ty = geom["tx"], geom["ty"]
    ang = math.radians(geom["ang_deg"])
    ux, uy = math.cos(ang), math.sin(ang)
    nx, ny = -uy, ux
    total = back_wrap + ahead
    samples = max(24, int(total * 2.5))
    for i in range(samples + 1):
        s = -back_wrap + total * (i / samples)  # 0.0 = exact lance tip!
        if s < 0:
            # Wrapping around cone tip backward
            t_b = 1.0 + s / max(back_wrap, 0.5)  # 0 at rear, 1 at tip
            w = half_w * (0.45 + 0.55 * t_b)
        else:
            # Projecting sharply ahead of tip to piercing point
            t_f = 1.0 - s / max(ahead, 0.5)
            w = half_w * (t_f ** 0.75)
        if w < 0.3:
            put(buf, int(round(tx + ux * s)), int(round(ty + uy * s)), core)
            continue
        for dv in np.linspace(-w, w, max(3, int(w * 2.5))):
            px = int(round(tx + ux * s + nx * dv))
            py = int(round(ty + uy * s + ny * dv))
            ad = abs(dv) / max(w, 0.1)
            if ad < 0.30 and s > -back_wrap * 0.4:
                col = core
            elif ad < 0.58:
                col = mid
            elif ad < 0.82:
                col = tail
            else:
                col = outer
            put(buf, px, py, col)


def draw_muzzle_blast(
    buf: np.ndarray,
    geom: dict,
    length: float = 15.0,
    spread_deg: float = 34.0,
    core=FLAME_W,
    mid=FLAME_Y,
    tail=FLAME_O,
    outer=FLAME_R,
    ring: bool = True,
):
    """
    Gunlance shelling muzzle flare & shock ring erupting DIRECTLY from the exact conical lance tip (tx, ty)!
    """
    tx, ty = geom["tx"], geom["ty"]
    base_ang = geom["ang_deg"]
    rays = max(18, int(spread_deg * 0.9))
    for i in range(rays + 1):
        u = -1.0 + 2.0 * i / rays  # -1..+1 across cone
        ang = math.radians(base_ang + u * spread_deg)
        # Central tongue extends further than outer cone edges (jagged flame silhouette!)
        local_len = length * (1.0 - 0.36 * (u * u) + (0.14 if i % 3 == 0 else -0.06))
        steps = max(8, int(local_len * 2))
        for k in range(steps + 1):
            r = local_len * k / steps
            px = int(round(tx + r * math.cos(ang)))
            py = int(round(ty + r * math.sin(ang)))
            t = r / max(local_len, 0.1)
            if t < 0.32 and abs(u) < 0.55:
                col = core
            elif t < 0.62 and abs(u) < 0.78:
                col = mid
            elif t < 0.84:
                col = tail
            else:
                col = outer
            put(buf, px, py, col)
    # Crisp perpendicular muzzle pressure ring right at tip!
    if ring:
        ang = math.radians(base_ang)
        ux, uy = math.cos(ang), math.sin(ang)
        nx, ny = -uy, ux
        ring_r = max(3.5, length * 0.34)
        for dv in np.linspace(-ring_r, ring_r, max(10, int(ring_r * 3))):
            px = int(round(tx + ux * 2.0 + nx * dv))
            py = int(round(ty + uy * 2.0 + ny * dv))
            put(buf, px, py, core if abs(dv) < ring_r * 0.45 else mid)


def draw_sparkle(buf: np.ndarray, cx: int, cy: int, r: int = 2, core=SHINE, edge=FLAME_Y):
    put(buf, cx, cy, core)
    for k in range(1, r + 1):
        c = core if (k == 1 and r >= 3) else edge
        put(buf, cx + k, cy, c); put(buf, cx - k, cy, c)
        put(buf, cx, cy + k, c); put(buf, cx, cy - k, c)


def draw_ground_ring(buf: np.ndarray, cx: int, cy: int, rx: float, ry: float, col=FLAME_O, hi=FLAME_Y, fill_rgba=None):
    """Tier-2 Dragon-Forge ground ring with notched gear rim & inner dashed vent ticks!"""
    if fill_rgba is not None:
        for y in range(int(cy - ry) - 1, int(cy + ry) + 2):
            for x in range(int(cx - rx) - 1, int(cx + rx) + 2):
                d = ((x - cx) / max(rx, 0.5)) ** 2 + ((y - cy) / max(ry, 0.5)) ** 2
                if d <= 0.90:
                    put(buf, x, y, fill_rgba)
    steps = max(36, int(rx * 6))
    for i in range(steps):
        ang = 2 * math.pi * i / steps
        px = int(round(cx + rx * math.cos(ang)))
        py = int(round(cy + ry * math.sin(ang)))
        put(buf, px, py, hi if (math.sin(ang) > 0.10 or (i % 6 == 0)) else col)
        if rx >= 10 and (i % 5) < 3:
            ix = int(round(cx + rx * 0.62 * math.cos(ang)))
            iy = int(round(cy + ry * 0.62 * math.sin(ang)))
            put(buf, ix, iy, (hi[0], hi[1], hi[2], 185))
    if rx >= 11:
        for k in range(6):
            a = k * math.pi / 3.0
            put(buf, int(round(cx + (rx + 1.2) * math.cos(a))), int(round(cy + (ry + 0.6) * math.sin(a))), SHINE)


def draw_scale_dome(
    buf: np.ndarray,
    cx: int, cy: int,
    rx: float, ry: float,
    rim_hi=FLAME_W, rim=FLAME_Y, accent=FLAME_O, fill=(248, 132, 44, 54),
):
    """Tier-2 Dragon-Scale protective barrier dome with translucent chevron lattice & forge glints!"""
    for y in range(int(cy - ry) - 1, int(cy + ry) + 2):
        for x in range(int(cx - rx) - 1, int(cx + rx) + 2):
            d = ((x - cx) / max(rx, 0.5)) ** 2 + ((y - cy) / max(ry, 0.5)) ** 2
            if 0.80 <= d <= 1.05:
                is_top = (y < cy - ry * 0.2) or (abs(x - cx) > rx * 0.75)
                put(buf, x, y, rim_hi if is_top else rim)
            elif d < 0.80:
                if ((x + (y // 3) * 2) % 5 == 0 and y % 3 == 0) or ((x + (y // 3) * 2) % 5 == 2 and y % 3 == 1):
                    put(buf, x, y, (accent[0], accent[1], accent[2], 145))
                elif (x - cx) + (y - cy) < -rx * 0.18:
                    put(buf, x, y, (rim_hi[0], rim_hi[1], rim_hi[2], 66))
                else:
                    put(buf, x, y, (fill[0], fill[1], fill[2], min(48, fill[3])))
    for gx, gy in [(int(cx - rx * 0.85), int(cy - ry * 0.35)), (int(cx + rx * 0.85), int(cy + ry * 0.25))]:
        put(buf, gx, gy, SHINE)
        put(buf, gx + 1, gy, rim)
        put(buf, gx - 1, gy, rim)


def draw_dust_puff(buf: np.ndarray, cx: int, cy: int, r: int = 2, fade: float = 1.0, steam: bool = False):
    c1 = (SMOKE_L[0], SMOKE_L[1], SMOKE_L[2], int(225 * fade)) if steam else (DUST_L[0], DUST_L[1], DUST_L[2], int(230 * fade))
    c2 = (SMOKE_M[0], SMOKE_M[1], SMOKE_M[2], int(185 * fade)) if steam else (DUST_M[0], DUST_M[1], DUST_M[2], int(200 * fade))
    for dy in range(-r, r + 1):
        for dx in range(-r, r + 1):
            if dx * dx + dy * dy <= r * r:
                put(buf, cx + dx, cy + dy, c1 if dy <= 0 else c2)


def draw_magma_cracks(buf: np.ndarray, cx: int, cy: int, radius: int = 14, glow: bool = True):
    rays = [(-1.0, 0.2), (-0.7, -0.52), (0.85, -0.45), (1.0, 0.25), (0.42, 0.65), (-0.52, 0.6)]
    for vx, vy in rays:
        x1 = int(round(cx + vx * radius))
        y1 = int(round(cy + vy * radius * 0.55))
        line_px(buf, cx, cy, x1, y1, CRACK, 1)
        if glow:
            mx = int(round(cx + vx * radius * 0.55))
            my = int(round(cy + vy * radius * 0.30))
            line_px(buf, cx, cy, mx, my, FLAME_O, 1)
            put(buf, mx, my, FLAME_Y)
            put(buf, cx, cy, FLAME_W)


def draw_flame_burst(buf: np.ndarray, cx: int, cy: int, r: int = 12, core=FLAME_W, mid=FLAME_Y, edge=FLAME_O, outer=FLAME_R):
    """Crisp pixel-art fiery star/shell detonation burst."""
    for dy in range(-r, r + 1):
        for dx in range(-r, r + 1):
            dist = math.hypot(dx, dy)
            ang = math.atan2(dy, dx)
            spiky = r * (0.74 + 0.26 * abs(math.cos(ang * 4.0)))
            if dist <= spiky:
                t = dist / max(spiky, 0.1)
                if t < 0.30:
                    col = core
                elif t < 0.56:
                    col = mid
                elif t < 0.80:
                    col = edge
                else:
                    col = outer
                put(buf, cx + dx, cy + dy, col)


def draw_flame_pillar(buf: np.ndarray, cx: int, y_bot: int, half_w: int = 10, intensity: float = 1.0):
    """Monumental Twilight Dragonflame cataclysm beam with rounded 2.5D elliptical base skirt & flame collar!"""
    if half_w <= 0 or intensity <= 0:
        return
    ry_b = max(2.2, half_w * 0.38)
    for y in range(0, min(CANVAS, int(round(y_bot + ry_b + 1)))):
        wobble = int(round(math.sin(y * 0.32) * 0.9)) if y < y_bot - 4 else 0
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
                c = (255, 252, 232, int(245 * intensity)) if ad < 0.58 else (255, 224, 108, int(225 * intensity))
            elif ad <= 0.28:
                c = (255, 252, 232, int(248 * intensity))
            elif ad <= 0.56:
                c = (255, 224, 108, int(224 * intensity))
            elif ad <= 0.84:
                c = (248, 132, 44, int(185 * intensity))
            else:
                c = (212, 48, 44, int(135 * intensity))
            put(buf, cx + dx + wobble, y, c)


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
    tint_flame: float = 0.0,
    tint_cyan: float = 0.0,
    lance_key: str | None = "lance_idle",
    lance_off: tuple[int, int] = (10, -2),
    lance_front: bool | None = None,
    shield_key: str | None = "shield_default",
    shield_off: tuple[int, int] | None = None,
    shield_front: bool | None = None,
    bg_vfx: np.ndarray | None = None,
    smear_vfx: np.ndarray | None = None,
    fg_vfx: np.ndarray | None = None,
    ghost_list: list[tuple[int, int, tuple[int, int, int], int]] | None = None,
) -> Image.Image:
    """Assemble a single 64x64 pixel-art frame facing RIGHT (FR if not is_back else BR)."""
    canvas = Image.new("RGBA", (CANVAS, CANVAS), (0, 0, 0, 0))

    if bg_vfx is not None:
        canvas.alpha_composite(Image.fromarray(bg_vfx, "RGBA"))

    if walk_pose == "walk0":
        raw_body = assets["body_br_walk0"] if is_back else assets["body_fr_walk0"]
    elif walk_pose == "walk2":
        raw_body = assets["body_br_walk2"] if is_back else assets["body_fr_walk2"]
    else:
        raw_body = assets["body_br"] if is_back else assets["body_fr"]

    body_im = make_body_pose(
        raw_body, lean_x=lean_x, squash_y=squash_y, cape_flare=cape_flare,
        tint_flame=tint_flame, tint_cyan=tint_cyan,
    )

    if ghost_list:
        for gx, gy, gcol, galpha in ghost_list:
            gh = make_ghost_silhouette(body_im, col=gcol, alpha=galpha)
            canvas.alpha_composite(gh, (BX + gx, BY + gy))

    ln_im = assets[lance_key] if lance_key else None
    if shield_key == "shield_default":
        sh_im = assets["shield_back"] if is_back else assets["shield_front"]
    elif shield_key is not None:
        if is_back and shield_key == "shield_front":
            sh_im = assets["shield_back"]
        elif is_back and shield_key == "shield_guard":
            sh_im = assets["shield_guard_back"]
        elif is_back and shield_key == "shield_counter":
            sh_im = assets["shield_counter_back"]
        else:
            sh_im = assets[shield_key]
    else:
        sh_im = None

    if shield_off is None:
        shield_off = (-7, -3) if is_back else (-6, 1)

    # On front views (FR/FL), the left-hand conical lance renders BEHIND the character body
    # so face/eyes/torso stay 100% uncovered while the Proposal-1 shield stays cleanly in front!
    if not is_back:
        lance_front = False
    elif lance_front is None:
        lance_front = lance_off[0] >= 8
    if shield_front is None:
        shield_front = not is_back
    elif is_back and shield_off[0] < 10:
        # Back-view safety rule: shield held at front of chest must never paint over back/hair!
        shield_front = False

    ln_x = CX + body_dx + lance_off[0]
    ln_y = CY + body_dy + lance_off[1] + (-2 if (is_back and lance_off[0] > 10) else 0)
    sh_x = CX + body_dx + shield_off[0]
    sh_y = CY + body_dy + shield_off[1]

    # Back-layer weapons
    if sh_im is not None and not shield_front:
        blit_centered(canvas, sh_im, sh_x, sh_y)
    if ln_im is not None and not lance_front:
        if smear_vfx is not None:
            canvas.alpha_composite(Image.fromarray(smear_vfx, "RGBA"))
            smear_vfx = None
        blit_centered(canvas, ln_im, ln_x, ln_y)

    # Exact Quality-5 character body
    canvas.alpha_composite(body_im, (BX + body_dx, BY + body_dy))

    # Front-layer weapons (smear renders RIGHT BEHIND the conical lance so tip & outline stay 100% crisp!)
    if smear_vfx is not None:
        canvas.alpha_composite(Image.fromarray(smear_vfx, "RGBA"))
    if sh_im is not None and shield_front:
        blit_centered(canvas, sh_im, sh_x, sh_y)
    if ln_im is not None and lance_front:
        blit_centered(canvas, ln_im, ln_x, ln_y)

    # Foreground VFX (sparks, muzzle rings, scale dome)
    if fg_vfx is not None:
        canvas.alpha_composite(Image.fromarray(fg_vfx, "RGBA"))

    return canvas


# ==============================================================================
# 5. ALL 17 DRAGON BREAKER / LANCE KNIGHT 9-KEY SKILL ANIMATIONS
# ==============================================================================

def anim_1_1_dragonfang_thrust(assets, is_back) -> list[Image.Image]:
    """[1-1] 용아 찌르기 (6F, 12fps): 날카로운 정면 원뿔 랜스 직선 찌르기! (창끝 밀착 용염 관통 스미어)"""
    frames = []
    # F0: Coil back, lance leveled horizontally behind hip, shield braced forward
    fg0 = new_buf()
    g0 = get_lance_world_geom(assets, "lance_horiz", -2, 1, (5, 0), is_back)
    draw_sparkle(fg0, int(g0["tx"]), int(g0["ty"]), r=2, core=SHINE, edge=FLAME_Y)
    frames.append(compose_skill_frame(
        assets, is_back, body_dx=-2, body_dy=1, lean_x=-1, squash_y=1,
        lance_key="lance_horiz", lance_off=(5, 0), shield_off=(-5, 1), fg_vfx=fg0))

    # F1: Peak piercing lunge! Full forward thrust + tip-anchored golden-flame piercing cone (0 edge clipping!)
    bg1, sm1, fg1 = new_buf(), new_buf(), new_buf()
    draw_dust_puff(bg1, 21, 46, r=2, fade=0.85)
    g1 = get_lance_world_geom(assets, "lance_horiz_glow", 1, 0, (10, -1), is_back)
    draw_lance_thrust_cone(sm1, g1, ahead=8.0, back_wrap=9.0, half_w=4.0)
    draw_sparkle(fg1, int(g1["tx"]) + 3, int(g1["ty"]), r=3, core=SHINE, edge=FLAME_Y)
    frames.append(compose_skill_frame(
        assets, is_back, body_dx=1, body_dy=0, lean_x=2, cape_flare=2, walk_pose="walk0",
        lance_key="lance_horiz_glow", lance_off=(10, -1), lance_front=True,
        shield_off=(-7, 1), bg_vfx=bg1, smear_vfx=sm1, fg_vfx=fg1))

    # F2: Piercing follow-through + sharp speed lines anchored at tip
    sm2, fg2 = new_buf(), new_buf()
    g2 = get_lance_world_geom(assets, "lance_horiz", 2, 0, (11, -1), is_back)
    draw_lance_thrust_cone(sm2, g2, ahead=6.0, back_wrap=6.0, half_w=2.6, core=FLAME_Y, mid=FLAME_O, tail=FLAME_R, outer=(146, 28, 44, 130))
    draw_sparkle(fg2, int(g2["tx"]) + 2, int(g2["ty"]) - 3, r=2, core=FLAME_W, edge=FLAME_O)
    frames.append(compose_skill_frame(
        assets, is_back, body_dx=2, body_dy=0, lean_x=2, cape_flare=2, walk_pose="walk0",
        lance_key="lance_horiz", lance_off=(11, -1), lance_front=True,
        shield_off=(-7, 1), smear_vfx=sm2, fg_vfx=fg2))

    # F3: Recoil pullback, glowing ember wisps off tip
    fg3 = new_buf()
    g3 = get_lance_world_geom(assets, "lance_horiz", 1, 0, (9, -1), is_back)
    put(fg3, int(g3["tx"]) + 2, int(g3["ty"]) - 2, FLAME_O)
    put(fg3, int(g3["tx"]) + 4, int(g3["ty"]) + 2, FLAME_Y)
    frames.append(compose_skill_frame(
        assets, is_back, body_dx=1, body_dy=0, lean_x=1, cape_flare=1,
        lance_key="lance_horiz", lance_off=(9, -1), shield_off=(-6, 1), fg_vfx=fg3))

    # F4-F5: Crisp recovery to jousting guard
    frames.append(compose_skill_frame(
        assets, is_back, body_dx=1, body_dy=0, lean_x=0,
        lance_key="lance_idle", lance_off=(10, -2), shield_off=(-6, 1)))
    frames.append(compose_skill_frame(
        assets, is_back, body_dx=0, body_dy=0, lean_x=0,
        lance_key="lance_idle", lance_off=(10, -2)))
    return frames


def anim_1_2_flame_claw(assets, is_back) -> list[Image.Image]:
    """[1-2] 화염 할퀴기 (6F, 12fps): 상단→하단 맹렬한 용염 창 휩쓸기! (창끝 밀착 초승달 화염 스미어)"""
    frames = []
    # F0: High-rear cocked lance windup with ignition ember
    fg0 = new_buf()
    g0 = get_lance_world_geom(assets, "lance_windup_glow", -2, 0, (-4, -7), is_back)
    draw_sparkle(fg0, int(g0["tx"]), int(g0["ty"]), r=2, core=FLAME_W, edge=FLAME_O)
    frames.append(compose_skill_frame(
        assets, is_back, body_dx=-2, body_dy=0, lean_x=-1, squash_y=1,
        lance_key="lance_windup_glow", lance_off=(-4, -7), lance_front=not is_back,
        shield_off=(-6, 1), fg_vfx=fg0))

    # F1: Mid-sweep horizontal cleave with fiery crescent anchored EXACTLY to lance tip!
    sm1, fg1 = new_buf(), new_buf()
    g1 = get_lance_world_geom(assets, "lance_horiz_glow", 1, -1, (9, -2), is_back)
    draw_lance_smear(sm1, g1, tail_ang_deg=-125, width_ratio=0.58)
    draw_sparkle(fg1, int(g1["tx"]), int(g1["ty"]), r=3, core=SHINE, edge=FLAME_Y)
    frames.append(compose_skill_frame(
        assets, is_back, body_dx=1, body_dy=-1, lean_x=2, cape_flare=2, walk_pose="walk0",
        lance_key="lance_horiz_glow", lance_off=(9, -2), lance_front=True,
        shield_off=(-7, 1), smear_vfx=sm1, fg_vfx=fg1))

    # F2: Peak downward claw rip! Wide glowing vermilion-gold sweep anchored to lance_slam tip!
    bg2, sm2, fg2 = new_buf(), new_buf(), new_buf()
    draw_dust_puff(bg2, 22, 46, r=2, fade=0.8)
    g2 = get_lance_world_geom(assets, "lance_slam_glow", 2, 0, (10, 2), is_back)
    draw_lance_smear(sm2, g2, tail_ang_deg=-92, width_ratio=0.62, extra_reach=1.5)
    # 3 crisp dragon-claw spark streaks right at the tip arc
    for oy in (-4, 0, 4):
        line_px(fg2, int(g2["tx"]) - 4, int(g2["ty"]) + oy - 2, int(g2["tx"]) + 2, int(g2["ty"]) + oy + 1, FLAME_W if oy == 0 else FLAME_Y, 1)
    frames.append(compose_skill_frame(
        assets, is_back, body_dx=2, body_dy=0, lean_x=2, squash_y=1, cape_flare=2, walk_pose="walk2",
        lance_key="lance_slam_glow", lance_off=(10, 2), lance_front=True,
        shield_off=(-8, 1), bg_vfx=bg2, smear_vfx=sm2, fg_vfx=fg2))

    # F3: Fading fiery ribbon trailing cleanly to lance_slam tip
    sm3 = new_buf()
    g3 = get_lance_world_geom(assets, "lance_slam", 2, 0, (9, 2), is_back)
    draw_lance_smear(sm3, g3, tail_ang_deg=-35, width_ratio=0.40, fade_mode=True)
    frames.append(compose_skill_frame(
        assets, is_back, body_dx=2, body_dy=0, lean_x=1, cape_flare=1,
        lance_key="lance_slam", lance_off=(9, 2), lance_front=True,
        shield_off=(-7, 1), smear_vfx=sm3))

    # F4-F5: Recovery
    frames.append(compose_skill_frame(
        assets, is_back, body_dx=2, body_dy=0, lean_x=0,
        lance_key="lance_idle", lance_off=(10, -2), shield_off=(-6, 1)))
    frames.append(compose_skill_frame(
        assets, is_back, body_dx=0, body_dy=0, lean_x=0,
        lance_key="lance_idle", lance_off=(10, -2)))
    return frames


def anim_1_3_dragonvein_reload(assets, is_back) -> list[Image.Image]:
    """[1-3] 용맥 장전 (7F, 11fps): 강타 피니시 후 랜스 약실 개방·용맥 장전! (타겟 폭발 VFX 분리)"""
    frames = []
    # F0: Overhead rise preparing dragonvein slam
    fg0 = new_buf()
    g0 = get_lance_world_geom(assets, "lance_up_glow", -1, -2, (5, -13), is_back)
    draw_sparkle(fg0, int(g0["tx"]), int(g0["ty"]), r=3, core=SHINE, edge=FLAME_Y)
    frames.append(compose_skill_frame(
        assets, is_back, body_dx=-1, body_dy=-2, lean_x=-1,
        lance_key="lance_up_glow", lance_off=(5, -13), lance_front=True,
        shield_off=(-6, 0), fg_vfx=fg0))

    # F1: Heavy plunging strike down-forward with tip-anchored flame crescent
    sm1 = new_buf()
    g1 = get_lance_world_geom(assets, "lance_slam_glow", 1, 0, (9, 2), is_back)
    draw_lance_smear(sm1, g1, tail_ang_deg=-105, width_ratio=0.62, extra_reach=1.5)
    frames.append(compose_skill_frame(
        assets, is_back, body_dx=1, body_dy=0, lean_x=2, squash_y=1, cape_flare=2, walk_pose="walk0",
        lance_key="lance_slam_glow", lance_off=(9, 2), lance_front=True,
        shield_off=(-7, 1), smear_vfx=sm1))

    # F2: Impact frame (triggers separated vfx_01_dragonvein_burst at target_hitbox_closest!) + unclipped muzzle spark
    bg2, fg2 = new_buf(), new_buf()
    draw_dust_puff(bg2, 23, 47, r=2, fade=0.85)
    g2 = get_lance_world_geom(assets, "lance_slam_glow", 1, 1, (9, 2), is_back)
    draw_muzzle_blast(fg2, g2, length=9.0, spread_deg=26.0)
    frames.append(compose_skill_frame(
        assets, is_back, body_dx=1, body_dy=1, lean_x=2, squash_y=1, cape_flare=2, tint_flame=0.22,
        lance_key="lance_slam_glow", lance_off=(9, 2), lance_front=True,
        shield_off=(-8, 1), bg_vfx=bg2, fg_vfx=fg2))

    # F3: Snap back & crack breech open! Cooling steam + glowing dragonvein shell chamber!
    fg3 = new_buf()
    draw_dust_puff(fg3, 38, 36, r=3, fade=0.9, steam=True)
    draw_sparkle(fg3, 39, 39, r=3, core=SHINE, edge=FLAME_Y)
    draw_sparkle(fg3, 34, 32, r=2, core=CYAN_W, edge=CYAN_L)
    frames.append(compose_skill_frame(
        assets, is_back, body_dx=2, body_dy=-1, lean_x=-1, tint_flame=0.18,
        lance_key="lance_breech", lance_off=(9, -3), lance_front=True,
        shield_key="shield_default", shield_off=(-6, 1), fg_vfx=fg3))

    # F4: Chamber locks shut with crisp golden-cyan reload flash! (탄창 +1 / 냉각!)
    bg4, fg4 = new_buf(), new_buf()
    draw_ground_ring(bg4, 34, 47, 12, 4, col=GOLD, hi=FLAME_W)
    draw_sparkle(fg4, 41, 38, r=4, core=SHINE, edge=GOLD_L)
    draw_dust_puff(fg4, 42, 33, r=2, fade=0.7, steam=True)
    frames.append(compose_skill_frame(
        assets, is_back, body_dx=1, body_dy=0, lean_x=0, tint_flame=0.12,
        lance_key="lance_idle", lance_off=(10, -3), lance_front=True,
        shield_off=(-6, 1), bg_vfx=bg4, fg_vfx=fg4))

    # F5-F6: Settle into ready stance
    fg5 = new_buf()
    draw_sparkle(fg5, 45, 34, r=2, core=GOLD_L, edge=FLAME_O)
    frames.append(compose_skill_frame(
        assets, is_back, body_dx=0, body_dy=0, lance_key="lance_idle", lance_off=(10, -2), fg_vfx=fg5))
    frames.append(compose_skill_frame(
        assets, is_back, body_dx=0, body_dy=0, lance_key="lance_idle", lance_off=(10, -2)))
    return frames


def anim_2_scatter_combo(assets, is_back) -> list[Image.Image]:
    """[2 기본] 산탄 연격 (7F, 11fps): 영거리 분사 → 용미 후려치기 → 산탄 폭발 (타겟 산탄 폭발 VFX 분리!)"""
    frames = []
    # F0: Brace shield & aim conical lance forward at point-blank range
    fg0 = new_buf()
    g0 = get_lance_world_geom(assets, "lance_horiz_glow", 1, 1, (11, -1), is_back)
    draw_sparkle(fg0, int(g0["tx"]), int(g0["ty"]), r=2, core=FLAME_W, edge=FLAME_O)
    frames.append(compose_skill_frame(
        assets, is_back, body_dx=1, body_dy=1, lean_x=1, squash_y=1,
        lance_key="lance_horiz_glow", lance_off=(11, -1), lance_front=True,
        shield_key="shield_bash", shield_off=(-4, 1), fg_vfx=fg0))

    # F1: Point-blank muzzle blast (영거리 분사) + heavy kickback! (unclipped muzzle flare)
    bg1, fg1 = new_buf(), new_buf()
    draw_dust_puff(bg1, 19, 46, r=3, fade=0.9)
    g1 = get_lance_world_geom(assets, "lance_horiz_glow", -4, 0, (8, -1), is_back)
    draw_muzzle_blast(fg1, g1, length=13.0, spread_deg=38.0)
    frames.append(compose_skill_frame(
        assets, is_back, body_dx=-4, body_dy=0, lean_x=-2, cape_flare=2, tint_flame=0.25,
        lance_key="lance_horiz_glow", lance_off=(8, -1), lance_front=True,
        shield_key="shield_bash", shield_off=(-6, 1), bg_vfx=bg1, fg_vfx=fg1))

    # F2: Dragon-tail wide sweep (용미 후려치기) with tip-anchored sweep arc
    sm2 = new_buf()
    g2 = get_lance_world_geom(assets, "lance_slam_glow", 1, 0, (10, 1), is_back)
    draw_lance_smear(sm2, g2, tail_ang_deg=-115, width_ratio=0.58)
    frames.append(compose_skill_frame(
        assets, is_back, body_dx=1, body_dy=0, lean_x=2, cape_flare=2, walk_pose="walk0",
        lance_key="lance_slam_glow", lance_off=(10, 1), lance_front=True,
        shield_off=(-7, 1), smear_vfx=sm2))

    # F3: PEAK Scatter Detonation! (triggers separated vfx_02_scatter_blast at target_hitbox_closest!)
    bg3, fg3 = new_buf(), new_buf()
    draw_dust_puff(bg3, 18, 47, r=3, fade=0.95)
    draw_ground_ring(bg3, 28, 47, 13, 4, col=FLAME_O, hi=FLAME_Y)
    g3 = get_lance_world_geom(assets, "lance_horiz_glow", -4, 0, (8, -2), is_back)
    draw_muzzle_blast(fg3, g3, length=14.0, spread_deg=44.0)
    frames.append(compose_skill_frame(
        assets, is_back, body_dx=-4, body_dy=0, lean_x=-2, squash_y=1, cape_flare=2, tint_flame=0.32,
        lance_key="lance_horiz_glow", lance_off=(8, -2), lance_front=True,
        shield_key="shield_guard", shield_off=(-6, 1), bg_vfx=bg3, fg_vfx=fg3))

    # F4: Heavy recoil venting smoke from barrel tip
    fg4 = new_buf()
    g4 = get_lance_world_geom(assets, "lance_horiz", -2, 1, (9, -1), is_back)
    draw_dust_puff(fg4, int(g4["tx"]) + 2, int(g4["ty"]) - 2, r=3, fade=0.75, steam=True)
    frames.append(compose_skill_frame(
        assets, is_back, body_dx=-2, body_dy=1, lean_x=-1, squash_y=1,
        lance_key="lance_horiz", lance_off=(9, -1), shield_off=(-6, 1), fg_vfx=fg4))

    # F5-F6: Recovery
    frames.append(compose_skill_frame(
        assets, is_back, body_dx=0, body_dy=0, lance_key="lance_idle", lance_off=(10, -2)))
    frames.append(compose_skill_frame(
        assets, is_back, body_dx=0, body_dy=0, lance_key="lance_idle", lance_off=(10, -2)))
    return frames


def anim_2_pierce_combo(assets, is_back) -> list[Image.Image]:
    """[2 교체] 관통 연격 (7F, 12fps): 용아 직격 → 압축 분사 → 관통 작렬 (중거리 관통 탄환 투사체 VFX 분리!)"""
    frames = []
    # F0: Step back into sniper-jousting stance, shield braced tight
    fg0 = new_buf()
    g0 = get_lance_world_geom(assets, "lance_horiz", -2, 1, (8, -1), is_back)
    draw_sparkle(fg0, int(g0["tx"]), int(g0["ty"]), r=2, core=FLAME_W, edge=GOLD_L)
    frames.append(compose_skill_frame(
        assets, is_back, body_dx=-2, body_dy=1, lean_x=-1, squash_y=1,
        lance_key="lance_horiz", lance_off=(8, -1), lance_front=True,
        shield_key="shield_guard", shield_off=(-5, 1), fg_vfx=fg0))

    # F1: Compression charge along conical lance tip! Converging fiery gold rings
    fg1 = new_buf()
    g1 = get_lance_world_geom(assets, "lance_horiz_glow", -1, 1, (9, -1), is_back)
    tx, ty = int(g1["tx"]), int(g1["ty"])
    draw_sparkle(fg1, tx, ty, r=4, core=SHINE, edge=FLAME_Y)
    line_px(fg1, tx - 3, ty - 5, tx, ty, FLAME_O, 1)
    line_px(fg1, tx - 3, ty + 5, tx, ty, FLAME_O, 1)
    frames.append(compose_skill_frame(
        assets, is_back, body_dx=-1, body_dy=1, lean_x=0, squash_y=1, tint_flame=0.20,
        lance_key="lance_horiz_glow", lance_off=(9, -1), lance_front=True,
        shield_key="shield_guard", shield_off=(-5, 1), fg_vfx=fg1))

    # F2: Forward compression lock
    sm2, fg2 = new_buf(), new_buf()
    g2 = get_lance_world_geom(assets, "lance_horiz_glow", 0, 0, (9, -1), is_back)
    draw_lance_thrust_cone(sm2, g2, ahead=8.0, back_wrap=7.0, half_w=3.2)
    draw_sparkle(fg2, int(g2["tx"]), int(g2["ty"]), r=3, core=SHINE, edge=FLAME_W)
    frames.append(compose_skill_frame(
        assets, is_back, body_dx=0, body_dy=0, lean_x=2, cape_flare=1,
        lance_key="lance_horiz_glow", lance_off=(9, -1), lance_front=True,
        shield_off=(-7, 1), smear_vfx=sm2, fg_vfx=fg2))

    # F3: PEAK Piercing Shell Launch! (triggers separated projectile vfx_03_pierce_lance_bolt!)
    bg3, sm3, fg3 = new_buf(), new_buf(), new_buf()
    draw_dust_puff(bg3, 18, 47, r=2, fade=0.9)
    g3 = get_lance_world_geom(assets, "lance_horiz_glow", -4, 0, (8, -1), is_back)
    draw_muzzle_blast(fg3, g3, length=14.0, spread_deg=15.0, core=SHINE, mid=FLAME_W, tail=FLAME_Y, outer=FLAME_O)
    draw_lance_thrust_cone(sm3, g3, ahead=13.0, back_wrap=6.0, half_w=2.8)
    frames.append(compose_skill_frame(
        assets, is_back, body_dx=-4, body_dy=0, lean_x=-1, cape_flare=2, tint_flame=0.28,
        lance_key="lance_horiz_glow", lance_off=(8, -1), lance_front=True,
        shield_key="shield_guard", shield_off=(-7, 1), bg_vfx=bg3, smear_vfx=sm3, fg_vfx=fg3))

    # F4: Sharp recoil + concentric muzzle pressure ring
    fg4 = new_buf()
    g4 = get_lance_world_geom(assets, "lance_horiz", -1, 0, (10, -1), is_back)
    draw_dust_puff(fg4, int(g4["tx"]) + 2, int(g4["ty"]), r=2, fade=0.75, steam=True)
    frames.append(compose_skill_frame(
        assets, is_back, body_dx=-1, body_dy=0, lean_x=-1,
        lance_key="lance_horiz", lance_off=(10, -1), shield_off=(-6, 1), fg_vfx=fg4))

    # F5-F6: Recovery
    frames.append(compose_skill_frame(
        assets, is_back, body_dx=0, body_dy=0, lance_key="lance_idle", lance_off=(10, -2)))
    frames.append(compose_skill_frame(
        assets, is_back, body_dx=0, body_dy=0, lance_key="lance_idle", lance_off=(10, -2)))
    return frames


def anim_2_shatter_combo(assets, is_back) -> list[Image.Image]:
    """[2 교체] 파쇄 연격 (7F, 10fps): 용골 후려치기 → 지축 격파 → 화룡 파쇄 (고무력화 균열 VFX 분리!)"""
    frames = []
    # F0: Heavy crouch gathering upward momentum
    frames.append(compose_skill_frame(
        assets, is_back, body_dx=-2, body_dy=1, lean_x=-1, squash_y=2,
        lance_key="lance_windup", lance_off=(-4, -5), shield_off=(-6, 1)))

    # F1: Vaulting overhead raise! Glowing conical lance held high!
    fg1 = new_buf()
    g1 = get_lance_world_geom(assets, "lance_up_glow", 1, -4, (6, -14), is_back)
    draw_sparkle(fg1, int(g1["tx"]), int(g1["ty"]), r=4, core=SHINE, edge=FLAME_Y)
    frames.append(compose_skill_frame(
        assets, is_back, body_dx=1, body_dy=-4, lean_x=0, cape_flare=2, tint_flame=0.22,
        lance_key="lance_up_glow", lance_off=(6, -14), lance_front=True,
        shield_off=(-6, -1), fg_vfx=fg1))

    # F2: Crushing downward descent with massive fiery overhead smear!
    sm2 = new_buf()
    g2 = get_lance_world_geom(assets, "lance_slam_glow", 2, -1, (10, 1), is_back)
    draw_lance_smear(sm2, g2, tail_ang_deg=-118, width_ratio=0.66, extra_reach=2.0)
    frames.append(compose_skill_frame(
        assets, is_back, body_dx=2, body_dy=-1, lean_x=2, cape_flare=2, walk_pose="walk0",
        lance_key="lance_slam_glow", lance_off=(10, 1), lance_front=True,
        shield_off=(-7, 0), smear_vfx=sm2))

    # F3: PEAK Earth-Shattering Impact! (triggers separated vfx_04_shatter_fissure at target_hitbox_closest!)
    bg3, fg3 = new_buf(), new_buf()
    draw_dust_puff(bg3, 20, 47, r=3, fade=0.95)
    draw_dust_puff(bg3, 44, 47, r=3, fade=0.95)
    draw_ground_ring(bg3, 36, 47, 15, 5, col=FLAME_R, hi=FLAME_Y)
    g3 = get_lance_world_geom(assets, "lance_slam_glow", 2, 1, (10, 3), is_back)
    draw_sparkle(fg3, int(g3["tx"]), int(g3["ty"]), r=4, core=SHINE, edge=FLAME_O)
    frames.append(compose_skill_frame(
        assets, is_back, body_dx=2, body_dy=1, lean_x=2, squash_y=2, cape_flare=2, tint_flame=0.30,
        lance_key="lance_slam_glow", lance_off=(10, 3), lance_front=True,
        shield_key="shield_bash", shield_off=(-6, 2), bg_vfx=bg3, fg_vfx=fg3))

    # F4: Heavy planted hold with rising embers
    bg4, fg4 = new_buf(), new_buf()
    draw_dust_puff(bg4, 20, 46, r=2, fade=0.65)
    put(fg4, 48, 40, FLAME_Y); put(fg4, 52, 36, FLAME_O); put(fg4, 44, 38, FLAME_R)
    frames.append(compose_skill_frame(
        assets, is_back, body_dx=4, body_dy=1, lean_x=1, squash_y=1,
        lance_key="lance_slam", lance_off=(12, 3), shield_off=(-6, 1), bg_vfx=bg4, fg_vfx=fg4))

    # F5-F6: Heave back to ready guard
    frames.append(compose_skill_frame(
        assets, is_back, body_dx=2, body_dy=0, lance_key="lance_idle", lance_off=(10, -2)))
    frames.append(compose_skill_frame(
        assets, is_back, body_dx=0, body_dy=0, lance_key="lance_idle", lance_off=(10, -2)))
    return frames


def anim_3_emergency_reload(assets, is_back) -> list[Image.Image]:
    """[3 기본] 긴급 장전 (6F, 12fps): 즉발 약실 개방·용염 탄환 1발 급속 장전! (자체 동작)"""
    frames = []
    # F0: Snap shield in tight, pull lance inward to chest
    frames.append(compose_skill_frame(
        assets, is_back, body_dx=-1, body_dy=1, lean_x=-1, squash_y=1,
        lance_key="lance_idle", lance_off=(7, -1), shield_key="shield_guard", shield_off=(-5, 1)))

    # F1: Crack breech wide open with billowing white steam & glowing shell slot!
    fg1 = new_buf()
    draw_dust_puff(fg1, 37, 35, r=3, fade=0.95, steam=True)
    draw_sparkle(fg1, 39, 39, r=3, core=SHINE, edge=FLAME_Y)
    frames.append(compose_skill_frame(
        assets, is_back, body_dx=0, body_dy=-1, lean_x=0, tint_flame=0.16,
        lance_key="lance_breech", lance_off=(9, -3), lance_front=True,
        shield_key="shield_guard", shield_off=(-5, 1), fg_vfx=fg1))

    # F2: PEAK Shell Lock-In! Crisp concentric gold-flame reload flash ring around chamber!
    bg2, fg2 = new_buf(), new_buf()
    draw_ground_ring(bg2, 32, 47, 13, 4, col=GOLD, hi=FLAME_W)
    draw_ground_ring(fg2, 40, 38, 7, 7, col=FLAME_O, hi=FLAME_W)
    draw_sparkle(fg2, 40, 38, r=4, core=SHINE, edge=FLAME_Y)
    draw_dust_puff(fg2, 35, 30, r=2, fade=0.8, steam=True)
    frames.append(compose_skill_frame(
        assets, is_back, body_dx=0, body_dy=-1, lean_x=1, tint_flame=0.25,
        lance_key="lance_breech", lance_off=(9, -4), lance_front=True,
        shield_key="shield_guard", shield_off=(-6, 1), bg_vfx=bg2, fg_vfx=fg2))

    # F3: Snap barrel shut upright — gleaming white-gold chamber ready!
    fg3 = new_buf()
    g3 = get_lance_world_geom(assets, "lance_up_glow", 1, 0, (9, -10), is_back)
    draw_sparkle(fg3, int(g3["tx"]), int(g3["ty"]), r=3, core=SHINE, edge=GOLD_L)
    frames.append(compose_skill_frame(
        assets, is_back, body_dx=1, body_dy=0, lean_x=0, tint_flame=0.14,
        lance_key="lance_up_glow", lance_off=(9, -10), lance_front=True,
        shield_off=(-6, 1), fg_vfx=fg3))

    # F4-F5: Crisp drop into combat jousting stance
    frames.append(compose_skill_frame(
        assets, is_back, body_dx=0, body_dy=0, lance_key="lance_idle", lance_off=(10, -2)))
    frames.append(compose_skill_frame(
        assets, is_back, body_dx=0, body_dy=0, lance_key="lance_idle", lance_off=(10, -2)))
    return frames


def anim_3_wyrmstake_cannon(assets, is_back) -> list[Image.Image]:
    """[3 교체] 용격포 사출 (7F, 11fps): 보조 용염 말뚝 사출! (투사체·관통 폭발 VFX 분리!)"""
    frames = []
    # F0: Plant shield anchor & draw lance back to prime Wyrmstake pile-driver
    fg0 = new_buf()
    g0 = get_lance_world_geom(assets, "lance_horiz_glow", -2, 1, (6, 0), is_back)
    draw_sparkle(fg0, int(g0["tx"]), int(g0["ty"]), r=3, core=FLAME_W, edge=FLAME_R)
    frames.append(compose_skill_frame(
        assets, is_back, body_dx=-2, body_dy=1, lean_x=-1, squash_y=1,
        lance_key="lance_horiz_glow", lance_off=(6, 0), lance_front=True,
        shield_key="shield_guard", shield_off=(-4, 1), fg_vfx=fg0))

    # F1: Superheating spiral around barrel tip
    fg1 = new_buf()
    g1 = get_lance_world_geom(assets, "lance_horiz_glow", -1, 1, (8, -1), is_back)
    draw_ground_ring(fg1, int(g1["tx"]), int(g1["ty"]), 4, 6, col=FLAME_R, hi=FLAME_W)
    frames.append(compose_skill_frame(
        assets, is_back, body_dx=-1, body_dy=1, lean_x=0, squash_y=1, tint_flame=0.22,
        lance_key="lance_horiz_glow", lance_off=(8, -1), lance_front=True,
        shield_key="shield_guard", shield_off=(-4, 1), fg_vfx=fg1))

    # F2: Thrust forward locking onto target
    sm2 = new_buf()
    g2 = get_lance_world_geom(assets, "lance_horiz_glow", 1, 0, (10, -1), is_back)
    draw_lance_thrust_cone(sm2, g2, ahead=8.0, back_wrap=6.0, half_w=3.4)
    frames.append(compose_skill_frame(
        assets, is_back, body_dx=1, body_dy=0, lean_x=2, cape_flare=2, walk_pose="walk0",
        lance_key="lance_horiz_glow", lance_off=(10, -1), lance_front=True,
        shield_key="shield_bash", shield_off=(-6, 1), smear_vfx=sm2))

    # F3: PEAK Wyrmstake Ejection! (triggers separated projectile vfx_05_wyrmstake_spike!)
    bg3, fg3 = new_buf(), new_buf()
    draw_dust_puff(bg3, 17, 47, r=3, fade=0.95)
    draw_ground_ring(bg3, 28, 47, 14, 4, col=FLAME_O, hi=FLAME_Y)
    g3 = get_lance_world_geom(assets, "lance_horiz_glow", -4, 0, (8, -1), is_back)
    draw_muzzle_blast(fg3, g3, length=14.0, spread_deg=32.0)
    frames.append(compose_skill_frame(
        assets, is_back, body_dx=-4, body_dy=0, lean_x=-2, squash_y=1, cape_flare=2, tint_flame=0.35,
        lance_key="lance_horiz_glow", lance_off=(8, -1), lance_front=True,
        shield_key="shield_guard", shield_off=(-6, 1), bg_vfx=bg3, fg_vfx=fg3))

    # F4: Heavy kickback recoil + barrel steam
    fg4 = new_buf()
    g4 = get_lance_world_geom(assets, "lance_horiz", -2, 1, (8, -1), is_back)
    draw_dust_puff(fg4, int(g4["tx"]) + 2, int(g4["ty"]) - 2, r=3, fade=0.8, steam=True)
    frames.append(compose_skill_frame(
        assets, is_back, body_dx=-2, body_dy=1, lean_x=-1, squash_y=1,
        lance_key="lance_horiz", lance_off=(8, -1), shield_off=(-6, 1), fg_vfx=fg4))

    # F5-F6: Recovery
    frames.append(compose_skill_frame(
        assets, is_back, body_dx=0, body_dy=0, lance_key="lance_idle", lance_off=(10, -2)))
    frames.append(compose_skill_frame(
        assets, is_back, body_dx=0, body_dy=0, lance_key="lance_idle", lance_off=(10, -2)))
    return frames


def anim_3_scale_release(assets, is_back) -> list[Image.Image]:
    """[3 교체] 비늘 방출 (6F, 10fps): 자신 + 지정 아군 화룡 비늘 보호막 전개! (아군/타겟 비늘 문양 VFX 분리)"""
    frames = []
    # F0: Gather shield inward, raising lance
    frames.append(compose_skill_frame(
        assets, is_back, body_dx=0, body_dy=1, squash_y=1,
        lance_key="lance_up", lance_off=(9, -8), lance_front=True,
        shield_key="shield_guard", shield_off=(-4, 0)))

    # F1: Thrust shield & salute lance upward as amber dragon-scales detach!
    bg1, fg1 = new_buf(), new_buf()
    draw_ground_ring(bg1, 32, 47, 13, 4, col=FLAME_O, hi=FLAME_Y)
    for px, py in [(22, 34), (42, 32), (26, 26), (38, 28)]:
        rect(fg1, px - 1, py - 1, px + 2, py + 2, FLAME_Y)
        put(fg1, px, py, FLAME_W)
    frames.append(compose_skill_frame(
        assets, is_back, body_dx=0, body_dy=-1, tint_flame=0.22,
        lance_key="lance_up_glow", lance_off=(9, -12), lance_front=True,
        shield_key="shield_guard", shield_off=(-6, -1), bg_vfx=bg1, fg_vfx=fg1))

    # F2: PEAK Scale Release! (triggers separated vfx_06_scale_ward at target/ally!)
    bg2, fg2 = new_buf(), new_buf()
    draw_ground_ring(bg2, 32, 47, 17, 6, col=FLAME_O, hi=FLAME_W, fill_rgba=(248, 162, 64, 48))
    draw_scale_dome(fg2, 32, 38, 14, 13, rim_hi=FLAME_W, rim=FLAME_Y, accent=FLAME_O, fill=(248, 164, 58, 46))
    for px, py in [(16, 36), (48, 36), (22, 24), (42, 24)]:
        draw_sparkle(fg2, px, py, r=2, core=SHINE, edge=FLAME_Y)
    frames.append(compose_skill_frame(
        assets, is_back, body_dx=0, body_dy=-1, tint_flame=0.28,
        lance_key="lance_up_glow", lance_off=(10, -13), lance_front=True,
        shield_key="shield_guard", shield_off=(-7, -1), bg_vfx=bg2, fg_vfx=fg2))

    # F3: Orbiting golden scales settling onto self
    bg3, fg3 = new_buf(), new_buf()
    draw_ground_ring(bg3, 32, 47, 15, 5, col=GOLD, hi=FLAME_Y)
    draw_scale_dome(fg3, 32, 38, 13, 12, rim_hi=FLAME_Y, rim=GOLD, accent=FLAME_O, fill=(248, 164, 58, 28))
    frames.append(compose_skill_frame(
        assets, is_back, body_dx=0, body_dy=0, tint_flame=0.14,
        lance_key="lance_up", lance_off=(9, -10), lance_front=True,
        shield_key="shield_guard", shield_off=(-6, 0), bg_vfx=bg3, fg_vfx=fg3))

    # F4-F5: Recovery
    frames.append(compose_skill_frame(
        assets, is_back, body_dx=0, body_dy=0, lance_key="lance_idle", lance_off=(10, -2)))
    frames.append(compose_skill_frame(
        assets, is_back, body_dx=0, body_dy=0, lance_key="lance_idle", lance_off=(10, -2)))
    return frames


def anim_4_dragons_reverse_scale(assets, is_back) -> list[Image.Image]:
    """[4 카운터] 용의 역린 (6F, 13fps): 근거리 전방 용염 카운터! 방패 인터셉트 + 창끝 청백·용염 역린 섬광!"""
    frames = []
    # F0: Snap Proposal-1 shield tightly forward with sapphire-white parry glint
    fg0 = new_buf()
    draw_sparkle(fg0, 34, 38, r=3, core=CYAN_W, edge=BLUE_L)
    frames.append(compose_skill_frame(
        assets, is_back, body_dx=-1, body_dy=1, lean_x=-1, squash_y=1,
        lance_key="lance_horiz", lance_off=(7, 0), lance_front=True,
        shield_key="shield_counter", shield_off=(1, 1), shield_front=not is_back, fg_vfx=fg0))

    # F1: PEAK Reverse-Scale Counter Blast! Shield slam + sapphire-gold point-blank counter blast at lance tip!
    bg1, fg1 = new_buf(), new_buf()
    draw_dust_puff(bg1, 19, 47, r=3, fade=0.9)
    draw_ground_ring(bg1, 30, 47, 15, 5, col=BLUE_L, hi=CYAN_W)
    g1 = get_lance_world_geom(assets, "lance_horiz_glow", -2, 0, (8, -1), is_back)
    draw_muzzle_blast(fg1, g1, length=13.0, spread_deg=42.0, core=CYAN_W, mid=FLAME_W, tail=BLUE_L, outer=FLAME_O)
    draw_sparkle(fg1, int(g1["tx"]) + 3, int(g1["ty"]), r=4, core=SHINE, edge=CYAN_L)
    frames.append(compose_skill_frame(
        assets, is_back, body_dx=-2, body_dy=0, lean_x=2, cape_flare=2, tint_cyan=0.30,
        lance_key="lance_horiz_glow", lance_off=(8, -1), lance_front=True,
        shield_key="shield_bash", shield_off=(3, 0), shield_front=not is_back, bg_vfx=bg1, fg_vfx=fg1))

    # F2: Counter shockwave flash & crisp parry cross
    bg2, fg2 = new_buf(), new_buf()
    draw_ground_ring(bg2, 31, 47, 18, 6, col=BLUE, hi=CYAN_L)
    g2 = get_lance_world_geom(assets, "lance_horiz_glow", -1, 0, (8, -1), is_back)
    draw_muzzle_blast(fg2, g2, length=11.0, spread_deg=34.0, core=SHINE, mid=CYAN_L, tail=FLAME_Y, outer=FLAME_R, ring=False)
    frames.append(compose_skill_frame(
        assets, is_back, body_dx=-1, body_dy=0, lean_x=1, cape_flare=1, tint_cyan=0.18,
        lance_key="lance_horiz_glow", lance_off=(8, -1), lance_front=True,
        shield_key="shield_counter", shield_off=(2, 0), shield_front=not is_back, bg_vfx=bg2, fg_vfx=fg2))

    # F3: Steady counter guard hold
    fg3 = new_buf()
    draw_sparkle(fg3, 46, 38, r=2, core=CYAN_W, edge=BLUE_L)
    frames.append(compose_skill_frame(
        assets, is_back, body_dx=1, body_dy=0, lean_x=0,
        lance_key="lance_horiz", lance_off=(10, -1), shield_key="shield_counter", shield_off=(-2, 1), fg_vfx=fg3))

    # F4-F5: Recovery
    frames.append(compose_skill_frame(
        assets, is_back, body_dx=0, body_dy=0, lance_key="lance_idle", lance_off=(10, -2)))
    frames.append(compose_skill_frame(
        assets, is_back, body_dx=0, body_dy=0, lance_key="lance_idle", lance_off=(10, -2)))
    return frames


def anim_Q_wyrm_scale_armor(assets, is_back) -> list[Image.Image]:
    """[Q 개인 방어] 화룡의 비늘 갑주 (6F, 10fps): 시안1 방패 방어 자세 + 화룡 비늘 장갑 돔 전개!"""
    frames = []
    # F0: Plant boots & bring Proposal-1 shield forward
    frames.append(compose_skill_frame(
        assets, is_back, body_dx=0, body_dy=1, squash_y=1,
        lance_key="lance_idle", lance_off=(8, -1), shield_key="shield_guard", shield_off=(-3, 1)))

    # F1: Dragon-scale dome igniting from ground ring
    bg1, fg1 = new_buf(), new_buf()
    draw_ground_ring(bg1, 32, 47, 14, 5, col=FLAME_R, hi=FLAME_Y, fill_rgba=(224, 62, 46, 42))
    draw_scale_dome(fg1, 32, 38, 12, 12, rim_hi=FLAME_W, rim=FLAME_Y, accent=FLAME_O, fill=(248, 132, 44, 42))
    frames.append(compose_skill_frame(
        assets, is_back, body_dx=0, body_dy=1, squash_y=1, tint_flame=0.18,
        lance_key="lance_idle", lance_off=(9, -2), shield_key="shield_guard", shield_off=(-2, 1),
        bg_vfx=bg1, fg_vfx=fg1))

    # F2: PEAK Full Wyrm Scale Armor! Hexagonal fiery-gold dragon-scale fortress dome!
    bg2, fg2 = new_buf(), new_buf()
    draw_ground_ring(bg2, 32, 47, 17, 6, col=FLAME_O, hi=FLAME_W, fill_rgba=(248, 132, 44, 56))
    draw_scale_dome(fg2, 32, 37, 16, 15, rim_hi=FLAME_W, rim=FLAME_Y, accent=FLAME_R, fill=(248, 132, 44, 56))
    draw_sparkle(fg2, 20, 30, r=2, core=SHINE, edge=FLAME_Y)
    draw_sparkle(fg2, 44, 30, r=2, core=SHINE, edge=FLAME_Y)
    frames.append(compose_skill_frame(
        assets, is_back, body_dx=0, body_dy=1, squash_y=1, tint_flame=0.28,
        lance_key="lance_idle", lance_off=(10, -2), shield_key="shield_guard", shield_off=(-1, 1),
        bg_vfx=bg2, fg_vfx=fg2))

    # F3: Hold fortress armor glow
    bg3, fg3 = new_buf(), new_buf()
    draw_ground_ring(bg3, 32, 47, 16, 5, col=FLAME_O, hi=FLAME_Y)
    draw_scale_dome(fg3, 32, 37, 15, 14, rim_hi=FLAME_Y, rim=FLAME_O, accent=FLAME_R, fill=(248, 132, 44, 34))
    frames.append(compose_skill_frame(
        assets, is_back, body_dx=0, body_dy=1, squash_y=1, tint_flame=0.16,
        lance_key="lance_idle", lance_off=(10, -2), shield_key="shield_guard", shield_off=(-2, 1),
        bg_vfx=bg3, fg_vfx=fg3))

    # F4-F5: Settle back while armor persists
    bg4 = new_buf()
    draw_ground_ring(bg4, 32, 47, 13, 4, col=GOLD, hi=FLAME_Y)
    frames.append(compose_skill_frame(
        assets, is_back, body_dx=0, body_dy=0, lance_key="lance_idle", lance_off=(10, -2),
        shield_key="shield_default", bg_vfx=bg4))
    frames.append(compose_skill_frame(
        assets, is_back, body_dx=0, body_dy=0, lance_key="lance_idle", lance_off=(10, -2)))
    return frames


def anim_Space_flame_propulsion(assets, is_back) -> list[Image.Image]:
    """[Space 이동기] 화염 추진 (6F, 14fps): 랜스를 뒤로 겨눠 지상 화염 제트 추진! (공중 이동 없음)"""
    frames = []
    # F0: Crouch forward, angle lance backward as thruster nozzle, shield forward!
    fg0 = new_buf()
    g0 = get_lance_world_geom(assets, "lance_windup_glow", -2, 1, (-6, 0), is_back)
    draw_sparkle(fg0, int(g0["tx"]), int(g0["ty"]), r=2, core=FLAME_W, edge=FLAME_O)
    frames.append(compose_skill_frame(
        assets, is_back, body_dx=-2, body_dy=1, lean_x=1, squash_y=1,
        lance_key="lance_windup_glow", lance_off=(-6, 0), lance_front=True,
        shield_key="shield_bash", shield_off=(6, 1), shield_front=not is_back, fg_vfx=fg0))

    # F1: PEAK Jet Ignition! Huge dragonflame exhaust blasting directly backward from rear lance tip!
    bg1, fg1 = new_buf(), new_buf()
    draw_dust_puff(bg1, 18, 47, r=3, fade=0.95)
    g1 = get_lance_world_geom(assets, "lance_windup_glow", 4, 0, (-5, 0), is_back)
    draw_muzzle_blast(bg1, g1, length=18.0, spread_deg=26.0)
    for y in (36, 41, 45):
        line_px(bg1, 6, y, 24, y, FLAME_Y if y == 41 else FLAME_O, 1)
    frames.append(compose_skill_frame(
        assets, is_back, body_dx=4, body_dy=0, lean_x=2, cape_flare=2, walk_pose="walk0", tint_flame=0.22,
        lance_key="lance_windup_glow", lance_off=(-5, 0), lance_front=True,
        shield_key="shield_bash", shield_off=(7, 0), shield_front=not is_back,
        bg_vfx=bg1, fg_vfx=fg1, ghost_list=[(-4, 0, (255, 186, 88), 115), (-10, 0, (232, 92, 54), 70)]))

    # F2: High-speed grounded glide with twin warm afterimages & exhaust plume
    bg2 = new_buf()
    draw_dust_puff(bg2, 22, 47, r=2, fade=0.8)
    g2 = get_lance_world_geom(assets, "lance_windup_glow", 6, 0, (-5, 0), is_back)
    draw_muzzle_blast(bg2, g2, length=15.0, spread_deg=22.0)
    frames.append(compose_skill_frame(
        assets, is_back, body_dx=6, body_dy=0, lean_x=2, cape_flare=2, walk_pose="walk2", tint_flame=0.16,
        lance_key="lance_windup_glow", lance_off=(-5, 0), lance_front=True,
        shield_key="shield_bash", shield_off=(7, 0), shield_front=not is_back,
        bg_vfx=bg2, ghost_list=[(-1, 0, (255, 196, 102), 100), (-7, 0, (232, 92, 54), 55)]))

    # F3: Braking skid! Boots dig in, dust & steam puffs out!
    bg3 = new_buf()
    draw_dust_puff(bg3, 40, 47, r=3, fade=0.9)
    draw_dust_puff(bg3, 24, 46, r=2, fade=0.6, steam=True)
    frames.append(compose_skill_frame(
        assets, is_back, body_dx=3, body_dy=1, lean_x=-1, squash_y=1, cape_flare=1,
        lance_key="lance_idle", lance_off=(9, -2), shield_key="shield_guard", shield_off=(-4, 1), bg_vfx=bg3))

    # F4-F5: Crisp return to neutral combat stance
    frames.append(compose_skill_frame(
        assets, is_back, body_dx=1, body_dy=0, lance_key="lance_idle", lance_off=(10, -2)))
    frames.append(compose_skill_frame(
        assets, is_back, body_dx=0, body_dy=0, lance_key="lance_idle", lance_off=(10, -2)))
    return frames


def anim_R1_chain_shelling(assets, is_back) -> list[Image.Image]:
    """[R · 포격의 화신] 연쇄 포격 (8F, 12fps): 앞 2발 순서 연쇄 격발! (타겟 2연쇄 포격 폭발 VFX 분리!)"""
    frames = []
    # F0: Lock shield barricade & level glowing gunlance
    fg0 = new_buf()
    g0 = get_lance_world_geom(assets, "lance_horiz_glow", 0, 1, (10, -1), is_back)
    draw_sparkle(fg0, int(g0["tx"]), int(g0["ty"]), r=3, core=SHINE, edge=FLAME_Y)
    frames.append(compose_skill_frame(
        assets, is_back, body_dx=0, body_dy=1, lean_x=1, squash_y=1,
        lance_key="lance_horiz_glow", lance_off=(10, -1), lance_front=True,
        shield_key="shield_guard", shield_off=(-4, 1), fg_vfx=fg0))

    # F1: Chamber #1 primes bright gold (관통탄)
    fg1 = new_buf()
    g1 = get_lance_world_geom(assets, "lance_horiz_glow", 1, 1, (11, -1), is_back)
    draw_ground_ring(fg1, int(g1["tx"]), int(g1["ty"]), 3, 5, col=GOLD, hi=SHINE)
    frames.append(compose_skill_frame(
        assets, is_back, body_dx=1, body_dy=1, lean_x=1, squash_y=1, tint_flame=0.20,
        lance_key="lance_horiz_glow", lance_off=(11, -1), lance_front=True,
        shield_key="shield_guard", shield_off=(-4, 1), fg_vfx=fg1))

    # F2: SHOT 1! Piercing Gold Shell Blast! (triggers separated vfx_07_chain_shell_salvo!)
    bg2, fg2 = new_buf(), new_buf()
    draw_dust_puff(bg2, 18, 47, r=2, fade=0.9)
    g2 = get_lance_world_geom(assets, "lance_horiz_glow", -4, 0, (8, -1), is_back)
    draw_muzzle_blast(fg2, g2, length=13.0, spread_deg=24.0, core=SHINE, mid=GOLD_L, tail=FLAME_Y, outer=FLAME_O)
    frames.append(compose_skill_frame(
        assets, is_back, body_dx=-4, body_dy=0, lean_x=-1, cape_flare=2, tint_flame=0.28,
        lance_key="lance_horiz_glow", lance_off=(8, -1), lance_front=True,
        shield_key="shield_guard", shield_off=(-6, 1), bg_vfx=bg2, fg_vfx=fg2))

    # F3: Rapid cycle into Chamber #2!
    fg3 = new_buf()
    g3 = get_lance_world_geom(assets, "lance_horiz_glow", -2, 0, (9, -1), is_back)
    draw_sparkle(fg3, int(g3["tx"]), int(g3["ty"]), r=3, core=FLAME_W, edge=FLAME_R)
    frames.append(compose_skill_frame(
        assets, is_back, body_dx=-2, body_dy=0, lean_x=1, tint_flame=0.22,
        lance_key="lance_horiz_glow", lance_off=(9, -1), lance_front=True,
        shield_key="shield_guard", shield_off=(-5, 1), fg_vfx=fg3))

    # F4: PEAK SHOT 2! Heavy Crimson-Gold Shatter Shell Salvo + deep recoil (100% unclipped!)
    bg4, fg4 = new_buf(), new_buf()
    draw_dust_puff(bg4, 17, 47, r=3, fade=0.95)
    draw_ground_ring(bg4, 27, 47, 15, 5, col=FLAME_R, hi=FLAME_Y)
    g4 = get_lance_world_geom(assets, "lance_horiz_glow", -5, 0, (8, -2), is_back)
    draw_muzzle_blast(fg4, g4, length=15.0, spread_deg=40.0, core=FLAME_W, mid=FLAME_Y, tail=FLAME_O, outer=FLAME_R)
    frames.append(compose_skill_frame(
        assets, is_back, body_dx=-5, body_dy=0, lean_x=-2, squash_y=1, cape_flare=2, tint_flame=0.35,
        lance_key="lance_horiz_glow", lance_off=(8, -2), lance_front=True,
        shield_key="shield_guard", shield_off=(-6, 1), bg_vfx=bg4, fg_vfx=fg4))

    # F5: Twin steam wisps venting off hot barrel
    fg5 = new_buf()
    g5 = get_lance_world_geom(assets, "lance_horiz", -2, 1, (9, -1), is_back)
    draw_dust_puff(fg5, int(g5["tx"]) + 2, int(g5["ty"]) - 2, r=3, fade=0.8, steam=True)
    frames.append(compose_skill_frame(
        assets, is_back, body_dx=-2, body_dy=1, lean_x=-1, squash_y=1,
        lance_key="lance_horiz", lance_off=(9, -1), shield_off=(-6, 1), fg_vfx=fg5))

    # F6-F7: Recovery
    frames.append(compose_skill_frame(
        assets, is_back, body_dx=0, body_dy=0, lance_key="lance_idle", lance_off=(10, -2)))
    frames.append(compose_skill_frame(
        assets, is_back, body_dx=0, body_dy=0, lance_key="lance_idle", lance_off=(10, -2)))
    return frames


def anim_R2_twilight_dance(assets, is_back) -> list[Image.Image]:
    """[R · 홍련의 연속검] 황혼의 연무 (7F, 12fps): 홍련 용염 격발 연무 점화 & 창끝 선회 스미어!"""
    frames = []
    # F0: Flourish windup igniting scarlet embers
    fg0 = new_buf()
    g0 = get_lance_world_geom(assets, "lance_windup_glow", -1, 0, (-4, -6), is_back)
    draw_sparkle(fg0, int(g0["tx"]), int(g0["ty"]), r=3, core=FLAME_W, edge=FLAME_R)
    frames.append(compose_skill_frame(
        assets, is_back, body_dx=-1, body_dy=0, lean_x=-1, tint_flame=0.18,
        lance_key="lance_windup_glow", lance_off=(-4, -6), lance_front=not is_back,
        shield_off=(-6, 1), fg_vfx=fg0))

    # F1: Fast weaving sweep + scarlet-gold crescent smear anchored to lance tip!
    bg1, sm1 = new_buf(), new_buf()
    draw_ground_ring(bg1, 32, 47, 15, 5, col=FLAME_R, hi=FLAME_Y, fill_rgba=(224, 62, 46, 44))
    g1 = get_lance_world_geom(assets, "lance_horiz_glow", 2, -1, (12, -2), is_back)
    draw_lance_smear(sm1, g1, tail_ang_deg=-150, width_ratio=0.60, core=FLAME_W, mid=FLAME_O, tail=FLAME_R, outer=(146, 28, 44, 175))
    frames.append(compose_skill_frame(
        assets, is_back, body_dx=2, body_dy=-1, lean_x=2, cape_flare=2, walk_pose="walk0", tint_flame=0.28,
        lance_key="lance_horiz_glow", lance_off=(12, -2), lance_front=True,
        shield_off=(-7, 0), bg_vfx=bg1, smear_vfx=sm1))

    # F2: PEAK Crimson Weaving Detonation! Lance thrusts forward firing quick scarlet weave spark!
    bg2, sm2, fg2 = new_buf(), new_buf(), new_buf()
    draw_ground_ring(bg2, 30, 47, 19, 6, col=FLAME_R, hi=FLAME_W, fill_rgba=(224, 62, 46, 56))
    g2 = get_lance_world_geom(assets, "lance_horiz_glow", -2, 0, (9, -1), is_back)
    draw_lance_thrust_cone(sm2, g2, ahead=10.0, back_wrap=8.0, half_w=3.8, core=FLAME_W, mid=FLAME_Y, tail=FLAME_R, outer=FLAME_D)
    draw_muzzle_blast(fg2, g2, length=12.0, spread_deg=32.0, core=FLAME_W, mid=FLAME_Y, tail=FLAME_R, outer=FLAME_D)
    frames.append(compose_skill_frame(
        assets, is_back, body_dx=-2, body_dy=0, lean_x=2, cape_flare=2, walk_pose="walk2", tint_flame=0.36,
        lance_key="lance_horiz_glow", lance_off=(9, -1), lance_front=True,
        shield_key="shield_bash", shield_off=(-7, 1), bg_vfx=bg2, smear_vfx=sm2, fg_vfx=fg2))

    # F3: Crimson-gold flame salute! Scarlet twilight aura wraps the lance!
    bg3, sm3, fg3 = new_buf(), new_buf(), new_buf()
    draw_ground_ring(bg3, 32, 47, 17, 5, col=FLAME_O, hi=FLAME_Y)
    g3 = get_lance_world_geom(assets, "lance_up_glow", 1, -1, (9, -11), is_back)
    draw_lance_smear(sm3, g3, tail_ang_deg=25, width_ratio=0.52, core=FLAME_W, mid=FLAME_Y, tail=FLAME_R, outer=(146, 28, 44, 150))
    draw_sparkle(fg3, int(g3["tx"]), int(g3["ty"]), r=4, core=SHINE, edge=FLAME_R)
    frames.append(compose_skill_frame(
        assets, is_back, body_dx=1, body_dy=-1, lean_x=0, cape_flare=1, tint_flame=0.30,
        lance_key="lance_up_glow", lance_off=(9, -11), lance_front=True,
        shield_off=(-6, 0), bg_vfx=bg3, smear_vfx=sm3, fg_vfx=fg3))

    # F4: Glowing crimson aura settles
    bg4, fg4 = new_buf(), new_buf()
    draw_ground_ring(bg4, 32, 47, 14, 4, col=FLAME_R, hi=FLAME_O)
    draw_sparkle(fg4, 45, 34, r=2, core=FLAME_Y, edge=FLAME_R)
    frames.append(compose_skill_frame(
        assets, is_back, body_dx=0, body_dy=0, tint_flame=0.16,
        lance_key="lance_idle", lance_off=(10, -2), bg_vfx=bg4, fg_vfx=fg4))

    # F5-F6: Ready weave stance
    frames.append(compose_skill_frame(
        assets, is_back, body_dx=0, body_dy=0, tint_flame=0.08, lance_key="lance_idle", lance_off=(10, -2)))
    frames.append(compose_skill_frame(
        assets, is_back, body_dx=0, body_dy=0, lance_key="lance_idle", lance_off=(10, -2)))
    return frames


def anim_R3_core_vent(assets, is_back) -> list[Image.Image]:
    """[R · 불 꺼지지 않는 가마] 노심 배출 (7F, 11fps): 고온 노심 열기 폭발 배출! (타겟 노심 용암 장판 VFX 분리!)"""
    frames = []
    # F0: Compress crouch — furnace heat glows intensely inside body & lance!
    bg0, fg0 = new_buf(), new_buf()
    draw_ground_ring(bg0, 32, 47, 11, 4, col=FLAME_R, hi=FLAME_O, fill_rgba=(224, 62, 46, 52))
    draw_sparkle(fg0, 35, 38, r=3, core=FLAME_W, edge=FLAME_O)
    frames.append(compose_skill_frame(
        assets, is_back, body_dx=-1, body_dy=2, lean_x=-1, squash_y=2, tint_flame=0.30,
        lance_key="lance_breech", lance_off=(8, -1), lance_front=True,
        shield_key="shield_guard", shield_off=(-5, 1), bg_vfx=bg0, fg_vfx=fg0))

    # F1: Pressure builds! White-hot furnace core cracks open!
    bg1, fg1 = new_buf(), new_buf()
    draw_ground_ring(bg1, 32, 47, 15, 5, col=FLAME_O, hi=FLAME_W, fill_rgba=(248, 132, 44, 68))
    draw_flame_burst(fg1, 39, 38, r=6, core=SHINE, mid=FLAME_W, edge=FLAME_Y, outer=FLAME_O)
    frames.append(compose_skill_frame(
        assets, is_back, body_dx=0, body_dy=1, lean_x=0, squash_y=2, tint_flame=0.42,
        lance_key="lance_breech", lance_off=(9, -2), lance_front=True,
        shield_key="shield_guard", shield_off=(-5, 1), bg_vfx=bg1, fg_vfx=fg1))

    # F2: Thrust lance wide to unleash superheated core pressure
    bg2, fg2 = new_buf(), new_buf()
    draw_ground_ring(bg2, 30, 47, 19, 6, col=FLAME_O, hi=FLAME_Y)
    g2 = get_lance_world_geom(assets, "lance_horiz_glow", -2, 0, (9, -1), is_back)
    draw_muzzle_blast(fg2, g2, length=12.0, spread_deg=38.0)
    frames.append(compose_skill_frame(
        assets, is_back, body_dx=-2, body_dy=0, lean_x=2, cape_flare=2, tint_flame=0.45,
        lance_key="lance_horiz_glow", lance_off=(9, -1), lance_front=True,
        shield_key="shield_bash", shield_off=(-6, 1), bg_vfx=bg2, fg_vfx=fg2))

    # F3: PEAK Core Vent Eruption! (triggers separated vfx_08_core_vent_eruption at target_hitbox_closest!)
    bg3, fg3 = new_buf(), new_buf()
    draw_ground_ring(bg3, 29, 47, 21, 8, col=FLAME_R, hi=FLAME_W, fill_rgba=(248, 132, 44, 62))
    draw_dust_puff(bg3, 15, 46, r=3, fade=0.9, steam=True)
    g3 = get_lance_world_geom(assets, "lance_horiz_glow", -5, 0, (8, -1), is_back)
    draw_muzzle_blast(fg3, g3, length=15.0, spread_deg=48.0, core=SHINE, mid=FLAME_W, tail=FLAME_O, outer=FLAME_R)
    frames.append(compose_skill_frame(
        assets, is_back, body_dx=-5, body_dy=0, lean_x=-1, cape_flare=2, tint_flame=0.38,
        lance_key="lance_horiz_glow", lance_off=(8, -1), lance_front=True,
        shield_key="shield_guard", shield_off=(-7, 1), bg_vfx=bg3, fg_vfx=fg3))

    # F4: Billowing white cooling steam rises off barrel & shoulders!
    bg4, fg4 = new_buf(), new_buf()
    draw_ground_ring(bg4, 32, 47, 18, 6, col=FLAME_O, hi=FLAME_Y)
    draw_dust_puff(fg4, 24, 32, r=3, fade=0.85, steam=True)
    draw_dust_puff(fg4, 44, 33, r=3, fade=0.85, steam=True)
    frames.append(compose_skill_frame(
        assets, is_back, body_dx=0, body_dy=0, lean_x=0, tint_flame=0.14,
        lance_key="lance_idle", lance_off=(10, -2), shield_off=(-6, 1), bg_vfx=bg4, fg_vfx=fg4))

    # F5-F6: Cooled ready stance
    fg5 = new_buf()
    draw_dust_puff(fg5, 42, 29, r=2, fade=0.55, steam=True)
    frames.append(compose_skill_frame(
        assets, is_back, body_dx=0, body_dy=0, lance_key="lance_idle", lance_off=(10, -2), fg_vfx=fg5))
    frames.append(compose_skill_frame(
        assets, is_back, body_dx=0, body_dy=0, lance_key="lance_idle", lance_off=(10, -2)))
    return frames


def anim_F_twilight_challenge(assets, is_back) -> list[Image.Image]:
    """[F 도발/인계] 황혼의 도전 (6F, 10fps): 방패·랜스 격돌 후 황혼 용염 도전 파동 방출!"""
    frames = []
    # F0: Clash conical lance shaft against Proposal-1 shield with bright spark!
    fg0 = new_buf()
    draw_sparkle(fg0, 31, 39, r=4, core=SHINE, edge=FLAME_Y)
    frames.append(compose_skill_frame(
        assets, is_back, body_dx=0, body_dy=1, squash_y=1,
        lance_key="lance_up", lance_off=(3, -7), lance_front=True,
        shield_key="shield_guard", shield_off=(-2, 1), fg_vfx=fg0))

    # F1: Raise blazing lance skyward as crimson-gold taunt rings expand!
    bg1, fg1 = new_buf(), new_buf()
    draw_ground_ring(bg1, 32, 47, 15, 5, col=FLAME_R, hi=FLAME_Y)
    g1 = get_lance_world_geom(assets, "lance_up_glow", 0, -1, (9, -12), is_back)
    draw_sparkle(fg1, int(g1["tx"]), int(g1["ty"]), r=4, core=SHINE, edge=FLAME_O)
    frames.append(compose_skill_frame(
        assets, is_back, body_dx=0, body_dy=-1, tint_flame=0.22,
        lance_key="lance_up_glow", lance_off=(9, -12), lance_front=True,
        shield_key="shield_guard", shield_off=(-6, 0), bg_vfx=bg1, fg_vfx=fg1))

    # F2: PEAK Challenge Roar! Wide crimson-gold aggro shockwave rings + dragon-eye threat beacon above!
    bg2, fg2 = new_buf(), new_buf()
    draw_ground_ring(bg2, 32, 47, 23, 8, col=FLAME_R, hi=FLAME_W, fill_rgba=(224, 62, 46, 36))
    draw_ground_ring(bg2, 32, 47, 14, 5, col=FLAME_O, hi=FLAME_Y)
    # Crisp crimson-gold diamond threat crest above head
    for k in range(-4, 5):
        put(fg2, 32 + k, 15, FLAME_W if abs(k) <= 1 else FLAME_O)
        put(fg2, 32, 15 + k, FLAME_W if abs(k) <= 1 else FLAME_R)
    draw_sparkle(fg2, 41, 18, r=3, core=SHINE, edge=FLAME_Y)
    frames.append(compose_skill_frame(
        assets, is_back, body_dx=0, body_dy=-1, cape_flare=1, tint_flame=0.26,
        lance_key="lance_up_glow", lance_off=(9, -13), lance_front=True,
        shield_key="shield_guard", shield_off=(-7, 0), bg_vfx=bg2, fg_vfx=fg2))

    # F3: Outer threat wave dissipating
    bg3 = new_buf()
    draw_ground_ring(bg3, 32, 47, 27, 9, col=(224, 62, 46, 170), hi=(255, 224, 108, 185))
    frames.append(compose_skill_frame(
        assets, is_back, body_dx=0, body_dy=0, tint_flame=0.12,
        lance_key="lance_up", lance_off=(9, -10), lance_front=True,
        shield_off=(-6, 1), bg_vfx=bg3))

    # F4-F5: Recovery
    frames.append(compose_skill_frame(
        assets, is_back, body_dx=0, body_dy=0, lance_key="lance_idle", lance_off=(10, -2)))
    frames.append(compose_skill_frame(
        assets, is_back, body_dx=0, body_dy=0, lance_key="lance_idle", lance_off=(10, -2)))
    return frames


def anim_V_twilight_end(assets, is_back) -> list[Image.Image]:
    """[V 필살기] 황혼의 종말 (8F, 11fps): 방패 고정·초고열 용염 포격! (타겟 초대형 황혼 종말 폭발 VFX 분리!)"""
    frames = []
    # F0: Plant Proposal-1 shield anchor into ground, crouch & draw lance back
    bg0 = new_buf()
    draw_ground_ring(bg0, 32, 47, 13, 4, col=FLAME_R, hi=FLAME_O, fill_rgba=(224, 62, 46, 48))
    frames.append(compose_skill_frame(
        assets, is_back, body_dx=-2, body_dy=1, lean_x=-1, squash_y=2, tint_flame=0.20,
        lance_key="lance_horiz_glow", lance_off=(7, 0), lance_front=True,
        shield_key="shield_guard", shield_off=(-3, 1), bg_vfx=bg0))

    # F1: Supercharging twilight dragonflame vortex converging on conical lance tip!
    bg1, fg1 = new_buf(), new_buf()
    draw_ground_ring(bg1, 32, 47, 18, 6, col=FLAME_O, hi=FLAME_Y, fill_rgba=(248, 132, 44, 58))
    g1 = get_lance_world_geom(assets, "lance_horiz_glow", -1, 1, (8, -1), is_back)
    tx, ty = int(g1["tx"]), int(g1["ty"])
    draw_flame_burst(fg1, tx, ty, r=6, core=SHINE, mid=FLAME_W, edge=FLAME_Y, outer=FLAME_R)
    for ang_d in range(0, 360, 45):
        a = math.radians(ang_d)
        line_px(fg1, int(tx + 10 * math.cos(a)), int(ty + 10 * math.sin(a)), int(tx + 4 * math.cos(a)), int(ty + 4 * math.sin(a)), FLAME_O, 1)
    frames.append(compose_skill_frame(
        assets, is_back, body_dx=-1, body_dy=1, lean_x=-1, squash_y=2, tint_flame=0.36,
        lance_key="lance_horiz_glow", lance_off=(8, -1), lance_front=True,
        shield_key="shield_guard", shield_off=(-3, 1), bg_vfx=bg1, fg_vfx=fg1))

    # F2: Maximum Overcharge Lock! Blinding white-hot dragonflame core at muzzle!
    bg2, fg2 = new_buf(), new_buf()
    draw_ground_ring(bg2, 32, 47, 22, 7, col=FLAME_O, hi=FLAME_W, fill_rgba=(255, 224, 108, 66))
    g2 = get_lance_world_geom(assets, "lance_horiz_glow", 1, 0, (10, -1), is_back)
    draw_flame_burst(fg2, int(g2["tx"]), int(g2["ty"]), r=8, core=SHINE, mid=FLAME_W, edge=FLAME_Y, outer=FLAME_O)
    frames.append(compose_skill_frame(
        assets, is_back, body_dx=1, body_dy=0, lean_x=1, squash_y=1, cape_flare=2, tint_flame=0.48,
        lance_key="lance_horiz_glow", lance_off=(10, -1), lance_front=True,
        shield_key="shield_bash", shield_off=(-4, 1), bg_vfx=bg2, fg_vfx=fg2))

    # F3: FULL-POWER WYRMFIRE BARRAGE IGNITION! (triggers separated vfx_09_twilight_end_cataclysm!)
    bg3, fg3 = new_buf(), new_buf()
    draw_ground_ring(bg3, 27, 47, 22, 8, col=FLAME_R, hi=FLAME_W, fill_rgba=(248, 132, 44, 62))
    draw_dust_puff(bg3, 13, 47, r=4, fade=0.95)
    g3 = get_lance_world_geom(assets, "lance_horiz_glow", -6, 0, (8, -1), is_back)
    draw_muzzle_blast(fg3, g3, length=17.0, spread_deg=44.0, core=SHINE, mid=FLAME_W, tail=FLAME_O, outer=FLAME_R)
    frames.append(compose_skill_frame(
        assets, is_back, body_dx=-6, body_dy=0, lean_x=-2, squash_y=1, cape_flare=2, tint_flame=0.52,
        lance_key="lance_horiz_glow", lance_off=(8, -1), lance_front=True,
        shield_key="shield_guard", shield_off=(-5, 1), bg_vfx=bg3, fg_vfx=fg3))

    # F4: PEAK Sustained Cataclysm Beam Recoil (100% unclipped inside 64x64!)
    bg4, fg4 = new_buf(), new_buf()
    draw_ground_ring(bg4, 26, 47, 23, 8, col=FLAME_R, hi=FLAME_Y)
    draw_dust_puff(bg4, 11, 46, r=3, fade=0.9)
    g4 = get_lance_world_geom(assets, "lance_horiz_glow", -7, 0, (8, -1), is_back)
    draw_muzzle_blast(fg4, g4, length=18.0, spread_deg=36.0, core=SHINE, mid=FLAME_Y, tail=FLAME_O, outer=FLAME_R)
    frames.append(compose_skill_frame(
        assets, is_back, body_dx=-7, body_dy=0, lean_x=-2, squash_y=1, cape_flare=2, tint_flame=0.45,
        lance_key="lance_horiz_glow", lance_off=(8, -1), lance_front=True,
        shield_key="shield_guard", shield_off=(-6, 1), bg_vfx=bg4, fg_vfx=fg4))

    # F5: After-blast recoil + glowing barrel embers & steam
    bg5, fg5 = new_buf(), new_buf()
    draw_ground_ring(bg5, 30, 47, 20, 6, col=FLAME_O, hi=FLAME_Y)
    g5 = get_lance_world_geom(assets, "lance_horiz", -2, 1, (9, -1), is_back)
    draw_dust_puff(fg5, int(g5["tx"]) + 2, int(g5["ty"]) - 3, r=3, fade=0.9, steam=True)
    draw_sparkle(fg5, int(g5["tx"]) + 4, int(g5["ty"]) + 2, r=2, core=FLAME_Y, edge=FLAME_R)
    frames.append(compose_skill_frame(
        assets, is_back, body_dx=-2, body_dy=1, lean_x=-1, squash_y=1, tint_flame=0.20,
        lance_key="lance_horiz", lance_off=(9, -1), shield_off=(-6, 1), bg_vfx=bg5, fg_vfx=fg5))

    # F6-F7: Venting recovery to proud ready stance
    fg6 = new_buf()
    draw_dust_puff(fg6, 44, 32, r=2, fade=0.6, steam=True)
    frames.append(compose_skill_frame(
        assets, is_back, body_dx=-1, body_dy=0, lance_key="lance_idle", lance_off=(10, -2), fg_vfx=fg6))
    frames.append(compose_skill_frame(
        assets, is_back, body_dx=0, body_dy=0, lance_key="lance_idle", lance_off=(10, -2)))
    return frames


# ==============================================================================
# 5B. 9 STANDALONE TARGET-HITBOX-CLOSEST / PROJECTILE VFX SPRITE SHEETS (64x64)
# ==============================================================================

def vfx_01_dragonvein_burst(assets) -> list[Image.Image]:
    """VFX 01: 용맥 작렬 (1-3 용맥 장전) — 대상 히트박스 최단점에 터지는 용염 십자·갈퀴 폭발!"""
    frames = []
    # F0: Initial blazing point flash
    b = new_buf()
    draw_flame_burst(b, 32, 34, r=7, core=SHINE, mid=FLAME_W, edge=FLAME_Y, outer=FLAME_O)
    frames.append(Image.fromarray(b, "RGBA"))
    # F1: Peak fiery claw-cross eruption!
    b = new_buf()
    draw_ground_ring(b, 32, 46, 13, 5, col=FLAME_O, hi=FLAME_Y, fill_rgba=(248, 132, 44, 52))
    draw_flame_burst(b, 32, 34, r=15, core=SHINE, mid=FLAME_Y, edge=FLAME_O, outer=FLAME_R)
    for oy in (-6, 0, 6):
        line_px(b, 18, 28 + oy, 46, 40 + oy, FLAME_W if oy == 0 else FLAME_Y, 2 if oy == 0 else 1)
    frames.append(Image.fromarray(b, "RGBA"))
    # F2: Expanding flame ring & sparks
    b = new_buf()
    draw_ground_ring(b, 32, 46, 18, 6, col=FLAME_R, hi=FLAME_O)
    draw_flame_burst(b, 32, 34, r=11, core=FLAME_Y, mid=FLAME_O, edge=FLAME_R, outer=FLAME_D)
    for sx, sy in [(18, 22), (46, 22), (16, 40), (48, 40)]:
        draw_sparkle(b, sx, sy, r=2, core=FLAME_W, edge=FLAME_O)
    frames.append(Image.fromarray(b, "RGBA"))
    # F3: Scattering embers
    b = new_buf()
    draw_ground_ring(b, 32, 46, 21, 7, col=(224, 62, 46, 175), hi=(248, 132, 44, 195))
    for sx, sy in [(22, 24), (42, 20), (14, 34), (50, 32), (32, 16)]:
        draw_sparkle(b, sx, sy, r=2, core=FLAME_Y, edge=FLAME_R)
    frames.append(Image.fromarray(b, "RGBA"))
    # F4: Crisp fading embers
    b = new_buf()
    for sx, sy in [(20, 20), (44, 18), (32, 26), (48, 36)]:
        draw_sparkle(b, sx, sy, r=1, core=FLAME_Y, edge=(248, 132, 44, 165))
    frames.append(Image.fromarray(b, "RGBA"))
    return frames


def vfx_02_scatter_blast(assets) -> list[Image.Image]:
    """VFX 02: 산탄 폭발 (2 기본 산탄 연격) — 대상 히트박스 최단점의 넓은 화염 산탄 파편 폭발!"""
    frames = []
    # F0: Initial wide cone ignition
    b = new_buf()
    draw_flame_burst(b, 32, 36, r=9, core=SHINE, mid=FLAME_W, edge=FLAME_Y, outer=FLAME_O)
    frames.append(Image.fromarray(b, "RGBA"))
    # F1: Peak wide multi-pellet shotgun explosion!
    b = new_buf()
    draw_ground_ring(b, 32, 47, 19, 6, col=FLAME_R, hi=FLAME_Y, fill_rgba=(248, 132, 44, 65))
    draw_flame_burst(b, 32, 35, r=18, core=SHINE, mid=FLAME_Y, edge=FLAME_O, outer=FLAME_R)
    for cx, cy in [(18, 28), (46, 28), (22, 42), (44, 42)]:
        draw_flame_burst(b, cx, cy, r=6, core=FLAME_W, mid=FLAME_Y, edge=FLAME_O, outer=FLAME_R)
    frames.append(Image.fromarray(b, "RGBA"))
    # F2: Shrapnel fireballs & wide shock ring
    b = new_buf()
    draw_ground_ring(b, 32, 47, 24, 8, col=FLAME_R, hi=FLAME_O)
    draw_flame_burst(b, 32, 35, r=14, core=FLAME_Y, mid=FLAME_O, edge=FLAME_R, outer=FLAME_D)
    for cx, cy in [(12, 24), (52, 24), (14, 42), (50, 42), (32, 14)]:
        draw_sparkle(b, cx, cy, r=3, core=FLAME_W, edge=FLAME_O)
    frames.append(Image.fromarray(b, "RGBA"))
    # F3: Smoke & glowing sparks
    b = new_buf()
    draw_ground_ring(b, 32, 47, 27, 9, col=(224, 62, 46, 155), hi=(248, 132, 44, 175))
    for cx, cy in [(18, 24), (44, 24), (32, 30)]:
        draw_dust_puff(b, cx, cy, r=4, fade=0.75, steam=True)
    for cx, cy in [(10, 28), (54, 28), (28, 16), (38, 18)]:
        draw_sparkle(b, cx, cy, r=2, core=FLAME_Y, edge=FLAME_R)
    frames.append(Image.fromarray(b, "RGBA"))
    # F4: Lingering smoke
    b = new_buf()
    draw_dust_puff(b, 26, 28, r=3, fade=0.5, steam=True)
    draw_dust_puff(b, 38, 26, r=3, fade=0.5, steam=True)
    frames.append(Image.fromarray(b, "RGBA"))
    return frames


def vfx_03_pierce_lance_bolt(assets) -> list[Image.Image]:
    """VFX 03: 압축 관통탄 (2 교체 관통 연격) — F0-F1 고속 관통 탄환 비행, F2-F5 최단점 관통 작렬!"""
    frames = []
    # F0-F1: Traveling hyper-compressed fiery lance bolt!
    for fi in range(2):
        b = new_buf()
        # Blazing tail stream
        for x in range(8, 34):
            w = 1 if x < 16 else (2 if x < 26 else 3)
            for dy in range(-w, w + 1):
                c = SHINE if abs(dy) == 0 else (FLAME_W if abs(dy) == 1 else (FLAME_Y if abs(dy) == 2 else FLAME_O))
                put(b, x, 32 + dy, c)
        # Razor diamond piercing head x=34..54
        for k in range(20):
            hw = max(0, int(round((1.0 - k / 20.0) * 4.5)))
            for dy in range(-hw, hw + 1):
                c = SHINE if abs(dy) <= 1 else (FLAME_Y if abs(dy) <= 2 else FLAME_R)
                put(b, 34 + k, 32 + dy, c)
        draw_sparkle(b, 50 + fi * 2, 32, r=3, core=SHINE, edge=FLAME_Y)
        frames.append(Image.fromarray(b, "RGBA"))
    # F2: Piercing impact flash right through hitbox closest point!
    b = new_buf()
    line_px(b, 6, 32, 58, 32, FLAME_W, 3)
    line_px(b, 10, 32, 54, 32, SHINE, 1)
    draw_flame_burst(b, 32, 32, r=15, core=SHINE, mid=FLAME_W, edge=FLAME_Y, outer=FLAME_O)
    frames.append(Image.fromarray(b, "RGBA"))
    # F3: Shock ring & perpendicular pierce flare
    b = new_buf()
    draw_ground_ring(b, 32, 32, 7, 17, col=FLAME_O, hi=FLAME_W)
    line_px(b, 12, 32, 52, 32, FLAME_Y, 2)
    draw_flame_burst(b, 32, 32, r=10, core=FLAME_W, mid=FLAME_Y, edge=FLAME_O, outer=FLAME_R)
    frames.append(Image.fromarray(b, "RGBA"))
    # F4: Expanding ring & sparks
    b = new_buf()
    draw_ground_ring(b, 32, 32, 9, 21, col=FLAME_R, hi=FLAME_O)
    for sx, sy in [(20, 22), (44, 22), (20, 42), (44, 42)]:
        draw_sparkle(b, sx, sy, r=2, core=FLAME_Y, edge=FLAME_R)
    frames.append(Image.fromarray(b, "RGBA"))
    # F5: Crisp fading pierce sparks
    b = new_buf()
    for sx, sy in [(26, 20), (38, 44), (48, 32), (18, 32)]:
        draw_sparkle(b, sx, sy, r=1, core=FLAME_Y, edge=(248, 132, 44, 175))
    frames.append(Image.fromarray(b, "RGBA"))
    return frames


def vfx_04_shatter_fissure(assets) -> list[Image.Image]:
    """VFX 04: 지축 파쇄 균열 (2 교체 파쇄 연격) — 대상 히트박스 최단점 지면에 새겨지는 용암 균열·무력화 파동!"""
    frames = []
    # F0: Impact ring + initial cracks
    b = new_buf()
    draw_ground_ring(b, 32, 45, 13, 5, col=FLAME_O, hi=FLAME_W, fill_rgba=(248, 132, 44, 65))
    draw_magma_cracks(b, 32, 45, radius=12, glow=True)
    frames.append(Image.fromarray(b, "RGBA"))
    # F1: Peak magma fissure eruption + rock shrapnel!
    b = new_buf()
    draw_ground_ring(b, 32, 45, 21, 8, col=FLAME_R, hi=FLAME_Y, fill_rgba=(224, 62, 46, 56))
    draw_magma_cracks(b, 32, 45, radius=21, glow=True)
    draw_flame_burst(b, 32, 41, r=10, core=SHINE, mid=FLAME_Y, edge=FLAME_O, outer=FLAME_R)
    for rx, ry in [(16, 30), (48, 30), (24, 24), (40, 24)]:
        rect(b, rx - 1, ry - 1, rx + 2, ry + 2, STEEL)
        put(b, rx, ry, FLAME_O)
    frames.append(Image.fromarray(b, "RGBA"))
    # F2: Wide tremor ring & soaring glowing rubble
    b = new_buf()
    draw_ground_ring(b, 32, 45, 27, 10, col=FLAME_R, hi=FLAME_O)
    draw_magma_cracks(b, 32, 45, radius=23, glow=True)
    for rx, ry in [(12, 24), (52, 24), (22, 18), (42, 18)]:
        rect(b, rx - 1, ry - 1, rx + 1, ry + 1, CRACK)
        put(b, rx, ry - 1, FLAME_Y)
    frames.append(Image.fromarray(b, "RGBA"))
    # F3: Glowing crater cooling down
    b = new_buf()
    draw_magma_cracks(b, 32, 45, radius=22, glow=True)
    draw_dust_puff(b, 20, 44, r=3, fade=0.65)
    draw_dust_puff(b, 44, 44, r=3, fade=0.65)
    frames.append(Image.fromarray(b, "RGBA"))
    # F4: Residual dark cracks
    b = new_buf()
    draw_magma_cracks(b, 32, 45, radius=20, glow=False)
    frames.append(Image.fromarray(b, "RGBA"))
    return frames


def vfx_05_wyrmstake_spike(assets) -> list[Image.Image]:
    """VFX 05: 용격포 말뚝 (3 교체 용격포 사출) — F0-F1 말뚝 투사체 비행, F2-F6 히트박스 최단점 관통·2차 폭발!"""
    frames = []
    stake = assets["wyrmstake"]
    # F0-F1: Traveling blazing Wyrmstake projectile
    for fi in range(2):
        c = Image.new("RGBA", (CANVAS, CANVAS), (0, 0, 0, 0))
        b = new_buf()
        for y in (30, 32, 34):
            line_px(b, 6 + fi * 3, y, 26, y, FLAME_Y if y == 32 else FLAME_O, 1)
        c.alpha_composite(Image.fromarray(b, "RGBA"))
        blit_centered(c, stake, 36 + fi * 2, 32)
        frames.append(c)
    # F2: Impaled stake vibrating & superheating on target hitbox!
    c2 = Image.new("RGBA", (CANVAS, CANVAS), (0, 0, 0, 0))
    blit_centered(c2, stake, 30, 32)
    b2 = new_buf()
    draw_sparkle(b2, 40, 32, r=5, core=SHINE, edge=FLAME_Y)
    draw_ground_ring(b2, 36, 32, 6, 11, col=FLAME_O, hi=FLAME_W)
    c2.alpha_composite(Image.fromarray(b2, "RGBA"))
    frames.append(c2)
    # F3: Charge flash right before secondary Wyrmstake detonation!
    c3 = Image.new("RGBA", (CANVAS, CANVAS), (0, 0, 0, 0))
    blit_centered(c3, stake, 31, 32)
    b3 = new_buf()
    draw_flame_burst(b3, 35, 32, r=12, core=SHINE, mid=FLAME_W, edge=FLAME_Y, outer=FLAME_R)
    c3.alpha_composite(Image.fromarray(b3, "RGBA"))
    frames.append(c3)
    # F4: PEAK Secondary Wyrmstake Detonation!
    b4 = new_buf()
    draw_ground_ring(b4, 34, 46, 18, 6, col=FLAME_R, hi=FLAME_Y)
    draw_flame_burst(b4, 34, 32, r=20, core=SHINE, mid=FLAME_W, edge=FLAME_O, outer=FLAME_R)
    for sx, sy in [(14, 18), (52, 18), (14, 44), (52, 44)]:
        draw_sparkle(b4, sx, sy, r=3, core=FLAME_W, edge=FLAME_O)
    frames.append(Image.fromarray(b4, "RGBA"))
    # F5: Expanding crimson shockwave
    b5 = new_buf()
    draw_ground_ring(b5, 34, 46, 24, 8, col=FLAME_R, hi=FLAME_O)
    draw_flame_burst(b5, 34, 32, r=13, core=FLAME_Y, mid=FLAME_O, edge=FLAME_R, outer=FLAME_D)
    frames.append(Image.fromarray(b5, "RGBA"))
    # F6: Smoke & embers
    b6 = new_buf()
    draw_dust_puff(b6, 28, 30, r=4, fade=0.65, steam=True)
    draw_dust_puff(b6, 40, 32, r=3, fade=0.6, steam=True)
    frames.append(Image.fromarray(b6, "RGBA"))
    return frames


def vfx_06_scale_ward(assets) -> list[Image.Image]:
    """VFX 06: 화룡 비늘 보호막 (3 교체 비늘 방출) — 대상/아군 위치에 펼쳐지는 황금·용염 비늘 수호막!"""
    frames = []
    radii = [(9, 9), (15, 14), (19, 18), (18, 17), (16, 15)]
    for fi, (rx, ry) in enumerate(radii):
        b = new_buf()
        alpha = 64 if fi == 2 else (44 if fi in (1, 3) else 24)
        draw_ground_ring(b, 32, 47, rx, max(4, ry // 3), col=GOLD, hi=FLAME_W)
        draw_scale_dome(b, 32, 34, rx, ry, rim_hi=FLAME_W if fi <= 2 else FLAME_Y, rim=GOLD_L, accent=FLAME_O, fill=(248, 172, 64, alpha))
        if fi in (1, 2):
            for sx, sy in [(32 - rx, 34), (32 + rx, 34), (32, 34 - ry)]:
                draw_sparkle(b, sx, sy, r=2, core=SHINE, edge=FLAME_Y)
        frames.append(Image.fromarray(b, "RGBA"))
    return frames


def vfx_07_chain_shell_salvo(assets) -> list[Image.Image]:
    """VFX 07: 연쇄 포격 2연발 (R1 연쇄 포격) — 대상 히트박스 최단점에 순차 작렬하는 관통탄→파쇄탄 2연쇄 폭발!"""
    frames = []
    # F0: Shell 1 (관통탄) crisp golden burst!
    b = new_buf()
    draw_ground_ring(b, 30, 46, 14, 5, col=GOLD, hi=SHINE)
    draw_flame_burst(b, 30, 34, r=14, core=SHINE, mid=GOLD_L, edge=FLAME_Y, outer=FLAME_O)
    line_px(b, 14, 34, 46, 34, SHINE, 2)
    frames.append(Image.fromarray(b, "RGBA"))
    # F1: Shell 1 expands + Shell 2 locks on!
    b = new_buf()
    draw_ground_ring(b, 30, 46, 19, 6, col=FLAME_O, hi=GOLD_L)
    draw_flame_burst(b, 30, 34, r=9, core=GOLD_L, mid=FLAME_O, edge=FLAME_R, outer=FLAME_D)
    draw_sparkle(b, 35, 31, r=4, core=SHINE, edge=FLAME_W)
    frames.append(Image.fromarray(b, "RGBA"))
    # F2: PEAK Shell 2 (파쇄탄) massive crimson-gold detonation!
    b = new_buf()
    draw_ground_ring(b, 34, 46, 22, 8, col=FLAME_R, hi=FLAME_W, fill_rgba=(248, 132, 44, 68))
    draw_magma_cracks(b, 34, 46, radius=18, glow=True)
    draw_flame_burst(b, 34, 32, r=21, core=SHINE, mid=FLAME_W, edge=FLAME_O, outer=FLAME_R)
    for sx, sy in [(14, 18), (52, 18), (16, 44), (52, 44)]:
        draw_sparkle(b, sx, sy, r=3, core=SHINE, edge=FLAME_Y)
    frames.append(Image.fromarray(b, "RGBA"))
    # F3: Dual shockwave cascade
    b = new_buf()
    draw_ground_ring(b, 34, 46, 27, 9, col=FLAME_R, hi=FLAME_O)
    draw_magma_cracks(b, 34, 46, radius=20, glow=True)
    draw_flame_burst(b, 34, 32, r=15, core=FLAME_Y, mid=FLAME_O, edge=FLAME_R, outer=FLAME_D)
    frames.append(Image.fromarray(b, "RGBA"))
    # F4: Expanding embers & smoke
    b = new_buf()
    draw_ground_ring(b, 34, 46, 29, 10, col=(224, 62, 46, 145), hi=(248, 132, 44, 165))
    draw_dust_puff(b, 26, 30, r=4, fade=0.75, steam=True)
    draw_dust_puff(b, 42, 32, r=4, fade=0.75, steam=True)
    frames.append(Image.fromarray(b, "RGBA"))
    # F5: Fade
    b = new_buf()
    draw_dust_puff(b, 34, 28, r=3, fade=0.45, steam=True)
    frames.append(Image.fromarray(b, "RGBA"))
    return frames


def vfx_08_core_vent_eruption(assets) -> list[Image.Image]:
    """VFX 08: 노심 용암 배출 (R3 노심 배출) — 대상 히트박스 최단점 지면에 펼쳐지는 초고온 노심 장판(잔열 유지)!"""
    frames = []
    # F0: Initial core ignition ring
    b = new_buf()
    draw_ground_ring(b, 32, 45, 12, 4, col=FLAME_O, hi=SHINE, fill_rgba=(248, 132, 44, 80))
    frames.append(Image.fromarray(b, "RGBA"))
    # F1: Expanding furnace magma pool + vertical heat plumes
    b = new_buf()
    draw_ground_ring(b, 32, 45, 20, 7, col=FLAME_R, hi=FLAME_W, fill_rgba=(248, 132, 44, 86))
    draw_magma_cracks(b, 32, 45, radius=18, glow=True)
    for px in (20, 32, 44):
        line_px(b, px, 43, px, 24, FLAME_Y if px == 32 else FLAME_O, 2)
    frames.append(Image.fromarray(b, "RGBA"))
    # F2: Peak superheated furnace eruption!
    b = new_buf()
    draw_ground_ring(b, 32, 45, 26, 9, col=FLAME_R, hi=FLAME_W, fill_rgba=(224, 62, 46, 78))
    draw_ground_ring(b, 32, 45, 16, 5, col=FLAME_O, hi=FLAME_Y)
    draw_magma_cracks(b, 32, 45, radius=23, glow=True)
    draw_flame_burst(b, 32, 36, r=14, core=SHINE, mid=FLAME_Y, edge=FLAME_O, outer=FLAME_R)
    frames.append(Image.fromarray(b, "RGBA"))
    # F3-F6: Persistent pulsing residual furnace ring (loops smoothly 3..6 in sandbox!)
    for fi in range(4):
        b = new_buf()
        pulse = 1 if fi % 2 == 0 else 0
        draw_ground_ring(b, 32, 45, 24 + pulse, 8 + pulse, col=FLAME_R, hi=FLAME_Y, fill_rgba=(224, 62, 46, 58 + pulse * 14))
        draw_ground_ring(b, 32, 45, 14, 5, col=FLAME_O, hi=FLAME_W)
        draw_magma_cracks(b, 32, 45, radius=20, glow=True)
        # Rising ember motes
        for idx, (ex, ey0) in enumerate([(20, 38), (32, 36), (44, 38), (26, 42), (38, 42)]):
            ey = ey0 - ((fi * 3 + idx * 2) % 12)
            put(b, ex, ey, FLAME_W if idx % 2 == 0 else FLAME_Y)
            put(b, ex, ey + 1, FLAME_O)
        frames.append(Image.fromarray(b, "RGBA"))
    return frames


def vfx_09_twilight_end_cataclysm(assets) -> list[Image.Image]:
    """VFX 09: 황혼의 종말 대포격 (V 필살기) — 대상 히트박스 최단점에 낙하·작렬하는 초대형 황혼 용염 기둥 & 충격파!"""
    frames = []
    # F0: Targeting twilight lock-on glyph + narrow descending ignition beam
    b = new_buf()
    draw_ground_ring(b, 32, 47, 16, 5, col=FLAME_R, hi=FLAME_W, fill_rgba=(224, 62, 46, 56))
    draw_flame_pillar(b, 32, 47, half_w=4, intensity=0.85)
    frames.append(Image.fromarray(b, "RGBA"))
    # F1: Massive crimson-gold dragonflame cataclysm pillar slams down!
    b = new_buf()
    draw_ground_ring(b, 32, 47, 25, 9, col=FLAME_R, hi=FLAME_W, fill_rgba=(248, 132, 44, 88))
    draw_magma_cracks(b, 32, 47, radius=24, glow=True)
    draw_flame_pillar(b, 32, 47, half_w=13, intensity=1.0)
    draw_flame_burst(b, 32, 40, r=18, core=SHINE, mid=FLAME_W, edge=FLAME_Y, outer=FLAME_O)
    frames.append(Image.fromarray(b, "RGBA"))
    # F2: PEAK Cataclysm Detonation! Full width white-gold + crimson inferno pillar & double shockwaves!
    b = new_buf()
    draw_ground_ring(b, 32, 47, 30, 11, col=FLAME_R, hi=FLAME_W, fill_rgba=(248, 132, 44, 78))
    draw_ground_ring(b, 32, 47, 20, 7, col=FLAME_O, hi=SHINE)
    draw_magma_cracks(b, 32, 47, radius=27, glow=True)
    draw_flame_pillar(b, 32, 47, half_w=16, intensity=1.0)
    draw_flame_burst(b, 32, 38, r=22, core=SHINE, mid=FLAME_W, edge=FLAME_O, outer=FLAME_R)
    for sx, sy in [(8, 22), (56, 22), (10, 40), (54, 40)]:
        draw_sparkle(b, sx, sy, r=3, core=SHINE, edge=FLAME_Y)
    frames.append(Image.fromarray(b, "RGBA"))
    # F3: Sustained twilight pillar & soaring embers
    b = new_buf()
    draw_ground_ring(b, 32, 47, 29, 10, col=FLAME_R, hi=FLAME_Y)
    draw_magma_cracks(b, 32, 47, radius=26, glow=True)
    draw_flame_pillar(b, 32, 47, half_w=12, intensity=0.92)
    for sx, sy in [(14, 14), (50, 14), (10, 32), (54, 32)]:
        draw_sparkle(b, sx, sy, r=3, core=FLAME_W, edge=FLAME_O)
    frames.append(Image.fromarray(b, "RGBA"))
    # F4: Pillar narrows into billowing inferno embers
    b = new_buf()
    draw_ground_ring(b, 32, 47, 27, 9, col=FLAME_O, hi=FLAME_Y)
    draw_magma_cracks(b, 32, 47, radius=24, glow=True)
    draw_flame_pillar(b, 32, 47, half_w=7, intensity=0.75)
    draw_dust_puff(b, 18, 42, r=4, fade=0.75, steam=True)
    draw_dust_puff(b, 46, 42, r=4, fade=0.75, steam=True)
    frames.append(Image.fromarray(b, "RGBA"))
    # F5: Cooling magma crater + rising twilight sparks
    b = new_buf()
    draw_magma_cracks(b, 32, 47, radius=22, glow=True)
    draw_flame_pillar(b, 32, 47, half_w=3, intensity=0.45)
    for sx, sy in [(20, 20), (44, 18), (28, 28), (38, 26)]:
        draw_sparkle(b, sx, sy, r=2, core=FLAME_Y, edge=FLAME_R)
    frames.append(Image.fromarray(b, "RGBA"))
    # F6: Aftermath smoke
    b = new_buf()
    draw_magma_cracks(b, 32, 47, radius=18, glow=False)
    draw_dust_puff(b, 26, 36, r=3, fade=0.5, steam=True)
    draw_dust_puff(b, 38, 34, r=3, fade=0.5, steam=True)
    frames.append(Image.fromarray(b, "RGBA"))
    return frames


VFX_SPECS = LANCE_VFX_SPECS


SKILLS = [
    {
        "slug": "01_key1_1_dragonfang_thrust",
        "key": "1", "sub": "1-1 콤보", "category": "1번 콤보 (용아 창술)",
        "skillId": "job.dragon-breaker.nine.g1#1",
        "ko": "용아 찌르기", "en": "Dragonfang Thrust",
        "fps": 12.0, "hitFrame": 1, "peakFrame": 1,
        "desc": "용아 창술 1타. 원뿔 성전 랜스를 전방으로 예리하게 꿰뚫는 직선 찌르기 (창끝 밀착 용염 스미어)",
        "fn": anim_1_1_dragonfang_thrust, "vfx": None,
    },
    {
        "slug": "02_key1_2_flame_claw",
        "key": "1", "sub": "1-2 콤보", "category": "1번 콤보 (용아 창술)",
        "skillId": "job.dragon-breaker.nine.g1#2",
        "ko": "화염 할퀴기", "en": "Flame Claw",
        "fps": 12.0, "hitFrame": 2, "peakFrame": 2,
        "desc": "용아 창술 2타. 랜스를 상단에서 하단으로 맹렬히 휩쓸어 불꽃 갈퀴를 그리는 광역 참격",
        "fn": anim_1_2_flame_claw, "vfx": None,
    },
    {
        "slug": "03_key1_3_dragonvein_reload",
        "key": "1", "sub": "1-3 콤보", "category": "1번 콤보 (용아 창술)",
        "skillId": "job.dragon-breaker.nine.g1#3",
        "ko": "용맥 장전", "en": "Dragonvein Reload",
        "fps": 11.0, "hitFrame": 2, "peakFrame": 2,
        "desc": "용아 창술 3타. 강타 후 약실 개방·증기 배출하며 용염 탄창 +1 장전 (대상 최단점 용맥 폭발)",
        "fn": anim_1_3_dragonvein_reload,
        "vfx": {"slug": "vfx_01_dragonvein_burst", "anchor": "target_hitbox_closest", "triggerFrame": 2, "layer": "over"},
    },
    {
        "slug": "04_key2_scatter_combo",
        "key": "2", "sub": "2 기본 선택", "category": "2번 교체 콤보 (3선택)",
        "skillId": "job.dragon-breaker.nine.g20",
        "ko": "산탄 연격", "en": "Scatter Combo",
        "fps": 11.0, "hitFrame": 3, "peakFrame": 3,
        "desc": "영거리 분사→용미 후려치기→산탄 폭발. 근거리 넓은 범위 공격 (대상 최단점 산탄 폭발)",
        "fn": anim_2_scatter_combo,
        "vfx": {"slug": "vfx_02_scatter_blast", "anchor": "target_hitbox_closest", "triggerFrame": 3, "layer": "over"},
    },
    {
        "slug": "05_key2_pierce_combo",
        "key": "2", "sub": "2 교체 선택", "category": "2번 교체 콤보 (3선택)",
        "skillId": "job.dragon-breaker.nine.g21",
        "ko": "관통 연격", "en": "Pierce Combo",
        "fps": 12.0, "hitFrame": 3, "peakFrame": 3,
        "desc": "용아 직격→압축 분사→관통 작렬. 중거리(12m) 압축 용염 관통탄 사출 (투사체→최단점)",
        "fn": anim_2_pierce_combo,
        "vfx": {"slug": "vfx_03_pierce_lance_bolt", "anchor": "projectile_to_target", "triggerFrame": 3, "layer": "over"},
    },
    {
        "slug": "06_key2_shatter_combo",
        "key": "2", "sub": "2 교체 선택", "category": "2번 교체 콤보 (3선택)",
        "skillId": "job.dragon-breaker.nine.g22",
        "ko": "파쇄 연격", "en": "Shatter Combo",
        "fps": 10.0, "hitFrame": 3, "peakFrame": 3,
        "desc": "용골 후려치기→지축 격파→화룡 파쇄. 높은 무력화 강타 (대상 최단점 지면 용암 균열)",
        "fn": anim_2_shatter_combo,
        "vfx": {"slug": "vfx_04_shatter_fissure", "anchor": "target_hitbox_closest", "triggerFrame": 3, "layer": "ground"},
    },
    {
        "slug": "07_key3_emergency_reload",
        "key": "3", "sub": "3 기본 선택", "category": "3번 보조 기술 (3선택)",
        "skillId": "job.dragon-breaker.nine.a0",
        "ko": "긴급 장전", "en": "Emergency Reload",
        "fps": 12.0, "hitFrame": 2, "peakFrame": 2,
        "desc": "즉발 약실 개방·탄창 +1 급속 장전 (포격 기원은 마지막 콤보 탄종 복제 · C3 온도 불변)",
        "fn": anim_3_emergency_reload, "vfx": None,
    },
    {
        "slug": "08_key3_wyrmstake_cannon",
        "key": "3", "sub": "3 교체 선택", "category": "3번 보조 기술 (3선택)",
        "skillId": "job.dragon-breaker.nine.a1",
        "ko": "용격포 사출", "en": "Wyrmstake Cannon",
        "fps": 11.0, "hitFrame": 3, "peakFrame": 3,
        "desc": "주 탄창 무소비 보조 용염 말뚝 사출 & 고무력화 2차 폭발 (투사체→대상 최단점 관통 폭발)",
        "fn": anim_3_wyrmstake_cannon,
        "vfx": {"slug": "vfx_05_wyrmstake_spike", "anchor": "projectile_to_target", "triggerFrame": 3, "layer": "over"},
    },
    {
        "slug": "09_key3_scale_release",
        "key": "3", "sub": "3 교체 선택", "category": "3번 보조 기술 (3선택)",
        "skillId": "job.dragon-breaker.nine.a2",
        "ko": "비늘 방출", "en": "Scale Release",
        "fps": 10.0, "hitFrame": 2, "peakFrame": 2,
        "desc": "자신과 지정 동료에게 화룡 비늘 보호막 부여 (주 탄창 무소비 · 아군 발밑 수호막 VFX)",
        "fn": anim_3_scale_release,
        "vfx": {"slug": "vfx_06_scale_ward", "anchor": "ally_feet", "triggerFrame": 2, "layer": "over"},
    },
    {
        "slug": "10_key4_dragons_reverse_scale",
        "key": "4", "sub": "카운터", "category": "대응 · 방어 · 이동",
        "skillId": "job.dragon-breaker.nine.c",
        "ko": "용의 역린", "en": "Dragon's Reverse Scale",
        "fps": 13.0, "hitFrame": 1, "peakFrame": 1,
        "desc": "신호 중 정면 적중 카운터. 방패 격돌 + 창끝 청백·용염 영거리 역린 분사 (자원·강제 이동 없음)",
        "fn": anim_4_dragons_reverse_scale, "vfx": None,
    },
    {
        "slug": "11_keyQ_wyrm_scale_armor",
        "key": "Q", "sub": "개인 방어", "category": "대응 · 방어 · 이동",
        "skillId": "job.dragon-breaker.nine.q",
        "ko": "화룡의 비늘 갑주", "en": "Wyrm Scale Armor",
        "fps": 10.0, "hitFrame": 2, "peakFrame": 2,
        "desc": "자기 피해 감소 30%·6초 (탄창·온도 무소비 · 시전 중 발동 가능 · 육각 화룡 비늘 돔)",
        "fn": anim_Q_wyrm_scale_armor, "vfx": None,
    },
    {
        "slug": "12_keySpace_flame_propulsion",
        "key": "Space", "sub": "이동기", "category": "대응 · 방어 · 이동",
        "skillId": "job.dragon-breaker.nine.m",
        "ko": "화염 추진", "en": "Flame Propulsion",
        "fps": 14.0, "hitFrame": 1, "peakFrame": 1,
        "desc": "랜스를 후방 노즐로 돌려 화염 제트 분사! 입력 방향 지상 이동 (공중·기본 무적 없음)",
        "fn": anim_Space_flame_propulsion, "vfx": None,
    },
    {
        "slug": "13_keyR1_chain_shelling",
        "key": "R", "sub": "R · 포격의 화신", "category": "기원 핵심 (3루트)",
        "skillId": "job.dragon-breaker.nine.r1",
        "ko": "연쇄 포격", "en": "Chain Shelling",
        "fps": 12.0, "hitFrame": 4, "peakFrame": 4,
        "desc": "포격의 화신 기원. 앞 2발을 순서대로 연쇄 격발 (대상 최단점 관통탄→파쇄탄 2연발 폭발)",
        "fn": anim_R1_chain_shelling,
        "vfx": {"slug": "vfx_07_chain_shell_salvo", "anchor": "target_hitbox_closest", "triggerFrame": 2, "layer": "over"},
    },
    {
        "slug": "14_keyR2_twilight_dance",
        "key": "R", "sub": "R · 홍련의 연속검", "category": "기원 핵심 (3루트)",
        "skillId": "job.dragon-breaker.nine.r2",
        "ko": "황혼의 연무", "en": "Twilight Dance",
        "fps": 12.0, "hitFrame": 2, "peakFrame": 2,
        "desc": "홍련의 연속검 기원. 탄 2발 소비·8초 연무 점화 & 1·2 직접 적중 후 고속 격발 최대 3회",
        "fn": anim_R2_twilight_dance, "vfx": None,
    },
    {
        "slug": "15_keyR3_core_vent",
        "key": "R", "sub": "R · 불 꺼지지 않는 가마", "category": "기원 핵심 (3루트)",
        "skillId": "job.dragon-breaker.nine.r3",
        "ko": "노심 배출", "en": "Core Vent",
        "fps": 11.0, "hitFrame": 3, "peakFrame": 3,
        "desc": "불 꺼지지 않는 가마 기원. 온도 40 소비 고열 배출(80+ 강화) · 대상 최단점 노심 잔열 장판 설치",
        "fn": anim_R3_core_vent,
        "vfx": {"slug": "vfx_08_core_vent_eruption", "anchor": "target_hitbox_closest", "triggerFrame": 3, "layer": "ground"},
    },
    {
        "slug": "16_keyF_twilight_challenge",
        "key": "F", "sub": "도발 / 인계", "category": "직업 보조 / 필살기",
        "skillId": "job.dragon-breaker.nine.f",
        "ko": "황혼의 도전", "en": "Twilight Challenge",
        "fps": 10.0, "hitFrame": 2, "peakFrame": 2,
        "desc": "적 지정 시 최상위 도발 / 아군 탱커 지정 시 기억한 보스 적개심 80% 인계 (20m / 쿨타임 20초)",
        "fn": anim_F_twilight_challenge, "vfx": None,
    },
    {
        "slug": "17_keyV_twilight_end",
        "key": "V", "sub": "필살기", "category": "직업 보조 / 필살기",
        "skillId": "job.dragon-breaker.nine.v",
        "ko": "황혼의 종말", "en": "Twilight's End",
        "fps": 11.0, "hitFrame": 3, "peakFrame": 4,
        "desc": "필살기 게이지 100 소비. 대상 히트박스 최단점에 초대형 용염 포격·무력화 (탄창 초기화 없음)",
        "fn": anim_V_twilight_end,
        "vfx": {"slug": "vfx_09_twilight_end_cataclysm", "anchor": "target_hitbox_closest", "triggerFrame": 3, "layer": "over"},
    },
]


# ==============================================================================
# 6. SHEET, GIF, UNCROPPED 2x PREVIEW & INTERACTIVE 9-KEY SANDBOX BUILDER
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
    bg_col = (54, 62, 76, 255)
    gif_frames = []
    for im in frames:
        w, h = im.width * scale, im.height * scale
        base = Image.new("RGBA", (w, h), bg_col)
        dr = ImageDraw.Draw(base)
        dr.ellipse([(FOOT_X - 7) * scale, (FOOT_Y - 2) * scale, (FOOT_X + 7) * scale, (FOOT_Y + 2) * scale], fill=(34, 40, 52, 255))
        up = im.resize((w, h), Image.Resampling.NEAREST)
        base.alpha_composite(up)
        gif_frames.append(base.convert("P", palette=Image.Palette.ADAPTIVE, colors=128))
    dur_ms = int(round(1000.0 / fps))
    durs = [dur_ms] * len(gif_frames)
    durs[-1] = int(dur_ms * 2.2)
    gif_frames[0].save(out_path, save_all=True, append_images=gif_frames[1:], duration=durs, loop=0, disposal=2)


def build_overview_sheet(built: list[dict]):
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
    dr.text((16, 14), "ASTELLA · 세피리아 메인라인 · 02 랜스 창기사(드래곤 브레이커) 9키 스킬 애니메이션 17종", fill=(255, 206, 114, 255), font=f_title)
    dr.text((16, 44), "네이티브 64×64px (무크롭 2× 풀프레임 검수) · 발 피벗 (32, 47) · 4대각 방향(FR/FL/BL/BR) · Quality-5 본체 + 성전 콘 랜스 & 시안1 방패", fill=(182, 198, 224, 255), font=f_sub)

    for idx, item in enumerate(built):
        c, r = idx % cols, idx // cols
        x0 = 14 + c * (cw + 14)
        y0 = 74 + r * (ch + 10)
        dr.rounded_rectangle([x0, y0, x0 + cw, y0 + ch], radius=10, fill=(28, 34, 48, 255), outline=(92, 82, 112, 255))

        kcol = (248, 152, 66, 255) if item["key"] in ("1", "2", "3", "V") else ((114, 206, 252, 255) if item["key"] in ("4", "Space", "R") else (238, 198, 96, 255))
        kw = 50 if len(item["key"]) > 2 else 30
        dr.rounded_rectangle([x0 + 10, y0 + 8, x0 + 10 + kw, y0 + 28], radius=5, fill=kcol)
        dr.text((x0 + 16, y0 + 10), item["key"], fill=(18, 16, 28, 255), font=f_name)
        dr.text((x0 + 18 + kw, y0 + 9), f"{item['ko']}  ({item['sub']} · {item['frameCount']}F · {int(item['fps'])}fps)", fill=(248, 244, 236, 255), font=f_name)
        dr.text((x0 + 12, y0 + 32), item["desc"][:96], fill=(176, 194, 218, 255), font=f_tag)

        fr_frames = item["_frames"]["front_right"]
        n = len(fr_frames)
        picks = list(range(n)) if n <= 6 else ([0, 1, 2, 3, 4, 6] if n == 8 else [0, 1, 2, 3, 4, 5])
        box_w = 128
        for pi, fi in enumerate(picks[:6]):
            bx = x0 + 12 + pi * (box_w + 6)
            by = y0 + 52
            is_peak = (fi == item["peakFrame"])
            dr.rounded_rectangle([bx, by, bx + box_w, by + 138], radius=6,
                fill=(46, 54, 70, 255) if not is_peak else (62, 54, 68, 255),
                outline=(248, 152, 66, 255) if is_peak else (74, 88, 112, 255), width=2 if is_peak else 1)
            dr.ellipse([bx + 48, by + 92, bx + 80, by + 100], fill=(32, 38, 52, 255))
            full_2x = fr_frames[fi].resize((128, 128), Image.Resampling.NEAREST)
            img.alpha_composite(full_2x, (bx, by + 2))
            lbl = f"F{fi} ★" if is_peak else f"F{fi}"
            dr.text((bx + 5, by + 122), lbl, fill=(255, 214, 120, 255) if is_peak else (178, 192, 212, 255), font=f_tag)

    out_p = OUT_ROOT / "Preview-LanceKnight-Skills-All17.png"
    img.convert("RGB").save(out_p)
    print("Saved master overview sheet:", out_p)


def build_4dir_audit_sheet(built: list[dict]):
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
    dr.text((16, 14), "ASTELLA · 02 랜스 창기사 스킬 17종 대각 4방향(FR · FL · BL · BR) 피크 프레임 검수판 (무크롭 2×)", fill=(255, 206, 114, 255), font=f_hdr)

    for idx, item in enumerate(built):
        c, r = idx % cols, idx // cols
        x0 = 14 + c * (cw + 14)
        y0 = 56 + r * (ch + 8)
        dr.rounded_rectangle([x0, y0, x0 + cw, y0 + ch], radius=8, fill=(28, 34, 48, 255), outline=(86, 84, 112, 255))
        dr.text((x0 + 12, y0 + 36), f"[{item['key']}] {item['ko']}", fill=(248, 244, 236, 255), font=f_name)
        dr.text((x0 + 12, y0 + 60), item["sub"], fill=(248, 168, 86, 255), font=f_sub)
        dr.text((x0 + 12, y0 + 80), f"{item['frameCount']}F · Peak F{item['peakFrame']}", fill=(156, 182, 212, 255), font=f_sub)

        pf = item["peakFrame"]
        for di, (dk, dko, dshort) in enumerate(DIRS):
            sx = x0 + 166 + di * 134
            dr.rounded_rectangle([sx, y0 + 8, sx + 128, y0 + 144], radius=6, fill=(46, 54, 70, 255), outline=(82, 98, 126, 255))
            full_2x = item["_frames"][dk][pf].resize((128, 128), Image.Resampling.NEAREST)
            img.alpha_composite(full_2x, (sx, y0 + 14))
            dr.text((sx + 5, y0 + 10), dshort, fill=(236, 226, 196, 255), font=f_sub)

    out_p = OUT_ROOT / "Preview-LanceKnight-Skills-4Dir.png"
    img.convert("RGB").save(out_p)
    print("Saved 4-dir peak audit sheet:", out_p)


def build_vfx_overview_sheet(built_vfx: list[dict]):
    f_title = load_font(22, bold=True)
    f_sub = load_font(13, bold=False)
    f_name = load_font(14, bold=True)
    f_tag = load_font(11, bold=False)

    cw, ch = 1090, 194
    W = 28 + cw
    H = 78 + len(built_vfx) * (ch + 10) + 16
    img = Image.new("RGBA", (W, H), (18, 22, 32, 255))
    dr = ImageDraw.Draw(img)
    dr.text((16, 14), "ASTELLA · 02 랜스 창기사(드래곤 브레이커) 분리형 타겟·아군 VFX 9종 (순수 도트 96×96 · 24F @ 24fps)", fill=(255, 206, 114, 255), font=f_title)
    dr.text((16, 44), "용광로 기어 · 1px 아웃라인 압축 관통탄/용격포 말뚝 · 용암 균열 · 아군 발밑 화룡 비늘 수호막 (24프레임 중 8키프레임 샘플)", fill=(182, 206, 232, 255), font=f_sub)

    for idx, item in enumerate(built_vfx):
        x0 = 14
        y0 = 76 + idx * (ch + 10)
        dr.rounded_rectangle([x0, y0, x0 + cw, y0 + ch], radius=10, fill=(28, 34, 48, 255), outline=(104, 88, 118, 255))
        if item["anchor"] == "ally_feet":
            acol, atxt = (118, 236, 174, 255), "아군 발밑"
        elif item["anchor"] == "target_hitbox_closest":
            acol, atxt = (248, 152, 66, 255), "히트박스 최단점"
        else:
            acol, atxt = (114, 206, 252, 255), "투사체→최단점"
        dr.rounded_rectangle([x0 + 12, y0 + 10, x0 + 114, y0 + 30], radius=5, fill=acol)
        dr.text((x0 + 18, y0 + 12), atxt, fill=(18, 16, 28, 255), font=f_tag)
        vres = item.get("res", CANVAS)
        dr.text((x0 + 124, y0 + 10), f"{item['ko']}  ({item['skills']} · {vres}px · {item['frameCount']}F · {int(item['fps'])}fps · 피벗 {item['pivot']})", fill=(248, 244, 236, 255), font=f_name)
        dr.text((x0 + 12, y0 + 34), item["desc"], fill=(176, 198, 222, 255), font=f_tag)

        frames = item["_frames"]
        n = len(frames)
        if n > 8:
            picks = [0, 3, 6, 8, 10, 13, 16, 20] if item["anchor"] == "projectile_to_target" else [0, 3, 6, 9, 12, 15, 18, 21]
        else:
            picks = list(range(n))
        for si, fi in enumerate(picks):
            im = frames[fi]
            bx = x0 + 12 + si * 134
            by = y0 + 54
            dr.rounded_rectangle([bx, by, bx + 128, by + 132], radius=6, fill=(40, 48, 64, 255), outline=(74, 92, 120, 255))
            px = int(round(item["pivot"][0] * 128 / vres))
            py = int(round(item["pivot"][1] * 128 / vres))
            dr.line([(bx + px - 6, by + py), (bx + px + 6, by + py)], fill=(242, 108, 108, 180), width=1)
            dr.line([(bx + px, by + py - 6), (bx + px, by + py + 6)], fill=(242, 108, 108, 180), width=1)
            thumb = im.resize((128, 128), Image.Resampling.NEAREST)
            img.alpha_composite(thumb, (bx, by + 2))
            dr.text((bx + 5, by + 116), f"F{fi}", fill=(208, 220, 238, 255), font=f_tag)

    out_p = OUT_ROOT / "Preview-LanceKnight-VFX-All9.png"
    img.convert("RGB").save(out_p)
    print("Saved 9 standalone VFX overview sheet:", out_p)


def build_interactive_viewer(
    built: list[dict],
    built_vfx: list[dict],
    idle_fr: list[Image.Image],
    idle_fl: list[Image.Image],
    idle_bl: list[Image.Image],
    idle_br: list[Image.Image],
):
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
    vfx_payload = [
        {
            "slug": v["slug"], "ko": v["ko"], "en": v["en"], "skills": v["skills"],
            "fps": v["fps"], "frameCount": v["frameCount"], "res": v.get("res", CANVAS),
            "pivot": v["pivot"], "layer": v["layer"], "anchor": v["anchor"],
            "persist": v["persist"], "seamlessLoop": bool(v.get("seamlessLoop", False)),
            "impactStartFrame": int(v.get("impactStartFrame", 2)),
            "pixelArt": bool(v.get("pixelArt", True)), "desc": v["desc"],
            "sheet": to_data_uri(v["_sheet"]),
        }
        for v in built_vfx
    ]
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
<title>ASTELLA · 02 랜스 창기사(드래곤 브레이커) 세피리아 9키 스킬 &amp; 히트박스 최단점 VFX</title>
<style>
  * {{ box-sizing: border-box; }}
  body {{
    margin: 0; padding: 18px 20px 36px;
    background: #121520; color: #eceef5;
    font-family: "Malgun Gothic", "Apple SD Gothic Neo", sans-serif;
    width: 920px; margin-left: auto; margin-right: auto;
  }}
  h1 {{ margin: 0 0 6px; font-size: 21px; color: #ffce72; }}
  .sub {{ color: #a4b5cf; font-size: 12.5px; margin-bottom: 14px; line-height: 1.5; }}
  h2 {{ margin: 20px 0 10px; font-size: 15.5px; color: #ffb866; border-bottom: 1px solid #353048; padding-bottom: 5px; }}
  .panel {{
    background: #1b2030; border: 1px solid #3a3852; border-radius: 12px; padding: 14px; margin-bottom: 14px;
  }}
  .sandbox-wrap {{ display: flex; gap: 14px; align-items: stretch; }}
  .stage-col {{ flex: 0 0 440px; }}
  canvas#arena {{
    display: block; border-radius: 10px; border: 1px solid #4c4666;
    image-rendering: pixelated; background: #262b3d; cursor: crosshair;
  }}
  .stage-hint {{ font-size: 11px; color: #9db0cc; margin-top: 5px; }}
  .ctrl-col {{ flex: 1; display: flex; flex-direction: column; gap: 7px; }}
  .info-box {{
    background: #131724; border: 1px solid #343652; border-radius: 8px; padding: 9px 11px; min-height: 86px;
  }}
  .info-title {{ font-size: 14.5px; font-weight: 700; color: #ffd47e; margin-bottom: 3px; }}
  .info-meta {{ font-size: 11px; color: #ff9d6e; margin-bottom: 3px; }}
  .info-desc {{ font-size: 11.5px; color: #c7d4e8; line-height: 1.4; }}
  .row {{ display: flex; flex-wrap: wrap; gap: 5px; align-items: center; }}
  .lbl-sm {{ font-size: 11px; color: #9db0cc; font-weight: 700; margin-right: 2px; }}
  button {{
    background: #272d44; color: #e4ebf7; border: 1px solid #484b70; border-radius: 6px;
    padding: 4px 8px; font-size: 11.5px; cursor: pointer; font-family: inherit;
  }}
  button:hover {{ background: #353d5c; }}
  button.active {{ background: #f29a42; color: #16131f; border-color: #ffd37d; font-weight: 700; }}
  .hotbar {{ display: grid; grid-template-columns: repeat(9, 1fr); gap: 6px; margin-top: 10px; }}
  .hk {{
    background: #1e2336; border: 1px solid #484a6e; border-radius: 8px; padding: 7px 4px;
    text-align: center; cursor: pointer; transition: transform .06s;
  }}
  .hk:hover {{ background: #2d334f; border-color: #f4a24e; }}
  .hk.active {{ background: #3d2c26; border-color: #ffca74; box-shadow: 0 0 0 1px #ffca74 inset; }}
  .hk kbd {{
    display: inline-block; background: #f49b44; color: #151220; font-weight: 800;
    font-size: 11px; padding: 1px 6px; border-radius: 4px; margin-bottom: 4px;
  }}
  .hk .hname {{ font-size: 11px; color: #eef2fa; font-weight: 700; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }}
  .hk .hsub {{ font-size: 9.5px; color: #98aecb; margin-top: 2px; }}
  .toolbar {{
    display: flex; flex-wrap: wrap; gap: 6px; align-items: center; margin-bottom: 10px;
    background: #191f2e; border: 1px solid #353852; padding: 8px 10px; border-radius: 9px;
  }}
  .sep {{ width: 1px; height: 20px; background: #3d4160; margin: 0 4px; }}
  .grid {{ display: grid; grid-template-columns: repeat(2, 1fr); gap: 10px; }}
  .card {{ background: #1b2030; border: 1px solid #363954; border-radius: 10px; padding: 10px; }}
  .card-hd {{ display: flex; align-items: center; gap: 6px; margin-bottom: 5px; }}
  .badge {{ background: #f49b44; color: #161321; font-weight: 800; font-size: 11px; padding: 2px 7px; border-radius: 4px; }}
  .vbadge {{ background: #3b2632; color: #ffb488; border: 1px solid #8a4a44; font-size: 10px; padding: 1px 6px; border-radius: 4px; }}
  .cname {{ font-size: 13.5px; font-weight: 700; color: #f6f4ec; }}
  .csub {{ font-size: 11px; color: #94aac8; margin-left: auto; }}
  .cdesc {{ font-size: 11px; color: #aebfd8; margin-bottom: 8px; line-height: 1.35; }}
  .card-body {{ display: flex; gap: 10px; align-items: center; }}
  .prev-box {{
    width: 138px; height: 138px; border-radius: 8px; border: 1px solid #444768;
    display: flex; align-items: center; justify-content: center; flex-shrink: 0; position: relative;
  }}
  .prev-box img {{ image-rendering: pixelated; }}
  .fbadge {{
    position: absolute; bottom: 4px; right: 6px; font-size: 10px; color: #ffd78a;
    background: rgba(16, 20, 32, 0.78); padding: 1px 5px; border-radius: 4px;
  }}
  .strip-col {{ flex: 1; display: flex; flex-direction: column; gap: 5px; }}
  .strip {{ display: flex; flex-wrap: wrap; gap: 3px; }}
  .thumb {{
    width: 48px; height: 48px; border-radius: 5px; border: 1px solid #3c4060;
    display: flex; align-items: center; justify-content: center; cursor: pointer; position: relative;
  }}
  .thumb.cur {{ border-color: #ffca74; box-shadow: 0 0 0 1px #ffca74 inset; }}
  .thumb img {{ width: 44px; height: 44px; image-rendering: pixelated; }}
</style>
</head>
<body>
  <h1>ASTELLA · 02 랜스 창기사(드래곤 브레이커) 9키 스킬 &amp; 히트박스 최단점 VFX</h1>
  <div class="sub">
    메인라인 <b>Playable12-Sephiria-Tiny</b> · <b>산탄/연쇄 포격 · 압축 관통탄 · 용격포 말뚝 · 지축 용암 균열 · 노심 잔열 장판 · 황혼의 종말 대포격</b>을 본체에서 분리해 <b>대상 히트박스 최단점(ClosestPoint)</b>에 스폰합니다.<br/>
    키보드 <b>1 2 3 4 Q R F V Space</b> 시전 · <b>아레나 클릭/드래그</b>로 타겟 히트박스 이동 테스트!
  </div>

  <div class="panel">
    <div class="sandbox-wrap">
      <div class="stage-col">
        <canvas id="arena" width="440" height="270" style="width:440px;height:270px;"></canvas>
        <div class="stage-hint">💡 아레나 클릭/드래그로 보스·허수아비 위치를 옮기면 <b>★ 히트박스 최단점</b>에 폭발·장판·투사체가 정확히 꽂힙니다.</div>
      </div>
      <div class="ctrl-col">
        <div class="info-box">
          <div class="info-title" id="sbTitle">대기 상태 (Idle) — 9키 버튼이나 키보드를 눌러 시전하세요</div>
          <div class="info-meta" id="sbMeta">타겟: 대형 보스 히트박스 · ★ 최단점 스폰 활성화 · [1] 연타 용아 창술 3단 콤보!</div>
          <div class="info-desc" id="sbDesc">창끝 밀착 찌르기/할퀴기 스미어, 용격포/관통탄 투사체, 연쇄 포격·노심 배출·황혼의 종말이 히트박스 최단점에 스폰되는지 확인하세요.</div>
        </div>
        <div class="row">
          <span class="lbl-sm">타겟</span>
          <button class="tbtn active" data-t="boss">대형 보스 히트박스</button>
          <button class="tbtn" data-t="dummy">소형 허수아비</button>
          <button id="btnHitbox" class="active">히트박스/최단점 표시</button>
          <button id="btnClearZone">노심 장판 지우기</button>
        </div>
        <div class="row">
          <span class="lbl-sm">2번 교체</span>
          <button class="v2btn active" data-s="04_key2_scatter_combo">산탄 연격</button>
          <button class="v2btn" data-s="05_key2_pierce_combo">관통 연격</button>
          <button class="v2btn" data-s="06_key2_shatter_combo">파쇄 연격</button>
        </div>
        <div class="row">
          <span class="lbl-sm">3번 교체</span>
          <button class="v3btn active" data-s="07_key3_emergency_reload">긴급 장전</button>
          <button class="v3btn" data-s="08_key3_wyrmstake_cannon">용격포 사출</button>
          <button class="v3btn" data-s="09_key3_scale_release">비늘 방출</button>
        </div>
        <div class="row">
          <span class="lbl-sm">R 기원</span>
          <button class="vrbtn active" data-s="13_keyR1_chain_shelling">포격(연쇄)</button>
          <button class="vrbtn" data-s="14_keyR2_twilight_dance">홍련(연무)</button>
          <button class="vrbtn" data-s="15_keyR3_core_vent">가마(노심)</button>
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
      <div class="hk" data-slot="1"><kbd>1</kbd><div class="hname" id="hk1">용아 찌르기</div><div class="hsub">용아 창술 3단</div></div>
      <div class="hk" data-slot="2"><kbd>2</kbd><div class="hname" id="hk2">산탄 연격</div><div class="hsub">2번 콤보</div></div>
      <div class="hk" data-slot="3"><kbd>3</kbd><div class="hname" id="hk3">긴급 장전</div><div class="hsub">보조 기술</div></div>
      <div class="hk" data-slot="4"><kbd>4</kbd><div class="hname">용의 역린</div><div class="hsub">카운터</div></div>
      <div class="hk" data-slot="Q"><kbd>Q</kbd><div class="hname">화룡 비늘갑주</div><div class="hsub">개인 방어</div></div>
      <div class="hk" data-slot="R"><kbd>R</kbd><div class="hname" id="hkR">연쇄 포격</div><div class="hsub">기원 핵심</div></div>
      <div class="hk" data-slot="F"><kbd>F</kbd><div class="hname">황혼의 도전</div><div class="hsub">도발/인계</div></div>
      <div class="hk" data-slot="V"><kbd>V</kbd><div class="hname">황혼의 종말</div><div class="hsub">필살기</div></div>
      <div class="hk" data-slot="Space"><kbd>Space</kbd><div class="hname">화염 추진</div><div class="hsub">지상 제트</div></div>
    </div>
  </div>

  <h2>1. 분리형 타겟·필드 VFX 9종 (대상 히트박스 최단점 스폰용 독립 시트)</h2>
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

const cache = {{ idle: new Image(), skills: {{}}, vfxSheet: {{}} }};
cache.idle.src = IDLE_SHEET;
for (const s of SKILLS) {{
  const im = new Image(); im.src = s.sheet; cache.skills[s.slug] = im;
}}
for (const v of VFXS) {{
  const im = new Image(); im.src = v.sheet;
  cache.vfxSheet[v.slug] = im;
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

const HERO_X = 165, HERO_Y = 174;
let targetMode = "boss";
let targetX = 310, targetY = 162;
let showHitbox = true;
let draggingTarget = false;
let sbDir = "front_right";
let sel2 = "04_key2_scatter_combo";
let sel3 = "07_key3_emergency_reload";
let selR = "13_keyR1_chain_shelling";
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

let liveVfx = [];
let persistentZones = [];

const COMBO1 = ["01_key1_1_dragonfang_thrust", "02_key1_2_flame_claw", "03_key1_3_dragonvein_reload"];

function getTargetRadius() {{
  return targetMode === "boss" ? {{ rx: 58, ry: 26 }} : {{ rx: 24, ry: 11 }};
}}

function closestPointOnTargetHitbox() {{
  const {{ rx, ry }} = getTargetRadius();
  const dx = HERO_X - targetX;
  const dy = HERO_Y - targetY;
  const norm = Math.hypot(dx / rx, dy / ry);
  if (norm <= 1.0) return {{ x: HERO_X, y: HERO_Y }};
  return {{ x: Math.round(targetX + (dx / norm)), y: Math.round(targetY + (dy / norm)) }};
}}

function faceTarget() {{
  const dx = targetX - HERO_X;
  const dy = targetY - HERO_Y;
  sbDir = dy >= 0 ? (dx >= 0 ? "front_right" : "front_left") : (dx >= 0 ? "back_right" : "back_left");
  document.querySelectorAll(".dbtn").forEach(b => b.classList.toggle("active", b.dataset.d === sbDir));
}}

function spawnSkillVfx(skill) {{
  if (!skill.vfx) return;
  const spec = VFX_BY_SLUG[skill.vfx.slug];
  if (!spec) return;
  if (spec.anchor === "ally_feet") {{
    if (spec.persist) {{
      if (persistentZones.length >= 2) persistentZones.shift();
      persistentZones.push({{ spec, x: HERO_X, y: HERO_Y, fi: 0, acc: 0, loopMode: false }});
    }} else {{
      liveVfx.push({{ spec, flip: false, x: HERO_X, y: HERO_Y, hit: true, fi: 0, acc: 0 }});
    }}
    return;
  }}
  const cp = closestPointOnTargetHitbox();
  if (spec.anchor === "projectile_to_target") {{
    const flip = cp.x < HERO_X;
    liveVfx.push({{
      spec, flip,
      x: HERO_X + (flip ? -30 : 30), y: HERO_Y - 22,
      sx: HERO_X + (flip ? -30 : 30), sy: HERO_Y - 22,
      tx: cp.x, ty: cp.y - 18,
      progress: 0, travelDur: 0.17, hit: false, fi: 0, acc: 0,
    }});
  }} else if (spec.persist) {{
    if (persistentZones.length >= 2) persistentZones.shift();
    persistentZones.push({{ spec, x: cp.x, y: cp.y, fi: 0, acc: 0, loopMode: false }});
    dummyShake = 0.24;
  }} else {{
    const flip = cp.x < HERO_X;
    liveVfx.push({{ spec, flip, x: cp.x, y: cp.y, hit: true, fi: 0, acc: 0 }});
    dummyShake = 0.26;
  }}
}}

function triggerSkill(slug) {{
  const s = BY_SLUG[slug];
  if (!s) return;
  activeSkill = s; activeFrame = 0; activeTimer = 0; vfxFiredThisCast = false;
  const vspec = s.vfx ? VFX_BY_SLUG[s.vfx.slug] : null;
  const vtxt = vspec ? (vspec.anchor === "ally_feet" ? ` · 💚 분리 VFX(${{vspec.ko}}) → 아군 발밑` : ` · 🎯 분리 VFX(${{vspec.ko}}) → 히트박스 최단점`) : " · 본체 자체 연출";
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
  else if (slot === "4") triggerSkill("10_key4_dragons_reverse_scale");
  else if (slot === "Q") triggerSkill("11_keyQ_wyrm_scale_armor");
  else if (slot === "R") triggerSkill(selR);
  else if (slot === "F") triggerSkill("16_keyF_twilight_challenge");
  else if (slot === "V") triggerSkill("17_keyV_twilight_end");
  else if (slot === "Space") triggerSkill("12_keySpace_flame_propulsion");
}}

const vfxGrid = document.getElementById("vfxGrid");
const vfxCardStates = [];
for (const v of VFXS) {{
  const card = document.createElement("div");
  card.className = "card";
  const atxt = v.anchor === "ally_feet" ? "💚 아군 발밑" : (v.anchor === "target_hitbox_closest" ? "🎯 히트박스 최단점" : "🚀 투사체→최단점");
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
  const mainCtx = mainCv.getContext("2d"); mainCtx.imageSmoothingEnabled = false;
  const fbadge = card.querySelector(".fbadge");
  const prevBox = card.querySelector(".prev-box");
  const strip = card.querySelector(".strip");
  const st = {{ v, fi: 0, acc: 0, mainCv, mainCtx, fbadge, prevBox, thumbs: [] }};
  const nThumbs = Math.min(v.frameCount, 8);
  for (let ti = 0; ti < nThumbs; ti++) {{
    const fi = v.frameCount > 8 ? Math.round(ti * (v.frameCount - 1) / 7) : ti;
    const th = document.createElement("div");
    th.className = "thumb"; th.style.background = cardBg;
    const tc = document.createElement("canvas");
    tc.width = 44; tc.height = 44; tc.style.cssText = "width:44px;height:44px;image-rendering:pixelated;";
    th.appendChild(tc);
    th.onclick = () => {{ playAll = false; document.getElementById("btnPlayAll").classList.remove("active"); document.getElementById("btnPlayAll").textContent = "⏸ 일시정지"; st.fi = fi; renderVfxCard(st); }};
    strip.appendChild(th);
    st.thumbs.push({{ el: th, cv: tc, fi }});
  }}
  cache.vfxSheet[v.slug].addEventListener("load", () => {{
    for (const t of st.thumbs) {{
      const tctx = t.cv.getContext("2d"); tctx.imageSmoothingEnabled = false;
      tctx.clearRect(0, 0, 44, 44);
      tctx.drawImage(cache.vfxSheet[v.slug], t.fi * v.res, 0, v.res, v.res, 0, 0, 44, 44);
    }}
    renderVfxCard(st);
  }});
  vfxGrid.appendChild(card); vfxCardStates.push(st); renderVfxCard(st);
}}
function renderVfxCard(st) {{
  const sh = cache.vfxSheet[st.v.slug];
  st.mainCtx.imageSmoothingEnabled = false;
  st.mainCtx.clearRect(0, 0, 128, 128);
  if (sh && sh.complete && sh.naturalWidth > 0) {{
    st.mainCtx.drawImage(sh, st.fi * st.v.res, 0, st.v.res, st.v.res, 0, 0, 128, 128);
  }}
  st.fbadge.textContent = `F${{st.fi}}`;
  st.thumbs.forEach(t => t.el.classList.toggle("cur", Math.abs(t.fi - st.fi) <= (st.v.frameCount > 8 ? 1 : 0)));
}}

const grid = document.getElementById("skillGrid");
const cardStates = [];
for (const s of SKILLS) {{
  const card = document.createElement("div");
  card.className = "card";
  const vtag = s.vfx ? `<span class="vbadge">🎯 최단점 VFX</span>` : "";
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
    th.className = "thumb"; th.style.background = cardBg;
    const tcv = document.createElement("canvas");
    tcv.width = 44; tcv.height = 44; tcv.style.cssText = "width:44px;height:44px;image-rendering:pixelated;";
    th.appendChild(tcv);
    th.onclick = () => {{ playAll = false; document.getElementById("btnPlayAll").classList.remove("active"); document.getElementById("btnPlayAll").textContent = "⏸ 일시정지"; st.fi = i; renderCard(st); }};
    strip.appendChild(th);
    st.thumbs.push({{ el: th, ctx: tcv.getContext("2d"), fi: i }});
  }}
  card.querySelector(".trybtn").onclick = () => {{ triggerSkill(s.slug); window.scrollTo({{ top: 0, behavior: "smooth" }}); }};
  grid.appendChild(card); cardStates.push(st);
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

const cv = document.getElementById("arena");
const ctx = cv.getContext("2d");
ctx.imageSmoothingEnabled = false;

function drawVfxSprite(vfxObj, worldPx = 288) {{
  const sh = cache.vfxSheet[vfxObj.spec.slug];
  if (!sh || !sh.complete || sh.naturalWidth === 0) return;
  const res = vfxObj.spec.res || 64;
  const fi = Math.min(vfxObj.fi, vfxObj.spec.frameCount - 1);
  const scale = worldPx / res;
  const pvX = vfxObj.spec.pivot[0];
  const pvY = vfxObj.spec.pivot[1];
  ctx.save();
  ctx.imageSmoothingEnabled = false;
  if (vfxObj.flip) {{
    ctx.translate(Math.round(vfxObj.x), Math.round(vfxObj.y));
    ctx.scale(-1, 1);
    ctx.drawImage(sh, fi * res, 0, res, res, Math.round(-pvX * scale), Math.round(-pvY * scale), worldPx, worldPx);
  }} else {{
    ctx.drawImage(sh, fi * res, 0, res, res, Math.round(vfxObj.x - pvX * scale), Math.round(vfxObj.y - pvY * scale), worldPx, worldPx);
  }}
  ctx.restore();
}}

function drawArena() {{
  ctx.fillStyle = "#1f2334"; ctx.fillRect(0, 0, 440, 270);
  ctx.fillStyle = "#2b3046"; ctx.fillRect(14, 16, 412, 238);
  ctx.strokeStyle = "#3a415e"; ctx.lineWidth = 2;
  for (let x = 64; x < 420; x += 50) {{ ctx.beginPath(); ctx.moveTo(x, 16); ctx.lineTo(x, 254); ctx.stroke(); }}
  for (let y = 56; y < 250; y += 44) {{ ctx.beginPath(); ctx.moveTo(14, y); ctx.lineTo(426, y); ctx.stroke(); }}
  ctx.strokeStyle = "rgba(248,142,66,0.22)"; ctx.lineWidth = 2;
  ctx.beginPath(); ctx.ellipse(220, 165, 130, 50, 0, 0, Math.PI * 2); ctx.stroke();

  const {{ rx, ry }} = getTargetRadius();
  const cp = closestPointOnTargetHitbox();
  const shakeX = dummyShake > 0 ? ((Math.floor(dummyShake * 45) % 2 === 0) ? 4 : -4) : 0;

  if (showHitbox) {{
    ctx.save();
    ctx.fillStyle = "rgba(232, 82, 104, 0.16)";
    ctx.strokeStyle = "rgba(255, 118, 134, 0.85)";
    ctx.lineWidth = 2; ctx.setLineDash([5, 4]);
    ctx.beginPath(); ctx.ellipse(targetX, targetY, rx, ry, 0, 0, Math.PI * 2); ctx.fill(); ctx.stroke();
    ctx.strokeStyle = "rgba(255, 206, 114, 0.55)"; ctx.lineWidth = 1.5;
    ctx.beginPath(); ctx.moveTo(HERO_X, HERO_Y); ctx.lineTo(cp.x, cp.y); ctx.stroke();
    ctx.restore();
  }}

  for (const z of persistentZones) drawVfxSprite(z, 288);
  for (const v of liveVfx) if (v.spec.layer === "ground") drawVfxSprite(v, 288);

  const drawTarget = () => {{
    ctx.fillStyle = "rgba(12,16,26,0.52)";
    ctx.beginPath(); ctx.ellipse(targetX + shakeX, targetY, rx * 0.82, ry * 0.72, 0, 0, Math.PI * 2); ctx.fill();
    if (targetMode === "boss") {{
      ctx.fillStyle = dummyShake > 0 ? "#ffd994" : "#4a3350";
      ctx.fillRect(targetX - 34 + shakeX, targetY - 68, 68, 66);
      ctx.strokeStyle = "#140f1e"; ctx.lineWidth = 3;
      ctx.strokeRect(targetX - 34 + shakeX, targetY - 68, 68, 66);
      ctx.fillStyle = dummyShake > 0 ? "#ffffff" : "#e36b84";
      ctx.fillRect(targetX - 18 + shakeX, targetY - 46, 12, 10);
      ctx.fillRect(targetX + 6 + shakeX, targetY - 46, 12, 10);
      ctx.fillStyle = "#f49b44";
      ctx.fillRect(targetX - 12 + shakeX, targetY - 76, 24, 8);
      ctx.fillStyle = "#f0c8cf"; ctx.font = "bold 11px Malgun Gothic"; ctx.textAlign = "center";
      ctx.fillText("보스 히트박스 (드래그 이동)", targetX + shakeX, targetY - 82);
    }} else {{
      ctx.fillStyle = dummyShake > 0 ? "#ffd994" : "#6c485c";
      ctx.fillRect(targetX - 12 + shakeX, targetY - 38, 24, 36);
      ctx.strokeStyle = "#161120"; ctx.lineWidth = 2;
      ctx.strokeRect(targetX - 12 + shakeX, targetY - 38, 24, 36);
      ctx.fillStyle = dummyShake > 0 ? "#ffffff" : "#d96c7c";
      ctx.fillRect(targetX - 5 + shakeX, targetY - 26, 10, 10);
      ctx.fillStyle = "#b4c3db"; ctx.font = "10.5px Malgun Gothic"; ctx.textAlign = "center";
      ctx.fillText("허수아비", targetX + shakeX, targetY - 44);
    }}
  }};

  const drawHero = () => {{
    ctx.fillStyle = "rgba(10,14,24,0.52)";
    ctx.beginPath(); ctx.ellipse(HERO_X, HERO_Y, 21, 7, 0, 0, Math.PI * 2); ctx.fill();
    const sh = activeSkill ? cache.skills[activeSkill.slug] : cache.idle;
    drawCharFrame(ctx, sh, sbDir, activeSkill ? activeFrame : idleFrame, HERO_X - 96, HERO_Y - 141, 192);
  }};

  if (targetY < HERO_Y) {{ drawTarget(); drawHero(); }} else {{ drawHero(); drawTarget(); }}

  for (const v of liveVfx) if (v.spec.layer !== "ground") drawVfxSprite(v, 288);

  if (showHitbox) {{
    ctx.fillStyle = "#ffce72"; ctx.strokeStyle = "#181222"; ctx.lineWidth = 2;
    ctx.beginPath(); ctx.arc(cp.x, cp.y, 4.5, 0, Math.PI * 2); ctx.fill(); ctx.stroke();
    ctx.fillStyle = "#ffd98a"; ctx.font = "bold 10px Malgun Gothic"; ctx.textAlign = "center";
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
      if (activeFrame === activeSkill.hitFrame && !activeSkill.vfx && !["Q", "Space", "F"].includes(activeSkill.key)) {{
        dummyShake = 0.22;
      }}
      if (activeFrame >= activeSkill.frameCount) {{ activeSkill = null; activeFrame = 0; }}
    }}
  }} else {{
    idleTimer += dt;
    if (idleTimer >= 1.0 / 6.0) {{ idleTimer -= 1.0 / 6.0; idleFrame = (idleFrame + 1) % 4; }}
  }}

  for (let i = liveVfx.length - 1; i >= 0; i--) {{
    const v = liveVfx[i];
    if (!v.hit) {{
      const impStart = v.spec.impactStartFrame || 2;
      v.progress += (dt * speed) / v.travelDur;
      if (v.progress >= 1.0) {{
        v.progress = 1.0; v.hit = true; v.x = v.tx; v.y = v.ty; v.fi = impStart; v.acc = 0; dummyShake = 0.26;
      }} else {{
        v.x = v.sx + (v.tx - v.sx) * v.progress;
        v.y = v.sy + (v.ty - v.sy) * v.progress;
        v.fi = Math.min(impStart - 1, Math.floor(v.progress * impStart));
      }}
    }} else {{
      v.acc += dt * speed;
      if (v.acc >= 1.0 / v.spec.fps) {{
        v.acc -= 1.0 / v.spec.fps;
        v.fi += 1;
        if (v.fi >= v.spec.frameCount) liveVfx.splice(i, 1);
      }}
    }}
  }}

  for (const z of persistentZones) {{
    z.acc += dt * speed;
    if (z.acc >= 1.0 / z.spec.fps) {{
      z.acc -= 1.0 / z.spec.fps;
      if (z.spec.seamlessLoop) {{
        z.fi = (z.fi + 1) % z.spec.frameCount;
      }} else {{
        z.fi += 1;
        if (!z.loopMode && z.fi >= 6) {{ z.loopMode = true; z.fi = 3; }}
        else if (z.loopMode && z.fi >= 7) {{ z.fi = 3; }}
      }}
    }}
  }}

  drawArena();

  if (playAll) {{
    for (const st of vfxCardStates) {{
      st.acc += dt * speed;
      const step = 1.0 / st.v.fps;
      if (st.acc >= (st.fi === st.v.frameCount - 1 ? step * 2.2 : step)) {{
        st.acc = 0; st.fi = (st.fi + 1) % st.v.frameCount; renderVfxCard(st);
      }}
    }}
    for (const st of cardStates) {{
      st.acc += dt * speed;
      const step = 1.0 / st.s.fps;
      const hold = (st.fi === st.s.frameCount - 1) ? step * 2.4 : step;
      if (st.acc >= hold) {{ st.acc -= hold; st.fi = (st.fi + 1) % st.s.frameCount; renderCard(st); }}
    }}
  }}
  requestAnimationFrame(tick);
}}
requestAnimationFrame(tick);

function setTargetFromEvent(e) {{
  const r = cv.getBoundingClientRect();
  targetX = Math.max(46, Math.min(394, Math.round((e.clientX - r.left) * (cv.width / r.width))));
  targetY = Math.max(76, Math.min(234, Math.round((e.clientY - r.top) * (cv.height / r.height))));
  faceTarget();
}}
cv.addEventListener("mousedown", e => {{ draggingTarget = true; setTargetFromEvent(e); }});
window.addEventListener("mousemove", e => {{ if (draggingTarget) setTargetFromEvent(e); }});
window.addEventListener("mouseup", () => {{ draggingTarget = false; }});

document.querySelectorAll(".hk").forEach(el => el.onclick = () => pressSlot(el.dataset.slot));
document.querySelectorAll(".tbtn").forEach(btn => btn.onclick = () => {{
  targetMode = btn.dataset.t;
  document.querySelectorAll(".tbtn").forEach(b => b.classList.toggle("active", b === btn));
}});
document.getElementById("btnHitbox").onclick = function() {{ showHitbox = !showHitbox; this.classList.toggle("active", showHitbox); }};
document.getElementById("btnClearZone").onclick = () => {{ persistentZones = []; }};
document.querySelectorAll(".dbtn").forEach(btn => btn.onclick = () => {{
  sbDir = btn.dataset.d;
  document.querySelectorAll(".dbtn").forEach(b => b.classList.toggle("active", b === btn));
}});
document.querySelectorAll(".v2btn").forEach(btn => btn.onclick = () => {{
  sel2 = btn.dataset.s; document.getElementById("hk2").textContent = BY_SLUG[sel2].ko;
  document.querySelectorAll(".v2btn").forEach(b => b.classList.toggle("active", b === btn));
  pressSlot("2");
}});
document.querySelectorAll(".v3btn").forEach(btn => btn.onclick = () => {{
  sel3 = btn.dataset.s; document.getElementById("hk3").textContent = BY_SLUG[sel3].ko;
  document.querySelectorAll(".v3btn").forEach(b => b.classList.toggle("active", b === btn));
  pressSlot("3");
}});
document.querySelectorAll(".vrbtn").forEach(btn => btn.onclick = () => {{
  selR = btn.dataset.s; document.getElementById("hkR").textContent = BY_SLUG[selR].ko;
  document.querySelectorAll(".vrbtn").forEach(b => b.classList.toggle("active", b === btn));
  pressSlot("R");
}});
document.getElementById("btnPlayAll").onclick = function() {{
  playAll = !playAll; this.classList.toggle("active", playAll);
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
  cardStates.forEach(st => {{ st.prevBox.style.background = cardBg; st.thumbs.forEach(t => t.el.style.background = cardBg); }});
  vfxCardStates.forEach(st => {{ st.prevBox.style.background = cardBg; st.thumbs.forEach(t => t.el.style.background = cardBg); }});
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
    for fn in ("index.html", "lance-knight-skills.html"):
        (OUT_ROOT / fn).write_text(html, encoding="utf-8")
    print("Saved interactive 9-key Lance Knight Skills HTML viewer:", OUT_ROOT / "index.html")


def build_equipped_idle_64(assets: dict) -> dict[str, list[Image.Image]]:
    idle_bob = [0, -1, 0, 1]
    res = {}
    for is_back, dk_r, dk_l in [(False, "front_right", "front_left"), (True, "back_right", "back_left")]:
        fr_list = []
        for fi in range(4):
            body_raw = Image.open(CHAR_ROOT / "Idle-4F" / "Frames-24px" / f"02_lance_knight_tiny_{dk_r}_f{fi:02d}.png").convert("RGBA")
            canvas = Image.new("RGBA", (CANVAS, CANVAS), (0, 0, 0, 0))
            ln = assets["lance_idle"]
            sh = assets["shield_back"] if is_back else assets["shield_front"]
            dy = idle_bob[fi]
            if is_back:
                blit_centered(canvas, sh, CX - 7, CY - 3 + dy)
                blit_centered(canvas, ln, CX + 10, CY - 2 + dy)
                canvas.alpha_composite(body_raw, (BX, BY))
            else:
                blit_centered(canvas, ln, CX + 10, CY - 2 + dy)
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
        "character": "02_lance_knight",
        "ko": "랜스 창기사 (드래곤 브레이커)",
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
            "front_right": fr_frames, "front_left": fl_frames,
            "back_left": bl_frames, "back_right": br_frames,
        }
        n_frames = len(fr_frames)

        sheet = Image.new("RGBA", (CANVAS * n_frames, CANVAS * 4), (0, 0, 0, 0))
        for ri, (dk, _, _) in enumerate(DIRS):
            for fi, im in enumerate(dir_frames[dk]):
                im.save(fdir / f"{slug}_{dk}_f{fi:02d}.png", format="PNG")
                sheet.alpha_composite(im, (fi * CANVAS, ri * CANVAS))
        sheet.save(sdir / f"{slug}_4Dir_Sheet.png", format="PNG")
        save_skill_gif(fr_frames, sdir / f"{slug}_FR_3x.gif", fps=spec["fps"], scale=3)

        entry = {
            "slug": slug, "key": spec["key"], "sub": spec["sub"], "category": spec["category"],
            "skillId": spec["skillId"], "ko": spec["ko"], "en": spec["en"], "desc": spec["desc"],
            "frameCount": n_frames, "fps": spec["fps"], "hitFrame": spec["hitFrame"],
            "peakFrame": spec["peakFrame"], "vfx": spec.get("vfx"),
            "sheet4Dir": f"{slug}/{slug}_4Dir_Sheet.png",
            "previewGif3x": f"{slug}/{slug}_FR_3x.gif",
        }
        manifest["skills"].append(entry)
        built.append({**entry, "_frames": dir_frames})
        print(f"  [{spec['key']:5s}] {spec['ko']} ({slug}) -> {n_frames}F x 4dir ({sheet.width}x{sheet.height})")

    vfx_root = OUT_ROOT / "VFX"
    vfx_root.mkdir(parents=True, exist_ok=True)
    built_vfx = []
    vfx_manifest = {
        "character": "02_lance_knight",
        "frameSize": [96, 96],
        "pixelArt": True,
        "spawnRule": "target_hitbox_closest -> Unity targetCollider.ClosestPoint(hero.position); ally_feet -> ally.transform.position",
        "vfx": [],
    }
    for vspec in VFX_SPECS:
        vslug = vspec["slug"]
        vres = int(vspec.get("res", CANVAS))
        vdir = vfx_root / vslug
        vfdir = vdir / f"Frames-{vres}px"
        vfdir.mkdir(parents=True, exist_ok=True)
        vframes = vspec["fn"](assets)
        vn = len(vframes)
        vsheet = Image.new("RGBA", (vres * vn, vres), (0, 0, 0, 0))
        for fi, vim in enumerate(vframes):
            vim.save(vfdir / f"{vslug}_f{fi:02d}.png", format="PNG")
            vsheet.alpha_composite(vim, (fi * vres, 0))
        vsheet.save(vdir / f"{vslug}_Sheet.png", format="PNG")
        ventry = {
            "slug": vslug, "ko": vspec["ko"], "en": vspec["en"], "skills": vspec["skills"],
            "desc": vspec["desc"], "frameCount": vn, "fps": vspec["fps"],
            "frameSize": [vres, vres], "res": vres, "pixelArt": bool(vspec.get("pixelArt", True)),
            "pivotPx": vspec["pivot"],
            "unityPivot": [round(vspec["pivot"][0] / vres, 6), round((vres - vspec["pivot"][1]) / vres, 6)],
            "layer": vspec["layer"], "anchor": vspec["anchor"], "persist": vspec["persist"],
            "seamlessLoop": bool(vspec.get("seamlessLoop", False)),
            "impactStartFrame": int(vspec.get("impactStartFrame", 2)),
            "sheet": f"VFX/{vslug}/{vslug}_Sheet.png",
        }
        vfx_manifest["vfx"].append(ventry)
        built_vfx.append({**ventry, "pivot": vspec["pivot"], "_frames": vframes, "_sheet": vsheet})
        print(f"  [VFX  ] {vspec['ko']} ({vslug}) -> {vn}F ({vsheet.width}x{vsheet.height}, anchor={vspec['anchor']})")

    manifest["vfxManifest"] = "VFX/vfx_manifest.json"
    (vfx_root / "vfx_manifest.json").write_text(json.dumps(vfx_manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    (OUT_ROOT / "skills_manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    build_overview_sheet(built)
    build_4dir_audit_sheet(built)
    build_vfx_overview_sheet(built_vfx)
    build_interactive_viewer(built, built_vfx, idle_64["front_right"], idle_64["front_left"], idle_64["back_left"], idle_64["back_right"])
    print(f"ALL {len(SKILLS)} LANCE KNIGHT SKILLS + {len(VFX_SPECS)} TARGET-HITBOX VFX BUILT SUCCESSFULLY!")


if __name__ == "__main__":
    main()
