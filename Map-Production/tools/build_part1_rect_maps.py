"""
Astella Part 1 — 3/4 Top-Down Straight Rectangular + Large Monumental Tile Boss Arenas (Stages 1~6)
Style A (Clean Stained-Glass Cathedral · Party8 Unified · #211b2b outlines)
Preserves Sanctuary of Dawn (Lobby) untouched & preserves all existing isometric diamond packs!

Outputs:
  Map-Production/Part1-Rect-LargeTile-StyleA/
    - Raw/rect_stage{1..6}.jpg
    - Native-960x600/rect_stage{1..6}.png   (960x600, 16:10, PPU=16, crisp cel-quantized)
    - Astella2D-Rect-Export/rect_stage{1..6}.png + iso_lobby.png + rect-map-manifest.json
    - Preview-Part1-Rect-LargeTile-6Stages.png (3x2 showcase with 1:1 Party8 heroes & confirmed bosses)
    - index.html (Interactive gallery with instant Rectangle Large-Tile <-> Isometric Diamond toggle!)
  Plus root convenience copy:
    - <repo_root>/맵_파트1_직사각형_큰타일_비교갤러리.html
"""
from __future__ import annotations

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
ISO_NAT_DIR = REPO_ROOT / "Map-Production" / "Part1-AllMaps-StyleA" / "Native-960x600"

OUT_ROOT = REPO_ROOT / "Map-Production" / "Part1-Rect-LargeTile-StyleA"
RAW_DIR = OUT_ROOT / "Raw"
NAT_DIR = OUT_ROOT / "Native-960x600"
EXPORT_DIR = OUT_ROOT / "Astella2D-Rect-Export"
SHEET_PATH = OUT_ROOT / "Preview-Part1-Rect-LargeTile-6Stages.png"
HTML_PATHS = [
    OUT_ROOT / "index.html",
    REPO_ROOT / "맵_파트1_직사각형_큰타일_비교갤러리.html",
]

RECT_STAGES = [
    {
        "id": "rect_stage1_village_square",
        "export_name": "rect_stage1",
        "iso_id": "01_stage1_village_square",
        "key": "stage1",
        "stage_tag": "Stage 1 · 8×4 대형 타일",
        "title": "마을 광장",
        "en": "Village Square",
        "boss_title": "마을 수호 석상 → 고대 봉쇄 거신",
        "tile_grid": "8×4 대형 석재 슬래브",
        "raw_src": BRAIN_DIR / "rect_stage1_large_tiles_1797924505469.jpg",
        "rect_box": [162, 184, 798, 464],
        "story": "4개 모서리 온전 보존 직사각형 · 8×4 대형 슬레이트 석재 바닥 · 황금 봉인 균열 성벽 · 4모서리 오벨리스크 · 북쪽 성문 & 남쪽 진입로",
        "gimmick_desc": "방패 충격파 정십자 · 중심 원→외곽 도넛 · [카운터] 성문 쇄도 · 70%/25% 봉쇄 석벽 균열 파쇄",
        "center": (480, 326),
        "bosses_normal": [("s1_normal", 480, 306, False)],
        "bosses_hard": [("s1_hard", 480, 310, False)],
        "heroes": [
            ("guardian", 376, 356, False),
            ("lance", 584, 356, True),
            ("chrono", 310, 412, False),
            ("nebula", 650, 412, True),
        ],
    },
    {
        "id": "rect_stage2_glasshouse",
        "export_name": "rect_stage2",
        "iso_id": "02_stage2_glasshouse",
        "key": "stage2",
        "stage_tag": "Stage 2 · 8×4 대형 유리",
        "title": "기억의 유리 온실",
        "en": "Glasshouse of Memory",
        "boss_title": "플로라 기어 → 황금 태엽 거미여왕",
        "tile_grid": "8×4 대형 스모크 유리 패널",
        "raw_src": BRAIN_DIR / "rect_stage2_glasshouse_1797923967669.jpg",
        "rect_box": [208, 186, 752, 416],
        "story": "4개 모서리 온전 보존 직사각형 · 8×4 대형 유리 바닥 아래 발광 푸른 뿌리 & 중앙 황동 나침반 · 외곽 푸른 헌화 · 우상단 이리스 발코니",
        "gimmick_desc": "시곗바늘 반면 가위질 · 기생 태엽 덩굴(12m 절단) · 50% 이리스 씨앗 투척 청록 안전지대 2곳",
        "center": (480, 302),
        "bosses_normal": [("s2_normal", 480, 294, False)],
        "bosses_hard": [("s2_hard", 480, 298, False)],
        "heroes": [
            ("guardian", 386, 332, False),
            ("lance", 574, 332, True),
            ("chrono", 326, 382, False),
            ("nebula", 634, 382, True),
        ],
    },
    {
        "id": "rect_stage3_bell_tower",
        "export_name": "rect_stage3",
        "iso_id": "03_stage3_bell_tower",
        "key": "stage3",
        "stage_tag": "Stage 3 · 8×5 대형 석재",
        "title": "침묵의 종루",
        "en": "Bell Tower of Silence",
        "boss_title": "울리지 않는 대종 캄파넬라 → 천문 오르간종",
        "tile_grid": "8×5 대형 고딕 석재 슬래브",
        "raw_src": BRAIN_DIR / "rect_stage3_bell_tower_1797924107297.jpg",
        "rect_box": [174, 160, 786, 476],
        "story": "4개 모서리 온전 보존 직사각형 · 8×5 대형 슬레이트 바닥 · 4사분면 황금 공명판(I~IV) · 푸른 원정대 망토 & 청동 사슬 · 남쪽 계단 & 북쪽 천공교",
        "gimmick_desc": "침묵의 조율(I→II→III→IV 공명판 순차 밟기) · [카운터] 사슬 폭주 · 40% 강제 타종 무력화",
        "center": (480, 318),
        "bosses_normal": [("s3_normal", 480, 308, False)],
        "bosses_hard": [("s3_hard", 480, 312, False)],
        "heroes": [
            ("guardian", 374, 348, False),
            ("lance", 586, 348, True),
            ("chrono", 308, 412, False),
            ("nebula", 652, 412, True),
        ],
    },
    {
        "id": "rect_stage4_opera_theater",
        "export_name": "rect_stage4",
        "iso_id": "04_stage4_opera_theater",
        "key": "stage4",
        "stage_tag": "Stage 4 · 8×4 대형 대리석",
        "title": "버려진 오페라 극장",
        "en": "Abandoned Opera Theater",
        "boss_title": "기억의 인형사 마리오네트 → 각성 4손 대역인형",
        "tile_grid": "8×4 대형 체크 대리석 슬래브",
        "raw_src": BRAIN_DIR / "rect_stage4_opera_theater_1797924179970.jpg",
        "rect_box": [212, 184, 748, 418],
        "story": "4개 모서리 온전 보존 직사각형 · 8×4 대형 저대비 체크 대리석 무대 · 북쪽 인형극 무대 & 검붉은 커튼 · 남쪽 레드카펫 계단 · 마네킹 관객석",
        "gimmick_desc": "배역 지정(등 뒤 황금 실 파괴 구출) · 추적 조명 산개 · 30% 과거 인형극 무력화 & 관리자 방화벽",
        "center": (480, 302),
        "bosses_normal": [("s4_normal", 480, 294, False)],
        "bosses_hard": [("s4_hard", 480, 298, False)],
        "heroes": [
            ("guardian", 386, 336, False),
            ("lance", 574, 336, True),
            ("chrono", 326, 386, False),
            ("nebula", 634, 386, True),
        ],
    },
    {
        "id": "rect_stage5_courthouse",
        "export_name": "rect_stage5",
        "iso_id": "05_stage5_courthouse",
        "key": "stage5",
        "stage_tag": "Stage 5 · 8×5 대형 대리석",
        "title": "성채 재판소",
        "en": "Citadel Courthouse",
        "boss_title": "죄업의 천칭 유스티티아 → 대성당 아치날개 군주",
        "tile_grid": "8×5 대형 대리석 + 좌/우 천칭 분할",
        "raw_src": BRAIN_DIR / "rect_stage5_courthouse_clean_1797924452816.jpg",
        "rect_box": [178, 250, 782, 476],
        "story": "4개 모서리 온전 보존 직사각형 · 8×5 대형 석재 바닥 · 수직 중앙 경계선(X=0) & 좌/우 대칭 천칭 · 북쪽 판사석 & 6인 배심원 · 남쪽 법전",
        "gimmick_desc": "수평 심판(좌/우 천칭 질량 합계 일치 · 중앙 띠 금지) · [카운터] 집행 돌진 · 35% 판결문 무력화",
        "center": (480, 362),
        "bosses_normal": [("s5_normal", 480, 334, False)],
        "bosses_hard": [("s5_hard", 480, 338, False)],
        "heroes": [
            ("guardian", 330, 366, False),
            ("chrono", 376, 424, False),
            ("lance", 630, 366, True),
            ("nebula", 584, 424, True),
        ],
    },
    {
        "id": "rect_stage6_clocktower_gate",
        "export_name": "rect_stage6",
        "iso_id": "06_stage6_clocktower_gate",
        "key": "stage6",
        "stage_tag": "Stage 6 · 8×4 대형 석재",
        "title": "시계탑 정문",
        "en": "Clocktower Main Gate",
        "boss_title": "쌍둥이 문지기 야누스 알파 & 오메가 (공유 HP)",
        "tile_grid": "8×4 대형 천문 석재 슬래브",
        "raw_src": BRAIN_DIR / "rect_stage6_clocktower_gate_1797924285977.jpg",
        "rect_box": [176, 304, 784, 476],
        "story": "4개 모서리 온전 보존 직사각형(상단 M자 절단 완전 제거) · 천구 아밀러리 대시계 성채(측면 육교 없음) · 3줄 붉은 봉인 사슬 · 4말뚝 · 남쪽 계단",
        "gimmick_desc": "60% 네 말뚝 4인 동시 당기기(2초 겹침) · 쌍둥이 푸른 더블 카운터(서로 다른 2인 정면 차단)",
        "center": (480, 388),
        "bosses_normal": [
            ("s6_alpha_normal", 408, 376, False),
            ("s6_omega_normal", 552, 376, True),
        ],
        "bosses_hard": [
            ("s6_alpha_hard", 404, 382, False),
            ("s6_omega_hard", 556, 382, True),
        ],
        "heroes": [
            ("guardian", 346, 420, False),
            ("lance", 614, 420, True),
            ("chrono", 434, 456, False),
            ("nebula", 526, 456, True),
        ],
    },
]


def build_showcase_sheet(native_maps: dict[str, Image.Image], heroes: dict, bosses: dict) -> None:
    f_title = m7.load_font(27, bold=True)
    f_sub = m7.load_font(14.5, bold=False)
    f_card = m7.load_font(16.5, bold=True)
    f_tag = m7.load_font(12.5, bold=True)
    f_sm = m7.load_font(12.5, bold=False)

    pad = 24
    gap = 20
    cw, ch = 720, 450
    foot_h = 68
    card_h = ch + foot_h + 40

    W = pad * 2 + cw * 2 + gap
    top_h = 94
    H = top_h + 3 * (card_h + gap) + 12

    sheet = Image.new("RGBA", (W, H), (14, 13, 23, 255))
    d = ImageDraw.Draw(sheet)

    d.text(
        (pad, 16),
        "ASTELLA PART 1 · 3/4 탑다운 정면 직사각형 × 대형 타일 보스 전장 6종 (시안 A 통일)",
        fill=(246, 214, 124, 255),
        font=f_title,
    )
    d.text(
        (pad, 52),
        "여명의 성소(기존 마름모 유지) 제외 Stage 1~6 전체 · 4개 모서리 온전 보존 직사각형 · 8×4 / 8×5 대형 타일 · 960×600 (PPU 16) · Party8 1:1 실배치",
        fill=(182, 198, 232, 255),
        font=f_sub,
    )

    for idx, m in enumerate(RECT_STAGES):
        r, c = divmod(idx, 2)
        x0 = pad + c * (cw + gap)
        y0 = top_h + r * (card_h + gap)

        d.rounded_rectangle([x0, y0, x0 + cw, y0 + card_h], radius=12, fill=(23, 22, 37, 255), outline=(109, 242, 180, 210), width=2)
        tag_w = int(d.textlength(m["stage_tag"], font=f_tag)) + 18
        d.rounded_rectangle([x0 + 12, y0 + 8, x0 + 12 + tag_w, y0 + 32], radius=6, fill=(109, 242, 180, 255))
        d.text((x0 + 21, y0 + 11), m["stage_tag"], fill=(12, 28, 20, 255), font=f_tag)

        tx = x0 + 22 + tag_w
        title_str = f"{m['title']} ({m['en']})"
        title_fit = m7.fit_text(d, title_str, f_card, cw - (tx - x0) - 210)
        d.text((tx, y0 + 9), title_fit, fill=(248, 246, 254, 255), font=f_card)

        avail_bw = max(110, (x0 + cw - 14) - (tx + d.textlength(title_fit, font=f_card) + 14))
        boss_lbl = m7.fit_text(d, m["boss_title"], f_sm, avail_bw)
        d.text((x0 + cw - d.textlength(boss_lbl, font=f_sm) - 14, y0 + 12), boss_lbl, fill=(244, 202, 96, 255), font=f_sm)

        comp = m7.composite_map(native_maps[m["id"]], m, heroes, bosses, hard=False)
        thumb = comp.resize((cw - 4, ch), Image.Resampling.LANCZOS)
        sheet.paste(thumb, (x0 + 2, y0 + 38))

        fy = y0 + 38 + ch + 8
        d.text((x0 + 14, fy), m7.fit_text(d, f"구조 · {m['story']}", f_sm, cw - 28), fill=(218, 222, 242, 255), font=f_sm)
        d.text((x0 + 14, fy + 24), m7.fit_text(d, f"기믹 · {m['gimmick_desc']}", f_sm, cw - 28), fill=(118, 232, 186, 255), font=f_sm)
        d.text((x0 + 14, fy + 46), f"Export: {m['export_name']}.png  |  타일: {m['tile_grid']}  |  960×600 · PPU 16", fill=(146, 152, 188, 255), font=f_sm)

    sheet.convert("RGB").save(SHEET_PATH, format="PNG", optimize=True)
    print(f"Saved Rect 6-Stage Showcase Sheet: {SHEET_PATH} ({W}x{H})")


def pil_to_webp_uri(im: Image.Image, quality: int = 92) -> str:
    import base64, io
    buf = io.BytesIO()
    im.save(buf, format="WEBP", quality=quality, method=6)
    return "data:image/webp;base64," + base64.b64encode(buf.getvalue()).decode("ascii")


def build_html_gallery(
    rect_maps: dict[str, Image.Image],
    iso_maps: dict[str, Image.Image],
    heroes: dict[str, Image.Image],
    bosses: dict[str, tuple[Image.Image, int, int]],
) -> None:
    payload = {
        "stages": [{k: v for k, v in m.items() if k != "raw_src"} for m in RECT_STAGES],
        "rectUris": {k: pil_to_webp_uri(im, quality=92) for k, im in rect_maps.items()},
        "isoUris": {k: pil_to_webp_uri(im, quality=88) for k, im in iso_maps.items()},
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
<title>ASTELLA PART 1 · 직사각형 대형 타일 6종 & 마름모 비교 갤러리</title>
<style>
  :root {{
    --bg:#0e0d17; --panel:#161524; --card:#1d1c30; --border:#353258;
    --gold:#f4ca60; --mint:#6df2b4; --violet:#c89bff; --cyan:#67d8ff; --rose:#ff7c94;
    --text:#f4f3fc; --muted:#a6a7c8;
  }}
  * {{ box-sizing:border-box; }}
  html, body {{ margin:0; padding:0; max-width:100%; overflow-x:clip; background:var(--bg); color:var(--text); font-family:"Pretendard","Malgun Gothic",sans-serif; line-height:1.45; }}
  header {{ position:sticky; top:0; z-index:40; background:rgba(14,13,23,0.96); backdrop-filter:blur(10px); border-bottom:1px solid var(--border); padding:12px 16px; }}
  .wrap {{ max-width:1620px; margin:0 auto; }}
  .hdr-top {{ display:flex; flex-wrap:wrap; align-items:center; justify-content:space-between; gap:10px; }}
  h1 {{ margin:0; font-size:clamp(16px,2vw,22px); color:var(--mint); }}
  .sub {{ font-size:12px; color:var(--muted); margin-top:2px; }}
  .toolbar {{ display:flex; flex-wrap:wrap; gap:8px; align-items:center; margin-top:10px; padding-top:10px; border-top:1px solid rgba(255,255,255,0.07); }}
  .grp {{ display:flex; flex-wrap:wrap; align-items:center; gap:5px; margin-right:10px; }}
  .grp-lbl {{ font-size:11px; color:var(--muted); font-weight:700; margin-right:2px; }}
  .btn {{ background:#23213a; color:var(--text); border:1px solid #3f3b64; border-radius:8px; padding:5px 10px; font-size:12px; cursor:pointer; }}
  .btn:hover {{ border-color:#8278c2; background:#2d2a49; }}
  .btn.active {{ background:var(--gold); color:#161321; border-color:var(--gold); font-weight:800; }}
  .btn.active-mint {{ background:var(--mint); color:#0a2016; border-color:var(--mint); font-weight:800; }}
  .btn.active-violet {{ background:var(--violet); color:#1a1029; border-color:var(--violet); font-weight:800; }}
  .btn.active-rose {{ background:var(--rose); color:#260a12; border-color:var(--rose); font-weight:800; }}
  .btn.active-cyan {{ background:var(--cyan); color:#091d28; border-color:var(--cyan); font-weight:800; }}
  main {{ max-width:1620px; margin:0 auto; padding:16px; }}
  .grid-2 {{ display:grid; grid-template-columns:repeat(2,minmax(0,1fr)); gap:16px; }}
  .grid-1 {{ display:grid; grid-template-columns:1fr; gap:18px; }}
  @media (max-width:1080px) {{ .grid-2 {{ grid-template-columns:1fr; }} }}
  .card {{ background:var(--card); border:1px solid var(--border); border-radius:14px; overflow:hidden; display:flex; flex-direction:column; }}
  .card:hover {{ border-color:rgba(109,242,180,0.8); }}
  .card-hdr {{ padding:11px 14px; display:flex; flex-wrap:wrap; align-items:center; justify-content:space-between; gap:8px; border-bottom:1px solid rgba(255,255,255,0.07); }}
  .pill {{ font-size:11px; font-weight:800; padding:3px 9px; border-radius:999px; background:var(--mint); color:#0b2218; }}
  .pill-iso {{ background:var(--violet); color:#191026; }}
  .canvas-pair {{ display:grid; grid-template-columns:1fr 1fr; gap:2px; background:#090810; }}
  .canvas-wrap {{ background:#090810; cursor:zoom-in; display:flex; justify-content:center; align-items:center; position:relative; }}
  .pair-tag {{ position:absolute; top:8px; left:8px; z-index:4; font-size:11px; font-weight:800; padding:2px 8px; border-radius:6px; background:rgba(14,13,23,0.88); border:1px solid rgba(255,255,255,0.2); }}
  canvas.map-cv {{ width:100%; height:auto; display:block; image-rendering:pixelated; image-rendering:crisp-edges; }}
  .grid-1 .single-wrap canvas.map-cv {{ width:auto; max-width:100%; }}
  .card-foot {{ padding:11px 14px; display:flex; flex-direction:column; gap:5px; font-size:12.5px; }}
  .story {{ color:#d5d7f0; }}
  .gimmick {{ color:var(--mint); font-size:12px; }}
  .meta {{ font-size:11px; color:var(--muted); display:flex; justify-content:space-between; flex-wrap:wrap; gap:8px; }}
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
        <h1>ASTELLA PART 1 · 정면 직사각형 × 대형 타일 보스 전장 6종 (마름모 비교 지원)</h1>
        <div class="sub">여명의 성소(기존 마름모 유지) 제외 Stage 1~6 · 4개 모서리 온전 보존 · 8×4 / 8×5 대형 타일 · 960×600 (PPU 16) · Party8 1:1 실배치</div>
      </div>
      <div class="grp">
        <button class="btn active-mint" id="modeRect" onclick="setDisplayMode('rect')">직사각형 대형 타일 (2열)</button>
        <button class="btn" id="modeCompare" onclick="setDisplayMode('compare')">직사각형 ↔ 마름모 나란히 비교</button>
        <button class="btn" id="modeSingle" onclick="setDisplayMode('single')">1열 원배율 (960×600)</button>
      </div>
    </div>
    <div class="toolbar">
      <div class="grp">
        <span class="grp-lbl">스테이지</span>
        <button class="btn active" data-stage="all" onclick="setFilter('all')">전체 6스테이지</button>
        <button class="btn" data-stage="stage1" onclick="setFilter('stage1')">S1 광장</button>
        <button class="btn" data-stage="stage2" onclick="setFilter('stage2')">S2 온실</button>
        <button class="btn" data-stage="stage3" onclick="setFilter('stage3')">S3 종루</button>
        <button class="btn" data-stage="stage4" onclick="setFilter('stage4')">S4 극장</button>
        <button class="btn" data-stage="stage5" onclick="setFilter('stage5')">S5 재판소</button>
        <button class="btn" data-stage="stage6" onclick="setFilter('stage6')">S6 정문</button>
      </div>
      <div class="grp">
        <span class="grp-lbl">1:1 인게임 검증</span>
        <button class="btn active-mint" id="togHeroes" onclick="toggleOpt('heroes')">파티 4인 (37px)</button>
        <button class="btn active-violet" id="togBoss" onclick="toggleOpt('boss')">보스 표시</button>
        <button class="btn" id="togHard" onclick="toggleOpt('hard')">하드 각성 (128px)</button>
        <button class="btn active-cyan" id="togTelegraph" onclick="toggleOpt('telegraph')">직사각형 장판 · 기믹</button>
        <button class="btn" id="togBox" onclick="toggleOpt('box')">4모서리 사각 경계선</button>
      </div>
    </div>
  </div>
</header>
<main><div id="root"></div></main>

<div class="modal" id="modal">
  <div class="modal-bar">
    <strong id="modalTitle" style="color:var(--mint);font-size:15px;"></strong>
    <div style="display:flex;gap:6px;flex-wrap:wrap;align-items:center;">
      <button class="btn" onclick="stepModal(-1)">◀ 이전 <span class="kbd">←</span></button>
      <button class="btn" onclick="stepModal(1)">다음 ▶ <span class="kbd">→</span></button>
      <button class="btn active-mint" id="modalToggleFmt" onclick="toggleModalFormat()">직사각형↔마름모 <span class="kbd">C</span></button>
      <button class="btn" onclick="toggleOpt('hard')">노멀↔하드 <span class="kbd">H</span></button>
      <button class="btn" onclick="toggleOpt('telegraph')">장판 <span class="kbd">T</span></button>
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
const state = {{
  filter: 'all',
  displayMode: 'rect',
  heroes: true,
  boss: true,
  hard: false,
  telegraph: true,
  box: false,
  modalIdx: -1,
  modalFmt: 'rect',
  scale: 1.25,
}};
const cache = {{ rect:{{}}, iso:{{}}, heroes:{{}}, bosses:{{}} }};
const load = s => new Promise(r => {{ const i=new Image(); i.onload=()=>r(i); i.src=s; }});

async function init() {{
  const tasks = [];
  for (const [k,v] of Object.entries(DATA.rectUris)) tasks.push(load(v).then(i=>cache.rect[k]=i));
  for (const [k,v] of Object.entries(DATA.isoUris)) tasks.push(load(v).then(i=>cache.iso[k]=i));
  for (const [k,v] of Object.entries(DATA.heroUris)) tasks.push(load(v).then(i=>cache.heroes[k]=i));
  for (const [k,v] of Object.entries(DATA.bossUris)) tasks.push(load(v).then(i=>cache.bosses[k]=i));
  await Promise.all(tasks);
  render();
}}

function ellipse(ctx,cx,cy,rx,ry,fill,stroke,lw=2) {{
  ctx.save(); ctx.beginPath(); ctx.ellipse(cx,cy,rx,ry,0,0,Math.PI*2);
  if(fill){{ctx.fillStyle=fill;ctx.fill();}} if(stroke){{ctx.strokeStyle=stroke;ctx.lineWidth=lw;ctx.stroke();}} ctx.restore();
}}

function drawRectTelegraphs(ctx, m) {{
  const [x1,y1,x2,y2] = m.rect_box;
  const cx = (x1+x2)/2, cy = (y1+y2)/2, w = x2-x1, h = y2-y1;
  ctx.save();
  if (m.key === 'stage1') {{
    // Axis-aligned Shield Shockwave Cross + Center Circle + Gold Counter
    ctx.fillStyle = 'rgba(235,52,68,0.22)'; ctx.strokeStyle = 'rgba(255,100,110,0.88)'; ctx.lineWidth = 2;
    ctx.fillRect(x1, cy - 22, w, 44); ctx.strokeRect(x1, cy - 22, w, 44);
    ctx.fillRect(cx - 32, y1, 64, h); ctx.strokeRect(cx - 32, y1, 64, h);
    ellipse(ctx, cx, cy, 78, 52, 'rgba(235,52,68,0.22)', 'rgba(255,105,112,0.92)', 2);
    ellipse(ctx, cx, cy + 48, 36, 22, 'rgba(244,202,96,0.25)', 'rgba(255,224,112,0.96)', 2.5);
  }} else if (m.key === 'stage2') {{
    // Right-half Scissor Cleave + 2 Cyan Iris Safe Zones + Vine Tether
    ctx.fillStyle = 'rgba(235,52,68,0.22)'; ctx.strokeStyle = 'rgba(255,100,110,0.88)'; ctx.lineWidth = 2;
    ctx.fillRect(cx, y1, w/2, h); ctx.strokeRect(cx, y1, w/2, h);
    ellipse(ctx, cx - w*0.26, cy, 48, 30, 'rgba(72,240,255,0.28)', 'rgba(130,250,255,0.96)', 2.5);
    ellipse(ctx, cx + w*0.26, cy, 48, 30, 'rgba(72,240,255,0.28)', 'rgba(130,250,255,0.96)', 2.5);
    const h0 = m.heroes[0], h1 = m.heroes[1];
    ctx.strokeStyle = '#f4ca60'; ctx.lineWidth = 2.5; ctx.setLineDash([6,4]);
    ctx.beginPath(); ctx.moveTo(h0[1], h0[2]-14); ctx.lineTo(h1[1], h1[2]-14); ctx.stroke();
  }} else if (m.key === 'stage3') {{
    const pts = [[x1+w*0.22, y1+h*0.26, true], [x1+w*0.78, y1+h*0.26, false], [x1+w*0.78, y1+h*0.74, false], [x1+w*0.22, y1+h*0.74, false]];
    for (const [px,py,act] of pts) ellipse(ctx, px, py, 44, 28, act?'rgba(244,202,96,0.34)':'rgba(109,242,180,0.18)', act?'#ffe070':'#6df2b4', 2.5);
    ellipse(ctx, cx, cy, 74, 48, 'rgba(176,104,255,0.22)', 'rgba(210,152,255,0.95)', 2.5);
  }} else if (m.key === 'stage4') {{
    ctx.fillStyle = 'rgba(235,52,68,0.22)'; ctx.strokeStyle = 'rgba(255,100,110,0.88)'; ctx.lineWidth = 2;
    ctx.fillRect(x1, y1, w/2, h); ctx.strokeRect(x1, y1, w/2, h);
    for (const [,hx,hy] of m.heroes) ellipse(ctx, hx, hy, 28, 18, 'rgba(244,202,96,0.20)', 'rgba(255,216,104,0.92)', 2);
    ctx.strokeStyle = 'rgba(103,216,255,0.96)'; ctx.lineWidth = 4;
    ctx.beginPath(); ctx.moveTo(cx - 88, y1 - 8); ctx.lineTo(cx + 88, y1 - 8); ctx.stroke();
  }} else if (m.key === 'stage5') {{
    ctx.fillStyle = 'rgba(103,216,255,0.14)'; ctx.strokeStyle = 'rgba(130,225,255,0.88)'; ctx.lineWidth = 2;
    ctx.fillRect(x1 + 4, y1 + 4, w/2 - 14, h - 8); ctx.strokeRect(x1 + 4, y1 + 4, w/2 - 14, h - 8);
    ctx.fillStyle = 'rgba(244,202,96,0.14)'; ctx.strokeStyle = 'rgba(255,218,112,0.88)';
    ctx.fillRect(cx + 10, y1 + 4, w/2 - 14, h - 8); ctx.strokeRect(cx + 10, y1 + 4, w/2 - 14, h - 8);
    ctx.fillStyle = 'rgba(235,52,68,0.30)'; ctx.fillRect(cx - 8, y1, 16, h);
  }} else if (m.key === 'stage6') {{
    const stakes = [[230, 424], [372, 444], [588, 444], [730, 424]];
    for (const [sx,sy] of stakes) ellipse(ctx, sx, sy, 30, 18, 'rgba(255,112,126,0.24)', 'rgba(255,148,156,0.95)', 2);
    ellipse(ctx, 408, 412, 36, 22, 'rgba(72,185,255,0.28)', 'rgba(128,225,255,0.98)', 2.5);
    ellipse(ctx, 552, 412, 36, 22, 'rgba(72,185,255,0.28)', 'rgba(128,225,255,0.98)', 2.5);
  }}
  ctx.restore();
}}

function drawRect(canvas, m) {{
  const ctx = canvas.getContext('2d');
  ctx.imageSmoothingEnabled = false;
  ctx.clearRect(0,0,960,600);
  ctx.drawImage(cache.rect[m.id], 0, 0, 960, 600);

  if (state.box) {{
    const [x1,y1,x2,y2] = m.rect_box;
    ctx.save();
    ctx.strokeStyle = 'rgba(109,242,180,0.95)'; ctx.lineWidth = 2.5;
    ctx.strokeRect(x1, y1, x2-x1, y2-y1);
    ctx.strokeStyle = 'rgba(103,216,255,0.35)'; ctx.lineWidth = 1;
    for (let i=1;i<8;i++) {{ const x = x1 + (x2-x1)*i/8; ctx.beginPath(); ctx.moveTo(x,y1); ctx.lineTo(x,y2); ctx.stroke(); }}
    const rows = m.tile_grid.includes('8×5') ? 5 : 4;
    for (let j=1;j<rows;j++) {{ const y = y1 + (y2-y1)*j/rows; ctx.beginPath(); ctx.moveTo(x1,y); ctx.lineTo(x2,y); ctx.stroke(); }}
    ctx.restore();
  }}
  if (state.telegraph) drawRectTelegraphs(ctx, m);

  const ents = [];
  if (state.boss) {{
    const bList = state.hard ? m.bosses_hard : m.bosses_normal;
    for (const [bid,bx,by,flip] of bList) {{ const bm=DATA.bossMeta[bid]; ents.push({{y:by,kind:'boss',img:cache.bosses[bid],x:bx,fx:bm.fx,fy:bm.fy,flip}}); }}
  }}
  if (state.heroes) {{
    for (const [hk,hx,hy,flip] of m.heroes) ents.push({{y:hy,kind:'hero',img:cache.heroes[hk],x:hx,fx:32,fy:58,flip}});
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

function drawIso(canvas, m) {{
  const ctx = canvas.getContext('2d');
  ctx.imageSmoothingEnabled = false;
  ctx.clearRect(0,0,960,600);
  ctx.drawImage(cache.iso[m.iso_id], 0, 0, 960, 600);
}}

function render() {{
  const root = document.getElementById('root');
  const visible = state.filter === 'all' ? DATA.stages : DATA.stages.filter(s => s.key === state.filter);
  const gridCls = (state.displayMode === 'rect' && state.filter === 'all') ? 'grid-2' : 'grid-1';

  root.innerHTML = `<div class="${{gridCls}}">` + visible.map(m => {{
    const idx = DATA.stages.findIndex(x => x.id === m.id);
    const bodyHtml = state.displayMode === 'compare'
      ? `<div class="canvas-pair">
           <div class="canvas-wrap" onclick="openModal(${{idx}},'rect')">
             <span class="pair-tag" style="color:var(--mint)">신규 · 직사각형 대형 타일 (${{m.tile_grid}})</span>
             <canvas class="map-cv" id="cv_r_${{m.id}}" width="960" height="600"></canvas>
           </div>
           <div class="canvas-wrap" onclick="openModal(${{idx}},'iso')">
             <span class="pair-tag" style="color:var(--violet)">기존 · 2:1 마름모 소형 타일</span>
             <canvas class="map-cv" id="cv_i_${{m.id}}" width="960" height="600"></canvas>
           </div>
         </div>`
      : `<div class="canvas-wrap single-wrap" onclick="openModal(${{idx}},'rect')">
           <canvas class="map-cv" id="cv_r_${{m.id}}" width="960" height="600"></canvas>
         </div>`;

    return `
      <article class="card">
        <div class="card-hdr">
          <div style="display:flex;align-items:center;gap:8px;flex-wrap:wrap;">
            <span class="pill">${{m.stage_tag}}</span>
            <strong style="font-size:16px;">${{m.title}}</strong>
            <span style="font-size:12px;color:var(--muted);">(${{m.en}})</span>
          </div>
          <div style="display:flex;align-items:center;gap:10px;flex-wrap:wrap;">
            <span style="font-size:12px;color:var(--gold);font-weight:700;">${{m.boss_title}}</span>
            <button class="btn" onclick="openModal(${{idx}},'rect')">확대·비교</button>
          </div>
        </div>
        ${{bodyHtml}}
        <div class="card-foot">
          <div class="story"><strong>구조 ·</strong> ${{m.story}}</div>
          <div class="gimmick"><strong>기믹 ·</strong> ${{m.gimmick_desc}}</div>
          <div class="meta">
            <span>파일: Native-960x600/${{m.id}}.png</span>
            <span>Astella2D Export: Astella2D-Rect-Export/${{m.export_name}}.png (960×600 · PPU 16)</span>
          </div>
        </div>
      </article>`;
  }}).join('') + `</div>`;
  redraw();
}}

function redraw() {{
  const visible = state.filter === 'all' ? DATA.stages : DATA.stages.filter(s => s.key === state.filter);
  for (const m of visible) {{
    const cr = document.getElementById('cv_r_' + m.id);
    if (cr) drawRect(cr, m);
    const ci = document.getElementById('cv_i_' + m.id);
    if (ci) drawIso(ci, m);
  }}
  if (state.modalIdx >= 0) drawModal();
}}

function setDisplayMode(mode) {{
  state.displayMode = mode;
  document.getElementById('modeRect').classList.toggle('active-mint', mode==='rect');
  document.getElementById('modeCompare').classList.toggle('active-mint', mode==='compare');
  document.getElementById('modeSingle').classList.toggle('active-mint', mode==='single');
  render();
}}
function setFilter(k) {{
  state.filter = k;
  document.querySelectorAll('[data-stage]').forEach(b => b.classList.toggle('active', b.dataset.stage === k));
  render();
}}
function toggleOpt(k) {{
  state[k] = !state[k];
  const cfg = {{heroes:['togHeroes','active-mint'],boss:['togBoss','active-violet'],hard:['togHard','active-rose'],telegraph:['togTelegraph','active-cyan'],box:['togBox','active']}};
  document.getElementById(cfg[k][0]).classList.toggle(cfg[k][1], state[k]);
  redraw();
}}
function openModal(i, fmt='rect') {{ state.modalIdx = i; state.modalFmt = fmt; document.getElementById('modal').classList.add('open'); drawModal(); }}
function closeModal() {{ state.modalIdx = -1; document.getElementById('modal').classList.remove('open'); }}
function stepModal(d) {{ state.modalIdx = (state.modalIdx + d + DATA.stages.length) % DATA.stages.length; drawModal(); }}
function toggleModalFormat() {{ state.modalFmt = state.modalFmt === 'rect' ? 'iso' : 'rect'; drawModal(); }}
function setScale(s) {{ state.scale = s; drawModal(); }}
function drawModal() {{
  const m = DATA.stages[state.modalIdx]; if (!m) return;
  const fmtLbl = state.modalFmt === 'rect' ? `신규 직사각형 (${{m.tile_grid}})` : '기존 2:1 마름모';
  document.getElementById('modalTitle').textContent = `[${{m.title}}] ${{fmtLbl}} — ${{state.hard?'하드 각성 (128px)':'노멀 (96px)'}}`;
  const cv = document.getElementById('modalCanvas');
  cv.style.width = Math.round(960 * state.scale) + 'px';
  cv.style.height = Math.round(600 * state.scale) + 'px';
  if (state.modalFmt === 'rect') drawRect(cv, m); else drawIso(cv, m);
}}
window.addEventListener('keydown', e => {{
  if (state.modalIdx < 0) return;
  if (e.key === 'Escape') closeModal();
  else if (e.key === 'ArrowLeft') stepModal(-1);
  else if (e.key === 'ArrowRight') stepModal(1);
  else if (e.key.toLowerCase() === 'c') toggleModalFormat();
  else if (e.key.toLowerCase() === 'h') toggleOpt('hard');
  else if (e.key.toLowerCase() === 't') toggleOpt('telegraph');
}});
init();
</script>
</body>
</html>"""

    for path in HTML_PATHS:
        path.write_text(html, encoding="utf-8")
        print(f"Saved Rect Large-Tile Comparison Gallery: {path} ({path.stat().st_size / 1024:.1f} KB)")


def main() -> None:
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    NAT_DIR.mkdir(parents=True, exist_ok=True)
    EXPORT_DIR.mkdir(parents=True, exist_ok=True)

    heroes = {k: m7.load_party8_hero(p) for k, p in m7.HERO_PATHS.items()}
    bosses = {
        k: (Image.open(spec["path"]).convert("RGBA"), spec["fx"], spec["fy"])
        for k, spec in m7.BOSS_SPECS.items()
    }

    rect_maps: dict[str, Image.Image] = {}
    iso_maps: dict[str, Image.Image] = {}
    manifest_entries = []

    for m in RECT_STAGES:
        raw_dst = RAW_DIR / f"{m['id']}.jpg"
        shutil.copy2(m["raw_src"], raw_dst)
        nat_dst = NAT_DIR / f"{m['id']}.png"
        im = m7.convert_to_native_pixel_map(raw_dst, nat_dst, fit_mode="crop", max_colors=96)
        rect_maps[m["id"]] = im

        exp_dst = EXPORT_DIR / f"{m['export_name']}.png"
        shutil.copy2(nat_dst, exp_dst)
        print(f"Built {m['id']}.png & Astella2D-Rect-Export/{m['export_name']}.png (960x600)")

        iso_path = ISO_NAT_DIR / f"{m['iso_id']}.png"
        iso_maps[m["iso_id"]] = Image.open(iso_path).convert("RGB")

        manifest_entries.append({
            "id": m["id"],
            "exportFile": f"{m['export_name']}.png",
            "stageTag": m["stage_tag"],
            "titleKo": m["title"],
            "titleEn": m["en"],
            "tileGrid": m["tile_grid"],
            "playableRectPx": m["rect_box"],
            "sizePx": [m7.TARGET_W, m7.TARGET_H],
            "ppu": 16,
            "story": m["story"],
            "gimmick": m["gimmick_desc"],
        })

    # Copy preserved Sanctuary of Dawn lobby alongside the 6 rectangular stages for complete drop-in pack
    shutil.copy2(ISO_NAT_DIR / "00_lobby_sanctuary.png", EXPORT_DIR / "iso_lobby.png")

    manifest = {
        "style": "Style A — Clean Stained-Glass Cathedral (Party8 Unified, #211b2b outline)",
        "projection": "3/4 Top-Down Straight Axis-Aligned Rectangle (Intact 4 Corners) + Large Monumental Tiles",
        "lobbyFile": "iso_lobby.png (preserved Sanctuary of Dawn diamond)",
        "sizePx": [m7.TARGET_W, m7.TARGET_H],
        "ppu": 16,
        "stages": manifest_entries,
    }
    (EXPORT_DIR / "rect-map-manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )

    build_showcase_sheet(rect_maps, heroes, bosses)
    build_html_gallery(rect_maps, iso_maps, heroes, bosses)
    print("DONE: All 6 Part 1 Rectangular Large-Tile maps, showcase sheet, and comparison gallery built.")


if __name__ == "__main__":
    main()
