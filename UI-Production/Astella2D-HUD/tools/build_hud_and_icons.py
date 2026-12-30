#!/usr/bin/env python3
"""
Astella 2D Combat HUD & 12-Character Emblem Icon Generator
- Generates 36 bespoke SVGs (12 characters x 3 variants: g2_tile, prism_crest, pure_symbol)
- Re-packs the latest 37px Party8 sprites + 4 extended 24px Tiny sprites from Character-resource
- Writes UI-Production/Astella2D-HUD/manifest.json
- Generates standalone root HTML gallery: UI_전투HUD_및_캐릭터아이콘_갤러리.html
- Generates Orca inline visual (<512 KB): astella2d-hud-and-icons-gallery.html
"""
import base64
import io
import json
import os
from PIL import Image, ImageDraw

REPO_ROOT = r"C:\Users\godki\orca\workspaces\Astella\UI-Reasource"
CHAR_ROOT = r"C:\Users\godki\orca\workspaces\Astella\Character-resource\Character-Production\Playable12-Sephiria-Tiny"
MAP_ROOT = r"C:\Users\godki\orca\workspaces\Astella\map-reasource\Map-Production\Part1-1920x1080-Square75-StyleA"
BOSS_ROOT = r"C:\Users\godki\orca\workspaces\Astella\boss-reasource\Boss-Production"
SCRATCH_DIR = r"C:\Users\godki\AppData\Roaming\orca\agy-sessions\075b528a150744c610725d66b79fa975\brain\3d605877-2b35-4203-9a66-08893e23d7c9\scratch"
CHAT_SCRATCH = r"C:\Users\godki\AppData\Roaming\orca\chat-scratch\075b528a150744c610725d66b79fa975"

PROD_DIR = os.path.join(REPO_ROOT, "UI-Production", "Astella2D-HUD")
ICONS_DIR = os.path.join(PROD_DIR, "Icons")
SVG_DIR = os.path.join(ICONS_DIR, "SVG")

# ==============================================================================
# ROLE PALETTES (Unified with Locked G2 Combat HUD)
# ==============================================================================
ROLE_THEMES = {
    "tank": {
        "ko": "탱커", "short": "탱커", "code": "T",
        "bgTop": "#3176cc", "bgMid": "#1b4785", "bgBot": "#0f2954",
        "rimA": "#b4eeff", "rimB": "#66b8ff", "rimC": "#3c7be0",
        "accent": "#8ae8ff", "glow": "#4db8ff", "ringCol": "#68e0ff",
        "darkInk": "#091a38",
    },
    "healer": {
        "ko": "힐러/지원", "short": "힐러", "code": "H",
        "bgTop": "#2fa16b", "bgMid": "#1a6843", "bgBot": "#0e3d28",
        "rimA": "#bdffd9", "rimB": "#6ae3a5", "rimC": "#2f9e66",
        "accent": "#98ffd0", "glow": "#4ee69a", "ringCol": "#70eb9e",
        "darkInk": "#082618",
    },
    "melee": {
        "ko": "근접 딜러", "short": "근딜", "code": "D",
        "bgTop": "#cc3d50", "bgMid": "#852030", "bgBot": "#4e111c",
        "rimA": "#ffc2cc", "rimB": "#ff7a8d", "rimC": "#c9384e",
        "accent": "#ffb3bf", "glow": "#ff5e73", "ringCol": "#ff7e6e",
        "darkInk": "#300911",
    },
    "ranged": {
        "ko": "원거리 딜러", "short": "원딜", "code": "R",
        "bgTop": "#d4732c", "bgMid": "#8e4416", "bgBot": "#54250a",
        "rimA": "#ffe2b0", "rimB": "#ffb45e", "rimC": "#c96a24",
        "accent": "#ffd99c", "glow": "#ffa84d", "ringCol": "#ffbe6b",
        "darkInk": "#331405",
    },
    "caster": {
        "ko": "캐스터", "short": "캐스터", "code": "C",
        "bgTop": "#8252d6", "bgMid": "#512c96", "bgBot": "#2e165e",
        "rimA": "#e5d1ff", "rimB": "#b88cff", "rimC": "#7d4ce0",
        "accent": "#dcc4ff", "glow": "#a975ff", "ringCol": "#c294ff",
        "darkInk": "#1a0b3a",
    },
}

# ==============================================================================
# 12 CHARACTER ROSTER & BESPOKE EMBLEM GEOMETRY (viewBox 0 0 64 64)
# Every emblem is sculpted for crisp legibility from 18px (Party List) to 128px.
# Uses fill="url(#em)" (bright pearl-ivory) and fill="url(#ac)" (role tint / gold).
# Cutouts use fill="{cut}" (dark role ink on badges, or transparent mask on pure).
# ==============================================================================
CHARACTERS = [
    {
        "num": "01", "slug": "01_guardian", "key": "guardian",
        "ko": "수호기사", "en": "Guardian Knight", "roleKey": "tank", "party8": True,
        "weaponKo": "성광의 검 & 날개 방패",
        "motif": "날개 견장 카이트 방패 + 중앙 성광 십자검 음각",
        "spriteType": "party8_single",
        "spritePath": r"BossMatched-5Concepts\03_compact_chunky_34px\Animations\Idle\front_right\guardian_c_idle_front_right_f00.png",
        "hudStats": {"hp": 86, "hpTxt": "1,462", "sh": 24, "aggro": "A", "enm": 100, "buff": "3s", "pos4": {"x": 27.5, "y": 59.5}, "pos8": {"x": 26.8, "y": 56.5}},
    },
    {
        "num": "02", "slug": "02_lance_knight", "key": "lance",
        "ko": "랜스 창기사", "en": "Lance Knight", "roleKey": "tank", "party8": True,
        "weaponKo": "성전 콘 랜스 & 방패",
        "motif": "사선 돌격 콘 랜스 + 원형 핸드가드 + 기사 방패",
        "spriteType": "party8_strip",
        "spritePath": r"BossMatched-37px-Party8\02_lance_knight\Animations\Idle\02_lance_knight_idle_front_right_8f.png",
        "hudStats": {"hp": 88, "hpTxt": "1,510", "sh": 22, "aggro": "A", "enm": 96, "buff": "3s", "pos4": {"x": 27.5, "y": 59.5}, "pos8": {"x": 32.8, "y": 64.5}},
    },
    {
        "num": "03", "slug": "03_hammer_knight", "key": "hammer",
        "ko": "성전 망치 기사", "en": "Hammer Knight", "roleKey": "tank", "party8": False,
        "weaponKo": "성전 대망치",
        "motif": "쌍면 중장 전투자 망치 + 상단 성광 다이아 왕관",
        "spriteType": "tiny24",
        "spritePath": r"03_hammer_knight\Idle-4F\Frames-24px\03_hammer_knight_tiny_front_right_f00.png",
    },
    {
        "num": "04", "slug": "04_chronomancer", "key": "chrono",
        "ko": "시간술사", "en": "Chronomancer", "roleKey": "healer", "party8": True,
        "weaponKo": "황금 회중시계 & 천체 마법진",
        "motif": "상단 용두 고리 회중시계 + 4방위 눈금 + 시간 바늘",
        "spriteType": "party8_strip",
        "spritePath": r"BossMatched-37px-Party8\04_chronomancer\Animations\Idle\04_chronomancer_idle_front_right_8f.png",
        "hudStats": {"hp": 94, "hpTxt": "1,128", "sh": 18, "aggro": "4", "enm": 32, "buff": "3s", "pos4": {"x": 34.0, "y": 71.5}, "pos8": {"x": 22.8, "y": 68.0}},
    },
    {
        "num": "05", "slug": "05_bard", "key": "bard",
        "ko": "음유시인", "en": "Bard", "roleKey": "healer", "party8": True,
        "weaponKo": "꽃장식 황금 하프",
        "motif": "비대칭 곡선 황금 하프 + 3현 + 상단 별꽃 장식",
        "spriteType": "party8_strip",
        "spritePath": r"BossMatched-37px-Party8\05_bard\Animations\Idle\05_bard_idle_front_right_8f.png",
        "hudStats": {"hp": 91, "hpTxt": "1,092", "sh": 16, "aggro": "4", "enm": 28, "buff": "4s", "pos4": {"x": 34.0, "y": 71.5}, "pos8": {"x": 35.8, "y": 73.0}},
    },
    {
        "num": "06", "slug": "06_alchemist", "key": "alchemist",
        "ko": "연금술사", "en": "Alchemist", "roleKey": "healer", "party8": False,
        "weaponKo": "연금술 플라스크 & 포션",
        "motif": "둥근 연금 플라스크 + 사선 비약 수면 + 발광 기포",
        "spriteType": "tiny24",
        "spritePath": r"06_alchemist\Idle-4F\Frames-24px\06_alchemist_tiny_front_right_f00.png",
    },
    {
        "num": "07", "slug": "07_dual_blade", "key": "dual",
        "ko": "쌍검 암살자", "en": "Dual-Blade", "roleKey": "melee", "party8": True,
        "weaponKo": "자수정 나비 쌍검 (교차)",
        "motif": "교차 쌍곡도 + 나비 날개 코등이 + 상단 프리즘 파편",
        "spriteType": "party8_strip",
        "spritePath": r"BossMatched-37px-Party8\07_dual_blade\Animations\Idle\07_dual_blade_idle_front_left_8f.png",
        "hudStats": {"hp": 68, "hpTxt": "850", "sh": 0, "aggro": "2", "enm": 82, "buff": "5s", "pos4": {"x": 72.5, "y": 59.5}, "pos8": {"x": 67.2, "y": 64.5}},
    },
    {
        "num": "08", "slug": "08_dragon_lancer", "key": "dragon",
        "ko": "용창사", "en": "Dragon Lancer", "roleKey": "melee", "party8": True,
        "weaponKo": "장대 백익 용창",
        "motif": "사선 장창 날 + 쌍 백익 용뿔 측면 날개 가드",
        "spriteType": "party8_strip",
        "spritePath": r"BossMatched-37px-Party8\08_dragon_lancer\Animations\Idle\08_dragon_lancer_idle_front_left_8f.png",
        "hudStats": {"hp": 62, "hpTxt": "775", "sh": 0, "aggro": "2", "enm": 78, "buff": "5s", "pos4": {"x": 72.5, "y": 59.5}, "pos8": {"x": 73.2, "y": 56.5}},
    },
    {
        "num": "09", "slug": "09_forest_archer", "key": "archer",
        "ko": "숲의 궁수", "en": "Forest Archer", "roleKey": "ranged", "party8": False,
        "weaponKo": "황금 잎 장궁 & 화살",
        "motif": "나뭇잎 끝단 리커브 장궁 + 당겨진 시위 + 사선 별화살",
        "spriteType": "tiny24",
        "spritePath": r"09_forest_archer\Idle-4F\Frames-24px\09_forest_archer_tiny_front_right_f00.png",
    },
    {
        "num": "10", "slug": "10_machinist", "key": "machinist",
        "ko": "기공사", "en": "Machinist", "roleKey": "ranged", "party8": False,
        "weaponKo": "마도 핸드캐논",
        "motif": "사선 마도 핸드캐논 포신 + 톱니 탄창 코어 + 포구 섬광",
        "spriteType": "tiny24",
        "spritePath": r"10_machinist\Idle-4F\Frames-24px\10_machinist_tiny_front_right_f00.png",
    },
    {
        "num": "11", "slug": "11_nebula_mage", "key": "nebula",
        "ko": "성운술사", "en": "Nebula Mage", "roleKey": "caster", "party8": True,
        "weaponKo": "대형 성운 혼천의",
        "motif": "교차 천체 혼천의 궤도 고리 + 중앙 8각 성운 별",
        "spriteType": "party8_strip",
        "spritePath": r"BossMatched-37px-Party8\11_nebula_mage\Animations\Idle\11_nebula_mage_idle_front_left_8f.png",
        "hudStats": {"hp": 79, "hpTxt": "830", "sh": 16, "aggro": "3", "enm": 64, "buff": "", "pos4": {"x": 66.0, "y": 71.5}, "pos8": {"x": 77.2, "y": 68.0}},
    },
    {
        "num": "12", "slug": "12_causality_mage", "key": "causality",
        "ko": "인과술사", "en": "Causality Mage", "roleKey": "caster", "party8": True,
        "weaponKo": "인과의 황금 시계 고리",
        "motif": "인과율 분할 궤도 고리 + 예리한 초승달 낫 호 + 시간 다이아",
        "spriteType": "party8_strip",
        "spritePath": r"BossMatched-37px-Party8\12_causality_mage\Animations\Idle\12_causality_mage_idle_front_left_8f.png",
        "hudStats": {"hp": 83, "hpTxt": "872", "sh": 14, "aggro": "3", "enm": 60, "buff": "", "pos4": {"x": 66.0, "y": 71.5}, "pos8": {"x": 64.2, "y": 73.0}},
    },
]


def emblem_shapes(slug, uid, cut_fill, accent_fill, is_pure=False):
    """Return sculpted SVG elements inside a 64x64 viewBox (safe zone 12..52)."""
    em = f"url(#em_{uid})"
    ac = accent_fill

    if slug == "01_guardian":
        # Winged Paladin Kite Shield + carved vertical Dawn Sword cross
        return f"""
        <!-- Upper wing flares -->
        <path d="M12 19 L21 15 L22 25 L14 27 Z M52 19 L43 15 L42 25 L50 27 Z" fill="{ac}" opacity="0.95"/>
        <!-- Main Kite Shield -->
        <path d="M32 11 L47 16.5 L45.5 34 C44.5 41.5 39 47.5 32 52.5 C25 47.5 19.5 41.5 18.5 34 L17 16.5 Z" fill="{em}"/>
        <!-- Inner shield bevel cutout -->
        <path d="M32 15.5 L43 19.5 L41.8 33.2 C41 39 36.8 43.8 32 47.6 C27.2 43.8 23 39 22.2 33.2 L21 19.5 Z" fill="{cut_fill}" opacity="0.88"/>
        <!-- Upright Dawn Cross-Sword inside shield -->
        <path d="M32 16.5 L35 20.5 L34 45.5 L32 48 L30 45.5 L29 20.5 Z" fill="{em}"/>
        <path d="M22.5 25 L41.5 25 L39.5 29.2 L24.5 29.2 Z" fill="{em}"/>
        <polygon points="32,23.2 35.8,27.1 32,31 28.2,27.1" fill="{ac}"/>
        """

    if slug == "02_lance_knight":
        # Crusader Cone Lance thrusting diagonally + vamplate guard + tilted buckler shield behind
        return f"""
        <!-- Compact Knight Shield tucked lower-left -->
        <path d="M14 24 L27 21 L29 33 C28.5 39 24.5 44 19 46.5 C15 43.5 13 38.5 13.2 33 Z" fill="{ac}" opacity="0.88"/>
        <path d="M16.5 26.5 L24.8 24.5 L26 32.5 C25.6 36.8 22.8 40.4 19.2 42.3 C16.6 40 15.6 36.5 15.8 32.5 Z" fill="{cut_fill}" opacity="0.72"/>
        <!-- Crusader Fluted Cone Lance pointing up-right -->
        <polygon points="51.5,12.5 34.5,39 25,29.5" fill="{em}"/>
        <!-- Lance fuller ridge highlight -->
        <polygon points="51.5,12.5 31.2,35.6 28.8,33.2" fill="{cut_fill}" opacity="0.45"/>
        <!-- Conical Vamplate Hand-Guard -->
        <path d="M22.5 28.5 L35.5 41.5 L31.2 44.8 L19.2 32.8 Z" fill="{ac}"/>
        <!-- Grip & Pommel -->
        <path d="M23.5 37.5 L26.8 40.8 L17.5 50.2 L14.2 46.9 Z" fill="{em}"/>
        <circle cx="15.2" cy="49.2" r="2.7" fill="{ac}"/>
        """

    if slug == "03_hammer_knight":
        # Massive Crusader Greathammer with diamond sunburst finial
        return f"""
        <!-- Top Diamond Crown Finial -->
        <polygon points="32,10.5 36.5,16.5 32,19 27.5,16.5" fill="{ac}"/>
        <!-- Heavy Haft & Pommel -->
        <path d="M29.2 32 L34.8 32 L35.4 48.5 L32 52.5 L28.6 48.5 Z" fill="{em}"/>
        <rect x="27" y="45.5" width="10" height="3.2" rx="1.2" fill="{ac}"/>
        <!-- Twin-Faced Beveled Warhammer Head -->
        <path d="M14 19 L19 15.5 L45 15.5 L50 19 L50 30 L45 33.5 L19 33.5 L14 30 Z" fill="{em}"/>
        <!-- Chamfered Side Faces -->
        <path d="M14 19 L19.5 19 L19.5 30 L14 30 Z M44.5 19 L50 19 L50 30 L44.5 30 Z" fill="{ac}" opacity="0.9"/>
        <!-- Central Engraved Crest Cutout -->
        <polygon points="32,18.2 38.2,24.5 32,30.8 25.8,24.5" fill="{cut_fill}" opacity="0.86"/>
        <polygon points="32,20.8 35.5,24.5 32,28.2 28.5,24.5" fill="{ac}"/>
        """

    if slug == "04_chronomancer":
        # Ornate Golden Pocket Watch & Celestial Clock
        return f"""
        <!-- Top Pocket Watch Crown Loop & Stem -->
        <circle cx="32" cy="14" r="4.2" fill="none" stroke="{ac}" stroke-width="2.6"/>
        <rect x="29" y="17.5" width="6" height="3.8" rx="1" fill="{em}"/>
        <!-- Outer Watch Casing Ring -->
        <circle cx="32" cy="36.5" r="16.5" fill="{em}"/>
        <circle cx="32" cy="36.5" r="12.2" fill="{cut_fill}"/>
        <!-- 4 Cardinal Celestial Hour Ticks -->
        <rect x="30.8" y="25.5" width="2.4" height="3.8" rx="0.8" fill="{ac}"/>
        <rect x="30.8" y="43.7" width="2.4" height="3.8" rx="0.8" fill="{ac}"/>
        <rect x="21.0" y="35.3" width="3.8" height="2.4" rx="0.8" fill="{ac}"/>
        <rect x="39.2" y="35.3" width="3.8" height="2.4" rx="0.8" fill="{ac}"/>
        <!-- Crisp Clock Hands (10:15) -->
        <path d="M24.8 30.8 L32.2 37.8 L33.8 35.4 L26.6 29.2 Z" fill="{em}"/>
        <path d="M31.2 35.5 L40.6 31.4 L41.5 33.8 L32.6 38.2 Z" fill="{ac}"/>
        <circle cx="32" cy="36.5" r="2.8" fill="{em}"/>
        """

    if slug == "05_bard":
        # Floral Golden Harp / Lyre with 3 strings & star blossom finial
        return f"""
        <!-- Outer Sweeping Harp Frame (Asymmetrical Pillar + Arched Neck + Base) -->
        <path d="M21 50 C16 44 16 29 20.5 17.5 C21.8 14 25.5 12.5 28 15.5 C31.5 19.8 38.5 21 44.5 18.2 C48.2 16.5 50.8 19.5 49.5 23.2 L41.5 47.5 C40.5 50.2 38 51.8 35 51.8 L24 51.8 C22.5 51.8 21.5 51 21 50 Z" fill="{em}"/>
        <!-- Open Sounding Cavity -->
        <path d="M25.5 46 C22.8 41 22.8 30 25.6 22.2 C29.5 24.5 36.2 25.4 42.6 24.2 L36.6 46 Z" fill="{cut_fill}"/>
        <!-- 3 Crisp Harp Strings -->
        <line x1="28.2" y1="22.8" x2="27.8" y2="46.2" stroke="{ac}" stroke-width="2.1"/>
        <line x1="33.0" y1="24.2" x2="32.4" y2="46.2" stroke="{em}" stroke-width="2.1"/>
        <line x1="37.8" y1="24.4" x2="36.6" y2="46.2" stroke="{ac}" stroke-width="2.1"/>
        <!-- Floral Star Finial at Top-Right Arch -->
        <polygon points="47.2,11.5 49.0,15.5 53.0,17.2 49.0,18.9 47.2,22.9 45.4,18.9 41.4,17.2 45.4,15.5" fill="{ac}"/>
        """

    if slug == "06_alchemist":
        # Faceted Alchemy Round-Bottom Flask with Tilted Glowing Elixir & Bubbles
        return f"""
        <!-- Cork / Stopper -->
        <path d="M27.5 11.5 L36.5 11.5 L35.5 16 L28.5 16 Z" fill="{ac}"/>
        <!-- Flask Lip, Neck & Round Bulb -->
        <path d="M24.5 16.5 L39.5 16.5 L39.5 20 L36.5 20 L36.5 26.2 C43 28.4 47.5 34.4 47.5 41 C47.5 47.8 41.8 52.5 32 52.5 C22.2 52.5 16.5 47.8 16.5 41 C16.5 34.4 21 28.4 27.5 26.2 L27.5 20 L24.5 20 Z" fill="{em}"/>
        <!-- Hollow Upper Glass Interior -->
        <path d="M30.4 20.5 L33.6 20.5 L33.6 28.4 C39.2 30 43.4 34.8 43.4 40.6 C43.4 45.4 39.2 48.6 32 48.6 C24.8 48.6 20.6 45.4 20.6 40.6 C20.6 34.8 24.8 30 30.4 28.4 Z" fill="{cut_fill}"/>
        <!-- Tilted Bubbling Elixir Fill -->
        <path d="M21.2 38.2 C25.5 36.2 29.8 39.2 34.2 38.2 C38 37.3 41 35.8 43 37.2 C43.4 38.4 43.4 39.6 43.4 40.6 C43.4 45.4 39.2 48.6 32 48.6 C24.8 48.6 20.6 45.4 20.6 40.6 C20.6 39.8 20.8 39 21.2 38.2 Z" fill="{ac}"/>
        <!-- Alchemy Bubbles & Spark -->
        <circle cx="28.5" cy="33.5" r="2.2" fill="{em}"/>
        <circle cx="35.2" cy="31.5" r="1.6" fill="{ac}"/>
        <circle cx="31.5" cy="43.0" r="2.1" fill="{em}" opacity="0.9"/>
        """

    if slug == "07_dual_blade":
        # Crossed Amethyst Butterfly Twin Blades + top prism spark
        return f"""
        <!-- Top Prism Spark Diamond -->
        <polygon points="32,10.5 35.2,16 32,21.5 28.8,16" fill="{ac}"/>
        <!-- Left-to-Right Sweeping Curved Blade -->
        <path d="M13 15 C22 18.5 30 25.5 41.5 38.5 L37.2 42.6 C26.5 32.5 18 24.5 13 15 Z" fill="{em}"/>
        <!-- Right-to-Left Sweeping Curved Blade -->
        <path d="M51 15 C42 18.5 34 25.5 22.5 38.5 L26.8 42.6 C37.5 32.5 46 24.5 51 15 Z" fill="{em}"/>
        <!-- Center Cross Accent -->
        <polygon points="32,26.8 36,30.8 32,34.8 28,30.8" fill="{cut_fill}" opacity="0.55"/>
        <!-- Butterfly-Wing Crossguards -->
        <path d="M18.5 35.5 L29.5 44 L25.5 46.8 L16.2 39.5 Z" fill="{ac}"/>
        <path d="M45.5 35.5 L34.5 44 L38.5 46.8 L47.8 39.5 Z" fill="{ac}"/>
        <!-- Twin Hilts -->
        <path d="M21.2 43.2 L24.6 46.2 L18.2 52.5 L14.8 49.5 Z" fill="{em}"/>
        <path d="M42.8 43.2 L39.4 46.2 L45.8 52.5 L49.2 49.5 Z" fill="{em}"/>
        """

    if slug == "08_dragon_lancer":
        # Long White-Wing Dragon Spear (Elongated Leaf-Diamond Spearhead + Swept Forward-Curved Dragon Wing Fins)
        return f"""
        <!-- Diagonal Spear Shaft with butt cap -->
        <path d="M12.5 48.2 L33.8 26.9 L37.1 30.2 L15.8 51.5 Z" fill="{em}"/>
        <polygon points="12,52 15.5,46.8 17.2,48.5" fill="{ac}"/>
        <!-- Swept Ornate White-Dragon Wing Halberd Fins flanking spear collar -->
        <path d="M35.2 28.8 C29.5 23.5 24 20.5 17 20 C22.5 16.5 30.2 17.5 38.2 23.5 Z" fill="{ac}"/>
        <path d="M35.2 28.8 C40.5 34.5 43.5 40 44 47 C47.5 41.5 46.5 33.8 40.5 25.8 Z" fill="{ac}"/>
        <!-- Long Piercing Dragon Spearhead -->
        <path d="M52.5 11.5 L44.8 29.2 L36.8 27.2 L34.8 19.2 Z" fill="{em}"/>
        <!-- Crisp Central Spear Fuller Cutout -->
        <polygon points="48.5,15.5 42.2,24.8 39.2,21.8" fill="{cut_fill}" opacity="0.7"/>
        <!-- Collar Crest Diamond -->
        <polygon points="35.8,24.4 39.6,28.2 35.8,32.0 32.0,28.2" fill="{em}"/>
        <polygon points="35.8,26.2 37.8,28.2 35.8,30.2 33.8,28.2" fill="{cut_fill}" opacity="0.65"/>
        """

    if slug == "09_forest_archer":
        # Drawn Golden-Leaf Recurve Bow (Wood Bow curving OUT toward Top-Right, Taut String on Bottom-Left) + Star-Arrow
        return f"""
        <!-- Taut Pulled Bowstring (pulled slightly toward bottom-left nock at 21,43) -->
        <path d="M18.5 15.5 L21.5 42.5 L48.5 45.5" fill="none" stroke="{ac}" stroke-width="2.1" stroke-linejoin="round" stroke-linecap="round"/>
        <!-- Graceful Recurve Wood Bow Limbs curving OUT toward Top-Right -->
        <path d="M16.5 15 C25.5 13.5 35.5 17 42.2 23.8 C49 30.5 52.5 40.5 51 49.5 L46.8 46.8 C47.6 39.8 44.8 31.8 39.2 26.2 C33.6 20.6 25.6 17.8 18.6 18.6 Z" fill="{em}"/>
        <!-- Golden Leaf-Tip Flares on Bow Tips -->
        <path d="M12.5 14.5 L20 13.5 L18 19.5 Z" fill="{ac}"/>
        <path d="M50.5 52.5 L45.5 46 L51.5 44 Z" fill="{ac}"/>
        <!-- Drawn Arrow Shaft from bottom-left nock to top-right broadhead -->
        <path d="M15.5 46 L44.5 17 L47.2 19.7 L18.2 48.7 Z" fill="{em}"/>
        <!-- Broadhead Star Arrowhead -->
        <polygon points="52.5,11.5 47.4,24 44,20 40,16.6" fill="{ac}"/>
        <!-- Crisp Arrow Fletching Feathers -->
        <path d="M13 42.5 L20.5 42.5 L17.5 45.8 L11.5 45.8 Z M21.5 51 L21.5 43.5 L18.2 46.5 L18.2 52.5 Z" fill="{ac}"/>
        """

    if slug == "10_machinist":
        # Magitech Hand Cannon (Clear Pistol Grip + Heavy Flared Barrel + Clockwork Drum + Muzzle Flash)
        return f"""
        <!-- Muzzle Energy Star Flash (Top-Right) -->
        <polygon points="51.5,13.5 53.0,17.2 56.8,18.7 53.0,20.2 51.5,24.0 50.0,20.2 46.2,18.7 50.0,17.2" fill="{ac}"/>
        <!-- Heavy Magitech Hand-Cannon Receiver & Flared Barrel (angled ~24deg up-right) -->
        <path d="M13 28.5 L41.5 18.2 L46.5 31.2 L18 41.5 Z" fill="{em}"/>
        <!-- Flared Muzzle Ring -->
        <path d="M40.5 16.5 L44.8 15.0 L50.6 30.8 L46.3 32.3 Z" fill="{ac}"/>
        <!-- Distinct Downward Pistol Grip & Trigger Guard -->
        <path d="M18.2 39.2 L26.2 36.6 L24.5 52.5 L15.2 52.5 Z" fill="{em}"/>
        <path d="M25.5 38.5 L33.5 35.8 L32.2 42.5 L25.2 44.5 Z" fill="none" stroke="{ac}" stroke-width="2.3" stroke-linejoin="round"/>
        <!-- Clockwork Energy Drum Core on Receiver -->
        <circle cx="26.5" cy="30.5" r="6.5" fill="{cut_fill}"/>
        <circle cx="26.5" cy="30.5" r="4.5" fill="none" stroke="{ac}" stroke-width="2.1"/>
        <circle cx="26.5" cy="30.5" r="2.0" fill="{em}"/>
        <!-- Barrel Cooling Vent Slots -->
        <line x1="34.8" y1="24.2" x2="36.8" y2="29.6" stroke="{cut_fill}" stroke-width="2.2" stroke-linecap="round"/>
        <line x1="38.8" y1="22.8" x2="40.8" y2="28.2" stroke="{cut_fill}" stroke-width="2.2" stroke-linecap="round"/>
        """

    if slug == "11_nebula_mage":
        # Grand Celestial Nebula Armillary (Intersecting Orbital Rings + 8-Point Star)
        return f"""
        <!-- Two Tilted Armillary Orbital Rings -->
        <ellipse cx="32" cy="32" rx="21.5" ry="9.2" transform="rotate(-32 32 32)" fill="none" stroke="{ac}" stroke-width="3.0"/>
        <ellipse cx="32" cy="32" rx="21.5" ry="9.2" transform="rotate(32 32 32)" fill="none" stroke="{em}" stroke-width="2.6" opacity="0.9"/>
        <!-- Minor Diagonal Star Rays -->
        <polygon points="32,20 35.5,28.5 44,32 35.5,35.5 32,44 28.5,35.5 20,32 28.5,28.5" transform="rotate(45 32 32)" fill="{ac}" opacity="0.88"/>
        <!-- Major 4-Point Nebula Star Core -->
        <polygon points="32,12 36.2,27.8 52,32 36.2,36.2 32,52 27.8,36.2 12,32 27.8,27.8" fill="{em}"/>
        <!-- Inner Star Core Cutout -->
        <polygon points="32,27.2 36.8,32 32,36.8 27.2,32" fill="{cut_fill}" opacity="0.72"/>
        <circle cx="32" cy="32" r="2.1" fill="{ac}"/>
        <!-- Orbiting Star Beads -->
        <circle cx="48.5" cy="19.5" r="2.4" fill="{em}"/>
        <circle cx="15.5" cy="44.5" r="2.1" fill="{ac}"/>
        """

    if slug == "12_causality_mage":
        # Causality Time Rings + Razor Crescent Scythe Arc + Time Prism
        return f"""
        <!-- Outer Broken Causality Halo Ring -->
        <path d="M21 15.5 A19.5 19.5 0 1 1 14 40" fill="none" stroke="{ac}" stroke-width="2.8" stroke-linecap="round"/>
        <!-- Sweeping Razor Crescent Arc (Phantom Scythe / Time Rift) -->
        <path d="M46.5 14 C31 12.5 15.5 22 14 37.5 C13.2 44.5 17.5 50 24.5 51.5 C19.5 45.5 19.8 36 25.5 28.5 C31.5 20.5 39.5 17.2 46.5 14 Z" fill="{em}"/>
        <!-- Inner Causality Hourglass / Diamond Core -->
        <polygon points="35.5,24 44.5,33 35.5,42 26.5,33" fill="{em}"/>
        <polygon points="35.5,27.8 40.7,33 35.5,38.2 30.3,33" fill="{cut_fill}"/>
        <polygon points="35.5,30.2 38.3,33 35.5,35.8 32.7,33" fill="{ac}"/>
        <!-- Floating Prism Shards -->
        <polygon points="48.5,36 52,40.5 48.5,45 45,40.5" fill="{ac}"/>
        <polygon points="15,17 17.8,20.2 15,23.4 12.2,20.2" fill="{em}"/>
        """

    raise ValueError(f"Unknown slug: {slug}")


def build_svg(char, style="g2_tile"):
    """Build standalone 64x64 SVG for one character in one of 3 frame styles."""
    t = ROLE_THEMES[char["roleKey"]]
    uid = f"{char['num']}_{style}"

    if style == "g2_tile":
        # Matches Locked G2 Sharp-Cut Combat HUD! Beveled chamfered role square.
        shapes = emblem_shapes(char["slug"], uid, cut_fill=t["darkInk"], accent_fill=t["accent"])
        return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64" width="64" height="64">
  <defs>
    <linearGradient id="bg_{uid}" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="{t['bgTop']}"/>
      <stop offset="56%" stop-color="{t['bgMid']}"/>
      <stop offset="100%" stop-color="{t['bgBot']}"/>
    </linearGradient>
    <linearGradient id="rim_{uid}" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="{t['rimA']}"/>
      <stop offset="50%" stop-color="{t['rimB']}"/>
      <stop offset="100%" stop-color="{t['rimC']}"/>
    </linearGradient>
    <linearGradient id="sheen_{uid}" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#ffffff" stop-opacity="0.28"/>
      <stop offset="48%" stop-color="#ffffff" stop-opacity="0.04"/>
      <stop offset="100%" stop-color="#000000" stop-opacity="0.24"/>
    </linearGradient>
    <linearGradient id="em_{uid}" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#ffffff"/>
      <stop offset="68%" stop-color="#edf5ff"/>
      <stop offset="100%" stop-color="#c9ddf7"/>
    </linearGradient>
  </defs>
  <!-- Outer G2 Bevel Border (chamfered top-left & bottom-right to match G2 45deg slash!) -->
  <polygon points="10,2 62,2 62,54 54,62 2,62 2,10" fill="url(#rim_{uid})"/>
  <!-- Inner Role Jewel Plate -->
  <polygon points="11.5,4.5 59.5,4.5 59.5,52.5 52.5,59.5 4.5,59.5 4.5,11.5" fill="url(#bg_{uid})"/>
  <!-- Glass Specular & Subtle Diagonal Slash Sheen -->
  <polygon points="11.5,4.5 59.5,4.5 59.5,52.5 52.5,59.5 4.5,59.5 4.5,11.5" fill="url(#sheen_{uid})"/>
  <polygon points="11.5,4.5 34,4.5 4.5,34 4.5,11.5" fill="#ffffff" opacity="0.09"/>
  <!-- Subtle dark shadow behind emblem -->
  <g transform="translate(0, 1.4)" opacity="0.42" fill="#040712">
    <g transform="translate(32,32) scale(0.84) translate(-32,-32)">
      {emblem_shapes(char['slug'], uid, cut_fill='#040712', accent_fill='#040712').replace(f'url(#em_{uid})', '#040712')}
    </g>
  </g>
  <!-- Sculpted Character Emblem -->
  <g transform="translate(32,32) scale(0.84) translate(-32,-32)">
    {shapes}
  </g>
</svg>"""

    if style == "prism_crest":
        # Astella Octagon Prism Crest (matches Center V Aden Core!)
        shapes = emblem_shapes(char["slug"], uid, cut_fill=t["darkInk"], accent_fill="#ffe8a8")
        return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64" width="64" height="64">
  <defs>
    <radialGradient id="pbg_{uid}" cx="50%" cy="35%" r="65%">
      <stop offset="0%" stop-color="{t['bgTop']}"/>
      <stop offset="65%" stop-color="{t['bgMid']}"/>
      <stop offset="100%" stop-color="{t['darkInk']}"/>
    </radialGradient>
    <linearGradient id="gold_{uid}" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#fff4d2"/>
      <stop offset="48%" stop-color="#d9be82"/>
      <stop offset="100%" stop-color="#876d3b"/>
    </linearGradient>
    <linearGradient id="em_{uid}" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#ffffff"/>
      <stop offset="75%" stop-color="#f5f1e6"/>
      <stop offset="100%" stop-color="#ded4be"/>
    </linearGradient>
  </defs>
  <!-- Outer Prism Octagon Metallic Rim -->
  <polygon points="32,2 53,11 62,32 53,53 32,62 11,53 2,32 11,11" fill="url(#gold_{uid})"/>
  <!-- Deep Dark Channel -->
  <polygon points="32,5 50.8,13.2 59,32 50.8,50.8 32,59 13.2,50.8 5,32 13.2,13.2" fill="#0d1122"/>
  <!-- Inner Role Faceted Gem -->
  <polygon points="32,7.2 49.2,14.8 56.8,32 49.2,49.2 32,56.8 14.8,49.2 7.2,32 14.8,14.8" fill="url(#pbg_{uid})" stroke="{t['rimA']}" stroke-width="0.9" stroke-opacity="0.72"/>
  <!-- Top Facet Highlight -->
  <polygon points="32,7.2 49.2,14.8 32,32 14.8,14.8" fill="#ffffff" opacity="0.11"/>
  <!-- Emblem Shadow -->
  <g transform="translate(0, 1.4)" opacity="0.45">
    <g transform="translate(32,32) scale(0.78) translate(-32,-32)">
      {emblem_shapes(char['slug'], uid, cut_fill='#050814', accent_fill='#050814').replace(f'url(#em_{uid})', '#050814')}
    </g>
  </g>
  <!-- Sculpted Character Emblem -->
  <g transform="translate(32,32) scale(0.78) translate(-32,-32)">
    {shapes}
  </g>
</svg>"""

    if style == "prism_sq_chamfer":
        # S1: Prism Octagon luxury craft translated onto a subtle 4-corner chamfered square
        shapes = emblem_shapes(char["slug"], uid, cut_fill=t["darkInk"], accent_fill="#ffe8a8")
        return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64" width="64" height="64">
  <defs>
    <radialGradient id="pbg_{uid}" cx="50%" cy="32%" r="68%">
      <stop offset="0%" stop-color="{t['bgTop']}"/>
      <stop offset="65%" stop-color="{t['bgMid']}"/>
      <stop offset="100%" stop-color="{t['darkInk']}"/>
    </radialGradient>
    <linearGradient id="gold_{uid}" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#fff4d2"/>
      <stop offset="48%" stop-color="#d9be82"/>
      <stop offset="100%" stop-color="#876d3b"/>
    </linearGradient>
    <linearGradient id="em_{uid}" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#ffffff"/>
      <stop offset="75%" stop-color="#f5f1e6"/>
      <stop offset="100%" stop-color="#ded4be"/>
    </linearGradient>
  </defs>
  <!-- Outer Champagne-Gold Chamfered Square Rim -->
  <polygon points="8,2 56,2 62,8 62,56 56,62 8,62 2,56 2,8" fill="url(#gold_{uid})"/>
  <!-- Deep Recessed Obsidian Channel -->
  <polygon points="9.6,5 54.4,5 59,9.6 59,54.4 54.4,59 9.6,59 5,54.4 5,9.6" fill="#0d1122"/>
  <!-- Inner Role Faceted Jewel Plate -->
  <polygon points="10.8,7.2 53.2,7.2 56.8,10.8 56.8,53.2 53.2,56.8 10.8,56.8 7.2,53.2 7.2,10.8" fill="url(#pbg_{uid})" stroke="{t['rimA']}" stroke-width="0.95" stroke-opacity="0.76"/>
  <!-- Top Prism Facet Highlight -->
  <polygon points="10.8,7.2 53.2,7.2 56.8,10.8 32,31 7.2,10.8" fill="#ffffff" opacity="0.11"/>
  <!-- Subtle Corner Bevel Glints -->
  <polygon points="8,2 14,2 2,14 2,8" fill="#fff9e6" opacity="0.45"/>
  <!-- Emblem Shadow -->
  <g transform="translate(0, 1.4)" opacity="0.45">
    <g transform="translate(32,32) scale(0.84) translate(-32,-32)">
      {emblem_shapes(char['slug'], uid, cut_fill='#050814', accent_fill='#050814').replace(f'url(#em_{uid})', '#050814')}
    </g>
  </g>
  <!-- Sculpted Character Emblem -->
  <g transform="translate(32,32) scale(0.84) translate(-32,-32)">
    {shapes}
  </g>
</svg>"""

    if style == "prism_sq_sharp":
        # S2: Crisp 90-degree Square Prism Frame with Gold Corner Brackets
        shapes = emblem_shapes(char["slug"], uid, cut_fill=t["darkInk"], accent_fill="#ffe8a8")
        return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64" width="64" height="64">
  <defs>
    <radialGradient id="pbg_{uid}" cx="50%" cy="32%" r="68%">
      <stop offset="0%" stop-color="{t['bgTop']}"/>
      <stop offset="65%" stop-color="{t['bgMid']}"/>
      <stop offset="100%" stop-color="{t['darkInk']}"/>
    </radialGradient>
    <linearGradient id="gold_{uid}" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#fff4d2"/>
      <stop offset="48%" stop-color="#d9be82"/>
      <stop offset="100%" stop-color="#876d3b"/>
    </linearGradient>
    <linearGradient id="em_{uid}" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#ffffff"/>
      <stop offset="75%" stop-color="#f5f1e6"/>
      <stop offset="100%" stop-color="#ded4be"/>
    </linearGradient>
  </defs>
  <!-- Outer 90-Degree Champagne-Gold Square Frame -->
  <rect x="2" y="2" width="60" height="60" rx="2" fill="url(#gold_{uid})"/>
  <!-- Deep Recessed Obsidian Channel -->
  <rect x="5" y="5" width="54" height="54" rx="1" fill="#0d1122"/>
  <!-- Inner Role Jewel Plate -->
  <rect x="7.2" y="7.2" width="49.6" height="49.6" rx="0.8" fill="url(#pbg_{uid})" stroke="{t['rimA']}" stroke-width="0.95" stroke-opacity="0.76"/>
  <!-- Top Prism Facet Sheen -->
  <polygon points="7.2,7.2 56.8,7.2 32,30" fill="#ffffff" opacity="0.11"/>
  <!-- 4 Sculpted Prism Corner Brackets -->
  <polygon points="2,2 11,2 2,11" fill="#fff6db" opacity="0.78"/>
  <polygon points="62,2 53,2 62,11" fill="#f0d99e" opacity="0.58"/>
  <polygon points="2,62 11,62 2,53" fill="#c9ae72" opacity="0.52"/>
  <polygon points="62,62 53,62 62,53" fill="#9c8048" opacity="0.65"/>
  <!-- Emblem Shadow -->
  <g transform="translate(0, 1.4)" opacity="0.45">
    <g transform="translate(32,32) scale(0.84) translate(-32,-32)">
      {emblem_shapes(char['slug'], uid, cut_fill='#050814', accent_fill='#050814').replace(f'url(#em_{uid})', '#050814')}
    </g>
  </g>
  <!-- Sculpted Character Emblem -->
  <g transform="translate(32,32) scale(0.84) translate(-32,-32)">
    {shapes}
  </g>
</svg>"""

    if style == "prism_sq_g2":
        # S3: G2 45-degree Diagonal Slash Square + Prism Gold Double-Channel Craft
        shapes = emblem_shapes(char["slug"], uid, cut_fill=t["darkInk"], accent_fill="#ffe8a8")
        return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64" width="64" height="64">
  <defs>
    <radialGradient id="pbg_{uid}" cx="50%" cy="32%" r="68%">
      <stop offset="0%" stop-color="{t['bgTop']}"/>
      <stop offset="65%" stop-color="{t['bgMid']}"/>
      <stop offset="100%" stop-color="{t['darkInk']}"/>
    </radialGradient>
    <linearGradient id="gold_{uid}" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#fff4d2"/>
      <stop offset="48%" stop-color="#d9be82"/>
      <stop offset="100%" stop-color="#876d3b"/>
    </linearGradient>
    <linearGradient id="em_{uid}" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#ffffff"/>
      <stop offset="75%" stop-color="#f5f1e6"/>
      <stop offset="100%" stop-color="#ded4be"/>
    </linearGradient>
  </defs>
  <!-- Outer Champagne-Gold G2 Slash-Cut Square Frame -->
  <polygon points="11,2 62,2 62,53 53,62 2,62 2,11" fill="url(#gold_{uid})"/>
  <!-- Deep Recessed Obsidian Channel -->
  <polygon points="12.2,5 59,5 59,51.8 51.8,59 5,59 5,12.2" fill="#0d1122"/>
  <!-- Inner Role Faceted Jewel Plate -->
  <polygon points="13.2,7.2 56.8,7.2 56.8,50.8 50.8,56.8 7.2,56.8 7.2,13.2" fill="url(#pbg_{uid})" stroke="{t['rimA']}" stroke-width="0.95" stroke-opacity="0.76"/>
  <!-- Diagonal Prism Slash Sheen -->
  <polygon points="13.2,7.2 38,7.2 7.2,38 7.2,13.2" fill="#ffffff" opacity="0.12"/>
  <!-- Emblem Shadow -->
  <g transform="translate(0, 1.4)" opacity="0.45">
    <g transform="translate(32,32) scale(0.84) translate(-32,-32)">
      {emblem_shapes(char['slug'], uid, cut_fill='#050814', accent_fill='#050814').replace(f'url(#em_{uid})', '#050814')}
    </g>
  </g>
  <!-- Sculpted Character Emblem -->
  <g transform="translate(32,32) scale(0.84) translate(-32,-32)">
    {shapes}
  </g>
</svg>"""

    if style == "pure_symbol":
        # Frameless transparent class crest (for Boss ToT, Tooltips, Unity UI tinting)
        shapes = emblem_shapes(char["slug"], uid, cut_fill=t["darkInk"], accent_fill=t["accent"], is_pure=True)
        return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64" width="64" height="64">
  <defs>
    <linearGradient id="em_{uid}" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#ffffff"/>
      <stop offset="72%" stop-color="#e8f3ff"/>
      <stop offset="100%" stop-color="{t['rimB']}"/>
    </linearGradient>
  </defs>
  <!-- Crisp dark halo for visibility over any raid arena -->
  <g transform="translate(0, 1.5)" opacity="0.65">
    <g transform="translate(32,32) scale(0.96) translate(-32,-32)">
      {emblem_shapes(char['slug'], uid, cut_fill='#050814', accent_fill='#050814').replace(f'url(#em_{uid})', '#050814')}
    </g>
  </g>
  <g transform="translate(32,32) scale(0.96) translate(-32,-32)">
    {shapes}
  </g>
</svg>"""

    raise ValueError(f"Unknown style: {style}")


def load_char_sprite_b64(char):
    """Load latest character sprite from Character-resource, tight-cropped & bottom-aligned."""
    full_path = os.path.join(CHAR_ROOT, char["spritePath"])
    im = Image.open(full_path).convert("RGBA")
    if char["spriteType"] == "party8_strip":
        fw = im.size[0] // 8
        im = im.crop((0, 0, fw, im.size[1]))

    bbox = im.getbbox()
    bw = bbox[2] - bbox[0]
    bh = bbox[3] - bbox[1]
    crop = im.crop(bbox)

    if char["party8"]:
        # Native 52x52 bottom-aligned canvas (foot at y=48) for 1:1 arena scale!
        canvas = Image.new("RGBA", (52, 52), (0, 0, 0, 0))
        ox = (52 - bw) // 2
        oy = 48 - bh
        canvas.alpha_composite(crop, (ox, oy))
        head_pct = round((oy / 52.0) * 100.0, 1)
    else:
        # 24px Tiny sprite for the 4 extended characters in the icon showcase card
        canvas = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
        ox = (32 - bw) // 2
        oy = 29 - bh
        canvas.alpha_composite(crop, (ox, oy))
        head_pct = round((oy / 32.0) * 100.0, 1)

    buf = io.BytesIO()
    canvas.save(buf, format="PNG", optimize=True)
    return {
        "uri": "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode("ascii"),
        "headPct": head_pct,
        "tightSize": [bw, bh],
    }


def make_map_backdrop_webp(rel_path, crop_box, out_size=(960, 540), quality=80):
    """Crop latest map-reasource backdrop at exact locked 2.40x in-game camera zoom."""
    full_path = os.path.join(MAP_ROOT, rel_path)
    im = Image.open(full_path).convert("RGB").crop(crop_box).resize(out_size, Image.LANCZOS)
    buf = io.BytesIO()
    im.save(buf, format="WEBP", quality=quality, method=6)
    return "data:image/webp;base64," + base64.b64encode(buf.getvalue()).decode("ascii")


def load_boss_sprite_png(rel_path, frames=1):
    """Load latest boss-reasource idle frame 0, tight-cropped and bottom-aligned onto 78x68 canvas."""
    full_path = os.path.join(BOSS_ROOT, rel_path)
    im = Image.open(full_path).convert("RGBA")
    if frames > 1:
        fw = im.size[0] // frames
        im = im.crop((0, 0, fw, im.size[1]))
    bbox = im.getbbox()
    bw = bbox[2] - bbox[0]
    bh = bbox[3] - bbox[1]
    crop = im.crop(bbox)
    canvas = Image.new("RGBA", (78, 68), (0, 0, 0, 0))
    ox = (78 - bw) // 2
    oy = 66 - bh
    canvas.alpha_composite(crop, (ox, oy))
    buf = io.BytesIO()
    canvas.save(buf, format="PNG", optimize=True)
    return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode("ascii")


ALL_STYLES = ("prism_sq_chamfer", "prism_sq_sharp", "prism_sq_g2", "prism_crest", "g2_tile", "pure_symbol")


def write_svgs_and_manifest():
    for style in ALL_STYLES:
        os.makedirs(os.path.join(SVG_DIR, style), exist_ok=True)

    icon_svgs = {s: {} for s in ALL_STYLES}
    manifest_icons = []

    for c in CHARACTERS:
        t = ROLE_THEMES[c["roleKey"]]
        for style in ALL_STYLES:
            svg_txt = build_svg(c, style)
            out_svg = os.path.join(SVG_DIR, style, f"{c['slug']}.svg")
            with open(out_svg, "w", encoding="utf-8", newline="\n") as f:
                f.write(svg_txt)
            # Compact single-line SVG for HTML embedding
            compact = " ".join(line.strip() for line in svg_txt.splitlines() if line.strip() and not line.strip().startswith("<!--"))
            icon_svgs[style][c["slug"]] = compact

        manifest_icons.append({
            "num": c["num"],
            "slug": c["slug"],
            "key": c["key"],
            "ko": c["ko"],
            "en": c["en"],
            "roleKey": c["roleKey"],
            "roleKo": t["ko"],
            "roleCode": t["code"],
            "party8": c["party8"],
            "weaponKo": c["weaponKo"],
            "motif": c["motif"],
            "palette": {"top": t["bgTop"], "mid": t["bgMid"], "bot": t["bgBot"], "accent": t["accent"]},
            "files": {
                "svgPrismSqChamfer": f"Icons/SVG/prism_sq_chamfer/{c['slug']}.svg",
                "svgPrismSqSharp": f"Icons/SVG/prism_sq_sharp/{c['slug']}.svg",
                "svgPrismSqG2": f"Icons/SVG/prism_sq_g2/{c['slug']}.svg",
                "svgPrism": f"Icons/SVG/prism_crest/{c['slug']}.svg",
                "svgG2": f"Icons/SVG/g2_tile/{c['slug']}.svg",
                "svgPure": f"Icons/SVG/pure_symbol/{c['slug']}.svg",
                "pngPrismSq128": f"Icons/PNG/prism_sq_128/{c['slug']}.png",
                "pngPrismSq48": f"Icons/PNG/prism_sq_48/{c['slug']}.png",
                "pngPrismSqSharp128": f"Icons/PNG/prism_sq_sharp_128/{c['slug']}.png",
                "pngPrismSqG2_128": f"Icons/PNG/prism_sq_g2_128/{c['slug']}.png",
                "pngPrismSqG2_48": f"Icons/PNG/prism_sq_g2_48/{c['slug']}.png",
                "png128": f"Icons/PNG/128/{c['slug']}.png",
                "png48": f"Icons/PNG/48/{c['slug']}.png",
                "pngPrism128": f"Icons/PNG/prism_128/{c['slug']}.png",
                "pngSymbol128": f"Icons/PNG/symbol_128/{c['slug']}.png",
            },
        })

    manifest = {
        "project": "Astella 2D Combat HUD & Character Icons",
        "version": "1.0.0",
        "hudSpec": {
            "style": "Lost Ark x FF14 Modern Raid HUD with Astella S3 Prism Gold Double-Channel Craft",
            "gaugeFamily": "S3 Prism Gold Upright Chamfered Bars (ONLY top-left & bottom-right 45deg cut + Obsidian channel + Diagonal Shield)",
            "iconStyleDefault": "S3 Prism G2 Slash Square (prism_sq_g2)",
            "shieldStyle": "Diagonal 45-degree slash overlay matching G2 gauge angle",
            "bossCluster": "Flex-flow Boss HP + Debuffs/Target-of-Target + C3 Ultra-Slim Cast Bar (50% width, zero overlap)",
            "partyList": "FF14 Left Party List (4P Team A / 4P Team B / 8P Raid) with character-specific emblem icon + enmity rank",
            "bottomDock": "U2 2x2 Compact Stacking 9-Key (3,4/1,2 + Center V Aden Prism Core + R,F/Q,SPC) flanked symmetrically by Shared Revive slot (left) and Potion X slot (right), all in upright S3 top-left/bottom-right chamfered Prism Gold double-channel square frames",
            "playerHpBar": "FF14-inspired slim clean S3 HP bar spanning 3/1 to F/SPC with zero HP label or %, current HP (+shield) cleanly right-aligned beneath bar (with pure current-only & inside-center toggles)",
            "buffTimers": "Compact timer chip lowered below square border (bottom: -8.5px) for 100% icon art readability",
        },
        "icons": manifest_icons,
    }
    os.makedirs(PROD_DIR, exist_ok=True)
    with open(os.path.join(PROD_DIR, "manifest.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(manifest, f, ensure_ascii=False, indent=2)

    print(f"Generated {len(CHARACTERS) * len(ALL_STYLES)} SVGs + manifest.json in {PROD_DIR}")
    return icon_svgs


def pack_all_assets(icon_svgs, backdrop_size=(960, 540), backdrop_q=80):
    raw9 = json.load(open(os.path.join(SCRATCH_DIR, "ui_raid_9key_b64.json"), "r", encoding="utf-8"))
    # Latest map-reasource 2.40x in-game camera crops (Stage 1 4K+ master, Stage 2 & 3 1080p)
    scenes = {
        "stage1": make_map_backdrop_webp(r"UHD-4K\01_stage1_village_square_4608x2592.png", (1344, 756, 3264, 1836), backdrop_size, backdrop_q),
        "stage2": make_map_backdrop_webp(r"Native-1920x1080\02_stage2_glasshouse.png", (560, 315, 1360, 765), backdrop_size, backdrop_q),
        "stage3": make_map_backdrop_webp(r"Native-1920x1080\03_stage3_bell_tower.png", (560, 315, 1360, 765), backdrop_size, backdrop_q),
    }
    # Latest boss-reasource pixel-art idle frames (rendered crisp at official 3.0x boss scale!)
    bosses = {
        "stage1": load_boss_sprite_png(r"Stage1-Guardian-Sephiria\Party8-Sandbox\Idle-8F\s1_guardian_idle_front_left_8f.png", frames=8),
        "stage2": load_boss_sprite_png(r"Stage2-FloraGear-Sephiria\01_normal\Idle-4F\Frames-96px\s2_flora_normal_idle_front_left_f00.png", frames=1),
        "stage3": load_boss_sprite_png(r"Stage3-Campanella-Sephiria\01_normal\Idle-4F\Frames-96px\s3_campanella_normal_idle_front_left_f00.png", frames=1),
    }
    sprites = {}
    for c in CHARACTERS:
        sprites[c["slug"]] = load_char_sprite_b64(c)
        print(f"  Packed sprite {c['slug']:18s} party8={str(c['party8']):5s} tight={sprites[c['slug']]['tightSize']}")

    roster_meta = []
    for c in CHARACTERS:
        t = ROLE_THEMES[c["roleKey"]]
        entry = {
            "num": c["num"], "slug": c["slug"], "key": c["key"],
            "ko": c["ko"], "en": c["en"],
            "roleKey": c["roleKey"], "roleKo": t["ko"], "roleShort": t["short"],
            "rCode": t["code"], "rBg": t["bgMid"], "rCol": t["ringCol"],
            "party8": c["party8"], "weaponKo": c["weaponKo"], "motif": c["motif"],
        }
        if "hudStats" in c:
            entry["hudStats"] = c["hudStats"]
        roster_meta.append(entry)

    return {
        "scenes": scenes,
        "bosses": bosses,
        "skills9": raw9["skills9"],
        "sprites": sprites,
        "icons": icon_svgs,
        "roster": roster_meta,
    }


def render_html(assets, mode="standalone"):
    """
    mode='standalone' -> Full root gallery matching sibling repos (UI_전투HUD_및_캐릭터아이콘_갤러리.html)
    mode='orca'       -> Lightweight Orca inline chat visual (<512 KB, Orca theme tokens, no outer padding)
    """
    is_orca = (mode == "orca")
    if is_orca:
        # Keep Orca inline visual lean (<512 KB): include S3 (locked) + S1 + Octagon + Pure Symbol
        orca_styles = ("prism_sq_g2", "prism_sq_chamfer", "prism_crest", "pure_symbol")
        assets = {
            **assets,
            "icons": {k: assets["icons"][k] for k in orca_styles},
        }
    data_json = json.dumps(assets, ensure_ascii=False)

    if is_orca:
        head_fonts = """<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@500;700;800;900&family=Rajdhani:wght@700&display=swap" rel="stylesheet">"""
        page_shell_css = """
  html, body {
    margin: 0; padding: 0;
    background: var(--background, #0d1017);
    color: var(--foreground, #eceff5);
    font-family: 'Noto Sans KR', var(--font-sans, system-ui, -apple-system, sans-serif);
    font-size: 13px; line-height: 1.45;
  }
  .page-wrap { width: 100%; }
  .hero-header { display: none; }
  .sec-card {
    margin-bottom: 12px;
  }
  .sec-head {
    display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 8px;
    padding: 9px 13px; margin-bottom: 8px;
    background: var(--card, #151a25); border: 1px solid var(--border, #283044);
    border-radius: var(--radius, 8px);
  }
  .sec-title { font-size: 14px; font-weight: 800; color: var(--foreground, #fff); }
  .sec-sub { font-size: 12px; color: var(--muted-foreground, #9aa5bc); margin-top: 2px; }
  .ctrl-bar { display: flex; flex-wrap: wrap; gap: 6px; align-items: center; justify-content: space-between; margin-bottom: 8px; }
  .btn {
    appearance: none; border: 1px solid var(--border, #283044);
    background: var(--card, #151a25); color: var(--card-foreground, #dde3f0);
    border-radius: var(--radius, 6px); padding: 5px 10px;
    font-family: inherit; font-size: 11.5px; font-weight: 700; cursor: pointer;
    transition: background .12s, border-color .12s, color .12s;
  }
  .btn:hover { background: var(--accent, #222a3d); color: var(--accent-foreground, #fff); }
  .btn.active { background: var(--primary, #a894ff); color: var(--primary-foreground, #111422); border-color: var(--primary, #a894ff); }
  .btn.sub-on { border-color: var(--primary, #a894ff); background: var(--accent, #222a3d); color: var(--accent-foreground, #fff); }
  .icon-grid {
    display: grid; grid-template-columns: repeat(auto-fill, minmax(192px, 1fr)); gap: 8px;
  }
  .ic-card {
    background: var(--card, #151a25); border: 1px solid var(--border, #283044);
    border-radius: var(--radius, 8px); padding: 10px;
    display: flex; flex-direction: column; gap: 8px;
    cursor: pointer; transition: border-color .14s, transform .14s;
  }
  .ic-card:hover { border-color: var(--primary, #a894ff); }
  .ic-card.selected { border-color: var(--primary, #a894ff); box-shadow: 0 0 0 1px var(--primary, #a894ff); }
"""
    else:
        head_fonts = """<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@400;500;700;800;900&family=Rajdhani:wght@600;700&display=swap" rel="stylesheet">"""
        page_shell_css = """
  :root {
    --bg: #0c101b;
    --bg-elev: #121829;
    --bg-card: #161e32;
    --bg-hover: #1e2842;
    --ink: #eef2fb;
    --muted: #98a7c4;
    --gold: #dfc58a;
    --accent: #8faeff;
    --primary: #a894ff;
    --border: rgba(255, 255, 255, 0.10);
    --radius: 10px;
  }
  html { scroll-behavior: smooth; }
  html, body {
    margin: 0; padding: 0; overflow-x: clip;
    background: var(--bg); color: var(--ink);
    font-family: 'Noto Sans KR', 'Pretendard', 'Malgun Gothic', system-ui, sans-serif;
    font-size: 14px; line-height: 1.5; -webkit-font-smoothing: antialiased;
  }
  .hero-header {
    background: linear-gradient(135deg, #0f1830 0%, #162242 56%, #1f2347 100%);
    border-bottom: 1px solid rgba(223, 197, 138, 0.26);
    position: relative; overflow: hidden;
  }
  .hero-header::after {
    content: ""; position: absolute; width: 520px; height: 520px; right: -110px; top: -200px;
    border-radius: 50%; border: 1px solid rgba(168, 148, 255, 0.18);
    box-shadow: inset 0 0 90px rgba(124, 224, 255, 0.08); pointer-events: none;
  }
  .hero-inner {
    max-width: 1420px; margin: 0 auto; padding: 26px 24px 22px;
    display: flex; flex-wrap: wrap; align-items: flex-end; justify-content: space-between; gap: 18px;
    position: relative; z-index: 1;
  }
  .eyebrow { font-size: 11px; letter-spacing: 0.2em; text-transform: uppercase; color: var(--gold); font-weight: 700; margin-bottom: 6px; }
  .hero-inner h1 { margin: 0; font-size: clamp(22px, 2.6vw, 32px); font-weight: 900; letter-spacing: -0.02em; color: #fff; }
  .hero-inner h1 span { color: #b9e8ff; }
  .hero-desc { margin: 7px 0 0; color: #c4d0e8; max-width: 760px; font-size: 13px; }
  .hero-stats { display: flex; flex-wrap: wrap; gap: 10px; }
  .stat-pill {
    background: rgba(10, 14, 26, 0.55); border: 1px solid rgba(180, 212, 255, 0.22);
    border-radius: 10px; padding: 8px 13px; min-width: 110px;
  }
  .stat-k { font-size: 10.5px; color: #9db0d4; font-weight: 700; }
  .stat-v { font-size: 15px; font-weight: 800; color: #fff; margin-top: 1px; }

  .sticky-nav {
    position: sticky; top: 0; z-index: 40;
    background: rgba(12, 16, 27, 0.88); backdrop-filter: blur(12px);
    border-bottom: 1px solid var(--border);
  }
  .sticky-nav-in {
    max-width: 1420px; margin: 0 auto; padding: 10px 24px;
    display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 10px;
  }
  .nav-links { display: flex; flex-wrap: wrap; gap: 8px; }
  .nav-links a {
    color: #d6e0f5; text-decoration: none; font-size: 12.5px; font-weight: 700;
    padding: 5px 12px; border-radius: 999px; background: rgba(255,255,255,0.05);
    border: 1px solid var(--border); transition: background .12s, border-color .12s;
  }
  .nav-links a:hover { background: rgba(168, 148, 255, 0.2); border-color: rgba(168, 148, 255, 0.6); color: #fff; }

  .page-wrap { max-width: 1420px; margin: 0 auto; padding: 22px 24px 64px; }
  .sec-card { margin-bottom: 34px; }
  .sec-head {
    display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 10px;
    padding: 13px 16px; margin-bottom: 12px;
    background: var(--bg-card); border: 1px solid var(--border); border-radius: var(--radius);
  }
  .sec-title { font-size: 17px; font-weight: 900; color: #fff; }
  .sec-sub { font-size: 12.5px; color: var(--muted); margin-top: 2px; }
  .ctrl-bar { display: flex; flex-wrap: wrap; gap: 8px; align-items: center; justify-content: space-between; margin-bottom: 10px; }
  .btn {
    appearance: none; border: 1px solid rgba(255,255,255,0.13);
    background: var(--bg-card); color: #dce4f7;
    border-radius: 7px; padding: 6px 12px;
    font-family: inherit; font-size: 12px; font-weight: 700; cursor: pointer;
    transition: background .12s, border-color .12s, color .12s;
  }
  .btn:hover { background: var(--bg-hover); color: #fff; }
  .btn.active { background: var(--primary); color: #101322; border-color: var(--primary); }
  .btn.sub-on { border-color: #8ee2ff; background: rgba(114, 198, 255, 0.16); color: #eef9ff; }
  .icon-grid {
    display: grid; grid-template-columns: repeat(auto-fill, minmax(220px, 1fr)); gap: 12px;
  }
  .ic-card {
    background: var(--bg-card); border: 1px solid var(--border);
    border-radius: 11px; padding: 13px;
    display: flex; flex-direction: column; gap: 10px;
    cursor: pointer; transition: border-color .14s, transform .14s, background .14s;
  }
  .ic-card:hover { border-color: rgba(168, 148, 255, 0.65); background: var(--bg-hover); transform: translateY(-1px); }
  .ic-card.selected { border-color: #9ae8ff; box-shadow: 0 0 0 1px #9ae8ff; }

  .spec-grid {
    display: grid; grid-template-columns: repeat(auto-fit, minmax(240px, 1fr)); gap: 12px; margin-top: 14px;
  }
  .spec-box {
    background: var(--bg-card); border: 1px solid var(--border); border-radius: 10px; padding: 13px 15px;
  }
  .spec-box h4 { margin: 0 0 6px; font-size: 13px; font-weight: 800; color: #b9e8ff; }
  .spec-box p { margin: 0; font-size: 12px; color: var(--muted); }
  @media (max-width: 720px) {
    .hero-inner, .sticky-nav-in, .page-wrap { padding-left: 14px; padding-right: 14px; }
    .icon-grid { grid-template-columns: repeat(auto-fill, minmax(160px, 1fr)); }
  }
"""

    nav_html = "" if is_orca else """
<header class="hero-header">
  <div class="hero-inner">
    <div>
      <div class="eyebrow">ASTELLA 2D · UI-REASOURCE PRODUCTION GALLERY</div>
      <h1>전투 HUD 확정안 &amp; <span>캐릭터별 전용 아이콘 12종</span></h1>
      <p class="hero-desc">G2 45° 샤프 사선 커트 게이지, C3 초슬림 시전바, 2×2 9키 컴팩트 도크(포션 X 우측 배치)와 최신 37px Party8 캐릭터 + 12직업 전용 심볼 아이콘을 한 화면에서 live 검증할 수 있는 통합 갤러리입니다.</p>
    </div>
    <div class="hero-stats">
      <div class="stat-pill"><div class="stat-k">HUD 확정 규격</div><div class="stat-v">G2 + C3 + 9키</div></div>
      <div class="stat-pill"><div class="stat-k">캐릭터 아이콘</div><div class="stat-v">12직업 × 3종</div></div>
      <div class="stat-pill"><div class="stat-k">적용 스프라이트</div><div class="stat-v">최신 37px Party8</div></div>
    </div>
  </div>
</header>
<nav class="sticky-nav">
  <div class="sticky-nav-in">
    <div class="nav-links">
      <a href="#sec-hud">1. 확정 전투 HUD 시뮬레이터</a>
      <a href="#sec-icons">2. 캐릭터별 전용 아이콘 12종</a>
      <a href="#sec-spec">3. 확정 UI 규격 요약</a>
    </div>
    <div style="font-size:11.5px;color:#98a7c4;font-weight:700">파티 행·아이콘 카드를 클릭하면 기준 캐릭터가 즉시 전환됩니다</div>
  </div>
</nav>
"""

    spec_html = "" if is_orca else """
<section class="sec-card" id="sec-spec">
  <div class="sec-head">
    <div>
      <div class="sec-title">3. 전투 HUD &amp; 캐릭터 아이콘 확정 규격</div>
      <div class="sec-sub">UI-Production/Astella2D-HUD 산출물 및 Unity 구현 기준 스펙</div>
    </div>
    <div class="tags">
      <span class="tag">SVG 36종 + PNG 48/128px</span>
      <span class="tag">manifest.json 포함</span>
    </div>
  </div>
  <div class="spec-grid">
    <div class="spec-box">
      <h4>게이지 &amp; 실드 통일 (S3 좌상·우하 사선 컷)</h4>
      <p>보스 HP · 시전바 · 보스 타겟(ToT) · 파티원 HP · 하단 플레이어 HP · 머리 위 미니 바 전부에 평행사변형이 아닌 정직사각 좌상·우하 45° 컷 + 샴페인 골드 이중 채널과 대각(/) 쉴드를 통일 적용했습니다.</p>
    </div>
    <div class="spec-box">
      <h4>보스 상단 &amp; C3 초슬림 시전바</h4>
      <p>보스 체력바 아래 좌측 디버프 / 우측 타겟-오브-타겟(캐릭터 전용 아이콘 포함)을 배치하고, 그 아래 flex 흐름으로 보스바 폭 50%의 초슬림 시전바를 겹침 없이 연결했습니다.</p>
    </div>
    <div class="spec-box">
      <h4>하단 9키 도크 · 플레이어 HP · 포션(X)</h4>
      <p>플레이어 HP바는 3/1 좌측 끝부터 F/SPC 우측 끝까지 정확히 일치하며 텍스트 외곽선·검은 박스를 제거했습니다. 좌우 2×2 스킬창과 포션(X)은 평행사변형 기울기 없이 정사각 S3(좌상·우하 사선 컷 + 골드 이중 채널) 프레임으로 통일했습니다.</p>
    </div>
    <div class="spec-box">
      <h4>캐릭터 전용 아이콘 3스타일 규격</h4>
      <p>G2 베벨 타일(파티 리스트 기본), 프리즘 팔각 문장(캐릭터 선택·로비), 순수 심볼(보스 ToT·툴팁) 3종을 SVG 및 128px/48px 투명 PNG로 일괄 출력합니다.</p>
    </div>
  </div>
</section>
"""

    html = f"""<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>ASTELLA 2D — 전투 HUD 확정안 &amp; 캐릭터별 전용 아이콘 12종 갤러리</title>
{head_fonts}
<style>
  *, *::before, *::after {{ box-sizing: border-box; }}
{page_shell_css}

  .grp {{ display: flex; flex-wrap: wrap; gap: 5px; align-items: center; }}
  .tags {{ display: flex; flex-wrap: wrap; gap: 5px; }}
  .tag {{
    font-size: 11px; font-weight: 700; padding: 2px 8px; border-radius: 999px;
    background: var(--muted, #1f2636); color: var(--foreground, #dbe2f2);
    border: 1px solid var(--border, #2c354a);
  }}

  /* =========================================================
     16:9 FULL GAME VIEWPORT (FIXED-PALETTE RAID HUD)
     ========================================================= */
  .viewport {{
    position: relative; width: 100%; aspect-ratio: 16 / 9;
    background: #0d1018; border-radius: var(--radius, 8px);
    overflow: hidden; border: 1px solid rgba(176,204,255,0.22);
    container-type: inline-size; user-select: none;
    box-shadow: 0 14px 36px rgba(0,0,0,0.42);
  }}
  .game-bg {{
    position: absolute; inset: 0; width: 100%; height: 100%;
    object-fit: cover; display: block;
  }}
  .vignette {{
    position: absolute; inset: 0; pointer-events: none;
    background:
      linear-gradient(180deg, rgba(6,8,16,0.22) 0%, rgba(6,8,16,0) 14%, rgba(6,8,16,0) 76%, rgba(6,8,16,0.34) 100%),
      radial-gradient(ellipse at 0% 22%, rgba(6,8,16,0.16) 0%, rgba(6,8,16,0) 28%);
    z-index: 3;
  }}
  .hud {{
    position: absolute; inset: 0; pointer-events: none;
    color: #f8f6f0; font-family: 'Noto Sans KR', sans-serif; z-index: 4;
    -webkit-font-smoothing: antialiased;
  }}
  .world-layer {{ position: absolute; inset: 0; pointer-events: none; z-index: 2; }}
  .num {{ font-family: 'Noto Sans KR', system-ui, sans-serif; font-variant-numeric: tabular-nums; letter-spacing: -0.01em; }}
  .sk-img {{ width: 100%; height: 100%; object-fit: cover; display: block; }}

  .ts-crisp {{ text-shadow: 0 1px 2px rgba(0,0,0,0.94), 0 0 4px rgba(0,0,0,0.7); }}
  .ts-bold  {{ text-shadow: 0 1px 2.5px rgba(0,0,0,0.96), 0 0 5px rgba(0,0,0,0.75); }}
  .ts-hp    {{ text-shadow: 0 1px 2px rgba(3,8,14,0.96), 0 0 4px rgba(3,8,14,0.78); }}

  /* Official map-reasource 2.40x Camera Scale: Boss 3.0x (~40% H) + Telegraph + Hero 1.7x (~14.0% body H) */
  .boss-telegraph {{
    position: absolute; left: 50%; top: 55.5%; transform: translate(-50%, -50%);
    width: 39%; height: 34%; border-radius: 50%;
    background: radial-gradient(ellipse at center, rgba(232,76,102,0.26) 0%, rgba(232,76,102,0.14) 58%, rgba(232,76,102,0.04) 100%);
    border: 2px solid rgba(242,96,118,0.72);
    box-shadow: inset 0 0 18px rgba(232,76,102,0.22);
    pointer-events: none; z-index: 1;
  }}
  .boss-unit {{
    position: absolute; left: 50%; top: 57.2%;
    width: 27.6%; height: 42.6%;
    transform: translate(-50%, -95%);
    display: flex; align-items: flex-end; justify-content: center;
    z-index: 2;
  }}
  .boss-shadow {{
    position: absolute; bottom: -1%; left: 50%; transform: translateX(-50%);
    width: 68%; height: 17%; border-radius: 50%;
    background: radial-gradient(ellipse at center, rgba(10,12,24,0.68) 0%, rgba(10,12,24,0.32) 65%, transparent 100%);
  }}
  .boss-sprite {{
    position: relative; width: 100%; height: 100%;
    object-fit: contain; image-rendering: pixelated; image-rendering: crisp-edges; z-index: 1;
  }}
  /* World-space 37px Party8 Character Unit — Locked 1.7x Hero scale (body = 14.0% viewport H -> 52px canvas = 19.6% H, 11.03% W) */
  .char-unit {{
    position: absolute; width: 11.03%; height: 19.6%;
    transform: translate(-50%, -92.3%);
    display: flex; align-items: flex-end; justify-content: center;
    z-index: 3;
  }}
  .char-ring {{
    position: absolute; bottom: 2%; left: 50%; transform: translateX(-50%);
    width: 52%; height: 21%; border-radius: 50%;
    background: rgba(14, 17, 28, 0.44); border: 1.5px solid var(--rc, #68e0ff);
    box-shadow: 0 0 5px color-mix(in srgb, var(--rc, #68e0ff) 60%, transparent);
  }}
  .char-sprite {{
    position: relative; width: 100%; height: 100%;
    object-fit: contain; image-rendering: pixelated; image-rendering: crisp-edges; z-index: 1;
  }}
  .char-oh {{
    position: absolute; left: 50%; transform: translate(-50%, -100%);
    display: flex; flex-direction: column; align-items: center; gap: 2px; z-index: 5;
  }}
  .oh-pip {{
    width: 0; height: 0; border-left: 3.5px solid transparent; border-right: 3.5px solid transparent;
    border-top: 4px solid #a6f2ff; filter: drop-shadow(0 1px 1px #060912);
  }}

  .cd-sweep {{
    position: absolute; inset: 0;
    background: conic-gradient(rgba(7,9,18,0.84) 0deg var(--deg, 200deg), rgba(7,9,18,0.24) var(--deg, 200deg) 360deg);
    display: flex; align-items: center; justify-content: center;
  }}
  .cd-num {{
    font-family: 'Rajdhani', sans-serif; font-weight: 700;
    font-size: clamp(11px, 1.55cqw, 16px); color: #fff6e0;
    text-shadow: 0 1px 3px #000, 0 0 6px #000;
  }}
  @keyframes prismPulse {{
    0%, 100% {{ filter: drop-shadow(0 0 6px rgba(124,224,255,0.82)); }}
    50% {{ filter: drop-shadow(0 0 15px rgba(255,224,136,0.96)); }}
  }}
  .prism-ready {{ animation: prismPulse 1.5s ease-in-out infinite; }}

  /* Buff / Debuff Micro-Icons: Clean Frameless Floating Timer Below Icon (FF14/Lost Ark style) */
  .m-ico {{
    position: relative; width: clamp(18px, 2.2cqw, 24px); height: clamp(18px, 2.2cqw, 24px);
    border-radius: 3px; border: 1.2px solid rgba(146,224,255,0.92);
    box-shadow: 0 1px 4px rgba(0,0,0,0.88); flex-shrink: 0; overflow: visible; background: #0a0d1a;
  }}
  .m-ico.deb {{ border-color: rgba(255,102,132,0.96); }}
  .m-ico.sm  {{ width: clamp(16px, 1.9cqw, 21px); height: clamp(16px, 1.9cqw, 21px); }}
  .m-ico-in {{ width: 100%; height: 100%; border-radius: 2px; overflow: hidden; }}
  .m-ico-in img {{ width: 100%; height: 100%; object-fit: cover; display: block; }}
  .m-sec {{
    position: absolute; bottom: -13px; left: 50%; transform: translateX(-50%);
    padding: 0; background: transparent; border: none; box-shadow: none;
    font-family: 'Noto Sans KR', system-ui, sans-serif; font-variant-numeric: tabular-nums;
    font-size: clamp(9.5px, 1.08cqw, 12.5px); font-weight: 800; line-height: 1;
    color: #ffffff; white-space: nowrap; letter-spacing: -0.02em;
    text-shadow: 0 1px 2.5px rgba(0,0,0,0.98), 0 0 4px rgba(0,0,0,0.92);
    z-index: 3; pointer-events: none;
  }}
  .m-ico.sm .m-sec {{ bottom: -11.5px; font-size: clamp(8.5px, 0.96cqw, 11px); }}
  .m-ico.deb .m-sec {{ color: #ffd4de; }}

  .gem-row {{ display: inline-flex; align-items: center; gap: 4px; }}
  .gem {{
    width: clamp(7px, 0.82cqw, 9.5px); height: clamp(7px, 0.82cqw, 9.5px);
    background: linear-gradient(135deg, #ffd8e8, #e64872 55%, #841e44);
    border: 1px solid #f0e4ff; transform: rotate(45deg);
    box-shadow: 0 0 6px rgba(235,84,132,0.78);
  }}
  .gem.off {{ background: #222638; border-color: #535a78; box-shadow: none; }}

  /* LOCKED G2 SHARP 45° SLASH CUT GAUGES (S3 PRISM GOLD DEFAULT + SILVER COMPARE) */
  .g2-wrap {{
    position: relative; display: block; padding: 1.5px;
    background: linear-gradient(90deg, rgba(164,228,255,0.86), rgba(220,226,255,0.95) 50%, rgba(154,132,248,0.88));
    clip-path: polygon(7px 0, 100% 0, calc(100% - 7px) 100%, 0 100%);
    filter: drop-shadow(0 2px 5px rgba(0,0,0,0.88));
  }}
  .g2-wrap.sub {{ padding: 1px; clip-path: polygon(4px 0, 100% 0, calc(100% - 4px) 100%, 0 100%); }}
  .g2-ch {{ width: 100%; height: 100%; clip-path: inherit; }}
  .g2-in {{ position: relative; width: 100%; height: 100%; background: linear-gradient(180deg, #090d1a, #12172a); clip-path: inherit; overflow: hidden; }}

  /* S3 PRISM GOLD DOUBLE-CHANNEL GAUGE SKIN: UPRIGHT BAR WITH ONLY TOP-LEFT & BOTTOM-RIGHT 45° CHAMFER CUTS! */
  .g2-rim {{ width: 100%; height: 100%; clip-path: inherit; }}

  /* Player Upper HP (~21-22px): crisp short 4.5px TL/BR chamfer (~20% of height) */
  .hud.theme-s3 .g2-wrap {{
    padding: 1.0px;
    background: linear-gradient(135deg, #fff5d6 0%, #dfc280 42%, #8e6f3a 76%, #e8ce8e 100%);
    clip-path: polygon(4.5px 0, 100% 0, 100% calc(100% - 4.5px), calc(100% - 4.5px) 100%, 0 100%, 0 4.5px);
    filter: drop-shadow(0 2px 5px rgba(0,0,0,0.9));
  }}
  .hud.theme-s3 .g2-wrap .g2-ch {{
    padding: 1.0px;
    background: #0b0f1e;
    clip-path: polygon(4.1px 0, 100% 0, 100% calc(100% - 4.1px), calc(100% - 4.1px) 100%, 0 100%, 0 4.1px);
  }}
  .hud.theme-s3 .g2-wrap .g2-rim {{
    padding: 0.6px;
    background: linear-gradient(135deg, rgba(226,244,255,0.78), rgba(255,238,192,0.48) 52%, rgba(154,198,255,0.68));
    clip-path: polygon(3.7px 0, 100% 0, 100% calc(100% - 3.7px), calc(100% - 3.7px) 100%, 0 100%, 0 3.7px);
  }}
  .hud.theme-s3 .g2-wrap .g2-in {{
    clip-path: polygon(3.4px 0, 100% 0, 100% calc(100% - 3.4px), calc(100% - 3.4px) 100%, 0 100%, 0 3.4px);
  }}

  /* Boss HP Bar (~13.5px) & FF14 Slim Player HP Bar (~14-16px): crisp short 3.2px TL/BR chamfer (~21% of height) */
  .hud.theme-s3 .g2-wrap.boss-gold,
  .hud.theme-s3 .g2-wrap.hp-ff14 {{
    padding: 1.0px;
    background: linear-gradient(135deg, #fff5d6 0%, #dfc280 42%, #8e6f3a 76%, #e8ce8e 100%);
    clip-path: polygon(3.2px 0, 100% 0, 100% calc(100% - 3.2px), calc(100% - 3.2px) 100%, 0 100%, 0 3.2px);
  }}
  .hud.theme-s3 .g2-wrap.boss-gold {{
    background: linear-gradient(135deg, #fff3cf 0%, #e4c078 44%, #8b6734 78%, #f0d494 100%);
  }}
  .hud.theme-s3 .g2-wrap.boss-gold .g2-ch,
  .hud.theme-s3 .g2-wrap.hp-ff14 .g2-ch {{
    padding: 0.9px;
    clip-path: polygon(2.8px 0, 100% 0, 100% calc(100% - 2.8px), calc(100% - 2.8px) 100%, 0 100%, 0 2.8px);
  }}
  .hud.theme-s3 .g2-wrap.boss-gold .g2-rim,
  .hud.theme-s3 .g2-wrap.hp-ff14 .g2-rim {{
    padding: 0.55px;
    clip-path: polygon(2.4px 0, 100% 0, 100% calc(100% - 2.4px), calc(100% - 2.4px) 100%, 0 100%, 0 2.4px);
  }}
  .hud.theme-s3 .g2-wrap.boss-gold .g2-in,
  .hud.theme-s3 .g2-wrap.hp-ff14 .g2-in {{
    clip-path: polygon(2.2px 0, 100% 0, 100% calc(100% - 2.2px), calc(100% - 2.2px) 100%, 0 100%, 0 2.2px);
  }}

  /* C3 Cast Bar (~8px): crisp short 2.0px TL/BR chamfer */
  .hud.theme-s3 .g2-wrap.cast-gold {{
    padding: 0.85px;
    background: linear-gradient(135deg, #fff4d2 0%, #d9be82 52%, #8a6d3b 100%);
    clip-path: polygon(2.0px 0, 100% 0, 100% calc(100% - 2.0px), calc(100% - 2.0px) 100%, 0 100%, 0 2.0px);
  }}
  .hud.theme-s3 .g2-wrap.cast-gold .g2-ch {{
    padding: 0.75px;
    clip-path: polygon(1.7px 0, 100% 0, 100% calc(100% - 1.7px), calc(100% - 1.7px) 100%, 0 100%, 0 1.7px);
  }}
  .hud.theme-s3 .g2-wrap.cast-gold .g2-rim {{
    padding: 0; background: transparent;
    clip-path: polygon(1.4px 0, 100% 0, 100% calc(100% - 1.4px), calc(100% - 1.4px) 100%, 0 100%, 0 1.4px);
  }}
  .hud.theme-s3 .g2-wrap.cast-gold .g2-in {{
    clip-path: polygon(1.4px 0, 100% 0, 100% calc(100% - 1.4px), calc(100% - 1.4px) 100%, 0 100%, 0 1.4px);
    box-shadow: inset 0 0 0 0.5px rgba(226, 244, 255, 0.42);
  }}

  /* Sub Bars (Party HP, Boss ToT ~7.5-8.5px): crisp short 2.0px TL/BR chamfer */
  .hud.theme-s3 .g2-wrap.sub {{
    padding: 0.85px;
    clip-path: polygon(2.0px 0, 100% 0, 100% calc(100% - 2.0px), calc(100% - 2.0px) 100%, 0 100%, 0 2.0px);
  }}
  .hud.theme-s3 .g2-wrap.sub .g2-ch {{
    padding: 0.75px;
    background: #0b0f1e;
    clip-path: polygon(1.7px 0, 100% 0, 100% calc(100% - 1.7px), calc(100% - 1.7px) 100%, 0 100%, 0 1.7px);
  }}
  .hud.theme-s3 .g2-wrap.sub .g2-rim {{
    padding: 0; background: transparent;
    clip-path: polygon(1.4px 0, 100% 0, 100% calc(100% - 1.4px), calc(100% - 1.4px) 100%, 0 100%, 0 1.4px);
  }}
  .hud.theme-s3 .g2-wrap.sub .g2-in {{
    clip-path: polygon(1.4px 0, 100% 0, 100% calc(100% - 1.4px), calc(100% - 1.4px) 100%, 0 100%, 0 1.4px);
    box-shadow: inset 0 0 0 0.45px rgba(255, 240, 198, 0.34);
  }}

  /* Overhead Mini Bar S3 Prism Gold Frame (~6px): proportional 1.2px micro-chamfer */
  .world-layer.theme-s3 .g2-wrap.sub {{
    padding: 0.8px;
    background: linear-gradient(135deg, #fff4d2 0%, #d9be82 52%, #876d3b 100%);
    clip-path: polygon(1.2px 0, 100% 0, 100% calc(100% - 1.2px), calc(100% - 1.2px) 100%, 0 100%, 0 1.2px);
  }}
  .world-layer.theme-s3 .g2-wrap.sub .g2-ch {{
    padding: 0.6px;
    background: #0b0f1e;
    clip-path: polygon(0.95px 0, 100% 0, 100% calc(100% - 0.95px), calc(100% - 0.95px) 100%, 0 100%, 0 0.95px);
  }}
  .world-layer.theme-s3 .g2-wrap.sub .g2-rim {{
    padding: 0; background: transparent;
    clip-path: polygon(0.75px 0, 100% 0, 100% calc(100% - 0.75px), calc(100% - 0.75px) 100%, 0 100%, 0 0.75px);
  }}
  .world-layer.theme-s3 .g2-wrap.sub .g2-in {{
    clip-path: polygon(0.75px 0, 100% 0, 100% calc(100% - 0.75px), calc(100% - 0.75px) 100%, 0 100%, 0 0.75px);
  }}
  .world-layer.theme-s3 .g2-wrap.sub .fl-hp {{
    clip-path: polygon(0 0, 100% 0, calc(100% - 1.5px) 100%, 0 100%);
  }}
  .world-layer.theme-s3 .g2-wrap.sub .fl-sh {{
    clip-path: polygon(1.8px 0, 100% 0, 100% 100%, 0 100%);
  }}
  .world-layer.theme-s3 .oh-pip {{
    border-top-color: #ffe8a8;
  }}

  .hud.theme-s3 .m-ico {{
    border-color: rgba(224, 196, 132, 0.92);
    box-shadow: 0 0 0 1px #0b0f1e, 0 2px 5px rgba(0,0,0,0.92);
  }}
  .hud.theme-s3 .m-ico.deb {{
    border-color: rgba(255, 102, 132, 0.96);
  }}
  .hud.theme-s3 .m-sec {{
    color: #fff8e6;
  }}
  .hud.theme-s3 .m-ico.deb .m-sec {{
    color: #ffd4de;
  }}
  .g2-lag {{ position: absolute; inset: 0 auto 0 0; background: rgba(244,240,255,0.48); clip-path: polygon(0 0, 100% 0, calc(100% - 7px) 100%, 0 100%); }}
  .g2-wrap.boss-gold .g2-lag,
  .g2-wrap.hp-ff14 .g2-lag {{ clip-path: polygon(0 0, 100% 0, calc(100% - 5px) 100%, 0 100%); }}
  .g2-spec {{ position: absolute; inset: 0; pointer-events: none; background: linear-gradient(180deg, rgba(255,255,255,0.16) 0%, rgba(255,255,255,0) 40%, rgba(0,0,0,0.22) 100%); z-index: 2; }}
  .g2-ticks {{ position: absolute; inset: 0; pointer-events: none; z-index: 2; overflow: hidden; }}
  /* Mathematically 100% parallel to .fl-sh (razor-thin 1.2px dark slash on exact 7px/5px/4px vector!) */
  .g2-tk {{
    position: absolute; top: 0; bottom: 0; width: 9px; margin-left: -4.1px;
  }}
  .g2-tk::before {{
    content: ""; position: absolute; inset: 0;
    background: rgba(5, 10, 18, 0.88);
    clip-path: polygon(7px 0, 8.2px 0, 1.2px 100%, 0 100%);
  }}
  .g2-tk::after {{ display: none; }}
  .g2-wrap.boss-gold .g2-tk,
  .g2-wrap.hp-ff14 .g2-tk {{ width: 7px; margin-left: -3.0px; }}
  .g2-wrap.boss-gold .g2-tk::before,
  .g2-wrap.hp-ff14 .g2-tk::before {{ clip-path: polygon(5px 0, 6.1px 0, 1.1px 100%, 0 100%); }}
  .g2-wrap.sub .g2-tk {{ width: 6px; margin-left: -2.5px; }}
  .g2-wrap.sub .g2-tk::before {{ clip-path: polygon(4px 0, 5.0px 0, 1.0px 100%, 0 100%); }}

  .fl-boss {{ position: relative; height: 100%; background: linear-gradient(90deg,#7246d8 0%,#bc3682 55%,#df4862 100%); clip-path: polygon(0 0, 100% 0, calc(100% - 5px) 100%, 0 100%); }}
  .fl-cast {{ position: relative; height: 100%; background: linear-gradient(90deg,#5452e0 0%,#2eb8e8 82%,#baf5ff 100%); clip-path: polygon(0 0, 100% 0, calc(100% - 4px) 100%, 0 100%); }}
  .fl-hp   {{ position: relative; height: 100%; background: linear-gradient(180deg,#2da464 0%,#1b7a48 56%,#115230 100%); clip-path: polygon(0 0, 100% 0, calc(100% - 7px) 100%, 0 100%); }}
  .g2-wrap.hp-ff14 .fl-hp {{ clip-path: polygon(0 0, 100% 0, calc(100% - 5px) 100%, 0 100%); }}
  .g2-wrap.sub .fl-hp {{ clip-path: polygon(0 0, 100% 0, calc(100% - 4px) 100%, 0 100%); }}
  .fl-hp.low  {{ background: linear-gradient(180deg,#e0485e 0%,#b5243b 60%,#7d1426 100%); }}
  .fl-hp.ally {{ background: linear-gradient(180deg,#34a393 0%,#1f786d 60%,#14544c 100%); }}
  .fl-sh {{
    position: absolute; top: 0; bottom: 0; right: 0;
    background: linear-gradient(180deg, #48c6ee 0%, #2496c8 56%, #166a94 100%);
    clip-path: polygon(7px 0, 100% 0, 100% 100%, 0 100%);
    z-index: 2;
  }}
  /* Razor-thin crisp dark / separator + whisper cyan rim along exact HP-to-Shield seam (7px/5px vector!) */
  .fl-sh::before {{
    content: ""; position: absolute; inset: 0; pointer-events: none;
    background: rgba(5, 11, 20, 0.90);
    clip-path: polygon(7px 0, 8.2px 0, 1.2px 100%, 0 100%);
  }}
  .fl-sh::after {{
    content: ""; position: absolute; inset: 0; pointer-events: none;
    background: rgba(218, 248, 255, 0.72);
    clip-path: polygon(8.2px 0, 8.9px 0, 1.9px 100%, 1.2px 100%);
  }}
  .g2-wrap.hp-ff14 .fl-sh {{ clip-path: polygon(5px 0, 100% 0, 100% 100%, 0 100%); }}
  .g2-wrap.hp-ff14 .fl-sh::before {{ clip-path: polygon(5px 0, 6.1px 0, 1.1px 100%, 0 100%); }}
  .g2-wrap.hp-ff14 .fl-sh::after  {{ clip-path: polygon(6.1px 0, 6.8px 0, 1.8px 100%, 1.1px 100%); }}
  .g2-wrap.sub .fl-sh {{ clip-path: polygon(4px 0, 100% 0, 100% 100%, 0 100%); }}
  .g2-wrap.sub .fl-sh::before {{ clip-path: polygon(4px 0, 5.0px 0, 1.0px 100%, 0 100%); }}
  .g2-wrap.sub .fl-sh::after  {{ display: none; }}
  .world-layer.theme-s3 .g2-wrap.sub .fl-sh::before {{ clip-path: polygon(1.8px 0, 2.6px 0, 0.8px 100%, 0 100%); }}
  .world-layer.theme-s3 .g2-wrap.sub .fl-sh::after  {{ display: none; }}
  .g2-hp-txt {{
    position: absolute; inset: 0; display: flex; align-items: center; justify-content: center;
    padding: 0 12px; font-size: clamp(10.5px, 1.28cqw, 14px); font-weight: 800; color: #ffffff; z-index: 3;
  }}
  .hp-center-val {{ display: inline-flex; align-items: baseline; gap: 6px; line-height: 1; }}
  /* FF14-Style Parameter Bar Block: Sleek Clean Bar + Right-Aligned Crisp Current HP Below */
  .hp-block-ff14 {{
    display: flex; flex-direction: column; align-items: stretch; gap: 2px;
  }}
  .hp-ff14-nums {{
    display: flex; justify-content: flex-end; align-items: baseline; gap: 6px;
    padding: 0 4px 0 0; line-height: 1;
  }}
  .hp-ff14-cur {{
    font-size: clamp(12.5px, 1.5cqw, 16px); font-weight: 900; color: #ffffff;
    letter-spacing: -0.015em;
    text-shadow: 0 1px 2.5px rgba(3,7,15,0.98), 0 0 5px rgba(3,7,15,0.92), 0 0 1px #000;
  }}
  .hp-ff14-cur.low {{ color: #ffadb6; }}
  .hp-ff14-sh {{
    font-size: clamp(10px, 1.16cqw, 12.5px); font-weight: 800; color: #a4eeff;
    text-shadow: 0 1px 2px rgba(3,7,15,0.98), 0 0 4px rgba(3,7,15,0.9);
  }}

  /* HUD REGIONS */
  .ff-boss {{
    position: absolute; top: 1.4%; left: 50%; transform: translateX(-50%);
    width: 45%; display: flex; flex-direction: column; align-items: stretch;
  }}
  .ff-boss-head {{ display: flex; justify-content: space-between; align-items: baseline; margin-bottom: 2px; }}
  .ff-boss-name {{ font-size: clamp(12.5px, 1.55cqw, 16.5px); font-weight: 900; color: #fffdf8; }}
  .ff-boss-pct  {{ font-size: clamp(11.5px, 1.38cqw, 15px); font-weight: 800; color: #f6e0a4; }}
  .ff-boss-meta {{ display: flex; justify-content: space-between; align-items: center; margin-top: 4px; padding-bottom: 6px; }}
  .ff-tot {{ display: flex; align-items: center; gap: 5px; font-size: clamp(8.5px, 0.98cqw, 11px); font-weight: 800; color: #fff; }}
  .ff-tot-ico {{ width: clamp(14px, 1.6cqw, 18px); height: clamp(14px, 1.6cqw, 18px); display: inline-flex; align-items: center; justify-content: center; flex-shrink: 0; }}
  .ff-tot-ico svg {{ width: 100%; height: 100%; display: block; }}
  .ff-tot-pip {{ width: 14px; height: 14px; border-radius: 2px; background: var(--rb, #24589e); border: 1px solid rgba(226,236,255,0.85); font-size: 8.5px; font-weight: 900; color: #fff; display: inline-flex; align-items: center; justify-content: center; }}

  .c3-flow {{ align-self: center; width: 50%; margin-top: clamp(2px, 0.35cqw, 4px); transition: background .15s, padding .15s; }}
  .c3-head {{ display: flex; justify-content: space-between; align-items: baseline; margin-bottom: 2px; padding: 0 4px; }}
  .c3-name {{ font-size: clamp(9.5px, 1.08cqw, 12px); font-weight: 800; color: #fffdf8; text-shadow: 0 1px 2px rgba(4,7,16,0.98), 0 0 4px rgba(4,7,16,0.95), 0 0 1px #000; }}
  .c3-sec  {{ font-size: clamp(9px, 1.02cqw, 11.5px); font-weight: 800; color: #f6e0a4; text-shadow: 0 1px 2px rgba(4,7,16,0.98), 0 0 4px rgba(4,7,16,0.95), 0 0 1px #000; }}

  .ff-party {{ position: absolute; top: 3.4%; left: 1.8%; width: 21%; display: flex; flex-direction: column; gap: 9px; pointer-events: auto; }}
  .ff-party.raid8 {{ gap: 4.5px; width: 20%; }}
  .ff-prow {{ display: flex; align-items: center; gap: 7px; cursor: pointer; padding: 1px 3px; border-radius: 5px; transition: background .1s; }}
  .ff-prow:hover {{ background: rgba(168, 198, 255, 0.14); }}
  .ff-rcol {{ display: flex; flex-direction: column; align-items: center; gap: 2px; width: clamp(22px, 2.55cqw, 28px); flex-shrink: 0; }}
  .job-ico-box {{
    width: clamp(20px, 2.4cqw, 26px); height: clamp(20px, 2.4cqw, 26px);
    display: flex; align-items: center; justify-content: center; flex-shrink: 0;
    filter: drop-shadow(0 1px 4px rgba(0,0,0,0.85));
  }}
  .ff-party.raid8 .job-ico-box {{ width: clamp(16px, 1.9cqw, 21px); height: clamp(16px, 1.9cqw, 21px); }}
  .job-ico-box svg {{ width: 100%; height: 100%; display: block; }}
  .job-ico-box.dot-port {{
    background: linear-gradient(180deg, rgba(16,22,40,0.92), rgba(9,12,24,0.96));
    border: 1.2px solid rgba(196,220,255,0.72); border-radius: 3px; overflow: hidden;
  }}
  .job-ico-box.dot-port img {{ width: 122%; height: 122%; object-fit: contain; object-position: center 15%; image-rendering: pixelated; }}
  .role-sq {{
    width: 100%; height: 100%; border-radius: 3px; background: var(--rb, #255799);
    border: 1px solid rgba(226,232,255,0.78);
    display: flex; align-items: center; justify-content: center;
    font-size: clamp(8.5px, 1cqw, 11px); font-weight: 800; color: #fff;
  }}
  .enm-row {{ width: 100%; display: flex; align-items: center; gap: 2px; }}
  .enm-rk {{ font-size: clamp(7px, 0.8cqw, 9px); font-weight: 800; line-height: 1; }}
  .enm-tr {{ flex: 1; height: 3px; background: rgba(0,0,0,0.72); border-radius: 1px; overflow: hidden; }}
  .enm-fl {{ height: 100%; }}
  .ff-pbody {{ flex: 1; min-width: 0; }}
  .ff-ptop {{ display: flex; justify-content: space-between; align-items: baseline; font-size: clamp(9px, 1.04cqw, 11.5px); font-weight: 800; margin-bottom: 2px; }}
  .ff-party.raid8 .ff-ptop {{ font-size: clamp(8px, 0.92cqw, 10px); margin-bottom: 1px; }}

  .ff-duty {{ position: absolute; top: 3.2%; right: 2%; text-align: right; }}
  .ff-duty-t {{ font-size: clamp(10px, 1.15cqw, 13px); font-weight: 800; color: #f5df9f; }}
  .ff-duty-s {{ margin-top: 2px; font-size: clamp(9px, 1cqw, 11.5px); font-weight: 700; color: #f4f1e8; display: flex; align-items: center; justify-content: flex-end; gap: 7px; }}

  /* Bottom 9-Key Core */
  .bot-anchor {{ position: absolute; bottom: 2%; left: 50%; transform: translateX(-50%); }}
  .core-9-col {{ position: relative; display: inline-flex; flex-direction: column; align-items: stretch; gap: 7px; }}
  .status-row {{
    width: 100%; display: flex; align-items: center; justify-content: space-between;
    padding: 0 5px 12px; min-height: clamp(24px, 2.8cqw, 30px);
  }}
  .status-grp {{ display: flex; align-items: center; gap: 6px; }}
  .dock-row {{ position: relative; display: flex; align-items: center; gap: clamp(9px, 1.25cqw, 15px); margin-top: 1px; }}
  .wing-2x2 {{ display: grid; grid-template-columns: repeat(2, auto); gap: clamp(7px, 0.9cqw, 10px) clamp(7px, 0.9cqw, 10px); }}
  .revive-anchor {{ position: absolute; right: calc(100% + clamp(18px, 2.5cqw, 30px)); top: 50%; transform: translateY(-50%); }}
  .potion-anchor {{ position: absolute; left: calc(100% + clamp(18px, 2.5cqw, 30px)); top: 50%; transform: translateY(-50%); }}

  /* 9-KEY SKILL SLOTS, REVIVE & POTION: UNIFIED S3 UPRIGHT TOP-LEFT/BOTTOM-RIGHT CHAMFERED SQUARE */
  .k9-slot {{
    position: relative; width: clamp(38px, 4.7cqw, 51px); height: clamp(35px, 4.3cqw, 47px);
    transform: skewX(-9deg);
    filter: drop-shadow(0 4px 8px rgba(0,0,0,0.86));
  }}
  .k9-slot.potion, .k9-slot.revive {{
    width: clamp(37px, 4.55cqw, 49px); height: clamp(37px, 4.55cqw, 49px);
  }}
  /* S3 Mode: Upright true square (NO parallelogram skew!), matching S3 Character Icons 1:1 */
  .hud.theme-s3 .k9-slot,
  .hud.theme-s3 .k9-slot.potion,
  .hud.theme-s3 .k9-slot.revive {{
    width: clamp(37px, 4.55cqw, 49px); height: clamp(37px, 4.55cqw, 49px);
    transform: none;
  }}
  /* Default Silver G2 skin (comparison mode) */
  .k9-card {{
    position: relative; width: 100%; height: 100%; padding: 1.8px;
    background: linear-gradient(145deg, #edf2ff 0%, #7c8bc0 50%, #7ce2ff 100%);
    border-radius: 3.5px; box-shadow: inset 0 1px 0 rgba(255,255,255,0.52);
  }}
  .k9-slot.potion .k9-card {{
    background: linear-gradient(145deg, #ffe2ea 0%, #c44a68 50%, #f0c470 100%);
  }}
  .k9-slot.revive .k9-card {{
    background: linear-gradient(145deg, #fff5d8 0%, #e8a4bc 52%, #f4d27c 100%);
  }}
  .k9-ch  {{ width: 100%; height: 100%; }}
  .k9-rim {{ width: 100%; height: 100%; }}
  .k9-in  {{ position: relative; width: 100%; height: 100%; border-radius: 2px; overflow: hidden; background: #0c1020; }}

  /* S3 PRISM GOLD DOUBLE-CHANNEL UPRIGHT SQUARE (HALF-THICKNESS SLIM GOLD RIM!) */
  .hud.theme-s3 .k9-card {{
    padding: 1.05px; border-radius: 0; box-shadow: none;
    background: linear-gradient(135deg, #fff5d6 0%, #dfc280 46%, #886b36 100%);
    clip-path: polygon(18% 0, 100% 0, 100% 82%, 82% 100%, 0 100%, 0 18%);
  }}
  .hud.theme-s3 .k9-slot.potion .k9-card {{
    background: linear-gradient(135deg, #ffecd6 0%, #e4a478 46%, #94394d 100%);
  }}
  .hud.theme-s3 .k9-slot.revive .k9-card {{
    background: linear-gradient(135deg, #fff9e4 0%, #f2cf84 48%, #b36684 100%);
  }}
  .hud.theme-s3 .k9-ch {{
    padding: 1.1px; background: #0b0f1e; clip-path: inherit;
  }}
  .hud.theme-s3 .k9-rim {{
    padding: 0.65px; clip-path: inherit;
    background: linear-gradient(135deg, rgba(226,244,255,0.85), rgba(255,238,192,0.52) 52%, rgba(154,198,255,0.7));
  }}
  .hud.theme-s3 .k9-slot.potion .k9-rim {{
    background: linear-gradient(135deg, rgba(255,222,226,0.9), rgba(255,212,152,0.65) 55%, rgba(232,102,130,0.8));
  }}
  .hud.theme-s3 .k9-slot.revive .k9-rim {{
    background: linear-gradient(135deg, rgba(255,248,220,0.95), rgba(255,204,224,0.72) 55%, rgba(240,186,112,0.85));
  }}
  .hud.theme-s3 .k9-slot.revive .k9-key {{
    border-color: #ecd090;
    color: #fff6dc;
  }}
  .hud.glow-iso .k9-slot.revive {{
    filter:
      drop-shadow(0 0 1px rgba(4, 7, 16, 0.98))
      drop-shadow(0 0 1.8px rgba(4, 7, 16, 0.94))
      drop-shadow(0 4px 7px rgba(4, 7, 16, 0.80))
      drop-shadow(0 0 9px rgba(252, 212, 152, 0.42));
  }}
  .revive-svg {{ width: 100%; height: 100%; display: block; }}
  .hud.theme-s3 .k9-in {{
    border-radius: 0; clip-path: inherit;
  }}
  .hud.theme-s3 .k9-in::after {{
    content: ""; position: absolute; inset: 0; pointer-events: none;
    background: linear-gradient(135deg, rgba(255,250,232,0.18) 0%, rgba(255,255,255,0) 44%);
    z-index: 2;
  }}

  .k9-in img {{ transform: scale(1.18) skewX(9deg); }}
  .k9-in .cd-num {{ transform: skewX(9deg); }}
  .hud.theme-s3 .k9-in img {{ transform: scale(1.06); }}
  .hud.theme-s3 .k9-in .cd-num {{ transform: none; }}
  .k9-key {{
    position: absolute; bottom: -5.5px; left: 50%; transform: translateX(-50%) skewX(9deg);
    padding: 0 5.5px; min-width: 19px; text-align: center;
    background: linear-gradient(180deg, #222b48, #0f1426);
    border: 1px solid rgba(212,228,255,0.92); border-radius: 2.5px;
    font-size: clamp(7px, 0.82cqw, 9.5px); font-weight: 700; color: #f4f8ff; line-height: 1.32;
    box-shadow: 0 2px 5px rgba(0,0,0,0.92); z-index: 5; white-space: nowrap;
  }}
  .hud.theme-s3 .k9-key {{
    transform: translateX(-50%);
    background: linear-gradient(180deg, #1b2036, #0a0d1a);
    border: 1px solid #d9be82;
    color: #fff6df;
  }}
  .hud.theme-s3 .k9-slot.potion .k9-key {{
    border-color: #e8a484;
    color: #ffe8df;
  }}
  .pot-cnt {{
    position: absolute; top: 1.5px; right: 3px; z-index: 3;
    font-family: 'Rajdhani', sans-serif; font-size: clamp(9.5px, 1.15cqw, 12.5px); font-weight: 700; color: #fff6d6;
    transform: skewX(9deg); text-shadow: 0 1px 2px #000, 0 0 4px #000;
  }}
  .hud.theme-s3 .pot-cnt {{ transform: none; top: 2px; right: 4px; }}
  .combo-dots {{
    position: absolute; top: 2.5px; left: 50%; transform: translateX(-50%) skewX(9deg);
    display: flex; gap: 2.5px; z-index: 3; padding: 1.5px 3.5px; background: rgba(7,10,20,0.72); border-radius: 999px;
  }}
  .hud.theme-s3 .combo-dots {{ transform: translateX(-50%); top: 3px; }}
  .cdot {{ width: 4px; height: 4px; border-radius: 50%; background: rgba(255,255,255,0.28); }}
  .cdot.on {{ background: #ffe48c; box-shadow: 0 0 4px #ffd464; }}

  .v-core {{ position: relative; width: clamp(68px, 8.8cqw, 94px); height: clamp(68px, 8.8cqw, 94px); flex-shrink: 0; display: flex; align-items: center; justify-content: center; z-index: 3; }}
  .v-svg {{ position: absolute; inset: 0; width: 100%; height: 100%; overflow: visible; filter: drop-shadow(0 4px 12px rgba(0,0,0,0.82)); }}
  .v-key {{
    position: absolute; top: -5px; left: 50%; transform: translateX(-50%);
    padding: 0.5px 6.5px; background: linear-gradient(180deg, #1b2036, #0a0d1a);
    border: 1px solid #d4e4ff; border-radius: 2.5px;
    font-size: clamp(8px, 0.92cqw, 10.5px); font-weight: 800; color: #fff4d2; z-index: 5;
    box-shadow: 0 2px 5px rgba(0,0,0,0.92);
  }}
  /* P1 (Default): Bold 2-Layer S3 Champagne-Gold Chamfered Plate Below Core — Complete 6-Sided Gold Rim! */
  .v-lbl-wrap {{
    position: absolute; bottom: -5px; left: 50%; transform: translateX(-50%);
    padding: 1.2px; z-index: 5;
    background: linear-gradient(135deg, #fff5d6 0%, #dfc280 50%, #8e6f3a 100%);
    clip-path: polygon(5px 0, 100% 0, 100% calc(100% - 5px), calc(100% - 5px) 100%, 0 100%, 0 5px);
    filter: drop-shadow(0 0 1.2px #040710) drop-shadow(0 2px 6px rgba(0,0,0,0.95));
  }}
  .v-lbl-wrap.ready {{
    background: linear-gradient(135deg, #fffbe2 0%, #ffe078 50%, #c9942c 100%);
  }}
  .v-lbl {{
    display: block; padding: 1.5px 9px; min-width: clamp(40px, 4.7cqw, 52px); text-align: center;
    background: linear-gradient(180deg, #161c32 0%, #070a15 100%);
    clip-path: polygon(4.5px 0, 100% 0, 100% calc(100% - 4.5px), calc(100% - 4.5px) 100%, 0 100%, 0 4.5px);
    font-size: clamp(10.5px, 1.28cqw, 14px); font-weight: 900; line-height: 1.15;
    color: #fff3d2; white-space: nowrap;
    text-shadow: 0 1px 2px rgba(0,0,0,0.98), 0 0 6px rgba(246,214,132,0.42);
  }}
  .v-lbl-wrap.ready .v-lbl {{
    color: #ffe88a;
    text-shadow: 0 1px 2px rgba(0,0,0,0.98), 0 0 8px rgba(255,220,112,0.85);
  }}
  /* P2: Big Centered Ult-Style Number Directly Over Diamond Core */
  .v-center-pct {{
    position: absolute; inset: 0; display: flex; align-items: center; justify-content: center;
    background: rgba(6, 9, 20, 0.44);
    font-size: clamp(13px, 1.65cqw, 18.5px); font-weight: 900; color: #fff4d6; line-height: 1;
    text-shadow: 0 1px 3px rgba(0,0,0,0.98), 0 0 6px rgba(0,0,0,0.95), 0 0 10px rgba(246,214,132,0.52);
    z-index: 4; pointer-events: none;
  }}
  /* P3: Clean Floating Large Numeral Below Outer Progress Ring */
  .v-lbl-float {{
    position: absolute; bottom: -10px; left: 50%; transform: translateX(-50%);
    font-size: clamp(11.5px, 1.38cqw, 15px); font-weight: 900; line-height: 1;
    color: #fff3d2; white-space: nowrap; z-index: 5;
    text-shadow: 0 1px 2.5px rgba(0,0,0,0.98), 0 0 5px rgba(0,0,0,0.96), 0 0 8px rgba(246,214,132,0.45);
  }}
  .v-lbl-float.ready {{ color: #ffe88a; }}
  .hud.theme-s3 .v-key {{ border-color: #d9be82; color: #fff4d2; }}

  /* =========================================================
     UI FOREGROUND ISOLATION & OUTER GLOW (Crisp dark cutout rim + clean outer glow, NO muddy map darkening!)
     ========================================================= */
  /* Crisp 1.5px tight obsidian cutout halo right outside every gold border + clean lift shadow + outer glow */
  .hud.glow-iso .g2-wrap {{
    filter:
      drop-shadow(0 0 1px rgba(4, 7, 16, 0.98))
      drop-shadow(0 0 1.8px rgba(4, 7, 16, 0.95))
      drop-shadow(0 3px 5px rgba(4, 7, 16, 0.78))
      drop-shadow(0 0 7px rgba(248, 218, 140, 0.34));
  }}
  .hud.glow-iso .g2-wrap.boss-gold {{
    filter:
      drop-shadow(0 0 1px rgba(4, 7, 16, 0.98))
      drop-shadow(0 0 2px rgba(4, 7, 16, 0.96))
      drop-shadow(0 3px 6px rgba(4, 7, 16, 0.80))
      drop-shadow(0 0 8px rgba(246, 208, 134, 0.34));
  }}
  .hud.glow-iso .g2-wrap.cast-gold {{
    filter:
      drop-shadow(0 0 1px rgba(4, 7, 16, 0.98))
      drop-shadow(0 0 2px rgba(4, 7, 16, 0.98))
      drop-shadow(0 3px 6px rgba(4, 7, 16, 0.86))
      drop-shadow(0 0 9px rgba(114, 224, 255, 0.48));
  }}
  .hud.glow-iso .g2-wrap.sub {{
    filter:
      drop-shadow(0 0 1px rgba(4, 7, 16, 0.98))
      drop-shadow(0 0 1.5px rgba(4, 7, 16, 0.92))
      drop-shadow(0 2px 4px rgba(4, 7, 16, 0.72))
      drop-shadow(0 0 5px rgba(244, 214, 138, 0.26));
  }}
  .hud.glow-iso .k9-slot {{
    filter:
      drop-shadow(0 0 1px rgba(4, 7, 16, 0.98))
      drop-shadow(0 0 1.8px rgba(4, 7, 16, 0.94))
      drop-shadow(0 4px 7px rgba(4, 7, 16, 0.80))
      drop-shadow(0 0 7px rgba(248, 218, 140, 0.30));
  }}
  .hud.glow-iso .k9-slot.potion {{
    filter:
      drop-shadow(0 0 1px rgba(4, 7, 16, 0.98))
      drop-shadow(0 0 1.8px rgba(4, 7, 16, 0.94))
      drop-shadow(0 4px 7px rgba(4, 7, 16, 0.80))
      drop-shadow(0 0 9px rgba(250, 144, 158, 0.40));
  }}
  .hud.glow-iso .v-svg {{
    filter:
      drop-shadow(0 0 1.2px rgba(4, 7, 16, 0.98))
      drop-shadow(0 0 2.2px rgba(4, 7, 16, 0.94))
      drop-shadow(0 5px 9px rgba(4, 7, 16, 0.82))
      drop-shadow(0 0 11px rgba(248, 218, 142, 0.42));
  }}
  .hud.glow-iso .job-ico-box {{
    filter:
      drop-shadow(0 0 1px rgba(4, 7, 16, 0.98))
      drop-shadow(0 0 1.6px rgba(4, 7, 16, 0.92))
      drop-shadow(0 3px 5px rgba(4, 7, 16, 0.78))
      drop-shadow(0 0 6px rgba(246, 214, 138, 0.30));
  }}
  .hud.glow-iso .m-ico {{
    box-shadow: 0 0 0 1.5px #050814, 0 3px 6px rgba(4,7,16,0.82), 0 0 7px rgba(246, 214, 140, 0.32);
  }}
  .hud.glow-iso .m-ico.deb {{
    box-shadow: 0 0 0 1.5px #050814, 0 3px 6px rgba(4,7,16,0.82), 0 0 8px rgba(255, 108, 140, 0.44);
  }}

  /* S2: Same tight isolation cutout + ultra-slim frosted glass backing plate ONLY behind C3 Cast Bar */
  .hud.glow-glass .c3-flow {{
    padding: 3px 8px 6px;
    background: linear-gradient(180deg, rgba(8, 11, 22, 0.68) 0%, rgba(8, 11, 22, 0.56) 100%);
    backdrop-filter: blur(4px);
    -webkit-backdrop-filter: blur(4px);
    clip-path: polygon(5px 0, 100% 0, 100% calc(100% - 5px), calc(100% - 5px) 100%, 0 100%, 0 5px);
    box-shadow: inset 0 0 0 1px rgba(226, 204, 144, 0.28);
  }}

  /* =========================================================
     CHARACTER ICON SHOWCASE CARDS
     ========================================================= */
  .ic-top {{ display: flex; align-items: center; justify-content: space-between; gap: 8px; }}
  .ic-meta {{ min-width: 0; }}
  .ic-name {{ font-size: 13.5px; font-weight: 800; color: var(--foreground, #fff); display: flex; align-items: center; gap: 5px; flex-wrap: wrap; }}
  .ic-role-badge {{
    font-size: 10px; font-weight: 800; padding: 1px 6px; border-radius: 4px; color: #fff;
  }}
  .ic-p8 {{ font-size: 9.5px; font-weight: 800; padding: 1px 5px; border-radius: 4px; background: rgba(154,232,255,0.16); color: #9ce8ff; border: 1px solid rgba(154,232,255,0.35); }}
  .ic-weapon {{ font-size: 11px; color: var(--muted-foreground, #98a7c4); margin-top: 2px; }}

  .ic-stage {{
    display: flex; align-items: center; justify-content: space-between; gap: 8px;
    padding: 10px 11px; border-radius: 8px;
    background: radial-gradient(circle at 30% 35%, #1d2742 0%, #0d1221 82%);
    border: 1px solid rgba(255,255,255,0.07);
  }}
  .ic-hero-pair {{ display: flex; align-items: center; gap: 10px; }}
  .ic-svg-lg {{ width: 58px; height: 58px; flex-shrink: 0; filter: drop-shadow(0 4px 10px rgba(0,0,0,0.65)); }}
  .ic-svg-lg svg {{ width: 100%; height: 100%; display: block; }}
  .ic-char-sp {{
    width: 48px; height: 48px; object-fit: contain; image-rendering: pixelated; image-rendering: crisp-edges;
    filter: drop-shadow(0 2px 4px rgba(0,0,0,0.75));
  }}
  .ic-sizes {{ display: flex; flex-direction: column; align-items: flex-end; gap: 4px; }}
  .ic-size-row {{ display: flex; align-items: center; gap: 5px; }}
  .ic-sz-lbl {{ font-family: 'Rajdhani', sans-serif; font-size: 10px; color: #8c9cba; font-weight: 700; }}
  .ic-sz-24 {{ width: 24px; height: 24px; }}
  .ic-sz-18 {{ width: 18px; height: 18px; }}
  .ic-sz-24 svg, .ic-sz-18 svg {{ width: 100%; height: 100%; display: block; }}
  .ic-motif {{ font-size: 11px; color: var(--muted-foreground, #9aa8c4); line-height: 1.38; }}
</style>
</head>
<body>
{nav_html}
<main class="page-wrap">

  <!-- SECTION 1: LOCKED COMBAT HUD WITH LIVE CHARACTER ICONS -->
  <section class="sec-card" id="sec-hud">
    <div class="sec-head">
      <div>
        <div class="sec-title">1. S3 프리즘 골드 통일 전투 HUD 시뮬레이터 — 스킬창 · HP바 · 캐릭터 아이콘 일체화</div>
        <div class="sec-sub">확정된 S3(프리즘 골드 × G2 사선 컷 + 다크 채널) 스타일을 보스바 · 시전바 · 파티바 · 플레이어 HP바 · 9키 스킬창 · 포션(X) · 중앙 V 코어 전체에 통일 적용했습니다. 상단 버튼으로 기존 실버 G2와 즉시 비교할 수 있습니다.</div>
      </div>
      <div class="tags">
        <span class="tag">S3 프리즘 골드 풀통일</span>
        <span class="tag">G2 사선 · 대각 쉴드</span>
        <span class="tag">2×2 9키 · 포션(X)</span>
      </div>
    </div>

    <div class="ctrl-bar">
      <div class="grp" id="hudThemeTabs"></div>
      <div class="grp" id="teamTabs"></div>
    </div>
    <div class="ctrl-bar">
      <div class="grp" id="stageTabs"></div>
      <div class="grp" id="iconModeTabs"></div>
      <div class="grp">
        <button class="btn" id="hpModeBtn" type="button"></button>
        <button class="btn" id="vModeBtn" type="button"></button>
        <button class="btn" id="glowModeBtn" type="button"></button>
        <button class="btn" id="tickModeBtn" type="button"></button>
        <button class="btn" id="ohScopeBtn" type="button"></button>
        <button class="btn" id="stateBtn" type="button"></button>
      </div>
    </div>

    <div class="viewport">
      <img class="game-bg" id="gameBg" alt="Astella 2D Stage">
      <div class="world-layer" id="worldLayer"></div>
      <div class="vignette"></div>
      <div class="hud" id="hudRoot"></div>
    </div>
  </section>

  <!-- SECTION 2: 12 CHARACTER-SPECIFIC EMBLEM ICONS -->
  <section class="sec-card" id="sec-icons">
    <div class="sec-head">
      <div>
        <div class="sec-title">2. 아스텔라 캐릭터별 전용 직업 아이콘 12종 (Party8 메인 8인 + 확장 4인)</div>
        <div class="sec-sub">각 캐릭터의 공식 무기·모티프를 기반으로 18px(파티 리스트)부터 128px까지 선명하게 읽히도록 제작했습니다. Party8 카드를 클릭하면 위 전투 HUD의 기준 캐릭터로 즉시 전환됩니다.</div>
      </div>
      <div class="grp" id="styleTabs"></div>
    </div>

    <div class="ctrl-bar">
      <div class="grp" id="roleFilterTabs"></div>
      <div class="tags">
        <span class="tag">탱커: 사파이어 블루</span>
        <span class="tag">힐러: 에메랄드</span>
        <span class="tag">근딜: 루비 크림슨</span>
        <span class="tag">원딜: 앰버 오렌지</span>
        <span class="tag">캐스터: 프리즘 바이올렛</span>
      </div>
    </div>

    <div class="icon-grid" id="iconGrid"></div>
  </section>

  {spec_html}
</main>

<script>
const A = {data_json};

const STAGES = [
  {{ id: 'stage1', label: '1. 성소 광장', boss: '마을 수호 석상', sub: '원정 1/3 · 성소 광장', cast: '대지 휩쓸기', castSec: '0.8s', castPct: 72, hpPct: 78.4, lagPct: 84.0 }},
  {{ id: 'stage2', label: '2. 태엽 온실', boss: '플로라 기어', sub: '원정 2/3 · 태엽 온실', cast: '가시 톱니 파동', castSec: '0.5s', castPct: 84, hpPct: 64.2, lagPct: 69.5 }},
  {{ id: 'stage3', label: '3. 종탑 성당', boss: '캄파넬라', sub: '원정 3/3 · 종탑 성당', cast: '봉쇄의 종소리', castSec: '1.1s', castPct: 58, hpPct: 49.6, lagPct: 54.0 }}
];

const STATES = [
  {{ id: 'normal', label: '전투: 평상시 (실드 +320)' }},
  {{ id: 'cd',     label: '전투: 쿨다운 + V READY' }},
  {{ id: 'crisis', label: '전투: 빈사 위기 (HP 32%)' }}
];

const TEAMS = [
  {{ id: 'teamA', label: '4인 A팀 (수호·시간·용창·성운)' }},
  {{ id: 'teamB', label: '4인 B팀 (랜스·음유·쌍검·인과)' }},
  {{ id: 'raid8', label: '8인 레이드 전원' }}
];

const HUD_THEMES = [
  {{ id: 's3',     label: 'HUD 테마: S3 프리즘 골드 통일 (신규)' }},
  {{ id: 'silver', label: '기존 실버 G2 HUD 비교' }}
];

const HUD_ICON_MODES = [
  {{ id: 'prism_sq_g2',      label: 'S3 프리즘 사선 사각 (확정)' }},
  {{ id: 'prism_sq_chamfer', label: 'S1 챔퍼 사각' }},
  {{ id: 'prism_crest',      label: '팔각 문장' }}
].filter(m => A.icons[m.id]);

const ICON_STYLES = [
  {{ id: 'prism_sq_g2',      label: 'S3. 프리즘 G2 사선 사각 (확정)' }},
  {{ id: 'prism_sq_chamfer', label: 'S1. 프리즘 미세 챔퍼 사각' }},
  {{ id: 'prism_sq_sharp',   label: 'S2. 프리즘 90° 직각 사각' }},
  {{ id: 'prism_crest',      label: '팔각 프리즘 문장' }},
  {{ id: 'g2_tile',          label: 'G2 베벨 타일' }},
  {{ id: 'pure_symbol',      label: '순수 심볼' }}
].filter(s => A.icons[s.id]);

const ROLE_FILTERS = [
  {{ id: 'all',    label: '전체 12종' }},
  {{ id: 'party8', label: 'Party8 메인 8종' }},
  {{ id: 'tank',   label: '탱커 (3)' }},
  {{ id: 'healer', label: '힐러/지원 (3)' }},
  {{ id: 'melee',  label: '근접 딜러 (2)' }},
  {{ id: 'ranged', label: '원거리 (2)' }},
  {{ id: 'caster', label: '캐스터 (2)' }}
];

const GLOW_MODES = [
  {{ id: 'iso',   label: 'UI 분리: F1 외곽 다크 테두리 + 광선 (추천)' }},
  {{ id: 'glass', label: 'UI 분리: F2 시전바 초슬림 유리 패드 포함' }},
  {{ id: 'off',   label: 'UI 분리: 없음 (기존 비교)' }}
];

const HP_MODES = [
  {{ id: 'ff14_sh',    label: 'HP 표기: H1 파판14 (바 하단 현재HP+실드)' }},
  {{ id: 'ff14_pure',  label: 'HP 표기: H2 파판14 순수 (바 하단 현재HP만)' }},
  {{ id: 'bar_center', label: 'HP 표기: H3 바 중앙 (현재/최대+실드)' }}
];

const V_PCT_MODES = [
  {{ id: 'plate',  label: 'V 숫자: P1 하단 대형 명판 (추천)' }},
  {{ id: 'center', label: 'V 숫자: P2 중앙 대형 오버레이' }},
  {{ id: 'ring',   label: 'V 숫자: P3 외곽 링 + 대형 숫자' }}
];

const ROSTER_BY_KEY = Object.fromEntries(A.roster.map(c => [c.key, c]));

let hudTheme = 's3';
let glowIdx = 0;
let hpModeIdx = 0;
let vModeIdx = 0;
let teamMode = 'teamA';
let stageId = 'stage1';
let stateIdx = 0;
let showAllOverhead = true;
let showBoldTicks = true;
let hudIconMode = 'prism_sq_g2';
let galleryStyle = 'prism_sq_g2';
let roleFilter = 'all';
let selectedMeKey = 'guardian';

function getActiveRoster() {{
  const crisis = STATES[stateIdx].id === 'crisis';
  let keys = [];
  if (teamMode === 'teamA') keys = ['guardian', 'chrono', 'dragon', 'nebula'];
  else if (teamMode === 'teamB') keys = ['lance', 'bard', 'dual', 'causality'];
  else keys = ['guardian', 'lance', 'chrono', 'bard', 'dragon', 'dual', 'nebula', 'causality'];

  if (!keys.includes(selectedMeKey)) selectedMeKey = keys[0];

  return keys.map((k, idx) => {{
    const meta = ROSTER_BY_KEY[k];
    const st = meta.hudStats;
    const isMe = (k === selectedMeKey);
    const row = {{
      ...meta,
      hp: st.hp, hpTxt: st.hpTxt, sh: st.sh,
      aggro: st.aggro, enm: st.enm, buff: st.buff,
      me: isMe,
      pos: teamMode === 'raid8' ? st.pos8 : st.pos4
    }};
    if (teamMode === 'raid8' && idx === 1) {{ row.aggro = '2'; row.enm = 88; }}
    if (crisis && isMe) {{ row.hp = 32; row.hpTxt = '544'; row.sh = 16; }}
    else if (crisis && idx === 2) {{ row.hp = 41; row.hpTxt = '512'; }}
    return row;
  }});
}}

function statusIcon(imgSrc, secTxt, {{ debuff = false, small = false }} = {{}}) {{
  return `
    <div class="m-ico ${{debuff ? 'deb' : ''}} ${{small ? 'sm' : ''}}">
      <div class="m-ico-in"><img src="${{imgSrc}}"></div>
      <span class="m-sec">${{secTxt}}</span>
    </div>`;
}}

function g2Bar({{ type, width, height, pct, lagPct, shieldPct, low, ally, textHtml, showTicks = false }}) {{
  const fillCls = type === 'boss' ? 'fl-boss' : (type === 'cast' ? 'fl-cast' : `fl-hp ${{low ? 'low' : (ally ? 'ally' : '')}}`);
  const wrapMod = type === 'sub' ? 'sub' : (type === 'boss' ? 'boss-gold' : (type === 'cast' ? 'cast-gold' : (type === 'hp-ff14' ? 'hp-ff14' : '')));
  const ticksHtml = showTicks
    ? `<div class="g2-ticks"><span class="g2-tk" style="left:25%"></span><span class="g2-tk" style="left:50%"></span><span class="g2-tk" style="left:75%"></span></div>`
    : '';
  return `
  <div class="g2-wrap ${{wrapMod}}" style="width:${{width}};height:${{height}}">
    <div class="g2-ch">
      <div class="g2-rim">
        <div class="g2-in">
          ${{lagPct ? `<div class="g2-lag" style="width:${{lagPct}}%"></div>` : ''}}
          <div class="${{fillCls}}" style="width:${{pct}}%"></div>
          ${{shieldPct ? `<div class="fl-sh" style="width:${{shieldPct}}%"></div>` : ''}}
          ${{ticksHtml}}
          <div class="g2-spec"></div>
          ${{textHtml || ''}}
        </div>
      </div>
    </div>
  </div>`;
}}

function renderCenterV(ready) {{
  const pct = ready ? 100 : 82, y = 96 - (pct / 100) * 74;
  const isS3 = hudTheme === 's3';
  const vMode = V_PCT_MODES[vModeIdx].id;
  const outerFrame = isS3
    ? `
      <polygon points="56,9.2 88.6,22.8 102.8,56 88.6,89.2 56,102.8 23.4,89.2 9.2,56 23.4,22.8" fill="url(#vGold)"/>
      <polygon points="56,11.8 86.6,24.6 100.2,56 86.6,87.4 56,100.2 25.4,87.4 11.8,56 25.4,24.6" fill="#0b0f1e"/>
      <polygon points="56,14.2 84.8,26.2 97.8,56 84.8,85.8 56,97.8 27.2,85.8 14.2,56 27.2,26.2" fill="rgba(12,16,30,0.96)" stroke="#bfe8ff" stroke-width="1.15" stroke-opacity="0.78"/>
    `
    : `<polygon points="56,11 87,24 99,56 87,88 56,101 25,88 13,56 25,24" fill="rgba(12,14,28,0.94)" stroke="#cfd8f7" stroke-width="2.2"/>`;
  // P3 luminous outer progress ring around the octagon (perimeter ~ 282)
  const ringPerim = 282;
  const ringDash = ((pct / 100) * ringPerim).toFixed(1);
  const ringSvg = (vMode === 'ring')
    ? `<polygon points="56,8 89.8,22 104,56 89.8,90 56,104 22.2,90 8,56 22.2,22" fill="none" stroke="${{ready ? '#ffe680' : '#7ae8ff'}}" stroke-width="3.2" stroke-linecap="round" stroke-dasharray="${{ringDash}} ${{ringPerim}}" style="filter:drop-shadow(0 0 4px ${{ready ? '#ffda66' : '#64e0ff'}})" />`
    : '';
  const centerOverlay = (vMode === 'center' && !ready)
    ? `<div class="v-center-pct num">${{pct}}%</div>`
    : '';
  const bottomLabel = (vMode === 'center' && !ready)
    ? ''
    : (vMode === 'ring'
      ? `<span class="v-lbl-float num ${{ready ? 'ready' : ''}}">${{ready ? 'READY' : pct + '%'}}</span>`
      : `<div class="v-lbl-wrap ${{ready ? 'ready' : ''}}"><span class="v-lbl num">${{ready ? 'READY' : pct + '%'}}</span></div>`);
  return `
  <div class="v-core ${{ready ? 'prism-ready' : ''}}">
    <svg class="v-svg" viewBox="0 0 112 112">
      <defs>
        <clipPath id="vClip"><polygon points="56,15 84,26.8 97,56 84,85.2 56,97 28,85.2 15,56 28,26.8"/></clipPath>
        <linearGradient id="vGold" x1="0%" y1="0%" x2="100%" y2="100%">
          <stop offset="0%" stop-color="#fff5d6"/>
          <stop offset="48%" stop-color="#d9be82"/>
          <stop offset="100%" stop-color="#876d3b"/>
        </linearGradient>
        <linearGradient id="vGrad" x1="0%" y1="100%" x2="100%" y2="0%">
          <stop offset="0%" stop-color="${{ready ? '#6eeaff' : '#6c4ae0'}}"/>
          <stop offset="55%" stop-color="${{ready ? '#f5d278' : '#8e74f5'}}"/>
          <stop offset="100%" stop-color="${{ready ? '#fff7d4' : '#70e8ff'}}"/>
        </linearGradient>
      </defs>
      ${{outerFrame}}
      <g clip-path="url(#vClip)">
        <rect x="0" y="${{y.toFixed(1)}}" width="112" height="112" fill="url(#vGrad)" opacity="0.9"/>
        <line x1="14" y1="${{y.toFixed(1)}}" x2="98" y2="${{y.toFixed(1)}}" stroke="#fff" stroke-width="2"/>
        ${{isS3 ? '<polygon points="56,15 84,26.8 56,54 28,26.8" fill="#ffffff" opacity="0.1"/>' : ''}}
      </g>
      ${{ringSvg}}
    </svg>
    <div style="position:relative;width:46%;height:46%;clip-path:polygon(50% 0%,100% 50%,50% 100%,0% 50%);overflow:hidden;box-shadow:0 0 0 1px rgba(255,240,198,0.5)">
      <img class="sk-img" src="${{A.skills9.kv}}">
      ${{centerOverlay}}
    </div>
    <span class="v-key num">V</span>
    ${{bottomLabel}}
  </div>`;
}}

function reviveSlotHtml(count, maxCount) {{
  const artSvg = `<svg class="revive-svg" viewBox="0 0 64 64" xmlns="http://www.w3.org/2000/svg">
    <defs>
      <radialGradient id="rvBg" cx="50%" cy="46%" r="60%">
        <stop offset="0%" stop-color="#582848"/>
        <stop offset="55%" stop-color="#281430"/>
        <stop offset="100%" stop-color="#0d0b1a"/>
      </radialGradient>
      <radialGradient id="rvAura" cx="50%" cy="46%" r="42%">
        <stop offset="0%" stop-color="#ffe6a8" stop-opacity="0.72"/>
        <stop offset="55%" stop-color="#f26b9a" stop-opacity="0.32"/>
        <stop offset="100%" stop-color="#f26b9a" stop-opacity="0"/>
      </radialGradient>
      <linearGradient id="rvWing" x1="0%" y1="0%" x2="100%" y2="100%">
        <stop offset="0%" stop-color="#fff8e0"/>
        <stop offset="55%" stop-color="#f2cb82"/>
        <stop offset="100%" stop-color="#ba7844"/>
      </linearGradient>
      <linearGradient id="rvGem" x1="20%" y1="0%" x2="80%" y2="100%">
        <stop offset="0%" stop-color="#fff2f8"/>
        <stop offset="35%" stop-color="#ff7aa8"/>
        <stop offset="78%" stop-color="#c92e64"/>
        <stop offset="100%" stop-color="#6b1438"/>
      </linearGradient>
    </defs>
    <rect width="64" height="64" fill="url(#rvBg)"/>
    <circle cx="32" cy="30" r="24" fill="url(#rvAura)"/>
    <!-- Radiant Dawn Rays -->
    <path d="M32 7 L33.4 17 L30.6 17 Z M32 54 L33.4 45 L30.6 45 Z M11 30 L20 31.4 L20 28.6 Z M53 30 L44 31.4 L44 28.6 Z" fill="#ffe9b0" opacity="0.55"/>
    <!-- Twin Sanctuary Angel Wings -->
    <path d="M25 32 C16 29 10 22 8 15 C14 17 20 20 26 25 Z M24 36 C16 35 11 31 9 25 C15 27 20 29 25 32 Z M25 40 C19 40 15 37 13 33 C18 34 22 36 26 37 Z" fill="url(#rvWing)"/>
    <path d="M39 32 C48 29 54 22 56 15 C50 17 44 20 38 25 Z M40 36 C48 35 53 31 55 25 C49 27 44 29 39 32 Z M39 40 C45 40 49 37 51 33 C46 34 42 36 38 37 Z" fill="url(#rvWing)"/>
    <!-- Central Faceted Rose-Crystal Revive Gem -->
    <polygon points="32,12 43,31 32,50 21,31" fill="url(#rvGem)" stroke="#fff0d8" stroke-width="1.3"/>
    <polygon points="32,12 37.5,31 32,50 26.5,31" fill="#ffffff" opacity="0.22"/>
    <polygon points="32,12 43,31 32,27 21,31" fill="#ffffff" opacity="0.34"/>
    <circle cx="32" cy="27" r="2.2" fill="#fffdf5"/>
  </svg>`;
  return `
    <div class="k9-slot revive" title="공유 부활 (${{count}}/${{maxCount}})">
      <div class="k9-card">
        <div class="k9-ch">
          <div class="k9-rim">
            <div class="k9-in">${{artSvg}}<span class="pot-cnt">${{count}}</span></div>
          </div>
        </div>
      </div>
      <span class="k9-key num">부활</span>
    </div>`;
}}

function slotHtml(keyLabel, iconSrc, opts = {{}}) {{
  const {{ cdTxt, cdDeg, combo, isPotion, count }} = opts;
  const dots = combo ? `<div class="combo-dots">${{[1,2,3].map(i => `<span class="cdot ${{i <= combo ? 'on' : ''}}"></span>`).join('')}}</div>` : '';
  const cdHtml = cdTxt ? `<div class="cd-sweep" style="--deg:${{cdDeg}}deg"><span class="cd-num">${{cdTxt}}</span></div>` : '';
  const cntHtml = count !== undefined ? `<span class="pot-cnt">${{count}}</span>` : '';
  return `
    <div class="k9-slot ${{isPotion ? 'potion' : ''}}">
      <div class="k9-card">
        <div class="k9-ch">
          <div class="k9-rim">
            <div class="k9-in"><img class="sk-img" src="${{iconSrc}}">${{dots}}${{cntHtml}}${{cdHtml}}</div>
          </div>
        </div>
      </div>
      <span class="k9-key num">${{keyLabel}}</span>
    </div>`;
}}

function renderPartyJobIcon(p) {{
  if (A.icons[hudIconMode]) {{
    return `<div class="job-ico-box">${{A.icons[hudIconMode][p.slug]}}</div>`;
  }}
  if (hudIconMode === 'dot_port') {{
    return `<div class="job-ico-box dot-port"><img src="${{A.sprites[p.slug].uri}}" alt="${{p.ko}}"></div>`;
  }}
  return `<div class="job-ico-box"><div class="role-sq" style="--rb:${{p.rBg}}">${{p.rCode}}</div></div>`;
}}

function renderTotBadge(tank) {{
  if (hudIconMode === 'letter') {{
    return `<span class="ff-tot-pip" style="--rb:${{tank.rBg}}">${{tank.rCode}}</span>`;
  }}
  const styleKey = A.icons[hudIconMode] ? hudIconMode : 'prism_sq_chamfer';
  return `<span class="ff-tot-ico">${{A.icons[styleKey][tank.slug]}}</span>`;
}}

function renderHud() {{
  const st = STAGES.find(x => x.id === stageId);
  const stMode = STATES[stateIdx].id;
  const cd = stMode === 'cd';
  const crisis = stMode === 'crisis';
  const party = getActiveRoster();
  const me = party.find(p => p.me) || party[0];
  const tank = party[0];

  const hp = me.hp;
  const lag = crisis ? 46 : Math.min(100, hp + 5);
  const maxHpNum = me.roleKey === 'tank' ? '1,700' : (me.roleKey === 'healer' ? '1,200' : '1,250');
  const hpTxt = `${{me.hpTxt}} / ${{maxHpNum}}`;
  const shTxt = crisis ? '+180' : (me.sh ? '+320' : '+140');
  const shW = crisis ? 16 : (me.sh || 12);

  document.getElementById('hudThemeTabs').innerHTML = HUD_THEMES.map(th =>
    `<button type="button" class="btn ${{th.id === hudTheme ? 'active' : ''}}" data-ht="${{th.id}}">${{th.label}}</button>`
  ).join('');
  document.getElementById('teamTabs').innerHTML = TEAMS.map(t =>
    `<button type="button" class="btn ${{t.id === teamMode ? 'sub-on' : ''}}" data-t="${{t.id}}">${{t.label}}</button>`
  ).join('');

  const hudEl = document.getElementById('hudRoot');
  const worldEl = document.getElementById('worldLayer');
  const glowId = GLOW_MODES[glowIdx].id;
  hudEl.classList.toggle('theme-s3', hudTheme === 's3');
  hudEl.classList.toggle('glow-iso', glowId === 'iso' || glowId === 'glass');
  hudEl.classList.toggle('glow-glass', glowId === 'glass');
  worldEl.classList.toggle('theme-s3', hudTheme === 's3');

  const hpBtn = document.getElementById('hpModeBtn');
  hpBtn.textContent = HP_MODES[hpModeIdx].label;
  hpBtn.classList.add('sub-on');

  const vBtn = document.getElementById('vModeBtn');
  vBtn.textContent = V_PCT_MODES[vModeIdx].label;
  vBtn.classList.add('sub-on');

  const glBtn = document.getElementById('glowModeBtn');
  glBtn.textContent = GLOW_MODES[glowIdx].label;
  glBtn.classList.toggle('sub-on', glowId !== 'off');
  document.getElementById('iconModeTabs').innerHTML = HUD_ICON_MODES.map(m =>
    `<button type="button" class="btn ${{m.id === hudIconMode ? 'sub-on' : ''}}" data-im="${{m.id}}">${{m.label}}</button>`
  ).join('');
  document.getElementById('stageTabs').innerHTML = STAGES.map(x =>
    `<button type="button" class="btn ${{x.id === stageId ? 'sub-on' : ''}}" data-s="${{x.id}}">${{x.label}}</button>`
  ).join('');

  const tkBtn = document.getElementById('tickModeBtn');
  tkBtn.textContent = showBoldTicks ? 'HP바 /: 진한 25% 눈금 + 실드 경계' : 'HP바 /: 실드 경계만 진하게';
  tkBtn.classList.toggle('sub-on', showBoldTicks);

  const ohBtn = document.getElementById('ohScopeBtn');
  ohBtn.textContent = showAllOverhead ? '머리 위 바: 전원 표시' : '머리 위 바: 내 캐릭터만';
  ohBtn.classList.toggle('sub-on', !showAllOverhead);

  const stBtn = document.getElementById('stateBtn');
  stBtn.textContent = STATES[stateIdx].label;
  stBtn.classList.toggle('sub-on', stateIdx > 0);

  document.getElementById('gameBg').src = A.scenes[st.id];

  // World-space Boss (official 3.0x scale) + 37px Party8 Heroes (official 1.7x scale) on 2.40x 4K+ map!
  const bossHtml = `
    <div class="boss-telegraph"></div>
    <div class="boss-unit">
      <div class="boss-shadow"></div>
      <img class="boss-sprite" src="${{A.bosses[st.id]}}" alt="${{st.boss}}">
    </div>`;
  const sorted = [...party].sort((a, b) => a.pos.y - b.pos.y);
  document.getElementById('worldLayer').innerHTML = bossHtml + sorted.map(p => {{
    const sp = A.sprites[p.slug];
    const showOh = showAllOverhead || p.me;
    const ohBar = showOh ? `
      <div class="char-oh" style="top:${{Math.max(4, sp.headPct - 4)}}%">
        ${{p.me ? `<div class="oh-pip"></div>` : ''}}
        ${{g2Bar({{
          type: 'sub',
          width: p.me ? 'clamp(36px,5.0cqw,50px)' : 'clamp(26px,3.7cqw,37px)',
          height: hudTheme === 's3'
            ? (p.me ? 'clamp(6.5px,0.8cqw,8.5px)' : 'clamp(5px,0.62cqw,6.5px)')
            : (p.me ? 'clamp(4.5px,0.6cqw,6.5px)' : 'clamp(3.2px,0.45cqw,4.8px)'),
          pct: p.hp, shieldPct: p.sh, low: p.hp <= 35, ally: !p.me, showTicks: false
        }})}}
      </div>` : '';
    return `
      <div class="char-unit" style="left:${{p.pos.x}}%;top:${{p.pos.y}}%;--rc:${{p.rCol}}">
        <div class="char-ring"></div>
        <img class="char-sprite" src="${{sp.uri}}" alt="${{p.ko}}">
        ${{ohBar}}
      </div>`;
  }}).join('');

  const s1 = slotHtml('1', A.skills9.k1, {{ combo: 2 }});
  const s2 = slotHtml('2', A.skills9.k2, {{ combo: 1 }});
  const s3 = slotHtml('3', A.skills9.k3, {{ cdTxt: cd ? '3.5' : '', cdDeg: 185 }});
  const s4 = slotHtml('4', A.skills9.k4);
  const sq = slotHtml('Q', A.skills9.kq, {{ cdTxt: cd ? '4.2' : '', cdDeg: 210 }});
  const ssp = slotHtml('SPC', A.skills9.kspace, {{ cdTxt: cd ? '0.9' : '', cdDeg: 120 }});
  const sr = slotHtml('R', A.skills9.kr);
  const sf = slotHtml('F', A.skills9.kf, {{ cdTxt: cd ? '9.0' : '', cdDeg: 265 }});
  const pot = slotHtml('X', A.skills9.flask, {{ isPotion: true, count: cd ? 2 : 3, cdTxt: cd ? '6.5' : '', cdDeg: 215 }});
  const rev = reviveSlotHtml(crisis ? 1 : 2, 2);

  const isS3 = hudTheme === 's3';
  const hpMode = HP_MODES[hpModeIdx].id;
  let playerHpBar = '';
  if (hpMode === 'bar_center') {{
    playerHpBar = g2Bar({{
      type: 'hp', width: '100%', height: isS3 ? 'clamp(19px,2.35cqw,24px)' : 'clamp(16px,2.05cqw,21px)',
      pct: hp, lagPct: lag, shieldPct: shW, low: crisis, showTicks: showBoldTicks,
      textHtml: `<div class="g2-hp-txt ts-hp"><span class="hp-center-val num"><span>${{hpTxt}}</span><span style="color:#a8eeff;font-size:0.88em">${{shTxt}}</span></span></div>`
    }});
  }} else {{
    const ffBar = g2Bar({{
      type: 'hp-ff14', width: '100%', height: isS3 ? 'clamp(13px,1.55cqw,16px)' : 'clamp(11px,1.3cqw,14px)',
      pct: hp, lagPct: lag, shieldPct: shW, low: crisis, showTicks: showBoldTicks
    }});
    const shHtml = (hpMode === 'ff14_sh') ? `<span class="hp-ff14-sh num">${{shTxt}}</span>` : '';
    playerHpBar = `
      <div class="hp-block-ff14">
        ${{ffBar}}
        <div class="hp-ff14-nums">
          <span class="hp-ff14-cur num ${{crisis ? 'low' : ''}}">${{me.hpTxt}}</span>
          ${{shHtml}}
        </div>
      </div>`;
  }}

  document.getElementById('hudRoot').innerHTML = `
  <div class="ff-boss">
    <div class="ff-boss-head ts-bold">
      <span class="ff-boss-name">${{st.boss}}</span>
      <span class="ff-boss-pct num">${{st.hpPct.toFixed(1)}}%</span>
    </div>
    ${{g2Bar({{ type:'boss', width:'100%', height: isS3 ? 'clamp(11px,1.35cqw,14px)' : 'clamp(9px,1.15cqw,12px)', pct:st.hpPct, lagPct:st.lagPct, showTicks: showBoldTicks }})}}
    <div class="ff-boss-meta">
      <div style="display:flex;gap:6px">
        ${{statusIcon(A.skills9.k4, '12', {{ debuff: true, small: true }})}}
        ${{statusIcon(A.skills9.buff_star, '7', {{ debuff: true, small: true }})}}
      </div>
      <div class="ff-tot ts-crisp">
        <span style="color:${{isS3 ? '#ffe8a8' : '#96ebff'}}">▸</span>
        ${{renderTotBadge(tank)}}
        <span>${{tank.ko}}</span>
        ${{g2Bar({{ type:'sub', width:'clamp(56px,6.8cqw,76px)', height: isS3 ? '7.5px' : '6px', pct:tank.hp, shieldPct:tank.sh, low:tank.hp<=35, showTicks:false }})}}
      </div>
    </div>
    <div class="c3-flow">
      <div class="c3-head">
        <span class="c3-name">${{cd ? '다음 패턴 대기' : st.cast}}</span>
        <span class="c3-sec num">${{cd ? '2.1s' : st.castSec}}</span>
      </div>
      ${{g2Bar({{ type:'cast', width:'100%', height: isS3 ? 'clamp(6.8px,0.82cqw,8.5px)' : 'clamp(5px,0.65cqw,6.5px)', pct:cd ? 22 : st.castPct, showTicks:false }})}}
    </div>
  </div>

  <div class="ff-party ${{teamMode === 'raid8' ? 'raid8' : ''}}">
    ${{party.map(p => {{
      const low = p.hp <= 35;
      return `
      <div class="ff-prow" data-pick="${{p.key}}" title="클릭해 기준 캐릭터로 전환">
        <div class="ff-rcol">
          ${{renderPartyJobIcon(p)}}
          <div class="enm-row">
            <span class="enm-rk num ts-crisp" style="color:${{p.aggro === 'A' ? '#ff707d' : '#ffd88a'}}">${{p.aggro}}</span>
            <div class="enm-tr"><div class="enm-fl" style="width:${{p.enm}}%;background:${{p.aggro === 'A' ? '#ff5766' : '#f2b857'}}"></div></div>
          </div>
        </div>
        <div class="ff-pbody">
          <div class="ff-ptop ts-crisp">
            <span style="color:${{p.me ? '#fff4cf' : '#fff'}}">${{p.ko}}</span>
            <span class="num" style="color:${{low ? '#ff9aa4' : '#eef4ff'}}">${{p.hpTxt}}</span>
          </div>
          ${{g2Bar({{ type:'sub', width:'100%', height: teamMode === 'raid8' ? (isS3 ? 'clamp(6.5px,0.78cqw,8px)' : 'clamp(4.5px,0.55cqw,6px)') : (isS3 ? 'clamp(7.5px,0.92cqw,9.5px)' : 'clamp(5.5px,0.72cqw,7.5px)'), pct:p.hp, shieldPct:p.sh, low }})}}
        </div>
        <div style="min-width:20px;display:flex;gap:4px">
          ${{p.buff && teamMode !== 'raid8' ? statusIcon(A.skills9.kr, p.buff, {{ small: true }}) : ''}}
        </div>
      </div>`;
    }}).join('')}}
  </div>

  <div class="ff-duty ts-crisp">
    <div class="ff-duty-t">${{st.sub}}</div>
    <div class="ff-duty-s">
      <span class="num">00:28</span>
    </div>
  </div>

  <div class="bot-anchor">
    <div class="core-9-col">
      <div class="status-row">
        <div class="status-grp">
          ${{statusIcon(A.skills9.kq, '3.2')}}
          ${{statusIcon(A.skills9.kr, '6.0')}}
          ${{statusIcon(A.skills9.crest, '12')}}
        </div>
        <div class="status-grp">
          ${{statusIcon(A.skills9.buff_star, crisis ? '4.5' : '5.1', {{ debuff: true }})}}
        </div>
      </div>
      ${{playerHpBar}}
      <div class="dock-row">
        <div class="revive-anchor">${{rev}}</div>
        <div class="wing-2x2">${{s3}}${{s4}}${{s1}}${{s2}}</div>
        ${{renderCenterV(cd)}}
        <div class="wing-2x2">${{sr}}${{sf}}${{sq}}${{ssp}}</div>
        <div class="potion-anchor">${{pot}}</div>
      </div>
    </div>
  </div>`;

  document.querySelectorAll('[data-ht]').forEach(el => el.addEventListener('click', () => {{ hudTheme = el.dataset.ht; renderHud(); }}));
  document.querySelectorAll('[data-t]').forEach(el => el.addEventListener('click', () => {{ teamMode = el.dataset.t; renderAll(); }}));
  document.querySelectorAll('[data-im]').forEach(el => el.addEventListener('click', () => {{ hudIconMode = el.dataset.im; renderHud(); }}));
  document.querySelectorAll('[data-s]').forEach(el => el.addEventListener('click', () => {{ stageId = el.dataset.s; renderHud(); }}));
  document.querySelectorAll('[data-pick]').forEach(el => el.addEventListener('click', () => {{ selectedMeKey = el.dataset.pick; renderAll(); }}));
}}

function renderIconGallery() {{
  document.getElementById('styleTabs').innerHTML = ICON_STYLES.map(s =>
    `<button type="button" class="btn ${{s.id === galleryStyle ? 'active' : ''}}" data-st="${{s.id}}">${{s.label}}</button>`
  ).join('');

  document.getElementById('roleFilterTabs').innerHTML = ROLE_FILTERS.map(f =>
    `<button type="button" class="btn ${{f.id === roleFilter ? 'sub-on' : ''}}" data-rf="${{f.id}}">${{f.label}}</button>`
  ).join('');

  const list = A.roster.filter(c => {{
    if (roleFilter === 'all') return true;
    if (roleFilter === 'party8') return c.party8;
    return c.roleKey === roleFilter;
  }});

  document.getElementById('iconGrid').innerHTML = list.map(c => {{
    const svg = A.icons[galleryStyle][c.slug];
    const sp = A.sprites[c.slug];
    const isSel = c.key === selectedMeKey;
    return `
    <div class="ic-card ${{isSel ? 'selected' : ''}}" data-card-key="${{c.key}}" data-party8="${{c.party8 ? '1' : '0'}}">
      <div class="ic-top">
        <div class="ic-meta">
          <div class="ic-name">
            <span class="num" style="opacity:0.62">${{c.num}}</span>
            <span>${{c.ko}}</span>
            <span class="ic-role-badge" style="background:${{c.rBg}}">${{c.roleShort}}</span>
            ${{c.party8 ? '<span class="ic-p8">37px</span>' : ''}}
          </div>
          <div class="ic-weapon">${{c.weaponKo}}</div>
        </div>
      </div>
      <div class="ic-stage">
        <div class="ic-hero-pair">
          <div class="ic-svg-lg">${{svg}}</div>
          <img class="ic-char-sp" src="${{sp.uri}}" alt="${{c.ko}}">
        </div>
        <div class="ic-sizes">
          <div class="ic-size-row"><span class="ic-sz-lbl">24px</span><div class="ic-sz-24">${{svg}}</div></div>
          <div class="ic-size-row"><span class="ic-sz-lbl">18px</span><div class="ic-sz-18">${{svg}}</div></div>
        </div>
      </div>
      <div class="ic-motif">${{c.motif}}</div>
    </div>`;
  }}).join('');

  document.querySelectorAll('[data-st]').forEach(el => el.addEventListener('click', () => {{
    galleryStyle = el.dataset.st;
    if (galleryStyle !== 'pure_symbol') hudIconMode = galleryStyle;
    renderAll();
  }}));
  document.querySelectorAll('[data-rf]').forEach(el => el.addEventListener('click', () => {{ roleFilter = el.dataset.rf; renderIconGallery(); }}));
  document.querySelectorAll('[data-card-key]').forEach(el => el.addEventListener('click', () => {{
    if (el.dataset.party8 === '1') {{
      const k = el.dataset.cardKey;
      selectedMeKey = k;
      if (['guardian','chrono','dragon','nebula'].includes(k) && teamMode === 'teamB') teamMode = 'teamA';
      if (['lance','bard','dual','causality'].includes(k) && teamMode === 'teamA') teamMode = 'teamB';
      renderAll();
    }}
  }}));
}}

function renderAll() {{
  renderHud();
  renderIconGallery();
}}

document.getElementById('hpModeBtn').addEventListener('click', () => {{ hpModeIdx = (hpModeIdx + 1) % HP_MODES.length; renderHud(); }});
document.getElementById('vModeBtn').addEventListener('click', () => {{ vModeIdx = (vModeIdx + 1) % V_PCT_MODES.length; renderHud(); }});
document.getElementById('glowModeBtn').addEventListener('click', () => {{ glowIdx = (glowIdx + 1) % GLOW_MODES.length; renderHud(); }});
document.getElementById('tickModeBtn').addEventListener('click', () => {{ showBoldTicks = !showBoldTicks; renderHud(); }});
document.getElementById('ohScopeBtn').addEventListener('click', () => {{ showAllOverhead = !showAllOverhead; renderHud(); }});
document.getElementById('stateBtn').addEventListener('click', () => {{ stateIdx = (stateIdx + 1) % STATES.length; renderHud(); }});

renderAll();
</script>
</body>
</html>
"""
    return html


def main():
    icon_svgs = write_svgs_and_manifest()

    # 1) Standalone root HTML gallery in UI-Reasource (high-res 1280x720 WebP backdrops!)
    standalone_assets = pack_all_assets(icon_svgs, backdrop_size=(1280, 720), backdrop_q=84)
    root_html_path = os.path.join(REPO_ROOT, "UI_전투HUD_및_캐릭터아이콘_갤러리.html")
    standalone_html = render_html(standalone_assets, mode="standalone")
    with open(root_html_path, "w", encoding="utf-8", newline="\n") as f:
        f.write(standalone_html)
    print(f"Wrote standalone root gallery: {root_html_path} ({os.path.getsize(root_html_path)/1024:.1f} KB)")

    # 2) Lightweight Orca inline visual (<512 KB) in chat scratch (960x540 WebP backdrops!)
    orca_assets = pack_all_assets(icon_svgs, backdrop_size=(960, 540), backdrop_q=78)
    os.makedirs(CHAT_SCRATCH, exist_ok=True)
    orca_html_path = os.path.join(CHAT_SCRATCH, "astella2d-s3-ff14-hpbar-hud.html")
    orca_html = render_html(orca_assets, mode="orca")
    with open(orca_html_path, "w", encoding="utf-8", newline="\n") as f:
        f.write(orca_html)
    sz = os.path.getsize(orca_html_path)
    print(f"Wrote Orca inline visual: {orca_html_path} ({sz/1024:.1f} KB)")
    assert sz < 512 * 1024, f"Orca visual exceeds 512 KB limit: {sz} bytes!"


if __name__ == "__main__":
    main()
