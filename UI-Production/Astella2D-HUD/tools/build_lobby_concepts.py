#!/usr/bin/env python3
"""
Astella 2D Multiplayer Lobby UI — 5 Symbol-First Minimalist Concepts Generator
- Uses ONLY crisp character emblem symbols (S3 Prism Gold Frame + Pure Symbol toggle),
  clean Stage 1~3 location banners (zero boss spoilers), and uncluttered keycap skill chips
- Outputs:
  1) Standalone root HTML gallery: UI_대기실_시안5종_갤러리.html
  2) Orca inline visual (<512 KB): astella2d-lobby-5concepts-symbol.html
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
    "tank":   {"ko": "수호", "color": "#5cb8ff", "bg": "#1a4684", "glow": "rgba(92,184,255,0.38)"},
    "healer": {"ko": "치유", "color": "#5ce6a0", "bg": "#196643", "glow": "rgba(92,230,160,0.38)"},
    "melee":  {"ko": "근접", "color": "#ff7a8a", "bg": "#852130", "glow": "rgba(255,122,138,0.38)"},
    "ranged": {"ko": "원거리", "color": "#ffb662", "bg": "#8e4517", "glow": "rgba(255,182,98,0.38)"},
    "caster": {"ko": "마법", "color": "#c094ff", "bg": "#522d96", "glow": "rgba(192,148,255,0.38)"},
}

ROSTER = [
    {
        "slug": "01_guardian", "key": "guardian", "ko": "수호기사", "roleKey": "tank",
        "weapon": "성검 · 대형 방패", "hp": 1800,
        "desc": "성검과 대형 방패로 어그로를 고정하고 파티 전체를 방벽으로 지킵니다.",
        "skills": [
            {"k": "LMB/J", "n": "여명 검격"},
            {"k": "Q", "n": "수호 강타"},
            {"k": "E", "n": "결속의 방벽"},
            {"k": "F", "n": "⚔ 심판 방패치기"},
            {"k": "R", "n": "여명의 성역"},
        ],
        "trait": "정면 카운터 + 도발 · 무력화 중",
    },
    {
        "slug": "02_lance_knight", "key": "lance", "ko": "랜스 창기사", "roleKey": "tank",
        "weapon": "성전 랜스 · 방패", "hp": 1760,
        "desc": "고속 기마 돌진과 관통 반격으로 보스의 정면을 압박하는 돌격 탱커입니다.",
        "skills": [
            {"k": "LMB/J", "n": "성전 찌르기"},
            {"k": "Q", "n": "돌격 관통창"},
            {"k": "E", "n": "강철 수호진"},
            {"k": "F", "n": "⚔ 창날 받아치기"},
            {"k": "R", "n": "성광 기마 돌진"},
        ],
        "trait": "정면 카운터 + 돌진 도발 · 기동형 탱커",
    },
    {
        "slug": "03_hammer_knight", "key": "hammer", "ko": "성전 망치 기사", "roleKey": "tank",
        "weapon": "성전 대망치", "hp": 1850,
        "desc": "압도적인 대망치 충격파로 보스의 무력화 게이지를 빠르게 분쇄합니다.",
        "skills": [
            {"k": "LMB/J", "n": "대지 내려찍기"},
            {"k": "Q", "n": "성광 분쇄타"},
            {"k": "E", "n": "부동의 서약"},
            {"k": "F", "n": "⚔ 지진 반격"},
            {"k": "R", "n": "천벌의 대철퇴"},
        ],
        "trait": "정면 카운터 + 최상급 무력화 · 슈퍼아머",
    },
    {
        "slug": "04_chronomancer", "key": "chrono", "ko": "시간술사", "roleKey": "healer",
        "weapon": "황금 회중시계", "hp": 1280,
        "desc": "시간 역행과 가속 성역으로 파티의 체력과 스킬 순환을 동시에 회복시킵니다.",
        "skills": [
            {"k": "LMB/J", "n": "초침 광선"},
            {"k": "Q", "n": "시간 되감기"},
            {"k": "E", "n": "가속의 시계탑"},
            {"k": "F", "n": "⚔ 시간 정지 파동"},
            {"k": "R", "n": "영원의 회귀 성역"},
        ],
        "trait": "광역 치유 + 쿨감 가속 · 시간 보호막",
    },
    {
        "slug": "05_bard", "key": "bard", "ko": "음유시인", "roleKey": "healer",
        "weapon": "별꽃 황금 하프", "hp": 1260,
        "desc": "황금 하프 선율로 아군의 공격력을 증폭하고 지속 회복과 보호막을 부여합니다.",
        "skills": [
            {"k": "LMB/J", "n": "성음 화살"},
            {"k": "Q", "n": "별빛 소나타"},
            {"k": "E", "n": "용맹의 합주"},
            {"k": "F", "n": "⚔ 불협화음 차단"},
            {"k": "R", "n": "천상의 대교향곡"},
        ],
        "trait": "공격력 버프 + 지속 치유 · 보호막 지원",
    },
    {
        "slug": "06_alchemist", "key": "alchemist", "ko": "연금술사", "roleKey": "healer",
        "weapon": "연금 플라스크", "hp": 1300,
        "desc": "치유 비약과 정화 안개를 투척해 위기 상황의 파티원을 즉각 구원합니다.",
        "skills": [
            {"k": "LMB/J", "n": "프리즘 탄환"},
            {"k": "Q", "n": "회복 비약 투척"},
            {"k": "E", "n": "정화 안개 확산"},
            {"k": "F", "n": "⚔ 결정화 파열"},
            {"k": "R", "n": "현자의 비약 성수"},
        ],
        "trait": "즉발 폭힐 + 디버프 정화 · 장판 지원",
    },
    {
        "slug": "07_dual_blade", "key": "dual", "ko": "쌍검 암살자", "roleKey": "melee",
        "weapon": "자수정 나비 쌍검", "hp": 1320,
        "desc": "순간 이동과 고속 백어택 연격으로 보스의 후방을 치명적으로 베어냅니다.",
        "skills": [
            {"k": "LMB/J", "n": "나비 쌍연격"},
            {"k": "Q", "n": "그림자 배후습격"},
            {"k": "E", "n": "환영 분신술"},
            {"k": "F", "n": "⚔ 섬광 교차 베기"},
            {"k": "R", "n": "자수정 천검난무"},
        ],
        "trait": "백어택 특화 + 최상급 기동성 · 치명타 폭딜",
    },
    {
        "slug": "08_dragon_lancer", "key": "dragon", "ko": "용창사", "roleKey": "melee",
        "weapon": "청룡 장창", "hp": 1400,
        "desc": "긴 리치의 백익 용창과 공중 강하 일격으로 안정적인 근접 폭딜을 넣습니다.",
        "skills": [
            {"k": "LMB/J", "n": "용아 3연창"},
            {"k": "Q", "n": "승룡 관통격"},
            {"k": "E", "n": "용린 각성"},
            {"k": "F", "n": "⚔ 창끝 역격"},
            {"k": "R", "n": "창공 백룡 강하"},
        ],
        "trait": "중거리 리치 + 무력화 상 · 백어택 연계",
    },
    {
        "slug": "09_forest_archer", "key": "archer", "ko": "숲의 궁수", "roleKey": "ranged",
        "weapon": "황금 잎 장궁", "hp": 1240,
        "desc": "기동 사격과 정밀 차지 화살로 패턴을 회피하며 끊임없이 약점을 꿰뚫습니다.",
        "skills": [
            {"k": "LMB/J", "n": "별빛 속사"},
            {"k": "Q", "n": "관통 차지샷"},
            {"k": "E", "n": "바람 도약 사격"},
            {"k": "F", "n": "⚔ 충격 화살 차단"},
            {"k": "R", "n": "황금 숲의 화살비"},
        ],
        "trait": "원거리 지속 딜 + 회피 기동 · 정밀 관통",
    },
    {
        "slug": "10_machinist", "key": "machinist", "ko": "기공사", "roleKey": "ranged",
        "weapon": "마도 핸드캐논", "hp": 1280,
        "desc": "마도 탄창 과충전과 포격 레이저로 폭발적인 원거리 화력을 투사합니다.",
        "skills": [
            {"k": "LMB/J", "n": "마도 속사포"},
            {"k": "Q", "n": "고압 유탄 포격"},
            {"k": "E", "n": "오버클럭 장전"},
            {"k": "F", "n": "⚔ 전자 충격파"},
            {"k": "R", "n": "성광 궤도 포격"},
        ],
        "trait": "원거리 폭딜 + 부위 파괴 · 과충전 버스트",
    },
    {
        "slug": "11_nebula_mage", "key": "nebula", "ko": "성운술사", "roleKey": "caster",
        "weapon": "천구의 아스트롤라베", "hp": 1200,
        "desc": "성운 혼천의로 광역 별빛 폭격과 시공 붕괴를 일으키는 마법 딜러입니다.",
        "skills": [
            {"k": "LMB/J", "n": "성운 파편탄"},
            {"k": "Q", "n": "유성우 낙하"},
            {"k": "E", "n": "별자리 증폭진"},
            {"k": "F", "n": "⚔ 성광 파동 차단"},
            {"k": "R", "n": "초신성 아스트라"},
        ],
        "trait": "광역 마법 폭딜 + 시너지 증폭 · 장거리 캐스팅",
    },
    {
        "slug": "12_causality_mage", "key": "causality", "ko": "인과술사", "roleKey": "caster",
        "weapon": "인과의 황금 시계 고리", "hp": 1220,
        "desc": "인과율 표식을 축적한 뒤 한 번에 폭발시키는 고점형 설계 캐스터입니다.",
        "skills": [
            {"k": "LMB/J", "n": "인과 절단호"},
            {"k": "Q", "n": "운명의 균열"},
            {"k": "E", "n": "인과율 각인"},
            {"k": "F", "n": "⚔ 역전 단절파"},
            {"k": "R", "n": "종말의 시계 심판"},
        ],
        "trait": "표식 누적 폭딜 + 보스 약화 · 고점 캐스터",
    },
]

STAGES = [
    {
        "id": "stage1", "num": "Stage 1", "place": "마을 광장",
        "mapRel": r"UHD-4K\01_stage1_village_square_4608x2592.png",
        "crop": (1080, 608, 3528, 1984),
    },
    {
        "id": "stage2", "num": "Stage 2", "place": "태엽 온실",
        "mapRel": r"Native-1920x1080\02_stage2_glasshouse.png",
        "crop": (420, 236, 1500, 844),
    },
    {
        "id": "stage3", "num": "Stage 3", "place": "종탑 성당",
        "mapRel": r"Native-1920x1080\03_stage3_bell_tower.png",
        "crop": (420, 236, 1500, 844),
    },
]


def load_map_webp(rel_path, crop_box, out_size=(800, 450), quality=74):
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


def pack_assets(map_size=(800, 450), map_q=74):
    icons = {
        "s3": load_svg_style("prism_sq_g2"),
        "pure": load_svg_style("pure_symbol"),
    }
    maps = {s["id"]: load_map_webp(s["mapRel"], s["crop"], map_size, map_q) for s in STAGES}

    roster_data = []
    for c in ROSTER:
        rm = ROLE_META[c["roleKey"]]
        roster_data.append({
            "slug": c["slug"], "key": c["key"], "ko": c["ko"],
            "roleKey": c["roleKey"], "roleKo": rm["ko"],
            "roleCol": rm["color"], "roleBg": rm["bg"], "roleGlow": rm["glow"],
            "weapon": c["weapon"], "hp": c["hp"], "desc": c["desc"],
            "skills": c["skills"], "trait": c["trait"],
        })

    stage_data = [{"id": s["id"], "num": s["num"], "place": s["place"]} for s in STAGES]
    return {"roster": roster_data, "stages": stage_data, "icons": icons, "maps": maps}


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
<title>ASTELLA 2D — 멀티플레이 대기실 심볼 심플 시안 5종</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@500;700;800;900&display=swap" rel="stylesheet">
<style>
  *, *::before, *::after {{ box-sizing: border-box; }}
{shell_css}

  /* =====================================================================
     16:9 SYMBOL-FIRST SIMPLE LOBBY VIEWPORT
     ===================================================================== */
  .viewport {{
    position: relative; width: 100%; aspect-ratio: 16 / 9;
    background: #0a0c16; border-radius: var(--radius, 8px);
    overflow: hidden; border: 1px solid rgba(223,197,138,0.28);
    container-type: inline-size; user-select: none;
    box-shadow: 0 16px 40px rgba(0,0,0,0.48);
    font-family: 'Noto Sans KR', system-ui, sans-serif;
    color: #f8f6f0; word-break: keep-all;
  }}
  .vp-bg {{
    position: absolute; inset: 0; width: 100%; height: 100%;
    object-fit: cover; display: block;
    filter: saturate(0.84) brightness(0.44) contrast(1.06);
    transform: scale(1.02);
  }}
  .vp-bg.bright {{ filter: saturate(0.92) brightness(0.58) contrast(1.05); }}
  .vp-tint {{
    position: absolute; inset: 0; pointer-events: none;
    background:
      radial-gradient(ellipse at 50% 42%, rgba(28,22,52,0.16) 0%, rgba(9,11,22,0.74) 86%),
      linear-gradient(180deg, rgba(8,10,20,0.70) 0%, rgba(8,10,20,0.18) 18%, rgba(8,10,20,0.22) 80%, rgba(8,10,20,0.80) 100%);
  }}
  .vp-tint.open {{
    background:
      radial-gradient(ellipse at 50% 48%, rgba(36,28,68,0.06) 0%, rgba(8,10,22,0.72) 84%),
      linear-gradient(180deg, rgba(8,10,20,0.64) 0%, rgba(8,10,20,0.08) 22%, rgba(8,10,20,0.14) 76%, rgba(8,10,20,0.78) 100%);
  }}
  .stage-root {{
    position: absolute; inset: 0; z-index: 2;
    display: flex; flex-direction: column;
    padding: clamp(11px, 1.6cqw, 22px) clamp(15px, 2.3cqw, 32px) clamp(9px, 1.2cqw, 16px);
    gap: clamp(7px, 0.95cqw, 13px);
  }}
  .num {{ font-variant-numeric: tabular-nums; }}
  .ico-svg {{
    display: inline-flex; align-items: center; justify-content: center; flex-shrink: 0;
    filter: drop-shadow(0 2px 6px rgba(0,0,0,0.65));
  }}
  .ico-svg svg {{ width: 100%; height: 100%; display: block; }}

  /* Shared S3 Chamfered Gold Frame Primitives */
  .s3-frame {{
    position: relative; padding: 1.1px;
    background: linear-gradient(135deg, rgba(255,245,214,0.82) 0%, rgba(217,190,130,0.56) 46%, rgba(126,98,54,0.44) 78%, rgba(232,206,142,0.72) 100%);
    clip-path: polygon(var(--c, 9px) 0, 100% 0, 100% calc(100% - var(--c, 9px)), calc(100% - var(--c, 9px)) 100%, 0 100%, 0 var(--c, 9px));
    filter: drop-shadow(0 4px 12px rgba(3,6,14,0.68));
  }}
  .s3-frame.subtle {{
    background: linear-gradient(135deg, rgba(236,214,158,0.36) 0%, rgba(132,148,196,0.22) 52%, rgba(214,186,122,0.30) 100%);
  }}
  .s3-frame.sel {{
    background: linear-gradient(135deg, #fff8dc 0%, #f0cf80 48%, #9c7938 100%);
    filter: drop-shadow(0 0 9px rgba(246,214,132,0.40)) drop-shadow(0 4px 10px rgba(3,6,14,0.8));
  }}
  .s3-in {{
    width: 100%; height: 100%;
    background: linear-gradient(180deg, rgba(16,21,39,0.90) 0%, rgba(10,13,26,0.94) 100%);
    clip-path: inherit; position: relative;
  }}
  .s3-in.glass {{
    background: linear-gradient(180deg, rgba(15,20,38,0.78) 0%, rgba(9,12,24,0.86) 100%);
    backdrop-filter: blur(6px); -webkit-backdrop-filter: blur(6px);
  }}
  .s3-in.sel-bg {{
    background: linear-gradient(145deg, rgba(56,52,92,0.92) 0%, rgba(22,26,50,0.96) 100%);
  }}

  /* Header & Footer */
  .lb-head {{ display: flex; align-items: center; justify-content: space-between; gap: 10px; flex-shrink: 0; }}
  .lb-brand {{ display: flex; align-items: baseline; gap: clamp(6px, 0.9cqw, 12px); flex-wrap: wrap; }}
  .lb-title {{
    font-size: clamp(14px, 1.95cqw, 24px); font-weight: 900; letter-spacing: -0.02em; color: #fffdf8;
    text-shadow: 0 2px 6px rgba(0,0,0,0.88);
  }}
  .lb-title em {{ font-style: normal; color: #f6df9e; }}
  .lb-meta {{
    display: flex; align-items: center; gap: 8px; flex-wrap: wrap;
    font-size: clamp(8.5px, 0.95cqw, 11.5px); color: #cdd7ee; font-weight: 700;
  }}
  .host-pill {{
    display: inline-flex; align-items: center; gap: 4px; padding: 1.5px 7px;
    background: rgba(246,214,132,0.16); border: 1px solid rgba(246,214,132,0.55);
    border-radius: 3px; color: #ffe8a3; font-weight: 800;
  }}
  .cnt-pips {{ display: inline-flex; align-items: center; gap: 3px; }}
  .pip {{ width: 6px; height: 6px; transform: rotate(45deg); background: #5ce6a0; box-shadow: 0 0 5px rgba(92,230,160,0.8); }}
  .pip.off {{ background: rgba(255,255,255,0.22); box-shadow: none; }}
  .leave-btn {{
    appearance: none; cursor: pointer; font-family: inherit;
    padding: clamp(4px, 0.5cqw, 7px) clamp(10px, 1.3cqw, 16px);
    background: linear-gradient(180deg, rgba(28,34,56,0.92), rgba(14,18,32,0.96));
    border: 1px solid rgba(217,190,130,0.5); color: #f0e8d4;
    font-size: clamp(8.5px, 0.95cqw, 11.5px); font-weight: 800;
    clip-path: polygon(6px 0, 100% 0, 100% calc(100% - 6px), calc(100% - 6px) 100%, 0 100%, 0 6px);
  }}
  .leave-btn:hover {{ background: rgba(168,48,68,0.45); border-color: #ff8e9e; color: #fff; }}

  .lb-foot {{
    flex-shrink: 0; display: flex; align-items: center; justify-content: space-between; gap: 8px;
    padding-top: 2px; font-size: clamp(7.5px, 0.86cqw, 10.5px); color: #b8c4de; font-weight: 600;
    text-shadow: 0 1px 3px rgba(0,0,0,0.95);
  }}
  .key-inline {{ display: inline-flex; align-items: center; gap: 4px; margin-right: clamp(6px, 0.8cqw, 11px); }}
  .kcap {{
    display: inline-block; padding: 0.5px 4.5px; border-radius: 2.5px;
    background: rgba(18,24,44,0.92); border: 1px solid rgba(217,190,130,0.58);
    color: #fff3d2; font-size: 0.9em; font-weight: 800; line-height: 1.25;
  }}

  /* Shared Controls & Chips */
  .sec-lbl {{
    display: flex; align-items: center; justify-content: space-between;
    font-size: clamp(8.5px, 0.96cqw, 11.5px); font-weight: 800; color: #f6df9e;
    letter-spacing: -0.01em; padding: 0 2px; text-shadow: 0 1px 3px rgba(0,0,0,0.9);
  }}
  .sec-lbl span {{ color: #a7b4d2; font-weight: 600; font-size: 0.9em; }}

  .arr-btn {{
    width: clamp(19px, 2.1cqw, 25px); height: clamp(19px, 2.1cqw, 25px);
    border: 1px solid rgba(217,190,130,0.62); background: rgba(16,22,40,0.92);
    color: #ffe8a8; font-weight: 900; font-size: clamp(9px, 1cqw, 12px);
    cursor: pointer; display: inline-flex; align-items: center; justify-content: center;
    clip-path: polygon(4px 0, 100% 0, 100% calc(100% - 4px), calc(100% - 4px) 100%, 0 100%, 0 4px);
  }}
  .arr-btn:hover {{ background: rgba(217,190,130,0.28); color: #fff; }}

  /* Minimal Keycap Skill Chips (No noisy extra thumbnails!) */
  .sk-wrap {{ display: flex; flex-wrap: wrap; gap: 5px; }}
  .sk-chip {{
    display: inline-flex; align-items: center; gap: 5px;
    padding: 3px 8px 3px 4px;
    background: rgba(10,14,28,0.88); border: 1px solid rgba(217,190,130,0.32);
    border-radius: 3px; font-size: clamp(7.8px, 0.88cqw, 10.8px); font-weight: 700; color: #eef3ff;
    white-space: nowrap;
  }}
  .sk-chip b {{
    display: inline-block; padding: 0.5px 5px; border-radius: 2px;
    background: rgba(246,223,158,0.14); border: 1px solid rgba(246,223,158,0.45);
    color: #ffe8a8; font-size: 0.88em; font-weight: 800; line-height: 1.25;
  }}
  .trait-line {{ font-size: clamp(7.8px, 0.86cqw, 10.5px); color: #9de8ff; font-weight: 700; }}

  /* Start CTA */
  .cta-wrap {{ --c: 10px; cursor: pointer; }}
  .cta-btn {{
    width: 100%; border: none; cursor: pointer; font-family: inherit;
    padding: clamp(9px, 1.15cqw, 14px) 14px;
    background: linear-gradient(135deg, #3bd48c 0%, #24a46a 52%, #19784e 100%);
    color: #081c12; font-size: clamp(11px, 1.38cqw, 16.5px); font-weight: 900;
    letter-spacing: -0.01em; display: flex; align-items: center; justify-content: center; gap: 8px;
    clip-path: inherit; text-shadow: 0 1px 0 rgba(255,255,255,0.38);
    box-shadow: inset 0 1px 0 rgba(255,255,255,0.5);
  }}
  .cta-btn.gold {{ background: linear-gradient(135deg, #fff1be 0%, #e5be68 48%, #b38432 100%); color: #191206; }}
  .cta-btn.wait {{ background: linear-gradient(180deg, #252c42, #181d2e); color: #8f9bb8; text-shadow: none; box-shadow: none; cursor: not-allowed; }}
  .cta-sub {{ font-size: clamp(7.5px, 0.85cqw, 10px); color: #9be8c2; font-weight: 700; text-align: center; margin-top: 3px; text-shadow: 0 1px 2px rgba(0,0,0,0.95); }}
  .cta-sub.wait {{ color: #9aa6c2; }}

  /* Stage Card (Clean Location Banner Only) */
  .st-card {{ --c: 9px; flex: 1; min-height: 0; }}
  .st-in {{
    padding: clamp(10px, 1.25cqw, 16px) clamp(12px, 1.4cqw, 18px);
    display: flex; flex-direction: column; justify-content: space-between; gap: 6px;
    background-size: cover; background-position: center;
  }}
  .st-head {{ display: flex; align-items: center; justify-content: space-between; }}
  .st-banner-center {{ margin: auto 0; display: flex; flex-direction: column; align-items: flex-start; gap: 3px; }}
  .st-badge {{
    display: inline-block; padding: 1.5px 7px;
    background: rgba(246,214,132,0.16); border: 1px solid rgba(246,214,132,0.55);
    color: #ffe8a3; font-size: clamp(7.5px, 0.85cqw, 10px); font-weight: 800; letter-spacing: 0.06em;
    clip-path: polygon(4px 0, 100% 0, 100% calc(100% - 4px), calc(100% - 4px) 100%, 0 100%, 0 4px);
  }}
  .st-name {{ font-size: clamp(13px, 1.65cqw, 20px); font-weight: 900; color: #fffdf8; text-shadow: 0 2px 6px rgba(0,0,0,0.95); letter-spacing: -0.02em; }}
  .st-dots {{ display: flex; align-items: center; gap: 5px; }}
  .st-dot {{ width: 16px; height: 3px; background: rgba(255,255,255,0.22); border-radius: 1px; }}
  .st-dot.on {{ background: #f6df9e; box-shadow: 0 0 6px rgba(246,223,158,0.7); }}

  /* Shared Party Rows (Symbol-Only Clean!) */
  .p-list {{ display: flex; flex-direction: column; gap: clamp(5px, 0.6cqw, 8px); }}
  .p-row {{ --c: 8px; }}
  .p-row-in {{
    padding: clamp(6px, 0.72cqw, 9px) clamp(9px, 1.1cqw, 14px);
    display: flex; align-items: center; gap: clamp(8px, 1cqw, 12px); position: relative;
  }}
  .p-row-in::before {{ content: ""; position: absolute; left: 0; top: 0; bottom: 0; width: 3px; background: var(--rc, #5cb8ff); }}
  .p-row.empty .p-row-in::before {{ background: rgba(255,255,255,0.2); }}
  .p-ico {{ width: clamp(26px, 3cqw, 36px); height: clamp(26px, 3cqw, 36px); }}
  .p-mid {{ flex: 1; min-width: 0; }}
  .p-nm {{ font-size: clamp(9.5px, 1.12cqw, 13.5px); font-weight: 900; color: #fff; display: flex; align-items: center; gap: 5px; }}
  .p-nm.host {{ color: #ffe699; }}
  .p-sub {{ font-size: clamp(7.5px, 0.86cqw, 10.5px); color: #a8b7d4; font-weight: 600; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }}
  .p-st {{ font-size: clamp(8px, 0.92cqw, 11px); font-weight: 800; padding: 2px 8px; border-radius: 3px; white-space: nowrap; }}
  .p-st.host {{ color: #ffe699; background: rgba(246,214,132,0.14); border: 1px solid rgba(246,214,132,0.45); }}
  .p-st.ok   {{ color: #6ef0ad; background: rgba(68,216,142,0.14); border: 1px solid rgba(92,230,160,0.42); }}
  .p-st.open {{ color: #95a2be; background: rgba(255,255,255,0.06); border: 1px dashed rgba(255,255,255,0.22); }}

  /* =====================================================================
     CONCEPT L1 — SYMBOL-ONLY SIMPLE 2-COLUMN (RECOMMENDED)
     ===================================================================== */
  .l1-body {{ flex: 1; min-height: 0; display: grid; grid-template-columns: 1.24fr 0.96fr; gap: clamp(10px, 1.5cqw, 20px); }}
  .l1-col {{ display: flex; flex-direction: column; min-height: 0; gap: clamp(6px, 0.85cqw, 11px); }}
  .l1-grid {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: clamp(6px, 0.72cqw, 9px); }}
  .c-tile {{ --c: 7px; cursor: pointer; transition: transform .1s; }}
  .c-tile:hover {{ transform: translateY(-1px); }}
  .c-tile.locked {{ opacity: 0.48; cursor: not-allowed; }}
  .c-tile.locked:hover {{ transform: none; }}
  .c-tile-in {{
    padding: clamp(6px, 0.78cqw, 10px) clamp(7px, 0.85cqw, 11px);
    display: flex; align-items: center; gap: clamp(7px, 0.85cqw, 11px); position: relative;
  }}
  .c-tile-in::before {{ content: ""; position: absolute; left: 0; top: 0; bottom: 0; width: 2.5px; background: var(--rc, #5cb8ff); }}
  .c-sym {{ width: clamp(26px, 3.1cqw, 38px); height: clamp(26px, 3.1cqw, 38px); }}
  .c-info {{ min-width: 0; flex: 1; }}
  .c-name {{ font-size: clamp(9px, 1.02cqw, 12.5px); font-weight: 800; color: #fff; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }}
  .c-role {{ font-size: clamp(7.2px, 0.82cqw, 9.8px); font-weight: 800; color: var(--rc, #5cb8ff); margin-top: 1px; }}
  .c-lock-tag {{
    position: absolute; top: 3px; right: 5px;
    font-size: clamp(6.5px, 0.72cqw, 8.5px); font-weight: 900; color: #ff9ab2;
    background: rgba(14,10,24,0.88); padding: 0.5px 4px; border-radius: 2px;
  }}

  .l1-detail {{ flex: 1; min-height: 0; --c: 10px; }}
  .l1-detail-in {{
    padding: clamp(11px, 1.4cqw, 18px); display: flex; flex-direction: column; justify-content: center; gap: clamp(9px, 1.1cqw, 14px);
  }}
  .hero-top {{ display: flex; align-items: center; gap: clamp(12px, 1.5cqw, 19px); }}
  .sym-pedestal {{
    width: clamp(56px, 6.8cqw, 82px); height: clamp(56px, 6.8cqw, 82px); flex-shrink: 0;
    display: flex; align-items: center; justify-content: center;
    background: radial-gradient(circle at 50% 50%, var(--rg, rgba(92,184,255,0.34)) 0%, rgba(12,16,32,0.5) 70%);
    border: 1px solid rgba(217,190,130,0.45);
    clip-path: polygon(8px 0, 100% 0, 100% calc(100% - 8px), calc(100% - 8px) 100%, 0 100%, 0 8px);
  }}
  .sym-pedestal .ico-svg {{ width: 76%; height: 76%; }}
  .hero-name {{ font-size: clamp(12.5px, 1.5cqw, 18px); font-weight: 900; color: #fffdf8; display: flex; align-items: baseline; gap: 7px; flex-wrap: wrap; }}
  .hero-sub {{ font-size: clamp(8.5px, 0.96cqw, 11.5px); font-weight: 700; color: #f6e0a4; margin-top: 2px; }}
  .hero-desc {{ font-size: clamp(8.2px, 0.95cqw, 11.5px); color: #cdd8ee; margin-top: 4px; line-height: 1.38; }}
  .hero-divider {{ height: 1px; background: linear-gradient(90deg, rgba(217,190,130,0.45), rgba(217,190,130,0.12), transparent); }}

  /* =====================================================================
     CONCEPT L2 — MINIMAL CREST SHOWCASE (CENTER 4 EMBLEM MEDALLIONS)
     ===================================================================== */
  .l2-body {{ flex: 1; min-height: 0; display: grid; grid-template-columns: 0.72fr 1.38fr 0.82fr; gap: clamp(9px, 1.3cqw, 17px); }}
  .l2-left {{ display: flex; flex-direction: column; gap: 7px; min-height: 0; }}
  .l2-grid {{ display: grid; grid-template-columns: repeat(3, 1fr); grid-auto-rows: 1fr; gap: clamp(5px, 0.62cqw, 8px); flex: 1; min-height: 0; }}
  .l2-tile {{ --c: 6px; cursor: pointer; }}
  .l2-tile.locked {{ opacity: 0.45; cursor: not-allowed; }}
  .l2-tile-in {{
    padding: 5px 4px; display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 4px; text-align: center;
  }}
  .l2-tile .ico-svg {{ width: clamp(28px, 3.4cqw, 42px); height: clamp(28px, 3.4cqw, 42px); }}
  .l2-tile .nm {{ font-size: clamp(7.2px, 0.82cqw, 9.8px); font-weight: 800; color: #eef3ff; white-space: nowrap; }}
  .l2-tile .lk {{ position: absolute; top: 3px; right: 4px; font-size: 7.5px; font-weight: 900; color: #ff9ab2; }}

  .l2-center {{ position: relative; display: flex; flex-direction: column; justify-content: space-between; min-height: 0; }}
  .l2-stage-pill {{ align-self: center; width: 88%; --c: 8px; }}
  .l2-stage-in {{ padding: clamp(7px, 0.85cqw, 11px) clamp(10px, 1.2cqw, 16px); display: flex; align-items: center; justify-content: space-between; gap: 8px; }}
  .l2-crest-stage {{
    flex: 1; display: flex; align-items: center; justify-content: center; padding: 0 2%;
  }}
  .l2-squad {{ width: 100%; display: grid; grid-template-columns: repeat(4, 1fr); gap: clamp(7px, 0.9cqw, 11px); align-items: center; }}
  .l2-medallion {{
    display: flex; flex-direction: column; align-items: center; gap: 7px;
  }}
  .l2-medallion.mid {{ transform: translateY(-10%); }}
  .l2-orb {{
    width: clamp(64px, 8.2cqw, 98px); height: clamp(64px, 8.2cqw, 98px);
    display: flex; align-items: center; justify-content: center; position: relative;
    background: radial-gradient(circle at 50% 45%, var(--rg, rgba(92,184,255,0.34)) 0%, rgba(10,14,28,0.88) 72%);
    border: 1.5px solid var(--rc, #5cb8ff);
    clip-path: polygon(50% 0%, 93% 25%, 93% 75%, 50% 100%, 7% 75%, 7% 25%);
    box-shadow: 0 0 20px var(--rg, rgba(92,184,255,0.3));
  }}
  .l2-orb .ico-svg {{ width: 58%; height: 58%; }}
  .l2-tag {{
    padding: 4px 8px; text-align: center; width: 100%;
    background: rgba(10,14,28,0.88); border: 1px solid rgba(217,190,130,0.42);
    clip-path: polygon(5px 0, 100% 0, 100% calc(100% - 5px), calc(100% - 5px) 100%, 0 100%, 0 5px);
  }}
  .l2-tag .tn {{ font-size: clamp(8.2px, 0.95cqw, 11.5px); font-weight: 900; color: #fff; }}
  .l2-tag .ts {{ font-size: clamp(6.8px, 0.78cqw, 9.2px); font-weight: 800; color: #6ef0ad; margin-top: 1px; }}
  .l2-tag .ts.host {{ color: #ffe699; }}
  .l2-tag .ts.open {{ color: #95a2be; }}

  .l2-right {{ display: flex; flex-direction: column; gap: clamp(7px, 0.85cqw, 11px); min-height: 0; }}
  .l2-hero-card {{ flex: 1; min-height: 0; --c: 10px; }}
  .l2-hero-in {{ padding: clamp(11px, 1.3cqw, 16px); display: flex; flex-direction: column; justify-content: flex-start; gap: clamp(8px, 0.95cqw, 11px); }}

  /* =====================================================================
     CONCEPT L3 — WIDE 4-CARD SYMBOL DECK (FF14 / GENSHIN CLEAN)
     ===================================================================== */
  .l3-body {{ flex: 1; min-height: 0; display: flex; flex-direction: column; gap: clamp(8px, 1cqw, 13px); }}
  .l3-party-band {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: clamp(8px, 1.1cqw, 14px); flex: 0.95; min-height: 0; }}
  .l3-pcard {{ --c: 10px; }}
  .l3-pcard-in {{
    padding: clamp(9px, 1.1cqw, 14px);
    display: flex; flex-direction: column; justify-content: space-between; align-items: center; text-align: center;
    position: relative; overflow: hidden;
  }}
  .l3-pcard-in::before {{ content: ""; position: absolute; inset: 0 0 auto 0; height: 2.5px; background: linear-gradient(90deg, transparent, var(--rc, #5cb8ff), transparent); }}
  .l3-ptop {{ width: 100%; display: flex; align-items: center; justify-content: space-between; }}
  .l3-sym-center {{
    flex: 1; display: flex; align-items: center; justify-content: center; width: 100%; position: relative;
  }}
  .l3-sym-center::before {{
    content: ""; position: absolute; width: clamp(64px, 8cqw, 96px); height: clamp(64px, 8cqw, 96px); border-radius: 50%;
    background: radial-gradient(circle, var(--rg, rgba(92,184,255,0.34)) 0%, transparent 70%);
  }}
  .l3-sym-center .ico-svg {{ width: clamp(46px, 5.8cqw, 70px); height: clamp(46px, 5.8cqw, 70px); position: relative; z-index: 1; }}
  .l3-bot-band {{ flex: 1.12; min-height: 0; display: grid; grid-template-columns: 1.38fr 0.92fr; gap: clamp(9px, 1.25cqw, 17px); }}
  .l3-roster-panel {{ --c: 9px; }}
  .l3-roster-in {{ padding: clamp(9px, 1.1cqw, 14px); display: flex; flex-direction: column; justify-content: space-between; gap: 8px; }}
  .l3-grid-6x2 {{ display: grid; grid-template-columns: repeat(6, 1fr); grid-auto-rows: 1fr; gap: clamp(5px, 0.65cqw, 8px); flex: 1; min-height: 0; }}
  .l3-mini-tile {{ --c: 6px; cursor: pointer; }}
  .l3-mini-tile.locked {{ opacity: 0.45; cursor: not-allowed; }}
  .l3-mini-in {{
    padding: 5px 4px; display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 4px; text-align: center;
  }}
  .l3-mini-in .ico-svg {{ width: clamp(26px, 3.1cqw, 38px); height: clamp(26px, 3.1cqw, 38px); }}
  .l3-mini-in .nm {{ font-size: clamp(7.2px, 0.8cqw, 9.5px); font-weight: 800; color: #eef3ff; white-space: nowrap; }}
  .l3-launch-col {{ display: flex; flex-direction: column; gap: clamp(6px, 0.8cqw, 10px); min-height: 0; }}

  /* =====================================================================
     CONCEPT L4 — ROYAL EMBLEM CODEX (3-COLUMN PRESTIGE TRIPTYCH)
     ===================================================================== */
  .l4-body {{ flex: 1; min-height: 0; display: grid; grid-template-columns: 0.88fr 1.12fr 0.94fr; gap: clamp(9px, 1.25cqw, 17px); }}
  .l4-roster-2col {{ display: grid; grid-template-columns: repeat(2, 1fr); grid-auto-rows: 1fr; gap: clamp(5px, 0.6cqw, 7px); flex: 1; min-height: 0; }}
  .l4-monument {{ --c: 12px; flex: 1; min-height: 0; }}
  .l4-mon-in {{
    padding: clamp(12px, 1.4cqw, 18px);
    display: flex; flex-direction: column; justify-content: space-between; align-items: center; text-align: center; gap: 7px;
    background: radial-gradient(circle at 50% 24%, rgba(62,48,108,0.58) 0%, rgba(12,15,30,0.96) 70%);
  }}
  .l4-diamond {{
    width: clamp(76px, 9.4cqw, 112px); height: clamp(76px, 9.4cqw, 112px);
    position: relative; display: flex; align-items: center; justify-content: center;
  }}
  .l4-diamond::before {{
    content: ""; position: absolute; inset: 10%; transform: rotate(45deg);
    border: 1.5px solid rgba(246,214,132,0.72);
    background: radial-gradient(circle, var(--rg, rgba(92,184,255,0.34)), rgba(10,14,28,0.86));
    box-shadow: 0 0 20px var(--rg, rgba(92,184,255,0.28));
  }}
  .l4-diamond .ico-svg {{ position: relative; z-index: 1; width: 54%; height: 54%; }}
  .l4-hp-bar {{
    width: 82%; height: clamp(8px, 0.9cqw, 11px);
    background: #0b0f1e; border: 1px solid rgba(217,190,130,0.65); padding: 1px;
    clip-path: polygon(3px 0, 100% 0, 100% calc(100% - 3px), calc(100% - 3px) 100%, 0 100%, 0 3px);
  }}
  .l4-hp-fill {{ height: 100%; background: linear-gradient(90deg, #1b7a48, #38c47a); clip-path: inherit; }}
  .l4-sk-list {{ width: 100%; display: flex; flex-direction: column; gap: 4px; text-align: left; }}
  .l4-sk-row {{
    display: flex; align-items: center; gap: 8px; padding: 3.5px 8px;
    background: rgba(8,11,22,0.76); border: 1px solid rgba(217,190,130,0.22); border-radius: 3px;
    font-size: clamp(7.8px, 0.88cqw, 10.5px);
  }}
  .l4-sk-row b {{
    color: #ffe8a8; min-width: clamp(32px, 3.6cqw, 44px); text-align: center;
    padding: 0.5px 4px; border-radius: 2px;
    background: rgba(246,223,158,0.12); border: 1px solid rgba(246,223,158,0.38);
    font-size: 0.88em;
  }}
  .l4-sk-row span {{ color: #eef3ff; font-weight: 700; }}
  .l4-right {{ display: flex; flex-direction: column; gap: clamp(6px, 0.75cqw, 10px); min-height: 0; }}

  /* =====================================================================
     CONCEPT L5 — ULTRA-CLEAN TACTICAL SYMBOL COMMAND
     ===================================================================== */
  .l5-body {{ flex: 1; min-height: 0; display: grid; grid-template-columns: 1.28fr 0.92fr; gap: clamp(10px, 1.4cqw, 18px); }}
  .l5-panel {{
    background: rgba(11,14,24,0.88);
    border: 1px solid rgba(174,194,236,0.20); border-top: 2px solid #dfc280;
    clip-path: polygon(0 0, 100% 0, 100% calc(100% - 10px), calc(100% - 10px) 100%, 0 100%);
    padding: clamp(9px, 1.1cqw, 14px);
    display: flex; flex-direction: column; gap: clamp(7px, 0.85cqw, 11px); min-height: 0;
  }}
  .l5-tile {{
    background: rgba(20,25,40,0.92); border: 1px solid rgba(174,194,236,0.16);
    border-left: 3px solid var(--rc, #5cb8ff);
    padding: clamp(9px, 1.15cqw, 14px) clamp(8px, 0.95cqw, 12px);
    display: flex; align-items: center; gap: 9px; position: relative; cursor: pointer;
    clip-path: polygon(0 0, 100% 0, 100% calc(100% - 6px), calc(100% - 6px) 100%, 0 100%);
  }}
  .l5-tile.sel {{
    background: linear-gradient(135deg, rgba(44,58,92,0.96), rgba(22,30,54,0.96));
    border-color: #f6df9e; border-left-color: #ffe8a3;
    box-shadow: inset 0 0 0 1px rgba(246,223,158,0.45);
  }}
  .l5-tile.locked {{ opacity: 0.44; cursor: not-allowed; }}
  .l5-prow {{
    background: rgba(18,23,38,0.92); border: 1px solid rgba(174,194,236,0.16);
    border-left: 3px solid var(--rc, #5cb8ff);
    padding: clamp(6px, 0.72cqw, 9px) clamp(9px, 1.1cqw, 13px);
    display: flex; align-items: center; gap: 10px;
    clip-path: polygon(0 0, 100% 0, 100% calc(100% - 7px), calc(100% - 7px) 100%, 0 100%);
  }}
  .l5-cta {{
    width: 100%; border: none; cursor: pointer; font-family: inherit;
    padding: clamp(10px, 1.3cqw, 16px) 16px;
    background: linear-gradient(90deg, #32d68a 0%, #56e8a4 50%, #f5d882 100%);
    color: #091811; font-size: clamp(11.5px, 1.45cqw, 17px); font-weight: 900;
    letter-spacing: 0.02em; display: flex; align-items: center; justify-content: center; gap: 8px;
    clip-path: polygon(10px 0, 100% 0, 100% calc(100% - 10px), calc(100% - 10px) 100%, 0 100%, 0 10px);
    box-shadow: 0 4px 16px rgba(56,220,144,0.35);
  }}
  .l5-cta.wait {{ background: #1c2233; color: #7f8ba8; box-shadow: none; cursor: not-allowed; }}
</style>
</head>
<body>
<div class="wrap">
  <div class="top-head">
    <div>
      <div class="top-title">ASTELLA 2D · 심볼 중심 심플 대기실 UI 시안 5종 (도트·보스 정보 제거)</div>
      <div class="top-sub">캐릭터 도트와 보스 정보를 모두 덜어내고 전용 직업 심볼과 깔끔한 타이포·스테이지 배너만으로 정돈한 5가지 시안입니다.</div>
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
    <div class="vp-tint" id="vpTint"></div>
    <div class="stage-root" id="stageRoot"></div>
  </div>

  <div class="concept-note" id="conceptNote"></div>
</div>

<script>
const A = {data_json};

const CONCEPTS = [
  {{ id: 'L1', label: 'L1. 심플 프리즘 2단 (추천)', desc: '현재 대기실 구조를 유지하되 도트를 빼고 큼직한 전용 직업 심볼·키캡 스킬·스테이지 배너로 가장 깔끔하게 정돈한 실용 기준안입니다.' }},
  {{ id: 'L2', label: 'L2. 성소 엠블럼 진형', desc: '중앙 성소 바닥 위에 4인 파티의 대형 육각 직업 문장이 나란히 떠 있는 미니멀 쇼케이스형 대기실입니다.' }},
  {{ id: 'L3', label: 'L3. 상단 4인 심볼 카드', desc: '상단 4개 대형 파티 카드에 각 직업 심볼과 준비 상태를 시원하게 배치하고 하단에 6×2 초간결 직업 선택과 스테이지 배너를 둔 와이드형입니다.' }},
  {{ id: 'L4', label: 'L4. 성전 기사단 문장 명부', desc: '좌측 심볼 명부 · 중앙 대형 다이아 문장 쇼케이스 · 우측 원정대/스테이지로 나눈 고급 다크 골드 3단 시안입니다.' }},
  {{ id: 'L5', label: 'L5. 택티컬 심볼 커맨드', desc: '장식을 최소화하고 역할 컬러 띠·직업 심볼·고대비 START 버튼으로 초고속 시인성에 집중한 현대적 Co-op 시안입니다.' }}
];

const BY_KEY = Object.fromEntries(A.roster.map(c => [c.key, c]));

let conceptId = 'L1';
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
  else slots.push({{ slot: 'P4', name: '빈 슬롯 (P4)', host: false, ready: false, char: null }});
  return slots;
}}

function headerHtml() {{
  const curCnt = fullParty ? 4 : 3;
  const pips = [1,2,3,4].map(i => `<span class="pip ${{i <= curCnt ? '' : 'off'}}"></span>`).join('');
  return `
  <div class="lb-head">
    <div>
      <div class="lb-brand">
        <div class="lb-title"><em>ASTELLA</em> · 멀티플레이 대기방</div>
        <span class="host-pill">★ 방장</span>
      </div>
      <div class="lb-meta">
        <span class="num">접속 주소: 127.0.0.1:27720 (UDP 27720)</span>
        <span>·</span>
        <span class="num">현재 인원 <b style="color:#fff">${{curCnt}} / 4</b></span>
        <span class="cnt-pips">${{pips}}</span>
      </div>
    </div>
    <button type="button" class="leave-btn">방 나가기</button>
  </div>`;
}}

function footerHtml() {{
  return `
  <div class="lb-foot">
    <div>
      <span class="key-inline"><span class="kcap">WASD</span>이동</span>
      <span class="key-inline"><span class="kcap">LMB/J</span>기본</span>
      <span class="key-inline"><span class="kcap">Q</span>주력</span>
      <span class="key-inline"><span class="kcap">E</span>지원</span>
      <span class="key-inline"><span class="kcap">F</span>⚔ 정면 카운터</span>
      <span class="key-inline"><span class="kcap">R</span>궁극기</span>
      <span class="key-inline"><span class="kcap">SPACE</span>무적 대시</span>
    </div>
    <div style="color:#f6df9e;font-weight:800">백어택 +15%</div>
  </div>`;
}}

function stageDotsHtml() {{
  return `<div class="st-dots">${{A.stages.map((_, i) => `<span class="st-dot ${{i === stageIdx ? 'on' : ''}}"></span>`).join('')}}</div>`;
}}

function stageCardHtml(st, titleLbl = '현재 스테이지') {{
  return `
    <div class="s3-frame st-card">
      <div class="s3-in st-in" style="background-image:linear-gradient(90deg, rgba(10,13,26,0.88) 0%, rgba(11,15,30,0.68) 55%, rgba(11,15,30,0.42) 100%), url('${{A.maps[st.id]}}')">
        <div class="st-head">
          <span style="font-size:clamp(8px,0.9cqw,10.5px);font-weight:800;color:#f6df9e">${{titleLbl}}</span>
          <div style="display:flex;gap:4px">
            <button type="button" class="arr-btn" data-st-dir="-1">◀</button>
            <button type="button" class="arr-btn" data-st-dir="1">▶</button>
          </div>
        </div>
        <div class="st-banner-center">
          <span class="st-badge num">${{st.num.toUpperCase()}}</span>
          <div class="st-name">${{st.num}} · ${{st.place}}</div>
        </div>
        ${{stageDotsHtml()}}
      </div>
    </div>`;
}}

function ctaHtml(st, {{ gold = false, tactical = false }} = {{}}) {{
  if (tactical) {{
    return `
      <div>
        <button type="button" class="l5-cta ${{fullParty ? '' : 'wait'}}">
          ${{fullParty ? '▶ GAME START · 4/4 READY' : 'WAITING FOR PARTY · 3/4'}}
        </button>
        <div class="cta-sub ${{fullParty ? '' : 'wait'}}">
          ${{fullParty ? `4명 전원 입장 완료 · ${{st.num}} ${{st.place}} 출격 가능` : '나머지 1명 입장 시 게임 스타트가 활성화됩니다.'}}
        </div>
      </div>`;
  }}
  return `
    <div>
      <div class="s3-frame ${{fullParty ? 'sel' : 'subtle'}} cta-wrap">
        <button type="button" class="cta-btn ${{fullParty ? (gold ? 'gold' : '') : 'wait'}}">
          ${{fullParty ? '게임 스타트 (4/4 준비 완료)' : '전원 입장 대기 중 (3/4)'}}
        </button>
      </div>
      <div class="cta-sub ${{fullParty ? '' : 'wait'}}">
        ${{fullParty ? `4명 전원 입장 완료 · ${{st.num}} ${{st.place}} 출격 가능` : '4명 전원 입장 시 [게임 스타트]가 활성화됩니다.'}}
      </div>
    </div>`;
}}

function renderL1(st, me, party, locked) {{
  const grid = A.roster.map(c => {{
    const isSel = c.key === myKey;
    const lk = locked[c.key];
    return `
    <div class="s3-frame ${{isSel ? 'sel' : 'subtle'}} c-tile ${{lk ? 'locked' : ''}}" data-pick="${{c.key}}" style="--rc:${{c.roleCol}}">
      <div class="s3-in ${{isSel ? 'sel-bg' : ''}} c-tile-in">
        <span class="ico-svg c-sym">${{ico(c.slug)}}</span>
        <div class="c-info">
          <div class="c-name">${{c.ko}}</div>
          <div class="c-role">${{c.roleKo}}</div>
        </div>
        ${{lk ? `<span class="c-lock-tag">${{lk}}</span>` : ''}}
      </div>
    </div>`;
  }}).join('');

  const pRows = party.map(p => {{
    if (!p.char) {{
      return `
      <div class="s3-frame subtle p-row empty">
        <div class="s3-in glass p-row-in">
          <div style="width:clamp(26px,3cqw,36px);height:clamp(26px,3cqw,36px);border:1px dashed rgba(255,255,255,0.25);border-radius:4px"></div>
          <div class="p-mid"><div class="p-nm" style="color:#8f9bb8">빈 자리 (${{p.slot}})</div><div class="p-sub">다른 플레이어 입장 대기 중...</div></div>
          <span class="p-st open">대기 중</span>
        </div>
      </div>`;
    }}
    return `
    <div class="s3-frame ${{p.host ? 'sel' : 'subtle'}} p-row" style="--rc:${{p.char.roleCol}}">
      <div class="s3-in glass p-row-in">
        <span class="ico-svg p-ico">${{ico(p.char.slug)}}</span>
        <div class="p-mid">
          <div class="p-nm ${{p.host ? 'host' : ''}}">${{p.name}}</div>
          <div class="p-sub">${{p.char.ko}} · <span style="color:${{p.char.roleCol}}">${{p.char.roleKo}}</span> (${{p.char.weapon}})</div>
        </div>
        <span class="p-st ${{p.host ? 'host' : 'ok'}}">${{p.host ? '방장 · 준비 완료' : '입장 완료'}}</span>
      </div>
    </div>`;
  }}).join('');

  const skHtml = me.skills.map(s => `<span class="sk-chip"><b>${{s.k}}</b>${{s.n}}</span>`).join('');

  return `
  ${{headerHtml()}}
  <div class="l1-body">
    <div class="l1-col">
      <div class="sec-lbl">1. 내 출전 직업 선택 <span>중복 선택 불가 · 변경 즉시 반영</span></div>
      <div class="l1-grid">${{grid}}</div>
      <div class="s3-frame l1-detail" style="--rc:${{me.roleCol}};--rg:${{me.roleGlow}}">
        <div class="s3-in glass l1-detail-in">
          <div class="hero-top">
            <div class="sym-pedestal"><span class="ico-svg">${{ico(me.slug)}}</span></div>
            <div style="flex:1;min-width:0">
              <div class="hero-name">
                <span>${{me.ko}}</span>
                <span style="font-size:0.72em;color:#cdd7ee;font-weight:700">(${{me.weapon}})</span>
              </div>
              <div class="hero-sub num"><span style="color:${{me.roleCol}}">${{me.roleKo}}</span> · 체력 ${{me.hp.toLocaleString()}}</div>
              <div class="hero-desc">${{me.desc}}</div>
            </div>
          </div>
          <div class="hero-divider"></div>
          <div class="sk-wrap">${{skHtml}}</div>
          <div class="trait-line">▸ ${{me.trait}}</div>
        </div>
      </div>
    </div>

    <div class="l1-col">
      <div class="sec-lbl">2. 참가 인원 <span>최대 4인 · 전원 입장 시 시작</span></div>
      <div class="p-list">${{pRows}}</div>
      ${{stageCardHtml(st, '현재 스테이지')}}
      ${{ctaHtml(st)}}
    </div>
  </div>
  ${{footerHtml()}}`;
}}

function renderL2(st, me, party, locked) {{
  const grid = A.roster.map(c => {{
    const isSel = c.key === myKey;
    const lk = locked[c.key];
    return `
    <div class="s3-frame ${{isSel ? 'sel' : 'subtle'}} l2-tile ${{lk ? 'locked' : ''}}" data-pick="${{c.key}}">
      <div class="s3-in ${{isSel ? 'sel-bg' : 'glass'}} l2-tile-in">
        ${{lk ? `<span class="lk">${{lk}}</span>` : ''}}
        <span class="ico-svg">${{ico(c.slug)}}</span>
        <span class="nm">${{c.ko}}</span>
      </div>
    </div>`;
  }}).join('');

  const squad = party.map((p, i) => {{
    const mid = (i === 1 || i === 2) ? 'mid' : '';
    if (!p.char) {{
      return `
      <div class="l2-medallion ${{mid}}">
        <div class="l2-orb" style="--rc:rgba(255,255,255,0.28);--rg:rgba(255,255,255,0.08)">
          <span style="font-size:10px;color:#8e9bb8;font-weight:800">OPEN</span>
        </div>
        <div class="l2-tag"><div class="tn" style="color:#8f9bb8">빈 슬롯</div><div class="ts open">입장 대기</div></div>
      </div>`;
    }}
    return `
    <div class="l2-medallion ${{mid}}" style="--rc:${{p.char.roleCol}};--rg:${{p.char.roleGlow}}">
      <div class="l2-orb"><span class="ico-svg">${{ico(p.char.slug)}}</span></div>
      <div class="l2-tag">
        <div class="tn">${{p.host ? '★ 방장' : p.char.ko}}</div>
        <div class="ts ${{p.host ? 'host' : ''}}">${{p.host ? `${{p.char.ko}} · 준비` : `${{p.slot}} 입장 완료`}}</div>
      </div>
    </div>`;
  }}).join('');

  const skHtml = me.skills.map(s => `<div class="l4-sk-row"><b>${{s.k}}</b><span>${{s.n}}</span></div>`).join('');

  return `
  ${{headerHtml()}}
  <div class="l2-body">
    <div class="l2-left">
      <div class="sec-lbl">직업 선택 <span>12종</span></div>
      <div class="l2-grid">${{grid}}</div>
    </div>

    <div class="l2-center">
      <div class="s3-frame l2-stage-pill">
        <div class="s3-in glass l2-stage-in">
          <button type="button" class="arr-btn" data-st-dir="-1">◀</button>
          <div style="text-align:center;min-width:0;flex:1;display:flex;flex-direction:column;align-items:center;gap:4px">
            <div style="font-size:clamp(11.5px,1.4cqw,17px);font-weight:900;color:#fffdf8">${{st.num}} · <span style="color:#f6df9e">${{st.place}}</span></div>
            ${{stageDotsHtml()}}
          </div>
          <button type="button" class="arr-btn" data-st-dir="1">▶</button>
        </div>
      </div>
      <div class="l2-crest-stage">
        <div class="l2-squad">${{squad}}</div>
      </div>
    </div>

    <div class="l2-right">
      <div class="s3-frame l2-hero-card" style="--rc:${{me.roleCol}};--rg:${{me.roleGlow}}">
        <div class="s3-in glass l2-hero-in">
          <div style="display:flex;align-items:center;gap:10px">
            <span class="ico-svg" style="width:clamp(32px,3.6cqw,44px);height:clamp(32px,3.6cqw,44px)">${{ico(me.slug)}}</span>
            <div style="min-width:0">
              <div style="font-size:clamp(11.5px,1.35cqw,16px);font-weight:900;color:#fff">${{me.ko}}</div>
              <div style="font-size:clamp(7.8px,0.88cqw,10.5px);color:#f6df9e;font-weight:700" class="num"><span style="color:${{me.roleCol}}">${{me.roleKo}}</span> · HP ${{me.hp.toLocaleString()}}</div>
            </div>
          </div>
          <div style="font-size:clamp(7.8px,0.88cqw,10.5px);color:#cdd8ee;line-height:1.38">${{me.desc}}</div>
          <div class="l4-hp-bar" style="width:100%"><div class="l4-hp-fill" style="width:${{Math.round((me.hp/1900)*100)}}%"></div></div>
          <div class="l4-sk-list">${{skHtml}}</div>
          <div class="trait-line" style="margin-top:auto">▸ ${{me.trait}}</div>
        </div>
      </div>
      ${{ctaHtml(st, {{ gold: true }})}}
    </div>
  </div>
  ${{footerHtml()}}`;
}}

function renderL3(st, me, party, locked) {{
  const pCards = party.map(p => {{
    if (!p.char) {{
      return `
      <div class="s3-frame subtle l3-pcard">
        <div class="s3-in glass l3-pcard-in" style="--rc:rgba(255,255,255,0.22);--rg:rgba(255,255,255,0.06)">
          <div class="l3-ptop"><span style="font-size:9px;font-weight:800;color:#8f9bb8">${{p.slot}}</span><span class="p-st open">대기 중</span></div>
          <div class="l3-sym-center"><span style="font-size:11px;color:#7e8aa6;font-weight:800">+ 빈 슬롯</span></div>
          <div style="font-size:9px;color:#8e9bb8;font-weight:700">파티원 입장 대기</div>
        </div>
      </div>`;
    }}
    return `
    <div class="s3-frame ${{p.host ? 'sel' : 'subtle'}} l3-pcard">
      <div class="s3-in glass l3-pcard-in" style="--rc:${{p.char.roleCol}};--rg:${{p.char.roleGlow}}">
        <div class="l3-ptop">
          <span style="font-size:clamp(8px,0.9cqw,10.5px);font-weight:800;color:${{p.char.roleCol}}">${{p.char.roleKo}}</span>
          <span class="p-st ${{p.host ? 'host' : 'ok'}}">${{p.host ? '★ 방장 · 준비' : '입장 완료'}}</span>
        </div>
        <div class="l3-sym-center"><span class="ico-svg">${{ico(p.char.slug)}}</span></div>
        <div>
          <div style="font-size:clamp(10px,1.18cqw,14px);font-weight:900;color:${{p.host ? '#ffe699' : '#fff'}}">${{p.name}}</div>
          <div style="font-size:clamp(7.5px,0.84cqw,10px);color:#b8c6e2;font-weight:700">${{p.char.ko}} · ${{p.char.weapon}}</div>
        </div>
      </div>
    </div>`;
  }}).join('');

  const grid6x2 = A.roster.map(c => {{
    const isSel = c.key === myKey;
    const lk = locked[c.key];
    return `
    <div class="s3-frame ${{isSel ? 'sel' : 'subtle'}} l3-mini-tile ${{lk ? 'locked' : ''}}" data-pick="${{c.key}}">
      <div class="s3-in ${{isSel ? 'sel-bg' : ''}} l3-mini-in">
        ${{lk ? `<span style="position:absolute;top:2px;right:4px;font-size:7px;font-weight:900;color:#ff9ab2">${{lk}}</span>` : ''}}
        <span class="ico-svg">${{ico(c.slug)}}</span>
        <span class="nm">${{c.ko}}</span>
      </div>
    </div>`;
  }}).join('');

  const skHtml = me.skills.map(s => `<span class="sk-chip"><b>${{s.k}}</b>${{s.n}}</span>`).join('');

  return `
  ${{headerHtml()}}
  <div class="l3-body">
    <div class="l3-party-band">${{pCards}}</div>
    <div class="l3-bot-band">
      <div class="s3-frame l3-roster-panel">
        <div class="s3-in glass l3-roster-in">
          <div class="sec-lbl" style="padding:0">내 출전 직업 선택 <span>${{me.ko}} (${{me.weapon}}) · HP ${{me.hp.toLocaleString()}}</span></div>
          <div class="l3-grid-6x2">${{grid6x2}}</div>
          <div class="sk-wrap">${{skHtml}}</div>
        </div>
      </div>
      <div class="l3-launch-col">
        ${{stageCardHtml(st, '현재 스테이지')}}
        ${{ctaHtml(st)}}
      </div>
    </div>
  </div>
  ${{footerHtml()}}`;
}}

function renderL4(st, me, party, locked) {{
  const grid = A.roster.map(c => {{
    const isSel = c.key === myKey;
    const lk = locked[c.key];
    return `
    <div class="s3-frame ${{isSel ? 'sel' : 'subtle'}} c-tile ${{lk ? 'locked' : ''}}" data-pick="${{c.key}}" style="--rc:${{c.roleCol}}">
      <div class="s3-in ${{isSel ? 'sel-bg' : ''}} c-tile-in" style="padding:5px 8px">
        <span class="ico-svg" style="width:clamp(22px,2.5cqw,30px);height:clamp(22px,2.5cqw,30px)">${{ico(c.slug)}}</span>
        <div class="c-info">
          <div class="c-name">${{c.ko}}</div>
          <div class="c-role">${{c.roleKo}}</div>
        </div>
        ${{lk ? `<span class="c-lock-tag">${{lk}}</span>` : ''}}
      </div>
    </div>`;
  }}).join('');

  const skRows = me.skills.map(s => `<div class="l4-sk-row"><b>${{s.k}}</b><span>${{s.n}}</span></div>`).join('');

  const pRows = party.map(p => {{
    if (!p.char) {{
      return `<div class="s3-frame subtle p-row empty"><div class="s3-in glass p-row-in" style="padding:5px 9px"><div class="p-mid"><div class="p-nm" style="color:#8f9bb8">빈 자리 (${{p.slot}})</div></div><span class="p-st open">대기</span></div></div>`;
    }}
    return `
    <div class="s3-frame ${{p.host ? 'sel' : 'subtle'}} p-row" style="--rc:${{p.char.roleCol}}">
      <div class="s3-in glass p-row-in" style="padding:5px 9px">
        <span class="ico-svg" style="width:clamp(22px,2.5cqw,30px);height:clamp(22px,2.5cqw,30px)">${{ico(p.char.slug)}}</span>
        <div class="p-mid">
          <div class="p-nm ${{p.host ? 'host' : ''}}">${{p.name}}</div>
          <div class="p-sub">${{p.char.ko}} · ${{p.char.roleKo}}</div>
        </div>
        <span class="p-st ${{p.host ? 'host' : 'ok'}}">${{p.host ? '방장' : '완료'}}</span>
      </div>
    </div>`;
  }}).join('');

  const hpPct = Math.round((me.hp / 1900) * 100);

  return `
  ${{headerHtml()}}
  <div class="l4-body">
    <div class="l1-col">
      <div class="sec-lbl">성전 기사단 명부 <span>12 직업</span></div>
      <div class="l4-roster-2col">${{grid}}</div>
    </div>

    <div class="s3-frame l4-monument" style="--rc:${{me.roleCol}};--rg:${{me.roleGlow}}">
      <div class="s3-in l4-mon-in">
        <div style="display:flex;align-items:baseline;gap:6px">
          <span style="font-size:clamp(13px,1.55cqw,18.5px);font-weight:900;color:#fff4d2">${{me.ko}}</span>
          <span style="font-size:clamp(8.5px,0.95cqw,11.5px);font-weight:800;color:${{me.roleCol}}">· ${{me.roleKo}}</span>
        </div>
        <div class="l4-diamond"><span class="ico-svg">${{ico(me.slug)}}</span></div>
        <div style="width:100%;display:flex;flex-direction:column;align-items:center;gap:4px">
          <div style="font-size:clamp(8.2px,0.92cqw,11px);color:#f6df9e;font-weight:800" class="num">${{me.weapon}} · HP ${{me.hp.toLocaleString()}}</div>
          <div class="l4-hp-bar"><div class="l4-hp-fill" style="width:${{hpPct}}%"></div></div>
          <div style="font-size:clamp(7.8px,0.88cqw,10.5px);color:#cdd8ee;line-height:1.36;max-width:94%">${{me.desc}}</div>
        </div>
        <div class="l4-sk-list">${{skRows}}</div>
        <div class="trait-line">▸ ${{me.trait}}</div>
      </div>
    </div>

    <div class="l4-right">
      <div class="sec-lbl">원정대 편성 <span>${{fullParty ? '4/4' : '3/4'}}</span></div>
      <div class="p-list">${{pRows}}</div>
      ${{stageCardHtml(st, '현재 스테이지')}}
      ${{ctaHtml(st, {{ gold: true }})}}
    </div>
  </div>
  ${{footerHtml()}}`;
}}

function renderL5(st, me, party, locked) {{
  const grid = A.roster.map(c => {{
    const isSel = c.key === myKey;
    const lk = locked[c.key];
    return `
    <div class="l5-tile ${{isSel ? 'sel' : ''}} ${{lk ? 'locked' : ''}}" data-pick="${{c.key}}" style="--rc:${{c.roleCol}}">
      <span class="ico-svg c-sym">${{ico(c.slug)}}</span>
      <div class="c-info">
        <div class="c-name">${{c.ko}}</div>
        <div class="c-role">${{c.roleKo}}</div>
      </div>
      ${{lk ? `<span class="c-lock-tag">LOCK · ${{lk}}</span>` : ''}}
    </div>`;
  }}).join('');

  const skHtml = me.skills.map(s => `<span class="sk-chip"><b>${{s.k}}</b>${{s.n}}</span>`).join('');

  const pRows = party.map(p => {{
    if (!p.char) {{
      return `<div class="l5-prow" style="--rc:rgba(255,255,255,0.2)"><div class="p-mid"><div class="p-nm" style="color:#8f9bb8">OPEN SLOT · ${{p.slot}}</div><div class="p-sub">Waiting for connection...</div></div><span class="p-st open">OPEN</span></div>`;
    }}
    return `
    <div class="l5-prow" style="--rc:${{p.char.roleCol}}">
      <span class="ico-svg p-ico">${{ico(p.char.slug)}}</span>
      <div class="p-mid">
        <div class="p-nm ${{p.host ? 'host' : ''}}">${{p.name}}</div>
        <div class="p-sub">${{p.char.ko}} · ${{p.char.weapon}}</div>
      </div>
      <span class="p-st ${{p.host ? 'host' : 'ok'}}">${{p.host ? 'HOST READY' : 'READY'}}</span>
    </div>`;
  }}).join('');

  return `
  ${{headerHtml()}}
  <div class="l5-body">
    <div class="l5-panel">
      <div class="sec-lbl" style="padding:0">01 // CLASS SELECT <span>12 PLAYABLE · NO DUPLICATES</span></div>
      <div class="l1-grid" style="flex:1;align-content:center;gap:clamp(7px,0.85cqw,11px)">${{grid}}</div>
      <div style="padding-top:9px;border-top:1px solid rgba(255,255,255,0.12);display:flex;flex-direction:column;gap:7px">
        <div style="display:flex;align-items:center;justify-content:space-between;gap:10px">
          <div style="display:flex;align-items:center;gap:10px">
            <span class="ico-svg" style="width:clamp(34px,4cqw,48px);height:clamp(34px,4cqw,48px)">${{ico(me.slug)}}</span>
            <div>
              <div style="font-size:clamp(11.5px,1.35cqw,16px);font-weight:900;color:#fff">${{me.ko}} <span style="font-size:0.78em;color:${{me.roleCol}}">[${{me.roleKo}}]</span></div>
              <div style="font-size:clamp(7.8px,0.88cqw,10.8px);color:#b8c7e4">${{me.desc}}</div>
            </div>
          </div>
          <div class="num" style="text-align:right;flex-shrink:0">
            <div style="font-size:clamp(7.5px,0.8cqw,9.5px);color:#9aa8c4;font-weight:800">MAX HP</div>
            <div style="font-size:clamp(12px,1.45cqw,17px);color:#6ef0ad;font-weight:900">${{me.hp.toLocaleString()}}</div>
          </div>
        </div>
        <div class="sk-wrap">${{skHtml}}</div>
      </div>
    </div>

    <div class="l5-panel">
      <div class="sec-lbl" style="padding:0">02 // SQUAD &amp; STAGE <span>${{fullParty ? '4/4 LOCKED IN' : '3/4 WAITING'}}</span></div>
      <div class="p-list">${{pRows}}</div>
      <div style="flex:1;min-height:0;padding:11px 14px;border:1px solid rgba(217,190,130,0.34);background:linear-gradient(90deg, rgba(10,13,24,0.88), rgba(10,13,24,0.52)), url('${{A.maps[st.id]}}') center/cover;display:flex;flex-direction:column;justify-content:space-between;gap:4px">
        <div class="st-head">
          <span style="font-size:clamp(8px,0.88cqw,10.5px);font-weight:900;color:#f6df9e">TARGET STAGE</span>
          <div style="display:flex;gap:4px">
            <button type="button" class="arr-btn" data-st-dir="-1">◀</button>
            <button type="button" class="arr-btn" data-st-dir="1">▶</button>
          </div>
        </div>
        <div class="st-banner-center">
          <span class="st-badge num">${{st.num.toUpperCase()}}</span>
          <div class="st-name">${{st.num}} · ${{st.place}}</div>
        </div>
        ${{stageDotsHtml()}}
      </div>
      ${{ctaHtml(st, {{ tactical: true }})}}
    </div>
  </div>
  ${{footerHtml()}}`;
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
  bg.classList.toggle('bright', conceptId === 'L2');
  document.getElementById('vpTint').classList.toggle('open', conceptId === 'L2');

  let html = '';
  if (conceptId === 'L1') html = renderL1(st, me, party, locked);
  else if (conceptId === 'L2') html = renderL2(st, me, party, locked);
  else if (conceptId === 'L3') html = renderL3(st, me, party, locked);
  else if (conceptId === 'L4') html = renderL4(st, me, party, locked);
  else html = renderL5(st, me, party, locked);

  document.getElementById('stageRoot').innerHTML = html;

  const meta = CONCEPTS.find(x => x.id === conceptId);
  document.getElementById('conceptNote').innerHTML = `<div><strong>${{meta.label}}</strong> — ${{meta.desc}}</div><div>상단 버튼으로 S3 프레임 ↔ 순수 심볼 비교 가능</div>`;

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
if (qs.get('sym') === 'pure') symStyle = 'pure';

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

    orca_assets = pack_assets(map_size=(800, 450), map_q=74)
    os.makedirs(CHAT_SCRATCH, exist_ok=True)
    orca_path = os.path.join(CHAT_SCRATCH, "astella2d-lobby-5concepts-symbol.html")
    with open(orca_path, "w", encoding="utf-8", newline="\n") as f:
        f.write(render_html(orca_assets, mode="orca"))
    sz = os.path.getsize(orca_path)
    print(f"Wrote Orca inline visual: {orca_path} ({sz/1024:.1f} KB)")
    assert sz < 512 * 1024, f"Orca visual exceeds 512 KB: {sz} bytes!"


if __name__ == "__main__":
    main()
