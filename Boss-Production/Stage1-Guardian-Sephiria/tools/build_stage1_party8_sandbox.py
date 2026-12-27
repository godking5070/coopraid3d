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
import random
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
import build_stage1_vfx_5styles as vfx5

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

# Style A (확정): 물리 암석 & 먼지 타격 (Physical Stone, Cracks, Cel-Dust & Steel Kinetic Smear)
STYLE_A_DUST      = ((242, 232, 216, 255), (194, 180, 168, 255), (132, 118, 116, 255), C_OUT)
STYLE_A_DUST_WARM = ((252, 236, 206, 255), (218, 178, 134, 255), (146, 108, 92, 255),  C_OUT)
STYLE_A_STONE     = ((218, 210, 206, 255), (156, 146, 154, 255), (96, 86, 102, 255),   (246, 154, 86, 255), C_OUT)
STYLE_A_SMEAR     = ((255, 252, 244, 255), (234, 226, 216, 255), (168, 156, 160, 255), (108, 96, 108, 255), C_OUT)
STYLE_A_AMBER_ARC = ((255, 246, 222, 255), (255, 184, 72, 255),  (214, 106, 52, 255),  (124, 52, 42, 255),  C_OUT)
CRACK_HOT         = (248, 138, 72, 255)
CRACK_WARN        = (232, 92, 62, 255)
CRACK_COOL        = (164, 120, 96, 255)
CRACK_DARK        = (98, 86, 102, 255)


def draw_stone_spike_a(canvas: np.ndarray, cx: int, gy: int, h: int = 14, half_w: int = 5):
    """Jagged faceted stone pillar erupting from plaza floor (Style A physical rock)."""
    tmp = Image.new("RGBA", (bpe.ATK_CANVAS, bpe.ATK_CANVAS), (0, 0, 0, 0))
    d = ImageDraw.Draw(tmp)
    pts = [(cx - half_w, gy), (cx - max(2, half_w // 2), gy - h + 3), (cx, gy - h), (cx + max(2, half_w // 2), gy - h + 4), (cx + half_w, gy)]
    d.polygon(pts, fill=(96, 86, 102, 255))
    d.polygon([(cx - half_w + 1, gy - 1), (cx - max(1, half_w // 2), gy - h + 3), (cx, gy - h + 1), (cx, gy - 1)], fill=(176, 166, 174, 255))
    d.line([(cx, gy - h + 1), (cx - 1, gy - max(3, h // 2))], fill=(238, 230, 222, 255), width=1)
    d.line([(cx + 1, gy - h + 5), (cx + 2, gy - 2)], fill=(246, 154, 86, 255), width=1)
    sp = vfx5.add_1px_outline(np.array(tmp), C_OUT)
    m = sp[:, :, 3] >= 128
    canvas[m] = sp[m]


def draw_wind_line_a(canvas: np.ndarray, x0: int, y0: int, x1: int, y1: int, w: int = 2, warm: bool = False):
    """Crisp kinetic steel-white (or warm ember) wind/speed streak with 1px outline."""
    tmp = Image.new("RGBA", (bpe.ATK_CANVAS, bpe.ATK_CANVAS), (0, 0, 0, 0))
    d = ImageDraw.Draw(tmp)
    c_out = (255, 198, 96, 255) if warm else (210, 202, 198, 255)
    c_in = (255, 250, 236, 255)
    d.line([(x0, y0), (x1, y1)], fill=c_out, width=w)
    if w >= 2:
        d.line([(x0, y0), (x1, y1)], fill=c_in, width=1)
    ln = vfx5.add_1px_outline(np.array(tmp), C_OUT)
    m = ln[:, :, 3] >= 128
    canvas[m] = ln[m]


def draw_seismic_dust_ring(
    under: np.ndarray, over: np.ndarray,
    cx: int, cy: int, rx: int, ry: int, n_puffs: int, r_puff: int, seed: int, warm: bool = False,
):
    """Organic 3D-sorted ring of overlapping cel-shaded dust puffs (back half -> under, front half -> over!)."""
    rng = random.Random(seed)
    puffs_back, puffs_front = [], []
    for k in range(n_puffs):
        a = (k / n_puffs) * 2 * math.pi + rng.uniform(-0.14, 0.14)
        px = int(round(cx + math.cos(a) * rx))
        py = int(round(cy + math.sin(a) * ry))
        rr = max(2, r_puff + rng.randint(-1, 1))
        if 4 <= px < bpe.ATK_CANVAS - 4 and 4 <= py < bpe.ATK_CANVAS - 4:
            if math.sin(a) < 0:
                puffs_back.append((px, py, rr))
            else:
                puffs_front.append((px, py, rr))
    pal = STYLE_A_DUST_WARM if warm else STYLE_A_DUST
    if puffs_back:
        vfx5.draw_dust_cloud(under, puffs_back, pal)
    if puffs_front:
        vfx5.draw_dust_cloud(over, puffs_front, pal)


# ---------------------------------------------------------------------------
# 1. Surgical Card 6 (쌍성탑 봉쇄 요새거신) Articulated Rig
# ---------------------------------------------------------------------------
def snap_outline_to_party8(arr: np.ndarray) -> np.ndarray:
    """Ensure any pat_mod #231d2c outline pixel snaps cleanly to exact Party8 #211b2b."""
    out = arr.copy()
    m = (out[:, :, 3] >= 128) & (out[:, :, 0] == 35) & (out[:, :, 1] == 29) & (out[:, :, 2] == 44)
    out[m] = (33, 27, 43, 255)
    return out


def ensure_1px_outline(
    arr: np.ndarray,
    skip_center: tuple[float, float] | None = None,
    skip_r: float = 0.0,
    col=C_OUT,
) -> np.ndarray:
    """
    Seals ONLY exposed bright/non-outline pixels touching transparency with a crisp 1px #211b2b outline.
    NEVER thickens an existing 1px dark outline into 2px/3px!
    """
    out = arr.copy()
    a = out[:, :, 3] >= 128
    lum = 0.299 * out[:, :, 0] + 0.587 * out[:, :, 1] + 0.114 * out[:, :, 2]
    # Only pixels that are NOT already dark outline (#211b2b / #2f283e, lum < 62) need an outer outline neighbor
    bright = a & (lum >= 62.0)
    dil = np.zeros_like(a)
    dil[1:, :] |= bright[:-1, :]
    dil[:-1, :] |= bright[1:, :]
    dil[:, 1:] |= bright[:, :-1]
    dil[:, :-1] |= bright[:, 1:]
    ring = dil & (~a)
    if skip_center is not None and skip_r > 0:
        h, w = a.shape
        yy, xx = np.mgrid[0:h, 0:w]
        near = ((xx - skip_center[0]) ** 2 + (yy - skip_center[1]) ** 2) <= (skip_r ** 2)
        ring &= ~near
    out[ring] = col
    return out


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

    # Shield layer (preserve exact native 1px outline, seal ONLY cut seam!)
    shield_arr = np.zeros_like(arr)
    shield_arr[shield_m] = arr[shield_m]
    shield_arr = ensure_1px_outline(pat_mod.remove_small_components(shield_arr, 18))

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
    mace_dx = max(-5, min(6, mace_dx))
    mace_dy = max(-4, min(14, mace_dy))
    shld_dx = max(-5, min(7, shld_dx))
    shld_dy = max(-4, min(14, shld_dy))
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
    whole_rot_deg: float = 0.0,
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
        mace = ensure_1px_outline(mace, skip_center=(mx + mace_dx, my + mace_dy + eff_tdy - 2), skip_r=4.5)
    else:
        mace = pat_mod.shift_part(rig["mace"], mace_dx, mace_dy + eff_tdy)
        mace = ensure_1px_outline(mace, skip_center=(mx + mace_dx, my + mace_dy + eff_tdy - 2), skip_r=4.5)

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
        pauldron_m = ensure_1px_outline(pauldron_m, skip_center=(pmx + pm_dx + (2 if is_f else -2), pmy + eff_tdy + pm_dy), skip_r=3.5)
    if abs(ps_deg) >= 0.5:
        pauldron_s = ensure_1px_outline(pauldron_s, skip_center=(psx + (-2 if is_f else 2), psy + eff_tdy + ps_dy), skip_r=3.5)

    shld = pat_mod.rotate_nearest(rig["shield"], sx, sy, sgn * shld_deg, shld_dx, shld_dy + eff_tdy)
    if abs(shld_deg) >= 0.5:
        shld = ensure_1px_outline(shld)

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

    c = ensure_1px_outline(pat_mod.fill_1px_shear_cracks(pat_mod.remove_small_components(c, 12)))
    if abs(whole_rot_deg) >= 0.5:
        # Center on 128x128 at (64, 64) before rotation so max radius (~47px) NEVER clips at any angle!
        ys0, xs0 = np.where(c[:, :, 3] >= 128)
        cx0 = int(round((int(xs0.min()) + int(xs0.max())) / 2.0))
        cy0 = int(round((int(ys0.min()) + int(ys0.max())) / 2.0))
        centered = pat_mod.place_on_pat(c, cx0, cy0, bpe.ATK_CANVAS, 64, 64, 0, 0)
        rot = pat_mod.rotate_nearest(centered, 64, 64, whole_rot_deg, 0, 0)
        rot = ensure_1px_outline(pat_mod.fill_1px_shear_cracks(pat_mod.remove_small_components(rot, 12)))
        ys, xs = np.where(rot[:, :, 3] >= 128)
        if len(ys) > 0:
            cur_cx = int(round((int(xs.min()) + int(xs.max())) / 2.0))
            cur_bot = int(ys.max())
            placed = pat_mod.shift_part(rot, (bpe.ATK_CENTER_X + body_dx) - cur_cx, (bpe.ATK_FOOT_Y + body_dy) - cur_bot)
        else:
            placed = rot
    else:
        placed = pat_mod.place_on_pat(c, 48, 85, bpe.ATK_CANVAS, bpe.ATK_CENTER_X, bpe.ATK_FOOT_Y, body_dx, body_dy)
    return bpe.seal_outline(placed)


# ---------------------------------------------------------------------------
# 2. ALL 14 Official Stage 1 Normal Patterns — Style A (Physical Stone, Cracks & Cel-Dust!)
#    Strictly separated: Body/ has 0% VFX & 0% tint; VFX/ has 0% body pixels!
# ---------------------------------------------------------------------------
def build_all_14_patterns(rig_fr: dict, rig_br: dict) -> list[dict]:
    PX, PY = bpe.ATK_CENTER_X, bpe.ATK_FOOT_Y
    SZ = bpe.ATK_CANVAS

    def blank():
        return np.zeros((SZ, SZ, 4), dtype=np.uint8)

    # 1. 침입자 징벌 (Punishment, 10F) — Heavy physical overhead slam -> branching fissures, steel smear & billowing dust!
    def p_punishment(rig):
        is_f = rig["is_front"]
        if is_f:
            specs = [
                ( 0, 0,  0,  +34,  0, -1,  -3,  0, -1, False),
                (-1, 0, -1,  +74,  1, -2,  -6,  0, -2, False),
                (-2, 0, -2, +106,  2, -3,  -9, -1, -2, False),
                (-2, 0, -2, +120,  2, -3, -11, -1, -2, False),
                ( 4, 0,  3,  -72,  4,  3, -10, -2,  1, True),
                ( 3, 0,  4,  -76,  4,  3,  -8, -2,  2, True),
                ( 2, 0,  3,  -58,  3,  2,  -6, -1,  2, True),
                ( 1, 0,  2,  -34,  2,  1,  -4,  0,  1, False),
                ( 0, 0,  1,  -14,  1,  0,  -2,  0,  0, False),
                ( 0, 0,  0,    0,  0,  0,   0,  0,  0, False),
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
            # Front view (FR/FL): attack hits in front of boss -> over; Back view (BR/BL): attack hits far side -> under!
            hit_lyr = over if is_f else under
            if fi == 3:
                vfx5.draw_cracks(under, ix, PY + 1, 15, 11, CRACK_WARN, C_OUT, n_arms=4)
            elif fi == 4:
                vfx5.draw_cracks(under, ix, PY + 1, 26, 12, CRACK_HOT, C_OUT, n_arms=7)
                arc_cx = PX + (2 if is_f else 8)
                arc_rx = max(26, ix - arc_cx + 2)
                vfx5.draw_jagged_slash(hit_lyr, arc_cx, PY - 30, arc_rx, 44, -108 if is_f else -96, 22, 6.2, STYLE_A_SMEAR, seed=10, jagged=0.32, sparks=10)
                vfx5.draw_dust_cloud(hit_lyr, [(ix - 11, PY - 2, 7), (ix, PY - 5, 9), (ix + 11, PY - 2, 7), (ix + 4, PY + 1, 6)], STYLE_A_DUST)
                vfx5.draw_rubble(hit_lyr, max(6, ix - 15), PY - 18, 4, 21, STYLE_A_STONE)
                vfx5.draw_rubble(hit_lyr, min(SZ - 7, ix + 14), PY - 16, 5, 22, STYLE_A_STONE)
                vfx5.draw_rubble(hit_lyr, min(SZ - 7, ix + 4), PY - 26, 3, 23, STYLE_A_STONE)
            elif fi == 5:
                vfx5.draw_cracks(under, ix, PY + 1, 30, 12, CRACK_COOL, C_OUT, n_arms=7)
                vfx5.draw_dust_cloud(hit_lyr, [(ix - 17, PY - 6, 8), (ix - 5, PY - 10, 7), (min(SZ - 9, ix + 13), PY - 7, 8), (min(SZ - 6, ix + 20), PY - 2, 5)], STYLE_A_DUST)
                vfx5.draw_rubble(hit_lyr, max(6, ix - 20), PY - 24, 4, 21, STYLE_A_STONE)
                vfx5.draw_rubble(hit_lyr, min(SZ - 7, ix + 19), PY - 22, 4, 22, STYLE_A_STONE)
            elif fi == 6:
                vfx5.draw_cracks(under, ix, PY + 1, 28, 12, CRACK_DARK, C_OUT, n_arms=5)
                vfx5.draw_dust_cloud(hit_lyr, [(max(6, ix - 21), PY - 10, 5), (min(SZ - 7, ix + 17), PY - 11, 5), (min(SZ - 5, ix + 23), PY - 5, 4)], STYLE_A_DUST)
            bodies.append(body); unders.append(under); overs.append(over)
        return bodies, unders, overs

    # 2. 돌봉 휩쓸기 (Sweep, 10F) — Wide steel kinetic smear + kicking dust plumes & flying stone chips!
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
            if is_f:
                # FR/FL (정면): 180° front cleave sweeps IN FRONT of legs (over layer, lower-front curve -20..174 deg)
                if fi == 4:
                    vfx5.draw_jagged_slash(over, PX + 4, PY - 22, 50, 21, -20, 174, 7.0, STYLE_A_SMEAR, seed=31, jagged=0.36, sparks=12)
                    vfx5.draw_dust_cloud(under, [(26, PY - 1, 6), (46, PY + 2, 7), (86, PY + 2, 7), (104, PY - 2, 6)], STYLE_A_DUST)
                    vfx5.draw_rubble(over, 108, PY - 14, 4, 32, STYLE_A_STONE)
                    vfx5.draw_rubble(over, 22, PY - 10, 3, 35, STYLE_A_STONE)
                elif fi == 5:
                    vfx5.draw_jagged_slash(over, PX + 5, PY - 21, 49, 19, 18, 172, 4.2, STYLE_A_SMEAR, seed=33, jagged=0.40, sparks=7)
                    vfx5.draw_dust_cloud(under, [(20, PY - 3, 5), (94, PY - 1, 6), (112, PY - 4, 5)], STYLE_A_DUST)
                    vfx5.draw_rubble(over, 114, PY - 18, 3, 32, STYLE_A_STONE)
                elif fi == 6:
                    vfx5.draw_dust_cloud(under, [(106, PY - 5, 4), (116, PY - 7, 3)], STYLE_A_DUST)
            else:
                # BR/BL (후면): 180° front cleave sweeps BEHIND the boss on the far side (under layer, far curve 182..365 deg!)
                if fi == 4:
                    vfx5.draw_jagged_slash(under, PX + 4, PY - 24, 52, 20, 182, 366, 7.0, STYLE_A_SMEAR, seed=31, jagged=0.36, sparks=12)
                    vfx5.draw_dust_cloud(under, [(18, PY - 14, 6), (34, PY - 22, 5), (96, PY - 22, 6), (110, PY - 14, 6)], STYLE_A_DUST)
                    vfx5.draw_rubble(under, 112, PY - 26, 4, 32, STYLE_A_STONE)
                    vfx5.draw_rubble(under, 16, PY - 22, 3, 35, STYLE_A_STONE)
                elif fi == 5:
                    vfx5.draw_jagged_slash(under, PX + 5, PY - 25, 51, 19, 210, 364, 4.4, STYLE_A_SMEAR, seed=33, jagged=0.40, sparks=7)
                    vfx5.draw_dust_cloud(under, [(16, PY - 18, 4), (100, PY - 24, 5), (114, PY - 16, 5)], STYLE_A_DUST)
                    vfx5.draw_rubble(under, 116, PY - 30, 3, 32, STYLE_A_STONE)
                elif fi == 6:
                    vfx5.draw_dust_cloud(under, [(106, PY - 26, 4), (116, PY - 20, 3)], STYLE_A_DUST)
            bodies.append(body); unders.append(under); overs.append(over)
        return bodies, unders, overs

    # 3. 석편 낙하 (FallingStone, 12F) — Raise arm -> HOLD through F6 wait -> Ground Cracks (F7) -> Boulders Fall/Impact (F8-F9★) -> Lower arm (F10-F11)!
    def p_falling_stone(rig):
        is_f = rig["is_front"]
        sgn = 1.0 if is_f else -1.0
        ds = 1 if is_f else -1
        specs = [
            (0, 0,  0,  +48, ds,     -1,  -4, 0, -1),
            (0, 0, -1,  +98, 2 * ds, -2,  -7, 0, -2),
            (0, 0, -2, +124, 2 * ds, -3, -10, 0, -3),
            (0, 0, -2, +128, 2 * ds, -3, -10, 0, -3),
            (0, 0, -2, +128, 2 * ds, -3, -10, 0, -3),
            (0, 0, -2, +128, 2 * ds, -3, -10, 0, -3),
            (0, 0, -2, +128, 2 * ds, -3, -10, 0, -3),
            (0, 0, -2, +128, 2 * ds, -3, -10, 0, -3),
            (0, 0, -2, +126, 2 * ds, -3,  -9, 0, -3),
            (0, 0, -1, +124, 2 * ds, -3,  -8, 0, -2),
            (0, 0,  1,  +56, ds,     -1,  +2, 0,  1),
            (0, 0,  0,    0, 0,       0,   0, 0,  0),
        ]
        drop_pts = [(22, PY - 5, 7), (106, PY - 6, 8), (92, PY + 2, 6)]
        bodies, unders, overs = [], [], []
        for fi, (bdx, bdy, tdy, md, mdx, mdy, sd, sdx, sdy) in enumerate(specs):
            r_mace = sgn * md
            body = render_card6_body(
                rig, bdx, bdy, tdy, 0, mdx, mdy, sd, sdx, sdy,
                mace_rot_override=r_mace,
            )
            under, over = blank(), blank()
            if fi in (4, 5, 6):
                vfx5.draw_cracks(under, PX, PY + 1, 18 + (fi - 4) * 5, 40, CRACK_HOT if fi == 6 else CRACK_COOL, C_OUT, n_arms=5)
                if fi == 6:
                    vfx5.draw_dust_cloud(under, [(PX - 16, PY + 1, 4), (PX + 16, PY + 1, 4)], STYLE_A_DUST)
            elif fi == 7:
                vfx5.draw_cracks(under, PX, PY + 1, 26, 40, CRACK_COOL, C_OUT, n_arms=5)
                for i, (bx, by, br) in enumerate(drop_pts):
                    vfx5.draw_cracks(under, bx, by + br, 13, 50 + i, CRACK_WARN, C_OUT, n_arms=4)
            elif fi == 8:
                for i, (bx, by, br) in enumerate(drop_pts):
                    vfx5.draw_cracks(under, bx, by + br, 13, 50 + i, CRACK_WARN, C_OUT, n_arms=4)
                for i, (bx, by, br) in enumerate([(22, 44, 7), (106, 40, 8), (92, 54, 6), (36, 28, 5)]):
                    vfx5.draw_dust_cloud(over, [(bx, by - br - 5, 3), (bx, by - br - 11, 2)], STYLE_A_DUST)
                    vfx5.draw_rubble(over, bx, by, br, 60 + i, STYLE_A_STONE)
            elif fi == 9:
                for i, (bx, by, br) in enumerate(drop_pts):
                    vfx5.draw_cracks(under, bx, by + br, 16, 50 + i, CRACK_HOT, C_OUT, n_arms=5)
                    vfx5.draw_rubble(over, bx, by, br, 60 + i, STYLE_A_STONE)
                    vfx5.draw_dust_cloud(over, [(bx - 7, by + 2, 5), (bx + 7, by + 2, 5), (bx, by - 1, 4)], STYLE_A_DUST)
            elif fi == 10:
                for i, (bx, by, br) in enumerate(drop_pts):
                    vfx5.draw_rubble(over, bx, by + 1, br - 1, 60 + i, STYLE_A_STONE)
                    vfx5.draw_dust_cloud(over, [(bx - 10, by - 2, 4), (bx + 10, by - 2, 4)], STYLE_A_DUST)
            bodies.append(body); unders.append(under); overs.append(over)
        return bodies, unders, overs

    # 4. 광장 내려찍기 (PlazaSlam, 10F) — Kinetic wind leap -> massive radial plaza fissure crater & billowing dust wave!
    def p_plaza_slam(rig):
        is_f = rig["is_front"]
        if is_f:
            specs = [
                (0,   0,  3,  +38,  0, -1,  -6,  0, -2, False),
                (0, -10, -1,  +86,  1, -2, -10,  0, -2, False),
                (0, -18, -2, +122,  2, -3, -12,  0, -3, False),
                (0,  -8,  1,  +14,  2,  0,  -6, -1,  0, False),
                (0,   2,  5,  -68,  4,  3,  -8, -2,  2, True),
                (0,   2,  4,  -72,  4,  3,  -6, -2,  2, True),
                (0,   1,  3,  -52,  3,  2,  -4, -1,  2, True),
                (0,   0,  2,  -28,  2,  1,  -2,  0,  1, False),
                (0,   0,  1,  -10,  1,  0,  -1,  0,  0, False),
                (0,   0,  0,    0,  0,  0,   0,  0,  0, False),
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
                vfx5.draw_dust_cloud(under, [(PX - 14, PY + 1, 5), (PX + 14, PY + 1, 5)], STYLE_A_DUST)
                draw_wind_line_a(under, PX - 20, PY - 2, PX - 20, PY - 30, w=2)
                draw_wind_line_a(under, PX + 20, PY - 2, PX + 20, PY - 30, w=2)
            elif fi == 2:
                draw_wind_line_a(under, PX - 22, PY - 10, PX - 22, PY - 42, w=2)
                draw_wind_line_a(under, PX + 22, PY - 10, PX + 22, PY - 42, w=2)
            elif fi == 3:
                draw_wind_line_a(over, PX - 24, PY - 44, PX - 24, PY - 12, w=2, warm=True)
                draw_wind_line_a(over, PX + 24, PY - 44, PX + 24, PY - 12, w=2, warm=True)
            elif fi == 4:
                vfx5.draw_cracks(under, PX, PY + 1, 44, 71, CRACK_HOT, C_OUT, n_arms=8)
                draw_seismic_dust_ring(under, over, PX, PY - 1, 32, 11, 10, 7, seed=72)
                for i, (rx, ry) in enumerate([(26, PY - 14), (102, PY - 16), (40, PY - 24), (88, PY - 22), (64, PY - 28)]):
                    vfx5.draw_rubble(over, rx, ry, 4 if i < 4 else 3, 73 + i, STYLE_A_STONE)
            elif fi == 5:
                vfx5.draw_cracks(under, PX, PY + 1, 50, 71, CRACK_COOL, C_OUT, n_arms=8)
                draw_seismic_dust_ring(under, over, PX, PY - 3, 46, 14, 12, 6, seed=74)
                for i, (rx, ry) in enumerate([(18, PY - 22), (110, PY - 24), (32, PY - 34), (96, PY - 30)]):
                    vfx5.draw_rubble(over, rx, ry, 4, 73 + i, STYLE_A_STONE)
            elif fi == 6:
                vfx5.draw_cracks(under, PX, PY + 1, 46, 71, CRACK_DARK, C_OUT, n_arms=6)
                draw_seismic_dust_ring(under, over, PX, PY - 6, 54, 15, 10, 4, seed=75)
            bodies.append(body); unders.append(under); overs.append(over)
        return bodies, unders, overs

    # 5. 성문 쇄도 (GateCharge, 10F) — Stomp counter cracks + warm amber spark -> billowing heel dust & heavy shield wind-ram!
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
            fwd_lyr = over if is_f else under
            if fi == 1:
                vfx5.draw_cracks(under, PX + bdx, PY + 1, 20, 81, CRACK_HOT, C_OUT, n_arms=5)
                vfx5.draw_dust_cloud(under, [(PX + bdx - 12, PY, 4), (PX + bdx + 10, PY, 4)], STYLE_A_DUST_WARM)
            elif fi == 2:
                vfx5.draw_cracks(under, PX + bdx, PY + 1, 26, 81, (255, 190, 64, 255), C_OUT, n_arms=6)
                vfx5.draw_jagged_slash(fwd_lyr, PX + bdx + (14 if is_f else -10), PY - 28, 12, 22, -60, 60, 4.2, STYLE_A_AMBER_ARC, seed=82, jagged=0.22, sparks=8)
            elif fi in (3, 4, 5):
                spd = 38 if fi == 3 else 52
                for idx_l, ly in enumerate((PY - 44, PY - 28, PY - 14)):
                    x_tail = max(4, PX + bdx - spd + (idx_l % 2) * 8)
                    x_head = max(8, PX + bdx - 18)
                    if x_head > x_tail + 4:
                        draw_wind_line_a(under, x_tail, ly, x_head, ly, w=2 if idx_l == 1 else 1, warm=(idx_l == 1))
                vfx5.draw_dust_cloud(under, [
                    (max(8, PX + bdx - 24), PY - 2, 6),
                    (max(6, PX + bdx - 36), PY - 4, 5 if fi >= 4 else 4),
                    (max(6, PX + bdx - 14), PY + 1, 5),
                ], STYLE_A_DUST)
                vfx5.draw_jagged_slash(fwd_lyr, PX + bdx + 18, PY - 28, 16, 26, -68, 68, 4.2 if fi == 3 else 5.6, STYLE_A_SMEAR if fi == 3 else STYLE_A_AMBER_ARC, seed=85 + fi, jagged=0.28, sparks=10)
            elif fi in (6, 7):
                vfx5.draw_cracks(under, PX + bdx + 4, PY + 1, 18, 89, CRACK_COOL, C_OUT, n_arms=4)
                vfx5.draw_dust_cloud(over, [(PX + bdx - 10, PY - 2, 6 if fi == 6 else 4), (PX + bdx + 12, PY - 1, 5 if fi == 6 else 3)], STYLE_A_DUST)
            bodies.append(body); unders.append(under); overs.append(over)
        return bodies, unders, overs

    # 6. 방패 공명 (Resonance, 10F) — Heavy planted shield -> seismic shockwave dust rings & warm stone tremor cracks!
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
            body = render_card6_body(rig, bdx, bdy, tdy, md, mdx, mdy, sd, sdx, sdy)
            under, over = blank(), blank()
            if fi == 3:
                vfx5.draw_cracks(under, PX + sh_side * 16, PY + 1, 18, 91, CRACK_HOT, C_OUT, n_arms=5)
                vfx5.draw_dust_cloud(under, [(PX + sh_side * 18, PY, 5)], STYLE_A_DUST_WARM)
            elif fi in (4, 5, 6, 7):
                r1 = 26 + (fi - 4) * 10
                vfx5.draw_cracks(under, PX, PY + 1, r1, 92, CRACK_HOT if fi <= 5 else CRACK_COOL, C_OUT, n_arms=7)
                draw_seismic_dust_ring(under, over, PX, PY + 1, r1, max(7, r1 // 3), 10 + (fi - 4), 5 if fi <= 5 else (4 if fi == 6 else 3), seed=93 + fi, warm=(fi <= 5))
            if fi in (4, 5):
                sx = PX + sh_side * 24
                draw_wind_line_a(over, sx, PY - 12, sx, PY - 54, w=2 if fi == 4 else 1, warm=True)
                draw_wind_line_a(over, sx + sh_side * 6, PY - 18, sx + sh_side * 6, PY - 44, w=1, warm=True)
            bodies.append(body); unders.append(under); overs.append(over)
        return bodies, unders, overs

    # 7. 방패 충격파 (ShieldPush, 10F) — Heavy shield bash -> Cross (+) erupting ground fissures, dust plumes & kinetic wind blast!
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
            body = render_card6_body(rig, bdx, bdy, tdy, md, mdx, mdy, sd, sdx, sdy)
            under, over = blank(), blank()
            fwd_lyr = over if is_f else under
            if fi == 3:
                vfx5.draw_jagged_slash(fwd_lyr, PX + bdx + 18, PY - 26, 13, 22, -62, 62, 3.8, STYLE_A_SMEAR, seed=101, jagged=0.30, sparks=6)
            elif fi in (4, 5, 6):
                arm = 42 if fi == 4 else (54 if fi == 5 else 56)
                cx, cy = PX + bdx, PY + 1
                # Cross (+) jagged ground fissure trenches!
                col_c = CRACK_HOT if fi == 4 else (CRACK_COOL if fi == 5 else CRACK_DARK)
                tmp = Image.new("RGBA", (SZ, SZ), (0, 0, 0, 0))
                d = ImageDraw.Draw(tmp)
                w_tr = 5 if fi == 4 else (4 if fi == 5 else 2)
                d.line([(max(4, cx - arm), cy), (min(SZ - 5, cx + arm), cy)], fill=C_OUT, width=w_tr + 2)
                d.line([(max(4, cx - arm), cy), (min(SZ - 5, cx + arm), cy)], fill=col_c, width=w_tr)
                d.line([(cx, cy - arm // 3), (cx, min(SZ - 5, cy + arm // 3))], fill=C_OUT, width=w_tr + 1)
                d.line([(cx, cy - arm // 3), (cx, min(SZ - 5, cy + arm // 3))], fill=col_c, width=max(1, w_tr - 1))
                ca = np.array(tmp); under[ca[:, :, 3] >= 128] = ca[ca[:, :, 3] >= 128]
                # Billowing dust clouds bursting along the 4 cross tips!
                r_p = 6 if fi == 4 else (5 if fi == 5 else 3)
                vfx5.draw_dust_cloud(under, [
                    (max(8, cx - arm + 6), cy - 1, r_p),
                    (min(SZ - 9, cx + arm - 6), cy - 1, r_p),
                    (cx, cy - arm // 3 + 2, max(2, r_p - 1)),
                    (cx, min(SZ - 6, cy + arm // 3 - 2), max(2, r_p - 1)),
                ], STYLE_A_DUST)
                if fi == 4:
                    vfx5.draw_jagged_slash(fwd_lyr, PX + bdx + 22, PY - 26, 15, 25, -72, 72, 5.4, STYLE_A_SMEAR, seed=102, jagged=0.34, sparks=10)
                    vfx5.draw_rubble(fwd_lyr, min(SZ - 7, cx + 34), PY - 16, 4, 103, STYLE_A_STONE)
                elif fi == 5:
                    vfx5.draw_jagged_slash(fwd_lyr, PX + bdx + 26, PY - 26, 17, 27, -64, 64, 3.0, STYLE_A_SMEAR, seed=104, jagged=0.38, sparks=6)
            bodies.append(body); unders.append(under); overs.append(over)
        return bodies, unders, overs

    # 8. 돌봉 직선 파쇄 (LineFracture, 10F) — Straight cracking earth seam -> cascading jagged stone pillars & dust bursts!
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
            if fi in (1, 2):
                x1 = min(SZ - 5, PX + (44 if fi == 1 else 58))
                draw_wind_line_a(under, PX + 4, PY + 1, x1, PY + 1, w=2 if fi == 1 else 3, warm=True)
            elif fi in (4, 5, 6):
                x0 = PX + 12
                x1 = min(SZ - 5, PX + (46 if fi == 4 else 60))
                tmp = Image.new("RGBA", (SZ, SZ), (0, 0, 0, 0))
                d = ImageDraw.Draw(tmp)
                d.line([(x0, PY + 1), (x1, PY + 1)], fill=C_OUT, width=7 if fi <= 5 else 4)
                d.line([(x0, PY + 1), (x1, PY + 1)], fill=CRACK_HOT if fi == 4 else CRACK_COOL, width=4 if fi <= 5 else 2)
                ca = np.array(tmp); under[ca[:, :, 3] >= 128] = ca[ca[:, :, 3] >= 128]
                puffs = []
                for step, sh in ((22, 14), (37, 18), (51, 15)):
                    if fi == 4 and step > 37:
                        continue
                    eff_h = sh if fi <= 5 else max(7, sh // 2)
                    sx = min(SZ - 7, PX + step)
                    draw_stone_spike_a(over, sx, PY + 2, h=eff_h, half_w=5)
                    puffs.append((sx, PY + 1, 5 if fi <= 5 else 3))
                if puffs:
                    vfx5.draw_dust_cloud(over, puffs, STYLE_A_DUST)
            bodies.append(body); unders.append(under); overs.append(over)
        return bodies, unders, overs

    # 9. 수호핵 과부하 / 그로기 (Overload / Groggy, 10F) — Venting steam/cracks -> shatter dust/rubble burst -> kneeling steam & dizzy sparks!
    def p_overload_groggy(rig):
        specs = [
            ( 0, 0, -1, +16, 0, -1,  -6, -1, -1, False),
            ( 0, 0, -1, +28, 0, -2, -10, -2, -2, False),
            ( 0, 0, -2, +38, 0, -3, -14, -3, -3, False),
            (-3, 0,  2, -18, 0,  2,  +8,  2,  2, False),
            (-1, 0,  4, -20, 0,  2, +10,  2,  3, True),
            ( 0, 0,  4, -22, 0,  2, +12,  2,  3, True),
            ( 0, 0,  5, -24, 0,  2, +14,  2,  3, True),
            ( 0, 0,  4, -22, 0,  2, +12,  2,  3, True),
            ( 0, 0,  2,  -8, 0,  1,  +4,  0,  2, False),
            ( 0, 0,  0,   0, 0,  0,   0,  0,  0, False),
        ]
        bodies, unders, overs = [], [], []
        for fi, (bdx, bdy, tdy, md, mdx, mdy, sd, sdx, sdy, kneel) in enumerate(specs):
            body = render_card6_body(
                rig, bdx, bdy, tdy, md, mdx, mdy, sd, sdx, sdy,
                kneel=kneel,
            )
            under, over = blank(), blank()
            if fi in (0, 1, 2):
                vfx5.draw_cracks(under, PX, PY + 1, 20 + fi * 6, 120, CRACK_HOT if fi == 2 else CRACK_COOL, C_OUT, n_arms=6)
                vfx5.draw_dust_cloud(over, [(PX - 18, PY - 34 - fi * 3, 4 + fi), (PX + 18, PY - 36 - fi * 3, 4 + fi)], STYLE_A_DUST_WARM if fi == 2 else STYLE_A_DUST)
            elif fi == 3:
                vfx5.draw_cracks(under, PX, PY + 1, 36, 121, CRACK_HOT, C_OUT, n_arms=8)
                draw_seismic_dust_ring(under, over, PX, PY - 24, 28, 24, 9, 6, seed=122, warm=True)
                for i, (rx, ry) in enumerate([(PX - 26, PY - 40), (PX + 26, PY - 38), (PX - 18, PY - 56), (PX + 20, PY - 54)]):
                    vfx5.draw_rubble(over, rx, ry, 4, 123 + i, STYLE_A_STONE)
            elif fi in (4, 5, 6, 7):
                # Kneeling groggy: subtle rising steam puff + 3 crisp warm amber dizzy sparks!
                vfx5.draw_dust_cloud(under, [(PX - 14, PY - 4, 4), (PX + 14, PY - 4, 4)], STYLE_A_DUST)
                ang0 = (fi - 4) * 0.78
                th_dizzy = {"core": np.array([255, 250, 224, 255], np.uint8), "pri": np.array([255, 186, 62, 255], np.uint8), "sec": np.array([218, 108, 48, 255], np.uint8)}
                for k in range(3):
                    a = ang0 + k * 2.094
                    sx = int(PX + math.cos(a) * 17)
                    sy = int(PY - 58 + math.sin(a) * 4)
                    bpe.draw_star_glint(over, sx, sy, radius=3, theme=th_dizzy)
            bodies.append(body); unders.append(under); overs.append(over)
        return bodies, unders, overs

    # 10. 기본 평타 (AutoAttack, 8F) — Design Doc 3.1: 어그로 1순위 전방 좁은 부채꼴 빠른 돌봉 타격
    def p_auto_attack(rig):
        is_f = rig["is_front"]
        if is_f:
            specs = [
                ( 0, 0,  0, +30,  0, -1, -3,  0, 0, False),  # F0: quick pull
                (-1, 0, -1, +56,  1, -2, -5, -1, 0, False),  # F1: compact windup
                ( 2, 0,  1, -18,  2,  0, -4, -1, 0, True),   # F2: fast snap
                ( 4, 0,  2, -64,  4,  2, -6, -2, 1, True),   # F3: HIT★ (narrow front cleave)
                ( 3, 0,  2, -54,  3,  2, -5, -1, 1, True),   # F4: follow
                ( 2, 0,  1, -30,  2,  1, -3,  0, 0, False),  # F5: recover 1
                ( 1, 0,  0, -12,  1,  0, -1,  0, 0, False),  # F6: recover 2
                ( 0, 0,  0,   0,  0,  0,  0,  0, 0, False),  # F7: ready
            ]
        else:
            specs = [
                ( 0, 0,  0, -30,  0, -1, -3,  0, 0, False),
                (-1, 0, -1, -56, -1, -2, -5,  1, 0, False),
                ( 2, 0,  1, -34,  2,  0, +2,  1, 0, False),
                ( 4, 0,  2, -16,  3,  2, +5,  2, 1, False),
                ( 3, 0,  2, -12,  2,  2, +4,  1, 1, False),
                ( 2, 0,  1,  -8,  1,  1, +2,  0, 0, False),
                ( 1, 0,  0,  -4,  0,  0, +1,  0, 0, False),
                ( 0, 0,  0,   0,  0,  0,  0,  0, 0, False),
            ]
        bodies, unders, overs = [], [], []
        for fi, (bdx, bdy, tdy, r_mace, mdx, mdy, sd, sdx, sdy, ov_s) in enumerate(specs):
            body = render_card6_body(
                rig, bdx, bdy, tdy, 0, mdx, mdy, sd, sdx, sdy,
                mace_rot_override=r_mace, mace_over_shield=ov_s,
            )
            under, over = blank(), blank()
            if fi == 3:
                if is_f:
                    vfx5.draw_jagged_slash(over, PX + 10, PY - 22, 34, 18, -32, 86, 5.2, STYLE_A_SMEAR, seed=131, jagged=0.30, sparks=8)
                else:
                    vfx5.draw_jagged_slash(under, PX + 12, PY - 24, 34, 18, 250, 366, 5.2, STYLE_A_SMEAR, seed=131, jagged=0.30, sparks=8)
            elif fi == 4:
                if is_f:
                    vfx5.draw_jagged_slash(over, PX + 11, PY - 21, 32, 16, 10, 84, 2.8, STYLE_A_SMEAR, seed=132, jagged=0.34, sparks=4)
                else:
                    vfx5.draw_jagged_slash(under, PX + 13, PY - 24, 32, 16, 286, 364, 2.8, STYLE_A_SMEAR, seed=132, jagged=0.34, sparks=4)
            bodies.append(body); unders.append(under); overs.append(over)
        return bodies, unders, overs

    # 11. 광장 내려찍기 · 외파 (PlazaDonut, 10F) — Design Doc N4 P2/Hard: Grounded wide brace -> OUTER DONUT shockwave (center safe!)
    def p_plaza_donut(rig):
        is_f = rig["is_front"]
        sh_side = 1 if is_f else -1
        # Distinct grounded wide-arms silhouette so players can read '외파(Outer Donut)' vs '내파(Airborne Leap)' in Hard Late Telegraph!
        specs = [
            (0, 0,  1,  +24, -1 * sh_side,  0,  -4,  1 * sh_side, -1),  # F0: wide coil 1
            (0, 0,  2,  +48, -2 * sh_side, -1,  -8,  3 * sh_side, -2),  # F1: wide brace 2
            (0, 0,  3,  +64, -2 * sh_side, -1, -12,  4 * sh_side, -2),  # F2: wide peak (outer ring telegraph!)
            (0, 0,  3,  +68, -2 * sh_side, -1, -14,  4 * sh_side, -2),  # F3: tension hold
            (0, 0,  4,  -12,  0,            2,  +8,  5 * sh_side,  3),  # F4: OUTER DONUT BLAST★ (grounded stomp!)
            (0, 0,  4,  -14,  0,            2,  +8,  5 * sh_side,  3),  # F5: outer dust & rubble ring 1
            (0, 0,  3,  -10,  0,            1,  +6,  4 * sh_side,  2),  # F6: outer dust ring fade
            (0, 0,  2,   -6,  0,            1,  +4,  2 * sh_side,  1),  # F7: rise 1
            (0, 0,  1,   -2,  0,            0,  +2,  1 * sh_side,  0),  # F8: rise 2
            (0, 0,  0,    0,  0,            0,   0,  0,            0),  # F9: ready
        ]
        bodies, unders, overs = [], [], []
        for fi, (bdx, bdy, tdy, md, mdx, mdy, sd, sdx, sdy) in enumerate(specs):
            body = render_card6_body(rig, bdx, bdy, tdy, md, mdx, mdy, sd, sdx, sdy)
            under, over = blank(), blank()
            if fi in (2, 3):
                # Outer perimeter warning cracks ONLY (center around boss stays clean & safe!)
                for k in range(6):
                    a = (k / 6) * 2 * math.pi + 0.3
                    ox = int(PX + math.cos(a) * 46)
                    oy = int(PY + 1 + math.sin(a) * 14)
                    if 8 <= ox < SZ - 8 and 8 <= oy < SZ - 8:
                        vfx5.draw_cracks(under, ox, oy, 10 if fi == 2 else 13, 140 + k, CRACK_WARN, C_OUT, n_arms=3)
            elif fi == 4:
                # Massive hollow-center OUTER DONUT ring of erupting stone pillars + cel-dust!
                draw_seismic_dust_ring(under, over, PX, PY + 1, 50, 16, 14, 6, seed=145, warm=True)
                for k in range(6):
                    a = (k / 6) * 2 * math.pi + 0.25
                    ox = int(PX + math.cos(a) * 52)
                    oy = int(PY + 2 + math.sin(a) * 16)
                    if 8 <= ox < SZ - 8 and 18 <= oy < SZ - 6:
                        tgt = under if math.sin(a) < 0 else over
                        draw_stone_spike_a(tgt, ox, oy, h=14, half_w=4)
                        vfx5.draw_rubble(tgt, ox, max(8, oy - 16), 3, 146 + k, STYLE_A_STONE)
            elif fi == 5:
                draw_seismic_dust_ring(under, over, PX, PY - 1, 54, 17, 14, 5, seed=147)
                for k in range(6):
                    a = (k / 6) * 2 * math.pi + 0.25
                    ox = int(PX + math.cos(a) * 55)
                    oy = int(PY + 1 + math.sin(a) * 17)
                    if 8 <= ox < SZ - 8 and 18 <= oy < SZ - 6:
                        tgt = under if math.sin(a) < 0 else over
                        draw_stone_spike_a(tgt, ox, oy, h=9, half_w=4)
            elif fi == 6:
                draw_seismic_dust_ring(under, over, PX, PY - 4, 56, 17, 10, 4, seed=148)
            bodies.append(body); unders.append(under); overs.append(over)
        return bodies, unders, overs

    # 12. 방패 충격파 · 교차(×) (ShieldPushX, 10F) — Design Doc N7 Hard: 45° diagonal X-shaped shockwave trenches!
    def p_shield_push_x(rig):
        is_f = rig["is_front"]
        sh_side = 1 if is_f else -1
        specs = [
            (-1, 0, 0,  +6, 0, 0,  -6, -1 * sh_side, -1),
            (-2, 0, 1, +14, 0, 0, -10, -2 * sh_side, -2),
            (-3, 0, 2, +22, 0, 0, -14, -3 * sh_side, -3),
            ( 2, 0, 2,  -8, 0, 1,  +4,  2 * sh_side, -1),
            ( 4, 0, 2, -20, 0, 1, +12,  5 * sh_side,  0),
            ( 4, 0, 2, -16, 0, 1, +10,  5 * sh_side,  1),
            ( 3, 0, 2, -10, 0, 1,  +6,  3 * sh_side,  1),
            ( 2, 0, 1,  -6, 0, 0,  +4,  2 * sh_side,  0),
            ( 1, 0, 0,  -3, 0, 0,  +2,  1 * sh_side,  0),
            ( 0, 0, 0,   0, 0, 0,   0,  0,            0),
        ]
        bodies, unders, overs = [], [], []
        for fi, (bdx, bdy, tdy, md, mdx, mdy, sd, sdx, sdy) in enumerate(specs):
            body = render_card6_body(rig, bdx, bdy, tdy, md, mdx, mdy, sd, sdx, sdy)
            under, over = blank(), blank()
            fwd_lyr = over if is_f else under
            if fi == 3:
                vfx5.draw_jagged_slash(fwd_lyr, PX + bdx + 16, PY - 26, 14, 22, -62, 62, 3.6, STYLE_A_SMEAR, seed=151, jagged=0.30, sparks=6)
            elif fi in (4, 5, 6):
                dx_a = 38 if fi == 4 else (48 if fi == 5 else 50)
                dy_a = 15 if fi == 4 else (18 if fi == 5 else 19)
                cx, cy = PX + bdx, PY + 1
                col_c = CRACK_HOT if fi == 4 else (CRACK_COOL if fi == 5 else CRACK_DARK)
                tmp = Image.new("RGBA", (SZ, SZ), (0, 0, 0, 0))
                d = ImageDraw.Draw(tmp)
                w_tr = 5 if fi == 4 else (4 if fi == 5 else 2)
                p_tl = (max(4, cx - dx_a), max(4, cy - dy_a))
                p_br = (min(SZ - 5, cx + dx_a), min(SZ - 5, cy + dy_a))
                p_bl = (max(4, cx - dx_a), min(SZ - 5, cy + dy_a))
                p_tr = (min(SZ - 5, cx + dx_a), max(4, cy - dy_a))
                d.line([p_tl, p_br], fill=C_OUT, width=w_tr + 2)
                d.line([p_tl, p_br], fill=col_c, width=w_tr)
                d.line([p_bl, p_tr], fill=C_OUT, width=w_tr + 2)
                d.line([p_bl, p_tr], fill=col_c, width=w_tr)
                ca = np.array(tmp); under[ca[:, :, 3] >= 128] = ca[ca[:, :, 3] >= 128]
                r_p = 6 if fi == 4 else (5 if fi == 5 else 3)
                vfx5.draw_dust_cloud(under, [p_tl + (r_p,), p_tr + (r_p,)], STYLE_A_DUST)
                vfx5.draw_dust_cloud(over, [p_bl + (r_p,), p_br + (r_p,)], STYLE_A_DUST)
                if fi == 4:
                    vfx5.draw_jagged_slash(fwd_lyr, PX + bdx + 20, PY - 26, 16, 25, -70, 70, 5.2, STYLE_A_AMBER_ARC, seed=152, jagged=0.34, sparks=10)
            bodies.append(body); unders.append(under); overs.append(over)
        return bodies, unders, overs

    # 13. 광장 붕괴 (EnrageCollapse, 12F) — Design Doc 3.1 & 7.1: 5:00 하드 전멸기 (10초 시전 -> 전장 대붕괴!)
    def p_enrage_collapse(rig):
        is_f = rig["is_front"]
        sgn = 1.0 if is_f else -1.0
        ds = 1 if is_f else -1
        specs = [
            (0, 0,  0,  +45, ds,     -1,  -5,  1 * ds, -1, False),  # F0: gather 1
            (0, 0, -1,  +92, 2 * ds, -2, -10,  2 * ds, -2, False),  # F1: raise 2
            (0, 0, -2, +124, 2 * ds, -3, -14,  3 * ds, -3, False),  # F2: channel 1
            (0, 0, -2, +128, 2 * ds, -3, -15,  3 * ds, -3, False),  # F3: channel 2 (tremors build!)
            (0, 0, -2, +128, 2 * ds, -3, -15,  3 * ds, -3, False),  # F4: channel 3 (plaza splits!)
            (0, 0, -1, +126, 2 * ds, -3, -12,  3 * ds, -2, False),  # F5: apex tension
            (0, 0,  2,  -20 if not is_f else -36, 3 * ds, 2, +4, 2 * ds, 2, is_f),   # F6: violent downward plunge
            (0, 0,  5,  -20 if not is_f else -72, 4 * ds, 3, +10, 3 * ds, 3, is_f),  # F7: CATACLYSM WIPE★
            (0, 0,  5,  -18 if not is_f else -74, 4 * ds, 3, +10, 3 * ds, 3, is_f),  # F8: plaza collapse wave 1
            (0, 0,  4,  -14 if not is_f else -56, 3 * ds, 2, +8, 2 * ds, 2, is_f),   # F9: collapse wave 2
            (0, 0,  2,   -8 if not is_f else -28, 2 * ds, 1, +4, 1 * ds, 1, False),  # F10: dust settle
            (0, 0,  0,    0, 0,       0,   0,  0,       0, False),                   # F11: ready
        ]
        bodies, unders, overs = [], [], []
        for fi, (bdx, bdy, tdy, r_mace_raw, mdx, mdy, sd, sdx, sdy, ov_s) in enumerate(specs):
            r_mace = (sgn * r_mace_raw) if fi <= 5 else r_mace_raw
            body = render_card6_body(
                rig, bdx, bdy, tdy, 0, mdx, mdy, sd, sdx, sdy,
                mace_rot_override=r_mace, mace_over_shield=ov_s,
            )
            under, over = blank(), blank()
            if fi in (2, 3, 4, 5):
                rad = 22 + (fi - 2) * 10
                vfx5.draw_cracks(under, PX, PY + 1, rad, 160, CRACK_WARN if fi >= 4 else CRACK_HOT, C_OUT, n_arms=8)
                if fi >= 4:
                    vfx5.draw_dust_cloud(under, [(PX - rad + 8, PY, 5), (PX + rad - 8, PY, 5)], STYLE_A_DUST_WARM)
                    draw_wind_line_a(under, PX - 26, PY - 6, PX - 26, PY - 46, w=2, warm=True)
                    draw_wind_line_a(under, PX + 26, PY - 6, PX + 26, PY - 46, w=2, warm=True)
            elif fi == 7:
                # CATACLYSM: full-canvas 10-arm cracks + erupting perimeter stone spikes + massive dust blast!
                vfx5.draw_cracks(under, PX, PY + 1, 58, 161, CRACK_WARN, C_OUT, n_arms=10)
                draw_seismic_dust_ring(under, over, PX, PY, 42, 14, 14, 8, seed=162, warm=True)
                for sx, sy, sh in [(16, PY + 2, 20), (34, PY - 2, 16), (94, PY - 2, 16), (112, PY + 2, 20)]:
                    draw_stone_spike_a(over, sx, sy, h=sh, half_w=5)
                for i, (rx, ry) in enumerate([(22, PY - 36), (106, PY - 38), (44, PY - 50), (84, PY - 48), (64, PY - 60)]):
                    vfx5.draw_rubble(over, rx, ry, 5 if i < 2 else 4, 163 + i, STYLE_A_STONE)
            elif fi == 8:
                vfx5.draw_cracks(under, PX, PY + 1, 60, 161, CRACK_HOT, C_OUT, n_arms=10)
                draw_seismic_dust_ring(under, over, PX, PY - 4, 54, 17, 16, 7, seed=168, warm=True)
                for sx, sy, sh in [(14, PY + 2, 16), (34, PY - 2, 12), (94, PY - 2, 12), (114, PY + 2, 16)]:
                    draw_stone_spike_a(over, sx, sy, h=sh, half_w=5)
                for i, (rx, ry) in enumerate([(14, PY - 46), (114, PY - 48), (38, PY - 60), (90, PY - 58)]):
                    vfx5.draw_rubble(over, rx, ry, 4, 163 + i, STYLE_A_STONE)
            elif fi == 9:
                vfx5.draw_cracks(under, PX, PY + 1, 56, 161, CRACK_COOL, C_OUT, n_arms=8)
                draw_seismic_dust_ring(under, over, PX, PY - 8, 56, 18, 12, 5, seed=169)
            elif fi == 10:
                draw_seismic_dust_ring(under, over, PX, PY - 12, 54, 16, 8, 4, seed=170)
            bodies.append(body); unders.append(under); overs.append(over)
        return bodies, unders, overs

    # 14. 처치 / 석상 붕괴 (Death, 10F) — Design Doc 3.2: HP 0% 처치 모션 (비틀거림 -> 무릎 꿇기 -> 옆으로 쓰러져 광장 바닥에 안착!)
    def p_death(rig):
        is_f = rig["is_front"]
        ds = 1 if is_f else -1
        # (bdx, bdy, tdy, md, mdx, mdy, sd, sdx, sdy, kneel, whole_rot_deg)
        specs = [
            (-2, 0, -1, +16,  0, -1,  -8, -2 * ds, -1, False,  -6.0),  # F0: fatal recoil
            (-4, 0,  0,  +8,  0,  0,  -4, -1 * ds,  0, False, -11.0),  # F1: stagger back
            (-1, 0,  2, -10,  0,  2,  +4,  0,       2, True,    0.0),  # F2: drop to knees
            ( 1, 0,  3, -18,  1,  3,  +8,  1 * ds,  3, True,  +14.0),  # F3: slump forward-right
            ( 2, 0,  3, -24,  1,  4, +12,  1 * ds,  4, True,  +34.0),  # F4: tipping over
            ( 3, 0,  4, -30,  2,  4, +16,  2 * ds,  4, True,  +60.0),  # F5: falling onto plaza
            ( 3, 1,  4, -34,  2,  4, +18,  2 * ds,  4, True,  +83.0),  # F6: CRASH DOWN★ (flat on floor!)
            ( 3, 0,  4, -36,  2,  4, +20,  2 * ds,  4, True,  +86.0),  # F7: tiny settle bounce
            ( 3, 1,  4, -36,  2,  4, +20,  2 * ds,  4, True,  +86.0),  # F8: settled (dust fades)
            ( 3, 1,  4, -36,  2,  4, +20,  2 * ds,  4, True,  +86.0),  # F9: motionless defeated colossus
        ]
        bodies, unders, overs = [], [], []
        for fi, (bdx, bdy, tdy, md, mdx, mdy, sd, sdx, sdy, kneel, wrot) in enumerate(specs):
            body = render_card6_body(
                rig, bdx, bdy, tdy, md, mdx, mdy, sd, sdx, sdy,
                kneel=kneel, whole_rot_deg=wrot,
            )
            under, over = blank(), blank()
            if fi == 2:
                vfx5.draw_dust_cloud(under, [(PX - 12, PY + 1, 4), (PX + 12, PY + 1, 4)], STYLE_A_DUST)
            elif fi == 6:
                vfx5.draw_cracks(under, PX + 4, PY + 1, 40, 181, CRACK_COOL, C_OUT, n_arms=8)
                draw_seismic_dust_ring(under, over, PX + 3, PY, 36, 11, 12, 7, seed=182)
                for i, (rx, ry) in enumerate([(PX - 28, PY - 14), (PX + 32, PY - 16), (PX - 12, PY - 26), (PX + 16, PY - 24)]):
                    vfx5.draw_rubble(over, rx, ry, 4, 183 + i, STYLE_A_STONE)
            elif fi == 7:
                vfx5.draw_cracks(under, PX + 4, PY + 1, 42, 181, CRACK_DARK, C_OUT, n_arms=6)
                draw_seismic_dust_ring(under, over, PX + 3, PY - 3, 44, 13, 10, 5, seed=184)
            elif fi == 8:
                draw_seismic_dust_ring(under, over, PX + 3, PY - 6, 48, 13, 6, 4, seed=185)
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
            "slug": "04_plaza_slam", "key": "4", "ko": "광장 내려찍기·내파", "en": "PlazaSlamIn",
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
            "slug": "07_shield_push", "key": "7", "ko": "방패 충격파(+)", "en": "ShieldPushPlus",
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
        {
            "slug": "10_auto_attack", "key": "0", "ko": "기본 평타", "en": "AutoAttack",
            "fps": 14.0, "hit_frame": 3, "air_frames": [],
            "phases": ["F0 Pull", "F1 Wind", "F2 Snap", "F3 HIT★", "F4 Follow", "F5 Rec1", "F6 Rec2", "F7 Ready"],
            "fn": p_auto_attack,
        },
        {
            "slug": "11_plaza_donut", "key": "Z", "ko": "광장 내려찍기·외파", "en": "PlazaDonutOut",
            "fps": 13.0, "hit_frame": 4, "air_frames": [],
            "phases": ["F0 Wide1", "F1 Wide2", "F2 Warn", "F3 Hold", "F4 DONUT★", "F5 Outer1", "F6 Fade", "F7 Rise1", "F8 Rise2", "F9 Ready"],
            "fn": p_plaza_donut,
        },
        {
            "slug": "12_shield_push_x", "key": "X", "ko": "방패 충격파(×) H", "en": "ShieldPushX H", "hard_only": True,
            "fps": 13.0, "hit_frame": 4, "air_frames": [],
            "phases": ["F0 Draw", "F1 Twist", "F2 Charge", "F3 Bash", "F4 CROSS×★", "F5 Surge", "F6 Fade", "F7 Back1", "F8 Back2", "F9 Ready"],
            "fn": p_shield_push_x,
        },
        {
            "slug": "13_enrage_collapse", "key": "C", "ko": "광장 붕괴(전멸기) H", "en": "EnrageCollapse H", "hard_only": True,
            "fps": 11.0, "hit_frame": 7, "air_frames": [],
            "phases": ["F0 Lift", "F1 Raise", "F2 Ch1", "F3 Ch2", "F4 Ch3", "F5 Apex", "F6 Drop", "F7 WIPE★", "F8 Ruin1", "F9 Ruin2", "F10 Dust", "F11 Ready"],
            "fn": p_enrage_collapse,
        },
        {
            "slug": "14_death", "key": "V", "ko": "처치 붕괴", "en": "Death",
            "fps": 10.0, "hit_frame": 6, "air_frames": [],
            "phases": ["F0 Recoil", "F1 Stag", "F2 Kneel", "F3 Slump", "F4 Tip", "F5 Fall", "F6 CRASH★", "F7 Down1", "F8 Down2", "F9 Dead"],
            "fn": p_death,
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

    # 3. ALL 14 Official Stage 1 Normal Patterns (Dual-Layer Unity Export)
    rig_fr = build_card6_rig(base_fr, is_front=True)
    rig_br = build_card6_rig(base_br, is_front=False)
    all_results = build_all_14_patterns(rig_fr, rig_br)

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
        "vfxStyle": "Style A (Confirmed): Physical Stone, Branching Fissures, Cel-Shaded Dust & Steel Kinetic Smear (#211b2b rim)",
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
            "hardOnly": bool(pt.get("hard_only", False)),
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
        print(f"  [PATTERN {pt['key']}/14 OK] {slug} ({pt['ko']}, {len(res['fr_vfx'])}F) -> Patterns/Body/ + Patterns/VFX/ (0% baked!)")

    (pat_root / "patterns_manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8"
    )

    # 4. Inspection Contact Sheets (Composite + Pure Body Only + Pure VFX Only)
    old_preview = OUT_DIR / "Preview-Stage1-Party8-All9Patterns.png"
    if old_preview.exists():
        old_preview.unlink()
    preview_path = OUT_DIR / "Preview-Stage1-Party8-All14Patterns.png"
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
