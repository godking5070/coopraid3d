import base64
import json
import hashlib
import shutil
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = Path(r"C:\Users\godki\orca\workspaces\Astella\Character-resource\Character-Production\Aegis-16Bit-Pixel")
OUT_DIR = ROOT / "North-5Variations"
ARTIFACT_DIR = Path(r"C:\Users\godki\.gemini\antigravity-cli\brain\a254d1a4-7b05-411d-b567-5ee56f64be33")
SOUTH_NATIVE = ROOT / "Native-80px" / "Aegis_16Bit_South_Idle.png"
NORTH_N0_NATIVE = ROOT / "Native-80px" / "Aegis_16Bit_North_Idle.png"

NATIVE_SIZE = 80
CELL = 1024.0 / NATIVE_SIZE  # 12.8 exact

VARIATIONS = [
    {
        "id": "N1",
        "slug": "N1_classic45_crown_shoulders",
        "title": "N1 · 45° 정수리·어깨 상면형",
        "tag": "어깨 갑주 상면 + 곡선 흰 치마",
        "summary": "정수리 소용돌이와 양쪽 어깨 갑주 상면이 또렷하고, 아래로 둥글게 휘어진 흰 클로버 치마와 짧은 발뒤꿈치로 45° 각도를 명확히 표현.",
        "source": ARTIFACT_DIR / "aegis_16bit_north_n1_raw_v3_1796470887530.jpg",
    },
    {
        "id": "N2",
        "slug": "N2_steep50_overhead_compact",
        "title": "N2 · 50° 급경사 압축형",
        "tag": "강한 상단 압축 + 돔형 치마",
        "summary": "Unity 50° 쿼터뷰에 맞춘 강한 수직 원근 압축. 둥근 돔형 치마 밑으로 발뒤꿈치가 바짝 숨고 정수리 비중이 가장 큼.",
        "source": ARTIFACT_DIR / "aegis_16bit_north_n2_steep50_v2_1796470871848.jpg",
    },
    {
        "id": "N3",
        "slug": "N3_lush_curls_conical_skirt",
        "title": "N3 · 풍성한 은발·원뿔 치마형",
        "tag": "풍성한 뒷머리 + 45° 원뿔 치마",
        "summary": "앞모습과 같은 풍성한 은발 웨이브·바보털 반전을 살리면서, 45° 위에서 내려다본 원뿔형 클로버 치마 곡선과 방패 깊이를 강조.",
        "source": ARTIFACT_DIR / "aegis_16bit_north_n3_raw_v2_1796470871625.jpg",
    },
    {
        "id": "N4",
        "slug": "N4_combat_backarmor_forward_sword",
        "title": "N4 · 등갑주·전방 검 깊이형",
        "tag": "등갑주 노출 + 북쪽(안쪽) 향한 검",
        "summary": "뒷머리를 살짝 정리해 양 어깨·등갑주·남색 치마를 또렷이 보이고, 검끝이 진행 방향(화면 안쪽)으로 향해 45° 공간 깊이감이 가장 큼.",
        "source": ARTIFACT_DIR / "aegis_16bit_north_n4_v2_1796470865337.jpg",
    },
    {
        "id": "N5",
        "slug": "N5_retro16bit_jrpg_pair",
        "title": "N5 · 정통 16비트 JRPG 페어형",
        "tag": "남색 곡선 치마 + 1:1 페어 최적화",
        "summary": "앞모습과 가장 자연스럽게 연결되는 정통 16비트 탑다운 백뷰. 정수리 광택 링, 아래로 휘어진 남색/금장 치마 곡선, 깔끔한 방패·검 분리.",
        "source": ARTIFACT_DIR / "aegis_16bit_north_raw_n5_v2_1796470871119.jpg",
    },
]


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


def align_to_south(rgba: Image.Image, target_boot_y: int = 74, target_cx: int = 40):
    arr = np.asarray(rgba)
    fg = arr[:, :, 3] > 0
    ys, xs = np.where(fg)
    head_y = int(ys.min())
    head_rows = fg[head_y : min(NATIVE_SIZE, head_y + 18), :]
    _, hxs = np.where(head_rows)
    head_cx = int(round((hxs.min() + hxs.max()) / 2.0))

    by, _ = np.where(fg[:, 24:56])
    boot_y = int(by.max()) if len(by) else int(ys.max())

    dx = target_cx - head_cx
    dy = target_boot_y - boot_y
    # Clamp dy so head doesn't clip top border
    if head_y + dy < 2:
        dy = 2 - head_y

    aligned = np.zeros_like(arr)
    for y in range(NATIVE_SIZE):
        ny = y + dy
        if 0 <= ny < NATIVE_SIZE:
            for x in range(NATIVE_SIZE):
                nx = x + dx
                if 0 <= nx < NATIVE_SIZE:
                    aligned[ny, nx] = arr[y, x]

    fg2 = aligned[:, :, 3] > 0
    ay, ax = np.where(fg2)
    by2, _ = np.where(fg2[:, 24:56])
    metrics = {
        "headTopY": int(ay.min()),
        "bootBottomY": int(by2.max()) if len(by2) else int(ay.max()),
        "bboxLogical": [int(ax.min()), int(ay.min()), int(ax.max()) - int(ax.min()) + 1, int(ay.max()) - int(ay.min()) + 1],
        "shiftApplied": [int(dx), int(dy)],
    }
    return Image.fromarray(aligned, mode="RGBA"), metrics


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def load_font(size: int, bold: bool = False):
    for p in ([r"C:\Windows\Fonts\malgunbd.ttf", r"C:\Windows\Fonts\segoeui.ttf"] if bold else [r"C:\Windows\Fonts\malgun.ttf", r"C:\Windows\Fonts\segoeui.ttf"]):
        if Path(p).exists():
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def draw_shadow_ellipse(layer: Image.Image, cx: int, cy: int, rx: int, ry: int, opacity: int = 140):
    sh = Image.new("RGBA", layer.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(sh)
    d.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=(6, 10, 22, opacity))
    sh = sh.filter(ImageFilter.GaussianBlur(radius=max(1, rx // 7)))
    layer.alpha_composite(sh)


def build_comparison_sheet(south: Image.Image, north_n0: Image.Image, items: list, out_path: Path):
    # 7 columns: [SOUTH Reference] + [N0 Initial] + [N1, N2, N3, N4, N5] -> 2640 x 1160
    W, H = 2640, 1160
    bg = Image.new("RGBA", (W, H), (14, 18, 30, 255))
    draw = ImageDraw.Draw(bg)

    f_title = load_font(34, bold=True)
    f_sub = load_font(18, bold=False)
    f_card = load_font(18, bold=True)
    f_tag = load_font(13, bold=False)
    f_small = load_font(16, bold=True)
    f_badge = load_font(13, bold=True)

    draw.text((40, 28), "ASTELLA · 이지스 16비트 도트 — 앞모습(SOUTH) + 전체 뒷모습(N0 기존 + N1~N5) 7종 비교", fill=(244, 240, 228, 255), font=f_title)
    draw.text((40, 74), "확정 앞모습(SOUTH), 최초 뒷모습(N0), 45°~50° 각도 보정 뒷모습 5종(N1~N5)을 한눈에 비교 (네이티브 80×80 무손실 추출)", fill=(168, 182, 210, 255), font=f_sub)

    margin_x = 30
    gap = 14
    card_w = (W - margin_x * 2 - gap * 6) // 7  # 356
    r1_y, r1_h = 120, 548
    r2_y, r2_h = 700, 424

    draw.text((40, r2_y - 28), "실전 인게임 2× 스케일 (160px) · 어두운 성소 & 붉은 보스 장판(AoE) 위 앞/뒤 각도 일체감 테스트", fill=(235, 198, 128, 255), font=f_small)

    columns = [
        {
            "id": "SOUTH",
            "title": "기준 · 확정 앞모습",
            "tag": "45° 탑다운 · 아래 정면(미주시)",
            "summary": "확정된 클래식 16비트 앞모습 기준. 오른쪽 N0~N5 뒷모습들과 각도·비율 일체감을 비교하세요.",
            "kind": "ref",
            "sprite": south,
            "metrics": {"headTopY": 9, "bootBottomY": 74},
        },
        {
            "id": "N0",
            "title": "N0 · 최초 뒷모습 (기존)",
            "tag": "1차 제작 뒷모습 (비교용)",
            "summary": "처음 제작한 뒷모습 시안. 오른쪽 N1~N5와 치마 곡선·정수리·발 압축 각도 차이를 비교하세요.",
            "kind": "prev",
            "sprite": north_n0,
            "metrics": {"headTopY": 9, "bootBottomY": 74},
        },
    ] + [{**it, "kind": "new"} for it in items]

    for i, col in enumerate(columns):
        x = margin_x + i * (card_w + gap)
        kind = col.get("kind", "new")
        outline_col = (214, 174, 94, 255) if kind == "ref" else ((130, 144, 178, 255) if kind == "prev" else (72, 92, 134, 255))

        # Row 1 Card
        draw.rounded_rectangle([x, r1_y, x + card_w, r1_y + r1_h], radius=16, fill=(24, 30, 48, 255), outline=outline_col, width=2)
        floor_box = [x + 12, r1_y + 12, x + card_w - 12, r1_y + 406]
        draw.rounded_rectangle(floor_box, radius=12, fill=(32, 40, 62, 255), outline=(52, 64, 96, 255), width=1)
        for gy in range(r1_y + 54, r1_y + 404, 40):
            draw.line([(x + 14, gy), (x + card_w - 14, gy)], fill=(42, 52, 78, 135), width=1)
        for gx in range(x + 44, x + card_w - 14, 40):
            draw.line([(gx, r1_y + 14), (gx, r1_y + 404)], fill=(42, 52, 78, 135), width=1)

        sc = 4
        sp4 = col["sprite"].resize((NATIVE_SIZE * sc, NATIVE_SIZE * sc), Image.Resampling.NEAREST)
        cx = x + card_w // 2
        sy = r1_y + 56
        hy_px = sy + 9 * sc
        by_px = sy + 74 * sc
        draw.line([(x + 16, hy_px), (x + card_w - 16, hy_px)], fill=(86, 224, 178, 95), width=1)
        draw.line([(x + 16, by_px), (x + card_w - 16, by_px)], fill=(255, 198, 92, 115), width=1)

        draw_shadow_ellipse(bg, cx, by_px + 2, 66, 20, opacity=145)
        bg.alpha_composite(sp4, (cx - (NATIVE_SIZE * sc) // 2, sy))

        badge_bg = (214, 174, 94, 255) if kind == "ref" else ((96, 108, 140, 255) if kind == "prev" else (64, 142, 122, 255))
        badge_fg = (20, 22, 30, 255) if kind == "ref" else (248, 250, 252, 255)
        bw = 68 if kind == "ref" else 44
        draw.rounded_rectangle([x + 20, r1_y + 20, x + 20 + bw, r1_y + 46], radius=7, fill=badge_bg)
        draw.text((x + 28, r1_y + 24), col["id"], fill=badge_fg, font=f_badge)

        draw.text((x + 16, r1_y + 422), col["title"], fill=(248, 246, 240, 255), font=f_card)
        draw.text((x + 16, r1_y + 450), col["tag"], fill=(154, 194, 248, 255), font=f_tag)

        max_tw = card_w - 32
        lines, cur = [], ""
        for ch in col["summary"]:
            if draw.textlength(cur + ch, font=f_tag) <= max_tw:
                cur += ch
            else:
                lines.append(cur.strip())
                cur = ch
                if len(lines) == 2:
                    break
        if cur and len(lines) < 2:
            lines.append(cur.strip())
        elif len(lines) == 2 and len("".join(lines)) < len(col["summary"]):
            while lines[1] and draw.textlength(lines[1] + "…", font=f_tag) > max_tw:
                lines[1] = lines[1][:-1]
            lines[1] = lines[1].rstrip() + "…"
        for li, ltxt in enumerate(lines):
            draw.text((x + 16, r1_y + 476 + li * 21), ltxt, fill=(192, 200, 218, 255), font=f_tag)

        # Row 2 Card
        draw.rounded_rectangle([x, r2_y, x + card_w, r2_y + r2_h], radius=16, fill=(20, 22, 34, 255), outline=(66, 80, 114, 255), width=2)
        mid_y = r2_y + 212

        aoe_layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ad = ImageDraw.Draw(aoe_layer)
        acx, acy = x + card_w // 2, r2_y + 322
        ad.ellipse([acx - 138, acy - 74, acx + 138, acy + 74], fill=(195, 32, 42, 108), outline=(255, 78, 88, 220), width=3)
        ad.ellipse([acx - 92, acy - 48, acx + 92, acy + 48], fill=(225, 42, 52, 72), outline=(255, 132, 120, 150), width=2)
        bg.alpha_composite(aoe_layer)

        draw.line([(x + 12, mid_y), (x + card_w - 12, mid_y)], fill=(52, 60, 82, 200), width=1)
        draw.text((x + 16, r2_y + 12), "어두운 성소 (2× · 160px)", fill=(156, 168, 194, 255), font=f_tag)
        draw.text((x + 16, mid_y + 10), "붉은 보스 장판 AoE (2× · 160px)", fill=(255, 152, 152, 255), font=f_tag)

        sp2 = col["sprite"].resize((160, 160), Image.Resampling.NEAREST)
        ty = r2_y + 38
        draw_shadow_ellipse(bg, cx, ty + 74 * 2 + 2, 34, 11, opacity=155)
        bg.alpha_composite(sp2, (cx - 80, ty))

        by = mid_y + 38
        draw_shadow_ellipse(bg, cx, by + 74 * 2 + 2, 34, 11, opacity=165)
        bg.alpha_composite(sp2, (cx - 80, by))

    bg.convert("RGB").save(out_path, quality=95)


def png_data_uri(path: Path) -> str:
    return "data:image/png;base64," + base64.b64encode(path.read_bytes()).decode("ascii")


def build_html_viewer(manifest: dict, out_paths: list, south_local_path: Path, n0_local_path: Path):
    south_uri = png_data_uri(south_local_path)
    n0_uri = png_data_uri(n0_local_path)
    embedded_vars = []
    for v in manifest["variations"]:
        vp = OUT_DIR / v["native"]
        embedded_vars.append({**v, "dataUri": png_data_uri(vp)})
    items_json = json.dumps(embedded_vars, ensure_ascii=False, indent=2)
    html = f"""<!doctype html>
<html lang="ko">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width,initial-scale=1" />
<title>Astella · 이지스 16비트 도트 — 앞모습(SOUTH) + 뒷모습 전체(N0~N5) 비교</title>
<style>
  :root {{ --bg:#0d111c; --panel:#161d2e; --border:#2c3858; --gold:#e4be73; --mint:#38a888; --slate:#5c6b92; --text:#f2efe7; --muted:#98a8c7; }}
  * {{ box-sizing:border-box; }}
  body {{ margin:0; font-family:'Malgun Gothic','Pretendard',system-ui,sans-serif; background:var(--bg); color:var(--text); padding:24px 28px 48px; }}
  header {{ border-bottom:1px solid var(--border); padding-bottom:14px; margin-bottom:18px; }}
  h1 {{ margin:0 0 6px; font-size:24px; color:var(--gold); }}
  .sub {{ color:var(--muted); font-size:13px; }}
  .controls {{ display:flex; flex-wrap:wrap; gap:12px; align-items:center; background:var(--panel); border:1px solid var(--border); border-radius:14px; padding:12px 16px; margin-bottom:20px; }}
  .ctrl-group {{ display:flex; align-items:center; gap:8px; padding-right:14px; border-right:1px solid var(--border); }}
  .ctrl-group:last-child {{ border-right:none; padding-right:0; }}
  .ctrl-label {{ font-size:12px; color:var(--muted); font-weight:600; }}
  button {{ background:#202a42; color:var(--text); border:1px solid #384972; border-radius:8px; padding:6px 12px; font-size:12px; cursor:pointer; }}
  button:hover {{ border-color:var(--gold); }}
  button.active {{ background:var(--gold); color:#151822; border-color:var(--gold); font-weight:700; }}
  .grid {{ display:grid; grid-template-columns:repeat(auto-fit, minmax(290px, 1fr)); gap:18px; }}
  .card {{ background:var(--panel); border:1px solid var(--border); border-radius:16px; overflow:hidden; display:flex; flex-direction:column; }}
  .card.ref {{ border-color:var(--gold); }}
  .card.prev {{ border-color:var(--slate); }}
  .stage {{ position:relative; height:340px; display:flex; align-items:center; justify-content:center; overflow:hidden; }}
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
  img.px {{ image-rendering:pixelated; image-rendering:crisp-edges; position:relative; z-index:2; }}
  .badge {{ position:absolute; top:12px; left:12px; font-weight:800; font-size:12px; padding:4px 9px; border-radius:7px; z-index:3; background:var(--mint); color:#fff; }}
  .card.ref .badge {{ background:var(--gold); color:#151822; }}
  .card.prev .badge {{ background:var(--slate); color:#eef2ff; }}
  .meta {{ padding:14px 16px 16px; }}
  .title {{ font-size:16px; font-weight:700; margin-bottom:4px; }}
  .tag {{ font-size:12px; color:#8ec0ff; font-weight:600; margin-bottom:6px; }}
  .desc {{ font-size:12.5px; color:var(--muted); line-height:1.5; }}
</style>
</head>
<body>
<header>
  <h1>ASTELLA · 이지스 16비트 도트 — 앞모습(SOUTH) + 뒷모습 전체(N0~N5) 7종 비교</h1>
  <div class="sub">확정 앞모습(SOUTH), 최초 뒷모습(N0), 45°~50° 보정 뒷모습 5종(N1~N5)을 모두 한 페이지에서 비교 (네이티브 80×80 인라인 내장)</div>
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
    <button class="active" data-scale="3">3× (240px)</button>
    <button data-scale="4">4× (320px)</button>
  </div>
  <div class="ctrl-group">
    <label style="font-size:12px;display:flex;align-items:center;gap:6px;cursor:pointer;">
      <input id="shadowToggle" type="checkbox" checked /> 엔진 바닥 그림자
    </label>
    <label style="font-size:12px;display:flex;align-items:center;gap:6px;cursor:pointer;margin-left:10px;">
      <input id="guideToggle" type="checkbox" checked /> 정수리/발 정렬선
    </label>
  </div>
</div>

<div class="grid" id="grid"></div>

<script>
const ITEMS = [
  {{
    id: 'SOUTH',
    title: '기준 · 확정 앞모습 (SOUTH)',
    tag: '45° 탑다운 · 아래 정면(카메라 미주시)',
    summary: '확정된 클래식 16비트 앞모습 기준. 오른쪽 N0~N5 뒷모습의 카메라 각도·정수리·치마 곡선 일치 여부를 비교하세요.',
    dataUri: '{south_uri}',
    cls: 'ref'
  }},
  {{
    id: 'N0 (기존)',
    title: 'N0 · 최초 뒷모습 (1차 제작)',
    tag: '기존 뒷모습 (비교용)',
    summary: '처음 만든 뒷모습 시안입니다. N1~N5의 45°~50° 치마 곡선·정수리·발 압축 보정본과 나란히 비교할 수 있습니다.',
    dataUri: '{n0_uri}',
    cls: 'prev'
  }},
  ...{items_json}
];

let bgCls = 'bg-dark', scale = 3, showShadow = true, showGuides = true;
const grid = document.getElementById('grid');

function render() {{
  const px = 80 * scale;
  grid.innerHTML = '';
  for (const it of ITEMS) {{
    const card = document.createElement('div');
    card.className = 'card' + (it.cls ? ' ' + it.cls : '');
    card.innerHTML = `
      <div class="stage ${{bgCls}}">
        <span class="badge">${{it.id}}</span>
        <div class="sprite-wrap" style="width:${{px}}px;height:${{px}}px;">
          <div class="ground-shadow" style="opacity:${{showShadow ? 1 : 0}};"></div>
          <div class="guide-head" style="display:${{showGuides ? 'block' : 'none'}};"></div>
          <div class="guide-foot" style="display:${{showGuides ? 'block' : 'none'}};"></div>
          <img class="px" src="${{it.dataUri}}" width="${{px}}" height="${{px}}" alt="${{it.title}}" />
        </div>
      </div>
      <div class="meta">
        <div class="title">${{it.title}}</div>
        <div class="tag">${{it.tag}}</div>
        <div class="desc">${{it.summary}}</div>
      </div>
    `;
    grid.appendChild(card);
  }}
}}

document.querySelectorAll('[data-bg]').forEach(b => b.addEventListener('click', () => {{
  document.querySelectorAll('[data-bg]').forEach(x => x.classList.remove('active'));
  b.classList.add('active'); bgCls = b.dataset.bg; render();
}}));
document.querySelectorAll('[data-scale]').forEach(b => b.addEventListener('click', () => {{
  document.querySelectorAll('[data-scale]').forEach(x => x.classList.remove('active'));
  b.classList.add('active'); scale = Number(b.dataset.scale); render();
}}));
document.getElementById('shadowToggle').addEventListener('change', e => {{ showShadow = e.target.checked; render(); }});
document.getElementById('guideToggle').addEventListener('change', e => {{ showGuides = e.target.checked; render(); }});
render();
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

    south_local = nat_dir / "Aegis_16Bit_South_Idle.png"
    n0_local = nat_dir / "Aegis_16Bit_North_N0_Initial.png"
    shutil.copy2(SOUTH_NATIVE, south_local)
    shutil.copy2(NORTH_N0_NATIVE, n0_local)
    south = Image.open(south_local).convert("RGBA")
    north_n0 = Image.open(n0_local).convert("RGBA")
    built_items = []
    manifest_vars = []

    for v in VARIATIONS:
        img_rgb = Image.open(v["source"]).convert("RGB")
        img_rgb.save(raw_dir / f"Aegis_16Bit_North_{v['id']}_Raw.png", format="PNG")

        nat_raw = sample_native_80px(img_rgb)
        nat_aligned, met = align_to_south(nat_raw, target_boot_y=74, target_cx=40)

        nat_path = nat_dir / f"Aegis_16Bit_North_{v['id']}.png"
        nat_aligned.save(nat_path, format="PNG")

        sc6 = nat_aligned.resize((NATIVE_SIZE * 6, NATIVE_SIZE * 6), Image.Resampling.NEAREST)
        sc_path = sc_dir / f"Aegis_16Bit_North_{v['id']}_6x.png"
        sc6.save(sc_path, format="PNG")

        print(f"[{v['id']}] headTopY={met['headTopY']} bootBottomY={met['bootBottomY']} bbox={met['bboxLogical']} shift={met['shiftApplied']}")

        built_items.append({
            **v,
            "sprite": nat_aligned,
            "metrics": met,
        })
        manifest_vars.append({
            "id": v["id"],
            "slug": v["slug"],
            "title": v["title"],
            "tag": v["tag"],
            "summary": v["summary"],
            "native": f"Native-80px/Aegis_16Bit_North_{v['id']}.png",
            "scaled6x": f"Scaled-6x-480px/Aegis_16Bit_North_{v['id']}_6x.png",
            "sha256": sha256_file(nat_path),
            **met,
        })

    sheet_path = OUT_DIR / "Preview-Aegis-16Bit-North-5Variations.png"
    build_comparison_sheet(south, north_n0, built_items, sheet_path)

    manifest = {
        "schemaVersion": 2,
        "character": "이지스 (Aegis · 01_수호기사)",
        "style": "Classic 16-Bit Compact Pixel Art (80x80 native)",
        "southReference": "Native-80px/Aegis_16Bit_South_Idle.png",
        "northInitialReference": "Native-80px/Aegis_16Bit_North_N0_Initial.png",
        "variations": manifest_vars,
    }
    (OUT_DIR / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    build_html_viewer(manifest, [OUT_DIR / "index.html", ROOT / "index.html"], south_local, n0_local)
    print("Done! Sheet:", sheet_path)


if __name__ == "__main__":
    main()
