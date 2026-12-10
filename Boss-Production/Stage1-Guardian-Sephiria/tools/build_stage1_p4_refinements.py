"""
Build 5 New Stage 1 Boss Proposals Strictly Evolving Approved Proposal 4 ("시안 4 · 로얄 성광 백자 석상")
while preserving ALL existing assets in 01_normal/, 02_hard_gargoyle/, and Proposals-5Styles/ 100% untouched!

Outputs exclusively to:
  Boss-Production/Stage1-Guardian-Sephiria/Proposals-P4-Refinements-5Styles/
    - Raw/           : 10 generated raw images (4A..4E Normal & Hard)
    - Native-96px/   : Crisp 96x96 RGBA native sprites (foot pivot 48, 86)
    - Scaled-3x/     : 3x nearest previews
    - Preview-Stage1-P4-5Proposals-Comparison.png (Existing P4 baseline + 4A..4E side-by-side w/ 1:1 party diorama!)
    - index.html & proposals-p4-5styles.html (Interactive comparison viewer with baseline + 5 new proposals!)
    - proposals_manifest.json
"""
from __future__ import annotations

import json
from pathlib import Path
from PIL import Image, ImageDraw

import build_stage1_5proposals as p5

REPO_ROOT = Path(__file__).resolve().parents[3]
STAGE1_ROOT = REPO_ROOT / "Boss-Production" / "Stage1-Guardian-Sephiria"
OUT_ROOT = STAGE1_ROOT / "Proposals-P4-Refinements-5Styles"
RAW_DIR = OUT_ROOT / "Raw"
NAT_DIR = OUT_ROOT / "Native-96px"
SC3_DIR = OUT_ROOT / "Scaled-3x"

CANVAS = p5.CANVAS
FOOT_X = p5.FOOT_X
FOOT_Y = p5.FOOT_Y

P4_REFINEMENTS = [
    {
        "code": "4-A",
        "slug": "4a_sculpted_emblem",
        "title": "시안 4-A · 성당 조각 페이스 & 문장 선명화",
        "en": "Sculpted Face & Emblem Mastery",
        "tag": "얼굴·문장 디테일 최상",
        "desc": "기존 시안 4의 색감·비율을 유지하면서 노멀 석상 얼굴 조각·방패 성문 문장·하드 태엽 코어와 송곳니 인상을 또렷하게 선명화",
        "normal_h": 56, "hard_h": 66, "max_w": 90, "colors": 28,
    },
    {
        "code": "4-B",
        "slug": "4b_radiant_filigree",
        "title": "시안 4-B · 황금 성광·별빛 릴리프 강화",
        "en": "Radiant Gilded Filigree & Starlight",
        "tag": "성광 금장 · 별빛 대비",
        "desc": "시안 4의 로얄 성광 콘셉트를 극대화 — 이중 금장 베벨·순백 하이라이트·빛나는 자수정 태엽 코어와 황금 눈빛으로 화사한 위엄 강화",
        "normal_h": 56, "hard_h": 66, "max_w": 90, "colors": 28,
    },
    {
        "code": "4-C",
        "slug": "4c_grand_sovereign",
        "title": "시안 4-C · 웅장한 대방패·대날개 실루엣",
        "en": "Grand Sovereign Silhouette",
        "tag": "레이드 보스 위압감",
        "desc": "시안 4 화풍 그대로 어깨·대방패·돌봉과 하드 가고일 대날개 폭을 한 단계 키워 압도적인 거대 레이드 보스 존재감 구현",
        "normal_h": 61, "hard_h": 70, "max_w": 92, "colors": 30,
    },
    {
        "code": "4-D",
        "slug": "4d_sephiria_polish",
        "title": "시안 4-D · 세피리아 쫀득 클러스터 정제",
        "en": "Ultra-Clean Sephiria Pixel Polish",
        "tag": "플레이어 1:1 도트 정합",
        "desc": "잔노이즈를 걷어내고 24×24 세피리아 영웅들과 픽셀 결을 완벽히 맞춘 절제된 클러스터·깔끔한 #231d2c 외곽선 정제판",
        "normal_h": 52, "hard_h": 62, "max_w": 88, "colors": 24,
    },
    {
        "code": "4-E",
        "slug": "4e_combat_stance",
        "title": "시안 4-E · 역동 전투 태세 & 각성 포즈",
        "en": "Dynamic Raid-Ready Combat Stance",
        "tag": "전투 역동성 · 포즈 차별화",
        "desc": "시안 4 스타일에 실전 전투 포즈를 결합 — 노멀은 방패 전방 방어+돌봉 타격 준비, 하드는 낮은 포식자 웅크림+날개 전방 전개",
        "normal_h": 56, "hard_h": 66, "max_w": 90, "colors": 28,
    },
]


def build_comparison_sheet(base_p4: dict, results: list[dict], heroes: list[tuple[str, Image.Image]]):
    f_title = p5.load_font(22, bold=True)
    f_sub   = p5.load_font(13, bold=False)
    f_name  = p5.load_font(16, bold=True)
    f_tag   = p5.load_font(12, bold=True)
    f_sm    = p5.load_font(12, bold=False)

    all_rows = [base_p4] + results
    W = 1280
    row_h = 264
    top_h = 80
    H = top_h + len(all_rows) * (row_h + 12) + 20
    img = Image.new("RGBA", (W, H), (18, 22, 26, 255))
    draw = ImageDraw.Draw(img)

    draw.text((22, 14), "ASTELLA · 1스테이지 보스 「시안 4 (로얄 성광 백자)」 계열 심화 5종 비교 (기존본 보존)", fill=(246, 214, 128, 255), font=f_title)
    draw.text((22, 46), "맨 위 기존 확정 시안 4(보존)를 기준선으로, 4-A ~ 4-E 5가지 방향을 24×24 세피리아 플레이어 4인과 1:1 픽셀 배율로 비교", fill=(168, 202, 178, 255), font=f_sub)

    for idx, res in enumerate(all_rows):
        y0 = top_h + idx * (row_h + 12)
        is_base = (idx == 0)
        card_fill = (34, 38, 48, 255) if is_base else (28, 34, 40, 255)
        card_out  = (226, 186, 86, 255) if is_base else (82, 102, 118, 255)
        draw.rounded_rectangle([20, y0, W - 20, y0 + row_h], radius=12, fill=card_fill, outline=card_out, width=2 if is_base else 1)

        bcol = (242, 198, 92, 255) if is_base else (154, 204, 242, 255)
        draw.rounded_rectangle([34, y0 + 12, 96, y0 + 36], radius=6, fill=bcol)
        draw.text((44, y0 + 14), res["code"], fill=(20, 18, 28, 255), font=f_name)
        draw.text((106, y0 + 12), res["title"], fill=(248, 244, 236, 255), font=f_name)
        draw.rounded_rectangle([500, y0 + 13, 668, y0 + 35], radius=5, fill=(46, 58, 70, 255), outline=bcol)
        draw.text((510, y0 + 15), res["tag"], fill=bcol, font=f_tag)
        draw.text((682, y0 + 15), f"노멀 {res['norm_colors']}색 · 하드 {res['hard_colors']}색 | 96×96 네이티브", fill=(166, 190, 206, 255), font=f_sm)
        draw.text((34, y0 + 42), res["desc"], fill=(192, 206, 218, 255), font=f_sm)

        # Normal 2x
        nx0, ny0 = 34, y0 + 66
        draw.rounded_rectangle([nx0, ny0, nx0 + 210, ny0 + 188], radius=8, fill=(84, 70, 54, 255), outline=(122, 102, 78, 255))
        draw.text((nx0 + 8, ny0 + 5), "노멀 · 마을 수호 석상 (2×)", fill=(244, 228, 194, 255), font=f_sm)
        draw.ellipse([nx0 + 56, ny0 + 162, nx0 + 154, ny0 + 178], fill=(60, 48, 36, 255))
        img.alpha_composite(res["norm_im"].resize((192, 192), Image.Resampling.NEAREST), (nx0 + 9, ny0 + 2))

        # Hard 2x
        hx0, hy0 = 258, y0 + 66
        draw.rounded_rectangle([hx0, hy0, hx0 + 210, hy0 + 188], radius=8, fill=(64, 56, 76, 255), outline=(112, 96, 138, 255))
        draw.text((hx0 + 8, hy0 + 5), "하드 · 거대 가고일 (2×)", fill=(232, 212, 252, 255), font=f_sm)
        draw.ellipse([hx0 + 50, hy0 + 162, hx0 + 160, hy0 + 178], fill=(44, 38, 56, 255))
        img.alpha_composite(res["hard_im"].resize((192, 192), Image.Resampling.NEAREST), (hx0 + 9, hy0 + 2))

        # 1:1 Plaza Strip
        px0, py0 = 482, y0 + 66
        draw.rounded_rectangle([px0, py0, W - 34, py0 + 188], radius=8, fill=(44, 62, 42, 255), outline=(88, 122, 82, 255))
        img.alpha_composite(res["diorama"], (px0 + 8, py0 + 4))
        rx0 = px0 + 468
        draw.text((rx0, py0 + 14), "1:1 인게임 비율 검수", fill=(244, 214, 128, 255), font=f_tag)
        draw.text((rx0, py0 + 38), "24×24 세피리아\n플레이어 4인과\n동일 픽셀 배율(2×)\n실제 전투 스케일", fill=(214, 228, 212, 255), font=f_sm)
        draw.text((rx0, py0 + 126), f"노멀 높이: ~{res['normal_h']}px\n하드 높이: ~{res['hard_h']}px\n플레이어: ~18px", fill=(168, 206, 172, 255), font=f_sm)

    out_p = OUT_ROOT / "Preview-Stage1-P4-5Proposals-Comparison.png"
    img.convert("RGB").save(out_p)
    print("Saved P4-refinements comparison sheet:", out_p)


def build_html_viewer(base_p4: dict, results: list[dict], heroes: list[tuple[str, Image.Image]]):
    all_rows = [base_p4] + results
    payload = {
        "proposals": [
            {
                "num": r["code"], "slug": r["slug"], "title": r["title"], "en": r["en"],
                "tag": r["tag"], "desc": r["desc"], "isBase": (i == 0),
                "normColors": r["norm_colors"], "hardColors": r["hard_colors"],
                "normH": r["normal_h"], "hardH": r["hard_h"],
                "normal": p5.png_b64(r["norm_im"]),
                "hard": p5.png_b64(r["hard_im"]),
            }
            for i, r in enumerate(all_rows)
        ],
        "heroes": [{"slug": slug, "src": p5.png_b64(im)} for slug, im in heroes],
    }
    data_json = json.dumps(payload, ensure_ascii=False)

    html = f"""<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>ASTELLA · 1스테이지 보스 「시안 4 계열」 심화 5종 비교 (기존본 보존)</title>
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
  .card.base {{ border: 2px solid #e8be5a; background: #232934; }}
  .card-hd {{ display: flex; flex-wrap: wrap; align-items: center; gap: 8px; margin-bottom: 6px; }}
  .badge {{ background: #8cc4f0; color: #161822; font-weight: 800; font-size: 13px; padding: 3px 8px; border-radius: 6px; }}
  .card.base .badge {{ background: #e8be5a; }}
  .ctitle {{ font-size: 16px; font-weight: 700; color: #faf6ee; }}
  .ctag {{ font-size: 11px; padding: 2px 8px; border-radius: 5px; border: 1px solid #8cc4f0; color: #b8dcfa; }}
  .card.base .ctag {{ border-color: #e8be5a; color: #f6d57c; }}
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
  <h1>ASTELLA · 1스테이지 보스 「시안 4 계열」 심화 5종 비교 (기존 확정 시안 4 보존)</h1>
  <div class="sub">
    기존 확정 시안 4(맨 위 기준선)를 그대로 보존한 상태에서, 같은 「로얄 성광 백자 석상」 방향으로 심화한 4-A ~ 4-E 5종을 비교합니다.
  </div>

  <div class="bar">
    <span style="font-size:12px;color:#b8cad8;">배율:</span>
    <button class="zbtn" data-z="1">1×</button>
    <button class="zbtn active" data-z="2">2×</button>
    <button class="zbtn" data-z="3">3×</button>
    <div class="sep"></div>
    <span style="font-size:12px;color:#b8cad8;">배경:</span>
    <button class="bgbtn active" data-bg="#7a736e">광장 석판</button>
    <button class="bgbtn" data-bg="#6f5235">흙길</button>
    <button class="bgbtn" data-bg="#4a6c42">잔디</button>
    <button class="bgbtn" data-bg="#222634">다크 레이드</button>
    <div class="sep"></div>
    <button id="btnAoe">🔴 보스 장판 AoE</button>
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
    const im = new Image(); im.onload = () => {{ imgCache.set(src, im); res(im); }}; im.src = src;
  }});
}}

async function renderAll() {{
  const container = document.getElementById('cards');
  container.innerHTML = '';
  const heroImgs = await Promise.all(DATA.heroes.map(h => loadImg(h.src)));

  for (const p of DATA.proposals) {{
    const [nIm, hIm] = await Promise.all([loadImg(p.normal), loadImg(p.hard)]);
    const card = document.createElement('div');
    card.className = 'card' + (p.isBase ? ' base' : '');
    card.innerHTML = `
      <div class="card-hd">
        <span class="badge">${{p.num}}</span>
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
        ctx.fillStyle = 'rgba(225,58,62,0.34)'; ctx.strokeStyle = 'rgba(255,118,112,0.9)'; ctx.lineWidth = 2;
        ctx.beginPath(); ctx.ellipse(cv.width/2, oy + sz*(86/96), sz*0.44, sz*0.14, 0, 0, Math.PI*2); ctx.fill(); ctx.stroke();
      }}
      ctx.fillStyle = 'rgba(20,16,28,0.32)';
      ctx.beginPath(); ctx.ellipse(cv.width/2, oy + sz*(86/96), sz*0.26, sz*0.06, 0, 0, Math.PI*2); ctx.fill();
      ctx.save();
      if (flip) {{ ctx.translate(cv.width, 0); ctx.scale(-1, 1); }}
      ctx.drawImage(im, ox, oy, sz, sz);
      ctx.restore();
    }};
    drawSingle(card.querySelector('.cv-n'), nIm);
    drawSingle(card.querySelector('.cv-h'), hIm);

    const scv = card.querySelector('.cv-s');
    const sctx = scv.getContext('2d');
    sctx.imageSmoothingEnabled = false;
    sctx.fillStyle = '#4a6c42'; sctx.fillRect(0, 0, scv.width, scv.height);
    sctx.fillStyle = bg === '#4a6c42' ? '#6f5235' : bg;
    sctx.fillRect(18, 20, scv.width - 36, scv.height - 40);
    sctx.strokeStyle = '#d8ae52'; sctx.lineWidth = 2;
    sctx.strokeRect(18, 20, scv.width - 36, scv.height - 40);
    const S = 2, by = 186;
    if (showAoe) {{
      sctx.fillStyle = 'rgba(225,58,62,0.30)'; sctx.strokeStyle = 'rgba(255,112,108,0.85)';
      sctx.beginPath(); sctx.ellipse(170, by, 72, 20, 0, 0, Math.PI*2); sctx.fill(); sctx.stroke();
      sctx.beginPath(); sctx.ellipse(358, by, 84, 22, 0, 0, Math.PI*2); sctx.fill(); sctx.stroke();
    }}
    sctx.fillStyle = 'rgba(20,16,28,0.34)';
    sctx.beginPath(); sctx.ellipse(170, by, 44, 10, 0, 0, Math.PI*2); sctx.fill();
    sctx.beginPath(); sctx.ellipse(358, by, 52, 11, 0, 0, Math.PI*2); sctx.fill();
    sctx.drawImage(nIm, 170 - 48*S, by - 86*S, 96*S, 96*S);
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
document.getElementById('btnAoe').onclick = e => {{ showAoe = !showAoe; e.target.classList.toggle('active', showAoe); renderAll(); }};
document.getElementById('btnFlip').onclick = e => {{ flip = !flip; e.target.classList.toggle('active', flip); renderAll(); }};
renderAll();
</script>
</body>
</html>
"""
    for fn in ("index.html", "proposals-p4-5styles.html"):
        (OUT_ROOT / fn).write_text(html, encoding="utf-8")
    print("Saved P4-refinements HTML viewer:", OUT_ROOT / "index.html")


def main():
    NAT_DIR.mkdir(parents=True, exist_ok=True)
    SC3_DIR.mkdir(parents=True, exist_ok=True)
    heroes = p5.load_reference_heroes()

    # Load preserved existing approved Proposal 4 baseline (read-only!)
    base_n_im = Image.open(STAGE1_ROOT / "01_normal" / "Native-96px" / "01_normal_front_right.png").convert("RGBA")
    base_h_im = Image.open(STAGE1_ROOT / "02_hard_gargoyle" / "Native-96px" / "02_hard_gargoyle_front_right.png").convert("RGBA")
    base_p4 = {
        "code": "기준",
        "slug": "00_existing_p4_baseline",
        "title": "기존 확정 시안 4 · 로얄 성광 백자 석상 (보존)",
        "en": "Existing Approved Proposal 4 (Preserved)",
        "tag": "현재 확정본 · 보존",
        "desc": "기존 01_normal / 02_hard_gargoyle에 보존 중인 확정 시안 4 기준선 — 아래 4-A ~ 4-E와 나란히 비교용",
        "normal_h": 56, "hard_h": 66,
        "norm_im": base_n_im, "hard_im": base_h_im,
        "norm_colors": p5.count_colors(base_n_im), "hard_colors": p5.count_colors(base_h_im),
        "diorama": p5.make_plaza_strip(base_n_im, base_h_im, heroes),
    }

    results = []
    for prop in P4_REFINEMENTS:
        key = prop["code"].lower().replace("-", "")  # 4a .. 4e
        n_raw = RAW_DIR / f"p{key}_normal_raw.png"
        h_raw = RAW_DIR / f"p{key}_hard_raw.png"
        if not n_raw.exists() or not h_raw.exists():
            raise FileNotFoundError(f"Missing raw image for {prop['code']}: {n_raw} / {h_raw}")

        norm_im = p5.extract_clean_boss_sprite(n_raw, target_h=prop["normal_h"], max_w=prop["max_w"], max_colors=prop["colors"])
        hard_im = p5.extract_clean_boss_sprite(h_raw, target_h=prop["hard_h"],   max_w=prop["max_w"], max_colors=prop["colors"] + 4)

        norm_im.save(NAT_DIR / f"{prop['slug']}_normal_96px.png")
        hard_im.save(NAT_DIR / f"{prop['slug']}_hard_96px.png")
        norm_im.resize((CANVAS * 3, CANVAS * 3), Image.Resampling.NEAREST).save(SC3_DIR / f"{prop['slug']}_normal_3x.png")
        hard_im.resize((CANVAS * 3, CANVAS * 3), Image.Resampling.NEAREST).save(SC3_DIR / f"{prop['slug']}_hard_3x.png")

        results.append({
            **prop,
            "norm_im": norm_im,
            "hard_im": hard_im,
            "norm_colors": p5.count_colors(norm_im),
            "hard_colors": p5.count_colors(hard_im),
            "diorama": p5.make_plaza_strip(norm_im, hard_im, heroes),
        })

    build_comparison_sheet(base_p4, results, heroes)
    build_html_viewer(base_p4, results, heroes)

    manifest = {
        "boss": "Stage 1 · 마을 수호 석상 (Proposal 4 Direction Refinements 4-A ~ 4-E)",
        "preservedBaseline": "../01_normal & ../02_hard_gargoyle (untouched)",
        "nativeCanvas": CANVAS,
        "footPivot": {"x": FOOT_X, "y": FOOT_Y},
        "proposals": [
            {
                "code": r["code"], "slug": r["slug"], "title": r["title"], "en": r["en"],
                "tag": r["tag"], "desc": r["desc"],
                "normalNative": f"Native-96px/{r['slug']}_normal_96px.png",
                "hardNative": f"Native-96px/{r['slug']}_hard_96px.png",
                "normColors": r["norm_colors"], "hardColors": r["hard_colors"],
            }
            for r in results
        ],
    }
    (OUT_ROOT / "proposals_manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    print("DONE! Built all 5 Proposal-4-direction refinements at:", OUT_ROOT)


if __name__ == "__main__":
    main()
