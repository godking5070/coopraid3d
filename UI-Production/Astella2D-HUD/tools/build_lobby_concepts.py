#!/usr/bin/env python3
"""
Astella 2D Multiplayer Lobby UI — 5 Airy, Minimal, Breathable Concepts (M1 ~ M5)
- Zero wall-to-wall heavy boxes, zero nested clutter, 45~70% open Sanctuary breathing space
- Symbol-first class selection (S3 Prism Gold / Pure Symbol toggle)
- Clean Stage 1~3 selector only (zero boss spoilers)
- Outputs:
  1) Standalone root HTML gallery: UI_대기실_시안5종_갤러리.html
  2) Orca inline visual (<512 KB): astella2d-lobby-5minimal.html
"""
import base64
import io
import json
import os
from PIL import Image

REPO_ROOT = r"C:\Users\godki\orca\workspaces\Astella\UI-Reasource"
MAP_ROOT = r"C:\Users\godki\orca\workspaces\Astella\map-reasource\Map-Production\Part1-1920x1080-Square75-StyleA"
SVG_ROOT = os.path.join(REPO_ROOT, "UI-Production", "Astella2D-HUD", "Icons", "SVG")
CHAT_SCRATCH = r"C:\Users\godki\AppData\Roaming\orca\chat-scratch\075b528a150744c610725d66b79fa975"

ROLE_META = {
    "tank":   {"ko": "수호", "color": "#6ac2ff", "glow": "rgba(106,194,255,0.34)"},
    "healer": {"ko": "치유", "color": "#62eba6", "glow": "rgba(98,235,166,0.34)"},
    "melee":  {"ko": "근접", "color": "#ff8292", "glow": "rgba(255,130,146,0.34)"},
    "ranged": {"ko": "원거리", "color": "#ffbe6e", "glow": "rgba(255,190,110,0.34)"},
    "caster": {"ko": "마법", "color": "#c69cff", "glow": "rgba(198,156,255,0.34)"},
}

ROSTER = [
    {"slug": "01_guardian", "key": "guardian", "ko": "수호기사", "roleKey": "tank", "hp": 1800,
     "weapon": "성검 · 대형 방패", "desc": "어그로를 고정하고 파티 전체를 방벽으로 지킵니다.",
     "skLine": "Q 수호 강타 · E 결속의 방벽 · F 카운터 · R 여명의 성역"},
    {"slug": "02_lance_knight", "key": "lance", "ko": "랜스 창기사", "roleKey": "tank", "hp": 1760,
     "weapon": "성전 랜스 · 방패", "desc": "고속 돌진과 관통 반격으로 보스 정면을 압박합니다.",
     "skLine": "Q 돌격 관통창 · E 강철 수호진 · F 반격 · R 기마 돌진"},
    {"slug": "03_hammer_knight", "key": "hammer", "ko": "성전 망치 기사", "roleKey": "tank", "hp": 1850,
     "weapon": "성전 대망치", "desc": "강력한 충격파로 무력화 게이지를 빠르게 분쇄합니다.",
     "skLine": "Q 성광 분쇄타 · E 부동의 서약 · F 지진 반격 · R 대철퇴"},
    {"slug": "04_chronomancer", "key": "chrono", "ko": "시간술사", "roleKey": "healer", "hp": 1280,
     "weapon": "황금 회중시계", "desc": "시간 역행과 가속 성역으로 체력과 쿨타임을 지원합니다.",
     "skLine": "Q 시간 되감기 · E 가속 시계탑 · F 시간 차단 · R 회귀 성역"},
    {"slug": "05_bard", "key": "bard", "ko": "음유시인", "roleKey": "healer", "hp": 1260,
     "weapon": "별꽃 황금 하프", "desc": "선율로 아군 공격력을 증폭하고 보호막을 부여합니다.",
     "skLine": "Q 별빛 소나타 · E 용맹의 합주 · F 차단 · R 대교향곡"},
    {"slug": "06_alchemist", "key": "alchemist", "ko": "연금술사", "roleKey": "healer", "hp": 1300,
     "weapon": "연금 플라스크", "desc": "치유 비약과 정화 안개로 위기의 아군을 구원합니다.",
     "skLine": "Q 회복 비약 · E 정화 안개 · F 결정 파열 · R 현자의 성수"},
    {"slug": "07_dual_blade", "key": "dual", "ko": "쌍검 암살자", "roleKey": "melee", "hp": 1320,
     "weapon": "자수정 쌍검", "desc": "순간 이동과 백어택 연격으로 후방을 치명타로 베어냅니다.",
     "skLine": "Q 배후 습격 · E 환영 분신 · F 교차 베기 · R 천검난무"},
    {"slug": "08_dragon_lancer", "key": "dragon", "ko": "용창사", "roleKey": "melee", "hp": 1400,
     "weapon": "청룡 장창", "desc": "긴 리치의 용창과 강하 일격으로 안정적 근접 폭딜을 넣습니다.",
     "skLine": "Q 승룡 관통격 · E 용린 각성 · F 창끝 역격 · R 백룡 강하"},
    {"slug": "09_forest_archer", "key": "archer", "ko": "숲의 궁수", "roleKey": "ranged", "hp": 1240,
     "weapon": "황금 잎 장궁", "desc": "기동 사격과 차지 화살로 원거리에서 약점을 꿰뚫습니다.",
     "skLine": "Q 관통 차지샷 · E 바람 도약 · F 충격 화살 · R 화살비"},
    {"slug": "10_machinist", "key": "machinist", "ko": "기공사", "roleKey": "ranged", "hp": 1280,
     "weapon": "마도 핸드캐논", "desc": "탄창 과충전과 궤도 포격으로 폭발적 화력을 투사합니다.",
     "skLine": "Q 유탄 포격 · E 오버클럭 · F 충격파 · R 궤도 포격"},
    {"slug": "11_nebula_mage", "key": "nebula", "ko": "성운술사", "roleKey": "caster", "hp": 1200,
     "weapon": "천구의 아스트롤라베", "desc": "성운 혼천의로 광역 별빛 폭격과 시너지를 제공합니다.",
     "skLine": "Q 유성우 · E 별자리 증폭 · F 성광 차단 · R 초신성"},
    {"slug": "12_causality_mage", "key": "causality", "ko": "인과술사", "roleKey": "caster", "hp": 1220,
     "weapon": "인과의 시계 고리", "desc": "인과율 표식을 축적해 한 번에 폭발시키는 설계 캐스터입니다.",
     "skLine": "Q 운명의 균열 · E 인과 각인 · F 단절파 · R 종말의 심판"},
]

STAGES = [
    {"id": "stage1", "num": "Stage 1", "place": "마을 광장",
     "mapRel": r"UHD-4K\01_stage1_village_square_4608x2592.png", "crop": (1080, 608, 3528, 1984)},
    {"id": "stage2", "num": "Stage 2", "place": "태엽 온실",
     "mapRel": r"Native-1920x1080\02_stage2_glasshouse.png", "crop": (420, 236, 1500, 844)},
    {"id": "stage3", "num": "Stage 3", "place": "종탑 성당",
     "mapRel": r"Native-1920x1080\03_stage3_bell_tower.png", "crop": (420, 236, 1500, 844)},
]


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
    icons = {
        "s3": load_svg_style("prism_sq_g2"),
        "pure": load_svg_style("pure_symbol"),
    }
    maps = {s["id"]: load_map_webp(s["mapRel"], s["crop"], map_size, map_q) for s in STAGES}
    roster = []
    for c in ROSTER:
        rm = ROLE_META[c["roleKey"]]
        roster.append({**c, "roleKo": rm["ko"], "roleCol": rm["color"], "roleGlow": rm["glow"]})
    stages = [{"id": s["id"], "num": s["num"], "place": s["place"]} for s in STAGES]
    return {"roster": roster, "stages": stages, "icons": icons, "maps": maps}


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
<title>ASTELLA 2D — 여백 중심 미니멀 대기실 UI 시안 5종 (M1~M5)</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@400;500;700;800;900&display=swap" rel="stylesheet">
<style>
  *, *::before, *::after {{ box-sizing: border-box; }}
{shell_css}

  /* =====================================================================
     16:9 AIRY MINIMALIST LOBBY VIEWPORT (45% ~ 70% OPEN BREATHING SPACE!)
     ===================================================================== */
  .viewport {{
    position: relative; width: 100%; aspect-ratio: 16 / 9;
    background: #0a0c16; border-radius: var(--radius, 8px);
    overflow: hidden; border: 1px solid rgba(223,197,138,0.24);
    container-type: inline-size; user-select: none;
    box-shadow: 0 18px 44px rgba(0,0,0,0.48);
    font-family: 'Noto Sans KR', system-ui, sans-serif;
    color: #f8f6f0; word-break: keep-all;
  }}
  .vp-bg {{
    position: absolute; inset: 0; width: 100%; height: 100%;
    object-fit: cover; display: block;
    filter: saturate(0.88) brightness(0.56) contrast(1.04);
    transform: scale(1.015);
  }}
  .vp-tint {{
    position: absolute; inset: 0; pointer-events: none;
    background:
      radial-gradient(ellipse at 50% 44%, rgba(20,18,38,0.12) 0%, rgba(8,10,20,0.68) 84%),
      linear-gradient(180deg, rgba(7,9,18,0.62) 0%, rgba(7,9,18,0.06) 22%, rgba(7,9,18,0.08) 72%, rgba(7,9,18,0.78) 100%);
  }}
  .stage-root {{
    position: absolute; inset: 0; z-index: 2;
    display: flex; flex-direction: column; justify-content: space-between;
    padding: clamp(16px, 2.3cqw, 30px) clamp(20px, 3cqw, 40px);
  }}
  .num {{ font-variant-numeric: tabular-nums; }}
  .ts {{ text-shadow: 0 1px 4px rgba(0,0,0,0.92), 0 0 10px rgba(0,0,0,0.55); }}
  .ico {{
    display: inline-flex; align-items: center; justify-content: center; flex-shrink: 0;
    filter: drop-shadow(0 3px 8px rgba(0,0,0,0.72));
  }}
  .ico svg {{ width: 100%; height: 100%; display: block; }}

  /* Whisper-Light Top Navigation */
  .min-top {{
    display: flex; align-items: center; justify-content: space-between; gap: 12px; flex-shrink: 0;
  }}
  .brand-min {{ display: flex; align-items: baseline; gap: clamp(8px, 1.1cqw, 14px); }}
  .brand-min h2 {{
    margin: 0; font-size: clamp(14px, 1.8cqw, 22px); font-weight: 900; letter-spacing: 0.06em;
    color: #fffdf8; text-shadow: 0 2px 8px rgba(0,0,0,0.9);
  }}
  .brand-min h2 em {{ font-style: normal; color: #f6df9e; }}
  .brand-sub {{
    font-size: clamp(8.5px, 0.95cqw, 11.5px); font-weight: 600; color: rgba(218,226,245,0.78);
    display: inline-flex; align-items: center; gap: 7px;
  }}
  .dot-ok {{
    width: 6px; height: 6px; border-radius: 50%; background: #5ce6a0;
    box-shadow: 0 0 6px rgba(92,230,160,0.9); display: inline-block;
  }}
  .dot-wait {{ width: 6px; height: 6px; border-radius: 50%; background: rgba(255,255,255,0.28); display: inline-block; }}

  /* Floating Stage Switcher (Borderless Minimal Pill) */
  .st-pill {{
    display: inline-flex; align-items: center; gap: clamp(8px, 1.1cqw, 14px);
    padding: clamp(4px, 0.55cqw, 7px) clamp(8px, 1cqw, 13px);
    background: rgba(10,13,24,0.56); backdrop-filter: blur(8px); -webkit-backdrop-filter: blur(8px);
    border: 1px solid rgba(226,204,148,0.28);
    clip-path: polygon(6px 0, 100% 0, 100% calc(100% - 6px), calc(100% - 6px) 100%, 0 100%, 0 6px);
  }}
  .st-pill-txt {{
    font-size: clamp(10px, 1.18cqw, 14.5px); font-weight: 800; color: #fffdf8;
    min-width: clamp(110px, 13.5cqw, 170px); text-align: center; letter-spacing: -0.01em;
  }}
  .st-pill-txt em {{ font-style: normal; color: #f6df9e; }}
  .arr-min {{
    appearance: none; background: transparent; border: none; color: #e8cfa0;
    font-size: clamp(10px, 1.1cqw, 13px); font-weight: 900; cursor: pointer; padding: 1px 4px;
    opacity: 0.8; transition: opacity .12s, transform .12s;
  }}
  .arr-min:hover {{ opacity: 1; transform: scale(1.12); color: #fff; }}

  .ghost-btn {{
    appearance: none; background: rgba(10,13,24,0.44); border: 1px solid rgba(255,255,255,0.18);
    color: rgba(235,240,252,0.86); font-family: inherit; font-size: clamp(8.5px, 0.95cqw, 11.5px);
    font-weight: 700; padding: clamp(4px, 0.5cqw, 7px) clamp(10px, 1.2cqw, 15px); cursor: pointer;
    clip-path: polygon(5px 0, 100% 0, 100% calc(100% - 5px), calc(100% - 5px) 100%, 0 100%, 0 5px);
    transition: background .12s, border-color .12s, color .12s;
  }}
  .ghost-btn:hover {{ background: rgba(180,52,74,0.38); border-color: rgba(255,142,158,0.65); color: #fff; }}

  /* Primary Start Button (Clean S3 Chamfered Gold-Emerald CTA) */
  .start-cta {{
    appearance: none; border: none; cursor: pointer; font-family: inherit;
    padding: clamp(9px, 1.1cqw, 14px) clamp(20px, 2.6cqw, 34px);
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

  /* Floating Class Icon Button (Zero heavy box! Just crisp symbol + subtle hover/select glow) */
  .sym-btn {{
    appearance: none; background: transparent; border: none; padding: 3px; cursor: pointer;
    position: relative; display: flex; flex-direction: column; align-items: center; gap: 3px;
    transition: transform .12s, opacity .12s;
  }}
  .sym-btn:hover {{ transform: translateY(-3px); }}
  .sym-btn.locked {{ opacity: 0.34; cursor: not-allowed; }}
  .sym-btn.locked:hover {{ transform: none; }}
  .sym-btn.sel {{ transform: translateY(-4px); }}
  .sym-btn.sel .ico {{ filter: drop-shadow(0 0 10px rgba(246,214,132,0.75)) drop-shadow(0 4px 8px rgba(0,0,0,0.85)); }}
  .sym-btn.sel::after {{
    content: ""; width: 65%; height: 2px; border-radius: 2px;
    background: linear-gradient(90deg, transparent, #ffe8a3, transparent);
    box-shadow: 0 0 6px #ffe8a3;
  }}
  .sym-lk {{
    position: absolute; top: 0; right: 0;
    font-size: clamp(7px, 0.78cqw, 9px); font-weight: 900; color: #ff9ab2;
    background: rgba(10,12,24,0.92); padding: 0 3.5px; border-radius: 2px;
  }}

  /* =====================================================================
     M1 — FLOATING MINIMAL BAR (60%+ OPEN AIR — RECOMMENDED)
     ===================================================================== */
  .m1-mid {{
    flex: 1; display: flex; flex-direction: column; align-items: center; justify-content: center; gap: clamp(16px, 2.4cqw, 30px);
  }}
  .m1-squad {{
    display: flex; align-items: center; justify-content: center; gap: clamp(22px, 4.2cqw, 56px);
  }}
  .m1-member {{
    display: flex; flex-direction: column; align-items: center; gap: clamp(6px, 0.8cqw, 10px);
    min-width: clamp(86px, 10.5cqw, 130px); text-align: center;
  }}
  .m1-halo {{
    width: clamp(60px, 7.2cqw, 88px); height: clamp(60px, 7.2cqw, 88px);
    border-radius: 50%; display: flex; align-items: center; justify-content: center; position: relative;
    background: radial-gradient(circle, var(--rg, rgba(106,194,255,0.28)) 0%, rgba(10,13,26,0.42) 64%, transparent 74%);
  }}
  .m1-halo::before {{
    content: ""; position: absolute; inset: 4px; border-radius: 50%;
    border: 1px solid rgba(246,223,158,0.22);
  }}
  .m1-member.host .m1-halo::before {{
    border-color: rgba(246,223,158,0.68); box-shadow: 0 0 18px rgba(246,223,158,0.24);
  }}
  .m1-halo .ico {{ width: 58%; height: 58%; }}
  .m1-nm {{ font-size: clamp(10px, 1.18cqw, 14px); font-weight: 900; color: #fffdf8; }}
  .m1-member.host .m1-nm {{ color: #ffe8a3; }}
  .m1-sub {{ font-size: clamp(8px, 0.88cqw, 10.5px); color: rgba(212,222,242,0.82); font-weight: 600; display: flex; align-items: center; gap: 5px; justify-content: center; }}

  .m1-bot {{
    display: flex; flex-direction: column; gap: clamp(8px, 1cqw, 13px); flex-shrink: 0;
  }}
  .m1-sel-strip {{
    display: flex; align-items: baseline; justify-content: space-between; gap: 14px;
    padding: 0 4px;
  }}
  .m1-dock {{
    display: flex; align-items: center; justify-content: space-between; gap: clamp(12px, 1.8cqw, 24px);
    padding: clamp(8px, 1cqw, 12px) clamp(12px, 1.5cqw, 18px);
    background: rgba(10,13,24,0.68); backdrop-filter: blur(10px); -webkit-backdrop-filter: blur(10px);
    border-top: 1px solid rgba(246,223,158,0.34);
    border-bottom: 1px solid rgba(255,255,255,0.08);
    clip-path: polygon(10px 0, 100% 0, 100% calc(100% - 10px), calc(100% - 10px) 100%, 0 100%, 0 10px);
  }}
  .m1-row12 {{ display: flex; align-items: center; gap: clamp(5px, 0.85cqw, 12px); flex: 1; justify-content: space-between; }}
  .m1-row12 .ico {{ width: clamp(28px, 3.4cqw, 42px); height: clamp(28px, 3.4cqw, 42px); }}

  /* =====================================================================
     M2 — LEFT SLIM RAIL + WIDE OPEN SANCTUARY (ASYMMETRIC LUXURY)
     ===================================================================== */
  .m2-main {{
    flex: 1; min-height: 0;
    display: flex; justify-content: space-between; align-items: stretch; gap: 20px;
    padding-top: clamp(10px, 1.4cqw, 18px);
  }}
  .m2-rail {{
    width: clamp(220px, 28cqw, 350px);
    padding: clamp(12px, 1.5cqw, 20px);
    background: linear-gradient(180deg, rgba(10,13,25,0.74) 0%, rgba(10,13,25,0.58) 100%);
    backdrop-filter: blur(10px); -webkit-backdrop-filter: blur(10px);
    border-left: 1.5px solid rgba(246,223,158,0.55);
    display: flex; flex-direction: column; justify-content: space-between; gap: 12px;
  }}
  .m2-grid {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: clamp(8px, 1cqw, 12px); }}
  .m2-grid .ico {{ width: clamp(32px, 3.8cqw, 46px); height: clamp(32px, 3.8cqw, 46px); }}
  .m2-info {{
    padding-top: clamp(10px, 1.2cqw, 15px);
    border-top: 1px solid rgba(255,255,255,0.12);
    display: flex; flex-direction: column; gap: 5px;
  }}
  .m2-right-bot {{
    align-self: flex-end; width: clamp(230px, 27cqw, 340px);
    display: flex; flex-direction: column; gap: clamp(10px, 1.3cqw, 16px);
  }}
  .m2-squad-list {{
    display: flex; flex-direction: column; gap: clamp(6px, 0.75cqw, 10px);
    padding: clamp(10px, 1.2cqw, 15px) clamp(12px, 1.4cqw, 18px);
    background: rgba(10,13,25,0.60); backdrop-filter: blur(8px); -webkit-backdrop-filter: blur(8px);
    border-right: 1.5px solid rgba(246,223,158,0.42);
  }}
  .m2-prow {{ display: flex; align-items: center; gap: 9px; }}
  .m2-prow .ico {{ width: clamp(22px, 2.4cqw, 29px); height: clamp(22px, 2.4cqw, 29px); }}

  /* =====================================================================
     M3 — SINGLE BOTTOM RIBBON (ZERO PANELS · OVERWATCH/VALORANT AIRY)
     ===================================================================== */
  .m3-center {{
    flex: 1; display: flex; flex-direction: column; align-items: center; justify-content: center; gap: clamp(18px, 2.6cqw, 32px);
  }}
  .m3-squad-row {{
    display: flex; align-items: center; justify-content: center; gap: clamp(14px, 2.4cqw, 32px);
  }}
  .m3-slot {{
    display: flex; align-items: center; gap: clamp(9px, 1.1cqw, 14px);
    padding: clamp(8px, 1cqw, 12px) clamp(14px, 1.7cqw, 22px);
    background: rgba(10,13,24,0.52); backdrop-filter: blur(8px); -webkit-backdrop-filter: blur(8px);
    border-bottom: 2px solid var(--rc, #6ac2ff);
    min-width: clamp(136px, 16.5cqw, 205px);
  }}
  .m3-slot.empty {{ border-bottom-color: rgba(255,255,255,0.18); opacity: 0.58; }}
  .m3-slot .ico {{ width: clamp(30px, 3.6cqw, 44px); height: clamp(30px, 3.6cqw, 44px); }}
  .m3-hero-line {{
    text-align: center; display: flex; flex-direction: column; align-items: center; gap: 4px;
  }}
  .m3-ribbon {{
    display: flex; align-items: center; justify-content: center; gap: clamp(14px, 2cqw, 26px);
  }}
  .m3-icons {{
    display: flex; align-items: center; gap: clamp(5px, 0.75cqw, 10px);
    padding: clamp(6px, 0.8cqw, 10px) clamp(12px, 1.4cqw, 18px);
    background: rgba(10,13,24,0.62); backdrop-filter: blur(10px); -webkit-backdrop-filter: blur(10px);
    border: 1px solid rgba(255,255,255,0.10); border-radius: 999px;
  }}
  .m3-icons .ico {{ width: clamp(26px, 3.1cqw, 38px); height: clamp(26px, 3.1cqw, 38px); }}

  /* =====================================================================
     M4 — COMPACT CENTERED SLATE (ONE FLOATING CARD, GENEROUS OUTER MARGIN)
     ===================================================================== */
  .m4-wrap {{
    flex: 1; display: flex; align-items: center; justify-content: center;
  }}
  .m4-slate {{
    width: clamp(540px, 68cqw, 860px);
    padding: 1.1px;
    background: linear-gradient(135deg, rgba(255,244,210,0.62), rgba(140,156,198,0.24) 50%, rgba(226,198,134,0.52));
    clip-path: polygon(12px 0, 100% 0, 100% calc(100% - 12px), calc(100% - 12px) 100%, 0 100%, 0 12px);
    filter: drop-shadow(0 18px 36px rgba(0,0,0,0.72));
  }}
  .m4-in {{
    background: rgba(12,15,28,0.86); backdrop-filter: blur(12px); -webkit-backdrop-filter: blur(12px);
    clip-path: inherit;
    padding: clamp(16px, 2cqw, 26px) clamp(18px, 2.4cqw, 30px);
    display: flex; flex-direction: column; gap: clamp(14px, 1.8cqw, 22px);
  }}
  .m4-head {{
    display: flex; align-items: center; justify-content: space-between;
    padding-bottom: clamp(10px, 1.2cqw, 14px);
    border-bottom: 1px solid rgba(255,255,255,0.10);
  }}
  .m4-cols {{
    display: grid; grid-template-columns: 1.18fr 0.82fr; gap: clamp(18px, 2.5cqw, 32px); align-items: stretch;
  }}
  .m4-left {{ display: flex; flex-direction: column; justify-content: space-between; gap: 14px; }}
  .m4-grid {{ display: grid; grid-template-columns: repeat(6, 1fr); gap: clamp(6px, 0.85cqw, 11px); }}
  .m4-grid .ico {{ width: clamp(30px, 3.6cqw, 44px); height: clamp(30px, 3.6cqw, 44px); }}
  .m4-right {{
    padding-left: clamp(16px, 2.2cqw, 28px);
    border-left: 1px solid rgba(255,255,255,0.10);
    display: flex; flex-direction: column; justify-content: space-between; gap: 14px;
  }}

  /* =====================================================================
     M5 — ULTRA-AIRY 2-CORNER ANCHOR (70% OPEN SCREEN!)
     ===================================================================== */
  .m5-bot {{
    display: flex; align-items: flex-end; justify-content: space-between; gap: 20px;
  }}
  .m5-bl {{
    width: clamp(280px, 36cqw, 450px);
    display: flex; flex-direction: column; gap: clamp(10px, 1.2cqw, 15px);
  }}
  .m5-hero-row {{
    display: flex; align-items: center; gap: 12px;
  }}
  .m5-hero-row .ico {{ width: clamp(40px, 4.8cqw, 58px); height: clamp(40px, 4.8cqw, 58px); }}
  .m5-grid6x2 {{
    display: grid; grid-template-columns: repeat(6, 1fr); gap: clamp(6px, 0.8cqw, 10px);
    padding: clamp(8px, 1cqw, 12px);
    background: rgba(10,13,24,0.62); backdrop-filter: blur(8px); -webkit-backdrop-filter: blur(8px);
    border-top: 1px solid rgba(246,223,158,0.34);
  }}
  .m5-grid6x2 .ico {{ width: clamp(28px, 3.3cqw, 40px); height: clamp(28px, 3.3cqw, 40px); }}
  .m5-br {{
    width: clamp(220px, 26cqw, 330px);
    display: flex; flex-direction: column; gap: clamp(10px, 1.2cqw, 14px);
  }}
</style>
</head>
<body>
<div class="wrap">
  <div class="top-head">
    <div>
      <div class="top-title">ASTELLA 2D · 여백 중심 미니멀 대기실 시안 5종 (M1~M5)</div>
      <div class="top-sub">꽉 찬 네모 박스들과 불필요한 안내문을 모두 덜어내고, 45~70%의 시원한 여백 위에 핵심 요소만 가볍게 띄운 5가지 미니멀 구성입니다.</div>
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
  {{ id: 'M1', label: 'M1. 플로팅 미니멀 바 (추천)', desc: '화면 중앙에 4인 심볼만 테두리 없이 시원하게 띄우고, 하단 한 줄 도크에 12직업 아이콘과 시작 버튼을 묶어 60% 이상 여백을 확보한 시안입니다.' }},
  {{ id: 'M2', label: 'M2. 좌측 슬림 레일 + 오픈 성소', desc: '좌측 얇은 세로 레일에 직업 선택만 모으고 중앙 성소 공간을 넓게 비워둔 뒤, 우측 하단에 파티 목록과 시작 버튼을 가볍게 얹은 비대칭 구성입니다.' }},
  {{ id: 'M3', label: 'M3. 하단 캡슐 리본 (노패널)', desc: '박스 패널을 아예 없애고 상단 바 · 중앙 4인 미니멀 태그 · 하단 1줄 원형 캡슐 직업 바만으로 정리한 초간결 스타일입니다.' }},
  {{ id: 'M4', label: 'M4. 중앙 컴팩트 카드 1장', desc: '화면 사방에 넉넉한 여백을 남기고 중앙에 깔끔한 반투명 카드 한 장만 띄워 모든 조작을 한 시야 안에서 끝내는 인디 명작 스타일입니다.' }},
  {{ id: 'M5', label: 'M5. 하단 양코너 앵커 (여백 70%)', desc: '상단과 중앙 70%를 완전히 비워두고 좌측 하단(직업)과 우측 하단(파티·시작) 두 코너에만 UI를 가볍게 배치해 개방감을 극대화했습니다.' }}
];

const BY_KEY = Object.fromEntries(A.roster.map(c => [c.key, c]));

let conceptId = 'M1';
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

function topBarHtml(st, {{ showStage = true }} = {{}}) {{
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
      ${{showStage ? stagePillHtml(st) : ''}}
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

function startBtnHtml({{ emerald = false, full = false }} = {{}}) {{
  const cls = fullParty ? (emerald ? 'emerald' : '') : 'wait';
  const lbl = fullParty ? '게임 스타트 (4/4)' : '입장 대기 중 (3/4)';
  return `<button type="button" class="start-cta ${{cls}}" style="${{full ? 'width:100%' : ''}}">${{lbl}}</button>`;
}}

function squadCompactLines(party) {{
  return party.map(p => {{
    if (!p.char) {{
      return `
      <div class="m2-prow" style="opacity:0.48">
        <div style="width:clamp(22px,2.4cqw,29px);height:clamp(22px,2.4cqw,29px);border:1px dashed rgba(255,255,255,0.28);border-radius:3px"></div>
        <div style="flex:1;font-size:clamp(9px,1cqw,12px);color:#9aa6c2">빈 슬롯 (${{p.slot}})</div>
        <span class="dot-wait"></span>
      </div>`;
    }}
    return `
    <div class="m2-prow">
      <span class="ico">${{ico(p.char.slug)}}</span>
      <div style="flex:1;min-width:0">
        <div style="font-size:clamp(9.5px,1.08cqw,13px);font-weight:800;color:${{p.host ? '#ffe8a3' : '#fff'}}">${{p.name}}</div>
        <div style="font-size:clamp(7.5px,0.82cqw,10px);color:rgba(206,216,238,0.78)">${{p.char.ko}} · <span style="color:${{p.char.roleCol}}">${{p.char.roleKo}}</span></div>
      </div>
      <span class="dot-ok"></span>
    </div>`;
  }}).join('');
}}

function renderM1(st, me, party, locked) {{
  const squad = party.map(p => {{
    if (!p.char) {{
      return `
      <div class="m1-member" style="opacity:0.48">
        <div class="m1-halo" style="--rg:rgba(255,255,255,0.08)">
          <span style="font-size:11px;color:#9aa6c2;font-weight:800">+</span>
        </div>
        <div class="m1-nm ts" style="color:#9aa6c2">빈 슬롯</div>
        <div class="m1-sub ts"><span class="dot-wait"></span>대기 중</div>
      </div>`;
    }}
    return `
    <div class="m1-member ${{p.host ? 'host' : ''}}" style="--rg:${{p.char.roleGlow}}">
      <div class="m1-halo"><span class="ico">${{ico(p.char.slug)}}</span></div>
      <div class="m1-nm ts">${{p.name}}</div>
      <div class="m1-sub ts"><span class="dot-ok"></span>${{p.char.ko}} · <span style="color:${{p.char.roleCol}}">${{p.char.roleKo}}</span></div>
    </div>`;
  }}).join('');

  return `
  ${{topBarHtml(st)}}
  <div class="m1-mid">
    <div class="m1-squad">${{squad}}</div>
  </div>
  <div class="m1-bot">
    <div class="m1-sel-strip ts">
      <div style="display:flex;align-items:baseline;gap:9px;flex-wrap:wrap">
        <span style="font-size:clamp(12px,1.45cqw,18px);font-weight:900;color:#fffdf8">${{me.ko}}</span>
        <span style="font-size:clamp(8.5px,0.95cqw,11.5px);font-weight:800;color:${{me.roleCol}}">${{me.roleKo}}</span>
        <span class="num" style="font-size:clamp(8.5px,0.95cqw,11.5px);color:#f6df9e;font-weight:700">HP ${{me.hp.toLocaleString()}}</span>
        <span style="font-size:clamp(8px,0.9cqw,11px);color:rgba(218,226,245,0.82)">${{me.desc}}</span>
      </div>
      <div style="font-size:clamp(7.8px,0.86cqw,10.5px);color:rgba(196,214,244,0.84);font-weight:600">${{me.skLine}}</div>
    </div>
    <div class="m1-dock">
      <div class="m1-row12">${{symButtonsHtml(locked)}}</div>
      ${{startBtnHtml()}}
    </div>
  </div>`;
}}

function renderM2(st, me, party, locked) {{
  return `
  ${{topBarHtml(st)}}
  <div class="m2-main">
    <div class="m2-rail">
      <div>
        <div style="font-size:clamp(8.5px,0.95cqw,11px);font-weight:800;color:#f6df9e;letter-spacing:0.06em;margin-bottom:10px">CLASS SELECT</div>
        <div class="m2-grid">${{symButtonsHtml(locked)}}</div>
      </div>
      <div class="m2-info">
        <div style="display:flex;align-items:baseline;justify-content:space-between">
          <span style="font-size:clamp(13px,1.5cqw,18px);font-weight:900;color:#fff">${{me.ko}}</span>
          <span class="num" style="font-size:clamp(8.5px,0.95cqw,11px);color:#f6df9e;font-weight:800"><span style="color:${{me.roleCol}}">${{me.roleKo}}</span> · HP ${{me.hp.toLocaleString()}}</span>
        </div>
        <div style="font-size:clamp(8px,0.9cqw,11px);color:rgba(214,224,244,0.85);line-height:1.4">${{me.desc}}</div>
        <div style="font-size:clamp(7.5px,0.84cqw,10px);color:#a6dfff;font-weight:600;margin-top:4px;line-height:1.45">${{me.skLine}}</div>
      </div>
    </div>

    <div class="m2-right-bot">
      <div class="m2-squad-list">
        <div style="font-size:clamp(8px,0.88cqw,10.5px);font-weight:800;color:#f6df9e;letter-spacing:0.06em;margin-bottom:2px">PARTY · ${{fullParty ? '4/4' : '3/4'}}</div>
        ${{squadCompactLines(party)}}
      </div>
      ${{startBtnHtml({{ emerald: true, full: true }})}}
    </div>
  </div>`;
}}

function renderM3(st, me, party, locked) {{
  const slots = party.map(p => {{
    if (!p.char) {{
      return `
      <div class="m3-slot empty">
        <div style="width:clamp(30px,3.6cqw,44px);height:clamp(30px,3.6cqw,44px);border:1px dashed rgba(255,255,255,0.28);border-radius:4px;display:flex;align-items:center;justify-content:center;color:#9aa6c2">+</div>
        <div><div style="font-size:clamp(9.5px,1.1cqw,13px);font-weight:800;color:#9aa6c2">빈 슬롯</div><div style="font-size:clamp(7.5px,0.85cqw,10px);color:#828fa8">입장 대기</div></div>
      </div>`;
    }}
    return `
    <div class="m3-slot" style="--rc:${{p.char.roleCol}}">
      <span class="ico">${{ico(p.char.slug)}}</span>
      <div style="min-width:0">
        <div style="font-size:clamp(9.5px,1.12cqw,13.5px);font-weight:900;color:${{p.host ? '#ffe8a3' : '#fff'}}">${{p.name}}</div>
        <div style="font-size:clamp(7.5px,0.85cqw,10px);color:rgba(212,222,242,0.82);display:flex;align-items:center;gap:5px"><span class="dot-ok"></span>${{p.char.ko}}</div>
      </div>
    </div>`;
  }}).join('');

  return `
  ${{topBarHtml(st)}}
  <div class="m3-center">
    <div class="m3-squad-row">${{slots}}</div>
    <div class="m3-hero-line ts">
      <div style="font-size:clamp(12px,1.45cqw,17.5px);font-weight:900;color:#fffdf8">${{me.ko}} <span style="font-size:0.74em;color:${{me.roleCol}}">${{me.roleKo}}</span> <span class="num" style="font-size:0.74em;color:#f6df9e">· HP ${{me.hp.toLocaleString()}}</span></div>
      <div style="font-size:clamp(8.2px,0.94cqw,11.5px);color:rgba(218,228,246,0.84)">${{me.skLine}}</div>
    </div>
  </div>
  <div class="m3-ribbon">
    <div class="m3-icons">${{symButtonsHtml(locked)}}</div>
    ${{startBtnHtml()}}
  </div>`;
}}

function renderM4(st, me, party, locked) {{
  return `
  <div class="m4-wrap">
    <div class="m4-slate">
      <div class="m4-in">
        <div class="m4-head">
          <div style="display:flex;align-items:baseline;gap:10px">
            <span style="font-size:clamp(13px,1.55cqw,19px);font-weight:900;color:#fffdf8"><em style="font-style:normal;color:#f6df9e">ASTELLA</em> 대기방</span>
            <span class="num" style="font-size:clamp(8.5px,0.92cqw,11px);color:#a7b4cf">127.0.0.1:27720 · ${{fullParty ? '4/4' : '3/4'}}</span>
          </div>
          <div style="display:flex;align-items:center;gap:10px">
            ${{stagePillHtml(st)}}
            <button type="button" class="ghost-btn">나가기</button>
          </div>
        </div>

        <div class="m4-cols">
          <div class="m4-left">
            <div>
              <div style="font-size:clamp(8px,0.88cqw,10.5px);font-weight:800;color:#f6df9e;margin-bottom:9px">직업 선택</div>
              <div class="m4-grid">${{symButtonsHtml(locked)}}</div>
            </div>
            <div style="padding-top:10px;border-top:1px solid rgba(255,255,255,0.09);display:flex;flex-direction:column;gap:4px">
              <div style="display:flex;align-items:baseline;gap:8px">
                <span style="font-size:clamp(12px,1.38cqw,16.5px);font-weight:900;color:#fff">${{me.ko}}</span>
                <span style="font-size:clamp(8px,0.9cqw,10.5px);font-weight:800;color:${{me.roleCol}}">${{me.roleKo}}</span>
                <span class="num" style="font-size:clamp(8px,0.9cqw,10.5px);color:#f6df9e;font-weight:700">HP ${{me.hp.toLocaleString()}}</span>
              </div>
              <div style="font-size:clamp(7.8px,0.88cqw,10.5px);color:rgba(210,220,242,0.82)">${{me.desc}}</div>
              <div style="font-size:clamp(7.4px,0.82cqw,9.8px);color:#a6dfff;font-weight:600">${{me.skLine}}</div>
            </div>
          </div>

          <div class="m4-right">
            <div style="display:flex;flex-direction:column;gap:9px">
              <div style="font-size:clamp(8px,0.88cqw,10.5px);font-weight:800;color:#f6df9e">참가 인원 (${{fullParty ? '4/4' : '3/4'}})</div>
              ${{squadCompactLines(party)}}
            </div>
            ${{startBtnHtml({{ full: true }})}}
          </div>
        </div>
      </div>
    </div>
  </div>`;
}}

function renderM5(st, me, party, locked) {{
  return `
  ${{topBarHtml(st)}}
  <div style="flex:1"></div>
  <div class="m5-bot">
    <div class="m5-bl">
      <div class="m5-hero-row ts">
        <span class="ico">${{ico(me.slug)}}</span>
        <div style="min-width:0">
          <div style="font-size:clamp(12.5px,1.5cqw,18px);font-weight:900;color:#fffdf8">
            ${{me.ko}} <span style="font-size:0.72em;color:${{me.roleCol}}">${{me.roleKo}}</span> <span class="num" style="font-size:0.72em;color:#f6df9e">· HP ${{me.hp.toLocaleString()}}</span>
          </div>
          <div style="font-size:clamp(7.8px,0.88cqw,10.5px);color:rgba(216,226,246,0.84);margin-top:2px">${{me.skLine}}</div>
        </div>
      </div>
      <div class="m5-grid6x2">${{symButtonsHtml(locked)}}</div>
    </div>

    <div class="m5-br">
      <div class="m2-squad-list" style="border-right:none;border-bottom:1.5px solid rgba(246,223,158,0.42)">
        ${{squadCompactLines(party)}}
      </div>
      ${{startBtnHtml({{ emerald: true, full: true }})}}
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

  document.getElementById('vpBg').src = A.maps[st.id];

  let html = '';
  if (conceptId === 'M1') html = renderM1(st, me, party, locked);
  else if (conceptId === 'M2') html = renderM2(st, me, party, locked);
  else if (conceptId === 'M3') html = renderM3(st, me, party, locked);
  else if (conceptId === 'M4') html = renderM4(st, me, party, locked);
  else html = renderM5(st, me, party, locked);

  document.getElementById('stageRoot').innerHTML = html;

  const meta = CONCEPTS.find(x => x.id === conceptId);
  document.getElementById('conceptNote').innerHTML = `<div><strong>${{meta.label}}</strong> — ${{meta.desc}}</div><div>아이콘 클릭으로 방장 직업 변경 · ◀/▶ 스테이지 전환</div>`;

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
    orca_path = os.path.join(CHAT_SCRATCH, "astella2d-lobby-5minimal.html")
    with open(orca_path, "w", encoding="utf-8", newline="\n") as f:
        f.write(render_html(orca_assets, mode="orca"))
    sz = os.path.getsize(orca_path)
    print(f"Wrote Orca inline visual: {orca_path} ({sz/1024:.1f} KB)")
    assert sz < 512 * 1024, f"Orca visual exceeds 512 KB: {sz} bytes!"


if __name__ == "__main__":
    main()
