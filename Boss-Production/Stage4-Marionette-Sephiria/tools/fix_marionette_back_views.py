"""
Stage 4 Memory Puppeteer Marionette (Normal 96px & Hard 128px) — Anatomically Connected True Back-3/4 Builder

Replaces the front-copied back arms with 100% unbroken, anatomically connected 2-segment
ball-jointed porcelain arms anchored directly inside the real shoulder and lower-rib sockets:
  - Strips all 4 old front-copied arms completely back to torso & pauldrons (zero leftover stumps).
  - Draws crisp, pixel-shaded porcelain upper arms -> golden ball-joint elbows -> porcelain forearms
    -> golden wrist cuffs directly from each real socket (shoulder / lower rib) to each hand wrist.
  - Mounts the original pixel-art hands, puppet crosses, and giant 4-fingered claws flush onto the
    exact wrist pixels with proper Back-3/4 anatomical handedness & depth layering:
      * Far arms (screen-RIGHT = character's RIGHT arms): behind back torso/pauldron, higher &
        reaching away toward top-right, subtly depth-shaded, generous clearance from head!
      * Near arms (screen-LEFT = character's LEFT arms): in front of near shoulder/ribs, lower &
        broader in foreground, clear of legs and wind-up key!
  - Adds proper gothic navy-violet gold-trimmed back coattails covering the rear hips.
"""
from __future__ import annotations

import math
import sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw

REPO_ROOT = Path(__file__).resolve().parents[3]
S1_TOOLS = REPO_ROOT / "Boss-Production" / "Stage1-Guardian-Sephiria" / "tools"
sys.path.insert(0, str(S1_TOOLS))

import build_stage1_official_p4 as p4
import build_stage1_official_4c as p4c
import stage1_sprites as sp

S4_ROOT = REPO_ROOT / "Boss-Production" / "Stage4-Marionette-Sephiria"

# Self-contained pixel helpers (no cross-stage dependency)
class _PxHelper:
    @staticmethod
    def poly_mask(shape_hw: tuple[int, int], pts: list[tuple[int, int]]) -> np.ndarray:
        im = Image.new("L", (shape_hw[1], shape_hw[0]), 0)
        ImageDraw.Draw(im).polygon(pts, fill=255)
        return np.array(im) > 0

    @staticmethod
    def add_crisp_outline(arr: np.ndarray, outline_rgba=(35, 29, 44, 255)) -> np.ndarray:
        out = arr.copy()
        a = out[:, :, 3] > 0
        dil = np.zeros_like(a)
        dil[1:, :] |= a[:-1, :]
        dil[:-1, :] |= a[1:, :]
        dil[:, 1:] |= a[:, :-1]
        dil[:, :-1] |= a[:, 1:]
        border = dil & (~a)
        lum = 0.299 * out[:, :, 0] + 0.587 * out[:, :, 1] + 0.114 * out[:, :, 2]
        bright_opaque = a & (lum > 72)
        bdil = np.zeros_like(a)
        bdil[1:, :] |= bright_opaque[:-1, :]
        bdil[:-1, :] |= bright_opaque[1:, :]
        bdil[:, 1:] |= bright_opaque[:, :-1]
        bdil[:, :-1] |= bright_opaque[:, 1:]
        out[border & bdil] = outline_rgba
        return out

    @staticmethod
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
        out[(a == 1) & (nbr < min_neighbors)] = (0, 0, 0, 0)
        return out

    @staticmethod
    def composite_over(dst: np.ndarray, src: np.ndarray) -> np.ndarray:
        out = dst.copy()
        m = src[:, :, 3] > 0
        out[m] = src[m]
        return out

fd = _PxHelper()

# Exact Stage 4 Marionette pixel palette
OUTLINE  = (35, 29, 44, 255)      # #231d2c
IVORY_HI = (244, 232, 214, 255)
IVORY_MD = (224, 206, 190, 255)
IVORY_SH = (182, 160, 154, 255)
IVORY_DK = (138, 114, 114, 255)
GOLD_HI  = (238, 202, 122, 255)
GOLD_LT  = GOLD_HI
GOLD_MD  = (196, 152, 86, 255)
GOLD_DK  = (136, 94, 58, 255)
NAVY_DK  = (41, 35, 64, 255)
NAVY_MD  = (58, 46, 86, 255)
PURP_LT  = (86, 62, 108, 255)


def darken_depth(arr: np.ndarray, factor: float = 0.87) -> np.ndarray:
    out = arr.copy()
    m = out[:, :, 3] > 0
    lum = 0.299 * out[:, :, 0] + 0.587 * out[:, :, 1] + 0.114 * out[:, :, 2]
    shade = m & (lum > 68)
    for c in range(3):
        out[shade, c] = np.clip(np.rint(out[shade, c].astype(np.float32) * factor), 0, 255).astype(np.uint8)
    return out


def extract_crop_around(src: np.ndarray, mask: np.ndarray, anchor_xy: tuple[int, int], flip_x: bool = False) -> tuple[np.ndarray, tuple[int, int]]:
    """Extracts masked pixels tightly into a local RGBA array and returns (patch, local_anchor_xy)."""
    m = mask & (src[:, :, 3] > 0)
    ys, xs = np.where(m)
    x0, x1 = int(xs.min()), int(xs.max()) + 1
    y0, y1 = int(ys.min()), int(ys.max()) + 1
    patch = np.zeros((y1 - y0, x1 - x0, 4), dtype=np.uint8)
    sub_m = m[y0:y1, x0:x1]
    patch[sub_m] = src[y0:y1, x0:x1][sub_m]
    ax = anchor_xy[0] - x0
    ay = anchor_xy[1] - y0
    if flip_x:
        patch = patch[:, ::-1, :].copy()
        ax = (patch.shape[1] - 1) - ax
    return patch, (ax, ay)


def paste_at_anchor(canvas: np.ndarray, patch: np.ndarray, local_anchor: tuple[int, int], target_xy: tuple[int, int]) -> np.ndarray:
    out = canvas.copy()
    H, W = out.shape[:2]
    ph, pw = patch.shape[:2]
    ox = int(target_xy[0]) - int(local_anchor[0])
    oy = int(target_xy[1]) - int(local_anchor[1])
    for py in range(ph):
        ty = oy + py
        if ty < 0 or ty >= H:
            continue
        for px in range(pw):
            tx = ox + px
            if tx < 0 or tx >= W:
                continue
            if patch[py, px, 3] > 0:
                out[ty, tx] = patch[py, px]
    return out


def draw_porcelain_limb_segment(
    canvas: np.ndarray,
    p0: tuple[float, float],
    p1: tuple[float, float],
    r0: float,
    r1: float,
    light_dir: tuple[float, float] = (-0.55, -0.83),
) -> np.ndarray:
    """
    Draws a crisp, tapered, top-lit porcelain automaton arm segment from p0 to p1
    with rounded ends and 3-tone pixel shading (IVORY_HI / IVORY_MD / IVORY_SH) + 1px dark outline!
    Guaranteed 100% solid, continuous, zero gaps!
    """
    out = canvas.copy()
    H, W = out.shape[:2]
    x0, y0 = p0
    x1, y1 = p1
    vx, vy = x1 - x0, y1 - y0
    seg_len2 = max(1e-5, vx * vx + vy * vy)
    seg_len = math.sqrt(seg_len2)
    # Unit perpendicular normal
    nx, ny = -vy / seg_len, vx / seg_len

    pad = int(math.ceil(max(r0, r1) + 2))
    xmin = max(0, int(min(x0, x1)) - pad)
    xmax = min(W - 1, int(max(x0, x1)) + pad)
    ymin = max(0, int(min(y0, y1)) - pad)
    ymax = min(H - 1, int(max(y0, y1)) + pad)

    for y in range(ymin, ymax + 1):
        for x in range(xmin, xmax + 1):
            t = max(0.0, min(1.0, ((x - x0) * vx + (y - y0) * vy) / seg_len2))
            cx = x0 + t * vx
            cy = y0 + t * vy
            dx = x - cx
            dy = y - cy
            d = math.hypot(dx, dy)
            rad = r0 + (r1 - r0) * t
            if d <= rad:
                # Directional porcelain lighting (top-left highlight, bottom-right warm shadow)
                ndot = (dx * light_dir[0] + dy * light_dir[1]) / max(0.6, rad)
                if ndot > 0.25:
                    col = IVORY_HI
                elif ndot > -0.25:
                    col = IVORY_MD
                elif ndot > -0.68:
                    col = IVORY_SH
                else:
                    col = IVORY_DK
                out[y, x] = col
    return out


def draw_gold_joint(canvas: np.ndarray, center: tuple[float, float], radius: float) -> np.ndarray:
    """Draws a crisp mechanical brass ring/ball joint matching Marionette's slender dark-rimmed joints."""
    out = canvas.copy()
    H, W = out.shape[:2]
    cx, cy = center
    r_int = int(math.ceil(radius + 1))
    for y in range(max(0, int(cy) - r_int), min(H, int(cy) + r_int + 1)):
        for x in range(max(0, int(cx) - r_int), min(W, int(cx) + r_int + 1)):
            d = math.hypot(x - cx, y - cy)
            if d <= radius:
                if d >= radius - 0.55:
                    out[y, x] = GOLD_DK
                elif (x - cx) + (y - cy) < -0.35 * radius:
                    out[y, x] = GOLD_HI
                elif (x - cx) + (y - cy) < 0.45 * radius:
                    out[y, x] = GOLD_MD
                else:
                    out[y, x] = GOLD_DK
    return out


def build_connected_arm(
    shape_hwc: tuple[int, int, int],
    shoulder: tuple[int, int],
    elbow: tuple[int, int],
    wrist: tuple[int, int],
    r_sh: float,
    r_el: float,
    r_wr: float,
    hand_patch: np.ndarray,
    hand_anchor: tuple[int, int],
    depth_shade: float = 1.0,
) -> np.ndarray:
    """Builds ONE 100% continuous, unbroken porcelain arm + slender brass joints + attached hand/claw."""
    arm = np.zeros(shape_hwc, dtype=np.uint8)
    arm = draw_porcelain_limb_segment(arm, shoulder, elbow, r_sh, r_el)
    arm = draw_porcelain_limb_segment(arm, elbow, wrist, r_el, r_wr)
    arm = draw_gold_joint(arm, elbow, max(1.2, r_el - 0.05))
    arm = draw_gold_joint(arm, wrist, max(1.1, r_wr + 0.15))
    arm = fd.add_crisp_outline(arm, OUTLINE)
    # Stamp original crisp hand / puppet cross / giant claw cleanly onto wrist!
    arm = paste_at_anchor(arm, hand_patch, hand_anchor, wrist)
    arm = fd.add_crisp_outline(fd.remove_orphan_specks(arm, min_neighbors=2), OUTLINE)
    if depth_shade < 0.999:
        arm = darken_depth(arm, depth_shade)
    return arm


# =============================================================================
# 1. STAGE 4 MARIONETTE NORMAL BACK-RIGHT (96x96)
# =============================================================================
def build_marionette_normal_back(br_orig: Image.Image) -> Image.Image:
    arr = np.array(br_orig.convert("RGBA"))
    H, W = arr.shape[:2]
    a = arr[:, :, 3] > 0

    # Extract ONLY the 4 crisp original HANDS / PUPPET CROSSES from _orig_s4_norm_br_96.png!
    # Verified directly from grid_s4_norm_br.png:
    #   - Orig Upper-Left hand+cross  (char's RIGHT upper): x=24..39, y=20..31, wrist at (28, 30)
    #   - Orig Upper-Right hand+cross (char's LEFT upper) : x=57..71, y=23..33, wrist at (64, 32)
    #   - Orig Lower-Left hooked fist (char's RIGHT lower): x=21..31, y=42..49, wrist at (25, 48)
    #   - Orig Lower-Right open palm  (char's LEFT lower) : x=63..74, y=44..51, wrist at (65, 49)
    h_r_upper, a_r_upper = extract_crop_around(arr, fd.poly_mask((H, W), [(24, 19), (40, 19), (40, 31), (24, 31)]), (28, 29), flip_x=True)
    h_l_upper, a_l_upper = extract_crop_around(arr, fd.poly_mask((H, W), [(56, 22), (72, 22), (72, 33), (56, 33)]), (64, 31), flip_x=True)
    h_r_lower, a_r_lower = extract_crop_around(arr, fd.poly_mask((H, W), [(20, 41), (32, 41), (32, 50), (20, 50)]), (25, 48), flip_x=True)
    h_l_lower, a_l_lower = extract_crop_around(arr, fd.poly_mask((H, W), [(63, 43), (75, 43), (75, 51), (63, 51)]), (65, 49), flip_x=True)

    # Cleanly strip ALL 4 old arms completely back to the torso/shoulders (ZERO leftover stumps!)
    key_m = fd.poly_mask((H, W), [(35, 40), (42, 40), (42, 47), (35, 47)])
    strip_arms = (
        fd.poly_mask((H, W), [(18, 18), (41, 18), (41, 56), (18, 56)]) |
        fd.poly_mask((H, W), [(53, 18), (76, 18), (76, 56), (53, 56)])
    ) & (~key_m)
    # Protect upper shoulder caps (x=39..55, y=35..43) so torso shoulders stay intact
    shoulder_core = fd.poly_mask((H, W), [(39, 34), (55, 34), (55, 44), (39, 44)])
    strip_arms &= ~shoulder_core

    torso = arr.copy()
    torso[strip_arms] = (0, 0, 0, 0)

    # Paint FULL ANKLE-LENGTH gothic opera back cloak covering cleanly from waist (y=49) down to ankles (y=77..79)!
    # Merges seamlessly with the original sweeping left/right cloak edges while leaving only the heels/boots visible below.
    t_im = Image.fromarray(torso, "RGBA")
    td = ImageDraw.Draw(t_im)

    # Full continuous cloak silhouette from waist (x=42..52, y=50) fanning smoothly down to ankles (x=27..64, y=75..79)
    cloak_poly = [
        (42, 49), (52, 49),
        (56, 56), (61, 64), (64, 73), (62, 79),
        (57, 75), (53, 79), (47, 77), (41, 79),
        (36, 75), (32, 79), (27, 74), (31, 64), (37, 56),
    ]
    td.polygon(cloak_poly, fill=NAVY_MD, outline=OUTLINE)

    # Rich vertical opera-cloak pleats & light/shadow folds (matching top-left lighting!)
    # Left sunlit fold
    td.polygon([(41, 51), (45, 51), (41, 76), (36, 73), (38, 60)], fill=PURP_LT)
    # Center-left deep pleat shadow
    td.polygon([(45, 51), (48, 51), (47, 76), (42, 76)], fill=NAVY_DK)
    # Center-right lit fold
    td.polygon([(48, 51), (51, 51), (53, 76), (48, 75)], fill=PURP_LT)
    # Right edge deep shadow fold
    td.polygon([(52, 51), (55, 56), (61, 74), (55, 74), (51, 57)], fill=NAVY_DK)
    # Outer left hem shading
    td.polygon([(36, 58), (39, 57), (34, 74), (29, 73)], fill=NAVY_DK)

    # Embroidered golden border & star motifs near the ankle hem (matching FR's star-trimmed coat!)
    hem_pts = [(29, 73), (32, 77), (36, 73), (41, 77), (47, 75), (53, 77), (57, 73), (61, 77), (63, 72)]
    for i in range(len(hem_pts) - 1):
        td.line([hem_pts[i], hem_pts[i + 1]], fill=GOLD_MD)
    # Inner decorative gold trim stripe 3px above hem
    inner_pts = [(31, 70), (36, 70), (41, 73), (47, 72), (53, 73), (58, 70), (61, 69)]
    for i in range(len(inner_pts) - 1):
        td.line([inner_pts[i], inner_pts[i + 1]], fill=GOLD_DK)
    # Golden 4-point star embroidery motifs along the cloak tail (matching FR)
    for sx, sy in ((34, 68), (46, 68), (56, 68)):
        td.point((sx, sy), fill=GOLD_HI)
        td.point((sx - 1, sy), fill=GOLD_MD)
        td.point((sx + 1, sy), fill=GOLD_MD)
        td.point((sx, sy - 1), fill=GOLD_MD)
        td.point((sx, sy + 1), fill=GOLD_MD)
    # Subtle tiny gold hem dots
    for gx, gy in ((32, 75), (41, 75), (53, 75), (60, 75)):
        td.point((gx, gy), fill=GOLD_HI)

    # Crisp navy & gold waist belt + back spine plate tail overlap
    td.rectangle([42, 49, 52, 51], fill=NAVY_DK)
    td.rectangle([44, 49, 50, 50], fill=GOLD_MD)
    td.point((47, 49), fill=GOLD_HI)
    torso = np.array(t_im)
    torso = fd.add_crisp_outline(fd.remove_orphan_specks(torso, min_neighbors=2), OUTLINE)

    # BUILD ALL 4 UNBROKEN ANATOMICALLY CONNECTED BACK-3/4 ARMS!
    # 1) FAR-RIGHT UPPER ARM (behind right shoulder, raised higher & reaching forward-up-right, clear of head!)
    far_upper = build_connected_arm(
        arr.shape, shoulder=(52, 38), elbow=(64, 36), wrist=(66, 26),
        r_sh=1.85, r_el=1.45, r_wr=1.25,
        hand_patch=h_r_upper, hand_anchor=a_r_upper, depth_shade=0.90,
    )
    # 2) FAR-RIGHT LOWER ARM (behind lower-right waist, hooked puppet-pulling fist raised forward-right!)
    far_lower = build_connected_arm(
        arr.shape, shoulder=(51, 46), elbow=(61, 49), wrist=(67, 43),
        r_sh=1.65, r_el=1.35, r_wr=1.2,
        hand_patch=h_r_lower, hand_anchor=a_r_lower, depth_shade=0.88,
    )
    # 3) NEAR-LEFT UPPER ARM (in front of left shoulder, slightly lower/wider foreground puppeteer pose!)
    near_upper = build_connected_arm(
        arr.shape, shoulder=(41, 38), elbow=(30, 41), wrist=(27, 32),
        r_sh=1.9, r_el=1.5, r_wr=1.3,
        hand_patch=h_l_upper, hand_anchor=a_l_upper, depth_shade=1.0,
    )
    # 4) NEAR-LEFT LOWER ARM (connected cleanly to lower-left rib socket below key, graceful sweeping downward palm!)
    near_lower = build_connected_arm(
        arr.shape, shoulder=(42, 47), elbow=(33, 54), wrist=(25, 52),
        r_sh=1.7, r_el=1.45, r_wr=1.2,
        hand_patch=h_l_lower, hand_anchor=a_l_lower, depth_shade=1.0,
    )

    # Layer back-to-front: Far arms -> Back Torso -> Near arms -> Spine plate & Wind-up Key on top!
    out = np.zeros_like(arr)
    out = fd.composite_over(out, far_lower)
    out = fd.composite_over(out, far_upper)
    out = fd.composite_over(out, torso)
    out = fd.composite_over(out, near_lower)
    out = fd.composite_over(out, near_upper)

    # Keep spine harness & shoulder pauldrons crisp over arm roots
    spine_keep = a & fd.poly_mask((H, W), [(41, 35), (53, 35), (53, 52), (41, 52)])
    out[spine_keep] = torso[spine_keep]
    # Keep golden wind-up key cleanly visible on left-back spine
    key_pix = a & key_m
    out[key_pix] = arr[key_pix]

    return Image.fromarray(fd.add_crisp_outline(fd.remove_orphan_specks(out, min_neighbors=2), OUTLINE), "RGBA")


# =============================================================================
# 2. STAGE 4 MARIONETTE HARD BACK-RIGHT (128x128)
# =============================================================================
def build_marionette_hard_back(br_orig: Image.Image) -> Image.Image:
    arr = np.array(br_orig.convert("RGBA"))
    H, W = arr.shape[:2]
    a = arr[:, :, 3] > 0

    # Extract ONLY the 4 crisp original HANDS (tight masks with zero forearm/coat whiskers!):
    h_r_upper, a_r_upper = extract_crop_around(arr, fd.poly_mask((H, W), [(24, 25), (47, 25), (47, 42), (25, 42)]), (28, 39), flip_x=True)
    h_l_upper, a_l_upper = extract_crop_around(arr, fd.poly_mask((H, W), [(87, 29), (110, 29), (110, 45), (87, 45)]), (103, 43), flip_x=True)
    h_r_lower, a_r_lower = extract_crop_around(arr, fd.poly_mask((H, W), [(9, 76), (34, 76), (34, 104), (9, 104)]), (28, 79), flip_x=True)
    h_l_lower, a_l_lower = extract_crop_around(arr, fd.poly_mask((H, W), [(93, 79), (120, 79), (120, 108), (94, 108)]), (99, 82), flip_x=True)

    # Cleanly strip ALL 4 old arms completely back to the pauldrons & ribcage (ZERO leftover stumps!)
    strip_arms = (
        # Old upper-left arm + detached socket stump
        fd.poly_mask((H, W), [(12, 24), (46, 24), (46, 48), (39, 48), (39, 63), (12, 63)]) |
        # Old lower-left arm & giant claw (leaving knee/leg at x>=38, y>=80 intact!)
        fd.poly_mask((H, W), [(8, 63), (49, 63), (49, 77), (38, 79), (35, 104), (8, 104)]) |
        # Old upper-right arm (leaving right pauldron at x<=90, y>=52 intact!)
        fd.poly_mask((H, W), [(87, 28), (116, 28), (116, 65), (90, 65), (90, 50), (87, 48)]) |
        # Old lower-right arm & giant claw (leaving tattered right coattail at x<=94, y>=85 intact!)
        fd.poly_mask((H, W), [(79, 68), (121, 68), (121, 109), (95, 109), (94, 86), (79, 82)])
    )
    torso = arr.copy()
    torso[strip_arms] = (0, 0, 0, 0)

    # Paint FULL ANKLE-LENGTH RAGGED/TATTERED gothic back cloak matching HARD FR's dark moody torn fabric!
    # Covers continuously from waist (y=77) down to ankles (y=104..111), with asymmetric jagged tears,
    # deep navy-violet vertical folds, weathered gold edge trim, and ONLY the ivory boots peeking below!
    t_im = Image.fromarray(torso, "RGBA")
    td = ImageDraw.Draw(t_im)

    # Clean tiny leftover brown hip speck on left edge (x=32..40, y=77..84)
    td.rectangle([32, 77, 42, 85], fill=(0, 0, 0, 0))

    hard_cloak = [
        (45, 77), (82, 77),
        (90, 84), (96, 94), (102, 107), (97, 108),
        (93, 101), (88, 109), (83, 102), (79, 98),   # deep ragged tear on right!
        (75, 108), (69, 103), (65, 110), (59, 100),  # uneven gothic center rip!
        (54, 109), (48, 103), (44, 109), (39, 99),   # jagged left-center tear!
        (34, 108), (28, 104), (34, 91), (39, 83),
    ]
    td.polygon(hard_cloak, fill=NAVY_DK, outline=OUTLINE)

    # Moody dark-navy vertical pleats with softer mid-violet & lit-purple highlights (matches HARD FR tone!)
    td.polygon([(46, 79), (53, 79), (47, 105), (41, 101), (42, 87)], fill=NAVY_MD)
    td.polygon([(47, 81), (50, 81), (46, 101), (44, 99)], fill=PURP_LT)
    td.polygon([(56, 79), (64, 79), (64, 104), (56, 103)], fill=NAVY_MD)
    td.polygon([(58, 81), (61, 81), (62, 101), (59, 101)], fill=PURP_LT)
    td.polygon([(69, 79), (77, 79), (81, 102), (73, 104)], fill=NAVY_MD)
    td.polygon([(72, 81), (75, 81), (78, 98), (75, 99)], fill=PURP_LT)
    td.polygon([(81, 81), (87, 85), (95, 104), (88, 102)], fill=NAVY_MD)
    td.polygon([(38, 85), (43, 83), (36, 104), (31, 102)], fill=NAVY_MD)

    # Weathered dark-gold trim along the tattered strips (broken naturally at the deep rips!)
    hem_strips = [
        [(30, 103), (34, 107), (38, 100)],
        [(40, 101), (44, 107), (48, 102), (54, 107), (58, 101)],
        [(61, 101), (65, 108), (69, 102), (75, 106), (78, 99)],
        [(82, 102), (88, 107), (93, 100), (98, 106)],
    ]
    for strip in hem_strips:
        for i in range(len(strip) - 1):
            td.line([strip[i], strip[i + 1]], fill=GOLD_DK, width=2)
            td.line([strip[i], strip[i + 1]], fill=GOLD_MD, width=1)

    # Delicate scattered tiny diamond star specks (asymmetric, weathered — matching HARD FR!)
    for sx, sy in ((46, 95), (61, 96), (76, 93), (89, 98)):
        td.point((sx, sy), fill=GOLD_HI)
        td.point((sx - 1, sy), fill=GOLD_MD)
        td.point((sx + 1, sy), fill=GOLD_MD)
        td.point((sx, sy - 1), fill=GOLD_MD)
        td.point((sx, sy + 1), fill=GOLD_MD)
    # Subtle tattered inner vertical tear shadows
    for rx, ry0, ry1 in ((39, 93, 100), (59, 93, 101), (79, 91, 99)):
        td.line([(rx, ry0), (rx, ry1)], fill=OUTLINE)

    # Torn waist belt band around lower spine
    td.rectangle([49, 77, 79, 80], fill=NAVY_DK)
    td.rectangle([52, 78, 76, 79], fill=GOLD_DK)
    td.point((55, 78), fill=GOLD_MD)
    td.point((72, 78), fill=GOLD_MD)

    torso_patched = np.array(t_im)
    # Keep original mechanical spine vertebrae (x=56..73, y=52..85) cleanly visible over top of cloak!
    spine_orig = a & fd.poly_mask((H, W), [(56, 52), (73, 52), (73, 85), (56, 85)])
    torso_patched[spine_orig] = arr[spine_orig]
    # Keep bottom ankle boots/heels (y >= 106) cleanly peeking out under the tattered cloak hem!
    boots_keep = a & (np.arange(H)[:, None] >= 106) & fd.poly_mask((H, W), [(26, 105), (90, 105), (90, 120), (26, 120)])
    torso_patched[boots_keep] = arr[boots_keep]
    torso = fd.add_crisp_outline(fd.remove_orphan_specks(torso_patched, min_neighbors=2), OUTLINE)

    # BUILD ALL 4 UNBROKEN ANATOMICALLY CONNECTED BACK-3/4 MONSTROUS ARMS!
    # 1) FAR-RIGHT UPPER ARM (starts behind Right Pauldron (85, 57), reaches HIGH & forward-right, CLEAR of white hair!)
    far_upper = build_connected_arm(
        arr.shape, shoulder=(85, 57), elbow=(103, 53), wrist=(105, 37),
        r_sh=2.8, r_el=2.3, r_wr=2.1,
        hand_patch=h_r_upper, hand_anchor=a_r_upper, depth_shade=0.88,
    )
    # 2) FAR-RIGHT LOWER GIANT CLAW (starts cleanly at Right Lower Rib (77, 73), reaches outward-right & slightly higher in depth!)
    far_lower = build_connected_arm(
        arr.shape, shoulder=(77, 73), elbow=(95, 68), wrist=(104, 80),
        r_sh=2.9, r_el=2.5, r_wr=2.3,
        hand_patch=h_r_lower, hand_anchor=a_r_lower, depth_shade=0.86,
    )
    # 3) NEAR-LEFT UPPER ARM (starts cleanly inside Left Pauldron (44, 57), angled lower/broader in foreground!)
    near_upper = build_connected_arm(
        arr.shape, shoulder=(44, 57), elbow=(25, 59), wrist=(24, 44),
        r_sh=3.0, r_el=2.5, r_wr=2.2,
        hand_patch=h_l_upper, hand_anchor=a_l_upper, depth_shade=1.0,
    )
    # 4) NEAR-LEFT LOWER GIANT CLAW (starts cleanly at Left Lower Rib (49, 73), arcs OUTWARD clear of left leg to heavy foreground claw!)
    near_lower = build_connected_arm(
        arr.shape, shoulder=(49, 73), elbow=(32, 69), wrist=(24, 84),
        r_sh=3.1, r_el=2.6, r_wr=2.4,
        hand_patch=h_l_lower, hand_anchor=a_l_lower, depth_shade=1.0,
    )

    # Layer back-to-front: Far arms -> Back Torso -> Near arms -> Pauldrons overlapping arm roots!
    out = np.zeros_like(arr)
    out = fd.composite_over(out, far_lower)
    out = fd.composite_over(out, far_upper)
    out = fd.composite_over(out, torso)
    out = fd.composite_over(out, near_lower)
    out = fd.composite_over(out, near_upper)

    # Stamp near-left & far-right pauldrons cleanly over upper arm roots so shoulder armor cups the biceps!
    l_pauldron = a & fd.poly_mask((H, W), [(39, 48), (54, 48), (54, 65), (39, 65)])
    r_pauldron = a & fd.poly_mask((H, W), [(79, 53), (91, 53), (91, 66), (79, 66)])
    out[l_pauldron] = torso[l_pauldron]
    out[r_pauldron] = torso[r_pauldron]

    return Image.fromarray(fd.add_crisp_outline(fd.remove_orphan_specks(out, min_neighbors=2), OUTLINE), "RGBA")


def export_stage4_form(form_dir: Path, prefix: str, canvas_sz: int, fx: int, fy: int, is_hard: bool, fr_im: Image.Image, br_im: Image.Image):
    nat_dir = form_dir / f"Native-{canvas_sz}px"
    idle_dir = form_dir / "Idle-4F"
    idle_fdir = idle_dir / f"Frames-{canvas_sz}px"
    walk_dir = form_dir / "Walk-4F"
    walk_fdir = walk_dir / f"Frames-{canvas_sz}px"
    for d in (nat_dir, idle_fdir, walk_fdir):
        d.mkdir(parents=True, exist_ok=True)

    base_4dir = {
        "front_right": fr_im,
        "front_left":  fr_im.transpose(Image.Transpose.FLIP_LEFT_RIGHT),
        "back_left":   br_im.transpose(Image.Transpose.FLIP_LEFT_RIGHT),
        "back_right":  br_im,
    }
    idle_4dir: dict[str, list[Image.Image]] = {}
    walk_4dir: dict[str, list[Image.Image]] = {}
    for dk, _, _ in sp.DIRS:
        base_4dir[dk].save(nat_dir / f"{prefix}_{dk}.png")
        ifs = [p4c.make_idle_frame_sized(base_4dir[dk], fi, is_hard=is_hard, foot_y=fy, slug="s4_marionette", dir_key=dk) for fi in range(4)]
        wfs = [p4c.make_walk_frame_sized(base_4dir[dk], fi, is_hard=is_hard, foot_x=fx, foot_y=fy, slug="s4_marionette", dir_key=dk) for fi in range(4)]
        idle_4dir[dk] = ifs
        walk_4dir[dk] = wfs
        for fi, im in enumerate(ifs):
            im.save(idle_fdir / f"{prefix}_idle_{dk}_f0{fi}.png")
        for fi, im in enumerate(wfs):
            im.save(walk_fdir / f"{prefix}_walk_{dk}_f0{fi}.png")

    sheet = Image.new("RGBA", (canvas_sz * 4, canvas_sz), (0, 0, 0, 0))
    for i, (dk, _, _) in enumerate(sp.DIRS):
        sheet.paste(base_4dir[dk], (i * canvas_sz, 0))
    sheet.save(nat_dir / f"{prefix}_4Dir_Sheet.png")

    p4.save_4dir_sheet(idle_4dir, idle_dir / f"{prefix}_Idle_4F_Sheet.png")
    p4.save_gif(idle_4dir["front_right"], idle_dir / f"{prefix}_Idle_2x.gif", 5.0, scale=2)
    p4.save_4dir_sheet(walk_4dir, walk_dir / f"{prefix}_Walk_4F_Sheet.png")
    p4.save_gif(walk_4dir["front_right"], walk_dir / f"{prefix}_Walk_2x.gif", 6.0, scale=2)
    print(f"Re-exported anatomically connected Stage 4 {prefix} -> {form_dir}")


def main(hard_only: bool = False):
    if not hard_only:
        n_dir = S4_ROOT / "01_normal"
        n_fr = Image.open(n_dir / "Native-96px" / "s4_marionette_normal_front_right.png").convert("RGBA")
        n_bak = S4_ROOT / "tools" / "_orig_s4_norm_br_96.png"
        n_br_orig = Image.open(n_bak).convert("RGBA") if n_bak.exists() else Image.open(n_dir / "Native-96px" / "s4_marionette_normal_back_right.png").convert("RGBA")
        n_br_fixed = build_marionette_normal_back(n_br_orig)
        export_stage4_form(n_dir, "s4_marionette_normal", 96, 48, 86, False, n_fr, n_br_fixed)

    h_dir = S4_ROOT / "02_hard"
    h_fr = Image.open(h_dir / "Native-128px" / "s4_marionette_hard_front_right.png").convert("RGBA")
    h_bak = S4_ROOT / "tools" / "_orig_s4_hard_br_128.png"
    h_br_orig = Image.open(h_bak).convert("RGBA") if h_bak.exists() else Image.open(h_dir / "Native-128px" / "s4_marionette_hard_back_right.png").convert("RGBA")
    h_br_fixed = build_marionette_hard_back(h_br_orig)
    export_stage4_form(h_dir, "s4_marionette_hard", 128, 64, 118, True, h_fr, h_br_fixed)

    print("DONE! Stage 4 Marionette Back-3/4 anatomically connected rebuild complete.")


if __name__ == "__main__":
    main()
