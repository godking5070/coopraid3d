"""
Promote User-Confirmed Card 6 (Proposal E — Twin-Bastion Fortress Colossus, 21-color Party8 Stained-Glass Style)
to Official Stage 1 Normal Boss (01_normal):
  - Front-Right / Front-Left: exact Proposals-Party8-5Designs/Native-96px/s1_p8_prop_E.png (21 colors, #211b2b)
  - Back-Right / Back-Left: existing 01_normal_back_right.png surgically remapped to s1_p8_prop_E's EXACT
    21-color Party8 stained-glass palette (#211b2b, pearl white, lavender-silver, royal violet-indigo, celestial gold)
    and cleaned with polish_party8_stained_glass()!
  - Regenerates 01_normal/Native-96px (4-Dir + 4dir_sheet), Idle-4F (strips + 4dir_sheet + Frames),
    Walk-4F (strips + 4dir_sheet + Frames), and 4x visual audit sheet!
"""
from __future__ import annotations

import shutil
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageOps

REPO_ROOT = Path(__file__).resolve().parents[3]
S1_ROOT = REPO_ROOT / "Boss-Production" / "Stage1-Guardian-Sephiria"
S1_TOOLS = S1_ROOT / "tools"
PART1_TOOLS = REPO_ROOT / "Boss-Production" / "Part1-AllBosses-Sephiria" / "tools"
sys.path.insert(0, str(S1_TOOLS))
sys.path.insert(0, str(PART1_TOOLS))

import build_stage1_5proposals as p5
import build_stage1_official_4c as p4c
import build_party8_style_pilot as p8

PROP_E_RAW = S1_ROOT / "Proposals-Party8-5Designs" / "Raw" / "s1_p8_prop_E.jpg"
PROP_E_NAT = S1_ROOT / "Proposals-Party8-5Designs" / "Native-96px" / "s1_p8_prop_E.png"
NORM_DIR   = S1_ROOT / "01_normal"
NAT_DIR    = NORM_DIR / "Native-96px"
IDLE_DIR   = NORM_DIR / "Idle-4F"
WALK_DIR   = NORM_DIR / "Walk-4F"
RAW_DIR    = NORM_DIR / "Raw"

AUDIT_PATH = Path(r"C:\Users\godki\AppData\Roaming\orca\agy-sessions\895e435ec17b01778f47e9bce0096e4d\brain\0c8a3478-426a-4c3e-8d70-fe7b7a8ba5f8\scratch\audit_s1_p8_propE_4dir.png")

# Exact 1:1 RGB remap from old 01_normal_back_right.png (31 colors) -> new s1_p8_prop_E.png Party8 palette (21 colors)!
BACK_REMAP: dict[tuple[int, int, int], tuple[int, int, int]] = {
    # Outlines & deepest darks -> Party8 #211b2b & #2f283e
    (35, 29, 44):    (33, 27, 43),    # #231d2c -> #211b2b
    (40, 38, 44):    (33, 27, 43),    # #28262c -> #211b2b
    (38, 32, 38):    (33, 27, 43),    # #262026 -> #211b2b
    (30, 32, 35):    (33, 27, 43),    # #1e2023 -> #211b2b
    (39, 35, 40):    (33, 27, 43),    # #272328 -> #211b2b
    (31, 38, 37):    (33, 27, 43),    # #1f2625 -> #211b2b
    (49, 41, 43):    (47, 40, 62),    # #31292b -> #2f283e
    (36, 43, 50):    (47, 40, 62),    # #242b32 -> #2f283e

    # Royal Indigo cloth (collar, back tabard, inner shield cloth) -> Party8 vivid royal violet-indigo!
    (49, 77, 113):   (83, 72, 124),   # #314d71 -> #53487c
    (36, 50, 75):    (56, 49, 92),    # #24324b -> #38315c

    # Celestial Gold trim (shield border, pauldron trim, mace bands) -> Party8 radiant gold!
    (209, 177, 129): (234, 191, 99),  # #d1b181 -> #eabf63
    (176, 151, 122): (230, 184, 90),  # #b0977a -> #e6b85a
    (147, 111, 82):  (172, 141, 123), # #936f52 -> #ac8d7b
    (147, 97, 58):   (156, 115, 93),  # #93613a -> #9c735d
    (103, 82, 77):   (73, 62, 84),    # #67524d -> #493e54

    # Luminous Pearl-White & Cool Lavender-Silver Armor/Mace ramp -> exact s1_p8_prop_E ramp!
    (243, 229, 195): (251, 245, 233), # #f3e5c3 -> #fbf5e9
    (219, 202, 167): (237, 229, 214), # #dbcaa7 -> #ede5d6
    (213, 194, 161): (221, 213, 208), # #d5c2a1 -> #ddd5d0
    (206, 192, 165): (221, 213, 208), # #cec0a5 -> #ddd5d0
    (185, 172, 152): (191, 182, 186), # #b9ac98 -> #bfb6ba
    (154, 144, 135): (175, 162, 165), # #9a9087 -> #afa2a5
    (154, 134, 115): (172, 141, 123), # #9a8673 -> #ac8d7b
    (137, 128, 123): (137, 131, 158), # #89807b -> #89839e
    (123, 115, 114): (119, 113, 143), # #7b7372 -> #77718f
    (113, 104, 105): (109, 103, 128), # #716869 -> #6d6780
    (106, 94, 96):   (107, 94, 111),  # #6a5e60 -> #6b5e6f
    (96, 90, 96):    (109, 103, 128), # #605a60 -> #6d6780
    (85, 78, 83):    (79, 70, 110),   # #554e53 -> #4f466e
    (67, 69, 78):    (79, 70, 110),   # #43454e -> #4f466e
    (67, 59, 62):    (73, 62, 84),    # #433b3e -> #493e54
    (53, 54, 63):    (73, 62, 84),    # #35363f -> #493e54
}


def remap_back_to_party8(im: Image.Image) -> Image.Image:
    out = im.copy()
    px = out.load()
    w, h = out.size
    unmapped = set()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a == 0:
                continue
            dst = BACK_REMAP.get((r, g, b))
            if dst is None:
                # Nearest fallback in BACK_REMAP
                best = min(BACK_REMAP.keys(), key=lambda k: (k[0]-r)**2 + (k[1]-g)**2 + (k[2]-b)**2)
                px[x, y] = (*BACK_REMAP[best], a)
                unmapped.add((r, g, b))
            else:
                px[x, y] = (*dst, a)
    if unmapped:
        print("Fallback-mapped back colors:", unmapped)
    return p8.polish_party8_stained_glass(out)


def save_anim_suite(base_dirs: dict[str, Image.Image], out_dir: Path, mode: str):
    """Export Idle-4F or Walk-4F matching exact 01_normal filenames:
    01_normal_{Idle|Walk}_4F_Sheet.png, 01_normal_{Idle|Walk}_2x.gif, and Frames-96px/01_normal_{idle|walk}_{dk}_f0{fi}.png."""
    out_dir.mkdir(parents=True, exist_ok=True)
    for stray_name in (
        "Frames",
        f"01_normal_{mode}_4dir_sheet.png",
        f"01_normal_{mode}_front_right_4f.png",
        f"01_normal_{mode}_front_left_4f.png",
        f"01_normal_{mode}_back_left_4f.png",
        f"01_normal_{mode}_back_right_4f.png",
    ):
        sp_p = out_dir / stray_name
        if sp_p.is_dir():
            shutil.rmtree(sp_p)
        elif sp_p.exists():
            sp_p.unlink()

    frames_dir = out_dir / "Frames-96px"
    frames_dir.mkdir(parents=True, exist_ok=True)

    order = ["front_right", "front_left", "back_left", "back_right"]
    sheet = Image.new("RGBA", (96 * 4, 96 * 4), (0, 0, 0, 0))
    all_frames = {}

    for row_i, dk in enumerate(order):
        base_im = base_dirs[dk]
        flist = []
        for fi in range(4):
            if mode == "idle":
                fr = p4c.make_idle_frame_sized(base_im, fi, False, 86, slug="s1_guardian", dir_key=dk)
            else:
                fr = p4c.make_walk_frame_sized(base_im, fi, False, 48, 86, slug="s1_guardian", dir_key=dk)
            flist.append(fr)
            sheet.alpha_composite(fr, (fi * 96, row_i * 96))
            fr.save(frames_dir / f"01_normal_{mode}_{dk}_f0{fi}.png")
        all_frames[dk] = flist

    cap = "Idle" if mode == "idle" else "Walk"
    sheet.save(out_dir / f"01_normal_{cap}_4F_Sheet.png")
    gif_frames = [f.resize((192, 192), Image.Resampling.NEAREST) for f in all_frames["front_right"]]
    dur = int(1000 / (5.0 if mode == "idle" else 6.0))
    gif_frames[0].save(
        out_dir / f"01_normal_{cap}_2x.gif",
        save_all=True, append_images=gif_frames[1:], duration=dur, loop=0, disposal=2,
    )
    return all_frames


def main():
    fr = Image.open(PROP_E_NAT).convert("RGBA")
    fl = ImageOps.mirror(fr)

    # Read existing back_right (preserve original pre-party8 copy in Raw if not already backed up)
    old_br_path = NAT_DIR / "01_normal_back_right.png"
    old_br_bak = RAW_DIR / "01_normal_back_right_pre_party8.png"
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    if not old_br_bak.exists():
        shutil.copy2(old_br_path, old_br_bak)
    old_br = Image.open(old_br_bak).convert("RGBA")

    br = remap_back_to_party8(old_br)
    bl = ImageOps.mirror(br)

    # Copy new raw front
    shutil.copy2(PROP_E_RAW, RAW_DIR / "01_normal_front_right_raw.jpg")

    # Save 4-Dir native sprites
    dirs = {"front_right": fr, "front_left": fl, "back_left": bl, "back_right": br}
    sheet4 = Image.new("RGBA", (96 * 4, 96), (0, 0, 0, 0))
    for i, dk in enumerate(["front_right", "front_left", "back_left", "back_right"]):
        dirs[dk].save(NAT_DIR / f"01_normal_{dk}.png")
        sheet4.alpha_composite(dirs[dk], (i * 96, 0))
    sheet4.save(NAT_DIR / "01_normal_4dir_sheet.png")

    # Regenerate Idle-4F and Walk-4F
    idle_f = save_anim_suite(dirs, IDLE_DIR, "idle")
    walk_f = save_anim_suite(dirs, WALK_DIR, "walk")

    # Build 3x Visual Audit Sheet (Row 1: 4-Dir; Row 2: Idle-4F FR; Row 3: Walk-4F FR; Row 4: Walk-4F BR)
    cell = 96 * 3
    W = cell * 4 + 40
    H = cell * 4 + 120
    audit = Image.new("RGBA", (W, H), (38, 36, 52, 255))
    d = ImageDraw.Draw(audit)
    f_lbl = p5.load_font(16, bold=True)
    rows = [
        ("4-Dir: FR | FL | BL | BR (21색 Party8 스테인드글라스)", [fr, fl, bl, br]),
        ("Idle-4F (Front-Right · 발 고정 / 상체·무기 호흡)", idle_f["front_right"]),
        ("Walk-4F (Front-Right · 발 교대 보행)", walk_f["front_right"]),
        ("Walk-4F (Back-Right · 후면 발 교대 보행)", walk_f["back_right"]),
    ]
    for ri, (lbl, imgs) in enumerate(rows):
        y0 = 14 + ri * (cell + 26)
        d.text((16, y0), lbl, fill=(244, 202, 96, 255), font=f_lbl)
        for ci, im in enumerate(imgs):
            x0 = 16 + ci * (cell + 4)
            d.rectangle([x0, y0 + 22, x0 + cell, y0 + 22 + cell], fill=(64, 62, 82, 255), outline=(104, 102, 134, 255))
            audit.alpha_composite(im.resize((cell, cell), Image.Resampling.NEAREST), (x0, y0 + 22))
    AUDIT_PATH.parent.mkdir(parents=True, exist_ok=True)
    audit.convert("RGB").save(AUDIT_PATH)
    print(f"Promoted Stage 1 Normal to Party8 Prop E: FR={p5.count_colors(fr)} colors, BR={p5.count_colors(br)} colors")
    print(f"Saved 4-Dir & Anim Audit: {AUDIT_PATH}")


if __name__ == "__main__":
    main()
