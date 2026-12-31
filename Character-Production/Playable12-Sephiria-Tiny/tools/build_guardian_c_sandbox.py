# -*- coding: utf-8 -*-
"""
Build the Unified Playable Boss-Arena Combat Sandbox (`Animations/index.html`) for
Proposal C ("3번 수호기사" — 03_compact_chunky_34px, 37px hero) using the shared
high-frame Party8 engine (supports Idle 12F + 3-step Blink, Run 12F + 3-step Blink,
and Boss-Grade 10F/12F Skills @ 16 FPS with 2단계 클린 스테인드글라스 VFX).
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import party8_engine as pe

ROOT = pe.ROOT
PROP_C_DIR = os.path.join(
    ROOT,
    "Character-Production",
    "Playable12-Sephiria-Tiny",
    "BossMatched-5Concepts",
    "03_compact_chunky_34px",
)
ANIM_DIR = os.path.join(PROP_C_DIR, "Animations")
ATTACKS_DIR = os.path.join(ANIM_DIR, "Attacks")
VFX_ROOT = os.path.join(
    ROOT,
    "Character-Production",
    "Playable12-Sephiria-Tiny",
    "01_guardian",
    "Skills",
    "VFX",
)

VFX_FILES = {
    "vfx_holy_cross_x": {
        "path": os.path.join(ATTACKS_DIR, "VFX", "vfx_holy_cross_x", "vfx_holy_cross_x_Sheet.png"),
        "frames": 18, "fps": 24, "size": 96, "pivotX": 48, "pivotY": 54,
    },
    "vfx_01_dawn_cross_burst": {
        "path": os.path.join(VFX_ROOT, "vfx_01_dawn_cross_burst", "vfx_01_dawn_cross_burst_Sheet.png"),
        "frames": 24, "fps": 24, "size": 96, "pivotX": 48, "pivotY": 70,
    },
    "vfx_02_shield_slam_impact": {
        "path": os.path.join(VFX_ROOT, "vfx_02_shield_slam_impact", "vfx_02_shield_slam_impact_Sheet.png"),
        "frames": 24, "fps": 24, "size": 96, "pivotX": 48, "pivotY": 70,
    },
    "vfx_03_sword_wave_proj": {
        "path": os.path.join(VFX_ROOT, "vfx_03_sword_wave_proj", "vfx_03_sword_wave_proj_Sheet.png"),
        "frames": 24, "fps": 24, "size": 96, "pivotX": 48, "pivotY": 66,
        "startFrame": 8,
    },
    "vfx_04_judgment_heaven_sword": {
        "path": os.path.join(VFX_ROOT, "vfx_04_judgment_heaven_sword", "vfx_04_judgment_heaven_sword_Sheet.png"),
        "frames": 24, "fps": 24, "size": 96, "pivotX": 48, "pivotY": 70,
    },
    "vfx_light_sword_call": {
        "path": os.path.join(ATTACKS_DIR, "VFX", "vfx_light_sword_call", "vfx_light_sword_call_Sheet.png"),
        "frames": 24, "fps": 24, "size": 96, "pivotX": 48, "pivotY": 76,
        "impactTriggerFrame": 9,
    },
    "vfx_06_counter_impact": {
        "path": os.path.join(VFX_ROOT, "vfx_06_counter_impact", "vfx_06_counter_impact_Sheet.png"),
        "frames": 24, "fps": 24, "size": 96, "pivotX": 48, "pivotY": 54,
    },
}

CHAR_CFG = {
    "slug": "01_guardian",
    "file_prefix": "guardian_c",
    "ko": "수호기사",
    "en": "Guardian Knight",
    "role": "탱커",
    "height_px": 37,
    "eye_top": (24, 46, 112, 255),
    "eye_bot": (76, 148, 242, 255),
    "hair_bang": (246, 242, 230, 255),
}


def main():
    html_path, kb = pe.build_character_sandbox_html(
        CHAR_CFG,
        ANIM_DIR,
        VFX_FILES,
        back_href="../../../BossMatched-37px-Party8/index.html",
    )
    print(f"=== UNIFIED COMBAT SANDBOX BUILT ===\n  {html_path} ({kb:.1f} KB)")


if __name__ == "__main__":
    main()
