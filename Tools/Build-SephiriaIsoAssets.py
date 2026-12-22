#!/usr/bin/env python3
"""
Pack Sephiria pixel-art characters (13), bosses (3 stages), and handcrafted 2:1 isometric
pixel-art diamond arenas (3 stages) into Assets/Astella2D/Resources/Astella2D/Sephiria/.

Pixel density contract (1:1 unified Sephiria pixel grid at PPU = 16):
- Characters : 44x44 equipped cell (body 24x24 inside), 4 cols (frames) x 4 rows (FR, FL, BL, BR) = 176x176
               foot pivot = (22, 35) from top-left -> Unity pivot (0.5, 9/44)
- Bosses     : 96x96 native cell, 4 cols (frames) x 4 rows (FR, FL, BL, BR) = 384x384
               foot pivot = (48, 86) from top-left -> Unity pivot (0.5, 10/96)
- Arenas     : 960x600 isometric diamond pixel-art tile arena at PPU = 16 (60 x 37.5 world units)
               origin (0, 0) at pixel (480, 286) -> Unity pivot (0.5, 314/600)
               floor diamond half-axes = (16.0u, 8.0u) = (256px, 128px) exact 2:1 ratio (16x16 tiles)
               playable clamp half-axes = (14.8u, 7.4u) inside stone parapet rim
               all props (pillars, plinths, merlons, planters, obelisks, shrines) are true 2:1 diamond prisms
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
# 2:1 ISOMETRIC PIXEL-ART DIAMOND ARENAS (960 x 600, PPU = 16)
# All terrain features and structures are true 2:1 diamond prisms!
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


def draw_iso_diamond_flat(
    arr: np.ndarray,
    cx: int,
    cy: int,
    rx: int,
    fill: tuple[int, int, int, int],
    outline: tuple[int, int, int, int] | None = None,
    hi: tuple[int, int, int, int] | None = None,
    inner_accent: tuple[int, int, int, int] | None = None,
) -> None:
    """Draw a flat 2:1 isometric diamond tile/pad centered at (cx, cy)."""
    ry = rx / 2.0
    for dy in range(-int(math.ceil(ry)) - 1, int(math.ceil(ry)) + 2):
        for dx in range(-rx - 1, rx + 2):
            d = abs(dx) / rx + abs(dy) / ry
            if d > 1.0:
                continue
            if outline is not None and d > 1.0 - 1.35 / rx:
                put_px(arr, cx + dx, cy + dy, outline)
            elif hi is not None and dy < 0 and d > 1.0 - 2.6 / rx:
                put_px(arr, cx + dx, cy + dy, hi)
            elif inner_accent is not None and 0.48 <= d <= 0.64:
                put_px(arr, cx + dx, cy + dy, inner_accent)
            else:
                put_px(arr, cx + dx, cy + dy, fill)


def draw_iso_shadow(arr: np.ndarray, cx: int, base_y: int, rx: int, offset_x: int = 3, offset_y: int = 2, strength: int = 22) -> None:
    """Draw a 2:1 isometric cast shadow diamond on the ground."""
    ry = rx / 2.0
    sx, sy = cx + offset_x, base_y + offset_y
    for dy in range(-int(math.ceil(ry)), int(math.ceil(ry)) + 1):
        for dx in range(-rx, rx + 1):
            if abs(dx) / rx + abs(dy) / ry <= 1.0:
                darken_px(arr, sx + dx, sy + dy, strength)


def draw_iso_prism(
    arr: np.ndarray,
    cx: int,
    base_y: int,
    rx: int,
    height: int,
    top_col: tuple[int, int, int, int],
    left_col: tuple[int, int, int, int],
    right_col: tuple[int, int, int, int],
    outline: tuple[int, int, int, int],
    trim_col: tuple[int, int, int, int] | None = None,
    trim_rows: tuple[int, ...] = (),
    top_inlay: tuple[int, int, int, int] | None = None,
    brick_step: int = 0,
    grout_col: tuple[int, int, int, int] | None = None,
) -> None:
    """
    Draw a true 2:1 isometric diamond prism!
    - Base diamond centered at (cx, base_y), half-axes (rx, ry = rx/2).
    - Extruded vertically upward by `height` pixels.
    - Top face is a 2:1 diamond centered at (cx, base_y - height).
    - SW (left-front) and SE (right-front) faces follow exact 2:1 bottom/top slopes.
    """
    ry = rx / 2.0
    top_cy = base_y - height

    # 1. Left-front (SW) and right-front (SE) extruded vertical walls
    for dx in range(-rx, rx + 1):
        y_bot_f = base_y + ry * (1.0 - abs(dx) / rx)
        y_bot = int(round(y_bot_f))
        y_top = y_bot - height
        is_left = dx < 0
        is_center = dx == 0
        is_edge = abs(dx) == rx
        for y in range(y_top, y_bot + 1):
            row_from_top = y - y_top
            if is_edge or y == y_bot:
                col = outline
            elif is_center:
                # Subtle dark vertical corner ridge separating lit left face and shaded right face
                col = outline if height >= 10 else right_col
            elif trim_col is not None and row_from_top in trim_rows:
                col = trim_col
            elif brick_step > 0 and grout_col is not None and (
                (row_from_top % brick_step == 0 and row_from_top > 0)
                or (((dx + (row_from_top // brick_step) * 4) % 8) == 0 and row_from_top > 1)
            ):
                col = grout_col
            else:
                col = left_col if is_left else right_col
            put_px(arr, cx + dx, y, col)

    # 2. Top 2:1 diamond face
    for dy in range(-int(math.ceil(ry)) - 1, int(math.ceil(ry)) + 2):
        for dx in range(-rx - 1, rx + 2):
            d = abs(dx) / rx + abs(dy) / ry
            if d > 1.0:
                continue
            if d > 1.0 - 1.45 / max(rx, 4):
                # Crisp dark outline on upper edges, slightly lighter bevel on front edges
                put_px(arr, cx + dx, top_cy + dy, outline)
            elif top_inlay is not None and d <= 0.52:
                put_px(arr, cx + dx, top_cy + dy, top_inlay)
            else:
                put_px(arr, cx + dx, top_cy + dy, top_col)


def draw_iso_crystal(arr: np.ndarray, cx: int, base_y: int, pal: dict, size: int = 5) -> None:
    """Draw a diamond-faceted glowing isometric crystal floating above a plinth."""
    out = pal["outline"]
    glow = pal["glow"]
    accent = pal["accent"]
    white = (255, 255, 255, 255)
    # Isometric octahedron diamond silhouette
    for dy in range(-size - 2, size + 2):
        half_w = size - int(abs(dy) * 0.85)
        if half_w < 0:
            continue
        for dx in range(-half_w, half_w + 1):
            if abs(dx) == half_w or abs(dy) >= size + 1:
                col = out
            elif dx == 0 and dy in (-1, 0):
                col = white
            elif dx <= 0 and dy <= 0:
                col = glow
            elif dx > 0 and dy <= 0:
                col = accent
            elif dx <= 0:
                col = accent
            else:
                col = pal["wall_right"]
            put_px(arr, cx + dx, base_y + dy, col)


def draw_iso_obelisk_pillar(arr: np.ndarray, cx: int, base_y: int, pal: dict, tall: bool = True, flame: bool = True) -> None:
    """True 2:1 isometric stepped diamond plinth + diamond shaft + diamond capital + faceted crystal."""
    draw_iso_shadow(arr, cx, base_y, 13 if tall else 10, offset_x=4, offset_y=2, strength=20)
    # 1. Stepped diamond base plinth
    draw_iso_prism(
        arr, cx, base_y, rx=12 if tall else 10, height=5,
        top_col=pal["rim_top"], left_col=pal["wall_left"], right_col=pal["wall_right"],
        outline=pal["outline"], trim_col=pal["accent"], trim_rows=(2,),
    )
    # 2. Diamond shaft
    shaft_h = 16 if tall else 10
    shaft_rx = 8 if tall else 7
    shaft_base_y = base_y - 5
    draw_iso_prism(
        arr, cx, shaft_base_y, rx=shaft_rx, height=shaft_h,
        top_col=pal["wall_top"], left_col=pal["wall_left"], right_col=pal["wall_right"],
        outline=pal["outline"], trim_col=pal["accent"],
        trim_rows=(4, 11) if tall else (4,),
        brick_step=5, grout_col=pal["grout"],
    )
    # 3. Diamond capital crown
    cap_base_y = shaft_base_y - shaft_h
    draw_iso_prism(
        arr, cx, cap_base_y, rx=10 if tall else 8, height=4,
        top_col=pal["wall_top"], left_col=pal["wall_left"], right_col=pal["wall_right"],
        outline=pal["outline"], trim_col=pal["accent"], trim_rows=(2,),
        top_inlay=pal["accent"],
    )
    # 4. Faceted crystal brazier floating above the diamond capital
    if flame:
        draw_iso_crystal(arr, cx, cap_base_y - 10, pal, size=5 if tall else 4)


def draw_iso_merlon(arr: np.ndarray, cx: int, base_y: int, pal: dict) -> None:
    """Small 2:1 diamond stone parapet merlon / boundary post."""
    draw_iso_prism(
        arr, cx, base_y, rx=7, height=5,
        top_col=pal["wall_top"], left_col=pal["wall_left"], right_col=pal["wall_right"],
        outline=pal["outline"], trim_col=pal["accent"], trim_rows=(2,),
    )


def draw_iso_planter_or_shrine(arr: np.ndarray, cx: int, base_y: int, pal: dict, stage_idx: int) -> None:
    """True 2:1 diamond courtyard terrain structure around the outer perimeter (stage-themed)."""
    draw_iso_shadow(arr, cx, base_y, 20, offset_x=5, offset_y=3, strength=20)
    # Wide stepped diamond stone foundation
    draw_iso_prism(
        arr, cx, base_y, rx=18, height=6,
        top_col=pal["rim_top"], left_col=pal["wall_left"], right_col=pal["wall_right"],
        outline=pal["outline"], trim_col=pal["accent"], trim_rows=(3,),
        brick_step=6, grout_col=pal["grout"],
    )
    if stage_idx == 0:
        # Stage 1: Diamond stepped stone shrine with hedge bush & glowing stone centerpiece
        draw_iso_prism(
            arr, cx, base_y - 6, rx=13, height=5,
            top_col=pal["outer_hi"], left_col=pal["outer_bg2"], right_col=pal["outer_bg"],
            outline=pal["outline"], top_inlay=pal["flower_a"],
        )
        draw_iso_prism(
            arr, cx, base_y - 11, rx=6, height=7,
            top_col=pal["wall_top"], left_col=pal["wall_left"], right_col=pal["wall_right"],
            outline=pal["outline"], trim_col=pal["accent"], trim_rows=(3,),
        )
    elif stage_idx == 1:
        # Stage 2: Botanical clockwork diamond planter with brass rim & emerald foliage pyramid
        draw_iso_prism(
            arr, cx, base_y - 6, rx=14, height=6,
            top_col=pal["outer_hi"], left_col=pal["outer_bg2"], right_col=pal["outer_bg"],
            outline=pal["outline"], trim_col=pal["accent"], trim_rows=(2,),
            top_inlay=pal["glow"],
        )
        draw_iso_prism(
            arr, cx, base_y - 12, rx=9, height=5,
            top_col=pal["glow"], left_col=pal["outer_hi"], right_col=pal["outer_bg2"],
            outline=pal["outline"],
        )
    elif stage_idx == 3:
        # Stage 4: Opera Theater crimson velvet diamond dais with gilded candelabra finial
        draw_iso_prism(
            arr, cx, base_y - 6, rx=13, height=6,
            top_col=pal["tile_hi"], left_col=pal["tile_a"], right_col=pal["tile_sh"],
            outline=pal["outline"], trim_col=pal["accent"], trim_rows=(2, 4),
            top_inlay=pal["accent"],
        )
        draw_iso_crystal(arr, cx, base_y - 17, pal, size=5)
    elif stage_idx == 4:
        # Stage 5: Citadel Courthouse ivory-gold diamond law pedestal with radiant sun prism
        draw_iso_prism(
            arr, cx, base_y - 6, rx=12, height=7,
            top_col=pal["wall_top"], left_col=pal["wall_left"], right_col=pal["wall_right"],
            outline=pal["outline"], trim_col=pal["accent"], trim_rows=(2, 5),
            top_inlay=pal["glow"],
        )
        draw_iso_crystal(arr, cx, base_y - 19, pal, size=5)
    elif stage_idx == 5:
        # Stage 6: Clocktower Gate brass-cobalt diamond clockwork pylon
        draw_iso_prism(
            arr, cx, base_y - 6, rx=13, height=6,
            top_col=pal["accent"], left_col=pal["wall_left"], right_col=pal["wall_right"],
            outline=pal["outline"], trim_col=pal["glow"], trim_rows=(3,),
            top_inlay=pal["glow"],
        )
        draw_iso_crystal(arr, cx, base_y - 18, pal, size=6)
    else:
        # Stage 3: Cathedral stepped diamond crystal altar
        draw_iso_prism(
            arr, cx, base_y - 6, rx=12, height=6,
            top_col=pal["wall_top"], left_col=pal["wall_left"], right_col=pal["wall_right"],
            outline=pal["outline"], trim_col=pal["accent"], trim_rows=(3,),
            top_inlay=pal["accent"],
        )
        draw_iso_crystal(arr, cx, base_y - 18, pal, size=6)


def draw_iso_stepping_causeway(arr: np.ndarray, start_x: int, start_y: int, step_x: int, step_y: int, count: int, pal: dict) -> None:
    """Draw a row of 2:1 diamond stepping-stone slabs leading off the arena into the outer courtyard."""
    for i in range(count):
        sx = start_x + step_x * i
        sy = start_y + step_y * i
        draw_iso_prism(
            arr, sx, sy, rx=14, height=3,
            top_col=pal["tile_a"] if (i & 1) == 0 else pal["tile_b"],
            left_col=pal["wall_left"], right_col=pal["wall_right"],
            outline=pal["outline"],
            top_inlay=pal["accent"] if i == 0 else None,
        )


def draw_pixel_arena(stage_idx: int, out_path: Path) -> None:
    """
    Hand-crafted spacious pixel-art 2:1 isometric diamond arena (960 x 600, PPU = 16).
    Origin (0, 0) maps to pixel (cx=480, cy=286).
    Playable floor diamond: |dx|/256 + |dy|/128 <= 1.0 (exact 2:1 ratio, 16x16 tiles of 32x16px).
    All architectural structures (parapet merlons, obelisk pillars, outer diamond planters/shrines,
    diamond stepping causeways, diamond floor inlays) follow true 2:1 isometric diamond geometry.
    """
    W, H = 960, 600
    cx, cy = 480, 286
    RX, RY = 256.0, 128.0  # 16.0u x 8.0u floor diamond (playable clamp 14.8u x 7.4u sits cleanly inside rim)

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

    # 1. Outer Sephiria pixel-art meadow / sanctuary terrace pattern
    yy, xx = np.mgrid[0:H, 0:W]
    # Subtle isometric grass/stone outer ground tiles
    u_out = (xx - cx) / 32.0 + (yy - cy) / 16.0
    v_out = (yy - cy) / 16.0 - (xx - cx) / 32.0
    chk_out = (np.floor(u_out).astype(int) + np.floor(v_out).astype(int)) & 1
    arr[chk_out == 0] = pal["outer_bg"]
    arr[chk_out == 1] = pal["outer_bg2"]

    # Deterministic pixel grass tufts & tiny flowers outside the arena
    rng = np.random.default_rng(1000 + stage_idx * 77)
    for _ in range(720):
        px = int(rng.integers(8, W - 8))
        py = int(rng.integers(8, H - 8))
        d_floor = abs(px - cx) / (RX + 24) + abs(py - cy) / (RY + 16)
        if d_floor < 1.06:
            continue
        put_px(arr, px, py, pal["outer_hi"])
        put_px(arr, px + 1, py, pal["outer_hi"])
        if rng.random() < 0.22:
            fc = pal["flower_a"] if rng.random() < 0.6 else pal["flower_b"]
            put_px(arr, px, py - 1, fc)
            put_px(arr, px - 1, py, fc)
            put_px(arr, px + 1, py, fc)
            put_px(arr, px, py + 1, fc)
            put_px(arr, px, py, pal["accent"])

    # 1b. Outer courtyard 2:1 diamond stepping-stone causeways (NW, NE, SW, SE) & back-half shrines
    # Drawn in strict back-to-front painter's order (top Y -> bottom Y)!
    outer_rx, outer_ry = RX + 14.0, RY + 7.0
    # Back diamond shrines (north-west & north-east outer gardens)
    back_shrines = [
        (cx - 196, cy - 128),
        (cx + 196, cy - 128),
        (cx - 332, cy - 58),
        (cx + 332, cy - 58),
        (cx, cy - 196),
    ]
    back_shrines.sort(key=lambda pt: pt[1])
    for sx, sy in back_shrines:
        draw_iso_planter_or_shrine(arr, sx, sy, pal, stage_idx)

    # Stepping-stone diamond causeways extending along NW & NE sides (behind the main slab)
    draw_iso_stepping_causeway(arr, cx - 150, cy - 82, -32, -16, 4, pal)
    draw_iso_stepping_causeway(arr, cx + 150, cy - 82, 32, -16, 4, pal)

    # 2. Isometric cliff skirt below the bottom two edges of the diamond (strong 3D isometric slab depth)
    skirt_h = 26
    for y in range(cy, min(H, int(cy + outer_ry + skirt_h + 8))):
        for x in range(max(0, int(cx - outer_rx - 2)), min(W, int(cx + outer_rx + 3))):
            dx = x - cx
            if abs(dx) > outer_rx:
                continue
            edge_y = cy + outer_ry * (1.0 - abs(dx) / outer_rx)
            dy_below = y - edge_y
            if 0 <= dy_below <= skirt_h:
                if dy_below >= skirt_h - 1 or abs(dx) >= outer_rx - 1.2 or abs(dx) == 0:
                    put_px(arr, x, y, pal["outline"])
                elif dy_below <= 2:
                    put_px(arr, x, y, pal["wall_left"] if dx < 0 else pal["wall_right"])
                else:
                    # Brick seam pattern following the exact 2:1 isometric slope!
                    brick_row = int(dy_below) // 6
                    brick_x = (int(x) + brick_row * 8) % 16
                    if int(dy_below) % 6 == 0 or brick_x == 0:
                        put_px(arr, x, y, pal["grout"])
                    else:
                        put_px(arr, x, y, pal["cliff_l"] if dx < 0 else pal["cliff_r"])
            elif skirt_h < dy_below <= skirt_h + 7:
                darken_px(arr, x, y, 20)

    # 3. Outer stone parapet border diamond
    for y in range(max(0, int(cy - outer_ry - 2)), min(H, int(cy + outer_ry + 3))):
        for x in range(max(0, int(cx - outer_rx - 2)), min(W, int(cx + outer_rx + 3))):
            d_outer = abs(x - cx) / outer_rx + abs(y - cy) / outer_ry
            d_inner = abs(x - cx) / RX + abs(y - cy) / RY
            if d_outer <= 1.0 and d_inner > 1.0:
                if d_outer > 0.99 or d_inner < 1.008:
                    put_px(arr, x, y, pal["outline"])
                else:
                    u_b = ((x - cx) / 16.0 + (y - cy) / 8.0) % 2.0
                    if 0.42 <= (d_inner - 1.0) / (outer_rx / RX - 1.0) <= 0.62 and u_b < 1.1:
                        put_px(arr, x, y, pal["accent"])
                    else:
                        put_px(arr, x, y, pal["rim_top"] if y < cy else pal["wall_left"])

    # 4. Main 2:1 isometric tile floor (16x16 tiles of 32x16 px!)
    tile_w, tile_h = 32.0, 16.0
    for y in range(max(0, int(cy - RY)), min(H, int(cy + RY + 1))):
        for x in range(max(0, int(cx - RX)), min(W, int(cx + RX + 1))):
            d = abs(x - cx) / RX + abs(y - cy) / RY
            if d > 1.0:
                continue
            dx = x - cx
            dy = y - cy
            u = dx / tile_w + dy / tile_h
            v = dy / tile_h - dx / tile_w
            iu = math.floor(u)
            iv = math.floor(v)
            fu = u - iu
            fv = v - iv

            if fu < 0.055 or fv < 0.055:
                col = pal["grout"]
            elif fu < 0.12 or fv < 0.12:
                col = pal["tile_hi"]
            elif fu > 0.90 or fv > 0.90:
                col = pal["tile_sh"]
            else:
                col = pal["tile_a"] if ((iu + iv) & 1) == 0 else pal["tile_b"]
                hval = ((x * 73856093) ^ (y * 19349663) ^ (stage_idx * 83492791)) & 31
                if hval == 0:
                    col = pal["tile_sh"]
                elif hval == 1:
                    col = pal["tile_hi"]

            # Central sanctuary diamond & isometric medallion!
            iso_r = math.hypot(dx, dy * 2.0)
            if abs(iso_r - 58.0) < 1.6 or abs(iso_r - 53.0) < 1.1:
                col = pal["accent"]
            elif abs(iso_r - 26.0) < 1.3:
                col = pal["accent"]
            elif iso_r < 26.0:
                ax = abs(dx)
                ay = abs(dy * 2.0)
                if (ax < 3.0 and ay < 22.0) or (ay < 3.0 and ax < 22.0) or (ax + ay < 11.5):
                    col = pal["accent"] if (ax + ay) > 4.5 else pal["glow"]

            # Stage 5 Justitia: clear vertical gold Scale Divider down the center of the courthouse!
            if stage_idx == 4 and abs(dx) <= 2 and abs(dy) <= RY - 8:
                col = pal["accent"] if abs(dx) <= 1 else pal["grout"]

            # Outer ceremonial diamond inlay rings (nested diamonds matching the map!)
            if 0.88 <= d <= 0.896 or 0.54 <= d <= 0.552:
                col = pal["accent"]

            put_px(arr, x, y, col)

    # 4b. Flush 2:1 diamond ceremonial rune pads inside the four arena quadrants
    for qx, qy in ((cx - 128, cy), (cx + 128, cy), (cx, cy - 64), (cx, cy + 64)):
        draw_iso_diamond_flat(arr, qx, qy, rx=20, fill=pal["tile_b"], outline=pal["grout"], hi=pal["tile_hi"], inner_accent=pal["accent"])

    # 5. Back-to-front painter's order for ALL 2:1 isometric diamond structures on the parapet & foreground courtyard!
    props: list[tuple[int, str, int, int]] = []
    # Apex obelisk pillars (North, West, East tall glowing obelisks; South shorter twin gate posts so view stays clear)
    props.append((int(cy - outer_ry) + 3, "obelisk_tall", cx, int(cy - outer_ry) + 3))
    props.append((cy + 2, "obelisk_tall", int(cx - outer_rx) + 4, cy + 2))
    props.append((cy + 2, "obelisk_tall", int(cx + outer_rx) - 4, cy + 2))
    props.append((int(cy + outer_ry) - 2, "merlon", cx, int(cy + outer_ry) - 2))

    # Mid-edge diamond obelisk pillars along NW & NE parapet walls
    for t in (0.33, 0.67):
        px_nw = int(cx - outer_rx * t)
        py_nw = int(cy - outer_ry * (1.0 - t)) + 2
        px_ne = int(cx + outer_rx * t)
        py_ne = int(cy - outer_ry * (1.0 - t)) + 2
        props.append((py_nw, "obelisk_short" if t > 0.5 else "merlon", px_nw, py_nw))
        props.append((py_ne, "obelisk_short" if t > 0.5 else "merlon", px_ne, py_ne))

    # Low diamond stone parapet merlons along SW & SE front walls (keeps combat visibility open while echoing diamond geometry!)
    for t in (0.25, 0.50, 0.75):
        px_sw = int(cx - outer_rx * t)
        py_sw = int(cy + outer_ry * (1.0 - t)) - 1
        px_se = int(cx + outer_rx * t)
        py_se = int(cy + outer_ry * (1.0 - t)) - 1
        props.append((py_sw, "merlon", px_sw, py_sw))
        props.append((py_se, "merlon", px_se, py_se))

    # Front courtyard stepping causeways & diamond shrines (SW & SE)
    draw_iso_stepping_causeway(arr, cx - 160, cy + 104, -32, 16, 4, pal)
    draw_iso_stepping_causeway(arr, cx + 160, cy + 104, 32, 16, 4, pal)
    for sx, sy in (
        (cx - 332, cy + 88),
        (cx + 332, cy + 88),
        (cx - 196, cy + 168),
        (cx + 196, cy + 168),
        (cx, cy + 228),
    ):
        props.append((sy, "shrine", sx, sy))

    props.sort(key=lambda item: item[0])
    for _, kind, px, py in props:
        if kind == "obelisk_tall":
            draw_iso_obelisk_pillar(arr, px, py, pal, tall=True, flame=True)
        elif kind == "obelisk_short":
            draw_iso_obelisk_pillar(arr, px, py, pal, tall=False, flame=True)
        elif kind == "merlon":
            draw_iso_merlon(arr, px, py, pal)
        elif kind == "shrine":
            draw_iso_planter_or_shrine(arr, px, py, pal, stage_idx)

    out_path.parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(arr, "RGBA").save(out_path, "PNG", optimize=True)


def build_arenas() -> None:
    out_dir = OUT_ROOT / "Arenas"
    out_dir.mkdir(parents=True, exist_ok=True)
    for idx in range(6):
        out_path = out_dir / f"iso_stage{idx + 1}.png"
        draw_pixel_arena(idx, out_path)
        print(f"Built isometric pixel arena {out_path.name} (960x600, PPU=16)")


def main() -> None:
    OUT_ROOT.mkdir(parents=True, exist_ok=True)
    pack_characters()
    pack_bosses()
    build_arenas()
    manifest = {
        "ppu": 16,
        "isoYScale": 0.5,
        "arenaHalfWidth": 14.8,
        "arenaHalfHeight": 7.4,
        "characterCellPx": [44, 44],
        "characterPivotNormalized": [0.5, 9.0 / 44.0],
        "bossCellPx": [96, 96],
        "bossPivotNormalized": [0.5, 10.0 / 96.0],
        "bossHardCellPx": [128, 128],
        "bossHardPivotNormalized": [0.5, 10.0 / 128.0],
        "arenaSizePx": [960, 600],
        "arenaPivotNormalized": [0.5, 314.0 / 600.0],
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
