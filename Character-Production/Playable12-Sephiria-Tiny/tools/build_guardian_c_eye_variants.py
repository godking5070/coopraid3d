# -*- coding: utf-8 -*-
"""
Build 5 distinct, pixel-locked Eye Style Variants (1~5) for Proposal C ("3번 수호기사" · 35px)
applied cleanly across both Standing Idle and 6-Frame Running (FR & FL).

Outputs under:
  Character-Production/Playable12-Sephiria-Tiny/BossMatched-5Concepts/03_compact_chunky_34px/Animations/EyeVariants/
    variant_01_slim_classic/   (6F FR/FL run strip + idle)
    variant_02_sparkle_chibi/
    variant_03_persp_34/
    variant_04_knight_focus/
    variant_05_soft_blush/
    Preview-GuardianC-EyeVariants-5.png
    index.html  (< 90 KB lossless WebP live side-by-side animated comparison viewer)
"""

import os
import io
import json
import base64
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
RUN_FR_DIR = os.path.join(ANIM_DIR, "Run", "front_right")
OUT_DIR = os.path.join(ANIM_DIR, "EyeVariants")

STANDING_FR = os.path.join(PROP_C_DIR, "guardian_c_front_right.png")
BOSS_S1 = os.path.join(BOSS_ROOT, r"Stage1-Guardian-Sephiria\01_normal\Native-96px\01_normal_front_right.png")

CANVAS = 64
FOOT_Y = 60

# Shared crisp face colors
LASH_DARK  = (33, 27, 43, 255)    # #211b29 4-C dark plum
LASH_SOFT  = (58, 44, 72, 255)    # #3a2c48 softer dark plum-indigo
EYE_DEEP   = (24, 46, 112, 255)   # #182e70 deep sapphire pupil
EYE_MID    = (48, 102, 198, 255)  # #3066c6 royal sapphire
EYE_BRIGHT = (76, 148, 242, 255)  # #4c94f2 vivid luminous sapphire
EYE_GLINT  = (236, 248, 255, 255) # #ecf8ff sparkling catchlight
SCLERA     = (250, 248, 244, 255) # #faf8f4 clean eye white
SKIN_LIGHT = (248, 222, 198, 255) # #f8dec6 clean warm skin
SKIN_SHADE = (224, 184, 158, 255) # #e0b89e soft cheek/chin shade
BLUSH      = (240, 174, 162, 255) # #f0aea2 gentle warm rose blush
HAIR_BANG  = (246, 242, 230, 255) # #f6f2e6 crisp silver bang tip
HAIR_SHD   = (198, 190, 180, 255) # #c6beb4 silver bang shade

# Exact vertical eye-top Y for each of the 6 FR run frames (tracks NB3 head bounce)
RUN_EYE_YS = [35, 36, 33, 34, 36, 34]
IDLE_EYE_Y = 34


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


def prep_clean_face(arr, ey, is_idle=False):
    """Clear face zone to crisp warm skin before stamping each eye style."""
    if is_idle:
        # Standing Idle face spans x=31..37, y=34..37 (front-ish 3/4)
        for y in range(ey, ey + 2):
            for x in range(31, 38):
                arr[y, x] = SKIN_LIGHT
        for x in range(32, 37):
            arr[ey + 2, x] = SKIN_LIGHT
        arr[ey + 2, 32] = SKIN_SHADE
        arr[ey + 2, 36] = SKIN_SHADE
        return 32  # left_eye base x
    else:
        # Running FR face spans x=32..38, y=ey..ey+2 (looking 3/4 right, jaw outline x=39)
        for y in range(ey, ey + 2):
            for x in range(32, 39):
                arr[y, x] = SKIN_LIGHT
        for x in range(33, 38):
            arr[ey + 2, x] = SKIN_LIGHT
        arr[ey + 2, 33] = SKIN_SHADE
        arr[ey + 2, 37] = SKIN_SHADE
        arr[ey,     39] = LASH_DARK
        arr[ey + 1, 39] = LASH_DARK
        arr[ey + 2, 38] = LASH_DARK
        return 33  # left_eye base x


def apply_eye_variant(im, ey, variant_id, is_idle=False):
    arr = np.array(im.convert("RGBA"))
    bx = prep_clean_face(arr, ey, is_idle=is_idle)
    # Run FR: face x=32..38 (bx=33 -> eyes around 33..34 and 37..38)
    # Idle FR: face x=31..37 (bx=32 -> eyes around 32..33 and 36..37)

    if variant_id == "v1":
        # 1번: 슬림 클래식 사파이어 (1x2 세로형 · 정석 16-bit RPG)
        lx, rx = bx + 1, bx + 4  # Run: 34, 37 | Idle: 33, 36
        arr[ey - 1, lx] = LASH_DARK
        arr[ey - 1, lx + 1] = HAIR_BANG
        arr[ey - 1, lx + 2] = HAIR_BANG
        arr[ey - 1, rx] = LASH_DARK
        arr[ey,     lx] = EYE_DEEP
        arr[ey + 1, lx] = EYE_BRIGHT
        arr[ey,     rx] = EYE_DEEP
        arr[ey + 1, rx] = EYE_BRIGHT

    elif variant_id == "v2":
        # 2번: 반짝이는 치비 투톤 (2x2 라운드 하이라이트형 · 메이플/애니풍)
        lx, rx = bx, bx + 4      # Run: 33..34 & 37..38 | Idle: 32..33 & 36..37
        # Curved dark upper lash
        arr[ey - 1, lx]     = LASH_DARK
        arr[ey - 1, lx + 1] = LASH_DARK
        arr[ey - 1, lx + 2] = HAIR_BANG
        arr[ey - 1, lx + 3] = HAIR_BANG
        arr[ey - 1, rx]     = LASH_DARK
        if rx + 1 < (39 if not is_idle else 38):
            arr[ey - 1, rx + 1] = LASH_DARK
        # Left eye 2x2: top-left glint + top-right deep pupil, bottom vivid sapphire
        arr[ey,     lx]     = EYE_GLINT
        arr[ey,     lx + 1] = EYE_DEEP
        arr[ey + 1, lx]     = EYE_BRIGHT
        arr[ey + 1, lx + 1] = EYE_MID
        # Right eye 2x2 (fits cleanly inside x=37..38 on Run, x=36..37 on Idle!)
        arr[ey,     rx]     = EYE_GLINT
        arr[ey,     rx + 1] = EYE_DEEP
        arr[ey + 1, rx]     = EYE_BRIGHT
        arr[ey + 1, rx + 1] = EYE_MID

    elif variant_id == "v3":
        # 3번: 또렷한 3/4 원근 아이 (앞눈 2x2 하이라이트 + 먼눈 1x2 원근 축소)
        lx, rx = bx, bx + 4      # Run: left 33..34 (2x2), nose 35..36, right 37 (1x2), cheek 38!
        arr[ey - 1, lx]     = LASH_DARK
        arr[ey - 1, lx + 1] = LASH_DARK
        arr[ey - 1, lx + 2] = HAIR_BANG
        arr[ey - 1, lx + 3] = HAIR_BANG
        arr[ey - 1, rx]     = LASH_DARK
        # Near eye (2x2 with sparkling catchlight!)
        arr[ey,     lx]     = EYE_DEEP
        arr[ey,     lx + 1] = EYE_GLINT
        arr[ey + 1, lx]     = EYE_MID
        arr[ey + 1, lx + 1] = EYE_BRIGHT
        # Far eye (1x2 foreshortened in crisp 3/4 perspective!)
        arr[ey,     rx]     = EYE_DEEP
        arr[ey + 1, rx]     = EYE_BRIGHT

    elif variant_id == "v4":
        # 4번: 결연한 기사 눈매 (진한 일자 속눈썹 + 샤프한 전사 시선 · 4-C 보스 직결)
        lx, rx = bx, bx + 4      # Run: 33..34 & 37..38
        # Strong determined knight brow/upper lid
        arr[ey - 1, lx]     = LASH_DARK
        arr[ey - 1, lx + 1] = LASH_DARK
        arr[ey - 1, lx + 2] = HAIR_SHD
        arr[ey - 1, lx + 3] = HAIR_BANG
        arr[ey - 1, rx]     = LASH_DARK
        arr[ey - 1, rx + 1] = LASH_DARK
        # Focused almond-sharp eyes: dark upper lid line + piercing sapphire lower gaze
        arr[ey,     lx]     = LASH_DARK
        arr[ey,     lx + 1] = EYE_DEEP
        arr[ey + 1, lx]     = EYE_MID
        arr[ey + 1, lx + 1] = EYE_BRIGHT
        arr[ey,     rx]     = EYE_DEEP
        arr[ey,     rx + 1] = LASH_DARK
        arr[ey + 1, rx]     = EYE_BRIGHT
        arr[ey + 1, rx + 1] = SKIN_SHADE

    elif variant_id == "v5":
        # 5번: 흰자+볼터치 소프트 치비 (따뜻하고 아기자기한 레트로 도트 감성)
        lx, rx = bx, bx + 4      # Run: 33..34 & 37..38
        # Softer dark-plum lash (less harsh than black)
        arr[ey - 1, lx + 1] = LASH_SOFT
        arr[ey - 1, lx + 2] = HAIR_BANG
        arr[ey - 1, lx + 3] = HAIR_BANG
        arr[ey - 1, rx]     = LASH_SOFT
        # Left eye: outer sclera white (x=lx) + vivid sapphire iris (x=lx+1)
        arr[ey,     lx]     = SCLERA
        arr[ey + 1, lx]     = SCLERA
        arr[ey,     lx + 1] = EYE_DEEP
        arr[ey + 1, lx + 1] = EYE_BRIGHT
        # Right eye: vivid sapphire iris (x=rx) + tiny sclera glint (x=rx+1 top)
        arr[ey,     rx]     = EYE_DEEP
        arr[ey + 1, rx]     = EYE_BRIGHT
        if rx + 1 < (39 if not is_idle else 38):
            arr[ey, rx + 1] = SCLERA
        # Subtle warm rose cheek blush right under eyes!
        arr[ey + 2, lx]     = BLUSH
        arr[ey + 2, rx]     = BLUSH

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


def build_comparison_sheet(variants):
    """
    5 rows x [Face 8x Zoom | Idle 4x | Run F0 4x | Run F2 Air 4x | Run F4 Down 4x]
    """
    pad = 16
    left_w = 275
    face_sz = 160  # 20x20 face crop * 8 = 160x160
    body_w, body_h = 160, 160  # 40x40 body crop * 4 = 160x160
    gap = 10
    header_h = 84
    row_h = 176
    W = pad * 2 + left_w + face_sz + 4 * body_w + 4 * gap
    H = header_h + len(variants) * row_h + pad

    sheet = Image.new("RGBA", (W, H), (20, 18, 26, 255))
    dr = ImageDraw.Draw(sheet)
    f_title = get_font(22, bold=True)
    f_sub = get_font(13, bold=False)
    f_nm = get_font(15, bold=True)
    f_sm = get_font(12, bold=False)

    dr.text((pad, 14), "ASTELLA — 3번 수호기사 (35px) 눈 모양 5가지 시안 비교", fill=(246, 238, 217, 255), font=f_title)
    dr.text((pad, 46), "얼굴 8× 초근접 확대 + 정지(Idle) + 달리기 핵심 프레임(Contact / Air / Down) 4× NEAREST 동시 비교", fill=(182, 176, 198, 255), font=f_sub)

    col_headers = ["얼굴 8× 확대 (Run F0)", "정지 Idle (4×)", "달리기 F0 Contact (4×)", "달리기 F2 Air (4×)", "달리기 F4 Down (4×)"]
    for ci, ch in enumerate(col_headers):
        cx = pad + left_w + ci * (160 + gap)
        dr.text((cx + 8, header_h - 20), ch, fill=(230, 198, 120, 255), font=f_sm)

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

        # Col 0: 8x face close-up on Run F0 (crop 20x20 centered around head x=25..45, y=25..45)
        fx = pad + left_w
        fy = ry + 3
        dr.rounded_rectangle([fx, fy, fx + face_sz, fy + face_sz], radius=6, fill=(44, 41, 54, 255), outline=(88, 80, 112, 255))
        face_crop = v["run_fr"][0].crop((25, 25, 45, 45)).resize((face_sz, face_sz), Image.Resampling.NEAREST)
        sheet.alpha_composite(face_crop, (fx, fy))

        # Cols 1..4: 4x full body (crop 40x40 x=12..52, y=22..62)
        samples = [v["idle_fr"], v["run_fr"][0], v["run_fr"][2], v["run_fr"][4]]
        for si, sim in enumerate(samples):
            bx = pad + left_w + (si + 1) * (160 + gap)
            by = ry + 3
            dr.rounded_rectangle([bx, by, bx + body_w, by + body_h], radius=6, fill=(40, 38, 50, 255), outline=(66, 60, 84, 255))
            # Ground line at y=60 -> (60-22)*4 = 152
            dr.line([(bx + 10, by + 152), (bx + body_w - 10, by + 152)], fill=(80, 74, 102, 255))
            bcrop = sim.crop((12, 22, 52, 62)).resize((body_w, body_h), Image.Resampling.NEAREST)
            sheet.alpha_composite(bcrop, (bx, by))

    out_path = os.path.join(OUT_DIR, "Preview-GuardianC-EyeVariants-5.png")
    sheet.save(out_path, "PNG")
    return out_path


def build_html_viewer(variants, boss_s1):
    v_data = []
    for v in variants:
        # 2-row strip: row 0 = 6F Run FR, row 1 = 6F Run FL (384x128), plus Idle FR (64x64)
        strip = Image.new("RGBA", (CANVAS * 6, CANVAS * 2), (0, 0, 0, 0))
        for fi in range(6):
            strip.paste(v["run_fr"][fi], (fi * CANVAS, 0))
            strip.paste(v["run_fl"][fi], (fi * CANVAS, CANVAS))
        v_data.append({
            "id": v["id"],
            "code": v["code"],
            "title": v["title"],
            "spec": v["spec"],
            "desc": " ".join(v["desc"]),
            "runSrc": img_to_webp_b64(strip),
            "idleSrc": img_to_webp_b64(v["idle_fr"]),
        })

    bb = boss_s1.getbbox()
    payload = {
        "variants": v_data,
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
<title>Astella — 3번 수호기사 눈 모양 5종 실시간 달리기 비교 뷰어</title>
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
  .lbl {{ font-size: 12px; color: var(--muted); }}
  input[type=range] {{ accent-color: var(--gold); vertical-align: middle; }}
  .grid5 {{ display: grid; grid-template-columns: repeat(5, 1fr); gap: 10px; }}
  @media (max-width: 900px) {{ .grid5 {{ grid-template-columns: repeat(2, 1fr); }} }}
  .vcard {{
    background: var(--panel2); border: 2px solid var(--border); border-radius: 8px;
    padding: 8px; text-align: center; cursor: pointer; transition: border-color .15s;
  }}
  .vcard.active {{ border-color: var(--gold); background: #302b40; }}
  .vcard .tag {{ display: inline-block; font-size: 11px; font-weight: 700; padding: 1px 7px; border-radius: 99px; background: var(--gold); color: #191620; margin-bottom: 4px; }}
  .vcard .ttl {{ font-size: 13px; font-weight: 700; margin-bottom: 2px; }}
  .vcard .sp {{ font-size: 11px; color: var(--muted); margin-bottom: 6px; }}
  canvas {{ image-rendering: pixelated; display: block; margin: 0 auto; max-width: 100%; height: auto; }}
  .stage {{ border: 1px solid var(--border); border-radius: 8px; overflow: hidden; background: #181622; }}
  .info {{ margin-top: 8px; font-size: 12px; color: #d6d0e8; }}
</style>
</head>
<body>
<div class="wrap">
  <h1>Astella — 3번 수호기사 (35px) 눈 모양 5종 실시간 비교 뷰어</h1>
  <p class="sub">5가지 눈 모양이 달리기/정지 상태에서 어떻게 보이는지 실시간으로 동시에 비교하세요. 카드를 클릭하면 하단 보스 아레나(1:1 스케일)에 즉시 적용됩니다.</p>

  <div class="card">
    <div class="controls">
      <button class="btn active" id="runToggle">달리기 재생 중</button>
      <button class="btn" id="flipBtn">방향: FR 정면-우 →</button>
      <button class="btn" id="pauseBtn">일시정지</button>
      <span class="lbl">FPS: <strong id="fpsVal">11</strong></span>
      <input type="range" id="fpsSlider" min="4" max="16" value="11" />
      <span class="lbl">확대:</span>
      <button class="btn" data-z="3">3x</button>
      <button class="btn active" data-z="4">4x</button>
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
  running: true,
  flip: 0,
  paused: false,
  fps: 11,
  cardZoom: 4,
  frame: 0,
  scroll: 0,
}};
const imgs = {{}};
let bossImg = null;
let lastTs = 0, acc = 0;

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
  const scrollDots = state.running ? Math.round(state.scroll) : 0;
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

function render() {{
  const rf = state.frame % 6;
  DATA.variants.forEach((v, i) => {{
    const c = document.getElementById("vc_" + i);
    if (!c) return;
    const ctx = c.getContext("2d");
    ctx.imageSmoothingEnabled = false;
    ctx.fillStyle = "#242131";
    ctx.fillRect(0, 0, c.width, c.height);
    const asset = imgs[v.id];
    if (!asset) return;

    if (state.cardZoom === 6) {{
      // 6x face close-up!
      const sx = state.running ? (rf * 64 + (state.flip ? 19 : 21)) : (state.flip ? 19 : 21);
      const sy = state.running ? (state.flip * 64 + 21) : 21;
      const srcImg = state.running ? asset.run : asset.idle;
      ctx.drawImage(srcImg, sx, sy, 24, 24, 12, 12, 144, 144);
    }} else {{
      const z = state.cardZoom;
      ctx.strokeStyle = "#524a6a";
      ctx.beginPath(); ctx.moveTo(16, 152); ctx.lineTo(152, 152); ctx.stroke();
      const dw = 42 * z, dh = 42 * z;
      const dx = Math.floor((c.width - dw) / 2);
      const dy = 152 - 38 * z;
      if (state.running) {{
        ctx.drawImage(asset.run, rf * 64 + 11, state.flip * 64 + 22, 42, 42, dx, dy, dw, dh);
      }} else {{
        ctx.save();
        if (state.flip) {{
          ctx.translate(dx + dw, dy); ctx.scale(-1, 1);
          ctx.drawImage(asset.idle, 11, 22, 42, 42, 0, 0, dw, dh);
        }} else {{
          ctx.drawImage(asset.idle, 11, 22, 42, 42, dx, dy, dw, dh);
        }}
        ctx.restore();
      }}
    }}
  }});

  // Bottom 1:1 Boss Arena Live Preview (3x zoom)
  const ac = document.getElementById("arena");
  const actx = ac.getContext("2d");
  actx.imageSmoothingEnabled = false;
  const z = 3;
  drawStone(actx, ac.width, ac.height, z);
  const gy = 234;
  const selV = DATA.variants[state.sel];
  const asset = imgs[selV.id];

  if (bossImg) {{
    const bx = 610;
    actx.save();
    actx.translate(bx + (DATA.boss.w * z) / 2, gy - DATA.boss.footY * z);
    actx.scale(-1, 1);
    actx.drawImage(bossImg, 0, 0, DATA.boss.w, DATA.boss.h, 0, 0, DATA.boss.w * z, DATA.boss.h * z);
    actx.restore();
  }}
  if (asset) {{
    const hx = 280;
    actx.fillStyle = "rgba(10,8,16,0.45)";
    actx.beginPath(); actx.ellipse(hx, gy, 28, 9, 0, 0, Math.PI * 2); actx.fill();
    if (state.running) {{
      actx.drawImage(asset.run, rf * 64, state.flip * 64, 64, 64, hx - 32 * z, gy - 60 * z, 64 * z, 64 * z);
    }} else {{
      actx.drawImage(asset.idle, 0, 0, 64, 64, hx - 32 * z, gy - 60 * z, 64 * z, 64 * z);
    }}
  }}
  actx.fillStyle = "rgba(18,16,24,0.78)";
  actx.fillRect(10, 10, 440, 26);
  actx.fillStyle = "#f6eed9";
  actx.font = "12px 'Malgun Gothic', sans-serif";
  actx.fillText("선택: " + selV.code + " · " + selV.title + " (" + selV.spec + ")  vs  S1 노멀 보스 [3x 1:1]", 18, 27);

  document.getElementById("infoBar").innerHTML =
    "<strong>" + selV.code + " · " + selV.title + "</strong> (" + selV.spec + ") — " + selV.desc;
}}

function loop(ts) {{
  if (!lastTs) lastTs = ts;
  const dt = Math.min(0.05, (ts - lastTs) / 1000);
  lastTs = ts;
  if (!state.paused && state.running) {{
    acc += dt * state.fps;
    if (acc >= 1) {{ state.frame = (state.frame + Math.floor(acc)) % 6; acc %= 1; }}
    state.scroll += (state.flip ? -1 : 1) * 60 * dt;
  }}
  render();
  requestAnimationFrame(loop);
}}

document.getElementById("runToggle").onclick = (e) => {{
  state.running = !state.running;
  e.target.classList.toggle("active", state.running);
  e.target.textContent = state.running ? "달리기 재생 중" : "정지(Idle) 보기";
}};
document.getElementById("flipBtn").onclick = (e) => {{
  state.flip = state.flip ? 0 : 1;
  e.target.textContent = state.flip ? "방향: ← FL 정면-좌" : "방향: FR 정면-우 →";
}};
document.getElementById("pauseBtn").onclick = (e) => {{
  state.paused = !state.paused;
  e.target.classList.toggle("active", state.paused);
  e.target.textContent = state.paused ? "재생" : "일시정지";
}};
document.getElementById("fpsSlider").oninput = (e) => {{
  state.fps = Number(e.target.value);
  document.getElementById("fpsVal").textContent = state.fps;
}};
document.querySelectorAll("[data-z]").forEach((b) => {{
  b.onclick = () => {{
    state.cardZoom = Number(b.dataset.z);
    document.querySelectorAll("[data-z]").forEach((x) => x.classList.remove("active"));
    b.classList.add("active");
  }};
}});

async function boot() {{
  bossImg = await loadImg(DATA.boss.src);
  await Promise.all(DATA.variants.map(async (v) => {{
    imgs[v.id] = {{
      run: await loadImg(v.runSrc),
      idle: await loadImg(v.idleSrc),
    }};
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
    base_idle = Image.open(STANDING_FR).convert("RGBA")
    base_run = [
        Image.open(os.path.join(RUN_FR_DIR, f"guardian_c_run_front_right_f0{i}.png")).convert("RGBA")
        for i in range(6)
    ]

    specs = [
        dict(
            id="v1", folder="variant_01_slim_classic", code="1번",
            title="슬림 클래식 (1×2 세로형)",
            spec="1×2 사파이어 · 1px 속눈썹",
            accent=(230, 190, 88, 255),
            desc=["현재 적용안. 16비트 정석 세로형 눈.", "작은 35px 얼굴에서 가장 깔끔하고", "시선이 또렷하게 정돈됩니다."],
        ),
        dict(
            id="v2", folder="variant_02_sparkle_chibi", code="2번",
            title="반짝 치비 투톤 (2×2 하이라이트)",
            spec="2×2 라운드 · 흰 하이라이트",
            accent=(114, 186, 246, 255),
            desc=["공식 일러스트에 가장 가까운 큰 눈.", "좌상단 하이라이트 점으로 생동감과", "귀여운 애니 RPG 매력을 극대화합니다."],
        ),
        dict(
            id="v3", folder="variant_03_persp_34", code="3번",
            title="3/4 원근 입체 눈 (앞 2×2 · 뒤 1×2)",
            spec="앞눈 2×2 + 먼눈 1×2 비대칭",
            accent=(146, 216, 154, 255),
            desc=["측면 3/4 시선에 맞춘 입체 원근 눈.", "가까운 눈은 반짝이고 먼 눈은 좁혀", "달리는 방향감과 자연스러움이 최상."],
        ),
        dict(
            id="v4", folder="variant_04_knight_focus", code="4번",
            title="결연한 기사 눈매 (4-C 보스 직결)",
            spec="일자 진한 속눈썹 · 샤프한 시선",
            accent=(214, 146, 176, 255),
            desc=["보스전 돌격에 어울리는 진지한 눈매.", "굵은 상단 속눈썹과 날카로운 동공으로", "4-C 다크판타지 보스 화풍과 완벽 조화."],
        ),
        dict(
            id="v5", folder="variant_05_soft_blush", code="5번",
            title="흰자+볼터치 소프트 치비",
            spec="흰자 포인트 · 소프트 플럼 · 볼터치",
            accent=(244, 176, 152, 255),
            desc=["부드러운 플럼 속눈썹에 흰자와 은은한", "볼터치를 더한 아기자기한 도트 감성.", "따뜻하고 친근한 캐릭터 인상을 줍니다."],
        ),
    ]

    variants = []
    for sp in specs:
        vdir = os.path.join(OUT_DIR, sp["folder"])
        os.makedirs(vdir, exist_ok=True)
        idle_fr = apply_eye_variant(base_idle, IDLE_EYE_Y, sp["id"], is_idle=True)
        run_fr = [apply_eye_variant(im, ey, sp["id"], is_idle=False) for im, ey in zip(base_run, RUN_EYE_YS)]
        run_fl = [ImageOps.mirror(im) for im in run_fr]

        idle_fr.save(os.path.join(vdir, f"guardian_c_{sp['id']}_idle_fr.png"), "PNG")
        make_strip(run_fr).save(os.path.join(vdir, f"guardian_c_{sp['id']}_run_fr_6f.png"), "PNG")
        make_strip(run_fl).save(os.path.join(vdir, f"guardian_c_{sp['id']}_run_fl_6f.png"), "PNG")

        variants.append({**sp, "idle_fr": idle_fr, "run_fr": run_fr, "run_fl": run_fl})

    sheet_path = build_comparison_sheet(variants)
    boss_s1 = Image.open(BOSS_S1).convert("RGBA")
    html_path = build_html_viewer(variants, boss_s1)
    kb = os.path.getsize(html_path) / 1024.0

    print("=== BUILD COMPLETE ===")
    print(f"  Preview Sheet: {sheet_path}")
    print(f"  Live Viewer:   {html_path} ({kb:.1f} KB)")


if __name__ == "__main__":
    main()
