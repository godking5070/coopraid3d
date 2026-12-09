"""
Shared Playable12-Sephiria-Tiny 9-Key Skill Animation & Target-Hitbox-Closest VFX Engine.

Provides pixel-exact drawing primitives, Quality-5 body pose transforms, weapon-tip-anchored smears/blasts,
4-direction Unity sprite sheet export, 3x GIF export, uncropped 2x contact sheets, and interactive
9-Key Combat Sandbox HTML generation (supporting both 17-skill Tank/Healer kits and 21-skill DPS/Caster kits!).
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

REPO_ROOT = Path(__file__).resolve().parents[3]
SEPH_ROOT = REPO_ROOT / "Character-Production" / "Playable12-Sephiria-Tiny"
WEAP_NAT = SEPH_ROOT / "Weapons" / "Native-24px"

CANVAS = 64
BX, BY = 20, 26          # 24x24 body origin inside 64x64 -> feet bottom = y=47!
CX, CY = 32, 42          # Chest/hand center reference (matches build_sephiria_weapons.py)
FOOT_X, FOOT_Y = 32, 47  # Ground contact center (Unity pivot = 0.5, 0.265625)

DIRS = [
    ("front_right", "정면 오른쪽", "FR"),
    ("front_left",  "정면 왼쪽",   "FL"),
    ("back_left",   "후면 왼쪽",   "BL"),
    ("back_right",  "후면 오른쪽", "BR"),
]

# Common outlines & base neutrals
OUT    = (16, 12, 24, 255)      # #100c18 crisp pitch-dark weapon outline
BODY_O = (35, 29, 44, 255)      # #231d2c calm body outline
SHINE  = (255, 255, 255, 255)
IVORY  = (248, 244, 236, 255)
SILV   = (210, 222, 240, 255)
SILV_S = (130, 144, 174, 255)
STEEL  = (84, 94, 120, 255)
GOLD_W = (255, 252, 218, 255)
GOLD_L = (255, 236, 138, 255)
GOLD   = (248, 194, 66, 255)
GOLD_S = (186, 130, 38, 255)
GOLD_D = (118, 74, 26, 255)
DUST_L = (232, 218, 194, 225)
DUST_M = (196, 174, 144, 195)
CRACK  = (52, 38, 36, 245)


def load_font(size: int, bold: bool = False):
    for p in (
        [r"C:\Windows\Fonts\malgunbd.ttf", r"C:\Windows\Fonts\segoeui.ttf"]
        if bold
        else [r"C:\Windows\Fonts\malgun.ttf", r"C:\Windows\Fonts\segoeui.ttf"]
    ):
        if Path(p).exists():
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def new_buf(w: int = CANVAS, h: int = CANVAS) -> np.ndarray:
    return np.zeros((h, w, 4), dtype=np.uint8)


def put(buf: np.ndarray, x: int, y: int, col: tuple[int, int, int, int]):
    if 0 <= x < buf.shape[1] and 0 <= y < buf.shape[0]:
        if col[3] == 255 or buf[y, x, 3] == 0:
            buf[y, x] = col
        elif col[3] > 0:
            a = col[3] / 255.0
            da = buf[y, x, 3] / 255.0
            oa = a + da * (1.0 - a)
            if oa > 0:
                for c in range(3):
                    buf[y, x, c] = int(round((col[c] * a + buf[y, x, c] * da * (1.0 - a)) / oa))
                buf[y, x, 3] = int(round(oa * 255))


def rect(buf: np.ndarray, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]):
    x0c, x1c = max(0, x0), min(buf.shape[1], x1)
    y0c, y1c = max(0, y0), min(buf.shape[0], y1)
    if x0c < x1c and y0c < y1c:
        if col[3] == 255:
            buf[y0c:y1c, x0c:x1c] = col
        else:
            for yy in range(y0c, y1c):
                for xx in range(x0c, x1c):
                    put(buf, xx, yy, col)


def line_px(buf: np.ndarray, x0: int, y0: int, x1: int, y1: int, col, thick: int = 1):
    dx, dy = x1 - x0, y1 - y0
    steps = max(abs(dx), abs(dy), 1)
    for i in range(steps + 1):
        px = int(round(x0 + dx * i / steps))
        py = int(round(y0 + dy * i / steps))
        if thick <= 1:
            put(buf, px, py, col)
        else:
            for oy in range(-(thick // 2), (thick + 1) // 2):
                for ox in range(-(thick // 2), (thick + 1) // 2):
                    put(buf, px + ox, py + oy, col)


def outline_im(buf: np.ndarray, col=OUT) -> Image.Image:
    fg = buf[:, :, 3] > 0
    out = buf.copy()
    nbr = np.zeros_like(fg)
    nbr[1:, :] |= fg[:-1, :]
    nbr[:-1, :] |= fg[1:, :]
    nbr[:, 1:] |= fg[:, :-1]
    nbr[:, :-1] |= fg[:, 1:]
    out[nbr & (~fg)] = col
    return Image.fromarray(out, "RGBA")


def blit_centered(canvas: Image.Image, sprite: Image.Image, cx: int, cy: int):
    x = int(round(cx - sprite.width / 2))
    y = int(round(cy - sprite.height / 2))
    sx0, sy0 = max(0, -x), max(0, -y)
    dx0, dy0 = max(0, x), max(0, y)
    w = min(sprite.width - sx0, canvas.width - dx0)
    h = min(sprite.height - sy0, canvas.height - dy0)
    if w > 0 and h > 0:
        crop = sprite.crop((sx0, sy0, sx0 + w, sy0 + h))
        canvas.alpha_composite(crop, (dx0, dy0))


def tint_sprite(im: Image.Image, target_rgb: tuple[int, int, int], strength: float = 0.45, glow_outline=None) -> Image.Image:
    """Create crisp glowing/charged weapon variant preserving dark #100c18 outline."""
    arr = np.asarray(im).copy()
    fg = arr[:, :, 3] > 0
    lum = arr[:, :, 0].astype(int) + arr[:, :, 1].astype(int) + arr[:, :, 2].astype(int)
    mask = fg & (lum > 110)
    tgt = np.array(target_rgb, dtype=np.float32)
    for c in range(3):
        arr[mask, c] = np.clip(arr[mask, c] * (1.0 - strength) + tgt[c] * strength, 0, 255).astype(np.uint8)
    res = Image.fromarray(arr, "RGBA")
    if glow_outline is not None:
        # Add subtle inner-glow halo outside outline if requested
        res = outline_im(np.asarray(res), glow_outline)
    return res


def load_char_base(slug: str) -> dict:
    croot = SEPH_ROOT / slug
    assets = {
        "body_fr": Image.open(croot / "Native-24px" / f"{slug}_front_right.png").convert("RGBA"),
        "body_br": Image.open(croot / "Native-24px" / f"{slug}_back_right.png").convert("RGBA"),
        "body_fr_walk0": Image.open(croot / "Walk-4F" / "Frames-24px" / f"{slug}_walk_front_right_f00.png").convert("RGBA"),
        "body_fr_walk2": Image.open(croot / "Walk-4F" / "Frames-24px" / f"{slug}_walk_front_right_f02.png").convert("RGBA"),
        "body_br_walk0": Image.open(croot / "Walk-4F" / "Frames-24px" / f"{slug}_walk_back_right_f00.png").convert("RGBA"),
        "body_br_walk2": Image.open(croot / "Walk-4F" / "Frames-24px" / f"{slug}_walk_back_right_f02.png").convert("RGBA"),
        "main_idle": Image.open(WEAP_NAT / f"{slug}_mainhand.png").convert("RGBA"),
    }
    off_p = WEAP_NAT / f"{slug}_offhand.png"
    if off_p.exists():
        assets["off_idle"] = Image.open(off_p).convert("RGBA")
    return assets


def make_body_pose(
    base_im: Image.Image,
    lean_x: int = 0,
    squash_y: int = 0,
    cape_flare: int = 0,
    cape_col=(236, 232, 240, 255),
    cape_acc=GOLD_L,
    tint_rgb: tuple[int, int, int] | None = None,
    tint_amt: float = 0.0,
) -> Image.Image:
    src = np.asarray(base_im)
    out = np.zeros((24, 24, 4), dtype=np.uint8)
    out[18:24, :] = src[18:24, :]
    for y in range(0, 18):
        ny = y + squash_y
        if 0 <= ny < 24:
            for x in range(24):
                nx = x + lean_x
                if 0 <= nx < 24 and src[y, x, 3] > 0:
                    out[ny, nx] = src[y, x]
    if cape_flare > 0:
        for i in range(cape_flare):
            cx0 = max(1, 3 - i + lean_x)
            cy0 = min(20, 16 + squash_y + (i % 2))
            if out[cy0, cx0, 3] == 0:
                out[cy0, cx0] = cape_col if i == 0 else cape_acc
                if cy0 + 1 < 22 and out[cy0 + 1, cx0, 3] == 0:
                    out[cy0 + 1, cx0] = cape_acc if i == 0 else BODY_O
                if cx0 - 1 >= 0 and out[cy0, cx0 - 1, 3] == 0:
                    out[cy0, cx0 - 1] = BODY_O
    if tint_rgb is not None and tint_amt > 0:
        fg = out[:, :, 3] > 0
        bright = (out[:, :, 0].astype(int) + out[:, :, 1].astype(int) + out[:, :, 2].astype(int)) > 155
        mask = fg & bright
        tgt = np.array(tint_rgb, dtype=np.float32)
        for c in range(3):
            out[mask, c] = np.clip(out[mask, c] * (1.0 - tint_amt) + tgt[c] * tint_amt, 0, 255).astype(np.uint8)
    return Image.fromarray(out, "RGBA")


def make_ghost_silhouette(im: Image.Image, col=(200, 160, 255), alpha: int = 115) -> Image.Image:
    arr = np.asarray(im).copy()
    fg = arr[:, :, 3] > 0
    arr[fg, 0], arr[fg, 1], arr[fg, 2], arr[fg, 3] = col[0], col[1], col[2], alpha
    return Image.fromarray(arr, "RGBA")


# ==============================================================================
# WEAPON-TIP-ANCHORED VFX & GENERAL PIXEL VFX PRIMITIVES
# ==============================================================================

def get_weapon_world_geom(
    im: Image.Image,
    anchor: tuple[float, float, float, float, float],
    body_dx: int,
    body_dy: int,
    off: tuple[int, int],
    is_back: bool,
) -> dict:
    hx_l, hy_l, tx_l, ty_l, guard_r = anchor
    w_cx = CX + body_dx + off[0]
    w_cy = CY + body_dy + off[1] + (-2 if (is_back and off[0] > 10) else 0)
    x0 = round(w_cx - im.width / 2.0)
    y0 = round(w_cy - im.height / 2.0)
    hx, hy = x0 + hx_l, y0 + hy_l
    tx, ty = x0 + tx_l, y0 + ty_l
    tip_r = math.hypot(tx - hx, ty - hy)
    ang_deg = math.degrees(math.atan2(ty - hy, tx - hx))
    return {"hx": hx, "hy": hy, "tx": tx, "ty": ty, "guard_r": guard_r, "tip_r": tip_r, "ang_deg": ang_deg}


def draw_weapon_smear(
    buf: np.ndarray,
    geom: dict,
    tail_ang_deg: float,
    width_ratio: float = 0.56,
    core=SHINE, mid=GOLD_L, tail=GOLD, outer=(232, 162, 42, 155),
    extra_reach: float = 0.0,
    fade_mode: bool = False,
):
    """Tier-2 Clean Pure-Pixel Weapon Smear (preserves each character's own palette with crisp faceted ribs & inner prism rim!)."""
    hx, hy = geom["hx"], geom["hy"]
    tip_r = geom["tip_r"] + extra_reach
    guard_r = geom["guard_r"]
    lead_ang = geom["ang_deg"]
    span = lead_ang - tail_ang_deg
    steps = max(44, int(abs(span) * 1.1))
    # Derive subtle translucent pane & bright accent directly from character's own mid/tail colors!
    pane_mid = (mid[0], mid[1], mid[2], 185)
    pane_tail = (tail[0], tail[1], tail[2], 165)
    inner_dash = (min(255, (core[0] + mid[0]) // 2), min(255, (core[1] + mid[1]) // 2), min(255, (core[2] + mid[2]) // 2), 205)
    for i in range(steps + 1):
        t = i / steps
        ang = math.radians(tail_ang_deg + span * t)
        r_out = tip_r * (0.86 + 0.14 * math.sin(t * math.pi * 0.5))
        max_w = max(2.8, (tip_r - guard_r) * width_ratio)
        local_w = max_w * (t ** 0.72)
        r_in = max(guard_r + 0.4, r_out - local_w)
        if r_out - r_in < 0.45:
            put(buf, int(round(hx + r_out * math.cos(ang))), int(round(hy + r_out * math.sin(ang))), outer)
            continue
        is_rib = (abs((t * 4.0) - round(t * 4.0)) < 0.055) and (0.20 < t < 0.86)
        for r in np.linspace(r_in, r_out, max(4, int((r_out - r_in) * 2.2))):
            px = int(round(hx + r * math.cos(ang)))
            py = int(round(hy + r * math.sin(ang)))
            rn = (r - r_in) / max(0.01, r_out - r_in)
            if fade_mode:
                col = mid if (rn > 0.78 and t > 0.45) else (pane_tail if t > 0.25 else outer)
            else:
                if (rn > 0.82 and t > 0.34) or (t > 0.85 and rn > 0.24):
                    col = core
                elif rn > 0.65 and t > 0.24:
                    col = mid
                elif is_rib and rn > 0.20:
                    col = mid
                elif rn < 0.18 and t > 0.28 and (i // 5) % 2 == 0:
                    col = inner_dash
                elif t > 0.48:
                    col = pane_mid if rn > 0.36 else pane_tail
                elif t > 0.18:
                    col = pane_tail
                else:
                    col = outer
            put(buf, px, py, col)
    # 2 tiny crisp pixel glints trailing off the outer arc on active peaks!
    if not fade_mode and abs(span) >= 55:
        for st_t in (0.36, 0.66):
            a_g = math.radians(tail_ang_deg + span * st_t)
            r_g = tip_r * 0.96 + 1.4
            gx, gy = int(round(hx + r_g * math.cos(a_g))), int(round(hy + r_g * math.sin(a_g)))
            put(buf, gx, gy, core)
            put(buf, gx + 1, gy, mid); put(buf, gx - 1, gy, mid)
            put(buf, gx, gy - 1, mid); put(buf, gx, gy + 1, tail)


def draw_sparkle(buf: np.ndarray, cx: int, cy: int, r: int = 2, core=SHINE, edge=GOLD_L):
    put(buf, cx, cy, core)
    for k in range(1, r + 1):
        c = core if (k == 1 and r >= 3) else edge
        put(buf, cx + k, cy, c); put(buf, cx - k, cy, c)
        put(buf, cx, cy + k, c); put(buf, cx, cy - k, c)


def draw_ground_ring(buf: np.ndarray, cx: int, cy: int, rx: float, ry: float, col=GOLD, hi=GOLD_L, fill_rgba=None, cross: bool = False):
    """Tier-2 Clean Pure-Pixel Ground Ring (character-palette translucent core + dashed inner counter-ring!)."""
    if fill_rgba is not None:
        base_a = min(98, fill_rgba[3])
        for y in range(int(cy - ry) - 1, int(cy + ry) + 2):
            for x in range(int(cx - rx) - 1, int(cx + rx) + 2):
                nx = (x - cx) / max(rx, 0.5)
                ny = (y - cy) / max(ry, 0.5)
                d = math.hypot(nx, ny)
                if d <= 0.92:
                    al = int(base_a * (0.95 if d < 0.50 else 0.68))
                    put(buf, x, y, (fill_rgba[0], fill_rgba[1], fill_rgba[2], al))
    steps = max(32, int(rx * 6))
    for i in range(steps):
        ang = 2 * math.pi * i / steps
        px = int(round(cx + rx * math.cos(ang)))
        py = int(round(cy + ry * math.sin(ang)))
        put(buf, px, py, hi if math.sin(ang) > 0.15 else col)
    # Clean dashed inner ring at 58% radius (Tier-2 signature using character's own colors!)
    if rx >= 8:
        irx, iry = rx * 0.58, ry * 0.58
        isteps = max(24, int(irx * 5))
        for i in range(isteps):
            ang = 2 * math.pi * i / isteps
            if math.sin(ang * 4.0) < -0.15:
                continue
            put(buf, int(round(cx + irx * math.cos(ang))), int(round(cy + iry * math.sin(ang))), hi if i % 4 < 2 else col)
    if cross:
        line_px(buf, int(cx - rx + 2), cy, int(cx + rx - 2), cy, hi, 1)
        line_px(buf, cx, int(cy - ry + 1), cx, int(cy + ry - 1), hi, 1)


def draw_dome_barrier(buf: np.ndarray, cx: int, cy: int, rx: float, ry: float, rim_hi=SHINE, rim=GOLD_L, accent=GOLD, fill=(248, 196, 68, 48)):
    """Tier-2 Clean Translucent Barrier Dome with subtle faceted ribs & sparkling lattice nodes."""
    for y in range(int(cy - ry) - 1, int(cy + ry) + 2):
        for x in range(int(cx - rx) - 1, int(cx + rx) + 2):
            nx = (x - cx) / max(rx, 0.5)
            ny = (y - cy) / max(ry, 0.5)
            d = nx * nx + ny * ny
            if 0.80 <= d <= 1.06:
                is_top = (y < cy - ry * 0.2) or (abs(x - cx) > rx * 0.75)
                put(buf, x, y, rim_hi if is_top else rim)
            elif d < 0.80:
                is_rib = (abs(nx) < 0.08 or abs(abs(nx) - 0.52) < 0.07) and ((x + y) % 2 == 0)
                if is_rib:
                    put(buf, x, y, (rim[0], rim[1], rim[2], min(140, fill[3] + 75)))
                elif (x + y) % 6 == 0 and (x - y) % 6 == 0:
                    put(buf, x, y, (accent[0], accent[1], accent[2], min(160, fill[3] + 95)))
                else:
                    al = max(18, int(fill[3] * (0.90 if ((nx >= 0) == (ny >= 0)) else 0.70)))
                    put(buf, x, y, (fill[0], fill[1], fill[2], al))


def draw_star_burst(buf: np.ndarray, cx: int, cy: int, r: int = 12, spikes: int = 4, core=SHINE, mid=GOLD_L, edge=GOLD, outer=GOLD_S):
    for dy in range(-r, r + 1):
        for dx in range(-r, r + 1):
            dist = math.hypot(dx, dy)
            ang = math.atan2(dy, dx)
            spiky = r * (0.68 + 0.32 * abs(math.cos(ang * spikes)))
            if dist <= spiky:
                t = dist / max(spiky, 0.1)
                col = core if t < 0.28 else (mid if t < 0.55 else (edge if t < 0.80 else outer))
                put(buf, cx + dx, cy + dy, col)


def draw_sky_pillar(buf: np.ndarray, cx: int, y_bot: int, half_w: int = 10, intensity: float = 1.0, c0=(255, 255, 242), c1=(255, 232, 146), c2=(248, 186, 68), c3=(196, 118, 42)):
    """Rounded 2.5D cylindrical sky pillar with flared elliptical ground-contact skirt (zero flat bottom!)."""
    if half_w <= 0 or intensity <= 0:
        return
    ry_b = max(2.2, half_w * 0.38)
    for y in range(0, min(CANVAS, int(round(y_bot + ry_b + 1)))):
        skirt = max(0.0, 1.0 - max(0, y_bot - y) / 10.0)
        w_loc = half_w * (1.0 + 0.26 * skirt * skirt)
        hw_i = int(math.ceil(w_loc))
        for dx in range(-hw_i, hw_i + 1):
            ad = abs(dx) / max(w_loc, 0.5)
            if ad > 1.0:
                continue
            y_curve = y_bot + ry_b * math.sqrt(max(0.0, 1.0 - ad * ad))
            if y > y_curve:
                continue
            if y_curve - y <= 1.15:
                c = (c0[0], c0[1], c0[2], int(242 * intensity)) if ad < 0.60 else (c1[0], c1[1], c1[2], int(220 * intensity))
            elif ad <= 0.28:
                c = (c0[0], c0[1], c0[2], int(245 * intensity))
            elif ad <= 0.58:
                c = (c1[0], c1[1], c1[2], int(220 * intensity))
            elif ad < 0.90:
                c = (c2[0], c2[1], c2[2], int(175 * intensity))
            else:
                c = (c3[0], c3[1], c3[2], int(120 * intensity))
            put(buf, cx + dx, y, c)


def draw_dust_puff(buf: np.ndarray, cx: int, cy: int, r: int = 2, fade: float = 1.0, col_hi=DUST_L, col_lo=DUST_M):
    c1 = (col_hi[0], col_hi[1], col_hi[2], int(col_hi[3] * fade))
    c2 = (col_lo[0], col_lo[1], col_lo[2], int(col_lo[3] * fade))
    for dy in range(-r, r + 1):
        for dx in range(-r, r + 1):
            if dx * dx + dy * dy <= r * r:
                put(buf, cx + dx, cy + dy, c1 if dy <= 0 else c2)


def draw_slash_x(buf: np.ndarray, cx: int, cy: int, arm: int = 12, core=SHINE, mid=GOLD_L, edge=GOLD):
    for k in range(-arm, arm + 1):
        c = core if abs(k) <= arm // 3 else (mid if abs(k) <= arm * 2 // 3 else edge)
        put(buf, cx + k, cy + k, c); put(buf, cx + k, cy + k - 1, mid if abs(k) < arm - 2 else edge)
        put(buf, cx + k, cy - k, c); put(buf, cx + k, cy - k + 1, mid if abs(k) < arm - 2 else edge)
    rect(buf, cx - 1, cy - 1, cx + 2, cy + 2, core)


def draw_music_note(buf: np.ndarray, cx: int, cy: int, col=GOLD_L, hi=SHINE, double: bool = False):
    """Crisp pixel-art eighth/beamed musical note for 05_bard!"""
    rect(buf, cx - 2, cy, cx + 1, cy + 2, col)
    put(buf, cx - 1, cy, hi)
    line_px(buf, cx, cy, cx, cy - 6, col, 1)
    if double:
        rect(buf, cx + 3, cy - 1, cx + 6, cy + 1, col)
        put(buf, cx + 4, cy - 1, hi)
        line_px(buf, cx + 5, cy - 1, cx + 5, cy - 7, col, 1)
        line_px(buf, cx, cy - 6, cx + 5, cy - 7, hi, 1)
        line_px(buf, cx, cy - 5, cx + 5, cy - 6, col, 1)
    else:
        put(buf, cx + 1, cy - 5, hi); put(buf, cx + 2, cy - 4, col)


def draw_clock_gear(buf: np.ndarray, cx: int, cy: int, r: int = 10, col=GOLD, hi=GOLD_L, hand_deg: float = -45.0):
    """Crisp pixel-art clock dial & gear teeth for 04_chronomancer & 12_causality_mage!"""
    steps = max(28, r * 6)
    for i in range(steps):
        a = 2 * math.pi * i / steps
        px = int(round(cx + r * math.cos(a)))
        py = int(round(cy + r * math.sin(a)))
        put(buf, px, py, hi if i % 2 == 0 else col)
    for i in range(8):
        a = 2 * math.pi * i / 8
        put(buf, int(round(cx + (r + 1.6) * math.cos(a))), int(round(cy + (r + 1.6) * math.sin(a))), hi)
    a1 = math.radians(hand_deg)
    a2 = math.radians(hand_deg + 115)
    line_px(buf, cx, cy, int(round(cx + (r - 2) * math.cos(a1))), int(round(cy + (r - 2) * math.sin(a1))), SHINE, 1)
    line_px(buf, cx, cy, int(round(cx + (r * 0.55) * math.cos(a2))), int(round(cy + (r * 0.55) * math.sin(a2))), hi, 1)
    put(buf, cx, cy, SHINE)


def draw_leaf_petal(buf: np.ndarray, cx: int, cy: int, col=(116, 224, 132, 255), hi=(218, 255, 212, 255), flip: bool = False):
    dx = -1 if flip else 1
    put(buf, cx - dx, cy + 1, col); put(buf, cx, cy, hi); put(buf, cx + dx, cy, col)
    put(buf, cx + dx, cy - 1, hi); put(buf, cx + 2 * dx, cy - 1, col)


def draw_vortex_swirl(buf: np.ndarray, cx: int, cy: int, r: int = 14, phase: float = 0.0, c_core=SHINE, c_mid=(166, 124, 255, 255), c_edge=(76, 42, 148, 220)):
    for arm in range(3):
        base_a = phase + arm * (2 * math.pi / 3)
        for k in range(3, r * 2 + 1):
            t = k / (r * 2.0)
            rad = r * t
            a = base_a + t * 2.8
            px = int(round(cx + rad * math.cos(a)))
            py = int(round(cy + rad * 0.65 * math.sin(a)))
            col = c_core if t < 0.25 else (c_mid if t < 0.65 else c_edge)
            put(buf, px, py, col)
            if t < 0.7:
                put(buf, px, py + 1, c_edge)


def draw_prism_diamond(buf: np.ndarray, cx: int, cy: int, rx: int = 7, ry: int = 12, core=SHINE, mid=(154, 242, 255, 255), edge=(86, 174, 248, 255), fill=(154, 242, 255, 72)):
    for dy in range(-ry, ry + 1):
        span = int(round((1.0 - abs(dy) / max(ry, 1)) * rx))
        for dx in range(-span, span + 1):
            if abs(dx) == span:
                put(buf, cx + dx, cy + dy, core if dy < 0 else edge)
            elif abs(dx) == span - 1:
                put(buf, cx + dx, cy + dy, mid)
            else:
                put(buf, cx + dx, cy + dy, fill)
    line_px(buf, cx, cy - ry + 2, cx, cy + ry - 2, (255, 255, 255, 170), 1)


def draw_beam_ray(buf: np.ndarray, x0: int, y0: int, x1: int, y1: int, half_w: int = 3, core=SHINE, mid=GOLD_L, edge=GOLD):
    dx, dy = x1 - x0, y1 - y0
    length = max(1.0, math.hypot(dx, dy))
    nx, ny = -dy / length, dx / length
    steps = max(12, int(length * 2))
    for i in range(steps + 1):
        t = i / steps
        px, py = x0 + dx * t, y0 + dy * t
        for dv in range(-half_w, half_w + 1):
            c = core if abs(dv) == 0 else (mid if abs(dv) <= max(1, half_w // 2) else edge)
            put(buf, int(round(px + nx * dv)), int(round(py + ny * dv)), c)


# ==============================================================================
# LAYERED FRAME COMPOSITOR (Face-Safe Front Left-Hand Layering!)
# ==============================================================================

def compose_frame(
    assets: dict,
    is_back: bool,
    body_dx: int = 0,
    body_dy: int = 0,
    lean_x: int = 0,
    squash_y: int = 0,
    cape_flare: int = 0,
    cape_col=(236, 232, 240, 255),
    cape_acc=GOLD_L,
    walk_pose: str | None = None,
    tint_rgb: tuple[int, int, int] | None = None,
    tint_amt: float = 0.0,
    main_key: str | None = "main_idle",
    main_off: tuple[int, int] = (11, -2),
    main_front: bool = False,
    off_key: str | None = None,
    off_off: tuple[int, int] = (-10, -2),
    off_front: bool = True,
    bg_vfx: np.ndarray | None = None,
    smear_vfx: np.ndarray | None = None,
    fg_vfx: np.ndarray | None = None,
    ghost_list: list[tuple[int, int, tuple[int, int, int], int]] | None = None,
) -> Image.Image:
    canvas = Image.new("RGBA", (CANVAS, CANVAS), (0, 0, 0, 0))
    if bg_vfx is not None:
        canvas.alpha_composite(Image.fromarray(bg_vfx, "RGBA"))

    if walk_pose == "walk0":
        raw_body = assets["body_br_walk0"] if is_back else assets["body_fr_walk0"]
    elif walk_pose == "walk2":
        raw_body = assets["body_br_walk2"] if is_back else assets["body_fr_walk2"]
    else:
        raw_body = assets["body_br"] if is_back else assets["body_fr"]

    body_im = make_body_pose(
        raw_body, lean_x=lean_x, squash_y=squash_y, cape_flare=cape_flare,
        cape_col=cape_col, cape_acc=cape_acc, tint_rgb=tint_rgb, tint_amt=tint_amt,
    )

    if ghost_list:
        for gx, gy, gcol, galpha in ghost_list:
            gh = make_ghost_silhouette(body_im, col=gcol, alpha=galpha)
            canvas.alpha_composite(gh, (BX + gx, BY + gy))

    m_im = assets.get(main_key) if main_key else None
    o_im = assets.get(off_key) if off_key else None

    # Front-view face protection: if mainhand sits close enough to overlap torso/face on front view, keep behind body!
    eff_main_front = main_front
    if not is_back and main_off[0] < 10 and main_front:
        eff_main_front = False
    eff_off_front = off_front if not is_back else False

    mx = CX + body_dx + main_off[0]
    my = CY + body_dy + main_off[1] + (-2 if (is_back and main_off[0] > 10) else 0)
    ox = CX + body_dx + off_off[0]
    oy = CY + body_dy + off_off[1]

    # Back-layer weapons
    if o_im is not None and not eff_off_front:
        blit_centered(canvas, o_im, ox, oy)
    if m_im is not None and not eff_main_front:
        if smear_vfx is not None:
            canvas.alpha_composite(Image.fromarray(smear_vfx, "RGBA"))
            smear_vfx = None
        blit_centered(canvas, m_im, mx, my)

    # Quality-5 character body
    bx, by = BX + body_dx, BY + body_dy
    sx0, sy0 = max(0, -bx), max(0, -by)
    dx0, dy0 = max(0, bx), max(0, by)
    w, h = min(24 - sx0, CANVAS - dx0), min(24 - sy0, CANVAS - dy0)
    if w > 0 and h > 0:
        canvas.alpha_composite(body_im.crop((sx0, sy0, sx0 + w, sy0 + h)), (dx0, dy0))

    # Front-layer weapons (smear renders right behind weapon!)
    if smear_vfx is not None:
        canvas.alpha_composite(Image.fromarray(smear_vfx, "RGBA"))
    if o_im is not None and eff_off_front:
        blit_centered(canvas, o_im, ox, oy)
    if m_im is not None and eff_main_front:
        blit_centered(canvas, m_im, mx, my)

    if fg_vfx is not None:
        canvas.alpha_composite(Image.fromarray(fg_vfx, "RGBA"))

    return canvas


def build_equipped_idle_64(
    slug: str,
    assets: dict,
    main_off: tuple[int, int],
    off_off: tuple[int, int] | None = None,
    main_behind_on_front: bool = False,
    main_in_front_on_back: bool = False,
    off_in_front_on_front: bool = False,
) -> dict[str, list[Image.Image]]:
    idle_bob = [0, -1, 0, 1]
    res = {}
    croot = SEPH_ROOT / slug
    for is_back, dk_r, dk_l in [(False, "front_right", "front_left"), (True, "back_right", "back_left")]:
        fr_list = []
        for fi in range(4):
            body_raw = Image.open(croot / "Idle-4F" / "Frames-24px" / f"{slug}_tiny_{dk_r}_f{fi:02d}.png").convert("RGBA")
            canvas = Image.new("RGBA", (CANVAS, CANVAS), (0, 0, 0, 0))
            m_im = assets["main_idle"]
            o_im = assets.get("off_idle")
            dy = idle_bob[fi]
            if is_back:
                if o_im is not None and off_off is not None:
                    blit_centered(canvas, o_im, CX + off_off[0], CY + off_off[1] + dy)
                if not main_in_front_on_back:
                    blit_centered(canvas, m_im, CX + main_off[0], CY + main_off[1] + dy)
                canvas.alpha_composite(body_raw, (BX, BY))
                if main_in_front_on_back:
                    blit_centered(canvas, m_im, CX + main_off[0], CY + main_off[1] + dy)
            else:
                if o_im is not None and off_off is not None and not off_in_front_on_front:
                    blit_centered(canvas, o_im, CX + off_off[0], CY + off_off[1] + dy)
                if main_behind_on_front:
                    blit_centered(canvas, m_im, CX + main_off[0], CY + main_off[1] + dy)
                canvas.alpha_composite(body_raw, (BX, BY))
                if o_im is not None and off_off is not None and off_in_front_on_front:
                    blit_centered(canvas, o_im, CX + off_off[0], CY + off_off[1] + dy)
                if not main_behind_on_front:
                    blit_centered(canvas, m_im, CX + main_off[0], CY + main_off[1] + dy)
            fr_list.append(canvas)
        res[dk_r] = fr_list
        res[dk_l] = [im.transpose(Image.Transpose.FLIP_LEFT_RIGHT) for im in fr_list]
    return res


# ==============================================================================
# EXPORT PIPELINE: SHEETS, GIFS, UNCROPPED 2x PREVIEWS & 9-KEY SANDBOX HTML
# ==============================================================================

def to_data_uri(im: Image.Image) -> str:
    bio = io.BytesIO()
    im.save(bio, format="WEBP", lossless=True, quality=80, method=4)
    return "data:image/webp;base64," + base64.b64encode(bio.getvalue()).decode("ascii")


def pack_2row_sheet(fr_frames: list[Image.Image], br_frames: list[Image.Image]) -> Image.Image:
    n = len(fr_frames)
    sh = Image.new("RGBA", (CANVAS * n, CANVAS * 2), (0, 0, 0, 0))
    for i, im in enumerate(fr_frames):
        sh.alpha_composite(im, (i * CANVAS, 0))
    for i, im in enumerate(br_frames):
        sh.alpha_composite(im, (i * CANVAS, CANVAS))
    return sh


def save_skill_gif(frames: list[Image.Image], out_path: Path, fps: float, scale: int = 3):
    bg_col = (54, 62, 76, 255)
    gif_frames = []
    for im in frames:
        w, h = im.width * scale, im.height * scale
        base = Image.new("RGBA", (w, h), bg_col)
        dr = ImageDraw.Draw(base)
        dr.ellipse([(FOOT_X - 7) * scale, (FOOT_Y - 2) * scale, (FOOT_X + 7) * scale, (FOOT_Y + 2) * scale], fill=(34, 40, 52, 255))
        base.alpha_composite(im.resize((w, h), Image.Resampling.NEAREST))
        gif_frames.append(base.convert("P", palette=Image.Palette.ADAPTIVE, colors=128))
    dur_ms = int(round(1000.0 / fps))
    durs = [dur_ms] * len(gif_frames)
    durs[-1] = int(dur_ms * 2.2)
    gif_frames[0].save(out_path, save_all=True, append_images=gif_frames[1:], duration=durs, loop=0, disposal=2)


def export_character_package(cfg: dict, assets: dict, skills: list[dict], vfx_specs: list[dict]):
    """
    Build the complete Skills/ output directory for a Sephiria character:
    - 4-Dir Unity Sprite Sheets + Frames-64px + 3x FR GIFs
    - Standalone 64x64 Target/World VFX sheets + VFX/vfx_manifest.json
    - skills_manifest.json
    - Uncropped 2x preview sheets (All Skills, 4-Dir Peak, All VFX)
    - Interactive 9-Key Combat Sandbox HTML (`index.html` + `<short>-skills.html`)
    """
    slug = cfg["slug"]
    out_root = SEPH_ROOT / slug / "Skills"
    if out_root.exists():
        shutil.rmtree(out_root)
    out_root.mkdir(parents=True, exist_ok=True)

    idle_64 = build_equipped_idle_64(
        slug, assets,
        main_off=cfg["idle_main_off"],
        off_off=cfg.get("idle_off_off"),
        main_behind_on_front=cfg.get("idle_main_behind_on_front", False),
        main_in_front_on_back=cfg.get("idle_main_in_front_on_back", False),
        off_in_front_on_front=cfg.get("idle_off_in_front_on_front", False),
    )

    built = []
    manifest = {
        "character": slug,
        "ko": cfg["ko_title"],
        "role": cfg["role"],
        "mainline": "Playable12-Sephiria-Tiny",
        "frameSize": [CANVAS, CANVAS],
        "footPivotPx": [FOOT_X, FOOT_Y],
        "unityPivot": [round(FOOT_X / CANVAS, 6), round((CANVAS - FOOT_Y) / CANVAS, 6)],
        "directionsOrder": [dk for dk, _, _ in DIRS],
        "skills": [],
    }

    for spec in skills:
        sslug = spec["slug"]
        sdir = out_root / sslug
        fdir = sdir / "Frames-64px"
        fdir.mkdir(parents=True, exist_ok=True)

        fr_frames = spec["fn"](assets, False)
        br_frames = spec["fn"](assets, True)
        fl_frames = [im.transpose(Image.Transpose.FLIP_LEFT_RIGHT) for im in fr_frames]
        bl_frames = [im.transpose(Image.Transpose.FLIP_LEFT_RIGHT) for im in br_frames]
        dir_frames = {"front_right": fr_frames, "front_left": fl_frames, "back_left": bl_frames, "back_right": br_frames}
        n_frames = len(fr_frames)

        sheet = Image.new("RGBA", (CANVAS * n_frames, CANVAS * 4), (0, 0, 0, 0))
        for ri, (dk, _, _) in enumerate(DIRS):
            for fi, im in enumerate(dir_frames[dk]):
                im.save(fdir / f"{sslug}_{dk}_f{fi:02d}.png", format="PNG")
                sheet.alpha_composite(im, (fi * CANVAS, ri * CANVAS))
        sheet.save(sdir / f"{sslug}_4Dir_Sheet.png", format="PNG")
        save_skill_gif(fr_frames, sdir / f"{sslug}_FR_3x.gif", fps=spec["fps"], scale=3)

        entry = {
            "slug": sslug, "key": spec["key"], "sub": spec["sub"], "category": spec["category"],
            "skillId": spec["skillId"], "ko": spec["ko"], "en": spec["en"], "desc": spec["desc"],
            "frameCount": n_frames, "fps": spec["fps"], "hitFrame": spec["hitFrame"],
            "peakFrame": spec["peakFrame"], "vfx": spec.get("vfx"),
            "sheet4Dir": f"{sslug}/{sslug}_4Dir_Sheet.png",
            "previewGif3x": f"{sslug}/{sslug}_FR_3x.gif",
        }
        manifest["skills"].append(entry)
        built.append({**entry, "_frames": dir_frames})

    vfx_root = out_root / "VFX"
    vfx_root.mkdir(parents=True, exist_ok=True)
    built_vfx = []
    # Support both legacy 64px VFX and upgraded Tier-2 96px 24F @ 24fps pure pixel-art VFX!
    vfx_res = vfx_specs[0].get("res", CANVAS) if vfx_specs else CANVAS
    vfx_manifest = {
        "character": slug,
        "style": cfg.get("vfx_style", "tier2_concept_pixel_24fps"),
        "pixelArt": True,
        "frameSize": [vfx_res, vfx_res],
        "spawnRule": "enemy: target_hitbox_closest -> targetCollider.ClosestPoint(hero.position) | ally: ally_feet -> allyTransform.position",
        "vfx": [],
    }
    for vspec in vfx_specs:
        vslug = vspec["slug"]
        vres = vspec.get("res", vfx_res)
        vdir = vfx_root / vslug
        vfdir = vdir / f"Frames-{vres}px"
        vfdir.mkdir(parents=True, exist_ok=True)
        try:
            vframes = vspec["fn"](assets)
        except TypeError:
            vframes = vspec["fn"]()
        vn = len(vframes)
        vsheet = Image.new("RGBA", (vres * vn, vres), (0, 0, 0, 0))
        for fi, vim in enumerate(vframes):
            vim.save(vfdir / f"{vslug}_f{fi:02d}.png", format="PNG")
            vsheet.alpha_composite(vim, (fi * vres, 0))
        vsheet.save(vdir / f"{vslug}_Sheet.png", format="PNG")
        ventry = {
            "slug": vslug, "ko": vspec["ko"], "en": vspec["en"], "skills": vspec["skills"],
            "desc": vspec["desc"], "frameCount": vn, "fps": vspec["fps"],
            "res": vres,
            "pivotPx": vspec["pivot"],
            "peakFrame": vspec.get("peakFrame", min(4, vn - 1)),
            "unityPivot": [round(vspec["pivot"][0] / vres, 6), round((vres - vspec["pivot"][1]) / vres, 6)],
            "layer": vspec["layer"], "anchor": vspec["anchor"], "persist": vspec["persist"],
            "seamlessLoop": vspec.get("seamlessLoop", False),
            "impactStartFrame": vspec.get("impactStartFrame", 0),
            "sheet": f"VFX/{vslug}/{vslug}_Sheet.png",
        }
        vfx_manifest["vfx"].append(ventry)
        built_vfx.append({**ventry, "pivot": vspec["pivot"], "_frames": vframes, "_sheet": vsheet})

    manifest["vfxManifest"] = "VFX/vfx_manifest.json"
    (vfx_root / "vfx_manifest.json").write_text(json.dumps(vfx_manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    (out_root / "skills_manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")

    # Build uncropped 2x master contact sheets
    accent_rgb = cfg["accent_rgb"]
    short_tag = cfg["preview_tag"]
    _build_overview_sheet(out_root, cfg, built, f"Preview-{short_tag}-Skills-All{len(built)}.png", accent_rgb)
    _build_4dir_sheet(out_root, cfg, built, f"Preview-{short_tag}-Skills-4Dir.png", accent_rgb)
    _build_vfx_sheet(out_root, cfg, built_vfx, f"Preview-{short_tag}-VFX-All{len(built_vfx)}.png", accent_rgb)
    _build_sandbox_html(out_root, cfg, built, built_vfx, idle_64)

    print(f"[{slug}] BUILT {len(built)} skills + {len(built_vfx)} VFX -> {out_root}")
    return manifest, vfx_manifest


def _build_overview_sheet(out_root: Path, cfg: dict, built: list[dict], fname: str, accent_rgb):
    f_title = load_font(22, bold=True)
    f_sub = load_font(13, bold=False)
    f_name = load_font(14, bold=True)
    f_tag = load_font(11, bold=False)
    cols = 2
    rows = (len(built) + 1) // 2
    cw, ch = 824, 198
    W, H = 28 + cols * cw + 14, 76 + rows * (ch + 10) + 16
    img = Image.new("RGBA", (W, H), (18, 22, 32, 255))
    dr = ImageDraw.Draw(img)
    dr.text((16, 14), f"ASTELLA · 세피리아 메인라인 · {cfg['ko_title']} 9키 스킬 애니메이션 {len(built)}종", fill=(*accent_rgb, 255), font=f_title)
    dr.text((16, 44), f"네이티브 64×64px (무크롭 2× 풀프레임 검수) · 발 피벗 (32, 47) · 4대각 방향(FR/FL/BL/BR) · {cfg['weapon_desc']}", fill=(176, 198, 224, 255), font=f_sub)
    for idx, item in enumerate(built):
        c, r = idx % cols, idx // cols
        x0, y0 = 14 + c * (cw + 14), 74 + r * (ch + 10)
        dr.rounded_rectangle([x0, y0, x0 + cw, y0 + ch], radius=10, fill=(28, 34, 48, 255), outline=(78, 90, 120, 255))
        kcol = (*accent_rgb, 255) if item["key"] in ("1", "2", "3", "V") else ((124, 206, 252, 255) if item["key"] in ("4", "Space", "R") else (238, 204, 108, 255))
        kw = 50 if len(item["key"]) > 2 else 30
        dr.rounded_rectangle([x0 + 10, y0 + 8, x0 + 10 + kw, y0 + 28], radius=5, fill=kcol)
        dr.text((x0 + 16, y0 + 10), item["key"], fill=(18, 16, 28, 255), font=f_name)
        dr.text((x0 + 18 + kw, y0 + 9), f"{item['ko']}  ({item['sub']} · {item['frameCount']}F · {int(item['fps'])}fps)", fill=(248, 244, 236, 255), font=f_name)
        dr.text((x0 + 12, y0 + 32), item["desc"][:96], fill=(176, 194, 218, 255), font=f_tag)
        fr = item["_frames"]["front_right"]
        n = len(fr)
        picks = list(range(n)) if n <= 6 else ([0, 1, 2, 3, 4, 6] if n >= 8 else [0, 1, 2, 3, 4, 5])
        for pi, fi in enumerate(picks[:6]):
            bx, by = x0 + 12 + pi * 134, y0 + 52
            is_peak = (fi == item["peakFrame"])
            dr.rounded_rectangle([bx, by, bx + 128, by + 138], radius=6,
                fill=(46, 54, 70, 255) if not is_peak else (58, 56, 76, 255),
                outline=(*accent_rgb, 255) if is_peak else (74, 88, 112, 255), width=2 if is_peak else 1)
            dr.ellipse([bx + 48, by + 92, bx + 80, by + 100], fill=(32, 38, 52, 255))
            img.alpha_composite(fr[fi].resize((128, 128), Image.Resampling.NEAREST), (bx, by + 2))
            dr.text((bx + 5, by + 122), f"F{fi} ★" if is_peak else f"F{fi}", fill=(*accent_rgb, 255) if is_peak else (178, 192, 212, 255), font=f_tag)
    img.convert("RGB").save(out_root / fname)


def _build_4dir_sheet(out_root: Path, cfg: dict, built: list[dict], fname: str, accent_rgb):
    f_hdr = load_font(20, bold=True)
    f_name = load_font(13, bold=True)
    f_sub = load_font(11, bold=False)
    cols = 2
    rows = (len(built) + 1) // 2
    cw, ch = 710, 152
    W, H = 28 + cols * cw + 14, 62 + rows * (ch + 8) + 14
    img = Image.new("RGBA", (W, H), (18, 22, 32, 255))
    dr = ImageDraw.Draw(img)
    dr.text((16, 14), f"ASTELLA · {cfg['ko_title']} 스킬 {len(built)}종 대각 4방향(FR · FL · BL · BR) 피크 검수판 (무크롭 2×)", fill=(*accent_rgb, 255), font=f_hdr)
    for idx, item in enumerate(built):
        c, r = idx % cols, idx // cols
        x0, y0 = 14 + c * (cw + 14), 56 + r * (ch + 8)
        dr.rounded_rectangle([x0, y0, x0 + cw, y0 + ch], radius=8, fill=(28, 34, 48, 255), outline=(78, 90, 120, 255))
        dr.text((x0 + 12, y0 + 36), f"[{item['key']}] {item['ko']}", fill=(248, 244, 236, 255), font=f_name)
        dr.text((x0 + 12, y0 + 60), item["sub"], fill=(*accent_rgb, 255), font=f_sub)
        dr.text((x0 + 12, y0 + 80), f"{item['frameCount']}F · Peak F{item['peakFrame']}", fill=(156, 182, 212, 255), font=f_sub)
        pf = item["peakFrame"]
        for di, (dk, _, dshort) in enumerate(DIRS):
            sx = x0 + 166 + di * 134
            dr.rounded_rectangle([sx, y0 + 8, sx + 128, y0 + 144], radius=6, fill=(46, 54, 70, 255), outline=(82, 98, 126, 255))
            img.alpha_composite(item["_frames"][dk][pf].resize((128, 128), Image.Resampling.NEAREST), (sx, y0 + 14))
            dr.text((sx + 5, y0 + 10), dshort, fill=(236, 226, 196, 255), font=f_sub)
    img.convert("RGB").save(out_root / fname)


def _build_vfx_sheet(out_root: Path, cfg: dict, built_vfx: list[dict], fname: str, accent_rgb):
    f_title = load_font(21, bold=True)
    f_sub = load_font(13, bold=False)
    f_name = load_font(14, bold=True)
    f_tag = load_font(11, bold=False)
    cw, ch = 1090, 194
    W, H = 28 + cw, 78 + len(built_vfx) * (ch + 10) + 16
    img = Image.new("RGBA", (W, H), (18, 22, 32, 255))
    dr = ImageDraw.Draw(img)
    res0 = built_vfx[0].get("res", CANVAS) if built_vfx else CANVAS
    fc0 = built_vfx[0].get("frameCount", 6) if built_vfx else 6
    dr.text((16, 14), f"ASTELLA · {cfg['ko_title']} 분리 VFX {len(built_vfx)}종 ({res0}×{res0} 순수 도트 · {fc0}F @ 24fps)", fill=(*accent_rgb, 255), font=f_title)
    dr.text((16, 44), "캐릭터 본체(64×64)와 1:1 정수 도트 스케일 · 적 대상: 히트박스 최단점 / 아군 대상: 아군 발밑(ally_feet) 스폰!", fill=(180, 206, 232, 255), font=f_sub)
    for idx, item in enumerate(built_vfx):
        x0, y0 = 14, 76 + idx * (ch + 10)
        dr.rounded_rectangle([x0, y0, x0 + cw, y0 + ch], radius=10, fill=(28, 34, 48, 255), outline=(88, 96, 126, 255))
        acol = (132, 236, 174, 255) if item["anchor"] == "ally_feet" else ((*accent_rgb, 255) if item["anchor"] == "target_hitbox_closest" else (114, 206, 252, 255))
        atxt = "아군 발밑" if item["anchor"] == "ally_feet" else ("히트박스 최단점" if item["anchor"] == "target_hitbox_closest" else "투사체→최단점")
        dr.rounded_rectangle([x0 + 12, y0 + 10, x0 + 114, y0 + 30], radius=5, fill=acol)
        dr.text((x0 + 18, y0 + 12), atxt, fill=(18, 16, 28, 255), font=f_tag)
        dr.text((x0 + 124, y0 + 10), f"{item['ko']}  ({item['skills']} · {item['frameCount']}F · {int(item['fps'])}fps · 피벗 {item['pivot']})", fill=(248, 244, 236, 255), font=f_name)
        dr.text((x0 + 12, y0 + 34), item["desc"], fill=(176, 198, 222, 255), font=f_tag)
        frames = item["_frames"]
        res = item.get("res", CANVAS)
        picks = ([0, 3, 6, 8, 10, 13, 16, 20] if item.get("impactStartFrame") else [0, 3, 6, 9, 12, 15, 18, 21]) if len(frames) >= 16 else list(range(min(8, len(frames))))
        for ci, fi in enumerate(picks):
            im = frames[min(fi, len(frames) - 1)]
            bx, by = x0 + 12 + ci * 134, y0 + 54
            is_pk = (fi == item.get("peakFrame")) or (ci == 1 and item.get("peakFrame", 4) <= 5 and fi == 3)
            dr.rounded_rectangle([bx, by, bx + 128, by + 132], radius=6, fill=(40, 48, 64, 255), outline=(*accent_rgb, 210) if is_pk else (74, 92, 120, 255))
            px, py = int(round(item["pivot"][0] * 128.0 / res)), int(round(item["pivot"][1] * 128.0 / res))
            dr.line([(bx + px - 6, by + py), (bx + px + 6, by + py)], fill=(242, 108, 108, 180), width=1)
            dr.line([(bx + px, by + py - 6), (bx + px, by + py + 6)], fill=(242, 108, 108, 180), width=1)
            img.alpha_composite(im.resize((128, 128), Image.Resampling.NEAREST), (bx, by + 2))
            dr.text((bx + 5, by + 116), f"F{fi}", fill=(208, 220, 238, 255), font=f_tag)
    img.convert("RGB").save(out_root / fname)


def _build_sandbox_html(out_root: Path, cfg: dict, built: list[dict], built_vfx: list[dict], idle_64: dict):
    payload = [
        {
            "slug": s["slug"], "key": s["key"], "sub": s["sub"], "category": s["category"],
            "skillId": s["skillId"], "ko": s["ko"], "en": s["en"], "desc": s["desc"],
            "fps": s["fps"], "frameCount": s["frameCount"], "hitFrame": s["hitFrame"],
            "peakFrame": s["peakFrame"], "vfx": s.get("vfx"),
            "sheet": to_data_uri(pack_2row_sheet(s["_frames"]["front_right"], s["_frames"]["back_right"])),
        }
        for s in built
    ]
    vfx_payload = [
        {
            "slug": v["slug"], "ko": v["ko"], "en": v["en"], "skills": v["skills"],
            "fps": v["fps"], "frameCount": v["frameCount"], "res": v.get("res", CANVAS), "pivot": v["pivot"],
            "layer": v["layer"], "anchor": v["anchor"], "persist": v["persist"],
            "seamlessLoop": v.get("seamlessLoop", False),
            "impactStartFrame": v.get("impactStartFrame", 0),
            "desc": v["desc"],
            "sheet": to_data_uri(v["_sheet"]),
        }
        for v in built_vfx
    ]
    idle_sheet_uri = to_data_uri(pack_2row_sheet(idle_64["front_right"], idle_64["back_right"]))

    # Auto-derive slot mappings cleanly from built skill list!
    by_key = {}
    for s in built:
        by_key.setdefault(s["key"], []).append(s)

    combo1_slugs = [s["slug"] for s in by_key["1"][:3]]
    slot2_list = by_key["2"]
    slot3_list = by_key["3"]
    slot4_list = by_key["4"]
    slotR_list = by_key["R"]
    slotF_list = by_key["F"]
    slotQ_slug = by_key["Q"][0]["slug"]
    slotV_slug = by_key["V"][0]["slug"]
    slotSp_slug = by_key["Space"][0]["slug"]

    acc_hex = "#{:02x}{:02x}{:02x}".format(*cfg["accent_rgb"])
    loadout_rows_html = []
    def mk_row(lbl: str, cls: str, items: list[dict]):
        btns = "".join(
            f'<button class="{cls}{" active" if idx == 0 else ""}" data-s="{it["slug"]}">{it["ko"]}</button>'
            for idx, it in enumerate(items)
        )
        return f'<div class="row"><span class="lbl-sm">{lbl}</span>{btns}</div>'

    loadout_rows_html.append(mk_row("2번 교체", "v2btn", slot2_list))
    loadout_rows_html.append(mk_row("3번 교체", "v3btn", slot3_list))
    if len(slot4_list) > 1:
        loadout_rows_html.append(mk_row("4번 역할", "v4btn", slot4_list))
    if len(slotF_list) > 1:
        loadout_rows_html.append(mk_row("F 전술", "vfbtn", slotF_list))
    loadout_rows_html.append(mk_row("R 기원", "vrbtn", slotR_list))

    html = f"""<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=920" />
<title>ASTELLA · {cfg['ko_title']} 세피리아 9키 스킬 &amp; 히트박스 최단점 VFX</title>
<style>
  * {{ box-sizing: border-box; }}
  body {{
    margin: 0; padding: 18px 20px 36px;
    background: #121622; color: #eceef5;
    font-family: "Malgun Gothic", "Apple SD Gothic Neo", sans-serif;
    width: 920px; margin-left: auto; margin-right: auto;
  }}
  h1 {{ margin: 0 0 6px; font-size: 21px; color: {acc_hex}; }}
  .sub {{ color: #a4b5cf; font-size: 12.5px; margin-bottom: 14px; line-height: 1.5; }}
  h2 {{ margin: 20px 0 10px; font-size: 15.5px; color: {acc_hex}; border-bottom: 1px solid #303850; padding-bottom: 5px; }}
  .panel {{ background: #1a2030; border: 1px solid #343d58; border-radius: 12px; padding: 14px; margin-bottom: 14px; }}
  .sandbox-wrap {{ display: flex; gap: 14px; align-items: stretch; }}
  .stage-col {{ flex: 0 0 440px; }}
  canvas#arena {{
    display: block; border-radius: 10px; border: 1px solid #445070;
    image-rendering: pixelated; background: #262e40; cursor: crosshair;
  }}
  .stage-hint {{ font-size: 11px; color: #9db0cc; margin-top: 5px; }}
  .ctrl-col {{ flex: 1; display: flex; flex-direction: column; gap: 6px; }}
  .info-box {{ background: #131826; border: 1px solid #2f3b56; border-radius: 8px; padding: 9px 11px; min-height: 82px; }}
  .info-title {{ font-size: 14.5px; font-weight: 700; color: {acc_hex}; margin-bottom: 3px; }}
  .info-meta {{ font-size: 11px; color: #8ec8ff; margin-bottom: 3px; }}
  .info-desc {{ font-size: 11.5px; color: #c7d4e8; line-height: 1.4; }}
  .row {{ display: flex; flex-wrap: wrap; gap: 5px; align-items: center; }}
  .lbl-sm {{ font-size: 11px; color: #9db0cc; font-weight: 700; margin-right: 2px; }}
  button {{
    background: #253049; color: #e4ebf7; border: 1px solid #405176; border-radius: 6px;
    padding: 4px 7px; font-size: 11px; cursor: pointer; font-family: inherit;
  }}
  button:hover {{ background: #314060; }}
  button.active {{ background: {acc_hex}; color: #161421; border-color: #ffffff; font-weight: 700; }}
  .hotbar {{ display: grid; grid-template-columns: repeat(9, 1fr); gap: 6px; margin-top: 10px; }}
  .hk {{
    background: #1d263b; border: 1px solid #41547b; border-radius: 8px; padding: 7px 4px;
    text-align: center; cursor: pointer;
  }}
  .hk:hover {{ background: #2b3856; border-color: {acc_hex}; }}
  .hk.active {{ background: #2e3248; border-color: {acc_hex}; box-shadow: 0 0 0 1px {acc_hex} inset; }}
  .hk kbd {{
    display: inline-block; background: {acc_hex}; color: #151220; font-weight: 800;
    font-size: 11px; padding: 1px 6px; border-radius: 4px; margin-bottom: 4px;
  }}
  .hk .hname {{ font-size: 10.5px; color: #eef2fa; font-weight: 700; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }}
  .hk .hsub {{ font-size: 9.5px; color: #98aecb; margin-top: 2px; }}
  .toolbar {{
    display: flex; flex-wrap: wrap; gap: 6px; align-items: center; margin-bottom: 10px;
    background: #192030; border: 1px solid #2e3b56; padding: 8px 10px; border-radius: 9px;
  }}
  .sep {{ width: 1px; height: 20px; background: #334260; margin: 0 4px; }}
  .grid {{ display: grid; grid-template-columns: repeat(2, 1fr); gap: 10px; }}
  .card {{ background: #1a2132; border: 1px solid #2f3c58; border-radius: 10px; padding: 10px; }}
  .card-hd {{ display: flex; align-items: center; gap: 6px; margin-bottom: 5px; }}
  .badge {{ background: {acc_hex}; color: #161321; font-weight: 800; font-size: 11px; padding: 2px 7px; border-radius: 4px; }}
  .vbadge {{ background: #243850; color: #a8dcff; border: 1px solid #426c94; font-size: 10px; padding: 1px 6px; border-radius: 4px; }}
  .cname {{ font-size: 13.5px; font-weight: 700; color: #f6f4ec; }}
  .csub {{ font-size: 11px; color: #94aac8; margin-left: auto; }}
  .cdesc {{ font-size: 11px; color: #aebfd8; margin-bottom: 8px; line-height: 1.35; }}
  .card-body {{ display: flex; gap: 10px; align-items: center; }}
  .prev-box {{
    width: 138px; height: 138px; border-radius: 8px; border: 1px solid #3c4d70;
    display: flex; align-items: center; justify-content: center; flex-shrink: 0; position: relative;
  }}
  .prev-box img {{ image-rendering: pixelated; }}
  .fbadge {{
    position: absolute; bottom: 4px; right: 6px; font-size: 10px; color: {acc_hex};
    background: rgba(16, 20, 32, 0.78); padding: 1px 5px; border-radius: 4px;
  }}
  .strip-col {{ flex: 1; display: flex; flex-direction: column; gap: 5px; }}
  .strip {{ display: flex; flex-wrap: wrap; gap: 3px; }}
  .thumb {{
    width: 48px; height: 48px; border-radius: 5px; border: 1px solid #354463;
    display: flex; align-items: center; justify-content: center; cursor: pointer;
  }}
  .thumb.cur {{ border-color: {acc_hex}; box-shadow: 0 0 0 1px {acc_hex} inset; }}
  .thumb img {{ width: 44px; height: 44px; image-rendering: pixelated; }}
  .hub-link {{ float: right; font-size: 11.5px; color: #a8dcff; text-decoration: none; border: 1px solid #3c5478; padding: 3px 9px; border-radius: 6px; }}
  .hub-link:hover {{ background: #263652; }}
</style>
</head>
<body>
  <a class="hub-link" href="../../skills-hub.html">← 전체 캐릭터 허브</a>
  <h1>ASTELLA · {cfg['ko_title']} 9키 스킬 &amp; 히트박스 최단점 VFX</h1>
  <div class="sub">
    메인라인 <b>Playable12-Sephiria-Tiny</b> · {cfg['role']} · {cfg['weapon_desc']} · 적 대상 폭발/투사체는 <b>히트박스 최단점</b>에, 아군 치유·보호·장판은 <b>아군 발밑(ally_feet)</b>에 바로 스폰됩니다.<br/>
    키보드 <b>1 2 3 4 Q R F V Space</b> 시전 · <b>아레나 클릭/드래그</b>로 타겟 히트박스 이동 테스트!
  </div>

  <div class="panel">
    <div class="sandbox-wrap">
      <div class="stage-col">
        <canvas id="arena" width="440" height="270" style="width:440px;height:270px;"></canvas>
        <div class="stage-hint">💡 아레나 클릭/드래그로 대상 위치를 옮기면 <b>★ 히트박스 최단점</b>에 VFX/장판/투사체가 스폰됩니다.</div>
      </div>
      <div class="ctrl-col">
        <div class="info-box">
          <div class="info-title" id="sbTitle">대기 상태 (Idle) — 9키 버튼이나 키보드를 눌러 시전하세요</div>
          <div class="info-meta" id="sbMeta">타겟: 대형 보스 히트박스 · ★ 최단점 스폰 활성화 · [1] 연타 3단 콤보!</div>
          <div class="info-desc" id="sbDesc">{cfg['sandbox_desc']}</div>
        </div>
        <div class="row">
          <span class="lbl-sm">타겟</span>
          <button class="tbtn active" data-t="boss">대형 보스 히트박스</button>
          <button class="tbtn" data-t="dummy">소형 허수아비</button>
          <button id="btnHitbox" class="active">히트박스/최단점</button>
          <button id="btnClearZone">장판 지우기</button>
        </div>
        {"".join(loadout_rows_html)}
        <div class="row">
          <span class="lbl-sm">방향</span>
          <button class="dbtn active" data-d="front_right">FR 정면우</button>
          <button class="dbtn" data-d="front_left">FL 정면좌</button>
          <button class="dbtn" data-d="back_left">BL 후면좌</button>
          <button class="dbtn" data-d="back_right">BR 후면우</button>
        </div>
      </div>
    </div>

    <div class="hotbar" id="hotbar">
      <div class="hk" data-slot="1"><kbd>1</kbd><div class="hname" id="hk1">{by_key["1"][0]["ko"]}</div><div class="hsub">3단 콤보</div></div>
      <div class="hk" data-slot="2"><kbd>2</kbd><div class="hname" id="hk2">{slot2_list[0]["ko"]}</div><div class="hsub">2번 교체</div></div>
      <div class="hk" data-slot="3"><kbd>3</kbd><div class="hname" id="hk3">{slot3_list[0]["ko"]}</div><div class="hsub">3번 보조</div></div>
      <div class="hk" data-slot="4"><kbd>4</kbd><div class="hname" id="hk4">{slot4_list[0]["ko"]}</div><div class="hsub">카운터/역할</div></div>
      <div class="hk" data-slot="Q"><kbd>Q</kbd><div class="hname">{by_key["Q"][0]["ko"]}</div><div class="hsub">방어/긴급</div></div>
      <div class="hk" data-slot="R"><kbd>R</kbd><div class="hname" id="hkR">{slotR_list[0]["ko"]}</div><div class="hsub">기원 핵심</div></div>
      <div class="hk" data-slot="F"><kbd>F</kbd><div class="hname" id="hkF">{slotF_list[0]["ko"]}</div><div class="hsub">보조/전술</div></div>
      <div class="hk" data-slot="V"><kbd>V</kbd><div class="hname">{by_key["V"][0]["ko"]}</div><div class="hsub">필살기</div></div>
      <div class="hk" data-slot="Space"><kbd>Space</kbd><div class="hname">{by_key["Space"][0]["ko"]}</div><div class="hsub">이동기</div></div>
    </div>
  </div>

  <h2>1. 분리형 타겟·필드 VFX {len(built_vfx)}종 (96×96 순수 도트 · 24F @ 24fps · 캐릭터 고유 컨셉)</h2>
  <div class="grid" id="vfxGrid"></div>

  <h2>2. 캐릭터 본체 스킬 애니메이션 {len(built)}종 (클릭 시 샌드박스 즉시 재생 · 프레임 클릭 시 정지)</h2>
  <div class="toolbar">
    <button id="btnPlayAll" class="active">▶ 전체 재생</button>
    <div class="sep"></div>
    <span class="lbl-sm">카드 방향</span>
    <button class="cdbtn active" data-d="front_right">FR</button>
    <button class="cdbtn" data-d="front_left">FL</button>
    <button class="cdbtn" data-d="back_left">BL</button>
    <button class="cdbtn" data-d="back_right">BR</button>
    <div class="sep"></div>
    <span class="lbl-sm">배속</span>
    <button class="spbtn" data-sp="0.5">0.5×</button>
    <button class="spbtn active" data-sp="1">1×</button>
    <button class="spbtn" data-sp="1.5">1.5×</button>
    <div class="sep"></div>
    <span class="lbl-sm">배경</span>
    <button class="bgbtn active" data-bg="#2a3346">성소</button>
    <button class="bgbtn" data-bg="#6f5235">흙길</button>
    <button class="bgbtn" data-bg="#4a6c42">잔디</button>
    <button class="bgbtn" data-bg="#141824">다크</button>
  </div>

  <div class="grid" id="skillGrid"></div>

<script>
const SKILLS = {json.dumps(payload, ensure_ascii=False)};
const VFXS = {json.dumps(vfx_payload, ensure_ascii=False)};
const IDLE_SHEET = {json.dumps(idle_sheet_uri, ensure_ascii=False)};
const DIRS = {json.dumps([{"key": dk, "ko": dko, "short": ds} for dk, dko, ds in DIRS], ensure_ascii=False)};
const BY_SLUG = Object.fromEntries(SKILLS.map(s => [s.slug, s]));
const VFX_BY_SLUG = Object.fromEntries(VFXS.map(v => [v.slug, v]));

const cache = {{ idle: new Image(), skills: {{}}, vfx: {{}} }};
cache.idle.src = IDLE_SHEET;
for (const s of SKILLS) {{
  const im = new Image(); im.src = s.sheet; cache.skills[s.slug] = im;
}}
for (const v of VFXS) {{
  const s1 = new Image(); s1.src = v.sheet; cache.vfx[v.slug] = s1;
}}
function drawCharFrame(tctx, sh, dirKey, fi, dx, dy, size) {{
  if (!sh || !sh.complete || !sh.naturalWidth) return;
  const row = dirKey.startsWith("back") ? 1 : 0;
  const flip = dirKey.endsWith("left");
  tctx.save();
  tctx.imageSmoothingEnabled = false;
  if (flip) {{
    tctx.translate(dx + size, dy);
    tctx.scale(-1, 1);
    tctx.drawImage(sh, fi * 64, row * 64, 64, 64, 0, 0, size, size);
  }} else {{
    tctx.drawImage(sh, fi * 64, row * 64, 64, 64, dx, dy, size, size);
  }}
  tctx.restore();
}}

const HERO_X = 165, HERO_Y = 174;
let targetMode = "boss", targetX = 310, targetY = 162, showHitbox = true, draggingTarget = false;
let sbDir = "front_right";
const COMBO1 = {json.dumps(combo1_slugs, ensure_ascii=False)};
let sel2 = {json.dumps(slot2_list[0]["slug"])};
let sel3 = {json.dumps(slot3_list[0]["slug"])};
let sel4 = {json.dumps(slot4_list[0]["slug"])};
let selF = {json.dumps(slotF_list[0]["slug"])};
let selR = {json.dumps(slotR_list[0]["slug"])};
const SLOT_Q = {json.dumps(slotQ_slug)}, SLOT_V = {json.dumps(slotV_slug)}, SLOT_SP = {json.dumps(slotSp_slug)};

let combo1Step = 0, activeSkill = null, activeFrame = 0, activeTimer = 0, vfxFiredThisCast = false;
let idleFrame = 0, idleTimer = 0, dummyShake = 0;
let cardDir = "front_right", cardBg = "#2a3346", playAll = true, speed = 1.0;
let liveVfx = [], persistentZones = [];

function getTargetRadius() {{ return targetMode === "boss" ? {{ rx: 58, ry: 26 }} : {{ rx: 24, ry: 11 }}; }}
function closestPointOnTargetHitbox() {{
  const {{ rx, ry }} = getTargetRadius();
  const dx = HERO_X - targetX, dy = HERO_Y - targetY;
  const norm = Math.hypot(dx / rx, dy / ry);
  if (norm <= 1.0) return {{ x: HERO_X, y: HERO_Y }};
  return {{ x: Math.round(targetX + dx / norm), y: Math.round(targetY + dy / norm) }};
}}
function faceTarget() {{
  const dx = targetX - HERO_X, dy = targetY - HERO_Y;
  sbDir = dy >= 0 ? (dx >= 0 ? "front_right" : "front_left") : (dx >= 0 ? "back_right" : "back_left");
  document.querySelectorAll(".dbtn").forEach(b => b.classList.toggle("active", b.dataset.d === sbDir));
}}
function spawnSkillVfx(skill) {{
  if (!skill.vfx) return;
  const spec = VFX_BY_SLUG[skill.vfx.slug];
  if (!spec) return;
  const cp = closestPointOnTargetHitbox();
  if (spec.anchor === "projectile_to_target") {{
    const flip = cp.x < HERO_X;
    liveVfx.push({{
      spec, flip,
      x: HERO_X + (flip ? -38 : 38), y: HERO_Y - 22,
      sx: HERO_X + (flip ? -38 : 38), sy: HERO_Y - 22,
      tx: cp.x, ty: cp.y - 18,
      progress: 0, travelDur: 0.22, hit: false, fi: 0, acc: 0,
    }});
  }} else if (spec.anchor === "ally_feet") {{
    if (spec.persist) {{
      if (persistentZones.length >= 2) persistentZones.shift();
      persistentZones.push({{ spec, x: HERO_X, y: HERO_Y, fi: 0, acc: 0 }});
    }} else {{
      liveVfx.push({{ spec, flip: false, x: HERO_X, y: HERO_Y, hit: true, fi: 0, acc: 0 }});
    }}
  }} else if (spec.persist) {{
    if (persistentZones.length >= 2) persistentZones.shift();
    persistentZones.push({{ spec, x: cp.x, y: cp.y, fi: 0, acc: 0 }});
    dummyShake = 0.22;
  }} else {{
    liveVfx.push({{ spec, flip: cp.x < HERO_X, x: cp.x, y: cp.y, hit: true, fi: 0, acc: 0 }});
    dummyShake = 0.24;
  }}
}}
function triggerSkill(slug) {{
  const s = BY_SLUG[slug]; if (!s) return;
  activeSkill = s; activeFrame = 0; activeTimer = 0; vfxFiredThisCast = false;
  const vspec = s.vfx ? VFX_BY_SLUG[s.vfx.slug] : null;
  const vtxt = !vspec ? " · 본체 자체 연출" : (vspec.anchor === "ally_feet" ? ` · 🛡 분리 VFX(${{vspec.ko}}) → 아군 발밑` : ` · 🎯 분리 VFX(${{vspec.ko}}) → 히트박스 최단점`);
  document.getElementById("sbTitle").textContent = `[${{s.key}}] ${{s.ko}} (${{s.en}})`;
  document.getElementById("sbMeta").textContent = `${{s.sub}} · ${{s.frameCount}}F · ${{s.fps}}fps${{vtxt}}`;
  document.getElementById("sbDesc").textContent = s.desc;
}}
function pressSlot(slot) {{
  document.querySelectorAll(".hk").forEach(el => el.classList.toggle("active", el.dataset.slot === slot));
  if (slot === "1") {{
    const slug = COMBO1[combo1Step];
    combo1Step = (combo1Step + 1) % COMBO1.length;
    document.getElementById("hk1").textContent = BY_SLUG[COMBO1[combo1Step]].ko;
    triggerSkill(slug);
  }} else if (slot === "2") triggerSkill(sel2);
  else if (slot === "3") triggerSkill(sel3);
  else if (slot === "4") triggerSkill(sel4);
  else if (slot === "Q") triggerSkill(SLOT_Q);
  else if (slot === "R") triggerSkill(selR);
  else if (slot === "F") triggerSkill(selF);
  else if (slot === "V") triggerSkill(SLOT_V);
  else if (slot === "Space") triggerSkill(SLOT_SP);
}}

const vfxGrid = document.getElementById("vfxGrid"), vfxCardStates = [];
for (const v of VFXS) {{
  const card = document.createElement("div"); card.className = "card";
  const atxt = v.anchor === "ally_feet" ? "🛡 아군 발밑" : (v.anchor === "target_hitbox_closest" ? "🎯 히트박스 최단점" : "🏹 투사체→최단점");
  card.innerHTML = `<div class="card-hd"><span class="vbadge">${{atxt}}</span><span class="cname">${{v.ko}}</span><span class="csub">${{v.skills}} · ${{v.frameCount}}F · ${{v.fps}}fps</span></div>
    <div class="cdesc">${{v.desc}}</div><div class="card-body"><div class="prev-box" style="background:${{cardBg}}"><canvas width="128" height="128" style="width:128px;height:128px;image-rendering:pixelated;"></canvas><span class="fbadge">F0</span></div><div class="strip-col"><div class="strip"></div></div></div>`;
  const mainCv = card.querySelector(".prev-box canvas"), mainCtx = mainCv.getContext("2d"), fbadge = card.querySelector(".fbadge"), prevBox = card.querySelector(".prev-box"), strip = card.querySelector(".strip");
  const picks = v.impactStartFrame ? [0, 3, 6, 8, 10, 13, 16, 20] : (v.frameCount >= 16 ? [0, 3, 6, 9, 12, 15, 18, 21] : Array.from({{length: v.frameCount}}, (_, i) => i));
  const st = {{ v, fi: 0, acc: 0, mainCtx, fbadge, prevBox, picks, thumbs: [] }};
  for (const pfi of picks) {{
    const th = document.createElement("div"); th.className = "thumb"; th.style.background = cardBg;
    const tcv = document.createElement("canvas"); tcv.width = 44; tcv.height = 44; tcv.style.width = "44px"; tcv.style.height = "44px"; tcv.style.imageRendering = "pixelated";
    th.appendChild(tcv);
    th.onclick = () => {{ playAll = false; document.getElementById("btnPlayAll").classList.remove("active"); document.getElementById("btnPlayAll").textContent = "⏸ 일시정지"; st.fi = pfi; renderVfxCard(st); }};
    strip.appendChild(th); st.thumbs.push({{ el: th, ctx: tcv.getContext("2d"), fi: pfi }});
  }}
  vfxGrid.appendChild(card); vfxCardStates.push(st);
  const shImg = cache.vfx[v.slug];
  const drawThumbs = () => {{
    if (!shImg.complete || !shImg.naturalWidth) return;
    for (const t of st.thumbs) {{ t.ctx.clearRect(0, 0, 44, 44); t.ctx.imageSmoothingEnabled = false; t.ctx.drawImage(shImg, t.fi * v.res, 0, v.res, v.res, 0, 0, 44, 44); }}
    renderVfxCard(st);
  }};
  shImg.addEventListener("load", drawThumbs); drawThumbs();
}}
function renderVfxCard(st) {{
  const shImg = cache.vfx[st.v.slug];
  st.mainCtx.clearRect(0, 0, 128, 128);
  if (shImg && shImg.complete && shImg.naturalWidth) {{ st.mainCtx.imageSmoothingEnabled = false; st.mainCtx.drawImage(shImg, st.fi * st.v.res, 0, st.v.res, st.v.res, 0, 0, 128, 128); }}
  st.fbadge.textContent = `F${{st.fi}} / ${{st.v.frameCount}}`;
  st.thumbs.forEach(t => t.el.classList.toggle("cur", Math.abs(t.fi - st.fi) <= 1));
}}

const grid = document.getElementById("skillGrid"), cardStates = [];
for (const s of SKILLS) {{
  const card = document.createElement("div"); card.className = "card";
  const vtag = !s.vfx ? "" : ((VFX_BY_SLUG[s.vfx.slug]?.anchor === "ally_feet" || s.vfx.anchor === "ally_feet") ? `<span class="vbadge" style="background:#1e4a3d;color:#84ecae;border-color:#3a8a6a;">🛡 아군 발밑 VFX</span>` : `<span class="vbadge">🎯 최단점 VFX</span>`);
  card.innerHTML = `<div class="card-hd"><span class="badge">${{s.key}}</span><span class="cname">${{s.ko}}</span>${{vtag}}<span class="csub">${{s.sub}} · ${{s.frameCount}}F</span></div>
    <div class="cdesc">${{s.desc}}</div><div class="card-body"><div class="prev-box" style="background:${{cardBg}}"><canvas width="128" height="128" style="width:128px;height:128px;image-rendering:pixelated;"></canvas><span class="fbadge">F0</span></div>
    <div class="strip-col"><div class="strip"></div><div class="row"><button class="trybtn">▶ 샌드박스에서 시전</button></div></div></div>`;
  const mainCtx = card.querySelector(".prev-box canvas").getContext("2d"), fbadge = card.querySelector(".fbadge"), prevBox = card.querySelector(".prev-box"), strip = card.querySelector(".strip");
  const st = {{ s, fi: 0, acc: 0, mainCtx, fbadge, prevBox, thumbs: [] }};
  for (let i = 0; i < s.frameCount; i++) {{
    const th = document.createElement("div"); th.className = "thumb"; th.style.background = cardBg;
    const tcv = document.createElement("canvas"); tcv.width = 44; tcv.height = 44; tcv.style.cssText = "width:44px;height:44px;image-rendering:pixelated;";
    th.appendChild(tcv);
    th.onclick = () => {{ playAll = false; document.getElementById("btnPlayAll").classList.remove("active"); document.getElementById("btnPlayAll").textContent = "⏸ 일시정지"; st.fi = i; renderCard(st); }};
    strip.appendChild(th); st.thumbs.push({{ el: th, ctx: tcv.getContext("2d"), fi: i }});
  }}
  card.querySelector(".trybtn").onclick = () => {{ triggerSkill(s.slug); window.scrollTo({{ top: 0, behavior: "smooth" }}); }};
  grid.appendChild(card); cardStates.push(st);
  const shImg = cache.skills[s.slug];
  const onLoad = () => {{ renderCardThumbs(st); renderCard(st); }};
  shImg.addEventListener("load", onLoad); onLoad();
}}
function renderCardThumbs(st) {{
  const sh = cache.skills[st.s.slug];
  for (const t of st.thumbs) {{ t.ctx.clearRect(0, 0, 44, 44); drawCharFrame(t.ctx, sh, cardDir, t.fi, 0, 0, 44); }}
}}
function renderCard(st) {{
  st.mainCtx.clearRect(0, 0, 128, 128);
  drawCharFrame(st.mainCtx, cache.skills[st.s.slug], cardDir, st.fi, 0, 0, 128);
  st.fbadge.textContent = `F${{st.fi}}${{st.fi === st.s.peakFrame ? " ★" : ""}}`;
  st.thumbs.forEach((t, idx) => t.el.classList.toggle("cur", idx === st.fi));
}}

const cv = document.getElementById("arena"), ctx = cv.getContext("2d");
ctx.imageSmoothingEnabled = false;
function drawVfxSprite(vfxObj, dispSize = 288) {{
  const sh = cache.vfx[vfxObj.spec.slug];
  if (!sh || !sh.complete || !sh.naturalWidth) return;
  const fIdx = Math.max(0, Math.min(vfxObj.fi, vfxObj.spec.frameCount - 1));
  const res = vfxObj.spec.res || 96;
  const sc = dispSize / res;
  const pvX = vfxObj.spec.pivot[0], pvY = vfxObj.spec.pivot[1];
  ctx.save();
  ctx.imageSmoothingEnabled = false;
  if (vfxObj.flip) {{
    ctx.translate(Math.round(vfxObj.x), Math.round(vfxObj.y));
    ctx.scale(-1, 1);
    ctx.drawImage(sh, fIdx * res, 0, res, res, Math.round(-pvX * sc), Math.round(-pvY * sc), dispSize, dispSize);
  }} else {{
    ctx.drawImage(sh, fIdx * res, 0, res, res, Math.round(vfxObj.x - pvX * sc), Math.round(vfxObj.y - pvY * sc), dispSize, dispSize);
  }}
  ctx.restore();
}}
function drawArena() {{
  ctx.fillStyle = "#202738"; ctx.fillRect(0, 0, 440, 270);
  ctx.fillStyle = "#2b354b"; ctx.fillRect(14, 16, 412, 238);
  ctx.strokeStyle = "#394664"; ctx.lineWidth = 2;
  for (let x = 64; x < 420; x += 50) {{ ctx.beginPath(); ctx.moveTo(x, 16); ctx.lineTo(x, 254); ctx.stroke(); }}
  for (let y = 56; y < 250; y += 44) {{ ctx.beginPath(); ctx.moveTo(14, y); ctx.lineTo(426, y); ctx.stroke(); }}
  ctx.strokeStyle = "rgba(180,200,240,0.18)"; ctx.lineWidth = 2;
  ctx.beginPath(); ctx.ellipse(220, 165, 130, 50, 0, 0, Math.PI * 2); ctx.stroke();
  const {{ rx, ry }} = getTargetRadius(), cp = closestPointOnTargetHitbox();
  const shakeX = dummyShake > 0 ? ((Math.floor(dummyShake * 45) % 2 === 0) ? 4 : -4) : 0;
  if (showHitbox) {{
    ctx.save();
    ctx.fillStyle = "rgba(232, 82, 104, 0.16)"; ctx.strokeStyle = "rgba(255, 118, 134, 0.85)";
    ctx.lineWidth = 2; ctx.setLineDash([5, 4]);
    ctx.beginPath(); ctx.ellipse(targetX, targetY, rx, ry, 0, 0, Math.PI * 2); ctx.fill(); ctx.stroke();
    ctx.strokeStyle = "rgba(255, 224, 118, 0.55)"; ctx.lineWidth = 1.5;
    ctx.beginPath(); ctx.moveTo(HERO_X, HERO_Y); ctx.lineTo(cp.x, cp.y); ctx.stroke();
    ctx.restore();
  }}
  for (const z of persistentZones) drawVfxSprite(z, 288);
  for (const v of liveVfx) if (v.spec.layer === "ground") drawVfxSprite(v, 288);
  const drawTarget = () => {{
    ctx.fillStyle = "rgba(12,16,26,0.52)";
    ctx.beginPath(); ctx.ellipse(targetX + shakeX, targetY, rx * 0.82, ry * 0.72, 0, 0, Math.PI * 2); ctx.fill();
    if (targetMode === "boss") {{
      ctx.fillStyle = dummyShake > 0 ? "#ffe79b" : "#4a3350";
      ctx.fillRect(targetX - 34 + shakeX, targetY - 68, 68, 66);
      ctx.strokeStyle = "#140f1e"; ctx.lineWidth = 3; ctx.strokeRect(targetX - 34 + shakeX, targetY - 68, 68, 66);
      ctx.fillStyle = dummyShake > 0 ? "#ffffff" : "#e36b84";
      ctx.fillRect(targetX - 18 + shakeX, targetY - 46, 12, 10); ctx.fillRect(targetX + 6 + shakeX, targetY - 46, 12, 10);
      ctx.fillStyle = "{acc_hex}"; ctx.fillRect(targetX - 12 + shakeX, targetY - 76, 24, 8);
      ctx.fillStyle = "#f0c8cf"; ctx.font = "bold 11px Malgun Gothic"; ctx.textAlign = "center";
      ctx.fillText("보스 히트박스 (드래그 이동)", targetX + shakeX, targetY - 82);
    }} else {{
      ctx.fillStyle = dummyShake > 0 ? "#ffe79b" : "#6c485c";
      ctx.fillRect(targetX - 12 + shakeX, targetY - 38, 24, 36);
      ctx.strokeStyle = "#161120"; ctx.lineWidth = 2; ctx.strokeRect(targetX - 12 + shakeX, targetY - 38, 24, 36);
      ctx.fillStyle = dummyShake > 0 ? "#ffffff" : "#d96c7c"; ctx.fillRect(targetX - 5 + shakeX, targetY - 26, 10, 10);
      ctx.fillStyle = "#b4c3db"; ctx.font = "10.5px Malgun Gothic"; ctx.textAlign = "center";
      ctx.fillText("허수아비", targetX + shakeX, targetY - 44);
    }}
  }};
  const drawHero = () => {{
    ctx.fillStyle = "rgba(10,14,24,0.52)";
    ctx.beginPath(); ctx.ellipse(HERO_X, HERO_Y, 21, 7, 0, 0, Math.PI * 2); ctx.fill();
    const sh = activeSkill ? cache.skills[activeSkill.slug] : cache.idle;
    drawCharFrame(ctx, sh, sbDir, activeSkill ? activeFrame : idleFrame, HERO_X - 96, HERO_Y - 141, 192);
  }};
  if (targetY < HERO_Y) {{ drawTarget(); drawHero(); }} else {{ drawHero(); drawTarget(); }}
  for (const v of liveVfx) if (v.spec.layer !== "ground") drawVfxSprite(v, 288);
  if (showHitbox) {{
    ctx.fillStyle = "{acc_hex}"; ctx.strokeStyle = "#181222"; ctx.lineWidth = 2;
    ctx.beginPath(); ctx.arc(cp.x, cp.y, 4.5, 0, Math.PI * 2); ctx.fill(); ctx.stroke();
    ctx.fillStyle = "{acc_hex}"; ctx.font = "bold 10px Malgun Gothic"; ctx.textAlign = "center";
    ctx.fillText("★ 최단점", cp.x, cp.y + 15);
  }}
}}

let lastTs = performance.now();
function tick(ts) {{
  const dt = Math.min(0.08, (ts - lastTs) / 1000.0); lastTs = ts;
  if (dummyShake > 0) dummyShake = Math.max(0, dummyShake - dt);
  if (activeSkill) {{
    if (!vfxFiredThisCast && activeSkill.vfx && activeFrame >= activeSkill.vfx.triggerFrame) {{
      vfxFiredThisCast = true; spawnSkillVfx(activeSkill);
    }}
    activeTimer += dt * speed;
    const step = 1.0 / activeSkill.fps;
    if (activeTimer >= step) {{
      activeTimer -= step; activeFrame += 1;
      if (activeFrame === activeSkill.hitFrame && !activeSkill.vfx && !["Q", "Space", "F"].includes(activeSkill.key)) dummyShake = 0.2;
      if (activeFrame >= activeSkill.frameCount) {{ activeSkill = null; activeFrame = 0; }}
    }}
  }} else {{
    idleTimer += dt;
    if (idleTimer >= 1.0 / 6.0) {{ idleTimer -= 1.0 / 6.0; idleFrame = (idleFrame + 1) % 4; }}
  }}
  for (let i = liveVfx.length - 1; i >= 0; i--) {{
    const v = liveVfx[i];
    if (!v.hit) {{
      v.progress += (dt * speed) / v.travelDur;
      const impStart = v.spec.impactStartFrame || 8;
      if (v.progress >= 1.0) {{ v.progress = 1.0; v.hit = true; v.x = v.tx; v.y = v.ty; v.fi = impStart; v.acc = 0; dummyShake = 0.24; }}
      else {{ v.x = v.sx + (v.tx - v.sx) * v.progress; v.y = v.sy + (v.ty - v.sy) * v.progress; v.fi = Math.min(impStart - 1, Math.floor(v.progress * impStart)); }}
    }} else {{
      v.acc += dt * speed;
      const stepV = 1.0 / v.spec.fps;
      while (v.acc >= stepV) {{ v.acc -= stepV; v.fi += 1; if (v.fi >= v.spec.frameCount) {{ liveVfx.splice(i, 1); break; }} }}
    }}
  }}
  for (const z of persistentZones) {{
    z.acc += dt * speed;
    const stepZ = 1.0 / z.spec.fps;
    while (z.acc >= stepZ) {{ z.acc -= stepZ; z.fi = (z.fi + 1) % z.spec.frameCount; }}
  }}
  drawArena();
  if (playAll) {{
    for (const st of vfxCardStates) {{
      st.acc += dt * speed; const step = 1.0 / st.v.fps;
      if (st.acc >= (st.fi === st.v.frameCount - 1 ? step * 2.2 : step)) {{ st.acc = 0; st.fi = (st.fi + 1) % st.v.frameCount; renderVfxCard(st); }}
    }}
    for (const st of cardStates) {{
      st.acc += dt * speed; const step = 1.0 / st.s.fps;
      const hold = (st.fi === st.s.frameCount - 1) ? step * 2.4 : step;
      if (st.acc >= hold) {{ st.acc -= hold; st.fi = (st.fi + 1) % st.s.frameCount; renderCard(st); }}
    }}
  }}
  requestAnimationFrame(tick);
}}
requestAnimationFrame(tick);

function setTargetFromEvent(e) {{
  const r = cv.getBoundingClientRect();
  targetX = Math.max(46, Math.min(394, Math.round((e.clientX - r.left) * (cv.width / r.width))));
  targetY = Math.max(76, Math.min(234, Math.round((e.clientY - r.top) * (cv.height / r.height))));
  faceTarget();
}}
cv.addEventListener("mousedown", e => {{ draggingTarget = true; setTargetFromEvent(e); }});
window.addEventListener("mousemove", e => {{ if (draggingTarget) setTargetFromEvent(e); }});
window.addEventListener("mouseup", () => {{ draggingTarget = false; }});
document.querySelectorAll(".hk").forEach(el => el.onclick = () => pressSlot(el.dataset.slot));
document.querySelectorAll(".tbtn").forEach(btn => btn.onclick = () => {{ targetMode = btn.dataset.t; document.querySelectorAll(".tbtn").forEach(b => b.classList.toggle("active", b === btn)); }});
document.getElementById("btnHitbox").onclick = function() {{ showHitbox = !showHitbox; this.classList.toggle("active", showHitbox); }};
document.getElementById("btnClearZone").onclick = () => {{ persistentZones = []; }};
document.querySelectorAll(".dbtn").forEach(btn => btn.onclick = () => {{ sbDir = btn.dataset.d; document.querySelectorAll(".dbtn").forEach(b => b.classList.toggle("active", b === btn)); }});
document.querySelectorAll(".v2btn").forEach(btn => btn.onclick = () => {{ sel2 = btn.dataset.s; document.getElementById("hk2").textContent = BY_SLUG[sel2].ko; document.querySelectorAll(".v2btn").forEach(b => b.classList.toggle("active", b === btn)); pressSlot("2"); }});
document.querySelectorAll(".v3btn").forEach(btn => btn.onclick = () => {{ sel3 = btn.dataset.s; document.getElementById("hk3").textContent = BY_SLUG[sel3].ko; document.querySelectorAll(".v3btn").forEach(b => b.classList.toggle("active", b === btn)); pressSlot("3"); }});
document.querySelectorAll(".v4btn").forEach(btn => btn.onclick = () => {{ sel4 = btn.dataset.s; document.getElementById("hk4").textContent = BY_SLUG[sel4].ko; document.querySelectorAll(".v4btn").forEach(b => b.classList.toggle("active", b === btn)); pressSlot("4"); }});
document.querySelectorAll(".vfbtn").forEach(btn => btn.onclick = () => {{ selF = btn.dataset.s; document.getElementById("hkF").textContent = BY_SLUG[selF].ko; document.querySelectorAll(".vfbtn").forEach(b => b.classList.toggle("active", b === btn)); pressSlot("F"); }});
document.querySelectorAll(".vrbtn").forEach(btn => btn.onclick = () => {{ selR = btn.dataset.s; document.getElementById("hkR").textContent = BY_SLUG[selR].ko; document.querySelectorAll(".vrbtn").forEach(b => b.classList.toggle("active", b === btn)); pressSlot("R"); }});
document.getElementById("btnPlayAll").onclick = function() {{ playAll = !playAll; this.classList.toggle("active", playAll); this.textContent = playAll ? "▶ 전체 재생" : "⏸ 일시정지"; }};
document.querySelectorAll(".cdbtn").forEach(btn => btn.onclick = () => {{ cardDir = btn.dataset.d; document.querySelectorAll(".cdbtn").forEach(b => b.classList.toggle("active", b === btn)); cardStates.forEach(st => {{ renderCardThumbs(st); renderCard(st); }}); }});
document.querySelectorAll(".spbtn").forEach(btn => btn.onclick = () => {{ speed = parseFloat(btn.dataset.sp); document.querySelectorAll(".spbtn").forEach(b => b.classList.toggle("active", b === btn)); }});
document.querySelectorAll(".bgbtn").forEach(btn => btn.onclick = () => {{
  cardBg = btn.dataset.bg;
  document.querySelectorAll(".bgbtn").forEach(b => b.classList.toggle("active", b === btn));
  cardStates.forEach(st => {{ st.prevBox.style.background = cardBg; st.thumbs.forEach(t => t.el.style.background = cardBg); }});
  vfxCardStates.forEach(st => {{ st.prevBox.style.background = cardBg; st.thumbs.forEach(t => t.el.style.background = cardBg); }});
}});
window.addEventListener("keydown", e => {{
  const k = e.key.toLowerCase();
  if (["1","2","3","4"].includes(k)) pressSlot(k);
  else if (k === "q") pressSlot("Q"); else if (k === "r") pressSlot("R");
  else if (k === "f") pressSlot("F"); else if (k === "v") pressSlot("V");
  else if (e.code === "Space") {{ e.preventDefault(); pressSlot("Space"); }}
  else if (k === "d" || e.key === "ArrowRight") sbDir = sbDir.startsWith("back") ? "back_right" : "front_right";
  else if (k === "a" || e.key === "ArrowLeft")  sbDir = sbDir.startsWith("back") ? "back_left" : "front_left";
  else if (k === "w" || e.key === "ArrowUp")    sbDir = sbDir.endsWith("right") ? "back_right" : "back_left";
  else if (k === "s" || e.key === "ArrowDown")  sbDir = sbDir.endsWith("right") ? "front_right" : "front_left";
  document.querySelectorAll(".dbtn").forEach(b => b.classList.toggle("active", b.dataset.d === sbDir));
}});
</script>
</body>
</html>
"""
    for fn in ("index.html", f"{cfg['html_short']}-skills.html"):
        (out_root / fn).write_text(html, encoding="utf-8")
