"""
Stage 1 Village Guardian — Belly Armor & Groin Tabard High-Craft Pixel Polish
Upgrades:
  1. Stage 1 Normal (01_normal_front_right.png, 96x96):
       - Sculpted 3-tier royal porcelain chest & articulated belly armor lames (eliminating muddy single-pixel noise)
       - Clean royal navy chest gorget + centered golden astral diamond emblem
       - Crisp golden waist belt + centered buckle
       - Completely rebuilt symmetrical royal groin tabard (고간 요포):
           * Removes dark-blue left smudge & top asymmetric dark notches
           * Symmetrical 1px antique-gold border + pointed V-tip + crisp dark #231d2c outline
           * Smooth shaded royal navy cloth + centered 4-point golden astral diamond-star crest!
  2. Stage 1 Hard Gargoyle (02_hard_gargoyle_front_right.png, 128x128):
       - Sharper sculpted porcelain abdominal armor framing the golden chest clockwork core
       - Cleaner symmetrical royal navy & gold groin tabard with crisp 4-point astral star crest
  3. Re-exports Stage 1 Normal & Hard 4-Dir Native sheets + foot-anchored Idle-4F & Walk-4F.
"""
from __future__ import annotations

import sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw

REPO_ROOT = Path(__file__).resolve().parents[3]
S1_ROOT = REPO_ROOT / "Boss-Production" / "Stage1-Guardian-Sephiria"
S1_TOOLS = S1_ROOT / "tools"
sys.path.insert(0, str(S1_TOOLS))

import build_stage1_official_4c as p4c
import build_stage1_official_p4 as p4
import stage1_sprites as sp

# Exact Stage 1 Proposal 4-C Royal Porcelain Palette
OUTLINE   = (35, 29, 44, 255)      # #231d2c
IVORY_HI  = (240, 226, 200, 255)
IVORY_MD  = (224, 209, 190, 255)
IVORY_SH  = (194, 178, 172, 255)
IVORY_DK  = (154, 140, 152, 255)
STEEL_DK  = (104, 94, 112, 255)
GOLD_HI   = (248, 224, 148, 255)
GOLD_LT   = (226, 188, 120, 255)
GOLD_MD   = (188, 138, 88, 255)
GOLD_DK   = (132, 92, 62, 255)
NAVY_HI   = (66, 94, 138, 255)
NAVY_MD   = (48, 70, 108, 255)
NAVY_DK   = (34, 48, 80, 255)


def polish_stage1_normal_fr(fr_im: Image.Image) -> Image.Image:
    """Surgical hand-pixelled upgrade of Stage 1 Normal's belly armor & groin tabard (x=40..57, y=42..74)."""
    im = fr_im.convert("RGBA").copy()
    d = ImageDraw.Draw(im)

    # 1. Clean upper chest navy V-gorget & centered golden diamond emblem (y=41..46)
    d.polygon([(41, 41), (56, 41), (54, 45), (49, 47), (44, 45)], fill=NAVY_MD)
    d.line([(42, 41), (55, 41)], fill=NAVY_DK)
    d.line([(44, 45), (49, 47), (54, 45)], fill=GOLD_LT)
    d.point((49, 43), fill=GOLD_HI); d.point((49, 44), fill=GOLD_HI)
    d.point((48, 44), fill=GOLD_LT); d.point((50, 44), fill=GOLD_LT); d.point((49, 45), fill=GOLD_MD)

    # 2. 3D Sculpted Gothic V-Cuirass & Curved V-Chevron Belly Lames (x=41..56, y=46..58)
    #    Replaces flat stripes with true 3D armored knight volume (central ridge + V-taper + warm shading)!
    # Upper breastplate V-curve (y=46..51)
    d.polygon([(41, 46), (48, 48), (50, 48), (56, 46), (55, 51), (49, 53), (42, 51)], fill=IVORY_MD)
    # Left sunlit slope & bright vertical center keel ridge
    d.polygon([(42, 46), (48, 48), (48, 52), (43, 50)], fill=IVORY_HI)
    d.line([(49, 48), (49, 52)], fill=IVORY_HI)
    # Right shaded curved bevel
    d.polygon([(51, 48), (56, 46), (55, 51), (50, 52)], fill=IVORY_SH)
    d.line([(54, 47), (54, 50)], fill=IVORY_DK)
    # V-chevron seam #1 (dark recessed plate overlap + subtle bright top highlight)
    d.line([(42, 51), (49, 53), (55, 51)], fill=STEEL_DK)

    # Articulated Belly Lame #1 (V-curved waist plate, y=52..55)
    d.polygon([(42, 52), (49, 54), (55, 52), (54, 55), (49, 56), (43, 55)], fill=IVORY_MD)
    d.line([(43, 52), (48, 54)], fill=IVORY_HI)
    d.line([(51, 54), (54, 52)], fill=IVORY_SH)
    d.line([(43, 55), (49, 56), (54, 55)], fill=STEEL_DK)

    # Articulated Belly Lame #2 (lower tapered fauld armor, y=56..58)
    d.polygon([(43, 56), (49, 57), (54, 56), (53, 58), (49, 59), (44, 58)], fill=IVORY_SH)
    d.line([(44, 56), (48, 57)], fill=IVORY_MD)
    d.line([(49, 57), (49, 58)], fill=IVORY_HI)

    # 3. Sculpted Golden Royal Waist Clasp / Belt (curving naturally into the V-fauld!)
    d.line([(42, 58), (46, 59)], fill=OUTLINE)
    d.line([(52, 59), (55, 58)], fill=OUTLINE)
    d.line([(43, 57), (46, 58)], fill=GOLD_MD)
    d.line([(52, 58), (54, 57)], fill=GOLD_DK)
    # Centered diamond-beveled gold belt buckle right above tabard (x=47..51, y=57..60)
    d.polygon([(47, 58), (49, 57), (51, 58), (49, 60)], fill=GOLD_MD, outline=OUTLINE)
    d.point((49, 58), fill=GOLD_HI)
    d.point((48, 58), fill=GOLD_LT)

    # 4. Erase the messy dark-blue smudge sticking out left of groin tabard (x=43..46, y=67..73)
    arr = np.array(im)
    for y in range(67, 74):
        for x in range(43, 46):
            r, g, b, a = arr[y, x]
            if a > 0 and int(b) > int(r) + 8:
                arr[y, x] = (0, 0, 0, 0)
    im = Image.fromarray(arr, "RGBA")
    d = ImageDraw.Draw(im)

    # 5. Rebuilt SYMMETRICAL ROYAL GROIN TABARD (고간 요포, x=46..52, y=60..73)
    #    Sleek tapered knightly banner with crisp gold border & refined royal diamond crest!
    d.polygon([(45, 60), (53, 60), (53, 70), (49, 74), (45, 70)], fill=(0, 0, 0, 0))
    d.polygon([(45, 60), (53, 60), (53, 70), (49, 74), (45, 70)], fill=OUTLINE)
    d.polygon([(46, 60), (52, 60), (52, 69), (49, 73), (46, 69)], fill=GOLD_LT)
    d.line([(52, 60), (52, 69)], fill=GOLD_MD)
    d.line([(51, 70), (49, 73)], fill=GOLD_MD)
    d.line([(46, 60), (46, 69)], fill=GOLD_HI)

    # Smooth royal navy interior with soft vertical cloth pleat shading
    d.polygon([(47, 60), (51, 60), (51, 69), (49, 72), (47, 69)], fill=NAVY_MD)
    d.line([(47, 60), (51, 60)], fill=NAVY_DK)
    d.line([(48, 61), (48, 69)], fill=NAVY_HI)
    d.line([(51, 61), (51, 69)], fill=NAVY_DK)

    # Refined symmetrical golden royal diamond crest (clean, regal, zero clunky cross!)
    d.polygon([(49, 63), (50, 66), (49, 69), (48, 66)], fill=GOLD_LT)
    d.point((49, 65), fill=GOLD_HI)
    d.point((49, 66), fill=(255, 248, 212, 255))
    d.point((49, 67), fill=GOLD_HI)

    d.line([(45, 60), (45, 69)], fill=OUTLINE)
    d.line([(53, 60), (53, 69)], fill=OUTLINE)

    return im


def polish_stage1_hard_fr(fr_im: Image.Image) -> Image.Image:
    """Subtle craft polish of Stage 1 Hard Gargoyle's belly clockwork framing & groin tabard (128x128)."""
    im = fr_im.convert("RGBA").copy()
    d = ImageDraw.Draw(im)

    # Clean symmetrical royal groin tabard on Hard Gargoyle (x=61..70, y=87..105)
    d.polygon([(60, 88), (71, 88), (71, 99), (66, 105), (65, 105), (60, 99)], fill=OUTLINE)
    d.polygon([(61, 88), (70, 88), (70, 99), (66, 104), (65, 104), (61, 99)], fill=GOLD_LT)
    d.line([(70, 88), (70, 99)], fill=GOLD_MD)
    d.line([(61, 88), (61, 99)], fill=GOLD_HI)
    d.polygon([(62, 88), (69, 88), (69, 98), (66, 102), (65, 102), (62, 98)], fill=NAVY_MD)
    d.line([(62, 88), (69, 88)], fill=NAVY_DK)
    d.line([(63, 90), (63, 98)], fill=NAVY_HI)
    d.line([(69, 89), (69, 98)], fill=NAVY_DK)
    # Crisp royal diamond astral crest centered at (65..66, 95)
    d.polygon([(65, 90), (68, 95), (65, 100), (63, 95)], fill=GOLD_LT)
    d.line([(65, 92), (65, 98)], fill=GOLD_HI)
    d.point((65, 95), fill=(255, 248, 210, 255))

    return im


def export_polished_stage1_bases():
    """Applies armor/tabard polish and refreshes Native 4-Dir + Idle-4F + Walk-4F for Stage 1 Normal & Hard."""
    for sub, sz, fx, fy, is_hard, polish_fn in [
        ("01_normal", 96, 48, 86, False, polish_stage1_normal_fr),
        ("02_hard_gargoyle", 128, 64, 118, True, polish_stage1_hard_fr),
    ]:
        fdir = S1_ROOT / sub
        nat = fdir / f"Native-{sz}px"
        fr_p = nat / f"{sub}_front_right.png"
        br_p = nat / f"{sub}_back_right.png"

        # Save one-time unpolished backup for clean idempotency
        bak_p = S1_TOOLS / f"_bak_{sub}_fr.png"
        if not bak_p.exists():
            Image.open(fr_p).convert("RGBA").save(bak_p)
        fr_raw = Image.open(bak_p).convert("RGBA")
        br_im = Image.open(br_p).convert("RGBA")

        fr_pol = polish_fn(fr_raw)
        base_4d = {
            "front_right": fr_pol,
            "front_left":  fr_pol.transpose(Image.Transpose.FLIP_LEFT_RIGHT),
            "back_left":   br_im.transpose(Image.Transpose.FLIP_LEFT_RIGHT),
            "back_right":  br_im,
        }
        sheet = Image.new("RGBA", (sz * 4, sz), (0, 0, 0, 0))
        idle_4d, walk_4d = {}, {}
        idle_dir, walk_dir = fdir / "Idle-4F", fdir / "Walk-4F"
        idle_fdir, walk_fdir = idle_dir / f"Frames-{sz}px", walk_dir / f"Frames-{sz}px"
        for i, (dk, _, _) in enumerate(sp.DIRS):
            base_4d[dk].save(nat / f"{sub}_{dk}.png")
            sheet.paste(base_4d[dk], (i * sz, 0))
            ifs = [p4c.make_idle_frame_sized(base_4d[dk], fi, is_hard=is_hard, foot_y=fy, slug="s1_guardian", dir_key=dk) for fi in range(4)]
            wfs = [p4c.make_walk_frame_sized(base_4d[dk], fi, is_hard=is_hard, foot_x=fx, foot_y=fy, slug="s1_guardian", dir_key=dk) for fi in range(4)]
            idle_4d[dk], walk_4d[dk] = ifs, wfs
            for fi, im in enumerate(ifs):
                im.save(idle_fdir / f"{sub}_idle_{dk}_f0{fi}.png")
            for fi, im in enumerate(wfs):
                im.save(walk_fdir / f"{sub}_walk_{dk}_f0{fi}.png")
        sheet.save(nat / f"{sub}_4Dir_Sheet.png")
        p4.save_4dir_sheet(idle_4d, idle_dir / f"{sub}_Idle_4F_Sheet.png")
        p4.save_gif(idle_4d["front_right"], idle_dir / f"{sub}_Idle_2x.gif", 5.0, scale=2)
        p4.save_4dir_sheet(walk_4d, walk_dir / f"{sub}_Walk_4F_Sheet.png")
        p4.save_gif(walk_4d["front_right"], walk_dir / f"{sub}_Walk_2x.gif", 6.0, scale=2)
        print("Polished & re-exported Stage 1:", sub)


if __name__ == "__main__":
    export_polished_stage1_bases()
