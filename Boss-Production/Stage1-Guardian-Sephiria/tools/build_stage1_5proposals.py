"""
Extract & Compare 5 Distinct Pixel-Art Proposals for Stage 1 Boss ("마을 수호 석상" — Normal & Hard Gargoyle).
Pipeline:
  1. Clean chroma-key (#00FF00) flood-fill + interior hole removal + green fringe despilling (zero halo!)
  2. Crisp native pixel-grid snapping onto unified 96x96 RGBA canvas (foot baseline y=86, Unity pivot 0.5, 0.104)
  3. Clean palette quantization (<= 28 crisp colors, zero noisy gradients) + optional Sephiria #231d2c 1px outline polish
  4. Generates:
     - Native-96px/*.png & Scaled-3x/*.png
     - Preview-Stage1-5Proposals-Comparison.png (with 1:1 scale comparison beside real 24x24 Sephiria heroes!)
     - index.html & proposals-5styles.html (self-contained interactive comparison viewer)
     - proposals_manifest.json
"""
from __future__ import annotations

import base64
import io
import json
from collections import deque
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont

REPO_ROOT = Path(__file__).resolve().parents[3]
STAGE1_ROOT = REPO_ROOT / "Boss-Production" / "Stage1-Guardian-Sephiria"
OUT_ROOT = STAGE1_ROOT / "Proposals-5Styles"
RAW_DIR = OUT_ROOT / "Raw"
NAT_DIR = OUT_ROOT / "Native-96px"
SC3_DIR = OUT_ROOT / "Scaled-3x"
CHAR_SEPH_ROOT = Path(r"C:\Users\godki\orca\workspaces\Astella\Character-resource\Character-Production\Playable12-Sephiria-Tiny")
CONCEPT_REF_DIR = Path(r"C:\Users\godki\.gemini\antigravity-cli\brain\0c8a3478-426a-4c3e-8d70-fe7b7a8ba5f8\scratch\boss-ref")

CANVAS = 96
FOOT_X = 48
FOOT_Y = 86
SEPH_OUT = (35, 29, 44, 255)  # #231d2c

PROPOSALS = [
    {
        "num": "01",
        "slug": "01_sephiria_chibi",
        "title": "시안 1 · 정통 세피리아 치비 콜로서스",
        "en": "Authentic Sephiria Chibi Colossus",
        "tag": "세피리아 정합 · 추천",
        "desc": "2.5등신 묵직한 치비-콜로서스 비율 · 팀호레이(세피리아/던그리드) 감성의 쫀득한 픽셀 클러스터와 친근하면서도 묵직한 보스 실루엣",
        "normal_h": 50, "hard_h": 62, "max_w": 88, "colors": 26,
    },
    {
        "num": "02",
        "slug": "02_classic_16bit",
        "title": "시안 2 · 영웅 등신대 클래식 16비트 석상",
        "en": "Heroic Classic 16-Bit JRPG Statue",
        "tag": "원화 비율 충실",
        "desc": "원화(p1-s1)의 4등신 웅장한 영웅 석상 비율과 콘트라포스토 자세를 16비트 JRPG 보스 도트로 정교하게 구현",
        "normal_h": 60, "hard_h": 68, "max_w": 90, "colors": 30,
    },
    {
        "num": "03",
        "slug": "03_arcade_golem",
        "title": "시안 3 · 중후한 아케이드 고딕 골렘",
        "en": "Heavy Arcade Gothic Stone Golem",
        "tag": "석재 질감 · 중량감",
        "desc": "넓은 성채형 어깨와 깊이 새긴 석재 균열·강한 림라이트로 거대 석상의 압도적 질량감을 강조한 하이엔드 아케이드 스타일",
        "normal_h": 58, "hard_h": 68, "max_w": 90, "colors": 30,
    },
    {
        "num": "04",
        "slug": "04_royal_astral",
        "title": "시안 4 · 로얄 성광 백자 석상",
        "en": "Royal Astral-Gilded Sanctuary Statue",
        "tag": "전장 시인성 최상",
        "desc": "아스텔라 고유의 백자 아이보리·사파이어 남색·찬란한 금장 별빛 하이라이트를 극대화해 어두운 레이드 전장에서도 선명하게 돋보이는 스타일",
        "normal_h": 56, "hard_h": 66, "max_w": 90, "colors": 28,
    },
    {
        "num": "05",
        "slug": "05_compact_indie",
        "title": "시안 5 · 컴팩트 2.2배율 인디 액션 보스",
        "en": "Compact Indie Action Mini-Colossus",
        "tag": "초간결 · 극강 가독성",
        "desc": "24×24 플레이어와 가장 촘촘하게 어우러지는 컴팩트 42~52px 도트 밀도 · 불필요한 디테일을 덜어낸 깔끔한 인디 액션 보스",
        "normal_h": 44, "hard_h": 54, "max_w": 84, "colors": 22,
    },
]


def load_font(size: int, bold: bool = False):
    for p in (
        [r"C:\Windows\Fonts\malgunbd.ttf", r"C:\Windows\Fonts\segoeui.ttf"]
        if bold
        else [r"C:\Windows\Fonts\malgun.ttf", r"C:\Windows\Fonts\segoeui.ttf"]
    ):
        if Path(p).exists():
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def png_b64(im: Image.Image) -> str:
    buf = io.BytesIO()
    im.save(buf, format="PNG", optimize=True)
    return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode("ascii")


def detect_green_bg(rgb: np.ndarray) -> np.ndarray:
    """Clean border flood-fill + interior green chroma hole removal + 1px fringe cleanup."""
    h, w, _ = rgb.shape
    r = rgb[:, :, 0].astype(np.float32)
    g = rgb[:, :, 1].astype(np.float32)
    b = rgb[:, :, 2].astype(np.float32)

    corners = np.concatenate([
        rgb[:16, :16].reshape(-1, 3),
        rgb[:16, -16:].reshape(-1, 3),
        rgb[-16:, :16].reshape(-1, 3),
        rgb[-16:, -16:].reshape(-1, 3),
    ], axis=0).astype(np.float32)
    bg_r, bg_g, bg_b = np.median(corners, axis=0)
    dist = np.sqrt((r - bg_r) ** 2 + (g - bg_g) ** 2 + (b - bg_b) ** 2)

    excess = g - np.maximum(r, b)
    cand = ((excess > 22.0) & (g > 85.0)) | ((dist < 76.0) & (excess > 12.0)) | (dist < 42.0)
    strict_inner = (excess > 40.0) & (g > 120.0) & (dist < 115.0)

    bg = np.zeros((h, w), dtype=bool)
    q = deque()
    for x in range(w):
        if cand[0, x]:
            bg[0, x] = True; q.append((0, x))
        if cand[h - 1, x] and not bg[h - 1, x]:
            bg[h - 1, x] = True; q.append((h - 1, x))
    for y in range(h):
        if cand[y, 0] and not bg[y, 0]:
            bg[y, 0] = True; q.append((y, 0))
        if cand[y, w - 1] and not bg[y, w - 1]:
            bg[y, w - 1] = True; q.append((y, w - 1))

    while q:
        cy, cx = q.popleft()
        for dy, dx in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            ny, nx = cy + dy, cx + dx
            if 0 <= ny < h and 0 <= nx < w and not bg[ny, nx] and cand[ny, nx]:
                bg[ny, nx] = True
                q.append((ny, nx))

    bg = bg | strict_inner

    # 2 passes of 1px green fringe cleanup
    for thresh in (12.0, 16.0):
        p = np.pad(bg, 1, mode="constant", constant_values=True)
        adj = p[:-2, 1:-1] | p[2:, 1:-1] | p[1:-1, :-2] | p[1:-1, 2:]
        fringe = (~bg) & adj & (excess > thresh) & (g > 75.0)
        bg = bg | fringe

    return bg


def keep_main_components(fg: np.ndarray, min_ratio: float = 0.008) -> np.ndarray:
    """Drop stray dust/text artifacts far from the main boss body while keeping detached parts if substantial."""
    h, w = fg.shape
    visited = np.zeros_like(fg)
    comps = []
    for y in range(h):
        for x in range(w):
            if fg[y, x] and not visited[y, x]:
                q = deque([(y, x)])
                visited[y, x] = True
                pts = []
                while q:
                    cy, cx = q.popleft()
                    pts.append((cy, cx))
                    for dy, dx in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                        ny, nx = cy + dy, cx + dx
                        if 0 <= ny < h and 0 <= nx < w and fg[ny, nx] and not visited[ny, nx]:
                            visited[ny, nx] = True
                            q.append((ny, nx))
                comps.append(pts)
    if not comps:
        return fg
    comps.sort(key=len, reverse=True)
    max_len = len(comps[0])
    out = np.zeros_like(fg)
    for pts in comps:
        if len(pts) >= max(40, int(max_len * min_ratio)):
            for cy, cx in pts:
                out[cy, cx] = True
    return out


def extract_clean_boss_sprite(
    raw_path: Path,
    target_h: int,
    max_w: int = 90,
    max_colors: int = 28,
) -> Image.Image:
    """
    Extract raw AI pixel art onto crisp 96x96 RGBA pixel grid:
      - Zero green chroma bleed / fringe
      - Block-median RGB sampling per target pixel cell (sharp pixel art, zero muddy blur!)
      - Clean limited palette + crisp 1px #231d2c outer outline enforcement
      - Ground baseline locked to FOOT_Y=86, horizontally centered at FOOT_X=48
    """
    im = Image.open(raw_path).convert("RGB")
    rgb = np.array(im)
    bg = detect_green_bg(rgb)
    fg = keep_main_components(~bg)

    ys, xs = np.where(fg)
    if len(xs) == 0:
        return Image.new("RGBA", (CANVAS, CANVAS), (0, 0, 0, 0))

    y0, y1 = int(ys.min()), int(ys.max()) + 1
    x0, x1 = int(xs.min()), int(xs.max()) + 1
    crop_rgb = rgb[y0:y1, x0:x1].copy()
    crop_fg = fg[y0:y1, x0:x1]

    # Despill any residual green sheen on foreground boundary pixels
    p = np.pad(~crop_fg, 1, mode="constant", constant_values=True)
    adj_bg = p[:-2, 1:-1] | p[2:, 1:-1] | p[1:-1, :-2] | p[1:-1, 2:]
    bd = crop_fg & adj_bg
    if np.any(bd):
        r_b = crop_rgb[:, :, 0]
        g_b = crop_rgb[:, :, 1]
        b_b = crop_rgb[:, :, 2]
        cap = np.maximum(r_b, b_b)
        crop_rgb[:, :, 1][bd] = np.minimum(g_b[bd], cap[bd])

    ch, cw = crop_fg.shape
    scale = target_h / max(ch, 1)
    if cw * scale > max_w:
        scale = max_w / max(cw, 1)
    nw = max(12, int(round(cw * scale)))
    nh = max(12, int(round(ch * scale)))

    # Crisp pixel-cell sampling: center-weighted median of opaque pixels inside each cell!
    out_arr = np.zeros((nh, nw, 4), dtype=np.uint8)
    for ty in range(nh):
        sy0 = int(round(ty * ch / nh))
        sy1 = max(sy0 + 1, int(round((ty + 1) * ch / nh)))
        for tx in range(nw):
            sx0 = int(round(tx * cw / nw))
            sx1 = max(sx0 + 1, int(round((tx + 1) * cw / nw)))
            cell_fg = crop_fg[sy0:sy1, sx0:sx1]
            cov = float(cell_fg.mean())
            if cov >= 0.44:
                cell_rgb = crop_rgb[sy0:sy1, sx0:sx1][cell_fg]
                # Prefer median color (preserves crisp flat pixel clusters without blurring edges!)
                med = np.median(cell_rgb, axis=0)
                # Snap to actual nearest pixel in cell to avoid interpolated mud
                d2 = np.sum((cell_rgb.astype(np.float32) - med) ** 2, axis=1)
                best = cell_rgb[int(np.argmin(d2))]
                out_arr[ty, tx, :3] = best
                out_arr[ty, tx, 3] = 255

    # Remove isolated 1px speckles on the low-res grid
    m = out_arr[:, :, 3] > 0
    pm = np.pad(m, 1, mode="constant", constant_values=False)
    nbr_cnt = pm[:-2, 1:-1].astype(int) + pm[2:, 1:-1].astype(int) + pm[1:-1, :-2].astype(int) + pm[1:-1, 2:].astype(int)
    out_arr[m & (nbr_cnt == 0)] = 0

    # Quantize foreground colors cleanly (zero dithering!) so sprite has crisp indie palette discipline
    fg_m = out_arr[:, :, 3] > 0
    if np.any(fg_m):
        fg_rgb_img = Image.fromarray(out_arr[:, :, :3], "RGB")
        # Build clean palette only from foreground pixels
        pts = out_arr[:, :, :3][fg_m]
        strip = Image.fromarray(pts.reshape(1, -1, 3), "RGB")
        pal_strip = strip.quantize(colors=max_colors, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
        q_pts = np.array(pal_strip.convert("RGB")).reshape(-1, 3)
        out_arr[:, :, :3][fg_m] = q_pts

    # Despill any stray bright green pixels after quantization
    fg_m = out_arr[:, :, 3] > 0
    r_q = out_arr[:, :, 0].astype(np.int16)
    g_q = out_arr[:, :, 1].astype(np.int16)
    b_q = out_arr[:, :, 2].astype(np.int16)
    greenish = fg_m & ((g_q - np.maximum(r_q, b_q)) > 18) & (g_q > 90)
    out_arr[greenish] = 0

    # Place onto unified 96x96 canvas with ground baseline locked at FOOT_Y=86
    canvas = np.zeros((CANVAS, CANVAS, 4), dtype=np.uint8)
    # Trim again after speckle removal
    ys2, xs2 = np.where(out_arr[:, :, 3] > 0)
    if len(xs2) == 0:
        return Image.fromarray(canvas, "RGBA")
    sub = out_arr[int(ys2.min()):int(ys2.max()) + 1, int(xs2.min()):int(xs2.max()) + 1]
    sh, sw = sub.shape[:2]
    ox = max(1, min(CANVAS - sw - 1, FOOT_X - sw // 2))
    oy = max(1, min(CANVAS - sh - 1, FOOT_Y - sh))
    canvas[oy:oy + sh, ox:ox + sw] = sub

    # Subtle 1px outer silhouette polish: only add #231d2c where exterior edge pixel is bright (missing outline)
    fg_c = canvas[:, :, 3] > 0
    lum = (canvas[:, :, 0].astype(np.float32) + canvas[:, :, 1] + canvas[:, :, 2]) / 3.0
    pc = np.pad(fg_c, 1, mode="constant", constant_values=False)
    # Check 4-connected neighbors of transparent pixels
    nbr_fg = pc[:-2, 1:-1] | pc[2:, 1:-1] | pc[1:-1, :-2] | pc[1:-1, 2:]
    # Check if adjacent foreground pixel is bright (> 92) — if so, wrap with crisp #231d2c outline!
    bright_fg = fg_c & (lum > 92.0)
    pb = np.pad(bright_fg, 1, mode="constant", constant_values=False)
    adj_bright = pb[:-2, 1:-1] | pb[2:, 1:-1] | pb[1:-1, :-2] | pb[1:-1, 2:]
    add_out = (~fg_c) & nbr_fg & adj_bright
    canvas[add_out] = SEPH_OUT

    return Image.fromarray(canvas, "RGBA")


def load_reference_heroes() -> list[tuple[str, Image.Image]]:
    specs = [
        ("01_guardian",      "front_right"),
        ("04_chronomancer",  "front_right"),
        ("08_dragon_lancer", "front_left"),
        ("11_nebula_mage",   "front_left"),
    ]
    out = []
    for slug, dk in specs:
        fp = CHAR_SEPH_ROOT / slug / "Native-24px" / f"{slug}_{dk}.png"
        if fp.exists():
            out.append((slug, Image.open(fp).convert("RGBA")))
    return out


def make_plaza_strip(norm_im: Image.Image, hard_im: Image.Image, heroes: list[tuple[str, Image.Image]]) -> Image.Image:
    """Render 1:1 pixel-scale mini plaza battle diorama (224x90 native -> 2x 448x180, zero crop!) comparing 24px heroes vs 96px bosses."""
    sw, sh = 224, 90
    bg = np.zeros((sh, sw, 4), dtype=np.uint8)
    GRASS_D = (74, 108, 66, 255)
    PAVE_L  = (158, 152, 146, 255)
    PAVE_M  = (136, 130, 126, 255)
    PAVE_O  = (88, 82, 86, 255)
    bg[:, :] = GRASS_D
    for y in range(6, sh - 6):
        for x in range(6, sw - 6):
            tx = (x + (5 if (y // 8) % 2 else 0)) % 10
            ty = y % 8
            bg[y, x] = PAVE_O if (tx == 0 or ty == 0) else (PAVE_L if tx <= 2 else PAVE_M)
    frame = Image.fromarray(bg, "RGBA")
    draw = ImageDraw.Draw(frame)

    # Normal at x=72, Hard at x=156 (baseline y=79 -> full headroom for 68px tall winged Hard!)
    by = 79
    draw.ellipse([72 - 22, by - 4, 72 + 22, by + 4], fill=(60, 56, 62, 175))
    draw.ellipse([156 - 26, by - 5, 156 + 26, by + 4], fill=(60, 56, 62, 175))
    frame.alpha_composite(norm_im, (72 - FOOT_X, by - FOOT_Y))
    frame.alpha_composite(hard_im, (156 - FOOT_X, by - FOOT_Y))

    hspots = [(20, 81), (38, 85), (112, 84), (206, 81)]
    for i, (_slug, him) in enumerate(heroes[:4]):
        hx, hy = hspots[i]
        draw.ellipse([hx - 5, hy - 1, hx + 5, hy + 2], fill=(60, 56, 62, 180))
        frame.alpha_composite(him, (hx - 12, hy - 21))

    return frame.resize((sw * 2, sh * 2), Image.Resampling.NEAREST)


def build_comparison_sheet(results: list[dict], heroes: list[tuple[str, Image.Image]]):
    f_title = load_font(22, bold=True)
    f_sub   = load_font(13, bold=False)
    f_name  = load_font(16, bold=True)
    f_tag   = load_font(12, bold=True)
    f_sm    = load_font(12, bold=False)

    W = 1280
    row_h = 264
    top_h = 186
    H = top_h + len(results) * (row_h + 12) + 20
    img = Image.new("RGBA", (W, H), (18, 22, 26, 255))
    draw = ImageDraw.Draw(img)

    draw.text((22, 14), "ASTELLA · 1스테이지 보스 「마을 수호 석상」 픽셀아트 5종 시안 비교 (노멀 + 하드)", fill=(246, 214, 128, 255), font=f_title)
    draw.text((22, 46), "공식 원화(p1-s1-normal / p1-s1-hard) 충실 재현 · 24×24 세피리아 플레이어와 1:1 픽셀 밀도 인게임 비율 즉시 비교", fill=(168, 202, 178, 255), font=f_sub)

    # Top Reference Strip: Official Concept Art + Previous v0 Baseline
    draw.rounded_rectangle([20, 74, W - 20, top_h - 10], radius=10, fill=(28, 34, 42, 255), outline=(74, 88, 108, 255))
    draw.text((34, 86), "공식 원화 기준 (Reference)", fill=(244, 214, 128, 255), font=f_tag)
    draw.text((34, 108), "좌: 노멀 (돌봉 + 마을 문장 방패)\n우: 하드 (태엽 코어 + 가고일 날개)", fill=(184, 198, 212, 255), font=f_sm)

    ref_n = CONCEPT_REF_DIR / "p1-s1-normal.png"
    ref_h = CONCEPT_REF_DIR / "p1-s1-hard.png"
    if ref_n.exists():
        rn = Image.open(ref_n).convert("RGB")
        rn = rn.crop((0, 0, int(rn.width * 0.48), rn.height)).resize((92, 92), Image.Resampling.LANCZOS)
        img.paste(rn, (270, 80))
    if ref_h.exists():
        rh = Image.open(ref_h).convert("RGB")
        rh = rh.crop((0, 0, int(rh.width * 0.50), rh.height)).resize((92, 92), Image.Resampling.LANCZOS)
        img.paste(rh, (374, 80))

    # Show previous v0 on right of reference bar for honest before/after contrast!
    v0_n_p = STAGE1_ROOT / "01_normal" / "Native-96px" / "01_normal_front_right.png"
    v0_h_p = STAGE1_ROOT / "02_hard_gargoyle" / "Native-96px" / "02_hard_gargoyle_front_right.png"
    draw.text((530, 86), "기존 v0 비교 기준선 (기각본)", fill=(228, 138, 124, 255), font=f_tag)
    draw.text((530, 108), "파이썬 도형 조합 v0 (박스형·경직)\n아래 시안 1~5와 퀄리티 차이 비교용", fill=(176, 170, 178, 255), font=f_sm)
    if v0_n_p.exists() and v0_h_p.exists():
        v0n = Image.open(v0_n_p).convert("RGBA").resize((96, 96), Image.Resampling.NEAREST)
        v0h = Image.open(v0_h_p).convert("RGBA").resize((96, 96), Image.Resampling.NEAREST)
        draw.rounded_rectangle([770, 80, 974, 172], radius=6, fill=(72, 62, 50, 255))
        img.alpha_composite(v0n, (774, 78))
        img.alpha_composite(v0h, (874, 78))

    # 5 Proposals Rows
    for idx, res in enumerate(results):
        y0 = top_h + idx * (row_h + 12)
        draw.rounded_rectangle([20, y0, W - 20, y0 + row_h], radius=12, fill=(28, 34, 40, 255), outline=(82, 102, 118, 255))

        # Header strip inside card
        bcol = (242, 198, 92, 255) if idx == 0 else (142, 194, 224, 255)
        draw.rounded_rectangle([34, y0 + 12, 84, y0 + 36], radius=6, fill=bcol)
        draw.text((46, y0 + 14), f"#{res['num']}", fill=(20, 18, 28, 255), font=f_name)
        draw.text((94, y0 + 12), res["title"], fill=(248, 244, 236, 255), font=f_name)
        draw.rounded_rectangle([460, y0 + 13, 620, y0 + 35], radius=5, fill=(46, 58, 70, 255), outline=bcol)
        draw.text((470, y0 + 15), res["tag"], fill=bcol, font=f_tag)
        draw.text((634, y0 + 15), f"노멀 {res['norm_colors']}색 · 하드 {res['hard_colors']}색 | 96×96 네이티브", fill=(166, 190, 206, 255), font=f_sm)
        draw.text((34, y0 + 42), res["desc"], fill=(192, 206, 218, 255), font=f_sm)

        # Normal 2x tile
        nx0, ny0 = 34, y0 + 66
        draw.rounded_rectangle([nx0, ny0, nx0 + 210, ny0 + 188], radius=8, fill=(84, 70, 54, 255), outline=(122, 102, 78, 255))
        draw.text((nx0 + 8, ny0 + 5), "노멀 · 마을 수호 석상 (2×)", fill=(244, 228, 194, 255), font=f_sm)
        draw.ellipse([nx0 + 56, ny0 + 162, nx0 + 154, ny0 + 178], fill=(60, 48, 36, 255))
        n2 = res["norm_im"].resize((192, 192), Image.Resampling.NEAREST)
        img.alpha_composite(n2, (nx0 + 9, ny0 + 2))

        # Hard 2x tile
        hx0, hy0 = 258, y0 + 66
        draw.rounded_rectangle([hx0, hy0, hx0 + 210, hy0 + 188], radius=8, fill=(64, 56, 76, 255), outline=(112, 96, 138, 255))
        draw.text((hx0 + 8, hy0 + 5), "하드 · 거대 가고일 (2×)", fill=(232, 212, 252, 255), font=f_sm)
        draw.ellipse([hx0 + 50, hy0 + 162, hx0 + 160, hy0 + 178], fill=(44, 38, 56, 255))
        h2 = res["hard_im"].resize((192, 192), Image.Resampling.NEAREST)
        img.alpha_composite(h2, (hx0 + 9, hy0 + 2))

        # 1:1 Scale In-Game Village Plaza Comparison Strip!
        px0, py0 = 482, y0 + 66
        draw.rounded_rectangle([px0, py0, W - 34, py0 + 188], radius=8, fill=(44, 62, 42, 255), outline=(88, 122, 82, 255))
        img.alpha_composite(res["diorama"], (px0 + 8, py0 + 4))
        # Dark readable badge at right
        rx0 = px0 + 468
        draw.text((rx0, py0 + 14), "1:1 인게임 비율 검수", fill=(244, 214, 128, 255), font=f_tag)
        draw.text((rx0, py0 + 38), "좌측 24×24 세피리아\n플레이어 4인과\n동일 픽셀 배율(2×)로\n배치한 실제 전투 스케일", fill=(214, 228, 212, 255), font=f_sm)
        draw.text((rx0, py0 + 126), f"노멀 높이: ~{res['normal_h']}px\n하드 높이: ~{res['hard_h']}px\n플레이어: ~18px", fill=(168, 206, 172, 255), font=f_sm)

    out_p = OUT_ROOT / "Preview-Stage1-5Proposals-Comparison.png"
    img.convert("RGB").save(out_p)
    print("Saved 5-proposals master comparison sheet:", out_p)


def build_html_viewer(results: list[dict], heroes: list[tuple[str, Image.Image]]):
    payload = {
        "proposals": [
            {
                "num": r["num"], "slug": r["slug"], "title": r["title"], "en": r["en"],
                "tag": r["tag"], "desc": r["desc"],
                "normColors": r["norm_colors"], "hardColors": r["hard_colors"],
                "normH": r["normal_h"], "hardH": r["hard_h"],
                "normal": png_b64(r["norm_im"]),
                "hard": png_b64(r["hard_im"]),
            }
            for r in results
        ],
        "heroes": [{"slug": slug, "src": png_b64(im)} for slug, im in heroes],
    }
    data_json = json.dumps(payload, ensure_ascii=False)

    html = f"""<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>ASTELLA · 1스테이지 보스 「마을 수호 석상」 픽셀 시안 5종 비교</title>
<style>
  * {{ box-sizing: border-box; }}
  body {{
    max-width: 1120px; margin: 0 auto; padding: 18px 14px 48px;
    background: #15191e; color: #f4efe6;
    font-family: 'Malgun Gothic', 'Apple SD Gothic Neo', sans-serif;
  }}
  h1 {{ margin: 0 0 6px; font-size: 22px; color: #f6d57c; }}
  .sub {{ font-size: 13px; color: #a7c5b0; margin-bottom: 14px; line-height: 1.5; }}
  .bar {{
    display: flex; flex-wrap: wrap; gap: 7px; align-items: center;
    background: #20272f; border: 1px solid #3c4b5a; border-radius: 10px;
    padding: 10px 12px; margin-bottom: 16px; position: sticky; top: 8px; z-index: 10;
  }}
  .bar button {{
    background: #2b3540; color: #f0ece2; border: 1px solid #4c5e70;
    border-radius: 7px; padding: 6px 11px; font-size: 13px; cursor: pointer;
  }}
  .bar button.active {{ background: #e8be5a; color: #1b1622; font-weight: 700; border-color: #ffe294; }}
  .sep {{ width: 1px; height: 22px; background: #465768; margin: 0 2px; }}
  .card {{
    background: #1e242c; border: 1px solid #3b4b5c; border-radius: 12px;
    padding: 14px; margin-bottom: 14px;
  }}
  .card-hd {{ display: flex; flex-wrap: wrap; align-items: center; gap: 8px; margin-bottom: 6px; }}
  .badge {{ background: #e8be5a; color: #1a1522; font-weight: 800; font-size: 13px; padding: 3px 8px; border-radius: 6px; }}
  .ctitle {{ font-size: 16px; font-weight: 700; color: #faf6ee; }}
  .ctag {{ font-size: 11px; padding: 2px 8px; border-radius: 5px; border: 1px solid #e8be5a; color: #f6d57c; }}
  .cmeta {{ font-size: 12px; color: #9db4c8; margin-left: auto; }}
  .cdesc {{ font-size: 12px; color: #bccad6; margin-bottom: 12px; }}
  .grid {{ display: grid; grid-template-columns: 240px 240px 1fr; gap: 12px; align-items: stretch; }}
  @media (max-width: 860px) {{ .grid {{ grid-template-columns: 1fr 1fr; }} .stage-col {{ grid-column: 1 / -1; }} }}
  .tile {{
    border-radius: 9px; padding: 10px; text-align: center;
    border: 1px solid rgba(255,255,255,0.14); display: flex; flex-direction: column; align-items: center; justify-content: center;
  }}
  .tile .lbl {{ font-size: 12px; color: #f2e8d4; margin-bottom: 6px; font-weight: 600; }}
  .tile canvas, .stage-col canvas {{ image-rendering: pixelated; image-rendering: crisp-edges; border-radius: 6px; }}
  .stage-col {{
    background: #253028; border: 1px solid #486248; border-radius: 9px;
    padding: 10px; display: flex; flex-direction: column; align-items: center; justify-content: center;
  }}
  .stage-col .lbl {{ font-size: 12px; color: #cde2c8; margin-bottom: 6px; align-self: flex-start; }}
</style>
</head>
<body>
  <h1>ASTELLA · 1스테이지 보스 「마을 수호 석상」 픽셀 시안 5종 비교</h1>
  <div class="sub">
    공식 원화(노멀/하드) 기반 5가지 픽셀아트 디렉션 · 각 시안을 24×24 세피리아 플레이어 4인과 1:1 픽셀 배율로 즉시 비교할 수 있습니다.
  </div>

  <div class="bar">
    <span style="font-size:12px;color:#b8cad8;">배율:</span>
    <button class="zbtn" data-z="1">1× (원본)</button>
    <button class="zbtn active" data-z="2">2×</button>
    <button class="zbtn" data-z="3">3×</button>
    <div class="sep"></div>
    <span style="font-size:12px;color:#b8cad8;">배경:</span>
    <button class="bgbtn active" data-bg="#7a736e">광장 석판</button>
    <button class="bgbtn" data-bg="#6f5235">흙길</button>
    <button class="bgbtn" data-bg="#4a6c42">잔디</button>
    <button class="bgbtn" data-bg="#222634">다크 레이드</button>
    <div class="sep"></div>
    <button id="btnAoe">🔴 보스 장판 AoE 표시</button>
    <button id="btnFlip">↔ 좌우 반전 (FL)</button>
  </div>

  <div id="cards"></div>

<script>
const DATA = {data_json};
let zoom = 2, bg = '#7a736e', showAoe = false, flip = false;

const imgCache = new Map();
function loadImg(src) {{
  return new Promise(res => {{
    if (imgCache.has(src)) return res(imgCache.get(src));
    const im = new Image();
    im.onload = () => {{ imgCache.set(src, im); res(im); }};
    im.src = src;
  }});
}}

async function renderAll() {{
  const container = document.getElementById('cards');
  container.innerHTML = '';
  const heroImgs = await Promise.all(DATA.heroes.map(h => loadImg(h.src)));

  for (const p of DATA.proposals) {{
    const [nIm, hIm] = await Promise.all([loadImg(p.normal), loadImg(p.hard)]);
    const card = document.createElement('div');
    card.className = 'card';
    card.innerHTML = `
      <div class="card-hd">
        <span class="badge">시안 ${{p.num}}</span>
        <span class="ctitle">${{p.title}}</span>
        <span class="ctag">${{p.tag}}</span>
        <span class="cmeta">노멀 ~${{p.normH}}px (${{p.normColors}}색) · 하드 ~${{p.hardH}}px (${{p.hardColors}}색)</span>
      </div>
      <div class="cdesc">${{p.desc}}</div>
      <div class="grid">
        <div class="tile" style="background:${{bg}}"><div class="lbl">노멀 · 마을 수호 석상</div><canvas class="cv-n" width="216" height="216"></canvas></div>
        <div class="tile" style="background:${{bg}}"><div class="lbl">하드 · 거대 가고일</div><canvas class="cv-h" width="216" height="216"></canvas></div>
        <div class="stage-col"><div class="lbl">⚔️ 1:1 픽셀 밀도 인게임 비교 (24×24 플레이어 4인 vs 96×96 보스)</div><canvas class="cv-s" width="520" height="224"></canvas></div>
      </div>`;
    container.appendChild(card);

    const drawSingle = (cv, im) => {{
      const ctx = cv.getContext('2d');
      ctx.imageSmoothingEnabled = false;
      ctx.fillStyle = bg; ctx.fillRect(0, 0, cv.width, cv.height);
      const sz = 96 * zoom;
      const ox = Math.floor((cv.width - sz) / 2);
      const oy = Math.floor((cv.height - sz) / 2);
      if (showAoe) {{
        ctx.fillStyle = 'rgba(225, 58, 62, 0.34)';
        ctx.strokeStyle = 'rgba(255, 118, 112, 0.9)';
        ctx.lineWidth = 2;
        ctx.beginPath(); ctx.ellipse(cv.width/2, oy + sz * (86/96), sz*0.44, sz*0.14, 0, 0, Math.PI*2); ctx.fill(); ctx.stroke();
      }}
      ctx.fillStyle = 'rgba(20,16,28,0.32)';
      ctx.beginPath(); ctx.ellipse(cv.width/2, oy + sz * (86/96), sz*0.26, sz*0.06, 0, 0, Math.PI*2); ctx.fill();
      ctx.save();
      if (flip) {{ ctx.translate(cv.width, 0); ctx.scale(-1, 1); }}
      ctx.drawImage(im, ox, oy, sz, sz);
      ctx.restore();
    }};

    drawSingle(card.querySelector('.cv-n'), nIm);
    drawSingle(card.querySelector('.cv-h'), hIm);

    // 1:1 Scale Stage Canvas
    const scv = card.querySelector('.cv-s');
    const sctx = scv.getContext('2d');
    sctx.imageSmoothingEnabled = false;
    sctx.fillStyle = '#4a6c42'; sctx.fillRect(0, 0, scv.width, scv.height);
    sctx.fillStyle = bg === '#4a6c42' ? '#6f5235' : bg;
    sctx.fillRect(18, 20, scv.width - 36, scv.height - 40);
    sctx.strokeStyle = '#d8ae52'; sctx.lineWidth = 2;
    sctx.strokeRect(18, 20, scv.width - 36, scv.height - 40);

    const S = 2; // Exact 2x nearest for BOTH 24px heroes and 96px bosses!
    const by = 186;
    if (showAoe) {{
      sctx.fillStyle = 'rgba(225,58,62,0.30)'; sctx.strokeStyle = 'rgba(255,112,108,0.85)';
      sctx.beginPath(); sctx.ellipse(170, by, 72, 20, 0, 0, Math.PI*2); sctx.fill(); sctx.stroke();
      sctx.beginPath(); sctx.ellipse(358, by, 84, 22, 0, 0, Math.PI*2); sctx.fill(); sctx.stroke();
    }}
    sctx.fillStyle = 'rgba(20,16,28,0.34)';
    sctx.beginPath(); sctx.ellipse(170, by, 44, 10, 0, 0, Math.PI*2); sctx.fill();
    sctx.beginPath(); sctx.ellipse(358, by, 52, 11, 0, 0, Math.PI*2); sctx.fill();

    sctx.drawImage(nIm, 170 - 48*S, by - 86*S, 96*S, 96*S);
    // Flip Hard horizontally so it faces left toward the center party!
    sctx.save(); sctx.translate(358 + 48*S, by - 86*S); sctx.scale(-1, 1);
    sctx.drawImage(hIm, 0, 0, 96*S, 96*S); sctx.restore();

    const hpos = [[54, 188], [94, 198], [260, 194], [468, 188]];
    heroImgs.forEach((him, i) => {{
      const [hx, hy] = hpos[i];
      sctx.fillStyle = 'rgba(20,16,28,0.36)';
      sctx.beginPath(); sctx.ellipse(hx, hy, 11, 4, 0, 0, Math.PI*2); sctx.fill();
      sctx.drawImage(him, hx - 12*S, hy - 21*S, 24*S, 24*S);
    }});
  }}
}}

document.querySelectorAll('.zbtn').forEach(b => b.onclick = () => {{
  zoom = parseInt(b.dataset.z, 10);
  document.querySelectorAll('.zbtn').forEach(x => x.classList.remove('active'));
  b.classList.add('active'); renderAll();
}});
document.querySelectorAll('.bgbtn').forEach(b => b.onclick = () => {{
  bg = b.dataset.bg;
  document.querySelectorAll('.bgbtn').forEach(x => x.classList.remove('active'));
  b.classList.add('active'); renderAll();
}});
document.getElementById('btnAoe').onclick = e => {{
  showAoe = !showAoe; e.target.classList.toggle('active', showAoe); renderAll();
}};
document.getElementById('btnFlip').onclick = e => {{
  flip = !flip; e.target.classList.toggle('active', flip); renderAll();
}};

renderAll();
</script>
</body>
</html>
"""
    for fn in ("index.html", "proposals-5styles.html"):
        (OUT_ROOT / fn).write_text(html, encoding="utf-8")
    print("Saved 5-proposals interactive HTML viewer:", OUT_ROOT / "index.html")


def count_colors(im: Image.Image) -> int:
    arr = np.array(im)
    op = arr[arr[:, :, 3] > 0][:, :3]
    return int(len(np.unique(op.reshape(-1, 3), axis=0))) if len(op) else 0


def main():
    NAT_DIR.mkdir(parents=True, exist_ok=True)
    SC3_DIR.mkdir(parents=True, exist_ok=True)
    heroes = load_reference_heroes()
    results = []

    for prop in PROPOSALS:
        n_raw = RAW_DIR / f"p{prop['num']}_normal_raw.png"
        h_raw = RAW_DIR / f"p{prop['num']}_hard_raw.png"
        if not n_raw.exists() or not h_raw.exists():
            raise FileNotFoundError(f"Missing raw image for proposal {prop['num']}: {n_raw} / {h_raw}")

        norm_im = extract_clean_boss_sprite(n_raw, target_h=prop["normal_h"], max_w=prop["max_w"], max_colors=prop["colors"])
        hard_im = extract_clean_boss_sprite(h_raw, target_h=prop["hard_h"],   max_w=prop["max_w"], max_colors=prop["colors"] + 4)

        norm_im.save(NAT_DIR / f"{prop['slug']}_normal_96px.png")
        hard_im.save(NAT_DIR / f"{prop['slug']}_hard_96px.png")
        norm_im.resize((CANVAS * 3, CANVAS * 3), Image.Resampling.NEAREST).save(SC3_DIR / f"{prop['slug']}_normal_3x.png")
        hard_im.resize((CANVAS * 3, CANVAS * 3), Image.Resampling.NEAREST).save(SC3_DIR / f"{prop['slug']}_hard_3x.png")

        diorama = make_plaza_strip(norm_im, hard_im, heroes)
        results.append({
            **prop,
            "norm_im": norm_im,
            "hard_im": hard_im,
            "norm_colors": count_colors(norm_im),
            "hard_colors": count_colors(hard_im),
            "diorama": diorama,
        })

    build_comparison_sheet(results, heroes)
    build_html_viewer(results, heroes)

    manifest = {
        "boss": "Stage 1 · 마을 수호 석상 (Village Guardian Statue)",
        "nativeCanvas": CANVAS,
        "footPivot": {"x": FOOT_X, "y": FOOT_Y},
        "proposals": [
            {
                "num": r["num"], "slug": r["slug"], "title": r["title"], "en": r["en"],
                "tag": r["tag"], "desc": r["desc"],
                "normalNative": f"Native-96px/{r['slug']}_normal_96px.png",
                "hardNative": f"Native-96px/{r['slug']}_hard_96px.png",
                "normColors": r["norm_colors"], "hardColors": r["hard_colors"],
            }
            for r in results
        ],
    }
    (OUT_ROOT / "proposals_manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    print("DONE! Built all 5 Stage 1 Boss proposals at:", OUT_ROOT)


if __name__ == "__main__":
    main()
