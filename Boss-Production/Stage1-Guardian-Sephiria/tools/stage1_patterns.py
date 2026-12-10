"""
Stage 1 Boss ("마을 수호 석상" — Village Guardian Statue) 12 Signature Pattern Animations (128x128 native, 4-dir).
Mirrors Character-Production/Playable12-Sephiria-Tiny/tools/sephiria_skill_engine.py:
  - Roomy 128x128 pixel-exact canvas (96x96 boss centered at BX=16, BY=22 -> ground foot pivot = (64, 106)!)
  - 100% faithful to Stage 1 Normal & Hard mechanics in docs/part1/GUARDIAN_HARD.md & BossGuardianNormal/Hard.cs:
    Normal (6 patterns):
      1. 01_punishment_smash   — 침입자 징벌 (6F): Overhead club windup -> crushing vertical smash + golden star burst
      2. 02_club_sweep         — 돌봉 휩쓸기 (6F): Wide 180-deg sweeping stone-club cleave + ivory-gold smear arc
      3. 03_shield_shockwave   — 방패 충격파 (6F): Raise village-crest shield -> slam emitting navy-gold cross shockwave
      4. 04_plaza_slam         — 광장 내려찍기 (8F): Two-handed seismic slam -> central crater + expanding outer ring
      5. 05_gate_charge        — 성문 쇄도 · 카운터 (6F): Shield-forward bull charge + golden weak-point counter glint
      6. 06_groggy_stagger     — 무력화 그로기 (4F): Kneeling stunned stone statue with cracked violet aura & dizzy stars
    Hard / 거대 가고일 (6 patterns):
      1. 01_transform_awaken   — 40% 거대 가고일 변신 (8F): Normal cracks with clockwork energy -> leap -> Gargoyle wing unfold!
      2. 02_gargoyle_clash     — 탱커 힘겨루기 내려누르기 (6F): Massive dual-fist press downward + blue/gold clash shock rings
      3. 03_twisted_sweep      — 뒤틀린 집행 · 좌우 휩쓸기 (6F): Sweeping wing-blade & fist cleave + violet-gold crescent arc
      4. 04_core_slam_donut    — 광장 붕괴 · 중심→도넛 (8F): Clockwork core flares -> double-fist slam + outer donut ring
      5. 05_aerial_dive        — 가고일 공중 도약 돌진 (6F): Spread wings -> soar high -> blazing diagonal dive impact
      6. 06_lockdown_shatter   — 완전 봉쇄 · 파쇄선 (6F): Chest clockwork core overcharges -> golden-violet fracture beam!
"""
from __future__ import annotations

import math
import numpy as np
from PIL import Image

import stage1_sprites as sp

SKILL_CANVAS = 128
BX, BY = 16, 22          # 96x96 boss origin inside 128x128 -> feet at (64, 106)
FOOT_X, FOOT_Y = 64, 106

# VFX Colors matching Astella Sephiria palette
VFX_WHITE  = (255, 255, 255, 255)
VFX_GOLD_W = (255, 252, 214, 255)
VFX_GOLD_L = (255, 232, 128, 255)
VFX_GOLD   = (244, 190, 66, 255)
VFX_GOLD_S = (182, 124, 38, 255)
VFX_NAVY_L = (118, 172, 255, 255)
VFX_NAVY   = (66, 114, 214, 235)
VFX_NAVY_D = (36, 62, 138, 210)
VFX_PURP_W = (242, 222, 255, 255)
VFX_PURP_L = (196, 144, 255, 255)
VFX_PURP   = (140, 82, 224, 235)
VFX_PURP_D = (78, 42, 138, 210)
VFX_RED_L  = (255, 138, 124, 240)
VFX_RED    = (224, 66, 68, 215)
VFX_CYAN_L = (158, 242, 255, 255)
VFX_CYAN   = (78, 188, 246, 230)
DUST_L     = (236, 224, 206, 230)
DUST_M     = (196, 180, 162, 200)
CRACK_C    = (48, 38, 56, 245)


def new_sbuf() -> np.ndarray:
    return np.zeros((SKILL_CANVAS, SKILL_CANVAS, 4), dtype=np.uint8)


def alpha_over_buf(dst: np.ndarray, src: np.ndarray, ox: int = 0, oy: int = 0):
    """Proper alpha-blended compositing into 128x128 RGBA numpy buffer."""
    dh, dw = dst.shape[:2]
    sh, sw = src.shape[:2]
    sx0 = max(0, -ox)
    sy0 = max(0, -oy)
    dx0 = max(0, ox)
    dy0 = max(0, oy)
    cw = min(sw - sx0, dw - dx0)
    ch = min(sh - sy0, dh - dy0)
    if cw <= 0 or ch <= 0:
        return
    s = src[sy0:sy0 + ch, sx0:sx0 + cw].astype(np.float32)
    d = dst[dy0:dy0 + ch, dx0:dx0 + cw].astype(np.float32)
    sa = s[:, :, 3:4] / 255.0
    da = d[:, :, 3:4] / 255.0
    out_a = sa + da * (1.0 - sa)
    safe_a = np.where(out_a > 1e-5, out_a, 1.0)
    out_rgb = (s[:, :, :3] * sa + d[:, :, :3] * da * (1.0 - sa)) / safe_a
    out = np.concatenate([np.clip(np.round(out_rgb), 0, 255), np.clip(np.round(out_a * 255.0), 0, 255)], axis=2)
    dst[dy0:dy0 + ch, dx0:dx0 + cw] = out.astype(np.uint8)


def put_a(buf: np.ndarray, x: int, y: int, col: tuple[int, int, int, int]):
    if 0 <= x < buf.shape[1] and 0 <= y < buf.shape[0]:
        if col[3] >= 250 or buf[y, x, 3] == 0:
            buf[y, x] = col
        else:
            sa = col[3] / 255.0
            da = buf[y, x, 3] / 255.0
            oa = sa + da * (1.0 - sa)
            if oa > 1e-5:
                for c in range(3):
                    buf[y, x, c] = int(round((col[c] * sa + buf[y, x, c] * da * (1.0 - sa)) / oa))
                buf[y, x, 3] = int(round(oa * 255.0))


def draw_ring_ell(buf: np.ndarray, cx: int, cy: int, rx: int, ry: int, thick: int, col, fill=None):
    for y in range(max(0, cy - ry - 2), min(SKILL_CANVAS, cy + ry + 3)):
        for x in range(max(0, cx - rx - 2), min(SKILL_CANVAS, cx + rx + 3)):
            d = math.sqrt(((x - cx) / max(rx, 1)) ** 2 + ((y - cy) / max(ry, 1)) ** 2)
            inner = max(0.0, 1.0 - thick / max(min(rx, ry), 1))
            if inner <= d <= 1.0:
                put_a(buf, x, y, col)
            elif fill is not None and d < inner:
                put_a(buf, x, y, fill)


def draw_arc_smear(buf: np.ndarray, cx: int, cy: int, rx: int, ry: int, a0_deg: float, a1_deg: float, width: int, c_core, c_mid, c_edge):
    steps = max(36, int(abs(a1_deg - a0_deg) * 1.4))
    for i in range(steps + 1):
        t = i / steps
        ang = math.radians(a0_deg + (a1_deg - a0_deg) * t)
        taper = math.sin(math.pi * min(1.0, max(0.0, t))) ** 0.55
        w_cur = max(1, int(round(width * taper)))
        for dr in range(-w_cur, w_cur + 1):
            r_frac = abs(dr) / max(w_cur, 1)
            col = c_core if r_frac < 0.3 else (c_mid if r_frac < 0.68 else c_edge)
            px = int(round(cx + (rx + dr) * math.cos(ang)))
            py = int(round(cy + (ry + dr * 0.65) * math.sin(ang)))
            put_a(buf, px, py, col)


def draw_star_burst(buf: np.ndarray, cx: int, cy: int, r: int, core=VFX_WHITE, mid=VFX_GOLD_L, edge=VFX_GOLD):
    for d in range(-r, r + 1):
        c = core if abs(d) <= max(1, r // 4) else (mid if abs(d) <= r * 2 // 3 else edge)
        put_a(buf, cx + d, cy, c)
        put_a(buf, cx, cy + d, c)
    dr = max(2, r * 2 // 3)
    for d in range(-dr, dr + 1):
        c = core if abs(d) <= 1 else edge
        put_a(buf, cx + d, cy + d, c)
        put_a(buf, cx + d, cy - d, c)
    sp.fill_ellipse(buf, cx, cy, max(1.5, r * 0.22), max(1.5, r * 0.22), core)


def draw_ground_cracks(buf: np.ndarray, cx: int, cy: int, radius: int, rays: int = 6):
    for i in range(rays):
        ang = (2 * math.pi * i / rays) + 0.35
        x0, y0 = cx, cy
        for seg in range(1, 4):
            r = radius * (seg / 3.0)
            jitter = 0.22 if seg % 2 == 1 else -0.18
            x1 = int(round(cx + math.cos(ang + jitter) * r))
            y1 = int(round(cy + math.sin(ang + jitter) * r * 0.52))
            sp.line_px(buf, x0, y0, x1, y1, CRACK_C, thick=1)
            x0, y0 = x1, y1


def draw_dust_puff(buf: np.ndarray, cx: int, cy: int, r: int = 4):
    sp.fill_ellipse(buf, cx, cy, r, max(2, int(r * 0.75)), DUST_M)
    sp.fill_ellipse(buf, cx - 1, cy - 1, max(1, r - 1), max(1, int(r * 0.55)), DUST_L)


def draw_beam(buf: np.ndarray, x0: int, y0: int, x1: int, y1: int, half_w: int, c_core, c_mid, c_edge):
    dx = x1 - x0
    dy = y1 - y0
    length = max(1.0, math.hypot(dx, dy))
    nx, ny = -dy / length, dx / length
    steps = int(length * 1.4) + 1
    for i in range(steps + 1):
        t = i / steps
        bx = x0 + dx * t
        by = y0 + dy * t
        for d in range(-half_w, half_w + 1):
            frac = abs(d) / max(half_w, 1)
            col = c_core if frac < 0.32 else (c_mid if frac < 0.7 else c_edge)
            put_a(buf, int(round(bx + nx * d)), int(round(by + ny * d)), col)


def transform_boss_sprite(arr: np.ndarray, dx: int = 0, dy: int = 0, squash_x: float = 1.0, squash_y: float = 1.0, lean_px: int = 0, tint_rgb=None, tint_str: float = 0.0) -> np.ndarray:
    """Apply crisp pixel-exact squash/stretch, lean, shift, and optional emissive tint to a 96x96 boss sprite."""
    im = Image.fromarray(arr, "RGBA")
    if abs(squash_x - 1.0) > 0.01 or abs(squash_y - 1.0) > 0.01:
        nw = max(16, int(round(arr.shape[1] * squash_x)))
        nh = max(16, int(round(arr.shape[0] * squash_y)))
        im = im.resize((nw, nh), Image.Resampling.NEAREST)
    sa = np.array(im)
    if lean_px != 0:
        out = np.zeros_like(sa)
        h, w = sa.shape[:2]
        for y in range(h):
            sh = int(round(lean_px * (1.0 - y / max(h - 1, 1))))
            for x in range(w):
                nx = x + sh
                if 0 <= nx < w:
                    out[y, nx] = sa[y, x]
        sa = out
    if tint_rgb is not None and tint_str > 0.0:
        m = sa[:, :, 3] > 0
        # Keep outlines crisp, tint interior
        lum = (sa[:, :, 0].astype(np.float32) + sa[:, :, 1] + sa[:, :, 2]) / 3.0
        interior = m & (lum > 48)
        for c in range(3):
            sa[:, :, c][interior] = np.clip(
                np.round(sa[:, :, c][interior] * (1.0 - tint_str) + tint_rgb[c] * tint_str), 0, 255
            ).astype(np.uint8)
    # Place foot-aligned into 128x128 canvas
    out128 = new_sbuf()
    oh, ow = sa.shape[:2]
    # Original foot is at (48, 84) out of (96, 96) -> scaled foot at (ow*0.5, oh*(84/96))
    fx = int(round(ow * 0.5))
    fy = int(round(oh * (sp.FOOT_Y / sp.CANVAS)))
    ox = FOOT_X - fx + dx
    oy = FOOT_Y - fy + dy
    alpha_over_buf(out128, sa, ox, oy)
    return out128


def draw_shadow_ell(buf: np.ndarray, cx: int, cy: int, rx: int = 24, ry: int = 7, alpha: int = 115):
    sp.fill_ellipse(buf, cx, cy, rx, ry, (24, 18, 32, alpha))


# =============================================================================
# NORMAL FORM 6 SIGNATURE PATTERNS (facing RIGHT base, mirrored for FL/BL!)
# =============================================================================

def render_normal_pattern_fr(pattern_key: str, is_back: bool) -> list[np.ndarray]:
    frames: list[np.ndarray] = []

    if pattern_key == "01_punishment_smash":
        # 침입자 징벌 (6F): Raise club high -> pause glint -> crushing smash down -> crater burst -> settle
        specs = [
            # (dx, dy, sx, sy, lean, club_off, club_ang, shield_off, phase)
            (-4,  0, 0.96, 1.04, -3, (  4, -18), -120.0, (-2, -2), "windup1"),
            (-6, -2, 0.94, 1.07, -5, ( 10, -28), -155.0, (-4, -3), "windup2"),
            ( 4, -1, 1.02, 1.03,  4, ( 26, -16),   45.0, (-6,  0), "swing"),
            ( 8,  2, 1.10, 0.90,  6, ( 30,   8),   82.0, (-6,  2), "impact"),
            ( 6,  1, 1.05, 0.96,  3, ( 26,   6),   72.0, (-4,  1), "after"),
            ( 2,  0, 1.00, 1.00,  0, (  6,   0),  -12.0, ( 0,  0), "recover"),
        ]
        for dx, dy, sx, sy, lean, coff, cang, soff, ph in specs:
            c = new_sbuf()
            draw_shadow_ell(c, FOOT_X + dx, FOOT_Y + 1, 24, 7)
            if ph in ("impact", "after"):
                draw_ground_cracks(c, FOOT_X + 26, FOOT_Y - 2, 22 if ph == "impact" else 26, 6)
                draw_ring_ell(c, FOOT_X + 26, FOOT_Y - 2, 24 if ph == "impact" else 30, 10 if ph == "impact" else 12, 2, VFX_GOLD if ph == "impact" else VFX_GOLD_S)
            boss = sp.draw_normal_facing_right(is_back=is_back, club_offset=coff, club_angle=cang, shield_offset=soff)
            tint = (255, 224, 130) if ph == "windup2" else None
            b128 = transform_boss_sprite(boss, dx, dy, sx, sy, lean, tint, 0.22 if tint else 0.0)
            alpha_over_buf(c, b128)
            if ph == "windup2":
                draw_star_burst(c, FOOT_X + 10, FOOT_Y - 62, 11, VFX_WHITE, VFX_GOLD_L, VFX_GOLD)
            elif ph == "swing":
                draw_arc_smear(c, FOOT_X + 8, FOOT_Y - 30, 32, 34, -105, 25, 5, VFX_WHITE, VFX_GOLD_L, VFX_GOLD)
            elif ph == "impact":
                draw_star_burst(c, FOOT_X + 28, FOOT_Y - 8, 18, VFX_WHITE, VFX_GOLD_L, VFX_GOLD)
                draw_dust_puff(c, FOOT_X + 10, FOOT_Y - 2, 6)
                draw_dust_puff(c, FOOT_X + 44, FOOT_Y - 3, 7)
            elif ph == "after":
                draw_dust_puff(c, FOOT_X + 8, FOOT_Y - 6, 5)
                draw_dust_puff(c, FOOT_X + 48, FOOT_Y - 7, 5)
            frames.append(c)

    elif pattern_key == "02_club_sweep":
        # 돌봉 휩쓸기 (6F): Coil back -> wide sweeping 180-deg horizontal cleave -> dust follow-through
        specs = [
            (-5,  0, 0.96, 1.03, -4, (-6, -6), -75.0, (-3, 0), "coil"),
            (-7,  1, 0.94, 1.04, -6, (-8, -4), -95.0, (-5, 1), "hold"),
            ( 6,  0, 1.08, 0.94,  5, (30, -2),  85.0, (-8, 0), "cleave1"),
            ( 9,  0, 1.06, 0.95,  6, (34, -6), 115.0, (-8, -1), "cleave2"),
            ( 5,  0, 1.02, 0.99,  2, (20, -4),  60.0, (-4, 0), "follow"),
            ( 1,  0, 1.00, 1.00,  0, ( 4,  0), -14.0, ( 0, 0), "rec"),
        ]
        for dx, dy, sx, sy, lean, coff, cang, soff, ph in specs:
            c = new_sbuf()
            draw_shadow_ell(c, FOOT_X + dx, FOOT_Y + 1, 25, 7)
            boss = sp.draw_normal_facing_right(is_back=is_back, club_offset=coff, club_angle=cang, shield_offset=soff)
            b128 = transform_boss_sprite(boss, dx, dy, sx, sy, lean)
            alpha_over_buf(c, b128)
            if ph == "hold":
                draw_star_burst(c, FOOT_X - 24, FOOT_Y - 26, 9, VFX_WHITE, VFX_GOLD_L, VFX_GOLD)
            elif ph == "cleave1":
                draw_arc_smear(c, FOOT_X + 6, FOOT_Y - 22, 46, 20, -150, 35, 6, VFX_WHITE, VFX_GOLD_L, VFX_GOLD)
                draw_dust_puff(c, FOOT_X - 22, FOOT_Y - 2, 5)
            elif ph == "cleave2":
                draw_arc_smear(c, FOOT_X + 10, FOOT_Y - 22, 48, 22, -60, 85, 5, VFX_GOLD_W, VFX_GOLD, VFX_GOLD_S)
                draw_star_burst(c, FOOT_X + 44, FOOT_Y - 18, 12, VFX_WHITE, VFX_GOLD_L, VFX_GOLD)
                draw_dust_puff(c, FOOT_X + 42, FOOT_Y - 2, 6)
            elif ph == "follow":
                draw_arc_smear(c, FOOT_X + 12, FOOT_Y - 22, 44, 18, 10, 80, 2, VFX_GOLD_L, VFX_GOLD_S, VFX_NAVY)
            frames.append(c)

    elif pattern_key == "03_shield_shockwave":
        # 방패 충격파 (6F): Raise shield high -> slam onto plaza -> glowing navy-gold cross shockwave!
        specs = [
            ( 0, -2, 0.96, 1.05, -2, (-2,  2), -30.0, ( 2, -12), "lift1"),
            ( 0, -4, 0.95, 1.07, -3, (-4,  4), -36.0, ( 4, -18), "lift2"),
            ( 3,  2, 1.08, 0.91,  3, (-4,  4), -20.0, ( 8,   8), "slam"),
            ( 3,  2, 1.06, 0.93,  2, (-2,  2), -22.0, ( 8,   8), "wave1"),
            ( 2,  1, 1.02, 0.98,  1, ( 0,  0), -24.0, ( 4,   4), "wave2"),
            ( 0,  0, 1.00, 1.00,  0, ( 0,  0), -24.0, ( 0,   0), "rec"),
        ]
        for dx, dy, sx, sy, lean, coff, cang, soff, ph in specs:
            c = new_sbuf()
            draw_shadow_ell(c, FOOT_X + dx, FOOT_Y + 1, 25, 7)
            # Cross shockwave on ground (20m intersecting cross rectangles from GUARDIAN_HARD.md!)
            if ph in ("slam", "wave1", "wave2"):
                r_len = 28 if ph == "slam" else (48 if ph == "wave1" else 56)
                hw = 5 if ph == "slam" else (4 if ph == "wave1" else 2)
                draw_beam(c, FOOT_X - r_len, FOOT_Y - 2, FOOT_X + r_len, FOOT_Y - 2, hw, VFX_WHITE if ph == "slam" else VFX_GOLD_L, VFX_NAVY_L, VFX_NAVY)
                draw_beam(c, FOOT_X, FOOT_Y - 2 - int(r_len * 0.45), FOOT_X, FOOT_Y - 2 + int(r_len * 0.45), hw, VFX_WHITE if ph == "slam" else VFX_GOLD_L, VFX_NAVY_L, VFX_NAVY)
                draw_ring_ell(c, FOOT_X + 8, FOOT_Y - 2, r_len // 2, max(6, r_len // 5), 2, VFX_GOLD_L if ph != "wave2" else VFX_GOLD_S)
            boss = sp.draw_normal_facing_right(is_back=is_back, club_offset=coff, club_angle=cang, shield_offset=soff)
            b128 = transform_boss_sprite(boss, dx, dy, sx, sy, lean, (118, 172, 255) if ph == "lift2" else None, 0.24 if ph == "lift2" else 0.0)
            alpha_over_buf(c, b128)
            if ph == "lift2":
                draw_star_burst(c, FOOT_X + 18, FOOT_Y - 46, 11, VFX_WHITE, VFX_NAVY_L, VFX_GOLD)
            elif ph == "slam":
                draw_star_burst(c, FOOT_X + 18, FOOT_Y - 4, 16, VFX_WHITE, VFX_GOLD_L, VFX_NAVY_L)
            frames.append(c)

    elif pattern_key == "04_plaza_slam":
        # 광장 내려찍기 (8F): Leap/windup -> central slam crater -> expanding outer gold-stone ring!
        specs = [
            (0,  1, 1.05, 0.94, -1, ( 4, -8), -60.0, (-2, -4), "crouch"),
            (0, -8, 0.93, 1.08, -2, (12, -24), -145.0, (-4, -12), "leap1"),
            (0, -14, 0.92, 1.10, -2, (16, -28), -160.0, (-4, -14), "apex"),
            (2,  3, 1.13, 0.87,  3, (24,  8),   75.0, (-4,  4), "center_hit"),
            (2,  2, 1.08, 0.92,  2, (22,  6),   68.0, (-3,  3), "ring1"),
            (1,  1, 1.04, 0.96,  1, (16,  4),   40.0, (-2,  2), "ring2"),
            (0,  0, 1.01, 0.99,  0, ( 8,  2),   10.0, (-1,  1), "ring3"),
            (0,  0, 1.00, 1.00,  0, ( 0,  0),  -24.0, ( 0,  0), "rec"),
        ]
        for dx, dy, sx, sy, lean, coff, cang, soff, ph in specs:
            c = new_sbuf()
            sh_r = 16 if ph in ("leap1", "apex") else 26
            draw_shadow_ell(c, FOOT_X + dx, FOOT_Y + 1, sh_r, 6 if sh_r < 20 else 8)
            if ph == "center_hit":
                draw_ring_ell(c, FOOT_X, FOOT_Y - 1, 28, 12, 4, VFX_GOLD_L, (244, 190, 66, 80))
                draw_ground_cracks(c, FOOT_X, FOOT_Y - 1, 26, 8)
            elif ph == "ring1":
                draw_ground_cracks(c, FOOT_X, FOOT_Y - 1, 30, 8)
                draw_ring_ell(c, FOOT_X, FOOT_Y - 1, 42, 17, 5, VFX_GOLD, (255, 232, 128, 45))
                draw_ring_ell(c, FOOT_X, FOOT_Y - 1, 24, 10, 2, VFX_GOLD_S)
            elif ph == "ring2":
                draw_ring_ell(c, FOOT_X, FOOT_Y - 1, 56, 22, 6, VFX_GOLD_L)
                draw_ring_ell(c, FOOT_X, FOOT_Y - 1, 44, 17, 2, VFX_RED_L)
            elif ph == "ring3":
                draw_ring_ell(c, FOOT_X, FOOT_Y - 1, 60, 24, 3, VFX_GOLD_S)
            boss = sp.draw_normal_facing_right(is_back=is_back, club_offset=coff, club_angle=cang, shield_offset=soff)
            b128 = transform_boss_sprite(boss, dx, dy, sx, sy, lean)
            alpha_over_buf(c, b128)
            if ph == "center_hit":
                draw_star_burst(c, FOOT_X + 6, FOOT_Y - 6, 18, VFX_WHITE, VFX_GOLD_L, VFX_GOLD)
                draw_dust_puff(c, FOOT_X - 24, FOOT_Y - 2, 7)
                draw_dust_puff(c, FOOT_X + 26, FOOT_Y - 2, 7)
            elif ph in ("ring1", "ring2"):
                draw_dust_puff(c, FOOT_X - 42, FOOT_Y - 4, 6)
                draw_dust_puff(c, FOOT_X + 44, FOOT_Y - 4, 6)
            frames.append(c)

    elif pattern_key == "05_gate_charge":
        # 성문 쇄도 · 카운터 (6F): Shield braces forward -> GOLDEN COUNTER WEAKNESS FLASH -> bull charge!
        specs = [
            (-8,  1, 1.04, 0.95,  2, (-6,  2), -45.0, ( 6,  0), "brace"),
            (-10, 1, 1.05, 0.94,  4, (-8,  2), -55.0, ( 8,  0), "counter_glint"),
            ( 5,  0, 1.11, 0.92,  7, (-10, 0), -65.0, ( 9, -1), "dash1"),
            (11,  0, 1.12, 0.92,  8, (-10, 0), -70.0, (10, -1), "dash2"),
            ( 9,  1, 1.05, 0.95,  4, (-6,  1), -45.0, ( 6,  0), "brake"),
            ( 4,  0, 1.00, 1.00,  0, ( 0,  0), -24.0, ( 2,  0), "rec"),
        ]
        for dx, dy, sx, sy, lean, coff, cang, soff, ph in specs:
            c = new_sbuf()
            draw_shadow_ell(c, FOOT_X + dx, FOOT_Y + 1, 25, 7)
            boss = sp.draw_normal_facing_right(is_back=is_back, club_offset=coff, club_angle=cang, shield_offset=soff)
            # Trailing speed afterimage during charge!
            if ph in ("dash1", "dash2"):
                ghost = transform_boss_sprite(boss, dx - 16, dy, sx, sy, lean, (255, 224, 120), 0.72)
                ghost[:, :, 3] = (ghost[:, :, 3].astype(np.float32) * 0.42).astype(np.uint8)
                alpha_over_buf(c, ghost)
                for ly in (-42, -30, -18, -8):
                    sp.line_px(c, FOOT_X + dx - 44, FOOT_Y + ly, FOOT_X + dx - 16, FOOT_Y + ly, VFX_GOLD_L, thick=2)
            tint = (255, 232, 128) if ph == "counter_glint" else None
            b128 = transform_boss_sprite(boss, dx, dy, sx, sy, lean, tint, 0.34 if tint else 0.0)
            alpha_over_buf(c, b128)
            if ph == "counter_glint":
                # Iconic Golden Counter Opportunity Flash!
                draw_ring_ell(c, FOOT_X + dx + 14, FOOT_Y - 26, 20, 20, 2, VFX_GOLD_L)
                draw_star_burst(c, FOOT_X + dx + 14, FOOT_Y - 26, 17, VFX_WHITE, VFX_GOLD_L, VFX_GOLD)
            elif ph in ("dash1", "dash2", "brake"):
                draw_dust_puff(c, FOOT_X + dx - 18, FOOT_Y - 2, 6)
                draw_dust_puff(c, FOOT_X + dx - 28, FOOT_Y - 4, 5)
            frames.append(c)

    elif pattern_key == "06_groggy_stagger":
        # 무력화 그로기 (4F loop): Kneeling stunned stone statue + purple stagger crack & orbiting gold stars
        for fi in range(4):
            c = new_sbuf()
            draw_shadow_ell(c, FOOT_X, FOOT_Y + 2, 26, 8)
            draw_ring_ell(c, FOOT_X, FOOT_Y, 26 + (fi % 2) * 2, 9, 2, VFX_PURP if fi % 2 == 0 else VFX_PURP_D)
            bob = 1 if fi in (1, 3) else 0
            boss = sp.draw_normal_facing_right(is_back=is_back, body_dy=3 + bob, head_dy=5 + bob, club_offset=(-4, 8), club_angle=-10.0, shield_offset=(2, 6))
            b128 = transform_boss_sprite(boss, 0, 4 + bob, 1.05, 0.90, 2 if fi < 2 else -2, (164, 128, 224), 0.16)
            alpha_over_buf(c, b128)
            # Orbiting dizzy golden stars above helmet!
            for sidx in range(3):
                ang = (fi * math.pi / 2.0) + sidx * (2.0 * math.pi / 3.0)
                sx_p = int(round(FOOT_X + math.cos(ang) * 14))
                sy_p = int(round(FOOT_Y - 54 + math.sin(ang) * 4))
                draw_star_burst(c, sx_p, sy_p, 4, VFX_WHITE, VFX_GOLD_L, VFX_GOLD)
            frames.append(c)

    return frames


# =============================================================================
# HARD FORM (거대 가고일) 6 SIGNATURE PATTERNS (facing RIGHT base, mirrored for FL/BL!)
# =============================================================================

def render_hard_pattern_fr(pattern_key: str, is_back: bool) -> list[np.ndarray]:
    frames: list[np.ndarray] = []

    if pattern_key == "01_transform_awaken":
        # 40% 거대 가고일 변신 (8F): Normal statue charges purple-gold -> leaps -> unfolds Gargoyle wings & slams down!
        for fi in range(8):
            c = new_sbuf()
            if fi == 0:
                draw_shadow_ell(c, FOOT_X, FOOT_Y + 1, 24, 7)
                b = sp.draw_normal_facing_right(is_back=is_back)
                alpha_over_buf(c, transform_boss_sprite(b, 0, 1, 1.04, 0.96, 0, (196, 144, 255), 0.18))
                draw_ring_ell(c, FOOT_X, FOOT_Y, 26, 10, 2, VFX_PURP)
            elif fi == 1:
                draw_shadow_ell(c, FOOT_X, FOOT_Y + 1, 26, 8)
                b = sp.draw_normal_facing_right(is_back=is_back, body_dy=2)
                alpha_over_buf(c, transform_boss_sprite(b, 0, 2, 1.08, 0.92, 0, (236, 196, 255), 0.42))
                draw_ring_ell(c, FOOT_X, FOOT_Y, 34, 13, 3, VFX_PURP_L, (140, 82, 224, 65))
                draw_star_burst(c, FOOT_X + 2, FOOT_Y - 26, 14, VFX_WHITE, VFX_PURP_L, VFX_GOLD)
            elif fi == 2:
                # Skyward leap silhouette inside radiant violet-gold pillar!
                draw_shadow_ell(c, FOOT_X, FOOT_Y + 1, 16, 5)
                draw_beam(c, FOOT_X, 6, FOOT_X, FOOT_Y, 13, VFX_WHITE, VFX_PURP_L, VFX_PURP)
                b = sp.draw_hard_facing_right(is_back=is_back, wing_flap=-18.0, core_phase=1)
                alpha_over_buf(c, transform_boss_sprite(b, 0, -18, 0.90, 1.12, 0, (255, 240, 255), 0.65))
            elif fi == 3:
                # Peak awakening burst — Gargoyle wings snap wide open!
                draw_shadow_ell(c, FOOT_X, FOOT_Y + 1, 22, 6)
                draw_beam(c, FOOT_X, 4, FOOT_X, FOOT_Y, 18, VFX_WHITE, VFX_GOLD_L, VFX_PURP_L)
                b = sp.draw_hard_facing_right(is_back=is_back, wing_flap=16.0, core_phase=2)
                alpha_over_buf(c, transform_boss_sprite(b, 0, -12, 1.06, 1.04, 0, (255, 240, 200), 0.35))
                draw_star_burst(c, FOOT_X, FOOT_Y - 40, 24, VFX_WHITE, VFX_GOLD_L, VFX_PURP_L)
            elif fi == 4:
                # Seismic landing as Giant Gargoyle!
                draw_shadow_ell(c, FOOT_X, FOOT_Y + 2, 34, 10)
                draw_ground_cracks(c, FOOT_X, FOOT_Y, 38, 8)
                draw_ring_ell(c, FOOT_X, FOOT_Y, 44, 16, 4, VFX_GOLD_L, (196, 144, 255, 70))
                b = sp.draw_hard_facing_right(is_back=is_back, wing_flap=-12.0, core_phase=3)
                alpha_over_buf(c, transform_boss_sprite(b, 0, 3, 1.14, 0.87, 0))
                draw_dust_puff(c, FOOT_X - 30, FOOT_Y - 2, 8)
                draw_dust_puff(c, FOOT_X + 32, FOOT_Y - 2, 8)
            elif fi == 5:
                draw_shadow_ell(c, FOOT_X, FOOT_Y + 2, 32, 9)
                draw_ground_cracks(c, FOOT_X, FOOT_Y, 42, 8)
                draw_ring_ell(c, FOOT_X, FOOT_Y, 54, 20, 3, VFX_PURP_L)
                b = sp.draw_hard_facing_right(is_back=is_back, wing_flap=10.0, core_phase=0)
                alpha_over_buf(c, transform_boss_sprite(b, 0, 0, 1.05, 0.97, 0))
                draw_star_burst(c, FOOT_X + 2, FOOT_Y - 34, 14, VFX_WHITE, VFX_PURP_L, VFX_GOLD)
            elif fi == 6:
                draw_shadow_ell(c, FOOT_X, FOOT_Y + 1, 30, 9)
                draw_ring_ell(c, FOOT_X, FOOT_Y, 58, 22, 2, VFX_PURP_D)
                b = sp.draw_hard_facing_right(is_back=is_back, wing_flap=4.0, core_phase=1)
                alpha_over_buf(c, transform_boss_sprite(b, 0, -1, 1.02, 1.01, 0))
            else:
                draw_shadow_ell(c, FOOT_X, FOOT_Y + 1, 30, 9)
                b = sp.draw_hard_facing_right(is_back=is_back, wing_flap=0.0, core_phase=2)
                alpha_over_buf(c, transform_boss_sprite(b, 0, 0, 1.00, 1.00, 0))
            frames.append(c)

    elif pattern_key == "02_gargoyle_clash":
        # 탱커 힘겨루기 내려누르기 (6F): Raise fists -> blue-circle tank clash press -> rhythmic hold pulses -> release shockwave!
        specs = [
            (-2, -3, 0.95, 1.07, -3, 14.0, -3, "raise"),
            ( 4,  2, 1.10, 0.90,  6, -10.0, 3, "press_hit"),
            ( 5,  3, 1.11, 0.89,  7, -12.0, 3, "hold1"),
            ( 4,  2, 1.08, 0.92,  6,  -8.0, 2, "hold2"),
            ( 6,  3, 1.12, 0.88,  8, -14.0, 4, "pulse"),
            ( 1,  0, 1.02, 0.98,  2,   4.0, 0, "release"),
        ]
        for idx, (dx, dy, sx, sy, lean, wf, asw, ph) in enumerate(specs):
            c = new_sbuf()
            draw_shadow_ell(c, FOOT_X + dx, FOOT_Y + 2, 32, 9)
            # Tank-only Blue Clash Circle on ground (from GUARDIAN_HARD.md!)
            draw_ring_ell(c, FOOT_X + 18, FOOT_Y - 1, 26, 11, 3, VFX_CYAN_L if ph in ("press_hit", "pulse") else VFX_CYAN, (78, 188, 246, 55))
            b = sp.draw_hard_facing_right(is_back=is_back, wing_flap=wf, core_phase=idx % 4, arm_swing=asw)
            b128 = transform_boss_sprite(b, dx, dy, sx, sy, lean)
            alpha_over_buf(c, b128)
            if ph in ("press_hit", "pulse"):
                draw_star_burst(c, FOOT_X + 26, FOOT_Y - 12, 16 if ph == "pulse" else 13, VFX_WHITE, VFX_CYAN_L, VFX_GOLD)
                draw_ring_ell(c, FOOT_X + 26, FOOT_Y - 12, 18 if ph == "press_hit" else 26, 10 if ph == "press_hit" else 14, 2, VFX_GOLD_L)
            elif ph in ("hold1", "hold2"):
                draw_star_burst(c, FOOT_X + 26, FOOT_Y - 12, 9 if ph == "hold1" else 12, VFX_WHITE, VFX_CYAN_L, VFX_CYAN)
            elif ph == "release":
                draw_ring_ell(c, FOOT_X + 12, FOOT_Y - 2, 52, 20, 4, VFX_GOLD_L)
            frames.append(c)

    elif pattern_key == "03_twisted_sweep":
        # 뒤틀린 집행 · 좌우 휩쓸기 (6F): Wing-blades & giant fists unleash dual violet-gold crescent cleaves!
        specs = [
            (-5,  0, 0.96, 1.04, -5, 18.0, -3, "coil"),
            ( 8,  0, 1.12, 0.93,  7, -18.0, 4, "sweep1"),
            ( 6,  0, 1.06, 0.96,  4, -10.0, 2, "mid"),
            (-6,  0, 1.10, 0.94, -7,  20.0, -4, "sweep2"),
            (-2,  0, 1.03, 0.98, -2,   8.0, -1, "follow"),
            ( 0,  0, 1.00, 1.00,  0,   0.0,  0, "rec"),
        ]
        for idx, (dx, dy, sx, sy, lean, wf, asw, ph) in enumerate(specs):
            c = new_sbuf()
            draw_shadow_ell(c, FOOT_X + dx, FOOT_Y + 2, 32, 9)
            b = sp.draw_hard_facing_right(is_back=is_back, wing_flap=wf, core_phase=idx % 4, arm_swing=asw)
            alpha_over_buf(c, transform_boss_sprite(b, dx, dy, sx, sy, lean))
            if ph == "sweep1":
                draw_arc_smear(c, FOOT_X + 8, FOOT_Y - 24, 52, 22, -145, 45, 7, VFX_WHITE, VFX_PURP_L, VFX_GOLD)
                draw_star_burst(c, FOOT_X + 48, FOOT_Y - 22, 13, VFX_WHITE, VFX_GOLD_L, VFX_PURP_L)
            elif ph == "sweep2":
                draw_arc_smear(c, FOOT_X - 4, FOOT_Y - 24, 52, 22, 135, 320, 7, VFX_WHITE, VFX_GOLD_L, VFX_PURP)
                draw_star_burst(c, FOOT_X - 46, FOOT_Y - 22, 13, VFX_WHITE, VFX_PURP_L, VFX_GOLD)
            elif ph in ("mid", "follow"):
                draw_dust_puff(c, FOOT_X + (36 if ph == "mid" else -36), FOOT_Y - 2, 6)
            frames.append(c)

    elif pattern_key == "04_core_slam_donut":
        # 광장 붕괴 · 중심→도넛 (8F): Core charges -> double-fist center crush -> massive violet-gold outer donut!
        specs = [
            (0,  1, 1.04, 0.95, 0,  -8.0,  1, "charge1"),
            (0, -4, 0.94, 1.08, -2, 18.0, -4, "charge2"),
            (0, -10, 0.92, 1.10, -2, 22.0, -5, "apex"),
            (2,  4, 1.15, 0.85,  3, -16.0, 5, "center_hit"),
            (1,  2, 1.09, 0.91,  2, -10.0, 3, "donut1"),
            (0,  1, 1.04, 0.96,  1,  -4.0, 1, "donut2"),
            (0,  0, 1.01, 0.99,  0,   2.0, 0, "donut3"),
            (0,  0, 1.00, 1.00,  0,   0.0, 0, "rec"),
        ]
        for idx, (dx, dy, sx, sy, lean, wf, asw, ph) in enumerate(specs):
            c = new_sbuf()
            draw_shadow_ell(c, FOOT_X + dx, FOOT_Y + 2, 22 if ph == "apex" else 32, 7 if ph == "apex" else 9)
            if ph == "center_hit":
                draw_ring_ell(c, FOOT_X, FOOT_Y - 1, 30, 13, 5, VFX_GOLD_L, (196, 144, 255, 95))
                draw_ground_cracks(c, FOOT_X, FOOT_Y - 1, 28, 8)
            elif ph == "donut1":
                draw_ring_ell(c, FOOT_X, FOOT_Y - 1, 46, 18, 7, VFX_PURP_L)
                draw_ring_ell(c, FOOT_X, FOOT_Y - 1, 38, 15, 3, VFX_GOLD_L)
            elif ph == "donut2":
                draw_ring_ell(c, FOOT_X, FOOT_Y - 1, 58, 23, 8, VFX_GOLD)
                draw_ring_ell(c, FOOT_X, FOOT_Y - 1, 48, 19, 4, VFX_PURP_L)
                draw_ring_ell(c, FOOT_X, FOOT_Y - 1, 38, 15, 2, VFX_RED_L)
            elif ph == "donut3":
                draw_ring_ell(c, FOOT_X, FOOT_Y - 1, 61, 24, 3, VFX_PURP_D)
            b = sp.draw_hard_facing_right(is_back=is_back, wing_flap=wf, core_phase=idx % 4, arm_swing=asw)
            tint = (196, 144, 255) if ph in ("charge2", "apex") else None
            alpha_over_buf(c, transform_boss_sprite(b, dx, dy, sx, sy, lean, tint, 0.25 if tint else 0.0))
            if ph in ("charge2", "apex"):
                draw_star_burst(c, FOOT_X + 2, FOOT_Y - 38 + dy, 13, VFX_WHITE, VFX_PURP_L, VFX_GOLD)
            elif ph == "center_hit":
                draw_star_burst(c, FOOT_X, FOOT_Y - 4, 20, VFX_WHITE, VFX_GOLD_L, VFX_PURP_L)
                draw_dust_puff(c, FOOT_X - 32, FOOT_Y - 2, 8)
                draw_dust_puff(c, FOOT_X + 32, FOOT_Y - 2, 8)
            frames.append(c)

    elif pattern_key == "05_aerial_dive":
        # 가고일 공중 도약 돌진 (6F): Crouch -> wing-beat soar high -> diagonal supersonic dive slam!
        specs = [
            (-6,   2, 1.08, 0.90, -2, -12.0,  2, "crouch"),
            (-8, -14, 0.94, 1.08, -3,  20.0, -3, "takeoff"),
            (-4, -28, 0.92, 1.08,  2,  14.0, -4, "soar"),
            ( 8, -10, 1.06, 0.96,  9, -16.0,  2, "dive"),
            (16,   3, 1.15, 0.86,  6, -12.0,  4, "crash"),
            ( 8,   0, 1.03, 0.98,  2,   2.0,  0, "rec"),
        ]
        for idx, (dx, dy, sx, sy, lean, wf, asw, ph) in enumerate(specs):
            c = new_sbuf()
            sh_r = 14 if ph == "soar" else (22 if ph in ("takeoff", "dive") else 32)
            draw_shadow_ell(c, FOOT_X + dx, FOOT_Y + 2, sh_r, max(4, sh_r // 3))
            if ph == "crash":
                draw_ground_cracks(c, FOOT_X + 16, FOOT_Y, 34, 8)
                draw_ring_ell(c, FOOT_X + 16, FOOT_Y, 38, 15, 4, VFX_GOLD_L)
            b = sp.draw_hard_facing_right(is_back=is_back, wing_flap=wf, core_phase=idx % 4, arm_swing=asw)
            if ph == "dive":
                # Diagonal blazing dive trail!
                draw_beam(c, FOOT_X - 18, FOOT_Y - 62, FOOT_X + 18, FOOT_Y - 12, 9, VFX_WHITE, VFX_GOLD_L, VFX_PURP)
            alpha_over_buf(c, transform_boss_sprite(b, dx, dy, sx, sy, lean))
            if ph == "takeoff":
                draw_dust_puff(c, FOOT_X - 24, FOOT_Y - 2, 7)
                draw_dust_puff(c, FOOT_X + 12, FOOT_Y - 2, 7)
            elif ph == "crash":
                draw_star_burst(c, FOOT_X + 20, FOOT_Y - 8, 19, VFX_WHITE, VFX_GOLD_L, VFX_PURP_L)
                draw_dust_puff(c, FOOT_X - 8, FOOT_Y - 2, 8)
                draw_dust_puff(c, FOOT_X + 44, FOOT_Y - 2, 8)
            frames.append(c)

    elif pattern_key == "06_lockdown_shatter":
        # 완전 봉쇄 · 파쇄선 (6F): Chest clockwork core locks onto target -> fires blazing linear fracture beam!
        specs = [
            (-2,  0, 0.98, 1.02, -2,   8.0, -1, "aim1"),
            (-3, -1, 0.96, 1.04, -3,  14.0, -2, "aim_lock"),
            (-5,  1, 1.08, 0.94, -5, -14.0,  2, "fire1"),
            (-4,  1, 1.06, 0.95, -4, -12.0,  2, "fire2"),
            (-2,  0, 1.02, 0.98, -2,  -4.0,  1, "fade"),
            ( 0,  0, 1.00, 1.00,  0,   0.0,  0, "rec"),
        ]
        for idx, (dx, dy, sx, sy, lean, wf, asw, ph) in enumerate(specs):
            c = new_sbuf()
            draw_shadow_ell(c, FOOT_X + dx, FOOT_Y + 2, 32, 9)
            b = sp.draw_hard_facing_right(is_back=is_back, wing_flap=wf, core_phase=idx % 4, arm_swing=asw)
            tint = (210, 165, 255) if ph in ("aim_lock", "fire1") else None
            alpha_over_buf(c, transform_boss_sprite(b, dx, dy, sx, sy, lean, tint, 0.25 if tint else 0.0))
            cx_core = FOOT_X + dx + (6 if not is_back else 14)
            cy_core = FOOT_Y - 34 + dy
            if ph == "aim1":
                sp.line_px(c, cx_core, cy_core, 126, cy_core + 8, VFX_GOLD, thick=1)
                draw_star_burst(c, cx_core, cy_core, 8, VFX_WHITE, VFX_GOLD_L, VFX_PURP_L)
            elif ph == "aim_lock":
                sp.line_px(c, cx_core, cy_core, 126, cy_core + 8, VFX_GOLD_L, thick=2)
                draw_ring_ell(c, cx_core, cy_core, 11, 11, 2, VFX_GOLD_L)
                draw_star_burst(c, cx_core, cy_core, 13, VFX_WHITE, VFX_GOLD_L, VFX_PURP_L)
            elif ph == "fire1":
                draw_beam(c, cx_core, cy_core, 127, cy_core + 10, 9, VFX_WHITE, VFX_GOLD_L, VFX_PURP)
                draw_star_burst(c, cx_core, cy_core, 16, VFX_WHITE, VFX_GOLD_L, VFX_PURP_L)
            elif ph == "fire2":
                draw_beam(c, cx_core, cy_core, 127, cy_core + 10, 6, VFX_WHITE, VFX_PURP_L, VFX_PURP_D)
                draw_star_burst(c, cx_core, cy_core, 11, VFX_WHITE, VFX_PURP_L, VFX_GOLD)
            elif ph == "fade":
                draw_beam(c, cx_core, cy_core, 127, cy_core + 10, 2, VFX_GOLD_L, VFX_PURP_L, VFX_PURP_D)
            frames.append(c)

    return frames


NORMAL_PATTERNS = [
    {"id": "01_punishment_smash", "ko": "침입자 징벌",         "en": "Punishment Smash",  "fps": 10.0, "key_idx": 3, "desc": "돌봉을 머리 위로 치켜든 뒤 전방 탱커를 향해 직선으로 내려찍는 강타 (2연타)"},
    {"id": "02_club_sweep",       "ko": "돌봉 휩쓸기",         "en": "Club Sweep",        "fps": 10.0, "key_idx": 2, "desc": "거대한 돌봉으로 전방 180° 광장을 넓게 휩쓰는 좌/우 광역 베기"},
    {"id": "03_shield_shockwave", "ko": "방패 충격파",         "en": "Shield Shockwave",  "fps": 10.0, "key_idx": 2, "desc": "마을 문장 방패를 들어 올려 지면에 내리찍으며 십자(+) 충격파 방출"},
    {"id": "04_plaza_slam",       "ko": "광장 내려찍기",       "en": "Plaza Slam",        "fps": 10.0, "key_idx": 3, "desc": "도약 후 광장 중앙 강타 → 외곽으로 퍼지는 도넛 지진파 전개"},
    {"id": "05_gate_charge",      "ko": "성문 쇄도 · 카운터",  "en": "Gate Charge",       "fps": 11.0, "key_idx": 1, "desc": "방패를 앞세워 금색 카운터 약점(⚔)을 드러낸 뒤 직선 쇄도 돌진"},
    {"id": "06_groggy_stagger",   "ko": "무력화 그로기",       "en": "Groggy Stagger",    "fps":  6.0, "key_idx": 0, "desc": "보라 무력화/카운터 성공 시 석상이 무릎을 꿇고 경직되는 그로기 상태"},
]

HARD_PATTERNS = [
    {"id": "01_transform_awaken", "ko": "40% 거대 가고일 변신", "en": "Gargoyle Awakening", "fps":  9.0, "key_idx": 3, "desc": "체력 40% 도달 시 태엽 에너지와 함께 도약해 날개를 펼치며 거대 가고일로 각성"},
    {"id": "02_gargoyle_clash",   "ko": "탱커 힘겨루기",        "en": "Titan Clash Press",  "fps":  9.0, "key_idx": 1, "desc": "변신 직후 파란 원(🛡) 위에서 양 주먹으로 탱커를 내려누르는 협동 힘겨루기"},
    {"id": "03_twisted_sweep",    "ko": "뒤틀린 집행 · 휩쓸기", "en": "Twisted Sweep",      "fps": 10.0, "key_idx": 1, "desc": "가고일 날개칼날과 거대 주먹으로 좌·우 연속 교차 광역 휩쓸기"},
    {"id": "04_core_slam_donut",  "ko": "광장 붕괴 · 중심→도넛","en": "Core Slam Donut",    "fps": 10.0, "key_idx": 3, "desc": "가슴 태엽 코어 과부하 후 양 주먹 중앙 강타 + 외곽 도넛 충격파"},
    {"id": "05_aerial_dive",      "ko": "공중 도약 돌진",       "en": "Aerial Dive Charge", "fps": 10.0, "key_idx": 4, "desc": "가고일 석상 날개를 펼쳐 공중 도약한 뒤 외곽에서 고속 급강하 돌진"},
    {"id": "06_lockdown_shatter", "ko": "완전 봉쇄 · 파쇄선",   "en": "Lockdown Shatter",   "fps": 10.0, "key_idx": 2, "desc": "70%·25% 봉쇄 석벽의 균열을 향해 태엽 코어에서 직선 파쇄 광선 발사"},
]


def render_pattern_4dir(form: str, pattern_id: str) -> dict[str, list[Image.Image]]:
    fn = render_normal_pattern_fr if form == "normal" else render_hard_pattern_fr
    fr = fn(pattern_id, is_back=False)
    br = fn(pattern_id, is_back=True)
    fl = [arr[:, ::-1, :].copy() for arr in fr]
    bl = [arr[:, ::-1, :].copy() for arr in br]
    return {
        "front_right": [Image.fromarray(a, "RGBA") for a in fr],
        "front_left":  [Image.fromarray(a, "RGBA") for a in fl],
        "back_left":   [Image.fromarray(a, "RGBA") for a in bl],
        "back_right":  [Image.fromarray(a, "RGBA") for a in br],
    }
