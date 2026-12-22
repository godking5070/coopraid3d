"""
Astella Part 1 — Stage 6 Clocktower Main Gate Monumental Redesign Comparison Builder
Compares Existing Stage 6 vs 3 Monumental Style A Proposals (all 960x600, PPU=16, 2:1 ISO)
with 1:1 Twin Janus (Alpha & Omega, Normal 96px / Hard 128px) + 4 Party8 37px Heroes!

Outputs:
  Map-Production/Part1-AllMaps-StyleA/Stage6-Redesign-3Proposals/
    - Raw/stage6_prop{1,2,3}.jpg
    - Native-960x600/stage6_prop{1,2,3}.png
    - Preview-Stage6-Redesign-Compare.png (2x2 Before vs 3 Proposals with 1:1 Twin Janus + Party8)
    - index.html
  Plus root convenience copy:
    - <repo_root>/맵_스테이지6_시계탑_리디자인_비교갤러리.html
"""
from __future__ import annotations

import base64
import io
import json
import shutil
import sys
from pathlib import Path

from PIL import Image, ImageDraw

TOOLS_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(TOOLS_DIR))
import build_part1_all7_maps as m7

REPO_ROOT = m7.REPO_ROOT
BRAIN_DIR = m7.BRAIN_DIR
OUT_ROOT = REPO_ROOT / "Map-Production" / "Part1-AllMaps-StyleA" / "Stage6-Redesign-3Proposals"
RAW_DIR = OUT_ROOT / "Raw"
NAT_DIR = OUT_ROOT / "Native-960x600"
SHEET_PATH = OUT_ROOT / "Preview-Stage6-Redesign-Compare.png"
HTML_PATHS = [
    OUT_ROOT / "index.html",
    REPO_ROOT / "맵_스테이지6_시계탑_리디자인_비교갤러리.html",
]

EXISTING_PATH = REPO_ROOT / "Map-Production" / "Part1-AllMaps-StyleA" / "Native-960x600" / "06_stage6_clocktower_gate.png"

PROPOSALS = [
    {
        "id": "stage6_existing",
        "code": "0",
        "tag": "기존안 (Before)",
        "name": "기존 Stage 6 · 시계탑 정문",
        "accent": "#8f94b8",
        "raw": None,
        "native": EXISTING_PATH,
        "note": "비교 기준 · 상단 외곽이 빈 밤하늘이고 정문 규모가 다소 소박했던 1차안",
        "center": (480, 332),
        "stakes": [(258, 376), (378, 444), (582, 444), (702, 376)],
        "bosses_normal": [("s6_alpha_normal", 412, 316, False), ("s6_omega_normal", 548, 316, True)],
        "bosses_hard": [("s6_alpha_hard", 408, 322, False), ("s6_omega_hard", 552, 322, True)],
        "heroes": [("guardian", 362, 362, False), ("lance", 596, 362, True), ("chrono", 436, 404, False), ("nebula", 528, 404, True)],
    },
    {
        "id": "stage6_prop1_cathedral_rose",
        "code": "1",
        "tag": "리디자인 시안 1",
        "name": "대성당 스테인드글라스 장미창 시계탑",
        "accent": "#c89bff",
        "raw": BRAIN_DIR / "stage6_v2_prop1_cathedral_rose_1797906791126.jpg",
        "native": NAT_DIR / "stage6_prop1_cathedral_rose.png",
        "note": "거대 스테인드글라스 장미창 시계 + 좌우 대성당 톱니 금고 + 웅장한 회랑과 남쪽 정면 계단 · Stage 5 재판소와 완벽 연결",
        "center": (480, 356),
        "stakes": [(262, 412), (402, 476), (558, 476), (698, 412)],
        "bosses_normal": [("s6_alpha_normal", 414, 340, False), ("s6_omega_normal", 546, 340, True)],
        "bosses_hard": [("s6_alpha_hard", 410, 346, False), ("s6_omega_hard", 550, 346, True)],
        "heroes": [("guardian", 358, 388, False), ("lance", 602, 388, True), ("chrono", 434, 434, False), ("nebula", 526, 434, True)],
    },
    {
        "id": "stage6_prop2_armillary_citadel",
        "code": "2",
        "tag": "리디자인 시안 2",
        "name": "천구(天球) 아밀러리 대시계 성채",
        "accent": "#f4ca60",
        "raw": BRAIN_DIR / "stage6_v2_prop2_armillary_citadel_v2_1797906822757.jpg",
        "native": NAT_DIR / "stage6_prop2_armillary_citadel.png",
        "note": "밤하늘 아래 우뚝 솟은 이중 고딕 천문 시계탑 + 황금 천구(아밀러리) & 천문 시계판 + 별빛 안개 속 거대 톱니와 스테인드글라스 첨탑",
        "center": (480, 366),
        "stakes": [(222, 412), (374, 488), (586, 488), (738, 412)],
        "bosses_normal": [("s6_alpha_normal", 410, 354, False), ("s6_omega_normal", 550, 354, True)],
        "bosses_hard": [("s6_alpha_hard", 406, 360, False), ("s6_omega_hard", 554, 360, True)],
        "heroes": [("guardian", 354, 404, False), ("lance", 606, 404, True), ("chrono", 430, 448, False), ("nebula", 530, 448, True)],
    },
    {
        "id": "stage6_prop3_sanctuary_mainspring",
        "code": "3",
        "tag": "리디자인 시안 3",
        "name": "성광 태엽 대성당 격리성문",
        "accent": "#6df2b4",
        "raw": BRAIN_DIR / "stage6_v2_prop3_sanctuary_mainspring_1797906851727.jpg",
        "native": NAT_DIR / "stage6_prop3_sanctuary_mainspring.png",
        "note": "여명의 성소(대기실)의 별빛 해자·폭포·스테인드글라스 회랑을 계승한 Part 1 대미 · 천사상 아치 속 거대 태엽 & 사파이어 천체 시계문",
        "center": (480, 344),
        "stakes": [(262, 386), (406, 456), (554, 456), (698, 386)],
        "bosses_normal": [("s6_alpha_normal", 410, 326, False), ("s6_omega_normal", 550, 326, True)],
        "bosses_hard": [("s6_alpha_hard", 406, 332, False), ("s6_omega_hard", 554, 332, True)],
        "heroes": [("guardian", 356, 376, False), ("lance", 604, 376, True), ("chrono", 434, 418, False), ("nebula", 526, 418, True)],
    },
]


def build_sheet(native_maps: dict[str, Image.Image], heroes: dict, bosses: dict) -> None:
    f_title = m7.load_font(26, bold=True)
    f_sub = m7.load_font(14, bold=False)
    f_card = m7.load_font(16, bold=True)
    f_tag = m7.load_font(12, bold=True)
    f_sm = m7.load_font(12.5, bold=False)

    pad = 24
    gap = 20
    cw, ch = 720, 450
    foot_h = 54
    card_h = ch + foot_h + 40

    W = pad * 2 + cw * 2 + gap
    top_h = 92
    H = top_h + 2 * (card_h + gap) + 12

    sheet = Image.new("RGBA", (W, H), (14, 13, 23, 255))
    d = ImageDraw.Draw(sheet)

    d.text((pad, 16), "ASTELLA STAGE 6 · 시계탑 정문 웅장함 리디자인 3종 비교 (기존안 vs 시안 1·2·3)", fill=(246, 214, 124, 255), font=f_title)
    d.text((pad, 52), "시안 A(클린 스테인드글라스 · 여명의 성소 & 성채 재판소 세계 테마 통일) · 960×600 (PPU 16) · 쌍둥이 야누스(96px) & Party8 4인(37px) 1:1 실배치", fill=(182, 198, 232, 255), font=f_sub)

    for idx, p in enumerate(PROPOSALS):
        r, c = divmod(idx, 2)
        x0 = pad + c * (cw + gap)
        y0 = top_h + r * (card_h + gap)
        col = tuple(int(p["accent"][i : i + 2], 16) for i in (1, 3, 5))

        d.rounded_rectangle([x0, y0, x0 + cw, y0 + card_h], radius=12, fill=(23, 22, 37, 255), outline=(*col, 220), width=2)
        tw = int(d.textlength(p["tag"], font=f_tag)) + 18
        d.rounded_rectangle([x0 + 12, y0 + 8, x0 + 12 + tw, y0 + 32], radius=6, fill=(*col, 255))
        d.text((x0 + 21, y0 + 11), p["tag"], fill=(18, 14, 28, 255), font=f_tag)
        d.text((x0 + 22 + tw, y0 + 9), p["name"], fill=(248, 246, 254, 255), font=f_card)

        comp = m7.composite_map(native_maps[p["id"]], p, heroes, bosses, hard=False)
        thumb = comp.resize((cw - 4, ch), Image.Resampling.LANCZOS)
        sheet.paste(thumb, (x0 + 2, y0 + 38))

        fy = y0 + 38 + ch + 8
        d.text((x0 + 14, fy), m7.fit_text(d, p["note"], f_sm, cw - 28), fill=(218, 222, 242, 255), font=f_sm)
        d.text((x0 + 14, fy + 24), f"파일: {p['native'].name}  |  960×600 · PPU 16 · 2:1 ISO", fill=(146, 152, 188, 255), font=f_sm)

    sheet.convert("RGB").save(SHEET_PATH, format="PNG", optimize=True)
    print(f"Saved Stage 6 Redesign Comparison Sheet: {SHEET_PATH} ({W}x{H})")


def build_html(native_maps: dict[str, Image.Image], heroes: dict, bosses: dict) -> None:
    payload = {
        "proposals": [
            {k: v for k, v in p.items() if k not in ("raw", "native")} | {"file": p["native"].name}
            for p in PROPOSALS
        ],
        "mapUris": {pid: m7.pil_to_data_uri(im) for pid, im in native_maps.items()},
        "heroUris": {hk: m7.pil_to_data_uri(im) for hk, im in heroes.items()},
        "bossUris": {bk: m7.pil_to_data_uri(im) for bk, (im, _, _) in bosses.items()},
        "bossMeta": {bk: {"fx": fx, "fy": fy} for bk, (_, fx, fy) in bosses.items()},
    }
    data_json = json.dumps(payload, ensure_ascii=False)

    html = f"""<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=2.5" />
<title>ASTELLA STAGE 6 · 시계탑 정문 리디자인 3종 비교 갤러리</title>
<style>
  :root {{
    --bg:#0e0d17; --panel:#161524; --card:#1d1c30; --border:#353258;
    --gold:#f4ca60; --mint:#6df2b4; --violet:#c89bff; --cyan:#67d8ff; --rose:#ff7c94;
    --text:#f4f3fc; --muted:#a6a7c8;
  }}
  * {{ box-sizing:border-box; }}
  html, body {{ margin:0; padding:0; background:var(--bg); color:var(--text); font-family:"Pretendard","Malgun Gothic",sans-serif; line-height:1.45; }}
  header {{ position:sticky; top:0; z-index:40; background:rgba(14,13,23,0.96); backdrop-filter:blur(10px); border-bottom:1px solid var(--border); padding:12px 16px; }}
  .wrap {{ max-width:1620px; margin:0 auto; }}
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
  main {{ max-width:1620px; margin:0 auto; padding:16px; }}
  .grid-2 {{ display:grid; grid-template-columns:repeat(2,minmax(0,1fr)); gap:16px; }}
  @media (max-width:1080px) {{ .grid-2 {{ grid-template-columns:1fr; }} }}
  .card {{ background:var(--card); border:1px solid var(--border); border-radius:14px; overflow:hidden; display:flex; flex-direction:column; }}
  .card-hdr {{ padding:11px 14px; display:flex; flex-wrap:wrap; align-items:center; justify-content:space-between; gap:8px; border-bottom:1px solid rgba(255,255,255,0.07); }}
  .pill {{ font-size:11px; font-weight:800; padding:3px 9px; border-radius:999px; color:#161224; }}
  .canvas-wrap {{ background:#090810; cursor:zoom-in; display:flex; justify-content:center; }}
  canvas.map-cv {{ width:100%; height:auto; display:block; image-rendering:pixelated; image-rendering:crisp-edges; }}
  .card-foot {{ padding:11px 14px; font-size:12.5px; color:#d5d7f0; }}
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
        <h1>ASTELLA STAGE 6 · 시계탑 정문 웅장함 리디자인 3종 비교</h1>
        <div class="sub">기존안(0) vs 대성당 장미창(1) · 천구 아밀러리 성채(2) · 성광 태엽 대성당(3) · 960×600 · 야누스 쌍둥이 & Party8 1:1 실배치</div>
      </div>
    </div>
    <div class="toolbar">
      <button class="btn active-mint" id="togHeroes" onclick="toggleOpt('heroes')">파티 4인 (37px)</button>
      <button class="btn active-violet" id="togBoss" onclick="toggleOpt('boss')">야누스 쌍둥이 표시</button>
      <button class="btn" id="togHard" onclick="toggleOpt('hard')">하드 각성 쌍둥이 (128px)</button>
      <button class="btn active-cyan" id="togTelegraph" onclick="toggleOpt('telegraph')">4말뚝 · 푸른 더블카운터 장판</button>
      <button class="btn" id="togGrid" onclick="toggleOpt('grid')">16×16 마름모 그리드</button>
    </div>
  </div>
</header>
<main><div class="grid-2" id="root"></div></main>
<div class="modal" id="modal">
  <div class="modal-bar">
    <strong id="modalTitle" style="color:var(--gold);font-size:15px;"></strong>
    <div style="display:flex;gap:6px;flex-wrap:wrap;align-items:center;">
      <button class="btn" onclick="openModal(0)">기존 <span class="kbd">0</span></button>
      <button class="btn" onclick="openModal(1)">시안 1 <span class="kbd">1</span></button>
      <button class="btn" onclick="openModal(2)">시안 2 <span class="kbd">2</span></button>
      <button class="btn" onclick="openModal(3)">시안 3 <span class="kbd">3</span></button>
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
const state = {{ heroes:true, boss:true, hard:false, telegraph:true, grid:false, modalIdx:-1, scale:1.25 }};
const cache = {{ maps:{{}}, heroes:{{}}, bosses:{{}} }};
const load = s => new Promise(r => {{ const i=new Image(); i.onload=()=>r(i); i.src=s; }});

async function init() {{
  const tasks = [];
  for (const [k,v] of Object.entries(DATA.mapUris)) tasks.push(load(v).then(i=>cache.maps[k]=i));
  for (const [k,v] of Object.entries(DATA.heroUris)) tasks.push(load(v).then(i=>cache.heroes[k]=i));
  for (const [k,v] of Object.entries(DATA.bossUris)) tasks.push(load(v).then(i=>cache.bosses[k]=i));
  await Promise.all(tasks);
  document.getElementById('root').innerHTML = DATA.proposals.map((p, idx) => `
    <article class="card" style="border-color:${{p.accent}}99">
      <div class="card-hdr">
        <div style="display:flex;align-items:center;gap:8px;flex-wrap:wrap;">
          <span class="pill" style="background:${{p.accent}}">${{p.tag}}</span>
          <strong style="font-size:15.5px;">${{p.name}}</strong>
        </div>
        <button class="btn" onclick="openModal(${{idx}})">확대 비교</button>
      </div>
      <div class="canvas-wrap" onclick="openModal(${{idx}})"><canvas class="map-cv" id="cv_${{p.id}}" width="960" height="600"></canvas></div>
      <div class="card-foot">${{p.note}}</div>
    </article>`).join('');
  redraw();
}}

function ellipse(ctx,cx,cy,rx,ry,fill,stroke,lw=2) {{
  ctx.save(); ctx.beginPath(); ctx.ellipse(cx,cy,rx,ry,0,0,Math.PI*2);
  if(fill){{ctx.fillStyle=fill;ctx.fill();}} if(stroke){{ctx.strokeStyle=stroke;ctx.lineWidth=lw;ctx.stroke();}} ctx.restore();
}}

function draw(canvas, p) {{
  const ctx = canvas.getContext('2d');
  ctx.imageSmoothingEnabled = false;
  ctx.clearRect(0,0,960,600);
  ctx.drawImage(cache.maps[p.id],0,0,960,600);
  if (state.grid) {{
    const cx=480,cy=286,RX=256,RY=128;
    ctx.save(); ctx.beginPath(); ctx.moveTo(cx,cy-RY); ctx.lineTo(cx+RX,cy); ctx.lineTo(cx,cy+RY); ctx.lineTo(cx-RX,cy); ctx.closePath();
    ctx.strokeStyle='rgba(103,216,255,0.88)'; ctx.lineWidth=2; ctx.stroke(); ctx.restore();
  }}
  if (state.telegraph) {{
    for (const [sx,sy] of p.stakes) ellipse(ctx,sx,sy,30,15,'rgba(255,112,126,0.22)','rgba(255,148,156,0.95)',2);
    const bList = state.hard ? p.bosses_hard : p.bosses_normal;
    for (const [,bx,by] of bList) ellipse(ctx,bx,by+36,36,18,'rgba(72,185,255,0.28)','rgba(128,225,255,0.98)',2.5);
  }}
  const ents = [];
  if (state.boss) {{
    const bList = state.hard ? p.bosses_hard : p.bosses_normal;
    for (const [bid,bx,by,flip] of bList) {{ const bm=DATA.bossMeta[bid]; ents.push({{y:by,kind:'boss',img:cache.bosses[bid],x:bx,fx:bm.fx,fy:bm.fy,flip}}); }}
  }}
  if (state.heroes) {{
    for (const [hk,hx,hy,flip] of p.heroes) ents.push({{y:hy,kind:'hero',img:cache.heroes[hk],x:hx,fx:32,fy:58,flip}});
  }}
  ents.sort((a,b)=>a.y-b.y);
  for (const e of ents) {{
    ellipse(ctx,e.x,e.y,e.kind==='boss'?(state.hard?34:26):11,e.kind==='boss'?(state.hard?15:11):5,'rgba(14,10,24,0.48)',null);
    ctx.save(); ctx.imageSmoothingEnabled=false;
    if (e.flip) {{ ctx.translate(e.x,e.y-e.fy); ctx.scale(-1,1); ctx.drawImage(e.img,-e.fx,0); }}
    else ctx.drawImage(e.img,e.x-e.fx,e.y-e.fy);
    ctx.restore();
  }}
}}

function redraw() {{
  for (const p of DATA.proposals) draw(document.getElementById('cv_'+p.id), p);
  if (state.modalIdx >= 0) drawModal();
}}
function toggleOpt(k) {{
  state[k]=!state[k];
  const m={{heroes:['togHeroes','active-mint'],boss:['togBoss','active-violet'],hard:['togHard','active-rose'],telegraph:['togTelegraph','active-cyan'],grid:['togGrid','active']}};
  document.getElementById(m[k][0]).classList.toggle(m[k][1], state[k]);
  redraw();
}}
function openModal(i) {{ state.modalIdx=i; document.getElementById('modal').classList.add('open'); drawModal(); }}
function closeModal() {{ state.modalIdx=-1; document.getElementById('modal').classList.remove('open'); }}
function setScale(s) {{ state.scale=s; drawModal(); }}
function drawModal() {{
  const p=DATA.proposals[state.modalIdx]; if(!p)return;
  document.getElementById('modalTitle').textContent = `[${{p.tag}}] ${{p.name}} — ${{state.hard?'하드 각성 (128px)':'노멀 (96px)'}}`;
  const cv=document.getElementById('modalCanvas');
  cv.style.width=Math.round(960*state.scale)+'px'; cv.style.height=Math.round(600*state.scale)+'px';
  draw(cv,p);
}}
window.addEventListener('keydown', e => {{
  if (state.modalIdx < 0) return;
  if (e.key==='Escape') closeModal();
  else if ('0123'.includes(e.key)) openModal(Number(e.key));
  else if (e.key.toLowerCase()==='h') toggleOpt('hard');
}});
init();
</script>
</body>
</html>"""

    for path in HTML_PATHS:
        path.write_text(html, encoding="utf-8")
        print(f"Saved Stage 6 Redesign HTML Viewer: {path} ({path.stat().st_size / 1024:.1f} KB)")


def main() -> None:
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    NAT_DIR.mkdir(parents=True, exist_ok=True)

    heroes = {k: m7.load_party8_hero(p) for k, p in m7.HERO_PATHS.items()}
    bosses = {
        k: (Image.open(m7.BOSS_SPECS[k]["path"]).convert("RGBA"), m7.BOSS_SPECS[k]["fx"], m7.BOSS_SPECS[k]["fy"])
        for k in ("s6_alpha_normal", "s6_omega_normal", "s6_alpha_hard", "s6_omega_hard")
    }

    native_maps: dict[str, Image.Image] = {}
    for p in PROPOSALS:
        if p["raw"] is None:
            native_maps[p["id"]] = Image.open(p["native"]).convert("RGB")
        else:
            raw_dst = RAW_DIR / f"{p['id']}.jpg"
            shutil.copy2(p["raw"], raw_dst)
            native_maps[p["id"]] = m7.convert_to_native_pixel_map(raw_dst, p["native"], fit_mode="crop", max_colors=96)
            print(f"Processed {p['native'].name} -> 960x600")

    build_sheet(native_maps, heroes, bosses)
    build_html(native_maps, heroes, bosses)
    print("DONE: Stage 6 Redesign 3-Proposal comparison package ready.")


if __name__ == "__main__":
    main()
