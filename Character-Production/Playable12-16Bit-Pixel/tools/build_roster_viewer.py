"""Build unified 12-Character Live Comparison GIF, Full 48-Sprite Showcase Sheet,
and Offline Interactive HTML Viewer (inline base64, fixed 920px viewport) for Astella Playable 12."""
from __future__ import annotations

import base64
import json
import sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw

TOOLS_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(TOOLS_DIR))
from pixel_pipeline import ROOT, NATIVE, DIRS, STYLE3_FPS, WALK_FPS, load_font, draw_shadow_ellipse


def png_data_uri(path: Path) -> str:
    return "data:image/png;base64," + base64.b64encode(path.read_bytes()).decode("ascii")


def build_live_12char_gif(infos: list[dict], out_path: Path):
    """4x3 grid live animated GIF showing all 12 playable characters breathing in Style-3 (6F 7fps)."""
    cols, rows = 4, 3
    cell_w, cell_h = 224, 232
    mx, my, gap = 24, 96, 14
    W = mx * 2 + cols * cell_w + (cols - 1) * gap  # 986
    H = my + rows * cell_h + (rows - 1) * gap + 24  # 844

    f_title = load_font(28, bold=True)
    f_sub = load_font(15, bold=False)
    f_name = load_font(16, bold=True)
    f_role = load_font(12, bold=False)

    # Preload 6 frames (South) for each of the 12 characters
    frames_by_char = []
    for info in infos:
        slug = info["slug"]
        fdir = ROOT / slug / "Idle-Style3-6F" / "Frames-80px"
        frames_by_char.append([
            Image.open(fdir / f"{slug}_idle3_south_f{fi:02d}.png").convert("RGBA").resize((160, 160), Image.Resampling.NEAREST)
            for fi in range(6)
        ])

    # Render 6 GIF frames (exact Style 3 6F @ 7.0fps = 143ms/frame!)
    gif_frames = []
    for fi in range(6):
        canvas = Image.new("RGBA", (W, H), (14, 18, 30, 255))
        draw = ImageDraw.Draw(canvas)
        draw.text((mx, 20), "ASTELLA · 플레이어블 12캐릭터 클래식 16비트 도트 (스타일 3 대기 호흡)", fill=(244, 224, 168, 255), font=f_title)
        draw.text((mx, 58), "네이티브 80×80 RGBA · 4방향(S/E/N/W) · 발 피벗 y=74 통일 · 전투 경계 호흡 6F (7.0fps)", fill=(158, 178, 212, 255), font=f_sub)

        for ci, info in enumerate(infos):
            col, row = ci % cols, ci // cols
            x0 = mx + col * (cell_w + gap)
            y0 = my + row * (cell_h + gap)
            draw.rounded_rectangle([x0, y0, x0 + cell_w, y0 + cell_h], radius=14, fill=(24, 30, 48, 255), outline=(74, 96, 142, 255), width=2)
            draw.rounded_rectangle([x0 + 10, y0 + 10, x0 + cell_w - 10, y0 + 180], radius=10, fill=(32, 40, 62, 255), outline=(52, 66, 98, 255), width=1)
            cx = x0 + cell_w // 2
            draw_shadow_ellipse(canvas, cx, y0 + 164, 34, 9, opacity=145)
            canvas.alpha_composite(frames_by_char[ci][fi], (cx - 80, y0 + 14))
            draw.text((x0 + 14, y0 + 186), f"{info['num']} {info['ko']}", fill=(246, 242, 232, 255), font=f_name)
            draw.text((x0 + 14, y0 + 208), f"{info['role']} · {info['sharedColors']}색", fill=(148, 190, 245, 255), font=f_role)

        gif_frames.append(canvas.convert("P", palette=Image.Palette.ADAPTIVE, colors=240))

    gif_frames[0].save(
        out_path,
        save_all=True,
        append_images=gif_frames[1:],
        duration=int(round(1000 / STYLE3_FPS)),
        loop=0,
        optimize=True,
    )
    print("Saved live 12-char GIF:", out_path)


def build_walk_12char_gif_and_strip(infos: list[dict], out_gif: Path, out_strip: Path):
    """4x3 grid live animated WALK GIF (6F 9.0fps) + 6-frame South/East walk QA strip."""
    cols, rows = 4, 3
    cell_w, cell_h = 224, 232
    mx, my, gap = 24, 96, 14
    W = mx * 2 + cols * cell_w + (cols - 1) * gap
    H = my + rows * cell_h + (rows - 1) * gap + 24

    f_title = load_font(28, bold=True)
    f_sub = load_font(15, bold=False)
    f_name = load_font(16, bold=True)
    f_role = load_font(12, bold=False)

    frames_by_char = []
    for info in infos:
        slug = info["slug"]
        fdir = ROOT / slug / "Walk-6F" / "Frames-80px"
        frames_by_char.append([
            Image.open(fdir / f"{slug}_walk_east_f{fi:02d}.png").convert("RGBA").resize((160, 160), Image.Resampling.NEAREST)
            for fi in range(6)
        ])

    gif_frames = []
    for fi in range(6):
        canvas = Image.new("RGBA", (W, H), (14, 18, 30, 255))
        draw = ImageDraw.Draw(canvas)
        draw.text((mx, 20), "ASTELLA · 플레이어블 12캐릭터 클래식 16비트 걷기 애니메이션 (6F · 9.0fps)", fill=(244, 224, 168, 255), font=f_title)
        draw.text((mx, 58), "네이티브 80×80 RGBA · 4방향(S/E/N/W) 걷기 사이클 · 발 피벗 y=74 통일 · 좌우 교차 보행", fill=(158, 178, 212, 255), font=f_sub)
        for ci, info in enumerate(infos):
            col, row = ci % cols, ci // cols
            x0 = mx + col * (cell_w + gap)
            y0 = my + row * (cell_h + gap)
            draw.rounded_rectangle([x0, y0, x0 + cell_w, y0 + cell_h], radius=14, fill=(24, 30, 48, 255), outline=(74, 96, 142, 255), width=2)
            draw.rounded_rectangle([x0 + 10, y0 + 10, x0 + cell_w - 10, y0 + 180], radius=10, fill=(32, 40, 62, 255), outline=(52, 66, 98, 255), width=1)
            cx = x0 + cell_w // 2
            draw_shadow_ellipse(canvas, cx, y0 + 164, 34, 9, opacity=145)
            canvas.alpha_composite(frames_by_char[ci][fi], (cx - 80, y0 + 14))
            draw.text((x0 + 14, y0 + 186), f"{info['num']} {info['ko']}", fill=(246, 242, 232, 255), font=f_name)
            draw.text((x0 + 14, y0 + 208), f"{info['role']} · 걷기 6F", fill=(148, 190, 245, 255), font=f_role)
        gif_frames.append(canvas.convert("P", palette=Image.Palette.ADAPTIVE, colors=240))

    gif_frames[0].save(
        out_gif,
        save_all=True,
        append_images=gif_frames[1:],
        duration=int(round(1000 / WALK_FPS)),
        loop=0,
        optimize=True,
    )
    print("Saved live 12-char WALK GIF:", out_gif)

    # Compact visual QA strip showing 01, 03, 04, 08, 11, 12 across SOUTH F0..F5 and EAST F0..F5
    sample_slugs = ["01_guardian", "03_hammer_knight", "04_chronomancer", "08_dragon_lancer", "11_nebula_mage", "12_causality_mage"]
    sw = 180 + 12 * 86 + 24
    sh = 56 + len(sample_slugs) * 96 + 16
    strip = Image.new("RGBA", (sw, sh), (14, 18, 30, 255))
    dr = ImageDraw.Draw(strip)
    dr.text((16, 14), "80×80 WALK 6F AUDIT STRIP · SOUTH F0~F5 | EAST F0~F5 (1x Native 80px)", fill=(244, 224, 168, 255), font=f_name)
    for ri, slug in enumerate(sample_slugs):
        y0 = 56 + ri * 96
        dr.rounded_rectangle([12, y0, sw - 12, y0 + 88], radius=8, fill=(24, 30, 48, 255), outline=(66, 86, 128, 255))
        dr.text((22, y0 + 34), slug, fill=(238, 242, 252, 255), font=f_role)
        fdir = ROOT / slug / "Walk-6F" / "Frames-80px"
        for k, (dk, fi) in enumerate([(d, f) for d in ("south", "east") for f in range(6)]):
            x0 = 176 + k * 86 + (8 if k >= 6 else 0)
            dr.rounded_rectangle([x0, y0 + 4, x0 + 82, y0 + 84], radius=5, fill=(32, 40, 62, 255))
            dr.line([(x0 + 2, y0 + 4 + 74), (x0 + 80, y0 + 4 + 74)], fill=(255, 200, 92, 110), width=1)
            sp = Image.open(fdir / f"{slug}_walk_{dk}_f{fi:02d}.png").convert("RGBA")
            strip.alpha_composite(sp, (x0 + 1, y0 + 4))
    strip.convert("RGB").save(out_strip)
    print("Saved 80px walk audit strip:", out_strip)


def build_showcase_sheet(infos: list[dict], out_path: Path):
    """High-res 2-column x 6-row static showcase PNG displaying ALL 12 characters x 4 directions (48 sprites)."""
    col_w = 180 + 4 * 172 + 24  # 892
    row_h = 192
    gap_x, gap_y = 24, 14
    mx, top_y = 28, 94
    W = mx * 2 + col_w * 2 + gap_x  # 1864
    H = top_y + 6 * row_h + 5 * gap_y + 28  # 1344

    img = Image.new("RGBA", (W, H), (14, 18, 30, 255))
    draw = ImageDraw.Draw(img)
    f_title = load_font(30, bold=True)
    f_sub = load_font(16, bold=False)
    f_name = load_font(18, bold=True)
    f_tag = load_font(13, bold=False)

    draw.text((mx, 20), "ASTELLA · 플레이어블 12캐릭터 4방향(S·E·N·W) 마스터 시트", fill=(244, 224, 168, 255), font=f_title)
    draw.text((mx, 60), "클래식 16비트 80×80 네이티브 (2×=160px 표시) · 45°~50° 하이앵글 직립 · 발 피벗 y=74px · 스타일 3 대기 호흡 6F (7.0fps) 포함", fill=(162, 180, 214, 255), font=f_sub)

    for idx, info in enumerate(infos):
        col = idx // 6
        row = idx % 6
        x0 = mx + col * (col_w + gap_x)
        y0 = top_y + row * (row_h + gap_y)
        slug = info["slug"]
        draw.rounded_rectangle([x0, y0, x0 + col_w, y0 + row_h], radius=14, fill=(24, 30, 48, 255), outline=(74, 96, 142, 255), width=2)
        draw.rounded_rectangle([x0 + 14, y0 + 16, x0 + 54, y0 + 42], radius=7, fill=(228, 190, 115, 255))
        draw.text((x0 + 23, y0 + 19), info["num"], fill=(20, 22, 30, 255), font=f_name)
        draw.text((x0 + 14, y0 + 52), info["ko"], fill=(248, 244, 234, 255), font=f_name)
        draw.text((x0 + 14, y0 + 80), info["en"], fill=(154, 192, 246, 255), font=f_tag)
        draw.text((x0 + 14, y0 + 104), f"역할: {info['role']}", fill=(182, 196, 222, 255), font=f_tag)
        draw.text((x0 + 14, y0 + 126), f"팔레트: {info['sharedColors']}색", fill=(160, 228, 184, 255), font=f_tag)
        draw.text((x0 + 14, y0 + 148), "대기: 스타일 3 (6F)", fill=(238, 206, 134, 255), font=f_tag)

        for ci, (dk, _) in enumerate(DIRS):
            sx = x0 + 184 + ci * 172
            sy = y0 + 12
            draw.rounded_rectangle([sx, sy, sx + 164, sy + 168], radius=9, fill=(32, 40, 62, 255), outline=(52, 66, 98, 255), width=1)
            sp = Image.open(ROOT / slug / "Native-80px" / f"{slug}_{dk}.png").convert("RGBA")
            draw_shadow_ellipse(img, sx + 82, sy + 154, 30, 8, opacity=145)
            img.alpha_composite(sp.resize((160, 160), Image.Resampling.NEAREST), (sx + 2, sy + 4))
            draw.text((sx + 6, sy + 4), dk.upper(), fill=(190, 208, 240, 255), font=f_tag)

    img.convert("RGB").save(out_path, quality=95)
    print("Saved 48-sprite showcase sheet:", out_path)


def build_html_viewer(infos: list[dict], out_paths: list[Path]):
    """Self-contained interactive HTML viewer for all 12 playable characters (fixed 920px viewport)."""
    payload = []
    for info in infos:
        slug = info["slug"]
        fdir = ROOT / slug / "Idle-Style3-6F" / "Frames-80px"
        wdir = ROOT / slug / "Walk-6F" / "Frames-80px"
        frames_map = {}
        walk_map = {}
        for dk, _ in DIRS:
            frames_map[dk] = [png_data_uri(fdir / f"{slug}_idle3_{dk}_f{fi:02d}.png") for fi in range(6)]
            walk_map[dk] = [png_data_uri(wdir / f"{slug}_walk_{dk}_f{fi:02d}.png") for fi in range(6)]
        role_group = (
            "tank" if info["role"] == "탱커"
            else "healer" if "힐러" in info["role"]
            else "melee" if "근접" in info["role"]
            else "ranged"
        )
        payload.append({
            "num": info["num"],
            "slug": slug,
            "ko": info["ko"],
            "en": info["en"],
            "role": info["role"],
            "roleGroup": role_group,
            "colors": info["sharedColors"],
            "fps": info["idleFps"],
            "walkFps": info.get("walkFps", WALK_FPS),
            "frameCount": info["idleFrameCount"],
            "frames": frames_map,
            "walkFrames": walk_map,
        })

    data_json = json.dumps(payload, ensure_ascii=False)
    html = f"""<!doctype html>
<html lang="ko">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=920" />
<title>Astella · 플레이어블 12캐릭터 16비트 도트 &amp; 대기 애니메이션 뷰어</title>
<style>
  :root {{ --bg:#0d111c; --panel:#161d2e; --border:#2c3858; --gold:#e4be73; --text:#f2efe7; --muted:#98a8c7; }}
  * {{ box-sizing:border-box; }}
  html {{ -webkit-text-size-adjust:100%; text-size-adjust:100%; background:var(--bg); }}
  body {{ margin:0 auto; width:900px; font-family:'Malgun Gothic','Apple SD Gothic Neo','Pretendard',system-ui,sans-serif; background:var(--bg); color:var(--text); padding:16px 18px 44px; -webkit-tap-highlight-color:transparent; }}
  header {{ border-bottom:1px solid var(--border); padding-bottom:10px; margin-bottom:12px; }}
  h1 {{ margin:0 0 4px; font-size:20px; color:var(--gold); line-height:1.3; }}
  .sub {{ color:var(--muted); font-size:12.5px; line-height:1.4; }}
  .controls {{ display:flex; flex-wrap:wrap; gap:8px 12px; align-items:center; background:var(--panel); border:1px solid var(--border); border-radius:12px; padding:10px 12px; margin-bottom:14px; }}
  .ctrl-group {{ display:flex; flex-wrap:wrap; align-items:center; gap:5px; padding-right:10px; border-right:1px solid var(--border); }}
  .ctrl-group:last-child {{ border-right:none; padding-right:0; }}
  .ctrl-label {{ font-size:11.5px; color:var(--muted); font-weight:600; }}
  button {{ background:#202a42; color:var(--text); border:1px solid #384972; border-radius:7px; padding:6px 10px; font-size:12px; line-height:1.2; cursor:pointer; touch-action:manipulation; }}
  button:hover {{ border-color:var(--gold); }}
  button.active {{ background:var(--gold); color:#151822; border-color:var(--gold); font-weight:700; }}
  .roster-grid {{ display:grid; grid-template-columns:repeat(4, minmax(0, 1fr)); gap:10px; }}
  .roster-grid.mode-4dir {{ grid-template-columns:1fr; gap:12px; }}
  .roster-grid.cols-2 {{ grid-template-columns:repeat(2, minmax(0, 1fr)); }}
  .char-card {{ background:var(--panel); border:1px solid var(--border); border-radius:13px; overflow:hidden; min-width:0; }}
  .char-card:hover {{ border-color:var(--gold); }}
  .char-head {{ display:flex; align-items:center; justify-content:space-between; gap:6px; padding:8px 11px; background:#1c243a; border-bottom:1px solid var(--border); }}
  .char-title {{ display:flex; align-items:center; gap:7px; min-width:0; }}
  .num-badge {{ background:var(--gold); color:#151822; font-weight:800; font-size:11px; padding:2px 6px; border-radius:5px; flex-shrink:0; }}
  .char-name {{ font-size:13.5px; font-weight:700; white-space:nowrap; overflow:hidden; text-overflow:ellipsis; }}
  .role-pill {{ font-size:10.5px; color:#8ec0ff; background:#121828; border:1px solid var(--border); padding:2px 7px; border-radius:999px; flex-shrink:0; }}
  .dir-grid {{ display:grid; grid-template-columns:1fr; gap:8px; padding:8px; }}
  .dir-grid.all4 {{ grid-template-columns:repeat(4, minmax(0, 1fr)); padding:10px 12px 12px; gap:10px; }}
  .dir-grid.all4.cols-2 {{ grid-template-columns:repeat(2, minmax(0, 1fr)); }}
  .dir-cell {{ position:relative; border-radius:9px; border:1px solid var(--border); padding:22px 4px 8px; display:flex; align-items:center; justify-content:center; overflow:hidden; min-width:0; }}
  .dir-cell.bg-dark {{
    background: linear-gradient(rgba(72,92,138,.12) 1px, transparent 1px) 0 0 / 24px 24px,
                linear-gradient(90deg, rgba(72,92,138,.12) 1px, transparent 1px) 0 0 / 24px 24px,
                radial-gradient(circle at 50% 62%, #26314c, #131826 75%);
  }}
  .dir-cell.bg-aoe {{
    background: radial-gradient(ellipse 96px 50px at 50% 64%, rgba(235,44,58,.48), rgba(185,24,36,.30) 58%, rgba(255,95,95,.82) 60%, transparent 63%),
                radial-gradient(circle at 50% 60%, #221a28, #12111b 80%);
  }}
  .dir-cell.bg-stone {{
    background: linear-gradient(rgba(120,115,105,.18) 1px, transparent 1px) 0 0 / 24px 24px,
                linear-gradient(90deg, rgba(120,115,105,.18) 1px, transparent 1px) 0 0 / 24px 24px,
                radial-gradient(circle at 50% 60%, #d8d3c6, #b4ad9c 80%);
  }}
  .dir-cell.bg-checker {{
    background-image: linear-gradient(45deg, #2b3242 25%, transparent 25%), linear-gradient(-45deg, #2b3242 25%, transparent 25%),
                      linear-gradient(45deg, transparent 75%, #2b3242 75%), linear-gradient(-45deg, transparent 75%, #2b3242 75%);
    background-size:20px 20px; background-position:0 0, 0 10px, 10px -10px, -10px 0; background-color:#1e2330;
  }}
  .dir-lbl {{ position:absolute; top:5px; left:6px; font-size:10px; font-weight:700; color:#d8e3f8; background:rgba(13,17,28,.75); padding:2px 6px; border-radius:4px; z-index:3; }}
  .sprite-wrap {{ position:relative; display:flex; align-items:center; justify-content:center; flex-shrink:0; }}
  .ground-shadow {{ position:absolute; bottom:6%; width:46%; height:12%; border-radius:50%; background:radial-gradient(ellipse, rgba(6,10,20,.65) 0%, rgba(6,10,20,.3) 55%, transparent 78%); pointer-events:none; }}
  img.px {{ image-rendering:pixelated; image-rendering:crisp-edges; position:relative; z-index:2; width:100%; height:100%; display:block; }}
  .char-foot {{ padding:0 11px 9px; font-size:11px; color:var(--muted); display:flex; justify-content:space-between; }}
</style>
</head>
<body>
<header>
  <h1>ASTELLA · 플레이어블 12캐릭터 클래식 16비트 도트 (대기 + 걷기)</h1>
  <div class="sub">스타일 3 대기 호흡(6F·7.0fps) + 4방향 걷기(6F·9.0fps) · 네이티브 80×80 RGBA · 발 피벗 y=74px 통일</div>
</header>

<div class="controls">
  <div class="ctrl-group">
    <span class="ctrl-label">동작</span>
    <button class="active" data-anim="walk">🚶 걷기 (6F)</button>
    <button data-anim="idle">🧍 대기 (6F)</button>
  </div>
  <div class="ctrl-group">
    <span class="ctrl-label">보기</span>
    <button class="active" data-view="grid">12명 한눈에</button>
    <button data-view="all4">캐릭터별 4방향 전체</button>
  </div>
  <div class="ctrl-group">
    <span class="ctrl-label">방향</span>
    <button class="active" data-dir="south">정면(S)</button>
    <button data-dir="east">오른쪽(E)</button>
    <button data-dir="north">뒷모습(N)</button>
    <button data-dir="west">왼쪽(W)</button>
    <button data-dir="spin">360° 회전</button>
  </div>
  <div class="ctrl-group">
    <span class="ctrl-label">역할</span>
    <button class="active" data-role="all">전체 12</button>
    <button data-role="tank">탱커 3</button>
    <button data-role="healer">힐러·지원 3</button>
    <button data-role="melee">근접 2</button>
    <button data-role="ranged">원거리·캐스터 4</button>
  </div>
  <div class="ctrl-group">
    <span class="ctrl-label">배경</span>
    <button class="active" data-bg="bg-dark">어두운 성소</button>
    <button data-bg="bg-aoe">붉은 장판</button>
    <button data-bg="bg-stone">밝은 석조</button>
    <button data-bg="bg-checker">체커</button>
  </div>
  <div class="ctrl-group">
    <span class="ctrl-label">배율</span>
    <button data-scale="1">1×</button>
    <button class="active" data-scale="2">2×</button>
    <button data-scale="3">3×</button>
    <button data-scale="4">4×</button>
  </div>
  <div class="ctrl-group">
    <span class="ctrl-label">속도</span>
    <button data-speed="0.6">0.6×</button>
    <button class="active" data-speed="1">1.0×</button>
    <button data-speed="1.4">1.4×</button>
    <button id="playBtn" class="active">⏸ 일시정지</button>
    <button id="stepBtn">⏭ 1프레임</button>
  </div>
  <div class="ctrl-group">
    <label style="font-size:12px;display:flex;align-items:center;gap:6px;cursor:pointer;">
      <input id="shadowToggle" type="checkbox" checked /> 바닥 그림자
    </label>
  </div>
</div>

<div class="roster-grid" id="rosterGrid"></div>

<script>
const CHARS = {data_json};
const DIRS = [
  ['south', '정면 (S)'],
  ['east', '오른쪽 (E)'],
  ['north', '뒷모습 (N)'],
  ['west', '왼쪽 (W)'],
];
const DIR_ORDER = ['south', 'east', 'north', 'west'];

let animMode = 'walk'; // 'walk' | 'idle'
let viewMode = 'grid'; // 'grid' (12 cards) | 'all4' (each char 4 dirs row)
let dirMode = 'south'; // 'south'|'east'|'north'|'west'|'spin'
let roleFilter = 'all';
let bgCls = 'bg-dark';
let scale = 2;
let speed = 1.0;
let playing = true;
let showShadow = true;

let frameIdx = 0, frameAcc = 0;
let spinIdx = 0, spinAcc = 0;

function activeFrames(c, dk) {{
  return animMode === 'walk' ? c.walkFrames[dk] : c.frames[dk];
}}

function activeDirKey() {{
  return dirMode === 'spin' ? DIR_ORDER[spinIdx] : dirMode;
}}
function dirLabel(k) {{
  const f = DIRS.find(d => d[0] === k);
  return f ? f[1] : k;
}}

function filteredChars() {{
  return roleFilter === 'all' ? CHARS : CHARS.filter(c => c.roleGroup === roleFilter);
}}

function renderDOM() {{
  const px = 80 * scale;
  const list = filteredChars();
  const root = document.getElementById('rosterGrid');
  if (viewMode === 'all4') {{
    root.className = 'roster-grid mode-4dir';
    const dGridCls = scale >= 3 ? 'dir-grid all4 cols-2' : 'dir-grid all4';
    root.innerHTML = list.map(c => `
      <section class="char-card">
        <div class="char-head">
          <div class="char-title">
            <span class="num-badge">${{c.num}}</span>
            <span class="char-name">${{c.ko}} · ${{c.en}}</span>
          </div>
          <span class="role-pill">${{c.role}} · ${{c.colors}}색 · 6F</span>
        </div>
        <div class="${{dGridCls}}">
          ${{DIRS.map(([dk, dl]) => `
            <div class="dir-cell ${{bgCls}}">
              <span class="dir-lbl">${{dl}}</span>
              <div class="sprite-wrap" style="width:${{px}}px;height:${{px}}px;">
                <div class="ground-shadow" style="opacity:${{showShadow ? 1 : 0}};"></div>
                <img class="px" id="img-${{c.slug}}-${{dk}}" src="${{activeFrames(c, dk)[frameIdx]}}" width="${{px}}" height="${{px}}" alt="${{c.ko}} ${{dl}}" />
              </div>
            </div>
          `).join('')}}
        </div>
      </section>
    `).join('');
  }} else {{
    root.className = scale >= 3 ? 'roster-grid cols-2' : 'roster-grid';
    const dk = activeDirKey();
    const dl = dirLabel(dk);
    root.innerHTML = list.map(c => `
      <section class="char-card">
        <div class="char-head">
          <div class="char-title">
            <span class="num-badge">${{c.num}}</span>
            <span class="char-name">${{c.ko}}</span>
          </div>
          <span class="role-pill">${{c.role}}</span>
        </div>
        <div class="dir-grid">
          <div class="dir-cell ${{bgCls}}">
            <span class="dir-lbl" id="lbl-${{c.slug}}">${{dl}}</span>
            <div class="sprite-wrap" style="width:${{px}}px;height:${{px}}px;">
              <div class="ground-shadow" style="opacity:${{showShadow ? 1 : 0}};"></div>
              <img class="px" id="img-${{c.slug}}" src="${{activeFrames(c, dk)[frameIdx]}}" width="${{px}}" height="${{px}}" alt="${{c.ko}}" />
            </div>
          </div>
        </div>
        <div class="char-foot"><span>${{c.en}}</span><span>${{c.colors}}색 · F${{frameIdx+1}}/6</span></div>
      </section>
    `).join('');
  }}
  document.querySelectorAll('[data-scale]').forEach(b => b.classList.toggle('active', Number(b.dataset.scale) === scale));
}}

function updateImages() {{
  const list = filteredChars();
  if (viewMode === 'all4') {{
    list.forEach(c => {{
      DIRS.forEach(([dk]) => {{
        const img = document.getElementById(`img-${{c.slug}}-${{dk}}`);
        if (img) img.src = activeFrames(c, dk)[frameIdx];
      }});
    }});
  }} else {{
    const dk = activeDirKey();
    const dl = dirLabel(dk);
    list.forEach(c => {{
      const img = document.getElementById(`img-${{c.slug}}`);
      if (img) img.src = activeFrames(c, dk)[frameIdx];
      const lbl = document.getElementById(`lbl-${{c.slug}}`);
      if (lbl) lbl.textContent = dl;
    }});
  }}
}}

let lastTs = performance.now();
function loop(ts) {{
  const dt = Math.min(0.1, (ts - lastTs) / 1000);
  lastTs = ts;
  if (playing) {{
    let changed = false;
    const baseFps = animMode === 'walk' ? 9.0 : 7.0;
    const stepDur = 1.0 / (baseFps * speed);
    frameAcc += dt;
    while (frameAcc >= stepDur) {{
      frameAcc -= stepDur;
      frameIdx = (frameIdx + 1) % 6;
      changed = true;
    }}
    if (dirMode === 'spin' && viewMode === 'grid') {{
      spinAcc += dt;
      if (spinAcc >= 1.15) {{
        spinAcc -= 1.15;
        spinIdx = (spinIdx + 1) % 4;
        changed = true;
      }}
    }}
    if (changed) updateImages();
  }}
  requestAnimationFrame(loop);
}}

document.querySelectorAll('[data-anim]').forEach(b => b.addEventListener('click', () => {{
  document.querySelectorAll('[data-anim]').forEach(x => x.classList.remove('active'));
  b.classList.add('active'); animMode = b.dataset.anim; frameIdx = 0; updateImages();
}}));
document.querySelectorAll('[data-view]').forEach(b => b.addEventListener('click', () => {{
  document.querySelectorAll('[data-view]').forEach(x => x.classList.remove('active'));
  b.classList.add('active'); viewMode = b.dataset.view; renderDOM(); updateImages();
}}));
document.querySelectorAll('[data-dir]').forEach(b => b.addEventListener('click', () => {{
  document.querySelectorAll('[data-dir]').forEach(x => x.classList.remove('active'));
  b.classList.add('active'); dirMode = b.dataset.dir;
  if (viewMode === 'all4' && dirMode !== 'spin') {{
    viewMode = 'grid';
    document.querySelectorAll('[data-view]').forEach(x => x.classList.toggle('active', x.dataset.view === 'grid'));
  }}
  renderDOM(); updateImages();
}}));
document.querySelectorAll('[data-role]').forEach(b => b.addEventListener('click', () => {{
  document.querySelectorAll('[data-role]').forEach(x => x.classList.remove('active'));
  b.classList.add('active'); roleFilter = b.dataset.role; renderDOM(); updateImages();
}}));
document.querySelectorAll('[data-bg]').forEach(b => b.addEventListener('click', () => {{
  document.querySelectorAll('[data-bg]').forEach(x => x.classList.remove('active'));
  b.classList.add('active'); bgCls = b.dataset.bg; renderDOM(); updateImages();
}}));
document.querySelectorAll('[data-scale]').forEach(b => b.addEventListener('click', () => {{
  scale = Number(b.dataset.scale); renderDOM(); updateImages();
}}));
document.querySelectorAll('[data-speed]').forEach(b => b.addEventListener('click', () => {{
  document.querySelectorAll('[data-speed]').forEach(x => x.classList.remove('active'));
  b.classList.add('active'); speed = Number(b.dataset.speed);
}}));
document.getElementById('playBtn').addEventListener('click', e => {{
  playing = !playing;
  e.target.textContent = playing ? '⏸ 일시정지' : '▶ 재생';
  e.target.classList.toggle('active', playing);
}});
document.getElementById('stepBtn').addEventListener('click', () => {{
  playing = false;
  const pb = document.getElementById('playBtn');
  pb.textContent = '▶ 재생'; pb.classList.remove('active');
  frameIdx = (frameIdx + 1) % 6;
  updateImages();
}});
document.getElementById('shadowToggle').addEventListener('change', e => {{ showShadow = e.target.checked; renderDOM(); }});

renderDOM();
updateImages();
requestAnimationFrame(loop);
</script>
</body>
</html>
"""
    for p in out_paths:
        p.write_text(html, encoding="utf-8")
        print("Saved HTML viewer:", p)


def main():
    infos = json.loads((ROOT / "roster_manifest.json").read_text(encoding="utf-8"))
    build_live_12char_gif(infos, ROOT / "Preview-Playable12-Idle-Live.gif")
    build_walk_12char_gif_and_strip(
        infos,
        ROOT / "Preview-Playable12-Walk-Live.gif",
        ROOT / "Preview-Playable12-Walk-Strip.png",
    )
    build_showcase_sheet(infos, ROOT / "Preview-Playable12-All4Dir-Sheet.png")
    build_html_viewer(infos, [ROOT / "roster-12chars.html", ROOT / "index.html"])
    print("DONE building unified 12-character showcase (Idle + Walk)!")


if __name__ == "__main__":
    main()
