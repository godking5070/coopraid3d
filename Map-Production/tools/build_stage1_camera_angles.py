"""
Astella Stage 1 — Camera Pitch Angle 5-Proposal Comparison Builder (42° Baseline + 52° / 62° / 72° / 82° / 90°)
All 6 views share exact Stage 1 Style A art, intact 4-corner straight rectangle, and 8x4 large monumental slate slabs
at 960x600 (16:10, PPU=16), with 1:1 Party8 37px heroes, Stage 1 Guardian Normal (96px) / Hard (128px),
and pitch-matched raid AoE telegraphs!

Outputs:
  Map-Production/Stage1-CameraAngle-5Proposals/
    - Raw/s1_cam_{52,62,72,82,90}deg.jpg
    - Native-960x600/s1_cam_{52,62,72,82,90}deg.png
    - Preview-Stage1-5CameraAngles-Compare.png (3x2 full spectrum sheet with 1:1 Party8 heroes & boss)
    - index.html (Interactive gallery + live pitch slider 42°->90° + 1:1 sprite/telegraph toggles)
  Plus root convenience copy:
    - <repo_root>/맵_스테이지1_카메라각도_5시안_비교갤러리.html
"""
from __future__ import annotations

import json
import math
import shutil
import sys
from pathlib import Path

from PIL import Image, ImageDraw

TOOLS_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(TOOLS_DIR))
import build_part1_all7_maps as m7

REPO_ROOT = m7.REPO_ROOT
BRAIN_DIR = m7.BRAIN_DIR
BASE_RECT_PATH = REPO_ROOT / "Map-Production" / "Part1-Rect-LargeTile-StyleA" / "Native-960x600" / "rect_stage1_village_square.png"

OUT_ROOT = REPO_ROOT / "Map-Production" / "Stage1-CameraAngle-5Proposals"
RAW_DIR = OUT_ROOT / "Raw"
NAT_DIR = OUT_ROOT / "Native-960x600"
SHEET_PATH = OUT_ROOT / "Preview-Stage1-5CameraAngles-Compare.png"
HTML_PATHS = [
    OUT_ROOT / "index.html",
    REPO_ROOT / "맵_스테이지1_카메라각도_5시안_비교갤러리.html",
]

ANGLES = [
    {
        "id": "s1_cam_42deg_base",
        "code": "0",
        "deg": 42,
        "tag": "기존 기준안 (~42°)",
        "name": "기존 3/4 쿼터뷰 (비교 기준)",
        "accent": "#9096ba",
        "raw": None,
        "native": BASE_RECT_PATH,
        "rect_box": [162, 184, 798, 464],
        "note": "현재 직사각형 기본안 · 성문과 오벨리스크 정면 입체감이 가장 크지만 바닥 세로 깊이가 다소 압축됨",
        "pros": "건축물 정면 실루엣 강조 · Party8 캐릭터 시점과 가장 완만하게 어울림",
    },
    {
        "id": "s1_cam_52deg",
        "code": "1",
        "deg": 52,
        "tag": "시안 1 · 52°",
        "name": "52° 완만 하이 3/4 쿼터뷰",
        "accent": "#c89bff",
        "raw": BRAIN_DIR / "s1_cam_52deg_1797925483707.jpg",
        "native": NAT_DIR / "s1_cam_52deg.png",
        "rect_box": [152, 190, 808, 456],
        "note": "성벽·쌍탑 성문 정면 입체감을 살리면서 바닥 8×4 대형 타일의 세로 시야를 자연스럽게 확장",
        "pros": "입체감 + 바닥 시야 균형형 · 기존 37px 캐릭터·96px 보스 입체 시점과 위화감 제로",
    },
    {
        "id": "s1_cam_62deg",
        "code": "2",
        "deg": 62,
        "tag": "시안 2 · 62° (추천)",
        "name": "62° 클래식 탑다운 액션 RPG",
        "accent": "#6df2b4",
        "raw": BRAIN_DIR / "s1_cam_62deg_1797925352383.jpg",
        "native": NAT_DIR / "s1_cam_62deg.png",
        "rect_box": [152, 174, 808, 472],
        "note": "젤다·세피리아·로스트아크 감성의 황금 탑다운 각도 · 성문 아치와 지붕 상단이 동시에 선명",
        "pros": "남북 이동 거리감·장판 시인성 대폭 상승 + 캐릭터/보스 입체감까지 둘 다 잡은 황금비",
    },
    {
        "id": "s1_cam_72deg",
        "code": "3",
        "deg": 72,
        "tag": "시안 3 · 72°",
        "name": "72° 하이 앵글 레이드 탑다운",
        "accent": "#67d8ff",
        "raw": BRAIN_DIR / "s1_cam_72deg_1797925354056.jpg",
        "native": NAT_DIR / "s1_cam_72deg.png",
        "rect_box": [152, 162, 808, 484],
        "note": "성벽·쌍탑 지붕을 가파르게 내려다보는 고각 레이드 시점 · 바닥 8×4 타일이 거의 정사각형에 근접",
        "pros": "FF14·로아 레이드 기믹(십자·도넛·좌우 천칭) 거리 판독이 매우 직관적",
    },
    {
        "id": "s1_cam_75deg",
        "code": "4",
        "deg": 75,
        "tag": "시안 4 · 75° (신규)",
        "name": "75° 스탠다드 하이 레이드 탑다운",
        "accent": "#52e6ff",
        "raw": BRAIN_DIR / "s1_cam_75deg_1797926263981.jpg",
        "native": NAT_DIR / "s1_cam_75deg.png",
        "rect_box": [152, 160, 808, 486],
        "note": "72°와 77° 사이 정밀 각도 · 쌍탑 성문 아치·지붕 입체감과 96.6% 정사각 바닥 시야를 완벽 절충",
        "pros": "건축 존재감·성벽 균열·레이드 장판 거리감 3박자가 가장 정밀하게 맞물리는 각도",
    },
    {
        "id": "s1_cam_77deg",
        "code": "5",
        "deg": 77,
        "tag": "시안 5 · 77°",
        "name": "77° 미드-하이 버드아이 탑다운",
        "accent": "#4bf0e0",
        "raw": BRAIN_DIR / "s1_cam_77deg_1797925907616.jpg",
        "native": NAT_DIR / "s1_cam_77deg.png",
        "rect_box": [152, 159, 808, 487],
        "note": "72°와 82°의 정확한 중간 정사영 각도 · 성문 아치와 성벽 균열 정면을 살리면서 바닥 비율 97.4% 확보",
        "pros": "건축 입체감 잔존 + 사실상 정사각에 가까운 8×4 타일 거리감의 최상위 스위트스폿",
    },
    {
        "id": "s1_cam_82deg",
        "code": "6",
        "deg": 82,
        "tag": "시안 6 · 82°",
        "name": "82° 초고각 버드아이 탑다운",
        "accent": "#f4ca60",
        "raw": BRAIN_DIR / "s1_cam_82deg_1797925429378.jpg",
        "native": NAT_DIR / "s1_cam_82deg.png",
        "rect_box": [152, 156, 808, 490],
        "note": "벽면 정면이 얇은 테두리만 남고 성벽 상단과 4개 금빛 피라미드 첨탑을 거의 수직으로 조망",
        "pros": "탄막·슈팅·전술 레이드급 360° 균일 거리감 · 상단 벽에 캐릭터가 가릴 일 없음",
    },
    {
        "id": "s1_cam_90deg",
        "code": "7",
        "deg": 90,
        "tag": "시안 7 · 90°",
        "name": "90° 완전 수직 오버헤드 탑다운",
        "accent": "#ff7c94",
        "raw": BRAIN_DIR / "s1_cam_90deg_v2_1797925455234.jpg",
        "native": NAT_DIR / "s1_cam_90deg.png",
        "rect_box": [152, 154, 808, 492],
        "note": "벽 정면 0px · 완전 수직 천정 시점의 정사각형 8×4 전술 배틀맵(그림자로만 높이 표현)",
        "pros": "1:1 완전 정사각 타일·오차 없는 원형 장판 판정 (단, 3/4 시점 캐릭터와 각도 차이 확인 필요)",
    },
]


def entity_positions(box: list[int]) -> tuple[list, list, list]:
    x1, y1, x2, y2 = box
    cx, cy = (x1 + x2) // 2, (y1 + y2) // 2
    w, h = x2 - x1, y2 - y1
    bosses_n = [("s1_normal", cx, int(cy - h * 0.05), False)]
    bosses_h = [("s1_hard", cx, int(cy - h * 0.03), False)]
    heroes = [
        ("guardian", int(cx - w * 0.17), int(cy + h * 0.12), False),
        ("lance", int(cx + w * 0.17), int(cy + h * 0.12), True),
        ("chrono", int(cx - w * 0.28), int(cy + h * 0.30), False),
        ("nebula", int(cx + w * 0.28), int(cy + h * 0.30), True),
    ]
    return bosses_n, bosses_h, heroes


def build_sheet(native_maps: dict[str, Image.Image], heroes: dict, bosses: dict) -> None:
    f_title = m7.load_font(27, bold=True)
    f_sub = m7.load_font(14.5, bold=False)
    f_card = m7.load_font(15.5, bold=True)
    f_tag = m7.load_font(12, bold=True)
    f_sm = m7.load_font(12, bold=False)

    pad = 24
    gap = 18
    cw, ch = 560, 350  # 3 columns x 3 rows (top 3: 42/52/62, middle 3: 72/77/82, bottom centered: 90!)
    foot_h = 60
    card_h = ch + foot_h + 38

    cols = 3
    rows = (len(ANGLES) + cols - 1) // cols
    W = pad * 2 + cw * cols + gap * (cols - 1)
    top_h = 92
    H = top_h + rows * (card_h + gap) + 12

    sheet = Image.new("RGBA", (W, H), (14, 13, 23, 255))
    d = ImageDraw.Draw(sheet)

    d.text((pad, 16), "ASTELLA STAGE 1 · 카메라 내려다보는 각도 7시안 비교표 (기준 42° → 52° · 62° · 72° · 75° · 77° · 82° · 90°)", fill=(246, 214, 124, 255), font=f_title)
    d.text((pad, 52), "동일 Stage 1(마을 광장 · 8×4 대형 타일 · 4모서리 직사각형 · 시안 A) 기준 정사영 각도별 비교 · Party8 37px 신캐 & 수호 석상(96px) 1:1 실배치", fill=(182, 198, 232, 255), font=f_sub)

    for idx, a in enumerate(ANGLES):
        r, c = divmod(idx, cols)
        # Center the last row if it has fewer than 3 cards
        row_items = min(cols, len(ANGLES) - r * cols)
        row_offset_x = (cols - row_items) * (cw + gap) // 2
        x0 = pad + row_offset_x + c * (cw + gap)
        y0 = top_h + r * (card_h + gap)
        col = tuple(int(a["accent"][i : i + 2], 16) for i in (1, 3, 5))

        d.rounded_rectangle([x0, y0, x0 + cw, y0 + card_h], radius=12, fill=(23, 22, 37, 255), outline=(*col, 220), width=2)
        tw = int(d.textlength(a["tag"], font=f_tag)) + 16
        d.rounded_rectangle([x0 + 10, y0 + 8, x0 + 10 + tw, y0 + 30], radius=6, fill=(*col, 255))
        d.text((x0 + 18, y0 + 10), a["tag"], fill=(16, 14, 26, 255), font=f_tag)
        d.text((x0 + 18 + tw, y0 + 9), m7.fit_text(d, a["name"], f_card, cw - tw - 28), fill=(248, 246, 254, 255), font=f_card)

        bn, bh, hs = entity_positions(a["rect_box"])
        m_stub = {"bosses_normal": bn, "bosses_hard": bh, "heroes": hs}
        comp = m7.composite_map(native_maps[a["id"]], m_stub, heroes, bosses, hard=False)
        thumb = comp.resize((cw - 4, ch), Image.Resampling.LANCZOS)
        sheet.paste(thumb, (x0 + 2, y0 + 36))

        fy = y0 + 36 + ch + 8
        d.text((x0 + 12, fy), m7.fit_text(d, a["note"], f_sm, cw - 24), fill=(218, 222, 242, 255), font=f_sm)
        d.text((x0 + 12, fy + 22), m7.fit_text(d, f"장점: {a['pros']}", f_sm, cw - 24), fill=(118, 232, 186, 255), font=f_sm)

    sheet.convert("RGB").save(SHEET_PATH, format="PNG", optimize=True)
    print(f"Saved Stage 1 5-Camera-Angle Comparison Sheet: {SHEET_PATH} ({W}x{H})")


def build_html(native_maps: dict[str, Image.Image], heroes: dict, bosses: dict) -> None:
    items = []
    for a in ANGLES:
        bn, bh, hs = entity_positions(a["rect_box"])
        items.append({
            "id": a["id"], "code": a["code"], "deg": a["deg"], "tag": a["tag"],
            "name": a["name"], "accent": a["accent"], "rect_box": a["rect_box"],
            "note": a["note"], "pros": a["pros"], "file": a["native"].name,
            "sinT": round(math.sin(math.radians(a["deg"])), 3),
            "bosses_normal": bn, "bosses_hard": bh, "heroes": hs,
        })

    payload = {
        "angles": items,
        "mapUris": {k: m7.pil_to_data_uri(im) for k, im in native_maps.items()},
        "heroUris": {k: m7.pil_to_data_uri(im) for k, im in heroes.items()},
        "bossUris": {k: m7.pil_to_data_uri(im) for k, (im, _, _) in bosses.items()},
        "bossMeta": {k: {"fx": fx, "fy": fy} for k, (_, fx, fy) in bosses.items()},
    }
    data_json = json.dumps(payload, ensure_ascii=False)

    html = f"""<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=2.5" />
<title>ASTELLA STAGE 1 · 카메라 내려다보는 각도 5시안 비교 갤러리</title>
<style>
  :root {{
    --bg:#0e0d17; --panel:#161524; --card:#1d1c30; --border:#353258;
    --gold:#f4ca60; --mint:#6df2b4; --violet:#c89bff; --cyan:#67d8ff; --rose:#ff7c94;
    --text:#f4f3fc; --muted:#a6a7c8;
  }}
  * {{ box-sizing:border-box; }}
  html, body {{ margin:0; padding:0; max-width:100%; overflow-x:clip; background:var(--bg); color:var(--text); font-family:"Pretendard","Malgun Gothic",sans-serif; line-height:1.45; }}
  header {{ position:sticky; top:0; z-index:40; background:rgba(14,13,23,0.96); backdrop-filter:blur(10px); border-bottom:1px solid var(--border); padding:12px 16px; }}
  .wrap {{ max-width:1640px; margin:0 auto; }}
  .hdr-top {{ display:flex; flex-wrap:wrap; align-items:center; justify-content:space-between; gap:10px; }}
  h1 {{ margin:0; font-size:clamp(16px,2vw,22px); color:var(--gold); }}
  .sub {{ font-size:12px; color:var(--muted); margin-top:2px; }}
  .toolbar {{ display:flex; flex-wrap:wrap; gap:8px; align-items:center; margin-top:10px; padding-top:10px; border-top:1px solid rgba(255,255,255,0.07); }}
  .btn {{ background:#23213a; color:var(--text); border:1px solid #3f3b64; border-radius:8px; padding:5px 10px; font-size:12px; cursor:pointer; }}
  .btn:hover {{ border-color:#8278c2; background:#2d2a49; }}
  .btn.active {{ background:var(--gold); color:#161321; border-color:var(--gold); font-weight:800; }}
  .btn.active-mint {{ background:var(--mint); color:#0a2016; border-color:var(--mint); font-weight:800; }}
  .btn.active-violet {{ background:var(--violet); color:#1a1029; border-color:var(--violet); font-weight:800; }}
  .btn.active-rose {{ background:var(--rose); color:#260a12; border-color:var(--rose); font-weight:800; }}
  .btn.active-cyan {{ background:var(--cyan); color:#091d28; border-color:var(--cyan); font-weight:800; }}

  main {{ max-width:1640px; margin:0 auto; padding:16px; }}

  .slider-panel {{
    background:var(--panel); border:1px solid var(--border); border-radius:14px;
    padding:14px 16px; margin-bottom:18px;
  }}
  .slider-top {{ display:flex; flex-wrap:wrap; align-items:center; justify-content:space-between; gap:10px; margin-bottom:10px; }}
  .angle-pills {{ display:flex; flex-wrap:wrap; gap:6px; }}
  .slider-stage {{ display:flex; flex-direction:column; align-items:center; gap:10px; }}
  #heroCanvas {{ max-width:100%; width:960px; height:auto; image-rendering:pixelated; image-rendering:crisp-edges; border-radius:10px; border:1px solid rgba(255,255,255,0.16); cursor:zoom-in; }}
  input[type=range] {{ width:min(760px, 100%); accent-color:var(--mint); cursor:pointer; }}

  .grid-3 {{ display:grid; grid-template-columns:repeat(3,minmax(0,1fr)); gap:14px; }}
  @media (max-width:1180px) {{ .grid-3 {{ grid-template-columns:repeat(2,minmax(0,1fr)); }} }}
  @media (max-width:780px) {{ .grid-3 {{ grid-template-columns:1fr; }} }}

  .card {{ background:var(--card); border:1px solid var(--border); border-radius:12px; overflow:hidden; display:flex; flex-direction:column; }}
  .card-hdr {{ padding:9px 12px; display:flex; align-items:center; justify-content:space-between; gap:6px; border-bottom:1px solid rgba(255,255,255,0.07); }}
  .pill {{ font-size:11px; font-weight:800; padding:2px 8px; border-radius:999px; color:#141220; }}
  .canvas-wrap {{ background:#090810; cursor:zoom-in; }}
  canvas.map-cv {{ width:100%; height:auto; display:block; image-rendering:pixelated; image-rendering:crisp-edges; }}
  .card-foot {{ padding:10px 12px; font-size:12px; display:flex; flex-direction:column; gap:4px; }}
  .pros {{ color:var(--mint); font-size:11.5px; }}

  .modal {{ position:fixed; inset:0; z-index:100; display:none; background:rgba(8,7,15,0.95); backdrop-filter:blur(8px); flex-direction:column; padding:14px; }}
  .modal.open {{ display:flex; }}
  .modal-bar {{ max-width:1580px; width:100%; margin:0 auto 10px; display:flex; flex-wrap:wrap; align-items:center; justify-content:space-between; gap:8px; background:var(--panel); border:1px solid var(--border); border-radius:10px; padding:8px 12px; }}
  .modal-body {{ flex:1; overflow:auto; display:flex; align-items:center; justify-content:center; }}
  #modalCanvas {{ image-rendering:pixelated; image-rendering:crisp-edges; border:1px solid rgba(255,255,255,0.18); border-radius:8px; }}
  .kbd {{ font-size:10.5px; padding:1px 5px; border-radius:4px; background:#2b2846; border:1px solid #4d477a; color:#ddd; }}
</style>
</head>
<body>
<header>
  <div class="wrap">
    <div class="hdr-top">
      <div>
        <h1>ASTELLA STAGE 1 · 카메라 내려다보는 각도 7시안 비교 (42° 기준 → 52° · 62° · 72° · 75° · 77° · 82° · 90°)</h1>
        <div class="sub">동일 8×4 대형 타일 직사각형 · Party8 37px 신캐 & 수호 석상 1:1 실배치 · 카메라 각도에 맞춘 장판 비율 자동 연동</div>
      </div>
    </div>
    <div class="toolbar">
      <button class="btn active-mint" id="togHeroes" onclick="toggleOpt('heroes')">파티 4인 (37px)</button>
      <button class="btn active-violet" id="togBoss" onclick="toggleOpt('boss')">보스 표시 (96px)</button>
      <button class="btn" id="togHard" onclick="toggleOpt('hard')">하드 각성 (128px)</button>
      <button class="btn active-cyan" id="togTelegraph" onclick="toggleOpt('telegraph')">전투 장판 (각도별 타원 연동)</button>
      <button class="btn" id="togBox" onclick="toggleOpt('box')">8×4 타일 경계선</button>
    </div>
  </div>
</header>

<main>
  <section class="slider-panel">
    <div class="slider-top">
      <div>
        <strong id="heroTitle" style="font-size:16px;color:var(--mint);"></strong>
        <div id="heroNote" style="font-size:12.5px;color:#cfd0ea;margin-top:2px;"></div>
      </div>
      <div class="angle-pills" id="anglePills"></div>
    </div>
    <div class="slider-stage">
      <input type="range" id="pitchRange" min="0" max="7" step="1" value="4" oninput="setSliderIdx(Number(this.value))" />
      <canvas id="heroCanvas" width="960" height="600" onclick="openModal(state.sliderIdx)"></canvas>
    </div>
  </section>

  <section class="grid-3" id="gridRoot"></section>
</main>

<div class="modal" id="modal">
  <div class="modal-bar">
    <strong id="modalTitle" style="color:var(--gold);font-size:15px;"></strong>
    <div style="display:flex;gap:6px;flex-wrap:wrap;align-items:center;">
      <button class="btn" onclick="openModal(0)">42° <span class="kbd">0</span></button>
      <button class="btn" onclick="openModal(1)">52° <span class="kbd">1</span></button>
      <button class="btn" onclick="openModal(2)">62° <span class="kbd">2</span></button>
      <button class="btn" onclick="openModal(3)">72° <span class="kbd">3</span></button>
      <button class="btn" onclick="openModal(4)">75° <span class="kbd">4</span></button>
      <button class="btn" onclick="openModal(5)">77° <span class="kbd">5</span></button>
      <button class="btn" onclick="openModal(6)">82° <span class="kbd">6</span></button>
      <button class="btn" onclick="openModal(7)">90° <span class="kbd">7</span></button>
      <button class="btn" onclick="toggleOpt('hard')">노멀↔하드 <span class="kbd">H</span></button>
      <button class="btn" onclick="setScale(1)">1×</button>
      <button class="btn" onclick="setScale(1.25)">1.25×</button>
      <button class="btn" onclick="setScale(1.5)">1.5×</button>
      <button class="btn" onclick="closeModal()">닫기 <span class="kbd">ESC</span></button>
    </div>
  </div>
  <div class="modal-body" onclick="if(event.target===this)closeModal()"><canvas id="modalCanvas" width="960" height="600"></canvas></div>
</div>

<script>
const DATA = {data_json};
const state = {{ sliderIdx: 4, heroes: true, boss: true, hard: false, telegraph: true, box: false, modalIdx: -1, scale: 1.25 }};
const cache = {{ maps:{{}}, heroes:{{}}, bosses:{{}} }};
const load = s => new Promise(r => {{ const i=new Image(); i.onload=()=>r(i); i.src=s; }});

async function init() {{
  const tasks = [];
  for (const [k,v] of Object.entries(DATA.mapUris)) tasks.push(load(v).then(i=>cache.maps[k]=i));
  for (const [k,v] of Object.entries(DATA.heroUris)) tasks.push(load(v).then(i=>cache.heroes[k]=i));
  for (const [k,v] of Object.entries(DATA.bossUris)) tasks.push(load(v).then(i=>cache.bosses[k]=i));
  await Promise.all(tasks);

  document.getElementById('anglePills').innerHTML = DATA.angles.map((a, i) => `
    <button class="btn" id="pill_${{i}}" onclick="setSliderIdx(${{i}})">${{a.deg}}°</button>`).join('');

  document.getElementById('gridRoot').innerHTML = DATA.angles.map((a, i) => `
    <article class="card" style="border-color:${{a.accent}}99">
      <div class="card-hdr">
        <div style="display:flex;align-items:center;gap:7px;flex-wrap:wrap;">
          <span class="pill" style="background:${{a.accent}}">${{a.tag}}</span>
          <strong style="font-size:13.5px;">${{a.name}}</strong>
        </div>
        <button class="btn" onclick="openModal(${{i}})">확대</button>
      </div>
      <div class="canvas-wrap" onclick="openModal(${{i}})"><canvas class="map-cv" id="cv_${{a.id}}" width="960" height="600"></canvas></div>
      <div class="card-foot">
        <div>${{a.note}}</div>
        <div class="pros">★ ${{a.pros}}</div>
      </div>
    </article>`).join('');

  setSliderIdx(4);
}}

function ellipse(ctx,cx,cy,rx,ry,fill,stroke,lw=2) {{
  ctx.save(); ctx.beginPath(); ctx.ellipse(cx,cy,rx,ry,0,0,Math.PI*2);
  if(fill){{ctx.fillStyle=fill;ctx.fill();}} if(stroke){{ctx.strokeStyle=stroke;ctx.lineWidth=lw;ctx.stroke();}} ctx.restore();
}}

function draw(canvas, a) {{
  const ctx = canvas.getContext('2d');
  ctx.imageSmoothingEnabled = false;
  ctx.clearRect(0,0,960,600);
  ctx.drawImage(cache.maps[a.id], 0, 0, 960, 600);

  const [x1,y1,x2,y2] = a.rect_box;
  const cx = (x1+x2)/2, cy = (y1+y2)/2, w = x2-x1, h = y2-y1;

  if (state.box) {{
    ctx.save();
    ctx.strokeStyle = 'rgba(109,242,180,0.95)'; ctx.lineWidth = 2.5;
    ctx.strokeRect(x1, y1, w, h);
    ctx.strokeStyle = 'rgba(103,216,255,0.35)'; ctx.lineWidth = 1;
    for (let i=1;i<8;i++) {{ const x = x1 + w*i/8; ctx.beginPath(); ctx.moveTo(x,y1); ctx.lineTo(x,y2); ctx.stroke(); }}
    for (let j=1;j<4;j++) {{ const y = y1 + h*j/4; ctx.beginPath(); ctx.moveTo(x1,y); ctx.lineTo(x2,y); ctx.stroke(); }}
    ctx.restore();
  }}

  if (state.telegraph) {{
    // Pitch-accurate foreshortened raid AoEs! ry = rx * sin(pitch)
    const s = a.sinT;
    ctx.save();
    const armY = Math.round(28 * s);
    ctx.fillStyle = 'rgba(235,52,68,0.22)'; ctx.strokeStyle = 'rgba(255,100,110,0.88)'; ctx.lineWidth = 2;
    ctx.fillRect(x1, cy - armY, w, armY * 2); ctx.strokeRect(x1, cy - armY, w, armY * 2);
    ctx.fillRect(cx - 30, y1, 60, h); ctx.strokeRect(cx - 30, y1, 60, h);
    ellipse(ctx, cx, cy, 86, Math.round(86 * s), 'rgba(235,52,68,0.20)', 'rgba(255,105,112,0.92)', 2);
    ellipse(ctx, cx, cy + Math.round(54 * s), 36, Math.round(36 * s), 'rgba(244,202,96,0.25)', 'rgba(255,224,112,0.96)', 2.5);
    ctx.restore();
  }}

  const ents = [];
  if (state.boss) {{
    const bList = state.hard ? a.bosses_hard : a.bosses_normal;
    for (const [bid,bx,by,flip] of bList) {{ const bm = DATA.bossMeta[bid]; ents.push({{y:by,kind:'boss',img:cache.bosses[bid],x:bx,fx:bm.fx,fy:bm.fy,flip}}); }}
  }}
  if (state.heroes) {{
    for (const [hk,hx,hy,flip] of a.heroes) ents.push({{y:hy,kind:'hero',img:cache.heroes[hk],x:hx,fx:32,fy:58,flip}});
  }}
  ents.sort((a,b)=>a.y-b.y);
  for (const e of ents) {{
    const s = a.sinT;
    if (e.kind==='boss') ellipse(ctx, e.x, e.y, state.hard?34:26, Math.round((state.hard?24:18)*s), 'rgba(14,10,24,0.48)', null);
    else ellipse(ctx, e.x, e.y, 11, Math.round(8*s), 'rgba(14,10,24,0.45)', null);
    ctx.save(); ctx.imageSmoothingEnabled=false;
    if (e.flip) {{ ctx.translate(e.x, e.y - e.fy); ctx.scale(-1,1); ctx.drawImage(e.img, -e.fx, 0); }}
    else ctx.drawImage(e.img, e.x - e.fx, e.y - e.fy);
    ctx.restore();
  }}
}}

function setSliderIdx(idx) {{
  state.sliderIdx = idx;
  document.getElementById('pitchRange').value = idx;
  const a = DATA.angles[idx];
  document.getElementById('heroTitle').textContent = `[${{a.tag}}] ${{a.name}}  (바닥 세로 비율 sin ${{a.deg}}° = ${{a.sinT}})`;
  document.getElementById('heroTitle').style.color = a.accent;
  document.getElementById('heroNote').textContent = `${{a.note}}  ·  ★ ${{a.pros}}`;
  DATA.angles.forEach((_, i) => document.getElementById('pill_' + i).classList.toggle('active-mint', i === idx));
  redraw();
}}

function redraw() {{
  draw(document.getElementById('heroCanvas'), DATA.angles[state.sliderIdx]);
  for (const a of DATA.angles) draw(document.getElementById('cv_' + a.id), a);
  if (state.modalIdx >= 0) drawModal();
}}

function toggleOpt(k) {{
  state[k] = !state[k];
  const cfg = {{heroes:['togHeroes','active-mint'],boss:['togBoss','active-violet'],hard:['togHard','active-rose'],telegraph:['togTelegraph','active-cyan'],box:['togBox','active']}};
  document.getElementById(cfg[k][0]).classList.toggle(cfg[k][1], state[k]);
  redraw();
}}
function openModal(i) {{ state.modalIdx = i; document.getElementById('modal').classList.add('open'); drawModal(); }}
function closeModal() {{ state.modalIdx = -1; document.getElementById('modal').classList.remove('open'); }}
function setScale(s) {{ state.scale = s; drawModal(); }}
function drawModal() {{
  const a = DATA.angles[state.modalIdx]; if (!a) return;
  document.getElementById('modalTitle').textContent = `[${{a.tag}}] ${{a.name}} — ${{state.hard?'하드 각성 (128px)':'노멀 (96px)'}}`;
  const cv = document.getElementById('modalCanvas');
  cv.style.width = Math.round(960 * state.scale) + 'px';
  cv.style.height = Math.round(600 * state.scale) + 'px';
  draw(cv, a);
}}
window.addEventListener('keydown', e => {{
  if (state.modalIdx >= 0) {{
    if (e.key==='Escape') closeModal();
    else if ('01234567'.includes(e.key)) openModal(Number(e.key));
    else if (e.key.toLowerCase()==='h') toggleOpt('hard');
  }} else if ('01234567'.includes(e.key)) {{
    setSliderIdx(Number(e.key));
  }}
}});
init();
</script>
</body>
</html>"""

    for path in HTML_PATHS:
        path.write_text(html, encoding="utf-8")
        print(f"Saved Stage 1 Camera Angles HTML Gallery: {path} ({path.stat().st_size / 1024:.1f} KB)")


def main() -> None:
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    NAT_DIR.mkdir(parents=True, exist_ok=True)

    heroes = {k: m7.load_party8_hero(p) for k, p in m7.HERO_PATHS.items()}
    bosses = {
        k: (Image.open(m7.BOSS_SPECS[k]["path"]).convert("RGBA"), m7.BOSS_SPECS[k]["fx"], m7.BOSS_SPECS[k]["fy"])
        for k in ("s1_normal", "s1_hard")
    }

    native_maps: dict[str, Image.Image] = {}
    for a in ANGLES:
        if a["raw"] is None:
            native_maps[a["id"]] = Image.open(a["native"]).convert("RGB")
        else:
            raw_dst = RAW_DIR / f"{a['id']}.jpg"
            shutil.copy2(a["raw"], raw_dst)
            native_maps[a["id"]] = m7.convert_to_native_pixel_map(raw_dst, a["native"], fit_mode="crop", max_colors=96)
            print(f"Processed {a['native'].name} -> 960x600")

    build_sheet(native_maps, heroes, bosses)
    build_html(native_maps, heroes, bosses)
    print("DONE: Stage 1 5-Camera-Angle comparison package ready.")


if __name__ == "__main__":
    main()
