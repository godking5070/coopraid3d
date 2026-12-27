"""
Astella Part 1 — Unified Style A Modular 1920x1080 Sanctuary of Dawn (Lobby) Asset Builder
100% single-artist unified Style A pixel art (matching Stages 1~6):
  1. Clean Prop-Free Base Map (lobby_clean_base.png, 1920x1080):
       - Unified hand-painted Style A Sanctuary of Dawn cathedral (`lobby_unified_base_v3`)
       - Spacious 1350x680 2:1 isometric diamond platform with flat golden celestial clockface
       - All 4 seamless arched stone bridges (NW Boss Departure, NE Archway, SW/SE Courtyards)
       - Closed 12 o'clock cathedral wall + balustrade (NO 12h doorway) and closed 6 o'clock balustrade
       - Four symmetrical lion-head waterfalls pouring into the starry reflecting moat
  2. Standalone Transparent RGBA Prop Sprites (Astella2D-1920x1080-Export/Lobby-Props/*.png):
       - Extracted cleanly with zero magenta fringe from unified Style A prop sheet (`lobby_unified_props_sheet_v2`):
         * prop_flowerbed_nw.png / prop_flowerbed_ne.png
         * prop_constellation_orb.png
         * prop_practice_dummy.png
         * prop_coffin_open_sw.png / prop_coffin_open_se.png
         * prop_coffin_closed_se.png / prop_coffin_closed_sw.png
         * prop_wooden_barricade_ne.png
  3. Layout Manifest (Astella2D-1920x1080-Export/Lobby-Props/lobby-props-layout.json)
  4. Composited Default Preview (00_lobby_sanctuary.png / lobby.png) with grounded shadows & Y-sorting
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter

W, H = 1920, 1080
CX, CY = 960, 585
RX, RY = 675, 340

BRAIN_DIR = Path(
    r"C:\Users\godki\AppData\Roaming\orca\agy-sessions\7f3cfa38064d5661cce265d404fc7790\brain\0b5e5ce1-1e73-4843-8ec1-2004391b9562"
)
UNIFIED_BASE_SRC = BRAIN_DIR / "lobby_unified_base_4bridges_1798379199768.jpg"
UNIFIED_PROPS_SRC = BRAIN_DIR / "lobby_unified_props_sheet_v2_1798377688857.jpg"


# ==============================================================================
# 1. Zero-Fringe Magenta Chroma-Key Extraction of Unified Style A Props
# ==============================================================================
def _extract_chroma_cell(sheet_im: Image.Image, box: tuple[int, int, int, int]) -> Image.Image:
    crop = sheet_im.crop(box).convert("RGB")
    arr = np.array(crop, dtype=np.float32)
    h, w, _ = arr.shape
    r, g, b = arr[:, :, 0], arr[:, :, 1], arr[:, :, 2]

    # Pure #FF00FF magenta has min(R, B) - G == 255; Style A pixel art uses dark #211b2b outlines
    mag = np.minimum(r, b) - g
    is_bg = (mag > 28.0) | ((r > 160.0) & (b > 160.0) & (g < 120.0))

    # Flood-fill strictly from cell borders so interior details stay 100% intact
    vis = np.zeros((h, w), dtype=bool)
    stack: list[tuple[int, int]] = []
    for x in range(w):
        for y in (0, h - 1):
            if is_bg[y, x] and not vis[y, x]:
                vis[y, x] = True
                stack.append((y, x))
    for y in range(h):
        for x in (0, w - 1):
            if is_bg[y, x] and not vis[y, x]:
                vis[y, x] = True
                stack.append((y, x))
    while stack:
        cy, cx = stack.pop()
        for ny, nx in ((cy - 1, cx), (cy + 1, cx), (cy, cx - 1), (cy, cx + 1)):
            if 0 <= ny < h and 0 <= nx < w and not vis[ny, nx] and is_bg[ny, nx]:
                vis[ny, nx] = True
                stack.append((ny, nx))

    fg = ~vis
    # Remove enclosed pure-magenta holes (e.g., gaps between wooden barricade planks / armillary rings)
    inner_mag = (mag > 65.0) & (r > 170.0) & (b > 170.0) & (g < 105.0)
    fg = fg & (~inner_mag)

    # Trim 1px magenta-tinted JPEG anti-aliased fringe outside the dark outline
    trans = ~fg
    trans_dil = np.array(
        Image.fromarray((trans.astype(np.uint8) * 255), mode="L").filter(ImageFilter.MaxFilter(3))
    ) > 0
    fg = fg & (~(fg & trans_dil & (mag > 12.0)))

    # Despill 2px outer ring of remaining fg so zero pinkish halo remains on dark outlines
    trans2 = ~fg
    ring = fg & (
        np.array(
            Image.fromarray((trans2.astype(np.uint8) * 255), mode="L").filter(ImageFilter.MaxFilter(5))
        )
        > 0
    )
    out_rgb = arr.copy()
    sp = ring & (mag > 4.0)
    if np.any(sp):
        cap = np.minimum(out_rgb[:, :, 0], out_rgb[:, :, 2])
        excess = np.maximum(0.0, cap - out_rgb[:, :, 1])
        out_rgb[sp, 0] = np.clip(out_rgb[sp, 0] - excess[sp] * 0.85, 22.0, 255.0)
        out_rgb[sp, 2] = np.clip(out_rgb[sp, 2] - excess[sp] * 0.72, 28.0, 255.0)

    alpha = fg.astype(np.uint8) * 255
    ys, xs = np.where(fg)
    y0, y1 = max(0, int(ys.min()) - 2), min(h, int(ys.max()) + 3)
    x0, x1 = max(0, int(xs.min()) - 2), min(w, int(xs.max()) + 3)
    rgba = np.dstack([np.clip(out_rgb[y0:y1, x0:x1], 0, 255).astype(np.uint8), alpha[y0:y1, x0:x1]])
    return Image.fromarray(rgba, mode="RGBA")


def _grade_and_scale_prop(
    im: Image.Image,
    target_w: int,
    flip_x: bool = False,
    brightness: float = 0.86,
    cool_tint: tuple[float, float, float] = (0.96, 0.97, 1.03),
) -> Image.Image:
    if flip_x:
        im = im.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
    nh = max(1, int(round(im.height * (target_w / max(1, im.width)))))
    resized = im.resize((target_w, nh), Image.Resampling.LANCZOS)
    rgb = ImageEnhance.Brightness(resized.convert("RGB")).enhance(brightness)
    rgb = ImageEnhance.Contrast(rgb).enhance(1.04)
    rgb = ImageEnhance.Sharpness(rgb).enhance(1.12)
    arr = np.array(rgb, dtype=np.float32)
    arr[:, :, 0] *= cool_tint[0]
    arr[:, :, 1] *= cool_tint[1]
    arr[:, :, 2] *= cool_tint[2]
    out = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), mode="RGB").convert("RGBA")
    out.putalpha(resized.split()[3])
    return out


def extract_all_lobby_props(raw_im: Image.Image | None = None) -> dict[str, Image.Image]:
    """Extract all standalone transparent RGBA Lobby prop sprites from the unified Style A sheet."""
    sheet = Image.open(UNIFIED_PROPS_SRC).convert("RGB")
    sw, sh = sheet.size
    cw, ch = sw // 3, sh // 2

    raw_fl = _extract_chroma_cell(sheet, (0, 0, cw, ch))
    raw_orb = _extract_chroma_cell(sheet, (cw, 0, cw * 2, ch))
    raw_dum = _extract_chroma_cell(sheet, (cw * 2, 0, sw, ch))
    raw_open = _extract_chroma_cell(sheet, (0, ch, cw, sh))
    raw_clsd = _extract_chroma_cell(sheet, (cw, ch, cw * 2, sh))
    raw_bar = _extract_chroma_cell(sheet, (cw * 2, ch, sw, sh))

    return {
        "prop_flowerbed_nw": _grade_and_scale_prop(raw_fl, target_w=104, flip_x=False, brightness=0.89),
        "prop_flowerbed_ne": _grade_and_scale_prop(raw_fl, target_w=104, flip_x=True, brightness=0.89),
        "prop_constellation_orb": _grade_and_scale_prop(raw_orb, target_w=92, flip_x=False, brightness=0.90),
        "prop_practice_dummy": _grade_and_scale_prop(raw_dum, target_w=110, flip_x=False, brightness=0.88),
        "prop_coffin_open_sw": _grade_and_scale_prop(raw_open, target_w=100, flip_x=True, brightness=0.84),
        "prop_coffin_open_se": _grade_and_scale_prop(raw_open, target_w=100, flip_x=False, brightness=0.84),
        "prop_coffin_closed_se": _grade_and_scale_prop(raw_clsd, target_w=96, flip_x=False, brightness=0.84),
        "prop_coffin_closed_sw": _grade_and_scale_prop(raw_clsd, target_w=96, flip_x=True, brightness=0.84),
        "prop_wooden_barricade_ne": _grade_and_scale_prop(
            raw_bar, target_w=108, flip_x=False, brightness=0.80, cool_tint=(0.94, 0.94, 1.00)
        ),
    }


# ==============================================================================
# 2. Build Clean Prop-Free 1920x1080 Unified Style A Sanctuary Base Map
# ==============================================================================
def build_lobby_clean_base(raw_im: Image.Image | None = None) -> Image.Image:
    base = Image.open(UNIFIED_BASE_SRC).convert("RGB")
    hd = base.resize((W, H), Image.Resampling.LANCZOS)
    hd = ImageEnhance.Sharpness(hd).enhance(1.12)
    return hd


# ==============================================================================
# 3. Balanced 12-Hero Sanctuary Layout & Compositor (Zero Bridge/Lantern Overlap!)
# ==============================================================================
def get_default_lobby_layout(props: dict[str, Image.Image]) -> list[dict]:
    """
    100% symmetrical, unobstructed 12-Hero Sanctuary of Dawn prop layout:
      - North Apex (I~IV시):  Constellation Orb centered on North gold marker + 2+2 Blue Flowerbeds
      - SW Wing (V~VIII시):   4 OPEN Awakened Stasis Coffins in a clean 2x2 ceremonial crypt
      - SE Wing (IX~XII시):   4 Silk-Veil Draped CLOSED Stasis Coffins in exact mirror 2x2 crypt
      - East Gold Marker:     Straw Practice Dummy centered on East gold marker
      - NE Gothic Archway:    Removable Weathered Wooden Plank Barricade nestled inside archway
    """
    items: list[dict] = []

    def add(
        item_id: str,
        prop_key: str,
        cx: int,
        foot_y: int,
        category: str,
        label_ko: str,
        interactable: bool = False,
    ) -> None:
        im = props[prop_key]
        x = cx - im.width // 2
        y = foot_y - im.height
        items.append({
            "id": item_id,
            "propKey": prop_key,
            "propFile": f"{prop_key}.png",
            "category": category,
            "labelKo": label_ko,
            "interactable": interactable,
            "x": x,
            "y": y,
            "width": im.width,
            "height": im.height,
            "centerX": cx,
            "pivotY": foot_y,
        })

    # NE Sealed Archway: Removable pixel-art wooden plank barricade planted firmly on stone threshold
    add(
        "wooden_barricade_ne",
        "prop_wooden_barricade_ne",
        1652,
        248,
        "barricade",
        "막힌 동북쪽 문 (나무판자 바리케이드)",
    )

    # North Sacred Apex: Constellation Orb centered dead-on North gold marker + 2+2 Blue Flowerbeds
    add(
        "constellation_orb",
        "prop_constellation_orb",
        960,
        350,
        "station",
        "별자리 조율대 (루트/특성 변경)",
        interactable=True,
    )
    add("flowerbed_1", "prop_flowerbed_nw", 784, 424, "memorial", "푸른 헌화 화단 1 (잠든 선배 영웅)")
    add("flowerbed_2", "prop_flowerbed_nw", 866, 383, "memorial", "푸른 헌화 화단 2 (잠든 선배 영웅)")
    add("flowerbed_3", "prop_flowerbed_ne", 1054, 383, "memorial", "푸른 헌화 화단 3 (잠든 선배 영웅)")
    add("flowerbed_4", "prop_flowerbed_ne", 1136, 424, "memorial", "푸른 헌화 화단 4 (잠든 선배 영웅)")

    # East Gold Marker: Straw Practice Dummy centered dead-on East gold square marker
    add(
        "practice_dummy",
        "prop_practice_dummy",
        1525,
        604,
        "station",
        "전투 연습 허수아비",
        interactable=True,
    )

    # SW Background Crypt Terrace (connected via SW arched stone bridge): 4 OPEN Awakened Stasis Coffins
    # Placed cleanly one walkway tile down-left of the SW bridge landing so players step right up to the row!
    sw_open_pts = [
        (76, 934),
        (170, 981),
        (264, 1028),
        (358, 1074),
    ]
    for i, (ox, oy) in enumerate(sw_open_pts, 1):
        add(f"coffin_open_{i}", "prop_coffin_open_sw", ox, oy, "coffin_open_bg", f"열린 수정관 {i} (좌하단 안치 공간 · 각성 4인)")

    # SE Background Crypt Terrace (connected via SE arched stone bridge): 4 Silk-Veil Draped CLOSED Stasis Coffins
    # Exact mirror diagonal row cleanly facing the SE bridge landing!
    se_closed_pts = [
        (1844, 934),
        (1750, 981),
        (1656, 1028),
        (1562, 1074),
    ]
    for i, (cx_c, cy_c) in enumerate(se_closed_pts, 1):
        add(
            f"coffin_closed_{i}",
            "prop_coffin_closed_se",
            cx_c,
            cy_c,
            "coffin_closed_bg",
            f"천 덮인 닫힌 수정관 {i} (우하단 안치 공간 · 잠든 4인)",
        )

    # Strict Unity 2D Y-sorting order
    items.sort(key=lambda it: (it["pivotY"], it["centerX"]))
    return items


def composite_lobby_with_props(
    clean_base: Image.Image,
    props: dict[str, Image.Image],
    layout: list[dict],
) -> Image.Image:
    canvas = clean_base.convert("RGBA")

    # 1) Grounded silhouette-hugging contact shadows & soft cyan aura pools under props (zero floating look!)
    shadow_layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    glow_layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow_layer)

    for it in layout:
        cx, py = it["centerX"], it["pivotY"]
        px, py0 = it["x"], it["y"]
        pk = it["propKey"]
        prop_im = props[pk]
        # Exact silhouette contact shadow shifted (+2, +4) so 2:1 diagonal footprints hug the floor tightly!
        a_ch = prop_im.split()[3]
        sh_strength = 0.42 if pk == "prop_wooden_barricade_ne" else 0.56
        sh_im = Image.new("RGBA", prop_im.size, (10, 10, 22, 255))
        sh_im.putalpha(a_ch.point(lambda v, s=sh_strength: int(v * s)))
        dx_sh = 2 if pk != "prop_wooden_barricade_ne" else -2
        dy_sh = 4 if pk != "prop_wooden_barricade_ne" else 5
        shadow_layer.alpha_composite(sh_im, (px + dx_sh, py0 + dy_sh))

        if pk == "prop_constellation_orb":
            gd.ellipse([cx - 50, py - 38, cx + 50, py + 14], fill=(90, 215, 255, 34))
        elif pk.startswith("prop_flowerbed"):
            gd.ellipse([cx - 46, py - 40, cx + 46, py + 10], fill=(82, 206, 248, 26))
        elif pk.startswith("prop_coffin_open"):
            gd.ellipse([cx - 34, py - 34, cx + 34, py + 4], fill=(82, 212, 246, 20))

    shadow_layer = shadow_layer.filter(ImageFilter.GaussianBlur(radius=2.5))
    glow_layer = glow_layer.filter(ImageFilter.GaussianBlur(radius=10))
    canvas.alpha_composite(shadow_layer)
    canvas.alpha_composite(glow_layer)

    # 2) Composite every standalone prop in strict Y-sorted order
    for it in layout:
        canvas.alpha_composite(props[it["propKey"]], (it["x"], it["y"]))

    rgb = canvas.convert("RGB")
    rgb = ImageEnhance.Sharpness(rgb).enhance(1.06)
    return rgb


def export_lobby_modular_assets(
    raw_im: Image.Image | None,
    export_dir: Path,
) -> tuple[Image.Image, Image.Image, dict[str, Image.Image], list[dict]]:
    props_dir = export_dir / "Lobby-Props"
    props_dir.mkdir(parents=True, exist_ok=True)

    props = extract_all_lobby_props(raw_im)
    # Clean any stale obsolete prop PNGs so Lobby-Props contains strictly the unified Style A set
    keep_files = {f"{k}.png" for k in props.keys()}
    for old_png in props_dir.glob("*.png"):
        if old_png.name not in keep_files:
            old_png.unlink()

    for k, im in props.items():
        im.save(props_dir / f"{k}.png", format="PNG", optimize=True)

    clean_base = build_lobby_clean_base(raw_im)
    clean_base.save(export_dir / "lobby_clean_base.png", format="PNG", optimize=True)

    layout = get_default_lobby_layout(props)
    manifest = {
        "mapId": "00_lobby_sanctuary",
        "baseImage": "lobby_clean_base.png",
        "sizePx": [W, H],
        "playableDiamond": {"center": [CX, CY], "rx": RX, "ry": RY, "tiles": [20, 20]},
        "loreSummary": "12영웅 여명의 성소 (단일 Style A · 4방향 아치 다리 & 좌/우 하단 안치 공간): 북서 보스출격 다리 · 북동 나무판자 봉쇄 다리 · 남서 다리→열린 관 4기 안치 테라스 · 남동 다리→천 덮인 닫힌 관 4기 안치 테라스 · 북측 별자리 조율대+헌화 4 · 동측 허수아비",
        "propsDir": "Lobby-Props",
        "propSprites": {k: {"file": f"{k}.png", "sizePx": [im.width, im.height]} for k, im in props.items()},
        "instances": layout,
    }
    (props_dir / "lobby-props-layout.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )

    composited = composite_lobby_with_props(clean_base, props, layout)
    return clean_base, composited, props, layout


if __name__ == "__main__":
    sc = BRAIN_DIR / "scratch"
    clean_b, comp_im, props_d, layout_l = export_lobby_modular_assets(None, sc / "lobby_unified_export_test")
    comp_im.save(sc / "lobby_unified_final_preview.png")
    print(f"Exported {len(props_d)} unified Style A props + {len(layout_l)} placed instances.")
