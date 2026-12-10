"""
Official Production Builder for Stage 1 Boss ("마을 수호 석상" — Village Guardian Statue)
Locked to USER-APPROVED Proposal 4 ("시안 4 · 로얄 성광 백자 석상 / Royal Astral-Gilded Sanctuary Statue"):
  - Approved Front & Back pixel art extracted cleanly onto unified 96x96 RGBA (foot pivot 48, 86; 1:1 parity with 24x24 heroes)
  - 4 Canonical Diagonal Directions: front_right (FR), front_left (FL), back_left (BL), back_right (BR)
  - Articulated Idle-4F (5fps, boots locked y=86, torso/wing heave + astral glint)
  - Articulated Walk-4F (6fps, alternating heavy stone march + dust puffs)
  - All 12 Signature Boss Pattern Animations (128x128 native, 4-dir, 6 Normal + 6 Hard)
  - Master 4-Dir Sheet, 12-Pattern Overview Sheet, Live 1:1 Village Square Diorama GIF/PNG, & Interactive HTML Viewer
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

import build_stage1_5proposals as p5
import stage1_patterns as pt
import stage1_sprites as sp

REPO_ROOT = Path(__file__).resolve().parents[3]
OUT_ROOT = REPO_ROOT / "Boss-Production" / "Stage1-Guardian-Sephiria"
RAW_DIR = OUT_ROOT / "Proposals-5Styles" / "Raw"
CHAR_SEPH_ROOT = p5.CHAR_SEPH_ROOT

CANVAS = 96
FOOT_X = 48
FOOT_Y = 86
IDLE_FPS = 5.0
WALK_FPS = 6.0


def load_font(size: int, bold: bool = False):
    return p5.load_font(size, bold=bold)


def png_b64(im: Image.Image) -> str:
    return p5.png_b64(im)


def count_colors(im: Image.Image) -> int:
    return p5.count_colors(im)


def save_4dir_sheet(frames_by_dir: dict[str, list[Image.Image]], out_path: Path):
    sample = frames_by_dir["front_right"][0]
    w, h = sample.size
    n = len(frames_by_dir["front_right"])
    sheet = Image.new("RGBA", (w * n, h * 4), (0, 0, 0, 0))
    for ri, (dk, _, _) in enumerate(sp.DIRS):
        for ci, im in enumerate(frames_by_dir[dk]):
            sheet.paste(im, (ci * w, ri * h))
    out_path.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out_path)


def save_gif(frames: list[Image.Image], out_path: Path, fps: float, scale: int = 2, bg=(68, 60, 52, 255)):
    out_path.parent.mkdir(parents=True, exist_ok=True)
    gif_frames = []
    for f in frames:
        w, h = f.size
        canvas = Image.new("RGBA", (w, h), bg)
        canvas.alpha_composite(f, (0, 0))
        scaled = canvas.resize((w * scale, h * scale), Image.Resampling.NEAREST)
        gif_frames.append(scaled.convert("P", palette=Image.Palette.ADAPTIVE, colors=128))
    gif_frames[0].save(
        out_path,
        save_all=True,
        append_images=gif_frames[1:],
        duration=int(round(1000.0 / fps)),
        loop=0,
        optimize=True,
    )


# =============================================================================
# 1. ARTICULATED IDLE-4F & WALK-4F FROM APPROVED PROPOSAL 4 SPRITES
# =============================================================================

def shift_band(arr: np.ndarray, y0: int, y1: int, dx: int, dy: int) -> np.ndarray:
    out = np.zeros_like(arr)
    h, w = arr.shape[:2]
    for y in range(max(0, y0), min(h, y1)):
        ny = y + dy
        if 0 <= ny < h:
            for x in range(w):
                if arr[y, x, 3] > 0:
                    nx = x + dx
                    if 0 <= nx < w:
                        out[ny, nx] = arr[y, x]
    return out


def make_idle_frame(base_im: Image.Image, fi: int, is_hard: bool) -> Image.Image:
    """
    Crisp grounded Idle-4F (boots locked y=86!):
      - Upper torso/shoulders/head/wings heave smoothly (0, -1, 0, +1)
      - Hard wings subtly breathe outward ±1px on inhale/exhale
      - Subtle astral gold/violet pixel glint on chest/star!
    """
    arr = np.array(base_im)
    h, w = arr.shape[:2]
    # Split legs vs upper body around knee/ankle height so feet never float!
    split_y = FOOT_Y - (14 if not is_hard else 16)
    dy_map = [0, -1, 0, 1]
    udy = dy_map[fi]

    out = np.zeros_like(arr)
    # 1. Lower legs/boots locked on ground
    out[split_y:, :] = arr[split_y:, :]
    # 2. If upper lifts -1px, duplicate bridge row so no horizontal tear opens!
    if udy < 0:
        out[split_y - 1:split_y, :] = arr[split_y:split_y + 1, :]
    # 3. Upper body shifted cleanly
    upper = shift_band(arr, 0, split_y + (1 if udy > 0 else 0), 0, udy)
    m = upper[:, :, 3] > 0
    out[m] = upper[m]

    # 4. Hard Gargoyle subtle wing-tip breath & violet core pulse
    if is_hard and fi in (1, 3):
        # Soft outer wing-tip 1px horizontal flare on inhale (fi==1)
        flare = 1 if fi == 1 else 0
        if flare:
            left_wing = shift_band(arr, 10, split_y - 4, -1, -1)
            right_wing = shift_band(arr, 10, split_y - 4, 1, -1)
            lm = (left_wing[:, :, 3] > 0) & (np.arange(w)[None, :] < 24)
            rm = (right_wing[:, :, 3] > 0) & (np.arange(w)[None, :] > w - 24)
            out[lm] = left_wing[lm]
            out[rm] = right_wing[rm]

    # 5. Subtle 1px golden specular star twinkle on frame 1
    if fi == 1:
        # Find brightest gold/violet pixel in upper chest region and add crisp shine twinkle
        sub = out[split_y - 28:split_y - 6, 30:66]
        r, g, b, a = sub[:, :, 0].astype(int), sub[:, :, 1].astype(int), sub[:, :, 2].astype(int), sub[:, :, 3]
        gold_m = (a > 0) & (r > 215) & (g > 175) & (b < 140)
        ys, xs = np.where(gold_m)
        if len(xs) > 0:
            gy = int(ys[len(ys) // 2]) + (split_y - 28)
            gx = int(xs[len(xs) // 2]) + 30
            out[gy, gx] = (255, 255, 232, 255)

    return Image.fromarray(out, "RGBA")


def make_walk_frame(base_im: Image.Image, fi: int, is_hard: bool) -> Image.Image:
    """
    Weighty 4-frame stone march walk cycle:
      0: Left-half leg steps forward (+1x, 0y), right-half leg lifts back (-1x, -2y), torso leans +1x
      1: Passing heave (upper -2y, legs centered)
      2: Right-half leg steps forward (+1x, 0y), left-half leg lifts back (-1x, -2y), torso leans -1x
      3: Heavy stone settle (upper +1y, subtle dust puff at boots!)
    """
    arr = np.array(base_im)
    h, w = arr.shape[:2]
    split_y = FOOT_Y - (16 if not is_hard else 18)
    mid_x = FOOT_X

    out = np.zeros_like(arr)
    # Split lower body into left & right leg halves
    left_leg = np.zeros_like(arr)
    right_leg = np.zeros_like(arr)
    left_leg[split_y:, :mid_x] = arr[split_y:, :mid_x]
    right_leg[split_y:, mid_x:] = arr[split_y:, mid_x:]

    if fi == 0:
        l_dx, l_dy, r_dx, r_dy, u_dx, u_dy = 2, 0, -2, -2, 1, 0
    elif fi == 1:
        l_dx, l_dy, r_dx, r_dy, u_dx, u_dy = 0, -1, 0, -1, 0, -2
    elif fi == 2:
        l_dx, l_dy, r_dx, r_dy, u_dx, u_dy = -2, -2, 2, 0, -1, 0
    else:
        l_dx, l_dy, r_dx, r_dy, u_dx, u_dy = 0, 0, 0, 0, 0, 1

    ll = shift_band(left_leg, split_y, h, l_dx, l_dy)
    rl = shift_band(right_leg, split_y, h, r_dx, r_dy)
    # Bridge row to avoid gap when torso rises
    if u_dy < 0:
        br = shift_band(arr, split_y - 1, split_y + 1, u_dx, -1)
        out[br[:, :, 3] > 0] = br[br[:, :, 3] > 0]
    out[rl[:, :, 3] > 0] = rl[rl[:, :, 3] > 0]
    out[ll[:, :, 3] > 0] = ll[ll[:, :, 3] > 0]

    upper = shift_band(arr, 0, split_y + 1, u_dx, u_dy)
    out[upper[:, :, 3] > 0] = upper[upper[:, :, 3] > 0]

    # Tiny crisp stone dust puffs on stomp contact frames (0, 2, 3)
    if fi in (0, 2, 3):
        dx_p = FOOT_X - 10 if fi == 0 else (FOOT_X + 10 if fi == 2 else FOOT_X)
        for ox, oy, col in [(-3, -1, (226, 214, 198, 210)), (-1, -2, (240, 230, 216, 220)), (2, -1, (196, 184, 170, 190))]:
            px, py = dx_p + ox, FOOT_Y + oy
            if 0 <= px < w and 0 <= py < h and out[py, px, 3] == 0:
                out[py, px] = col

    return Image.fromarray(out, "RGBA")


# =============================================================================
# 2. PROPOSAL 4 — 12 SIGNATURE PATTERN ANIMATIONS (128x128, 4-dir!)
# =============================================================================

def transform_p4(arr96: np.ndarray, dx: int = 0, dy: int = 0, sx: float = 1.0, sy: float = 1.0, lean: int = 0, rot_deg: float = 0.0, tint_rgb=None, tint_str: float = 0.0) -> np.ndarray:
    """Pixel-exact transform of 96x96 Proposal 4 boss sprite placed foot-aligned (64, 106) into 128x128."""
    im = Image.fromarray(arr96, "RGBA")
    if abs(rot_deg) > 0.5:
        im = im.rotate(rot_deg, resample=Image.Resampling.NEAREST, center=(FOOT_X, FOOT_Y - 12))
    if abs(sx - 1.0) > 0.01 or abs(sy - 1.0) > 0.01:
        nw = max(16, int(round(arr96.shape[1] * sx)))
        nh = max(16, int(round(arr96.shape[0] * sy)))
        im = im.resize((nw, nh), Image.Resampling.NEAREST)
    sa = np.array(im)
    if lean != 0:
        out = np.zeros_like(sa)
        hh, ww = sa.shape[:2]
        for y in range(hh):
            sh = int(round(lean * (1.0 - y / max(hh - 1, 1))))
            for x in range(ww):
                nx = x + sh
                if 0 <= nx < ww:
                    out[y, nx] = sa[y, x]
        sa = out
    if tint_rgb is not None and tint_str > 0.0:
        m = sa[:, :, 3] > 0
        lum = (sa[:, :, 0].astype(np.float32) + sa[:, :, 1] + sa[:, :, 2]) / 3.0
        interior = m & (lum > 46)
        for c in range(3):
            sa[:, :, c][interior] = np.clip(
                np.round(sa[:, :, c][interior] * (1.0 - tint_str) + tint_rgb[c] * tint_str), 0, 255
            ).astype(np.uint8)
    out128 = pt.new_sbuf()
    oh, ow = sa.shape[:2]
    fx = int(round(ow * 0.5))
    fy = int(round(oh * (FOOT_Y / CANVAS)))
    pt.alpha_over_buf(out128, sa, pt.FOOT_X - fx + dx, pt.FOOT_Y - fy + dy)
    return out128


def render_p4_normal_pattern(base_arr: np.ndarray, pattern_id: str) -> list[np.ndarray]:
    frames: list[np.ndarray] = []

    if pattern_id == "01_punishment_smash":
        specs = [
            (-5,  0, 0.96, 1.05, -5,  8.0, "windup1"),
            (-7, -3, 0.94, 1.08, -7, 13.0, "windup2"),
            ( 5, -1, 1.04, 1.02,  6, -8.0, "swing"),
            ( 9,  3, 1.12, 0.89,  8, -11.0, "impact"),
            ( 6,  1, 1.05, 0.96,  4, -5.0, "after"),
            ( 2,  0, 1.00, 1.00,  0,  0.0, "rec"),
        ]
        for dx, dy, sx, sy, lean, rot, ph in specs:
            c = pt.new_sbuf()
            pt.draw_shadow_ell(c, pt.FOOT_X + dx, pt.FOOT_Y + 1, 24, 7)
            if ph in ("impact", "after"):
                pt.draw_ground_cracks(c, pt.FOOT_X + 26, pt.FOOT_Y - 2, 24 if ph == "impact" else 28, 6)
                pt.draw_ring_ell(c, pt.FOOT_X + 26, pt.FOOT_Y - 2, 26 if ph == "impact" else 32, 10 if ph == "impact" else 13, 2, pt.VFX_GOLD if ph == "impact" else pt.VFX_GOLD_S)
            tint = (255, 228, 132) if ph == "windup2" else None
            pt.alpha_over_buf(c, transform_p4(base_arr, dx, dy, sx, sy, lean, rot, tint, 0.24 if tint else 0.0))
            if ph == "windup2":
                pt.draw_star_burst(c, pt.FOOT_X - 8, pt.FOOT_Y - 58, 12, pt.VFX_WHITE, pt.VFX_GOLD_L, pt.VFX_GOLD)
            elif ph == "swing":
                pt.draw_arc_smear(c, pt.FOOT_X + 8, pt.FOOT_Y - 30, 34, 36, -108, 28, 5, pt.VFX_WHITE, pt.VFX_GOLD_L, pt.VFX_GOLD)
            elif ph == "impact":
                pt.draw_star_burst(c, pt.FOOT_X + 28, pt.FOOT_Y - 8, 19, pt.VFX_WHITE, pt.VFX_GOLD_L, pt.VFX_GOLD)
                pt.draw_dust_puff(c, pt.FOOT_X + 10, pt.FOOT_Y - 2, 6)
                pt.draw_dust_puff(c, pt.FOOT_X + 44, pt.FOOT_Y - 3, 7)
            elif ph == "after":
                pt.draw_dust_puff(c, pt.FOOT_X + 8, pt.FOOT_Y - 6, 5)
                pt.draw_dust_puff(c, pt.FOOT_X + 48, pt.FOOT_Y - 7, 5)
            frames.append(c)

    elif pattern_id == "02_club_sweep":
        specs = [
            (-6, 0, 0.96, 1.04, -6,  7.0, "coil"),
            (-8, 1, 0.95, 1.05, -8, 10.0, "hold"),
            ( 7, 0, 1.10, 0.93,  7, -9.0, "cleave1"),
            (10, 0, 1.08, 0.94,  8, -11.0, "cleave2"),
            ( 5, 0, 1.02, 0.98,  3, -4.0, "follow"),
            ( 1, 0, 1.00, 1.00,  0,  0.0, "rec"),
        ]
        for dx, dy, sx, sy, lean, rot, ph in specs:
            c = pt.new_sbuf()
            pt.draw_shadow_ell(c, pt.FOOT_X + dx, pt.FOOT_Y + 1, 25, 7)
            pt.alpha_over_buf(c, transform_p4(base_arr, dx, dy, sx, sy, lean, rot))
            if ph == "hold":
                pt.draw_star_burst(c, pt.FOOT_X - 24, pt.FOOT_Y - 28, 10, pt.VFX_WHITE, pt.VFX_GOLD_L, pt.VFX_GOLD)
            elif ph == "cleave1":
                pt.draw_arc_smear(c, pt.FOOT_X + 6, pt.FOOT_Y - 24, 48, 20, -150, 38, 6, pt.VFX_WHITE, pt.VFX_GOLD_L, pt.VFX_GOLD)
                pt.draw_dust_puff(c, pt.FOOT_X - 22, pt.FOOT_Y - 2, 5)
            elif ph == "cleave2":
                pt.draw_arc_smear(c, pt.FOOT_X + 10, pt.FOOT_Y - 24, 50, 22, -58, 86, 5, pt.VFX_GOLD_W, pt.VFX_GOLD, pt.VFX_NAVY_L)
                pt.draw_star_burst(c, pt.FOOT_X + 46, pt.FOOT_Y - 18, 13, pt.VFX_WHITE, pt.VFX_GOLD_L, pt.VFX_GOLD)
                pt.draw_dust_puff(c, pt.FOOT_X + 42, pt.FOOT_Y - 2, 6)
            elif ph == "follow":
                pt.draw_arc_smear(c, pt.FOOT_X + 12, pt.FOOT_Y - 24, 46, 18, 12, 82, 2, pt.VFX_GOLD_L, pt.VFX_GOLD_S, pt.VFX_NAVY)
            frames.append(c)

    elif pattern_id == "03_shield_shockwave":
        specs = [
            (0, -3, 0.96, 1.06, -2,  4.0, "lift1"),
            (0, -6, 0.94, 1.08, -3,  6.0, "lift2"),
            (3,  3, 1.10, 0.90,  4, -6.0, "slam"),
            (3,  2, 1.06, 0.93,  2, -3.0, "wave1"),
            (2,  1, 1.02, 0.98,  1, -1.0, "wave2"),
            (0,  0, 1.00, 1.00,  0,  0.0, "rec"),
        ]
        for dx, dy, sx, sy, lean, rot, ph in specs:
            c = pt.new_sbuf()
            pt.draw_shadow_ell(c, pt.FOOT_X + dx, pt.FOOT_Y + 1, 25, 7)
            if ph in ("slam", "wave1", "wave2"):
                r_len = 28 if ph == "slam" else (48 if ph == "wave1" else 56)
                hw = 5 if ph == "slam" else (4 if ph == "wave1" else 2)
                pt.draw_beam(c, pt.FOOT_X - r_len, pt.FOOT_Y - 2, pt.FOOT_X + r_len, pt.FOOT_Y - 2, hw, pt.VFX_WHITE if ph == "slam" else pt.VFX_GOLD_L, pt.VFX_NAVY_L, pt.VFX_NAVY)
                pt.draw_beam(c, pt.FOOT_X, pt.FOOT_Y - 2 - int(r_len * 0.45), pt.FOOT_X, pt.FOOT_Y - 2 + int(r_len * 0.45), hw, pt.VFX_WHITE if ph == "slam" else pt.VFX_GOLD_L, pt.VFX_NAVY_L, pt.VFX_NAVY)
                pt.draw_ring_ell(c, pt.FOOT_X + 8, pt.FOOT_Y - 2, r_len // 2, max(6, r_len // 5), 2, pt.VFX_GOLD_L if ph != "wave2" else pt.VFX_GOLD_S)
            tint = (128, 182, 255) if ph == "lift2" else None
            pt.alpha_over_buf(c, transform_p4(base_arr, dx, dy, sx, sy, lean, rot, tint, 0.24 if tint else 0.0))
            if ph == "lift2":
                pt.draw_star_burst(c, pt.FOOT_X + 16, pt.FOOT_Y - 48, 12, pt.VFX_WHITE, pt.VFX_NAVY_L, pt.VFX_GOLD)
            elif ph == "slam":
                pt.draw_star_burst(c, pt.FOOT_X + 18, pt.FOOT_Y - 4, 17, pt.VFX_WHITE, pt.VFX_GOLD_L, pt.VFX_NAVY_L)
            frames.append(c)

    elif pattern_id == "04_plaza_slam":
        specs = [
            (0,   2, 1.06, 0.93, -1,  3.0, "crouch"),
            (0,  -9, 0.93, 1.08, -2,  6.0, "leap1"),
            (0, -16, 0.92, 1.10, -2,  8.0, "apex"),
            (2,   4, 1.14, 0.86,  4, -6.0, "center_hit"),
            (2,   2, 1.08, 0.92,  2, -3.0, "ring1"),
            (1,   1, 1.04, 0.96,  1, -1.0, "ring2"),
            (0,   0, 1.01, 0.99,  0,  0.0, "ring3"),
            (0,   0, 1.00, 1.00,  0,  0.0, "rec"),
        ]
        for dx, dy, sx, sy, lean, rot, ph in specs:
            c = pt.new_sbuf()
            sh_r = 16 if ph in ("leap1", "apex") else 26
            pt.draw_shadow_ell(c, pt.FOOT_X + dx, pt.FOOT_Y + 1, sh_r, 6 if sh_r < 20 else 8)
            if ph == "center_hit":
                pt.draw_ring_ell(c, pt.FOOT_X, pt.FOOT_Y - 1, 28, 12, 4, pt.VFX_GOLD_L, (244, 190, 66, 82))
                pt.draw_ground_cracks(c, pt.FOOT_X, pt.FOOT_Y - 1, 26, 8)
            elif ph == "ring1":
                pt.draw_ground_cracks(c, pt.FOOT_X, pt.FOOT_Y - 1, 30, 8)
                pt.draw_ring_ell(c, pt.FOOT_X, pt.FOOT_Y - 1, 42, 17, 5, pt.VFX_GOLD, (255, 232, 128, 45))
                pt.draw_ring_ell(c, pt.FOOT_X, pt.FOOT_Y - 1, 24, 10, 2, pt.VFX_GOLD_S)
            elif ph == "ring2":
                pt.draw_ring_ell(c, pt.FOOT_X, pt.FOOT_Y - 1, 56, 22, 6, pt.VFX_GOLD_L)
                pt.draw_ring_ell(c, pt.FOOT_X, pt.FOOT_Y - 1, 44, 17, 2, pt.VFX_RED_L)
            elif ph == "ring3":
                pt.draw_ring_ell(c, pt.FOOT_X, pt.FOOT_Y - 1, 60, 24, 3, pt.VFX_GOLD_S)
            pt.alpha_over_buf(c, transform_p4(base_arr, dx, dy, sx, sy, lean, rot))
            if ph == "center_hit":
                pt.draw_star_burst(c, pt.FOOT_X + 6, pt.FOOT_Y - 6, 18, pt.VFX_WHITE, pt.VFX_GOLD_L, pt.VFX_GOLD)
                pt.draw_dust_puff(c, pt.FOOT_X - 24, pt.FOOT_Y - 2, 7)
                pt.draw_dust_puff(c, pt.FOOT_X + 26, pt.FOOT_Y - 2, 7)
            elif ph in ("ring1", "ring2"):
                pt.draw_dust_puff(c, pt.FOOT_X - 42, pt.FOOT_Y - 4, 6)
                pt.draw_dust_puff(c, pt.FOOT_X + 44, pt.FOOT_Y - 4, 6)
            frames.append(c)

    elif pattern_id == "05_gate_charge":
        specs = [
            (-8,  1, 1.05, 0.94,  3, -4.0, "brace"),
            (-10, 1, 1.06, 0.93,  5, -6.0, "counter_glint"),
            ( 6,  0, 1.11, 0.92,  8, -8.0, "dash1"),
            (13,  0, 1.13, 0.91, 10, -9.0, "dash2"),
            ( 9,  1, 1.06, 0.95,  4, -4.0, "brake"),
            ( 3,  0, 1.00, 1.00,  0,  0.0, "rec"),
        ]
        for dx, dy, sx, sy, lean, rot, ph in specs:
            c = pt.new_sbuf()
            pt.draw_shadow_ell(c, pt.FOOT_X + dx, pt.FOOT_Y + 1, 25, 7)
            if ph in ("dash1", "dash2"):
                ghost = transform_p4(base_arr, dx - 16, dy, sx, sy, lean, rot, (255, 224, 120), 0.72)
                ghost[:, :, 3] = (ghost[:, :, 3].astype(np.float32) * 0.42).astype(np.uint8)
                pt.alpha_over_buf(c, ghost)
                for ly in (-46, -32, -18, -8):
                    sp.line_px(c, pt.FOOT_X + dx - 44, pt.FOOT_Y + ly, pt.FOOT_X + dx - 14, pt.FOOT_Y + ly, pt.VFX_GOLD_L, thick=2)
            tint = (255, 232, 128) if ph == "counter_glint" else None
            pt.alpha_over_buf(c, transform_p4(base_arr, dx, dy, sx, sy, lean, rot, tint, 0.34 if tint else 0.0))
            if ph == "counter_glint":
                pt.draw_ring_ell(c, pt.FOOT_X + dx + 14, pt.FOOT_Y - 28, 20, 20, 2, pt.VFX_GOLD_L)
                pt.draw_star_burst(c, pt.FOOT_X + dx + 14, pt.FOOT_Y - 28, 17, pt.VFX_WHITE, pt.VFX_GOLD_L, pt.VFX_GOLD)
            elif ph in ("dash1", "dash2", "brake"):
                pt.draw_dust_puff(c, pt.FOOT_X + dx - 18, pt.FOOT_Y - 2, 6)
                pt.draw_dust_puff(c, pt.FOOT_X + dx - 28, pt.FOOT_Y - 4, 5)
            frames.append(c)

    elif pattern_id == "06_groggy_stagger":
        for fi in range(4):
            c = pt.new_sbuf()
            pt.draw_shadow_ell(c, pt.FOOT_X, pt.FOOT_Y + 2, 26, 8)
            pt.draw_ring_ell(c, pt.FOOT_X, pt.FOOT_Y, 26 + (fi % 2) * 2, 9, 2, pt.VFX_PURP if fi % 2 == 0 else pt.VFX_PURP_D)
            bob = 1 if fi in (1, 3) else 0
            pt.alpha_over_buf(c, transform_p4(base_arr, 0, 5 + bob, 1.07, 0.88, 3 if fi < 2 else -3, -4.0 if fi < 2 else 4.0, (164, 128, 224), 0.18))
            for sidx in range(3):
                ang = (fi * math.pi / 2.0) + sidx * (2.0 * math.pi / 3.0)
                sx_p = int(round(pt.FOOT_X + math.cos(ang) * 14))
                sy_p = int(round(pt.FOOT_Y - 58 + math.sin(ang) * 4))
                pt.draw_star_burst(c, sx_p, sy_p, 4, pt.VFX_WHITE, pt.VFX_GOLD_L, pt.VFX_GOLD)
            frames.append(c)

    return frames


def render_p4_hard_pattern(norm_arr: np.ndarray, hard_arr: np.ndarray, pattern_id: str) -> list[np.ndarray]:
    frames: list[np.ndarray] = []

    if pattern_id == "01_transform_awaken":
        # Seamless Proposal 4 Normal -> Proposal 4 Hard Awakened Gargoyle!
        for fi in range(8):
            c = pt.new_sbuf()
            if fi == 0:
                pt.draw_shadow_ell(c, pt.FOOT_X, pt.FOOT_Y + 1, 24, 7)
                pt.alpha_over_buf(c, transform_p4(norm_arr, 0, 1, 1.04, 0.96, 0, 0.0, (196, 144, 255), 0.20))
                pt.draw_ring_ell(c, pt.FOOT_X, pt.FOOT_Y, 26, 10, 2, pt.VFX_PURP)
            elif fi == 1:
                pt.draw_shadow_ell(c, pt.FOOT_X, pt.FOOT_Y + 1, 26, 8)
                pt.alpha_over_buf(c, transform_p4(norm_arr, 0, 2, 1.09, 0.91, 0, 0.0, (236, 196, 255), 0.46))
                pt.draw_ring_ell(c, pt.FOOT_X, pt.FOOT_Y, 34, 13, 3, pt.VFX_PURP_L, (140, 82, 224, 70))
                pt.draw_star_burst(c, pt.FOOT_X + 2, pt.FOOT_Y - 30, 15, pt.VFX_WHITE, pt.VFX_PURP_L, pt.VFX_GOLD)
            elif fi == 2:
                pt.draw_shadow_ell(c, pt.FOOT_X, pt.FOOT_Y + 1, 16, 5)
                pt.draw_beam(c, pt.FOOT_X, 6, pt.FOOT_X, pt.FOOT_Y, 13, pt.VFX_WHITE, pt.VFX_PURP_L, pt.VFX_PURP)
                pt.alpha_over_buf(c, transform_p4(hard_arr, 0, -18, 0.90, 1.12, 0, 0.0, (255, 240, 255), 0.65))
            elif fi == 3:
                pt.draw_shadow_ell(c, pt.FOOT_X, pt.FOOT_Y + 1, 22, 6)
                pt.draw_beam(c, pt.FOOT_X, 4, pt.FOOT_X, pt.FOOT_Y, 18, pt.VFX_WHITE, pt.VFX_GOLD_L, pt.VFX_PURP_L)
                pt.alpha_over_buf(c, transform_p4(hard_arr, 0, -12, 1.07, 1.04, 0, 0.0, (255, 242, 200), 0.35))
                pt.draw_star_burst(c, pt.FOOT_X, pt.FOOT_Y - 42, 24, pt.VFX_WHITE, pt.VFX_GOLD_L, pt.VFX_PURP_L)
            elif fi == 4:
                pt.draw_shadow_ell(c, pt.FOOT_X, pt.FOOT_Y + 2, 34, 10)
                pt.draw_ground_cracks(c, pt.FOOT_X, pt.FOOT_Y, 38, 8)
                pt.draw_ring_ell(c, pt.FOOT_X, pt.FOOT_Y, 44, 16, 4, pt.VFX_GOLD_L, (196, 144, 255, 70))
                pt.alpha_over_buf(c, transform_p4(hard_arr, 0, 3, 1.13, 0.87, 0, 0.0))
                pt.draw_dust_puff(c, pt.FOOT_X - 30, pt.FOOT_Y - 2, 8)
                pt.draw_dust_puff(c, pt.FOOT_X + 32, pt.FOOT_Y - 2, 8)
            elif fi == 5:
                pt.draw_shadow_ell(c, pt.FOOT_X, pt.FOOT_Y + 2, 32, 9)
                pt.draw_ground_cracks(c, pt.FOOT_X, pt.FOOT_Y, 42, 8)
                pt.draw_ring_ell(c, pt.FOOT_X, pt.FOOT_Y, 54, 20, 3, pt.VFX_PURP_L)
                pt.alpha_over_buf(c, transform_p4(hard_arr, 0, 0, 1.05, 0.97, 0, 0.0))
                pt.draw_star_burst(c, pt.FOOT_X + 2, pt.FOOT_Y - 36, 14, pt.VFX_WHITE, pt.VFX_PURP_L, pt.VFX_GOLD)
            elif fi == 6:
                pt.draw_shadow_ell(c, pt.FOOT_X, pt.FOOT_Y + 1, 30, 9)
                pt.draw_ring_ell(c, pt.FOOT_X, pt.FOOT_Y, 58, 22, 2, pt.VFX_PURP_D)
                pt.alpha_over_buf(c, transform_p4(hard_arr, 0, -1, 1.02, 1.01, 0, 0.0))
            else:
                pt.draw_shadow_ell(c, pt.FOOT_X, pt.FOOT_Y + 1, 30, 9)
                pt.alpha_over_buf(c, transform_p4(hard_arr, 0, 0, 1.00, 1.00, 0, 0.0))
            frames.append(c)

    elif pattern_id == "02_gargoyle_clash":
        specs = [
            (-3, -4, 0.95, 1.07, -4,  7.0, "raise"),
            ( 5,  3, 1.11, 0.89,  7, -9.0, "press_hit"),
            ( 6,  3, 1.12, 0.88,  8, -10.0, "hold1"),
            ( 4,  2, 1.08, 0.92,  6, -7.0, "hold2"),
            ( 7,  4, 1.13, 0.87,  9, -11.0, "pulse"),
            ( 1,  0, 1.02, 0.98,  2, -2.0, "release"),
        ]
        for dx, dy, sx, sy, lean, rot, ph in specs:
            c = pt.new_sbuf()
            pt.draw_shadow_ell(c, pt.FOOT_X + dx, pt.FOOT_Y + 2, 32, 9)
            pt.draw_ring_ell(c, pt.FOOT_X + 18, pt.FOOT_Y - 1, 26, 11, 3, pt.VFX_CYAN_L if ph in ("press_hit", "pulse") else pt.VFX_CYAN, (78, 188, 246, 55))
            pt.alpha_over_buf(c, transform_p4(hard_arr, dx, dy, sx, sy, lean, rot))
            if ph in ("press_hit", "pulse"):
                pt.draw_star_burst(c, pt.FOOT_X + 26, pt.FOOT_Y - 12, 16 if ph == "pulse" else 13, pt.VFX_WHITE, pt.VFX_CYAN_L, pt.VFX_GOLD)
                pt.draw_ring_ell(c, pt.FOOT_X + 26, pt.FOOT_Y - 12, 18 if ph == "press_hit" else 26, 10 if ph == "press_hit" else 14, 2, pt.VFX_GOLD_L)
            elif ph in ("hold1", "hold2"):
                pt.draw_star_burst(c, pt.FOOT_X + 26, pt.FOOT_Y - 12, 9 if ph == "hold1" else 12, pt.VFX_WHITE, pt.VFX_CYAN_L, pt.VFX_CYAN)
            elif ph == "release":
                pt.draw_ring_ell(c, pt.FOOT_X + 12, pt.FOOT_Y - 2, 52, 20, 4, pt.VFX_GOLD_L)
            frames.append(c)

    elif pattern_id == "03_twisted_sweep":
        specs = [
            (-5, 0, 0.96, 1.04, -6,  8.0, "coil"),
            ( 8, 0, 1.12, 0.93,  8, -10.0, "sweep1"),
            ( 5, 0, 1.05, 0.96,  4, -5.0, "mid"),
            (-6, 0, 1.10, 0.94, -8, 10.0, "sweep2"),
            (-2, 0, 1.03, 0.98, -2,  3.0, "follow"),
            ( 0, 0, 1.00, 1.00,  0,  0.0, "rec"),
        ]
        for dx, dy, sx, sy, lean, rot, ph in specs:
            c = pt.new_sbuf()
            pt.draw_shadow_ell(c, pt.FOOT_X + dx, pt.FOOT_Y + 2, 32, 9)
            pt.alpha_over_buf(c, transform_p4(hard_arr, dx, dy, sx, sy, lean, rot))
            if ph == "sweep1":
                pt.draw_arc_smear(c, pt.FOOT_X + 8, pt.FOOT_Y - 26, 52, 22, -145, 45, 7, pt.VFX_WHITE, pt.VFX_PURP_L, pt.VFX_GOLD)
                pt.draw_star_burst(c, pt.FOOT_X + 48, pt.FOOT_Y - 24, 13, pt.VFX_WHITE, pt.VFX_GOLD_L, pt.VFX_PURP_L)
            elif ph == "sweep2":
                pt.draw_arc_smear(c, pt.FOOT_X - 4, pt.FOOT_Y - 26, 52, 22, 135, 320, 7, pt.VFX_WHITE, pt.VFX_GOLD_L, pt.VFX_PURP)
                pt.draw_star_burst(c, pt.FOOT_X - 46, pt.FOOT_Y - 24, 13, pt.VFX_WHITE, pt.VFX_PURP_L, pt.VFX_GOLD)
            elif ph in ("mid", "follow"):
                pt.draw_dust_puff(c, pt.FOOT_X + (36 if ph == "mid" else -36), pt.FOOT_Y - 2, 6)
            frames.append(c)

    elif pattern_id == "04_core_slam_donut":
        specs = [
            (0,   1, 1.05, 0.94,  0,  2.0, "charge1"),
            (0,  -5, 0.94, 1.08, -2,  5.0, "charge2"),
            (0, -11, 0.92, 1.10, -2,  7.0, "apex"),
            (2,   4, 1.14, 0.85,  4, -6.0, "center_hit"),
            (1,   2, 1.08, 0.92,  2, -3.0, "donut1"),
            (0,   1, 1.04, 0.96,  1, -1.0, "donut2"),
            (0,   0, 1.01, 0.99,  0,  0.0, "donut3"),
            (0,   0, 1.00, 1.00,  0,  0.0, "rec"),
        ]
        for dx, dy, sx, sy, lean, rot, ph in specs:
            c = pt.new_sbuf()
            pt.draw_shadow_ell(c, pt.FOOT_X + dx, pt.FOOT_Y + 2, 22 if ph == "apex" else 32, 7 if ph == "apex" else 9)
            if ph == "center_hit":
                pt.draw_ring_ell(c, pt.FOOT_X, pt.FOOT_Y - 1, 30, 13, 5, pt.VFX_GOLD_L, (196, 144, 255, 95))
                pt.draw_ground_cracks(c, pt.FOOT_X, pt.FOOT_Y - 1, 28, 8)
            elif ph == "donut1":
                pt.draw_ring_ell(c, pt.FOOT_X, pt.FOOT_Y - 1, 46, 18, 7, pt.VFX_PURP_L)
                pt.draw_ring_ell(c, pt.FOOT_X, pt.FOOT_Y - 1, 38, 15, 3, pt.VFX_GOLD_L)
            elif ph == "donut2":
                pt.draw_ring_ell(c, pt.FOOT_X, pt.FOOT_Y - 1, 58, 23, 8, pt.VFX_GOLD)
                pt.draw_ring_ell(c, pt.FOOT_X, pt.FOOT_Y - 1, 48, 19, 4, pt.VFX_PURP_L)
                pt.draw_ring_ell(c, pt.FOOT_X, pt.FOOT_Y - 1, 38, 15, 2, pt.VFX_RED_L)
            elif ph == "donut3":
                pt.draw_ring_ell(c, pt.FOOT_X, pt.FOOT_Y - 1, 61, 24, 3, pt.VFX_PURP_D)
            tint = (196, 144, 255) if ph in ("charge2", "apex") else None
            pt.alpha_over_buf(c, transform_p4(hard_arr, dx, dy, sx, sy, lean, rot, tint, 0.26 if tint else 0.0))
            if ph in ("charge2", "apex"):
                pt.draw_star_burst(c, pt.FOOT_X + 2, pt.FOOT_Y - 38 + dy, 14, pt.VFX_WHITE, pt.VFX_PURP_L, pt.VFX_GOLD)
            elif ph == "center_hit":
                pt.draw_star_burst(c, pt.FOOT_X, pt.FOOT_Y - 4, 20, pt.VFX_WHITE, pt.VFX_GOLD_L, pt.VFX_PURP_L)
                pt.draw_dust_puff(c, pt.FOOT_X - 32, pt.FOOT_Y - 2, 8)
                pt.draw_dust_puff(c, pt.FOOT_X + 32, pt.FOOT_Y - 2, 8)
            frames.append(c)

    elif pattern_id == "05_aerial_dive":
        specs = [
            (-6,   2, 1.08, 0.90, -2,  4.0, "crouch"),
            (-8, -14, 0.94, 1.08, -3,  8.0, "takeoff"),
            (-4, -26, 0.92, 1.08,  2, -4.0, "soar"),
            ( 8, -10, 1.06, 0.96,  9, -12.0, "dive"),
            (13,   3, 1.14, 0.86,  6, -7.0, "crash"),
            ( 6,   0, 1.03, 0.98,  2, -2.0, "rec"),
        ]
        for dx, dy, sx, sy, lean, rot, ph in specs:
            c = pt.new_sbuf()
            sh_r = 14 if ph == "soar" else (22 if ph in ("takeoff", "dive") else 32)
            pt.draw_shadow_ell(c, pt.FOOT_X + dx, pt.FOOT_Y + 2, sh_r, max(4, sh_r // 3))
            if ph == "crash":
                pt.draw_ground_cracks(c, pt.FOOT_X + 14, pt.FOOT_Y, 34, 8)
                pt.draw_ring_ell(c, pt.FOOT_X + 14, pt.FOOT_Y, 38, 15, 4, pt.VFX_GOLD_L)
            if ph == "dive":
                pt.draw_beam(c, pt.FOOT_X - 18, pt.FOOT_Y - 62, pt.FOOT_X + 18, pt.FOOT_Y - 12, 9, pt.VFX_WHITE, pt.VFX_GOLD_L, pt.VFX_PURP)
            pt.alpha_over_buf(c, transform_p4(hard_arr, dx, dy, sx, sy, lean, rot))
            if ph == "takeoff":
                pt.draw_dust_puff(c, pt.FOOT_X - 24, pt.FOOT_Y - 2, 7)
                pt.draw_dust_puff(c, pt.FOOT_X + 12, pt.FOOT_Y - 2, 7)
            elif ph == "crash":
                pt.draw_star_burst(c, pt.FOOT_X + 18, pt.FOOT_Y - 8, 19, pt.VFX_WHITE, pt.VFX_GOLD_L, pt.VFX_PURP_L)
                pt.draw_dust_puff(c, pt.FOOT_X - 8, pt.FOOT_Y - 2, 8)
                pt.draw_dust_puff(c, pt.FOOT_X + 42, pt.FOOT_Y - 2, 8)
            frames.append(c)

    elif pattern_id == "06_lockdown_shatter":
        specs = [
            (-2,  0, 0.98, 1.02, -2,  3.0, "aim1"),
            (-3, -1, 0.96, 1.04, -3,  5.0, "aim_lock"),
            (-6,  1, 1.08, 0.94, -6,  8.0, "fire1"),
            (-5,  1, 1.06, 0.95, -5,  6.0, "fire2"),
            (-2,  0, 1.02, 0.98, -2,  2.0, "fade"),
            ( 0,  0, 1.00, 1.00,  0,  0.0, "rec"),
        ]
        for dx, dy, sx, sy, lean, rot, ph in specs:
            c = pt.new_sbuf()
            pt.draw_shadow_ell(c, pt.FOOT_X + dx, pt.FOOT_Y + 2, 32, 9)
            tint = (210, 165, 255) if ph in ("aim_lock", "fire1") else None
            pt.alpha_over_buf(c, transform_p4(hard_arr, dx, dy, sx, sy, lean, rot, tint, 0.25 if tint else 0.0))
            cx_core = pt.FOOT_X + dx + 8
            cy_core = pt.FOOT_Y - 36 + dy
            if ph == "aim1":
                sp.line_px(c, cx_core, cy_core, 126, cy_core + 8, pt.VFX_GOLD, thick=1)
                pt.draw_star_burst(c, cx_core, cy_core, 8, pt.VFX_WHITE, pt.VFX_GOLD_L, pt.VFX_PURP_L)
            elif ph == "aim_lock":
                sp.line_px(c, cx_core, cy_core, 126, cy_core + 8, pt.VFX_GOLD_L, thick=2)
                pt.draw_ring_ell(c, cx_core, cy_core, 11, 11, 2, pt.VFX_GOLD_L)
                pt.draw_star_burst(c, cx_core, cy_core, 13, pt.VFX_WHITE, pt.VFX_GOLD_L, pt.VFX_PURP_L)
            elif ph == "fire1":
                pt.draw_beam(c, cx_core, cy_core, 127, cy_core + 10, 9, pt.VFX_WHITE, pt.VFX_GOLD_L, pt.VFX_PURP)
                pt.draw_star_burst(c, cx_core, cy_core, 16, pt.VFX_WHITE, pt.VFX_GOLD_L, pt.VFX_PURP_L)
            elif ph == "fire2":
                pt.draw_beam(c, cx_core, cy_core, 127, cy_core + 10, 6, pt.VFX_WHITE, pt.VFX_PURP_L, pt.VFX_PURP_D)
                pt.draw_star_burst(c, cx_core, cy_core, 11, pt.VFX_WHITE, pt.VFX_PURP_L, pt.VFX_GOLD)
            elif ph == "fade":
                pt.draw_beam(c, cx_core, cy_core, 127, cy_core + 10, 2, pt.VFX_GOLD_L, pt.VFX_PURP_L, pt.VFX_PURP_D)
            frames.append(c)

    return frames


def render_p4_pattern_4dir(form: str, norm_fr: np.ndarray, norm_br: np.ndarray, hard_fr: np.ndarray, hard_br: np.ndarray, pattern_id: str) -> dict[str, list[Image.Image]]:
    if form == "normal":
        fr = render_p4_normal_pattern(norm_fr, pattern_id)
        br = render_p4_normal_pattern(norm_br, pattern_id)
    else:
        fr = render_p4_hard_pattern(norm_fr, hard_fr, pattern_id)
        br = render_p4_hard_pattern(norm_br, hard_br, pattern_id)
    fl = [a[:, ::-1, :].copy() for a in fr]
    bl = [a[:, ::-1, :].copy() for a in br]
    return {
        "front_right": [Image.fromarray(a, "RGBA") for a in fr],
        "front_left":  [Image.fromarray(a, "RGBA") for a in fl],
        "back_left":   [Image.fromarray(a, "RGBA") for a in bl],
        "back_right":  [Image.fromarray(a, "RGBA") for a in br],
    }


def load_reference_heroes_idle() -> list[tuple[str, str, list[Image.Image]]]:
    specs = [
        ("01_guardian",      "front_right"),
        ("04_chronomancer",  "front_right"),
        ("08_dragon_lancer", "front_left"),
        ("11_nebula_mage",   "front_left"),
    ]
    out = []
    for slug, dk in specs:
        fdir = CHAR_SEPH_ROOT / slug / "Idle-4F" / "Frames-24px"
        frames = [Image.open(fdir / f"{slug}_tiny_{dk}_f0{fi}.png").convert("RGBA") for fi in range(4) if (fdir / f"{slug}_tiny_{dk}_f0{fi}.png").exists()]
        if len(frames) == 4:
            out.append((slug, dk, frames))
    return out


def export_official_form(form_key: str, folder_name: str, base_fr: Image.Image, base_br: Image.Image, norm_fr: np.ndarray, norm_br: np.ndarray, hard_fr: np.ndarray, hard_br: np.ndarray, meta: dict):
    form_dir = OUT_ROOT / folder_name
    # Clean old v0 Body subfolder if present
    old_body = form_dir / "Native-96px" / "Body"
    if old_body.exists():
        shutil.rmtree(old_body)

    nat_dir = form_dir / "Native-96px"
    idle_dir = form_dir / "Idle-4F"
    idle_fdir = idle_dir / "Frames-96px"
    walk_dir = form_dir / "Walk-4F"
    walk_fdir = walk_dir / "Frames-96px"
    pat_root = form_dir / "Patterns"
    for d in (nat_dir, idle_fdir, walk_fdir, pat_root):
        d.mkdir(parents=True, exist_ok=True)

    is_hard = (form_key == "hard")
    base_4dir = {
        "front_right": base_fr,
        "front_left":  base_fr.transpose(Image.Transpose.FLIP_LEFT_RIGHT),
        "back_left":   base_br.transpose(Image.Transpose.FLIP_LEFT_RIGHT),
        "back_right":  base_br,
    }

    idle_4dir: dict[str, list[Image.Image]] = {}
    walk_4dir: dict[str, list[Image.Image]] = {}
    for dk, _, _ in sp.DIRS:
        base_4dir[dk].save(nat_dir / f"{folder_name}_{dk}.png")
        idle_fs = [make_idle_frame(base_4dir[dk], fi, is_hard=is_hard) for fi in range(4)]
        walk_fs = [make_walk_frame(base_4dir[dk], fi, is_hard=is_hard) for fi in range(4)]
        idle_4dir[dk] = idle_fs
        walk_4dir[dk] = walk_fs
        for fi, im in enumerate(idle_fs):
            im.save(idle_fdir / f"{folder_name}_idle_{dk}_f0{fi}.png")
        for fi, im in enumerate(walk_fs):
            im.save(walk_fdir / f"{folder_name}_walk_{dk}_f0{fi}.png")

    sheet_base = Image.new("RGBA", (CANVAS * 4, CANVAS), (0, 0, 0, 0))
    for i, (dk, _, _) in enumerate(sp.DIRS):
        sheet_base.paste(base_4dir[dk], (i * CANVAS, 0))
    sheet_base.save(nat_dir / f"{folder_name}_4Dir_Sheet.png")

    save_4dir_sheet(idle_4dir, idle_dir / f"{folder_name}_Idle_4F_Sheet.png")
    save_gif(idle_4dir["front_right"], idle_dir / f"{folder_name}_Idle_2x.gif", IDLE_FPS, scale=2)
    save_4dir_sheet(walk_4dir, walk_dir / f"{folder_name}_Walk_4F_Sheet.png")
    save_gif(walk_4dir["front_right"], walk_dir / f"{folder_name}_Walk_2x.gif", WALK_FPS, scale=2)

    pat_specs = pt.NORMAL_PATTERNS if not is_hard else pt.HARD_PATTERNS
    built_patterns = []
    for pspec in pat_specs:
        pid = pspec["id"]
        pdir = pat_root / pid
        pfdir = pdir / "Frames-128px"
        pfdir.mkdir(parents=True, exist_ok=True)
        p4 = render_p4_pattern_4dir(form_key, norm_fr, norm_br, hard_fr, hard_br, pid)
        for dk, _, _ in sp.DIRS:
            for fi, fim in enumerate(p4[dk]):
                fim.save(pfdir / f"{pid}_{dk}_f0{fi}.png")
        save_4dir_sheet(p4, pdir / f"{pid}_4Dir_Sheet.png")
        save_gif(p4["front_right"], pdir / f"{pid}_FR_2x.gif", pspec["fps"], scale=2, bg=(42, 46, 56, 255))
        built_patterns.append({**pspec, "frameCount": len(p4["front_right"]), "frames": p4})

    manifest = {
        "bossId": f"stage1_guardian_{form_key}",
        "approvedProposal": "04_royal_astral",
        "stage": 1,
        "form": form_key,
        "ko": meta["ko"],
        "en": meta["en"],
        "subtitle": meta["subtitle"],
        "nativeSize": CANVAS,
        "footPivot": {"x": FOOT_X, "y": FOOT_Y, "unityPivot": [0.5, round((CANVAS - FOOT_Y) / CANVAS, 4)]},
        "patternCanvasSize": pt.SKILL_CANVAS,
        "patternFootPivot": {"x": pt.FOOT_X, "y": pt.FOOT_Y, "unityPivot": [0.5, round((pt.SKILL_CANVAS - pt.FOOT_Y) / pt.SKILL_CANVAS, 4)]},
        "directions": [dk for dk, _, _ in sp.DIRS],
        "paletteColors": count_colors(base_fr),
        "idleFps": IDLE_FPS,
        "idleFrames": 4,
        "walkFps": WALK_FPS,
        "walkFrames": 4,
        "patterns": [
            {"id": p["id"], "ko": p["ko"], "en": p["en"], "fps": p["fps"], "frames": p["frameCount"], "desc": p["desc"]}
            for p in built_patterns
        ],
    }
    (form_dir / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    return {"manifest": manifest, "base": base_4dir, "idle": idle_4dir, "walk": walk_4dir, "patterns": built_patterns}


def build_master_4dir_sheet(norm: dict, hard: dict):
    f_title = load_font(22, bold=True)
    f_sub   = load_font(13, bold=False)
    f_name  = load_font(16, bold=True)
    f_dir   = load_font(12, bold=False)

    W, H = 1040, 564
    img = Image.new("RGBA", (W, H), (20, 24, 30, 255))
    draw = ImageDraw.Draw(img)

    draw.text((22, 16), "ASTELLA · 1스테이지 보스 「마을 수호 석상」 확정 공식 도트 (시안 4 · 로얄 성광 백자 석상)", fill=(246, 214, 128, 255), font=f_title)
    draw.text((22, 48), "통합 96×96 네이티브 (발 피벗 48,86 · 플레이어 24×24와 1:1 픽셀 밀도) | 대각 4방향 (FR · FL · BL · BR) 확정본", fill=(168, 202, 180, 255), font=f_sub)

    rows = [
        ("01", "노멀 · 마을 수호 석상", "Normal · Royal Astral", f"돌봉 + 마을 문장 방패\n높이 ~56px · {norm['manifest']['paletteColors']}색", norm["base"]),
        ("02", "하드 · 거대 가고일",   "Hard · Awakened Gargoyle", f"40% 변신 · 태엽 코어 & 날개\n높이 ~66px · {hard['manifest']['paletteColors']}색", hard["base"]),
    ]

    for ri, (badge, ko, en, desc, dmap) in enumerate(rows):
        y0 = 84 + ri * 234
        draw.rounded_rectangle([20, y0, W - 20, y0 + 220], radius=12, fill=(30, 36, 44, 255), outline=(82, 98, 118, 255))
        bcol = (242, 198, 92, 255) if ri == 0 else (188, 146, 248, 255)
        draw.rounded_rectangle([34, y0 + 18, 84, y0 + 42], radius=6, fill=bcol)
        draw.text((46, y0 + 20), badge, fill=(22, 18, 30, 255), font=f_name)
        draw.text((34, y0 + 54), ko, fill=(248, 244, 236, 255), font=f_name)
        draw.text((34, y0 + 78), en, fill=(166, 206, 178, 255), font=f_dir)
        draw.text((34, y0 + 102), desc, fill=(192, 206, 218, 255), font=f_dir)

        for ci, (dk, dko, dtag) in enumerate(sp.DIRS):
            sx = 250 + ci * 190
            sy = y0 + 12
            bgc = (84, 70, 54, 255) if ri == 0 else (62, 54, 74, 255)
            bdc = (124, 104, 78, 255) if ri == 0 else (110, 94, 136, 255)
            draw.rounded_rectangle([sx, sy, sx + 180, sy + 196], radius=8, fill=bgc, outline=bdc)
            draw.ellipse([sx + 44, sy + 162, sx + 136, sy + 178], fill=(48, 40, 36, 180))
            sc = dmap[dk].resize((176, 176), Image.Resampling.NEAREST)
            img.alpha_composite(sc, (sx + 2, sy + 14))
            draw.text((sx + 8, sy + 5), f"{dko} · {dtag.split()[0]}", fill=(244, 232, 204, 255), font=f_dir)

    out_p = OUT_ROOT / "Preview-Stage1-All4Dir-Sheet.png"
    img.convert("RGB").save(out_p)
    print("Saved official Proposal 4 master 4-dir sheet:", out_p)


def build_patterns_overview_sheet(norm: dict, hard: dict):
    f_title = load_font(22, bold=True)
    f_sub   = load_font(13, bold=False)
    f_name  = load_font(15, bold=True)
    f_sm    = load_font(11, bold=False)

    cols = 2
    card_w, card_h = 624, 152
    W = 24 + cols * card_w + 16 + 24
    H = 82 + 6 * (card_h + 10) + 20
    img = Image.new("RGBA", (W, H), (20, 24, 30, 255))
    draw = ImageDraw.Draw(img)

    draw.text((24, 16), "ASTELLA · 1스테이지 「마을 수호 석상」 확정(시안 4) 패턴 애니메이션 12종 (노멀 6 + 하드 6)", fill=(246, 214, 128, 255), font=f_title)
    draw.text((24, 48), "네이티브 128×128 (발 피벗 64,106) · 대각 4방향 (FR/FL/BL/BR) 스프라이트 시트 & GIF 완비 · ★ 하이라이트 임팩트 프레임", fill=(166, 198, 214, 255), font=f_sub)

    all_cols = [("노멀", (238, 198, 96, 255), norm["patterns"]), ("하드", (190, 146, 248, 255), hard["patterns"])]
    for ci, (tag, accent, pats) in enumerate(all_cols):
        for ri, p in enumerate(pats):
            x0 = 24 + ci * (card_w + 16)
            y0 = 82 + ri * (card_h + 10)
            draw.rounded_rectangle([x0, y0, x0 + card_w, y0 + card_h], radius=10, fill=(30, 36, 46, 255), outline=(74, 88, 108, 255))
            draw.rounded_rectangle([x0 + 10, y0 + 10, x0 + 54, y0 + 30], radius=5, fill=accent)
            draw.text((x0 + 18, y0 + 12), tag, fill=(24, 20, 32, 255), font=f_sm)
            draw.text((x0 + 62, y0 + 9), f"{p['ko']} ({p['frameCount']}F · {int(p['fps'])}fps)", fill=(246, 244, 236, 255), font=f_name)
            draw.text((x0 + 62, y0 + 29), p["desc"], fill=(168, 184, 204, 255), font=f_sm)

            frs = p["frames"]["front_right"]
            idxs = list(range(len(frs))) if len(frs) <= 6 else [0, 1, 2, 3, 4, 6]
            for si, fi in enumerate(idxs):
                fx = x0 + 10 + si * 101
                fy = y0 + 48
                is_key = (fi == p["key_idx"])
                bd = accent if is_key else (72, 82, 98, 255)
                draw.rounded_rectangle([fx, fy, fx + 96, fy + 96], radius=6, fill=(44, 50, 62, 255), outline=bd, width=2 if is_key else 1)
                thumb = frs[fi].resize((96, 96), Image.Resampling.NEAREST)
                img.alpha_composite(thumb, (fx, fy))
                lbl = f"F{fi} ★" if is_key else f"F{fi}"
                draw.text((fx + 4, fy + 80), lbl, fill=accent if is_key else (196, 206, 220, 255), font=f_sm)

    out_p = OUT_ROOT / "Preview-Stage1-Patterns-Sheet.png"
    img.convert("RGB").save(out_p)
    print("Saved official Proposal 4 patterns overview sheet:", out_p)


def build_village_square_diorama(norm: dict, hard: dict, heroes: list[tuple[str, str, list[Image.Image]]]):
    sw, sh = 264, 126
    bg = np.zeros((sh, sw, 4), dtype=np.uint8)
    GRASS_D = (74, 108, 66, 255)
    GRASS_M = (94, 132, 78, 255)
    PAVE_L  = (162, 156, 150, 255)
    PAVE_M  = (138, 132, 128, 255)
    PAVE_D  = (114, 108, 108, 255)
    PAVE_O  = (88, 82, 86, 255)
    GOLD_T  = (216, 174, 82, 255)
    WHITE_F = (242, 238, 230, 255)

    bg[:, :] = GRASS_D
    rng = np.random.default_rng(104)
    for _ in range(260):
        bg[int(rng.integers(0, sh)), int(rng.integers(0, sw))] = GRASS_M

    for y in range(16, 110):
        for x in range(12, sw - 12):
            if (x < 22 or x > sw - 22) and (y < 24 or y > 102):
                continue
            tx = (x + (6 if (y // 8) % 2 else 0)) % 12
            ty = y % 8
            bg[y, x] = PAVE_O if (tx == 0 or ty == 0) else (PAVE_L if (tx <= 2 or ty == 1) else PAVE_M)

    for pcx, pcy, rad_x, rad_y in [(84, 96, 30, 10), (186, 96, 36, 12)]:
        for yy in range(pcy - rad_y, pcy + rad_y + 1):
            for xx in range(pcx - rad_x, pcx + rad_x + 1):
                d2 = ((xx - pcx) / rad_x) ** 2 + ((yy - pcy) / rad_y) ** 2
                if 0.80 <= d2 <= 1.0:
                    bg[yy, xx] = GOLD_T
                elif d2 < 0.80:
                    bg[yy, xx] = PAVE_D if d2 > 0.55 else PAVE_L

    for fx, fy in [(8, 10), (22, 7), (240, 8), (252, 14), (10, 116), (250, 115), (132, 118)]:
        bg[fy, fx] = GOLD_T
        for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
            if 0 <= fx + dx < sw and 0 <= fy + dy < sh:
                bg[fy + dy, fx + dx] = WHITE_F

    gif_frames = []
    hero_spots = [(24, 98), (52, 108), (132, 105), (242, 98)]
    for fi in range(4):
        frame = Image.fromarray(bg.copy(), "RGBA")
        draw = ImageDraw.Draw(frame)
        draw.ellipse([84 - 22, 96 - 5, 84 + 22, 96 + 5], fill=(64, 60, 66, 180))
        draw.ellipse([186 - 28, 96 - 6, 186 + 28, 96 + 5], fill=(64, 60, 66, 180))

        frame.alpha_composite(norm["idle"]["front_right"][fi], (84 - FOOT_X, 96 - FOOT_Y))
        frame.alpha_composite(hard["idle"]["front_left"][fi], (186 - FOOT_X, 96 - FOOT_Y))

        for idx, (_slug, _dk, hframes) in enumerate(heroes[:4]):
            hx, hy = hero_spots[idx]
            draw.ellipse([hx - 5, hy - 1, hx + 5, hy + 2], fill=(64, 60, 66, 190))
            frame.alpha_composite(hframes[(fi + idx) % 4], (hx - 12, hy - 21))

        gif_frames.append(frame.resize((sw * 3, sh * 3), Image.Resampling.NEAREST).convert("P", palette=Image.Palette.ADAPTIVE, colors=128))

    out_gif = OUT_ROOT / "Preview-Stage1-Boss-vs-Party-Diorama.gif"
    gif_frames[0].save(out_gif, save_all=True, append_images=gif_frames[1:], duration=int(round(1000.0 / IDLE_FPS)), loop=0, optimize=True)
    out_png = OUT_ROOT / "Preview-Stage1-Boss-vs-Party-Diorama.png"
    gif_frames[0].convert("RGB").save(out_png)
    print("Saved official Proposal 4 1:1 scale diorama:", out_gif)


def build_html_viewer(norm: dict, hard: dict, heroes: list[tuple[str, str, list[Image.Image]]]):
    def pack_form(fdata: dict):
        return {
            "ko": fdata["manifest"]["ko"],
            "en": fdata["manifest"]["en"],
            "subtitle": fdata["manifest"]["subtitle"],
            "colors": fdata["manifest"]["paletteColors"],
            "base": {dk: png_b64(fdata["base"][dk]) for dk, _, _ in sp.DIRS},
            "idle": {dk: [png_b64(im) for im in fdata["idle"][dk]] for dk, _, _ in sp.DIRS},
            "walk": {dk: [png_b64(im) for im in fdata["walk"][dk]] for dk, _, _ in sp.DIRS},
            "patterns": [
                {
                    "id": p["id"], "ko": p["ko"], "en": p["en"], "fps": p["fps"],
                    "desc": p["desc"], "keyIdx": p["key_idx"],
                    "frames": {dk: [png_b64(im) for im in p["frames"][dk]] for dk, _, _ in sp.DIRS},
                }
                for p in fdata["patterns"]
            ],
        }

    payload = {
        "dirs": [{"key": dk, "ko": dko, "tag": dtag} for dk, dko, dtag in sp.DIRS],
        "normal": pack_form(norm),
        "hard": pack_form(hard),
        "heroes": [{"slug": slug, "frames": [png_b64(im) for im in hframes]} for slug, _dk, hframes in heroes[:4]],
    }
    data_json = json.dumps(payload, ensure_ascii=False)

    html = f"""<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>ASTELLA · 1스테이지 보스 「마을 수호 석상」 확정본 (시안 4 · 로얄 성광 백자 석상)</title>
<style>
  * {{ box-sizing: border-box; }}
  body {{
    max-width: 1080px; margin: 0 auto; padding: 18px 14px 44px;
    background: #161b20; color: #f3efe6;
    font-family: 'Malgun Gothic', 'Apple SD Gothic Neo', sans-serif;
  }}
  h1 {{ margin: 0 0 6px; font-size: 22px; color: #f6d57c; }}
  .sub {{ font-size: 13px; color: #a7c4b0; margin-bottom: 14px; line-height: 1.5; }}
  .bar {{
    display: flex; flex-wrap: wrap; gap: 7px; align-items: center;
    background: #212830; border: 1px solid #3c4a58; border-radius: 10px;
    padding: 10px 12px; margin-bottom: 14px;
  }}
  .bar button {{
    background: #2c3642; color: #f0ece2; border: 1px solid #4c5e70;
    border-radius: 7px; padding: 6px 11px; font-size: 13px; cursor: pointer;
  }}
  .bar button.active {{ background: #e8be5a; color: #1b1622; font-weight: 700; border-color: #ffe294; }}
  .bar button.hard-active {{ background: #b486f5; color: #191326; font-weight: 700; border-color: #dec4ff; }}
  .sep {{ width: 1px; height: 22px; background: #465768; margin: 0 2px; }}
  .layout {{ display: grid; grid-template-columns: 1.15fr 1fr; gap: 14px; margin-bottom: 16px; }}
  @media (max-width: 820px) {{ .layout {{ grid-template-columns: 1fr; }} }}
  .panel {{ background: #1f262e; border: 1px solid #3b4a59; border-radius: 12px; padding: 12px; }}
  .panel-hd {{ display: flex; align-items: center; justify-content: space-between; margin-bottom: 10px; }}
  .panel-title {{ font-size: 15px; font-weight: 700; color: #f4d684; }}
  .panel-meta {{ font-size: 12px; color: #9eb6c8; }}
  canvas {{ image-rendering: pixelated; image-rendering: crisp-edges; border-radius: 8px; display: block; margin: 0 auto; }}
  .dir-grid {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 8px; margin-top: 10px; }}
  .dir-cell {{
    border-radius: 8px; padding: 6px 4px; text-align: center; cursor: pointer;
    border: 2px solid transparent;
  }}
  .dir-cell.selected {{ border-color: #f6d57c; }}
  .dir-cell img {{ image-rendering: pixelated; width: 96px; height: 96px; display: block; margin: 0 auto; }}
  .dir-cell .lbl {{ font-size: 11px; color: #f0e6d2; margin-top: 4px; }}
  .pat-list {{ display: grid; grid-template-columns: 1fr; gap: 6px; }}
  .pat-btn {{
    text-align: left; background: #26303a; border: 1px solid #3f5062; border-radius: 8px;
    padding: 8px 10px; color: #f2eee6; cursor: pointer;
  }}
  .pat-btn:hover {{ border-color: #84a0bc; }}
  .pat-btn.active {{ border-color: #f6d57c; background: #313b47; }}
  .pat-btn .pname {{ font-size: 13px; font-weight: 700; }}
  .pat-btn .pdesc {{ font-size: 11px; color: #a9bccf; margin-top: 2px; }}
  .strip {{ display: flex; gap: 6px; overflow-x: auto; padding-top: 8px; }}
  .strip .fbox {{ background: #28313c; border: 1px solid #455668; border-radius: 6px; padding: 4px; text-align: center; flex: 0 0 auto; cursor: pointer; }}
  .strip .fbox.cur {{ border-color: #f6d57c; background: #353f4b; }}
  .strip .fbox img {{ image-rendering: pixelated; width: 76px; height: 76px; display: block; }}
  .strip .fbox span {{ font-size: 10px; color: #c4d2e0; }}
</style>
</head>
<body>
  <h1>ASTELLA · 1스테이지 보스 「마을 수호 석상」 확정 공식 리소스 (시안 4 · 로얄 성광 백자 석상)</h1>
  <div class="sub">
    사용자 확정 시안 4 기반 · 통합 96×96 네이티브(발 피벗 48,86) · 대각 4방향(FR·FL·BL·BR) · Idle 4F / Walk 4F / 보스 패턴 12종(128×128)
  </div>

  <div class="bar">
    <button class="fbtn active" data-form="normal">🛡 노멀 · 마을 수호 석상</button>
    <button class="fbtn" data-form="hard">🪽 하드 · 거대 가고일 (40% 변신)</button>
    <div class="sep"></div>
    <button class="mbtn active" data-mode="idle">🧍 대기 (Idle 4F)</button>
    <button class="mbtn" data-mode="walk">🚶 이동 (Walk 4F)</button>
    <div class="sep"></div>
    <button id="btnPlay" class="active">▶ 재생 중</button>
    <button id="btnStep">⏭ 프레임+1</button>
    <div class="sep"></div>
    <button class="zbtn" data-z="2">2×</button>
    <button class="zbtn active" data-z="3">3×</button>
    <button class="zbtn" data-z="4">4×</button>
    <div class="sep"></div>
    <button class="bgbtn active" data-bg="#7a736e">광장 석판</button>
    <button class="bgbtn" data-bg="#6f5235">흙길</button>
    <button class="bgbtn" data-bg="#4a6c42">잔디</button>
    <button class="bgbtn" data-bg="#222732">다크</button>
    <button id="btnAoe">🔴 장판 AoE</button>
  </div>

  <div class="layout">
    <div class="panel">
      <div class="panel-hd">
        <span class="panel-title" id="stageTitle">노멀 · 대기 (Idle 4F)</span>
        <span class="panel-meta" id="stageMeta">96×96 · 5fps</span>
      </div>
      <canvas id="mainCanvas" width="384" height="384"></canvas>
      <div class="strip" id="frameStrip"></div>
      <div class="dir-grid" id="dirGrid"></div>
    </div>

    <div class="panel">
      <div class="panel-hd">
        <span class="panel-title" id="patTitle">노멀 시그니처 패턴 (6종 · 128×128)</span>
        <span class="panel-meta">클릭하여 즉시 재생</span>
      </div>
      <div class="pat-list" id="patList"></div>
    </div>
  </div>

  <div class="panel">
    <div class="panel-hd">
      <span class="panel-title">⚔️ 1:1 픽셀 스케일 비교 무대 (24×24 세피리아 파티 vs 시안 4 확정 1스테이지 노멀 &amp; 하드)</span>
      <span class="panel-meta">실제 게임 내 비율 검증</span>
    </div>
    <canvas id="scaleCanvas" width="780" height="340"></canvas>
  </div>

<script>
const DATA = {data_json};
const cache = new Map();
function getImg(src) {{
  if (!cache.has(src)) {{ const im = new Image(); im.src = src; cache.set(src, im); }}
  return cache.get(src);
}}
['normal','hard'].forEach(fk => {{
  const f = DATA[fk];
  DATA.dirs.forEach(d => {{
    getImg(f.base[d.key]);
    f.idle[d.key].forEach(getImg); f.walk[d.key].forEach(getImg);
    f.patterns.forEach(p => p.frames[d.key].forEach(getImg));
  }});
}});
DATA.heroes.forEach(h => h.frames.forEach(getImg));

let state = {{ form: 'normal', mode: 'idle', patIdx: 0, dir: 'front_right', playing: true, zoom: 3, bg: '#7a736e', aoe: false, frame: 0, lastTs: 0 }};
const mainCv = document.getElementById('mainCanvas');
const mainCtx = mainCv.getContext('2d');
const scaleCv = document.getElementById('scaleCanvas');
const scaleCtx = scaleCv.getContext('2d');

function currentFrames() {{
  const f = DATA[state.form];
  if (state.mode === 'idle') return {{ list: f.idle[state.dir], fps: 5, size: 96, title: `${{f.ko}} · 대기 (Idle 4F)` }};
  if (state.mode === 'walk') return {{ list: f.walk[state.dir], fps: 6, size: 96, title: `${{f.ko}} · 이동 (Walk 4F)` }};
  const p = f.patterns[state.patIdx];
  return {{ list: p.frames[state.dir], fps: p.fps, size: 128, title: `${{f.ko}} · ${{p.ko}} (${{p.en}})` }};
}}

function rebuildUI() {{
  const f = DATA[state.form];
  const dg = document.getElementById('dirGrid');
  dg.innerHTML = '';
  DATA.dirs.forEach(d => {{
    const div = document.createElement('div');
    div.className = 'dir-cell' + (state.dir === d.key ? ' selected' : '');
    div.style.background = state.bg;
    div.innerHTML = `<img src="${{f.base[d.key]}}" /><div class="lbl">${{d.ko}}</div>`;
    div.onclick = () => {{ state.dir = d.key; rebuildUI(); }};
    dg.appendChild(div);
  }});
  document.getElementById('patTitle').textContent = (state.form === 'normal' ? '노멀' : '하드 (거대 가고일)') + ' 시그니처 패턴 (6종 · 128×128)';
  const pl = document.getElementById('patList');
  pl.innerHTML = '';
  f.patterns.forEach((p, idx) => {{
    const btn = document.createElement('button');
    btn.className = 'pat-btn' + (state.mode === 'pattern' && state.patIdx === idx ? ' active' : '');
    btn.innerHTML = `<div class="pname">${{idx + 1}}. ${{p.ko}} <span style="color:#9eb6c8;font-weight:400;">(${{p.frames.front_right.length}}F · ${{p.fps}}fps)</span></div><div class="pdesc">${{p.desc}}</div>`;
    btn.onclick = () => {{
      state.mode = 'pattern'; state.patIdx = idx; state.frame = 0;
      document.querySelectorAll('.mbtn').forEach(b => b.classList.remove('active'));
      rebuildUI();
    }};
    pl.appendChild(btn);
  }});
  const cur = currentFrames();
  document.getElementById('stageTitle').textContent = cur.title;
  document.getElementById('stageMeta').textContent = `${{cur.size}}×${{cur.size}} · ${{cur.list.length}}F · ${{cur.fps}}fps`;
  const st = document.getElementById('frameStrip');
  st.innerHTML = '';
  cur.list.forEach((src, fi) => {{
    const box = document.createElement('div');
    box.className = 'fbox' + (fi === (state.frame % cur.list.length) ? ' cur' : '');
    box.innerHTML = `<img src="${{src}}" /><span>F${{fi}}</span>`;
    box.onclick = () => {{ state.playing = false; state.frame = fi; document.getElementById('btnPlay').textContent = '⏸ 일시정지'; document.getElementById('btnPlay').classList.remove('active'); rebuildUI(); }};
    st.appendChild(box);
  }});
}}

document.querySelectorAll('.fbtn').forEach(b => b.onclick = () => {{
  state.form = b.dataset.form; state.frame = 0;
  document.querySelectorAll('.fbtn').forEach(x => x.classList.remove('active','hard-active'));
  b.classList.add(state.form === 'hard' ? 'hard-active' : 'active');
  rebuildUI();
}});
document.querySelectorAll('.mbtn').forEach(b => b.onclick = () => {{
  state.mode = b.dataset.mode; state.frame = 0;
  document.querySelectorAll('.mbtn').forEach(x => x.classList.remove('active'));
  b.classList.add('active'); rebuildUI();
}});
document.getElementById('btnPlay').onclick = e => {{
  state.playing = !state.playing;
  e.target.textContent = state.playing ? '▶ 재생 중' : '⏸ 일시정지';
  e.target.classList.toggle('active', state.playing);
}};
document.getElementById('btnStep').onclick = () => {{
  state.playing = false; document.getElementById('btnPlay').textContent = '⏸ 일시정지';
  document.getElementById('btnPlay').classList.remove('active'); state.frame++; rebuildUI();
}};
document.querySelectorAll('.zbtn').forEach(b => b.onclick = () => {{
  state.zoom = parseInt(b.dataset.z, 10);
  document.querySelectorAll('.zbtn').forEach(x => x.classList.remove('active'));
  b.classList.add('active');
}});
document.querySelectorAll('.bgbtn').forEach(b => b.onclick = () => {{
  state.bg = b.dataset.bg;
  document.querySelectorAll('.bgbtn').forEach(x => x.classList.remove('active'));
  b.classList.add('active'); rebuildUI();
}});
document.getElementById('btnAoe').onclick = e => {{
  state.aoe = !state.aoe; e.target.classList.toggle('active', state.aoe);
}};

let scaleFrame = 0, lastScaleTs = 0;
function tick(ts) {{
  const cur = currentFrames();
  if (state.playing && ts - state.lastTs >= 1000 / Math.max(cur.fps, 1)) {{
    state.lastTs = ts;
    state.frame = (state.frame + 1) % cur.list.length;
    document.querySelectorAll('#frameStrip .fbox').forEach((el, i) => el.classList.toggle('cur', i === state.frame));
  }}
  mainCtx.imageSmoothingEnabled = false;
  mainCtx.fillStyle = state.bg;
  mainCtx.fillRect(0, 0, mainCv.width, mainCv.height);
  const footRatio = cur.size === 96 ? (86 / 96) : (106 / 128);
  const drawSize = Math.min(384, cur.size * state.zoom);
  const ox = Math.floor((mainCv.width - drawSize) / 2);
  const oy = Math.floor((mainCv.height - drawSize) / 2);
  if (state.aoe) {{
    mainCtx.fillStyle = 'rgba(225,58,62,0.32)'; mainCtx.strokeStyle = 'rgba(255,118,112,0.9)'; mainCtx.lineWidth = 2;
    mainCtx.beginPath(); mainCtx.ellipse(mainCv.width/2, oy + drawSize*footRatio, drawSize*0.42, drawSize*0.13, 0, 0, Math.PI*2); mainCtx.fill(); mainCtx.stroke();
  }}
  mainCtx.fillStyle = 'rgba(20,16,28,0.30)';
  mainCtx.beginPath(); mainCtx.ellipse(mainCv.width/2, oy + drawSize*footRatio, drawSize*0.24, drawSize*0.06, 0, 0, Math.PI*2); mainCtx.fill();
  const spImg = getImg(cur.list[state.frame % cur.list.length]);
  if (spImg.complete) mainCtx.drawImage(spImg, ox, oy, drawSize, drawSize);

  if (ts - lastScaleTs >= 200) {{ lastScaleTs = ts; scaleFrame = (scaleFrame + 1) % 4; }}
  scaleCtx.imageSmoothingEnabled = false;
  scaleCtx.fillStyle = '#4a6c42'; scaleCtx.fillRect(0, 0, scaleCv.width, scaleCv.height);
  scaleCtx.fillStyle = '#8b847e'; scaleCtx.fillRect(36, 44, scaleCv.width - 72, scaleCv.height - 82);
  scaleCtx.strokeStyle = '#d8ae52'; scaleCtx.lineWidth = 3; scaleCtx.strokeRect(36, 44, scaleCv.width - 72, scaleCv.height - 82);
  const S = 3, by = 278;
  const nImg = getImg(DATA.normal.idle.front_right[scaleFrame]);
  const hImg = getImg(DATA.hard.idle.front_left[scaleFrame]);
  scaleCtx.fillStyle = 'rgba(26,20,34,0.34)';
  scaleCtx.beginPath(); scaleCtx.ellipse(255, by, 62, 16, 0, 0, Math.PI*2); scaleCtx.fill();
  scaleCtx.beginPath(); scaleCtx.ellipse(545, by, 78, 18, 0, 0, Math.PI*2); scaleCtx.fill();
  if (nImg.complete) scaleCtx.drawImage(nImg, 255 - 48*S, by - 86*S, 96*S, 96*S);
  if (hImg.complete) scaleCtx.drawImage(hImg, 545 - 48*S, by - 86*S, 96*S, 96*S);
  const hpos = [[96, 282], [154, 296], [392, 290], [696, 282]];
  DATA.heroes.forEach((h, i) => {{
    const [hx, hy] = hpos[i];
    scaleCtx.fillStyle = 'rgba(26,20,34,0.35)';
    scaleCtx.beginPath(); scaleCtx.ellipse(hx, hy, 16, 5, 0, 0, Math.PI*2); scaleCtx.fill();
    const hi = getImg(h.frames[(scaleFrame + i) % 4]);
    if (hi.complete) scaleCtx.drawImage(hi, hx - 12*S, hy - 21*S, 24*S, 24*S);
  }});
  scaleCtx.fillStyle = '#f6e8c8'; scaleCtx.font = 'bold 12px Malgun Gothic, sans-serif';
  scaleCtx.fillText('확정 시안 4 · 노멀 마을 수호 석상 (96×96)', 156, 322);
  scaleCtx.fillText('확정 시안 4 · 하드 거대 가고일 (96×96)', 448, 322);
  requestAnimationFrame(tick);
}}

rebuildUI();
requestAnimationFrame(tick);
</script>
</body>
</html>
"""
    for fn in ("stage1-guardian-boss.html", "index.html"):
        (OUT_ROOT / fn).write_text(html, encoding="utf-8")
    print("Saved official Proposal 4 HTML viewer:", OUT_ROOT / "stage1-guardian-boss.html")


def main():
    n_fr_raw = RAW_DIR / "p04_normal_raw.png"
    n_br_raw = RAW_DIR / "p04_normal_back_raw.png"
    h_fr_raw = RAW_DIR / "p04_hard_raw.png"
    h_br_raw = RAW_DIR / "p04_hard_back_raw.png"
    for p in (n_fr_raw, n_br_raw, h_fr_raw, h_br_raw):
        if not p.exists():
            raise FileNotFoundError(f"Missing required Proposal 4 raw image: {p}")

    # Extract crisp 96x96 Proposal 4 sprites (locked exact heights: Normal 56px, Hard 66px!)
    norm_fr_im = p5.extract_clean_boss_sprite(n_fr_raw, target_h=56, max_w=90, max_colors=28)
    norm_br_im = p5.extract_clean_boss_sprite(n_br_raw, target_h=56, max_w=90, max_colors=28)
    hard_fr_im = p5.extract_clean_boss_sprite(h_fr_raw, target_h=66, max_w=90, max_colors=32)
    hard_br_im = p5.extract_clean_boss_sprite(h_br_raw, target_h=66, max_w=90, max_colors=32)

    norm_fr_arr = np.array(norm_fr_im)
    norm_br_arr = np.array(norm_br_im)
    hard_fr_arr = np.array(hard_fr_im)
    hard_br_arr = np.array(hard_br_im)

    norm = export_official_form(
        "normal", "01_normal", norm_fr_im, norm_br_im,
        norm_fr_arr, norm_br_arr, hard_fr_arr, hard_br_arr,
        {"ko": "마을 수호 석상 (노멀)", "en": "Village Guardian Statue (Normal)", "subtitle": "시안 4 확정 · 로얄 성광 백자 석상"},
    )
    hard = export_official_form(
        "hard", "02_hard_gargoyle", hard_fr_im, hard_br_im,
        norm_fr_arr, norm_br_arr, hard_fr_arr, hard_br_arr,
        {"ko": "마을 수호 석상 · 하드 (거대 가고일)", "en": "Village Guardian Statue (Hard Gargoyle)", "subtitle": "시안 4 확정 · 40% 변신 로얄 성광 가고일"},
    )

    # Remove rejected v0 geometric Parts/ folder so there's zero confusion with Proposal 4 official assets
    old_parts = OUT_ROOT / "Parts"
    if old_parts.exists():
        shutil.rmtree(old_parts)

    heroes = load_reference_heroes_idle()
    build_master_4dir_sheet(norm, hard)
    build_patterns_overview_sheet(norm, hard)
    build_village_square_diorama(norm, hard, heroes)
    build_html_viewer(norm, hard, heroes)

    boss_manifest = {
        "project": "ASTELLA",
        "style": "Sephiria Pixel Art — Approved Proposal 04 (Royal Astral-Gilded Sanctuary Statue)",
        "approvedProposal": "04_royal_astral",
        "stage": 1,
        "bossKo": "마을 수호 석상",
        "bossEn": "Village Guardian Statue",
        "conceptReferences": [
            "origin/godking5070/보스-컨셉아트-2:ConceptArt/BossOverview/originals/p1-s1-normal.png",
            "origin/godking5070/보스-컨셉아트-2:ConceptArt/BossOverview/originals/p1-s1-hard.png",
        ],
        "forms": [norm["manifest"], hard["manifest"]],
        "previews": [
            "Preview-Stage1-All4Dir-Sheet.png",
            "Preview-Stage1-Patterns-Sheet.png",
            "Preview-Stage1-Boss-vs-Party-Diorama.gif",
            "Preview-Stage1-Boss-vs-Party-Diorama.png",
        ],
        "viewer": "stage1-guardian-boss.html",
        "proposalsComparison": "Proposals-5Styles/index.html",
    }
    (OUT_ROOT / "boss_manifest.json").write_text(json.dumps(boss_manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    print("DONE! Official Proposal 4 Stage 1 Boss package built at:", OUT_ROOT)


if __name__ == "__main__":
    main()
