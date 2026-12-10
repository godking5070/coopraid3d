"""
Master Builder for Stage 1 Boss ("마을 수호 석상" — Village Guardian Statue) in Sephiria-Tiny Pixel Art Style.
Exports:
  - 01_normal/       : Native 96x96 (Equipped + Unarmed Body), Idle-4F, Walk-4F, 6 Signature Patterns (128x128), manifest.json
  - 02_hard_gargoyle/: Native 96x96 (Full + Wingless Body), Idle-4F, Walk-4F, 6 Signature Patterns (128x128), manifest.json
  - Parts/           : Separated Club, Shield (Front/Back), Articulated Gargoyle Wings (Right/Left)
  - Previews         : Preview-Stage1-All4Dir-Sheet.png, Preview-Stage1-Patterns-Sheet.png,
                       Preview-Stage1-Boss-vs-Party-Diorama.gif & .png
  - Interactive HTML : stage1-guardian-boss.html & index.html (self-contained, mobile/iPad-safe)
"""
from __future__ import annotations

import base64
import io
import json
import shutil
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont

import stage1_sprites as sp
import stage1_patterns as pt

REPO_ROOT = Path(__file__).resolve().parents[3]
OUT_ROOT = REPO_ROOT / "Boss-Production" / "Stage1-Guardian-Sephiria"
CHAR_SEPH_ROOT = Path(r"C:\Users\godki\orca\workspaces\Astella\Character-resource\Character-Production\Playable12-Sephiria-Tiny")

IDLE_FPS = 5.0
WALK_FPS = 6.0


def load_font(size: int, bold: bool = False):
    for p in (
        [r"C:\Windows\Fonts\malgunbd.ttf", r"C:\Windows\Fonts\segoeui.ttf"]
        if bold
        else [r"C:\Windows\Fonts\malgun.ttf", r"C:\Windows\Fonts\segoeui.ttf"]
    ):
        if Path(p).exists():
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def png_b64(im: Image.Image) -> str:
    buf = io.BytesIO()
    im.save(buf, format="PNG", optimize=True)
    return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode("ascii")


def save_4dir_sheet(frames_by_dir: dict[str, list[Image.Image]], out_path: Path):
    """Pack 4 directions (rows: FR, FL, BL, BR) x N frames (cols) into a Unity-ready sprite sheet."""
    sample = frames_by_dir["front_right"][0]
    w, h = sample.size
    n = len(frames_by_dir["front_right"])
    sheet = Image.new("RGBA", (w * n, h * 4), (0, 0, 0, 0))
    for ri, (dk, _, _) in enumerate(sp.DIRS):
        for ci, im in enumerate(frames_by_dir[dk]):
            sheet.paste(im, (ci * w, ri * h))
    out_path.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out_path)


def save_gif(frames: list[Image.Image], out_path: Path, fps: float, scale: int = 2, bg=(72, 62, 52, 255)):
    out_path.parent.mkdir(parents=True, exist_ok=True)
    gif_frames = []
    for f in frames:
        w, h = f.size
        canvas = Image.new("RGBA", (w, h), bg)
        canvas.alpha_composite(f, (0, 0))
        scaled = canvas.resize((w * scale, h * scale), Image.Resampling.NEAREST)
        gif_frames.append(scaled.convert("P", palette=Image.Palette.ADAPTIVE, colors=128))
    gif_frames[0].save(
        out_path,
        save_all=True,
        append_images=gif_frames[1:],
        duration=int(round(1000.0 / fps)),
        loop=0,
        optimize=True,
    )


def count_colors(im: Image.Image) -> int:
    arr = np.array(im)
    opaque = arr[arr[:, :, 3] > 0][:, :3]
    if len(opaque) == 0:
        return 0
    return int(len(np.unique(opaque.reshape(-1, 3), axis=0)))


def load_reference_heroes() -> list[tuple[str, str, list[Image.Image]]]:
    """Load 4 real 24x24 Sephiria heroes from Character-resource for 1:1 scale diorama comparison."""
    hero_specs = [
        ("01_guardian",      "front_right"),
        ("04_chronomancer",  "front_right"),
        ("08_dragon_lancer", "front_left"),
        ("11_nebula_mage",   "front_left"),
    ]
    loaded = []
    for slug, dk in hero_specs:
        fdir = CHAR_SEPH_ROOT / slug / "Idle-4F" / "Frames-24px"
        frames = []
        for fi in range(4):
            fp = fdir / f"{slug}_tiny_{dk}_f0{fi}.png"
            if fp.exists():
                frames.append(Image.open(fp).convert("RGBA"))
        if len(frames) == 4:
            loaded.append((slug, dk, frames))
    return loaded


def export_form(form_key: str, folder_name: str, meta: dict):
    form_dir = OUT_ROOT / folder_name
    nat_dir = form_dir / "Native-96px"
    body_dir = nat_dir / "Body"
    idle_dir = form_dir / "Idle-4F"
    idle_fdir = idle_dir / "Frames-96px"
    walk_dir = form_dir / "Walk-4F"
    walk_fdir = walk_dir / "Frames-96px"
    pat_root = form_dir / "Patterns"

    for d in (nat_dir, body_dir, idle_fdir, walk_fdir, pat_root):
        d.mkdir(parents=True, exist_ok=True)

    is_normal = (form_key == "normal")
    base_eq: dict[str, Image.Image] = {}
    base_body: dict[str, Image.Image] = {}
    idle_4dir: dict[str, list[Image.Image]] = {}
    walk_4dir: dict[str, list[Image.Image]] = {}

    for dk, _, _ in sp.DIRS:
        if is_normal:
            eq_im = sp.render_normal_dir(dk, equipped=True)
            bd_im = sp.render_normal_dir(dk, equipped=False)
            idle_fs = sp.build_normal_idle_4f(dk, equipped=True)
            walk_fs = sp.build_normal_walk_4f(dk, equipped=True)
        else:
            eq_im = sp.render_hard_dir(dk, with_wings=True)
            bd_im = sp.render_hard_dir(dk, with_wings=False)
            idle_fs = sp.build_hard_idle_4f(dk, with_wings=True)
            walk_fs = sp.build_hard_walk_4f(dk, with_wings=True)

        base_eq[dk] = eq_im
        base_body[dk] = bd_im
        idle_4dir[dk] = idle_fs
        walk_4dir[dk] = walk_fs

        eq_im.save(nat_dir / f"{folder_name}_{dk}.png")
        bd_im.save(body_dir / f"{folder_name}_body_{dk}.png")

        for fi, fim in enumerate(idle_fs):
            fim.save(idle_fdir / f"{folder_name}_idle_{dk}_f0{fi}.png")
        for fi, fim in enumerate(walk_fs):
            fim.save(walk_fdir / f"{folder_name}_walk_{dk}_f0{fi}.png")

    # 4-dir master strips for Base, Body, Idle, Walk
    sheet_base = Image.new("RGBA", (sp.CANVAS * 4, sp.CANVAS), (0, 0, 0, 0))
    sheet_body = Image.new("RGBA", (sp.CANVAS * 4, sp.CANVAS), (0, 0, 0, 0))
    for i, (dk, _, _) in enumerate(sp.DIRS):
        sheet_base.paste(base_eq[dk], (i * sp.CANVAS, 0))
        sheet_body.paste(base_body[dk], (i * sp.CANVAS, 0))
    sheet_base.save(nat_dir / f"{folder_name}_4Dir_Sheet.png")
    sheet_body.save(body_dir / f"{folder_name}_Body_4Dir_Sheet.png")

    save_4dir_sheet(idle_4dir, idle_dir / f"{folder_name}_Idle_4F_Sheet.png")
    save_gif(idle_4dir["front_right"], idle_dir / f"{folder_name}_Idle_2x.gif", IDLE_FPS, scale=2)
    save_4dir_sheet(walk_4dir, walk_dir / f"{folder_name}_Walk_4F_Sheet.png")
    save_gif(walk_4dir["front_right"], walk_dir / f"{folder_name}_Walk_2x.gif", WALK_FPS, scale=2)

    # Patterns (128x128, 4-dir)
    pat_specs = pt.NORMAL_PATTERNS if is_normal else pt.HARD_PATTERNS
    built_patterns = []
    for pspec in pat_specs:
        pid = pspec["id"]
        pdir = pat_root / pid
        pfdir = pdir / "Frames-128px"
        pfdir.mkdir(parents=True, exist_ok=True)
        p4 = pt.render_pattern_4dir(form_key, pid)
        for dk, _, _ in sp.DIRS:
            for fi, fim in enumerate(p4[dk]):
                fim.save(pfdir / f"{pid}_{dk}_f0{fi}.png")
        save_4dir_sheet(p4, pdir / f"{pid}_4Dir_Sheet.png")
        save_gif(p4["front_right"], pdir / f"{pid}_FR_2x.gif", pspec["fps"], scale=2, bg=(42, 46, 56, 255))
        built_patterns.append({
            **pspec,
            "frameCount": len(p4["front_right"]),
            "frames": p4,
        })

    n_colors = count_colors(base_eq["front_right"])
    manifest = {
        "bossId": f"stage1_guardian_{form_key}",
        "stage": 1,
        "form": form_key,
        "ko": meta["ko"],
        "en": meta["en"],
        "subtitle": meta["subtitle"],
        "nativeSize": sp.CANVAS,
        "footPivot": {"x": sp.FOOT_X, "y": sp.FOOT_Y, "unityPivot": [0.5, round((sp.CANVAS - sp.FOOT_Y) / sp.CANVAS, 4)]},
        "patternCanvasSize": pt.SKILL_CANVAS,
        "patternFootPivot": {"x": pt.FOOT_X, "y": pt.FOOT_Y, "unityPivot": [0.5, round((pt.SKILL_CANVAS - pt.FOOT_Y) / pt.SKILL_CANVAS, 4)]},
        "directions": [dk for dk, _, _ in sp.DIRS],
        "paletteColors": n_colors,
        "idleFps": IDLE_FPS,
        "idleFrames": 4,
        "walkFps": WALK_FPS,
        "walkFrames": 4,
        "weaponSockets": meta["sockets"],
        "patterns": [
            {"id": p["id"], "ko": p["ko"], "en": p["en"], "fps": p["fps"], "frames": p["frameCount"], "desc": p["desc"]}
            for p in built_patterns
        ],
    }
    (form_dir / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")

    return {
        "manifest": manifest,
        "base_eq": base_eq,
        "base_body": base_body,
        "idle": idle_4dir,
        "walk": walk_4dir,
        "patterns": built_patterns,
    }


def export_parts() -> dict[str, Image.Image]:
    parts_dir = OUT_ROOT / "Parts"
    parts_dir.mkdir(parents=True, exist_ok=True)
    parts = {
        "club": Image.fromarray(sp.draw_normal_club(0.0), "RGBA"),
        "shield_front": Image.fromarray(sp.draw_normal_shield(False), "RGBA"),
        "shield_back": Image.fromarray(sp.draw_normal_shield(True), "RGBA"),
        "wing_right": Image.fromarray(sp.draw_gargoyle_wing("right", 0.0), "RGBA"),
        "wing_left": Image.fromarray(sp.draw_gargoyle_wing("left", 0.0), "RGBA"),
    }
    parts["club"].save(parts_dir / "stage1_normal_club_40px.png")
    parts["shield_front"].save(parts_dir / "stage1_normal_shield_front_40px.png")
    parts["shield_back"].save(parts_dir / "stage1_normal_shield_back_40px.png")
    parts["wing_right"].save(parts_dir / "stage1_hard_wing_right_52x56.png")
    parts["wing_left"].save(parts_dir / "stage1_hard_wing_left_52x56.png")
    return parts


def build_master_4dir_sheet(norm: dict, hard: dict, parts: dict[str, Image.Image]):
    f_title = load_font(22, bold=True)
    f_sub = load_font(13, bold=False)
    f_name = load_font(16, bold=True)
    f_dir = load_font(12, bold=False)

    W = 1040
    H = 920
    img = Image.new("RGBA", (W, H), (22, 26, 30, 255))
    draw = ImageDraw.Draw(img)

    draw.text((22, 16), "ASTELLA · 1스테이지 보스 「마을 수호 석상」 세피리아(Sephiria) 도트 마스터 시트", fill=(244, 214, 128, 255), font=f_title)
    draw.text((22, 48), "통합 96×96 네이티브 (플레이어 24×24와 1:1 픽셀 밀도 · 발 피벗 48,84) | 대각 4방향 (FR · FL · BL · BR) + 분리 파츠", fill=(170, 202, 178, 255), font=f_sub)

    rows = [
        ("01", "노멀 · 무장 완성형", "Normal Equipped", f"돌봉 + 마을 문장 방패\n{norm['manifest']['paletteColors']}색 팔레트", norm["base_eq"]),
        ("01B", "노멀 · 본체 분리형", "Normal Body Only", "무기 분리 소켓용\n기본 석상 본체", norm["base_body"]),
        ("02", "하드 · 거대 가고일", "Hard Gargoyle", f"40% 변신 · 태엽 코어 & 날개\n{hard['manifest']['paletteColors']}색 팔레트", hard["base_eq"]),
    ]

    for ri, (badge, ko, en, desc, dmap) in enumerate(rows):
        y0 = 84 + ri * 218
        draw.rounded_rectangle([20, y0, W - 20, y0 + 206], radius=12, fill=(32, 38, 44, 255), outline=(82, 98, 114, 255))
        bcol = (238, 198, 96, 255) if ri < 2 else (190, 146, 248, 255)
        draw.rounded_rectangle([34, y0 + 16, 82, y0 + 40], radius=6, fill=bcol)
        draw.text((44, y0 + 18), badge, fill=(24, 20, 32, 255), font=f_name)
        draw.text((34, y0 + 50), ko, fill=(248, 244, 236, 255), font=f_name)
        draw.text((34, y0 + 74), en, fill=(166, 206, 176, 255), font=f_dir)
        draw.text((34, y0 + 96), desc, fill=(192, 202, 214, 255), font=f_dir)

        for ci, (dk, dko, dtag) in enumerate(sp.DIRS):
            sx = 250 + ci * 190
            sy = y0 + 12
            draw.rounded_rectangle([sx, sy, sx + 180, sy + 182], radius=8, fill=(92, 76, 56, 255), outline=(128, 106, 78, 255))
            draw.ellipse([sx + 48, sy + 150, sx + 132, sy + 166], fill=(68, 54, 38, 255))
            sc = dmap[dk].resize((160, 160), Image.Resampling.NEAREST)
            img.alpha_composite(sc, (sx + 10, sy + 14))
            draw.text((sx + 8, sy + 5), f"{dko} · {dtag.split()[0]}", fill=(244, 230, 200, 255), font=f_dir)

    # Bottom row: Separated Weapon & Wing Parts
    py0 = 744
    draw.rounded_rectangle([20, py0, W - 20, H - 18], radius=12, fill=(30, 34, 42, 255), outline=(86, 100, 120, 255))
    draw.text((34, py0 + 14), "분리 무기 & 날개 파츠", fill=(244, 214, 128, 255), font=f_name)
    draw.text((34, py0 + 40), "Parts/ 독립 스프라이트\n유니티 개별 회전·연출용", fill=(176, 192, 206, 255), font=f_dir)
    part_cards = [
        ("돌봉 (40×40)", parts["club"], 2),
        ("방패 정면 (40×40)", parts["shield_front"], 2),
        ("방패 후면 (40×40)", parts["shield_back"], 2),
        ("가고일 날개 우 (52×56)", parts["wing_right"], 2),
        ("가고일 날개 좌 (52×56)", parts["wing_left"], 2),
    ]
    for pi, (lbl, pim, sc_f) in enumerate(part_cards):
        px = 250 + pi * 150
        draw.rounded_rectangle([px, py0 + 14, px + 142, py0 + 144], radius=8, fill=(56, 62, 74, 255), outline=(96, 108, 128, 255))
        draw.text((px + 8, py0 + 18), lbl, fill=(236, 234, 224, 255), font=f_dir)
        scaled = pim.resize((pim.width * sc_f, pim.height * sc_f), Image.Resampling.NEAREST)
        ox = px + (142 - scaled.width) // 2
        oy = py0 + 36 + (104 - scaled.height) // 2
        img.alpha_composite(scaled, (ox, oy))

    out_p = OUT_ROOT / "Preview-Stage1-All4Dir-Sheet.png"
    img.convert("RGB").save(out_p)
    print("Saved master 4-dir sheet:", out_p)


def build_patterns_overview_sheet(norm: dict, hard: dict):
    f_title = load_font(22, bold=True)
    f_sub = load_font(13, bold=False)
    f_name = load_font(15, bold=True)
    f_sm = load_font(11, bold=False)

    cols = 2
    card_w, card_h = 624, 152
    W = 24 + cols * card_w + 16 + 24
    H = 82 + 6 * (card_h + 10) + 20
    img = Image.new("RGBA", (W, H), (20, 24, 30, 255))
    draw = ImageDraw.Draw(img)

    draw.text((24, 16), "ASTELLA · 1스테이지 「마을 수호 석상」 보스 패턴 애니메이션 12종 (노멀 6 + 하드 6)", fill=(246, 214, 128, 255), font=f_title)
    draw.text((24, 48), "네이티브 128×128 (발 피벗 64,106) · 대각 4방향 (FR/FL/BL/BR) 스프라이트 시트 & GIF 완비 · ★ 하이라이트 임팩트 프레임", fill=(166, 198, 214, 255), font=f_sub)

    all_cols = [("노멀", (238, 198, 96, 255), norm["patterns"]), ("하드", (190, 146, 248, 255), hard["patterns"])]
    for ci, (tag, accent, pats) in enumerate(all_cols):
        for ri, p in enumerate(pats):
            x0 = 24 + ci * (card_w + 16)
            y0 = 82 + ri * (card_h + 10)
            draw.rounded_rectangle([x0, y0, x0 + card_w, y0 + card_h], radius=10, fill=(30, 36, 46, 255), outline=(74, 88, 108, 255))
            draw.rounded_rectangle([x0 + 10, y0 + 10, x0 + 54, y0 + 30], radius=5, fill=accent)
            draw.text((x0 + 18, y0 + 12), tag, fill=(24, 20, 32, 255), font=f_sm)
            draw.text((x0 + 62, y0 + 9), f"{p['ko']} ({p['frameCount']}F · {int(p['fps'])}fps)", fill=(246, 244, 236, 255), font=f_name)
            draw.text((x0 + 62, y0 + 29), p["desc"], fill=(168, 184, 204, 255), font=f_sm)

            frs = p["frames"]["front_right"]
            # Display up to 6 key frames (sample evenly if 8F)
            if len(frs) <= 6:
                idxs = list(range(len(frs)))
            else:
                idxs = [0, 1, 2, 3, 4, 6]
            for si, fi in enumerate(idxs):
                fx = x0 + 10 + si * 101
                fy = y0 + 48
                is_key = (fi == p["key_idx"])
                bd = accent if is_key else (72, 82, 98, 255)
                draw.rounded_rectangle([fx, fy, fx + 96, fy + 96], radius=6, fill=(44, 50, 62, 255), outline=bd, width=2 if is_key else 1)
                thumb = frs[fi].resize((96, 96), Image.Resampling.NEAREST)
                img.alpha_composite(thumb, (fx, fy))
                lbl = f"F{fi} ★" if is_key else f"F{fi}"
                draw.text((fx + 4, fy + 80), lbl, fill=accent if is_key else (196, 206, 220, 255), font=f_sm)

    out_p = OUT_ROOT / "Preview-Stage1-Patterns-Sheet.png"
    img.convert("RGB").save(out_p)
    print("Saved patterns overview sheet:", out_p)


def build_village_square_diorama(norm: dict, hard: dict, heroes: list[tuple[str, str, list[Image.Image]]]):
    """
    Build live 1:1 pixel-scale Astella Village Square Arena Diorama GIF & PNG:
    Shows real 24x24 Sephiria heroes facing Stage 1 Normal Statue (left) and Stage 1 Hard Gargoyle (right)!
    """
    sw, sh = 260, 124
    bg = np.zeros((sh, sw, 4), dtype=np.uint8)
    GRASS_D = (74, 108, 66, 255)
    GRASS_M = (94, 132, 78, 255)
    PAVE_L  = (164, 158, 152, 255)
    PAVE_M  = (140, 134, 130, 255)
    PAVE_D  = (114, 108, 108, 255)
    PAVE_O  = (88, 82, 86, 255)
    GOLD_T  = (216, 174, 82, 255)
    WHITE_F = (242, 238, 230, 255)

    bg[:, :] = GRASS_D
    rng = np.random.default_rng(101)
    for _ in range(260):
        bg[int(rng.integers(0, sh)), int(rng.integers(0, sw))] = GRASS_M

    # Cobblestone Village Plaza floor
    for y in range(20, 108):
        for x in range(14, sw - 14):
            if (x < 24 or x > sw - 24) and (y < 28 or y > 100):
                continue
            tile_x = (x + (6 if (y // 8) % 2 else 0)) % 12
            tile_y = y % 8
            if tile_x == 0 or tile_y == 0:
                bg[y, x] = PAVE_O
            elif tile_x <= 2 or tile_y == 1:
                bg[y, x] = PAVE_L
            else:
                bg[y, x] = PAVE_M

    # Decorative stone plaza medallions under Normal (x=82) and Hard (x=184)
    for pcx, pcy, rad_x, rad_y in [(82, 88, 30, 10), (186, 88, 36, 12)]:
        for yy in range(pcy - rad_y, pcy + rad_y + 1):
            for xx in range(pcx - rad_x, pcx + rad_x + 1):
                d2 = ((xx - pcx) / rad_x) ** 2 + ((yy - pcy) / rad_y) ** 2
                if 0.80 <= d2 <= 1.0:
                    bg[yy, xx] = GOLD_T
                elif d2 < 0.80:
                    bg[yy, xx] = PAVE_D if d2 > 0.55 else PAVE_L

    # Tiny plaza flowers on grass borders
    for fx, fy in [(10, 12), (24, 8), (236, 10), (248, 16), (12, 114), (246, 112), (130, 115)]:
        bg[fy, fx] = GOLD_T
        for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
            if 0 <= fx + dx < sw and 0 <= fy + dy < sh:
                bg[fy + dy, fx + dx] = WHITE_F

    gif_frames = []
    hero_spots = [(24, 90), (54, 108), (129, 102), (238, 94)]
    for fi in range(4):
        frame = Image.fromarray(bg.copy(), "RGBA")
        draw = ImageDraw.Draw(frame)

        # Shadows for Bosses
        draw.ellipse([82 - 22, 88 - 5, 82 + 22, 88 + 5], fill=(72, 68, 72, 180))
        draw.ellipse([186 - 28, 88 - 6, 186 + 28, 88 + 6], fill=(72, 68, 72, 180))

        # Bosses (1:1 native pixel size = 96x96, foot at (48, 84))
        n_sp = norm["idle"]["front_right"][fi]
        h_sp = hard["idle"]["front_left"][fi]
        frame.alpha_composite(n_sp, (82 - sp.FOOT_X, 88 - sp.FOOT_Y))
        frame.alpha_composite(h_sp, (186 - sp.FOOT_X, 88 - sp.FOOT_Y))

        # Real 24x24 Sephiria player heroes at 1:1 exact pixel scale!
        for idx, (slug, dk, hframes) in enumerate(heroes[:4]):
            hx, hy = hero_spots[idx]
            draw.ellipse([hx - 5, hy - 1, hx + 5, hy + 2], fill=(70, 66, 70, 190))
            frame.alpha_composite(hframes[(fi + idx) % 4], (hx - 12, hy - 21))

        gif_frames.append(
            frame.resize((sw * 3, sh * 3), Image.Resampling.NEAREST).convert("P", palette=Image.Palette.ADAPTIVE, colors=128)
        )

    out_gif = OUT_ROOT / "Preview-Stage1-Boss-vs-Party-Diorama.gif"
    gif_frames[0].save(
        out_gif,
        save_all=True,
        append_images=gif_frames[1:],
        duration=int(round(1000.0 / IDLE_FPS)),
        loop=0,
        optimize=True,
    )
    out_png = OUT_ROOT / "Preview-Stage1-Boss-vs-Party-Diorama.png"
    gif_frames[0].convert("RGB").save(out_png)
    print("Saved 1:1 scale village square diorama:", out_gif)
    return out_png


def build_html_viewer(norm: dict, hard: dict, parts: dict[str, Image.Image], heroes: list[tuple[str, str, list[Image.Image]]]):
    """Build self-contained responsive interactive Stage 1 Boss showcase & pattern sandbox HTML."""
    def pack_form(fdata: dict):
        return {
            "ko": fdata["manifest"]["ko"],
            "en": fdata["manifest"]["en"],
            "subtitle": fdata["manifest"]["subtitle"],
            "colors": fdata["manifest"]["paletteColors"],
            "base": {dk: png_b64(fdata["base_eq"][dk]) for dk, _, _ in sp.DIRS},
            "body": {dk: png_b64(fdata["base_body"][dk]) for dk, _, _ in sp.DIRS},
            "idle": {dk: [png_b64(im) for im in fdata["idle"][dk]] for dk, _, _ in sp.DIRS},
            "walk": {dk: [png_b64(im) for im in fdata["walk"][dk]] for dk, _, _ in sp.DIRS},
            "patterns": [
                {
                    "id": p["id"], "ko": p["ko"], "en": p["en"], "fps": p["fps"],
                    "desc": p["desc"], "keyIdx": p["key_idx"],
                    "frames": {dk: [png_b64(im) for im in p["frames"][dk]] for dk, _, _ in sp.DIRS},
                }
                for p in fdata["patterns"]
            ],
        }

    payload = {
        "dirs": [{"key": dk, "ko": dko, "tag": dtag} for dk, dko, dtag in sp.DIRS],
        "normal": pack_form(norm),
        "hard": pack_form(hard),
        "parts": [
            {"label": "돌봉 (40×40)", "src": png_b64(parts["club"])},
            {"label": "방패 정면 (40×40)", "src": png_b64(parts["shield_front"])},
            {"label": "방패 후면 (40×40)", "src": png_b64(parts["shield_back"])},
            {"label": "가고일 날개 우 (52×56)", "src": png_b64(parts["wing_right"])},
            {"label": "가고일 날개 좌 (52×56)", "src": png_b64(parts["wing_left"])},
        ],
        "heroes": [
            {"slug": slug, "frames": [png_b64(im) for im in hframes]}
            for slug, _dk, hframes in heroes[:4]
        ],
    }

    data_json = json.dumps(payload, ensure_ascii=False)
    html = f"""<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>ASTELLA · 1스테이지 보스 「마을 수호 석상」 세피리아 도트 리소스 뷰어</title>
<style>
  * {{ box-sizing: border-box; }}
  body {{
    max-width: 1080px; margin: 0 auto; padding: 18px 14px 44px;
    background: #161b20; color: #f3efe6;
    font-family: 'Malgun Gothic', 'Apple SD Gothic Neo', sans-serif;
  }}
  h1 {{ margin: 0 0 6px; font-size: 22px; color: #f6d57c; }}
  .sub {{ font-size: 13px; color: #a7c4b0; margin-bottom: 14px; line-height: 1.5; }}
  .bar {{
    display: flex; flex-wrap: wrap; gap: 7px; align-items: center;
    background: #212830; border: 1px solid #3c4a58; border-radius: 10px;
    padding: 10px 12px; margin-bottom: 14px;
  }}
  .bar button {{
    background: #2c3642; color: #f0ece2; border: 1px solid #4c5e70;
    border-radius: 7px; padding: 6px 11px; font-size: 13px; cursor: pointer;
  }}
  .bar button.active {{ background: #e8be5a; color: #1b1622; font-weight: 700; border-color: #ffe294; }}
  .bar button.hard-active {{ background: #b486f5; color: #191326; font-weight: 700; border-color: #dec4ff; }}
  .sep {{ width: 1px; height: 22px; background: #465768; margin: 0 2px; }}
  .layout {{ display: grid; grid-template-columns: 1.15fr 1fr; gap: 14px; margin-bottom: 16px; }}
  @media (max-width: 820px) {{ .layout {{ grid-template-columns: 1fr; }} }}
  .panel {{
    background: #1f262e; border: 1px solid #3b4a59; border-radius: 12px; padding: 12px;
  }}
  .panel-hd {{ display: flex; align-items: center; justify-content: space-between; margin-bottom: 10px; }}
  .panel-title {{ font-size: 15px; font-weight: 700; color: #f4d684; }}
  .panel-meta {{ font-size: 12px; color: #9eb6c8; }}
  canvas {{ image-rendering: pixelated; image-rendering: crisp-edges; border-radius: 8px; display: block; margin: 0 auto; }}
  .dir-grid {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 8px; margin-top: 10px; }}
  .dir-cell {{
    border-radius: 8px; padding: 6px 4px; text-align: center; cursor: pointer;
    border: 2px solid transparent; transition: border-color .15s;
  }}
  .dir-cell.selected {{ border-color: #f6d57c; }}
  .dir-cell img {{ image-rendering: pixelated; width: 96px; height: 96px; display: block; margin: 0 auto; }}
  .dir-cell .lbl {{ font-size: 11px; color: #f0e6d2; margin-top: 4px; }}
  .pat-list {{ display: grid; grid-template-columns: 1fr; gap: 6px; }}
  .pat-btn {{
    text-align: left; background: #26303a; border: 1px solid #3f5062; border-radius: 8px;
    padding: 8px 10px; color: #f2eee6; cursor: pointer;
  }}
  .pat-btn:hover {{ border-color: #84a0bc; }}
  .pat-btn.active {{ border-color: #f6d57c; background: #313b47; }}
  .pat-btn .pname {{ font-size: 13px; font-weight: 700; }}
  .pat-btn .pdesc {{ font-size: 11px; color: #a9bccf; margin-top: 2px; }}
  .parts-row {{ display: flex; flex-wrap: wrap; gap: 10px; margin-top: 10px; }}
  .part-card {{
    background: #28313c; border: 1px solid #445364; border-radius: 8px;
    padding: 8px 10px; text-align: center; min-width: 120px; flex: 1;
  }}
  .part-card img {{ image-rendering: pixelated; height: 84px; width: auto; display: block; margin: 4px auto 0; }}
  .part-card .plbl {{ font-size: 11px; color: #dce4ee; }}
  .strip {{ display: flex; gap: 6px; overflow-x: auto; padding-top: 8px; }}
  .strip .fbox {{
    background: #28313c; border: 1px solid #455668; border-radius: 6px; padding: 4px; text-align: center; flex: 0 0 auto;
  }}
  .strip .fbox.cur {{ border-color: #f6d57c; background: #353f4b; }}
  .strip .fbox img {{ image-rendering: pixelated; width: 76px; height: 76px; display: block; }}
  .strip .fbox span {{ font-size: 10px; color: #c4d2e0; }}
</style>
</head>
<body>
  <h1>ASTELLA · 1스테이지 보스 「마을 수호 석상」 세피리아(Sephiria) 도트 리소스</h1>
  <div class="sub">
    플레이어 12종(24×24)과 1:1 픽셀 밀도 정합 · 통합 96×96 보스 본체/무장 &amp; 128×128 패턴 12종(노멀 6 + 하드 6) · 대각 4방향(FR·FL·BL·BR)
  </div>

  <div class="bar">
    <button class="fbtn active" data-form="normal">🛡 노멀 · 마을 수호 석상</button>
    <button class="fbtn" data-form="hard">🪽 하드 · 거대 가고일 (40% 변신)</button>
    <div class="sep"></div>
    <button class="mbtn active" data-mode="idle">🧍 대기 (Idle 4F)</button>
    <button class="mbtn" data-mode="walk">🚶 이동 (Walk 4F)</button>
    <button class="mbtn" data-mode="body">🪨 본체 분리 (Body)</button>
    <div class="sep"></div>
    <button id="btnPlay" class="active">▶ 재생 중</button>
    <button id="btnStep">⏭ 프레임+1</button>
    <div class="sep"></div>
    <button class="zbtn" data-z="2">2×</button>
    <button class="zbtn active" data-z="3">3×</button>
    <button class="zbtn" data-z="4">4×</button>
    <div class="sep"></div>
    <button class="bgbtn active" data-bg="#7a736e">광장 석판</button>
    <button class="bgbtn" data-bg="#6f5235">흙길</button>
    <button class="bgbtn" data-bg="#4a6c42">잔디</button>
    <button class="bgbtn" data-bg="#222732">다크</button>
  </div>

  <div class="layout">
    <div class="panel">
      <div class="panel-hd">
        <span class="panel-title" id="stageTitle">노멀 · 대기 (Idle 4F)</span>
        <span class="panel-meta" id="stageMeta">96×96 · 5fps</span>
      </div>
      <canvas id="mainCanvas" width="384" height="384"></canvas>
      <div class="strip" id="frameStrip"></div>
      <div class="dir-grid" id="dirGrid"></div>
    </div>

    <div class="panel">
      <div class="panel-hd">
        <span class="panel-title" id="patTitle">노멀 시그니처 패턴 (6종 · 128×128)</span>
        <span class="panel-meta">클릭하여 즉시 재생</span>
      </div>
      <div class="pat-list" id="patList"></div>
    </div>
  </div>

  <div class="panel" style="margin-bottom:14px;">
    <div class="panel-hd">
      <span class="panel-title">⚔️ 1:1 픽셀 스케일 비교 무대 (24×24 세피리아 파티 vs 96×96 1스테이지 노멀 &amp; 하드)</span>
      <span class="panel-meta">실제 게임 내 비율 검증</span>
    </div>
    <canvas id="scaleCanvas" width="780" height="330"></canvas>
  </div>

  <div class="panel">
    <div class="panel-hd">
      <span class="panel-title">🧩 분리 무기 &amp; 가고일 날개 파츠 (Parts/)</span>
      <span class="panel-meta">유니티 소켓/본 개별 애니메이션 대응</span>
    </div>
    <div class="parts-row" id="partsRow"></div>
  </div>

<script>
const DATA = {data_json};
const cache = new Map();
function getImg(src) {{
  if (!cache.has(src)) {{
    const im = new Image();
    im.src = src;
    cache.set(src, im);
  }}
  return cache.get(src);
}}

// Preload all sprites
['normal','hard'].forEach(fk => {{
  const f = DATA[fk];
  DATA.dirs.forEach(d => {{
    getImg(f.base[d.key]); getImg(f.body[d.key]);
    f.idle[d.key].forEach(getImg); f.walk[d.key].forEach(getImg);
    f.patterns.forEach(p => p.frames[d.key].forEach(getImg));
  }});
}});
DATA.heroes.forEach(h => h.frames.forEach(getImg));

let state = {{
  form: 'normal',
  mode: 'idle',    // 'idle' | 'walk' | 'body' | 'pattern'
  patIdx: 0,
  dir: 'front_right',
  playing: true,
  zoom: 3,
  bg: '#7a736e',
  frame: 0,
  lastTs: 0,
}};

const mainCv = document.getElementById('mainCanvas');
const mainCtx = mainCv.getContext('2d');
const scaleCv = document.getElementById('scaleCanvas');
const scaleCtx = scaleCv.getContext('2d');

function currentFrames() {{
  const f = DATA[state.form];
  if (state.mode === 'idle') return {{ list: f.idle[state.dir], fps: 5, size: 96, title: `${{f.ko}} · 대기 (Idle 4F)` }};
  if (state.mode === 'walk') return {{ list: f.walk[state.dir], fps: 6, size: 96, title: `${{f.ko}} · 이동 (Walk 4F)` }};
  if (state.mode === 'body') return {{ list: [f.body[state.dir]], fps: 1, size: 96, title: `${{f.ko}} · 본체 분리 (Body Only)` }};
  const p = f.patterns[state.patIdx];
  return {{ list: p.frames[state.dir], fps: p.fps, size: 128, title: `${{f.ko}} · ${{p.ko}} (${{p.en}})` }};
}}

function rebuildUI() {{
  const f = DATA[state.form];
  // Direction selector cells
  const dg = document.getElementById('dirGrid');
  dg.innerHTML = '';
  DATA.dirs.forEach(d => {{
    const div = document.createElement('div');
    div.className = 'dir-cell' + (state.dir === d.key ? ' selected' : '');
    div.style.background = state.bg;
    const src = (state.mode === 'body') ? f.body[d.key] : f.base[d.key];
    div.innerHTML = `<img src="${{src}}" /><div class="lbl">${{d.ko}}</div>`;
    div.onclick = () => {{ state.dir = d.key; rebuildUI(); }};
    dg.appendChild(div);
  }});

  // Pattern buttons
  document.getElementById('patTitle').textContent = (state.form === 'normal' ? '노멀' : '하드 (거대 가고일)') + ' 시그니처 패턴 (6종 · 128×128)';
  const pl = document.getElementById('patList');
  pl.innerHTML = '';
  f.patterns.forEach((p, idx) => {{
    const btn = document.createElement('button');
    btn.className = 'pat-btn' + (state.mode === 'pattern' && state.patIdx === idx ? ' active' : '');
    btn.innerHTML = `<div class="pname">${{idx + 1}}. ${{p.ko}} <span style="color:#9eb6c8;font-weight:400;">(${{p.frames.front_right.length}}F · ${{p.fps}}fps)</span></div><div class="pdesc">${{p.desc}}</div>`;
    btn.onclick = () => {{
      state.mode = 'pattern'; state.patIdx = idx; state.frame = 0;
      document.querySelectorAll('.mbtn').forEach(b => b.classList.remove('active'));
      rebuildUI();
    }};
    pl.appendChild(btn);
  }});

  // Frame strip
  const cur = currentFrames();
  document.getElementById('stageTitle').textContent = cur.title;
  document.getElementById('stageMeta').textContent = `${{cur.size}}×${{cur.size}} · ${{cur.list.length}}F · ${{cur.fps}}fps`;
  const st = document.getElementById('frameStrip');
  st.innerHTML = '';
  cur.list.forEach((src, fi) => {{
    const box = document.createElement('div');
    box.className = 'fbox' + (fi === (state.frame % cur.list.length) ? ' cur' : '');
    box.innerHTML = `<img src="${{src}}" /><span>F${{fi}}</span>`;
    box.onclick = () => {{ state.playing = false; state.frame = fi; document.getElementById('btnPlay').textContent = '⏸ 일시정지'; document.getElementById('btnPlay').classList.remove('active'); rebuildUI(); }};
    st.appendChild(box);
  }});
}}

// Parts row
const pr = document.getElementById('partsRow');
DATA.parts.forEach(pt => {{
  const c = document.createElement('div');
  c.className = 'part-card';
  c.innerHTML = `<div class="plbl">${{pt.label}}</div><img src="${{pt.src}}" />`;
  pr.appendChild(c);
}});

// Button bindings
document.querySelectorAll('.fbtn').forEach(b => b.onclick = () => {{
  state.form = b.dataset.form; state.frame = 0;
  document.querySelectorAll('.fbtn').forEach(x => x.classList.remove('active','hard-active'));
  b.classList.add(state.form === 'hard' ? 'hard-active' : 'active');
  rebuildUI();
}});
document.querySelectorAll('.mbtn').forEach(b => b.onclick = () => {{
  state.mode = b.dataset.mode; state.frame = 0;
  document.querySelectorAll('.mbtn').forEach(x => x.classList.remove('active'));
  b.classList.add('active');
  rebuildUI();
}});
document.getElementById('btnPlay').onclick = e => {{
  state.playing = !state.playing;
  e.target.textContent = state.playing ? '▶ 재생 중' : '⏸ 일시정지';
  e.target.classList.toggle('active', state.playing);
}};
document.getElementById('btnStep').onclick = () => {{
  state.playing = false;
  document.getElementById('btnPlay').textContent = '⏸ 일시정지';
  document.getElementById('btnPlay').classList.remove('active');
  state.frame++;
  rebuildUI();
}};
document.querySelectorAll('.zbtn').forEach(b => b.onclick = () => {{
  state.zoom = parseInt(b.dataset.z, 10);
  document.querySelectorAll('.zbtn').forEach(x => x.classList.remove('active'));
  b.classList.add('active');
}});
document.querySelectorAll('.bgbtn').forEach(b => b.onclick = () => {{
  state.bg = b.dataset.bg;
  document.querySelectorAll('.bgbtn').forEach(x => x.classList.remove('active'));
  b.classList.add('active');
  rebuildUI();
}});

let scaleFrame = 0;
let lastScaleTs = 0;

function tick(ts) {{
  const cur = currentFrames();
  const interval = 1000 / Math.max(cur.fps, 1);
  if (state.playing && ts - state.lastTs >= interval) {{
    state.lastTs = ts;
    state.frame = (state.frame + 1) % cur.list.length;
    document.querySelectorAll('#frameStrip .fbox').forEach((el, i) => el.classList.toggle('cur', i === state.frame));
  }}

  // Render main preview
  mainCtx.imageSmoothingEnabled = false;
  mainCtx.fillStyle = state.bg;
  mainCtx.fillRect(0, 0, mainCv.width, mainCv.height);
  // Subtle pixel ground shadow
  mainCtx.fillStyle = 'rgba(20,16,28,0.28)';
  mainCtx.beginPath();
  const footRatio = cur.size === 96 ? (84 / 96) : (106 / 128);
  const drawSize = Math.min(384, cur.size * state.zoom);
  const ox = Math.floor((mainCv.width - drawSize) / 2);
  const oy = Math.floor((mainCv.height - drawSize) / 2);
  mainCtx.ellipse(mainCv.width / 2, oy + drawSize * footRatio, drawSize * 0.24, drawSize * 0.06, 0, 0, Math.PI * 2);
  mainCtx.fill();

  const spImg = getImg(cur.list[state.frame % cur.list.length]);
  if (spImg.complete) mainCtx.drawImage(spImg, ox, oy, drawSize, drawSize);

  // Render 1:1 Scale Comparison Canvas
  if (ts - lastScaleTs >= 200) {{
    lastScaleTs = ts;
    scaleFrame = (scaleFrame + 1) % 4;
  }}
  scaleCtx.imageSmoothingEnabled = false;
  scaleCtx.fillStyle = '#4a6c42';
  scaleCtx.fillRect(0, 0, scaleCv.width, scaleCv.height);
  scaleCtx.fillStyle = '#8b847e';
  scaleCtx.fillRect(36, 48, scaleCv.width - 72, scaleCv.height - 86);
  scaleCtx.strokeStyle = '#d8ae52';
  scaleCtx.lineWidth = 3;
  scaleCtx.strokeRect(36, 48, scaleCv.width - 72, scaleCv.height - 86);

  const S = 3; // Exact 3x nearest-neighbor for BOTH 24px heroes and 96px bosses!
  // Normal boss at x=255, y=260
  const nImg = getImg(DATA.normal.idle.front_right[scaleFrame]);
  const hImg = getImg(DATA.hard.idle.front_left[scaleFrame]);
  scaleCtx.fillStyle = 'rgba(26,20,34,0.34)';
  scaleCtx.beginPath(); scaleCtx.ellipse(255, 258, 62, 16, 0, 0, Math.PI * 2); scaleCtx.fill();
  scaleCtx.beginPath(); scaleCtx.ellipse(545, 258, 78, 18, 0, 0, Math.PI * 2); scaleCtx.fill();
  if (nImg.complete) scaleCtx.drawImage(nImg, 255 - 48 * S, 258 - 84 * S, 96 * S, 96 * S);
  if (hImg.complete) scaleCtx.drawImage(hImg, 545 - 48 * S, 258 - 84 * S, 96 * S, 96 * S);

  // 4 Sephiria heroes at exact same 3x pixel scale (24*3 = 72px!)
  const hpos = [[100, 266], [156, 286], [392, 278], [696, 268]];
  DATA.heroes.forEach((h, i) => {{
    const [hx, hy] = hpos[i];
    scaleCtx.fillStyle = 'rgba(26,20,34,0.35)';
    scaleCtx.beginPath(); scaleCtx.ellipse(hx, hy, 16, 5, 0, 0, Math.PI * 2); scaleCtx.fill();
    const hi = getImg(h.frames[(scaleFrame + i) % 4]);
    if (hi.complete) scaleCtx.drawImage(hi, hx - 12 * S, hy - 21 * S, 24 * S, 24 * S);
  }});

  scaleCtx.fillStyle = '#f6e8c8';
  scaleCtx.font = 'bold 12px Malgun Gothic, sans-serif';
  scaleCtx.fillText('노멀 · 마을 수호 석상 (96×96)', 176, 304);
  scaleCtx.fillText('하드 · 거대 가고일 (96×96)', 468, 304);

  requestAnimationFrame(tick);
}}

rebuildUI();
requestAnimationFrame(tick);
</script>
</body>
</html>
"""
    for fname in ("stage1-guardian-boss.html", "index.html"):
        (OUT_ROOT / fname).write_text(html, encoding="utf-8")
    print("Saved interactive HTML viewer:", OUT_ROOT / "stage1-guardian-boss.html")


def main():
    OUT_ROOT.mkdir(parents=True, exist_ok=True)
    parts = export_parts()

    norm = export_form(
        "normal",
        "01_normal",
        {
            "ko": "마을 수호 석상 (노멀)",
            "en": "Village Guardian Statue (Normal)",
            "subtitle": "마을 광장 · 돌봉 & 마을 문장 방패",
            "sockets": {
                "front_right": {"club": {"x": 32, "y": 66, "layer": "front"}, "shield": {"x": 69, "y": 64, "layer": "front"}},
                "front_left":  {"club": {"x": 64, "y": 66, "layer": "front"}, "shield": {"x": 27, "y": 64, "layer": "front"}},
                "back_left":   {"club": {"x": 64, "y": 66, "layer": "front"}, "shield": {"x": 22, "y": 65, "layer": "back"}},
                "back_right":  {"club": {"x": 32, "y": 66, "layer": "front"}, "shield": {"x": 74, "y": 65, "layer": "back"}},
            },
        },
    )
    hard = export_form(
        "hard",
        "02_hard_gargoyle",
        {
            "ko": "마을 수호 석상 · 하드 (거대 가고일)",
            "en": "Village Guardian Statue (Hard Gargoyle)",
            "subtitle": "40% HP 변신 · 상체 태엽 코어 & 가고일 석상 날개",
            "sockets": {
                "front_right": {"wing_left": {"x": 38, "y": 42, "layer": "back"},  "wing_right": {"x": 54, "y": 43, "layer": "back"}},
                "front_left":  {"wing_left": {"x": 42, "y": 43, "layer": "back"},  "wing_right": {"x": 58, "y": 42, "layer": "back"}},
                "back_left":   {"wing_left": {"x": 40, "y": 42, "layer": "front"}, "wing_right": {"x": 56, "y": 43, "layer": "front"}},
                "back_right":  {"wing_left": {"x": 40, "y": 42, "layer": "front"}, "wing_right": {"x": 56, "y": 43, "layer": "front"}},
            },
        },
    )

    heroes = load_reference_heroes()
    build_master_4dir_sheet(norm, hard, parts)
    build_patterns_overview_sheet(norm, hard)
    build_village_square_diorama(norm, hard, heroes)
    build_html_viewer(norm, hard, parts, heroes)

    # Top-level boss manifest
    boss_manifest = {
        "project": "ASTELLA",
        "style": "Sephiria-Tiny Pixel Art (1:1 density parity with Playable12-Sephiria-Tiny 24x24)",
        "stage": 1,
        "bossKo": "마을 수호 석상",
        "bossEn": "Village Guardian Statue",
        "conceptReferences": [
            "origin/godking5070/보스-컨셉아트-2:ConceptArt/BossOverview/originals/p1-s1-normal.png",
            "origin/godking5070/보스-컨셉아트-2:ConceptArt/BossOverview/originals/p1-s1-hard.png",
        ],
        "forms": [norm["manifest"], hard["manifest"]],
        "parts": [
            "Parts/stage1_normal_club_40px.png",
            "Parts/stage1_normal_shield_front_40px.png",
            "Parts/stage1_normal_shield_back_40px.png",
            "Parts/stage1_hard_wing_right_52x56.png",
            "Parts/stage1_hard_wing_left_52x56.png",
        ],
        "previews": [
            "Preview-Stage1-All4Dir-Sheet.png",
            "Preview-Stage1-Patterns-Sheet.png",
            "Preview-Stage1-Boss-vs-Party-Diorama.gif",
            "Preview-Stage1-Boss-vs-Party-Diorama.png",
        ],
        "viewer": "stage1-guardian-boss.html",
    }
    (OUT_ROOT / "boss_manifest.json").write_text(json.dumps(boss_manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    print("DONE! Stage 1 Boss Sephiria resource package built at:", OUT_ROOT)


if __name__ == "__main__":
    main()
