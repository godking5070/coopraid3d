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
import hashlib
import json
import math
import shutil
import subprocess
import sys
import tempfile
from collections import deque
from datetime import datetime
from pathlib import Path
from typing import Any

if hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

try:
    import numpy as np
    from PIL import Image, ImageDraw, ImageFont
except ImportError:
    np = None  # type: ignore[assignment]
    Image = ImageDraw = ImageFont = None  # type: ignore[assignment]


def _require_imaging() -> None:
    if np is None or Image is None:
        raise RuntimeError(
            "Pillow and numpy are required for image subcommands (slice/pack/inspect/motion-check). "
            "Run with the system Python interpreter that has PIL and numpy installed."
        )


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
    pixel_art: bool = False,
) -> Image.Image:
    rgba = _ensure_rgba(frame)
    resample = Image.Resampling.NEAREST if pixel_art else Image.Resampling.LANCZOS
    if not recenter:
        if rgba.size != (frame_size, frame_size):
            rgba = rgba.resize((frame_size, frame_size), resample)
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
    resized = cropped.resize((nw, nh), resample)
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
    pixel_art: bool = False,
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

    resample = Image.Resampling.NEAREST if pixel_art else Image.Resampling.LANCZOS
    for idx, frame in enumerate(frames):
        rgba = _ensure_rgba(frame)
        if rgba.size != (frame_size, frame_size):
            rgba = rgba.resize((frame_size, frame_size), resample)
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
    mp4_path = out_dir / "preview.mp4"

    sheet.save(sheet_path)
    contact.save(contact_path)

    # Save animated GIF preview over dark backdrop so alpha edges are easy to inspect.
    gif_frames = []
    rgb_preview_frames = []
    for frame in frames:
        bg = Image.new("RGBA", (frame_size, frame_size), (24, 28, 36, 255))
        bg.alpha_composite(_ensure_rgba(frame))
        rgb_preview_frames.append(bg.convert("RGB"))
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

    mp4_written = _export_preview_mp4(rgb_preview_frames, mp4_path, fps=fps, loops=3)

    return {
        "sheet": str(sheet_path),
        "contact_sheet": str(contact_path),
        "preview_gif": str(gif_path),
        "preview_mp4": str(mp4_path) if mp4_written else "",
        "frames_dir": str(frames_dir),
        "frame_count": n,
        "frame_size": frame_size,
        "columns": columns,
        "rows": rows,
        "sheet_width": sheet_w,
        "sheet_height": sheet_h,
        "fps": fps,
    }


def _export_preview_mp4(
    rgb_frames: list[Image.Image],
    mp4_path: Path,
    fps: int = 12,
    loops: int = 3,
) -> bool:
    """Export looped H.264 MP4 preview via ffmpeg if available on PATH."""
    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg or not rgb_frames:
        return False
    w, h = rgb_frames[0].size
    # H.264 yuv420p requires even dimensions.
    ew = w if w % 2 == 0 else w + 1
    eh = h if h % 2 == 0 else h + 1
    with tempfile.TemporaryDirectory(prefix="astella_mp4_") as tmp:
        tmp_dir = Path(tmp)
        seq_idx = 0
        for _ in range(max(1, loops)):
            for img in rgb_frames:
                if img.size != (ew, eh):
                    canvas = Image.new("RGB", (ew, eh), (24, 28, 36))
                    canvas.paste(img, (0, 0))
                    canvas.save(tmp_dir / f"seq_{seq_idx:04d}.png")
                else:
                    img.save(tmp_dir / f"seq_{seq_idx:04d}.png")
                seq_idx += 1
        cmd = [
            ffmpeg,
            "-y",
            "-loglevel",
            "error",
            "-framerate",
            str(max(1, fps)),
            "-i",
            str(tmp_dir / "seq_%04d.png"),
            "-c:v",
            "libx264",
            "-pix_fmt",
            "yuv420p",
            "-movflags",
            "+faststart",
            str(mp4_path),
        ]
        proc = subprocess.run(cmd, capture_output=True, text=True)
        return proc.returncode == 0 and mp4_path.exists()


def _sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def _collect_approval_hashes(out_dir: Path) -> dict[str, str]:
    hashes: dict[str, str] = {}
    for rel in ("sheet.png", "manifest.json"):
        p = out_dir / rel
        if p.exists():
            hashes[rel] = _sha256_file(p)
    frames_dir = out_dir / "frames"
    if frames_dir.exists():
        for fp in sorted(frames_dir.glob("frame_*.png")):
            hashes[f"frames/{fp.name}"] = _sha256_file(fp)
    return hashes


def _temporal_tint(t: float) -> tuple[float, float, float]:
    """Color ramp across time: cyan (early) -> white (mid) -> warm orange-magenta (late)."""
    t = max(0.0, min(1.0, t))
    if t < 0.5:
        u = t * 2.0
        return (0.25 + 0.75 * u, 0.85 + 0.15 * u, 1.0)
    u = (t - 0.5) * 2.0
    return (1.0, 1.0 - 0.55 * u, 1.0 - 0.35 * u)


def cmd_motion_check(args: argparse.Namespace) -> int:
    """Build onion-skin/frame-diff motion diagnostics and temporal motion_report.json."""
    _require_imaging()
    out_dir = Path(args.out_dir)
    frames_dir = out_dir / "frames"
    manifest_path = out_dir / "manifest.json"
    frame_paths = sorted(frames_dir.glob("frame_*.png")) if frames_dir.exists() else []

    fps = args.fps
    if manifest_path.exists():
        try:
            m = json.loads(manifest_path.read_text(encoding="utf-8"))
            if isinstance(m.get("fps"), (int, float)) and m["fps"] > 0:
                fps = int(round(m["fps"]))
        except Exception:
            pass

    errors: list[str] = []
    warnings: list[str] = []
    if len(frame_paths) < 2:
        errors.append(f"Need at least 2 frames for motion check, found {len(frame_paths)}")
        report = {"passed": False, "errors": errors, "warnings": warnings}
        (out_dir / "motion_report.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
        print(json.dumps(report, ensure_ascii=False, indent=2))
        return 2

    frames = [_ensure_rgba(Image.open(p)) for p in frame_paths]
    w, h = frames[0].size
    n = len(frames)

    # Ensure preview.mp4 exists when ffmpeg is available.
    mp4_path = out_dir / "preview.mp4"
    if not mp4_path.exists():
        rgb_preview = []
        for f in frames:
            bg = Image.new("RGBA", (w, h), (24, 28, 36, 255))
            bg.alpha_composite(f)
            rgb_preview.append(bg.convert("RGB"))
        _export_preview_mp4(rgb_preview, mp4_path, fps=fps, loops=3)

    arrays = [np.array(f, dtype=np.float32) for f in frames]
    coverages: list[float] = []
    centroids: list[tuple[float, float] | None] = []
    bboxes: list[list[int] | None] = []
    brightnesses: list[float] = []

    for f, arr in zip(frames, arrays):
        alpha = arr[:, :, 3]
        mask = alpha > 16.0
        cov = float(np.mean(mask))
        coverages.append(cov)
        bbox = f.getbbox()
        bboxes.append(list(bbox) if bbox else None)
        if np.any(mask):
            ys, xs = np.nonzero(mask)
            weights = alpha[mask]
            cx = float(np.sum(xs * weights) / np.sum(weights))
            cy = float(np.sum(ys * weights) / np.sum(weights))
            centroids.append((cx, cy))
            lum = 0.299 * arr[:, :, 0] + 0.587 * arr[:, :, 1] + 0.114 * arr[:, :, 2]
            brightnesses.append(float(np.mean(lum[mask])))
        else:
            centroids.append(None)
            brightnesses.append(0.0)

    pair_mads: list[float] = []
    centroid_steps: list[float] = []
    frozen_pairs: list[list[int]] = []
    diff_images: list[Image.Image] = []

    for i in range(n - 1):
        diff = np.abs(arrays[i + 1] - arrays[i])
        mad = float(np.mean(diff))
        pair_mads.append(mad)
        if mad < 0.6:
            frozen_pairs.append([i, i + 1])

        # Build visual diff heatmap tile.
        mag = np.clip(np.mean(diff, axis=2) * 3.0, 0, 255).astype(np.uint8)
        heat = np.zeros((h, w, 4), dtype=np.uint8)
        heat[:, :, 0] = mag
        heat[:, :, 1] = np.clip(mag.astype(np.int32) * 2 - 180, 0, 255).astype(np.uint8)
        heat[:, :, 2] = np.clip(255 - mag.astype(np.int32), 30, 140).astype(np.uint8)
        heat[:, :, 3] = 255
        diff_images.append(Image.fromarray(heat, mode="RGBA"))

        c0, c1 = centroids[i], centroids[i + 1]
        if c0 is not None and c1 is not None:
            centroid_steps.append(math.hypot(c1[0] - c0[0], c1[1] - c0[1]))
        else:
            centroid_steps.append(0.0)

    peak_cov = max(coverages) if coverages else 0.0
    peak_idx = int(np.argmax(coverages)) if coverages else 0
    end_dissipation_ratio = round(coverages[-1] / peak_cov, 3) if peak_cov > 1e-6 else 0.0

    # Detect single-frame flicker spikes (bright -> sudden collapse -> bright).
    flicker_frames: list[int] = []
    for i in range(1, n - 1):
        neighbors = min(coverages[i - 1], coverages[i + 1])
        if neighbors > 0.02 and coverages[i] < neighbors * 0.35:
            flicker_frames.append(i)

    max_jump_px = max(centroid_steps) if centroid_steps else 0.0
    mean_jump_px = float(np.mean(centroid_steps)) if centroid_steps else 0.0
    max_mad = max(pair_mads) if pair_mads else 0.0

    if max_mad < 0.8:
        errors.append("No detectable frame-to-frame animation motion (all frames are nearly identical)")
    if len(frozen_pairs) > max(1, (n - 1) // 2):
        errors.append(f"Over half of frame transitions are frozen/duplicated: {frozen_pairs}")
    elif frozen_pairs:
        warnings.append(f"Frozen/duplicated frame pairs detected: {frozen_pairs}")
    if flicker_frames:
        warnings.append(f"Possible single-frame visibility drop/flicker at frames: {flicker_frames}")
    if max_jump_px > max(w, h) * 0.25:
        warnings.append(
            f"Large single-step centroid jump ({max_jump_px:.1f}px > 25% of frame size) — check pivot stability"
        )

    # Render motion_diagnostics.png for the Animation Reviewer AI.
    tile = min(144, max(96, w // 2))
    pad = 8
    header_h = 34
    strip_w = max(n * (tile + pad) + pad, 640)
    row1_h = tile + 28  # Timestamped filmstrip
    onion_size = min(256, max(192, tile * 2))
    row2_h = onion_size + 32  # Onion-skin overlay + pivot path + metrics panel
    row3_h = tile + 28  # Consecutive frame-diff strip
    row4_h = 110        # Coverage & motion-delta curves
    total_h = header_h + row1_h + row2_h + row3_h + row4_h + pad * 5

    diag = Image.new("RGBA", (strip_w, total_h), (18, 20, 26, 255))
    draw = ImageDraw.Draw(diag)
    font = ImageFont.load_default()

    duration_s = n / float(max(1, fps))
    draw.text(
        (10, 10),
        f"MOTION DIAGNOSTICS | {n}f @ {fps}FPS ({duration_s:.2f}s) | peak=F{peak_idx:02d} | max_jump={max_jump_px:.1f}px",
        fill=(235, 240, 248, 255),
        font=font,
    )

    # Row 1: Timestamped playback filmstrip
    y_r1 = header_h + pad
    draw.text((10, y_r1), "1. PLAYBACK FILMSTRIP (timestamps + centroid dot)", fill=(160, 200, 255, 255), font=font)
    y_r1 += 14
    for i, f in enumerate(frames):
        x = pad + i * (tile + pad)
        bg = Image.new("RGBA", (tile, tile), (26, 30, 40, 255))
        resized = f.resize((tile, tile), Image.Resampling.LANCZOS)
        bg.alpha_composite(resized)
        diag.paste(bg, (x, y_r1))
        draw.rectangle([x, y_r1, x + tile - 1, y_r1 + tile - 1], outline=(90, 100, 120, 255), width=1)
        if centroids[i] is not None:
            px = x + int(round(centroids[i][0] * tile / float(w)))
            py = y_r1 + int(round(centroids[i][1] * tile / float(h)))
            draw.ellipse([px - 3, py - 3, px + 3, py + 3], fill=(255, 220, 60, 255), outline=(0, 0, 0, 255))
        draw.text((x + 2, y_r1 + tile + 2), f"F{i:02d} {i / float(fps):.2f}s", fill=(215, 222, 234, 255), font=font)

    # Row 2: Onion-skin overlay + centroid trajectory
    y_r2 = y_r1 + tile + 18 + pad
    draw.text(
        (10, y_r2),
        "2. ONION-SKIN OVERLAY (Cyan=Early -> White=Mid -> Orange=Late) + PIVOT PATH",
        fill=(160, 200, 255, 255),
        font=font,
    )
    y_r2 += 14
    onion_acc = np.zeros((h, w, 4), dtype=np.float32)
    onion_acc[:, :, :3] = np.array([24.0, 28.0, 36.0], dtype=np.float32)
    onion_acc[:, :, 3] = 255.0
    for i, arr in enumerate(arrays):
        t = i / float(max(1, n - 1))
        tr, tg, tb = _temporal_tint(t)
        a = (arr[:, :, 3:4] / 255.0) * (0.28 + 0.35 * (1.0 - abs(t - 0.5)))
        tinted = np.stack([arr[:, :, 0] * tr, arr[:, :, 1] * tg, arr[:, :, 2] * tb], axis=2)
        onion_acc[:, :, :3] = onion_acc[:, :, :3] * (1.0 - a) + tinted * a
    onion_img = Image.fromarray(np.clip(onion_acc, 0, 255).astype(np.uint8), mode="RGBA").resize(
        (onion_size, onion_size), Image.Resampling.LANCZOS
    )
    ox = pad
    diag.paste(onion_img, (ox, y_r2))
    draw.rectangle([ox, y_r2, ox + onion_size - 1, y_r2 + onion_size - 1], outline=(110, 120, 145, 255), width=1)
    # Crosshair
    draw.line([(ox + onion_size // 2, y_r2), (ox + onion_size // 2, y_r2 + onion_size)], fill=(80, 95, 120, 140), width=1)
    draw.line([(ox, y_r2 + onion_size // 2), (ox + onion_size, y_r2 + onion_size // 2)], fill=(80, 95, 120, 140), width=1)

    # Trajectory panel next to onion-skin
    tx = ox + onion_size + pad * 2
    traj_bg = Image.new("RGBA", (onion_size, onion_size), (24, 28, 36, 255))
    diag.paste(traj_bg, (tx, y_r2))
    draw.rectangle([tx, y_r2, tx + onion_size - 1, y_r2 + onion_size - 1], outline=(110, 120, 145, 255), width=1)
    draw.line([(tx + onion_size // 2, y_r2), (tx + onion_size // 2, y_r2 + onion_size)], fill=(70, 80, 100, 160), width=1)
    draw.line([(tx, y_r2 + onion_size // 2), (tx + onion_size, y_r2 + onion_size // 2)], fill=(70, 80, 100, 160), width=1)
    pts: list[tuple[int, int, int]] = []
    for i, c in enumerate(centroids):
        if c is not None:
            px = tx + int(round(c[0] * onion_size / float(w)))
            py = y_r2 + int(round(c[1] * onion_size / float(h)))
            pts.append((i, px, py))
    for k in range(len(pts) - 1):
        draw.line([(pts[k][1], pts[k][2]), (pts[k + 1][1], pts[k + 1][2])], fill=(110, 220, 255, 255), width=2)
    for idx_i, px, py in pts:
        tr, tg, tb = _temporal_tint(idx_i / float(max(1, n - 1)))
        col = (int(tr * 255), int(tg * 255), int(tb * 255), 255)
        draw.ellipse([px - 4, py - 4, px + 4, py + 4], fill=col, outline=(0, 0, 0, 255))
        draw.text((px + 5, py - 5), str(idx_i), fill=(240, 240, 245, 255), font=font)

    # Metrics summary box on right
    mx = tx + onion_size + pad * 2
    if mx + 120 < strip_w:
        lines = [
            f"Duration: {duration_s:.2f}s ({fps} FPS)",
            f"Peak Frame: F{peak_idx:02d} ({peak_cov:.1%} cov)",
            f"End/Peak Ratio: {end_dissipation_ratio:.2f}",
            f"Max Step Jump: {max_jump_px:.1f} px",
            f"Mean Step Jump: {mean_jump_px:.1f} px",
            f"Frozen Pairs: {frozen_pairs or 'None'}",
            f"Flicker Flags: {flicker_frames or 'None'}",
            f"MP4 Ready: {'YES' if mp4_path.exists() else 'NO'}",
            f"Auto Motion QC: {'PASS' if not errors else 'FAIL'}",
        ]
        for li, line in enumerate(lines):
            draw.text((mx, y_r2 + 6 + li * 18), line, fill=(220, 228, 240, 255), font=font)

    # Row 3: Consecutive frame-diff strip
    y_r3 = y_r2 + onion_size + 12 + pad
    draw.text((10, y_r3), "3. CONSECUTIVE FRAME-DIFF HEATMAP (Bright=Strong Motion, Dark=Frozen)", fill=(160, 200, 255, 255), font=font)
    y_r3 += 14
    for i, dimg in enumerate(diff_images):
        x = pad + i * (tile + pad)
        diag.paste(dimg.resize((tile, tile), Image.Resampling.LANCZOS), (x, y_r3))
        draw.rectangle([x, y_r3, x + tile - 1, y_r3 + tile - 1], outline=(90, 100, 120, 255), width=1)
        draw.text((x + 2, y_r3 + tile + 2), f"{i}->{i+1} ({pair_mads[i]:.1f})", fill=(215, 222, 234, 255), font=font)

    # Row 4: Coverage (energy arc) & motion-delta curves
    y_r4 = y_r3 + tile + 18 + pad
    draw.text((10, y_r4), "4. ENERGY ARC (Green=Alpha Coverage, Yellow=Motion Delta)", fill=(160, 200, 255, 255), font=font)
    y_r4 += 16
    chart_w = strip_w - pad * 2
    chart_h = 74
    draw.rectangle([pad, y_r4, pad + chart_w, y_r4 + chart_h], fill=(24, 28, 36, 255), outline=(90, 100, 120, 255))
    max_cov_scale = max(peak_cov, 0.05)
    max_mad_scale = max(max_mad, 5.0)
    cov_pts = []
    for i, c in enumerate(coverages):
        px = pad + int(round((i + 0.5) * chart_w / float(n)))
        py = y_r4 + chart_h - 6 - int(round((c / max_cov_scale) * (chart_h - 14)))
        cov_pts.append((px, py))
    for i in range(len(cov_pts) - 1):
        draw.line([cov_pts[i], cov_pts[i + 1]], fill=(90, 235, 140, 255), width=2)
    for i, (px, py) in enumerate(cov_pts):
        draw.ellipse([px - 3, py - 3, px + 3, py + 3], fill=(90, 235, 140, 255))
        draw.text((px - 8, y_r4 + chart_h + 2), f"F{i:02d}", fill=(195, 205, 220, 255), font=font)

    mad_pts = []
    for i, mval in enumerate(pair_mads):
        px = pad + int(round((i + 1.0) * chart_w / float(n)))
        py = y_r4 + chart_h - 6 - int(round((mval / max_mad_scale) * (chart_h - 14)))
        mad_pts.append((px, py))
    for i in range(len(mad_pts) - 1):
        draw.line([mad_pts[i], mad_pts[i + 1]], fill=(255, 210, 75, 255), width=2)
    for px, py in mad_pts:
        draw.rectangle([px - 2, py - 2, px + 2, py + 2], fill=(255, 210, 75, 255))

    diag_path = out_dir / "motion_diagnostics.png"
    diag.save(diag_path)

    report = {
        "passed": len(errors) == 0,
        "out_dir": str(out_dir),
        "frame_count": n,
        "fps": fps,
        "duration_seconds": round(duration_s, 3),
        "peak_coverage_frame": peak_idx,
        "peak_coverage": round(peak_cov, 4),
        "end_dissipation_ratio": end_dissipation_ratio,
        "max_motion_delta": round(max_mad, 3),
        "pair_motion_deltas": [round(m, 3) for m in pair_mads],
        "max_centroid_jump_px": round(max_jump_px, 2),
        "mean_centroid_jump_px": round(mean_jump_px, 2),
        "frozen_pairs": frozen_pairs,
        "flicker_frames": flicker_frames,
        "motion_diagnostics": str(diag_path),
        "preview_gif": str(out_dir / "preview.gif") if (out_dir / "preview.gif").exists() else "",
        "preview_mp4": str(mp4_path) if mp4_path.exists() else "",
        "errors": errors,
        "warnings": warnings,
    }
    report_path = out_dir / "motion_report.json"
    report_path.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0 if report["passed"] else 2


def cmd_seal_approval(args: argparse.Namespace) -> int:
    """Seal hash-bound animation_approval.json after Animation Reviewer AI verdict."""
    out_dir = Path(args.out_dir)
    qc_path = out_dir / "qc_report.json"
    motion_path = out_dir / "motion_report.json"

    qc_passed = bool(json.loads(qc_path.read_text(encoding="utf-8")).get("passed")) if qc_path.exists() else False
    motion_passed = (
        bool(json.loads(motion_path.read_text(encoding="utf-8")).get("passed")) if motion_path.exists() else False
    )

    approved = bool(args.approved) and qc_passed and motion_passed
    hashes = _collect_approval_hashes(out_dir)

    payload = {
        "schema_version": 1,
        "approved": approved,
        "requested_approved": bool(args.approved),
        "qc_passed": qc_passed,
        "motion_passed": motion_passed,
        "reviewer_role": args.reviewer_role,
        "reviewer_score": args.score,
        "reviewer_summary": args.summary,
        "sealed_at": datetime.now().isoformat(timespec="seconds"),
        "file_hashes": hashes,
    }
    approval_path = out_dir / "animation_approval.json"
    approval_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(payload, ensure_ascii=False, indent=2))
    return 0 if approved else 2


def cmd_apply(args: argparse.Namespace) -> int:
    """Hard Apply Gate: promotes ONLY Animation-Reviewer-approved, hash-verified assets."""
    src_dir = Path(args.out_dir)
    target_dir = Path(args.target_dir)

    approval_path = src_dir / "animation_approval.json"
    qc_path = src_dir / "qc_report.json"
    motion_path = src_dir / "motion_report.json"

    reasons: list[str] = []
    if not approval_path.exists():
        reasons.append("Missing animation_approval.json — Animation Reviewer AI approval is mandatory before apply.")
    if not qc_path.exists():
        reasons.append("Missing qc_report.json — automated technical QC has not run.")
    if not motion_path.exists():
        reasons.append("Missing motion_report.json — automated motion diagnostics have not run.")

    approval = None
    if approval_path.exists():
        try:
            approval = json.loads(approval_path.read_text(encoding="utf-8"))
        except Exception as exc:
            reasons.append(f"Corrupted animation_approval.json: {exc}")

    if approval is not None:
        if approval.get("approved") is not True:
            reasons.append("Animation Reviewer AI did NOT approve this animation (approved != true).")
        if approval.get("qc_passed") is not True:
            reasons.append("Approval record shows technical QC did not pass.")
        if approval.get("motion_passed") is not True:
            reasons.append("Approval record shows motion diagnostics did not pass.")

        sealed_hashes = approval.get("file_hashes") or {}
        if "sheet.png" not in sealed_hashes or "manifest.json" not in sealed_hashes:
            reasons.append("Approval record is missing sealed hashes for sheet.png or manifest.json.")

        current_hashes = _collect_approval_hashes(src_dir)
        if current_hashes != sealed_hashes:
            changed = sorted(set(current_hashes.keys()) ^ set(sealed_hashes.keys()))
            modified = sorted(
                k for k in (set(current_hashes.keys()) & set(sealed_hashes.keys()))
                if current_hashes[k] != sealed_hashes[k]
            )
            reasons.append(
                f"Asset files changed after Animation Reviewer approval (re-review required). "
                f"added_or_removed={changed}, modified={modified}"
            )

    if qc_path.exists():
        if json.loads(qc_path.read_text(encoding="utf-8")).get("passed") is not True:
            reasons.append("Current qc_report.json has passed != true.")
    if motion_path.exists():
        if json.loads(motion_path.read_text(encoding="utf-8")).get("passed") is not True:
            reasons.append("Current motion_report.json has passed != true.")

    if reasons:
        result = {"applied": False, "source": str(src_dir), "target": str(target_dir), "reasons": reasons}
        print(json.dumps(result, ensure_ascii=False, indent=2), file=sys.stderr)
        return 3

    # Safety: never touch .unity, .prefab, or .meta files.
    target_dir.mkdir(parents=True, exist_ok=True)
    target_frames = target_dir / "frames"
    target_frames.mkdir(parents=True, exist_ok=True)

    copied: list[str] = []
    for rel in sorted((approval["file_hashes"]).keys()):
        src_file = src_dir / rel
        dst_file = target_dir / rel
        if dst_file.suffix.lower() in (".unity", ".prefab", ".meta"):
            raise RuntimeError(f"Refusing to write protected Unity file type: {dst_file}")
        dst_file.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src_file, dst_file)
        copied.append(str(dst_file))

    receipt = {
        "applied": True,
        "applied_at": datetime.now().isoformat(timespec="seconds"),
        "source": str(src_dir),
        "target": str(target_dir),
        "reviewer_score": approval.get("reviewer_score"),
        "sealed_at": approval.get("sealed_at"),
        "copied_files": copied,
    }
    (src_dir / "applied_receipt.json").write_text(json.dumps(receipt, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(receipt, ensure_ascii=False, indent=2))
    return 0


def cmd_slice(args: argparse.Namespace) -> int:
    _require_imaging()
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
            feather = 0 if args.pixel_art else args.bg_feather
            cell = _flood_remove_background(cell, tolerance=args.bg_tolerance, feather=feather)
        cell = _fit_frame(cell, args.frame_size, recenter=args.recenter, pixel_art=args.pixel_art)
        frames.append(cell)

    result = _build_outputs(frames, Path(args.out_dir), args.frame_size, cols, args.fps, pixel_art=args.pixel_art)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


def cmd_pack(args: argparse.Namespace) -> int:
    _require_imaging()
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
            feather = 0 if args.pixel_art else args.bg_feather
            img = _flood_remove_background(img, tolerance=args.bg_tolerance, feather=feather)
        img = _fit_frame(img, args.frame_size, recenter=args.recenter, pixel_art=args.pixel_art)
        frames.append(img)

    result = _build_outputs(frames, out_dir, args.frame_size, args.columns, args.fps, pixel_art=args.pixel_art)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


def cmd_inspect(args: argparse.Namespace) -> int:
    _require_imaging()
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
    p_slice.add_argument("--pixel-art", action="store_true", help="Use NEAREST resampling and crisp alpha edges")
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
    p_pack.add_argument("--pixel-art", action="store_true", help="Use NEAREST resampling and crisp alpha edges")
    p_pack.set_defaults(func=cmd_pack)

    p_inspect = sub.add_parser("inspect", help="Run automated technical QC and write qc_report.json")
    p_inspect.add_argument("--out-dir", required=True)
    p_inspect.add_argument("--frame-size", type=int, default=256)
    p_inspect.add_argument("--frames", type=int, default=8)
    p_inspect.add_argument("--columns", type=int, default=4)
    p_inspect.set_defaults(func=cmd_inspect)

    p_motion = sub.add_parser("motion-check", help="Generate motion_diagnostics.png, preview.mp4, and motion_report.json")
    p_motion.add_argument("--out-dir", required=True)
    p_motion.add_argument("--fps", type=int, default=12)
    p_motion.set_defaults(func=cmd_motion_check)

    p_seal = sub.add_parser("seal-approval", help="Seal hash-bound animation_approval.json after Animation Reviewer verdict")
    p_seal.add_argument("--out-dir", required=True)
    p_seal.add_argument("--approved", type=lambda v: str(v).lower() in ("1", "true", "yes"), required=True)
    p_seal.add_argument("--score", type=float, default=0.0)
    p_seal.add_argument("--reviewer-role", default="Animation Reviewer AI")
    p_seal.add_argument("--summary", default="")
    p_seal.set_defaults(func=cmd_seal_approval)

    p_apply = sub.add_parser("apply", help="Apply animation ONLY if approved & hash-verified by Animation Reviewer AI")
    p_apply.add_argument("--out-dir", required=True)
    p_apply.add_argument("--target-dir", required=True)
    p_apply.set_defaults(func=cmd_apply)

    ns = parser.parse_args()
    return ns.func(ns)


if __name__ == "__main__":
    raise SystemExit(main())
