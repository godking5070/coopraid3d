"""
Build 5 Bespoke Pure Pixel-Art (96x96 · 24F @ 24fps · 1:1 Integer Texel · ZERO Blur)
Proposals for 09_forest_archer (숲의 궁수 · 스피릿 레인저) `뿌리 쐐기 말뚝` (`vfx_06_root_stake`, 3 쐐기시 · 4 뿌리 쐐기시)!

Each proposal replaces the plain brown vertical peg with an unmistakable Ranger Stake-Arrow + Root Impact design:
  1. 01_worldtree_great_arrow  — 고목 거대 쐐기화살 & 뿌리 속박 (72° 사선 강타 엘프 대궁화살 + 지면 4줄기 생동감 뿌리 결박)
  2. 02_emerald_spirit_harpoon — 정령 에메랄드 창쐐기 & 돌풍링 (수정 에메랄드 정령 쐐기창 + 이중 역회전 바람 충격파)
  3. 03_triple_root_barbs      — 3연 뿌리 쐐기 다발 & 덩굴 둥지 (시간차 3발 깃털 쐐기화살 + 지면 균열·얽힘 뿌리 둥지)
  4. 04_amber_totem_pierce     — 황금 룬 쐐기화살 & 지진 뿌리 균열 (고무력화 황금 룬 화살 강하 + 용암빛 대신 신록·호박 지진 균열)
  5. 05_blooming_briar_lance   — 덩굴 감김 쐐기창 & 잎새 폭발 (사선 쐐기화살에 신록 덩굴이 나선으로 감아오르며 잎새·가시 전개)

Outputs to:
  Character-Production/Playable12-Sephiria-Tiny/09_forest_archer/VFX-RootStake5/
    - Preview-Archer-RootStake-5Designs.png
    - index.html (Interactive 24fps comparison viewer with target hitbox & background switcher!)
"""
from __future__ import annotations

import json
import math
import shutil
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw

from build_guardian_vfx_stained5 import (
    N_FRAMES, FPS_DEFAULT, S96,
    INK, WHITE, CREAM, LEMON, GOLD, GOLD_D, AMBER,
    clamp01, remap, ease_out_cubic, ease_out_quad, ease_in_quad, lerp, with_alpha,
    new_buf, put, add_outline, draw_disc, draw_pixel_sparkle, draw_tapered_flare,
    draw_ring_px, draw_pixel_shard, load_font, to_data_uri,
)
from tier2_concept_vfx_lib import (
    CX96, CY_GROUND,
    AR_W, AR_L, AR_M, AR_D, AR_WW, AR_WL, AR_WND, AR_WD, AR_WDD,
    _line_px, _ellipse_fill, _draw_poly_fill, _blit_buf, _draw_leaf_px,
)

REPO_ROOT = Path(__file__).resolve().parents[3]
SEPH_ROOT = REPO_ROOT / "Character-Production" / "Playable12-Sephiria-Tiny"
CHAR_ROOT = SEPH_ROOT / "09_forest_archer"
OUT_ROOT  = CHAR_ROOT / "VFX-RootStake5"

SOIL_D = (44, 34, 30, 255)
SOIL_M = (94, 68, 48, 255)
WOOD_H = (188, 134, 80, 255)
ROOT_D = (42, 74, 38, 255)


def _draw_angled_stake_arrow(
    sp: np.ndarray, tip_x: float, tip_y: float, ang_deg: float, length: float = 36.0,
    style: str = "wood", glow_band: bool = True,
):
    """
    Draw a sculpted, ornate Ranger Great-Arrow / Stake Arrow onto `sp` (ready for 1px INK outline!):
      - `ang_deg` is direction FROM tip TOWARD fletched tail (e.g. -90 = straight up, -108 = leaning left-up).
      - Features broad leaf-shaped arrowhead, glowing rune collar, solid wooden/crystal shaft & feathered fletching!
    """
    rad = math.radians(ang_deg)
    ux, uy = math.cos(rad), math.sin(rad)   # unit vector from tip -> tail
    nx, ny = -uy, ux                         # perpendicular

    if style == "crystal":
        c_tip_hi, c_tip_lo = WHITE, AR_WL
        c_sh_hi, c_sh_lo = AR_WW, AR_WND
        c_fl_hi, c_fl_lo = WHITE, AR_L
    elif style == "gold":
        c_tip_hi, c_tip_lo = WHITE, GOLD
        c_sh_hi, c_sh_lo = LEMON, AMBER
        c_fl_hi, c_fl_lo = WHITE, AR_L
    else:
        c_tip_hi, c_tip_lo = WHITE, AR_L
        c_sh_hi, c_sh_lo = WOOD_H, AR_WDD
        c_fl_hi, c_fl_lo = AR_L, AR_M

    steps = max(24, int(length * 2.0))
    for i in range(steps + 1):
        s = i / steps  # 0 at buried tip -> 1 at top tail fletching
        px = tip_x + ux * (length * s)
        py = tip_y + uy * (length * s)
        if s < 0.28:
            # Sharp broadhead / barbed stake point
            u_h = s / 0.28
            hw = 3.8 * (u_h ** 0.78)
            c0, c1 = c_tip_hi, c_tip_lo
        elif s < 0.34:
            # Ornamental golden collar guard
            hw = 2.6
            c0, c1 = LEMON, GOLD
        elif s < 0.74:
            # Solid shaft with optional emerald/gold rune wrap bands
            hw = 1.4
            is_rune = glow_band and (int(s * 24) % 3 == 0)
            c0 = WHITE if is_rune else c_sh_hi
            c1 = AR_L if is_rune else c_sh_lo
        else:
            # Sweeping feathered ranger fletching (notched V-feathers!)
            u_f = (s - 0.74) / 0.26
            hw = 4.6 * math.sin(u_f * math.pi * 0.85) + 1.2
            c0, c1 = c_fl_hi, c_fl_lo
        n_w = max(1, int(math.ceil(hw)))
        for dv in np.linspace(-hw, hw, max(3, n_w * 3)):
            if s >= 0.78 and abs(dv) < 0.9 and s > 0.92:
                continue  # crisp nock V-notch at very end
            gx, gy = int(round(px + nx * dv)), int(round(py + ny * dv))
            put(sp, gx, gy, c0 if dv <= 0 else c1)


def _draw_cracked_root_nest(b: np.ndarray, sp: np.ndarray, rx: float, ry: float, erupt: float, alpha: float, gold_veins: bool = False):
    """Organic cracked earth crater + coiled horizontal root nest + flared base leaves (matches Thorn Vine craft!)."""
    _ellipse_fill(b, CX96, CY_GROUND, rx * 0.88, ry * 0.90, with_alpha((32, 46, 30, 145), alpha))
    _ellipse_fill(b, CX96, CY_GROUND, rx * 0.56, ry * 0.56, with_alpha((22, 26, 22, 178), alpha))
    cracks = [(-27, -2), (-19, 8), (-5, 11), (13, 9), (27, -2), (16, -9), (-14, -9)]
    for idx, (dx, dy) in enumerate(cracks):
        ex, ey = CX96 + dx * erupt, CY_GROUND + dy * erupt
        mx = CX96 + dx * 0.52 * erupt + (2.5 if idx % 2 == 0 else -2.5)
        my = CY_GROUND + dy * 0.52 * erupt + (-1.5 if idx % 2 == 0 else 1.5)
        c_cr = GOLD if (gold_veins and idx % 2 == 0) else ROOT_D
        _line_px(b, CX96, CY_GROUND, mx, my, with_alpha(c_cr, alpha), thick=2)
        _line_px(b, mx, my, ex, ey, with_alpha(AMBER if gold_veins else AR_D, alpha), thick=1)
    # Coiled horizontal root collar inside `sp` (outlined cleanly with INK!)
    for a0, a1, y_off, col_r in [
        (math.pi * 0.08, math.pi * 0.92, 1.5, AR_WDD),
        (math.pi * 0.14, math.pi * 0.86, -1.2, AR_WD if not gold_veins else GOLD_D),
    ]:
        prev = None
        for k in range(25):
            a = lerp(a0, a1, k / 24.0)
            bx = CX96 + math.cos(a) * rx * 0.72
            by = CY_GROUND + math.sin(a) * ry * 0.78 + y_off + math.sin(k * 1.1) * 1.0
            if prev is not None:
                _line_px(sp, prev[0], prev[1], bx, by, col_r, thick=2)
            prev = (bx, by)
    for lx, ly, lang in [
        (CX96 - rx * 0.62, CY_GROUND + 1, 162),
        (CX96 - rx * 0.34, CY_GROUND + 4, 145),
        (CX96 + rx * 0.34, CY_GROUND + 4, 35),
        (CX96 + rx * 0.62, CY_GROUND + 1, 18),
    ]:
        _draw_leaf_px(sp, lx, ly, lang, 5.0 * erupt + 1.0, 2.2 * erupt + 0.5, AR_W, AR_L, AR_D)


# ==============================================================================
# PROPOSAL 1: 01_worldtree_great_arrow (고목 거대 쐐기화살 & 뿌리 속박)
# ==============================================================================
def make_p1_worldtree_great_arrow() -> list[Image.Image]:
    """72-deg angled Elven Great-Arrow slams down + 4 thick twisting living roots erupt to bind target!"""
    frames = []
    for fi in range(N_FRAMES):
        u = fi / (N_FRAMES - 1)
        b = new_buf()
        alpha = clamp01(1.0 - ease_in_quad(remap(u, 0.68, 1.0)))
        drop = ease_out_cubic(min(1.0, u * 3.8))
        tip_x = lerp(CX96 - 11.0, float(CX96), drop)
        tip_y = lerp(CY_GROUND - 34.0, float(CY_GROUND + 2.0), drop)

        sp = new_buf()
        if u > 0.14:
            ru = ease_out_cubic(min(1.0, remap(u, 0.14, 0.65)))
            rx, ry = lerp(9.0, 31.0, ru), lerp(4.0, 12.8, ru)
            _draw_cracked_root_nest(b, sp, rx, ry, ru, alpha, gold_veins=False)
            draw_ring_px(b, CX96, CY_GROUND, rx, ry, 1.5, [WHITE, AR_L, AR_M], phase=u * 2.5, gaps=4, alpha_mul=alpha * 0.88)
            # 4 living ancient roots bursting upward & curving inward like a wooden-emerald snare!
            for r_i, (xo, h_m, dir_s) in enumerate([(-19, 22, 1), (-9, 28, 1), (9, 28, -1), (19, 22, -1)]):
                prev = None
                for k in range(15):
                    s = k / 14.0
                    ry_p = (CY_GROUND + 1) - h_m * ru * s
                    rx_p = CX96 + xo * (1.0 - 0.32 * s) + math.sin(s * 3.5 + r_i) * 3.0 * dir_s
                    if prev is not None:
                        _line_px(sp, prev[0], prev[1], rx_p, ry_p, AR_WD if s < 0.45 else AR_M, thick=2 if s < 0.65 else 1)
                    prev = (rx_p, ry_p)
            # Sonic wind ring flashing on impact!
            if u < 0.46:
                wa = 1.0 - remap(u, 0.14, 0.46)
                draw_ring_px(b, CX96, CY_GROUND - 8, lerp(8.0, 26.0, 1.0 - wa), lerp(4.0, 10.0, 1.0 - wa), 1.4, [WHITE, AR_WW, AR_L], alpha_mul=wa)
        else:
            # Speed trail while great-arrow slams down
            draw_tapered_flare(b, tip_x, tip_y, -108, 30, 3.2, [WHITE, AR_L, AR_M], alpha_mul=0.85)

        _draw_angled_stake_arrow(sp, tip_x, tip_y, ang_deg=-108.0, length=42.0, style="wood", glow_band=True)
        sp = add_outline(sp, INK, alpha_thresh=40)
        _blit_buf(b, sp, alpha)
        for k in range(4):
            draw_pixel_sparkle(b, CX96 + math.cos(k * 1.57 + u * 3.0) * 18, CY_GROUND - 10 - u * 18, 2 if k % 2 == 0 else 1, WHITE, AR_L, alpha_mul=alpha)
        frames.append(Image.fromarray(b, "RGBA"))
    return frames


# ==============================================================================
# PROPOSAL 2: 02_emerald_spirit_harpoon (정령 에메랄드 창쐐기 & 돌풍링)
# ==============================================================================
def make_p2_emerald_spirit_harpoon() -> list[Image.Image]:
    """Luminous faceted emerald-aqua crystal spirit harpoon slams into a dual counter-rotating wind rune circle!"""
    frames = []
    for fi in range(N_FRAMES):
        u = fi / (N_FRAMES - 1)
        b = new_buf()
        alpha = clamp01(1.0 - ease_in_quad(remap(u, 0.68, 1.0)))
        drop = ease_out_cubic(min(1.0, u * 4.0))
        tip_y = lerp(CY_GROUND - 36.0, float(CY_GROUND + 2.0), drop)

        if u > 0.12:
            ru = ease_out_cubic(min(1.0, remap(u, 0.12, 0.65)))
            rx, ry = lerp(10.0, 32.0, ru), lerp(4.0, 13.0, ru)
            _ellipse_fill(b, CX96, CY_GROUND, rx * 0.85, ry * 0.85, with_alpha((54, 194, 182, 68), alpha))
            draw_ring_px(b, CX96, CY_GROUND, rx, ry, 1.6, [WHITE, AR_WW, AR_WL], phase=u * 3.5, gaps=0, alpha_mul=alpha * 0.92)
            draw_ring_px(b, CX96, CY_GROUND, rx * 0.60, ry * 0.60, 1.3, [WHITE, LEMON, AR_L], phase=-u * 4.5, gaps=4, alpha_mul=alpha * 0.88)
            # Ascending zephyr pressure ring climbing up the embedded spirit harpoon!
            cu = remap(u, 0.14, 0.78)
            if 0.0 < cu < 1.0:
                draw_ring_px(b, CX96, CY_GROUND - 4 - cu * 28, lerp(16.0, 8.0, cu), lerp(6.0, 3.0, cu), 1.3, [WHITE, AR_WW, AR_L], phase=cu * 6.0, gaps=3, alpha_mul=alpha * math.sin(cu * math.pi))
        else:
            draw_tapered_flare(b, CX96, tip_y, -90, 28, 3.6, [WHITE, AR_WW, AR_WL, AR_WND], alpha_mul=0.90)

        sp = new_buf()
        # Crystal spirit harpoon + twin floating emerald wing-barbs flanking the shaft!
        _draw_angled_stake_arrow(sp, CX96, tip_y, ang_deg=-90.0, length=42.0, style="crystal", glow_band=True)
        if u > 0.14:
            # Ground-anchoring crystal root prongs at the base of the harpoon
            for side in (-1, 1):
                _line_px(sp, CX96, CY_GROUND + 1, CX96 + side * 12, CY_GROUND - 5, AR_WL, thick=2)
                _line_px(sp, CX96 + side * 12, CY_GROUND - 5, CX96 + side * 16, CY_GROUND + 2, AR_L, thick=1)
        sp = add_outline(sp, INK, alpha_thresh=40)
        _blit_buf(b, sp, alpha)
        for k in range(5):
            a = u * 4.0 + k * 1.256
            draw_pixel_shard(b, CX96 + math.cos(a) * 20, CY_GROUND - 12 - u * 14 + math.sin(a) * 6, math.degrees(a), 3.0, 1.5, WHITE, AR_WW, AR_WND, outline_col=INK, alpha_mul=alpha)
        frames.append(Image.fromarray(b, "RGBA"))
    return frames


# ==============================================================================
# PROPOSAL 3: 03_triple_root_barbs (3연 뿌리 쐐기 다발 & 덩굴 둥지)
# ==============================================================================
def make_p3_triple_root_barbs() -> list[Image.Image]:
    """3 staggered feathered Ranger Stake-Arrows slam into a cracked root-nest trap (center -> left -> right)!"""
    frames = []
    stakes = [
        (0.00, CX96,      CY_GROUND + 2, -90.0, 38.0, "gold"),
        (0.10, CX96 - 10, CY_GROUND + 1, -112.0, 33.0, "wood"),
        (0.18, CX96 + 10, CY_GROUND + 1, -68.0, 33.0, "wood"),
    ]
    for fi in range(N_FRAMES):
        u = fi / (N_FRAMES - 1)
        b = new_buf()
        alpha = clamp01(1.0 - ease_in_quad(remap(u, 0.68, 1.0)))
        sp = new_buf()
        if u > 0.10:
            ru = ease_out_cubic(min(1.0, remap(u, 0.10, 0.62)))
            rx, ry = lerp(10.0, 31.0, ru), lerp(4.0, 12.6, ru)
            _draw_cracked_root_nest(b, sp, rx, ry, ru, alpha, gold_veins=False)
            draw_ring_px(b, CX96, CY_GROUND, rx, ry, 1.5, [LEMON, AR_L, AR_D], phase=u * 2.5, gaps=4, alpha_mul=alpha * 0.88)

        for t0, tx_end, ty_end, ang_d, ln, st in stakes:
            su = remap(u, t0, min(1.0, t0 + 0.26))
            if su <= 0.0:
                continue
            drop = ease_out_cubic(su)
            rad = math.radians(ang_d)
            tx = tx_end + math.cos(rad) * lerp(30.0, 0.0, drop)
            ty = ty_end + math.sin(rad) * lerp(30.0, 0.0, drop)
            if drop < 0.9:
                draw_tapered_flare(b, tx, ty, ang_d, 22, 2.4, [WHITE, LEMON if st == "gold" else AR_L], alpha_mul=alpha * 0.85)
            _draw_angled_stake_arrow(sp, tx, ty, ang_deg=ang_d, length=ln, style=st, glow_band=True)

        sp = add_outline(sp, INK, alpha_thresh=40)
        _blit_buf(b, sp, alpha)
        # Flying dirt clods & leaves kicked up on slam!
        for k in range(6):
            a = math.radians(-165 + k * 33)
            r_c = lerp(6.0, 26.0, ease_out_quad(u))
            px = CX96 + math.cos(a) * r_c
            py = CY_GROUND - math.sin(min(1.0, u * 1.35) * math.pi) * (14 + (k % 3) * 5)
            if k % 2 == 0:
                draw_pixel_shard(b, px, py, k * 60 + u * 220, 2.8, 1.5, AR_W, AR_L, AR_D, outline_col=INK, alpha_mul=alpha)
            else:
                draw_pixel_shard(b, px, py, k * 55 - u * 190, 2.4, 1.5, SOIL_M, SOIL_D, INK, outline_col=INK, alpha_mul=alpha)
        frames.append(Image.fromarray(b, "RGBA"))
    return frames


# ==============================================================================
# PROPOSAL 4: 04_amber_totem_pierce (황금 룬 쐐기화살 & 지진 뿌리 균열)
# ==============================================================================
def make_p4_amber_totem_pierce() -> list[Image.Image]:
    """High-stagger Golden-Amber Runic Broadhead Stake drops with an impact flash + glowing seismic root cracks!"""
    frames = []
    for fi in range(N_FRAMES):
        u = fi / (N_FRAMES - 1)
        b = new_buf()
        alpha = clamp01(1.0 - ease_in_quad(remap(u, 0.68, 1.0)))
        drop = ease_out_cubic(min(1.0, u * 4.2))
        tip_y = lerp(CY_GROUND - 38.0, float(CY_GROUND + 2.0), drop)

        sp = new_buf()
        if u > 0.12:
            ru = ease_out_cubic(min(1.0, remap(u, 0.12, 0.64)))
            rx, ry = lerp(11.0, 34.0, ru), lerp(4.5, 13.8, ru)
            _draw_cracked_root_nest(b, sp, rx, ry, ru, alpha, gold_veins=True)
            draw_ring_px(b, CX96, CY_GROUND, rx, ry, 1.7, [WHITE, LEMON, GOLD, AMBER], phase=u * 3.0, gaps=4, alpha_mul=alpha * 0.92)
            # Crisp high-stagger golden cross-impact flash on hit!
            if u < 0.44:
                fa = 1.0 - remap(u, 0.12, 0.44)
                draw_tapered_flare(b, CX96, CY_GROUND - 2, 0, 28 * (1.0 - fa * 0.4), 3.2 * fa, [WHITE, LEMON, GOLD], alpha_mul=fa)
                draw_tapered_flare(b, CX96, CY_GROUND - 2, 180, 28 * (1.0 - fa * 0.4), 3.2 * fa, [WHITE, LEMON, GOLD], alpha_mul=fa)
                draw_tapered_flare(b, CX96, CY_GROUND - 2, -90, 36 * (0.4 + 0.6 * fa), 3.4 * fa, [WHITE, LEMON, AR_L], alpha_mul=fa)
        else:
            draw_tapered_flare(b, CX96, tip_y, -90, 34, 4.0, [WHITE, LEMON, GOLD, AMBER], alpha_mul=0.92)

        _draw_angled_stake_arrow(sp, CX96, tip_y, ang_deg=-90.0, length=43.0, style="gold", glow_band=True)
        sp = add_outline(sp, INK, alpha_thresh=40)
        _blit_buf(b, sp, alpha)
        for k in range(6):
            a = k * 1.047 + 0.3
            r_s = lerp(6.0, 29.0, ease_out_quad(u))
            sx = CX96 + math.cos(a) * r_s
            sy = CY_GROUND - math.sin(min(1.0, u * 1.3) * math.pi) * (16 + k * 2.5)
            draw_pixel_shard(b, sx, sy, k * 60 + u * 240, 3.0, 1.7, WHITE, LEMON if k % 2 == 0 else AR_L, AMBER, outline_col=INK, alpha_mul=alpha)
        frames.append(Image.fromarray(b, "RGBA"))
    return frames


# ==============================================================================
# PROPOSAL 5: 05_blooming_briar_lance (덩굴 감김 쐐기창 & 잎새 폭발)
# ==============================================================================
def make_p5_blooming_briar_lance() -> list[Image.Image]:
    """Angled stake arrow pierces earth -> living emerald briar vines spiral rapidly UP the shaft into a thorn-leaf crown!"""
    frames = []
    for fi in range(N_FRAMES):
        u = fi / (N_FRAMES - 1)
        b = new_buf()
        alpha = clamp01(1.0 - ease_in_quad(remap(u, 0.68, 1.0)))
        drop = ease_out_cubic(min(1.0, u * 4.2))
        tip_x = lerp(CX96 + 9.0, float(CX96), drop)
        tip_y = lerp(CY_GROUND - 34.0, float(CY_GROUND + 2.0), drop)

        sp = new_buf()
        if u > 0.12:
            ru = ease_out_cubic(min(1.0, remap(u, 0.12, 0.64)))
            rx, ry = lerp(9.0, 30.0, ru), lerp(3.8, 12.2, ru)
            _draw_cracked_root_nest(b, sp, rx, ry, ru, alpha, gold_veins=False)
            draw_ring_px(b, CX96, CY_GROUND, rx, ry, 1.5, [WHITE, AR_L, AR_M], phase=-u * 3.0, gaps=4, alpha_mul=alpha * 0.88)

        _draw_angled_stake_arrow(sp, tip_x, tip_y, ang_deg=-76.0, length=42.0, style="wood", glow_band=True)

        # Living emerald vine spiraling UP around the embedded stake arrow shaft!
        if u > 0.14:
            climb = ease_out_cubic(min(1.0, remap(u, 0.14, 0.68)))
            rad = math.radians(-76.0)
            ux, uy = math.cos(rad), math.sin(rad)
            nx, ny = -uy, ux
            prev = None
            for k in range(25):
                s = (k / 24.0) * climb
                ang_v = s * 9.5 + u * 2.0
                off = math.sin(ang_v) * (5.2 * (1.0 - 0.3 * s))
                vx = CX96 + ux * (38.0 * s) + nx * off
                vy = (CY_GROUND + 1) + uy * (38.0 * s) + ny * off
                if prev is not None:
                    _line_px(sp, prev[0], prev[1], vx, vy, AR_L if math.cos(ang_v) > 0 else AR_M, thick=2)
                    if k in (7, 14, 21) and s > 0.15:
                        _draw_leaf_px(sp, vx + (4 if off >= 0 else -4), vy - 1, -30 if off >= 0 else -150, 4.4, 2.0, AR_W, AR_L, AR_D)
                prev = (vx, vy)
        sp = add_outline(sp, INK, alpha_thresh=40)
        _blit_buf(b, sp, alpha)
        for k in range(5):
            p = (u * 1.3 + k * 0.2) % 1.0
            a = k * 1.256 + u * 3.0
            _draw_leaf_px(b, CX96 + math.cos(a) * (10 + 16 * p), CY_GROUND - 8 - p * 30, math.degrees(a), 3.4, 1.6, AR_W, AR_L, AR_D, alpha_mul=alpha * math.sin(p * math.pi))
        frames.append(Image.fromarray(b, "RGBA"))
    return frames


PROPOSALS = [
    {
        "id": "01_worldtree_great_arrow", "num": "시안 1",
        "ko": "고목 거대 쐐기화살 & 뿌리 속박", "en": "Worldtree Great-Arrow & Root Snare",
        "tag": "72° 사선 강타 대궁화살 + 지면 4줄기 뿌리 속박",
        "desc": "사선으로 강하게 꽂히는 1px 아웃라인 엘프 대궁화살과 함께 균열 둥지에서 4줄기 고목 뿌리가 솟아올라 보스를 속박합니다.",
        "accent": (146, 240, 146), "fn": make_p1_worldtree_great_arrow,
    },
    {
        "id": "02_emerald_spirit_harpoon", "num": "시안 2",
        "ko": "정령 에메랄드 창쐐기 & 돌풍링", "en": "Spirit Emerald Harpoon Stake",
        "tag": "수정 에메랄드 정령창 + 이중 역회전 돌풍 마법진",
        "desc": "투명하게 빛나는 수정 에메랄드 정령 쐐기창이 지면에 꽂히며 이중 돌풍 룬 링과 상승 기류를 일으킵니다.",
        "accent": (136, 238, 224), "fn": make_p2_emerald_spirit_harpoon,
    },
    {
        "id": "03_triple_root_barbs", "num": "시안 3",
        "ko": "3연 뿌리 쐐기 다발 & 덩굴 둥지", "en": "Triple Root-Stake Cluster",
        "tag": "시간차 3발 쐐기화살(중앙 황금 + 좌우 목재) + 균열 뿌리 둥지",
        "desc": "단독 말뚝 대신 3발의 깃털 쐐기화살이 시간차로 지면 뿌리 둥지에 연속으로 꽂히며 흙덩이와 잎사귀가 튀어오릅니다.",
        "accent": (192, 246, 134), "fn": make_p3_triple_root_barbs,
    },
    {
        "id": "04_amber_totem_pierce", "num": "시안 4",
        "ko": "황금 룬 쐐기화살 & 지진 뿌리 균열", "en": "Golden Rune Stake & Seismic Roots",
        "tag": "고무력화 황금 룬 화살 강하 + 호박·황금 지진 뿌리 균열",
        "desc": "4번 무력화 스킬에 걸맞은 묵직한 타격감! 황금 룬 대형 화살이 십자 섬광과 함께 꽂히며 황금 뿌리 균열이 갈라집니다.",
        "accent": (255, 224, 120), "fn": make_p4_amber_totem_pierce,
    },
    {
        "id": "05_blooming_briar_lance", "num": "시안 5",
        "ko": "덩굴 감김 쐐기창 & 잎새 폭발", "en": "Blooming Briar-Arrow Stake",
        "tag": "사선 쐐기화살 + 화살대를 타고 나선으로 감아오르는 신록 덩굴",
        "desc": "지면 뿌리 둥지에 꽂힌 사선 쐐기화살을 타고 살아있는 신록 덩굴과 잎새가 나선으로 감아오르며 흩날립니다.",
        "accent": (122, 234, 158), "fn": make_p5_blooming_briar_lance,
    },
]


def main():
    if OUT_ROOT.exists():
        shutil.rmtree(OUT_ROOT)
    OUT_ROOT.mkdir(parents=True, exist_ok=True)

    built = []
    for p in PROPOSALS:
        frames = p["fn"]()
        sheet = Image.new("RGBA", (S96 * N_FRAMES, S96), (0, 0, 0, 0))
        pdir = OUT_ROOT / p["id"]
        pdir.mkdir(parents=True, exist_ok=True)
        for fi, im in enumerate(frames):
            sheet.alpha_composite(im, (fi * S96, 0))
        sheet.save(pdir / f"{p['id']}_24F_Sheet.png", format="PNG")
        built.append({**p, "_frames": frames, "_sheet": sheet})
        print(f"  [{p['num']}] {p['ko']} -> {N_FRAMES}F ({sheet.width}x{sheet.height})")

    # Build Master Preview PNG (8 sampled keyframes per proposal)
    f_title = load_font(22, bold=True)
    f_sub   = load_font(13, bold=False)
    f_name  = load_font(15, bold=True)
    f_tag   = load_font(11, bold=False)

    picks = [0, 3, 6, 9, 12, 15, 18, 21]
    cw, ch = 1130, 198
    W, H = cw + 28, 82 + len(built) * (ch + 10) + 16
    img = Image.new("RGBA", (W, H), (18, 22, 32, 255))
    dr = ImageDraw.Draw(img)
    dr.text((16, 14), "ASTELLA · 09 숲의 궁수(스피릿 레인저) `뿌리 쐐기 말뚝` 신규 시안 5종 (순수 도트 96×96 · 24F @ 24fps)", fill=(158, 244, 146, 255), font=f_title)
    dr.text((16, 44), "대상 히트박스 최단점(target_hitbox_closest) 강타 기준 · 24프레임 중 8키프레임 샘플", fill=(182, 206, 226, 255), font=f_sub)

    for idx, item in enumerate(built):
        x0, y0 = 14, 78 + idx * (ch + 10)
        ac = item["accent"]
        dr.rounded_rectangle([x0, y0, x0 + cw, y0 + ch], radius=10, fill=(28, 34, 48, 255), outline=(86, 112, 96, 255))
        dr.rounded_rectangle([x0 + 12, y0 + 10, x0 + 74, y0 + 30], radius=5, fill=(ac[0], ac[1], ac[2], 255))
        dr.text((x0 + 21, y0 + 12), item["num"], fill=(18, 20, 28, 255), font=f_tag)
        dr.text((x0 + 84, y0 + 9), f"{item['ko']}  ({item['en']})  ·  {item['tag']}", fill=(246, 248, 240, 255), font=f_name)
        dr.text((x0 + 12, y0 + 34), item["desc"], fill=(180, 202, 222, 255), font=f_tag)

        for si, fi in enumerate(picks):
            bx = x0 + 12 + si * 138
            by = y0 + 54
            dr.rounded_rectangle([bx, by, bx + 132, by + 134], radius=6, fill=(40, 50, 66, 255), outline=(74, 98, 118, 255))
            img.alpha_composite(item["_frames"][fi].resize((128, 128), Image.Resampling.NEAREST), (bx + 2, by + 2))
            dr.text((bx + 6, by + 118), f"F{fi}", fill=(208, 226, 238, 255), font=f_tag)

    prev_p = OUT_ROOT / "Preview-Archer-RootStake-5Designs.png"
    img.convert("RGB").save(prev_p)
    print("Saved 5-proposal preview:", prev_p)

    # Interactive 24fps HTML Viewer!
    payload = [
        {
            "id": item["id"], "num": item["num"], "ko": item["ko"], "en": item["en"],
            "tag": item["tag"], "desc": item["desc"], "accent": f"rgb({item['accent'][0]},{item['accent'][1]},{item['accent'][2]})",
            "sheet": to_data_uri(item["_sheet"]),
        }
        for item in built
    ]
    html = f"""<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="utf-8" />
<title>ASTELLA · 09 숲의 궁수 `뿌리 쐐기 말뚝` 시안 5종 (24fps 도트 비교)</title>
<style>
  * {{ box-sizing: border-box; }}
  body {{ margin: 0; padding: 18px 20px 36px; background: #121720; color: #eceef5; font-family: "Malgun Gothic", sans-serif; max-width: 1120px; margin-left: auto; margin-right: auto; }}
  h1 {{ margin: 0 0 6px; font-size: 21px; color: #9ef492; }}
  .sub {{ color: #a4b8cf; font-size: 12.5px; margin-bottom: 14px; line-height: 1.5; }}
  .bar {{ display: flex; flex-wrap: wrap; gap: 8px; align-items: center; background: #1b2232; border: 1px solid #354e40; border-radius: 10px; padding: 8px 12px; margin-bottom: 14px; }}
  button {{ background: #263148; color: #e8f0fa; border: 1px solid #485b7c; border-radius: 6px; padding: 5px 10px; font-size: 12px; cursor: pointer; font-family: inherit; }}
  button.active {{ background: #84e480; color: #121820; border-color: #c2ffbe; font-weight: 700; }}
  .grid {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 12px; }}
  .card {{ background: #1b2232; border: 1px solid #354e40; border-radius: 12px; padding: 12px; display: flex; flex-direction: column; gap: 8px; }}
  .hd {{ display: flex; align-items: center; gap: 8px; }}
  .badge {{ font-size: 11px; font-weight: 800; color: #121720; padding: 2px 8px; border-radius: 5px; }}
  .title {{ font-size: 14.5px; font-weight: 700; color: #f6f8f0; }}
  .tag {{ font-size: 11px; color: #9cd4a4; }}
  .desc {{ font-size: 11.5px; color: #b6c8de; line-height: 1.4; min-height: 32px; }}
  .stage {{ border-radius: 10px; border: 1px solid #425d50; display: flex; align-items: center; justify-content: center; height: 296px; position: relative; }}
  canvas {{ image-rendering: pixelated; }}
  .fbadge {{ position: absolute; bottom: 6px; right: 8px; font-size: 11px; color: #d6f8d8; background: rgba(14,18,28,0.8); padding: 2px 7px; border-radius: 4px; }}
</style>
</head>
<body>
  <h1>ASTELLA · 09 숲의 궁수(스피릿 레인저) `뿌리 쐐기 말뚝` 신규 시안 5종</h1>
  <div class="sub">순수 도트 <b>96×96 · 24F @ 24fps</b> · 대상 히트박스 최단점(<b>target_hitbox_closest</b>) 기준 · 5가지 쐐기화살 컨셉을 실시간 24fps로 비교해 보세요!</div>
  <div class="bar">
    <button id="btnPlay" class="active">▶ 24fps 재생</button>
    <button class="spbtn" data-sp="0.5">0.5×</button>
    <button class="spbtn active" data-sp="1">1×</button>
    <button class="spbtn" data-sp="1.5">1.5×</button>
    <button class="bgbtn active" data-bg="#283244">성소</button>
    <button class="bgbtn" data-bg="#4a6c42">잔디</button>
    <button class="bgbtn" data-bg="#6f5235">흙길</button>
    <button class="bgbtn" data-bg="#141824">다크</button>
  </div>
  <div class="grid" id="grid"></div>
<script>
const ITEMS = {json.dumps(payload, ensure_ascii=False)};
const SHEETS = Object.fromEntries(ITEMS.map(it => {{ const i = new Image(); i.src = it.sheet; return [it.id, i]; }}));
let playing = true, speed = 1.0, bg = "#283244", fi = 0, acc = 0;
const cards = [];
const grid = document.getElementById("grid");
for (const it of ITEMS) {{
  const el = document.createElement("div");
  el.className = "card";
  el.innerHTML = `
    <div class="hd"><span class="badge" style="background:${{it.accent}}">${{it.num}}</span><span class="title">${{it.ko}}</span></div>
    <div class="tag">${{it.tag}}</div>
    <div class="desc">${{it.desc}}</div>
    <div class="stage" style="background:${{bg}}"><canvas width="288" height="288" style="width:288px;height:288px;"></canvas><span class="fbadge">F0</span></div>`;
  const cv = el.querySelector("canvas");
  const ctx = cv.getContext("2d"); ctx.imageSmoothingEnabled = false;
  cards.push({{ it, cv, ctx, stage: el.querySelector(".stage"), fbadge: el.querySelector(".fbadge") }});
  grid.appendChild(el);
}}
let last = performance.now();
function tick(ts) {{
  const dt = Math.min(0.08, (ts - last) / 1000.0); last = ts;
  if (playing) {{
    acc += dt * speed;
    const step = 1.0 / 24.0;
    const hold = (fi === 23) ? step * 5.0 : step;
    if (acc >= hold) {{ acc = 0; fi = (fi + 1) % 24; }}
  }}
  for (const c of cards) {{
    c.ctx.imageSmoothingEnabled = false;
    c.ctx.clearRect(0, 0, 288, 288);
    // Subtle target hitbox ring indicator at pivot (144, 210)
    c.ctx.strokeStyle = "rgba(255, 118, 134, 0.35)"; c.ctx.lineWidth = 1.5; c.ctx.setLineDash([4, 4]);
    c.ctx.beginPath(); c.ctx.ellipse(144, 210, 44, 18, 0, 0, Math.PI * 2); c.ctx.stroke(); c.ctx.setLineDash([]);
    const sh = SHEETS[c.it.id];
    if (sh && sh.complete) c.ctx.drawImage(sh, fi * 96, 0, 96, 96, 0, 0, 288, 288);
    c.fbadge.textContent = `F${{fi}} / 23`;
  }}
  requestAnimationFrame(tick);
}}
requestAnimationFrame(tick);
document.getElementById("btnPlay").onclick = function() {{ playing = !playing; this.classList.toggle("active", playing); this.textContent = playing ? "▶ 24fps 재생" : "⏸ 일시정지"; }};
document.querySelectorAll(".spbtn").forEach(b => b.onclick = () => {{ speed = parseFloat(b.dataset.sp); document.querySelectorAll(".spbtn").forEach(x => x.classList.toggle("active", x === b)); }});
document.querySelectorAll(".bgbtn").forEach(b => b.onclick = () => {{ bg = b.dataset.bg; document.querySelectorAll(".bgbtn").forEach(x => x.classList.toggle("active", x === b)); cards.forEach(c => c.stage.style.background = bg); }});
</script>
</body>
</html>
"""
    (OUT_ROOT / "index.html").write_text(html, encoding="utf-8")
    print("Saved 5-proposal interactive HTML viewer:", OUT_ROOT / "index.html")


if __name__ == "__main__":
    main()
