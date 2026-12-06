"""Shared Classic 16-Bit (80x80) Sprite & Style-3 (6F 7fps) Idle Animation Pipeline
for all 12 Astella Playable Characters.

Locked to approved 01_수호기사 (Aegis) specifications:
  - Native 80x80 RGBA PNG, Filter Mode: Point, Compression: None
  - Boot baseline: boot_bottom = 74 (Unity normalized pivot 0.5, 0.075)
  - Shared per-character 16-bit palette (<= 44 colors, zero dithering)
  - 45°–50° high-angle overhead upright posture across S / E / N / W
  - Approved Style 3 Idle: 6 frames @ 7.0 fps (0, -1, -1, 0, +1, +1 breathing + subtle wind sway, boots locked y=74)
"""
from __future__ import annotations

import json
import hashlib
import shutil
from collections import deque
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

REPO = Path(r"C:\Users\godki\orca\workspaces\Astella\Character-resource")
ROOT = REPO / "Character-Production" / "Playable12-16Bit-Pixel"
AEGIS_APPROVED = REPO / "Character-Production" / "Aegis-16Bit-Pixel" / "Approved-4Dir" / "Native-80px"
AEGIS_IDLE3 = REPO / "Character-Production" / "Aegis-16Bit-Pixel" / "Idle-Animations-5Styles"

NATIVE = 80
BOOT_TARGET = 74
CENTER_X = 39.5

DIRS = [
    ("south", "정면 (S)"),
    ("east", "오른쪽 (E)"),
    ("north", "뒷모습 (N)"),
    ("west", "왼쪽 (W)"),
]

# Approved Style 3 cadence (6F @ 7.0fps — user confirmed "3번이 제일좋네")
STYLE3_FPS = 7.0
STYLE3_FRAMES = [
    {"torso_dy": 0,  "wind": 0, "poise_dy": 0},
    {"torso_dy": -1, "wind": 1, "poise_dy": -1},
    {"torso_dy": -1, "wind": 1, "poise_dy": -1},
    {"torso_dy": 0,  "wind": 0, "poise_dy": 0},
    {"torso_dy": 1,  "wind": 0, "poise_dy": 1},
    {"torso_dy": 1,  "wind": 0, "poise_dy": 0},
]

ROSTER = [
    {"num": "01", "slug": "01_guardian",       "ko": "수호기사",      "en": "Guardian Knight",   "role": "탱커",    "chroma": "green",   "keep_floating": False},
    {"num": "02", "slug": "02_lance_knight",   "ko": "랜스 창기사",   "en": "Lance Knight",      "role": "탱커",    "chroma": "green",   "keep_floating": False},
    {"num": "03", "slug": "03_hammer_knight",  "ko": "성전 망치 기사","en": "Hammer Knight",     "role": "탱커",    "chroma": "green",   "keep_floating": False},
    {"num": "04", "slug": "04_chronomancer",   "ko": "시간술사",      "en": "Chronomancer",      "role": "힐러/지원","chroma": "green",   "keep_floating": True},
    {"num": "05", "slug": "05_bard",           "ko": "음유시인",      "en": "Bard",              "role": "힐러/지원","chroma": "cyan",    "keep_floating": True},
    {"num": "06", "slug": "06_alchemist",      "ko": "연금술사",      "en": "Alchemist",         "role": "힐러/지원","chroma": "magenta", "keep_floating": False},
    {"num": "07", "slug": "07_dual_blade",     "ko": "쌍검 암살자",   "en": "Dual-Blade",        "role": "근접 딜러","chroma": "green",   "keep_floating": True},
    {"num": "08", "slug": "08_dragon_lancer",  "ko": "용창사",        "en": "Dragon Lancer",     "role": "근접 딜러","chroma": "green",   "keep_floating": False},
    {"num": "09", "slug": "09_forest_archer",  "ko": "숲의 궁수",     "en": "Forest Archer",     "role": "원거리",  "chroma": "magenta", "keep_floating": False},
    {"num": "10", "slug": "10_machinist",      "ko": "기공사",        "en": "Machinist",         "role": "원거리",  "chroma": "green",   "keep_floating": False},
    {"num": "11", "slug": "11_nebula_mage",    "ko": "성운술사",      "en": "Nebula Mage",       "role": "캐스터",  "chroma": "green",   "keep_floating": True},
    {"num": "12", "slug": "12_causality_mage", "ko": "인과술사",      "en": "Causality Mage",    "role": "캐스터",  "chroma": "green",   "keep_floating": True},
]


def load_font(size: int, bold: bool = False):
    for p in (
        [r"C:\Windows\Fonts\malgunbd.ttf", r"C:\Windows\Fonts\segoeui.ttf"]
        if bold
        else [r"C:\Windows\Fonts\malgun.ttf", r"C:\Windows\Fonts\segoeui.ttf"]
    ):
        if Path(p).exists():
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def draw_shadow_ellipse(layer: Image.Image, cx: int, cy: int, rx: int, ry: int, opacity: int = 145):
    sh = Image.new("RGBA", layer.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(sh)
    d.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=(6, 10, 22, opacity))
    sh = sh.filter(ImageFilter.GaussianBlur(radius=max(1, rx // 7)))
    layer.alpha_composite(sh)


def detect_chroma_mask(rgb: np.ndarray, chroma: str) -> np.ndarray:
    """Return boolean mask of chroma background pixels (connected to image border + enclosed holes)."""
    h, w, _ = rgb.shape
    r = rgb[:, :, 0].astype(np.float32)
    g = rgb[:, :, 1].astype(np.float32)
    b = rgb[:, :, 2].astype(np.float32)

    # Sample corners for exact background RGB
    corners = np.concatenate([
        rgb[:16, :16].reshape(-1, 3),
        rgb[:16, -16:].reshape(-1, 3),
        rgb[-16:, :16].reshape(-1, 3),
        rgb[-16:, -16:].reshape(-1, 3),
    ], axis=0).astype(np.float32)
    bg_r, bg_g, bg_b = np.median(corners, axis=0)
    dist = np.sqrt((r - bg_r) ** 2 + (g - bg_g) ** 2 + (b - bg_b) ** 2)

    if chroma == "green":
        excess = g - np.maximum(r, b)
        cand = ((excess > 24.0) & (g > 90.0)) | ((dist < 72.0) & (excess > 14.0))
        strict_inner = (excess > 45.0) & (g > 130.0) & (dist < 110.0)
    elif chroma == "magenta":
        excess = np.minimum(r, b) - g
        cand = ((excess > 24.0) & (r > 95.0) & (b > 95.0)) | ((dist < 72.0) & (excess > 14.0))
        strict_inner = (excess > 48.0) & (r > 135.0) & (b > 135.0) & (dist < 110.0)
    elif chroma == "cyan":
        excess = np.minimum(g, b) - r
        cand = ((excess > 24.0) & (g > 95.0) & (b > 95.0)) | ((dist < 72.0) & (excess > 14.0))
        strict_inner = (excess > 48.0) & (g > 135.0) & (b > 135.0) & (dist < 110.0)
    else:
        cand = dist < 55.0
        strict_inner = dist < 35.0

    # Flood-fill from all 4 borders on `cand`
    bg = np.zeros((h, w), dtype=bool)
    q = deque()
    for x in range(w):
        if cand[0, x]:
            bg[0, x] = True
            q.append((0, x))
        if cand[h - 1, x] and not bg[h - 1, x]:
            bg[h - 1, x] = True
            q.append((h - 1, x))
    for y in range(h):
        if cand[y, 0] and not bg[y, 0]:
            bg[y, 0] = True
            q.append((y, 0))
        if cand[y, w - 1] and not bg[y, w - 1]:
            bg[y, w - 1] = True
            q.append((y, w - 1))

    while q:
        cy, cx = q.popleft()
        for dy, dx in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            ny, nx = cy + dy, cx + dx
            if 0 <= ny < h and 0 <= nx < w and not bg[ny, nx] and cand[ny, nx]:
                bg[ny, nx] = True
                q.append((ny, nx))

    # Also remove pure chroma interior holes (e.g. between arm & body, bow & string, harp strings)
    bg = bg | strict_inner

    # Clean 1px chroma fringe adjacent to background
    p = np.pad(bg, 1, mode="constant", constant_values=True)
    adj_bg = p[:-2, 1:-1] | p[2:, 1:-1] | p[1:-1, :-2] | p[1:-1, 2:]
    if chroma == "green":
        fringe = (~bg) & adj_bg & ((g - np.maximum(r, b)) > 14.0) & (g > 85.0)
    elif chroma == "magenta":
        fringe = (~bg) & adj_bg & ((np.minimum(r, b) - g) > 14.0) & (r > 90.0) & (b > 90.0)
    elif chroma == "cyan":
        fringe = (~bg) & adj_bg & ((np.minimum(g, b) - r) > 14.0) & (g > 90.0) & (b > 90.0)
    else:
        fringe = np.zeros_like(bg)
    bg = bg | fringe
    return bg


def extract_80px_sprite(
    raw_path: Path,
    chroma: str = "green",
    target_h: int = 65,
    boot_target: int = BOOT_TARGET,
    keep_floating: bool = False,
    min_floating_px: int = 4,
    manual_scale: float | None = None,
    dx_adjust: int = 0,
    dy_adjust: int = 0,
) -> Image.Image:
    """Extract raw AI pixel art onto crisp 80x80 RGBA grid with exact scale, pivot, and zero chroma bleed.

    Uses robust block-median sampling on the resized logical grid so pixel-art edges stay razor sharp
    without JPEG ringing or semi-transparent mixels.
    """
    im = Image.open(raw_path).convert("RGB")
    rgb = np.asarray(im)
    h, w, _ = rgb.shape
    bg_hi = detect_chroma_mask(rgb, chroma)
    fg_hi = ~bg_hi

    ys, xs = np.where(fg_hi)
    if len(ys) == 0:
        raise ValueError(f"No foreground detected in {raw_path}")

    # Measure core figure bounds (ignore tiny stray specs at hi-res by taking rows with >= 1.5% width)
    row_counts = fg_hi.sum(axis=1)
    core_rows = np.where(row_counts >= max(6, int(w * 0.015)))[0]
    y_top_hi = int(core_rows[0]) if len(core_rows) else int(ys.min())
    y_bot_hi = int(core_rows[-1]) if len(core_rows) else int(ys.max())
    full_top_hi = int(ys.min())
    full_bot_hi = int(ys.max())
    full_left_hi = int(xs.min())
    full_right_hi = int(xs.max())

    # Estimate body height for scale locking to Aegis (65px tall: y=10..74)
    # Use core_rows span so tall narrow lance tips don't shrink the character body!
    core_h = max(1, y_bot_hi - y_top_hi + 1)
    full_h = max(1, full_bot_hi - full_top_hi + 1)
    full_w = max(1, full_right_hi - full_left_hi + 1)

    if manual_scale is not None:
        scale = manual_scale
    else:
        scale = target_h / core_h
        # Ensure entire sprite (including lance/hat/halo/weapons) fits safely inside 78x76 margin
        if full_h * scale > 76:
            scale = 76.0 / full_h
        if full_w * scale > 76:
            scale = min(scale, 76.0 / full_w)

    # Sample each output pixel via median of foreground pixels inside its source cell
    out_w = max(1, int(round(full_w * scale)))
    out_h = max(1, int(round(full_h * scale)))
    cell = 1.0 / scale

    sampled = np.zeros((out_h, out_w, 4), dtype=np.uint8)
    for oy in range(out_h):
        cy = full_top_hi + (oy + 0.5) * cell
        y0 = max(0, int(round(cy - cell * 0.34)))
        y1 = min(h, max(y0 + 1, int(round(cy + cell * 0.34))))
        for ox in range(out_w):
            cx = full_left_hi + (ox + 0.5) * cell
            x0 = max(0, int(round(cx - cell * 0.34)))
            x1 = min(w, max(x0 + 1, int(round(cx + cell * 0.34))))
            sub_fg = fg_hi[y0:y1, x0:x1]
            fg_frac = sub_fg.mean()
            if fg_frac >= 0.45:
                pts = rgb[y0:y1, x0:x1][sub_fg]
                r, g, b = np.median(pts, axis=0)
                # Slight chroma-spill suppression on boundary pixels only
                if fg_frac < 0.92:
                    if chroma == "green" and g > max(r, b) + 6:
                        g = max(r, b) + 2
                    elif chroma == "magenta" and min(r, b) > g + 10:
                        excess = (min(r, b) - g) * 0.45
                        r = max(0, r - excess)
                        b = max(0, b - excess)
                    elif chroma == "cyan" and min(g, b) > r + 10:
                        excess = (min(g, b) - r) * 0.45
                        g = max(0, g - excess)
                        b = max(0, b - excess)
                sampled[oy, ox] = (int(round(r)), int(round(g)), int(round(b)), 255)

    # Despeckle connected components on sampled grid
    fg_s = sampled[:, :, 3] > 0
    vis = np.zeros_like(fg_s)
    comps = []
    for y in range(out_h):
        for x in range(out_w):
            if fg_s[y, x] and not vis[y, x]:
                q = deque([(y, x)])
                vis[y, x] = True
                pts = []
                while q:
                    cy, cx = q.popleft()
                    pts.append((cy, cx))
                    for dy in (-1, 0, 1):
                        for dx in (-1, 0, 1):
                            ny, nx = cy + dy, cx + dx
                            if 0 <= ny < out_h and 0 <= nx < out_w and fg_s[ny, nx] and not vis[ny, nx]:
                                vis[ny, nx] = True
                                q.append((ny, nx))
                comps.append(pts)

    if comps:
        comps.sort(key=len, reverse=True)
        keep = np.zeros_like(fg_s)
        for idx, comp in enumerate(comps):
            if idx == 0 or (keep_floating and len(comp) >= min_floating_px):
                for cy, cx in comp:
                    keep[cy, cx] = True
        sampled[~keep] = (0, 0, 0, 0)

    # Compute center X from upper/middle body (torso + head, rows 15%..70% of core) and boot bottom
    fg_s = sampled[:, :, 3] > 0
    sy, sx = np.where(fg_s)
    # Find boot row in central horizontal band (around median X +/- 14px)
    med_x = float(np.median(sx))
    mid_band = fg_s[:, max(0, int(med_x - 14)) : min(out_w, int(med_x + 15))]
    by, _ = np.where(mid_band)
    cur_boot = int(by.max()) if len(by) else int(sy.max())

    # Center X using median of torso/head rows (avoids side weapons pulling character off-center!)
    core_top_s = max(0, int(round((y_top_hi - full_top_hi) * scale)))
    head_slice = fg_s[core_top_s : min(out_h, core_top_s + 26), :]
    _, hxs = np.where(head_slice)
    if len(hxs):
        cx_s = float(np.median(hxs))
    else:
        cx_s = med_x

    dx = int(round(CENTER_X - cx_s)) + dx_adjust
    dy = (boot_target - cur_boot) + dy_adjust

    # Keep inside 80x80 canvas vertically if top pokes above y=0
    if sy.min() + dy < 1:
        dy = 1 - int(sy.min())

    canvas = np.zeros((NATIVE, NATIVE, 4), dtype=np.uint8)
    for y in range(out_h):
        ny = y + dy
        if 0 <= ny < NATIVE:
            for x in range(out_w):
                nx = x + dx
                if 0 <= nx < NATIVE and sampled[y, x, 3] > 0:
                    canvas[ny, nx] = sampled[y, x]

    return Image.fromarray(canvas, mode="RGBA")


def unify_shared_palette(sprites: list[Image.Image], max_colors: int = 42) -> list[Image.Image]:
    """Snap a character's 4 directional sprites to one unified Classic 16-bit palette (<= 44 colors),
    preserving dark outlines and rare saturated accents (eyes, gold, gems, magic)."""
    fg_pixels = []
    weights = []
    for sp in sprites:
        arr = np.asarray(sp.convert("RGBA"))
        fg = arr[arr[:, :, 3] > 0][:, :3].astype(np.float32)
        fg_pixels.append(fg)
        lum = 0.299 * fg[:, 0] + 0.587 * fg[:, 1] + 0.114 * fg[:, 2]
        sat = fg.max(axis=1) - fg.min(axis=1)
        w = np.ones(len(fg), dtype=np.float32)
        w[sat > 55] = 2.6
        w[lum < 75] = 2.0
        weights.append(w)

    all_rgb = np.concatenate(fg_pixels, axis=0)
    all_w = np.concatenate(weights, axis=0)
    p_scale = np.array([1.2, 1.4, 1.0], dtype=np.float32)
    pts = all_rgb * p_scale

    rng = np.random.default_rng(20261206)
    n = len(pts)
    k = min(max_colors, len(np.unique(all_rgb, axis=0)))
    centers = np.zeros((k, 3), dtype=np.float32)
    centers[0] = pts[int(np.argmin(all_rgb.sum(axis=1)))]
    d2 = np.sum((pts - centers[0]) ** 2, axis=1)
    for ci in range(1, k):
        probs = d2 * all_w
        s = probs.sum()
        if s <= 0:
            centers[ci] = pts[rng.integers(0, n)]
        else:
            centers[ci] = pts[int(np.argmax(probs))] if ci < 8 else pts[rng.choice(n, p=probs / s)]
        new_d2 = np.sum((pts - centers[ci]) ** 2, axis=1)
        d2 = np.minimum(d2, new_d2)

    for _ in range(18):
        dists = np.sum((pts[:, None, :] - centers[None, :, :]) ** 2, axis=2)
        labels = np.argmin(dists, axis=1)
        for ci in range(k):
            mask = labels == ci
            if np.any(mask):
                cw = all_w[mask][:, None]
                centers[ci] = (pts[mask] * cw).sum(axis=0) / cw.sum()

    palette_rgb = np.clip(np.round(centers / p_scale), 0, 255).astype(np.uint8)
    palette_p = palette_rgb.astype(np.float32) * p_scale

    quantized = []
    for sp in sprites:
        arr = np.asarray(sp.convert("RGBA")).copy()
        fg_mask = arr[:, :, 3] > 0
        if np.any(fg_mask):
            pix = arr[fg_mask][:, :3].astype(np.float32) * p_scale
            dists = np.sum((pix[:, None, :] - palette_p[None, :, :]) ** 2, axis=2)
            idx = np.argmin(dists, axis=1)
            arr[fg_mask, :3] = palette_rgb[idx]
            arr[fg_mask, 3] = 255
        quantized.append(Image.fromarray(arr, mode="RGBA"))
    return quantized


def _detect_boot_split_row(base: np.ndarray) -> int:
    """Find a clean anchor row right above the boots/lower-hem (typically y=63..66)."""
    fg = base[:, :, 3] > 0
    by, _ = np.where(fg[:, 24:56])
    boot_y = int(by.max()) if len(by) else 74
    # Stay 8-10px above boot sole (inside solid lower skirt/legs)
    return max(58, min(66, boot_y - 9))


def render_style3_frame(base: np.ndarray, direction: str, spec: dict, keep_floating: bool = False, slug: str = "") -> Image.Image:
    """Render one Style-3 ('전투 경계 호흡' 6F 7fps) frame for ANY character.

    Preserves 100% of original palette & detail, locks boots strictly on boot_y (y=74),
    lifts upper torso -1px cleanly on inhale (bridging seam row seamlessly), settles +1px on exhale,
    and keeps full lower hem / grounded weapons continuous with ZERO vertical seam tears.
    """
    torso_dy = spec["torso_dy"]
    wind = spec["wind"]

    if torso_dy == 0 and wind == 0:
        return Image.fromarray(base.copy(), mode="RGBA")

    split_y = _detect_boot_split_row(base)

    # For Hammer Knight, keep grounded warhammer head (y>=57) + boots rock-solid planted on ground!
    if slug == "03_hammer_knight":
        split_y = 57
        full_width_anchor = True
    elif slug in ("04_chronomancer", "05_bard", "06_alchemist", "11_nebula_mage", "12_causality_mage"):
        # Wide 3D bell-dome skirts: anchor full lower hem continuously so skirt never steps 1px!
        full_width_anchor = True
    else:
        full_width_anchor = False

    if full_width_anchor:
        boot_col_mask = np.ones(NATIVE, dtype=bool)
    elif direction in ("east", "west"):
        boot_col_mask = np.zeros(NATIVE, dtype=bool)
        boot_col_mask[30:50] = True
    else:
        boot_col_mask = np.zeros(NATIVE, dtype=bool)
        boot_col_mask[25:55] = True

    out = np.zeros_like(base)
    if torso_dy > 0:
        # Exhale (+1px): keep grounded lower anchor fixed, drop upper torso +1px smoothly over lower skirt/anchor
        out[split_y:, boot_col_mask] = base[split_y:, boot_col_mask]
        for y in range(NATIVE - 1):
            for x in range(NATIVE):
                if (y < split_y) or (not boot_col_mask[x]):
                    if base[y, x, 3] > 0:
                        out[y + 1, x] = base[y, x]
    elif torso_dy < 0:
        # Inhale (-1px): keep grounded lower anchor fixed, bridge seam row split_y-1 cleanly, lift upper torso -1px
        out[split_y:, boot_col_mask] = base[split_y:, boot_col_mask]
        out[split_y - 1, boot_col_mask] = base[split_y, boot_col_mask]
        for y in range(1, NATIVE):
            for x in range(NATIVE):
                if (y < split_y) or (not boot_col_mask[x]):
                    if base[y, x, 3] > 0:
                        out[y - 1, x] = base[y, x]
    else:
        out = base.copy()

    # Subtle 1px outer hair/cape wind flutter on inhale (zero vertical tears!)
    if wind > 0:
        src = out.copy()
        fg2 = src[:, :, 3] > 0
        # Only sway outermost 2px of long hair/cape in mid-band (y=36..56) so face/head stays rock solid
        y0, y1 = 36, 56
        if direction in ("south", "north"):
            # Gentle rightward 1px tip flutter on rightmost 2 opaque pixels of rows y0..y1
            for y in range(y0, y1):
                xs = np.where(fg2[y])[0]
                if len(xs) >= 18:
                    rx = int(xs[-1])
                    if rx + 1 < NATIVE and rx >= 48:
                        out[y, rx + 1] = src[y, rx]
        elif direction == "east":
            # Back hair/cape on left edge flutters -1px left
            for y in range(y0, y1):
                xs = np.where(fg2[y])[0]
                if len(xs) >= 12:
                    lx = int(xs[0])
                    if lx - 1 >= 0 and lx <= 33:
                        out[y, lx - 1] = src[y, lx]
        elif direction == "west":
            # Back hair/cape on right edge flutters +1px right
            for y in range(y0, y1):
                xs = np.where(fg2[y])[0]
                if len(xs) >= 12:
                    rx = int(xs[-1])
                    if rx + 1 < NATIVE and rx >= 46:
                        out[y, rx + 1] = src[y, rx]

    return Image.fromarray(out, mode="RGBA")


WALK_FPS = 9.0


def render_walk_frame(
    base_arr: np.ndarray,
    direction: str,
    frame_idx: int,
    slug: str = "",
) -> Image.Image:
    """
    Generate a crisp classic 16-bit 6-frame (9.0fps) 80x80 walk cycle frame:
      F0: Step A peak (stride open, body bob -1, hair/cape trailing)
      F1: Step A contact/push (body neutral 0)
      F2: Passing A (feet passing, weight settle +1)
      F3: Step B peak (opposite stride open, body bob -1, hair/cape trailing)
      F4: Step B contact/push (body neutral 0)
      F5: Passing B (feet passing, weight settle +1)
    """
    h, w, _ = base_arr.shape
    src = base_arr.copy()
    fg = src[:, :, 3] > 0
    out = np.zeros_like(src)

    # Vertical bob & subtle sway per frame
    bobs = [-1, 0, 1, -1, 0, 1]
    body_dy = bobs[frame_idx]

    if direction in ("south", "north"):
        # Alternating left/right boot lifts + subtle skirt sway + upper body bob
        # (left_dy, right_dy, skirt_dx, upper_dx)
        specs = [
            (-2,  0, -1,  0),  # F0: left boot lifted, right planted
            (-1,  0,  0,  0),  # F1: left descending
            ( 0,  0,  0,  0),  # F2: passing neutral (body +1 settle)
            ( 0, -2,  1,  0),  # F3: right boot lifted, left planted
            ( 0, -1,  0,  0),  # F4: right descending
            ( 0,  0,  0,  0),  # F5: passing neutral (body +1 settle)
        ]
        l_dy, r_dy, sk_dx, u_dx = specs[frame_idx]

        # 1. Determine boot split y (y >= 66 = boots, y 54..65 = lower skirt/legs, y < 54 = torso+head)
        leg_y = 66
        skirt_y = 54
        # Keep hammer knight's warhammer solid & lifted cleanly with her body while walking
        hammer_side_x = 27 if direction == "south" else 53

        # Layer A: Boots (y >= leg_y)
        for y in range(leg_y, h):
            for x in range(w):
                if not fg[y, x]:
                    continue
                if slug == "03_hammer_knight" and (
                    (direction == "south" and x < hammer_side_x)
                    or (direction == "north" and x > hammer_side_x)
                ):
                    # Hammer moves cleanly with her right arm/body bob!
                    ny = y + body_dy
                    if 0 <= ny < h:
                        out[ny, x] = src[y, x]
                    continue
                dy = l_dy if x < 40 else r_dy
                ny = y + dy
                if 0 <= ny < h:
                    out[ny, x] = src[y, x]

        # Layer B: Skirt / lower coat (skirt_y <= y < leg_y)
        for y in range(skirt_y, leg_y):
            for x in range(w):
                if not fg[y, x]:
                    continue
                if slug == "03_hammer_knight" and (
                    (direction == "south" and x < hammer_side_x)
                    or (direction == "north" and x > hammer_side_x)
                ):
                    ny = y + body_dy
                    if 0 <= ny < h:
                        out[ny, x] = src[y, x]
                    continue
                ny = y + (body_dy if body_dy < 0 else 0)
                nx = x + sk_dx
                if 0 <= ny < h and 0 <= nx < w:
                    out[ny, nx] = src[y, x]

        # Layer C: Upper body + head (y < skirt_y) — cleanly overlaps skirt collar so zero gap!
        for y in range(0, skirt_y + 1):
            for x in range(w):
                if not fg[y, x]:
                    continue
                ny = y + body_dy
                nx = x + u_dx
                if 0 <= ny < h and 0 <= nx < w:
                    out[ny, nx] = src[y, x]

        # Subtle trailing hair flutter at stride peaks (F0, F3)
        if frame_idx in (0, 3):
            fg2 = out[:, :, 3] > 0
            for y in range(36, 56):
                xs = np.where(fg2[y])[0]
                if len(xs) >= 18:
                    lx, rx = int(xs[0]), int(xs[-1])
                    if frame_idx == 0 and lx - 1 >= 0:
                        out[y, lx - 1] = out[y, lx]
                    elif frame_idx == 3 and rx + 1 < w:
                        out[y, rx + 1] = out[y, rx]

    else:
        # EAST / WEST: Classic crisp 2-boot scissor stride beneath compact skirt!
        sign = 1 if direction == "east" else -1
        # (near_dx, near_dy, far_dx, far_dy, skirt_dx, trail_px)
        side_specs = [
            ( 2,  0, -2, -1,  1, 1),  # F0: near forward, far lifted back
            ( 1,  0, -1,  0,  0, 0),  # F1: stride closing
            ( 0,  0,  0,  0,  0, 0),  # F2: passing neutral (body +1)
            (-2, -1,  2,  0, -1, 1),  # F3: far forward, near lifted back
            (-1,  0,  1,  0,  0, 0),  # F4: stride closing
            ( 0,  0,  0,  0,  0, 0),  # F5: passing neutral (body +1)
        ]
        n_dx, n_dy, f_dx, f_dy, sk_dx, trail = side_specs[frame_idx]
        n_dx *= sign
        f_dx *= sign
        sk_dx *= sign

        boot_y0 = 67
        skirt_y0 = 54

        # Extract boot silhouette strictly in central boot column (x=28..52) so hammers/swords aren't duplicated
        boot_mask = np.zeros((h, w), dtype=bool)
        boot_mask[boot_y0:h, 28:52] = fg[boot_y0:h, 28:52]

        # Layer 1: Far (back) boot — softly shaded (0.80x) for unmistakable depth separation!
        if f_dx != 0 or f_dy != 0:
            for y in range(boot_y0, h):
                for x in range(28, 52):
                    if not boot_mask[y, x]:
                        continue
                    nx, ny = x + f_dx, y + f_dy
                    if 0 <= nx < w and 0 <= ny < h:
                        r, g, b, a = src[y, x]
                        out[ny, nx] = (int(r * 0.80), int(g * 0.80), int(b * 0.84), int(a))

        # Layer 2: Near (front) boot
        for y in range(boot_y0, h):
            for x in range(28, 52):
                if not boot_mask[y, x]:
                    continue
                nx, ny = x + n_dx, y + n_dy
                if 0 <= nx < w and 0 <= ny < h:
                    out[ny, nx] = src[y, x]

        # Layer 3: Non-boot lower props (e.g. hammer head, sword tip, lance butt) move cleanly with body bob
        for y in range(boot_y0, h):
            for x in range(w):
                if fg[y, x] and not boot_mask[y, x]:
                    ny = y + body_dy
                    if 0 <= ny < h:
                        out[ny, x] = src[y, x]

        # Layer 4: Skirt / lower body (skirt_y0 .. boot_y0)
        for y in range(skirt_y0, boot_y0 + 1):
            for x in range(w):
                if not fg[y, x]:
                    continue
                ny = y + (body_dy if body_dy < 0 else 0)
                nx = x + (sk_dx if 26 <= x <= 54 else 0)
                if 0 <= ny < h and 0 <= nx < w:
                    out[ny, nx] = src[y, x]

        # Layer 5: Upper body, arms, weapon & head (y < skirt_y0 + 1)
        for y in range(0, skirt_y0 + 1):
            for x in range(w):
                if not fg[y, x]:
                    continue
                ny = y + body_dy
                if 0 <= ny < h:
                    out[ny, x] = src[y, x]

        # Trailing back hair / cape flutter opposite movement direction on stride peaks (F0, F3)
        if trail:
            fg2 = out[:, :, 3] > 0
            for y in range(34, 62):
                xs = np.where(fg2[y])[0]
                if len(xs) >= 12:
                    if direction == "east":
                        lx = int(xs[0])
                        if lx - 1 >= 0 and lx <= 34:
                            out[y, lx - 1] = out[y, lx]
                    else:
                        rx = int(xs[-1])
                        if rx + 1 < w and rx >= 45:
                            out[y, rx + 1] = out[y, rx]

    return Image.fromarray(out, mode="RGBA")


def build_character_package(char_meta: dict, sprites_by_dir: dict[str, Image.Image], use_aegis_exact_idle: bool = False) -> dict:
    """Save 4-dir base sprites (unified <=42-color palette), Style-3 6F 7fps idle sheets/frames/GIF, and audit report."""
    slug = char_meta["slug"]
    cdir = ROOT / slug
    nat_dir = cdir / "Native-80px"
    idle_dir = cdir / "Idle-Style3-6F"
    frames_dir = idle_dir / "Frames-80px"
    nat_dir.mkdir(parents=True, exist_ok=True)
    frames_dir.mkdir(parents=True, exist_ok=True)

    ordered = [sprites_by_dir[dk] for dk, _ in DIRS]
    if not use_aegis_exact_idle:
        ordered = unify_shared_palette(ordered, max_colors=42)

    # Save 4 base sprites + 320x80 4-dir sheet
    sheet4 = Image.new("RGBA", (NATIVE * 4, NATIVE), (0, 0, 0, 0))
    base_arrs = {}
    metrics = {}
    all_colors = set()

    for idx, ((dk, _), sp) in enumerate(zip(DIRS, ordered)):
        p = nat_dir / f"{slug}_{dk}.png"
        sp.save(p, format="PNG")
        sheet4.alpha_composite(sp, (idx * NATIVE, 0))
        arr = np.asarray(sp)
        base_arrs[dk] = arr
        fg = arr[:, :, 3] > 0
        ys, xs = np.where(fg)
        by, _ = np.where(fg[:, 24:56])
        boot_y = int(by.max()) if len(by) else int(ys.max())
        cols = np.unique(arr[fg][:, :3], axis=0)
        for c in cols:
            all_colors.add(tuple(int(v) for v in c))
        metrics[dk] = {
            "px": int(fg.sum()),
            "colors": int(len(cols)),
            "top": int(ys.min()),
            "boot_y": boot_y,
            "w": int(xs.max() - xs.min() + 1),
            "h": int(ys.max() - ys.min() + 1),
        }

    sheet4.save(nat_dir / f"{slug}_4Dir_Sheet.png", format="PNG")

    # Build Style-3 6F 7fps Unity 4-row sheet (480x320) + per-frame PNGs + 2x animated GIF
    n_f = len(STYLE3_FRAMES)
    idle_sheet = Image.new("RGBA", (NATIVE * n_f, NATIVE * 4), (0, 0, 0, 0))
    all_frames = {}

    for row_i, (dk, _) in enumerate(DIRS):
        d_imgs = []
        for fi, fspec in enumerate(STYLE3_FRAMES):
            if use_aegis_exact_idle:
                src_f = AEGIS_IDLE3 / "Frames-80px" / "03_paladin_guard_6f" / f"Aegis_16Bit_Idle_03_paladin_guard_6f_{dk}_f{fi:02d}.png"
                fimg = Image.open(src_f).convert("RGBA")
            else:
                fimg = render_style3_frame(base_arrs[dk], dk, fspec, keep_floating=char_meta["keep_floating"], slug=slug)
            fp = frames_dir / f"{slug}_idle3_{dk}_f{fi:02d}.png"
            fimg.save(fp, format="PNG")
            idle_sheet.alpha_composite(fimg, (fi * NATIVE, row_i * NATIVE))
            d_imgs.append(fimg)
        all_frames[dk] = d_imgs

    idle_sheet_path = idle_dir / f"{slug}_Idle_Style3_6F_Sheet.png"
    idle_sheet.save(idle_sheet_path, format="PNG")

    # 2x 4-dir animated GIF
    gif_frames = []
    for fi in range(n_f):
        strip = Image.new("RGBA", (160 * 4, 176), (20, 25, 40, 255))
        for ci, (dk, _) in enumerate(DIRS):
            draw_shadow_ellipse(strip, 80 + ci * 160, 152, 30, 8, opacity=145)
            strip.alpha_composite(all_frames[dk][fi].resize((160, 160), Image.Resampling.NEAREST), (ci * 160, 4))
        gif_frames.append(strip.convert("P", palette=Image.Palette.ADAPTIVE, colors=96))
    gif_path = idle_dir / f"{slug}_Idle_Style3_2x.gif"
    gif_frames[0].save(
        gif_path,
        save_all=True,
        append_images=gif_frames[1:],
        duration=int(round(1000 / STYLE3_FPS)),
        loop=0,
        optimize=True,
    )

    # Build Walk 6F 9.0fps Unity 4-row sheet (480x320) + per-frame PNGs + 2x animated GIF
    walk_dir = cdir / "Walk-6F"
    wframes_dir = walk_dir / "Frames-80px"
    wframes_dir.mkdir(parents=True, exist_ok=True)
    walk_sheet = Image.new("RGBA", (NATIVE * 6, NATIVE * 4), (0, 0, 0, 0))
    all_walk_frames = {}

    for row_i, (dk, _) in enumerate(DIRS):
        w_imgs = []
        for fi in range(6):
            wfimg = render_walk_frame(base_arrs[dk], dk, fi, slug=slug)
            wfimg.save(wframes_dir / f"{slug}_walk_{dk}_f{fi:02d}.png", format="PNG")
            walk_sheet.alpha_composite(wfimg, (fi * NATIVE, row_i * NATIVE))
            w_imgs.append(wfimg)
        all_walk_frames[dk] = w_imgs

    walk_sheet.save(walk_dir / f"{slug}_Walk_6F_Sheet.png", format="PNG")

    wgif_frames = []
    for fi in range(6):
        strip = Image.new("RGBA", (160 * 4, 176), (20, 25, 40, 255))
        for ci, (dk, _) in enumerate(DIRS):
            draw_shadow_ellipse(strip, 80 + ci * 160, 152, 30, 8, opacity=145)
            strip.alpha_composite(all_walk_frames[dk][fi].resize((160, 160), Image.Resampling.NEAREST), (ci * 160, 4))
        wgif_frames.append(strip.convert("P", palette=Image.Palette.ADAPTIVE, colors=96))
    wgif_path = walk_dir / f"{slug}_Walk_2x.gif"
    wgif_frames[0].save(
        wgif_path,
        save_all=True,
        append_images=wgif_frames[1:],
        duration=int(round(1000 / WALK_FPS)),
        loop=0,
        optimize=True,
    )

    info = {
        "num": char_meta["num"],
        "slug": slug,
        "ko": char_meta["ko"],
        "en": char_meta["en"],
        "role": char_meta["role"],
        "sharedColors": len(all_colors),
        "metrics": metrics,
        "idleFps": STYLE3_FPS,
        "idleFrameCount": n_f,
        "walkFps": WALK_FPS,
        "walkFrameCount": 6,
        "sheet4Dir": f"{slug}/Native-80px/{slug}_4Dir_Sheet.png",
        "idleSheet": f"{slug}/Idle-Style3-6F/{slug}_Idle_Style3_6F_Sheet.png",
        "idleGif2x": f"{slug}/Idle-Style3-6F/{slug}_Idle_Style3_2x.gif",
        "walkSheet": f"{slug}/Walk-6F/{slug}_Walk_6F_Sheet.png",
        "walkGif2x": f"{slug}/Walk-6F/{slug}_Walk_2x.gif",
    }
    (cdir / "manifest.json").write_text(json.dumps(info, ensure_ascii=False, indent=2), encoding="utf-8")
    return info


FACE_EYE_SPECS = {
    # Full Aegis face + symmetrical eyes (exact 01_guardian pixel grammar)
    "02_lance_knight": {
        "full_face": True,
        "pal": {
            "I": (27, 24, 39, 255),      # dark indigo lash
            "M": (44, 68, 126, 255),     # deep cerulean upper iris
            "P": (78, 132, 206, 255),    # bright sapphire mid iris
            "Q": (88, 144, 214, 255),    # vivid sky-blue lower iris
            "R": (118, 174, 232, 255),   # luminous lower highlight
            "J": (210, 210, 224, 255),   # soft sclera
            "O": (244, 244, 240, 255),   # crisp catchlight
            "D": (250, 213, 186, 255),   # Aegis luminous peach skin
            "S": (236, 172, 154, 255),   # soft rosy cheek blush
            "B": (217, 155, 134, 255),   # dainty mouth / chin shade
        },
        "south": (33, 35),               # left-eye origin (lx0, ey0); right eye = lx0 + 10
        "south_gap": 10,
        "east": (44, 33),                # 3x4 side eye origin (ex0, ey0)
        "west": (32, 31),                # 3x4 mirrored side eye origin (matches 02 west socket!)
        "west_clear": (31, 31, 36, 36),  # clear old sleepy eye pixels cleanly
    },
    "03_hammer_knight": {
        "full_face": True,
        "pal": {
            "I": (27, 24, 39, 255),      # dark indigo lash (Aegis exact)
            "M": (48, 66, 118, 255),     # deep royal-blue upper iris
            "P": (86, 132, 202, 255),    # bright royal-blue mid iris
            "Q": (94, 140, 208, 255),    # bright blue lower iris
            "R": (118, 166, 224, 255),   # luminous lower highlight
            "J": (205, 204, 218, 255),   # soft sclera
            "O": (242, 242, 238, 255),   # crisp catchlight
            "D": (250, 213, 186, 255),   # Aegis luminous peach skin
            "S": (234, 170, 154, 255),   # soft rosy cheek blush
            "B": (217, 155, 134, 255),   # dainty mouth / chin shade
        },
        "south": (31, 35),               # centered on 03's face (x=38.5)
        "south_gap": 10,
        "east": (49, 34),
        "west": (28, 34),
    },
    "05_bard": {
        "full_face": False,
        "pal": {
            "I": (42, 30, 42, 255),      # warm dark lash
            "M": (62, 98, 52, 255),      # deep leaf-olive upper iris
            "P": (112, 168, 78, 255),    # vibrant sage-green mid iris
            "Q": (128, 184, 92, 255),    # bright emerald-leaf lower iris
            "R": (176, 216, 128, 255),   # luminous lime highlight
            "J": (222, 224, 214, 255),   # soft sclera
            "O": (246, 244, 236, 255),   # crisp catchlight
            "D": (252, 214, 188, 255),   # bard luminous peach skin
            "S": (238, 172, 156, 255),   # soft cheek blush
            "B": (218, 156, 138, 255),
        },
        "south": (33, 33),               # centered on 05's face (x=40.5)
        "south_gap": 10,
        "east": (49, 33),
        "east_clear": (48, 32, 52, 37),
        "west": (28, 33),
        "west_clear": (27, 32, 31, 37),
    },
    "06_alchemist": {
        "full_face": False,
        "pal": {
            "I": (32, 28, 40, 255),      # crisp dark lash
            "M": (34, 92, 108, 255),     # deep marine-teal upper iris
            "P": (58, 156, 168, 255),    # vivid turquoise mid iris
            "Q": (72, 176, 184, 255),    # bright aqua-teal lower iris
            "R": (122, 210, 210, 255),   # luminous cyan-mint highlight
            "J": (214, 224, 226, 255),   # soft sclera
            "O": (244, 246, 242, 255),   # crisp catchlight
            "D": (250, 214, 186, 255),   # alchemist luminous skin
            "S": (234, 172, 156, 255),   # soft cheek blush
            "B": (216, 156, 136, 255),
        },
        "south": (31, 34),               # centered on 06's face (x=38.5)
        "south_gap": 10,
        "east": (48, 34),
        "west": (28, 34),
        "west_clear": (28, 33, 32, 38),
    },
}


def harmonize_aegis_face_eyes(slug: str, dk: str, sp: Image.Image) -> Image.Image:
    """Apply exact 01_guardian (Aegis) symmetrical eye & face pixel grammar to specified characters."""
    spec = FACE_EYE_SPECS.get(slug)
    if not spec or dk not in spec:
        return sp

    out = sp.copy()
    px = out.load()
    pal = spec["pal"]

    if dk == "south":
        lx0, ey0 = spec["south"]
        gap = spec["south_gap"]
        rx0 = lx0 + gap  # right eye 5-col box starts here; symmetric across (lx0 + rx0 + 4) / 2

        # Exact Aegis 5x4 left-eye pattern & its exact horizontal mirror for right eye
        left_eye = [
            "IIII.",
            "IJMMI",
            ".OPMJ",
            "..QRO",
        ]
        right_eye = [row[::-1] for row in left_eye]

        # First gently clean old asymmetrical eye pixels inside each 5x4 socket to clean skin
        for bx in (lx0, rx0):
            for dy in range(4):
                for dx in range(5):
                    x, y = bx + dx, ey0 + dy
                    if 0 <= x < NATIVE and 0 <= y < NATIVE:
                        r, g, b, a = px[x, y]
                        if a >= 128:
                            # Clear dark/iris/sclera pixels in socket while keeping outer bangs on top row if hair
                            px[x, y] = pal["D"]

        # For full_face characters (02, 03), also harmonize lower cheeks, blush & dainty centered mouth to Aegis
        if spec["full_face"]:
            cx_l = lx0 + 6  # left pixel of 2px center
            cx_r = lx0 + 7  # right pixel of 2px center
            # Clean luminous skin across cheeks & lower face (ey0+3 .. ey0+6)
            for dy, x_span in [(3, range(lx0 + 1, rx0 + 4)), (4, range(lx0 + 1, rx0 + 4)), (5, range(lx0 + 2, rx0 + 3)), (6, range(lx0 + 3, rx0 + 2))]:
                y = ey0 + dy
                for x in x_span:
                    if 0 <= x < NATIVE and 0 <= y < NATIVE and px[x, y][3] >= 128:
                        px[x, y] = pal["D"]
            # Rosy cheek blush under outer eye corners (Aegis y=39 exact)
            for bx in (lx0 + 1, rx0 + 3):
                if 0 <= bx < NATIVE:
                    px[bx, ey0 + 4] = pal["S"]
            # Dainty 2px centered mouth / chin highlight (Aegis y=41 exact)
            px[cx_l, ey0 + 6] = pal["B"]
            px[cx_r, ey0 + 6] = pal["B"]

        # Paint 100% symmetrical left & right eyes
        for bx, grid in ((lx0, left_eye), (rx0, right_eye)):
            for dy, row in enumerate(grid):
                for dx, ch in enumerate(row):
                    if ch != ".":
                        x, y = bx + dx, ey0 + dy
                        if 0 <= x < NATIVE and 0 <= y < NATIVE:
                            px[x, y] = pal[ch]

    elif dk in ("east", "west"):
        ex0, ey0 = spec[dk]
        # Exact Aegis 3x4 side eye pattern (EAST facing right; WEST exact horizontal mirror)
        side_east = [
            "III",
            "IIM",
            "IJM",
            ".OP",
        ]
        grid = side_east if dk == "east" else [row[::-1] for row in side_east]
        # Clean socket around eye to luminous skin (preserving hair outline above)
        clear_box = spec.get(f"{dk}_clear")
        if clear_box:
            cx0, cy0, cx1, cy1 = clear_box
            for y in range(cy0, cy1):
                for x in range(cx0, cx1):
                    if 0 <= x < NATIVE and 0 <= y < NATIVE and px[x, y][3] >= 128:
                        px[x, y] = pal["D"]
        for dy in range(4):
            for dx in range(3):
                x, y = ex0 + dx, ey0 + dy
                if 0 <= x < NATIVE and 0 <= y < NATIVE and px[x, y][3] >= 128:
                    px[x, y] = pal["D"]
        for dy, row in enumerate(grid):
            for dx, ch in enumerate(row):
                if ch != ".":
                    x, y = ex0 + dx, ey0 + dy
                    if 0 <= x < NATIVE and 0 <= y < NATIVE:
                        px[x, y] = pal[ch]
        # Soft rosy blush pixel directly beneath outer eye corner
        blush_x = ex0 if dk == "east" else ex0 + 2
        if 0 <= blush_x < NATIVE and 0 <= ey0 + 4 < NATIVE and px[blush_x, ey0 + 4][3] >= 128:
            px[blush_x, ey0 + 4] = pal["S"]

    return out


def bootstrap_aegis_01() -> dict:
    """Copy approved 01_수호기사 (Aegis) 4-dir + exact approved Style 3 idle into 01_guardian/."""
    sprites = {
        "south": Image.open(AEGIS_APPROVED / "Aegis_16Bit_South.png").convert("RGBA"),
        "east":  Image.open(AEGIS_APPROVED / "Aegis_16Bit_East.png").convert("RGBA"),
        "north": Image.open(AEGIS_APPROVED / "Aegis_16Bit_North.png").convert("RGBA"),
        "west":  Image.open(AEGIS_APPROVED / "Aegis_16Bit_West.png").convert("RGBA"),
    }
    return build_character_package(ROSTER[0], sprites, use_aegis_exact_idle=True)


if __name__ == "__main__":
    info = bootstrap_aegis_01()
    print("Bootstrapped 01_guardian:", info["sharedColors"], "colors", info["metrics"])
