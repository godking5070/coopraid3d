# -*- coding: utf-8 -*-
"""
Build ULTRA-CRISP, 4-Direction Core Attack Skill Pack (4 Flagship Skills) for
Proposal C ("3번 수호기사" — 03_compact_chunky_34px, 35px hero on 96x96 RGBA, FOOT=(48, 76)):

  1. 01_flash_slash   (1-1 섬광 베기 · Flash Slash · 6F · 12 FPS)
  2. 02_holy_cross    (1-2 신성 교차베기 · Holy Cross Slash · 6F · 12 FPS)
  3. 03_dawn_blade    (1-3 여명의 검격 · Dawn Blade · 8F · 12 FPS · + vfx_01_dawn_cross_burst)
  4. 04_shield_bash   (4 심판의 방패치기 · Judgment Shield Bash · 6F · 12 FPS · + vfx_06_counter_impact)

Pipeline guarantees 100% parity with finalized Idle 8F & Run 6F:
  - Connected-component isolation on pure-white NB3 sheets (0 cross-frame bleed!)
  - Native pixel-block pitch calibration locked to standing 35px height (zero BOX blur!)
  - Exterior flood-fill transparency (preserves crisp pure-ivory hair & white armor!)
  - Exact 4-C Boss-Matched Palette quantization + 5번 sapphire/sclera/blush eye lock
  - Pure-pixel 2단계 클린 스테인드글라스 (Stained Glass Tier-2) sword & shield motion trails
  - Outputs BOTH clean Body-Only sheets and Combat-Ready (+Trail) 4-Dir sheets + 3x QA sheet
"""

import os
import math
import json
import shutil
from collections import deque
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageOps

ROOT = r"C:\Users\godki\orca\workspaces\Astella\Character-resource"
_BRAIN_CANDIDATES = [
    r"C:\Users\godki\AppData\Roaming\orca\agy-sessions\fd2ade56d112b01dc233c2e4d01fdcbb\brain\678d6bb0-46de-46ad-af14-e94c13850cf6",
    r"C:\Users\godki\.gemini\antigravity-cli\brain\678d6bb0-46de-46ad-af14-e94c13850cf6",
]
BRAIN_DIR = next((d for d in _BRAIN_CANDIDATES if os.path.isdir(d)), _BRAIN_CANDIDATES[0])
PROP_C_DIR = os.path.join(
    ROOT,
    "Character-Production",
    "Playable12-Sephiria-Tiny",
    "BossMatched-5Concepts",
    "03_compact_chunky_34px",
)
ANIM_DIR = os.path.join(PROP_C_DIR, "Animations")
RAW_DIR = os.path.join(ANIM_DIR, "Raw")
ATTACKS_DIR = os.path.join(ANIM_DIR, "Attacks")

CANVAS = 96
CENTER_X = 48
FOOT_Y = 76
DIRS = ["front_right", "front_left", "back_right", "back_left"]

# Canonical 4-C Boss-Matched Palette + finalized 5번 eye/blush colors
COL_OUT = np.array([33, 27, 43, 255], dtype=np.uint8)       # #211b2b
HAIR_BANG = np.array([246, 242, 230, 255], dtype=np.uint8)
SKIN_LIGHT = np.array([248, 222, 198, 255], dtype=np.uint8)
SKIN_SHADE = np.array([224, 184, 158, 255], dtype=np.uint8)
BLUSH = np.array([240, 174, 162, 255], dtype=np.uint8)
LASH_SOFT = np.array([58, 44, 72, 255], dtype=np.uint8)
LASH_DARK = np.array([33, 27, 43, 255], dtype=np.uint8)
SCLERA = np.array([250, 248, 244, 255], dtype=np.uint8)
EYE_TOP = np.array([24, 46, 112, 255], dtype=np.uint8)
EYE_BOT = np.array([76, 148, 242, 255], dtype=np.uint8)

PALETTE_RGB = np.array([
    [33, 27, 43],     # dark-plum outline
    [56, 46, 62],     # charcoal-plum seam
    [24, 46, 112],    # deep sapphire eye
    [76, 148, 242],   # bright sapphire eye
    [28, 42, 78],     # midnight navy deep
    [44, 64, 110],    # royal navy mid
    [72, 96, 148],    # royal navy highlight
    [118, 82, 40],    # antique bronze shadow
    [168, 122, 48],   # antique brass
    [216, 168, 66],   # burnished antique gold
    [246, 214, 118],  # gold specular glint
    [224, 184, 158],  # skin shadow
    [248, 222, 198],  # warm face skin
    [240, 174, 162],  # cheek blush
    [108, 100, 116],  # cool slate deep shadow
    [152, 144, 152],  # warm lavender-grey shadow
    [198, 190, 180],  # antique ivory mid
    [232, 224, 208],  # bright ivory light
    [250, 246, 236],  # pure ivory specular
    [138, 148, 168],  # steel blade shade
    [204, 212, 226],  # steel blade mid
    [248, 250, 255],  # steel blade highlight
], dtype=np.float32)

# Stained Glass Tier-2 Pure-Pixel VFX Palette (Zero Blur, crisp 1px rim!)
SG_RIM   = np.array([40, 32, 68, 255], dtype=np.uint8)      # dark indigo stained-glass lead rim
SG_BLUE  = np.array([58, 118, 222, 255], dtype=np.uint8)    # royal cathedral cobalt
SG_CYAN  = np.array([122, 236, 255, 255], dtype=np.uint8)   # stained-glass luminous cyan
SG_GOLD  = np.array([245, 204, 88, 255], dtype=np.uint8)    # holy dawn gold
SG_WARM  = np.array([255, 232, 148, 255], dtype=np.uint8)   # pale sunlit gold
SG_CORE  = np.array([255, 254, 244, 255], dtype=np.uint8)   # pure dawn-ivory core
SG_ROSE  = np.array([242, 154, 214, 255], dtype=np.uint8)   # delicate rose-glass sparkle

SKILLS = [
    dict(
        slug="01_flash_slash",
        key="1-1",
        ko="섬광 베기",
        en="Flash Slash",
        fps=12.0,
        hit_frame=2,
        vfx_id=None,
        raw_fr="paladin_flash_slash_1x6_1797384228082.jpg",
        raw_br="paladin_br_flash_slash_1x6_1797384293223.jpg",
        rows=1, cols=6,
        recover_idx=5,
        phases=["F0 Ready", "F1 Windup", "F2 Strike!", "F3 Follow", "F4 Recoil", "F5 Recover"],
        lunge_x=[0, -2, 5, 6, 3, 0],
        jump_y=[0, 0, 0, 0, 0, 0],
    ),
    dict(
        slug="02_holy_cross",
        key="1-2",
        ko="신성 교차베기",
        en="Holy Cross Slash",
        fps=12.0,
        hit_frame=3,
        vfx_id="vfx_holy_cross_x",
        raw_fr="paladin_holy_cross_slash_1x6_v3_1797384419904.jpg",
        raw_br="paladin_holy_cross_slash_1x6_1797384475210.jpg",
        rows=1, cols=6,
        recover_idx=5,
        phases=["F0 Coil", "F1 Rise Slash!", "F2 Cross Pivot", "F3 Cross Cut!", "F4 Follow", "F5 Recover"],
        lunge_x=[-1, 3, 2, 6, 5, 0],
        jump_y=[0, 0, -2, 0, 0, 0],
    ),
    dict(
        slug="03_dawn_blade",
        key="1-3",
        ko="여명의 검격",
        en="Dawn Blade",
        fps=12.0,
        hit_frame=4,
        vfx_id="vfx_01_dawn_cross_burst",
        raw_fr="dawn_blade_sprite_sheet_1797384540804.jpg",
        raw_br="guardian_dawn_blade_sheet_1797384596808.jpg",
        rows=2, cols=4,
        recover_idx=7,
        phases=["F0 Crouch", "F1 Leap Up", "F2 Apex High", "F3 Plunge!", "F4 Slam Impact!", "F5 Hold", "F6 Rise", "F7 Recover"],
        lunge_x=[-1, 1, 2, 4, 6, 5, 2, 0],
        jump_y=[0, -4, -9, -5, 0, 0, 0, 0],
    ),
    dict(
        slug="04_shield_bash",
        key="4",
        ko="심판의 방패치기",
        en="Judgment Shield Bash",
        fps=12.0,
        hit_frame=1,
        vfx_id="vfx_06_counter_impact",
        raw_fr="judgment_shield_bash_1x6_v2_1797384687152.jpg",
        raw_br="guardian_judgment_shield_bash_1x6_1797423769348.jpg",
        rows=1, cols=6,
        recover_idx=5,
        phases=["F0 Brace", "F1 Bash Impact!", "F2 Peak Guard", "F3 Recoil Hold", "F4 Pull Back", "F5 Recover"],
        lunge_x=[0, 2, 2, 1, 1, 0],
        jump_y=[0, 0, 0, 0, 0, 0],
    ),
    dict(
        slug="05_shield_combo",
        key="2-1",
        ko="방패 연격",
        en="Shield Combo",
        fps=12.0,
        hit_frame=4,
        vfx_id="vfx_02_shield_slam_impact",
        vfx_mode="target_hitbox",
        raw_fr="guardian_shield_combo_2x4_1797470115079.jpg",
        raw_br="shield_combo_2x4_sheet_v3_1797470250144.jpg",
        rows=2, cols=4,
        recover_idx=7,
        phases=["F0 Brace", "F1 Bash!", "F2 Lift High", "F3 Plunge", "F4 Ground Slam!", "F5 Guard Hold", "F6 Stand", "F7 Recover"],
        lunge_x=[0, 2, 1, 2, 2, 2, 1, 0],
        jump_y=[0, 0, 0, 0, 0, 0, 0, 0],
    ),
    dict(
        slug="06_sword_wave",
        key="2-2",
        ko="성검 파동",
        en="Holy Sword Wave",
        fps=12.0,
        hit_frame=3,
        vfx_id="vfx_03_sword_wave_proj",
        vfx_mode="target_hitbox",
        raw_fr="guardian_holy_sword_wave_8f_sheet_v2_1797506322883.jpg",
        raw_br="holy_sword_wave_br_sheet_v3_1797506459242.jpg",
        rows=2, cols=4,
        recover_idx=7,
        phases=["F0 Dash Coil", "F1 Surge Step", "F2 High Windup", "F3 Wave Cleave!", "F4 Shockwave!", "F5 Recoil", "F6 Snap Rise", "F7 Recover"],
        lunge_x=[-2, 1, 3, 6, 5, 3, 1, 0],
        jump_y=[0, -2, 0, 0, 0, 0, 0, 0],
    ),
    dict(
        slug="07_judgment_combo",
        key="2-3",
        ko="심판 연격",
        en="Judgment Combo",
        fps=12.0,
        hit_frame=4,
        vfx_id="vfx_04_judgment_heaven_sword",
        vfx_mode="target_hitbox",
        raw_fr="judgment_combo_spritesheet_v2_1797502941188.jpg",
        raw_br="guardian_c_br_judgment_combo_sheet_v3_1797503069400.jpg",
        rows=2, cols=4,
        recover_idx=7,
        phases=["F0 Low Coil", "F1 Shield Upper!", "F2 Air Vault", "F3 Sky Oath!", "F4 Meteor Cleave!", "F5 Slam Hold", "F6 Snap Rise", "F7 Recover"],
        lunge_x=[-1, 2, 2, 3, 5, 4, 2, 0],
        jump_y=[0, 0, -6, -10, 0, 0, 0, 0],
    ),
    dict(
        slug="08_light_sword",
        key="3-1",
        ko="심판의 빛검",
        en="Heavenly Light Sword",
        fps=12.0,
        hit_frame=2,
        vfx_id="vfx_light_sword_call",
        vfx_mode="ranged_summon",
        raw_fr="guardian_skyward_sword_raise_sheet_v2_1797539858410.jpg",
        raw_br="guardian_c_br_skyward_sword_6f_v3_1797539952393.jpg",
        rows=1, cols=6,
        recover_idx=5,
        phases=["F0 Ready", "F1 Lift Sword", "F2 Skyward Call!", "F3 Radiant Hold", "F4 Lower", "F5 Recover"],
        lunge_x=[0, 0, 0, 0, 0, 0],
        jump_y=[0, 0, 0, 0, 0, 0],
    ),
]


def get_font(size=14, bold=False):
    for p in (
        r"C:\Windows\Fonts\malgunbd.ttf" if bold else r"C:\Windows\Fonts\malgun.ttf",
        r"C:\Windows\Fonts\arialbd.ttf" if bold else r"C:\Windows\Fonts\arial.ttf",
    ):
        if os.path.exists(p):
            try:
                return ImageFont.truetype(p, size)
            except Exception:
                pass
    return ImageFont.load_default()


# ---------------------------------------------------------------------------
# 1. Connected-Component Raw Extraction & Zero-Blur Native Grid Decimation
# ---------------------------------------------------------------------------
def extract_ordered_components(rgb_arr, rows, cols):
    """
    Extract exact (rows * cols) connected foreground components from a white-background sheet.
    Each component returns (tight_rgb, tight_mask, orig_bbox) ordered row-major left-to-right.
    """
    H, W, _ = rgb_arr.shape
    # Step 1: Exterior white flood fill so white hair/armor inside outlines stay 100% opaque!
    is_near_white = (rgb_arr[:, :, 0] > 236) & (rgb_arr[:, :, 1] > 236) & (rgb_arr[:, :, 2] > 236)
    ext_bg = np.zeros((H, W), dtype=bool)
    q = deque()
    for x in range(W):
        if is_near_white[0, x]:
            ext_bg[0, x] = True; q.append((0, x))
        if is_near_white[H - 1, x]:
            ext_bg[H - 1, x] = True; q.append((H - 1, x))
    for y in range(H):
        if is_near_white[y, 0] and not ext_bg[y, 0]:
            ext_bg[y, 0] = True; q.append((y, 0))
        if is_near_white[y, W - 1] and not ext_bg[y, W - 1]:
            ext_bg[y, W - 1] = True; q.append((y, W - 1))

    while q:
        cy, cx = q.popleft()
        for dy, dx in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            ny, nx = cy + dy, cx + dx
            if 0 <= ny < H and 0 <= nx < W and not ext_bg[ny, nx] and is_near_white[ny, nx]:
                ext_bg[ny, nx] = True
                q.append((ny, nx))

    fg = ~ext_bg
    # Dilate slightly by 1px for BFS labeling to catch any 1px disconnected anti-aliased tip,
    # then intersect back with true fg when saving each component mask.
    labels = np.zeros((H, W), dtype=np.int32)
    cur_lbl = 0
    comps = []
    for y in range(H):
        for x in range(W):
            if fg[y, x] and labels[y, x] == 0:
                cur_lbl += 1
                cq = deque([(y, x)])
                labels[y, x] = cur_lbl
                ys, xs = [y], [x]
                while cq:
                    cy, cx = cq.popleft()
                    for dy, dx in ((-1, 0), (1, 0), (0, -1), (0, 1), (-1, -1), (-1, 1), (1, -1), (1, 1)):
                        ny, nx = cy + dy, cx + dx
                        if 0 <= ny < H and 0 <= nx < W and fg[ny, nx] and labels[ny, nx] == 0:
                            labels[ny, nx] = cur_lbl
                            cq.append((ny, nx))
                            ys.append(ny); xs.append(nx)
                if len(ys) >= 1500:
                    y0, y1 = min(ys), max(ys) + 1
                    x0, x1 = min(xs), max(xs) + 1
                    comps.append((cur_lbl, x0, y0, x1, y1, (x0 + x1) / 2.0, (y0 + y1) / 2.0))

    expected = rows * cols
    assert len(comps) == expected, f"Expected {expected} components, found {len(comps)}"

    # Sort into row-major order
    if rows == 1:
        comps.sort(key=lambda c: c[5])
    else:
        comps.sort(key=lambda c: c[6])
        ordered = []
        for r in range(rows):
            row_c = sorted(comps[r * cols:(r + 1) * cols], key=lambda c: c[5])
            ordered.extend(row_c)
        comps = ordered

    results = []
    for lbl, x0, y0, x1, y1, _, _ in comps:
        # Also absorb any tiny satellite speck within 6px of this component's bbox that isn't another main comp
        sub_mask = (labels[y0:y1, x0:x1] == lbl)
        sub_rgb = rgb_arr[y0:y1, x0:x1].copy()
        results.append((sub_rgb, sub_mask, (x0, y0, x1, y1)))
    return results


def quantize_rgb_to_4c(rgb_arr, mask):
    """Nearest-color quantization in weighted perceptual RGB space to our exact 22-color 4-C palette."""
    h, w, _ = rgb_arr.shape
    out = np.zeros((h, w, 4), dtype=np.uint8)
    ys, xs = np.where(mask)
    if len(ys) == 0:
        return out
    pix = rgb_arr[ys, xs].astype(np.float32)  # (N, 3)
    # Perceptual weights emphasizing blue/green accuracy for sapphire eyes & gold trim
    weights = np.array([2.0, 4.0, 3.0], dtype=np.float32)
    diff = pix[:, None, :] - PALETTE_RGB[None, :, :]  # (N, P, 3)
    dist = np.sum((diff ** 2) * weights[None, None, :], axis=2)
    idx = np.argmin(dist, axis=1)
    q_rgb = PALETTE_RGB[idx].astype(np.uint8)
    out[ys, xs, :3] = q_rgb
    out[ys, xs, 3] = 255
    return out


def resample_native_block_grid(sub_rgb, sub_mask, step):
    """
    Zero-Blur pixel-block sampler: samples the exact center median of each native NB3 pixel cell
    (step x step), eliminating JPEG ringing and preserving 100% crisp 1px edges and outlines!
    """
    h, w = sub_mask.shape
    gw = max(1, int(round(w / step)))
    gh = max(1, int(round(h / step)))
    sampled_rgb = np.zeros((gh, gw, 3), dtype=np.uint8)
    sampled_mask = np.zeros((gh, gw), dtype=bool)

    for gy in range(gh):
        # Sample inner 50% core of each pixel block to avoid JPEG edge ringing!
        y_center = (gy + 0.5) * step
        ya = max(0, int(math.floor(y_center - step * 0.28)))
        yb = min(h, max(ya + 1, int(math.ceil(y_center + step * 0.28))))
        for gx in range(gw):
            x_center = (gx + 0.5) * step
            xa = max(0, int(math.floor(x_center - step * 0.28)))
            xb = min(w, max(xa + 1, int(math.ceil(x_center + step * 0.28))))
            m_blk = sub_mask[ya:yb, xa:xb]
            if m_blk.mean() >= 0.45:
                pix = sub_rgb[ya:yb, xa:xb][m_blk]
                sampled_rgb[gy, gx] = np.median(pix, axis=0).astype(np.uint8)
                sampled_mask[gy, gx] = True

    return quantize_rgb_to_4c(sampled_rgb, sampled_mask)


def seal_outline(arr):
    """
    Strip stray 1px JPEG-ringing halo specks sticking OUTSIDE the dark-plum #211b2b / #382e3e
    outer outline (e.g., #989098 / #6c6474 / pale grey pixels whose ONLY opaque 4-neighbors
    are dark outline pixels — guarantees razor-clean boot corners and outer silhouettes!).
    """
    h, w, _ = arr.shape
    out = arr.copy()
    OUTLINE_COLS = {(33, 27, 43), (56, 46, 62)}
    HALO_COLS = {(152, 144, 152), (108, 100, 116), (198, 190, 180), (232, 224, 208), (250, 246, 236)}

    for _ in range(2):
        alpha = out[:, :, 3] >= 128
        to_clear = []
        for y in range(1, h - 1):
            for x in range(1, w - 1):
                if not alpha[y, x]:
                    continue
                rgb = (int(out[y, x, 0]), int(out[y, x, 1]), int(out[y, x, 2]))
                nbs = []
                bg_cnt = 0
                for dy, dx in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                    if alpha[y + dy, x + dx]:
                        nbs.append((int(out[y + dy, x + dx, 0]), int(out[y + dy, x + dx, 1]), int(out[y + dy, x + dx, 2])))
                    else:
                        bg_cnt += 1
                # Case 1: Isolated pale whisker (<= 1 opaque neighbor)
                if len(nbs) <= 1 and rgb[0] > 220 and rgb[1] > 220 and rgb[2] > 220:
                    to_clear.append((y, x))
                # Case 2: Exterior grey/pale JPEG-fringe dot sitting strictly OUTSIDE dark outline!
                elif bg_cnt >= 2 and rgb in HALO_COLS and len(nbs) >= 1 and all(c in OUTLINE_COLS for c in nbs):
                    to_clear.append((y, x))
        if not to_clear:
            break
        for y, x in to_clear:
            out[y, x] = 0
    return out


def prune_small(arr, min_px=12):
    h, w, _ = arr.shape
    vis = np.zeros((h, w), dtype=bool)
    for y in range(h):
        for x in range(w):
            if arr[y, x, 3] >= 128 and not vis[y, x]:
                q = deque([(y, x)])
                vis[y, x] = True
                pts = []
                while q:
                    cy, cx = q.popleft()
                    pts.append((cy, cx))
                    for dy, dx in ((-1, 0), (1, 0), (0, -1), (0, 1), (-1, -1), (-1, 1), (1, -1), (1, 1)):
                        ny, nx = cy + dy, cx + dx
                        if 0 <= ny < h and 0 <= nx < w and arr[ny, nx, 3] >= 128 and not vis[ny, nx]:
                            vis[ny, nx] = True
                            q.append((ny, nx))
                if len(pts) < min_px:
                    for py, px in pts:
                        arr[py, px] = 0
    return arr


def lock_5_eyes_on_fr(arr, debug_tag=""):
    """
    Bulletproof 5번 eye lock for 35px chibi FR frames:
    1. Strict 4-connected face skin cluster (ONLY SKIN_LIGHT / SKIN_SHADE / BLUSH) -> NEVER crosses
       the 1px dark chin outline into neck/chest armor!
    2. Finds exact blue/navy iris pixels strictly inside the face box [fx0..fx1, fy0..fy1].
    3. Wipes the ENTIRE face eye band [ey-1 .. ey+1] cleanly and stamps crisp symmetrical 5번 eyes
       with ZERO stacked/double eyes and ZERO forehead drift!
    """
    out = arr.copy()
    a = out[:, :, 3] >= 128
    ys_all, _ = np.where(a)
    if len(ys_all) == 0:
        return out
    foot_y = int(ys_all.max())

    r = out[:, :, 0].astype(int)
    g = out[:, :, 1].astype(int)
    b = out[:, :, 2].astype(int)

    # Exact palette match for face skin / blush ONLY (never gold pauldrons or white armor!)
    is_skin_light = (r == 248) & (g == 222) & (b == 198)
    is_skin_shade = (r == 224) & (g == 184) & (b == 158)
    is_blush      = (r == 240) & (g == 174) & (b == 162)
    skin_m = a & (is_skin_light | is_skin_shade | is_blush)
    # Exclude only boots/lower knees (bottom 11px) so deep crouches (like Dawn Blade F0) stay 100% included!
    skin_m[max(0, foot_y - 11):, :] = False

    # Find largest 8-connected (radius 1 ONLY — never jumps across chin/neck!) skin cluster = face!
    vis = np.zeros_like(skin_m)
    clusters = []
    for y in range(CANVAS):
        for x in range(CANVAS):
            if skin_m[y, x] and not vis[y, x]:
                q = deque([(y, x)])
                vis[y, x] = True
                pts = []
                while q:
                    cy, cx = q.popleft()
                    pts.append((cy, cx))
                    for dy in (-1, 0, 1):
                        for dx in (-1, 0, 1):
                            if dy == 0 and dx == 0:
                                continue
                            ny, nx = cy + dy, cx + dx
                            if 0 <= ny < CANVAS and 0 <= nx < CANVAS and skin_m[ny, nx] and not vis[ny, nx]:
                                vis[ny, nx] = True
                                q.append((ny, nx))
                if len(pts) >= 8:
                    ys_c = [p[0] for p in pts]
                    xs_c = [p[1] for p in pts]
                    clusters.append((len(pts), min(ys_c), max(ys_c), min(xs_c), max(xs_c), pts))

    if not clusters:
        return out

    # Pick the largest upper-body face skin cluster (never a lower hand/knee)
    clusters.sort(key=lambda c: (-c[0], c[1]))
    best = clusters[0]
    for c in clusters:
        if c[0] >= 10 and c[1] < best[1] - 3:
            best = c
    _, fy0, fy1, fx0, fx1, pts_best = best
    # Keep fy1 strictly anchored to true bright face skin (never neck/collar SKIN_SHADE!)
    light_ys = [p[0] for p in pts_best if is_skin_light[p[0], p[1]]]
    if light_ys:
        fy1 = max(light_ys)
    # True 37px chibi face skin is ALWAYS <= 6px tall (fy1 - fy0 <= 5).
    # Cap fy1 so horizontal outstretched arms crossing under the chin (e.g. Sword Wave F1, Light Spear F2)
    # NEVER pull the face chin downward and cause double eyes!
    if fy1 - fy0 > 5:
        fy1 = fy0 + 5

    # Search strictly inside the true face box [fy0..fy1, fx0..fx1] for ANY blue/navy/steel iris pixel
    is_eye_blue = a & (b >= 95) & ((b - r) >= 24)
    sub_b = np.zeros_like(is_eye_blue)
    sy_lo = max(0, fy0)
    sy_hi = min(CANVAS - 2, fy1)
    sx_lo = max(0, fx0)
    sx_hi = min(CANVAS - 1, fx1)
    sub_b[sy_lo:sy_hi + 1, sx_lo:sx_hi + 1] = is_eye_blue[sy_lo:sy_hi + 1, sx_lo:sx_hi + 1]
    bys, bxs = np.where(sub_b)

    if len(bxs) >= 2 and (int(bxs.max()) - int(bxs.min())) <= 6:
        cx = int(round(0.5 * (int(bxs.min()) + int(bxs.max())) - 0.5))
        if int(bys.max()) - int(bys.min()) >= 1:
            ey = int(bys.min())
        else:
            ey = int(bys.min()) - 1
    else:
        cx = int(round(0.5 * (fx0 + fx1)))
        ey = fy1 - 2

    # Anchor ey strictly to the face chin (fy1): blush row (ey+2) sits right above or on chin fy1!
    ey = max(fy1 - 3, min(fy1 - 2, ey))
    if ey < fy0:
        ey = fy1 - 2

    lx = cx - 2
    rx = cx + 2
    if rx + 1 > fx1 + 1:
        shift = (rx + 1) - (fx1 + 1)
        lx -= shift; rx -= shift
    if lx < fx0:
        shift = fx0 - lx
        lx += shift; rx += shift

    # Guard against 1px-too-low eye placement eating the chin row (e.g. 07_judgment_combo F1):
    # If ey == fy1 - 2 puts blush directly onto dark collar (row ey+3 has < 3 bright skin pixels)
    # AND head crown above eyes is taller than canonical Idle (head_h >= 11), raise ey by 1px to fy1 - 3!
    hy_crown = np.where(a[:ey, max(0, lx):min(CANVAS, rx + 2)])[0]
    head_h = (ey - int(hy_crown.min())) if len(hy_crown) else 10
    if ey == fy1 - 2 and ey - 1 >= fy0 and head_h >= 11:
        chin_row = ey + 3
        chin_light = int(is_skin_light[chin_row, max(0, lx):min(CANVAS, rx + 2)].sum()) if chin_row < CANVAS else 0
        if chin_light < 3:
            ey = fy1 - 3

    # Guard against 1px-too-left eye placement when right iris quantized to deep navy [28,42,78]
    # (e.g. 07_judgment_combo F4): if chin SKIN_LIGHT is centered >= 1px right of eyes AND a deep-navy
    # eye residual sits immediately right of rx+1 at (ey, rx+2), snap lx/rx +1px right onto true face center!
    chin_row_check = ey + 3
    if chin_row_check < CANVAS and rx + 2 < CANVAS:
        cxs_chk = [x for x in range(max(0, lx - 1), min(CANVAS, rx + 4)) if is_skin_light[chin_row_check, x]]
        if len(cxs_chk) >= 3:
            chin_cx = 0.5 * (min(cxs_chk) + max(cxs_chk))
            pr2, pg2, pb2 = int(out[ey, rx + 2, 0]), int(out[ey, rx + 2, 1]), int(out[ey, rx + 2, 2])
            if (chin_cx - (lx + 2.5)) >= 1.0 and out[ey, rx + 2, 3] >= 128 and pb2 >= 72 and (pb2 - pr2) >= 35:
                lx += 1
                rx += 1

    # Clean ANY old eye/lash/eyebrow/unibrow/steel/stray-blush residual inside the face band [ey-3 .. ey+2]
    for y in range(max(0, ey - 3), min(CANVAS, ey + 3)):
        for x in range(max(0, lx - 1), min(CANVAS, rx + 3)):
            if out[y, x, 3] < 128:
                continue
            pr, pg, pb = int(out[y, x, 0]), int(out[y, x, 1]), int(out[y, x, 2])
            is_dark_lash = (pr <= 65 and pg <= 55 and pb <= 80)
            is_blue_res = (pb >= 95 and (pb - pr) >= 20)
            is_navy_eye_res = (pb >= 72 and (pb - pr) >= 35)
            if y < ey - 1:
                if is_blue_res or (is_dark_lash and lx <= x <= rx + 1):
                    out[y, x] = HAIR_BANG
            elif y == ey - 1:
                if lx + 2 <= x <= rx - 1:
                    # Clean bright bangs strictly over nose bridge (never a dark unibrow!)
                    out[y, x] = HAIR_BANG
                elif x not in (lx, lx + 1, rx, rx + 1):
                    if is_blue_res or is_dark_lash:
                        out[y, x] = HAIR_BANG
            elif y in (ey, ey + 1):
                if lx <= x <= rx + 1:
                    out[y, x] = SKIN_LIGHT
                elif x == rx + 2 and is_navy_eye_res:
                    out[y, x] = HAIR_BANG
                elif is_blue_res or np.array_equal(out[y, x], BLUSH):
                    out[y, x] = SKIN_LIGHT
            elif y == ey + 2:
                if lx <= x <= rx + 1:
                    out[y, x] = SKIN_LIGHT
                elif is_blue_res or np.array_equal(out[y, x], BLUSH):
                    out[y, x] = SKIN_LIGHT

    # Stamp finalized 5번 symmetrical eyes (exact match to Idle 8F & Run 6F!)
    out[ey - 1, lx]     = LASH_DARK
    out[ey - 1, lx + 1] = LASH_SOFT
    out[ey - 1, rx]     = LASH_SOFT
    out[ey - 1, rx + 1] = LASH_DARK

    out[ey,     lx]     = SCLERA
    out[ey + 1, lx]     = SCLERA
    out[ey,     lx + 1] = EYE_TOP
    out[ey + 1, lx + 1] = EYE_BOT

    out[ey,     rx]     = EYE_TOP
    out[ey + 1, rx]     = EYE_BOT
    out[ey,     rx + 1] = SCLERA

    out[ey + 2, lx]     = BLUSH
    out[ey + 2, rx]     = BLUSH
    return out


# ---------------------------------------------------------------------------
# 2. Pure-Pixel 2단계 클린 스테인드글라스 (Stained Glass Tier-2) Slash & Bash Trails
# ---------------------------------------------------------------------------
def put_px(arr, x, y, col):
    if 0 <= x < CANVAS and 0 <= y < CANVAS:
        arr[y, x] = col


def draw_star_glint(arr, cx, cy, radius=2, col_core=SG_CORE, col_arm=SG_GOLD, col_tip=SG_CYAN):
    put_px(arr, cx, cy, col_core)
    for d in range(1, radius + 1):
        c = col_arm if d == 1 else col_tip
        put_px(arr, cx - d, cy, c)
        put_px(arr, cx + d, cy, c)
        put_px(arr, cx, cy - d, c)
        put_px(arr, cx, cy + d, c)


def draw_sg_arc(arr, cx, cy, rx, ry, ang0_deg, ang1_deg, thick=3.5, primary="gold", add_rim=True, fade=False):
    """
    Draw a crisp, 0-blur Stained Glass Tier-2 crescent slash arc with 1px dark-indigo lead rim,
    vivid ivory core, dawn gold + cathedral cyan glass bands, and stained-glass segment lead lines!
    """
    layer = np.zeros((CANVAS, CANVAS, 4), dtype=np.uint8)
    a0 = math.radians(ang0_deg)
    a1 = math.radians(ang1_deg)
    # Sweep densely along angle so arc is 100% smooth and solid (zero interior holes or dark notches!)
    steps = 240
    for i in range(steps + 1):
        t = i / float(steps)  # 0 = tail, 1 = leading blade edge
        ang = a0 + (a1 - a0) * t
        # Taper thickness cleanly: sharp tail -> thick leading crescent -> sharp tip!
        tap = math.sin(math.pi * (t ** 0.72))
        if fade:
            tap *= 0.55
        half_th = max(0.4, thick * tap)
        ca, sa = math.cos(ang), math.sin(ang)
        # Fill radial band across thickness
        r_steps = max(5, int(math.ceil(half_th * 4)))
        for j in range(-r_steps, r_steps + 1):
            u = j / float(r_steps)  # -1 = inner edge, +1 = outer leading edge
            rr = u * half_th
            px = int(round(cx + (rx + rr) * ca))
            py = int(round(cy + (ry + rr) * sa))
            if not (0 <= px < CANVAS and 0 <= py < CANVAS):
                continue
            # Continuous luminous stained-glass color bands (no dark internal notches!)
            if fade:
                col = SG_GOLD if primary == "gold" else SG_CYAN
                if u > 0.35:
                    col = SG_WARM if primary == "gold" else SG_CORE
            else:
                if u > 0.38:
                    col = SG_CORE
                elif u > -0.15:
                    col = SG_GOLD if primary == "gold" else SG_CYAN
                elif u > -0.60:
                    col = SG_CYAN if primary == "gold" else SG_BLUE
                else:
                    col = SG_BLUE if primary == "gold" else SG_ROSE
            layer[py, px] = col

    # Seal any isolated 1px interior pinhole inside the arc band
    m_in = layer[:, :, 3] >= 128
    for y in range(1, CANVAS - 1):
        for x in range(1, CANVAS - 1):
            if not m_in[y, x] and m_in[y - 1, x] and m_in[y + 1, x] and m_in[y, x - 1] and m_in[y, x + 1]:
                layer[y, x] = layer[y - 1, x]

    # Add crisp 1px dark-indigo stained-glass lead rim around arc exterior
    if add_rim:
        mask = layer[:, :, 3] >= 128
        rim = np.zeros_like(layer)
        for y in range(1, CANVAS - 1):
            for x in range(1, CANVAS - 1):
                if not mask[y, x]:
                    if mask[y - 1, x] or mask[y + 1, x] or mask[y, x - 1] or mask[y, x + 1]:
                        rim[y, x] = SG_RIM
        # Composite rim then arc onto arr
        m_rim = rim[:, :, 3] >= 128
        arr[m_rim] = rim[m_rim]

    m_arc = layer[:, :, 3] >= 128
    arr[m_arc] = layer[m_arc]


def draw_sg_line(arr, x0, y0, x1, y1, half_w=1.6, primary="gold", add_rim=True):
    """Crisp straight/tapered stained-glass energy beam for X-cross intersection highlights."""
    layer = np.zeros((CANVAS, CANVAS, 4), dtype=np.uint8)
    dx, dy = x1 - x0, y1 - y0
    L = max(1.0, math.hypot(dx, dy))
    nx, ny = -dy / L, dx / L
    steps = int(L * 3) + 1
    for i in range(steps + 1):
        t = i / float(steps)
        tap = math.sin(math.pi * t)
        hw = max(0.35, half_w * tap)
        cx = x0 + dx * t
        cy = y0 + dy * t
        ns = max(2, int(math.ceil(hw * 2.5)))
        for j in range(-ns, ns + 1):
            u = j / float(ns)
            px = int(round(cx + nx * u * hw))
            py = int(round(cy + ny * u * hw))
            if 0 <= px < CANVAS and 0 <= py < CANVAS:
                if abs(u) < 0.35:
                    col = SG_CORE
                elif abs(u) < 0.75:
                    col = SG_GOLD if primary == "gold" else SG_CYAN
                else:
                    col = SG_CYAN if primary == "gold" else SG_BLUE
                layer[py, px] = col
    if add_rim:
        mask = layer[:, :, 3] >= 128
        for y in range(1, CANVAS - 1):
            for x in range(1, CANVAS - 1):
                if not mask[y, x] and (mask[y - 1, x] or mask[y + 1, x] or mask[y, x - 1] or mask[y, x + 1]):
                    arr[y, x] = SG_RIM
    m = layer[:, :, 3] >= 128
    arr[m] = layer[m]


def apply_stained_glass_trail(arr, slug, fi, is_back=False):
    """Add crisp, hand-tuned Stained Glass Tier-2 combat motion trails onto hit/follow frames."""
    under = np.zeros_like(arr)
    over = np.zeros_like(arr)
    dy_b = -4 if is_back else 0

    if slug == "01_flash_slash":
        if not is_back:
            if fi == 2:
                # FR Strike! Sword extended forward-right (tip ~ (74, 68)): sweep from overhead F1 windup right to exact sword tip!
                draw_sg_arc(over, 50, 56, 26, 20, -125, 34, thick=4.2, primary="gold", add_rim=True)
                draw_star_glint(over, 74, 67, radius=2, col_core=SG_CORE, col_arm=SG_GOLD, col_tip=SG_CYAN)
                draw_star_glint(over, 58, 37, radius=1, col_core=SG_CORE, col_arm=SG_CYAN, col_tip=SG_ROSE)
            elif fi == 3:
                draw_sg_arc(over, 51, 57, 27, 20, -72, 36, thick=2.0, primary="cyan", add_rim=False, fade=True)
                for sx, sy, c in [(77, 56, SG_GOLD), (75, 69, SG_CORE), (65, 41, SG_ROSE), (79, 64, SG_CYAN)]:
                    put_px(over, sx, sy, c)
        else:
            # BR sword tip extends up-right to (81, 44) on F2 and (79, 44) on F3!
            # Align slash arc outer leading edge strictly to the sword tip (zero hilt/mid-blade overlap!).
            if fi == 2:
                draw_sg_arc(over, 53, 58, 31, 22, -142, -30, thick=4.0, primary="gold", add_rim=True)
                draw_star_glint(over, 81, 44, radius=2, col_core=SG_CORE, col_arm=SG_GOLD, col_tip=SG_CYAN)
                draw_star_glint(over, 58, 36, radius=1, col_core=SG_CORE, col_arm=SG_CYAN, col_tip=SG_ROSE)
            elif fi == 3:
                draw_sg_arc(over, 53, 58, 30, 22, -108, -28, thick=2.0, primary="cyan", add_rim=False, fade=True)
                for sx, sy, c in [(82, 43, SG_CORE), (78, 38, SG_GOLD), (70, 35, SG_CYAN), (84, 48, SG_ROSE)]:
                    put_px(over, sx, sy, c)

    elif slug == "02_holy_cross":
        # Clean sword-swing arcs strictly locked to exact measured sword tip coordinates on both FR & BR!
        if not is_back:
            if fi == 1:
                # FR F1 sword tip = (73, 41)
                draw_sg_arc(over, 53, 58, 28, 24, 112, -44, thick=3.8, primary="cyan", add_rim=True)
                draw_star_glint(over, 73, 41, radius=2, col_core=SG_CORE, col_arm=SG_CYAN, col_tip=SG_GOLD)
            elif fi == 2:
                # FR F2 raised sword tip = (51, 34)
                draw_star_glint(over, 51, 34, radius=2, col_core=SG_CORE, col_arm=SG_GOLD, col_tip=SG_CYAN)
            elif fi == 3:
                # FR F3 sword tip = (66, 71)
                draw_sg_arc(over, 49, 54, 24, 22, -115, 48, thick=4.0, primary="gold", add_rim=True)
                draw_star_glint(over, 66, 71, radius=2, col_core=SG_CORE, col_arm=SG_GOLD, col_tip=SG_CYAN)
            elif fi == 4:
                # FR F4 sword tip = (71, 73)
                draw_sg_arc(over, 50, 55, 28, 24, -52, 44, thick=1.8, primary="gold", add_rim=False, fade=True)
                for sx, sy, c in [(72, 72, SG_CORE), (75, 65, SG_GOLD), (69, 77, SG_CYAN), (76, 56, SG_ROSE)]:
                    put_px(over, sx, sy, c)
        else:
            if fi == 1:
                # BR F1 sword tip = (74, 36)
                draw_sg_arc(over, 53, 53, 28, 24, 105, -43, thick=3.8, primary="cyan", add_rim=True)
                draw_star_glint(over, 74, 36, radius=2, col_core=SG_CORE, col_arm=SG_CYAN, col_tip=SG_GOLD)
            elif fi == 2:
                # BR F2 raised sword tip = (51, 32)
                draw_star_glint(over, 51, 32, radius=2, col_core=SG_CORE, col_arm=SG_GOLD, col_tip=SG_CYAN)
            elif fi == 3:
                # BR F3 sword tip = (72, 73)
                draw_sg_arc(over, 52, 54, 28, 25, -115, 46, thick=4.0, primary="gold", add_rim=True)
                draw_star_glint(over, 72, 73, radius=2, col_core=SG_CORE, col_arm=SG_GOLD, col_tip=SG_CYAN)
            elif fi == 4:
                # BR F4 sword tip = (73, 72)
                draw_sg_arc(over, 52, 54, 29, 25, -48, 44, thick=1.8, primary="gold", add_rim=False, fade=True)
                for sx, sy, c in [(74, 71, SG_CORE), (78, 63, SG_GOLD), (71, 76, SG_CYAN), (79, 54, SG_ROSE)]:
                    put_px(over, sx, sy, c)

    elif slug == "03_dawn_blade":
        if not is_back:
            if fi == 2:
                # FR F2 exact raised sword tip = (36, 32)
                draw_star_glint(over, 36, 32, radius=3, col_core=SG_CORE, col_arm=SG_GOLD, col_tip=SG_CYAN)
                for sx, sy, c in [(31, 30, SG_CYAN), (41, 30, SG_ROSE), (36, 26, SG_GOLD)]:
                    put_px(over, sx, sy, c)
            elif fi == 3:
                # FR F3 exact sword tip = (65, 67)
                draw_sg_arc(over, 47, 49, 25, 25, -122, 45, thick=4.4, primary="gold", add_rim=True)
                draw_star_glint(over, 65, 67, radius=2, col_core=SG_CORE, col_arm=SG_CYAN, col_tip=SG_GOLD)
            elif fi == 4:
                # FR F4 exact sword tip = (69, 75)
                draw_sg_arc(under, 68, 75, 16, 5, -180, 180, thick=2.2, primary="cyan", add_rim=True)
                draw_sg_arc(over, 48, 54, 29, 29, -96, 46, thick=4.2, primary="gold", add_rim=True)
                draw_star_glint(over, 69, 75, radius=3, col_core=SG_CORE, col_arm=SG_GOLD, col_tip=SG_CYAN)
                for sx, sy, c in [(58, 66, SG_ROSE), (77, 65, SG_CYAN), (80, 73, SG_GOLD), (62, 60, SG_CORE)]:
                    put_px(over, sx, sy, c)
            elif fi == 5:
                draw_sg_arc(under, 68, 75, 19, 6, -180, 180, thick=1.6, primary="gold", add_rim=False, fade=True)
                for sx, sy, c in [(59, 64, SG_GOLD), (73, 59, SG_CYAN), (78, 67, SG_ROSE), (65, 56, SG_CORE), (71, 70, SG_GOLD)]:
                    put_px(over, sx, sy, c)
        else:
            if fi == 2:
                # BR F2 exact raised sword tip = (51, 28)
                draw_star_glint(over, 51, 28, radius=3, col_core=SG_CORE, col_arm=SG_GOLD, col_tip=SG_CYAN)
                for sx, sy, c in [(46, 26, SG_CYAN), (56, 26, SG_ROSE), (51, 22, SG_GOLD)]:
                    put_px(over, sx, sy, c)
            elif fi == 3:
                # BR F3 fixed forward-cleave sword tip = (76, 59)
                draw_sg_arc(over, 50, 48, 28, 24, -125, 26, thick=4.4, primary="gold", add_rim=True)
                draw_star_glint(over, 76, 59, radius=2, col_core=SG_CORE, col_arm=SG_CYAN, col_tip=SG_GOLD)
            elif fi == 4:
                # BR F4 exact sword tip = (72, 75)
                draw_sg_arc(under, 71, 75, 16, 5, -180, 180, thick=2.2, primary="cyan", add_rim=True)
                draw_sg_arc(over, 50, 53, 31, 30, -96, 46, thick=4.2, primary="gold", add_rim=True)
                draw_star_glint(over, 72, 75, radius=3, col_core=SG_CORE, col_arm=SG_GOLD, col_tip=SG_CYAN)
                for sx, sy, c in [(60, 66, SG_ROSE), (79, 65, SG_CYAN), (82, 73, SG_GOLD), (64, 60, SG_CORE)]:
                    put_px(over, sx, sy, c)
            elif fi == 5:
                draw_sg_arc(under, 71, 75, 19, 6, -180, 180, thick=1.6, primary="gold", add_rim=False, fade=True)
                for sx, sy, c in [(61, 64, SG_GOLD), (75, 59, SG_CYAN), (80, 67, SG_ROSE), (67, 56, SG_CORE), (73, 70, SG_GOLD)]:
                    put_px(over, sx, sy, c)

    elif slug == "04_shield_bash":
        # Grounded tank-counter bash: shock-arc sits crisply right ahead of the kite shield!
        if fi == 1:
            by = 56 if not is_back else 54
            bx = 56 if not is_back else 58
            draw_sg_arc(over, bx, by, 15, 16, -68, 68, thick=4.2, primary="cyan", add_rim=True)
            draw_sg_arc(over, bx + 4, by, 17, 13, -45, 45, thick=2.2, primary="gold", add_rim=False)
            for sy, x0, x1 in [(by - 9, bx + 9, bx + 19), (by, bx + 12, bx + 23), (by + 8, bx + 9, bx + 18)]:
                for xx in range(x0, x1):
                    put_px(over, xx, sy, SG_CORE if xx > x0 + 3 else SG_CYAN)
            draw_star_glint(over, bx + 16, by, radius=3, col_core=SG_CORE, col_arm=SG_GOLD, col_tip=SG_CYAN)
        elif fi == 2:
            by = 56 if not is_back else 54
            bx = 58 if not is_back else 60
            draw_sg_arc(over, bx, by, 19, 18, -58, 58, thick=1.8, primary="gold", add_rim=False, fade=True)
            for sx, sy, c in [(bx + 16, by - 12, SG_CYAN), (bx + 21, by, SG_GOLD), (bx + 16, by + 12, SG_ROSE), (bx + 11, by - 6, SG_CORE)]:
                put_px(over, sx, sy, c)

    elif slug == "05_shield_combo":
        if fi == 1:
            # Hit 1: Forward shield bash shock-arc ahead of kite shield
            bx, by = (55, 59) if not is_back else (57, 61)
            draw_sg_arc(over, bx, by, 14, 14, -62, 62, thick=3.6, primary="cyan", add_rim=True)
            draw_star_glint(over, bx + 14, by, radius=2, col_core=SG_CORE, col_arm=SG_GOLD, col_tip=SG_CYAN)
        elif fi == 2:
            # Raised shield holy glint
            gx, gy = (61, 47) if not is_back else (61, 49)
            draw_star_glint(over, gx, gy, radius=3, col_core=SG_CORE, col_arm=SG_GOLD, col_tip=SG_CYAN)
            put_px(over, gx - 4, gy - 3, SG_CYAN); put_px(over, gx + 4, gy - 2, SG_ROSE)
        elif fi == 3:
            # Downward shield plunge arc tightly anchored onto exact kite-shield bottom tip!
            if not is_back:
                # FR F3 shield edge x=62..64, bottom tip (58, 71)
                draw_sg_arc(over, 45, 56, 20, 19, -82, 52, thick=3.6, primary="gold", add_rim=True)
                draw_star_glint(over, 59, 71, radius=2, col_core=SG_CORE, col_arm=SG_CYAN, col_tip=SG_GOLD)
            else:
                # BR F3 shield edge x=64..66, bottom tip (65, 69)
                draw_sg_arc(over, 48, 55, 21, 18, -82, 46, thick=3.6, primary="gold", add_rim=True)
                draw_star_glint(over, 65, 69, radius=2, col_core=SG_CORE, col_arm=SG_CYAN, col_tip=SG_GOLD)
        elif fi == 4:
            # Hit 2: Heavy Shield Ground Slam! Clean ground shockwave ring UNDER hero + ground impact glint (no face-covering dome arc).
            gx = 62 if not is_back else 64
            draw_sg_arc(under, gx, 75, 17, 5, -180, 180, thick=2.4, primary="cyan", add_rim=True)
            draw_star_glint(over, gx, 74, radius=2, col_core=SG_CORE, col_arm=SG_GOLD, col_tip=SG_CYAN)
            for sx, sy, c in [(gx - 11, 70, SG_CYAN), (gx + 11, 69, SG_GOLD), (gx + 5, 66, SG_ROSE), (gx - 6, 68, SG_CORE)]:
                put_px(over, sx, sy, c)
        elif fi == 5:
            gx = 62 if not is_back else 64
            draw_sg_arc(under, gx, 75, 20, 6, -180, 180, thick=1.6, primary="gold", add_rim=False, fade=True)
            for sx, sy, c in [(gx - 10, 60, SG_GOLD), (gx + 10, 58, SG_CYAN), (gx + 2, 53, SG_ROSE), (gx + 14, 67, SG_CORE)]:
                put_px(over, sx, sy, c)

    elif slug == "06_sword_wave":
        if fi == 1:
            # Surge Step: dash-wind streaks behind pushing boot + gleam on trailing sword tip
            tx, ty = (28, 49) if not is_back else (27, 67)
            draw_star_glint(over, tx, ty, radius=2, col_core=SG_CORE, col_arm=SG_GOLD, col_tip=SG_CYAN)
            for sy, x0, x1 in [(69, 22, 33), (72, 19, 31), (75, 24, 35)]:
                for xx in range(x0, x1):
                    put_px(under, xx, sy, SG_CORE if xx > x1 - 4 else SG_CYAN)
        elif fi == 2:
            # High Windup: charging holy star right on raised windup sword tip (FR=(34,43), BR=(50,41))
            tx, ty = (34, 43) if not is_back else (50, 41)
            draw_star_glint(over, tx, ty, radius=3, col_core=SG_CORE, col_arm=SG_GOLD, col_tip=SG_CYAN)
            for sx, sy, c in [(tx - 5, ty - 3, SG_CYAN), (tx + 5, ty - 3, SG_ROSE), (tx, ty - 6, SG_GOLD)]:
                put_px(over, sx, sy, c)
        elif fi == 3:
            # Hit Frame (MELEE HOLY WAVE CLEAVE!): Colossal sweeping arc dead-on sword tip + ground wave crest!
            if not is_back:
                draw_sg_arc(under, 68, 75, 19, 5, -180, 180, thick=2.4, primary="cyan", add_rim=True)
                draw_sg_arc(over, 48, 52, 29, 25, -108, 42, thick=4.4, primary="cyan", add_rim=True)
                draw_sg_arc(over, 52, 53, 29, 22, -62, 40, thick=2.2, primary="gold", add_rim=False)
                draw_star_glint(over, 70, 69, radius=3, col_core=SG_CORE, col_arm=SG_GOLD, col_tip=SG_CYAN)
                for sx, sy, c in [(79, 62, SG_CORE), (83, 69, SG_GOLD), (76, 74, SG_ROSE), (74, 54, SG_CYAN)]:
                    put_px(over, sx, sy, c)
            else:
                draw_sg_arc(under, 71, 75, 19, 5, -180, 180, thick=2.4, primary="cyan", add_rim=True)
                draw_sg_arc(over, 51, 51, 28, 24, -110, 28, thick=4.4, primary="cyan", add_rim=True)
                draw_sg_arc(over, 55, 52, 28, 21, -64, 26, thick=2.2, primary="gold", add_rim=False)
                draw_star_glint(over, 76, 62, radius=3, col_core=SG_CORE, col_arm=SG_GOLD, col_tip=SG_CYAN)
                for sx, sy, c in [(83, 56, SG_CORE), (86, 63, SG_GOLD), (80, 71, SG_ROSE), (77, 48, SG_CYAN)]:
                    put_px(over, sx, sy, c)
        elif fi == 4:
            # Shockwave Follow-Through: surging forward ground-wave ripple + outer cleave wake!
            gx = 70 if not is_back else 73
            draw_sg_arc(under, gx, 75, 22, 6, -180, 180, thick=2.0, primary="gold", add_rim=True)
            draw_sg_arc(over, gx - 18, 55, 31, 23, -44, 44, thick=1.8, primary="cyan", add_rim=False, fade=True)
            for sx, sy, c in [(gx + 11, 66, SG_GOLD), (gx + 14, 72, SG_CORE), (gx + 6, 59, SG_ROSE), (gx - 5, 65, SG_CYAN)]:
                put_px(over, sx, sy, c)
        elif fi == 5:
            gx = 70 if not is_back else 73
            draw_sg_arc(under, gx, 75, 23, 6, -180, 180, thick=1.4, primary="gold", add_rim=False, fade=True)
            for sx, sy, c in [(gx + 8, 63, SG_CYAN), (gx + 13, 70, SG_GOLD), (gx - 2, 68, SG_ROSE)]:
                put_px(over, sx, sy, c)

    elif slug == "07_judgment_combo":
        if fi == 1:
            # Hit 1: Explosive Shield Uppercut shock-arc tightly hugging lifted kite shield edge!
            if not is_back:
                draw_sg_arc(over, 50, 58, 16, 15, -72, 46, thick=3.6, primary="cyan", add_rim=True)
                draw_star_glint(over, 63, 47, radius=2, col_core=SG_CORE, col_arm=SG_GOLD, col_tip=SG_CYAN)
            else:
                draw_sg_arc(over, 52, 56, 16, 15, -72, 46, thick=3.6, primary="cyan", add_rim=True)
                draw_star_glint(over, 65, 45, radius=2, col_core=SG_CORE, col_arm=SG_GOLD, col_tip=SG_CYAN)
        elif fi == 2:
            # Airborne Vault Rise: gleaming windup sword tip + upward leap-wind ring below scissored boots!
            tx, ty = (33, 54) if not is_back else (34, 37)
            draw_star_glint(over, tx, ty, radius=3, col_core=SG_CORE, col_arm=SG_GOLD, col_tip=SG_CYAN)
            draw_sg_arc(under, 50, 74, 13, 4, -180, 180, thick=1.6, primary="cyan", add_rim=False, fade=True)
            for sx, sy, c in [(tx - 3, ty - 3, SG_CYAN), (tx + 3, ty - 4, SG_ROSE), (44, 71, SG_GOLD), (56, 70, SG_CYAN)]:
                put_px(over, sx, sy, c)
        elif fi == 3:
            # Apex Airborne Skyward Charge: diagonal golden summoning beacon off exact airborne sword tip!
            tx, ty = (54, 29) if not is_back else (71, 27)
            bx2, by2 = (min(91, tx + 9), max(4, ty - 18))
            draw_sg_line(over, tx, ty, bx2, by2, half_w=1.8, primary="gold", add_rim=True)
            draw_star_glint(over, tx, ty, radius=4, col_core=SG_CORE, col_arm=SG_GOLD, col_tip=SG_CYAN)
            for sx, sy, c in [(tx - 6, ty - 5, SG_CYAN), (tx + 6, ty - 5, SG_CYAN), (tx + 2, ty - 13, SG_ROSE), (tx + 8, ty - 11, SG_GOLD)]:
                put_px(over, sx, sy, c)
        elif fi == 4:
            # Hit 2: Explosive Meteor Judgment Cleave! Wraps cleanly overhead -> dead-on slammed sword tip (70,75)/(71,75)!
            tx, ty = (70, 75) if not is_back else (71, 75)
            cx = 48 if not is_back else 49
            draw_sg_arc(under, tx - 2, 75, 17, 5, -180, 180, thick=2.4, primary="cyan", add_rim=True)
            draw_sg_arc(over, cx, 52, 31, 31, -104, 48, thick=4.4, primary="gold", add_rim=True)
            draw_star_glint(over, tx, ty, radius=3, col_core=SG_CORE, col_arm=SG_GOLD, col_tip=SG_CYAN)
            for sx, sy, c in [(tx - 12, 66, SG_ROSE), (tx + 7, 65, SG_CYAN), (tx + 9, 72, SG_GOLD), (tx - 6, 58, SG_CORE)]:
                put_px(over, sx, sy, c)
        elif fi == 5:
            tx = 70 if not is_back else 71
            cx = 48 if not is_back else 49
            draw_sg_arc(under, tx - 2, 75, 20, 6, -180, 180, thick=1.6, primary="gold", add_rim=False, fade=True)
            draw_sg_arc(over, cx, 52, 32, 31, -46, 48, thick=1.8, primary="cyan", add_rim=False, fade=True)
            for sx, sy, c in [(tx + 2, 71, SG_CORE), (tx + 6, 61, SG_GOLD), (tx - 3, 75, SG_ROSE), (tx - 9, 64, SG_CYAN)]:
                put_px(over, sx, sy, c)

    elif slug == "08_light_sword":
        if fi == 1:
            # Lift Sword: holy star igniting DEAD-ON rising sword tip (FR=(32,35), BR=(55,33))
            tx, ty = (32, 35) if not is_back else (55, 33)
            draw_star_glint(over, tx, ty, radius=3, col_core=SG_CORE, col_arm=SG_GOLD, col_tip=SG_CYAN)
            for sx, sy, c in [(tx - 4, ty - 3, SG_CYAN), (tx + 4, ty - 3, SG_ROSE), (tx, ty - 6, SG_GOLD)]:
                put_px(over, sx, sy, c)
        elif fi == 2:
            # Skyward Call! Vertical stained-glass summoning beacon rising straight off raised sword tip + ground oath ring!
            tx, ty = (41, 25) if not is_back else (56, 24)
            draw_sg_arc(under, 48, 76, 16, 4, -180, 180, thick=2.0, primary="gold", add_rim=True)
            draw_sg_line(over, tx, ty, tx, 4, half_w=1.8, primary="gold", add_rim=True)
            draw_sg_arc(over, tx, ty - 2, 9, 3, -180, 180, thick=1.6, primary="cyan", add_rim=True)
            draw_star_glint(over, tx, ty, radius=4, col_core=SG_CORE, col_arm=SG_GOLD, col_tip=SG_CYAN)
            for sx, sy, c in [(tx - 7, ty - 7, SG_CYAN), (tx + 7, ty - 7, SG_ROSE), (tx - 5, ty - 14, SG_GOLD), (tx + 5, ty - 14, SG_CORE)]:
                put_px(over, sx, sy, c)
        elif fi == 3:
            # Radiant Hold: pulsing vertical oath aura & delicate expanding ground ring!
            tx, ty = (41, 25) if not is_back else (57, 24)
            draw_sg_arc(under, 48, 76, 19, 5, -180, 180, thick=1.4, primary="cyan", add_rim=False, fade=True)
            draw_sg_line(over, tx, ty, tx, 8, half_w=1.1, primary="cyan", add_rim=False)
            draw_star_glint(over, tx, ty, radius=3, col_core=SG_CORE, col_arm=SG_CYAN, col_tip=SG_GOLD)
            for sx, sy, c in [(tx - 6, ty - 5, SG_GOLD), (tx + 6, ty - 6, SG_ROSE), (tx - 4, ty - 12, SG_CYAN), (tx + 4, ty - 13, SG_CORE)]:
                put_px(over, sx, sy, c)

    # Composite: under -> hero(arr) -> over
    out = under.copy()
    m_hero = arr[:, :, 3] >= 128
    out[m_hero] = arr[m_hero]
    m_over = over[:, :, 3] >= 128
    out[m_over] = over[m_over]
    return out


# ---------------------------------------------------------------------------
# 3. Assemble 4-Direction Attack Sheets & 3x Inspection Preview Sheet
# ---------------------------------------------------------------------------
def fix_bash_f4_downward_sword(arr):
    """
    On 04_shield_bash FR F4 (Pull Back), dynamically locate the head X center so erasing the
    upward-left lifted sword and drawing the canonical downward-left holy sword stay 100% locked
    regardless of horizontal alignment offset!
    """
    out = arr.copy()
    ys_a, xs_a = np.where(out[:, :, 3] >= 128)
    head_cx = int(round(float(np.median(xs_a[ys_a <= ys_a.min() + 12])))) if len(xs_a) else 49
    # Relative shift from original F4 reference (head_cx=53 -> dx = head_cx - 53)
    dx = head_cx - 53

    # 1. Surgically erase upward-left diagonal blade & crossguard (preserving hair!)
    for y in range(52, 64):
        for x in range(32 + dx, 45 + dx):
            if not (0 <= x < CANVAS):
                continue
            d = (x - (36 + dx)) - (y - 52)
            if -4 <= d <= 2:
                out[y, x] = 0
            elif y >= 59 and x <= 44 + dx and d <= 3:
                out[y, x] = 0

    # 2. Draw crisp canonical downward-left holy sword anchored solidly at hand
    OUT  = np.array([33, 27, 43, 255], dtype=np.uint8)
    GOLD = np.array([216, 168, 66, 255], dtype=np.uint8)
    GLD2 = np.array([246, 214, 118, 255], dtype=np.uint8)
    BRZ  = np.array([168, 122, 48, 255], dtype=np.uint8)
    WHT  = np.array([248, 250, 255, 255], dtype=np.uint8)
    STL  = np.array([204, 212, 226, 255], dtype=np.uint8)
    SHD  = np.array([138, 148, 168, 255], dtype=np.uint8)

    hx, hy = 43 + dx, 64
    # Pommel + grip + golden crossguard (angled smoothly down-left matching F3 & F5)
    guard_px = [
        (hx + 2, hy - 2, OUT), (hx + 1, hy - 1, GOLD),
        (hx - 1, hy - 2, OUT), (hx, hy - 2, OUT), (hx + 1, hy - 2, OUT),
        (hx - 2, hy - 1, OUT), (hx - 1, hy - 1, GLD2), (hx, hy - 1, GOLD), (hx + 2, hy - 1, OUT),
        (hx - 2, hy,     OUT), (hx - 1, hy,     GOLD), (hx, hy,     BRZ),  (hx + 1, hy,     GOLD), (hx + 2, hy, OUT),
        (hx,     hy + 1, BRZ), (hx + 1, hy + 1, GOLD), (hx + 2, hy + 1, OUT),
        (hx + 1, hy + 2, OUT), (hx + 2, hy + 2, OUT),
    ]
    for px, py, c in guard_px:
        put_px(out, px, py, c)

    # Exact Run/Idle #WWs# blade extending down-left (7 steps -> tip at x=34, y=71)
    for i in range(1, 8):
        bx = hx - 1 - i
        by = hy + i
        if i <= 5:
            put_px(out, bx - 1, by, OUT)
            put_px(out, bx,     by, WHT)
            put_px(out, bx + 1, by, STL)
            put_px(out, bx + 2, by, SHD if i >= 3 else STL)
            put_px(out, bx + 3, by, OUT)
        elif i == 6:
            put_px(out, bx - 1, by, OUT)
            put_px(out, bx,     by, WHT)
            put_px(out, bx + 1, by, STL)
            put_px(out, bx + 2, by, OUT)
        else:
            put_px(out, bx,     by, OUT)
            put_px(out, bx + 1, by, OUT)

    return prune_small(out, min_px=12)


def fix_dawn_br_f3_sword(arr):
    """
    On 03_dawn_blade BR F3 (Plunge!), fix the awkward vertical reverse-grip blade drooping down
    from (67, 55)->(72, 65) and redraw a heroic forward-cleave holy sword extending smoothly along
    her outstretched right arm from hand (67, 53) out-right-down to tip (76, 59)!
    """
    out = arr.copy()
    # 1. Erase drooping downward sword blade & lower guard cleanly (y=55..66, x=64..76)
    for y in range(55, 67):
        for x in range(64, 77):
            out[y, x] = 0
    # Clean stray guard tip at y=54, x=68..72
    for x in range(68, 74):
        out[54, x] = 0

    OUT  = np.array([33, 27, 43, 255], dtype=np.uint8)
    GOLD = np.array([216, 168, 66, 255], dtype=np.uint8)
    GLD2 = np.array([246, 214, 118, 255], dtype=np.uint8)
    BRZ  = np.array([168, 122, 48, 255], dtype=np.uint8)
    WHT  = np.array([248, 250, 255, 255], dtype=np.uint8)
    STL  = np.array([204, 212, 226, 255], dtype=np.uint8)
    SHD  = np.array([138, 148, 168, 255], dtype=np.uint8)

    # 2. Angled golden crossguard perpendicular to the forward-downward (~30 deg) cleave line at hand (67, 53)
    guard = [
        (68, 50, OUT), (69, 50, OUT),
        (67, 51, OUT), (68, 51, GLD2), (69, 51, OUT),
        (66, 52, BRZ), (67, 52, GOLD), (68, 52, GOLD), (69, 52, OUT),
        (66, 53, GOLD),(67, 53, BRZ),  (68, 53, GLD2),
        (65, 54, OUT), (66, 54, GOLD), (67, 54, BRZ),  (68, 54, OUT),
        (65, 55, OUT), (66, 55, OUT),  (67, 55, OUT),
    ]
    for px, py, c in guard:
        put_px(out, px, py, c)

    # 3. Crisp forward-downward holy sword blade (#WWs# thickness) extending (69, 53) -> tip (76, 59)
    # 8 steps along dx=+1, dy=+0.65 (clean 16-bit diagonal!)
    pts = [(69, 53), (70, 54), (71, 54), (72, 55), (73, 56), (74, 57), (75, 58), (76, 59)]
    for i, (bx, by) in enumerate(pts):
        if i <= 5:
            put_px(out, bx, by - 2, OUT)
            put_px(out, bx, by - 1, WHT)
            put_px(out, bx, by,     STL)
            put_px(out, bx, by + 1, SHD if i >= 2 else STL)
            put_px(out, bx, by + 2, OUT)
        elif i == 6:
            put_px(out, bx, by - 1, OUT)
            put_px(out, bx, by,     WHT)
            put_px(out, bx, by + 1, STL)
            put_px(out, bx, by + 2, OUT)
        else:
            put_px(out, bx,     by - 1, OUT)
            put_px(out, bx,     by,     WHT)
            put_px(out, bx + 1, by,     OUT)
            put_px(out, bx,     by + 1, OUT)

    return prune_small(out, min_px=12)


def thicken_recover_left_leg(arr):
    """
    Thicken the viewer-left leg (y=73..76) on Recover frames (F5/F7) of all FR attack skills
    so they match the sturdy 2px greave + 3px gold-trimmed boot of finalized Idle FR 1:1!
    """
    out = arr.copy()
    # Locate the 1px left-boot sole anchor on y=76 (leftmost opaque pixel on y=76, around x=44..45)
    xs76 = np.where(out[76, :49, 3] >= 128)[0]
    if len(xs76) == 0:
        return out
    lx = int(xs76.min())

    OUT  = np.array([33, 27, 43, 255], dtype=np.uint8)
    GOLD = np.array([168, 122, 48, 255], dtype=np.uint8)
    BRZ  = np.array([118, 82, 40, 255], dtype=np.uint8)
    GRY  = np.array([152, 144, 152, 255], dtype=np.uint8)
    IVR  = np.array([198, 190, 180, 255], dtype=np.uint8)
    WHT  = np.array([250, 246, 236, 255], dtype=np.uint8)

    for y in range(73, 77):
        for x in range(lx - 2, lx + 3):
            if 0 <= x < CANVAS:
                out[y, x] = 0

    leg_px = [
        # y=73: 2px sturdy greave (lx, lx+1)
        (lx - 1, 73, OUT), (lx,     73, IVR),  (lx + 1, 73, BRZ),  (lx + 2, 73, OUT),
        # y=74: gold boot cuff (lx-1..lx+1)
        (lx - 2, 74, OUT), (lx - 1, 74, GOLD), (lx,     74, GOLD), (lx + 1, 74, BRZ), (lx + 2, 74, OUT),
        # y=75: 3px solid ivory boot (lx-1..lx+1)
        (lx - 2, 75, OUT), (lx - 1, 75, GRY),  (lx,     75, WHT),  (lx + 1, 75, IVR), (lx + 2, 75, OUT),
        # y=76: 3px flat grounded sole (lx-1..lx+1)
        (lx - 1, 76, OUT), (lx,     76, OUT),  (lx + 1, 76, OUT),
    ]
    for x, y, c in leg_px:
        put_px(out, x, y, c)
    return out


def process_raw_strip(raw_path, rows, cols, recover_idx, lunge_x, jump_y, is_back=False, slug=""):
    rgb = np.array(Image.open(raw_path).convert("RGB"))
    comps = extract_ordered_components(rgb, rows, cols)

    # On 01_flash_slash FR, raw comp[2] had the sword tucked back at her hip while comp[3] has the true
    # extended forward slash! Map F2 Strike -> comp[3] (1-frame snap matching BR F2!) and F3 Follow -> comp[3]
    # settled +1px forward so the sword cleanly reaches the exact slash-arc tip on F2 & F3!
    if slug == "01_flash_slash" and not is_back:
        comps = [comps[0], comps[1], comps[3], comps[3], comps[4], comps[5]]

    # Calibrate exact native pixel pitch `step` from the upright Recover frame (target height = 37px matching Idle FR/BR F0!)
    _, rec_mask, _ = comps[recover_idx]
    rec_h = rec_mask.shape[0]
    step = rec_h / 37.0

    # Also compute Recover frame's center-of-mass X in native grid units to lock horizontal pivot!
    rec_grid = resample_native_block_grid(comps[recover_idx][0], rec_mask, step)
    rec_ys, rec_xs = np.where(rec_grid[:, :, 3] >= 128)
    # Upper-body/head median X gives rock-solid character torso anchor (unaffected by sword reach!)
    head_zone = rec_ys <= (rec_ys.min() + 18)
    rec_head_cx = float(np.median(rec_xs[head_zone]))

    frames_body = []
    for fi, (sub_rgb, sub_mask, _) in enumerate(comps):
        g = resample_native_block_grid(sub_rgb, sub_mask, step)
        ys, xs = np.where(g[:, :, 3] >= 128)
        if len(ys) == 0:
            frames_body.append(np.zeros((CANVAS, CANVAS, 4), dtype=np.uint8))
            continue

        # Locate character head/body anchor (exclude sword pixels sticking far out by taking top 16px head median)
        head_y_lim = int(ys.min()) + 16
        # Wait: when sword is raised overhead (e.g., F1/F2 of Dawn Blade or Flash Slash), top pixels can be the sword!
        # Find the densest horizontal core in the middle band (skin/hair/torso) for stable anchor X!
        # Compute column pixel counts; head+torso is always the widest dense vertical mass!
        if slug in ("04_shield_bash", "05_shield_combo", "06_sword_wave"):
            best_cx = int(round(float(np.median(xs[ys <= int(ys.min()) + 12]))))
        elif slug == "08_light_sword":
            # Rock-solid head-crown hair anchor (relative to foot_local_y -> ignores BOTH raised F1 sword AND forward F2/F3 sword!)
            fl = int(ys.max())
            r_g = g[:, :, 0].astype(int); g_g = g[:, :, 1].astype(int); b_g = g[:, :, 2].astype(int)
            is_hair_head = (g[:, :, 3] >= 128) & (r_g >= 218) & (g_g >= 210) & (b_g >= 190)
            hy, hx = np.where(is_hair_head & (np.arange(g.shape[0])[:, None] >= fl - 35) & (np.arange(g.shape[0])[:, None] <= fl - 24))
            if len(hx) >= 12:
                best_cx = int(round(float(np.median(hx))))
            else:
                m_h = (ys >= fl - 35) & (ys <= fl - 22)
                best_cx = int(round(float(np.median(xs[m_h])))) if m_h.any() else int(np.median(xs))
        elif slug == "07_judgment_combo":
            # F2/F3 raise sword straight vertical -> anchor via middle torso band (y in 45%..72%)!
            y_lo = int(ys.max()) - 25
            y_hi = int(ys.max()) - 14
            m_mid = (ys >= y_lo) & (ys <= y_hi)
            best_cx = int(round(float(np.median(xs[m_mid])))) if m_mid.any() else int(np.median(xs))
        else:
            col_counts = (g[:, :, 3] >= 128).sum(axis=0)
            win = 9
            best_cx = int(np.median(xs))
            best_sum = -1
            for x0 in range(0, max(1, g.shape[1] - win + 1)):
                s = int(col_counts[x0:x0 + win].sum())
                if s > best_sum:
                    best_sum = s
                    best_cx = x0 + win // 2

        foot_local_y = int(ys.max())
        # Place onto 96x96 canvas with authentic lunge_x & jump_y
        canvas = np.zeros((CANVAS, CANVAS, 4), dtype=np.uint8)
        ox = int(round(CENTER_X + lunge_x[fi] - best_cx))
        oy = int(round(FOOT_Y + jump_y[fi] - foot_local_y))
        gh, gw = g.shape[:2]
        for y in range(gh):
            ny = oy + y
            if not (0 <= ny < CANVAS):
                continue
            for x in range(gw):
                nx = ox + x
                if 0 <= nx < CANVAS and g[y, x, 3] >= 128:
                    canvas[ny, nx] = g[y, x]

        canvas = seal_outline(canvas)
        canvas = prune_small(canvas, min_px=12)
        if not is_back:
            canvas = lock_5_eyes_on_fr(canvas)
            if slug == "04_shield_bash" and fi == 4:
                canvas = fix_bash_f4_downward_sword(canvas)
            if fi == recover_idx and slug in ("01_flash_slash", "02_holy_cross", "03_dawn_blade", "04_shield_bash"):
                canvas = thicken_recover_left_leg(canvas)
        else:
            if slug == "03_dawn_blade" and fi == 3:
                canvas = fix_dawn_br_f3_sword(canvas)
        frames_body.append(canvas)

    if slug == "08_light_sword":
        frames_body = fix_light_sword_single_side_arc(frames_body, is_back)

    return frames_body


def fix_light_sword_single_side_arc(frames_body, is_back):
    """
    Guarantee 08_light_sword follows ONE 100% continuous, front/back-matched single-side sword arc:
      - FR (sword on left):  F0 (↖ mid 45°) -> F1 (↑↖ high) -> F2 (↑) -> F3 (↑) -> F4 (↖ mid 45°) -> F5 (↙)
      - BR (sword on right): F0 (↗ mid 45°) -> F1 (↑↗ high) -> F2 (↑) -> F3 (↑) -> F4 (↗ mid 45°) -> F5 (↘)
    """
    out = [f.copy() for f in frames_body]
    if is_back:
        # BR F0 is already a crisp mid-right 45° ↗; mirror it cleanly on F4 so FR & BR F4 match 100%!
        out[4] = out[0].copy()
        return out

    # FR F0: start from F5's rock-solid grounded body, replace the down-left sword with a crisp
    # 45° up-left mid-diagonal (↖) sword matching BR F0's exact angle, height, and blade width!
    f0 = out[5].copy()
    f1_ref = out[1]
    # Restore clean left lower-skirt/cape background from F1 where F5's downward-left sword was (x=28..40, y=62..72)
    for y in range(62, 73):
        for x in range(28, 41):
            f0[y, x] = f1_ref[y, x]

    OUT  = np.array([33, 27, 43, 255], dtype=np.uint8)
    GOLD = np.array([216, 168, 66, 255], dtype=np.uint8)
    GLD2 = np.array([246, 214, 118, 255], dtype=np.uint8)
    BRZ  = np.array([168, 122, 48, 255], dtype=np.uint8)
    WHT  = np.array([248, 250, 255, 255], dtype=np.uint8)
    STL  = np.array([204, 212, 226, 255], dtype=np.uint8)
    SHD  = np.array([138, 148, 168, 255], dtype=np.uint8)
    IVR_LT = np.array([250, 246, 236, 255], dtype=np.uint8)
    IVR    = np.array([232, 224, 208, 255], dtype=np.uint8)
    ARM_MD = np.array([198, 190, 180, 255], dtype=np.uint8)
    ARM_SH = np.array([152, 144, 152, 255], dtype=np.uint8)
    NVY_D  = np.array([28, 42, 78, 255], dtype=np.uint8)
    NVY_M  = np.array([44, 64, 110, 255], dtype=np.uint8)
    NVY_H  = np.array([72, 96, 148, 255], dtype=np.uint8)

    # Crisp 45° up-left blade (exact mirror of BR F0's 45° up-right blade: [#][s][S][W][#] per row!)
    for i in range(0, 7):
        bx = 36 - i
        by = 60 - i
        put_px(f0, bx - 2, by, OUT)
        put_px(f0, bx - 1, by, SHD if i < 5 else STL)
        put_px(f0, bx,     by, STL if i < 5 else WHT)
        put_px(f0, bx + 1, by, WHT)
        put_px(f0, bx + 2, by, OUT)
    # Sharp 45° sword tip at (29, 53)
    put_px(f0, 28, 52, OUT); put_px(f0, 29, 52, OUT)
    put_px(f0, 28, 53, OUT); put_px(f0, 29, 53, WHT); put_px(f0, 30, 53, OUT)

    # Angled golden crossguard perpendicular to the 45° blade + armored hand gripping hilt at (38..39, 62..63)
    guard_px = [
        (39, 59, OUT), (40, 59, OUT),
        (38, 60, OUT), (39, 60, GLD2), (40, 60, OUT),
        (37, 61, GOLD), (38, 61, GLD2), (39, 61, GOLD), (40, 61, OUT),
        (35, 62, OUT), (36, 62, GOLD), (37, 62, GLD2), (38, 62, BRZ), (39, 62, IVR_LT), (40, 62, OUT),
        (35, 63, OUT), (36, 63, BRZ),  (37, 63, OUT),  (38, 63, IVR), (39, 63, ARM_MD), (40, 63, OUT),
        (36, 64, OUT), (37, 64, OUT),  (38, 64, GOLD), (39, 64, BRZ), (40, 64, OUT),
        (38, 65, OUT), (39, 65, OUT),
    ]
    for px, py, c in guard_px:
        put_px(f0, px, py, c)

    out[0] = f0
    # FR F4 lowers cleanly to the exact same 45° mid-diagonal pose as F0 (100% matching BR F4 = BR F0!)
    out[4] = f0.copy()

    # FR F3: copy F2's exact 100% solid 2px-wide vertical sword blade (fixes missing left blade edge pixels on F3!)
    out[3][25:42, 38:45] = out[2][25:42, 38:45]

    # FR F2 & F3: connect the raised vertical sword hand solidly down through a crisp armored
    # gauntlet + royal-navy sleeve + ivory/gold shoulder pauldron + solid armpit-to-torso junction
    # (matching BR F2/F3 with ZERO broken black voids or ponytail bleed-through!)
    raised_arm_px = [
        # Sword grip & white gauntlet hand right below golden crossguard (y=42)
        (40, 43, OUT), (41, 43, BRZ),    (42, 43, GOLD),   (43, 43, OUT),
        (40, 44, OUT), (41, 44, IVR_LT), (42, 44, IVR),    (43, 44, OUT),
        (40, 45, OUT), (41, 45, IVR),    (42, 45, ARM_MD), (43, 45, OUT),
        (40, 46, OUT), (41, 46, GLD2),   (42, 46, GOLD),   (43, 46, OUT),
        # Armored vambrace cuff + royal-navy raised forearm sleeve
        (40, 47, OUT), (41, 47, IVR),    (42, 47, ARM_MD), (43, 47, OUT),
        (40, 48, OUT), (41, 48, GOLD),   (42, 48, BRZ),    (43, 48, OUT),
        (40, 49, OUT), (41, 49, NVY_H),  (42, 49, NVY_M),  (43, 49, OUT),
        (40, 50, OUT), (41, 50, NVY_M),  (42, 50, NVY_D),  (43, 50, OUT),
        (40, 51, OUT), (41, 51, NVY_M),  (42, 51, NVY_D),  (43, 51, OUT),
        # Raised ivory-and-gold shoulder pauldron joining solidly into torso shoulder & chestplate
        (39, 52, OUT), (40, 52, GOLD),   (41, 52, GLD2),   (42, 52, GOLD),   (43, 52, OUT),
        (39, 53, OUT), (40, 53, IVR_LT), (41, 53, IVR),    (42, 53, ARM_MD), (43, 53, OUT),
        (39, 54, OUT), (40, 54, IVR),    (41, 54, ARM_MD), (42, 54, ARM_SH), (43, 54, OUT),
        (39, 55, OUT), (40, 55, GOLD),   (41, 55, GLD2),   (42, 55, GOLD),   (43, 55, BRZ),    (44, 55, IVR),
        (40, 56, OUT), (41, 56, NVY_M),  (42, 56, IVR),    (43, 56, ARM_MD), (44, 56, IVR),    (45, 56, ARM_MD),
        (40, 57, OUT), (41, 57, ARM_MD), (42, 57, IVR),    (43, 57, ARM_MD), (44, 57, ARM_SH), (45, 57, IVR),
        (40, 58, OUT), (41, 58, ARM_SH), (42, 58, ARM_MD), (43, 58, ARM_SH), (44, 58, OUT),    (45, 58, ARM_MD),
        (41, 59, OUT), (42, 59, IVR),    (43, 59, ARM_MD), (44, 59, ARM_SH), (45, 59, ARM_MD),
        # Clean stray skin-colored dots inside the ponytail behind the raised arm
        (38, 52, IVR), (39, 51, OUT),
    ]
    for fi in (2, 3):
        f = out[fi]
        for px, py, c in raised_arm_px:
            put_px(f, px, py, c)
        if tuple(f[52, 38, :3].tolist()) in ((248, 222, 198), (224, 184, 158)):
            f[52, 38] = IVR
        if tuple(f[52, 39, :3].tolist()) in ((248, 222, 198), (224, 184, 158)):
            f[52, 39] = OUT
        out[fi] = f

    return out


def make_strip(imgs):
    out = Image.new("RGBA", (CANVAS * len(imgs), CANVAS), (0, 0, 0, 0))
    for i, im in enumerate(imgs):
        out.paste(im, (i * CANVAS, 0))
    return out


def build_preview_sheet(all_results, filename="Preview-GuardianC-Attacks-4Skills.png", title_suffix="핵심 공격 스킬 1차 4종"):
    """Build a crisp 2x inspection preview sheet covering a batch of 4 skills (FR & BR rows)."""
    scale = 2
    cell_w, cell_h = 160, 160
    max_cols = max(len(r["fr_vfx"]) for r in all_results)
    lbl_w = 220
    pad = 12
    header_h = 68
    n_rows = len(all_results) * 2
    W = lbl_w + max_cols * (cell_w + 8) + pad * 2
    H = header_h + n_rows * (cell_h + 10) + pad * 2

    im = Image.new("RGBA", (W, H), (22, 20, 30, 255))
    dr = ImageDraw.Draw(im)
    f_title = get_font(20, True)
    f_sub = get_font(12, False)
    f_lbl = get_font(14, True)
    f_sm = get_font(11, False)

    names = " · ".join(f"{r['skill']['key']} {r['skill']['ko']}({len(r['fr_vfx'])}F)" for r in all_results)
    dr.text((pad + 6, 12), f"ASTELLA — 3번 수호기사 (37px) {title_suffix} (96×96 · 2단계 클린 스테인드글라스)", fill=(246, 238, 217, 255), font=f_title)
    dr.text((pad + 6, 40), f"{names} | 제로-블러 4-C 팔레트 + 5번 눈 고정 (2× NEAREST)", fill=(172, 166, 198, 255), font=f_sub)

    row_i = 0
    accents = [(230, 190, 88, 255), (122, 212, 248, 255), (242, 162, 218, 255), (132, 224, 168, 255)]
    for si, res in enumerate(all_results):
        sk = res["skill"]
        acc = accents[si % len(accents)]
        for dir_tag, frames in [("FR 정면-우 →", res["fr_vfx"]), ("BR 후면-우 ↗", res["br_vfx"])]:
            ry = header_h + row_i * (cell_h + 10)
            dr.rounded_rectangle([pad, ry, pad + lbl_w - 10, ry + cell_h], radius=8, fill=(32, 29, 44, 255), outline=(64, 58, 86, 255))
            dr.rectangle([pad + 8, ry + 14, pad + 14, ry + 48], fill=acc)
            dr.text((pad + 22, ry + 14), f"[{sk['key']}] {sk['ko']}", fill=acc, font=f_lbl)
            dr.text((pad + 22, ry + 36), dir_tag, fill=(235, 230, 245, 255), font=f_sm)
            dr.text((pad + 22, ry + 58), f"96×96 · {len(frames)}F · {int(sk['fps'])} FPS", fill=(160, 154, 184, 255), font=f_sm)
            dr.text((pad + 22, ry + 78), f"Hit: F{sk['hit_frame']}", fill=(140, 224, 200, 255), font=f_sm)
            if sk["vfx_id"]:
                dr.text((pad + 22, ry + 98), f"+ {sk['vfx_id']}", fill=(230, 190, 88, 255), font=f_sm)

            for fi, fimg in enumerate(frames):
                cx = pad + lbl_w + fi * (cell_w + 8)
                is_hit = (fi == sk["hit_frame"])
                bg = (40, 34, 56, 255) if is_hit else (30, 28, 42, 255)
                bd = acc if is_hit else (58, 54, 78, 255)
                dr.rounded_rectangle([cx, ry, cx + cell_w, ry + cell_h], radius=6, fill=bg, outline=bd, width=2 if is_hit else 1)
                # Crop centered 80x80 around hero/slash (x=8..88, y=10..90) and upscale 2x -> 160x160!
                crop = fimg.crop((8, 10, 88, 90)).resize((cell_w, cell_h), Image.Resampling.NEAREST)
                im.alpha_composite(crop, (cx, ry))
                dr.text((cx + 6, ry + 5), sk["phases"][fi], fill=acc if is_hit else (190, 184, 212, 255), font=f_sm)
            row_i += 1

    out_path = os.path.join(ANIM_DIR, filename)
    im.save(out_path, "PNG")
    return out_path


def build_vfx_holy_cross_x():
    """
    Build dedicated target-hitbox-closest 2단계 클린 스테인드글라스 X-Cross Hit VFX
    (`vfx_holy_cross_x`, 18F x 96x96, 24 FPS, pivot [48, 54], zero blur, 1px lead rim!).
    Spawns directly on the enemy target when 1-2 신성 교차베기 hits!
    """
    n_frames = 18
    cx, cy = 48, 54
    frames = []
    # Fixed deterministic stained-glass shard directions
    shard_dirs = [
        (-1.0, -0.9, SG_CYAN), (1.0, -0.9, SG_GOLD),
        (-1.1,  0.8, SG_GOLD), (1.1,  0.8, SG_CYAN),
        (0.0,  -1.2, SG_ROSE), (0.0,  1.2, SG_ROSE),
        (-1.4, -0.1, SG_CORE), (1.4,  0.1, SG_CORE),
    ]

    for fi in range(n_frames):
        arr = np.zeros((CANVAS, CANVAS, 4), dtype=np.uint8)
        if fi == 0:
            # Fast rising diagonal cyan (/) flash entry
            draw_sg_line(arr, cx - 15, cy + 15, cx + 15, cy - 15, half_w=2.4, primary="cyan", add_rim=True)
            draw_star_glint(arr, cx, cy, radius=3, col_core=SG_CORE, col_arm=SG_CYAN, col_tip=SG_GOLD)
        elif fi == 1:
            # First slash stretches full & second slash begins forming at center
            draw_sg_line(arr, cx - 20, cy + 20, cx + 20, cy - 20, half_w=2.8, primary="cyan", add_rim=True)
            draw_sg_line(arr, cx - 10, cy - 10, cx + 10, cy + 10, half_w=2.6, primary="gold", add_rim=True)
            draw_star_glint(arr, cx, cy, radius=5, col_core=SG_CORE, col_arm=SG_GOLD, col_tip=SG_CYAN)
        elif fi in (2, 3, 4):
            # PEAK BOLD STAINED-GLASS X-CROSS + expanding cathedral diamond ring!
            span = 22 + (fi - 2) * 2
            w_c = 3.2 - (fi - 2) * 0.25
            w_g = 3.6 - (fi - 2) * 0.25
            # Thin outer stained-glass impact ring
            ring_r = 12 + (fi - 2) * 4
            draw_sg_arc(arr, cx, cy, ring_r, ring_r, -180, 180, thick=1.4, primary="cyan" if fi == 2 else "gold", add_rim=(fi == 2), fade=(fi > 2))
            # Diagonal 1 (/) cathedral cyan + Diagonal 2 (\) holy dawn gold
            draw_sg_line(arr, cx - span, cy + span, cx + span, cy - span, half_w=w_c, primary="cyan", add_rim=True)
            draw_sg_line(arr, cx - span, cy - span, cx + span, cy + span, half_w=w_g, primary="gold", add_rim=True)
            # Central stained-glass diamond flare
            draw_star_glint(arr, cx, cy, radius=7 - (fi - 2), col_core=SG_CORE, col_arm=SG_GOLD, col_tip=SG_CYAN)
            for dx, dy, c in shard_dirs[:6]:
                dist = 8 + (fi - 1) * 4
                put_px(arr, int(round(cx + dx * dist)), int(round(cy + dy * dist)), c)
        elif fi in (5, 6, 7, 8):
            # Crisp crystallized X holds & narrows cleanly while shards scatter
            k = fi - 5
            span = 25 + k
            hw = max(1.1, 2.5 - k * 0.4)
            ring_r = 21 + k * 2
            if k <= 1:
                draw_sg_arc(arr, cx, cy, ring_r, ring_r, -180, 180, thick=1.0, primary="gold", add_rim=False, fade=True)
            draw_sg_line(arr, cx - span, cy + span, cx + span, cy - span, half_w=hw, primary="cyan", add_rim=(k <= 1))
            draw_sg_line(arr, cx - span, cy - span, cx + span, cy + span, half_w=hw + 0.2, primary="gold", add_rim=(k <= 1))
            draw_star_glint(arr, cx, cy, radius=max(2, 5 - k), col_core=SG_CORE, col_arm=SG_GOLD, col_tip=SG_ROSE)
            for dx, dy, c in shard_dirs:
                dist = 14 + k * 3.5
                sx, sy = int(round(cx + dx * dist)), int(round(cy + dy * dist))
                put_px(arr, sx, sy, c)
                if k <= 1:
                    put_px(arr, sx + 1, sy, SG_RIM)
        elif fi in (9, 10, 11, 12):
            # Fractured outer X tips + drifting stained-glass shards
            k = fi - 9
            inner = 6 + k * 3
            outer = 24 + k * 2
            hw = max(0.6, 1.4 - k * 0.25)
            # 4 outer X-arm tips dissipating outward
            for sx0, sy0, sx1, sy1, prim in [
                (cx - outer, cy + outer, cx - inner, cy + inner, "cyan"),
                (cx + inner, cy - inner, cx + outer, cy - outer, "cyan"),
                (cx - outer, cy - outer, cx - inner, cy - inner, "gold"),
                (cx + inner, cy + inner, cx + outer, cy + outer, "gold"),
            ]:
                draw_sg_line(arr, sx0, sy0, sx1, sy1, half_w=hw, primary=prim, add_rim=False)
            if k == 0:
                draw_star_glint(arr, cx, cy, radius=2, col_core=SG_CORE, col_arm=SG_CYAN, col_tip=SG_ROSE)
            for dx, dy, c in shard_dirs:
                dist = 24 + k * 3
                put_px(arr, int(round(cx + dx * dist)), int(round(cy + dy * dist)), c)
        else:
            # Final delicate stained-glass motes fading out (F13..F17)
            k = fi - 13
            for idx, (dx, dy, c) in enumerate(shard_dirs):
                if (idx + k) % 2 == 0 and k < 4:
                    dist = 28 + k * 2.5
                    put_px(arr, int(round(cx + dx * dist)), int(round(cy + dy * dist)), c)

        frames.append(Image.fromarray(arr, "RGBA"))

    vdir = os.path.join(ATTACKS_DIR, "VFX", "vfx_holy_cross_x")
    fdir = os.path.join(vdir, "Frames-96px")
    os.makedirs(fdir, exist_ok=True)
    sheet = make_strip(frames)
    sheet_path = os.path.join(vdir, "vfx_holy_cross_x_Sheet.png")
    sheet.save(sheet_path, "PNG")
    for fi, im in enumerate(frames):
        im.save(os.path.join(fdir, f"vfx_holy_cross_x_f{fi:02d}.png"), "PNG")
    return sheet_path, frames


def draw_heavenly_light_sword(arr, cx, tip_y, blade_len=42, alpha_trim=0):
    """
    Draw a razor-crisp 1px dark-plum-outlined (#211b2b) 2단계 클린 스테인드글라스
    Heavenly Broadsword pointing straight DOWN with tip at (cx, tip_y)!
    alpha_trim > 0 dissolves progressively from tip upward during F17..F22.
    """
    OUT = SG_RIM
    GOLD_DK = np.array([168, 122, 48, 255], dtype=np.uint8)
    GOLD_MD = SG_GOLD
    GOLD_LT = np.array([255, 240, 168, 255], dtype=np.uint8)
    SAPPH   = np.array([58, 138, 246, 255], dtype=np.uint8)

    hilt_y = tip_y - blade_len
    guard_y = hilt_y + 10
    blade_y0 = guard_y + 2
    blade_y1 = tip_y - alpha_trim

    # 1. Pommel & Grip (y = hilt_y .. guard_y - 1)
    if alpha_trim < blade_len - 8:
        # Diamond golden pommel
        for dy, dx_span in [(0, 1), (1, 2), (2, 1)]:
            py = hilt_y + dy
            for dx in range(-dx_span, dx_span + 1):
                if abs(dx) == dx_span:
                    put_px(arr, cx + dx, py, OUT)
                elif dy == 1 and dx == 0:
                    put_px(arr, cx + dx, py, SG_CYAN)
                else:
                    put_px(arr, cx + dx, py, GOLD_LT if dx <= 0 else GOLD_MD)
        # Wrapped grip
        for py in range(hilt_y + 3, guard_y - 1):
            put_px(arr, cx - 2, py, OUT)
            put_px(arr, cx - 1, py, GOLD_DK)
            put_px(arr, cx,     py, GOLD_MD if (py % 2 == 0) else SG_BLUE)
            put_px(arr, cx + 1, py, GOLD_DK)
            put_px(arr, cx + 2, py, OUT)

    # 2. Ornate Winged Stained-Glass Crossguard (guard_y - 1 .. guard_y + 2)
    if alpha_trim < blade_len - 12:
        for dx in range(-9, 10):
            ad = abs(dx)
            if ad == 9:
                put_px(arr, cx + dx, guard_y - 1, OUT)
                put_px(arr, cx + dx, guard_y,     OUT)
            elif ad >= 6:
                put_px(arr, cx + dx, guard_y - 2, OUT)
                put_px(arr, cx + dx, guard_y - 1, GOLD_LT if dx < 0 else GOLD_MD)
                put_px(arr, cx + dx, guard_y,     GOLD_MD if dx < 0 else GOLD_DK)
                put_px(arr, cx + dx, guard_y + 1, OUT)
            else:
                put_px(arr, cx + dx, guard_y - 2, OUT)
                put_px(arr, cx + dx, guard_y - 1, GOLD_LT if ad <= 2 else GOLD_MD)
                put_px(arr, cx + dx, guard_y,     SG_CORE if ad == 0 else (SG_CYAN if ad == 1 else GOLD_MD))
                put_px(arr, cx + dx, guard_y + 1, SAPPH if ad <= 1 else GOLD_DK)
                put_px(arr, cx + dx, guard_y + 2, OUT)

    # 3. Gleaming Translucent Stained-Glass Blade (blade_y0 .. blade_y1)
    if blade_y1 > blade_y0:
        for py in range(blade_y0, blade_y1 + 1):
            dist_from_tip = tip_y - py
            if dist_from_tip <= 0:
                hw = 0
            elif dist_from_tip <= 2:
                hw = 1
            elif dist_from_tip <= 5:
                hw = 2
            elif dist_from_tip <= 9:
                hw = 3
            else:
                hw = 4
            # Outer 1px dark-plum stained-glass lead outline
            put_px(arr, cx - hw - 1, py, OUT)
            put_px(arr, cx + hw + 1, py, OUT)
            if dist_from_tip == 0:
                put_px(arr, cx, py + 1, OUT)
            for dx in range(-hw, hw + 1):
                ad = abs(dx)
                if ad == 0:
                    c = SG_CORE
                elif ad == 1:
                    c = SG_CORE if (py % 5 == 0) else SG_GOLD
                elif ad == 2:
                    c = SG_CYAN
                elif ad == 3:
                    c = SG_ROSE if ((py // 4) % 3 == 1) else SG_BLUE
                else:
                    c = SG_GOLD if dx < 0 else SG_CYAN
                put_px(arr, cx + dx, py, c)


def build_vfx_light_sword_call():
    """
    Build dedicated ranged-summon 2단계 클린 스테인드글라스 Heavenly Light Sword VFX
    (`vfx_light_sword_call`, 24F x 96x96, 24 FPS, pivot [48, 76], zero blur, 1px dark lead outline!).
    F0..F4: Sky summoning portal opens & laser-locks target ground point
    F5..F8: 1px-outlined Stained-Glass Broadsword plunges vertically straight down!
    F9..F16: Impaled Heavenly Sword + Cruciform Stained-Glass Shockwave Ring + Prism Shards!
    F17..F23: Graceful upward prism dissolution into golden/cyan/rose dust motes!
    """
    n_frames = 24
    cx, gy = 48, 76
    sky_y = 14
    frames = []
    shard_dirs = [
        (-1.0, -0.35, SG_CYAN), (1.0, -0.35, SG_GOLD),
        (-0.85, -0.85, SG_ROSE), (0.85, -0.85, SG_CYAN),
        (-0.45, -1.0, SG_GOLD), (0.45, -1.0, SG_CORE),
        (-0.95, 0.25, SG_GOLD), (0.95, 0.25, SG_ROSE),
    ]

    for fi in range(n_frames):
        arr = np.zeros((CANVAS, CANVAS, 4), dtype=np.uint8)

        # Sky summoning rose-window portal ring (F0..F11)
        if fi <= 11:
            if fi <= 4:
                prx = 6 + fi * 3
                pry = 2 + (fi // 2)
                draw_sg_arc(arr, cx, sky_y, prx, pry, -180, 180, thick=2.0, primary="gold", add_rim=True)
                # Vertical target-lock ray straight down to Boss ground hitbox!
                for yy in range(sky_y + pry + 2, gy + 1, 2 if fi < 3 else 1):
                    put_px(arr, cx, yy, SG_CORE if (yy % 4 == 0) else SG_CYAN)
                    if fi >= 3:
                        put_px(arr, cx - 1, yy, SG_GOLD)
                        put_px(arr, cx + 1, yy, SG_GOLD)
                # Ground target lock reticle
                grx = 6 + fi * 2
                draw_sg_arc(arr, cx, gy, grx, max(2, grx // 3), -180, 180, thick=1.4, primary="cyan", add_rim=False, fade=True)
                draw_star_glint(arr, cx, sky_y, radius=2 + (fi // 2), col_core=SG_CORE, col_arm=SG_GOLD, col_tip=SG_CYAN)
            else:
                # Portal fades gracefully after sword emerges
                fade_k = fi - 5
                prx = max(6, 18 - fade_k)
                draw_sg_arc(arr, cx, sky_y, prx, 4, -180, 180, thick=max(1.0, 2.0 - fade_k * 0.2), primary="cyan", add_rim=(fade_k <= 2), fade=(fade_k > 2))

        # Plunging & Impaled Heavenly Light Sword (F5..F21)
        if 5 <= fi <= 8:
            # High-speed vertical descent (tip_y: 44 -> 55 -> 65 -> 76) so pommel stays inside canvas!
            t = (fi - 5) / 3.0
            tip_y = int(round(44 + t * (gy - 44)))
            # Vertical cyan-gold descent streaks
            for sx_off in (-8, -5, 5, 8):
                for yy in range(max(sky_y + 2, tip_y - 40), tip_y - 4):
                    if (yy + abs(sx_off)) % 2 == 0:
                        put_px(arr, cx + sx_off, yy, SG_CYAN if abs(sx_off) == 5 else SG_GOLD)
            draw_heavenly_light_sword(arr, cx, tip_y, blade_len=40)
            draw_star_glint(arr, cx, tip_y, radius=3, col_core=SG_CORE, col_arm=SG_CYAN, col_tip=SG_GOLD)

        elif 9 <= fi <= 16:
            k = fi - 9
            # Ground stained-glass shockwave ring (UNDER sword)
            grx = 15 + min(19, k * 3)
            gry = 5 + min(4, k // 2)
            draw_sg_arc(arr, cx, gy, grx, gry, -180, 180, thick=max(1.2, 2.8 - k * 0.22), primary="cyan" if k % 2 == 0 else "gold", add_rim=(k <= 3), fade=(k >= 5))
            if k <= 3:
                # Inner rose-gold secondary ring + cruciform horizontal slash flare!
                draw_sg_arc(arr, cx, gy, max(6, grx - 6), max(2, gry - 2), -180, 180, thick=1.8, primary="gold", add_rim=False)
                span_h = 16 + k * 4
                draw_sg_line(arr, cx - span_h, gy - 4, cx + span_h, gy - 4, half_w=max(0.9, 2.4 - k * 0.45), primary="gold", add_rim=(k <= 1))
                # Diagonal cathedral prism beams radiating upward from impalement!
                dspan = 11 + k * 3
                draw_sg_line(arr, cx, gy - 2, cx - dspan, gy - 2 - dspan, half_w=max(0.8, 1.8 - k * 0.3), primary="cyan", add_rim=False)
                draw_sg_line(arr, cx, gy - 2, cx + dspan, gy - 2 - dspan, half_w=max(0.8, 1.8 - k * 0.3), primary="cyan", add_rim=False)

            # Impaled Heavenly Light Sword standing firm at (cx, gy)!
            draw_heavenly_light_sword(arr, cx, gy, blade_len=42)
            if k <= 4:
                draw_star_glint(arr, cx, gy - 3, radius=max(2, 6 - k), col_core=SG_CORE, col_arm=SG_GOLD, col_tip=SG_CYAN)
            if k in (1, 2, 4, 5):
                # Hilt glint pulse
                draw_star_glint(arr, cx, gy - 32, radius=2, col_core=SG_CORE, col_arm=SG_GOLD, col_tip=SG_ROSE)

            # Flying stained-glass shards bursting outward & upward
            for dx, dy, c in shard_dirs:
                dist = 8 + k * 3.8
                sx = int(round(cx + dx * dist))
                sy = int(round(gy - 4 + dy * dist))
                put_px(arr, sx, sy, c)
                if k <= 2:
                    put_px(arr, sx + 1, sy, SG_RIM)

        elif 17 <= fi <= 22:
            # Graceful upward prism dissolution of impaled Light Sword
            k = fi - 17
            trim = (k + 1) * 7
            if trim < 42:
                draw_heavenly_light_sword(arr, cx, gy, blade_len=42, alpha_trim=trim)
            # Ascending golden-cyan-rose stained-glass dust motes
            for idx, (dx, dy, c) in enumerate(shard_dirs):
                mx = int(round(cx + dx * (8 + k * 2.5)))
                my = int(round(gy - 8 - k * 7 - (idx % 3) * 6))
                if (idx + k) % 2 == 0:
                    put_px(arr, mx, my, c)
                    put_px(arr, mx, my - 1, SG_CORE if k <= 2 else c)

        frames.append(Image.fromarray(arr, "RGBA"))

    vdir = os.path.join(ATTACKS_DIR, "VFX", "vfx_light_sword_call")
    fdir = os.path.join(vdir, "Frames-96px")
    os.makedirs(fdir, exist_ok=True)
    sheet = make_strip(frames)
    sheet_path = os.path.join(vdir, "vfx_light_sword_call_Sheet.png")
    sheet.save(sheet_path, "PNG")
    for fi, im in enumerate(frames):
        im.save(os.path.join(fdir, f"vfx_light_sword_call_f{fi:02d}.png"), "PNG")
    return sheet_path, frames


def main():
    os.makedirs(RAW_DIR, exist_ok=True)
    if os.path.exists(ATTACKS_DIR):
        shutil.rmtree(ATTACKS_DIR)
    os.makedirs(ATTACKS_DIR, exist_ok=True)

    all_results = []
    manifest_skills = []

    for sk in SKILLS:
        slug = sk["slug"]
        print(f"[Building] {slug} ({sk['ko']} · {sk['rows']}x{sk['cols']})...")
        src_fr = os.path.join(BRAIN_DIR, sk["raw_fr"])
        src_br = os.path.join(BRAIN_DIR, sk["raw_br"])
        dst_fr = os.path.join(RAW_DIR, f"guardian_c_{slug}_fr_raw.jpg")
        dst_br = os.path.join(RAW_DIR, f"guardian_c_{slug}_br_raw.jpg")
        shutil.copy2(src_fr, dst_fr)
        shutil.copy2(src_br, dst_br)

        fr_body_arrs = process_raw_strip(dst_fr, sk["rows"], sk["cols"], sk["recover_idx"], sk["lunge_x"], sk["jump_y"], is_back=False, slug=slug)
        br_body_arrs = process_raw_strip(dst_br, sk["rows"], sk["cols"], sk["recover_idx"], sk["lunge_x"], sk["jump_y"], is_back=True, slug=slug)

        fr_vfx_arrs = [apply_stained_glass_trail(a, slug, fi, is_back=False) for fi, a in enumerate(fr_body_arrs)]
        br_vfx_arrs = [apply_stained_glass_trail(a, slug, fi, is_back=True) for fi, a in enumerate(br_body_arrs)]

        fr_body = [Image.fromarray(a, "RGBA") for a in fr_body_arrs]
        fl_body = [ImageOps.mirror(im) for im in fr_body]
        br_body = [Image.fromarray(a, "RGBA") for a in br_body_arrs]
        bl_body = [ImageOps.mirror(im) for im in br_body]

        fr_vfx = [Image.fromarray(a, "RGBA") for a in fr_vfx_arrs]
        fl_vfx = [ImageOps.mirror(im) for im in fr_vfx]
        br_vfx = [Image.fromarray(a, "RGBA") for a in br_vfx_arrs]
        bl_vfx = [ImageOps.mirror(im) for im in br_vfx]

        sdir = os.path.join(ATTACKS_DIR, slug)
        os.makedirs(sdir, exist_ok=True)
        n_f = len(fr_vfx)

        # Save unified 4-dir sheets (Combat-Ready + Clean Body-Only)
        sheet_vfx = Image.new("RGBA", (CANVAS * n_f, CANVAS * 4), (0, 0, 0, 0))
        sheet_body = Image.new("RGBA", (CANVAS * n_f, CANVAS * 4), (0, 0, 0, 0))
        by_dir_vfx = {"front_right": fr_vfx, "front_left": fl_vfx, "back_right": br_vfx, "back_left": bl_vfx}
        by_dir_body = {"front_right": fr_body, "front_left": fl_body, "back_right": br_body, "back_left": bl_body}

        for ri, d in enumerate(DIRS):
            strip_v = make_strip(by_dir_vfx[d])
            strip_b = make_strip(by_dir_body[d])
            strip_v.save(os.path.join(sdir, f"{slug}_{d}.png"), "PNG")
            sheet_vfx.paste(strip_v, (0, ri * CANVAS))
            sheet_body.paste(strip_b, (0, ri * CANVAS))
            fdir = os.path.join(sdir, d)
            os.makedirs(fdir, exist_ok=True)
            for fi, im in enumerate(by_dir_vfx[d]):
                im.save(os.path.join(fdir, f"{slug}_{d}_f{fi:02d}.png"), "PNG")

        sheet_vfx.save(os.path.join(sdir, f"{slug}_4dir_sheet.png"), "PNG")
        sheet_body.save(os.path.join(sdir, f"{slug}_body_4dir_sheet.png"), "PNG")

        all_results.append(dict(skill=sk, fr_vfx=fr_vfx, br_vfx=br_vfx))
        manifest_skills.append(dict(
            slug=slug,
            key=sk["key"],
            ko=sk["ko"],
            en=sk["en"],
            frameCount=n_f,
            fps=sk["fps"],
            hitFrame=sk["hit_frame"],
            vfxId=sk["vfx_id"],
            vfxMode=sk.get("vfx_mode", "target_hitbox"),
            phases=sk["phases"],
            frameSize=[CANVAS, CANVAS],
            footPivotPx=[CENTER_X, FOOT_Y],
            sheet4Dir=f"{slug}/{slug}_4dir_sheet.png",
            sheetBody4Dir=f"{slug}/{slug}_body_4dir_sheet.png",
        ))

    vfx_x_path, _ = build_vfx_holy_cross_x()
    vfx_ls_path, _ = build_vfx_light_sword_call()
    manifest_path = os.path.join(ATTACKS_DIR, "attacks_manifest.json")
    with open(manifest_path, "w", encoding="utf-8") as f:
        json.dump(dict(character="03_compact_chunky_34px", heroHeightPx=35, directions=DIRS, skills=manifest_skills), f, ensure_ascii=False, indent=2)

    preview1 = build_preview_sheet(all_results[:4], "Preview-GuardianC-Attacks-4Skills.png", "핵심 공격 스킬 1차 4종")
    preview2 = build_preview_sheet(all_results[4:], "Preview-GuardianC-Attacks-Batch2.png", "공격·보조 스킬 2차 4종")
    print("\n=== ATTACKS BUILD COMPLETE ===")
    print("  Manifest: ", manifest_path)
    print("  VFX X:    ", vfx_x_path)
    print("  VFX LS:   ", vfx_ls_path)
    print("  Preview 1:", preview1)
    print("  Preview 2:", preview2)


if __name__ == "__main__":
    main()
