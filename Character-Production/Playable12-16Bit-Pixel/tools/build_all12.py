"""Build all 12 Astella Playable Characters in Classic 16-Bit (80x80) 4-Direction + Approved Style-3 (6F 7fps) Idle."""
from __future__ import annotations

import json
import sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw

TOOLS_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(TOOLS_DIR))
from pixel_pipeline import (
    ROOT,
    NATIVE,
    DIRS,
    ROSTER,
    extract_80px_sprite,
    build_character_package,
    bootstrap_aegis_01,
    load_font,
    draw_shadow_ellipse,
)

ART = Path(r"C:\Users\godki\.gemini\antigravity-cli\brain\a254d1a4-7b05-411d-b567-5ee56f64be33")

# Exact approved source images for characters 02..12 (01 uses approved Aegis sprites directly)
# Each entry: (filename, target_h, dx_adjust)
SOURCES = {
    "02_lance_knight": {
        "south": ("r02_lance_south_1796539814066.jpg",    68, -2),
        "east":  ("p02_lance_east_1796537410139.jpg",     67, 1),
        "north": ("r02_lance_north_v2_1796540088722.jpg", 68, 2),
        "west":  ("p02_lance_west_1796537408082.jpg",     67, -1),
    },
    "03_hammer_knight": {
        "south": ("f03_hammer_south_1796548356446.jpg",  65, -2),
        "east":  ("p03_hammer_east_jpg_1796537485593.jpg", 65, 1),
        "north": ("p03_hammer_north_1796537484009.jpg",    65, 2),
        "west":  ("f03_hammer_west_1796548333963.jpg",   65, 0),
    },
    "04_chronomancer": {
        "south": ("r04_chrono_south_v2_1796539850049.jpg",  65, 0),
        "east":  ("f04_chrono_east_clean.png",              65, 1),
        "north": ("r04_chrono_north_1796540062853.jpg",     65, 0),
        "west":  ("f04_chrono_west_v2_1796548473865.jpg",   65, -1),
    },
    "05_bard": {
        "south": ("r05_bard_south_1796540445430.jpg", 65, 1),
        "east":  ("r05_bard_east_1796540735614.jpg",  65, 1),
        "north": ("r05_bard_north_1796540824239.jpg", 65, -1),
        "west":  ("r05_bard_west_1796540862529.jpg",  65, 0),
    },
    "06_alchemist": {
        "south": ("r06_alchemist_south_1796540433175.jpg", 65, 0),
        "east":  ("r06_alchemist_east_1796540905360.jpg",  65, 0),
        "north": ("r06_alchemist_north_1796540978764.jpg", 65, 0),
        "west":  ("r06_alchemist_west_1796540994663.jpg",  65, 1),
    },
    "07_dual_blade": {
        "south": ("p07_dualblade_south_v2_1796537237440.jpg", 66, 0),
        "east":  ("r07_dualblade_east_1796540615478.jpg",     66, 0),
        "north": ("p07_dualblade_north_1796537800789.jpg",    66, 0),
        "west":  ("r07_dualblade_west_1796540763493.jpg",     66, 0),
    },
    "08_dragon_lancer": {
        "south": ("r08_dragonlancer_south_1796540615878.jpg",    68, -2),
        "east":  ("f08_dragonlancer_east_1796548535752.jpg",     67, 0),
        "north": ("f08_dragonlancer_north_1796548637528.jpg",    68, 2),
        "west":  ("r08_dragonlancer_west_jpg_1796541208236.jpg", 67, 0),
    },
    "09_forest_archer": {
        "south": ("r09_archer_south_jpg_1796541267525.jpg",      67, 0),
        "east":  ("r09_archer_east_exact_jpg_1796542284099.jpg", 67, 0),
        "north": ("r09_archer_north_v2_1796541457286.jpg",       67, 0),
        "west":  ("r09_archer_west_1796541645531.jpg",           67, 0),
    },
    "10_machinist": {
        "south": ("r10_machinist_south_1796541322945.jpg",         65, 0),
        "east":  ("r10_machinist_east_shortbob_1796541737999.jpg", 65, 0),
        "north": ("r10_machinist_north_v2_1796541723317.jpg",      65, 0),
        "west":  ("r10_machinist_west_exact_1796541985670.jpg",    65, 0),
    },
    "11_nebula_mage": {
        "south": ("p11_nebula_south_1796537274694.jpg",     65, 0),
        "east":  ("f11_nebula_east_v2_1796548654393.jpg",   65, 1),
        "north": ("f11_nebula_north_1796548762377.jpg",     65, 0),
        "west":  ("p11_nebula_west_1796538036026.jpg",      65, -1),
    },
    "12_causality_mage": {
        "south": ("r12_causality_south_v2_1796541395151.jpg",   67, 0),
        "east":  ("f12_causality_east_jpg_1796548818029.jpg",   67, 0),
        "north": ("f12_causality_north_1796548929446.jpg",      67, 0),
        "west":  ("r12_causality_west_1796542097181.jpg",       67, 0),
    },
}


def build_audit_sheets(infos: list[dict]):
    """Render two 6-character x 4-direction audit contact sheets (2x=160px) for visual QA."""
    f_hdr = load_font(20, bold=True)
    f_sub = load_font(14, bold=False)
    for part_idx, chunk in enumerate([infos[:6], infos[6:]], start=1):
        row_h = 196
        w = 220 + 4 * 184 + 20
        h = 56 + len(chunk) * row_h + 16
        img = Image.new("RGBA", (w, h), (16, 20, 34, 255))
        draw = ImageDraw.Draw(img)
        draw.text((20, 14), f"ASTELLA 12 PLAYABLE CHARACTERS · 4-DIR AUDIT PART {part_idx}/2 (2x = 160px · y=74 gold line)", fill=(240, 204, 124, 255), font=f_hdr)

        for ri, info in enumerate(chunk):
            y0 = 56 + ri * row_h
            slug = info["slug"]
            draw.rounded_rectangle([14, y0, w - 14, y0 + row_h - 10], radius=12, fill=(24, 30, 48, 255), outline=(66, 84, 124, 255))
            draw.text((26, y0 + 28), f"{info['num']} {info['ko']}", fill=(248, 244, 234, 255), font=f_hdr)
            draw.text((26, y0 + 60), f"{info['en']} ({info['role']})", fill=(150, 188, 240, 255), font=f_sub)
            draw.text((26, y0 + 86), f"Palette: {info['sharedColors']} colors", fill=(168, 224, 180, 255), font=f_sub)

            for ci, (dk, dl) in enumerate(DIRS):
                x0 = 220 + ci * 184
                draw.rounded_rectangle([x0, y0 + 10, x0 + 174, y0 + row_h - 20], radius=8, fill=(32, 40, 62, 255), outline=(52, 66, 98, 255))
                # y=74 baseline guide
                by_px = y0 + 12 + 74 * 2
                draw.line([(x0 + 4, by_px), (x0 + 170, by_px)], fill=(255, 200, 92, 130), width=1)
                # Center vertical guide
                draw.line([(x0 + 87, y0 + 14), (x0 + 87, y0 + row_h - 24)], fill=(110, 205, 255, 95), width=1)
                sp = Image.open(ROOT / slug / "Native-80px" / f"{slug}_{dk}.png").convert("RGBA")
                draw_shadow_ellipse(img, x0 + 87, by_px + 2, 32, 9, opacity=140)
                img.alpha_composite(sp.resize((160, 160), Image.Resampling.NEAREST), (x0 + 7, y0 + 12))
                m = info["metrics"][dk]
                draw.text((x0 + 6, y0 + 12), f"{dk.upper()} b={m['boot_y']}", fill=(210, 224, 248, 255), font=f_sub)

        out = ART / "scratch" / f"audit_all12_part{part_idx}.png"
        img.convert("RGB").save(out)
        print("Saved audit sheet:", out)


def main():
    infos = []
    # 01 Guardian (approved Aegis)
    info01 = bootstrap_aegis_01()
    infos.append(info01)
    print(f"[01] {info01['ko']}: {info01['sharedColors']} colors | boots={[info01['metrics'][d]['boot_y'] for d,_ in DIRS]}")

    for meta in ROSTER[1:]:
        slug = meta["slug"]
        src_map = SOURCES[slug]
        sprites = {}
        for dk, _ in DIRS:
            fn, th, dx_adj = src_map[dk]
            raw_p = ART / fn
            assert raw_p.exists(), f"Missing source: {raw_p}"
            sprites[dk] = extract_80px_sprite(
                raw_p,
                chroma=meta["chroma"],
                target_h=th,
                keep_floating=meta["keep_floating"],
                dx_adjust=dx_adj,
            )
        info = build_character_package(meta, sprites, use_aegis_exact_idle=False)
        infos.append(info)
        boots = [info["metrics"][d]["boot_y"] for d, _ in DIRS]
        print(f"[{info['num']}] {info['ko']}: {info['sharedColors']} colors | boots={boots}")

    (ROOT / "roster_manifest.json").write_text(json.dumps(infos, ensure_ascii=False, indent=2), encoding="utf-8")
    build_audit_sheets(infos)
    print("ALL 12 CHARACTERS BUILT SUCCESSFULLY!")


if __name__ == "__main__":
    main()
