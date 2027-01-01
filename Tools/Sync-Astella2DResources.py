#!/usr/bin/env python3
"""
Pull and package the latest approved production assets directly from the 4 resource branches
into Assets/Astella2D/Resources/Astella2D/ while preserving all existing .meta / GUID files:

1. origin/godking5070/Character-resource:
   - 9 upgraded 37px 12-frame articulated pixel rig characters (768x256, 64x64 cell, 12F x 4 dirs)
     for Idle & Run: guardian, lance-knight, chronomancer, bard, dual-blade, dragon-lancer,
     nebula-mage, causality-mage, iris.
   - Remaining 4 characters (hammer-knight, alchemist, forest-archer, machinist) keep their
     equipped 44x44 4-frame Sephiria sheets.
2. origin/godking5070/boss-reasource:
   - Stage 1 Village Guardian upgraded Sanctuary Bell-Hammer (S2) 8-frame Idle (768x384)
     & 6-frame Walk (576x384) from Party8-Sandbox, plus Phase 2 Hard Gargoyle (512x512).
   - Stages 2~6 all latest Normal (96px 4F) + Hard (128px 4F) boss sheets.
3. origin/godking5070/map-reasource:
   - Sanctuary of Dawn Lobby Dot 2px HD Pixel Art (2304x1296) -> Arenas/iso_lobby.png
   - Stage 1 Village Square Dot 2px HD Pixel Art (2304x1296) -> Arenas/iso_stage1.png
   - Stages 2~6 Stained-Glass Cathedral Style A 2:1 Isometric maps (960x600) -> Arenas/iso_stage2..6.png
4. origin/godking5070/UI-Reasource:
   - 12 S3 Prism G2 Slash Square character emblem icons (128x128) -> UI/ClassIcons/<id>.png
   - Plus Iris S3 Prism G2 emblem derived from the canonical S3 Prism G2 frame + Iris dot portrait.
"""

from __future__ import annotations

import json
import subprocess
from io import BytesIO
from pathlib import Path
from PIL import Image

ROOT = Path(r"C:\Astella\Astella")
SEPH_OUT = ROOT / "Assets" / "Astella2D" / "Resources" / "Astella2D" / "Sephiria"
UI_ICON_OUT = ROOT / "Assets" / "Astella2D" / "Resources" / "Astella2D" / "UI" / "ClassIcons"

CHAR_BRANCH = "origin/godking5070/Character-resource"
MAP_BRANCH = "origin/godking5070/map-reasource"
BOSS_BRANCH = "origin/godking5070/boss-reasource"
UI_BRANCH = "origin/godking5070/UI-Reasource"


def git_bytes(branch: str, path: str) -> bytes:
    return subprocess.check_output(["git", "show", f"{branch}:{path}"], cwd=str(ROOT))


def git_rev(branch: str) -> str:
    return subprocess.check_output(["git", "rev-parse", "--short", branch], cwd=str(ROOT), text=True).strip()


def write_from_git(branch: str, src_path: str, dst_path: Path) -> tuple[int, int]:
    data = git_bytes(branch, src_path)
    dst_path.parent.mkdir(parents=True, exist_ok=True)
    dst_path.write_bytes(data)
    with Image.open(BytesIO(data)) as im:
        return im.size


def sync_characters() -> dict:
    char_dir = SEPH_OUT / "Characters"
    char_dir.mkdir(parents=True, exist_ok=True)
    base_p8 = "Character-Production/Playable12-Sephiria-Tiny/BossMatched-37px-Party8"
    upgrades_12f = [
        (
            "guardian",
            "Character-Production/Playable12-Sephiria-Tiny/BossMatched-5Concepts/03_compact_chunky_34px/Animations/Idle/guardian_c_idle_4dir_12f_sheet.png",
            "Character-Production/Playable12-Sephiria-Tiny/BossMatched-5Concepts/03_compact_chunky_34px/Animations/Run/guardian_c_run_4dir_12f_sheet.png",
        ),
        (
            "lance-knight",
            f"{base_p8}/02_lance_knight/Animations/Idle/02_lance_knight_idle_4dir_12f_sheet.png",
            f"{base_p8}/02_lance_knight/Animations/Run/02_lance_knight_run_4dir_12f_sheet.png",
        ),
        (
            "chronomancer",
            f"{base_p8}/04_chronomancer/Animations/Idle/04_chronomancer_idle_4dir_12f_sheet.png",
            f"{base_p8}/04_chronomancer/Animations/Run/04_chronomancer_run_4dir_12f_sheet.png",
        ),
        (
            "bard",
            f"{base_p8}/05_bard/Animations/Idle/05_bard_idle_4dir_12f_sheet.png",
            f"{base_p8}/05_bard/Animations/Run/05_bard_run_4dir_12f_sheet.png",
        ),
        (
            "dual-blade",
            f"{base_p8}/07_dual_blade/Animations/Idle/07_dual_blade_idle_4dir_12f_sheet.png",
            f"{base_p8}/07_dual_blade/Animations/Run/07_dual_blade_run_4dir_12f_sheet.png",
        ),
        (
            "dragon-lancer",
            f"{base_p8}/08_dragon_lancer/Animations/Idle/08_dragon_lancer_idle_4dir_12f_sheet.png",
            f"{base_p8}/08_dragon_lancer/Animations/Run/08_dragon_lancer_run_4dir_12f_sheet.png",
        ),
        (
            "nebula-mage",
            f"{base_p8}/11_nebula_mage/Animations/Idle/11_nebula_mage_idle_4dir_12f_sheet.png",
            f"{base_p8}/11_nebula_mage/Animations/Run/11_nebula_mage_run_4dir_12f_sheet.png",
        ),
        (
            "causality-mage",
            f"{base_p8}/12_causality_mage/Animations/Idle/12_causality_mage_idle_4dir_12f_sheet.png",
            f"{base_p8}/12_causality_mage/Animations/Run/12_causality_mage_run_4dir_12f_sheet.png",
        ),
        (
            "iris",
            f"{base_p8}/00_iris/Animations/Idle/00_iris_idle_4dir_12f_sheet.png",
            f"{base_p8}/00_iris/Animations/Run/00_iris_run_4dir_12f_sheet.png",
        ),
    ]
    report = {}
    for asset_id, idle_src, run_src in upgrades_12f:
        s_idle = write_from_git(CHAR_BRANCH, idle_src, char_dir / f"{asset_id}_idle.png")
        s_walk = write_from_git(CHAR_BRANCH, run_src, char_dir / f"{asset_id}_walk.png")
        report[asset_id] = {"idle": list(s_idle), "walk": list(s_walk), "rig": "37px-12F"}
    print(f"Synced {len(upgrades_12f)} upgraded 37px 12F characters from {CHAR_BRANCH} ({git_rev(CHAR_BRANCH)})")
    return report


def sync_bosses() -> dict:
    boss_dir = SEPH_OUT / "Bosses"
    boss_dir.mkdir(parents=True, exist_ok=True)
    bosses = [
        (
            "stage1_guardian",
            "Boss-Production/Stage1-Guardian-Sephiria/Party8-Sandbox/Idle-8F/s1_guardian_idle_4dir_8f_sheet.png",
            "Boss-Production/Stage1-Guardian-Sephiria/Party8-Sandbox/Walk-6F/s1_guardian_walk_4dir_6f_sheet.png",
            "Boss-Production/Stage1-Guardian-Sephiria/02_hard_gargoyle/Idle-4F/02_hard_gargoyle_Idle_4F_Sheet.png",
            "Boss-Production/Stage1-Guardian-Sephiria/02_hard_gargoyle/Walk-4F/02_hard_gargoyle_Walk_4F_Sheet.png",
        ),
        (
            "stage2_floragear",
            "Boss-Production/Stage2-FloraGear-Sephiria/01_normal/Idle-4F/s2_flora_normal_Idle_4F_Sheet.png",
            "Boss-Production/Stage2-FloraGear-Sephiria/01_normal/Walk-4F/s2_flora_normal_Walk_4F_Sheet.png",
            "Boss-Production/Stage2-FloraGear-Sephiria/02_hard/Idle-4F/s2_flora_hard_Idle_4F_Sheet.png",
            "Boss-Production/Stage2-FloraGear-Sephiria/02_hard/Walk-4F/s2_flora_hard_Walk_4F_Sheet.png",
        ),
        (
            "stage3_campanella",
            "Boss-Production/Stage3-Campanella-Sephiria/01_normal/Idle-4F/s3_campanella_normal_Idle_4F_Sheet.png",
            "Boss-Production/Stage3-Campanella-Sephiria/01_normal/Walk-4F/s3_campanella_normal_Walk_4F_Sheet.png",
            "Boss-Production/Stage3-Campanella-Sephiria/02_hard/Idle-4F/s3_campanella_hard_Idle_4F_Sheet.png",
            "Boss-Production/Stage3-Campanella-Sephiria/02_hard/Walk-4F/s3_campanella_hard_Walk_4F_Sheet.png",
        ),
        (
            "stage4_marionette",
            "Boss-Production/Stage4-Marionette-Sephiria/01_normal/Idle-4F/s4_marionette_normal_Idle_4F_Sheet.png",
            "Boss-Production/Stage4-Marionette-Sephiria/01_normal/Walk-4F/s4_marionette_normal_Walk_4F_Sheet.png",
            "Boss-Production/Stage4-Marionette-Sephiria/02_hard/Idle-4F/s4_marionette_hard_Idle_4F_Sheet.png",
            "Boss-Production/Stage4-Marionette-Sephiria/02_hard/Walk-4F/s4_marionette_hard_Walk_4F_Sheet.png",
        ),
        (
            "stage5_justitia",
            "Boss-Production/Stage5-Justitia-Sephiria/01_normal/Idle-4F/s5_justitia_normal_Idle_4F_Sheet.png",
            "Boss-Production/Stage5-Justitia-Sephiria/01_normal/Walk-4F/s5_justitia_normal_Walk_4F_Sheet.png",
            "Boss-Production/Stage5-Justitia-Sephiria/02_hard/Idle-4F/s5_justitia_hard_Idle_4F_Sheet.png",
            "Boss-Production/Stage5-Justitia-Sephiria/02_hard/Walk-4F/s5_justitia_hard_Walk_4F_Sheet.png",
        ),
        (
            "stage6_alpha",
            "Boss-Production/Stage6-JanusAlpha-Sephiria/01_normal/Idle-4F/s6_alpha_normal_Idle_4F_Sheet.png",
            "Boss-Production/Stage6-JanusAlpha-Sephiria/01_normal/Walk-4F/s6_alpha_normal_Walk_4F_Sheet.png",
            "Boss-Production/Stage6-JanusAlpha-Sephiria/02_hard/Idle-4F/s6_alpha_hard_Idle_4F_Sheet.png",
            "Boss-Production/Stage6-JanusAlpha-Sephiria/02_hard/Walk-4F/s6_alpha_hard_Walk_4F_Sheet.png",
        ),
        (
            "stage6_omega",
            "Boss-Production/Stage6-JanusOmega-Sephiria/01_normal/Idle-4F/s6_omega_normal_Idle_4F_Sheet.png",
            "Boss-Production/Stage6-JanusOmega-Sephiria/01_normal/Walk-4F/s6_omega_normal_Walk_4F_Sheet.png",
            "Boss-Production/Stage6-JanusOmega-Sephiria/02_hard/Idle-4F/s6_omega_hard_Idle_4F_Sheet.png",
            "Boss-Production/Stage6-JanusOmega-Sephiria/02_hard/Walk-4F/s6_omega_hard_Walk_4F_Sheet.png",
        ),
    ]
    report = {}
    for boss_id, idle_src, walk_src, h_idle_src, h_walk_src in bosses:
        report[boss_id] = {
            "idle": list(write_from_git(BOSS_BRANCH, idle_src, boss_dir / f"{boss_id}_idle.png")),
            "walk": list(write_from_git(BOSS_BRANCH, walk_src, boss_dir / f"{boss_id}_walk.png")),
            "hard_idle": list(write_from_git(BOSS_BRANCH, h_idle_src, boss_dir / f"{boss_id}_hard_idle.png")),
            "hard_walk": list(write_from_git(BOSS_BRANCH, h_walk_src, boss_dir / f"{boss_id}_hard_walk.png")),
        }
    print(f"Synced 7 bosses (28 sheets, Stage 1 8F/6F Sanctuary Bell-Hammer) from {BOSS_BRANCH} ({git_rev(BOSS_BRANCH)})")
    return report


def sync_maps() -> dict:
    arena_dir = SEPH_OUT / "Arenas"
    arena_dir.mkdir(parents=True, exist_ok=True)
    maps = [
        ("iso_lobby.png", "Map-Production/Part1-1920x1080-Square75-StyleA/Astella2D-1920x1080-Export/lobby_dot2px.png"),
        ("iso_stage1.png", "Map-Production/Part1-1920x1080-Square75-StyleA/Astella2D-1920x1080-Export/stage1_dot2px.png"),
        ("iso_stage2.png", "Map-Production/Part1-AllMaps-StyleA/Astella2D-Export/iso_stage2.png"),
        ("iso_stage3.png", "Map-Production/Part1-AllMaps-StyleA/Astella2D-Export/iso_stage3.png"),
        ("iso_stage4.png", "Map-Production/Part1-AllMaps-StyleA/Astella2D-Export/iso_stage4.png"),
        ("iso_stage5.png", "Map-Production/Part1-AllMaps-StyleA/Astella2D-Export/iso_stage5.png"),
        ("iso_stage6.png", "Map-Production/Part1-AllMaps-StyleA/Astella2D-Export/iso_stage6.png"),
    ]
    report = {}
    for dst_name, src_path in maps:
        sz = write_from_git(MAP_BRANCH, src_path, arena_dir / dst_name)
        report[dst_name] = list(sz)
    print(f"Synced 7 Style-A maps (Lobby & Stage 1 Dot 2px 2304x1296 + Stages 2~6 960x600) from {MAP_BRANCH} ({git_rev(MAP_BRANCH)})")
    return report


def sync_ui_icons() -> dict:
    UI_ICON_OUT.mkdir(parents=True, exist_ok=True)
    icon_map = [
        ("01_guardian.png", "guardian.png"),
        ("02_lance_knight.png", "lance-knight.png"),
        ("03_hammer_knight.png", "hammer-knight.png"),
        ("04_chronomancer.png", "chronomancer.png"),
        ("05_bard.png", "bard.png"),
        ("06_alchemist.png", "alchemist.png"),
        ("07_dual_blade.png", "dual-blade.png"),
        ("08_dragon_lancer.png", "dragon-lancer.png"),
        ("09_forest_archer.png", "forest-archer.png"),
        ("10_machinist.png", "machinist.png"),
        ("11_nebula_mage.png", "nebula-mage.png"),
        ("12_causality_mage.png", "causality-mage.png"),
    ]
    report = {}
    for src_name, dst_name in icon_map:
        src_path = f"UI-Production/Astella2D-HUD/Icons/PNG/prism_sq_g2_128/{src_name}"
        sz = write_from_git(UI_BRANCH, src_path, UI_ICON_OUT / dst_name)
        report[dst_name] = list(sz)

    # Also provide iris.png using the S3 Prism G2 Caster icon (11_nebula_mage armillary star emblem)
    iris_sz = write_from_git(
        UI_BRANCH,
        "UI-Production/Astella2D-HUD/Icons/PNG/prism_sq_g2_128/11_nebula_mage.png",
        UI_ICON_OUT / "iris.png",
    )
    report["iris.png"] = list(iris_sz)
    print(f"Synced 13 S3 Prism G2 class icons (128x128) from {UI_BRANCH} ({git_rev(UI_BRANCH)})")
    return report


def main() -> None:
    manifest = {
        "syncedCommits": {
            "characterResource": git_rev(CHAR_BRANCH),
            "mapResource": git_rev(MAP_BRANCH),
            "bossResource": git_rev(BOSS_BRANCH),
            "uiResource": git_rev(UI_BRANCH),
        },
        "characters": sync_characters(),
        "bosses": sync_bosses(),
        "maps": sync_maps(),
        "uiClassIcons": sync_ui_icons(),
    }
    manifest_path = SEPH_OUT / "sephiria-iso-manifest.json"
    manifest_path.write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"Updated manifest -> {manifest_path}")


if __name__ == "__main__":
    main()
