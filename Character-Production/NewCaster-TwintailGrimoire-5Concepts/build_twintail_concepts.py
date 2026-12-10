#!/usr/bin/env python3
"""
양갈래 고서 캐스터 컨셉 시안 5종 패키징 & 인라인 비교 뷰어 빌더
- 5개 시안을 기존 공식 12인 원화와 동일한 1024x1536 PNG로 정규화 저장
- 5종 가로 비교 시트 (Preview-TwintailGrimoire-5Concepts-Sheet.jpg) 생성
- 기존 캐스터(04 시간술사, 11 성운술사, 12 인과술사)와 화풍 조화 비교가 가능한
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
OUT_DIR = REPO / "Character-Production" / "NewCaster-TwintailGrimoire-5Concepts"
OFFICIAL_DIR = REPO / "Character-Production" / "ConceptArt-Archive" / "assets" / "official-12"
BRAIN_DIR = Path(r"C:\Users\godki\.gemini\antigravity-cli\brain\415c39d1-369e-4690-8fd8-7f17dd18cb86")

TARGET_SIZE = (1024, 1536)

PROPOSALS = [
    {
        "num": "01",
        "id": "01_astral_archivist",
        "title_ko": "성도서관 수석 사서 · 룬 서기관",
        "title_en": "Astral Scriptorium Archivist",
        "tag": "정석 아카데미 · 허니 블론드",
        "hair": "허니 크림 블론드 로우·미들 웨이브 양갈래 + 작은 아이보리 베레모",
        "palette": "크림 화이트 · 딥 사파이어/틸 · 샴페인 골드",
        "grimoire": "남색+금장 성좌 고서를 한 팔에 안고 금빛 깃펜으로 떠오르는 룬 페이지 지휘",
        "summary": "기존 공식 12인 라인업에 가장 자연스럽게 녹아드는 정통 성도서관 서기관 시안. 부츠 커프스의 미니 책 버클과 깃펜 연출이 포인트.",
        "src_artifact": BRAIN_DIR / "01_astral_archivist_1796829475637.jpg",
    },
    {
        "num": "02",
        "id": "02_crimson_seal_keeper",
        "title_ko": "주홍 봉인 마도서 · 금서 관리인",
        "title_en": "Crimson Seal Grimoire Keeper",
        "tag": "고딕 마도학자 · 버건디 하이 트윈테일",
        "hair": "딥 버건디→로즈 핑크 하이 롱 드릴 양갈래 + 검은 리본 & 금열쇠 장식",
        "palette": "아이보리 · 차콜 네이비 · 버건디 크림슨 · 골드",
        "grimoire": "금빛 사슬과 붉은 밀랍 봉인 인장이 감긴 고서가 공중에 펼쳐져 주홍 룬 방출",
        "summary": "기존 12인에 없는 붉은 머리 계열과 도도하고 귀여운 고딕 아카데미 매력. 봉인 사슬과 밀랍 인장 디테일로 개성이 뚜렷함.",
        "src_artifact": BRAIN_DIR / "02_crimson_seal_keeper_1796829513724.jpg",
    },
    {
        "num": "03",
        "id": "03_teal_celestial_arcanist",
        "title_ko": "심해·별빛 서고 · 청록 비술사",
        "title_en": "Teal Celestial Arcanist",
        "tag": "청량 별자리 · 민트 아쿠아",
        "hair": "파스텔 민트→에메랄드 틸 미디엄 양갈래 + 옆머리 땋기 & 초승달 헤어핀",
        "palette": "크림 화이트 · 딥 에메랄드 틸 · 아쿠아 민트 · 골드",
        "grimoire": "에메랄드 보석이 박힌 대형 고서 위에서 아쿠아·골드 별자리 마법진을 그려냄",
        "summary": "기존 12인 로스터에 전혀 없는 청량한 민트/청록 팔레트로 파티 내 시인성이 탁월하며, 별자리·천문 의상 문양이 아스텔라 세계관과 직결됨.",
        "src_artifact": BRAIN_DIR / "03_teal_celestial_arcanist_1796829539725.jpg",
    },
    {
        "num": "04",
        "id": "04_sunlit_parchment_oracle",
        "title_ko": "태양빛 양피지 · 고대 신전 예언자",
        "title_en": "Sunlit Parchment Oracle",
        "tag": "따뜻한 발랄함 · 선셋 피치 숏 양갈래",
        "hair": "따뜻한 살구 피치 오렌지 푹신한 숏~미디엄 양갈래 + 금빛 술 리본",
        "palette": "웜 아이보리 · 테라코타 코랄 · 앰버 골드",
        "grimoire": "태양 문양이 새겨진 고대 양피지 대서적에서 빛의 깃털과 따뜻한 태양빛이 피어오름",
        "summary": "발랄하고 따뜻한 에너지를 주는 숏 양갈래 실루엣. 허리 양피지 두루마리 주머니와 태양 버클 부츠로 친근하고 밝은 캐스터 이미지 구축.",
        "src_artifact": BRAIN_DIR / "04_sunlit_parchment_oracle_1796829468265.jpg",
    },
    {
        "num": "05",
        "id": "05_midnight_storybook_enchanter",
        "title_ko": "밤하늘 몽환 동화 · 야행 서술사",
        "title_en": "Midnight Storybook Enchanter",
        "tag": "몽환 동화 · 울트라 롱 양갈래 & 작은 마녀모자",
        "hair": "문실버 스카이 블루→연보라 울트라 롱 웨이브 양갈래 + 기울어진 작은 마녀모자",
        "palette": "미드나잇 네이비 · 크림 화이트 · 스타 골드 · 스카이 라벤더",
        "grimoire": "옆 공중에 스스로 떠서 펼쳐진 동화 고서에서 금빛 종이별과 빛의 나비가 솟아오름",
        "summary": "작은 마녀모자 + 발목까지 흐르는 초장발 양갈래 + 허리 미니 랜턴 조합. 판타지 동화 감성과 마법사 정체성이 가장 몽환적으로 표현된 시안.",
        "src_artifact": BRAIN_DIR / "05_midnight_storybook_enchanter_v3_1796829595603.jpg",
    },
]

EXISTING_REFS = [
    ("04", "시간술사 (기존)", OFFICIAL_DIR / "04_chronomancer.png"),
    ("11", "성운술사 (기존)", OFFICIAL_DIR / "11_nebula_mage.png"),
    ("12", "인과술사 (기존)", OFFICIAL_DIR / "12_causality_mage.png"),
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


def to_data_uri(img_path: Path, max_dim: int = 960, quality: int = 86) -> str:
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

    canvas = Image.new("RGB", (total_w, total_h), (244, 241, 234))
    draw = ImageDraw.Draw(canvas)

    # Top bar
    draw.rectangle([0, 0, total_w, 86], fill=(20, 34, 58))
    f_title = load_font(34, bold=True)
    f_sub = load_font(18, bold=False)
    f_num = load_font(22, bold=True)
    f_name = load_font(20, bold=True)
    f_tag = load_font(15, bold=False)

    draw.text((pad, 18), "ASTELLA · 양갈래 머리 고서 캐스터 컨셉 시안 5종", fill=(244, 236, 218), font=f_title)
    draw.text((pad, 58), "기존 공식 12인 원화 화풍·비율(1024×1536)·코발트 배경·청키 부츠 문법 통일 비교 시트", fill=(186, 200, 224), font=f_sub)

    for idx, (meta, png_path) in enumerate(saved_pngs):
        x = pad + idx * (card_w + gap)
        y = header_h
        with Image.open(png_path) as im:
            thumb = im.convert("RGB").resize((card_w, card_h), Image.Resampling.LANCZOS)
        canvas.paste(thumb, (x, y))
        draw.rectangle([x, y, x + card_w - 1, y + card_h - 1], outline=(205, 198, 182), width=2)

        # Label below card
        ly = y + card_h + 12
        draw.text((x, ly), f"{meta['num']}  {meta['title_ko']}", fill=(28, 40, 62), font=f_name)
        draw.text((x, ly + 30), meta["tag"], fill=(116, 94, 48), font=f_tag)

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
    for num, name, rpath in EXISTING_REFS:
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
  <title>ASTELLA — 양갈래 고서 캐스터 컨셉 시안 5종</title>
  <style>
    :root {{
      --bg: #0c1220;
      --elev: #131d32;
      --card: #17243d;
      --ink: #eef2f9;
      --muted: #9babc7;
      --gold: #dfc488;
      --border: rgba(255,255,255,0.1);
      --font: 'Pretendard', 'Malgun Gothic', 'Apple SD Gothic Neo', system-ui, sans-serif;
    }}
    * {{ box-sizing: border-box; }}
    body {{ margin: 0; background: var(--bg); color: var(--ink); font-family: var(--font); font-size: 14px; line-height: 1.55; }}
    .wrap {{ max-width: 1680px; margin: 0 auto; padding: 0 26px; }}
    header {{
      background: linear-gradient(135deg, #101c36 0%, #192b4e 100%);
      border-bottom: 1px solid rgba(223,196,136,0.28);
      padding: 26px 0 22px;
    }}
    .eyebrow {{ font-size: 11px; letter-spacing: 0.2em; color: var(--gold); margin-bottom: 6px; }}
    h1 {{ margin: 0; font-size: clamp(22px, 2.6vw, 32px); font-weight: 700; }}
    h1 span {{ color: var(--gold); }}
    .desc {{ margin: 8px 0 0; color: #c4cfe2; max-width: 820px; font-size: 13px; }}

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
      box-shadow: 0 14px 32px rgba(0,0,0,0.32);
      transition: transform 0.15s ease, border-color 0.15s ease;
    }}
    .card:hover {{ transform: translateY(-3px); border-color: rgba(223,196,136,0.6); }}
    .stage {{
      position: relative; aspect-ratio: 2 / 3; background: #2e76e5; cursor: zoom-in; overflow: hidden;
    }}
    .stage img {{ width: 100%; height: 100%; object-fit: cover; display: block; }}
    .badge {{
      position: absolute; top: 10px; left: 10px;
      background: rgba(12,18,32,0.82); color: #f4e1b6; border: 1px solid rgba(223,196,136,0.45);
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
    .ref-card.highlight {{ border: 2px solid var(--gold); }}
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
      <div class="eyebrow">ASTELLA · NEW PLAYABLE CASTER PROPOSALS (1024 × 1536)</div>
      <h1>양갈래 머리 고서 캐스터 <span>컨셉 시안 5종</span></h1>
      <p class="desc">
        기존 공식 12인 원화(04 시간술사 · 11 성운술사 · 12 인과술사 등)의 화풍, 5.3등신 비율, 코발트 블루 배경, 눈동자 별빛, 청키 부츠 문법을 학습해 제작한 신규 캐스터 시안 5종입니다.
      </p>
    </div>
  </header>

  <main class="wrap">
    <div class="toolbar">
      <div class="tabs">
        <button class="tab active" data-view="five">5종 한눈에 비교</button>
        <button class="tab" data-view="lineup">기존 캐스터 3인(04·11·12)과 조화 비교</button>
      </div>
      <div style="font-size:12px;color:var(--muted);">카드 클릭 → 크게 보기 (←/→ 탐색 · ESC 닫기)</div>
    </div>

    <section id="fiveSection" class="grid-5"></section>

    <section id="lineupSection" class="lineup-section">
      <div class="lineup-controls" id="lineupButtons"></div>
      <div class="lineup-grid" id="lineupGrid"></div>
    </section>

    <footer>
      ASTELLA New Caster Concept Proposals · Generated {manifest["generatedAt"]} · 모든 이미지는 HTML 내부에 인라인 내장되어 단독 실행 가능합니다.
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
            <span class="badge">시안 ${{p.num}}</span>
          </div>
          <div class="card-body">
            <h2 class="card-title">${{p.num}} · ${{p.title_ko}}</h2>
            <div class="card-tag">${{p.tag}}</div>
            <ul class="spec">
              <li><strong>헤어:</strong> ${{p.hair}}</li>
              <li><strong>고서:</strong> ${{p.grimoire}}</li>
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
          <button class="tab ${{idx === curLineup ? "active" : ""}}" data-pick="${{idx}}">${{p.num}} · ${{p.title_ko.split(" · ")[0]}}</button>
        `).join("");

      const p = DATA.proposals[curLineup];
      const cards = [
        {{ title: "04 · 시간술사 (기존)", badge: "기존 공식", embed: DATA.refs[0].embed, hi: false }},
        {{ title: "11 · 성운술사 (기존)", badge: "기존 공식", embed: DATA.refs[1].embed, hi: false }},
        {{ title: "12 · 인과술사 (기존)", badge: "기존 공식", embed: DATA.refs[2].embed, hi: false }},
        {{ title: `${{p.num}} · ${{p.title_ko}}`, badge: "신규 시안", embed: p.embed, hi: true }},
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
      document.getElementById("lbFoot").textContent = `헤어: ${{p.hair}} | 팔레트: ${{p.palette}} | 고서: ${{p.grimoire}}`;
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

    sheet_path = OUT_DIR / "Preview-TwintailGrimoire-5Concepts-Sheet.jpg"
    build_contact_sheet(saved_pngs, sheet_path)
    print(f"Saved {sheet_path.name}: {sheet_path.stat().st_size/1024:.1f} KB")

    manifest = {
        "generatedAt": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "project": "ASTELLA",
        "concept": "Twintail Grimoire Caster (5 Proposals)",
        "styleReferences": [
            "Character-Production/ConceptArt-Archive/assets/official-12/04_chronomancer.png",
            "Character-Production/ConceptArt-Archive/assets/official-12/11_nebula_mage.png",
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
