"""
Stage 2 Flora Gear Hard — True Dual-Layer Pixel Animation Builder
Separates the approved 128x128 Flora Gear Hard sprite into two independent pixel-art layers:
  1. Parts/01_body/     : Scissors-free 4-legged porcelain body (Front & Back, 4-Dir)
                          with seamless pixel-art reconstruction behind the removed scissors,
                          plus independent Body animations:
                            - Idle-4F         (breathing torso, pulsing glass flower core, swaying ribbons)
                            - Walk-4F         (true 4-leg alternating quadruped spider gait, zero tearing!)
                            - Attack-Lunge-6F (coil crouch -> predatory forward lunge -> recover)
  2. Parts/02_scissors/ : Standalone giant articulated mechanical garden shears (Front & Back, 4-Dir)
                          aligned to the exact same 128x128 canvas & foot pivot (64, 118),
                          plus hinge pivot metadata & independent Scissors animations:
                            - Native-128px    (ready / open / closed blade states)
                            - Idle-4F         (independent menacing ready-snip & sliding blade gleam)
                            - Walk-4F         (independent predatory rhythmic chomp-sway)
                            - Attack-Snip-6F  (wide open -> golden glint -> violent cross-snap + spark!)
  3. Composite Outputs  : Upgrades Stage2-FloraGear-Sephiria/02_hard/{Idle-4F, Walk-4F} and adds
                          Attack-Snip-6F by layering Body + Scissors cleanly at pixel parity!
  4. Split Previews     : Preview-FloraHard-BodyVsScissors-Split.png &
                          Preview-FloraHard-DualLayer-Demo.gif (showing Body | Scissors | Composite!)
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw

REPO_ROOT = Path(__file__).resolve().parents[3]
S1_TOOLS = REPO_ROOT / "Boss-Production" / "Stage1-Guardian-Sephiria" / "tools"
sys.path.insert(0, str(S1_TOOLS))

import build_stage1_5proposals as p5
import build_stage1_official_p4 as p4
import stage1_sprites as sp

STAGE2_HARD = REPO_ROOT / "Boss-Production" / "Stage2-FloraGear-Sephiria" / "02_hard"
NATIVE_DIR = STAGE2_HARD / "Native-128px"
PARTS_DIR = STAGE2_HARD / "Parts"
BODY_DIR = PARTS_DIR / "01_body"
SCIS_DIR = PARTS_DIR / "02_scissors"

CANVAS = 128
FOOT_X, FOOT_Y = 64, 118
FRONT_HINGE = (73, 90)
BACK_HINGE = (94, 68)

IDLE_FPS = 5.0
WALK_FPS = 6.0
ATTACK_FPS = 8.0

# Exact Flora Gear Hard palette colors (sampled directly from s2_flora_hard_front_right.png)
OUTLINE   = (35, 29, 44, 255)      # #231d2c
OUTLINE_B = (59, 45, 48, 255)      # #3b2d30
IVORY_HI  = (242, 227, 203, 255)   # #f2e3cb
IVORY_MID = (236, 219, 193, 255)   # #ecdbc1
IVORY_SH  = (203, 177, 160, 255)   # #cbb1a0
IVORY_DK  = (183, 156, 148, 255)   # #b79c94
IVORY_DDK = (148, 121, 114, 255)   # #947972
GOLD_HI   = (245, 222, 156, 255)   # bright specular gold
GOLD_LT   = (224, 179, 107, 255)   # #e0b36b
GOLD_MID  = (201, 153, 94, 255)    # #c9995e
GOLD_DK   = (167, 124, 86, 255)    # #a77c56
GOLD_SH   = (147, 102, 63, 255)    # #93663f
BRONZE_DK = (107, 78, 65, 255)     # #6b4e41
TEAL_LT   = (65, 104, 103, 255)    # #416867
TEAL_MID  = (47, 74, 82, 255)      # #2f4a52
TEAL_DK   = (40, 57, 71, 255)      # #283947
GLEAM_W   = (255, 252, 238, 255)   # crisp blade glint white
SPARK_G   = (255, 232, 142, 255)   # snap spark gold
CORE_GLOW = (176, 226, 214, 255)   # glass terrarium pulse teal-white


def poly_mask(shape_hw: tuple[int, int], pts: list[tuple[int, int]]) -> np.ndarray:
    im = Image.new("L", (shape_hw[1], shape_hw[0]), 0)
    ImageDraw.Draw(im).polygon(pts, fill=255)
    return np.array(im) > 0


def disk_mask(shape_hw: tuple[int, int], cx: float, cy: float, r: float) -> np.ndarray:
    yy, xx = np.mgrid[0:shape_hw[0], 0:shape_hw[1]]
    return (xx - cx) ** 2 + (yy - cy) ** 2 <= r * r


def add_crisp_outline(arr: np.ndarray, outline_rgba=OUTLINE) -> np.ndarray:
    """Ensure every opaque pixel has clean 4-connected dark pixel outline where transparent borders exist."""
    out = arr.copy()
    a = out[:, :, 3] > 0
    h, w = a.shape
    # Check 4-neighbors of transparent pixels
    dil = np.zeros_like(a)
    dil[1:, :] |= a[:-1, :]
    dil[:-1, :] |= a[1:, :]
    dil[:, 1:] |= a[:, :-1]
    dil[:, :-1] |= a[:, 1:]
    border = dil & (~a)
    # Only add outline if adjacent opaque pixel isn't already very dark outline
    lum = (0.299 * out[:, :, 0] + 0.587 * out[:, :, 1] + 0.114 * out[:, :, 2])
    bright_opaque = a & (lum > 72)
    bdil = np.zeros_like(a)
    bdil[1:, :] |= bright_opaque[:-1, :]
    bdil[:-1, :] |= bright_opaque[1:, :]
    bdil[:, 1:] |= bright_opaque[:, :-1]
    bdil[:, :-1] |= bright_opaque[:, 1:]
    place = border & bdil
    out[place] = outline_rgba
    return out


def remove_orphan_specks(arr: np.ndarray, min_neighbors: int = 2) -> np.ndarray:
    out = arr.copy()
    a = (out[:, :, 3] > 0).astype(np.int32)
    nbr = np.zeros_like(a)
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            if dy == 0 and dx == 0:
                continue
            ys = slice(max(0, dy), a.shape[0] + min(0, dy))
            xs = slice(max(0, dx), a.shape[1] + min(0, dx))
            yt = slice(max(0, -dy), a.shape[0] + min(0, -dy))
            xt = slice(max(0, -dx), a.shape[1] + min(0, -dx))
            nbr[yt, xt] += a[ys, xs]
    specks = (a == 1) & (nbr < min_neighbors)
    out[specks] = (0, 0, 0, 0)
    return out


def rotate_part_pixel_nearest(part: np.ndarray, cx: float, cy: float, angle_deg: float, dx: float = 0.0, dy: float = 0.0) -> np.ndarray:
    """
    Crisp pixel-art rotation using inverse-mapping nearest neighbor around (cx, cy),
    followed by 1px isolated-gap fill (only fills transparent pixel surrounded on 3+ sides)
    so rotated pixel blades stay solid and razor-sharp without blurry anti-aliasing.
    """
    h, w, _ = part.shape
    out = np.zeros_like(part)
    rad = math.radians(angle_deg)
    ca, sa = math.cos(rad), math.sin(rad)

    yy, xx = np.mgrid[0:h, 0:w]
    tx = xx - (cx + dx)
    ty = yy - (cy + dy)
    # Inverse rotation
    sx = np.rint(ca * tx + sa * ty + cx).astype(np.int32)
    sy = np.rint(-sa * tx + ca * ty + cy).astype(np.int32)
    valid = (sx >= 0) & (sx < w) & (sy >= 0) & (sy < h)
    out[valid] = part[sy[valid], sx[valid]]

    # Fill 1px pinholes created by nearest rotation (only if >=3 of 4 cardinal neighbors are opaque)
    a = (out[:, :, 3] > 0).astype(np.int32)
    c4 = np.zeros_like(a)
    c4[1:-1, 1:-1] = a[:-2, 1:-1] + a[2:, 1:-1] + a[1:-1, :-2] + a[1:-1, 2:]
    holes = (a == 0) & (c4 >= 3)
    hy, hx = np.where(holes)
    for y, x in zip(hy, hx):
        for ny, nx in ((y - 1, x), (y + 1, x), (y, x - 1), (y, x + 1)):
            if out[ny, nx, 3] > 0:
                out[y, x] = out[ny, nx]
                break
    return out


def shift_region(src: np.ndarray, mask: np.ndarray, dx: int, dy: int) -> np.ndarray:
    h, w, _ = src.shape
    out = np.zeros_like(src)
    ys, xs = np.where(mask & (src[:, :, 3] > 0))
    ny = ys + dy
    nx = xs + dx
    ok = (ny >= 0) & (ny < h) & (nx >= 0) & (nx < w)
    out[ny[ok], nx[ok]] = src[ys[ok], xs[ok]]
    return out


def composite_over(dst: np.ndarray, src: np.ndarray) -> np.ndarray:
    out = dst.copy()
    m = src[:, :, 3] > 0
    out[m] = src[m]
    return out


# =============================================================================
# 1. FRONT VIEW DECOMPOSITION (Body-Only + Articulated Scissors Parts)
# =============================================================================
def decompose_front(fr_im: Image.Image) -> dict:
    """
    Decomposes approved s2_flora_hard_front_right.png (128x128) into:
      - body_base: 100% seamless scissors-free 4-legged porcelain body
      - scis_left: Left scissor handle arch + left razor blade (pivots around FRONT_HINGE)
      - scis_right: Right scissor handle arch + right razor blade (pivots around FRONT_HINGE)
      - scis_hinge: Central golden clockwork gear disc at FRONT_HINGE (73, 90)
      - scis_ready: Full assembled scissors in default ready pose
    """
    arr = np.array(fr_im.convert("RGBA"))
    H, W = arr.shape[:2]

    # Classify warm-gold & bright-ivory blade pixels vs dark teal apron & cool-gray porcelain legs
    r = arr[:, :, 0].astype(np.int32)
    g = arr[:, :, 1].astype(np.int32)
    b = arr[:, :, 2].astype(np.int32)
    a = arr[:, :, 3] > 0
    is_teal = a & (b >= r + 4) & (g >= r + 4)  # teal apron flaps (#416867, #2f4a52, #283947)

    # Precise polygons verified directly from grid_s2_flora_hard_front_right.png:
    # 1) Central golden gear hinge disc at (73, 90)
    hinge_m = a & disk_mask((H, W), 73.0, 90.0, 5.2)

    # 2) Left blade (tightly hugging ONLY the sharp ivory-gold blade wedge, excluding rear leg shadow below!)
    left_blade_poly = poly_mask((H, W), [
        (56, 87), (69, 86), (69, 92), (61, 96), (51, 104), (44, 109),
        (42, 107), (47, 98), (52, 92)
    ])
    # 3) Left arched golden handle (from left fist grip (38,80) curving down-right into hinge (68,89))
    left_handle_poly = poly_mask((H, W), [
        (38, 79), (43, 79), (53, 84), (69, 85), (69, 91),
        (52, 90), (43, 87), (38, 84)
    ])
    left_scis_m = a & (left_blade_poly | left_handle_poly) & (~hinge_m) & (~is_teal)

    # 4) Right blade (tightly hugging ONLY the sharp ivory-gold blade wedge)
    right_blade_poly = poly_mask((H, W), [
        (78, 86), (92, 87), (102, 95), (109, 106), (108, 108),
        (98, 101), (89, 95), (78, 92)
    ])
    # 5) Right arched golden handle (from hinge (78,89) curving up-right to right fist grip (102,76))
    right_handle_poly = poly_mask((H, W), [
        (78, 85), (90, 82), (96, 76), (102, 75), (104, 81),
        (98, 87), (90, 90), (78, 91)
    ])
    right_scis_m = a & (right_blade_poly | right_handle_poly) & (~hinge_m) & (~is_teal)

    # Remove any dark-brown rear-leg pixels accidentally inside blade polygons (blades are bright ivory/gold!)
    is_blade_or_gold = (r >= 135) & (g >= 95)
    left_scis_m &= (is_blade_or_gold | (a & (r < 65) & (g < 55)))  # keep blade/gold + its crisp dark outline
    right_scis_m &= (is_blade_or_gold | (a & (r < 65) & (g < 55)))

    # Protect the left and right forearm fists so arms stay on the Body layer!
    left_fist_keep = poly_mask((H, W), [(31, 72), (40, 72), (40, 83), (33, 83), (31, 78)])
    right_fist_keep = poly_mask((H, W), [(96, 71), (106, 71), (106, 82), (96, 82)])
    left_scis_m &= ~left_fist_keep
    right_scis_m &= ~right_fist_keep

    # Separate handles from blades too so during big scissor snaps the blades can swing wide/crossed
    # while handles track naturally within the boss's arm grip span!
    left_blade_only = left_scis_m & poly_mask((H, W), [(40, 88), (69, 86), (69, 94), (44, 111), (40, 106)])
    left_handle_only = left_scis_m & (~left_blade_only)
    right_blade_only = right_scis_m & poly_mask((H, W), [(78, 86), (111, 92), (111, 110), (78, 94)])
    right_handle_only = right_scis_m & (~right_blade_only)

    def _clean_part(m: np.ndarray) -> np.ndarray:
        p = np.zeros_like(arr)
        p[m] = arr[m]
        return add_crisp_outline(remove_orphan_specks(p, min_neighbors=2))

    scis_left_blade   = _clean_part(left_blade_only)
    scis_left_handle  = _clean_part(left_handle_only)
    scis_right_blade  = _clean_part(right_blade_only)
    scis_right_handle = _clean_part(right_handle_only)
    scis_hinge        = _clean_part(hinge_m)

    # Also keep combined left/right for ready export
    scis_left = composite_over(scis_left_handle, scis_left_blade)
    scis_right = composite_over(scis_right_handle, scis_right_blade)

    # Build Scissors-free Body Base and hand-paint occluded chest/apron/legs organically!
    scis_all_m = left_scis_m | right_scis_m | hinge_m
    body = arr.copy()
    body[scis_all_m] = (0, 0, 0, 0)
    # Clean stray detached handle whisker near right wrist (x=91..97, y=76..83)
    whisker_m = poly_mask((H, W), [(90, 77), (97, 77), (97, 83), (90, 83)])
    body[whisker_m] = (0, 0, 0, 0)

    b_im = Image.fromarray(body, "RGBA")
    bd = ImageDraw.Draw(b_im)

    # 1. Rounded porcelain waist/pelvis belt under glass flower core (x=61..77, y=82..89)
    bd.polygon([(60, 82), (78, 82), (76, 89), (62, 89)], fill=IVORY_DK, outline=OUTLINE)
    bd.rectangle([63, 83, 75, 86], fill=GOLD_MID)
    bd.rectangle([66, 84, 72, 85], fill=GOLD_LT)
    bd.line([(63, 87), (75, 87)], fill=BRONZE_DK)

    # 2. Center teal apron flap continuing seamlessly down to visible pointed tip (x=64..73, y=87..96)
    bd.polygon([(64, 87), (73, 87), (74, 96), (64, 96)], fill=TEAL_LT)
    bd.line([(64, 87), (64, 96)], fill=OUTLINE)
    bd.line([(73, 87), (73, 96)], fill=OUTLINE)
    bd.line([(65, 88), (65, 95)], fill=GOLD_MID)
    bd.line([(72, 88), (72, 95)], fill=GOLD_MID)
    bd.rectangle([67, 89, 70, 94], fill=TEAL_MID)
    bd.point((68, 92), fill=GOLD_LT)

    # 3. Organic tapered front-left leg matching the right leg's rounded porcelain armor!
    # Upper rounded thigh (46..54, 84..93)
    bd.polygon([(46, 84), (54, 85), (53, 93), (45, 93)], fill=IVORY_SH, outline=OUTLINE)
    bd.polygon([(47, 85), (52, 86), (51, 92), (47, 92)], fill=IVORY_MID)
    bd.line([(48, 86), (48, 91)], fill=IVORY_HI)
    # Recessed gold-bronze mechanical knee joint (45..52, 92..97)
    bd.ellipse([44, 91, 52, 97], fill=IVORY_MID, outline=OUTLINE)
    bd.rectangle([46, 92, 50, 95], fill=IVORY_HI)
    bd.line([(45, 96), (51, 96)], fill=GOLD_DK)
    # Tapered lower shin curving gracefully into the ankle (43..51, 97..108)
    bd.polygon([(45, 97), (51, 97), (49, 107), (42, 107)], fill=IVORY_SH, outline=OUTLINE)
    bd.polygon([(46, 98), (50, 98), (48, 106), (44, 106)], fill=IVORY_MID)
    bd.line([(45, 99), (44, 105)], fill=IVORY_HI)
    bd.line([(49, 99), (48, 105)], fill=IVORY_DK)
    bd.rectangle([44, 104, 48, 106], fill=GOLD_DK)

    # 4. Left-side teal apron flap behind left handle (x=37..45, y=83..92)
    bd.polygon([(38, 83), (45, 84), (44, 92), (37, 90)], fill=TEAL_LT, outline=OUTLINE)
    bd.line([(39, 84), (44, 85)], fill=GOLD_MID)
    bd.rectangle([40, 86, 43, 90], fill=TEAL_MID)

    # 5. Rear-center shadow leg behind left blade (tapered, darker shaded to recede into depth!)
    bd.polygon([(55, 90), (61, 90), (62, 101), (56, 101)], fill=IVORY_DDK, outline=OUTLINE)
    bd.line([(57, 92), (58, 99)], fill=IVORY_DK)
    bd.rectangle([57, 96, 60, 98], fill=BRONZE_DK)

    # 6. Right-front rounded thigh & knee joint (x=76..86, y=84..96)
    bd.polygon([(76, 84), (85, 85), (86, 94), (77, 94)], fill=IVORY_SH, outline=OUTLINE)
    bd.polygon([(78, 86), (83, 86), (84, 93), (79, 93)], fill=IVORY_MID)
    bd.ellipse([78, 91, 86, 97], fill=IVORY_MID, outline=OUTLINE)
    bd.rectangle([80, 92, 84, 95], fill=IVORY_HI)
    bd.point((85, 95), fill=GOLD_DK)

    # 7. Right-side teal apron flap behind right blade/handle (x=84..91, y=83..94)
    bd.polygon([(83, 83), (89, 84), (91, 94), (85, 94)], fill=TEAL_LT, outline=OUTLINE)
    bd.line([(88, 85), (90, 93)], fill=GOLD_MID)
    bd.rectangle([85, 86, 88, 92], fill=TEAL_MID)
    bd.point((87, 90), fill=GOLD_LT)

    # 8. Clean empty gripping fists on both mechanical arms!
    bd.ellipse([33, 76, 40, 83], fill=IVORY_MID, outline=OUTLINE)
    bd.rectangle([34, 78, 38, 80], fill=IVORY_HI)
    bd.line([(35, 81), (39, 81)], fill=GOLD_DK)
    bd.ellipse([98, 73, 105, 80], fill=IVORY_MID, outline=OUTLINE)
    bd.rectangle([99, 75, 103, 77], fill=IVORY_HI)
    bd.line([(99, 78), (104, 78)], fill=GOLD_DK)

    body_rebuilt = np.array(b_im)
    orig_body_keep = a & (~scis_all_m) & (~whisker_m)
    gap_dil = np.zeros_like(scis_all_m)
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            ys = slice(max(0, dy), H + min(0, dy))
            xs = slice(max(0, dx), W + min(0, dx))
            yt = slice(max(0, -dy), H + min(0, -dy))
            xt = slice(max(0, -dx), W + min(0, -dx))
            gap_dil[yt, xt] |= scis_all_m[ys, xs]
    strict_orig = orig_body_keep & (~gap_dil)
    body_rebuilt[strict_orig] = arr[strict_orig]
    body_rebuilt = add_crisp_outline(remove_orphan_specks(body_rebuilt))

    scis_ready = composite_over(composite_over(scis_left, scis_right), scis_hinge)

    return {
        "body": body_rebuilt,
        "scis_left": scis_left,
        "scis_right": scis_right,
        "scis_left_blade": scis_left_blade,
        "scis_left_handle": scis_left_handle,
        "scis_right_blade": scis_right_blade,
        "scis_right_handle": scis_right_handle,
        "scis_hinge": scis_hinge,
        "scis_ready": scis_ready,
    }


# =============================================================================
# 2. BACK VIEW DECOMPOSITION (Body-Only + Articulated Back-Profile Scissors)
# =============================================================================
def decompose_back(br_im: Image.Image) -> dict:
    """
    Decomposes approved s2_flora_hard_back_right.png (128x128) into:
      - body_base: Scissors-free back-view quadruped body
      - scis_upper: Upper scissor blade sticking right-upward from hinge (94, 68)
      - scis_lower: Lower scissor blade sticking right-downward from hinge (94, 68)
      - scis_frame: Curved golden scissor guard/handle at (80..105, 58..85)
    """
    arr = np.array(br_im.convert("RGBA"))
    H, W = arr.shape[:2]
    a = arr[:, :, 3] > 0

    # Back-view scissors live cleanly on the right side (x >= 79, y = 53..86),
    # EXCEPT the white/ivory porcelain forearm cuff & fist at x=78..97, y=71..84!
    forearm_keep = poly_mask((H, W), [
        (76, 67), (87, 68), (96, 72), (98, 79), (94, 84), (83, 84), (77, 77)
    ])
    shoulder_keep = poly_mask((H, W), [
        (70, 56), (80, 57), (83, 66), (78, 72), (72, 66)
    ])

    # Entire scissors silhouette on back view
    scis_back_poly = poly_mask((H, W), [
        (80, 57), (90, 52), (96, 53), (95, 61), (109, 57), (112, 63),
        (106, 68), (112, 74), (108, 78), (106, 85), (96, 86), (95, 76),
        (86, 70), (79, 64)
    ])
    scis_all_m = a & scis_back_poly & (~forearm_keep) & (~shoulder_keep)

    # Split back scissors into Upper Blade, Lower Blade, and Golden Guard Frame
    upper_blade_m = scis_all_m & poly_mask((H, W), [
        (82, 56), (95, 52), (111, 56), (111, 67), (95, 67), (84, 63)
    ])
    lower_blade_m = scis_all_m & poly_mask((H, W), [
        (93, 66), (111, 68), (112, 77), (105, 78), (94, 73)
    ]) & (~upper_blade_m)
    frame_m = scis_all_m & (~upper_blade_m) & (~lower_blade_m)

    scis_upper = np.zeros_like(arr); scis_upper[upper_blade_m] = arr[upper_blade_m]
    scis_lower = np.zeros_like(arr); scis_lower[lower_blade_m] = arr[lower_blade_m]
    scis_frame = np.zeros_like(arr); scis_frame[frame_m] = arr[frame_m]

    scis_upper = add_crisp_outline(remove_orphan_specks(scis_upper))
    scis_lower = add_crisp_outline(remove_orphan_specks(scis_lower))
    scis_frame = add_crisp_outline(remove_orphan_specks(scis_frame))
    scis_ready = composite_over(composite_over(scis_frame, scis_lower), scis_upper)

    # Clean Body-only Back View
    body = arr.copy()
    body[scis_all_m] = (0, 0, 0, 0)
    # Cleanly close right fist edge where golden handle detached
    b_im = Image.fromarray(body, "RGBA")
    bd = ImageDraw.Draw(b_im)
    bd.ellipse([91, 73, 98, 81], fill=IVORY_MID, outline=OUTLINE)
    bd.rectangle([92, 75, 96, 79], fill=IVORY_HI)
    body_rebuilt = np.array(b_im)
    orig_keep = a & (~scis_all_m) & (~poly_mask((H, W), [(92, 73), (99, 73), (99, 82), (92, 82)]))
    body_rebuilt[orig_keep] = arr[orig_keep]
    body_rebuilt = add_crisp_outline(remove_orphan_specks(body_rebuilt))

    return {
        "body": body_rebuilt,
        "scis_upper": scis_upper,
        "scis_lower": scis_lower,
        "scis_frame": scis_frame,
        "scis_ready": scis_ready,
    }


# =============================================================================
# 3. INDEPENDENT BODY ANIMATIONS (Idle-4F, Quadruped Walk-4F, Lunge-6F)
# =============================================================================
def _animate_glass_core(arr: np.ndarray, fi: int, is_front: bool) -> np.ndarray:
    """Subtle living pixel-art glow & rising golden pollen motes inside Flora's chest terrarium."""
    if not is_front:
        return arr
    out = arr.copy()
    # Terrarium glass area: x=66..74, y=67..80
    # Frame-dependent sparkle dots (subtle 1-2px luminous gold/teal pulses)
    sparks = [
        [(69, 75, GOLD_HI), (72, 72, CORE_GLOW)],
        [(69, 73, GLEAM_W), (71, 71, GOLD_HI), (68, 76, CORE_GLOW)],
        [(70, 71, GOLD_HI), (72, 74, CORE_GLOW)],
        [(68, 74, CORE_GLOW), (71, 76, GOLD_LT)],
    ][fi % 4]
    for sx, sy, col in sparks:
        if 0 <= sy < out.shape[0] and 0 <= sx < out.shape[1] and out[sy, sx, 3] > 0:
            out[sy, sx] = col
    return out


def make_body_idle_frames(body: np.ndarray, is_front: bool) -> list[np.ndarray]:
    """
    4-frame independent Body Idle animation:
      - 4 legs stay planted solidly on the ground (y >= 92)
      - Upper torso, head, arms breathe softly (+0, +1, +1, +0 px Y)
      - Back spool & curling teal ribbons sway with a 1-frame phase delay (floating silk feel!)
      - Glass terrarium flower core subtly pulses with tiny gold/teal sparkles
    """
    H, W = body.shape[:2]
    a = body[:, :, 3] > 0
    ribbons_m = a & (np.arange(H)[:, None] <= 49) & (
        (np.arange(W)[None, :] <= 52) | (np.arange(W)[None, :] >= 70)
    )
    torso_m = a & (np.arange(H)[:, None] < 92) & (~ribbons_m)
    legs_m = a & (np.arange(H)[:, None] >= 92)

    torso_dy = [0, 1, 1, 0]
    rib_dx_l = [0, -1, 0, 1]
    rib_dx_r = [0, 1, 0, -1]
    rib_dy   = [0, 0, 1, 1]

    frames = []
    for fi in range(4):
        canvas = np.zeros_like(body)
        # 1) Grounded legs
        canvas = composite_over(canvas, shift_region(body, legs_m, 0, 0))
        # 2) Ribbons (behind/above shoulders, independent soft flutter)
        rib_l_m = ribbons_m & (np.arange(W)[None, :] < 64)
        rib_r_m = ribbons_m & (np.arange(W)[None, :] >= 64)
        canvas = composite_over(canvas, shift_region(body, rib_l_m, rib_dx_l[fi], rib_dy[fi]))
        canvas = composite_over(canvas, shift_region(body, rib_r_m, rib_dx_r[fi], rib_dy[fi]))
        # 3) Breathing torso + arms + head + spool
        canvas = composite_over(canvas, shift_region(body, torso_m, 0, torso_dy[fi]))
        # 4) Seam bridge at waist if torso shifted down/up
        canvas = _animate_glass_core(canvas, fi, is_front)
        frames.append(add_crisp_outline(canvas))
    return frames


def make_body_walk_frames(body: np.ndarray, is_front: bool) -> list[np.ndarray]:
    """
    4-frame TRUE QUADRUPED (4-Leg Alternating) Body Walk animation — ZERO vertical slicing seams!
    Uses explicit anatomical masks for each of the 4 mechanical legs + abdomen + torso + ribbons:
      - Frame 0: Neutral stride prep
      - Frame 1: Diagonal Pair A lifts & strides forward, Pair B plants & pushes back, torso dips +1px
      - Frame 2: Passing stride (torso lifts -1px, ribbons trail)
      - Frame 3: Diagonal Pair B lifts & strides forward, Pair A plants & pushes back, torso dips +1px
    """
    H, W = body.shape[:2]
    a = body[:, :, 3] > 0

    if is_front:
        leg1 = a & poly_mask((H, W), [(18, 86), (37, 86), (36, 115), (18, 115)])  # Far-left rear leg
        leg2 = a & poly_mask((H, W), [(37, 90), (55, 90), (54, 122), (35, 122)])  # Front-left main leg
        leg3 = a & poly_mask((H, W), [(55, 95), (68, 95), (68, 115), (55, 115)])  # Rear-center back leg
        leg4 = a & poly_mask((H, W), [(72, 90), (96, 90), (96, 118), (72, 118)])  # Front-right main leg
        legs_all = leg1 | leg2 | leg3 | leg4
        # Diagonal pairs: Pair A = (leg1, leg4), Pair B = (leg2, leg3)
        pair_a = leg1 | leg4
        pair_b = leg2 | leg3
    else:
        # Protect segmented porcelain abdomen so it moves smoothly with torso instead of getting cut by leg1/leg2!
        abdomen_keep = poly_mask((H, W), [
            (28, 73), (52, 71), (56, 86), (48, 98), (34, 105), (27, 94)
        ])
        leg1 = a & poly_mask((H, W), [(17, 94), (35, 94), (35, 116), (17, 116)]) & (~abdomen_keep)  # Far-left rear leg
        leg2 = a & poly_mask((H, W), [(45, 97), (57, 97), (57, 112), (45, 112)]) & (~abdomen_keep)  # Rear-inner leg
        leg3 = a & poly_mask((H, W), [(57, 84), (73, 84), (73, 122), (55, 122)])                     # Front-center main leg
        leg4 = a & poly_mask((H, W), [(77, 86), (102, 86), (102, 116), (77, 116)])                   # Front-right main leg
        legs_all = leg1 | leg2 | leg3 | leg4
        pair_a = leg1 | leg3
        pair_b = leg2 | leg4

    ribbons_m = a & (np.arange(H)[:, None] <= 49) & (
        (np.arange(W)[None, :] <= 52) | (np.arange(W)[None, :] >= 70)
    )
    torso_m = a & (~legs_all) & (~ribbons_m)

    # Diagonal gait motion table (dx, dy)
    pa_move = [(0, 0), (2, -3), (1, 0), (-1, 0)]
    pb_move = [(0, 0), (-1, 0), (1, 0), (2, -3)]
    torso_mv = [(0, 0), (1, 1), (0, -1), (1, 1)]
    rib_mv   = [(0, 0), (-1, 2), (0, -1), (-1, 2)]

    frames = []
    for fi in range(4):
        canvas = np.zeros_like(body)
        # Back ribbons first
        canvas = composite_over(canvas, shift_region(body, ribbons_m, rib_mv[fi][0], rib_mv[fi][1]))
        # Planted leg pair first, then lifted leg pair
        if fi == 1:
            canvas = composite_over(canvas, shift_region(body, pair_b, pb_move[fi][0], pb_move[fi][1]))
            canvas = composite_over(canvas, shift_region(body, pair_a, pa_move[fi][0], pa_move[fi][1]))
        else:
            canvas = composite_over(canvas, shift_region(body, pair_a, pa_move[fi][0], pa_move[fi][1]))
            canvas = composite_over(canvas, shift_region(body, pair_b, pb_move[fi][0], pb_move[fi][1]))
        # Upper torso & apron flaps overlap hip joints cleanly (hides leg lift joins!)
        canvas = composite_over(canvas, shift_region(body, torso_m, torso_mv[fi][0], torso_mv[fi][1]))
        canvas = _animate_glass_core(canvas, fi, is_front)
        frames.append(add_crisp_outline(canvas))
    return frames


def make_body_lunge_frames(body: np.ndarray, is_front: bool) -> list[np.ndarray]:
    """
    6-frame Body Attack-Lunge animation (paired with Scissors Attack-Snip-6F, or played independently!):
      f0: Coil back & crouch (+1px down, -2px back)
      f1: Max tension coil (+2px down, -3px back, ribbons whipped back)
      f2: Explosive forward lunge (-2px up, +4px forward)
      f3: Clamping follow-through (+2px down, +3px forward)
      f4: Recoil brace (+1px down, +1px forward)
      f5: Return to ready stance (0, 0)
    """
    H, W = body.shape[:2]
    a = body[:, :, 3] > 0
    legs_m = a & (np.arange(H)[:, None] >= 94)
    ribbons_m = a & (np.arange(H)[:, None] <= 49) & (
        (np.arange(W)[None, :] <= 52) | (np.arange(W)[None, :] >= 70)
    )
    torso_m = a & (~legs_m) & (~ribbons_m)

    t_off = [(-2, 1), (-3, 2), (4, -1), (3, 2), (1, 1), (0, 0)]
    r_off = [(-3, 0), (-5, 1), (1, -2), (4, 1), (2, 1), (0, 0)]
    l_off = [(0, 0), (-1, 0), (2, 0), (2, 0), (1, 0), (0, 0)]

    frames = []
    for fi in range(6):
        canvas = np.zeros_like(body)
        canvas = composite_over(canvas, shift_region(body, legs_m, l_off[fi][0], l_off[fi][1]))
        canvas = composite_over(canvas, shift_region(body, ribbons_m, r_off[fi][0], r_off[fi][1]))
        canvas = composite_over(canvas, shift_region(body, torso_m, t_off[fi][0], t_off[fi][1]))
        canvas = _animate_glass_core(canvas, fi, is_front)
        frames.append(add_crisp_outline(canvas))
    return frames


# =============================================================================
# 4. INDEPENDENT SCISSORS ANIMATIONS (Idle-4F, Walk-4F, Attack-Snip-6F)
# =============================================================================
def _draw_blade_gleam(arr: np.ndarray, pos_t: float, cx: int, cy: int, is_front: bool) -> np.ndarray:
    """Sweeps a crisp 2px white-gold specular glint across the bright ivory scissor blades."""
    out = arr.copy()
    a = out[:, :, 3] > 0
    lum = 0.299 * out[:, :, 0] + 0.587 * out[:, :, 1] + 0.114 * out[:, :, 2]
    bright_blade = a & (lum > 185)
    yy, xx = np.where(bright_blade)
    if len(xx) == 0:
        return out
    dist = np.hypot(xx - cx, yy - cy)
    target_d = 6.0 + pos_t * 28.0
    band = np.abs(dist - target_d) <= 1.8
    out[yy[band], xx[band]] = GLEAM_W
    return out


def _draw_snap_spark(arr: np.ndarray, cx: int, cy: int, radius: int, intensity: int = 1) -> np.ndarray:
    """Draws a crisp pixel-art metallic cross-slash spark when the giant scissors snap shut!"""
    im = Image.fromarray(arr, "RGBA")
    d = ImageDraw.Draw(im)
    # 4-point diamond glint + diagonal shear flash
    if intensity >= 2:
        # Dramatic X-shear slash lines right across the crossed blades
        d.line([(cx - radius, cy - radius // 2), (cx + radius, cy + radius // 2)], fill=SPARK_G, width=2)
        d.line([(cx - radius, cy + radius // 2), (cx + radius, cy - radius // 2)], fill=SPARK_G, width=2)
        d.line([(cx - radius + 2, cy - radius // 2 + 1), (cx + radius - 2, cy + radius // 2 - 1)], fill=GLEAM_W, width=1)
        d.line([(cx - radius + 2, cy + radius // 2 - 1), (cx + radius - 2, cy - radius // 2 + 1)], fill=GLEAM_W, width=1)
    # Crisp 4-point star glint at blade crossing
    d.line([(cx - radius // 2, cy), (cx + radius // 2, cy)], fill=GLEAM_W, width=1)
    d.line([(cx, cy - radius // 2), (cx, cy + radius // 2)], fill=GLEAM_W, width=1)
    d.rectangle([cx - 1, cy - 1, cx + 1, cy + 1], fill=GLEAM_W)
    return np.array(im)


def render_front_scissors_pose(
    decomp: dict,
    open_deg: float,
    dx: float = 0.0,
    dy: float = 0.0,
    gleam_t: float | None = None,
    spark_level: int = 0,
) -> np.ndarray:
    """
    Renders Front-view Scissors at any opening angle with independent blade-vs-handle leverage:
      - Blades pivot dramatically around central clockwork hinge FRONT_HINGE (73, 90):
          * open_deg > 0 (+24°) : jaws flare WIDE OPEN!
          * open_deg = 0        : default ready stance
          * open_deg < 0 (-46°) : blades violently CLAMP & CROSS PAST EACH OTHER in deadly X-shear!
      - Arched golden handles articulate smoothly at 0.25x leverage so they stay naturally gripped
        by Flora Gear's left and right mechanical hands without flying off the body!
      - Central golden clockwork gear rotates visibly in sync with blade motion!
    """
    cx, cy = FRONT_HINGE
    h_deg = open_deg * 0.22
    lh_rot = rotate_part_pixel_nearest(decomp["scis_left_handle"],  cx, cy, +h_deg, dx, dy)
    rh_rot = rotate_part_pixel_nearest(decomp["scis_right_handle"], cx, cy, -h_deg, dx, dy)
    lb_rot = rotate_part_pixel_nearest(decomp["scis_left_blade"],   cx, cy, +open_deg, dx, dy)
    rb_rot = rotate_part_pixel_nearest(decomp["scis_right_blade"],  cx, cy, -open_deg, dx, dy)
    hinge_rot = rotate_part_pixel_nearest(decomp["scis_hinge"],     cx, cy, open_deg * 1.8, dx, dy)

    # Layer handles behind blades, then overlapping blades, then central gear hinge on top!
    out = composite_over(lh_rot, rh_rot)
    # Subtle golden mechanical joint collar connecting handle roots seamlessly into gear hinge
    im_j = Image.fromarray(out, "RGBA")
    jd = ImageDraw.Draw(im_j)
    hx, hy = int(cx + dx), int(cy + dy)
    jd.line([(hx - 9, hy - 1), (hx + 9, hy - 1)], fill=GOLD_MID, width=3)
    jd.line([(hx - 8, hy - 2), (hx + 8, hy - 2)], fill=GOLD_LT, width=1)
    out = np.array(im_j)

    out = composite_over(out, lb_rot)
    out = composite_over(out, rb_rot)
    out = composite_over(out, hinge_rot)
    out = add_crisp_outline(remove_orphan_specks(out))

    if gleam_t is not None:
        out = _draw_blade_gleam(out, gleam_t, int(cx + dx), int(cy + dy), is_front=True)
    if spark_level > 0:
        out = _draw_snap_spark(out, int(cx + dx), int(cy + dy + 13), radius=15 if spark_level >= 2 else 8, intensity=spark_level)
    return out


def render_back_scissors_pose(
    decomp: dict,
    open_deg: float,
    dx: float = 0.0,
    dy: float = 0.0,
    gleam_t: float | None = None,
    spark_level: int = 0,
) -> np.ndarray:
    """
    Renders Back-view Scissors (3/4 profile extending right from BACK_HINGE (94, 68)):
      - open_deg > 0 : upper blade swings UP (-angle), lower blade swings DOWN (+angle) -> WIDE OPEN!
      - open_deg < 0 : upper blade swings DOWN (+angle), lower blade swings UP (-angle) -> SNAP SHUT!
    """
    cx, cy = BACK_HINGE
    b_deg = max(-32.0, min(26.0, open_deg * 0.72))
    frame_rot = rotate_part_pixel_nearest(decomp["scis_frame"], cx, cy, b_deg * 0.18, dx, dy)
    upper_rot = rotate_part_pixel_nearest(decomp["scis_upper"], cx, cy, -b_deg, dx, dy)
    lower_rot = rotate_part_pixel_nearest(decomp["scis_lower"], cx, cy, +b_deg, dx, dy)

    out = composite_over(composite_over(frame_rot, lower_rot), upper_rot)
    out = add_crisp_outline(remove_orphan_specks(out))

    if gleam_t is not None:
        out = _draw_blade_gleam(out, gleam_t, int(cx + dx), int(cy + dy), is_front=False)
    if spark_level > 0:
        out = _draw_snap_spark(out, int(cx + dx + 8), int(cy + dy), radius=12 if spark_level >= 2 else 7, intensity=spark_level)
    return out


def make_scissors_animations(decomp: dict, is_front: bool) -> dict[str, list[np.ndarray]]:
    """
    Builds 3 distinct, lively pixel-art Scissors animations independent of Body:
      1. idle   (4F): Menacing ready-stance "찰칵" rhythm (+12° open -> -22° snip -> -26° gleam -> +14° open)
      2. walk   (4F): Aggressive predatory chomping while prowling (+18° wide -> -30° clamp -> +20° open -> -34° chomp!)
      3. attack (6F): Signature Giant Cross-Shear Snip!
                      f0: Wide open (+18°) & coil back
                      f1: Max wide jaws (+26°) + metallic gold glint!
                      f2: VIOLENT FULL CROSS-SNAP (-44°) + forward thrust (+4px) + huge X-slash spark!
                      f3: Tightly crossed lock (-48°) + vibrating recoil glint
                      f4: Releasing shear (-14°)
                      f5: Re-open to ready (+8°)
    """
    render = render_front_scissors_pose if is_front else render_back_scissors_pose

    idle = [
        render(decomp, open_deg=+12.0, dx=0, dy=0,  gleam_t=None),
        render(decomp, open_deg=-22.0, dx=0, dy=1,  gleam_t=0.35),
        render(decomp, open_deg=-26.0, dx=0, dy=1,  gleam_t=0.75, spark_level=1),
        render(decomp, open_deg=+15.0, dx=0, dy=-1, gleam_t=None),
    ]

    walk = [
        render(decomp, open_deg=+18.0, dx=-1, dy=-1, gleam_t=None),
        render(decomp, open_deg=-30.0, dx=2,  dy=1,  gleam_t=0.55),
        render(decomp, open_deg=+20.0, dx=0,  dy=-2, gleam_t=0.25),
        render(decomp, open_deg=-34.0, dx=2,  dy=1,  gleam_t=0.80, spark_level=1),
    ]

    attack = [
        render(decomp, open_deg=+18.0, dx=-2, dy=-2, gleam_t=0.20),
        render(decomp, open_deg=+26.0, dx=-3, dy=-3, gleam_t=0.65),
        render(decomp, open_deg=-58.0, dx=4,  dy=2,  gleam_t=0.90, spark_level=2),
        render(decomp, open_deg=-64.0, dx=3,  dy=3,  gleam_t=None, spark_level=1),
        render(decomp, open_deg=-18.0, dx=1,  dy=1,  gleam_t=None),
        render(decomp, open_deg=+8.0,  dx=0,  dy=0,  gleam_t=0.40),
    ]

    poses = {
        "ready":  render(decomp, open_deg=0.0),
        "open":   render(decomp, open_deg=+25.0, gleam_t=0.5),
        "closed": render(decomp, open_deg=-62.0, spark_level=1),
    }

    return {"idle": idle, "walk": walk, "attack": attack, "poses": poses}


# =============================================================================
# 5. EXPORT HELPER (4-Direction Sheets, Frames, GIFs, Manifests)
# =============================================================================
def to_4dir_frames(fr_list: list[np.ndarray], br_list: list[np.ndarray]) -> dict[str, list[Image.Image]]:
    fr_im = [Image.fromarray(a, "RGBA") for a in fr_list]
    br_im = [Image.fromarray(a, "RGBA") for a in br_list]
    return {
        "front_right": fr_im,
        "front_left":  [im.transpose(Image.Transpose.FLIP_LEFT_RIGHT) for im in fr_im],
        "back_left":   [im.transpose(Image.Transpose.FLIP_LEFT_RIGHT) for im in br_im],
        "back_right":  br_im,
    }


def save_anim_bundle(out_dir: Path, prefix: str, anim_name: str, frames_4dir: dict[str, list[Image.Image]], fps: float):
    n = len(frames_4dir["front_right"])
    fdir = out_dir / f"Frames-{CANVAS}px"
    fdir.mkdir(parents=True, exist_ok=True)
    for dk, _, _ in sp.DIRS:
        for fi, im in enumerate(frames_4dir[dk]):
            im.save(fdir / f"{prefix}_{anim_name.lower()}_{dk}_f0{fi}.png")
    p4.save_4dir_sheet(frames_4dir, out_dir / f"{prefix}_{anim_name}_{n}F_Sheet.png")
    p4.save_gif(frames_4dir["front_right"], out_dir / f"{prefix}_{anim_name}_2x.gif", fps, scale=2)


def composite_4dir(body_4dir: dict[str, list[Image.Image]], scis_4dir: dict[str, list[Image.Image]]) -> dict[str, list[Image.Image]]:
    res = {}
    for dk, _, _ in sp.DIRS:
        b_list = body_4dir[dk]
        s_list = scis_4dir[dk]
        n = max(len(b_list), len(s_list))
        out = []
        for i in range(n):
            base = b_list[i % len(b_list)].copy()
            base.alpha_composite(s_list[i % len(s_list)])
            out.append(base)
        res[dk] = out
    return res


def build_split_comparison_previews(body_anims: dict, scis_anims: dict, comp_anims: dict):
    """
    Creates two crystal-clear visual inspection artifacts inside Parts/:
      1. Preview-FloraHard-BodyVsScissors-Split.png : Static strip showing
         Row 1 (Idle 4F)   : Body Only | Scissors Only | Dual-Layer Composite
         Row 2 (Walk 4F)   : Body Quadruped | Scissors Chomp | Dual-Layer Composite
         Row 3 (Snip 6F)   : Body Lunge | Scissors Wide->Snap | Dual-Layer Composite
         Plus Back-view separation row!
      2. Preview-FloraHard-DualLayer-Demo.gif : Animated 3-column demo (Body | Scissors | Composite)
         cycling Idle -> Walk -> Snip Attack!
    """
    f_title = p5.load_font(22, bold=True)
    f_sub   = p5.load_font(13, bold=False)
    f_lbl   = p5.load_font(14, bold=True)
    f_sm    = p5.load_font(11, bold=False)

    # 1) Static Split Sheet (1320 x 920)
    W, H = 1320, 920
    img = Image.new("RGBA", (W, H), (18, 22, 28, 255))
    draw = ImageDraw.Draw(img)
    draw.text((22, 14), "Stage 2 플로라 기어 하드 · 몸통(Body) / 가위(Scissors) 독립 도트 레이어 분리 시트", fill=(246, 214, 128, 255), font=f_title)
    draw.text((22, 46), "동일 128×128 캔버스 · 발 피벗 (64, 118) 완벽 정렬 · Unity에서 몸통/가위 별도 SpriteRenderer로 서로 다른 애니메이션 조합 가능", fill=(168, 208, 186, 255), font=f_sub)

    rows = [
        ("1. 레이어 분리 기준 (정면 FR + 후면 BR)", [
            ("몸통 단독 (FR)", body_anims["base"]["front_right"]),
            ("가위 단독 · 열림", scis_anims["poses_fr"]["open"]),
            ("가위 단독 · 닫힘", scis_anims["poses_fr"]["closed"]),
            ("레이어 합성 (FR)", comp_anims["idle"]["front_right"][0]),
            ("몸통 단독 (BR)", body_anims["base"]["back_right"]),
            ("가위 단독 (BR)", scis_anims["poses_br"]["open"]),
        ]),
        ("2. 걷기 독립 비교 (4족 보행 몸통 + 포식 가위질)", [
            ("몸통 Walk F1", body_anims["walk"]["front_right"][1]),
            ("몸통 Walk F3", body_anims["walk"]["front_right"][3]),
            ("가위 Walk F0(열림)", scis_anims["walk"]["front_right"][0]),
            ("가위 Walk F3(물기)", scis_anims["walk"]["front_right"][3]),
            ("합성 Walk F1", comp_anims["walk"]["front_right"][1]),
            ("합성 Walk F3", comp_anims["walk"]["front_right"][3]),
        ]),
        ("3. 가위질 필살 공격 (Attack-Snip 6F · 전 프레임)", [
            ("F0 준비 열림", comp_anims["attack"]["front_right"][0]),
            ("F1 최대 개방+반짝", comp_anims["attack"]["front_right"][1]),
            ("F2 대절단 교차!", comp_anims["attack"]["front_right"][2]),
            ("F3 꽉 물기+반동", comp_anims["attack"]["front_right"][3]),
            ("F4 가위 풀기", comp_anims["attack"]["front_right"][4]),
            ("F5 자세 복귀", comp_anims["attack"]["front_right"][5]),
        ]),
        ("4. 가위 단독 6F 시퀀스 (Unity 독립 무기 레이어)", [
            ("가위 F0 열림", scis_anims["attack"]["front_right"][0]),
            ("가위 F1 최대+광택", scis_anims["attack"]["front_right"][1]),
            ("가위 F2 교차 절단", scis_anims["attack"]["front_right"][2]),
            ("가위 F3 고정 스파크", scis_anims["attack"]["front_right"][3]),
            ("가위 F4 이완", scis_anims["attack"]["front_right"][4]),
            ("가위 F5 준비", scis_anims["attack"]["front_right"][5]),
        ]),
    ]

    for ridx, (rtitle, cells) in enumerate(rows):
        y0 = 78 + ridx * 206
        draw.rounded_rectangle([18, y0, W - 18, y0 + 196], radius=10, fill=(28, 34, 42, 255), outline=(74, 90, 110, 255))
        draw.text((30, y0 + 8), rtitle, fill=(248, 232, 178, 255), font=f_lbl)
        for cidx, (clbl, sp_im) in enumerate(cells):
            x0 = 30 + cidx * 212
            sy = y0 + 32
            tw, th = 200, 154
            draw.rounded_rectangle([x0, sy, x0 + tw, sy + th], radius=8, fill=(76, 68, 84, 255), outline=(124, 112, 140, 255))
            draw.text((x0 + 8, sy + 5), clbl, fill=(240, 240, 246, 255), font=f_sm)
            sc = sp_im.resize((128, 128), Image.Resampling.NEAREST)
            img.alpha_composite(sc, (x0 + (tw - 128) // 2, sy + 20))

    split_path = PARTS_DIR / "Preview-FloraHard-BodyVsScissors-Split.png"
    img.convert("RGB").save(split_path)

    # 2) Animated 3-Panel Demo GIF (Body | Scissors | Composite) cycling Idle -> Walk -> Snip!
    gif_frames = []
    cycles = [
        ("IDLE · 호흡(몸통) + 위협 찰칵(가위)", 8, "idle"),
        ("WALK · 4족 교차보행(몸통) + 포식 가위질(가위)", 8, "walk"),
        ("SNIP ATTACK · 돌진(몸통) + 대절단 교차(가위)", 12, "attack"),
    ]
    gw, gh = 780, 320
    for banner, total_steps, mode in cycles:
        b_seq = body_anims[mode]["front_right"]
        s_seq = scis_anims[mode]["front_right"]
        c_seq = comp_anims[mode]["front_right"]
        for t in range(total_steps):
            fr = Image.new("RGBA", (gw, gh), (20, 24, 32, 255))
            d = ImageDraw.Draw(fr)
            d.text((18, 12), f"FLORA GEAR HARD · {banner}", fill=(246, 214, 128, 255), font=f_lbl)
            panels = [
                ("01. 몸통 단독 (Body Layer)", b_seq[t % len(b_seq)], (62, 74, 72, 255)),
                ("02. 가위 단독 (Scissors Layer)", s_seq[t % len(s_seq)], (74, 62, 76, 255)),
                ("03. 레이어 합성 (Body + Scissors)", c_seq[t % len(c_seq)], (86, 74, 60, 255)),
            ]
            for pi, (plbl, pim, pbg) in enumerate(panels):
                px = 18 + pi * 252
                py = 42
                d.rounded_rectangle([px, py, px + 240, py + 262], radius=10, fill=pbg, outline=(146, 134, 160, 255))
                d.text((px + 10, py + 8), plbl, fill=(246, 242, 236, 255), font=f_sm)
                d.ellipse([px + 120 - 58, py + 228, px + 120 + 58, py + 246], fill=(38, 34, 44, 165))
                sc = pim.resize((208, 208), Image.Resampling.NEAREST)
                fr.alpha_composite(sc, (px + 16, py + 32))
            gif_frames.append(fr.convert("P", palette=Image.Palette.ADAPTIVE, colors=128))

    gif_path = PARTS_DIR / "Preview-FloraHard-DualLayer-Demo.gif"
    gif_frames[0].save(gif_path, save_all=True, append_images=gif_frames[1:], duration=155, loop=0, optimize=True)
    print("Saved Split Previews:", split_path, "and", gif_path)


def main():
    fr_im = Image.open(NATIVE_DIR / "s2_flora_hard_front_right.png").convert("RGBA")
    br_im = Image.open(NATIVE_DIR / "s2_flora_hard_back_right.png").convert("RGBA")

    print("1. Decomposing Front & Back Flora Gear Hard sprites into Body + Articulated Scissors...")
    dec_fr = decompose_front(fr_im)
    dec_br = decompose_back(br_im)

    print("2. Authoring independent Body animations (Idle-4F, Quadruped Walk-4F, Lunge-6F)...")
    body_idle_4d   = to_4dir_frames(make_body_idle_frames(dec_fr["body"], True),  make_body_idle_frames(dec_br["body"], False))
    body_walk_4d   = to_4dir_frames(make_body_walk_frames(dec_fr["body"], True),  make_body_walk_frames(dec_br["body"], False))
    body_lunge_4d  = to_4dir_frames(make_body_lunge_frames(dec_fr["body"], True), make_body_lunge_frames(dec_br["body"], False))
    body_base_4d   = {dk: body_idle_4d[dk][0] for dk, _, _ in sp.DIRS}

    print("3. Authoring independent Scissors animations (Idle-4F, Chomp Walk-4F, Cross-Snip Attack-6F)...")
    scis_fr = make_scissors_animations(dec_fr, True)
    scis_br = make_scissors_animations(dec_br, False)
    scis_idle_4d   = to_4dir_frames(scis_fr["idle"],   scis_br["idle"])
    scis_walk_4d   = to_4dir_frames(scis_fr["walk"],   scis_br["walk"])
    scis_attack_4d = to_4dir_frames(scis_fr["attack"], scis_br["attack"])
    scis_base_4d   = to_4dir_frames([dec_fr["scis_ready"]], [dec_br["scis_ready"]])
    scis_base_4d   = {dk: scis_base_4d[dk][0] for dk, _, _ in sp.DIRS}

    print("4. Exporting Parts/01_body/ and Parts/02_scissors/...")
    # Export Body layer
    body_nat = BODY_DIR / f"Native-{CANVAS}px"
    body_nat.mkdir(parents=True, exist_ok=True)
    sheet_b = Image.new("RGBA", (CANVAS * 4, CANVAS), (0, 0, 0, 0))
    for i, (dk, _, _) in enumerate(sp.DIRS):
        body_base_4d[dk].save(body_nat / f"s2_flora_hard_body_{dk}.png")
        sheet_b.paste(body_base_4d[dk], (i * CANVAS, 0))
    sheet_b.save(body_nat / "s2_flora_hard_body_4Dir_Sheet.png")

    save_anim_bundle(BODY_DIR / "Idle-4F", "s2_flora_hard_body", "Idle", body_idle_4d, IDLE_FPS)
    save_anim_bundle(BODY_DIR / "Walk-4F", "s2_flora_hard_body", "Walk", body_walk_4d, WALK_FPS)
    save_anim_bundle(BODY_DIR / "Attack-Lunge-6F", "s2_flora_hard_body", "Lunge", body_lunge_4d, ATTACK_FPS)

    body_manifest = {
        "layer": "body",
        "sortingOrderOffset": 0,
        "nativeSize": CANVAS,
        "footPivot": {"x": FOOT_X, "y": FOOT_Y, "unityPivot": [0.5, round((CANVAS - FOOT_Y) / CANVAS, 4)]},
        "animations": {
            "Idle-4F": {"frames": 4, "fps": IDLE_FPS, "desc": "호흡 본체 + 유리꽃 코어 발광 + 리본 독립 흔들림"},
            "Walk-4F": {"frames": 4, "fps": WALK_FPS, "desc": "4족 대각 교차 보행 (절단선 없는 자연 보행)"},
            "Attack-Lunge-6F": {"frames": 6, "fps": ATTACK_FPS, "desc": "웅크림 충전 -> 전방 돌진 -> 반동 복귀"},
        },
        "directions": [dk for dk, _, _ in sp.DIRS],
    }
    (BODY_DIR / "manifest.json").write_text(json.dumps(body_manifest, ensure_ascii=False, indent=2), encoding="utf-8")

    # Export Scissors layer
    scis_nat = SCIS_DIR / f"Native-{CANVAS}px"
    scis_nat.mkdir(parents=True, exist_ok=True)
    sheet_s = Image.new("RGBA", (CANVAS * 4, CANVAS), (0, 0, 0, 0))
    for i, (dk, _, _) in enumerate(sp.DIRS):
        scis_base_4d[dk].save(scis_nat / f"s2_flora_hard_scissors_{dk}.png")
        sheet_s.paste(scis_base_4d[dk], (i * CANVAS, 0))
    sheet_s.save(scis_nat / "s2_flora_hard_scissors_4Dir_Sheet.png")
    # Save standalone blade poses (ready / open / closed) for Unity custom aiming or rigging
    for pkey in ("ready", "open", "closed"):
        Image.fromarray(scis_fr["poses"][pkey], "RGBA").save(scis_nat / f"s2_flora_hard_scissors_{pkey}_front_right.png")
        Image.fromarray(scis_br["poses"][pkey], "RGBA").save(scis_nat / f"s2_flora_hard_scissors_{pkey}_back_right.png")

    save_anim_bundle(SCIS_DIR / "Idle-4F", "s2_flora_hard_scissors", "Idle", scis_idle_4d, IDLE_FPS)
    save_anim_bundle(SCIS_DIR / "Walk-4F", "s2_flora_hard_scissors", "Walk", scis_walk_4d, WALK_FPS)
    save_anim_bundle(SCIS_DIR / "Attack-Snip-6F", "s2_flora_hard_scissors", "Snip", scis_attack_4d, ATTACK_FPS)

    scis_manifest = {
        "layer": "scissors",
        "sortingOrderOffset": 1,
        "nativeSize": CANVAS,
        "footPivot": {"x": FOOT_X, "y": FOOT_Y, "unityPivot": [0.5, round((CANVAS - FOOT_Y) / CANVAS, 4)]},
        "hingePivotPx": {"front_right": list(FRONT_HINGE), "back_right": list(BACK_HINGE)},
        "unityLayeringNote": "Place Body and Scissors SpriteRenderers at identical localPosition (0,0) with matching pivot (0.5, 0.0781). Scissors uses sortingOrder +1 and can play any animation independently of Body.",
        "animations": {
            "Idle-4F": {"frames": 4, "fps": IDLE_FPS, "desc": "위협용 찰칵 가위질 + 칼날 반짝임"},
            "Walk-4F": {"frames": 4, "fps": WALK_FPS, "desc": "이동 중 포식 개폐 가위질"},
            "Attack-Snip-6F": {"frames": 6, "fps": ATTACK_FPS, "desc": "최대 개방 -> 황금 광택 -> 대절단 교차 스냅 + 스파크"},
        },
        "directions": [dk for dk, _, _ in sp.DIRS],
    }
    (SCIS_DIR / "manifest.json").write_text(json.dumps(scis_manifest, ensure_ascii=False, indent=2), encoding="utf-8")

    print("5. Building upgraded Composite Animations (Idle-4F, Walk-4F, Attack-Snip-6F)...")
    comp_idle_4d   = composite_4dir(body_idle_4d,  scis_idle_4d)
    comp_walk_4d   = composite_4dir(body_walk_4d,  scis_walk_4d)
    comp_attack_4d = composite_4dir(body_lunge_4d, scis_attack_4d)

    save_anim_bundle(STAGE2_HARD / "Idle-4F", "s2_flora_hard", "Idle", comp_idle_4d, IDLE_FPS)
    save_anim_bundle(STAGE2_HARD / "Walk-4F", "s2_flora_hard", "Walk", comp_walk_4d, WALK_FPS)
    save_anim_bundle(STAGE2_HARD / "Attack-Snip-6F", "s2_flora_hard", "AttackSnip", comp_attack_4d, ATTACK_FPS)

    # Update Stage2 Hard manifest.json with dual-layer metadata
    man_p = STAGE2_HARD / "manifest.json"
    man = json.loads(man_p.read_text(encoding="utf-8"))
    man["dualLayerParts"] = {
        "enabled": True,
        "bodyDir": "Parts/01_body",
        "scissorsDir": "Parts/02_scissors",
        "hingePivotPx": {"front_right": list(FRONT_HINGE), "back_right": list(BACK_HINGE)},
        "compositeAnimations": ["Idle-4F", "Walk-4F", "Attack-Snip-6F"],
        "attackFps": ATTACK_FPS,
    }
    man_p.write_text(json.dumps(man, ensure_ascii=False, indent=2), encoding="utf-8")

    print("6. Generating Side-by-Side Split Previews...")
    build_split_comparison_previews(
        {"base": body_base_4d, "idle": body_idle_4d, "walk": body_walk_4d, "attack": body_lunge_4d},
        {
            "base": scis_base_4d, "idle": scis_idle_4d, "walk": scis_walk_4d, "attack": scis_attack_4d,
            "poses_fr": {k: Image.fromarray(v, "RGBA") for k, v in scis_fr["poses"].items()},
            "poses_br": {k: Image.fromarray(v, "RGBA") for k, v in scis_br["poses"].items()},
        },
        {"idle": comp_idle_4d, "walk": comp_walk_4d, "attack": comp_attack_4d},
    )
    print("DONE! Stage 2 Flora Gear Hard Dual-Layer Export Complete.")


if __name__ == "__main__":
    main()
