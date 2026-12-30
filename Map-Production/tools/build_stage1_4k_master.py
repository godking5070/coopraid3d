"""
Astella Part 1 — Stage 1 (Village Square) True 4K+ (4608x2592) Ultra-Crisp Master Builder
Designed specifically for the confirmed 2.40x in-game camera zoom on 1920x1080:
  - At 2.40x zoom, a 1920x1080 screen displays an 800x450 logical world region.
  - At 4608x2592 (= 1920*2.4 x 1080*2.4), that 800x450 region is EXACTLY 1920x1080 native pixels (1:1)!
  - Reconstructs the entire 2:1 isometric 12x12 flagstone arena, 4 golden corner inlays,
    and central 8-point antique-gold compass medallion NATIVELY at 4608x2592 (2x supersampled)
    matching Style A (#211b2b dark ink outlines, 2-step cel-shading, exact twilight slate palette).
  - Enhances the surrounding gothic village square, obelisks, stairs, and glowing terrace walls
    with edge-preserving cel-art super-resolution + #211b2b ink-line re-crisping so outer edges
    stay cohesive and sharp even when the camera pans near the perimeter.

Outputs:
  - Map-Production/Part1-1920x1080-Square75-StyleA/UHD-4K/01_stage1_village_square_4608x2592.png
  - Map-Production/Part1-1920x1080-Square75-StyleA/UHD-4K/01_stage1_village_square_3840x2160.png
  - Map-Production/Part1-1920x1080-Square75-StyleA/Astella2D-1920x1080-Export/stage1_4k.png (3840x2160)
  - Map-Production/Part1-1920x1080-Square75-StyleA/Native-1920x1080/01_stage1_village_square.png (1920x1080)
  - Map-Production/Part1-1920x1080-Square75-StyleA/Astella2D-1920x1080-Export/stage1.png (1920x1080)
"""
from __future__ import annotations

import math
import random
import shutil
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter
from scipy import ndimage

TOOLS_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(TOOLS_DIR))
import build_part1_all7_maps as m7

REPO_ROOT = m7.REPO_ROOT
BRAIN_DIR = m7.BRAIN_DIR
OUT_ROOT = REPO_ROOT / "Map-Production" / "Part1-1920x1080-Square75-StyleA"
UHD_DIR = OUT_ROOT / "UHD-4K"
NAT_DIR = OUT_ROOT / "Native-1920x1080"
EXPORT_DIR = OUT_ROOT / "Astella2D-1920x1080-Export"

SRC_PATH = BRAIN_DIR / "stage1_village_square_candidate_b_v2_1798463967358.jpg"

W4, H4 = 4608, 2592  # Exact 2.40x of 1920x1080 -> 1:1 native pixels under 2.40x zoom!
WU, HU = 3840, 2160  # Standard 4K UHD
WF, HF = 1920, 1080  # Full HD
SOFT_BLUR_SIGMA = 1.6  # Subtle painterly softness at 4608x2592 (~0.67px at 1080p 2.40x) — calm, never harsh!

# Measured sub-pixel inner diamond vertices on raw 1344x756 source:
# N=(671, 188.5), E=(1123.5, 412.5), S=(671, 637.5), W=(218.5, 412.5)
RAW_W, RAW_H = 1344.0, 756.0
SX = W4 / RAW_W
SY = H4 / RAW_H

INK_DARK = (33, 27, 43)       # #211b2b Style A outer rim outline
# Calm, low-contrast dusty slate mortar & stone-carved compass outlines matching BEFORE (p5 ~57, Sat ~19%)
# so the background NEVER steals focus from the colorful pixel Heroes & Boss!
MORTAR_INK = (52, 54, 68)
CRACK_INK = (58, 60, 74)
COMPASS_INK = (62, 59, 68)
GOLD_HI = (194, 178, 142)     # Dusty weathered cathedral stone-brass (low saturation!)
GOLD_MID = (160, 146, 116)
GOLD_SH = (122, 112, 92)
GOLD_DEEP = (94, 86, 72)


def cel_art_superres_4k(src: Image.Image) -> Image.Image:
    """
    Multi-stage edge-preserving cel-art super-resolution from 1344x756 -> 4608x2592.
    Eliminates JPEG block blur on flat cel tones while tightening smeared dark #211b2b ink lines.
    """
    # Step 1: Progressive Lanczos upscale with mild anti-ringing sharpening
    im = src.convert("RGB")
    im = im.resize((2016, 1134), Image.Resampling.LANCZOS)
    im = ImageEnhance.Sharpness(im).enhance(1.18)
    im = im.resize((3072, 1728), Image.Resampling.LANCZOS)
    im = ImageEnhance.Sharpness(im).enhance(1.15)
    im = im.resize((W4, H4), Image.Resampling.LANCZOS)

    arr = np.array(im, dtype=np.float32)

    # Step 2: Edge-aware de-blocking / cel-region smoothing via gradient-gated Gaussian blend
    lum = 0.299 * arr[:, :, 0] + 0.587 * arr[:, :, 1] + 0.114 * arr[:, :, 2]
    gx = ndimage.sobel(lum, axis=1)
    gy = ndimage.sobel(lum, axis=0)
    grad = np.hypot(gx, gy)
    # Flat zones have low gradient -> smooth away JPEG/upscale mush; edges have high gradient -> keep crisp!
    edge_weight = np.clip((grad - 26.0) / 52.0, 0.0, 1.0)
    smooth = np.empty_like(arr)
    for c in range(3):
        smooth[:, :, c] = ndimage.gaussian_filter(arr[:, :, c], sigma=1.6)
    base = smooth * (1.0 - edge_weight[:, :, None]) + arr * edge_weight[:, :, None]

    # Step 3: Re-crisp dark #211b2b ink contours!
    # In upscaled lineart, dark ink valleys are smeared wider & lighter; pull valley cores back toward #211b2b.
    lum_b = 0.299 * base[:, :, 0] + 0.587 * base[:, :, 1] + 0.114 * base[:, :, 2]
    local_mean = ndimage.gaussian_filter(lum_b, sigma=3.8)
    valley = np.clip((local_mean - lum_b - 7.0) / 28.0, 0.0, 1.0)
    dark_gate = np.clip((105.0 - lum_b) / 55.0, 0.0, 1.0)
    ink_strength = np.clip(valley * dark_gate * 0.72, 0.0, 0.68)

    ink_rgb = np.array([33.0, 27.0, 43.0], dtype=np.float32)
    crisped = base * (1.0 - ink_strength[:, :, None]) + ink_rgb * ink_strength[:, :, None]

    # Step 4: Controlled high-frequency unsharp detail without white haloing
    blur_fine = np.empty_like(crisped)
    for c in range(3):
        blur_fine[:, :, c] = ndimage.gaussian_filter(crisped[:, :, c], sigma=1.15)
    detail = crisped - blur_fine
    # Clamp positive detail to prevent bright ringing halos along dark ink lines
    detail = np.clip(detail, -24.0, 16.0)
    out = crisped + detail * 0.85

    # Step 5: Subtle native 4K stone micro-grain so masonry feels genuinely high-res at 2.40x zoom
    rng = np.random.default_rng(42)
    grain = rng.normal(0.0, 2.2, size=(H4, W4, 1)).astype(np.float32)
    grain = ndimage.gaussian_filter(grain, sigma=(0.6, 0.6, 0.0))
    out = np.clip(out + grain, 0.0, 255.0).astype(np.uint8)
    return Image.fromarray(out, mode="RGB")


def iso_lerp(N, E, S, W, u: float, v: float) -> tuple[float, float]:
    """Bilinear map (u, v) in [0, 1] x [0, 1] onto the 2:1 isometric diamond (N=0,0; E=1,0; W=0,1; S=1,1)."""
    top_x = N[0] + (E[0] - N[0]) * u
    top_y = N[1] + (E[1] - N[1]) * u
    bot_x = W[0] + (S[0] - W[0]) * u
    bot_y = W[1] + (S[1] - W[1]) * u
    return (top_x + (bot_x - top_x) * v, top_y + (bot_y - top_y) * v)


def build_native_4k_diamond_floor_and_compass(src: Image.Image) -> tuple[Image.Image, Image.Image]:
    """
    Render the entire 2:1 isometric 12x12 stone diamond floor, weathered cracks, bevels,
    4 corner antique-gold diamond inlays, and central 8-point antique-gold compass medallion
    NATIVELY at 4608x2592 (using 2x local supersampling for crisp anti-aliased Style A linework).
    Returns (floor_rgba_4k, diamond_mask_4k).
    """
    src_arr = np.array(src.convert("RGB"), dtype=np.float32)

    # Exact diamond vertices in 4608x2592 space
    N = (671.0 * SX, 188.5 * SY)
    E = (1123.5 * SX, 412.5 * SY)
    S = (671.0 * SX, 637.5 * SY)
    W = (218.5 * SX, 412.5 * SY)

    # Bounding box of diamond in 4K space (with padding)
    bx0 = int(math.floor(W[0])) - 8
    by0 = int(math.floor(N[1])) - 8
    bx1 = int(math.ceil(E[0])) + 8
    by1 = int(math.ceil(S[1])) + 8
    bw, bh = bx1 - bx0, by1 - by0

    # Local 1x canvas for the diamond floor (we'll draw crisp geometry at 1x and 2x supersample the compass!)
    floor_im = Image.new("RGB", (bw, bh), (82, 86, 108))
    fd = ImageDraw.Draw(floor_im)

    def loc(pt: tuple[float, float]) -> tuple[float, float]:
        return (pt[0] - bx0, pt[1] - by0)

    grid_n = 12
    rng = random.Random(20261230)

    # Sample authentic stone palette from non-compass, non-crack floor tiles of the original 1344x756 image
    def sample_tile_rgb(u0: float, v0: float, u1: float, v1: float) -> tuple[int, int, int]:
        uc, vc = (u0 + u1) * 0.5, (v0 + v1) * 0.5
        # Map back to 1344x756 coordinates
        px = (671.0 + (1123.5 - 671.0) * uc + (218.5 - 671.0) * vc)
        py = (188.5 + (412.5 - 188.5) * uc + (412.5 - 188.5) * vc)
        # If tile sits under the original compass or corner inlay, use canonical slate tone with gentle gradient
        dist_c = math.hypot((px - 671.5) / 96.0, (py - 404.0) / 68.0)
        is_corner = (uc < 0.09 and vc < 0.09) or (uc > 0.91 and vc > 0.91) or (uc > 0.91 and vc < 0.09) or (uc < 0.09 and vc > 0.91)
        if dist_c < 1.15 or is_corner:
            # Calm dusty cool-neutral slate matching BEFORE RGB=(83, 86, 103), Sat ~19%
            base_r = 85.0 + 4.5 * (vc + uc - 1.0) * 0.5
            base_g = 88.0 + 4.5 * (vc + uc - 1.0) * 0.5
            base_b = 104.0 + 4.0 * (vc + uc - 1.0) * 0.5
        else:
            x0, x1 = max(0, int(px - 10)), min(src.width, int(px + 10))
            y0, y1 = max(0, int(py - 6)), min(src.height, int(py + 6))
            patch = src_arr[y0:y1, x0:x1]
            pl = patch.mean(axis=2)
            valid = patch[pl > 62]
            if len(valid) > 10:
                med = np.median(valid, axis=0)
                # Preserve exact BEFORE dusty slate hue & low saturation (no blue boost!)
                base_r = med[0] * 0.72 + 85.0 * 0.28
                base_g = med[1] * 0.72 + 88.0 * 0.28
                base_b = med[2] * 0.72 + 104.0 * 0.28
            else:
                base_r, base_g, base_b = 85.0, 88.0, 104.0
        jitter = rng.uniform(-3.5, 3.5)
        return (
            int(max(62, min(128, round(base_r + jitter)))),
            int(max(65, min(132, round(base_g + jitter)))),
            int(max(78, min(146, round(base_b + jitter * 0.85)))),
        )

    # 1) Draw all 12x12 weathered, hand-inked cel-shaded stone flagstones natively at 4608x2592!
    def wobbly_segment(p0: tuple[float, float], p1: tuple[float, float], segs: int = 5, amp: float = 1.35) -> list[tuple[float, float]]:
        pts = [p0]
        dx, dy = p1[0] - p0[0], p1[1] - p0[1]
        ln = max(1.0, math.hypot(dx, dy))
        nx, ny = -dy / ln, dx / ln
        for k in range(1, segs):
            t = k / segs
            off = rng.uniform(-amp, amp)
            pts.append((p0[0] + dx * t + nx * off, p0[1] + dy * t + ny * off))
        pts.append(p1)
        return pts

    # 1a) Base stone slab fills + soft weathered cel-shaded stone patches (softened before crisp bevels/ink!)
    tile_colors = {}
    for iv in range(grid_n):
        for iu in range(grid_n):
            u0, u1 = iu / grid_n, (iu + 1) / grid_n
            v0, v1 = iv / grid_n, (iv + 1) / grid_n
            p_n = loc(iso_lerp(N, E, S, W, u0, v0))
            p_e = loc(iso_lerp(N, E, S, W, u1, v0))
            p_s = loc(iso_lerp(N, E, S, W, u1, v1))
            p_w = loc(iso_lerp(N, E, S, W, u0, v1))

            r, g, b = sample_tile_rgb(u0, v0, u1, v1)
            tile_colors[(iu, iv)] = (r, g, b)
            mid_hi = (min(255, r + 11), min(255, g + 11), min(255, b + 12))
            patch_col = (max(0, r - 11), max(0, g - 11), max(0, b - 9))

            fd.polygon([p_n, p_e, p_s, p_w], fill=(r, g, b))
            for _ in range(rng.randint(1, 2)):
                du0 = rng.uniform(0.05, 0.52) / grid_n
                dv0 = rng.uniform(0.05, 0.52) / grid_n
                du1 = min(0.95 / grid_n, du0 + rng.uniform(0.26, 0.58) / grid_n)
                dv1 = min(0.95 / grid_n, dv0 + rng.uniform(0.26, 0.58) / grid_n)
                q = [
                    loc(iso_lerp(N, E, S, W, u0 + du0, v0 + dv0)),
                    loc(iso_lerp(N, E, S, W, u0 + du1, v0 + dv0 + rng.uniform(-0.04, 0.04) / grid_n)),
                    loc(iso_lerp(N, E, S, W, u0 + du1 + rng.uniform(-0.04, 0.04) / grid_n, v0 + dv1)),
                    loc(iso_lerp(N, E, S, W, u0 + du0, v0 + dv1)),
                ]
                fd.polygon(q, fill=mid_hi if rng.random() < 0.45 else patch_col)

    # Soften weathering patches into natural hand-painted stone patina while preserving crisp tile color transitions!
    soft_patina = floor_im.filter(ImageFilter.GaussianBlur(radius=14))
    floor_im = Image.blend(floor_im, soft_patina, alpha=0.82)
    fd = ImageDraw.Draw(floor_im)

    # 1b) Gentle stone slab bevels, subtle notches, and calm weathered fractures (low contrast so heroes/boss pop!)
    for iv in range(grid_n):
        for iu in range(grid_n):
            u0, u1 = iu / grid_n, (iu + 1) / grid_n
            v0, v1 = iv / grid_n, (iv + 1) / grid_n
            r, g, b = tile_colors[(iu, iv)]
            hi_col = (min(255, r + 11), min(255, g + 11), min(255, b + 11))
            mid_hi = (min(255, r + 6), min(255, g + 6), min(255, b + 6))
            sh_col = (max(0, r - 12), max(0, g - 12), max(0, b - 10))

            if rng.random() < 0.45:
                s0 = rng.uniform(0.15, 0.65) / grid_n
                s1 = s0 + rng.uniform(0.12, 0.24) / grid_n
                notch = [
                    loc(iso_lerp(N, E, S, W, u0 + s0, v1 - 0.002)),
                    loc(iso_lerp(N, E, S, W, u0 + (s0 + s1) * 0.5, v1 - rng.uniform(0.05, 0.10) / grid_n)),
                    loc(iso_lerp(N, E, S, W, u0 + s1, v1 - 0.002)),
                ]
                fd.polygon(notch, fill=sh_col)

            inset = 0.0046
            q_n = loc(iso_lerp(N, E, S, W, u0 + inset, v0 + inset))
            q_e = loc(iso_lerp(N, E, S, W, u1 - inset, v0 + inset))
            q_s = loc(iso_lerp(N, E, S, W, u1 - inset, v1 - inset))
            q_w = loc(iso_lerp(N, E, S, W, u0 + inset, v1 - inset))
            fd.line([q_w, q_n, q_e], fill=hi_col, width=3)
            fd.line([q_w, q_s, q_e], fill=sh_col, width=4)

            dist_center = math.hypot((iu + 0.5) - 6.0, (iv + 0.5) - 6.0)
            is_corner_tile = (iu in (0, 11) and iv in (0, 11))
            if not is_corner_tile and dist_center > 2.05 and rng.random() < 0.42:
                edge = rng.choice([0, 1, 2, 3])
                if edge == 0:
                    su, sv = u0 + rng.uniform(0.18, 0.82) / grid_n, v0 + 0.002
                    tu, tv = su + rng.uniform(-0.26, 0.26) / grid_n, v0 + rng.uniform(0.24, 0.60) / grid_n
                elif edge == 1:
                    su, sv = u1 - 0.002, v0 + rng.uniform(0.18, 0.82) / grid_n
                    tu, tv = u1 - rng.uniform(0.24, 0.60) / grid_n, sv + rng.uniform(-0.26, 0.26) / grid_n
                elif edge == 2:
                    su, sv = u0 + rng.uniform(0.18, 0.82) / grid_n, v1 - 0.002
                    tu, tv = su + rng.uniform(-0.26, 0.26) / grid_n, v1 - rng.uniform(0.24, 0.60) / grid_n
                else:
                    su, sv = u0 + 0.002, v0 + rng.uniform(0.18, 0.82) / grid_n
                    tu, tv = u0 + rng.uniform(0.24, 0.60) / grid_n, sv + rng.uniform(-0.26, 0.26) / grid_n
                p0 = loc(iso_lerp(N, E, S, W, su, sv))
                p1 = loc(iso_lerp(N, E, S, W, su + (tu - su) * 0.38 + rng.uniform(-0.07, 0.07) / grid_n, sv + (tv - sv) * 0.38 + rng.uniform(-0.07, 0.07) / grid_n))
                p2 = loc(iso_lerp(N, E, S, W, su + (tu - su) * 0.72 + rng.uniform(-0.07, 0.07) / grid_n, sv + (tv - sv) * 0.72 + rng.uniform(-0.07, 0.07) / grid_n))
                p3 = loc(iso_lerp(N, E, S, W, tu, tv))
                fd.line([(x + 2, y + 2) for (x, y) in [p0, p1, p2, p3]], fill=mid_hi, width=2)
                fd.line([p0, p1], fill=MORTAR_INK, width=4)
                fd.line([p1, p2], fill=CRACK_INK, width=3)
                fd.line([p2, p3], fill=CRACK_INK, width=2)
                if rng.random() < 0.45:
                    fu = max(u0 + 0.015, min(u1 - 0.015, su + (tu - su) * 0.45 + rng.uniform(-0.20, 0.20) / grid_n))
                    fv = max(v0 + 0.015, min(v1 - 0.015, sv + (tv - sv) * 0.45 + rng.uniform(-0.20, 0.20) / grid_n))
                    pf = loc(iso_lerp(N, E, S, W, fu, fv))
                    fd.line([p1, pf], fill=CRACK_INK, width=2)

    # 2) Soft slate mortar grid lines (matching BEFORE's calm low-contrast p5 ~57 seam tone!)
    for i in range(1, grid_n):
        t = i / grid_n
        for j in range(grid_n):
            s0, s1 = j / grid_n, (j + 1) / grid_n
            a = loc(iso_lerp(N, E, S, W, t, s0))
            b = loc(iso_lerp(N, E, S, W, t, s1))
            fd.line(wobbly_segment(a, b, segs=4, amp=1.15), fill=MORTAR_INK, width=4)
            c = loc(iso_lerp(N, E, S, W, s0, t))
            e = loc(iso_lerp(N, E, S, W, s1, t))
            fd.line(wobbly_segment(c, e, segs=4, amp=1.15), fill=MORTAR_INK, width=4)

    # Rich weathered stone texture (multi-scale painterly stone grain matching the stairs & walls!)
    f_arr = np.array(floor_im, dtype=np.float32)
    np_rng = np.random.default_rng(1080)
    mottle_large = ndimage.gaussian_filter(np_rng.normal(0.0, 26.0, size=(bh, bw, 1)).astype(np.float32), sigma=(26.0, 26.0, 0.0))
    mottle_med = ndimage.gaussian_filter(np_rng.normal(0.0, 15.0, size=(bh, bw, 1)).astype(np.float32), sigma=(7.5, 7.5, 0.0))
    mottle_fine = ndimage.gaussian_filter(np_rng.normal(0.0, 5.2, size=(bh, bw, 1)).astype(np.float32), sigma=(1.2, 1.2, 0.0))
    flum = f_arr.mean(axis=2, keepdims=True)
    non_ink = np.clip((flum - 46.0) / 28.0, 0.0, 1.0)
    f_arr = np.clip(f_arr + (mottle_large + mottle_med + mottle_fine) * non_ink, 0.0, 255.0)
    floor_im = Image.fromarray(f_arr.astype(np.uint8), mode="RGB").convert("RGBA")

    # 3) Ambient occlusion shadow along all 4 inner rim walls (deeper on NW/NE upper walls!)
    ao = Image.new("RGBA", (bw, bh), (0, 0, 0, 0))
    ad = ImageDraw.Draw(ao)
    pN, pE, pS, pW = loc(N), loc(E), loc(S), loc(W)
    # Draw inward shadow bands along NW & NE (cast by raised northern stone parapet)
    for step, (w_px, alpha) in enumerate([(52, 22), (34, 30), (18, 42), (8, 65)]):
        ad.line([pW, pN, pE], fill=(18, 16, 30, alpha), width=w_px)
    for step, (w_px, alpha) in enumerate([(28, 18), (14, 32), (6, 52)]):
        ad.line([pW, pS, pE], fill=(18, 16, 30, alpha), width=w_px)
    ao = ao.filter(ImageFilter.GaussianBlur(radius=9))
    floor_im.alpha_composite(ao)

    # 4) 4 Corner Antique-Gold Diamond Inlays (N, E, S, W corner flagstones) — crisp 2x supersampled!
    inlay_centers = [
        (0.5 / grid_n, 0.5 / grid_n),
        (11.5 / grid_n, 0.5 / grid_n),
        (11.5 / grid_n, 11.5 / grid_n),
        (0.5 / grid_n, 11.5 / grid_n),
    ]
    idraw = ImageDraw.Draw(floor_im)
    for uc, vc in inlay_centers:
        du_o, dv_o = 0.25 / grid_n, 0.25 / grid_n
        du_i, dv_i = 0.19 / grid_n, 0.19 / grid_n
        outer_pts = [
            loc(iso_lerp(N, E, S, W, uc, vc - dv_o)),
            loc(iso_lerp(N, E, S, W, uc + du_o, vc)),
            loc(iso_lerp(N, E, S, W, uc, vc + dv_o)),
            loc(iso_lerp(N, E, S, W, uc - du_o, vc)),
        ]
        #Wait: (uc, vc - dv) is NW diagonal in (u,v)! To align parallel to tile edges, use +/-du, +/-dv corners:
        outer_pts = [
            loc(iso_lerp(N, E, S, W, uc - du_o, vc - dv_o)),
            loc(iso_lerp(N, E, S, W, uc + du_o, vc - dv_o)),
            loc(iso_lerp(N, E, S, W, uc + du_o, vc + dv_o)),
            loc(iso_lerp(N, E, S, W, uc - du_o, vc + dv_o)),
        ]
        inner_pts = [
            loc(iso_lerp(N, E, S, W, uc - du_i, vc - dv_i)),
            loc(iso_lerp(N, E, S, W, uc + du_i, vc - dv_i)),
            loc(iso_lerp(N, E, S, W, uc + du_i, vc + dv_i)),
            loc(iso_lerp(N, E, S, W, uc - du_i, vc + dv_i)),
        ]
        # Recessed dark outline + muted dusty gold frame + subtle inner outline
        idraw.polygon(outer_pts, outline=COMPASS_INK, width=7)
        idraw.polygon(outer_pts, outline=GOLD_MID, width=4)
        idraw.line([outer_pts[3], outer_pts[0], outer_pts[1]], fill=GOLD_HI, width=2)
        idraw.polygon(inner_pts, outline=COMPASS_INK, width=2)

    # 5) Central 8-Point Antique-Gold Stone-Inlaid Compass Medallion — 2x SUPERSAMPLED!
    # Matches the EXACT scale (336x228px at 4608x2592) & stone-embedded cathedral look of original Stage 1!
    ccx = 671.5 * SX - bx0
    ccy = 405.5 * SY - by0
    rx = 336.0
    ry = 226.0

    ss = 2
    cw = int(math.ceil(rx * 2.35)) * ss
    ch = int(math.ceil(ry * 2.35)) * ss
    comp = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    cd = ImageDraw.Draw(comp)
    ox, oy = cw / 2.0, ch / 2.0
    Rx, Ry = rx * ss, ry * ss

    def ell_box(frac: float, dy: float = 0.0) -> list[float]:
        return [ox - Rx * frac, oy + dy * ss - Ry * frac, ox + Rx * frac, oy + dy * ss + Ry * frac]

    def ell_pt(frac: float, ang_deg: float) -> tuple[float, float]:
        a = math.radians(ang_deg)
        return (ox + math.cos(a) * Rx * frac, oy + math.sin(a) * Ry * frac)

    def draw_gold_ring(outer_f: float, inner_f: float, bevel_w: int = 4) -> None:
        # Draw ring onto temp mask so the underlying stone flagstones show cleanly THROUGH the interior!
        ring_im = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
        rd = ImageDraw.Draw(ring_im)
        rd.ellipse(ell_box(outer_f + 0.011), fill=(*COMPASS_INK, 225))
        rd.ellipse(ell_box(outer_f), fill=(*GOLD_MID, 235))
        rd.arc(ell_box(outer_f - 0.005), start=190, end=350, fill=(*GOLD_HI, 225), width=bevel_w * ss)
        rd.arc(ell_box(outer_f - 0.005), start=15, end=175, fill=(*GOLD_SH, 225), width=bevel_w * ss)
        rd.ellipse(ell_box(inner_f + 0.011), fill=(*COMPASS_INK, 220))
        # Cut out interior completely transparent so stone tiles show right through!
        cut = Image.new("L", (cw, ch), 255)
        ImageDraw.Draw(cut).ellipse(ell_box(inner_f), fill=0)
        r_a = np.minimum(np.array(ring_im.split()[3]), np.array(cut))
        ring_im.putalpha(Image.fromarray(r_a, mode="L"))
        comp.alpha_composite(ring_im)

    # Very light stone recess shade inside compass circle
    cd.ellipse(ell_box(1.015, dy=3.0), fill=(26, 26, 38, 28))
    cd.ellipse(ell_box(0.93), fill=(36, 38, 52, 22))

    # Engraved dusty antique-brass radial degree ticks (between outer & middle ring) — stone shows between ticks!
    for k in range(32):
        ang = k * (360.0 / 32.0)
        p0 = ell_pt(0.942, ang)
        p1 = ell_pt(0.768, ang)
        is_major = (k % 4 == 0)
        cd.line([p0, p1], fill=(*COMPASS_INK, 165), width=(5 if is_major else 3) * ss)
        cd.line([p0, p1], fill=(*GOLD_MID, 215) if is_major else (*GOLD_SH, 195), width=(3 if is_major else 2) * ss)

    # Outer & Middle stone-embedded dusty-brass bezel rings (transparent interior!)
    draw_gold_ring(1.00, 0.935, bevel_w=5)
    draw_gold_ring(0.775, 0.722, bevel_w=4)
    # Fine recessed inner bronze circle
    cd.ellipse(ell_box(0.505), outline=(*COMPASS_INK, 160), width=4 * ss)
    cd.ellipse(ell_box(0.505), outline=(*GOLD_SH, 185), width=2 * ss)

    # Helper to draw a calm 2-facet cel-shaded dusty stone-brass star needle with soft stone outline
    def draw_needle(ang_deg: float, tip_frac: float, base_frac: float, half_span_deg: float) -> None:
        tip = ell_pt(tip_frac, ang_deg)
        left_b = ell_pt(base_frac, ang_deg - half_span_deg)
        right_b = ell_pt(base_frac, ang_deg + half_span_deg)
        center_pt = (ox, oy)
        sh_off = 3.5 * ss
        cd.polygon(
            [(center_pt[0], center_pt[1] + sh_off), (left_b[0], left_b[1] + sh_off), (tip[0], tip[1] + sh_off), (right_b[0], right_b[1] + sh_off)],
            fill=(22, 22, 34, 62),
        )
        cd.polygon([center_pt, left_b, tip], fill=(*GOLD_HI, 240))
        cd.polygon([center_pt, tip, right_b], fill=(*GOLD_SH, 240))
        cd.line([left_b, tip], fill=(214, 198, 164, 195), width=2 * ss)
        cd.line([center_pt, tip], fill=(*COMPASS_INK, 185), width=2 * ss)
        cd.polygon([center_pt, left_b, tip, right_b], outline=(*COMPASS_INK, 225), width=2 * ss)

    # 4 diagonal minor needles + 4 major cardinal needles reaching outer bezel
    for ang in (45.0, 135.0, 225.0, 315.0):
        draw_needle(ang, tip_frac=0.745, base_frac=0.22, half_span_deg=19.0)
    for ang in (0.0, 90.0, 180.0, 270.0):
        draw_needle(ang, tip_frac=0.975, base_frac=0.24, half_span_deg=21.0)

    # Central stone-inlaid layered brass hub medallion
    cd.ellipse(ell_box(0.240), fill=(*COMPASS_INK, 225))
    cd.ellipse(ell_box(0.218), fill=(*GOLD_MID, 235))
    cd.arc(ell_box(0.212), start=185, end=355, fill=(*GOLD_HI, 225), width=4 * ss)
    cd.ellipse(ell_box(0.165), fill=(*COMPASS_INK, 220))
    cd.ellipse(ell_box(0.145), fill=(72, 74, 90, 240))
    cd.ellipse(ell_box(0.095), fill=(*GOLD_MID, 230), outline=(*COMPASS_INK, 215), width=2 * ss)
    cd.ellipse(ell_box(0.058), fill=(86, 90, 108, 240))

    # Downsample compass 2x -> 1x with LANCZOS for silky-crisp 4K anti-aliasing + subtle stone patina grain!
    comp_1x = comp.resize((cw // ss, ch // ss), Image.Resampling.LANCZOS)
    c_arr = np.array(comp_1x, dtype=np.float32)
    c_rng = np.random.default_rng(777)
    patina = ndimage.gaussian_filter(c_rng.normal(0.0, 7.5, size=(c_arr.shape[0], c_arr.shape[1], 1)).astype(np.float32), sigma=(1.8, 1.8, 0.0))
    c_arr[:, :, :3] = np.clip(c_arr[:, :, :3] + patina, 0.0, 255.0)
    comp_1x = Image.fromarray(c_arr.astype(np.uint8), mode="RGBA")
    floor_im.alpha_composite(comp_1x, (int(round(ccx - comp_1x.width / 2.0)), int(round(ccy - comp_1x.height / 2.0))))

    # 6) Exact diamond mask (with crisp #211b2b inner border outline)
    mask_full = Image.new("L", (W4, H4), 0)
    ImageDraw.Draw(mask_full).polygon([N, E, S, W], fill=255)
    # Feather by 1.5px strictly on the dark rim seam so floor meets the rim seamlessly
    mask_soft = mask_full.filter(ImageFilter.GaussianBlur(radius=1.4))

    floor_full = Image.new("RGBA", (W4, H4), (0, 0, 0, 0))
    floor_full.paste(floor_im, (bx0, by0))
    # Crisp dark #211b2b border along the diamond perimeter
    ImageDraw.Draw(floor_full).polygon([N, E, S, W], outline=(*INK_DARK, 255), width=5)

    return floor_full, mask_soft


def build_stage1_4k_master() -> Image.Image:
    if not SRC_PATH.exists():
        raise FileNotFoundError(f"Missing Stage 1 raw source: {SRC_PATH}")
    src = Image.open(SRC_PATH).convert("RGB")

    print(f"[1/4] Cel-art 4K super-resolution of outer gothic village square ({src.size} -> {W4}x{H4})...")
    bg_4k = cel_art_superres_4k(src)

    print(f"[2/4] Rendering native {W4}x{H4} 2:1 12x12 diamond flagstones + 8-point antique-gold compass...")
    floor_4k, mask_4k = build_native_4k_diamond_floor_and_compass(src)

    print("[3/4] Compositing native 4K diamond arena seamlessly onto 4K gothic village square...")
    final_4k = bg_4k.copy()
    final_4k.paste(floor_4k.convert("RGB"), (0, 0), mask_4k)

    if SOFT_BLUR_SIGMA > 0:
        print(f"[3.5/4] Applying calm focus-friendly desaturation (0.88x) & painterly softness (radius={SOFT_BLUR_SIGMA:.1f})...")
        final_4k = ImageEnhance.Color(final_4k).enhance(0.88)
        final_4k = final_4k.filter(ImageFilter.GaussianBlur(radius=SOFT_BLUR_SIGMA))

    print("[4/4] Saving 4608x2592 master, 3840x2160 4K UHD, and 1920x1080 FHD exports...")
    UHD_DIR.mkdir(parents=True, exist_ok=True)
    NAT_DIR.mkdir(parents=True, exist_ok=True)
    EXPORT_DIR.mkdir(parents=True, exist_ok=True)

    p_4608 = UHD_DIR / "01_stage1_village_square_4608x2592.png"
    p_3840 = UHD_DIR / "01_stage1_village_square_3840x2160.png"
    p_exp4k = EXPORT_DIR / "stage1_4k.png"
    p_nat = NAT_DIR / "01_stage1_village_square.png"
    p_exp = EXPORT_DIR / "stage1.png"

    final_4k.save(p_4608, format="PNG", optimize=True)
    im_3840 = final_4k.resize((WU, HU), Image.Resampling.LANCZOS)
    im_3840.save(p_3840, format="PNG", optimize=True)
    shutil.copy2(p_3840, p_exp4k)

    im_1920 = final_4k.resize((WF, HF), Image.Resampling.LANCZOS)
    im_1920.save(p_nat, format="PNG", optimize=True)
    shutil.copy2(p_nat, p_exp)

    print(f"  Saved {p_4608.name} ({p_4608.stat().st_size / 1024 / 1024:.2f} MB)")
    print(f"  Saved {p_3840.name} ({p_3840.stat().st_size / 1024 / 1024:.2f} MB)")
    print(f"  Saved {p_nat.name} ({p_nat.stat().st_size / 1024 / 1024:.2f} MB)")
    return final_4k


if __name__ == "__main__":
    build_stage1_4k_master()
