"""
Astella Part 1 — Official Style A (Clean Stained-Glass Cathedral · Party8 Unified)
Complete 7-Map Resource Builder (Lobby + Stages 1~6)

Maps:
  0. 00_lobby_sanctuary       — 대기실 · 여명의 성소 (Sanctuary of Dawn)
  1. 01_stage1_village_square — Stage 1 · 마을 광장 (Village Guardian)
  2. 02_stage2_glasshouse     — Stage 2 · 기억의 유리 온실 (Flora Gear)
  3. 03_stage3_bell_tower     — Stage 3 · 침묵의 종루 (Campanella)
  4. 04_stage4_opera_theater  — Stage 4 · 버려진 오페라 극장 (Marionette)
  5. 05_stage5_courthouse     — Stage 5 · 성채 재판소 (Justitia)
  6. 06_stage6_clocktower_gate — Stage 6 · 시계탑 정문 (Janus Alpha & Omega)

Outputs:
  Map-Production/Part1-AllMaps-StyleA/
    - Raw/<id>.jpg
    - Native-960x600/<id>.png      (960x600, 16:10, PPU=16, 2:1 isometric pixel-art quantized)
    - Astella2D-Export/iso_{lobby,stage1..stage6}.png + map-manifest.json
    - Preview-Part1-All7Maps-Showcase.png
    - index.html
  Plus root convenience copy:
    - <repo_root>/맵_파트1_전체7종_통합갤러리.html
"""
from __future__ import annotations

import base64
import io
import json
import shutil
from pathlib import Path

from PIL import Image, ImageDraw, ImageEnhance, ImageFont

REPO_ROOT = Path(__file__).resolve().parents[2]
BRAIN_DIR = Path(
    r"C:\Users\godki\AppData\Roaming\orca\agy-sessions\7f3cfa38064d5661cce265d404fc7790\brain\0b5e5ce1-1e73-4843-8ec1-2004391b9562"
)
PILOT_RAW_DIR = REPO_ROOT / "Map-Production" / "Pilot-3Maps-3Styles" / "Raw"
CHAR_ROOT = Path(
    r"C:\Users\godki\orca\workspaces\Astella\Character-resource\Character-Production\Playable12-Sephiria-Tiny"
)
BOSS_BASE = Path(r"C:\Users\godki\orca\workspaces\Astella\boss-reasource\Boss-Production")
BOSS_PILOT = BOSS_BASE / "Part1-AllBosses-Sephiria" / "Party8-Style-Pilot" / "Native"
BOSS_HARD_PROPS = BOSS_BASE / "Part1-AllBosses-Sephiria" / "Proposals-Hard-5Designs"

OUT_ROOT = REPO_ROOT / "Map-Production" / "Part1-AllMaps-StyleA"
RAW_DIR = OUT_ROOT / "Raw"
NAT_DIR = OUT_ROOT / "Native-960x600"
EXPORT_DIR = OUT_ROOT / "Astella2D-Export"
SHEET_PATH = OUT_ROOT / "Preview-Part1-All7Maps-Showcase.png"
HTML_PATHS = [
    OUT_ROOT / "index.html",
    REPO_ROOT / "맵_파트1_전체7종_통합갤러리.html",
]

TARGET_W, TARGET_H = 960, 600

HERO_PATHS = {
    "guardian": CHAR_ROOT / "BossMatched-5Concepts/03_compact_chunky_34px/Animations/Idle/front_right/guardian_c_idle_front_right_f00.png",
    "lance": CHAR_ROOT / "BossMatched-37px-Party8/02_lance_knight/Animations/Idle/02_lance_knight_idle_front_right_8f.png",
    "chrono": CHAR_ROOT / "BossMatched-37px-Party8/04_chronomancer/Animations/Idle/04_chronomancer_idle_front_right_8f.png",
    "nebula": CHAR_ROOT / "BossMatched-37px-Party8/11_nebula_mage/Animations/Idle/11_nebula_mage_idle_front_right_8f.png",
}

# Prefer Party8-Style-Pilot sprites where available, fall back to Confirmed Normal/Hard sprites
BOSS_SPECS = {
    "s1_normal": {"path": BOSS_PILOT / "s1_normal.png", "fx": 48, "fy": 86, "label": "마을 수호 석상 (Party8 96px)"},
    "s1_hard": {"path": BOSS_PILOT / "s1_hard.png", "fx": 64, "fy": 118, "label": "고대 봉쇄 거신 (Party8 128px)"},
    "s2_normal": {"path": BOSS_PILOT / "s2_flora_normal.png", "fx": 48, "fy": 86, "label": "플로라 기어 (Party8 96px)"},
    "s2_hard": {"path": BOSS_HARD_PROPS / "Native-128px/s2_flora/s2_flora_hard_prop_C.png", "fx": 64, "fy": 118, "label": "황금 태엽 거미여왕 (128px)"},
    "s3_normal": {"path": BOSS_BASE / "Stage3-Campanella-Sephiria/01_normal/Native-96px/s3_campanella_normal_front_right.png", "fx": 48, "fy": 86, "label": "울리지 않는 대종 캄파넬라 (96px)"},
    "s3_hard": {"path": BOSS_HARD_PROPS / "Native-128px/s3_campanella/s3_campanella_hard_prop_C.png", "fx": 64, "fy": 118, "label": "천문 대성당 오르간종 (128px)"},
    "s4_normal": {"path": BOSS_BASE / "Stage4-Marionette-Sephiria/01_normal/Native-96px/s4_marionette_normal_front_right.png", "fx": 48, "fy": 86, "label": "기억의 인형사 마리오네트 (96px)"},
    "s4_hard": {"path": BOSS_BASE / "Stage4-Marionette-Sephiria/02_hard/Native-128px/s4_marionette_hard_front_right.png", "fx": 64, "fy": 118, "label": "각성 4손 대역인형 (128px)"},
    "s5_normal": {"path": BOSS_PILOT / "s5_justitia_normal.png", "fx": 48, "fy": 86, "label": "천칭 유스티티아 (Party8 96px)"},
    "s5_hard": {"path": BOSS_PILOT / "s5_justitia_hard.png", "fx": 64, "fy": 118, "label": "대성당 아치날개 군주 (Party8 128px)"},
    "s6_alpha_normal": {"path": BOSS_BASE / "Stage6-JanusAlpha-Sephiria/01_normal/Native-96px/s6_alpha_normal_front_right.png", "fx": 48, "fy": 86, "label": "야누스 · 알파 (96px)"},
    "s6_omega_normal": {"path": BOSS_BASE / "Stage6-JanusOmega-Sephiria/01_normal/Native-96px/s6_omega_normal_front_right.png", "fx": 48, "fy": 86, "label": "야누스 · 오메가 (96px)"},
    "s6_alpha_hard": {"path": BOSS_HARD_PROPS / "Twin-Janus-Unified/Native-128px/s6_unified3_alpha.png", "fx": 64, "fy": 118, "label": "각성 알파 · 백금 천구 거신 (128px)"},
    "s6_omega_hard": {"path": BOSS_HARD_PROPS / "Twin-Janus-Unified/Native-128px/s6_unified3_omega.png", "fx": 64, "fy": 118, "label": "각성 오메가 · 질풍 용기사 (128px)"},
}

ALL_MAPS = [
    {
        "id": "00_lobby_sanctuary",
        "export_name": "iso_lobby",
        "key": "lobby",
        "stage_tag": "대기실 · HUB",
        "title": "여명의 성소",
        "en": "Sanctuary of Dawn",
        "boss_title": "원정 준비 · 4인 파티 집결지",
        "raw_src": BRAIN_DIR / "00_lobby_v3_no_arch.jpg",
        "fit_mode": "crop",
        "story": "완벽한 4꼭짓점 마름모 + 남/북 성소 다리 · 12시 원형 시계판 · I~IV시 푸른 꽃 · IX~XII시 잠든 4수정관 · 북쪽 대성당 진출교 · 조율대 · 허수아비",
        "gimmick_desc": "남쪽 진입교 → 북쪽 진출교 & 상단 대성당 아치문 · 북서쪽 별자리 조율대(루트/특성) · 동쪽 허수아비 전투 연습",
        "center": (480, 316),
        "bosses_normal": [],
        "bosses_hard": [],
        "heroes": [
            ("guardian", 412, 326, False),
            ("lance", 456, 352, False),
            ("chrono", 514, 344, True),
            ("nebula", 548, 306, True),
        ],
    },
    {
        "id": "01_stage1_village_square",
        "export_name": "iso_stage1",
        "key": "stage1",
        "stage_tag": "Stage 1",
        "title": "마을 광장",
        "en": "Village Square",
        "boss_title": "마을 수호 석상 → 고대 봉쇄 거신",
        "raw_src": BRAIN_DIR / "01_stage1_v2_diamond_paths_1797910841263.jpg",
        "fit_mode": "crop",
        "story": "완벽한 4꼭짓점 마름모 + 남쪽 진입로 & 북쪽 성문 진출로 · 중앙 황금 수호 문양 · 70%/25% 봉쇄 석벽 균열 룬 성벽 · 4모서리 룬",
        "gimmick_desc": "방패 충격파 십자 · 중심→외곽 도넛 · [카운터] 성문 쇄도 · 70%/25% 봉쇄 석벽 균열 파쇄",
        "center": (480, 304),
        "bosses_normal": [("s1_normal", 480, 298, False)],
        "bosses_hard": [("s1_hard", 480, 298, False)],
        "heroes": [
            ("guardian", 412, 332, False),
            ("lance", 548, 336, True),
            ("chrono", 380, 366, False),
            ("nebula", 574, 368, True),
        ],
    },
    {
        "id": "02_stage2_glasshouse",
        "export_name": "iso_stage2",
        "key": "stage2",
        "stage_tag": "Stage 2",
        "title": "기억의 유리 온실",
        "en": "Glasshouse of Memory",
        "boss_title": "플로라 기어 → 황금 태엽 거미여왕",
        "raw_src": BRAIN_DIR / "02_stage2_v2_diamond_paths_1797910837627.jpg",
        "fit_mode": "crop",
        "story": "완벽한 4꼭짓점 마름모 + 남/북 정원 진입·진출 아치길 · 4분할 유리 바닥 아래 발광 푸른 뿌리 & 황동 나침반 · 우상단 이리스 발코니",
        "gimmick_desc": "시곗바늘 반면 가위질 · 기생 태엽 덩굴(12m 절단) · 50% 이리스 씨앗 투척 청록 안전지대 2곳",
        "center": (480, 314),
        "bosses_normal": [("s2_normal", 480, 308, False)],
        "bosses_hard": [("s2_hard", 480, 308, False)],
        "heroes": [
            ("guardian", 408, 340, False),
            ("lance", 550, 344, True),
            ("chrono", 386, 378, False),
            ("nebula", 568, 380, True),
        ],
    },
    {
        "id": "03_stage3_bell_tower",
        "export_name": "iso_stage3",
        "key": "stage3",
        "stage_tag": "Stage 3",
        "title": "침묵의 종루",
        "en": "Bell Tower of Silence",
        "boss_title": "울리지 않는 대종 캄파넬라 → 천문 오르간종",
        "raw_src": BRAIN_DIR / "03_stage3_v2_diamond_paths_1797910907246.jpg",
        "fit_mode": "crop",
        "story": "완벽한 4꼭짓점 마름모 + 남쪽 석조 계단 진입로 & 북쪽 아치 천공 다리 · 4사분면 황금 공명판(I~IV) · 종을 막은 푸른 망토와 사슬",
        "gimmick_desc": "침묵의 조율(I→II→III→IV 공명판 순차 밟기) · [카운터] 사슬 폭주 · 40% 강제 타종 무력화",
        "center": (480, 306),
        "bosses_normal": [("s3_normal", 480, 302, False)],
        "bosses_hard": [("s3_hard", 480, 304, False)],
        "heroes": [
            ("guardian", 406, 336, False),
            ("lance", 554, 336, True),
            ("chrono", 374, 374, False),
            ("nebula", 584, 374, True),
        ],
    },
    {
        "id": "04_stage4_opera_theater",
        "export_name": "iso_stage4",
        "key": "stage4",
        "stage_tag": "Stage 4",
        "title": "버려진 오페라 극장",
        "en": "Abandoned Opera Theater",
        "boss_title": "기억의 인형사 마리오네트 → 각성 4손 대역인형",
        "raw_src": BRAIN_DIR / "04_stage4_v2_diamond_paths_1797910840965.jpg",
        "fit_mode": "crop",
        "story": "완벽한 4꼭짓점 체크 대리석 마름모 + 남쪽 레드카펫 진입 계단 & 북쪽 인형극 무대 연결 계단 · 천장 황금 실 · 마네킹 관객석",
        "gimmick_desc": "배역 지정(등 뒤 황금 실 파괴 구출) · 추적 조명 산개 · 30% 과거 인형극 무력화 & 관리자 방화벽",
        "center": (480, 344),
        "bosses_normal": [("s4_normal", 480, 334, False)],
        "bosses_hard": [("s4_hard", 480, 338, False)],
        "heroes": [
            ("guardian", 412, 366, False),
            ("lance", 548, 366, True),
            ("chrono", 388, 398, False),
            ("nebula", 572, 398, True),
        ],
    },
    {
        "id": "05_stage5_courthouse",
        "export_name": "iso_stage5",
        "key": "stage5",
        "stage_tag": "Stage 5",
        "title": "성채 재판소",
        "en": "Citadel Courthouse",
        "boss_title": "죄업의 천칭 유스티티아 → 대성당 아치날개 군주",
        "raw_src": BRAIN_DIR / "05_stage5_v4_convex_diamond_1797911083687.jpg",
        "fit_mode": "crop",
        "story": "완벽한 4꼭짓점 볼록 마름모 + 남쪽 진입 계단(등가교환 법전) & 북쪽 판사석 연결 계단 · 중앙 X=0 경계선 & 좌/우 천칭 · 6인 석상 배심원",
        "gimmick_desc": "수평 심판(좌/우 천칭 질량 합계 일치 · 중앙 띠 금지) · [카운터] 집행 돌진 · 35% 판결문 무력화",
        "center": (480, 348),
        "bosses_normal": [("s5_normal", 480, 322, False)],
        "bosses_hard": [("s5_hard", 480, 326, False)],
        "heroes": [
            ("guardian", 374, 354, False),
            ("chrono", 414, 386, False),
            ("lance", 586, 354, True),
            ("nebula", 546, 386, True),
        ],
    },
    {
        "id": "06_stage6_clocktower_gate",
        "export_name": "iso_stage6",
        "key": "stage6",
        "stage_tag": "Stage 6 · FINALE",
        "title": "시계탑 정문",
        "en": "Clocktower Main Gate",
        "boss_title": "쌍둥이 문지기 야누스 알파 & 오메가 (공유 HP)",
        "raw_src": BRAIN_DIR / "06_stage6_v2_diamond_paths_1797910840633.jpg",
        "fit_mode": "crop",
        "story": "천구 아밀러리 대시계 성채(측면 육교 제거) + 남쪽 진입교 & 북쪽 정문 통로 · 무기 용접 격리문 & 3줄 붉은 봉인 사슬 · 4개 쇠말뚝 · 침잠 태엽",
        "gimmick_desc": "60% 네 말뚝 4인 동시 당기기(2초 겹침) · 쌍둥이 푸른 더블 카운터(서로 다른 2인 정면 차단)",
        "center": (480, 396),
        "bosses_normal": [
            ("s6_alpha_normal", 410, 380, False),
            ("s6_omega_normal", 550, 380, True),
        ],
        "bosses_hard": [
            ("s6_alpha_hard", 406, 386, False),
            ("s6_omega_hard", 554, 386, True),
        ],
        "heroes": [
            ("guardian", 356, 424, False),
            ("lance", 604, 424, True),
            ("chrono", 434, 464, False),
            ("nebula", 526, 464, True),
        ],
    },
]


def load_font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    candidates = [
        r"C:\Windows\Fonts\malgunbd.ttf" if bold else r"C:\Windows\Fonts\malgun.ttf",
        r"C:\Windows\Fonts\arialbd.ttf" if bold else r"C:\Windows\Fonts\arial.ttf",
    ]
    for c in candidates:
        if Path(c).exists():
            return ImageFont.truetype(c, size)
    return ImageFont.load_default()


def load_party8_hero(path: Path) -> Image.Image:
    im = Image.open(path).convert("RGBA")
    if im.width >= im.height * 4:
        fw = im.width // 8
        im = im.crop((0, 0, fw, im.height))
    bb = im.getbbox()
    if not bb:
        return Image.new("RGBA", (64, 64), (0, 0, 0, 0))
    crop = im.crop(bb)
    out = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
    ox = (64 - crop.width) // 2
    oy = 58 - crop.height
    out.alpha_composite(crop, (max(0, ox), max(0, oy)))
    return out


def convert_to_native_pixel_map(raw_path: Path, out_path: Path, fit_mode: str = "crop", max_colors: int = 96) -> Image.Image:
    """
    Convert 16:9 raw artwork to exact 960x600 (16:10, PPU=16) without distorting the 2:1 isometric angle.
    - 'crop': center-crop horizontally from 16:9 to 16:10 (trims ~5% left/right outer margin).
    - 'soft_pad_16_10': for ultra-wide arenas (e.g. Stage 6 where outer lantern tips sit at x~5%),
      extend top/bottom slightly with edge-matched sky/chasm rows before resizing so ZERO perimeter landmarks clip!
    """
    im = Image.open(raw_path).convert("RGB")
    w, h = im.size
    target_aspect = TARGET_W / TARGET_H  # 1.6

    if fit_mode == "soft_pad_16_10" and (w / h) > target_aspect:
        # Keep full width (only trim 1.5% outer margin) and gently extend top sky + bottom chasm to hit exact 16:10
        trim = int(round(w * 0.015))
        im = im.crop((trim, 0, w - trim, h))
        w, h = im.size
        need_h = int(round(w / target_aspect))
        extra = max(0, need_h - h)
        pad_top = extra // 2
        pad_bot = extra - pad_top
        canvas = Image.new("RGB", (w, need_h))
        # Extend top starry sky cleanly using flipped/mirrored top strip blended with top row
        if pad_top > 0:
            top_strip = im.crop((0, 0, w, min(pad_top, h))).transpose(Image.Transpose.FLIP_TOP_BOTTOM)
            if top_strip.height < pad_top:
                top_strip = top_strip.resize((w, pad_top), Image.Resampling.BILINEAR)
            canvas.paste(top_strip, (0, 0))
        canvas.paste(im, (0, pad_top))
        if pad_bot > 0:
            bot_strip = im.crop((0, max(0, h - pad_bot), w, h)).transpose(Image.Transpose.FLIP_TOP_BOTTOM)
            if bot_strip.height < pad_bot:
                bot_strip = bot_strip.resize((w, pad_bot), Image.Resampling.BILINEAR)
            canvas.paste(bot_strip, (0, pad_top + h))
        im = canvas
    else:
        cur_aspect = w / h
        if cur_aspect > target_aspect:
            new_w = int(round(h * target_aspect))
            left = (w - new_w) // 2
            im = im.crop((left, 0, left + new_w, h))
        elif cur_aspect < target_aspect:
            new_h = int(round(w / target_aspect))
            top = (h - new_h) // 2
            im = im.crop((0, top, w, top + new_h))

    im = im.resize((TARGET_W, TARGET_H), Image.Resampling.LANCZOS)
    im = ImageEnhance.Sharpness(im).enhance(1.18)
    q = im.quantize(colors=max_colors, method=Image.Quantize.FASTOCTREE, dither=Image.Dither.NONE)
    rgb = q.convert("RGB")
    rgb.save(out_path, format="PNG", optimize=True)
    return rgb


def pil_to_data_uri(im: Image.Image) -> str:
    buf = io.BytesIO()
    im.save(buf, format="PNG", optimize=True)
    return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode("ascii")


def pil_to_webp_uri(im: Image.Image, quality: int = 92) -> str:
    buf = io.BytesIO()
    im.save(buf, format="WEBP", quality=quality, method=6)
    return "data:image/webp;base64," + base64.b64encode(buf.getvalue()).decode("ascii")


def draw_ground_shadow(base: Image.Image, cx: int, cy: int, rx: int, ry: int, alpha: int = 120) -> None:
    ov = Image.new("RGBA", base.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    d.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=(14, 10, 24, alpha))
    base.alpha_composite(ov)


def composite_map(
    map_im: Image.Image,
    m: dict,
    heroes: dict[str, Image.Image],
    bosses: dict[str, tuple[Image.Image, int, int]],
    hard: bool = False,
) -> Image.Image:
    canvas = map_im.convert("RGBA")
    ents: list[tuple[int, str, Image.Image, int, int, int, int]] = []

    b_list = m["bosses_hard"] if hard else m["bosses_normal"]
    for bid, bx, by, flip in b_list:
        bim, fx, fy = bosses[bid]
        if flip:
            bim = bim.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
        ents.append((by, "boss", bim, bx, by, fx, fy))

    for hkey, hx, hy, flip in m["heroes"]:
        him = heroes[hkey]
        if flip:
            him = him.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
        ents.append((hy, "hero", him, hx, hy, 32, 58))

    ents.sort(key=lambda e: e[0])
    for _, kind, spr, px, py, fx, fy in ents:
        if kind == "boss":
            draw_ground_shadow(canvas, px, py, 28, 12, alpha=130)
        else:
            draw_ground_shadow(canvas, px, py, 11, 5, alpha=115)
        canvas.alpha_composite(spr, (px - fx, py - fy))
    return canvas


def fit_text(draw: ImageDraw.ImageDraw, text: str, font, max_px: float) -> str:
    t = text
    while len(t) > 10 and draw.textlength(t, font=font) > max_px:
        t = t[:-2] + "…"
    return t


def build_master_sheet(
    native_maps: dict[str, Image.Image],
    heroes: dict[str, Image.Image],
    bosses: dict[str, tuple[Image.Image, int, int]],
) -> None:
    """
    Layout:
      Top hero card: Lobby (Sanctuary of Dawn) centered wide (780x488) with story & specs sidebar
      Below: 3 rows x 2 columns for Stage 1 ~ Stage 6 (each 780x488) with 1:1 Party8 heroes & confirmed bosses!
    """
    f_title = load_font(28, bold=True)
    f_sub = load_font(15, bold=False)
    f_card = load_font(17, bold=True)
    f_tag = load_font(13, bold=True)
    f_sm = load_font(13, bold=False)

    pad = 26
    gap = 20
    cw, ch = 720, 450  # exact 16:10
    foot_h = 68
    card_h = ch + foot_h + 40

    W = pad * 2 + cw * 2 + gap
    top_h = 98
    # Row 0: Lobby (left) + Part 1 World Overview Panel (right)
    # Rows 1..3: Stage 1&2, Stage 3&4, Stage 5&6
    H = top_h + 4 * (card_h + gap) + 14

    sheet = Image.new("RGBA", (W, H), (14, 13, 23, 255))
    d = ImageDraw.Draw(sheet)

    d.text(
        (pad, 16),
        "ASTELLA PART 1 · 확정 화풍(시안 A · 클린 스테인드글라스) 전체 7개 맵 통합 쇼케이스",
        fill=(246, 214, 124, 255),
        font=f_title,
    )
    d.text(
        (pad, 54),
        "대기실(여명의 성소) + Stage 1~6 보스 전장 · 960×600 (PPU 16 · 2:1 아이소메트릭) · Party8 37px 신캐 & 확정 보스 1:1 실배치",
        fill=(182, 198, 232, 255),
        font=f_sub,
    )

    def draw_map_card(x0: int, y0: int, m: dict):
        d.rounded_rectangle(
            [x0, y0, x0 + cw, y0 + card_h],
            radius=12,
            fill=(23, 22, 37, 255),
            outline=(158, 128, 228, 210),
            width=2,
        )
        # Card top bar (prevent title/boss overlap by measuring exact remaining width)
        tag_w = int(d.textlength(m["stage_tag"], font=f_tag)) + 20
        d.rounded_rectangle([x0 + 12, y0 + 8, x0 + 12 + tag_w, y0 + 32], radius=6, fill=(200, 155, 255, 255))
        d.text((x0 + 22, y0 + 11), m["stage_tag"], fill=(20, 15, 32, 255), font=f_tag)
        title_str = f"{m['title']} ({m['en']})"
        tx = x0 + 22 + tag_w
        max_title_w = cw - (tx - x0) - 220
        title_fit = fit_text(d, title_str, f_card, max_title_w)
        d.text((tx, y0 + 9), title_fit, fill=(248, 246, 254, 255), font=f_card)

        avail_boss_w = max(120, (x0 + cw - 14) - (tx + d.textlength(title_fit, font=f_card) + 16))
        boss_lbl = fit_text(d, m["boss_title"], f_sm, avail_boss_w)
        bw = d.textlength(boss_lbl, font=f_sm)
        d.text((x0 + cw - bw - 14, y0 + 12), boss_lbl, fill=(244, 202, 96, 255), font=f_sm)

        comp = composite_map(native_maps[m["id"]], m, heroes, bosses, hard=False)
        thumb = comp.resize((cw - 4, ch), Image.Resampling.LANCZOS)
        sheet.paste(thumb, (x0 + 2, y0 + 38))

        # Footer
        fy = y0 + 38 + ch + 8
        d.text((x0 + 14, fy), fit_text(d, f"스토리 · {m['story']}", f_sm, cw - 28), fill=(216, 220, 240, 255), font=f_sm)
        d.text((x0 + 14, fy + 24), fit_text(d, f"기믹 · {m['gimmick_desc']}", f_sm, cw - 28), fill=(118, 232, 186, 255), font=f_sm)
        d.text((x0 + 14, fy + 46), f"Astella2D Export: {m['export_name']}.png  |  Native: {m['id']}.png (960×600)", fill=(142, 148, 182, 255), font=f_sm)

    # Row 0 Left: Lobby
    draw_map_card(pad, top_h, ALL_MAPS[0])

    # Row 0 Right: Part 1 Narrative & Technical Spec Card
    rx0, ry0 = pad + cw + gap, top_h
    d.rounded_rectangle([rx0, ry0, rx0 + cw, ry0 + card_h], radius=12, fill=(22, 21, 36, 255), outline=(244, 202, 96, 180), width=2)
    d.text((rx0 + 24, ry0 + 22), "ASTELLA PART 1 · 맵 리소스 제작 기준 (시안 A 확정)", fill=(244, 202, 96, 255), font=f_card)
    lines = [
        ("화풍 통일", "Party8 37px 신캐 & 신보스와 100% 일치하는 클린 2단계 스테인드글라스 도트"),
        ("외곽선 / 명도", "#211b2b 다크 보라잉크 1px 외곽선 · 진주화이트 건축 + 차분한 보라슬레이트 바닥"),
        ("전투 시인성", "바닥 채도·명도를 절제해 붉은 AoE · 금색 카운터 · 보라 무력화 · 안전지대가 선명"),
        ("규격 호환", "960×600 (16:10 · PPU 16 · 2:1 아이소메트릭 마름모), Astella 2D 직결 규격"),
        ("", ""),
        ("Part 1 서사 흐름 (여명의 성소 → 시계탑 정문)", ""),
        ("  대기실", "여명의 성소 — 12시 시계판 · I~IV시 푸른 헌화 · IX~XII시 잠든 4관 · 조율대"),
        ("  Stage 1", "마을 광장 — 수호 석상 · 균열 룬 봉쇄 성벽 · 중앙 수호 문양"),
        ("  Stage 2", "기억의 유리 온실 — 플로라 기어 · 유리 바닥 아래 발광 푸른 뿌리 · 이리스 발코니"),
        ("  Stage 3", "침묵의 종루 — 캄파넬라 · 4사분면 황금 공명판(I~IV) · 종을 막은 푸른 망토"),
        ("  Stage 4", "버려진 오페라 극장 — 마리오네트 · 체크 대리석 주무대 · 북쪽 인형극 무대 & 마네킹"),
        ("  Stage 5", "성채 재판소 — 유스티티아 · 좌/우 천칭 구역 & 중앙 경계선 · 6인 석상 배심원 · 법전"),
        ("  Stage 6", "시계탑 정문 — 쌍둥이 야누스 · 용접 격리문 & 3줄 붉은 봉인 사슬 · 4개 쇠말뚝"),
    ]
    ly = ry0 + 62
    for k, v in lines:
        if not k and not v:
            ly += 12
            continue
        if not v:
            d.text((rx0 + 24, ly), k, fill=(200, 155, 255, 255), font=f_card)
            ly += 30
            continue
        d.text((rx0 + 24, ly), k, fill=(109, 242, 180, 255), font=f_tag)
        d.text((rx0 + 132, ly), fit_text(d, v, f_sm, cw - 156), fill=(224, 226, 244, 255), font=f_sm)
        ly += 32

    # Rows 1..3: Stages 1~6
    for idx, m in enumerate(ALL_MAPS[1:]):
        r = 1 + idx // 2
        c = idx % 2
        x0 = pad + c * (cw + gap)
        y0 = top_h + r * (card_h + gap)
        draw_map_card(x0, y0, m)

    sheet.convert("RGB").save(SHEET_PATH, format="PNG", optimize=True)
    print(f"Saved Part 1 7-Map Showcase Sheet: {SHEET_PATH} ({W}x{H})")


def build_html_gallery(
    native_maps: dict[str, Image.Image],
    heroes: dict[str, Image.Image],
    bosses: dict[str, tuple[Image.Image, int, int]],
) -> None:
    map_uris = {mid: pil_to_webp_uri(im, quality=92) for mid, im in native_maps.items()}
    hero_uris = {hk: pil_to_data_uri(im) for hk, im in heroes.items()}
    boss_uris = {bk: pil_to_data_uri(im) for bk, (im, _, _) in bosses.items()}

    maps_client = []
    for m in ALL_MAPS:
        maps_client.append({k: v for k, v in m.items() if k != "raw_src"})

    payload = {
        "maps": maps_client,
        "mapUris": map_uris,
        "heroUris": hero_uris,
        "bossUris": boss_uris,
        "bossMeta": {
            bk: {"fx": fx, "fy": fy, "label": BOSS_SPECS[bk]["label"]}
            for bk, (_, fx, fy) in bosses.items()
        },
    }
    data_json = json.dumps(payload, ensure_ascii=False)

    html = f"""<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=2.5" />
<title>ASTELLA PART 1 · 확정 시안 A 전체 7개 맵 통합 갤러리</title>
<style>
  :root {{
    --bg: #0e0d17; --panel: #161524; --card: #1d1c30; --border: #353258;
    --gold: #f4ca60; --mint: #6df2b4; --violet: #c89bff; --cyan: #67d8ff; --rose: #ff7c94;
    --text: #f4f3fc; --muted: #a6a7c8;
  }}
  * {{ box-sizing: border-box; }}
  html, body {{
    margin: 0; padding: 0; max-width: 100%; overflow-x: clip;
    background: var(--bg); color: var(--text);
    font-family: "Pretendard", "Malgun Gothic", -apple-system, BlinkMacSystemFont, sans-serif;
    line-height: 1.45;
  }}
  header {{
    position: sticky; top: 0; z-index: 40;
    background: rgba(14, 13, 23, 0.96); backdrop-filter: blur(10px);
    border-bottom: 1px solid var(--border); padding: 12px 16px;
  }}
  .wrap {{ max-width: 1620px; margin: 0 auto; }}
  .hdr-top {{ display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 10px; }}
  h1 {{ margin: 0; font-size: clamp(16px, 2vw, 22px); color: var(--gold); }}
  .sub {{ font-size: 12px; color: var(--muted); margin-top: 2px; }}
  .toolbar {{
    display: flex; flex-wrap: wrap; gap: 8px; align-items: center;
    margin-top: 10px; padding-top: 10px; border-top: 1px solid rgba(255,255,255,0.07);
  }}
  .grp {{ display: flex; flex-wrap: wrap; align-items: center; gap: 5px; margin-right: 10px; }}
  .grp-lbl {{ font-size: 11px; color: var(--muted); font-weight: 700; margin-right: 2px; }}
  .btn {{
    background: #23213a; color: var(--text); border: 1px solid #3f3b64;
    border-radius: 8px; padding: 5px 10px; font-size: 12px; cursor: pointer;
    transition: all 0.14s ease;
  }}
  .btn:hover {{ border-color: #8278c2; background: #2d2a49; }}
  .btn.active {{ background: var(--gold); color: #161321; border-color: var(--gold); font-weight: 800; }}
  .btn.active-mint {{ background: var(--mint); color: #0a2016; border-color: var(--mint); font-weight: 800; }}
  .btn.active-violet {{ background: var(--violet); color: #1a1029; border-color: var(--violet); font-weight: 800; }}
  .btn.active-rose {{ background: var(--rose); color: #260a12; border-color: var(--rose); font-weight: 800; }}
  .btn.active-cyan {{ background: var(--cyan); color: #091d28; border-color: var(--cyan); font-weight: 800; }}

  main {{ max-width: 1620px; margin: 0 auto; padding: 16px; }}
  .grid-2 {{ display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 16px; }}
  .grid-1 {{ display: grid; grid-template-columns: 1fr; gap: 18px; }}
  @media (max-width: 1080px) {{ .grid-2 {{ grid-template-columns: 1fr; }} }}

  .map-card {{
    background: var(--card); border: 1px solid var(--border); border-radius: 14px;
    overflow: hidden; display: flex; flex-direction: column;
    transition: border-color 0.14s ease;
  }}
  .map-card:hover {{ border-color: rgba(200, 155, 255, 0.85); }}
  .map-card.wide-hero {{ grid-column: 1 / -1; }}
  .card-hdr {{
    padding: 11px 14px; display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 8px;
    background: rgba(255,255,255,0.02); border-bottom: 1px solid rgba(255,255,255,0.07);
  }}
  .title-wrap {{ display: flex; align-items: center; gap: 8px; flex-wrap: wrap; }}
  .pill {{ font-size: 11px; font-weight: 800; padding: 3px 9px; border-radius: 999px; background: var(--violet); color: #191026; }}
  .map-title {{ font-size: 16px; font-weight: 800; }}
  .map-en {{ font-size: 12px; color: var(--muted); }}
  .boss-tag {{ font-size: 12px; color: var(--gold); font-weight: 700; }}
  .zoom-btn {{
    background: rgba(255,255,255,0.08); color: var(--text); border: 1px solid rgba(255,255,255,0.16);
    border-radius: 6px; padding: 4px 9px; font-size: 11.5px; cursor: pointer;
  }}
  .zoom-btn:hover {{ background: var(--gold); color: #161321; border-color: var(--gold); font-weight: 700; }}

  .canvas-wrap {{
    position: relative; width: 100%; background: #090810; cursor: zoom-in;
    display: flex; justify-content: center; align-items: center; overflow: auto;
  }}
  canvas.map-cv {{
    display: block; width: 100%; height: auto;
    image-rendering: pixelated; image-rendering: crisp-edges;
  }}
  .wide-hero canvas.map-cv, .grid-1 canvas.map-cv {{
    width: auto; max-width: 100%;
  }}
  .card-foot {{ padding: 11px 14px; display: flex; flex-direction: column; gap: 5px; font-size: 12.5px; }}
  .story-line {{ color: #d5d7f0; }}
  .gimmick-line {{ color: var(--mint); font-size: 12px; }}
  .meta-line {{ font-size: 11px; color: var(--muted); display: flex; justify-content: space-between; flex-wrap: wrap; gap: 8px; margin-top: 2px; }}

  .modal {{
    position: fixed; inset: 0; z-index: 100; display: none;
    background: rgba(8, 7, 15, 0.95); backdrop-filter: blur(8px);
    flex-direction: column; padding: 14px;
  }}
  .modal.open {{ display: flex; }}
  .modal-bar {{
    max-width: 1580px; width: 100%; margin: 0 auto 10px;
    display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 8px;
    background: var(--panel); border: 1px solid var(--border); border-radius: 10px; padding: 8px 12px;
  }}
  .modal-body {{
    flex: 1; overflow: auto; display: flex; align-items: center; justify-content: center; padding: 8px;
  }}
  #modalCanvas {{
    image-rendering: pixelated; image-rendering: crisp-edges;
    border: 1px solid rgba(255,255,255,0.18); border-radius: 8px;
    box-shadow: 0 20px 60px rgba(0,0,0,0.68);
  }}
  .kbd {{ font-size: 10.5px; padding: 1px 5px; border-radius: 4px; background: #2b2846; border: 1px solid #4d477a; color: #ddd; }}
</style>
</head>
<body>
<header>
  <div class="wrap">
    <div class="hdr-top">
      <div>
        <h1>ASTELLA PART 1 · 확정 화풍(시안 A) 전체 7개 맵 통합 갤러리</h1>
        <div class="sub">클린 스테인드글라스 (Party8 통일 · #211b2b 외곽선) · 960×600 (PPU 16 · 2:1 아이소메트릭) · 대기실 + Stage 1~6 완전체</div>
      </div>
      <div class="grp">
        <button class="btn active" id="viewGridBtn" onclick="setViewMode('grid')">2열 갤러리</button>
        <button class="btn" id="viewSingleBtn" onclick="setViewMode('single')">1열 원배율 (960×600)</button>
      </div>
    </div>
    <div class="toolbar">
      <div class="grp">
        <span class="grp-lbl">맵 이동</span>
        <button class="btn active" data-map="all" onclick="setMapFilter('all')">전체 7맵</button>
        <button class="btn" data-map="lobby" onclick="setMapFilter('lobby')">대기실</button>
        <button class="btn" data-map="stage1" onclick="setMapFilter('stage1')">S1 광장</button>
        <button class="btn" data-map="stage2" onclick="setMapFilter('stage2')">S2 온실</button>
        <button class="btn" data-map="stage3" onclick="setMapFilter('stage3')">S3 종루</button>
        <button class="btn" data-map="stage4" onclick="setMapFilter('stage4')">S4 극장</button>
        <button class="btn" data-map="stage5" onclick="setMapFilter('stage5')">S5 재판소</button>
        <button class="btn" data-map="stage6" onclick="setMapFilter('stage6')">S6 정문</button>
      </div>
      <div class="grp">
        <span class="grp-lbl">1:1 인게임 검증</span>
        <button class="btn active-mint" id="togHeroes" onclick="toggleOpt('heroes')">파티 4인 (37px)</button>
        <button class="btn active-violet" id="togBoss" onclick="toggleOpt('boss')">보스 표시</button>
        <button class="btn" id="togHard" onclick="toggleOpt('hard')">하드 각성 보스 (128px)</button>
        <button class="btn active-cyan" id="togTelegraph" onclick="toggleOpt('telegraph')">고유 기믹 · 장판</button>
        <button class="btn" id="togGrid" onclick="toggleOpt('grid')">16×16 마름모 그리드</button>
      </div>
    </div>
  </div>
</header>

<main>
  <div id="galleryRoot"></div>
</main>

<div class="modal" id="modal">
  <div class="modal-bar">
    <div style="display:flex;align-items:center;gap:10px;flex-wrap:wrap;">
      <strong id="modalTitle" style="color:var(--gold);font-size:15px;"></strong>
      <span id="modalDesc" style="color:var(--muted);font-size:12px;"></span>
    </div>
    <div style="display:flex;align-items:center;gap:6px;flex-wrap:wrap;">
      <button class="btn" onclick="stepModal(-1)">◀ 이전 <span class="kbd">←</span></button>
      <button class="btn" onclick="stepModal(1)">다음 ▶ <span class="kbd">→</span></button>
      <span style="width:1px;height:18px;background:var(--border);margin:0 4px;"></span>
      <button class="btn" onclick="toggleOpt('hard')">노멀↔하드 <span class="kbd">H</span></button>
      <button class="btn" onclick="toggleOpt('telegraph')">장판 <span class="kbd">T</span></button>
      <button class="btn" onclick="setModalScale(1)">1×</button>
      <button class="btn" onclick="setModalScale(1.25)">1.25×</button>
      <button class="btn" onclick="setModalScale(1.5)">1.5×</button>
      <button class="btn" onclick="setModalScale(2)">2×</button>
      <button class="btn" onclick="closeModal()">닫기 <span class="kbd">ESC</span></button>
    </div>
  </div>
  <div class="modal-body" onclick="if(event.target===this)closeModal()">
    <canvas id="modalCanvas" width="960" height="600"></canvas>
  </div>
</div>

<script>
const DATA = {data_json};
const state = {{
  mapFilter: 'all',
  viewMode: 'grid',
  heroes: true,
  boss: true,
  hard: false,
  telegraph: true,
  grid: false,
  modalIdx: -1,
  modalScale: 1.25,
}};
const imgCache = {{ maps: {{}}, heroes: {{}}, bosses: {{}} }};

function loadImg(src) {{
  return new Promise(res => {{ const im = new Image(); im.onload = () => res(im); im.src = src; }});
}}

async function preloadAll() {{
  const tasks = [];
  for (const [k, v] of Object.entries(DATA.mapUris)) tasks.push(loadImg(v).then(im => imgCache.maps[k] = im));
  for (const [k, v] of Object.entries(DATA.heroUris)) tasks.push(loadImg(v).then(im => imgCache.heroes[k] = im));
  for (const [k, v] of Object.entries(DATA.bossUris)) tasks.push(loadImg(v).then(im => imgCache.bosses[k] = im));
  await Promise.all(tasks);
  renderGallery();
}}

function drawIsoEllipse(ctx, cx, cy, rx, ry, fill, stroke, lw = 2) {{
  ctx.save();
  ctx.beginPath();
  ctx.ellipse(cx, cy, rx, ry, 0, 0, Math.PI * 2);
  if (fill) {{ ctx.fillStyle = fill; ctx.fill(); }}
  if (stroke) {{ ctx.strokeStyle = stroke; ctx.lineWidth = lw; ctx.stroke(); }}
  ctx.restore();
}}

function drawIsoDiamond(ctx, cx, cy, rx, ry, fill, stroke, lw = 2, dash = []) {{
  ctx.save();
  ctx.setLineDash(dash);
  ctx.beginPath();
  ctx.moveTo(cx, cy - ry);
  ctx.lineTo(cx + rx, cy);
  ctx.lineTo(cx, cy + ry);
  ctx.lineTo(cx - rx, cy);
  ctx.closePath();
  if (fill) {{ ctx.fillStyle = fill; ctx.fill(); }}
  if (stroke) {{ ctx.strokeStyle = stroke; ctx.lineWidth = lw; ctx.stroke(); }}
  ctx.restore();
}}

function drawTelegraphs(ctx, m) {{
  const [cx, cy] = m.center;
  ctx.save();
  if (m.key === 'lobby') {{
    drawIsoEllipse(ctx, cx, cy - 102, 38, 19, 'rgba(109,242,180,0.22)', 'rgba(109,242,180,0.92)', 2);
    drawIsoEllipse(ctx, cx - 72, cy - 58, 28, 14, 'rgba(103,216,255,0.22)', 'rgba(103,216,255,0.92)', 2);
    drawIsoEllipse(ctx, cx + 152, cy - 2, 26, 13, 'rgba(244,202,96,0.22)', 'rgba(244,202,96,0.92)', 2);
  }} else if (m.key === 'stage1') {{
    drawIsoEllipse(ctx, cx, cy, 86, 43, 'rgba(235,52,68,0.25)', 'rgba(255,98,108,0.92)', 2);
    ctx.fillStyle = 'rgba(235,52,68,0.20)';
    ctx.strokeStyle = 'rgba(255,105,112,0.85)';
    ctx.lineWidth = 1.5;
    for (const [dx, dy] of [[1, 0.5], [-1, 0.5]]) {{
      const len = 180, hw = 18;
      const nx = -dy * hw, ny = dx * hw;
      ctx.beginPath();
      ctx.moveTo(cx - dx*len + nx, cy - dy*len + ny);
      ctx.lineTo(cx + dx*len + nx, cy + dy*len + ny);
      ctx.lineTo(cx + dx*len - nx, cy + dy*len - ny);
      ctx.lineTo(cx - dx*len - nx, cy - dy*len - ny);
      ctx.closePath();
      ctx.fill(); ctx.stroke();
    }}
    drawIsoEllipse(ctx, cx, cy + 44, 34, 17, 'rgba(244,202,96,0.24)', 'rgba(255,224,112,0.95)', 2);
  }} else if (m.key === 'stage2') {{
    ctx.beginPath();
    ctx.moveTo(cx, cy - 118); ctx.lineTo(cx + 220, cy); ctx.lineTo(cx, cy + 118); ctx.closePath();
    ctx.fillStyle = 'rgba(235,52,68,0.22)'; ctx.fill();
    ctx.strokeStyle = 'rgba(255,100,110,0.88)'; ctx.lineWidth = 2; ctx.stroke();
    drawIsoEllipse(ctx, cx - 108, cy - 12, 46, 23, 'rgba(72,240,255,0.26)', 'rgba(130,250,255,0.95)', 2.5);
    drawIsoEllipse(ctx, cx + 108, cy - 12, 46, 23, 'rgba(72,240,255,0.26)', 'rgba(130,250,255,0.95)', 2.5);
    const h0 = m.heroes[0], h1 = m.heroes[1];
    ctx.strokeStyle = '#f4ca60'; ctx.lineWidth = 2.5; ctx.setLineDash([6, 4]);
    ctx.beginPath(); ctx.moveTo(h0[1], h0[2]-14); ctx.lineTo(h1[1], h1[2]-14); ctx.stroke();
  }} else if (m.key === 'stage3') {{
    // 4 Resonance Plates I~IV + 40% purple stagger ring
    const plates = [[cx-132, cy-58, 'I', true], [cx+132, cy-58, 'II', false], [cx+132, cy+80, 'III', false], [cx-132, cy+80, 'IV', false]];
    for (const [px, py, roman, act] of plates) {{
      drawIsoEllipse(ctx, px, py, 44, 22, act ? 'rgba(244,202,96,0.34)' : 'rgba(109,242,180,0.18)', act ? '#ffe070' : '#6df2b4', 2.5);
    }}
    drawIsoEllipse(ctx, cx, cy, 78, 39, 'rgba(176,104,255,0.22)', 'rgba(210,152,255,0.95)', 2.5);
  }} else if (m.key === 'stage4') {{
    // Half-stage red slash + 4 spotlight circles + golden rescue thread + North firewall line
    ctx.beginPath();
    ctx.moveTo(cx, cy - 126); ctx.lineTo(cx - 240, cy); ctx.lineTo(cx, cy + 126); ctx.closePath();
    ctx.fillStyle = 'rgba(235,52,68,0.22)'; ctx.fill();
    ctx.strokeStyle = 'rgba(255,100,110,0.88)'; ctx.lineWidth = 2; ctx.stroke();
    for (const [, hx, hy] of m.heroes) {{
      drawIsoEllipse(ctx, hx, hy, 28, 14, 'rgba(244,202,96,0.20)', 'rgba(255,216,104,0.9)', 2);
    }}
    // North firewall barrier in front of puppet stage
    ctx.strokeStyle = 'rgba(103,216,255,0.95)'; ctx.lineWidth = 4;
    ctx.beginPath(); ctx.moveTo(cx - 94, cy - 142); ctx.lineTo(cx + 94, cy - 142); ctx.stroke();
  }} else if (m.key === 'stage5') {{
    // Left vs Right scale zones + Center deadzone warning + 35% purple verdict ring
    drawIsoEllipse(ctx, cx - 102, cy + 4, 64, 32, 'rgba(103,216,255,0.18)', 'rgba(130,225,255,0.92)', 2.5);
    drawIsoEllipse(ctx, cx + 102, cy + 4, 64, 32, 'rgba(244,202,96,0.18)', 'rgba(255,218,112,0.92)', 2.5);
    ctx.fillStyle = 'rgba(235,52,68,0.26)';
    ctx.fillRect(cx - 7, cy - 118, 14, 240);
    drawIsoEllipse(ctx, cx, cy - 22, 54, 27, 'rgba(176,104,255,0.22)', 'rgba(210,152,255,0.92)', 2);
  }} else if (m.key === 'stage6') {{
    // 4 Winch Stake rings + Twin Blue Counter indicators in front of Alpha & Omega
    const stakes = [[218, 424], [374, 496], [586, 496], [742, 424]];
    for (const [sx, sy] of stakes) {{
      drawIsoEllipse(ctx, sx, sy, 30, 15, 'rgba(255,112,126,0.24)', 'rgba(255,148,156,0.95)', 2);
    }}
    // Twin Blue Double Counter rings (Janus unique blue counter!)
    drawIsoEllipse(ctx, 410, 418, 36, 18, 'rgba(72,185,255,0.28)', 'rgba(128,225,255,0.98)', 2.5);
    drawIsoEllipse(ctx, 550, 418, 36, 18, 'rgba(72,185,255,0.28)', 'rgba(128,225,255,0.98)', 2.5);
  }}
  ctx.restore();
}}

function drawAstellaGrid(ctx) {{
  const cx = 480, cy = 286, RX = 256, RY = 128;
  ctx.save();
  drawIsoDiamond(ctx, cx, cy, RX, RY, 'rgba(103,216,255,0.06)', 'rgba(103,216,255,0.88)', 2);
  drawIsoDiamond(ctx, cx, cy, 237, 118, null, 'rgba(109,242,180,0.85)', 1.5, [6, 4]);
  ctx.strokeStyle = 'rgba(103,216,255,0.28)';
  ctx.lineWidth = 1;
  for (let i = 1; i < 8; i++) {{
    const t = i / 8;
    ctx.beginPath(); ctx.moveTo(cx - RX + t*RX, cy - t*RY); ctx.lineTo(cx + t*RX, cy + RY - t*RY); ctx.stroke();
    ctx.beginPath(); ctx.moveTo(cx + RX - t*RX, cy - t*RY); ctx.lineTo(cx - t*RX, cy + RY - t*RY); ctx.stroke();
  }}
  ctx.restore();
}}

function drawComposite(canvas, m) {{
  const ctx = canvas.getContext('2d');
  ctx.imageSmoothingEnabled = false;
  ctx.clearRect(0, 0, 960, 600);

  const mapImg = imgCache.maps[m.id];
  if (mapImg) ctx.drawImage(mapImg, 0, 0, 960, 600);
  if (state.grid) drawAstellaGrid(ctx);
  if (state.telegraph) drawTelegraphs(ctx, m);

  const ents = [];
  const bList = state.hard ? m.bosses_hard : m.bosses_normal;
  if (state.boss && bList) {{
    for (const [bid, bx, by, flip] of bList) {{
      if (imgCache.bosses[bid]) {{
        const bm = DATA.bossMeta[bid];
        ents.push({{ y: by, kind: 'boss', img: imgCache.bosses[bid], x: bx, fx: bm.fx, fy: bm.fy, flip }});
      }}
    }}
  }}
  if (state.heroes) {{
    for (const [hk, hx, hy, flip] of m.heroes) {{
      if (imgCache.heroes[hk]) {{
        ents.push({{ y: hy, kind: 'hero', img: imgCache.heroes[hk], x: hx, fx: 32, fy: 58, flip }});
      }}
    }}
  }}

  ents.sort((a, b) => a.y - b.y);
  for (const e of ents) {{
    if (e.kind === 'boss') drawIsoEllipse(ctx, e.x, e.y, state.hard ? 34 : 26, state.hard ? 15 : 11, 'rgba(14,10,24,0.50)', null);
    else drawIsoEllipse(ctx, e.x, e.y, 11, 5, 'rgba(14,10,24,0.45)', null);

    ctx.save();
    ctx.imageSmoothingEnabled = false;
    if (e.flip) {{
      ctx.translate(e.x, e.y - e.fy);
      ctx.scale(-1, 1);
      ctx.drawImage(e.img, -e.fx, 0);
    }} else {{
      ctx.drawImage(e.img, e.x - e.fx, e.y - e.fy);
    }}
    ctx.restore();
  }}
}}

function renderGallery() {{
  const root = document.getElementById('galleryRoot');
  const visible = state.mapFilter === 'all' ? DATA.maps : DATA.maps.filter(m => m.key === state.mapFilter);
  const gridCls = state.viewMode === 'grid' && state.mapFilter === 'all' ? 'grid-2' : 'grid-1';

  root.innerHTML = `<div class="${{gridCls}}">` + visible.map(m => {{
    const idx = DATA.maps.findIndex(x => x.id === m.id);
    const wide = (state.mapFilter === 'all' && state.viewMode === 'grid' && m.key === 'lobby') ? 'wide-hero' : '';
    return `
      <article class="map-card ${{wide}}">
        <div class="card-hdr">
          <div class="title-wrap">
            <span class="pill">${{m.stage_tag}}</span>
            <span class="map-title">${{m.title}}</span>
            <span class="map-en">(${{m.en}})</span>
          </div>
          <div style="display:flex;align-items:center;gap:10px;flex-wrap:wrap;">
            <span class="boss-tag">${{m.boss_title}}</span>
            <button class="zoom-btn" onclick="openModal(${{idx}})">확대 검사</button>
          </div>
        </div>
        <div class="canvas-wrap" onclick="openModal(${{idx}})">
          <canvas class="map-cv" id="cv_${{m.id}}" width="960" height="600"></canvas>
        </div>
        <div class="card-foot">
          <div class="story-line"><strong>스토리 ·</strong> ${{m.story}}</div>
          <div class="gimmick-line"><strong>기믹 ·</strong> ${{m.gimmick_desc}}</div>
          <div class="meta-line">
            <span>Native: Native-960x600/${{m.id}}.png</span>
            <span>Astella2D Export: Astella2D-Export/${{m.export_name}}.png (960×600 · PPU 16)</span>
          </div>
        </div>
      </article>`;
  }}).join('') + `</div>`;

  redrawAll();
}}

function redrawAll() {{
  const visible = state.mapFilter === 'all' ? DATA.maps : DATA.maps.filter(m => m.key === state.mapFilter);
  for (const m of visible) {{
    const cv = document.getElementById('cv_' + m.id);
    if (cv) drawComposite(cv, m);
  }}
  if (state.modalIdx >= 0) drawModal();
}}

function setMapFilter(key) {{
  state.mapFilter = key;
  document.querySelectorAll('[data-map]').forEach(b => b.classList.toggle('active', b.dataset.map === key));
  renderGallery();
}}

function setViewMode(mode) {{
  state.viewMode = mode;
  document.getElementById('viewGridBtn').classList.toggle('active', mode === 'grid');
  document.getElementById('viewSingleBtn').classList.toggle('active', mode === 'single');
  renderGallery();
}}

function toggleOpt(key) {{
  state[key] = !state[key];
  const cfg = {{
    heroes: ['togHeroes', 'active-mint'],
    boss: ['togBoss', 'active-violet'],
    hard: ['togHard', 'active-rose'],
    telegraph: ['togTelegraph', 'active-cyan'],
    grid: ['togGrid', 'active'],
  }};
  const [id, cls] = cfg[key];
  document.getElementById(id).classList.toggle(cls, state[key]);
  redrawAll();
}}

function openModal(idx) {{
  state.modalIdx = idx;
  document.getElementById('modal').classList.add('open');
  drawModal();
}}

function stepModal(delta) {{
  if (state.modalIdx < 0) return;
  state.modalIdx = (state.modalIdx + delta + DATA.maps.length) % DATA.maps.length;
  drawModal();
}}

function setModalScale(sc) {{
  state.modalScale = sc;
  drawModal();
}}

function drawModal() {{
  const m = DATA.maps[state.modalIdx];
  if (!m) return;
  const modeTag = state.hard ? '하드 각성 (128px)' : '노멀 (96px)';
  document.getElementById('modalTitle').textContent = `[${{m.stage_tag}}] ${{m.title}} — ${{modeTag}}`;
  document.getElementById('modalDesc').textContent = m.gimmick_desc;
  const cv = document.getElementById('modalCanvas');
  cv.style.width = Math.round(960 * state.modalScale) + 'px';
  cv.style.height = Math.round(600 * state.modalScale) + 'px';
  drawComposite(cv, m);
}}

function closeModal() {{
  state.modalIdx = -1;
  document.getElementById('modal').classList.remove('open');
}}

window.addEventListener('keydown', (e) => {{
  if (state.modalIdx < 0) return;
  if (e.key === 'Escape') closeModal();
  else if (e.key === 'ArrowLeft') stepModal(-1);
  else if (e.key === 'ArrowRight') stepModal(1);
  else if (e.key.toLowerCase() === 'h') toggleOpt('hard');
  else if (e.key.toLowerCase() === 't') toggleOpt('telegraph');
}});

preloadAll();
</script>
</body>
</html>
"""

    for path in HTML_PATHS:
        path.write_text(html, encoding="utf-8")
        print(f"Saved Part 1 All-7-Maps HTML Gallery: {path} ({path.stat().st_size / 1024:.1f} KB)")


def main() -> None:
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    NAT_DIR.mkdir(parents=True, exist_ok=True)
    EXPORT_DIR.mkdir(parents=True, exist_ok=True)

    heroes = {k: load_party8_hero(p) for k, p in HERO_PATHS.items()}
    bosses = {}
    for k, spec in BOSS_SPECS.items():
        if not spec["path"].exists():
            raise FileNotFoundError(f"Missing boss sprite: {spec['path']}")
        bosses[k] = (Image.open(spec["path"]).convert("RGBA"), spec["fx"], spec["fy"])

    native_maps: dict[str, Image.Image] = {}
    manifest_entries = []
    for m in ALL_MAPS:
        src = m["raw_src"]
        if not src.exists():
            raise FileNotFoundError(f"Missing raw map image: {src}")
        raw_dst = RAW_DIR / f"{m['id']}.jpg"
        shutil.copy2(src, raw_dst)

        # Clean horizontal mirror polish on Stage 6 upper-left stained-glass lancets (mirrors clean right geometric glass)
        if m["id"] == "06_stage6_clocktower_gate":
            s6_im = Image.open(raw_dst).convert("RGB")
            w6, _ = s6_im.size
            # Mirror clean upper-right geometric lancet region (x=910..1015, y=0..165) onto upper-left twin (x=329..434)
            right_patch = s6_im.crop((w6 - 434, 0, w6 - 329, 165)).transpose(Image.Transpose.FLIP_LEFT_RIGHT)
            s6_im.paste(right_patch, (329, 0))
            s6_im.save(raw_dst, format="JPEG", quality=96)

        nat_dst = NAT_DIR / f"{m['id']}.png"
        im = convert_to_native_pixel_map(raw_dst, nat_dst, fit_mode=m["fit_mode"], max_colors=96)
        native_maps[m["id"]] = im

        exp_dst = EXPORT_DIR / f"{m['export_name']}.png"
        shutil.copy2(nat_dst, exp_dst)
        print(f"Built {m['id']}.png & Astella2D-Export/{m['export_name']}.png (960x600)")

        manifest_entries.append({
            "id": m["id"],
            "exportFile": f"{m['export_name']}.png",
            "stageTag": m["stage_tag"],
            "titleKo": m["title"],
            "titleEn": m["en"],
            "sizePx": [TARGET_W, TARGET_H],
            "ppu": 16,
            "pivotNormalized": [0.5, 314.0 / 600.0],
            "centerPx": list(m["center"]),
            "story": m["story"],
            "gimmick": m["gimmick_desc"],
        })

    manifest = {
        "style": "Style A — Clean Stained-Glass Cathedral (Party8 Unified, #211b2b outline)",
        "projection": "2:1 Isometric Diamond",
        "sizePx": [TARGET_W, TARGET_H],
        "ppu": 16,
        "maps": manifest_entries,
    }
    (EXPORT_DIR / "map-manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )

    build_master_sheet(native_maps, heroes, bosses)
    build_html_gallery(native_maps, heroes, bosses)
    print("DONE: All 7 Part 1 Style A maps, Astella2D exports, showcase sheet, and interactive gallery built.")


if __name__ == "__main__":
    main()
