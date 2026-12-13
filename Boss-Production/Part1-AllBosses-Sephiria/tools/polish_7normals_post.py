"""
Precision pixel-art polish pass for the 7 confirmed Part 1 Normal boss sprites (96x96).
Automatically invoked during export so re-building NEVER loses these hand-crafted fixes:
  1. S1 Guardian (Prop E) BR   : Graft horizontally flipped crisp FR twin-banded mace head onto BR shaft (100% match!).
  2. S2 Flora (Prop C) FR & BR : Clean FR glass panel smudges + smooth hem; rebuild BR into a true CLOSED back dome skirt w/ bow!
  3. S4 Marionette (Prop D) BR : Sculpt royal plum-navy / violet velvet gloved backs-of-hands (손등) matching her opera outfit.
  4. S5 Justitia (Prop C) FR/BR: Draw unbroken pixel-exact golden V-chains from inside hook directly onto pan rims!
  5. S6-B Omega (Prop A) BR    : Fill hollow ring hole at spearhead base to match solid gold-brass FR spearhead.
"""
from __future__ import annotations

import numpy as np
from PIL import Image, ImageDraw

OUTLINE = (35, 29, 44, 255)


def polish_s1_back_mace(fr_im: Image.Image, br_im: Image.Image) -> Image.Image:
    """Graft the crisp horizontally flipped FR twin-banded stone-iron mace head onto S1 BR shaft."""
    out = br_im.convert("RGBA").copy()
    fr = fr_im.convert("RGBA")

    # 1) Clear old muddy BR mace head area (x=65..82, y=67..85), keeping shaft at (64..69, 62..69) intact
    arr_out = np.array(out)
    arr_out[68:86, 65:83] = (0, 0, 0, 0)
    out = Image.fromarray(arr_out, "RGBA")

    # 2) Extract clean FR mace head (x=14..29, y=66..84) and mirror horizontally!
    fr_arr = np.array(fr)
    mh = fr_arr[66:85, 14:30].copy()  # (19, 16, 4)
    # Trim any boot pixel near bottom-right corner of crop if present (x_local>=14, y_local>=13)
    mh[13:, 14:] = (0, 0, 0, 0)
    mh_flip = mh[:, ::-1, :].copy()

    # Subtle cool back-view shade (0.95x) so it blends naturally with BR lighting while keeping 100% crisp facets
    fg = mh_flip[:, :, 3] > 0
    lum = 0.299 * mh_flip[:, :, 0] + 0.587 * mh_flip[:, :, 1] + 0.114 * mh_flip[:, :, 2]
    non_out = fg & (lum > 55)
    mh_flip[non_out, 0] = np.clip(np.rint(mh_flip[non_out, 0] * 0.94), 0, 255).astype(np.uint8)
    mh_flip[non_out, 1] = np.clip(np.rint(mh_flip[non_out, 1] * 0.94), 0, 255).astype(np.uint8)
    mh_flip[non_out, 2] = np.clip(np.rint(mh_flip[non_out, 2] * 0.96), 0, 255).astype(np.uint8)

    # 3) Composite cleanly onto BR shaft at (x=65, y=67)
    patch = Image.fromarray(mh_flip, "RGBA")
    out.alpha_composite(patch, (65, 67))

    # 4) Seamlessly bridge the dark steel shaft into the top collar of the mace head (x=66..70, y=66..70)
    d = ImageDraw.Draw(out)
    d.line([(66, 65), (69, 69)], fill=(96, 88, 102, 255), width=2)
    d.point((67, 66), fill=(138, 130, 142, 255))
    d.point((68, 68), fill=(138, 130, 142, 255))
    d.line([(65, 66), (67, 69)], fill=OUTLINE, width=1)
    d.line([(68, 65), (70, 68)], fill=OUTLINE, width=1)
    return out


def polish_s2_front_skirt(im: Image.Image) -> Image.Image:
    """Clean stray black smudges inside S2 Flora Prop C glass skirt panels & smooth curved gold hem."""
    out = im.convert("RGBA").copy()
    arr = np.array(out)
    d = ImageDraw.Draw(out)

    GLASS_HI = (176, 224, 222, 255)
    GLASS_LT = (142, 198, 200, 255)
    GLASS_DK = (68, 114, 128, 255)
    GOLD_LT  = (216, 178, 112, 255)
    GOLD_MD  = (176, 132, 78, 255)

    for y in range(64, 74):
        for x in range(35, 43):
            r, g, b, a = arr[y, x]
            if a > 0 and (int(r) + int(g) + int(b)) < 210:
                out.putpixel((x, y), GLASS_LT if x <= 39 else GLASS_HI)
    d.line([(36, 65), (39, 68)], fill=GLASS_HI, width=1)
    d.line([(37, 69), (40, 72)], fill=GLASS_LT, width=1)
    d.point((38, 66), fill=(214, 240, 236, 255))

    for y in range(64, 72):
        for x in range(46, 51):
            r, g, b, a = arr[y, x]
            if a > 0 and (int(r) + int(g) + int(b)) < 200:
                out.putpixel((x, y), GLASS_LT if x >= 48 else GOLD_MD)
    d.line([(48, 65), (50, 69)], fill=GLASS_HI, width=1)

    arr2 = np.array(out)
    arr2[85:88, :] = (0, 0, 0, 0)
    arr2[82:85, 22:27] = (0, 0, 0, 0)
    arr2[82:85, 62:67] = (0, 0, 0, 0)
    out = Image.fromarray(arr2, "RGBA")
    d = ImageDraw.Draw(out)

    hem_curve = [
        (27, 81), (29, 82), (32, 83), (36, 84), (44, 84), (52, 84), (56, 83), (59, 82), (61, 81)
    ]
    d.line([(x, y - 1) for x, y in hem_curve], fill=GLASS_DK, width=1)
    d.line(hem_curve, fill=GOLD_MD, width=1)
    for gx in (31, 37, 44, 51, 57):
        gy = 83 if gx in (31, 57) else 84
        d.point((gx, gy), fill=GOLD_LT)
    d.line([(x, y + 1) for x, y in hem_curve], fill=OUTLINE, width=1)
    d.line([(26, 80), (27, 82)], fill=OUTLINE, width=1)
    d.line([(62, 80), (61, 82)], fill=OUTLINE, width=1)
    return out


def polish_s2_back_skirt(im: Image.Image) -> Image.Image:
    """
    Transform S2 Flora Prop C back_right skirt into a TRUE CLOSED BACK crystal-greenhouse crinoline dome!
    Eliminates the front parted-overskirt opening on her back and replaces it with:
      - Continuous unbroken lower dark-teal glass band curving across the back dome
      - Symmetrical arched ice-teal glass panels & radiating antique-gold greenhouse ribs
      - Graceful rear waist bustle bow/ribbon
      - Smooth curved gold-trimmed lower hem
    """
    out = im.convert("RGBA").copy()
    arr = np.array(out)

    GLASS_SP = (212, 240, 236, 255)
    GLASS_HI = (172, 222, 220, 255)
    GLASS_LT = (138, 196, 198, 255)
    GLASS_MD = (98, 158, 166, 255)
    GLASS_SH = (72, 122, 134, 255)
    BAND_DK  = (46, 74, 86, 255)
    BAND_MD  = (62, 98, 110, 255)
    GOLD_HI  = (224, 188, 124, 255)
    GOLD_MD  = (178, 134, 80, 255)
    GOLD_DK  = (124, 88, 52, 255)

    # Preserve shears sticking out to the right (x>=53, y=54..66) cleanly!
    shears_save = arr[52:69, 53:72].copy()

    # Build clean symmetrical closed dome silhouette mask for y=53..84 centered at cx=42.5
    H, W = arr.shape[:2]
    dome = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    dd = ImageDraw.Draw(dome)

    # Closed continuous bell/crinoline dome polygon matching BR waist (x=35..50, y=53) to hem (x=24..60, y=82)
    dome_pts = [
        (36, 53), (49, 53),
        (53, 57), (57, 63), (59, 70), (60, 77), (59, 81),
        (55, 83), (49, 84), (42, 84), (36, 84), (30, 83), (26, 81),
        (24, 77), (26, 70), (28, 63), (32, 57),
    ]
    dd.polygon(dome_pts, fill=GLASS_MD, outline=OUTLINE)

    dome_arr = np.array(dome)
    dmask = dome_arr[:, :, 3] > 0

    # Paint smooth cylindrical 3D back-dome ice-teal glass shading + unbroken curved horizontal greenhouse bands!
    for y in range(54, 84):
        xs = np.where(dmask[y])[0]
        if len(xs) < 4:
            continue
        xl, xr = int(xs[0]) + 1, int(xs[-1]) - 1
        span = max(1, xr - xl)
        for x in range(xl, xr + 1):
            u = (x - xl) / span  # 0 (left) -> 1 (right)
            # Gentle downward dome curve toward center back (u=0.5)
            curve_y = y - 2.0 * (1.0 - (2.0 * u - 1.0) ** 2)

            # Base cylindrical glass shading (lit from upper-left!)
            if u < 0.16:
                col = GLASS_MD
            elif u < 0.42:
                col = GLASS_HI if curve_y < 69 else GLASS_LT
            elif u < 0.68:
                col = GLASS_LT if curve_y < 70 else GLASS_MD
            elif u < 0.86:
                col = GLASS_MD
            else:
                col = GLASS_SH

            # Upper subtle gold horizontal dome ring at curve_y ~ 58.5
            if 58.0 <= curve_y <= 59.1:
                col = GOLD_MD if u < 0.72 else GOLD_DK
            # Unbroken lower dark-teal crystal-greenhouse sash band across the FULL back dome (curve_y 71.5..75.2)!
            elif 71.2 <= curve_y <= 72.1:
                col = GOLD_MD if u < 0.72 else GOLD_DK
            elif 72.1 < curve_y <= 75.0:
                col = BAND_MD if (0.18 < u < 0.62) else BAND_DK
            elif 75.0 < curve_y <= 75.9:
                col = GOLD_DK
            # Lower glass hem band below the dark band (curve_y 76..80)
            elif 75.9 < curve_y <= 79.8:
                col = GLASS_LT if (0.20 < u < 0.56) else (GLASS_MD if u < 0.80 else GLASS_SH)
            # Continuous curved gold lower hem trim
            elif curve_y > 79.8:
                col = GOLD_HI if (0.25 < u < 0.55 and (x % 3 == 0)) else (GOLD_MD if u < 0.78 else GOLD_DK)

            dome_arr[y, x] = col

    dome = Image.fromarray(dome_arr, "RGBA")
    dd = ImageDraw.Draw(dome)

    # 3 symmetrical curved gold greenhouse arch ribs radiating smoothly from rear waist down to hem!
    for rib_u, col_r in [(0.26, GOLD_MD), (0.50, GOLD_MD), (0.74, GOLD_DK)]:
        prev = None
        for y in range(54, 83):
            xs = np.where(dmask[y])[0]
            if len(xs) < 4:
                continue
            rx = int(round(xs[0] + 1 + (xs[-1] - xs[0] - 2) * rib_u))
            if prev is not None:
                dd.line([prev, (rx, y)], fill=col_r, width=1)
            prev = (rx, y)
            if y in (61, 67, 78) and rib_u < 0.6:
                dd.point((rx, y), fill=GOLD_HI)

    # Crisp diagonal glass specular reflections on the closed back panels (left-center & center-right)
    dd.line([(33, 62), (36, 66)], fill=GLASS_SP, width=1)
    dd.line([(35, 63), (37, 66)], fill=GLASS_HI, width=1)
    dd.line([(45, 62), (48, 66)], fill=GLASS_HI, width=1)
    dd.point((46, 63), fill=GLASS_SP)

    # Graceful rear waist bustle bow & ribbon tails at small of her back (x=37..48, y=51..61)!
    dd.polygon([(38, 52), (42, 54), (37, 56)], fill=GOLD_HI, outline=OUTLINE)
    dd.polygon([(47, 52), (43, 54), (48, 56)], fill=GOLD_MD, outline=OUTLINE)
    dd.rectangle([41, 53, 44, 55], fill=GOLD_HI, outline=OUTLINE)
    dd.line([(41, 56), (39, 61)], fill=GOLD_MD, width=1)
    dd.line([(44, 56), (46, 61)], fill=GOLD_DK, width=1)

    # Clear old skirt pixels (y>=53) on BR and composite the new true closed back dome!
    arr[53:88, 22:65] = (0, 0, 0, 0)
    out = Image.fromarray(arr, "RGBA")
    out.alpha_composite(dome)

    # Restore original shears cleanly on the right side (x>=53, y=52..68)
    s_arr = np.array(out)
    # Keep shears pixels strictly outside/over right edge (white/ivory/gold blades of shears)
    for dy in range(shears_save.shape[0]):
        for dx in range(shears_save.shape[1]):
            r, g, b, a = shears_save[dy, dx]
            if a == 0:
                continue
            gx, gy = 53 + dx, 52 + dy
            # Restore shear blade/outline pixels extending out on right (x>=55 or bright ivory shear blade)
            if gx >= 56 or (int(r) > 195 and int(g) > 180 and int(b) > 150) or (gx >= 53 and gy <= 60):
                s_arr[gy, gx] = (r, g, b, a)
    return Image.fromarray(s_arr, "RGBA")


def polish_s4_back_hands(im: Image.Image) -> Image.Image:
    """Sculpt royal plum-navy / violet velvet gloved backs-of-hands (손등) matching Marionette's opera outfit."""
    out = im.convert("RGBA").copy()
    d = ImageDraw.Draw(out)

    # Deep royal plum-navy & violet velvet glove palette matching her opera cloak & sleeves!
    GLOVE_HI = (94, 72, 128, 255)   # royal violet highlight on dorsal back-of-hand
    GLOVE_MD = (62, 48, 92, 255)    # deep opera navy-violet body
    GLOVE_SH = (42, 33, 66, 255)    # deep indigo shadow
    GOLD_HI  = (224, 184, 114, 255)
    GOLD_MD  = (176, 130, 78, 255)

    def draw_velvet_back_hand(cx: int, cy: int, flip_x: bool = False, small: bool = False):
        if not small:
            # Gold-trimmed cuff at wrist
            d.rectangle([cx - 2, cy + 2, cx + 2, cy + 3], fill=GLOVE_SH, outline=OUTLINE)
            d.line([(cx - 1, cy + 2), (cx + 1, cy + 2)], fill=GOLD_HI, width=1)
            # Sleek 5x4 royal violet-navy gloved back-of-hand (손등) gripping crossbar from behind!
            d.rectangle([cx - 2, cy - 2, cx + 2, cy + 1], fill=GLOVE_MD, outline=OUTLINE)
            d.point((cx - 2, cy - 2), fill=(0, 0, 0, 0))
            d.point((cx + 2, cy - 2), fill=(0, 0, 0, 0))
            d.rectangle([cx - 1, cy - 1, cx + 1, cy], fill=GLOVE_HI)
            d.point((cx + (1 if not flip_x else -1), cy), fill=GLOVE_MD)
            # Delicate gold embroidery dot on center back-of-hand
            d.point((cx, cy), fill=GOLD_MD)
        else:
            # Lower arms: royal navy-violet velvet glove back-of-hand + gold wrist accent
            d.rectangle([cx - 2, cy - 1, cx + 2, cy + 1], fill=GLOVE_MD, outline=OUTLINE)
            d.line([(cx - 1, cy), (cx + 1, cy)], fill=GLOVE_HI, width=1)
            d.point((cx - (2 if not flip_x else -2), cy), fill=GOLD_HI)

    draw_velvet_back_hand(31, 35, flip_x=False, small=False)
    draw_velvet_back_hand(63, 35, flip_x=True,  small=False)
    draw_velvet_back_hand(27, 52, flip_x=False, small=True)
    draw_velvet_back_hand(67, 52, flip_x=True,  small=True)
    return out


def polish_s5_scale_strings(im: Image.Image, is_front: bool) -> Image.Image:
    """Draw unbroken pixel-exact golden V-chains starting INSIDE each hook and ending DIRECTLY ON each pan rim."""
    out = im.convert("RGBA").copy()

    STR_HI = (244, 214, 134, 255)
    STR_MD = (196, 150, 78, 255)

    def draw_connected_chain(p0: tuple[int, int], p1: tuple[int, int]):
        x0, y0 = p0
        x1, y1 = p1
        steps = max(abs(x1 - x0), abs(y1 - y0), 1)
        for i in range(steps + 1):
            t = i / steps
            x = int(round(x0 + (x1 - x0) * t))
            y = int(round(y0 + (y1 - y0) * t))
            col = STR_HI if (i % 2 == 0) else STR_MD
            out.putpixel((x, y), col)

    if is_front:
        # Verified directly from ASCII pixel map:
        # Left hook (35, 41) -> pan left rim (31, 51) & right rim (40, 51)
        draw_connected_chain((35, 41), (31, 51))
        draw_connected_chain((35, 41), (40, 51))
        # Right hook (61, 42) -> pan left rim (57, 51) & right rim (65, 51)
        draw_connected_chain((61, 42), (57, 51))
        draw_connected_chain((61, 42), (65, 51))
    else:
        # Back view verified from ASCII pixel map:
        # Left hook (35, 42) -> pan left rim (31, 51) & right rim (39, 51)
        draw_connected_chain((35, 42), (31, 51))
        draw_connected_chain((35, 42), (39, 51))
        # Right hook (61, 42) -> pan left rim (57, 51) & right rim (65, 51)
        draw_connected_chain((61, 42), (57, 51))
        draw_connected_chain((61, 42), (65, 51))

    return out


def polish_s6b_back_spear(im: Image.Image) -> Image.Image:
    """Fill the hollow dark/transparent hole inside Stage 6-B Omega Prop A back_right spearhead socket."""
    out = im.convert("RGBA").copy()
    d = ImageDraw.Draw(out)

    GOLD_HI = (228, 194, 134, 255)
    GOLD_MD = (182, 136, 86, 255)
    GOLD_DK = (132, 94, 62, 255)
    BLADE_LT = (232, 220, 200, 255)

    d.rectangle([68, 36, 71, 39], fill=GOLD_MD)
    d.point((69, 36), fill=GOLD_HI)
    d.point((70, 36), fill=BLADE_LT)
    d.point((69, 37), fill=GOLD_HI)
    d.point((70, 37), fill=GOLD_HI)
    d.point((68, 38), fill=GOLD_DK)
    d.point((71, 39), fill=GOLD_DK)
    return out


def polish_s1_back_mace_thickness(br_im: Image.Image) -> Image.Image:
    """
    Match S1 Prop E back_right mace head thickness & volume cleanly to FR (~16x18, ~215px)
    while preserving 100% of its true 3D rear-perspective collar & twin iron bands via exact-palette 4x resampling.
    """
    out = br_im.convert("RGBA").copy()
    arr = np.array(out)
    H, W = arr.shape[:2]

    # Isolate strictly the mace head below the shaft neck (polygon excluding boot at x<=66, y>=78)
    mask_im = Image.new("L", (W, H), 0)
    ImageDraw.Draw(mask_im).polygon([(66, 68), (82, 68), (82, 86), (69, 86), (65, 78)], fill=255)
    mhead = (arr[:, :, 3] > 0) & (np.array(mask_im) > 0)

    # Extract mace head patch & clear it from base
    head_arr = np.zeros_like(arr)
    head_arr[mhead] = arr[mhead]
    # Keep shaft pixels intact at (x<=69, y<=70)
    base_arr = arr.copy()
    base_arr[mhead] = (0, 0, 0, 0)

    # Strip outer dark outline before anisotropic scaling so final 1px outline stays razor-crisp!
    a = head_arr[:, :, 3] > 0
    edge = np.zeros_like(a)
    edge[1:, :] |= ~a[:-1, :]; edge[:-1, :] |= ~a[1:, :]
    edge[:, 1:] |= ~a[:, :-1]; edge[:, :-1] |= ~a[:, 1:]
    lum = 0.299 * head_arr[:, :, 0] + 0.587 * head_arr[:, :, 1] + 0.114 * head_arr[:, :, 2]
    core = head_arr.copy()
    core[a & edge & (lum < 58)] = (0, 0, 0, 0)

    # Transform in 4x subpixel grid around mace collar anchor (70.0, 71.0), shaft axis angle = +34 deg from +Y
    # Local coords: u = perpendicular (width/diameter), v = along shaft (length)
    cx, cy = 70.0, 71.0
    ang = np.radians(34.0)  # shaft points down-right (+sin, +cos)
    ca, sa = float(np.cos(ang)), float(np.sin(ang))
    su, sv = 1.18, 0.90  # +18% wider diameter, -10% more compact length to match FR's chunky cylinder!

    yy, xx = np.mgrid[64:87, 62:85]
    out_head = np.zeros_like(arr)
    # 4x4 supersampled majority-vote exact palette sampling!
    offs = np.array([-0.375, -0.125, 0.125, 0.375])
    for y in range(64, 87):
        for x in range(62, 85):
            cols = []
            for oy in offs:
                for ox in offs:
                    dx = (x + ox) - cx
                    dy = (y + oy) - cy
                    # Project onto local (u, v): v along (sa, ca), u along (ca, -sa)
                    u = dx * ca - dy * sa
                    v = dx * sa + dy * ca
                    # Inverse scale
                    u0 = u / su
                    v0 = v / sv
                    sx = int(round(cx + u0 * ca + v0 * sa))
                    sy = int(round(cy - u0 * sa + v0 * ca))
                    if 0 <= sx < W and 0 <= sy < H and core[sy, sx, 3] > 0:
                        cols.append(tuple(int(c) for c in core[sy, sx]))
            if len(cols) >= 7:
                # Exact mode color (zero anti-aliasing blur!)
                out_head[y, x] = max(set(cols), key=cols.count)

    # Re-apply crisp 1px #231d2c outline around scaled mace head
    ha = out_head[:, :, 3] > 0
    dil = np.zeros_like(ha)
    dil[1:, :] |= ha[:-1, :]; dil[:-1, :] |= ha[1:, :]
    dil[:, 1:] |= ha[:, :-1]; dil[:, :-1] |= ha[:, 1:]
    out_head[dil & (~ha)] = OUTLINE

    # Composite cleanly over base_arr (putting shaft & right boot/leg pixels cleanly intact!)
    res = Image.fromarray(base_arr, "RGBA")
    res.alpha_composite(Image.fromarray(out_head, "RGBA"))
    # Restore right shaft connection cleanly on top (x=66..71, y=66..71)
    r_arr = np.array(res)
    shaft_keep = (arr[:, :, 3] > 0) & (np.arange(H)[:, None] >= 65) & (np.arange(H)[:, None] <= 71) & (np.arange(W)[None, :] >= 65) & (np.arange(W)[None, :] <= 70)
    r_arr[shaft_keep] = arr[shaft_keep]
    return Image.fromarray(r_arr, "RGBA")


def apply_normal_polish(slug: str, fr_im: Image.Image, br_im: Image.Image) -> tuple[Image.Image, Image.Image]:
    """Applies boss-specific precision pixel polishes to (front_right, back_right) Normal sprites."""
    if slug == "s1_guardian":
        br_im = polish_s1_back_mace_thickness(br_im)
    elif slug == "s2_flora":
        fr_im = polish_s2_front_skirt(fr_im)
    elif slug == "s4_marionette":
        br_im = polish_s4_back_hands(br_im)
    elif slug == "s5_justitia":
        fr_im = polish_s5_scale_strings(fr_im, is_front=True)
        br_im = polish_s5_scale_strings(br_im, is_front=False)
    elif slug == "s6_omega":
        br_im = polish_s6b_back_spear(br_im)
    return fr_im, br_im
