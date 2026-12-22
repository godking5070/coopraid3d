"""
Astella Part 1 — Map Resource Pilot Builder (3 Representative Maps x 3 Styles = 9 Proposals)
Maps:
  0. Lobby  — 여명의 성소 (Sanctuary of Dawn)
  1. Stage 1 — 마을 광장 (Village Square · Village Guardian)
  2. Stage 2 — 기억의 유리 온실 (Glasshouse of Memory · Flora Gear)

Styles:
  A. 클린 스테인드글라스 아키텍처 (Clean Stained-Glass Cathedral · 정통 Party8 화풍)
  B. 파스텔 여명 아틀리에 (Luminous Pastel Dawn Storybook · 세피리아×여명 감성)
  C. 심연 천문대 고대비 (Astral Obsidian Raid-Focus · FF14×로아 전투 시인성 극대화)

Outputs:
  Map-Production/Pilot-3Maps-3Styles/
    - Raw/<id>.jpg
    - Native-960x600/<id>.png  (960x600, 16:10, PPU=16, 2:1 isometric pixel-art quantized)
    - Preview-MapPilot-3Maps-3Styles.png (3x3 comparison sheet with 1:1 Party8 heroes & bosses)
    - index.html (Interactive HTML comparison gallery with live 1:1 sprite/boss/telegraph/grid toggles)
  Plus root convenience copy:
    - <repo_root>/맵_파일럿_3종_화풍비교갤러리.html
"""
from __future__ import annotations

import base64
import io
import json
import shutil
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFont

REPO_ROOT = Path(__file__).resolve().parents[2]
BRAIN_DIR = Path(
    r"C:\Users\godki\AppData\Roaming\orca\agy-sessions\7f3cfa38064d5661cce265d404fc7790\brain\0b5e5ce1-1e73-4843-8ec1-2004391b9562"
)
CHAR_ROOT = Path(
    r"C:\Users\godki\orca\workspaces\Astella\Character-resource\Character-Production\Playable12-Sephiria-Tiny"
)
BOSS_ROOT = Path(
    r"C:\Users\godki\orca\workspaces\Astella\boss-reasource\Boss-Production\Part1-AllBosses-Sephiria\Party8-Style-Pilot\Native"
)

OUT_ROOT = REPO_ROOT / "Map-Production" / "Pilot-3Maps-3Styles"
RAW_DIR = OUT_ROOT / "Raw"
NAT_DIR = OUT_ROOT / "Native-960x600"
SHEET_PATH = OUT_ROOT / "Preview-MapPilot-3Maps-3Styles.png"
HTML_PATHS = [
    OUT_ROOT / "index.html",
    REPO_ROOT / "맵_파일럿_3종_화풍비교갤러리.html",
]

TARGET_W, TARGET_H = 960, 600

STYLES = {
    "A": {
        "code": "A",
        "name": "시안 A · 클린 스테인드글라스",
        "en": "Clean Stained-Glass Cathedral",
        "badge": "정통 Party8 통일 화풍",
        "accent": "#c89bff",
        "desc": "Party8 신캐·신보스의 진주화이트·로열 보라남청·천상 황금 + #211b2b 잉크선을 맵 건축과 바닥까지 순도 높게 통일한 정통 스타일",
        "pros": "캐릭터·보스 화풍 일체감 최고, 차분한 미드다크 바닥으로 붉은·금색 장판 가독성 우수",
    },
    "B": {
        "code": "B",
        "name": "시안 B · 파스텔 여명 아틀리에",
        "en": "Luminous Pastel Dawn Storybook",
        "badge": "세피리아×여명 감성",
        "accent": "#6df2b4",
        "desc": "세피리아 특유의 따스하고 생동감 있는 파스텔 도트 감성에 여명 햇살·스테인드글라스 색감을 얹은 밝은 판타지 스타일",
        "pros": "맵 자체의 시각적 매력·판타지 몰입감 최고, 어둡지 않은 감성적인 인디 레이드 분위기",
    },
    "C": {
        "code": "C",
        "name": "시안 C · 심연 천문대 고대비",
        "en": "Astral Obsidian Raid-Focus",
        "badge": "FF14×로아 전투 시인성",
        "accent": "#f4ca60",
        "desc": "딥 미드나잇/옵시디언 바닥 위에 시계 눈금·봉인진·푸른 뿌리 회로만 정교하게 발광시켜 전투 시인성을 극대화한 고대비 레이드 스타일",
        "pros": "파티 스킬 VFX·장판·밝은 37px 캐릭터 실루엣의 대비가 가장 선명, 보스전 집중도 최상",
    },
}

MAPS = [
    {
        "key": "lobby",
        "stage_tag": "대기실 · HUB",
        "title": "여명의 성소",
        "en": "Sanctuary of Dawn",
        "boss_id": None,
        "boss_hard_id": None,
        "story": "12시 원형 시계판 바닥(I~IV시 선발대 추모 푸른 꽃 · IX~XII시 잠든 4개 관) · 북쪽 출발 아치문 · 별자리 조율대 · 동쪽 훈련 허수아비",
        "proposals": [
            {
                "id": "lobby_A_stained_glass",
                "style": "A",
                "raw": "lobby_a_stained_glass_1797904706256.jpg",
                "note": "별빛 해자와 폭포로 둘러싸인 로열 인디고 석재 성소 · 12시 황금 시계판 · 북쪽 스테인드글라스 문 · 4개 백자 수정관",
                "center": (480, 316),
                "heroes": [
                    ("guardian", 412, 326, False),
                    ("lance", 456, 352, False),
                    ("chrono", 514, 344, True),
                    ("nebula", 548, 306, True),
                ],
            },
            {
                "id": "lobby_B_pastel_dawn",
                "style": "B",
                "raw": "lobby_b_pastel_dawn_1797904714590.jpg",
                "note": "여명 구름 위 부유 성소 정원 · 따뜻한 라벤더 아이보리 타일 · 햇살 속 푸른 헌화 · 금빛 아치 아래 4개 수정관",
                "center": (480, 304),
                "heroes": [
                    ("guardian", 408, 316, False),
                    ("lance", 456, 342, False),
                    ("chrono", 512, 336, True),
                    ("nebula", 554, 298, True),
                ],
            },
            {
                "id": "lobby_C_astral_obsidian",
                "style": "C",
                "raw": "lobby_c_astral_obsidian_1797904709079.jpg",
                "note": "거대 황금 톱니바퀴와 별하늘 위 흑요석 성소 · 발광 청록-황금 12시 천문 시계 · 보라 수정관 4기 · 동쪽 허수아비 구역",
                "center": (480, 304),
                "heroes": [
                    ("guardian", 394, 316, False),
                    ("lance", 448, 356, False),
                    ("chrono", 522, 344, True),
                    ("nebula", 566, 294, True),
                ],
            },
        ],
    },
    {
        "key": "stage1",
        "stage_tag": "Stage 1 · 보스전",
        "title": "마을 광장",
        "en": "Village Square · Guardian",
        "boss_id": "s1_normal",
        "boss_hard_id": "s1_hard",
        "story": "마을을 지키던 고대 석상/가고일 타이탄의 결전 광장 · 중앙 황금 수호 문양 · 70%/25% 봉쇄 석벽을 암시하는 균열 룬 성벽 · 북쪽 성문",
        "proposals": [
            {
                "id": "stage1_A_stained_glass",
                "style": "A",
                "raw": "stage1_a_stained_glass_1797904653748.jpg",
                "note": "Party8 신캐와 완벽 통일된 진주화이트 성벽 + 황금 봉인 균열 · 차분한 보라슬레이트 바닥 · 4모서리 다이아 룬 · 북쪽 성채 문",
                "center": (480, 304),
                "boss_pos": (480, 298),
                "heroes": [
                    ("guardian", 412, 332, False),
                    ("lance", 548, 336, True),
                    ("chrono", 380, 366, False),
                    ("nebula", 574, 368, True),
                ],
            },
            {
                "id": "stage1_B_pastel_dawn",
                "style": "B",
                "raw": "stage1_b_pastel_dawn_1797904678965.jpg",
                "note": "햇살과 이끼가 내린 세피리아 감성 마을 광장 · 중앙 황금 방패 모자이크 · 황금 수정 기둥 · 초원 디딤돌과 들꽃",
                "center": (480, 314),
                "boss_pos": (480, 306),
                "heroes": [
                    ("guardian", 412, 340, False),
                    ("lance", 548, 342, True),
                    ("chrono", 384, 374, False),
                    ("nebula", 570, 376, True),
                ],
            },
            {
                "id": "stage1_C_astral_obsidian",
                "style": "C",
                "raw": "stage1_c_astral_obsidian_1797904674488.jpg",
                "note": "밤안개 성채 위 고대비 흑요석 광장 · 중앙 보라-황금 수호 봉인진 · 균열 룬이 빛나는 흉벽 · 쌍둥이 북쪽 성문 오벨리스크",
                "center": (480, 300),
                "boss_pos": (480, 294),
                "heroes": [
                    ("guardian", 416, 326, False),
                    ("lance", 544, 330, True),
                    ("chrono", 388, 358, False),
                    ("nebula", 566, 360, True),
                ],
            },
        ],
    },
    {
        "key": "stage2",
        "stage_tag": "Stage 2 · 보스전",
        "title": "기억의 유리 온실",
        "en": "Glasshouse of Memory · Flora Gear",
        "boss_id": "s2_flora_normal",
        "boss_hard_id": None,
        "story": "선발대 4명을 추모하는 태엽 정원 · 4분할 유리 바닥 아래 발광 푸른 뿌리 & 황동 태엽 · 외곽 푸른 헌화 · 우상단 빈 이리스 발코니",
        "proposals": [
            {
                "id": "stage2_A_stained_glass",
                "style": "A",
                "raw": "stage2_a_stained_glass_v2_1797904670130.jpg",
                "note": "어두운 청록 유리 4분할 바닥 아래 발광 푸른 뿌리 + 중앙 황동 시계나침반 · 고딕 황동 아치 · 우상단 이리스 발코니 · 달빛 정원",
                "center": (480, 314),
                "boss_pos": (480, 308),
                "heroes": [
                    ("guardian", 408, 340, False),
                    ("lance", 550, 344, True),
                    ("chrono", 386, 378, False),
                    ("nebula", 568, 380, True),
                ],
            },
            {
                "id": "stage2_B_pastel_dawn",
                "style": "B",
                "raw": "stage2_b_pastel_dawn_1797904677492.jpg",
                "note": "아침 햇살이 투과하는 파스텔 청옥 유리 온실 · 바닥 아래 황금 태엽과 청록 뿌리 · 아이보리-황동 이리스 발코니 · 햇살 정원",
                "center": (480, 314),
                "boss_pos": (480, 308),
                "heroes": [
                    ("guardian", 408, 340, False),
                    ("lance", 550, 344, True),
                    ("chrono", 386, 378, False),
                    ("nebula", 568, 380, True),
                ],
            },
            {
                "id": "stage2_C_astral_obsidian",
                "style": "C",
                "raw": "stage2_c_astral_obsidian_v2_1797904685407.jpg",
                "note": "밤하늘 거대 톱니 위 스모크글라스 온실 · 대칭 발광 푸른 뿌리 & 황금 태엽 회로 · 보라 스테인드글라스 아치 · 우상단 황금 발코니",
                "center": (480, 304),
                "boss_pos": (480, 298),
                "heroes": [
                    ("guardian", 412, 330, False),
                    ("lance", 548, 334, True),
                    ("chrono", 390, 366, False),
                    ("nebula", 564, 368, True),
                ],
            },
        ],
    },
]

HERO_PATHS = {
    "guardian": CHAR_ROOT / "BossMatched-5Concepts/03_compact_chunky_34px/Animations/Idle/front_right/guardian_c_idle_front_right_f00.png",
    "lance": CHAR_ROOT / "BossMatched-37px-Party8/02_lance_knight/Animations/Idle/02_lance_knight_idle_front_right_8f.png",
    "chrono": CHAR_ROOT / "BossMatched-37px-Party8/04_chronomancer/Animations/Idle/04_chronomancer_idle_front_right_8f.png",
    "nebula": CHAR_ROOT / "BossMatched-37px-Party8/11_nebula_mage/Animations/Idle/11_nebula_mage_idle_front_right_8f.png",
}

BOSS_SPECS = {
    "s1_normal": {"path": BOSS_ROOT / "s1_normal.png", "foot_x": 48, "foot_y": 86, "label": "Stage 1 노멀 (96px)"},
    "s1_hard": {"path": BOSS_ROOT / "s1_hard.png", "foot_x": 64, "foot_y": 118, "label": "Stage 1 하드 (128px)"},
    "s2_flora_normal": {"path": BOSS_ROOT / "s2_flora_normal.png", "foot_x": 48, "foot_y": 86, "label": "Stage 2 플로라 기어 (96px)"},
}


def load_font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    candidates = [
        r"C:\Windows\Fonts\malgunbd.ttf" if bold else r"C:\Windows\Fonts\malgun.ttf",
        r"C:\Windows\Fonts\Pretendard-Bold.ttf" if bold else r"C:\Windows\Fonts\Pretendard-Regular.ttf",
        r"C:\Windows\Fonts\arialbd.ttf" if bold else r"C:\Windows\Fonts\arial.ttf",
    ]
    for c in candidates:
        if Path(c).exists():
            return ImageFont.truetype(c, size)
    return ImageFont.load_default()


def load_party8_hero(path: Path) -> Image.Image:
    """Load frame 0 of a 37px Party8 hero sprite normalized to 64x64 with feet at (32, 58)."""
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


def convert_to_native_pixel_map(raw_path: Path, out_path: Path, max_colors: int = 96) -> Image.Image:
    """
    Center-crop 16:9 raw render to exact 16:10 (preserving exact 2:1 isometric angle with zero vertical stretch!),
    resize cleanly to 960x600 (PPU=16 native pixel density matching 37px Party8 heroes),
    crisp sharpen, and quantize cleanly with zero dithering to remove JPEG artifacts.
    """
    im = Image.open(raw_path).convert("RGB")
    w, h = im.size
    target_aspect = TARGET_W / TARGET_H  # 1.6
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

    # Zero-dither fast-octree cel quantization to eliminate JPEG mosquitoes & keep clean 2-step cel blocks
    q = im.quantize(colors=max_colors, method=Image.Quantize.FASTOCTREE, dither=Image.Dither.NONE)
    rgb = q.convert("RGB")
    rgb.save(out_path, format="PNG", optimize=True)
    return rgb


def pil_to_data_uri(im: Image.Image) -> str:
    buf = io.BytesIO()
    im.save(buf, format="PNG", optimize=True)
    b64 = base64.b64encode(buf.getvalue()).decode("ascii")
    return f"data:image/png;base64,{b64}"


def draw_ground_shadow(base: Image.Image, cx: int, cy: int, rx: int, ry: int, alpha: int = 110) -> None:
    ov = Image.new("RGBA", base.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    d.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=(16, 12, 26, alpha))
    base.alpha_composite(ov)


def composite_preview_map(
    map_im: Image.Image,
    prop: dict,
    boss_id: str | None,
    heroes: dict[str, Image.Image],
    bosses: dict[str, tuple[Image.Image, int, int]],
) -> Image.Image:
    """Composite 1:1 Party8 heroes & boss onto the 960x600 map in back-to-front painter's order."""
    canvas = map_im.convert("RGBA")
    entities: list[tuple[int, str, Image.Image, int, int, int, int]] = []

    if boss_id and boss_id in bosses and "boss_pos" in prop:
        bim, bfx, bfy = bosses[boss_id]
        bx, by = prop["boss_pos"]
        entities.append((by, "boss", bim, bx, by, bfx, bfy))

    for hkey, hx, hy, flip in prop["heroes"]:
        him = heroes[hkey]
        if flip:
            him = him.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
        entities.append((hy, "hero", him, hx, hy, 32, 58))

    entities.sort(key=lambda e: e[0])
    for _, kind, spr, px, py, fx, fy in entities:
        if kind == "boss":
            draw_ground_shadow(canvas, px, py, 26, 11, alpha=125)
        else:
            draw_ground_shadow(canvas, px, py, 11, 5, alpha=115)
        canvas.alpha_composite(spr, (px - fx, py - fy))
    return canvas


def build_master_sheet(
    native_maps: dict[str, Image.Image],
    heroes: dict[str, Image.Image],
    bosses: dict[str, tuple[Image.Image, int, int]],
) -> None:
    """Build 3x3 high-res visual comparison PNG sheet with 1:1 Party8 sprites composited."""
    f_title = load_font(26, bold=True)
    f_sub = load_font(14, bold=False)
    f_row = load_font(19, bold=True)
    f_card = load_font(14, bold=True)
    f_sm = load_font(12, bold=False)

    thumb_w, thumb_h = 560, 350  # exact 16:10
    gap_x = 18
    pad = 24
    col_header_h = 46
    row_header_h = 54
    card_footer_h = 54
    row_total_h = row_header_h + thumb_h + card_footer_h + 18

    W = pad * 2 + thumb_w * 3 + gap_x * 2
    top_h = 92 + col_header_h
    H = top_h + len(MAPS) * row_total_h + 24

    sheet = Image.new("RGBA", (W, H), (15, 14, 24, 255))
    d = ImageDraw.Draw(sheet)

    d.text(
        (pad, 16),
        "ASTELLA · 맵 리소스 파일럿 3×3 화풍·구도 비교표 (960×600 · PPU 16 · 2:1 아이소메트릭)",
        fill=(246, 214, 124, 255),
        font=f_title,
    )
    d.text(
        (pad, 52),
        "대기실(여명의 성소) · Stage 1(마을 광장) · Stage 2(기억의 유리 온실) × 화풍 A(클린 스테인드글라스) / B(파스텔 여명) / C(심연 천문대) · Party8 37px 신캐 & 96px 신보스 1:1 실배치",
        fill=(182, 196, 230, 255),
        font=f_sub,
    )

    # Column style headers
    for ci, scode in enumerate(("A", "B", "C")):
        st = STYLES[scode]
        cx0 = pad + ci * (thumb_w + gap_x)
        cy0 = 88
        col_rgb = tuple(int(st["accent"][i : i + 2], 16) for i in (1, 3, 5))
        d.rounded_rectangle([cx0, cy0, cx0 + thumb_w, cy0 + 36], radius=8, fill=(28, 26, 44, 255), outline=(*col_rgb, 255), width=2)
        d.text((cx0 + 14, cy0 + 8), f"{st['name']}  ({st['badge']})", fill=(*col_rgb, 255), font=f_card)

    for ri, m in enumerate(MAPS):
        ry0 = top_h + ri * row_total_h
        d.text(
            (pad, ry0 + 4),
            f"[{m['stage_tag']}]  {m['title']} ({m['en']})",
            fill=(248, 246, 254, 255),
            font=f_row,
        )
        d.text((pad, ry0 + 30), m["story"], fill=(170, 178, 210, 255), font=f_sm)

        for ci, prop in enumerate(m["proposals"]):
            st = STYLES[prop["style"]]
            col_rgb = tuple(int(st["accent"][i : i + 2], 16) for i in (1, 3, 5))
            x0 = pad + ci * (thumb_w + gap_x)
            y0 = ry0 + row_header_h

            d.rounded_rectangle(
                [x0 - 2, y0 - 2, x0 + thumb_w + 2, y0 + thumb_h + card_footer_h + 2],
                radius=10,
                fill=(24, 23, 38, 255),
                outline=(*col_rgb, 185),
                width=2,
            )

            comp = composite_preview_map(native_maps[prop["id"]], prop, m["boss_id"], heroes, bosses)
            thumb = comp.resize((thumb_w, thumb_h), Image.Resampling.LANCZOS)
            sheet.paste(thumb, (x0, y0))

            # Footer note (measure pixel width so Korean text never overflows the card border)
            d.text((x0 + 10, y0 + thumb_h + 8), f"{prop['id']}.png  (960×600)", fill=(*col_rgb, 255), font=f_card)
            note_fit = prop["note"]
            max_px = thumb_w - 20
            while len(note_fit) > 10 and d.textlength(note_fit, font=f_sm) > max_px:
                note_fit = note_fit[:-2] + "…"
            d.text((x0 + 10, y0 + thumb_h + 30), note_fit, fill=(210, 214, 235, 255), font=f_sm)

    sheet.convert("RGB").save(SHEET_PATH, format="PNG", optimize=True)
    print(f"Saved master comparison sheet: {SHEET_PATH} ({W}x{H})")


def build_html_gallery(
    native_maps: dict[str, Image.Image],
    heroes: dict[str, Image.Image],
    bosses: dict[str, tuple[Image.Image, int, int]],
) -> None:
    map_uris = {pid: pil_to_data_uri(im) for pid, im in native_maps.items()}
    hero_uris = {hk: pil_to_data_uri(im) for hk, im in heroes.items()}
    boss_uris = {bk: pil_to_data_uri(im) for bk, (im, _, _) in bosses.items()}

    payload = {
        "styles": STYLES,
        "maps": MAPS,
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
<title>ASTELLA · 맵 리소스 파일럿 3×3 화풍·구도 비교 갤러리</title>
<style>
  :root {{
    --bg: #0f0e18; --panel: #171625; --card: #1d1c30; --border: #343154;
    --gold: #f4ca60; --mint: #6df2b4; --violet: #c89bff; --cyan: #67d8ff;
    --text: #f3f2fb; --muted: #a4a4c6;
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
    background: rgba(15, 14, 24, 0.96); backdrop-filter: blur(10px);
    border-bottom: 1px solid var(--border); padding: 12px 16px;
  }}
  .wrap {{ max-width: 1640px; margin: 0 auto; }}
  .hdr-top {{ display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 10px; }}
  h1 {{ margin: 0; font-size: clamp(16px, 2vw, 22px); color: var(--gold); letter-spacing: -0.01em; }}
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
  .btn:hover {{ border-color: #7c74b8; background: #2c2948; }}
  .btn.active {{ background: var(--gold); color: #161321; border-color: var(--gold); font-weight: 800; }}
  .btn.active-mint {{ background: var(--mint); color: #0b2218; border-color: var(--mint); font-weight: 800; }}
  .btn.active-violet {{ background: var(--violet); color: #191026; border-color: var(--violet); font-weight: 800; }}
  .btn.active-cyan {{ background: var(--cyan); color: #0a1e2a; border-color: var(--cyan); font-weight: 800; }}

  main {{ max-width: 1640px; margin: 0 auto; padding: 16px; }}

  .style-legend {{
    display: grid; grid-template-columns: repeat(auto-fit, minmax(280px, 1fr));
    gap: 10px; margin-bottom: 18px;
  }}
  .legend-card {{
    background: var(--panel); border: 1px solid var(--border); border-radius: 12px;
    padding: 11px 14px; border-left: 4px solid var(--gold);
  }}
  .legend-title {{ font-size: 14px; font-weight: 800; display: flex; align-items: center; gap: 8px; }}
  .legend-badge {{ font-size: 10.5px; padding: 2px 7px; border-radius: 999px; background: rgba(255,255,255,0.08); }}
  .legend-desc {{ font-size: 12px; color: #cfd0ea; margin-top: 5px; }}
  .legend-pros {{ font-size: 11.5px; color: var(--mint); margin-top: 4px; }}

  .map-section {{
    background: var(--panel); border: 1px solid var(--border); border-radius: 14px;
    padding: 16px; margin-bottom: 20px;
  }}
  .sec-hdr {{ display: flex; flex-wrap: wrap; align-items: baseline; justify-content: space-between; gap: 8px; margin-bottom: 12px; }}
  .sec-title {{ font-size: 19px; font-weight: 800; display: flex; align-items: center; gap: 8px; }}
  .stage-pill {{ font-size: 11px; font-weight: 800; padding: 3px 9px; border-radius: 999px; background: #2c284a; color: var(--gold); }}
  .sec-story {{ font-size: 12.5px; color: var(--muted); }}

  .grid-3 {{ display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 14px; }}
  .grid-1 {{ display: grid; grid-template-columns: 1fr; gap: 16px; }}
  @media (max-width: 1150px) {{ .grid-3 {{ grid-template-columns: 1fr; }} }}

  .prop-card {{
    background: var(--card); border: 1px solid #353258; border-radius: 12px;
    overflow: hidden; display: flex; flex-direction: column;
    transition: transform 0.14s ease, border-color 0.14s ease;
  }}
  .prop-card:hover {{ border-color: rgba(244, 202, 96, 0.7); }}
  .card-top {{
    padding: 9px 12px; display: flex; align-items: center; justify-content: space-between; gap: 8px;
    border-bottom: 1px solid rgba(255,255,255,0.07);
  }}
  .card-name {{ font-size: 13.5px; font-weight: 800; }}
  .card-actions {{ display: flex; gap: 6px; align-items: center; }}
  .zoom-btn {{
    background: rgba(255,255,255,0.08); color: var(--text); border: 1px solid rgba(255,255,255,0.16);
    border-radius: 6px; padding: 3px 8px; font-size: 11px; cursor: pointer;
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
  .grid-1 canvas.map-cv {{
    width: auto; max-width: 100%;
  }}
  .card-foot {{ padding: 10px 12px; font-size: 12px; color: #cbcce6; }}
  .card-meta {{ font-size: 11px; color: var(--muted); margin-top: 4px; display: flex; justify-content: space-between; flex-wrap: wrap; gap: 6px; }}

  /* Fullscreen Lightbox Inspector */
  .modal {{
    position: fixed; inset: 0; z-index: 100; display: none;
    background: rgba(8, 7, 15, 0.94); backdrop-filter: blur(8px);
    flex-direction: column; padding: 14px;
  }}
  .modal.open {{ display: flex; }}
  .modal-bar {{
    max-width: 1560px; width: 100%; margin: 0 auto 10px;
    display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 8px;
    background: var(--panel); border: 1px solid var(--border); border-radius: 10px; padding: 8px 12px;
  }}
  .modal-body {{
    flex: 1; overflow: auto; display: flex; align-items: center; justify-content: center;
    padding: 8px;
  }}
  #modalCanvas {{
    image-rendering: pixelated; image-rendering: crisp-edges;
    border: 1px solid rgba(255,255,255,0.16); border-radius: 8px;
    box-shadow: 0 20px 60px rgba(0,0,0,0.65);
  }}
  .kbd {{
    font-size: 10.5px; padding: 1px 5px; border-radius: 4px;
    background: #2b2846; border: 1px solid #4d477a; color: #ddd;
  }}
</style>
</head>
<body>
<header>
  <div class="wrap">
    <div class="hdr-top">
      <div>
        <h1>ASTELLA · 맵 리소스 파일럿 3×3 화풍·구도 비교 갤러리</h1>
        <div class="sub">2:1 아이소메트릭 마름모 (960×600 · PPU 16) · Party8 37px 캐릭터 & 96px/128px 보스 1:1 실배치 · 장판 가독성 실시간 검증</div>
      </div>
      <div class="grp">
        <button class="btn active" id="viewGridBtn" onclick="setViewMode('grid')">3안 나란히 비교</button>
        <button class="btn" id="viewSingleBtn" onclick="setViewMode('single')">1안 크게 보기 (960×600)</button>
      </div>
    </div>
    <div class="toolbar">
      <div class="grp">
        <span class="grp-lbl">맵 필터</span>
        <button class="btn active" data-map="all" onclick="setMapFilter('all')">전체 3맵 (9종)</button>
        <button class="btn" data-map="lobby" onclick="setMapFilter('lobby')">대기실 · 여명의 성소</button>
        <button class="btn" data-map="stage1" onclick="setMapFilter('stage1')">Stage 1 · 마을 광장</button>
        <button class="btn" data-map="stage2" onclick="setMapFilter('stage2')">Stage 2 · 유리 온실</button>
      </div>
      <div class="grp">
        <span class="grp-lbl">1:1 실배치 오버레이</span>
        <button class="btn active-mint" id="togHeroes" onclick="toggleOpt('heroes')">파티 4인 (37px)</button>
        <button class="btn active-violet" id="togBoss" onclick="toggleOpt('boss')">보스 (96px)</button>
        <button class="btn" id="togHardBoss" onclick="toggleOpt('hardBoss')">S1 하드 보스 (128px)</button>
        <button class="btn active-cyan" id="togTelegraph" onclick="toggleOpt('telegraph')">전투 장판 · 기믹</button>
        <button class="btn" id="togGrid" onclick="toggleOpt('grid')">Astella 2D 16×16 마름모</button>
      </div>
    </div>
  </div>
</header>

<main>
  <section class="style-legend" id="styleLegend"></section>
  <div id="galleryRoot"></div>
</main>

<div class="modal" id="modal">
  <div class="modal-bar">
    <div style="display:flex;align-items:center;gap:10px;flex-wrap:wrap;">
      <strong id="modalTitle" style="color:var(--gold);font-size:15px;"></strong>
      <span id="modalNote" style="color:var(--muted);font-size:12px;"></span>
    </div>
    <div style="display:flex;align-items:center;gap:6px;flex-wrap:wrap;">
      <button class="btn" onclick="switchModalStyle('A')">시안 A <span class="kbd">1</span></button>
      <button class="btn" onclick="switchModalStyle('B')">시안 B <span class="kbd">2</span></button>
      <button class="btn" onclick="switchModalStyle('C')">시안 C <span class="kbd">3</span></button>
      <span style="width:1px;height:18px;background:var(--border);margin:0 4px;"></span>
      <button class="btn" onclick="setModalScale(1)">1×</button>
      <button class="btn active" id="sc125" onclick="setModalScale(1.25)">1.25×</button>
      <button class="btn" onclick="setModalScale(1.5)">1.5×</button>
      <button class="btn" onclick="setModalScale(2)">2×</button>
      <span style="width:1px;height:18px;background:var(--border);margin:0 4px;"></span>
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
  hardBoss: false,
  telegraph: true,
  grid: false,
  modalMapKey: null,
  modalStyle: 'A',
  modalScale: 1.25,
}};

const imgCache = {{ maps: {{}}, heroes: {{}}, bosses: {{}} }};

function loadImg(src) {{
  return new Promise((resolve) => {{
    const img = new Image();
    img.onload = () => resolve(img);
    img.src = src;
  }});
}}

async function preloadAll() {{
  const tasks = [];
  for (const [k, v] of Object.entries(DATA.mapUris)) tasks.push(loadImg(v).then(im => imgCache.maps[k] = im));
  for (const [k, v] of Object.entries(DATA.heroUris)) tasks.push(loadImg(v).then(im => imgCache.heroes[k] = im));
  for (const [k, v] of Object.entries(DATA.bossUris)) tasks.push(loadImg(v).then(im => imgCache.bosses[k] = im));
  await Promise.all(tasks);
  renderLegend();
  renderGallery();
}}

function renderLegend() {{
  const root = document.getElementById('styleLegend');
  root.innerHTML = ['A', 'B', 'C'].map(code => {{
    const s = DATA.styles[code];
    return `
      <div class="legend-card" style="border-left-color:${{s.accent}}">
        <div class="legend-title" style="color:${{s.accent}}">
          <span>${{s.name}}</span>
          <span class="legend-badge">${{s.badge}}</span>
        </div>
        <div class="legend-desc">${{s.desc}}</div>
        <div class="legend-pros">★ ${{s.pros}}</div>
      </div>`;
  }}).join('');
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

function drawTelegraphs(ctx, mapKey, prop) {{
  const [cx, cy] = prop.center;
  ctx.save();
  if (mapKey === 'lobby') {{
    // North departure threshold glow + Constellation station ring + Dummy target ring
    drawIsoEllipse(ctx, cx, cy - 102, 40, 20, 'rgba(109,242,180,0.22)', 'rgba(109,242,180,0.9)', 2);
    drawIsoEllipse(ctx, cx - 72, cy - 58, 28, 14, 'rgba(103,216,255,0.20)', 'rgba(103,216,255,0.9)', 2);
    drawIsoEllipse(ctx, cx + 152, cy - 2, 26, 13, 'rgba(244,202,96,0.20)', 'rgba(244,202,96,0.9)', 2);
  }} else if (mapKey === 'stage1') {{
    // Red AoE center circle + outer ring + diagonal Shield Shockwave cross + Gold Counter cone
    drawIsoEllipse(ctx, cx, cy, 86, 43, 'rgba(235,52,68,0.26)', 'rgba(255,95,105,0.92)', 2);
    // Shield shockwave cross arms along isometric axes (2:1)
    ctx.fillStyle = 'rgba(235,52,68,0.22)';
    ctx.strokeStyle = 'rgba(255,105,112,0.85)';
    ctx.lineWidth = 1.5;
    for (const [dx, dy] of [[1, 0.5], [-1, 0.5]]) {{
      const len = 185, hw = 20;
      const nx = -dy * hw, ny = dx * hw;
      ctx.beginPath();
      ctx.moveTo(cx - dx*len + nx, cy - dy*len + ny);
      ctx.lineTo(cx + dx*len + nx, cy + dy*len + ny);
      ctx.lineTo(cx + dx*len - nx, cy + dy*len - ny);
      ctx.lineTo(cx - dx*len - nx, cy - dy*len - ny);
      ctx.closePath();
      ctx.fill();
      ctx.stroke();
    }}
    // Gold Counter front indicator in front of boss
    drawIsoEllipse(ctx, cx, cy + 44, 34, 17, 'rgba(244,202,96,0.24)', 'rgba(255,224,112,0.95)', 2);
  }} else if (mapKey === 'stage2') {{
    // Flora Gear: Right-half Scissor red AoE + Two Cyan Safe Zones (Iris Seed) + Golden Vine Tether
    ctx.beginPath();
    ctx.moveTo(cx, cy - 120);
    ctx.lineTo(cx + 225, cy);
    ctx.lineTo(cx, cy + 120);
    ctx.closePath();
    ctx.fillStyle = 'rgba(235,52,68,0.24)';
    ctx.fill();
    ctx.strokeStyle = 'rgba(255,100,110,0.88)';
    ctx.lineWidth = 2;
    ctx.stroke();

    // Two Iris Seed Cyan Safe Zones (50% wipe mechanic)
    drawIsoEllipse(ctx, cx - 108, cy - 12, 46, 23, 'rgba(72,240,255,0.26)', 'rgba(130,250,255,0.95)', 2.5);
    drawIsoEllipse(ctx, cx + 108, cy - 12, 46, 23, 'rgba(72,240,255,0.26)', 'rgba(130,250,255,0.95)', 2.5);

    // Clockwork Vine tether between two heroes
    const h0 = prop.heroes[0], h1 = prop.heroes[1];
    ctx.strokeStyle = '#f4ca60';
    ctx.lineWidth = 2.5;
    ctx.setLineDash([6, 4]);
    ctx.beginPath();
    ctx.moveTo(h0[1], h0[2] - 14);
    ctx.lineTo(h1[1], h1[2] - 14);
    ctx.stroke();
  }}
  ctx.restore();
}}

function drawAstellaGrid(ctx) {{
  // Exact Astella 2D 16x16 isometric diamond at (cx=480, cy=286, RX=256, RY=128)
  const cx = 480, cy = 286, RX = 256, RY = 128;
  ctx.save();
  drawIsoDiamond(ctx, cx, cy, RX, RY, 'rgba(103,216,255,0.06)', 'rgba(103,216,255,0.88)', 2);
  // Playable clamp boundary (14.8u x 7.4u -> 236.8 x 118.4 px)
  drawIsoDiamond(ctx, cx, cy, 237, 118, null, 'rgba(109,242,180,0.85)', 1.5, [6, 4]);
  // 16x16 grid lines (every 2 tiles for clarity = 8x8 visual subdivisions)
  ctx.strokeStyle = 'rgba(103,216,255,0.28)';
  ctx.lineWidth = 1;
  for (let i = 1; i < 8; i++) {{
    const t = i / 8;
    // NW-SE lines
    ctx.beginPath();
    ctx.moveTo(cx - RX + t * RX, cy - t * RY);
    ctx.lineTo(cx + t * RX, cy + RY - t * RY);
    ctx.stroke();
    // NE-SW lines
    ctx.beginPath();
    ctx.moveTo(cx + RX - t * RX, cy - t * RY);
    ctx.lineTo(cx - t * RX, cy + RY - t * RY);
    ctx.stroke();
  }}
  ctx.restore();
}}

function drawComposite(canvas, mapObj, prop) {{
  const ctx = canvas.getContext('2d');
  ctx.imageSmoothingEnabled = false;
  ctx.clearRect(0, 0, 960, 600);

  const mapImg = imgCache.maps[prop.id];
  if (mapImg) ctx.drawImage(mapImg, 0, 0, 960, 600);

  if (state.grid) drawAstellaGrid(ctx);
  if (state.telegraph) drawTelegraphs(ctx, mapObj.key, prop);

  // Build painter-sorted entities (1:1 exact pixel scale!)
  const ents = [];
  let activeBoss = mapObj.boss_id;
  if (mapObj.key === 'stage1' && state.hardBoss && mapObj.boss_hard_id) {{
    activeBoss = mapObj.boss_hard_id;
  }}
  if (state.boss && activeBoss && imgCache.bosses[activeBoss] && prop.boss_pos) {{
    const bm = DATA.bossMeta[activeBoss];
    ents.push({{
      y: prop.boss_pos[1],
      kind: 'boss',
      img: imgCache.bosses[activeBoss],
      x: prop.boss_pos[0],
      fx: bm.fx,
      fy: bm.fy,
      flip: false,
    }});
  }}
  if (state.heroes) {{
    for (const [hk, hx, hy, flip] of prop.heroes) {{
      if (imgCache.heroes[hk]) {{
        ents.push({{ y: hy, kind: 'hero', img: imgCache.heroes[hk], x: hx, fx: 32, fy: 58, flip }});
      }}
    }}
  }}

  ents.sort((a, b) => a.y - b.y);
  for (const e of ents) {{
    // Ground shadow
    if (e.kind === 'boss') {{
      drawIsoEllipse(ctx, e.x, e.y, 26, 11, 'rgba(14,10,24,0.48)', null);
    }} else {{
      drawIsoEllipse(ctx, e.x, e.y, 11, 5, 'rgba(14,10,24,0.45)', null);
    }}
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
  const visibleMaps = state.mapFilter === 'all' ? DATA.maps : DATA.maps.filter(m => m.key === state.mapFilter);
  const gridCls = state.viewMode === 'grid' ? 'grid-3' : 'grid-1';

  root.innerHTML = visibleMaps.map(m => `
    <section class="map-section">
      <div class="sec-hdr">
        <div class="sec-title">
          <span class="stage-pill">${{m.stage_tag}}</span>
          <span>${{m.title}}</span>
          <span style="font-size:13px;font-weight:500;color:var(--muted);">(${{m.en}})</span>
        </div>
        <div class="sec-story">${{m.story}}</div>
      </div>
      <div class="${{gridCls}}">
        ${{m.proposals.map(p => {{
          const st = DATA.styles[p.style];
          return `
            <div class="prop-card">
              <div class="card-top">
                <span class="card-name" style="color:${{st.accent}}">${{st.name}}</span>
                <div class="card-actions">
                  <button class="zoom-btn" onclick="openModal('${{m.key}}','${{p.style}}')">확대 비교</button>
                </div>
              </div>
              <div class="canvas-wrap" onclick="openModal('${{m.key}}','${{p.style}}')">
                <canvas class="map-cv" id="cv_${{p.id}}" width="960" height="600"></canvas>
              </div>
              <div class="card-foot">
                <div>${{p.note}}</div>
                <div class="card-meta">
                  <span>파일: Native-960x600/${{p.id}}.png</span>
                  <span>규격: 960×600 · PPU 16 · 2:1 ISO</span>
                </div>
              </div>
            </div>`;
        }}).join('')}}
      </div>
    </section>
  `).join('');

  redrawAllCanvases();
}}

function redrawAllCanvases() {{
  const visibleMaps = state.mapFilter === 'all' ? DATA.maps : DATA.maps.filter(m => m.key === state.mapFilter);
  for (const m of visibleMaps) {{
    for (const p of m.proposals) {{
      const cv = document.getElementById('cv_' + p.id);
      if (cv) drawComposite(cv, m, p);
    }}
  }}
  if (state.modalMapKey) drawModal();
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
  const mapBtn = {{
    heroes: ['togHeroes', 'active-mint'],
    boss: ['togBoss', 'active-violet'],
    hardBoss: ['togHardBoss', 'active-violet'],
    telegraph: ['togTelegraph', 'active-cyan'],
    grid: ['togGrid', 'active'],
  }};
  const [id, cls] = mapBtn[key];
  document.getElementById(id).classList.toggle(cls, state[key]);
  redrawAllCanvases();
}}

function openModal(mapKey, styleCode) {{
  state.modalMapKey = mapKey;
  state.modalStyle = styleCode;
  document.getElementById('modal').classList.add('open');
  drawModal();
}}

function switchModalStyle(styleCode) {{
  state.modalStyle = styleCode;
  drawModal();
}}

function setModalScale(sc) {{
  state.modalScale = sc;
  drawModal();
}}

function drawModal() {{
  const m = DATA.maps.find(x => x.key === state.modalMapKey);
  if (!m) return;
  const p = m.proposals.find(x => x.style === state.modalStyle);
  const st = DATA.styles[state.modalStyle];
  document.getElementById('modalTitle').textContent = `[${{m.stage_tag}}] ${{m.title}} — ${{st.name}}`;
  document.getElementById('modalNote').textContent = p.note;
  const cv = document.getElementById('modalCanvas');
  cv.style.width = Math.round(960 * state.modalScale) + 'px';
  cv.style.height = Math.round(600 * state.modalScale) + 'px';
  drawComposite(cv, m, p);
}}

function closeModal() {{
  state.modalMapKey = null;
  document.getElementById('modal').classList.remove('open');
}}

window.addEventListener('keydown', (e) => {{
  if (!state.modalMapKey) return;
  if (e.key === 'Escape') closeModal();
  else if (e.key === '1') switchModalStyle('A');
  else if (e.key === '2') switchModalStyle('B');
  else if (e.key === '3') switchModalStyle('C');
}});

preloadAll();
</script>
</body>
</html>
"""

    for path in HTML_PATHS:
        path.write_text(html, encoding="utf-8")
        print(f"Saved interactive HTML gallery: {path} ({path.stat().st_size / 1024:.1f} KB)")


def main() -> None:
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    NAT_DIR.mkdir(parents=True, exist_ok=True)

    heroes = {k: load_party8_hero(p) for k, p in HERO_PATHS.items()}
    bosses = {
        k: (Image.open(spec["path"]).convert("RGBA"), spec["foot_x"], spec["foot_y"])
        for k, spec in BOSS_SPECS.items()
    }

    native_maps: dict[str, Image.Image] = {}
    for m in MAPS:
        for prop in m["proposals"]:
            src = BRAIN_DIR / prop["raw"]
            if not src.exists():
                raise FileNotFoundError(f"Missing raw image: {src}")
            raw_dst = RAW_DIR / f"{prop['id']}.jpg"
            shutil.copy2(src, raw_dst)

            nat_dst = NAT_DIR / f"{prop['id']}.png"
            native_maps[prop["id"]] = convert_to_native_pixel_map(raw_dst, nat_dst, max_colors=96)
            print(f"Processed {prop['id']}.png -> 960x600")

    build_master_sheet(native_maps, heroes, bosses)
    build_html_gallery(native_maps, heroes, bosses)
    print("DONE: All 9 pilot maps, 3x3 comparison sheet, and interactive HTML viewer built.")


if __name__ == "__main__":
    main()
