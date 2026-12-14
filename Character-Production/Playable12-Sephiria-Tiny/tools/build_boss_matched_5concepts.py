# -*- coding: utf-8 -*-
"""
Build 5 Boss-Matched Guardian Knight ("수호기사") Pixel-Art Concept Proposals
aligned with Astella Part 1 Bosses (4-C Gothic Metal Pixel Art:
Normal 96x96 ~62-65px tall, Hard 128x128 ~89px tall).

Outputs under:
  Character-Production/Playable12-Sephiria-Tiny/BossMatched-5Concepts/
    Raw/
    01_tactics_4c_44px/
    02_midchibi_gothic_40px/
    03_compact_chunky_34px/   (+ Native-50px/ pure unscaled 8x8 grid)
    04_slim_knight_48px/
    05_vivid_raid_38px/
    Preview-BossMatched-5Concepts-Sheet.png
    Preview-BossMatched-5Concepts-vs-Bosses.png
    index.html  (< 300 KB lossless WebP interactive Boss-Scale Arena Viewer)
"""

import os
import io
import json
import math
import shutil
import base64
from collections import deque
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageOps

ROOT = r"C:\Users\godki\orca\workspaces\Astella\Character-resource"
BOSS_ROOT = r"C:\Users\godki\orca\workspaces\Astella\boss-reasource\Boss-Production"
PLAYABLE = os.path.join(ROOT, "Character-Production", "Playable12-Sephiria-Tiny")
OUT_DIR = os.path.join(PLAYABLE, "BossMatched-5Concepts")
RAW_DIR = os.path.join(OUT_DIR, "Raw")

BRAIN_DIR = r"C:\Users\godki\.gemini\antigravity-cli\brain\678d6bb0-46de-46ad-af14-e94c13850cf6"
RAW_SOURCES = {
    "A": os.path.join(BRAIN_DIR, "guardian_proposal_a_sheet_v3_1797258296662.jpg"),
    "B": os.path.join(BRAIN_DIR, "guardian_proposal_b_midchibi_4dir_v3_1797258416931.jpg"),
    "C": os.path.join(BRAIN_DIR, "guardian_knight_proposal_c_chunky32px_v2_1797258496816.jpg"),
}

BOSS_FILES = {
    "s1_normal": os.path.join(BOSS_ROOT, r"Stage1-Guardian-Sephiria\01_normal\Native-96px\01_normal_front_right.png"),
    "s1_hard": os.path.join(BOSS_ROOT, r"Stage1-Guardian-Sephiria\02_hard_gargoyle\Native-128px\02_hard_gargoyle_front_right.png"),
    "s2_normal": os.path.join(BOSS_ROOT, r"Stage2-FloraGear-Sephiria\01_normal\Native-96px\s2_flora_normal_front_right.png"),
    "s5_normal": os.path.join(BOSS_ROOT, r"Stage5-Justitia-Sephiria\01_normal\Native-96px\s5_justitia_normal_front_right.png"),
}

BASELINE_HERO_24 = os.path.join(PLAYABLE, r"01_guardian\Native-24px\01_guardian_front_right.png")
BASELINE_HERO_MID65 = os.path.join(PLAYABLE, r"NB3-MidRes12\01_guardian\01_guardian_midres_front_right.png")

CANVAS_SIZE = 64
FOOT_Y = 60  # bottom pixel y (exclusive -> max opaque y = 59)
DIRS = ["front_right", "front_left", "back_right", "back_left"]


def get_font(size=14, bold=False):
    candidates = [
        r"C:\Windows\Fonts\malgunbd.ttf" if bold else r"C:\Windows\Fonts\malgun.ttf",
        r"C:\Windows\Fonts\arialbd.ttf" if bold else r"C:\Windows\Fonts\arial.ttf",
    ]
    for p in candidates:
        if os.path.exists(p):
            try:
                return ImageFont.truetype(p, size)
            except Exception:
                pass
    return ImageFont.load_default()


# ---------------------------------------------------------------------------
# 1. Clean Grid-Aligned Extraction from NB3 Raw 2x2 Sheets
# ---------------------------------------------------------------------------
def sample_block_grid(rgb_arr, block_size):
    """Sample an RGB image on its exact integer pixel-block grid using median."""
    h, w, _ = rgb_arr.shape
    nh, nw = h // block_size, w // block_size
    trimmed = rgb_arr[:nh * block_size, :nw * block_size]
    # Use inner core of each block to avoid JPEG ringing at block boundaries
    m = 1 if block_size >= 4 else 0
    if block_size >= 8:
        m = 2
    blocks = trimmed.reshape(nh, block_size, nw, block_size, 3)
    core = blocks[:, m:block_size - m, :, m:block_size - m, :]
    med = np.median(core, axis=(1, 3)).astype(np.uint8)
    return med


def extract_rgba_from_quad(grid_rgb, bg_tol=26, pocket_tol=18):
    """Remove flat matte #5c4830 background via border flood-fill + enclosed pockets."""
    h, w, _ = grid_rgb.shape
    # Estimate background color from outer 2px border
    border = np.concatenate([
        grid_rgb[:2, :, :].reshape(-1, 3),
        grid_rgb[-2:, :, :].reshape(-1, 3),
        grid_rgb[:, :2, :].reshape(-1, 3),
        grid_rgb[:, -2:, :].reshape(-1, 3),
    ], axis=0)
    bg = np.median(border, axis=0).astype(np.float32)

    diff = np.abs(grid_rgb.astype(np.float32) - bg).sum(axis=2)
    is_bg_color = diff <= bg_tol * 3

    visited = np.zeros((h, w), dtype=bool)
    bg_mask = np.zeros((h, w), dtype=bool)
    q = deque()

    for x in range(w):
        for y in (0, h - 1):
            if is_bg_color[y, x] and not visited[y, x]:
                visited[y, x] = True
                bg_mask[y, x] = True
                q.append((y, x))
    for y in range(h):
        for x in (0, w - 1):
            if is_bg_color[y, x] and not visited[y, x]:
                visited[y, x] = True
                bg_mask[y, x] = True
                q.append((y, x))

    while q:
        cy, cx = q.popleft()
        for ny, nx in ((cy - 1, cx), (cy + 1, cx), (cy, cx - 1), (cy, cx + 1)):
            if 0 <= ny < h and 0 <= nx < w and not visited[ny, nx]:
                if is_bg_color[ny, nx]:
                    visited[ny, nx] = True
                    bg_mask[ny, nx] = True
                    q.append((ny, nx))

    # Also remove enclosed background pockets (e.g., between legs / sword / hair / shield)
    # Bg is matte mid-brown ~[90, 70, 45]; gold is much brighter/more saturated yellow
    strict_bg = diff <= pocket_tol * 3
    rem = strict_bg & (~bg_mask)
    ys, xs = np.where(rem)
    seen = np.zeros((h, w), dtype=bool)
    for sy, sx in zip(ys, xs):
        if seen[sy, sx]:
            continue
        comp = []
        dq = deque([(sy, sx)])
        seen[sy, sx] = True
        while dq:
            cy, cx = dq.popleft()
            comp.append((cy, cx))
            for ny, nx in ((cy - 1, cx), (cy + 1, cx), (cy, cx - 1), (cy, cx + 1)):
                if 0 <= ny < h and 0 <= nx < w and rem[ny, nx] and not seen[ny, nx]:
                    seen[ny, nx] = True
                    dq.append((ny, nx))
        # Pockets between arms/legs/sword are >= 2px and match the flat brown backdrop
        if len(comp) >= 2:
            for cy, cx in comp:
                bg_mask[cy, cx] = True

    # Fringe cleanup: 1px pixels adjacent to bg_mask that are heavily brown-blended
    fringe_tol = bg_tol * 3 + 22
    padded = np.pad(bg_mask, 1, constant_values=True)
    adj_bg = padded[:-2, 1:-1] | padded[2:, 1:-1] | padded[1:-1, :-2] | padded[1:-1, 2:]
    fringe = (~bg_mask) & adj_bg & (diff <= fringe_tol)
    # Don't erase dark outline pixels (brightness < 45)
    lum = grid_rgb.astype(np.float32).mean(axis=2)
    fringe = fringe & (lum > 46)
    bg_mask |= fringe

    alpha = np.where(bg_mask, 0, 255).astype(np.uint8)
    rgba = np.dstack([grid_rgb, alpha])
    im = Image.fromarray(rgba, "RGBA")
    bbox = im.getbbox()
    return im.crop(bbox) if bbox else im


def place_on_canvas(sprite_im, canvas_size=CANVAS_SIZE, foot_y=FOOT_Y):
    """Center sprite horizontally on canvas_size x canvas_size with bottom aligned to foot_y."""
    bbox = sprite_im.getbbox()
    if bbox:
        sprite_im = sprite_im.crop(bbox)
    w, h = sprite_im.size
    out = Image.new("RGBA", (canvas_size, canvas_size), (0, 0, 0, 0))
    ox = (canvas_size - w) // 2
    oy = foot_y - h
    out.paste(sprite_im, (ox, oy), sprite_im)
    return out


def crisp_pixel_resize(native_im, target_h, n_colors=32, outline_rgb=(33, 27, 43)):
    """
    Resize a native pixel-art sprite cleanly to target_h while preserving
    authentic crisp pixel clusters and a clean 1px dark-plum outer outline
    matching the Astella 4-C bosses.
    """
    bbox = native_im.getbbox()
    if bbox:
        native_im = native_im.crop(bbox)
    nw, nh = native_im.size
    if nh == target_h:
        return native_im.copy()

    scale = target_h / float(nh)
    target_w = max(1, int(round(nw * scale)))

    # Premultiply alpha for clean BOX downscale of RGB, separate crisp alpha mask
    arr = np.array(native_im, dtype=np.float32)
    a_im = Image.fromarray(arr[:, :, 3].astype(np.uint8), "L")
    a_small = np.array(a_im.resize((target_w, target_h), Image.Resampling.BOX))
    mask = a_small >= 115

    # Fill transparent pixels with nearest foreground color before BOX resize to avoid black/brown halo
    fg_rgb = native_im.convert("RGB")
    rgb_arr = np.array(fg_rgb, dtype=np.uint8)
    orig_a = arr[:, :, 3] >= 128
    # Simple 2-pass dilation of fg colors into transparent neighbors
    filled = rgb_arr.copy()
    valid = orig_a.copy()
    for _ in range(3):
        for dy, dx in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            sy = slice(max(0, dy), nh + min(0, dy))
            sx = slice(max(0, dx), nw + min(0, dx))
            ty = slice(max(0, -dy), nh + min(0, -dy))
            tx = slice(max(0, -dx), nw + min(0, -dx))
            take = (~valid[ty, tx]) & valid[sy, sx]
            filled[ty, tx][take] = filled[sy, sx][take]
            valid[ty, tx][take] = True

    rgb_small = np.array(
        Image.fromarray(filled, "RGB").resize((target_w, target_h), Image.Resampling.BOX),
        dtype=np.uint8,
    )

    # Quantize foreground colors cleanly using median-cut on native sprite's own colors
    # Build palette from native foreground pixels
    fg_pixels = rgb_arr[orig_a]
    pal_strip = Image.fromarray(fg_pixels.reshape(1, -1, 3), "RGB").quantize(
        colors=n_colors, method=Image.Quantize.MEDIANCUT
    )
    pal_list = pal_strip.getpalette()[: n_colors * 3]
    pal_rgb = np.array(pal_list, dtype=np.float32).reshape(-1, 3)

    # Snap every visible pixel to nearest palette color
    flat_rgb = rgb_small[mask].astype(np.float32)
    # Weighted Euclidean (perceptual)
    weights = np.array([0.30, 0.59, 0.11], dtype=np.float32)
    dists = (((flat_rgb[:, None, :] - pal_rgb[None, :, :]) ** 2) * weights).sum(axis=2)
    nearest_idx = np.argmin(dists, axis=1)
    snapped = pal_rgb[nearest_idx].astype(np.uint8)

    out_rgb = np.zeros((target_h, target_w, 3), dtype=np.uint8)
    out_rgb[mask] = snapped
    out_a = np.where(mask, 255, 0).astype(np.uint8)

    # Restore crisp 1px outer dark-plum outline on silhouette border where appropriate
    # (keep blade/hair bright tips clean? No, Astella 4-C bosses outline EVERY silhouette pixel!)
    pad_m = np.pad(mask, 1, constant_values=False)
    is_border = mask & (
        (~pad_m[:-2, 1:-1]) | (~pad_m[2:, 1:-1]) | (~pad_m[1:-1, :-2]) | (~pad_m[1:-1, 2:])
    )
    # Only darken border pixels that aren't already very dark; blend 80% toward outline_rgb or set exact
    border_lum = out_rgb.astype(np.float32).mean(axis=2)
    # Make silhouette edge crisp 4-C dark plum outline
    # Wait: keep outer 1px outline crisp by adding 1px outline AROUND the inner body?
    # Better: darkening border pixels inside a 34-44px sprite can eat thin sword blades!
    # Preserve interior details (eyes, shield crest, ivory armor) — only snap already-dark
    # border pixels (< 95 lum) to crisp 4-C outline so small 34px sprites stay bright & readable!
    thin_h = (~pad_m[1:-1, :-2]) & (~pad_m[1:-1, 2:])
    thin_v = (~pad_m[:-2, 1:-1]) & (~pad_m[2:, 1:-1])
    thin = thin_h | thin_v
    set_outline = is_border & (~thin) & (border_lum < 95)
    out_rgb[set_outline] = outline_rgb

    # Add 1px outer outline around any remaining bright silhouette pixels (hair crown, sword tip)
    # onto a 2px-padded canvas so thin blades stay crisp AND fully outlined!
    padded_a = np.pad(out_a, 1, constant_values=0)
    padded_rgb = np.pad(out_rgb, ((1, 1), (1, 1), (0, 0)), constant_values=0)
    pm = padded_a > 128
    # Neighboring bright (non-dark) foreground pixels
    fg_lum = padded_rgb.astype(np.float32).mean(axis=2)
    bright_fg = pm & (fg_lum >= 75)
    p2 = np.pad(bright_fg, 1, constant_values=False)
    adj_bright = p2[:-2, 1:-1] | p2[2:, 1:-1] | p2[1:-1, :-2] | p2[1:-1, 2:]
    need_outer = (~pm) & adj_bright
    padded_rgb[need_outer] = outline_rgb
    padded_a[need_outer] = 255

    res = Image.fromarray(np.dstack([padded_rgb, padded_a]), "RGBA")
    rb = res.getbbox()
    res = res.crop(rb) if rb else res
    # If padding added 1-2px height, keep exact target_h only within +-1px (totally fine!)
    return res


def extract_sheet_4dir(jpg_path, block_size, flip_fl_from_fr=False):
    """Extract 4 quadrants from a 1024x1024 2x2 sheet at exact native pixel pitch."""
    raw = np.array(Image.open(jpg_path).convert("RGB"))
    h, w, _ = raw.shape
    mh, mw = h // 2, w // 2
    quads = {
        "front_right": raw[:mh, :mw],
        "front_left": raw[:mh, mw:],
        "back_right": raw[mh:, :mw],
        "back_left": raw[mh:, mw:],
    }
    out = {}
    for d, q in quads.items():
        grid = sample_block_grid(q, block_size)
        out[d] = extract_rgba_from_quad(grid, bg_tol=28, pocket_tol=26)

    if flip_fl_from_fr:
        out["front_left"] = ImageOps.mirror(out["front_right"])
    return out


# ---------------------------------------------------------------------------
# 2. Proposal D: Hand-Crafted Native 48px 3.5-Head Slim Knight
#    (Direct Humanoid Sibling of Stage 5 Justitia Boss — exact 4-C Palette)
# ---------------------------------------------------------------------------
def build_proposal_d_slim_knight():
    """
    Hand-crafted pure native pixel art (48px tall on 64x64 RGBA, FOOT_Y=60)
    directly matching Stage 5 Justitia's slender 3.5-head non-chibi proportions
    and exact 4-C Boss palette (#231d2c outline, #f6eed9/#e6d7b7/#ab917d ivory,
    #eac25d/#dca939/#b48432/#76522b gold, #334e73/#242946 navy, #841f2c crimson).
    """
    PAL = {
        ".": None,
        "O": (35, 29, 44, 255),     # #231d2c Justitia exact 1px dark-plum outline
        # Silver-white hair (cool alabaster to lavender-slate)
        "H": (248, 246, 252, 255),  # bright silver highlight
        "h": (222, 224, 236, 255),  # silver mid
        "s": (172, 174, 194, 255),  # silver lavender shade
        "d": (118, 118, 142, 255),  # silver deep shade
        # Skin & minimalist refined pixel eyes
        "K": (248, 224, 200, 255),  # warm ivory skin
        "k": (218, 182, 156, 255),  # skin shade
        "E": (42, 84, 156, 255),    # sapphire eye
        "e": (108, 168, 234, 255),  # eye highlight
        # Antique ivory plate armor (exact Justitia ramp)
        "W": (246, 238, 217, 255),  # #f6eed9 ivory highlight
        "w": (230, 215, 183, 255),  # #e6d7b7 ivory mid
        "a": (177, 152, 134, 255),  # #b19886 ivory warm-lavender shade
        "z": (112, 98, 108, 255),   # deep armor shadow
        # Burnished antique gold (exact Justitia ramp)
        "G": (242, 210, 114, 255),  # bright gold glint
        "g": (220, 169, 57, 255),   # #dca939 antique gold
        "b": (180, 132, 50, 255),   # #b48432 antique brass
        "u": (118, 82, 43, 255),    # #76522b bronze dark
        # Deep midnight royal navy (exact Justitia + S1 Guardian ramp)
        "N": (58, 84, 128, 255),    # #3a5480 royal navy light
        "n": (42, 54, 92, 255),     # #2a365c royal navy mid
        "m": (30, 36, 66, 255),     # #1e2442 midnight navy deep
        # Subtle crimson inner cloak accent (Justitia motif)
        "R": (152, 42, 56, 255),    # crimson light
        "r": (112, 26, 40, 255),    # #701a28 crimson deep
        # Holy sword blade (luminous silver-steel)
        "S": (252, 252, 255, 255),  # steel edge glint
        "c": (204, 214, 232, 255),  # steel mid
        "v": (134, 146, 174, 255),  # steel shadow
    }

    # 38 columns x 48 rows -> 48px tall slender 3.5-head noble paladin in crisp 3/4 Front-Right stance
    FR_ART = [
        "..............OOOOOO..................",
        "............OOHHHHhhOO................",
        "...........OHHHHhHhhhsO...............",
        "..........OHHHhHHHhshsdO..............",
        ".........OHHhsHHHhHhssdnO.............",
        "........OOHhshOHHhHhsOsnnOO...........",
        "........OHhsOHhKKKhhKOsnGgNO..........",
        ".......OOHsOHKKKEKKKeOsnNmnO..........",
        ".......OHhsOOKKKeKKKEOsOnnOO..........",
        "......OOHsO.OOKKKkKKKOOhhsdO..........",
        "......OHhsO..OOkKKkkOOOhhsdO..........",
        "......OHsO...OOOnmnOO.OOhsdO..........",
        ".....OOhsO..OOGgWgGOOO.OhsdO..........",
        ".....OhsdO.OGgWWwWWgGO.OhsdO..........",
        "....OOhsdO.OgWWGgGWWbO..OhsO..........",
        "....OhsdO..ObwWWgWWwaO...OO.OOO.......",
        "....OhsO...OazwWgWwzaO.....OGgGO......",
        "....OsO....OObNnnGnnNbO...OGgNGgO.....",
        ".....O.....OOnmNngNmnnO..OGnNnNGgO....",
        "..........OOWwaNgGgNaWO..OgNnGNnGO....",
        ".........OOWwaOOGgGOawWO.OgNGgGNgO....",
        ".........OwaO..OugguO.OO.OgNGgGgGO....",
        "........OOWaO..OGgGgO....OgNGgGgNbO...",
        "........OwaO..OgnGngO....OgNnGGnNbO...",
        ".......OggO...OnNGNnO....OgNnggnNbO...",
        "......OGgGO..OOnNgNnOO...OgNnngnNbO...",
        "......OguOO..OnnNGNnnO...ObNnnGnNnbO..",
        ".....OOScO..OOnnNGNnnOO..ObNnnGnNnbO..",
        "....OOScvO..OGnnGgGnnGO..OubNngnNbuO..",
        "....OScvO..OOnmnnGnnmnO...OubNnnNbuO..",
        "...OOScvO..OnmRnnGnnRmnO...OubNNbuO...",
        "...OScvO..OOnmROggORmnOO....OubbbO....",
        "..OOScvO..OnmROOWwWOOmnO.....OuuO.....",
        "..OScvO...OnmROWwWwWOnmO......OO......",
        ".OOScvO...OGmROWa.aWOmGO..............",
        ".OScvO....OOmROWa.aWOmOO..............",
        "OOScvO.....OOROWg.gWORO...............",
        "OScvO.......OOOWw.wWOO................",
        "OcvO.........OOWa.aWOO................",
        ".OO..........OOWw.wWOO................",
        ".............OOWa.aWOO................",
        ".............OOWa.aWOO................",
        ".............OOWg.gWOO................",
        ".............OOWw.wWOO................",
        ".............OOWa.aWOO................",
        "............OOWwa.awWOO...............",
        "............OuaazO.OzauO..............",
        ".............OOOO...OOOO..............",
    ]

    # Back-Right (38 columns x 48 rows -> 48px tall, sculpted windswept long silver hair + navy/gold cape)
    BR_ART = [
        "..............OOOOOO..................",
        "............OOHHHHhhOO................",
        "...........OHHHhHHhhhsO...............",
        "..........OHHHhHHhhshsdO..............",
        ".........OHHhsHHhhHhsddO..............",
        "........OOHhsHHhhHhsddhO..............",
        "........OHhsOHnNnNOshhsO..............",
        ".......OOHhsOnNGgNnOshsdO.............",
        ".......OHhhsOOnnmnOOhhsdO.............",
        "......OOHhhsOnnOOnnOhhsdO.............",
        "......OHhhshHhhHhhHhhhsdO.............",
        ".....OOHhhshHhhHhhHhhhsdO.............",
        ".....OHhhsshHhhHhhHhhshgGO............",
        "....OOHhhsHHhhhHhhHhhshGgGO...........",
        "....OHhhssHHhhhHhhHhhhsGgGO...........",
        "...OOOHhssHhhshHhhhshhsGbgO...........",
        "..OGgOOhssHhhshHhhhshhOawWO...........",
        ".OGgNOOhssshhshHhhhshOOaWwaO..........",
        ".OgNnO.OshsshhshHhhssO.OwaWO..........",
        ".OgNNO.OOssshhsshHhsOO.OOWwaO.........",
        ".OgNNO..OOsdOOnnNnnOO...OwaWO.........",
        ".OgNNO...OO.OnnNnGgnnO..OOWaO.........",
        ".OgNNO.....OOnmNnGgnmO...OggO.........",
        ".OgNNO.....OnmNnnGgnmOO..OGgGO........",
        ".ObNNO....OOnmNnnGgnmnO..OOugO........",
        ".ObNNO....OnmNnnGgnnmnnO..OcSOO.......",
        ".ObNNO....OnmNnnGgnnmnnO..OvcSOO......",
        ".OubNO....OnmNnnGgnnmnnO...OvcSOO.....",
        "..OubO....OnmNnnGgnnmnnO....OvcSOO....",
        "...OuO...OOGmNnnGgnnmnGO.....OvcSOO...",
        "....OO...OOnmNnnGgnnmnnO......OvcSOO..",
        ".........OnmNnnGgnnnmnnO.......OvcSOO.",
        ".........OnmNnnGgnnnmnnO........OvcSOO",
        "........OOGmmnnGgnnnmmGO.........OvcSO",
        "........OOGGggggggggGGOO..........OvcO",
        ".........OOOWw...wWOOOO............OO.",
        "...........OOWa.aWOO..................",
        "...........OOWw.wWOO..................",
        "...........OOWa.aWOO..................",
        "...........OOWa.aWOO..................",
        "...........OOWg.gWOO..................",
        "...........OOWw.wWOO..................",
        "...........OOWa.aWOO..................",
        "...........OOWa.aWOO..................",
        "..........OOWwa.awWOO.................",
        "..........OOWwa.OawWOO................",
        "..........OuaazO.OzauO................",
        "...........OOOO...OOOO................",
    ]

    def render_art(rows):
        h = len(rows)
        w = max(len(r) for r in rows)
        im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        px = im.load()
        for y, row in enumerate(rows):
            for x, ch in enumerate(row):
                col = PAL.get(ch)
                if col is not None:
                    px[x, y] = col
        return im

    fr = render_art(FR_ART)
    fl = ImageOps.mirror(fr)
    br = render_art(BR_ART)
    bl = ImageOps.mirror(br)
    return {
        "front_right": fr,
        "front_left": fl,
        "back_right": br,
        "back_left": bl,
    }


# ---------------------------------------------------------------------------
# 3. Proposal E: High-Contrast Raid Action Dot (38px Remaster from NB3 4-C)
#    Tuned for chaotic 4-player co-op raid readability against dark bosses
# ---------------------------------------------------------------------------
def remaster_vivid_raid(sprite_im):
    """
    Transform a clean 4-C extracted sprite into Proposal E:
    - Luminous pearl-silver hair & bright cel highlights (pops on dark stone arenas)
    - Vibrant heroic royal-azure / sapphire cloth separation (clear player team read)
    - Bright sunlit gold accents
    - Bold pitch-dark #14101c 1px silhouette outline for maximum readability amid AoE VFX
    """
    arr = np.array(sprite_im.convert("RGBA"), dtype=np.float32)
    rgb = arr[:, :, :3]
    a = arr[:, :, 3]
    vis = a > 128

    r, g, b = rgb[:, :, 0], rgb[:, :, 1], rgb[:, :, 2]
    lum = 0.299 * r + 0.587 * g + 0.114 * b
    mx = np.maximum(np.maximum(r, g), b)
    mn = np.minimum(np.minimum(r, g), b)
    sat = np.zeros_like(mx)
    np.divide(mx - mn, mx, out=sat, where=mx > 1.0)

    out = rgb.copy()

    # 1. Dark outlines -> deeper crisp pitch-indigo #14101c
    is_dark = vis & (lum < 58)
    out[is_dark] = np.array([20, 16, 28], dtype=np.float32)

    # 2. Royal navy cloth/shield/ribbon -> vivid luminous royal-azure (hero team pop!)
    is_blue = vis & (~is_dark) & (b > r + 10) & (b >= g)
    out[is_blue, 0] = np.clip(r[is_blue] * 0.92 + 4, 0, 255)
    out[is_blue, 1] = np.clip(g[is_blue] * 1.18 + 14, 0, 255)
    out[is_blue, 2] = np.clip(b[is_blue] * 1.32 + 28, 0, 255)

    # 3. Gold trim -> punchier radiant paladin gold
    is_gold = vis & (~is_dark) & (r > b + 28) & (g > b + 12) & (sat > 0.24)
    out[is_gold, 0] = np.clip(r[is_gold] * 1.12 + 12, 0, 255)
    out[is_gold, 1] = np.clip(g[is_gold] * 1.08 + 8, 0, 255)
    out[is_gold, 2] = np.clip(b[is_gold] * 0.85, 0, 255)

    # 4. Silver hair & ivory armor -> crisp cool pearl-silver pop (separates from warm marble bosses!)
    is_silver = vis & (~is_dark) & (~is_blue) & (~is_gold) & (lum >= 145) & (sat < 0.22)
    out[is_silver, 0] = np.clip(r[is_silver] * 1.03 + 6, 0, 255)
    out[is_silver, 1] = np.clip(g[is_silver] * 1.05 + 10, 0, 255)
    out[is_silver, 2] = np.clip(b[is_silver] * 1.10 + 18, 0, 255)

    # 5. Mid-shadows on silver/armor -> cleaner cool slate-blue cel shade
    is_mid = vis & (~is_dark) & (~is_blue) & (~is_gold) & (~is_silver) & (lum >= 58) & (lum < 145) & (sat < 0.26)
    out[is_mid, 0] = np.clip(r[is_mid] * 0.94, 0, 255)
    out[is_mid, 1] = np.clip(g[is_mid] * 0.98 + 4, 0, 255)
    out[is_mid, 2] = np.clip(b[is_mid] * 1.12 + 14, 0, 255)

    # Reinforce outer 1px silhouette with crisp #14101c outline
    res_rgb = np.clip(out, 0, 255).astype(np.uint8)
    res_a = a.astype(np.uint8)
    mask = res_a > 128
    pad_m = np.pad(mask, 1, constant_values=False)
    border = mask & ((~pad_m[:-2, 1:-1]) | (~pad_m[2:, 1:-1]) | (~pad_m[1:-1, :-2]) | (~pad_m[1:-1, 2:]))
    # Keep thin 1px blades intact
    thin = ((~pad_m[1:-1, :-2]) & (~pad_m[1:-1, 2:])) | ((~pad_m[:-2, 1:-1]) & (~pad_m[2:, 1:-1]))
    res_rgb[border & (~thin) & (lum < 120)] = (20, 16, 28)

    return Image.fromarray(np.dstack([res_rgb, res_a]), "RGBA")


# ---------------------------------------------------------------------------
# 4. Stone Raid Arena Floor Generator (matches Boss-Production Diorama look!)
# ---------------------------------------------------------------------------
def draw_stone_arena_bg(w, h, tile_size=16):
    """Draw a dark gothic cathedral stone tile arena backdrop for 1:1 raid comparison."""
    im = Image.new("RGBA", (w, h), (34, 32, 42, 255))
    dr = ImageDraw.Draw(im)
    # Top sky/wall gradient
    wall_h = int(h * 0.34)
    for y in range(wall_h):
        t = y / max(1, wall_h)
        c = (
            int(22 + 10 * t),
            int(21 + 10 * t),
            int(30 + 13 * t),
            255,
        )
        dr.line([(0, y), (w, y)], fill=c)
    # Subtle gothic pillar silhouettes in upper wall
    for px in range(20, w, 72):
        dr.rectangle([px, 0, px + 14, wall_h], fill=(28, 26, 38, 255))
        dr.line([(px + 14, 0), (px + 14, wall_h)], fill=(42, 39, 54, 255))
    # Stone floor molding
    dr.rectangle([0, wall_h - 3, w, wall_h], fill=(56, 51, 64, 255))
    dr.line([(0, wall_h), (w, wall_h)], fill=(20, 18, 26, 255))

    # Flagstone tiles on floor
    rng = np.random.default_rng(42)
    for gy, y in enumerate(range(wall_h + 1, h, tile_size)):
        x_off = (tile_size // 2) if (gy % 2 == 1) else 0
        for gx, x in enumerate(range(-x_off, w, tile_size)):
            v = int(rng.integers(-4, 5))
            base = (48 + v, 45 + v, 55 + v, 255)
            dr.rectangle([x, y, x + tile_size - 1, y + tile_size - 1], fill=base)
            # subtle top highlight & bottom mortar
            dr.line([(x + 1, y + 1), (x + tile_size - 2, y + 1)], fill=(58 + v, 54 + v, 66 + v, 255))
            dr.line([(x, y + tile_size - 1), (x + tile_size - 1, y + tile_size - 1)], fill=(30, 28, 36, 255))
            dr.line([(x + tile_size - 1, y), (x + tile_size - 1, y + tile_size - 1)], fill=(30, 28, 36, 255))

    return im


def draw_ground_shadow(im, cx, foot_y, rx, ry):
    """Draw subtle dark oval contact shadow under a character or boss."""
    ov = Image.new("RGBA", im.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    d.ellipse([cx - rx, foot_y - ry, cx + rx, foot_y + ry], fill=(12, 10, 18, 120))
    im.alpha_composite(ov)


# ---------------------------------------------------------------------------
# 5. Preview Sheet & 1:1 Boss Diorama Builders
# ---------------------------------------------------------------------------
def build_master_sheet(proposals):
    """5 rows x 4 dirs (3x zoom) + specs + palette swatches."""
    zoom = 3
    cell = CANVAS_SIZE * zoom  # 192
    left_info = 365
    pad = 16
    header_h = 84
    row_h = cell + 28
    W = left_info + 4 * (cell + 10) + pad * 2
    H = header_h + len(proposals) * row_h + pad

    canvas = Image.new("RGBA", (W, H), (22, 20, 28, 255))
    dr = ImageDraw.Draw(canvas)

    f_title = get_font(22, bold=True)
    f_sub = get_font(13, bold=False)
    f_badge = get_font(15, bold=True)
    f_small = get_font(12, bold=False)

    dr.text((pad, 16), "ASTELLA — 보스 4-C 화풍 맞춤 캐릭터 도트 5종 시안 (01 수호기사)", fill=(246, 238, 217, 255), font=f_title)
    dr.text((pad, 48), "기준 보스: Part 1 노멀 96x96 (~62~65px) · 하드 128x128 (~89px)  |  모든 시안 64x64 RGBA 통일 · 3x NEAREST 확대", fill=(182, 176, 196, 255), font=f_sub)

    dir_labels = ["FR (정면-우)", "FL (정면-좌)", "BR (후면-우)", "BL (후면-좌)"]
    for ci, dl in enumerate(dir_labels):
        cx = left_info + pad + ci * (cell + 10) + cell // 2
        dr.text((cx - 38, header_h - 22), dl, fill=(220, 190, 120, 255), font=f_small)

    for idx, prop in enumerate(proposals):
        ry = header_h + idx * row_h
        # Row card background
        dr.rounded_rectangle(
            [pad, ry, W - pad, ry + row_h - 10],
            radius=10,
            fill=(31, 29, 40, 255),
            outline=(72, 65, 88, 255),
            width=1,
        )
        # Left info column
        ix = pad + 14
        dr.rounded_rectangle([ix, ry + 12, ix + 86, ry + 36], radius=6, fill=prop["accent_rgba"])
        dr.text((ix + 10, ry + 15), prop["code"], fill=(20, 18, 26, 255), font=f_badge)
        dr.text((ix, ry + 44), prop["title"], fill=(246, 238, 217, 255), font=f_badge)
        dr.text((ix, ry + 68), f"실제 높이: {prop['actual_h']}px  |  {prop['ratio_note']}", fill=(230, 198, 120, 255), font=f_small)
        dr.text((ix, ry + 88), f"등신/제작: {prop['meta_note']}", fill=(176, 184, 206, 255), font=f_small)

        # Wrap description into 2-3 lines
        for li, line in enumerate(prop["desc_lines"]):
            dr.text((ix, ry + 112 + li * 18), line, fill=(210, 206, 222, 255), font=f_small)

        # Palette strip from FR sprite
        fr_arr = np.array(prop["sprites"]["front_right"])
        vis = fr_arr[fr_arr[:, :, 3] > 128][:, :3]
        uniq, cnts = np.unique(vis, axis=0, return_counts=True)
        top_cols = uniq[np.argsort(-cnts)[:10]]
        for sci, rgb in enumerate(top_cols):
            sx = ix + sci * 16
            sy = ry + row_h - 36
            dr.rectangle([sx, sy, sx + 13, sy + 13], fill=(int(rgb[0]), int(rgb[1]), int(rgb[2]), 255), outline=(60, 56, 72, 255))

        # 4 directional sprite cells
        for ci, d in enumerate(DIRS):
            cx = left_info + pad + ci * (cell + 10)
            cy = ry + 10
            # Subtle stone-dark cell backdrop
            dr.rounded_rectangle([cx, cy, cx + cell, cy + cell], radius=6, fill=(44, 41, 52, 255), outline=(62, 58, 74, 255))
            # Ground line at FOOT_Y * zoom
            gy = cy + FOOT_Y * zoom
            dr.line([(cx + 12, gy), (cx + cell - 12, gy)], fill=(76, 70, 92, 255))
            sp_z = prop["sprites"][d].resize((cell, cell), Image.Resampling.NEAREST)
            canvas.alpha_composite(sp_z, (cx, cy))

    out_path = os.path.join(OUT_DIR, "Preview-BossMatched-5Concepts-Sheet.png")
    canvas.save(out_path, "PNG")
    return out_path


def build_boss_scale_diorama(proposals, bosses, baseline_24, baseline_mid65):
    """
    THE KILLER COMPARISON SHEET:
    True 1:1 pixel ratio (displayed at crisp 2x NEAREST) placing each hero proposal
    directly on the gothic cathedral stone floor next to:
      - Stage 1 Normal Guardian (96x96, 62px)
      - Stage 5 Normal Justitia (96x96, 65px)
      - Stage 1 Hard Gargoyle   (128x128, 89px)
    Plus a 6th baseline panel comparing existing 24x24 and NB3-MidRes 65px!
    """
    # Native 1:1 scene per panel: 330 x 130 -> displayed at 2x = 660 x 260
    nw, nh = 330, 128
    zoom = 2
    pw, ph = nw * zoom, nh * zoom
    cols = 2
    rows = 3
    pad = 18
    gap = 16
    header_h = 84
    label_h = 34
    W = pad * 2 + cols * pw + (cols - 1) * gap
    H = header_h + rows * (ph + label_h) + (rows - 1) * gap + pad

    sheet = Image.new("RGBA", (W, H), (18, 17, 24, 255))
    dr = ImageDraw.Draw(sheet)

    f_title = get_font(22, bold=True)
    f_sub = get_font(13, bold=False)
    f_panel = get_font(14, bold=True)
    f_small = get_font(11, bold=False)

    dr.text((pad, 16), "ASTELLA — 1:1 실제 보스 스케일 & 화풍 조화 비교 디오라마 (2x NEAREST)", fill=(246, 238, 217, 255), font=f_title)
    dr.text((pad, 48), "좌→우 배치: [수호기사 시안] vs [Stage 1 노멀 수호석상 62px] · [Stage 5 노멀 유스티티아 65px] · [Stage 1 하드 가고일 89px]", fill=(184, 178, 200, 255), font=f_sub)

    panels = []
    for p in proposals:
        panels.append({
            "title": f"{p['code']} · {p['title']} ({p['actual_h']}px)",
            "sub": f"{p['ratio_note']}  |  {p['meta_note']}",
            "accent": p["accent_rgba"],
            "heroes": [(p["sprites"]["front_right"], 36, 108)],
        })

    # 6th panel: Baseline comparison (Existing 24x24 + Existing NB3-MidRes 65px)
    panels.append({
        "title": "기준 비교 · 기존 24x24 (22px) & 기존 NB3 미드레스 (65px)",
        "sub": "24px는 보스 대비 지나치게 작고, 65px는 노멀 보스(62px)보다 키가 커지는 스케일 역전 확인",
        "accent": (140, 146, 168, 255),
        "heroes": [
            (baseline_24, 24, 110),
            (baseline_mid65, 62, 108),
        ],
    })

    # Boss ground alignment helpers
    def paste_grounded(scene, sprite, cx, ground_y, mirror=False):
        sp = ImageOps.mirror(sprite) if mirror else sprite
        bb = sp.getbbox()
        if bb:
            sp = sp.crop(bb)
        sw, sh = sp.size
        draw_ground_shadow(scene, cx, ground_y - 1, max(6, sw // 3), max(3, min(7, sh // 12)))
        scene.alpha_composite(sp, (cx - sw // 2, ground_y - sh))

    for idx, panel in enumerate(panels):
        r = idx // cols
        c = idx % cols
        px = pad + c * (pw + gap)
        py = header_h + r * (ph + label_h + gap)

        # Panel frame
        dr.rounded_rectangle(
            [px - 2, py - 2, px + pw + 2, py + ph + label_h + 2],
            radius=10,
            fill=(28, 26, 36, 255),
            outline=(76, 68, 92, 255),
            width=1,
        )
        # Header bar
        dr.rounded_rectangle([px + 8, py + 6, px + 14, py + 28], radius=2, fill=panel["accent"])
        dr.text((px + 22, py + 4), panel["title"], fill=(246, 238, 217, 255), font=f_panel)
        dr.text((px + 22, py + 20), panel["sub"], fill=(176, 172, 192, 255), font=f_small)

        # Render 1:1 native stone arena scene
        scene = draw_stone_arena_bg(nw, nh, tile_size=16)
        ground_y = 112

        # Place heroes on the left facing right (FR)
        for hero_im, hx, hy in panel["heroes"]:
            paste_grounded(scene, hero_im, hx, hy, mirror=False)

        # Place 3 real bosses facing left toward the hero! (mirror front_right -> faces left!)
        paste_grounded(scene, bosses["s1_normal"], 130, ground_y, mirror=True)
        paste_grounded(scene, bosses["s5_normal"], 198, ground_y, mirror=True)
        paste_grounded(scene, bosses["s1_hard"], 275, ground_y + 4, mirror=True)

        # Crisp 2x NEAREST paste
        scene_2x = scene.resize((pw, ph), Image.Resampling.NEAREST)
        sheet.alpha_composite(scene_2x, (px, py + label_h))

        # Subtle bottom labels over arena
        sd = ImageDraw.Draw(sheet)
        sd.text((px + 24, py + label_h + ph - 18), "HERO (1:1)", fill=(246, 224, 150, 255), font=f_small)
        sd.text((px + 224, py + label_h + ph - 18), "S1 Normal (62px)", fill=(196, 192, 210, 255), font=f_small)
        sd.text((px + 362, py + label_h + ph - 18), "S5 Justitia (65px)", fill=(196, 192, 210, 255), font=f_small)
        sd.text((px + 506, py + label_h + ph - 18), "S1 Hard (89px)", fill=(238, 174, 150, 255), font=f_small)

    out_path = os.path.join(OUT_DIR, "Preview-BossMatched-5Concepts-vs-Bosses.png")
    sheet.save(out_path, "PNG")
    return out_path


# ---------------------------------------------------------------------------
# 6. Lightweight Interactive HTML Arena Viewer (< 300 KB, Lossless WebP)
# ---------------------------------------------------------------------------
def img_to_webp_b64(im):
    buf = io.BytesIO()
    im.save(buf, format="WEBP", lossless=True, quality=100, method=6)
    return "data:image/webp;base64," + base64.b64encode(buf.getvalue()).decode("ascii")


def build_html_viewer(proposals, bosses, baseline_24, baseline_mid65):
    # Pack all 5 proposals (each 4 dirs = 256x64 strip) + 2 baselines + 4 bosses as lossless WebP
    hero_entries = []
    for p in proposals:
        strip = Image.new("RGBA", (CANVAS_SIZE * 4, CANVAS_SIZE), (0, 0, 0, 0))
        for i, d in enumerate(DIRS):
            strip.paste(p["sprites"][d], (i * CANVAS_SIZE, 0))
        hero_entries.append({
            "id": p["id"],
            "code": p["code"],
            "title": p["title"],
            "height": p["actual_h"],
            "ratio": p["ratio_note"],
            "meta": p["meta_note"],
            "desc": " ".join(p["desc_lines"]),
            "w": CANVAS_SIZE,
            "h": CANVAS_SIZE,
            "footY": FOOT_Y,
            "dirs": 4,
            "src": img_to_webp_b64(strip),
        })

    # Add existing baselines for instant live toggling!
    for bid, code, title, im, meta, desc in [
        (
            "base_24",
            "기존 24px",
            "기존 24x24 세피리아 초미니",
            place_on_canvas(baseline_24, 64, FOOT_Y),
            "기존 메인라인 · 22px",
            "기존 24x24 메인라인 도트. 보스(62~89px) 옆에서는 약 1/3~1/4 크기로 매우 작게 보입니다.",
        ),
        (
            "base_65",
            "기존 65px",
            "기존 NB3 미드레스 치비",
            baseline_mid65,
            "기존 NB3 MidRes · 65px",
            "직전 생성한 80x80 미드레스 치비. 1:1 기준 노멀 보스(62px)보다 키가 커지는 스케일 역전이 발생합니다.",
        ),
    ]:
        bb = im.getbbox()
        ah = (bb[3] - bb[1]) if bb else im.height
        # Create 4-slot strip (FR, FL=mirror, FR, FL)
        fw, fh = im.size
        foot = (bb[3]) if bb else fh
        strip = Image.new("RGBA", (fw * 4, fh), (0, 0, 0, 0))
        strip.paste(im, (0, 0))
        strip.paste(ImageOps.mirror(im), (fw, 0))
        strip.paste(im, (fw * 2, 0))
        strip.paste(ImageOps.mirror(im), (fw * 3, 0))
        hero_entries.append({
            "id": bid,
            "code": code,
            "title": title,
            "height": ah,
            "ratio": f"노멀 대비 {int(round(ah / 62 * 100))}%",
            "meta": meta,
            "desc": desc,
            "w": fw,
            "h": fh,
            "footY": foot,
            "dirs": 4,
            "src": img_to_webp_b64(strip),
        })

    boss_entries = []
    for key, label, info in [
        ("s1_normal", "Stage 1 노멀 · 수호석상 (62px)", "96x96 · 4-C 석재/금장 아머"),
        ("s5_normal", "Stage 5 노멀 · 유스티티아 (65px)", "96x96 · 4-C 인간형 기사 보스"),
        ("s2_normal", "Stage 2 노멀 · 플로라 기어 (63px)", "96x96 · 4-C 태엽 식물 보스"),
        ("s1_hard", "Stage 1 하드 · 각성 가고일 (89px)", "128x128 · 4-C 대형 하드 보스"),
    ]:
        bim = bosses[key]
        bb = bim.getbbox()
        boss_entries.append({
            "id": key,
            "label": label,
            "info": info,
            "w": bim.width,
            "h": bim.height,
            "footY": bb[3] if bb else bim.height,
            "src": img_to_webp_b64(bim),
        })

    data_json = json.dumps({"heroes": hero_entries, "bosses": boss_entries}, ensure_ascii=False)

    html = f"""<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>Astella — 보스 4-C 맞춤 캐릭터 도트 5종 시안 비교 뷰어</title>
<style>
  :root {{
    --bg: #14131b;
    --panel: #1e1c28;
    --panel2: #272434;
    --border: #3c374e;
    --gold: #e6be58;
    --ivory: #f6eed9;
    --muted: #a6a0bc;
  }}
  * {{ box-sizing: border-box; }}
  body {{
    margin: 0; padding: 18px;
    background: var(--bg); color: var(--ivory);
    font-family: "Malgun Gothic", "Segoe UI", sans-serif;
  }}
  .wrap {{ max-width: 1180px; margin: 0 auto; }}
  h1 {{ margin: 0 0 6px; font-size: 20px; color: var(--ivory); }}
  .sub {{ margin: 0 0 14px; font-size: 13px; color: var(--muted); }}
  .grid {{ display: grid; grid-template-columns: 330px 1fr; gap: 16px; align-items: start; }}
  @media (max-width: 900px) {{ .grid {{ grid-template-columns: 1fr; }} }}
  .card {{
    background: var(--panel); border: 1px solid var(--border);
    border-radius: 10px; padding: 12px;
  }}
  .sec-title {{ font-size: 12px; color: var(--gold); font-weight: 700; margin: 0 0 8px; letter-spacing: .4px; }}
  .hero-list {{ display: flex; flex-direction: column; gap: 7px; }}
  .hero-btn {{
    text-align: left; background: var(--panel2); border: 1px solid var(--border);
    border-radius: 8px; padding: 9px 10px; color: var(--ivory); cursor: pointer;
    transition: border-color .15s, background .15s;
  }}
  .hero-btn:hover {{ border-color: #8c7b55; }}
  .hero-btn.active {{ border-color: var(--gold); background: #312c42; box-shadow: 0 0 0 1px rgba(230,190,88,.35) inset; }}
  .hero-btn .top {{ display: flex; justify-content: space-between; align-items: center; gap: 6px; }}
  .badge {{ font-size: 11px; font-weight: 700; padding: 2px 7px; border-radius: 99px; background: var(--gold); color: #191620; }}
  .hero-btn.base .badge {{ background: #7f86a0; color: #14131b; }}
  .hero-btn .nm {{ font-size: 13px; font-weight: 700; }}
  .hero-btn .mt {{ font-size: 11px; color: var(--muted); margin-top: 4px; }}
  .controls {{ display: flex; flex-wrap: wrap; gap: 8px; margin-bottom: 10px; align-items: center; }}
  .btn-group {{ display: inline-flex; gap: 4px; flex-wrap: wrap; }}
  .ctrl {{
    background: var(--panel2); color: var(--ivory); border: 1px solid var(--border);
    border-radius: 6px; padding: 5px 10px; font-size: 12px; cursor: pointer;
  }}
  .ctrl.active {{ border-color: var(--gold); color: var(--gold); background: #312c42; }}
  .stage-box {{
    border: 1px solid var(--border); border-radius: 8px; overflow: hidden;
    background: #1b1924; display: flex; justify-content: center; align-items: center;
  }}
  canvas {{ image-rendering: pixelated; display: block; max-width: 100%; height: auto; }}
  .info-bar {{
    margin-top: 10px; padding: 10px 12px; background: var(--panel2);
    border: 1px solid var(--border); border-radius: 8px; font-size: 12px; line-height: 1.55;
  }}
  .turn-row {{ margin-top: 12px; }}
  .turn-canvas {{ border: 1px solid var(--border); border-radius: 8px; background: #262332; width: 100%; }}
</style>
</head>
<body>
<div class="wrap">
  <h1>Astella — 보스 4-C 화풍 맞춤 캐릭터 도트 5종 시안 비교 뷰어</h1>
  <p class="sub">실제 Part 1 보스(노멀 62~65px · 하드 89px)와 1:1 동일 픽셀 밀도로 비교합니다. 좌측에서 시안 A~E 및 기존 24px/65px를 전환하세요.</p>
  <div class="grid">
    <div class="card">
      <div class="sec-title">캐릭터 시안 선택 (01 수호기사)</div>
      <div id="heroList" class="hero-list"></div>
    </div>
    <div class="card">
      <div class="controls">
        <div class="btn-group" id="bossBtns"></div>
      </div>
      <div class="controls">
        <div class="btn-group" id="dirBtns"></div>
        <div class="btn-group" id="zoomBtns"></div>
        <div class="btn-group" id="bgBtns"></div>
        <button class="ctrl" id="partyBtn">4인 파티 토글</button>
      </div>
      <div class="stage-box">
        <canvas id="arenaCanvas" width="760" height="360"></canvas>
      </div>
      <div class="info-bar" id="infoBar"></div>
      <div class="turn-row">
        <div class="sec-title">선택 시안 4방향 턴어라운드 (3x NEAREST)</div>
        <canvas id="turnCanvas" class="turn-canvas" width="768" height="192"></canvas>
      </div>
    </div>
  </div>
</div>
<script>
const DATA = {data_json};
const state = {{
  heroIdx: 0,
  bossIdx: 0,
  dirIdx: 0,
  zoom: 3,
  bg: "stone",
  party: false,
}};
const heroImgs = {{}};
const bossImgs = {{}};
const dirNames = ["FR 정면-우", "FL 정면-좌", "BR 후면-우", "BL 후면-좌"];

function loadImage(src) {{
  return new Promise((res) => {{
    const im = new Image();
    im.onload = () => res(im);
    im.src = src;
  }});
}}

function drawStoneBg(ctx, w, h, z) {{
  if (state.bg === "light") {{
    ctx.fillStyle = "#e6e2d8";
    ctx.fillRect(0, 0, w, h);
    ctx.strokeStyle = "#cbc4b4";
    ctx.beginPath(); ctx.moveTo(0, h - 24 * z); ctx.lineTo(w, h - 24 * z); ctx.stroke();
    return;
  }}
  if (state.bg === "dark") {{
    ctx.fillStyle = "#181620";
    ctx.fillRect(0, 0, w, h);
    ctx.strokeStyle = "#322e42";
    ctx.beginPath(); ctx.moveTo(0, h - 24 * z); ctx.lineTo(w, h - 24 * z); ctx.stroke();
    return;
  }}
  const wallH = Math.floor(h * 0.34);
  ctx.fillStyle = "#1d1b28";
  ctx.fillRect(0, 0, w, wallH);
  for (let px = 16 * z; px < w; px += 64 * z) {{
    ctx.fillStyle = "#252233";
    ctx.fillRect(px, 0, 12 * z, wallH);
  }}
  ctx.fillStyle = "#3a3546";
  ctx.fillRect(0, wallH - 2 * z, w, 2 * z);
  const ts = 16 * z;
  for (let gy = 0, y = wallH; y < h; gy++, y += ts) {{
    const xOff = (gy % 2) ? (ts / 2) : 0;
    for (let gx = 0, x = -xOff; x < w; gx++, x += ts) {{
      const v = ((gx * 7 + gy * 13) % 7) - 3;
      ctx.fillStyle = "rgb(" + (46 + v) + "," + (43 + v) + "," + (54 + v) + ")";
      ctx.fillRect(x, y, ts, ts);
      ctx.fillStyle = "#1f1d28";
      ctx.fillRect(x, y + ts - z, ts, z);
      ctx.fillRect(x + ts - z, y, z, ts);
    }}
  }}
}}

function drawShadow(ctx, cx, gy, rx, ry) {{
  ctx.save();
  ctx.fillStyle = "rgba(10,8,16,0.45)";
  ctx.beginPath();
  ctx.ellipse(cx, gy, rx, ry, 0, 0, Math.PI * 2);
  ctx.fill();
  ctx.restore();
}}

function drawArena() {{
  const canvas = document.getElementById("arenaCanvas");
  const ctx = canvas.getContext("2d");
  ctx.imageSmoothingEnabled = false;
  const z = state.zoom;
  const w = canvas.width, h = canvas.height;
  drawStoneBg(ctx, w, h, z);

  const hero = DATA.heroes[state.heroIdx];
  const boss = DATA.bosses[state.bossIdx];
  const hImg = heroImgs[hero.id];
  const bImg = bossImgs[boss.id];
  if (!hImg || !bImg) return;

  const groundY = h - 22 * z;

  // Draw Boss (mirrored to face hero on the left!)
  const bossCx = Math.floor(w * 0.67);
  drawShadow(ctx, bossCx, groundY, Math.floor(boss.w * z * 0.28), Math.floor(5 * z));
  ctx.save();
  ctx.translate(bossCx + (boss.w * z) / 2, groundY - boss.footY * z);
  ctx.scale(-1, 1);
  ctx.drawImage(bImg, 0, 0, boss.w, boss.h, 0, 0, boss.w * z, boss.h * z);
  ctx.restore();

  // Draw Hero (1 or 4-player raid formation)
  const positions = state.party
    ? [
        {{ x: Math.floor(w * 0.16), y: groundY - 12 * z }},
        {{ x: Math.floor(w * 0.25), y: groundY + 6 * z }},
        {{ x: Math.floor(w * 0.34), y: groundY - 4 * z }},
        {{ x: Math.floor(w * 0.43), y: groundY + 10 * z }},
      ]
    : [{{ x: Math.floor(w * 0.33), y: groundY }}];

  for (const pos of positions) {{
    drawShadow(ctx, pos.x, pos.y, Math.floor(12 * z), Math.floor(4 * z));
    const sx = state.dirIdx * hero.w;
    ctx.drawImage(
      hImg,
      sx, 0, hero.w, hero.h,
      Math.floor(pos.x - (hero.w * z) / 2),
      Math.floor(pos.y - hero.footY * z),
      hero.w * z, hero.h * z
    );
  }}

  // HUD scale caption
  ctx.fillStyle = "rgba(18,16,24,0.75)";
  ctx.fillRect(10, 10, 390, 26);
  ctx.fillStyle = "#f6eed9";
  ctx.font = "12px 'Malgun Gothic', sans-serif";
  ctx.fillText(
    hero.code + " (" + hero.height + "px)  vs  " + boss.label + "  [" + z + "x 1:1]",
    18, 27
  );

  // Turnaround 4-dir canvas
  const tc = document.getElementById("turnCanvas");
  const tctx = tc.getContext("2d");
  tctx.imageSmoothingEnabled = false;
  tctx.clearRect(0, 0, tc.width, tc.height);
  const cellW = 192;
  const tz = Math.min(3, Math.floor(168 / Math.max(hero.w, hero.h)));
  for (let d = 0; d < 4; d++) {{
    const ox = d * cellW;
    tctx.fillStyle = (d === state.dirIdx) ? "#332e46" : "#242131";
    tctx.fillRect(ox + 4, 4, cellW - 8, tc.height - 8);
    tctx.strokeStyle = (d === state.dirIdx) ? "#e6be58" : "#3d3752";
    tctx.strokeRect(ox + 4, 4, cellW - 8, tc.height - 8);
    const dw = hero.w * tz, dh = hero.h * tz;
    tctx.drawImage(
      hImg, d * hero.w, 0, hero.w, hero.h,
      Math.floor(ox + (cellW - dw) / 2),
      Math.floor((tc.height - dh) / 2) + 4,
      dw, dh
    );
    tctx.fillStyle = "#c8c2dc";
    tctx.font = "11px 'Malgun Gothic', sans-serif";
    tctx.fillText(dirNames[d], ox + 12, 20);
  }}

  // Info bar
  document.getElementById("infoBar").innerHTML =
    "<strong>" + hero.code + " · " + hero.title + "</strong> &nbsp;|&nbsp; " +
    "실제 높이 <strong>" + hero.height + "px</strong> (" + hero.ratio + ") &nbsp;|&nbsp; " +
    hero.meta + "<br/>" + hero.desc;
}}

function renderUI() {{
  const hl = document.getElementById("heroList");
  hl.innerHTML = "";
  DATA.heroes.forEach((h, i) => {{
    const b = document.createElement("button");
    b.className = "hero-btn" + (i === state.heroIdx ? " active" : "") + (h.id.startsWith("base_") ? " base" : "");
    b.innerHTML =
      '<div class="top"><span class="nm">' + h.title + '</span><span class="badge">' + h.code + '</span></div>' +
      '<div class="mt">' + h.height + 'px · ' + h.ratio + ' · ' + h.meta + '</div>';
    b.onclick = () => {{ state.heroIdx = i; renderUI(); drawArena(); }};
    hl.appendChild(b);
  }});

  const bb = document.getElementById("bossBtns");
  bb.innerHTML = "";
  DATA.bosses.forEach((b, i) => {{
    const btn = document.createElement("button");
    btn.className = "ctrl" + (i === state.bossIdx ? " active" : "");
    btn.textContent = b.label;
    btn.onclick = () => {{ state.bossIdx = i; renderUI(); drawArena(); }};
    bb.appendChild(btn);
  }});

  const db = document.getElementById("dirBtns");
  db.innerHTML = "";
  dirNames.forEach((dn, i) => {{
    const btn = document.createElement("button");
    btn.className = "ctrl" + (i === state.dirIdx ? " active" : "");
    btn.textContent = dn;
    btn.onclick = () => {{ state.dirIdx = i; renderUI(); drawArena(); }};
    db.appendChild(btn);
  }});

  const zb = document.getElementById("zoomBtns");
  zb.innerHTML = "";
  [2, 3, 4].forEach((z) => {{
    const btn = document.createElement("button");
    btn.className = "ctrl" + (z === state.zoom ? " active" : "");
    btn.textContent = z + "x";
    btn.onclick = () => {{ state.zoom = z; renderUI(); drawArena(); }};
    zb.appendChild(btn);
  }});

  const bgb = document.getElementById("bgBtns");
  bgb.innerHTML = "";
  [["stone", "레이드 석재"], ["dark", "다크"], ["light", "라이트"]].forEach(([k, lbl]) => {{
    const btn = document.createElement("button");
    btn.className = "ctrl" + (k === state.bg ? " active" : "");
    btn.textContent = lbl;
    btn.onclick = () => {{ state.bg = k; renderUI(); drawArena(); }};
    bgb.appendChild(btn);
  }});

  const pb = document.getElementById("partyBtn");
  pb.className = "ctrl" + (state.party ? " active" : "");
  pb.onclick = () => {{ state.party = !state.party; renderUI(); drawArena(); }};
}}

async function boot() {{
  await Promise.all([
    ...DATA.heroes.map(async (h) => {{ heroImgs[h.id] = await loadImage(h.src); }}),
    ...DATA.bosses.map(async (b) => {{ bossImgs[b.id] = await loadImage(b.src); }}),
  ]);
  renderUI();
  drawArena();
}}
boot();
</script>
</body>
</html>
"""
    html_path = os.path.join(OUT_DIR, "index.html")
    with open(html_path, "w", encoding="utf-8") as f:
        f.write(html)
    return html_path


# ---------------------------------------------------------------------------
# Main Pipeline
# ---------------------------------------------------------------------------
def save_4dir(folder, sprites_dict, prefix):
    os.makedirs(folder, exist_ok=True)
    for d, im in sprites_dict.items():
        im.save(os.path.join(folder, f"{prefix}_{d}.png"), "PNG")


def measure_height(im):
    bb = im.getbbox()
    return (bb[3] - bb[1]) if bb else 0


def main():
    os.makedirs(RAW_DIR, exist_ok=True)

    # Copy raw NB3 JPGs for A, B, C
    raw_names = {
        "A": "proposal_a_tactics_raw.jpg",
        "B": "proposal_b_midchibi_raw.jpg",
        "C": "proposal_c_chunky_raw.jpg",
    }
    for k, src in RAW_SOURCES.items():
        shutil.copy2(src, os.path.join(RAW_DIR, raw_names[k]))

    print("[1/5] Extracting Proposal A (NB3 Tactics 4-C, 4x4 grid -> 44px)...")
    # In Proposal A, TR had sword/shield on same side as TL, so mirroring FR->FL keeps true L/R parity
    a_native = extract_sheet_4dir(RAW_SOURCES["A"], block_size=4, flip_fl_from_fr=True)
    a_scaled = {d: place_on_canvas(crisp_pixel_resize(im, 42, n_colors=34)) for d, im in a_native.items()}
    save_4dir(os.path.join(OUT_DIR, "01_tactics_4c_44px"), a_scaled, "guardian_a")
    save_4dir(os.path.join(OUT_DIR, "01_tactics_4c_44px", "Native"), a_native, "guardian_a_native")

    print("[2/5] Extracting Proposal B (NB3 Mid-Chibi Dark Fantasy, 4x4 grid -> 40px)...")
    b_native = extract_sheet_4dir(RAW_SOURCES["B"], block_size=4, flip_fl_from_fr=False)
    b_scaled = {d: place_on_canvas(crisp_pixel_resize(im, 38, n_colors=34)) for d, im in b_native.items()}
    save_4dir(os.path.join(OUT_DIR, "02_midchibi_gothic_40px"), b_scaled, "guardian_b")
    save_4dir(os.path.join(OUT_DIR, "02_midchibi_gothic_40px", "Native"), b_native, "guardian_b_native")

    print("[3/5] Extracting Proposal C (NB3 Compact Chunky, exact 8x8 native grid -> 34px + Native-50px)...")
    c_native = extract_sheet_4dir(RAW_SOURCES["C"], block_size=8, flip_fl_from_fr=False)
    c_scaled = {d: place_on_canvas(crisp_pixel_resize(im, 33, n_colors=28)) for d, im in c_native.items()}
    save_4dir(os.path.join(OUT_DIR, "03_compact_chunky_34px"), c_scaled, "guardian_c")
    save_4dir(
        os.path.join(OUT_DIR, "03_compact_chunky_34px", "Native-50px"),
        {d: place_on_canvas(im, 64, FOOT_Y) for d, im in c_native.items()},
        "guardian_c_native50",
    )

    print("[4/5] Building Proposal D (Hand-crafted Native 48px 3.5-Head Slim Knight — Justitia Sibling)...")
    d_raw = build_proposal_d_slim_knight()
    d_placed = {d: place_on_canvas(im, CANVAS_SIZE, FOOT_Y) for d, im in d_raw.items()}
    save_4dir(os.path.join(OUT_DIR, "04_slim_knight_48px"), d_placed, "guardian_d")

    print("[5/5] Building Proposal E (High-Contrast Raid Action 38px — Visibility Remaster)...")
    e_scaled = {d: place_on_canvas(remaster_vivid_raid(b_scaled[d]), CANVAS_SIZE, FOOT_Y) for d in DIRS}
    save_4dir(os.path.join(OUT_DIR, "05_vivid_raid_38px"), e_scaled, "guardian_e")

    proposals = [
        {
            "id": "prop_a",
            "code": "시안 A",
            "title": "클래식 택틱스 SRPG (4-C 직결)",
            "sprites": a_scaled,
            "actual_h": measure_height(a_scaled["front_right"]),
            "ratio_note": f"노멀 대비 {int(round(measure_height(a_scaled['front_right']) / 62 * 100))}% · 하드 대비 {int(round(measure_height(a_scaled['front_right']) / 89 * 100))}%",
            "meta_note": "2.5등신 · NB3 4-C 생성",
            "accent_rgba": (230, 190, 88, 255),
            "desc_lines": [
                "택틱스 오우거/FFT 계열의 진중한 영웅 비율.",
                "보스 4-C의 앤틱 아이보리·라벤더 음영·번니시드 골드와",
                "100% 같은 세계관·같은 아티스트 화풍으로 녹아듭니다.",
            ],
        },
        {
            "id": "prop_b",
            "code": "시안 B",
            "title": "미드 치비 다크판타지 (귀여움+4-C)",
            "sprites": b_scaled,
            "actual_h": measure_height(b_scaled["front_right"]),
            "ratio_note": f"노멀 대비 {int(round(measure_height(b_scaled['front_right']) / 62 * 100))}% · 하드 대비 {int(round(measure_height(b_scaled['front_right']) / 89 * 100))}%",
            "meta_note": "2.1등신 · NB3 4-C 생성",
            "accent_rgba": (122, 184, 240, 255),
            "desc_lines": [
                "큰 사파이어 눈매와 풍성한 은발의 귀여운 2등신 치비에",
                "보스 4-C의 중후한 고딕 갑옷·금장 명암을 결합.",
                "캐릭터 매력과 다크 레이드 분위기 균형이 가장 좋습니다.",
            ],
        },
        {
            "id": "prop_c",
            "code": "시안 C",
            "title": "컴팩트 청키 레이드 도트 (거대 보스형)",
            "sprites": c_scaled,
            "actual_h": measure_height(c_scaled["front_right"]),
            "ratio_note": f"노멀 대비 {int(round(measure_height(c_scaled['front_right']) / 62 * 100))}% · 하드 대비 {int(round(measure_height(c_scaled['front_right']) / 89 * 100))}%",
            "meta_note": "1.8등신 · NB3 8x8 네이티브 그리드",
            "accent_rgba": (152, 214, 148, 255),
            "desc_lines": [
                "굵직한 도트 밀도로 34px대 초컴팩트 실루엣 구현.",
                "노멀 보스가 캐릭터의 약 1.8배, 하드는 2.6배로 솟아",
                "4인 협동 레이드의 거대 보스 위압감·전장 여유 극대화.",
            ],
        },
        {
            "id": "prop_d",
            "code": "시안 D",
            "title": "3.5등신 슬림 나이트 (유스티티아 직결)",
            "sprites": d_placed,
            "actual_h": measure_height(d_placed["front_right"]),
            "ratio_note": f"노멀 대비 {int(round(measure_height(d_placed['front_right']) / 62 * 100))}% · 하드 대비 {int(round(measure_height(d_placed['front_right']) / 89 * 100))}%",
            "meta_note": "3.5등신 · 4-C 팔레트 네이티브 수작업",
            "accent_rgba": (214, 148, 178, 255),
            "desc_lines": [
                "Stage 5 유스티티아 인간형 보스의 팔레트·비율 직결.",
                "치비를 벗어나 늘씬한 클래식 액션 RPG·파엠 GBA 감성.",
                "100% 네이티브 픽셀아트로 선명한 1px 윤곽선 유지.",
            ],
        },
        {
            "id": "prop_e",
            "code": "시안 E",
            "title": "고대비 레이드 액션 도트 (시인성 특화)",
            "sprites": e_scaled,
            "actual_h": measure_height(e_scaled["front_right"]),
            "ratio_note": f"노멀 대비 {int(round(measure_height(e_scaled['front_right']) / 62 * 100))}% · 하드 대비 {int(round(measure_height(e_scaled['front_right']) / 89 * 100))}%",
            "meta_note": "2.1등신 · NB3 베이스 시인성 리마스터",
            "accent_rgba": (110, 224, 214, 255),
            "desc_lines": [
                "어두운 석재 바닥·화려한 보스 이펙트 속 플레이어 시인성 최우선.",
                "쿨 펄 실버 은발·선명한 로얄 애저 천·진한 #14101c 윤곽선으로",
                "4인 난전 중에도 내 캐릭터 위치가 한눈에 읽힙니다.",
            ],
        },
    ]

    bosses = {k: Image.open(p).convert("RGBA") for k, p in BOSS_FILES.items()}
    baseline_24 = Image.open(BASELINE_HERO_24).convert("RGBA")
    baseline_mid65 = Image.open(BASELINE_HERO_MID65).convert("RGBA")

    sheet_path = build_master_sheet(proposals)
    diorama_path = build_boss_scale_diorama(proposals, bosses, baseline_24, baseline_mid65)
    html_path = build_html_viewer(proposals, bosses, baseline_24, baseline_mid65)

    html_kb = os.path.getsize(html_path) / 1024.0
    print("\n=== BUILD COMPLETE ===")
    for p in proposals:
        print(f"  {p['code']} ({p['id']}): actual_h={p['actual_h']}px | {p['ratio_note']}")
    print(f"  Master Sheet:  {sheet_path}")
    print(f"  Boss Diorama:  {diorama_path}")
    print(f"  HTML Viewer:   {html_path} ({html_kb:.1f} KB)")


if __name__ == "__main__":
    main()
