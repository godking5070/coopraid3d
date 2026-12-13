"""
Official Production Builder for Stage 1 Boss ("마을 수호 석상" — Village Guardian Statue)
Locked to USER-APPROVED Proposal 4-C ("시안 4-C · 웅장한 대방패·대날개 실루엣 / Grand Sovereign Colossus")
with ENLARGED Hard Gargoyle Boss Scale:
  - Playable Sephiria Heroes : 24x24 (~18px tall)
  - 4-C Normal (01_normal)   : 96x96 native (~61px tall, ~3.4x player height), foot pivot (48, 86)
  - 4-C Hard (02_hard_gargoyle): ENLARGED 128x128 native (~88px tall x ~114px wingspan, ~4.9x player height / 1.44x Normal!),
                                 foot pivot (64, 118) — zero clipping, huge raid-titan transformation jump!
  - Patterns:
      * Normal 6 patterns: 128x128 native, foot pivot (64, 106)
      * Hard   6 patterns: 160x160 native, foot pivot (80, 138) — generous room for giant dual-tier wings & beams!
  - Preserves Proposals-5Styles/ and Proposals-P4-Refinements-5Styles/ completely untouched!
"""
from __future__ import annotations

import base64
import io
import json
import math
import shutil
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw

import build_stage1_5proposals as p5
import build_stage1_official_p4 as p4
import stage1_patterns as pt
import stage1_sprites as sp

REPO_ROOT = Path(__file__).resolve().parents[3]
OUT_ROOT = REPO_ROOT / "Boss-Production" / "Stage1-Guardian-Sephiria"
RAW_DIR = OUT_ROOT / "Proposals-P4-Refinements-5Styles" / "Raw"

NORM_CANVAS = 96
NORM_FX, NORM_FY = 48, 86

HARD_CANVAS = 128
HARD_FX, HARD_FY = 64, 118

NORM_PAT_SIZE = 128
NORM_PAT_FX, NORM_PAT_FY = 64, 106

HARD_PAT_SIZE = 160
HARD_PAT_FX, HARD_PAT_FY = 80, 138

IDLE_FPS = 5.0
WALK_FPS = 6.0


def extract_clean_sprite_any(
    raw_path: Path,
    canvas_size: int,
    foot_x: int,
    foot_y: int,
    target_h: int,
    max_w: int,
    max_colors: int = 32,
) -> Image.Image:
    """Crisp chroma-key extraction + block-median pixel-grid snapping onto arbitrary square canvas."""
    im = Image.open(raw_path).convert("RGB")
    rgb = np.array(im)
    bg = p5.detect_green_bg(rgb)
    fg = p5.keep_main_components(~bg)

    ys, xs = np.where(fg)
    if len(xs) == 0:
        return Image.new("RGBA", (canvas_size, canvas_size), (0, 0, 0, 0))

    y0, y1 = int(ys.min()), int(ys.max()) + 1
    x0, x1 = int(xs.min()), int(xs.max()) + 1
    crop_rgb = rgb[y0:y1, x0:x1].copy()
    crop_fg = fg[y0:y1, x0:x1]

    # Despill green sheen on border pixels
    pad = np.pad(~crop_fg, 1, mode="constant", constant_values=True)
    adj_bg = pad[:-2, 1:-1] | pad[2:, 1:-1] | pad[1:-1, :-2] | pad[1:-1, 2:]
    bd = crop_fg & adj_bg
    if np.any(bd):
        cap = np.maximum(crop_rgb[:, :, 0], crop_rgb[:, :, 2])
        crop_rgb[:, :, 1][bd] = np.minimum(crop_rgb[:, :, 1][bd], cap[bd])

    ch, cw = crop_fg.shape
    scale = target_h / max(ch, 1)
    if cw * scale > max_w:
        scale = max_w / max(cw, 1)
    nw = max(16, int(round(cw * scale)))
    nh = max(16, int(round(ch * scale)))

    out_arr = np.zeros((nh, nw, 4), dtype=np.uint8)
    for ty in range(nh):
        sy0 = int(round(ty * ch / nh))
        sy1 = max(sy0 + 1, int(round((ty + 1) * ch / nh)))
        for tx in range(nw):
            sx0 = int(round(tx * cw / nw))
            sx1 = max(sx0 + 1, int(round((tx + 1) * cw / nw)))
            cell_fg = crop_fg[sy0:sy1, sx0:sx1]
            if float(cell_fg.mean()) >= 0.44:
                cell_rgb = crop_rgb[sy0:sy1, sx0:sx1][cell_fg]
                med = np.median(cell_rgb, axis=0)
                d2 = np.sum((cell_rgb.astype(np.float32) - med) ** 2, axis=1)
                out_arr[ty, tx, :3] = cell_rgb[int(np.argmin(d2))]
                out_arr[ty, tx, 3] = 255

    # Remove 1px isolated speckles
    m = out_arr[:, :, 3] > 0
    pm = np.pad(m, 1, mode="constant", constant_values=False)
    nbr_cnt = pm[:-2, 1:-1].astype(int) + pm[2:, 1:-1].astype(int) + pm[1:-1, :-2].astype(int) + pm[1:-1, 2:].astype(int)
    out_arr[m & (nbr_cnt == 0)] = 0

    # Clean palette quantization (zero dithering)
    fg_m = out_arr[:, :, 3] > 0
    if np.any(fg_m):
        pts = out_arr[:, :, :3][fg_m]
        strip = Image.fromarray(pts.reshape(1, -1, 3), "RGB")
        pal = strip.quantize(colors=max_colors, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
        out_arr[:, :, :3][fg_m] = np.array(pal.convert("RGB")).reshape(-1, 3)

    # Strip any stray green pixel post-quantization
    fg_m = out_arr[:, :, 3] > 0
    rq, gq, bq = out_arr[:, :, 0].astype(np.int16), out_arr[:, :, 1].astype(np.int16), out_arr[:, :, 2].astype(np.int16)
    out_arr[fg_m & ((gq - np.maximum(rq, bq)) > 18) & (gq > 90)] = 0

    canvas = np.zeros((canvas_size, canvas_size, 4), dtype=np.uint8)
    ys2, xs2 = np.where(out_arr[:, :, 3] > 0)
    if len(xs2) == 0:
        return Image.fromarray(canvas, "RGBA")
    sub = out_arr[int(ys2.min()):int(ys2.max()) + 1, int(xs2.min()):int(xs2.max()) + 1]
    sh, sw = sub.shape[:2]
    ox = max(1, min(canvas_size - sw - 1, foot_x - sw // 2))
    oy = max(1, min(canvas_size - sh - 1, foot_y - sh))
    canvas[oy:oy + sh, ox:ox + sw] = sub

    # Subtle 1px outer silhouette polish where exterior edge is bright
    fg_c = canvas[:, :, 3] > 0
    lum = (canvas[:, :, 0].astype(np.float32) + canvas[:, :, 1] + canvas[:, :, 2]) / 3.0
    pc = np.pad(fg_c, 1, mode="constant", constant_values=False)
    nbr_fg = pc[:-2, 1:-1] | pc[2:, 1:-1] | pc[1:-1, :-2] | pc[1:-1, 2:]
    bright_fg = fg_c & (lum > 92.0)
    pb = np.pad(bright_fg, 1, mode="constant", constant_values=False)
    adj_bright = pb[:-2, 1:-1] | pb[2:, 1:-1] | pb[1:-1, :-2] | pb[1:-1, 2:]
    canvas[(~fg_c) & nbr_fg & adj_bright] = p5.SEPH_OUT

    return Image.fromarray(canvas, "RGBA")


from collections import deque

# Pixel-verified per-boss grounded foot corridors (FR & BR; FL & BL mirror automatically!)
# Keeps ONLY actual grounded feet planted in Idle (and ONLY real legs stepping in Walk),
# so arms, fists, claws, maces, shields, swords, scissors, and cloaks at foot height ALL move freely!
BOSS_FOOT_CORRIDORS: dict[tuple[str, bool, str], list[tuple[int, int, int]]] = {
    ("s1_guardian", False, "front_right"): [(29, 42, 4), (56, 71, 4)],
    ("s1_guardian", False, "back_right"):  [(27, 39, 4), (53, 66, 4)],
    ("s1_guardian", True,  "front_right"): [(36, 56, 4), (72, 95, 4)],
    ("s1_guardian", True,  "back_right"):  [(36, 56, 4), (72, 95, 4)],

    ("s2_flora",    False, "front_right"): [(28, 44, 4), (46, 62, 4)],
    ("s2_flora",    False, "back_right"):  [(25, 42, 4), (44, 60, 4)],
    ("s2_flora",    True,  "front_right"): [(18, 34, 10), (35, 53, 4), (56, 70, 11), (74, 93, 8)],
    ("s2_flora",    True,  "back_right"):  [(18, 34, 10), (45, 58, 13), (57, 73, 4), (82, 101, 10)],

    ("s3_campanella", False, "front_right"): [(19, 25, 8), (29, 36, 4), (41, 47, 8), (51, 58, 8), (62, 69, 8)],
    ("s3_campanella", False, "back_right"):  [(19, 25, 8), (29, 36, 4), (41, 48, 8), (52, 58, 4), (62, 69, 8)],
    ("s3_campanella", True,  "front_right"): [(14, 27, 13), (27, 42, 6), (42, 54, 4), (74, 88, 12), (89, 105, 5), (105, 115, 13)],
    ("s3_campanella", True,  "back_right"):  [(16, 29, 12), (29, 44, 6), (44, 56, 4), (72, 86, 10), (88, 104, 5), (104, 114, 12)],

    ("s4_marionette", False, "front_right"): [(38, 46, 4), (51, 60, 4)],
    ("s4_marionette", False, "back_right"):  [(38, 46, 4), (50, 61, 4)],
    ("s4_marionette", True,  "front_right"): [(27, 45, 4), (62, 79, 10)],
    ("s4_marionette", True,  "back_right"):  [(27, 45, 4), (62, 79, 10)],

    ("s5_justitia", False, "front_right"): [(40, 48, 4), (51, 63, 4)],
    ("s5_justitia", False, "back_right"):  [(39, 47, 4), (50, 62, 4)],
    ("s5_justitia", True,  "front_right"): [(27, 47, 4), (70, 89, 4)],
    ("s5_justitia", True,  "back_right"):  [(42, 62, 4), (76, 95, 4)],

    ("s6_alpha",    False, "front_right"): [(24, 38, 4), (49, 62, 4)],
    ("s6_alpha",    False, "back_right"):  [(32, 44, 4), (57, 73, 4)],
    ("s6_alpha",    True,  "front_right"): [(20, 46, 4), (50, 72, 10)],
    ("s6_alpha",    True,  "back_right"):  [(42, 66, 8), (74, 102, 4)],

    ("s6_omega",    False, "front_right"): [(24, 34, 4), (55, 68, 4)],
    ("s6_omega",    False, "back_right"):  [(24, 34, 4), (55, 69, 4)],
    ("s6_omega",    True,  "front_right"): [(17, 34, 4), (75, 93, 4)],
    ("s6_omega",    True,  "back_right"):  [(26, 44, 4), (76, 94, 4)],
}


def _shift_masked(arr: np.ndarray, mask: np.ndarray, dx: int, dy: int) -> np.ndarray:
    h, w = arr.shape[:2]
    out = np.zeros_like(arr)
    ys, xs = np.where(mask & (arr[:, :, 3] > 0))
    if len(ys) == 0:
        return out
    ny = ys + dy
    nx = xs + dx
    ok = (ny >= 0) & (ny < h) & (nx >= 0) & (nx < w)
    out[ny[ok], nx[ok]] = arr[ys[ok], xs[ok]]
    return out


def get_boss_foot_masks(arr: np.ndarray, slug: str | None, is_hard: bool, dir_key: str = "front_right", mode: str = "idle") -> tuple[np.ndarray, list[np.ndarray]]:
    """
    Returns (combined_foot_mask, list_of_per_foot_masks) covering ONLY actual grounded feet/lower-ankles.
    Hanging arms, fists, claws, weapons, shields, scissors, and cloaks at the same height are EXCLUDED
    so they move naturally with the breathing/walking upper body!
    """
    H, W = arr.shape[:2]
    fg = arr[:, :, 3] > 0
    ys_all = np.where(fg)[0]
    if len(ys_all) == 0:
        return np.zeros((H, W), dtype=bool), []

    max_y = int(ys_all.max())
    # Tight ankle/foot height ONLY (NEVER reaches hanging fists, scissors, cloaks, or shields!)
    foot_h = 7 if not is_hard else 10

    # Resolve mirrored corridors automatically for front_left / back_left
    corridors = None
    if slug:
        if dir_key in ("front_right", "back_right"):
            corridors = BOSS_FOOT_CORRIDORS.get((slug, is_hard, dir_key))
        else:
            src_dk = "front_right" if dir_key == "front_left" else "back_right"
            src_c = BOSS_FOOT_CORRIDORS.get((slug, is_hard, src_dk))
            if src_c:
                corridors = [(W - 1 - x1, W - 1 - x0, r) for (x0, x1, r) in reversed(src_c)]

    if corridors is None:
        # Clean automatic fallback: seed ONLY bottom 3px ground-contact clusters with width >= 3px
        g = fg & (np.arange(H)[:, None] >= max_y - 2)
        gx = np.where(g.any(axis=0))[0]
        corridors = []
        if len(gx) > 0:
            s, p = int(gx[0]), int(gx[0])
            for x in gx[1:]:
                if int(x) - p > 2:
                    if p - s + 1 >= 3:
                        corridors.append((max(0, s - 2), min(W - 1, p + 2), 4))
                    s = int(x)
                p = int(x)
            if p - s + 1 >= 3 or not corridors:
                corridors.append((max(0, s - 2), min(W - 1, p + 2), 4))

    total = np.zeros((H, W), dtype=bool)
    comps: list[np.ndarray] = []
    for x0, x1, max_rise in corridors:
        x0c, x1c = max(0, x0), min(W - 1, x1)
        y_off = max(0, max_y - max_rise - 2)
        sub = fg[y_off:max_y + 1, x0c:x1c + 1]
        if not np.any(sub):
            continue
        ys_loc = np.where(sub)[0]
        y_bot = int(ys_loc.max()) + y_off
        if y_bot < max_y - max_rise - 1:
            continue
        top_y = max(0, y_bot - foot_h)
        cm = np.zeros((H, W), dtype=bool)
        q = deque()
        for x in range(x0c, x1c + 1):
            col_ys = np.where(fg[top_y:y_bot + 1, x])[0]
            if len(col_ys) == 0:
                continue
            by = int(col_ys[-1]) + top_y
            if by >= y_bot - 3:
                for y in range(max(top_y, by - 2), by + 1):
                    if fg[y, x] and not cm[y, x]:
                        cm[y, x] = True
                        q.append((y, x))
        while q:
            cy, cx = q.popleft()
            for ny, nx in ((cy - 1, cx), (cy + 1, cx), (cy, cx - 1), (cy, cx + 1)):
                if top_y <= ny <= y_bot and x0c <= nx <= x1c and fg[ny, nx] and not cm[ny, nx]:
                    cm[ny, nx] = True
                    q.append((ny, nx))
        if np.any(cm):
            total |= cm
            comps.append(cm)

    return total, comps


def make_idle_frame_sized(base_im: Image.Image, fi: int, is_hard: bool, foot_y: int, slug: str | None = None, dir_key: str = "front_right") -> Image.Image:
    """
    Foot-anchored Idle 4F:
      - ONLY actual grounded feet stay planted on the ground.
      - Everything else at foot height (hanging arms, fists, claws, weapons, shields, scissors, cloaks)
        moves naturally with the breathing body!
      - Bridges the 1px ankle seam ONLY inside the foot masks on inhale so legs stay seamless.
    """
    arr = np.array(base_im)
    h, w = arr.shape[:2]
    fg = arr[:, :, 3] > 0
    foot_mask, foot_comps = get_boss_foot_masks(arr, slug, is_hard, dir_key, mode="idle")
    moving_mask = fg & (~foot_mask)
    udy = [0, -1, 0, 1][fi]

    out = np.zeros_like(arr)
    # 1) Grounded feet stay rock-solid at (0, 0)
    out[foot_mask] = arr[foot_mask]

    # 2) When upper body rises (udy < 0), bridge ONLY the top ankle row of each foot component by -1px!
    if udy < 0:
        for cm in foot_comps:
            ys = np.where(cm)[0]
            if len(ys) > 0:
                ay = int(ys.min())
                top_row = cm & (np.arange(h)[:, None] == ay)
                br = _shift_masked(arr, top_row, 0, -1)
                out[br[:, :, 3] > 0] = br[br[:, :, 3] > 0]

    # 3) Move entire upper body + ALL arms, fists, claws, weapons, shields, scissors, cloaks!
    moved = _shift_masked(arr, moving_mask, 0, udy)
    out[moved[:, :, 3] > 0] = moved[moved[:, :, 3] > 0]

    # Subtle astral twinkle on frame 1
    if fi == 1:
        y_lo, y_hi = max(0, foot_y - (56 if not is_hard else 78)), max(1, foot_y - (20 if not is_hard else 28))
        x_lo, x_hi = w // 3, (w * 2) // 3
        sub = out[y_lo:y_hi, x_lo:x_hi]
        r, g, b, a = sub[:, :, 0].astype(int), sub[:, :, 1].astype(int), sub[:, :, 2].astype(int), sub[:, :, 3]
        gm = (a > 0) & (r > 210) & (g > 170) & (b < 145)
        ys, xs = np.where(gm)
        if len(xs) > 0:
            out[int(ys[len(ys) // 2]) + y_lo, int(xs[len(xs) // 2]) + x_lo] = (255, 255, 232, 255)

    return Image.fromarray(out, "RGBA")


def make_walk_frame_sized(base_im: Image.Image, fi: int, is_hard: bool, foot_x: int, foot_y: int, slug: str | None = None, dir_key: str = "front_right") -> Image.Image:
    """
    Foot-component Walk 4F:
      - ONLY actual leg/foot components alternate stride (even vs odd feet -> natural bipedal,
        4-leg quadruped, and 6-leg spider gait!).
      - ALL hanging arms, fists, claws, weapons, shields, scissors, and cloaks stay intact with
        the upper body (zero sliced scissors, zero chopped fists, zero sliding shield bottoms!).
    """
    arr = np.array(base_im)
    h, w = arr.shape[:2]
    fg = arr[:, :, 3] > 0
    leg_mask, leg_comps = get_boss_foot_masks(arr, slug, is_hard, dir_key, mode="walk")
    upper_mask = fg & (~leg_mask)

    group_a = np.zeros((h, w), dtype=bool)
    group_b = np.zeros((h, w), dtype=bool)
    for idx, cm in enumerate(leg_comps):
        if idx % 2 == 0:
            group_a |= cm
        else:
            group_b |= cm

    stride = 1 if not is_hard else 2
    if fi == 0:
        a_dx, a_dy, b_dx, b_dy, u_dx, u_dy = stride, 0, -stride, -2, 1, 0
    elif fi == 1:
        a_dx, a_dy, b_dx, b_dy, u_dx, u_dy = 0, -1, 0, -1, 0, -1
    elif fi == 2:
        a_dx, a_dy, b_dx, b_dy, u_dx, u_dy = -stride, -2, stride, 0, -1, 0
    else:
        a_dx, a_dy, b_dx, b_dy, u_dx, u_dy = 0, 0, 0, 0, 0, 1

    out = np.zeros_like(arr)
    # 1) Stepping foot pairs (draw lifted foot over planted foot!)
    la = _shift_masked(arr, group_a, a_dx, a_dy)
    lb = _shift_masked(arr, group_b, b_dx, b_dy)
    if b_dy < a_dy:
        out[la[:, :, 3] > 0] = la[la[:, :, 3] > 0]
        out[lb[:, :, 3] > 0] = lb[lb[:, :, 3] > 0]
    else:
        out[lb[:, :, 3] > 0] = lb[lb[:, :, 3] > 0]
        out[la[:, :, 3] > 0] = la[la[:, :, 3] > 0]

    # 2) Seamless ankle connector strictly inside each individual foot component (zero 1px crack!)
    for idx, cm in enumerate(leg_comps):
        ldx, ldy = (a_dx, a_dy) if (idx % 2 == 0) else (b_dx, b_dy)
        ys = np.where(cm)[0]
        if len(ys) == 0:
            continue
        ky = int(ys.min())
        band = cm & (np.arange(h)[:, None] <= ky + 2)
        mid_dx = int(round(0.5 * (ldx + u_dx)))
        mid_dy = int(round(0.5 * (ldy + u_dy)))
        for bdx, bdy in ((mid_dx, mid_dy), (u_dx, min(ldy, u_dy))):
            br = _shift_masked(arr, band, bdx, bdy)
            out[br[:, :, 3] > 0] = br[br[:, :, 3] > 0]

    # 3) Move intact upper body + ALL arms, fists, claws, weapons, shields, scissors, cloaks!
    up = _shift_masked(arr, upper_mask, u_dx, u_dy)
    out[up[:, :, 3] > 0] = up[up[:, :, 3] > 0]

    if fi in (0, 2, 3):
        dx_p = foot_x - (11 if not is_hard else 16) if fi == 0 else (foot_x + (11 if not is_hard else 16) if fi == 2 else foot_x)
        for ox, oy, col in [(-3, -1, (226, 214, 198, 210)), (-1, -2, (240, 230, 216, 220)), (2, -1, (196, 184, 170, 190))]:
            px, py = dx_p + ox, foot_y + oy
            if 0 <= px < w and 0 <= py < h and out[py, px, 3] == 0:
                out[py, px] = col

    return Image.fromarray(out, "RGBA")


# =============================================================================
# 160x160 HARD TITAN PATTERN RENDERER (supports giant 88px x 114px Hard Boss!)
# =============================================================================

def new_hbuf() -> np.ndarray:
    return np.zeros((HARD_PAT_SIZE, HARD_PAT_SIZE, 4), dtype=np.uint8)


def draw_ring_h(buf: np.ndarray, cx: int, cy: int, rx: int, ry: int, thick: int, col, fill=None):
    H, W = buf.shape[:2]
    for y in range(max(0, cy - ry - 2), min(H, cy + ry + 3)):
        for x in range(max(0, cx - rx - 2), min(W, cx + rx + 3)):
            d = math.sqrt(((x - cx) / max(rx, 1)) ** 2 + ((y - cy) / max(ry, 1)) ** 2)
            inner = max(0.0, 1.0 - thick / max(min(rx, ry), 1))
            if inner <= d <= 1.0:
                pt.put_a(buf, x, y, col)
            elif fill is not None and d < inner:
                pt.put_a(buf, x, y, fill)


def transform_into(arr: np.ndarray, src_fy: int, dst_size: int, dst_fx: int, dst_fy: int, dx: int = 0, dy: int = 0, sx: float = 1.0, sy: float = 1.0, lean: int = 0, rot_deg: float = 0.0, tint_rgb=None, tint_str: float = 0.0) -> np.ndarray:
    src_h, src_w = arr.shape[:2]
    im = Image.fromarray(arr, "RGBA")
    if abs(rot_deg) > 0.5:
        im = im.rotate(rot_deg, resample=Image.Resampling.NEAREST, center=(src_w // 2, src_fy - 16))
    if abs(sx - 1.0) > 0.01 or abs(sy - 1.0) > 0.01:
        nw = max(16, int(round(src_w * sx)))
        nh = max(16, int(round(src_h * sy)))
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
    out_buf = np.zeros((dst_size, dst_size, 4), dtype=np.uint8)
    oh, ow = sa.shape[:2]
    fx = int(round(ow * 0.5))
    fy = int(round(oh * (src_fy / src_h)))
    pt.alpha_over_buf(out_buf, sa, dst_fx - fx + dx, dst_fy - fy + dy)
    return out_buf


def render_4c_hard_pattern(norm_arr96: np.ndarray, hard_arr128: np.ndarray, pattern_id: str) -> list[np.ndarray]:
    FX, FY = HARD_PAT_FX, HARD_PAT_FY
    frames: list[np.ndarray] = []

    if pattern_id == "01_transform_awaken":
        # EPIC SIZE-JUMP TRANSFORMATION: 61px Normal -> Purple-Gold Pillar -> 88px Giant Winged Gargoyle!
        for fi in range(8):
            c = new_hbuf()
            if fi == 0:
                pt.draw_shadow_ell(c, FX, FY + 1, 26, 8)
                pt.alpha_over_buf(c, transform_into(norm_arr96, NORM_FY, HARD_PAT_SIZE, FX, FY, 0, 1, 1.04, 0.96, 0, 0.0, (196, 144, 255), 0.22))
                draw_ring_h(c, FX, FY, 30, 11, 2, pt.VFX_PURP)
            elif fi == 1:
                pt.draw_shadow_ell(c, FX, FY + 1, 30, 9)
                pt.alpha_over_buf(c, transform_into(norm_arr96, NORM_FY, HARD_PAT_SIZE, FX, FY, 0, 2, 1.12, 0.92, 0, 0.0, (238, 198, 255), 0.48))
                draw_ring_h(c, FX, FY, 42, 15, 3, pt.VFX_PURP_L, (140, 82, 224, 72))
                pt.draw_star_burst(c, FX + 2, FY - 34, 18, pt.VFX_WHITE, pt.VFX_PURP_L, pt.VFX_GOLD)
            elif fi == 2:
                pt.draw_shadow_ell(c, FX, FY + 1, 22, 7)
                pt.draw_beam(c, FX, 6, FX, FY, 18, pt.VFX_WHITE, pt.VFX_PURP_L, pt.VFX_PURP)
                pt.alpha_over_buf(c, transform_into(hard_arr128, HARD_FY, HARD_PAT_SIZE, FX, FY, 0, -20, 0.90, 1.10, 0, 0.0, (255, 240, 255), 0.65))
            elif fi == 3:
                pt.draw_shadow_ell(c, FX, FY + 1, 28, 8)
                pt.draw_beam(c, FX, 4, FX, FY, 24, pt.VFX_WHITE, pt.VFX_GOLD_L, pt.VFX_PURP_L)
                pt.alpha_over_buf(c, transform_into(hard_arr128, HARD_FY, HARD_PAT_SIZE, FX, FY, 0, -14, 1.05, 1.04, 0, 0.0, (255, 244, 204), 0.34))
                pt.draw_star_burst(c, FX, FY - 52, 30, pt.VFX_WHITE, pt.VFX_GOLD_L, pt.VFX_PURP_L)
            elif fi == 4:
                pt.draw_shadow_ell(c, FX, FY + 2, 46, 12)
                pt.draw_ground_cracks(c, FX, FY, 48, 8)
                draw_ring_h(c, FX, FY, 58, 20, 5, pt.VFX_GOLD_L, (196, 144, 255, 72))
                pt.alpha_over_buf(c, transform_into(hard_arr128, HARD_FY, HARD_PAT_SIZE, FX, FY, 0, 4, 1.11, 0.89))
                pt.draw_dust_puff(c, FX - 42, FY - 2, 9)
                pt.draw_dust_puff(c, FX + 44, FY - 2, 9)
            elif fi == 5:
                pt.draw_shadow_ell(c, FX, FY + 2, 44, 11)
                pt.draw_ground_cracks(c, FX, FY, 54, 8)
                draw_ring_h(c, FX, FY, 68, 24, 3, pt.VFX_PURP_L)
                pt.alpha_over_buf(c, transform_into(hard_arr128, HARD_FY, HARD_PAT_SIZE, FX, FY, 0, 0, 1.04, 0.97))
                pt.draw_star_burst(c, FX + 2, FY - 46, 16, pt.VFX_WHITE, pt.VFX_PURP_L, pt.VFX_GOLD)
            elif fi == 6:
                pt.draw_shadow_ell(c, FX, FY + 1, 42, 11)
                draw_ring_h(c, FX, FY, 74, 26, 2, pt.VFX_PURP_D)
                pt.alpha_over_buf(c, transform_into(hard_arr128, HARD_FY, HARD_PAT_SIZE, FX, FY, 0, -1, 1.01, 1.01))
            else:
                pt.draw_shadow_ell(c, FX, FY + 1, 42, 11)
                pt.alpha_over_buf(c, transform_into(hard_arr128, HARD_FY, HARD_PAT_SIZE, FX, FY))
            frames.append(c)

    elif pattern_id == "02_gargoyle_clash":
        specs = [
            (-4, -5, 0.95, 1.06, -5,  7.0, "raise"),
            ( 6,  3, 1.09, 0.91,  8, -8.0, "press_hit"),
            ( 7,  4, 1.10, 0.90,  9, -9.0, "hold1"),
            ( 5,  3, 1.07, 0.93,  7, -6.0, "hold2"),
            ( 8,  4, 1.11, 0.89, 10, -10.0, "pulse"),
            ( 2,  0, 1.02, 0.98,  2, -2.0, "release"),
        ]
        for dx, dy, sx, sy, lean, rot, ph in specs:
            c = new_hbuf()
            pt.draw_shadow_ell(c, FX + dx, FY + 2, 44, 11)
            draw_ring_h(c, FX + 22, FY - 1, 34, 14, 3, pt.VFX_CYAN_L if ph in ("press_hit", "pulse") else pt.VFX_CYAN, (78, 188, 246, 58))
            pt.alpha_over_buf(c, transform_into(hard_arr128, HARD_FY, HARD_PAT_SIZE, FX, FY, dx, dy, sx, sy, lean, rot))
            if ph in ("press_hit", "pulse"):
                pt.draw_star_burst(c, FX + 34, FY - 16, 20 if ph == "pulse" else 16, pt.VFX_WHITE, pt.VFX_CYAN_L, pt.VFX_GOLD)
                draw_ring_h(c, FX + 34, FY - 16, 22 if ph == "press_hit" else 32, 12 if ph == "press_hit" else 16, 2, pt.VFX_GOLD_L)
            elif ph in ("hold1", "hold2"):
                pt.draw_star_burst(c, FX + 34, FY - 16, 11 if ph == "hold1" else 14, pt.VFX_WHITE, pt.VFX_CYAN_L, pt.VFX_CYAN)
            elif ph == "release":
                draw_ring_h(c, FX + 14, FY - 2, 66, 24, 4, pt.VFX_GOLD_L)
            frames.append(c)

    elif pattern_id == "03_twisted_sweep":
        specs = [
            (-6, 0, 0.96, 1.04, -7,  8.0, "coil"),
            ( 9, 0, 1.10, 0.94,  9, -9.0, "sweep1"),
            ( 6, 0, 1.05, 0.96,  4, -4.0, "mid"),
            (-7, 0, 1.09, 0.94, -9,  9.0, "sweep2"),
            (-2, 0, 1.03, 0.98, -2,  3.0, "follow"),
            ( 0, 0, 1.00, 1.00,  0,  0.0, "rec"),
        ]
        for dx, dy, sx, sy, lean, rot, ph in specs:
            c = new_hbuf()
            pt.draw_shadow_ell(c, FX + dx, FY + 2, 44, 11)
            pt.alpha_over_buf(c, transform_into(hard_arr128, HARD_FY, HARD_PAT_SIZE, FX, FY, dx, dy, sx, sy, lean, rot))
            if ph == "sweep1":
                pt.draw_arc_smear(c, FX + 10, FY - 34, 66, 26, -145, 45, 8, pt.VFX_WHITE, pt.VFX_PURP_L, pt.VFX_GOLD)
                pt.draw_star_burst(c, FX + 60, FY - 30, 16, pt.VFX_WHITE, pt.VFX_GOLD_L, pt.VFX_PURP_L)
            elif ph == "sweep2":
                pt.draw_arc_smear(c, FX - 6, FY - 34, 66, 26, 135, 320, 8, pt.VFX_WHITE, pt.VFX_GOLD_L, pt.VFX_PURP)
                pt.draw_star_burst(c, FX - 58, FY - 30, 16, pt.VFX_WHITE, pt.VFX_PURP_L, pt.VFX_GOLD)
            elif ph in ("mid", "follow"):
                pt.draw_dust_puff(c, FX + (46 if ph == "mid" else -46), FY - 2, 7)
            frames.append(c)

    elif pattern_id == "04_core_slam_donut":
        specs = [
            (0,   2, 1.05, 0.94,  0,  2.0, "charge1"),
            (0,  -6, 0.94, 1.07, -2,  5.0, "charge2"),
            (0, -14, 0.92, 1.09, -2,  7.0, "apex"),
            (2,   5, 1.12, 0.87,  4, -6.0, "center_hit"),
            (1,   2, 1.07, 0.93,  2, -3.0, "donut1"),
            (0,   1, 1.04, 0.96,  1, -1.0, "donut2"),
            (0,   0, 1.01, 0.99,  0,  0.0, "donut3"),
            (0,   0, 1.00, 1.00,  0,  0.0, "rec"),
        ]
        for dx, dy, sx, sy, lean, rot, ph in specs:
            c = new_hbuf()
            pt.draw_shadow_ell(c, FX + dx, FY + 2, 28 if ph == "apex" else 44, 8 if ph == "apex" else 11)
            if ph == "center_hit":
                draw_ring_h(c, FX, FY - 1, 38, 16, 6, pt.VFX_GOLD_L, (196, 144, 255, 95))
                pt.draw_ground_cracks(c, FX, FY - 1, 36, 8)
            elif ph == "donut1":
                draw_ring_h(c, FX, FY - 1, 58, 22, 8, pt.VFX_PURP_L)
                draw_ring_h(c, FX, FY - 1, 48, 18, 3, pt.VFX_GOLD_L)
            elif ph == "donut2":
                draw_ring_h(c, FX, FY - 1, 72, 27, 9, pt.VFX_GOLD)
                draw_ring_h(c, FX, FY - 1, 60, 23, 4, pt.VFX_PURP_L)
                draw_ring_h(c, FX, FY - 1, 48, 18, 2, pt.VFX_RED_L)
            elif ph == "donut3":
                draw_ring_h(c, FX, FY - 1, 76, 28, 3, pt.VFX_PURP_D)
            tint = (196, 144, 255) if ph in ("charge2", "apex") else None
            pt.alpha_over_buf(c, transform_into(hard_arr128, HARD_FY, HARD_PAT_SIZE, FX, FY, dx, dy, sx, sy, lean, rot, tint, 0.26 if tint else 0.0))
            if ph in ("charge2", "apex"):
                pt.draw_star_burst(c, FX + 4, FY - 48 + dy, 17, pt.VFX_WHITE, pt.VFX_PURP_L, pt.VFX_GOLD)
            elif ph == "center_hit":
                pt.draw_star_burst(c, FX, FY - 6, 24, pt.VFX_WHITE, pt.VFX_GOLD_L, pt.VFX_PURP_L)
                pt.draw_dust_puff(c, FX - 42, FY - 2, 9)
                pt.draw_dust_puff(c, FX + 42, FY - 2, 9)
            frames.append(c)

    elif pattern_id == "05_aerial_dive":
        specs = [
            (-7,   3, 1.07, 0.91, -2,  4.0, "crouch"),
            (-9, -16, 0.94, 1.07, -3,  8.0, "takeoff"),
            (-5, -30, 0.92, 1.07,  2, -4.0, "soar"),
            ( 9, -12, 1.05, 0.96, 10, -11.0, "dive"),
            (14,   4, 1.12, 0.88,  7, -7.0, "crash"),
            ( 6,   0, 1.03, 0.98,  2, -2.0, "rec"),
        ]
        for dx, dy, sx, sy, lean, rot, ph in specs:
            c = new_hbuf()
            sh_r = 20 if ph == "soar" else (30 if ph in ("takeoff", "dive") else 44)
            pt.draw_shadow_ell(c, FX + dx, FY + 2, sh_r, max(5, sh_r // 3))
            if ph == "crash":
                pt.draw_ground_cracks(c, FX + 16, FY, 44, 8)
                draw_ring_h(c, FX + 16, FY, 48, 18, 5, pt.VFX_GOLD_L)
            if ph == "dive":
                pt.draw_beam(c, FX - 24, FY - 78, FX + 22, FY - 14, 11, pt.VFX_WHITE, pt.VFX_GOLD_L, pt.VFX_PURP)
            pt.alpha_over_buf(c, transform_into(hard_arr128, HARD_FY, HARD_PAT_SIZE, FX, FY, dx, dy, sx, sy, lean, rot))
            if ph == "takeoff":
                pt.draw_dust_puff(c, FX - 32, FY - 2, 8)
                pt.draw_dust_puff(c, FX + 16, FY - 2, 8)
            elif ph == "crash":
                pt.draw_star_burst(c, FX + 22, FY - 10, 22, pt.VFX_WHITE, pt.VFX_GOLD_L, pt.VFX_PURP_L)
                pt.draw_dust_puff(c, FX - 12, FY - 2, 9)
                pt.draw_dust_puff(c, FX + 52, FY - 2, 9)
            frames.append(c)

    elif pattern_id == "06_lockdown_shatter":
        specs = [
            (-3,  0, 0.98, 1.02, -2, 3.0, "aim1"),
            (-4, -1, 0.96, 1.04, -3, 5.0, "aim_lock"),
            (-7,  1, 1.07, 0.95, -6, 7.0, "fire1"),
            (-6,  1, 1.05, 0.96, -5, 5.0, "fire2"),
            (-2,  0, 1.02, 0.98, -2, 2.0, "fade"),
            ( 0,  0, 1.00, 1.00,  0, 0.0, "rec"),
        ]
        for dx, dy, sx, sy, lean, rot, ph in specs:
            c = new_hbuf()
            pt.draw_shadow_ell(c, FX + dx, FY + 2, 44, 11)
            tint = (210, 165, 255) if ph in ("aim_lock", "fire1") else None
            pt.alpha_over_buf(c, transform_into(hard_arr128, HARD_FY, HARD_PAT_SIZE, FX, FY, dx, dy, sx, sy, lean, rot, tint, 0.25 if tint else 0.0))
            cx_core = FX + dx + 10
            cy_core = FY - 46 + dy
            if ph == "aim1":
                sp.line_px(c, cx_core, cy_core, HARD_PAT_SIZE - 2, cy_core + 10, pt.VFX_GOLD, thick=1)
                pt.draw_star_burst(c, cx_core, cy_core, 10, pt.VFX_WHITE, pt.VFX_GOLD_L, pt.VFX_PURP_L)
            elif ph == "aim_lock":
                sp.line_px(c, cx_core, cy_core, HARD_PAT_SIZE - 2, cy_core + 10, pt.VFX_GOLD_L, thick=2)
                draw_ring_h(c, cx_core, cy_core, 14, 14, 2, pt.VFX_GOLD_L)
                pt.draw_star_burst(c, cx_core, cy_core, 16, pt.VFX_WHITE, pt.VFX_GOLD_L, pt.VFX_PURP_L)
            elif ph == "fire1":
                pt.draw_beam(c, cx_core, cy_core, HARD_PAT_SIZE - 1, cy_core + 12, 11, pt.VFX_WHITE, pt.VFX_GOLD_L, pt.VFX_PURP)
                pt.draw_star_burst(c, cx_core, cy_core, 20, pt.VFX_WHITE, pt.VFX_GOLD_L, pt.VFX_PURP_L)
            elif ph == "fire2":
                pt.draw_beam(c, cx_core, cy_core, HARD_PAT_SIZE - 1, cy_core + 12, 7, pt.VFX_WHITE, pt.VFX_PURP_L, pt.VFX_PURP_D)
                pt.draw_star_burst(c, cx_core, cy_core, 14, pt.VFX_WHITE, pt.VFX_PURP_L, pt.VFX_GOLD)
            elif ph == "fade":
                pt.draw_beam(c, cx_core, cy_core, HARD_PAT_SIZE - 1, cy_core + 12, 3, pt.VFX_GOLD_L, pt.VFX_PURP_L, pt.VFX_PURP_D)
            frames.append(c)

    return frames


def export_form_4c(form_key: str, folder_name: str, canvas_size: int, fx: int, fy: int, pat_size: int, pat_fx: int, pat_fy: int, base_fr: Image.Image, base_br: Image.Image, norm_fr: np.ndarray, norm_br: np.ndarray, hard_fr: np.ndarray, hard_br: np.ndarray, meta: dict):
    form_dir = OUT_ROOT / folder_name
    # Clean stale subfolders inside this form directory so size upgrade (96->128 / 128->160) leaves zero orphan old files
    if form_dir.exists():
        shutil.rmtree(form_dir)

    nat_dir = form_dir / f"Native-{canvas_size}px"
    idle_dir = form_dir / "Idle-4F"
    idle_fdir = idle_dir / f"Frames-{canvas_size}px"
    walk_dir = form_dir / "Walk-4F"
    walk_fdir = walk_dir / f"Frames-{canvas_size}px"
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
        idle_fs = [make_idle_frame_sized(base_4dir[dk], fi, is_hard=is_hard, foot_y=fy, slug="s1_guardian", dir_key=dk) for fi in range(4)]
        walk_fs = [make_walk_frame_sized(base_4dir[dk], fi, is_hard=is_hard, foot_x=fx, foot_y=fy, slug="s1_guardian", dir_key=dk) for fi in range(4)]
        idle_4dir[dk] = idle_fs
        walk_4dir[dk] = walk_fs
        for fi, im in enumerate(idle_fs):
            im.save(idle_fdir / f"{folder_name}_idle_{dk}_f0{fi}.png")
        for fi, im in enumerate(walk_fs):
            im.save(walk_fdir / f"{folder_name}_walk_{dk}_f0{fi}.png")

    sheet_base = Image.new("RGBA", (canvas_size * 4, canvas_size), (0, 0, 0, 0))
    for i, (dk, _, _) in enumerate(sp.DIRS):
        sheet_base.paste(base_4dir[dk], (i * canvas_size, 0))
    sheet_base.save(nat_dir / f"{folder_name}_4Dir_Sheet.png")

    p4.save_4dir_sheet(idle_4dir, idle_dir / f"{folder_name}_Idle_4F_Sheet.png")
    p4.save_gif(idle_4dir["front_right"], idle_dir / f"{folder_name}_Idle_2x.gif", IDLE_FPS, scale=2)
    p4.save_4dir_sheet(walk_4dir, walk_dir / f"{folder_name}_Walk_4F_Sheet.png")
    p4.save_gif(walk_4dir["front_right"], walk_dir / f"{folder_name}_Walk_2x.gif", WALK_FPS, scale=2)

    pat_specs = pt.NORMAL_PATTERNS if not is_hard else pt.HARD_PATTERNS
    built_patterns = []
    for pspec in pat_specs:
        pid = pspec["id"]
        pdir = pat_root / pid
        pfdir = pdir / f"Frames-{pat_size}px"
        pfdir.mkdir(parents=True, exist_ok=True)
        if not is_hard:
            fr_a = p4.render_p4_normal_pattern(norm_fr, pid)
            br_a = p4.render_p4_normal_pattern(norm_br, pid)
        else:
            fr_a = render_4c_hard_pattern(norm_fr, hard_fr, pid)
            br_a = render_4c_hard_pattern(norm_br, hard_br, pid)
        p4_map = {
            "front_right": [Image.fromarray(a, "RGBA") for a in fr_a],
            "front_left":  [Image.fromarray(a[:, ::-1, :].copy(), "RGBA") for a in fr_a],
            "back_left":   [Image.fromarray(a[:, ::-1, :].copy(), "RGBA") for a in br_a],
            "back_right":  [Image.fromarray(a, "RGBA") for a in br_a],
        }
        for dk, _, _ in sp.DIRS:
            for fi, fim in enumerate(p4_map[dk]):
                fim.save(pfdir / f"{pid}_{dk}_f0{fi}.png")
        p4.save_4dir_sheet(p4_map, pdir / f"{pid}_4Dir_Sheet.png")
        p4.save_gif(p4_map["front_right"], pdir / f"{pid}_FR_2x.gif", pspec["fps"], scale=2, bg=(42, 46, 56, 255))
        built_patterns.append({**pspec, "frameCount": len(p4_map["front_right"]), "frames": p4_map})

    manifest = {
        "bossId": f"stage1_guardian_{form_key}",
        "approvedProposal": "4c_grand_sovereign",
        "stage": 1,
        "form": form_key,
        "ko": meta["ko"],
        "en": meta["en"],
        "subtitle": meta["subtitle"],
        "nativeSize": canvas_size,
        "spriteHeightPx": meta["heightPx"],
        "footPivot": {"x": fx, "y": fy, "unityPivot": [0.5, round((canvas_size - fy) / canvas_size, 4)]},
        "patternCanvasSize": pat_size,
        "patternFootPivot": {"x": pat_fx, "y": pat_fy, "unityPivot": [0.5, round((pat_size - pat_fy) / pat_size, 4)]},
        "directions": [dk for dk, _, _ in sp.DIRS],
        "paletteColors": p5.count_colors(base_fr),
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


def build_master_4dir_sheet_4c(norm: dict, hard: dict):
    """Draw Normal (96px @ 2x = 192px) and Hard (128px @ 2x = 256px) at TRUE 1:1 relative scale!"""
    f_title = p5.load_font(22, bold=True)
    f_sub   = p5.load_font(13, bold=False)
    f_name  = p5.load_font(16, bold=True)
    f_dir   = p5.load_font(12, bold=False)

    W, H = 1320, 680
    img = Image.new("RGBA", (W, H), (20, 24, 30, 255))
    draw = ImageDraw.Draw(img)

    draw.text((22, 16), "ASTELLA · 1스테이지 보스 「마을 수호 석상」 최종 확정 도트 (시안 4-C · 하드 대형화)", fill=(246, 214, 128, 255), font=f_title)
    draw.text((22, 48), "동일 2× 배율 비교 — 노멀 96×96(키 ~61px) vs 하드 거대 가고일 128×128(키 ~88px · 날개폭 ~114px, 1.44배 대형화) | 대각 4방향", fill=(168, 202, 180, 255), font=f_sub)

    # Row 1: Normal (96px -> 2x 192px)
    y0 = 84
    draw.rounded_rectangle([20, y0, W - 20, y0 + 250], radius=12, fill=(30, 36, 44, 255), outline=(232, 190, 88, 255))
    draw.rounded_rectangle([34, y0 + 18, 92, y0 + 42], radius=6, fill=(242, 198, 92, 255))
    draw.text((44, y0 + 20), "4-C", fill=(22, 18, 30, 255), font=f_name)
    draw.text((34, y0 + 54), "노멀 · 중장 거대 석상", fill=(248, 244, 236, 255), font=f_name)
    draw.text((34, y0 + 78), "Normal · 96×96 네이티브", fill=(166, 206, 178, 255), font=f_dir)
    draw.text((34, y0 + 102), f"높이 ~61px (플레이어 3.4배)\n발 피벗 (48, 86) · {norm['manifest']['paletteColors']}색", fill=(192, 206, 218, 255), font=f_dir)
    for ci, (dk, dko, dtag) in enumerate(sp.DIRS):
        sx = 250 + ci * 262
        sy = y0 + 12
        draw.rounded_rectangle([sx, sy, sx + 250, sy + 226], radius=8, fill=(84, 70, 54, 255), outline=(124, 104, 78, 255))
        draw.ellipse([sx + 74, sy + 188, sx + 176, sy + 206], fill=(56, 44, 34, 190))
        sc = norm["base"][dk].resize((192, 192), Image.Resampling.NEAREST)
        img.alpha_composite(sc, (sx + 29, sy + 24))
        draw.text((sx + 10, sy + 6), f"{dko} · {dtag.split()[0]} (2×)", fill=(244, 232, 204, 255), font=f_dir)

    # Row 2: Hard Enlarged (128px -> 2x 256px — TRUE 1:1 relative scale vs Normal!)
    y1 = 350
    draw.rounded_rectangle([20, y1, W - 20, y1 + 310], radius=12, fill=(30, 34, 46, 255), outline=(188, 146, 248, 255))
    draw.rounded_rectangle([34, y1 + 18, 114, y1 + 42], radius=6, fill=(188, 146, 248, 255))
    draw.text((42, y1 + 20), "4-C 대", fill=(22, 18, 30, 255), font=f_name)
    draw.text((34, y1 + 54), "하드 · 쌍날개 거대 타이탄", fill=(248, 244, 236, 255), font=f_name)
    draw.text((34, y1 + 78), "Hard · 128×128 네이티브", fill=(214, 186, 252, 255), font=f_dir)
    draw.text((34, y1 + 102), f"높이 ~88px · 날개폭 ~114px\n(플레이어 4.9배 · 노멀 1.44배!)\n발 피벗 (64, 118) · {hard['manifest']['paletteColors']}색", fill=(196, 206, 224, 255), font=f_dir)
    for ci, (dk, dko, dtag) in enumerate(sp.DIRS):
        sx = 250 + ci * 262
        sy = y1 + 12
        draw.rounded_rectangle([sx, sy, sx + 250, sy + 286], radius=8, fill=(62, 54, 74, 255), outline=(112, 96, 138, 255))
        draw.ellipse([sx + 54, sy + 244, sx + 196, sy + 266], fill=(40, 34, 52, 195))
        sc = hard["base"][dk].resize((256, 256), Image.Resampling.NEAREST)
        img.alpha_composite(sc, (sx - 3, sy + 20))
        draw.text((sx + 10, sy + 6), f"{dko} · {dtag.split()[0]} (2× 동일 배율)", fill=(236, 220, 252, 255), font=f_dir)

    out_p = OUT_ROOT / "Preview-Stage1-All4Dir-Sheet.png"
    img.convert("RGB").save(out_p)
    print("Saved official 4-C master 4-dir sheet:", out_p)


def build_patterns_overview_sheet_4c(norm: dict, hard: dict):
    f_title = p5.load_font(22, bold=True)
    f_sub   = p5.load_font(13, bold=False)
    f_name  = p5.load_font(15, bold=True)
    f_sm    = p5.load_font(11, bold=False)

    cols = 2
    card_w, card_h = 624, 152
    W = 24 + cols * card_w + 16 + 24
    H = 82 + 6 * (card_h + 10) + 20
    img = Image.new("RGBA", (W, H), (20, 24, 30, 255))
    draw = ImageDraw.Draw(img)

    draw.text((24, 16), "ASTELLA · 1스테이지 「마을 수호 석상」 최종 확정(시안 4-C) 패턴 12종 (노멀 128px + 대형 하드 160px)", fill=(246, 214, 128, 255), font=f_title)
    draw.text((24, 48), "노멀 128×128 / 대형 하드 160×160 네이티브 · 대각 4방향 (FR/FL/BL/BR) 시트 & GIF 완비 · ★ 하이라이트 임팩트 프레임", fill=(166, 198, 214, 255), font=f_sub)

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
    print("Saved official 4-C patterns sheet:", out_p)


def build_village_square_diorama_4c(norm: dict, hard: dict, heroes: list[tuple[str, str, list[Image.Image]]]):
    """TRUE 1:1 pixel-density diorama: 24px heroes (~18px) vs 96px 4-C Normal (~61px) vs ENLARGED 128px 4-C Hard (~88px x 114px)!"""
    sw, sh = 304, 148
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
    rng = np.random.default_rng(403)
    for _ in range(320):
        bg[int(rng.integers(0, sh)), int(rng.integers(0, sw))] = GRASS_M

    for y in range(16, sh - 16):
        for x in range(12, sw - 12):
            if (x < 22 or x > sw - 22) and (y < 24 or y > sh - 24):
                continue
            tx = (x + (6 if (y // 8) % 2 else 0)) % 12
            ty = y % 8
            bg[y, x] = PAVE_O if (tx == 0 or ty == 0) else (PAVE_L if (tx <= 2 or ty == 1) else PAVE_M)

    by = 116
    for pcx, pcy, rad_x, rad_y in [(88, by, 32, 11), (208, by, 48, 15)]:
        for yy in range(pcy - rad_y, pcy + rad_y + 1):
            for xx in range(pcx - rad_x, pcx + rad_x + 1):
                d2 = ((xx - pcx) / rad_x) ** 2 + ((yy - pcy) / rad_y) ** 2
                if 0.82 <= d2 <= 1.0:
                    bg[yy, xx] = GOLD_T
                elif d2 < 0.82:
                    bg[yy, xx] = PAVE_D if d2 > 0.56 else PAVE_L

    for fx, fy in [(8, 10), (22, 7), (282, 9), (294, 15), (10, sh - 10), (292, sh - 11), (150, sh - 8)]:
        bg[fy, fx] = GOLD_T
        for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
            if 0 <= fx + dx < sw and 0 <= fy + dy < sh:
                bg[fy + dy, fx + dx] = WHITE_F

    gif_frames = []
    hero_spots = [(24, by + 2), (52, by + 12), (140, by + 10), (280, by + 3)]
    for fi in range(4):
        frame = Image.fromarray(bg.copy(), "RGBA")
        draw = ImageDraw.Draw(frame)
        draw.ellipse([88 - 24, by - 5, 88 + 24, by + 5], fill=(64, 60, 66, 180))
        draw.ellipse([208 - 38, by - 7, 208 + 38, by + 6], fill=(64, 60, 66, 185))

        frame.alpha_composite(norm["idle"]["front_right"][fi], (88 - NORM_FX, by - NORM_FY))
        frame.alpha_composite(hard["idle"]["front_left"][fi], (208 - HARD_FX, by - HARD_FY))

        for idx, (_slug, _dk, hframes) in enumerate(heroes[:4]):
            hx, hy = hero_spots[idx]
            draw.ellipse([hx - 5, hy - 1, hx + 5, hy + 2], fill=(64, 60, 66, 190))
            frame.alpha_composite(hframes[(fi + idx) % 4], (hx - 12, hy - 21))

        gif_frames.append(frame.resize((sw * 3, sh * 3), Image.Resampling.NEAREST).convert("P", palette=Image.Palette.ADAPTIVE, colors=128))

    out_gif = OUT_ROOT / "Preview-Stage1-Boss-vs-Party-Diorama.gif"
    gif_frames[0].save(out_gif, save_all=True, append_images=gif_frames[1:], duration=int(round(1000.0 / IDLE_FPS)), loop=0, optimize=True)
    out_png = OUT_ROOT / "Preview-Stage1-Boss-vs-Party-Diorama.png"
    gif_frames[0].convert("RGB").save(out_png)
    print("Saved official 4-C 1:1 enlarged Hard scale diorama:", out_gif)


def build_html_viewer_4c(norm: dict, hard: dict, heroes: list[tuple[str, str, list[Image.Image]]]):
    def pack_form(fdata: dict):
        m = fdata["manifest"]
        return {
            "ko": m["ko"], "en": m["en"], "subtitle": m["subtitle"],
            "colors": m["paletteColors"], "nativeSize": m["nativeSize"],
            "footY": m["footPivot"]["y"], "patSize": m["patternCanvasSize"], "patFootY": m["patternFootPivot"]["y"],
            "base": {dk: p5.png_b64(fdata["base"][dk]) for dk, _, _ in sp.DIRS},
            "idle": {dk: [p5.png_b64(im) for im in fdata["idle"][dk]] for dk, _, _ in sp.DIRS},
            "walk": {dk: [p5.png_b64(im) for im in fdata["walk"][dk]] for dk, _, _ in sp.DIRS},
            "patterns": [
                {
                    "id": p["id"], "ko": p["ko"], "en": p["en"], "fps": p["fps"],
                    "desc": p["desc"],
                    "fr": [p5.png_b64(im) for im in p["frames"]["front_right"]],
                    "br": [p5.png_b64(im) for im in p["frames"]["back_right"]],
                }
                for p in fdata["patterns"]
            ],
        }

    payload = {
        "dirs": [{"key": dk, "ko": dko, "tag": dtag} for dk, dko, dtag in sp.DIRS],
        "normal": pack_form(norm),
        "hard": pack_form(hard),
        "heroes": [{"slug": slug, "frames": [p5.png_b64(im) for im in hframes]} for slug, _dk, hframes in heroes[:4]],
    }
    data_json = json.dumps(payload, ensure_ascii=False)

    html = f"""<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0, viewport-fit=cover" />
<title>ASTELLA · 1스테이지 보스 「마을 수호 석상」 최종 확정본 (시안 4-C · 대형 하드)</title>
<style>
  * {{ box-sizing: border-box; }}
  body {{
    max-width: 1080px; width: 100%; overflow-x: hidden; margin: 0 auto; padding: 16px 12px 44px;
    background: #161b20; color: #f3efe6;
    font-family: 'Malgun Gothic', 'Apple SD Gothic Neo', sans-serif;
  }}
  h1 {{ margin: 0 0 6px; font-size: 21px; color: #f6d57c; }}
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
  .layout {{ display: grid; grid-template-columns: 1.12fr 1fr; gap: 14px; margin-bottom: 16px; }}
  @media (max-width: 820px) {{ .layout {{ grid-template-columns: minmax(0, 1fr); }} }}
  .panel {{ background: #1f262e; border: 1px solid #3b4a59; border-radius: 12px; padding: 12px; min-width: 0; }}
  .panel-hd {{ display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 6px; margin-bottom: 10px; }}
  .panel-title {{ font-size: 15px; font-weight: 700; color: #f4d684; }}
  .panel-meta {{ font-size: 12px; color: #9eb6c8; }}
  canvas {{ image-rendering: pixelated; image-rendering: crisp-edges; border-radius: 8px; display: block; margin: 0 auto; max-width: 100%; height: auto; }}
  .dir-grid {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 8px; margin-top: 10px; }}
  .dir-cell {{ border-radius: 8px; padding: 6px 4px; text-align: center; cursor: pointer; border: 2px solid transparent; }}
  .dir-cell.selected {{ border-color: #f6d57c; }}
  .dir-cell img {{ image-rendering: pixelated; width: 100%; max-width: 96px; aspect-ratio: 1/1; display: block; margin: 0 auto; }}
  .dir-cell .lbl {{ font-size: 11px; color: #f0e6d2; margin-top: 4px; }}
  .pat-list {{ display: grid; grid-template-columns: 1fr; gap: 6px; }}
  .pat-btn {{ text-align: left; background: #26303a; border: 1px solid #3f5062; border-radius: 8px; padding: 8px 10px; color: #f2eee6; cursor: pointer; }}
  .pat-btn.active {{ border-color: #f6d57c; background: #313b47; }}
  .pat-btn .pname {{ font-size: 13px; font-weight: 700; }}
  .pat-btn .pdesc {{ font-size: 11px; color: #a9bccf; margin-top: 2px; }}
  .strip {{ display: flex; gap: 6px; overflow-x: auto; padding-top: 8px; }}
  .strip .fbox {{ background: #28313c; border: 1px solid #455668; border-radius: 6px; padding: 4px; text-align: center; flex: 0 0 auto; cursor: pointer; }}
  .strip .fbox.cur {{ border-color: #f6d57c; background: #353f4b; }}
  .strip .fbox img {{ image-rendering: pixelated; width: 72px; height: 72px; display: block; }}
  .strip .fbox span {{ font-size: 10px; color: #c4d2e0; }}
</style>
</head>
<body>
  <h1>ASTELLA · 1스테이지 보스 「마을 수호 석상」 최종 확정 (시안 4-C · 대형 하드 가고일)</h1>
  <div class="sub">
    노멀 96×96(키 ~61px · 플레이어 3.4배) · 대형 하드 128×128(키 ~88px · 날개폭 ~114px · 플레이어 4.9배 / 노멀 1.44배) · 대각 4방향 &amp; 패턴 12종
  </div>

  <div class="bar">
    <button class="fbtn active" data-form="normal">🛡 노멀 · 96×96</button>
    <button class="fbtn" data-form="hard">🪽 하드 · 대형 128×128</button>
    <div class="sep"></div>
    <button class="mbtn active" data-mode="idle">🧍 대기 4F</button>
    <button class="mbtn" data-mode="walk">🚶 이동 4F</button>
    <div class="sep"></div>
    <button id="btnPlay" class="active">▶ 재생 중</button>
    <button id="btnStep">⏭ +1F</button>
    <div class="sep"></div>
    <button class="bgbtn active" data-bg="#7a736e">석판</button>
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
      <span class="panel-title">⚔️ 1:1 픽셀 스케일 비교 무대 (24×24 플레이어 vs 4-C 노멀 96px vs 대형 4-C 하드 128px)</span>
      <span class="panel-meta">동일 2× 배율 실제 인게임 크기 체감</span>
    </div>
    <canvas id="scaleCanvas" width="680" height="310"></canvas>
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
  DATA.dirs.forEach(d => {{ getImg(f.base[d.key]); f.idle[d.key].forEach(getImg); f.walk[d.key].forEach(getImg); }});
  f.patterns.forEach(p => {{ p.fr.forEach(getImg); p.br.forEach(getImg); }});
}});
DATA.heroes.forEach(h => h.frames.forEach(getImg));

let state = {{ form: 'normal', mode: 'idle', patIdx: 0, dir: 'front_right', playing: true, bg: '#7a736e', aoe: false, frame: 0, lastTs: 0 }};
const mainCv = document.getElementById('mainCanvas'), mainCtx = mainCv.getContext('2d');
const scaleCv = document.getElementById('scaleCanvas'), scaleCtx = scaleCv.getContext('2d');

function currentFrames() {{
  const f = DATA[state.form];
  if (state.mode === 'idle') return {{ list: f.idle[state.dir], mirror: false, fps: 5, size: f.nativeSize, fy: f.footY, title: `${{f.ko}} · 대기 4F` }};
  if (state.mode === 'walk') return {{ list: f.walk[state.dir], mirror: false, fps: 6, size: f.nativeSize, fy: f.footY, title: `${{f.ko}} · 이동 4F` }};
  const p = f.patterns[state.patIdx];
  const isBack = state.dir === 'back_left' || state.dir === 'back_right';
  const mirror = state.dir === 'front_left' || state.dir === 'back_left';
  return {{ list: isBack ? p.br : p.fr, mirror, fps: p.fps, size: f.patSize, fy: f.patFootY, title: `${{f.ko}} · ${{p.ko}}` }};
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
  document.getElementById('patTitle').textContent = (state.form === 'normal' ? '노멀 (128×128)' : '대형 하드 (160×160)') + ' 시그니처 패턴 6종';
  const pl = document.getElementById('patList');
  pl.innerHTML = '';
  f.patterns.forEach((p, idx) => {{
    const btn = document.createElement('button');
    btn.className = 'pat-btn' + (state.mode === 'pattern' && state.patIdx === idx ? ' active' : '');
    btn.innerHTML = `<div class="pname">${{idx + 1}}. ${{p.ko}} <span style="color:#9eb6c8;font-weight:400;">(${{p.fr.length}}F · ${{p.fps}}fps)</span></div><div class="pdesc">${{p.desc}}</div>`;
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
    box.innerHTML = `<img src="${{src}}" style="${{cur.mirror ? 'transform:scaleX(-1);' : ''}}" /><span>F${{fi}}</span>`;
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
  state.playing = !state.playing; e.target.textContent = state.playing ? '▶ 재생 중' : '⏸ 일시정지';
  e.target.classList.toggle('active', state.playing);
}};
document.getElementById('btnStep').onclick = () => {{
  state.playing = false; document.getElementById('btnPlay').textContent = '⏸ 일시정지';
  document.getElementById('btnPlay').classList.remove('active'); state.frame++; rebuildUI();
}};
document.querySelectorAll('.bgbtn').forEach(b => b.onclick = () => {{
  state.bg = b.dataset.bg;
  document.querySelectorAll('.bgbtn').forEach(x => x.classList.remove('active'));
  b.classList.add('active'); rebuildUI();
}});
document.getElementById('btnAoe').onclick = e => {{ state.aoe = !state.aoe; e.target.classList.toggle('active', state.aoe); }};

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
  const scaleMul = cur.size <= 96 ? 3 : (cur.size <= 128 ? 2.5 : 2.2);
  const drawSize = Math.min(368, Math.round(cur.size * scaleMul));
  const ox = Math.floor((mainCv.width - drawSize) / 2);
  const oy = Math.floor((mainCv.height - drawSize) / 2);
  const footRatio = cur.fy / cur.size;
  if (state.aoe) {{
    mainCtx.fillStyle = 'rgba(225,58,62,0.32)'; mainCtx.strokeStyle = 'rgba(255,118,112,0.9)'; mainCtx.lineWidth = 2;
    mainCtx.beginPath(); mainCtx.ellipse(mainCv.width/2, oy + drawSize*footRatio, drawSize*0.42, drawSize*0.13, 0, 0, Math.PI*2); mainCtx.fill(); mainCtx.stroke();
  }}
  mainCtx.fillStyle = 'rgba(20,16,28,0.30)';
  mainCtx.beginPath(); mainCtx.ellipse(mainCv.width/2, oy + drawSize*footRatio, drawSize*0.26, drawSize*0.06, 0, 0, Math.PI*2); mainCtx.fill();
  const spImg = getImg(cur.list[state.frame % cur.list.length]);
  if (spImg.complete) {{
    mainCtx.save();
    if (cur.mirror) {{ mainCtx.translate(mainCv.width, 0); mainCtx.scale(-1, 1); }}
    mainCtx.drawImage(spImg, ox, oy, drawSize, drawSize);
    mainCtx.restore();
  }}

  if (ts - lastScaleTs >= 200) {{ lastScaleTs = ts; scaleFrame = (scaleFrame + 1) % 4; }}
  scaleCtx.imageSmoothingEnabled = false;
  scaleCtx.fillStyle = '#4a6c42'; scaleCtx.fillRect(0, 0, scaleCv.width, scaleCv.height);
  scaleCtx.fillStyle = '#8b847e'; scaleCtx.fillRect(28, 30, scaleCv.width - 56, scaleCv.height - 64);
  scaleCtx.strokeStyle = '#d8ae52'; scaleCtx.lineWidth = 3; scaleCtx.strokeRect(28, 30, scaleCv.width - 56, scaleCv.height - 64);

  const S = 2, by = 248; // Exact 2x nearest-neighbor for 24px heroes, 96px Normal, and 128px Enlarged Hard!
  const nImg = getImg(DATA.normal.idle.front_right[scaleFrame]);
  const hImg = getImg(DATA.hard.idle.front_left[scaleFrame]);
  scaleCtx.fillStyle = 'rgba(26,20,34,0.34)';
  scaleCtx.beginPath(); scaleCtx.ellipse(205, by, 48, 12, 0, 0, Math.PI*2); scaleCtx.fill();
  scaleCtx.beginPath(); scaleCtx.ellipse(465, by, 76, 16, 0, 0, Math.PI*2); scaleCtx.fill();
  if (nImg.complete) scaleCtx.drawImage(nImg, 205 - 48*S, by - 86*S, 96*S, 96*S);
  if (hImg.complete) scaleCtx.drawImage(hImg, 465 - 64*S, by - 118*S, 128*S, 128*S);

  const hpos = [[74, by+4], [122, by+18], [322, by+14], [612, by+4]];
  DATA.heroes.forEach((h, i) => {{
    const [hx, hy] = hpos[i];
    scaleCtx.fillStyle = 'rgba(26,20,34,0.35)';
    scaleCtx.beginPath(); scaleCtx.ellipse(hx, hy, 12, 4, 0, 0, Math.PI*2); scaleCtx.fill();
    const hi = getImg(h.frames[(scaleFrame + i) % 4]);
    if (hi.complete) scaleCtx.drawImage(hi, hx - 12*S, hy - 21*S, 24*S, 24*S);
  }});
  scaleCtx.fillStyle = '#f6e8c8'; scaleCtx.font = 'bold 12px Malgun Gothic, sans-serif';
  scaleCtx.fillText('4-C 노멀 · 96×96 (키 ~61px)', 124, 294);
  scaleCtx.fillText('4-C 대형 하드 · 128×128 (키 ~88px · 날개폭 ~114px)', 334, 294);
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
    print("Saved official 4-C HTML viewer:", OUT_ROOT / "stage1-guardian-boss.html")


def main():
    n_fr_raw = RAW_DIR / "p4c_normal_raw.png"
    n_br_raw = RAW_DIR / "p4c_normal_back_raw.png"
    h_fr_raw = RAW_DIR / "p4c_hard_raw.png"
    h_br_raw = RAW_DIR / "p4c_hard_back_raw.png"
    for p in (n_fr_raw, n_br_raw, h_fr_raw, h_br_raw):
        if not p.exists():
            raise FileNotFoundError(f"Missing required 4-C raw image: {p}")

    # Extract 4-C Normal (~61px tall inside 96x96) and ENLARGED 4-C Hard (~88px tall x ~114px wingspan inside 128x128!)
    norm_fr_im = extract_clean_sprite_any(n_fr_raw, NORM_CANVAS, NORM_FX, NORM_FY, target_h=61, max_w=90, max_colors=30)
    norm_br_im = extract_clean_sprite_any(n_br_raw, NORM_CANVAS, NORM_FX, NORM_FY, target_h=61, max_w=90, max_colors=30)
    hard_fr_im = extract_clean_sprite_any(h_fr_raw, HARD_CANVAS, HARD_FX, HARD_FY, target_h=88, max_w=118, max_colors=34)
    hard_br_im = extract_clean_sprite_any(h_br_raw, HARD_CANVAS, HARD_FX, HARD_FY, target_h=88, max_w=118, max_colors=34)

    norm_fr_arr = np.array(norm_fr_im)
    norm_br_arr = np.array(norm_br_im)
    hard_fr_arr = np.array(hard_fr_im)
    hard_br_arr = np.array(hard_br_im)

    norm = export_form_4c(
        "normal", "01_normal", NORM_CANVAS, NORM_FX, NORM_FY, NORM_PAT_SIZE, NORM_PAT_FX, NORM_PAT_FY,
        norm_fr_im, norm_br_im, norm_fr_arr, norm_br_arr, hard_fr_arr, hard_br_arr,
        {"ko": "마을 수호 석상 (노멀)", "en": "Village Guardian Statue (Normal)", "subtitle": "시안 4-C 확정 · 중장 거대 석상 (96×96)", "heightPx": 61},
    )
    hard = export_form_4c(
        "hard", "02_hard_gargoyle", HARD_CANVAS, HARD_FX, HARD_FY, HARD_PAT_SIZE, HARD_PAT_FX, HARD_PAT_FY,
        hard_fr_im, hard_br_im, norm_fr_arr, norm_br_arr, hard_fr_arr, hard_br_arr,
        {"ko": "마을 수호 석상 · 하드 (쌍날개 거대 타이탄)", "en": "Village Guardian Statue (Hard Giant Titan)", "subtitle": "시안 4-C 확정 · 40% 변신 대형화 (128×128)", "heightPx": 88},
    )

    heroes = p4.load_reference_heroes_idle()
    build_master_4dir_sheet_4c(norm, hard)
    build_patterns_overview_sheet_4c(norm, hard)
    build_village_square_diorama_4c(norm, hard, heroes)
    build_html_viewer_4c(norm, hard, heroes)

    boss_manifest = {
        "project": "ASTELLA",
        "style": "Sephiria Pixel Art — Final Approved Proposal 4-C (Grand Sovereign Colossus + Enlarged Hard Titan)",
        "approvedProposal": "4c_grand_sovereign",
        "stage": 1,
        "bossKo": "마을 수호 석상",
        "bossEn": "Village Guardian Statue",
        "scaleSummary": {
            "playerHeroHeightPx": 18,
            "normalHeightPx": 61,
            "hardHeightPx": 88,
            "hardWingspanPx": 114,
            "hardVsNormalRatio": 1.44,
        },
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
            "Preview-Stage1-All-Overview-Mobile.png",
        ],
        "viewer": "stage1-guardian-boss.html",
        "unifiedMobileGallery": "보스_리소스_통합갤러리.html",
        "preservedProposals": [
            "Proposals-5Styles/index.html",
            "Proposals-P4-Refinements-5Styles/index.html",
        ],
    }
    (OUT_ROOT / "boss_manifest.json").write_text(json.dumps(boss_manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    print("DONE! Official Proposal 4-C (Enlarged Hard 128x128) Stage 1 Boss package built at:", OUT_ROOT)


if __name__ == "__main__":
    main()
