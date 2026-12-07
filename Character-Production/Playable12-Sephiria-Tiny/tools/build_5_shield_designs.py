"""
Build 5 distinct Sephiria-style Shield Design Proposals for 01_guardian (수호기사) and 02_lance_knight (랜스 창기사).
Preserves mainline Weapons/ untouched while generating a clean side-by-side comparison pack in:
  Character-Production/Playable12-Sephiria-Tiny/Shield-5Designs/

5 Proposals (each with crisp 1px #100c18 outline, matching Front + Back forged-steel view):
  #1 원화 충실 고딕 윙 카이트 (Gothic Winged Kite — peaked top, double ivory-gold rim, winged golden crest)
  #2 천사 날개장식 에이지스 (Seraph Winged Aegis — flared white-gold angel wings, sapphire star core)
  #3 성전 헤비 타워 쉴드 (Crusader Heavy Tower — tall fortified pavise, steel-gold rivets, bold cross rib)
  #4 마상창 노치 히터 쉴드 (Jousting Bouche Heater — lance-rest notch, gold chevron, sapphire crest)
  #5 성좌 육각 미러 쉴드 (Astral Hex Mirror — hexagonal gold frame, diagonal sapphire-white mirror gleam)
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

REPO_ROOT = Path(__file__).resolve().parents[3]
SEPH_ROOT = REPO_ROOT / "Character-Production" / "Playable12-Sephiria-Tiny"
TOOLS_DIR = SEPH_ROOT / "tools"
OUT_ROOT = SEPH_ROOT / "Shield-5Designs"

sys.path.insert(0, str(TOOLS_DIR))
import build_sephiria_weapons as bw

# Reuse exact Sephiria weapon palette from build_sephiria_weapons.py
OUT    = bw.OUT
SHINE  = bw.SHINE
IVORY  = bw.IVORY
SILV   = bw.SILV
SILV_S = bw.SILV_S
STEEL  = bw.STEEL
NAVY   = bw.NAVY
NAVY_D = bw.NAVY_D
GOLD_L = bw.GOLD_L
GOLD   = bw.GOLD
GOLD_S = bw.GOLD_S
BLUE_L = bw.BLUE_L
BLUE   = bw.BLUE
BLUE_D = bw.BLUE_D
CYAN_L = bw.CYAN_L
WOOD_L = bw.WOOD_L
WOOD   = bw.WOOD
WOOD_D = bw.WOOD_D
DARK_G = bw.DARK_G
EQ_SIZE = bw.EQ_SIZE

put = bw.put
rect = bw.rect
outline = bw.outline
new_buf = bw.new_buf
load_font = bw.load_font


def make_back_from_silhouette(front_im: Image.Image, strap_y: int = 8) -> Image.Image:
    """
    Build a 100% silhouette-matched forged-steel back shield (with dark iron backing & leather arm strap)
    directly from any front shield's interior mask! Guarantees exact front/back shape consistency.
    """
    arr = np.asarray(front_im)
    h, w = arr.shape[:2]
    # Interior pixels = opaque pixels that are NOT the outer dark outline
    is_opaque = arr[:, :, 3] > 0
    is_out = (arr[:, :, 0] == OUT[0]) & (arr[:, :, 1] == OUT[1]) & (arr[:, :, 2] == OUT[2]) & is_opaque
    inner = is_opaque & (~is_out)

    # Erode inner by 1px to distinguish forged-steel rim from recessed dark backing
    eroded = np.zeros_like(inner)
    eroded[1:-1, 1:-1] = (
        inner[1:-1, 1:-1]
        & inner[:-2, 1:-1]
        & inner[2:, 1:-1]
        & inner[1:-1, :-2]
        & inner[1:-1, 2:]
    )
    rim = inner & (~eroded)
    b = new_buf(w, h)

    ys, xs = np.where(inner)
    if len(xs) == 0:
        return front_im.copy()
    x_mid = (xs.min() + xs.max()) / 2.0
    y_mid = (ys.min() + ys.max()) / 2.0

    for y, x in zip(ys, xs):
        if rim[y, x]:
            if y < y_mid - 2 or x < x_mid - 1:
                b[y, x] = SILV
            elif y > y_mid + 2:
                b[y, x] = STEEL
            else:
                b[y, x] = SILV_S
        else:
            b[y, x] = STEEL if (x < x_mid - 1 and y < y_mid) else DARK_G

    # Add crisp horizontal leather forearm strap + central brass buckle across the inner backing
    sy = max(int(ys.min()) + 2, min(int(ys.max()) - 3, strap_y))
    cx = int(round(x_mid))
    for x in range(int(xs.min()) + 1, int(xs.max())):
        if eroded[sy, x]:
            b[sy, x] = WOOD_L if abs(x - cx) <= 2 else WOOD
        if sy + 1 < h and eroded[sy + 1, x]:
            b[sy + 1, x] = WOOD if abs(x - cx) <= 1 else WOOD_D
    if eroded[sy, cx]:
        b[sy, cx] = GOLD
    if cx + 1 < w and eroded[sy, cx + 1]:
        b[sy, cx + 1] = GOLD_L
    if sy + 1 < h and eroded[sy + 1, cx]:
        b[sy + 1, cx] = GOLD_S
    # Vertical metal handle grip studs above/below strap
    if sy - 1 >= 0 and eroded[sy - 1, cx]:
        b[sy - 1, cx] = SILV
    if sy + 2 < h and eroded[sy + 2, cx]:
        b[sy + 2, cx] = STEEL

    return outline(b)


# ==============================================================================
# 5 DISTINCT SHIELD DESIGN PROPOSALS (18x18 canvas -> compact crisp pixel art!)
# ==============================================================================

def draw_shield_p1_gothic_kite() -> Image.Image:
    """
    시안 1: 원화 충실 고딕 윙 카이트 (01_aegis_concept.png 직계!)
    - 상단이 뾰족하게 솟은 다이아-고딕 아치 상단 + 길고 우아한 카이트 하단
    - 순백·황금 이중 베벨 테두리 + 딥 네이비 내면 + 황금 날개 성창 문장!
    """
    b = new_buf(18, 18)
    # Peaked gothic kite silhouette (rows y=2..15, width up to 10px -> 12x16 with 1px outline)
    spans = {
        2:  (8, 10),
        3:  (7, 11),
        4:  (5, 13),
        5:  (4, 14),
        6:  (4, 14),
        7:  (4, 14),
        8:  (4, 14),
        9:  (5, 13),
        10: (5, 13),
        11: (6, 12),
        12: (6, 12),
        13: (7, 11),
        14: (7, 11),
        15: (8, 10),
    }
    for y, (x0, x1) in spans.items():
        # Outer white-gold bevel rim
        for x in range(x0, x1):
            if y <= 4 or x == x0:
                col = SHINE
            elif x == x1 - 1 or y >= 13:
                col = GOLD if y >= 14 else IVORY
            else:
                col = IVORY
            put(b, x, y, col)
    # Gold corner bevel accents & top/bottom fleur studs
    put(b, 8, 2, GOLD_L); put(b, 9, 2, GOLD)
    put(b, 4, 5, GOLD_L); put(b, 13, 5, GOLD)
    put(b, 8, 15, GOLD); put(b, 9, 15, GOLD_S)
    # Deep royal navy gothic arch core
    core = {
        4:  (8, 10),
        5:  (6, 12),
        6:  (5, 13),
        7:  (5, 13),
        8:  (5, 13),
        9:  (6, 12),
        10: (6, 12),
        11: (7, 11),
        12: (7, 11),
        13: (8, 10),
    }
    for y, (x0, x1) in core.items():
        rect(b, x0, y, x1, y + 1, NAVY if y < 11 else NAVY_D)
    # Official Concept Art Golden Winged Spear Crest inside navy core!
    for y in range(5, 13):
        put(b, 8, y, GOLD_L if y < 9 else GOLD)
        put(b, 9, y, GOLD if y < 10 else GOLD_S)
    # Upward sweeping golden angel wings flanking the vertical spear crest
    put(b, 6, 7, GOLD_L); put(b, 6, 8, GOLD_L); put(b, 7, 9, GOLD); put(b, 7, 10, GOLD_S)
    put(b, 11, 7, GOLD);  put(b, 11, 8, GOLD);  put(b, 10, 9, GOLD); put(b, 10, 10, GOLD_S)
    # Top diamond star point on crest
    put(b, 7, 6, GOLD_L); put(b, 10, 6, GOLD)
    put(b, 8, 6, SHINE)
    return outline(b)


def draw_shield_p2_seraph_wings() -> Image.Image:
    """
    시안 2: 천사 날개장식 에이지스 (Seraph Winged Aegis)
    - 방패 좌우 상단으로 순백·황금 깃털 날개가 우아하게 솟아오른 실루엣!
    - 딥 네이비 코어 중앙에 사파이어 성광 보석 + 황금 십자 별빛!
    """
    b = new_buf(18, 18)
    # Main sleek shield body (x=5..13, y=4..15)
    rect(b, 6, 3, 12, 5, GOLD_L)
    rect(b, 5, 4, 13, 10, SHINE)
    rect(b, 6, 10, 12, 13, IVORY)
    rect(b, 7, 13, 11, 14, GOLD)
    rect(b, 8, 14, 10, 16, GOLD_S)
    put(b, 8, 14, GOLD_L)
    # Sculpted flaring angel wing tips protruding cleanly on top-left & top-right!
    # Left wing (x=2..5, y=3..8)
    put(b, 2, 3, SHINE); put(b, 3, 3, SHINE); put(b, 4, 4, GOLD_L)
    put(b, 2, 4, SHINE); put(b, 3, 4, IVORY); put(b, 3, 5, SHINE)
    put(b, 4, 5, GOLD_L); put(b, 3, 6, IVORY); put(b, 4, 6, GOLD)
    put(b, 4, 7, SILV); put(b, 4, 8, GOLD_S)
    # Right wing (x=12..15, y=3..8)
    put(b, 15, 3, SHINE); put(b, 14, 3, IVORY); put(b, 13, 4, GOLD)
    put(b, 15, 4, IVORY); put(b, 14, 4, SILV); put(b, 14, 5, IVORY)
    put(b, 13, 5, GOLD);  put(b, 14, 6, SILV); put(b, 13, 6, GOLD_S)
    put(b, 13, 7, SILV_S); put(b, 13, 8, GOLD_S)
    # Royal navy interior
    rect(b, 6, 5, 12, 10, NAVY)
    rect(b, 7, 10, 11, 12, NAVY_D)
    # Golden starburst rays + radiant sapphire gem center!
    for y in range(5, 12):
        put(b, 8, y, GOLD_L if y < 8 else GOLD)
        put(b, 9, y, GOLD if y < 9 else GOLD_S)
    rect(b, 6, 7, 12, 9, GOLD)
    put(b, 6, 7, GOLD_L); put(b, 7, 7, GOLD_L)
    # Faceted sapphire jewel dead-center (8..9, 7..8)
    put(b, 8, 7, CYAN_L); put(b, 9, 7, BLUE_L)
    put(b, 8, 8, BLUE);   put(b, 9, 8, BLUE_D)
    put(b, 8, 3, SHINE); put(b, 9, 3, GOLD_L)
    return outline(b)


def draw_shield_p3_crusader_tower() -> Image.Image:
    """
    시안 3: 성전 헤비 타워 쉴드 (Crusader Heavy Tower / Pavise)
    - 각진 성벽 숄더 + 단단한 세로 장방형 중장갑 실루엣 ("불멸의 성벽" · 탱커 방벽감 극대화)
    - 백금·강철 리벳 프레임 + 굵고 입체적인 황금 십자 리브 + 네이비 장갑판!
    """
    b = new_buf(18, 18)
    # Fortified octagonal-top tower shield (x=4..14, y=2..15)
    rect(b, 5, 2, 13, 4, SHINE)
    rect(b, 4, 3, 14, 13, SHINE)
    rect(b, 5, 13, 13, 15, IVORY)
    rect(b, 7, 15, 11, 16, GOLD)
    # Heavy bevelled gold corner plates & silver rivets
    rect(b, 4, 3, 6, 5, GOLD_L); rect(b, 12, 3, 14, 5, GOLD)
    rect(b, 4, 11, 6, 13, GOLD); rect(b, 12, 11, 14, 13, GOLD_S)
    put(b, 5, 2, GOLD_L); put(b, 12, 2, GOLD)
    # Right-side shadow bevel for thick forged armor depth
    for y in range(5, 11):
        put(b, 13, y, SILV)
    # 4 recessed deep-navy armored quadrants
    rect(b, 5, 4, 13, 13, NAVY)
    rect(b, 6, 11, 12, 13, NAVY_D)
    # Thick embossed platinum-gold Crusader Cross rib spanning entire tower face!
    for y in range(3, 15):
        put(b, 8, y, GOLD_L if y < 10 else GOLD)
        put(b, 9, y, GOLD if y < 11 else GOLD_S)
    rect(b, 5, 7, 13, 9, GOLD)
    rect(b, 5, 7, 12, 8, GOLD_L)
    # Central raised silver-white boss stud
    put(b, 8, 7, SHINE); put(b, 9, 7, IVORY)
    put(b, 8, 8, GOLD_L); put(b, 9, 8, GOLD_S)
    # Subtle corner rivets on navy plates
    put(b, 6, 5, SILV); put(b, 11, 5, SILV_S)
    put(b, 6, 11, SILV_S); put(b, 11, 11, STEEL)
    return outline(b)


def draw_shield_p4_jousting_heater() -> Image.Image:
    """
    시안 4: 마상창 노치 히터 쉴드 (Jousting Bouche / Knight Heater)
    - 중세 랜스 기사의 정통 히터 쉴드 + 우측 상단 랜스 거치용 U자 노치(Bouche Cutout)!
    - 순백·황금 셰브론(V자 문장) + 사파이어 보석 포인트 — 02 랜스 창기사와 환상 궁합!
    """
    b = new_buf(18, 18)
    # Classic wide-shoulder tapered heater shield (x=4..14, y=3..15)
    rect(b, 4, 3, 14, 9, SHINE)
    rect(b, 5, 9, 13, 11, IVORY)
    rect(b, 6, 11, 12, 13, IVORY)
    rect(b, 7, 13, 11, 14, GOLD)
    rect(b, 8, 14, 10, 15, GOLD_S)
    # Signature jousting lance-rest notch carved into upper-right flank (x=12..14, y=4..7)!
    rect(b, 12, 4, 14, 7, (0, 0, 0, 0))
    put(b, 11, 5, GOLD_L); put(b, 11, 6, GOLD)
    put(b, 12, 3, GOLD_L); put(b, 13, 3, GOLD)
    put(b, 12, 7, GOLD_L); put(b, 13, 7, GOLD)
    # Gold top-left crown corner & bevels
    put(b, 4, 3, GOLD_L); put(b, 5, 3, GOLD_L)
    put(b, 4, 8, SILV);   put(b, 13, 8, SILV_S)
    # Deep royal navy diagonal-split field
    rect(b, 5, 4, 11, 9, NAVY)
    rect(b, 6, 9, 12, 11, NAVY)
    rect(b, 7, 11, 11, 12, NAVY_D)
    put(b, 11, 7, NAVY); put(b, 11, 8, NAVY_D); put(b, 12, 8, NAVY_D)
    # Dynamic golden V-Chevron + lance-stripe emblem!
    for k in range(4):
        put(b, 5 + k, 6 + k, GOLD_L)
        put(b, 5 + k, 7 + k, GOLD)
        put(b, 11 - k, 7 + k, GOLD)
        put(b, 11 - k, 8 + k, GOLD_S if k > 1 else GOLD)
    put(b, 8, 10, GOLD_L); put(b, 8, 11, GOLD)
    # Bright sapphire & white upper crest star
    put(b, 7, 5, CYAN_L); put(b, 8, 5, SHINE); put(b, 9, 5, BLUE_L)
    put(b, 8, 6, BLUE)
    return outline(b)


def draw_shield_p5_astral_hex() -> Image.Image:
    """
    시안 5: 성좌 육각 미러 쉴드 (Astral Hex Crystal / Mirror Shield)
    - 아스텔라(별·성좌) & 응보의 거울방패 테마에 맞춘 세련된 육각 보석 실루엣!
    - 화려한 황금 육각 프레임 + 사선 유리 광택이 반짝이는 사파이어-순백 거울면 + 여명 4각 별!
    """
    b = new_buf(18, 18)
    # Crisp hexagonal silhouette (rows y=2..15)
    hex_rows = {
        2:  (8, 10),
        3:  (6, 12),
        4:  (5, 13),
        5:  (4, 14),
        6:  (4, 14),
        7:  (4, 14),
        8:  (4, 14),
        9:  (4, 14),
        10: (4, 14),
        11: (4, 14),
        12: (5, 13),
        13: (6, 12),
        14: (7, 11),
        15: (8, 10),
    }
    for y, (x0, x1) in hex_rows.items():
        for x in range(x0, x1):
            is_top_left = (y <= 5 or x == x0)
            col = GOLD_L if is_top_left else (GOLD if y <= 12 else GOLD_S)
            put(b, x, y, col)
    # Gleaming white vertex studs at all 6 hex corners
    put(b, 8, 2, SHINE); put(b, 9, 2, GOLD_L)
    put(b, 4, 5, SHINE); put(b, 13, 5, GOLD_L)
    put(b, 4, 11, GOLD_L); put(b, 13, 11, GOLD_S)
    put(b, 8, 15, GOLD); put(b, 9, 15, GOLD_S)
    # Inner crystalline mirror facet (deep sapphire -> azure -> diagonal pure-white reflection!)
    inner_rows = {
        4:  (7, 11),
        5:  (6, 12),
        6:  (5, 13),
        7:  (5, 13),
        8:  (5, 13),
        9:  (5, 13),
        10: (5, 13),
        11: (6, 12),
        12: (7, 11),
        13: (8, 10),
    }
    for y, (x0, x1) in inner_rows.items():
        for x in range(x0, x1):
            diag = (x - 5) + (y - 4)
            if diag in (3, 4):
                col = SHINE
            elif diag in (2, 5):
                col = CYAN_L
            elif diag < 2:
                col = BLUE_L
            elif diag <= 8:
                col = BLUE
            else:
                col = NAVY
            put(b, x, y, col)
    # Golden Astral 4-Point Dawn Star centered cleanly on the mirror face!
    put(b, 8, 6, GOLD_L); put(b, 9, 6, GOLD)
    put(b, 8, 10, GOLD); put(b, 9, 10, GOLD_S)
    put(b, 6, 8, GOLD_L); put(b, 7, 8, GOLD_L); put(b, 10, 8, GOLD); put(b, 11, 8, GOLD_S)
    put(b, 8, 7, SHINE); put(b, 9, 7, GOLD_L)
    put(b, 8, 8, SHINE); put(b, 9, 8, SHINE)
    put(b, 8, 9, GOLD_L); put(b, 9, 9, GOLD)
    return outline(b)


PROPOSALS = [
    {
        "id": "current", "num": "기존", "slug": "00_current",
        "ko": "현재 적용 (박스 십자)", "en": "Current Box Cross",
        "tag": "비교 기준선",
        "desc": "현재 수호기사·랜스 창기사가 공용으로\n사용 중인 기본 직사각 십자 방패",
        "fn": bw.draw_01_shield_equipped,
        "back_fn": bw.draw_01_shield_equipped_back,
        "off_fr": [-6, 2], "off_br": [-7, -3],
    },
    {
        "id": "p1", "num": "시안 1", "slug": "01_gothic_wing_kite",
        "ko": "원화 충실 고딕 윙 카이트", "en": "Gothic Winged Kite",
        "tag": "공식 원화 직계 · 추천",
        "desc": "01_수호기사 원화 기반 뾰족 고딕 상단 +\n백금·금장 테두리 + 황금 날개 성창 문장",
        "fn": draw_shield_p1_gothic_kite,
        "back_fn": None,
        "off_fr": [-6, 1], "off_br": [-7, -3],
    },
    {
        "id": "p2", "num": "시안 2", "slug": "02_seraph_winged_aegis",
        "ko": "천사 날개장식 에이지스", "en": "Seraph Winged Aegis",
        "tag": "수호기사 특화",
        "desc": "양옆 상단으로 순백·황금 천사 날개가\n펼쳐진 실루엣 + 중앙 사파이어 여명 보석",
        "fn": draw_shield_p2_seraph_wings,
        "back_fn": None,
        "off_fr": [-8, 2], "off_br": [-8, -3],
    },
    {
        "id": "p3", "num": "시안 3", "slug": "03_crusader_heavy_tower",
        "ko": "성전 헤비 타워 쉴드", "en": "Crusader Heavy Tower",
        "tag": "중장갑 성벽 탱커",
        "desc": "각진 성벽 숄더와 굵은 황금 십자 리브·\n리벳 장식으로 중장갑 방벽감을 강조",
        "fn": draw_shield_p3_crusader_tower,
        "back_fn": None,
        "off_fr": [-6, 1], "off_br": [-7, -3],
    },
    {
        "id": "p4", "num": "시안 4", "slug": "04_jousting_bouche_heater",
        "ko": "마상창 노치 히터 쉴드", "en": "Jousting Bouche Heater",
        "tag": "랜스 창기사 특화",
        "desc": "우측 상단 마상창 거치 노치(Bouche) +\n역동적 V자 금장 셰브론과 사파이어 별",
        "fn": draw_shield_p4_jousting_heater,
        "back_fn": None,
        "off_fr": [-6, 1], "off_br": [-7, -3],
    },
    {
        "id": "p5", "num": "시안 5", "slug": "05_astral_hex_mirror",
        "ko": "성좌 육각 미러 쉴드", "en": "Astral Hex Mirror",
        "tag": "성좌 / 거울수호 감성",
        "desc": "황금 육각 프레임 + 사선 광택이 빛나는\n사파이어 거울면과 중앙 4각 성좌 별",
        "fn": draw_shield_p5_astral_hex,
        "back_fn": None,
        "off_fr": [-6, 1], "off_br": [-7, -3],
    },
]


def to_data_uri(im: Image.Image) -> str:
    bio = io.BytesIO()
    im.save(bio, format="PNG", optimize=True)
    return "data:image/png;base64," + base64.b64encode(bio.getvalue()).decode("ascii")


def build_equipped_for_char(char_slug: str, main_im: Image.Image, main_off: list[int], sh_front: Image.Image, sh_back: Image.Image, off_fr: list[int], off_br: list[int]):
    spec = {
        "equip_offset": main_off,
        "off_offset": off_fr,
        "off_offset_back": off_br,
        "off_in_front_on_front": True,
        "main_behind_on_front": False,
    }
    idle_bob = [0, -1, 0, 1]
    walk_bob = [0, -1, 0, -1]
    dirs = ["front_right", "front_left", "back_left", "back_right"]
    out = {"idle": {}, "walk": {}}
    for dk in dirs:
        out["idle"][dk] = [
            bw.composite_equipped(
                Image.open(SEPH_ROOT / char_slug / "Idle-4F" / "Frames-24px" / f"{char_slug}_tiny_{dk}_f{fi:02d}.png").convert("RGBA"),
                spec, main_im, sh_front, dk, dy=idle_bob[fi], off_back_im=sh_back
            )
            for fi in range(4)
        ]
        out["walk"][dk] = [
            bw.composite_equipped(
                Image.open(SEPH_ROOT / char_slug / "Walk-4F" / "Frames-24px" / f"{char_slug}_walk_{dk}_f{fi:02d}.png").convert("RGBA"),
                spec, main_im, sh_front, dk, dy=walk_bob[fi], off_back_im=sh_back
            )
            for fi in range(4)
        ]
    return out


def build_comparison_sheet(built: list[dict]):
    f_title = load_font(22, bold=True)
    f_sub = load_font(13, bold=False)
    f_name = load_font(14, bold=True)
    f_tag = load_font(11, bold=False)

    cw, ch = 1220, 162
    W = 28 + cw
    H = 82 + len(built) * (ch + 10) + 16
    img = Image.new("RGBA", (W, H), (20, 25, 34, 255))
    dr = ImageDraw.Draw(img)
    dr.text((16, 14), "ASTELLA · 세피리아 메인라인 · 01 수호기사 & 02 랜스 창기사 방패 디자인 5종 시안 비교", fill=(252, 224, 134, 255), font=f_title)
    dr.text((16, 44), "기존 박스 십자 방패 vs 신규 5종 (단독 정/후면 4× · 수호기사 FR/BL · 랜스 창기사 FR/BL) — 두 직업 동일 적용 또는 개별 조합 선택 가능!", fill=(168, 198, 224, 255), font=f_sub)

    for idx, item in enumerate(built):
        x0 = 14
        y0 = 78 + idx * (ch + 10)
        is_cur = (item["id"] == "current")
        dr.rounded_rectangle([x0, y0, x0 + cw, y0 + ch], radius=10,
            fill=(28, 34, 46, 255) if not is_cur else (34, 34, 42, 255),
            outline=(116, 128, 148, 255) if is_cur else (78, 102, 134, 255))

        # Left label column (260px)
        bcol = (146, 156, 174, 255) if is_cur else (246, 200, 86, 255)
        dr.rounded_rectangle([x0 + 12, y0 + 14, x0 + 78, y0 + 36], radius=6, fill=bcol)
        dr.text((x0 + 22, y0 + 16), item["num"], fill=(18, 16, 26, 255), font=f_name)
        dr.text((x0 + 86, y0 + 17), item["tag"], fill=(142, 214, 252, 255) if not is_cur else (186, 194, 210, 255), font=f_tag)
        dr.text((x0 + 12, y0 + 46), item["ko"], fill=(248, 244, 236, 255), font=f_name)
        # Render explicit clean 2-line descriptions with zero orphan dots
        for li, line in enumerate(item["desc"].split("\n")):
            dr.text((x0 + 12, y0 + 74 + li * 20), line, fill=(178, 196, 218, 255), font=f_tag)
        dr.text((x0 + 12, y0 + 134), f"{item['size'][0]}×{item['size'][1]}px · {item['colors']}색", fill=(236, 206, 128, 255), font=f_tag)

        # Box 1 & 2: Standalone Shield Front & Back (4x = 72x72 centered inside 106x138 boxes)
        sx = x0 + 276
        for bi, (lbl, im_s) in enumerate([("방패 정면 (4×)", item["_front"]), ("방패 후면 (4×)", item["_back"])]):
            bx = sx + bi * 114
            by = y0 + 12
            dr.rounded_rectangle([bx, by, bx + 106, by + 138], radius=8, fill=(58, 66, 84, 255), outline=(92, 108, 134, 255))
            dr.text((bx + 8, by + 6), lbl, fill=(232, 236, 246, 255), font=f_tag)
            up = im_s.resize((im_s.width * 4, im_s.height * 4), Image.Resampling.NEAREST)
            img.alpha_composite(up, (bx + (106 - up.width) // 2, by + 26 + (104 - up.height) // 2))

        # Box 3 & 4: 01 수호기사 Equipped (FR & BL at 3x = 132x132)
        gx = sx + 244
        for gi, (lbl, im_g) in enumerate([("01 수호기사 (정면)", item["_g"]["idle"]["front_right"][0]), ("01 수호기사 (후면)", item["_g"]["idle"]["back_left"][0])]):
            bx = gx + gi * 158
            by = y0 + 12
            dr.rounded_rectangle([bx, by, bx + 150, by + 138], radius=8, fill=(104, 78, 50, 255), outline=(140, 110, 74, 255))
            dr.ellipse([bx + 54, by + 108, bx + 96, by + 116], fill=(74, 54, 34, 255))
            up = im_g.resize((EQ_SIZE * 3, EQ_SIZE * 3), Image.Resampling.NEAREST)
            img.alpha_composite(up, (bx + (150 - up.width) // 2, by + 7))
            dr.text((bx + 8, by + 6), lbl, fill=(246, 236, 212, 255), font=f_tag)

        # Box 5 & 6: 02 랜스 창기사 Equipped (FR & BL at 3x = 132x132)
        lx = gx + 332
        for li, (lbl, im_l) in enumerate([("02 랜스 창기사 (정면)", item["_l"]["idle"]["front_right"][0]), ("02 랜스 창기사 (후면)", item["_l"]["idle"]["back_left"][0])]):
            bx = lx + li * 158
            by = y0 + 12
            dr.rounded_rectangle([bx, by, bx + 150, by + 138], radius=8, fill=(74, 106, 66, 255), outline=(104, 144, 92, 255))
            dr.ellipse([bx + 54, by + 108, bx + 96, by + 116], fill=(52, 76, 46, 255))
            up = im_l.resize((EQ_SIZE * 3, EQ_SIZE * 3), Image.Resampling.NEAREST)
            img.alpha_composite(up, (bx + (150 - up.width) // 2, by + 7))
            dr.text((bx + 8, by + 6), lbl, fill=(234, 248, 228, 255), font=f_tag)

    out_p = OUT_ROOT / "Preview-5ShieldDesigns-Comparison.png"
    img.convert("RGB").save(out_p)
    print("Saved 5 shield designs comparison sheet:", out_p)


def build_html_viewer(built: list[dict]):
    payload = []
    dirs = ["front_right", "front_left", "back_left", "back_right"]
    for item in built:
        g_uri = {"idle": {}, "walk": {}}
        l_uri = {"idle": {}, "walk": {}}
        for m in ("idle", "walk"):
            for dk in dirs:
                g_uri[m][dk] = [to_data_uri(im) for im in item["_g"][m][dk]]
                l_uri[m][dk] = [to_data_uri(im) for im in item["_l"][m][dk]]
        payload.append({
            "id": item["id"], "num": item["num"], "slug": item["slug"],
            "ko": item["ko"], "en": item["en"], "tag": item["tag"], "desc": item["desc"].replace("\n", " "),
            "size": item["size"], "colors": item["colors"],
            "front": to_data_uri(item["_front"]),
            "back": to_data_uri(item["_back"]),
            "g": g_uri, "l": l_uri,
        })
    data_json = json.dumps(payload, ensure_ascii=False)

    html = f"""<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=920" />
<title>ASTELLA · 수호기사 &amp; 랜스 창기사 방패 디자인 5종 시안 비교</title>
<style>
  * {{ box-sizing: border-box; }}
  body {{
    margin: 0; padding: 18px 20px 36px; width: 920px; margin-left: auto; margin-right: auto;
    background: #141922; color: #eceff6; font-family: "Malgun Gothic", sans-serif;
  }}
  h1 {{ margin: 0 0 6px; font-size: 20px; color: #fce086; }}
  .sub {{ font-size: 12.5px; color: #9db4d0; margin-bottom: 14px; line-height: 1.5; }}
  h2 {{ margin: 18px 0 10px; font-size: 15px; color: #f6d574; border-bottom: 1px solid #2b354a; padding-bottom: 5px; }}
  .toolbar {{
    display: flex; flex-wrap: wrap; gap: 6px; align-items: center;
    background: #1b2232; border: 1px solid #2f3d58; border-radius: 10px; padding: 8px 10px; margin-bottom: 12px;
  }}
  .sep {{ width: 1px; height: 20px; background: #334360; margin: 0 4px; }}
  button {{
    background: #26324a; color: #e6ecf8; border: 1px solid #3f5278; border-radius: 6px;
    padding: 5px 10px; font-size: 12px; cursor: pointer; font-family: inherit;
  }}
  button.active {{ background: #eab949; color: #161422; border-color: #ffe28c; font-weight: 700; }}
  .mix-panel {{
    background: #1b2232; border: 1px solid #334464; border-radius: 12px; padding: 12px 14px; margin-bottom: 16px;
    display: flex; gap: 16px; align-items: center;
  }}
  .mix-stage {{
    display: flex; gap: 12px; align-items: center; justify-content: center;
    background: #6f5235; border: 1px solid #9c7950; border-radius: 10px; padding: 12px 18px; min-width: 340px;
  }}
  .mix-unit {{ text-align: center; }}
  .mix-unit img {{ image-rendering: pixelated; display: block; margin: 0 auto; }}
  .mix-lbl {{ font-size: 11px; color: #f7ebd2; margin-top: 4px; font-weight: 700; }}
  .mix-ctrls {{ flex: 1; display: flex; flex-direction: column; gap: 8px; }}
  .row {{ display: flex; flex-wrap: wrap; gap: 5px; align-items: center; }}
  .rlbl {{ font-size: 11.5px; color: #9eb3cf; font-weight: 700; min-width: 72px; }}
  .card {{
    background: #1a2130; border: 1px solid #2f3d56; border-radius: 10px; padding: 10px 12px; margin-bottom: 10px;
  }}
  .card.cur {{ border-color: #5b667a; background: #1f222c; }}
  .card-hd {{ display: flex; align-items: center; gap: 8px; margin-bottom: 6px; }}
  .badge {{ background: #f2c456; color: #161321; font-weight: 800; font-size: 11.5px; padding: 2px 8px; border-radius: 5px; }}
  .card.cur .badge {{ background: #8e98ab; }}
  .cname {{ font-size: 14px; font-weight: 700; color: #f7f4ec; }}
  .ctag {{ font-size: 11px; color: #8ec8ff; background: #22324c; padding: 2px 7px; border-radius: 4px; }}
  .cmeta {{ font-size: 11px; color: #9db2ce; margin-left: auto; }}
  .cdesc {{ font-size: 11.5px; color: #b5c5dc; margin-bottom: 8px; }}
  .cells {{ display: grid; grid-template-columns: 110px 110px 1fr 1fr 1fr 1fr; gap: 8px; align-items: center; }}
  .cell {{
    border-radius: 8px; border: 1px solid #394865; padding: 6px; text-align: center;
    background: #333d52;
  }}
  .cell.eq {{ background: #6f5235; border-color: #937049; }}
  .cell img {{ image-rendering: pixelated; display: block; margin: 0 auto; }}
  .clbl {{ font-size: 10.5px; color: #e6dfd0; margin-top: 4px; }}
</style>
</head>
<body>
  <h1>ASTELLA · 01 수호기사 &amp; 02 랜스 창기사 방패 디자인 5종 시안</h1>
  <div class="sub">
    메인라인 <b>Playable12-Sephiria-Tiny</b> · 기존 박스 십자 방패와 신규 5종(정면·후면·Idle/Walk 장착)을 실시간 비교합니다.<br/>
    두 직업에 <b>같은 시안</b>을 적용하거나, 아래 조합 미리보기처럼 <b>수호기사 / 랜스 창기사에 서로 다른 시안</b>을 조합해 선택할 수 있습니다.
  </div>

  <div class="toolbar">
    <button class="mbtn active" data-m="walk">걷기 (Walk)</button>
    <button class="mbtn" data-m="idle">대기 (Idle)</button>
    <button id="btnPlay" class="active">▶ 재생</button>
    <div class="sep"></div>
    <button class="dbtn active" data-d="front_right">FR 정면우</button>
    <button class="dbtn" data-d="front_left">FL 정면좌</button>
    <button class="dbtn" data-d="back_left">BL 후면좌</button>
    <button class="dbtn" data-d="back_right">BR 후면우</button>
    <div class="sep"></div>
    <button class="bgbtn active" data-bg="#6f5235">흙길</button>
    <button class="bgbtn" data-bg="#4a6c42">잔디</button>
    <button class="bgbtn" data-bg="#283145">성소</button>
  </div>

  <h2>1. 두 직업 개별 조합 실시간 미리보기 (Mix &amp; Match)</h2>
  <div class="mix-panel">
    <div class="mix-stage" id="mixStage">
      <div class="mix-unit"><img id="mixG" width="132" height="132" /><div class="mix-lbl" id="mixGLbl">01 수호기사</div></div>
      <div class="mix-unit"><img id="mixL" width="132" height="132" /><div class="mix-lbl" id="mixLLbl">02 랜스 창기사</div></div>
    </div>
    <div class="mix-ctrls">
      <div class="row" id="rowG"><span class="rlbl">수호기사</span></div>
      <div class="row" id="rowL"><span class="rlbl">랜스 창기사</span></div>
    </div>
  </div>

  <h2>2. 기존 vs 신규 5종 전체 비교 (방패 정/후면 + 양 직업 장착 정면/후면)</h2>
  <div id="list"></div>

<script>
const ITEMS = {data_json};
const BY_ID = Object.fromEntries(ITEMS.map(x => [x.id, x]));
let mode = "walk";
let playing = true;
let dir = "front_right";
let bg = "#6f5235";
let fi = 0;
let pickG = "p1";
let pickL = "p4";

// Build Mix & Match selectors
const rowG = document.getElementById("rowG");
const rowL = document.getElementById("rowL");
for (const it of ITEMS) {{
  const bgBtn = document.createElement("button");
  bgBtn.textContent = it.num;
  bgBtn.className = "pgbtn" + (it.id === pickG ? " active" : "");
  bgBtn.onclick = () => {{ pickG = it.id; document.querySelectorAll(".pgbtn").forEach(b => b.classList.toggle("active", b === bgBtn)); render(); }};
  rowG.appendChild(bgBtn);

  const blBtn = document.createElement("button");
  blBtn.textContent = it.num;
  blBtn.className = "plbtn" + (it.id === pickL ? " active" : "");
  blBtn.onclick = () => {{ pickL = it.id; document.querySelectorAll(".plbtn").forEach(b => b.classList.toggle("active", b === blBtn)); render(); }};
  rowL.appendChild(blBtn);
}}

// Build full comparison cards
const list = document.getElementById("list");
const refs = [];
for (const it of ITEMS) {{
  const card = document.createElement("div");
  card.className = "card" + (it.id === "current" ? " cur" : "");
  card.innerHTML = `
    <div class="card-hd">
      <span class="badge">${{it.num}}</span>
      <span class="cname">${{it.ko}}</span>
      <span class="ctag">${{it.tag}}</span>
      <span class="cmeta">${{it.size[0]}}×${{it.size[1]}}px · ${{it.colors}}색</span>
    </div>
    <div class="cdesc">${{it.desc}}</div>
    <div class="cells">
      <div class="cell"><img src="${{it.front}}" width="${{it.size[0]*4}}" height="${{it.size[1]*4}}" /><div class="clbl">방패 정면</div></div>
      <div class="cell"><img src="${{it.back}}" width="${{it.size[0]*4}}" height="${{it.size[1]*4}}" /><div class="clbl">방패 후면</div></div>
      <div class="cell eq"><img class="gfr" width="110" height="110" /><div class="clbl">수호기사 (FR)</div></div>
      <div class="cell eq"><img class="gbl" width="110" height="110" /><div class="clbl">수호기사 (BL)</div></div>
      <div class="cell eq"><img class="lfr" width="110" height="110" /><div class="clbl">랜스 창기사 (FR)</div></div>
      <div class="cell eq"><img class="lbl" width="110" height="110" /><div class="clbl">랜스 창기사 (BL)</div></div>
    </div>`;
  list.appendChild(card);
  refs.push({{
    it,
    gfr: card.querySelector(".gfr"),
    gbl: card.querySelector(".gbl"),
    lfr: card.querySelector(".lfr"),
    lbl: card.querySelector(".lbl"),
  }});
}}

function render() {{
  const gIt = BY_ID[pickG], lIt = BY_ID[pickL];
  document.getElementById("mixG").src = gIt.g[mode][dir][fi];
  document.getElementById("mixL").src = lIt.l[mode][dir][fi];
  document.getElementById("mixGLbl").textContent = `01 수호기사 · ${{gIt.num}} (${{gIt.ko}})`;
  document.getElementById("mixLLbl").textContent = `02 랜스 창기사 · ${{lIt.num}} (${{lIt.ko}})`;
  for (const r of refs) {{
    r.gfr.src = r.it.g[mode]["front_right"][fi];
    r.gbl.src = r.it.g[mode]["back_left"][fi];
    r.lfr.src = r.it.l[mode]["front_right"][fi];
    r.lbl.src = r.it.l[mode]["back_left"][fi];
  }}
}}

let lastMs = 0;
function loop(ts) {{
  const step = mode === "walk" ? 125 : 167;
  if (playing && ts - lastMs >= step) {{
    lastMs = ts;
    fi = (fi + 1) % 4;
    render();
  }}
  requestAnimationFrame(loop);
}}
render();
requestAnimationFrame(loop);

document.querySelectorAll(".mbtn").forEach(b => b.onclick = () => {{
  mode = b.dataset.m;
  document.querySelectorAll(".mbtn").forEach(x => x.classList.toggle("active", x === b));
  render();
}});
document.getElementById("btnPlay").onclick = function() {{
  playing = !playing;
  this.classList.toggle("active", playing);
  this.textContent = playing ? "▶ 재생" : "⏸ 일시정지";
}};
document.querySelectorAll(".dbtn").forEach(b => b.onclick = () => {{
  dir = b.dataset.d;
  document.querySelectorAll(".dbtn").forEach(x => x.classList.toggle("active", x === b));
  render();
}});
document.querySelectorAll(".bgbtn").forEach(b => b.onclick = () => {{
  bg = b.dataset.bg;
  document.querySelectorAll(".bgbtn").forEach(x => x.classList.toggle("active", x === b));
  document.getElementById("mixStage").style.background = bg;
  document.querySelectorAll(".cell.eq").forEach(c => c.style.background = bg);
}});
</script>
</body>
</html>
"""
    (OUT_ROOT / "index.html").write_text(html, encoding="utf-8")
    print("Saved 5 shield designs HTML viewer:", OUT_ROOT / "index.html")


def main():
    if OUT_ROOT.exists():
        shutil.rmtree(OUT_ROOT)
    (OUT_ROOT / "Sprites").mkdir(parents=True, exist_ok=True)

    g_sword = bw.draw_01_sword_equipped()
    l_lance = bw.draw_02_lance_equipped()

    built = []
    manifest = []
    for p in PROPOSALS:
        front_im = p["fn"]()
        back_im = p["back_fn"]() if p["back_fn"] is not None else make_back_from_silhouette(front_im)
        front_im.save(OUT_ROOT / "Sprites" / f"{p['slug']}_front.png", format="PNG")
        back_im.save(OUT_ROOT / "Sprites" / f"{p['slug']}_back.png", format="PNG")

        arr = np.asarray(front_im)
        fg = arr[:, :, 3] > 0
        colors = len(np.unique(arr[fg][:, :3], axis=0))

        g_eq = build_equipped_for_char("01_guardian", g_sword, [9, -3], front_im, back_im, p["off_fr"], p["off_br"])
        l_eq = build_equipped_for_char("02_lance_knight", l_lance, [9, -2], front_im, back_im, p["off_fr"], p["off_br"])

        entry = {
            "id": p["id"], "num": p["num"], "slug": p["slug"],
            "ko": p["ko"], "en": p["en"], "tag": p["tag"], "desc": p["desc"],
            "size": [front_im.width, front_im.height],
            "colors": int(colors),
            "frontPng": f"Sprites/{p['slug']}_front.png",
            "backPng": f"Sprites/{p['slug']}_back.png",
        }
        manifest.append(entry)
        built.append({**entry, "_front": front_im, "_back": back_im, "_g": g_eq, "_l": l_eq})
        print(f"  [{p['num']}] {p['ko']} ({front_im.width}x{front_im.height}, {colors} colors)")

    (OUT_ROOT / "shield_designs_manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    build_comparison_sheet(built)
    build_html_viewer(built)
    print("ALL 5 SHIELD DESIGN PROPOSALS BUILT SUCCESSFULLY!")


if __name__ == "__main__":
    main()
