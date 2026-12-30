"""
Astella Part 1 — 1920x1080 In-Game Camera Zoom, Viewport & Hero/Boss Scale Tuner
Generates:
  1. Interactive 1920x1080 In-Game Camera Zoom & Scale Simulator HTML (WebP-embedded, <4MB):
       - <repo_root>/맵_1920x1080_인게임뷰_스케일조정기.html
       - Map-Production/Part1-1920x1080-Square75-StyleA/ingame-scale-viewer.html
     Features:
       - Real In-Game Camera Zoom (1.00x ~ 2.20x, default 1.40x) — map + characters zoom together
         while Raid HUD stays crisp at native 1920x1080 screen space!
       - Playable WASD / Arrow movement for lead hero with smooth Unity-style Camera Follow!
       - Drag background to pan zoomed camera, mouse wheel to zoom, drag any Hero/Boss to reposition!
       - True 1920x1080 Fit / 1:1 Native / Fullscreen [F] / Pure In-Game Hide UI [H]
       - Independent Hero Scale & Boss Scale sliders showing BOTH world & actual on-screen 1080p px!
       - 1-Click 1920x1080 PNG Snapshot Export & Scale/Camera Spec Copy
  2. Static 1920x1080 Zoom & Scale Visual Comparison Sheets in:
       Map-Production/Part1-1920x1080-Square75-StyleA/Scale-Comparison/
         - Stage1_1920x1080_ZoomCompare_4Views.png
         - Lobby_1920x1080_ZoomCompare_4Views.png
         - Stage1_1920x1080_InGameView_Recommended.png
         - Lobby_1920x1080_InGameView_Recommended.png
         - Stage1_1920x1080_ScaleCompare_4Presets.png
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

TOOLS_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(TOOLS_DIR))
import build_part1_all7_maps as m7
import build_part1_1920_all7_maps as m1920

REPO_ROOT = m1920.REPO_ROOT
OUT_ROOT = m1920.OUT_ROOT
UHD_DIR = OUT_ROOT / "UHD-4K"
PIX_DIR = OUT_ROOT / "PixelArt-Variants"
DOT2PX_DIR = OUT_ROOT / "PixelArt-2px"
NAT_DIR = m1920.NAT_DIR
EXPORT_DIR = m1920.EXPORT_DIR
CMP_DIR = OUT_ROOT / "Scale-Comparison"

HTML_OUTS = [
    OUT_ROOT / "ingame-scale-viewer.html",
    REPO_ROOT / "맵_1920x1080_인게임뷰_스케일조정기.html",
]

W, H = 1920, 1080


def load_font(size: int, bold: bool = True) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    candidates = (
        [r"C:\Windows\Fonts\malgunbd.ttf", r"C:\Windows\Fonts\malgun.ttf"]
        if bold
        else [r"C:\Windows\Fonts\malgun.ttf", r"C:\Windows\Fonts\malgunbd.ttf"]
    )
    for fp in candidates:
        if Path(fp).exists():
            return ImageFont.truetype(fp, size)
    return ImageFont.load_default()


def draw_ingame_hud_pil(
    canvas: Image.Image,
    map_meta: dict,
    heroes: dict[str, Image.Image],
    is_lobby: bool = False,
    is_hard: bool = False,
    cam_zoom: float = 1.40,
    hero_scale: float = 2.0,
    boss_scale: float = 2.5,
) -> None:
    """Draw a crisp native-1920x1080 Astella twilight-gold Raid HUD overlay on top of the zoomed camera."""
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    f_md = load_font(16, True)
    f_sm = load_font(13, True)
    f_xs = load_font(12, False)

    # 1) Top-Left: 4-Player Party Frame
    party_info = [
        ("guardian", "아스텔라 (수호)", 1.00, 0.88, (242, 200, 96)),
        ("lance", "세라핀 (창술)", 0.92, 0.74, (112, 224, 255)),
        ("chrono", "루나 (시공)", 0.86, 0.95, (186, 146, 255)),
        ("nebula", "노아 (성운)", 0.96, 0.81, (109, 242, 180)),
    ]
    px0, py0 = 26, 24
    for idx, (hk, hname, hp_r, mp_r, col) in enumerate(party_info):
        y = py0 + idx * 62
        d.rounded_rectangle([px0, y, px0 + 258, y + 52], radius=10, fill=(14, 15, 28, 198), outline=(92, 86, 128, 190), width=2)
        d.rounded_rectangle([px0 + 6, y + 6, px0 + 46, y + 46], radius=7, fill=(26, 28, 48, 235), outline=(*col, 220), width=2)
        h_im = heroes[hk].crop((14, 18, 50, 54)).resize((36, 36), Image.Resampling.NEAREST)
        ov.alpha_composite(h_im, (px0 + 8, y + 8))
        d.text((px0 + 54, y + 6), hname, fill=(238, 240, 252, 245), font=f_sm)
        d.rounded_rectangle([px0 + 54, y + 25, px0 + 246, y + 36], radius=4, fill=(24, 24, 38, 230))
        d.rounded_rectangle([px0 + 55, y + 26, px0 + 55 + int(190 * hp_r), y + 35], radius=3, fill=(84, 214, 148, 245))
        d.rounded_rectangle([px0 + 54, y + 39, px0 + 246, y + 46], radius=3, fill=(24, 24, 38, 230))
        d.rounded_rectangle([px0 + 55, y + 40, px0 + 55 + int(190 * mp_r), y + 45], radius=2, fill=(84, 174, 248, 240))

    # 2) Top-Center: Boss Raid HP & Stagger Bar (or Sanctuary Banner)
    if is_lobby:
        d.rounded_rectangle([710, 20, 1210, 82], radius=12, fill=(14, 15, 28, 195), outline=(218, 184, 108, 210), width=2)
        d.text((870, 28), "여명의 성소 · 원정 대기실", fill=(246, 218, 134, 255), font=f_md)
        d.text((796, 52), "북서쪽(NW) 아치문으로 이동하여 레이드 출격", fill=(184, 198, 230, 235), font=f_sm)
    else:
        bx0, by0, bx1, by1 = 560, 20, 1360, 96
        d.rounded_rectangle([bx0, by0, bx1, by1], radius=12, fill=(14, 14, 26, 208), outline=(212, 172, 98, 220), width=2)
        boss_label = map_meta["boss_title"] + ("  [하드 각성]" if is_hard else "  [노멀]")
        d.text((bx0 + 18, by0 + 8), boss_label, fill=(246, 224, 152, 255), font=f_md)
        d.text((bx1 - 118, by0 + 10), "×20줄 · 84%", fill=(255, 148, 158, 255), font=f_sm)
        d.rounded_rectangle([bx0 + 16, by0 + 36, bx1 - 16, by0 + 58], radius=6, fill=(28, 18, 30, 240), outline=(92, 62, 76, 220), width=1)
        fill_w = int((bx1 - bx0 - 34) * 0.84)
        hp_col = (196, 62, 128, 245) if is_hard else (218, 66, 78, 245)
        d.rounded_rectangle([bx0 + 17, by0 + 37, bx0 + 17 + fill_w, by0 + 57], radius=5, fill=hp_col)
        d.rounded_rectangle([bx0 + 16, by0 + 64, bx1 - 16, by0 + 78], radius=4, fill=(24, 22, 36, 235))
        st_w = int((bx1 - bx0 - 34) * 0.58)
        d.rounded_rectangle([bx0 + 17, by0 + 65, bx0 + 17 + st_w, by0 + 77], radius=3, fill=(224, 176, 74, 240))
        d.text((bx0 + 22, by0 + 63), "무력화 게이지", fill=(28, 22, 18, 235), font=f_xs)

    # 3) Top-Right: Camera & Scale Readout Pill
    d.rounded_rectangle([1648, 24, 1894, 86], radius=10, fill=(14, 15, 28, 196), outline=(92, 86, 128, 185), width=2)
    d.text((1664, 32), f"{map_meta['title']} · 줌 {cam_zoom:.2f}×", fill=(246, 218, 134, 250), font=f_sm)
    d.text((1664, 54), f"영웅 {hero_scale:.1f}× · 보스 {boss_scale:.1f}× (FHD)", fill=(109, 242, 180, 235), font=f_xs)

    # 4) Bottom-Center: Astella Raid Action Hotbar
    hx0, hy0, hx1, hy1 = 635, 976, 1285, 1060
    d.rounded_rectangle([hx0, hy0, hx1, hy1], radius=14, fill=(14, 15, 28, 206), outline=(198, 168, 98, 210), width=2)
    d.ellipse([hx0 + 14, hy0 + 10, hx0 + 78, hy0 + 74], fill=(168, 42, 58, 235), outline=(232, 196, 118, 240), width=2)
    d.text((hx0 + 30, hy0 + 33), "HP", fill=(255, 238, 240, 255), font=f_sm)
    d.ellipse([hx1 - 78, hy0 + 10, hx1 - 14, hy0 + 74], fill=(46, 118, 208, 235), outline=(232, 196, 118, 240), width=2)
    d.text((hx1 - 60, hy0 + 33), "MP", fill=(236, 246, 255, 255), font=f_sm)
    keys = ["Q", "W", "E", "R", "A", "S", "SPC"]
    slot_cols = [
        (78, 154, 224), (218, 172, 74), (112, 212, 168), (216, 86, 124),
        (164, 124, 232), (228, 146, 82), (104, 224, 240),
    ]
    sx0 = hx0 + 96
    for i, (kl, sc) in enumerate(zip(keys, slot_cols)):
        sx = sx0 + i * 66
        sy = hy0 + 14
        d.rounded_rectangle([sx, sy, sx + 56, sy + 56], radius=8, fill=(28, 30, 50, 235), outline=(*sc, 215), width=2)
        d.rounded_rectangle([sx + 8, sy + 10, sx + 48, sy + 42], radius=5, fill=(*sc, 90))
        d.text((sx + 6, sy + 3), kl, fill=(246, 242, 224, 255), font=f_xs)

    canvas.alpha_composite(ov)


def render_zoomed_ingame_scene(
    map_im: Image.Image,
    map_meta: dict,
    heroes: dict[str, Image.Image],
    bosses: dict[str, tuple[Image.Image, int, int]],
    cam_zoom: float = 1.40,
    cam_cx: float = 960.0,
    cam_cy: float = 585.0,
    hero_scale: float = 2.0,
    boss_scale: float = 2.5,
    is_hard: bool = False,
    with_hud: bool = True,
    badge_text: str | None = None,
    nearest_map: bool = False,
) -> Image.Image:
    """Render a true 1920x1080 in-game view with camera zoom + crisp sprites + native 1080p HUD."""
    # 1) Compute clamped camera viewport in 1920x1080 world coordinates
    view_w = W / cam_zoom
    view_h = H / cam_zoom
    vx0 = max(0.0, min(W - view_w, cam_cx - view_w / 2.0))
    vy0 = max(0.0, min(H - view_h, cam_cy - view_h / 2.0))
    vx1 = vx0 + view_w
    vy1 = vy0 + view_h

    # Crop & zoom map cleanly into 1920x1080 viewport — supports native Dot 2px (NEAREST) & 4K+ (LANCZOS)!
    mw, mh = map_im.size
    sx, sy = mw / W, mh / H
    map_crop = map_im.crop((
        int(round(vx0 * sx)),
        int(round(vy0 * sy)),
        int(round(vx1 * sx)),
        int(round(vy1 * sy)),
    ))
    resample = Image.Resampling.NEAREST if nearest_map else Image.Resampling.LANCZOS
    cv = map_crop.resize((W, H), resample).convert("RGBA")

    def world_to_screen(wx: float, wy: float) -> tuple[float, float]:
        return ((wx - vx0) * cam_zoom, (wy - vy0) * cam_zoom)

    # 2) Render Y-sorted entities at (entity_scale * cam_zoom) with NEAREST for razor-crisp pixel art!
    ents = []
    b_list = map_meta["bosses_hard"] if is_hard else map_meta["bosses_normal"]
    for bid, bx, by, flip in b_list:
        bim, fx, fy = bosses[bid]
        ents.append(("boss", by, bx, bim, fx, fy, flip, boss_scale))
    for hk, hx, hy, flip in map_meta["heroes"]:
        ents.append(("hero", hy, hx, heroes[hk], 32, 58, flip, hero_scale))
    ents.sort(key=lambda t: t[1])

    sh_layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    shd = ImageDraw.Draw(sh_layer)
    for kind, ey, ex, im, fx, fy, flip, sc in ents:
        sx, sy = world_to_screen(ex, ey)
        eff_sc = sc * cam_zoom
        if kind == "boss":
            rx = int(round((34 if is_hard else 26) * eff_sc))
            ry = int(round((15 if is_hard else 11) * eff_sc))
            shd.ellipse([sx - rx, sy - ry, sx + rx, sy + ry], fill=(12, 10, 24, 138))
        else:
            rx = int(round(12 * eff_sc))
            ry = int(round(5.5 * eff_sc))
            shd.ellipse([sx - rx, sy - ry, sx + rx, sy + ry], fill=(12, 10, 24, 128))
    cv.alpha_composite(sh_layer)

    for kind, ey, ex, im, fx, fy, flip, sc in ents:
        sx, sy = world_to_screen(ex, ey)
        eff_sc = sc * cam_zoom
        spr = im.transpose(Image.Transpose.FLIP_LEFT_RIGHT) if flip else im
        sw = max(1, int(round(spr.width * eff_sc)))
        sh = max(1, int(round(spr.height * eff_sc)))
        spr_s = spr.resize((sw, sh), Image.Resampling.NEAREST)
        dx = int(round(sx - fx * eff_sc))
        dy = int(round(sy - fy * eff_sc))
        m1920.paste_alpha_safe(cv, spr_s, dx, dy)

    # 3) Composite native-resolution 1920x1080 Raid HUD on top!
    if with_hud:
        draw_ingame_hud_pil(
            cv, map_meta, heroes,
            is_lobby=(map_meta["key"] == "lobby"),
            is_hard=is_hard,
            cam_zoom=cam_zoom,
            hero_scale=hero_scale,
            boss_scale=boss_scale,
        )

    if badge_text:
        bd = ImageDraw.Draw(cv)
        f_b = load_font(18, True)
        bd.rounded_rectangle([24, 980, 614, 1054], radius=12, fill=(12, 13, 24, 232), outline=(109, 242, 180, 235), width=2)
        bd.text((40, 1004), badge_text, fill=(246, 248, 255, 255), font=f_b)

    return cv.convert("RGB")


def build_static_scale_sheets(
    built: dict[str, Image.Image],
    heroes: dict[str, Image.Image],
    bosses: dict[str, tuple[Image.Image, int, int]],
) -> None:
    CMP_DIR.mkdir(parents=True, exist_ok=True)
    meta_by_key = {m["key"]: m for m in m1920.MAPS_META}
    lobby_m = meta_by_key["lobby"]
    s1_m = meta_by_key["stage1"]

    # 1) Full 1920x1080 Confirmed Final In-Game Previews (Zoom 2.40x, Hero 1.7x -> 151px, Boss 3.0x -> 446px!)
    lobby_is_dot = built[lobby_m["id"]].size == (2304, 1296)
    lobby_rec = render_zoomed_ingame_scene(
        built[lobby_m["id"]], lobby_m, heroes, bosses,
        cam_zoom=2.40, cam_cx=960, cam_cy=585,
        hero_scale=1.7, boss_scale=3.0, is_hard=False, with_hud=True,
        nearest_map=lobby_is_dot,
    )
    lobby_rec.save(CMP_DIR / "Lobby_1920x1080_InGameView_Recommended.png", format="PNG", optimize=True)
    lobby_rec.save(CMP_DIR / "Lobby_1920x1080_Final_Z240_H17_B30.png", format="PNG", optimize=True)

    s1_is_dot = built[s1_m["id"]].size == (2304, 1296)
    s1_rec = render_zoomed_ingame_scene(
        built[s1_m["id"]], s1_m, heroes, bosses,
        cam_zoom=2.40, cam_cx=960, cam_cy=595,
        hero_scale=1.7, boss_scale=3.0, is_hard=False, with_hud=True,
        nearest_map=s1_is_dot,
    )
    s1_rec.save(CMP_DIR / "Stage1_1920x1080_InGameView_Recommended.png", format="PNG", optimize=True)
    s1_rec.save(CMP_DIR / "Stage1_1920x1080_Final_Z240_H17_B30.png", format="PNG", optimize=True)

    # 2) Stage 1 — 4 Camera Zoom Levels Comparison (1.00x / 1.25x / 1.40x 추천 / 1.65x 근접)
    tw, th = 960, 540
    gap = 16
    hdr_h = 68

    def save_4grid(title: str, subtitle: str, items: list[tuple[Image.Image, bool]], out_name: str) -> None:
        sheet = Image.new("RGB", (tw * 2 + gap * 3, hdr_h + th * 2 + gap * 3), (12, 13, 22))
        sd = ImageDraw.Draw(sheet)
        sd.text((22, 14), title, fill=(246, 214, 126), font=load_font(26, True))
        sd.text((22, 46), subtitle, fill=(166, 174, 206), font=load_font(15, False))
        for i, (im_full, highlight) in enumerate(items):
            r, c = i // 2, i % 2
            px = gap + c * (tw + gap)
            py = hdr_h + gap + r * (th + gap)
            sheet.paste(im_full.resize((tw, th), Image.Resampling.LANCZOS), (px, py))
            sd.rectangle([px, py, px + tw - 1, py + th - 1], outline=(109, 242, 180) if highlight else (78, 84, 120), width=3 if highlight else 1)
        sheet.save(CMP_DIR / out_name, format="PNG", optimize=True)

    zoom_presets_s1 = [
        (1.00, 2.0, 2.5, "줌 1.00× (맵 전체) · 화면 영웅 74px / 보스 155px", False),
        (1.25, 2.0, 2.5, "줌 1.25× (광역 레이드) · 화면 영웅 93px / 보스 194px", False),
        (1.40, 2.0, 2.5, "줌 1.40× (무대 꽉 참 추천) · 화면 영웅 104px / 보스 217px", True),
        (1.65, 2.0, 2.5, "줌 1.65× (근접 액션) · 화면 영웅 122px / 보스 256px", False),
    ]
    save_4grid(
        "ASTELLA · Stage 1 (마을 광장 2:1 마름모) 1920×1080 인게임 카메라 줌 4종 비교",
        "월드 기준 영웅 2.0× / 보스 2.5× 고정 · 카메라 줌에 따라 맵과 캐릭터가 함께 확대되며 HUD는 1920×1080 고정 유지",
        [
            (render_zoomed_ingame_scene(built[s1_m["id"]], s1_m, heroes, bosses, z, 960, 585, hs, bs, False, True, lbl), hi)
            for (z, hs, bs, lbl, hi) in zoom_presets_s1
        ],
        "Stage1_1920x1080_ZoomCompare_4Views.png",
    )

    zoom_presets_lobby = [
        (1.00, 2.0, 2.5, "대기실 줌 1.00× (전체 성소) · 화면 영웅 74px", False),
        (1.25, 2.0, 2.5, "대기실 줌 1.25× (넓은 성소) · 화면 영웅 93px", False),
        (1.40, 2.0, 2.5, "대기실 줌 1.40× (무대 꽉 참 추천) · 화면 영웅 104px", True),
        (1.65, 2.0, 2.5, "대기실 줌 1.65× (근접 로비) · 화면 영웅 122px", False),
    ]
    save_4grid(
        "ASTELLA · 대기실 (여명의 성소) 1920×1080 인게임 카메라 줌 4종 비교",
        "월드 기준 영웅 2.0× 고정 · 인게임에서는 이동 시 카메라가 부드럽게 추적(WASD 체험은 HTML 조정기 지원)",
        [
            (render_zoomed_ingame_scene(built[lobby_m["id"]], lobby_m, heroes, bosses, z, 960, 585, hs, bs, False, True, lbl), hi)
            for (z, hs, bs, lbl, hi) in zoom_presets_lobby
        ],
        "Lobby_1920x1080_ZoomCompare_4Views.png",
    )

    # 3) Stage 1 — 4 Character/Boss Scale Presets at Confirmed 2.40x Camera Zoom
    scale_presets = [
        (1.6, 2.7, "줌 2.40× · 컴팩트  영웅 1.6×(142px) / 보스 2.7×(402px)", False),
        (1.7, 3.0, "줌 2.40× · 확정 표준  영웅 1.7×(151px) / 보스 3.0×(446px)", True),
        (1.8, 3.0, "줌 2.40× · 영웅 살짝 크게  영웅 1.8×(160px) / 보스 3.0×(446px)", False),
        (1.7, 3.3, "줌 2.40× · 초대형 보스  영웅 1.7×(151px) / 보스 3.3×(491px)", False),
    ]
    save_4grid(
        "ASTELLA · 확정 2.40× 인게임 확대 시점 기준 캐릭터 / 보스 스케일 4종 비교 (Stage 1)",
        "1920×1080 카메라 줌 2.40× 확정 기준 · 영웅 1.7×(151px) / 보스 3.0×(446px, 2.96배 체급비) 표준 반영",
        [
            (render_zoomed_ingame_scene(built[s1_m["id"]], s1_m, heroes, bosses, 2.40, 960, 595, hs, bs, False, True, lbl), hi)
            for (hs, bs, lbl, hi) in scale_presets
        ],
        "Stage1_1920x1080_ScaleCompare_4Presets.png",
    )
    # 4) Close-Up Zoom 4-Views Comparison (1.90x / 2.15x / 2.40x 확정 / 2.60x) for Stage 1 & Lobby
    close_zoom_s1 = [
        (1.90, 1.7, 3.0, "줌 1.90× · 영웅 1.7×(119px) / 보스 3.0×(353px)", False),
        (2.15, 1.7, 3.0, "줌 2.15× · 영웅 1.7×(135px) / 보스 3.0×(400px)", False),
        (2.40, 1.7, 3.0, "줌 2.40× (확정 표준) · 영웅 1.7×(151px) / 보스 3.0×(446px)", True),
        (2.60, 1.7, 3.0, "줌 2.60× · 영웅 1.7×(164px) / 보스 3.0×(484px)", False),
    ]
    save_4grid(
        "ASTELLA · Stage 1 (마을 광장 2:1 마름모) 1920×1080 근접 확대 4종 비교 (2.40× 확정)",
        "영웅 1.7× / 보스 3.0× 기준 줌 전후 비교 · 확정 2.40× 시점(보이는 월드 800×450 px), HUD는 1920×1080 고정",
        [
            (render_zoomed_ingame_scene(built[s1_m["id"]], s1_m, heroes, bosses, z, 960, 595, hs, bs, False, True, lbl), hi)
            for (z, hs, bs, lbl, hi) in close_zoom_s1
        ],
        "Stage1_1920x1080_CloseZoom_4Views.png",
    )

    close_zoom_lobby = [
        (1.90, 1.7, 3.0, "대기실 줌 1.90× · 영웅 1.7× (화면 119px · 11.0%)", False),
        (2.15, 1.7, 3.0, "대기실 줌 2.15× · 영웅 1.7× (화면 135px · 12.5%)", False),
        (2.40, 1.7, 3.0, "대기실 줌 2.40× (확정 표준) · 영웅 1.7× (화면 151px · 14.0%)", True),
        (2.60, 1.7, 3.0, "대기실 줌 2.60× · 영웅 1.7× (화면 164px · 15.2%)", False),
    ]
    save_4grid(
        "ASTELLA · 대기실 (여명의 성소) 1920×1080 근접 확대 4종 비교 (2.40× 확정)",
        "영웅 1.7× 기준 줌 전후 비교 · WASD 이동 시 카메라가 다리·관·조율대로 부드럽게 추적",
        [
            (render_zoomed_ingame_scene(built[lobby_m["id"]], lobby_m, heroes, bosses, z, 960, 585, hs, bs, False, True, lbl, nearest_map=lobby_is_dot), hi)
            for (z, hs, bs, lbl, hi) in close_zoom_lobby
        ],
        "Lobby_1920x1080_CloseZoom_4Views.png",
    )

    # 5) Full Native 1920x1080 Close-Up Individual Reference Screenshots
    for z, hs, bs, fname in [
        (1.65, 2.0, 2.5, "Stage1_1920x1080_Zoom165.png"),
        (1.90, 2.0, 2.5, "Stage1_1920x1080_Zoom190.png"),
        (2.15, 2.0, 2.5, "Stage1_1920x1080_Zoom215.png"),
    ]:
        render_zoomed_ingame_scene(
            built[s1_m["id"]], s1_m, heroes, bosses,
            cam_zoom=z, cam_cx=960, cam_cy=595,
            hero_scale=hs, boss_scale=bs, is_hard=False, with_hud=True,
        ).save(CMP_DIR / fname, format="PNG", optimize=True)

    render_zoomed_ingame_scene(
        built[lobby_m["id"]], lobby_m, heroes, bosses,
        cam_zoom=2.15, cam_cx=960, cam_cy=585,
        hero_scale=2.0, boss_scale=2.5, is_hard=False, with_hud=True,
    ).save(CMP_DIR / "Lobby_1920x1080_Zoom215.png", format="PNG", optimize=True)

    # 6) All 7 Maps at Confirmed 2.40x / Hero 1.7x / Boss 3.0x In-Game Camera View Overview Sheet
    tw7, th7 = 640, 360
    g7 = 14
    hdr7 = 72
    sheet7 = Image.new("RGB", (tw7 * 3 + g7 * 4, hdr7 + th7 * 3 + g7 * 4), (12, 13, 22))
    s7d = ImageDraw.Draw(sheet7)
    s7d.text((20, 14), "ASTELLA Part 1 · 확정 표준(줌 2.40× · 영웅 1.7× · 보스 3.0×) 전체 7종 인게임 미리보기", fill=(246, 214, 126), font=load_font(25, True))
    s7d.text((20, 46), "카메라 줌 2.40× · 보이는 월드 영역 800×450 px · 영웅 1.7× (실키 151px, 14.0%) · 노멀 보스 3.0× (실키 446px, 41.3% · 2.96배) · HUD 1080p 고정", fill=(166, 174, 206), font=load_font(14, False))
    for idx, mm in enumerate(m1920.MAPS_META):
        cx_m = 960
        cy_m = 585 if mm["key"] == "lobby" else (595 if mm["key"] == "stage1" else 565)
        im_z = render_zoomed_ingame_scene(
            built[mm["id"]], mm, heroes, bosses,
            cam_zoom=2.40, cam_cx=cx_m, cam_cy=cy_m,
            hero_scale=1.7, boss_scale=3.0, is_hard=False, with_hud=True,
            badge_text=f"{mm['stage_tag']} · {mm['title']} (2.40× · H1.7 · B3.0)",
            nearest_map=(built[mm["id"]].size == (2304, 1296)),
        )
        r, c = idx // 3, idx % 3
        px = g7 + c * (tw7 + g7)
        py = hdr7 + g7 + r * (th7 + g7)
        sheet7.paste(im_z.resize((tw7, th7), Image.Resampling.LANCZOS), (px, py))
        hi = mm["key"] in ("lobby", "stage1")
        s7d.rectangle([px, py, px + tw7 - 1, py + th7 - 1], outline=(109, 242, 180) if hi else (84, 92, 134), width=3 if hi else 1)
    # Info card in remaining bottom-right slots (row 2, col 1..2)
    ix0 = g7 + 1 * (tw7 + g7)
    iy0 = hdr7 + g7 + 2 * (th7 + g7)
    ix1 = ix0 + tw7 * 2 + g7
    iy1 = iy0 + th7
    s7d.rounded_rectangle([ix0, iy0, ix1, iy1], radius=14, fill=(18, 20, 34), outline=(214, 178, 96), width=2)
    s7d.text((ix0 + 28, iy0 + 26), "확정 인게임 카메라 · 캐릭터/보스 표준 스펙 (2.40× / 1.7× / 3.0×)", fill=(246, 214, 126), font=load_font(22, True))
    spec_lines = [
        "• 목표 해상도: 1920×1080 (Full HD 16:9) · 레이드 HUD는 1080p 고정 레이어",
        "• 확정 카메라 줌: 2.40× (화면 노출 월드 영역 정확히 800×450 px · Unity OrthoSize = 기본값 / 2.40)",
        "• 영웅 스케일: 월드 1.7× → 실화면 높이 약 151 px (1080p의 14.0%)",
        "• 노멀 보스 스케일: 월드 3.0× → 실화면 높이 약 446 px (1080p의 41.3% · 영웅 대비 2.96배 압도적 체급)",
        "• 이동 카메라: WASD 이동 시 부드러운 추적 (대기실 다리·관·조율대 및 보스전 장판 외곽 추적)",
        "• 초록 테두리(대기실 · Stage 1): 단일 Style A + 2:1 등각 마름모 통일 완료",
        "• 고해상도 권장: 2.40× 확대 대응을 위해 최종 제작 맵은 3840×2160~4608×2592(2×~2.4× UHD) 권장",
    ]
    f_sp = load_font(16, False)
    for j, ln in enumerate(spec_lines):
        s7d.text((ix0 + 30, iy0 + 74 + j * 36), ln, fill=(224, 230, 248), font=f_sp)
    sheet7.save(CMP_DIR / "Part1_All7Maps_1920x1080_Final_Z240_Overview.png", format="PNG", optimize=True)

    # 7) Stage 1 — 2.40x Zoom Before (1344x756) vs After (4608x2592 4K+ Master) Side-by-Side Comparison!
    raw_s1_p = m1920.RAW_SRCS["stage1"]
    if raw_s1_p.exists():
        raw_s1 = Image.open(raw_s1_p).convert("RGB")
        before_im = render_zoomed_ingame_scene(
            raw_s1, s1_m, heroes, bosses,
            cam_zoom=2.40, cam_cx=960, cam_cy=595,
            hero_scale=1.7, boss_scale=3.0, is_hard=False, with_hud=True,
            badge_text=None,
        )
        after_im = render_zoomed_ingame_scene(
            built[s1_m["id"]], s1_m, heroes, bosses,
            cam_zoom=2.40, cam_cx=960, cam_cy=595,
            hero_scale=1.7, boss_scale=3.0, is_hard=False, with_hud=True,
            badge_text=None,
            nearest_map=(built[s1_m["id"]].size == (2304, 1296)),
        )
        cmp_im = after_im.copy()
        cmp_im.paste(before_im.crop((0, 0, W // 2, H)), (0, 0))
        cd = ImageDraw.Draw(cmp_im)
        cd.line([(W // 2, 0), (W // 2, H)], fill=(109, 242, 180), width=4)
        f_lbl = load_font(20, True)
        cd.rounded_rectangle([24, 980, 595, 1054], radius=12, fill=(14, 15, 28, 232), outline=(255, 126, 156, 235), width=2)
        cd.text((40, 1002), "BEFORE · 기존 1344×756 원본 (3.43× 늘림)", fill=(255, 178, 196), font=f_lbl)
        cd.rounded_rectangle([1275, 980, 1896, 1054], radius=12, fill=(14, 15, 28, 232), outline=(109, 242, 180, 235), width=2)
        cd.text((1292, 1002), "AFTER · 확정 도트 2px (2304×1296 · Point)", fill=(109, 242, 180), font=f_lbl)
        cmp_im.save(CMP_DIR / "Stage1_240x_Before_vs_After_4K.png", format="PNG", optimize=True)

    # 8) Lobby — 2.40x Zoom Before (1344x756) vs After (2304x1296 Dot 2px) Side-by-Side Comparison!
    import build_lobby_modular_1920 as lmod
    if lmod.UNIFIED_BASE_SRC.exists() and lobby_is_dot:
        old_lobby = lmod.composite_lobby_with_props(
            lmod.build_lobby_clean_base(None),
            lmod.extract_all_lobby_props(None),
            lmod.get_default_lobby_layout(lmod.extract_all_lobby_props(None)),
        )
        lb_before = render_zoomed_ingame_scene(
            old_lobby, lobby_m, heroes, bosses,
            cam_zoom=2.40, cam_cx=960, cam_cy=585,
            hero_scale=1.7, boss_scale=3.0, is_hard=False, with_hud=True,
            badge_text=None, nearest_map=False,
        )
        lb_after = render_zoomed_ingame_scene(
            built[lobby_m["id"]], lobby_m, heroes, bosses,
            cam_zoom=2.40, cam_cx=960, cam_cy=585,
            hero_scale=1.7, boss_scale=3.0, is_hard=False, with_hud=True,
            badge_text=None, nearest_map=True,
        )
        lcmp = lb_after.copy()
        lcmp.paste(lb_before.crop((0, 0, W // 2, H)), (0, 0))
        lcd = ImageDraw.Draw(lcmp)
        lcd.line([(W // 2, 0), (W // 2, H)], fill=(109, 242, 180), width=4)
        f_lbl = load_font(20, True)
        lcd.rounded_rectangle([24, 980, 595, 1054], radius=12, fill=(14, 15, 28, 232), outline=(255, 126, 156, 235), width=2)
        lcd.text((40, 1002), "BEFORE · 기존 대기실 (1344×756 늘림)", fill=(255, 178, 196), font=f_lbl)
        lcd.rounded_rectangle([1275, 980, 1896, 1054], radius=12, fill=(14, 15, 28, 232), outline=(109, 242, 180, 235), width=2)
        lcd.text((1292, 1002), "AFTER · 확정 도트 2px (2304×1296 · Point)", fill=(109, 242, 180), font=f_lbl)
        lcmp.save(CMP_DIR / "Lobby_240x_Before_vs_After_Dot2px.png", format="PNG", optimize=True)

    print(f"Saved static zoomed scale comparison sheets in: {CMP_DIR}")


def build_interactive_ingame_viewer(
    built: dict[str, Image.Image],
    heroes: dict[str, Image.Image],
    bosses: dict[str, tuple[Image.Image, int, int]],
    lobby_clean_base: Image.Image | None,
) -> None:
    # Embed 4K maps at 3840x2160 WebP (quality=90) so in-browser 2.40x zoom is razor-sharp while keeping HTML compact!
    import base64
    from io import BytesIO
    def pil_to_lossless_webp_uri(im_p: Image.Image) -> str:
        buf = BytesIO()
        im_p.save(buf, format="WEBP", lossless=True, quality=85)
        return "data:image/webp;base64," + base64.b64encode(buf.getvalue()).decode("ascii")

    map_uris = {}
    for mid, im in built.items():
        if im.size == (2304, 1296):
            map_uris[mid] = pil_to_lossless_webp_uri(im)
        elif im.width > 3840:
            im_emb = im.resize((3840, 2160), Image.Resampling.LANCZOS)
            map_uris[mid] = m7.pil_to_webp_uri(im_emb, quality=90)
        elif im.width > 1920:
            map_uris[mid] = m7.pil_to_webp_uri(im, quality=90)
        else:
            map_uris[mid] = m7.pil_to_webp_uri(im, quality=88)
    # Keep Soft 4K Stage 1 available as fallback comparison tab + embed lossless pixel-art variants (2px / 3px / 4px)!
    s1_4k_p = UHD_DIR / "01_stage1_village_square_3840x2160.png"
    if s1_4k_p.exists():
        map_uris["01_stage1_soft4k"] = m7.pil_to_webp_uri(Image.open(s1_4k_p).convert("RGB"), quality=90)
    for pkey, fname in [
        ("01_stage1_dot2px", "01_stage1_dot_2px_2304x1296.png"),
        ("01_stage1_dot3px", "01_stage1_dot_3px_1536x864.png"),
        ("01_stage1_dot4px", "01_stage1_dot_4px_1152x648.png"),
    ]:
        pp = PIX_DIR / fname
        if pp.exists():
            map_uris[pkey] = pil_to_lossless_webp_uri(Image.open(pp).convert("RGB"))
    if lobby_clean_base is not None:
        if lobby_clean_base.size == (2304, 1296):
            map_uris["00_lobby_clean_base"] = pil_to_lossless_webp_uri(lobby_clean_base)
        else:
            map_uris["00_lobby_clean_base"] = m7.pil_to_webp_uri(lobby_clean_base, quality=88)
    hero_uris = {k: m7.pil_to_data_uri(im) for k, im in heroes.items()}
    boss_uris = {k: m7.pil_to_data_uri(v[0]) for k, v in bosses.items()}
    boss_meta = {
        k: {
            "fx": v[1],
            "fy": v[2],
            "w": v[0].width,
            "h": v[0].height,
            "visH": (v[0].getbbox()[3] - v[0].getbbox()[1]) if v[0].getbbox() else v[0].height,
        }
        for k, v in bosses.items()
    }
    hero_meta = {
        k: {
            "fx": 32,
            "fy": 58,
            "w": im.width,
            "h": im.height,
            "visH": (im.getbbox()[3] - im.getbbox()[1]) if im.getbbox() else im.height,
        }
        for k, im in heroes.items()
    }

    payload = {
        "maps": m1920.MAPS_META,
        "mapUris": map_uris,
        "heroUris": hero_uris,
        "heroMeta": hero_meta,
        "bossUris": boss_uris,
        "bossMeta": boss_meta,
    }
    data_json = json.dumps(payload, ensure_ascii=False)

    html = f"""<!doctype html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Astella · 1920×1080 인게임 카메라 줌 & 캐릭터·보스 스케일 조정기</title>
<style>
  :root {{
    --bg: #080912; --panel: rgba(16, 17, 30, 0.94); --card: #16182a;
    --border: rgba(146, 152, 206, 0.24); --text: #eef0fa; --muted: #9aa2c8;
    --gold: #f4ca60; --mint: #6df2b4; --cyan: #67d8ff; --violet: #b694ff; --rose: #ff7e9c;
  }}
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  html, body {{ width: 100%; height: 100%; background: var(--bg); color: var(--text); font-family: "Malgun Gothic", "Pretendard", system-ui, sans-serif; overflow: hidden; }}
  .app {{ display: flex; flex-direction: column; width: 100%; height: 100%; }}

  .topbar {{
    display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 8px;
    padding: 8px 14px; background: var(--panel); border-bottom: 1px solid var(--border); z-index: 20;
  }}
  .topbar.hidden {{ display: none; }}
  .brand {{ display: flex; align-items: center; gap: 10px; }}
  .brand h1 {{ font-size: 14.5px; color: var(--gold); letter-spacing: -.01em; }}
  .brand .pill {{ font-size: 11px; padding: 2px 8px; border-radius: 999px; background: rgba(109,242,180,0.16); color: var(--mint); border: 1px solid rgba(109,242,180,0.45); font-weight: 700; }}

  .grp {{
    display: flex; align-items: center; gap: 5px; flex-wrap: wrap;
    background: rgba(255,255,255,0.03); border: 1px solid rgba(255,255,255,0.08);
    border-radius: 9px; padding: 4px 8px;
  }}
  .lbl {{ font-size: 11px; color: var(--muted); font-weight: 700; margin-right: 2px; }}
  .btn {{
    background: rgba(255,255,255,0.06); color: var(--text); border: 1px solid rgba(255,255,255,0.14);
    border-radius: 6px; padding: 4px 9px; font-size: 11.5px; cursor: pointer; font-weight: 600;
  }}
  .btn:hover {{ background: rgba(255,255,255,0.14); }}
  .btn.active {{ background: var(--gold); color: #161321; border-color: var(--gold); font-weight: 800; }}
  .btn.mint {{ background: var(--mint); color: #0b2217; border-color: var(--mint); font-weight: 800; }}
  .btn.cyan {{ background: var(--cyan); color: #09202b; border-color: var(--cyan); font-weight: 800; }}
  .btn.violet {{ background: var(--violet); color: #1a0f34; border-color: var(--violet); font-weight: 800; }}
  .btn.rose {{ background: var(--rose); color: #2b0a14; border-color: var(--rose); font-weight: 800; }}

  .main {{ flex: 1; display: flex; min-height: 0; position: relative; }}
  .stage-wrap {{
    flex: 1; min-width: 0; min-height: 0; background: #05060c;
    display: flex; align-items: center; justify-content: center; overflow: hidden; position: relative;
  }}
  .stage-wrap.native100 {{ overflow: auto; align-items: flex-start; justify-content: flex-start; }}
  canvas#gameCanvas {{
    display: block; background: #090a14;
    box-shadow: 0 12px 44px rgba(0,0,0,0.72); border: 1px solid rgba(255,255,255,0.12);
    cursor: grab;
  }}
  canvas#gameCanvas.dragging {{ cursor: grabbing; }}
  canvas#gameCanvas.crisp {{ image-rendering: pixelated; image-rendering: crisp-edges; }}

  .sidebar {{
    width: 326px; flex-shrink: 0; background: var(--panel); border-left: 1px solid var(--border);
    padding: 12px; overflow-y: auto; display: flex; flex-direction: column; gap: 11px; z-index: 15;
  }}
  .sidebar.hidden {{ display: none; }}
  .panel-box {{
    background: rgba(255,255,255,0.03); border: 1px solid rgba(255,255,255,0.09);
    border-radius: 10px; padding: 10px 11px; display: flex; flex-direction: column; gap: 7px;
  }}
  .panel-box.zoom-box {{ border-color: rgba(103, 216, 255, 0.42); background: rgba(103, 216, 255, 0.05); }}
  .panel-title {{ font-size: 12.5px; font-weight: 800; color: var(--gold); display: flex; justify-content: space-between; align-items: center; }}
  .slider-row {{ display: flex; flex-direction: column; gap: 4px; }}
  .slider-val {{ font-weight: 800; color: var(--mint); }}
  .slider-sub {{ font-size: 11px; color: var(--muted); }}
  input[type=range] {{ width: 100%; accent-color: var(--gold); cursor: pointer; }}
  .chip-row {{ display: flex; flex-wrap: wrap; gap: 4px; }}
  .chip {{
    font-size: 11px; padding: 3px 7px; border-radius: 6px; cursor: pointer;
    background: rgba(255,255,255,0.06); border: 1px solid rgba(255,255,255,0.14); color: var(--text);
  }}
  .chip:hover {{ border-color: var(--gold); color: var(--gold); }}
  .chip.sel {{ background: rgba(244,202,96,0.22); border-color: var(--gold); color: var(--gold); font-weight: 800; }}

  .stat-grid {{ display: grid; grid-template-columns: 1fr 1fr; gap: 6px; font-size: 11.5px; }}
  .stat-cell {{ background: rgba(0,0,0,0.28); border: 1px solid rgba(255,255,255,0.07); border-radius: 7px; padding: 6px 8px; }}
  .stat-k {{ font-size: 10.5px; color: var(--muted); }}
  .stat-v {{ font-size: 13px; font-weight: 800; color: var(--text); margin-top: 2px; }}

  .floating-restore {{
    position: fixed; top: 12px; right: 12px; z-index: 50; display: none;
    background: rgba(16,17,30,0.88); color: var(--gold); border: 1px solid var(--gold);
    border-radius: 8px; padding: 6px 12px; font-size: 12px; font-weight: 800; cursor: pointer;
  }}
  .floating-restore.show {{ display: block; }}
  .hint-bar {{
    position: absolute; bottom: 10px; left: 12px; z-index: 10; pointer-events: none;
    background: rgba(10,11,20,0.78); border: 1px solid rgba(255,255,255,0.14);
    border-radius: 7px; padding: 5px 10px; font-size: 11px; color: #c8d0ec;
  }}
  .toast {{
    position: fixed; bottom: 20px; right: 20px; z-index: 80;
    background: rgba(20, 34, 28, 0.95); color: var(--mint); border: 1px solid var(--mint);
    border-radius: 8px; padding: 8px 14px; font-size: 12px; font-weight: 700;
    opacity: 0; pointer-events: none; transition: opacity .2s ease;
  }}
  .toast.show {{ opacity: 1; }}
</style>
</head>
<body>
<div class="app">
  <div class="topbar" id="topbar">
    <div class="brand">
      <h1>ASTELLA · 1920×1080 인게임 카메라 줌 & 스케일 조정기</h1>
      <span class="pill" id="viewBadge">줌 2.40× (확정) · 16:9 맞춤</span>
    </div>

    <div class="grp" id="mapBtns">
      <span class="lbl">맵</span>
      <button class="btn" data-map="lobby" onclick="selectMap('lobby')">대기실</button>
      <button class="btn active" data-map="stage1" onclick="selectMap('stage1')">S1 광장(마름모)</button>
      <button class="btn" data-map="stage2" onclick="selectMap('stage2')">S2 온실</button>
      <button class="btn" data-map="stage3" onclick="selectMap('stage3')">S3 종루</button>
      <button class="btn" data-map="stage4" onclick="selectMap('stage4')">S4 극장</button>
      <button class="btn" data-map="stage5" onclick="selectMap('stage5')">S5 재판소</button>
      <button class="btn" data-map="stage6" onclick="selectMap('stage6')">S6 정문</button>
    </div>

    <div class="grp" id="topStyleBtns" style="border-color:rgba(109,242,180,0.45);background:rgba(109,242,180,0.08);">
      <span class="lbl" style="color:var(--mint);">1맵 화풍</span>
      <button class="btn" data-s1style="soft4k" onclick="setS1Style('soft4k')">1 소프트 4K</button>
      <button class="btn mint" data-s1style="dot2px" onclick="setS1Style('dot2px')">2 도트 2px (확정)</button>
      <button class="btn" data-s1style="dot3px" onclick="setS1Style('dot3px')">3 도트 3px</button>
      <button class="btn" data-s1style="dot4px" onclick="setS1Style('dot4px')">4 도트 4px</button>
    </div>

    <div class="grp">
      <span class="lbl">1920×1080 뷰</span>
      <button class="btn active" id="btnFit" onclick="setViewMode('fit')">화면 맞춤 (16:9)</button>
      <button class="btn" id="btnNative" onclick="setViewMode('native')">1:1 원배율</button>
      <button class="btn" onclick="toggleFullscreen()">전체화면 (F)</button>
      <button class="btn" onclick="togglePureInGame()">순수 게임화면 (H)</button>
    </div>
  </div>

  <div class="main">
    <div class="stage-wrap" id="stageWrap">
      <canvas id="gameCanvas" class="crisp" width="1920" height="1080"></canvas>
      <div class="hint-bar" id="hintBar">WASD/방향키: 아스텔라 직접 이동 + 카메라 추적 · 휠: 카메라 줌 · 빈곳 드래그: 카메라 팬 · 캐릭터 드래그: 위치조정 · H: 순수 인게임뷰 · F: 전체화면</div>
    </div>

    <aside class="sidebar" id="sidebar">
      <div class="panel-box" style="border-color:rgba(109,242,180,0.48);background:rgba(109,242,180,0.06);">
        <div class="panel-title"><span style="color:var(--mint);">1맵 배경 화풍 (단축키 1~4)</span><span class="slider-val" style="color:var(--mint);" id="s1StyleTxt">도트 2px (확정)</span></div>
        <div class="chip-row" id="s1StyleChips">
          <button class="chip" data-s1style="soft4k" onclick="setS1Style('soft4k')">1 소프트 4K</button>
          <button class="chip sel" data-s1style="dot2px" onclick="setS1Style('dot2px')">2 도트 2px (확정)</button>
          <button class="chip" data-s1style="dot3px" onclick="setS1Style('dot3px')">3 도트 3px</button>
          <button class="chip" data-s1style="dot4px" onclick="setS1Style('dot4px')">4 도트 4px (1:1)</button>
        </div>
        <div class="slider-sub">확정: 도트 2px (2304×1296 · 72색 · Point) · 숫자키 1~4 실시간 비교</div>
      </div>

      <div class="panel-box zoom-box">
        <div class="panel-title">
          <span style="color:var(--cyan);">인게임 카메라 확대 (Zoom · 2.40× 확정)</span>
          <span class="slider-val" style="color:var(--cyan);" id="zoomTxt">2.40×</span>
        </div>
        <div class="slider-row">
          <input type="range" id="zoomSlider" min="1.00" max="3.00" step="0.05" value="2.40" oninput="setCamZoom(parseFloat(this.value))">
          <div class="slider-sub" id="zoomInfo">보이는 맵 영역 800×450 px (2.40× 확정 · HUD 고정)</div>
        </div>
        <div class="chip-row">
          <button class="chip" onclick="setCamZoom(1.90)">1.90×</button>
          <button class="chip" onclick="setCamZoom(2.15)">2.15×</button>
          <button class="chip" onclick="setCamZoom(2.30)">2.30×</button>
          <button class="chip sel" onclick="setCamZoom(2.40)">2.40× 확정</button>
          <button class="chip" onclick="setCamZoom(2.55)">2.55×</button>
          <button class="chip" onclick="setCamZoom(2.75)">2.75×</button>
        </div>
        <div class="chip-row" style="margin-top:2px;">
          <button class="btn cyan" id="togFollow" onclick="toggleFlag('followHero')">WASD 이동 시 카메라 추적</button>
          <button class="btn" onclick="centerCamera()">카메라 중앙</button>
        </div>
      </div>

      <div class="panel-box">
        <div class="panel-title"><span>확정 2.40× 기준 조합 프리셋</span></div>
        <div class="chip-row">
          <button class="chip sel" onclick="applyCombo(2.40, 1.7, 3.0)">확정 표준 (2.40 / 1.7 / 3.0)</button>
          <button class="chip" onclick="applyCombo(2.40, 1.6, 2.7)">컴팩트 (2.40 / 1.6 / 2.7)</button>
          <button class="chip" onclick="applyCombo(2.40, 1.8, 3.0)">영웅 크게 (2.40 / 1.8 / 3.0)</button>
          <button class="chip" onclick="applyCombo(2.40, 1.7, 3.3)">초대형 보스 (2.40 / 1.7 / 3.3)</button>
          <button class="chip" onclick="applyCombo(2.15, 1.7, 3.0)">살짝 넓게 (2.15 / 1.7 / 3.0)</button>
        </div>
      </div>

      <div class="panel-box">
        <div class="panel-title"><span>영웅 (파티 4인) 월드 크기</span><span class="slider-val" id="heroScaleTxt">1.7×</span></div>
        <div class="slider-row">
          <input type="range" id="heroSlider" min="1.0" max="3.5" step="0.1" value="1.7" oninput="setHeroScale(parseFloat(this.value))">
          <div class="slider-sub" id="heroPxInfo">화면 실키 151px · 1080p의 14.0% (월드 63px)</div>
        </div>
        <div class="chip-row">
          <button class="chip" onclick="setHeroScale(1.5)">1.5×</button>
          <button class="chip sel" onclick="setHeroScale(1.7)">1.7× 확정</button>
          <button class="chip" onclick="setHeroScale(1.8)">1.8×</button>
          <button class="chip" onclick="setHeroScale(2.0)">2.0×</button>
          <button class="chip" onclick="setHeroScale(2.2)">2.2×</button>
        </div>
      </div>

      <div class="panel-box">
        <div class="panel-title"><span>보스 월드 크기</span><span class="slider-val" style="color:var(--violet);" id="bossScaleTxt">3.0×</span></div>
        <div class="slider-row">
          <input type="range" id="bossSlider" min="1.0" max="4.0" step="0.1" value="3.0" oninput="setBossScale(parseFloat(this.value))">
          <div class="slider-sub" id="bossPxInfo">화면 실키 446px · 1080p의 41.3% (월드 186px)</div>
        </div>
        <div class="chip-row">
          <button class="chip" onclick="setBossScale(2.5)">2.5×</button>
          <button class="chip" onclick="setBossScale(2.8)">2.8×</button>
          <button class="chip sel" onclick="setBossScale(3.0)">3.0× 확정</button>
          <button class="chip" onclick="setBossScale(3.3)">3.3×</button>
        </div>
      </div>

      <div class="panel-box">
        <div class="panel-title"><span>1920×1080 실제 화면 비율</span></div>
        <div class="stat-grid">
          <div class="stat-cell"><div class="stat-k">보스 / 영웅 체급비</div><div class="stat-v" id="ratioVal">2.09배</div></div>
          <div class="stat-cell"><div class="stat-k">화면 영웅 높이</div><div class="stat-v" id="heroPctVal">104px (9.6%)</div></div>
          <div class="stat-cell"><div class="stat-k">화면 보스 높이</div><div class="stat-v" id="bossPctVal">217px (20.1%)</div></div>
          <div class="stat-cell"><div class="stat-k">카메라 중심</div><div class="stat-v" id="camPosVal">960, 585</div></div>
        </div>
      </div>

      <div class="panel-box">
        <div class="panel-title"><span>배경 부드러움 (추가 Blur)</span><span class="slider-val" style="color:var(--cyan);" id="blurTxt">0.0 px</span></div>
        <div class="slider-row">
          <input type="range" id="blurSlider" min="0.0" max="2.5" step="0.1" value="0.0" oninput="setBgBlur(parseFloat(this.value))">
          <div class="slider-sub">맵 배경에만 적용 · 영웅/보스 도트와 HUD는 항상 100% 선명 유지</div>
        </div>
        <div class="chip-row">
          <button class="chip sel" onclick="setBgBlur(0.0)">0.0 기본(소프트4K)</button>
          <button class="chip" onclick="setBgBlur(0.5)">0.5px</button>
          <button class="chip" onclick="setBgBlur(1.0)">1.0px</button>
          <button class="chip" onclick="setBgBlur(1.5)">1.5px</button>
          <button class="chip" onclick="setBgBlur(2.0)">2.0px</button>
        </div>
      </div>

      <div class="panel-box">
        <div class="panel-title"><span>인게임 표시 옵션</span></div>
        <div class="chip-row">
          <button class="btn mint" id="togHud" onclick="toggleFlag('hud')">인게임 HUD</button>
          <button class="btn mint" id="togHeroes" onclick="toggleFlag('heroes')">파티 4인</button>
          <button class="btn violet" id="togBoss" onclick="toggleFlag('boss')">보스</button>
          <button class="btn" id="togHard" onclick="toggleFlag('hard')">하드 각성</button>
          <button class="btn cyan" id="togTelegraph" onclick="toggleFlag('telegraph')">장판 예고</button>
          <button class="btn" id="togGrid" onclick="toggleFlag('grid')">10×10 그리드</button>
          <button class="btn mint" id="togLobbyProps" onclick="toggleFlag('lobbyProps')">대기실 프롭</button>
          <button class="btn active" id="togCrisp" onclick="toggleFlag('crisp')">픽셀 선명</button>
        </div>
      </div>

      <div class="panel-box">
        <div class="panel-title"><span>배치 & 저장</span></div>
        <div class="chip-row">
          <button class="btn" onclick="resetPositions()">위치·카메라 초기화</button>
          <button class="btn" onclick="copyScaleSpec()">수치 복사</button>
          <button class="btn active" onclick="downloadPng()">1920×1080 PNG 저장</button>
        </div>
      </div>
    </aside>
  </div>
</div>

<button class="floating-restore" id="restoreBtn" onclick="togglePureInGame()">조정 UI 다시 열기 (H)</button>
<div class="toast" id="toast"></div>

<script>
const DATA = {data_json};
const imgCache = {{ maps: {{}}, heroes: {{}}, bosses: {{}} }};

const state = {{
  mapKey: 'stage1',
  viewMode: 'fit',
  camZoom: 2.40,
  camX: 960,
  camY: 595,
  followHero: true,
  heroScale: 1.7,
  bossScale: 3.0,
  s1Style: 'dot2px',
  bgBlur: 0.0,
  hud: true,
  heroes: true,
  boss: true,
  hard: false,
  telegraph: false,
  grid: false,
  lobbyProps: true,
  crisp: true,
  pureMode: false,
  positions: {{}},
  dragTarget: null,
  dragOffset: [0, 0],
  panning: false,
  panStart: [0, 0],
  panCamStart: [960, 585],
  keys: {{}},
}};

function initPositions() {{
  for (const m of DATA.maps) {{
    state.positions[m.key] = {{
      heroes: m.heroes.map(([k, x, y, flip]) => ({{ kind: 'hero', key: k, x, y, flip }})),
      bosses_normal: (m.bosses_normal || []).map(([k, x, y, flip]) => ({{ kind: 'boss', key: k, x, y, flip }})),
      bosses_hard: (m.bosses_hard || []).map(([k, x, y, flip]) => ({{ kind: 'boss', key: k, x, y, flip }})),
    }};
  }}
  state.camX = 960;
  state.camY = 585;
}}

function loadImg(src) {{
  return new Promise(res => {{ const im = new Image(); im.onload = () => res(im); im.src = src; }});
}}

async function preload() {{
  initPositions();
  const tasks = [];
  for (const [k, v] of Object.entries(DATA.mapUris)) tasks.push(loadImg(v).then(im => imgCache.maps[k] = im));
  for (const [k, v] of Object.entries(DATA.heroUris)) tasks.push(loadImg(v).then(im => imgCache.heroes[k] = im));
  for (const [k, v] of Object.entries(DATA.bossUris)) tasks.push(loadImg(v).then(im => imgCache.bosses[k] = im));
  await Promise.all(tasks);
  resizeCanvasFit();
  updateUI();
  requestAnimationFrame(tick);
}}

function getMap() {{ return DATA.maps.find(m => m.key === state.mapKey); }}

function clampCam() {{
  const vw = 1920 / state.camZoom, vh = 1080 / state.camZoom;
  state.camX = Math.max(vw / 2, Math.min(1920 - vw / 2, state.camX));
  state.camY = Math.max(vh / 2, Math.min(1080 - vh / 2, state.camY));
}}

function getViewport() {{
  clampCam();
  const vw = 1920 / state.camZoom, vh = 1080 / state.camZoom;
  return {{ vx0: state.camX - vw / 2, vy0: state.camY - vh / 2, vw, vh }};
}}

function worldToScreen(wx, wy, vp) {{
  return [(wx - vp.vx0) * state.camZoom, (wy - vp.vy0) * state.camZoom];
}}

function screenToWorld(sx, sy, vp) {{
  return [vp.vx0 + sx / state.camZoom, vp.vy0 + sy / state.camZoom];
}}

function showToast(msg) {{
  const t = document.getElementById('toast');
  t.textContent = msg;
  t.classList.add('show');
  clearTimeout(t._tm);
  t._tm = setTimeout(() => t.classList.remove('show'), 2200);
}}

function resizeCanvasFit() {{
  const wrap = document.getElementById('stageWrap');
  const cv = document.getElementById('gameCanvas');
  if (state.viewMode === 'native') {{
    wrap.classList.add('native100');
    cv.style.width = '1920px'; cv.style.height = '1080px';
    document.getElementById('viewBadge').textContent = `줌 ${{state.camZoom.toFixed(2)}}× · 1:1 원배율`;
  }} else {{
    wrap.classList.remove('native100');
    const pad = state.pureMode ? 0 : 10;
    const aw = Math.max(320, wrap.clientWidth - pad * 2);
    const ah = Math.max(180, wrap.clientHeight - pad * 2);
    const ratio = 16 / 9;
    let cw = aw, ch = aw / ratio;
    if (ch > ah) {{ ch = ah; cw = ah * ratio; }}
    cv.style.width = Math.floor(cw) + 'px';
    cv.style.height = Math.floor(ch) + 'px';
    const pct = Math.round((cw / 1920) * 100);
    document.getElementById('viewBadge').textContent = `줌 ${{state.camZoom.toFixed(2)}}× · 16:9 맞춤 (${{pct}}%)`;
  }}
}}

function drawEllipse(ctx, cx, cy, rx, ry, fill, stroke, lw = 3) {{
  ctx.save();
  ctx.beginPath(); ctx.ellipse(cx, cy, rx, ry, 0, 0, Math.PI * 2);
  if (fill) {{ ctx.fillStyle = fill; ctx.fill(); }}
  if (stroke) {{ ctx.strokeStyle = stroke; ctx.lineWidth = lw; ctx.stroke(); }}
  ctx.restore();
}}

function drawRoundRect(ctx, x, y, w, h, r, fill, stroke, lw = 2) {{
  ctx.save();
  ctx.beginPath(); ctx.roundRect(x, y, w, h, r);
  if (fill) {{ ctx.fillStyle = fill; ctx.fill(); }}
  if (stroke) {{ ctx.strokeStyle = stroke; ctx.lineWidth = lw; ctx.stroke(); }}
  ctx.restore();
}}

function drawTelegraphs(ctx, m) {{
  const [x1, y1, x2, y2] = m.playable_box;
  const sw = x2 - x1, sh = y2 - y1;
  const cx = (x1 + x2) / 2, cy = (y1 + y2) / 2;
  ctx.save();
  if (m.key === 'lobby') {{
    drawEllipse(ctx, 495, 365, 84, 42, 'rgba(109,242,180,0.24)', 'rgba(109,242,180,0.95)', 3);
    drawEllipse(ctx, 960, 344, 60, 30, 'rgba(103,216,255,0.22)', 'rgba(103,216,255,0.92)', 3);
    drawEllipse(ctx, 1525, 594, 76, 38, 'rgba(244,202,96,0.22)', 'rgba(244,202,96,0.92)', 3);
  }} else if (m.key === 'stage1') {{
    const rx = sw / 2, ry = sh / 2, hw = 0.095;
    const isoPt = (u, v) => [cx + (u - v) * rx * 0.5, cy + (u + v) * ry * 0.5];
    const drawBand = (pts) => {{
      ctx.beginPath(); ctx.moveTo(pts[0][0], pts[0][1]);
      for (let i = 1; i < pts.length; i++) ctx.lineTo(pts[i][0], pts[i][1]);
      ctx.closePath();
      ctx.fillStyle = 'rgba(235,52,68,0.22)'; ctx.fill();
      ctx.strokeStyle = 'rgba(255,108,116,0.90)'; ctx.lineWidth = 2.5; ctx.stroke();
    }};
    drawBand([isoPt(-0.96, -hw), isoPt(0.96, -hw), isoPt(0.96, hw), isoPt(-0.96, hw)]);
    drawBand([isoPt(-hw, -0.96), isoPt(hw, -0.96), isoPt(hw, 0.96), isoPt(-hw, 0.96)]);
    drawEllipse(ctx, cx, cy, rx * 0.28, ry * 0.28, 'rgba(235,52,68,0.25)', 'rgba(255,118,126,0.95)', 3);
    drawEllipse(ctx, cx, cy, rx * 0.62, ry * 0.62, null, 'rgba(255,118,126,0.55)', 2.5);
  }} else if (m.key === 'stage2') {{
    ctx.fillStyle = 'rgba(235,52,68,0.20)'; ctx.strokeStyle = 'rgba(255,105,115,0.88)'; ctx.lineWidth = 3;
    ctx.fillRect(cx, y1 + 8, sw / 2 - 8, sh - 16); ctx.strokeRect(cx, y1 + 8, sw / 2 - 8, sh - 16);
    drawEllipse(ctx, cx - sw * 0.25, cy, 88, 85, 'rgba(72,240,255,0.25)', 'rgba(130,250,255,0.95)', 3);
    drawEllipse(ctx, cx + sw * 0.25, cy, 88, 85, 'rgba(72,240,255,0.25)', 'rgba(130,250,255,0.95)', 3);
  }} else if (m.key === 'stage3') {{
    const pts = [[x1+sw*0.25, y1+sh*0.25, true], [x1+sw*0.75, y1+sh*0.25, false], [x1+sw*0.75, y1+sh*0.75, false], [x1+sw*0.25, y1+sh*0.75, false]];
    for (const [px, py, act] of pts) drawEllipse(ctx, px, py, 86, 83, act ? 'rgba(244,202,96,0.30)' : 'rgba(109,242,180,0.18)', act ? '#ffe070' : '#6df2b4', 3);
    drawEllipse(ctx, cx, cy, 150, 145, 'rgba(176,104,255,0.20)', 'rgba(210,152,255,0.95)', 3);
  }} else if (m.key === 'stage4') {{
    ctx.fillStyle = 'rgba(235,52,68,0.20)'; ctx.strokeStyle = 'rgba(255,105,115,0.88)'; ctx.lineWidth = 3;
    ctx.fillRect(x1 + 8, y1 + 8, sw / 2 - 8, sh - 16); ctx.strokeRect(x1 + 8, y1 + 8, sw / 2 - 8, sh - 16);
  }} else if (m.key === 'stage5') {{
    drawEllipse(ctx, x1 + sw * 0.25, cy, 132, 127, 'rgba(103,216,255,0.18)', 'rgba(130,225,255,0.92)', 3);
    drawEllipse(ctx, x1 + sw * 0.75, cy, 132, 127, 'rgba(244,202,96,0.18)', 'rgba(255,218,112,0.92)', 3);
    ctx.fillStyle = 'rgba(235,52,68,0.28)'; ctx.fillRect(cx - 14, y1 + 4, 28, sh - 8);
  }} else if (m.key === 'stage6') {{
    drawEllipse(ctx, 800, 645, 72, 69, 'rgba(72,185,255,0.26)', 'rgba(128,225,255,0.98)', 3.5);
    drawEllipse(ctx, 1120, 645, 72, 69, 'rgba(72,185,255,0.26)', 'rgba(128,225,255,0.98)', 3.5);
  }}
  ctx.restore();
}}

function drawHUD(ctx, m) {{
  ctx.save();
  const party = [
    ['guardian', '아스텔라 (수호 · WASD)', 1.00, 0.88, '#f2c860'],
    ['lance', '세라핀 (창술)', 0.92, 0.74, '#70e0ff'],
    ['chrono', '루나 (시공)', 0.86, 0.95, '#ba92ff'],
    ['nebula', '노아 (성운)', 0.96, 0.81, '#6df2b4'],
  ];
  const px0 = 26, py0 = 24;
  party.forEach(([hk, name, hp, mp, col], i) => {{
    const y = py0 + i * 62;
    drawRoundRect(ctx, px0, y, 268, 52, 10, 'rgba(14,15,28,0.78)', 'rgba(96,90,136,0.76)', 2);
    drawRoundRect(ctx, px0 + 6, y + 6, 40, 40, 7, 'rgba(26,28,48,0.92)', col, 2);
    const him = imgCache.heroes[hk];
    if (him) {{
      ctx.imageSmoothingEnabled = false;
      ctx.drawImage(him, 14, 18, 36, 36, px0 + 8, y + 8, 36, 36);
    }}
    ctx.fillStyle = '#eef0fc'; ctx.font = 'bold 13px "Malgun Gothic", sans-serif';
    ctx.fillText(name, px0 + 54, y + 20);
    drawRoundRect(ctx, px0 + 54, y + 25, 202, 11, 4, 'rgba(24,24,38,0.9)', null);
    drawRoundRect(ctx, px0 + 55, y + 26, Math.round(200 * hp), 9, 3, '#54d694', null);
    drawRoundRect(ctx, px0 + 54, y + 39, 202, 7, 3, 'rgba(24,24,38,0.9)', null);
    drawRoundRect(ctx, px0 + 55, y + 40, Math.round(200 * mp), 5, 2, '#54aef8', null);
  }});

  if (m.key === 'lobby') {{
    drawRoundRect(ctx, 710, 20, 500, 62, 12, 'rgba(14,15,28,0.78)', 'rgba(218,184,108,0.85)', 2);
    ctx.fillStyle = '#f6da86'; ctx.font = 'bold 17px "Malgun Gothic", sans-serif';
    ctx.textAlign = 'center';
    ctx.fillText('여명의 성소 · 원정 대기실', 960, 46);
    ctx.fillStyle = '#b8c6e6'; ctx.font = '13px "Malgun Gothic", sans-serif';
    ctx.fillText('북서쪽(NW) 아치문으로 이동하여 레이드 출격', 960, 68);
    ctx.textAlign = 'left';
  }} else {{
    drawRoundRect(ctx, 560, 20, 800, 76, 12, 'rgba(14,14,26,0.82)', 'rgba(212,172,98,0.86)', 2);
    ctx.fillStyle = '#f6e098'; ctx.font = 'bold 16px "Malgun Gothic", sans-serif';
    ctx.fillText(m.boss_title + (state.hard ? '  [하드 각성]' : '  [노멀]'), 578, 44);
    ctx.fillStyle = '#ff949e'; ctx.font = 'bold 13px "Malgun Gothic", sans-serif';
    ctx.textAlign = 'right'; ctx.fillText('×20줄 · 84%', 1344, 44); ctx.textAlign = 'left';
    drawRoundRect(ctx, 576, 54, 768, 22, 6, 'rgba(28,18,30,0.94)', 'rgba(92,62,76,0.85)', 1);
    drawRoundRect(ctx, 577, 55, Math.round(766 * 0.84), 20, 5, state.hard ? '#c43e80' : '#da424e', null);
    drawRoundRect(ctx, 576, 80, 768, 12, 4, 'rgba(24,22,36,0.92)', null);
    drawRoundRect(ctx, 577, 81, Math.round(766 * 0.58), 10, 3, '#e0b04a', null);
  }}

  drawRoundRect(ctx, 1620, 24, 274, 62, 10, 'rgba(14,15,28,0.78)', 'rgba(96,90,136,0.75)', 2);
  ctx.fillStyle = '#f6da86'; ctx.font = 'bold 13px "Malgun Gothic", sans-serif';
  const stTag = m.key === 'stage1' ? ({{ soft4k: ' · 4K', dot2px: ' · 도트2px', dot3px: ' · 도트3px', dot4px: ' · 도트4px' }}[state.s1Style] || '') : '';
  ctx.fillText(`${{m.title}}${{stTag}} · 줌 ${{state.camZoom.toFixed(2)}}×`, 1636, 48);
  ctx.fillStyle = '#6df2b4'; ctx.font = '12px "Malgun Gothic", sans-serif';
  ctx.fillText(`영웅 ${{state.heroScale.toFixed(1)}}× · 보스 ${{state.bossScale.toFixed(1)}}× (FHD)`, 1636, 69);

  const hx0 = 635, hy0 = 976;
  drawRoundRect(ctx, hx0, hy0, 650, 84, 14, 'rgba(14,15,28,0.82)', 'rgba(198,168,98,0.84)', 2);
  drawEllipse(ctx, hx0 + 46, hy0 + 42, 32, 32, 'rgba(168,42,58,0.92)', '#e8c476', 2);
  drawEllipse(ctx, hx0 + 604, hy0 + 42, 32, 32, 'rgba(46,118,208,0.92)', '#e8c476', 2);
  ctx.fillStyle = '#fff'; ctx.font = 'bold 13px "Malgun Gothic", sans-serif';
  ctx.textAlign = 'center';
  ctx.fillText('HP', hx0 + 46, hy0 + 47);
  ctx.fillText('MP', hx0 + 604, hy0 + 47);
  ctx.textAlign = 'left';
  const keys = ['Q','W','E','R','A','S','SPC'];
  const cols = ['#4e9ae0','#daac4a','#70d4a8','#d8567c','#a47ce8','#e49252','#68e0f0'];
  keys.forEach((k, i) => {{
    const sx = hx0 + 96 + i * 66, sy = hy0 + 14;
    drawRoundRect(ctx, sx, sy, 56, 56, 8, 'rgba(28,30,50,0.92)', cols[i], 2);
    drawRoundRect(ctx, sx + 8, sy + 12, 40, 32, 5, cols[i] + '44', null);
    ctx.fillStyle = '#f6f2e0'; ctx.font = 'bold 11px "Malgun Gothic", sans-serif';
    ctx.fillText(k, sx + 6, sy + 15);
  }});
  ctx.restore();
}}

function getActiveEntities() {{
  const pos = state.positions[state.mapKey];
  const list = [];
  if (state.boss) {{
    const bl = state.hard ? pos.bosses_hard : pos.bosses_normal;
    for (const b of bl) list.push(b);
  }}
  if (state.heroes) {{
    for (const h of pos.heroes) list.push(h);
  }}
  return list;
}}

function render() {{
  const cv = document.getElementById('gameCanvas');
  const ctx = cv.getContext('2d');
  const m = getMap();
  const vp = getViewport();
  ctx.clearRect(0, 0, 1920, 1080);

  // World-Space Camera Transform!
  ctx.save();
  ctx.scale(state.camZoom, state.camZoom);
  ctx.translate(-vp.vx0, -vp.vy0);

  // 1) Map backdrop (supports Official Dot 2px NEAREST on Lobby & Stage 1 + Soft 4K comparison + optional blur!)
  ctx.save();
  const isPixS1 = (m.key === 'stage1' && state.s1Style !== 'soft4k' && imgCache.maps['01_stage1_' + state.s1Style]);
  const isPixLobby = (m.key === 'lobby');
  ctx.imageSmoothingEnabled = !(isPixS1 || isPixLobby);
  if (!(isPixS1 || isPixLobby)) ctx.imageSmoothingQuality = 'high';
  if (state.bgBlur > 0.01) ctx.filter = `blur(${{state.bgBlur.toFixed(1)}}px)`;
  let mapImg = imgCache.maps[m.id];
  if (m.key === 'lobby' && !state.lobbyProps && imgCache.maps['00_lobby_clean_base']) {{
    mapImg = imgCache.maps['00_lobby_clean_base'];
  }} else if (m.key === 'stage1' && state.s1Style === 'soft4k' && imgCache.maps['01_stage1_soft4k']) {{
    mapImg = imgCache.maps['01_stage1_soft4k'];
  }} else if (isPixS1) {{
    mapImg = imgCache.maps['01_stage1_' + state.s1Style];
  }}
  if (mapImg) ctx.drawImage(mapImg, 0, 0, 1920, 1080);
  ctx.restore();

  // 2) Grid & Telegraphs in world space
  if (state.grid && m.grid_n > 0) {{
    const [x1, y1, x2, y2] = m.playable_box;
    const sw = x2 - x1, sh = y2 - y1;
    ctx.save();
    if (m.is_diamond) {{
      const cx = (x1 + x2) / 2, cy = (y1 + y2) / 2, rx = sw / 2, ry = sh / 2;
      const iso = (u, v) => [cx + (u - v) * rx * 0.5, cy + (u + v) * ry * 0.5];
      ctx.strokeStyle = 'rgba(109,242,180,0.88)'; ctx.lineWidth = 3 / state.camZoom;
      ctx.beginPath(); ctx.moveTo(cx, y1); ctx.lineTo(x2, cy); ctx.lineTo(cx, y2); ctx.lineTo(x1, cy); ctx.closePath(); ctx.stroke();
      ctx.strokeStyle = 'rgba(103,216,255,0.45)'; ctx.lineWidth = 1.5 / state.camZoom;
      for (let i = 1; i < m.grid_n; i++) {{
        const t = -1 + 2 * i / m.grid_n;
        const a = iso(t, -1), b = iso(t, 1), c = iso(-1, t), d = iso(1, t);
        ctx.beginPath(); ctx.moveTo(a[0], a[1]); ctx.lineTo(b[0], b[1]); ctx.stroke();
        ctx.beginPath(); ctx.moveTo(c[0], c[1]); ctx.lineTo(d[0], d[1]); ctx.stroke();
      }}
    }} else {{
      ctx.strokeStyle = 'rgba(109,242,180,0.88)'; ctx.lineWidth = 3 / state.camZoom; ctx.strokeRect(x1, y1, sw, sh);
      ctx.strokeStyle = 'rgba(103,216,255,0.45)'; ctx.lineWidth = 1.5 / state.camZoom;
      for (let i = 1; i < m.grid_n; i++) {{
        const gx = x1 + sw * i / m.grid_n, gy = y1 + sh * i / m.grid_n;
        ctx.beginPath(); ctx.moveTo(gx, y1); ctx.lineTo(gx, y2); ctx.stroke();
        ctx.beginPath(); ctx.moveTo(x1, gy); ctx.lineTo(x2, gy); ctx.stroke();
      }}
    }}
    ctx.restore();
  }}
  if (state.telegraph) drawTelegraphs(ctx, m);

  // 3) Y-sorted crisp pixel-art entities in world space
  const ents = getActiveEntities().slice().sort((a, b) => a.y - b.y);
  for (const e of ents) {{
    const isBoss = e.kind === 'boss';
    const sc = isBoss ? state.bossScale : state.heroScale;
    const im = isBoss ? imgCache.bosses[e.key] : imgCache.heroes[e.key];
    if (!im) continue;
    const meta = isBoss ? DATA.bossMeta[e.key] : DATA.heroMeta[e.key];
    if (isBoss) {{
      drawEllipse(ctx, e.x, e.y, (state.hard ? 34 : 26) * sc, (state.hard ? 15 : 11) * sc, 'rgba(12,10,24,0.54)', null);
    }} else {{
      drawEllipse(ctx, e.x, e.y, 12 * sc, 5.5 * sc, 'rgba(12,10,24,0.50)', null);
      if (e.key === 'guardian' && state.followHero) {{
        drawEllipse(ctx, e.x, e.y, 14 * sc, 6.5 * sc, null, 'rgba(244,202,96,0.55)', 1.8 / state.camZoom);
      }}
    }}
    const dw = im.width * sc, dh = im.height * sc;
    const dx = e.x - meta.fx * sc, dy = e.y - meta.fy * sc;
    ctx.save();
    ctx.imageSmoothingEnabled = !state.crisp;
    if (e.flip) {{
      ctx.translate(dx + dw, dy);
      ctx.scale(-1, 1);
      ctx.drawImage(im, 0, 0, dw, dh);
    }} else {{
      ctx.drawImage(im, dx, dy, dw, dh);
    }}
    ctx.restore();
    if (state.dragTarget === e) {{
      drawEllipse(ctx, e.x, e.y, (isBoss ? 36 : 16) * sc, (isBoss ? 16 : 7) * sc, null, '#f4ca60', 2.2 / state.camZoom);
    }}
  }}

  ctx.restore();

  // 4) Native 1920x1080 Screen-Space Raid HUD (never blurred or stretched by camera zoom!)
  if (state.hud) drawHUD(ctx, m);
}}

function updateUI() {{
  document.querySelectorAll('#mapBtns .btn').forEach(b => b.classList.toggle('active', b.dataset.map === state.mapKey));
  document.getElementById('btnFit').classList.toggle('active', state.viewMode === 'fit');
  document.getElementById('btnNative').classList.toggle('active', state.viewMode === 'native');

  document.getElementById('zoomSlider').value = state.camZoom;
  document.getElementById('zoomTxt').textContent = state.camZoom.toFixed(2) + '×';
  const vw = Math.round(1920 / state.camZoom), vh = Math.round(1080 / state.camZoom);
  document.getElementById('zoomInfo').textContent = `보이는 맵 영역 ${{vw}}×${{vh}} px (HUD 1920×1080 고정)`;

  document.getElementById('heroSlider').value = state.heroScale;
  document.getElementById('bossSlider').value = state.bossScale;
  document.getElementById('blurSlider').value = state.bgBlur;
  document.getElementById('heroScaleTxt').textContent = state.heroScale.toFixed(1) + '×';
  document.getElementById('bossScaleTxt').textContent = state.bossScale.toFixed(1) + '×';
  document.getElementById('blurTxt').textContent = state.bgBlur.toFixed(1) + ' px';
  const s1Names = {{ soft4k: '소프트 4K', dot2px: '도트 2px', dot3px: '도트 3px', dot4px: '도트 4px' }};
  document.getElementById('s1StyleTxt').textContent = s1Names[state.s1Style] || '소프트 4K';
  document.querySelectorAll('#s1StyleChips .chip').forEach(b => b.classList.toggle('sel', b.dataset.s1style === state.s1Style));
  document.querySelectorAll('#topStyleBtns .btn').forEach(b => b.className = 'btn' + (b.dataset.s1style === state.s1Style ? ' mint' : ''));

  const heroWorldPx = Math.round(37 * state.heroScale);
  const heroScreenPx = Math.round(37 * state.heroScale * state.camZoom);
  const m = getMap();
  const bList = state.hard ? m.bosses_hard : m.bosses_normal;
  const bKey = (bList && bList.length > 0) ? bList[0][0] : (state.hard ? 's1_hard' : 's1_normal');
  const bMeta = DATA.bossMeta[bKey];
  const bossWorldPx = Math.round(bMeta.visH * state.bossScale);
  const bossScreenPx = Math.round(bMeta.visH * state.bossScale * state.camZoom);

  const hPct = (heroScreenPx / 1080 * 100).toFixed(1);
  const bPct = (bossScreenPx / 1080 * 100).toFixed(1);
  document.getElementById('heroPxInfo').textContent = `화면 실키 ${{heroScreenPx}}px (${{hPct}}%) · 월드 ${{heroWorldPx}}px`;
  document.getElementById('bossPxInfo').textContent = `화면 실키 ${{bossScreenPx}}px (${{bPct}}%) · 월드 ${{bossWorldPx}}px`;

  document.getElementById('ratioVal').textContent = (bossScreenPx / Math.max(1, heroScreenPx)).toFixed(2) + '배';
  document.getElementById('heroPctVal').textContent = `${{heroScreenPx}}px (${{hPct}}%)`;
  document.getElementById('bossPctVal').textContent = `${{bossScreenPx}}px (${{bPct}}%)`;
  document.getElementById('camPosVal').textContent = `${{Math.round(state.camX)}}, ${{Math.round(state.camY)}}`;

  const toggles = [
    ['followHero', 'togFollow', 'cyan'],
    ['hud', 'togHud', 'mint'], ['heroes', 'togHeroes', 'mint'], ['boss', 'togBoss', 'violet'],
    ['hard', 'togHard', 'rose'], ['telegraph', 'togTelegraph', 'cyan'], ['grid', 'togGrid', 'active'],
    ['lobbyProps', 'togLobbyProps', 'mint'], ['crisp', 'togCrisp', 'active'],
  ];
  for (const [k, id, cls] of toggles) {{
    const el = document.getElementById(id);
    if (el) el.className = 'btn' + (state[k] ? ' ' + cls : '');
  }}
  document.getElementById('gameCanvas').classList.toggle('crisp', state.crisp);
  resizeCanvasFit();
}}

function selectMap(k) {{ state.mapKey = k; state.camX = 960; state.camY = 585; updateUI(); }}
function setViewMode(mode) {{ state.viewMode = mode; updateUI(); }}
function setCamZoom(v) {{ state.camZoom = Math.max(1.0, Math.min(3.0, Math.round(v * 20) / 20)); clampCam(); updateUI(); }}
function setHeroScale(v) {{ state.heroScale = Math.round(v * 10) / 10; updateUI(); }}
function setBossScale(v) {{ state.bossScale = Math.round(v * 10) / 10; updateUI(); }}
function setBgBlur(v) {{ state.bgBlur = Math.max(0.0, Math.min(2.5, Math.round(v * 10) / 10)); updateUI(); }}
function setS1Style(st) {{ state.s1Style = st; if (state.mapKey !== 'stage1') state.mapKey = 'stage1'; updateUI(); }}
function applyCombo(z, hs, bs) {{ state.camZoom = z; state.heroScale = hs; state.bossScale = bs; clampCam(); updateUI(); }}
function toggleFlag(k) {{ state[k] = !state[k]; updateUI(); }}
function centerCamera() {{ state.camX = 960; state.camY = 585; clampCam(); updateUI(); }}

function resetPositions() {{
  initPositions();
  updateUI();
  showToast('위치와 카메라를 기본값으로 초기화했습니다.');
}}

function togglePureInGame() {{
  state.pureMode = !state.pureMode;
  document.getElementById('topbar').classList.toggle('hidden', state.pureMode);
  document.getElementById('sidebar').classList.toggle('hidden', state.pureMode);
  document.getElementById('hintBar').style.display = state.pureMode ? 'none' : 'block';
  document.getElementById('restoreBtn').classList.toggle('show', state.pureMode);
  resizeCanvasFit();
}}

function toggleFullscreen() {{
  if (!document.fullscreenElement) document.documentElement.requestFullscreen?.();
  else document.exitFullscreen?.();
}}

function copyScaleSpec() {{
  const m = getMap();
  const hScr = Math.round(37 * state.heroScale * state.camZoom);
  const bKey = ((state.hard ? m.bosses_hard : m.bosses_normal)[0] || ['s1_normal'])[0];
  const bScr = Math.round(DATA.bossMeta[bKey].visH * state.bossScale * state.camZoom);
  const txt = `Astella 1920x1080 In-Game Camera & Scale Spec (${{m.title}})\\n- Camera Zoom: ${{state.camZoom.toFixed(2)}}x (Visible World: ${{Math.round(1920/state.camZoom)}}x${{Math.round(1080/state.camZoom)}} px, Unity OrthoSize = baseOrtho / ${{state.camZoom.toFixed(2)}})\\n- Hero Scale: ${{state.heroScale.toFixed(1)}}x (On-screen ~${{hScr}}px, ${{(hScr/10.8).toFixed(1)}}% of 1080p)\\n- Boss Scale (${{state.hard?'Hard':'Normal'}}): ${{state.bossScale.toFixed(1)}}x (On-screen ~${{bScr}}px, ${{(bScr/10.8).toFixed(1)}}% of 1080p, ${{(bScr/hScr).toFixed(2)}}x hero)`;
  navigator.clipboard?.writeText(txt).then(() => showToast('카메라 줌 + 스케일 수치를 복사했습니다!'));
}}

function downloadPng() {{
  const cv = document.getElementById('gameCanvas');
  const a = document.createElement('a');
  a.download = `astella_${{state.mapKey}}_1920x1080_Z${{state.camZoom.toFixed(2)}}_H${{state.heroScale.toFixed(1)}}_B${{state.bossScale.toFixed(1)}}.png`;
  a.href = cv.toDataURL('image/png');
  a.click();
  showToast('1920×1080 확대 인게임 PNG 스냅샷을 저장했습니다!');
}}

function canvasScreenPoint(ev) {{
  const cv = document.getElementById('gameCanvas');
  const r = cv.getBoundingClientRect();
  return [((ev.clientX - r.left) / r.width) * 1920, ((ev.clientY - r.top) / r.height) * 1080];
}}

function hitTestWorld(wx, wy) {{
  const ents = getActiveEntities().slice().sort((a, b) => b.y - a.y);
  for (const e of ents) {{
    const isBoss = e.kind === 'boss';
    const sc = isBoss ? state.bossScale : state.heroScale;
    const meta = isBoss ? DATA.bossMeta[e.key] : DATA.heroMeta[e.key];
    const x0 = e.x - meta.fx * sc, y0 = e.y - meta.fy * sc;
    const x1 = x0 + meta.w * sc, y1 = y0 + meta.h * sc;
    if (wx >= x0 && wx <= x1 && wy >= y0 && wy <= y1) return e;
  }}
  return null;
}}

const cvEl = document.getElementById('gameCanvas');
cvEl.addEventListener('pointerdown', (ev) => {{
  if (ev.button === 2) return;
  const [sx, sy] = canvasScreenPoint(ev);
  const vp = getViewport();
  const [wx, wy] = screenToWorld(sx, sy, vp);
  const hit = hitTestWorld(wx, wy);
  if (hit) {{
    state.dragTarget = hit;
    state.dragOffset = [wx - hit.x, wy - hit.y];
  }} else {{
    state.panning = true;
    state.panStart = [sx, sy];
    state.panCamStart = [state.camX, state.camY];
  }}
  cvEl.classList.add('dragging');
  cvEl.setPointerCapture(ev.pointerId);
}});
cvEl.addEventListener('pointermove', (ev) => {{
  if (state.dragTarget) {{
    const [sx, sy] = canvasScreenPoint(ev);
    const vp = getViewport();
    const [wx, wy] = screenToWorld(sx, sy, vp);
    state.dragTarget.x = Math.round(Math.max(40, Math.min(1880, wx - state.dragOffset[0])));
    state.dragTarget.y = Math.round(Math.max(80, Math.min(1060, wy - state.dragOffset[1])));
  }} else if (state.panning) {{
    const [sx, sy] = canvasScreenPoint(ev);
    state.camX = state.panCamStart[0] - (sx - state.panStart[0]) / state.camZoom;
    state.camY = state.panCamStart[1] - (sy - state.panStart[1]) / state.camZoom;
    clampCam();
    document.getElementById('camPosVal').textContent = `${{Math.round(state.camX)}}, ${{Math.round(state.camY)}}`;
  }}
}});
cvEl.addEventListener('pointerup', () => {{
  state.dragTarget = null;
  state.panning = false;
  cvEl.classList.remove('dragging');
}});
cvEl.addEventListener('contextmenu', (ev) => {{
  ev.preventDefault();
  const [sx, sy] = canvasScreenPoint(ev);
  const [wx, wy] = screenToWorld(sx, sy, getViewport());
  const hit = hitTestWorld(wx, wy);
  if (hit) hit.flip = !hit.flip;
}});
cvEl.addEventListener('wheel', (ev) => {{
  ev.preventDefault();
  const delta = ev.deltaY < 0 ? 0.05 : -0.05;
  setCamZoom(state.camZoom + delta);
}}, {{ passive: false }});

window.addEventListener('resize', resizeCanvasFit);
window.addEventListener('keydown', (e) => {{
  state.keys[e.key.toLowerCase()] = true;
  if (e.key === 'h' || e.key === 'H') togglePureInGame();
  else if (e.key === 'f' || e.key === 'F') toggleFullscreen();
  else if (e.key === '1') setS1Style('soft4k');
  else if (e.key === '2') setS1Style('dot2px');
  else if (e.key === '3') setS1Style('dot3px');
  else if (e.key === '4') setS1Style('dot4px');
}});
window.addEventListener('keyup', (e) => {{ state.keys[e.key.toLowerCase()] = false; }});

// Smooth 60 FPS loop for WASD playable movement & smooth Unity-style camera follow!
let lastT = performance.now();
function tick(now) {{
  const dt = Math.min(0.05, (now - lastT) / 1000);
  lastT = now;

  let mx = 0, my = 0;
  if (state.keys['w'] || state.keys['arrowup']) my -= 1;
  if (state.keys['s'] || state.keys['arrowdown']) my += 1;
  if (state.keys['a'] || state.keys['arrowleft']) mx -= 1;
  if (state.keys['d'] || state.keys['arrowright']) mx += 1;

  const pos = state.positions[state.mapKey];
  if (pos && pos.heroes.length > 0 && (mx !== 0 || my !== 0)) {{
    const len = Math.hypot(mx, my);
    const speed = 260;
    const lead = pos.heroes[0];
    lead.x = Math.max(40, Math.min(1880, lead.x + (mx / len) * speed * dt));
    lead.y = Math.max(80, Math.min(1060, lead.y + (my / len) * speed * dt));
    if (mx < 0) lead.flip = true;
    else if (mx > 0) lead.flip = false;
    if (state.followHero && !state.panning) {{
      const lerp = 1 - Math.exp(-7 * dt);
      state.camX += (lead.x - state.camX) * lerp;
      state.camY += (lead.y - state.camY) * lerp;
      clampCam();
      document.getElementById('camPosVal').textContent = `${{Math.round(state.camX)}}, ${{Math.round(state.camY)}}`;
    }}
  }}
  render();
  requestAnimationFrame(tick);
}}

preload();
</script>
</body>
</html>
"""
    for out_p in HTML_OUTS:
        out_p.write_text(html, encoding="utf-8")
        print(f"Saved Interactive 1920x1080 In-Game Scale Viewer: {out_p} ({out_p.stat().st_size / 1024:.1f} KB)")


def main() -> None:
    heroes = {k: m7.load_party8_hero(p) for k, p in m7.HERO_PATHS.items()}
    bosses = {
        k: (Image.open(spec["path"]).convert("RGBA"), spec["fx"], spec["fy"])
        for k, spec in m7.BOSS_SPECS.items()
    }
    built = {}
    for m in m1920.MAPS_META:
        # Automatically prefer Official Dot 2px (2304x1296), then 4K+ (4608x2592), then FHD!
        p_dot2 = DOT2PX_DIR / f"{m['id']}_dot2px_2304x1296.png"
        p_4608 = UHD_DIR / f"{m['id']}_4608x2592.png"
        p_3840 = UHD_DIR / f"{m['id']}_3840x2160.png"
        p_fhd = NAT_DIR / f"{m['id']}.png"
        src_p = p_dot2 if p_dot2.exists() else (p_4608 if p_4608.exists() else (p_3840 if p_3840.exists() else p_fhd))
        built[m["id"]] = Image.open(src_p).convert("RGB")
        print(f"  Loaded {m['id']} from {src_p.name} ({built[m['id']].size[0]}x{built[m['id']].size[1]})")
    lobby_clean_dot = DOT2PX_DIR / "00_lobby_clean_base_dot2px_2304x1296.png"
    lobby_clean_p = lobby_clean_dot if lobby_clean_dot.exists() else (EXPORT_DIR / "lobby_clean_base.png")
    lobby_clean = Image.open(lobby_clean_p).convert("RGB") if lobby_clean_p.exists() else None

    build_static_scale_sheets(built, heroes, bosses)
    build_interactive_ingame_viewer(built, heroes, bosses, lobby_clean)
    print("DONE: Zoomed 1920x1080 In-Game Viewer & Scale Comparison assets built.")


if __name__ == "__main__":
    main()
