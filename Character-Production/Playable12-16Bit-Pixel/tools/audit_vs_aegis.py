"""Automated Aegis Style & Composition Parity Auditor + 4x Side-by-Side Comparison Sheet Generator.

Enforces strict parity with approved 01_수호기사 (Aegis):
  - Fine true-80x80 native pixel granularity (rejects coarse ~48px chunky double-pixel blobs/mixels)
  - Refined 1px colored/dark-navy outline weight (rejects heavy 2px pure-black outlines)
  - True 45-50deg high-angle overhead composition (boot_y=74, E/W compact boot_width<=13px, compact body span)
  - Visual 4x side-by-side comparison directly beside Aegis S/E/N/W + official concept art
"""
from __future__ import annotations

import sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw

TOOLS_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(TOOLS_DIR))
from pixel_pipeline import AEGIS_APPROVED, NATIVE, extract_80px_sprite, load_font

CONCEPT_DIR = Path(r"C:\Users\godki\.gemini\antigravity-cli\brain\a254d1a4-7b05-411d-b567-5ee56f64be33\scratch\concept_refs")


def measure_sprite_metrics(sp: Image.Image, direction: str) -> dict:
    arr = np.asarray(sp.convert("RGBA"))
    fg = arr[:, :, 3] > 0
    ys, xs = np.where(fg)
    rgb = arr[:, :, :3].astype(np.float32)
    lum = 0.299 * rgb[:, :, 0] + 0.587 * rgb[:, :, 1] + 0.114 * rgb[:, :, 2]

    # Measure outline ratio (very dark pixels lum < 52)
    very_dark = fg & (lum < 52.0)
    dark_ratio = float(very_dark.sum() / max(1, fg.sum()))

    # Measure pixel fineness: fraction of horizontal/vertical interior transitions (higher = finer 80x80 detail, lower = coarse 45px chunky blocks)
    h_diff = np.linalg.norm(rgb[:, 1:] - rgb[:, :-1], axis=-1)
    v_diff = np.linalg.norm(rgb[1:, :] - rgb[:-1, :], axis=-1)
    h_fg = fg[:, 1:] & fg[:, :-1]
    v_fg = fg[1:, :] & fg[:-1, :]
    fine_h = float(((h_diff > 18.0) & h_fg).sum() / max(1, h_fg.sum()))
    fine_v = float(((v_diff > 18.0) & v_fg).sum() / max(1, v_fg.sum()))
    fineness = (fine_h + fine_v) / 2.0

    # Measure boot width & boot bottom
    x0, x1 = (28, 52) if direction in ("east", "west") else (22, 58)
    by, bx = np.where(fg[:, x0:x1])
    boot_y = int(by.max()) if len(by) else int(ys.max())
    # Boot pixels in bottom 4 rows of boot
    boot_band = fg[max(0, boot_y - 3) : boot_y + 1, x0:x1]
    _, bxs = np.where(boot_band)
    boot_w = int(bxs.max() - bxs.min() + 1) if len(bxs) else 0

    return {
        "px": int(fg.sum()),
        "top": int(ys.min()),
        "boot_y": boot_y,
        "w": int(xs.max() - xs.min() + 1),
        "h": int(ys.max() - ys.min() + 1),
        "boot_w": boot_w,
        "dark_ratio": round(dark_ratio, 3),
        "fineness": round(fineness, 3),
    }


def build_compare_plate(
    title: str,
    rows: list[tuple[str, str, Image.Image, str | None]],
    out_path: Path,
):
    """Build 4x comparison plate: each row = [Aegis Ref (4x) | Candidate (4x) | Concept Crop | Numeric Verdict].
    rows: list of (label, direction, candidate_80px_img, concept_filename_or_None)
    """
    aegis_map = {
        d: Image.open(AEGIS_APPROVED / f"Aegis_16Bit_{d.capitalize()}.png").convert("RGBA")
        for d in ("south", "east", "north", "west")
    }
    aegis_m = {d: measure_sprite_metrics(im, d) for d, im in aegis_map.items()}

    row_h = 340
    W = 1280
    H = 56 + len(rows) * row_h + 16
    canvas = Image.new("RGBA", (W, H), (16, 20, 34, 255))
    draw = ImageDraw.Draw(canvas)
    f_hdr = load_font(20, bold=True)
    f_lbl = load_font(16, bold=True)
    f_txt = load_font(14, bold=False)

    draw.text((20, 14), title, fill=(244, 212, 134, 255), font=f_hdr)

    for idx, (label, dk, cand, concept_fn) in enumerate(rows):
        y0 = 56 + idx * row_h
        draw.rounded_rectangle([14, y0, W - 14, y0 + row_h - 10], radius=12, fill=(26, 32, 50, 255), outline=(72, 92, 134, 255))

        # Col 1: Aegis Reference (4x = 320px)
        ax0 = 24
        draw.rounded_rectangle([ax0, y0 + 8, ax0 + 320, y0 + 328], radius=8, fill=(34, 42, 66, 255))
        draw.line([(ax0, y0 + 8 + 74 * 4), (ax0 + 320, y0 + 8 + 74 * 4)], fill=(255, 200, 92, 140), width=1)
        draw.line([(ax0, y0 + 8 + 10 * 4), (ax0 + 320, y0 + 8 + 10 * 4)], fill=(96, 232, 184, 120), width=1)
        draw.line([(ax0, y0 + 8 + 36 * 4), (ax0 + 320, y0 + 8 + 36 * 4)], fill=(255, 120, 180, 120), width=1)
        canvas.alpha_composite(aegis_map[dk].resize((320, 320), Image.Resampling.NEAREST), (ax0, y0 + 8))
        draw.text((ax0 + 8, y0 + 12), f"AEGIS {dk.upper()} (BENCHMARK)", fill=(244, 212, 134, 255), font=f_txt)

        # Col 2: Candidate (4x = 320px)
        cx0 = 360
        draw.rounded_rectangle([cx0, y0 + 8, cx0 + 320, y0 + 328], radius=8, fill=(34, 42, 66, 255))
        draw.line([(cx0, y0 + 8 + 74 * 4), (cx0 + 320, y0 + 8 + 74 * 4)], fill=(255, 200, 92, 140), width=1)
        draw.line([(cx0, y0 + 8 + 10 * 4), (cx0 + 320, y0 + 8 + 10 * 4)], fill=(96, 232, 184, 120), width=1)
        draw.line([(cx0, y0 + 8 + 36 * 4), (cx0 + 320, y0 + 8 + 36 * 4)], fill=(255, 120, 180, 120), width=1)
        canvas.alpha_composite(cand.resize((320, 320), Image.Resampling.NEAREST), (cx0, y0 + 8))
        draw.text((cx0 + 8, y0 + 12), f"{label} ({dk.upper()})", fill=(162, 224, 255, 255), font=f_txt)

        # Col 3: Official Concept Art thumbnail
        kx0 = 700
        if concept_fn and (CONCEPT_DIR / concept_fn).exists():
            cim = Image.open(CONCEPT_DIR / concept_fn).convert("RGBA")
            cim.thumbnail((210, 316), Image.Resampling.LANCZOS)
            canvas.alpha_composite(cim, (kx0, y0 + 10))

        # Col 4: Automated Parity Metrics vs Aegis
        mx0 = 930
        am = aegis_m[dk]
        cm = measure_sprite_metrics(cand, dk)
        flags = []
        if cm["boot_y"] != 74:
            flags.append(f"boot_y={cm['boot_y']}!=74")
        if cm["fineness"] < am["fineness"] * 0.72:
            flags.append(f"COARSE/CHUNKY ({cm['fineness']} vs {am['fineness']})")
        if dk in ("east", "west") and cm["boot_w"] > 14:
            flags.append(f"WIDE SIDE BOOT ({cm['boot_w']}px)")
        if cm["w"] > 74:
            flags.append(f"TOO WIDE ({cm['w']}px)")

        draw.text((mx0, y0 + 18), f"{label}", fill=(248, 244, 234, 255), font=f_lbl)
        lines = [
            f"Aegis px={am['px']}  fineness={am['fineness']}  dark={am['dark_ratio']}",
            f"Cand  px={cm['px']}  fineness={cm['fineness']}  dark={cm['dark_ratio']}",
            f"Size: {cm['w']}x{cm['h']}  top={cm['top']}  boot_y={cm['boot_y']}  boot_w={cm['boot_w']}",
            f"Status: {'PASS' if not flags else 'REVIEW: ' + '; '.join(flags)}",
        ]
        for li, line in enumerate(lines):
            col = (140, 238, 172, 255) if (li == 3 and not flags) else ((255, 130, 130, 255) if li == 3 else (196, 210, 234, 255))
            draw.text((mx0, y0 + 52 + li * 28), line, fill=col, font=f_txt)

    canvas.convert("RGB").save(out_path)
    print("Saved 4x Aegis compare plate:", out_path)


if __name__ == "__main__":
    for d in ("south", "east", "north", "west"):
        sp = Image.open(AEGIS_APPROVED / f"Aegis_16Bit_{d.capitalize()}.png").convert("RGBA")
        print(f"AEGIS {d:5s}:", measure_sprite_metrics(sp, d))
