# -*- coding: utf-8 -*-
"""
Build 5 distinct Standing Idle Facial Expression Variants (1~5) for Proposal C
("3번 수호기사" · 35px), designed specifically to harmonize seamlessly with
the finalized 5번 Running animation face!

Outputs under:
  Character-Production/Playable12-Sephiria-Tiny/BossMatched-5Concepts/03_compact_chunky_34px/Animations/IdleExpressions/
    expr_01_gentle_34/
    expr_02_warm_smile/
    expr_03_calm_paladin/
    expr_04_sparkle_bright/
    expr_05_run_synced_34/
    Preview-GuardianC-IdleExpressions-5.png
    index.html  (< 85 KB lossless WebP live Run <-> Idle seamless transition viewer)
"""

import os
import io
import json
import base64
import subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageOps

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
OUT_DIR = os.path.join(ANIM_DIR, "IdleExpressions")

RUN_MASTER = os.path.join(ANIM_DIR, "Run", "guardian_c_run_4dir_6f_sheet.png")
BOSS_S1 = os.path.join(BOSS_ROOT, r"Stage1-Guardian-Sephiria\01_normal\Native-96px\01_normal_front_right.png")

CANVAS = 64

# Unified 4-C & Running-5 face palette (matches Run 5번 seamlessly!)
LASH_DARK  = (33, 27, 43, 255)    # #211b29 crisp dark plum
LASH_SOFT  = (58, 44, 72, 255)    # #3a2c48 soft dark plum
EYE_DEEP   = (24, 46, 112, 255)   # #182e70 deep sapphire pupil
EYE_MID    = (46, 98, 192, 255)   # #2e62c0 royal sapphire
EYE_BRIGHT = (76, 148, 242, 255)  # #4c94f2 vivid luminous sapphire
EYE_GLINT  = (236, 248, 255, 255) # #ecf8ff sparkling catchlight
SCLERA     = (250, 248, 244, 255) # #faf8f4 clean eye white
SKIN_LIGHT = (248, 222, 198, 255) # #f8dec6 clean warm skin
SKIN_SHADE = (224, 184, 158, 255) # #e0b89e soft chin/cheek shade
MOUTH_SOFT = (196, 134, 122, 255) # #c4867a gentle warm smile pixel
BLUSH      = (240, 174, 162, 255) # #f0aea2 warm rose cheek blush
HAIR_BANG  = (246, 242, 230, 255) # #f6f2e6 crisp silver bang tip
HAIR_MID   = (216, 208, 196, 255) # #d8d0c4 silver hair mid


def get_font(size=14, bold=False):
    candidates = [
        r"C:\Windows\Fonts\malgunbd.ttf" if bold else r"C:\Windows\Fonts\malgun.ttf",
        r"C:\Windows\Fonts\arialbd.ttf" if bold else r"C:\Windows\Fonts\arial.ttf",
    ]
    for p in candidates:
        if os.path.exists(p):
            try:
                return ImageFont.truetype(p, size)
            except Exception:
                pass
    return ImageFont.load_default()


def load_untouched_idle_fr_4f():
    """Load the untouched pre-eye-edit 4F Idle FR strip from commit 83fb3881 as clean base."""
    raw_bytes = subprocess.check_output([
        "git", "show",
        "83fb3881:Character-Production/Playable12-Sephiria-Tiny/BossMatched-5Concepts/03_compact_chunky_34px/Animations/Idle/guardian_c_idle_front_right_4f.png",
    ])
    strip = Image.open(io.BytesIO(raw_bytes)).convert("RGBA")
    return [strip.crop((i * CANVAS, 0, (i + 1) * CANVAS, CANVAS)) for i in range(4)]


def clean_idle_face(arr, ey):
    """Reset idle face interior (x=29..35, y=ey..ey+2) to clean warm skin."""
    for y in range(ey, ey + 2):
        for x in range(29, 36):
            arr[y, x] = SKIN_LIGHT
    for x in range(29, 36):
        arr[ey + 2, x] = SKIN_LIGHT
    arr[ey + 2, 29] = SKIN_SHADE
    arr[ey + 2, 35] = SKIN_SHADE
    # Clean silver bangs above eyes
    for x in range(30, 35):
        arr[ey - 1, x] = HAIR_BANG


def stamp_idle_expression(im, ey, expr_id, blink=False):
    arr = np.array(im.convert("RGBA"))
    clean_idle_face(arr, ey)

    if blink:
        # Clean, calm closed-eye blink customized subtly to each expression
        lash = LASH_DARK if expr_id == "e3" else LASH_SOFT
        if expr_id == "e5":
            # 3/4 right-shifted blink matching e5
            arr[ey + 1, 30] = lash
            arr[ey + 1, 31] = lash
            arr[ey + 1, 34] = lash
            arr[ey + 1, 35] = lash
            arr[ey + 2, 30] = BLUSH
            arr[ey + 2, 34] = BLUSH
        else:
            arr[ey + 1, 29] = lash
            arr[ey + 1, 30] = lash
            arr[ey + 1, 34] = lash
            arr[ey + 1, 35] = lash
            if expr_id in ("e1", "e2", "e4"):
                arr[ey + 2, 29] = BLUSH
                arr[ey + 2, 35] = BLUSH
            if expr_id == "e2":
                arr[ey + 2, 32] = MOUTH_SOFT
        return Image.fromarray(arr, "RGBA")

    if expr_id == "e1":
        # 1번: 온화한 3/4 시선 (흰자를 두 눈 모두 왼쪽(트레일링쪽)에만 배치 -> 사팔뜨기 ZERO, 달리기 5번과 시선 방향 통일!)
        arr[ey - 1, 30] = LASH_SOFT
        arr[ey - 1, 34] = LASH_SOFT
        # Left eye (x=29 sclera, x=30 sapphire) -> looking gently right!
        arr[ey,     29] = SCLERA
        arr[ey + 1, 29] = SCLERA
        arr[ey,     30] = EYE_DEEP
        arr[ey + 1, 30] = EYE_BRIGHT
        # Right eye (x=33 sclera, x=34 sapphire) -> BOTH eyes look smoothly toward right!
        arr[ey,     33] = SCLERA
        arr[ey + 1, 33] = SCLERA
        arr[ey,     34] = EYE_DEEP
        arr[ey + 1, 34] = EYE_BRIGHT
        # Gentle cheek blush + tiny warm chin
        arr[ey + 2, 29] = BLUSH
        arr[ey + 2, 35] = BLUSH

    elif expr_id == "e2":
        # 2번: 맑은 미소 (또렷한 1x2 사파이어 + 은은한 볼터치 + 1px 작은 미소 입매)
        arr[ey - 1, 30] = LASH_SOFT
        arr[ey - 1, 34] = LASH_SOFT
        # Clean expressive 1x2 sapphire eyes with bright lower iris (no outer sclera flare!)
        arr[ey,     30] = EYE_DEEP
        arr[ey + 1, 30] = EYE_BRIGHT
        arr[ey,     34] = EYE_DEEP
        arr[ey + 1, 34] = EYE_BRIGHT
        # Soft inner sparkle pixel on upper cheek/sclera corner? Keep cheeks super clean + blush!
        arr[ey + 2, 29] = BLUSH
        arr[ey + 2, 35] = BLUSH
        # Cute subtle 1px warm smile dot at center!
        arr[ey + 2, 32] = MOUTH_SOFT

    elif expr_id == "e3":
        # 3번: 차분·결연한 수호 표정 (보스전 대기 정석 · 깔끔한 4-C 다크 속눈썹 + 깊은 사파이어 시선)
        arr[ey - 1, 29] = LASH_DARK
        arr[ey - 1, 30] = LASH_DARK
        arr[ey - 1, 34] = LASH_DARK
        arr[ey - 1, 35] = LASH_DARK
        # Poised knightly eyes: deep sapphire top + cool royal sapphire bottom, clean skin (no blush)
        arr[ey,     30] = EYE_DEEP
        arr[ey + 1, 30] = EYE_MID
        arr[ey,     34] = EYE_DEEP
        arr[ey + 1, 34] = EYE_MID
        # Subtle outer corner eye-shade for noble focus
        arr[ey,     29] = SKIN_SHADE
        arr[ey,     35] = SKIN_SHADE

    elif expr_id == "e4":
        # 4번: 초롱초롱 반짝 눈 (애니 치비 하이라이트 + 볼터치 · 생기발랄)
        arr[ey - 1, 29] = LASH_SOFT
        arr[ey - 1, 30] = LASH_SOFT
        arr[ey - 1, 34] = LASH_SOFT
        arr[ey - 1, 35] = LASH_SOFT
        # Left eye 2x2 sparkling anime eye (glint top-left, deep pupil top-right, bright azure bottom)
        arr[ey,     29] = EYE_GLINT
        arr[ey,     30] = EYE_DEEP
        arr[ey + 1, 29] = EYE_BRIGHT
        arr[ey + 1, 30] = EYE_MID
        # Right eye 2x2 sparkling anime eye
        arr[ey,     34] = EYE_GLINT
        arr[ey,     35] = EYE_DEEP
        arr[ey + 1, 34] = EYE_BRIGHT
        arr[ey + 1, 35] = EYE_MID
        # Soft warm rose blush under cheeks
        arr[ey + 2, 29] = BLUSH
        arr[ey + 2, 35] = BLUSH

    elif expr_id == "e5":
        # 5번: 달리기 5번 100% 직결 3/4 우측 응시 (멈출 때 얼굴 시선·분위기 위화감 ZERO!)
        # Shift gaze 1px right (eyes at x=31 and x=35) matching Run 5번's exact 3/4 ratio!
        arr[ey - 1, 31] = LASH_SOFT
        arr[ey - 1, 34] = LASH_SOFT
        # Left eye (x=30 sclera + x=31 vivid sapphire)
        arr[ey,     30] = SCLERA
        arr[ey + 1, 30] = SCLERA
        arr[ey,     31] = EYE_DEEP
        arr[ey + 1, 31] = EYE_BRIGHT
        # Right eye (x=34 vivid sapphire + x=35 subtle top sclera glint — exact Run 5번 formula!)
        arr[ey,     34] = EYE_DEEP
        arr[ey + 1, 34] = EYE_BRIGHT
        arr[ey,     35] = SCLERA
        # Matching warm rose cheek blush right below
        arr[ey + 2, 30] = BLUSH
        arr[ey + 2, 34] = BLUSH

    return Image.fromarray(arr, "RGBA")


def make_strip(frames):
    s = Image.new("RGBA", (CANVAS * len(frames), CANVAS), (0, 0, 0, 0))
    for i, im in enumerate(frames):
        s.paste(im, (i * CANVAS, 0))
    return s


def img_to_webp_b64(im):
    buf = io.BytesIO()
    im.save(buf, format="WEBP", lossless=True, quality=100, method=6)
    return "data:image/webp;base64," + base64.b64encode(buf.getvalue()).decode("ascii")


def build_comparison_sheet(variants, run_f0_ref):
    """
    5 rows x [Face 8x Zoom (Idle) | Run 5번 기준 얼굴 8x | Idle F0 (4x) | Idle F3 Blink (4x) | Run F0 (4x)]
    """
    pad = 16
    left_w = 290
    box = 160
    gap = 10
    header_h = 86
    row_h = 176
    W = pad * 2 + left_w + 5 * box + 4 * gap
    H = header_h + len(variants) * row_h + pad

    sheet = Image.new("RGBA", (W, H), (20, 18, 26, 255))
    dr = ImageDraw.Draw(sheet)
    f_title = get_font(22, bold=True)
    f_sub = get_font(13, bold=False)
    f_nm = get_font(15, bold=True)
    f_sm = get_font(12, bold=False)

    dr.text((pad, 14), "ASTELLA — 3번 수호기사 (35px) 달리기 5번 연동 대기(Idle) 표정 5종 시안", fill=(246, 238, 217, 255), font=f_title)
    dr.text((pad, 46), "확정된 달리기(5번 눈) 얼굴과 1:1 나란히 비교해, 달리다 멈췄을 때 가장 자연스러운 대기 표정을 고르세요 (8× 얼굴 / 4× 전신)", fill=(182, 176, 198, 255), font=f_sub)

    headers = ["대기 얼굴 8× 확대", "[비교] 달리기 5번 얼굴 8×", "대기 Idle F0 (4×)", "대기 깜빡임 F3 (4×)", "달리기 F0 연결 (4×)"]
    for ci, ch in enumerate(headers):
        cx = pad + left_w + ci * (box + gap)
        col = (120, 224, 184, 255) if ci in (1, 4) else (230, 198, 120, 255)
        dr.text((cx + 6, header_h - 20), ch, fill=col, font=f_sm)

    run_face_8x = run_f0_ref.crop((25, 25, 45, 45)).resize((box, box), Image.Resampling.NEAREST)
    run_body_4x = run_f0_ref.crop((12, 22, 52, 62)).resize((box, box), Image.Resampling.NEAREST)

    for idx, v in enumerate(variants):
        ry = header_h + idx * row_h
        dr.rounded_rectangle([pad, ry, W - pad, ry + row_h - 10], radius=10, fill=(31, 29, 40, 255), outline=(68, 62, 86, 255))
        ix = pad + 12
        dr.rounded_rectangle([ix, ry + 12, ix + 64, ry + 36], radius=6, fill=v["accent"])
        dr.text((ix + 11, ry + 15), v["code"], fill=(20, 18, 26, 255), font=f_nm)
        dr.text((ix, ry + 44), v["title"], fill=(246, 238, 217, 255), font=f_nm)
        dr.text((ix, ry + 68), v["spec"], fill=(230, 198, 120, 255), font=f_sm)
        for li, line in enumerate(v["desc"]):
            dr.text((ix, ry + 94 + li * 19), line, fill=(206, 202, 220, 255), font=f_sm)

        # Col 0: Idle face 8x (crop 20x20 centered on idle head x=22..42, y=25..45)
        cells = [
            (v["idle_4f"][0].crop((22, 25, 42, 45)).resize((box, box), Image.Resampling.NEAREST), False),
            (run_face_8x, True),
            (v["idle_4f"][0].crop((12, 22, 52, 62)).resize((box, box), Image.Resampling.NEAREST), False),
            (v["idle_4f"][3].crop((12, 22, 52, 62)).resize((box, box), Image.Resampling.NEAREST), False),
            (run_body_4x, True),
        ]
        for ci, (cim, is_run_ref) in enumerate(cells):
            bx = pad + left_w + ci * (box + gap)
            by = ry + 3
            bg = (34, 46, 48, 255) if is_run_ref else (40, 38, 50, 255)
            oc = (82, 152, 134, 255) if is_run_ref else (68, 62, 86, 255)
            dr.rounded_rectangle([bx, by, bx + box, by + box], radius=6, fill=bg, outline=oc)
            if ci >= 2:
                dr.line([(bx + 10, by + 152), (bx + box - 10, by + 152)], fill=(80, 74, 102, 255))
            sheet.alpha_composite(cim, (bx, by))

    out_path = os.path.join(OUT_DIR, "Preview-GuardianC-IdleExpressions-5.png")
    sheet.save(out_path, "PNG")
    return out_path


def build_html_viewer(variants, run_master, boss_s1):
    # Only pack FR & FL rows (384x128) of Run master to keep HTML super tiny!
    run_front2 = run_master.crop((0, 0, CANVAS * 6, CANVAS * 2))
    v_data = []
    for v in variants:
        idle_2dir = Image.new("RGBA", (CANVAS * 4, CANVAS * 2), (0, 0, 0, 0))
        for fi in range(4):
            idle_2dir.paste(v["idle_4f"][fi], (fi * CANVAS, 0))
            idle_2dir.paste(ImageOps.mirror(v["idle_4f"][fi]), (fi * CANVAS, CANVAS))
        v_data.append({
            "id": v["id"],
            "code": v["code"],
            "title": v["title"],
            "spec": v["spec"],
            "desc": " ".join(v["desc"]),
            "idleSrc": img_to_webp_b64(idle_2dir),
        })

    bb = boss_s1.getbbox()
    payload = {
        "variants": v_data,
        "runSrc": img_to_webp_b64(run_front2),
        "boss": {
            "w": boss_s1.width,
            "h": boss_s1.height,
            "footY": bb[3] if bb else boss_s1.height,
            "src": img_to_webp_b64(boss_s1),
        },
    }
    data_json = json.dumps(payload, ensure_ascii=False)

    html = f"""<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>Astella — 3번 수호기사 대기(Idle) 표정 5종 & 달리기↔대기 전환 뷰어</title>
<style>
  :root {{
    --bg: #14131b; --panel: #1e1c28; --panel2: #272434;
    --border: #3c374e; --gold: #e6be58; --ivory: #f6eed9; --muted: #a6a0bc;
  }}
  * {{ box-sizing: border-box; }}
  body {{
    margin: 0; padding: 18px;
    background: var(--bg); color: var(--ivory);
    font-family: "Malgun Gothic", "Segoe UI", sans-serif;
  }}
  .wrap {{ max-width: 1120px; margin: 0 auto; }}
  h1 {{ margin: 0 0 6px; font-size: 20px; }}
  .sub {{ margin: 0 0 14px; font-size: 13px; color: var(--muted); }}
  .card {{
    background: var(--panel); border: 1px solid var(--border);
    border-radius: 10px; padding: 12px; margin-bottom: 14px;
  }}
  .controls {{ display: flex; flex-wrap: wrap; gap: 8px; align-items: center; margin-bottom: 10px; }}
  .btn {{
    background: var(--panel2); color: var(--ivory); border: 1px solid var(--border);
    border-radius: 6px; padding: 5px 10px; font-size: 12px; cursor: pointer;
  }}
  .btn.active {{ border-color: var(--gold); color: var(--gold); background: #312c42; }}
  .grid5 {{ display: grid; grid-template-columns: repeat(5, 1fr); gap: 10px; }}
  @media (max-width: 900px) {{ .grid5 {{ grid-template-columns: repeat(2, 1fr); }} }}
  .vcard {{
    background: var(--panel2); border: 2px solid var(--border); border-radius: 8px;
    padding: 8px; text-align: center; cursor: pointer;
  }}
  .vcard.active {{ border-color: var(--gold); background: #302b40; }}
  .vcard .tag {{ display: inline-block; font-size: 11px; font-weight: 700; padding: 1px 7px; border-radius: 99px; background: var(--gold); color: #191620; margin-bottom: 4px; }}
  .vcard .ttl {{ font-size: 13px; font-weight: 700; margin-bottom: 2px; }}
  .vcard .sp {{ font-size: 11px; color: var(--muted); margin-bottom: 6px; }}
  canvas {{ image-rendering: pixelated; display: block; margin: 0 auto; max-width: 100%; height: auto; }}
  .stage {{ border: 1px solid var(--border); border-radius: 8px; overflow: hidden; background: #181622; }}
  .info {{ margin-top: 8px; font-size: 12px; color: #d6d0e8; }}
  .kbd {{
    display: inline-block; padding: 1px 6px; border-radius: 4px;
    background: #312d42; border: 1px solid #524b6b; font-size: 11px; color: var(--gold);
  }}
</style>
</head>
<body>
<div class="wrap">
  <h1>Astella — 3번 수호기사 대기(Idle) 표정 5종 & 달리기↔대기 연결 테스트</h1>
  <p class="sub">상단에서 5가지 대기 표정(호흡+깜빡임)을 동시 비교하고, 하단 아레나에서 <strong>달리기 → 멈춤 전환</strong>을 자동 반복 또는 <span class="kbd">A</span><span class="kbd">D</span>/<span class="kbd">←</span><span class="kbd">→</span> 키로 직접 테스트하세요.</p>

  <div class="card">
    <div class="controls">
      <button class="btn active" id="modeAuto">자동 테스트 (달리기 ↔ 멈춤 반복)</button>
      <button class="btn" id="modeIdle">대기만 보기</button>
      <button class="btn" id="modeKey">키보드 직접 조작 (A/D)</button>
      <button class="btn" id="flipBtn">방향: FR 정면-우 →</button>
      <button class="btn active" data-z="4">4x 전신</button>
      <button class="btn" data-z="6">6x 얼굴</button>
    </div>
    <div class="grid5" id="grid5"></div>
  </div>

  <div class="card">
    <div class="stage">
      <canvas id="arena" width="900" height="270"></canvas>
    </div>
    <div class="info" id="infoBar"></div>
  </div>
</div>

<script>
const DATA = {data_json};
const state = {{
  sel: 0,
  mode: "auto",   // auto | idle | key
  flip: 0,
  cardZoom: 4,
  t: 0,
  runFrame: 0,
  idleFrame: 0,
  px: 88,
  scroll: 0,
  moving: false,
}};
const keys = {{}};
const idleImgs = {{}};
let runImg = null, bossImg = null;
let lastTs = 0, runAcc = 0, idleAcc = 0;

function loadImg(src) {{
  return new Promise((res) => {{
    const im = new Image();
    im.onload = () => res(im);
    im.src = src;
  }});
}}

function buildCards() {{
  const g = document.getElementById("grid5");
  g.innerHTML = "";
  DATA.variants.forEach((v, i) => {{
    const div = document.createElement("div");
    div.className = "vcard" + (i === state.sel ? " active" : "");
    div.innerHTML =
      '<div class="tag">' + v.code + '</div>' +
      '<div class="ttl">' + v.title + '</div>' +
      '<div class="sp">' + v.spec + '</div>' +
      '<canvas id="vc_' + i + '" width="168" height="168"></canvas>';
    div.onclick = () => {{ state.sel = i; buildCards(); render(); }};
    g.appendChild(div);
  }});
}}

function drawStone(ctx, w, h, z) {{
  const wallH = Math.floor(h * 0.28 / z) * z;
  ctx.fillStyle = "#1c1a26";
  ctx.fillRect(0, 0, w, wallH);
  ctx.fillStyle = "#3a3546";
  ctx.fillRect(0, wallH - 2 * z, w, 2 * z);
  const ts = 16 * z;
  const scrollDots = Math.round(state.scroll);
  const sx = (((scrollDots * z) % ts) + ts) % ts;
  for (let gy = 0, y = wallH; y < h; gy++, y += ts) {{
    const xOff = ((gy % 2) ? (ts / 2) : 0) + sx;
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

function update(dt) {{
  state.t += dt;
  // Idle 4F gentle rhythm (F0 long, F1 exhale, F2 long, F3 quick blink!)
  idleAcc += dt;
  const idleDur = [0.65, 0.45, 0.70, 0.14][state.idleFrame];
  if (idleAcc >= idleDur) {{
    idleAcc = 0;
    state.idleFrame = (state.idleFrame + 1) % 4;
  }}

  if (state.mode === "auto") {{
    // 1.5s sprint -> 1.8s idle pause repeat!
    const cyc = state.t % 3.3;
    state.moving = cyc < 1.5;
    if (state.moving) {{
      state.scroll += (state.flip ? -1 : 1) * 64 * dt;
    }}
  }} else if (state.mode === "idle") {{
    state.moving = false;
  }} else {{
    let vx = 0;
    if (keys["KeyA"] || keys["ArrowLeft"]) vx -= 1;
    if (keys["KeyD"] || keys["ArrowRight"]) vx += 1;
    state.moving = (vx !== 0);
    if (vx !== 0) {{
      state.flip = (vx < 0) ? 1 : 0;
      state.px = Math.max(24, Math.min(170, state.px + vx * 68 * dt));
    }}
  }}

  if (state.moving) {{
    runAcc += dt * 11;
    if (runAcc >= 1) {{
      state.runFrame = (state.runFrame + Math.floor(runAcc)) % 6;
      runAcc %= 1;
    }}
  }}
}}

function render() {{
  DATA.variants.forEach((v, i) => {{
    const c = document.getElementById("vc_" + i);
    if (!c) return;
    const ctx = c.getContext("2d");
    ctx.imageSmoothingEnabled = false;
    ctx.fillStyle = "#242131";
    ctx.fillRect(0, 0, c.width, c.height);
    const im = idleImgs[v.id];
    if (!im) return;
    const f = state.idleFrame;
    if (state.cardZoom === 6) {{
      const sx = f * 64 + (state.flip ? 22 : 20);
      const sy = state.flip * 64 + 22;
      ctx.drawImage(im, sx, sy, 22, 22, 18, 18, 132, 132);
    }} else {{
      ctx.strokeStyle = "#524a6a";
      ctx.beginPath(); ctx.moveTo(16, 152); ctx.lineTo(152, 152); ctx.stroke();
      ctx.drawImage(im, f * 64 + 12, state.flip * 64 + 22, 40, 40, 4, 0, 160, 160);
    }}
  }});

  // Bottom Arena Run <-> Idle Transition Preview (3x)
  const ac = document.getElementById("arena");
  const actx = ac.getContext("2d");
  actx.imageSmoothingEnabled = false;
  const z = 3;
  drawStone(actx, ac.width, ac.height, z);
  const gy = 234;
  const selV = DATA.variants[state.sel];

  if (bossImg) {{
    const bx = 610;
    actx.save();
    actx.translate(bx + (DATA.boss.w * z) / 2, gy - DATA.boss.footY * z);
    actx.scale(-1, 1);
    actx.drawImage(bossImg, 0, 0, DATA.boss.w, DATA.boss.h, 0, 0, DATA.boss.w * z, DATA.boss.h * z);
    actx.restore();
  }}

  const hpx = (state.mode === "key") ? Math.round(state.px) : 96;
  actx.fillStyle = "rgba(10,8,16,0.45)";
  actx.beginPath(); actx.ellipse(hpx * z, gy, 28, 9, 0, 0, Math.PI * 2); actx.fill();
  if (state.moving && runImg) {{
    actx.drawImage(runImg, state.runFrame * 64, state.flip * 64, 64, 64, (hpx - 32) * z, gy - 60 * z, 64 * z, 64 * z);
  }} else if (idleImgs[selV.id]) {{
    actx.drawImage(idleImgs[selV.id], state.idleFrame * 64, state.flip * 64, 64, 64, (hpx - 32) * z, gy - 60 * z, 64 * z, 64 * z);
  }}

  actx.fillStyle = "rgba(18,16,24,0.80)";
  actx.fillRect(10, 10, 470, 26);
  actx.fillStyle = state.moving ? "#7be0c0" : "#e6be58";
  actx.font = "12px 'Malgun Gothic', sans-serif";
  actx.fillText(
    (state.moving ? "[달리기 5번]" : "[대기 " + selV.code + " · " + selV.title + "]") + "   |   3번 수호기사 vs S1 노멀 보스 [3x]",
    18, 27
  );

  document.getElementById("infoBar").innerHTML =
    "<strong>" + selV.code + " · " + selV.title + "</strong> (" + selV.spec + ") — " + selV.desc;
}}

function loop(ts) {{
  if (!lastTs) lastTs = ts;
  const dt = Math.min(0.05, (ts - lastTs) / 1000);
  lastTs = ts;
  update(dt);
  render();
  requestAnimationFrame(loop);
}}

function setMode(m) {{
  state.mode = m;
  ["modeAuto", "modeIdle", "modeKey"].forEach((id) => document.getElementById(id).classList.remove("active"));
  document.getElementById(m === "auto" ? "modeAuto" : (m === "idle" ? "modeIdle" : "modeKey")).classList.add("active");
}}
document.getElementById("modeAuto").onclick = () => setMode("auto");
document.getElementById("modeIdle").onclick = () => setMode("idle");
document.getElementById("modeKey").onclick = () => setMode("key");
document.getElementById("flipBtn").onclick = (e) => {{
  state.flip = state.flip ? 0 : 1;
  e.target.textContent = state.flip ? "방향: ← FL 정면-좌" : "방향: FR 정면-우 →";
}};
document.querySelectorAll("[data-z]").forEach((b) => {{
  b.onclick = () => {{
    state.cardZoom = Number(b.dataset.z);
    document.querySelectorAll("[data-z]").forEach((x) => x.classList.remove("active"));
    b.classList.add("active");
  }};
}});
window.addEventListener("keydown", (e) => {{
  if (["KeyA","KeyD","ArrowLeft","ArrowRight"].includes(e.code)) {{
    keys[e.code] = true;
    setMode("key");
    e.preventDefault();
  }}
}});
window.addEventListener("keyup", (e) => {{ keys[e.code] = false; }});

async function boot() {{
  bossImg = await loadImg(DATA.boss.src);
  runImg = await loadImg(DATA.runSrc);
  await Promise.all(DATA.variants.map(async (v) => {{
    idleImgs[v.id] = await loadImg(v.idleSrc);
  }}));
  buildCards();
  requestAnimationFrame(loop);
}}
boot();
</script>
</body>
</html>
"""
    html_path = os.path.join(OUT_DIR, "index.html")
    with open(html_path, "w", encoding="utf-8") as f:
        f.write(html)
    return html_path


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    base_idle_4f = load_untouched_idle_fr_4f()
    run_master = Image.open(RUN_MASTER).convert("RGBA")
    run_f0_ref = run_master.crop((0, 0, CANVAS, CANVAS))
    boss_s1 = Image.open(BOSS_S1).convert("RGBA")

    idle_eye_ys = [34, 35, 34, 34]

    specs = [
        dict(
            id="e1", folder="expr_01_gentle_34", code="1번",
            title="온화한 3/4 시선 (5번 보정)",
            spec="양눈 좌측 흰자 통일 · 볼터치",
            accent=(230, 190, 88, 255),
            desc=["두 눈 모두 좌측에만 흰자를 배치해", "어색한 벌어진 눈을 없애고 달리기 5번과", "시선 방향·분위기를 자연스럽게 맞췄습니다."],
        ),
        dict(
            id="e2", folder="expr_02_warm_smile", code="2번",
            title="맑은 미소 (1×2 사파이어+입매)",
            spec="깔끔 1×2 사파이어 · 볼터치 · 미소점",
            accent=(114, 186, 246, 255),
            desc=["흰자를 빼고 또렷한 1×2 사파이어 눈과", "은은한 볼터치·작은 미소 점을 더해", "대기 시 가장 안정적이고 사랑스러운 인상."],
        ),
        dict(
            id="e3", folder="expr_03_calm_paladin", code="3번",
            title="차분·결연한 기사 (보스전 정석)",
            spec="다크 속눈썹 · 딥 사파이어 · 무볼터치",
            accent=(146, 216, 154, 255),
            desc=["4-C 보스 앞에 선 성기사다운 차분함.", "볼터치·흰자를 절제하고 선명한 속눈썹과", "깊은 푸른 눈매로 예전 원본의 장점을 계승."],
        ),
        dict(
            id="e4", folder="expr_04_sparkle_bright", code="4번",
            title="초롱초롱 반짝 눈 (2×2 애니 치비)",
            spec="2×2 하이라이트 · 볼터치 · 생기발랄",
            accent=(214, 146, 176, 255),
            desc=["좌상단 흰 하이라이트가 빛나는 큰 눈.", "달리기 5번의 밝고 화사한 피부·눈톤과", "가장 생동감 있게 이어지는 애니풍 표정."],
        ),
        dict(
            id="e5", folder="expr_05_run_synced_34", code="5번",
            title="달리기 5번 100% 직결 (3/4 응시)",
            spec="우측 1px 시선 이동 · 달리기 얼굴 직결",
            accent=(244, 176, 152, 255),
            desc=["달리기 5번의 3/4 우측 시선·눈 공식을", "대기 얼굴에 그대로 이식해, 달리다 멈춰도", "얼굴 전환 위화감이 전혀 없습니다."],
        ),
    ]

    variants = []
    for sp in specs:
        vdir = os.path.join(OUT_DIR, sp["folder"])
        os.makedirs(vdir, exist_ok=True)
        frames = [
            stamp_idle_expression(base_idle_4f[fi], idle_eye_ys[fi], sp["id"], blink=(fi == 3))
            for fi in range(4)
        ]
        frames[0].save(os.path.join(vdir, f"guardian_c_{sp['id']}_idle_fr.png"), "PNG")
        make_strip(frames).save(os.path.join(vdir, f"guardian_c_{sp['id']}_idle_fr_4f.png"), "PNG")
        variants.append({**sp, "idle_4f": frames})

    sheet_path = build_comparison_sheet(variants, run_f0_ref)
    html_path = build_html_viewer(variants, run_master, boss_s1)
    kb = os.path.getsize(html_path) / 1024.0

    print("=== BUILD COMPLETE ===")
    print(f"  Preview Sheet: {sheet_path}")
    print(f"  Live Viewer:   {html_path} ({kb:.1f} KB)")


if __name__ == "__main__":
    main()
