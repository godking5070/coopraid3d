# -*- coding: utf-8 -*-
"""
Build the Unified 8-Character 37px Party Showcase Hub (`BossMatched-37px-Party8/index.html`)
and Overview Comparison PNG (`BossMatched-37px-Party8/Preview-Party8-37px-AllChars.png`).
Dynamically includes 01_guardian (Proposal C) plus every built character in BossMatched-37px-Party8/!
"""
import os
import sys
import json
import re
import subprocess
import tempfile
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import party8_engine as pe

ROSTER = [
    {"slug": "01_guardian",       "ko": "수호기사",    "en": "Guardian Knight", "role": "탱커 1",        "face_style": "lancer",
     "anim_dir": os.path.join(pe.LEGACY_ROOT, "BossMatched-5Concepts", "03_compact_chunky_34px", "Animations"),
     "idle_file": "Idle/guardian_c_idle_4dir_8f_sheet.png",
     "run_file":  "Run/guardian_c_run_4dir_6f_sheet.png",
     "href": "../BossMatched-5Concepts/03_compact_chunky_34px/Animations/index.html"},
    {"slug": "02_lance_knight",   "ko": "랜스 창기사", "en": "Lance Knight",    "role": "탱커 2",        "face_style": "lancer",
     "anim_dir": os.path.join(pe.PARTY8_DIR, "02_lance_knight", "Animations"),
     "idle_file": "Idle/02_lance_knight_idle_4dir_8f_sheet.png",
     "run_file":  "Run/02_lance_knight_run_4dir_6f_sheet.png",
     "href": "02_lance_knight/Animations/index.html"},
    {"slug": "04_chronomancer",   "ko": "시간술사",    "en": "Chronomancer",    "role": "힐러 1",        "face_style": "healer",
     "anim_dir": os.path.join(pe.PARTY8_DIR, "04_chronomancer", "Animations"),
     "idle_file": "Idle/04_chronomancer_idle_4dir_8f_sheet.png",
     "run_file":  "Run/04_chronomancer_run_4dir_6f_sheet.png",
     "href": "04_chronomancer/Animations/index.html"},
    {"slug": "05_bard",           "ko": "음유시인",    "en": "Bard",            "role": "힐러 2",        "face_style": "healer",
     "anim_dir": os.path.join(pe.PARTY8_DIR, "05_bard", "Animations"),
     "idle_file": "Idle/05_bard_idle_4dir_8f_sheet.png",
     "run_file":  "Run/05_bard_run_4dir_6f_sheet.png",
     "href": "05_bard/Animations/index.html"},
    {"slug": "11_nebula_mage",    "ko": "성운술사",    "en": "Nebula Mage",     "role": "캐스터 1",      "face_style": "lancer",
     "anim_dir": os.path.join(pe.PARTY8_DIR, "11_nebula_mage", "Animations"),
     "idle_file": "Idle/11_nebula_mage_idle_4dir_8f_sheet.png",
     "run_file":  "Run/11_nebula_mage_run_4dir_6f_sheet.png",
     "href": "11_nebula_mage/Animations/index.html"},
    {"slug": "12_causality_mage", "ko": "인과술사",    "en": "Causality Mage",  "role": "캐스터 2",      "face_style": "healer",
     "anim_dir": os.path.join(pe.PARTY8_DIR, "12_causality_mage", "Animations"),
     "idle_file": "Idle/12_causality_mage_idle_4dir_8f_sheet.png",
     "run_file":  "Run/12_causality_mage_run_4dir_6f_sheet.png",
     "href": "12_causality_mage/Animations/index.html"},
    {"slug": "07_dual_blade",     "ko": "쌍검 암살자", "en": "Dual-Blade",      "role": "근거리 딜러 1", "face_style": "lancer",
     "anim_dir": os.path.join(pe.PARTY8_DIR, "07_dual_blade", "Animations"),
     "idle_file": "Idle/07_dual_blade_idle_4dir_8f_sheet.png",
     "run_file":  "Run/07_dual_blade_run_4dir_6f_sheet.png",
     "href": "07_dual_blade/Animations/index.html"},
    {"slug": "08_dragon_lancer",  "ko": "용창사",      "en": "Dragon Lancer",   "role": "근거리 딜러 2", "face_style": "lancer",
     "anim_dir": os.path.join(pe.PARTY8_DIR, "08_dragon_lancer", "Animations"),
     "idle_file": "Idle/08_dragon_lancer_idle_4dir_8f_sheet.png",
     "run_file":  "Run/08_dragon_lancer_run_4dir_6f_sheet.png",
     "href": "08_dragon_lancer/Animations/index.html"},
    {"slug": "00_iris",           "ko": "이리스",      "en": "Iris",            "role": "성소 안내자 · NPC", "face_style": "healer",
     "anim_dir": os.path.join(pe.PARTY8_DIR, "00_iris", "Animations"),
     "idle_file": "Idle/00_iris_idle_4dir_8f_sheet.png",
     "run_file":  "Run/00_iris_run_4dir_12f_sheet.png",
     "href": "00_iris/Animations/index.html"},
]


def main():
    os.makedirs(pe.PARTY8_DIR, exist_ok=True)
    chars_data = []
    preview_items = []

    for r in ROSTER:
        ip_12 = os.path.join(r["anim_dir"], r["idle_file"].replace("_8f_sheet.png", "_12f_sheet.png"))
        ip = ip_12 if os.path.exists(ip_12) else os.path.join(r["anim_dir"], r["idle_file"])
        rp_12 = os.path.join(r["anim_dir"], r["run_file"].replace("_6f_sheet.png", "_12f_sheet.png"))
        rp = rp_12 if os.path.exists(rp_12) else os.path.join(r["anim_dir"], r["run_file"])
        mp = os.path.join(r["anim_dir"], "Attacks", "attacks_manifest.json")
        if not (os.path.exists(ip) and os.path.exists(rp) and os.path.exists(mp)):
            continue
        idle_im = Image.open(ip).convert("RGBA")
        run_im  = Image.open(rp).convert("RGBA")
        idle_n  = max(1, idle_im.width // 64)
        run_n   = max(1, run_im.width // 64)
        with open(mp, "r", encoding="utf-8") as f:
            am = json.load(f)
        skills_summary = [f"[{s['key']}] {s['ko']} ({s['frameCount']}F)" for s in am["skills"]]
        if not skills_summary:
            skills_summary = [f"기본 모션 (대기 {idle_n}F + 눈깜빡임 · 달리기 {run_n}F · 4방향)"]
        # Grab FR Idle F0 & BR Idle F0 for overview PNG
        preview_items.append((r, idle_im.crop((0, 0, 64, 64)), idle_im.crop((0, 128, 64, 192)), skills_summary, idle_n, run_n))
        # Embed compact FR+BR Idle (8F/12F) & Run (6F/12F!)
        chars_data.append({
            "slug": r["slug"], "ko": r["ko"], "en": r["en"], "role": r["role"],
            "faceStyle": r.get("face_style", "lancer"),
            "idleFrames": idle_n,
            "idleFps": float(am.get("idleFps", 9.5 if idle_n >= 12 else 6.5)),
            "runFrames": run_n,
            "runFps": int(am.get("runFps", 14 if run_n >= 10 else 11)),
            "href": r["href"], "skills": skills_summary,
            "idle": pe.img_to_webp_b64(idle_im),
            "run":  pe.img_to_webp_b64(run_im),
        })

    # Build Overview PNG (4x nearest scale of all completed characters side-by-side next to Stage 1 Boss!)
    boss_im = Image.open(pe.BOSS_FILES["s1_normal"]).convert("RGBA")
    n = len(preview_items)
    cols = min(4, max(1, n))
    rows = (n + cols - 1) // cols
    cw, ch = 260, 230
    pad = 16
    W = cols * cw + (cols + 1) * pad
    H = 74 + rows * ch + (rows + 1) * pad
    ov = Image.new("RGBA", (W, H), (22, 20, 30, 255))
    dr = ImageDraw.Draw(ov)
    f_t = pe.get_font(20, True); f_s = pe.get_font(12, False); f_l = pe.get_font(14, True); f_sm = pe.get_font(11, False)
    dr.text((pad, 14), f"ASTELLA — 37px 캐릭터 애니메이션 통일 규격 ({n}종 · 고프레임 업그레이드)", fill=(246, 238, 217, 255), font=f_t)
    dr.text((pad, 42), "보스 리소스 · 이리스 규격 (1px #211b2b 외곽선 · 대기 12F + 달리기 12F + 스킬 10F~12F + 2단계 스테인드글라스)", fill=(172, 166, 198, 255), font=f_s)

    for idx, (r, fr0, br0, sks, idle_n, run_n) in enumerate(preview_items):
        ci, ri = idx % cols, idx // cols
        x0 = pad + ci * (cw + pad)
        y0 = 74 + ri * (ch + pad)
        dr.rounded_rectangle([x0, y0, x0 + cw, y0 + ch], radius=10, fill=(32, 29, 44, 255), outline=(74, 68, 98, 255))
        dr.text((x0 + 12, y0 + 10), f"{r['ko']} ({r['role']})", fill=(230, 190, 88, 255), font=f_l)
        dr.text((x0 + 12, y0 + 30), r["en"], fill=(166, 160, 192, 255), font=f_sm)
        ov.alpha_composite(fr0.resize((128, 128), Image.Resampling.NEAREST), (x0 + 6, y0 + 46))
        ov.alpha_composite(br0.resize((128, 128), Image.Resampling.NEAREST), (x0 + 126, y0 + 46))
        sk_line = " · ".join(sks[:4])
        dr.text((x0 + 12, y0 + ch - 34), sk_line[:36], fill=(122, 230, 255, 255), font=f_sm)
        dr.text((x0 + 12, y0 + ch - 18), f"Idle {idle_n}F+Blink · Run {run_n}F · High-FPS Skills", fill=(166, 160, 192, 255), font=f_sm)

    ov_path = os.path.join(pe.PARTY8_DIR, "Preview-Party8-37px-AllChars.png")
    ov.save(ov_path, "PNG")

    hub_data = {
        "chars": chars_data,
        "boss": {"w": boss_im.width, "h": boss_im.height, "footY": 78, "src": pe.img_to_webp_b64(boss_im)},
    }
    hub_json = json.dumps(hub_data, ensure_ascii=False)

    html = f"""<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="UTF-8" />
<title>Astella — 37px 캐릭터 애니메이션 통합 허브 ({n}종)</title>
<style>
  :root {{ --bg:#14131b; --panel:#1e1c28; --panel2:#272434; --border:#3c374e; --gold:#e6be58; --cyan:#7ae6ff; --ivory:#f6eed9; --muted:#a6a0bc; }}
  * {{ box-sizing:border-box; }}
  body {{ margin:0; padding:18px; background:var(--bg); color:var(--ivory); font-family:"Malgun Gothic","Segoe UI",sans-serif; }}
  .wrap {{ max-width:1120px; margin:0 auto; }}
  h1 {{ margin:0 0 6px; font-size:20px; }}
  .sub {{ margin:0 0 14px; font-size:12.5px; color:var(--muted); }}
  .card {{ background:var(--panel); border:1px solid var(--border); border-radius:10px; padding:12px; margin-bottom:14px; }}
  .controls {{ display:flex; flex-wrap:wrap; gap:6px; align-items:center; margin-bottom:10px; }}
  .btn {{ background:var(--panel2); color:var(--ivory); border:1px solid var(--border); border-radius:6px; padding:5px 10px; font-size:12px; cursor:pointer; }}
  .btn.active {{ border-color:var(--gold); color:var(--gold); background:#312c42; }}
  .rgb-bar {{ display:inline-flex; align-items:center; gap:5px; flex-wrap:wrap; background:var(--panel2); border:1px solid var(--border); border-radius:6px; padding:3px 7px; }}
  .rgb-bar input[type=color] {{ width:24px; height:22px; padding:0; border:1px solid #6b638a; border-radius:4px; background:transparent; cursor:pointer; }}
  .rgb-lbl {{ display:inline-flex; align-items:center; gap:2px; font-size:11px; color:var(--muted); font-weight:700; }}
  .rgb-lbl input[type=number] {{ width:46px; padding:2px 4px; border-radius:4px; border:1px solid var(--border); background:#181622; color:var(--ivory); font-size:11.5px; text-align:center; }}
  .rgb-presets {{ display:inline-flex; gap:4px; align-items:center; margin-left:2px; }}
  .swatch {{ width:16px; height:16px; border-radius:4px; border:1px solid #8a82a6; cursor:pointer; padding:0; flex-shrink:0; }}
  .swatch:hover {{ transform:scale(1.12); border-color:var(--gold); }}
  .stage {{ border:1px solid var(--border); border-radius:8px; overflow-x:auto; background:#181622; display:flex; justify-content:center; }}
  canvas {{ image-rendering:pixelated; image-rendering:crisp-edges; display:block; flex-shrink:0; }}
  .grid {{ display:grid; grid-template-columns:repeat(auto-fill, minmax(245px, 1fr)); gap:10px; }}
  .char-card {{ background:var(--panel2); border:1px solid var(--border); border-radius:8px; padding:12px; display:flex; flex-direction:column; gap:6px; text-decoration:none; color:inherit; cursor:pointer; transition:border-color 0.12s, transform 0.12s, background 0.12s; }}
  .char-card:hover {{ border-color:var(--gold); background:#2e2a40; transform:translateY(-2px); }}
  .char-card h3 {{ margin:0; font-size:15px; color:var(--gold); }}
  .role {{ font-size:11px; color:var(--cyan); }}
  .fbadge {{ display:inline-block; font-size:10.5px; padding:1px 6px; border-radius:99px; width:fit-content; font-weight:700; }}
  .fbadge.healer {{ background:#22382f; border:1px solid #4fa87e; color:#9af0c4; }}
  .fbadge.lancer {{ background:#2b2342; border:1px solid #7d5fc4; color:#cbb6ff; }}
  .skills {{ font-size:11.5px; color:var(--muted); line-height:1.5; }}
  .open-btn {{ margin-top:auto; display:inline-block; text-align:center; padding:7px 10px; border-radius:6px; background:#2b3650; border:1px solid #5578a8; color:#dff4ff; font-size:12px; font-weight:700; }}
  .char-card:hover .open-btn {{ border-color:var(--gold); color:var(--gold); }}
</style>
</head>
<body>
<div class="wrap">
  <h1>Astella — 37px 캐릭터 애니메이션 통합 허브 ({n}종 완성)</h1>
  <p class="sub">보스 리소스 · 이리스 고프레임 규격(대기 12F + 눈깜빡임 · 달리기 12F + 눈깜빡임 · 핵심 스킬 10F~12F · 2단계 클린 스테인드글라스)으로 통일된 파티 라인업 · <strong>위 무대의 캐릭터 또는 아래 카드를 클릭</strong>하면 해당 캐릭터 애니메이션 샌드박스가 열립니다.</p>
  <div class="card">
    <div class="controls">
      <button class="btn active" id="animIdleBtn">대기 12F</button>
      <button class="btn" id="animRunBtn">달리기 12F</button>
      <button class="btn active" id="dir0">FR →</button>
      <button class="btn" id="dir1">← FL</button>
      <button class="btn" id="dir2">BR ↗</button>
      <button class="btn" id="dir3">↖ BL</button>
      <span style="margin-left:10px;font-size:12px;color:var(--muted);">배경:</span>
      <button class="btn active" id="bgDungeonBtn">던전 배경</button>
      <button class="btn" id="bgRgbBtn">RGB 배경</button>
      <div class="rgb-bar" id="rgbBar" title="RGB 배경색 지정 (0~255)">
        <input type="color" id="bgColorPicker" value="#ffffff" title="색상 선택" />
        <label class="rgb-lbl">R<input type="number" id="bgR" min="0" max="255" value="255" /></label>
        <label class="rgb-lbl">G<input type="number" id="bgG" min="0" max="255" value="255" /></label>
        <label class="rgb-lbl">B<input type="number" id="bgB" min="0" max="255" value="255" /></label>
        <span class="rgb-presets" id="rgbPresets"></span>
      </div>
    </div>
    <div class="stage" id="hubStage"><canvas id="partyArena" width="840" height="270"></canvas></div>
  </div>
  <div class="grid" id="rosterGrid"></div>
</div>
<script>
const HUB = {hub_json};
const st = {{ anim: "idle", dir: 0, bgMode: "dungeon", bgRgb: [255, 255, 255], idleF: 0, runF: 0, acc: 0, hoverIdx: -1 }};
const imgs = {{}};
let bossImg = null, lastT = 0;
let charHitBoxes = [];

function loadImg(src) {{ return new Promise((r) => {{ const im = new Image(); im.onload = () => r(im); im.src = src; }}); }}

function renderGrid() {{
  const g = document.getElementById("rosterGrid"); g.innerHTML = "";
  HUB.chars.forEach((c) => {{
    const card = document.createElement("a");
    card.className = "char-card";
    card.href = c.href;
    const isHealerFace = (c.faceStyle === "healer");
    const badgeHtml = isHealerFace
      ? "<span class='fbadge healer'>힐러형 얼굴 · 곡선 눈매</span>"
      : "<span class='fbadge lancer'>창술사형 얼굴 · 3px L자 눈매</span>";
    card.innerHTML = "<h3>" + c.ko + " <span class='role'>(" + c.role + ")</span></h3>"
      + badgeHtml
      + "<div class='skills'>" + c.skills.join("<br/>") + "</div>"
      + "<div class='open-btn'>▶ 애니메이션 샌드박스 열기</div>";
    g.appendChild(card);
  }});
}}

function clampByte(v) {{
  const n = parseInt(v, 10);
  return Number.isFinite(n) ? Math.max(0, Math.min(255, n)) : 0;
}}
function rgbToHex(rgb) {{
  return "#" + rgb.map((c) => clampByte(c).toString(16).padStart(2, "0")).join("");
}}
function hexToRgb(hex) {{
  const m = /^#?([0-9a-f]{{6}})$/i.exec(String(hex || "").trim());
  if (!m) return [255, 255, 255];
  const n = parseInt(m[1], 16);
  return [(n >> 16) & 255, (n >> 8) & 255, n & 255];
}}
function getBgCss() {{ return "rgb(" + st.bgRgb[0] + "," + st.bgRgb[1] + "," + st.bgRgb[2] + ")"; }}
function isBgLight() {{ return (0.299 * st.bgRgb[0] + 0.587 * st.bgRgb[1] + 0.114 * st.bgRgb[2]) >= 145; }}
function saveBgPrefs() {{
  try {{ localStorage.setItem("astella_viewer_bg", JSON.stringify({{ bgMode: st.bgMode, bgRgb: st.bgRgb }})); }} catch (_) {{}}
}}
function loadBgPrefs() {{
  try {{
    const raw = localStorage.getItem("astella_viewer_bg");
    if (!raw) return;
    const p = JSON.parse(raw);
    if (p && (p.bgMode === "dungeon" || p.bgMode === "rgb")) st.bgMode = p.bgMode;
    else if (p && p.bgMode === "white") st.bgMode = "rgb";
    if (p && Array.isArray(p.bgRgb) && p.bgRgb.length === 3) st.bgRgb = p.bgRgb.map(clampByte);
  }} catch (_) {{}}
}}

function syncBtns() {{
  document.getElementById("animIdleBtn").classList.toggle("active", st.anim === "idle");
  document.getElementById("animRunBtn").classList.toggle("active", st.anim === "run");
  for (let d = 0; d < 4; d++) document.getElementById("dir" + d).classList.toggle("active", st.dir === d);
  document.getElementById("bgDungeonBtn").classList.toggle("active", st.bgMode === "dungeon");
  document.getElementById("bgRgbBtn").classList.toggle("active", st.bgMode === "rgb");
  const pk = document.getElementById("bgColorPicker");
  const rEl = document.getElementById("bgR");
  const gEl = document.getElementById("bgG");
  const bEl = document.getElementById("bgB");
  if (pk) pk.value = rgbToHex(st.bgRgb);
  if (rEl && document.activeElement !== rEl) rEl.value = st.bgRgb[0];
  if (gEl && document.activeElement !== gEl) gEl.value = st.bgRgb[1];
  if (bEl && document.activeElement !== bEl) bEl.value = st.bgRgb[2];
  const hs = document.getElementById("hubStage");
  if (hs) hs.style.background = (st.bgMode === "rgb") ? getBgCss() : "#181622";
}}
function applyRgbColor(rgb, activate) {{
  st.bgRgb = rgb.map(clampByte);
  if (activate) st.bgMode = "rgb";
  saveBgPrefs();
  syncBtns();
}}

document.getElementById("animIdleBtn").onclick = () => {{ st.anim = "idle"; syncBtns(); }};
document.getElementById("animRunBtn").onclick = () => {{ st.anim = "run"; syncBtns(); }};
for (let d = 0; d < 4; d++) document.getElementById("dir" + d).onclick = () => {{ st.dir = d; syncBtns(); }};
document.getElementById("bgDungeonBtn").onclick = () => {{ st.bgMode = "dungeon"; saveBgPrefs(); syncBtns(); }};
document.getElementById("bgRgbBtn").onclick = () => {{ st.bgMode = "rgb"; saveBgPrefs(); syncBtns(); }};
(function initRgbControls() {{
  const pk = document.getElementById("bgColorPicker");
  const rEl = document.getElementById("bgR");
  const gEl = document.getElementById("bgG");
  const bEl = document.getElementById("bgB");
  if (pk) pk.oninput = (e) => applyRgbColor(hexToRgb(e.target.value), true);
  const onNum = () => applyRgbColor([rEl.value, gEl.value, bEl.value], true);
  if (rEl) rEl.oninput = onNum;
  if (gEl) gEl.oninput = onNum;
  if (bEl) bEl.oninput = onNum;
  const presets = [
    [[255, 255, 255], "흰색 (255,255,255)"],
    [[0, 255, 0], "크로마 그린 (0,255,0)"],
    [[255, 0, 255], "마젠타 (255,0,255)"],
    [[0, 216, 255], "시안 (0,216,255)"],
    [[128, 128, 128], "중회색 (128,128,128)"],
    [[0, 0, 0], "검정 (0,0,0)"],
  ];
  const pre = document.getElementById("rgbPresets");
  if (pre) {{
    presets.forEach(([rgb, title]) => {{
      const s = document.createElement("button");
      s.type = "button"; s.className = "swatch"; s.title = title;
      s.style.background = "rgb(" + rgb.join(",") + ")";
      s.onclick = () => applyRgbColor(rgb, true);
      pre.appendChild(s);
    }});
  }}
}})();
loadBgPrefs(); syncBtns();

function loop(ts) {{
  if (!lastT) lastT = ts;
  const dt = Math.min(0.05, (ts - lastT) / 1000);
  lastT = ts;
  st.elapsed = (st.elapsed || 0) + dt;
  st.acc += dt * (st.anim === "idle" ? 6.5 : 11);
  if (st.acc >= 1) {{
    if (st.anim === "idle") st.idleF = (st.idleF + Math.floor(st.acc)) % 8;
    else st.runF = (st.runF + Math.floor(st.acc)) % 6;
    st.acc %= 1;
  }}

  const c = document.getElementById("partyArena");
  const dpr = window.devicePixelRatio || 1;
  const pw = Math.round(840 * dpr), ph = Math.round(270 * dpr);
  if (c.width !== pw || c.height !== ph) {{ c.width = pw; c.height = ph; c.style.width = "840px"; c.style.height = "270px"; }}
  const ctx = c.getContext("2d");
  ctx.imageSmoothingEnabled = false;
  const z = Math.max(1, Math.round(2 * dpr));
  const groundY = Math.round(220 * dpr);
  const rgbLight = (st.bgMode === "rgb") && isBgLight();
  if (st.bgMode === "rgb") {{
    ctx.fillStyle = getBgCss(); ctx.fillRect(0, 0, c.width, c.height);
  }} else {{
    ctx.fillStyle = "#1d1b28"; ctx.fillRect(0, 0, c.width, c.height);
    ctx.fillStyle = "#2d293b"; ctx.fillRect(0, groundY - 20 * z, c.width, c.height);
    ctx.fillStyle = "#48415e"; ctx.fillRect(0, groundY - 20 * z, c.width, z);
  }}

  const n = HUB.chars.length;
  const stepX = Math.floor((c.width * 0.78) / Math.max(1, n));
  charHitBoxes = [];
  HUB.chars.forEach((ch, idx) => {{
    const im = imgs[ch.slug + "_" + st.anim];
    if (!im) return;
    const cx = Math.round(stepX * (idx + 0.55));
    const f = (st.anim === "idle")
      ? (Math.floor((st.elapsed || 0) * (ch.idleFps || 6.5)) % (ch.idleFrames || 8))
      : (Math.floor((st.elapsed || 0) * (ch.runFps || 11)) % (ch.runFrames || 6));
    const isHov = (st.hoverIdx === idx);
    const bx0 = cx - Math.round(stepX * 0.44);
    const by0 = groundY - 46 * z;
    const bw = Math.round(stepX * 0.88);
    const bh = 46 * z + Math.round(28 * dpr);
    charHitBoxes.push({{ idx, x0: bx0 / dpr, y0: by0 / dpr, x1: (bx0 + bw) / dpr, y1: (by0 + bh) / dpr, href: ch.href }});
    if (isHov) {{
      ctx.save();
      ctx.fillStyle = rgbLight ? "rgba(230,190,88,0.18)" : "rgba(230,190,88,0.14)";
      ctx.strokeStyle = "#e6be58";
      ctx.lineWidth = Math.max(1.5, 1.5 * dpr);
      ctx.fillRect(bx0, by0, bw, bh);
      ctx.strokeRect(bx0 + 0.5, by0 + 0.5, bw - 1, bh - 1);
      ctx.restore();
    }}
    ctx.fillStyle = rgbLight ? "rgba(20,18,30,0.22)" : "rgba(10,8,16,0.45)";
    ctx.beginPath(); ctx.ellipse(cx, groundY, 10 * z, 3.5 * z, 0, 0, Math.PI * 2); ctx.fill();
    ctx.drawImage(im, f * 64, st.dir * 64, 64, 64, cx - 32 * z, groundY - 60 * z, 64 * z, 64 * z);
    ctx.fillStyle = isHov ? (rgbLight ? "#1d4ed8" : "#7ae6ff") : (rgbLight ? "#181622" : "#e6be58");
    ctx.font = (isHov ? "bold " : "") + Math.round(11 * dpr) + "px 'Malgun Gothic', sans-serif";
    ctx.textAlign = "center";
    ctx.fillText(ch.ko, cx, groundY + Math.round(18 * dpr));
    if (isHov) {{
      ctx.fillStyle = rgbLight ? "#1d4ed8" : "#e6be58";
      ctx.font = Math.round(10 * dpr) + "px 'Malgun Gothic', sans-serif";
      ctx.fillText("▶ 클릭", cx, by0 - Math.round(5 * dpr));
    }}
  }});

  if (bossImg) {{
    const bx = Math.round(c.width * 0.89);
    ctx.fillStyle = rgbLight ? "rgba(20,18,30,0.22)" : "rgba(10,8,16,0.45)";
    ctx.beginPath(); ctx.ellipse(bx, groundY, 26 * z, 5 * z, 0, 0, Math.PI * 2); ctx.fill();
    ctx.save();
    ctx.translate(bx + Math.floor(HUB.boss.w / 2) * z, groundY - HUB.boss.footY * z);
    ctx.scale(-1, 1);
    ctx.drawImage(bossImg, 0, 0, HUB.boss.w, HUB.boss.h, 0, 0, HUB.boss.w * z, HUB.boss.h * z);
    ctx.restore();
    ctx.fillStyle = rgbLight ? "#2a2638" : "#a6a0bc"; ctx.textAlign = "center";
    ctx.font = Math.round(11 * dpr) + "px 'Malgun Gothic', sans-serif";
    ctx.fillText("Stage 1 보스 (62px)", bx, groundY + Math.round(18 * dpr));
  }}
  requestAnimationFrame(loop);
}}

const arenaCanvas = document.getElementById("partyArena");
function findHitChar(e) {{
  const rect = arenaCanvas.getBoundingClientRect();
  const mx = e.clientX - rect.left, my = e.clientY - rect.top;
  return charHitBoxes.find((b) => mx >= b.x0 && mx <= b.x1 && my >= b.y0 && my <= b.y1) || null;
}}
arenaCanvas.addEventListener("mousemove", (e) => {{
  const hit = findHitChar(e);
  st.hoverIdx = hit ? hit.idx : -1;
  arenaCanvas.style.cursor = hit ? "pointer" : "default";
}});
arenaCanvas.addEventListener("mouseleave", () => {{
  st.hoverIdx = -1;
  arenaCanvas.style.cursor = "default";
}});
arenaCanvas.addEventListener("click", (e) => {{
  const hit = findHitChar(e);
  if (hit) window.location.href = hit.href;
}});

async function boot() {{
  bossImg = await loadImg(HUB.boss.src);
  await Promise.all(HUB.chars.map(async (c) => {{
    imgs[c.slug + "_idle"] = await loadImg(c.idle);
    imgs[c.slug + "_run"]  = await loadImg(c.run);
  }}));
  renderGrid(); syncBtns(); requestAnimationFrame(loop);
}}
boot();
</script>
</body>
</html>
"""
    hub_path = os.path.join(pe.PARTY8_DIR, "index.html")
    with open(hub_path, "w", encoding="utf-8") as f:
        f.write(html)
    kb = os.path.getsize(hub_path) / 1024.0
    m = re.search(r"<script>(.*)</script>", html, re.S)
    tmp_js = os.path.join(tempfile.gettempdir(), "party8_hub_check.js")
    with open(tmp_js, "w", encoding="utf-8") as f:
        f.write(m.group(1))
    res = subprocess.run(["node", "--check", tmp_js], capture_output=True, text=True)
    assert res.returncode == 0, f"Hub node --check failed: {res.stderr}"
    assert kb < 350.0, f"Hub HTML exceeded 350KB: {kb:.1f} KB"
    print(f"=== PARTY8 HUB BUILT ({n}/8) === {hub_path} ({kb:.1f} KB, node --check 0) | Overview: {ov_path}")


if __name__ == "__main__":
    main()
