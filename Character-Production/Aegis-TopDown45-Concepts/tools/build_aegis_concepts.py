import json
import hashlib
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = Path(r"C:\Users\godki\orca\workspaces\Astella\Character-resource\Character-Production\Aegis-TopDown45-Concepts")
ARTIFACT_DIR = Path(r"C:\Users\godki\.gemini\antigravity-cli\brain\a254d1a4-7b05-411d-b567-5ee56f64be33")

CONCEPTS = [
    {
        "id": "01_modern_cel_sd",
        "num": "01",
        "title_ko": "모던 애니메 셀 셰이딩 SD",
        "title_en": "Modern Anime Cel-Shaded SD",
        "tag": "유지 · Spine2D / 모던 2D RPG",
        "summary": "깔끔한 다크네이비 선화와 2단 셀 명암·광택 하이라이트. 애니메이션 생산성과 전장 시인성의 표준 밸런스.",
        "source": ARTIFACT_DIR / "01_modern_cel_sd_1796468852741.jpg",
        "pixel_mode": False,
        "is_new": False,
    },
    {
        "id": "02_classic_16bit_pixel",
        "num": "02",
        "title_ko": "클래식 16비트 콤팩트 도트",
        "title_en": "Classic 16-Bit Chunky Pixel Art",
        "tag": "신규 · 라그나로크 / GBA / 정통 도트",
        "summary": "48~56px급 굵직하고 아기자기한 정통 16비트 도트. 작은 인게임 해상도에서 가장 명쾌한 클래식 RPG 매력.",
        "source": ARTIFACT_DIR / "aegis_paladin_concept05_pixel16bit_v2_1796469907058.jpg",
        "pixel_mode": True,
        "is_new": True,
    },
    {
        "id": "03_watercolor_ink_wash",
        "num": "03",
        "title_ko": "수채화 & 만년필 잉크 워시",
        "title_en": "Storybook Watercolor & Dip-Pen Wash",
        "tag": "신규 · 동화책 수채화 / 펜화",
        "summary": "섬세한 세피아·인디고 펜선과 투명한 수채 번짐. 아스텔라의 성좌·성소 세계관과 서정적으로 어우러지는 순수 2D.",
        "source": ARTIFACT_DIR / "aegis_concept06_watercolor_topdown45_1796469887240.jpg",
        "pixel_mode": False,
        "is_new": True,
    },
    {
        "id": "04_lineless_flat_vector",
        "num": "04",
        "title_ko": "플랫 벡터 · 페이퍼 컷아웃",
        "title_en": "Lineless Flat Vector / Paper Cutout",
        "tag": "신규 · 모던 인디 / 리소그래프",
        "summary": "외곽선 없이 면과 도형·은은한 종이 질감으로 쌓은 세련된 플랫 2D. 깔끔한 실루엣과 독보적인 인디 감성.",
        "source": ARTIFACT_DIR / "aegis_topdown45_lineless_vector_concept07_1796469886160.jpg",
        "pixel_mode": False,
        "is_new": True,
    },
    {
        "id": "05_gothic_stained_glass",
        "num": "05",
        "title_ko": "고딕 스테인드글라스 · 펜 해칭",
        "title_en": "Gothic Stained-Glass & Ink Hatching",
        "tag": "신규 · 성당 유리화 / 다크 판타지",
        "summary": "납선(lead-line)·펜 크로스해칭과 보석빛 사파이어·금장 채색. 성전/시계태엽 보스 레이드 테마와 압도적 개성.",
        "source": ARTIFACT_DIR / "aegis_gothic_stained_glass_sprite_v2_1796469909532.jpg",
        "pixel_mode": False,
        "is_new": True,
    },
    {
        "id": "06_colored_pencil_storybook",
        "num": "06",
        "title_ko": "색연필 · 파스텔 크레용 그림책",
        "title_en": "Colored Pencil & Pastel Storybook",
        "tag": "신규 · 핸드드로잉 그림책 2D",
        "summary": "포근한 색연필 아웃라인과 부드러운 파스텔·크레용 질감. 따뜻하고 친근한 아날로그 손그림 2D 캐릭터 감성.",
        "source": ARTIFACT_DIR / "aegis_concept09_colored_pencil_topdown45_v2_1796469922974.jpg",
        "pixel_mode": False,
        "is_new": True,
    },
]


def extract_chroma_rgba(img_rgb: Image.Image, pixel_mode: bool = False) -> Image.Image:
    arr = np.asarray(img_rgb.convert("RGB"), dtype=np.float32)
    h, w, _ = arr.shape
    r, g, b = arr[:, :, 0], arr[:, :, 1], arr[:, :, 2]

    corners = np.concatenate([
        arr[:16, :16].reshape(-1, 3),
        arr[:16, -16:].reshape(-1, 3),
        arr[-16:, :16].reshape(-1, 3),
        arr[-16:, -16:].reshape(-1, 3),
    ], axis=0)
    bg_rgb = np.median(corners, axis=0)
    bg_r, bg_g, bg_b = bg_rgb

    rb_max = np.maximum(r, b)
    green_excess = g - rb_max
    dist = np.sqrt((r - bg_r) ** 2 + (g - bg_g) ** 2 + (b - bg_b) ** 2)

    sure_bg = (green_excess > 42.0) & (g > 110.0) & (dist < 135.0)

    if pixel_mode:
        alpha = np.where((green_excess > 30.0) & (g > 95.0), 0.0, 255.0)
        bg_mask = alpha == 0
        padded = np.pad(bg_mask, 1, mode="constant", constant_values=True)
        neighbor_bg = (
            padded[:-2, 1:-1] | padded[2:, 1:-1] | padded[1:-1, :-2] | padded[1:-1, 2:] |
            padded[:-2, :-2] | padded[:-2, 2:] | padded[2:, :-2] | padded[2:, 2:]
        )
        fringe = (~bg_mask) & neighbor_bg & (green_excess > 14.0) & (g > 80.0)
        alpha[fringe] = 0.0
    else:
        t = (green_excess - 10.0) / (46.0 - 10.0)
        t = np.clip(t, 0.0, 1.0)
        is_green_region = (g > 60.0) & (dist < 185.0) & (green_excess > 10.0)
        alpha = np.where(is_green_region, (1.0 - t) * 255.0, 255.0)
        alpha[sure_bg] = 0.0

    fg_bin = alpha > 16.0
    keep = np.zeros((h, w), dtype=bool)
    try:
        from scipy import ndimage
        labeled, num = ndimage.label(fg_bin)
        sizes = ndimage.sum(fg_bin, labeled, range(1, num + 1))
        for idx, sz in enumerate(sizes, start=1):
            if sz >= 300:
                keep[labeled == idx] = True
    except Exception:
        keep = fg_bin
    alpha = np.where(keep, alpha, 0.0)

    out_r, out_g, out_b = r.copy(), g.copy(), b.copy()

    # Neutralize any chroma-green spill without shifting hue toward magenta
    pos_green = np.maximum(0.0, out_g - rb_max)
    has_green_cast = (alpha > 0) & (pos_green > 0.5)
    lum_lift = pos_green * 0.14
    out_g = np.where(has_green_cast, np.clip(rb_max + lum_lift, 0, 255), out_g)
    out_r = np.where(has_green_cast, np.clip(out_r + lum_lift, 0, 255), out_r)
    out_b = np.where(has_green_cast, np.clip(out_b + lum_lift, 0, 255), out_b)

    semi = (alpha > 0) & (alpha < 250)
    a_norm = np.clip(alpha / 255.0, 0.08, 1.0)
    out_r = np.where(semi, np.clip((out_r - (1.0 - a_norm) * bg_r * 0.25) / np.maximum(a_norm, 0.4), 0, 255), out_r)
    out_b = np.where(semi, np.clip((out_b - (1.0 - a_norm) * bg_b * 0.25) / np.maximum(a_norm, 0.4), 0, 255), out_b)
    out_g = np.where(semi, np.clip(out_g, np.minimum(out_r, out_b), np.maximum(out_r, out_b)), out_g)

    rgba = np.stack([
        np.clip(out_r, 0, 255),
        np.clip(out_g, 0, 255),
        np.clip(out_b, 0, 255),
        np.clip(alpha, 0, 255),
    ], axis=-1).astype(np.uint8)
    return Image.fromarray(rgba, mode="RGBA")


def normalize_sprite(rgba: Image.Image, canvas_size: int = 512, target_h: int = 424, pivot_y: int = 468, pixel_mode: bool = False) -> Image.Image:
    arr = np.asarray(rgba)
    mask = arr[:, :, 3] > 20
    ys, xs = np.where(mask)
    y0, y1 = int(ys.min()), int(ys.max()) + 1
    x0, x1 = int(xs.min()), int(xs.max()) + 1
    cropped = rgba.crop((x0, y0, x1, y1))

    cw, ch = cropped.size
    scale = min(target_h / ch, (canvas_size - 48) / cw)
    nw = max(1, int(round(cw * scale)))
    nh = max(1, int(round(ch * scale)))

    resample = Image.Resampling.NEAREST if pixel_mode else Image.Resampling.LANCZOS
    resized = cropped.resize((nw, nh), resample)

    canvas = Image.new("RGBA", (canvas_size, canvas_size), (0, 0, 0, 0))
    px = (canvas_size - nw) // 2
    py = max(16, pivot_y - nh)
    canvas.alpha_composite(resized, (px, py))
    return canvas


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def load_font(size: int, bold: bool = False):
    candidates = [
        r"C:\Windows\Fonts\malgunbd.ttf" if bold else r"C:\Windows\Fonts\malgun.ttf",
        r"C:\Windows\Fonts\segoeui.ttf",
    ]
    for p in candidates:
        if Path(p).exists():
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def draw_shadow_ellipse(layer: Image.Image, cx: int, cy: int, rx: int, ry: int, opacity: int = 135):
    sh = Image.new("RGBA", layer.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(sh)
    d.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=(6, 10, 22, opacity))
    sh = sh.filter(ImageFilter.GaussianBlur(radius=max(2, rx // 8)))
    layer.alpha_composite(sh)


def build_comparison_sheet(sprites: list, out_path: Path):
    # 6 columns x 2 rows presentation sheet (2480 x 1180)
    W, H = 2480, 1180
    bg = Image.new("RGBA", (W, H), (14, 18, 30, 255))
    draw = ImageDraw.Draw(bg)

    f_title = load_font(34, bold=True)
    f_sub = load_font(18, bold=False)
    f_card = load_font(20, bold=True)
    f_tag = load_font(14, bold=False)
    f_small = load_font(16, bold=True)
    f_badge = load_font(14, bold=True)

    draw.text((44, 30), "ASTELLA · 이지스(Aegis) 45° 탑다운 순수 2D 화풍 컨셉 6종 비교 (3D 제외)", fill=(244, 240, 228, 255), font=f_title)
    draw.text((44, 76), "01 유지 + 신규 순수 2D 5종(02~06) · 공통: 01_수호기사 원화 · 45° 탑다운 · 아래(남쪽) 정면(카메라 미주시) · 2.6등신 SD · 투명 RGBA (512×512)", fill=(168, 182, 210, 255), font=f_sub)

    margin_x = 36
    gap = 18
    card_w = (W - margin_x * 2 - gap * 5) // 6  # 386

    r1_y, r1_h = 122, 562
    r2_y, r2_h = 714, 428

    draw.text((44, r2_y - 30), "실전 인게임 스케일 · 어두운 성소 & 붉은 보스 장판(AoE) 시인성 테스트 (엔진 바닥 그림자 적용)", fill=(235, 198, 128, 255), font=f_small)

    for i, (meta, spr) in enumerate(sprites):
        x = margin_x + i * (card_w + gap)
        border_col = (214, 174, 94, 255) if not meta["is_new"] else (72, 92, 134, 255)

        # --- Row 1 Card ---
        draw.rounded_rectangle([x, r1_y, x + card_w, r1_y + r1_h], radius=18, fill=(24, 30, 48, 255), outline=border_col, width=2)
        floor_box = [x + 14, r1_y + 14, x + card_w - 14, r1_y + 422]
        draw.rounded_rectangle(floor_box, radius=12, fill=(32, 40, 62, 255), outline=(52, 64, 96, 255), width=1)
        for gy in range(r1_y + 60, r1_y + 420, 48):
            draw.line([(x + 16, gy), (x + card_w - 16, gy)], fill=(42, 52, 78, 140), width=1)
        for gx in range(x + 48, x + card_w - 16, 48):
            draw.line([(gx, r1_y + 16), (gx, r1_y + 420)], fill=(42, 52, 78, 140), width=1)

        disp_size = 358
        resample = Image.Resampling.NEAREST if meta["pixel_mode"] else Image.Resampling.LANCZOS
        s_large = spr.resize((disp_size, disp_size), resample)
        cx = x + card_w // 2
        foot_y = r1_y + 390
        draw_shadow_ellipse(bg, cx, foot_y - 6, 82, 24, opacity=140)
        bg.alpha_composite(s_large, (cx - disp_size // 2, foot_y - int(disp_size * 468 / 512)))

        # Number + status pill
        draw.rounded_rectangle([x + 22, r1_y + 22, x + 64, r1_y + 52], radius=8, fill=(214, 174, 94, 255))
        draw.text((x + 31, r1_y + 25), meta["num"], fill=(20, 22, 30, 255), font=f_card)
        pill_txt = "유지" if not meta["is_new"] else "NEW"
        pill_bg = (74, 96, 142, 255) if not meta["is_new"] else (52, 138, 114, 255)
        draw.rounded_rectangle([x + 72, r1_y + 24, x + 122, r1_y + 50], radius=7, fill=pill_bg)
        draw.text((x + 81, r1_y + 27), pill_txt, fill=(246, 248, 252, 255), font=f_badge)

        draw.text((x + 18, r1_y + 436), f"{meta['num']}. {meta['title_ko']}", fill=(248, 246, 240, 255), font=f_card)
        draw.text((x + 18, r1_y + 467), meta["tag"], fill=(154, 194, 248, 255), font=f_tag)

        # Wrap summary neatly inside card width
        max_tw = card_w - 36
        lines, cur = [], ""
        for ch in meta["summary"]:
            if draw.textlength(cur + ch, font=f_tag) <= max_tw:
                cur += ch
            else:
                lines.append(cur.strip())
                cur = ch
                if len(lines) == 2:
                    break
        if cur and len(lines) < 2:
            lines.append(cur.strip())
        elif len(lines) == 2 and len("".join(lines)) < len(meta["summary"]):
            while lines[1] and draw.textlength(lines[1] + "…", font=f_tag) > max_tw:
                lines[1] = lines[1][:-1]
            lines[1] = lines[1].rstrip() + "…"
        for li, ltxt in enumerate(lines):
            draw.text((x + 18, r1_y + 494 + li * 22), ltxt, fill=(192, 200, 218, 255), font=f_tag)

        # --- Row 2 Card ---
        draw.rounded_rectangle([x, r2_y, x + card_w, r2_y + r2_h], radius=18, fill=(20, 22, 34, 255), outline=(66, 80, 114, 255), width=2)
        mid_y = r2_y + 214

        aoe_layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ad = ImageDraw.Draw(aoe_layer)
        acx, acy = x + card_w // 2, r2_y + 324
        ad.ellipse([acx - 148, acy - 78, acx + 148, acy + 78], fill=(195, 32, 42, 108), outline=(255, 78, 88, 220), width=3)
        ad.ellipse([acx - 102, acy - 52, acx + 102, acy + 52], fill=(225, 42, 52, 72), outline=(255, 132, 120, 150), width=2)
        bg.alpha_composite(aoe_layer)

        draw.line([(x + 14, mid_y), (x + card_w - 14, mid_y)], fill=(52, 60, 82, 200), width=1)
        draw.text((x + 18, r2_y + 12), "어두운 성소 전장 (144px)", fill=(156, 168, 194, 255), font=f_tag)
        draw.text((x + 18, mid_y + 10), "붉은 보스 장판 AoE 위 (144px)", fill=(255, 152, 152, 255), font=f_tag)

        ig_size = 152
        s_small = spr.resize((ig_size, ig_size), resample)
        ty = r2_y + 186
        draw_shadow_ellipse(bg, cx, ty - 2, 34, 11, opacity=150)
        bg.alpha_composite(s_small, (cx - ig_size // 2, ty - int(ig_size * 468 / 512)))

        by = r2_y + 392
        draw_shadow_ellipse(bg, cx, by - 2, 34, 11, opacity=165)
        bg.alpha_composite(s_small, (cx - ig_size // 2, by - int(ig_size * 468 / 512)))

    bg.convert("RGB").save(out_path, quality=95)


def build_html_viewer(manifest: dict, out_path: Path):
    concepts_json = json.dumps(manifest["concepts"], ensure_ascii=False, indent=2)
    html = f"""<!doctype html>
<html lang="ko">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width,initial-scale=1" />
<title>Astella · 이지스(Aegis) 45° 탑다운 순수 2D 화풍 6종 비교</title>
<style>
  :root {{
    --bg: #0d111c;
    --panel: #161d2e;
    --border: #2c3858;
    --gold: #e4be73;
    --mint: #38a888;
    --text: #f2efe7;
    --muted: #98a8c7;
  }}
  * {{ box-sizing: border-box; }}
  body {{
    margin: 0; font-family: 'Malgun Gothic', 'Pretendard', system-ui, sans-serif;
    background: var(--bg); color: var(--text); padding: 24px 28px 48px;
  }}
  header {{ display: flex; flex-wrap: wrap; justify-content: space-between; align-items: flex-end; gap: 16px; margin-bottom: 20px; border-bottom: 1px solid var(--border); padding-bottom: 16px; }}
  h1 {{ margin: 0 0 6px; font-size: 24px; color: var(--gold); }}
  .sub {{ color: var(--muted); font-size: 13px; }}
  .controls {{
    display: flex; flex-wrap: wrap; gap: 10px; align-items: center;
    background: var(--panel); border: 1px solid var(--border); border-radius: 14px;
    padding: 12px 16px; margin-bottom: 20px;
  }}
  .ctrl-group {{ display: flex; align-items: center; gap: 8px; padding-right: 14px; border-right: 1px solid var(--border); }}
  .ctrl-group:last-child {{ border-right: none; padding-right: 0; }}
  .ctrl-label {{ font-size: 12px; color: var(--muted); font-weight: 600; }}
  button {{
    background: #202a42; color: var(--text); border: 1px solid #384972; border-radius: 8px;
    padding: 6px 12px; font-size: 12px; cursor: pointer; transition: .15s;
  }}
  button:hover {{ border-color: var(--gold); }}
  button.active {{ background: var(--gold); color: #151822; border-color: var(--gold); font-weight: 700; }}
  input[type=range] {{ accent-color: var(--gold); cursor: pointer; }}
  .grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(310px, 1fr)); gap: 18px; }}
  .card {{
    background: var(--panel); border: 1px solid var(--border); border-radius: 16px;
    overflow: hidden; display: flex; flex-direction: column;
  }}
  .stage {{
    position: relative; height: 340px; display: flex; align-items: center; justify-content: center;
    overflow: hidden; transition: background .2s;
  }}
  .stage.bg-dark {{
    background:
      linear-gradient(rgba(72,92,138,.12) 1px, transparent 1px) 0 0 / 36px 36px,
      linear-gradient(90deg, rgba(72,92,138,.12) 1px, transparent 1px) 0 0 / 36px 36px,
      radial-gradient(circle at 50% 60%, #26314c, #131826 75%);
  }}
  .stage.bg-aoe {{
    background:
      radial-gradient(ellipse 130px 68px at 50% 64%, rgba(235,44,58,.48), rgba(185,24,36,.30) 58%, rgba(255,95,95,.82) 60%, transparent 63%),
      radial-gradient(circle at 50% 60%, #221a28, #12111b 80%);
  }}
  .stage.bg-stone {{
    background:
      linear-gradient(rgba(120,115,105,.18) 1px, transparent 1px) 0 0 / 36px 36px,
      linear-gradient(90deg, rgba(120,115,105,.18) 1px, transparent 1px) 0 0 / 36px 36px,
      radial-gradient(circle at 50% 60%, #d8d3c6, #b4ad9c 80%);
  }}
  .stage.bg-checker {{
    background-image:
      linear-gradient(45deg, #2b3242 25%, transparent 25%),
      linear-gradient(-45deg, #2b3242 25%, transparent 25%),
      linear-gradient(45deg, transparent 75%, #2b3242 75%),
      linear-gradient(-45deg, transparent 75%, #2b3242 75%);
    background-size: 24px 24px;
    background-position: 0 0, 0 12px, 12px -12px, -12px 0;
    background-color: #1e2330;
  }}
  .sprite-wrap {{ position: relative; display: flex; align-items: center; justify-content: center; }}
  .ground-shadow {{
    position: absolute; bottom: 7.5%; width: 46%; height: 12%; border-radius: 50%;
    background: radial-gradient(ellipse, rgba(6,10,20,.65) 0%, rgba(6,10,20,.3) 55%, transparent 78%);
    pointer-events: none; transition: opacity .15s;
  }}
  .sprite-img {{ display: block; object-fit: contain; position: relative; z-index: 2; user-select: none; }}
  .pixelated {{ image-rendering: pixelated; image-rendering: crisp-edges; }}
  .badges {{ position: absolute; top: 12px; left: 12px; display: flex; gap: 6px; z-index: 3; }}
  .badge {{ background: var(--gold); color: #141720; font-weight: 800; font-size: 13px; padding: 3px 9px; border-radius: 7px; }}
  .pill-new {{ background: var(--mint); color: #fff; font-weight: 700; font-size: 11px; padding: 4px 8px; border-radius: 7px; }}
  .pill-keep {{ background: #465b88; color: #eef2ff; font-weight: 700; font-size: 11px; padding: 4px 8px; border-radius: 7px; }}
  .meta {{ padding: 14px 16px 16px; flex: 1; display: flex; flex-direction: column; gap: 6px; }}
  .title {{ font-size: 16px; font-weight: 700; color: #fff; }}
  .tag {{ font-size: 12px; color: #8ec0ff; font-weight: 600; }}
  .desc {{ font-size: 12.5px; color: var(--muted); line-height: 1.5; }}
  .ref-bar {{
    margin-top: 24px; background: var(--panel); border: 1px solid var(--border); border-radius: 14px;
    padding: 14px 18px; display: flex; align-items: center; gap: 16px; flex-wrap: wrap;
  }}
  .ref-bar img {{ width: 72px; height: 108px; object-fit: cover; border-radius: 8px; border: 1px solid var(--border); }}
</style>
</head>
<body>
<header>
  <div>
    <h1>ASTELLA · 이지스(Aegis) 45° 탑다운 순수 2D 화풍 6종 비교</h1>
    <div class="sub">3D 제외 · 01번 유지 + 신규 순수 2D 5종(02~06) · 45° 하이앵글 탑다운 · 아래(남쪽) 정면 응시(카메라 미주시) · 2.6등신 SD</div>
  </div>
</header>

<div class="controls">
  <div class="ctrl-group">
    <span class="ctrl-label">배경</span>
    <button class="active" data-bg="bg-dark">어두운 성소</button>
    <button data-bg="bg-aoe">붉은 보스 장판(AoE)</button>
    <button data-bg="bg-stone">밝은 석조 바닥</button>
    <button data-bg="bg-checker">투명 체커보드</button>
  </div>
  <div class="ctrl-group">
    <span class="ctrl-label">크기</span>
    <input id="scaleSlider" type="range" min="96" max="340" value="280" step="8" />
    <span id="scaleVal" style="font-size:12px;color:var(--gold);min-width:52px;">280px</span>
    <button id="presetIngame">인게임(128px)</button>
    <button id="presetLarge">확대(312px)</button>
  </div>
  <div class="ctrl-group">
    <label style="font-size:12px;display:flex;align-items:center;gap:6px;cursor:pointer;">
      <input id="shadowToggle" type="checkbox" checked /> 엔진 바닥 그림자 표시
    </label>
  </div>
</div>

<div class="grid" id="grid"></div>

<div class="ref-bar">
  <img src="References/01_aegis_concept.png" alt="이지스 원화" />
  <div>
    <div style="font-weight:700;color:var(--gold);margin-bottom:4px;">기준 원화: 01_수호기사 (이지스 팔라딘)</div>
    <div class="sub">은발 긴 웨이브 · 푸른 눈 · 좌측 네이비/골드 별 리본 · 백금/화이트·네이비·골드 갑옷 · 날개+성광 십자 문장 대방패 · 직검</div>
  </div>
</div>

<script>
const CONCEPTS = {concepts_json};
let currentBg = 'bg-dark';
let currentSize = 280;
let showShadow = true;

const grid = document.getElementById('grid');
function render() {{
  grid.innerHTML = '';
  for (const c of CONCEPTS) {{
    const card = document.createElement('div');
    card.className = 'card';
    card.innerHTML = `
      <div class="stage ${{currentBg}}">
        <div class="badges">
          <span class="badge">${{c.num}}</span>
          <span class="${{c.is_new ? 'pill-new' : 'pill-keep'}}">${{c.is_new ? 'NEW' : '유지'}}</span>
        </div>
        <div class="sprite-wrap" style="width:${{currentSize}}px;height:${{currentSize}}px;">
          <div class="ground-shadow" style="opacity:${{showShadow ? 1 : 0}};"></div>
          <img class="sprite-img ${{c.pixel_mode ? 'pixelated' : ''}}" src="${{c.sprite}}" width="${{currentSize}}" height="${{currentSize}}" alt="${{c.title_ko}}" />
        </div>
      </div>
      <div class="meta">
        <div class="title">${{c.num}}. ${{c.title_ko}}</div>
        <div class="tag">${{c.tag}} · ${{c.title_en}}</div>
        <div class="desc">${{c.summary}}</div>
      </div>
    `;
    grid.appendChild(card);
  }}
}}

document.querySelectorAll('[data-bg]').forEach(btn => {{
  btn.addEventListener('click', () => {{
    document.querySelectorAll('[data-bg]').forEach(b => b.classList.remove('active'));
    btn.classList.add('active');
    currentBg = btn.dataset.bg;
    render();
  }});
}});

const slider = document.getElementById('scaleSlider');
const scaleVal = document.getElementById('scaleVal');
function setSize(v) {{
  currentSize = Number(v);
  slider.value = currentSize;
  scaleVal.textContent = currentSize + 'px';
  render();
}}
slider.addEventListener('input', e => setSize(e.target.value));
document.getElementById('presetIngame').addEventListener('click', () => setSize(128));
document.getElementById('presetLarge').addEventListener('click', () => setSize(312));
document.getElementById('shadowToggle').addEventListener('change', e => {{
  showShadow = e.target.checked;
  render();
}});

render();
</script>
</body>
</html>
"""
    out_path.write_text(html, encoding="utf-8")


def main():
    raw_dir = ROOT / "Raw"
    spr_dir = ROOT / "Sprites"
    raw_dir.mkdir(parents=True, exist_ok=True)
    spr_dir.mkdir(parents=True, exist_ok=True)

    sprites_loaded = []
    manifest_items = []

    for c in CONCEPTS:
        src = c["source"]
        if not src.exists():
            raise FileNotFoundError(f"Missing generated source: {src}")

        raw_out = raw_dir / f"{c['id']}.png"
        img_rgb = Image.open(src).convert("RGB")
        img_rgb.save(raw_out, format="PNG")

        rgba_full = extract_chroma_rgba(img_rgb, pixel_mode=c["pixel_mode"])
        norm = normalize_sprite(rgba_full, canvas_size=512, target_h=424, pivot_y=468, pixel_mode=c["pixel_mode"])

        spr_out = spr_dir / f"{c['id']}.png"
        norm.save(spr_out, format="PNG")

        arr = np.asarray(norm)
        opaque_ratio = float((arr[:, :, 3] > 20).mean())
        edge_green = arr[(arr[:, :, 3] > 20) & (arr[:, :, 3] < 245)]
        max_green_excess = float((edge_green[:, 1].astype(int) - np.maximum(edge_green[:, 0], edge_green[:, 2]).astype(int)).max()) if len(edge_green) > 0 else 0.0

        print(f"[{c['num']}] {c['id']} -> opaque={opaque_ratio:.3f}, max_edge_green_excess={max_green_excess:.1f}")

        sprites_loaded.append((c, norm))
        manifest_items.append({
            "id": c["id"],
            "num": c["num"],
            "title_ko": c["title_ko"],
            "title_en": c["title_en"],
            "tag": c["tag"],
            "summary": c["summary"],
            "pixel_mode": c["pixel_mode"],
            "is_new": c["is_new"],
            "raw": f"Raw/{c['id']}.png",
            "sprite": f"Sprites/{c['id']}.png",
            "sizePx": [512, 512],
            "pivotTopLeftPx": [256, 468],
            "pivotUnityNormalized": [0.5, round((512 - 468) / 512, 6)],
            "sha256": sha256_file(spr_out),
            "opaqueRatio": round(opaque_ratio, 4),
            "maxEdgeGreenExcess": round(max_green_excess, 1),
        })

    sheet_out = ROOT / "Preview-Aegis-6Styles-Pure2D-Sheet.png"
    build_comparison_sheet(sprites_loaded, sheet_out)

    manifest = {
        "schemaVersion": 2,
        "character": {
            "id": "job.aegis-paladin",
            "name": "이지스 (01_수호기사)",
            "reference": "References/01_aegis_concept.png",
        },
        "cameraSpec": {
            "pitchDegrees": 45,
            "facing": "south (down)",
            "gazeRule": "Head level with ground plane; eyes looking straight forward/down along ground (zero eye contact with elevated camera)",
            "proportions": "2.6 heads tall compact SD",
            "styleConstraint": "Pure 2D styles only (all 3D/pre-rendered concepts excluded)",
        },
        "unityImportGuidance": {
            "canvasSizePx": [512, 512],
            "pivotUnityNormalized": [0.5, 0.085938],
            "pixelsPerUnitRecommended": 192,
            "filterMode": "Point for 02_classic_16bit_pixel; Bilinear for 01/03/04/05/06",
            "groundShadow": "Excluded from sprite RGBA; rendered separately by engine",
        },
        "concepts": manifest_items,
    }
    (ROOT / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    build_html_viewer(manifest, ROOT / "index.html")
    print("Done! Sheet:", sheet_out)


if __name__ == "__main__":
    main()
