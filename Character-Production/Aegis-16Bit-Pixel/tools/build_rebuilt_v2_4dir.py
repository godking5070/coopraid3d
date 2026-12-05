import base64
import json
import hashlib
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = Path(r"C:\Users\godki\orca\workspaces\Astella\Character-resource\Character-Production\Aegis-16Bit-Pixel")
V1_DIR = ROOT / "Approved-4Dir" / "Native-80px"
OUT_DIR = ROOT / "Rebuilt-v2-4Dir"
ARTIFACT_DIR = Path(r"C:\Users\godki\.gemini\antigravity-cli\brain\a254d1a4-7b05-411d-b567-5ee56f64be33")

NATIVE_SIZE = 80
CELL = 1024.0 / NATIVE_SIZE  # 12.8 exact

V2_SOURCES = {
    "south": ARTIFACT_DIR / "aegis_16bit_south_v2_matched_final_1796483109919.jpg",
    "east": ARTIFACT_DIR / "aegis_16bit_east_v2_clean_1796482792051.jpg",
    "north": ARTIFACT_DIR / "aegis_16bit_north_v2_1796482541988.jpg",
}


def sample_native_80px(img_rgb: Image.Image) -> Image.Image:
    arr = np.asarray(img_rgb.convert("RGB"), dtype=np.float32)
    out = np.zeros((NATIVE_SIZE, NATIVE_SIZE, 4), dtype=np.uint8)

    corners = np.concatenate([
        arr[:24, :24].reshape(-1, 3),
        arr[:24, -24:].reshape(-1, 3),
        arr[-24:, :24].reshape(-1, 3),
        arr[-24:, -24:].reshape(-1, 3),
    ], axis=0)
    bg_r, bg_g, bg_b = np.median(corners, axis=0)

    for gy in range(NATIVE_SIZE):
        cy = (gy + 0.5) * CELL
        y0, y1 = max(0, int(round(cy - 3))), min(1024, int(round(cy + 3)))
        for gx in range(NATIVE_SIZE):
            cx = (gx + 0.5) * CELL
            x0, x1 = max(0, int(round(cx - 3))), min(1024, int(round(cx + 3)))
            patch = arr[y0:y1, x0:x1].reshape(-1, 3)
            r, g, b = np.median(patch, axis=0)
            rb_max = max(r, b)
            green_excess = g - rb_max
            dist = float(np.sqrt((r - bg_r) ** 2 + (g - bg_g) ** 2 + (b - bg_b) ** 2))
            if (green_excess > 22.0 and g > 90.0) or (dist < 65.0 and green_excess > 18.0):
                out[gy, gx] = (0, 0, 0, 0)
            else:
                if g > rb_max + 2.0:
                    g = rb_max
                out[gy, gx] = (
                    int(np.clip(round(r), 0, 255)),
                    int(np.clip(round(g), 0, 255)),
                    int(np.clip(round(b), 0, 255)),
                    255,
                )

    # Keep only largest connected foreground component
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


def measure_sprite(img: Image.Image) -> dict:
    arr = np.asarray(img)
    fg = arr[:, :, 3] > 0
    r, g, b = arr[:, :, 0].astype(int), arr[:, :, 1].astype(int), arr[:, :, 2].astype(int)
    hair = fg & (np.minimum(np.minimum(r, g), b) > 155)
    hy, _ = np.where(hair & (np.arange(NATIVE_SIZE)[:, None] < 30))
    htop = int(hy.min())
    _, dome_x = np.where(hair[htop : htop + 6, :])
    by, _ = np.where(fg[:, 20:60])
    boot_y = int(by.max())
    _, bx = np.where(fg[max(0, boot_y - 3) : boot_y + 1, 20:60])
    bx = bx + 20

    def span(row):
        c = np.where(fg[row, :])[0]
        return int(c.max() - c.min() + 1) if len(c) else 0

    return {
        "hairTopY": htop,
        "bootBottomY": boot_y,
        "domeMidX": round(float(dome_x.min() + dome_x.max()) / 2.0, 1),
        "bootMidX": round(float(bx.min() + bx.max()) / 2.0, 1),
        "w20": span(20),
        "w28": span(28),
        "w40": span(40),
        "w56": span(56),
    }


def align_by_axis(img: Image.Image, target_x: float = 39.5, target_boot_y: int = 74, use_boot_avg: bool = False) -> Image.Image:
    m = measure_sprite(img)
    cur_x = (m["domeMidX"] + m["bootMidX"]) / 2.0 if use_boot_avg else m["domeMidX"]
    dx = int(round(target_x - cur_x))
    dy = target_boot_y - m["bootBottomY"]
    if dx == 0 and dy == 0:
        return img
    canvas = Image.new("RGBA", (NATIVE_SIZE, NATIVE_SIZE), (0, 0, 0, 0))
    canvas.alpha_composite(img, (dx, dy))
    return canvas


def apply_east_standing_idle_feet(east_img: Image.Image) -> Image.Image:
    """Replace the striding legs on v2 East with a calm standing-still idle boot
    planted dead-center underneath the curved skirt hem (zero walking stride)."""
    v2e = np.asarray(east_img.convert("RGBA")).copy()
    out = v2e.copy()

    sword_x = {65: 53, 66: 54, 67: 55, 68: 57, 69: 59, 70: 61, 71: 63}
    for y in range(66, 75):
        sx = sword_x.get(y, 65)
        out[y, 24:sx] = (0, 0, 0, 0)

    outline = v2e[66, 33].copy()
    out[65, 25:28] = (0, 0, 0, 0)
    out[65, 28:30] = outline
    out[65, 47:53] = (0, 0, 0, 0)
    out[65, 45:47] = outline

    boot_patch = v2e[66:75, 25:35].copy()
    for by in range(boot_patch.shape[0]):
        for bx in range(boot_patch.shape[1]):
            if boot_patch[by, bx, 3] > 0:
                ny, nx = 66 + by, 34 + bx
                if 0 <= ny < NATIVE_SIZE and 0 <= nx < NATIVE_SIZE:
                    out[ny, nx] = boot_patch[by, bx]

    for x in range(33, 42):
        if v2e[66, x, 3] > 0:
            out[66, x] = v2e[66, x]

    out[66, 25:33] = (0, 0, 0, 0)
    out[66, 44:54] = (0, 0, 0, 0)
    return Image.fromarray(out, mode="RGBA")


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def png_data_uri(path: Path) -> str:
    return "data:image/png;base64," + base64.b64encode(path.read_bytes()).decode("ascii")


def load_font(size: int, bold: bool = False):
    for p in ([r"C:\Windows\Fonts\malgunbd.ttf", r"C:\Windows\Fonts\segoeui.ttf"] if bold else [r"C:\Windows\Fonts\malgun.ttf", r"C:\Windows\Fonts\segoeui.ttf"]):
        if Path(p).exists():
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def draw_shadow_ellipse(layer: Image.Image, cx: int, cy: int, rx: int, ry: int, opacity: int = 145):
    sh = Image.new("RGBA", layer.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(sh)
    d.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=(6, 10, 22, opacity))
    sh = sh.filter(ImageFilter.GaussianBlur(radius=max(1, rx // 7)))
    layer.alpha_composite(sh)


def build_preview_png(v2_list: list, v1_map: dict, out_path: Path):
    W, H = 1920, 1180
    bg = Image.new("RGBA", (W, H), (14, 18, 30, 255))
    draw = ImageDraw.Draw(bg)

    f_title = load_font(33, bold=True)
    f_sub = load_font(17, bold=False)
    f_card = load_font(21, bold=True)
    f_tag = load_font(14, bold=False)
    f_small = load_font(16, bold=True)
    f_badge = load_font(13, bold=True)

    draw.text((44, 26), "ASTELLA · 이지스(Aegis) LEARN 규칙 기반 리빌드 v2 — 4방향 완성본 (v1 비교 포함)", fill=(244, 240, 228, 255), font=f_title)
    draw.text((44, 70), "네이티브 80×80 무손실 · 45°~50° 하이앵글 · 카메라 미주시 · 뒷모습 전방(오른쪽 위) 검 · 측면 차분한 대기 기립 자세 & 슬림 폭", fill=(168, 182, 210, 255), font=f_sub)

    margin_x = 44
    gap = 20
    card_w = (W - margin_x * 2 - gap * 3) // 4  # 443
    r1_y, r1_h = 116, 492

    for i, item in enumerate(v2_list):
        x = margin_x + i * (card_w + gap)
        draw.rounded_rectangle([x, r1_y, x + card_w, r1_y + r1_h], radius=18, fill=(24, 30, 48, 255), outline=(64, 186, 152, 255), width=2)
        floor_box = [x + 14, r1_y + 14, x + card_w - 14, r1_y + 402]
        draw.rounded_rectangle(floor_box, radius=12, fill=(32, 40, 62, 255), outline=(52, 64, 96, 255), width=1)
        for gy in range(r1_y + 54, r1_y + 400, 40):
            draw.line([(x + 16, gy), (x + card_w - 16, gy)], fill=(42, 52, 78, 135), width=1)
        for gx in range(x + 54, x + card_w - 16, 40):
            draw.line([(gx, r1_y + 16), (gx, r1_y + 400)], fill=(42, 52, 78, 135), width=1)

        sc = 4
        sp4 = item["sprite"].resize((NATIVE_SIZE * sc, NATIVE_SIZE * sc), Image.Resampling.NEAREST)
        cx = x + card_w // 2
        sy = r1_y + 52
        hy_px = sy + 9 * sc
        by_px = sy + 74 * sc
        draw.line([(x + 18, hy_px), (x + card_w - 18, hy_px)], fill=(86, 224, 178, 95), width=1)
        draw.line([(x + 18, by_px), (x + card_w - 18, by_px)], fill=(255, 198, 92, 115), width=1)
        draw.line([(cx, r1_y + 18), (cx, r1_y + 398)], fill=(120, 210, 255, 110), width=1)

        draw_shadow_ellipse(bg, cx, by_px + 2, 68, 20, opacity=145)
        bg.alpha_composite(sp4, (cx - (NATIVE_SIZE * sc) // 2, sy))

        draw.rounded_rectangle([x + 22, r1_y + 22, x + 142, r1_y + 50], radius=8, fill=(56, 168, 136, 255))
        draw.text((x + 31, r1_y + 26), item["id"], fill=(248, 250, 252, 255), font=f_badge)

        m = item["metrics"]
        draw.text((x + 20, r1_y + 416), item["label"], fill=(248, 246, 240, 255), font=f_card)
        draw.text((x + 20, r1_y + 450), f"정수리 y={m['hairTopY']} · 발 y={m['bootBottomY']} · 중심 {m['domeMidX']}/{m['bootMidX']} · 폭 {m['w28']}/{m['w40']}px", fill=(154, 194, 248, 255), font=f_tag)

    # Row 2: 3 panels — Compass 4-way | v1 vs v2 Side-by-side 2x | Red Boss AoE 2x
    r2_y, r2_h = 638, 506
    p_gap = 20
    p1_w = 520
    p2_w = 666
    p3_w = W - margin_x * 2 - p_gap * 2 - p1_w - p2_w

    p1_x = margin_x
    p2_x = p1_x + p1_w + p_gap
    p3_x = p2_x + p2_w + p_gap
    s_map = {x["key"]: x["sprite"] for x in v2_list}

    # Panel 1: Compass
    draw.rounded_rectangle([p1_x, r2_y, p1_x + p1_w, r2_y + r2_h], radius=18, fill=(22, 26, 40, 255), outline=(72, 92, 134, 255), width=2)
    draw.text((p1_x + 20, r2_y + 16), "v2 4방향 십자 배치 (3D 검 방향·각도 일체감)", fill=(235, 198, 128, 255), font=f_small)
    ccx, ccy = p1_x + p1_w // 2, r2_y + 266
    draw.ellipse([ccx - 190, ccy - 134, ccx + 190, ccy + 134], fill=(28, 35, 56, 255), outline=(64, 80, 120, 190), width=2)
    draw.line([(ccx - 174, ccy), (ccx + 174, ccy)], fill=(54, 68, 102, 130), width=1)
    draw.line([(ccx, ccy - 120), (ccx, ccy + 120)], fill=(54, 68, 102, 130), width=1)
    for key, px, py in [("north", ccx, ccy - 110), ("west", ccx - 140, ccy + 2), ("east", ccx + 140, ccy + 2), ("south", ccx, ccy + 112)]:
        sp2 = s_map[key].resize((160, 160), Image.Resampling.NEAREST)
        draw_shadow_ellipse(bg, px, py + 68, 34, 10, opacity=155)
        bg.alpha_composite(sp2, (px - 80, py - 80))

    # Panel 2: Direct v1 vs v2 comparison (Top row: v1 2x, Bottom row: v2 2x)
    draw.rounded_rectangle([p2_x, r2_y, p2_x + p2_w, r2_y + r2_h], radius=18, fill=(20, 23, 36, 255), outline=(72, 92, 134, 255), width=2)
    draw.text((p2_x + 20, r2_y + 16), "기존 v1 (상단) vs 리빌드 v2 (하단) 직접 비교 (2× · 160px)", fill=(168, 188, 224, 255), font=f_small)
    draw.line([(p2_x + 16, r2_y + 258), (p2_x + p2_w - 16, r2_y + 258)], fill=(52, 64, 92, 200), width=1)
    draw.text((p2_x + 20, r2_y + 46), "v1 (기존 확정본)", fill=(214, 174, 94, 255), font=f_tag)
    draw.text((p2_x + 20, r2_y + 268), "v2 (LEARN 규칙 네이티브 리빌드)", fill=(86, 224, 178, 255), font=f_tag)
    for i, item in enumerate(v2_list):
        cx2 = p2_x + 96 + i * 158
        v1_sp2 = v1_map[item["key"]].resize((160, 160), Image.Resampling.NEAREST)
        v2_sp2 = item["sprite"].resize((160, 160), Image.Resampling.NEAREST)
        draw_shadow_ellipse(bg, cx2, r2_y + 220, 34, 10, opacity=155)
        bg.alpha_composite(v1_sp2, (cx2 - 80, r2_y + 72))
        draw_shadow_ellipse(bg, cx2, r2_y + 448, 34, 10, opacity=155)
        bg.alpha_composite(v2_sp2, (cx2 - 80, r2_y + 300))
        draw.text((cx2 - 22, r2_y + 472), item["key"].upper(), fill=(176, 190, 218, 255), font=f_tag)

    # Panel 3: Red Boss AoE readability 2x + 1x native
    draw.rounded_rectangle([p3_x, r2_y, p3_x + p3_w, r2_y + r2_h], radius=18, fill=(22, 18, 28, 255), outline=(124, 62, 74, 255), width=2)
    aoe = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ad = ImageDraw.Draw(aoe)
    ad.ellipse([p3_x + 26, r2_y + 72, p3_x + p3_w - 26, r2_y + 344], fill=(195, 32, 42, 108), outline=(255, 78, 88, 225), width=3)
    ad.ellipse([p3_x + 108, r2_y + 124, p3_x + p3_w - 108, r2_y + 296], fill=(225, 42, 52, 72), outline=(255, 132, 120, 150), width=2)
    bg.alpha_composite(aoe)
    draw.text((p3_x + 20, r2_y + 16), "v2 붉은 보스 장판 AoE (2×) & 1× 원본 (80px)", fill=(255, 162, 162, 255), font=f_small)
    for i, item in enumerate(v2_list):
        cx3 = p3_x + 92 + i * 154
        sp2 = item["sprite"].resize((160, 160), Image.Resampling.NEAREST)
        draw_shadow_ellipse(bg, cx3, r2_y + 278, 34, 10, opacity=165)
        bg.alpha_composite(sp2, (cx3 - 80, r2_y + 130))
        draw_shadow_ellipse(bg, cx3, r2_y + 448, 17, 5, opacity=150)
        bg.alpha_composite(item["sprite"], (cx3 - 40, r2_y + 374))
        draw.text((cx3 - 22, r2_y + 472), item["key"].upper(), fill=(255, 206, 206, 255), font=f_tag)

    bg.convert("RGB").save(out_path, quality=95)


def build_html_viewer(v2_entries: list, v1_entries: list, out_paths: list):
    v2_json = json.dumps(v2_entries, ensure_ascii=False, indent=2)
    v1_json = json.dumps(v1_entries, ensure_ascii=False, indent=2)
    html = f"""<!doctype html>
<html lang="ko">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width,initial-scale=1" />
<title>Astella · 이지스(Aegis) LEARN 규칙 기반 리빌드 v2 (v1 비교)</title>
<style>
  :root {{ --bg:#0d111c; --panel:#161d2e; --border:#2c3858; --gold:#e4be73; --mint:#38a888; --text:#f2efe7; --muted:#98a8c7; }}
  * {{ box-sizing:border-box; }}
  body {{ margin:0; font-family:'Malgun Gothic','Pretendard',system-ui,sans-serif; background:var(--bg); color:var(--text); padding:24px 28px 52px; }}
  header {{ border-bottom:1px solid var(--border); padding-bottom:14px; margin-bottom:16px; }}
  h1 {{ margin:0 0 6px; font-size:24px; color:var(--gold); }}
  .sub {{ color:var(--muted); font-size:13px; }}
  .controls {{ display:flex; flex-wrap:wrap; gap:12px; align-items:center; background:var(--panel); border:1px solid var(--border); border-radius:14px; padding:12px 16px; margin-bottom:20px; }}
  .ctrl-group {{ display:flex; align-items:center; gap:8px; padding-right:14px; border-right:1px solid var(--border); }}
  .ctrl-group:last-child {{ border-right:none; padding-right:0; }}
  .ctrl-label {{ font-size:12px; color:var(--muted); font-weight:600; }}
  button {{ background:#202a42; color:var(--text); border:1px solid #384972; border-radius:8px; padding:6px 12px; font-size:12px; cursor:pointer; }}
  button:hover {{ border-color:var(--gold); }}
  button.active {{ background:var(--gold); color:#151822; border-color:var(--gold); font-weight:700; }}
  button.ver.active {{ background:var(--mint); color:#fff; border-color:var(--mint); }}
  .grid4 {{ display:grid; grid-template-columns:repeat(4, minmax(220px, 1fr)); gap:18px; margin-bottom:24px; }}
  @media (max-width: 1080px) {{ .grid4 {{ grid-template-columns:repeat(2, minmax(220px, 1fr)); }} }}
  .card {{ background:var(--panel); border:1.5px solid var(--mint); border-radius:16px; overflow:hidden; }}
  .card.v1 {{ border-color:var(--gold); }}
  .stage {{ position:relative; height:320px; display:flex; align-items:center; justify-content:center; overflow:hidden; }}
  .stage.bg-dark {{
    background: linear-gradient(rgba(72,92,138,.12) 1px, transparent 1px) 0 0 / 32px 32px,
                linear-gradient(90deg, rgba(72,92,138,.12) 1px, transparent 1px) 0 0 / 32px 32px,
                radial-gradient(circle at 50% 60%, #26314c, #131826 75%);
  }}
  .stage.bg-aoe {{
    background: radial-gradient(ellipse 140px 72px at 50% 64%, rgba(235,44,58,.48), rgba(185,24,36,.30) 58%, rgba(255,95,95,.82) 60%, transparent 63%),
                radial-gradient(circle at 50% 60%, #221a28, #12111b 80%);
  }}
  .stage.bg-stone {{
    background: linear-gradient(rgba(120,115,105,.18) 1px, transparent 1px) 0 0 / 32px 32px,
                linear-gradient(90deg, rgba(120,115,105,.18) 1px, transparent 1px) 0 0 / 32px 32px,
                radial-gradient(circle at 50% 60%, #d8d3c6, #b4ad9c 80%);
  }}
  .stage.bg-checker {{
    background-image: linear-gradient(45deg, #2b3242 25%, transparent 25%), linear-gradient(-45deg, #2b3242 25%, transparent 25%),
                      linear-gradient(45deg, transparent 75%, #2b3242 75%), linear-gradient(-45deg, transparent 75%, #2b3242 75%);
    background-size:24px 24px; background-position:0 0, 0 12px, 12px -12px, -12px 0; background-color:#1e2330;
  }}
  .sprite-wrap {{ position:relative; display:flex; align-items:center; justify-content:center; }}
  .ground-shadow {{ position:absolute; bottom:6%; width:46%; height:12%; border-radius:50%; background:radial-gradient(ellipse, rgba(6,10,20,.65) 0%, rgba(6,10,20,.3) 55%, transparent 78%); pointer-events:none; }}
  .guide-head, .guide-foot {{ position:absolute; left:0; right:0; height:1px; pointer-events:none; z-index:4; }}
  .guide-head {{ top:11.25%; border-top:1px dashed rgba(96,240,192,.75); }}
  .guide-foot {{ top:92.5%; border-top:1px dashed rgba(255,204,102,.85); }}
  .guide-center {{ position:absolute; top:0; bottom:0; left:50%; width:1px; border-left:1px dashed rgba(120,210,255,.8); pointer-events:none; z-index:4; }}
  img.px {{ image-rendering:pixelated; image-rendering:crisp-edges; position:relative; z-index:2; }}
  .badge {{ position:absolute; top:12px; left:12px; background:var(--mint); color:#fff; font-weight:800; font-size:12px; padding:4px 9px; border-radius:7px; z-index:3; }}
  .card.v1 .badge {{ background:var(--gold); color:#151822; }}
  .meta {{ padding:12px 15px 15px; }}
  .title {{ font-size:15.5px; font-weight:700; margin-bottom:4px; }}
  .tag {{ font-size:12px; color:#8ec0ff; font-weight:600; }}
  .turntable-box {{ background:var(--panel); border:1px solid var(--border); border-radius:16px; padding:18px 20px; display:flex; flex-wrap:wrap; align-items:center; gap:24px; }}
  .tt-stage {{ width:300px; height:260px; border-radius:14px; border:1px solid var(--border); display:flex; align-items:center; justify-content:center; position:relative; }}
  .tt-info {{ flex:1; min-width:260px; }}
  .tt-info h2 {{ margin:0 0 8px; font-size:18px; color:var(--gold); }}
  .dir-pad {{ display:grid; grid-template-columns:repeat(3, 82px); gap:6px; margin-top:14px; }}
  .dir-pad button {{ padding:9px 6px; font-weight:700; }}
</style>
</head>
<body>
<header>
  <h1>ASTELLA · 이지스(Aegis) LEARN 규칙 기반 리빌드 v2 (v1 즉시 전환 비교)</h1>
  <div class="sub">네이티브 80×80 1× RGBA 인라인 내장 · 45°~50° 하이앵글 · 카메라 미주시 · 뒷모습 전방(오른쪽 위) 검 · 측면 차분한 대기 기립 자세 & 슬림 폭</div>
</header>

<div class="controls">
  <div class="ctrl-group">
    <span class="ctrl-label">버전</span>
    <button class="ver active" data-ver="v2">리빌드 v2 (LEARN 적용)</button>
    <button class="ver" data-ver="v1">기존 v1 (Approved-4Dir)</button>
  </div>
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
    <button class="active" data-scale="3">3× (240px)</button>
    <button data-scale="4">4× (320px)</button>
  </div>
  <div class="ctrl-group">
    <label style="font-size:12px;display:flex;align-items:center;gap:6px;cursor:pointer;">
      <input id="shadowToggle" type="checkbox" checked /> 엔진 바닥 그림자
    </label>
    <label style="font-size:12px;display:flex;align-items:center;gap:6px;cursor:pointer;margin-left:10px;">
      <input id="guideToggle" type="checkbox" checked /> 중심축·정수리/발 정렬선
    </label>
  </div>
</div>

<div class="grid4" id="grid4"></div>

<div class="turntable-box">
  <div class="tt-stage stage bg-dark" id="ttStage">
    <span class="badge" id="ttBadge">v2 SOUTH</span>
    <div class="sprite-wrap" style="width:240px;height:240px;">
      <div class="ground-shadow" id="ttShadow"></div>
      <div class="guide-center" id="ttGuideC"></div>
      <div class="guide-foot" id="ttGuideF"></div>
      <img class="px" id="ttImg" width="240" height="240" alt="턴테이블" />
    </div>
  </div>
  <div class="tt-info">
    <h2>실시간 4방향 전환 테스트 (WASD / 방향키 · v1/v2 즉시 전환)</h2>
    <div class="sub">상단 <b>버전 버튼</b>을 눌러 같은 자리에서 <b>v1 ↔ v2</b> 차이를 즉시 비교하고, <b>W/A/S/D</b> 또는 자동 회전으로 4방향 일체감을 확인하세요.</div>
    <div style="margin-top:12px;display:flex;gap:8px;flex-wrap:wrap;">
      <button id="spinBtn" class="active">자동 360° 회전: ON</button>
    </div>
    <div class="dir-pad">
      <div></div><button data-dir="north">▲ 뒤 (N)</button><div></div>
      <button data-dir="west">◀ 왼 (W)</button><button data-dir="south">▼ 앞 (S)</button><button data-dir="east">▶ 오 (E)</button>
    </div>
  </div>
</div>

<script>
const SETS = {{ v2: {v2_json}, v1: {v1_json} }};
const ORDER = ['south', 'east', 'north', 'west'];

let ver = 'v2', bgCls = 'bg-dark', scale = 3, showShadow = true, showGuides = true;
let activeDir = 'south', spinning = true, spinIdx = 0;

function curMap() {{ return Object.fromEntries(SETS[ver].map(x => [x.key, x])); }}

function renderGrid() {{
  const px = 80 * scale;
  const list = SETS[ver];
  document.getElementById('grid4').innerHTML = list.map(it => `
    <div class="card ${{ver === 'v1' ? 'v1' : ''}}">
      <div class="stage ${{bgCls}}">
        <span class="badge">${{it.id}}</span>
        <div class="sprite-wrap" style="width:${{px}}px;height:${{px}}px;">
          <div class="ground-shadow" style="opacity:${{showShadow ? 1 : 0}};"></div>
          <div class="guide-head" style="display:${{showGuides ? 'block' : 'none'}};"></div>
          <div class="guide-foot" style="display:${{showGuides ? 'block' : 'none'}};"></div>
          <div class="guide-center" style="display:${{showGuides ? 'block' : 'none'}};"></div>
          <img class="px" src="${{it.dataUri}}" width="${{px}}" height="${{px}}" alt="${{it.label}}" />
        </div>
      </div>
      <div class="meta">
        <div class="title">${{it.label}}</div>
        <div class="tag">${{it.tag}}</div>
      </div>
    </div>
  `).join('');
  document.getElementById('ttStage').className = 'tt-stage stage ' + bgCls;
  document.getElementById('ttShadow').style.opacity = showShadow ? 1 : 0;
  document.getElementById('ttGuideC').style.display = showGuides ? 'block' : 'none';
  document.getElementById('ttGuideF').style.display = showGuides ? 'block' : 'none';
  setDir(activeDir);
}}

function setDir(k) {{
  activeDir = k;
  const it = curMap()[k];
  document.getElementById('ttImg').src = it.dataUri;
  document.getElementById('ttBadge').textContent = it.id;
  document.getElementById('ttBadge').style.background = ver === 'v1' ? 'var(--gold)' : 'var(--mint)';
  document.getElementById('ttBadge').style.color = ver === 'v1' ? '#151822' : '#fff';
  document.querySelectorAll('[data-dir]').forEach(b => b.classList.toggle('active', b.dataset.dir === k));
}}

setInterval(() => {{
  if (!spinning) return;
  spinIdx = (spinIdx + 1) % ORDER.length;
  setDir(ORDER[spinIdx]);
}}, 750);

document.getElementById('spinBtn').addEventListener('click', e => {{
  spinning = !spinning;
  e.target.textContent = '자동 360° 회전: ' + (spinning ? 'ON' : 'OFF');
  e.target.classList.toggle('active', spinning);
}});

document.querySelectorAll('[data-dir]').forEach(b => b.addEventListener('click', () => {{
  spinning = false;
  const sb = document.getElementById('spinBtn');
  sb.textContent = '자동 360° 회전: OFF'; sb.classList.remove('active');
  setDir(b.dataset.dir);
}}));

window.addEventListener('keydown', e => {{
  const map = {{ ArrowUp:'north', KeyW:'north', ArrowDown:'south', KeyS:'south', ArrowLeft:'west', KeyA:'west', ArrowRight:'east', KeyD:'east' }};
  if (map[e.code]) {{
    e.preventDefault();
    spinning = false;
    const sb = document.getElementById('spinBtn');
    sb.textContent = '자동 360° 회전: OFF'; sb.classList.remove('active');
    setDir(map[e.code]);
  }}
}});

document.querySelectorAll('[data-ver]').forEach(b => b.addEventListener('click', () => {{
  document.querySelectorAll('[data-ver]').forEach(x => x.classList.remove('active'));
  b.classList.add('active'); ver = b.dataset.ver; renderGrid();
}}));
document.querySelectorAll('[data-bg]').forEach(b => b.addEventListener('click', () => {{
  document.querySelectorAll('[data-bg]').forEach(x => x.classList.remove('active'));
  b.classList.add('active'); bgCls = b.dataset.bg; renderGrid();
}}));
document.querySelectorAll('[data-scale]').forEach(b => b.addEventListener('click', () => {{
  document.querySelectorAll('[data-scale]').forEach(x => x.classList.remove('active'));
  b.classList.add('active'); scale = Number(b.dataset.scale); renderGrid();
}}));
document.getElementById('shadowToggle').addEventListener('change', e => {{ showShadow = e.target.checked; renderGrid(); }});
document.getElementById('guideToggle').addEventListener('change', e => {{ showGuides = e.target.checked; renderGrid(); }});

renderGrid();
</script>
</body>
</html>
"""
    for p in out_paths:
        p.write_text(html, encoding="utf-8")


def main():
    raw_dir = OUT_DIR / "Raw"
    nat_dir = OUT_DIR / "Native-80px"
    sc_dir = OUT_DIR / "Scaled-6x-480px"
    for d in (raw_dir, nat_dir, sc_dir):
        d.mkdir(parents=True, exist_ok=True)

    # 1. Save raw PNGs and extract native 80x80
    raw_imgs = {}
    for k, src in V2_SOURCES.items():
        rgb = Image.open(src).convert("RGB")
        rgb.save(raw_dir / f"Aegis_16Bit_v2_{k.capitalize()}_Raw.png", format="PNG")
        raw_imgs[k] = sample_native_80px(rgb)

    # 2. Align South, North, East strictly to South's x=39.5 and bootBottomY=74
    south = align_by_axis(raw_imgs["south"], target_x=39.5, target_boot_y=74, use_boot_avg=False)
    north = align_by_axis(raw_imgs["north"], target_x=39.5, target_boot_y=74, use_boot_avg=False)
    east = align_by_axis(raw_imgs["east"], target_x=39.5, target_boot_y=74, use_boot_avg=True)
    east = apply_east_standing_idle_feet(east)
    # Mirror finalized standing-idle East strictly around x=39.5 for 100% symmetric West!
    west = east.transpose(Image.Transpose.FLIP_LEFT_RIGHT)

    order_meta = [
        ("south", "v2 SOUTH", "정면 (SOUTH · 아래)", "네이티브 80×80 · 45°~50° · 카메라 미주시", south),
        ("east", "v2 EAST", "오른쪽 (EAST · 우)", "차분한 대기 기립 자세 · 슬림 폭 · 45°~50°", east),
        ("north", "v2 NORTH", "뒷모습 (NORTH · 위)", "네이티브 전방(오른쪽 위) 검 · 곡면 치마", north),
        ("west", "v2 WEST", "왼쪽 (WEST · 좌)", "v2 EAST 1:1 대칭 · 대기 기립 · 슬림 폭", west),
    ]

    sheet = Image.new("RGBA", (NATIVE_SIZE * 4, NATIVE_SIZE), (0, 0, 0, 0))
    v2_list = []
    v2_html_entries = []
    manifest_dirs = []

    for idx, (key, cid, label, tag, spr) in enumerate(order_meta):
        fname = f"Aegis_16Bit_v2_{key.capitalize()}.png"
        nat_path = nat_dir / fname
        spr.save(nat_path, format="PNG")
        sheet.alpha_composite(spr, (idx * NATIVE_SIZE, 0))

        sc_path = sc_dir / f"Aegis_16Bit_v2_{key.capitalize()}_6x.png"
        spr.resize((NATIVE_SIZE * 6, NATIVE_SIZE * 6), Image.Resampling.NEAREST).save(sc_path, format="PNG")

        met = measure_sprite(spr)
        print(f"[{cid:8s}] hairTop={met['hairTopY']:2d} bootY={met['bootBottomY']:2d} domeMid={met['domeMidX']:4.1f} bootMid={met['bootMidX']:4.1f} | w20={met['w20']:2d} w28={met['w28']:2d} w40={met['w40']:2d} w56={met['w56']:2d}")

        v2_list.append({"key": key, "id": cid, "label": label, "tag": tag, "sprite": spr, "metrics": met})
        v2_html_entries.append({"key": key, "id": cid, "label": label, "tag": tag, "dataUri": png_data_uri(nat_path)})
        manifest_dirs.append({
            "key": key,
            "id": cid,
            "label": label,
            "native": f"Native-80px/{fname}",
            "scaled6x": f"Scaled-6x-480px/{sc_path.name}",
            "sha256": sha256_file(nat_path),
            **met,
        })

    sheet_path = nat_dir / "Aegis_16Bit_v2_4Dir_Sheet.png"
    sheet.save(sheet_path, format="PNG")

    # Load v1 sprites for direct comparison
    v1_files = {
        "south": ("v1 SOUTH", "정면 (v1 SOUTH)", "기존 확정 정면", V1_DIR / "Aegis_16Bit_South.png"),
        "east": ("v1 EAST", "오른쪽 (v1 E1)", "기존 확정 우측 (슬림 보정)", V1_DIR / "Aegis_16Bit_East.png"),
        "north": ("v1 NORTH", "뒷모습 (v1 N5)", "기존 확정 뒤 (검 보정)", V1_DIR / "Aegis_16Bit_North.png"),
        "west": ("v1 WEST", "왼쪽 (v1 W5)", "기존 확정 좌측 (슬림 보정)", V1_DIR / "Aegis_16Bit_West.png"),
    }
    v1_map = {}
    v1_html_entries = []
    for k in ("south", "east", "north", "west"):
        vid, vlbl, vtag, vp = v1_files[k]
        v1_map[k] = Image.open(vp).convert("RGBA")
        v1_html_entries.append({"key": k, "id": vid, "label": vlbl, "tag": vtag, "dataUri": png_data_uri(vp)})

    preview_path = OUT_DIR / "Preview-Aegis-16Bit-v2-4Dir.png"
    build_preview_png(v2_list, v1_map, preview_path)
    build_html_viewer(v2_html_entries, v1_html_entries, [OUT_DIR / "index.html", ROOT / "rebuilt-v2-4dir.html"])

    manifest = {
        "schemaVersion": 2,
        "character": {
            "id": "job.aegis-paladin",
            "name": "이지스 (01_수호기사)",
            "build": "Rebuilt v2 (LEARN skill & AGENTS.md Rule 13 native pipeline)",
        },
        "unityImport": {
            "sheet": "Native-80px/Aegis_16Bit_v2_4Dir_Sheet.png",
            "sheetSizePx": [320, 80],
            "gridCellSizePx": [80, 80],
            "order": ["south", "east", "north", "west"],
            "pivotTopLeftPx": [40, 74],
            "pivotUnityNormalized": [0.5, 0.075],
            "filterMode": "Point (no filter)",
            "compression": "None",
            "pixelsPerUnitRecommended": 64,
            "sheetSha256": sha256_file(sheet_path),
        },
        "directions": manifest_dirs,
    }
    (OUT_DIR / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    print("Done! Preview:", preview_path)


if __name__ == "__main__":
    main()
