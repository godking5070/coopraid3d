"""
Stage 1 Village Guardian — Modular Multi-Layer Pixel Resource & Animation Builder

Separates BOTH Stage 1 Normal (96x96) and Stage 1 Hard Gargoyle (128x128) into
100% crisp, pixel-aligned, independently animatable Unity part layers:

1. Stage 1 Normal (01_normal/Parts/, 96x96, foot pivot (48, 86)):
   - 01_body/   : Complete armored porcelain knight (left arm & empty gauntlet cleanly reconstructed
                  behind the removed greatshield!) + Idle-4F, Walk-4F, Attack-Brace-6F
   - 02_weapon/ : Standalone carved Stone War Mace (돌봉) — 4-Dir aligned + Standalone-Pivot crop
                  + Idle-4F (heft & glint), Walk-4F (march counter-swing), Attack-Slam-6F (raise -> gleam -> smash!)
   - 03_shield/ : Standalone Royal Village-Gate Greatshield (성문 대방패) — 4-Dir aligned (front face + steel backing!)
                  + Standalone-Pivot crop + Idle-4F (guard shimmer), Walk-4F (braced bob), Guard-Bash-6F (raise -> barrier flash -> bash!)
   - Preview-Stage1Normal-BodyWeaponShield-Split.png & Demo GIF

2. Stage 1 Hard Gargoyle (02_hard_gargoyle/Parts/, 128x128, foot pivot (64, 118)):
   - 01_body/         : Complete armored gargoyle titan body (wings removed cleanly back to shoulder mounts)
                        + Idle-4F, Walk-4F, Attack-Lunge-6F
   - 02_wings_weapon/ : Standalone Giant Twin Wing-Scythes (쌍날개 낫) — 4-Dir aligned + Standalone-Pivot crop
                        + Idle-4F (menacing wing hover & glint), Walk-4F (heavy wing heave), Attack-Sweep-6F (wide flare -> golden slash sweep!)
   - Preview-Stage1Hard-BodyWings-Split.png & Demo GIF
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw

REPO_ROOT = Path(__file__).resolve().parents[3]
S1_ROOT = REPO_ROOT / "Boss-Production" / "Stage1-Guardian-Sephiria"
S1_TOOLS = S1_ROOT / "tools"
S2_TOOLS = REPO_ROOT / "Boss-Production" / "Stage2-FloraGear-Sephiria" / "tools"
sys.path.insert(0, str(S1_TOOLS))
sys.path.insert(0, str(S2_TOOLS))

import build_stage1_5proposals as p5
import build_stage1_official_p4 as p4
import build_flora_hard_dual_layer as fd
import stage1_sprites as sp

NORM_SZ, NORM_FX, NORM_FY = 96, 48, 86
HARD_SZ, HARD_FX, HARD_FY = 128, 64, 118
IDLE_FPS, WALK_FPS, ATK_FPS = 5.0, 6.0, 8.0

# Exact Stage 1 Proposal 4-C Royal Porcelain Palette
OUTLINE   = (35, 29, 44, 255)      # #231d2c
IVORY_HI  = (238, 222, 197, 255)
IVORY_MD  = (223, 208, 189, 255)
IVORY_SH  = (194, 178, 172, 255)
IVORY_DK  = (158, 144, 154, 255)
STEEL_MD  = (127, 114, 131, 255)
STEEL_DK  = (88, 78, 96, 255)
GOLD_HI   = (248, 224, 148, 255)
GOLD_LT   = (225, 188, 122, 255)
GOLD_MD   = (188, 136, 91, 255)
GOLD_DK   = (132, 92, 62, 255)
NAVY_MD   = (50, 72, 110, 255)
NAVY_DK   = (38, 52, 83, 255)
GLEAM_W   = (255, 252, 240, 255)
BARRIER_B = (156, 218, 255, 255)


def crop_tight_with_pivot(arr: np.ndarray, pivot_xy: tuple[int, int]) -> tuple[Image.Image, dict]:
    """Crops a standalone part tightly with 2px transparent padding and returns Unity-normalized pivot."""
    ys, xs = np.where(arr[:, :, 3] > 0)
    if len(xs) == 0:
        return Image.new("RGBA", (8, 8), (0, 0, 0, 0)), {"w": 8, "h": 8, "pivotPx": [4, 4], "unityPivot": [0.5, 0.5]}
    x0 = max(0, int(xs.min()) - 2)
    y0 = max(0, int(ys.min()) - 2)
    x1 = min(arr.shape[1], int(xs.max()) + 3)
    y1 = min(arr.shape[0], int(ys.max()) + 3)
    crop = Image.fromarray(arr[y0:y1, x0:x1], "RGBA")
    cw, ch = crop.size
    px = max(0, min(cw - 1, pivot_xy[0] - x0))
    py = max(0, min(ch - 1, pivot_xy[1] - y0))
    return crop, {
        "w": cw, "h": ch,
        "sourceBBox": [x0, y0, x1, y1],
        "pivotPx": [px, py],
        "unityPivot": [round(px / cw, 4), round((ch - py) / ch, 4)],
    }


def draw_spark_glint(arr: np.ndarray, cx: int, cy: int, rad: int, col_main=GOLD_HI, col_core=GLEAM_W) -> np.ndarray:
    im = Image.fromarray(arr, "RGBA")
    d = ImageDraw.Draw(im)
    d.line([(cx - rad, cy), (cx + rad, cy)], fill=col_main, width=1)
    d.line([(cx, cy - rad), (cx, cy + rad)], fill=col_main, width=1)
    d.line([(cx - rad // 2, cy - rad // 2), (cx + rad // 2, cy + rad // 2)], fill=col_main, width=1)
    d.line([(cx - rad // 2, cy + rad // 2), (cx + rad // 2, cy - rad // 2)], fill=col_main, width=1)
    d.rectangle([cx - 1, cy - 1, cx + 1, cy + 1], fill=col_core)
    return np.array(im)


def sweep_metallic_gleam(arr: np.ndarray, band_val: float, axis: str = "diag") -> np.ndarray:
    """Adds a crisp 2px pixel-art specular highlight band sweeping across metal/gold surfaces."""
    out = arr.copy()
    a = out[:, :, 3] > 0
    lum = 0.299 * out[:, :, 0] + 0.587 * out[:, :, 1] + 0.114 * out[:, :, 2]
    bright = a & (lum > 125)
    yy, xx = np.where(bright)
    if len(xx) == 0:
        return out
    coord = (xx + yy) if axis == "diag" else yy
    lo, hi = float(coord.min()), float(coord.max())
    target = lo + band_val * (hi - lo)
    hit = np.abs(coord - target) <= 1.6
    out[yy[hit], xx[hit]] = GLEAM_W
    return out


# =============================================================================
# 1. STAGE 1 NORMAL DECOMPOSITION (96x96: Body + Stone Mace + Greatshield)
# =============================================================================
def decompose_s1_normal_front(fr_im: Image.Image) -> dict:
    """
    Verified directly on grid_s1_norm_fr.png:
      - Weapon (Stone Mace): x=16..31, y=61..81, gripped in right fist at (28, 61)
      - Shield (Royal Village-Gate Greatshield): x=59..79, y=38..76, held on left arm at (64, 56)
      - Body: Complete porcelain knight with left forearm + empty gauntlet cleanly painted behind shield!
    """
    arr = np.array(fr_im.convert("RGBA"))
    H, W = arr.shape[:2]
    a = arr[:, :, 3] > 0

    # 1) Stone Mace mask (cleanly below right fist y>=62, plus tiny handle stub up into grip (28,60))
    mace_poly = fd.poly_mask((H, W), [
        (27, 61), (31, 61), (30, 68), (28, 79), (22, 82), (16, 79), (16, 71), (22, 66)
    ])
    # Protect right fist fingers (x=25..31, y=57..62) on Body
    r_fist_keep = fd.poly_mask((H, W), [(24, 56), (32, 56), (32, 62), (24, 62)])
    mace_m = a & mace_poly & (~r_fist_keep)

    weapon = np.zeros_like(arr)
    weapon[mace_m] = arr[mace_m]
    # Extend 4px of mace handle cleanly UP into grip (28, 58) so when Weapon animates independently it has a real grip!
    w_im = Image.fromarray(weapon, "RGBA")
    wd = ImageDraw.Draw(w_im)
    wd.line([(28, 58), (26, 65)], fill=IVORY_SH, width=3)
    wd.line([(28, 58), (27, 63)], fill=GOLD_MD, width=2)
    weapon = np.array(w_im)
    weapon[mace_m] = arr[mace_m]
    weapon = fd.add_crisp_outline(fd.remove_orphan_specks(weapon, min_neighbors=2), OUTLINE)

    # 2) Village-Gate Greatshield mask (exact outer gold border of tower shield x=59..79, y=38..76)
    shield_poly = fd.poly_mask((H, W), [
        (69, 37), (79, 44), (79, 66), (72, 77), (66, 74), (61, 65), (59, 51), (59, 43)
    ])
    shield_m = a & shield_poly
    shield = np.zeros_like(arr)
    shield[shield_m] = arr[shield_m]
    shield = fd.add_crisp_outline(fd.remove_orphan_specks(shield, min_neighbors=2), OUTLINE)

    # 3) Body-only (remove mace & shield, mirror exact sculpted right arm cleanly onto left shoulder!)
    body = arr.copy()
    body[mace_m | shield_m] = (0, 0, 0, 0)

    # Extract the Guardian's exact sculpted right arm (elbow + ivory vambrace + gauntlet: x=24..36, y=43..62)
    r_arm_mask = a & fd.poly_mask((H, W), [(23, 43), (36, 43), (36, 54), (32, 62), (24, 62)]) & (~mace_m)
    r_arm_ys, r_arm_xs = np.where(r_arm_mask)
    # Mirror right arm horizontally around torso center x=48.0 -> lands cleanly at x=60..72 (shift -3px inward to x=57..68)
    l_arm_patch = np.zeros_like(arr)
    for y, x in zip(r_arm_ys, r_arm_xs):
        nx = int(round(94 - x))
        if 57 <= nx < W:
            l_arm_patch[y, nx] = arr[y, x]
    # Slightly soften highlight on far-side left arm for 3/4 depth consistency
    l_arm_patch = fd.add_crisp_outline(fd.remove_orphan_specks(l_arm_patch, min_neighbors=2), OUTLINE)

    b_im = Image.fromarray(body, "RGBA")
    bd = ImageDraw.Draw(b_im)
    # Cleanly cap empty right fist at (28, 60)
    bd.ellipse([25, 57, 31, 63], fill=IVORY_MD, outline=OUTLINE)
    bd.rectangle([26, 58, 29, 61], fill=IVORY_HI)
    bd.line([(26, 62), (30, 62)], fill=STEEL_MD)
    # Complete right hip/thigh edge behind removed shield rim (x=57..62, y=58..68)
    bd.polygon([(56, 57), (60, 58), (62, 68), (57, 68)], fill=IVORY_SH, outline=OUTLINE)
    bd.line([(57, 59), (59, 66)], fill=IVORY_MD)
    body_rebuilt = np.array(b_im)

    # Composite mirrored sculpted left arm cleanly behind left pauldron & torso!
    body_with_arm = fd.composite_over(l_arm_patch, body_rebuilt)
    # Keep original untouched torso/pauldron/legs pixels crisp on top
    orig_keep = a & (~mace_m) & (~shield_m) & (~fd.poly_mask((H, W), [(24, 57), (32, 57), (32, 64), (24, 64)]))
    body_with_arm[orig_keep] = arr[orig_keep]
    # Cleanly cap left empty fist matching right fist
    b_im2 = Image.fromarray(body_with_arm, "RGBA")
    bd2 = ImageDraw.Draw(b_im2)
    bd2.ellipse([61, 57, 67, 63], fill=IVORY_MD, outline=OUTLINE)
    bd2.rectangle([62, 58, 65, 61], fill=IVORY_HI)
    bd2.line([(62, 62), (66, 62)], fill=STEEL_MD)
    body_rebuilt = fd.add_crisp_outline(fd.remove_orphan_specks(np.array(b_im2), min_neighbors=2), OUTLINE)

    return {
        "body": body_rebuilt,
        "weapon": weapon,
        "shield": shield,
        "weapon_pivot": (28, 60),
        "shield_pivot": (68, 56),
    }


def decompose_s1_normal_back(br_im: Image.Image) -> dict:
    """
    Verified directly on grid_s1_norm_br.png:
      - Weapon (Stone Mace): x=64..78, y=62..80, gripped in right fist at (66, 61)
      - Shield (Greatshield Back Face): x=17..37, y=38..75 (sits BEHIND left arm in back-view!)
      - Body: Complete armored knight from behind (with both armored arms intact!)
    """
    arr = np.array(br_im.convert("RGBA"))
    H, W = arr.shape[:2]
    a = arr[:, :, 3] > 0

    # 1) Stone Mace on right side (x=64..78, y=62..81)
    mace_poly = fd.poly_mask((H, W), [
        (64, 62), (69, 62), (76, 69), (79, 75), (75, 81), (68, 80), (65, 72)
    ])
    r_fist_keep = fd.poly_mask((H, W), [(63, 56), (70, 56), (70, 63), (63, 63)])
    mace_m = a & mace_poly & (~r_fist_keep)

    weapon = np.zeros_like(arr)
    weapon[mace_m] = arr[mace_m]
    w_im = Image.fromarray(weapon, "RGBA")
    wd = ImageDraw.Draw(w_im)
    wd.line([(66, 59), (69, 66)], fill=IVORY_SH, width=3)
    wd.line([(66, 59), (68, 64)], fill=GOLD_MD, width=2)
    weapon = np.array(w_im)
    weapon[mace_m] = arr[mace_m]
    weapon = fd.add_crisp_outline(fd.remove_orphan_specks(weapon, min_neighbors=2), OUTLINE)

    # 2) Greatshield Back Face on left side (x=17..35, y=38..74 — excludes knight's white hip armor at x>=34!)
    left_arm_m = a & fd.poly_mask((H, W), [
        (29, 43), (36, 43), (35, 53), (33, 63), (26, 63), (26, 51)
    ])
    shield_poly = fd.poly_mask((H, W), [
        (28, 38), (35, 42), (35, 57), (33, 68), (28, 75), (23, 74), (17, 64), (17, 44)
    ])
    shield_visible_m = a & shield_poly & (~left_arm_m)

    # Build 100% solid shield backing (fill the occluded arm stripe cleanly inside gold rim!)
    shield = np.zeros_like(arr)
    shield[shield_visible_m] = arr[shield_visible_m]
    s_im = Image.fromarray(shield, "RGBA")
    sd = ImageDraw.Draw(s_im)
    sd.polygon([(24, 43), (33, 44), (32, 66), (24, 66)], fill=IVORY_DK)
    sd.rectangle([25, 45, 31, 63], fill=STEEL_MD)
    sd.line([(28, 47), (28, 62)], fill=STEEL_DK, width=2)
    sd.rectangle([24, 53, 32, 55], fill=GOLD_DK)
    sd.line([(33, 43), (33, 65)], fill=GOLD_MD, width=1)  # crisp right gold rim of shield back
    shield = np.array(s_im)
    shield[shield_visible_m] = arr[shield_visible_m]
    shield = fd.add_crisp_outline(fd.remove_orphan_specks(shield, min_neighbors=2), OUTLINE)

    # 3) Body-only Back View (remove mace & entire shield silhouette, keep sculpted left arm cleanly!)
    body = arr.copy()
    body[mace_m | shield_visible_m] = (0, 0, 0, 0)
    # Remove any stray dark shield border specks just left of left arm (x<=25, y=42..66)
    body[fd.poly_mask((H, W), [(16, 38), (26, 38), (26, 76), (16, 76)])] = (0, 0, 0, 0)
    # Mirror right arm onto left side softly if needed, plus clean empty gauntlets
    b_im = Image.fromarray(body, "RGBA")
    bd = ImageDraw.Draw(b_im)
    bd.ellipse([63, 57, 69, 63], fill=IVORY_MD, outline=OUTLINE)
    bd.rectangle([64, 58, 67, 61], fill=IVORY_HI)
    bd.ellipse([26, 57, 32, 63], fill=IVORY_SH, outline=OUTLINE)
    bd.rectangle([27, 58, 30, 61], fill=IVORY_MD)
    body_rebuilt = np.array(b_im)
    orig_keep = a & (~mace_m) & (~shield_visible_m) & (~fd.poly_mask((H, W), [(16, 38), (26, 38), (26, 76), (16, 76)])) & (~fd.poly_mask((H, W), [(63, 57), (70, 57), (70, 64), (63, 64)]))
    body_rebuilt[orig_keep] = arr[orig_keep]
    body_rebuilt = fd.add_crisp_outline(fd.remove_orphan_specks(body_rebuilt, min_neighbors=2), OUTLINE)

    return {
        "body": body_rebuilt,
        "weapon": weapon,
        "shield": shield,
        "weapon_pivot": (66, 60),
        "shield_pivot": (26, 56),
    }


# =============================================================================
# 2. STAGE 1 HARD GARGOYLE DECOMPOSITION (128x128: Body + Twin Wing-Scythes)
# =============================================================================
def decompose_s1_hard(im: Image.Image, is_front: bool) -> dict:
    """
    Verified directly on grid_s1_hard_fr.png & grid_s1_hard_br.png:
      - Twin Wing-Scythes:
          * Left wing-scythe  : x=13..58, y=28..79 (connected at left back mount (52, 52))
          * Right wing-scythe : x=78..116, y=29..79 (connected at right back mount (80, 52))
      - Body: Massive porcelain gargoyle titan (horned head, clockwork chest / armored back,
              huge armored gauntlets, royal tabard, clawed feet) with wing mounts cleanly capped!
    """
    arr = np.array(im.convert("RGBA"))
    H, W = arr.shape[:2]
    a = arr[:, :, 3] > 0

    # Protect ONLY horned head, torso, pauldrons, and arms (exclude diagonal wing struts so Body is 100% wingless!)
    if is_front:
        body_keep = (
            fd.poly_mask((H, W), [(57, 45), (80, 45), (82, 56), (90, 60), (105, 80), (105, 120), (27, 120), (27, 75), (36, 56), (54, 52)]) |
            fd.poly_mask((H, W), [(36, 54), (62, 54), (62, 74), (36, 74)]) |  # left pauldron
            fd.poly_mask((H, W), [(76, 55), (90, 55), (90, 74), (76, 74)])    # right pauldron
        )
    else:
        body_keep = (
            fd.poly_mask((H, W), [(56, 45), (78, 45), (82, 56), (95, 62), (108, 86), (108, 120), (26, 120), (26, 75), (37, 58), (54, 53)]) |
            fd.poly_mask((H, W), [(36, 56), (58, 56), (58, 76), (36, 76)]) |
            fd.poly_mask((H, W), [(76, 57), (95, 57), (95, 76), (76, 76)])
        )

    left_wing_poly  = fd.poly_mask((H, W), [(12, 27), (58, 27), (58, 56), (37, 58), (34, 80), (12, 80)])
    right_wing_poly = fd.poly_mask((H, W), [(78, 28), (116, 28), (116, 80), (92, 80), (90, 57), (78, 56)])

    lw_m = a & left_wing_poly & (~body_keep)
    rw_m = a & right_wing_poly & (~body_keep)

    left_wing = np.zeros_like(arr); left_wing[lw_m] = arr[lw_m]
    right_wing = np.zeros_like(arr); right_wing[rw_m] = arr[rw_m]
    left_wing = fd.add_crisp_outline(fd.remove_orphan_specks(left_wing, min_neighbors=2), OUTLINE)
    right_wing = fd.add_crisp_outline(fd.remove_orphan_specks(right_wing, min_neighbors=2), OUTLINE)
    wings_combined = fd.composite_over(left_wing, right_wing)

    body = arr.copy()
    body[lw_m | rw_m] = (0, 0, 0, 0)
    body = fd.add_crisp_outline(fd.remove_orphan_specks(body, min_neighbors=2), OUTLINE)

    return {
        "body": body,
        "left_wing": left_wing,
        "right_wing": right_wing,
        "wings": wings_combined,
        "left_mount": (51, 52),
        "right_mount": (81, 52),
    }


# =============================================================================
# 3. INDEPENDENT LAYER ANIMATIONS (Stage 1 Normal: Body / Weapon / Shield)
# =============================================================================
def make_s1_normal_body_anims(body: np.ndarray) -> dict[str, list[np.ndarray]]:
    H, W = body.shape[:2]
    a = body[:, :, 3] > 0
    upper_m = a & (np.arange(H)[:, None] < 65)
    legs_m  = a & (np.arange(H)[:, None] >= 65)
    leg_l   = legs_m & (np.arange(W)[None, :] < 48)
    leg_r   = legs_m & (np.arange(W)[None, :] >= 48)

    # Idle-4F: stately knight breathing (torso sinks 1px, head & pauldrons steady, legs planted!)
    idle = []
    for dy in (0, 1, 1, 0):
        c = np.zeros_like(body)
        c = fd.composite_over(c, fd.shift_region(body, legs_m, 0, 0))
        c = fd.composite_over(c, fd.shift_region(body, upper_m, 0, dy))
        idle.append(fd.add_crisp_outline(c, OUTLINE))

    # Walk-4F: heavy armored knight march (alternating left/right armored leg lifts, zero torso seam!)
    walk = []
    l_mv = [(0, 0), (1, -2), (0, 0), (-1, 0)]
    r_mv = [(0, 0), (-1, 0), (0, 0), (1, -2)]
    u_mv = [(0, 0), (0, 1), (0, -1), (0, 1)]
    for fi in range(4):
        c = np.zeros_like(body)
        c = fd.composite_over(c, fd.shift_region(body, leg_l, l_mv[fi][0], l_mv[fi][1]))
        c = fd.composite_over(c, fd.shift_region(body, leg_r, r_mv[fi][0], r_mv[fi][1]))
        c = fd.composite_over(c, fd.shift_region(body, upper_m, u_mv[fi][0], u_mv[fi][1]))
        walk.append(fd.add_crisp_outline(c, OUTLINE))

    # Attack-Brace-6F: windup lean back -> heavy slam crunch -> hold -> recover
    attack = []
    u_atk = [(-1, -1), (-2, -2), (2, 2), (2, 3), (1, 1), (0, 0)]
    l_atk = [(0, 0), (-1, 0), (1, 0), (1, 0), (0, 0), (0, 0)]
    for fi in range(6):
        c = np.zeros_like(body)
        c = fd.composite_over(c, fd.shift_region(body, legs_m, l_atk[fi][0], l_atk[fi][1]))
        c = fd.composite_over(c, fd.shift_region(body, upper_m, u_atk[fi][0], u_atk[fi][1]))
        attack.append(fd.add_crisp_outline(c, OUTLINE))

    return {"idle": idle, "walk": walk, "attack": attack}


def make_s1_normal_weapon_anims(weapon: np.ndarray, pivot: tuple[int, int], is_front: bool) -> dict[str, list[np.ndarray]]:
    """
    Independent Stone Mace (돌봉) animations pivoting cleanly around hand grip!
      - Idle-4F       : subtle weighty weapon heft & metallic stone glint
      - Walk-4F       : swinging march momentum counter-balanced to body stride
      - Attack-Slam-6F: dramatic overhead raise (+65°) -> golden gleam charge -> violent downward smash (-35°) + impact spark!
    """
    px, py = pivot
    sgn = 1.0 if is_front else -1.0  # front mace hangs down-left, back mace hangs down-right

    def pose(deg: float, dx: float = 0.0, dy: float = 0.0, gleam: float | None = None, spark: bool = False) -> np.ndarray:
        w = fd.rotate_part_pixel_nearest(weapon, px, py, sgn * deg, dx, dy)
        w = fd.add_crisp_outline(fd.remove_orphan_specks(w, min_neighbors=2), OUTLINE)
        if gleam is not None:
            w = sweep_metallic_gleam(w, gleam, "diag")
        if spark:
            # Draw crisp impact glint right at the stone mace head!
            sx = int(px + dx + (-10 if is_front else 10))
            sy = int(py + dy + 15)
            w = draw_spark_glint(w, sx, sy, rad=7, col_main=GOLD_HI, col_core=GLEAM_W)
        return w

    idle = [
        pose(0.0,  0, 0),
        pose(-5.0, 0, 1, gleam=0.40),
        pose(-7.0, 0, 1),
        pose(+4.0, 0, 0, gleam=0.75),
    ]
    walk = [
        pose(+12.0, -1, 0),
        pose(-14.0,  1, 1),
        pose(+14.0, -1, -1, gleam=0.50),
        pose(-12.0,  1, 1),
    ]
    attack = [
        pose(+38.0, -2 if is_front else 2, -5, gleam=0.30),
        pose(+78.0, -2 if is_front else 2, -10, gleam=0.75),
        pose(-34.0,  4 if is_front else -4,  4, gleam=0.95, spark=True),
        pose(-38.0,  3 if is_front else -3,  5, spark=True),
        pose(-12.0,  1 if is_front else -1,  2),
        pose(+4.0,   0,  0),
    ]
    return {"idle": idle, "walk": walk, "attack": attack}


def make_s1_normal_shield_anims(shield: np.ndarray, pivot: tuple[int, int], is_front: bool) -> dict[str, list[np.ndarray]]:
    """
    Independent Village-Gate Greatshield (성문 대방패) animations!
      - Idle-4F      : subtle guard breathing + diagonal royal gold emblem shimmer
      - Walk-4F      : heavy braced march bob
      - Guard-Bash-6F: lift shield high into defensive wall -> luminous royal blue-gold barrier flash -> forward bash!
    """
    px, py = pivot
    fwd = 1 if is_front else -1

    def pose(deg: float, dx: float = 0.0, dy: float = 0.0, gleam: float | None = None, barrier: bool = False) -> np.ndarray:
        s = fd.rotate_part_pixel_nearest(shield, px, py, deg, dx, dy)
        s = fd.add_crisp_outline(fd.remove_orphan_specks(s, min_neighbors=2), OUTLINE)
        if gleam is not None:
            s = sweep_metallic_gleam(s, gleam, "diag")
        if barrier:
            # Crisp glowing royal guard flash along the shield's leading golden rim!
            s = draw_spark_glint(s, int(px + dx + fwd * 4), int(py + dy - 4), rad=9, col_main=BARRIER_B, col_core=GLEAM_W)
        return s

    idle = [
        pose(0.0,  0,  0),
        pose(0.0,  0,  1, gleam=0.35),
        pose(0.0,  0,  1, gleam=0.72),
        pose(0.0,  0,  0),
    ]
    walk = [
        pose(-2.0, 0,  0),
        pose(+2.0, fwd * 1,  1),
        pose(-2.0, 0, -1, gleam=0.50),
        pose(+2.0, fwd * 1,  1),
    ]
    attack = [
        pose(-6.0 * fwd, -fwd * 1, -4, gleam=0.30),
        pose(-10.0 * fwd, fwd * 1, -6, gleam=0.65, barrier=True),
        pose(+6.0 * fwd,  fwd * 6, -1, gleam=0.90, barrier=True),
        pose(+8.0 * fwd,  fwd * 5,  1, barrier=True),
        pose(+2.0 * fwd,  fwd * 2,  0),
        pose(0.0,         0,        0),
    ]
    return {"idle": idle, "walk": walk, "attack": attack}


# =============================================================================
# 4. INDEPENDENT LAYER ANIMATIONS (Stage 1 Hard: Body + Twin Wing-Scythes)
# =============================================================================
def make_s1_hard_body_anims(body: np.ndarray) -> dict[str, list[np.ndarray]]:
    H, W = body.shape[:2]
    a = body[:, :, 3] > 0
    upper_m = a & (np.arange(H)[:, None] < 92)
    legs_m  = a & (np.arange(H)[:, None] >= 92)
    leg_l   = legs_m & (np.arange(W)[None, :] < 64)
    leg_r   = legs_m & (np.arange(W)[None, :] >= 64)

    idle = []
    for dy in (0, 1, 2, 1):
        c = np.zeros_like(body)
        c = fd.composite_over(c, fd.shift_region(body, legs_m, 0, 0))
        c = fd.composite_over(c, fd.shift_region(body, upper_m, 0, dy))
        idle.append(fd.add_crisp_outline(c, OUTLINE))

    walk = []
    l_mv = [(0, 0), (1, -3), (0, 0), (-1, 0)]
    r_mv = [(0, 0), (-1, 0), (0, 0), (1, -3)]
    u_mv = [(0, 0), (0, 2), (0, -1), (0, 2)]
    for fi in range(4):
        c = np.zeros_like(body)
        c = fd.composite_over(c, fd.shift_region(body, leg_l, l_mv[fi][0], l_mv[fi][1]))
        c = fd.composite_over(c, fd.shift_region(body, leg_r, r_mv[fi][0], r_mv[fi][1]))
        c = fd.composite_over(c, fd.shift_region(body, upper_m, u_mv[fi][0], u_mv[fi][1]))
        walk.append(fd.add_crisp_outline(c, OUTLINE))

    attack = []
    u_atk = [(-1, 2), (-2, 3), (3, -2), (2, 2), (1, 1), (0, 0)]
    for fi in range(6):
        c = np.zeros_like(body)
        c = fd.composite_over(c, fd.shift_region(body, legs_m, 0, 0))
        c = fd.composite_over(c, fd.shift_region(body, upper_m, u_atk[fi][0], u_atk[fi][1]))
        attack.append(fd.add_crisp_outline(c, OUTLINE))

    return {"idle": idle, "walk": walk, "attack": attack}


def make_s1_hard_wings_anims(dec: dict) -> dict[str, list[np.ndarray]]:
    """
    Independent Twin Wing-Scythes (쌍날개 낫) animations pivoting cleanly around left/right shoulder mounts!
      - Idle-4F       : heavy gargoyle wing flare & hover rhythm (+6° <-> -4°) + blade glint
      - Walk-4F       : dramatic synchronized wing heave
      - Attack-Sweep-6F: fold wide back (+22°) -> golden blade charge -> violent forward scythe sweep (-26°) + double glint!
    """
    lx, ly = dec["left_mount"]
    rx, ry = dec["right_mount"]
    lw, rw = dec["left_wing"], dec["right_wing"]

    def pose(flare_deg: float, dy: float = 0.0, gleam: float | None = None, spark: bool = False) -> np.ndarray:
        # Positive flare_deg lifts BOTH wings UP/OUTWARD!
        l_r = fd.rotate_part_pixel_nearest(lw, lx, ly, +flare_deg, 0, dy)
        r_r = fd.rotate_part_pixel_nearest(rw, rx, ry, -flare_deg, 0, dy)
        w = fd.composite_over(l_r, r_r)
        w = fd.add_crisp_outline(fd.remove_orphan_specks(w, min_neighbors=2), OUTLINE)
        if gleam is not None:
            w = sweep_metallic_gleam(w, gleam, "diag")
        if spark:
            w = draw_spark_glint(w, 26, 68, rad=8, col_main=GOLD_HI, col_core=GLEAM_W)
            w = draw_spark_glint(w, 102, 68, rad=8, col_main=GOLD_HI, col_core=GLEAM_W)
        return w

    idle = [
        pose(+3.0,  0),
        pose(-5.0,  1, gleam=0.35),
        pose(-7.0,  2),
        pose(+6.0, -1, gleam=0.75),
    ]
    walk = [
        pose(+7.0, -1),
        pose(-6.0,  2),
        pose(+9.0, -2, gleam=0.50),
        pose(-6.0,  2),
    ]
    attack = [
        pose(+14.0, -2, gleam=0.25),
        pose(+22.0, -4, gleam=0.65),
        pose(-24.0,  4, gleam=0.90, spark=True),
        pose(-28.0,  5, spark=True),
        pose(-8.0,   2),
        pose(+4.0,   0),
    ]
    return {"idle": idle, "walk": walk, "attack": attack}


# =============================================================================
# 5. EXPORT HELPERS & SPLIT VISUAL PREVIEWS
# =============================================================================
def to_4dir(fr_list: list[np.ndarray], br_list: list[np.ndarray]) -> dict[str, list[Image.Image]]:
    fr_im = [Image.fromarray(a, "RGBA") for a in fr_list]
    br_im = [Image.fromarray(a, "RGBA") for a in br_list]
    return {
        "front_right": fr_im,
        "front_left":  [im.transpose(Image.Transpose.FLIP_LEFT_RIGHT) for im in fr_im],
        "back_left":   [im.transpose(Image.Transpose.FLIP_LEFT_RIGHT) for im in br_im],
        "back_right":  br_im,
    }


def save_layer_bundle(out_dir: Path, prefix: str, canvas_sz: int, base_4d: dict[str, Image.Image], anims: dict[str, tuple[str, dict[str, list[Image.Image]], float]], standalone_pivots: dict | None = None, manifest_extra: dict | None = None):
    nat_dir = out_dir / f"Native-{canvas_sz}px"
    nat_dir.mkdir(parents=True, exist_ok=True)
    sheet = Image.new("RGBA", (canvas_sz * 4, canvas_sz), (0, 0, 0, 0))
    for i, (dk, _, _) in enumerate(sp.DIRS):
        base_4d[dk].save(nat_dir / f"{prefix}_{dk}.png")
        sheet.paste(base_4d[dk], (i * canvas_sz, 0))
    sheet.save(nat_dir / f"{prefix}_4Dir_Sheet.png")

    piv_meta = {}
    if standalone_pivots:
        piv_dir = out_dir / "Standalone-Pivot"
        piv_dir.mkdir(parents=True, exist_ok=True)
        for tag, (arr, pxy) in standalone_pivots.items():
            crop_im, info = crop_tight_with_pivot(arr, pxy)
            crop_im.save(piv_dir / f"{prefix}_{tag}_tight.png")
            piv_meta[tag] = info

    anim_meta = {}
    for folder_name, (anim_tag, frames_4d, fps) in anims.items():
        adir = out_dir / folder_name
        fdir = adir / f"Frames-{canvas_sz}px"
        fdir.mkdir(parents=True, exist_ok=True)
        n = len(frames_4d["front_right"])
        for dk, _, _ in sp.DIRS:
            for fi, im in enumerate(frames_4d[dk]):
                im.save(fdir / f"{prefix}_{anim_tag.lower()}_{dk}_f0{fi}.png")
        p4.save_4dir_sheet(frames_4d, adir / f"{prefix}_{anim_tag}_{n}F_Sheet.png")
        p4.save_gif(frames_4d["front_right"], adir / f"{prefix}_{anim_tag}_2x.gif", fps, scale=2)
        anim_meta[folder_name] = {"frames": n, "fps": fps}

    man = {
        "prefix": prefix,
        "nativeSize": canvas_sz,
        "animations": anim_meta,
        "directions": [dk for dk, _, _ in sp.DIRS],
    }
    if piv_meta:
        man["standalonePivotCrops"] = piv_meta
    if manifest_extra:
        man.update(manifest_extra)
    (out_dir / "manifest.json").write_text(json.dumps(man, ensure_ascii=False, indent=2), encoding="utf-8")


def layer_s1_normal_frame(body_im: Image.Image, weap_im: Image.Image, shld_im: Image.Image, dk: str) -> Image.Image:
    """Composites Stage 1 Normal using true 3/4 per-direction sorting order!"""
    out = Image.new("RGBA", body_im.size, (0, 0, 0, 0))
    if dk in ("front_right", "front_left"):
        # Front view: Weapon slightly behind/at hand -> Body -> Greatshield in front!
        out.alpha_composite(weap_im)
        out.alpha_composite(body_im)
        out.alpha_composite(shld_im)
    else:
        # Back view: Greatshield behind left arm -> Weapon -> Body (with left arm gripping shield!)
        out.alpha_composite(shld_im)
        out.alpha_composite(weap_im)
        out.alpha_composite(body_im)
    return out


def build_normal_split_preview(parts_dir: Path, b_4d, w_4d, s_4d):
    f_title = p5.load_font(21, bold=True)
    f_sub   = p5.load_font(12, bold=False)
    f_lbl   = p5.load_font(14, bold=True)
    f_sm    = p5.load_font(11, bold=False)

    W, H = 1280, 740
    img = Image.new("RGBA", (W, H), (18, 22, 28, 255))
    d = ImageDraw.Draw(img)
    d.text((22, 14), "Stage 1 마을 수호 석상 (노멀 96×96) · 몸통 / 무기(돌봉) / 방패(성문 대방패) 3레이어 분리 시트", fill=(246, 214, 128, 255), font=f_title)
    d.text((22, 44), "동일 96×96 캔버스 · 발 피벗 (48, 86) 정렬 + Standalone-Pivot 크롭 동시 제공 · 방향별 Sorting Order(FR: 방패 앞 / BR: 방패 뒤)", fill=(168, 208, 186, 255), font=f_sub)

    rows = [
        ("1. 3레이어 분리 기준 (정면 FR · 후면 BR)", [
            ("몸통 단독 (FR)", b_4d["idle"]["front_right"][0]),
            ("무기 · 돌봉 (FR)", w_4d["idle"]["front_right"][0]),
            ("방패 · 대방패 (FR)", s_4d["idle"]["front_right"][0]),
            ("3레이어 합성 (FR)", layer_s1_normal_frame(b_4d["idle"]["front_right"][0], w_4d["idle"]["front_right"][0], s_4d["idle"]["front_right"][0], "front_right")),
            ("몸통 단독 (BR)", b_4d["idle"]["back_right"][0]),
            ("3레이어 합성 (BR)", layer_s1_normal_frame(b_4d["idle"]["back_right"][0], w_4d["idle"]["back_right"][0], s_4d["idle"]["back_right"][0], "back_right")),
        ]),
        ("2. 무기 단독 내려찍기 (Weapon Attack-Slam 6F)", [
            (f"돌봉 F{i}", w_4d["attack"]["front_right"][i]) for i in range(6)
        ]),
        ("3. 방패 단독 방어·돌진 (Shield Guard-Bash 6F) & 합성 비교", [
            ("방패 F1 방어 섬광", s_4d["attack"]["front_right"][1]),
            ("방패 F2 방패 밀치기", s_4d["attack"]["front_right"][2]),
            ("합성: 걷기+돌봉 휘두름", layer_s1_normal_frame(b_4d["walk"]["front_right"][1], w_4d["attack"]["front_right"][1], s_4d["idle"]["front_right"][0], "front_right")),
            ("합성: 내려찍기 F2!", layer_s1_normal_frame(b_4d["attack"]["front_right"][2], w_4d["attack"]["front_right"][2], s_4d["idle"]["front_right"][2], "front_right")),
            ("합성: 방패 가드 F2!", layer_s1_normal_frame(b_4d["idle"]["front_right"][0], w_4d["idle"]["front_right"][0], s_4d["attack"]["front_right"][2], "front_right")),
            ("합성: 후면 내려찍기", layer_s1_normal_frame(b_4d["attack"]["back_right"][2], w_4d["attack"]["back_right"][2], s_4d["idle"]["back_right"][0], "back_right")),
        ]),
    ]

    for ridx, (rtitle, cells) in enumerate(rows):
        y0 = 74 + ridx * 216
        d.rounded_rectangle([18, y0, W - 18, y0 + 206], radius=10, fill=(28, 34, 42, 255), outline=(74, 90, 110, 255))
        d.text((30, y0 + 8), rtitle, fill=(248, 232, 178, 255), font=f_lbl)
        for cidx, (clbl, im_sp) in enumerate(cells):
            x0 = 30 + cidx * 204
            sy = y0 + 32
            tw, th = 194, 162
            d.rounded_rectangle([x0, sy, x0 + tw, sy + th], radius=8, fill=(76, 68, 84, 255), outline=(124, 112, 140, 255))
            d.text((x0 + 8, sy + 5), clbl, fill=(240, 240, 246, 255), font=f_sm)
            sc = im_sp.resize((136, 136), Image.Resampling.NEAREST)
            img.alpha_composite(sc, (x0 + (tw - 136) // 2, sy + 20))

    out_png = parts_dir / "Preview-Stage1Normal-BodyWeaponShield-Split.png"
    img.convert("RGB").save(out_png)

    # Animated 4-panel GIF: Body | Weapon | Shield | Live 3-Layer Composite
    gif_frames = []
    gw, gh = 860, 290
    cycles = [
        ("IDLE · 호흡(몸통) + 무기 반짝 + 방패 반짝", 8, "idle", "idle", "idle"),
        ("WEAPON SLAM · 내려찍기(무기 6F) + 자세(몸통)", 12, "attack", "attack", "idle"),
        ("SHIELD BASH · 방어 밀치기(방패 6F) + 행진(몸통)", 12, "walk", "walk", "attack"),
    ]
    for banner, steps, bm, wm, sm in cycles:
        for t in range(steps):
            fr = Image.new("RGBA", (gw, gh), (20, 24, 32, 255))
            fdw = ImageDraw.Draw(fr)
            fdw.text((16, 10), f"STAGE 1 NORMAL · {banner}", fill=(246, 214, 128, 255), font=f_lbl)
            bi = b_4d[bm]["front_right"][t % len(b_4d[bm]["front_right"])]
            wi = w_4d[wm]["front_right"][t % len(w_4d[wm]["front_right"])]
            si = s_4d[sm]["front_right"][t % len(s_4d[sm]["front_right"])]
            ci = layer_s1_normal_frame(bi, wi, si, "front_right")
            panels = [
                ("01. 몸통 (Body)", bi, (62, 74, 72, 255)),
                ("02. 무기 (돌봉)", wi, (78, 66, 56, 255)),
                ("03. 방패 (대방패)", si, (54, 66, 86, 255)),
                ("04. 3레이어 합성", ci, (86, 74, 60, 255)),
            ]
            for pi, (plbl, pim, pbg) in enumerate(panels):
                px = 16 + pi * 208
                py = 38
                fdw.rounded_rectangle([px, py, px + 198, py + 236], radius=9, fill=pbg, outline=(146, 134, 160, 255))
                fdw.text((px + 10, py + 7), plbl, fill=(246, 242, 236, 255), font=f_sm)
                sc = pim.resize((176, 176), Image.Resampling.NEAREST)
                fr.alpha_composite(sc, (px + 11, py + 42))
            gif_frames.append(fr.convert("P", palette=Image.Palette.ADAPTIVE, colors=128))
    out_gif = parts_dir / "Preview-Stage1Normal-3Layer-Demo.gif"
    gif_frames[0].save(out_gif, save_all=True, append_images=gif_frames[1:], duration=150, loop=0, optimize=True)
    print("Saved Stage 1 Normal 3-Layer Previews:", out_png, out_gif)


def build_hard_split_preview(parts_dir: Path, b_4d, w_4d):
    f_title = p5.load_font(21, bold=True)
    f_sub   = p5.load_font(12, bold=False)
    f_lbl   = p5.load_font(14, bold=True)
    f_sm    = p5.load_font(11, bold=False)

    W, H = 1280, 520
    img = Image.new("RGBA", (W, H), (18, 22, 28, 255))
    d = ImageDraw.Draw(img)
    d.text((22, 14), "Stage 1 대형 하드 가고일 (128×128) · 몸통(Body) / 쌍날개 낫(Wing-Scythes) 분리 시트", fill=(246, 214, 128, 255), font=f_title)
    d.text((22, 44), "동일 128×128 캔버스 · 발 피벗 (64, 118) 정렬 · 쌍날개 낫 독립 펄럭임 & 휩쓸기 공격(Attack-Sweep 6F)", fill=(168, 208, 186, 255), font=f_sub)

    def comp(bi, wi):
        out = wi.copy()
        out.alpha_composite(bi)
        return out

    rows = [
        ("1. 분리 기준 (정면 FR + 후면 BR)", [
            ("몸통 단독 (FR)", b_4d["idle"]["front_right"][0]),
            ("쌍날개 낫 단독 (FR)", w_4d["idle"]["front_right"][0]),
            ("레이어 합성 (FR)", comp(b_4d["idle"]["front_right"][0], w_4d["idle"]["front_right"][0])),
            ("몸통 단독 (BR)", b_4d["idle"]["back_right"][0]),
            ("쌍날개 낫 단독 (BR)", w_4d["idle"]["back_right"][0]),
            ("레이어 합성 (BR)", comp(b_4d["idle"]["back_right"][0], w_4d["idle"]["back_right"][0])),
        ]),
        ("2. 쌍날개 낫 휩쓸기 (Attack-Sweep 6F · 합성)", [
            (f"F{i}", comp(b_4d["attack"]["front_right"][i], w_4d["attack"]["front_right"][i])) for i in range(6)
        ]),
    ]
    for ridx, (rtitle, cells) in enumerate(rows):
        y0 = 74 + ridx * 216
        d.rounded_rectangle([18, y0, W - 18, y0 + 206], radius=10, fill=(28, 34, 42, 255), outline=(74, 90, 110, 255))
        d.text((30, y0 + 8), rtitle, fill=(248, 232, 178, 255), font=f_lbl)
        for cidx, (clbl, im_sp) in enumerate(cells):
            x0 = 30 + cidx * 204
            sy = y0 + 32
            tw, th = 194, 162
            d.rounded_rectangle([x0, sy, x0 + tw, sy + th], radius=8, fill=(70, 62, 82, 255), outline=(124, 112, 140, 255))
            d.text((x0 + 8, sy + 5), clbl, fill=(240, 240, 246, 255), font=f_sm)
            sc = im_sp.resize((136, 136), Image.Resampling.NEAREST)
            img.alpha_composite(sc, (x0 + (tw - 136) // 2, sy + 20))

    out_png = parts_dir / "Preview-Stage1Hard-BodyWings-Split.png"
    img.convert("RGB").save(out_png)
    print("Saved Stage 1 Hard Split Preview:", out_png)


def main():
    # --- PART A: STAGE 1 NORMAL (96x96: Body + Weapon + Shield) ---
    n_root = S1_ROOT / "01_normal"
    n_parts = n_root / "Parts"
    n_fr = Image.open(n_root / "Native-96px" / "01_normal_front_right.png").convert("RGBA")
    n_br = Image.open(n_root / "Native-96px" / "01_normal_back_right.png").convert("RGBA")

    dec_nfr = decompose_s1_normal_front(n_fr)
    dec_nbr = decompose_s1_normal_back(n_br)

    nb_fr = make_s1_normal_body_anims(dec_nfr["body"])
    nb_br = make_s1_normal_body_anims(dec_nbr["body"])
    nw_fr = make_s1_normal_weapon_anims(dec_nfr["weapon"], dec_nfr["weapon_pivot"], True)
    nw_br = make_s1_normal_weapon_anims(dec_nbr["weapon"], dec_nbr["weapon_pivot"], False)
    ns_fr = make_s1_normal_shield_anims(dec_nfr["shield"], dec_nfr["shield_pivot"], True)
    ns_br = make_s1_normal_shield_anims(dec_nbr["shield"], dec_nbr["shield_pivot"], False)

    nb_4d = {k: to_4dir(nb_fr[k], nb_br[k]) for k in ("idle", "walk", "attack")}
    nw_4d = {k: to_4dir(nw_fr[k], nw_br[k]) for k in ("idle", "walk", "attack")}
    ns_4d = {k: to_4dir(ns_fr[k], ns_br[k]) for k in ("idle", "walk", "attack")}

    save_layer_bundle(
        n_parts / "01_body", "01_normal_body", NORM_SZ,
        {dk: nb_4d["idle"][dk][0] for dk, _, _ in sp.DIRS},
        {"Idle-4F": ("Idle", nb_4d["idle"], IDLE_FPS), "Walk-4F": ("Walk", nb_4d["walk"], WALK_FPS), "Attack-Brace-6F": ("Brace", nb_4d["attack"], ATK_FPS)},
        manifest_extra={
            "layer": "body", "sortingOrderByDir": {"front_right": 0, "front_left": 0, "back_left": 0, "back_right": 0},
            "footPivot": {"x": NORM_FX, "y": NORM_FY, "unityPivot": [0.5, round((NORM_SZ - NORM_FY) / NORM_SZ, 4)]},
        },
    )
    save_layer_bundle(
        n_parts / "02_weapon", "01_normal_weapon", NORM_SZ,
        {dk: nw_4d["idle"][dk][0] for dk, _, _ in sp.DIRS},
        {"Idle-4F": ("Idle", nw_4d["idle"], IDLE_FPS), "Walk-4F": ("Walk", nw_4d["walk"], WALK_FPS), "Attack-Slam-6F": ("Slam", nw_4d["attack"], ATK_FPS)},
        standalone_pivots={"front_right": (dec_nfr["weapon"], dec_nfr["weapon_pivot"]), "back_right": (dec_nbr["weapon"], dec_nbr["weapon_pivot"])},
        manifest_extra={
            "layer": "weapon", "itemName": "석조 돌봉 (Stone War Mace)",
            "sortingOrderByDir": {"front_right": -1, "front_left": -1, "back_left": -1, "back_right": -1},
            "footPivot": {"x": NORM_FX, "y": NORM_FY, "unityPivot": [0.5, round((NORM_SZ - NORM_FY) / NORM_SZ, 4)]},
            "gripPivotPx": {"front_right": list(dec_nfr["weapon_pivot"]), "back_right": list(dec_nbr["weapon_pivot"])},
        },
    )
    save_layer_bundle(
        n_parts / "03_shield", "01_normal_shield", NORM_SZ,
        {dk: ns_4d["idle"][dk][0] for dk, _, _ in sp.DIRS},
        {"Idle-4F": ("Idle", ns_4d["idle"], IDLE_FPS), "Walk-4F": ("Walk", ns_4d["walk"], WALK_FPS), "Guard-Bash-6F": ("Bash", ns_4d["attack"], ATK_FPS)},
        standalone_pivots={"front_right": (dec_nfr["shield"], dec_nfr["shield_pivot"]), "back_right": (dec_nbr["shield"], dec_nbr["shield_pivot"])},
        manifest_extra={
            "layer": "shield", "itemName": "마을 성문 대방패 (Village Gate Greatshield)",
            "sortingOrderByDir": {"front_right": 1, "front_left": 1, "back_left": -2, "back_right": -2},
            "footPivot": {"x": NORM_FX, "y": NORM_FY, "unityPivot": [0.5, round((NORM_SZ - NORM_FY) / NORM_SZ, 4)]},
            "shieldPivotPx": {"front_right": list(dec_nfr["shield_pivot"]), "back_right": list(dec_nbr["shield_pivot"])},
        },
    )
    build_normal_split_preview(n_parts, nb_4d, nw_4d, ns_4d)

    # --- PART B: STAGE 1 HARD GARGOYLE (128x128: Body + Twin Wing-Scythes) ---
    h_root = S1_ROOT / "02_hard_gargoyle"
    h_parts = h_root / "Parts"
    h_fr = Image.open(h_root / "Native-128px" / "02_hard_gargoyle_front_right.png").convert("RGBA")
    h_br = Image.open(h_root / "Native-128px" / "02_hard_gargoyle_back_right.png").convert("RGBA")

    dec_hfr = decompose_s1_hard(h_fr, True)
    dec_hbr = decompose_s1_hard(h_br, False)

    hb_fr = make_s1_hard_body_anims(dec_hfr["body"])
    hb_br = make_s1_hard_body_anims(dec_hbr["body"])
    hw_fr = make_s1_hard_wings_anims(dec_hfr)
    hw_br = make_s1_hard_wings_anims(dec_hbr)

    hb_4d = {k: to_4dir(hb_fr[k], hb_br[k]) for k in ("idle", "walk", "attack")}
    hw_4d = {k: to_4dir(hw_fr[k], hw_br[k]) for k in ("idle", "walk", "attack")}

    save_layer_bundle(
        h_parts / "01_body", "02_hard_body", HARD_SZ,
        {dk: hb_4d["idle"][dk][0] for dk, _, _ in sp.DIRS},
        {"Idle-4F": ("Idle", hb_4d["idle"], IDLE_FPS), "Walk-4F": ("Walk", hb_4d["walk"], WALK_FPS), "Attack-Lunge-6F": ("Lunge", hb_4d["attack"], ATK_FPS)},
        manifest_extra={
            "layer": "body", "sortingOrderByDir": {"front_right": 0, "front_left": 0, "back_left": 0, "back_right": 0},
            "footPivot": {"x": HARD_FX, "y": HARD_FY, "unityPivot": [0.5, round((HARD_SZ - HARD_FY) / HARD_SZ, 4)]},
        },
    )
    save_layer_bundle(
        h_parts / "02_wings_weapon", "02_hard_wings", HARD_SZ,
        {dk: hw_4d["idle"][dk][0] for dk, _, _ in sp.DIRS},
        {"Idle-4F": ("Idle", hw_4d["idle"], IDLE_FPS), "Walk-4F": ("Walk", hw_4d["walk"], WALK_FPS), "Attack-Sweep-6F": ("Sweep", hw_4d["attack"], ATK_FPS)},
        standalone_pivots={
            "left_wing_fr":  (dec_hfr["left_wing"],  dec_hfr["left_mount"]),
            "right_wing_fr": (dec_hfr["right_wing"], dec_hfr["right_mount"]),
        },
        manifest_extra={
            "layer": "wings_weapon", "itemName": "가고일 쌍날개 낫 (Twin Wing-Scythes)",
            "sortingOrderByDir": {"front_right": -1, "front_left": -1, "back_left": -1, "back_right": -1},
            "footPivot": {"x": HARD_FX, "y": HARD_FY, "unityPivot": [0.5, round((HARD_SZ - HARD_FY) / HARD_SZ, 4)]},
            "mountPivotsPx": {"left": list(dec_hfr["left_mount"]), "right": list(dec_hfr["right_mount"])},
        },
    )
    build_hard_split_preview(h_parts, hb_4d, hw_4d)
    print("DONE! Stage 1 Normal (Body/Weapon/Shield) & Hard (Body/Wing-Scythes) Modular Parts Export Complete.")


if __name__ == "__main__":
    main()
