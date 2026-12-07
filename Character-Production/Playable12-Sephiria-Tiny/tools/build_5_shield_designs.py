"""
Build 5 Concept-Art-Faithful Sephiria-style Shield Design Proposals for 01_guardian (수호기사) and 02_lance_knight (랜스 창기사).
Every proposal faithfully translates the exact official Astella concept art shield (01_aegis_concept.png / 02_랜스 창기사.png):
  - Peaked gothic gable top (▲) with subtle upper-shoulder steps and long tapered kite tip (▼)
  - 3-tier frame: outer golden trim + gleaming ivory-white armor bevel (+ top/bottom gold clover stud) + inner gold rim
  - Deep royal navy pointed gothic arch core
  - Centerpiece golden winged-spear crest (3-node diamond vertical spear flanked by upward-sweeping golden angel wings)

All 5 proposals explore different pixel-art craft, scale, perspective, and framing balances while staying 100% on-model!
Outputs to: Character-Production/Playable12-Sephiria-Tiny/Shield-5Designs/
(Mainline Weapons/ remains untouched until user approves!)
"""
from __future__ import annotations

import base64
import io
import json
import shutil
import sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw

REPO_ROOT = Path(__file__).resolve().parents[3]
SEPH_ROOT = REPO_ROOT / "Character-Production" / "Playable12-Sephiria-Tiny"
TOOLS_DIR = SEPH_ROOT / "tools"
OUT_ROOT = SEPH_ROOT / "Shield-5Designs"
CONCEPT_IMG = REPO_ROOT / "Character-Production" / "Aegis-TopDown45-Concepts" / "References" / "01_aegis_concept.png"

sys.path.insert(0, str(TOOLS_DIR))
import build_sephiria_weapons as bw

# Exact Sephiria weapon palette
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


def make_back_from_silhouette(front_im: Image.Image, strap_y: int | None = None) -> Image.Image:
    """
    Generate a 100% silhouette-matched forged-steel back shield (dark iron backing + leather forearm strap + brass buckle)
    directly from the front shield's interior mask.
    """
    arr = np.asarray(front_im)
    h, w = arr.shape[:2]
    is_opaque = arr[:, :, 3] > 0
    is_out = (arr[:, :, 0] == OUT[0]) & (arr[:, :, 1] == OUT[1]) & (arr[:, :, 2] == OUT[2]) & is_opaque
    inner = is_opaque & (~is_out)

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

    sy = int(round(y_mid)) if strap_y is None else strap_y
    sy = max(int(ys.min()) + 3, min(int(ys.max()) - 3, sy))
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
    if sy - 1 >= 0 and eroded[sy - 1, cx]:
        b[sy - 1, cx] = SILV
    if sy + 2 < h and eroded[sy + 2, cx]:
        b[sy + 2, cx] = STEEL

    return outline(b)


# ==============================================================================
# 5 CONCEPT-ART-FAITHFUL SHIELD PROPOSALS
# Reference: 01_aegis_concept.png & 02_랜스 창기사.png
# ==============================================================================

def draw_c1_compact_faithful() -> Image.Image:
    """
    시안 1: 콤팩트 원화 정면 카이트 (16x18 -> 12x16 도트)
    - 캐릭터 체구와 균형을 맞춘 아담한 세피리아 표준 크기!
    - 뾰족한 고딕 상단 + 순백-금장 테두리 + 딥 네이비 아치 + 황금 날개 성창 문장을 가장 명쾌하게 압축.
    """
    b = new_buf(16, 18)
    # Peaked gothic kite silhouette (width 10px, height 14px -> 12x16 with 1px outline)
    outer = {
        2:  (7, 9),
        3:  (6, 10),
        4:  (4, 12),
        5:  (3, 13),
        6:  (3, 13),
        7:  (3, 13),
        8:  (3, 13),
        9:  (4, 12),
        10: (4, 12),
        11: (5, 11),
        12: (5, 11),
        13: (6, 10),
        14: (6, 10),
        15: (7, 9),
    }
    for y, (x0, x1) in outer.items():
        for x in range(x0, x1):
            if y <= 4 or x == x0:
                col = SHINE
            elif x == x1 - 1 or y >= 14:
                col = IVORY
            else:
                col = IVORY
            put(b, x, y, col)
    # Outer gold corner & peak trims matching concept art
    put(b, 7, 2, GOLD_L); put(b, 8, 2, GOLD)
    put(b, 4, 4, GOLD_L); put(b, 11, 4, GOLD)
    put(b, 3, 5, GOLD_L); put(b, 12, 5, GOLD)
    put(b, 7, 15, GOLD);  put(b, 8, 15, GOLD_S)
    # Tiny top gold clover stud in white gable
    put(b, 7, 3, GOLD_L); put(b, 8, 3, GOLD)

    # Royal navy gothic arch core
    core = {
        5:  (5, 11),
        6:  (4, 12),
        7:  (4, 12),
        8:  (4, 12),
        9:  (5, 11),
        10: (5, 11),
        11: (6, 10),
        12: (6, 10),
        13: (7, 9),
    }
    for y, (x0, x1) in core.items():
        rect(b, x0, y, x1, y + 1, NAVY if y < 11 else NAVY_D)
    put(b, 7, 4, NAVY); put(b, 8, 4, NAVY)

    # Golden Winged Spear Crest (vertical spear + diamond head + sweeping upward wings!)
    for y in range(5, 13):
        put(b, 7, y, GOLD_L if y < 9 else GOLD)
        put(b, 8, y, GOLD if y < 10 else GOLD_S)
    put(b, 7, 6, SHINE); put(b, 6, 6, GOLD_L); put(b, 9, 6, GOLD)   # upper diamond star
    # Flanking upward golden wings (left x=5..6, right x=9..10)
    put(b, 5, 7, GOLD_L); put(b, 5, 8, GOLD_L); put(b, 6, 9, GOLD); put(b, 6, 10, GOLD_S)
    put(b, 10, 7, GOLD);  put(b, 10, 8, GOLD);  put(b, 9, 9, GOLD); put(b, 9, 10, GOLD_S)
    return outline(b)


def draw_c2_angled_34_concept() -> Image.Image:
    """
    시안 2: 원화 3/4 사선 투시 카이트 (18x20 -> 13x18 도트)
    - 01_수호기사·02_랜스 창기사 일러스트 그대로 방패를 살짝 3/4 각도로 튼 입체 투시!
    - 좌측 백금·금장 측면 두께(Bevel)가 도드라지고, 우측 면에 날개 성창 문장이 웅장하게 자리함.
    """
    b = new_buf(18, 20)
    # 3/4 angled kite silhouette (left edge steeper with visible thick armored bevel, right edge curved!)
    outer = {
        2:  (9, 11),
        3:  (8, 12),
        4:  (6, 13),
        5:  (4, 14),
        6:  (3, 15),
        7:  (3, 15),
        8:  (3, 15),
        9:  (4, 15),
        10: (4, 15),
        11: (5, 14),
        12: (5, 14),
        13: (6, 14),
        14: (7, 13),
        15: (8, 13),
        16: (9, 12),
        17: (10, 12),
    }
    for y, (x0, x1) in outer.items():
        for x in range(x0, x1):
            if x == x0 or y == 2 or y == 17:
                # Crisp golden bevel outer edge (especially visible on thick left 3/4 side!)
                col = GOLD_L if y < 11 else GOLD
            elif x == x0 + 1 and y >= 5:
                # 3/4 thick gleaming white-ivory side wall
                col = SHINE if y < 12 else IVORY
            elif x == x1 - 1:
                col = GOLD if y < 13 else GOLD_S
            else:
                col = SHINE if y < 6 else IVORY
            put(b, x, y, col)
    # Top white gable + gold clover stud (shifted slightly right for 3/4 perspective!)
    put(b, 9, 4, GOLD_L); put(b, 10, 4, GOLD); put(b, 9, 3, SHINE); put(b, 10, 3, IVORY)
    put(b, 10, 16, GOLD_L); put(b, 11, 16, GOLD_S)

    # 3/4 foreshortened royal navy gothic arch core (shifted right toward camera face)
    core = {
        6:  (8, 13),
        7:  (7, 14),
        8:  (7, 14),
        9:  (7, 14),
        10: (7, 14),
        11: (8, 13),
        12: (8, 13),
        13: (9, 13),
        14: (9, 12),
        15: (10, 12),
    }
    for y, (x0, x1) in core.items():
        rect(b, x0, y, x1, y + 1, NAVY if y < 13 else NAVY_D)
    put(b, 10, 5, NAVY)

    # Inner thin gold rim accent along left side of navy arch
    for y in range(6, 15):
        lx = core[y][0] - 1
        put(b, lx, y, GOLD_L if y < 11 else GOLD)

    # 3/4 Winged Golden Spear Crest (centered at x=10..11)
    for y in range(7, 15):
        put(b, 10, y, GOLD_L if y < 11 else GOLD)
        put(b, 11, y, GOLD if y < 12 else GOLD_S)
    put(b, 10, 8, SHINE); put(b, 9, 8, GOLD_L); put(b, 11, 8, GOLD_L)  # upper diamond star
    put(b, 10, 11, SHINE)  # mid diamond node
    # Sweeping golden angel wings (near left wing slightly broader in 3/4 perspective!)
    put(b, 8, 9, GOLD_L); put(b, 8, 10, GOLD_L); put(b, 9, 11, GOLD); put(b, 9, 12, GOLD)
    put(b, 13, 9, GOLD);  put(b, 12, 10, GOLD_L); put(b, 12, 11, GOLD); put(b, 12, 12, GOLD_S)
    return outline(b)


def draw_c3_grand_long_kite() -> Image.Image:
    """
    시안 3: 대형 성전 롱 카이트 (18x20 -> 14x18 도트, 원화 대방패 존재감 극대화!)
    - 01·02 원화의 길고 당당한 대형 방패 비중을 그대로 살린 풀사이즈 카이트.
    - 상단 클로버 장식 + 두툼한 순백 갑주 베벨 + 3단 다이아 성창과 깃털 날개 문장 완벽 재현!
    """
    b = new_buf(18, 20)
    outer = {
        1:  (8, 10),
        2:  (7, 11),
        3:  (5, 13),
        4:  (4, 14),
        5:  (3, 15),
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
        16: (7, 11),
        17: (8, 10),
        18: (8, 10),
    }
    for y, (x0, x1) in outer.items():
        for x in range(x0, x1):
            is_edge = (x == x0 or x == x1 - 1 or y <= 2 or y >= 17)
            if is_edge:
                col = GOLD_L if (y < 9 and x <= 9) else (GOLD if y < 14 else GOLD_S)
            else:
                col = SHINE if (y < 7 or x <= x0 + 2) else IVORY
            put(b, x, y, col)
    # Top & bottom golden clover studs inside the white armored band!
    put(b, 8, 3, GOLD_L); put(b, 9, 3, GOLD)
    put(b, 8, 4, GOLD);   put(b, 9, 4, GOLD_S)
    put(b, 8, 16, GOLD);  put(b, 9, 16, GOLD_S)

    # Deep royal navy pointed gothic arch core
    core = {
        5:  (8, 10),
        6:  (6, 12),
        7:  (5, 13),
        8:  (5, 13),
        9:  (5, 13),
        10: (6, 12),
        11: (6, 12),
        12: (7, 11),
        13: (7, 11),
        14: (8, 10),
        15: (8, 10),
    }
    for y, (x0, x1) in core.items():
        rect(b, x0, y, x1, y + 1, NAVY if y < 13 else NAVY_D)

    # High-detail Golden Winged Spear Crest (3 diamond flares + 2-feather curved wings!)
    for y in range(6, 15):
        put(b, 8, y, GOLD_L if y < 11 else GOLD)
        put(b, 9, y, GOLD if y < 12 else GOLD_S)
    # Upper large diamond star (y=7..8)
    put(b, 7, 7, GOLD_L); put(b, 8, 7, SHINE); put(b, 9, 7, GOLD_L); put(b, 10, 7, GOLD)
    put(b, 8, 8, SHINE);  put(b, 9, 8, GOLD_L)
    # Mid diamond node (y=11)
    put(b, 7, 11, GOLD);  put(b, 8, 11, GOLD_L); put(b, 9, 11, GOLD); put(b, 10, 11, GOLD_S)
    # Sweeping upward golden angel wings!
    put(b, 6, 8, GOLD_L); put(b, 6, 9, GOLD_L); put(b, 7, 9, GOLD); put(b, 7, 10, GOLD_L); put(b, 7, 12, GOLD_S)
    put(b, 11, 8, GOLD);  put(b, 11, 9, GOLD);  put(b, 10, 9, GOLD); put(b, 10, 10, GOLD); put(b, 10, 12, GOLD_S)
    return outline(b)


def draw_c4_royal_gold_bevel() -> Image.Image:
    """
    시안 4: 3중 금장·백금 베벨 로열 카이트 (18x19 -> 14x17 도트)
    - 원화의 [외곽 황금 테두리 → 순백 갑주 띠 → 내곽 황금 테두리 → 딥 네이비] 3중 레이어를 가장 선명하게 강조!
    - 흙길·잔디·어두운 성소 어느 배경에서도 방패 테두리와 성창 문장이 보석처럼 또렷함.
    """
    b = new_buf(18, 19)
    outer = {
        2:  (8, 10),
        3:  (6, 12),
        4:  (4, 14),
        5:  (3, 15),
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
    # Layer 1: Gleaming golden outer shell
    for y, (x0, x1) in outer.items():
        for x in range(x0, x1):
            col = GOLD_L if (y < 7 or x == x0) else (GOLD if y < 13 else GOLD_S)
            put(b, x, y, col)
    # Layer 2: Crisp pure-white ivory inner armor band
    white_band = {
        3:  (8, 10),
        4:  (6, 12),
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
    for y, (x0, x1) in white_band.items():
        for x in range(x0, x1):
            put(b, x, y, SHINE if (y < 8 or x <= 8) else IVORY)
    # Top gold clover stud
    put(b, 8, 4, GOLD_L); put(b, 9, 4, GOLD)
    # Layer 3: Inner thin golden filigree rim directly framing the navy arch
    inner_gold = {
        5:  (7, 11),
        6:  (5, 13),
        7:  (5, 13),
        8:  (5, 13),
        9:  (6, 12),
        10: (6, 12),
        11: (7, 11),
        12: (7, 11),
        13: (8, 10),
        14: (8, 10),
    }
    for y, (x0, x1) in inner_gold.items():
        for x in range(x0, x1):
            put(b, x, y, GOLD_L if y < 9 else GOLD)
    # Layer 4: Royal navy gothic field
    core = {
        6:  (6, 12),
        7:  (5, 13),
        8:  (5, 13),
        9:  (6, 12),
        10: (7, 11),
        11: (7, 11),
        12: (8, 10),
        13: (8, 10),
    }
    for y, (x0, x1) in core.items():
        rect(b, x0, y, x1, y + 1, NAVY if y < 11 else NAVY_D)
    # Radiant Golden Winged Spear Crest
    for y in range(6, 13):
        put(b, 8, y, SHINE if y == 7 else (GOLD_L if y < 10 else GOLD))
        put(b, 9, y, GOLD_L if y < 9 else GOLD)
    put(b, 6, 7, GOLD_L); put(b, 6, 8, GOLD_L); put(b, 7, 9, GOLD)
    put(b, 11, 7, GOLD);  put(b, 11, 8, GOLD);  put(b, 10, 9, GOLD)
    return outline(b)


def draw_c5_stepped_gothic_wings() -> Image.Image:
    """
    시안 5: 고딕 어깨 단차 + 윙 문장 극대화 (18x20 -> 14x18 도트)
    - 원화의 핵심 특징인 [상단 뾰족 아치 → 어깨 계단식 단차 꺾임 → 길게 좁아지는 카이트] 실루엣을 극대화!
    - 네이비 코어를 넓게 확보해 황금 3단 다이아 성창 + 활짝 솟은 쌍날개 문장이 한눈에 확 들어오도록 조형.
    """
    b = new_buf(18, 20)
    # Concept-art stepped-shoulder gothic silhouette! (notice the crisp inward gothic step at y=4 & flared shoulders at y=5..8)
    outer = {
        1:  (8, 10),
        2:  (7, 11),
        3:  (5, 13),
        4:  (5, 13),   # subtle gothic inward notch before shoulder flare!
        5:  (3, 15),   # broad sculpted knight shoulders
        6:  (3, 15),
        7:  (3, 15),
        8:  (4, 14),
        9:  (4, 14),
        10: (4, 14),
        11: (5, 13),
        12: (5, 13),
        13: (6, 12),
        14: (6, 12),
        15: (7, 11),
        16: (7, 11),
        17: (8, 10),
    }
    for y, (x0, x1) in outer.items():
        for x in range(x0, x1):
            if y <= 2 or y == 17 or x == x0 or x == x1 - 1:
                col = GOLD_L if (y < 8 and x <= 9) else (GOLD if y < 14 else GOLD_S)
            else:
                col = SHINE if (y < 6 or x <= x0 + 1) else IVORY
            put(b, x, y, col)
    # White crown gable + golden top clover emblem
    rect(b, 7, 2, 11, 5, SHINE)
    put(b, 8, 1, GOLD_L); put(b, 9, 1, GOLD)
    put(b, 8, 3, GOLD_L); put(b, 9, 3, GOLD)
    put(b, 8, 16, GOLD);  put(b, 9, 16, GOLD_S)

    # Extra-wide gothic arch navy core (maximizing visibility of the iconic Winged Spear Crest!)
    core = {
        5:  (7, 11),
        6:  (5, 13),
        7:  (4, 14),
        8:  (5, 13),
        9:  (5, 13),
        10: (5, 13),
        11: (6, 12),
        12: (6, 12),
        13: (7, 11),
        14: (7, 11),
        15: (8, 10),
    }
    for y, (x0, x1) in core.items():
        rect(b, x0, y, x1, y + 1, NAVY if y < 13 else NAVY_D)

    # Bold, unmistakable Golden Winged Spear Crest (largest wing span & 3 diamond facets!)
    # Vertical golden spear shaft (y=5..14)
    for y in range(5, 15):
        put(b, 8, y, GOLD_L if y < 11 else GOLD)
        put(b, 9, y, GOLD if y < 12 else GOLD_S)
    # Diamond spearhead (y=6..7) + mid diamond (y=11) + bottom point (y=14)
    put(b, 7, 7, GOLD_L); put(b, 8, 6, SHINE); put(b, 8, 7, SHINE); put(b, 9, 7, GOLD_L); put(b, 10, 7, GOLD)
    put(b, 7, 11, GOLD_L); put(b, 8, 11, SHINE); put(b, 9, 11, GOLD); put(b, 10, 11, GOLD_S)
    # Sweeping curved multi-feather angel wings flanking left (x=5..7) & right (x=10..12)!
    put(b, 5, 7, GOLD_L); put(b, 5, 8, GOLD_L); put(b, 6, 8, SHINE)
    put(b, 5, 9, GOLD);   put(b, 6, 9, GOLD_L); put(b, 6, 10, GOLD); put(b, 7, 10, GOLD_L); put(b, 7, 12, GOLD)
    put(b, 12, 7, GOLD);  put(b, 12, 8, GOLD);  put(b, 11, 8, GOLD_L)
    put(b, 12, 9, GOLD_S); put(b, 11, 9, GOLD); put(b, 11, 10, GOLD); put(b, 10, 10, GOLD); put(b, 10, 12, GOLD_S)
    return outline(b)


PROPOSALS = [
    {
        "id": "current", "num": "기존", "slug": "00_current",
        "ko": "현재 적용 (박스 십자)", "en": "Current Box Cross",
        "tag": "비교 기준선",
        "desc": "현재 적용 중인 직사각 십자 방패\n(컨셉아트의 고딕 카이트/날개 문장 미반영)",
        "fn": bw.draw_01_shield_equipped,
        "back_fn": bw.draw_01_shield_equipped_back,
        "off_fr": [-6, 2], "off_br": [-7, -3],
    },
    {
        "id": "p1", "num": "시안 1", "slug": "01_compact_faithful",
        "ko": "콤팩트 원화 정면 카이트", "en": "Compact Faithful Kite",
        "tag": "균형 · 아담한 표준",
        "desc": "캐릭터를 가리지 않는 아담한 크기에\n뾰족 고딕 상단과 황금 날개 성창을 압축",
        "fn": draw_c1_compact_faithful,
        "back_fn": None,
        "off_fr": [-6, 1], "off_br": [-7, -3],
    },
    {
        "id": "p2", "num": "시안 2", "slug": "02_angled_34_concept",
        "ko": "원화 3/4 사선 투시 카이트", "en": "3/4 Angled Concept Kite",
        "tag": "일러스트 입체 각도",
        "desc": "원화처럼 방패를 살짝 3/4로 튼 입체 투시\n좌측 백금·금장 두꺼운 측면 베벨 강조",
        "fn": draw_c2_angled_34_concept,
        "back_fn": None,
        "off_fr": [-7, 1], "off_br": [-8, -3],
    },
    {
        "id": "p3", "num": "시안 3", "slug": "03_grand_long_kite",
        "ko": "대형 성전 롱 카이트", "en": "Grand Long Kite",
        "tag": "대방패 존재감 · 추천",
        "desc": "01·02 원화의 길고 당당한 대방패 비율\n상하단 금장 클로버 + 3단 다이아 날개 성창",
        "fn": draw_c3_grand_long_kite,
        "back_fn": None,
        "off_fr": [-8, 1], "off_br": [-8, -3],
    },
    {
        "id": "p4", "num": "시안 4", "slug": "04_royal_gold_bevel",
        "ko": "3중 금장·백금 로열 카이트", "en": "Triple-Trim Royal Kite",
        "tag": "전장 시인성 특화",
        "desc": "외곽 금장→순백 띠→내곽 금장 3중 테두리\n어두운 보스전에서도 실루엣 대비 극대화",
        "fn": draw_c4_royal_gold_bevel,
        "back_fn": None,
        "off_fr": [-7, 1], "off_br": [-7, -3],
    },
    {
        "id": "p5", "num": "시안 5", "slug": "05_stepped_gothic_wings",
        "ko": "고딕 단차 + 윙 문장 극대화", "en": "Stepped Gothic Wing Crest",
        "tag": "원화 문장 디테일 최상",
        "desc": "원화 특유의 어깨 계단식 꺾임 실루엣 +\n활짝 솟은 황금 쌍날개·3단 다이아 성창",
        "fn": draw_c5_stepped_gothic_wings,
        "back_fn": None,
        "off_fr": [-8, 1], "off_br": [-8, -3],
    },
]


def to_data_uri(im: Image.Image) -> str:
    bio = io.BytesIO()
    im.save(bio, format="PNG", optimize=True)
    return "data:image/png;base64," + base64.b64encode(bio.getvalue()).decode("ascii")


def extract_concept_shield_crop() -> Image.Image | None:
    """Crop the official shield directly from 01_aegis_concept.png for visual side-by-side reference."""
    if not CONCEPT_IMG.exists():
        return None
    im = Image.open(CONCEPT_IMG).convert("RGBA")
    w, h = im.size
    # Shield sits in right-middle of 01_aegis_concept.png (approx x=52%..86%, y=17%..67%)
    crop = im.crop((int(w * 0.52), int(h * 0.17), int(w * 0.86), int(h * 0.67)))
    crop.thumbnail((116, 168), Image.Resampling.LANCZOS)
    return crop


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


def build_comparison_sheet(built: list[dict], ref_crop: Image.Image | None):
    f_title = load_font(22, bold=True)
    f_sub = load_font(13, bold=False)
    f_name = load_font(14, bold=True)
    f_tag = load_font(11, bold=False)

    cw, ch = 1230, 164
    header_h = 104
    W = 28 + cw
    H = header_h + len(built) * (ch + 10) + 16
    img = Image.new("RGBA", (W, H), (20, 25, 34, 255))
    dr = ImageDraw.Draw(img)
    dr.text((16, 14), "ASTELLA · 01 수호기사 & 02 랜스 창기사 — 공식 컨셉아트 충실 방패 5종 시안", fill=(252, 224, 134, 255), font=f_title)
    dr.text((16, 46), "공식 원화 핵심 요소 100% 반영: 뾰족 고딕 상단(▲) + 황금·순백 베벨 + 클로버 스터드 + 딥 네이비 아치 + 황금 날개 성창 문장", fill=(168, 206, 236, 255), font=f_sub)
    dr.text((16, 68), "시안 1~5는 원화 디자인을 유지한 채 크기 · 3/4 투시 · 3중 금장 테두리 · 어깨 단차/문장 강조 등 도트 표현 방식 5가지를 비교합니다.", fill=(148, 174, 202, 255), font=f_tag)

    # Embed crisp concept-art shield crop on top-right of header!
    if ref_crop is not None:
        rc = ref_crop.copy()
        rc.thumbnail((68, 86), Image.Resampling.LANCZOS)
        rx = W - 210
        dr.rounded_rectangle([rx, 8, W - 16, 96], radius=8, fill=(32, 42, 62, 255), outline=(242, 198, 92, 255))
        img.alpha_composite(rc, (rx + 8, 10 + (84 - rc.height) // 2))
        dr.text((rx + 82, 22), "공식 원화 기준", fill=(252, 224, 134, 255), font=f_tag)
        dr.text((rx + 82, 42), "01 수호기사", fill=(230, 238, 248, 255), font=f_tag)
        dr.text((rx + 82, 58), "02 랜스 창기사", fill=(230, 238, 248, 255), font=f_tag)
        dr.text((rx + 82, 74), "공용 기사단 방패", fill=(156, 196, 230, 255), font=f_tag)

    for idx, item in enumerate(built):
        x0 = 14
        y0 = header_h + idx * (ch + 10)
        is_cur = (item["id"] == "current")
        dr.rounded_rectangle([x0, y0, x0 + cw, y0 + ch], radius=10,
            fill=(28, 34, 46, 255) if not is_cur else (34, 34, 42, 255),
            outline=(116, 128, 148, 255) if is_cur else (78, 102, 134, 255))

        bcol = (146, 156, 174, 255) if is_cur else (246, 200, 86, 255)
        dr.rounded_rectangle([x0 + 12, y0 + 14, x0 + 78, y0 + 36], radius=6, fill=bcol)
        dr.text((x0 + 22, y0 + 16), item["num"], fill=(18, 16, 26, 255), font=f_name)
        dr.text((x0 + 86, y0 + 17), item["tag"], fill=(142, 214, 252, 255) if not is_cur else (186, 194, 210, 255), font=f_tag)
        dr.text((x0 + 12, y0 + 46), item["ko"], fill=(248, 244, 236, 255), font=f_name)
        for li, line in enumerate(item["desc"].split("\n")):
            dr.text((x0 + 12, y0 + 74 + li * 20), line, fill=(178, 196, 218, 255), font=f_tag)
        dr.text((x0 + 12, y0 + 134), f"{item['size'][0]}×{item['size'][1]}px · {item['colors']}색", fill=(236, 206, 128, 255), font=f_tag)

        # Standalone Front & Back (4x)
        sx = x0 + 282
        for bi, (lbl, im_s) in enumerate([("방패 정면 (4×)", item["_front"]), ("방패 후면 (4×)", item["_back"])]):
            bx = sx + bi * 116
            by = y0 + 12
            dr.rounded_rectangle([bx, by, bx + 108, by + 140], radius=8, fill=(58, 66, 84, 255), outline=(92, 108, 134, 255))
            dr.text((bx + 8, by + 6), lbl, fill=(232, 236, 246, 255), font=f_tag)
            up = im_s.resize((im_s.width * 4, im_s.height * 4), Image.Resampling.NEAREST)
            img.alpha_composite(up, (bx + (108 - up.width) // 2, by + 24 + (110 - up.height) // 2))

        # 01 수호기사 Equipped (FR & BL at 3x = 132x132)
        gx = sx + 246
        for gi, (lbl, im_g) in enumerate([("01 수호기사 (정면)", item["_g"]["idle"]["front_right"][0]), ("01 수호기사 (후면)", item["_g"]["idle"]["back_left"][0])]):
            bx = gx + gi * 158
            by = y0 + 12
            dr.rounded_rectangle([bx, by, bx + 150, by + 140], radius=8, fill=(104, 78, 50, 255), outline=(140, 110, 74, 255))
            dr.ellipse([bx + 54, by + 109, bx + 96, by + 117], fill=(74, 54, 34, 255))
            up = im_g.resize((EQ_SIZE * 3, EQ_SIZE * 3), Image.Resampling.NEAREST)
            img.alpha_composite(up, (bx + (150 - up.width) // 2, by + 7))
            dr.text((bx + 8, by + 6), lbl, fill=(246, 236, 212, 255), font=f_tag)

        # 02 랜스 창기사 Equipped (FR & BL at 3x = 132x132)
        lx = gx + 332
        for li, (lbl, im_l) in enumerate([("02 랜스 창기사 (정면)", item["_l"]["idle"]["front_right"][0]), ("02 랜스 창기사 (후면)", item["_l"]["idle"]["back_left"][0])]):
            bx = lx + li * 158
            by = y0 + 12
            dr.rounded_rectangle([bx, by, bx + 150, by + 140], radius=8, fill=(74, 106, 66, 255), outline=(104, 144, 92, 255))
            dr.ellipse([bx + 54, by + 109, bx + 96, by + 117], fill=(52, 76, 46, 255))
            up = im_l.resize((EQ_SIZE * 3, EQ_SIZE * 3), Image.Resampling.NEAREST)
            img.alpha_composite(up, (bx + (150 - up.width) // 2, by + 7))
            dr.text((bx + 8, by + 6), lbl, fill=(234, 248, 228, 255), font=f_tag)

    out_p = OUT_ROOT / "Preview-5ShieldDesigns-Comparison.png"
    img.convert("RGB").save(out_p)
    print("Saved concept-faithful 5 shield designs comparison sheet:", out_p)


def build_html_viewer(built: list[dict], ref_crop: Image.Image | None):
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
    ref_uri = to_data_uri(ref_crop) if ref_crop is not None else ""

    html = f"""<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=920" />
<title>ASTELLA · 수호기사 &amp; 랜스 창기사 — 컨셉아트 충실 방패 5종 시안</title>
<style>
  * {{ box-sizing: border-box; }}
  body {{
    margin: 0; padding: 18px 20px 36px; width: 920px; margin-left: auto; margin-right: auto;
    background: #141922; color: #eceff6; font-family: "Malgun Gothic", sans-serif;
  }}
  h1 {{ margin: 0 0 6px; font-size: 20px; color: #fce086; }}
  .sub {{ font-size: 12.5px; color: #9db4d0; margin-bottom: 12px; line-height: 1.5; }}
  h2 {{ margin: 18px 0 10px; font-size: 15px; color: #f6d574; border-bottom: 1px solid #2b354a; padding-bottom: 5px; }}
  .ref-bar {{
    display: flex; gap: 14px; align-items: center;
    background: #1a2334; border: 1px solid #c99f45; border-radius: 12px; padding: 10px 14px; margin-bottom: 12px;
  }}
  .ref-bar img {{ width: 74px; height: auto; border-radius: 8px; border: 1px solid #485b7c; }}
  .ref-txt {{ font-size: 12px; color: #d3e0f2; line-height: 1.55; }}
  .ref-txt b {{ color: #ffe285; }}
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
  <h1>ASTELLA · 01 수호기사 &amp; 02 랜스 창기사 — 컨셉아트 충실 방패 5종 시안</h1>
  <div class="sub">
    메인라인 <b>Playable12-Sephiria-Tiny</b> · 5종 모두 공식 컨셉아트의 방패 디자인을 그대로 따르되, 세피리아 초소형 도트에서의 <b>크기 · 3/4 투시 · 3중 테두리 · 어깨 단차/문장 밀도</b> 해석 5가지를 비교합니다.
  </div>

  <div class="ref-bar">
    {f'<img src="{ref_uri}" alt="공식 원화 방패" />' if ref_uri else ''}
    <div class="ref-txt">
      <b>공식 컨셉아트 기준 (01 수호기사 · 02 랜스 창기사 공용 기사단 방패)</b><br/>
      ① 뾰족하게 솟은 고딕 상단(▲) + 계단식 어깨 꺾임 + 길게 좁아지는 카이트 하단(▼)<br/>
      ② 외곽 황금 테두리 → 순백 갑주 베벨(+ 상하단 황금 클로버 스터드) → 내곽 황금 테두리 → 딥 네이비 고딕 아치<br/>
      ③ 중앙 <b>3단 다이아 황금 성창 + 위로 솟은 황금 쌍날개 문장</b>
    </div>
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

  <h2>1. 두 직업 실시간 나란히 비교 (동일 적용 / 개별 조합 테스트)</h2>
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

  <h2>2. 기존 vs 원화 충실 5종 전체 비교 (방패 정/후면 + 양 직업 장착 정면/후면)</h2>
  <div id="list"></div>

<script>
const ITEMS = {data_json};
const BY_ID = Object.fromEntries(ITEMS.map(x => [x.id, x]));
let mode = "walk";
let playing = true;
let dir = "front_right";
let bg = "#6f5235";
let fi = 0;
let pickG = "p3";
let pickL = "p3";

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
    print("Saved concept-faithful 5 shield designs HTML viewer:", OUT_ROOT / "index.html")


def main():
    if OUT_ROOT.exists():
        shutil.rmtree(OUT_ROOT)
    (OUT_ROOT / "Sprites").mkdir(parents=True, exist_ok=True)

    g_sword = bw.draw_01_sword_equipped()
    l_lance = bw.draw_02_lance_equipped()
    ref_crop = extract_concept_shield_crop()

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
            "ko": p["ko"], "en": p["en"], "tag": p["tag"], "desc": p["desc"].replace("\n", " "),
            "size": [front_im.width, front_im.height],
            "colors": int(colors),
            "frontPng": f"Sprites/{p['slug']}_front.png",
            "backPng": f"Sprites/{p['slug']}_back.png",
        }
        manifest.append(entry)
        built.append({**entry, "desc": p["desc"], "_front": front_im, "_back": back_im, "_g": g_eq, "_l": l_eq})
        print(f"  [{p['num']}] {p['ko']} ({front_im.width}x{front_im.height}, {colors} colors)")

    (OUT_ROOT / "shield_designs_manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    build_comparison_sheet(built, ref_crop)
    build_html_viewer(built, ref_crop)
    print("ALL 5 CONCEPT-ART-FAITHFUL SHIELD PROPOSALS BUILT SUCCESSFULLY!")


if __name__ == "__main__":
    main()
