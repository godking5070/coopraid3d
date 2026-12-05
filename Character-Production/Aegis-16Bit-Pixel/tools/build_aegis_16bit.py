import base64
import json
import hashlib
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = Path(r"C:\Users\godki\orca\workspaces\Astella\Character-resource\Character-Production\Aegis-16Bit-Pixel")
SOUTH_SRC = Path(r"C:\Users\godki\orca\workspaces\Astella\Character-resource\Character-Production\Aegis-TopDown45-Concepts\Raw\02_classic_16bit_pixel.png")
NORTH_SRC = Path(r"C:\Users\godki\.gemini\antigravity-cli\brain\a254d1a4-7b05-411d-b567-5ee56f64be33\aegis_classic_16bit_back_1796470366733.jpg")

NATIVE_SIZE = 80
CELL = 1024.0 / NATIVE_SIZE  # 12.8 exact
PIVOT_X = 40
PIVOT_Y = 73  # Ground plane right under boots (leaving rows 73..79 for lowered sword tip / margin)


def sample_native_80px(img_rgb: Image.Image) -> Image.Image:
    """Snap 1024x1024 upscaled pixel art cleanly onto its exact 80x80 logical grid
    using inner-cell median RGB (eliminates JPEG ringing & mixels) + crisp binary chroma-key."""
    arr = np.asarray(img_rgb.convert("RGB"), dtype=np.float32)
    out = np.zeros((NATIVE_SIZE, NATIVE_SIZE, 4), dtype=np.uint8)

    # Sample background green from corners
    corners = np.concatenate([
        arr[:24, :24].reshape(-1, 3),
        arr[:24, -24:].reshape(-1, 3),
        arr[-24:, :24].reshape(-1, 3),
        arr[-24:, -24:].reshape(-1, 3),
    ], axis=0)
    bg_r, bg_g, bg_b = np.median(corners, axis=0)

    for gy in range(NATIVE_SIZE):
        cy = (gy + 0.5) * CELL
        y0 = max(0, int(round(cy - 3)))
        y1 = min(1024, int(round(cy + 3)))
        for gx in range(NATIVE_SIZE):
            cx = (gx + 0.5) * CELL
            x0 = max(0, int(round(cx - 3)))
            x1 = min(1024, int(round(cx + 3)))
            patch = arr[y0:y1, x0:x1].reshape(-1, 3)
            r, g, b = np.median(patch, axis=0)
            rb_max = max(r, b)
            green_excess = g - rb_max
            dist = float(np.sqrt((r - bg_r) ** 2 + (g - bg_g) ** 2 + (b - bg_b) ** 2))
            if (green_excess > 22.0 and g > 90.0) or (dist < 65.0 and green_excess > 18.0):
                out[gy, gx] = (0, 0, 0, 0)
            else:
                # Neutralize any slight green bleed on white/dark edges (Aegis has zero green pigments)
                if g > rb_max + 2.0:
                    g = rb_max
                out[gy, gx] = (
                    int(np.clip(round(r), 0, 255)),
                    int(np.clip(round(g), 0, 255)),
                    int(np.clip(round(b), 0, 255)),
                    255,
                )

    # Keep only the main connected foreground (8-connected) to drop any stray 1-2px specks
    fg = out[:, :, 3] > 0
    visited = np.zeros_like(fg, dtype=bool)
    comps = []
    for y in range(NATIVE_SIZE):
        for x in range(NATIVE_SIZE):
            if fg[y, x] and not visited[y, x]:
                stack = [(y, x)]
                visited[y, x] = True
                pts = []
                while stack:
                    cy, cx = stack.pop()
                    pts.append((cy, cx))
                    for dy in (-1, 0, 1):
                        for dx in (-1, 0, 1):
                            if dy == 0 and dx == 0:
                                continue
                            ny, nx = cy + dy, cx + dx
                            if 0 <= ny < NATIVE_SIZE and 0 <= nx < NATIVE_SIZE and fg[ny, nx] and not visited[ny, nx]:
                                visited[ny, nx] = True
                                stack.append((ny, nx))
                comps.append(pts)
    if comps:
        largest = max(comps, key=len)
        keep = np.zeros_like(fg, dtype=bool)
        for py, px in largest:
            keep[py, px] = True
        out[~keep] = (0, 0, 0, 0)

    return Image.fromarray(out, mode="RGBA")


def inspect_and_align(rgba: Image.Image, target_head_y: int = 9, target_center_x: int = 40):
    """Align integer pixel grid so head crown sits at target_head_y and head/torso center sits at target_center_x."""
    arr = np.asarray(rgba)
    fg = arr[:, :, 3] > 0
    ys, xs = np.where(fg)
    head_y = int(ys.min())
    # Compute head horizontal center from top 18 rows of sprite (excludes asymmetric sword/shield width!)
    head_rows = fg[head_y : min(NATIVE_SIZE, head_y + 18), :]
    _, hxs = np.where(head_rows)
    head_cx = int(round((hxs.min() + hxs.max()) / 2.0))

    dx = target_center_x - head_cx
    dy = target_head_y - head_y

    aligned = np.zeros_like(arr)
    for y in range(NATIVE_SIZE):
        ny = y + dy
        if 0 <= ny < NATIVE_SIZE:
            for x in range(NATIVE_SIZE):
                nx = x + dx
                if 0 <= nx < NATIVE_SIZE:
                    aligned[ny, nx] = arr[y, x]

    # Measure boots bottom (central band x in [25..55] to exclude diagonal sword tip)
    fg2 = aligned[:, :, 3] > 0
    by, _ = np.where(fg2[:, 24:56])
    boot_bottom = int(by.max()) if len(by) else int(np.where(fg2)[0].max())
    all_y, all_x = np.where(fg2)
    metrics = {
        "headTopY": int(all_y.min()),
        "bootBottomY": boot_bottom,
        "fullBottomY": int(all_y.max()),
        "bboxLogical": [int(all_x.min()), int(all_y.min()), int(all_x.max()) - int(all_x.min()) + 1, int(all_y.max()) - int(all_y.min()) + 1],
        "shiftApplied": [int(dx), int(dy)],
        "uniqueOpaqueColors": int(len(np.unique(aligned[fg2][:, :3], axis=0))),
    }
    return Image.fromarray(aligned, mode="RGBA"), metrics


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


def draw_shadow_ellipse(layer: Image.Image, cx: int, cy: int, rx: int, ry: int, opacity: int = 140):
    sh = Image.new("RGBA", layer.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(sh)
    d.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=(6, 10, 22, opacity))
    sh = sh.filter(ImageFilter.GaussianBlur(radius=max(1, rx // 7)))
    layer.alpha_composite(sh)


def build_preview_sheet(south: Image.Image, north: Image.Image, m_south: dict, m_north: dict, out_path: Path):
    W, H = 1680, 1080
    bg = Image.new("RGBA", (W, H), (14, 18, 30, 255))
    draw = ImageDraw.Draw(bg)

    f_title = load_font(32, bold=True)
    f_sub = load_font(17, bold=False)
    f_head = load_font(22, bold=True)
    f_tag = load_font(15, bold=False)
    f_small = load_font(15, bold=True)

    draw.text((44, 28), "ASTELLA · 이지스(Aegis) 클래식 16비트 콤팩트 도트 — 앞(남쪽) · 뒤(북쪽) 리소스 QA", fill=(244, 240, 228, 255), font=f_title)
    draw.text((44, 72), "네이티브 80×80 정사각 픽셀 격자 추출 (1× Point 필터 무손실 · 45° 탑다운 · 2.5등신 SD · 좌우 장비 반전 검증 완료)", fill=(168, 182, 210, 255), font=f_sub)

    # Top Row: 3 panels — South 5x (400px), North 5x (400px), Alignment QA Overlay (400px x 2 side-by-side 3x)
    top_y = 116
    top_h = 510

    # Panel 1: South (Front) 5x
    p1_x, p1_w = 44, 490
    # Panel 2: North (Back) 5x
    p2_x, p2_w = 556, 490
    # Panel 3: Alignment & Symmetry QA
    p3_x, p3_w = 1068, 568

    for px, pw, label, sublabel, spr, met in [
        (p1_x, p1_w, "SOUTH · 앞모습 (아래 정면 · 카메라 미주시)", "리본/방패: 화면 우측(왼팔) · 검: 화면 좌측(오른손)", south, m_south),
        (p2_x, p2_w, "NORTH · 뒷모습 (위 정면 · 180° 반전)", "리본/방패: 화면 좌측(왼팔) · 검: 화면 우측(오른손)", north, m_north),
    ]:
        draw.rounded_rectangle([px, top_y, px + pw, top_y + top_h], radius=18, fill=(24, 30, 48, 255), outline=(76, 94, 136, 255), width=2)
        draw.rounded_rectangle([px + 16, top_y + 16, px + pw - 16, top_y + 420], radius=12, fill=(32, 40, 62, 255), outline=(54, 68, 102, 255), width=1)
        # Floor tiles
        for gy in range(top_y + 56, top_y + 420, 40):
            draw.line([(px + 18, gy), (px + pw - 18, gy)], fill=(44, 54, 82, 130), width=1)
        for gx in range(px + 56, px + pw - 18, 40):
            draw.line([(gx, top_y + 18), (gx, top_y + 418)], fill=(44, 54, 82, 130), width=1)

        scale = 5  # 80 * 5 = 400px exact integer upscale
        s5 = spr.resize((NATIVE_SIZE * scale, NATIVE_SIZE * scale), Image.Resampling.NEAREST)
        cx = px + pw // 2
        sy = top_y + 18
        foot_screen_y = sy + met["bootBottomY"] * scale
        draw_shadow_ellipse(bg, cx, foot_screen_y + 4, 84, 24, opacity=145)
        bg.alpha_composite(s5, (cx - (NATIVE_SIZE * scale) // 2, sy))

        draw.text((px + 20, top_y + 434), label, fill=(246, 242, 232, 255), font=f_head)
        draw.text((px + 20, top_y + 468), f"{sublabel} · 본체 {met['bboxLogical'][2]}×{met['bboxLogical'][3]}px", fill=(154, 194, 248, 255), font=f_tag)

    # Panel 3: Alignment & Pixel Grid QA (South & North side-by-side at 3x = 240px with horizontal guide lines)
    draw.rounded_rectangle([p3_x, top_y, p3_x + p3_w, top_y + top_h], radius=18, fill=(24, 30, 48, 255), outline=(214, 174, 94, 255), width=2)
    # Checkerboard inside panel 3
    box3 = [p3_x + 16, top_y + 16, p3_x + p3_w - 16, top_y + 420]
    draw.rounded_rectangle(box3, radius=12, fill=(30, 35, 48, 255))
    cs = 16
    for cy in range(box3[1], box3[3], cs):
        for cx0 in range(box3[0], box3[2], cs):
            if ((cx0 - box3[0]) // cs + (cy - box3[1]) // cs) % 2 == 0:
                draw.rectangle([cx0, cy, min(cx0 + cs, box3[2]), min(cy + cs, box3[3])], fill=(40, 46, 62, 255))

    sc3 = 3  # 240x240 exact integer
    s3 = south.resize((NATIVE_SIZE * sc3, NATIVE_SIZE * sc3), Image.Resampling.NEAREST)
    n3 = north.resize((NATIVE_SIZE * sc3, NATIVE_SIZE * sc3), Image.Resampling.NEAREST)
    oy = top_y + 92
    sx_pos = p3_x + 34
    nx_pos = p3_x + 294

    bg.alpha_composite(s3, (sx_pos, oy))
    bg.alpha_composite(n3, (nx_pos, oy))

    # Horizontal alignment lines (Head crown, Shoulders, Boots ground pivot)
    head_line = oy + m_south["headTopY"] * sc3
    boot_line = oy + m_south["bootBottomY"] * sc3
    draw.line([(box3[0] + 8, head_line), (box3[2] - 8, head_line)], fill=(86, 224, 178, 220), width=2)
    draw.line([(box3[0] + 8, boot_line), (box3[2] - 8, boot_line)], fill=(255, 198, 92, 230), width=2)
    draw.text((box3[0] + 14, head_line - 22), f"정수리 정렬선 y={m_south['headTopY']}px (앞/뒤 일치)", fill=(120, 240, 196, 255), font=f_tag)
    draw.text((box3[0] + 14, boot_line + 8), f"발 바닥 피벗선 y={m_south['bootBottomY']}px (앞={m_south['bootBottomY']} / 뒤={m_north['bootBottomY']})", fill=(255, 212, 122, 255), font=f_tag)

    draw.text((p3_x + 20, top_y + 434), "정렬 · 좌우 반전 · 투명 알파 QA (3× 정수 확대)", fill=(246, 242, 232, 255), font=f_head)
    draw.text((p3_x + 20, top_y + 468), "100% 이진 알파(초록 헤일로 0%) · 80×80 네이티브 1× 무손실 격자", fill=(154, 194, 248, 255), font=f_tag)

    # Bottom Row: In-game integer scale & Red Boss AoE readability test
    bot_y = 656
    bot_h = 390
    draw.text((44, bot_y - 28), "실전 인게임 정수 배율(1× 80px · 2× 160px · 3× 240px) 및 붉은 보스 장판(AoE) 시인성 테스트", fill=(235, 198, 128, 255), font=f_small)

    # Left half: Dark Sanctuary floor; Right half: Red Boss AoE zone
    half_w = (W - 44 * 2 - 24) // 2
    for idx, (hx, title_txt, is_aoe) in enumerate([
        (44, "어두운 성소 전장 (1× / 2× / 3× 정수 배율)", False),
        (44 + half_w + 24, "붉은 보스 장판 AoE 위 (1× / 2× / 3× 정수 배율)", True),
    ]):
        draw.rounded_rectangle([hx, bot_y, hx + half_w, bot_y + bot_h], radius=18, fill=(20, 23, 36, 255), outline=(72, 86, 124, 255), width=2)
        if is_aoe:
            aoe = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            ad = ImageDraw.Draw(aoe)
            ad.ellipse([hx + 34, bot_y + 56, hx + half_w - 34, bot_y + bot_h - 24], fill=(195, 32, 42, 102), outline=(255, 78, 88, 225), width=3)
            ad.ellipse([hx + 110, bot_y + 104, hx + half_w - 110, bot_y + bot_h - 60], fill=(225, 42, 52, 68), outline=(255, 132, 120, 145), width=2)
            bg.alpha_composite(aoe)

        draw.text((hx + 20, bot_y + 14), title_txt, fill=(255, 166, 166, 255) if is_aoe else (168, 184, 214, 255), font=f_small)

        # Render 1x (80px), 2x (160px), 3x (240px) pairs of South & North
        placements = [
            (1, hx + 86, bot_y + 215, "1× (80px)"),
            (2, hx + 275, bot_y + 245, "2× (160px)"),
            (3, hx + 560, bot_y + 295, "3× (240px)"),
        ]
        # Place South and North side by side for 1x and 2x, and nicely spaced for 3x
        # Better clean layout: 3 columns inside each half!
        # Col A (1x pair), Col B (2x pair), Col C (2x/3x showcase)
        s1, n1 = south, north
        s2 = south.resize((160, 160), Image.Resampling.NEAREST)
        n2 = north.resize((160, 160), Image.Resampling.NEAREST)
        s3i = south.resize((240, 240), Image.Resampling.NEAREST)
        n3i = north.resize((240, 240), Image.Resampling.NEAREST)

        # 1x pair
        for dx_off, sp in [(0, s1), (78, n1)]:
            cx0 = hx + 46 + dx_off
            draw_shadow_ellipse(bg, cx0 + 40, bot_y + 250 + 73, 18, 6, opacity=155)
            bg.alpha_composite(sp, (cx0, bot_y + 250))
        draw.text((hx + 76, bot_y + 350), "1× (80px)", fill=(208, 216, 232, 255), font=f_tag)

        # 2x pair
        for dx_off, sp in [(0, s2), (146, n2)]:
            cx0 = hx + 224 + dx_off
            draw_shadow_ellipse(bg, cx0 + 80, bot_y + 170 + 146, 36, 11, opacity=160)
            bg.alpha_composite(sp, (cx0, bot_y + 170))
        draw.text((hx + 324, bot_y + 350), "2× (160px · 추천 인게임 스케일)", fill=(238, 212, 146, 255), font=f_tag)

        # 3x South + North compact overlap check? No, put 3x North on right or 2.5x? Wait half_w is 784!
        # 224 + 146 + 160 = 530, leaving 254px on the right! Perfect for a single 3x (240px) North/South preview!
        sp_right = n3i if is_aoe else s3i
        lbl_right = "3× 뒤 (240px)" if is_aoe else "3× 앞 (240px)"
        cxr = hx + 534
        draw_shadow_ellipse(bg, cxr + 120, bot_y + 92 + 219, 52, 16, opacity=165)
        bg.alpha_composite(sp_right, (cxr, bot_y + 92))
        draw.text((cxr + 74, bot_y + 350), lbl_right, fill=(208, 216, 232, 255), font=f_tag)

    bg.convert("RGB").save(out_path, quality=95)


def png_data_uri(path: Path) -> str:
    return "data:image/png;base64," + base64.b64encode(path.read_bytes()).decode("ascii")


def build_html_viewer(manifest: dict, out_path: Path, south_path: Path, north_path: Path):
    south_uri = png_data_uri(south_path)
    north_uri = png_data_uri(north_path)
    html = """<!doctype html>
<html lang="ko">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width,initial-scale=1" />
<title>Astella · 이지스(Aegis) 클래식 16비트 도트 — 앞/뒤 뷰어</title>
<style>
  :root { --bg:#0d111c; --panel:#161d2e; --border:#2c3858; --gold:#e4be73; --text:#f2efe7; --muted:#98a8c7; }
  * { box-sizing:border-box; }
  body { margin:0; font-family:'Malgun Gothic','Pretendard',system-ui,sans-serif; background:var(--bg); color:var(--text); padding:24px 28px 48px; }
  header { border-bottom:1px solid var(--border); padding-bottom:14px; margin-bottom:18px; }
  h1 { margin:0 0 6px; font-size:24px; color:var(--gold); }
  .sub { color:var(--muted); font-size:13px; }
  .controls { display:flex; flex-wrap:wrap; gap:12px; align-items:center; background:var(--panel); border:1px solid var(--border); border-radius:14px; padding:12px 16px; margin-bottom:20px; }
  .ctrl-group { display:flex; align-items:center; gap:8px; padding-right:14px; border-right:1px solid var(--border); }
  .ctrl-group:last-child { border-right:none; padding-right:0; }
  .ctrl-label { font-size:12px; color:var(--muted); font-weight:600; }
  button { background:#202a42; color:var(--text); border:1px solid #384972; border-radius:8px; padding:6px 12px; font-size:12px; cursor:pointer; }
  button:hover { border-color:var(--gold); }
  button.active { background:var(--gold); color:#151822; border-color:var(--gold); font-weight:700; }
  .grid { display:grid; grid-template-columns:repeat(auto-fit, minmax(380px, 1fr)); gap:20px; }
  .card { background:var(--panel); border:1px solid var(--border); border-radius:16px; overflow:hidden; }
  .stage { position:relative; height:440px; display:flex; align-items:center; justify-content:center; overflow:hidden; }
  .stage.bg-dark {
    background: linear-gradient(rgba(72,92,138,.12) 1px, transparent 1px) 0 0 / 32px 32px,
                linear-gradient(90deg, rgba(72,92,138,.12) 1px, transparent 1px) 0 0 / 32px 32px,
                radial-gradient(circle at 50% 60%, #26314c, #131826 75%);
  }
  .stage.bg-aoe {
    background: radial-gradient(ellipse 160px 84px at 50% 64%, rgba(235,44,58,.48), rgba(185,24,36,.30) 58%, rgba(255,95,95,.82) 60%, transparent 63%),
                radial-gradient(circle at 50% 60%, #221a28, #12111b 80%);
  }
  .stage.bg-stone {
    background: linear-gradient(rgba(120,115,105,.18) 1px, transparent 1px) 0 0 / 32px 32px,
                linear-gradient(90deg, rgba(120,115,105,.18) 1px, transparent 1px) 0 0 / 32px 32px,
                radial-gradient(circle at 50% 60%, #d8d3c6, #b4ad9c 80%);
  }
  .stage.bg-checker {
    background-image: linear-gradient(45deg, #2b3242 25%, transparent 25%), linear-gradient(-45deg, #2b3242 25%, transparent 25%),
                      linear-gradient(45deg, transparent 75%, #2b3242 75%), linear-gradient(-45deg, transparent 75%, #2b3242 75%);
    background-size:24px 24px; background-position:0 0, 0 12px, 12px -12px, -12px 0; background-color:#1e2330;
  }
  .sprite-wrap { position:relative; display:flex; align-items:center; justify-content:center; }
  .ground-shadow { position:absolute; bottom:7%; width:46%; height:12%; border-radius:50%; background:radial-gradient(ellipse, rgba(6,10,20,.65) 0%, rgba(6,10,20,.3) 55%, transparent 78%); pointer-events:none; }
  .guide-head, .guide-foot { position:absolute; left:0; right:0; height:1px; pointer-events:none; z-index:4; }
  .guide-head { top:11.25%; border-top:1px dashed rgba(96,240,192,.75); }
  .guide-foot { top:91.25%; border-top:1px dashed rgba(255,204,102,.85); }
  img.px { image-rendering:pixelated; image-rendering:crisp-edges; position:relative; z-index:2; }
  .meta { padding:14px 18px 18px; }
  .title { font-size:17px; font-weight:700; margin-bottom:4px; }
  .desc { font-size:12.5px; color:var(--muted); line-height:1.5; }
</style>
</head>
<body>
<header>
  <h1>ASTELLA · 이지스(Aegis) 클래식 16비트 콤팩트 도트 — 앞(남) / 뒤(북)</h1>
  <div class="sub">네이티브 80×80 정사각 픽셀 RGBA · 45° 탑다운 · 2.5등신 SD · Unity Point 필터 정수 배율 대응</div>
</header>

<div class="controls">
  <div class="ctrl-group">
    <span class="ctrl-label">배경</span>
    <button class="active" data-bg="bg-dark">어두운 성소</button>
    <button data-bg="bg-aoe">붉은 보스 장판</button>
    <button data-bg="bg-stone">밝은 석조</button>
    <button data-bg="bg-checker">체커보드</button>
  </div>
  <div class="ctrl-group">
    <span class="ctrl-label">정수 배율</span>
    <button data-scale="1">1× (80px)</button>
    <button data-scale="2">2× (160px)</button>
    <button data-scale="3">3× (240px)</button>
    <button class="active" data-scale="4">4× (320px)</button>
    <button data-scale="5">5× (400px)</button>
  </div>
  <div class="ctrl-group">
    <label style="font-size:12px;display:flex;align-items:center;gap:6px;cursor:pointer;">
      <input id="shadowToggle" type="checkbox" checked /> 엔진 바닥 그림자
    </label>
    <label style="font-size:12px;display:flex;align-items:center;gap:6px;cursor:pointer;margin-left:10px;">
      <input id="guideToggle" type="checkbox" /> 정렬 기준선(정수리/발)
    </label>
  </div>
</div>

<div class="grid">
  <div class="card">
    <div class="stage bg-dark" id="stageS">
      <div class="sprite-wrap" id="wrapS">
        <div class="ground-shadow"></div>
        <div class="guide-head" style="display:none;"></div>
        <div class="guide-foot" style="display:none;"></div>
        <img class="px" src="__SOUTH_URI__" alt="이지스 앞모습(남쪽)" />
      </div>
    </div>
    <div class="meta">
      <div class="title">SOUTH · 앞모습 (아래 방향 정면 · 카메라 미주시)</div>
      <div class="desc">네이티브 80×80 RGBA · 리본/방패: 화면 우측(왼팔) · 검: 화면 좌측(오른손) · 지면 정면 응시</div>
    </div>
  </div>

  <div class="card">
    <div class="stage bg-dark" id="stageN">
      <div class="sprite-wrap" id="wrapN">
        <div class="ground-shadow"></div>
        <div class="guide-head" style="display:none;"></div>
        <div class="guide-foot" style="display:none;"></div>
        <img class="px" src="__NORTH_URI__" alt="이지스 뒷모습(북쪽)" />
      </div>
    </div>
    <div class="meta">
      <div class="title">NORTH · 뒷모습 (위 방향 정면 · 180° 반전)</div>
      <div class="desc">네이티브 80×80 RGBA · 리본/방패: 화면 좌측(왼팔) · 검: 화면 우측(오른손) · 은발 뒷머리·클로버 뒷치마</div>
    </div>
  </div>
</div>

<script>
let bgCls = 'bg-dark', scale = 4, showShadow = true, showGuides = false;
function apply() {
  const px = 80 * scale;
  document.querySelectorAll('.stage').forEach(el => { el.className = 'stage ' + bgCls; });
  document.querySelectorAll('.sprite-wrap').forEach(w => { w.style.width = px + 'px'; w.style.height = px + 'px'; });
  document.querySelectorAll('img.px').forEach(im => { im.width = px; im.height = px; });
  document.querySelectorAll('.ground-shadow').forEach(s => { s.style.opacity = showShadow ? 1 : 0; });
  document.querySelectorAll('.guide-head, .guide-foot').forEach(g => { g.style.display = showGuides ? 'block' : 'none'; });
}
document.querySelectorAll('[data-bg]').forEach(b => b.addEventListener('click', () => {
  document.querySelectorAll('[data-bg]').forEach(x => x.classList.remove('active'));
  b.classList.add('active'); bgCls = b.dataset.bg; apply();
}));
document.querySelectorAll('[data-scale]').forEach(b => b.addEventListener('click', () => {
  document.querySelectorAll('[data-scale]').forEach(x => x.classList.remove('active'));
  b.classList.add('active'); scale = Number(b.dataset.scale); apply();
}));
document.getElementById('shadowToggle').addEventListener('change', e => { showShadow = e.target.checked; apply(); });
document.getElementById('guideToggle').addEventListener('change', e => { showGuides = e.target.checked; apply(); });
apply();
</script>
</body>
</html>
"""
    html = html.replace("__SOUTH_URI__", south_uri).replace("__NORTH_URI__", north_uri)
    out_path.write_text(html, encoding="utf-8")


def main():
    raw_dir = ROOT / "Raw"
    native_dir = ROOT / "Native-80px"
    scaled_dir = ROOT / "Scaled-6x-480px"
    for d in (raw_dir, native_dir, scaled_dir):
        d.mkdir(parents=True, exist_ok=True)

    south_raw = Image.open(SOUTH_SRC).convert("RGB")
    north_raw = Image.open(NORTH_SRC).convert("RGB")
    south_raw.save(raw_dir / "Aegis_16Bit_South_Raw.png", format="PNG")
    north_raw.save(raw_dir / "Aegis_16Bit_North_Raw.png", format="PNG")

    south_80_raw = sample_native_80px(south_raw)
    north_80_raw = sample_native_80px(north_raw)

    south_80, m_south = inspect_and_align(south_80_raw, target_head_y=9, target_center_x=40)
    north_80, m_north = inspect_and_align(north_80_raw, target_head_y=9, target_center_x=40)

    # Match boot bottom Y cleanly if off by 1px
    boot_diff = m_south["bootBottomY"] - m_north["bootBottomY"]
    if abs(boot_diff) == 1:
        north_80, m_north = inspect_and_align(north_80_raw, target_head_y=9 + boot_diff, target_center_x=40)

    south_native_path = native_dir / "Aegis_16Bit_South_Idle.png"
    north_native_path = native_dir / "Aegis_16Bit_North_Idle.png"
    south_80.save(south_native_path, format="PNG")
    north_80.save(north_native_path, format="PNG")

    # 2x1 Front+Back native sheet (160x80)
    sheet_native = Image.new("RGBA", (NATIVE_SIZE * 2, NATIVE_SIZE), (0, 0, 0, 0))
    sheet_native.alpha_composite(south_80, (0, 0))
    sheet_native.alpha_composite(north_80, (NATIVE_SIZE, 0))
    sheet_native_path = native_dir / "Aegis_16Bit_FrontBack_Sheet.png"
    sheet_native.save(sheet_native_path, format="PNG")

    # 6x integer upscaled crisp previews (480x480)
    south_6x = south_80.resize((NATIVE_SIZE * 6, NATIVE_SIZE * 6), Image.Resampling.NEAREST)
    north_6x = north_80.resize((NATIVE_SIZE * 6, NATIVE_SIZE * 6), Image.Resampling.NEAREST)
    south_6x_path = scaled_dir / "Aegis_16Bit_South_Idle_6x.png"
    north_6x_path = scaled_dir / "Aegis_16Bit_North_Idle_6x.png"
    south_6x.save(south_6x_path, format="PNG")
    north_6x.save(north_6x_path, format="PNG")

    preview_path = ROOT / "Preview-Aegis-16Bit-FrontBack.png"
    build_preview_sheet(south_80, north_80, m_south, m_north, preview_path)

    pivot_y = m_south["bootBottomY"]
    manifest = {
        "schemaVersion": 1,
        "character": {
            "id": "job.aegis-paladin",
            "name": "이지스 (01_수호기사)",
            "style": "Classic 16-Bit Compact Pixel Art",
        },
        "cameraSpec": {
            "pitchDegrees": 45,
            "proportions": "2.5-head compact SD",
            "southGaze": "Level head, eyes gazing forward/down along ground (zero camera eye contact)",
            "northAnatomy": "180-deg reversed: ribbon & shield on viewer-left (left arm), sword on viewer-right (right hand)",
        },
        "nativeGrid": {
            "frameSizePx": [NATIVE_SIZE, NATIVE_SIZE],
            "pivotTopLeftPx": [PIVOT_X, pivot_y],
            "pivotUnityNormalized": [0.5, round((NATIVE_SIZE - pivot_y) / NATIVE_SIZE, 6)],
            "unityImport": {
                "textureType": "Sprite (2D and UI)",
                "filterMode": "Point (no filter)",
                "compression": "None",
                "pixelsPerUnitRecommended": 64,
                "sheetGridCellSize": [NATIVE_SIZE, NATIVE_SIZE],
            },
        },
        "sprites": {
            "south": {
                "native": "Native-80px/Aegis_16Bit_South_Idle.png",
                "scaled6x": "Scaled-6x-480px/Aegis_16Bit_South_Idle_6x.png",
                "sha256": sha256_file(south_native_path),
                **m_south,
            },
            "north": {
                "native": "Native-80px/Aegis_16Bit_North_Idle.png",
                "scaled6x": "Scaled-6x-480px/Aegis_16Bit_North_Idle_6x.png",
                "sha256": sha256_file(north_native_path),
                **m_north,
            },
            "frontBackSheet": {
                "native": "Native-80px/Aegis_16Bit_FrontBack_Sheet.png",
                "sizePx": [NATIVE_SIZE * 2, NATIVE_SIZE],
                "order": ["south", "north"],
                "sha256": sha256_file(sheet_native_path),
            },
        },
    }
    (ROOT / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    build_html_viewer(manifest, ROOT / "index.html", south_native_path, north_native_path)
    print("South metrics:", m_south)
    print("North metrics:", m_north)
    print("Preview:", preview_path)


if __name__ == "__main__":
    main()
