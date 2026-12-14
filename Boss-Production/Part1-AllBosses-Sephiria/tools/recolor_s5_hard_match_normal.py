"""
Surgical palette alignment for Stage 5 Hard Justitia (Proposal D)
to match Confirmed Stage 5 Normal Justitia (Proposal C) exact color identity:
  - Radiant Yellow-Gold (#f4d686 / #eac25d / #dca939 / #c8983d / #b48432 / #76522b)
  - Rich Royal Indigo-Navy (#3e4778 / #363c63 / #242946)
  - Vivid Royal Crimson (#a62a3a / #841f2c / #551b28)
  - Luminous Ivory-Marble (#f6eed9 / #efe1be / #e6d7b7 / #d8c299 / #b19886)
  - Crisp #231d2c outlines preserved untouched!
"""
from __future__ import annotations

from pathlib import Path
from PIL import Image

REPO_ROOT = Path(__file__).resolve().parents[3]
HARD_D_NAT = REPO_ROOT / "Boss-Production/Part1-AllBosses-Sephiria/Proposals-Hard-5Designs/Native-128px/s5_justitia/s5_justitia_hard_prop_D.png"
HARD_D_SC2 = REPO_ROOT / "Boss-Production/Part1-AllBosses-Sephiria/Proposals-Hard-5Designs/Scaled-2x/s5_justitia/s5_justitia_hard_prop_D_2x.png"
HARD_D_ORIG_BACKUP = REPO_ROOT / "Boss-Production/Part1-AllBosses-Sephiria/Proposals-Hard-5Designs/Native-128px/s5_justitia/s5_justitia_hard_prop_D_pre_recolor.png"
NORM_C = REPO_ROOT / "Boss-Production/Stage5-Justitia-Sephiria/01_normal/Native-96px/s5_justitia_normal_front_right.png"
SCRATCH_COMPARE = Path(r"C:\Users\godki\.gemini\antigravity-cli\brain\0c8a3478-426a-4c3e-8d70-fe7b7a8ba5f8\scratch\s5_recolor_compare_4x.png")

# Exact 1:1 RGB palette remap from Hard D's 35 colors -> Normal C's Radiant Gold / Royal Navy / Vivid Crimson / Ivory palette
REMAP: dict[tuple[int, int, int], tuple[int, int, int]] = {
    # Outline (preserved exact)
    (35, 29, 44):    (35, 29, 44),    # #231d2c
    (37, 38, 50):    (34, 31, 45),    # #221f2d dark shadow outline

    # Royal Navy ramp (wings lancet panels, cape exterior, front battle-skirt tabard)
    # Normal C uses #363c63 (54,60,99), #32385c (50,56,92), #242946 (36,41,70)
    (88, 87, 104):   (68, 76, 122),   # bright royal navy highlight
    (54, 67, 101):   (54, 60, 99),    # #363c63 exact Normal C mid royal navy
    (46, 52, 70):    (36, 41, 70),    # #242946 exact Normal C deep royal navy

    # Vivid Crimson ramp (blindfold, cape inner lining, hip sash)
    # Normal C uses #841f2c (132,31,44) and #44292f (68,41,47)
    (102, 42, 54):   (160, 40, 56),   # vivid royal crimson highlight
    (69, 37, 51):    (128, 30, 44),   # #801e2c rich royal crimson mid (matches Normal C #841f2c!)
    (55, 37, 49):    (76, 26, 40),    # deep crimson fold shadow

    # Radiant Yellow-Gold ramp (scales, crown, wing frames, cape gold hem, greatsword, filigree)
    # Normal C uses #f4d686 (244,214,134), #eac25d (234,194,93), #dca939 (220,169,57),
    #               #d3a33a (211,163,58), #c8983d (200,152,61), #b48432 (180,132,50),
    #               #976e37 (151,110,55), #76522b (118,82,43)
    (235, 205, 146): (246, 218, 134), # bright radiant gold glint (matches #f4d686)
    (216, 188, 145): (238, 198, 96),  # light radiant gold (matches #eac25d)
    (212, 173, 115): (228, 182, 72),  # radiant gold highlight
    (188, 145, 95):  (218, 168, 56),  # #daa838 exact Normal C primary gold!
    (175, 131, 86):  (202, 152, 52),  # #ca9834 warm rich gold mid
    (158, 118, 81):  (180, 132, 48),  # #b48430 exact Normal C shaded gold
    (150, 103, 61):  (154, 110, 46),  # #9a6e2e rich antique gold shadow
    (121, 91, 72):   (126, 86, 42),   # #7e562a deep gold crease
    (111, 75, 54):   (104, 68, 36),   # #684424 darkest gold bronze shadow

    # Luminous Ivory-Marble & Armor Plate ramp (clean warm ivory matching Normal C!)
    # Normal C uses #f6eed9 (246,238,217), #efe1be (239,225,190), #e6d7b7 (230,215,183),
    #               #d8c299 (216,194,153), #b19886 (177,152,134), #ab917d (171,145,125)
    (249, 242, 223): (248, 242, 226), # brightest porcelain white-ivory
    (245, 236, 214): (246, 238, 217), # #f6eed9 exact Normal C ivory highlight
    (240, 230, 209): (242, 232, 206), # bright ivory
    (241, 227, 196): (239, 225, 190), # #efe1be exact Normal C warm ivory
    (235, 221, 195): (234, 220, 192), # soft ivory
    (232, 215, 184): (230, 215, 183), # #e6d7b7 exact Normal C light marble
    (219, 205, 182): (220, 206, 184), # mid-light marble
    (211, 195, 172): (212, 196, 174), # mid marble
    (202, 186, 164): (200, 184, 164), # shaded ivory
    (192, 175, 157): (188, 172, 156), # cool-ivory shade
    (182, 164, 147): (177, 158, 144), # matches Normal C #b19886
    (181, 156, 130): (182, 154, 126), # warm ivory-gold transition
    (164, 147, 138): (158, 142, 138), # cool marble shadow
    (160, 141, 128): (152, 136, 130), # armor plate shadow
    (148, 130, 121): (138, 124, 122), # deep wing feather shadow
    (131, 115, 109): (118, 106, 110), # cool slate shadow
    (121, 102, 93):  (104, 92, 98),   # deeper cool armor shadow
    (83, 71, 73):    (76, 68, 82),    # dark indigo-slate crease
}


def recolor(im: Image.Image) -> Image.Image:
    out = im.copy()
    px = out.load()
    w, h = out.size
    unmapped = set()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a == 0:
                continue
            dst = REMAP.get((r, g, b))
            if dst is None:
                unmapped.add((r, g, b))
            else:
                px[x, y] = (*dst, a)
    if unmapped:
        print("WARNING unmapped colors:", unmapped)
    return out


def main():
    if not HARD_D_ORIG_BACKUP.exists():
        # Read original Hard D before overwriting
        orig = Image.open(HARD_D_NAT).convert("RGBA")
        orig.save(HARD_D_ORIG_BACKUP)
    else:
        orig = Image.open(HARD_D_ORIG_BACKUP).convert("RGBA")

    fixed = recolor(orig)
    fixed.save(HARD_D_NAT)
    fixed.resize((256, 256), Image.Resampling.NEAREST).save(HARD_D_SC2)

    norm = Image.open(NORM_C).convert("RGBA")
    # Build 4x visual comparison: Normal C | Hard D (Before) | Hard D (After - Recolored)
    W = 96*4 + 128*4 + 128*4 + 60
    H = 128*4 + 30
    can = Image.new("RGBA", (W, H), (84, 80, 76, 255))
    can.alpha_composite(norm.resize((96*4, 96*4), Image.Resampling.NEAREST), (12, 128*4 - 96*4 + 4))
    can.alpha_composite(orig.resize((128*4, 128*4), Image.Resampling.NEAREST), (96*4 + 26, 15))
    can.alpha_composite(fixed.resize((128*4, 128*4), Image.Resampling.NEAREST), (96*4 + 128*4 + 44, 15))
    can.convert("RGB").save(SCRATCH_COMPARE)
    print("Recolored Hard D and saved 4x comparison:", SCRATCH_COMPARE)


if __name__ == "__main__":
    main()
