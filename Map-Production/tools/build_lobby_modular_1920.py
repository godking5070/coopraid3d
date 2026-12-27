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

    # 1) Single Spotless Blue Memorial Flowerbed (NW-aligned, Flowerbed #2: x=440..500, y=324..386)
    #    Tighten right bound & coping exclusion so ZERO gray coping fleck remains on top-right!
    x0, y0, x1, y1 = 440, 324, 500, 386
    patch = orig[y0:y1, x0:x1]
    h, w, _ = patch.shape
    yy, xx = np.mgrid[:h, :w]
    d_sl = np.linalg.norm(patch - slate, axis=2)
    lum = patch.mean(axis=2)
    b_ex = patch[:, :, 2] - patch[:, :, 0]
    wx, wy = x0 + xx, y0 + yy
    is_flower = (patch[:, :, 1] > 94) & (patch[:, :, 2] > 105) & ((patch[:, :, 2] - patch[:, :, 0]) > 14)
    is_water = (lum < 68) & (b_ex > 18) & (patch[:, :, 1] < 65) & (~is_flower)
    is_sl = ((d_sl < 18.0) | ((lum < 66) & (b_ex > 12) & (patch[:, :, 1] < 72))) & (~is_flower)
    # Strictly exclude Flowerbed #1 on bottom-left AND entire NW coping stone bar behind upper-right of flowerbed!
    is_gray_cop = (wx > 476) & (wy < 356) & (~is_flower) & (patch[:, :, 1] < 138) & (np.abs(patch[:, :, 0] - patch[:, :, 2]) < 32)
    cut_nb = ((wx < 452) & (wy > 362)) | ((wx > 493) & (wy < 354)) | is_gray_cop
    flw_nw = _keep_center_component(patch, is_water | is_sl | cut_nb, seed_xy=(30, 34), dilate_px=1, fill_holes=True)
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

    # 8) Wooden Plank Barricade (나무판자 바리케이드 — compact 94x136, nails cleanly into NE stone arch jambs!)
    bw_p, bh_p = 96, 136
    bar = Image.new("RGBA", (bw_p, bh_p), (0, 0, 0, 0))
    bd_p = ImageDraw.Draw(bar)

    def draw_wood_plank(p0: tuple[float, float], p1: tuple[float, float], half_t: float = 7.5, shade: float = 1.0) -> None:
        dxp, dyp = p1[0] - p0[0], p1[1] - p0[1]
        ln = max(1.0, (dxp * dxp + dyp * dyp) ** 0.5)
        nx, ny = -dyp / ln * half_t, dxp / ln * half_t
        sh_pts = [(p0[0] + nx + 2, p0[1] + ny + 4), (p1[0] + nx + 2, p1[1] + ny + 4),
                  (p1[0] - nx + 2, p1[1] - ny + 4), (p0[0] - nx + 2, p0[1] - ny + 4)]
        bd_p.polygon(sh_pts, fill=(14, 12, 24, 155))
        pts = [(p0[0] - nx, p0[1] - ny), (p1[0] - nx, p1[1] - ny),
               (p1[0] + nx, p1[1] + ny), (p0[0] + nx, p0[1] + ny)]
        base_c = (int(128 * shade), int(90 * shade), int(60 * shade), 255)
        hi_c = (int(158 * shade), int(116 * shade), int(80 * shade), 255)
        lo_c = (int(88 * shade), int(60 * shade), int(40 * shade), 255)
        bd_p.polygon(pts, fill=base_c, outline=(33, 27, 43, 255))
        bd_p.line([(p0[0] - nx * 0.70, p0[1] - ny * 0.70), (p1[0] - nx * 0.70, p1[1] - ny * 0.70)], fill=hi_c, width=2)
        bd_p.line([(p0[0] + nx * 0.68, p0[1] + ny * 0.68), (p1[0] + nx * 0.68, p1[1] + ny * 0.68)], fill=lo_c, width=2)
        bd_p.line([(p0[0] + dxp * 0.14, p0[1] + dyp * 0.14), (p0[0] + dxp * 0.82, p0[1] + dyp * 0.82)], fill=lo_c, width=1)
        bd_p.polygon(pts, outline=(33, 27, 43, 255))
        for frac in (0.10, 0.90):
            ex, ey = p0[0] + dxp * frac, p0[1] + dyp * frac
            for side in (-0.34, 0.34):
                rx, ry = ex + nx * side, ey + ny * side
                bd_p.ellipse([rx - 2.2, ry - 2.2, rx + 2.2, ry + 2.2], fill=(72, 76, 98, 255), outline=(33, 27, 43, 255))
                bd_p.point((rx - 0.5, ry - 0.5), fill=(158, 164, 192, 255))

    # 4 weathered oak planks nailed cleanly across the NE stone arch opening
    draw_wood_plank((26, 22), (68, 118), half_t=6.8, shade=0.80)
    draw_wood_plank((8, 96), (88, 118), half_t=7.8, shade=0.94)
    draw_wood_plank((8, 76), (88, 36), half_t=8.0, shade=1.00)
    draw_wood_plank((8, 32), (88, 82), half_t=8.0, shade=1.06)

    # Scale raw-extracted props cleanly to exact 1920x1080 map scale (PROP_SC = 1.24);
    # prop_wooden_barricade_ne is already built at crisp 1:1 1920x1080 resolution!
    props_hd: dict[str, Image.Image] = {}
    for k, im in props_raw.items():
        nw = int(round(im.width * PROP_SC))
        nh = int(round(im.height * PROP_SC))
        props_hd[k] = im.resize((nw, nh), Image.Resampling.LANCZOS)
    props_hd["prop_wooden_barricade_ne"] = bar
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

    def sample_floor_world(x_w: np.ndarray, y_w: np.ndarray) -> np.ndarray:
        """Sample exact continuous hand-drawn 2:1 Sanctuary slate tile texture anywhere in 1920x1080 world space."""
        dx_w = x_w.astype(np.float32) - float(CX)
        dy_w = y_w.astype(np.float32) - float(CY)
        dy_n_w = dy_w + float(RY)
        u_w = 10.0 * (dx_w / float(RX) + dy_n_w / float(RY))
        v_w = 10.0 * (-dx_w / float(RX) + dy_n_w / float(RY))
        u_mod_w, v_mod_w = np.mod(u_w, 2.0), np.mod(v_w, 2.0)
        su_w, sv_w = (u_mod_w >= 1.0).astype(int), (v_mod_w >= 1.0).astype(int)
        sx_w = np.clip(np.round(ox + u_mod_w * ux + v_mod_w * vx).astype(int), 0, orig.shape[1] - 1)
        sy_w = np.clip(np.round(oy + u_mod_w * uy + v_mod_w * vy).astype(int), 0, orig.shape[0] - 1)
        rgb_w = orig[sy_w, sx_w].copy()
        for su in (0, 1):
            for sv in (0, 1):
                rgb_w[(su_w == su) & (sv_w == sv)] *= q_scale[(su, sv)]
        r_norm_w = np.sqrt((dx_w / float(RX)) ** 2 + (dy_w / float(RY)) ** 2)
        vig_w = 1.04 - 0.08 * np.clip(r_norm_w, 0.0, 1.0)
        rgb_w = rgb_w * vig_w[:, :, None]
        # Soft ambient lantern kiss near NW/NE bridges
        d_nw_w = np.sqrt(((dx_w + 350.0) / 145.0) ** 2 + ((dy_w + 166.0) / 85.0) ** 2)
        d_ne_w = np.sqrt(((dx_w - 350.0) / 145.0) ** 2 + ((dy_w + 166.0) / 85.0) ** 2)
        warm_k = np.clip(1.0 - d_nw_w, 0.0, 1.0) ** 2 * 0.16 + np.clip(1.0 - d_ne_w, 0.0, 1.0) ** 2 * 0.12
        warm_t = np.array([114.0, 108.0, 118.0], dtype=np.float32)
        rgb_w = rgb_w * (1.0 - warm_k[:, :, None]) + warm_t * warm_k[:, :, None]
        return np.clip(rgb_w, 0, 255).astype(np.uint8)

    fl_rgb = sample_floor_world(xx_f + (CX - RX), yy_f + (CY - RY))
    floor_rgba = Image.fromarray(np.dstack([fl_rgb, (in_diam.astype(np.uint8) * 255)]), mode="RGBA")

    # 2b. Subtle Inlaid Outer Sanctuary Gold Accent Ring + East Training Circle (gold bridge rails drawn
    #     continuously across diamond + NW/NE bridges in step 2d so there is 0.0px break!)
    mos = Image.new("RGBA", (fl_w, fl_h), (0, 0, 0, 0))
    md = ImageDraw.Draw(mos)
    md.ellipse([RX - 270, RY - 135, RX + 270, RY + 135], outline=(184, 158, 96, 115), width=2)
    # East training circle centered cleanly near East apex (world 1522, 578 -> local 1242, 323), clear of SE coffins!
    md.ellipse([1242 - 68, 323 - 34, 1242 + 68, 323 + 34], fill=(104, 96, 86, 38), outline=(188, 158, 96, 128), width=2)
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

    # ------------------------------------------------------------------
    # 2c-pre. REMOVE 12 O'CLOCK DOORWAY + OLD NORTH & SOUTH BRIDGES CLEANLY
    #         Zero flat procedural vector bricks! 100% authentic pixel-art
    #         diagonal shift-cloning from `base_im` along exact 2:1 isometric slopes
    #         + seamless ambient starry moat water + cloned stone corner post!
    # ------------------------------------------------------------------
    def paste_diag_layer(
        dst_im: Image.Image,
        src_im: Image.Image,
        src_x0: int,
        src_x1: int,
        dx: float,
        dy: float,
        y_top_fn,
        y_bot_fn,
        feather_l: int = 4,
        feather_r: int = 4,
        feather_y: int = 3,
        clip_x: tuple[int, int] | None = None,
    ) -> None:
        """Bilinear-sampled 2:1 diagonal shift-clone from authentic `base_im` pixels."""
        dw, dh = dst_im.size
        tx0 = max(0, int(np.floor(src_x0 + dx)))
        tx1 = min(dw, int(np.ceil(src_x1 + dx)))
        if clip_x is not None:
            tx0 = max(tx0, clip_x[0])
            tx1 = min(tx1, clip_x[1])
        if tx1 <= tx0:
            return
        dst_arr = np.array(dst_im.convert("RGB"), dtype=np.float32)
        src_arr = np.array(src_im.convert("RGB"), dtype=np.float32)
        for x in range(tx0, tx1):
            sx_f = x - dx
            if sx_f < 0 or sx_f >= dw - 1:
                continue
            sx0 = int(np.floor(sx_f))
            fx = sx_f - sx0
            yt = int(round(y_top_fn(x)))
            yb = int(round(y_bot_fn(x)))
            ax = 1.0
            if feather_l > 0 and x < src_x0 + dx + feather_l:
                ax = min(ax, (x - (src_x0 + dx) + 0.5) / feather_l)
            if feather_r > 0 and x >= src_x1 + dx - feather_r:
                ax = min(ax, ((src_x1 + dx) - x - 0.5) / feather_r)
            ax = float(np.clip(ax, 0.0, 1.0))
            y0 = max(0, yt)
            y1 = min(dh, yb)
            for y in range(y0, y1):
                sy_f = y - dy
                if sy_f < 0 or sy_f >= dh - 1:
                    continue
                sy0 = int(np.floor(sy_f))
                fy = sy_f - sy0
                c00 = src_arr[sy0, sx0]
                c10 = src_arr[sy0, sx0 + 1]
                c01 = src_arr[sy0 + 1, sx0]
                c11 = src_arr[sy0 + 1, sx0 + 1]
                sample = (c00 * (1.0 - fx) + c10 * fx) * (1.0 - fy) + (c01 * (1.0 - fx) + c11 * fx) * fy
                ay = 1.0
                if feather_y > 0 and y < yt + feather_y and yt > 0:
                    ay = min(ay, (y - yt + 0.5) / feather_y)
                if feather_y > 0 and y >= yb - feather_y and yb < dh:
                    ay = min(ay, (yb - y - 0.5) / feather_y)
                a = ax * float(np.clip(ay, 0.0, 1.0))
                dst_arr[y, x] = dst_arr[y, x] * (1.0 - a) + sample * a
        dst_im.paste(Image.fromarray(np.clip(dst_arr, 0, 255).astype(np.uint8), mode="RGB").convert("RGBA"))

    def fill_seamless_moat(
        dst_im: Image.Image,
        src_im: Image.Image,
        x0: int,
        x1: int,
        y_min_fn,
        y_max_fn,
        ref_boxes: list[tuple[int, int, int, int]],
        seed: int = 101,
        wall_shadow_top: bool = False,
        n_stars: int = 5,
    ) -> None:
        """Blend ambient starry dark-indigo moat water matched directly to flanking moat pixels."""
        ref_cols = [np.array(src_im.crop(bx), dtype=np.float32).reshape(-1, 3) for bx in ref_boxes]
        base_col = np.median(np.concatenate(ref_cols, axis=0), axis=0)
        rng = np.random.default_rng(seed)
        dst_arr = np.array(dst_im.convert("RGB"), dtype=np.float32)
        dh, dw, _ = dst_arr.shape
        for x in range(x0, x1):
            yt = max(0, int(round(y_min_fn(x))))
            yb = min(dh, int(round(y_max_fn(x))))
            if yb <= yt:
                continue
            ax = 1.0
            if x < x0 + 12:
                ax = min(ax, (x - x0 + 0.5) / 12.0)
            if x >= x1 - 12:
                ax = min(ax, (x1 - x - 0.5) / 12.0)
            for y in range(yt, yb):
                if wall_shadow_top:
                    shad = 0.76 + 0.24 * min(1.0, (y - yt) / 16.0)
                else:
                    shad = 0.96 + 0.04 * ((y - yt) / max(1.0, yb - yt))
                rip = 1.0 + 0.02 * np.sin(y * 0.48 + x * 0.05)
                col = base_col * shad * rip
                ay = 1.0
                if y < yt + 4 and yt > 0:
                    ay = min(ay, (y - yt + 0.5) / 4.0)
                if y >= yb - 2 and yb < dh:
                    ay = min(ay, (yb - y - 0.5) / 2.0)
                a = ax * ay
                dst_arr[y, x] = dst_arr[y, x] * (1.0 - a) + col * a
        for _ in range(n_stars):
            sx = int(rng.integers(x0 + 20, x1 - 20))
            yt = int(round(y_min_fn(sx))) + 18
            yb = int(round(y_max_fn(sx))) - 10
            if yb > yt + 4:
                sy = int(rng.integers(yt, yb))
                br = float(rng.integers(110, 155))
                dst_arr[sy, sx] = dst_arr[sy, sx] * 0.35 + np.array([br, br + 8, min(255.0, br + 28)]) * 0.65
        dst_im.paste(Image.fromarray(np.clip(dst_arr, 0, 255).astype(np.uint8), mode="RGB").convert("RGBA"))

    # 1) NORTH 12 O'CLOCK: Completely remove golden doorway + old bridge + old flanking lanterns
    #    and join real cathedral brick wall, mossy planter, cool slate terrace, carved stone balustrade,
    #    and masonry moat wall in a true 2:1 isometric Sanctuary V-corner!
    y_n_planter_bot = lambda x: 53.0 + 0.5 * abs(x - 960.0)
    y_n_bal_top     = lambda x: 105.0 + 0.5 * abs(x - 960.0)
    y_n_wall_bot    = lambda x: 189.0 + 0.5 * abs(x - 960.0)

    # 1a) Upper dark-brick cathedral wall + straight mossy planter curb (x=814..850 & x=1070..1106)
    for step in range(1, 5):
        dx = 28.0 * step
        dy = -14.0 * step
        paste_diag_layer(
            canvas, base_im, 814, 850, dx, dy,
            lambda x: 0, lambda x: y_n_planter_bot(x) + 7,
            feather_l=6, feather_r=0, feather_y=2, clip_x=(842, 960),
        )
        paste_diag_layer(
            canvas, base_im, 1070, 1106, -dx, dy,
            lambda x: 0, lambda x: y_n_planter_bot(x) + 7,
            feather_l=0, feather_r=6, feather_y=2, clip_x=(960, 1078),
        )

    # 1b) Cool-slate diamond-tiled upper terrace walkway (pure cool donor x=776..816, zero lantern glow!)
    for step in range(1, 6):
        dx = 30.0 * step
        dy = -15.0 * step
        paste_diag_layer(
            canvas, base_im, 776, 816, dx, dy,
            lambda x: y_n_planter_bot(x) + 4, lambda x: y_n_bal_top(x) + 2,
            feather_l=8, feather_r=0, feather_y=3, clip_x=(808, 960),
        )
        paste_diag_layer(
            canvas, base_im, 1104, 1144, -dx, dy,
            lambda x: y_n_planter_bot(x) + 4, lambda x: y_n_bal_top(x) + 2,
            feather_l=0, feather_r=8, feather_y=3, clip_x=(960, 1112),
        )

    # 1c) Authentic carved stone balustrade + beveled molding + stone masonry moat wall
    paste_diag_layer(
        canvas, base_im, 720, 820, 100.0, -50.0,
        lambda x: y_n_bal_top(x) - 2, lambda x: y_n_wall_bot(x) + 4,
        feather_l=6, feather_r=0, feather_y=2, clip_x=(818, 920),
    )
    paste_diag_layer(
        canvas, base_im, 752, 820, 160.0, -80.0,
        lambda x: y_n_bal_top(x) - 2, lambda x: y_n_wall_bot(x) + 4,
        feather_l=8, feather_r=0, feather_y=2, clip_x=(912, 960),
    )
    paste_diag_layer(
        canvas, base_im, 1100, 1200, -100.0, -50.0,
        lambda x: y_n_bal_top(x) - 2, lambda x: y_n_wall_bot(x) + 4,
        feather_l=0, feather_r=6, feather_y=2, clip_x=(1000, 1102),
    )
    paste_diag_layer(
        canvas, base_im, 1100, 1168, -160.0, -80.0,
        lambda x: y_n_bal_top(x) - 2, lambda x: y_n_wall_bot(x) + 4,
        feather_l=0, feather_r=8, feather_y=2, clip_x=(960, 1008),
    )

    # Crisp 2px architectural miter corner edge at x=960
    bd_c = ImageDraw.Draw(canvas)
    bd_c.line([(960, 106), (960, 189)], fill=(33, 27, 43, 255), width=2)
    bd_c.line([(960, 0), (960, 14)], fill=(33, 27, 43, 255), width=2)

    # 1d) Seamless starry dark-indigo moat water below the new North V-wall down to North diamond apex
    fill_seamless_moat(
        canvas, base_im, 818, 1102,
        lambda x: y_n_wall_bot(x) - 1,
        lambda x: 288,
        [(780, 265, 830, 286), (1090, 265, 1140, 286)],
        seed=101, wall_shadow_top=True, n_stars=5,
    )

    # 2) SOUTH 6 O'CLOCK: Remove old bridge + old flanking lanterns, extend real SW & SE balustrades
    #    and outer diamond-tiled terrace seamlessly to a mitered 2:1 V-corner crowned by a cloned stone post!
    y_s_bal_top = lambda x: 1051.0 - 0.5 * abs(x - 960.0)

    for step in range(1, 7):
        dx = 26.0 * step
        dy = 13.0 * step
        paste_diag_layer(
            canvas, base_im, 774, 808, dx, dy,
            lambda x: y_s_bal_top(x) - 2, lambda x: 1080,
            feather_l=6, feather_r=0, feather_y=2, clip_x=(800, 960),
        )
        paste_diag_layer(
            canvas, base_im, 1112, 1146, -dx, dy,
            lambda x: y_s_bal_top(x) - 2, lambda x: 1080,
            feather_l=0, feather_r=6, feather_y=2, clip_x=(960, 1120),
        )

    fill_seamless_moat(
        canvas, base_im, 800, 1120,
        lambda x: 900,
        lambda x: y_s_bal_top(x) + 1,
        [(780, 912, 830, 952), (1090, 912, 1140, 952)],
        seed=202, wall_shadow_top=False, n_stars=5,
    )

    # Authentic hand-drawn stone corner post at South V-apex (x=960, exact 200px rhythm with x=760 & x=1160!)
    s_post = base_im.crop((744, 946, 778, 1002)).convert("RGBA")
    sp_w, sp_h = s_post.size
    sp_mask = Image.new("L", (sp_w, sp_h), 0)
    ImageDraw.Draw(sp_mask).polygon([
        (17, 1), (32, 8), (32, 15), (29, 17), (29, 52),
        (17, 55), (5, 52), (5, 17), (2, 15), (2, 8),
    ], fill=255)
    s_post.putalpha(sp_mask)
    canvas.alpha_composite(s_post, (960 - sp_w // 2, 1041))

    canvas.alpha_composite(wall_layer)
    canvas.alpha_composite(floor_rgba, (CX - RX, CY - RY))
    ImageDraw.Draw(canvas).polygon([p_n, p_e, p_s, p_w], outline=(33, 27, 43, 255), width=2)

    # ------------------------------------------------------------------
    # 2d. BUILD ALL 4 SEAMLESS 2:1 ISOMETRIC BRIDGES (NW, NE, SW, SE)!
    #     - Every bridge deck samples the EXACT SAME continuous hand-drawn
    #       Sanctuary slate tile texture (`sample_floor_world`) — ZERO tile seam
    #       and 100% tonal/material harmony with the Sanctuary floor!
    #     - Textured stone curbs & masonry walls (real pixel-art stone grain,
    #       NEVER flat solid PIL plastic fills!).
    #     - NW & NE get continuous antique-gold ceremonial runners from Clockface.
    #     - SW & SE connect seamlessly to the outer lantern-flanked landings with
    #       authentic 3D lantern foreground occlusion!
    # ------------------------------------------------------------------
    # Subtle stone pixel-grain multiplier derived from real Sanctuary stone tile (mean=1.0)
    grain_tile = np.array(raw_im.crop((610, 518, 706, 566)), dtype=np.float32).mean(axis=2)
    grain_tile = 0.88 + 0.24 * np.clip((grain_tile - grain_tile.min()) / max(1.0, grain_tile.max() - grain_tile.min()), 0.0, 1.0)
    gh_t, gw_t = grain_tile.shape

    def apply_stone_grain(layer_rgba: Image.Image) -> Image.Image:
        arr = np.array(layer_rgba, dtype=np.float32)
        a = arr[:, :, 3] > 0
        if not np.any(a):
            return layer_rgba
        yy_g, xx_g = np.mgrid[:H, :W]
        g = grain_tile[yy_g % gh_t, xx_g % gw_t]
        # Preserve crisp dark outlines (#211b2b) un-muddied
        is_dark_line = (arr[:, :, 0] < 48) & (arr[:, :, 1] < 44) & (arr[:, :, 2] < 62)
        apply_m = a & (~is_dark_line)
        arr[apply_m, :3] = np.clip(arr[apply_m, :3] * g[apply_m, None], 0, 255)
        return Image.fromarray(arr.astype(np.uint8), mode="RGBA")

    def composite_textured_deck(dst_rgba: Image.Image, poly: list[tuple[float, float]], edge_shadow_line: tuple[tuple[float, float], tuple[float, float]] | None = None) -> None:
        xs = [p[0] for p in poly]
        ys = [p[1] for p in poly]
        bx0, by0 = max(0, int(np.floor(min(xs))) - 2), max(0, int(np.floor(min(ys))) - 2)
        bx1, by1 = min(W, int(np.ceil(max(xs))) + 2), min(H, int(np.ceil(max(ys))) + 2)
        mask_im = Image.new("L", (bx1 - bx0, by1 - by0), 0)
        ImageDraw.Draw(mask_im).polygon([(p[0] - bx0, p[1] - by0) for p in poly], fill=255)
        yy_b, xx_b = np.mgrid[by0:by1, bx0:bx1]
        rgb_b = sample_floor_world(xx_b, yy_b)
        deck_rgba = Image.fromarray(np.dstack([rgb_b, np.array(mask_im, dtype=np.uint8)]), mode="RGBA")
        # Subtle contact shadow along the outer stair/landing seam so bridge & cathedral steps fuse naturally
        if edge_shadow_line is not None:
            sh = Image.new("RGBA", (bx1 - bx0, by1 - by0), (0, 0, 0, 0))
            sd = ImageDraw.Draw(sh)
            la = (edge_shadow_line[0][0] - bx0, edge_shadow_line[0][1] - by0)
            lb = (edge_shadow_line[1][0] - bx0, edge_shadow_line[1][1] - by0)
            sd.line([la, lb], fill=(24, 22, 38, 130), width=6)
            sd.line([la, lb], fill=(33, 27, 43, 210), width=2)
            sh_arr = np.array(sh, dtype=np.uint8)
            sh_arr[np.array(mask_im) == 0, 3] = 0
            deck_rgba.alpha_composite(Image.fromarray(sh_arr, mode="RGBA"))
        dst_rgba.alpha_composite(deck_rgba, (bx0, by0))

    def draw_textured_curb(br_layer: Image.Image, cp: list[tuple[float, float]], n_joints: int = 3) -> None:
        cl = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        cd = ImageDraw.Draw(cl)
        cd.polygon(cp, fill=(116, 120, 146, 255), outline=(33, 27, 43, 255))
        # Crisp stone highlight bevel along outer edge + inner shaded edge
        cd.line([cp[0], cp[3]], fill=(148, 152, 178, 255), width=2)
        cd.line([cp[1], cp[2]], fill=(92, 96, 122, 220), width=2)
        # Authentic stone block mortar joints along the curb matching Sanctuary coping rhythm
        for ji in range(1, n_joints + 1):
            t = ji / float(n_joints + 1)
            ja = (cp[0][0] + (cp[3][0] - cp[0][0]) * t, cp[0][1] + (cp[3][1] - cp[0][1]) * t)
            jb = (cp[1][0] + (cp[2][0] - cp[1][0]) * t, cp[1][1] + (cp[2][1] - cp[1][1]) * t)
            cd.line([ja, jb], fill=(33, 27, 43, 210), width=2)
        cd.polygon(cp, outline=(33, 27, 43, 255))
        br_layer.alpha_composite(apply_stone_grain(cl))

    # --- 2d-1. NW (Boss Departure) & NE (Sealed Door) Bridges ---
    def draw_upper_bridge(is_nw: bool) -> None:
        half_w_x = 68.0
        if is_nw:
            Q_mid = (608.0, 431.0)
            P_mid = (534.0, 394.0)
            ex, ey = 1.0, -0.5
            dx_s, dy_s = 1.0, 0.5
        else:
            Q_mid = (1312.0, 431.0)
            P_mid = (1386.0, 394.0)
            ex, ey = -1.0, -0.5
            dx_s, dy_s = -1.0, 0.5

        P1 = (P_mid[0] - ex * half_w_x, P_mid[1] - ey * half_w_x)
        P2 = (P_mid[0] + ex * half_w_x, P_mid[1] + ey * half_w_x)
        Q1 = (Q_mid[0] - ex * half_w_x, Q_mid[1] - ey * half_w_x)
        Q2 = (Q_mid[0] + ex * half_w_x, Q_mid[1] + ey * half_w_x)
        Q1_cop = (Q1[0] - dx_s * 10, Q1[1] - dy_s * 10)
        Q2_cop = (Q2[0] - dx_s * 10, Q2[1] - dy_s * 10)
        Q1_in = (Q1[0] + dx_s * 6, Q1[1] + dy_s * 6)
        Q2_in = (Q2[0] + dx_s * 6, Q2[1] + dy_s * 6)

        # 1) Textured bridge masonry underside wall strictly over moat water (clipped behind diamond coping!)
        side_layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        sd_b = ImageDraw.Draw(side_layer)
        wall_d = 32
        sd_b.line([(P1[0], P1[1] + wall_d + 4), (Q1[0], Q1[1] + wall_d + 4)], fill=(12, 16, 38, 165), width=9)
        side_poly = [(P1[0], P1[1] + 2), (Q1[0], Q1[1] + 2), (Q1[0], Q1[1] + wall_d), (P1[0], P1[1] + wall_d)]
        side_col = (68, 72, 96, 255) if is_nw else (56, 60, 84, 255)
        sd_b.polygon(side_poly, fill=side_col, outline=(33, 27, 43, 255))
        for ci, dy_m in enumerate((11, 22)):
            sd_b.line([(P1[0], P1[1] + dy_m), (Q1[0], Q1[1] + dy_m)], fill=(33, 27, 43, 225), width=2)
            sd_b.line([(P1[0], P1[1] + dy_m + 2), (Q1[0], Q1[1] + dy_m + 2)], fill=(86, 90, 116, 110), width=1)
        # Staggered vertical stone joints on bridge masonry wall
        for ji, t in enumerate((0.28, 0.62)):
            jx = P1[0] + (Q1[0] - P1[0]) * t
            jy = P1[1] + (Q1[1] - P1[1]) * t
            sd_b.line([(jx, jy + 2), (jx, jy + 11)], fill=(33, 27, 43, 210), width=2)
            sd_b.line([(jx, jy + 22), (jx, jy + wall_d)], fill=(33, 27, 43, 210), width=2)
        jx_m = P1[0] + (Q1[0] - P1[0]) * 0.45
        jy_m = P1[1] + (Q1[1] - P1[1]) * 0.45
        sd_b.line([(jx_m, jy_m + 11), (jx_m, jy_m + 22)], fill=(33, 27, 43, 210), width=2)
        sd_b.line([(P1[0] + dx_s * 8, P1[1] + wall_d + 1), (Q1[0] - dx_s * 6, Q1[1] + wall_d + 1)], fill=(120, 165, 215, 130), width=2)
        side_layer = apply_stone_grain(side_layer)
        sl_arr = np.array(side_layer, dtype=np.uint8)
        yy_s, xx_s = np.mgrid[:H, :W]
        y_cop = (CY - RY - 8.0) + 0.5 * np.abs(xx_s - CX)
        sl_arr[yy_s >= y_cop, 3] = 0
        canvas.alpha_composite(Image.fromarray(sl_arr, mode="RGBA"))

        # 2) Unified hand-drawn Sanctuary slate tile bridge deck (0.0px seam with diamond floor!)
        composite_textured_deck(canvas, [P1, P2, Q2_in, Q1_in], edge_shadow_line=(P1, P2))

        # 3) Continuous Antique-Gold Ceremonial Runner from Clockface (960, 595) straight to stair landing!
        runner_layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        rd = ImageDraw.Draw(runner_layer)
        rail_span = 50.0
        # Subtle warm-slate carpet tint along ceremonial path
        c_end = (CX, CY)
        poly_r = [
            (P_mid[0] - ex * rail_span, P_mid[1] - ey * rail_span),
            (P_mid[0] + ex * rail_span, P_mid[1] + ey * rail_span),
            (c_end[0] + ex * rail_span, c_end[1] + ey * rail_span),
            (c_end[0] - ex * rail_span, c_end[1] - ey * rail_span),
        ]
        rd.polygon(poly_r, fill=(94, 98, 126, 42))
        for sign in (-1.0, 1.0):
            ra = (P_mid[0] + sign * ex * rail_span + dx_s * 2, P_mid[1] + sign * ey * rail_span + dy_s * 2)
            rb = (c_end[0] + sign * ex * rail_span, c_end[1] + sign * ey * rail_span)
            rd.line([ra, rb], fill=(33, 27, 43, 120), width=5)
            rd.line([ra, rb], fill=(196, 168, 102, 195), width=2)
        canvas.alpha_composite(runner_layer)

        # 4) Textured stone side curbs mitering flush into Sanctuary coping!
        curb_w = 10.0
        curb_layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        c1 = [
            (P1[0] - ex * 2, P1[1] - ey * 2),
            (P1[0] + ex * curb_w, P1[1] + ey * curb_w),
            (Q1_cop[0] + ex * curb_w + dx_s * 6, Q1_cop[1] + ey * curb_w + dy_s * 6),
            (Q1_cop[0] - ex * 2 + dx_s * 6, Q1_cop[1] - ey * 2 + dy_s * 6),
        ]
        c2 = [
            (P2[0] - ex * curb_w, P2[1] - ey * curb_w),
            (P2[0] + ex * 2, P2[1] + ey * 2),
            (Q2_cop[0] + ex * 2 + dx_s * 6, Q2_cop[1] + ey * 2 + dy_s * 6),
            (Q2_cop[0] - ex * curb_w + dx_s * 6, Q2_cop[1] - ey * curb_w + dy_s * 6),
        ]
        draw_textured_curb(curb_layer, c1, n_joints=2)
        draw_textured_curb(curb_layer, c2, n_joints=2)
        canvas.alpha_composite(curb_layer)

    # --- 2d-2. SW & SE Bridges connecting Sanctuary diamond seamlessly to SW/SE lantern landings! ---
    def draw_lower_bridge(is_sw: bool) -> None:
        half_w_x = 62.0
        if is_sw:
            Q_mid = (627.0, 768.5)
            P_mid = (514.0, 825.0)
            ex, ey = 1.0, 0.5      # along SW diamond edge (down-right)
            dx_s, dy_s = -1.0, 0.5 # travel from diamond SW edge down-left to outer landing
        else:
            Q_mid = (1293.0, 768.5)
            P_mid = (1406.0, 825.0)
            ex, ey = -1.0, 0.5     # along SE diamond edge (down-left)
            dx_s, dy_s = 1.0, 0.5  # travel from diamond SE edge down-right to outer landing

        Q1 = (Q_mid[0] - ex * half_w_x, Q_mid[1] - ey * half_w_x)   # upper-outer edge (away from viewer)
        Q2 = (Q_mid[0] + ex * half_w_x, Q_mid[1] + ey * half_w_x)   # lower-inner edge (facing viewer -> visible wall!)
        P1 = (P_mid[0] - ex * half_w_x, P_mid[1] - ey * half_w_x)
        P2 = (P_mid[0] + ex * half_w_x, P_mid[1] + ey * half_w_x)
        # Extend deck 6px inside diamond floor to cleanly open the diamond coping & outline,
        # and 4px into outer landing curb so bridge deck fuses flush with the landing tiles!
        Q1_in = (Q1[0] - dx_s * 6, Q1[1] - dy_s * 6)
        Q2_in = (Q2[0] - dx_s * 6, Q2[1] - dy_s * 6)
        P1_out = (P1[0] + dx_s * 4, P1[1] + dy_s * 4)
        P2_out = (P2[0] + dx_s * 4, P2[1] + dy_s * 4)

        # 1) Erase the diamond's SW/SE underside wall strictly beneath the bridge opening so the moat water
        #    shows cleanly under the upper-left corner & the bridge's own underside wall turns cleanly at Q2!
        #    Actually the bridge deck + bridge lower-side wall naturally cover the old wall segment; we only need
        #    the bridge's own textured masonry underside wall along Q2 -> P2 (matching Sanctuary WALL_H=44)!
        side_layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        sd_b = ImageDraw.Draw(side_layer)
        # Water shadow along base of bridge side-wall
        for off_w, col_w in [(WALL_H + 10, (14, 18, 40, 125)), (WALL_H + 4, (18, 24, 50, 170))]:
            sd_b.line([(Q2[0], Q2[1] + off_w), (P2[0], P2[1] + off_w)], fill=col_w, width=9)
        side_poly = [
            (Q2[0], Q2[1] + 5),
            (P2[0], P2[1] + 5),
            (P2[0], P2[1] + 5 + WALL_H),
            (Q2[0], Q2[1] + 5 + WALL_H),
        ]
        # Match Sanctuary SE/SW wall shading (SW bridge side faces SE -> darker shade; SE bridge side faces SW -> lighter!)
        side_col = (58, 62, 86, 255) if is_sw else (70, 74, 98, 255)
        hi_col = (74, 78, 104, 120) if is_sw else (86, 92, 118, 120)
        sd_b.polygon(side_poly, fill=side_col, outline=(33, 27, 43, 255))
        for ci, dy_c in enumerate((13, 26, 39)):
            sd_b.line([(Q2[0], Q2[1] + 5 + dy_c), (P2[0], P2[1] + 5 + dy_c)], fill=(33, 27, 43, 235), width=2)
            sd_b.line([(Q2[0], Q2[1] + 7 + dy_c), (P2[0], P2[1] + 7 + dy_c)], fill=hi_col, width=1)
            y_t, y_b = 5 + (dy_c - 13), 5 + dy_c
            stagger = 0.12 if (ci % 2 == 0) else 0.28
            for t in (stagger, stagger + 0.34, stagger + 0.68):
                if t < 0.94:
                    jx = Q2[0] + (P2[0] - Q2[0]) * t
                    jy = Q2[1] + (P2[1] - Q2[1]) * t
                    sd_b.line([(jx, jy + y_t), (jx, jy + y_b)], fill=(33, 27, 43, 220), width=2)
        # Water contact ripples along base of bridge side-wall
        for t0, t1 in ((0.12, 0.42), (0.56, 0.86)):
            rx0, ry0 = Q2[0] + (P2[0] - Q2[0]) * t0, Q2[1] + (P2[1] - Q2[1]) * t0 + WALL_H + 7
            rx1, ry1 = Q2[0] + (P2[0] - Q2[0]) * t1, Q2[1] + (P2[1] - Q2[1]) * t1 + WALL_H + 7
            sd_b.line([(rx0, ry0), (rx1, ry1)], fill=(120, 165, 215, 130), width=2)
        # Crisp corner stone outline at Q2 where diamond wall turns onto bridge side wall
        sd_b.line([(Q2[0], Q2[1] + 5), (Q2[0], Q2[1] + 5 + WALL_H)], fill=(33, 27, 43, 255), width=2)
        canvas.alpha_composite(apply_stone_grain(side_layer))

        # 2) Unified hand-drawn Sanctuary slate tile bridge deck (0.0px seam with Sanctuary floor!)
        composite_textured_deck(canvas, [Q1_in, Q2_in, P2_out, P1_out], edge_shadow_line=(P1_out, P2_out))

        # 3) Textured beveled stone side curbs along BOTH bridge sides, mitering flush into Sanctuary coping!
        curb_w = 10.0
        curb_layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        Q1_c = (Q1[0] - dx_s * 2, Q1[1] - dy_s * 2)
        Q2_c = (Q2[0] - dx_s * 2, Q2[1] - dy_s * 2)
        P1_c = (P1[0] + dx_s * 2, P1[1] + dy_s * 2)
        P2_c = (P2[0] + dx_s * 2, P2[1] + dy_s * 2)
        c1 = [
            (Q1_c[0] - ex * 2, Q1_c[1] - ey * 2),
            (Q1_c[0] + ex * curb_w, Q1_c[1] + ey * curb_w),
            (P1_c[0] + ex * curb_w, P1_c[1] + ey * curb_w),
            (P1_c[0] - ex * 2, P1_c[1] - ey * 2),
        ]
        c2 = [
            (Q2_c[0] - ex * curb_w, Q2_c[1] - ey * curb_w),
            (Q2_c[0] + ex * 2, Q2_c[1] + ey * 2),
            (P2_c[0] + ex * 2, P2_c[1] + ey * 2),
            (P2_c[0] - ex * curb_w, P2_c[1] - ey * curb_w),
        ]
        draw_textured_curb(curb_layer, c1, n_joints=3)
        draw_textured_curb(curb_layer, c2, n_joints=3)
        canvas.alpha_composite(curb_layer)

        # 4) 3D Lantern Foreground Occlusion: re-composite the two flanking outer landing lanterns from `base_im`
        #    cleanly ON TOP of the bridge edges, stripping any dark-blue moat halo pixels around the roof!
        def restore_lantern_box(lx0: int, ly0: int, lx1: int, ly1: int) -> None:
            lc = base_im.crop((lx0, ly0, lx1, ly1)).convert("RGBA")
            lw, lh = lc.size
            lmask = Image.new("L", (lw, lh), 0)
            cx_l = lw // 2
            ImageDraw.Draw(lmask).polygon([
                (cx_l, 4),            # spire tip
                (cx_l + 18, 26),      # roof right eave
                (cx_l + 16, 66),      # lantern body right
                (cx_l + 27, 74),      # pedestal cap right
                (cx_l + 27, 86),      # pedestal cap lower right
                (cx_l + 24, 90),      # pedestal shaft right top
                (cx_l + 24, lh - 12), # pedestal base right
                (cx_l, lh - 2),       # pedestal bottom V
                (cx_l - 24, lh - 12), # pedestal base left
                (cx_l - 24, 90),      # pedestal shaft left top
                (cx_l - 27, 86),      # pedestal cap lower left
                (cx_l - 27, 74),      # pedestal cap left
                (cx_l - 16, 66),      # lantern body left
                (cx_l - 18, 26),      # roof left eave
            ], fill=255)
            # Strip any dark-blue moat water pixels that sit outside the dark roof outline in upper half
            la = np.array(lc, dtype=np.uint8)
            ma = np.array(lmask, dtype=np.uint8)
            yy_l, xx_l = np.mgrid[:lh, :lw]
            r_l, g_l, b_l = la[:, :, 0].astype(int), la[:, :, 1].astype(int), la[:, :, 2].astype(int)
            # Moat water is distinctly deep indigo-blue (B significantly higher than R & G, dark R)
            is_moat_halo = (yy_l < 76) & (b_l > r_l + 16) & (b_l > g_l + 10) & (r_l < 58) & (np.abs(xx_l - cx_l) > 8)
            ma[is_moat_halo] = 0
            la[:, :, 3] = ma
            canvas.alpha_composite(Image.fromarray(la, mode="RGBA"), (lx0, ly0))

        if is_sw:
            restore_lantern_box(398, 704, 464, 834)  # Upper-left SW cyan lantern
            restore_lantern_box(562, 792, 628, 924)  # Lower-right SW warm-white lantern (stands IN FRONT of bridge wall!)
        else:
            restore_lantern_box(1456, 704, 1522, 834)  # Upper-right SE golden lantern
            restore_lantern_box(1292, 792, 1358, 924)  # Lower-left SE cyan lantern (stands IN FRONT of bridge wall!)

    draw_upper_bridge(is_nw=True)   # NW Boss Departure Bridge!
    draw_upper_bridge(is_nw=False)  # NE Sealed-Door Bridge!
    draw_lower_bridge(is_sw=True)   # SW Sanctuary Courtyard Bridge!
    draw_lower_bridge(is_sw=False)  # SE Sanctuary Courtyard Bridge!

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

    # North Sacred Apex: Constellation Pedestal Orb centered at North vertex, flanked symmetrically by
    # 4 spotless Blue Memorial Flowerbeds (2 upper-NW + 2 upper-NE — completely clearing the NW & NE bridges!)
    add("constellation_orb", "prop_constellation_orb", 960, 366, "station", "별자리 조율대 (루트/특성 변경)", interactable=True)
    add("flowerbed_1", "prop_flowerbed_nw", 796, 386, "memorial", "푸른 헌화 화단 1 (잠든 선배 영웅)")
    add("flowerbed_2", "prop_flowerbed_nw", 860, 354, "memorial", "푸른 헌화 화단 2 (잠든 선배 영웅)")
    add("flowerbed_3", "prop_flowerbed_ne", 1060, 354, "memorial", "푸른 헌화 화단 3 (잠든 선배 영웅)")
    add("flowerbed_4", "prop_flowerbed_ne", 1124, 386, "memorial", "푸른 헌화 화단 4 (잠든 선배 영웅)")

    # SW Wing: 4 OPEN Stasis Coffins (V~VIII시 — 2+2 cleanly flanking the SW Courtyard Bridge!)
    sw_open_pts = [
        (472, 650),
        (534, 681),
        (752, 790),
        (818, 823),
    ]
    for i, (ox, oy) in enumerate(sw_open_pts, 1):
        add(f"coffin_open_{i}", "prop_coffin_open_sw", ox, oy, "coffin_open", f"열린 수정관 {i} (각성한 원정대)")

    # SE Wing: 4 CLOTH-DRAPED CLOSED Stasis Coffins (IX~XII시 — 2+2 cleanly flanking the SE Courtyard Bridge!)
    se_closed_pts = [
        (1448, 650),
        (1386, 681),
        (1168, 790),
        (1102, 823),
    ]
    for i, (cx_c, cy_c) in enumerate(se_closed_pts, 1):
        add(f"coffin_closed_{i}", "prop_coffin_closed_se", cx_c, cy_c, "coffin_closed", f"천 덮인 닫힌 수정관 {i} (잠든 4영웅)")

    # East Training Courtyard: Straw Practice Dummy centered cleanly in East training ring (clear of SE coffins!)
    add("practice_dummy", "prop_practice_dummy", 1522, 584, "station", "전투 연습 허수아비", interactable=True)

    # NE Sealed Archway: Removable Wooden Plank Barricade nailed cleanly into NE stone arch jambs!
    add("wooden_barricade_ne", "prop_wooden_barricade_ne", 1508, 314, "barricade", "막힌 동북쪽 문 (나무판자 바리케이드)")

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
