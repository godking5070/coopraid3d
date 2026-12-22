"""
Astella Part 1 — Official 75° High Top-Down TRUE SQUARE (6x6 Large Monumental Slabs) Boss Arenas (Stages 1~6)
Style A (Clean Stained-Glass Cathedral · Party8 Unified · #211b2b outlines)
Playable combat area = exact 1:1 world square (6x6 slabs, sin 75° = 0.966, all 4 corners intact 90°).
Preserves Sanctuary of Dawn (Lobby) untouched & preserves all previous Diamond / Rectangle packs!

Outputs:
  Map-Production/Part1-Square75-LargeTile-StyleA/
    - Raw/sq75_stage{1..6}.jpg
    - Native-960x600/sq75_stage{1..6}.png
    - Astella2D-Square75-Export/sq75_stage{1..6}.png + iso_lobby.png + square75-map-manifest.json
    - Preview-Part1-Square75-6Stages.png (3x2 showcase with 1:1 Party8 37px heroes & confirmed bosses)
    - index.html (Interactive gallery + 1:1 sprite/boss/telegraph/6x6-grid toggles + Square/Rect/Diamond compare)
  Plus root convenience copy:
    - <repo_root>/맵_파트1_정사각형75도_완전체갤러리.html
"""
from __future__ import annotations

import json
import math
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
RECT_NAT_DIR = REPO_ROOT / "Map-Production" / "Part1-Rect-LargeTile-StyleA" / "Native-960x600"

OUT_ROOT = REPO_ROOT / "Map-Production" / "Part1-Square75-LargeTile-StyleA"
RAW_DIR = OUT_ROOT / "Raw"
NAT_DIR = OUT_ROOT / "Native-960x600"
EXPORT_DIR = OUT_ROOT / "Astella2D-Square75-Export"
SHEET_PATH = OUT_ROOT / "Preview-Part1-Square75-6Stages.png"
HTML_PATHS = [
    OUT_ROOT / "index.html",
    REPO_ROOT / "맵_파트1_정사각형75도_완전체갤러리.html",
]

SIN75 = math.sin(math.radians(75))  # 0.9659

# Note on coordinate transform from 960x540 (16:9 guide) -> 960x600 (16:10 center-cropped):
# x_out = (x_guide - 48) * (960 / 864) = (x_guide - 48) * 1.1111
# y_out = y_guide * (600 / 540) = y_guide * 1.1111
def guide_box_to_960x600(x1: int, y1: int, x2: int, y2: int) -> list[int]:
    scale = 10.0 / 9.0
    return [
        int(round((x1 - 48) * scale)),
        int(round(y1 * scale)),
        int(round((x2 - 48) * scale)),
        int(round(y2 * scale)),
    ]


SQUARE_STAGES = [
    {
        "id": "sq75_stage1_village_square",
        "export_name": "sq75_stage1",
        "rect_id": "rect_stage1_village_square",
        "iso_id": "01_stage1_village_square",
        "key": "stage1",
        "stage_tag": "Stage 1 · 75° 정사각 6×6",
        "title": "마을 광장",
        "en": "Village Square",
        "boss_title": "마을 수호 석상 → 고대 봉쇄 거신",
        "tile_grid": "6×6 대형 슬레이트 정사각형",
        "raw_src": BRAIN_DIR / "sq75_nf_stage1_village_square_1797951680439.jpg",
        "square_box": guide_box_to_960x600(300, 114, 660, 462),  # [280, 127, 680, 513] -> 400x386
        "story": "울타리 제거 · 낮은 단차 1:1 정사각형(6×6 대형 타일) · 단차 앞면 황금 균열 · 북쪽 쌍탑 성문 · 남쪽 낮은 계단 & 외곽 코너 오벨리스크",
        "gimmick_desc": "방패 충격파 정십자 · 중심 원→외곽 도넛 · [카운터] 성문 쇄도 · 70%/25% 봉쇄 석벽",
        "bosses_normal": [("s1_normal", 480, 300, False)],
        "bosses_hard": [("s1_hard", 480, 304, False)],
        "heroes": [
            ("guardian", 392, 368, False),
            ("lance", 568, 368, True),
            ("chrono", 352, 444, False),
            ("nebula", 608, 444, True),
        ],
    },
    {
        "id": "sq75_stage2_glasshouse",
        "export_name": "sq75_stage2",
        "rect_id": "rect_stage2_glasshouse",
        "iso_id": "02_stage2_glasshouse",
        "key": "stage2",
        "stage_tag": "Stage 2 · 75° 정사각 6×6",
        "title": "기억의 유리 온실",
        "en": "Glasshouse of Memory",
        "boss_title": "플로라 기어 → 황금 태엽 거미여왕",
        "tile_grid": "6×6 대형 스모크 유리 정사각형",
        "raw_src": BRAIN_DIR / "sq75_nf_stage2_glasshouse_1797951830183.jpg",
        "square_box": guide_box_to_960x600(300, 114, 660, 462),
        "story": "울타리 제거 · 낮은 황동 단차 6×6 대형 유리 바닥(푸른 뿌리 & 황동 태엽) · 외곽 푸른 헌화 · 우상단 빈 이리스 발코니 · 4방향 계단",
        "gimmick_desc": "시곗바늘 반면 가위질 · 기생 태엽 덩굴(12m 절단) · 50% 이리스 씨앗 청록 안전지대 2곳",
        "bosses_normal": [("s2_normal", 480, 302, False)],
        "bosses_hard": [("s2_hard", 480, 306, False)],
        "heroes": [
            ("guardian", 392, 368, False),
            ("lance", 568, 368, True),
            ("chrono", 352, 444, False),
            ("nebula", 608, 444, True),
        ],
    },
    {
        "id": "sq75_stage3_bell_tower",
        "export_name": "sq75_stage3",
        "rect_id": "rect_stage3_bell_tower",
        "iso_id": "03_stage3_bell_tower",
        "key": "stage3",
        "stage_tag": "Stage 3 · 75° 정사각 6×6",
        "title": "침묵의 종루",
        "en": "Bell Tower of Silence",
        "boss_title": "울리지 않는 대종 캄파넬라 → 천문 오르간종",
        "tile_grid": "6×6 대형 고딕 석재 정사각형",
        "raw_src": BRAIN_DIR / "sq75_nf_stage3_bell_tower_1797951841452.jpg",
        "square_box": guide_box_to_960x600(300, 114, 660, 462),
        "story": "울타리 제거 · 개방형 고딕 종루 옥상 단차 6×6 정사각형 · 4사분면 황금 공명판(I~IV) · 외곽 링에 묶인 푸른 망토 & 청동 사슬 · 남쪽 계단",
        "gimmick_desc": "침묵의 조율(I→II→III→IV 공명판 순차 밟기) · [카운터] 사슬 폭주 · 40% 강제 타종 무력화",
        "bosses_normal": [("s3_normal", 480, 302, False)],
        "bosses_hard": [("s3_hard", 480, 306, False)],
        "heroes": [
            ("guardian", 392, 368, False),
            ("lance", 568, 368, True),
            ("chrono", 352, 444, False),
            ("nebula", 608, 444, True),
        ],
    },
    {
        "id": "sq75_stage4_opera_theater",
        "export_name": "sq75_stage4",
        "rect_id": "rect_stage4_opera_theater",
        "iso_id": "04_stage4_opera_theater",
        "key": "stage4",
        "stage_tag": "Stage 4 · 75° 정사각 6×6",
        "title": "버려진 오페라 극장",
        "en": "Abandoned Opera Theater",
        "boss_title": "기억의 인형사 마리오네트 → 각성 4손 대역인형",
        "tile_grid": "6×6 대형 체크 대리석 정사각형",
        "raw_src": BRAIN_DIR / "sq75_nf_stage4_opera_theater_1797951694255.jpg",
        "square_box": guide_box_to_960x600(312, 146, 648, 471),  # [293, 162, 667, 523] -> 374x361
        "story": "배경 전면 리디자인(75° 직교 고딕 오페라 홀 · 스테인드글라스 & 좌우 박스석 마네킹) + 울타리 제거 낮은 무대 단차 6×6 체크 대리석",
        "gimmick_desc": "배역 지정(등 뒤 황금 실 파괴 구출) · 추적 조명 산개 · 30% 과거 인형극 무력화 & 관리자 방화벽",
        "bosses_normal": [("s4_normal", 480, 326, False)],
        "bosses_hard": [("s4_hard", 480, 330, False)],
        "heroes": [
            ("guardian", 398, 392, False),
            ("lance", 562, 392, True),
            ("chrono", 360, 460, False),
            ("nebula", 600, 460, True),
        ],
    },
    {
        "id": "sq75_stage5_courthouse",
        "export_name": "sq75_stage5",
        "rect_id": "rect_stage5_courthouse",
        "iso_id": "05_stage5_courthouse",
        "key": "stage5",
        "stage_tag": "Stage 5 · 75° 정사각 6×6",
        "title": "성채 재판소",
        "en": "Citadel Courthouse",
        "boss_title": "죄업의 천칭 유스티티아 → 대성당 아치날개 군주",
        "tile_grid": "6×6 대형 대리석 정사각 + 좌/우 분할",
        "raw_src": BRAIN_DIR / "sq75_stage5_courthouse_1797950685361.jpg",
        "square_box": guide_box_to_960x600(312, 146, 648, 471),
        "story": "1:1 정사각형 6×6 대리석 재판소 · 수직 중앙 경계선(X=0) & 좌/우 대칭 천칭 · 북쪽 판사석 & 공중 대천칭 · 좌우 6인 석상 배심원 · 남쪽 법전",
        "gimmick_desc": "수평 심판(좌/우 천칭 질량 합계 일치 · 중앙 띠 금지) · [카운터] 집행 돌진 · 35% 판결문 무력화",
        "bosses_normal": [("s5_normal", 480, 304, False)],
        "bosses_hard": [("s5_hard", 480, 310, False)],
        "heroes": [
            ("guardian", 376, 368, False),
            ("chrono", 412, 448, False),
            ("lance", 584, 368, True),
            ("nebula", 548, 448, True),
        ],
    },
    {
        "id": "sq75_stage6_clocktower_gate",
        "export_name": "sq75_stage6",
        "rect_id": "rect_stage6_clocktower_gate",
        "iso_id": "06_stage6_clocktower_gate",
        "key": "stage6",
        "stage_tag": "Stage 6 · 75° 정사각 6×6",
        "title": "시계탑 정문",
        "en": "Clocktower Main Gate",
        "boss_title": "쌍둥이 문지기 야누스 알파 & 오메가 (공유 HP)",
        "tile_grid": "6×6 대형 천문 석재 정사각형",
        "raw_src": BRAIN_DIR / "sq75_stage6_clocktower_gate_1797950696730.jpg",
        "square_box": guide_box_to_960x600(324, 184, 636, 485),  # [307, 204, 653, 539] -> 346x335
        "story": "1:1 정사각형 6×6 천문 광장(4모서리 직각) · 북쪽 거대 천구 아밀러리 시계탑(측면 육교 없음) · 3줄 붉은 봉인 사슬 · 4말뚝 · 침잠 태엽 & 남쪽 계단",
        "gimmick_desc": "60% 네 말뚝 4인 동시 당기기(2초 겹침) · 쌍둥이 푸른 더블 카운터(서로 다른 2인 정면 차단)",
        "bosses_normal": [
            ("s6_alpha_normal", 418, 336, False),
            ("s6_omega_normal", 542, 336, True),
        ],
        "bosses_hard": [
            ("s6_alpha_hard", 414, 342, False),
            ("s6_omega_hard", 546, 342, True),
        ],
        "heroes": [
            ("guardian", 380, 412, False),
            ("lance", 580, 412, True),
            ("chrono", 434, 466, False),
            ("nebula", 526, 466, True),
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
        "ASTELLA PART 1 · 75° 하이 탑다운 1:1 정사각형(6×6 대형 타일) 보스 전장 6종 완전체",
        fill=(246, 214, 124, 255),
        font=f_title,
    )
    d.text(
        (pad, 52),
        "실제 이동 가능 전장 = 1:1 정사각형(6×6 대형 슬래브 · sin 75°=0.966 · 4모서리 직각 보존) · 여명의 성소 유지 · 960×600 (PPU 16) · Party8 1:1 실배치",
        fill=(182, 198, 232, 255),
        font=f_sub,
    )

    for idx, m in enumerate(SQUARE_STAGES):
        r, c = divmod(idx, 2)
        x0 = pad + c * (cw + gap)
        y0 = top_h + r * (card_h + gap)

        d.rounded_rectangle([x0, y0, x0 + cw, y0 + card_h], radius=12, fill=(23, 22, 37, 255), outline=(82, 230, 255, 220), width=2)
        tag_w = int(d.textlength(m["stage_tag"], font=f_tag)) + 18
        d.rounded_rectangle([x0 + 12, y0 + 8, x0 + 12 + tag_w, y0 + 32], radius=6, fill=(82, 230, 255, 255))
        d.text((x0 + 21, y0 + 11), m["stage_tag"], fill=(10, 24, 34, 255), font=f_tag)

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
        bx = m["square_box"]
        d.text((x0 + 14, fy + 46), f"Export: {m['export_name']}.png  |  이동 정사각: {bx[2]-bx[0]}×{bx[3]-bx[1]}px (6×6)  |  75° · 960×600", fill=(146, 152, 188, 255), font=f_sm)

    sheet.convert("RGB").save(SHEET_PATH, format="PNG", optimize=True)
    print(f"Saved Square-75 Showcase Sheet: {SHEET_PATH} ({W}x{H})")


def pil_to_webp_uri(im: Image.Image, quality: int = 92) -> str:
    import base64, io
    buf = io.BytesIO()
    im.save(buf, format="WEBP", quality=quality, method=6)
    return "data:image/webp;base64," + base64.b64encode(buf.getvalue()).decode("ascii")


def build_html_gallery(
    sq_maps: dict[str, Image.Image],
    rect_maps: dict[str, Image.Image],
    iso_maps: dict[str, Image.Image],
    heroes: dict[str, Image.Image],
    bosses: dict[str, tuple[Image.Image, int, int]],
) -> None:
    payload = {
        "stages": [{k: v for k, v in m.items() if k != "raw_src"} for m in SQUARE_STAGES],
        "sqUris": {k: pil_to_webp_uri(im, quality=92) for k, im in sq_maps.items()},
        "rectUris": {k: pil_to_webp_uri(im, quality=88) for k, im in rect_maps.items()},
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
<title>ASTELLA PART 1 · 75° 정사각형(6×6 대형 타일) 보스 전장 6종 완전체 갤러리</title>
<style>
  :root {{
    --bg:#0e0d17; --panel:#161524; --card:#1d1c30; --border:#353258;
    --gold:#f4ca60; --mint:#6df2b4; --violet:#c89bff; --cyan:#52e6ff; --rose:#ff7c94;
    --text:#f4f3fc; --muted:#a6a7c8;
  }}
  * {{ box-sizing:border-box; }}
  html, body {{ margin:0; padding:0; max-width:100%; overflow-x:clip; background:var(--bg); color:var(--text); font-family:"Pretendard","Malgun Gothic",sans-serif; line-height:1.45; }}
  header {{ position:sticky; top:0; z-index:40; background:rgba(14,13,23,0.96); backdrop-filter:blur(10px); border-bottom:1px solid var(--border); padding:12px 16px; }}
  .wrap {{ max-width:1620px; margin:0 auto; }}
  .hdr-top {{ display:flex; flex-wrap:wrap; align-items:center; justify-content:space-between; gap:10px; }}
  h1 {{ margin:0; font-size:clamp(16px,2vw,22px); color:var(--cyan); }}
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
  .card:hover {{ border-color:rgba(82,230,255,0.85); }}
  .card-hdr {{ padding:11px 14px; display:flex; flex-wrap:wrap; align-items:center; justify-content:space-between; gap:8px; border-bottom:1px solid rgba(255,255,255,0.07); }}
  .pill {{ font-size:11px; font-weight:800; padding:3px 9px; border-radius:999px; background:var(--cyan); color:#091d28; }}
  .canvas-trio {{ display:grid; grid-template-columns:1.25fr 1fr; gap:2px; background:#090810; }}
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
        <h1>ASTELLA PART 1 · 75° 정사각형(6×6 대형 타일) 보스 전장 6종 완전체 갤러리</h1>
        <div class="sub">실제 이동 영역 = 1:1 정사각형(6×6 대형 슬래브 · sin 75°=0.966 · 4모서리 직각) · 여명의 성소 유지 · 960×600 (PPU 16) · Party8 1:1 실배치</div>
      </div>
      <div class="grp">
        <button class="btn active-cyan" id="modeSq" onclick="setDisplayMode('sq')">정사각형 75° (2열)</button>
        <button class="btn" id="modeCompareRect" onclick="setDisplayMode('compareRect')">정사각 75° ↔ 직사각 비교</button>
        <button class="btn" id="modeCompareIso" onclick="setDisplayMode('compareIso')">정사각 75° ↔ 마름모 비교</button>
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
        <button class="btn active-cyan" id="togTelegraph" onclick="toggleOpt('telegraph')">75° 정사각 전투 장판</button>
        <button class="btn" id="togBox" onclick="toggleOpt('box')">6×6 이동 경계선</button>
      </div>
    </div>
  </div>
</header>
<main><div id="root"></div></main>

<div class="modal" id="modal">
  <div class="modal-bar">
    <strong id="modalTitle" style="color:var(--cyan);font-size:15px;"></strong>
    <div style="display:flex;gap:6px;flex-wrap:wrap;align-items:center;">
      <button class="btn" onclick="stepModal(-1)">◀ 이전 <span class="kbd">←</span></button>
      <button class="btn" onclick="stepModal(1)">다음 ▶ <span class="kbd">→</span></button>
      <button class="btn" onclick="setModalFmt('sq')">정사각 75° <span class="kbd">1</span></button>
      <button class="btn" onclick="setModalFmt('rect')">직사각 42° <span class="kbd">2</span></button>
      <button class="btn" onclick="setModalFmt('iso')">마름모 2:1 <span class="kbd">3</span></button>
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
const SIN75 = 0.966;
const state = {{
  filter: 'all',
  displayMode: 'sq',
  heroes: true,
  boss: true,
  hard: false,
  telegraph: true,
  box: false,
  modalIdx: -1,
  modalFmt: 'sq',
  scale: 1.25,
}};
const cache = {{ sq:{{}}, rect:{{}}, iso:{{}}, heroes:{{}}, bosses:{{}} }};
const load = s => new Promise(r => {{ const i=new Image(); i.onload=()=>r(i); i.src=s; }});

async function init() {{
  const tasks = [];
  for (const [k,v] of Object.entries(DATA.sqUris)) tasks.push(load(v).then(i=>cache.sq[k]=i));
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

function drawSqTelegraphs(ctx, m) {{
  const [x1,y1,x2,y2] = m.square_box;
  const cx = (x1+x2)/2, cy = (y1+y2)/2, w = x2-x1, h = y2-y1;
  ctx.save();
  if (m.key === 'stage1') {{
    const arm = 26;
    ctx.fillStyle = 'rgba(235,52,68,0.22)'; ctx.strokeStyle = 'rgba(255,100,110,0.88)'; ctx.lineWidth = 2;
    ctx.fillRect(x1, cy - arm, w, arm*2); ctx.strokeRect(x1, cy - arm, w, arm*2);
    ctx.fillRect(cx - arm, y1, arm*2, h); ctx.strokeRect(cx - arm, y1, arm*2, h);
    ellipse(ctx, cx, cy, 86, Math.round(86*SIN75), 'rgba(235,52,68,0.20)', 'rgba(255,105,112,0.92)', 2);
    ellipse(ctx, cx, cy + 56, 36, Math.round(36*SIN75), 'rgba(244,202,96,0.25)', 'rgba(255,224,112,0.96)', 2.5);
  }} else if (m.key === 'stage2') {{
    ctx.fillStyle = 'rgba(235,52,68,0.22)'; ctx.strokeStyle = 'rgba(255,100,110,0.88)'; ctx.lineWidth = 2;
    ctx.fillRect(cx, y1, w/2, h); ctx.strokeRect(cx, y1, w/2, h);
    ellipse(ctx, cx - w*0.26, cy, 48, Math.round(48*SIN75), 'rgba(72,240,255,0.28)', 'rgba(130,250,255,0.96)', 2.5);
    ellipse(ctx, cx + w*0.26, cy, 48, Math.round(48*SIN75), 'rgba(72,240,255,0.28)', 'rgba(130,250,255,0.96)', 2.5);
    const h0 = m.heroes[0], h1 = m.heroes[1];
    ctx.strokeStyle = '#f4ca60'; ctx.lineWidth = 2.5; ctx.setLineDash([6,4]);
    ctx.beginPath(); ctx.moveTo(h0[1], h0[2]-14); ctx.lineTo(h1[1], h1[2]-14); ctx.stroke();
  }} else if (m.key === 'stage3') {{
    const pts = [[x1+w*0.25, y1+h*0.25, true], [x1+w*0.75, y1+h*0.25, false], [x1+w*0.75, y1+h*0.75, false], [x1+w*0.25, y1+h*0.75, false]];
    for (const [px,py,act] of pts) ellipse(ctx, px, py, 44, Math.round(44*SIN75), act?'rgba(244,202,96,0.34)':'rgba(109,242,180,0.18)', act?'#ffe070':'#6df2b4', 2.5);
    ellipse(ctx, cx, cy, 74, Math.round(74*SIN75), 'rgba(176,104,255,0.22)', 'rgba(210,152,255,0.95)', 2.5);
  }} else if (m.key === 'stage4') {{
    ctx.fillStyle = 'rgba(235,52,68,0.22)'; ctx.strokeStyle = 'rgba(255,100,110,0.88)'; ctx.lineWidth = 2;
    ctx.fillRect(x1, y1, w/2, h); ctx.strokeRect(x1, y1, w/2, h);
    for (const [,hx,hy] of m.heroes) ellipse(ctx, hx, hy, 28, Math.round(28*SIN75), 'rgba(244,202,96,0.20)', 'rgba(255,216,104,0.92)', 2);
    ctx.strokeStyle = 'rgba(103,216,255,0.96)'; ctx.lineWidth = 4;
    ctx.beginPath(); ctx.moveTo(cx - 88, y1 - 8); ctx.lineTo(cx + 88, y1 - 8); ctx.stroke();
  }} else if (m.key === 'stage5') {{
    ctx.fillStyle = 'rgba(103,216,255,0.14)'; ctx.strokeStyle = 'rgba(130,225,255,0.88)'; ctx.lineWidth = 2;
    ctx.fillRect(x1 + 4, y1 + 4, w/2 - 12, h - 8); ctx.strokeRect(x1 + 4, y1 + 4, w/2 - 12, h - 8);
    ctx.fillStyle = 'rgba(244,202,96,0.14)'; ctx.strokeStyle = 'rgba(255,218,112,0.88)';
    ctx.fillRect(cx + 8, y1 + 4, w/2 - 12, h - 8); ctx.strokeRect(cx + 8, y1 + 4, w/2 - 12, h - 8);
    ctx.fillStyle = 'rgba(235,52,68,0.30)'; ctx.fillRect(cx - 7, y1, 14, h);
  }} else if (m.key === 'stage6') {{
    const stakes = [[356, 462], [422, 502], [538, 502], [604, 462]];
    for (const [sx,sy] of stakes) ellipse(ctx, sx, sy, 28, Math.round(28*SIN75), 'rgba(255,112,126,0.24)', 'rgba(255,148,156,0.95)', 2);
    ellipse(ctx, 418, 384, 34, Math.round(34*SIN75), 'rgba(72,185,255,0.28)', 'rgba(128,225,255,0.98)', 2.5);
    ellipse(ctx, 542, 384, 34, Math.round(34*SIN75), 'rgba(72,185,255,0.28)', 'rgba(128,225,255,0.98)', 2.5);
  }}
  ctx.restore();
}}

function drawSquare(canvas, m) {{
  const ctx = canvas.getContext('2d');
  ctx.imageSmoothingEnabled = false;
  ctx.clearRect(0,0,960,600);
  ctx.drawImage(cache.sq[m.id], 0, 0, 960, 600);

  if (state.box) {{
    const [x1,y1,x2,y2] = m.square_box;
    ctx.save();
    ctx.strokeStyle = 'rgba(82,230,255,0.98)'; ctx.lineWidth = 2.5;
    ctx.strokeRect(x1, y1, x2-x1, y2-y1);
    ctx.strokeStyle = 'rgba(109,242,180,0.40)'; ctx.lineWidth = 1;
    for (let i=1;i<6;i++) {{
      const x = x1 + (x2-x1)*i/6; ctx.beginPath(); ctx.moveTo(x,y1); ctx.lineTo(x,y2); ctx.stroke();
      const y = y1 + (y2-y1)*i/6; ctx.beginPath(); ctx.moveTo(x1,y); ctx.lineTo(x2,y); ctx.stroke();
    }}
    ctx.restore();
  }}
  if (state.telegraph) drawSqTelegraphs(ctx, m);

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
    if (e.kind==='boss') ellipse(ctx,e.x,e.y,state.hard?34:26,Math.round((state.hard?24:18)*SIN75),'rgba(14,10,24,0.48)',null);
    else ellipse(ctx,e.x,e.y,11,Math.round(8*SIN75),'rgba(14,10,24,0.45)',null);
    ctx.save(); ctx.imageSmoothingEnabled=false;
    if (e.flip) {{ ctx.translate(e.x,e.y-e.fy); ctx.scale(-1,1); ctx.drawImage(e.img,-e.fx,0); }}
    else ctx.drawImage(e.img,e.x-e.fx,e.y-e.fy);
    ctx.restore();
  }}
}}

function drawPlain(canvas, img) {{
  const ctx = canvas.getContext('2d');
  ctx.imageSmoothingEnabled = false;
  ctx.clearRect(0,0,960,600);
  ctx.drawImage(img, 0, 0, 960, 600);
}}

function render() {{
  const root = document.getElementById('root');
  const visible = state.filter === 'all' ? DATA.stages : DATA.stages.filter(s => s.key === state.filter);
  const gridCls = (state.displayMode === 'sq' && state.filter === 'all') ? 'grid-2' : 'grid-1';

  root.innerHTML = `<div class="${{gridCls}}">` + visible.map(m => {{
    const idx = DATA.stages.findIndex(x => x.id === m.id);
    const bx = m.square_box;
    let bodyHtml;
    if (state.displayMode === 'compareRect' || state.displayMode === 'compareIso') {{
      const otherFmt = state.displayMode === 'compareRect' ? 'rect' : 'iso';
      const otherLbl = otherFmt === 'rect' ? '이전 · 직사각형 42°' : '이전 · 마름모 2:1';
      bodyHtml = `<div class="canvas-trio">
        <div class="canvas-wrap" onclick="openModal(${{idx}},'sq')">
          <span class="pair-tag" style="color:var(--cyan)">확정 · 75° 정사각형 6×6 (${{bx[2]-bx[0]}}×${{bx[3]-bx[1]}}px)</span>
          <canvas class="map-cv" id="cv_sq_${{m.id}}" width="960" height="600"></canvas>
        </div>
        <div class="canvas-wrap" onclick="openModal(${{idx}},'${{otherFmt}}')">
          <span class="pair-tag" style="color:var(--violet)">${{otherLbl}}</span>
          <canvas class="map-cv" id="cv_alt_${{m.id}}" width="960" height="600"></canvas>
        </div>
      </div>`;
    }} else {{
      bodyHtml = `<div class="canvas-wrap single-wrap" onclick="openModal(${{idx}},'sq')">
        <canvas class="map-cv" id="cv_sq_${{m.id}}" width="960" height="600"></canvas>
      </div>`;
    }}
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
            <button class="btn" onclick="openModal(${{idx}},'sq')">확대·3형식 비교</button>
          </div>
        </div>
        ${{bodyHtml}}
        <div class="card-foot">
          <div class="story"><strong>구조 ·</strong> ${{m.story}}</div>
          <div class="gimmick"><strong>기믹 ·</strong> ${{m.gimmick_desc}}</div>
          <div class="meta">
            <span>Native: Native-960x600/${{m.id}}.png</span>
            <span>Export: Astella2D-Square75-Export/${{m.export_name}}.png (이동 영역 ${{bx[2]-bx[0]}}×${{bx[3]-bx[1]}}px · 75°)</span>
          </div>
        </div>
      </article>`;
  }}).join('') + `</div>`;
  redraw();
}}

function redraw() {{
  const visible = state.filter === 'all' ? DATA.stages : DATA.stages.filter(s => s.key === state.filter);
  for (const m of visible) {{
    const cs = document.getElementById('cv_sq_' + m.id);
    if (cs) drawSquare(cs, m);
    const ca = document.getElementById('cv_alt_' + m.id);
    if (ca) {{
      const img = state.displayMode === 'compareRect' ? cache.rect[m.rect_id] : cache.iso[m.iso_id];
      drawPlain(ca, img);
    }}
  }}
  if (state.modalIdx >= 0) drawModal();
}}

function setDisplayMode(mode) {{
  state.displayMode = mode;
  ['modeSq','modeCompareRect','modeCompareIso','modeSingle'].forEach(id => document.getElementById(id).classList.remove('active-cyan'));
  const map = {{sq:'modeSq',compareRect:'modeCompareRect',compareIso:'modeCompareIso',single:'modeSingle'}};
  document.getElementById(map[mode]).classList.add('active-cyan');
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
function openModal(i, fmt='sq') {{ state.modalIdx = i; state.modalFmt = fmt; document.getElementById('modal').classList.add('open'); drawModal(); }}
function closeModal() {{ state.modalIdx = -1; document.getElementById('modal').classList.remove('open'); }}
function stepModal(d) {{ state.modalIdx = (state.modalIdx + d + DATA.stages.length) % DATA.stages.length; drawModal(); }}
function setModalFmt(fmt) {{ state.modalFmt = fmt; drawModal(); }}
function setScale(s) {{ state.scale = s; drawModal(); }}
function drawModal() {{
  const m = DATA.stages[state.modalIdx]; if (!m) return;
  const lbl = state.modalFmt === 'sq' ? '75° 정사각형 (6×6 대형 타일)' : state.modalFmt === 'rect' ? '직사각형 42°' : '마름모 2:1';
  document.getElementById('modalTitle').textContent = `[${{m.title}}] ${{lbl}} — ${{state.hard?'하드 각성 (128px)':'노멀 (96px)'}}`;
  const cv = document.getElementById('modalCanvas');
  cv.style.width = Math.round(960 * state.scale) + 'px';
  cv.style.height = Math.round(600 * state.scale) + 'px';
  if (state.modalFmt === 'sq') drawSquare(cv, m);
  else if (state.modalFmt === 'rect') drawPlain(cv, cache.rect[m.rect_id]);
  else drawPlain(cv, cache.iso[m.iso_id]);
}}
window.addEventListener('keydown', e => {{
  if (state.modalIdx < 0) return;
  if (e.key === 'Escape') closeModal();
  else if (e.key === 'ArrowLeft') stepModal(-1);
  else if (e.key === 'ArrowRight') stepModal(1);
  else if (e.key === '1') setModalFmt('sq');
  else if (e.key === '2') setModalFmt('rect');
  else if (e.key === '3') setModalFmt('iso');
  else if (e.key.toLowerCase() === 'h') toggleOpt('hard');
  else if (e.key.toLowerCase() === 't') toggleOpt('telegraph');
}});
init();
</script>
</body>
</html>"""

    for path in HTML_PATHS:
        path.write_text(html, encoding="utf-8")
        print(f"Saved Square-75 Interactive Gallery: {path} ({path.stat().st_size / 1024:.1f} KB)")


def main() -> None:
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    NAT_DIR.mkdir(parents=True, exist_ok=True)
    EXPORT_DIR.mkdir(parents=True, exist_ok=True)

    heroes = {k: m7.load_party8_hero(p) for k, p in m7.HERO_PATHS.items()}
    bosses = {
        k: (Image.open(spec["path"]).convert("RGBA"), spec["fx"], spec["fy"])
        for k, spec in m7.BOSS_SPECS.items()
    }

    sq_maps: dict[str, Image.Image] = {}
    rect_maps: dict[str, Image.Image] = {}
    iso_maps: dict[str, Image.Image] = {}
    manifest_entries = []

    for m in SQUARE_STAGES:
        raw_dst = RAW_DIR / f"{m['id']}.jpg"
        shutil.copy2(m["raw_src"], raw_dst)
        nat_dst = NAT_DIR / f"{m['id']}.png"
        im = m7.convert_to_native_pixel_map(raw_dst, nat_dst, fit_mode="crop", max_colors=96)
        sq_maps[m["id"]] = im

        exp_dst = EXPORT_DIR / f"{m['export_name']}.png"
        shutil.copy2(nat_dst, exp_dst)
        print(f"Built {m['id']}.png & Astella2D-Square75-Export/{m['export_name']}.png (960x600)")

        rect_maps[m["rect_id"]] = Image.open(RECT_NAT_DIR / f"{m['rect_id']}.png").convert("RGB")
        iso_maps[m["iso_id"]] = Image.open(ISO_NAT_DIR / f"{m['iso_id']}.png").convert("RGB")

        manifest_entries.append({
            "id": m["id"],
            "exportFile": f"{m['export_name']}.png",
            "stageTag": m["stage_tag"],
            "titleKo": m["title"],
            "titleEn": m["en"],
            "cameraPitchDeg": 75,
            "tileGrid": m["tile_grid"],
            "playableSquarePx": m["square_box"],
            "sizePx": [m7.TARGET_W, m7.TARGET_H],
            "ppu": 16,
            "story": m["story"],
            "gimmick": m["gimmick_desc"],
        })

    shutil.copy2(ISO_NAT_DIR / "00_lobby_sanctuary.png", EXPORT_DIR / "iso_lobby.png")

    manifest = {
        "style": "Style A — Clean Stained-Glass Cathedral (Party8 Unified, #211b2b outline)",
        "projection": "75° High Top-Down Orthographic True Square (6x6 Large Monumental Slabs, Intact 4 Corners)",
        "cameraPitchDeg": 75,
        "sinPitch": round(SIN75, 4),
        "lobbyFile": "iso_lobby.png (preserved Sanctuary of Dawn)",
        "sizePx": [m7.TARGET_W, m7.TARGET_H],
        "ppu": 16,
        "stages": manifest_entries,
    }
    (EXPORT_DIR / "square75-map-manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )

    build_showcase_sheet(sq_maps, heroes, bosses)
    build_html_gallery(sq_maps, rect_maps, iso_maps, heroes, bosses)
    print("DONE: All 6 Part 1 75-deg True Square maps, showcase sheet, and interactive 3-format gallery built.")


if __name__ == "__main__":
    main()
