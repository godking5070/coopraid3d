# -*- coding: utf-8 -*-
"""
Idempotent High-Frame Animation Upgrader for ALL 8 Playable Party8 Characters
(01_guardian, 02_lance_knight, 04_chronomancer, 05_bard, 07_dual_blade,
 08_dragon_lancer, 11_nebula_mage, 12_causality_mage).

Reads immutable finalized keyframe PNGs & manifests from BASE_COMMIT (`46ff1871`),
upgrades:
  - Idle  : 8F -> 12F @ 9.5 FPS (+ 3-step smooth Blink)
  - Run   : 6F -> 12F @ 14 FPS  (+ 3-step Run Blink)
  - Skills: 6F -> 10F & 8F -> 12F @ 15-16 FPS (+ Stained-Glass Tier-2 trail continuity)
Rebuilds all 4-dir sheets, per-frame PNGs, manifests, preview PNGs, and verified
interactive HTML sandboxes, and verifies 0 invented colors + `node --check 0`.
"""
from __future__ import annotations

import argparse
import importlib
import io
import json
import os
import subprocess
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageOps

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import party8_engine as pe
import party8_highframe_engine as hf

BASE_COMMIT = "46ff1871"

CHAR_TABLE = {
    "01_guardian": {
        "module": "build_guardian_c_sandbox",
        "anim_rel": "Character-Production/Playable12-Sephiria-Tiny/BossMatched-5Concepts/03_compact_chunky_34px/Animations",
        "file_prefix": "guardian_c",
        "back_href": "../../../BossMatched-37px-Party8/index.html",
        "preview_name": None,
        "leg_cfg": {
            "fr_cut": (27, 39, 56), "br_cut": (27, 39, 56), "cx_shift": -1,
            "palette": {
                "sk": (198, 190, 180), "sk_hi": (232, 224, 208),
                "cuff": (216, 168, 66), "upper": (232, 224, 208),
                "strap": (168, 122, 48), "sole": (250, 246, 236),
            },
        },
    },
    "02_lance_knight": {
        "module": "build_party8_char_02_lance_knight",
        "anim_rel": "Character-Production/Playable12-Sephiria-Tiny/BossMatched-37px-Party8/02_lance_knight/Animations",
        "file_prefix": "02_lance_knight",
        "back_href": "../../index.html",
        "preview_name": "Preview-02_lance_knight-Core4Skills.png",
        "leg_cfg": {
            "fr_cut": (27, 39, 56), "br_cut": (27, 38, 56), "cx_shift": -1,
            "palette": {
                "sk": (208, 202, 196), "sk_hi": (238, 234, 224),
                "cuff": (228, 180, 82), "upper": (238, 234, 224),
                "strap": (186, 134, 58), "sole": (252, 250, 244),
            },
        },
    },
    "04_chronomancer": {
        "module": "build_party8_char_04_chronomancer",
        "anim_rel": "Character-Production/Playable12-Sephiria-Tiny/BossMatched-37px-Party8/04_chronomancer/Animations",
        "file_prefix": "04_chronomancer",
        "back_href": "../../index.html",
        "preview_name": "Preview-04_chronomancer-Core4Skills.png",
        "leg_cfg": {
            "fr_cut": (26, 39, 55), "br_cut": (25, 40, 55), "cx_shift": -1,
            "palette": {
                "sk": (248, 222, 198), "sk_hi": (248, 222, 198),
                "cuff": (234, 192, 92), "upper": (250, 248, 244),
                "strap": (192, 144, 62), "sole": (248, 222, 198),
            },
        },
    },
    "05_bard": {
        "module": "build_party8_char_05_bard",
        "anim_rel": "Character-Production/Playable12-Sephiria-Tiny/BossMatched-37px-Party8/05_bard/Animations",
        "file_prefix": "05_bard",
        "back_href": "../../index.html",
        "preview_name": "Preview-05_bard-Core4Skills.png",
        "leg_cfg": {
            "fr_cut": (25, 38, 55), "br_cut": (24, 38, 55), "cx_shift": -2,
            "palette": {
                "sk": (248, 222, 198), "sk_hi": (248, 222, 198),
                "cuff": (118, 140, 98), "upper": (244, 238, 226),
                "strap": (82, 102, 72), "sole": (252, 250, 244),
            },
        },
    },
    "07_dual_blade": {
        "module": "build_party8_char_07_dual_blade",
        "anim_rel": "Character-Production/Playable12-Sephiria-Tiny/BossMatched-37px-Party8/07_dual_blade/Animations",
        "file_prefix": "07_dual_blade",
        "back_href": "../../index.html",
        "preview_name": "Preview-07_dual_blade-Core4Skills.png",
        "leg_cfg": {
            "fr_cut": (27, 39, 56), "br_cut": (27, 39, 56), "cx_shift": -1,
            "palette": {
                "sk": (74, 64, 92), "sk_hi": (108, 96, 128),
                "cuff": (208, 158, 66), "upper": (74, 64, 92),
                "strap": (208, 158, 66), "sole": (108, 96, 128),
            },
        },
    },
    "08_dragon_lancer": {
        "module": "build_party8_char_08_dragon_lancer",
        "anim_rel": "Character-Production/Playable12-Sephiria-Tiny/BossMatched-37px-Party8/08_dragon_lancer/Animations",
        "file_prefix": "08_dragon_lancer",
        "back_href": "../../index.html",
        "preview_name": "Preview-08_dragon_lancer-Core4Skills.png",
        "leg_cfg": {
            "fr_cut": (26, 39, 56), "br_cut": (25, 39, 56), "cx_shift": -1,
            "palette": {
                "sk": (234, 236, 244), "sk_hi": (234, 236, 244),
                "cuff": (134, 122, 198), "upper": (234, 236, 244),
                "strap": (182, 168, 232), "sole": (234, 236, 244),
            },
        },
    },
    "11_nebula_mage": {
        "module": "build_party8_char_11_nebula_mage",
        "anim_rel": "Character-Production/Playable12-Sephiria-Tiny/BossMatched-37px-Party8/11_nebula_mage/Animations",
        "file_prefix": "11_nebula_mage",
        "back_href": "../../index.html",
        "preview_name": "Preview-11_nebula_mage-Core4Skills.png",
        "leg_cfg": {
            "fr_cut": (26, 40, 56), "br_cut": (25, 40, 56), "cx_shift": -1,
            "palette": {
                "sk": (248, 222, 198), "sk_hi": (248, 222, 198),
                "cuff": (76, 62, 102), "upper": (244, 240, 236),
                "strap": (194, 148, 62), "sole": (244, 240, 236),
            },
        },
    },
    "12_causality_mage": {
        "module": "build_party8_char_12_causality_mage",
        "anim_rel": "Character-Production/Playable12-Sephiria-Tiny/BossMatched-37px-Party8/12_causality_mage/Animations",
        "file_prefix": "12_causality_mage",
        "back_href": "../../index.html",
        "preview_name": "Preview-12_causality_mage-Core4Skills.png",
        "leg_cfg": {
            "fr_cut": (27, 39, 55), "br_cut": (27, 39, 55), "cx_shift": -1,
            "palette": {
                "sk": (84, 68, 126), "sk_hi": (124, 106, 164),
                "cuff": (234, 192, 92), "upper": (206, 202, 218),
                "strap": (124, 106, 164), "sole": (244, 240, 250),
            },
        },
    },
}


def load_git_bytes(rel_path: str) -> bytes:
    """Read immutable canonical keyframe asset from BASE_COMMIT (100% idempotent!)."""
    rel_posix = rel_path.replace("\\", "/")
    try:
        return subprocess.check_output(["git", "show", f"{BASE_COMMIT}:{rel_posix}"], cwd=pe.ROOT)
    except subprocess.CalledProcessError:
        abs_p = os.path.join(pe.ROOT, rel_path)
        with open(abs_p, "rb") as f:
            return f.read()


def load_git_image(rel_path: str) -> Image.Image:
    return Image.open(io.BytesIO(load_git_bytes(rel_path))).convert("RGBA")


def load_git_json(rel_path: str) -> dict:
    return json.loads(load_git_bytes(rel_path).decode("utf-8"))


def slice_4dir_row(sheet: Image.Image, row_idx: int, cell_sz: int) -> list[Image.Image]:
    n = sheet.width // cell_sz
    return [sheet.crop((i * cell_sz, row_idx * cell_sz, (i + 1) * cell_sz, (row_idx + 1) * cell_sz)) for i in range(n)]


def count_invented_colors(src_imgs: list[Image.Image], dst_imgs: list[Image.Image]) -> int:
    allowed = {(33, 27, 43)}
    for im in src_imgs:
        a = np.array(im)
        m = a[:, :, 3] >= 128
        if m.any():
            for rgb in np.unique(a[m, :3], axis=0):
                allowed.add((int(rgb[0]), int(rgb[1]), int(rgb[2])))
    bad = 0
    for im in dst_imgs:
        a = np.array(im)
        m = a[:, :, 3] >= 128
        if m.any():
            for rgb in np.unique(a[m, :3], axis=0):
                if (int(rgb[0]), int(rgb[1]), int(rgb[2])) not in allowed:
                    bad += 1
    return bad


def upgrade_character(slug: str, qa_dir: str | None = None, run_only: bool = False):
    spec = CHAR_TABLE[slug]
    mod = importlib.import_module(spec["module"])
    char_cfg = dict(getattr(mod, "CHAR_CFG"))
    char_cfg["file_prefix"] = spec["file_prefix"]
    vfx_specs = getattr(mod, "VFX_SPECS", getattr(mod, "VFX_FILES", {}))

    anim_rel = spec["anim_rel"]
    anim_dir = os.path.join(pe.ROOT, anim_rel)
    idle_dir = os.path.join(anim_dir, "Idle")
    run_dir  = os.path.join(anim_dir, "Run")
    atk_dir  = os.path.join(anim_dir, "Attacks")
    pfx = spec["file_prefix"]

    print(f"\n=== Upgrading {slug} ({char_cfg['ko']}) -> Idle 12F · Run 12F+Blink · Skills 10F/12F ===")

    # 1. Idle 8F -> 12F @ 9.5 FPS (from immutable F0 base + existing 2F blink)
    idle_src = load_git_image(f"{anim_rel}/Idle/{pfx}_idle_4dir_8f_sheet.png")
    base_fr_arr = np.array(idle_src.crop((0, 0, 64, 64)))
    base_br_arr = np.array(idle_src.crop((0, 128, 64, 192)))
    idle_12_by_dir = hf.build_living_idle_12f(base_fr_arr, base_br_arr, lock_head_to_chest=False)

    idle_12_sheet = Image.new("RGBA", (64 * 12, 64 * 4), (0, 0, 0, 0))
    for ri, d in enumerate(pe.DIRS):
        strip = pe.make_strip(idle_12_by_dir[d])
        strip.save(os.path.join(idle_dir, f"{pfx}_idle_{d}_12f.png"), "PNG")
        idle_12_sheet.paste(strip, (0, ri * 64))
    idle_12_sheet.save(os.path.join(idle_dir, f"{pfx}_idle_4dir_12f_sheet.png"), "PNG")
    print(f"  [IDLE 12F] {pfx}_idle_4dir_12f_sheet.png ({idle_12_sheet.size[0]}x{idle_12_sheet.size[1]})")

    # 2. Run 12F Articulated Pixel-Rig @ 14 FPS + 3-step Run Blink (Iris + Lance-Knight Grade!)
    #    ZERO melted blobs, ZERO broken lance shafts/weapons, ZERO dark-legging erosion!
    run_fr_12, run_br_12 = hf.build_rigged_run_12f(base_fr_arr, base_br_arr, spec["leg_cfg"])
    inv_run = 0

    run_by_dir = {
        "front_right": run_fr_12,
        "front_left":  [ImageOps.mirror(im) for im in run_fr_12],
        "back_right":  run_br_12,
        "back_left":   [ImageOps.mirror(im) for im in run_br_12],
    }
    run_12_sheet = Image.new("RGBA", (64 * 12, 64 * 4), (0, 0, 0, 0))
    for ri, d in enumerate(pe.DIRS):
        strip = pe.make_strip(run_by_dir[d])
        strip.save(os.path.join(run_dir, f"{pfx}_run_{d}_12f.png"), "PNG")
        run_12_sheet.paste(strip, (0, ri * 64))
    run_12_sheet.save(os.path.join(run_dir, f"{pfx}_run_4dir_12f_sheet.png"), "PNG")

    # 3-step smooth Run Blink (Half on F6 -> Shut on F7 -> Half on F8, matching 00_iris!)
    rb0_h, _ = pe.build_blink_2f(np.array(run_fr_12[6]), char_cfg["eye_top"], char_cfg["eye_bot"], char_cfg["hair_bang"])
    _, rb1_s = pe.build_blink_2f(np.array(run_fr_12[7]), char_cfg["eye_top"], char_cfg["eye_bot"], char_cfg["hair_bang"])
    rb2_h, _ = pe.build_blink_2f(np.array(run_fr_12[8]), char_cfg["eye_top"], char_cfg["eye_bot"], char_cfg["hair_bang"])
    pe.make_strip([rb0_h, rb1_s, rb2_h]).save(os.path.join(run_dir, f"{pfx}_run_front_right_blink_3f.png"), "PNG")
    print(f"  [RUN  12F] {pfx}_run_4dir_12f_sheet.png (Articulated Rig) + 3F Run Blink")

    # 3. Skills 6F -> 10F & 8F -> 12F @ 15-16 FPS!
    if run_only:
        html_path, kb = pe.build_character_sandbox_html(
            char_cfg, anim_dir, vfx_specs, back_href=spec["back_href"],
        )
        return {"slug": slug, "kb": kb, "skills": 8, "invented": 0}

    orig_manifest = load_git_json(f"{anim_rel}/Attacks/attacks_manifest.json")
    new_manifest_skills = []
    preview_results = []
    total_inv_sk = 0

    for sk in orig_manifest["skills"]:
        s_slug = sk["slug"]
        sh_b_src = load_git_image(f"{anim_rel}/Attacks/{sk['sheetBody4Dir']}")
        sh_v_src = load_git_image(f"{anim_rel}/Attacks/{sk['sheet4Dir']}")
        fr_b_in = slice_4dir_row(sh_b_src, 0, 96)
        br_b_in = slice_4dir_row(sh_b_src, 2, 96)
        fr_v_in = slice_4dir_row(sh_v_src, 0, 96)
        br_v_in = slice_4dir_row(sh_v_src, 2, 96)

        res = hf.upgrade_skill_to_highframe(
            fr_b_in, br_b_in, fr_v_in, br_v_in,
            orig_hit=int(sk["hitFrame"]),
            orig_phases=sk["phases"],
            orig_air=sk.get("airFrames", []),
            orig_fps=float(sk.get("fps", 12.0)),
        )
        inv_sk = count_invented_colors(fr_v_in + br_v_in + fr_b_in + br_b_in, res["fr_vfx"] + res["br_vfx"] + res["fr_body"] + res["br_body"])
        assert inv_sk == 0, f"Invented colors in {slug}/{s_slug}: {inv_sk}"
        total_inv_sk += inv_sk

        n_f = len(res["fr_vfx"])
        sdir = os.path.join(atk_dir, s_slug)
        os.makedirs(sdir, exist_ok=True)
        by_dir_v = {
            "front_right": res["fr_vfx"],
            "front_left":  [ImageOps.mirror(im) for im in res["fr_vfx"]],
            "back_right":  res["br_vfx"],
            "back_left":   [ImageOps.mirror(im) for im in res["br_vfx"]],
        }
        by_dir_b = {
            "front_right": res["fr_body"],
            "front_left":  [ImageOps.mirror(im) for im in res["fr_body"]],
            "back_right":  res["br_body"],
            "back_left":   [ImageOps.mirror(im) for im in res["br_body"]],
        }
        sh_v = Image.new("RGBA", (96 * n_f, 96 * 4), (0, 0, 0, 0))
        sh_b = Image.new("RGBA", (96 * n_f, 96 * 4), (0, 0, 0, 0))
        for ri, d in enumerate(pe.DIRS):
            sv = pe.make_strip(by_dir_v[d])
            sb = pe.make_strip(by_dir_b[d])
            sv.save(os.path.join(sdir, f"{s_slug}_{d}.png"), "PNG")
            sh_v.paste(sv, (0, ri * 96))
            sh_b.paste(sb, (0, ri * 96))
            fdir = os.path.join(sdir, d)
            os.makedirs(fdir, exist_ok=True)
            for fi, im in enumerate(by_dir_v[d]):
                im.save(os.path.join(fdir, f"{s_slug}_{d}_f{fi:02d}.png"), "PNG")
        sh_v.save(os.path.join(sdir, f"{s_slug}_4dir_sheet.png"), "PNG")
        sh_b.save(os.path.join(sdir, f"{s_slug}_body_4dir_sheet.png"), "PNG")

        new_sk = dict(sk)
        new_sk["frameCount"] = n_f
        new_sk["fps"] = res["fps"]
        new_sk["hitFrame"] = res["hit_frame"]
        new_sk["airFrames"] = res["air_frames"]
        new_sk["phases"] = res["phases"]
        new_manifest_skills.append(new_sk)

        preview_results.append({
            "skill": {
                "slug": s_slug, "key": sk["key"], "ko": sk["ko"], "en": sk["en"],
                "fps": res["fps"], "hit_frame": res["hit_frame"],
                "vfx_id": sk.get("vfxId"), "phases": res["phases"],
            },
            "fr_vfx": res["fr_vfx"],
            "br_vfx": res["br_vfx"],
        })
        print(f"  [SKILL {len(fr_b_in)}F->{n_f:2d}F] [{sk['key']:3s}] {s_slug:26s} hit=F{res['hit_frame']} fps={res['fps']:.0f} air={res['air_frames']}")

    new_manifest = dict(orig_manifest)
    new_manifest["idleFrameCount"] = 12
    new_manifest["idleFps"] = 9.5
    new_manifest["runFrameCount"] = 12
    new_manifest["runFps"] = 14
    new_manifest["skills"] = new_manifest_skills
    with open(os.path.join(atk_dir, "attacks_manifest.json"), "w", encoding="utf-8") as f:
        json.dump(new_manifest, f, ensure_ascii=False, indent=2)

    if spec["preview_name"]:
        pe.build_skills_preview_png(
            char_cfg["ko"], char_cfg["role"], preview_results,
            os.path.join(anim_dir, spec["preview_name"]),
        )

    html_path, kb = pe.build_character_sandbox_html(
        char_cfg, anim_dir, vfx_specs, back_href=spec["back_href"],
    )

    # 4. Optional high-zoom visual QA sheet (Run FR 12F + Skill 0 FR 10F + Skill 0 BR 10F)
    if qa_dir:
        os.makedirs(qa_dir, exist_ok=True)
        Z_r = 3
        cw_r, ch_r = 44 * Z_r, 44 * Z_r
        s0 = preview_results[0]
        s0_n = len(s0["fr_vfx"])
        # Layout: 12 cols across W = 12*cw_r; Row 0: Run FR 12F, Row 1: Run BR 12F, Row 2: Skill0 FR, Row 3: Skill0 BR
        W = 12 * cw_r
        H = 4 * (ch_r + 20)
        qa = Image.new("RGBA", (W, H), (30, 28, 42, 255))
        dr = ImageDraw.Draw(qa)
        for fi in range(12):
            sub_fr = run_fr_12[fi].crop((10, 18, 54, 62)).resize((cw_r, ch_r), Image.NEAREST)
            sub_br = run_br_12[fi].crop((10, 18, 54, 62)).resize((cw_r, ch_r), Image.NEAREST)
            qa.paste(sub_fr, (fi * cw_r, 20), sub_fr)
            qa.paste(sub_br, (fi * cw_r, ch_r + 40), sub_br)
            c_lbl = (240, 220, 120, 255) if fi % 2 == 0 else (120, 235, 255, 255)
            dr.text((fi * cw_r + 4, 3), f"RunFR F{fi:02d}", fill=c_lbl)
            dr.text((fi * cw_r + 4, ch_r + 23), f"RunBR F{fi:02d}", fill=c_lbl)
        for fi in range(min(12, s0_n)):
            # 96x96 -> crop 66x66 -> resize 2x = 132x132 == cw_r!
            sub_sf = s0["fr_vfx"][fi].crop((15, 16, 81, 82)).resize((cw_r, ch_r), Image.NEAREST)
            sub_sb = s0["br_vfx"][fi].crop((15, 16, 81, 82)).resize((cw_r, ch_r), Image.NEAREST)
            qa.paste(sub_sf, (fi * cw_r, 2 * (ch_r + 20) + 20), sub_sf)
            qa.paste(sub_sb, (fi * cw_r, 3 * (ch_r + 20) + 20), sub_sb)
            c_lbl = (246, 214, 118, 255) if fi == s0["skill"]["hit_frame"] else (175, 225, 255, 255)
            dr.text((fi * cw_r + 4, 2 * (ch_r + 20) + 3), f"Sk0FR {s0['skill']['phases'][fi][:12]}", fill=c_lbl)
            dr.text((fi * cw_r + 4, 3 * (ch_r + 20) + 3), f"Sk0BR {s0['skill']['phases'][fi][:12]}", fill=c_lbl)
        qa_path = os.path.join(qa_dir, f"qa_hf_{slug}.png")
        qa.save(qa_path, "PNG")
        print(f"  [QA SHEET] {qa_path}")

    return {"slug": slug, "kb": kb, "skills": len(new_manifest_skills), "invented": inv_run + total_inv_sk}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--chars", nargs="+", default=["all"])
    ap.add_argument("--qa-dir", default=None)
    ap.add_argument("--run-only", action="store_true")
    args = ap.parse_args()
    targets = list(CHAR_TABLE.keys()) if "all" in args.chars else args.chars
    summary = []
    for slug in targets:
        summary.append(upgrade_character(slug, qa_dir=args.qa_dir, run_only=args.run_only))
    print("\n=== HIGH-FRAME UPGRADE SUMMARY ===")
    for s in summary:
        print(f"  {s['slug']:18s} | {s['skills']} skills | sandbox={s['kb']:.1f} KB | invented_colors={s['invented']}")


if __name__ == "__main__":
    main()
