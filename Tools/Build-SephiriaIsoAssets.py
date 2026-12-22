#!/usr/bin/env python3
"""
Pack Sephiria pixel-art characters (13), bosses (3 stages), and handcrafted 2:1 isometric
pixel-art diamond arenas (3 stages) into Assets/Astella2D/Resources/Astella2D/Sephiria/.

Pixel density contract (1:1 unified Sephiria pixel grid at PPU = 16):
- Characters : 44x44 equipped cell (body 24x24 inside), 4 cols (frames) x 4 rows (FR, FL, BL, BR) = 176x176
               foot pivot = (22, 35) from top-left -> Unity pivot (0.5, 9/44)
- Bosses     : 96x96 native cell, 4 cols (frames) x 4 rows (FR, FL, BL, BR) = 384x384
               foot pivot = (48, 86) from top-left -> Unity pivot (0.5, 10/96)
- Arenas     : 960x600 Sephiria x FF14 3/4 top-down rectangular boss rooms at PPU = 16 (60 x 37.5 world units)
               origin (0, 0) at pixel (480, 310) -> Unity pivot (0.5, 290/600)
               playable rectangular floor: 448x264px (28.0u x 16.5u, 14x12 tiles of 32x22px, 3/4 ratio 0.68)
               playable clamp half-axes = (13.0u, 7.4u) cleanly inside stone walls
               stage-specific north wall architecture + 3/4 rectangular pillars, braziers, and courtyard props
"""

from __future__ import annotations

import importlib.util
import json
import math
import shutil
import sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw

ASTELLA_ROOT = Path(r"C:\Astella\Astella")
CHAR_REPO = Path(r"C:\Users\godki\orca\workspaces\Astella\Character-resource")
BOSS_REPO = Path(r"C:\Users\godki\orca\workspaces\Astella\boss-reasource")

SEPH_CHAR_ROOT = CHAR_REPO / "Character-Production" / "Playable12-Sephiria-Tiny"
BOSS_ROOT = BOSS_REPO / "Boss-Production"
OUT_ROOT = ASTELLA_ROOT / "Assets" / "Astella2D" / "Resources" / "Astella2D" / "Sephiria"

DIRS = ["front_right", "front_left", "back_left", "back_right"]

ROSTER_MAP = [
    ("01_guardian", "guardian"),
    ("02_lance_knight", "lance-knight"),
    ("03_hammer_knight", "hammer-knight"),
    ("04_chronomancer", "chronomancer"),
    ("05_bard", "bard"),
    ("06_alchemist", "alchemist"),
    ("07_dual_blade", "dual-blade"),
    ("08_dragon_lancer", "dragon-lancer"),
    ("09_forest_archer", "forest-archer"),
    ("10_machinist", "machinist"),
    ("11_nebula_mage", "nebula-mage"),
    ("12_causality_mage", "causality-mage"),
]

BOSS_MAP = [
    # Stage 1: Village Guardian (Normal 96px + Awakened Hard Gargoyle 128px)
    (
        "stage1_guardian",
        BOSS_ROOT / "Stage1-Guardian-Sephiria" / "01_normal" / "Idle-4F" / "01_normal_Idle_4F_Sheet.png",
        BOSS_ROOT / "Stage1-Guardian-Sephiria" / "01_normal" / "Walk-4F" / "01_normal_Walk_4F_Sheet.png",
        BOSS_ROOT / "Stage1-Guardian-Sephiria" / "02_hard_gargoyle" / "Idle-4F" / "02_hard_gargoyle_Idle_4F_Sheet.png",
        BOSS_ROOT / "Stage1-Guardian-Sephiria" / "02_hard_gargoyle" / "Walk-4F" / "02_hard_gargoyle_Walk_4F_Sheet.png",
    ),
    # Stage 2: Flora Gear (Normal 96px + Awakened Hard 4-legged Predator 128px)
    (
        "stage2_floragear",
        BOSS_ROOT / "Stage2-FloraGear-Sephiria" / "01_normal" / "Idle-4F" / "s2_flora_normal_Idle_4F_Sheet.png",
        BOSS_ROOT / "Stage2-FloraGear-Sephiria" / "01_normal" / "Walk-4F" / "s2_flora_normal_Walk_4F_Sheet.png",
        BOSS_ROOT / "Stage2-FloraGear-Sephiria" / "02_hard" / "Idle-4F" / "s2_flora_hard_Idle_4F_Sheet.png",
        BOSS_ROOT / "Stage2-FloraGear-Sephiria" / "02_hard" / "Walk-4F" / "s2_flora_hard_Walk_4F_Sheet.png",
    ),
    # Stage 3: Campanella (Normal 96px + Awakened Hard Bell Colossus 128px)
    (
        "stage3_campanella",
        BOSS_ROOT / "Stage3-Campanella-Sephiria" / "01_normal" / "Idle-4F" / "s3_campanella_normal_Idle_4F_Sheet.png",
        BOSS_ROOT / "Stage3-Campanella-Sephiria" / "01_normal" / "Walk-4F" / "s3_campanella_normal_Walk_4F_Sheet.png",
        BOSS_ROOT / "Stage3-Campanella-Sephiria" / "02_hard" / "Idle-4F" / "s3_campanella_hard_Idle_4F_Sheet.png",
        BOSS_ROOT / "Stage3-Campanella-Sephiria" / "02_hard" / "Walk-4F" / "s3_campanella_hard_Walk_4F_Sheet.png",
    ),
    # Stage 4: Marionette (Normal 96px + Awakened Hard 4-Arm Clockwork Doll 128px)
    (
        "stage4_marionette",
        BOSS_ROOT / "Stage4-Marionette-Sephiria" / "01_normal" / "Idle-4F" / "s4_marionette_normal_Idle_4F_Sheet.png",
        BOSS_ROOT / "Stage4-Marionette-Sephiria" / "01_normal" / "Walk-4F" / "s4_marionette_normal_Walk_4F_Sheet.png",
        BOSS_ROOT / "Stage4-Marionette-Sephiria" / "02_hard" / "Idle-4F" / "s4_marionette_hard_Idle_4F_Sheet.png",
        BOSS_ROOT / "Stage4-Marionette-Sephiria" / "02_hard" / "Walk-4F" / "s4_marionette_hard_Walk_4F_Sheet.png",
    ),
    # Stage 5: Justitia (Normal 96px + Awakened Hard Winged Judge 128px)
    (
        "stage5_justitia",
        BOSS_ROOT / "Stage5-Justitia-Sephiria" / "01_normal" / "Idle-4F" / "s5_justitia_normal_Idle_4F_Sheet.png",
        BOSS_ROOT / "Stage5-Justitia-Sephiria" / "01_normal" / "Walk-4F" / "s5_justitia_normal_Walk_4F_Sheet.png",
        BOSS_ROOT / "Stage5-Justitia-Sephiria" / "02_hard" / "Idle-4F" / "s5_justitia_hard_Idle_4F_Sheet.png",
        BOSS_ROOT / "Stage5-Justitia-Sephiria" / "02_hard" / "Walk-4F" / "s5_justitia_hard_Walk_4F_Sheet.png",
    ),
    # Stage 6A: Janus Alpha - Shield (Normal 96px + Awakened Hard Gate Titan 128px)
    (
        "stage6_alpha",
        BOSS_ROOT / "Stage6-JanusAlpha-Sephiria" / "01_normal" / "Idle-4F" / "s6_alpha_normal_Idle_4F_Sheet.png",
        BOSS_ROOT / "Stage6-JanusAlpha-Sephiria" / "01_normal" / "Walk-4F" / "s6_alpha_normal_Walk_4F_Sheet.png",
        BOSS_ROOT / "Stage6-JanusAlpha-Sephiria" / "02_hard" / "Idle-4F" / "s6_alpha_hard_Idle_4F_Sheet.png",
        BOSS_ROOT / "Stage6-JanusAlpha-Sephiria" / "02_hard" / "Walk-4F" / "s6_alpha_hard_Walk_4F_Sheet.png",
    ),
    # Stage 6B: Janus Omega - Lance (Normal 96px + Awakened Hard Crescent Halberd 128px)
    (
        "stage6_omega",
        BOSS_ROOT / "Stage6-JanusOmega-Sephiria" / "01_normal" / "Idle-4F" / "s6_omega_normal_Idle_4F_Sheet.png",
        BOSS_ROOT / "Stage6-JanusOmega-Sephiria" / "01_normal" / "Walk-4F" / "s6_omega_normal_Walk_4F_Sheet.png",
        BOSS_ROOT / "Stage6-JanusOmega-Sephiria" / "02_hard" / "Idle-4F" / "s6_omega_hard_Idle_4F_Sheet.png",
        BOSS_ROOT / "Stage6-JanusOmega-Sephiria" / "02_hard" / "Walk-4F" / "s6_omega_hard_Walk_4F_Sheet.png",
    ),
]


def load_weapons_module():
    mod_path = SEPH_CHAR_ROOT / "tools" / "build_sephiria_weapons.py"
    spec = importlib.util.spec_from_file_location("build_sephiria_weapons", str(mod_path))
    mod = importlib.util.module_from_spec(spec)
    assert spec and spec.loader
    spec.loader.exec_module(mod)
    return mod


def pack_characters() -> None:
    wmod = load_weapons_module()
    eq_size = wmod.EQ_SIZE  # 44
    spec_by_slug = {s["slug"]: s for s in wmod.WEAPONS_SPEC}

    out_dir = OUT_ROOT / "Characters"
    out_dir.mkdir(parents=True, exist_ok=True)

    for slug, asset_id in ROSTER_MAP:
        wspec = spec_by_slug[slug]
        main_im = wspec["main_fn"]()
        off_im = wspec["off_fn"]() if wspec.get("off_fn") else None
        off_back_im = wspec["off_back_fn"]() if wspec.get("off_back_fn") else None

        for mode, suffix in (("Idle-4F", "idle"), ("Walk-4F", "walk")):
            src_sheet = SEPH_CHAR_ROOT / slug / mode / f"{slug}_{'Idle' if suffix == 'idle' else 'Walk'}_4F_Sheet.png"
            with Image.open(src_sheet) as sheet_im:
                sheet = sheet_im.convert("RGBA")
                out_sheet = Image.new("RGBA", (eq_size * 4, eq_size * 4), (0, 0, 0, 0))
                for row_idx, dk in enumerate(DIRS):
                    for col_idx in range(4):
                        cell = sheet.crop((col_idx * 24, row_idx * 24, (col_idx + 1) * 24, (row_idx + 1) * 24))
                        dy = (-1 if col_idx in (1, 3) else 0) if suffix == "walk" else (-1 if col_idx == 2 else 0)
                        eq = wmod.composite_equipped(cell, wspec, main_im, off_im, dk, dy=dy, off_back_im=off_back_im)
                        out_sheet.alpha_composite(eq, (col_idx * eq_size, row_idx * eq_size))
                out_sheet.save(out_dir / f"{asset_id}_{suffix}.png", "PNG", optimize=True)

    # 13th playable roster member: Iris (이리스)
    # Build Iris in exact 44x44 Sephiria format: Guardian silver-hair & sapphire-ribbon body + starlight armillary orb
    iris_wspec = dict(spec_by_slug["11_nebula_mage"])
    iris_main = wmod.draw_11_armillary()
    for mode, suffix in (("Idle-4F", "idle"), ("Walk-4F", "walk")):
        src_sheet = SEPH_CHAR_ROOT / "01_guardian" / mode / f"01_guardian_{'Idle' if suffix == 'idle' else 'Walk'}_4F_Sheet.png"
        with Image.open(src_sheet) as sheet_im:
            sheet = sheet_im.convert("RGBA")
            out_sheet = Image.new("RGBA", (eq_size * 4, eq_size * 4), (0, 0, 0, 0))
            for row_idx, dk in enumerate(DIRS):
                for col_idx in range(4):
                    cell = sheet.crop((col_idx * 24, row_idx * 24, (col_idx + 1) * 24, (row_idx + 1) * 24))
                    dy = (-1 if col_idx in (1, 3) else 0) if suffix == "walk" else (-1 if col_idx == 2 else 0)
                    eq = wmod.composite_equipped(cell, iris_wspec, iris_main, None, dk, dy=dy, off_back_im=None)
                    out_sheet.alpha_composite(eq, (col_idx * eq_size, row_idx * eq_size))
            out_sheet.save(out_dir / f"iris_{suffix}.png", "PNG", optimize=True)

    print(f"Packed 13 Sephiria characters (26 Idle/Walk equipped 176x176 sheets) -> {out_dir}")


def pack_bosses() -> None:
    out_dir = OUT_ROOT / "Bosses"
    out_dir.mkdir(parents=True, exist_ok=True)
    for boss_id, idle_src, walk_src, hard_idle_src, hard_walk_src in BOSS_MAP:
        for src in (idle_src, walk_src, hard_idle_src, hard_walk_src):
            assert src.exists(), f"Missing {src}"
        shutil.copy2(idle_src, out_dir / f"{boss_id}_idle.png")
        shutil.copy2(walk_src, out_dir / f"{boss_id}_walk.png")
        shutil.copy2(hard_idle_src, out_dir / f"{boss_id}_hard_idle.png")
        shutil.copy2(hard_walk_src, out_dir / f"{boss_id}_hard_walk.png")
    print(f"Packed 7 Sephiria bosses x Normal 96px + Awakened Hard 128px (28 sheets) -> {out_dir}")


# ======================================================================
# 3/4 TOP-DOWN RECTANGULAR PIXEL-ART BOSS ROOMS (960 x 600, PPU = 16)
# Sephiria x FF14 Raid style: rectangular floor grid (32x22 tiles),
# tall 3/4 north architectural wall, side walls, south parapet, and
# rectangular 3/4 pillars / braziers / stage landmarks.
# ======================================================================

def put_px(arr: np.ndarray, x: int, y: int, col: tuple[int, int, int, int]) -> None:
    if 0 <= x < arr.shape[1] and 0 <= y < arr.shape[0]:
        arr[y, x] = col


def darken_px(arr: np.ndarray, x: int, y: int, amount: int) -> None:
    if 0 <= x < arr.shape[1] and 0 <= y < arr.shape[0]:
        cur = arr[y, x]
        arr[y, x] = (
            max(0, int(cur[0]) - amount),
            max(0, int(cur[1]) - amount),
            max(0, int(cur[2]) - amount),
            255,
        )


def fill_rect(arr: np.ndarray, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
    h, w = arr.shape[:2]
    xa, xb = max(0, x0), min(w, x1)
    ya, yb = max(0, y0), min(h, y1)
    if xa < xb and ya < yb:
        arr[ya:yb, xa:xb] = col


def darken_rect(arr: np.ndarray, x0: int, y0: int, x1: int, y1: int, amount: int) -> None:
    h, w = arr.shape[:2]
    xa, xb = max(0, x0), min(w, x1)
    ya, yb = max(0, y0), min(h, y1)
    if xa < xb and ya < yb:
        sub = arr[ya:yb, xa:xb, :3].astype(np.int32)
        arr[ya:yb, xa:xb, :3] = np.clip(sub - amount, 0, 255).astype(np.uint8)


def draw_rect_box(
    arr: np.ndarray,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    top_h: int,
    top_col: tuple[int, int, int, int],
    front_col: tuple[int, int, int, int],
    shade_col: tuple[int, int, int, int],
    outline: tuple[int, int, int, int],
    trim_col: tuple[int, int, int, int] | None = None,
    grout_col: tuple[int, int, int, int] | None = None,
    brick_h: int = 0,
    top_inlay: tuple[int, int, int, int] | None = None,
) -> None:
    """Draw a crisp 3/4 top-down rectangular stone block / wall / plinth."""
    if x1 <= x0 or y1 <= y0:
        return
    split = min(y1 - 1, y0 + max(2, top_h))
    # Top face
    fill_rect(arr, x0, y0, x1, split, top_col)
    if top_inlay is not None and (x1 - x0) >= 8 and (split - y0) >= 6:
        fill_rect(arr, x0 + 3, y0 + 2, x1 - 3, split - 2, top_inlay)
    # Front vertical face
    fill_rect(arr, x0, split, x1, y1, front_col)
    # Right-side shadow lip + bottom shadow lip for crisp 3/4 depth
    fill_rect(arr, max(x0 + 1, x1 - 3), split, x1 - 1, y1 - 1, shade_col)
    fill_rect(arr, x0 + 1, max(split, y1 - 3), x1 - 1, y1 - 1, shade_col)
    # Masonry brick courses on front face
    if brick_h > 0 and grout_col is not None:
        for row_idx, y in enumerate(range(split + brick_h, y1 - 1, brick_h)):
            fill_rect(arr, x0 + 1, y, x1 - 1, y + 1, grout_col)
            offset = (row_idx & 1) * 7
            for bx in range(x0 + 4 + offset, x1 - 2, 14):
                fill_rect(arr, bx, y - brick_h + 1, bx + 1, y, grout_col)
    # Gold trim band
    if trim_col is not None and (y1 - split) >= 6:
        ty = split + (y1 - split) // 2
        fill_rect(arr, x0 + 1, ty, x1 - 1, ty + 2, trim_col)
    # Crisp 1px outer outline & top/front crease
    fill_rect(arr, x0, y0, x1, y0 + 1, outline)
    fill_rect(arr, x0, y1 - 1, x1, y1, outline)
    fill_rect(arr, x0, y0, x0 + 1, y1, outline)
    fill_rect(arr, x1 - 1, y0, x1, y1, outline)
    fill_rect(arr, x0 + 1, split, x1 - 1, split + 1, shade_col)


def draw_rect_brazier(arr: np.ndarray, cx: int, cy: int, pal: dict, size: int = 4) -> None:
    """Draw a crisp pixel-art glowing crystal/flame lantern atop a rectangular 3/4 pillar."""
    out = pal["outline"]
    glow = pal["glow"]
    accent = pal["accent"]
    white = (255, 255, 255, 255)
    for dy in range(-size - 1, size + 2):
        hw = size - int(abs(dy) * 0.85)
        if hw < 0:
            continue
        for dx in range(-hw, hw + 1):
            if abs(dx) == hw or abs(dy) >= size + 1:
                col = out
            elif dx == 0 and dy in (-1, 0):
                col = white
            elif dy <= 0:
                col = glow
            else:
                col = accent
            put_px(arr, cx + dx, cy + dy, col)


def draw_rect_pillar(arr: np.ndarray, cx: int, base_y: int, pal: dict, tall: bool = True, flame: bool = True) -> None:
    """True 3/4 top-down rectangular stone column with plinth, shaft, capital, cast shadow, and brazier."""
    pw = 11 if tall else 9
    # Cast drop shadow downward-right
    darken_rect(arr, cx - pw + 2, base_y - 3, cx + pw + 4, base_y + 5, 22)
    # Base plinth
    draw_rect_box(
        arr, cx - pw, base_y - 9, cx + pw, base_y + 2, top_h=4,
        top_col=pal["rim_top"], front_col=pal["wall_left"], shade_col=pal["wall_right"],
        outline=pal["outline"], trim_col=pal["accent"],
    )
    # Shaft
    sw = 8 if tall else 7
    sh = 22 if tall else 14
    draw_rect_box(
        arr, cx - sw, base_y - 9 - sh, cx + sw, base_y - 7, top_h=3,
        top_col=pal["wall_top"], front_col=pal["wall_left"], shade_col=pal["wall_right"],
        outline=pal["outline"], trim_col=pal["accent"], grout_col=pal["grout"], brick_h=6,
    )
    # Capital
    cw = 10 if tall else 8
    cap_y1 = base_y - 8 - sh
    cap_y0 = cap_y1 - 9
    draw_rect_box(
        arr, cx - cw, cap_y0, cx + cw, cap_y1, top_h=5,
        top_col=pal["wall_top"], front_col=pal["wall_left"], shade_col=pal["wall_right"],
        outline=pal["outline"], trim_col=pal["accent"], top_inlay=pal["accent"],
    )
    if flame:
        draw_rect_brazier(arr, cx, cap_y0 - 4, pal, size=5 if tall else 4)


def draw_rect_courtyard_prop(arr: np.ndarray, cx: int, base_y: int, pal: dict, stage_idx: int) -> None:
    """Stage-themed 3/4 rectangular exterior courtyard planter / monument / altar."""
    darken_rect(arr, cx - 15, base_y - 6, cx + 19, base_y + 5, 20)
    draw_rect_box(
        arr, cx - 16, base_y - 14, cx + 16, base_y + 2, top_h=6,
        top_col=pal["rim_top"], front_col=pal["wall_left"], shade_col=pal["wall_right"],
        outline=pal["outline"], trim_col=pal["accent"], grout_col=pal["grout"], brick_h=6,
    )
    if stage_idx == 0:
        # Stone garden hedge planter + milestone
        draw_rect_box(
            arr, cx - 12, base_y - 21, cx + 12, base_y - 11, top_h=5,
            top_col=pal["outer_hi"], front_col=pal["outer_bg2"], shade_col=pal["outer_bg"],
            outline=pal["outline"], top_inlay=pal["flower_a"],
        )
        draw_rect_box(
            arr, cx - 5, base_y - 28, cx + 5, base_y - 18, top_h=4,
            top_col=pal["wall_top"], front_col=pal["wall_left"], shade_col=pal["wall_right"],
            outline=pal["outline"], trim_col=pal["accent"],
        )
    elif stage_idx == 1:
        # Botanical greenhouse rectangular hedge box + glowing bloom
        draw_rect_box(
            arr, cx - 13, base_y - 23, cx + 13, base_y - 11, top_h=6,
            top_col=pal["outer_hi"], front_col=pal["outer_bg2"], shade_col=pal["outer_bg"],
            outline=pal["outline"], trim_col=pal["accent"], top_inlay=pal["glow"],
        )
        draw_rect_brazier(arr, cx, base_y - 25, pal, size=4)
    elif stage_idx == 3:
        # Opera velvet plinth + chandelier flame
        draw_rect_box(
            arr, cx - 11, base_y - 22, cx + 11, base_y - 11, top_h=5,
            top_col=pal["tile_hi"], front_col=pal["tile_a"], shade_col=pal["tile_sh"],
            outline=pal["outline"], trim_col=pal["accent"], top_inlay=pal["accent"],
        )
        draw_rect_brazier(arr, cx, base_y - 26, pal, size=4)
    else:
        # Cathedral / Courthouse / Clocktower stepped rectangular crystal shrine
        draw_rect_box(
            arr, cx - 11, base_y - 22, cx + 11, base_y - 11, top_h=5,
            top_col=pal["wall_top"], front_col=pal["wall_left"], shade_col=pal["wall_right"],
            outline=pal["outline"], trim_col=pal["accent"], top_inlay=pal["glow"],
        )
        draw_rect_brazier(arr, cx, base_y - 27, pal, size=5)


def draw_north_centerpiece(arr: np.ndarray, cx: int, wall_y0: int, wall_y1: int, pal: dict, stage_idx: int) -> None:
    """Draw the signature FF14-style architectural centerpiece on the rectangular north wall."""
    out = pal["outline"]
    accent = pal["accent"]
    glow = pal["glow"]
    mid_y = (wall_y0 + wall_y1) // 2

    if stage_idx == 0:
        # Stage 1: Village Citadel Twin-Arch Stone Gate with iron portcullis
        draw_rect_box(
            arr, cx - 52, wall_y0 - 12, cx + 52, wall_y1, top_h=8,
            top_col=pal["wall_top"], front_col=pal["wall_left"], shade_col=pal["wall_right"],
            outline=out, trim_col=accent, grout_col=pal["grout"], brick_h=8,
        )
        # Gate opening + iron bars
        fill_rect(arr, cx - 26, wall_y0 + 10, cx + 26, wall_y1 - 1, out)
        fill_rect(arr, cx - 24, wall_y0 + 12, cx + 24, wall_y1 - 1, pal["cliff_r"])
        for bx in range(cx - 20, cx + 21, 6):
            fill_rect(arr, bx, wall_y0 + 12, bx + 2, wall_y1 - 1, pal["grout"])
        for by in range(wall_y0 + 18, wall_y1 - 2, 9):
            fill_rect(arr, cx - 24, by, cx + 24, by + 2, pal["grout"])
        # Golden gate crest above arch
        fill_rect(arr, cx - 10, wall_y0 - 2, cx + 10, wall_y0 + 8, accent)
        fill_rect(arr, cx - 4, wall_y0 + 1, cx + 4, wall_y0 + 5, glow)

    elif stage_idx == 1:
        # Stage 2: Glass Greenhouse Triple Stained-Glass Arches
        draw_rect_box(
            arr, cx - 74, wall_y0 - 10, cx + 74, wall_y1, top_h=7,
            top_col=pal["wall_top"], front_col=pal["wall_left"], shade_col=pal["wall_right"],
            outline=out, trim_col=accent,
        )
        for ox in (-44, 0, 44):
            w_half = 18 if ox == 0 else 15
            fill_rect(arr, cx + ox - w_half, wall_y0 + 6, cx + ox + w_half, wall_y1 - 2, out)
            fill_rect(arr, cx + ox - w_half + 2, wall_y0 + 8, cx + ox + w_half - 2, wall_y1 - 4, pal["tile_hi"])
            fill_rect(arr, cx + ox - w_half + 4, wall_y0 + 10, cx + ox + w_half - 4, wall_y1 - 8, glow)
            # Brass muntin crossbars
            fill_rect(arr, cx + ox - 1, wall_y0 + 8, cx + ox + 1, wall_y1 - 4, accent)
            fill_rect(arr, cx + ox - w_half + 2, mid_y, cx + ox + w_half - 2, mid_y + 2, accent)

    elif stage_idx == 2:
        # Stage 3: Campanella Gothic Pipe Organ & Bell Archway
        draw_rect_box(
            arr, cx - 64, wall_y0 - 14, cx + 64, wall_y1, top_h=8,
            top_col=pal["wall_top"], front_col=pal["wall_left"], shade_col=pal["wall_right"],
            outline=out, trim_col=accent,
        )
        fill_rect(arr, cx - 46, wall_y0 + 4, cx + 46, wall_y1 - 2, out)
        fill_rect(arr, cx - 44, wall_y0 + 6, cx + 44, wall_y1 - 3, pal["cliff_r"])
        # Golden vertical organ pipes rising tallest in center
        for idx, px in enumerate(range(cx - 38, cx + 39, 6)):
            dist = abs(px - cx)
            top_p = wall_y0 + 6 + int(dist * 0.25)
            fill_rect(arr, px, top_p, px + 4, wall_y1 - 4, accent if (idx & 1) == 0 else pal["wall_top"])
            fill_rect(arr, px + 3, top_p, px + 4, wall_y1 - 4, pal["wall_right"])
        # Glowing amethyst bell emblem
        draw_rect_brazier(arr, cx, wall_y0 + 2, pal, size=5)

    elif stage_idx == 3:
        # Stage 4: Opera Theater Crimson Velvet Proscenium Curtains
        draw_rect_box(
            arr, cx - 76, wall_y0 - 12, cx + 76, wall_y1, top_h=8,
            top_col=accent, front_col=pal["wall_left"], shade_col=pal["wall_right"],
            outline=out,
        )
        fill_rect(arr, cx - 64, wall_y0 + 5, cx + 64, wall_y1 - 2, out)
        # Deep crimson pleated velvet curtains
        for x in range(cx - 62, cx + 62):
            pleat = ((x - cx) // 5) & 1
            col = pal["tile_hi"] if pleat == 0 else pal["tile_a"]
            if abs(x - cx) < 16:
                col = pal["cliff_r"]
            fill_rect(arr, x, wall_y0 + 7, x + 1, wall_y1 - 3, col)
        # Golden valance trim across top
        fill_rect(arr, cx - 62, wall_y0 + 7, cx + 62, wall_y0 + 11, accent)
        for lx in (-48, -24, 0, 24, 48):
            fill_rect(arr, cx + lx - 2, wall_y1 - 5, cx + lx + 2, wall_y1 - 2, glow)

    elif stage_idx == 4:
        # Stage 5: Justitia Citadel Courthouse Solar Halo & Scales Tribunal
        draw_rect_box(
            arr, cx - 66, wall_y0 - 12, cx + 66, wall_y1, top_h=8,
            top_col=pal["wall_top"], front_col=pal["wall_left"], shade_col=pal["wall_right"],
            outline=out, trim_col=accent,
        )
        # Central golden scale balance relief
        fill_rect(arr, cx - 2, wall_y0 + 4, cx + 2, wall_y1 - 4, accent)
        fill_rect(arr, cx - 34, wall_y0 + 12, cx + 34, wall_y0 + 15, accent)
        # Left & right scale pans
        for sx in (cx - 32, cx + 32):
            fill_rect(arr, sx, wall_y0 + 15, sx + 1, wall_y0 + 28, accent)
            fill_rect(arr, sx - 10, wall_y0 + 28, sx + 11, wall_y0 + 32, accent)
            fill_rect(arr, sx - 7, wall_y0 + 26, sx + 8, wall_y0 + 28, glow)
        # Radiant sun core at apex
        draw_rect_brazier(arr, cx, wall_y0 + 4, pal, size=6)

    else:
        # Stage 6: Clocktower Grand Gate with Monumental Golden Clockface
        draw_rect_box(
            arr, cx - 72, wall_y0 - 14, cx + 72, wall_y1, top_h=8,
            top_col=pal["wall_top"], front_col=pal["wall_left"], shade_col=pal["wall_right"],
            outline=out, trim_col=accent,
        )
        # Clock dial circle centered on north wall
        ccy = wall_y0 + 20
        r_dial = 22
        for dy in range(-r_dial, r_dial + 1):
            for dx in range(-r_dial, r_dial + 1):
                d = math.hypot(dx, dy)
                if d <= r_dial:
                    if d >= r_dial - 2.2:
                        put_px(arr, cx + dx, ccy + dy, accent)
                    elif d >= r_dial - 3.5:
                        put_px(arr, cx + dx, ccy + dy, out)
                    else:
                        put_px(arr, cx + dx, ccy + dy, pal["cliff_r"])
        # Clock hands pointing to XII and III
        fill_rect(arr, cx - 1, ccy - 15, cx + 2, ccy + 1, glow)
        fill_rect(arr, cx, ccy - 1, cx + 13, ccy + 2, accent)
        fill_rect(arr, cx - 2, ccy - 2, cx + 3, ccy + 3, (255, 255, 255, 255))


def draw_pixel_arena(stage_idx: int, out_path: Path) -> None:
    """
    Hand-crafted Sephiria x FF14 3/4 top-down rectangular boss room (960 x 600, PPU = 16).
    Origin (0, 0) maps to pixel (cx=480, cy=310).
    Playable floor rectangle: x in [cx-224, cx+224] (28u), y in [cy-132, cy+132] (16.5u).
    14x12 rectangular stone tiles of 32x22px (ratio 0.6875 matching 3/4 top-down projection!).
    """
    W, H = 960, 600
    cx, cy = 480, 310
    HALF_W, HALF_H = 224, 132  # 28.0u x 16.5u floor (14 x 12 tiles of 32x22px)
    fx0, fx1 = cx - HALF_W, cx + HALF_W
    fy0, fy1 = cy - HALF_H, cy + HALF_H

    palettes = [
        # Stage 1: Village Sanctuary Stone Plaza (warm Sephiria sunlit slate + grass/flowers + gold star emblem)
        {
            "outer_bg": (44, 62, 52, 255),
            "outer_bg2": (52, 74, 58, 255),
            "outer_hi": (66, 94, 68, 255),
            "flower_a": (244, 240, 214, 255),
            "flower_b": (146, 208, 244, 255),
            "tile_a": (122, 132, 152, 255),
            "tile_b": (110, 120, 140, 255),
            "tile_hi": (148, 158, 178, 255),
            "tile_sh": (86, 94, 114, 255),
            "grout": (54, 60, 76, 255),
            "rim_top": (176, 184, 198, 255),
            "wall_top": (192, 198, 212, 255),
            "wall_left": (114, 122, 144, 255),
            "wall_right": (78, 84, 106, 255),
            "cliff_l": (76, 82, 102, 255),
            "cliff_r": (52, 56, 74, 255),
            "accent": (226, 190, 102, 255),
            "glow": (150, 224, 255, 255),
            "outline": (24, 22, 36, 255),
        },
        # Stage 2: Flora Gear Botanical Clockwork Ruins (mossy jade stone + brass gear rings + emerald garden)
        {
            "outer_bg": (30, 54, 46, 255),
            "outer_bg2": (38, 66, 54, 255),
            "outer_hi": (54, 92, 70, 255),
            "flower_a": (248, 196, 112, 255),
            "flower_b": (132, 232, 174, 255),
            "tile_a": (98, 124, 116, 255),
            "tile_b": (86, 110, 104, 255),
            "tile_hi": (126, 152, 140, 255),
            "tile_sh": (64, 86, 82, 255),
            "grout": (40, 56, 54, 255),
            "rim_top": (154, 174, 158, 255),
            "wall_top": (170, 188, 170, 255),
            "wall_left": (96, 118, 108, 255),
            "wall_right": (66, 84, 78, 255),
            "cliff_l": (58, 76, 70, 255),
            "cliff_r": (38, 52, 48, 255),
            "accent": (224, 172, 76, 255),
            "glow": (146, 248, 186, 255),
            "outline": (20, 24, 28, 255),
        },
        # Stage 3: Campanella Belltower Cathedral (midnight indigo marble + gilded star-bell inlay + amethyst crystal)
        {
            "outer_bg": (28, 26, 48, 255),
            "outer_bg2": (36, 34, 62, 255),
            "outer_hi": (54, 48, 86, 255),
            "flower_a": (212, 156, 250, 255),
            "flower_b": (248, 214, 128, 255),
            "tile_a": (96, 98, 136, 255),
            "tile_b": (84, 86, 122, 255),
            "tile_hi": (126, 128, 168, 255),
            "tile_sh": (64, 66, 98, 255),
            "grout": (40, 40, 66, 255),
            "rim_top": (158, 156, 192, 255),
            "wall_top": (178, 174, 208, 255),
            "wall_left": (98, 96, 134, 255),
            "wall_right": (68, 66, 98, 255),
            "cliff_l": (58, 56, 88, 255),
            "cliff_r": (38, 36, 62, 255),
            "accent": (236, 196, 96, 255),
            "glow": (214, 156, 255, 255),
            "outline": (18, 16, 30, 255),
        },
        # Stage 4: Abandoned Opera Theater (burgundy velvet stage + ebony-plum marble + golden chandelier glow)
        {
            "outer_bg": (38, 20, 32, 255),
            "outer_bg2": (48, 26, 42, 255),
            "outer_hi": (72, 38, 58, 255),
            "flower_a": (246, 198, 118, 255),
            "flower_b": (226, 118, 164, 255),
            "tile_a": (118, 72, 88, 255),
            "tile_b": (96, 58, 74, 255),
            "tile_hi": (148, 96, 112, 255),
            "tile_sh": (70, 40, 54, 255),
            "grout": (44, 24, 34, 255),
            "rim_top": (182, 146, 140, 255),
            "wall_top": (202, 168, 154, 255),
            "wall_left": (114, 78, 86, 255),
            "wall_right": (78, 50, 62, 255),
            "cliff_l": (66, 40, 52, 255),
            "cliff_r": (44, 26, 36, 255),
            "accent": (240, 196, 92, 255),
            "glow": (255, 164, 208, 255),
            "outline": (22, 12, 20, 255),
        },
        # Stage 5: Citadel Courthouse (ivory-sapphire marble + left/right scale gold divider + solar halo)
        {
            "outer_bg": (30, 38, 56, 255),
            "outer_bg2": (38, 48, 70, 255),
            "outer_hi": (56, 70, 98, 255),
            "flower_a": (252, 224, 138, 255),
            "flower_b": (158, 212, 255, 255),
            "tile_a": (156, 154, 164, 255),
            "tile_b": (136, 136, 150, 255),
            "tile_hi": (184, 182, 192, 255),
            "tile_sh": (98, 100, 118, 255),
            "grout": (58, 62, 82, 255),
            "rim_top": (204, 198, 186, 255),
            "wall_top": (220, 214, 202, 255),
            "wall_left": (132, 132, 148, 255),
            "wall_right": (90, 92, 114, 255),
            "cliff_l": (76, 80, 102, 255),
            "cliff_r": (52, 56, 76, 255),
            "accent": (244, 202, 90, 255),
            "glow": (255, 240, 164, 255),
            "outline": (22, 24, 38, 255),
        },
        # Stage 6: Clocktower Grand Gate (astral navy bronze marble + giant clockface inlay + cyan-gold resonance)
        {
            "outer_bg": (20, 28, 46, 255),
            "outer_bg2": (28, 38, 60, 255),
            "outer_hi": (44, 62, 92, 255),
            "flower_a": (136, 226, 255, 255),
            "flower_b": (246, 204, 110, 255),
            "tile_a": (86, 102, 134, 255),
            "tile_b": (72, 86, 116, 255),
            "tile_hi": (116, 134, 168, 255),
            "tile_sh": (52, 64, 92, 255),
            "grout": (32, 40, 62, 255),
            "rim_top": (162, 174, 198, 255),
            "wall_top": (184, 194, 214, 255),
            "wall_left": (96, 112, 144, 255),
            "wall_right": (64, 76, 104, 255),
            "cliff_l": (54, 66, 94, 255),
            "cliff_r": (36, 44, 68, 255),
            "accent": (242, 196, 88, 255),
            "glow": (122, 232, 255, 255),
            "outline": (14, 18, 30, 255),
        },
    ]
    pal = palettes[stage_idx]
    arr = np.zeros((H, W, 4), dtype=np.uint8)

    # 1. Outer Sephiria 3/4 rectangular courtyard ground pattern (32x22px tiles)
    yy, xx = np.mgrid[0:H, 0:W]
    chk_out = ((xx // 32) + (yy // 22)) & 1
    arr[chk_out == 0] = pal["outer_bg"]
    arr[chk_out == 1] = pal["outer_bg2"]

    # Deterministic pixel grass tufts & tiny flowers/stars outside the rectangular hall
    rng = np.random.default_rng(2000 + stage_idx * 77)
    for _ in range(720):
        px = int(rng.integers(8, W - 8))
        py = int(rng.integers(8, H - 8))
        if (fx0 - 26) <= px <= (fx1 + 26) and (fy0 - 66) <= py <= (fy1 + 42):
            continue
        put_px(arr, px, py, pal["outer_hi"])
        put_px(arr, px + 1, py, pal["outer_hi"])
        if rng.random() < 0.24:
            fc = pal["flower_a"] if rng.random() < 0.6 else pal["flower_b"]
            put_px(arr, px, py - 1, fc)
            put_px(arr, px - 1, py, fc)
            put_px(arr, px + 1, py, fc)
            put_px(arr, px, py + 1, fc)
            put_px(arr, px, py, pal["accent"])

    # 1b. Exterior 3/4 rectangular stepping stones (North/South/West/East approaches) & courtyard shrines
    # North & side exterior shrines (behind or beside the hall)
    for sx, sy in (
        (fx0 - 84, fy0 - 18), (fx1 + 84, fy0 - 18),
        (fx0 - 84, cy), (fx1 + 84, cy),
        (fx0 - 84, fy1 + 14), (fx1 + 84, fy1 + 14),
        (cx - 140, fy0 - 86), (cx + 140, fy0 - 86),
    ):
        draw_rect_courtyard_prop(arr, sx, sy, pal, stage_idx)

    # South approach rectangular flagstones leading into the boss room
    for step_i in range(4):
        sy = fy1 + 44 + step_i * 26
        draw_rect_box(
            arr, cx - 34, sy, cx + 34, sy + 18, top_h=12,
            top_col=pal["tile_a"] if (step_i & 1) == 0 else pal["tile_b"],
            front_col=pal["wall_left"], shade_col=pal["wall_right"],
            outline=pal["outline"], top_inlay=pal["accent"] if step_i == 0 else None,
        )

    # 2. Main 3/4 Rectangular Boss Room Floor (14 x 12 tiles of 32x22 px!)
    tile_w, tile_h = 32, 22
    for y in range(fy0, fy1):
        dy = y - cy
        row = (y - fy0) // tile_h
        fy = (y - fy0) % tile_h
        for x in range(fx0, fx1):
            dx = x - cx
            col_i = (x - fx0) // tile_w
            fx = (x - fx0) % tile_w

            if fx == 0 or fy == 0:
                col = pal["grout"]
            elif fx <= 2 or fy <= 2:
                col = pal["tile_hi"]
            elif fx >= tile_w - 2 or fy >= tile_h - 2:
                col = pal["tile_sh"]
            else:
                col = pal["tile_a"] if ((row + col_i) & 1) == 0 else pal["tile_b"]
                hval = ((x * 73856093) ^ (y * 19349663) ^ (stage_idx * 83492791)) & 31
                if hval == 0:
                    col = pal["tile_sh"]
                elif hval == 1:
                    col = pal["tile_hi"]

            # Outer rectangular ceremonial gold border inset (1 tile inside walls — FF14 arena guide!)
            in_x = min(x - fx0, fx1 - 1 - x)
            in_y = min(y - fy0, fy1 - 1 - y)
            if (16 <= in_x <= 18 and in_y >= 12) or (12 <= in_y <= 14 and in_x >= 16):
                col = pal["accent"]

            # Central 3/4 circular sanctuary medallion (yScale = 0.68!)
            iso_r = math.hypot(dx, dy / 0.68)
            if abs(iso_r - 66.0) < 1.6 or abs(iso_r - 60.0) < 1.1:
                col = pal["accent"]
            elif abs(iso_r - 28.0) < 1.3:
                col = pal["accent"]
            elif iso_r < 28.0:
                ax = abs(dx)
                ay = abs(dy / 0.68)
                if (ax < 3.0 and ay < 24.0) or (ay < 3.0 and ax < 24.0) or (ax + ay < 12.0):
                    col = pal["accent"] if (ax + ay) > 4.5 else pal["glow"]

            # Stage 5 Justitia: Crisp vertical Golden Scale Divider down the center of the rectangular courtroom!
            if stage_idx == 4 and abs(dx) <= 2:
                col = pal["accent"] if abs(dx) <= 1 else pal["grout"]

            put_px(arr, x, y, col)

    # 2b. FF14-style 4-waymark floor pads inside the rectangular room (matches Tower Soak / Safe Zone landmarks!)
    for wx, wy in ((cx - 128, cy), (cx + 128, cy), (cx, cy - 66), (cx, cy + 66)):
        fill_rect(arr, wx - 16, wy - 11, wx + 16, wy + 11, pal["grout"])
        fill_rect(arr, wx - 14, wy - 9, wx + 14, wy + 9, pal["tile_b"])
        fill_rect(arr, wx - 10, wy - 6, wx + 10, wy + 6, pal["accent"])
        fill_rect(arr, wx - 8, wy - 4, wx + 8, wy + 4, pal["tile_a"])

    # Soft cast shadow along the north floor edge & left wall edge from the 3/4 walls
    darken_rect(arr, fx0, fy0, fx1, fy0 + 10, 22)
    darken_rect(arr, fx0, fy0, fx0 + 8, fy1, 14)

    # 3. Monumental 3/4 North Wall (tall architectural backdrop rising above fy0!)
    wall_y0, wall_y1 = fy0 - 52, fy0 + 1
    draw_rect_box(
        arr, fx0 - 20, wall_y0, fx1 + 20, wall_y1, top_h=12,
        top_col=pal["rim_top"], front_col=pal["wall_left"], shade_col=pal["wall_right"],
        outline=pal["outline"], trim_col=pal["accent"], grout_col=pal["grout"], brick_h=8,
    )
    # Stage-specific north wall centerpiece (Gate / Greenhouse Arches / Pipe Organ / Opera Curtain / Scales / Clockface!)
    draw_north_centerpiece(arr, cx, wall_y0 + 2, wall_y1, pal, stage_idx)

    # 4. Left & Right 3/4 Side Stone Walls
    draw_rect_box(
        arr, fx0 - 20, fy0 - 1, fx0 + 1, fy1 + 12, top_h=fy1 - fy0 + 4,
        top_col=pal["rim_top"], front_col=pal["wall_left"], shade_col=pal["wall_right"],
        outline=pal["outline"], top_inlay=pal["wall_left"],
    )
    draw_rect_box(
        arr, fx1 - 1, fy0 - 1, fx1 + 20, fy1 + 12, top_h=fy1 - fy0 + 4,
        top_col=pal["rim_top"], front_col=pal["wall_left"], shade_col=pal["wall_right"],
        outline=pal["outline"], top_inlay=pal["wall_left"],
    )

    # 5. South 3/4 Stone Parapet + Thick Front Cliff Skirt (strong 3/4 slab depth!)
    darken_rect(arr, fx0 - 20, fy1 + 32, fx1 + 20, fy1 + 40, 22)
    draw_rect_box(
        arr, fx0 - 20, fy1 - 1, fx1 + 20, fy1 + 33, top_h=10,
        top_col=pal["rim_top"], front_col=pal["cliff_l"], shade_col=pal["cliff_r"],
        outline=pal["outline"], trim_col=pal["accent"], grout_col=pal["grout"], brick_h=7,
    )
    # South entrance archway cutout mark in center parapet
    fill_rect(arr, cx - 32, fy1, cx + 32, fy1 + 9, pal["tile_a"])
    fill_rect(arr, cx - 32, fy1 + 8, cx + 32, fy1 + 10, pal["accent"])

    # 6. Symmetrical 3/4 Rectangular Pillars with Glowing Braziers along North, Side, & South corners
    # Drawn in strict top-to-bottom painter's order!
    pillars = [
        (fx0 - 10, fy0 + 2, True, True),
        (cx - 116, fy0 + 2, True, True),
        (cx + 116, fy0 + 2, True, True),
        (fx1 + 10, fy0 + 2, True, True),
        (fx0 - 10, cy, False, True),
        (fx1 + 10, cy, False, True),
        (fx0 - 10, fy1 + 8, False, True),
        (cx - 116, fy1 + 8, False, False),
        (cx + 116, fy1 + 8, False, False),
        (fx1 + 10, fy1 + 8, False, True),
    ]
    for px, py, tall, flame in pillars:
        draw_rect_pillar(arr, px, py, pal, tall=tall, flame=flame)

    # South exterior shrines (foreground)
    for sx, sy in ((cx - 140, fy1 + 86), (cx + 140, fy1 + 86)):
        draw_rect_courtyard_prop(arr, sx, sy, pal, stage_idx)

    out_path.parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(arr, "RGBA").save(out_path, "PNG", optimize=True)


def build_arenas() -> None:
    out_dir = OUT_ROOT / "Arenas"
    out_dir.mkdir(parents=True, exist_ok=True)
    for idx in range(6):
        out_path = out_dir / f"iso_stage{idx + 1}.png"
        draw_pixel_arena(idx, out_path)
        print(f"Built 3/4 rectangular pixel boss room {out_path.name} (960x600, PPU=16)")


def main() -> None:
    OUT_ROOT.mkdir(parents=True, exist_ok=True)
    pack_characters()
    pack_bosses()
    build_arenas()
    manifest = {
        "ppu": 16,
        "groundYScale": 0.68,
        "arenaShape": "rectangle",
        "arenaHalfWidth": 13.0,
        "arenaHalfHeight": 7.4,
        "characterCellPx": [44, 44],
        "characterPivotNormalized": [0.5, 9.0 / 44.0],
        "bossCellPx": [96, 96],
        "bossPivotNormalized": [0.5, 10.0 / 96.0],
        "bossHardCellPx": [128, 128],
        "bossHardPivotNormalized": [0.5, 10.0 / 128.0],
        "arenaSizePx": [960, 600],
        "arenaPivotNormalized": [0.5, 290.0 / 600.0],
        "directions": DIRS,
        "characters": [aid for _, aid in ROSTER_MAP] + ["iris"],
        "bosses": [row[0] for row in BOSS_MAP],
        "arenas": [f"iso_stage{i + 1}" for i in range(6)],
    }
    (OUT_ROOT / "sephiria-iso-manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print("DONE: All Sephiria isometric pixel assets ready.")


if __name__ == "__main__":
    main()
