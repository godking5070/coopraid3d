import base64
import json
import hashlib
import shutil
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = Path(r"C:\Users\godki\orca\workspaces\Astella\Character-resource\Character-Production\Aegis-16Bit-Pixel")
OUT_DIR = ROOT / "Approved-4Dir"

NATIVE_SIZE = 80

APPROVED = [
    {
        "key": "south",
        "id": "SOUTH",
        "label": "정면 (SOUTH · 아래)",
        "tag": "확정 정면 · 중심 기준 (x=39.5, y=74)",
        "source": ROOT / "Native-80px" / "Aegis_16Bit_South_Idle.png",
        "filename": "Aegis_16Bit_South.png",
        "shift": (0, 0),
    },
    {
        "key": "east",
        "id": "EAST",
        "label": "오른쪽 (EAST · 45°~50° 직립)",
        "tag": "45°~50° 직립 · 옆구리 갑옷/치마 자락 통일 · 오른손 검",
        "source": ROOT / "Native-80px" / "Aegis_16Bit_East_Idle.png",
        "filename": "Aegis_16Bit_East.png",
        "shift": (0, 0),
        "slim": False,
    },
    {
        "key": "north",
        "id": "NORTH (N5)",
        "label": "뒷모습 (NORTH · N5)",
        "tag": "확정 뒷모습 · 전방(오른쪽 위) 검 + 중심 정렬",
        "source": ROOT / "North-5Variations" / "Native-80px" / "Aegis_16Bit_North_N5.png",
        "filename": "Aegis_16Bit_North.png",
        "shift": (-4, 0),
        "slim": False,
        "upright_sword": True,
    },
    {
        "key": "west",
        "id": "WEST",
        "label": "왼쪽 (WEST · 45°~50° 직립)",
        "tag": "45°~50° 직립 · 정중앙 왼팔·대형 방패 / 원경 오른손 검",
        "source": ROOT / "Native-80px" / "Aegis_16Bit_West_Idle.png",
        "filename": "Aegis_16Bit_West.png",
        "shift": (0, 0),
        "slim": False,
    },
]


def pixel_art_energy(arr, for_vertical=True, used_cols=None):
    h, w, _ = arr.shape
    rgb = arr[:, :, :3].astype(np.float32)
    a = arr[:, :, 3] > 0
    lum = 0.299 * rgb[:, :, 0] + 0.587 * rgb[:, :, 1] + 0.114 * rgb[:, :, 2]

    dx_l = np.zeros((h, w), dtype=np.float32)
    dx_r = np.zeros((h, w), dtype=np.float32)
    dy_u = np.zeros((h, w), dtype=np.float32)
    dy_d = np.zeros((h, w), dtype=np.float32)
    dx_l[:, 1:] = np.linalg.norm(rgb[:, 1:] - rgb[:, :-1], axis=-1)
    dx_r[:, :-1] = np.linalg.norm(rgb[:, :-1] - rgb[:, 1:], axis=-1)
    dy_u[1:, :] = np.linalg.norm(rgb[1:, :] - rgb[:-1, :], axis=-1)
    dy_d[:-1, :] = np.linalg.norm(rgb[:-1, :] - rgb[1:, :], axis=-1)

    energy = np.minimum(dx_l, dx_r) + 0.3 * np.minimum(dy_u, dy_d)

    if for_vertical:
        mid_rows = (np.arange(h)[:, None] >= 12) & (np.arange(h)[:, None] <= 66)
        energy = np.where(a, energy + 2.0, np.where(mid_rows, 350.0, 0.0))
        if used_cols is not None:
            energy += used_cols
    else:
        energy = np.where(a, energy + 2.0, 0.0)

    is_dark = a & (lum < 78.0)
    energy[is_dark] += 550.0
    p = np.pad(a, 1, mode="constant", constant_values=False)
    border = a & (~(p[:-2, 1:-1] & p[2:, 1:-1] & p[1:-1, :-2] & p[1:-1, 2:]))
    energy[border] += 700.0
    crown_slope = border & (np.arange(h)[:, None] <= 18)
    energy[crown_slope] += 500.0

    r, g, b = rgb[:, :, 0], rgb[:, :, 1], rgb[:, :, 2]
    is_skin = a & (r > 180) & (g > 125) & (g < 220) & (b > 95) & (b < 195) & ((r - b) > 35)
    is_eye_blue = a & (b > 130) & ((b - r) > 40) & (np.arange(h)[:, None] < 45)
    face = is_skin | is_eye_blue
    for _ in range(2):
        pf = np.pad(face, 1, mode="constant", constant_values=False)
        face = face | pf[:-2, 1:-1] | pf[2:, 1:-1] | pf[1:-1, :-2] | pf[1:-1, 2:]
    energy[face] += 5000.0

    is_gold = a & (r > 195) & (g > 155) & (b < 130)
    energy[is_gold] += 220.0
    boot_zone = a & (np.arange(h)[:, None] >= 67)
    energy[boot_zone] += 1500.0
    return energy


def carve_vertical(arr, n_seams):
    cur = arr.copy()
    used = np.zeros(cur.shape[:2], dtype=np.float32)
    for _ in range(n_seams):
        h, w, _ = cur.shape
        e = pixel_art_energy(cur, for_vertical=True, used_cols=used)
        dp = e.copy()
        back = np.zeros((h, w), dtype=np.int32)
        for y in range(1, h):
            for x in range(w):
                x0, x1 = max(0, x - 1), min(w, x + 2)
                best_rel = int(np.argmin(dp[y - 1, x0:x1]))
                dp[y, x] += dp[y - 1, x0 + best_rel]
                back[y, x] = x0 + best_rel
        x = int(np.argmin(dp[h - 1]))
        seam = np.zeros(h, dtype=np.int32)
        for y in range(h - 1, -1, -1):
            seam[y] = x
            x = back[y, x]
        nxt = np.zeros((h, w - 1, 4), dtype=np.uint8)
        nxt_used = np.zeros((h, w - 1), dtype=np.float32)
        for y in range(h):
            sx = seam[y]
            nxt[y, :sx] = cur[y, :sx]
            nxt[y, sx:] = cur[y, sx + 1:]
            row_u = np.delete(used[y], sx)
            for off in (-2, -1, 0, 1):
                ix = sx + off
                if 0 <= ix < w - 1:
                    row_u[ix] += 140.0 if off in (-1, 0) else 60.0
            nxt_used[y] = row_u
        cur = nxt
        used = nxt_used
    return cur


def carve_horizontal(arr, n_seams):
    t = np.transpose(arr, (1, 0, 2))
    cur = t.copy()
    for _ in range(n_seams):
        h, w, _ = cur.shape
        e = pixel_art_energy(cur, for_vertical=False)
        e[:, :14] += 10000.0
        e[:, 63:] += 10000.0
        dp = e.copy()
        back = np.zeros((h, w), dtype=np.int32)
        for y in range(1, h):
            for x in range(w):
                x0, x1 = max(0, x - 1), min(w, x + 2)
                best_rel = int(np.argmin(dp[y - 1, x0:x1]))
                dp[y, x] += dp[y - 1, x0 + best_rel]
                back[y, x] = x0 + best_rel
        x = 14 + int(np.argmin(dp[h - 1, 14:63]))
        seam = np.zeros(h, dtype=np.int32)
        for y in range(h - 1, -1, -1):
            seam[y] = x
            x = back[y, x]
        nxt = np.zeros((h, w - 1, 4), dtype=np.uint8)
        for y in range(h):
            sx = seam[y]
            nxt[y, :sx] = cur[y, :sx]
            nxt[y, sx:] = cur[y, sx + 1:]
        cur = nxt
    return np.transpose(cur, (1, 0, 2))


def slim_side_sprite(src_img: Image.Image, facing_left: bool = False) -> Image.Image:
    """Outline-preserving pixel-art slimming (-6px width, -2px height) + smooth crown curve,
    locked to South's exact center axis (x=39.5) and boot baseline (y=74)."""
    # Always carve in canonical right-facing orientation so East and West have 100% identical seam symmetry
    work = src_img.transpose(Image.Transpose.FLIP_LEFT_RIGHT) if facing_left else src_img
    arr = np.asarray(work.convert("RGBA"))
    carved = carve_horizontal(carve_vertical(arr, 6), 2)

    h, w, _ = carved.shape
    fg = carved[:, :, 3] > 0
    ys, xs = np.where(fg)
    med_x = int(round(np.median(xs)))
    by, _ = np.where(fg[:, max(0, med_x - 16) : min(w, med_x + 16)])
    cur_boot = int(by.max())
    r, g, b = carved[:, :, 0].astype(int), carved[:, :, 1].astype(int), carved[:, :, 2].astype(int)
    hair = fg & (np.minimum(np.minimum(r, g), b) > 155)
    hy, _ = np.where(hair & (np.arange(h)[:, None] < 25))
    htop = int(hy.min())
    _, dome_x = np.where(hair[htop : htop + 6, :])
    cx = (dome_x.min() + dome_x.max()) / 2.0
    # Center between head crown and grounded boot/torso (+2px in right-facing space, exact mirror in West)
    dx = int(round(39.5 - cx)) + 2
    dy = 74 - cur_boot

    canvas = np.zeros((NATIVE_SIZE, NATIVE_SIZE, 4), dtype=np.uint8)
    for y in range(h):
        ny = y + dy
        if 0 <= ny < NATIVE_SIZE:
            for x in range(w):
                nx = x + dx
                if 0 <= nx < NATIVE_SIZE:
                    canvas[ny, nx] = carved[y, x]

    # Smooth the 2px rear crown corner step on row 9 so the head dome is a smooth pixel-art oval
    # (y=9 left-most 2 dark outline pixels step neatly down to y=10)
    row9_fg = np.where(canvas[9, :, 3] > 0)[0]
    if len(row9_fg) >= 10:
        x_left = int(row9_fg[0])
        outline_col = canvas[9, x_left].copy()
        canvas[9, x_left] = (0, 0, 0, 0)
        canvas[9, x_left + 1] = (0, 0, 0, 0)
        canvas[10, x_left + 1] = outline_col
        canvas[10, x_left + 2] = outline_col
        if canvas[10, x_left - 1, 3] > 0 and canvas[11, x_left - 2, 3] == 0:
            canvas[10, x_left - 1] = (0, 0, 0, 0)

    out_img = Image.fromarray(canvas, mode="RGBA")
    if facing_left:
        # Mirror back to West and keep exact symmetry around x=39.5 (which FLIP_LEFT_RIGHT of 80px preserves!)
        out_img = out_img.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
    return out_img


def apply_north_upright_sword(n5_aligned: Image.Image) -> Image.Image:
    """Replace N5's backward-pointing downward sword with N4's physically accurate
    forward-pointing (up-right) 16-bit sword while keeping N5's body/hair/shield 100% intact."""
    n5 = np.asarray(n5_aligned.convert("RGBA")).copy()
    n4_raw = np.asarray(Image.open(ROOT / "North-5Variations" / "Native-80px" / "Aegis_16Bit_North_N4.png").convert("RGBA"))
    n4 = np.zeros_like(n4_raw)
    n4[:, :-2] = n4_raw[:, 2:]  # Exact dx=-2 alignment to center-aligned N5

    out = n5.copy()
    for y in range(54, 77):
        cut_x = 59 if y <= 65 else 57
        if y == 54:
            cut_x = 61
        elif y == 55:
            cut_x = 59
        elif y == 56:
            cut_x = 58
        elif y == 57:
            cut_x = 57
        out[y, cut_x:] = (0, 0, 0, 0)

    for y in range(34, 62):
        for x in range(56, 78):
            if n4[y, x, 3] == 0:
                continue
            if y <= 49:
                if out[y, x, 3] == 0 and x >= 62:
                    out[y, x] = n4[y, x]
            elif y <= 53:
                if (x >= 60 and out[y, x, 3] == 0) or (x >= 62):
                    out[y, x] = n4[y, x]
            else:
                if x >= 57:
                    if y >= 58 and x <= 57 and n5[y, x, 3] > 0:
                        continue
                    out[y, x] = n4[y, x]

    fg = out[:, :, 3] > 0
    visited = np.zeros_like(fg, dtype=bool)
    comps = []
    for y in range(NATIVE_SIZE):
        for x in range(NATIVE_SIZE):
            if fg[y, x] and not visited[y, x]:
                st = [(y, x)]
                visited[y, x] = True
                pts = []
                while st:
                    cy, cx = st.pop()
                    pts.append((cy, cx))
                    for dy in (-1, 0, 1):
                        for dx in (-1, 0, 1):
                            ny, nx = cy + dy, cx + dx
                            if 0 <= ny < NATIVE_SIZE and 0 <= nx < NATIVE_SIZE and fg[ny, nx] and not visited[ny, nx]:
                                visited[ny, nx] = True
                                st.append((ny, nx))
                comps.append(pts)
    if comps:
        largest = max(comps, key=len)
        keep = np.zeros_like(fg, dtype=bool)
        for py, px in largest:
            keep[py, px] = True
        out[~keep] = (0, 0, 0, 0)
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


def build_approved_sheet(sprites: list, out_path: Path):
    W, H = 1920, 1140
    bg = Image.new("RGBA", (W, H), (14, 18, 30, 255))
    draw = ImageDraw.Draw(bg)

    f_title = load_font(34, bold=True)
    f_sub = load_font(18, bold=False)
    f_card = load_font(22, bold=True)
    f_tag = load_font(15, bold=False)
    f_small = load_font(16, bold=True)
    f_badge = load_font(14, bold=True)

    draw.text((44, 28), "ASTELLA · 이지스(Aegis) 클래식 16비트 도트 — 4방향 한눈에 보기 (직립 · 오른손 검 / 왼팔 방패 정합)", fill=(244, 240, 228, 255), font=f_title)
    draw.text((44, 74), "네이티브 80×80 1× 무손실 정사각 픽셀 · 45°~50° 하이앵글 탑다운 · 직립 대기 · 발 피벗 y=74px (Unity 0.5, 0.075) 통일", fill=(168, 182, 210, 255), font=f_sub)

    # Row 1: 4 big showcase cards (4x = 320px)
    margin_x = 44
    gap = 20
    card_w = (W - margin_x * 2 - gap * 3) // 4  # 443
    r1_y, r1_h = 122, 492

    for i, (meta, spr) in enumerate(sprites):
        x = margin_x + i * (card_w + gap)
        draw.rounded_rectangle([x, r1_y, x + card_w, r1_y + r1_h], radius=18, fill=(24, 30, 48, 255), outline=(214, 174, 94, 255), width=2)
        floor_box = [x + 14, r1_y + 14, x + card_w - 14, r1_y + 402]
        draw.rounded_rectangle(floor_box, radius=12, fill=(32, 40, 62, 255), outline=(52, 64, 96, 255), width=1)
        for gy in range(r1_y + 54, r1_y + 400, 40):
            draw.line([(x + 16, gy), (x + card_w - 16, gy)], fill=(42, 52, 78, 135), width=1)
        for gx in range(x + 54, x + card_w - 16, 40):
            draw.line([(gx, r1_y + 16), (gx, r1_y + 400)], fill=(42, 52, 78, 135), width=1)

        sc = 4  # 320x320 exact integer
        sp4 = spr.resize((NATIVE_SIZE * sc, NATIVE_SIZE * sc), Image.Resampling.NEAREST)
        cx = x + card_w // 2
        sy = r1_y + 52
        hy_px = sy + 9 * sc
        by_px = sy + 74 * sc
        draw.line([(x + 18, hy_px), (x + card_w - 18, hy_px)], fill=(86, 224, 178, 95), width=1)
        draw.line([(x + 18, by_px), (x + card_w - 18, by_px)], fill=(255, 198, 92, 115), width=1)
        # Vertical center axis line (x=40.0 in 80px grid)
        draw.line([(cx, r1_y + 18), (cx, r1_y + 398)], fill=(120, 210, 255, 110), width=1)

        draw_shadow_ellipse(bg, cx, by_px + 2, 70, 20, opacity=145)
        bg.alpha_composite(sp4, (cx - (NATIVE_SIZE * sc) // 2, sy))

        draw.rounded_rectangle([x + 22, r1_y + 22, x + 132, r1_y + 50], radius=8, fill=(214, 174, 94, 255))
        draw.text((x + 32, r1_y + 26), meta["id"], fill=(20, 22, 30, 255), font=f_badge)

        draw.text((x + 20, r1_y + 416), meta["label"], fill=(248, 246, 240, 255), font=f_card)
        draw.text((x + 20, r1_y + 450), meta["tag"], fill=(154, 194, 248, 255), font=f_tag)

    # Row 2: 3 panels (Compass 4-way layout | In-game Dark Sanctuary 1x+2x | Red Boss AoE 2x)
    r2_y, r2_h = 644, 462
    p_gap = 20
    p1_w = 540
    p2_w = 646
    p3_w = W - margin_x * 2 - p_gap * 2 - p1_w - p2_w  # 646

    p1_x = margin_x
    p2_x = p1_x + p1_w + p_gap
    p3_x = p2_x + p2_w + p_gap

    s_map = {m["key"]: sp for m, sp in sprites}

    # Panel 1: Compass 4-way formation (N top, W left, E right, S bottom)
    draw.rounded_rectangle([p1_x, r2_y, p1_x + p1_w, r2_y + r2_h], radius=18, fill=(22, 26, 40, 255), outline=(72, 92, 134, 255), width=2)
    draw.text((p1_x + 20, r2_y + 16), "4방향 십자 배치 (회전 각도 일체감)", fill=(235, 198, 128, 255), font=f_small)
    # Subtle arena circle
    ccx, ccy = p1_x + p1_w // 2, r2_y + 244
    draw.ellipse([ccx - 196, ccy - 134, ccx + 196, ccy + 134], fill=(28, 35, 56, 255), outline=(64, 80, 120, 190), width=2)
    draw.line([(ccx - 180, ccy), (ccx + 180, ccy)], fill=(54, 68, 102, 130), width=1)
    draw.line([(ccx, ccy - 120), (ccx, ccy + 120)], fill=(54, 68, 102, 130), width=1)

    compass_positions = [
        ("north", ccx, ccy - 110, "NORTH"),
        ("west", ccx - 144, ccy + 2, "WEST"),
        ("east", ccx + 144, ccy + 2, "EAST"),
        ("south", ccx, ccy + 112, "SOUTH"),
    ]
    for key, px, py, lbl in compass_positions:
        sp2 = s_map[key].resize((160, 160), Image.Resampling.NEAREST)
        draw_shadow_ellipse(bg, px, py + 68, 34, 10, opacity=155)
        bg.alpha_composite(sp2, (px - 80, py - 80))

    # Panel 2: Dark Sanctuary in-game 2x & 1x lineup
    draw.rounded_rectangle([p2_x, r2_y, p2_x + p2_w, r2_y + r2_h], radius=18, fill=(20, 23, 36, 255), outline=(72, 92, 134, 255), width=2)
    draw.text((p2_x + 20, r2_y + 16), "어두운 성소 전장 · 실전 2× (160px) & 1× (80px)", fill=(168, 188, 224, 255), font=f_small)
    for i, (meta, spr) in enumerate(sprites):
        cx2 = p2_x + 92 + i * 154
        sp2 = spr.resize((160, 160), Image.Resampling.NEAREST)
        draw_shadow_ellipse(bg, cx2, r2_y + 224, 34, 10, opacity=155)
        bg.alpha_composite(sp2, (cx2 - 80, r2_y + 76))
        draw.text((cx2 - 22, r2_y + 244), meta["id"].split()[0], fill=(176, 190, 218, 255), font=f_tag)

        # 1x below
        draw_shadow_ellipse(bg, cx2, r2_y + 392, 17, 5, opacity=150)
        bg.alpha_composite(spr, (cx2 - 40, r2_y + 318))
    draw.text((p2_x + 20, r2_y + 422), "하단: Unity 투입 원본 1× (80×80px) 실제 픽셀 크기", fill=(142, 156, 186, 255), font=f_tag)

    # Panel 3: Red Boss AoE readability 2x lineup
    draw.rounded_rectangle([p3_x, r2_y, p3_x + p3_w, r2_y + r2_h], radius=18, fill=(22, 18, 28, 255), outline=(124, 62, 74, 255), width=2)
    aoe = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ad = ImageDraw.Draw(aoe)
    ad.ellipse([p3_x + 26, r2_y + 76, p3_x + p3_w - 26, r2_y + r2_h - 46], fill=(195, 32, 42, 108), outline=(255, 78, 88, 225), width=3)
    ad.ellipse([p3_x + 110, r2_y + 132, p3_x + p3_w - 110, r2_y + r2_h - 94], fill=(225, 42, 52, 72), outline=(255, 132, 120, 150), width=2)
    bg.alpha_composite(aoe)
    draw.text((p3_x + 20, r2_y + 16), "붉은 보스 장판(AoE) 위 4방향 시인성 테스트 (2× · 160px)", fill=(255, 162, 162, 255), font=f_small)
    for i, (meta, spr) in enumerate(sprites):
        cx3 = p3_x + 92 + i * 154
        sp2 = spr.resize((160, 160), Image.Resampling.NEAREST)
        draw_shadow_ellipse(bg, cx3, r2_y + 298, 34, 10, opacity=165)
        bg.alpha_composite(sp2, (cx3 - 80, r2_y + 150))
        draw.text((cx3 - 22, r2_y + 324), meta["id"].split()[0], fill=(255, 206, 206, 255), font=f_tag)

    bg.convert("RGB").save(out_path, quality=95)


def build_mobile_sheet(sprites: list, out_path: Path):
    """9:16 portrait mobile-friendly preview (1080x1920) with crisp integer scaling."""
    W, H = 1080, 1920
    bg = Image.new("RGBA", (W, H), (14, 18, 30, 255))
    draw = ImageDraw.Draw(bg)

    f_title = load_font(36, bold=True)
    f_sub = load_font(20, bold=False)
    f_card = load_font(24, bold=True)
    f_tag = load_font(17, bold=False)
    f_small = load_font(20, bold=True)
    f_badge = load_font(16, bold=True)

    draw.text((34, 24), "ASTELLA · 이지스 4방향 (모바일 세로 보기)", fill=(244, 240, 228, 255), font=f_title)
    draw.text((34, 72), "80×80 16비트 · 45°~50° 하이앵글 직립 · 오른손 검 / 왼팔 방패", fill=(168, 182, 210, 255), font=f_sub)

    # 2x2 big showcase cards (4x = 320px sprites, crisp nearest-neighbor)
    mx, gap = 34, 20
    card_w = (W - mx * 2 - gap) // 2  # 496
    card_h = 468
    grid_y0 = 118

    for i, (meta, spr) in enumerate(sprites):
        col = i % 2
        row = i // 2
        x = mx + col * (card_w + gap)
        y = grid_y0 + row * (card_h + gap)
        draw.rounded_rectangle([x, y, x + card_w, y + card_h], radius=18, fill=(24, 30, 48, 255), outline=(214, 174, 94, 255), width=2)
        stage_bot = y + 372
        draw.rounded_rectangle([x + 14, y + 14, x + card_w - 14, stage_bot], radius=12, fill=(32, 40, 62, 255), outline=(52, 64, 96, 255), width=1)
        for gy in range(y + 54, stage_bot, 40):
            draw.line([(x + 16, gy), (x + card_w - 16, gy)], fill=(42, 52, 78, 135), width=1)
        for gx in range(x + 54, x + card_w - 16, 40):
            draw.line([(gx, y + 16), (gx, stage_bot - 2)], fill=(42, 52, 78, 135), width=1)

        sc = 4  # 320x320 exact integer
        sp4 = spr.resize((NATIVE_SIZE * sc, NATIVE_SIZE * sc), Image.Resampling.NEAREST)
        cx = x + card_w // 2
        sy = y + 36
        hy_px = sy + 9 * sc
        by_px = sy + 74 * sc
        draw.line([(x + 18, hy_px), (x + card_w - 18, hy_px)], fill=(86, 224, 178, 100), width=1)
        draw.line([(x + 18, by_px), (x + card_w - 18, by_px)], fill=(255, 198, 92, 120), width=1)
        draw.line([(cx, y + 18), (cx, stage_bot - 4)], fill=(120, 210, 255, 115), width=1)

        draw_shadow_ellipse(bg, cx, by_px + 2, 70, 20, opacity=145)
        bg.alpha_composite(sp4, (cx - (NATIVE_SIZE * sc) // 2, sy))

        draw.rounded_rectangle([x + 22, y + 22, x + 138, y + 52], radius=8, fill=(214, 174, 94, 255))
        draw.text((x + 32, y + 26), meta["id"], fill=(20, 22, 30, 255), font=f_badge)

        draw.text((x + 20, y + 386), meta["label"], fill=(248, 246, 240, 255), font=f_card)
        short_tag = meta["tag"]
        draw.text((x + 20, y + 422), short_tag, fill=(154, 194, 248, 255), font=f_tag)

    s_map = {m["key"]: sp for m, sp in sprites}

    # Row 3 (y=1094..1484): Compass 4-way (left) | Red Boss AoE 2x2 (right)
    r3_y, r3_h = 1094, 390
    p1_x = mx
    p2_x = mx + card_w + gap

    # Panel 1: Compass
    draw.rounded_rectangle([p1_x, r3_y, p1_x + card_w, r3_y + r3_h], radius=18, fill=(22, 26, 40, 255), outline=(72, 92, 134, 255), width=2)
    draw.text((p1_x + 20, r3_y + 16), "4방향 십자 배치 (회전 일체감)", fill=(235, 198, 128, 255), font=f_small)
    ccx, ccy = p1_x + card_w // 2, r3_y + 216
    draw.ellipse([ccx - 180, ccy - 116, ccx + 180, ccy + 116], fill=(28, 35, 56, 255), outline=(64, 80, 120, 190), width=2)
    draw.line([(ccx - 166, ccy), (ccx + 166, ccy)], fill=(54, 68, 102, 130), width=1)
    draw.line([(ccx, ccy - 104), (ccx, ccy + 104)], fill=(54, 68, 102, 130), width=1)
    for key, px, py in [
        ("north", ccx, ccy - 92),
        ("west", ccx - 130, ccy + 2),
        ("east", ccx + 130, ccy + 2),
        ("south", ccx, ccy + 94),
    ]:
        sp2 = s_map[key].resize((160, 160), Image.Resampling.NEAREST)
        draw_shadow_ellipse(bg, px, py + 68, 34, 10, opacity=155)
        bg.alpha_composite(sp2, (px - 80, py - 80))

    # Panel 2: Red Boss AoE (2x2)
    draw.rounded_rectangle([p2_x, r3_y, p2_x + card_w, r3_y + r3_h], radius=18, fill=(22, 18, 28, 255), outline=(124, 62, 74, 255), width=2)
    aoe = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ad = ImageDraw.Draw(aoe)
    ad.ellipse([p2_x + 24, r3_y + 62, p2_x + card_w - 24, r3_y + r3_h - 24], fill=(195, 32, 42, 108), outline=(255, 78, 88, 225), width=3)
    ad.ellipse([p2_x + 92, r3_y + 112, p2_x + card_w - 92, r3_y + r3_h - 68], fill=(225, 42, 52, 72), outline=(255, 132, 120, 150), width=2)
    bg.alpha_composite(aoe)
    draw.text((p2_x + 20, r3_y + 16), "붉은 보스 장판(AoE) 시인성 (2×)", fill=(255, 162, 162, 255), font=f_small)
    for idx, (meta, spr) in enumerate(sprites):
        gx = p2_x + 138 + (idx % 2) * 220
        gy = r3_y + 138 + (idx // 2) * 150
        sp2 = spr.resize((160, 160), Image.Resampling.NEAREST)
        draw_shadow_ellipse(bg, gx, gy + 66, 34, 10, opacity=165)
        bg.alpha_composite(sp2, (gx - 80, gy - 80))

    # Row 4 (y=1504..1888): Dark Sanctuary full-width 2x + 1x lineup
    r4_y, r4_h = 1504, 384
    full_w = W - mx * 2
    draw.rounded_rectangle([mx, r4_y, mx + full_w, r4_y + r4_h], radius=18, fill=(20, 23, 36, 255), outline=(72, 92, 134, 255), width=2)
    draw.text((mx + 22, r4_y + 16), "어두운 성소 전장 · 실전 2× (160px) & 원본 1× (80px)", fill=(168, 188, 224, 255), font=f_small)
    for i, (meta, spr) in enumerate(sprites):
        cx4 = mx + 126 + i * 252
        sp2 = spr.resize((160, 160), Image.Resampling.NEAREST)
        draw_shadow_ellipse(bg, cx4, r4_y + 204, 34, 10, opacity=155)
        bg.alpha_composite(sp2, (cx4 - 80, r4_y + 58))
        draw.text((cx4 - 28, r4_y + 222), meta["id"].split()[0], fill=(176, 190, 218, 255), font=f_tag)

        draw_shadow_ellipse(bg, cx4, r4_y + 340, 17, 5, opacity=150)
        bg.alpha_composite(spr, (cx4 - 40, r4_y + 266))

    bg.convert("RGB").save(out_path, quality=95)


def build_approved_html(approved_entries: list, out_path: Path):
    data_json = json.dumps(approved_entries, ensure_ascii=False, indent=2)
    html = f"""<!doctype html>
<html lang="ko">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover" />
<title>Astella · 이지스(Aegis) 4방향 뷰어 (PC · 모바일 반응형)</title>
<style>
  :root {{ --bg:#0d111c; --panel:#161d2e; --border:#2c3858; --gold:#e4be73; --text:#f2efe7; --muted:#98a8c7; }}
  * {{ box-sizing:border-box; }}
  html {{ -webkit-text-size-adjust:100%; text-size-adjust:100%; overflow-x:hidden; }}
  body {{ margin:0 auto; max-width:1040px; font-family:'Malgun Gothic','Apple SD Gothic Neo','Pretendard',system-ui,sans-serif; background:var(--bg); color:var(--text); padding:12px 14px 36px; overflow-x:hidden; -webkit-tap-highlight-color:transparent; }}
  header {{ border-bottom:1px solid var(--border); padding-bottom:8px; margin-bottom:10px; }}
  h1 {{ margin:0 0 4px; font-size:18px; color:var(--gold); line-height:1.25; }}
  .sub {{ color:var(--muted); font-size:12px; line-height:1.35; }}
  .controls {{ display:flex; flex-wrap:wrap; gap:6px 10px; align-items:center; background:var(--panel); border:1px solid var(--border); border-radius:12px; padding:8px 10px; margin-bottom:12px; }}
  .ctrl-group {{ display:flex; flex-wrap:wrap; align-items:center; gap:5px; padding-right:8px; border-right:1px solid var(--border); }}
  .ctrl-group:last-child {{ border-right:none; padding-right:0; }}
  .ctrl-label {{ font-size:11px; color:var(--muted); font-weight:600; margin-right:2px; }}
  button {{ background:#202a42; color:var(--text); border:1px solid #384972; border-radius:7px; padding:5px 8px; font-size:11px; cursor:pointer; touch-action:manipulation; }}
  button:hover {{ border-color:var(--gold); }}
  button.active {{ background:var(--gold); color:#151822; border-color:var(--gold); font-weight:700; }}
  .grid4 {{ display:grid; grid-template-columns:repeat(4, minmax(0, 1fr)); gap:10px; margin-bottom:14px; }}
  .grid4.cols-1 {{ grid-template-columns:minmax(0, 1fr); }}
  .card {{ background:var(--panel); border:1.5px solid var(--gold); border-radius:12px; overflow:hidden; cursor:pointer; min-width:0; }}
  .stage {{ position:relative; padding:24px 6px 10px; display:flex; align-items:center; justify-content:center; overflow:hidden; }}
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
  .sprite-wrap {{ position:relative; display:flex; align-items:center; justify-content:center; max-width:100%; aspect-ratio:1/1; }}
  .ground-shadow {{ position:absolute; bottom:6%; width:46%; height:12%; border-radius:50%; background:radial-gradient(ellipse, rgba(6,10,20,.65) 0%, rgba(6,10,20,.3) 55%, transparent 78%); pointer-events:none; }}
  .guide-head, .guide-foot {{ position:absolute; left:0; right:0; height:1px; pointer-events:none; z-index:4; }}
  .guide-head {{ top:11.25%; border-top:1px dashed rgba(96,240,192,.75); }}
  .guide-foot {{ top:92.5%; border-top:1px dashed rgba(255,204,102,.85); }}
  .guide-center {{ position:absolute; top:0; bottom:0; left:50%; width:1px; border-left:1px dashed rgba(120,210,255,.8); pointer-events:none; z-index:4; }}
  img.px {{ image-rendering:pixelated; image-rendering:crisp-edges; position:relative; z-index:2; width:100%; height:100%; display:block; }}
  .badge {{ position:absolute; top:10px; left:10px; background:var(--gold); color:#151822; font-weight:800; font-size:11px; padding:3px 8px; border-radius:7px; z-index:3; }}
  .meta {{ padding:11px 13px 13px; }}
  .title {{ font-size:15px; font-weight:700; margin-bottom:4px; line-height:1.3; }}
  .tag {{ font-size:12px; color:#8ec0ff; font-weight:600; line-height:1.35; }}
  .turntable-box {{ background:var(--panel); border:1px solid var(--border); border-radius:16px; padding:16px 18px; display:flex; flex-wrap:wrap; align-items:center; justify-content:center; gap:20px; }}
  .tt-stage {{ width:min(100%, 300px); height:250px; border-radius:14px; border:1px solid var(--border); display:flex; align-items:center; justify-content:center; position:relative; }}
  .tt-info {{ flex:1; min-width:240px; }}
  .tt-info h2 {{ margin:0 0 8px; font-size:17px; color:var(--gold); }}
  .dir-pad {{ display:grid; grid-template-columns:repeat(3, minmax(72px, 92px)); gap:8px; margin-top:14px; }}
  .dir-pad button {{ min-height:42px; padding:9px 6px; font-weight:700; font-size:13px; }}
  .mobile-only {{ display:none; }}

  @media (max-width: 720px) {{
    .grid4 {{ grid-template-columns:repeat(2, minmax(0, 1fr)); }}
  }}
  @media (max-width: 640px) {{
    body {{ padding:8px 8px 28px; }}
    h1 {{ font-size:15px; }}
    .ctrl-group {{ border-right:none; padding-right:0; }}
    .grid4 {{ grid-template-columns:repeat(2, minmax(0, 1fr)); gap:8px; margin-bottom:12px; }}
    .grid4.cols-1 {{ grid-template-columns:minmax(0, 1fr); }}
    .card {{ border-radius:10px; }}
    .badge {{ top:6px; left:6px; font-size:10px; padding:2px 6px; }}
    .meta {{ padding:7px 9px 9px; }}
    .title {{ font-size:12.5px; }}
    .tag {{ font-size:10.5px; }}
    .turntable-box {{ padding:12px; gap:12px; }}
    .tt-stage {{ width:100%; height:190px; }}
    .tt-info {{ min-width:0; width:100%; text-align:center; }}
    .dir-pad {{ justify-content:center; grid-template-columns:repeat(3, minmax(72px, 1fr)); max-width:260px; margin:10px auto 0; }}
    .dir-pad button {{ min-height:40px; font-size:12px; }}
    .mobile-only {{ display:inline-flex; }}
  }}
</style>
</head>
<body>
<header>
  <h1>ASTELLA · 이지스(Aegis) 4방향 한눈에 보기</h1>
  <div class="sub">클래식 16비트 80×80 RGBA (인라인 내장) · 45°~50° 하이앵글 직립 · 오른손 검 / 왼팔 방패 정합 · PC/모바일 자동 대응</div>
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
    <button data-scale="4">4× (320px)</button>
  </div>
  <div class="ctrl-group mobile-only">
    <span class="ctrl-label">모바일 배열</span>
    <button class="active" data-cols="2">2×2 한눈에</button>
    <button data-cols="1">1열 크게</button>
  </div>
  <div class="ctrl-group">
    <label style="font-size:12px;display:flex;align-items:center;gap:6px;cursor:pointer;">
      <input id="shadowToggle" type="checkbox" checked /> 엔진 바닥 그림자
    </label>
    <label style="font-size:12px;display:flex;align-items:center;gap:6px;cursor:pointer;margin-left:8px;">
      <input id="guideToggle" type="checkbox" checked /> 중심축·정렬선
    </label>
  </div>
</div>

<div class="grid4" id="grid4"></div>

<div class="turntable-box">
  <div class="tt-stage stage bg-dark" id="ttStage">
    <span class="badge" id="ttBadge">SOUTH</span>
    <div class="sprite-wrap" id="ttWrap" style="width:200px;">
      <div class="ground-shadow" id="ttShadow"></div>
      <div class="guide-center" id="ttGuideC"></div>
      <div class="guide-foot" id="ttGuideF"></div>
      <img class="px" id="ttImg" alt="턴테이블" />
    </div>
  </div>
  <div class="tt-info">
    <h2>실시간 4방향 전환 테스트</h2>
    <div class="sub">카드를 탭하거나 아래 방향 버튼 · 자동 회전(PC: <b>WASD / 방향키</b>)으로 4방향 일체감을 바로 확인할 수 있습니다.</div>
    <div style="margin-top:12px;display:flex;gap:8px;flex-wrap:wrap;justify-content:inherit;">
      <button id="spinBtn" class="active">자동 360° 회전: ON</button>
    </div>
    <div class="dir-pad">
      <div></div><button data-dir="north">▲ 위 (N)</button><div></div>
      <button data-dir="west">◀ 왼 (W)</button><button data-dir="south">▼ 앞 (S)</button><button data-dir="east">▶ 오 (E)</button>
    </div>
  </div>
</div>

<script>
const APPROVED = {data_json};
const BY_KEY = Object.fromEntries(APPROVED.map(x => [x.key, x]));
const ORDER = ['south', 'east', 'north', 'west'];

const vw = window.innerWidth || 1024;
const isPhone = vw <= 640;
let bgCls = 'bg-dark', scale = vw <= 480 ? 1 : 2, mobileCols = 2, showShadow = true, showGuides = true;
let activeDir = 'south', spinning = true, spinIdx = 0;

function calcCardPx() {{
  const desired = 80 * scale;
  const cols = (mobileCols === 1 && window.innerWidth <= 640) ? 1 : ((window.innerWidth || 1024) <= 720 ? 2 : 4);
  const avail = Math.min(1040, window.innerWidth || 1024) - 36;
  const maxPerCell = Math.max(80, Math.floor(avail / cols) - 20);
  return Math.min(desired, maxPerCell);
}}

function syncScaleButtons() {{
  document.querySelectorAll('[data-scale]').forEach(b => b.classList.toggle('active', Number(b.dataset.scale) === scale));
}}

function renderGrid() {{
  const px = calcCardPx();
  const grid = document.getElementById('grid4');
  grid.classList.toggle('cols-1', mobileCols === 1);
  grid.innerHTML = APPROVED.map(it => `
    <div class="card" data-pick="${{it.key}}">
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
  grid.querySelectorAll('[data-pick]').forEach(card => card.addEventListener('click', () => {{
    spinning = false;
    const sb = document.getElementById('spinBtn');
    sb.textContent = '자동 360° 회전: OFF'; sb.classList.remove('active');
    setDir(card.dataset.pick);
  }}));
  const ttPx = Math.min(200, Math.max(120, px));
  const ttWrap = document.getElementById('ttWrap');
  ttWrap.style.width = ttPx + 'px';
  ttWrap.style.height = ttPx + 'px';
  document.getElementById('ttStage').className = 'tt-stage stage ' + bgCls;
  document.getElementById('ttShadow').style.opacity = showShadow ? 1 : 0;
  document.getElementById('ttGuideC').style.display = showGuides ? 'block' : 'none';
  document.getElementById('ttGuideF').style.display = showGuides ? 'block' : 'none';
  syncScaleButtons();
}}
window.addEventListener('resize', () => {{ renderGrid(); }});

function setDir(k) {{
  activeDir = k;
  const it = BY_KEY[k];
  document.getElementById('ttImg').src = it.dataUri;
  document.getElementById('ttBadge').textContent = it.id;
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

document.querySelectorAll('[data-bg]').forEach(b => b.addEventListener('click', () => {{
  document.querySelectorAll('[data-bg]').forEach(x => x.classList.remove('active'));
  b.classList.add('active'); bgCls = b.dataset.bg; renderGrid();
}}));
document.querySelectorAll('[data-scale]').forEach(b => b.addEventListener('click', () => {{
  scale = Number(b.dataset.scale); renderGrid();
}}));
document.querySelectorAll('[data-cols]').forEach(b => b.addEventListener('click', () => {{
  document.querySelectorAll('[data-cols]').forEach(x => x.classList.remove('active'));
  b.classList.add('active'); mobileCols = Number(b.dataset.cols);
  if (mobileCols === 1 && scale < 3) scale = 3;
  if (mobileCols === 2 && isPhone && scale > 2) scale = 2;
  renderGrid();
}}));
document.getElementById('shadowToggle').addEventListener('change', e => {{ showShadow = e.target.checked; renderGrid(); }});
document.getElementById('guideToggle').addEventListener('change', e => {{ showGuides = e.target.checked; renderGrid(); }});

renderGrid();
setDir('south');
</script>
</body>
</html>
"""
    out_path.write_text(html, encoding="utf-8")


def unify_shared_16bit_palette(raw_sprites: list, max_colors: int = 44) -> list:
    """Snap all 4 directions to a single shared classic 16-bit palette (<= 48 colors)
    using perceptual RGB-weighted k-means on foreground pixels (zero dithering, preserving
    rare accent colors such as blue iris & gold star)."""
    fg_pixels = []
    weights = []
    for sp in raw_sprites:
        arr = np.asarray(sp.convert("RGBA"))
        fg = arr[arr[:, :, 3] > 0][:, :3].astype(np.float32)
        if len(fg):
            fg_pixels.append(fg)
            # Boost weight on blue iris and warm skin/gold accents so small features never wash out
            r, g, b = fg[:, 0], fg[:, 1], fg[:, 2]
            w = np.ones(len(fg), dtype=np.float32)
            is_blue_eye = (b > 120) & ((b - r) > 35)
            is_skin = (r > 180) & (g > 120) & ((r - b) > 35) & (b > 90)
            w[is_blue_eye] = 18.0
            w[is_skin] = 4.0
            weights.append(w)

    all_px = np.vstack(fg_pixels)
    all_w = np.concatenate(weights)

    # Deterministic k-means++ initialization in perceptual RGB space (R*2, G*4, B*3 weights)
    scale = np.array([1.414, 2.0, 1.732], dtype=np.float32)
    pts = all_px * scale
    rng = np.random.default_rng(42)

    # Seed first centroid with darkest outline color
    lum = 0.299 * all_px[:, 0] + 0.587 * all_px[:, 1] + 0.114 * all_px[:, 2]
    centers = [pts[int(np.argmin(lum))]]
    min_d2 = np.sum((pts - centers[0]) ** 2, axis=1)
    for _ in range(1, max_colors):
        probs = min_d2 * all_w
        s = float(probs.sum())
        if s <= 1e-6:
            break
        idx = int(np.argmax(probs))  # deterministic farthest-point weighted seeding
        centers.append(pts[idx])
        d2 = np.sum((pts - centers[-1]) ** 2, axis=1)
        min_d2 = np.minimum(min_d2, d2)
    centers = np.array(centers, dtype=np.float32)

    for _ in range(25):
        # Assign each pixel to nearest center
        d2 = np.sum((pts[:, None, :] - centers[None, :, :]) ** 2, axis=2)
        labels = np.argmin(d2, axis=1)
        new_centers = centers.copy()
        for k in range(len(centers)):
            m = labels == k
            if np.any(m):
                w_k = all_w[m, None]
                new_centers[k] = np.sum(pts[m] * w_k, axis=0) / np.sum(w_k)
        if np.allclose(new_centers, centers, atol=0.1):
            break
        centers = new_centers

    palette_rgb = np.clip(np.round(centers / scale), 0, 255).astype(np.uint8)
    palette_scaled = palette_rgb.astype(np.float32) * scale

    quantized = []
    for sp in raw_sprites:
        arr = np.asarray(sp.convert("RGBA")).copy()
        a_mask = arr[:, :, 3] > 0
        fg = arr[a_mask][:, :3].astype(np.float32) * scale
        d2 = np.sum((fg[:, None, :] - palette_scaled[None, :, :]) ** 2, axis=2)
        nearest = np.argmin(d2, axis=1)
        arr[a_mask, :3] = palette_rgb[nearest]
        quantized.append(Image.fromarray(arr, mode="RGBA"))
    return quantized, len(palette_rgb)


def main():
    nat_dir = OUT_DIR / "Native-80px"
    sc_dir = OUT_DIR / "Scaled-6x-480px"
    nat_dir.mkdir(parents=True, exist_ok=True)
    sc_dir.mkdir(parents=True, exist_ok=True)

    raw_sprites = []
    for item in APPROVED:
        src_spr = Image.open(item["source"]).convert("RGBA")
        if item.get("slim"):
            spr = slim_side_sprite(src_spr, facing_left=(item["key"] == "west"))
        else:
            dx, dy = item.get("shift", (0, 0))
            if dx != 0 or dy != 0:
                spr = Image.new("RGBA", (NATIVE_SIZE, NATIVE_SIZE), (0, 0, 0, 0))
                spr.alpha_composite(src_spr, (dx, dy))
            else:
                spr = src_spr
            if item.get("upright_sword"):
                spr = apply_north_upright_sword(spr)
        raw_sprites.append(spr)

    unified_sprites, palette_size = unify_shared_16bit_palette(raw_sprites, max_colors=40)

    sprites = []
    manifest_dirs = []
    html_entries = []

    sheet = Image.new("RGBA", (NATIVE_SIZE * 4, NATIVE_SIZE), (0, 0, 0, 0))

    for idx, (item, spr) in enumerate(zip(APPROVED, unified_sprites)):
        dst_nat = nat_dir / item["filename"]
        spr.save(dst_nat, format="PNG")
        sheet.alpha_composite(spr, (idx * NATIVE_SIZE, 0))

        dst_6x = sc_dir / item["filename"].replace(".png", "_6x.png")
        spr.resize((NATIVE_SIZE * 6, NATIVE_SIZE * 6), Image.Resampling.NEAREST).save(dst_6x, format="PNG")

        sprites.append((item, spr))
        manifest_dirs.append({
            "key": item["key"],
            "id": item["id"],
            "label": item["label"],
            "tag": item["tag"],
            "native": f"Native-80px/{item['filename']}",
            "scaled6x": f"Scaled-6x-480px/{dst_6x.name}",
            "sha256": sha256_file(dst_nat),
        })
        html_entries.append({
            "key": item["key"],
            "id": item["id"],
            "label": item["label"],
            "tag": item["tag"],
            "dataUri": png_data_uri(dst_nat),
        })

    sheet_path = nat_dir / "Aegis_16Bit_4Dir_Sheet.png"
    sheet.save(sheet_path, format="PNG")

    preview_path = OUT_DIR / "Preview-Aegis-16Bit-4Dir-Approved.png"
    build_approved_sheet(sprites, preview_path)

    mobile_preview_path = OUT_DIR / "Preview-Aegis-16Bit-4Dir-Mobile.png"
    build_mobile_sheet(sprites, mobile_preview_path)

    build_approved_html(html_entries, OUT_DIR / "index.html")
    # Also place a convenient copy at ROOT/approved-4dir.html
    build_approved_html(html_entries, ROOT / "approved-4dir.html")

    manifest = {
        "schemaVersion": 1,
        "character": {
            "id": "job.aegis-paladin",
            "name": "이지스 (01_수호기사)",
            "style": "Classic 16-Bit Compact Pixel Art",
        },
        "previews": {
            "desktop": "Preview-Aegis-16Bit-4Dir-Approved.png",
            "mobilePortrait": "Preview-Aegis-16Bit-4Dir-Mobile.png",
            "html": "index.html",
        },
        "selection": {
            "south": "Aegis_16Bit_South_Idle.png",
            "east": "Aegis_16Bit_East_Idle.png (45-50deg overhead upright, right-hand sword near / left-arm shield far)",
            "north": "N5 (forward up-right sword)",
            "west": "Aegis_16Bit_West_Idle.png (45-50deg overhead upright, left-arm shield & ribbon near / right-hand sword far)",
        },
        "unityImport": {
            "sheet": "Native-80px/Aegis_16Bit_4Dir_Sheet.png",
            "sheetSizePx": [320, 80],
            "gridCellSizePx": [80, 80],
            "order": ["south", "east", "north", "west"],
            "pivotTopLeftPx": [40, 74],
            "pivotUnityNormalized": [0.5, 0.075],
            "filterMode": "Point (no filter)",
            "compression": "None",
            "pixelsPerUnitRecommended": 64,
            "shared16BitPaletteColors": palette_size,
            "sheetSha256": sha256_file(sheet_path),
        },
        "directions": manifest_dirs,
    }
    (OUT_DIR / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    print("Done! Preview:", preview_path)
    print("Done! Mobile Preview:", mobile_preview_path)
    print("Done! Sheet:", sheet_path)


if __name__ == "__main__":
    main()
