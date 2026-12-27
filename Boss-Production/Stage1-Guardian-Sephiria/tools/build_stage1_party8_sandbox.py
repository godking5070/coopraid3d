# -*- coding: utf-8 -*-
"""
Astella Stage 1 Normal Boss (Card 6 / 시안 E · 쌍성탑 봉쇄 요새거신 · 21색)
Party8-Grade Animation Pipeline & Combat Sandbox Builder

Learned directly from Character-resource/party8_engine.py:
  1. Living 8-Frame 4-Dir Boss Idle (overlapping chest + collar/helm breathing, rock-solid planted boots)
  2. Heavy Armored Knight 6-Frame 4-Dir Walk
  3. ALL 9 Official Stage 1 Normal Patterns (128x128, 4-Dir FR/FL/BR/BL, 6F each)
     - Surgical Card 6 (쌍성탑 봉쇄 요새거신) articulated rig (twin crenellated pauldrons, full flanged mace,
       crenellated greatshield, tabard, legs) with 4x Scale2x RotSprite + #211b2b outline lock
     - Dual-Layer Unity Export:
         * `*_body_4dir_sheet.png`: Clean body-only sprites (NO ground shadow or VFX baked in)
         * `*_4dir_sheet.png`:      Body + crisp 2단계 클린 스테인드글라스 VFX (under + over layers)
  4. 1.5x All-9-Patterns Inspection Sheet (FR + BR 18 rows, Hit: F# highlighted)
  5. Interactive Boss Combat Sandbox HTML (`Party8-Sandbox/index.html` + root `보스_1맵_전투샌드박스.html`)
     with real Stage 1 Village Square map, 37px Party8 sparring squad (1:1 pixel ratio),
     1-9 hotkeys, 9-pattern combo chain, Unity dual-layer toggle, 4-Dir Quad View, and Frame Inspector.
"""
from __future__ import annotations

import json
import math
import shutil
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageOps

TOOLS_DIR = Path(__file__).resolve().parent
STAGE1_DIR = TOOLS_DIR.parent
REPO_ROOT = STAGE1_DIR.parent.parent
PART1_TOOLS = STAGE1_DIR.parent / "Part1-AllBosses-Sephiria" / "tools"
for _p in (TOOLS_DIR, PART1_TOOLS):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

import boss_party8_engine as bpe
import build_stage1_official_patterns as pat_mod
import build_stage1_official_4c as p4c_mod

BASE_NATIVE = STAGE1_DIR / "01_normal" / "Native-96px"
OUT_DIR = STAGE1_DIR / "Party8-Sandbox"
ROOT_HTML = REPO_ROOT / "보스_1맵_전투샌드박스.html"

BOSS_CFG = {
    "slug": "s1_guardian",
    "ko": "마을의 수호자 · 노멀",
    "en": "Village Guardian (Normal · Card 6 E)",
}

# Exact Card 6 Party8 21-color armor/outline tones
C_OUT      = (33, 27, 43, 255)    # #211b2b crisp 1px outline
C_SOFT     = (47, 40, 62, 255)    # #2f283e
C_VIOLET   = (56, 49, 92, 255)    # #38315c royal violet-indigo
C_SLATE_DK = (73, 62, 84, 255)    # #493e54
C_SLATE_MD = (109, 103, 128, 255) # #6d6780
C_SILVER   = (137, 131, 158, 255) # #89839e
C_PEARL_MD = (191, 182, 186, 255) # #bfb6ba
C_PEARL_HI = (221, 213, 208, 255) # #ddd5d0
C_GOLD_DK  = (156, 115, 93, 255)  # #9c735d
C_GOLD_HI  = (234, 191, 99, 255)  # #eabf63

# Boss-Exclusive Threat VFX Themes (STRICTLY SEPARATED from Playable Party Cyan/Blue/Pastel-Gold!)
# Zero cyan (#7ce8ff), zero sapphire blue (#4c76ec), zero aqua (#7ceed4)!
TH_BOSS_CRIMSON = bpe.BOSS_SG_THEME  # Hot cream -> Threat Crimson #ff4d5a -> Blood Ruby #cc2a4a -> Dark Maroon #681834
TH_BOSS_MAGMA_STONE = {
    "rim":  np.array([33, 27, 43, 255], dtype=np.uint8),
    "core": np.array([255, 236, 212, 255], dtype=np.uint8),  # molten cream
    "pri":  np.array([255, 126, 56, 255], dtype=np.uint8),   # lava orange
    "sec":  np.array([216, 58, 46, 255], dtype=np.uint8),    # vermilion magma
    "deep": np.array([108, 32, 40, 255], dtype=np.uint8),    # charred basalt shadow
    "rose": np.array([255, 174, 72, 255], dtype=np.uint8),   # cinder spark
}
TH_BOSS_AMBER_WARN = {
    "rim":  np.array([33, 27, 43, 255], dtype=np.uint8),
    "core": np.array([255, 244, 214, 255], dtype=np.uint8),  # warm warning cream
    "pri":  np.array([255, 184, 48, 255], dtype=np.uint8),   # raid warning amber-gold
    "sec":  np.array([232, 102, 36, 255], dtype=np.uint8),   # burnt hazard orange
    "deep": np.array([122, 42, 30, 255], dtype=np.uint8),    # dark rust rim
    "rose": np.array([255, 120, 68, 255], dtype=np.uint8),   # crimson-amber spark
}
TH_BOSS_OBSIDIAN_VIOLET = {
    "rim":  np.array([33, 27, 43, 255], dtype=np.uint8),
    "core": np.array([252, 224, 255, 255], dtype=np.uint8),  # arcane violet-white
    "pri":  np.array([186, 76, 255, 255], dtype=np.uint8),   # abyssal amethyst
    "sec":  np.array([224, 52, 122, 255], dtype=np.uint8),   # threat magenta-crimson
    "deep": np.array([74, 28, 104, 255], dtype=np.uint8),    # dark obsidian violet
    "rose": np.array([255, 104, 152, 255], dtype=np.uint8),  # magenta flare
}


# ---------------------------------------------------------------------------
# 1. Surgical Card 6 (쌍성탑 봉쇄 요새거신) Articulated Rig
# ---------------------------------------------------------------------------
def snap_outline_to_party8(arr: np.ndarray) -> np.ndarray:
    """Ensure any pat_mod #231d2c outline pixel snaps cleanly to exact Party8 #211b2b."""
    out = arr.copy()
    m = (out[:, :, 3] >= 128) & (out[:, :, 0] == 35) & (out[:, :, 1] == 29) & (out[:, :, 2] == 44)
    out[m] = (33, 27, 43, 255)
    return out


def add_party8_outline(arr: np.ndarray) -> np.ndarray:
    return snap_outline_to_party8(pat_mod.add_outline(arr))


def add_party8_limb_outline(arr: np.ndarray, skip_center=None, skip_r: float = 4.0) -> np.ndarray:
    return snap_outline_to_party8(pat_mod.add_limb_outline(arr, skip_center=skip_center, skip_r=skip_r))


def build_card6_rig(im: Image.Image, is_front: bool) -> dict:
    """
    Pixel-accurate articulated rig calibrated specifically to Card 6 (01_normal_front_right & back_right):
      - Full flanged mace + right armored arm (FR x=14..40, BR x=56..80)
      - Twin crenellated fortress shoulder pauldrons that flex naturally with arm & shield motion
      - Crenellated gold-and-violet greatshield (on BR, unified with left gripping arm so straps never detach!)
      - Groin royal tabard kept firmly on torso; planted armored legs cleanly separated
    """
    arr = np.array(im.convert("RGBA"))
    H, W = arr.shape[:2]
    a = arr[:, :, 3] > 0

    if is_front:
        mace_m = a & pat_mod.poly_mask((H, W), [
            (27, 46), (40, 46), (39, 53), (36, 56), (34, 64),
            (32, 70), (32, 86), (13, 86), (13, 66), (25, 62), (27, 48),
        ])
        shield_m = a & pat_mod.poly_mask((H, W), [
            (63, 40), (74, 40), (79, 35), (84, 35), (84, 79), (74, 81), (63, 74),
        ])
        mace_piv = (35, 48)
        shld_piv = (71, 56)
        shld_sh  = (60, 48)
        tabard_m = pat_mod.poly_mask((H, W), [(47, 62), (57, 62), (57, 77), (47, 77)])
    else:
        mace_m = a & pat_mod.poly_mask((H, W), [
            (56, 48), (69, 48), (70, 62), (76, 66), (82, 70),
            (82, 86), (64, 86), (64, 67), (60, 62), (57, 54),
        ])
        pauldron_br_ex = pat_mod.poly_mask((H, W), [(27, 34), (39, 34), (39, 48), (27, 48)])
        shield_m = a & pat_mod.poly_mask((H, W), [
            (15, 39), (30, 39), (37, 48), (37, 60), (33, 64),
            (33, 76), (24, 80), (15, 74),
        ]) & (~pauldron_br_ex)
        mace_piv = (61, 50)
        shld_piv = (32, 50)
        shld_sh  = (35, 49)
        tabard_m = pat_mod.poly_mask((H, W), [(40, 60), (50, 60), (50, 77), (40, 77)])

    # Shield layer
    shield_arr = np.zeros_like(arr)
    shield_arr[shield_m] = arr[shield_m]
    shield_arr = add_party8_outline(pat_mod.remove_small_components(shield_arr, 18))

    # Mace + Arm layer + solid outline-free core for crisp RotSprite rotation
    mace_arr = np.zeros_like(arr)
    mace_arr[mace_m] = arr[mace_m]
    m_im = Image.fromarray(mace_arr, "RGBA")
    md = ImageDraw.Draw(m_im)
    md.ellipse([mace_piv[0] - 4, mace_piv[1] - 4, mace_piv[0] + 4, mace_piv[1] + 4], fill=C_SLATE_MD)
    md.ellipse([mace_piv[0] - 3, mace_piv[1] - 3, mace_piv[0] + 2, mace_piv[1] + 2], fill=C_SILVER)
    md.ellipse([mace_piv[0] - 2, mace_piv[1] - 3, mace_piv[0] + 1, mace_piv[1]], fill=C_PEARL_MD)
    mace_arr = np.array(m_im)
    mace_arr[mace_m] = arr[mace_m]
    mace_arr = pat_mod.remove_small_components(mace_arr, 18)

    mace_core = pat_mod.strip_outer_dark_outline(mace_arr)
    mc_im = Image.fromarray(mace_core, "RGBA")
    mcd = ImageDraw.Draw(mc_im)
    if is_front:
        # Reinforce gauntlet fist & shaft junction (x=27..33, y=56..65)
        mcd.polygon([(27, 56), (34, 56), (33, 63), (26, 63)], fill=C_SLATE_MD)
        mcd.polygon([(28, 57), (32, 57), (32, 62), (27, 62)], fill=C_PEARL_MD)
        mcd.line([(29, 62), (25, 69)], fill=C_SLATE_DK, width=2)
    else:
        mcd.polygon([(63, 57), (69, 57), (70, 64), (64, 64)], fill=C_SLATE_MD)
        mcd.polygon([(64, 58), (68, 58), (69, 63), (65, 63)], fill=C_PEARL_MD)
        mcd.line([(66, 63), (70, 70)], fill=C_SLATE_DK, width=2)
    mace_core = pat_mod.fill_1px_shear_cracks(pat_mod.remove_small_components(np.array(mc_im), 18))

    # Legs & Torso
    legs_m = a & (np.arange(H)[:, None] >= 70) & (~mace_m) & (~shield_m) & (~tabard_m)
    torso_m = a & (~mace_m) & (~shield_m) & (~legs_m)
    torso_arr = np.zeros_like(arr)
    torso_arr[torso_m] = arr[torso_m]

    if is_front:
        # Right fortress pauldron (mace side)
        pm_m = (torso_arr[:, :, 3] > 0) & pat_mod.poly_mask((H, W), [(28, 30), (43, 30), (43, 47), (28, 47)])
        pauldron_m = np.zeros_like(arr)
        pauldron_m[pm_m] = torso_arr[pm_m]
        pauldron_m_piv = (40, 41)

        # Left fortress pauldron (shield side)
        ps_m = (torso_arr[:, :, 3] > 0) & pat_mod.poly_mask((H, W), [(59, 30), (72, 30), (72, 43), (59, 43)]) & (~shield_m)
        pauldron_s = np.zeros_like(arr)
        pauldron_s[ps_m] = torso_arr[ps_m]
        pauldron_s_piv = (61, 40)

        # Remove outer pauldron wings from static torso & paint solid inner shoulder + left upper arm backing!
        torso_arr[30:47, 28:40] = 0
        torso_arr[30:43, 62:72] = 0
        t_im = Image.fromarray(torso_arr, "RGBA")
        td = ImageDraw.Draw(t_im)
        td.ellipse([34, 38, 43, 48], fill=C_VIOLET, outline=C_OUT)
        td.ellipse([35, 39, 42, 46], fill=C_SLATE_MD)
        td.ellipse([57, 38, 66, 48], fill=C_VIOLET, outline=C_OUT)
        td.ellipse([58, 39, 65, 47], fill=C_SLATE_MD)
        # Solid armored left upper-arm behind greatshield so forward shield-bash never exposes a hollow gap
        td.polygon([(58, 44), (67, 45), (67, 60), (60, 62), (57, 56)], fill=C_SLATE_MD, outline=C_OUT)
        td.polygon([(59, 46), (65, 47), (65, 57), (60, 58)], fill=C_SILVER)
        torso_arr = np.array(t_im)
        chest_keep = torso_m & pat_mod.poly_mask((H, W), [(40, 23), (62, 23), (62, 77), (40, 77)])
        torso_arr[chest_keep] = arr[chest_keep]
    else:
        # Back-Right fortress pauldrons
        pm_m = (torso_arr[:, :, 3] > 0) & pat_mod.poly_mask((H, W), [(53, 33), (67, 33), (67, 49), (53, 49)])
        pauldron_m = np.zeros_like(arr)
        pauldron_m[pm_m] = torso_arr[pm_m]
        pauldron_m_piv = (56, 43)

        ps_m = (torso_arr[:, :, 3] > 0) & pat_mod.poly_mask((H, W), [(26, 33), (39, 33), (39, 48), (26, 48)])
        pauldron_s = np.zeros_like(arr)
        pauldron_s[ps_m] = torso_arr[ps_m]
        pauldron_s_piv = (36, 43)

        torso_arr[33:49, 57:67] = 0
        torso_arr[33:48, 26:36] = 0
        t_im = Image.fromarray(torso_arr, "RGBA")
        td = ImageDraw.Draw(t_im)
        td.ellipse([53, 39, 63, 49], fill=C_SLATE_MD, outline=C_OUT)
        td.ellipse([31, 39, 41, 49], fill=C_SLATE_MD, outline=C_OUT)
        torso_arr = np.array(t_im)
        back_keep = torso_m & pat_mod.poly_mask((H, W), [(36, 23), (57, 23), (57, 77), (36, 77)])
        torso_arr[back_keep] = arr[back_keep]

    legs_arr = pat_mod.remove_small_components(np.where(legs_m[:, :, None], arr, 0).astype(np.uint8), 15)
    torso_arr = pat_mod.remove_small_components(torso_arr, 20)

    return {
        "full": arr, "legs": legs_arr, "torso": torso_arr,
        "pauldron_m": pat_mod.remove_small_components(pauldron_m, 14),
        "pauldron_s": pat_mod.remove_small_components(pauldron_s, 14),
        "pauldron_m_piv": pauldron_m_piv,
        "pauldron_s_piv": pauldron_s_piv,
        "mace": mace_arr, "mace_core": mace_core, "shield": shield_arr,
        "mace_piv": mace_piv, "shld_piv": shld_piv, "shld_sh": shld_sh,
        # Exact flanged mace head center & outer tip in native 96x96 coords (verified from 6x grid)
        "mace_head_pt": (21, 77) if is_front else (73, 76),
        "mace_tip_pt":  (17, 81) if is_front else (77, 80),
        "is_front": is_front,
    }


def _clamp_offsets(mace_dx: int, mace_dy: int, shld_dx: int, shld_dy: int, torso_dy: int, kneel: bool):
    mace_dx = max(-3, min(5, mace_dx))
    mace_dy = max(-4, min(4, mace_dy))
    shld_dx = max(-4, min(6, shld_dx))
    shld_dy = max(-3, min(4, shld_dy))
    eff_tdy = torso_dy + (5 if kneel else 0)
    return mace_dx, mace_dy, shld_dx, shld_dy, eff_tdy


def get_mace_xy(
    rig: dict,
    body_dx: int = 0, body_dy: int = 0,
    torso_dy: int = 0,
    mace_deg: float = 0.0, mace_dx: int = 0, mace_dy: int = 0,
    kneel: bool = False,
    use_tip: bool = False,
    mace_rot_override: float | None = None,
) -> tuple[int, int]:
    """Compute EXACT 128x128 canvas pixel coordinate of the rotated flanged mace head center (or outer tip)."""
    is_f = rig["is_front"]
    sgn = 1.0 if is_f else -1.0
    mx, my = rig["mace_piv"]
    px0, py0 = rig["mace_tip_pt"] if use_tip else rig["mace_head_pt"]
    mace_dx, mace_dy, _, _, eff_tdy = _clamp_offsets(mace_dx, mace_dy, 0, 0, torso_dy, kneel)
    rot_deg = mace_rot_override if mace_rot_override is not None else (sgn * mace_deg)
    rad = math.radians(rot_deg)
    ca, sa = math.cos(rad), math.sin(rad)
    vx, vy = float(px0 - mx), float(py0 - my)
    # Exact forward transform matching pat_mod.rotate_nearest inverse map
    rx = mx + mace_dx + (ca * vx - sa * vy)
    ry = my + mace_dy + eff_tdy + (sa * vx + ca * vy)
    # Exact place_on_pat offset: (48, 85) -> (ATK_CENTER_X=64, ATK_FOOT_Y=106) + (body_dx, body_dy)
    cx = int(round(rx + (bpe.ATK_CENTER_X - 48) + body_dx))
    cy = int(round(ry + (bpe.ATK_FOOT_Y - 85) + body_dy))
    return max(4, min(bpe.ATK_CANVAS - 5, cx)), max(4, min(bpe.ATK_CANVAS - 5, cy))


def render_card6_body(
    rig: dict,
    body_dx: int = 0, body_dy: int = 0,
    torso_dy: int = 0,
    mace_deg: float = 0.0, mace_dx: int = 0, mace_dy: int = 0,
    shld_deg: float = 0.0, shld_dx: int = 0, shld_dy: int = 0,
    kneel: bool = False,
    core_glow: tuple[int, int, int] | None = None,
    glow_amt: float = 0.0,
    mace_rot_override: float | None = None,
    mace_over_shield: bool = False,
) -> np.ndarray:
    """Render clean 128x128 RGBA body-only frame (foot at x=64, y=106; ZERO shadow or VFX baked in)."""
    is_f = rig["is_front"]
    sgn = 1.0 if is_f else -1.0
    mx, my = rig["mace_piv"]
    sx, sy = rig["shld_piv"]
    pmx, pmy = rig["pauldron_m_piv"]
    psx, psy = rig["pauldron_s_piv"]

    mace_dx, mace_dy, shld_dx, shld_dy, eff_tdy = _clamp_offsets(mace_dx, mace_dy, shld_dx, shld_dy, torso_dy, kneel)
    rot_mace = mace_rot_override if mace_rot_override is not None else (sgn * mace_deg)
    # Effective raise angle (>0 = raising upward, <0 = swinging downward/forward)
    raise_deg = (rot_mace if is_f else -rot_mace)

    # Heavy fortress pauldron flexes gently (max +14 deg, NEVER slamming +36 deg into the helmet!)
    pm_deg = max(-12.0, min(14.0, raise_deg * 0.14))
    pm_dy = -2 if raise_deg >= 75 else (-1 if raise_deg >= 35 else (1 if raise_deg <= -40 else 0))
    pm_dx = (1 if is_f else -1) if raise_deg >= 85 else 0
    ps_deg = max(-12.0, min(14.0, shld_deg * 0.45 + shld_dy * 1.4))
    ps_dy = -1 if shld_dy <= -2 else (1 if shld_dy >= 2 else 0)

    legs = rig["legs"].copy()
    if eff_tdy < 0:
        top_legs = legs.copy()
        top_legs[75:, :] = 0
        legs = pat_mod.composite_over(legs, pat_mod.shift_part(top_legs, 0, eff_tdy))

    torso = pat_mod.shift_part(rig["torso"], 0, eff_tdy)
    pauldron_m = pat_mod.rotate_nearest(rig["pauldron_m"], pmx, pmy, sgn * pm_deg, pm_dx, eff_tdy + pm_dy)
    pauldron_s = pat_mod.rotate_nearest(rig["pauldron_s"], psx, psy, sgn * ps_deg, 0, eff_tdy + ps_dy)

    if abs(rot_mace) >= 0.5:
        mace = pat_mod.rotate_nearest(rig["mace_core"], mx, my, rot_mace, mace_dx, mace_dy + eff_tdy)
        mace = add_party8_limb_outline(mace, skip_center=(mx + mace_dx, my + mace_dy + eff_tdy - 2), skip_r=4.5)
    else:
        mace = pat_mod.shift_part(rig["mace"], mace_dx, mace_dy + eff_tdy)
        mace = add_party8_limb_outline(mace, skip_center=(mx + mace_dx, my + mace_dy + eff_tdy - 2), skip_r=4.5)

    # Solid armored deltoid/shoulder socket ball bridging raised bicep cleanly beneath the fortress pauldron!
    shoulder_cap = np.zeros_like(rig["full"])
    if raise_deg >= 45 or raise_deg <= -45:
        sc_im = Image.fromarray(shoulder_cap, "RGBA")
        scd = ImageDraw.Draw(sc_im)
        jx = mx + mace_dx
        jy = my + mace_dy + eff_tdy - (1 if raise_deg >= 75 else 0)
        scd.ellipse([jx - 5, jy - 4, jx + 5, jy + 5], fill=C_SLATE_DK, outline=C_OUT)
        scd.ellipse([jx - 4, jy - 3, jx + 4, jy + 4], fill=C_SLATE_MD)
        scd.ellipse([jx - 2, jy - 2, jx + 2, jy + 2], fill=C_PEARL_MD)
        shoulder_cap = np.array(sc_im)

    if abs(pm_deg) >= 0.5:
        pauldron_m = add_party8_limb_outline(pauldron_m, skip_center=(pmx + pm_dx + (2 if is_f else -2), pmy + eff_tdy + pm_dy), skip_r=3.5)
    if abs(ps_deg) >= 0.5:
        pauldron_s = add_party8_limb_outline(pauldron_s, skip_center=(psx + (-2 if is_f else 2), psy + eff_tdy + ps_dy), skip_r=3.5)

    shld = pat_mod.rotate_nearest(rig["shield"], sx, sy, sgn * shld_deg, shld_dx, shld_dy + eff_tdy)

    if core_glow is not None and glow_amt > 0:
        torso = pat_mod.tint_glow(torso, core_glow, glow_amt)
        pauldron_m = pat_mod.tint_glow(pauldron_m, core_glow, glow_amt)
        pauldron_s = pat_mod.tint_glow(pauldron_s, core_glow, glow_amt)
        shoulder_cap = pat_mod.tint_glow(shoulder_cap, core_glow, glow_amt)

    c = np.zeros_like(rig["full"])
    c = pat_mod.composite_over(c, legs)
    if is_f:
        if mace_over_shield:
            # Massive forward slam / horizontal cleave: mace sweeps IN FRONT of torso & shield!
            c = pat_mod.composite_over(c, torso)
            c = pat_mod.composite_over(c, pauldron_s)
            c = pat_mod.composite_over(c, shld)
            c = pat_mod.composite_over(c, shoulder_cap)
            c = pat_mod.composite_over(c, mace)
            c = pat_mod.composite_over(c, pauldron_m)
        elif raise_deg < 0:
            c = pat_mod.composite_over(c, torso)
            c = pat_mod.composite_over(c, pauldron_s)
            c = pat_mod.composite_over(c, shoulder_cap)
            c = pat_mod.composite_over(c, mace)
            c = pat_mod.composite_over(c, pauldron_m)
            c = pat_mod.composite_over(c, shld)
        else:
            # Overhead / backswing raise: arm emerges cleanly from armored deltoid tucked under pauldron!
            c = pat_mod.composite_over(c, mace)
            c = pat_mod.composite_over(c, shoulder_cap)
            c = pat_mod.composite_over(c, torso)
            c = pat_mod.composite_over(c, pauldron_m)
            c = pat_mod.composite_over(c, pauldron_s)
            c = pat_mod.composite_over(c, shld)
    else:
        c = pat_mod.composite_over(c, shld)
        c = pat_mod.composite_over(c, mace)
        c = pat_mod.composite_over(c, shoulder_cap)
        c = pat_mod.composite_over(c, torso)
        c = pat_mod.composite_over(c, pauldron_m)
        c = pat_mod.composite_over(c, pauldron_s)

    c = add_party8_outline(pat_mod.fill_1px_shear_cracks(pat_mod.remove_small_components(c, 12)))
    placed = pat_mod.place_on_pat(c, 48, 85, bpe.ATK_CANVAS, bpe.ATK_CENTER_X, bpe.ATK_FOOT_Y, body_dx, body_dy)
    return bpe.seal_outline(placed)


# ---------------------------------------------------------------------------
# 2. Extra Stained-Glass Faceted VFX Helpers (Crystals, Shards, Ground Cracks)
# ---------------------------------------------------------------------------
def draw_sg_ring(canvas, cx, cy, rx, ry, thick=2.6, primary="pri", theme=None, fade=False):
    bpe.draw_sg_arc(canvas, cx, cy, rx, ry, 0, 360, thick=thick, primary=primary, add_rim=True, fade=fade, theme=theme)


def draw_sg_shard(canvas, cx, cy, r=5, theme=None):
    """Crisp faceted stained-glass stone/crystal boulder with #211b2b 1px outline."""
    th = theme or TH_BOSS_MAGMA_STONE
    im = Image.fromarray(canvas, "RGBA")
    d = ImageDraw.Draw(im)
    pts = [
        (cx - r, cy - 1),
        (cx - r // 2, cy - r),
        (cx + r // 2, cy - r + 1),
        (cx + r, cy),
        (cx + r // 2, cy + r - 1),
        (cx - r // 2, cy + r),
    ]
    d.polygon(pts, fill=tuple(int(v) for v in C_SLATE_DK), outline=C_OUT)
    hi = [(cx - r + 2, cy - 1), (cx - r // 2 + 1, cy - r + 2), (cx + r // 2 - 1, cy - 1), (cx - 1, cy + 1)]
    d.polygon(hi, fill=tuple(int(v) for v in th["pri"]))
    d.point((cx - 1, cy - r // 2), fill=tuple(int(v) for v in th["core"]))
    canvas[:] = np.array(im)


def draw_sg_spike(canvas, cx, gy, h=14, half_w=4, theme=None):
    """Faceted crystalline earth spike erupting upward from ground y=gy."""
    th = theme or TH_BOSS_MAGMA_STONE
    im = Image.fromarray(canvas, "RGBA")
    d = ImageDraw.Draw(im)
    d.polygon([(cx - half_w, gy), (cx, gy - h), (cx + half_w, gy)], fill=tuple(int(v) for v in th["sec"]), outline=C_OUT)
    d.polygon([(cx - half_w + 1, gy - 1), (cx, gy - h + 2), (cx, gy - 1)], fill=tuple(int(v) for v in th["pri"]))
    d.line([(cx, gy - h + 2), (cx, gy - max(3, h // 2))], fill=tuple(int(v) for v in th["core"]), width=1)
    canvas[:] = np.array(im)


# ---------------------------------------------------------------------------
# 3. ALL 9 Official Stage 1 Normal Patterns (Dual-Layer: Body + Stained-Glass VFX)
# ---------------------------------------------------------------------------
def build_all_9_patterns(rig_fr: dict, rig_br: dict) -> list[dict]:
    PX, PY = bpe.ATK_CENTER_X, bpe.ATK_FOOT_Y
    SZ = bpe.ATK_CANVAS

    def blank():
        return np.zeros((SZ, SZ, 4), dtype=np.uint8)

    # 1. 침입자 징벌 (Punishment, 10F) — Smooth overhead coil -> violent forward-right slam -> heavy recovery!
    def p_punishment(rig):
        is_f = rig["is_front"]
        if is_f:
            # (bdx, bdy, tdy, rot_mace, mdx, mdy, sd, sdx, sdy, over_shld)
            specs = [
                ( 0, 0,  0,  +34,  0, -1,  -3,  0, -1, False),  # F0: lift start
                (-1, 0, -1,  +74,  1, -2,  -6,  0, -2, False),  # F1: mid raise
                (-2, 0, -2, +106,  2, -3,  -9, -1, -2, False),  # F2: high raise (target ring)
                (-2, 0, -2, +120,  2, -3, -11, -1, -2, False),  # F3: peak overhead tension
                ( 4, 0,  3,  -72,  4,  3, -10, -2,  1, True),   # F4: VIOLENT FORWARD-RIGHT SLAM★
                ( 3, 0,  4,  -76,  4,  3,  -8, -2,  2, True),   # F5: heavy shockwave follow
                ( 2, 0,  3,  -58,  3,  2,  -6, -1,  2, True),   # F6: aftershock fade
                ( 1, 0,  2,  -34,  2,  1,  -4,  0,  1, False),  # F7: lift 1
                ( 0, 0,  1,  -14,  1,  0,  -2,  0,  0, False),  # F8: lift 2
                ( 0, 0,  0,    0,  0,  0,   0,  0,  0, False),  # F9: ready
            ]
        else:
            specs = [
                ( 0, 0,  0,  -34,  0, -1,  -3,  0, -1, False),
                (-1, 0, -1,  -74, -1, -2,  -6,  0, -2, False),
                (-2, 0, -2, -108, -2, -3,  -9,  1, -2, False),
                (-2, 0, -2, -122, -2, -3, -11,  1, -2, False),
                ( 2, 0,  3,  -20,  2,  3,  +6,  2,  2, False),
                ( 1, 0,  4,  -16,  2,  3,  +4,  2,  2, False),
                ( 1, 0,  3,  -13,  2,  2,  +3,  1,  1, False),
                ( 1, 0,  2,   -9,  1,  1,  +2,  0,  1, False),
                ( 0, 0,  1,   -4,  0,  0,  +1,  0,  0, False),
                ( 0, 0,  0,    0,  0,  0,   0,  0,  0, False),
            ]
        bodies, unders, overs = [], [], []
        s4 = specs[4]
        slam_x, _ = get_mace_xy(rig, s4[0], s4[1], s4[2], 0, s4[4], s4[5], use_tip=True, mace_rot_override=s4[3])
        ix = max(30, min(SZ - 30, slam_x))
        for fi, (bdx, bdy, tdy, r_mace, mdx, mdy, sd, sdx, sdy, ov_s) in enumerate(specs):
            body = render_card6_body(
                rig, bdx, bdy, tdy, 0, mdx, mdy, sd, sdx, sdy,
                mace_rot_override=r_mace, mace_over_shield=ov_s,
            )
            under, over = blank(), blank()
            if fi == 2:
                draw_sg_ring(under, ix, PY + 1, 13, 5, thick=1.8, primary="sec", theme=TH_BOSS_CRIMSON, fade=True)
            elif fi == 3:
                draw_sg_ring(under, ix, PY + 1, 17, 6, thick=2.4, primary="pri", theme=TH_BOSS_CRIMSON)
            elif fi == 4:
                draw_sg_ring(under, ix, PY + 1, 22, 8, thick=3.4, primary="pri", theme=TH_BOSS_CRIMSON)
                arc_cx = PX + (2 if is_f else 8)
                arc_rx = max(26, ix - arc_cx + 3)
                bpe.draw_sg_arc(
                    over, arc_cx, PY - 30, arc_rx, 44,
                    -110 if is_f else -98, 26,
                    thick=6.0, primary="pri", add_rim=True, theme=TH_BOSS_CRIMSON,
                )
            elif fi == 5:
                draw_sg_ring(under, ix, PY + 1, 26, 9, thick=2.8, primary="sec", theme=TH_BOSS_CRIMSON, fade=True)
                bpe.draw_sg_line(under, max(6, ix - 20), PY + 1, min(SZ - 7, ix + 20), PY + 1, half_w=1.6, primary="pri", theme=TH_BOSS_CRIMSON)
                arc_cx = PX + (2 if is_f else 9)
                arc_rx = max(26, ix - arc_cx + 2)
                bpe.draw_sg_arc(
                    over, arc_cx, PY - 28, arc_rx, 40,
                    -64, 26,
                    thick=3.8, primary="sec", add_rim=True, fade=True, theme=TH_BOSS_CRIMSON,
                )
            elif fi == 6:
                draw_sg_ring(under, ix, PY + 1, 29, 10, thick=1.8, primary="sec", theme=TH_BOSS_CRIMSON, fade=True)
                arc_cx = PX + (2 if is_f else 9)
                arc_rx = max(25, ix - arc_cx + 1)
                bpe.draw_sg_arc(
                    over, arc_cx, PY - 26, arc_rx, 36,
                    -22, 24,
                    thick=2.0, primary="sec", add_rim=False, fade=True, theme=TH_BOSS_CRIMSON,
                )
            bodies.append(body); unders.append(under); overs.append(over)
        return bodies, unders, overs

    # 2. 돌봉 휩쓸기 (Sweep, 10F) — Smooth wide coil -> sweeping 180° cleave -> gradual arc dissipation!
    def p_sweep(rig):
        is_f = rig["is_front"]
        if is_f:
            specs = [
                ( 0, 0, 0, +24,  0, -1,  -3,  0, 0, False),
                (-1, 0, 0, +46, -1, -1,  -6, -1, 0, False),
                (-1, 0, 1, +62,  0, -2,  -9, -2, 0, False),
                (-1, 0, 1, +68,  0, -2, -11, -2, 0, False),
                ( 5, 0, 2, -78,  4,  1, -12, -3, 1, True),
                ( 4, 0, 2, -64,  3,  1, -10, -2, 1, True),
                ( 3, 0, 2, -46,  3,  1,  -7, -2, 1, True),
                ( 2, 0, 1, -26,  2,  0,  -4, -1, 0, False),
                ( 1, 0, 0, -10,  1,  0,  -2,  0, 0, False),
                ( 0, 0, 0,   0,  0,  0,   0,  0, 0, False),
            ]
        else:
            specs = [
                ( 0, 0, 0, -24,  0, -1,  -3,  0, 0, False),
                (-1, 0, 0, -48, -1, -1,  -6, -1, 0, False),
                (-2, 0, 1, -64, -1, -2,  -9, -2, 0, False),
                (-2, 0, 1, -72, -1, -2, -11, -2, 0, False),
                ( 5, 0, 2, -18,  4,  1, +10,  3, 1, False),
                ( 4, 0, 2, -12,  3,  1,  +8,  2, 1, False),
                ( 3, 0, 2,  -8,  2,  1,  +5,  2, 1, False),
                ( 2, 0, 1,  -5,  1,  0,  +3,  1, 0, False),
                ( 1, 0, 0,  -2,  0,  0,  +1,  0, 0, False),
                ( 0, 0, 0,   0,  0,  0,   0,  0, 0, False),
            ]
        bodies, unders, overs = [], [], []
        for fi, (bdx, bdy, tdy, r_mace, mdx, mdy, sd, sdx, sdy, ov_s) in enumerate(specs):
            body = render_card6_body(
                rig, bdx, bdy, tdy, 0, mdx, mdy, sd, sdx, sdy,
                mace_rot_override=r_mace, mace_over_shield=ov_s,
            )
            under, over = blank(), blank()
            if fi == 4:
                draw_sg_ring(under, PX + 4, PY + 1, 46, 13, thick=2.6, primary="sec", theme=TH_BOSS_CRIMSON, fade=True)
                bpe.draw_sg_arc(over, PX + 4, PY - 22, 50, 21, -20, 174, thick=6.4, primary="pri", add_rim=True, theme=TH_BOSS_CRIMSON)
            elif fi == 5:
                draw_sg_ring(under, PX + 4, PY + 1, 50, 14, thick=1.8, primary="sec", theme=TH_BOSS_CRIMSON, fade=True)
                bpe.draw_sg_arc(over, PX + 5, PY - 21, 49, 20, 12, 172, thick=4.2, primary="sec", add_rim=True, fade=True, theme=TH_BOSS_CRIMSON)
            elif fi == 6:
                bpe.draw_sg_arc(over, PX + 5, PY - 20, 47, 18, 52, 168, thick=2.4, primary="sec", add_rim=False, fade=True, theme=TH_BOSS_CRIMSON)
            bodies.append(body); unders.append(under); overs.append(over)
        return bodies, unders, overs

    # 3. 석편 낙하 (FallingStone, 12F) — Raise arm -> HOLD through F6 wait -> Ground Zone appears (F7) -> Fall/Impact (F8-F9★) -> Lower arm AFTER landing (F10-F11)!
    def p_falling_stone(rig):
        is_f = rig["is_front"]
        sgn = 1.0 if is_f else -1.0
        ds = 1 if is_f else -1
        specs = [
            (0, 0,  0,  +48, ds,     -1,  -4, 0, -1),  # F0: lift arm
            (0, 0, -1,  +98, 2 * ds, -2,  -7, 0, -2),  # F1: raise arm
            (0, 0, -2, +124, 2 * ds, -3, -10, 0, -3),  # F2: high overhead
            (0, 0, -2, +128, 2 * ds, -3, -10, 0, -3),  # F3: HOLD 1 (summon aura begins)
            (0, 0, -2, +128, 2 * ds, -3, -10, 0, -3),  # F4: HOLD 2 (summon ring builds)
            (0, 0, -2, +128, 2 * ds, -3, -10, 0, -3),  # F5: HOLD 3 (charging sky)
            (0, 0, -2, +128, 2 * ds, -3, -10, 0, -3),  # F6: WAIT (extra pause before drop zones appear!)
            (0, 0, -2, +128, 2 * ds, -3, -10, 0, -3),  # F7: ZONE (crimson landing telegraph rings appear!)
            (0, 0, -2, +126, 2 * ds, -3,  -9, 0, -3),  # F8: FALL (boulders plunge toward zones while arm stays up!)
            (0, 0, -1, +124, 2 * ds, -3,  -8, 0, -2),  # F9: IMPACT★ (boulders hit ground while arm stays up!)
            (0, 0,  1,  +56, ds,     -1,  +2, 0,  1),  # F10: LOWER (boulders landed -> NOW lower arm!)
            (0, 0,  0,    0, 0,       0,   0, 0,  0),  # F11: READY
        ]
        drop_pts = [(22, PY - 5, 6), (106, PY - 6, 7), (92, PY + 2, 5)]
        bodies, unders, overs = [], [], []
        for fi, (bdx, bdy, tdy, md, mdx, mdy, sd, sdx, sdy) in enumerate(specs):
            r_mace = sgn * md
            body = render_card6_body(
                rig, bdx, bdy, tdy, 0, mdx, mdy, sd, sdx, sdy,
                mace_rot_override=r_mace,
            )
            under, over = blank(), blank()
            if fi == 4:
                draw_sg_ring(under, PX, PY + 1, 28, 9, thick=1.8, primary="sec", theme=TH_BOSS_MAGMA_STONE, fade=True)
            elif fi == 5:
                draw_sg_ring(under, PX, PY + 1, 34, 11, thick=2.2, primary="pri", theme=TH_BOSS_MAGMA_STONE)
            elif fi == 6:
                # F6 Hold Wait: boss summon circle glows steadily, waiting a beat BEFORE drop zones appear!
                draw_sg_ring(under, PX, PY + 1, 38, 12, thick=2.6, primary="pri", theme=TH_BOSS_MAGMA_STONE)
            elif fi == 7:
                # F7 Zone: crimson drop-zone telegraph rings (장판범위) appear clearly on ground!
                draw_sg_ring(under, PX, PY + 1, 40, 13, thick=2.0, primary="sec", theme=TH_BOSS_MAGMA_STONE, fade=True)
                for bx, by, br in drop_pts:
                    draw_sg_ring(under, bx, by + br, br + 7, 4, thick=2.2, primary="pri", theme=TH_BOSS_CRIMSON)
            elif fi == 8:
                # F8 Fall: boulders streak down onto the 3 active crimson drop zones (arm still held high!)
                for bx, by, br in drop_pts:
                    draw_sg_ring(under, bx, by + br, br + 7, 4, thick=2.2, primary="pri", theme=TH_BOSS_CRIMSON)
                for bx, by, br in [(22, 46, 6), (106, 42, 7), (92, 54, 5), (36, 30, 4)]:
                    bpe.draw_sg_line(over, bx, max(4, by - 22), bx, by - br, half_w=1.5, primary="pri", add_rim=True, theme=TH_BOSS_MAGMA_STONE)
                    draw_sg_shard(over, bx, by, br, theme=TH_BOSS_MAGMA_STONE)
            elif fi == 9:
                # F9 IMPACT★: all boulders crash onto the plaza while arm stays raised!
                for bx, by, br in drop_pts:
                    draw_sg_ring(under, bx, by + br, br + 10, 5, thick=2.6, primary="pri", theme=TH_BOSS_MAGMA_STONE)
                    draw_sg_shard(over, bx, by, br, theme=TH_BOSS_MAGMA_STONE)
            elif fi == 10:
                # F10 Lower: stones settled & fading as boss lowers arm!
                for bx, by, br in drop_pts:
                    draw_sg_ring(under, bx, by + br, br + 12, 5, thick=1.5, primary="sec", theme=TH_BOSS_MAGMA_STONE, fade=True)
                    draw_sg_shard(over, bx, by + 1, max(4, br - 1), theme=TH_BOSS_MAGMA_STONE)
            bodies.append(body); unders.append(under); overs.append(over)
        return bodies, unders, overs

    # 4. 광장 내려찍기 (PlazaSlam, 10F) — Smooth parabolic leap (F1-F3) -> meteor slam -> 3-stage 8m shockwave!
    def p_plaza_slam(rig):
        is_f = rig["is_front"]
        if is_f:
            specs = [
                (0,   0,  3,  +38,  0, -1,  -6,  0, -2, False),  # F0: crouch coil
                (0, -10, -1,  +86,  1, -2, -10,  0, -2, False),  # F1: ascent
                (0, -18, -2, +122,  2, -3, -12,  0, -3, False),  # F2: AIR APEX
                (0,  -8,  1,  +14,  2,  0,  -6, -1,  0, False),  # F3: meteor dive
                (0,   2,  5,  -68,  4,  3,  -8, -2,  2, True),   # F4: METEOR SLAM★
                (0,   2,  4,  -72,  4,  3,  -6, -2,  2, True),   # F5: 8m wave 1
                (0,   1,  3,  -52,  3,  2,  -4, -1,  2, True),   # F6: 8m wave 2
                (0,   0,  2,  -28,  2,  1,  -2,  0,  1, False),  # F7: stand 1
                (0,   0,  1,  -10,  1,  0,  -1,  0,  0, False),  # F8: stand 2
                (0,   0,  0,    0,  0,  0,   0,  0,  0, False),  # F9: ready
            ]
        else:
            specs = [
                (0,   0,  3,  -38,  0, -1,  -6,  0, -2, False),
                (0, -10, -1,  -86, -1, -2, -10,  0, -2, False),
                (0, -18, -2, -122, -2, -3, -12,  0, -3, False),
                (0,  -8,  1,  -58,  1,  0,  -4,  0,  0, False),
                (0,   2,  5,  -22,  4,  3,  +8,  0,  2, False),
                (0,   2,  4,  -18,  4,  3,  +6,  0,  2, False),
                (0,   1,  3,  -14,  3,  2,  +4,  0,  2, False),
                (0,   0,  2,   -8,  1,  1,  +2,  0,  1, False),
                (0,   0,  1,   -3,  0,  0,  +1,  0,  0, False),
                (0,   0,  0,    0,  0,  0,   0,  0,  0, False),
            ]
        bodies, unders, overs = [], [], []
        for fi, (bdx, bdy, tdy, r_mace, mdx, mdy, sd, sdx, sdy, ov_s) in enumerate(specs):
            body = render_card6_body(
                rig, bdx, bdy, tdy, 0, mdx, mdy, sd, sdx, sdy,
                mace_rot_override=r_mace, mace_over_shield=ov_s,
            )
            under, over = blank(), blank()
            if fi == 1:
                bpe.draw_sg_line(under, PX - 18, PY - 2, PX - 18, PY - 28, half_w=1.4, primary="pri", theme=TH_BOSS_MAGMA_STONE)
                bpe.draw_sg_line(under, PX + 18, PY - 2, PX + 18, PY - 28, half_w=1.4, primary="pri", theme=TH_BOSS_MAGMA_STONE)
            elif fi == 2:
                bpe.draw_sg_line(under, PX - 22, PY - 8, PX - 22, PY - 40, half_w=1.2, primary="sec", theme=TH_BOSS_MAGMA_STONE)
                bpe.draw_sg_line(under, PX + 22, PY - 8, PX + 22, PY - 40, half_w=1.2, primary="sec", theme=TH_BOSS_MAGMA_STONE)
            elif fi == 3:
                bpe.draw_sg_line(over, PX - 24, PY - 42, PX - 24, PY - 12, half_w=1.5, primary="pri", theme=TH_BOSS_CRIMSON)
                bpe.draw_sg_line(over, PX + 24, PY - 42, PX + 24, PY - 12, half_w=1.5, primary="pri", theme=TH_BOSS_CRIMSON)
            elif fi == 4:
                draw_sg_ring(under, PX, PY + 1, 38, 13, thick=3.8, primary="pri", theme=TH_BOSS_CRIMSON)
                draw_sg_ring(under, PX, PY + 1, 20, 7, thick=2.4, primary="pri", theme=TH_BOSS_MAGMA_STONE)
                for rx, ry in [(30, PY - 12), (98, PY - 14), (44, PY - 22), (84, PY - 20)]:
                    draw_sg_shard(over, rx, ry, 4, theme=TH_BOSS_MAGMA_STONE)
            elif fi == 5:
                draw_sg_ring(under, PX, PY + 1, 50, 16, thick=3.4, primary="sec", theme=TH_BOSS_CRIMSON)
                draw_sg_ring(under, PX, PY + 1, 32, 10, thick=2.2, primary="pri", theme=TH_BOSS_MAGMA_STONE, fade=True)
                for rx, ry in [(20, PY - 18), (108, PY - 20), (36, PY - 30), (92, PY - 26)]:
                    draw_sg_shard(over, rx, ry, 4, theme=TH_BOSS_MAGMA_STONE)
            elif fi == 6:
                draw_sg_ring(under, PX, PY + 1, 58, 18, thick=2.0, primary="sec", theme=TH_BOSS_CRIMSON, fade=True)
            bodies.append(body); unders.append(under); overs.append(over)
        return bodies, unders, overs

    # 5. 성문 쇄도 (GateCharge, 10F) — Clear counter window -> accelerating crimson shield-ram -> heavy skid!
    def p_gate_charge(rig):
        is_f = rig["is_front"]
        specs = [
            (-3,  0, 1, -12, -1, 1, -4,  2 if is_f else -1, -1),
            (-5,  0, 2, -20, -2, 2, -7,  3 if is_f else -2, -2),
            (-6,  0, 3, -24, -2, 2, -8,  4 if is_f else -3, -3),
            ( 4, -1, 3, -28, -2, 2, +2,  5 if is_f else -2, -2),
            (10, -1, 3, -30, -2, 2, +6,  6 if is_f else -1, -1),
            (15,  0, 3, -32, -2, 2, +8,  6 if is_f else  0,  0),
            (11,  0, 3, -22, -2, 2, +6,  5 if is_f else  0,  1),
            ( 6,  0, 2, -12, -1, 1, +4,  3 if is_f else  0,  1),
            ( 2,  0, 1,  -5,  0, 0, +1,  1 if is_f else  0,  0),
            ( 0,  0, 0,   0,  0, 0,  0,  0,                  0),
        ]
        bodies, unders, overs = [], [], []
        for fi, (bdx, bdy, tdy, md, mdx, mdy, sd, sdx, sdy) in enumerate(specs):
            body = render_card6_body(
                rig, bdx, bdy, tdy, md, mdx, mdy, sd, sdx, sdy,
            )
            under, over = blank(), blank()
            if fi == 1:
                draw_sg_ring(under, PX + bdx, PY + 1, 24, 8, thick=2.0, primary="sec", theme=TH_BOSS_AMBER_WARN, fade=True)
            elif fi == 2:
                draw_sg_ring(under, PX + bdx, PY + 1, 31, 10, thick=2.8, primary="pri", theme=TH_BOSS_AMBER_WARN)
            elif fi in (3, 4, 5, 6):
                spd_len = 36 if fi == 3 else (52 if fi in (4, 5) else 32)
                for idx_l, ly in enumerate((PY - 46, PY - 30, PY - 16, PY - 4)):
                    x_tail = max(4, PX + bdx - spd_len)
                    x_head = max(4, PX + bdx - 16)
                    if x_head > x_tail + 4:
                        bpe.draw_sg_line(
                            under, x_tail, ly, x_head, ly,
                            half_w=(2.0 if idx_l % 2 == 0 else 1.4) * (0.75 if fi == 6 else 1.0),
                            primary="pri" if idx_l % 2 == 0 else "sec", add_rim=(fi != 6), theme=TH_BOSS_CRIMSON,
                        )
                if fi in (3, 4, 5):
                    bpe.draw_sg_arc(
                        over, PX + bdx + 18, PY - 28, 16, 26,
                        -65, 65,
                        thick=3.2 if fi == 3 else (4.2 if fi == 4 else 5.0),
                        primary="pri", add_rim=True, theme=TH_BOSS_CRIMSON,
                    )
            bodies.append(body); unders.append(under); overs.append(over)
        return bodies, unders, overs

    # 6. 방패 공명 (Resonance, 10F) — Smooth shield plant -> 4-stage concentric amber warning waves!
    def p_resonance(rig):
        is_f = rig["is_front"]
        sh_side = 1 if is_f else -1
        specs = [
            (0, 0, 0,  +6, 0, 0, -5, 1 * sh_side, -1),
            (0, 0, 0, +10, 0, 0, -8, 2 * sh_side, -2),
            (0, 0, 2,  +6, 0, 1, +1, 4 * sh_side,  2),
            (0, 0, 2,  +5, 0, 1, +2, 4 * sh_side,  4),
            (0, 0, 2,  +5, 0, 1, +2, 4 * sh_side,  4),
            (0, 0, 1,  +5, 0, 1, +2, 4 * sh_side,  4),
            (0, 0, 1,  +4, 0, 1, +1, 3 * sh_side,  3),
            (0, 0, 1,  +3, 0, 0,  0, 2 * sh_side,  2),
            (0, 0, 0,  +2, 0, 0,  0, 1 * sh_side,  1),
            (0, 0, 0,   0, 0, 0,  0, 0,            0),
        ]
        bodies, unders, overs = [], [], []
        for fi, (bdx, bdy, tdy, md, mdx, mdy, sd, sdx, sdy) in enumerate(specs):
            body = render_card6_body(
                rig, bdx, bdy, tdy, md, mdx, mdy, sd, sdx, sdy,
            )
            under, over = blank(), blank()
            if fi == 3:
                draw_sg_ring(under, PX, PY + 1, 18, 6, thick=2.2, primary="sec", theme=TH_BOSS_AMBER_WARN)
            elif fi in (4, 5, 6, 7):
                r1 = 26 + (fi - 4) * 10
                draw_sg_ring(under, PX, PY + 1, r1, max(7, r1 // 3), thick=3.2 if fi == 4 else (2.6 if fi <= 6 else 1.8), primary="pri", theme=TH_BOSS_AMBER_WARN, fade=(fi == 7))
                if fi in (5, 6):
                    r2 = r1 - 16
                    draw_sg_ring(under, PX, PY + 1, r2, max(5, r2 // 3), thick=2.2, primary="sec", theme=TH_BOSS_AMBER_WARN)
            if fi in (4, 5):
                sx = PX + sh_side * 24
                bpe.draw_sg_line(over, sx, PY - 12, sx, PY - 56, half_w=1.8 if fi == 4 else 1.2, primary="sec", theme=TH_BOSS_AMBER_WARN)
            bodies.append(body); unders.append(under); overs.append(over)
        return bodies, unders, overs

    # 7. 방패 충격파 (ShieldPush, 10F) — Smooth shield draw/charge -> Cross (+) amethyst wave surge -> settle!
    def p_shield_push(rig):
        is_f = rig["is_front"]
        sh_side = 1 if is_f else -1
        specs = [
            (-1, 0, 0,  -4, 0, 0,  -5, -1 * sh_side, -1),
            (-2, 0, 1,  -8, 0, 0,  -9, -2 * sh_side, -2),
            (-3, 0, 2, -12, 0, 0, -12, -3 * sh_side, -3),
            ( 2, 0, 2, -15, 0, 1,  +2,  2 * sh_side, -1),
            ( 5, 0, 2, -18, 0, 1,  +8,  5 * sh_side,  0),
            ( 5, 0, 2, -16, 0, 1,  +7,  5 * sh_side,  1),
            ( 3, 0, 2, -12, 0, 1,  +5,  3 * sh_side,  1),
            ( 2, 0, 1,  -8, 0, 0,  +3,  2 * sh_side,  0),
            ( 1, 0, 0,  -4, 0, 0,  +1,  1 * sh_side,  0),
            ( 0, 0, 0,   0, 0, 0,   0,  0,            0),
        ]
        bodies, unders, overs = [], [], []
        for fi, (bdx, bdy, tdy, md, mdx, mdy, sd, sdx, sdy) in enumerate(specs):
            body = render_card6_body(
                rig, bdx, bdy, tdy, md, mdx, mdy, sd, sdx, sdy,
            )
            under, over = blank(), blank()
            if fi == 3:
                bpe.draw_sg_arc(over, PX + bdx + 18, PY - 26, 12, 20, -60, 60, thick=2.8, primary="sec", add_rim=True, theme=TH_BOSS_OBSIDIAN_VIOLET)
            elif fi in (4, 5, 6):
                arm = 44 if fi == 4 else (56 if fi == 5 else 58)
                hw = 3.4 if fi == 4 else (2.4 if fi == 5 else 1.5)
                cx, cy = PX + bdx, PY + 1
                bpe.draw_sg_line(under, max(4, cx - arm), cy, min(SZ - 5, cx + arm), cy, half_w=hw, primary="pri", add_rim=(fi != 6), theme=TH_BOSS_OBSIDIAN_VIOLET)
                bpe.draw_sg_line(under, cx, cy - arm // 3, cx, min(SZ - 5, cy + arm // 3), half_w=hw * 0.85, primary="sec", add_rim=(fi != 6), theme=TH_BOSS_OBSIDIAN_VIOLET)
                if fi == 4:
                    bpe.draw_sg_arc(over, PX + bdx + 22, PY - 26, 14, 24, -70, 70, thick=4.4, primary="pri", add_rim=True, theme=TH_BOSS_OBSIDIAN_VIOLET)
                elif fi == 5:
                    bpe.draw_sg_arc(over, PX + bdx + 25, PY - 26, 16, 26, -65, 65, thick=2.4, primary="sec", add_rim=False, fade=True, theme=TH_BOSS_OBSIDIAN_VIOLET)
            bodies.append(body); unders.append(under); overs.append(over)
        return bodies, unders, overs

    # 8. 돌봉 직선 파쇄 (LineFracture, 10F) — Aim lock laser -> downswing -> cascading magma spikes!
    def p_line_fracture(rig):
        is_f = rig["is_front"]
        if is_f:
            specs = [
                (-1, 0,  0,  +36,  0, -1, -2,  0,  0, False),
                (-1, 0, -1,  +80,  1, -2, -5,  0, -1, False),
                (-2, 0, -2, +114,  2, -3, -8, -1, -2, False),
                ( 1, 0,  1,  -14,  2,  0, -6, -1,  0, True),
                ( 4, 0,  3,  -72,  4,  3, -8, -2,  1, True),
                ( 3, 0,  3,  -74,  4,  3, -6, -2,  2, True),
                ( 2, 0,  2,  -56,  3,  2, -4, -1,  1, True),
                ( 1, 0,  1,  -32,  2,  1, -2,  0,  1, False),
                ( 0, 0,  0,  -12,  1,  0, -1,  0,  0, False),
                ( 0, 0,  0,    0,  0,  0,  0,  0,  0, False),
            ]
        else:
            specs = [
                (-1, 0,  0,  -36,  0, -1, -2,  0,  0, False),
                (-1, 0, -1,  -80, -1, -2, -5,  0, -1, False),
                (-2, 0, -2, -114, -2, -3, -8,  1, -2, False),
                ( 1, 0,  1,  -56,  2,  0, +2,  1,  0, False),
                ( 4, 0,  3,  -22,  4,  3, +6,  2,  2, False),
                ( 3, 0,  3,  -18,  4,  3, +4,  1,  2, False),
                ( 2, 0,  2,  -14,  3,  2, +3,  1,  1, False),
                ( 1, 0,  1,   -8,  2,  1, +2,  0,  1, False),
                ( 0, 0,  0,   -4,  1,  0, +1,  0,  0, False),
                ( 0, 0,  0,    0,  0,  0,  0,  0,  0, False),
            ]
        bodies, unders, overs = [], [], []
        for fi, (bdx, bdy, tdy, r_mace, mdx, mdy, sd, sdx, sdy, ov_s) in enumerate(specs):
            body = render_card6_body(
                rig, bdx, bdy, tdy, 0, mdx, mdy, sd, sdx, sdy,
                mace_rot_override=r_mace, mace_over_shield=ov_s,
            )
            under, over = blank(), blank()
            if fi == 1:
                bpe.draw_sg_line(under, PX, PY + 1, min(SZ - 5, PX + 46), PY + 1, half_w=1.2, primary="sec", add_rim=True, theme=TH_BOSS_CRIMSON)
            elif fi == 2:
                bpe.draw_sg_line(under, PX, PY + 1, min(SZ - 5, PX + 58), PY + 1, half_w=2.0, primary="pri", add_rim=True, theme=TH_BOSS_CRIMSON)
            elif fi in (4, 5, 6):
                x0 = PX + 12
                x1 = min(SZ - 5, PX + (46 if fi == 4 else 60))
                bpe.draw_sg_line(under, x0, PY + 1, x1, PY + 1, half_w=3.0 if fi == 4 else (2.4 if fi == 5 else 1.4), primary="pri", add_rim=(fi != 6), theme=TH_BOSS_MAGMA_STONE)
                for step, sh in ((22, 12), (36, 16), (50, 13)):
                    if fi == 4 and step > 36:
                        continue
                    eff_h = sh if fi <= 5 else max(6, sh // 2)
                    sx = min(SZ - 7, PX + step)
                    draw_sg_spike(over, sx, PY + 2, h=eff_h, half_w=4, theme=TH_BOSS_MAGMA_STONE)
            bodies.append(body); unders.append(under); overs.append(over)
        return bodies, unders, overs

    # 9. 수호핵 과부하 / 그로기 (Overload / Groggy, 10F) — Pulsing overload -> break ring -> smooth orbiting groggy kneel!
    def p_overload_groggy(rig):
        specs = [
            ( 0, 0, -1, +16, 0, -1,  -6, -1, -1, False, (186, 76, 255),  0.12),
            ( 0, 0, -1, +28, 0, -2, -10, -2, -2, False, (186, 76, 255),  0.18),
            ( 0, 0, -2, +38, 0, -3, -14, -3, -3, False, (255, 64, 96),   0.26),
            (-3, 0,  2, -18, 0,  2,  +8,  2,  2, False, (255, 226, 232), 0.34),
            (-1, 0,  4, -20, 0,  2, +10,  2,  3, True,  None,            0.0),
            ( 0, 0,  4, -22, 0,  2, +12,  2,  3, True,  None,            0.0),
            ( 0, 0,  5, -24, 0,  2, +14,  2,  3, True,  None,            0.0),
            ( 0, 0,  4, -22, 0,  2, +12,  2,  3, True,  None,            0.0),
            ( 0, 0,  2,  -8, 0,  1,  +4,  0,  2, False, None,            0.0),
            ( 0, 0,  0,   0, 0,  0,   0,  0,  0, False, None,            0.0),
        ]
        bodies, unders, overs = [], [], []
        for fi, (bdx, bdy, tdy, md, mdx, mdy, sd, sdx, sdy, kneel, cg, ga) in enumerate(specs):
            body = render_card6_body(
                rig, bdx, bdy, tdy, md, mdx, mdy, sd, sdx, sdy,
                kneel=kneel,
            )
            under, over = blank(), blank()
            if fi in (0, 1, 2):
                draw_sg_ring(under, PX, PY + 1, 26 + fi * 8, 9 + fi * 2, thick=2.2 + fi * 0.3, primary="pri" if fi < 2 else "sec", theme=TH_BOSS_OBSIDIAN_VIOLET)
            elif fi == 3:
                draw_sg_ring(under, PX, PY - 22, 36, 36, thick=3.6, primary="sec", theme=TH_BOSS_OBSIDIAN_VIOLET)
            elif fi in (4, 5, 6, 7):
                ang0 = (fi - 4) * 0.78
                for k in range(3):
                    a = ang0 + k * 2.094
                    sx = int(PX + math.cos(a) * 17)
                    sy = int(PY - 58 + math.sin(a) * 4)
                    bpe.draw_star_glint(over, sx, sy, radius=4, theme=TH_BOSS_AMBER_WARN)
            bodies.append(body); unders.append(under); overs.append(over)
        return bodies, unders, overs

    defs = [
        {
            "slug": "01_punishment", "key": "1", "ko": "침입자 징벌", "en": "Punishment",
            "fps": 13.0, "hit_frame": 4, "air_frames": [],
            "phases": ["F0 Lift", "F1 Raise", "F2 High", "F3 Peak", "F4 SLAM★", "F5 Shock", "F6 Fade", "F7 Pull1", "F8 Pull2", "F9 Ready"],
            "fn": p_punishment,
        },
        {
            "slug": "02_sweep", "key": "2", "ko": "돌봉 휩쓸기", "en": "Sweep",
            "fps": 13.5, "hit_frame": 4, "air_frames": [],
            "phases": ["F0 Coil", "F1 Wind", "F2 Wide", "F3 Peak", "F4 CLEAVE★", "F5 Follow", "F6 Trail", "F7 Pull1", "F8 Pull2", "F9 Ready"],
            "fn": p_sweep,
        },
        {
            "slug": "03_falling_stone", "key": "3", "ko": "석편 낙하", "en": "FallingStone",
            "fps": 12.5, "hit_frame": 9, "air_frames": [],
            "phases": ["F0 Lift", "F1 Raise", "F2 High", "F3 Hold1", "F4 Hold2", "F5 Hold3", "F6 Wait", "F7 Zone", "F8 Fall", "F9 IMPACT★", "F10 Lower", "F11 Ready"],
            "fn": p_falling_stone,
        },
        {
            "slug": "04_plaza_slam", "key": "4", "ko": "광장 내려찍기", "en": "PlazaSlam",
            "fps": 13.0, "hit_frame": 4, "air_frames": [1, 2, 3],
            "phases": ["F0 Coil", "F1 Jump", "F2 APEX", "F3 Dive", "F4 METEOR★", "F5 Wave1", "F6 Wave2", "F7 Rise1", "F8 Rise2", "F9 Ready"],
            "fn": p_plaza_slam,
        },
        {
            "slug": "05_gate_charge", "key": "5", "ko": "성문 쇄도", "en": "GateCharge",
            "fps": 14.0, "hit_frame": 5, "air_frames": [],
            "phases": ["F0 Brace", "F1 Warn", "F2 COUNTER★", "F3 Dash", "F4 Charge", "F5 RAM★", "F6 Skid1", "F7 Skid2", "F8 Halt", "F9 Ready"],
            "fn": p_gate_charge,
        },
        {
            "slug": "06_resonance", "key": "6", "ko": "방패 공명", "en": "Resonance",
            "fps": 12.0, "hit_frame": 4, "air_frames": [],
            "phases": ["F0 Lift", "F1 Aim", "F2 Plant", "F3 Glow", "F4 PULSE1★", "F5 Pulse2", "F6 Pulse3", "F7 Fade", "F8 Rise", "F9 Ready"],
            "fn": p_resonance,
        },
        {
            "slug": "07_shield_push", "key": "7", "ko": "방패 충격파", "en": "ShieldPush",
            "fps": 13.0, "hit_frame": 4, "air_frames": [],
            "phases": ["F0 Draw", "F1 Coil", "F2 Charge", "F3 Bash", "F4 CROSS+★", "F5 Surge", "F6 Fade", "F7 Back1", "F8 Back2", "F9 Ready"],
            "fn": p_shield_push,
        },
        {
            "slug": "08_line_fracture", "key": "8", "ko": "돌봉 직선 파쇄", "en": "LineFracture",
            "fps": 13.0, "hit_frame": 4, "air_frames": [],
            "phases": ["F0 Aim", "F1 Line", "F2 Lock", "F3 Drop", "F4 FRACTURE★", "F5 Spikes", "F6 Fade", "F7 Lift1", "F8 Lift2", "F9 Ready"],
            "fn": p_line_fracture,
        },
        {
            "slug": "09_overload_groggy", "key": "9", "ko": "수호핵 과부하", "en": "OverloadGroggy",
            "fps": 11.0, "hit_frame": 3, "air_frames": [],
            "phases": ["F0 Pulse1", "F1 Pulse2", "F2 Peak", "F3 BREAK★", "F4 Kneel", "F5 Groggy1", "F6 Groggy2", "F7 Groggy3", "F8 Rise", "F9 Ready"],
            "fn": p_overload_groggy,
        },
    ]

    def mk_4dir(fr_arrs, br_arrs):
        fr_im = [Image.fromarray(a, "RGBA") for a in fr_arrs]
        br_im = [Image.fromarray(a, "RGBA") for a in br_arrs]
        return {
            "front_right": fr_im,
            "front_left":  [ImageOps.mirror(x) for x in fr_im],
            "back_right":  br_im,
            "back_left":   [ImageOps.mirror(x) for x in br_im],
        }

    results = []
    for d in defs:
        fr_b, fr_u, fr_o = d["fn"](rig_fr)
        br_b, br_u, br_o = d["fn"](rig_br)
        fr_vonly = [bpe.composite_layers(u, blank(), o) for u, o in zip(fr_u, fr_o)]
        br_vonly = [bpe.composite_layers(u, blank(), o) for u, o in zip(br_u, br_o)]
        fr_comp = [bpe.composite_layers(u, b, o) for u, b, o in zip(fr_u, fr_b, fr_o)]
        br_comp = [bpe.composite_layers(u, b, o) for u, b, o in zip(br_u, br_b, br_o)]
        body_4dir = mk_4dir(fr_b, br_b)
        vfx_only_4dir = mk_4dir(fr_vonly, br_vonly)
        comp_4dir = mk_4dir(fr_comp, br_comp)
        results.append({
            "pattern": d,
            "body_4dir": body_4dir,
            "vfx_under_4dir": mk_4dir(fr_u, br_u),
            "vfx_over_4dir": mk_4dir(fr_o, br_o),
            "vfx_only_4dir": vfx_only_4dir,
            "comp_4dir": comp_4dir,
            "fr_body": body_4dir["front_right"],
            "br_body": body_4dir["back_right"],
            "fr_vfx_only": vfx_only_4dir["front_right"],
            "br_vfx_only": vfx_only_4dir["back_right"],
            "fr_vfx": comp_4dir["front_right"],
            "br_vfx": comp_4dir["back_right"],
        })
    return results


def save_4dir_sheet(dir_map: dict[str, list[Image.Image]], out_path: Path):
    n = len(dir_map["front_right"])
    w, h = dir_map["front_right"][0].size
    sheet = Image.new("RGBA", (w * n, h * 4), (0, 0, 0, 0))
    for ri, dk in enumerate(bpe.DIRS):
        strip = bpe.make_strip(dir_map[dk])
        sheet.paste(strip, (0, ri * h))
    out_path.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out_path, "PNG")


def main():
    print("=== Stage 1 Normal Boss (Card 6 E) Party8 Animation & Combat Sandbox Build ===")
    base_fr = Image.open(BASE_NATIVE / "01_normal_front_right.png").convert("RGBA")
    base_br = Image.open(BASE_NATIVE / "01_normal_back_right.png").convert("RGBA")

    # 1. Living Idle-8F (4-Dir, 96x96)
    idle_dir = OUT_DIR / "Idle-8F"
    idle_dir.mkdir(parents=True, exist_ok=True)
    idle_4dir = bpe.build_boss_living_idle_8f(base_fr, base_br, p4c_mod)
    for dk in bpe.DIRS:
        bpe.make_strip(idle_4dir[dk]).save(idle_dir / f"{BOSS_CFG['slug']}_idle_{dk}_8f.png", "PNG")
    save_4dir_sheet(idle_4dir, idle_dir / f"{BOSS_CFG['slug']}_idle_4dir_8f_sheet.png")
    print(f"  [IDLE-8F OK] {idle_dir}")

    # 2. Heavy Knight Walk-6F (4-Dir, 96x96)
    walk_dir = OUT_DIR / "Walk-6F"
    walk_dir.mkdir(parents=True, exist_ok=True)
    walk_4dir = bpe.build_boss_walk_6f(base_fr, base_br, p4c_mod)
    for dk in bpe.DIRS:
        bpe.make_strip(walk_4dir[dk]).save(walk_dir / f"{BOSS_CFG['slug']}_walk_{dk}_6f.png", "PNG")
    save_4dir_sheet(walk_4dir, walk_dir / f"{BOSS_CFG['slug']}_walk_4dir_6f_sheet.png")
    print(f"  [WALK-6F OK] {walk_dir}")

    # 3. ALL 9 Official Stage 1 Normal Patterns (Dual-Layer Unity Export)
    rig_fr = build_card6_rig(base_fr, is_front=True)
    rig_br = build_card6_rig(base_br, is_front=False)
    all_results = build_all_9_patterns(rig_fr, rig_br)

    pat_root = OUT_DIR / "Patterns"
    # Clean legacy mixed folders so Patterns/ ONLY contains strictly separated Body/ and VFX/ trees!
    if pat_root.exists():
        for child in list(pat_root.iterdir()):
            if child.is_dir():
                shutil.rmtree(child)
    body_root = pat_root / "Body"
    vfx_root = pat_root / "VFX"
    body_root.mkdir(parents=True, exist_ok=True)
    vfx_root.mkdir(parents=True, exist_ok=True)
    manifest = {
        "boss": BOSS_CFG["slug"],
        "bossKo": BOSS_CFG["ko"],
        "bossEn": BOSS_CFG["en"],
        "canvas": [bpe.ATK_CANVAS, bpe.ATK_CANVAS],
        "footAnchor": [bpe.ATK_CENTER_X, bpe.ATK_FOOT_Y],
        "dirs": bpe.DIRS,
        "separationPolicy": "STRICT: Body/ has 0% VFX & 0% baked glow tint; VFX/ has 0% body pixels (under/over/combined)",
        "vfxStyle": "Boss-Exclusive Threat VFX (Crimson / Magma / Amber-Warn / Obsidian-Violet, #211b2b rim; zero player cyan/blue)",
        "patterns": [],
    }

    for res in all_results:
        pt = res["pattern"]
        slug = pt["slug"]
        bdir = body_root / slug
        vdir = vfx_root / slug
        bdir.mkdir(parents=True, exist_ok=True)
        vdir.mkdir(parents=True, exist_ok=True)

        for dk in bpe.DIRS:
            # Pure Body strips + per-frame PNGs (ZERO VFX, ZERO glow tint!)
            bpe.make_strip(res["body_4dir"][dk]).save(bdir / f"{slug}_body_{dk}.png", "PNG")
            bfdir = bdir / dk
            bfdir.mkdir(parents=True, exist_ok=True)
            for fi, im in enumerate(res["body_4dir"][dk]):
                im.save(bfdir / f"{slug}_body_{dk}_f{fi:02d}.png", "PNG")

            # Pure Separated VFX strips (Under / Over / Combined, ZERO body pixels!)
            bpe.make_strip(res["vfx_under_4dir"][dk]).save(vdir / f"{slug}_vfx_under_{dk}.png", "PNG")
            bpe.make_strip(res["vfx_over_4dir"][dk]).save(vdir / f"{slug}_vfx_over_{dk}.png", "PNG")
            bpe.make_strip(res["vfx_only_4dir"][dk]).save(vdir / f"{slug}_vfx_{dk}.png", "PNG")
            vfdir = vdir / dk
            vfdir.mkdir(parents=True, exist_ok=True)
            for fi, im in enumerate(res["vfx_only_4dir"][dk]):
                im.save(vfdir / f"{slug}_vfx_{dk}_f{fi:02d}.png", "PNG")

        body_rel = f"Body/{slug}/{slug}_body_4dir_sheet.png"
        vu_rel   = f"VFX/{slug}/{slug}_vfx_under_4dir_sheet.png"
        vo_rel   = f"VFX/{slug}/{slug}_vfx_over_4dir_sheet.png"
        vfx_rel  = f"VFX/{slug}/{slug}_vfx_4dir_sheet.png"
        save_4dir_sheet(res["body_4dir"], pat_root / body_rel)
        save_4dir_sheet(res["vfx_under_4dir"], pat_root / vu_rel)
        save_4dir_sheet(res["vfx_over_4dir"], pat_root / vo_rel)
        save_4dir_sheet(res["vfx_only_4dir"], pat_root / vfx_rel)

        manifest["patterns"].append({
            "slug": slug,
            "key": pt["key"],
            "ko": pt["ko"],
            "en": pt["en"],
            "frameCount": len(res["fr_vfx"]),
            "fps": pt["fps"],
            "hitFrame": pt["hit_frame"],
            "airFrames": pt["air_frames"],
            "phases": pt["phases"],
            "bodySheet4Dir": body_rel,
            "vfxUnderSheet4Dir": vu_rel,
            "vfxOverSheet4Dir": vo_rel,
            "vfxSheet4Dir": vfx_rel,
        })
        print(f"  [PATTERN {pt['key']}/9 OK] {slug} ({pt['ko']}, {len(res['fr_vfx'])}F) -> Patterns/Body/ + Patterns/VFX/ (0% baked!)")

    (pat_root / "patterns_manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8"
    )

    # 4. Inspection Contact Sheets (Composite + Pure Body Only + Pure VFX Only)
    preview_path = OUT_DIR / "Preview-Stage1-Party8-All9Patterns.png"
    bpe.build_patterns_preview_png(BOSS_CFG["ko"], all_results, preview_path, mode="comp")
    body_preview = OUT_DIR / "Preview-Stage1-Party8-BodyOnly.png"
    bpe.build_patterns_preview_png(BOSS_CFG["ko"], all_results, body_preview, mode="body")
    vfx_preview = OUT_DIR / "Preview-Stage1-Party8-VFXOnly.png"
    bpe.build_patterns_preview_png(BOSS_CFG["ko"], all_results, vfx_preview, mode="vfx")
    print(f"  [PREVIEW PNGs OK] {preview_path.name}, {body_preview.name}, {vfx_preview.name}")

    # 5. Playable Boss Combat Sandbox HTML + identical root copy
    html_path, kb = bpe.build_boss_sandbox_html(BOSS_CFG, OUT_DIR, root_copy=ROOT_HTML)
    print(f"  [ROOT COPY OK] {ROOT_HTML} ({kb:.1f} KB)")
    print("=== DONE ===")


if __name__ == "__main__":
    main()
