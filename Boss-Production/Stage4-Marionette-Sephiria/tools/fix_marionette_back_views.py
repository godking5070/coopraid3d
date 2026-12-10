"""
Stage 4 Memory Puppeteer Marionette (Normal 96px & Hard 128px) — True Back-3/4 Re-Pose & Depth Fix

Fixes the anatomical/directional bug where Front-Right (FR) and Back-Right (BR)
(and correspondingly FL and BL) had identical 4-arm silhouettes:
  1. Reverses anatomical Left/Right arm handedness properly when turning from Front to Back:
       - Normal BR (facing away top-right):
           * Near side (screen-LEFT = character's LEFT arms): extended lower arm sweeping
             gracefully outward-down + mid-level upper arm IN FRONT of near shoulder!
           * Far side (screen-RIGHT = character's RIGHT arms): hooked puppet-pulling lower arm
             + high-raised upper arm tucked BEHIND the back torso/shoulder in true 3/4 depth!
           * Closes the front-view bare hip gap with a continuous navy-violet gold-trimmed
             back tailcoat drape & shifts wind-up key cleanly onto the back spine!
       - Hard BR (facing away top-right):
           * Near side (screen-LEFT = character's LEFT arms): closer, heavier foreground claw
             hanging lower & wider + near upper puppet-cross arm angled lower/broader IN FRONT!
           * Far side (screen-RIGHT = character's RIGHT arms): raised higher & tucked BEHIND
             the hunched back & pauldron, reaching away toward top-right in atmospheric 3/4 depth!
           * Closes the front-view pelvis gap with tattered navy-violet back coattails and
             cleanly preserves the arched porcelain spine + golden spool loom!
  2. Re-exports Stage 4 Normal & Hard Native 4-Dir sheets, Idle-4F, Walk-4F, and GIFs.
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
S2_TOOLS = REPO_ROOT / "Boss-Production" / "Stage2-FloraGear-Sephiria" / "tools"
sys.path.insert(0, str(S1_TOOLS))
sys.path.insert(0, str(S2_TOOLS))

import build_stage1_5proposals as p5
import build_stage1_official_p4 as p4
import build_stage1_official_4c as p4c
import build_flora_hard_dual_layer as fd
import stage1_sprites as sp

S4_ROOT = REPO_ROOT / "Boss-Production" / "Stage4-Marionette-Sephiria"
PART1_RAW = REPO_ROOT / "Boss-Production" / "Part1-AllBosses-Sephiria" / "Raw"

OUTLINE = (35, 29, 44, 255)
NAVY_DK = (41, 35, 64, 255)
NAVY_MD = (58, 46, 86, 255)
PURP_LT = (86, 62, 108, 255)
GOLD_MD = (196, 152, 86, 255)
GOLD_LT = (232, 194, 118, 255)


def darken_depth(arr: np.ndarray, factor: float = 0.87) -> np.ndarray:
    """Subtle atmospheric depth shading for far-side arms behind the torso in back-3/4 view."""
    out = arr.copy()
    m = out[:, :, 3] > 0
    # Keep very dark outline pixels untouched
    lum = 0.299 * out[:, :, 0] + 0.587 * out[:, :, 1] + 0.114 * out[:, :, 2]
    shade = m & (lum > 68)
    for c in range(3):
        out[shade, c] = np.clip(np.rint(out[shade, c].astype(np.float32) * factor), 0, 255).astype(np.uint8)
    return out


def extract_clean_arm(src: np.ndarray, mask: np.ndarray) -> np.ndarray:
    part = np.zeros_like(src)
    m = mask & (src[:, :, 3] > 0)
    part[m] = src[m]
    return fd.add_crisp_outline(fd.remove_orphan_specks(part, min_neighbors=2), OUTLINE)


def flip_x_around(part: np.ndarray, axis_x: float) -> np.ndarray:
    """Mirror a pixel part horizontally around axis_x cleanly on the exact pixel grid."""
    H, W = part.shape[:2]
    out = np.zeros_like(part)
    ys, xs = np.where(part[:, :, 3] > 0)
    nxs = np.rint(2.0 * axis_x - xs).astype(np.int32)
    ok = (nxs >= 0) & (nxs < W)
    out[ys[ok], nxs[ok]] = part[ys[ok], xs[ok]]
    return out


# =============================================================================
# 1. STAGE 4 MARIONETTE NORMAL BACK-RIGHT (96x96)
# =============================================================================
def build_marionette_normal_back(br_orig: Image.Image) -> Image.Image:
    """
    Rebuilds s4_marionette_normal_back_right.png (96x96) with TRUE back-3/4 arm handedness & pose:
      - Original BR had identical arms to FR (hooked arm on screen-left, extended palm on screen-right).
      - In TRUE Back-Right (character turned away facing top-right):
          * Character's LEFT arms (formerly on screen-right) swap to NEAR screen-LEFT:
              - Near Upper Arm: held slightly lower/closer to viewer, wrist angled outward-left
              - Near Lower Arm: extended sweeping palm arm mirrored cleanly to screen-LEFT,
                angled downward-outward (-16°) sweeping gracefully across the near foreground!
          * Character's RIGHT arms (formerly on screen-left) swap to FAR screen-RIGHT:
              - Far Upper Arm: raised HIGHER & reaching forward-up-right (+10° / dx=-2, dy=-4)
                tucked BEHIND the back shoulder/collar!
              - Far Lower Arm: curled puppet-pulling fist mirrored cleanly to screen-RIGHT,
                tucked BEHIND the waist/ribs reaching forward-right (dx=-4, dy=-2), subtly depth-shaded!
          * Back Tailcoat Drape: closes the front-view open thigh gap cleanly behind the hips
            with navy-violet fabric, purple shading, and gold trim!
          * Wind-up key: shifted to protrude cleanly from the back-left side of the spine plate!
    """
    arr = np.array(br_orig.convert("RGBA"))
    H, W = arr.shape[:2]
    a = arr[:, :, 3] > 0
    axis_x = 46.5  # vertical center of Marionette Normal's spine

    # Segment the 4 original arms cleanly (verified on grid_s4_norm_br.png)
    m_orig_ul = fd.poly_mask((H, W), [(20, 19), (41, 19), (41, 35), (37, 42), (20, 42)])   # Orig upper-left (char's RIGHT upper)
    m_orig_ll = fd.poly_mask((H, W), [(20, 41), (36, 41), (41, 47), (41, 55), (20, 55)])   # Orig lower-left (char's RIGHT lower hooked!)
    m_orig_ur = fd.poly_mask((H, W), [(54, 21), (74, 21), (74, 42), (55, 42), (54, 34)])   # Orig upper-right (char's LEFT upper)
    m_orig_lr = fd.poly_mask((H, W), [(54, 44), (75, 44), (75, 55), (53, 55)])             # Orig lower-right (char's LEFT lower palm!)

    # Keep wind-up key (x=36..41, y=41..47) on torso, exclude from lower-left arm
    key_m = fd.poly_mask((H, W), [(35, 40), (42, 40), (42, 48), (35, 48)])
    m_orig_ll &= ~key_m

    # Extract each arm cleanly
    char_r_upper = extract_clean_arm(arr, m_orig_ul)  # Character's RIGHT upper (was screen-left)
    char_r_lower = extract_clean_arm(arr, m_orig_ll)  # Character's RIGHT lower hooked (was screen-left)
    char_l_upper = extract_clean_arm(arr, m_orig_ur)  # Character's LEFT upper (was screen-right)
    char_l_lower = extract_clean_arm(arr, m_orig_lr)  # Character's LEFT lower palm (was screen-right)

    # Remove all 4 old arms from torso+head+legs base
    all_arms = m_orig_ul | m_orig_ll | m_orig_ur | m_orig_lr
    torso = arr.copy()
    torso[all_arms] = (0, 0, 0, 0)

    # Close the open front-view crotch/hip window with a proper navy-violet gold-trimmed BACK tailcoat drape!
    t_im = Image.fromarray(torso, "RGBA")
    td = ImageDraw.Draw(t_im)
    # Back tailcoat center panel descending from waist (y=50) with pointed gothic hem!
    td.polygon([(42, 50), (52, 50), (54, 61), (51, 67), (48, 63), (44, 67), (40, 61)], fill=NAVY_MD, outline=OUTLINE)
    td.polygon([(44, 52), (50, 52), (51, 62), (48, 61), (45, 63), (43, 60)], fill=PURP_LT)
    td.line([(45, 53), (45, 61)], fill=NAVY_DK)
    td.line([(49, 53), (50, 62)], fill=NAVY_DK)
    # Gold hem embroidery following pointed gothic tails
    td.line([(41, 61), (44, 65), (48, 62), (51, 65), (53, 61)], fill=GOLD_MD)
    td.point((47, 58), fill=GOLD_LT)
    # Re-stamp waist belt cleanly across y=49..51
    td.rectangle([43, 49, 51, 51], fill=NAVY_DK)
    td.rectangle([45, 49, 49, 50], fill=GOLD_MD)
    torso = np.array(t_im)
    torso = fd.add_crisp_outline(fd.remove_orphan_specks(torso, min_neighbors=2), OUTLINE)

    # NOW RE-MOUNT ALL 4 ARMS WITH TRUE BACK-3/4 HANDEDNESS & DISTINCT DEPTH POSES!
    # 1) FAR-SIDE ARMS (screen-RIGHT = Character's RIGHT arms, mirrored across axis_x & tucked BEHIND torso!)
    far_upper = flip_x_around(char_r_upper, axis_x)
    far_upper = fd.rotate_part_pixel_nearest(far_upper, 55.0, 39.0, angle_deg=-10.0, dx=-3.0, dy=-2.0)
    far_upper = darken_depth(fd.add_crisp_outline(fd.remove_orphan_specks(far_upper), OUTLINE), 0.90)

    far_lower = flip_x_around(char_r_lower, axis_x)
    far_lower = fd.rotate_part_pixel_nearest(far_lower, 53.0, 48.0, angle_deg=-14.0, dx=-4.0, dy=-2.0)
    far_lower = darken_depth(fd.add_crisp_outline(fd.remove_orphan_specks(far_lower), OUTLINE), 0.88)

    # 2) NEAR-SIDE ARMS (screen-LEFT = Character's LEFT arms, mirrored across axis_x & IN FRONT of torso!)
    near_upper = flip_x_around(char_l_upper, axis_x)
    near_upper = fd.rotate_part_pixel_nearest(near_upper, 38.0, 39.0, angle_deg=-8.0, dx=0.0, dy=+2.0)
    near_upper = fd.add_crisp_outline(fd.remove_orphan_specks(near_upper), OUTLINE)

    near_lower = flip_x_around(char_l_lower, axis_x)
    near_lower = fd.rotate_part_pixel_nearest(near_lower, 40.0, 48.0, angle_deg=-10.0, dx=0.0, dy=+1.0)
    near_lower = fd.add_crisp_outline(fd.remove_orphan_specks(near_lower), OUTLINE)

    # Layer strictly back-to-front:
    #   [1] Far-side arms (behind back torso!) -> [2] Back torso + tailcoat + head -> [3] Near-side arms (foreground!)
    out = np.zeros_like(arr)
    out = fd.composite_over(out, far_lower)
    out = fd.composite_over(out, far_upper)
    out = fd.composite_over(out, torso)
    out = fd.composite_over(out, near_lower)
    out = fd.composite_over(out, near_upper)

    # Re-stamp crisp back spine harness & shoulder pauldrons cleanly over arm roots so shoulder seams look hand-pixelled!
    spine_keep = a & fd.poly_mask((H, W), [(38, 35), (55, 35), (55, 53), (38, 53)]) & (~key_m)
    out[spine_keep] = torso[spine_keep]
    # Keep golden wind-up key cleanly visible on upper-left back
    key_pixels = a & key_m
    out[key_pixels] = arr[key_pixels]

    out = fd.add_crisp_outline(fd.remove_orphan_specks(out, min_neighbors=2), OUTLINE)
    return Image.fromarray(out, "RGBA")


# =============================================================================
# 2. STAGE 4 MARIONETTE HARD BACK-RIGHT (128x128)
# =============================================================================
def build_marionette_hard_back(br_orig: Image.Image) -> Image.Image:
    """
    Rebuilds s4_marionette_hard_back_right.png (128x128) with TRUE back-3/4 arm handedness & pose:
      - Original Hard BR copied all 4 monstrous arms, claws, and legs verbatim from Front-Right!
      - In TRUE Back-Right (facing AWAY toward top-right):
          * Swap Left/Right anatomical arms across torso center (x=64.0):
              - NEAR side (screen-LEFT = character's LEFT arms, closer to camera):
                  * Near Upper Arm: swung slightly LOWER & wider (-10°, dy=+4) in foreground!
                  * Near Lower Giant Claw: draped LOWER & forward-downward (-12°, dx=+2, dy=+4)
                    looming closer to the viewer in front of the near hip!
              - FAR side (screen-RIGHT = character's RIGHT arms, further from camera reaching top-right):
                  * Far Upper Arm: raised HIGHER & reaching away toward top-right (-14°, dx=-5, dy=-5)
                    tucked cleanly BEHIND the hunched back & white hair/pauldron!
                  * Far Lower Giant Claw: raised HIGHER & tucked BEHIND the right torso/coat
                    (-18°, dx=-6, dy=-5), slightly depth-shaded so 3/4 distance reads instantly!
          * Add tattered navy-violet back coattails draping across the lower spine/hips so the
            back silhouette is unmistakably viewed from behind!
    """
    arr = np.array(br_orig.convert("RGBA"))
    H, W = arr.shape[:2]
    a = arr[:, :, 3] > 0
    axis_x = 64.5

    # Segment the 4 original arms cleanly (verified directly on grid_s4_hard_br.png!)
    # Orig Upper-Left (char's RIGHT upper): x=16..46, y=26..59
    m_orig_ul = fd.poly_mask((H, W), [(14, 25), (46, 25), (46, 48), (38, 60), (14, 60)])
    # Orig Lower-Left giant claw (char's RIGHT lower): x=10..48, y=64..104
    # Keep far-left leg & tattered coat edge at x>=38, y>=80 intact on torso!
    m_orig_ll = fd.poly_mask((H, W), [(8, 62), (48, 62), (48, 76), (37, 81), (34, 102), (8, 104)])
    # Orig Upper-Right (char's LEFT upper): x=88..112, y=29..65
    m_orig_ur = fd.poly_mask((H, W), [(88, 28), (114, 28), (114, 64), (92, 64), (88, 52)])
    # Orig Lower-Right giant claw (char's LEFT lower): x=81..119, y=69..108
    m_orig_lr = fd.poly_mask((H, W), [(80, 68), (120, 68), (120, 108), (94, 108), (92, 86), (80, 82)])

    char_r_upper = extract_clean_arm(arr, m_orig_ul)
    char_r_lower = extract_clean_arm(arr, m_orig_ll)
    char_l_upper = extract_clean_arm(arr, m_orig_ur)
    char_l_lower = extract_clean_arm(arr, m_orig_lr)

    all_arms = m_orig_ul | m_orig_ll | m_orig_ur | m_orig_lr
    torso = arr.copy()
    torso[all_arms] = (0, 0, 0, 0)

    # Enrich the back coat tails across the lower spine/hips with jagged gothic tatters matching the side tails!
    t_im = Image.fromarray(torso, "RGBA")
    td = ImageDraw.Draw(t_im)
    td.polygon([(50, 80), (77, 80), (79, 93), (73, 98), (69, 91), (64, 99), (59, 92), (54, 97), (50, 91)], fill=NAVY_MD, outline=OUTLINE)
    td.polygon([(53, 82), (74, 82), (75, 91), (72, 94), (69, 89), (64, 95), (60, 89), (55, 93), (53, 89)], fill=PURP_LT)
    td.line([(59, 83), (59, 91)], fill=NAVY_DK)
    td.line([(68, 83), (69, 91)], fill=NAVY_DK)
    td.line([(52, 91), (55, 95), (59, 91), (64, 97), (69, 90), (73, 96), (77, 92)], fill=GOLD_MD)
    td.point((64, 88), fill=GOLD_LT)
    torso_patched = np.array(t_im)
    # Keep original spine vertebrae (x=58..71, y=54..85) crisp on top of coat top edge
    spine_orig = a & fd.poly_mask((H, W), [(56, 52), (73, 52), (73, 85), (56, 85)])
    torso_patched[spine_orig] = arr[spine_orig]
    # Remove detached tiny shoulder socket stump at left edge of left pauldron (x=33..39, y=50..59)
    stump_clean = fd.poly_mask((H, W), [(32, 50), (39, 50), (39, 60), (32, 60)])
    torso_patched[stump_clean] = (0, 0, 0, 0)
    torso = fd.add_crisp_outline(fd.remove_orphan_specks(torso_patched, min_neighbors=2), OUTLINE)

    # RE-MOUNT ALL 4 ARMS WITH TRUE BACK-3/4 HANDEDNESS & DISTINCT DEPTH POSES!
    # 1) FAR-SIDE ARMS (screen-RIGHT = Character's RIGHT arms, mirrored across axis_x & tucked BEHIND back!)
    far_upper = flip_x_around(char_r_upper, axis_x)
    far_upper = fd.rotate_part_pixel_nearest(far_upper, 86.0, 56.0, angle_deg=-13.0, dx=-5.0, dy=-4.0)
    far_upper = darken_depth(fd.add_crisp_outline(fd.remove_orphan_specks(far_upper), OUTLINE), 0.87)

    far_lower = flip_x_around(char_r_lower, axis_x)
    far_lower = fd.rotate_part_pixel_nearest(far_lower, 84.0, 74.0, angle_deg=-18.0, dx=-6.0, dy=-5.0)
    far_lower = darken_depth(fd.add_crisp_outline(fd.remove_orphan_specks(far_lower), OUTLINE), 0.85)

    # 2) NEAR-SIDE ARMS (screen-LEFT = Character's LEFT arms, mirrored across axis_x & IN FRONT!)
    near_upper = flip_x_around(char_l_upper, axis_x)
    near_upper = fd.rotate_part_pixel_nearest(near_upper, 41.0, 56.0, angle_deg=-6.0, dx=+2.0, dy=+2.0)
    near_upper = fd.add_crisp_outline(fd.remove_orphan_specks(near_upper), OUTLINE)

    near_lower = flip_x_around(char_l_lower, axis_x)
    near_lower = fd.rotate_part_pixel_nearest(near_lower, 44.0, 74.0, angle_deg=-10.0, dx=+2.0, dy=+4.0)
    near_lower = fd.add_crisp_outline(fd.remove_orphan_specks(near_lower), OUTLINE)

    # Layer back-to-front:
    out = np.zeros_like(arr)
    out = fd.composite_over(out, far_lower)
    out = fd.composite_over(out, far_upper)
    out = fd.composite_over(out, torso)
    out = fd.composite_over(out, near_lower)
    out = fd.composite_over(out, near_upper)

    # Keep near-left shoulder pauldron (x=39..53, y=48..66) cleanly overlapping the arm socket!
    pauldron_keep = a & fd.poly_mask((H, W), [(39, 48), (53, 48), (53, 66), (39, 66)])
    out[pauldron_keep] = arr[pauldron_keep]

    out = fd.add_crisp_outline(fd.remove_orphan_specks(out, min_neighbors=2), OUTLINE)
    return Image.fromarray(out, "RGBA")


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
        ifs = [p4c.make_idle_frame_sized(base_4dir[dk], fi, is_hard=is_hard, foot_y=fy) for fi in range(4)]
        wfs = [p4c.make_walk_frame_sized(base_4dir[dk], fi, is_hard=is_hard, foot_x=fx, foot_y=fy) for fi in range(4)]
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
    print(f"Re-exported fixed Stage 4 {prefix} -> {form_dir}")


def main():
    # Normal (96x96)
    n_dir = S4_ROOT / "01_normal"
    n_fr = Image.open(n_dir / "Native-96px" / "s4_marionette_normal_front_right.png").convert("RGBA")
    n_br_orig = Image.open(n_dir / "Native-96px" / "s4_marionette_normal_back_right.png").convert("RGBA")
    # Save original raw backup once if not already saved so re-running this script is 100% idempotent!
    n_bak = S4_ROOT / "tools" / "_orig_s4_norm_br_96.png"
    if not n_bak.exists():
        n_br_orig.save(n_bak)
    else:
        n_br_orig = Image.open(n_bak).convert("RGBA")
    n_br_fixed = build_marionette_normal_back(n_br_orig)
    export_stage4_form(n_dir, "s4_marionette_normal", 96, 48, 86, False, n_fr, n_br_fixed)

    # Hard (128x128)
    h_dir = S4_ROOT / "02_hard"
    h_fr = Image.open(h_dir / "Native-128px" / "s4_marionette_hard_front_right.png").convert("RGBA")
    h_br_orig = Image.open(h_dir / "Native-128px" / "s4_marionette_hard_back_right.png").convert("RGBA")
    h_bak = S4_ROOT / "tools" / "_orig_s4_hard_br_128.png"
    if not h_bak.exists():
        h_br_orig.save(h_bak)
    else:
        h_br_orig = Image.open(h_bak).convert("RGBA")
    h_br_fixed = build_marionette_hard_back(h_br_orig)
    export_stage4_form(h_dir, "s4_marionette_hard", 128, 64, 118, True, h_fr, h_br_fixed)

    print("DONE! Stage 4 Marionette Normal & Hard Back-3/4 views fixed cleanly.")


if __name__ == "__main__":
    main()
