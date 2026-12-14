"""
Build Mid-Resolution (80x80 body -> 112x96 combat canvas) animation suite for 01 Guardian Knight:
  1. Idle (6F @ 8fps, 4-dir FR/FL/BL/BR): Zero-flicker breathing + eye blink + gentle hair sway
  2. Walk (6F @ 10fps, 4-dir FR/FL/BL/BR): NB3 frame-by-frame walk cycle (FR + BR + crisp FL/BL mirror)
  3. [1] Holy Sword Slash (6F @ 12fps, FR/FL): NB3 sword+shield lunge & golden-cyan slash smear
  4. [4] Winged Shield Bash Counter (4F @ 12fps, FR/FL): NB3 battle-cry shield slam & cyan shockwave
Exports Unity-ready transparent RGBA sheets, animated GIFs, master contact sheet, and an
interactive playable HTML sandbox (< 350 KB lossless WebP).
"""
from __future__ import annotations

import base64
import io
import json
import shutil
from collections import deque
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont

REPO_ROOT = Path(__file__).resolve().parents[3]
MID_ROOT = REPO_ROOT / "Character-Production" / "Playable12-Sephiria-Tiny" / "NB3-MidRes12"
CHAR_ROOT = MID_ROOT / "01_guardian"
OUT_ROOT = CHAR_ROOT / "Animations"
RAW_DIR = OUT_ROOT / "Raw"
BRAIN_DIR = Path(r"C:\Users\godki\.gemini\antigravity-cli\brain\678d6bb0-46de-46ad-af14-e94c13850cf6")

CW, CH = 112, 96
FOOT_X = 56
FOOT_Y = 86
BASE_BODY_H = 65.0  # Exact pixel height of locked 01_guardian_midres_front_right.png

DIRS4 = [
    ("front_right", "정면우 FR"),
    ("front_left",  "정면좌 FL"),
    ("back_left",   "후면좌 BL"),
    ("back_right",  "후면우 BR"),
]

RAW_SOURCES = {
    "walk_fr":     "01_guardian_walk_front_right_6f_1797257133210.jpg",
    "walk_br":     "01_guardian_walk_back_right_sheet_1797257194003.jpg",
    "sword_slash": "01_guardian_holy_sword_slash_sheet_fixed_1797257381752.jpg",
    "shield_bash": "01_guardian_shield_bash_counter_sheet_1797257326432.jpg",
}


def load_font(size: int, bold: bool = False):
    for p in (
        [r"C:\Windows\Fonts\malgunbd.ttf", r"C:\Windows\Fonts\segoeui.ttf"]
        if bold
        else [r"C:\Windows\Fonts\malgun.ttf", r"C:\Windows\Fonts\segoeui.ttf"]
    ):
        if Path(p).exists():
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def to_webp_uri(im: Image.Image) -> str:
    bio = io.BytesIO()
    im.save(bio, format="WEBP", lossless=True, quality=80, method=4)
    return "data:image/webp;base64," + base64.b64encode(bio.getvalue()).decode("ascii")


def extract_fg_mask(rgb: np.ndarray, tol_outer: int = 24, tol_hole: int = 16, min_hole_px: int = 32) -> tuple[np.ndarray, np.ndarray]:
    H, W, _ = rgb.shape
    bg = np.median(
        np.concatenate([
            rgb[:16, :16].reshape(-1, 3),
            rgb[:16, -16:].reshape(-1, 3),
            rgb[-16:, :16].reshape(-1, 3),
            rgb[-16:, -16:].reshape(-1, 3),
        ], axis=0),
        axis=0,
    ).astype(np.int16)
    diff = np.abs(rgb.astype(np.int16) - bg).max(axis=2)

    is_outer = diff <= tol_outer
    bg_mask = np.zeros((H, W), dtype=bool)
    q = deque()
    for x in range(W):
        if is_outer[0, x]: bg_mask[0, x] = True; q.append((0, x))
        if is_outer[H - 1, x]: bg_mask[H - 1, x] = True; q.append((H - 1, x))
    for y in range(H):
        if is_outer[y, 0] and not bg_mask[y, 0]: bg_mask[y, 0] = True; q.append((y, 0))
        if is_outer[y, W - 1] and not bg_mask[y, W - 1]: bg_mask[y, W - 1] = True; q.append((y, W - 1))
    while q:
        cy, cx = q.popleft()
        for ny, nx in ((cy - 1, cx), (cy + 1, cx), (cy, cx - 1), (cy, cx + 1)):
            if 0 <= ny < H and 0 <= nx < W and not bg_mask[ny, nx] and is_outer[ny, nx]:
                bg_mask[ny, nx] = True
                q.append((ny, nx))

    hole_cand = (~bg_mask) & (diff <= tol_hole)
    seen = np.zeros((H, W), dtype=bool)
    ys, xs = np.where(hole_cand)
    for y0, x0 in zip(ys.tolist(), xs.tolist()):
        if seen[y0, x0]:
            continue
        comp = []
        cq = deque([(y0, x0)])
        seen[y0, x0] = True
        while cq:
            cy, cx = cq.popleft()
            comp.append((cy, cx))
            for ny, nx in ((cy - 1, cx), (cy + 1, cx), (cy, cx - 1), (cy, cx + 1)):
                if 0 <= ny < H and 0 <= nx < W and not seen[ny, nx] and hole_cand[ny, nx]:
                    seen[ny, nx] = True
                    cq.append((ny, nx))
        if len(comp) >= min_hole_px:
            for cy, cx in comp:
                bg_mask[cy, cx] = True

    return (~bg_mask), bg


def segment_n_frames(fg: np.ndarray, n_want: int) -> list[tuple[int, int, int, int]]:
    """Split `n_want` horizontal animation frames cleanly, even if VFX sparkles graze a neighbor."""
    cols = fg.any(axis=0)
    runs = []
    in_r, s = False, 0
    for x in range(len(cols)):
        if cols[x] and not in_r:
            s = x; in_r = True
        elif not cols[x] and in_r:
            if x - s > 25:
                runs.append((s, x))
            in_r = False
    if in_r and len(cols) - s > 25:
        runs.append((s, len(cols)))

    # If a run merges k frames, split iteratively at minimum vertical mass valleys near expected dividers
    while len(runs) < n_want:
        # Estimate single-frame width from total foreground span / n_want
        total_w = runs[-1][1] - runs[0][0]
        est_w = total_w / float(n_want)
        wi = max(range(len(runs)), key=lambda i: runs[i][1] - runs[i][0])
        a, b = runs[wi]
        k = max(2, int(round((b - a) / est_w)))
        # Split off the leftmost 1/k chunk cleanly at its minimum pixel-density valley!
        target_x = a + (b - a) / float(k)
        lo = max(a + 20, int(target_x - est_w * 0.16))
        hi = min(b - 20, int(target_x + est_w * 0.16))
        col_mass = fg[:, lo:hi].sum(axis=0)
        sx = lo + int(np.argmin(col_mass))
        runs = runs[:wi] + [(a, sx), (sx, b)] + runs[wi + 1:]

    if len(runs) > n_want:
        # Merge tiny detached sparkle islands into nearest frame run
        while len(runs) > n_want:
            si = min(range(len(runs)), key=lambda i: runs[i][1] - runs[i][0])
            a, b = runs[si]
            # Pick closer neighbor
            d_left = (a - runs[si - 1][1]) if si > 0 else 99999
            d_right = (runs[si + 1][0] - b) if si + 1 < len(runs) else 99999
            if d_left <= d_right and si > 0:
                runs[si - 1] = (runs[si - 1][0], b)
            elif si + 1 < len(runs):
                runs[si + 1] = (a, runs[si + 1][1])
            runs.pop(si)

    boxes = []
    for a, b in runs:
        sub = fg[:, a:b]
        ys = np.where(sub.any(axis=1))[0]
        xs = np.where(sub.any(axis=0))[0]
        boxes.append((a + int(xs[0]), int(ys[0]), a + int(xs[-1]) + 1, int(ys[-1]) + 1))
    return boxes


def resample_frame_to_canvas(
    rgb: np.ndarray,
    fg: np.ndarray,
    bg_ref: np.ndarray,
    box: tuple[int, int, int, int],
    cell_p: float,
    ref_foot_y_raw: int,
    anchor_x_offset: int = 0,
    keep_bounce: bool = False,
) -> Image.Image:
    """
    Resample a raw NB3 animation frame at exact scale `cell_p` onto the unified `112x96` RGBA canvas,
    de-JPEGing each pixel block via center-region median RGB and aligning feet to `(FOOT_X, FOOT_Y)`.
    """
    x0, y0, x1, y1 = box
    H_img, W_img, _ = rgb.shape
    w_px = x1 - x0
    h_px = y1 - y0
    gw = max(1, int(round(w_px / cell_p)))
    gh = max(1, int(round(h_px / cell_p)))

    grid = np.zeros((gh, gw, 4), dtype=np.uint8)
    for j in range(gh):
        cy0 = y0 + (j + 0.22) * (h_px / gh)
        cy1 = y0 + (j + 0.78) * (h_px / gh)
        iy0 = max(0, int(np.floor(cy0)))
        iy1 = min(H_img, max(iy0 + 1, int(np.ceil(cy1))))
        for i in range(gw):
            cx0 = x0 + (i + 0.22) * (w_px / gw)
            cx1 = x0 + (i + 0.78) * (w_px / gw)
            ix0 = max(0, int(np.floor(cx0)))
            ix1 = min(W_img, max(ix0 + 1, int(np.ceil(cx1))))

            fp = fg[iy0:iy1, ix0:ix1]
            if fp.mean() < 0.45:
                continue
            med = np.median(rgb[iy0:iy1, ix0:ix1][fp], axis=0).astype(np.int16)
            if np.abs(med - bg_ref).max() <= 16:
                continue
            grid[j, i] = (int(med[0]), int(med[1]), int(med[2]), 255)

    alpha = grid[:, :, 3] > 0
    if not alpha.any():
        return Image.new("RGBA", (CW, CH), (0, 0, 0, 0))
    ys = np.where(alpha.any(axis=1))[0]
    xs = np.where(alpha.any(axis=0))[0]
    trimmed = grid[ys[0]:ys[-1] + 1, xs[0]:xs[-1] + 1]
    th, tw, _ = trimmed.shape

    # Compute horizontal anchor from the character's head/body mass (bottom 45% to 85% or top head region)
    # so wide right-extending slash smears don't pull the character leftward!
    head_band = trimmed[max(0, th - 62):max(1, th - 36), :, 3] > 0
    if head_band.any():
        hx = np.where(head_band.any(axis=0))[0]
        body_cx = int(round((hx[0] + hx[-1]) * 0.5))
    else:
        body_cx = tw // 2

    dx = FOOT_X - body_cx + anchor_x_offset
    if keep_bounce:
        # Preserve authentic raw vertical bounce relative to sheet's lowest foot baseline
        dy_bounce = int(round((y1 - ref_foot_y_raw) / cell_p))
        dy = FOOT_Y + 1 - th + dy_bounce
    else:
        dy = FOOT_Y + 1 - th

    canvas = Image.new("RGBA", (CW, CH), (0, 0, 0, 0))
    # Safely clip if anything reaches outside [0..CW, 0..CH]
    sx0 = max(0, -dx)
    sy0 = max(0, -dy)
    sx1 = min(tw, CW - dx)
    sy1 = min(th, CH - dy)
    if sx0 < sx1 and sy0 < sy1:
        sub = Image.fromarray(trimmed[sy0:sy1, sx0:sx1], "RGBA")
        canvas.alpha_composite(sub, (max(0, dx), max(0, dy)))
    return canvas


def build_idle_6f(base_80: Image.Image, is_back: bool) -> list[Image.Image]:
    """
    Build zero-flicker 6-frame breathing + gentle hair sway + eye-blink Idle animation
    directly from the locked 80x80 Mid-Res sprite, placed on the shared 112x96 canvas.
    """
    arr0 = np.asarray(base_80.convert("RGBA"))
    # Detect exact vivid blue eye iris pixels on front views (never lavender hair bangs!)
    r, g, b, a = arr0[:, :, 0].astype(int), arr0[:, :, 1].astype(int), arr0[:, :, 2].astype(int), arr0[:, :, 3]
    is_eye = (a == 255) & ((b - r) > 55) & (b > 120) & (r < 140) & (np.arange(80)[:, None] >= 26) & (np.arange(80)[:, None] <= 40)
    eye_ys = np.where(is_eye.any(axis=1))[0]
    eye_y_top = int(eye_ys[0]) if len(eye_ys) else 31
    eye_y_bot = int(eye_ys[-1]) if len(eye_ys) else 34

    # Build a clean blinking copy of arr0 (strictly inside each eye cluster; never touches bangs!)
    blink_arr = arr0.copy()
    if not is_back and len(eye_ys) > 0:
        skin_mask = (a == 255) & (r > 225) & (g > 185) & (b > 155) & (np.arange(80)[:, None] >= eye_y_bot) & (np.arange(80)[:, None] <= eye_y_bot + 4)
        skin_col = np.median(arr0[skin_mask], axis=0).astype(np.uint8) if skin_mask.any() else np.array([250, 224, 200, 255], dtype=np.uint8)
        lid_col = np.array([62, 46, 78, 255], dtype=np.uint8)
        eye_xs = np.where(is_eye.any(axis=0))[0]
        clusters = []
        cur = [int(eye_xs[0])]
        for x in eye_xs[1:]:
            if int(x) - cur[-1] <= 2:
                cur.append(int(x))
            else:
                clusters.append(cur); cur = [int(x)]
        clusters.append(cur)
        for cl in clusters:
            x_lo, x_hi = min(cl), max(cl)
            for y in range(eye_y_top, eye_y_bot + 1):
                for x in range(max(0, x_lo), min(80, x_hi + 1)):
                    # Also clear upper eyelash right above iris only if dark
                    if y == eye_y_bot:
                        blink_arr[y, x] = lid_col
                    else:
                        blink_arr[y, x] = skin_col
            # Soften dark upper lash row 1px above eye_y_top if it's darker than hair
            ly = eye_y_top - 1
            if ly >= 0:
                for x in range(max(0, x_lo), min(80, x_hi + 1)):
                    if blink_arr[ly, x, 0] < 95 and blink_arr[ly, x, 1] < 95 and blink_arr[ly, x, 2] < 120:
                        blink_arr[ly, x] = skin_col

    frames = []
    # 6F breathing rhythm: subtle 1px upper-body dip on F2-F3, blink on F4, hair-tip sway on F1-F4
    bob_seq = [0, 0, 1, 1, 0, 0]
    sway_seq = [0, 1, 1, 0, -1, 0]
    for fi in range(6):
        src = blink_arr if (fi == 4 and not is_back) else arr0
        out80 = src.copy()
        dy = bob_seq[fi]
        if dy == 1:
            # Shift upper body & head (y=0..56) down by 1px while keeping boots planted at y=58..76!
            out80[1:58, :] = src[0:57, :]
            out80[0, :] = 0
        # Gentle 1px outer wavy hair tip flutter (only outermost trailing curls y=36..62)
        sw = sway_seq[fi]
        if sw != 0:
            # Leftmost hair tips (x < 24) and rightmost hair tips (x > 56)
            for y in range(38, 62):
                if sw > 0:
                    # Shift outer left hair tip 1px left? Keep inside bounds
                    row_l = out80[y, 8:23].copy()
                    out80[y, 7:22] = np.where(row_l[:, 3:4] > 0, row_l, out80[y, 7:22])
                else:
                    row_r = out80[y, 57:72].copy()
                    out80[y, 58:73] = np.where(row_r[:, 3:4] > 0, row_r, out80[y, 58:73])

        cv = Image.new("RGBA", (CW, CH), (0, 0, 0, 0))
        cv.alpha_composite(Image.fromarray(out80, "RGBA"), (FOOT_X - 40, FOOT_Y - 76))
        frames.append(cv)
    return frames


def save_anim_gif(frames: list[Image.Image], out_path: Path, fps: float, scale: int = 2, bg_col=(46, 54, 72, 255)):
    gfs = []
    for im in frames:
        w, h = im.width * scale, im.height * scale
        base = Image.new("RGBA", (w, h), bg_col)
        dr = ImageDraw.Draw(base)
        dr.ellipse([(FOOT_X - 18) * scale, (FOOT_Y - 3) * scale, (FOOT_X + 18) * scale, (FOOT_Y + 4) * scale], fill=(24, 28, 40, 255))
        base.alpha_composite(im.resize((w, h), Image.Resampling.NEAREST))
        gfs.append(base.convert("P", palette=Image.Palette.ADAPTIVE, colors=128))
    dur = int(round(1000.0 / fps))
    gfs[0].save(out_path, save_all=True, append_images=gfs[1:], duration=dur, loop=0, disposal=2)


def build_contact_sheet(anims: dict[str, list[Image.Image]]):
    f_title = load_font(22, bold=True)
    f_sub = load_font(13, bold=False)
    f_name = load_font(15, bold=True)
    f_tag = load_font(11, bold=False)

    rows_spec = [
        ("Idle (대기 · FR 6F @ 8fps)",          anims["idle_fr"],     (64, 82, 62, 255)),
        ("Walk (걷기 · 정면 FR 6F @ 10fps)",    anims["walk_fr"],     (84, 68, 48, 255)),
        ("Walk (걷기 · 후면 BR 6F @ 10fps)",    anims["walk_br"],     (84, 68, 48, 255)),
        ("[1] 성광 베기 (검격 · FR 6F @ 12fps)", anims["sword_slash"], (42, 50, 72, 255)),
        ("[4] 심판의 방패치기 (카운터 · FR 4F @ 12fps)", anims["shield_bash"], (38, 52, 74, 255)),
    ]
    cell_w, cell_h = 168, 144  # 1.5x of 112x96!
    W = 32 + 6 * (cell_w + 8) + 8
    H = 82 + len(rows_spec) * (cell_h + 44) + 16
    img = Image.new("RGBA", (W, H), (20, 24, 34, 255))
    dr = ImageDraw.Draw(img)
    dr.text((20, 14), "ASTELLA · 01 수호기사 중해상도(80×80 본체 / 112×96 전투 캔버스) 애니메이션 검수판", fill=(252, 224, 134, 255), font=f_title)
    dr.text((20, 46), "대기 6F(눈 깜빡임·호흡) · 걷기 6F(4방향) · [1] 성광 베기 6F(방패 유지 보정 완료) · [4] 심판의 방패치기 4F (전부 투명 RGBA)", fill=(172, 206, 232, 255), font=f_sub)

    for ri, (label, frames, bgc) in enumerate(rows_spec):
        y0 = 80 + ri * (cell_h + 44)
        dr.text((20, y0), label, fill=(246, 228, 166, 255), font=f_name)
        for fi, fr in enumerate(frames):
            x0 = 20 + fi * (cell_w + 8)
            yb = y0 + 26
            dr.rounded_rectangle([x0, yb, x0 + cell_w, yb + cell_h], radius=8, fill=bgc, outline=(96, 114, 144, 255))
            dr.ellipse([x0 + 54, yb + 124, x0 + 114, yb + 135], fill=(18, 22, 32, 160))
            img.alpha_composite(fr.resize((cell_w, cell_h), Image.Resampling.NEAREST), (x0, yb))
            dr.text((x0 + 6, yb + 4), f"F{fi}", fill=(238, 230, 204, 255), font=f_tag)

    out_p = OUT_ROOT / "Preview-01Guardian-MidRes-AllAnims.png"
    img.convert("RGB").save(out_p)
    print("Saved master 01 Guardian MidRes animation sheet:", out_p)


def build_sandbox_html(sheets: dict[str, Image.Image], anim_meta: list[dict]):
    uris = {k: to_webp_uri(im) for k, im in sheets.items()}

    html = f"""<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=920" />
<title>ASTELLA · 01 수호기사 중해상도 애니메이션 샌드박스</title>
<style>
  * {{ box-sizing: border-box; }}
  body {{
    width: 900px; margin: 0 auto; padding: 16px 12px 36px;
    background: #141822; color: #f0f2f8;
    font-family: 'Malgun Gothic', 'Apple SD Gothic Neo', sans-serif;
  }}
  h1 {{ margin: 0 0 6px; font-size: 20px; color: #fce086; }}
  .sub {{ font-size: 12.5px; color: #a4b8d4; margin-bottom: 12px; line-height: 1.5; }}
  .panel {{ background: #1a2132; border: 1px solid #32405e; border-radius: 12px; padding: 14px; margin-bottom: 14px; }}
  .sb-wrap {{ display: flex; gap: 14px; align-items: stretch; }}
  canvas#stage {{
    display: block; border-radius: 10px; border: 1px solid #445478;
    image-rendering: pixelated; background: #262e40;
  }}
  .ctrl {{ flex: 1; display: flex; flex-direction: column; gap: 8px; }}
  .info {{ background: #121724; border: 1px solid #2e3a54; border-radius: 8px; padding: 10px 12px; }}
  .ititle {{ font-size: 15px; font-weight: 700; color: #ffe48f; margin-bottom: 4px; }}
  .idesc {{ font-size: 11.5px; color: #bfd0e6; line-height: 1.45; }}
  .row {{ display: flex; flex-wrap: wrap; gap: 6px; align-items: center; }}
  .lbl {{ font-size: 11px; color: #9db2ce; font-weight: 700; margin-right: 2px; }}
  button {{
    background: #26324c; color: #e8eef8; border: 1px solid #42547c;
    border-radius: 6px; padding: 5px 9px; font-size: 11.5px; cursor: pointer; font-family: inherit;
  }}
  button:hover {{ background: #334366; }}
  button.active {{ background: #f2c456; color: #161320; font-weight: 700; border-color: #fff0a8; }}
  .hotbar {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 8px; margin-top: 10px; }}
  .hk {{
    background: #1e273e; border: 1px solid #425680; border-radius: 8px; padding: 8px 6px;
    text-align: center; cursor: pointer;
  }}
  .hk:hover, .hk.active {{ border-color: #ffe285; background: #342f24; }}
  .hk kbd {{ display: inline-block; background: #f2c456; color: #161320; font-weight: 800; font-size: 11px; padding: 1px 7px; border-radius: 4px; margin-bottom: 4px; }}
  .hk .hn {{ font-size: 12px; font-weight: 700; }}
  .hk .hs {{ font-size: 10px; color: #9eb2ce; margin-top: 2px; }}
  h2 {{ margin: 18px 0 10px; font-size: 15.5px; color: #f7d574; border-bottom: 1px solid #2c3852; padding-bottom: 5px; }}
  .cards {{ display: grid; grid-template-columns: repeat(2, 1fr); gap: 10px; }}
  .card {{ background: #1a2132; border: 1px solid #303e5c; border-radius: 10px; padding: 10px; }}
  .chd {{ display: flex; align-items: center; gap: 6px; margin-bottom: 6px; }}
  .badge {{ background: #f2c456; color: #161320; font-weight: 800; font-size: 11px; padding: 2px 7px; border-radius: 4px; }}
  .cname {{ font-size: 13.5px; font-weight: 700; }}
  .csub {{ font-size: 11px; color: #9bb0cc; margin-left: auto; }}
  .cbody {{ display: flex; gap: 10px; align-items: center; }}
  .pbox {{
    width: 168px; height: 144px; border-radius: 8px; border: 1px solid #3e4f74;
    display: flex; align-items: center; justify-content: center; position: relative; flex-shrink: 0;
  }}
  .pbox canvas {{ image-rendering: pixelated; }}
  .fbadge {{ position: absolute; bottom: 4px; right: 6px; font-size: 10px; color: #ffe38f; background: rgba(16,20,32,0.8); padding: 1px 5px; border-radius: 4px; }}
  .strip {{ display: flex; flex-wrap: wrap; gap: 4px; flex: 1; }}
  .thumb {{
    width: 62px; height: 54px; border-radius: 5px; border: 1px solid #374768;
    display: flex; align-items: center; justify-content: center; cursor: pointer;
  }}
  .thumb.cur {{ border-color: #ffe285; box-shadow: 0 0 0 1px #ffe285 inset; }}
  .thumb canvas {{ image-rendering: pixelated; }}
  .link-back {{ float: right; font-size: 11.5px; color: #9fd4ff; text-decoration: none; border: 1px solid #3c5478; padding: 3px 9px; border-radius: 6px; }}
</style>
</head>
<body>
  <a class="link-back" href="../../index.html">← 12인 중해상도 뷰어</a>
  <h1>ASTELLA · 01 수호기사 중해상도(Mid-Res) 플레이어블 애니메이션 샌드박스</h1>
  <div class="sub">
    키보드 <b>W A S D / 방향키</b>로 광장을 직접 이동(4방향 6F 걷기)하고, <b>1</b> 키로 <b>성광 베기(6F)</b>, <b>4</b> 키로 <b>심판의 방패치기(4F)</b>를 시전해 보세요!
  </div>

  <div class="panel">
    <div class="sb-wrap">
      <canvas id="stage" width="460" height="290" style="width:460px;height:290px;"></canvas>
      <div class="ctrl">
        <div class="info">
          <div class="ititle" id="stTitle">대기 (Idle 6F · 눈 깜빡임 + 호흡)</div>
          <div class="idesc" id="stDesc">WASD / 방향키를 누르고 있으면 4방향 걷기 6프레임으로 이동합니다. 1번(성광 베기), 4번(방패치기)으로 전투 모션을 테스트하세요.</div>
        </div>
        <div class="row">
          <span class="lbl">방향</span>
          <button class="dbtn active" data-d="front_right">FR 정면우</button>
          <button class="dbtn" data-d="front_left">FL 정면좌</button>
          <button class="dbtn" data-d="back_left">BL 후면좌</button>
          <button class="dbtn" data-d="back_right">BR 후면우</button>
        </div>
        <div class="row">
          <span class="lbl">배속</span>
          <button class="spbtn" data-sp="0.5">0.5×</button>
          <button class="spbtn active" data-sp="1">1×</button>
          <button class="spbtn" data-sp="1.5">1.5×</button>
        </div>
        <div class="row">
          <span class="lbl">배경</span>
          <button class="bgbtn active" data-bg="#2a3346">성소</button>
          <button class="bgbtn" data-bg="#5c4830">흙길</button>
          <button class="bgbtn" data-bg="#4a6c42">잔디</button>
          <button class="bgbtn" data-bg="#141824">다크</button>
        </div>
        <div class="row">
          <button id="btnAutoWalk">🚶 자동 순찰 ON/OFF</button>
          <button id="btnPlayAll" class="active">▶ 카드 전체 재생</button>
        </div>
      </div>
    </div>

    <div class="hotbar">
      <div class="hk active" data-act="idle"><kbd>Idle</kbd><div class="hn">대기 (6F · 4방향)</div><div class="hs">호흡 · 눈 깜빡임</div></div>
      <div class="hk" data-act="walk"><kbd>WASD</kbd><div class="hn">걷기 (6F · 4방향)</div><div class="hs">프레임별 보행</div></div>
      <div class="hk" data-act="sword"><kbd>1</kbd><div class="hn">성광 베기 (6F)</div><div class="hs">검격 · 방패 유지</div></div>
      <div class="hk" data-act="shield"><kbd>4</kbd><div class="hn">심판의 방패치기 (4F)</div><div class="hs">기합 · 카운터 충격파</div></div>
    </div>
  </div>

  <h2>프레임별 개별 검수 카드 (썸네일 클릭 시 해당 프레임 정지 확인)</h2>
  <div class="cards" id="cards"></div>

<script>
const SHEETS = {json.dumps(uris, ensure_ascii=False)};
const ANIMS = {json.dumps(anim_meta, ensure_ascii=False)};
const CW = {CW}, CH = {CH};

const imgMap = {{}};
for (const [k, u] of Object.entries(SHEETS)) {{
  const im = new Image(); im.src = u; imgMap[k] = im;
}}

let px = 230, py = 188, dir = "front_right", speed = 1.0, cardBg = "#2a3346";
let playAll = true, autoWalk = false, autoAng = 0;
let action = null, actFrame = 0, actAcc = 0;
let moveFrame = 0, moveAcc = 0;
let keys = {{}};

function drawFrame(tctx, key, row, fi, flip, dx, dy, dw, dh) {{
  const im = imgMap[key];
  if (!im || !im.complete || !im.naturalWidth) return;
  tctx.save();
  tctx.imageSmoothingEnabled = false;
  if (flip) {{
    tctx.translate(dx + dw, dy);
    tctx.scale(-1, 1);
    tctx.drawImage(im, fi * CW, row * CH, CW, CH, 0, 0, dw, dh);
  }} else {{
    tctx.drawImage(im, fi * CW, row * CH, CW, CH, dx, dy, dw, dh);
  }}
  tctx.restore();
}}

function triggerAction(name) {{
  if (name === "idle") {{ action = null; autoWalk = false; document.getElementById("btnAutoWalk").classList.remove("active"); updateTitle("idle"); return; }}
  if (name === "walk") {{ action = null; autoWalk = !autoWalk; document.getElementById("btnAutoWalk").classList.toggle("active", autoWalk); updateTitle(autoWalk ? "walk" : "idle"); return; }}
  action = name; actFrame = 0; actAcc = 0;
  updateTitle(name);
}}
function updateTitle(st) {{
  document.querySelectorAll(".hk").forEach(el => el.classList.toggle("active", el.dataset.act === st));
  const map = {{
    idle: ["대기 (Idle 6F · 눈 깜빡임 + 호흡)", "4방향 락온 본체 기반 대기 모션입니다. WASD/방향키로 걷고 1/4로 공격해 보세요."],
    walk: ["걷기 (Walk 6F · 4방향 대각 이동)", "NB3 6프레임 보행 사이클(정면 6F + 후면 6F + 좌우 미러)로 자연스럽게 이동합니다."],
    sword: ["[1] 성광 베기 (Holy Sword Slash · 6F)", "성광의 검을 머리 위로 들어올려 황금·청록 스미어로 가르는 6프레임 검격입니다."],
    shield: ["[4] 심판의 방패치기 (Winged Shield Bash · 4F)", "기합 표정과 함께 날개 방패로 정면을 강타하는 4프레임 카운터 모션입니다."],
  }};
  const [t, d] = map[st] || map.idle;
  document.getElementById("stTitle").textContent = t;
  document.getElementById("stDesc").textContent = d;
}}

// Build review cards
const cardsEl = document.getElementById("cards"), cardStates = [];
for (const a of ANIMS) {{
  const card = document.createElement("div"); card.className = "card";
  card.innerHTML = `<div class="chd"><span class="badge">${{a.badge}}</span><span class="cname">${{a.ko}}</span><span class="csub">${{a.frames}}F · ${{a.fps}}fps</span></div>
    <div class="cbody"><div class="pbox" style="background:${{cardBg}}"><canvas width="168" height="144" style="width:168px;height:144px;"></canvas><span class="fbadge">F0</span></div>
    <div class="strip"></div></div>`;
  const mctx = card.querySelector(".pbox canvas").getContext("2d");
  const pbox = card.querySelector(".pbox"), fbadge = card.querySelector(".fbadge"), strip = card.querySelector(".strip");
  const st = {{ a, fi: 0, acc: 0, mctx, pbox, fbadge, thumbs: [] }};
  for (let i = 0; i < a.frames; i++) {{
    const th = document.createElement("div"); th.className = "thumb"; th.style.background = cardBg;
    const tcv = document.createElement("canvas"); tcv.width = 56; tcv.height = 48; tcv.style.cssText = "width:56px;height:48px;";
    th.appendChild(tcv);
    th.onclick = () => {{ playAll = false; document.getElementById("btnPlayAll").classList.remove("active"); document.getElementById("btnPlayAll").textContent = "⏸ 일시정지"; st.fi = i; renderCard(st); }};
    strip.appendChild(th);
    st.thumbs.push({{ el: th, ctx: tcv.getContext("2d"), fi: i }});
  }}
  cardsEl.appendChild(card); cardStates.push(st);
  const im = imgMap[a.sheetKey];
  const onLoad = () => {{ drawCardThumbs(st); renderCard(st); }};
  im.addEventListener("load", onLoad); onLoad();
}}
function drawCardThumbs(st) {{
  for (const t of st.thumbs) {{
    t.ctx.clearRect(0, 0, 56, 48);
    drawFrame(t.ctx, st.a.sheetKey, st.a.row, t.fi, false, 0, 0, 56, 48);
  }}
}}
function renderCard(st) {{
  st.mctx.clearRect(0, 0, 168, 144);
  drawFrame(st.mctx, st.a.sheetKey, st.a.row, st.fi, false, 0, 0, 168, 144);
  st.fbadge.textContent = `F${{st.fi}} / ${{st.a.frames}}`;
  st.thumbs.forEach((t, idx) => t.el.classList.toggle("cur", idx === st.fi));
}}

const scv = document.getElementById("stage"), sctx = scv.getContext("2d");
function drawStage() {{
  sctx.fillStyle = "#1d2434"; sctx.fillRect(0, 0, 460, 290);
  sctx.fillStyle = cardBg; sctx.fillRect(14, 14, 432, 262);
  sctx.strokeStyle = "rgba(255,255,255,0.08)"; sctx.lineWidth = 2;
  for (let x = 64; x < 440; x += 52) {{ sctx.beginPath(); sctx.moveTo(x, 14); sctx.lineTo(x, 276); sctx.stroke(); }}
  for (let y = 58; y < 270; y += 44) {{ sctx.beginPath(); sctx.moveTo(14, y); sctx.lineTo(446, y); sctx.stroke(); }}
  sctx.strokeStyle = "rgba(242,196,86,0.22)";
  sctx.beginPath(); sctx.ellipse(230, 178, 142, 62, 0, 0, Math.PI * 2); sctx.stroke();

  // Ground shadow
  sctx.fillStyle = "rgba(10,14,24,0.45)";
  sctx.beginPath(); sctx.ellipse(Math.round(px), Math.round(py), 30, 9, 0, 0, Math.PI * 2); sctx.fill();

  const sc = 2;
  const dw = CW * sc, dh = CH * sc;
  const dx = Math.round(px - {FOOT_X} * sc), dy = Math.round(py - {FOOT_Y} * sc);
  const flip = dir.endsWith("left");

  if (action === "sword") {{
    drawFrame(sctx, "sword", 0, actFrame, flip, dx, dy, dw, dh);
  }} else if (action === "shield") {{
    drawFrame(sctx, "shield", 0, actFrame, flip, dx, dy, dw, dh);
  }} else if (isMovingNow()) {{
    const row = dir.startsWith("back") ? 1 : 0;
    drawFrame(sctx, "walk", row, moveFrame, flip, dx, dy, dw, dh);
  }} else {{
    const idleRow = {{ front_right: 0, front_left: 1, back_left: 2, back_right: 3 }}[dir];
    drawFrame(sctx, "idle", idleRow, moveFrame % 6, false, dx, dy, dw, dh);
  }}
}}

function isMovingNow() {{
  return autoWalk || keys.w || keys.a || keys.s || keys.d || keys.arrowup || keys.arrowdown || keys.arrowleft || keys.arrowright;
}}

let lastTs = performance.now();
function tick(ts) {{
  const dt = Math.min(0.06, (ts - lastTs) / 1000.0); lastTs = ts;
  if (action) {{
    const fps = 12, maxF = action === "sword" ? 6 : 4;
    actAcc += dt * speed;
    if (actAcc >= 1.0 / fps) {{
      actAcc -= 1.0 / fps; actFrame += 1;
      if (actFrame >= maxF) {{ action = null; actFrame = 0; updateTitle(autoWalk ? "walk" : "idle"); }}
    }}
  }} else {{
    let vx = 0, vy = 0;
    if (keys.d || keys.arrowright) vx += 1;
    if (keys.a || keys.arrowleft)  vx -= 1;
    if (keys.s || keys.arrowdown)  vy += 1;
    if (keys.w || keys.arrowup)    vy -= 1;
    if (vx !== 0 || vy !== 0) {{
      autoWalk = false; document.getElementById("btnAutoWalk").classList.remove("active");
      const len = Math.hypot(vx, vy);
      px = Math.max(76, Math.min(384, px + (vx / len) * 115 * dt * speed));
      py = Math.max(122, Math.min(258, py + (vy / len) * 78 * dt * speed));
      dir = vy >= 0 ? (vx >= 0 ? "front_right" : "front_left") : (vx >= 0 ? "back_right" : "back_left");
      document.querySelectorAll(".dbtn").forEach(b => b.classList.toggle("active", b.dataset.d === dir));
    }} else if (autoWalk) {{
      autoAng += dt * 1.15 * speed;
      const nx = 230 + 112 * Math.cos(autoAng), ny = 186 + 44 * Math.sin(autoAng);
      const dvx = nx - px, dvy = ny - py;
      px = nx; py = ny;
      dir = dvy >= 0 ? (dvx >= 0 ? "front_right" : "front_left") : (dvx >= 0 ? "back_right" : "back_left");
      document.querySelectorAll(".dbtn").forEach(b => b.classList.toggle("active", b.dataset.d === dir));
    }}
    const fps = isMovingNow() ? 10 : 8;
    moveAcc += dt * speed;
    if (moveAcc >= 1.0 / fps) {{ moveAcc -= 1.0 / fps; moveFrame = (moveFrame + 1) % 6; }}
  }}

  drawStage();

  if (playAll) {{
    for (const st of cardStates) {{
      st.acc += dt * speed;
      const step = 1.0 / st.a.fps;
      const hold = (st.a.pauseEnd && st.fi === st.a.frames - 1) ? step * 2.5 : step;
      if (st.acc >= hold) {{ st.acc = 0; st.fi = (st.fi + 1) % st.a.frames; renderCard(st); }}
    }}
  }}
  requestAnimationFrame(tick);
}}
requestAnimationFrame(tick);

document.querySelectorAll(".hk").forEach(el => el.onclick = () => triggerAction(el.dataset.act));
document.querySelectorAll(".dbtn").forEach(b => b.onclick = () => {{ dir = b.dataset.d; document.querySelectorAll(".dbtn").forEach(x => x.classList.toggle("active", x === b)); }});
document.querySelectorAll(".spbtn").forEach(b => b.onclick = () => {{ speed = parseFloat(b.dataset.sp); document.querySelectorAll(".spbtn").forEach(x => x.classList.toggle("active", x === b)); }});
document.querySelectorAll(".bgbtn").forEach(b => b.onclick = () => {{
  cardBg = b.dataset.bg;
  document.querySelectorAll(".bgbtn").forEach(x => x.classList.toggle("active", x === b));
  cardStates.forEach(st => {{ st.pbox.style.background = cardBg; st.thumbs.forEach(t => t.el.style.background = cardBg); }});
}});
document.getElementById("btnAutoWalk").onclick = function() {{ triggerAction("walk"); }};
document.getElementById("btnPlayAll").onclick = function() {{ playAll = !playAll; this.classList.toggle("active", playAll); this.textContent = playAll ? "▶ 카드 전체 재생" : "⏸ 일시정지"; }};

window.addEventListener("keydown", e => {{
  const k = e.key.toLowerCase();
  if (["w","a","s","d","arrowup","arrowdown","arrowleft","arrowright"].includes(k)) {{ e.preventDefault(); keys[k] = true; }}
  else if (k === "1" || k === "j") triggerAction("sword");
  else if (k === "4" || k === "k") triggerAction("shield");
}});
window.addEventListener("keyup", e => {{ keys[e.key.toLowerCase()] = false; }});
</script>
</body>
</html>
"""
    p = OUT_ROOT / "index.html"
    p.write_text(html, encoding="utf-8")
    print(f"Saved 01 Guardian MidRes animation sandbox: {p} ({len(html.encode('utf-8')) / 1024:.1f} KB)")


def main():
    if OUT_ROOT.exists():
        shutil.rmtree(OUT_ROOT)
    RAW_DIR.mkdir(parents=True, exist_ok=True)

    # Copy raw NB3 sheets for provenance
    raw_paths = {}
    for k, fn in RAW_SOURCES.items():
        dst = RAW_DIR / f"01_guardian_{k}_raw.jpg"
        shutil.copy2(BRAIN_DIR / fn, dst)
        raw_paths[k] = dst

    # 1. Deterministic 4-dir Idle (6F @ 8fps) directly from locked MidRes 80x80 sprites!
    idle_dir = OUT_ROOT / "Idle-6F"
    (idle_dir / "Frames-112x96").mkdir(parents=True, exist_ok=True)
    idle_4dir = {}
    idle_sheet = Image.new("RGBA", (CW * 6, CH * 4), (0, 0, 0, 0))
    for ri, (dk, _) in enumerate(DIRS4):
        base = Image.open(CHAR_ROOT / f"01_guardian_midres_{dk}.png").convert("RGBA")
        frs = build_idle_6f(base, is_back=dk.startswith("back"))
        idle_4dir[dk] = frs
        for fi, im in enumerate(frs):
            im.save(idle_dir / "Frames-112x96" / f"01_guardian_idle_{dk}_f{fi:02d}.png")
            idle_sheet.alpha_composite(im, (fi * CW, ri * CH))
    idle_sheet.save(idle_dir / "01_guardian_midres_Idle_4Dir_Sheet.png")
    save_anim_gif(idle_4dir["front_right"], idle_dir / "01_guardian_midres_Idle_2x.gif", fps=8.0, scale=2)
    print("Built 4-dir Idle 6F (zero-flicker breathing + blink)")

    # Helper to extract & scale-match any NB3 animation sheet to exact BASE_BODY_H = 65px!
    def extract_sheet(key: str, n_frames: int, ref_frame_idx: int, keep_bounce: bool, lunge_offsets: list[int] | None = None) -> list[Image.Image]:
        rgb = np.asarray(Image.open(raw_paths[key]).convert("RGB"))
        fg, bg_ref = extract_fg_mask(rgb)
        boxes = segment_n_frames(fg, n_frames)
        # Calibrate cell_p from reference standing frame's height so character body matches 65px!
        ref_box = boxes[ref_frame_idx]
        ref_h = ref_box[3] - ref_box[1]
        cell_p = ref_h / BASE_BODY_H
        ref_foot_y = max(b[3] for b in boxes)
        out_frames = []
        for fi, box in enumerate(boxes):
            ox = lunge_offsets[fi] if lunge_offsets else 0
            im = resample_frame_to_canvas(rgb, fg, bg_ref, box, cell_p, ref_foot_y, anchor_x_offset=ox, keep_bounce=keep_bounce)
            out_frames.append(im)
        print(f"Extracted {key:12s}: {n_frames}F | ref_h={ref_h}px -> cell_p={cell_p:.2f}px")
        return out_frames

    # 2. Walk 6F (FR + BR + FL/BL mirrors)
    walk_fr = extract_sheet("walk_fr", 6, ref_frame_idx=0, keep_bounce=True)
    walk_br = extract_sheet("walk_br", 6, ref_frame_idx=0, keep_bounce=True)
    walk_fl = [im.transpose(Image.Transpose.FLIP_LEFT_RIGHT) for im in walk_fr]
    walk_bl = [im.transpose(Image.Transpose.FLIP_LEFT_RIGHT) for im in walk_br]
    walk_dir = OUT_ROOT / "Walk-6F"
    (walk_dir / "Frames-112x96").mkdir(parents=True, exist_ok=True)
    walk_map = {"front_right": walk_fr, "front_left": walk_fl, "back_left": walk_bl, "back_right": walk_br}
    walk_4sheet = Image.new("RGBA", (CW * 6, CH * 4), (0, 0, 0, 0))
    for ri, (dk, _) in enumerate(DIRS4):
        for fi, im in enumerate(walk_map[dk]):
            im.save(walk_dir / "Frames-112x96" / f"01_guardian_walk_{dk}_f{fi:02d}.png")
            walk_4sheet.alpha_composite(im, (fi * CW, ri * CH))
    walk_4sheet.save(walk_dir / "01_guardian_midres_Walk_4Dir_Sheet.png")
    save_anim_gif(walk_fr, walk_dir / "01_guardian_midres_Walk_FR_2x.gif", fps=10.0, scale=2)
    save_anim_gif(walk_br, walk_dir / "01_guardian_midres_Walk_BR_2x.gif", fps=10.0, scale=2)

    # 2-row compact walk sheet for HTML viewer (row 0 = FR, row 1 = BR; FL/BL flipped in Canvas!)
    walk_2row = Image.new("RGBA", (CW * 6, CH * 2), (0, 0, 0, 0))
    for fi in range(6):
        walk_2row.alpha_composite(walk_fr[fi], (fi * CW, 0))
        walk_2row.alpha_composite(walk_br[fi], (fi * CW, CH))

    # 3. [1] Holy Sword Slash 6F (FR + FL)
    sword_fr = extract_sheet("sword_slash", 6, ref_frame_idx=0, keep_bounce=False, lunge_offsets=[0, -2, 4, 6, 3, 0])
    sword_dir = OUT_ROOT / "Attack-SwordSlash-6F"
    (sword_dir / "Frames-112x96").mkdir(parents=True, exist_ok=True)
    sword_sheet = Image.new("RGBA", (CW * 6, CH), (0, 0, 0, 0))
    for fi, im in enumerate(sword_fr):
        im.save(sword_dir / "Frames-112x96" / f"01_guardian_sword_slash_fr_f{fi:02d}.png")
        sword_sheet.alpha_composite(im, (fi * CW, 0))
    sword_sheet.save(sword_dir / "01_guardian_midres_SwordSlash_Sheet.png")
    save_anim_gif(sword_fr, sword_dir / "01_guardian_midres_SwordSlash_2x.gif", fps=12.0, scale=2)

    # 4. [4] Winged Shield Bash Counter 4F (FR + FL)
    shield_fr = extract_sheet("shield_bash", 4, ref_frame_idx=3, keep_bounce=False, lunge_offsets=[-2, 6, 4, 0])
    # Clean any stray detached sparkle pixels from F2's right edge that fell into F3's left margin
    f3_arr = np.asarray(shield_fr[3]).copy()
    alpha3 = f3_arr[:, :, 3] > 0
    seen3 = np.zeros_like(alpha3)
    comps3 = []
    for y0, x0 in zip(*np.where(alpha3)):
        if seen3[y0, x0]:
            continue
        comp = []
        cq = deque([(int(y0), int(x0))])
        seen3[y0, x0] = True
        while cq:
            cy, cx = cq.popleft()
            comp.append((cy, cx))
            for ny in range(cy - 1, cy + 2):
                for nx in range(cx - 1, cx + 2):
                    if 0 <= ny < CH and 0 <= nx < CW and not seen3[ny, nx] and alpha3[ny, nx]:
                        seen3[ny, nx] = True
                        cq.append((ny, nx))
        comps3.append(comp)
    if comps3:
        main_size = max(len(c) for c in comps3)
        for comp in comps3:
            if len(comp) < main_size * 0.05:
                for cy, cx in comp:
                    f3_arr[cy, cx] = 0
    shield_fr[3] = Image.fromarray(f3_arr, "RGBA")
    shield_dir = OUT_ROOT / "Attack-ShieldBash-4F"
    (shield_dir / "Frames-112x96").mkdir(parents=True, exist_ok=True)
    shield_sheet = Image.new("RGBA", (CW * 4, CH), (0, 0, 0, 0))
    for fi, im in enumerate(shield_fr):
        im.save(shield_dir / "Frames-112x96" / f"01_guardian_shield_bash_fr_f{fi:02d}.png")
        shield_sheet.alpha_composite(im, (fi * CW, 0))
    shield_sheet.save(shield_dir / "01_guardian_midres_ShieldBash_Sheet.png")
    save_anim_gif(shield_fr, shield_dir / "01_guardian_midres_ShieldBash_2x.gif", fps=12.0, scale=2)

    build_contact_sheet({
        "idle_fr": idle_4dir["front_right"],
        "walk_fr": walk_fr,
        "walk_br": walk_br,
        "sword_slash": sword_fr,
        "shield_bash": shield_fr,
    })

    anim_meta = [
        {"badge": "Idle", "ko": "대기 (정면 FR)", "sheetKey": "idle", "row": 0, "frames": 6, "fps": 8, "pauseEnd": False},
        {"badge": "Walk", "ko": "걷기 (정면 FR)", "sheetKey": "walk", "row": 0, "frames": 6, "fps": 10, "pauseEnd": False},
        {"badge": "Walk", "ko": "걷기 (후면 BR)", "sheetKey": "walk", "row": 1, "frames": 6, "fps": 10, "pauseEnd": False},
        {"badge": "1",    "ko": "성광 베기 (검격)", "sheetKey": "sword", "row": 0, "frames": 6, "fps": 12, "pauseEnd": True},
        {"badge": "4",    "ko": "심판의 방패치기 (카운터)", "sheetKey": "shield", "row": 0, "frames": 4, "fps": 12, "pauseEnd": True},
    ]
    build_sandbox_html({"idle": idle_sheet, "walk": walk_2row, "sword": sword_sheet, "shield": shield_sheet}, anim_meta)

    manifest = {
        "character": "01_guardian",
        "ko": "수호기사 (중해상도 애니메이션)",
        "canvasSize": [CW, CH],
        "footPivotPx": [FOOT_X, FOOT_Y],
        "unityPivot": [round(FOOT_X / CW, 6), round((CH - FOOT_Y) / CH, 6)],
        "animations": [
            {"name": "Idle", "frames": 6, "fps": 8, "dirs": 4, "sheet": "Idle-6F/01_guardian_midres_Idle_4Dir_Sheet.png"},
            {"name": "Walk", "frames": 6, "fps": 10, "dirs": 4, "sheet": "Walk-6F/01_guardian_midres_Walk_4Dir_Sheet.png"},
            {"name": "SwordSlash", "frames": 6, "fps": 12, "dirs": 2, "sheet": "Attack-SwordSlash-6F/01_guardian_midres_SwordSlash_Sheet.png"},
            {"name": "ShieldBash", "frames": 4, "fps": 12, "dirs": 2, "sheet": "Attack-ShieldBash-4F/01_guardian_midres_ShieldBash_Sheet.png"},
        ],
    }
    (OUT_ROOT / "animations_manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    print("ALL 01 GUARDIAN MID-RES ANIMATIONS BUILT SUCCESSFULLY!")


if __name__ == "__main__":
    main()
