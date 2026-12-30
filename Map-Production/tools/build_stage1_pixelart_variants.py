"""
Astella Part 1 — Stage 1 Pixel-Art (Dot) Style Prototype & 4-Style Comparison Builder
Builds clean, low-saturation HD pixel-art variants of Stage 1 (Village Square) matched to
the confirmed 2.40x camera zoom / Hero 1.7x (~4.08px per dot) / Boss 3.0x in-game view:

  1. Dot 2px (Fine HD Pixel Art · Sea of Stars / Octopath HD density):
       Native pixel canvas 2304x1296 -> at 2.40x on 1920x1080, 1 map dot = exactly 2x2 screen px!
  2. Dot 3px (Balanced Modern RPG Pixel Art · Guardian Tales / Eastward density):
       Native pixel canvas 1536x864  -> at 2.40x on 1920x1080, 1 map dot = exactly 3x3 screen px!
  3. Dot 4px (1:1 Hero-Matched Pixel Art · Party8 hero dot size = 4.08px!):
       Native pixel canvas 1152x648  -> at 2.40x on 1920x1080, 1 map dot = exactly 4x4 screen px!

Outputs:
  - Map-Production/Part1-1920x1080-Square75-StyleA/PixelArt-Variants/
      * 01_stage1_dot_2px_2304x1296.png
      * 01_stage1_dot_3px_1536x864.png
      * 01_stage1_dot_4px_1152x648.png
  - Map-Production/Part1-1920x1080-Square75-StyleA/Scale-Comparison/
      * Stage1_240x_PixelArt_Compare_4Styles.png
      * Stage1_1920x1080_Dot2px_Z240.png
      * Stage1_1920x1080_Dot3px_Z240.png
      * Stage1_1920x1080_Dot4px_Z240.png
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageEnhance
from scipy import ndimage

TOOLS_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(TOOLS_DIR))
import build_stage1_4k_master as s1_4k
import build_part1_all7_maps as m7
import build_part1_1920_all7_maps as m1920
import build_ingame_scale_viewer as bv

OUT_ROOT = s1_4k.OUT_ROOT
PIX_DIR = OUT_ROOT / "PixelArt-Variants"
OFFICIAL_DOT2PX_DIR = OUT_ROOT / "PixelArt-2px"
EXPORT_DIR = s1_4k.EXPORT_DIR
NAT_DIR = s1_4k.NAT_DIR
CMP_DIR = OUT_ROOT / "Scale-Comparison"


def build_sharp_unblurred_4k_source() -> Image.Image:
    """Build the clean, calm low-saturation 4608x2592 Stage 1 BEFORE Gaussian blur so pixel downsampling is razor crisp."""
    src = Image.open(s1_4k.SRC_PATH).convert("RGB")
    bg_4k = s1_4k.cel_art_superres_4k(src)
    floor_4k, mask_4k = s1_4k.build_native_4k_diamond_floor_and_compass(src)
    sharp = bg_4k.copy()
    sharp.paste(floor_4k.convert("RGB"), (0, 0), mask_4k)
    # Match our calm focus-friendly low-saturation tone (0.86x color) so pixel heroes & boss pop!
    sharp = ImageEnhance.Color(sharp).enhance(0.86)
    return sharp


def convert_to_clean_pixel_art(
    sharp_4k: Image.Image,
    pw: int,
    ph: int,
    n_colors: int = 56,
    bayer_strength: float = 3.5,
) -> Image.Image:
    """
    Convert crisp 4608x2592 cel-art master into authentic, clean pixel art at (pw, ph):
      - Area/BOX downsample preserves exact proportions & crisp 1px dark seams
      - Mild unsharp pre-pass keeps 1px stone bevels & lantern panes crisp without ringing
      - Subtle ordered 2x2 Bayer pre-dither prevents flat plastic banding on stone gradients
      - Clean FASTOCTREE quantization into a calm curated 48-64 color pixel palette (zero noisy FS speckle!)
    """
    # Step 1: Clean area-averaged downsample to exact pixel-art resolution
    px = sharp_4k.resize((pw, ph), Image.Resampling.BOX)

    # Step 2: Gentle 1px pixel-art crispness + subtle dark-line stabilization
    arr = np.array(px, dtype=np.float32)
    blur = np.empty_like(arr)
    for c in range(3):
        blur[:, :, c] = ndimage.gaussian_filter(arr[:, :, c], sigma=0.75)
    detail = np.clip(arr - blur, -16.0, 12.0)
    arr = np.clip(arr + detail * 0.55, 0.0, 255.0)

    # Step 3: Very subtle ordered 2x2 Bayer matrix dither ONLY on smooth areas (classic HD pixel-art stone feel!)
    if bayer_strength > 0:
        bayer2 = np.array([[-0.5, 0.5], [0.25, -0.25]], dtype=np.float32)
        by = np.tile(bayer2, (ph // 2 + 1, pw // 2 + 1))[:ph, :pw, None]
        lum = 0.299 * arr[:, :, 0] + 0.587 * arr[:, :, 1] + 0.114 * arr[:, :, 2]
        grad = np.hypot(ndimage.sobel(lum, axis=1), ndimage.sobel(lum, axis=0))
        flat_mask = np.clip((26.0 - grad) / 20.0, 0.0, 1.0)[:, :, None]
        arr = np.clip(arr + by * bayer_strength * flat_mask, 0.0, 255.0)

    im_pre = Image.fromarray(arr.astype(np.uint8), mode="RGB")

    # Step 4: Clean cluster quantization (no Floyd-Steinberg noise!)
    q = im_pre.quantize(colors=n_colors, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
    return q.convert("RGB")


def render_pixel_zoomed_scene(
    pix_im: Image.Image,
    map_meta: dict,
    heroes: dict[str, Image.Image],
    bosses: dict[str, tuple[Image.Image, int, int]],
    cam_zoom: float = 2.40,
    cam_cx: float = 960.0,
    cam_cy: float = 595.0,
    hero_scale: float = 1.7,
    boss_scale: float = 3.0,
    badge_text: str | None = None,
) -> Image.Image:
    """Render 1920x1080 zoomed view using NEAREST resampling on the pixel-art map so every dot is razor-crisp!"""
    W, H = 1920, 1080
    view_w, view_h = W / cam_zoom, H / cam_zoom
    vx0 = max(0.0, min(W - view_w, cam_cx - view_w / 2.0))
    vy0 = max(0.0, min(H - view_h, cam_cy - view_h / 2.0))
    vx1, vy1 = vx0 + view_w, vy0 + view_h

    mw, mh = pix_im.size
    sx, sy = mw / W, mh / H
    crop = pix_im.crop((
        int(round(vx0 * sx)),
        int(round(vy0 * sy)),
        int(round(vx1 * sx)),
        int(round(vy1 * sy)),
    ))
    # NEAREST upscale preserves crisp square pixel-art dots!
    cv = crop.resize((W, H), Image.Resampling.NEAREST).convert("RGBA")

    def world_to_screen(wx: float, wy: float) -> tuple[float, float]:
        return ((wx - vx0) * cam_zoom, (wy - vy0) * cam_zoom)

    ents = []
    for bid, bx, by, flip in map_meta["bosses_normal"]:
        bim, fx, fy = bosses[bid]
        ents.append(("boss", by, bx, bim, fx, fy, flip, boss_scale))
    for hk, hx, hy, flip in map_meta["heroes"]:
        ents.append(("hero", hy, hx, heroes[hk], 32, 58, flip, hero_scale))
    ents.sort(key=lambda t: t[1])

    sh_layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    shd = ImageDraw.Draw(sh_layer)
    for kind, ey, ex, im, fx, fy, flip, sc in ents:
        px_s, py_s = world_to_screen(ex, ey)
        eff = sc * cam_zoom
        rx = int(round((26 if kind == "boss" else 12) * eff))
        ry = int(round((11 if kind == "boss" else 5.5) * eff))
        shd.ellipse([px_s - rx, py_s - ry, px_s + rx, py_s + ry], fill=(12, 10, 24, 134))
    cv.alpha_composite(sh_layer)

    for kind, ey, ex, im, fx, fy, flip, sc in ents:
        px_s, py_s = world_to_screen(ex, ey)
        eff = sc * cam_zoom
        spr = im.transpose(Image.Transpose.FLIP_LEFT_RIGHT) if flip else im
        sw = max(1, int(round(spr.width * eff)))
        sh = max(1, int(round(spr.height * eff)))
        spr_s = spr.resize((sw, sh), Image.Resampling.NEAREST)
        m1920.paste_alpha_safe(cv, spr_s, int(round(px_s - fx * eff)), int(round(py_s - fy * eff)))

    bv.draw_ingame_hud_pil(cv, map_meta, heroes, is_lobby=False, is_hard=False, cam_zoom=cam_zoom, hero_scale=hero_scale, boss_scale=boss_scale)

    if badge_text:
        bd = ImageDraw.Draw(cv)
        f_b = bv.load_font(18, True)
        bd.rounded_rectangle([24, 980, 624, 1054], radius=12, fill=(12, 13, 24, 232), outline=(109, 242, 180, 235), width=2)
        bd.text((40, 1004), badge_text, fill=(246, 248, 255, 255), font=f_b)

    return cv.convert("RGB")


def main() -> None:
    import shutil
    PIX_DIR.mkdir(parents=True, exist_ok=True)
    OFFICIAL_DOT2PX_DIR.mkdir(parents=True, exist_ok=True)
    CMP_DIR.mkdir(parents=True, exist_ok=True)

    print("[1/3] Building clean sharp low-saturation 4608x2592 Stage 1 source for official Dot 2px build...")
    sharp_4k = build_sharp_unblurred_4k_source()

    # Official Dot 2px (2304x1296) uses clean 72-color calm cathedral pixel palette & minimal bayer (0.8) -> zero floor speckle!
    specs = [
        ("dot2px", 2304, 1296, 72, 0.8, "01_stage1_dot_2px_2304x1296.png", "Stage1_1920x1080_Dot2px_Z240.png", "도트 2px 확정 · 정밀 HD 도트 (2304×1296 · 72색 · Point)"),
        ("dot3px", 1536, 864, 56, 1.5, "01_stage1_dot_3px_1536x864.png", "Stage1_1920x1080_Dot3px_Z240.png", "도트 3px · 밸런스 도트 (1536×864 · 56색)"),
        ("dot4px", 1152, 648, 48, 2.0, "01_stage1_dot_4px_1152x648.png", "Stage1_1920x1080_Dot4px_Z240.png", "도트 4px · 영웅 1:1 도트 (1152×648 · 48색)"),
    ]

    heroes = {k: m7.load_party8_hero(p) for k, p in m7.HERO_PATHS.items()}
    bosses = {k: (Image.open(spec["path"]).convert("RGBA"), spec["fx"], spec["fy"]) for k, spec in m7.BOSS_SPECS.items()}
    s1_m = [m for m in m1920.MAPS_META if m["key"] == "stage1"][0]

    print("[2/3] Generating official polished Dot 2px (2304x1296) and reference 3px/4px variants...")
    pix_renders = []
    for key, pw, ph, n_col, bayer, raw_name, shot_name, lbl in specs:
        pim = convert_to_clean_pixel_art(sharp_4k, pw, ph, n_colors=n_col, bayer_strength=bayer)
        out_p = PIX_DIR / raw_name
        pim.save(out_p, format="PNG", optimize=True)
        print(f"  Saved {out_p.name} ({pw}x{ph}, {out_p.stat().st_size / 1024:.1f} KB)")

        if key == "dot2px":
            # Export as Official Stage 1 Dot 2px Master (2304x1296) + Unity Export + 1920x1080 preview copy
            off_p = OFFICIAL_DOT2PX_DIR / "01_stage1_village_square_dot2px_2304x1296.png"
            exp_dot_p = EXPORT_DIR / "stage1_dot2px.png"
            shutil.copy2(out_p, off_p)
            shutil.copy2(out_p, exp_dot_p)
            # Also update 1920x1080 standard preview with crisp downsampled dot2px
            fhd_p = NAT_DIR / "01_stage1_village_square.png"
            pim.resize((1920, 1080), Image.Resampling.LANCZOS).save(fhd_p, format="PNG", optimize=True)
            shutil.copy2(fhd_p, EXPORT_DIR / "stage1.png")
            print(f"  Exported Official Stage 1 Dot 2px: {off_p.name} & {exp_dot_p.name}")

        shot = render_pixel_zoomed_scene(pim, s1_m, heroes, bosses, 2.40, 960, 595, 1.7, 3.0, badge_text=None)
        shot.save(CMP_DIR / shot_name, format="PNG", optimize=True)
        shot_badged = render_pixel_zoomed_scene(pim, s1_m, heroes, bosses, 2.40, 960, 595, 1.7, 3.0, badge_text=lbl)
        pix_renders.append((shot_badged, key == "dot2px"))

    print("[3/3] Building 4-style comparison sheet (Soft 4K vs Confirmed Dot 2px / 3px / 4px)...")
    soft_4k = Image.open(s1_4k.UHD_DIR / "01_stage1_village_square_4608x2592.png").convert("RGB")
    soft_badged = bv.render_zoomed_ingame_scene(
        soft_4k, s1_m, heroes, bosses, 2.40, 960, 595, 1.7, 3.0, False, True,
        badge_text="비교 기준 · 저채도 소프트 4K+ 일러스트 (4608×2592)",
    )
    items = [(soft_badged, False)] + pix_renders

    tw, th, gap, hdr = 960, 540, 16, 70
    sheet = Image.new("RGB", (tw * 2 + gap * 3, hdr + th * 2 + gap * 3), (12, 13, 22))
    sd = ImageDraw.Draw(sheet)
    sd.text((22, 14), "ASTELLA · Stage 1 (2.40× · H1.7 · B3.0) 확정 도트 2px vs 소프트 4K / 도트 3px·4px 비교", fill=(246, 214, 126), font=bv.load_font(24, True))
    sd.text((22, 46), "확정: 도트 2px (2304×1296 · 72색 · Unity Point 필터) · 2.40× 1080p에서 1도트=2px (영웅 4.08px의 절반 밀도)", fill=(166, 174, 206), font=bv.load_font(14, False))
    for i, (im_full, hi) in enumerate(items):
        r, c = i // 2, i % 2
        px_x, py_y = gap + c * (tw + gap), hdr + gap + r * (th + gap)
        sheet.paste(im_full.resize((tw, th), Image.Resampling.LANCZOS), (px_x, py_y))
        sd.rectangle([px_x, py_y, px_x + tw - 1, py_y + th - 1], outline=(109, 242, 180) if hi else (78, 84, 120), width=3 if hi else 1)
    sheet.save(CMP_DIR / "Stage1_240x_PixelArt_Compare_4Styles.png", format="PNG", optimize=True)
    print("DONE: Official Stage 1 Dot 2px (2304x1296) & 4-style comparison saved.")


if __name__ == "__main__":
    main()
