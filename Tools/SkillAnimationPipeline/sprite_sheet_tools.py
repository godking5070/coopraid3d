#!/usr/bin/env python3
"""Deterministic 2D sprite-sheet utilities and automated technical QC.

Subcommands:
  slice   Slice a raw grid sprite sheet into uniform RGBA frames, optional
          edge-connected background keying, and rebuild sheet/contact/GIF.
  pack    Pack frames/*.png into sheet.png, contact_sheet.png, and preview.gif.
  inspect Run automated pixel/layout/motion QC and write qc_report.json.
"""

from __future__ import annotations

import argparse
import json
import math
import sys
from collections import deque
from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image, ImageDraw, ImageFont


def _ensure_rgba(img: Image.Image) -> Image.Image:
    return img.convert("RGBA") if img.mode != "RGBA" else img


def _flood_remove_background(
    img: Image.Image,
    tolerance: int = 28,
    feather: int = 12,
) -> Image.Image:
    """Remove solid background connected to image borders using border median color."""
    rgba = _ensure_rgba(img)
    arr = np.array(rgba, dtype=np.int16)
    h, w, _ = arr.shape

    # If image already has substantial transparency along borders, keep alpha as-is.
    border_alpha = np.concatenate([
        arr[0, :, 3], arr[-1, :, 3], arr[:, 0, 3], arr[:, -1, 3]
    ])
    if float(np.mean(border_alpha < 16)) > 0.5:
        return rgba

    # Estimate background RGB from corners + border pixels.
    border_rgb = np.concatenate([
        arr[0, :, :3], arr[-1, :, :3], arr[:, 0, :3], arr[:, -1, :3]
    ], axis=0)
    bg_rgb = np.median(border_rgb, axis=0)

    dist = np.sqrt(np.sum((arr[:, :, :3] - bg_rgb) ** 2, axis=2))
    candidate = dist <= (tolerance + feather)

    visited = np.zeros((h, w), dtype=bool)
    queue: deque[tuple[int, int]] = deque()

    for x in range(w):
        if candidate[0, x]:
            visited[0, x] = True
            queue.append((0, x))
        if candidate[h - 1, x] and not visited[h - 1, x]:
            visited[h - 1, x] = True
            queue.append((h - 1, x))
    for y in range(h):
        if candidate[y, 0] and not visited[y, 0]:
            visited[y, 0] = True
            queue.append((y, 0))
        if candidate[y, w - 1] and not visited[y, w - 1]:
            visited[y, w - 1] = True
            queue.append((y, w - 1))

    while queue:
        cy, cx = queue.popleft()
        for ny, nx in ((cy - 1, cx), (cy + 1, cx), (cy, cx - 1), (cy, cx + 1)):
            if 0 <= ny < h and 0 <= nx < w and not visited[ny, nx] and candidate[ny, nx]:
                visited[ny, nx] = True
                queue.append((ny, nx))

    out = arr.astype(np.uint8)
    bg_mask = visited & (dist <= tolerance)
    out[bg_mask, 3] = 0

    if feather > 0:
        edge_mask = visited & (dist > tolerance) & (dist <= tolerance + feather)
        ratio = np.clip((dist[edge_mask] - tolerance) / float(feather), 0.0, 1.0)
        out[edge_mask, 3] = (out[edge_mask, 3].astype(np.float32) * ratio).astype(np.uint8)

    return Image.fromarray(out, mode="RGBA")


def _fit_frame(
    frame: Image.Image,
    frame_size: int,
    recenter: bool = False,
    safe_margin_ratio: float = 0.08,
) -> Image.Image:
    rgba = _ensure_rgba(frame)
    if not recenter:
        if rgba.size != (frame_size, frame_size):
            rgba = rgba.resize((frame_size, frame_size), Image.Resampling.LANCZOS)
        return rgba

    bbox = rgba.getbbox()
    canvas = Image.new("RGBA", (frame_size, frame_size), (0, 0, 0, 0))
    if bbox is None:
        return canvas

    cropped = rgba.crop(bbox)
    usable = max(1, int(round(frame_size * (1.0 - 2.0 * safe_margin_ratio))))
    cw, ch = cropped.size
    scale = min(usable / float(cw), usable / float(ch), 1.0)
    nw = max(1, int(round(cw * scale)))
    nh = max(1, int(round(ch * scale)))
    resized = cropped.resize((nw, nh), Image.Resampling.LANCZOS)
    ox = (frame_size - nw) // 2
    oy = (frame_size - nh) // 2
    canvas.paste(resized, (ox, oy), resized)
    return canvas


def _make_checkerboard(width: int, height: int, tile: int = 16) -> Image.Image:
    ys = np.arange(height)[:, None] // tile
    xs = np.arange(width)[None, :] // tile
    parity = (xs + ys) % 2
    c1 = np.array([34, 38, 46, 255], dtype=np.uint8)
    c2 = np.array([52, 58, 70, 255], dtype=np.uint8)
    grid = np.where(parity[:, :, None] == 0, c1, c2)
    return Image.fromarray(grid, mode="RGBA")


def _build_outputs(
    frames: list[Image.Image],
    out_dir: Path,
    frame_size: int,
    columns: int,
    fps: int,
    safe_margin_ratio: float = 0.06,
) -> dict[str, Any]:
    out_dir.mkdir(parents=True, exist_ok=True)
    frames_dir = out_dir / "frames"
    frames_dir.mkdir(parents=True, exist_ok=True)

    # Clean stale frame PNGs beyond current count.
    for old in frames_dir.glob("frame_*.png"):
        old.unlink()

    n = len(frames)
    rows = max(1, math.ceil(n / float(columns)))
    sheet_w = columns * frame_size
    sheet_h = rows * frame_size
    sheet = Image.new("RGBA", (sheet_w, sheet_h), (0, 0, 0, 0))

    # Contact sheet with checkerboard backdrop + guides + frame labels for Reviewer AI.
    header_h = 34
    pad = 8
    cell_w = frame_size + pad * 2
    cell_h = frame_size + pad * 2 + 20
    contact_w = columns * cell_w
    contact_h = header_h + rows * cell_h
    contact = Image.new("RGBA", (contact_w, contact_h), (20, 22, 28, 255))
    draw = ImageDraw.Draw(contact)
    font = ImageFont.load_default()
    draw.text(
        (10, 10),
        f"CONTACT SHEET | {n} frames | {frame_size}x{frame_size} | grid {columns}x{rows} | {fps} FPS",
        fill=(230, 236, 245, 255),
        font=font,
    )

    margin_px = int(round(frame_size * safe_margin_ratio))

    for idx, frame in enumerate(frames):
        rgba = _ensure_rgba(frame)
        if rgba.size != (frame_size, frame_size):
            rgba = rgba.resize((frame_size, frame_size), Image.Resampling.LANCZOS)
        rgba.save(frames_dir / f"frame_{idx:02d}.png")

        col = idx % columns
        row = idx // columns
        sx = col * frame_size
        sy = row * frame_size
        sheet.paste(rgba, (sx, sy), rgba)

        cx = col * cell_w + pad
        cy = header_h + row * cell_h + pad
        checker = _make_checkerboard(frame_size, frame_size, tile=max(8, frame_size // 16))
        checker.alpha_composite(rgba)
        contact.paste(checker, (cx, cy))

        # Cell border, safe-margin guide, center crosshair, and bounding box.
        draw.rectangle([cx, cy, cx + frame_size - 1, cy + frame_size - 1], outline=(110, 120, 140, 255), width=1)
        draw.rectangle(
            [cx + margin_px, cy + margin_px, cx + frame_size - 1 - margin_px, cy + frame_size - 1 - margin_px],
            outline=(70, 165, 255, 160),
            width=1,
        )
        mid_x = cx + frame_size // 2
        mid_y = cy + frame_size // 2
        draw.line([(mid_x - 6, mid_y), (mid_x + 6, mid_y)], fill=(255, 210, 70, 200), width=1)
        draw.line([(mid_x, mid_y - 6), (mid_x, mid_y + 6)], fill=(255, 210, 70, 200), width=1)

        bbox = rgba.getbbox()
        if bbox is not None:
            bx0, by0, bx1, by1 = bbox
            draw.rectangle([cx + bx0, cy + by0, cx + bx1 - 1, cy + by1 - 1], outline=(80, 240, 140, 200), width=1)
            label = f"F{idx:02d} ({bx1 - bx0}x{by1 - by0})"
        else:
            label = f"F{idx:02d} (EMPTY)"
        draw.text((cx + 2, cy + frame_size + 4), label, fill=(220, 226, 236, 255), font=font)

    sheet_path = out_dir / "sheet.png"
    contact_path = out_dir / "contact_sheet.png"
    gif_path = out_dir / "preview.gif"

    sheet.save(sheet_path)
    contact.save(contact_path)

    # Save animated GIF preview over dark backdrop so alpha edges are easy to inspect.
    gif_frames = []
    for frame in frames:
        bg = Image.new("RGBA", (frame_size, frame_size), (24, 28, 36, 255))
        bg.alpha_composite(_ensure_rgba(frame))
        gif_frames.append(bg.convert("P", palette=Image.Palette.ADAPTIVE))
    if gif_frames:
        gif_frames[0].save(
            gif_path,
            save_all=True,
            append_images=gif_frames[1:],
            duration=max(20, int(round(1000.0 / max(1, fps)))),
            loop=0,
            disposal=2,
        )

    return {
        "sheet": str(sheet_path),
        "contact_sheet": str(contact_path),
        "preview_gif": str(gif_path),
        "frames_dir": str(frames_dir),
        "frame_count": n,
        "frame_size": frame_size,
        "columns": columns,
        "rows": rows,
        "sheet_width": sheet_w,
        "sheet_height": sheet_h,
        "fps": fps,
    }


def cmd_slice(args: argparse.Namespace) -> int:
    src = Image.open(args.input)
    rgba = _ensure_rgba(src)
    sw, sh = rgba.size
    cols = args.columns
    rows = args.rows if args.rows > 0 else max(1, math.ceil(args.frames / float(cols)))
    cell_w = sw / float(cols)
    cell_h = sh / float(rows)

    frames: list[Image.Image] = []
    for idx in range(args.frames):
        col = idx % cols
        row = idx // cols
        x0 = int(round(col * cell_w))
        y0 = int(round(row * cell_h))
        x1 = int(round((col + 1) * cell_w))
        y1 = int(round((row + 1) * cell_h))
        cell = rgba.crop((x0, y0, x1, y1))
        if args.remove_bg:
            cell = _flood_remove_background(cell, tolerance=args.bg_tolerance, feather=args.bg_feather)
        cell = _fit_frame(cell, args.frame_size, recenter=args.recenter)
        frames.append(cell)

    result = _build_outputs(frames, Path(args.out_dir), args.frame_size, cols, args.fps)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


def cmd_pack(args: argparse.Namespace) -> int:
    out_dir = Path(args.out_dir)
    frames_dir = Path(args.frames_dir) if args.frames_dir else (out_dir / "frames")
    paths = sorted(frames_dir.glob("*.png"))
    if not paths:
        print(json.dumps({"error": f"No PNG files found in {frames_dir}"}), file=sys.stderr)
        return 1

    frames: list[Image.Image] = []
    for p in paths:
        img = _ensure_rgba(Image.open(p))
        if args.remove_bg:
            img = _flood_remove_background(img, tolerance=args.bg_tolerance, feather=args.bg_feather)
        img = _fit_frame(img, args.frame_size, recenter=args.recenter)
        frames.append(img)

    result = _build_outputs(frames, out_dir, args.frame_size, args.columns, args.fps)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


def cmd_inspect(args: argparse.Namespace) -> int:
    out_dir = Path(args.out_dir)
    sheet_path = out_dir / "sheet.png"
    contact_path = out_dir / "contact_sheet.png"
    manifest_path = out_dir / "manifest.json"
    frames_dir = out_dir / "frames"

    errors: list[str] = []
    warnings: list[str] = []
    frame_stats: list[dict[str, Any]] = []

    expected_frames = args.frames
    frame_size = args.frame_size
    columns = args.columns
    rows = max(1, math.ceil(expected_frames / float(columns)))

    for req_name, req_path in (
        ("sheet.png", sheet_path),
        ("contact_sheet.png", contact_path),
        ("manifest.json", manifest_path),
    ):
        if not req_path.exists():
            errors.append(f"Missing required artifact: {req_name}")

    manifest_data = None
    if manifest_path.exists():
        try:
            manifest_data = json.loads(manifest_path.read_text(encoding="utf-8"))
            for key in ("job_id", "skill_key", "skill_name", "frame_size", "frame_count", "columns", "fps"):
                if key not in manifest_data:
                    errors.append(f"manifest.json missing required field '{key}'")
        except Exception as exc:
            errors.append(f"Invalid manifest.json: {exc}")

    if sheet_path.exists():
        sheet = Image.open(sheet_path)
        if sheet.mode != "RGBA":
            errors.append(f"sheet.png mode is '{sheet.mode}', expected 'RGBA'")
        exp_w, exp_h = columns * frame_size, rows * frame_size
        if sheet.size != (exp_w, exp_h):
            errors.append(f"sheet.png size is {sheet.size}, expected ({exp_w}, {exp_h})")
        sheet_arr = np.array(_ensure_rgba(sheet))
        border_opaque_ratio = float(
            np.mean(
                np.concatenate([
                    sheet_arr[0, :, 3],
                    sheet_arr[-1, :, 3],
                    sheet_arr[:, 0, 3],
                    sheet_arr[:, -1, 3],
                ]) > 200
            )
        )
        if border_opaque_ratio > 0.35:
            errors.append(
                f"sheet.png outer border is {border_opaque_ratio:.0%} opaque (possible unremoved background)"
            )

    frame_paths = sorted(frames_dir.glob("frame_*.png")) if frames_dir.exists() else []
    if len(frame_paths) != expected_frames:
        errors.append(f"Expected {expected_frames} frames in frames/, found {len(frame_paths)}")

    prev_arr: np.ndarray | None = None
    duplicate_pairs: list[list[int]] = []
    centers: list[tuple[float, float]] = []
    clipped_frames: list[int] = []
    empty_frames: list[int] = []
    opaque_bg_frames: list[int] = []

    for idx, fp in enumerate(frame_paths):
        img = Image.open(fp)
        if img.mode != "RGBA":
            errors.append(f"{fp.name}: mode is '{img.mode}', expected 'RGBA'")
        if img.size != (frame_size, frame_size):
            errors.append(f"{fp.name}: size is {img.size}, expected ({frame_size}, {frame_size})")

        arr = np.array(_ensure_rgba(img))
        alpha = arr[:, :, 3]
        non_empty_mask = alpha > 16
        coverage = float(np.mean(non_empty_mask))

        # Corner transparency check (detects unremoved solid backgrounds).
        corners = [
            int(alpha[0, 0]), int(alpha[0, -1]),
            int(alpha[-1, 0]), int(alpha[-1, -1]),
        ]
        if all(c > 220 for c in corners):
            opaque_bg_frames.append(idx)

        bbox = img.getbbox()
        touches_edge = False
        center = None
        if bbox is None or coverage < 0.002:
            empty_frames.append(idx)
        else:
            x0, y0, x1, y1 = bbox
            if x0 <= 1 or y0 <= 1 or x1 >= frame_size - 1 or y1 >= frame_size - 1:
                touches_edge = True
                clipped_frames.append(idx)
            cx = (x0 + x1) / 2.0 / float(frame_size)
            cy = (y0 + y1) / 2.0 / float(frame_size)
            center = [round(cx, 3), round(cy, 3)]
            centers.append((cx, cy))

        mad = None
        if prev_arr is not None and prev_arr.shape == arr.shape:
            mad = float(np.mean(np.abs(arr.astype(np.float32) - prev_arr.astype(np.float32))))
            if mad < 0.6:
                duplicate_pairs.append([idx - 1, idx])
        prev_arr = arr

        frame_stats.append({
            "index": idx,
            "file": fp.name,
            "coverage": round(coverage, 4),
            "bbox": list(bbox) if bbox else None,
            "center_norm": center,
            "touches_edge": touches_edge,
            "diff_from_prev": round(mad, 3) if mad is not None else None,
        })

    if opaque_bg_frames:
        errors.append(
            f"Opaque corners detected in frames {opaque_bg_frames} (background must be transparent RGBA)"
        )
    if empty_frames:
        errors.append(f"Empty or near-empty frames detected: {empty_frames}")
    if duplicate_pairs:
        warnings.append(f"Nearly identical consecutive frames detected: {duplicate_pairs}")
    if len(clipped_frames) > max(1, expected_frames // 3):
        warnings.append(
            f"Frames touching cell border (possible clipping): {clipped_frames}"
        )
    elif clipped_frames:
        warnings.append(f"Minor edge contact in frames: {clipped_frames}")

    if len(centers) >= 2:
        xs = [c[0] for c in centers]
        ys = [c[1] for c in centers]
        drift = max(max(xs) - min(xs), max(ys) - min(ys))
        if drift > 0.35:
            warnings.append(f"Large pivot/center drift across frames ({drift:.2f} of frame size)")

    report = {
        "passed": len(errors) == 0,
        "out_dir": str(out_dir),
        "expected": {
            "frame_count": expected_frames,
            "frame_size": frame_size,
            "columns": columns,
            "rows": rows,
        },
        "errors": errors,
        "warnings": warnings,
        "frame_stats": frame_stats,
        "manifest": manifest_data,
    }

    report_path = out_dir / "qc_report.json"
    out_dir.mkdir(parents=True, exist_ok=True)
    report_path.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0 if report["passed"] else 2


def main() -> int:
    parser = argparse.ArgumentParser(description="2D Sprite Sheet Tools & Technical QC")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_slice = sub.add_parser("slice", help="Slice a grid sprite sheet PNG into uniform frames + outputs")
    p_slice.add_argument("--input", required=True, help="Raw input PNG path")
    p_slice.add_argument("--out-dir", required=True, help="Output skill directory")
    p_slice.add_argument("--frame-size", type=int, default=256)
    p_slice.add_argument("--frames", type=int, default=8)
    p_slice.add_argument("--columns", type=int, default=4)
    p_slice.add_argument("--rows", type=int, default=0)
    p_slice.add_argument("--fps", type=int, default=12)
    p_slice.add_argument("--remove-bg", action="store_true")
    p_slice.add_argument("--bg-tolerance", type=int, default=28)
    p_slice.add_argument("--bg-feather", type=int, default=12)
    p_slice.add_argument("--recenter", action="store_true")
    p_slice.set_defaults(func=cmd_slice)

    p_pack = sub.add_parser("pack", help="Pack frames/*.png into sheet.png, contact_sheet.png, preview.gif")
    p_pack.add_argument("--out-dir", required=True)
    p_pack.add_argument("--frames-dir", default="")
    p_pack.add_argument("--frame-size", type=int, default=256)
    p_pack.add_argument("--columns", type=int, default=4)
    p_pack.add_argument("--fps", type=int, default=12)
    p_pack.add_argument("--remove-bg", action="store_true")
    p_pack.add_argument("--bg-tolerance", type=int, default=28)
    p_pack.add_argument("--bg-feather", type=int, default=12)
    p_pack.add_argument("--recenter", action="store_true")
    p_pack.set_defaults(func=cmd_pack)

    p_inspect = sub.add_parser("inspect", help="Run automated technical QC and write qc_report.json")
    p_inspect.add_argument("--out-dir", required=True)
    p_inspect.add_argument("--frame-size", type=int, default=256)
    p_inspect.add_argument("--frames", type=int, default=8)
    p_inspect.add_argument("--columns", type=int, default=4)
    p_inspect.set_defaults(func=cmd_inspect)

    ns = parser.parse_args()
    return ns.func(ns)


if __name__ == "__main__":
    raise SystemExit(main())
