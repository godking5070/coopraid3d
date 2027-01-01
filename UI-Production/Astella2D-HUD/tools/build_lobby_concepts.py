#!/usr/bin/env python3
"""
Astella 2D Multiplayer Lobby UI — M4 vs M5 Finalist Refinements (4A, 4B, 5A, 5B, 5C)
- 4A: M4 Prism Glass Slate (Centered Single Card, S3 Gold Double-Channel Refinement)
- 4B: M4 Low-Profile Wide Slate (Slimmer single card leaving upper sanctuary open)
- 5A: M5 Balanced Dual-Corner (Unified horizon height & gold hairline, 70% open center)
- 5B: M4xM5 Hybrid Bottom Dock (Upper 58% completely open + M4 single-card cohesion at bottom)
- 5C: M5 Open Sanctuary + 4-Hero Standby Preview (Shows how open center hosts live waiting heroes)
Outputs:
  1) Standalone root HTML gallery: UI_대기실_시안5종_갤러리.html
  2) Orca inline visual (<512 KB): astella2d-lobby-m4m5-finalists.html
"""
import base64
import io
import json
import os
from PIL import Image

REPO_ROOT = r"C:\Users\godki\orca\workspaces\Astella\UI-Reasource"
CHAR_ROOT = r"C:\Users\godki\orca\workspaces\Astella\Character-resource\Character-Production\Playable12-Sephiria-Tiny"
MAP_ROOT = r"C:\Users\godki\orca\workspaces\Astella\map-reasource\Map-Production\Part1-1920x1080-Square75-StyleA"
SVG_ROOT = os.path.join(REPO_ROOT, "UI-Production", "Astella2D-HUD", "Icons", "SVG")
CHAT_SCRATCH = r"C:\Users\godki\AppData\Roaming\orca\chat-scratch\075b528a150744c610725d66b79fa975"

ROLE_META = {
    "tank":   {"ko": "수호", "color": "#6ac2ff", "glow": "rgba(106,194,255,0.36)"},
    "healer": {"ko": "치유", "color": "#62eba6", "glow": "rgba(98,235,166,0.36)"},
    "melee":  {"ko": "근접", "color": "#ff8292", "glow": "rgba(255,130,146,0.36)"},
    "ranged": {"ko": "원거리", "color": "#ffbe6e", "glow": "rgba(255,190,110,0.36)"},
    "caster": {"ko": "마법", "color": "#c69cff", "glow": "rgba(198,156,255,0.36)"},
}

ROSTER = [
    {"slug": "01_guardian", "key": "guardian", "ko": "수호기사", "roleKey": "tank", "hp": 1800,
     "weapon": "성검 · 대형 방패", "desc": "어그로를 고정하고 파티 전체를 방벽으로 지킵니다.",
     "skLine": "Q 수호 강타 · E 결속의 방벽 · F 카운터 · R 여명의 성역",
     "spriteType": "party8_single",
     "spritePath": r"BossMatched-5Concepts\03_compact_chunky_34px\Animations\Idle\front_right\guardian_c_idle_front_right_f00.png"},
    {"slug": "02_lance_knight", "key": "lance", "ko": "랜스 창기사", "roleKey": "tank", "hp": 1760,
     "weapon": "성전 랜스 · 방패", "desc": "고속 돌진과 관통 반격으로 보스 정면을 압박합니다.",
     "skLine": "Q 돌격 관통창 · E 강철 수호진 · F 반격 · R 기마 돌진",
     "spriteType": "party8_strip",
     "spritePath": r"BossMatched-37px-Party8\02_lance_knight\Animations\Idle\02_lance_knight_idle_front_right_8f.png"},
    {"slug": "03_hammer_knight", "key": "hammer", "ko": "성전 망치 기사", "roleKey": "tank", "hp": 1850,
     "weapon": "성전 대망치", "desc": "강력한 충격파로 무력화 게이지를 빠르게 분쇄합니다.",
     "skLine": "Q 성광 분쇄타 · E 부동의 서약 · F 지진 반격 · R 대철퇴",
     "spriteType": "tiny24",
     "spritePath": r"03_hammer_knight\Idle-4F\Frames-24px\03_hammer_knight_tiny_front_right_f00.png"},
    {"slug": "04_chronomancer", "key": "chrono", "ko": "시간술사", "roleKey": "healer", "hp": 1280,
     "weapon": "황금 회중시계", "desc": "시간 역행과 가속 성역으로 체력과 쿨타임을 지원합니다.",
     "skLine": "Q 시간 되감기 · E 가속 시계탑 · F 시간 차단 · R 회귀 성역",
     "spriteType": "party8_strip",
     "spritePath": r"BossMatched-37px-Party8\04_chronomancer\Animations\Idle\04_chronomancer_idle_front_right_8f.png"},
    {"slug": "05_bard", "key": "bard", "ko": "음유시인", "roleKey": "healer", "hp": 1260,
     "weapon": "별꽃 황금 하프", "desc": "선율로 아군 공격력을 증폭하고 보호막을 부여합니다.",
     "skLine": "Q 별빛 소나타 · E 용맹의 합주 · F 차단 · R 대교향곡",
     "spriteType": "party8_strip",
     "spritePath": r"BossMatched-37px-Party8\05_bard\Animations\Idle\05_bard_idle_front_right_8f.png"},
    {"slug": "06_alchemist", "key": "alchemist", "ko": "연금술사", "roleKey": "healer", "hp": 1300,
     "weapon": "연금 플라스크", "desc": "치유 비약과 정화 안개로 위기의 아군을 구원합니다.",
     "skLine": "Q 회복 비약 · E 정화 안개 · F 결정 파열 · R 현자의 성수",
     "spriteType": "tiny24",
     "spritePath": r"06_alchemist\Idle-4F\Frames-24px\06_alchemist_tiny_front_right_f00.png"},
    {"slug": "07_dual_blade", "key": "dual", "ko": "쌍검 암살자", "roleKey": "melee", "hp": 1320,
     "weapon": "자수정 쌍검", "desc": "순간 이동과 백어택 연격으로 후방을 치명타로 베어냅니다.",
     "skLine": "Q 배후 습격 · E 환영 분신 · F 교차 베기 · R 천검난무",
     "spriteType": "party8_strip",
     "spritePath": r"BossMatched-37px-Party8\07_dual_blade\Animations\Idle\07_dual_blade_idle_front_left_8f.png"},
    {"slug": "08_dragon_lancer", "key": "dragon", "ko": "용창사", "roleKey": "melee", "hp": 1400,
     "weapon": "청룡 장창", "desc": "긴 리치의 용창과 강하 일격으로 안정적 근접 폭딜을 넣습니다.",
     "skLine": "Q 승룡 관통격 · E 용린 각성 · F 창끝 역격 · R 백룡 강하",
     "spriteType": "party8_strip",
     "spritePath": r"BossMatched-37px-Party8\08_dragon_lancer\Animations\Idle\08_dragon_lancer_idle_front_left_8f.png"},
    {"slug": "09_forest_archer", "key": "archer", "ko": "숲의 궁수", "roleKey": "ranged", "hp": 1240,
     "weapon": "황금 잎 장궁", "desc": "기동 사격과 차지 화살로 원거리에서 약점을 꿰뚫습니다.",
     "skLine": "Q 관통 차지샷 · E 바람 도약 · F 충격 화살 · R 화살비",
     "spriteType": "tiny24",
     "spritePath": r"09_forest_archer\Idle-4F\Frames-24px\09_forest_archer_tiny_front_right_f00.png"},
    {"slug": "10_machinist", "key": "machinist", "ko": "기공사", "roleKey": "ranged", "hp": 1280,
     "weapon": "마도 핸드캐논", "desc": "탄창 과충전과 궤도 포격으로 폭발적 화력을 투사합니다.",
     "skLine": "Q 유탄 포격 · E 오버클럭 · F 충격파 · R 궤도 포격",
     "spriteType": "tiny24",
     "spritePath": r"10_machinist\Idle-4F\Frames-24px\10_machinist_tiny_front_right_f00.png"},
    {"slug": "11_nebula_mage", "key": "nebula", "ko": "성운술사", "roleKey": "caster", "hp": 1200,
     "weapon": "천구의 아스트롤라베", "desc": "성운 혼천의로 광역 별빛 폭격과 시너지를 제공합니다.",
     "skLine": "Q 유성우 · E 별자리 증폭 · F 성광 차단 · R 초신성",
     "spriteType": "party8_strip",
     "spritePath": r"BossMatched-37px-Party8\11_nebula_mage\Animations\Idle\11_nebula_mage_idle_front_left_8f.png"},
    {"slug": "12_causality_mage", "key": "causality", "ko": "인과술사", "roleKey": "caster", "hp": 1220,
     "weapon": "인과의 시계 고리", "desc": "인과율 표식을 축적해 한 번에 폭발시키는 설계 캐스터입니다.",
     "skLine": "Q 운명의 균열 · E 인과 각인 · F 단절파 · R 종말의 심판",
     "spriteType": "party8_strip",
     "spritePath": r"BossMatched-37px-Party8\12_causality_mage\Animations\Idle\12_causality_mage_idle_front_left_8f.png"},
]

STAGES = [
    {"id": "stage1", "num": "Stage 1", "place": "마을 광장",
     "mapRel": r"UHD-4K\01_stage1_village_square_4608x2592.png", "crop": (1080, 608, 3528, 1984)},
    {"id": "stage2", "num": "Stage 2", "place": "태엽 온실",
     "mapRel": r"Native-1920x1080\02_stage2_glasshouse.png", "crop": (420, 236, 1500, 844)},
    {"id": "stage3", "num": "Stage 3", "place": "종탑 성당",
     "mapRel": r"Native-1920x1080\03_stage3_bell_tower.png", "crop": (420, 236, 1500, 844)},
]


def load_sprite_b64(c):
    full = os.path.join(CHAR_ROOT, c["spritePath"])
    im = Image.open(full).convert("RGBA")
    if c["spriteType"] == "party8_strip":
        im = im.crop((0, 0, im.size[0] // 8, im.size[1]))
    bbox = im.getbbox()
    bw, bh = bbox[2] - bbox[0], bbox[3] - bbox[1]
    crop = im.crop(bbox)
    size = 48 if c["spriteType"] != "tiny24" else 28
    canvas = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    canvas.alpha_composite(crop, ((size - bw) // 2, (size - 3) - bh))
    buf = io.BytesIO()
    canvas.save(buf, format="PNG", optimize=True)
    return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode("ascii")


def load_map_webp(rel_path, crop_box, out_size=(800, 450), quality=75):
    full = os.path.join(MAP_ROOT, rel_path)
    im = Image.open(full).convert("RGB").crop(crop_box).resize(out_size, Image.LANCZOS)
    buf = io.BytesIO()
    im.save(buf, format="WEBP", quality=quality, method=6)
    return "data:image/webp;base64," + base64.b64encode(buf.getvalue()).decode("ascii")


def load_svg_style(style_name):
    out = {}
    d = os.path.join(SVG_ROOT, style_name)
    for c in ROSTER:
        p = os.path.join(d, f"{c['slug']}.svg")
        with open(p, "r", encoding="utf-8") as f:
            txt = f.read()
        out[c["slug"]] = " ".join(l.strip() for l in txt.splitlines() if l.strip() and not l.strip().startswith("<!--"))
    return out


def pack_assets(map_size=(800, 450), map_q=75):
    icons = {"s3": load_svg_style("prism_sq_g2"), "pure": load_svg_style("pure_symbol")}
    maps = {s["id"]: load_map_webp(s["mapRel"], s["crop"], map_size, map_q) for s in STAGES}
    sprites = {c["slug"]: load_sprite_b64(c) for c in ROSTER}
    roster = []
    for c in ROSTER:
        rm = ROLE_META[c["roleKey"]]
        roster.append({
            "slug": c["slug"], "key": c["key"], "ko": c["ko"],
            "roleKey": c["roleKey"], "roleKo": rm["ko"],
            "roleCol": rm["color"], "roleGlow": rm["glow"],
            "hp": c["hp"], "weapon": c["weapon"], "desc": c["desc"], "skLine": c["skLine"],
        })
    stages = [{"id": s["id"], "num": s["num"], "place": s["place"]} for s in STAGES]
    return {"roster": roster, "stages": stages, "icons": icons, "maps": maps, "sprites": sprites}


def render_html(assets, mode="standalone"):
    is_orca = (mode == "orca")
    data_json = json.dumps(assets, ensure_ascii=False)

    shell_css = """
  html, body {
    margin: 0; padding: 0;
    background: var(--background, #0d1018);
    color: var(--foreground, #eef2fb);
    font-family: 'Noto Sans KR', var(--font-sans, system-ui, sans-serif);
    font-size: 13px; line-height: 1.45;
  }
  .wrap { width: 100%; }
  .top-head {
    display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 8px;
    padding: 9px 13px; margin-bottom: 8px;
    background: var(--card, #141926); border: 1px solid var(--border, #283148);
    border-radius: var(--radius, 8px);
  }
  .top-title { font-size: 14px; font-weight: 800; color: var(--foreground, #fff); }
  .top-sub { font-size: 11.5px; color: var(--muted-foreground, #9aa6c0); margin-top: 2px; }
  .bar { display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 6px; margin-bottom: 8px; }
  .grp { display: flex; flex-wrap: wrap; gap: 5px; align-items: center; }
  .btn {
    appearance: none; border: 1px solid var(--border, #283148);
    background: var(--card, #141926); color: var(--card-foreground, #dbe3f5);
    border-radius: var(--radius, 6px); padding: 5px 10px;
    font-family: inherit; font-size: 11.5px; font-weight: 700; cursor: pointer;
    transition: background .12s, border-color .12s, color .12s;
  }
  .btn:hover { background: var(--accent, #212a3f); color: var(--accent-foreground, #fff); }
  .btn.active { background: var(--primary, #a894ff); color: var(--primary-foreground, #101320); border-color: var(--primary, #a894ff); }
  .btn.sub-on { border-color: var(--primary, #a894ff); background: var(--accent, #212a3f); color: var(--accent-foreground, #fff); }
  .concept-note {
    margin-top: 8px; padding: 9px 12px;
    background: var(--card, #141926); border: 1px solid var(--border, #283148);
    border-radius: var(--radius, 8px);
    display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 8px;
    font-size: 12px; color: var(--muted-foreground, #9aa6c0);
  }
  .concept-note strong { color: var(--foreground, #fff); }
""" if is_orca else """
  html, body {
    margin: 0; padding: 0; background: #0a0d16; color: #eef2fb;
    font-family: 'Noto Sans KR', system-ui, sans-serif; font-size: 14px; line-height: 1.48;
  }
  .wrap { max-width: 1380px; margin: 0 auto; padding: 20px 22px 48px; }
  .top-head {
    display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 12px;
    padding: 15px 18px; margin-bottom: 12px;
    background: linear-gradient(135deg, #131a2e, #1a2038);
    border: 1px solid rgba(223,197,138,0.28); border-radius: 10px;
  }
  .top-title { font-size: 18px; font-weight: 900; color: #fff; }
  .top-sub { font-size: 12.5px; color: #a7b4cf; margin-top: 3px; }
  .bar { display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 8px; margin-bottom: 10px; }
  .grp { display: flex; flex-wrap: wrap; gap: 6px; align-items: center; }
  .btn {
    appearance: none; border: 1px solid rgba(255,255,255,0.14);
    background: #151c2f; color: #dce4f7;
    border-radius: 7px; padding: 6px 12px;
    font-family: inherit; font-size: 12px; font-weight: 700; cursor: pointer;
    transition: background .12s, border-color .12s;
  }
  .btn:hover { background: #1e2842; color: #fff; }
  .btn.active { background: #dfc280; color: #111420; border-color: #fff3cf; }
  .btn.sub-on { border-color: #8ee2ff; background: rgba(114,198,255,0.15); color: #eef9ff; }
  .concept-note {
    margin-top: 12px; padding: 11px 15px;
    background: #13192b; border: 1px solid rgba(255,255,255,0.1); border-radius: 9px;
    display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 10px;
    font-size: 12.5px; color: #a7b4cf;
  }
  .concept-note strong { color: #f6e0a4; }
"""

    html = f"""<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>ASTELLA 2D — 대기실 최종 후보 M4 vs M5 정밀 비교 5종</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@400;500;700;800;900&display=swap" rel="stylesheet">
<style>
  *, *::before, *::after {{ box-sizing: border-box; }}
{shell_css}

  /* =====================================================================
     16:9 VIEWPORT — M4 & M5 FINALIST REFINEMENTS
     ===================================================================== */
  .viewport {{
    position: relative; width: 100%; aspect-ratio: 16 / 9;
    background: #0a0c16; border-radius: var(--radius, 8px);
    overflow: hidden; border: 1px solid rgba(223,197,138,0.26);
    container-type: inline-size; user-select: none;
    box-shadow: 0 18px 44px rgba(0,0,0,0.48);
    font-family: 'Noto Sans KR', system-ui, sans-serif;
    color: #f8f6f0; word-break: keep-all;
  }}
  .vp-bg {{
    position: absolute; inset: 0; width: 100%; height: 100%;
    object-fit: cover; display: block;
    filter: saturate(0.88) brightness(0.58) contrast(1.04);
    transform: scale(1.015);
  }}
  .vp-bg.standby {{ filter: saturate(0.95) brightness(0.66) contrast(1.04); }}
  .vp-tint {{
    position: absolute; inset: 0; pointer-events: none;
    background:
      radial-gradient(ellipse at 50% 44%, rgba(20,18,38,0.10) 0%, rgba(8,10,20,0.68) 84%),
      linear-gradient(180deg, rgba(7,9,18,0.60) 0%, rgba(7,9,18,0.04) 22%, rgba(7,9,18,0.08) 70%, rgba(7,9,18,0.78) 100%);
  }}
  .stage-root {{
    position: absolute; inset: 0; z-index: 2;
    display: flex; flex-direction: column; justify-content: space-between;
    padding: clamp(16px, 2.2cqw, 28px) clamp(20px, 2.8cqw, 38px);
  }}
  .num {{ font-variant-numeric: tabular-nums; }}
  .px {{ image-rendering: pixelated; image-rendering: crisp-edges; }}
  .ts {{ text-shadow: 0 1px 4px rgba(0,0,0,0.92), 0 0 10px rgba(0,0,0,0.55); }}
  .ico {{
    display: inline-flex; align-items: center; justify-content: center; flex-shrink: 0;
    filter: drop-shadow(0 3px 8px rgba(0,0,0,0.72));
  }}
  .ico svg {{ width: 100%; height: 100%; display: block; }}

  /* S3 Champagne-Gold Double-Channel Slate Primitive */
  .s3-slate {{
    padding: 1.05px;
    background: linear-gradient(135deg, rgba(255,245,214,0.82) 0%, rgba(217,190,130,0.44) 44%, rgba(126,98,54,0.28) 74%, rgba(232,206,142,0.68) 100%);
    clip-path: polygon(var(--c, 12px) 0, 100% 0, 100% calc(100% - var(--c, 12px)), calc(100% - var(--c, 12px)) 100%, 0 100%, 0 var(--c, 12px));
    filter: drop-shadow(0 16px 34px rgba(2,5,14,0.74));
  }}
  .s3-ch {{
    width: 100%; height: 100%; padding: 1.1px; background: #0a0e1d; clip-path: inherit;
  }}
  .s3-in {{
    width: 100%; height: 100%;
    background: linear-gradient(180deg, rgba(14,18,34,0.88) 0%, rgba(9,12,24,0.92) 100%);
    backdrop-filter: blur(12px); -webkit-backdrop-filter: blur(12px);
    clip-path: inherit; position: relative;
  }}
  .s3-in.airy {{
    background: linear-gradient(180deg, rgba(13,17,32,0.76) 0%, rgba(9,12,24,0.84) 100%);
  }}

  /* Top Edge Bar */
  .min-top {{ display: flex; align-items: center; justify-content: space-between; gap: 12px; flex-shrink: 0; }}
  .brand-min {{ display: flex; align-items: baseline; gap: clamp(8px, 1.1cqw, 14px); }}
  .brand-min h2 {{
    margin: 0; font-size: clamp(14px, 1.8cqw, 22px); font-weight: 900; letter-spacing: 0.06em;
    color: #fffdf8; text-shadow: 0 2px 8px rgba(0,0,0,0.9);
  }}
  .brand-min h2 em {{ font-style: normal; color: #f6df9e; }}
  .brand-sub {{
    font-size: clamp(8.5px, 0.95cqw, 11.5px); font-weight: 600; color: rgba(218,226,245,0.80);
    display: inline-flex; align-items: center; gap: 7px;
  }}

  /* Clean Stage Pill */
  .st-pill {{
    display: inline-flex; align-items: center; gap: clamp(8px, 1.1cqw, 14px);
    padding: clamp(4px, 0.52cqw, 7px) clamp(8px, 1cqw, 13px);
    background: rgba(10,13,24,0.60); backdrop-filter: blur(8px); -webkit-backdrop-filter: blur(8px);
    border: 1px solid rgba(226,204,148,0.34);
    clip-path: polygon(6px 0, 100% 0, 100% calc(100% - 6px), calc(100% - 6px) 100%, 0 100%, 0 6px);
  }}
  .st-pill-txt {{
    font-size: clamp(10px, 1.16cqw, 14px); font-weight: 800; color: #fffdf8;
    min-width: clamp(108px, 13cqw, 164px); text-align: center;
  }}
  .st-pill-txt em {{ font-style: normal; color: #f6df9e; }}
  .arr-min {{
    appearance: none; background: transparent; border: none; color: #e8cfa0;
    font-size: clamp(10px, 1.1cqw, 13px); font-weight: 900; cursor: pointer; padding: 1px 4px;
    opacity: 0.82; transition: opacity .12s, transform .12s;
  }}
  .arr-min:hover {{ opacity: 1; transform: scale(1.12); color: #fff; }}

  .ghost-btn {{
    appearance: none; background: rgba(10,13,24,0.48); border: 1px solid rgba(255,255,255,0.20);
    color: rgba(235,240,252,0.88); font-family: inherit; font-size: clamp(8.5px, 0.95cqw, 11.5px);
    font-weight: 700; padding: clamp(4px, 0.52cqw, 7px) clamp(10px, 1.2cqw, 15px); cursor: pointer;
    clip-path: polygon(5px 0, 100% 0, 100% calc(100% - 5px), calc(100% - 5px) 100%, 0 100%, 0 5px);
    transition: background .12s, border-color .12s, color .12s;
  }}
  .ghost-btn:hover {{ background: rgba(180,52,74,0.40); border-color: rgba(255,142,158,0.65); color: #fff; }}

  /* Primary Start CTA */
  .start-cta {{
    appearance: none; border: none; cursor: pointer; font-family: inherit; width: 100%;
    padding: clamp(9px, 1.1cqw, 14px) clamp(16px, 2cqw, 26px);
    background: linear-gradient(135deg, #fff2c4 0%, #e5be68 48%, #b98a36 100%);
    color: #161006; font-size: clamp(11px, 1.28cqw, 15.5px); font-weight: 900;
    letter-spacing: -0.01em; white-space: nowrap;
    clip-path: polygon(9px 0, 100% 0, 100% calc(100% - 9px), calc(100% - 9px) 100%, 0 100%, 0 9px);
    box-shadow: 0 6px 20px rgba(229,190,104,0.32);
    transition: transform .12s, filter .12s;
  }}
  .start-cta:hover {{ filter: brightness(1.06); transform: translateY(-1px); }}
  .start-cta.emerald {{
    background: linear-gradient(135deg, #42dc94 0%, #24a86e 56%, #187a4e 100%);
    color: #071910; box-shadow: 0 6px 20px rgba(56,214,140,0.28);
  }}
  .start-cta.wait {{
    background: rgba(24,30,48,0.82); color: #8c98b5; box-shadow: none; cursor: not-allowed;
    border: 1px solid rgba(255,255,255,0.12);
  }}
  .start-cta.wait:hover {{ transform: none; filter: none; }}

  /* Symbol Selector Buttons */
  .sym-btn {{
    appearance: none; background: transparent; border: none; padding: 3px; cursor: pointer;
    position: relative; display: flex; flex-direction: column; align-items: center; gap: 3px;
    transition: transform .12s, opacity .12s;
  }}
  .sym-btn:hover {{ transform: translateY(-2.5px); }}
  .sym-btn.locked {{ opacity: 0.34; cursor: not-allowed; }}
  .sym-btn.locked:hover {{ transform: none; }}
  .sym-btn.sel {{ transform: translateY(-3px); }}
  .sym-btn.sel .ico {{ filter: drop-shadow(0 0 10px rgba(246,214,132,0.78)) drop-shadow(0 4px 8px rgba(0,0,0,0.85)); }}
  .sym-btn.sel::after {{
    content: ""; width: 68%; height: 2px; border-radius: 2px;
    background: linear-gradient(90deg, transparent, #ffe8a3, transparent);
    box-shadow: 0 0 6px #ffe8a3;
  }}
  .sym-lk {{
    position: absolute; top: 0; right: 0;
    font-size: clamp(7px, 0.78cqw, 9px); font-weight: 900; color: #ff9ab2;
    background: rgba(10,12,24,0.94); padding: 0 3.5px; border-radius: 2px;
  }}

  /* Ready Status Dots & Party Lines */
  .dot-ok {{ width: 6.5px; height: 6.5px; border-radius: 50%; background: #5ce6a0; box-shadow: 0 0 6px rgba(92,230,160,0.9); flex-shrink: 0; }}
  .dot-wait {{ width: 6.5px; height: 6.5px; border-radius: 50%; background: rgba(255,255,255,0.26); flex-shrink: 0; }}
  .p-line {{ display: flex; align-items: center; gap: 9px; padding: 2px 0; }}
  .p-line .ico {{ width: clamp(23px, 2.55cqw, 31px); height: clamp(23px, 2.55cqw, 31px); }}
  .p-tag {{
    font-size: clamp(7.2px, 0.8cqw, 9.5px); font-weight: 800; padding: 1.5px 6px; border-radius: 2.5px; white-space: nowrap;
  }}
  .p-tag.host {{ color: #ffe8a3; background: rgba(246,214,132,0.14); border: 1px solid rgba(246,214,132,0.42); }}
  .p-tag.ok   {{ color: #6ef0ad; background: rgba(68,216,142,0.12); border: 1px solid rgba(92,230,160,0.36); }}
  .p-tag.open {{ color: #909cb8; background: rgba(255,255,255,0.05); border: 1px dashed rgba(255,255,255,0.2); }}

  /* Clean Inline Keycap Skills */
  .sk-mini {{ display: flex; flex-wrap: wrap; gap: 5px; margin-top: 2px; }}
  .sk-mini span {{
    font-size: clamp(7.4px, 0.84cqw, 10px); color: #dce6fa; font-weight: 600;
    background: rgba(255,255,255,0.05); border: 1px solid rgba(217,190,130,0.22);
    padding: 1.5px 6px; border-radius: 2.5px;
  }}
  .sk-mini b {{ color: #f6df9e; margin-right: 3px; font-weight: 800; }}

  .sec-k {{
    font-size: clamp(8px, 0.88cqw, 10.5px); font-weight: 800; color: #f6df9e;
    letter-spacing: 0.04em; display: flex; align-items: center; justify-content: space-between;
  }}
  .sec-k span {{ color: rgba(182,196,226,0.72); font-weight: 600; letter-spacing: 0; }}

  /* =====================================================================
     4A — M4 PRISM GLASS SLATE (CENTERED S3 REFINED)
     ===================================================================== */
  .c4-wrap {{ flex: 1; display: flex; align-items: center; justify-content: center; }}
  .c4a-slate {{ width: clamp(540px, 66cqw, 840px); --c: 12px; }}
  .c4a-in {{
    padding: clamp(16px, 2cqw, 26px) clamp(18px, 2.4cqw, 30px);
    display: flex; flex-direction: column; gap: clamp(14px, 1.8cqw, 22px);
  }}
  .c4-head {{
    display: flex; align-items: center; justify-content: space-between;
    padding-bottom: clamp(10px, 1.2cqw, 14px);
    border-bottom: 1px solid rgba(246,223,158,0.18);
  }}
  .c4-cols {{ display: grid; grid-template-columns: 1.18fr 0.82fr; gap: clamp(18px, 2.4cqw, 30px); align-items: stretch; }}
  .c4-left {{ display: flex; flex-direction: column; justify-content: space-between; gap: 14px; }}
  .grid-6x2 {{ display: grid; grid-template-columns: repeat(6, 1fr); gap: clamp(6px, 0.85cqw, 11px); }}
  .grid-6x2 .ico {{ width: clamp(32px, 3.8cqw, 46px); height: clamp(32px, 3.8cqw, 46px); }}
  .c4-right {{
    padding-left: clamp(16px, 2.2cqw, 28px);
    border-left: 1px solid rgba(255,255,255,0.10);
    display: flex; flex-direction: column; justify-content: space-between; gap: 14px;
  }}

  /* =====================================================================
     4B — M4 LOW-PROFILE SLIM SLATE (MORE UPPER SANCTUARY BREATHING AIR)
     ===================================================================== */
  .c4b-wrap {{ flex: 1; display: flex; align-items: flex-end; justify-content: center; padding-bottom: clamp(16px, 2.8cqw, 36px); }}
  .c4b-slate {{ width: clamp(600px, 76cqw, 960px); --c: 11px; }}
  .c4b-in {{
    padding: clamp(14px, 1.7cqw, 22px) clamp(18px, 2.2cqw, 28px);
    display: grid; grid-template-columns: 1.24fr 0.76fr; gap: clamp(18px, 2.4cqw, 30px); align-items: center;
  }}
  .c4b-grid {{ display: grid; grid-template-columns: repeat(6, 1fr); gap: clamp(6px, 0.8cqw, 10px); }}
  .c4b-grid .ico {{ width: clamp(30px, 3.6cqw, 44px); height: clamp(30px, 3.6cqw, 44px); }}

  /* =====================================================================
     5A — M5 BALANCED DUAL-CORNER (UNIFIED HORIZON HEIGHT, 70% OPEN!)
     ===================================================================== */
  .c5-bot {{ display: flex; align-items: stretch; justify-content: space-between; gap: 20px; }}
  .c5-shelf-l {{ width: clamp(320px, 40cqw, 500px); --c: 10px; }}
  .c5-shelf-r {{ width: clamp(235px, 27.5cqw, 350px); --c: 10px; }}
  .c5-in {{
    height: 100%; padding: clamp(12px, 1.5cqw, 18px) clamp(14px, 1.7cqw, 21px);
    display: flex; flex-direction: column; justify-content: space-between; gap: 10px;
  }}
  .c5-grid {{ display: grid; grid-template-columns: repeat(6, 1fr); gap: clamp(5px, 0.75cqw, 9px); }}
  .c5-grid .ico {{ width: clamp(30px, 3.5cqw, 43px); height: clamp(30px, 3.5cqw, 43px); }}

  /* =====================================================================
     5B — M4xM5 HYBRID BOTTOM DOCK (UPPER 58% OPEN + ONE UNIFIED DOCK)
     ===================================================================== */
  .c5b-wrap {{ display: flex; justify-content: center; }}
  .c5b-dock {{ width: clamp(640px, 82cqw, 1040px); --c: 11px; }}
  .c5b-in {{
    padding: clamp(12px, 1.5cqw, 19px) clamp(16px, 2cqw, 26px);
    display: grid; grid-template-columns: 1.25fr 0.85fr 0.56fr; gap: clamp(14px, 2cqw, 26px); align-items: center;
  }}
  .c5b-mid {{
    padding-left: clamp(14px, 1.8cqw, 22px); border-left: 1px solid rgba(255,255,255,0.10);
    display: flex; flex-direction: column; gap: 6px;
  }}
  .c5b-act {{
    display: flex; flex-direction: column; align-items: stretch; justify-content: center; gap: 8px;
  }}

  /* =====================================================================
     5C — M5 OPEN CENTER + 4-HERO STANDBY PREVIEW (WORLD FLOOR READY!)
     ===================================================================== */
  .standby-floor {{
    flex: 1; display: flex; align-items: center; justify-content: center;
    padding-bottom: clamp(4px, 1cqw, 14px);
  }}
  .standby-squad {{
    display: flex; align-items: flex-end; justify-content: center; gap: clamp(24px, 4.4cqw, 58px);
  }}
  .st-hero {{
    display: flex; flex-direction: column; align-items: center; gap: 5px;
  }}
  .st-hero.mid {{ transform: translateY(-10%); }}
  .st-ring-box {{
    position: relative; width: clamp(62px, 7.6cqw, 92px); height: clamp(62px, 7.6cqw, 92px);
    display: flex; align-items: flex-end; justify-content: center;
  }}
  .st-ring-box::before {{
    content: ""; position: absolute; bottom: 0; left: 50%; transform: translateX(-50%);
    width: 74%; height: 22%; border-radius: 50%;
    background: radial-gradient(ellipse, var(--rg, rgba(106,194,255,0.42)), transparent 72%);
    border: 1.5px solid var(--rc, #6ac2ff);
    box-shadow: 0 0 12px var(--rg, rgba(106,194,255,0.45));
  }}
  .st-ring-box img {{ width: 88%; height: 88%; object-fit: contain; position: relative; z-index: 1; filter: drop-shadow(0 4px 6px rgba(0,0,0,0.88)); }}
  .st-lbl {{
    font-size: clamp(8.5px, 0.96cqw, 11.5px); font-weight: 800; color: #fffdf8;
    display: flex; align-items: center; gap: 4px;
  }}
</style>
</head>
<body>
<div class="wrap">
  <div class="top-head">
    <div>
      <div class="top-title">ASTELLA 2D · 최종 후보 M4 vs M5 정밀 비교 5종 (4A · 4B · 5A · 5B · 5C)</div>
      <div class="top-sub">M4(중앙 1장 집중형)와 M5(중앙 70% 개방 양코너형), 그리고 둘의 장점을 합친 하이브리드(5B)와 중앙 캐릭터 대기 확장안(5C)을 비교해 보세요.</div>
    </div>
    <div class="grp">
      <button type="button" class="btn" id="symStyleBtn"></button>
      <button type="button" class="btn" id="readyToggleBtn"></button>
      <button type="button" class="btn" id="stageQuickBtn"></button>
    </div>
  </div>

  <div class="bar">
    <div class="grp" id="conceptTabs"></div>
  </div>

  <div class="viewport">
    <img class="vp-bg" id="vpBg" alt="Lobby Map">
    <div class="vp-tint"></div>
    <div class="stage-root" id="stageRoot"></div>
  </div>

  <div class="concept-note" id="conceptNote"></div>
</div>

<script>
const A = {data_json};

const CONCEPTS = [
  {{ id: '4A', label: '4A. M4 정통 중앙 카드 (추천)', desc: 'M4를 S3 샴페인 골드 이중 채널 프레임으로 완성한 정통형입니다. 시선 이동 없이 한 장의 떠 있는 카드 안에서 모든 조작을 끝낼 수 있습니다.' }},
  {{ id: '4B', label: '4B. M4 로우 슬림 카드', desc: 'M4의 1장 응집력은 유지하면서 카드를 아래로 슬림하게 낮춰, 위쪽 성소 광장의 개방감을 훨씬 넓힌 절충안입니다.' }},
  {{ id: '5A', label: '5A. M5 균형 양코너 (여백 70%)', desc: 'M5의 양 하단 패널 높이와 S3 골드 라인을 정확히 맞춰 단절감을 없애고, 화면 중앙 70%를 완전히 열어둔 완성형입니다.' }},
  {{ id: '5B', label: '5B. M4×M5 하단 통합 독 (하이브리드)', desc: 'M5처럼 위쪽·중앙 60%를 완전히 비워두면서, 하단 UI는 M4처럼 한 덩어리 슬림 독으로 깔끔하게 묶은 하이브리드 시안입니다.' }},
  {{ id: '5C', label: '5C. M5 오픈 코너 + 중앙 4인 대기', desc: 'M5(5A)의 열린 중앙 성소 바닥에 실제 선택된 4인 캐릭터가 나란히 서서 대기하는 확장 모습입니다. 향후 캐릭터 대기 연출을 넣을 때 가장 빛납니다.' }}
];

const BY_KEY = Object.fromEntries(A.roster.map(c => [c.key, c]));

let conceptId = '4A';
let symStyle = 's3';
let stageIdx = 0;
let myKey = 'guardian';
let fullParty = true;
const otherPicks = {{ P2: 'chrono', P3: 'dragon', P4: 'nebula' }};

function ico(slug) {{ return A.icons[symStyle][slug]; }}

function getLockedMap() {{
  const m = {{}};
  m[otherPicks.P2] = 'P2';
  m[otherPicks.P3] = 'P3';
  if (fullParty) m[otherPicks.P4] = 'P4';
  return m;
}}

function getPartySlots() {{
  const slots = [
    {{ slot: 'P1', name: '★ 방장', host: true, ready: true, char: BY_KEY[myKey] }},
    {{ slot: 'P2', name: `${{BY_KEY[otherPicks.P2].ko}}(P2)`, host: false, ready: true, char: BY_KEY[otherPicks.P2] }},
    {{ slot: 'P3', name: `${{BY_KEY[otherPicks.P3].ko}}(P3)`, host: false, ready: true, char: BY_KEY[otherPicks.P3] }},
  ];
  if (fullParty) slots.push({{ slot: 'P4', name: `${{BY_KEY[otherPicks.P4].ko}}(P4)`, host: false, ready: true, char: BY_KEY[otherPicks.P4] }});
  else slots.push({{ slot: 'P4', name: '빈 슬롯', host: false, ready: false, char: null }});
  return slots;
}}

function stagePillHtml(st) {{
  return `
  <div class="st-pill">
    <button type="button" class="arr-min" data-st-dir="-1">◀</button>
    <div class="st-pill-txt">${{st.num}} · <em>${{st.place}}</em></div>
    <button type="button" class="arr-min" data-st-dir="1">▶</button>
  </div>`;
}}

function topBarHtml(st) {{
  const cnt = fullParty ? 4 : 3;
  return `
  <div class="min-top">
    <div class="brand-min">
      <h2><em>ASTELLA</em></h2>
      <span class="brand-sub num">
        <span style="color:#ffe8a3;font-weight:800">★ 방장</span>
        <span>·</span>
        <span>127.0.0.1:27720</span>
        <span>·</span>
        <span style="color:#fff;font-weight:800">${{cnt}}/4</span>
      </span>
    </div>
    <div style="display:flex;align-items:center;gap:clamp(8px,1cqw,14px)">
      ${{stagePillHtml(st)}}
      <button type="button" class="ghost-btn">방 나가기</button>
    </div>
  </div>`;
}}

function symButtonsHtml(locked) {{
  return A.roster.map(c => {{
    const isSel = c.key === myKey;
    const lk = locked[c.key];
    return `
    <button type="button" class="sym-btn ${{isSel ? 'sel' : ''}} ${{lk ? 'locked' : ''}}" data-pick="${{c.key}}" title="${{c.ko}} (${{c.roleKo}})">
      <span class="ico">${{ico(c.slug)}}</span>
      ${{lk ? `<span class="sym-lk">${{lk}}</span>` : ''}}
    </button>`;
  }}).join('');
}}

function skPillsHtml(me) {{
  return `<div class="sk-mini">${{me.skLine.split(' · ').map(s => {{
    const [k, ...rest] = s.split(' ');
    return `<span><b>${{k}}</b>${{rest.join(' ')}}</span>`;
  }}).join('')}}</div>`;
}}

function partyLinesHtml(party, {{ showTag = true }} = {{}}) {{
  return party.map(p => {{
    if (!p.char) {{
      return `
      <div class="p-line" style="opacity:0.46">
        <div style="width:clamp(23px,2.55cqw,31px);height:clamp(23px,2.55cqw,31px);border:1px dashed rgba(255,255,255,0.28);border-radius:3px"></div>
        <div style="flex:1;font-size:clamp(9px,1cqw,12px);color:#9aa6c2">빈 슬롯 (${{p.slot}})</div>
        ${{showTag ? '<span class="p-tag open">대기</span>' : '<span class="dot-wait"></span>'}}
      </div>`;
    }}
    return `
    <div class="p-line">
      <span class="ico">${{ico(p.char.slug)}}</span>
      <div style="flex:1;min-width:0">
        <div style="font-size:clamp(9.5px,1.08cqw,13px);font-weight:800;color:${{p.host ? '#ffe8a3' : '#fff'}}">${{p.name}}</div>
        <div style="font-size:clamp(7.5px,0.82cqw,10px);color:rgba(206,216,238,0.78)">${{p.char.ko}} · <span style="color:${{p.char.roleCol}}">${{p.char.roleKo}}</span></div>
      </div>
      ${{showTag ? `<span class="p-tag ${{p.host ? 'host' : 'ok'}}">${{p.host ? '방장' : '준비'}}</span>` : '<span class="dot-ok"></span>'}}
    </div>`;
  }}).join('');
}}

function startBtnHtml({{ emerald = false }} = {{}}) {{
  const cls = fullParty ? (emerald ? 'emerald' : '') : 'wait';
  const lbl = fullParty ? '게임 스타트 (4/4)' : '입장 대기 중 (3/4)';
  return `<button type="button" class="start-cta ${{cls}}">${{lbl}}</button>`;
}}

function render4A(st, me, party, locked) {{
  return `
  <div class="c4-wrap">
    <div class="s3-slate c4a-slate">
      <div class="s3-ch">
        <div class="s3-in c4a-in">
          <div class="c4-head">
            <div style="display:flex;align-items:baseline;gap:10px">
              <span style="font-size:clamp(13px,1.55cqw,19px);font-weight:900;color:#fffdf8"><em style="font-style:normal;color:#f6df9e">ASTELLA</em> 대기방</span>
              <span class="num" style="font-size:clamp(8.5px,0.92cqw,11px);color:#a7b4cf">127.0.0.1:27720 · ${{fullParty ? '4/4' : '3/4'}}</span>
            </div>
            <div style="display:flex;align-items:center;gap:10px">
              ${{stagePillHtml(st)}}
              <button type="button" class="ghost-btn">나가기</button>
            </div>
          </div>

          <div class="c4-cols">
            <div class="c4-left">
              <div>
                <div class="sec-k" style="margin-bottom:10px">직업 선택 <span>중복 불가</span></div>
                <div class="grid-6x2">${{symButtonsHtml(locked)}}</div>
              </div>
              <div style="padding-top:11px;border-top:1px solid rgba(255,255,255,0.09);display:flex;flex-direction:column;gap:5px">
                <div style="display:flex;align-items:baseline;gap:8px">
                  <span style="font-size:clamp(12px,1.4cqw,17px);font-weight:900;color:#fff">${{me.ko}}</span>
                  <span style="font-size:clamp(8.2px,0.92cqw,11px);font-weight:800;color:${{me.roleCol}}">${{me.roleKo}}</span>
                  <span class="num" style="font-size:clamp(8.2px,0.92cqw,11px);color:#f6df9e;font-weight:700">HP ${{me.hp.toLocaleString()}}</span>
                </div>
                <div style="font-size:clamp(7.8px,0.88cqw,10.5px);color:rgba(210,220,242,0.84)">${{me.desc}}</div>
                ${{skPillsHtml(me)}}
              </div>
            </div>

            <div class="c4-right">
              <div style="display:flex;flex-direction:column;gap:8px">
                <div class="sec-k">참가 인원 <span>${{fullParty ? '4/4' : '3/4'}}</span></div>
                ${{partyLinesHtml(party, {{ showTag: true }})}}
              </div>
              ${{startBtnHtml()}}
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>`;
}}

function render4B(st, me, party, locked) {{
  return `
  ${{topBarHtml(st)}}
  <div class="c4b-wrap">
    <div class="s3-slate c4b-slate">
      <div class="s3-ch">
        <div class="s3-in airy c4b-in">
          <div style="display:flex;flex-direction:column;gap:11px">
            <div style="display:flex;align-items:baseline;justify-content:space-between;gap:8px">
              <div style="display:flex;align-items:baseline;gap:8px">
                <span style="font-size:clamp(12px,1.4cqw,17px);font-weight:900;color:#fff">${{me.ko}}</span>
                <span style="font-size:clamp(8.2px,0.9cqw,11px);font-weight:800;color:${{me.roleCol}}">${{me.roleKo}}</span>
                <span class="num" style="font-size:clamp(8.2px,0.9cqw,11px);color:#f6df9e;font-weight:700">HP ${{me.hp.toLocaleString()}}</span>
              </div>
              <span style="font-size:clamp(7.5px,0.84cqw,10px);color:rgba(202,214,238,0.78)">${{me.desc}}</span>
            </div>
            <div class="c4b-grid">${{symButtonsHtml(locked)}}</div>
            ${{skPillsHtml(me)}}
          </div>

          <div style="padding-left:clamp(16px,2cqw,24px);border-left:1px solid rgba(255,255,255,0.10);display:flex;flex-direction:column;gap:10px">
            <div style="display:flex;flex-direction:column;gap:6px">
              ${{partyLinesHtml(party, {{ showTag: true }})}}
            </div>
            ${{startBtnHtml()}}
          </div>
        </div>
      </div>
    </div>
  </div>`;
}}

function render5A(st, me, party, locked) {{
  return `
  ${{topBarHtml(st)}}
  <div style="flex:1"></div>
  <div class="c5-bot">
    <div class="s3-slate c5-shelf-l">
      <div class="s3-ch">
        <div class="s3-in airy c5-in">
          <div style="display:flex;align-items:center;gap:10px">
            <span class="ico" style="width:clamp(32px,3.8cqw,46px);height:clamp(32px,3.8cqw,46px)">${{ico(me.slug)}}</span>
            <div style="min-width:0;flex:1">
              <div style="display:flex;align-items:baseline;gap:7px">
                <span style="font-size:clamp(12px,1.38cqw,16.5px);font-weight:900;color:#fff">${{me.ko}}</span>
                <span style="font-size:clamp(8px,0.9cqw,10.5px);font-weight:800;color:${{me.roleCol}}">${{me.roleKo}}</span>
                <span class="num" style="font-size:clamp(8px,0.9cqw,10.5px);color:#f6df9e;font-weight:700">HP ${{me.hp.toLocaleString()}}</span>
              </div>
              <div style="font-size:clamp(7.5px,0.84cqw,10px);color:rgba(210,222,244,0.82);margin-top:2px">${{me.skLine}}</div>
            </div>
          </div>
          <div class="c5-grid">${{symButtonsHtml(locked)}}</div>
        </div>
      </div>
    </div>

    <div class="s3-slate c5-shelf-r">
      <div class="s3-ch">
        <div class="s3-in airy c5-in">
          <div style="display:flex;flex-direction:column;gap:5px">
            ${{partyLinesHtml(party, {{ showTag: false }})}}
          </div>
          ${{startBtnHtml({{ emerald: true }})}}
        </div>
      </div>
    </div>
  </div>`;
}}

function render5B(st, me, party, locked) {{
  return `
  ${{topBarHtml(st)}}
  <div style="flex:1"></div>
  <div class="c5b-wrap">
    <div class="s3-slate c5b-dock">
      <div class="s3-ch">
        <div class="s3-in airy c5b-in">
          <div style="display:flex;flex-direction:column;gap:9px">
            <div style="display:flex;align-items:baseline;gap:8px;flex-wrap:wrap">
              <span style="font-size:clamp(11.5px,1.35cqw,16px);font-weight:900;color:#fff">${{me.ko}}</span>
              <span style="font-size:clamp(8px,0.88cqw,10.5px);font-weight:800;color:${{me.roleCol}}">${{me.roleKo}}</span>
              <span class="num" style="font-size:clamp(8px,0.88cqw,10.5px);color:#f6df9e;font-weight:700">HP ${{me.hp.toLocaleString()}}</span>
              <span style="font-size:clamp(7.4px,0.82cqw,9.8px);color:rgba(206,218,242,0.78)">${{me.skLine}}</span>
            </div>
            <div class="c5-grid">${{symButtonsHtml(locked)}}</div>
          </div>

          <div class="c5b-mid">
            ${{partyLinesHtml(party, {{ showTag: false }})}}
          </div>

          <div class="c5b-act">
            <div style="text-align:center;font-size:clamp(8px,0.88cqw,10.5px);color:${{fullParty ? '#7af2b4' : '#96a2be'}};font-weight:800">
              ${{fullParty ? '4/4 전원 준비 완료' : '파티원 입장 대기 중'}}
            </div>
            ${{startBtnHtml()}}
          </div>
        </div>
      </div>
    </div>
  </div>`;
}}

function render5C(st, me, party, locked) {{
  const floorSquad = party.map((p, i) => {{
    const mid = (i === 1 || i === 2) ? 'mid' : '';
    if (!p.char) {{
      return `
      <div class="st-hero ${{mid}}" style="opacity:0.45">
        <div class="st-ring-box" style="--rc:rgba(255,255,255,0.3);--rg:rgba(255,255,255,0.08)">
          <span style="font-size:10px;color:#9aa6c2;font-weight:800;margin-bottom:14px">OPEN</span>
        </div>
        <div class="st-lbl ts" style="color:#9aa6c2">빈 슬롯</div>
      </div>`;
    }}
    return `
    <div class="st-hero ${{mid}}" style="--rc:${{p.char.roleCol}};--rg:${{p.char.roleGlow}}">
      <div class="st-ring-box"><img class="px" src="${{A.sprites[p.char.slug]}}" alt="${{p.char.ko}}"></div>
      <div class="st-lbl ts">
        <span class="dot-ok"></span>
        <span style="color:${{p.host ? '#ffe8a3' : '#fffdf8'}}">${{p.name}}</span>
      </div>
    </div>`;
  }}).join('');

  return `
  ${{topBarHtml(st)}}
  <div class="standby-floor">
    <div class="standby-squad">${{floorSquad}}</div>
  </div>
  <div class="c5-bot">
    <div class="s3-slate c5-shelf-l">
      <div class="s3-ch">
        <div class="s3-in airy c5-in">
          <div style="display:flex;align-items:center;gap:10px">
            <span class="ico" style="width:clamp(32px,3.8cqw,46px);height:clamp(32px,3.8cqw,46px)">${{ico(me.slug)}}</span>
            <div style="min-width:0;flex:1">
              <div style="display:flex;align-items:baseline;gap:7px">
                <span style="font-size:clamp(12px,1.38cqw,16.5px);font-weight:900;color:#fff">${{me.ko}}</span>
                <span style="font-size:clamp(8px,0.9cqw,10.5px);font-weight:800;color:${{me.roleCol}}">${{me.roleKo}}</span>
                <span class="num" style="font-size:clamp(8px,0.9cqw,10.5px);color:#f6df9e;font-weight:700">HP ${{me.hp.toLocaleString()}}</span>
              </div>
              <div style="font-size:clamp(7.5px,0.84cqw,10px);color:rgba(210,222,244,0.82);margin-top:2px">${{me.skLine}}</div>
            </div>
          </div>
          <div class="c5-grid">${{symButtonsHtml(locked)}}</div>
        </div>
      </div>
    </div>

    <div class="s3-slate c5-shelf-r">
      <div class="s3-ch">
        <div class="s3-in airy c5-in">
          <div style="display:flex;flex-direction:column;gap:5px">
            ${{partyLinesHtml(party, {{ showTag: false }})}}
          </div>
          ${{startBtnHtml({{ emerald: true }})}}
        </div>
      </div>
    </div>
  </div>`;
}}

function render() {{
  const st = A.stages[stageIdx];
  const me = BY_KEY[myKey];
  const locked = getLockedMap();
  const party = getPartySlots();

  document.getElementById('conceptTabs').innerHTML = CONCEPTS.map(c =>
    `<button type="button" class="btn ${{c.id === conceptId ? 'active' : ''}}" data-cid="${{c.id}}">${{c.label}}</button>`
  ).join('');

  const syBtn = document.getElementById('symStyleBtn');
  syBtn.textContent = symStyle === 's3' ? '심볼: S3 골드 프레임' : '심볼: 순수 심볼만';
  syBtn.classList.add('sub-on');

  const rBtn = document.getElementById('readyToggleBtn');
  rBtn.textContent = fullParty ? '인원: 4/4 준비 완료' : '인원: 3/4 입장 대기';
  rBtn.classList.toggle('sub-on', fullParty);

  const sBtn = document.getElementById('stageQuickBtn');
  sBtn.textContent = `스테이지: ${{st.num}} · ${{st.place}}`;
  sBtn.classList.add('sub-on');

  const bg = document.getElementById('vpBg');
  bg.src = A.maps[st.id];
  bg.classList.toggle('standby', conceptId === '5C');

  let html = '';
  if (conceptId === '4A') html = render4A(st, me, party, locked);
  else if (conceptId === '4B') html = render4B(st, me, party, locked);
  else if (conceptId === '5A') html = render5A(st, me, party, locked);
  else if (conceptId === '5B') html = render5B(st, me, party, locked);
  else html = render5C(st, me, party, locked);

  document.getElementById('stageRoot').innerHTML = html;

  const meta = CONCEPTS.find(x => x.id === conceptId);
  document.getElementById('conceptNote').innerHTML = `<div><strong>${{meta.label}}</strong> — ${{meta.desc}}</div><div>아이콘 클릭으로 직업 변경 · ◀/▶ 스테이지 전환</div>`;

  document.querySelectorAll('[data-cid]').forEach(el => el.addEventListener('click', () => {{ conceptId = el.dataset.cid; render(); }}));
  document.querySelectorAll('[data-pick]').forEach(el => el.addEventListener('click', () => {{
    const k = el.dataset.pick;
    if (!locked[k]) {{ myKey = k; render(); }}
  }}));
  document.querySelectorAll('[data-st-dir]').forEach(el => el.addEventListener('click', () => {{
    const d = parseInt(el.dataset.stDir, 10);
    stageIdx = (stageIdx + d + A.stages.length) % A.stages.length;
    render();
  }}));
}}

document.getElementById('symStyleBtn').addEventListener('click', () => {{ symStyle = (symStyle === 's3') ? 'pure' : 's3'; render(); }});
document.getElementById('readyToggleBtn').addEventListener('click', () => {{ fullParty = !fullParty; render(); }});
document.getElementById('stageQuickBtn').addEventListener('click', () => {{ stageIdx = (stageIdx + 1) % A.stages.length; render(); }});

const qs = new URLSearchParams(location.search);
if (qs.get('c') && CONCEPTS.some(x => x.id === qs.get('c'))) conceptId = qs.get('c');

render();
</script>
</body>
</html>
"""
    return html


def main():
    standalone_assets = pack_assets(map_size=(1280, 720), map_q=82)
    root_path = os.path.join(REPO_ROOT, "UI_대기실_시안5종_갤러리.html")
    with open(root_path, "w", encoding="utf-8", newline="\n") as f:
        f.write(render_html(standalone_assets, mode="standalone"))
    print(f"Wrote standalone lobby gallery: {root_path} ({os.path.getsize(root_path)/1024:.1f} KB)")

    orca_assets = pack_assets(map_size=(800, 450), map_q=75)
    os.makedirs(CHAT_SCRATCH, exist_ok=True)
    orca_path = os.path.join(CHAT_SCRATCH, "astella2d-lobby-m4m5-finalists.html")
    with open(orca_path, "w", encoding="utf-8", newline="\n") as f:
        f.write(render_html(orca_assets, mode="orca"))
    sz = os.path.getsize(orca_path)
    print(f"Wrote Orca inline visual: {orca_path} ({sz/1024:.1f} KB)")
    assert sz < 512 * 1024, f"Orca visual exceeds 512 KB: {sz} bytes!"


if __name__ == "__main__":
    main()
