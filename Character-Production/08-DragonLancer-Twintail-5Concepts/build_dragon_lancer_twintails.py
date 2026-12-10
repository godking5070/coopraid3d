#!/usr/bin/env python3
"""
08 용창사 양갈래 머리 시안 5종 패키징 & 모바일 최적화 인라인 뷰어 빌더
- 5개 시안을 기존 08_용창사 원화와 동일한 1024x1536 PNG로 정규화 저장
- 원본 + 5종 가로 비교 시트 (Preview-DragonLancer-Twintail-5Concepts-Sheet.jpg) 생성
- 저장소 모바일 반응형 오프라인 HTML 뷰어 (index.html) 생성
- Orca 채팅창 바로보기용 경량 인라인 비주얼 (< 512 KB) 생성
"""

from __future__ import annotations

import base64
import hashlib
import io
import json
from datetime import datetime
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

REPO = Path(r"C:\Users\godki\orca\workspaces\Astella\Character-resource")
OUT_DIR = REPO / "Character-Production" / "08-DragonLancer-Twintail-5Concepts"
ORIG_PATH = REPO / "Character-Production" / "ConceptArt-Archive" / "assets" / "official-12" / "08_dragon_lancer.png"
BRAIN_DIR = Path(r"C:\Users\godki\.gemini\antigravity-cli\brain\415c39d1-369e-4690-8fd8-7f17dd18cb86")
ORCA_SCRATCH = Path(r"C:\Users\godki\AppData\Roaming\orca\chat-scratch\138f5b2696b1460147d6c245da028a02")
INLINE_VISUAL_PATH = ORCA_SCRATCH / "dragon-lancer-twintail-5-3e7f.html"

TARGET_SIZE = (1024, 1536)

PROPOSALS = [
    {
        "num": "01",
        "id": "01_high_long_wavy",
        "title_ko": "하이 롱 웨이브 양갈래",
        "title_en": "High Long Wavy Twintails",
        "tag": "화려한 정석 · 기존 옆머리 땋기 유지",
        "summary": "용뿔 바로 아래 높게 묶어 풍성하게 흩날리는 정석 하이 롱 웨이브 양갈래. 기존 용창사의 작은 옆머리 땋기와 볼륨감을 가장 자연스럽게 계승.",
        "src_artifact": BRAIN_DIR / "08_dragon_lancer_twintails_p01_1796865515062.jpg",
    },
    {
        "num": "02",
        "id": "02_low_flowing_wavy",
        "title_ko": "로우 웨이브 양갈래",
        "title_en": "Low Flowing Wavy Twintails",
        "tag": "우아한 실루엣 · 용뿔 강조",
        "summary": "귀 아래 낮은 위치에서 남색+금장 리본으로 묶어 우아하게 흐르는 로우 양갈래. 상단 검은 용뿔과 금장 날개 실루엣이 가장 깨끗하게 돋보임.",
        "src_artifact": BRAIN_DIR / "08_dragon_lancer_proposal02_low_wavy_twintails_1796865512858.jpg",
    },
    {
        "num": "03",
        "id": "03_high_spiral_drill",
        "title_ko": "하이 스파이럴 드릴 양갈래",
        "title_en": "High Spiral Drill Twintails",
        "tag": "고귀·도도 · 입체 드릴 컬",
        "summary": "용뿔 옆 높은 위치에서 탄력 있게 말린 굵은 드릴/롤 컬 양갈래와 남색·금빛 리본 자락. 고귀하고 도도한 용기사 아가씨 느낌 극대화.",
        "src_artifact": BRAIN_DIR / "08_dragon_lancer_proposal03_spiral_twintails_1796865520153.jpg",
    },
    {
        "num": "04",
        "id": "04_bouncy_medium_short",
        "title_ko": "발랄한 미디엄 숏 양갈래",
        "title_en": "Bouncy Medium-Short Twintails",
        "tag": "날렵한 전투형 · 도트 시인성 최강",
        "summary": "어깨~가슴선 길이로 가볍고 통통 튀듯 뻗은 미디엄 숏 양갈래. 기동성 있는 근접 창술사 인상이 강하며 세피리아 도트 변환 시에도 실루엣이 가장 명쾌함.",
        "src_artifact": BRAIN_DIR / "08_dragon_lancer_proposal04_twintails_1796865511320.jpg",
    },
    {
        "num": "05",
        "id": "05_long_twin_braids",
        "title_ko": "롱 트윈 브레이드 땋기 양갈래",
        "title_en": "Long Twin Braids",
        "tag": "금끈 땋기 · 전사형 판타지",
        "summary": "기존 옆머리 땋기 모티브를 확장해 금빛 장식 끈과 함께 굵게 땋아 내린 롱 트윈 브레이드 + 끝부분 남색·보석 리본. 단정하면서도 강렬한 개성.",
        "src_artifact": BRAIN_DIR / "08_dragon_lancer_twin_braids_1796865519754.jpg",
    },
]


def load_font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    candidates = [
        r"C:\Windows\Fonts\malgunbd.ttf" if bold else r"C:\Windows\Fonts\malgun.ttf",
        r"C:\Windows\Fonts\NanumGothicBold.ttf" if bold else r"C:\Windows\Fonts\NanumGothic.ttf",
        r"C:\Windows\Fonts\arialbd.ttf" if bold else r"C:\Windows\Fonts\arial.ttf",
    ]
    for c in candidates:
        if Path(c).exists():
            return ImageFont.truetype(c, size)
    return ImageFont.load_default()


def encode_webp(img_path: Path, max_w: int, quality: int = 80) -> str:
    with Image.open(img_path) as im:
        im2 = im.convert("RGB")
        if im2.width > max_w:
            ratio = max_w / im2.width
            im2 = im2.resize((max_w, max(1, round(im2.height * ratio))), Image.Resampling.LANCZOS)
        buf = io.BytesIO()
        im2.save(buf, "WEBP", quality=quality, method=5)
        return "data:image/webp;base64," + base64.b64encode(buf.getvalue()).decode("ascii")


def build_contact_sheet(saved_pngs: list[tuple[dict, Path]], out_path: Path) -> None:
    cards = [({"num": "원본", "title_ko": "08 용창사 (기존 긴머리)", "tag": "비교 기준 원화"}, ORIG_PATH)] + saved_pngs
    card_w, card_h = 400, 600
    pad, gap = 24, 16
    header_h, footer_h = 98, 86
    total_w = pad * 2 + card_w * len(cards) + gap * (len(cards) - 1)
    total_h = header_h + card_h + footer_h + pad

    canvas = Image.new("RGB", (total_w, total_h), (242, 240, 235))
    draw = ImageDraw.Draw(canvas)
    draw.rectangle([0, 0, total_w, 82], fill=(22, 28, 52))

    f_title = load_font(32, bold=True)
    f_sub = load_font(17, bold=False)
    f_name = load_font(18, bold=True)
    f_tag = load_font(14, bold=False)

    draw.text((pad, 16), "ASTELLA · 08 용창사 양갈래 머리 시안 5종 (원본 비교)", fill=(244, 234, 210), font=f_title)
    draw.text((pad, 54), "얼굴·용뿔·갑옷·용창·컬러 팔레트 100% 유지 — 5가지 양갈래 실루엣 변주 (1024×1536)", fill=(185, 198, 224), font=f_sub)

    for idx, (meta, png_path) in enumerate(cards):
        x = pad + idx * (card_w + gap)
        y = header_h
        with Image.open(png_path) as im:
            thumb = im.convert("RGB").resize((card_w, card_h), Image.Resampling.LANCZOS)
        canvas.paste(thumb, (x, y))
        outline = (112, 130, 170) if idx == 0 else (200, 188, 162)
        draw.rectangle([x, y, x + card_w - 1, y + card_h - 1], outline=outline, width=3 if idx == 0 else 2)
        ly = y + card_h + 10
        draw.text((x, ly), f"{meta['num']}  {meta['title_ko']}", fill=(24, 34, 54), font=f_name)
        draw.text((x, ly + 28), meta["tag"], fill=(96, 86, 130) if idx == 0 else (126, 94, 42), font=f_tag)

    canvas.save(out_path, "JPEG", quality=91, optimize=True, progressive=True)


def render_repo_html(manifest: dict, saved_pngs: list[tuple[dict, Path]]) -> str:
    items = [
        {
            "num": "원본",
            "title": "08 용창사 (기존 긴머리)",
            "tag": "비교 기준 원화",
            "summary": "기존 공식 08_용창사 원화(긴 남보라색 웨이브 헤어 + 작은 옆머리 땋기). 각 양갈래 시안과 번갈아 눌러 바로 비교할 수 있습니다.",
            "file": "../ConceptArt-Archive/assets/official-12/08_dragon_lancer.png",
            "embed": encode_webp(ORIG_PATH, max_w=920, quality=86),
            "isOrig": True,
        }
    ]
    for meta, png_path in saved_pngs:
        items.append({
            "num": meta["num"],
            "title": meta["title_ko"],
            "tag": meta["tag"],
            "summary": meta["summary"],
            "file": png_path.name,
            "embed": encode_webp(png_path, max_w=920, quality=86),
            "isOrig": False,
        })
    payload = json.dumps(items, ensure_ascii=False).replace("</", "<\\/")

    return f"""<!doctype html>
<html lang="ko">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>ASTELLA — 08 용창사 양갈래 머리 시안 5종</title>
  <style>
    :root {{
      --bg: #0c1220; --card: #162238; --ink: #eef2f9; --muted: #9babc7;
      --gold: #dfc488; --border: rgba(255,255,255,0.1);
      --font: 'Pretendard','Malgun Gothic','Apple SD Gothic Neo',system-ui,sans-serif;
    }}
    * {{ box-sizing: border-box; }}
    body {{ margin: 0; background: var(--bg); color: var(--ink); font-family: var(--font); font-size: 14px; line-height: 1.55; }}
    .wrap {{ max-width: 1680px; margin: 0 auto; padding: 0 24px; }}
    header {{ background: linear-gradient(135deg, #131a34 0%, #24214b 100%); border-bottom: 1px solid rgba(223,196,136,0.3); padding: 24px 0 20px; }}
    .eyebrow {{ font-size: 11px; letter-spacing: 0.2em; color: var(--gold); margin-bottom: 6px; }}
    h1 {{ margin: 0; font-size: clamp(21px, 2.5vw, 31px); }}
    h1 span {{ color: var(--gold); }}
    .desc {{ margin: 8px 0 0; color: #c4cfe2; font-size: 13px; max-width: 820px; }}

    .toolbar {{ display: flex; flex-wrap: wrap; gap: 8px; align-items: center; justify-content: space-between; margin: 18px 0 16px; }}
    .tabs {{ display: flex; gap: 8px; flex-wrap: wrap; }}
    .tab {{ border: 1px solid var(--border); background: var(--card); color: var(--muted); padding: 8px 14px; border-radius: 999px; font-weight: 600; font-size: 13px; cursor: pointer; }}
    .tab.active {{ background: var(--gold); color: #121826; border-color: var(--gold); }}

    .grid-6 {{ display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 16px; }}
    .card {{ background: var(--card); border: 1px solid var(--border); border-radius: 14px; overflow: hidden; display: flex; flex-direction: column; }}
    .card.orig {{ border-color: rgba(130, 175, 255, 0.55); }}
    .stage {{ position: relative; aspect-ratio: 2/3; background: #2e76e5; cursor: zoom-in; }}
    .stage img {{ width: 100%; height: 100%; object-fit: cover; display: block; }}
    .badge {{ position: absolute; top: 10px; left: 10px; background: rgba(12,18,32,0.82); color: #f4e1b6; border: 1px solid rgba(223,196,136,0.45); border-radius: 999px; padding: 3px 10px; font-size: 11px; font-weight: 700; }}
    .card-body {{ padding: 13px 14px 15px; display: flex; flex-direction: column; gap: 5px; }}
    .card-title {{ margin: 0; font-size: 15px; font-weight: 700; }}
    .card-tag {{ font-size: 11.5px; color: var(--gold); font-weight: 600; }}
    .card-desc {{ margin: 2px 0 0; font-size: 12px; color: var(--muted); }}

    .flip-box {{ display: none; background: var(--card); border: 1px solid var(--border); border-radius: 14px; padding: 18px; }}
    .flip-box.show {{ display: block; }}
    .flip-layout {{ display: grid; grid-template-columns: minmax(0, 440px) minmax(0, 1fr); gap: 22px; align-items: start; }}
    .flip-img {{ width: 100%; border-radius: 10px; display: block; }}
    .flip-btns {{ display: flex; flex-wrap: wrap; gap: 8px; margin-bottom: 14px; }}

    .lb {{ position: fixed; inset: 0; background: rgba(7,11,20,0.93); backdrop-filter: blur(8px); display: none; flex-direction: column; z-index: 100; }}
    .lb.open {{ display: flex; }}
    .lb-top {{ display: flex; align-items: center; justify-content: space-between; padding: 12px 18px; background: rgba(14,21,36,0.94); border-bottom: 1px solid var(--border); gap: 10px; flex-wrap: wrap; }}
    .lb-btn {{ border: 1px solid rgba(255,255,255,0.2); background: rgba(255,255,255,0.08); color: #fff; padding: 6px 11px; border-radius: 8px; font-size: 12px; font-weight: 600; cursor: pointer; text-decoration: none; }}
    .lb-main {{ flex: 1; display: flex; align-items: center; justify-content: center; padding: 16px 56px; overflow: auto; }}
    .lb-main img {{ max-width: 92vw; max-height: 78vh; border-radius: 8px; }}
    .lb-nav {{ position: fixed; top: 50%; transform: translateY(-50%); width: 42px; height: 54px; border-radius: 12px; border: 1px solid rgba(255,255,255,0.22); background: rgba(12,18,32,0.75); color: #fff; font-size: 22px; cursor: pointer; }}
    .lb-prev {{ left: 12px; }}
    .lb-next {{ right: 12px; }}
    .lb-foot {{ padding: 11px 18px; background: rgba(14,21,36,0.94); border-top: 1px solid var(--border); font-size: 12.5px; color: #cdd9ed; }}

    @media (max-width: 920px) {{ .grid-6 {{ grid-template-columns: repeat(2, minmax(0, 1fr)); }} .flip-layout {{ grid-template-columns: 1fr; }} }}
    @media (max-width: 640px) {{
      .wrap {{ padding: 0 12px; }}
      .grid-6 {{ grid-template-columns: 1fr; gap: 12px; }}
      .lb-main {{ padding: 12px 10px; }}
      .lb-main img {{ max-width: 96vw; max-height: 72vh; }}
      .lb-nav {{ width: 34px; height: 44px; font-size: 18px; }}
      .lb-prev {{ left: 6px; }}
      .lb-next {{ right: 6px; }}
    }}
  </style>
</head>
<body>
  <header>
    <div class="wrap">
      <div class="eyebrow">ASTELLA · 08 DRAGON LANCER TWINTAIL VARIATIONS (1024 × 1536)</div>
      <h1>08 용창사 <span>양갈래 머리</span> 시안 5종</h1>
      <p class="desc">기존 08_용창사의 얼굴·용뿔·갑옷·용창·남보라→라벤더 헤어 컬러를 그대로 유지하면서 5가지 양갈래 스타일로 변주한 시안입니다.</p>
    </div>
  </header>

  <main class="wrap">
    <div class="toolbar">
      <div class="tabs">
        <button class="tab active" data-mode="flip">원본 ↔ 5종 즉시 전환 비교</button>
        <button class="tab" data-mode="grid">전체 모아보기 (원본 + 5종)</button>
      </div>
      <div style="font-size:12px;color:var(--muted);">카드 클릭 → 크게 보기</div>
    </div>

    <section class="flip-box show" id="flipBox">
      <div class="flip-btns" id="flipBtns"></div>
      <div class="flip-layout">
        <img class="flip-img" id="flipImg" alt="">
        <div>
          <h2 id="flipTitle" style="margin:0 0 6px;"></h2>
          <div id="flipTag" style="color:var(--gold);font-weight:700;font-size:13px;margin-bottom:10px;"></div>
          <p id="flipDesc" style="color:var(--muted);margin:0;"></p>
        </div>
      </div>
    </section>

    <section class="grid-6" id="gridBox" style="display:none;"></section>
  </main>

  <div class="lb" id="lb">
    <div class="lb-top">
      <div><strong id="lbTitle"></strong> <span id="lbTag" style="color:var(--gold);margin-left:8px;font-size:12px;"></span></div>
      <div style="display:flex;gap:8px;">
        <a class="lb-btn" id="lbRaw" href="#" target="_blank" rel="noopener">원본 PNG ↗</a>
        <button class="lb-btn" id="lbClose">닫기 (ESC)</button>
      </div>
    </div>
    <button class="lb-nav lb-prev" id="lbPrev">‹</button>
    <button class="lb-nav lb-next" id="lbNext">›</button>
    <div class="lb-main" id="lbMain"><img id="lbImg" alt=""></div>
    <div class="lb-foot" id="lbFoot"></div>
  </div>

  <script>
    const ITEMS = {payload};
    let curFlip = 1;
    let curLb = -1;

    function renderFlip() {{
      document.getElementById("flipBtns").innerHTML = ITEMS.map((it, i) =>
        `<button class="tab ${{i === curFlip ? "active" : ""}}" data-f="${{i}}">${{it.num}} · ${{it.title.replace("08 용창사 ","")}}</button>`
      ).join("");
      const it = ITEMS[curFlip];
      document.getElementById("flipImg").src = it.embed;
      document.getElementById("flipTitle").textContent = `${{it.num}} · ${{it.title}}`;
      document.getElementById("flipTag").textContent = it.tag;
      document.getElementById("flipDesc").textContent = it.summary;
    }}

    document.getElementById("gridBox").innerHTML = ITEMS.map((it, i) => `
      <article class="card ${{it.isOrig ? "orig" : ""}}">
        <div class="stage" data-open="${{i}}">
          <img src="${{it.embed}}" alt="${{it.title}}">
          <span class="badge">${{it.num}}</span>
        </div>
        <div class="card-body">
          <h3 class="card-title">${{it.num}} · ${{it.title}}</h3>
          <div class="card-tag">${{it.tag}}</div>
          <p class="card-desc">${{it.summary}}</p>
        </div>
      </article>
    `).join("");

    document.querySelectorAll("[data-mode]").forEach(btn => {{
      btn.addEventListener("click", () => {{
        const m = btn.dataset.mode;
        document.querySelectorAll("[data-mode]").forEach(b => b.classList.toggle("active", b === btn));
        document.getElementById("flipBox").classList.toggle("show", m === "flip");
        document.getElementById("gridBox").style.display = m === "grid" ? "grid" : "none";
      }});
    }});
    document.getElementById("flipBtns").addEventListener("click", e => {{
      const b = e.target.closest("[data-f]");
      if (b) {{ curFlip = Number(b.dataset.f); renderFlip(); }}
    }});
    document.getElementById("flipImg").addEventListener("click", () => openLb(curFlip));
    document.getElementById("gridBox").addEventListener("click", e => {{
      const s = e.target.closest("[data-open]");
      if (s) openLb(Number(s.dataset.open));
    }});
    function openLb(i) {{
      curLb = (i + ITEMS.length) % ITEMS.length;
      const it = ITEMS[curLb];
      document.getElementById("lbTitle").textContent = `${{it.num}} · ${{it.title}}`;
      document.getElementById("lbTag").textContent = it.tag;
      document.getElementById("lbImg").src = it.embed;
      document.getElementById("lbRaw").href = it.file;
      document.getElementById("lbFoot").textContent = it.summary;
      document.getElementById("lb").classList.add("open");
    }}
    document.getElementById("lbClose").addEventListener("click", () => {{ document.getElementById("lb").classList.remove("open"); curLb = -1; }});
    document.getElementById("lbPrev").addEventListener("click", () => openLb(curLb - 1));
    document.getElementById("lbNext").addEventListener("click", () => openLb(curLb + 1));
    document.getElementById("lbMain").addEventListener("click", e => {{ if (e.target.id === "lbMain") {{ document.getElementById("lb").classList.remove("open"); curLb = -1; }} }});
    document.addEventListener("keydown", e => {{
      if (curLb < 0) return;
      if (e.key === "Escape") {{ document.getElementById("lb").classList.remove("open"); curLb = -1; }}
      else if (e.key === "ArrowLeft") openLb(curLb - 1);
      else if (e.key === "ArrowRight") openLb(curLb + 1);
    }});
    renderFlip();
  </script>
</body>
</html>"""


def render_inline_visual(saved_pngs: list[tuple[dict, Path]]) -> Path:
    ORCA_SCRATCH.mkdir(parents=True, exist_ok=True)
    # 6 images (original + 5 twintail proposals) optimized to stay well under 512 KB
    items = [
        {
            "num": "원본",
            "title": "08 용창사 (기존 긴머리)",
            "tag": "비교 기준 원화",
            "summary": "기존 08_용창사 긴머리 원화. 아래 01~05 썸네일과 번갈아 누르며 헤어 변화만 바로 비교하세요.",
            "img": encode_webp(ORIG_PATH, max_w=520, quality=78),
        }
    ]
    for meta, png_path in saved_pngs:
        items.append({
            "num": meta["num"],
            "title": meta["title_ko"],
            "tag": meta["tag"],
            "summary": meta["summary"],
            "img": encode_webp(png_path, max_w=520, quality=78),
        })
    payload = json.dumps(items, ensure_ascii=False).replace("</", "<\\/")

    html = f"""<!doctype html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<style>
  * {{ box-sizing: border-box; }}
  html, body {{
    margin: 0; padding: 0; background: transparent;
    color: var(--foreground, #171717);
    font-family: var(--font-sans, 'Pretendard','Malgun Gothic',system-ui,sans-serif);
    font-size: 13.5px; line-height: 1.5;
  }}
  .top-bar {{ display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 8px; margin-bottom: 10px; }}
  .sub {{ font-size: 12px; color: var(--muted-foreground, #64748b); }}
  .mode-btns {{ display: flex; gap: 6px; }}
  .btn {{
    border: 1px solid var(--border, #d4d8e2); background: var(--card, #f8fafc);
    color: var(--foreground, #171717); padding: 5px 11px;
    border-radius: var(--radius, 8px); font-size: 12px; font-weight: 600; cursor: pointer;
  }}
  .btn:hover {{ background: var(--accent, #e2e8f0); color: var(--accent-foreground, #0f172a); }}
  .btn.active {{ background: var(--primary, #2563eb); color: var(--primary-foreground, #fff); border-color: var(--primary, #2563eb); }}
  .panel {{ background: var(--card, #f8fafc); border: 1px solid var(--border, #e2e8f0); border-radius: var(--radius, 10px); padding: 16px; }}
  .spot-layout {{ display: grid; grid-template-columns: minmax(0, 320px) minmax(0, 1fr); gap: 16px; align-items: start; }}
  @media (max-width: 560px) {{ .spot-layout {{ grid-template-columns: 1fr; }} }}
  .img-wrap {{ border-radius: 8px; overflow: hidden; background: #2e76e5; }}
  .img-wrap img {{ width: 100%; display: block; height: auto; }}
  .nav-row {{ display: flex; justify-content: space-between; align-items: center; gap: 8px; margin-top: 10px; }}
  .title {{ margin: 0 0 4px; font-size: 17px; font-weight: 700; }}
  .tag {{ display: inline-block; font-size: 11.5px; font-weight: 700; padding: 2px 8px; border-radius: 999px; background: var(--secondary, #e2e8f0); color: var(--secondary-foreground, #1e293b); margin-bottom: 8px; }}
  .desc {{ margin: 0; font-size: 12.5px; color: var(--muted-foreground, #475569); }}
  .strip {{ display: grid; grid-template-columns: repeat(6, minmax(0, 1fr)); gap: 6px; margin-top: 12px; }}
  .tbtn {{ padding: 0; border: 2px solid transparent; border-radius: 7px; overflow: hidden; background: #2e76e5; cursor: pointer; position: relative; }}
  .tbtn.active {{ border-color: var(--primary, #2563eb); }}
  .tbtn img {{ width: 100%; aspect-ratio: 2/3; object-fit: cover; display: block; }}
  .tlbl {{ position: absolute; bottom: 0; left: 0; right: 0; background: rgba(10,16,28,0.8); color: #fff; font-size: 10px; font-weight: 700; padding: 2px 2px; text-align: center; }}
  .grid-view {{ display: none; grid-template-columns: repeat(auto-fill, minmax(140px, 1fr)); gap: 10px; }}
  .grid-view.show {{ display: grid; }}
  .gcard {{ background: var(--card, #f8fafc); border: 1px solid var(--border, #e2e8f0); border-radius: var(--radius, 10px); overflow: hidden; cursor: pointer; }}
  .gcard img {{ width: 100%; aspect-ratio: 2/3; object-fit: cover; display: block; }}
  .gcap {{ padding: 7px 8px; }}
  .gcap strong {{ display: block; font-size: 12px; }}
  .gcap span {{ display: block; font-size: 10.5px; color: var(--muted-foreground, #64748b); }}
</style>
</head>
<body>
  <div class="top-bar">
    <div class="sub">08 용창사 양갈래 시안 5종 (원본 ↔ 01~05 바로 비교)</div>
    <div class="mode-btns">
      <button class="btn active" id="mSpot">크게 비교</button>
      <button class="btn" id="mGrid">6종 모아보기</button>
    </div>
  </div>
  <div class="panel" id="spotView">
    <div class="spot-layout">
      <div>
        <div class="img-wrap"><img id="sImg" alt=""></div>
        <div class="nav-row">
          <button class="btn" id="prevBtn">‹ 이전</button>
          <span class="sub" id="counter"></span>
          <button class="btn" id="nextBtn">다음 ›</button>
        </div>
      </div>
      <div>
        <h2 class="title" id="sTitle"></h2>
        <div class="tag" id="sTag"></div>
        <p class="desc" id="sDesc"></p>
      </div>
    </div>
    <div class="strip" id="strip"></div>
  </div>
  <div class="grid-view" id="gridView"></div>
<script>
  const ITEMS = {payload};
  let cur = 1;
  function renderSpot() {{
    const it = ITEMS[cur];
    document.getElementById('sImg').src = it.img;
    document.getElementById('sTitle').textContent = it.num + ' · ' + it.title;
    document.getElementById('sTag').textContent = it.tag;
    document.getElementById('sDesc').textContent = it.summary;
    document.getElementById('counter').textContent = it.num + ' (' + (cur + 1) + ' / ' + ITEMS.length + ')';
    document.querySelectorAll('.tbtn').forEach((b, i) => b.classList.toggle('active', i === cur));
  }}
  document.getElementById('strip').innerHTML = ITEMS.map((it, i) =>
    '<button class="tbtn" data-i="' + i + '"><img src="' + it.img + '" alt="' + it.title + '"><span class="tlbl">' + it.num + '</span></button>'
  ).join('');
  document.getElementById('gridView').innerHTML = ITEMS.map((it, i) =>
    '<div class="gcard" data-g="' + i + '"><img src="' + it.img + '" alt="' + it.title + '"><div class="gcap"><strong>' + it.num + ' · ' + it.title + '</strong><span>' + it.tag + '</span></div></div>'
  ).join('');
  document.getElementById('strip').addEventListener('click', e => {{ const b = e.target.closest('[data-i]'); if (b) {{ cur = Number(b.dataset.i); renderSpot(); }} }});
  document.getElementById('gridView').addEventListener('click', e => {{ const c = e.target.closest('[data-g]'); if (c) {{ cur = Number(c.dataset.g); renderSpot(); setMode('spot'); }} }});
  document.getElementById('prevBtn').addEventListener('click', () => {{ cur = (cur - 1 + ITEMS.length) % ITEMS.length; renderSpot(); }});
  document.getElementById('nextBtn').addEventListener('click', () => {{ cur = (cur + 1) % ITEMS.length; renderSpot(); }});
  function setMode(m) {{
    document.getElementById('mSpot').classList.toggle('active', m === 'spot');
    document.getElementById('mGrid').classList.toggle('active', m === 'grid');
    document.getElementById('spotView').style.display = m === 'spot' ? 'block' : 'none';
    document.getElementById('gridView').classList.toggle('show', m === 'grid');
  }}
  document.getElementById('mSpot').addEventListener('click', () => setMode('spot'));
  document.getElementById('mGrid').addEventListener('click', () => setMode('grid'));
  renderSpot();
</script>
</body>
</html>"""
    INLINE_VISUAL_PATH.write_text(html, encoding="utf-8")
    return INLINE_VISUAL_PATH


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    saved_pngs: list[tuple[dict, Path]] = []
    manifest_items = []

    for meta in PROPOSALS:
        out_png = OUT_DIR / f"{meta['id']}.png"
        with Image.open(meta["src_artifact"]) as im:
            im_rgb = im.convert("RGB")
            if im_rgb.size != TARGET_SIZE:
                im_rgb = im_rgb.resize(TARGET_SIZE, Image.Resampling.LANCZOS)
            im_rgb.save(out_png, "PNG", optimize=True)
        sha = hashlib.sha256(out_png.read_bytes()).hexdigest()
        saved_pngs.append((meta, out_png))
        manifest_items.append({
            "num": meta["num"],
            "id": meta["id"],
            "titleKo": meta["title_ko"],
            "titleEn": meta["title_en"],
            "tag": meta["tag"],
            "summary": meta["summary"],
            "file": out_png.name,
            "sizePx": list(TARGET_SIZE),
            "bytes": out_png.stat().st_size,
            "sha256": sha,
        })
        print(f"Saved {out_png.name}: {out_png.stat().st_size/1024:.1f} KB")

    sheet_path = OUT_DIR / "Preview-DragonLancer-Twintail-5Concepts-Sheet.jpg"
    build_contact_sheet(saved_pngs, sheet_path)
    print(f"Saved {sheet_path.name}: {sheet_path.stat().st_size/1024:.1f} KB")

    manifest = {
        "generatedAt": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "project": "ASTELLA",
        "baseCharacter": "08_dragon_lancer",
        "concept": "08 Dragon Lancer Twintail Variations (5 Proposals)",
        "contactSheet": sheet_path.name,
        "proposals": manifest_items,
    }
    (OUT_DIR / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")

    html_path = OUT_DIR / "index.html"
    html_path.write_text(render_repo_html(manifest, saved_pngs), encoding="utf-8")
    print(f"Saved {html_path.name}: {html_path.stat().st_size/1024:.1f} KB")

    vis_path = render_inline_visual(saved_pngs)
    kb = vis_path.stat().st_size / 1024
    print(f"Saved inline visual {vis_path.name}: {kb:.1f} KB (limit 512 KB -> {'OK' if kb < 512 else 'OVER!'})")
    assert kb < 512, "Inline visual exceeded 512 KB!"


if __name__ == "__main__":
    main()
