import base64
import json
import hashlib
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = Path(r"C:\Users\godki\orca\workspaces\Astella\Character-resource\Character-Production\Aegis-16Bit-Pixel")
ARTIFACT_DIR = Path(r"C:\Users\godki\.gemini\antigravity-cli\brain\a254d1a4-7b05-411d-b567-5ee56f64be33")

SOUTH_NATIVE = ROOT / "Native-80px" / "Aegis_16Bit_South_Idle.png"
NORTH_N0_NATIVE = ROOT / "Native-80px" / "Aegis_16Bit_North_Idle.png"
NORTH_DIR = ROOT / "North-5Variations" / "Native-80px"

NATIVE_SIZE = 80
CELL = 1024.0 / NATIVE_SIZE  # 12.8 exact

WEST_SPECS = [
    {
        "id": "W1",
        "title": "W1 · E1 기반 방패 전경형",
        "tag": "E1 실루엣 1:1 + 왼팔 방패·리본 교체",
        "summary": "E1의 정수리·눈·치마·발·80px 격자를 그대로 유지하면서 가까운 왼팔에 대형 방패, 머리 상단에 리본, 먼 오른손에 검을 배치.",
        "source": ARTIFACT_DIR / "aegis_16bit_west_w1_v2_1796476392742.jpg",
    },
    {
        "id": "W2",
        "title": "W2 · E1 기반 어깨 상면 보존형",
        "tag": "E1 둥근 어깨 상면 유지 + 컴팩트 방패",
        "summary": "E1의 둥근 어깨 갑주 상면과 남색 돔 치마 실루엣을 그대로 살리고, 방패를 어깨 아래쪽에 단정히 배치한 가장 균형 잡힌 좌측면.",
        "source": ARTIFACT_DIR / "aegis_16bit_west_w2_raw_v3_1796476413099.jpg",
    },
    {
        "id": "W3",
        "title": "W3 · E1 기반 슬림 방패 밀착형",
        "tag": "E1 폭 1:1 유지 + 45° 슬림 방패",
        "summary": "E1의 콤팩트한 가로 폭과 둥근 치마 곡선을 1:1로 유지하도록 방패를 45° 각도로 얇게 밀착시킨 깔끔한 좌측면.",
        "source": ARTIFACT_DIR / "aegis_16bit_west_w3_v2_1796476379327.jpg",
    },
    {
        "id": "W4",
        "title": "W4 · E1 기반 방패 전방 가드형",
        "tag": "어깨·돔 치마 완전 노출 + 전방 방패",
        "summary": "방패를 왼쪽 앞으로 내밀어 E1의 둥근 어깨·남색/흰 돔 치마가 100% 그대로 드러나며, 방패 문장과 검이 선명하게 분리됨.",
        "source": ARTIFACT_DIR / "aegis_west_w4_v2_1796476382726.jpg",
    },
    {
        "id": "W5",
        "title": "W5 · E1 대칭 반전 + 양발 원근형",
        "tag": "비교용 · E1 좌우 반전 + 뒷발 보강",
        "summary": "E1을 좌우 대칭 반전하고 먼쪽 발을 추가한 100% 동일 실루엣 비교 시안(비대칭 W1~W4와 전환 일체감 비교용).",
        "source": ARTIFACT_DIR / "aegis_west_w5_v2_1796476384461.jpg",
    },
]

EAST_SPECS = [
    {
        "id": "E1",
        "title": "E1 · 45°~50° 정통 하이앵글 우측",
        "tag": "정수리 상면 + 오른팔 갑주·직검",
        "summary": "넓은 정수리 돔과 둥근 오른어깨 상면, 남색/흰 돔 치마, 전방 직검과 먼쪽 방패 윗테두리가 45°~50° 각도로 자연스럽게 정리.",
        "source": ARTIFACT_DIR / "aegis_16bit_east_e1_raw_v3_1796475668530.jpg",
    },
    {
        "id": "E2",
        "title": "E2 · 50° 급경사 탑다운 (N2·W2 페어)",
        "tag": "N2·W2 매칭 · 50° 돔 치마 압축",
        "summary": "N2·W2의 50° 급경사 압축에 맞춘 우측면. 넓은 정수리, 흰/금장 돔 치마, 먼 발(위)/가까운 발(아래), 두꺼운 방패 윗테두리.",
        "source": ARTIFACT_DIR / "aegis_16bit_east_e2_raw_v3_1796475531869.jpg",
    },
    {
        "id": "E3",
        "title": "E3 · 16비트 JRPG 45°~50° (N5·W3 페어)",
        "tag": "N5·W3 매칭 · 남색 곡선 돔 치마",
        "summary": "N5·W3와 완벽히 쌍을 이루는 하이앵글 우측면. 남색/금장 돔 치마·오른어깨 상면·전경 직검·먼쪽 방패가 깔끔하게 분리.",
        "source": ARTIFACT_DIR / "aegis_16bit_east_e3_raw_v3_1796475522067.jpg",
    },
    {
        "id": "E4",
        "title": "E4 · 45°~50° 전투 준비 · 전방 방패",
        "tag": "넓은 전투 스탠스 + 방패 외곽 문장",
        "summary": "오른어깨 상면과 남색 치마가 또렷하고, 먼쪽 왼팔 방패를 오른쪽 앞으로 내밀어 방패 문장과 직검·양발 원근이 모두 돋보임.",
        "source": ARTIFACT_DIR / "aegis_16bit_east_e4_raw_1796475490937.jpg",
    },
    {
        "id": "E5",
        "title": "E5 · 50° 컴팩트 돔 치마 · 은발 볼륨",
        "tag": "50° 정수리 볼륨 + 남색/흰 돔 치마",
        "summary": "50° 위에서 내려다본 풍성한 은발 돔, 둥글게 펼쳐진 남색/흰 치마와 앞뒤 발 원근, 전경 직검과 먼쪽 방패의 균형이 뛰어남.",
        "source": ARTIFACT_DIR / "aegis_16bit_east_e5_raw_v3_1796475613611.jpg",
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


def align_side_sprite(rgba: Image.Image, target_boot_y: int = 74, target_cx: int = 40):
    arr = np.asarray(rgba)
    fg = arr[:, :, 3] > 0
    ys, xs = np.where(fg)
    head_y = int(ys.min())
    # Measure overall horizontal center of torso/boots (lower-mid band) to keep grounded feet centered
    by, bxs = np.where(fg[max(0, int(ys.max()) - 14) : int(ys.max()) + 1, :])
    boot_y = int(ys.max())
    # Exclude diagonal sword tip at very far left/right when finding boot bottom:
    # Boots sit within central 36px band around median x of foreground
    med_x = int(round(np.median(xs)))
    band_x0, band_x1 = max(0, med_x - 18), min(NATIVE_SIZE, med_x + 18)
    band_ys, band_xs = np.where(fg[:, band_x0:band_x1])
    if len(band_ys):
        boot_y = int(band_ys.max())
        foot_cx = int(round((band_xs.min() + band_xs.max()) / 2.0)) + band_x0
    else:
        foot_cx = med_x

    dx = target_cx - foot_cx
    # Ensure horizontal bbox stays inside 0..79
    if int(xs.min()) + dx < 1:
        dx = 1 - int(xs.min())
    if int(xs.max()) + dx >= NATIVE_SIZE - 1:
        dx = (NATIVE_SIZE - 2) - int(xs.max())

    dy = target_boot_y - boot_y
    if head_y + dy < 2:
        dy = 2 - head_y
    if int(ys.max()) + dy >= NATIVE_SIZE:
        dy = (NATIVE_SIZE - 1) - int(ys.max())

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
    by2, _ = np.where(fg2[:, max(0, 40 - 18) : min(NATIVE_SIZE, 40 + 18)])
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


def png_data_uri(path: Path) -> str:
    return "data:image/png;base64," + base64.b64encode(path.read_bytes()).decode("ascii")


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


def build_side_sheet(direction_label: str, subtitle: str, south: Image.Image, ref2: Image.Image, items: list, out_path: Path, ref2_meta: dict = None):
    # 7 columns: [SOUTH 기준] + [N5 기준] + [5 side variations] -> 2640 x 1160
    W, H = 2640, 1160
    bg = Image.new("RGBA", (W, H), (14, 18, 30, 255))
    draw = ImageDraw.Draw(bg)

    f_title = load_font(34, bold=True)
    f_sub = load_font(18, bold=False)
    f_card = load_font(18, bold=True)
    f_tag = load_font(13, bold=False)
    f_small = load_font(16, bold=True)
    f_badge = load_font(13, bold=True)

    draw.text((40, 28), direction_label, fill=(244, 240, 228, 255), font=f_title)
    draw.text((40, 74), subtitle, fill=(168, 182, 210, 255), font=f_sub)

    margin_x = 30
    gap = 14
    card_w = (W - margin_x * 2 - gap * 6) // 7  # 356
    r1_y, r1_h = 120, 548
    r2_y, r2_h = 700, 424

    draw.text((40, r2_y - 28), "실전 인게임 2× 스케일 (160px) · 어두운 성소 & 붉은 보스 장판(AoE) 위 앞/뒤/측면 각도 일체감 테스트", fill=(235, 198, 128, 255), font=f_small)

    columns = [
        {
            "id": "SOUTH",
            "title": "기준 · 앞모습 (SOUTH)",
            "tag": "확정 앞모습 (45° 탑다운)",
            "summary": "확정 앞모습 기준. 오른쪽 측면 시안들과 카메라 각도·정수리·발 높이를 비교하세요.",
            "kind": "ref",
            "sprite": south,
        },
        {
            "id": ref2_meta["id"] if ref2_meta else "N5",
            "title": ref2_meta["title"] if ref2_meta else "기준 · 뒷모습 (N5)",
            "tag": ref2_meta["tag"] if ref2_meta else "선호 뒷모습 (45° 탑다운)",
            "summary": ref2_meta["summary"] if ref2_meta else "선택하신 N5 뒷모습 기준. 앞·뒤·측면이 한 세트로 자연스럽게 이어지는지 확인하세요.",
            "kind": "ref2",
            "sprite": ref2,
        },
    ] + [{**it, "kind": "new"} for it in items]

    for i, col in enumerate(columns):
        x = margin_x + i * (card_w + gap)
        kind = col.get("kind", "new")
        outline_col = (214, 174, 94, 255) if kind == "ref" else ((122, 168, 232, 255) if kind == "ref2" else (72, 92, 134, 255))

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

        draw_shadow_ellipse(bg, cx, by_px + 2, 64, 19, opacity=145)
        bg.alpha_composite(sp4, (cx - (NATIVE_SIZE * sc) // 2, sy))

        badge_bg = (214, 174, 94, 255) if kind == "ref" else ((84, 128, 206, 255) if kind == "ref2" else (64, 142, 122, 255))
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


def build_unified_html(all_groups: dict, out_paths: list, default_tab: str = "all"):
    data_json = json.dumps(all_groups, ensure_ascii=False, indent=2)
    html = f"""<!doctype html>
<html lang="ko">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width,initial-scale=1" />
<title>Astella · 이지스 16비트 도트 — 4방향(앞·뒤·좌·우) 통합 비교 뷰어</title>
<style>
  :root {{ --bg:#0d111c; --panel:#161d2e; --border:#2c3858; --gold:#e4be73; --mint:#38a888; --blue:#4e82d8; --slate:#5c6b92; --text:#f2efe7; --muted:#98a8c7; }}
  * {{ box-sizing:border-box; }}
  body {{ margin:0; font-family:'Malgun Gothic','Pretendard',system-ui,sans-serif; background:var(--bg); color:var(--text); padding:22px 26px 48px; }}
  header {{ border-bottom:1px solid var(--border); padding-bottom:14px; margin-bottom:16px; }}
  h1 {{ margin:0 0 6px; font-size:24px; color:var(--gold); }}
  .sub {{ color:var(--muted); font-size:13px; }}
  .tabs {{ display:flex; flex-wrap:wrap; gap:8px; margin-bottom:14px; }}
  .tab-btn {{ background:#1a2236; color:var(--text); border:1px solid #35476e; border-radius:10px; padding:9px 15px; font-size:13px; font-weight:700; cursor:pointer; }}
  .tab-btn:hover {{ border-color:var(--gold); }}
  .tab-btn.active {{ background:var(--gold); color:#151822; border-color:var(--gold); }}
  .controls {{ display:flex; flex-wrap:wrap; gap:12px; align-items:center; background:var(--panel); border:1px solid var(--border); border-radius:14px; padding:12px 16px; margin-bottom:20px; }}
  .ctrl-group {{ display:flex; align-items:center; gap:8px; padding-right:14px; border-right:1px solid var(--border); }}
  .ctrl-group:last-child {{ border-right:none; padding-right:0; }}
  .ctrl-label {{ font-size:12px; color:var(--muted); font-weight:600; }}
  button.opt {{ background:#202a42; color:var(--text); border:1px solid #384972; border-radius:8px; padding:6px 12px; font-size:12px; cursor:pointer; }}
  button.opt:hover {{ border-color:var(--gold); }}
  button.opt.active {{ background:var(--gold); color:#151822; border-color:var(--gold); font-weight:700; }}
  .section-title {{ font-size:16px; font-weight:700; color:var(--gold); margin:20px 0 12px; display:flex; align-items:center; gap:10px; }}
  .section-title:first-child {{ margin-top:4px; }}
  .grid {{ display:grid; grid-template-columns:repeat(auto-fit, minmax(265px, 1fr)); gap:16px; }}
  .card {{ background:var(--panel); border:1px solid var(--border); border-radius:16px; overflow:hidden; display:flex; flex-direction:column; }}
  .card.ref {{ border-color:var(--gold); }}
  .card.fav {{ border-color:var(--blue); }}
  .card.prev {{ border-color:var(--slate); }}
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
  img.px {{ image-rendering:pixelated; image-rendering:crisp-edges; position:relative; z-index:2; }}
  .badge {{ position:absolute; top:12px; left:12px; font-weight:800; font-size:12px; padding:4px 9px; border-radius:7px; z-index:3; background:var(--mint); color:#fff; }}
  .card.ref .badge {{ background:var(--gold); color:#151822; }}
  .card.fav .badge {{ background:var(--blue); color:#fff; }}
  .card.prev .badge {{ background:var(--slate); color:#eef2ff; }}
  .meta {{ padding:12px 15px 15px; }}
  .title {{ font-size:15px; font-weight:700; margin-bottom:4px; }}
  .tag {{ font-size:11.5px; color:#8ec0ff; font-weight:600; margin-bottom:5px; }}
  .desc {{ font-size:12px; color:var(--muted); line-height:1.45; }}
</style>
</head>
<body>
<header>
  <h1>ASTELLA · 이지스(Aegis) 16비트 도트 — 4방향(앞·뒤·좌·우) 통합 비교</h1>
  <div class="sub">네이티브 80×80 정사각 픽셀 RGBA 인라인 내장(다른 PC 단독 열기 완벽 지원) · 45°~50° 탑다운 · 카메라 미주시 · 비대칭 좌/우 장비 고증</div>
</header>

<div class="tabs">
  <button class="tab-btn" data-tab="west">왼쪽 바라보기 (WEST · W1~W5)</button>
  <button class="tab-btn" data-tab="east">오른쪽 바라보기 (EAST · E1~E5)</button>
  <button class="tab-btn" data-tab="north">뒷모습 전체 (NORTH · N0~N5)</button>
  <button class="tab-btn" data-tab="all">전체 4방향 한눈에 (17장)</button>
</div>

<div class="controls">
  <div class="ctrl-group">
    <span class="ctrl-label">배경</span>
    <button class="opt active" data-bg="bg-dark">어두운 성소</button>
    <button class="opt" data-bg="bg-aoe">붉은 보스 장판</button>
    <button class="opt" data-bg="bg-stone">밝은 석조</button>
    <button class="opt" data-bg="bg-checker">체커보드</button>
  </div>
  <div class="ctrl-group">
    <span class="ctrl-label">정수 배율</span>
    <button class="opt" data-scale="1">1× (80px)</button>
    <button class="opt" data-scale="2">2× (160px)</button>
    <button class="opt active" data-scale="3">3× (240px)</button>
    <button class="opt" data-scale="4">4× (320px)</button>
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

<div id="content"></div>

<script>
const GROUPS = {data_json};
let currentTab = '{default_tab}';
let bgCls = 'bg-dark', scale = 3, showShadow = true, showGuides = true;

function cardHtml(it, px) {{
  return `
    <div class="card ${{it.cls || ''}}">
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
    </div>
  `;
}}

function render() {{
  document.querySelectorAll('.tab-btn').forEach(b => b.classList.toggle('active', b.dataset.tab === currentTab));
  const px = 80 * scale;
  const content = document.getElementById('content');
  let sections = [];
  if (currentTab === 'west') {{
    sections = [
      {{ title: '기준 방향 (앞 SOUTH · 선택 뒤 N5 / N2)', items: GROUPS.refs }},
      {{ title: '왼쪽 바라보기 · WEST 5종 (W1~W5 — 가까운 쪽 왼팔 방패 & 리본)', items: GROUPS.west }},
    ];
  }} else if (currentTab === 'east') {{
    sections = [
      {{ title: '기준 방향 (앞 SOUTH · 선택 뒤 N5 / N2)', items: GROUPS.refs }},
      {{ title: '오른쪽 바라보기 · EAST 5종 (E1~E5 — 가까운 쪽 오른손 직검, 먼 쪽 왼팔 방패)', items: GROUPS.east }},
    ];
  }} else if (currentTab === 'north') {{
    sections = [
      {{ title: '확정 앞모습 (SOUTH) + 뒷모습 전체 (N0 기존 + N1~N5)', items: [GROUPS.refs[0], ...GROUPS.north] }},
    ];
  }} else {{
    sections = [
      {{ title: '1. 확정/선택 기준 (앞 SOUTH · 선호 뒤 N5 / N2)', items: GROUPS.refs }},
      {{ title: '2. 왼쪽 바라보기 · WEST 5종 (W1~W5)', items: GROUPS.west }},
      {{ title: '3. 오른쪽 바라보기 · EAST 5종 (E1~E5)', items: GROUPS.east }},
      {{ title: '4. 뒷모습 전체 · NORTH 6종 (N0 기존 + N1~N5)', items: GROUPS.north }},
    ];
  }}

  content.innerHTML = sections.map(sec => `
    <div class="section-title">${{sec.title}}</div>
    <div class="grid">${{sec.items.map(it => cardHtml(it, px)).join('')}}</div>
  `).join('');
}}

document.querySelectorAll('.tab-btn').forEach(b => b.addEventListener('click', () => {{ currentTab = b.dataset.tab; render(); }}));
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


def process_direction(specs: list, out_dir: Path, prefix: str):
    raw_dir = out_dir / "Raw"
    nat_dir = out_dir / "Native-80px"
    sc_dir = out_dir / "Scaled-6x-480px"
    for d in (raw_dir, nat_dir, sc_dir):
        d.mkdir(parents=True, exist_ok=True)

    built = []
    for s in specs:
        img_rgb = Image.open(s["source"]).convert("RGB")
        img_rgb.save(raw_dir / f"Aegis_16Bit_{prefix}_{s['id']}_Raw.png", format="PNG")

        nat_raw = sample_native_80px(img_rgb)
        nat_aligned, met = align_side_sprite(nat_raw, target_boot_y=74, target_cx=40)

        nat_path = nat_dir / f"Aegis_16Bit_{prefix}_{s['id']}.png"
        nat_aligned.save(nat_path, format="PNG")

        sc6 = nat_aligned.resize((NATIVE_SIZE * 6, NATIVE_SIZE * 6), Image.Resampling.NEAREST)
        sc_path = sc_dir / f"Aegis_16Bit_{prefix}_{s['id']}_6x.png"
        sc6.save(sc_path, format="PNG")

        print(f"[{s['id']}] headTopY={met['headTopY']} bootBottomY={met['bootBottomY']} bbox={met['bboxLogical']} shift={met['shiftApplied']}")
        built.append({
            **s,
            "sprite": nat_aligned,
            "native_path": nat_path,
            "metrics": met,
            "sha256": sha256_file(nat_path),
        })
    return built


def main():
    west_dir = ROOT / "West-5Variations"
    east_dir = ROOT / "East-5Variations"

    south = Image.open(SOUTH_NATIVE).convert("RGBA")
    n5_path = NORTH_DIR / "Aegis_16Bit_North_N5.png"
    n2_path = NORTH_DIR / "Aegis_16Bit_North_N2.png"
    n5 = Image.open(n5_path).convert("RGBA")

    west_items = process_direction(WEST_SPECS, west_dir, "West")
    east_items = process_direction(EAST_SPECS, east_dir, "East")

    west_sheet = west_dir / "Preview-Aegis-16Bit-West-5Variations.png"
    east_sheet = east_dir / "Preview-Aegis-16Bit-East-5Variations.png"

    e1_sprite = east_items[0]["sprite"]
    e1_path = east_items[0]["native_path"]

    build_side_sheet(
        "ASTELLA · 이지스 16비트 도트 — E1 기반 왼쪽 바라보기(WEST · W1~W5) 5종 비교",
        "확정 앞모습(SOUTH)·선택 오른쪽(E1) 바로 옆에서 카메라 각도·정수리·어깨·치마·발 일체감을 1:1 비교하세요",
        south, e1_sprite, west_items, west_sheet,
        ref2_meta={
            "id": "E1 ★",
            "title": "기준 · 선택 오른쪽 (E1)",
            "tag": "토대가 된 오른쪽 45°~50° 시안",
            "summary": "선택하신 오른쪽 E1 기준. W1~W5가 E1과 같은 카메라 각도·실루엣으로 자연스럽게 짝을 이루는지 비교하세요.",
        },
    )
    build_side_sheet(
        "ASTELLA · 이지스 16비트 도트 — 오른쪽 바라보기(EAST · E1~E5) 5종 비교",
        "확정 앞모습(SOUTH)·선호 뒷모습(N5)과 나란히 비교 · 비대칭 고증(가까운 오른손 직검 · 먼 왼팔 방패 전방) · 카메라 미주시",
        south, n5, east_items, east_sheet,
    )

    # Load north metadata for unified HTML
    north_manifest = json.loads((ROOT / "North-5Variations" / "manifest.json").read_text(encoding="utf-8"))
    north_cards = [
        {
            "id": "N0 (기존)",
            "title": "N0 · 최초 뒷모습 (1차 제작)",
            "tag": "기존 1차 뒷모습",
            "summary": "처음 제작한 뒷모습 시안.",
            "dataUri": png_data_uri(NORTH_N0_NATIVE),
            "cls": "prev",
        }
    ]
    for nv in north_manifest["variations"]:
        p = ROOT / "North-5Variations" / nv["native"]
        north_cards.append({
            "id": nv["id"] + (" ★" if nv["id"] in ("N2", "N5") else ""),
            "title": nv["title"],
            "tag": nv["tag"],
            "summary": nv["summary"],
            "dataUri": png_data_uri(p),
            "cls": "fav" if nv["id"] in ("N2", "N5") else "",
        })

    all_groups = {
        "refs": [
            {
                "id": "SOUTH",
                "title": "기준 · 확정 앞모습 (SOUTH)",
                "tag": "45° 탑다운 · 아래 정면(카메라 미주시)",
                "summary": "확정된 클래식 16비트 앞모습 기준.",
                "dataUri": png_data_uri(SOUTH_NATIVE),
                "cls": "ref",
            },
            {
                "id": "E1 ★",
                "title": "선택 오른쪽 · E1 (45°~50° 기준)",
                "tag": "오른쪽 확정 기준 (W1~W5 제작 토대)",
                "summary": "선택하신 오른쪽 E1 기준. W1~W5는 E1의 카메라 각도·실루엣을 토대로 제작되었습니다.",
                "dataUri": png_data_uri(e1_path),
                "cls": "fav",
            },
            {
                "id": "N5 ★",
                "title": "선호 뒷모습 · N5 (16비트 JRPG 페어)",
                "tag": "45° 탑다운 · 남색 곡선 치마",
                "summary": "선호 확인된 45° 탑다운 뒷모습 (W3·E3 페어 기준).",
                "dataUri": png_data_uri(n5_path),
                "cls": "fav",
            },
            {
                "id": "N2 ★",
                "title": "선호 뒷모습 · N2 (50° 급경사 압축)",
                "tag": "50° 탑다운 · 돔형 치마 압축",
                "summary": "선호 확인된 50° 탑다운 뒷모습 (W2·E2 페어 기준).",
                "dataUri": png_data_uri(n2_path),
                "cls": "fav",
            },
        ],
        "west": [
            {
                "id": it["id"],
                "title": it["title"],
                "tag": it["tag"],
                "summary": it["summary"],
                "dataUri": png_data_uri(it["native_path"]),
                "cls": "",
            }
            for it in west_items
        ],
        "east": [
            {
                "id": it["id"],
                "title": it["title"],
                "tag": it["tag"],
                "summary": it["summary"],
                "dataUri": png_data_uri(it["native_path"]),
                "cls": "",
            }
            for it in east_items
        ],
        "north": north_cards,
    }

    # Write unified HTML with smart default tab per folder!
    build_unified_html(all_groups, [ROOT / "index.html"], default_tab="all")
    build_unified_html(all_groups, [west_dir / "index.html"], default_tab="west")
    build_unified_html(all_groups, [east_dir / "index.html"], default_tab="east")
    build_unified_html(all_groups, [ROOT / "North-5Variations" / "index.html"], default_tab="north")

    # Save manifests for West & East
    for d, items, direction in [(west_dir, west_items, "west"), (east_dir, east_items, "east")]:
        m = {
            "schemaVersion": 1,
            "character": "이지스 (Aegis · 01_수호기사)",
            "direction": direction,
            "style": "Classic 16-Bit Compact Pixel Art (80x80 native)",
            "variations": [
                {
                    "id": it["id"],
                    "title": it["title"],
                    "tag": it["tag"],
                    "summary": it["summary"],
                    "native": f"Native-80px/{it['native_path'].name}",
                    "sha256": it["sha256"],
                    **it["metrics"],
                }
                for it in items
            ],
        }
        (d / "manifest.json").write_text(json.dumps(m, ensure_ascii=False, indent=2), encoding="utf-8")

    print("Done! West sheet:", west_sheet)
    print("Done! East sheet:", east_sheet)


if __name__ == "__main__":
    main()
