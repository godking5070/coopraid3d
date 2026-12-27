# -*- coding: utf-8 -*-
"""
Build the Unified Playable Boss-Arena Combat Sandbox (`Animations/index.html`) for
Proposal C ("3번 수호기사" — 03_compact_chunky_34px, 37px hero):

  - Idle 8F + 2-Stage Smooth Blink (4-Dir)
  - Run 6F (4-Dir)
  - Batch 1 + Batch 2 Core Skills Pack (8 Skills, 4-Dir, 96x96, 2단계 클린 스테인드글라스):
      * 1-1 섬광 베기 (Flash Slash · 6F)
      * 1-2 신성 교차베기 (Holy Cross Slash · 6F) + Boss Hitbox `vfx_holy_cross_x`
      * 1-3 여명의 검격 (Dawn Blade · 8F) + Boss Hitbox `vfx_01_dawn_cross_burst`
      * 4   심판의 방패치기 (Judgment Shield Bash · 6F) + Boss Hitbox `vfx_06_counter_impact`
      * 2-1 방패 연격 (Shield Combo · 8F) + Boss Hitbox `vfx_02_shield_slam_impact`
      * 2-2 성검 파동 (Holy Sword Wave · 6F) + Melee Boss Hitbox Rose-Window Shockwave `vfx_03_sword_wave_proj`
      * 2-3 심판 연격 (Judgment Combo · 8F) + Boss Hitbox `vfx_04_judgment_heaven_sword`
      * 3-1 심판의 빛검 (Heavenly Light Sword · 6F) + Ranged Heavenly Light Sword Plunge `vfx_light_sword_call`
  - Exact 1:1 Integer Physical Pixel Rendering (zero fractional CSS/DPI shimmer!)
  - 4-Direction Simultaneous Quad View (uniform 3x) + Bottom Frame-by-Frame Inspector for ALL states!
"""

import os
import io
import json
import base64
from PIL import Image, ImageOps

ROOT = r"C:\Users\godki\orca\workspaces\Astella\Character-resource"
BOSS_ROOT = r"C:\Users\godki\orca\workspaces\Astella\boss-reasource\Boss-Production"
PROP_C_DIR = os.path.join(
    ROOT,
    "Character-Production",
    "Playable12-Sephiria-Tiny",
    "BossMatched-5Concepts",
    "03_compact_chunky_34px",
)
ANIM_DIR = os.path.join(PROP_C_DIR, "Animations")
IDLE_DIR = os.path.join(ANIM_DIR, "Idle")
RUN_MASTER_PATH = os.path.join(ANIM_DIR, "Run", "guardian_c_run_4dir_6f_sheet.png")
ATTACKS_DIR = os.path.join(ANIM_DIR, "Attacks")
VFX_ROOT = os.path.join(
    ROOT,
    "Character-Production",
    "Playable12-Sephiria-Tiny",
    "01_guardian",
    "Skills",
    "VFX",
)

BOSS_FILES = {
    "s1_normal": os.path.join(BOSS_ROOT, r"Stage1-Guardian-Sephiria\01_normal\Native-96px\01_normal_front_right.png"),
    "s5_normal": os.path.join(BOSS_ROOT, r"Stage5-Justitia-Sephiria\01_normal\Native-96px\s5_justitia_normal_front_right.png"),
    "s1_hard": os.path.join(BOSS_ROOT, r"Stage1-Guardian-Sephiria\02_hard_gargoyle\Native-128px\02_hard_gargoyle_front_right.png"),
}

VFX_FILES = {
    "vfx_holy_cross_x": {
        "path": os.path.join(ATTACKS_DIR, "VFX", "vfx_holy_cross_x", "vfx_holy_cross_x_Sheet.png"),
        "frames": 18, "fps": 24, "size": 96, "pivotX": 48, "pivotY": 54,
    },
    "vfx_01_dawn_cross_burst": {
        "path": os.path.join(VFX_ROOT, "vfx_01_dawn_cross_burst", "vfx_01_dawn_cross_burst_Sheet.png"),
        "frames": 24, "fps": 24, "size": 96, "pivotX": 48, "pivotY": 70,
    },
    "vfx_02_shield_slam_impact": {
        "path": os.path.join(VFX_ROOT, "vfx_02_shield_slam_impact", "vfx_02_shield_slam_impact_Sheet.png"),
        "frames": 24, "fps": 24, "size": 96, "pivotX": 48, "pivotY": 70,
    },
    "vfx_03_sword_wave_proj": {
        "path": os.path.join(VFX_ROOT, "vfx_03_sword_wave_proj", "vfx_03_sword_wave_proj_Sheet.png"),
        "frames": 24, "fps": 24, "size": 96, "pivotX": 48, "pivotY": 66,
        "startFrame": 8,
    },
    "vfx_04_judgment_heaven_sword": {
        "path": os.path.join(VFX_ROOT, "vfx_04_judgment_heaven_sword", "vfx_04_judgment_heaven_sword_Sheet.png"),
        "frames": 24, "fps": 24, "size": 96, "pivotX": 48, "pivotY": 70,
    },
    "vfx_light_sword_call": {
        "path": os.path.join(ATTACKS_DIR, "VFX", "vfx_light_sword_call", "vfx_light_sword_call_Sheet.png"),
        "frames": 24, "fps": 24, "size": 96, "pivotX": 48, "pivotY": 76,
        "impactTriggerFrame": 9,
    },
    "vfx_06_counter_impact": {
        "path": os.path.join(VFX_ROOT, "vfx_06_counter_impact", "vfx_06_counter_impact_Sheet.png"),
        "frames": 24, "fps": 24, "size": 96, "pivotX": 48, "pivotY": 54,
    },
}


def img_to_webp_b64(pil_img):
    buf = io.BytesIO()
    pil_img.save(buf, format="WEBP", lossless=True, quality=100, method=6)
    return "data:image/webp;base64," + base64.b64encode(buf.getvalue()).decode("ascii")


def build_idle_10col():
    """Pack finalized 8F 4-dir Idle sheet + 2-stage smooth blink (FR & FL) into 640x256 sheet."""
    master = Image.open(os.path.join(IDLE_DIR, "guardian_c_idle_4dir_8f_sheet.png")).convert("RGBA")
    blink2 = Image.open(os.path.join(IDLE_DIR, "guardian_c_idle_front_right_blink_2f.png")).convert("RGBA")
    bh = blink2.crop((0, 0, 64, 64))
    bc = blink2.crop((64, 0, 128, 64))
    out = Image.new("RGBA", (64 * 10, 64 * 4), (0, 0, 0, 0))
    out.paste(master, (0, 0))
    out.paste(bh, (8 * 64, 0))
    out.paste(bc, (9 * 64, 0))
    out.paste(ImageOps.mirror(bh), (8 * 64, 64))
    out.paste(ImageOps.mirror(bc), (9 * 64, 64))
    return out


def main():
    idle_10 = build_idle_10col()
    run_sheet = Image.open(RUN_MASTER_PATH).convert("RGBA")

    with open(os.path.join(ATTACKS_DIR, "attacks_manifest.json"), "r", encoding="utf-8") as f:
        atk_manifest = json.load(f)

    attacks_data = []
    for sk in atk_manifest["skills"]:
        sh_path = os.path.join(ATTACKS_DIR, sk["sheet4Dir"])
        sh_im = Image.open(sh_path).convert("RGBA")
        attacks_data.append({
            "slug": sk["slug"],
            "key": sk["key"],
            "ko": sk["ko"],
            "en": sk["en"],
            "frameCount": sk["frameCount"],
            "fps": sk["fps"],
            "hitFrame": sk["hitFrame"],
            "vfxId": sk["vfxId"],
            "vfxMode": sk.get("vfxMode", "target_hitbox"),
            "phases": sk["phases"],
            "sheet": img_to_webp_b64(sh_im),
        })

    vfx_data = {}
    for vid, meta in VFX_FILES.items():
        if os.path.exists(meta["path"]):
            im = Image.open(meta["path"]).convert("RGBA")
            entry = {
                "frames": meta["frames"],
                "fps": meta["fps"],
                "size": meta["size"],
                "pivotX": meta["pivotX"],
                "pivotY": meta["pivotY"],
                "sheet": img_to_webp_b64(im),
            }
            if "projFlyFrames" in meta:
                entry["projFlyFrames"] = meta["projFlyFrames"]
                entry["impactStart"] = meta["impactStart"]
                entry["speed"] = meta["speed"]
            if "startFrame" in meta:
                entry["startFrame"] = meta["startFrame"]
            if "impactTriggerFrame" in meta:
                entry["impactTriggerFrame"] = meta["impactTriggerFrame"]
            vfx_data[vid] = entry

    boss_meta = {
        "s1_normal": ("Stage 1 노멀 · 수호석상 (62px)", 78, 22),
        "s5_normal": ("Stage 5 노멀 · 유스티티아 (62px)", 78, 22),
        "s1_hard":   ("Stage 1 하드 · 왜곡된 집행자 (89px)", 110, 30),
    }
    boss_list = []
    for k, p in BOSS_FILES.items():
        im = Image.open(p).convert("RGBA")
        lbl, foot_y, hb_r = boss_meta[k]
        boss_list.append({
            "id": k, "label": lbl, "w": im.width, "h": im.height,
            "footY": foot_y, "hitboxR": hb_r,
            "src": img_to_webp_b64(im),
        })

    data = {
        "runSheet": img_to_webp_b64(run_sheet),
        "idleSheet": img_to_webp_b64(idle_10),
        "runPhases": ["F0 Contact A", "F1 Down A", "F2 Air A", "F3 Contact B", "F4 Down B", "F5 Air B"],
        "idlePhases": ["F0 Rest", "F1 Inhale", "F2 Chest+", "F3 Peak+", "F4 Crest★", "F5 Exhale", "F6 Settle", "F7 Calm"],
        "attacks": attacks_data,
        "vfx": vfx_data,
        "bosses": boss_list,
    }
    data_json = json.dumps(data, ensure_ascii=False)

    html = f"""<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="UTF-8" />
<title>Astella — 3번 수호기사 (37px) 대기 · 달리기 · 핵심 스킬 8종 통합 전투 샌드박스</title>
<style>
  :root {{
    --bg: #14131b; --panel: #1e1c28; --panel2: #272434;
    --border: #3c374e; --gold: #e6be58; --cyan: #7ae6ff; --ivory: #f6eed9; --muted: #a6a0bc;
  }}
  * {{ box-sizing: border-box; }}
  body {{
    margin: 0; padding: 16px;
    background: var(--bg); color: var(--ivory);
    font-family: "Malgun Gothic", "Segoe UI", sans-serif;
  }}
  .wrap {{ max-width: 1120px; margin: 0 auto; }}
  .top-bar {{ display: flex; flex-wrap: wrap; align-items: center; gap: 10px; margin-bottom: 6px; }}
  .back-btn {{
    display: inline-flex; align-items: center; gap: 5px;
    padding: 5px 11px; border-radius: 7px;
    background: #252f46; border: 1px solid #5578a8;
    color: #dff4ff; text-decoration: none; font-size: 12.5px; font-weight: 700;
    transition: border-color 0.12s, color 0.12s, background 0.12s;
  }}
  .back-btn:hover {{ border-color: var(--gold); color: var(--gold); background: #312c42; }}
  h1 {{ margin: 0; font-size: 19px; }}
  .sub {{ margin: 0 0 12px; font-size: 12.5px; color: var(--muted); line-height: 1.5; }}
  .card {{
    background: var(--panel); border: 1px solid var(--border);
    border-radius: 10px; padding: 12px; margin-bottom: 12px;
  }}
  .controls {{ display: flex; flex-wrap: wrap; gap: 7px; align-items: center; margin-bottom: 8px; }}
  .grp {{ display: inline-flex; gap: 4px; flex-wrap: wrap; align-items: center; }}
  .btn {{
    background: var(--panel2); color: var(--ivory); border: 1px solid var(--border);
    border-radius: 6px; padding: 5px 10px; font-size: 12px; cursor: pointer;
  }}
  .btn:hover {{ border-color: #6b638a; }}
  .btn.active {{ border-color: var(--gold); color: var(--gold); background: #312c42; }}
  .btn.skill {{ border-color: #4f6b8a; color: #b8e8ff; background: #202a3b; font-weight: 700; }}
  .btn.skill:hover {{ border-color: var(--cyan); color: #fff; }}
  .btn.skill.active {{ border-color: var(--gold); color: var(--gold); background: #382f46; }}
  .lbl {{ font-size: 12px; color: var(--muted); margin-right: 4px; }}
  .rgb-bar {{
    display: inline-flex; align-items: center; gap: 5px; flex-wrap: wrap;
    background: var(--panel2); border: 1px solid var(--border); border-radius: 6px; padding: 3px 7px;
  }}
  .rgb-bar input[type=color] {{
    width: 24px; height: 22px; padding: 0; border: 1px solid #6b638a; border-radius: 4px;
    background: transparent; cursor: pointer;
  }}
  .rgb-lbl {{ display: inline-flex; align-items: center; gap: 2px; font-size: 11px; color: var(--muted); font-weight: 700; }}
  .rgb-lbl input[type=number] {{
    width: 46px; padding: 2px 4px; border-radius: 4px; border: 1px solid var(--border);
    background: #181622; color: var(--ivory); font-size: 11.5px; text-align: center;
  }}
  .rgb-presets {{ display: inline-flex; gap: 4px; align-items: center; margin-left: 2px; }}
  .swatch {{
    width: 16px; height: 16px; border-radius: 4px; border: 1px solid #8a82a6;
    cursor: pointer; padding: 0; flex-shrink: 0;
  }}
  .swatch:hover {{ transform: scale(1.12); border-color: var(--gold); }}
  input[type=range] {{ accent-color: var(--gold); vertical-align: middle; }}
  .stage {{
    border: 1px solid var(--border); border-radius: 8px; overflow-x: auto; overflow-y: hidden;
    background: #181622; display: flex; justify-content: center;
  }}
  canvas {{ image-rendering: pixelated; image-rendering: crisp-edges; display: block; flex-shrink: 0; }}
  .sec {{ font-size: 12px; color: var(--gold); font-weight: 700; margin: 0 0 8px; display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 6px; }}
  .kbd {{
    display: inline-block; padding: 1px 6px; border-radius: 4px;
    background: #312d42; border: 1px solid #524b6b; font-size: 11px; color: var(--gold);
  }}
</style>
</head>
<body>
<div class="wrap">
  <div class="top-bar">
    <a class="back-btn" href="../../../BossMatched-37px-Party8/index.html">← 전체 캐릭터</a>
    <h1>Astella — 3번 수호기사 (37px) 대기 · 달리기 · 핵심 스킬 8종 통합 전투 샌드박스</h1>
  </div>
  <p class="sub">
    <span class="kbd">1</span> 1번 3단 콤보 (섬광→교차→여명) ·
    <span class="kbd">2</span> 2번 스킬 3종 (방패연격→성검파동→심판연격) ·
    <span class="kbd">3</span> 심판의 빛검 ·
    <span class="kbd">4</span> 심판의 방패치기 ·
    <span class="kbd">W</span><span class="kbd">A</span><span class="kbd">S</span><span class="kbd">D</span> 이동 ·
    <span class="kbd">[</span><span class="kbd">]</span> 프레임 1칸 · <span class="kbd">Space</span> 정지/재생
  </p>

  <div class="card">
    <div class="controls">
      <span class="lbl">전투 스킬:</span>
      <div class="grp" id="skillActionBtns"></div>
      <button class="btn" id="loopSkillBtn">스킬 반복 OFF</button>
    </div>
    <div class="controls">
      <div class="grp" id="modeBtns"></div>
      <div class="grp" id="dirBtns"></div>
      <div class="grp" id="bossBtns"></div>
      <div class="grp" id="zoomBtns"></div>
      <button class="btn active" id="blinkBtn">눈깜빡임 ON</button>
      <button class="btn" id="pauseBtn">일시정지</button>
    </div>
    <div class="controls">
      <span class="lbl">공격 FPS: <strong id="atkFpsVal">12</strong></span>
      <input type="range" id="atkFpsSlider" min="6" max="18" value="12" />
      <span class="lbl" style="margin-left:10px;">대기 FPS: <strong id="idleFpsVal">6.5</strong></span>
      <input type="range" id="idleFpsSlider" min="3" max="10" step="0.5" value="6.5" />
      <span class="lbl" style="margin-left:10px;">달리기 FPS: <strong id="runFpsVal">11</strong></span>
      <input type="range" id="runFpsSlider" min="6" max="16" value="11" />
      <span class="lbl" style="margin-left:10px;">배경:</span>
      <div class="grp" id="bgBtns"></div>
      <div class="rgb-bar" id="rgbBar" title="RGB 배경색 지정 (0~255)">
        <input type="color" id="bgColorPicker" value="#ffffff" title="색상 선택" />
        <label class="rgb-lbl">R<input type="number" id="bgR" min="0" max="255" value="255" /></label>
        <label class="rgb-lbl">G<input type="number" id="bgG" min="0" max="255" value="255" /></label>
        <label class="rgb-lbl">B<input type="number" id="bgB" min="0" max="255" value="255" /></label>
        <span class="rgb-presets" id="rgbPresets"></span>
      </div>
    </div>
    <div class="stage" id="arenaStage">
      <canvas id="arena" width="840" height="384"></canvas>
    </div>
  </div>

  <div class="card">
    <div class="sec">
      <span id="quadTitle">4방향 동시 검수 뷰 (FR / FL / BR / BL · 3× EXACT)</span>
      <div class="grp" id="quadModeBtns"></div>
    </div>
    <div class="stage">
      <canvas id="quadView" width="840" height="224"></canvas>
    </div>
  </div>

  <div class="card">
    <div class="sec">
      <span id="stripTitle">프레임별 상세 검수 (클릭 시 해당 프레임 고정 · <span class="kbd">[</span> <span class="kbd">]</span> 이동 · <span class="kbd">Space</span> 재생/정지)</span>
      <div class="grp">
        <button class="btn" id="prevFrameBtn">◀ 이전</button>
        <span class="lbl" id="curFrameLabel" style="margin:0 6px;color:#e6be58;font-weight:700;">F0</span>
        <button class="btn" id="nextFrameBtn">다음 ▶</button>
        <button class="btn" id="resumeFrameBtn">▶ 자동 재생</button>
      </div>
    </div>
    <div class="controls" id="framePillBtns" style="margin-bottom:8px;"></div>
    <div class="stage">
      <canvas id="frameStrip" width="840" height="148" style="cursor:pointer;"></canvas>
    </div>
  </div>
</div>

<script>
const DATA = {data_json};
const state = {{
  mode: "combat",     // combat | idle | auto | wasd | patrol
  quadMode: "08_light_sword",
  bossIdx: 0,
  zoom: 3,
  bgMode: "dungeon",
  bgRgb: [255, 255, 255],
  idleFps: 6.5,
  runFps: 11,
  atkFps: 12,
  blink: true,
  paused: false,
  loopSkill: true,
  forcedIdleSlot: null,
  idleFrame: 0,
  idleCycles: 0,
  runFrame: 0,
  atkIdx: 7,        // starts on brand-new 3-1 Heavenly Light Sword; click [1]/[2]/[3]/[4] anytime!
  atkFrame: 0,
  attacking: true,
  comboQueue: [4, 5, 6],
  comboPos: 0,
  comboLoopActive: false,
  hitTriggeredFrame: -1,
  bossFlashT: 0,
  bossShakeT: 0,
  dir: 0,
  px: 145, py: 106,
  patrolT: 0,
  autoT: 0,
  moving: false,
}};
const keys = {{}};
const activeVfx = [];   // {{ id, x, y, frame, acc }}
const activeProjs = []; // {{ id, x, y, tx, ty, flipX, frame, acc, speed }}
let runImg = null, idleImg = null;
const atkImgs = {{}};
const vfxImgs = {{}};
const bossImgs = {{}};
let lastTime = 0, idleAcc = 0, runAcc = 0, atkAcc = 0, comboGapT = 0;

const ARENA_CSS_W = 840, ARENA_CSS_H = 384;
const QUAD_CSS_W = 840, QUAD_CSS_H = 224;
const STRIP_CSS_W = 840, STRIP_CSS_H = 148;
const IDLE_SLOT_LABELS = ["F0 Rest", "F1 Inhale", "F2 Chest+", "F3 Peak+", "F4 Crest★", "F5 Exhale", "F6 Settle", "F7 Calm", "Blink Half", "Blink Shut"];
let curDpr = 1;

function loadImg(src) {{
  return new Promise((res) => {{ const im = new Image(); im.onload = () => res(im); im.src = src; }});
}}

function syncCanvasDPI() {{
  curDpr = window.devicePixelRatio || 1;
  [["arena", ARENA_CSS_W, ARENA_CSS_H], ["quadView", QUAD_CSS_W, QUAD_CSS_H], ["frameStrip", STRIP_CSS_W, STRIP_CSS_H]].forEach(([id, cw, ch]) => {{
    const el = document.getElementById(id);
    const pw = Math.round(cw * curDpr), ph = Math.round(ch * curDpr);
    if (el.width !== pw || el.height !== ph) {{ el.width = pw; el.height = ph; }}
    el.style.width = cw + "px";
    el.style.height = ch + "px";
  }});
}}

function getPhysZoom(baseZoom) {{
  return Math.max(1, Math.round(baseZoom * curDpr));
}}

function getAttackBySlug(slug) {{
  return DATA.attacks.find((a) => a.slug === slug) || null;
}}

function getIdleSlot(dir) {{
  if (state.forcedIdleSlot !== null) {{
    if (state.forcedIdleSlot >= 8 && dir >= 2) return 0;
    return state.forcedIdleSlot;
  }}
  if (state.blink && (dir === 0 || dir === 1) && (state.idleCycles % 3 === 2)) {{
    if (state.idleFrame === 6) return 8;
    if (state.idleFrame === 7) return 9;
  }}
  return state.idleFrame;
}}

function triggerSkill(idx, isComboChain = false, customQueue = null) {{
  state.paused = false;
  state.forcedIdleSlot = null;
  state.attacking = true;
  state.atkIdx = idx;
  state.atkFrame = 0;
  atkAcc = 0;
  comboGapT = 0;
  state.hitTriggeredFrame = -1;
  state.comboLoopActive = isComboChain;
  if (isComboChain) {{
    if (customQueue) state.comboQueue = customQueue;
    state.comboPos = 0;
    state.atkIdx = state.comboQueue[0];
  }}
  state.quadMode = DATA.attacks[state.atkIdx].slug;
  if (state.mode === "idle" || state.mode === "patrol") state.mode = "combat";
  renderButtons();
  syncPauseUI();
}}

function spawnBossHitVfx(sk, previewPeak = false) {{
  const arena = document.getElementById("arena");
  const z = getPhysZoom(state.zoom);
  const boss = DATA.bosses[state.bossIdx];
  const bossX = Math.round((arena.width / z) * 0.67);
  const bossY = Math.round((arena.height / z) - 20);
  // Unity Collider.ClosestPoint(paladin.position) -> closest hitbox edge facing hero!
  const dx = state.px - bossX;
  const dy = state.py - bossY;
  const dist = Math.max(1, Math.hypot(dx, dy));
  const hitX = Math.round(bossX + (dx / dist) * boss.hitboxR);
  const hitY = Math.round(bossY + (dy / dist) * Math.min(8, boss.hitboxR * 0.35));

  if (sk.vfxMode === "projectile" && sk.vfxId && DATA.vfx[sk.vfxId]) {{
    const meta = DATA.vfx[sk.vfxId];
    const facingLeft = (state.dir === 1 || state.dir === 3);
    const startX = Math.round(state.px + (facingLeft ? -18 : 18));
    const startY = Math.round(state.py - 18);
    const targetY = Math.round(bossY - 22);
    if (previewPeak) {{
      activeVfx.length = 0;
      activeProjs.length = 0;
      // Paused inspector preview: show projectile cleanly in flight AND impact at boss!
      activeProjs.push({{
        id: sk.vfxId,
        x: Math.round((startX + hitX) * 0.52),
        y: Math.round((startY + targetY) * 0.5),
        tx: hitX, ty: targetY,
        flipX: facingLeft,
        frame: 2, acc: 0, speed: meta.speed || 200,
      }});
      activeVfx.push({{ id: sk.vfxId, x: hitX, y: targetY, frame: (meta.impactStart || 8) + 2, acc: 0 }});
    }} else {{
      activeProjs.push({{
        id: sk.vfxId,
        x: startX, y: startY,
        tx: hitX, ty: targetY,
        flipX: facingLeft,
        frame: 0, acc: 0, speed: meta.speed || 200,
      }});
    }}
    return;
  }}

  if (sk.vfxMode === "ranged_summon" && sk.vfxId && DATA.vfx[sk.vfxId]) {{
    const meta = DATA.vfx[sk.vfxId];
    if (previewPeak) {{
      activeVfx.length = 0;
      activeProjs.length = 0;
      state.bossFlashT = 0.12;
      state.bossShakeT = 0.14;
      activeVfx.push({{ id: sk.vfxId, x: hitX, y: hitY, frame: meta.impactTriggerFrame || 9, acc: 0, impactDone: true }});
    }} else {{
      activeVfx.push({{ id: sk.vfxId, x: hitX, y: hitY, frame: 0, acc: 0, impactDone: false }});
    }}
    return;
  }}

  state.bossFlashT = 0.10;
  state.bossShakeT = 0.14;
  if (sk.vfxId && DATA.vfx[sk.vfxId]) {{
    const meta = DATA.vfx[sk.vfxId];
    const baseF = meta.startFrame || 0;
    if (previewPeak) {{ activeVfx.length = 0; activeProjs.length = 0; }}
    activeVfx.push({{ id: sk.vfxId, x: hitX, y: hitY, frame: previewPeak ? Math.min(meta.frames - 1, baseF + 3) : baseF, acc: 0, impactDone: true }});
  }}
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
function getBgCss() {{
  return "rgb(" + state.bgRgb[0] + "," + state.bgRgb[1] + "," + state.bgRgb[2] + ")";
}}
function isBgLight() {{
  return (0.299 * state.bgRgb[0] + 0.587 * state.bgRgb[1] + 0.114 * state.bgRgb[2]) >= 145;
}}
function saveBgPrefs() {{
  try {{ localStorage.setItem("astella_viewer_bg", JSON.stringify({{ bgMode: state.bgMode, bgRgb: state.bgRgb }})); }} catch (_) {{}}
}}
function loadBgPrefs() {{
  try {{
    const raw = localStorage.getItem("astella_viewer_bg");
    if (!raw) return;
    const p = JSON.parse(raw);
    if (p && (p.bgMode === "dungeon" || p.bgMode === "rgb")) state.bgMode = p.bgMode;
    else if (p && p.bgMode === "white") state.bgMode = "rgb";
    if (p && Array.isArray(p.bgRgb) && p.bgRgb.length === 3) state.bgRgb = p.bgRgb.map(clampByte);
  }} catch (_) {{}}
}}
function syncBgControls() {{
  const pk = document.getElementById("bgColorPicker");
  const rEl = document.getElementById("bgR");
  const gEl = document.getElementById("bgG");
  const bEl = document.getElementById("bgB");
  if (pk) pk.value = rgbToHex(state.bgRgb);
  if (rEl && document.activeElement !== rEl) rEl.value = state.bgRgb[0];
  if (gEl && document.activeElement !== gEl) gEl.value = state.bgRgb[1];
  if (bEl && document.activeElement !== bEl) bEl.value = state.bgRgb[2];
  const aStage = document.getElementById("arenaStage");
  if (aStage) aStage.style.background = (state.bgMode === "rgb") ? getBgCss() : "#181622";
}}
function applyRgbColor(rgb, activate) {{
  state.bgRgb = rgb.map(clampByte);
  if (activate) state.bgMode = "rgb";
  saveBgPrefs();
  renderButtons();
}}

function drawStoneArena(ctx, w, h, z) {{
  const wallH = Math.floor(h * 0.30 / z) * z;
  if (state.bgMode === "rgb") {{
    ctx.fillStyle = getBgCss();
    ctx.fillRect(0, 0, w, h);
    return;
  }}
  ctx.fillStyle = "#1c1a26"; ctx.fillRect(0, 0, w, wallH);
  for (let px = 18 * z; px < w; px += 64 * z) {{
    ctx.fillStyle = "#252233"; ctx.fillRect(px, 0, 12 * z, wallH);
  }}
  ctx.fillStyle = "#3a3546"; ctx.fillRect(0, wallH - 2 * z, w, 2 * z);
  const ts = 16 * z;
  for (let gy = 0, y = wallH; y < h; gy++, y += ts) {{
    const xOff = (gy % 2) ? (ts / 2) : 0;
    for (let gx = -2, x = -xOff; x < w + ts * 2; gx++, x += ts) {{
      const v = ((Math.abs(gx) * 7 + gy * 13) % 7) - 3;
      ctx.fillStyle = "rgb(" + (46 + v) + "," + (43 + v) + "," + (54 + v) + ")";
      ctx.fillRect(x, y, ts, ts);
      ctx.fillStyle = "#1f1d28";
      ctx.fillRect(x, y + ts - z, ts, z);
      ctx.fillRect(x + ts - z, y, z, ts);
    }}
  }}
}}

function drawShadow(ctx, cx, gy, rx, ry) {{
  ctx.save();
  ctx.fillStyle = (state.bgMode === "rgb" && isBgLight()) ? "rgba(20,18,30,0.22)" : "rgba(10,8,16,0.46)";
  ctx.beginPath(); ctx.ellipse(cx, gy, rx, ry, 0, 0, Math.PI * 2); ctx.fill();
  ctx.restore();
}}

function update(dt) {{
  syncCanvasDPI();
  const arena = document.getElementById("arena");
  const z = getPhysZoom(state.zoom);
  const aw = arena.width / z;
  const ah = arena.height / z;
  const minY = ah * 0.34 + 14;
  const maxY = ah - 12;

  if (state.bossFlashT > 0) state.bossFlashT = Math.max(0, state.bossFlashT - dt);
  if (state.bossShakeT > 0) state.bossShakeT = Math.max(0, state.bossShakeT - dt);

  let vx = 0, vy = 0;
  if (state.mode === "wasd") {{
    if (keys["KeyW"] || keys["ArrowUp"]) vy -= 1;
    if (keys["KeyS"] || keys["ArrowDown"]) vy += 1;
    if (keys["KeyA"] || keys["ArrowLeft"]) vx -= 1;
    if (keys["KeyD"] || keys["ArrowRight"]) vx += 1;
    state.moving = !state.attacking && (vx !== 0 || vy !== 0);
    if (state.moving) {{
      const len = Math.hypot(vx, vy);
      vx /= len; vy /= len;
      const spd = 72;
      state.px = Math.max(24, Math.min(aw - 24, state.px + vx * spd * dt));
      state.py = Math.max(minY, Math.min(maxY, state.py + vy * spd * dt));
      if (vy < -0.1) state.dir = (vx < 0) ? 3 : 2;
      else state.dir = (vx < 0) ? 1 : 0;
    }}
  }} else if (state.mode === "patrol") {{
    state.attacking = false;
    state.moving = true;
    if (!state.paused) state.patrolT += dt * 1.05;
    const cx = aw * 0.35, cy = (minY + maxY) * 0.56;
    const rx = Math.min(68, aw * 0.20), ry = Math.min(24, (maxY - minY) * 0.32);
    const nx = cx + Math.cos(state.patrolT) * rx;
    const ny = cy + Math.sin(state.patrolT) * ry;
    vx = nx - state.px; vy = ny - state.py;
    state.px = nx; state.py = ny;
    if (vy < -0.05) state.dir = (vx < 0) ? 3 : 2;
    else state.dir = (vx < 0) ? 1 : 0;
  }} else if (state.mode === "combat") {{
    state.moving = false;
    const curSk = DATA.attacks[state.atkIdx] || getAttackBySlug(state.quadMode);
    const isRanged = curSk && (curSk.vfxMode === "projectile" || curSk.vfxMode === "ranged_summon");
    // Melee skills stand at close striking range; ranged skills stand back so distant command & plunge are clearly visible!
    state.px = Math.round(aw * (isRanged ? 0.30 : 0.45));
    state.py = Math.round(ah - 20);
  }} else {{
    state.attacking = false;
    state.moving = false;
    state.px = Math.round(aw * 0.36);
    state.py = Math.round(ah - 20);
  }}

  if (!state.paused) {{
    // Advance Idle & Run timers
    idleAcc += dt * state.idleFps;
    if (idleAcc >= 1) {{
      const prevI = state.idleFrame;
      state.idleFrame = (state.idleFrame + Math.floor(idleAcc)) % 8;
      if (state.idleFrame < prevI) state.idleCycles++;
      idleAcc %= 1;
    }}
    runAcc += dt * state.runFps;
    if (runAcc >= 1) {{
      state.runFrame = (state.runFrame + Math.floor(runAcc)) % 6;
      runAcc %= 1;
    }}

    // Advance active attack animation
    if (state.attacking) {{
      const sk = DATA.attacks[state.atkIdx];
      // First-hit light flash on 2-hit combos (1-2 Holy Cross, 2-1 Shield Combo, 2-3 Judgment Combo)
      if ((sk.slug === "02_holy_cross" || sk.slug === "05_shield_combo" || sk.slug === "07_judgment_combo")
          && state.atkFrame === 1 && state.hitTriggeredFrame !== 1) {{
        state.hitTriggeredFrame = 1;
        state.bossFlashT = 0.08;
        state.bossShakeT = 0.08;
      }}
      if (state.atkFrame === sk.hitFrame && state.hitTriggeredFrame !== sk.hitFrame) {{
        state.hitTriggeredFrame = sk.hitFrame;
        spawnBossHitVfx(sk, false);
      }}
      atkAcc += dt * state.atkFps;
      if (atkAcc >= 1) {{
        state.atkFrame += Math.floor(atkAcc);
        atkAcc %= 1;
        if (state.atkFrame >= sk.frameCount) {{
          if (state.comboLoopActive) {{
            state.comboPos++;
            if (state.comboPos < state.comboQueue.length) {{
              state.atkIdx = state.comboQueue[state.comboPos];
              state.atkFrame = 0;
              state.hitTriggeredFrame = -1;
              state.quadMode = DATA.attacks[state.atkIdx].slug;
              renderButtons();
            }} else if (state.loopSkill && state.mode === "combat") {{
              state.attacking = false;
              comboGapT = 0.65;
            }} else {{
              state.attacking = false;
              state.comboLoopActive = false;
            }}
          }} else if (state.loopSkill && state.mode === "combat") {{
            state.attacking = false;
            comboGapT = 0.50;
          }} else {{
            state.attacking = false;
          }}
        }}
      }}
    }} else if (state.mode === "combat" && state.loopSkill) {{
      comboGapT -= dt;
      if (comboGapT <= 0) {{
        if (state.comboLoopActive) {{
          state.comboPos = 0;
          state.atkIdx = state.comboQueue[0];
        }}
        state.attacking = true;
        state.atkFrame = 0;
        state.hitTriggeredFrame = -1;
        state.quadMode = DATA.attacks[state.atkIdx].slug;
        renderButtons();
      }}
    }}

    // Advance Live Projectiles (2-2 Sword Wave & 3-1 Light Spear) -> Impact Burst on Boss Hitbox!
    for (let i = activeProjs.length - 1; i >= 0; i--) {{
      const p = activeProjs[i];
      const meta = DATA.vfx[p.id];
      const flyF = meta.projFlyFrames || 8;
      p.acc += dt * meta.fps;
      if (p.acc >= 1) {{
        p.frame = (p.frame + Math.floor(p.acc)) % flyF;
        p.acc %= 1;
      }}
      const dx = p.tx - p.x;
      const dy = p.ty - p.y;
      const d = Math.hypot(dx, dy);
      const step = p.speed * dt;
      if (d <= step + 4) {{
        state.bossFlashT = 0.12;
        state.bossShakeT = 0.15;
        activeVfx.push({{ id: p.id, x: p.tx, y: p.ty, frame: meta.impactStart || 8, acc: 0 }});
        activeProjs.splice(i, 1);
      }} else {{
        p.x += (dx / d) * step;
        p.y += (dy / d) * step;
      }}
    }}

    // Advance Boss Impact Stained-Glass VFX
    for (let i = activeVfx.length - 1; i >= 0; i--) {{
      const v = activeVfx[i];
      const meta = DATA.vfx[v.id];
      v.acc += dt * meta.fps;
      if (v.acc >= 1) {{
        v.frame += Math.floor(v.acc);
        v.acc %= 1;
      }}
      // Trigger Boss hit-flash & shake right when the plunging Heavenly Light Sword impales the Boss!
      if (!v.impactDone && meta.impactTriggerFrame && v.frame >= meta.impactTriggerFrame) {{
        v.impactDone = true;
        state.bossFlashT = 0.14;
        state.bossShakeT = 0.18;
      }}
      if (v.frame >= meta.frames) activeVfx.splice(i, 1);
    }}
  }}
}}

function render() {{
  const canvas = document.getElementById("arena");
  const ctx = canvas.getContext("2d");
  ctx.imageSmoothingEnabled = false;
  const z = getPhysZoom(state.zoom);
  drawStoneArena(ctx, canvas.width, canvas.height, z);

  const boss = DATA.bosses[state.bossIdx];
  const bImg = bossImgs[boss.id];
  const shakeX = state.bossShakeT > 0 ? ((Math.floor(state.bossShakeT * 60) % 2 === 0) ? 1 : -1) : 0;
  const bossX = Math.round((canvas.width / z) * 0.67) + shakeX;
  const bossY = Math.round((canvas.height / z) - 20);

  const drawBoss = () => {{
    if (!bImg) return;
    drawShadow(ctx, bossX * z, bossY * z, Math.floor(boss.w * z * 0.28), Math.floor(5 * z));
    ctx.save();
    ctx.translate((bossX + Math.floor(boss.w / 2)) * z, (bossY - boss.footY) * z);
    ctx.scale(-1, 1);
    if (state.bossFlashT > 0) ctx.filter = "brightness(1.45)";
    ctx.drawImage(bImg, 0, 0, boss.w, boss.h, 0, 0, boss.w * z, boss.h * z);
    ctx.restore();
  }};

  const drawHero = () => {{
    const hpx = Math.round(state.px);
    const hpy = Math.round(state.py);
    const inspectedAtk = getAttackBySlug(state.quadMode);
    if (state.attacking || (state.paused && inspectedAtk)) {{
      const sk = state.attacking ? DATA.attacks[state.atkIdx] : inspectedAtk;
      const aim = atkImgs[sk.slug];
      if (!aim) return;
      const f = Math.min(sk.frameCount - 1, Math.max(0, state.atkFrame));
      const shadowScale = ((sk.slug === "03_dawn_blade" && (f === 1 || f === 2 || f === 3)) || (sk.slug === "07_judgment_combo" && (f === 2 || f === 3))) ? 0.65 : 1.0;
      drawShadow(ctx, hpx * z, hpy * z, Math.floor(11 * z * shadowScale), Math.floor(3.5 * z * shadowScale));
      ctx.drawImage(aim, f * 96, state.dir * 96, 96, 96, (hpx - 48) * z, (hpy - 76) * z, 96 * z, 96 * z);
    }} else if (state.moving) {{
      if (!runImg) return;
      const airShrink = (state.runFrame === 2 || state.runFrame === 5) ? 0.76 : 1.0;
      drawShadow(ctx, hpx * z, hpy * z, Math.floor(10 * z * airShrink), Math.floor(3.5 * z * airShrink));
      ctx.drawImage(runImg, state.runFrame * 64, state.dir * 64, 64, 64, (hpx - 32) * z, (hpy - 60) * z, 64 * z, 64 * z);
    }} else {{
      if (!idleImg) return;
      const slot = getIdleSlot(state.dir);
      drawShadow(ctx, hpx * z, hpy * z, Math.floor(10 * z), Math.floor(3.5 * z));
      ctx.drawImage(idleImg, slot * 64, state.dir * 64, 64, 64, (hpx - 32) * z, (hpy - 60) * z, 64 * z, 64 * z);
    }}
  }};

  if (state.py < bossY) {{ drawHero(); drawBoss(); }}
  else {{ drawBoss(); drawHero(); }}

  // Render active Live Projectiles (2-2 Sword Wave & 3-1 Light Spear)
  for (const p of activeProjs) {{
    const meta = DATA.vfx[p.id];
    const vim = vfxImgs[p.id];
    if (!vim) continue;
    const px = Math.round(p.x);
    const py = Math.round(p.y);
    ctx.save();
    if (p.flipX) {{
      ctx.translate(px * z, py * z);
      ctx.scale(-1, 1);
      ctx.drawImage(vim, p.frame * meta.size, 0, meta.size, meta.size, -meta.pivotX * z, -meta.pivotY * z, meta.size * z, meta.size * z);
    }} else {{
      ctx.drawImage(vim, p.frame * meta.size, 0, meta.size, meta.size, (px - meta.pivotX) * z, (py - meta.pivotY) * z, meta.size * z, meta.size * z);
    }}
    ctx.restore();
  }}

  // Render active Boss Hitbox Closest-Point 2단계 클린 스테인드글라스 VFX over boss!
  for (const v of activeVfx) {{
    const meta = DATA.vfx[v.id];
    const vim = vfxImgs[v.id];
    if (!vim) continue;
    ctx.drawImage(vim, v.frame * meta.size, 0, meta.size, meta.size, (v.x - meta.pivotX) * z, (v.y - meta.pivotY) * z, meta.size * z, meta.size * z);
  }}

  // Top HUD bar
  const hudPad = Math.round(10 * curDpr);
  const hudW = Math.round(580 * curDpr);
  const hudH = Math.round(26 * curDpr);
  ctx.fillStyle = "rgba(18,16,24,0.82)";
  ctx.fillRect(hudPad, hudPad, hudW, hudH);
  const inspectedAtk = getAttackBySlug(state.quadMode);
  let fTxt = "";
  let colTxt = "#e6be58";
  if (state.attacking || (state.paused && inspectedAtk)) {{
    const sk = state.attacking ? DATA.attacks[state.atkIdx] : inspectedAtk;
    const f = Math.min(sk.frameCount - 1, state.atkFrame);
    fTxt = "[" + sk.key + "] " + sk.ko + " · " + sk.phases[f];
    colTxt = "#7ae6ff";
  }} else if (state.moving) {{
    fTxt = "달리기 6F · " + DATA.runPhases[state.runFrame];
    colTxt = "#7be0c0";
  }} else {{
    fTxt = "대기 8F · " + (IDLE_SLOT_LABELS[getIdleSlot(state.dir)] || DATA.idlePhases[state.idleFrame]);
  }}
  ctx.fillStyle = colTxt;
  ctx.font = Math.round(12 * curDpr) + "px 'Malgun Gothic', sans-serif";
  ctx.fillText("3번 수호기사 (37px) · " + fTxt + "  |  " + boss.label + "  [" + state.zoom + "x · 1:" + z + "px]", Math.round(18 * curDpr), Math.round(27 * curDpr));

  // 4-Direction Simultaneous Quad View (Exact Integer Physical Pixels!)
  const rgbBgActive = (state.bgMode === "rgb");
  const rgbBgCss = getBgCss();
  const rgbLight = isBgLight();
  const qc = document.getElementById("quadView");
  const qctx = qc.getContext("2d");
  qctx.imageSmoothingEnabled = false;
  qctx.fillStyle = "#1d1b28"; qctx.fillRect(0, 0, qc.width, qc.height);
  const dLabels = ["FR 정면-우 →", "← FL 정면-좌", "BR 후면-우 ↗", "↖ BL 후면-좌"];
  const cw = qc.width / 4;
  const qAtk = getAttackBySlug(state.quadMode);
  // Keep uniform 3x scale across Idle, Run, AND all 4 Attacks so hero never shrinks in Quad View!
  const qz = getPhysZoom(3);
  const groundY = Math.round(196 * curDpr);
  const pad = Math.round(6 * curDpr);
  for (let d = 0; d < 4; d++) {{
    const ox = Math.round(d * cw);
    const cardW = Math.round(cw) - pad * 2;
    qctx.fillStyle = rgbBgActive ? rgbBgCss : ((d === state.dir) ? "#2e2a40" : "#232030");
    qctx.fillRect(ox + pad, pad, cardW, qc.height - pad * 2);
    qctx.strokeStyle = (d === state.dir) ? "#e6be58" : (rgbBgActive ? (rgbLight ? "rgba(24,22,34,0.35)" : "rgba(255,255,255,0.28)") : "#3b3650");
    qctx.lineWidth = Math.max(1, Math.round(((d === state.dir && rgbBgActive) ? 2 : 1) * curDpr));
    qctx.strokeRect(ox + pad + 0.5, pad + 0.5, cardW - 1, qc.height - pad * 2 - 1);
    qctx.strokeStyle = rgbBgActive ? (rgbLight ? "rgba(24,22,34,0.25)" : "rgba(255,255,255,0.25)") : "#524a6a";
    qctx.beginPath(); qctx.moveTo(ox + Math.round(22 * curDpr), groundY); qctx.lineTo(ox + Math.round(cw) - Math.round(22 * curDpr), groundY); qctx.stroke();

    qctx.save();
    qctx.beginPath();
    qctx.rect(ox + pad + 1, pad + 1, cardW - 2, qc.height - pad * 2 - 2);
    qctx.clip();
    if (qAtk && atkImgs[qAtk.slug]) {{
      const sprSz = 96 * qz;
      const dx = Math.round(ox + (cw - sprSz) / 2);
      const dy = groundY - 76 * qz;
      const f = Math.min(qAtk.frameCount - 1, state.atkFrame);
      qctx.drawImage(atkImgs[qAtk.slug], f * 96, d * 96, 96, 96, dx, dy, sprSz, sprSz);
    }} else if (state.quadMode === "idle" && idleImg) {{
      const sprSz = 64 * qz;
      const dx = Math.round(ox + (cw - sprSz) / 2);
      const dy = groundY - 60 * qz;
      const slot = getIdleSlot(d);
      qctx.drawImage(idleImg, slot * 64, d * 64, 64, 64, dx, dy, sprSz, sprSz);
    }} else if (runImg) {{
      const sprSz = 64 * qz;
      const dx = Math.round(ox + (cw - sprSz) / 2);
      const dy = groundY - 60 * qz;
      qctx.drawImage(runImg, state.runFrame * 64, d * 64, 64, 64, dx, dy, sprSz, sprSz);
    }}
    qctx.restore();
    qctx.fillStyle = rgbBgActive ? (rgbLight ? "#181622" : "#f2eefc") : "#d8d2ea";
    qctx.font = Math.round(12 * curDpr) + "px 'Malgun Gothic', sans-serif";
    qctx.fillText(dLabels[d], ox + Math.round(14 * curDpr), Math.round(24 * curDpr));
  }}

  // Bottom Frame-by-Frame Inspector Strip
  const sc = document.getElementById("frameStrip");
  const sctx = sc.getContext("2d");
  sctx.imageSmoothingEnabled = false;
  sctx.fillStyle = "#1d1b28"; sctx.fillRect(0, 0, sc.width, sc.height);
  const totalSlots = qAtk ? qAtk.frameCount : (state.quadMode === "idle" ? ((state.dir < 2) ? 10 : 8) : 6);
  const activeSlot = qAtk ? Math.min(qAtk.frameCount - 1, state.atkFrame) : (state.quadMode === "idle" ? getIdleSlot(state.dir) : state.runFrame);
  const cellW = sc.width / totalSlots;
  const sz = getPhysZoom(qAtk ? 1.5 : 2);
  const sGround = Math.round(128 * curDpr);
  const sPad = Math.round(3 * curDpr);
  for (let i = 0; i < totalSlots; i++) {{
    const cx0 = Math.round(i * cellW);
    const cw0 = Math.round(cellW) - sPad * 2;
    const isSel = (i === activeSlot);
    const isHit = qAtk && (i === qAtk.hitFrame);
    const isBlink = (state.quadMode === "idle") && i >= 8;
    sctx.fillStyle = rgbBgActive ? rgbBgCss : (isSel ? "#342f4a" : (isHit ? "#2c2440" : (isBlink ? "#1c2d2c" : "#242132")));
    sctx.fillRect(cx0 + sPad, sPad, cw0, sc.height - sPad * 2);
    sctx.strokeStyle = isSel ? "#e6be58" : (isHit ? (rgbBgActive && rgbLight ? "#1d4ed8" : "#7ae6ff") : (isBlink ? "#4d8a7e" : (rgbBgActive ? (rgbLight ? "rgba(24,22,34,0.30)" : "rgba(255,255,255,0.28)") : "#3a354e")));
    sctx.lineWidth = Math.max(1, Math.round((isSel ? 2 : 1) * curDpr));
    sctx.strokeRect(cx0 + sPad + 0.5, sPad + 0.5, cw0 - 1, sc.height - sPad * 2 - 1);

    sctx.save();
    sctx.beginPath();
    sctx.rect(cx0 + sPad + 1, sPad + 1, cw0 - 2, sc.height - sPad * 2 - 2);
    sctx.clip();
    if (qAtk && atkImgs[qAtk.slug]) {{
      const sSpr = 96 * sz;
      const dx = Math.round(cx0 + (cellW - sSpr) / 2);
      const dy = sGround - 76 * sz;
      sctx.drawImage(atkImgs[qAtk.slug], i * 96, state.dir * 96, 96, 96, dx, dy, sSpr, sSpr);
    }} else if (state.quadMode === "idle" && idleImg) {{
      const sSpr = 64 * sz;
      const dx = Math.round(cx0 + (cellW - sSpr) / 2);
      const dy = sGround - 60 * sz;
      sctx.drawImage(idleImg, i * 64, state.dir * 64, 64, 64, dx, dy, sSpr, sSpr);
    }} else if (runImg) {{
      const sSpr = 64 * sz;
      const dx = Math.round(cx0 + (cellW - sSpr) / 2);
      const dy = sGround - 60 * sz;
      sctx.drawImage(runImg, i * 64, state.dir * 64, 64, 64, dx, dy, sSpr, sSpr);
    }}
    sctx.restore();
    sctx.fillStyle = rgbBgActive
      ? (rgbLight ? (isSel ? "#9a5b00" : (isHit ? "#1d4ed8" : "#181622")) : (isSel ? "#ffe082" : (isHit ? "#7ae6ff" : "#f2eefc")))
      : (isSel ? "#e6be58" : (isHit ? "#7ae6ff" : (isBlink ? "#9ae0d2" : "#bfb8d4")));
    sctx.font = Math.round(10 * curDpr) + "px 'Malgun Gothic', sans-serif";
    const lbl = qAtk ? ("F" + i + (isHit ? "★" : "")) : (state.quadMode === "idle" ? (i < 8 ? ("F" + i) : (i === 8 ? "Half" : "Shut")) : ("F" + i));
    sctx.fillText(lbl, cx0 + Math.round(7 * curDpr), Math.round(17 * curDpr));
  }}

  const curLbl = qAtk
    ? ("[" + qAtk.key + "] " + qAtk.phases[activeSlot] + " (" + (activeSlot + 1) + "/" + totalSlots + ")")
    : (state.quadMode === "idle"
      ? (IDLE_SLOT_LABELS[activeSlot] + " (" + (activeSlot + 1) + "/" + totalSlots + ")")
      : (DATA.runPhases[activeSlot] + " (" + (activeSlot + 1) + "/6)"));
  const lblEl = document.getElementById("curFrameLabel");
  if (lblEl && lblEl.textContent !== curLbl) lblEl.textContent = curLbl;
  document.querySelectorAll("#framePillBtns .btn").forEach((p, idx) => p.classList.toggle("active", idx === activeSlot));
}}

function loop(ts) {{
  if (!lastTime) lastTime = ts;
  const dt = Math.min(0.05, (ts - lastTime) / 1000);
  lastTime = ts;
  update(dt);
  render();
  requestAnimationFrame(loop);
}}

function syncPauseUI() {{
  const pb = document.getElementById("pauseBtn");
  pb.classList.toggle("active", state.paused);
  pb.textContent = state.paused ? "재생" : "일시정지";
  const rb = document.getElementById("resumeFrameBtn");
  rb.classList.toggle("active", !state.paused);
  rb.textContent = state.paused ? "▶ 자동 재생" : "⏸ 재생 중";
  const lb = document.getElementById("loopSkillBtn");
  lb.classList.toggle("active", state.loopSkill);
  lb.textContent = state.loopSkill ? "스킬 반복 ON" : "스킬 반복 OFF";
}}

function selectInspectFrame(slot) {{
  state.paused = true;
  const qAtk = getAttackBySlug(state.quadMode);
  if (qAtk) {{
    const s = ((slot % qAtk.frameCount) + qAtk.frameCount) % qAtk.frameCount;
    state.atkIdx = DATA.attacks.indexOf(qAtk);
    state.atkFrame = s;
    state.attacking = true;
    if (s === qAtk.hitFrame) spawnBossHitVfx(qAtk, true);
    else {{ activeVfx.length = 0; activeProjs.length = 0; }}
  }} else if (state.quadMode === "idle") {{
    const maxS = (state.dir < 2) ? 10 : 8;
    const s = ((slot % maxS) + maxS) % maxS;
    state.forcedIdleSlot = s;
    if (s < 8) state.idleFrame = s;
    state.attacking = false;
  }} else {{
    const s = ((slot % 6) + 6) % 6;
    state.runFrame = s;
    state.attacking = false;
  }}
  syncPauseUI();
}}

function stepInspectFrame(delta) {{
  const qAtk = getAttackBySlug(state.quadMode);
  if (qAtk) selectInspectFrame(state.atkFrame + delta);
  else if (state.quadMode === "idle") selectInspectFrame(getIdleSlot(state.dir) + delta);
  else selectInspectFrame(state.runFrame + delta);
}}

function renderFramePills() {{
  const box = document.getElementById("framePillBtns");
  if (!box) return;
  box.innerHTML = "";
  const qAtk = getAttackBySlug(state.quadMode);
  const labels = qAtk ? qAtk.phases : (state.quadMode === "idle" ? IDLE_SLOT_LABELS.slice(0, state.dir < 2 ? 10 : 8) : DATA.runPhases);
  labels.forEach((lbl, idx) => {{
    const b = document.createElement("button");
    b.className = "btn";
    b.textContent = lbl;
    b.onclick = () => selectInspectFrame(idx);
    box.appendChild(b);
  }});
}}

function renderButtons() {{
  const sb = document.getElementById("skillActionBtns");
  sb.innerHTML = "";
  const isCombo1 = state.comboLoopActive && state.attacking && state.comboQueue[0] === 0;
  const isCombo2 = state.comboLoopActive && state.attacking && state.comboQueue[0] === 4;

  const cb1 = document.createElement("button");
  cb1.className = "btn skill" + (isCombo1 ? " active" : "");
  cb1.textContent = "[1] 1번 3단 콤보";
  cb1.onclick = () => triggerSkill(0, true, [0, 1, 2]);
  sb.appendChild(cb1);

  if (DATA.attacks.length >= 7) {{
    const cb2 = document.createElement("button");
    cb2.className = "btn skill" + (isCombo2 ? " active" : "");
    cb2.textContent = "[2] 2번 스킬 3종";
    cb2.onclick = () => triggerSkill(4, true, [4, 5, 6]);
    sb.appendChild(cb2);
  }}

  DATA.attacks.forEach((sk, idx) => {{
    const b = document.createElement("button");
    b.className = "btn skill" + (!state.comboLoopActive && state.attacking && state.atkIdx === idx ? " active" : "");
    b.textContent = "[" + sk.key + "] " + sk.ko;
    b.onclick = () => triggerSkill(idx, false);
    sb.appendChild(b);
  }});

  const mb = document.getElementById("modeBtns");
  mb.innerHTML = "";
  [["combat", "보스 전투 시연"], ["wasd", "WASD 직접조작"], ["idle", "대기 8F"], ["patrol", "자동 순찰"]].forEach(([k, lbl]) => {{
    const b = document.createElement("button");
    b.className = "btn" + (state.mode === k ? " active" : "");
    b.textContent = lbl;
    b.onclick = () => {{
      state.mode = k;
      if (k === "idle") {{ state.attacking = false; state.quadMode = "idle"; }}
      if (k === "patrol") {{ state.attacking = false; state.quadMode = "run"; }}
      renderButtons();
    }};
    mb.appendChild(b);
  }});

  const db = document.getElementById("dirBtns");
  db.innerHTML = "";
  ["FR→", "←FL", "BR↗", "↖BL"].forEach((lbl, i) => {{
    const b = document.createElement("button");
    b.className = "btn" + (state.dir === i ? " active" : "");
    b.textContent = lbl;
    b.onclick = () => {{ state.dir = i; renderButtons(); }};
    db.appendChild(b);
  }});

  const bb = document.getElementById("bossBtns");
  bb.innerHTML = "";
  DATA.bosses.forEach((bo, i) => {{
    const b = document.createElement("button");
    b.className = "btn" + (state.bossIdx === i ? " active" : "");
    b.textContent = bo.label.split(" · ")[1] || bo.label;
    b.onclick = () => {{ state.bossIdx = i; renderButtons(); }};
    bb.appendChild(b);
  }});

  const zb = document.getElementById("zoomBtns");
  zb.innerHTML = "";
  [2, 3, 4].forEach((z) => {{
    const b = document.createElement("button");
    b.className = "btn" + (state.zoom === z ? " active" : "");
    b.textContent = z + "x";
    b.onclick = () => {{ state.zoom = z; renderButtons(); }};
    zb.appendChild(b);
  }});

  const bgb = document.getElementById("bgBtns");
  if (bgb) {{
    bgb.innerHTML = "";
    [["dungeon", "던전 배경"], ["rgb", "RGB 배경"]].forEach(([k, lbl]) => {{
      const b = document.createElement("button");
      b.className = "btn" + (state.bgMode === k ? " active" : "");
      b.textContent = lbl;
      b.onclick = () => {{ state.bgMode = k; saveBgPrefs(); renderButtons(); }};
      bgb.appendChild(b);
    }});
  }}
  syncBgControls();

  const qb = document.getElementById("quadModeBtns");
  qb.innerHTML = "";
  const qItems = [
    ["idle", "대기 8F"],
    ["run", "달리기 6F"],
    ...DATA.attacks.map((sk) => [sk.slug, "[" + sk.key + "] " + sk.ko]),
  ];
  qItems.forEach(([k, lbl]) => {{
    const b = document.createElement("button");
    b.className = "btn" + (state.quadMode === k ? " active" : "");
    b.textContent = lbl;
    b.onclick = () => {{
      state.quadMode = k;
      state.forcedIdleSlot = null;
      const aIdx = DATA.attacks.findIndex((a) => a.slug === k);
      if (aIdx >= 0) {{
        state.atkIdx = aIdx;
        state.atkFrame = 0;
        state.attacking = true;
        state.comboLoopActive = false;
      }} else {{
        state.attacking = false;
      }}
      renderButtons();
    }};
    qb.appendChild(b);
  }});

  renderFramePills();
}}

window.addEventListener("keydown", (e) => {{
  if (e.target && (e.target.tagName === "INPUT" || e.target.tagName === "TEXTAREA")) return;
  if (["KeyW","KeyA","KeyS","KeyD","ArrowUp","ArrowDown","ArrowLeft","ArrowRight"].includes(e.code)) {{
    keys[e.code] = true;
    state.forcedIdleSlot = null;
    if (state.paused) {{ state.paused = false; syncPauseUI(); }}
    if (state.mode !== "wasd") {{ state.mode = "wasd"; renderButtons(); }}
    e.preventDefault();
  }} else if (e.code === "Digit1") {{
    // Press 1 repeatedly to chain 1-1 -> 1-2 -> 1-3 combo!
    if (!state.attacking) triggerSkill(0, false);
    else if (state.atkIdx === 0) triggerSkill(1, false);
    else if (state.atkIdx === 1) triggerSkill(2, false);
    else triggerSkill(0, false);
  }} else if (e.code === "Digit2" && DATA.attacks.length >= 7) {{
    // Press 2 repeatedly to cycle 2-1 -> 2-2 -> 2-3!
    if (!state.attacking || state.atkIdx < 4 || state.atkIdx > 6) triggerSkill(4, false);
    else if (state.atkIdx === 4) triggerSkill(5, false);
    else if (state.atkIdx === 5) triggerSkill(6, false);
    else triggerSkill(4, false);
  }} else if (e.code === "Digit3" && DATA.attacks.length >= 8) {{
    triggerSkill(7, false);
  }} else if (e.code === "Digit4") {{
    triggerSkill(3, false);
  }} else if (e.code === "BracketLeft" || e.code === "Comma") {{
    stepInspectFrame(-1);
    e.preventDefault();
  }} else if (e.code === "BracketRight" || e.code === "Period") {{
    stepInspectFrame(1);
    e.preventDefault();
  }} else if (e.code === "Space") {{
    state.paused = !state.paused;
    if (!state.paused) state.forcedIdleSlot = null;
    syncPauseUI();
    e.preventDefault();
  }}
}});
window.addEventListener("keyup", (e) => {{ keys[e.code] = false; }});

document.getElementById("atkFpsSlider").oninput = (e) => {{
  state.atkFps = Number(e.target.value);
  document.getElementById("atkFpsVal").textContent = state.atkFps;
}};
document.getElementById("idleFpsSlider").oninput = (e) => {{
  state.idleFps = Number(e.target.value);
  document.getElementById("idleFpsVal").textContent = state.idleFps;
}};
document.getElementById("runFpsSlider").oninput = (e) => {{
  state.runFps = Number(e.target.value);
  document.getElementById("runFpsVal").textContent = state.runFps;
}};
document.getElementById("blinkBtn").onclick = (e) => {{
  state.blink = !state.blink;
  e.target.classList.toggle("active", state.blink);
  e.target.textContent = state.blink ? "눈깜빡임 ON" : "눈깜빡임 OFF";
}};
document.getElementById("loopSkillBtn").onclick = () => {{
  state.loopSkill = !state.loopSkill;
  syncPauseUI();
}};
document.getElementById("pauseBtn").onclick = () => {{
  state.paused = !state.paused;
  if (!state.paused) state.forcedIdleSlot = null;
  syncPauseUI();
}};
document.getElementById("prevFrameBtn").onclick = () => stepInspectFrame(-1);
document.getElementById("nextFrameBtn").onclick = () => stepInspectFrame(1);
document.getElementById("resumeFrameBtn").onclick = () => {{
  state.paused = !state.paused;
  if (!state.paused) state.forcedIdleSlot = null;
  syncPauseUI();
}};
document.getElementById("frameStrip").onclick = (e) => {{
  const rect = e.target.getBoundingClientRect();
  const relX = Math.max(0, Math.min(0.9999, (e.clientX - rect.left) / rect.width));
  const qAtk = getAttackBySlug(state.quadMode);
  const totalSlots = qAtk ? qAtk.frameCount : (state.quadMode === "idle" ? ((state.dir < 2) ? 10 : 8) : 6);
  selectInspectFrame(Math.floor(relX * totalSlots));
}};

const BG_PRESETS = [
  [[255, 255, 255], "흰색 (255,255,255)"],
  [[0, 255, 0], "크로마 그린 (0,255,0)"],
  [[255, 0, 255], "마젠타 (255,0,255)"],
  [[0, 216, 255], "시안 (0,216,255)"],
  [[128, 128, 128], "중회색 (128,128,128)"],
  [[0, 0, 0], "검정 (0,0,0)"],
];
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
  const pre = document.getElementById("rgbPresets");
  if (pre) {{
    BG_PRESETS.forEach(([rgb, title]) => {{
      const s = document.createElement("button");
      s.type = "button"; s.className = "swatch"; s.title = title;
      s.style.background = "rgb(" + rgb.join(",") + ")";
      s.onclick = () => applyRgbColor(rgb, true);
      pre.appendChild(s);
    }});
  }}
}})();

async function boot() {{
  loadBgPrefs();
  syncCanvasDPI();
  runImg = await loadImg(DATA.runSheet);
  idleImg = await loadImg(DATA.idleSheet);
  await Promise.all(DATA.attacks.map(async (sk) => {{ atkImgs[sk.slug] = await loadImg(sk.sheet); }}));
  await Promise.all(Object.keys(DATA.vfx).map(async (k) => {{ vfxImgs[k] = await loadImg(DATA.vfx[k].sheet); }}));
  await Promise.all(DATA.bosses.map(async (b) => {{ bossImgs[b.id] = await loadImg(b.src); }}));
  renderButtons();
  syncPauseUI();
  requestAnimationFrame(loop);
}}
boot();
</script>
</body>
</html>
"""
    html_path = os.path.join(ANIM_DIR, "index.html")
    with open(html_path, "w", encoding="utf-8") as f:
        f.write(html)
    kb = os.path.getsize(html_path) / 1024.0
    print(f"=== UNIFIED COMBAT SANDBOX BUILT ===\n  {html_path} ({kb:.1f} KB)")


if __name__ == "__main__":
    main()
