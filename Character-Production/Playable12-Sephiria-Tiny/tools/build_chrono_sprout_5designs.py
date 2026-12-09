"""
Build 5 Bespoke Pure Pixel-Art (96x96 · 24F @ 24fps · 1:1 Integer Texel · ZERO Blur)
Proposals for 04_chronomancer (시간술사 · 실반 오라클) `생명의 새싹 개화` (`vfx_02_sprout_bloom`, ally_feet)!

Each proposal is designed specifically to look breathtaking when spawned right under an ally's feet
(leaving the character's face/torso cleanly readable while wrapping them in rich Worldtree + Clockwork magic):
  1. 01_lotus_cradle           — 연꽃·세계수 꽃받침 개화 (6엽 에메랄드·황금 꽃잎이 발밑에서 우아하게 피어오름)
  2. 02_chrono_rewinding_bloom — 회중시계 역회전 개화 (시곗바늘이 거꾸로 감기며 상처를 되돌리고 꽃잎·잎새가 개화)
  3. 03_twin_vine_helix        — 이중 덩굴 나선 개화 (1px 아웃라인 신록·황금 쌍덩굴이 나선으로 감아올라 머리 위 화관 개화)
  4. 04_worldtree_canopy_arch  — 세계수 잎새 아치 & 아침햇살 (좌우 월계수 잎새 아치 + 상단 황금 꽃문장 + 대각선 햇살)
  5. 05_crystalline_dew_bud    — 수정 이슬·에메랄드 꽃봉오리 (발밑 수정 봉오리가 4엽 보석 꽃잎으로 갈라지며 청록 이슬링 확산)

Outputs to:
  Character-Production/Playable12-Sephiria-Tiny/04_chronomancer/VFX-SproutBloom5/
    - Preview-Chrono-SproutBloom-5Designs.png  (All 5 composited on real Chronomancer character!)
    - index.html                                (Interactive 24fps live viewer with character toggle & background switcher!)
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

from build_guardian_vfx_stained5 import (
    N_FRAMES, FPS_DEFAULT, S96,
    INK, WHITE, CREAM, LEMON, GOLD, GOLD_D, AMBER,
    clamp01, remap, ease_out_cubic, ease_out_quad, ease_in_quad, lerp, with_alpha,
    new_buf, put, add_outline, draw_disc, draw_pixel_sparkle, draw_tapered_flare,
    draw_ring_px, draw_pixel_shard, load_font, to_data_uri,
)
from tier2_concept_vfx_lib import (
    CX96, CY_GROUND,
    CH_W, CH_L, CH_M, CH_D, CH_TW, CH_TL, CH_T, CH_RL, CH_R,
    _line_px, _ellipse_fill, _draw_poly_fill, _blit_buf, _draw_clock_dial, _draw_leaf_px,
)

REPO_ROOT = Path(__file__).resolve().parents[3]
SEPH_ROOT = REPO_ROOT / "Character-Production" / "Playable12-Sephiria-Tiny"
CHAR_ROOT = SEPH_ROOT / "04_chronomancer"
OUT_ROOT  = CHAR_ROOT / "VFX-SproutBloom5"


def _draw_petal_3d(buf: np.ndarray, bx: float, by: float, tip_x: float, tip_y: float, width: float, c_hi, c_mid, c_sh, outline=None, alpha_mul: float = 1.0):
    """Lush pointed botanical blossom petal (base -> wide belly -> pointed tip)."""
    if alpha_mul <= 0.04:
        return
    dx, dy = tip_x - bx, tip_y - by
    ln = math.hypot(dx, dy)
    if ln < 2.0:
        return
    nx, ny = -dy / ln, dx / ln
    mx, my = bx + dx * 0.44, by + dy * 0.44
    pts = [
        (bx, by),
        (mx + nx * width, my + ny * width),
        (tip_x, tip_y),
        (mx - nx * width, my - ny * width),
    ]
    if outline is not None:
        sp = new_buf()
        _draw_poly_fill(sp, pts, c_mid)
        _draw_poly_fill(sp, [(bx, by), (mx + nx * width * 0.72, my + ny * width * 0.72), (tip_x, tip_y), (mx, my)], c_hi)
        _line_px(sp, bx, by, tip_x, tip_y, WHITE, 1)
        sp = add_outline(sp, outline, alpha_thresh=40)
        _blit_buf(buf, sp, alpha_mul)
    else:
        _draw_poly_fill(buf, pts, with_alpha(c_mid, alpha_mul))
        _draw_poly_fill(buf, [(bx, by), (mx + nx * width * 0.72, my + ny * width * 0.72), (tip_x, tip_y), (mx, my)], with_alpha(c_hi, alpha_mul))
        _line_px(buf, bx, by, tip_x, tip_y, with_alpha(WHITE, alpha_mul * 0.85), 1)


def _draw_blossom_bud(buf: np.ndarray, cx: float, cy: float, r: float, rot: float, c_hi, c_mid, alpha_mul: float = 1.0):
    """Crisp 5-petal mini pixel flower blossom with 1px dark outline."""
    if r < 1.5 or alpha_mul <= 0.05:
        return
    sp = new_buf()
    for k in range(5):
        a = rot + k * (2 * math.pi / 5.0)
        px = cx + math.cos(a) * r
        py = cy + math.sin(a) * r
        draw_disc(sp, px, py, max(1.4, r * 0.48), c_mid if k % 2 else c_hi)
    draw_disc(sp, cx, cy, max(1.3, r * 0.42), WHITE)
    sp = add_outline(sp, INK, alpha_thresh=40)
    _blit_buf(buf, sp, alpha_mul)


# ==============================================================================
# PROPOSAL 1: 01_lotus_cradle (연꽃·세계수 꽃받침 개화)
# ==============================================================================
def make_p1_lotus_cradle() -> list[Image.Image]:
    """Lush 6-petal emerald-gold Worldtree lotus blossom unfurling gracefully AROUND ally's feet!"""
    frames = []
    for fi in range(N_FRAMES):
        u = fi / (N_FRAMES - 1)
        b = new_buf()
        alpha = clamp01(min(1.0, (fi + 1) / 2.0) * (1.0 - ease_in_quad(remap(u, 0.68, 1.0))))
        open_p = ease_out_cubic(min(1.0, u * 1.9))

        # Soft ground healing pool + double emerald/gold bezel
        rx = lerp(11.0, 30.0, open_p)
        ry = rx * 0.40
        _ellipse_fill(b, CX96, CY_GROUND, rx * 0.88, ry * 0.88, with_alpha((68, 206, 122, 54), alpha))
        draw_ring_px(b, CX96, CY_GROUND, rx, ry, 1.5, [CH_W, CH_L, CH_M], phase=u * 2.4, gaps=0, alpha_mul=alpha * 0.90)
        draw_ring_px(b, CX96, CY_GROUND, rx * 0.62, ry * 0.62, 1.2, [WHITE, LEMON, GOLD], phase=-u * 3.0, gaps=6, alpha_mul=alpha * 0.85)

        # Back 3 lotus petals cupping upward behind ally's calves
        sp_back = new_buf()
        for k, ang_d in enumerate((-150, -90, -30)):
            a = math.radians(ang_d)
            bx = CX96 + math.cos(a) * rx * 0.42
            by = CY_GROUND + math.sin(a) * ry * 0.45
            spread = lerp(0.45, 1.08, open_p)
            tx = CX96 + math.cos(a) * rx * spread
            ty = CY_GROUND + math.sin(a) * ry * 0.55 - lerp(7.0, 17.0, open_p) * (1.15 if k == 1 else 0.92)
            _draw_petal_3d(sp_back, bx, by, tx, ty, 5.2 * open_p + 1.5, CH_W, CH_L, CH_M, outline=None, alpha_mul=0.88)
        sp_back = add_outline(sp_back, INK, alpha_thresh=40)
        _blit_buf(b, sp_back, alpha * 0.88)

        # Front 4 golden-rose-mint petals unfurling gracefully outward around the front rim (never covering face!)
        sp_front = new_buf()
        for k, ang_d in enumerate((22, 68, 112, 158)):
            a = math.radians(ang_d)
            bx = CX96 + math.cos(a) * rx * 0.46
            by = CY_GROUND + math.sin(a) * ry * 0.46
            tx = CX96 + math.cos(a) * rx * lerp(0.55, 1.16, open_p)
            ty = CY_GROUND + math.sin(a) * ry * lerp(0.55, 0.95, open_p) - lerp(4.0, 11.0, open_p)
            c_hi = WHITE if k in (1, 2) else CH_W
            c_mid = LEMON if k in (1, 2) else CH_L
            _draw_petal_3d(sp_front, bx, by, tx, ty, 4.8 * open_p + 1.4, c_hi, c_mid, GOLD if k in (1, 2) else CH_M, outline=None, alpha_mul=0.95)
        sp_front = add_outline(sp_front, INK, alpha_thresh=40)
        _blit_buf(b, sp_front, alpha)

        # Rising golden pollen spiral & gentle healing motes flanking the ally
        for k in range(6):
            p = (u * 1.25 + k / 6.0) % 1.0
            a = k * 1.047 + u * 3.2
            sx = CX96 + math.cos(a) * lerp(12.0, 22.0, p)
            sy = CY_GROUND - 4.0 - p * 36.0
            draw_pixel_sparkle(b, sx, sy, 2 if k % 2 == 0 else 1, WHITE, LEMON if k % 2 == 0 else CH_L, alpha_mul=alpha * math.sin(p * math.pi))
        frames.append(Image.fromarray(b, "RGBA"))
    return frames


# ==============================================================================
# PROPOSAL 2: 02_chrono_rewinding_bloom (회중시계 역회전 개화)
# ==============================================================================
def make_p2_chrono_rewinding_bloom() -> list[Image.Image]:
    """Chronomancer signature: Pocket-watch clock dial REWINDS counter-clockwise while emerald blossoms bloom!"""
    frames = []
    for fi in range(N_FRAMES):
        u = fi / (N_FRAMES - 1)
        b = new_buf()
        alpha = clamp01(min(1.0, (fi + 1) / 2.0) * (1.0 - ease_in_quad(remap(u, 0.68, 1.0))))
        open_p = ease_out_cubic(min(1.0, u * 1.9))
        rx = lerp(12.0, 31.0, open_p)
        ry = rx * 0.42

        # Counter-clockwise rewinding golden pocket-watch dial right under ally's feet!
        _draw_clock_dial(
            b, CX96, CY_GROUND, rx, ry,
            rot=-u * 3.8, hand_a=-math.pi * 0.5 - u * 11.5, hand_b=-math.pi * 0.5 - u * 3.2,
            c_hi=WHITE, c_mid=GOLD, c_accent=CH_L,
            fill_rgba=(68, 206, 122, 52), alpha_mul=alpha * 0.94,
        )
        # Rewind emerald-gold time-arc sweeping counter-clockwise around the ally's waist!
        env = math.sin(min(1.0, u * 1.45) * math.pi)
        if env > 0.08:
            draw_ring_px(b, CX96, CY_GROUND - 14 - u * 10, rx * 0.78, ry * 0.72, 1.4, [WHITE, CH_W, LEMON], phase=-u * 6.5, gaps=3, alpha_mul=alpha * env)

        # 4 blooming emerald-rose flower blossoms sprouting cleanly along the clock bezel & rising!
        for k in range(4):
            a = -u * 2.4 + k * math.pi * 0.5 + 0.4
            fx = CX96 + math.cos(a) * (rx * 0.86)
            fy = CY_GROUND + math.sin(a) * (ry * 0.82) - 4.0 - u * 18.0
            _draw_leaf_px(b, fx - 4, fy + 2, -145 + k * 20, 4.2 * open_p + 1.0, 1.9, CH_W, CH_L, CH_D, alpha_mul=alpha)
            _draw_blossom_bud(b, fx, fy, 3.8 * open_p + 1.0, -u * 3.0 + k, WHITE, CH_RL if k % 2 else LEMON, alpha_mul=alpha)

        # Miniature floating golden pocket-watch crown above ally's head at peak!
        if u > 0.14:
            hu = remap(u, 0.14, 0.96)
            ha = alpha * math.sin(hu * math.pi)
            _draw_clock_dial(b, CX96, 26 - hu * 5, 9.5, 9.5, rot=-hu * 5.0, hand_a=-hu * 12.0, hand_b=-hu * 4.0,
                             c_hi=WHITE, c_mid=LEMON, c_accent=CH_L, fill_rgba=None, alpha_mul=ha * 0.88)
        for k in range(4):
            draw_pixel_sparkle(b, CX96 + math.cos(k * 1.57 - u * 4.0) * 20, CY_GROUND - 10 - u * 22 + math.sin(k * 1.57) * 6,
                               2 if k % 2 == 0 else 1, WHITE, CH_L if k % 2 else LEMON, alpha_mul=alpha)
        frames.append(Image.fromarray(b, "RGBA"))
    return frames


# ==============================================================================
# PROPOSAL 3: 03_twin_vine_helix (이중 덩굴 나선 개화)
# ==============================================================================
def make_p3_twin_vine_helix() -> list[Image.Image]:
    """Twin 1px-outlined emerald & gold vine ribbons spiraling upward around the ally into a blooming floral crown!"""
    frames = []
    for fi in range(N_FRAMES):
        u = fi / (N_FRAMES - 1)
        b = new_buf()
        alpha = clamp01(min(1.0, (fi + 1) / 2.0) * (1.0 - ease_in_quad(remap(u, 0.68, 1.0))))
        climb = ease_out_cubic(min(1.0, u * 1.75))

        rx = lerp(10.0, 27.0, climb)
        ry = rx * 0.38
        draw_ring_px(b, CX96, CY_GROUND, rx, ry, 1.5, [CH_W, CH_L, CH_M], phase=u * 3.0, alpha_mul=alpha * 0.88)

        # Twin 1px-outlined spiraling vine ribbons embracing the ally (x radius ~18px so center character stays clear!)
        sp = new_buf()
        max_h = 44.0 * climb
        steps = 30
        for strand in (0, 1):
            phase0 = strand * math.pi + u * 3.6
            prev = None
            for k in range(steps + 1):
                s = k / steps
                ang = phase0 + s * 4.4
                r_s = lerp(21.0, 12.0, s)
                vx = CX96 + math.cos(ang) * r_s
                vy = CY_GROUND - s * max_h + math.sin(ang) * 4.2
                if prev is not None:
                    # Only draw bright front-arc thicker so 3D wrap around character feels real!
                    in_front = math.sin(ang) >= -0.15
                    col = (CH_L if in_front else CH_D) if strand == 0 else (LEMON if in_front else GOLD)
                    _line_px(sp, prev[0], prev[1], vx, vy, col, thick=2 if in_front else 1)
                    if k in (8, 17, 25) and in_front:
                        _draw_leaf_px(sp, vx + (3 if math.cos(ang) >= 0 else -3), vy - 1, math.degrees(ang), 4.2, 2.0, CH_W, CH_L, CH_D)
                prev = (vx, vy)
        sp = add_outline(sp, INK, alpha_thresh=40)
        _blit_buf(b, sp, alpha)

        # Blooming floral crown blossoms popping at the top of the helix!
        if u > 0.24:
            bu = ease_out_cubic(remap(u, 0.24, 0.72))
            for k in range(3):
                a = u * 3.0 + k * 2.094
                bx = CX96 + math.cos(a) * (12.0 * bu)
                by = CY_GROUND - max_h + math.sin(a) * 3.8
                _draw_blossom_bud(b, bx, by, 3.6 * bu + 0.8, a, WHITE, CH_RL if k == 0 else (LEMON if k == 1 else CH_L), alpha_mul=alpha)
        for k in range(4):
            draw_pixel_sparkle(b, CX96 + math.cos(k * 1.57 + u * 4.0) * 19, CY_GROUND - 8 - u * 32, 2 if k % 2 == 0 else 1, WHITE, LEMON, alpha_mul=alpha)
        frames.append(Image.fromarray(b, "RGBA"))
    return frames


# ==============================================================================
# PROPOSAL 4: 04_worldtree_canopy_arch (세계수 잎새 아치 & 아침햇살)
# ==============================================================================
def make_p4_worldtree_canopy_arch() -> list[Image.Image]:
    """Symmetrical emerald laurel/Worldtree leaf arches framing left & right of ally + golden crest & morning sunbeams!"""
    frames = []
    for fi in range(N_FRAMES):
        u = fi / (N_FRAMES - 1)
        b = new_buf()
        alpha = clamp01(min(1.0, (fi + 1) / 2.0) * (1.0 - ease_in_quad(remap(u, 0.68, 1.0))))
        grow = ease_out_cubic(min(1.0, u * 1.85))

        rx = lerp(11.0, 29.0, grow)
        ry = rx * 0.38
        _ellipse_fill(b, CX96, CY_GROUND, rx * 0.82, ry * 0.82, with_alpha((156, 244, 184, 48), alpha))
        draw_ring_px(b, CX96, CY_GROUND, rx, ry, 1.5, [WHITE, CH_L, GOLD], phase=u * 2.0, alpha_mul=alpha * 0.90)

        # Gentle warm diagonal morning sunbeam ribbons descending through the canopy!
        beam_env = math.sin(min(1.0, u * 1.4) * math.pi)
        if beam_env > 0.08:
            for ox in (-9, 0, 9):
                draw_tapered_flare(b, CX96 + ox - 8, 18, 72, 48 * grow, 2.8 * beam_env, [WHITE, LEMON, CH_W], alpha_mul=alpha * 0.36 * beam_env)

        # Twin symmetrical 1px-outlined emerald Worldtree laurel boughs arching gracefully around the ally!
        sp = new_buf()
        for side in (-1, 1):
            steps = 20
            prev = None
            for k in range(steps + 1):
                s = (k / steps) * grow
                # Smooth oval arch from feet outward (22px) then curving cleanly over head (y=24)
                ang = math.radians(150 - s * 135) if side < 0 else math.radians(30 + s * 135)
                bx = CX96 + math.cos(ang) * 23.0
                by = CY_GROUND - 22.0 - math.sin(ang) * 23.0 + 6.0
                if prev is not None:
                    _line_px(sp, prev[0], prev[1], bx, by, GOLD if s > 0.72 else CH_M, thick=2 if s < 0.65 else 1)
                    if k in (4, 9, 14, 18) and s > 0.15:
                        out_ang = math.degrees(ang) + (28 * side)
                        _draw_leaf_px(sp, bx + side * 2.5, by - 1, out_ang, 5.2, 2.3, CH_W, CH_L, CH_D)
                prev = (bx, by)
        sp = add_outline(sp, INK, alpha_thresh=40)
        _blit_buf(b, sp, alpha)

        # Glowing golden Worldtree floral crown crest blooming right at the top of the arch!
        if u > 0.18:
            bu = ease_out_cubic(remap(u, 0.18, 0.62))
            _draw_blossom_bud(b, CX96, 23, 5.2 * bu + 1.0, u * 2.0, WHITE, LEMON, alpha_mul=alpha)
            draw_pixel_sparkle(b, CX96, 23, 3, WHITE, LEMON, alpha_mul=alpha * bu)

        # 4 drifting emerald petals
        for k in range(4):
            p = (u * 1.15 + k * 0.25) % 1.0
            px = CX96 + (-18 + k * 12) + math.sin(p * 6.0 + k) * 4.0
            py = 26 + p * 40.0
            _draw_leaf_px(b, px, py, 35 + p * 90, 3.2, 1.5, CH_W, CH_L, CH_D, alpha_mul=alpha * math.sin(p * math.pi))
        frames.append(Image.fromarray(b, "RGBA"))
    return frames


# ==============================================================================
# PROPOSAL 5: 05_crystalline_dew_bud (수정 이슬·에메랄드 꽃봉오리)
# ==============================================================================
def make_p5_crystalline_dew_bud() -> list[Image.Image]:
    """Luminous faceted emerald-aqua crystal petals orbiting outward from ally's feet + dewdrop healing chimes!"""
    frames = []
    for fi in range(N_FRAMES):
        u = fi / (N_FRAMES - 1)
        b = new_buf()
        alpha = clamp01(min(1.0, (fi + 1) / 2.0) * (1.0 - ease_in_quad(remap(u, 0.68, 1.0))))
        open_p = ease_out_cubic(min(1.0, u * 1.9))

        # Concentric shimmering aqua-emerald healing ripples under ally feet
        rx = lerp(10.0, 31.0, open_p)
        ry = rx * 0.40
        _ellipse_fill(b, CX96, CY_GROUND, rx * 0.86, ry * 0.86, with_alpha((124, 232, 252, 44), alpha))
        draw_ring_px(b, CX96, CY_GROUND, rx, ry, 1.5, [WHITE, CH_TW, CH_L], phase=u * 3.0, alpha_mul=alpha * 0.90)
        draw_ring_px(b, CX96, CY_GROUND, rx * 0.60, ry * 0.60, 1.2, [WHITE, LEMON, CH_M], phase=-u * 3.5, gaps=4, alpha_mul=alpha * 0.84)

        # 5 orbiting 1px-outlined faceted emerald/aqua crystal flower-petals rising gracefully!
        for k in range(5):
            a = u * 3.2 + k * (2 * math.pi / 5.0)
            rad = lerp(8.0, 24.0, open_p)
            px = CX96 + math.cos(a) * rad
            py = CY_GROUND - 6.0 - u * 26.0 + math.sin(a) * 8.5
            c_mid = CH_L if k % 2 == 0 else CH_TL
            c_sh  = CH_D if k % 2 == 0 else CH_T
            draw_pixel_shard(b, px, py, math.degrees(a) + 90, 5.2 * (0.6 + 0.4 * open_p), 2.8, WHITE, c_mid, c_sh, outline_col=INK, alpha_mul=alpha)
            draw_pixel_sparkle(b, px, py - 5, 1, WHITE, LEMON, alpha_mul=alpha * 0.85)

        # Rising translucent celestial flower-star ring sweeping past the ally's silhouette!
        ru = ease_out_cubic(min(1.0, u * 1.45))
        ring_y = CY_GROUND - 4.0 - ru * 34.0
        draw_ring_px(b, CX96, ring_y, lerp(14.0, 22.0, ru), lerp(5.0, 7.5, ru), 1.4, [WHITE, CH_W, CH_TL], phase=-u * 5.0, gaps=5, alpha_mul=alpha * math.sin(ru * math.pi))

        # Glistening golden-aqua healing dewdrops ascending cleanly
        for k in range(5):
            p = (u * 1.3 + k * 0.2) % 1.0
            dx = CX96 + math.cos(k * 1.26 + 0.5) * 16.0
            dy = CY_GROUND - 5.0 - p * 38.0
            draw_disc(b, dx, dy, 1.8, with_alpha(CH_TW if k % 2 == 0 else LEMON, alpha * math.sin(p * math.pi)))
            draw_pixel_sparkle(b, dx, dy, 2 if k % 2 == 0 else 1, WHITE, CH_L, alpha_mul=alpha * math.sin(p * math.pi))
        frames.append(Image.fromarray(b, "RGBA"))
    return frames


PROPOSALS = [
    {
        "id": "01_lotus_cradle", "num": "시안 1",
        "ko": "연꽃·세계수 꽃받침 개화", "en": "Worldtree Lotus Cradle",
        "tag": "발밑 6엽 에메랄드·황금 꽃받침 + 황금 꽃가루 나선",
        "desc": "캐릭터 얼굴을 가리지 않고 발밑 둘레에서 풍성한 6엽 세계수 연꽃받침이 우아하게 활짝 피어나며 황금 꽃가루가 감아오릅니다.",
        "accent": (146, 244, 182), "fn": make_p1_lotus_cradle,
    },
    {
        "id": "02_chrono_rewinding_bloom", "num": "시안 2",
        "ko": "회중시계 역회전 개화", "en": "Chrono Rewinding Bloom",
        "tag": "시간술사 시그니처 · 시곗바늘 역회전 + 꽃송이 4개 개화",
        "desc": "시간술사 본연의 컨셉! 발밑 황금 회중시계 바늘이 반시계로 빠르게 되감기며 상처를 치유하고 4송이 장미·황금 꽃이 피어오릅니다.",
        "accent": (255, 224, 124), "fn": make_p2_chrono_rewinding_bloom,
    },
    {
        "id": "03_twin_vine_helix", "num": "시안 3",
        "ko": "이중 덩굴 나선 개화", "en": "Twin Emerald-Gold Helix Vines",
        "tag": "1px 아웃라인 신록·황금 쌍덩굴 + 머리 위 화관 개화",
        "desc": "신록·황금 두 줄기 덩굴이 아군 주위를 입체적으로 감아오르며 잎새를 틔우고, 정점에서 3송이 꽃 화관으로 피어납니다.",
        "accent": (122, 236, 152), "fn": make_p3_twin_vine_helix,
    },
    {
        "id": "04_worldtree_canopy_arch", "num": "시안 4",
        "ko": "세계수 잎새 아치 & 아침햇살", "en": "Worldtree Canopy Arch",
        "tag": "좌우 월계수 잎새 아치 + 상단 황금 꽃문장 + 햇살",
        "desc": "아군 좌우를 감싸는 우아한 월계수 잎새 아치가 뻗어 올라 머리 위 황금 꽃문장을 완성하고 따뜻한 아침햇살과 꽃잎을 뿌립니다.",
        "accent": (208, 250, 168), "fn": make_p4_worldtree_canopy_arch,
    },
    {
        "id": "05_crystalline_dew_bud", "num": "시안 5",
        "ko": "수정 이슬·에메랄드 꽃봉오리", "en": "Crystalline Dew-Petal Bloom",
        "tag": "5엽 보석 꽃잎 공전 + 청록 이슬링 상승",
        "desc": "투명한 청록·에메랄드 보석 꽃잎 5장이 아군 주위를 공전하며 상승하고, 상쾌한 이슬 파동과 별빛 방울이 퍼져나갑니다.",
        "accent": (132, 236, 255), "fn": make_p5_crystalline_dew_bud,
    },
]


def load_chrono_idle_64() -> list[Image.Image]:
    """Load real 04_chronomancer equipped FR idle/cast frame (64x64, foot pivot at (32, 47))."""
    sheet_p = CHAR_ROOT / "Skills" / "04_key2_life_sprout" / "04_key2_life_sprout_4Dir_Sheet.png"
    if sheet_p.exists():
        sh = Image.open(sheet_p).convert("RGBA")
        # Use recovery/idle-like F4 & F5 + gentle bob for clean character reference!
        return [sh.crop((4 * 64, 0, 5 * 64, 64)), sh.crop((5 * 64, 0, 6 * 64, 64))]
    # Fallback to unarmed idle
    raw = Image.open(CHAR_ROOT / "Idle-4F" / "04_chronomancer_idle_front_right_f00.png").convert("RGBA")
    c = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
    c.alpha_composite(raw, (20, 26))
    return [c, c]


def main():
    if OUT_ROOT.exists():
        shutil.rmtree(OUT_ROOT)
    OUT_ROOT.mkdir(parents=True, exist_ok=True)

    char_frames = load_chrono_idle_64()
    char_im = char_frames[0]  # 64x64 with feet at (32, 47) -> inside 96x96 ally_feet (48, 70), offset = (16, 23)!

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

    # Build Master Preview PNG (all 5 proposals composited with real Chronomancer character across 8 keyframes!)
    f_title = load_font(22, bold=True)
    f_sub   = load_font(13, bold=False)
    f_name  = load_font(15, bold=True)
    f_tag   = load_font(11, bold=False)

    picks = [0, 3, 6, 9, 12, 15, 18, 21]
    cw, ch = 1130, 198
    W, H = cw + 28, 82 + len(built) * (ch + 10) + 16
    img = Image.new("RGBA", (W, H), (18, 22, 32, 255))
    dr = ImageDraw.Draw(img)
    dr.text((16, 14), "ASTELLA · 04 시간술사(실반 오라클) `생명의 새싹 개화` 신규 시안 5종 (순수 도트 96×96 · 24F @ 24fps)", fill=(156, 244, 184, 255), font=f_title)
    dr.text((16, 44), "실제 04 시간술사 캐릭터 발밑(ally_feet)에 합성한 1:1 정수 도트 비교판 — 24프레임 중 8키프레임 샘플", fill=(182, 206, 226, 255), font=f_sub)

    for idx, item in enumerate(built):
        x0, y0 = 14, 78 + idx * (ch + 10)
        ac = item["accent"]
        dr.rounded_rectangle([x0, y0, x0 + cw, y0 + ch], radius=10, fill=(28, 34, 48, 255), outline=(86, 108, 122, 255))
        dr.rounded_rectangle([x0 + 12, y0 + 10, x0 + 74, y0 + 30], radius=5, fill=(ac[0], ac[1], ac[2], 255))
        dr.text((x0 + 21, y0 + 12), item["num"], fill=(18, 20, 28, 255), font=f_tag)
        dr.text((x0 + 84, y0 + 9), f"{item['ko']}  ({item['en']})  ·  {item['tag']}", fill=(246, 248, 240, 255), font=f_name)
        dr.text((x0 + 12, y0 + 34), item["desc"], fill=(180, 202, 222, 255), font=f_tag)

        for si, fi in enumerate(picks):
            bx = x0 + 12 + si * 138
            by = y0 + 54
            dr.rounded_rectangle([bx, by, bx + 132, by + 134], radius=6, fill=(40, 50, 66, 255), outline=(74, 98, 118, 255))
            # Composite real Chronomancer character at exact ally_feet offset (16, 23)!
            comp = Image.new("RGBA", (S96, S96), (0, 0, 0, 0))
            comp.alpha_composite(char_im, (16, 23))
            comp.alpha_composite(item["_frames"][fi], (0, 0))
            img.alpha_composite(comp.resize((128, 128), Image.Resampling.NEAREST), (bx + 2, by + 2))
            dr.text((bx + 6, by + 118), f"F{fi}", fill=(208, 226, 238, 255), font=f_tag)

    prev_p = OUT_ROOT / "Preview-Chrono-SproutBloom-5Designs.png"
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
    char_uri = to_data_uri(char_im)
    html = f"""<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="utf-8" />
<title>ASTELLA · 04 시간술사 `생명의 새싹 개화` 시안 5종 (24fps 도트 비교)</title>
<style>
  * {{ box-sizing: border-box; }}
  body {{ margin: 0; padding: 18px 20px 36px; background: #121720; color: #eceef5; font-family: "Malgun Gothic", sans-serif; max-width: 1120px; margin-left: auto; margin-right: auto; }}
  h1 {{ margin: 0 0 6px; font-size: 21px; color: #9cf4b8; }}
  .sub {{ color: #a4b8cf; font-size: 12.5px; margin-bottom: 14px; line-height: 1.5; }}
  .bar {{ display: flex; flex-wrap: wrap; gap: 8px; align-items: center; background: #1b2232; border: 1px solid #35445e; border-radius: 10px; padding: 8px 12px; margin-bottom: 14px; }}
  button {{ background: #263148; color: #e8f0fa; border: 1px solid #485b7c; border-radius: 6px; padding: 5px 10px; font-size: 12px; cursor: pointer; font-family: inherit; }}
  button.active {{ background: #76e49e; color: #121820; border-color: #b4ffce; font-weight: 700; }}
  .grid {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 12px; }}
  .card {{ background: #1b2232; border: 1px solid #35445e; border-radius: 12px; padding: 12px; display: flex; flex-direction: column; gap: 8px; }}
  .hd {{ display: flex; align-items: center; gap: 8px; }}
  .badge {{ font-size: 11px; font-weight: 800; color: #121720; padding: 2px 8px; border-radius: 5px; }}
  .title {{ font-size: 14.5px; font-weight: 700; color: #f6f8f0; }}
  .tag {{ font-size: 11px; color: #9cd4b4; }}
  .desc {{ font-size: 11.5px; color: #b6c8de; line-height: 1.4; min-height: 32px; }}
  .stage {{ border-radius: 10px; border: 1px solid #425370; display: flex; align-items: center; justify-content: center; height: 296px; position: relative; }}
  canvas {{ image-rendering: pixelated; }}
  .fbadge {{ position: absolute; bottom: 6px; right: 8px; font-size: 11px; color: #d6f8e2; background: rgba(14,18,28,0.8); padding: 2px 7px; border-radius: 4px; }}
</style>
</head>
<body>
  <h1>ASTELLA · 04 시간술사(실반 오라클) `생명의 새싹 개화` 신규 시안 5종</h1>
  <div class="sub">순수 도트 <b>96×96 · 24F @ 24fps</b> · 아군 발밑(<b>ally_feet</b>) 기준 · 실제 시간술사 캐릭터에 합성해 실시간 24fps로 비교할 수 있습니다. 마음에 드는 시안 번호를 골라주세요!</div>
  <div class="bar">
    <button id="btnPlay" class="active">▶ 24fps 재생</button>
    <button id="btnChar" class="active">캐릭터 표시 ON</button>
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
const CHAR_IM = new Image(); CHAR_IM.src = {json.dumps(char_uri)};
const SHEETS = Object.fromEntries(ITEMS.map(it => {{ const i = new Image(); i.src = it.sheet; return [it.id, i]; }}));
let playing = true, showChar = true, speed = 1.0, bg = "#283244", fi = 0, acc = 0;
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
    // Ground shadow
    c.ctx.fillStyle = "rgba(10,14,22,0.45)";
    c.ctx.beginPath(); c.ctx.ellipse(144, 210, 22, 8, 0, 0, Math.PI * 2); c.ctx.fill();
    if (showChar && CHAR_IM.complete) c.ctx.drawImage(CHAR_IM, 16 * 3, 23 * 3, 64 * 3, 64 * 3);
    const sh = SHEETS[c.it.id];
    if (sh && sh.complete) c.ctx.drawImage(sh, fi * 96, 0, 96, 96, 0, 0, 288, 288);
    c.fbadge.textContent = `F${{fi}} / 23`;
  }}
  requestAnimationFrame(tick);
}}
requestAnimationFrame(tick);
document.getElementById("btnPlay").onclick = function() {{ playing = !playing; this.classList.toggle("active", playing); this.textContent = playing ? "▶ 24fps 재생" : "⏸ 일시정지"; }};
document.getElementById("btnChar").onclick = function() {{ showChar = !showChar; this.classList.toggle("active", showChar); this.textContent = showChar ? "캐릭터 표시 ON" : "캐릭터 표시 OFF"; }};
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
