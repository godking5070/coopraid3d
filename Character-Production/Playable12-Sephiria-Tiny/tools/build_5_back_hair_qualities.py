"""
Build 5 BACK-VIEW HAIR RENDERING QUALITY Tiers (1 ~ 5) while keeping:
  - 100% EXACT SAME SILHOUETTE & SHAPE (0-pixel alpha/outline diff mathematically asserted!)
  - 100% UNTOUCHED EXISTING MAIN 12-CHARACTER FILES (outputs strictly into Hair-Back-5Qualities/)
  - 100% UNTOUCHED FRONT VIEW, HEADGEAR, CAPE, LEGS, AND WEAPONS!

Showcases Row 0 (Current Main Approved Back) + 5 Back-Hair Quality Tiers across 6 diverse hairstyles
(01 수호기사, 02 랜스 창기사, 03 성전 망치 기사, 05 음유시인, 08 용창사, 11 성운술사):
  1. 부드러운 3D 구형 볼륨 음영 (Smooth 3D Spherical Volume)
  2. 세로 머릿결 스트랜드 리듬 (Vertical Hair Strand Rhythm)
  3. 더블 천사링 실크 광택 (Double Angel-Ring Silk Sheen)
  4. 6단계 파스텔 휴시프트 그라데이션 (Rich 6-Step Pastel Hue-Shift Gradient)
  5. 마스터 실크 웨이브 풀렌더링 (Master Silk-Wave Full Rendering: 3D볼륨 + 천사링 + 세로 결 + 투톤 파스텔 통합)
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

TOOLS_DIR = Path(__file__).resolve().parent
if str(TOOLS_DIR) not in sys.path:
    sys.path.insert(0, str(TOOLS_DIR))

import build_sephiria_12 as base12
import build_5_hair_qualities as hair5

REPO_ROOT = Path(__file__).resolve().parents[3]
SEPH_ROOT = REPO_ROOT / "Character-Production" / "Playable12-Sephiria-Tiny"
OUT_ROOT  = SEPH_ROOT / "Hair-Back-5Qualities"

DIRS = [
    ("back_right",  "후면우"),
    ("back_left",   "후면좌"),
    ("front_right", "정면우"),
    ("front_left",  "정면좌"),
]

SELECTED_SLUGS = hair5.SELECTED_SLUGS
META_BY_SLUG   = hair5.META_BY_SLUG

# Rich 7-tone painter's hue-shifted hair ramps (still calm enough that #ffffff weapons pop cleanly!)
EXT_RAMPS = {
    "01_guardian": {
        "hi2":  (246, 246, 252, 255),  # crisp silk specular peak
        "hi":   (234, 234, 246, 255),
        "mid":  (208, 210, 224, 255),
        "sh":   (158, 162, 192, 255),
        "deep": (114, 118, 156, 255),
        "tip_l":(214, 206, 238, 255),  # luminous pearly-lilac upper blend
        "tip":  (186, 178, 224, 255),  # soft lilac lower tips
    },
    "02_lance_knight": {
        "hi2":  (252, 238, 178, 255),
        "hi":   (246, 220, 142, 255),
        "mid":  (228, 190, 106, 255),
        "sh":   (186, 138, 62, 255),
        "deep": (140, 94, 42, 255),
        "tip_l":(224, 174, 88, 255),
        "tip":  (204, 146, 68, 255),
    },
    "03_hammer_knight": {
        "hi2":  (246, 242, 252, 255),
        "hi":   (234, 228, 246, 255),
        "mid":  (210, 204, 224, 255),
        "sh":   (160, 152, 186, 255),
        "deep": (116, 108, 148, 255),
        "tip_l":(216, 194, 236, 255),
        "tip":  (192, 166, 222, 255),
    },
    "05_bard": {
        "hi2":  (252, 218, 202, 255),
        "hi":   (244, 196, 180, 255),
        "mid":  (228, 162, 148, 255),
        "sh":   (186, 112, 106, 255),
        "deep": (140, 78, 82, 255),
        "tip_l":(226, 146, 146, 255),
        "tip":  (206, 118, 128, 255),
    },
    "08_dragon_lancer": {
        "hi2":  (166, 152, 222, 255),
        "hi":   (128, 114, 186, 255),
        "mid":  (84, 74, 134, 255),
        "sh":   (56, 48, 102, 255),
        "deep": (38, 32, 74, 255),
        "tip_l":(146, 122, 204, 255),  # smooth indigo -> lavender mid-blend!
        "tip":  (184, 156, 228, 255),  # dreamy pastel lavender tips!
    },
    "11_nebula_mage": {
        "hi2":  (170, 156, 226, 255),
        "hi":   (130, 116, 192, 255),
        "mid":  (82, 72, 136, 255),
        "sh":   (54, 46, 100, 255),
        "deep": (36, 30, 72, 255),
        "tip_l":(150, 126, 208, 255),
        "tip":  (188, 160, 230, 255),
    },
}


def draw_back_hair_quality_right(
    meta: dict,
    qtier: int,
    head_dy: int = 0,
    body_dy: int = 0,
    walk_step: int | None = None,
) -> np.ndarray:
    """
    Start from the EXACT approved main `back_right` sprite and re-render ONLY the interior hair pixels
    according to `qtier` (0=current main baseline, 1..5=5 distinct back-hair rendering qualities).
    100.0% SILHOUETTE & OUTLINE LOCKED (zero shape pixels added or removed!).
    """
    base_arr = base12.draw_facing_right_34(meta, is_back=True, head_dy=head_dy, body_dy=body_dy, walk_step=walk_step)
    if qtier == 0:
        return base_arr

    arr = base_arr.copy()
    slug = meta["slug"]
    hs = meta["hair_style"]
    r = EXT_RAMPS[slug]
    hi2, hi, mid, sh, deep, tip_l, tip = r["hi2"], r["hi"], r["mid"], r["sh"], r["deep"], r["tip_l"], r["tip"]

    if walk_step is not None:
        if walk_step in (0, 2):
            head_dy, body_dy = 0, 0
        else:
            head_dy, body_dy = -1, -1
    hy = 7 + head_dy
    by = 14 + body_dy

    # Build exact boolean mask of EXISTING HAIR PIXELS ONLY (never touch outline, headgear, skin, cape, boots!)
    orig_hair_cols = {
        tuple(meta["hair"][:3]),
        tuple(meta["hair_s"][:3]),
        tuple(meta["hair_hi"][:3]),
        tuple(meta["hair_deep"][:3]),
        tuple(meta["hair_tip"][:3]),
    }
    hair_mask = np.zeros((24, 24), dtype=bool)
    for y in range(24):
        for x in range(24):
            if base_arr[y, x, 3] == 255 and tuple(int(v) for v in base_arr[y, x, :3]) in orig_hair_cols:
                hair_mask[y, x] = True

    def hput(x: int, y: int, col):
        if 0 <= x < 24 and 0 <= y < 24 and hair_mask[y, x]:
            arr[y, x] = col

    # ------------------------------------------------------------------
    # TIER 1: 부드러운 3D 구형 볼륨 음영 (Smooth 3D Spherical Volume)
    # ------------------------------------------------------------------
    if qtier == 1:
        for y in range(24):
            for x in range(24):
                if not hair_mask[y, x]:
                    continue
                # Head crown spherical 3D lighting (light from upper-right (13.0, hy+1.5))
                if y <= hy + 5:
                    d = ((x - 12.6) / 3.6) ** 2 + ((y - (hy + 1.5)) / 3.2) ** 2
                    if d <= 0.42:
                        col = hi
                    elif d <= 1.25:
                        col = mid
                    elif x <= 9 or y >= hy + 5:
                        col = deep if (x <= 8 and y >= hy + 4) else sh
                    else:
                        col = sh
                else:
                    # Smooth rounded cylinder drape on back hair (left shadow -> soft lit right-mid -> soft tip)
                    if x <= 7:
                        col = deep if y >= by + 1 else sh
                    elif x <= 9:
                        col = tip if y >= by + 2 else sh
                    elif x <= 13:
                        col = tip if y >= by + 2 else (hi if y == hy + 6 else mid)
                    else:
                        col = tip if y >= by + 2 else sh
                hput(x, y, col)

    # ------------------------------------------------------------------
    # TIER 2: 세로 머릿결 스트랜드 리듬 (Vertical Hair Strand Rhythm)
    # ------------------------------------------------------------------
    elif qtier == 2:
        for y in range(24):
            for x in range(24):
                if not hair_mask[y, x]:
                    continue
                if y <= hy + 4:
                    # Crown dome with crisp parted radial crown strands!
                    if y <= hy + 1:
                        col = hi if 10 <= x <= 14 else mid
                    elif y == hy + 2:
                        col = hi if x in (10, 12, 14) else mid
                    else:
                        col = sh if x in (8, 11, 14) else (mid if x > 8 else deep)
                else:
                    # Distinct flowing vertical hair-strand locks (alternating ridge / groove down back!)
                    if hs == "long":
                        if y >= by + 2:
                            col = sh if x in (9, 12, 15) else tip
                        elif y == by + 1:
                            col = deep if x in (7, 10, 13) else (tip_l if x in (8, 11, 14) else mid)
                        else:
                            col = sh if x in (8, 11, 14) else (hi if (y == hy + 6 and x in (10, 12, 13)) else mid)
                    else:
                        # Crisp vertical bob strand separation!
                        if y >= hy + 6:
                            col = deep if x in (8, 11, 14) else tip
                        else:
                            col = sh if x in (8, 11, 14) else (hi if x in (10, 13) else mid)
                hput(x, y, col)

    # ------------------------------------------------------------------
    # TIER 3: 더블 천사링 & 실크 광택 리본 (Double Angel-Ring Silk Sheen)
    # ------------------------------------------------------------------
    elif qtier == 3:
        for y in range(24):
            for x in range(24):
                if not hair_mask[y, x]:
                    continue
                # Base clean 3D fill first
                col = sh if x <= 8 else (tip if y >= by + 2 else mid)
                # Primary glossy crown angel-ring with specular peak (y=hy+1..hy+2) + crisp dark band beneath!
                if y == hy:
                    col = hi if 10 <= x <= 14 else mid
                elif y == hy + 1 and 10 <= x <= 13:
                    col = hi2 if x in (11, 12) else hi
                elif y == hy + 2 and x in (9, 10, 11, 12, 13, 14):
                    col = hi2 if x in (10, 13) else hi
                elif y == hy + 3 and 9 <= x <= 14:
                    col = deep if x in (9, 11, 14) else sh  # crisp shadow groove makes angel-ring POP!
                elif y == hy + 4:
                    col = mid if 9 <= x <= 14 else sh
                # Secondary lower silk wave sheen ribbon across mid-back (y=hy+6..hy+7 for long, hy+5 for bob)!
                if hs == "long":
                    if y == hy + 6 and 9 <= x <= 14:
                        col = hi2 if x in (11, 12) else hi
                    elif y == hy + 7 and 8 <= x <= 15:
                        col = sh if x in (8, 11, 14) else mid
                    elif y == by:
                        col = sh if x <= 9 else mid
                    elif y == by + 1:
                        col = tip_l if 8 <= x <= 14 else sh
                    elif y >= by + 2:
                        col = tip if x not in (10, 14) else sh
                else:
                    if y == hy + 5 and 9 <= x <= 14:
                        col = hi if x in (10, 11, 13) else mid
                    elif y >= hy + 6:
                        col = tip if x not in (9, 13) else deep
                hput(x, y, col)

    # ------------------------------------------------------------------
    # TIER 4: 6단계 파스텔 휴시프트 깊이 그라데이션 (Rich 6-Step Pastel Gradient)
    # ------------------------------------------------------------------
    elif qtier == 4:
        for y in range(24):
            for x in range(24):
                if not hair_mask[y, x]:
                    continue
                if hs == "long":
                    # Smooth painterly vertical gradient: hi2 -> hi -> mid -> sh -> tip_l -> tip!
                    if y <= hy + 1:
                        col = hi2 if 11 <= x <= 13 else (hi if 9 <= x <= 14 else mid)
                    elif y <= hy + 3:
                        col = hi if 10 <= x <= 14 else (mid if x >= 9 else sh)
                    elif y <= hy + 5:
                        col = mid if 9 <= x <= 14 else (deep if x <= 7 else sh)
                    elif y == hy + 6:
                        col = mid if 9 <= x <= 14 else sh
                    elif y == hy + 7:
                        col = tip_l if 9 <= x <= 14 else (deep if x <= 7 else sh)
                    elif y == by:
                        col = tip_l if 8 <= x <= 15 else sh
                    elif y == by + 1:
                        col = tip if 7 <= x <= 15 else tip_l
                    else:
                        col = tip if x not in (10, 14) else tip_l
                else:
                    # Smooth bob crown-to-tip pastel gradient!
                    if y <= hy + 1:
                        col = hi2 if 11 <= x <= 13 else hi
                    elif y <= hy + 3:
                        col = hi if 10 <= x <= 14 else mid
                    elif y == hy + 4:
                        col = mid if x >= 9 else sh
                    elif y == hy + 5:
                        col = tip_l if 9 <= x <= 14 else sh
                    else:
                        col = tip if 8 <= x <= 15 else deep
                hput(x, y, col)

    # ------------------------------------------------------------------
    # TIER 5: 마스터 실크 웨이브 풀렌더링 (Master Silk-Wave Full Rendering!)
    # Combines 3D Spherical Volume + Specular Angel-Ring + Silky Vertical Strands + 2-Step Pastel Tips!
    # ------------------------------------------------------------------
    elif qtier == 5:
        for y in range(24):
            for x in range(24):
                if not hair_mask[y, x]:
                    continue
                if y <= hy:
                    col = hi if 10 <= x <= 14 else mid
                elif y == hy + 1:
                    col = hi2 if x in (11, 12) else (hi if x in (10, 13) else (sh if x <= 8 else mid))
                elif y == hy + 2:
                    # Curved specular angel-ring crown!
                    col = hi2 if x in (10, 13) else (hi if x in (9, 11, 12, 14) else sh)
                elif y == hy + 3:
                    # Soft parting shadow tuck directly beneath angel-ring
                    col = deep if x in (8, 11) else (sh if x in (9, 13, 14) else mid)
                elif y == hy + 4:
                    col = deep if x <= 7 else (sh if x in (8, 11, 14) else mid)
                elif y == hy + 5:
                    if hs == "long":
                        col = deep if x <= 7 else (sh if x in (8, 11, 14) else (hi if x in (10, 12) else mid))
                    else:
                        col = sh if x in (7, 8, 11, 14) else (hi if x in (10, 12, 13) else tip_l)
                else:
                    if hs == "long":
                        if y == hy + 6:
                            # Secondary silk wave crest catching light across mid-back!
                            col = sh if x in (7, 8, 11, 15) else (hi2 if x == 12 else (hi if x in (10, 13) else mid))
                        elif y == hy + 7:
                            # Smooth sculpted strand folds transitioning into pastel blend
                            col = deep if x in (7, 11) else (sh if x in (8, 14) else (tip_l if x in (9, 10, 12, 13) else mid))
                        elif y == by:
                            col = deep if x <= 6 else (sh if x in (7, 10, 14) else tip_l)
                        elif y == by + 1:
                            col = sh if x in (6, 10, 13) else (tip if x in (7, 8, 11, 12, 14) else tip_l)
                        else:
                            # Luminous scalloped pastel wavy tips with crisp strand shadows!
                            col = sh if x in (10, 14) else (hi if (y == by + 2 and x == 12 and slug not in ("08_dragon_lancer", "11_nebula_mage")) else tip)
                    else:
                        # Master bob lower curl depth + luminous pastel C-curl rim!
                        if y == hy + 6:
                            col = deep if x in (8, 11, 14) else (tip_l if x in (9, 10, 12, 13) else tip)
                        else:
                            col = sh if x == 11 else tip
                hput(x, y, col)

    # MATHEMATICAL GUARANTEE: Exact 0-pixel silhouette/shape change!
    assert np.array_equal(arr[:, :, 3] > 0, base_arr[:, :, 3] > 0), f"Silhouette changed for {slug} qtier={qtier}!"
    return arr


def render_dir(meta: dict, qtier: int, dk: str, head_dy=0, body_dy=0, walk_step=None) -> Image.Image:
    if dk in ("front_right", "front_left"):
        arr = base12.draw_facing_right_34(meta, is_back=False, head_dy=head_dy, body_dy=body_dy, walk_step=walk_step)
    else:
        arr = draw_back_hair_quality_right(meta, qtier=qtier, head_dy=head_dy, body_dy=body_dy, walk_step=walk_step)
    if dk in ("front_left", "back_left"):
        arr = arr[:, ::-1, :].copy()
    return Image.fromarray(arr, "RGBA")


def build_back_stage(eq_map: dict[str, dict[str, list[Image.Image]]], fi: int = 0) -> Image.Image:
    sw, sh = 240, 60
    bg = np.zeros((sh, sw, 4), dtype=np.uint8)
    GRASS_D, GRASS_M = (74, 108, 66, 255), (94, 132, 78, 255)
    DIRT_M = (124, 90, 56, 255)
    bg[:, :] = GRASS_D
    rng = np.random.default_rng(303)
    for _ in range(115):
        bg[int(rng.integers(0, sh)), int(rng.integers(0, sw))] = GRASS_M
    bg[14:52, 6:sw - 6] = DIRT_M
    for x in range(8, sw - 8, 3):
        dy = (x * 7) % 3
        bg[13:15 + dy, x:x + 2] = GRASS_M
        bg[50 - dy:53, x:x + 2] = GRASS_M

    frame = Image.fromarray(bg, "RGBA")
    dr = ImageDraw.Draw(frame)
    xs = [22, 60, 100, 140, 180, 218]
    dks = ["back_right", "back_right", "back_right", "back_left", "back_left", "back_left"]
    foot_y = 43
    for slug, cx, dk in zip(SELECTED_SLUGS, xs, dks):
        dr.ellipse([cx - 5, foot_y - 1, cx + 5, foot_y + 1], fill=(86, 60, 36, 255))
        sp = eq_map[slug][dk][fi]
        frame.alpha_composite(sp, (cx - 22, foot_y - 35))
    return frame


QTIERS = [
    {
        "id": "기준", "qtier": 0, "slug": "00_current_main_back",
        "title": "현재 메인 후면 기준 (실루엣·형태 100% 고정 기준선)",
        "desc": "기존 파일은 그대로 보존하며, 아래 1~5번은 외곽 형태를 단 1픽셀도 바꾸지 않고 내부 머릿결 퀄리티만 높인 시안입니다.",
    },
    {
        "id": "1", "qtier": 1, "slug": "01_smooth_3d_volume",
        "title": "후면 퀄리티 1. 부드러운 3D 구형 볼륨 음영",
        "desc": "형태 100% 동일 · 납작한 뒷면을 둥근 구형·원통 빛감으로 정리해 차분하고 깔끔한 입체감 구현",
    },
    {
        "id": "2", "qtier": 2, "slug": "02_vertical_strands",
        "title": "후면 퀄리티 2. 세로 머릿결 스트랜드 리듬",
        "desc": "형태 100% 동일 · 정수리부터 끝단까지 흐르는 세로 가닥 명암 리듬으로 찰랑이는 머릿결 질감 강조",
    },
    {
        "id": "3", "qtier": 3, "slug": "03_double_angel_ring",
        "title": "후면 퀄리티 3. 더블 천사링 & 실크 광택 리본",
        "desc": "형태 100% 동일 · 정수리 주 천사링 + 등 중간 2차 실크 광택 띠와 대비 음영으로 화사한 애니 도트 광택 구현",
    },
    {
        "id": "4", "qtier": 4, "slug": "04_pastel_6step_gradient",
        "title": "후면 퀄리티 4. 6단계 파스텔 휴시프트 그라데이션",
        "desc": "형태 100% 동일 · 정수리 밝은 빛 → 중간 본색 → 2단 파스텔 투톤 끝단으로 이어지는 풍부한 회화적 색감 그라데이션",
    },
    {
        "id": "5", "qtier": 5, "slug": "05_master_silk_wave",
        "title": "후면 퀄리티 5. 마스터 실크 웨이브 풀렌더링 (종합 최고 밀도)",
        "desc": "형태 100% 동일 · 3D 입체 볼륨 + 더블 천사링 광택 + 세로 실크 결 + 2단 파스텔 투톤을 정교하게 모두 통합",
    },
]


def main():
    if OUT_ROOT.exists():
        shutil.rmtree(OUT_ROOT)
    OUT_ROOT.mkdir(parents=True, exist_ok=True)

    BOUNCE_4F = [(0, 0), (-1, -1), (0, 0), (1, 0)]
    results = []

    for q in QTIERS:
        qdir = OUT_ROOT / q["slug"]
        qdir.mkdir(parents=True, exist_ok=True)
        ui_all, uw_all, ei_all, ew_all = {}, {}, {}, {}
        for slug in SELECTED_SLUGS:
            meta = META_BY_SLUG[slug]
            ui_all[slug], uw_all[slug], ei_all[slug], ew_all[slug] = {}, {}, {}, {}
            for dk, _ in DIRS:
                ui, uw, ei, ew = [], [], [], []
                for fi, (hdy, bdy) in enumerate(BOUNCE_4F):
                    im = render_dir(meta, q["qtier"], dk, head_dy=hdy, body_dy=bdy, walk_step=None)
                    eim = hair5.composite_weapon(slug, im, dk, dy=bdy)
                    ui.append(im); ei.append(eim)
                    if fi == 0:
                        im.save(qdir / f"{slug}_{dk}_unarmed.png")
                        eim.save(qdir / f"{slug}_{dk}_equipped.png")
                for wi in range(4):
                    wim = render_dir(meta, q["qtier"], dk, walk_step=wi)
                    weim = hair5.composite_weapon(slug, wim, dk, dy=(-1 if wi in (1, 3) else 0))
                    uw.append(wim); ew.append(weim)
                ui_all[slug][dk] = ui; uw_all[slug][dk] = uw
                ei_all[slug][dk] = ei; ew_all[slug][dk] = ew

        stage = build_back_stage(ei_all, fi=0)
        stage.resize((stage.width * 2, stage.height * 2), Image.Resampling.NEAREST).convert("RGB").save(
            qdir / f"Preview_{q['slug']}_BackStage.png"
        )
        results.append({"spec": q, "ui": ui_all, "uw": uw_all, "ei": ei_all, "ew": ew_all, "stage": stage})
        print(f"Built Back Quality [{q['id']}] {q['title']}")

    # Master Comparison Poster PNG (4x Back Close-ups + Integer 2x Equipped Back Stage!)
    f_title = hair5.load_font(22, bold=True)
    f_sub   = hair5.load_font(13, bold=False)
    f_ctit  = hair5.load_font(15, bold=True)
    f_cdesc = hair5.load_font(11, bold=False)
    f_lbl   = hair5.load_font(10, bold=False)

    W = 1170
    row_h = 196
    H = 76 + len(QTIERS) * (row_h + 10) + 14
    poster = Image.new("RGBA", (W, H), (20, 24, 24, 255))
    dr = ImageDraw.Draw(poster)
    dr.text((18, 14), "ASTELLA · 후면 머리카락 퀄리티 5단계 비교 (외곽 형태 100% 고정 · 기존 메인 보존)", fill=(246, 218, 134, 255), font=f_title)
    dr.text((18, 44), "왼쪽: 6종 후면 오른쪽(BR) 4× 확대 비교  |  오른쪽: 후면(BR·BL) 무기 장착 인게임 실감 (정수 2×)", fill=(166, 204, 166, 255), font=f_sub)

    for idx, res in enumerate(results):
        sp = res["spec"]
        y0 = 74 + idx * (row_h + 10)
        is_base = sp["qtier"] == 0
        fill_c = (38, 42, 46, 255) if is_base else (30, 38, 34, 255)
        out_c  = (120, 142, 164, 255) if is_base else (78, 106, 80, 255)
        badge_c = (160, 186, 216, 255) if is_base else (242, 200, 92, 255)
        dr.rounded_rectangle([16, y0, W - 16, y0 + row_h], radius=11, fill=fill_c, outline=out_c)
        dr.rounded_rectangle([26, y0 + 9, 64, y0 + 31], radius=6, fill=badge_c)
        dr.text((31 if is_base else 40, y0 + 11), sp["id"], fill=(22, 18, 30, 255), font=f_ctit)
        dr.text((74, y0 + 10), sp["title"], fill=(248, 244, 234, 255), font=f_ctit)
        dr.text((74, y0 + 33), sp["desc"], fill=(176, 206, 174, 255), font=f_cdesc)

        for hi, slug in enumerate(SELECTED_SLUGS):
            meta = META_BY_SLUG[slug]
            bx = 26 + hi * 102
            by = y0 + 54
            dr.rounded_rectangle([bx, by, bx + 96, by + 132], radius=7, fill=(84, 66, 52, 255), outline=(122, 98, 76, 255))
            dr.ellipse([bx + 26, by + 94, bx + 70, by + 102], fill=(62, 48, 36, 255))
            im = res["ui"][slug]["back_right"][0].resize((96, 96), Image.Resampling.NEAREST)
            poster.alpha_composite(im, (bx, by + 14))
            dr.text((bx + 5, by + 114), f"{meta['num']} {meta['ko'][:5]}", fill=(246, 236, 212, 255), font=f_lbl)

        st_x, st_y = 656, y0 + 60
        st_2x = res["stage"].resize((480, 120), Image.Resampling.NEAREST)
        poster.alpha_composite(st_2x, (st_x, st_y))
        dr.rounded_rectangle([st_x, st_y, st_x + 480, st_y + 120], radius=7, outline=(108, 148, 96, 255), width=2)
        dr.text((st_x + 8, st_y + 4), "후면 무기 장착 인게임 (정수 2×)", fill=(236, 248, 228, 255), font=f_lbl)

    out_poster = OUT_ROOT / "Preview-5BackHairQualities-Comparison.png"
    poster.convert("RGB").save(out_poster)
    print("Saved 5 Back-Hair Qualities Poster:", out_poster)

    # Interactive HTML Viewer (Defaults to BACK_RIGHT 5x zoom for crystal-clear pixel-by-pixel comparison!)
    payload = []
    for res in results:
        sp = res["spec"]
        hlist = []
        for slug in SELECTED_SLUGS:
            meta = META_BY_SLUG[slug]
            hlist.append({
                "num": meta["num"], "slug": slug, "ko": meta["ko"],
                "ui": {dk: [hair5.png_b64(im) for im in res["ui"][slug][dk]] for dk, _ in DIRS},
                "uw": {dk: [hair5.png_b64(im) for im in res["uw"][slug][dk]] for dk, _ in DIRS},
                "ei": {dk: [hair5.png_b64(im) for im in res["ei"][slug][dk]] for dk, _ in DIRS},
                "ew": {dk: [hair5.png_b64(im) for im in res["ew"][slug][dk]] for dk, _ in DIRS},
            })
        payload.append({"id": sp["id"], "title": sp["title"], "desc": sp["desc"], "isBase": sp["qtier"] == 0, "heroes": hlist})

    html = f"""<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=920" />
<title>Astella · 후면 머리카락 퀄리티 5단계 비교 (형태 100% 고정)</title>
<style>
  * {{ box-sizing: border-box; }}
  body {{ width: 900px; margin: 0 auto; padding: 16px 12px 40px; background: #161d19; color: #f3efe4; font-family: 'Malgun Gothic', 'Apple SD Gothic Neo', sans-serif; }}
  h1 {{ margin: 0 0 6px; font-size: 19.5px; color: #f4d37c; }}
  .sub {{ font-size: 12.5px; color: #a7c5a3; margin-bottom: 12px; }}
  .bar {{ display: flex; flex-wrap: wrap; gap: 7px; align-items: center; background: #222d26; border: 1px solid #425c45; border-radius: 10px; padding: 9px 11px; margin-bottom: 14px; }}
  .bar button {{ background: #2f4034; color: #f3efe4; border: 1px solid #557658; border-radius: 7px; padding: 6px 10px; font-size: 12.5px; cursor: pointer; }}
  .bar button.active {{ background: #e8be5a; color: #1d1724; font-weight: 700; border-color: #ffe399; }}
  .sep {{ width: 1px; height: 22px; background: #46624a; margin: 0 2px; }}
  .ccard {{ background: #202a24; border: 1px solid #425e46; border-radius: 12px; padding: 11px; margin-bottom: 12px; }}
  .ccard.base {{ background: #242930; border-color: #6b8099; }}
  .chd {{ display: flex; align-items: center; gap: 8px; margin-bottom: 4px; }}
  .badge {{ background: #e8be5a; color: #1d1724; font-weight: 800; font-size: 12px; padding: 2px 8px; border-radius: 6px; }}
  .ccard.base .badge {{ background: #9cb6d6; }}
  .ctit {{ font-size: 14.5px; font-weight: 700; }}
  .cdesc {{ font-size: 11.5px; color: #bdd4ba; margin-bottom: 9px; }}
  .hgrid {{ display: grid; grid-template-columns: repeat(6, 1fr); gap: 6px; }}
  .hcell {{ background: #5a4636; border: 1px solid #8a6946; border-radius: 7px; padding: 6px 2px 5px; text-align: center; }}
  .hcell img {{ image-rendering: pixelated; image-rendering: crisp-edges; display: block; margin: 0 auto; }}
  .hlbl {{ font-size: 10.5px; color: #f4e6cc; margin-top: 3px; font-weight: 700; }}
</style>
</head>
<body>
  <h1>ASTELLA · 후면 머리카락 퀄리티 5단계 비교 (형태 100% 고정 · 기존 보존)</h1>
  <div class="sub">외곽 실루엣은 단 1픽셀도 변경하지 않고, 내부 음영·광택·머릿결·그라데이션 밀도만 5단계로 비교합니다.</div>
  <div class="bar">
    <button class="dbtn active" data-d="back_right">후면우</button>
    <button class="dbtn" data-d="back_left">후면좌</button>
    <button class="dbtn" data-d="front_right">정면우(참고)</button>
    <div class="sep"></div>
    <button class="ebtn active" data-eq="0">🧍 비무장 확대</button>
    <button class="ebtn" data-eq="1">⚔️ 무기 장착</button>
    <div class="sep"></div>
    <button class="mbtn active" data-m="idle">🧍 대기 (4F)</button>
    <button class="mbtn" data-m="walk">🚶 걷기 (4F)</button>
    <div class="sep"></div>
    <button id="btnPlay" class="active">▶ 재생 중</button>
    <button class="bgbtn active" data-bg="#5a4636">흙길</button>
    <button class="bgbtn" data-bg="#4a6c42">잔디</button>
    <button class="bgbtn" data-bg="#1d2536">다크</button>
  </div>
  <div id="root"></div>
<script>
const QTIERS = {json.dumps(payload, ensure_ascii=False)};
let curDir = "back_right";
let equipped = false;
let mode = "idle";
let playing = true;
let frameIdx = 0;

const root = document.getElementById("root");
const refs = [];
for (const c of QTIERS) {{
  const card = document.createElement("div");
  card.className = "ccard" + (c.isBase ? " base" : "");
  card.innerHTML = `<div class="chd"><span class="badge">${{c.id}}</span><span class="ctit">${{c.title}}</span></div><div class="cdesc">${{c.desc}}</div><div class="hgrid"></div>`;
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
  const px = 120;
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

document.querySelectorAll(".dbtn").forEach(b => b.onclick = () => {{
  curDir = b.dataset.d;
  document.querySelectorAll(".dbtn").forEach(x => x.classList.toggle("active", x === b));
  refresh();
}});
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
    print("Saved 5 Back-Hair Qualities HTML Viewer:", OUT_ROOT / "index.html")


if __name__ == "__main__":
    main()
