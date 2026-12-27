"""
Astella Part 1 — Modular 1920x1080 Sanctuary of Dawn (Lobby) Asset Builder
Separates the Lobby into:
  1. Clean Prop-Free Base Map (lobby_clean_base.png, 1920x1080):
       - Massive 1360x680 (20x20 tiles) Sanctuary diamond
       - Enlarged regal 12-hour golden clockface (440x220) + 4 subtle inlaid stone-and-gold cardinal paths
       - Seamless color-graded North & South stone bridges with clean flush piers & warm-to-cool transition
       - All 4 big waterfalls + 4 small spouts + starry moat preserved 100%
  2. Standalone Transparent RGBA Prop Sprites (Astella2D-1920x1080-Export/Lobby-Props/*.png):
       - prop_flowerbed_nw.png / prop_flowerbed_ne.png   (single spotless glowing blue flowerbed!)
       - prop_coffin_closed_se.png / prop_coffin_closed_sw.png (100% unclipped closed stasis coffin)
       - prop_coffin_open_sw.png / prop_coffin_open_se.png     (open awakened stasis coffin + slid lid)
       - prop_constellation_orb.png                      (Constellation Pedestal Orb)
       - prop_practice_dummy.png                         (Straw Practice Dummy + woven mat)
       - prop_sanctuary_lantern.png                      (Warm golden Sanctuary pedestal lantern)
       - prop_memorial_stele.png                         (Carved Dawn Memorial Stele)
  3. Layout Manifest (Astella2D-1920x1080-Export/Lobby-Props/lobby-props-layout.json)
  4. Composited Default Preview (00_lobby_sanctuary.png / lobby.png) with Y-sorted props & warm lantern pools!
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter

W, H = 1920, 1080
CX, CY = 960, 595
RX, RY = 680, 340
WALL_H = 44
PROP_SC = 1.24


def _keep_center_component(
    patch: np.ndarray,
    is_bg: np.ndarray,
    seed_xy: tuple[int, int] | None = None,
    dilate_px: int = 1,
    fill_holes: bool = True,
) -> Image.Image:
    h, w, _ = patch.shape
    fg_cand = ~is_bg
    sy0, sx0 = (seed_xy[1], seed_xy[0]) if seed_xy else (h // 2, w // 2)
    # If seed happens to sit on bg, find nearest fg pixel
    if not fg_cand[sy0, sx0]:
        fy, fx = np.where(fg_cand)
        if len(fy) > 0:
            idx = int(np.argmin((fy - sy0) ** 2 + (fx - sx0) ** 2))
            sy0, sx0 = int(fy[idx]), int(fx[idx])

    visited = np.zeros((h, w), dtype=bool)
    if fg_cand[sy0, sx0]:
        stack = [(sy0, sx0)]
        visited[sy0, sx0] = True
        while stack:
            cy, cx = stack.pop()
            for ny, nx in ((cy - 1, cx), (cy + 1, cx), (cy, cx - 1), (cy, cx + 1)):
                if 0 <= ny < h and 0 <= nx < w and not visited[ny, nx] and fg_cand[ny, nx]:
                    visited[ny, nx] = True
                    stack.append((ny, nx))

    mask_im = Image.fromarray((visited.astype(np.uint8) * 255), mode="L")
    if dilate_px > 0:
        mask_im = mask_im.filter(ImageFilter.MaxFilter(dilate_px * 2 + 1))

    if fill_holes:
        m_arr = np.array(mask_im, dtype=bool)
        ext = np.zeros((h, w), dtype=bool)
        st = []
        for x in range(w):
            for y in (0, h - 1):
                if not m_arr[y, x] and not ext[y, x]:
                    ext[y, x] = True
                    st.append((y, x))
        for y in range(h):
            for x in (0, w - 1):
                if not m_arr[y, x] and not ext[y, x]:
                    ext[y, x] = True
                    st.append((y, x))
        while st:
            cy, cx = st.pop()
            for ny, nx in ((cy - 1, cx), (cy + 1, cx), (cy, cx - 1), (cy, cx + 1)):
                if 0 <= ny < h and 0 <= nx < w and not ext[ny, nx] and not m_arr[ny, nx]:
                    ext[ny, nx] = True
                    st.append((ny, nx))
        mask_im = Image.fromarray(((~ext).astype(np.uint8) * 255), mode="L")

    rgba = Image.fromarray(patch.astype(np.uint8), mode="RGB").convert("RGBA")
    rgba.putalpha(mask_im)
    return rgba


def _trim_rgba(im: Image.Image, pad: int = 2) -> Image.Image:
    bb = im.getbbox()
    if not bb:
        return im
    x0 = max(0, bb[0] - pad)
    y0 = max(0, bb[1] - pad)
    x1 = min(im.width, bb[2] + pad)
    y1 = min(im.height, bb[3] + pad)
    return im.crop((x0, y0, x1, y1))


# ==============================================================================
# 1. Extract All Standalone Transparent Lobby Prop Sprites (Style A Pixel Art!)
# ==============================================================================
def extract_all_lobby_props(raw_im: Image.Image) -> dict[str, Image.Image]:
    orig = np.array(raw_im, dtype=np.float32)
    slate = np.array([64.0, 69.0, 96.0], dtype=np.float32)

    props_raw: dict[str, Image.Image] = {}

    # 1) Single Spotless Blue Memorial Flowerbed (NW-aligned, Flowerbed #2: x=440..506, y=324..386)
    x0, y0, x1, y1 = 440, 324, 506, 386
    patch = orig[y0:y1, x0:x1]
    h, w, _ = patch.shape
    yy, xx = np.mgrid[:h, :w]
    d_sl = np.linalg.norm(patch - slate, axis=2)
    lum = patch.mean(axis=2)
    b_ex = patch[:, :, 2] - patch[:, :, 0]
    wx, wy = x0 + xx, y0 + yy
    # Pure dark moat water or pure dark slate floor (NEVER exclude bright teal/cyan flowers where G > 85!)
    is_flower = (patch[:, :, 1] > 88) & (patch[:, :, 2] > 95)
    is_water = (lum < 68) & (b_ex > 18) & (patch[:, :, 1] < 65) & (~is_flower)
    is_sl = ((d_sl < 18.0) | ((lum < 66) & (b_ex > 12) & (patch[:, :, 1] < 72))) & (~is_flower)
    # Cut ONLY Flowerbed #1 on far bottom-left (wx < 450 & wy > 362) and tiny NW coping bar strictly outside planter (wx > 496 & wy < 346)
    cut_nb = ((wx < 450) & (wy > 364)) | ((wx > 496) & (wy < 348)) | ((wx - 486) > 2.0 * (wy - 332) + 8.0) & (~is_flower)
    flw_nw = _keep_center_component(patch, is_water | is_sl | cut_nb, seed_xy=(34, 34), dilate_px=1, fill_holes=True)
    props_raw["prop_flowerbed_nw"] = _trim_rgba(flw_nw, pad=2)
    props_raw["prop_flowerbed_ne"] = props_raw["prop_flowerbed_nw"].transpose(Image.Transpose.FLIP_LEFT_RIGHT)

    # 2) Single 100% Unclipped Closed Stasis Coffin (SE-aligned, Coffin #3: x=774..852, y=414..480)
    x0, y0, x1, y1 = 774, 414, 852, 480
    patch = orig[y0:y1, x0:x1]
    h, w, _ = patch.shape
    yy, xx = np.mgrid[:h, :w]
    d_sl = np.linalg.norm(patch - slate, axis=2)
    lum = patch.mean(axis=2)
    b_ex = patch[:, :, 2] - patch[:, :, 0]
    is_sl = (d_sl < 16.0) | ((lum < 64.0) & (b_ex > 14.0))
    aisle_tr = (xx - 2.0 * yy) > 15.0
    aisle_bl = (2.0 * yy - xx) > 84.0
    closed_se_raw = _keep_center_component(patch, is_sl | aisle_tr | aisle_bl, seed_xy=(w // 2, h // 2), dilate_px=1, fill_holes=True)

    # 2b) Drape a soft royal twilight-blue ceremonial silk veil with antique-gold trim gently across
    #     the upper-center ~55% of the closed coffin (leaving the right marble dome & base gracefully visible!)
    draped_se = closed_se_raw.copy()
    dd = ImageDraw.Draw(draped_se)
    # Soft cast shadow directly beneath the cascading front cloth hem on the marble coffin wall
    shadow_hem = [(17, 36), (26, 43), (36, 46), (45, 49), (47, 45), (38, 41), (28, 37), (19, 32)]
    dd.polygon(shadow_hem, fill=(38, 34, 58, 150))

    # Main ceremonial veil polygon wrapping over the top-left/center dome and cascading softly down the front-left side!
    # Leaves the upper-left corner tip (14..20, 10..15) slightly covered and the lower-right dome (48..62, 22..34) peeking out cleanly!
    cloth_top = [
        (17, 13), (25, 8), (37, 9), (47, 14), (53, 19),   # upper-back edge draped across dome
        (49, 25), (46, 33), (44, 46),                     # right cascading hem edge with soft fold
        (37, 44), (31, 41), (24, 39), (18, 34),           # wavy front hem pleats over marble side wall
        (16, 25), (15, 18),                               # left edge wrapping cleanly over shoulder
    ]
    # Base royal twilight indigo-blue silk fill
    dd.polygon(cloth_top, fill=(68, 82, 140, 255), outline=(33, 27, 43, 255))

    # Lit upper dome silk plane (brighter periwinkle-indigo catching overhead Sanctuary light)
    cloth_lit = [
        (19, 13), (26, 9), (36, 10), (46, 15), (51, 19),
        (46, 24), (39, 27), (31, 24), (22, 19),
    ]
    dd.polygon(cloth_lit, fill=(96, 114, 176, 255))

    # Soft silk top highlight ridge
    dd.line([(23, 12), (35, 13), (45, 18)], fill=(134, 154, 212, 220), width=2)

    # Shaded front cascading drapery folds (2-step cel shading!)
    fold1 = [(22, 19), (27, 23), (26, 38), (20, 34), (18, 24)]
    fold2 = [(32, 24), (38, 27), (37, 43), (31, 40)]
    fold3 = [(41, 27), (46, 25), (44, 44), (40, 43)]
    dd.polygon(fold1, fill=(52, 62, 112, 255))
    dd.polygon(fold2, fill=(50, 60, 110, 255))
    dd.polygon(fold3, fill=(46, 54, 100, 255))
    # Highlight pleat crests between folds
    dd.line([(28, 23), (28, 39)], fill=(104, 122, 182, 235), width=2)
    dd.line([(39, 27), (39, 43)], fill=(96, 114, 174, 220), width=2)

    # Delicate antique-gold embroidered hem trim along the cascading front & right edge!
    dd.line([(18, 33), (24, 38), (31, 40), (37, 43), (44, 45)], fill=(232, 198, 108, 255), width=2)
    dd.line([(44, 45), (46, 33), (49, 24), (52, 19)], fill=(214, 180, 94, 255), width=2)
    # Subtle golden dawn diamond embroidery motif on the top silk plane
    dd.polygon([(33, 15), (37, 17), (33, 19), (29, 17)], fill=(236, 206, 122, 240))
    # Re-trace crisp 1px #211b2b outer ink contour of the veil so it matches Style A pixel art 100%!
    dd.polygon(cloth_top, outline=(33, 27, 43, 255))

    props_raw["prop_coffin_closed_se"] = _trim_rgba(draped_se, pad=2)
    props_raw["prop_coffin_closed_sw"] = props_raw["prop_coffin_closed_se"].transpose(Image.Transpose.FLIP_LEFT_RIGHT)

    # 3) Matching Open Awakened Stasis Coffin (hollow cyan-glow bed + slid-open carved marble lid!)
    cw, ch = closed_se_raw.size
    ow, oh = 96, 80
    ox, oy = 6, 12
    c_arr = np.array(closed_se_raw, dtype=np.uint8)
    yy, xx = np.mgrid[:ch, :cw]
    dx, dy = xx - 38.0, yy - 22.0
    inv = 1.0 / (1.0 + 0.25) ** 0.5
    u = (dx + 0.5 * dy) * inv
    v = (-0.5 * dx + dy) * inv

    def capsule_pts(u_half: float, v_rad: float, u_off: float = 0.0, v_off: float = 0.0, n: int = 36):
        pts = []
        for i in range(n):
            ang = 2.0 * np.pi * i / n
            ca, sa = np.cos(ang), np.sin(ang)
            uu = u_off + (u_half if ca >= 0 else -u_half) + (v_rad * 1.15) * ca
            vv = v_off + v_rad * sa
            pts.append((38.0 + (uu - 0.5 * vv) * inv, 22.0 + (0.5 * uu + vv) * inv))
        return pts

    cap_d = (np.maximum(0.0, np.abs(u) - 13.5) / 11.0) ** 2 + (v / 8.8) ** 2
    in_lid = (cap_d <= 1.0) & (c_arr[:, :, 3] > 128)
    lid_arr = c_arr.copy()
    lid_arr[~in_lid, 3] = 0
    lid_im = Image.fromarray(lid_arr, mode="RGBA")
    lid_dil = lid_im.split()[3].filter(ImageFilter.MaxFilter(3))
    lid_out = Image.new("RGBA", (cw, ch), (33, 27, 43, 255))
    lid_out.putalpha(lid_dil)
    lid_out.alpha_composite(lid_im)

    body = closed_se_raw.copy()
    bd = ImageDraw.Draw(body)
    bd.polygon(capsule_pts(14.0, 9.2, -0.5, -0.2), fill=(178, 174, 196, 255), outline=(33, 27, 43, 255))
    bd.polygon(capsule_pts(13.2, 8.3, -0.5, -0.4), fill=(216, 214, 228, 255), outline=(142, 138, 164, 255))

    hole_pts = capsule_pts(11.4, 5.8, -0.5, 0.0)
    hole_mask = Image.new("L", (cw, ch), 0)
    ImageDraw.Draw(hole_mask).polygon(hole_pts, fill=255)

    trough = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    td = ImageDraw.Draw(trough)
    td.polygon(hole_pts, fill=(72, 74, 102, 255))
    td.polygon([(px, py + 4.0) for (px, py) in hole_pts], fill=(26, 28, 52, 255), outline=(33, 27, 43, 255))
    td.polygon([(px, py + 4.6) for (px, py) in capsule_pts(8.8, 3.6, -0.5, 0.0)], fill=(58, 128, 176, 165))
    td.polygon([(px, py + 5.2) for (px, py) in capsule_pts(6.2, 2.0, -0.5, 0.0)], fill=(124, 214, 244, 145))
    body.paste(trough, (0, 0), hole_mask)
    ImageDraw.Draw(body).polygon(hole_pts, outline=(33, 27, 43, 255))

    open_se = Image.new("RGBA", (ow, oh), (0, 0, 0, 0))
    lid_dx, lid_dy = ox + 11, oy - 8
    sh_alpha = lid_out.split()[3].point(lambda a: int(a * 0.45))
    sh_fill = Image.new("RGBA", (cw, ch), (14, 12, 26, 255))
    sh_fill.putalpha(sh_alpha)
    open_se.alpha_composite(sh_fill, (lid_dx, lid_dy + 4))
    open_se.alpha_composite(lid_out, (lid_dx, lid_dy))
    open_se.alpha_composite(body, (ox, oy))
    props_raw["prop_coffin_open_se"] = _trim_rgba(open_se, pad=2)
    props_raw["prop_coffin_open_sw"] = props_raw["prop_coffin_open_se"].transpose(Image.Transpose.FLIP_LEFT_RIGHT)

    # 4) Constellation Pedestal Orb (x=548..614, y=250..336, preserve 100% of orb & trim ONLY tiny coping tips!)
    x0, y0, x1, y1 = 548, 250, 614, 336
    patch = orig[y0:y1, x0:x1]
    h, w, _ = patch.shape
    yy, xx = np.mgrid[:h, :w]
    wx, wy = x0 + xx, y0 + yy
    d_sl = np.linalg.norm(patch - slate, axis=2)
    lum = patch.mean(axis=2)
    b_ex = patch[:, :, 2] - patch[:, :, 0]
    # Keep entire orb (center ~582, 274, r~22); cut ONLY coping tips strictly outside orb & pedestal shaft!
    cut_cop = ((wx < 562) & (wy < 306)) | ((wx > 602) & (wy > 282) & (wy < 304))
    is_bg = (d_sl < 21.0) | ((lum < 68) & (b_ex > 12) & (patch[:, :, 1] < 74)) | cut_cop
    orb = _keep_center_component(patch, is_bg, seed_xy=(34, 48), dilate_px=1, fill_holes=True)
    props_raw["prop_constellation_orb"] = _trim_rgba(orb, pad=2)

    # 5) Straw Practice Dummy on Woven Mat (x=894..966, y=342..438)
    #    Strictly exclude the NE coping stone bar passing behind the dummy's outstretched arms!
    x0, y0, x1, y1 = 894, 342, 966, 438
    patch = orig[y0:y1, x0:x1]
    h, w, _ = patch.shape
    yy, xx = np.mgrid[:h, :w]
    wx, wy = x0 + xx, y0 + yy
    d_sl = np.linalg.norm(patch - slate, axis=2)
    lum = patch.mean(axis=2)
    b_ex = patch[:, :, 2] - patch[:, :, 0]
    # Original NE coping bar runs along y_ne = 248 + 0.5*(wx - 672) (cool gray B > R + 6, whereas dummy is warm straw R > B + 12!)
    y_ne = 248.0 + 0.5 * (wx - 672.0)
    is_ne_coping = (np.abs(wy - y_ne) < 11.0) & (b_ex > 4.0) & ((wx < 920) | (wx > 938))
    is_se_coping = wy > (560.0 - 0.5 * (wx - 672.0) - 10.0)
    is_bg = (d_sl < 21.0) | ((lum < 68) & (b_ex > 12)) | is_ne_coping | is_se_coping
    dum = _keep_center_component(patch, is_bg, seed_xy=(w // 2, h // 2 + 12), dilate_px=1, fill_holes=True)
    props_raw["prop_practice_dummy"] = _trim_rgba(dum, pad=2)

    # 6) Freestanding Warm Golden Sanctuary Pedestal Lantern (extract symmetric glowing lamp head x=605..629, y=616..652
    #    with zero bridge parapet wall on right, mounted cleanly onto a freestanding 2:1 isometric stone pedestal!)
    lamp_head = raw_im.crop((605, 616, 629, 652)).convert("RGBA")  # 24x36 exact symmetric lamp housing!
    lh_arr = np.array(lamp_head, dtype=np.float32)
    lh_h, lh_w, _ = lh_arr.shape
    lyy, lxx = np.mgrid[:lh_h, :lh_w]
    lh_lum = lh_arr[:, :, :3].mean(axis=2)
    lh_bex = lh_arr[:, :, 2] - lh_arr[:, :, 0]
    # Exclude dark moat top-left AND any tiny bridge wall corner at top-right (lxx > 20 & lyy < 16)
    lh_bg = ((lh_lum < 56) & (lh_bex > 12)) | ((lxx >= 21) & (lyy < 14))
    lamp_clean = _keep_center_component(lh_arr[:, :, :3], lh_bg, seed_xy=(12, 22), dilate_px=1, fill_holes=True)

    lan_w, lan_h = 40, 72
    lan = Image.new("RGBA", (lan_w, lan_h), (0, 0, 0, 0))
    ld = ImageDraw.Draw(lan)
    ld.polygon([(4, 60), (20, 68), (20, 70), (4, 62)], fill=(78, 78, 102, 255), outline=(33, 27, 43, 255))
    ld.polygon([(36, 60), (20, 68), (20, 70), (36, 62)], fill=(60, 62, 86, 255), outline=(33, 27, 43, 255))
    ld.polygon([(20, 68), (36, 60), (20, 52), (4, 60)], fill=(138, 140, 166, 255), outline=(33, 27, 43, 255))
    ld.polygon([(11, 57), (20, 62), (20, 39), (11, 35)], fill=(176, 174, 194, 255), outline=(33, 27, 43, 255))
    ld.polygon([(29, 57), (20, 62), (20, 39), (29, 35)], fill=(124, 126, 150, 255), outline=(33, 27, 43, 255))
    ld.polygon([(20, 41), (32, 35), (20, 29), (8, 35)], fill=(196, 194, 210, 255), outline=(33, 27, 43, 255))
    ld.line([(15, 43), (15, 54)], fill=(208, 178, 102, 220), width=2)
    ld.line([(25, 43), (25, 54)], fill=(162, 138, 80, 220), width=2)
    lan.alpha_composite(lamp_clean, (8, 2))
    props_raw["prop_sanctuary_lantern"] = _trim_rgba(lan, pad=2)

    # 7) Carved Dawn Memorial Stele / Obelisk Plinth (authentic Style A pixel art crafted from Sanctuary palette!)
    #    Pairs symmetrically with Constellation Pedestal Orb on NE side — pearl stone, gold inlays, sapphire crystal!
    st_w, st_h = 46, 78
    stele = Image.new("RGBA", (st_w, st_h), (0, 0, 0, 0))
    sd = ImageDraw.Draw(stele)
    # 2:1 isometric stepped stone plinth base
    base_bot = [(23, 74), (42, 65), (23, 56), (4, 65)]
    base_mid = [(23, 68), (38, 61), (23, 54), (8, 61)]
    sd.polygon([(4, 65), (23, 74), (23, 76), (4, 67)], fill=(86, 84, 108, 255), outline=(33, 27, 43, 255))
    sd.polygon([(42, 65), (23, 74), (23, 76), (42, 67)], fill=(68, 66, 90, 255), outline=(33, 27, 43, 255))
    sd.polygon(base_bot, fill=(142, 144, 168, 255), outline=(33, 27, 43, 255))
    sd.polygon(base_mid, fill=(176, 174, 194, 255), outline=(33, 27, 43, 255))
    # Pedestal gold collar
    sd.polygon([(12, 58), (23, 63), (34, 58), (34, 54), (23, 59), (12, 54)], fill=(208, 176, 96, 255), outline=(33, 27, 43, 255))
    # Tapered pearl-marble obelisk shaft (left face brighter, right face cool shaded)
    sd.polygon([(14, 54), (23, 59), (23, 18), (17, 22)], fill=(214, 214, 228, 255), outline=(33, 27, 43, 255))
    sd.polygon([(32, 54), (23, 59), (23, 18), (29, 22)], fill=(154, 156, 180, 255), outline=(33, 27, 43, 255))
    # Gold vertical rune trim + glowing dawn star diamond crest
    sd.line([(18, 27), (18, 51)], fill=(212, 180, 98, 255), width=2)
    sd.line([(28, 27), (28, 51)], fill=(168, 142, 78, 255), width=2)
    # Pyramidion golden cap + floating cyan-gold dawn star crest
    sd.polygon([(23, 8), (17, 22), (23, 25)], fill=(238, 206, 118, 255), outline=(33, 27, 43, 255))
    sd.polygon([(23, 8), (29, 22), (23, 25)], fill=(184, 152, 78, 255), outline=(33, 27, 43, 255))
    # Subtle glowing cyan star diamond inlaid on front
    sd.polygon([(23, 28), (27, 34), (23, 40), (19, 34)], fill=(138, 234, 255, 255), outline=(33, 27, 43, 255))
    sd.ellipse([21, 32, 25, 36], fill=(238, 252, 255, 255))
    props_raw["prop_memorial_stele"] = stele

    # Scale ALL extracted props cleanly to exact 1920x1080 map scale (PROP_SC = 1.24)!
    props_hd: dict[str, Image.Image] = {}
    for k, im in props_raw.items():
        nw = int(round(im.width * PROP_SC))
        nh = int(round(im.height * PROP_SC))
        props_hd[k] = im.resize((nw, nh), Image.Resampling.LANCZOS)
    return props_hd


# ==============================================================================
# 2. Build Clean Prop-Free 1920x1080 Sanctuary Base Map (Seamless Bridges & Mosaic Floor!)
# ==============================================================================
def build_lobby_clean_base(raw_im: Image.Image) -> Image.Image:
    orig = np.array(raw_im, dtype=np.float32)

    cw, ch = 1180, 664
    cx0 = (raw_im.width - cw) // 2   # 82
    cy0 = 38                         # diamond center (672, 404) -> (960, 595)
    scale = W / cw                   # 1.62712
    base_im = raw_im.crop((cx0, cy0, cx0 + cw, cy0 + ch)).resize((W, H), Image.Resampling.LANCZOS)
    canvas = base_im.convert("RGBA")

    # 2a. Equalized 20x20 2:1 slate diamond floor (1360x680)
    ux, uy = 21.583, 10.917
    vx, vy = -21.625, 10.875
    ox, oy = 801.5, 335.3
    q_means = {}
    for su in (0, 1):
        for sv in (0, 1):
            pts = [
                orig[int(round(oy + iu * uy + iv * vy)), int(round(ox + iu * ux + iv * vx))]
                for iu in np.linspace(su + 0.15, su + 0.85, 12)
                for iv in np.linspace(sv + 0.15, sv + 0.85, 12)
            ]
            q_means[(su, sv)] = np.mean(pts, axis=0)
    g_tile_mean = np.mean(list(q_means.values()), axis=0)
    q_scale = {k: g_tile_mean / np.maximum(v, 1.0) for k, v in q_means.items()}

    fl_w, fl_h = RX * 2, RY * 2
    yy_f, xx_f = np.mgrid[:fl_h, :fl_w]
    dx = xx_f - RX
    dy = yy_f - RY
    in_diam = (np.abs(dx) / float(RX) + np.abs(dy) / float(RY)) <= 1.0

    dx_n, dy_n = dx, dy + RY
    u = 10.0 * (dx_n / float(RX) + dy_n / float(RY))
    v = 10.0 * (-dx_n / float(RX) + dy_n / float(RY))
    u_mod, v_mod = u % 2.0, v % 2.0
    su_idx, sv_idx = (u_mod >= 1.0).astype(int), (v_mod >= 1.0).astype(int)

    sx = np.clip(np.round(ox + u_mod * ux + v_mod * vx).astype(int), 0, orig.shape[1] - 1)
    sy = np.clip(np.round(oy + u_mod * uy + v_mod * vy).astype(int), 0, orig.shape[0] - 1)
    fl_rgb = orig[sy, sx].copy()
    for su in (0, 1):
        for sv in (0, 1):
            fl_rgb[(su_idx == su) & (sv_idx == sv)] *= q_scale[(su, sv)]

    # Subtle ambient lighting: bright inviting center + gentle warm lantern kiss near North & South bridge entrances!
    r_norm = np.sqrt((dx / float(RX)) ** 2 + (dy / float(RY)) ** 2)
    vig = 1.04 - 0.08 * np.clip(r_norm, 0.0, 1.0)
    fl_rgb = fl_rgb * vig[:, :, None]

    # Subtle warm stone glow spilling softly from North bridge (dx=0, dy=-RY) & South bridge (dx=0, dy=+RY)
    d_north = np.sqrt((dx / 150.0) ** 2 + ((dy + RY) / 95.0) ** 2)
    d_south = np.sqrt((dx / 150.0) ** 2 + ((dy - RY) / 95.0) ** 2)
    warm_kiss = np.clip(1.0 - d_north, 0.0, 1.0) ** 2 * 0.22 + np.clip(1.0 - d_south, 0.0, 1.0) ** 2 * 0.16
    warm_tint = np.array([112.0, 104.0, 108.0], dtype=np.float32)
    fl_rgb = fl_rgb * (1.0 - warm_kiss[:, :, None]) + warm_tint * warm_kiss[:, :, None]

    fl_rgb = np.clip(fl_rgb, 0, 255).astype(np.uint8)
    floor_rgba = Image.fromarray(np.dstack([fl_rgb, (in_diam.astype(np.uint8) * 255)]), mode="RGBA")

    # 2b. Subtle Inlaid Stone & Gold Cathedral Floor Mosaic Paths (100% flat, fills empty floor gracefully!)
    #     - North-South ceremonial runner carpet (connecting North bridge gold rails -> Clockface -> South bridge gold rails!)
    #     - West-East subtle inlaid runner line + outer concentric sanctuary ring!
    mos = Image.new("RGBA", (fl_w, fl_h), (0, 0, 0, 0))
    md = ImageDraw.Draw(mos)
    # Subtle lighter slate-stone North-South ceremonial aisle (half-width = 55px -> x=905 & 1015, exact 0.0px match to bridge gold rails!)
    aisle_hw = 55
    md.rectangle([RX - aisle_hw, 36, RX + aisle_hw, fl_h - 36], fill=(92, 95, 122, 68))
    # Antique gold inlaid runner lines continuing straight from North & South bridge gold rails (x=905 & 1015)!
    for gx in (RX - aisle_hw, RX + aisle_hw):
        md.line([(gx, 36), (gx, fl_h - 36)], fill=(198, 170, 102, 175), width=3)
        md.line([(gx + (4 if gx < RX else -4), 38), (gx + (4 if gx < RX else -4), fl_h - 38)], fill=(33, 27, 43, 130), width=1)
    # Subtle West-East inlaid cross aisle (narrower 76px)
    we_hh = 32
    md.rectangle([38, RY - we_hh, fl_w - 38, RY + we_hh], fill=(92, 95, 122, 54))
    for gy in (RY - we_hh, RY + we_hh):
        md.line([(72, gy), (fl_w - 72, gy)], fill=(186, 160, 96, 125), width=2)
    # Subtle inlaid outer sanctuary octagonal/elliptical gold accent ring around the clockface (radius 270x135)
    md.ellipse([RX - 270, RY - 135, RX + 270, RY + 135], outline=(184, 158, 96, 110), width=2)
    # Subtle inlaid training-circle ring on East courtyard around the Practice Dummy (center at local (1410-280, 595-255) = (1130, 340))
    md.ellipse([1130 - 92, 340 - 46, 1130 + 92, 340 + 46], fill=(104, 96, 86, 42), outline=(188, 158, 96, 130), width=2)
    # Clip mosaic strictly inside diamond
    m_arr = np.array(mos, dtype=np.uint8)
    m_arr[~in_diam, 3] = 0
    floor_rgba.alpha_composite(Image.fromarray(m_arr, mode="RGBA"))

    # 2c. SW/SE Stone Masonry Walls + Water Ripples + Beveled Pearl-Stone Coping
    wall_layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    wd = ImageDraw.Draw(wall_layer)
    p_w, p_n, p_e, p_s = (CX - RX, CY), (CX, CY - RY), (CX + RX, CY), (CX, CY + RY)

    for off, col in [(WALL_H + 14, (14, 18, 40, 130)), (WALL_H + 7, (18, 24, 50, 175))]:
        wd.line([(p_w[0] - 8, p_w[1] + off), (p_s[0], p_s[1] + off)], fill=col, width=10)
        wd.line([(p_s[0], p_s[1] + off), (p_e[0] + 8, p_e[1] + off)], fill=col, width=10)

    sw_poly = [(p_w[0] - 10, p_w[1] + 2), (p_s[0], p_s[1] + 8), (p_s[0], p_s[1] + 8 + WALL_H), (p_w[0] - 10, p_w[1] + 2 + WALL_H)]
    se_poly = [(p_s[0], p_s[1] + 8), (p_e[0] + 10, p_e[1] + 2), (p_e[0] + 10, p_e[1] + 2 + WALL_H), (p_s[0], p_s[1] + 8 + WALL_H)]
    wd.polygon(sw_poly, fill=(70, 74, 98, 255), outline=(33, 27, 43, 255))
    wd.polygon(se_poly, fill=(58, 62, 86, 255), outline=(33, 27, 43, 255))

    for course_i, dy_c in enumerate([13, 26, 39]):
        wd.line([(p_w[0] - 9, p_w[1] + 2 + dy_c), (p_s[0], p_s[1] + 8 + dy_c)], fill=(33, 27, 43, 235), width=2)
        wd.line([(p_w[0] - 9, p_w[1] + 4 + dy_c), (p_s[0], p_s[1] + 10 + dy_c)], fill=(86, 92, 118, 120), width=1)
        wd.line([(p_s[0], p_s[1] + 8 + dy_c), (p_e[0] + 9, p_e[1] + 2 + dy_c)], fill=(33, 27, 43, 235), width=2)
        wd.line([(p_s[0], p_s[1] + 10 + dy_c), (p_e[0] + 9, p_e[1] + 4 + dy_c)], fill=(74, 78, 104, 120), width=1)
        y_top_c, y_bot_c = 2 + (dy_c - 13), 2 + dy_c
        stagger = (course_i % 2) * 20
        for step_x in range(28 + stagger, RX - 10, 42):
            jx = p_w[0] + step_x
            jy_base = p_w[1] + int(round(0.5 * step_x))
            wd.line([(jx, jy_base + y_top_c), (jx, jy_base + y_bot_c)], fill=(33, 27, 43, 220), width=2)
            jx2 = p_e[0] - step_x
            wd.line([(jx2, jy_base + y_top_c), (jx2, jy_base + y_bot_c)], fill=(33, 27, 43, 220), width=2)

    for step_x in range(10, RX - 6, 48):
        jx = p_w[0] + step_x
        jy = p_w[1] + int(round(0.5 * step_x)) + WALL_H + 5
        wd.line([(jx, jy), (jx + 26, jy + 13)], fill=(120, 165, 215, 130), width=2)
        jx2 = p_e[0] - step_x
        wd.line([(jx2, jy), (jx2 - 26, jy + 13)], fill=(120, 165, 215, 130), width=2)

    cop_out = [(p_n[0], p_n[1] - 9), (p_e[0] + 16, p_e[1]), (p_s[0], p_s[1] + 9), (p_w[0] - 16, p_w[1])]
    wd.polygon(cop_out, fill=(116, 120, 146, 255), outline=(33, 27, 43, 255))
    wd.line([(p_w[0] - 14, p_w[1]), (p_n[0], p_n[1] - 8), (p_e[0] + 14, p_e[1])], fill=(154, 158, 184, 255), width=3)
    wd.line([(p_w[0] - 14, p_w[1] + 1), (p_s[0], p_s[1] + 8), (p_e[0] + 14, p_e[1] + 1)], fill=(96, 100, 126, 255), width=3)
    for s in range(34, RX, 34):
        wd.line([(p_w[0] - 14 + s, p_w[1] - s // 2), (p_w[0] + s, p_w[1] - s // 2 + 5)], fill=(33, 27, 43, 210), width=2)
        wd.line([(p_e[0] + 14 - s, p_e[1] - s // 2), (p_e[0] - s, p_e[1] - s // 2 + 5)], fill=(33, 27, 43, 210), width=2)
        wd.line([(p_w[0] - 14 + s, p_w[1] + s // 2), (p_w[0] + s, p_w[1] + s // 2 - 4)], fill=(33, 27, 43, 210), width=2)
        wd.line([(p_e[0] + 14 - s, p_e[1] + s // 2), (p_e[0] - s, p_e[1] + s // 2 - 4)], fill=(33, 27, 43, 210), width=2)

    canvas.alpha_composite(wall_layer)
    canvas.alpha_composite(floor_rgba, (CX - RX, CY - RY))
    ImageDraw.Draw(canvas).polygon([p_n, p_e, p_s, p_w], outline=(33, 27, 43, 255), width=2)

    # ------------------------------------------------------------------
    # 2d. SEAMLESS FLAT HORIZONTAL NORTH & SOUTH BRIDGE LANDINGS!
    #     Fixes [Image #1] & [Image #3]:
    #     - Replaces awkward pointy V-triangles with clean STRAIGHT HORIZONTAL stone threshold slabs
    #       connecting directly between the left & right bridge pier caps (y=288..298 top, y=892..902 bottom)!
    #     - Bridge gold rails (x=905, 1015) flow 0.0px straight into the Sanctuary's inlaid gold floor runners!
    #     - Smooth warm-to-cool stone color grading across the bridge -> diamond transition!
    # ------------------------------------------------------------------
    # 1) NORTH BRIDGE: straight paving descending all the way to horizontal threshold y=292 (NO pointy V-cut!)
    nb_x0, nb_x1, nb_y0, nb_y1 = 866, 1054, 165, 294
    nb_arr = np.array(base_im.crop((nb_x0, nb_y0, nb_x1, nb_y1)), dtype=np.float32)
    nby, nbx = np.mgrid[:nb_arr.shape[0], :nb_arr.shape[1]]
    wx = nb_x0 + nbx
    wy = nb_y0 + nby

    # Smooth warm-to-cool color grading down to y=292
    t_cool = np.clip((wy - 180.0) / (292.0 - 180.0), 0.0, 1.0)
    t_cool = t_cool * t_cool * (3.0 - 2.0 * t_cool)
    is_inner = (wx >= 885) & (wx <= 1035)
    is_gold = (nb_arr[:, :, 0] - nb_arr[:, :, 2]) > 22.0
    cool_mult = np.stack([1.0 - 0.25 * t_cool, 1.0 - 0.15 * t_cool, 1.0 + 0.15 * t_cool], axis=2)
    gold_mult = 0.72 + 0.28 * cool_mult
    eff_mult = np.where((is_inner & ~is_gold)[:, :, None], cool_mult, np.where(is_inner[:, :, None], gold_mult, 1.0))
    nb_graded = np.clip(nb_arr * eff_mult, 0, 255).astype(np.uint8)
    canvas.paste(Image.fromarray(nb_graded, mode="RGB"), (nb_x0, nb_y0))

    # Crisp horizontal pearl-stone threshold landing bar at North junction (y=287..297, x=885..1035)
    cd = ImageDraw.Draw(canvas)
    cd.rectangle([885, 287, 1035, 297], fill=(104, 108, 134, 255), outline=(33, 27, 43, 255), width=2)
    cd.line([(887, 289), (1033, 289)], fill=(136, 140, 166, 255), width=2)
    cd.line([(887, 295), (1033, 295)], fill=(72, 76, 102, 255), width=1)
    # Continuous gold runner segments bridging right across the North threshold slab (x=905 & 1015)!
    for gx in (CX - 55, CX + 55):
        cd.rectangle([gx - 3, 287, gx + 3, 297], fill=(198, 170, 102, 255), outline=(33, 27, 43, 200), width=1)
    # Stone slab mortar ticks on horizontal threshold
    for sx_m in (930, 960, 990):
        cd.line([(sx_m, 288), (sx_m, 296)], fill=(45, 42, 62, 200), width=2)

    # Flush North bridge pier caps cleanly anchoring the NW/NE coping ends into the horizontal threshold!
    for px0, px1 in [(866, 886), (1034, 1054)]:
        cap_y0, cap_y1 = 278, 304
        cd.rectangle([px0 - 2, cap_y0, px1 + 2, cap_y1], fill=(128, 132, 156, 255), outline=(33, 27, 43, 255), width=2)
        cd.rectangle([px0, cap_y0 + 2, px1, cap_y0 + 10], fill=(168, 170, 192, 255))
        cd.line([(px0 - 1, cap_y0 + 12), (px1 + 1, cap_y0 + 12)], fill=(45, 42, 62, 220), width=2)
        cd.rectangle([px0, cap_y0 + 14, px1, cap_y1 - 2], fill=(92, 96, 122, 255))

    # 2) SOUTH BRIDGE: straight paving starting cleanly below horizontal threshold y=893 (NO pointy V-cut!)
    sb_x0, sb_x1, sb_y0, sb_y1 = 866, 1054, 896, 1080
    sb_arr = np.array(base_im.crop((sb_x0, sb_y0, sb_x1, sb_y1)), dtype=np.float32)
    sby, sbx = np.mgrid[:sb_arr.shape[0], :sb_arr.shape[1]]
    swx, swy = sb_x0 + sbx, sb_y0 + sby
    ts_cool = np.clip(1.0 - (swy - 896.0) / 72.0, 0.0, 1.0)
    ts_cool = ts_cool * ts_cool * (3.0 - 2.0 * ts_cool)
    s_inner = (swx >= 885) & (swx <= 1035)
    s_gold = (sb_arr[:, :, 0] - sb_arr[:, :, 2]) > 20.0
    smult = np.stack([1.0 - 0.16 * ts_cool, 1.0 - 0.09 * ts_cool, 1.0 + 0.11 * ts_cool], axis=2)
    sb_graded = np.clip(sb_arr * np.where((s_inner & ~s_gold)[:, :, None], smult, 1.0), 0, 255).astype(np.uint8)
    canvas.paste(Image.fromarray(sb_graded, mode="RGB"), (sb_x0, sb_y0))

    # Crisp horizontal pearl-stone threshold landing bar at South junction (y=888..898, x=885..1035)
    cd.rectangle([885, 888, 1035, 898], fill=(104, 108, 134, 255), outline=(33, 27, 43, 255), width=2)
    cd.line([(887, 890), (1033, 890)], fill=(136, 140, 166, 255), width=2)
    cd.line([(887, 896), (1033, 896)], fill=(72, 76, 102, 255), width=1)
    for gx in (CX - 55, CX + 55):
        cd.rectangle([gx - 3, 888, gx + 3, 898], fill=(198, 170, 102, 255), outline=(33, 27, 43, 200), width=1)
    for sx_m in (930, 960, 990):
        cd.line([(sx_m, 889), (sx_m, 897)], fill=(45, 42, 62, 200), width=2)

    # Flush South bridge pier caps cleanly anchoring the SW/SE coping ends into the horizontal threshold!
    for px0, px1 in [(866, 886), (1034, 1054)]:
        cap_y0, cap_y1 = 880, 908
        cd.rectangle([px0 - 2, cap_y0, px1 + 2, cap_y1], fill=(128, 132, 156, 255), outline=(33, 27, 43, 255), width=2)
        cd.rectangle([px0, cap_y0 + 2, px1, cap_y0 + 11], fill=(168, 170, 192, 255))
        cd.line([(px0 - 1, cap_y0 + 13), (px1 + 1, cap_y0 + 13)], fill=(45, 42, 62, 220), width=2)
        cd.rectangle([px0, cap_y0 + 15, px1, cap_y1 - 2], fill=(92, 96, 122, 255))

    # 2e. Enlarged Regal Central 12-Hour Golden Clockface (440x245, baked cleanly on flat floor!)
    clk_raw = raw_im.crop((550, 336, 794, 472))
    clk_w, clk_h = 440, int(round(440 * (clk_raw.height / clk_raw.width)))  # 440x245
    clk_r = clk_raw.resize((clk_w, clk_h), Image.Resampling.LANCZOS)
    ey, ex = np.ogrid[:clk_h, :clk_w]
    rad = np.sqrt(((ex - clk_w / 2.0) / (clk_w * 0.47)) ** 2 + ((ey - clk_h / 2.0) / (clk_h * 0.47)) ** 2)
    clk_rgba = clk_r.convert("RGBA")
    clk_rgba.putalpha(Image.fromarray((np.clip((1.00 - rad) / 0.08, 0.0, 1.0) * 255).astype(np.uint8), mode="L"))
    canvas.alpha_composite(clk_rgba, (CX - clk_w // 2, CY - clk_h // 2))

    rgb = canvas.convert("RGB")
    rgb = ImageEnhance.Sharpness(rgb).enhance(1.14)
    q = rgb.quantize(colors=144, method=Image.Quantize.FASTOCTREE, dither=Image.Dither.NONE)
    return q.convert("RGB")


# ==============================================================================
# 3. Default Balanced 12-Hero + Sanctuary Prop Layout & Compositor
# ==============================================================================
def get_default_lobby_layout(props: dict[str, Image.Image]) -> list[dict]:
    """
    Balanced, rich, never-empty 12-hero Sanctuary layout using ONLY standalone transparent prop sprites:
      - NW Wing (I~IV시):  4 individual glowing Blue Memorial Flowerbeds aligned cleanly along NW diagonal!
      - SW Wing (V~VIII시):4 OPEN awakened Stasis Coffins aligned cleanly along SW diagonal!
      - SE Wing (IX~XII시):4 CLOSED sleeping Stasis Coffins aligned cleanly along SE diagonal!
      - North/NE Wing:     Constellation Pedestal Orb (NW approach) + Dawn Memorial Stele (NE symmetry)
                           + Straw Practice Dummy (East training ring) + 4 Warm Sanctuary Pedestal Lanterns!
    Coordinates (x, y) = top-left paste position on 1920x1080; pivotY = ground foot Y for Unity Y-sorting!
    """
    items: list[dict] = []

    def add(item_id: str, prop_key: str, cx: int, foot_y: int, category: str, label_ko: str, interactable: bool = False):
        im = props[prop_key]
        x = cx - im.width // 2
        y = foot_y - im.height
        items.append({
            "id": item_id,
            "propKey": prop_key,
            "propFile": f"{prop_key}.png",
            "category": category,
            "labelKo": label_ko,
            "interactable": interactable,
            "x": x,
            "y": y,
            "width": im.width,
            "height": im.height,
            "centerX": cx,
            "pivotY": foot_y,
        })

    # NW Wing: 4 individual Blue Memorial Flowerbeds (I~IV시 — 4 fallen heroes)
    # Neatly spaced along the NW 2:1 diagonal parallel to NW coping!
    nw_flower_pts = [
        (468, 560),
        (536, 526),
        (604, 492),
        (672, 458),
    ]
    for i, (fx, fy) in enumerate(nw_flower_pts, 1):
        add(f"flowerbed_{i}", "prop_flowerbed_nw", fx, fy, "memorial", f"푸른 헌화 화단 {i} (잠든 선배 영웅)")

    # SW Wing: 4 OPEN Stasis Coffins (V~VIII시 — 4 awakened players!)
    sw_open_pts = [
        (596, 694),
        (666, 729),
        (736, 764),
        (806, 799),
    ]
    for i, (ox, oy) in enumerate(sw_open_pts, 1):
        add(f"coffin_open_{i}", "prop_coffin_open_sw", ox, oy, "coffin_open", f"열린 수정관 {i} (각성한 원정대)")

    # SE Wing: 4 CLOTH-DRAPED CLOSED Stasis Coffins (IX~XII시 — 4 sleeping heroes gently veiled in ceremonial silk!)
    se_closed_pts = [
        (1324, 694),
        (1254, 729),
        (1184, 764),
        (1114, 799),
    ]
    for i, (cx_c, cy_c) in enumerate(se_closed_pts, 1):
        add(f"coffin_closed_{i}", "prop_coffin_closed_se", cx_c, cy_c, "coffin_closed", f"천 덮인 닫힌 수정관 {i} (잠든 4영웅)")

    # Upper-NW & Upper-NE Symmetry: Constellation Pedestal Orb (interactable) + Dawn Memorial Stele
    add("constellation_orb", "prop_constellation_orb", 786, 424, "station", "별자리 조율대 (루트/특성 변경)", interactable=True)
    add("memorial_stele_ne", "prop_memorial_stele", 1134, 424, "landmark", "여명의 성소 기념 비석")

    # East Training Courtyard: Straw Practice Dummy (interactable)
    # (Extra floor pedestal lanterns removed per user request — outer moat walls already provide rich lantern light!)
    add("practice_dummy", "prop_practice_dummy", 1410, 614, "station", "전투 연습 허수아비", interactable=True)

    # Sort by pivotY (Unity 2D Y-sorting order!)
    items.sort(key=lambda it: (it["pivotY"], it["centerX"]))
    return items


def composite_lobby_with_props(
    clean_base: Image.Image,
    props: dict[str, Image.Image],
    layout: list[dict],
) -> Image.Image:
    canvas = clean_base.convert("RGBA")

    # Add soft warm golden ground light pools under lanterns & soft cyan pool under Constellation Orb
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    for it in layout:
        cx, py = it["centerX"], it["pivotY"]
        if it["propKey"] == "prop_sanctuary_lantern":
            gd.ellipse([cx - 62, py - 34, cx + 62, py + 24], fill=(255, 214, 128, 38))
            gd.ellipse([cx - 32, py - 18, cx + 32, py + 12], fill=(255, 228, 156, 44))
        elif it["propKey"] == "prop_constellation_orb":
            gd.ellipse([cx - 56, py - 30, cx + 56, py + 22], fill=(95, 215, 255, 42))
        elif it["propKey"] == "prop_memorial_stele":
            gd.ellipse([cx - 40, py - 22, cx + 40, py + 16], fill=(120, 210, 255, 26))
        elif it["propKey"] == "prop_flowerbed_nw":
            gd.ellipse([cx - 48, py - 36, cx + 48, py + 14], fill=(82, 206, 248, 30))
    glow = glow.filter(ImageFilter.GaussianBlur(radius=10))
    canvas.alpha_composite(glow)

    # Composite every standalone prop in strict Y-sorted order
    for it in layout:
        canvas.alpha_composite(props[it["propKey"]], (it["x"], it["y"]))

    rgb = canvas.convert("RGB")
    rgb = ImageEnhance.Sharpness(rgb).enhance(1.08)
    q = rgb.quantize(colors=144, method=Image.Quantize.FASTOCTREE, dither=Image.Dither.NONE)
    return q.convert("RGB")


def export_lobby_modular_assets(raw_im: Image.Image, export_dir: Path) -> tuple[Image.Image, Image.Image, dict[str, Image.Image], list[dict]]:
    props_dir = export_dir / "Lobby-Props"
    props_dir.mkdir(parents=True, exist_ok=True)

    props = extract_all_lobby_props(raw_im)
    for k, im in props.items():
        im.save(props_dir / f"{k}.png", format="PNG", optimize=True)

    clean_base = build_lobby_clean_base(raw_im)
    clean_base.save(export_dir / "lobby_clean_base.png", format="PNG", optimize=True)

    layout = get_default_lobby_layout(props)
    manifest = {
        "mapId": "00_lobby_sanctuary",
        "baseImage": "lobby_clean_base.png",
        "sizePx": [W, H],
        "playableDiamond": {"center": [CX, CY], "rx": RX, "ry": RY, "tiles": [20, 20]},
        "loreSummary": "12영웅 여명의 성소: 푸른 헌화 4(NW) + 열린 수정관 4(SW · 각성 4인) + 닫힌 수정관 4(SE · 잠든 4인) + 별자리 조율대 + 허수아비",
        "propsDir": "Lobby-Props",
        "propSprites": {k: {"file": f"{k}.png", "sizePx": [im.width, im.height]} for k, im in props.items()},
        "instances": layout,
    }
    (props_dir / "lobby-props-layout.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )

    composited = composite_lobby_with_props(clean_base, props, layout)
    return clean_base, composited, props, layout


if __name__ == "__main__":
    raw_p = Path(r"C:\Users\godki\AppData\Roaming\orca\agy-sessions\7f3cfa38064d5661cce265d404fc7790\brain\0b5e5ce1-1e73-4843-8ec1-2004391b9562\00_lobby_v3_no_arch.jpg")
    sc = raw_p.parent / "scratch"
    raw = Image.open(raw_p).convert("RGB")
    clean_b, comp_im, props_d, layout_l = export_lobby_modular_assets(raw, sc / "lobby_modular_test")
    comp_im.save(sc / "lobby_modular_composited.png")
    # Also save a contact sheet of all standalone transparent props on checkerboard!
    sh = Image.new("RGBA", (980, 260), (26, 26, 42, 255))
    sd = ImageDraw.Draw(sh)
    for y in range(0, 260, 16):
        for x in range(0, 980, 16):
            if ((x // 16) + (y // 16)) % 2 == 0:
                sd.rectangle([x, y, x + 15, y + 15], fill=(36, 36, 56, 255))
    cx_p = 18
    for k, im in props_d.items():
        if k.endswith("_ne") or k.endswith("_sw") and "closed" in k or k.endswith("_se") and "open" in k:
            continue
        sh.alpha_composite(im, (cx_p, 195 - im.height))
        cx_p += im.width + 24
    sh.save(sc / "lobby_props_sheet.png")
    # Save zoomed North & South bridge junctions to verify seamless color & pier fix!
    comp_im.crop((780, 130, 1140, 360)).save(sc / "lobby_north_bridge_fixed.png")
    comp_im.crop((780, 820, 1140, 1080)).save(sc / "lobby_south_bridge_fixed.png")
    print(f"Exported {len(props_d)} standalone props + {len(layout_l)} placed instances.")
