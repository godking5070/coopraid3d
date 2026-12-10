"""
Master Production Builder for ALL Astella Part 1 Bosses (Stages 2, 3, 4, 5, and 6 Alpha+Omega — Normal & Hard)
in 100% style & scale parity with Approved Stage 1 Proposal 4-C:
  - Playable Sephiria Heroes : 24x24 (~18px tall)
  - Normal Forms             : 96x96 native (~60-64px tall, ~3.4x player height), foot pivot (48, 86)
  - Enlarged Hard Forms      : 128x128 native (~86-94px tall x ~116px span, ~4.9x player height / 1.44x Normal!), foot pivot (64, 118)
  - Each boss unit exports:
      * Native-{96,128}px/ (FR, FL, BL, BR + 4Dir Sheet)
      * Idle-4F/           (Frames + 4Dir Sheet + 2x GIF @ 5fps)
      * Walk-4F/           (Frames + 4Dir Sheet + 2x GIF @ 6fps)
      * manifest.json
  - Master Previews & Unified Mobile+PC HTML Gallery covering ALL 6 STAGES (Stage 1 4-C + Stages 2~6):
      * Boss-Production/Part1-AllBosses-Sephiria/Preview-Part1-All6Stages-MasterSheet.png
      * Boss-Production/Part1-AllBosses-Sephiria/Preview-Part1-All6Stages-Diorama.png & .gif
      * Boss-Production/Part1-AllBosses-Sephiria/Preview-Part1-All6Stages-Mobile.png
      * <repo_root>/보스_리소스_통합갤러리.html (All 6 Stages + Stage 1 Proposals + Stage 1 12 Patterns + 1:1 Scale Stage + Concept Refs!)
      * Boss-Production/index.html & Boss-Production/Part1-AllBosses-Sephiria/index.html
"""
from __future__ import annotations

import base64
import io
import json
import sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw

REPO_ROOT = Path(__file__).resolve().parents[3]
S1_TOOLS = REPO_ROOT / "Boss-Production" / "Stage1-Guardian-Sephiria" / "tools"
sys.path.insert(0, str(S1_TOOLS))

import build_stage1_5proposals as p5
import build_stage1_official_p4 as p4
import build_stage1_official_4c as p4c
import build_boss_unified_gallery as ugal
import stage1_sprites as sp

PART1_ROOT = REPO_ROOT / "Boss-Production" / "Part1-AllBosses-Sephiria"
RAW_DIR = PART1_ROOT / "Raw"
S1_ROOT = REPO_ROOT / "Boss-Production" / "Stage1-Guardian-Sephiria"
CONCEPT_REF_DIR = Path(r"C:\Users\godki\.gemini\antigravity-cli\brain\0c8a3478-426a-4c3e-8d70-fe7b7a8ba5f8\scratch\boss-ref")

NORM_SZ, NORM_FX, NORM_FY = 96, 48, 86
HARD_SZ, HARD_FX, HARD_FY = 128, 64, 118
IDLE_FPS = 5.0
WALK_FPS = 6.0

NEW_BOSSES = [
    {
        "stage": 2, "folder": "Stage2-FloraGear", "slug": "s2_flora",
        "ko": "플로라 기어", "en": "Flora Gear", "arena": "기억의 유리 온실",
        "normalDesc": "꽃 유리보존함 · 청록 모자 · 거대 원예 가위를 든 태엽 인형 온실지기",
        "hardDesc": "4족 보행 · 황금 실패 리본 · 포획용 거대 쌍날 가위로 변형한 포식형 온실지기",
        "normH": 62, "normMaxW": 90, "hardH": 88, "hardMaxW": 118,
    },
    {
        "stage": 3, "folder": "Stage3-Campanella", "slug": "s3_campanella",
        "ko": "캄파넬라", "en": "Campanella", "arena": "침묵의 종루",
        "normalDesc": "별 나침반 망토 · 황금 종추 · 여섯 거미다리로 걷는 침묵의 종루 자동인형",
        "hardDesc": "찢긴 망토 · 송곳니 턱 앞다리 · 거대 별 종추로 포식하는 육중한 종루 거신",
        "normH": 62, "normMaxW": 90, "hardH": 88, "hardMaxW": 118,
    },
    {
        "stage": 4, "folder": "Stage4-Marionette", "slug": "s4_marionette",
        "ko": "기억의 인형사 마리오네트", "en": "Marionette", "arena": "버려진 오페라 극장",
        "normalDesc": "웃음·울음 분할 가면 · 4개의 팔과 황금 조종십자·실로 무대를 지배하는 인형사",
        "hardDesc": "벌어진 가면 속 보라 시계눈 · 열린 황금 태엽 흉곽 · 거대 갈퀴 4손의 대역인형",
        "normH": 64, "normMaxW": 90, "hardH": 90, "hardMaxW": 118,
    },
    {
        "stage": 5, "folder": "Stage5-Justitia", "slug": "s5_justitia",
        "ko": "유스티티아", "en": "Justitia", "arena": "성채 재판소",
        "normalDesc": "안대 · 등 뒤 날개 천칭 가로대 · 수직 대검을 짚은 고결한 재판소 기사",
        "hardDesc": "야성 갈기 · 독립 대형 석상 날개 · 오른손 대각 대검 + 왼손 천칭의 각성 심판자",
        "normH": 64, "normMaxW": 90, "hardH": 90, "hardMaxW": 118,
    },
    {
        "stage": 6, "folder": "Stage6-JanusAlpha", "slug": "s6_alpha",
        "ko": "야누스 · 알파 (방패)", "en": "Janus Alpha", "arena": "시계탑 정문",
        "normalDesc": "푸른 바이저 · 시계 문장 흉갑 · 거대 육각 타워 방패를 든 시계탑 중장 수문장",
        "hardDesc": "열린 보라 바이저 · 노출된 황금 코일 흉부 · 3단 균열 성문 대방패의 각성 거신",
        "normH": 63, "normMaxW": 90, "hardH": 88, "hardMaxW": 116,
    },
    {
        "stage": 6, "folder": "Stage6-JanusOmega", "slug": "s6_omega",
        "ko": "야누스 · 오메가 (창)", "en": "Janus Omega", "arena": "시계탑 정문",
        "normalDesc": "푸른 바이저 · 비대칭 남보라 망토 · 열쇠날 장창을 휘두르는 기동 창기사",
        "hardDesc": "보라 분할 바이저 · 황금 코일 코어 · 쌍날 초승달 할버드를 든 각성 돌격수",
        "normH": 63, "normMaxW": 90, "hardH": 88, "hardMaxW": 118,
    },
]


def export_boss_form(boss_dir: Path, form_key: str, prefix: str, canvas_size: int, fx: int, fy: int, target_h: int, max_w: int, fr_raw: Path, br_raw: Path, meta: dict) -> dict:
    sub_dir = boss_dir / ("01_normal" if form_key == "normal" else "02_hard")
    nat_dir = sub_dir / f"Native-{canvas_size}px"
    idle_dir = sub_dir / "Idle-4F"
    idle_fdir = idle_dir / f"Frames-{canvas_size}px"
    walk_dir = sub_dir / "Walk-4F"
    walk_fdir = walk_dir / f"Frames-{canvas_size}px"
    for d in (nat_dir, idle_fdir, walk_fdir):
        d.mkdir(parents=True, exist_ok=True)

    is_hard = (form_key == "hard")
    max_col = 34 if is_hard else 30
    fr_im = p4c.extract_clean_sprite_any(fr_raw, canvas_size, fx, fy, target_h=target_h, max_w=max_w, max_colors=max_col)
    br_im = p4c.extract_clean_sprite_any(br_raw, canvas_size, fx, fy, target_h=target_h, max_w=max_w, max_colors=max_col)

    base_4dir = {
        "front_right": fr_im,
        "front_left":  fr_im.transpose(Image.Transpose.FLIP_LEFT_RIGHT),
        "back_left":   br_im.transpose(Image.Transpose.FLIP_LEFT_RIGHT),
        "back_right":  br_im,
    }
    idle_4dir: dict[str, list[Image.Image]] = {}
    walk_4dir: dict[str, list[Image.Image]] = {}
    for dk, _, _ in sp.DIRS:
        base_4dir[dk].save(nat_dir / f"{prefix}_{form_key}_{dk}.png")
        ifs = [p4c.make_idle_frame_sized(base_4dir[dk], fi, is_hard=is_hard, foot_y=fy) for fi in range(4)]
        wfs = [p4c.make_walk_frame_sized(base_4dir[dk], fi, is_hard=is_hard, foot_x=fx, foot_y=fy) for fi in range(4)]
        idle_4dir[dk] = ifs
        walk_4dir[dk] = wfs
        for fi, im in enumerate(ifs):
            im.save(idle_fdir / f"{prefix}_{form_key}_idle_{dk}_f0{fi}.png")
        for fi, im in enumerate(wfs):
            im.save(walk_fdir / f"{prefix}_{form_key}_walk_{dk}_f0{fi}.png")

    sheet = Image.new("RGBA", (canvas_size * 4, canvas_size), (0, 0, 0, 0))
    for i, (dk, _, _) in enumerate(sp.DIRS):
        sheet.paste(base_4dir[dk], (i * canvas_size, 0))
    sheet.save(nat_dir / f"{prefix}_{form_key}_4Dir_Sheet.png")

    p4.save_4dir_sheet(idle_4dir, idle_dir / f"{prefix}_{form_key}_Idle_4F_Sheet.png")
    p4.save_gif(idle_4dir["front_right"], idle_dir / f"{prefix}_{form_key}_Idle_2x.gif", IDLE_FPS, scale=2)
    p4.save_4dir_sheet(walk_4dir, walk_dir / f"{prefix}_{form_key}_Walk_4F_Sheet.png")
    p4.save_gif(walk_4dir["front_right"], walk_dir / f"{prefix}_{form_key}_Walk_2x.gif", WALK_FPS, scale=2)

    colors = p5.count_colors(fr_im)
    man = {
        "stage": meta["stage"], "slug": meta["slug"], "form": form_key,
        "ko": meta["ko"], "en": meta["en"], "arena": meta["arena"],
        "desc": meta["normalDesc"] if not is_hard else meta["hardDesc"],
        "nativeSize": canvas_size, "spriteHeightPx": target_h,
        "footPivot": {"x": fx, "y": fy, "unityPivot": [0.5, round((canvas_size - fy) / canvas_size, 4)]},
        "directions": [dk for dk, _, _ in sp.DIRS],
        "paletteColors": colors, "idleFps": IDLE_FPS, "walkFps": WALK_FPS,
    }
    (sub_dir / "manifest.json").write_text(json.dumps(man, ensure_ascii=False, indent=2), encoding="utf-8")
    return {"manifest": man, "base": base_4dir, "idle": idle_4dir, "walk": walk_4dir}


def load_stage1_record() -> dict:
    """Load finalized Stage 1 4-C (Normal 96px + Enlarged Hard 128px) in identical record structure."""
    def load_form(fdir: Path, prefix: str, sz: int, fy: int, hpx: int, desc: str):
        base = {dk: Image.open(fdir / f"Native-{sz}px" / f"{prefix}_{dk}.png").convert("RGBA") for dk, _, _ in sp.DIRS}
        idle = {dk: [Image.open(fdir / "Idle-4F" / f"Frames-{sz}px" / f"{prefix}_idle_{dk}_f0{i}.png").convert("RGBA") for i in range(4)] for dk, _, _ in sp.DIRS}
        walk = {dk: [Image.open(fdir / "Walk-4F" / f"Frames-{sz}px" / f"{prefix}_walk_{dk}_f0{i}.png").convert("RGBA") for i in range(4)] for dk, _, _ in sp.DIRS}
        return {
            "manifest": {"nativeSize": sz, "spriteHeightPx": hpx, "footPivot": {"x": sz // 2, "y": fy}, "paletteColors": p5.count_colors(base["front_right"]), "desc": desc},
            "base": base, "idle": idle, "walk": walk,
        }
    return {
        "stage": 1, "folder": "Stage1-Guardian-Sephiria", "slug": "s1_guardian",
        "ko": "마을 수호 석상", "en": "Village Guardian", "arena": "마을 광장",
        "normalDesc": "시안 4-C 확정 · 돌봉과 마을 성문 대방패를 든 백자 수호 석상",
        "hardDesc": "시안 4-C 대형화 · 태엽 코어와 쌍날개 낫을 펼친 거대 가고일 타이탄",
        "normal": load_form(S1_ROOT / "01_normal", "01_normal", 96, 86, 61, "시안 4-C 확정 · 돌봉과 마을 성문 대방패를 든 백자 수호 석상"),
        "hard":   load_form(S1_ROOT / "02_hard_gargoyle", "02_hard_gargoyle", 128, 118, 88, "시안 4-C 대형화 · 태엽 코어와 쌍날개 낫을 펼친 거대 가고일 타이탄"),
    }


def build_all6_master_sheet(all_bosses: list[dict]):
    """Build grand Part 1 All-Bosses (7 boss units across Stages 1~6) 4-Dir Master Sheet (FR+BR for Normal & Hard)."""
    f_title = p5.load_font(23, bold=True)
    f_sub   = p5.load_font(13, bold=False)
    f_name  = p5.load_font(16, bold=True)
    f_sm    = p5.load_font(11, bold=False)

    W = 1360
    row_h = 216
    H = 88 + len(all_bosses) * (row_h + 10) + 18
    img = Image.new("RGBA", (W, H), (18, 22, 28, 255))
    draw = ImageDraw.Draw(img)

    draw.text((22, 16), "ASTELLA · 1부 전체 보스 도트 마스터 시트 (1~6스테이지 7개체 · 노멀 96px + 대형 하드 128px)", fill=(246, 214, 128, 255), font=f_title)
    draw.text((22, 48), "전 보스 시안 4-C 화풍 통일 · 대각 4방향 (FR/FL/BL/BR) + Idle 4F + Walk 4F 완비 · 노멀/하드 동일 1.4× 비율 비교", fill=(168, 202, 182, 255), font=f_sub)

    for idx, b in enumerate(all_bosses):
        y0 = 86 + idx * (row_h + 10)
        draw.rounded_rectangle([20, y0, W - 20, y0 + row_h], radius=12, fill=(28, 34, 42, 255), outline=(78, 94, 114, 255))
        draw.rounded_rectangle([34, y0 + 16, 108, y0 + 40], radius=6, fill=(242, 198, 92, 255))
        draw.text((43, y0 + 18), f"STAGE {b['stage']}", fill=(20, 18, 28, 255), font=f_sm)
        draw.text((34, y0 + 48), b["ko"], fill=(248, 244, 236, 255), font=f_name)
        draw.text((34, y0 + 72), f"{b['en']} · {b['arena']}", fill=(164, 204, 180, 255), font=f_sm)
        nm, hm = b["normal"]["manifest"], b["hard"]["manifest"]
        draw.text((34, y0 + 96), f"노멀: 96×96 (~{nm['spriteHeightPx']}px · {nm['paletteColors']}색)\n하드: 128×128 (~{hm['spriteHeightPx']}px · {hm['paletteColors']}색)", fill=(192, 206, 220, 255), font=f_sm)

        tiles = [
            ("노멀 정면 (FR)", b["normal"]["base"]["front_right"], 96, 86, (84, 70, 54, 255), (124, 104, 78, 255), 144),
            ("노멀 후면 (BR)", b["normal"]["base"]["back_right"],  96, 86, (84, 70, 54, 255), (124, 104, 78, 255), 144),
            ("대형 하드 정면 (FR)", b["hard"]["base"]["front_right"], 128, 118, (60, 52, 74, 255), (116, 98, 144, 255), 192),
            ("대형 하드 후면 (BR)", b["hard"]["base"]["back_right"],  128, 118, (60, 52, 74, 255), (116, 98, 144, 255), 192),
        ]
        x_cur = 290
        for lbl, sp_im, sz, fy, bgc, bdc, draw_sz in tiles:
            tw = 210 if sz == 96 else 284
            th = row_h - 20
            sy = y0 + 10
            draw.rounded_rectangle([x_cur, sy, x_cur + tw, sy + th], radius=8, fill=bgc, outline=bdc)
            draw.text((x_cur + 8, sy + 5), lbl, fill=(244, 232, 206, 255), font=f_sm)
            draw.ellipse([x_cur + tw // 2 - int(draw_sz * 0.28), sy + th - 26, x_cur + tw // 2 + int(draw_sz * 0.28), sy + th - 12], fill=(42, 36, 48, 185))
            sc = sp_im.resize((draw_sz, draw_sz), Image.Resampling.NEAREST)
            ox = x_cur + (tw - draw_sz) // 2
            oy = sy + th - 18 - int(draw_sz * (fy / sz))
            img.alpha_composite(sc, (ox, oy))
            x_cur += tw + 12

    out_p = PART1_ROOT / "Preview-Part1-All6Stages-MasterSheet.png"
    img.convert("RGB").save(out_p)
    print("Saved Part 1 All-Bosses Master Sheet:", out_p)


def build_all6_parade_diorama(all_bosses: list[dict], heroes: list[tuple[str, str, list[Image.Image]]]):
    """Build grand 1:1 pixel-scale Parade Diorama GIF & PNG showing ALL 7 Part 1 Hard Bosses + Normal Bosses + 4 Sephiria Heroes!"""
    sw, sh = 460, 224
    bg = np.zeros((sh, sw, 4), dtype=np.uint8)
    GRASS_D = (74, 108, 66, 255)
    GRASS_M = (94, 132, 78, 255)
    PAVE_L  = (156, 150, 146, 255)
    PAVE_M  = (134, 128, 126, 255)
    PAVE_O  = (88, 82, 88, 255)
    bg[:, :] = GRASS_D
    rng = np.random.default_rng(601)
    for _ in range(420):
        bg[int(rng.integers(0, sh)), int(rng.integers(0, sw))] = GRASS_M
    for y in range(14, sh - 14):
        for x in range(12, sw - 12):
            tx = (x + (6 if (y // 8) % 2 else 0)) % 12
            ty = y % 8
            bg[y, x] = PAVE_O if (tx == 0 or ty == 0) else (PAVE_L if tx <= 2 else PAVE_M)

    # Row 1 (upper plaza, y=104): All 7 Normal Bosses (96x96) spaced evenly!
    # Row 2 (lower plaza, y=198): Selected 4 Giant Hard Bosses + 4 tiny 24x24 Sephiria heroes in front!
    gif_frames = []
    for fi in range(4):
        frame = Image.fromarray(bg.copy(), "RGBA")
        draw = ImageDraw.Draw(frame)

        # Back row: 7 Normal Bosses (96x96) at y=98
        for i, b in enumerate(all_bosses):
            bx = 44 + i * 62
            by = 96
            draw.ellipse([bx - 18, by - 4, bx + 18, by + 4], fill=(56, 52, 60, 175))
            dk = "front_right" if i < 4 else "front_left"
            frame.alpha_composite(b["normal"]["idle"][dk][fi], (bx - NORM_FX, by - NORM_FY))

        # Front row: S1 Hard, S2 Hard, S3 Hard, S4 Hard, S5 Hard (or alternating — let's show S1, S2, S4, S5 Hard at 1:1 giant 128px!)
        # Actually we can fit 4 giant 128px Hard bosses at x = 68, 178, 286, 394 with ZERO crowding!
        hard_show = [all_bosses[0], all_bosses[1], all_bosses[2], all_bosses[4]]  # S1, S2, S3, S5 Hard
        for i, b in enumerate(hard_show):
            bx = 68 + i * 108
            by = 196
            draw.ellipse([bx - 30, by - 6, bx + 30, by + 5], fill=(52, 48, 58, 185))
            dk = "front_right" if i < 2 else "front_left"
            frame.alpha_composite(b["hard"]["idle"][dk][fi], (bx - HARD_FX, by - HARD_FY))

        # Tiny 24x24 Sephiria heroes standing along front edge for jaw-dropping 1:1 scale contrast!
        for i, (_slug, _dk, hframes) in enumerate(heroes[:4]):
            hx = 26 + i * 136 if i < 3 else 434
            hy = 204
            draw.ellipse([hx - 5, hy - 1, hx + 5, hy + 2], fill=(52, 48, 58, 190))
            frame.alpha_composite(hframes[(fi + i) % 4], (hx - 12, hy - 21))

        gif_frames.append(frame.resize((sw * 2, sh * 2), Image.Resampling.NEAREST).convert("P", palette=Image.Palette.ADAPTIVE, colors=128))

    out_gif = PART1_ROOT / "Preview-Part1-All6Stages-Diorama.gif"
    gif_frames[0].save(out_gif, save_all=True, append_images=gif_frames[1:], duration=int(round(1000.0 / IDLE_FPS)), loop=0, optimize=True)
    out_png = PART1_ROOT / "Preview-Part1-All6Stages-Diorama.png"
    gif_frames[0].convert("RGB").save(out_png)
    print("Saved Part 1 All-Stages Parade Diorama:", out_gif)


def build_all6_mobile_png(all_bosses: list[dict]):
    """Build vertical mobile-friendly summary PNG showing ALL 7 Part 1 Bosses (Normal 96px vs Hard 128px at true relative scale!)."""
    f_title = p5.load_font(21, bold=True)
    f_sub   = p5.load_font(12, bold=False)
    f_name  = p5.load_font(15, bold=True)
    f_sm    = p5.load_font(11, bold=False)

    W = 760
    card_h = 248
    H = 90 + len(all_bosses) * (card_h + 10) + 16
    img = Image.new("RGBA", (W, H), (18, 22, 26, 255))
    draw = ImageDraw.Draw(img)

    draw.text((18, 16), "ASTELLA · 1부 전체 보스 한눈에 보기 (1~6스테이지 · 모바일 최적화)", fill=(246, 214, 128, 255), font=f_title)
    draw.text((18, 46), "전 보스 시안 4-C 화풍 통일 · 좌: 노멀(96px) / 우: 대형 하드(128px) 동일 1.5× 비율 비교", fill=(168, 202, 180, 255), font=f_sub)

    for idx, b in enumerate(all_bosses):
        y0 = 82 + idx * (card_h + 10)
        draw.rounded_rectangle([16, y0, W - 16, y0 + card_h], radius=12, fill=(28, 34, 42, 255), outline=(80, 98, 118, 255))
        draw.rounded_rectangle([28, y0 + 12, 98, y0 + 34], radius=6, fill=(242, 198, 92, 255))
        draw.text((36, y0 + 14), f"STAGE {b['stage']}", fill=(20, 18, 28, 255), font=f_sm)
        draw.text((106, y0 + 12), f"{b['ko']} ({b['arena']})", fill=(248, 244, 236, 255), font=f_name)
        nm, hm = b["normal"]["manifest"], b["hard"]["manifest"]
        draw.text((28, y0 + 40), f"노멀 96px (~{nm['spriteHeightPx']}px · {nm['paletteColors']}색)  /  대형 하드 128px (~{hm['spriteHeightPx']}px · {hm['paletteColors']}색)", fill=(168, 198, 214, 255), font=f_sm)

        # True 1.5x pixel parity (96*1.5=144, 128*1.5=192)
        nim = b["normal"]["base"]["front_right"].resize((144, 144), Image.Resampling.NEAREST)
        him = b["hard"]["base"]["front_right"].resize((192, 192), Image.Resampling.NEAREST)

        nx, ny = 28, y0 + 62
        draw.rounded_rectangle([nx, ny, nx + 342, ny + 174], radius=8, fill=(84, 70, 54, 255), outline=(124, 104, 78, 255))
        draw.text((nx + 10, ny + 6), f"노멀 · 96×96 (~{nm['spriteHeightPx']}px)", fill=(244, 228, 194, 255), font=f_sm)
        draw.ellipse([nx + 116, ny + 148, nx + 226, ny + 164], fill=(56, 44, 34, 185))
        img.alpha_composite(nim, (nx + (342 - 144) // 2, ny + 158 - int(144 * (86 / 96))))

        hx, hy = 388, y0 + 62
        draw.rounded_rectangle([hx, hy, hx + 342, hy + 174], radius=8, fill=(62, 54, 74, 255), outline=(112, 96, 138, 255))
        draw.text((hx + 10, hy + 6), f"대형 하드 · 128×128 (~{hm['spriteHeightPx']}px)", fill=(232, 212, 252, 255), font=f_sm)
        draw.ellipse([hx + 94, hy + 148, hx + 248, hy + 164], fill=(40, 34, 52, 185))
        img.alpha_composite(him, (hx + (342 - 192) // 2, hy + 160 - int(192 * (118 / 128))))

    out_p = PART1_ROOT / "Preview-Part1-All6Stages-Mobile.png"
    img.convert("RGB").save(out_p, optimize=True)
    print("Saved Part 1 All-Stages Mobile PNG:", out_p)


def load_modular_parts_payload() -> dict:
    """Pack Stage 1 Normal (Body+Weapon+Shield), Stage 1 Hard (Body+Wings), and Stage 2 Flora Hard (Body+Scissors)."""
    def load_seq(base_dir: Path, sz: int, prefix: str, anim_key: str, n: int) -> dict:
        fdir = base_dir / f"Frames-{sz}px"
        return {
            "fr": [p5.png_b64(Image.open(fdir / f"{prefix}_{anim_key}_front_right_f0{i}.png").convert("RGBA")) for i in range(n)],
            "br": [p5.png_b64(Image.open(fdir / f"{prefix}_{anim_key}_back_right_f0{i}.png").convert("RGBA")) for i in range(n)],
        }

    out = {}
    # 1) Stage 1 Normal (3 layers: Body + Weapon + Shield)
    s1n = S1_ROOT / "01_normal" / "Parts"
    if (s1n / "01_body" / "Idle-4F").exists():
        out["s1_norm"] = {
            "title": "Stage 1 마을 수호 석상 (노멀 96×96) · 몸통 / 무기(돌봉) / 방패(대방패)",
            "meta": "96×96 동일 피벗 (48, 86) · FR(방패 앞) / BR(방패 뒤) 자동 Sorting Order",
            "size": 96, "fy": 86, "hasThird": True,
            "layerNames": ["01. 몸통 (Body)", "02. 무기 (돌봉)", "03. 방패 (대방패)"],
            "body": {
                "idle":   load_seq(s1n / "01_body" / "Idle-4F", 96, "01_normal_body", "idle", 4),
                "walk":   load_seq(s1n / "01_body" / "Walk-4F", 96, "01_normal_body", "walk", 4),
                "attack": load_seq(s1n / "01_body" / "Attack-Brace-6F", 96, "01_normal_body", "brace", 6),
            },
            "partA": {
                "idle":   load_seq(s1n / "02_weapon" / "Idle-4F", 96, "01_normal_weapon", "idle", 4),
                "walk":   load_seq(s1n / "02_weapon" / "Walk-4F", 96, "01_normal_weapon", "walk", 4),
                "attack": load_seq(s1n / "02_weapon" / "Attack-Slam-6F", 96, "01_normal_weapon", "slam", 6),
            },
            "partB": {
                "idle":   load_seq(s1n / "03_shield" / "Idle-4F", 96, "01_normal_shield", "idle", 4),
                "walk":   load_seq(s1n / "03_shield" / "Walk-4F", 96, "01_normal_shield", "walk", 4),
                "attack": load_seq(s1n / "03_shield" / "Guard-Bash-6F", 96, "01_normal_shield", "bash", 6),
            },
        }
    # 2) Stage 1 Hard (2 layers: Body + Twin Wing-Scythes)
    s1h = S1_ROOT / "02_hard_gargoyle" / "Parts"
    if (s1h / "01_body" / "Idle-4F").exists():
        out["s1_hard"] = {
            "title": "Stage 1 대형 하드 가고일 (128×128) · 몸통 / 쌍날개 낫",
            "meta": "128×128 동일 피벗 (64, 118) · 쌍날개 낫 독립 펄럭임/휩쓸기",
            "size": 128, "fy": 118, "hasThird": False,
            "layerNames": ["01. 몸통 (Body)", "02. 쌍날개 낫 (Wings)", ""],
            "body": {
                "idle":   load_seq(s1h / "01_body" / "Idle-4F", 128, "02_hard_body", "idle", 4),
                "walk":   load_seq(s1h / "01_body" / "Walk-4F", 128, "02_hard_body", "walk", 4),
                "attack": load_seq(s1h / "01_body" / "Attack-Lunge-6F", 128, "02_hard_body", "lunge", 6),
            },
            "partA": {
                "idle":   load_seq(s1h / "02_wings_weapon" / "Idle-4F", 128, "02_hard_wings", "idle", 4),
                "walk":   load_seq(s1h / "02_wings_weapon" / "Walk-4F", 128, "02_hard_wings", "walk", 4),
                "attack": load_seq(s1h / "02_wings_weapon" / "Attack-Sweep-6F", 128, "02_hard_wings", "sweep", 6),
            },
        }
    # 3) Stage 2 Flora Hard (2 layers: Body + Scissors)
    s2h = REPO_ROOT / "Boss-Production" / "Stage2-FloraGear-Sephiria" / "02_hard" / "Parts"
    if (s2h / "01_body" / "Idle-4F").exists():
        out["s2_flora_hard"] = {
            "title": "Stage 2 플로라 기어 하드 (128×128) · 몸통(4족) / 거대 가위",
            "meta": "128×128 동일 피벗 (64, 118) · 몸통 4족 보행 + 가위 독립 절단",
            "size": 128, "fy": 118, "hasThird": False,
            "layerNames": ["01. 몸통 (Body)", "02. 거대 가위 (Scissors)", ""],
            "body": {
                "idle":   load_seq(s2h / "01_body" / "Idle-4F", 128, "s2_flora_hard_body", "idle", 4),
                "walk":   load_seq(s2h / "01_body" / "Walk-4F", 128, "s2_flora_hard_body", "walk", 4),
                "attack": load_seq(s2h / "01_body" / "Attack-Lunge-6F", 128, "s2_flora_hard_body", "lunge", 6),
            },
            "partA": {
                "idle":   load_seq(s2h / "02_scissors" / "Idle-4F", 128, "s2_flora_hard_scissors", "idle", 4),
                "walk":   load_seq(s2h / "02_scissors" / "Walk-4F", 128, "s2_flora_hard_scissors", "walk", 4),
                "attack": load_seq(s2h / "02_scissors" / "Attack-Snip-6F", 128, "s2_flora_hard_scissors", "snip", 6),
            },
        }
    return out


def build_all6_unified_html(all_bosses: list[dict], heroes: list[tuple[str, str, list[Image.Image]]]):
    """
    Build THE Ultimate Standalone Mobile+PC All-Part-1-Bosses HTML Gallery (`보스_리소스_통합갤러리.html`):
      - Tab 1 [🏆 1부 전체 보스 한눈에 (1~6스테이지 7개체)]: Side-by-side Normal(96px) & Giant Hard(128px), AoE, Flip, Swipe Lightbox!
      - Tab 2 [🎬 4방향 & Idle/Walk 라이브]: Select ANY of the 7 Part 1 bosses -> Normal/Hard, FR/FL/BL/BR, Idle 4F / Walk 4F live!
      - Tab 3 [⚔️ 1:1 플레이어 스케일]: Compare 24x24 Sephiria heroes vs ANY of the 7 Part 1 bosses (Normal 96px + Giant Hard 128px)!
      - Tab 4 [🎨 1~6스테이지 공식 원화 기준]: Inline compact concept art reference gallery for all 6 stages!
    """
    def pack_boss(b: dict):
        def pack_f(fd: dict):
            m = fd["manifest"]
            return {
                "size": m["nativeSize"], "fy": m["footPivot"]["y"],
                "h": m["spriteHeightPx"], "colors": m["paletteColors"], "desc": m["desc"],
                "base": {dk: p5.png_b64(fd["base"][dk]) for dk, _, _ in sp.DIRS},
                # Pack FR & BR idle/walk (FL & BL mirror in canvas -> keeps 100% lossless quality while half the file size for mobile!)
                "idle_fr": [p5.png_b64(im) for im in fd["idle"]["front_right"]],
                "idle_br": [p5.png_b64(im) for im in fd["idle"]["back_right"]],
                "walk_fr": [p5.png_b64(im) for im in fd["walk"]["front_right"]],
                "walk_br": [p5.png_b64(im) for im in fd["walk"]["back_right"]],
            }
        return {
            "stage": b["stage"], "slug": b["slug"], "ko": b["ko"], "en": b["en"], "arena": b["arena"],
            "normal": pack_f(b["normal"]), "hard": pack_f(b["hard"]),
        }

    refs = []
    stage_titles = {
        1: "1스테이지 · 마을 수호 석상", 2: "2스테이지 · 플로라 기어", 3: "3스테이지 · 캄파넬라",
        4: "4스테이지 · 마리오네트", 5: "5스테이지 · 유스티티아", 6: "6스테이지 · 야누스 알파 & 오메가",
    }
    for st in range(1, 7):
        np_ref = CONCEPT_REF_DIR / f"p1-s{st}-normal.png"
        hp_ref = CONCEPT_REF_DIR / f"p1-s{st}-hard.png"
        if np_ref.exists() and hp_ref.exists():
            refs.append({
                "stage": st, "title": stage_titles[st],
                "normal": ugal.jpg_b64_resized(np_ref, max_w=760, quality=76),
                "hard":   ugal.jpg_b64_resized(hp_ref, max_w=760, quality=76),
            })

    payload = {
        "bosses": [pack_boss(b) for b in all_bosses],
        "dirs": [{"key": dk, "ko": dko, "tag": dtag} for dk, dko, dtag in sp.DIRS],
        "heroes": [{"slug": slug, "frames": [p5.png_b64(im) for im in hframes]} for slug, _dk, hframes in heroes[:4]],
        "refs": refs,
        "modular": load_modular_parts_payload(),
    }
    data_json = json.dumps(payload, ensure_ascii=False)

    html = f"""<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0, viewport-fit=cover" />
<title>ASTELLA · 1부 전체 보스 리소스 통합 갤러리 (1~6스테이지 · 모바일/PC)</title>
<style>
  :root {{
    --bg: #13171d; --panel: #1c222b; --panel2: #242c37; --border: #364456;
    --gold: #f2c968; --gold-dark: #1d1726; --purple: #be94fa;
    --mint: #9ec8b0; --text: #f3efe6; --muted: #9eb2c4; --stage-bg: #7a736e;
  }}
  * {{ box-sizing: border-box; -webkit-tap-highlight-color: transparent; }}
  html, body {{
    margin: 0; padding: 0; width: 100%; overflow-x: hidden;
    background: var(--bg); color: var(--text);
    font-family: 'Malgun Gothic', 'Apple SD Gothic Neo', -apple-system, BlinkMacSystemFont, sans-serif;
  }}
  .wrap {{ max-width: 1140px; width: 100%; min-width: 0; margin: 0 auto; padding: 14px 14px 56px; }}
  .hero, .panel, .card, .toolbar {{ max-width: 100%; min-width: 0; overflow-wrap: break-word; }}
  .hero {{
    background: linear-gradient(135deg, #1d2430 0%, #171c25 100%);
    border: 1px solid var(--border); border-radius: 14px; padding: 16px; margin-bottom: 12px;
  }}
  .hero h1 {{ margin: 0 0 6px; font-size: 20px; color: var(--gold); line-height: 1.3; }}
  .hero .sub {{ font-size: 12.5px; color: var(--mint); line-height: 1.5; }}
  .stats {{ display: flex; flex-wrap: wrap; gap: 8px; margin-top: 10px; }}
  .stat {{ background: rgba(255,255,255,0.04); border: 1px solid #354354; border-radius: 8px; padding: 6px 10px; font-size: 11.5px; color: #d6e2ec; }}
  .stat strong {{ color: var(--gold); font-size: 13px; margin-right: 4px; }}

  .nav-wrap {{
    position: sticky; top: 0; z-index: 30;
    background: rgba(19, 23, 29, 0.94); backdrop-filter: blur(8px);
    padding: 8px 0; margin-bottom: 10px; border-bottom: 1px solid #2b3644;
  }}
  .tabs {{ display: flex; gap: 6px; overflow-x: auto; }}
  .tab-btn {{
    flex: 0 0 auto; min-height: 38px; padding: 7px 13px; border-radius: 9px;
    border: 1px solid #415266; background: var(--panel2); color: var(--text);
    font-size: 13px; font-weight: 600; cursor: pointer; white-space: nowrap;
  }}
  .tab-btn.active {{ background: var(--gold); color: var(--gold-dark); border-color: #ffe399; font-weight: 800; }}

  .toolbar {{
    display: flex; flex-wrap: wrap; gap: 6px; align-items: center;
    background: var(--panel); border: 1px solid var(--border);
    border-radius: 10px; padding: 9px 10px; margin-bottom: 12px;
  }}
  .tbtn {{
    min-height: 34px; padding: 5px 10px; border-radius: 7px;
    border: 1px solid #47586c; background: #27313d; color: var(--text);
    font-size: 12px; cursor: pointer;
  }}
  .tbtn.active {{ background: var(--gold); color: var(--gold-dark); border-color: #ffe399; font-weight: 700; }}
  .tbtn.hard-active {{ background: var(--purple); color: #191324; border-color: #e0c8ff; font-weight: 700; }}
  .sep {{ width: 1px; height: 20px; background: #3f4f63; margin: 0 2px; }}

  .view-sec {{ display: none; }}
  .view-sec.active {{ display: block; }}

  .grid {{ display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 12px; }}
  .card {{
    background: var(--panel); border: 1px solid var(--border);
    border-radius: 12px; padding: 11px; display: flex; flex-direction: column; gap: 8px;
  }}
  .card-hd {{ display: flex; flex-wrap: wrap; align-items: center; gap: 6px; }}
  .badge {{ background: var(--gold); color: var(--gold-dark); font-weight: 800; font-size: 11.5px; padding: 2px 7px; border-radius: 5px; }}
  .ctitle {{ font-size: 15px; font-weight: 700; color: #faf6ee; }}
  .carena {{ font-size: 11px; padding: 2px 7px; border-radius: 5px; border: 1px solid #4d6278; color: #b6d4ec; margin-left: auto; }}
  .cdesc {{ font-size: 11.5px; color: var(--muted); line-height: 1.45; }}

  .pair {{ display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 8px; }}
  .spr-box {{
    position: relative; border-radius: 9px; padding: 22px 4px 8px;
    background: var(--stage-bg); border: 1px solid rgba(255,255,255,0.14);
    text-align: center; cursor: pointer; overflow: hidden;
    display: flex; align-items: flex-end; justify-content: center; min-height: 184px;
  }}
  .spr-box.hard-tint {{ box-shadow: inset 0 0 0 1px rgba(190,148,250,0.28); }}
  .spr-lbl {{
    position: absolute; top: 5px; left: 7px; font-size: 10.5px;
    background: rgba(16, 18, 26, 0.74); color: #f4ead6; padding: 1px 6px; border-radius: 4px; font-weight: 600;
  }}
  .spr-box img {{ image-rendering: pixelated; image-rendering: crisp-edges; display: block; transition: transform .15s; }}
  .spr-box.norm-scale img {{ width: 75%; max-width: 136px; height: auto; }}
  .spr-box.hard-scale img {{ width: 98%; max-width: 180px; height: auto; }}
  body.flipped .spr-box img {{ transform: scaleX(-1); }}
  .aoe-ring {{
    display: none; position: absolute; left: 50%; bottom: 8%;
    width: 82%; height: 22%; transform: translateX(-50%);
    border-radius: 50%; background: rgba(228, 58, 62, 0.34);
    border: 2px solid rgba(255, 122, 118, 0.88); pointer-events: none;
  }}
  body.show-aoe .aoe-ring {{ display: block; }}

  .card-foot {{ display: flex; flex-wrap: wrap; align-items: center; gap: 6px; padding-top: 2px; }}
  .cmeta {{ font-size: 11px; color: #9ab0c4; }}
  .fbtns {{ display: flex; gap: 5px; margin-left: auto; }}
  .pbtn {{
    min-height: 30px; padding: 4px 8px; border-radius: 6px;
    border: 1px solid #495b70; background: #26313e; color: #e8eef4; font-size: 11px; cursor: pointer; font-weight: 600;
  }}

  .panel {{ background: var(--panel); border: 1px solid var(--border); border-radius: 12px; padding: 12px; margin-bottom: 12px; }}
  .panel-hd {{ display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 6px; margin-bottom: 10px; }}
  .panel-title {{ font-size: 14.5px; font-weight: 700; color: var(--gold); }}
  .panel-meta {{ font-size: 11.5px; color: var(--muted); }}
  canvas {{ image-rendering: pixelated; image-rendering: crisp-edges; border-radius: 9px; display: block; margin: 0 auto; max-width: 100%; height: auto; }}
  .pills {{ display: flex; flex-wrap: wrap; gap: 6px; margin-bottom: 10px; }}
  .dir-grid {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 6px; margin-top: 10px; }}
  .dir-cell {{ border-radius: 8px; padding: 5px 2px; text-align: center; cursor: pointer; border: 2px solid transparent; background: var(--stage-bg); }}
  .dir-cell.selected {{ border-color: var(--gold); }}
  .dir-cell img {{ width: 100%; max-width: 84px; aspect-ratio: 1/1; image-rendering: pixelated; display: block; margin: 0 auto; }}
  .dir-cell .lbl {{ font-size: 10.5px; color: #f6ebd4; margin-top: 2px; font-weight: 600; }}

  .ref-stage {{ background: var(--panel); border: 1px solid var(--border); border-radius: 12px; padding: 12px; margin-bottom: 12px; }}
  .ref-pair {{ display: grid; grid-template-columns: 1fr 1fr; gap: 10px; margin-top: 8px; }}
  .ref-pair img {{ width: 100%; height: auto; border-radius: 8px; display: block; }}

  .lb {{
    display: none; position: fixed; inset: 0; z-index: 100;
    background: rgba(10, 12, 17, 0.96); flex-direction: column;
    padding: env(safe-area-inset-top, 10px) 10px env(safe-area-inset-bottom, 12px);
  }}
  .lb.open {{ display: flex; }}
  .lb-top {{ display: flex; align-items: center; justify-content: space-between; gap: 8px; padding: 6px 4px 8px; }}
  .lb-title {{ font-size: 15px; font-weight: 700; color: var(--gold); }}
  .lb-close {{ min-width: 38px; min-height: 38px; border-radius: 8px; border: 1px solid #54667a; background: #26303d; color: #fff; font-size: 16px; cursor: pointer; }}
  .lb-body {{ flex: 1; display: flex; flex-direction: column; align-items: center; justify-content: center; position: relative; overflow: hidden; }}
  .lb-stage {{ width: 100%; max-width: 580px; display: flex; flex-direction: column; align-items: center; gap: 10px; }}
  .lb-nav {{ position: absolute; top: 50%; transform: translateY(-50%); width: 38px; height: 52px; border-radius: 10px; border: 1px solid #4e6176; background: rgba(30, 38, 48, 0.84); color: #fff; font-size: 20px; cursor: pointer; }}
  .lb-prev {{ left: 4px; }} .lb-next {{ right: 4px; }}
  .lb-desc {{ font-size: 12px; color: #c4d2e0; text-align: center; max-width: 520px; line-height: 1.45; }}

  .dual-grid {{ display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 10px; margin-top: 10px; }}
  .dual-card {{ background: var(--panel2); border: 1px solid #415266; border-radius: 10px; padding: 8px; text-align: center; }}
  .dual-card.comp {{ border-color: var(--gold); box-shadow: inset 0 0 0 1px rgba(242,201,104,0.22); }}
  .dual-lbl {{ font-size: 12px; font-weight: 700; color: var(--gold); margin-bottom: 6px; }}
  .dual-sub {{ font-size: 11px; color: var(--muted); margin-top: 5px; }}
  .ctrl-row {{ display: flex; flex-wrap: wrap; gap: 6px; align-items: center; margin-bottom: 8px; }}
  .ctrl-tag {{ font-size: 11.5px; font-weight: 700; color: #d8e6f2; min-width: 72px; }}

  @media (max-width: 740px) {{
    .dual-grid {{ grid-template-columns: minmax(0, 1fr); }}
    .wrap {{ padding: 10px 10px 44px; }}
    .hero {{ padding: 12px 11px; }}
    .hero h1 {{ font-size: 16px; }}
    .hero .sub {{ font-size: 11.5px; }}
    .stat {{ flex: 1 1 calc(50% - 6px); font-size: 11px; padding: 5px 8px; }}
    .tabs {{ display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 6px; overflow-x: visible; }}
    .tab-btn {{ width: 100%; min-height: 36px; padding: 6px 6px; font-size: 12px; text-align: center; }}
    .toolbar {{ gap: 5px; padding: 8px; }}
    .tbtn {{ min-height: 32px; padding: 5px 8px; font-size: 11.5px; }}
    .sep {{ display: none; }}
    .grid {{ grid-template-columns: minmax(0, 1fr); gap: 10px; }}
    .ref-pair {{ grid-template-columns: minmax(0, 1fr); }}
    .spr-box {{ min-height: 158px; }}
    .carena {{ margin-left: 0; }}
    .lb-nav {{ width: 32px; height: 44px; font-size: 17px; }}
  }}
</style>
</head>
<body>
<div class="wrap">
  <div class="hero">
    <h1>ASTELLA · 1부 전체 보스 리소스 통합 갤러리 (1~6스테이지)</h1>
    <div class="sub">
      휴대폰 · 태블릿 · PC 단독 실행 HTML (100% 인라인) · 시안 4-C 화풍 통일 · 전 보스 노멀 96×96 + 대형 하드 128×128 · 대각 4방향 &amp; Idle/Walk 완비
    </div>
    <div class="stats">
      <div class="stat"><strong>6스테이지</strong>7개체 (노멀 7 + 대형 하드 7)</div>
      <div class="stat"><strong>96 / 128</strong>노멀 96px · 대형 하드 128px</div>
      <div class="stat"><strong>24×24</strong>플레이어 1:1 픽셀 밀도</div>
      <div class="stat"><strong>4방향</strong>FR · FL · BL · BR + Idle/Walk</div>
    </div>
  </div>

  <div class="nav-wrap">
    <div class="tabs">
      <button class="tab-btn active" data-tab="overview">🏆 1부 전체 한눈에 (7종)</button>
      <button class="tab-btn" data-tab="anim">🎬 4방향 &amp; Idle/Walk</button>
      <button class="tab-btn" data-tab="floradual">🧩 부위 분리 애니 (1맵·2맵)</button>
      <button class="tab-btn" data-tab="scale">⚔️ 1:1 플레이어 스케일</button>
      <button class="tab-btn" data-tab="refs">🎨 1~6스테이지 원화</button>
    </div>
  </div>

  <!-- TAB 1: ALL 7 PART 1 BOSSES AT A GLANCE -->
  <section id="sec-overview" class="view-sec active">
    <div class="toolbar">
      <button class="tbtn bgbtn active" data-bg="#7a736e">광장 석판</button>
      <button class="tbtn bgbtn" data-bg="#6f5235">흙길</button>
      <button class="tbtn bgbtn" data-bg="#4a6c42">잔디</button>
      <button class="tbtn bgbtn" data-bg="#222634">다크 레이드</button>
      <div class="sep"></div>
      <button class="tbtn" id="btnAoe">🔴 장판 AoE</button>
      <button class="tbtn" id="btnFlip">↔ 좌우 반전</button>
    </div>
    <div class="grid" id="overviewGrid"></div>
  </section>

  <!-- TAB 2: INTERACTIVE 4-DIR & IDLE / WALK PLAYER FOR EVERY BOSS -->
  <section id="sec-anim" class="view-sec">
    <div class="panel">
      <div class="panel-hd">
        <span class="panel-title">보스 선택 (1~6스테이지)</span>
        <span class="panel-meta">터치하여 즉시 전환</span>
      </div>
      <div class="pills" id="animBossPills"></div>
      <div class="toolbar" style="margin-bottom:10px;">
        <button class="tbtn fbtn active" data-form="normal">🛡 노멀 (96×96)</button>
        <button class="tbtn fbtn" data-form="hard">🔥 대형 하드 (128×128)</button>
        <div class="sep"></div>
        <button class="tbtn mbtn active" data-mode="idle">🧍 대기 4F</button>
        <button class="tbtn mbtn" data-mode="walk">🚶 이동 4F</button>
        <div class="sep"></div>
        <button class="tbtn active" id="btnPlay">▶ 재생</button>
        <button class="tbtn" id="btnStep">⏭ +1F</button>
        <button class="tbtn" id="btnAnimAoe">🔴 장판</button>
      </div>
      <div class="panel-hd">
        <span class="panel-title" id="animTitle">1스테이지 · 마을 수호 석상 (노멀)</span>
        <span class="panel-meta" id="animMeta">96×96 · 5fps</span>
      </div>
      <canvas id="animCanvas" width="320" height="320"></canvas>
      <div class="dir-grid" id="dirGrid"></div>
    </div>
  </section>

  <!-- TAB 2.5: MODULAR MULTI-LAYER PART ANIMATOR (Stage 1 Normal 3-Layer / Stage 1 Hard 2-Layer / Stage 2 Flora Hard 2-Layer) -->
  <section id="sec-floradual" class="view-sec">
    <div class="panel">
      <div class="pills" style="margin-bottom:10px;">
        <button class="tbtn fd-unit active" data-unit="s1_norm">🛡 1맵 노멀 (몸·무기·방패 3레이어)</button>
        <button class="tbtn fd-unit" data-unit="s1_hard">🔥 1맵 하드 (몸·쌍날개 낫)</button>
        <button class="tbtn fd-unit" data-unit="s2_flora_hard">✂ 2맵 하드 플로라 (몸·가위)</button>
      </div>
      <div class="panel-hd">
        <span class="panel-title" id="fdTitle">Stage 1 마을 수호 석상 (노멀 96×96) · 몸통 / 무기(돌봉) / 방패(대방패)</span>
        <span class="panel-meta" id="fdMeta">96×96 동일 피벗 (48, 86) · Unity 다중 레이어 독립 재생</span>
      </div>
      <div class="ctrl-row">
        <span class="ctrl-tag">🦴 몸통 애니</span>
        <button class="tbtn fd-body active" data-bm="idle">Idle (4F)</button>
        <button class="tbtn fd-body" data-bm="walk">Walk (4F)</button>
        <button class="tbtn fd-body" data-bm="attack">Attack (6F)</button>
        <button class="tbtn fd-body" data-bm="stop">정지</button>
      </div>
      <div class="ctrl-row">
        <span class="ctrl-tag" id="fdPartALbl">⚒ 무기 애니</span>
        <button class="tbtn fd-scis" data-sm="idle">Idle (4F)</button>
        <button class="tbtn fd-scis" data-sm="walk">Walk (4F)</button>
        <button class="tbtn fd-scis active" data-sm="attack">Attack (6F)</button>
        <button class="tbtn fd-scis" data-sm="stop">정지</button>
      </div>
      <div class="ctrl-row" id="fdPartBRow">
        <span class="ctrl-tag">🛡 방패 애니</span>
        <button class="tbtn fd-shld active" data-shm="idle">Idle (4F)</button>
        <button class="tbtn fd-shld" data-shm="walk">Walk (4F)</button>
        <button class="tbtn fd-shld" data-shm="attack">Guard-Bash (6F)</button>
        <button class="tbtn fd-shld" data-shm="stop">정지</button>
      </div>
      <div class="ctrl-row">
        <span class="ctrl-tag">⚙ 방향/표시</span>
        <button class="tbtn fd-dir active" data-dd="front_right">정면 우</button>
        <button class="tbtn fd-dir" data-dd="front_left">정면 좌</button>
        <button class="tbtn fd-dir" data-dd="back_left">후면 좌</button>
        <button class="tbtn fd-dir" data-dd="back_right">후면 우</button>
        <div class="sep"></div>
        <button class="tbtn active" id="fdShowBody">몸통 ON</button>
        <button class="tbtn active" id="fdShowScis">무기 ON</button>
        <button class="tbtn active" id="fdShowShld">방패 ON</button>
        <button class="tbtn fd-spd" data-spd="0.5">0.5×</button>
        <button class="tbtn fd-spd active" data-spd="1">1×</button>
        <button class="tbtn fd-spd" data-spd="1.5">1.5×</button>
      </div>
      <div class="dual-grid" id="fdGrid">
        <div class="dual-card">
          <div class="dual-lbl" id="fdCard0Lbl">01. 몸통 (Body)</div>
          <canvas id="fdBodyCv" width="240" height="240"></canvas>
          <div class="dual-sub" id="fdBodyMeta">Idle</div>
        </div>
        <div class="dual-card">
          <div class="dual-lbl" id="fdCard1Lbl">02. 무기 (돌봉)</div>
          <canvas id="fdScisCv" width="240" height="240"></canvas>
          <div class="dual-sub" id="fdScisMeta">Attack</div>
        </div>
        <div class="dual-card" id="fdShldCard">
          <div class="dual-lbl" id="fdCard2Lbl">03. 방패 (대방패)</div>
          <canvas id="fdShldCv" width="240" height="240"></canvas>
          <div class="dual-sub" id="fdShldMeta">Idle</div>
        </div>
        <div class="dual-card comp">
          <div class="dual-lbl">✨ 실시간 레이어 합성</div>
          <canvas id="fdCompCv" width="240" height="240"></canvas>
          <div class="dual-sub" id="fdCompMeta">독립 애니메이션 실시간 합성</div>
        </div>
      </div>
    </div>
  </section>

  <!-- TAB 3: 1:1 PLAYER SCALE STAGE FOR EVERY BOSS -->
  <section id="sec-scale" class="view-sec">
    <div class="panel">
      <div class="panel-hd">
        <span class="panel-title">⚔️ 24×24 세피리아 플레이어 4인 vs 보스 1:1 실제 비율</span>
        <span class="panel-meta" id="scaleMeta">1스테이지 · 마을 수호 석상</span>
      </div>
      <div class="pills" id="scalePills"></div>
      <canvas id="scaleCanvas" width="620" height="290"></canvas>
      <div style="font-size:11.5px;color:#9eb2c4;margin-top:8px;text-align:center;">
        플레이어(24×24 · ~18px), 노멀(96×96 · ~61px), 대형 하드(128×128 · ~88px)를 정확히 같은 2× 픽셀 배율로 배치했습니다.
      </div>
    </div>
  </section>

  <!-- TAB 4: OFFICIAL CONCEPT ART REFERENCES -->
  <section id="sec-refs" class="view-sec">
    <div id="refsRoot"></div>
  </section>
</div>

<!-- FULLSCREEN SWIPE LIGHTBOX -->
<div class="lb" id="lightbox">
  <div class="lb-top">
    <span class="lb-title" id="lbTitle">보스 상세</span>
    <button class="lb-close" id="lbClose">✕</button>
  </div>
  <div class="toolbar" style="margin-bottom:8px;justify-content:center;">
    <button class="tbtn lb-mode active" data-lm="both">노멀+하드</button>
    <button class="tbtn lb-mode" data-lm="normal">노멀 크게</button>
    <button class="tbtn lb-mode" data-lm="hard">하드 크게</button>
    <button class="tbtn lb-mode" data-lm="scale">1:1 스케일</button>
  </div>
  <div class="lb-body" id="lbTouchArea">
    <button class="lb-nav lb-prev" id="lbPrev">‹</button>
    <div class="lb-stage">
      <canvas id="lbCanvas" width="480" height="280"></canvas>
      <div class="lb-desc" id="lbDesc"></div>
    </div>
    <button class="lb-nav lb-next" id="lbNext">›</button>
  </div>
</div>

<script>
const DATA = {data_json};
const imgCache = new Map();
function getImg(src) {{
  if (!imgCache.has(src)) {{ const im = new Image(); im.src = src; imgCache.set(src, im); }}
  return imgCache.get(src);
}}
DATA.bosses.forEach(b => {{
  ['normal','hard'].forEach(fk => {{
    DATA.dirs.forEach(d => getImg(b[fk].base[d.key]));
    b[fk].idle_fr.forEach(getImg); b[fk].idle_br.forEach(getImg);
    b[fk].walk_fr.forEach(getImg); b[fk].walk_br.forEach(getImg);
  }});
}});
DATA.heroes.forEach(h => h.frames.forEach(getImg));

let ui = {{ tab: 'overview', bg: '#7a736e', aoe: false, flip: false, scaleIdx: 0, lbIdx: 0, lbMode: 'both' }};
let anim = {{ bossIdx: 0, form: 'normal', mode: 'idle', dir: 'front_right', playing: true, aoe: false, frame: 0, lastTs: 0 }};

document.querySelectorAll('.tab-btn').forEach(b => b.onclick = () => {{
  ui.tab = b.dataset.tab;
  document.querySelectorAll('.tab-btn').forEach(x => x.classList.toggle('active', x === b));
  document.querySelectorAll('.view-sec').forEach(s => s.classList.remove('active'));
  document.getElementById('sec-' + ui.tab).classList.add('active');
  if (ui.tab === 'anim') rebuildAnimUI();
}});
document.querySelectorAll('.bgbtn').forEach(b => b.onclick = () => {{
  ui.bg = b.dataset.bg;
  document.documentElement.style.setProperty('--stage-bg', ui.bg);
  document.querySelectorAll('.bgbtn').forEach(x => x.classList.toggle('active', x === b));
  if (document.getElementById('lightbox').classList.contains('open')) drawLightbox();
}});
document.getElementById('btnAoe').onclick = e => {{ ui.aoe = !ui.aoe; document.body.classList.toggle('show-aoe', ui.aoe); e.target.classList.toggle('active', ui.aoe); }};
document.getElementById('btnFlip').onclick = e => {{ ui.flip = !ui.flip; document.body.classList.toggle('flipped', ui.flip); e.target.classList.toggle('active', ui.flip); }};

function renderOverview() {{
  const grid = document.getElementById('overviewGrid');
  grid.innerHTML = '';
  DATA.bosses.forEach((b, idx) => {{
    const card = document.createElement('div');
    card.className = 'card';
    card.innerHTML = `
      <div class="card-hd">
        <span class="badge">STAGE ${{b.stage}}</span>
        <span class="ctitle">${{b.ko}}</span>
        <span class="carena">${{b.arena}}</span>
      </div>
      <div class="cdesc"><b>노멀:</b> ${{b.normal.desc}}<br/><b>하드:</b> ${{b.hard.desc}}</div>
      <div class="pair">
        <div class="spr-box norm-scale" data-open="${{idx}}" data-lm="normal">
          <span class="spr-lbl">노멀 ~${{b.normal.h}}px</span>
          <div class="aoe-ring"></div>
          <img src="${{b.normal.base.front_right}}" alt="${{b.ko}} Normal" />
        </div>
        <div class="spr-box hard-tint hard-scale" data-open="${{idx}}" data-lm="hard">
          <span class="spr-lbl">대형 하드 ~${{b.hard.h}}px</span>
          <div class="aoe-ring"></div>
          <img src="${{b.hard.base.front_right}}" alt="${{b.ko}} Hard" />
        </div>
      </div>
      <div class="card-foot">
        <span class="cmeta">노멀 ${{b.normal.colors}}색 (96px) · 하드 ${{b.hard.colors}}색 (128px)</span>
        <div class="fbtns">
          ${{b.slug === 's1_guardian' ? '<button class="pbtn" data-gofd="s1_norm" style="border-color:#f2c968;color:#f2c968;">🛡 몸/무기/방패</button>' : ''}}
          ${{b.slug === 's2_flora' ? '<button class="pbtn" data-gofd="s2_flora_hard" style="border-color:#f2c968;color:#f2c968;">✂ 몸/가위 분리</button>' : ''}}
          <button class="pbtn" data-goanim="${{idx}}">4방향/애니</button>
          <button class="pbtn" data-open="${{idx}}" data-lm="scale">1:1 스케일</button>
        </div>
      </div>`;
    grid.appendChild(card);
  }});
  grid.querySelectorAll('[data-open]').forEach(el => el.onclick = () => {{
    ui.lbIdx = parseInt(el.dataset.open, 10); ui.lbMode = el.dataset.lm || 'both'; openLightbox();
  }});
  grid.querySelectorAll('[data-goanim]').forEach(el => el.onclick = () => {{
    anim.bossIdx = parseInt(el.dataset.goanim, 10);
    document.querySelector('[data-tab="anim"]').click();
  }});
  grid.querySelectorAll('[data-gofd]').forEach(el => el.onclick = () => {{
    const uk = el.dataset.gofd;
    if (uk && DATA.modular && DATA.modular[uk]) {{ selectModularUnit(uk); }}
    document.querySelector('[data-tab="floradual"]').click();
  }});
}}

function drawBossVsParty(ctx, W, H, b, fi, S) {{
  ctx.imageSmoothingEnabled = false;
  ctx.fillStyle = '#4a6c42'; ctx.fillRect(0, 0, W, H);
  ctx.fillStyle = ui.bg === '#4a6c42' ? '#6f5235' : ui.bg;
  ctx.fillRect(14, 14, W - 28, H - 28);
  ctx.strokeStyle = '#d8ae52'; ctx.lineWidth = 2;
  ctx.strokeRect(14, 14, W - 28, H - 28);

  const by = Math.floor(H * 0.85);
  const nx = Math.floor(W * 0.31), hx = Math.floor(W * 0.68);
  const nIm = getImg(b.normal.idle_fr[fi % 4]);
  const hIm = getImg(b.hard.idle_fr[fi % 4]);
  ctx.fillStyle = 'rgba(20,16,28,0.34)';
  ctx.beginPath(); ctx.ellipse(nx, by, 23*S, 5*S, 0, 0, Math.PI*2); ctx.fill();
  ctx.beginPath(); ctx.ellipse(hx, by, 35*S, 7*S, 0, 0, Math.PI*2); ctx.fill();
  if (nIm.complete) ctx.drawImage(nIm, nx - 48*S, by - 86*S, 96*S, 96*S);
  if (hIm.complete) {{
    ctx.save(); ctx.translate(hx + 64*S, by - 118*S); ctx.scale(-1, 1);
    ctx.drawImage(hIm, 0, 0, 128*S, 128*S); ctx.restore();
  }}
  const hxs = [W*0.09, W*0.17, W*0.47, W*0.91];
  const hys = [by+2, by+10, by+8, by+2];
  DATA.heroes.forEach((h, i) => {{
    const hi = getImg(h.frames[(fi + i) % 4]);
    ctx.fillStyle = 'rgba(20,16,28,0.36)';
    ctx.beginPath(); ctx.ellipse(hxs[i], hys[i], 6*S, 2*S, 0, 0, Math.PI*2); ctx.fill();
    if (hi.complete) ctx.drawImage(hi, Math.round(hxs[i] - 12*S), Math.round(hys[i] - 21*S), 24*S, 24*S);
  }});
}}

function openLightbox() {{
  document.getElementById('lightbox').classList.add('open');
  document.querySelectorAll('.lb-mode').forEach(b => b.classList.toggle('active', b.dataset.lm === ui.lbMode));
  drawLightbox();
}}
document.getElementById('lbClose').onclick = () => document.getElementById('lightbox').classList.remove('open');
document.getElementById('lbPrev').onclick = () => {{ ui.lbIdx = (ui.lbIdx - 1 + DATA.bosses.length) % DATA.bosses.length; drawLightbox(); }};
document.getElementById('lbNext').onclick = () => {{ ui.lbIdx = (ui.lbIdx + 1) % DATA.bosses.length; drawLightbox(); }};
document.querySelectorAll('.lb-mode').forEach(b => b.onclick = () => {{
  ui.lbMode = b.dataset.lm;
  document.querySelectorAll('.lb-mode').forEach(x => x.classList.toggle('active', x === b));
  drawLightbox();
}});
let tx0 = null;
const lbArea = document.getElementById('lbTouchArea');
lbArea.addEventListener('touchstart', e => {{ tx0 = e.touches[0].clientX; }}, {{ passive: true }});
lbArea.addEventListener('touchend', e => {{
  if (tx0 === null) return;
  const dx = e.changedTouches[0].clientX - tx0; tx0 = null;
  if (Math.abs(dx) > 42) {{ ui.lbIdx = dx < 0 ? (ui.lbIdx + 1) % DATA.bosses.length : (ui.lbIdx - 1 + DATA.bosses.length) % DATA.bosses.length; drawLightbox(); }}
}}, {{ passive: true }});

function drawLightbox() {{
  const b = DATA.bosses[ui.lbIdx];
  document.getElementById('lbTitle').textContent = `[STAGE ${{b.stage}}] ${{b.ko}}`;
  document.getElementById('lbDesc').textContent = `${{b.arena}} · 노멀 ~${{b.normal.h}}px (${{b.normal.colors}}색) / 대형 하드 ~${{b.hard.h}}px (${{b.hard.colors}}색)`;
  const cv = document.getElementById('lbCanvas'), ctx = cv.getContext('2d');
  const nIm = getImg(b.normal.base.front_right), hIm = getImg(b.hard.base.front_right);
  ctx.imageSmoothingEnabled = false;
  if (ui.lbMode === 'scale') {{
    cv.width = 560; cv.height = 280;
    drawBossVsParty(ctx, 560, 280, b, 0, 2);
  }} else if (ui.lbMode === 'both') {{
    cv.width = 480; cv.height = 270;
    ctx.fillStyle = ui.bg; ctx.fillRect(0, 0, 480, 270);
    const by = 242;
    ctx.fillStyle = 'rgba(20,16,28,0.32)';
    ctx.beginPath(); ctx.ellipse(118, by, 44, 11, 0, 0, Math.PI*2); ctx.fill();
    ctx.beginPath(); ctx.ellipse(340, by, 68, 15, 0, 0, Math.PI*2); ctx.fill();
    if (nIm.complete) ctx.drawImage(nIm, 118 - 86, by - 155, 172, 172);
    if (hIm.complete) ctx.drawImage(hIm, 340 - 115, by - 212, 230, 230);
    ctx.fillStyle = '#f4e6c8'; ctx.font = 'bold 12px sans-serif';
    ctx.fillText(`노멀 ~${{b.normal.h}}px`, 80, 22); ctx.fillText(`대형 하드 ~${{b.hard.h}}px`, 292, 22);
  }} else {{
    cv.width = 320; cv.height = 320;
    ctx.fillStyle = ui.bg; ctx.fillRect(0, 0, 320, 320);
    ctx.fillStyle = 'rgba(20,16,28,0.32)';
    ctx.beginPath(); ctx.ellipse(160, 282, 76, 18, 0, 0, Math.PI*2); ctx.fill();
    const im = ui.lbMode === 'normal' ? nIm : hIm;
    if (im.complete) ctx.drawImage(im, 16, 16, 288, 288);
  }}
}}

// Tab 2: 4-dir & Idle/Walk Player
function rebuildAnimUI() {{
  const bp = document.getElementById('animBossPills');
  bp.innerHTML = '';
  DATA.bosses.forEach((b, i) => {{
    const btn = document.createElement('button');
    btn.className = 'tbtn' + (i === anim.bossIdx ? ' active' : '');
    btn.textContent = `S${{b.stage}} ${{b.ko}}`;
    btn.onclick = () => {{ anim.bossIdx = i; anim.frame = 0; rebuildAnimUI(); }};
    bp.appendChild(btn);
  }});
  const b = DATA.bosses[anim.bossIdx];
  const f = b[anim.form];
  const dg = document.getElementById('dirGrid');
  dg.innerHTML = '';
  DATA.dirs.forEach(d => {{
    const cell = document.createElement('div');
    cell.className = 'dir-cell' + (anim.dir === d.key ? ' selected' : '');
    cell.innerHTML = `<img src="${{f.base[d.key]}}" /><div class="lbl">${{d.ko}}</div>`;
    cell.onclick = () => {{ anim.dir = d.key; rebuildAnimUI(); }};
    dg.appendChild(cell);
  }});
  document.getElementById('animTitle').textContent = `STAGE ${{b.stage}} · ${{b.ko}} (${{anim.form === 'normal' ? '노멀' : '대형 하드'}} · ${{anim.mode === 'idle' ? '대기 4F' : '이동 4F'}})`;
  document.getElementById('animMeta').textContent = `${{f.size}}×${{f.size}} · 키 ~${{f.h}}px · ${{anim.mode === 'idle' ? 5 : 6}}fps`;
}}

document.querySelectorAll('.fbtn').forEach(b => b.onclick = () => {{
  anim.form = b.dataset.form; anim.frame = 0;
  document.querySelectorAll('.fbtn').forEach(x => x.classList.remove('active','hard-active'));
  b.classList.add(anim.form === 'hard' ? 'hard-active' : 'active'); rebuildAnimUI();
}});
document.querySelectorAll('.mbtn').forEach(b => b.onclick = () => {{
  anim.mode = b.dataset.mode; anim.frame = 0;
  document.querySelectorAll('.mbtn').forEach(x => x.classList.remove('active'));
  b.classList.add('active'); rebuildAnimUI();
}});
document.getElementById('btnPlay').onclick = e => {{ anim.playing = !anim.playing; e.target.textContent = anim.playing ? '▶ 재생' : '⏸ 정지'; e.target.classList.toggle('active', anim.playing); }};
document.getElementById('btnStep').onclick = () => {{ anim.playing = false; document.getElementById('btnPlay').textContent = '⏸ 정지'; document.getElementById('btnPlay').classList.remove('active'); anim.frame = (anim.frame + 1) % 4; }};
document.getElementById('btnAnimAoe').onclick = e => {{ anim.aoe = !anim.aoe; e.target.classList.toggle('active', anim.aoe); }};

// Tab 3: Scale Pills
function buildScalePills() {{
  const spb = document.getElementById('scalePills');
  spb.innerHTML = '';
  DATA.bosses.forEach((b, i) => {{
    const btn = document.createElement('button');
    btn.className = 'tbtn' + (i === ui.scaleIdx ? ' active' : '');
    btn.textContent = `S${{b.stage}} ${{b.ko}}`;
    btn.onclick = () => {{ ui.scaleIdx = i; buildScalePills(); }};
    spb.appendChild(btn);
  }});
}}

// Tab 4: Concept Refs
const refsRoot = document.getElementById('refsRoot');
DATA.refs.forEach(r => {{
  const div = document.createElement('div');
  div.className = 'ref-stage';
  div.innerHTML = `<div class="panel-title">${{r.title}}</div><div class="ref-pair"><img src="${{r.normal}}" alt="${{r.title}} Normal"/><img src="${{r.hard}}" alt="${{r.title}} Hard"/></div>`;
  refsRoot.appendChild(div);
}});

const animCv = document.getElementById('animCanvas'), animCtx = animCv.getContext('2d');
const scaleCv = document.getElementById('scaleCanvas'), scaleCtx = scaleCv.getContext('2d');
let scaleFi = 0, lastScaleTs = 0;

// Tab 2.5: Unified Multi-Layer Part Animator (Stage 1 Normal 3-Layer / Stage 1 Hard 2-Layer / Stage 2 Flora Hard 2-Layer)
const MOD = DATA.modular || {{}};
Object.values(MOD).forEach(u => {{
  ['body','partA','partB'].forEach(lk => {{
    if (!u[lk]) return;
    ['idle','walk','attack'].forEach(m => {{ u[lk][m].fr.forEach(getImg); u[lk][m].br.forEach(getImg); }});
  }});
}});
let fd = {{ unit: 's1_norm', bMode: 'idle', sMode: 'attack', shMode: 'idle', dir: 'front_right', showB: true, showS: true, showSh: true, speed: 1, bF: 0, sF: 0, shF: 0, bTs: 0, sTs: 0, shTs: 0 }};
const fdFps = {{ idle: 5, walk: 6, attack: 8, stop: 1 }};

function selectModularUnit(uk) {{
  if (!MOD[uk]) return;
  fd.unit = uk; fd.bF = 0; fd.sF = 0; fd.shF = 0;
  const u = MOD[uk];
  document.querySelectorAll('.fd-unit').forEach(x => x.classList.toggle('active', x.dataset.unit === uk));
  document.getElementById('fdTitle').textContent = u.title;
  document.getElementById('fdMeta').textContent = u.meta;
  document.getElementById('fdCard0Lbl').textContent = u.layerNames[0];
  document.getElementById('fdCard1Lbl').textContent = u.layerNames[1];
  document.getElementById('fdCard2Lbl').textContent = u.layerNames[2] || '';
  document.getElementById('fdPartALbl').textContent = uk === 's2_flora_hard' ? '✂ 가위 애니' : (uk === 's1_hard' ? '🪽 날개 애니' : '⚒ 무기 애니');
  document.getElementById('fdShowScis').textContent = (uk === 's2_flora_hard' ? '가위 ' : (uk === 's1_hard' ? '날개 ' : '무기 ')) + (fd.showS ? 'ON' : 'OFF');
  document.getElementById('fdPartBRow').style.display = u.hasThird ? 'flex' : 'none';
  document.getElementById('fdShldCard').style.display = u.hasThird ? 'block' : 'none';
  document.getElementById('fdShowShld').style.display = u.hasThird ? 'inline-block' : 'none';
  document.getElementById('fdGrid').style.gridTemplateColumns = window.innerWidth <= 740 ? 'minmax(0, 1fr)' : (u.hasThird ? 'repeat(4, minmax(0, 1fr))' : 'repeat(3, minmax(0, 1fr))');
}}
document.querySelectorAll('.fd-unit').forEach(b => b.onclick = () => selectModularUnit(b.dataset.unit));
document.querySelectorAll('.fd-body').forEach(b => b.onclick = () => {{ fd.bMode = b.dataset.bm; fd.bF = 0; document.querySelectorAll('.fd-body').forEach(x => x.classList.toggle('active', x === b)); }});
document.querySelectorAll('.fd-scis').forEach(b => b.onclick = () => {{ fd.sMode = b.dataset.sm; fd.sF = 0; document.querySelectorAll('.fd-scis').forEach(x => x.classList.toggle('active', x === b)); }});
document.querySelectorAll('.fd-shld').forEach(b => b.onclick = () => {{ fd.shMode = b.dataset.shm; fd.shF = 0; document.querySelectorAll('.fd-shld').forEach(x => x.classList.toggle('active', x === b)); }});
document.querySelectorAll('.fd-dir').forEach(b => b.onclick = () => {{ fd.dir = b.dataset.dd; document.querySelectorAll('.fd-dir').forEach(x => x.classList.toggle('active', x === b)); }});
document.querySelectorAll('.fd-spd').forEach(b => b.onclick = () => {{ fd.speed = parseFloat(b.dataset.spd); document.querySelectorAll('.fd-spd').forEach(x => x.classList.toggle('active', x === b)); }});
document.getElementById('fdShowBody').onclick = e => {{ fd.showB = !fd.showB; e.target.textContent = fd.showB ? '몸통 ON' : '몸통 OFF'; e.target.classList.toggle('active', fd.showB); }};
document.getElementById('fdShowScis').onclick = e => {{ fd.showS = !fd.showS; const p = fd.unit === 's2_flora_hard' ? '가위 ' : (fd.unit === 's1_hard' ? '날개 ' : '무기 '); e.target.textContent = p + (fd.showS ? 'ON' : 'OFF'); e.target.classList.toggle('active', fd.showS); }};
document.getElementById('fdShowShld').onclick = e => {{ fd.showSh = !fd.showSh; e.target.textContent = fd.showSh ? '방패 ON' : '방패 OFF'; e.target.classList.toggle('active', fd.showSh); }};

const fdBodyCtx = document.getElementById('fdBodyCv').getContext('2d');
const fdScisCtx = document.getElementById('fdScisCv').getContext('2d');
const fdShldCtx = document.getElementById('fdShldCv').getContext('2d');
const fdCompCtx = document.getElementById('fdCompCv').getContext('2d');

function drawDualCanvas(ctx, ims, mirror, bg, fyRatio) {{
  const W = ctx.canvas.width, H = ctx.canvas.height;
  ctx.imageSmoothingEnabled = false;
  ctx.fillStyle = bg; ctx.fillRect(0, 0, W, H);
  ctx.fillStyle = 'rgba(20,16,28,0.30)';
  ctx.beginPath(); ctx.ellipse(W/2, Math.floor(H * fyRatio), 56, 13, 0, 0, Math.PI*2); ctx.fill();
  ims.forEach(im => {{
    if (!im || !im.complete) return;
    ctx.save();
    if (mirror) {{ ctx.translate(W, 0); ctx.scale(-1, 1); }}
    ctx.drawImage(im, 0, 0, W, H);
    ctx.restore();
  }});
}}

selectModularUnit('s1_norm');

function tick(ts) {{
  if (ui.tab === 'floradual' && MOD[fd.unit]) {{
    const u = MOD[fd.unit];
    const isBack = fd.dir === 'back_left' || fd.dir === 'back_right';
    const mirror = fd.dir === 'front_left' || fd.dir === 'back_left';
    const side = isBack ? 'br' : 'fr';
    const fyR = u.fy / u.size;

    const bArr = u.body[fd.bMode === 'stop' ? 'idle' : fd.bMode][side];
    const sArr = u.partA[fd.sMode === 'stop' ? 'idle' : fd.sMode][side];
    if (fd.bMode !== 'stop' && ts - fd.bTs >= 1000 / (fdFps[fd.bMode] * fd.speed)) {{ fd.bTs = ts; fd.bF = (fd.bF + 1) % bArr.length; }}
    if (fd.sMode !== 'stop' && ts - fd.sTs >= 1000 / (fdFps[fd.sMode] * fd.speed)) {{ fd.sTs = ts; fd.sF = (fd.sF + 1) % sArr.length; }}
    const bIm = getImg(bArr[fd.bMode === 'stop' ? 0 : (fd.bF % bArr.length)]);
    const sIm = getImg(sArr[fd.sMode === 'stop' ? 0 : (fd.sF % sArr.length)]);
    drawDualCanvas(fdBodyCtx, [bIm], mirror, '#5b6764', fyR);
    drawDualCanvas(fdScisCtx, [sIm], mirror, '#695b50', fyR);

    let shIm = null;
    if (u.hasThird && u.partB) {{
      const shArr = u.partB[fd.shMode === 'stop' ? 'idle' : fd.shMode][side];
      if (fd.shMode !== 'stop' && ts - fd.shTs >= 1000 / (fdFps[fd.shMode] * fd.speed)) {{ fd.shTs = ts; fd.shF = (fd.shF + 1) % shArr.length; }}
      shIm = getImg(shArr[fd.shMode === 'stop' ? 0 : (fd.shF % shArr.length)]);
      drawDualCanvas(fdShldCtx, [shIm], mirror, '#4a5a72', fyR);
      document.getElementById('fdShldMeta').textContent = `방패: ${{fd.shMode}} (F${{fd.shF}})`;
    }}

    const layers = [];
    if (fd.unit === 's1_norm') {{
      // True per-direction 3-layer sorting order!
      if (isBack) {{
        if (fd.showSh && shIm) layers.push(shIm);
        if (fd.showS) layers.push(sIm);
        if (fd.showB) layers.push(bIm);
      }} else {{
        if (fd.showS) layers.push(sIm);
        if (fd.showB) layers.push(bIm);
        if (fd.showSh && shIm) layers.push(shIm);
      }}
    }} else if (fd.unit === 's1_hard') {{
      if (fd.showS) layers.push(sIm);
      if (fd.showB) layers.push(bIm);
    }} else {{
      if (fd.showB) layers.push(bIm);
      if (fd.showS) layers.push(sIm);
    }}
    drawDualCanvas(fdCompCtx, layers, mirror, ui.bg, fyR);
    document.getElementById('fdBodyMeta').textContent = `몸통: ${{fd.bMode}} (F${{fd.bF}})`;
    document.getElementById('fdScisMeta').textContent = `${{fd.unit === 's2_flora_hard' ? '가위' : (fd.unit === 's1_hard' ? '날개' : '무기')}}: ${{fd.sMode}} (F${{fd.sF}})`;
    document.getElementById('fdCompMeta').textContent = `${{fd.speed}}× · 방향 ${{fd.dir}}`;
  }}
  if (ui.tab === 'anim') {{
    const b = DATA.bosses[anim.bossIdx], f = b[anim.form];
    const fps = anim.mode === 'idle' ? 5 : 6;
    if (anim.playing && ts - anim.lastTs >= 1000 / fps) {{ anim.lastTs = ts; anim.frame = (anim.frame + 1) % 4; }}
    const isBack = anim.dir === 'back_left' || anim.dir === 'back_right';
    const mirror = anim.dir === 'front_left' || anim.dir === 'back_left';
    const arr = anim.mode === 'idle' ? (isBack ? f.idle_br : f.idle_fr) : (isBack ? f.walk_br : f.walk_fr);
    animCtx.imageSmoothingEnabled = false;
    animCtx.fillStyle = ui.bg; animCtx.fillRect(0, 0, animCv.width, animCv.height);
    const drawSz = f.size === 96 ? 240 : 288;
    const ox = Math.floor((animCv.width - drawSz) / 2), oy = Math.floor((animCv.height - drawSz) / 2);
    const footRatio = f.fy / f.size;
    if (anim.aoe) {{
      animCtx.fillStyle = 'rgba(225,58,62,0.34)'; animCtx.strokeStyle = 'rgba(255,118,112,0.9)'; animCtx.lineWidth = 2;
      animCtx.beginPath(); animCtx.ellipse(animCv.width/2, oy + drawSz*footRatio, drawSz*0.42, drawSz*0.13, 0, 0, Math.PI*2); animCtx.fill(); animCtx.stroke();
    }}
    animCtx.fillStyle = 'rgba(20,16,28,0.32)';
    animCtx.beginPath(); animCtx.ellipse(animCv.width/2, oy + drawSz*footRatio, drawSz*0.26, drawSz*0.06, 0, 0, Math.PI*2); animCtx.fill();
    const im = getImg(arr[anim.frame % 4]);
    if (im.complete) {{
      animCtx.save();
      if (mirror) {{ animCtx.translate(animCv.width, 0); animCtx.scale(-1, 1); }}
      animCtx.drawImage(im, ox, oy, drawSz, drawSz);
      animCtx.restore();
    }}
  }}
  if (ui.tab === 'scale') {{
    if (ts - lastScaleTs >= 200) {{ lastScaleTs = ts; scaleFi = (scaleFi + 1) % 4; }}
    const b = DATA.bosses[ui.scaleIdx];
    document.getElementById('scaleMeta').textContent = `STAGE ${{b.stage}} · ${{b.ko}} (노멀 ~${{b.normal.h}}px / 대형 하드 ~${{b.hard.h}}px)`;
    drawBossVsParty(scaleCtx, scaleCv.width, scaleCv.height, b, scaleFi, 2);
  }}
  requestAnimationFrame(tick);
}}

renderOverview();
buildScalePills();
rebuildAnimUI();
requestAnimationFrame(tick);
</script>
</body>
</html>
"""
    for tp in [
        REPO_ROOT / "보스_리소스_통합갤러리.html",
        REPO_ROOT / "Boss-Production" / "index.html",
        PART1_ROOT / "index.html",
    ]:
        tp.parent.mkdir(parents=True, exist_ok=True)
        tp.write_text(html, encoding="utf-8")
        print(f"Saved All-6-Stages Mobile+PC Unified Gallery: {tp} ({tp.stat().st_size / 1024:.1f} KB)")


def main():
    PART1_ROOT.mkdir(parents=True, exist_ok=True)
    all_bosses = [load_stage1_record()]

    for meta in NEW_BOSSES:
        slug = meta["slug"]
        n_fr = RAW_DIR / f"{slug}_normal_front.png"
        n_br = RAW_DIR / f"{slug}_normal_back.png"
        h_fr = RAW_DIR / f"{slug}_hard_front.png"
        h_br = RAW_DIR / f"{slug}_hard_back.png"
        for p in (n_fr, n_br, h_fr, h_br):
            if not p.exists():
                raise FileNotFoundError(f"Missing raw image: {p}")

        bdir = REPO_ROOT / "Boss-Production" / f"{meta['folder']}-Sephiria"
        norm = export_boss_form(bdir, "normal", slug, NORM_SZ, NORM_FX, NORM_FY, meta["normH"], meta["normMaxW"], n_fr, n_br, meta)
        hard = export_boss_form(bdir, "hard",   slug, HARD_SZ, HARD_FX, HARD_FY, meta["hardH"], meta["hardMaxW"], h_fr, h_br, meta)
        if slug == "s2_flora":
            s2_tools = bdir / "tools"
            if str(s2_tools) not in sys.path:
                sys.path.insert(0, str(s2_tools))
            import build_flora_hard_dual_layer as fdual
            fdual.main()
            # Reload upgraded dual-layer Idle-4F & Walk-4F composites + manifest into record
            hdir = bdir / "02_hard"
            hard["idle"] = {dk: [Image.open(hdir / "Idle-4F" / "Frames-128px" / f"s2_flora_hard_idle_{dk}_f0{i}.png").convert("RGBA") for i in range(4)] for dk, _, _ in sp.DIRS}
            hard["walk"] = {dk: [Image.open(hdir / "Walk-4F" / "Frames-128px" / f"s2_flora_hard_walk_{dk}_f0{i}.png").convert("RGBA") for i in range(4)] for dk, _, _ in sp.DIRS}
            hard["manifest"] = json.loads((hdir / "manifest.json").read_text(encoding="utf-8"))
        elif slug == "s4_marionette":
            s4_tools = bdir / "tools"
            if str(s4_tools) not in sys.path:
                sys.path.insert(0, str(s4_tools))
            import fix_marionette_back_views as mfix
            mfix.main()
            # Reload fixed Normal (96px) & Hard (128px) 4-Dir base/idle/walk into record
            for fdict, fsub, fpref, fsz in (
                (norm, "01_normal", "s4_marionette_normal", 96),
                (hard, "02_hard",   "s4_marionette_hard",   128),
            ):
                fdir = bdir / fsub
                fdict["base"] = {dk: Image.open(fdir / f"Native-{fsz}px" / f"{fpref}_{dk}.png").convert("RGBA") for dk, _, _ in sp.DIRS}
                fdict["idle"] = {dk: [Image.open(fdir / "Idle-4F" / f"Frames-{fsz}px" / f"{fpref}_idle_{dk}_f0{i}.png").convert("RGBA") for i in range(4)] for dk, _, _ in sp.DIRS}
                fdict["walk"] = {dk: [Image.open(fdir / "Walk-4F" / f"Frames-{fsz}px" / f"{fpref}_walk_{dk}_f0{i}.png").convert("RGBA") for i in range(4)] for dk, _, _ in sp.DIRS}
        all_bosses.append({**meta, "normal": norm, "hard": hard})
        print(f"Exported Stage {meta['stage']} {meta['ko']} -> {bdir}")

    heroes = p4.load_reference_heroes_idle()
    build_all6_master_sheet(all_bosses)
    build_all6_parade_diorama(all_bosses, heroes)
    build_all6_mobile_png(all_bosses)
    build_all6_unified_html(all_bosses, heroes)

    roster_man = {
        "project": "ASTELLA",
        "scope": "Part 1 Stages 1~6 Complete Boss Roster (7 Boss Units x Normal 96px + Enlarged Hard 128px)",
        "styleBasis": "Stage 1 Approved Proposal 4-C (Royal Astral Sephiria Pixel Art)",
        "bosses": [
            {
                "stage": b["stage"], "slug": b["slug"], "ko": b["ko"], "en": b["en"], "arena": b["arena"],
                "normal": b["normal"]["manifest"], "hard": b["hard"]["manifest"],
            }
            for b in all_bosses
        ],
    }
    (PART1_ROOT / "part1_bosses_manifest.json").write_text(json.dumps(roster_man, ensure_ascii=False, indent=2), encoding="utf-8")
    print("DONE! All 6 Stages of Astella Part 1 Bosses built cleanly!")


if __name__ == "__main__":
    main()
