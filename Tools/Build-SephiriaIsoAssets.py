#!/usr/bin/env python3
"""
Pack Sephiria pixel-art characters (13), bosses (3 stages), and handcrafted 2:1 isometric
pixel-art diamond arenas (3 stages) into Assets/Astella2D/Resources/Astella2D/Sephiria/.

Pixel density contract (1:1 unified Sephiria pixel grid at PPU = 16):
- Characters : 44x44 equipped cell (body 24x24 inside), 4 cols (frames) x 4 rows (FR, FL, BL, BR) = 176x176
               foot pivot = (22, 35) from top-left -> Unity pivot (0.5, 9/44)
- Bosses     : 96x96 native cell, 4 cols (frames) x 4 rows (FR, FL, BL, BR) = 384x384
               foot pivot = (48, 86) from top-left -> Unity pivot (0.5, 10/96)
- Arenas     : 512x320 isometric diamond pixel-art tile arena at PPU = 16 (32 x 20 world units)
               origin (0, 0) at pixel (256, 148) -> Unity pivot (0.5, 172/320 = 0.5375)
               playable diamond half-axes = (8.4u, 4.2u) = (134.4px, 67.2px) exact 2:1 ratio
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
    (
        "stage1_guardian",
        BOSS_ROOT / "Stage1-Guardian-Sephiria" / "01_normal" / "Idle-4F" / "01_normal_Idle_4F_Sheet.png",
        BOSS_ROOT / "Stage1-Guardian-Sephiria" / "01_normal" / "Walk-4F" / "01_normal_Walk_4F_Sheet.png",
    ),
    (
        "stage2_floragear",
        BOSS_ROOT / "Stage2-FloraGear-Sephiria" / "01_normal" / "Idle-4F" / "s2_flora_normal_Idle_4F_Sheet.png",
        BOSS_ROOT / "Stage2-FloraGear-Sephiria" / "01_normal" / "Walk-4F" / "s2_flora_normal_Walk_4F_Sheet.png",
    ),
    (
        "stage3_campanella",
        BOSS_ROOT / "Stage3-Campanella-Sephiria" / "01_normal" / "Idle-4F" / "s3_campanella_normal_Idle_4F_Sheet.png",
        BOSS_ROOT / "Stage3-Campanella-Sephiria" / "01_normal" / "Walk-4F" / "s3_campanella_normal_Walk_4F_Sheet.png",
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
    for boss_id, idle_src, walk_src in BOSS_MAP:
        assert idle_src.exists(), f"Missing {idle_src}"
        assert walk_src.exists(), f"Missing {walk_src}"
        shutil.copy2(idle_src, out_dir / f"{boss_id}_idle.png")
        shutil.copy2(walk_src, out_dir / f"{boss_id}_walk.png")
    print(f"Packed 3 Sephiria bosses (6 Idle/Walk 384x384 sheets) -> {out_dir}")


# ======================================================================
# 2:1 ISOMETRIC PIXEL-ART DIAMOND ARENAS (512 x 320, PPU = 16)
# ======================================================================

def put_px(arr: np.ndarray, x: int, y: int, col: tuple[int, int, int, int]) -> None:
    if 0 <= x < arr.shape[1] and 0 <= y < arr.shape[0]:
        arr[y, x] = col


def draw_iso_pillar(arr: np.ndarray, cx: int, base_y: int, pal: dict, flame: bool = True) -> None:
    """Draw a crisp pixel-art stone pillar + glowing crystal/lantern brazier on isometric corner."""
    out = pal["outline"]
    stone_l = pal["wall_top"]
    stone_m = pal["wall_left"]
    stone_d = pal["wall_right"]
    accent = pal["accent"]
    glow = pal["glow"]

    # Base plinth (10x5)
    for dy in range(-3, 2):
        for dx in range(-5, 6):
            if abs(dx) == 5 or dy in (-3, 1):
                put_px(arr, cx + dx, base_y + dy, out)
            elif dy == -2:
                put_px(arr, cx + dx, base_y + dy, stone_l)
            else:
                put_px(arr, cx + dx, base_y + dy, stone_m if dx < 0 else stone_d)

    # Shaft (7x14)
    for dy in range(-17, -3):
        for dx in range(-3, 4):
            if abs(dx) == 3:
                put_px(arr, cx + dx, base_y + dy, out)
            elif dx == -2:
                put_px(arr, cx + dx, base_y + dy, stone_l)
            elif dx <= 0:
                put_px(arr, cx + dx, base_y + dy, stone_m)
            else:
                put_px(arr, cx + dx, base_y + dy, stone_d)
            if dy in (-10, -14) and abs(dx) < 3:
                put_px(arr, cx + dx, base_y + dy, accent)

    # Capital (9x4)
    for dy in range(-21, -17):
        for dx in range(-4, 5):
            if abs(dx) == 4 or dy == -21:
                put_px(arr, cx + dx, base_y + dy, out)
            elif dy == -20:
                put_px(arr, cx + dx, base_y + dy, stone_l)
            else:
                put_px(arr, cx + dx, base_y + dy, accent if dy == -19 else stone_d)

    if flame:
        # Glowing crystal / flame finial
        shape = [
            (0, -27, glow),
            (-1, -26, accent), (0, -26, glow), (1, -26, accent),
            (-2, -25, out), (-1, -25, glow), (0, -25, (255, 255, 255, 255)), (1, -25, glow), (2, -25, out),
            (-2, -24, out), (-1, -24, accent), (0, -24, glow), (1, -24, accent), (2, -24, out),
            (-1, -23, out), (0, -23, accent), (1, -23, out),
            (0, -22, out),
        ]
        for dx, dy, c in shape:
            put_px(arr, cx + dx, base_y + dy, c)


def draw_pixel_arena(stage_idx: int, out_path: Path) -> None:
    """
    Hand-crafted pixel-art 2:1 isometric diamond arena (512 x 320, PPU = 16).
    Origin (0, 0) maps to pixel (cx=256, cy=148).
    Playable floor diamond: |dx|/144 + |dy|/72 <= 1.0 (exact 2:1 ratio, 9x9 tiles of 32x16px).
    Outer stone parapet rim + cliff skirt thickness + outer garden/void ground + corner pillars.
    """
    W, H = 512, 320
    cx, cy = 256, 148
    RX, RY = 144.0, 72.0  # 9.0u x 4.5u floor diamond (playable clamp 8.4u x 4.2u sits cleanly inside rim)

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
    for _ in range(280):
        px = int(rng.integers(6, W - 6))
        py = int(rng.integers(6, H - 6))
        d_floor = abs(px - cx) / (RX + 22) + abs(py - cy) / (RY + 14)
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

    # 2. Isometric cliff skirt below the bottom two edges of the diamond (gives strong 3D isometric slab depth!)
    skirt_h = 22
    outer_rx, outer_ry = RX + 10.0, RY + 5.0
    for y in range(cy, min(H, int(cy + outer_ry + skirt_h + 6))):
        for x in range(max(0, int(cx - outer_rx - 2)), min(W, int(cx + outer_rx + 3))):
            dx = x - cx
            # Bottom diamond edge y at this dx
            if abs(dx) > outer_rx:
                continue
            edge_y = cy + outer_ry * (1.0 - abs(dx) / outer_rx)
            dy_below = y - edge_y
            if 0 <= dy_below <= skirt_h:
                if dy_below >= skirt_h - 1 or abs(dx) >= outer_rx - 1.2:
                    put_px(arr, x, y, pal["outline"])
                elif dy_below <= 2:
                    put_px(arr, x, y, pal["wall_left"] if dx < 0 else pal["wall_right"])
                else:
                    # Brick seam pattern on cliff side
                    brick_row = int(dy_below) // 5
                    brick_x = (int(x) + brick_row * 8) % 16
                    if int(dy_below) % 5 == 0 or brick_x == 0:
                        put_px(arr, x, y, pal["grout"])
                    else:
                        put_px(arr, x, y, pal["cliff_l"] if dx < 0 else pal["cliff_r"])
            elif skirt_h < dy_below <= skirt_h + 5:
                # Soft drop shadow under the isometric platform
                cur = arr[y, x].astype(np.int32)
                arr[y, x] = (max(0, cur[0] - 18), max(0, cur[1] - 18), max(0, cur[2] - 18), 255)

    # 3. Outer stone parapet border diamond
    for y in range(max(0, int(cy - outer_ry - 2)), min(H, int(cy + outer_ry + 3))):
        for x in range(max(0, int(cx - outer_rx - 2)), min(W, int(cx + outer_rx + 3))):
            d_outer = abs(x - cx) / outer_rx + abs(y - cy) / outer_ry
            d_inner = abs(x - cx) / RX + abs(y - cy) / RY
            if d_outer <= 1.0 and d_inner > 1.0:
                if d_outer > 0.985 or d_inner < 1.015:
                    put_px(arr, x, y, pal["outline"])
                else:
                    # Subtle gold trim dashes along the stone border
                    u_b = ((x - cx) / 16.0 + (y - cy) / 8.0) % 2.0
                    if 0.42 <= (d_inner - 1.0) / (outer_rx / RX - 1.0) <= 0.62 and u_b < 1.1:
                        put_px(arr, x, y, pal["accent"])
                    else:
                        put_px(arr, x, y, pal["rim_top"] if y < cy else pal["wall_left"])

    # 4. Main 2:1 isometric tile floor (9x9 tiles of 32x16 px!)
    tile_w, tile_h = 32.0, 16.0
    for y in range(max(0, int(cy - RY)), min(H, int(cy + RY + 1))):
        for x in range(max(0, int(cx - RX)), min(W, int(cx + RX + 1))):
            d = abs(x - cx) / RX + abs(y - cy) / RY
            if d > 1.0:
                continue
            dx = x - cx
            dy = y - cy
            # Exact 2:1 isometric grid coordinates (u, v)
            u = dx / tile_w + dy / tile_h
            v = dy / tile_h - dx / tile_w
            iu = math.floor(u)
            iv = math.floor(v)
            fu = u - iu
            fv = v - iv

            # Crisp 1px isometric tile bevels and grout lines
            if fu < 0.055 or fv < 0.055:
                col = pal["grout"]
            elif fu < 0.12 or fv < 0.12:
                col = pal["tile_hi"]
            elif fu > 0.90 or fv > 0.90:
                col = pal["tile_sh"]
            else:
                col = pal["tile_a"] if ((iu + iv) & 1) == 0 else pal["tile_b"]
                # Subtle deterministic stone speckle
                hval = ((x * 73856093) ^ (y * 19349663) ^ (stage_idx * 83492791)) & 31
                if hval == 0:
                    col = pal["tile_sh"]
                elif hval == 1:
                    col = pal["tile_hi"]

            # Central sanctuary medallion (isometric circle & compass star!)
            iso_r = math.hypot(dx, dy * 2.0)
            if abs(iso_r - 44.0) < 1.6 or abs(iso_r - 40.0) < 1.1:
                col = pal["accent"]
            elif abs(iso_r - 22.0) < 1.3:
                col = pal["accent"]
            elif iso_r < 22.0:
                # 4-point star emblem aligned to isometric axes
                ax = abs(dx)
                ay = abs(dy * 2.0)
                if (ax < 3.0 and ay < 19.0) or (ay < 3.0 and ax < 19.0) or (ax + ay < 9.5):
                    col = pal["accent"] if (ax + ay) > 4.0 else pal["glow"]

            # Inner ceremonial diamond border inlay
            if 0.85 <= d <= 0.875:
                col = pal["accent"]

            put_px(arr, x, y, col)

    # 5. Four corner pillars + four mid-edge torches (placed cleanly on the outer stone parapet)
    pillars = [
        (cx, int(cy - outer_ry) + 2, True),              # North apex
        (int(cx - outer_rx) + 4, cy + 2, True),          # West apex
        (int(cx + outer_rx) - 4, cy + 2, True),          # East apex
        (int(cx - outer_rx * 0.52), int(cy - outer_ry * 0.50) + 1, False),
        (int(cx + outer_rx * 0.52), int(cy - outer_ry * 0.50) + 1, False),
    ]
    for px, py, flame in pillars:
        draw_iso_pillar(arr, px, py, pal, flame=flame)

    out_path.parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(arr, "RGBA").save(out_path, "PNG", optimize=True)


def build_arenas() -> None:
    out_dir = OUT_ROOT / "Arenas"
    out_dir.mkdir(parents=True, exist_ok=True)
    for idx in range(3):
        out_path = out_dir / f"iso_stage{idx + 1}.png"
        draw_pixel_arena(idx, out_path)
        print(f"Built isometric pixel arena {out_path.name} (512x320, PPU=16)")


def main() -> None:
    OUT_ROOT.mkdir(parents=True, exist_ok=True)
    pack_characters()
    pack_bosses()
    build_arenas()
    manifest = {
        "ppu": 16,
        "isoYScale": 0.5,
        "arenaHalfWidth": 8.4,
        "arenaHalfHeight": 4.2,
        "characterCellPx": [44, 44],
        "characterPivotNormalized": [0.5, 9.0 / 44.0],
        "bossCellPx": [96, 96],
        "bossPivotNormalized": [0.5, 10.0 / 96.0],
        "arenaSizePx": [512, 320],
        "arenaPivotNormalized": [0.5, 172.0 / 320.0],
        "directions": DIRS,
        "characters": [aid for _, aid in ROSTER_MAP] + ["iris"],
        "bosses": [bid for bid, _, _ in BOSS_MAP],
    }
    (OUT_ROOT / "sephiria-iso-manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print("DONE: All Sephiria isometric pixel assets ready.")


if __name__ == "__main__":
    main()
