"""
Stage 1 Boss ("마을 수호 석상" — Village Guardian Statue) Sephiria-style Pixel Art Renderer.
100% style parity with Character-Production/Playable12-Sephiria-Tiny (1:1 world pixel density):
  - Player heroes: 24x24 canvas (~18px tall)
  - Stage 1 Boss Normal: 96x96 unified canvas (~48px tall, ~2.6x player height), foot pivot (48, 84)
  - Stage 1 Boss Hard (거대 가고일): 96x96 unified canvas (~54px body + ~84px wingspan, zero clipping!), foot pivot (48, 84)
  - Crisp 1px 4-connected Sephiria plum-charcoal body outline (#231d2c) & weapon outline (#100c18)
  - 4 canonical diagonal directions: front_right (FR), front_left (FL), back_left (BL), back_right (BR)
  - Weapon-separated + Equipped architecture (Normal: Club + Village Crest Shield; Hard: Articulated Gargoyle Wings)
"""
from __future__ import annotations

import math
import numpy as np
from PIL import Image

CANVAS = 96
FOOT_X = 48
FOOT_Y = 84  # Unity pivot = (0.5, 0.125) — exact same vertical ratio as 24x24 player sprites (21/24)!

DIRS = [
    ("front_right", "정면 오른쪽", "FR (SE)"),
    ("front_left",  "정면 왼쪽",   "FL (SW)"),
    ("back_left",   "후면 왼쪽",   "BL (NW)"),
    ("back_right",  "후면 오른쪽", "BR (NE)"),
]

# --- Canonical Sephiria + Stage 1 Statue Palette ---
OUT_BODY = (35, 29, 44, 255)      # #231d2c Sephiria body outline
OUT_WEAP = (16, 12, 24, 255)      # #100c18 crisp pitch-dark weapon/wing/gold accent outline
CREVICE  = (82, 72, 94, 255)      # Internal stone plate line / sculptural recess

# Warm Ivory Marble / Limestone Ramp (from p1-s1-normal.png & p1-s1-hard.png)
ST_HI2   = (252, 248, 242, 255)   # Topmost bright marble specular
ST_HI    = (242, 234, 226, 255)   # Lit ivory stone face
ST_BASE  = (224, 212, 206, 255)   # Mid ivory marble
ST_SH    = (186, 172, 186, 255)   # Cool lavender-gray stone shadow
ST_DEEP  = (142, 128, 150, 255)   # Deep shaded stone facet
ST_DARK  = (106, 94, 118, 255)    # Undercut stone shadow

# Royal Navy Inlay Ramp
NV_HI    = (74, 106, 160, 255)
NV_BASE  = (48, 72, 118, 255)
NV_SH    = (32, 48, 84, 255)
NV_DEEP  = (20, 32, 60, 255)

# Antique / Radiant Gold Trim & Star Ramp
GD_SHINE = (255, 252, 208, 255)   # Crisp star highlight
GD_HI    = (246, 214, 116, 255)
GD_BASE  = (218, 174, 76, 255)
GD_SH    = (168, 120, 44, 255)
GD_DEEP  = (116, 78, 30, 255)

# Hard Form Clockwork Spiral Core Ramp (purple-slate metallic spiral)
CORE_HI  = (194, 184, 218, 255)
CORE_M   = (132, 120, 158, 255)
CORE_D   = (82, 70, 108, 255)
CORE_DK  = (42, 34, 62, 255)
CORE_GLOW= (192, 152, 255, 255)

# Hard Form Gargoyle Eye / Fang / Mouth
EYE_GLOW = (255, 228, 118, 255)
MOUTH_DK = (42, 32, 54, 255)
SHINE    = (255, 255, 255, 255)


# --- Low-level Pixel Drawing Primitives ---

def new_buf(w: int = CANVAS, h: int = CANVAS) -> np.ndarray:
    return np.zeros((h, w, 4), dtype=np.uint8)


def put(buf: np.ndarray, x: int, y: int, col: tuple[int, int, int, int]):
    if 0 <= x < buf.shape[1] and 0 <= y < buf.shape[0]:
        buf[y, x] = col


def rect(buf: np.ndarray, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]):
    x0c, x1c = max(0, x0), min(buf.shape[1], x1)
    y0c, y1c = max(0, y0), min(buf.shape[0], y1)
    if x0c < x1c and y0c < y1c:
        buf[y0c:y1c, x0c:x1c] = col


def fill_ellipse(buf: np.ndarray, cx: float, cy: float, rx: float, ry: float, col: tuple[int, int, int, int]):
    h, w = buf.shape[:2]
    x0 = max(0, int(math.floor(cx - rx - 1)))
    x1 = min(w - 1, int(math.ceil(cx + rx + 1)))
    y0 = max(0, int(math.floor(cy - ry - 1)))
    y1 = min(h - 1, int(math.ceil(cy + ry + 1)))
    for y in range(y0, y1 + 1):
        dy = (y - cy) / max(ry, 0.5)
        for x in range(x0, x1 + 1):
            dx = (x - cx) / max(rx, 0.5)
            if dx * dx + dy * dy <= 1.0:
                buf[y, x] = col


def fill_poly(buf: np.ndarray, pts: list[tuple[float, float]], col: tuple[int, int, int, int]):
    """Crisp scanline polygon fill (pixel-exact, zero AA)."""
    if len(pts) < 3:
        return
    h, w = buf.shape[:2]
    ys = [p[1] for p in pts]
    ymin = max(0, int(math.floor(min(ys))))
    ymax = min(h - 1, int(math.ceil(max(ys))))
    n = len(pts)
    for y in range(ymin, ymax + 1):
        py = y + 0.5
        xs = []
        for i in range(n):
            x1, y1 = pts[i]
            x2, y2 = pts[(i + 1) % n]
            if (y1 <= py < y2) or (y2 <= py < y1):
                t = (py - y1) / (y2 - y1)
                xs.append(x1 + t * (x2 - x1))
        xs.sort()
        for k in range(0, len(xs) - 1, 2):
            xa = max(0, int(math.floor(xs[k])))
            xb = min(w - 1, int(math.ceil(xs[k + 1] - 0.001)))
            if xa <= xb:
                buf[y, xa:xb + 1] = col


def line_px(buf: np.ndarray, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int], thick: int = 1):
    dx = abs(x1 - x0)
    dy = abs(y1 - y0)
    steps = max(dx, dy, 1)
    r = thick // 2
    for i in range(steps + 1):
        x = int(round(x0 + (x1 - x0) * i / steps))
        y = int(round(y0 + (y1 - y0) * i / steps))
        if thick <= 1:
            put(buf, x, y, col)
        else:
            rect(buf, x - r, y - r, x - r + thick, y - r + thick, col)


def draw_4star(buf: np.ndarray, cx: int, cy: int, arm: int = 2, core=GD_SHINE, edge=GD_HI, tip=GD_BASE):
    """Crisp pixel-art 4-pointed Astella star emblem."""
    put(buf, cx, cy, core)
    for d in range(1, arm + 1):
        c = edge if d == 1 else tip
        put(buf, cx - d, cy, c)
        put(buf, cx + d, cy, c)
        put(buf, cx, cy - d, c)
        put(buf, cx, cy + d, c)
    if arm >= 3:
        put(buf, cx - 1, cy - 1, edge)
        put(buf, cx + 1, cy - 1, edge)
        put(buf, cx - 1, cy + 1, tip)
        put(buf, cx + 1, cy + 1, tip)


def apply_outline(buf: np.ndarray, col: tuple[int, int, int, int] = OUT_BODY) -> np.ndarray:
    """Wrap opaque sprite pixels in crisp 1px 4-connected outline."""
    fg = buf[:, :, 3] > 0
    out = buf.copy()
    nbr = np.zeros_like(fg)
    nbr[1:, :] |= fg[:-1, :]
    nbr[:-1, :] |= fg[1:, :]
    nbr[:, 1:] |= fg[:, :-1]
    nbr[:, :-1] |= fg[:, 1:]
    out[nbr & (~fg)] = col
    return out


def composite_buf(dst: np.ndarray, src: np.ndarray, ox: int = 0, oy: int = 0):
    """Alpha-over opaque pixel blit from src into dst at offset (ox, oy)."""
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
    sub = src[sy0:sy0 + ch, sx0:sx0 + cw]
    mask = sub[:, :, 3] > 0
    dst[dy0:dy0 + ch, dx0:dx0 + cw][mask] = sub[mask]


# =============================================================================
# 1. STAGE 1 NORMAL WEAPONS (Separate Weapon-Architecture Assets)
# =============================================================================

def draw_normal_club(angle_deg: float = -24.0) -> np.ndarray:
    """
    Sculpted ivory stone club (돌봉) from p1-s1-normal.png:
    - Tapered hexagonal marble mace head with navy chevron band & golden 4-pointed star
    - Ribbed stone shaft & flared base pommel
    Returns 40x40 outlined RGBA buffer; grip center at (20, 12).
    """
    raw = new_buf(40, 40)
    # Pommel & grip (y=6..18)
    rect(raw, 18, 6, 22, 8, ST_SH)
    rect(raw, 18, 6, 21, 7, ST_HI)
    rect(raw, 19, 8, 21, 18, ST_BASE)
    rect(raw, 19, 8, 20, 18, ST_HI)
    put(raw, 20, 11, ST_SH)
    put(raw, 20, 14, ST_SH)
    # Collar ring
    rect(raw, 18, 17, 22, 19, ST_SH)
    rect(raw, 18, 17, 20, 18, ST_HI)
    # Tapered polygonal stone head (y=19..35)
    head_poly = [(18, 19), (22, 19), (25, 27), (23, 34), (20, 36), (17, 34), (15, 27)]
    fill_poly(raw, head_poly, ST_BASE)
    fill_poly(raw, [(18, 19), (20, 19), (19, 35), (17, 34), (15, 27)], ST_HI)
    put(raw, 16, 26, ST_HI2)
    put(raw, 17, 24, ST_HI2)
    fill_poly(raw, [(21, 19), (22, 19), (25, 27), (23, 34), (20, 36), (21, 28)], ST_SH)
    line_px(raw, 23, 27, 22, 34, ST_DEEP)
    line_px(raw, 18, 34, 22, 34, ST_DEEP)
    # Navy band around upper head
    for x in range(16, 25):
        y_off = 1 if abs(x - 20) <= 1 else 0
        if raw[23 + y_off, x, 3] > 0:
            raw[23 + y_off, x] = NV_BASE if x <= 21 else NV_SH
            if raw[22 + y_off, x, 3] > 0 and abs(x - 20) <= 2:
                raw[22 + y_off, x] = NV_HI if x < 20 else NV_BASE
    # Golden 4-pointed star on mace face
    draw_4star(raw, 20, 29, arm=2, core=GD_SHINE, edge=GD_HI, tip=GD_BASE)

    if abs(angle_deg) > 0.5:
        im = Image.fromarray(raw, "RGBA").rotate(angle_deg, resample=Image.Resampling.NEAREST, center=(20, 12))
        raw = np.array(im)
    return apply_outline(raw, OUT_WEAP)


def draw_normal_shield(is_back: bool = False) -> np.ndarray:
    """
    Iconic Village Crest Heater Shield (마을 문장 방패) from p1-s1-normal.png:
    - Thick beveled gold outer rim
    - Deep royal navy face
    - Ivory village castle-gate emblem + golden 4-pointed star above spire
    Returns 40x40 outlined RGBA buffer centered at (20, 20).
    """
    raw = new_buf(40, 40)
    outer_pts = [(11, 7), (20, 5), (29, 7), (29, 19), (26, 28), (20, 34), (14, 28), (11, 19)]
    mid_pts   = [(13, 9), (20, 7), (27, 9), (27, 19), (24, 27), (20, 31), (16, 27), (13, 19)]

    if not is_back:
        fill_poly(raw, outer_pts, GD_BASE)
        fill_poly(raw, [(11, 7), (20, 5), (20, 7), (13, 9), (13, 21), (11, 19)], GD_HI)
        line_px(raw, 12, 7, 20, 5, GD_SHINE)
        fill_poly(raw, [(27, 9), (29, 7), (29, 19), (26, 28), (20, 34), (20, 31), (24, 27), (27, 19)], GD_SH)
        fill_poly(raw, mid_pts, NV_BASE)
        fill_poly(raw, [(13, 9), (19, 7), (19, 14), (13, 14)], NV_HI)
        fill_poly(raw, [(21, 19), (27, 19), (24, 27), (20, 31)], NV_SH)
        # Golden 4-pointed star above village gate
        draw_4star(raw, 20, 11, arm=2, core=GD_SHINE, edge=GD_HI, tip=GD_BASE)
        # Ivory Village Castle-Gate Silhouette
        fill_poly(raw, [(17, 18), (20, 15), (23, 18)], ST_HI2)
        rect(raw, 17, 18, 23, 26, ST_HI)
        rect(raw, 14, 19, 17, 26, ST_BASE)
        put(raw, 14, 18, ST_HI)
        put(raw, 16, 18, ST_HI)
        rect(raw, 23, 19, 26, 26, ST_BASE)
        put(raw, 23, 18, ST_HI)
        put(raw, 25, 18, ST_HI)
        # Dark arched village gateway cutout
        rect(raw, 18, 22, 22, 27, NV_DEEP)
        rect(raw, 19, 21, 21, 22, NV_DEEP)
        put(raw, 15, 21, NV_SH)
        put(raw, 24, 21, NV_SH)
        put(raw, 12, 8, SHINE)
    else:
        fill_poly(raw, outer_pts, GD_SH)
        fill_poly(raw, mid_pts, ST_SH)
        fill_poly(raw, [(13, 9), (20, 7), (20, 19), (13, 19)], ST_BASE)
        rect(raw, 16, 15, 24, 18, GD_DEEP)
        rect(raw, 17, 16, 23, 17, GD_BASE)
        rect(raw, 16, 22, 24, 24, GD_DEEP)

    return apply_outline(raw, OUT_WEAP)


# =============================================================================
# 2. STAGE 1 NORMAL BOSS — "마을 수호 석상 (노멀)" (96x96 native)
# =============================================================================

def draw_normal_facing_right(
    is_back: bool = False,
    body_dy: int = 0,
    head_dy: int = 0,
    arm_swing: int = 0,
    walk_step: int | None = None,
    equipped: bool = True,
    club_offset: tuple[int, int] = (0, 0),
    club_angle: float = -24.0,
    shield_offset: tuple[int, int] = (0, 0),
) -> np.ndarray:
    """
    Draw Stage 1 Normal Boss ("마을 수호 석상") in canonical 3/4 diagonal facing RIGHT:
      - is_back=False -> front_right (FR / SE)
      - is_back=True  -> back_right (BR / NE)
    Body stands ~48px tall (y=36..84), unified ground baseline FOOT_Y=84.
    """
    buf = new_buf(CANVAS, CANVAS)

    l_leg_dx, l_leg_dy = 0, 0
    r_leg_dx, r_leg_dy = 0, 0
    if walk_step is not None:
        if walk_step == 0:
            body_dy += 0; head_dy += 0; arm_swing = 1
            l_leg_dx, l_leg_dy = -2, 0
            r_leg_dx, r_leg_dy = 2, -2
        elif walk_step == 1:
            body_dy += -1; head_dy += -1; arm_swing = 0
            l_leg_dx, l_leg_dy = 0, -1
            r_leg_dx, r_leg_dy = 0, 0
        elif walk_step == 2:
            body_dy += 0; head_dy += 0; arm_swing = -1
            l_leg_dx, l_leg_dy = 2, -2
            r_leg_dx, r_leg_dy = -2, 0
        elif walk_step == 3:
            body_dy += 1; head_dy += 1; arm_swing = 0
            l_leg_dx, l_leg_dy = 0, 0
            r_leg_dx, r_leg_dy = 0, 0

    cx = FOOT_X  # 48
    by = 12 + body_dy  # Vertical anchor so feet sit at y=84!
    hy = 12 + head_dy

    club_sp = draw_normal_club(club_angle + arm_swing * 5) if equipped else None
    shield_sp = draw_normal_shield(is_back=is_back) if equipped else None

    final_canvas = new_buf(CANVAS, CANVAS)
    if equipped and is_back:
        # Far-front shield peeks cleanly past right shoulder/flank
        composite_buf(final_canvas, shield_sp, cx + 6 + shield_offset[0], 33 + by + shield_offset[1])

    # --- SEPARATED SCULPTED LEGS & MASSIVE STONE GREAVES (y=51..72 + 12 = 63..84) ---
    def draw_leg(lx: int, ly_off: int, is_far: bool):
        base_c = ST_SH if is_far else ST_BASE
        hi_c   = ST_BASE if is_far else ST_HI
        sh_c   = ST_DEEP if is_far else ST_SH
        # Tapered sculpted thigh (clear stance gap between legs!)
        fill_poly(buf, [(lx - 4, 51 + by + ly_off), (lx + 4, 51 + by + ly_off), (lx + 4, 59 + by + ly_off), (lx - 4, 59 + by + ly_off)], base_c)
        rect(buf, lx - 4, 51 + by + ly_off, lx - 1, 59 + by + ly_off, hi_c)
        rect(buf, lx + 2, 51 + by + ly_off, lx + 4, 59 + by + ly_off, sh_c)
        # Faceted knee block
        rect(buf, lx - 4, 58 + by + ly_off, lx + 4, 62 + by + ly_off, hi_c)
        rect(buf, lx - 3, 59 + by + ly_off, lx + 1, 61 + by + ly_off, ST_HI2 if not is_far else ST_HI)
        line_px(buf, lx - 4, 58 + by + ly_off, lx + 3, 58 + by + ly_off, CREVICE)
        # Flared stone greave & heavy statue boot
        fy = min(FOOT_Y, 72 + 12 + ly_off)
        fill_poly(buf, [(lx - 4, 62 + by + ly_off), (lx + 4, 62 + by + ly_off), (lx + 6, fy), (lx - 5, fy)], base_c)
        fill_poly(buf, [(lx - 4, 62 + by + ly_off), (lx, 62 + by + ly_off), (lx, fy), (lx - 5, fy)], hi_c)
        line_px(buf, lx + 3, 63 + by + ly_off, lx + 5, fy - 1, sh_c)
        # Foot bevel & ankle seam
        rect(buf, lx - 5, fy - 3, lx + 6, fy, sh_c)
        rect(buf, lx - 4, fy - 3, lx + 3, fy - 1, hi_c)
        line_px(buf, lx - 4, fy - 4, lx + 4, fy - 4, CREVICE)

    # Clear heroic A-stance spacing (6px separation at knees/ankles!)
    draw_leg(cx + 7 + r_leg_dx, r_leg_dy, is_far=True)
    draw_leg(cx - 7 + l_leg_dx, l_leg_dy, is_far=False)

    # --- FAR ARM (viewer's right side) ---
    fax = cx + 13
    fay = 38 + by - arm_swing
    fill_ellipse(buf, cx + 11, 38 + by, 3.0, 3.0, GD_SH)
    fill_ellipse(buf, cx + 10.5, 37.5 + by, 1.8, 1.8, GD_HI)
    rect(buf, fax - 2, fay + 2, fax + 5, fay + 12, ST_SH)
    rect(buf, fax - 2, fay + 2, fax + 1, fay + 12, ST_BASE)
    line_px(buf, fax - 2, fay + 6, fax + 4, fay + 6, CREVICE)
    rect(buf, fax - 1, fay + 12, fax + 4, fay + 16, ST_DEEP)

    # --- TORSO, SEGMENTED TASSETS & CENTRAL NAVY TABARD ---
    tasset_pts = [(cx - 12, 47 + by), (cx + 12, 47 + by), (cx + 15, 57 + by), (cx - 15, 57 + by)]
    fill_poly(buf, tasset_pts, ST_BASE)
    fill_poly(buf, [(cx - 12, 47 + by), (cx - 1, 47 + by), (cx - 2, 57 + by), (cx - 15, 57 + by)], ST_HI)
    fill_poly(buf, [(cx + 4, 47 + by), (cx + 12, 47 + by), (cx + 15, 57 + by), (cx + 5, 57 + by)], ST_SH)
    line_px(buf, cx - 14, 52 + by, cx + 14, 52 + by, CREVICE)
    line_px(buf, cx - 7, 47 + by, cx - 8, 57 + by, CREVICE)
    line_px(buf, cx + 7, 47 + by, cx + 8, 57 + by, CREVICE)

    chest_pts = [(cx - 12, 34 + by), (cx + 12, 34 + by), (cx + 9, 48 + by), (cx - 9, 48 + by)]
    fill_poly(buf, chest_pts, ST_BASE)
    fill_poly(buf, [(cx - 12, 34 + by), (cx + 1, 34 + by), (cx, 48 + by), (cx - 9, 48 + by)], ST_HI)
    fill_poly(buf, [(cx + 4, 34 + by), (cx + 12, 34 + by), (cx + 9, 48 + by), (cx + 3, 48 + by)], ST_SH)
    line_px(buf, cx - 9, 43 + by, cx + 9, 43 + by, CREVICE)
    line_px(buf, cx - 10, 47 + by, cx + 10, 47 + by, CREVICE)

    if not is_back:
        # Royal Navy V-Collar + Gold Trim + 4-Pointed Star
        fill_poly(buf, [(cx - 9, 34 + by), (cx + 10, 34 + by), (cx + 2, 42 + by)], GD_BASE)
        fill_poly(buf, [(cx - 8, 34 + by), (cx + 9, 34 + by), (cx + 2, 41 + by)], NV_BASE)
        fill_poly(buf, [(cx - 7, 34 + by), (cx + 2, 34 + by), (cx + 1, 39 + by)], NV_HI)
        draw_4star(buf, cx + 2, 38 + by, arm=2, core=GD_SHINE, edge=GD_HI, tip=GD_BASE)

        # Central front navy tabard banner with gold rim & 4-pointed star
        tab_cx = cx + 1
        fill_poly(buf, [(tab_cx - 4, 48 + by), (tab_cx + 4, 48 + by), (tab_cx + 4, 58 + by), (tab_cx, 62 + by), (tab_cx - 4, 58 + by)], GD_BASE)
        fill_poly(buf, [(tab_cx - 3, 48 + by), (tab_cx + 3, 48 + by), (tab_cx + 3, 57 + by), (tab_cx, 60 + by), (tab_cx - 3, 57 + by)], NV_BASE)
        put(buf, tab_cx - 2, 49 + by, NV_HI)
        put(buf, tab_cx - 2, 50 + by, NV_HI)
        draw_4star(buf, tab_cx, 54 + by, arm=2, core=GD_SHINE, edge=GD_HI, tip=GD_BASE)
    else:
        line_px(buf, cx - 1, 35 + by, cx - 1, 48 + by, CREVICE)
        rect(buf, cx - 5, 36 + by, cx + 4, 41 + by, ST_HI)
        line_px(buf, cx - 6, 41 + by, cx + 5, 41 + by, CREVICE)
        fill_poly(buf, [(cx - 4, 48 + by), (cx + 3, 48 + by), (cx + 4, 57 + by), (cx - 1, 60 + by), (cx - 5, 57 + by)], ST_HI)
        line_px(buf, cx - 4, 48 + by, cx - 5, 57 + by, CREVICE)
        line_px(buf, cx + 3, 48 + by, cx + 4, 57 + by, CREVICE)

    # --- MASSIVE ROUNDED STONE PAULDRONS (Navy Stripe + Gold Trim) ---
    def draw_pauldron(px: int, py: int, is_far: bool):
        rx, ry = (6.2, 5.2) if is_far else (7.4, 5.8)
        fill_ellipse(buf, px, py, rx, ry, ST_SH if is_far else ST_BASE)
        fill_ellipse(buf, px - 1.2, py - 1.2, rx - 1.5, ry - 1.6, ST_BASE if is_far else ST_HI)
        if not is_far:
            fill_ellipse(buf, px - 2.2, py - 2.0, 2.8, 1.8, ST_HI2)
        for dx in range(-int(rx) + 1, int(rx)):
            x = px + dx
            yb = py + 2 + (1 if abs(dx) <= 2 else 0)
            if 0 <= x < CANVAS and 0 <= yb < CANVAS:
                buf[yb - 1, x] = NV_BASE if not is_far else NV_SH
                buf[yb, x] = GD_BASE if not is_far else GD_SH
                if not is_far and dx < 0:
                    buf[yb, x] = GD_HI

    draw_pauldron(cx + 12, 35 + by, is_far=True)

    # --- SCULPTED CREST HELMET & MARBLE STATUE HEAD ---
    hx = cx + (1 if not is_back else -1)
    h_top = 23 + hy
    rect(buf, hx - 3, h_top + 9, hx + 3, h_top + 13, ST_SH)
    rect(buf, hx - 2, h_top + 9, hx + 1, h_top + 12, ST_BASE)

    fill_ellipse(buf, hx, h_top + 5, 5.5, 5.2, ST_BASE)
    fill_ellipse(buf, hx - 1.2, h_top + 4, 3.8, 3.8, ST_HI)
    fill_poly(buf, [(hx - 6, h_top + 6), (hx - 3, h_top + 5), (hx - 4, h_top + 11), (hx - 7, h_top + 11)], ST_HI)
    fill_poly(buf, [(hx + 3, h_top + 5), (hx + 6, h_top + 6), (hx + 6, h_top + 11), (hx + 4, h_top + 11)], ST_SH)
    for dx in range(-4, 5):
        put(buf, hx + dx, h_top + 4, GD_HI if dx <= 0 else GD_BASE)
    fill_poly(buf, [(hx - 2, h_top + 3), (hx - 1, h_top - 1), (hx + 2, h_top - 1), (hx + 3, h_top + 3)], ST_HI2)
    line_px(buf, hx + 2, h_top, hx + 2, h_top + 3, ST_SH)
    line_px(buf, hx - 1, h_top - 1, hx + 1, h_top - 1, GD_HI)

    if not is_back:
        rect(buf, hx - 2, h_top + 5, hx + 4, h_top + 11, ST_HI)
        rect(buf, hx + 2, h_top + 5, hx + 4, h_top + 11, ST_BASE)
        line_px(buf, hx - 1, h_top + 6, hx + 3, h_top + 6, ST_SH)
        put(buf, hx, h_top + 7, CREVICE)
        put(buf, hx + 3, h_top + 7, CREVICE)
        put(buf, hx + 2, h_top + 8, ST_SH)
        line_px(buf, hx, h_top + 9, hx + 2, h_top + 9, ST_SH)
    else:
        line_px(buf, hx, h_top + 1, hx, h_top + 10, CREVICE)
        rect(buf, hx - 4, h_top + 7, hx + 4, h_top + 10, ST_SH)
        rect(buf, hx - 3, h_top + 7, hx, h_top + 9, ST_BASE)

    # --- NEAR ARM (viewer's left side — grips Stone Club firmly!) ---
    fill_ellipse(buf, cx - 11, 39 + by, 3.0, 3.0, GD_BASE)
    put(buf, cx - 12, 38 + by, GD_SHINE)
    draw_pauldron(cx - 12, 36 + by, is_far=False)
    nax = cx - 15
    nay = 40 + by + arm_swing
    rect(buf, nax - 2, nay, nax + 3, nay + 5, ST_BASE)
    rect(buf, nax - 2, nay, nax, nay + 5, ST_HI)
    fill_poly(buf, [(nax - 4, nay + 4), (nax + 3, nay + 4), (nax + 2, nay + 13), (nax - 4, nay + 13)], ST_HI)
    rect(buf, nax + 1, nay + 4, nax + 3, nay + 13, ST_SH)
    line_px(buf, nax - 4, nay + 4, nax + 2, nay + 4, CREVICE)
    # Fist base (drawn beneath club shaft)
    rect(buf, nax - 3, nay + 12, nax + 2, nay + 17, ST_BASE)

    outlined_body = apply_outline(buf, OUT_BODY)
    composite_buf(final_canvas, outlined_body, 0, 0)

    # --- FRONT-LAYER WEAPONS + LOCKED KNUCKLE OVERLAY ---
    if equipped:
        # Stone Club locked right into the near fist (grip center = (20, 12) inside 40x40)
        cx_club = (nax - 1) - 20 + club_offset[0]
        cy_club = (nay + 14) - 12 + club_offset[1]
        composite_buf(final_canvas, club_sp, cx_club, cy_club)

        # Draw crisp stone fingers wrapping OVER the club grip when club isn't detached!
        if club_offset == (0, 0):
            hand_ovr = new_buf(CANVAS, CANVAS)
            rect(hand_ovr, nax - 3, nay + 13, nax + 2, nay + 16, ST_HI)
            put(hand_ovr, nax - 2, nay + 13, ST_HI2)
            put(hand_ovr, nax + 1, nay + 14, ST_SH)
            put(hand_ovr, nax - 1, nay + 15, CREVICE)
            composite_buf(final_canvas, apply_outline(hand_ovr, OUT_BODY), 0, 0)

        if not is_back:
            # Village Crest Shield held boldly on leading right flank without hiding central tabard!
            composite_buf(final_canvas, shield_sp, cx + 1 + shield_offset[0], 32 + by + shield_offset[1])

    return final_canvas


# =============================================================================
# 3. STAGE 1 HARD BOSS — "마을 수호 석상 · 하드 (거대 가고일)" (96x96 native)
# =============================================================================

def draw_gargoyle_wing(side: str = "right", flap_deg: float = 0.0, dim: bool = False) -> np.ndarray:
    """
    Articulated Stone Gargoyle Wing from p1-s1-hard.png:
    - Golden cylindrical shoulder-back mechanical joint
    - Curved upper stone wing blade with gold rim, deep navy interior panel & golden 4-pointed star
    - Mid-wing golden circular hinge joint
    - Sweeping scythe-shaped lower stone blade tip with navy sliver & gold edge
    Returns 52x56 outlined RGBA buffer; mount pivot near (9, 26) for side='right'.
    """
    raw = new_buf(52, 56)
    st_hi   = ST_BASE if dim else ST_HI2
    st_base = ST_SH if dim else ST_BASE
    st_sh   = ST_DEEP if dim else ST_SH
    nv_c    = NV_SH if dim else NV_BASE
    gd_hi   = GD_BASE if dim else GD_HI
    gd_b    = GD_SH if dim else GD_BASE

    # Mechanical gold arm strut connecting back mount (8, 27) to wing root (16, 18)
    line_px(raw, 8, 27, 16, 18, gd_b, thick=3)
    line_px(raw, 8, 26, 15, 17, gd_hi, thick=1)
    fill_ellipse(raw, 8, 27, 3.2, 3.2, gd_b)
    put(raw, 7, 26, GD_SHINE if not dim else gd_hi)

    # Upper wing sweeping arc
    upper_stone = [
        (14, 20), (16, 10), (26, 8), (36, 13), (42, 22),
        (36, 26), (27, 23), (19, 23)
    ]
    fill_poly(raw, upper_stone, st_base)
    fill_poly(raw, [(16, 10), (26, 8), (36, 13), (33, 15), (25, 11), (17, 13)], st_hi)
    upper_gold = [(16, 19), (18, 12), (27, 11), (35, 15), (38, 21), (29, 21), (20, 21)]
    fill_poly(raw, upper_gold, gd_b)
    upper_navy = [(18, 18), (19, 13), (27, 13), (33, 16), (35, 20), (26, 20)]
    fill_poly(raw, upper_navy, nv_c)
    draw_4star(raw, 25, 17, arm=2, core=GD_SHINE if not dim else gd_hi, edge=gd_hi, tip=gd_b)

    # Mid-wing golden circular elbow hinge joint
    fill_ellipse(raw, 38, 23, 3.4, 3.4, gd_b)
    fill_ellipse(raw, 37.5, 22.5, 1.8, 1.8, gd_hi)
    put(raw, 37, 22, GD_SHINE if not dim else gd_hi)

    # Sweeping curved lower stone scythe-blade tip
    lower_stone = [(36, 25), (42, 24), (46, 36), (47, 50), (41, 41), (37, 32)]
    fill_poly(raw, lower_stone, st_base)
    fill_poly(raw, [(39, 25), (42, 24), (46, 36), (47, 50), (44, 39), (40, 30)], st_hi)
    fill_poly(raw, [(38, 27), (41, 27), (44, 37), (43, 43), (39, 35)], gd_b)
    fill_poly(raw, [(39, 28), (41, 28), (43, 36), (40, 34)], nv_c)
    line_px(raw, 36, 26, 43, 46, st_sh)

    # Root hinge joint cylinder
    fill_ellipse(raw, 16, 19, 3.0, 3.0, gd_b)
    put(raw, 15, 18, gd_hi)

    if abs(flap_deg) > 0.5:
        im = Image.fromarray(raw, "RGBA").rotate(flap_deg, resample=Image.Resampling.NEAREST, center=(8, 27))
        raw = np.array(im)

    outlined = apply_outline(raw, OUT_WEAP)
    if side == "left":
        outlined = outlined[:, ::-1, :].copy()
    return outlined


def draw_hard_facing_right(
    is_back: bool = False,
    body_dy: int = 0,
    head_dy: int = 0,
    wing_flap: float = 0.0,
    core_phase: int = 0,
    arm_swing: int = 0,
    walk_step: int | None = None,
    with_wings: bool = True,
) -> np.ndarray:
    """
    Draw Stage 1 Hard Boss ("마을 수호 석상 · 하드 / 거대 가고일") in canonical 3/4 diagonal facing RIGHT:
      - Hulking broad beast-gargoyle stance (~54px body height, ~84px wingspan, zero clipping inside 96x96!)
      - Clearly separated beast legs & massive arms held out from torso for commanding boss silhouette!
    """
    buf = new_buf(CANVAS, CANVAS)

    l_leg_dx, l_leg_dy = 0, 0
    r_leg_dx, r_leg_dy = 0, 0
    if walk_step is not None:
        if walk_step == 0:
            body_dy += 0; head_dy += 0; arm_swing = 2; wing_flap += -5.0
            l_leg_dx, l_leg_dy = -2, 0
            r_leg_dx, r_leg_dy = 2, -2
        elif walk_step == 1:
            body_dy += -2; head_dy += -2; arm_swing = 0; wing_flap += 7.0
            l_leg_dx, l_leg_dy = 0, -1
            r_leg_dx, r_leg_dy = 0, 0
        elif walk_step == 2:
            body_dy += 0; head_dy += 0; arm_swing = -2; wing_flap += -4.0
            l_leg_dx, l_leg_dy = 2, -2
            r_leg_dx, r_leg_dy = -2, 0
        elif walk_step == 3:
            body_dy += 1; head_dy += 1; arm_swing = 0; wing_flap += 3.0
            l_leg_dx, l_leg_dy = 0, 0
            r_leg_dx, r_leg_dy = 0, 0

    cx = FOOT_X  # 48
    by = 12 + body_dy
    hy = 12 + head_dy

    wing_r = draw_gargoyle_wing("right", flap_deg=wing_flap, dim=False) if with_wings else None
    wing_l = draw_gargoyle_wing("left",  flap_deg=wing_flap * 0.85, dim=not is_back) if with_wings else None

    final_canvas = new_buf(CANVAS, CANVAS)
    if with_wings and not is_back:
        composite_buf(final_canvas, wing_l, cx - 47, 2 + by)
        composite_buf(final_canvas, wing_r, cx - 3,  3 + by)

    # --- WIDE SEPARATED BEAST LEGS & 3-TOED BLOCKY STONE FEET ---
    def draw_beast_leg(lx: int, ly_off: int, is_far: bool):
        base_c = ST_SH if is_far else ST_BASE
        hi_c   = ST_BASE if is_far else ST_HI
        sh_c   = ST_DEEP if is_far else ST_SH
        # Angled muscular stone thigh
        fill_poly(buf, [(lx - 5, 50 + by + ly_off), (lx + 5, 50 + by + ly_off), (lx + 5, 60 + by + ly_off), (lx - 5, 60 + by + ly_off)], base_c)
        fill_poly(buf, [(lx - 5, 50 + by + ly_off), (lx, 50 + by + ly_off), (lx, 60 + by + ly_off), (lx - 5, 60 + by + ly_off)], hi_c)
        line_px(buf, lx - 5, 58 + by + ly_off, lx + 5, 58 + by + ly_off, CREVICE)
        # Massive flared stone shin & 3-toed beast foot
        fy = min(FOOT_Y, 72 + 12 + ly_off)
        fill_poly(buf, [(lx - 5, 60 + by + ly_off), (lx + 5, 60 + by + ly_off), (lx + 7, fy), (lx - 6, fy)], base_c)
        fill_poly(buf, [(lx - 5, 60 + by + ly_off), (lx + 1, 60 + by + ly_off), (lx + 1, fy), (lx - 6, fy)], hi_c)
        rect(buf, lx - 6, fy - 4, lx + 7, fy, sh_c)
        rect(buf, lx - 5, fy - 4, lx + 5, fy - 1, hi_c)
        line_px(buf, lx - 2, fy - 4, lx - 2, fy - 1, CREVICE)
        line_px(buf, lx + 2, fy - 4, lx + 2, fy - 1, CREVICE)

    # Clear power-stance arch gap between legs!
    draw_beast_leg(cx + 10 + r_leg_dx, r_leg_dy, is_far=True)
    draw_beast_leg(cx - 10 + l_leg_dx, l_leg_dy, is_far=False)

    # --- FAR MASSIVE FOREARM & BLOCKY FIST (held clear of torso!) ---
    fx = cx + 19
    fy_arm = 41 + by - arm_swing
    rect(buf, fx - 4, fy_arm - 2, fx + 4, fy_arm + 5, ST_SH)
    line_px(buf, fx - 4, fy_arm + 4, fx + 4, fy_arm + 4, GD_SH)
    fill_poly(buf, [(fx - 4, fy_arm + 4), (fx + 5, fy_arm + 4), (fx + 7, fy_arm + 16), (fx - 5, fy_arm + 16)], ST_BASE)
    fill_poly(buf, [(fx - 4, fy_arm + 4), (fx, fy_arm + 4), (fx, fy_arm + 16), (fx - 5, fy_arm + 16)], ST_HI)
    line_px(buf, fx - 5, fy_arm + 15, fx + 6, fy_arm + 15, GD_BASE, thick=2)
    rect(buf, fx - 1, fy_arm + 9, fx + 3, fy_arm + 14, ST_SH)
    rect(buf, fx, fy_arm + 11, fx + 2, fy_arm + 14, ST_DEEP)
    fill_poly(buf, [(fx - 5, fy_arm + 16), (fx + 7, fy_arm + 16), (fx + 6, fy_arm + 23), (fx - 4, fy_arm + 23)], ST_BASE)
    rect(buf, fx - 4, fy_arm + 16, fx + 1, fy_arm + 22, ST_HI)
    line_px(buf, fx - 1, fy_arm + 19, fx - 1, fy_arm + 23, CREVICE)
    line_px(buf, fx + 3, fy_arm + 19, fx + 3, fy_arm + 23, CREVICE)

    # --- BROAD HULKING TORSO, CLOCKWORK SPIRAL CORE & NAVY TABARD ---
    fill_poly(buf, [(cx - 13, 45 + by), (cx + 13, 45 + by), (cx + 15, 53 + by), (cx - 15, 53 + by)], ST_BASE)
    fill_poly(buf, [(cx - 13, 45 + by), (cx, 45 + by), (cx - 1, 53 + by), (cx - 15, 53 + by)], ST_HI)
    line_px(buf, cx - 14, 49 + by, cx + 14, 49 + by, CREVICE)

    # Tapered heroic beast chest (narrow waist -> wide hulking shoulders!)
    fill_poly(buf, [(cx - 16, 29 + by), (cx + 16, 29 + by), (cx + 11, 46 + by), (cx - 11, 46 + by)], ST_BASE)
    fill_poly(buf, [(cx - 16, 29 + by), (cx + 1, 29 + by), (cx, 46 + by), (cx - 11, 46 + by)], ST_HI)
    fill_poly(buf, [(cx + 6, 29 + by), (cx + 16, 29 + by), (cx + 11, 46 + by), (cx + 5, 46 + by)], ST_SH)

    if not is_back:
        core_x, core_y = cx + 2, 38 + by
        # Gold chest harness bands
        line_px(buf, cx - 11, 31 + by, core_x - 4, core_y - 2, GD_HI, thick=2)
        line_px(buf, cx + 12, 31 + by, core_x + 4, core_y - 2, GD_BASE, thick=2)
        line_px(buf, cx - 9, 44 + by, core_x - 3, core_y + 3, GD_BASE, thick=2)
        line_px(buf, cx + 10, 44 + by, core_x + 3, core_y + 3, GD_SH, thick=2)

        # ICONIC CHEST CLOCKWORK SPIRAL CORE
        fill_ellipse(buf, core_x, core_y, 5.4, 5.4, GD_BASE)
        fill_ellipse(buf, core_x - 0.8, core_y - 0.8, 4.3, 4.3, GD_HI)
        put(buf, core_x, core_y - 6, GD_SHINE)
        put(buf, core_x, core_y + 6, GD_BASE)
        put(buf, core_x - 6, core_y, GD_HI)
        put(buf, core_x + 6, core_y, GD_BASE)
        fill_ellipse(buf, core_x, core_y, 3.7, 3.7, CORE_M)
        fill_ellipse(buf, core_x, core_y, 2.6, 2.6, CORE_D)
        ang0 = core_phase * (math.pi / 2.0)
        for step in range(9):
            t = step / 8.0
            r = 0.6 + t * 2.6
            a = ang0 + t * 4.4
            sx = int(round(core_x + math.cos(a) * r))
            sy = int(round(core_y + math.sin(a) * r))
            put(buf, sx, sy, CORE_DK if step % 2 == 0 else CORE_HI)
        put(buf, core_x, core_y, CORE_GLOW if (core_phase % 2 == 1) else CORE_HI)

        # Central front navy tabard with gold trim & 4-pointed star
        tx = cx + 2
        fill_poly(buf, [(tx - 4, 46 + by), (tx + 4, 46 + by), (tx + 5, 56 + by), (tx, 60 + by), (tx - 5, 56 + by)], GD_BASE)
        fill_poly(buf, [(tx - 3, 46 + by), (tx + 3, 46 + by), (tx + 4, 55 + by), (tx, 58 + by), (tx - 4, 55 + by)], NV_BASE)
        draw_4star(buf, tx, 52 + by, arm=2, core=GD_SHINE, edge=GD_HI, tip=GD_BASE)
    else:
        line_px(buf, cx - 1, 30 + by, cx - 1, 54 + by, CREVICE)
        fill_poly(buf, [(cx - 9, 31 + by), (cx + 8, 31 + by), (cx + 6, 43 + by), (cx - 7, 43 + by)], ST_HI)
        line_px(buf, cx - 8, 39 + by, cx + 7, 39 + by, CREVICE)
        line_px(buf, cx - 7, 44 + by, cx + 6, 44 + by, CREVICE)
        fill_ellipse(buf, cx - 8, 32 + by, 3.2, 3.2, GD_BASE)
        put(buf, cx - 9, 31 + by, GD_SHINE)
        fill_ellipse(buf, cx + 8, 32 + by, 3.2, 3.2, GD_SH)
        put(buf, cx + 7, 31 + by, GD_HI)

    # --- GIANT DOMED PAULDRONS WITH NAVY PANEL & GOLDEN 4-POINTED STAR ---
    def draw_hard_pauldron(px: int, py: int, is_far: bool):
        rx, ry = (7.8, 6.4) if is_far else (8.8, 7.0)
        fill_ellipse(buf, px, py, rx, ry, ST_SH if is_far else ST_BASE)
        fill_ellipse(buf, px - 1.2, py - 1.5, rx - 1.5, ry - 1.8, ST_BASE if is_far else ST_HI)
        fill_ellipse(buf, px, py - 0.5, rx - 2.2, ry - 2.2, GD_SH if is_far else GD_BASE)
        fill_ellipse(buf, px, py - 0.5, rx - 3.3, ry - 3.2, NV_SH if is_far else NV_BASE)
        draw_4star(buf, px, py - 1, arm=2, core=GD_SHINE if not is_far else GD_HI, edge=GD_HI, tip=GD_BASE)
        line_px(buf, px - int(rx) + 2, py + int(ry) - 2, px + int(rx) - 2, py + int(ry) - 2, ST_HI if not is_far else ST_BASE)

    draw_hard_pauldron(cx + 15, 32 + by, is_far=True)

    # --- FIERCE HORNED STONE GARGOYLE HEAD ---
    hx = cx + (3 if not is_back else -2)
    h_top = 18 + hy
    # Swept-back jagged stone horn crests!
    fill_poly(buf, [(hx - 9, h_top + 2), (hx - 2, h_top + 3), (hx - 4, h_top + 7)], ST_HI2)
    fill_poly(buf, [(hx - 7, h_top + 6), (hx - 1, h_top + 6), (hx - 3, h_top + 10)], ST_HI)
    fill_poly(buf, [(hx - 2, h_top - 2), (hx + 2, h_top + 3), (hx - 2, h_top + 5)], ST_HI2)
    fill_poly(buf, [(hx + 3, h_top + 2), (hx + 9, h_top + 1), (hx + 5, h_top + 6)], ST_BASE)
    fill_ellipse(buf, hx, h_top + 7, 5.6, 5.2, ST_BASE)
    fill_ellipse(buf, hx - 1.0, h_top + 6, 4.0, 3.6, ST_HI)

    if not is_back:
        # Furrowed golden V-brow crown
        line_px(buf, hx - 3, h_top + 5, hx + 1, h_top + 7, GD_HI)
        line_px(buf, hx + 1, h_top + 7, hx + 5, h_top + 5, GD_BASE)
        put(buf, hx + 1, h_top + 4, GD_SHINE)
        # Glowing fierce eyes
        put(buf, hx - 1, h_top + 7, MOUTH_DK)
        put(buf, hx,     h_top + 7, EYE_GLOW)
        put(buf, hx + 3, h_top + 7, EYE_GLOW)
        put(buf, hx + 4, h_top + 7, MOUTH_DK)
        # Dark roaring fanged mouth!
        rect(buf, hx - 1, h_top + 9, hx + 5, h_top + 12, MOUTH_DK)
        put(buf, hx,     h_top + 10, ST_HI2)
        put(buf, hx + 3, h_top + 10, ST_HI2)
        line_px(buf, hx - 1, h_top + 12, hx + 4, h_top + 12, ST_HI)
    else:
        line_px(buf, hx, h_top + 1, hx, h_top + 11, CREVICE)
        fill_poly(buf, [(hx - 5, h_top + 8), (hx + 5, h_top + 8), (hx + 3, h_top + 12), (hx - 3, h_top + 12)], ST_SH)

    # --- NEAR MASSIVE ARM & GIGANTIC VILLAGE-GATE STONE FIST (wide clear silhouette!) ---
    draw_hard_pauldron(cx - 15, 33 + by, is_far=False)
    nx = cx - 20
    ny_arm = 40 + by + arm_swing
    rect(buf, nx - 3, ny_arm - 1, nx + 5, ny_arm + 5, ST_BASE)
    rect(buf, nx - 3, ny_arm - 1, nx + 1, ny_arm + 5, ST_HI)
    line_px(buf, nx - 3, ny_arm + 4, nx + 4, ny_arm + 4, GD_HI)
    # Huge faceted blocky forearm with carved village gate archway
    fill_poly(buf, [(nx - 6, ny_arm + 4), (nx + 5, ny_arm + 4), (nx + 6, ny_arm + 16), (nx - 7, ny_arm + 16)], ST_HI)
    fill_poly(buf, [(nx + 1, ny_arm + 4), (nx + 5, ny_arm + 4), (nx + 6, ny_arm + 16), (nx + 2, ny_arm + 16)], ST_SH)
    line_px(buf, nx - 6, ny_arm + 5, nx + 5, ny_arm + 5, GD_HI)
    line_px(buf, nx - 7, ny_arm + 15, nx + 6, ny_arm + 15, GD_BASE, thick=2)
    line_px(buf, nx - 7, ny_arm + 15, nx + 1, ny_arm + 15, GD_HI)
    # Carved miniature village gatehouse & windows
    rect(buf, nx - 4, ny_arm + 8, nx + 2, ny_arm + 14, ST_BASE)
    line_px(buf, nx - 4, ny_arm + 8, nx + 2, ny_arm + 8, ST_SH)
    rect(buf, nx - 2, ny_arm + 11, nx + 1, ny_arm + 14, ST_DEEP)
    put(buf, nx - 3, ny_arm + 9, CREVICE)
    put(buf, nx + 1, ny_arm + 9, CREVICE)
    # Gigantic crushing stone fist
    fill_poly(buf, [(nx - 7, ny_arm + 16), (nx + 6, ny_arm + 16), (nx + 5, ny_arm + 24), (nx - 6, ny_arm + 24)], ST_HI)
    fill_poly(buf, [(nx + 1, ny_arm + 16), (nx + 6, ny_arm + 16), (nx + 5, ny_arm + 24), (nx + 1, ny_arm + 24)], ST_SH)
    line_px(buf, nx - 3, ny_arm + 19, nx - 3, ny_arm + 24, CREVICE)
    line_px(buf, nx,     ny_arm + 19, nx,     ny_arm + 24, CREVICE)
    line_px(buf, nx + 3, ny_arm + 19, nx + 3, ny_arm + 24, CREVICE)
    line_px(buf, nx - 6, ny_arm + 19, nx + 5, ny_arm + 19, ST_SH)
    put(buf, nx - 5, ny_arm + 17, ST_HI2)
    put(buf, nx - 2, ny_arm + 17, ST_HI2)

    outlined_body = apply_outline(buf, OUT_BODY)
    composite_buf(final_canvas, outlined_body, 0, 0)

    if with_wings and is_back:
        composite_buf(final_canvas, wing_r, cx, 3 + by)
        composite_buf(final_canvas, wing_l, cx - 47, 2 + by)

    return final_canvas


# =============================================================================
# 4. DIRECTIONAL WRAPPERS & IDLE / WALK GENERATORS
# =============================================================================

def render_normal_dir(dk: str, **kwargs) -> Image.Image:
    is_back = dk in ("back_left", "back_right")
    arr = draw_normal_facing_right(is_back=is_back, **kwargs)
    if dk in ("front_left", "back_left"):
        arr = arr[:, ::-1, :].copy()
    return Image.fromarray(arr, "RGBA")


def render_hard_dir(dk: str, **kwargs) -> Image.Image:
    is_back = dk in ("back_left", "back_right")
    arr = draw_hard_facing_right(is_back=is_back, **kwargs)
    if dk in ("front_left", "back_left"):
        arr = arr[:, ::-1, :].copy()
    return Image.fromarray(arr, "RGBA")


def build_normal_idle_4f(dk: str, equipped: bool = True) -> list[Image.Image]:
    """Heavy statue breathing/heave idle (4F @ 5fps)."""
    params = [
        dict(body_dy=0,  head_dy=0,  arm_swing=0, club_angle=-24.0, shield_offset=(0, 0)),
        dict(body_dy=-1, head_dy=-1, arm_swing=0, club_angle=-22.0, shield_offset=(0, -1)),
        dict(body_dy=0,  head_dy=0,  arm_swing=0, club_angle=-24.0, shield_offset=(0, 0)),
        dict(body_dy=1,  head_dy=1,  arm_swing=1, club_angle=-27.0, shield_offset=(0, 1)),
    ]
    return [render_normal_dir(dk, equipped=equipped, **p) for p in params]


def build_normal_walk_4f(dk: str, equipped: bool = True) -> list[Image.Image]:
    """Weighty stone statue march walk cycle (4F @ 6fps)."""
    return [render_normal_dir(dk, equipped=equipped, walk_step=s) for s in range(4)]


def build_hard_idle_4f(dk: str, with_wings: bool = True) -> list[Image.Image]:
    """Hulking Gargoyle idle with subtle wing heave & rotating chest clockwork spiral (4F @ 5fps)."""
    params = [
        dict(body_dy=0,  head_dy=0,  wing_flap=0.0,  core_phase=0, arm_swing=0),
        dict(body_dy=-1, head_dy=-1, wing_flap=5.0,  core_phase=1, arm_swing=-1),
        dict(body_dy=0,  head_dy=0,  wing_flap=2.0,  core_phase=2, arm_swing=0),
        dict(body_dy=1,  head_dy=1,  wing_flap=-4.0, core_phase=3, arm_swing=1),
    ]
    return [render_hard_dir(dk, with_wings=with_wings, **p) for p in params]


def build_hard_walk_4f(dk: str, with_wings: bool = True) -> list[Image.Image]:
    """Heavy beast stomp walk with rhythmic wing balance & spinning clockwork core (4F @ 6fps)."""
    return [render_hard_dir(dk, with_wings=with_wings, walk_step=s, core_phase=s) for s in range(4)]
