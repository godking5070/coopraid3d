"""
Precision pixel-art polish pass for the 7 confirmed Part 1 Normal boss sprites (96x96).
Automatically invoked during export so re-building NEVER loses these hand-crafted fixes:
  1. S1 Guardian (Prop E) BR  : Sculpt crisp 3D twin-banded iron-stone smasher mace rear face.
  2. S2 Flora (Prop C) FR     : Clean dark smudges inside glass skirt panels & smooth curved gold hem.
  3. S4 Marionette (Prop D) BR: Sculpt clear ivory-porcelain & gold-cuffed backs-of-hands (손등) gripping crossbars.
  4. S5 Justitia (Prop C) FR/BR: Draw crisp golden V-shaped suspension strings connecting scale hooks to pans.
  5. S6-B Omega (Prop A) BR   : Fill hollow ring hole at spearhead base to match solid gold-brass FR spearhead.
"""
from __future__ import annotations

import numpy as np
from PIL import Image, ImageDraw

OUTLINE = (35, 29, 44, 255)


def polish_s1_back_mace(im: Image.Image) -> Image.Image:
    """Sculpt crisp 3D twin-banded stone-iron mace head on Stage 1 Prop E back_right."""
    out = im.convert("RGBA").copy()
    d = ImageDraw.Draw(out)

    STONE_HI = (196, 188, 180, 255)
    STONE_MD = (146, 138, 140, 255)
    STONE_SH = (108, 100, 110, 255)
    IRON_DK  = (62, 56, 70, 255)
    IRON_MD  = (92, 86, 98, 255)
    GOLD_RV  = (204, 168, 108, 255)

    # Clear muddy flat-grey lower cap area inside the mace outline (x=67..79, y=69..83) and re-sculpt cleanly
    # Upper cylindrical bevel & stone shoulder
    d.polygon([(68, 69), (74, 69), (77, 73), (71, 75), (67, 72)], fill=STONE_MD)
    d.line([(69, 69), (74, 70)], fill=STONE_HI, width=1)
    d.line([(68, 71), (73, 72)], fill=STONE_HI, width=1)

    # First dark iron collar band with metallic sheen
    d.line([(67, 73), (75, 71)], fill=IRON_DK, width=2)
    d.point((70, 72), fill=IRON_MD)
    d.point((73, 71), fill=GOLD_RV)

    # Mid stone body facet between the two iron bands
    d.polygon([(67, 75), (76, 72), (79, 76), (72, 79), (68, 78)], fill=STONE_SH)
    d.line([(69, 75), (75, 73)], fill=STONE_MD, width=1)
    d.line([(70, 76), (76, 74)], fill=STONE_HI, width=1)

    # Second dark iron band framing the rear octagonal end-cap
    d.line([(69, 79), (78, 75)], fill=IRON_DK, width=2)
    d.point((73, 77), fill=GOLD_RV)
    d.point((76, 76), fill=IRON_MD)

    # Sculpted rear octagonal stone end-cap (clean 3D bevel + recessed center plate!)
    d.polygon([(71, 79), (78, 76), (79, 80), (76, 82), (72, 82)], fill=STONE_SH)
    d.line([(72, 79), (77, 77)], fill=STONE_MD, width=1)
    d.rectangle([73, 79, 76, 80], fill=STONE_MD)
    d.point((74, 79), fill=STONE_HI)
    # Crisp dark outline along outer lower rim
    d.line([(70, 82), (76, 83), (79, 81), (79, 76)], fill=OUTLINE, width=1)
    return out


def polish_s2_front_skirt(im: Image.Image) -> Image.Image:
    """Clean stray black smudges inside S2 Flora Prop C glass skirt panels & smooth curved gold hem."""
    out = im.convert("RGBA").copy()
    arr = np.array(out)
    d = ImageDraw.Draw(out)

    GLASS_HI = (176, 224, 222, 255)
    GLASS_LT = (142, 198, 200, 255)
    GLASS_MD = (104, 162, 170, 255)
    GLASS_DK = (68, 114, 128, 255)
    GOLD_LT  = (216, 178, 112, 255)
    GOLD_MD  = (176, 132, 78, 255)
    GOLD_DK  = (124, 88, 52, 255)

    # 1) Clean the black L-smudge in the front-left glass panel (x=35..43, y=64..73)
    for y in range(64, 74):
        for x in range(35, 43):
            r, g, b, a = arr[y, x]
            if a > 0 and (int(r) + int(g) + int(b)) < 210:
                out.putpixel((x, y), GLASS_LT if x <= 39 else GLASS_HI)
    # Add crisp delicate diagonal glass specular streak inside left panel
    d.line([(36, 65), (39, 68)], fill=GLASS_HI, width=1)
    d.line([(37, 69), (40, 72)], fill=GLASS_LT, width=1)
    d.point((38, 66), fill=(214, 240, 236, 255))

    # 2) Clean the dark blotch in the center-right glass panel (x=46..51, y=64..71)
    for y in range(64, 72):
        for x in range(46, 51):
            r, g, b, a = arr[y, x]
            if a > 0 and (int(r) + int(g) + int(b)) < 200:
                out.putpixel((x, y), GLASS_LT if x >= 48 else GOLD_MD)
    d.line([(48, 65), (50, 69)], fill=GLASS_HI, width=1)

    # 3) Smooth jagged bottom crinoline hem (y=81..86) into a crisp symmetrical gold-trimmed curve!
    arr2 = np.array(out)
    # Clear protruding 1px spike at y=86 and jagged stray tips on far-left/far-right hem
    arr2[85:88, :] = (0, 0, 0, 0)
    arr2[82:85, 22:27] = (0, 0, 0, 0)
    arr2[82:85, 62:67] = (0, 0, 0, 0)
    out = Image.fromarray(arr2, "RGBA")
    d = ImageDraw.Draw(out)

    # Draw clean symmetrical curved crinoline hem band (gold filigree trim + crisp dark bottom outline)
    hem_curve = [
        (27, 81), (29, 82), (32, 83), (36, 84), (44, 84), (52, 84), (56, 83), (59, 82), (61, 81)
    ]
    d.line([(x, y - 1) for x, y in hem_curve], fill=GLASS_DK, width=1)
    d.line(hem_curve, fill=GOLD_MD, width=1)
    for gx in (31, 37, 44, 51, 57):
        gy = 83 if gx in (31, 57) else 84
        d.point((gx, gy), fill=GOLD_LT)
    d.line([(x, y + 1) for x, y in hem_curve], fill=OUTLINE, width=1)
    # Ensure left/right lower corners join cleanly with the dress side outline
    d.line([(26, 80), (27, 82)], fill=OUTLINE, width=1)
    d.line([(62, 80), (61, 82)], fill=OUTLINE, width=1)
    return out


def polish_s4_back_hands(im: Image.Image) -> Image.Image:
    """Sculpt clear ivory-porcelain & gold-cuffed backs-of-hands (손등) on Stage 4 Prop D back_right."""
    out = im.convert("RGBA").copy()
    d = ImageDraw.Draw(out)

    PORC_HI = (242, 230, 212, 255)
    PORC_MD = (212, 196, 182, 255)
    PORC_SH = (168, 150, 148, 255)
    GOLD_HI = (224, 184, 114, 255)
    GOLD_DK = (158, 114, 68, 255)
    NAVY_CF = (60, 52, 84, 255)

    def draw_back_hand(cx: int, cy: int, flip_x: bool = False, small: bool = False):
        # Gold-trimmed navy gauntlet cuff at wrist + sleek sculpted porcelain back-of-hand (손등) OVER crossbar handle!
        if not small:
            # Sleek wrist cuff below hand
            d.rectangle([cx - 2, cy + 2, cx + 2, cy + 3], fill=NAVY_CF, outline=OUTLINE)
            d.line([(cx - 1, cy + 2), (cx + 1, cy + 2)], fill=GOLD_HI, width=1)
            # Sleek 5x4 sculpted porcelain back-of-hand (손등) matching slender doll arm width!
            d.rectangle([cx - 2, cy - 2, cx + 2, cy + 1], fill=PORC_MD, outline=OUTLINE)
            d.point((cx - 2, cy - 2), fill=(0, 0, 0, 0))
            d.point((cx + 2, cy - 2), fill=(0, 0, 0, 0))
            d.rectangle([cx - 1, cy - 1, cx + 1, cy], fill=PORC_HI)
            d.point((cx + (1 if not flip_x else -1), cy), fill=PORC_SH)
            d.point((cx, cy + 1), fill=GOLD_DK)
        else:
            # Lower arms: delicate porcelain back-of-hand facing camera
            d.rectangle([cx - 2, cy - 1, cx + 2, cy + 1], fill=PORC_MD, outline=OUTLINE)
            d.line([(cx - 1, cy), (cx + 1, cy)], fill=PORC_HI, width=1)
            d.point((cx - (2 if not flip_x else -2), cy), fill=GOLD_HI)

    # Upper-Left raised hand (x~31, y~35) & Upper-Right raised hand (x~63, y~35) holding chandelier crossbars
    draw_back_hand(31, 35, flip_x=False, small=False)
    draw_back_hand(63, 35, flip_x=True,  small=False)
    # Lower-Left hand (x~27, y~52) & Lower-Right hand (x~67, y~52) showing dorsal backs-of-hands
    draw_back_hand(27, 52, flip_x=False, small=True)
    draw_back_hand(67, 52, flip_x=True,  small=True)
    return out


def polish_s5_scale_strings(im: Image.Image, is_front: bool) -> Image.Image:
    """Draw crisp golden V-shaped suspension strings connecting scale crossbar hooks to both scale pans."""
    out = im.convert("RGBA").copy()
    d = ImageDraw.Draw(out)

    STR_HI = (244, 214, 134, 255)
    STR_MD = (196, 150, 78, 255)
    STR_SH = (84, 62, 54, 255)

    def draw_chain_line(p0: tuple[int, int], p1: tuple[int, int]):
        x0, y0 = p0
        x1, y1 = p1
        steps = max(abs(x1 - x0), abs(y1 - y0), 1)
        for i in range(steps + 1):
            t = i / steps
            x = int(round(x0 + (x1 - x0) * t))
            y = int(round(y0 + (y1 - y0) * t))
            # Subtle dark shadow backing only on empty background side for crisp readability
            col = STR_HI if (i % 2 == 0) else STR_MD
            if out.getpixel((x, y))[3] == 0:
                out.putpixel((x, y), col)
            else:
                out.putpixel((x, y), STR_HI)
            # 1px crisp dark contrast dot next to hook/mid if completely transparent
            if i in (0, steps) and x + 1 < out.width and out.getpixel((x + 1, y))[3] == 0:
                out.putpixel((x + 1, y), STR_SH)

    if is_front:
        # Left scale pan: hook (34, 41) -> left rim (29, 49) & right rim (38, 49)
        draw_chain_line((34, 41), (29, 49))
        draw_chain_line((34, 41), (38, 49))
        # Right scale pan: hook (60, 42) -> left rim (55, 50) & right rim (65, 50)
        draw_chain_line((60, 42), (55, 50))
        draw_chain_line((60, 42), (65, 50))
    else:
        # Back view: Left hook (34, 42) -> (29, 50) & (38, 50); Right hook (60, 42) -> (55, 50) & (65, 50)
        draw_chain_line((34, 42), (29, 50))
        draw_chain_line((34, 42), (38, 50))
        draw_chain_line((60, 42), (55, 50))
        draw_chain_line((60, 42), (65, 50))

    return out


def polish_s6b_back_spear(im: Image.Image) -> Image.Image:
    """Fill the hollow dark/transparent hole inside Stage 6-B Omega Prop A back_right spearhead socket."""
    out = im.convert("RGBA").copy()
    d = ImageDraw.Draw(out)

    GOLD_HI = (228, 194, 134, 255)
    GOLD_MD = (182, 136, 86, 255)
    GOLD_DK = (132, 94, 62, 255)
    BLADE_LT = (232, 220, 200, 255)

    # Fill the hollow circular socket at x=67..72, y=35..40 cleanly matching FR's solid brass-gold key guard!
    d.rectangle([68, 36, 71, 39], fill=GOLD_MD)
    d.point((69, 36), fill=GOLD_HI)
    d.point((70, 36), fill=BLADE_LT)
    d.point((69, 37), fill=GOLD_HI)
    d.point((70, 37), fill=GOLD_HI)
    d.point((68, 38), fill=GOLD_DK)
    d.point((71, 39), fill=GOLD_DK)
    return out


def apply_normal_polish(slug: str, fr_im: Image.Image, br_im: Image.Image) -> tuple[Image.Image, Image.Image]:
    """Applies all boss-specific precision pixel polishes to (front_right, back_right) Normal sprites."""
    if slug == "s1_guardian":
        br_im = polish_s1_back_mace(br_im)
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
