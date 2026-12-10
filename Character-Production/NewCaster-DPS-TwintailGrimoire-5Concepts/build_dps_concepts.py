#!/usr/bin/env python3
"""
딜러형(DPS) 양갈래 고서 캐스터 컨셉 시안 5종 패키징 & 인라인 비교 뷰어 빌더
- 5개 시안을 기존 공식 12인 원화와 동일한 1024x1536 PNG로 정규화 저장
- 5종 가로 비교 시트 (Preview-DPS-TwintailGrimoire-5Concepts-Sheet.jpg) 생성
- 기존 딜러(07 쌍검 암살자, 10 기공사, 12 인과술사)와 화풍 조화 비교가 가능한
  100% 인라인(data: URI) 오프라인 HTML 뷰어 (index.html) 생성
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
OUT_DIR = REPO / "Character-Production" / "NewCaster-DPS-TwintailGrimoire-5Concepts"
OFFICIAL_DIR = REPO / "Character-Production" / "ConceptArt-Archive" / "assets" / "official-12"
BRAIN_DIR = Path(r"C:\Users\godki\.gemini\antigravity-cli\brain\415c39d1-369e-4690-8fd8-7f17dd18cb86")

TARGET_SIZE = (1024, 1536)

PROPOSALS = [
    {
        "num": "D1",
        "id": "D1_inferno_pyromancer",
        "title_ko": "홍염 폭격 마도사",
        "title_en": "Inferno Pyromancer",
        "tag": "화염 누커 · 스칼렛→앰버 하이 양갈래",
        "hair": "역동적으로 휘날리는 크림슨 스칼렛→앰버 오렌지 하이 롱 양갈래 + 불꽃 날개 리본",
        "palette": "차콜 블랙 · 스칼렛 레드 · 앰버 골드",
        "grimoire": "검붉은 금장 화염 마도서 위로 타오르는 화염구와 회전 화염 마법진을 조준",
        "summary": "정통 화염 폭딜러. 날렵한 스칼렛 스왈로우테일 전투 코트와 자신감 넘치는 전투 미소로 압도적인 화력 이미지를 전달.",
        "src_artifact": BRAIN_DIR / "inferno_pyromancer_concept_1796830201302.jpg",
    },
    {
        "num": "D2",
        "id": "D2_tempest_lightning_arcanist",
        "title_ko": "창뢰 전격 마도사",
        "title_en": "Tempest Lightning Arcanist",
        "tag": "뇌전 폭딜 · 플래티넘→시안·골드 양갈래",
        "hair": "날렵한 플래티넘 화이트→일렉트릭 시안·골드 팁 하이 양갈래 + 번개 날개 헤어핀",
        "palette": "다크 네이비 · 차콜 블랙 · 일렉트릭 골드 & 시안",
        "grimoire": "왼손 위에 번개를 뿜으며 떠 있는 뇌전 마도서 + 오른손에 소환한 황금·시안 번개 창",
        "summary": "고서와 번개 창을 동시에 다루는 전격 딜러. 다크 네이비 전투 코트와 역동적인 투창 스탠스로 고속 연쇄 폭딜 이미지 구축.",
        "src_artifact": BRAIN_DIR / "tempest_lightning_arcanist_dps02_1796830195474.jpg",
    },
    {
        "num": "D3",
        "id": "D3_glacial_frostblade_mage",
        "title_ko": "영하 빙검 마도사",
        "title_en": "Glacial Frostblade Mage",
        "tag": "빙결 소환 딜러 · 아이스 블루 롱 양갈래",
        "hair": "차가운 아이스 실버 블루→사파이어 롱 양갈래 + 눈꽃 수정 핀 & 네이비 리본",
        "palette": "미드나잇 네이비 · 프로스트 화이트 · 아이스 시안 · 골드",
        "grimoire": "은빛·남색 빙결 고서를 펼치고 오른손 지휘로 빙결 수정 검 3자루를 전방 조준",
        "summary": "쿨하고 도도한 카리스마의 빙결 딜러. 공중에 떠서 적을 겨누는 얼음 검 3자루 실루엣이 인게임 스킬 연출로 확장하기 매우 좋음.",
        "src_artifact": BRAIN_DIR / "glacial_frostblade_mage_dps_03_1796830185242.jpg",
    },
    {
        "num": "D4",
        "id": "D4_abyssal_hex_warlock",
        "title_ko": "심연 저주 마도사",
        "title_en": "Abyssal Hex Warlock",
        "tag": "흑마법 딜러 · 칠흑→네온 바이올렛 양갈래",
        "hair": "칠흑 옵시디언 블랙→네온 바이올렛·마젠타 롱 양갈래 + 고딕 날개 리본 & 보석",
        "palette": "옵시디언 블랙 · 로열 퍼플 · 마젠타 · 골드",
        "grimoire": "금사슬과 빛나는 눈 문양의 심연 고서 + 보라 흑염 공허 구체 & 각진 저주 마법진",
        "summary": "짓궂고 대담한 흑마도사 딜러. 고딕 배틀 코르셋·작은 박쥐 날개·금사슬 디테일로 07 쌍검 암살자와 뛰어난 다크 시너지를 냄.",
        "src_artifact": BRAIN_DIR / "dps_04_abyssal_hex_warlock_1796830192887.jpg",
    },
    {
        "num": "D5",
        "id": "D5_astral_judgement_blaster",
        "title_ko": "성광 심판 포격사",
        "title_en": "Astral Judgement Blaster",
        "tag": "성광 포격 딜러 · 로즈 골드 하이 양갈래",
        "hair": "볼륨감 있는 로즈 골드 코랄 핑크→금빛 팁 하이 양갈래 + 버건디·골드 날개 리본",
        "palette": "크림 화이트 · 차콜 블랙 · 버건디 · 로열 골드",
        "grimoire": "버건디·금장 성광 포격 고서를 들고 정면으로 다중 황금 심판 캐논 마법진을 조준",
        "summary": "호탕하고 에너지 넘치는 성광 레이저 포격 딜러. 전투 지휘관형 크롭 재킷·금장 견장·정면 발사 포즈로 시원한 타격감 강조.",
        "src_artifact": BRAIN_DIR / "dps_05_astral_judgement_blaster_1796830193755.jpg",
    },
]

EXISTING_DPS_REFS = [
    ("07", "쌍검 암살자 (기존 DPS)", OFFICIAL_DIR / "07_dual_blade.png"),
    ("10", "기공사 (기존 DPS)", OFFICIAL_DIR / "10_machinist.png"),
    ("12", "인과술사 (기존 DPS)", OFFICIAL_DIR / "12_causality_mage.png"),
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


def to_data_uri(img_path: Path, max_dim: int = 1080, quality: int = 88) -> str:
    with Image.open(img_path) as im:
        im_rgb = im.convert("RGB")
        im_rgb.thumbnail((max_dim, max_dim), Image.Resampling.LANCZOS)
        buf = io.BytesIO()
        im_rgb.save(buf, "JPEG", quality=quality, optimize=True, progressive=True)
        b64 = base64.b64encode(buf.getvalue()).decode("ascii")
        return f"data:image/jpeg;base64,{b64}"


def build_contact_sheet(saved_pngs: list[tuple[dict, Path]], out_path: Path) -> None:
    card_w, card_h = 460, 690
    pad = 28
    gap = 20
    header_h = 104
    footer_h = 92
    total_w = pad * 2 + card_w * 5 + gap * 4
    total_h = header_h + card_h + footer_h + pad

    canvas = Image.new("RGB", (total_w, total_h), (242, 240, 235))
    draw = ImageDraw.Draw(canvas)

    draw.rectangle([0, 0, total_w, 86], fill=(19, 24, 42))
    f_title = load_font(34, bold=True)
    f_sub = load_font(18, bold=False)
    f_name = load_font(21, bold=True)
    f_tag = load_font(15, bold=False)

    draw.text((pad, 18), "ASTELLA · 딜러형(DPS) 양갈래 머리 고서 캐스터 5종", fill=(247, 232, 200), font=f_title)
    draw.text((pad, 58), "기존 딜러(07 쌍검·10 기공사·12 인과술사) 전투 의상·화풍·1024×1536 규격 통일 시안", fill=(185, 198, 224), font=f_sub)

    for idx, (meta, png_path) in enumerate(saved_pngs):
        x = pad + idx * (card_w + gap)
        y = header_h
        with Image.open(png_path) as im:
            thumb = im.convert("RGB").resize((card_w, card_h), Image.Resampling.LANCZOS)
        canvas.paste(thumb, (x, y))
        draw.rectangle([x, y, x + card_w - 1, y + card_h - 1], outline=(196, 188, 174), width=2)

        ly = y + card_h + 12
        draw.text((x, ly), f"{meta['num']}  {meta['title_ko']}", fill=(24, 34, 54), font=f_name)
        draw.text((x, ly + 31), meta["tag"], fill=(142, 74, 42), font=f_tag)

    canvas.save(out_path, "JPEG", quality=92, optimize=True, progressive=True)


def render_html(manifest: dict, saved_pngs: list[tuple[dict, Path]]) -> str:
    proposals_js = []
    for meta, png_path in saved_pngs:
        proposals_js.append({
            "num": meta["num"],
            "id": meta["id"],
            "title_ko": meta["title_ko"],
            "title_en": meta["title_en"],
            "tag": meta["tag"],
            "hair": meta["hair"],
            "palette": meta["palette"],
            "grimoire": meta["grimoire"],
            "summary": meta["summary"],
            "file": png_path.name,
            "embed": to_data_uri(png_path, max_dim=1100, quality=88),
        })

    refs_js = []
    for num, name, rpath in EXISTING_DPS_REFS:
        refs_js.append({
            "num": num,
            "name": name,
            "embed": to_data_uri(rpath, max_dim=780, quality=84),
        })

    payload = json.dumps({"proposals": proposals_js, "refs": refs_js, "generatedAt": manifest["generatedAt"]}, ensure_ascii=False).replace("</", "<\\/")

    return f"""<!doctype html>
<html lang="ko">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>ASTELLA — 딜러형(DPS) 양갈래 고서 캐스터 시안 5종</title>
  <style>
    :root {{
      --bg: #0b101d;
      --elev: #121a2e;
      --card: #17223a;
      --ink: #eef2f9;
      --muted: #9babc7;
      --gold: #e7c67e;
      --dps: #ff7a6b;
      --border: rgba(255,255,255,0.1);
      --font: 'Pretendard', 'Malgun Gothic', 'Apple SD Gothic Neo', system-ui, sans-serif;
    }}
    * {{ box-sizing: border-box; }}
    body {{ margin: 0; background: var(--bg); color: var(--ink); font-family: var(--font); font-size: 14px; line-height: 1.55; }}
    .wrap {{ max-width: 1680px; margin: 0 auto; padding: 0 26px; }}
    header {{
      background: linear-gradient(135deg, #16142a 0%, #241b3c 55%, #162442 100%);
      border-bottom: 1px solid rgba(255,122,107,0.35);
      padding: 26px 0 22px;
    }}
    .eyebrow {{ font-size: 11px; letter-spacing: 0.2em; color: var(--dps); margin-bottom: 6px; font-weight: 700; }}
    h1 {{ margin: 0; font-size: clamp(22px, 2.6vw, 32px); font-weight: 700; }}
    h1 span {{ color: var(--gold); }}
    .desc {{ margin: 8px 0 0; color: #c7d1e4; max-width: 860px; font-size: 13px; }}

    .toolbar {{
      display: flex; flex-wrap: wrap; gap: 10px; align-items: center; justify-content: space-between;
      margin: 20px 0 18px;
    }}
    .tabs {{ display: flex; gap: 8px; flex-wrap: wrap; }}
    .tab {{
      border: 1px solid var(--border); background: var(--card); color: var(--muted);
      padding: 8px 14px; border-radius: 999px; font-weight: 600; font-size: 13px; cursor: pointer;
    }}
    .tab.active {{ background: var(--gold); color: #121826; border-color: var(--gold); }}

    .grid-5 {{
      display: grid;
      grid-template-columns: repeat(5, minmax(0, 1fr));
      gap: 16px;
    }}
    @media (max-width: 1320px) {{ .grid-5 {{ grid-template-columns: repeat(3, minmax(0, 1fr)); }} }}
    @media (max-width: 820px) {{ .grid-5 {{ grid-template-columns: repeat(2, minmax(0, 1fr)); }} }}
    @media (max-width: 540px) {{ .grid-5 {{ grid-template-columns: 1fr; }} }}

    .card {{
      background: var(--card); border: 1px solid var(--border); border-radius: 14px;
      overflow: hidden; display: flex; flex-direction: column;
      box-shadow: 0 14px 32px rgba(0,0,0,0.35);
      transition: transform 0.15s ease, border-color 0.15s ease;
    }}
    .card:hover {{ transform: translateY(-3px); border-color: rgba(255,122,107,0.65); }}
    .stage {{
      position: relative; aspect-ratio: 2 / 3; background: #2e76e5; cursor: zoom-in; overflow: hidden;
    }}
    .stage img {{ width: 100%; height: 100%; object-fit: cover; display: block; }}
    .badge {{
      position: absolute; top: 10px; left: 10px;
      background: rgba(16,14,28,0.85); color: #ffd4b8; border: 1px solid rgba(255,122,107,0.55);
      border-radius: 999px; padding: 3px 10px; font-size: 11px; font-weight: 700;
    }}
    .card-body {{ padding: 14px 15px 16px; display: flex; flex-direction: column; gap: 6px; flex: 1; }}
    .card-title {{ margin: 0; font-size: 15px; font-weight: 700; }}
    .card-tag {{ font-size: 11.5px; color: var(--gold); font-weight: 600; }}
    .spec {{ margin: 4px 0 0; padding: 0; list-style: none; font-size: 12px; color: var(--muted); display: flex; flex-direction: column; gap: 4px; }}
    .spec strong {{ color: #d5e0f3; }}

    .lineup-section {{ display: none; margin-top: 8px; }}
    .lineup-section.show {{ display: block; }}
    .lineup-controls {{ display: flex; gap: 8px; flex-wrap: wrap; margin-bottom: 14px; align-items: center; }}
    .lineup-grid {{
      display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 14px;
    }}
    @media (max-width: 960px) {{ .lineup-grid {{ grid-template-columns: repeat(2, minmax(0, 1fr)); }} }}
    .ref-card {{
      background: var(--card); border: 1px solid var(--border); border-radius: 12px; overflow: hidden;
    }}
    .ref-card.highlight {{ border: 2px solid var(--dps); }}
    .ref-card img {{ width: 100%; aspect-ratio: 2 / 3; object-fit: cover; display: block; }}
    .ref-cap {{ padding: 10px 12px; font-size: 12.5px; font-weight: 700; display: flex; justify-content: space-between; }}

    .lb {{
      position: fixed; inset: 0; background: rgba(7,11,20,0.93); backdrop-filter: blur(8px);
      display: none; flex-direction: column; z-index: 100;
    }}
    .lb.open {{ display: flex; }}
    .lb-top {{
      display: flex; align-items: center; justify-content: space-between; padding: 12px 20px;
      background: rgba(14,21,36,0.94); border-bottom: 1px solid var(--border); gap: 12px; flex-wrap: wrap;
    }}
    .lb-btn {{
      border: 1px solid rgba(255,255,255,0.2); background: rgba(255,255,255,0.08); color: #fff;
      padding: 6px 12px; border-radius: 8px; font-size: 12px; font-weight: 600; cursor: pointer; text-decoration: none;
    }}
    .lb-main {{ flex: 1; display: flex; align-items: center; justify-content: center; padding: 20px 64px; overflow: auto; }}
    .lb-main img {{ max-width: 90vw; max-height: 78vh; border-radius: 8px; box-shadow: 0 20px 54px rgba(0,0,0,0.5); }}
    .lb-nav {{
      position: fixed; top: 50%; transform: translateY(-50%); width: 44px; height: 56px;
      border-radius: 12px; border: 1px solid rgba(255,255,255,0.22); background: rgba(12,18,32,0.75);
      color: #fff; font-size: 22px; cursor: pointer;
    }}
    .lb-prev {{ left: 14px; }}
    .lb-next {{ right: 14px; }}
    .lb-foot {{
      padding: 12px 20px; background: rgba(14,21,36,0.94); border-top: 1px solid var(--border);
      font-size: 12.5px; color: #cdd9ed;
    }}
    footer {{ margin: 36px 0 42px; color: var(--muted); font-size: 12px; border-top: 1px solid var(--border); padding-top: 18px; }}
    @media (max-width: 680px) {{
      .wrap {{ padding: 0 12px; }}
      header {{ padding: 18px 0 16px; }}
      .grid-5 {{ grid-template-columns: 1fr; gap: 14px; }}
      .lineup-grid {{ grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 10px; }}
      .lb-top {{ padding: 10px 12px; }}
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
      <div class="eyebrow">ASTELLA · OFFENSIVE MAGIC DPS PROPOSALS (1024 × 1536)</div>
      <h1>딜러형(DPS) 양갈래 머리 고서 캐스터 <span>컨셉 시안 5종</span></h1>
      <p class="desc">
        기존 딜러 원화(07 쌍검 암살자 · 10 기공사 · 12 인과술사)의 다크 전투 코트·코르셋·핑거리스 장갑·전투 표정 문법을 학습해,
        공격 마법 화력이 한눈에 드러나는 양갈래 고서 딜러 5종(홍염 · 창뢰 · 빙검 · 심연 · 성광 포격)으로 제작했습니다.
      </p>
    </div>
  </header>

  <main class="wrap">
    <div class="toolbar">
      <div class="tabs">
        <button class="tab active" data-view="five">딜러 5종 한눈에 비교</button>
        <button class="tab" data-view="lineup">기존 딜러 3인(07·10·12)과 조화 비교</button>
      </div>
      <div style="font-size:12px;color:var(--muted);">카드 클릭 → 크게 보기 (←/→ 탐색 · ESC 닫기)</div>
    </div>

    <section id="fiveSection" class="grid-5"></section>

    <section id="lineupSection" class="lineup-section">
      <div class="lineup-controls" id="lineupButtons"></div>
      <div class="lineup-grid" id="lineupGrid"></div>
    </section>

    <footer>
      ASTELLA DPS Twintail Grimoire Caster Proposals · Generated {manifest["generatedAt"]} · 모든 이미지는 HTML 내부에 인라인 내장되어 단독 실행 가능합니다.
    </footer>
  </main>

  <div class="lb" id="lb">
    <div class="lb-top">
      <div><strong id="lbTitle"></strong> <span id="lbTag" style="color:var(--gold);margin-left:8px;font-size:12px;"></span></div>
      <div style="display:flex;gap:8px;">
        <a class="lb-btn" id="lbRaw" href="#" target="_blank" rel="noopener">원본 PNG 열기 ↗</a>
        <button class="lb-btn" id="lbClose">닫기 (ESC)</button>
      </div>
    </div>
    <button class="lb-nav lb-prev" id="lbPrev">‹</button>
    <button class="lb-nav lb-next" id="lbNext">›</button>
    <div class="lb-main" id="lbMain"><img id="lbImg" alt=""></div>
    <div class="lb-foot" id="lbFoot"></div>
  </div>

  <script>
    const DATA = {payload};
    let curLb = -1;
    let curLineup = 0;

    function renderFive() {{
      document.getElementById("fiveSection").innerHTML = DATA.proposals.map((p, idx) => `
        <article class="card">
          <div class="stage" data-open="${{idx}}">
            <img src="${{p.embed}}" alt="${{p.title_ko}}">
            <span class="badge">DPS ${{p.num}}</span>
          </div>
          <div class="card-body">
            <h2 class="card-title">${{p.num}} · ${{p.title_ko}}</h2>
            <div class="card-tag">${{p.tag}}</div>
            <ul class="spec">
              <li><strong>헤어:</strong> ${{p.hair}}</li>
              <li><strong>공격 마법:</strong> ${{p.grimoire}}</li>
              <li><strong>특징:</strong> ${{p.summary}}</li>
            </ul>
          </div>
        </article>
      `).join("");
    }}

    function renderLineup() {{
      document.getElementById("lineupButtons").innerHTML =
        `<span style="font-size:12.5px;color:var(--muted);margin-right:4px;">배치할 시안 선택:</span>` +
        DATA.proposals.map((p, idx) => `
          <button class="tab ${{idx === curLineup ? "active" : ""}}" data-pick="${{idx}}">${{p.num}} · ${{p.title_ko}}</button>
        `).join("");

      const p = DATA.proposals[curLineup];
      const cards = [
        {{ title: "07 · 쌍검 암살자 (기존)", badge: "기존 딜러", embed: DATA.refs[0].embed, hi: false }},
        {{ title: "10 · 기공사 (기존)", badge: "기존 딜러", embed: DATA.refs[1].embed, hi: false }},
        {{ title: "12 · 인과술사 (기존)", badge: "기존 딜러", embed: DATA.refs[2].embed, hi: false }},
        {{ title: `${{p.num}} · ${{p.title_ko}}`, badge: "신규 DPS", embed: p.embed, hi: true }},
      ];
      document.getElementById("lineupGrid").innerHTML = cards.map(c => `
        <div class="ref-card ${{c.hi ? "highlight" : ""}}">
          <img src="${{c.embed}}" alt="${{c.title}}">
          <div class="ref-cap"><span>${{c.title}}</span><span style="color:var(--gold);">${{c.badge}}</span></div>
        </div>
      `).join("");
    }}

    function openLb(idx) {{
      curLb = (idx + DATA.proposals.length) % DATA.proposals.length;
      const p = DATA.proposals[curLb];
      document.getElementById("lbTitle").textContent = `${{p.num}} · ${{p.title_ko}} (${{p.title_en}})`;
      document.getElementById("lbTag").textContent = p.tag;
      document.getElementById("lbImg").src = p.embed;
      document.getElementById("lbRaw").href = p.file;
      document.getElementById("lbFoot").textContent = `헤어: ${{p.hair}} | 팔레트: ${{p.palette}} | 공격 마법: ${{p.grimoire}}`;
      document.getElementById("lb").classList.add("open");
    }}

    document.querySelectorAll("[data-view]").forEach(btn => {{
      btn.addEventListener("click", () => {{
        const v = btn.dataset.view;
        document.querySelectorAll("[data-view]").forEach(b => b.classList.toggle("active", b === btn));
        document.getElementById("fiveSection").style.display = v === "five" ? "grid" : "none";
        document.getElementById("lineupSection").classList.toggle("show", v === "lineup");
      }});
    }});

    document.getElementById("fiveSection").addEventListener("click", (e) => {{
      const s = e.target.closest("[data-open]");
      if (s) openLb(Number(s.dataset.open));
    }});
    document.getElementById("lineupButtons").addEventListener("click", (e) => {{
      const b = e.target.closest("[data-pick]");
      if (b) {{ curLineup = Number(b.dataset.pick); renderLineup(); }}
    }});
    document.getElementById("lbClose").addEventListener("click", () => {{ document.getElementById("lb").classList.remove("open"); curLb = -1; }});
    document.getElementById("lbPrev").addEventListener("click", () => openLb(curLb - 1));
    document.getElementById("lbNext").addEventListener("click", () => openLb(curLb + 1));
    document.getElementById("lbMain").addEventListener("click", (e) => {{ if (e.target.id === "lbMain") {{ document.getElementById("lb").classList.remove("open"); curLb = -1; }} }});
    document.addEventListener("keydown", (e) => {{
      if (curLb < 0) return;
      if (e.key === "Escape") {{ document.getElementById("lb").classList.remove("open"); curLb = -1; }}
      else if (e.key === "ArrowLeft") openLb(curLb - 1);
      else if (e.key === "ArrowRight") openLb(curLb + 1);
    }});

    renderFive();
    renderLineup();
  </script>
</body>
</html>
"""


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    saved_pngs: list[tuple[dict, Path]] = []
    manifest_items = []

    for meta in PROPOSALS:
        src = meta["src_artifact"]
        out_png = OUT_DIR / f"{meta['id']}.png"
        with Image.open(src) as im:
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
            "hair": meta["hair"],
            "palette": meta["palette"],
            "grimoire": meta["grimoire"],
            "summary": meta["summary"],
            "file": out_png.name,
            "sizePx": list(TARGET_SIZE),
            "bytes": out_png.stat().st_size,
            "sha256": sha,
        })
        print(f"Saved {out_png.name}: {out_png.stat().st_size/1024:.1f} KB")

    sheet_path = OUT_DIR / "Preview-DPS-TwintailGrimoire-5Concepts-Sheet.jpg"
    build_contact_sheet(saved_pngs, sheet_path)
    print(f"Saved {sheet_path.name}: {sheet_path.stat().st_size/1024:.1f} KB")

    manifest = {
        "generatedAt": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "project": "ASTELLA",
        "concept": "DPS Twintail Grimoire Caster (5 Proposals)",
        "styleReferences": [
            "Character-Production/ConceptArt-Archive/assets/official-12/07_dual_blade.png",
            "Character-Production/ConceptArt-Archive/assets/official-12/10_machinist.png",
            "Character-Production/ConceptArt-Archive/assets/official-12/12_causality_mage.png",
        ],
        "contactSheet": sheet_path.name,
        "proposals": manifest_items,
    }
    (OUT_DIR / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")

    html_path = OUT_DIR / "index.html"
    html_path.write_text(render_html(manifest, saved_pngs), encoding="utf-8")
    print(f"Saved {html_path.name}: {html_path.stat().st_size/1024:.1f} KB")


if __name__ == "__main__":
    main()
