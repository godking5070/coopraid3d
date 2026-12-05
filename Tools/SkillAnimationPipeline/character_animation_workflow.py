"""Astella 2D Character Body Sprite Animation Pipeline (run_workflow).

Reference-locked production & review loop for 2D character body animations
(e.g., HD-2D pixel art sprites anchored to a confirmed character concept PNG):
  1. Creator AI (`type_name="self"`): studies the confirmed reference image
     (`reference_image`) and produces an 8-frame RGBA character sprite sheet
     with strict silhouette, costume, weapon, palette, and pixel-grid consistency.
  2. Automated Technical QC (`sprite_sheet_tools.py inspect`): checks dimensions,
     RGBA alpha transparency, non-empty frames, border clipping, manifest.
  3. Character Asset Reviewer AI (`type_name="research"`, read-only): compares
     every frame side-by-side against `reference_image` for character identity
     fidelity, pixel-art crispness, zero anatomy/weapon corruption, and alpha cleanliness.
  4. Automated Motion Diagnostics (`sprite_sheet_tools.py motion-check`): generates
     `motion_diagnostics.png` (filmstrip + onion-skin + pivot path + diff heatmap +
     energy arc), `preview.mp4`, and `motion_report.json`.
  5. Animation Reviewer AI (`type_name="research"`, read-only, Apply Gatekeeper):
     inspects `preview.mp4` / `preview.gif` + `motion_diagnostics.png` + `motion_report.json`
     for true animated motion quality (weight, foot anchoring, smooth loop/arc,
     zero AI morphing/flicker) and controls SHA-256 `animation_approval.json`.
  6. Generates a GitHub-ready `README.md` with relative GIF & diagnostic previews.
"""

import json
import math
import os
import shutil
import subprocess
import sys
from datetime import datetime
from pathlib import Path


CREATOR_SCHEMA = {
    "type": "object",
    "properties": {
        "status": {"type": "string", "enum": ["produced", "failed"]},
        "sheet_path": {"type": "string"},
        "contact_sheet_path": {"type": "string"},
        "manifest_path": {"type": "string"},
        "generation_method": {"type": "string"},
        "changes_made": {"type": "string"},
        "notes": {"type": "string"},
    },
    "required": [
        "status",
        "sheet_path",
        "contact_sheet_path",
        "manifest_path",
        "generation_method",
        "changes_made",
    ],
}

CHAR_ASSET_REVIEW_SCHEMA = {
    "type": "object",
    "properties": {
        "approved": {"type": "boolean"},
        "overall_score": {"type": "number"},
        "scores": {
            "type": "object",
            "properties": {
                "reference_identity_consistency": {"type": "number"},
                "pixel_art_crispness": {"type": "number"},
                "anatomy_and_gear_accuracy": {"type": "number"},
                "technical_alpha_and_grid": {"type": "number"},
                "pose_clarity_and_silhouette": {"type": "number"},
            },
            "required": [
                "reference_identity_consistency",
                "pixel_art_crispness",
                "anatomy_and_gear_accuracy",
                "technical_alpha_and_grid",
                "pose_clarity_and_silhouette",
            ],
        },
        "blocking_issues": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "category": {"type": "string"},
                    "frame_indices": {"type": "array", "items": {"type": "integer"}},
                    "issue": {"type": "string"},
                    "fix_instruction": {"type": "string"},
                },
                "required": ["category", "frame_indices", "issue", "fix_instruction"],
            },
        },
        "summary": {"type": "string"},
    },
    "required": ["approved", "overall_score", "scores", "blocking_issues", "summary"],
}

ANIMATION_REVIEW_SCHEMA = {
    "type": "object",
    "properties": {
        "approved": {"type": "boolean"},
        "overall_score": {"type": "number"},
        "motion_scores": {
            "type": "object",
            "properties": {
                "motion_smoothness": {"type": "number"},
                "character_weight_and_rhythm": {"type": "number"},
                "foot_and_pivot_stability": {"type": "number"},
                "loop_or_action_completion": {"type": "number"},
                "no_morphing_or_flicker": {"type": "number"},
            },
            "required": [
                "motion_smoothness",
                "character_weight_and_rhythm",
                "foot_and_pivot_stability",
                "loop_or_action_completion",
                "no_morphing_or_flicker",
            ],
        },
        "blocking_issues": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "category": {"type": "string"},
                    "frame_indices": {"type": "array", "items": {"type": "integer"}},
                    "issue": {"type": "string"},
                    "fix_instruction": {"type": "string"},
                },
                "required": ["category", "frame_indices", "issue", "fix_instruction"],
            },
        },
        "timing_feedback": {"type": "string"},
        "summary": {"type": "string"},
    },
    "required": [
        "approved",
        "overall_score",
        "motion_scores",
        "blocking_issues",
        "timing_feedback",
        "summary",
    ],
}


def resolve_tool_python() -> str:
    candidates = []
    for name in ("python", "python3"):
        found = shutil.which(name)
        if found and found not in candidates:
            candidates.append(found)
    if sys.executable not in candidates:
        candidates.append(sys.executable)
    for exe in candidates:
        try:
            probe = subprocess.run(
                [exe, "-c", "import PIL, numpy"],
                capture_output=True, text=True, timeout=10,
            )
            if probe.returncode == 0:
                return exe
        except Exception:
            continue
    return sys.executable


TOOL_PYTHON = resolve_tool_python()
TOOL_ENV = {**os.environ, "PYTHONUTF8": "1"}


def run_qc(tool_path: Path, out_dir: Path, frame_size: int, frames: int, columns: int) -> dict:
    proc = subprocess.run(
        [
            TOOL_PYTHON, str(tool_path), "inspect",
            "--out-dir", str(out_dir),
            "--frame-size", str(frame_size),
            "--frames", str(frames),
            "--columns", str(columns),
        ],
        capture_output=True, text=True, encoding="utf-8", errors="replace", env=TOOL_ENV,
    )
    rp = out_dir / "qc_report.json"
    if proc.returncode in (0, 2) and rp.exists():
        return json.loads(rp.read_text(encoding="utf-8"))
    return {"passed": False, "errors": [proc.stderr.strip() or proc.stdout.strip()], "warnings": []}


def run_motion(tool_path: Path, out_dir: Path, fps: int) -> dict:
    proc = subprocess.run(
        [
            TOOL_PYTHON, str(tool_path), "motion-check",
            "--out-dir", str(out_dir),
            "--fps", str(fps),
        ],
        capture_output=True, text=True, encoding="utf-8", errors="replace", env=TOOL_ENV,
    )
    rp = out_dir / "motion_report.json"
    if proc.returncode in (0, 2) and rp.exists():
        return json.loads(rp.read_text(encoding="utf-8"))
    return {"passed": False, "errors": [proc.stderr.strip() or proc.stdout.strip()], "warnings": []}


def seal_approval(tool_path: Path, out_dir: Path, approved: bool, score: float, summary: str) -> dict:
    proc = subprocess.run(
        [
            TOOL_PYTHON, str(tool_path), "seal-approval",
            "--out-dir", str(out_dir),
            "--approved", "true" if approved else "false",
            "--score", str(score),
            "--reviewer-role", "Animation Reviewer AI (Character Motion)",
            "--summary", summary,
        ],
        capture_output=True, text=True, encoding="utf-8", errors="replace", env=TOOL_ENV,
    )
    ap = out_dir / "animation_approval.json"
    if proc.returncode in (0, 2) and ap.exists():
        return json.loads(ap.read_text(encoding="utf-8"))
    return {"approved": False, "error": proc.stderr.strip() or proc.stdout.strip()}


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------
workspace_root = Path(WORKSPACES[0]) if WORKSPACES else Path.cwd()
tool_path = workspace_root / "Tools" / "SkillAnimationPipeline" / "sprite_sheet_tools.py"

job_slug = str(args.get("job_slug", "aegis-paladin")).strip().lower()
job_name = str(args.get("job_name", "이지스 팔라딘")).strip()
reference_image = Path(str(args.get("reference_image", "")).strip())
if not reference_image.is_absolute():
    reference_image = workspace_root / reference_image
if not reference_image.exists():
    raise FileNotFoundError(f"Reference image not found: {reference_image}")

motions = list(args.get("motions", []))
if not motions:
    raise ValueError("Missing 'motions' list in args.")

style_prompt = str(args.get("style_prompt", "")).strip()
character_identity = str(args.get("character_identity", "")).strip()
pixel_art = bool(args.get("pixel_art", True))
logical_size = int(args.get("logical_size", 128))
frame_size = int(args.get("frame_size", 256))
frames = int(args.get("frames", 8))
columns = int(args.get("columns", 4))
rows = max(1, math.ceil(frames / float(columns)))
max_iterations = max(1, int(args.get("max_iterations", 3)))
min_score = float(args.get("min_score", 80))
min_animation_score = float(args.get("min_animation_score", 80))
parallel_motions = bool(args.get("parallel_motions", False))
model_creator = str(args.get("model_creator", "inherit"))
model_reviewer = str(args.get("model_reviewer", "inherit"))

output_root = Path(args.get("output_root", f"SkillAnimationOutput/{job_slug}/character-animations"))
if not output_root.is_absolute():
    output_root = workspace_root / output_root
output_root.mkdir(parents=True, exist_ok=True)

log(
    f"Starting Character Animation Pipeline | job={job_slug} ({job_name}) | "
    f"ref={reference_image.name} | motions={[m['motion_key'] for m in motions]} | "
    f"pixel_art={pixel_art} ({logical_size}->{frame_size}px, {frames}f)"
)

phase("Phase 1: Character Body Animation Create -> Asset Review -> Motion Review Loop")


async def produce_and_review_motion(motion: dict) -> dict:
    mkey = str(motion["motion_key"]).strip()
    mname = str(motion.get("motion_name", mkey)).strip()
    mfps = int(motion.get("fps", 10))
    loop_flag = bool(motion.get("loop", True))
    mdesc = str(motion.get("description", "")).strip()
    mdir = output_root / mkey
    mdir.mkdir(parents=True, exist_ok=True)

    pixel_flag = "--pixel-art" if pixel_art else ""

    creator_standing = f"""
You are the **2D Character Sprite Animation Creator AI** for *Astella*.
Your job is to create a production-grade {frames}-frame 2D character body animation for **{job_name}** (`{job_slug}`) that preserves 100% visual identity consistency with the confirmed canonical character reference `{reference_image}` across every frame.

CANONICAL CHARACTER IDENTITY (STRICT — DO NOT DRIFT):
{character_identity or "Follow the exact appearance, face, hair, outfit, weapon, shield/accessories, and color palette in the reference image."}

MANDATORY FIRST STEP:
- Call `read_file` on `{reference_image}` to study every detail of the character's face, hair, accessories, armor/costume, emblems, weapon, shield, palette, and pixel-art density.

QUALITY & CONSISTENCY APPROACH (CRITICAL FOR HD-2D PIXEL ART):
- Work on a true `{logical_size}x{logical_size}` logical pixel grid (upscaled exactly `{frame_size // logical_size}x` via `Image.Resampling.NEAREST` to `{frame_size}x{frame_size}` RGBA).
- STRONGLY PREFER decomposing/rigging or pixel-layer animating directly from the confirmed `{logical_size}x{logical_size}` RGBA pixel master (if provided) + cleanly hand-authored pixel-art weapon/limb/hair/cape/VFX layers in Python (PIL + numpy), so the character's face, hair, ribbon, emblems, armor, and shield NEVER melt, morph, or change into a different character!
- Keep every pixel razor-sharp on the `{logical_size}x{logical_size}` grid (zero blurry anti-aliasing, zero sub-pixel smearing, clean dark pixel outline).
- Anchor feet cleanly on a consistent ground baseline (y ≈ 86-90% of frame height) with believable weight shift, secondary hair/skirt/coat-tail motion, and zero erratic bounding-box popping.
- Background MUST be 100% transparent RGBA (`alpha = 0`).

HARD TECHNICAL OUTPUTS (ALL INSIDE `{mdir}`):
1. Save individual frames `{mdir / 'frames' / 'frame_00.png'}` .. `frame_{frames - 1:02d}.png` (RGBA {frame_size}x{frame_size}).
2. Run: `python "{tool_path}" pack --out-dir "{mdir}" --frame-size {frame_size} --columns {columns} --fps {mfps} {pixel_flag}`
3. Write `{mdir / 'manifest.json'}` with keys: `job_id`, `job_slug`, `skill_key` (set to `{mkey}`), `skill_name` (set to `{mname}`), `motion_key`, `reference_image`, `pixel_art`, `logical_size`, `frame_size`, `frame_count`, `columns`, `rows`, `fps`, `loop`, `pivot` ([0.5, 0.88]), `description`.
4. Run `python "{tool_path}" inspect --out-dir "{mdir}" --frame-size {frame_size} --frames {frames} --columns {columns}` and `python "{tool_path}" motion-check --out-dir "{mdir}" --fps {mfps}`.
5. Visually inspect `{mdir / 'contact_sheet.png'}` AND `{mdir / 'motion_diagnostics.png'}` via `read_file` before calling `finish`.
6. NEVER modify `.unity`, `.prefab`, `.meta`, or C# scripts.
"""

    asset_reviewer_standing = f"""
You are the **Independent 2D Character Asset Reviewer AI** for *Astella*.
READ-ONLY. NEVER edit files.
Compare the produced character animation directly against the confirmed canonical character design `{reference_image}`.

CANONICAL CHARACTER IDENTITY TO VERIFY (ZERO TOLERANCE FOR CHARACTER DRIFT):
{character_identity or "Verify strict visual match to the reference image."}

MANDATORY STEPS:
1. Call `read_file` on `{reference_image}`, `{mdir / 'contact_sheet.png'}`, `{mdir / 'sheet.png'}`, `{mdir / 'manifest.json'}`, and at least 3 individual frames (`frame_00.png`, mid frame, `frame_{frames - 1:02d}.png`).
2. Score 5 criteria (1-5) and compute `overall_score` (0-100):
   - `reference_identity_consistency`: Exact match to `{reference_image}` (face, hair, ribbon/accessories, outfit colors, emblems, weapon, shield, proportions — reject immediately if she turns into a different character or loses key details!).
   - `pixel_art_crispness`: Razor-sharp HD-2D pixel clusters on a clean pixel grid, crisp dark outline, zero blurry gradients or muddy anti-aliasing.
   - `anatomy_and_gear_accuracy`: Clear head/face/torso/arms/legs/boots, weapon & shield cleanly held in correct hands, no detached/extra limbs or warped gear.
   - `technical_alpha_and_grid`: Passes `qc_report.json`, 100% clean RGBA transparency (zero background box/halo), zero edge clipping.
   - `pose_clarity_and_silhouette`: Immediately readable heroic silhouette on a dark raid arena floor.
3. Set `approved = false` if `qc_report.passed == false`, OR any score <= 3, OR `overall_score < {min_score}`, OR any `blocking_issues` remain.
"""

    anim_reviewer_standing = f"""
You are the **Final Character Animation Motion Reviewer AI (Apply Gatekeeper)** for *Astella*.
READ-ONLY. An animation CANNOT be approved or applied unless YOU approve its real playback motion!

MANDATORY STEPS:
1. Call `read_file` on `{mdir / 'motion_diagnostics.png'}`, `{mdir / 'preview.mp4'}` (or `preview.gif`), `{mdir / 'motion_report.json'}`, and `{mdir / 'manifest.json'}`.
2. Evaluate 5 motion criteria (1-5) and compute `overall_score` (0-100):
   - `motion_smoothness`: Fluid motion across all {frames} frames, zero frozen/stuttering frames.
   - `character_weight_and_rhythm`: Believable character weight, breathing/stride/slash/guard rhythm, secondary hair, ribbon, skirt/coat-tail motion.
   - `foot_and_pivot_stability`: Feet stay properly grounded on the baseline without sliding/floating/jittering unpredictably.
   - `loop_or_action_completion`: If `loop={loop_flag}`, F{frames - 1:02d}->F00 loops seamlessly; if one-shot action, clear anticipation -> impact/peak -> recovery back to combat stance.
   - `no_morphing_or_flicker`: Face, hair, armor, shield, and sword remain solid and consistent across playback with zero pixel noise or shape-melting flicker.
3. Set `approved = false` if `motion_report.passed == false`, OR any score <= 3, OR `overall_score < {min_animation_score}`, OR any `blocking_issues` remain.
"""

    creator = agent(creator_standing, role=f"Char Creator · {mkey}", type_name="self", model=model_creator)
    asset_rev = agent(asset_reviewer_standing, role=f"Char Asset Reviewer · {mkey}", type_name="research", model=model_reviewer)
    anim_rev = agent(anim_reviewer_standing, role=f"Char Motion Reviewer · {mkey}", type_name="research", model=model_reviewer)

    history = []
    final_approved = False
    last_qc = None
    last_motion = None
    last_asset_rev = None
    last_anim_rev = None
    anim_turns = 0

    try:
        for iteration in range(1, max_iterations + 1):
            log(f"[{job_slug}/char/{mkey}] Iteration {iteration}/{max_iterations} — Creating...")
            if iteration == 1:
                cprompt = f"""
Create the {frames}-frame 2D HD-2D pixel-art character animation `{mkey}` ({mname}) for {job_name}.

Locked Reference Image: `{reference_image}`
Shared Style Direction: {style_prompt}
Motion Brief:
- Key: `{mkey}` ({mname})
- Loop: {loop_flag}
- Target FPS: {mfps} ({frames / float(mfps):.2f}s per cycle)
- Detailed Motion Spec: {mdesc}

Output folder: `{mdir}`
Grid: {frames} frames @ {frame_size}x{frame_size} ({logical_size}x{logical_size} logical pixel art upscaled {frame_size // logical_size}x with NEAREST), {columns}x{rows} sheet.
Read `{reference_image}` first, craft all {frames} frames cleanly, run `pack`/`inspect`/`motion-check`, visually inspect `contact_sheet.png` and `motion_diagnostics.png`, then call `finish`.
"""
            else:
                cprompt = f"""
Revision round {iteration}/{max_iterations} for character motion `{mkey}` ({mname}).
Fix EVERY issue reported below while preserving strict visual consistency with `{reference_image}`.

Automated QC Report:
{json.dumps(last_qc, ensure_ascii=False, indent=2)}

Character Asset Reviewer Feedback:
{json.dumps(last_asset_rev, ensure_ascii=False, indent=2)}

Automated Motion Report:
{json.dumps(last_motion, ensure_ascii=False, indent=2)}

Animation Motion Reviewer Feedback (Apply Gatekeeper):
{json.dumps(last_anim_rev, ensure_ascii=False, indent=2)}

Rebuild all outputs in `{mdir}`, re-run `pack`/`inspect`/`motion-check`, inspect `contact_sheet.png` and `motion_diagnostics.png`, and call `finish`.
"""

            creation = await creator(cprompt, CREATOR_SCHEMA)
            last_qc = run_qc(tool_path, mdir, frame_size, frames, columns)
            log(
                f"[{job_slug}/char/{mkey}] Iter {iteration} Auto-QC: "
                f"{'PASS' if last_qc.get('passed') else 'FAIL'} (err={len(last_qc.get('errors', []))})"
            )

            aprompt = f"""
Review iteration {iteration} of character animation `{mkey}` ({mname}) in `{mdir}` against reference `{reference_image}`.
Motion Spec: {mdesc}
Creator Report: {json.dumps(creation, ensure_ascii=False)}
QC Report: {json.dumps(last_qc, ensure_ascii=False)}
Call `read_file` on `{reference_image}`, `contact_sheet.png`, `sheet.png`, `manifest.json`, and 3 individual frames, then return verdict via `finish`.
"""
            last_asset_rev = await asset_rev(aprompt, CHAR_ASSET_REVIEW_SCHEMA)
            asset_ok = (
                bool(last_qc.get("passed"))
                and bool(last_asset_rev.get("approved"))
                and float(last_asset_rev.get("overall_score", 0)) >= min_score
                and len(last_asset_rev.get("blocking_issues", [])) == 0
            )
            log(
                f"[{job_slug}/char/{mkey}] Iter {iteration} Asset Review: "
                f"approved={asset_ok} | score={last_asset_rev.get('overall_score')} | blockers={len(last_asset_rev.get('blocking_issues', []))}"
            )

            last_motion = run_motion(tool_path, mdir, mfps)
            log(
                f"[{job_slug}/char/{mkey}] Iter {iteration} Motion-Check: "
                f"{'PASS' if last_motion.get('passed') else 'FAIL'} "
                f"(max_jump={last_motion.get('max_centroid_jump_px')}px, frozen={last_motion.get('frozen_pairs')}, flicker={last_motion.get('flicker_frames')})"
            )

            anim_ok = False
            if asset_ok:
                anim_turns += 1
                mprompt = f"""
Evaluate ACTUAL PLAYBACK MOTION (iteration {iteration}) for character animation `{mkey}` ({mname}, loop={loop_flag}, {mfps} FPS) in `{mdir}`.
Motion Spec: {mdesc}
Motion Report: {json.dumps(last_motion, ensure_ascii=False)}
Inspect `motion_diagnostics.png`, `preview.mp4` (or `preview.gif`), and `manifest.json` via `read_file`.
Remember: ONLY your approval unlocks the Apply Gate. Return verdict via `finish`.
"""
                last_anim_rev = await anim_rev(mprompt, ANIMATION_REVIEW_SCHEMA)
                anim_ok = (
                    bool(last_motion.get("passed"))
                    and bool(last_anim_rev.get("approved"))
                    and float(last_anim_rev.get("overall_score", 0)) >= min_animation_score
                    and len(last_anim_rev.get("blocking_issues", [])) == 0
                )
                log(
                    f"[{job_slug}/char/{mkey}] Iter {iteration} Motion Review (Apply Gate): "
                    f"approved={anim_ok} | score={last_anim_rev.get('overall_score')} | blockers={len(last_anim_rev.get('blocking_issues', []))}"
                )
            else:
                last_anim_rev = {
                    "approved": False,
                    "overall_score": 0,
                    "blocking_issues": [],
                    "timing_feedback": "Deferred until Character Asset Reviewer approves.",
                    "summary": "Deferred: Asset Reviewer did not approve yet.",
                }

            all_ok = asset_ok and anim_ok
            history.append({
                "iteration": iteration,
                "qc_passed": bool(last_qc.get("passed")),
                "asset_score": last_asset_rev.get("overall_score", 0),
                "asset_approved": asset_ok,
                "motion_passed": bool(last_motion.get("passed")),
                "animation_score": last_anim_rev.get("overall_score", 0),
                "animation_approved": anim_ok,
                "all_approved": all_ok,
            })
            if all_ok:
                final_approved = True
                break
    finally:
        del creator
        del asset_rev
        del anim_rev

    approval_record = seal_approval(
        tool_path,
        mdir,
        approved=final_approved,
        score=float((last_anim_rev or {}).get("overall_score", 0)),
        summary=str((last_anim_rev or {}).get("summary", "")),
    )

    return {
        "motion_key": mkey,
        "motion_name": mname,
        "fps": mfps,
        "loop": loop_flag,
        "status": "APPROVED" if final_approved else "NEEDS_HUMAN_REVIEW",
        "iterations_used": len(history),
        "asset_score": (last_asset_rev or {}).get("overall_score", 0),
        "animation_score": (last_anim_rev or {}).get("overall_score", 0),
        "approval_sealed": bool(approval_record.get("approved")),
        "output_dir": str(mdir),
        "summary": (last_anim_rev or last_asset_rev or {}).get("summary", ""),
        "history": history,
    }


if parallel_motions:
    results = await parallel(motions, produce_and_review_motion)
else:
    results = await pipeline(motions, produce_and_review_motion)

# ---------------------------------------------------------------------------
# Phase 2: Summary & GitHub-ready README.md with relative GIF previews
# ---------------------------------------------------------------------------
phase("Phase 2: Write Summary & GitHub Preview Gallery")

summary_payload = {
    "timestamp": datetime.now().isoformat(timespec="seconds"),
    "job_slug": job_slug,
    "job_name": job_name,
    "reference_image": str(reference_image),
    "pixel_art": pixel_art,
    "logical_size": logical_size,
    "frame_size": frame_size,
    "frames": frames,
    "approved_count": sum(1 for r in results if r["status"] == "APPROVED"),
    "total_count": len(results),
    "results": results,
}
(output_root / "pipeline_summary.json").write_text(
    json.dumps(summary_payload, ensure_ascii=False, indent=2), encoding="utf-8"
)

ref_rel = os.path.relpath(reference_image, output_root).replace("\\", "/")
md_lines = [
    f"# {job_name} (`{job_slug}`) 2D 캐릭터 애니메이션 미리보기 (안 D · HD-2D 픽셀아트)",
    "",
    f"> **{summary_payload['approved_count']} / {summary_payload['total_count']} 최종 승인 완료** (`Character Asset Reviewer AI` + `Animation Reviewer AI` + SHA-256 봉인)",
    "",
    "## 확정 기준 캐릭터 시안 (안 D)",
    f"![기준 시안]({ref_rel})",
    "",
    "## 캐릭터 모션 애니메이션 (GIF 자동 재생)",
    "",
    "| 모션 | 상태 | 반복 | 리소스 검토 | 동작 검토 | 애니메이션 (GIF) |",
    "|---|---|---:|---:|---:|---|",
]
for r in results:
    mk = r["motion_key"]
    md_lines.append(
        f"| **`{mk}` {r['motion_name']}**<br>{r['fps']} FPS · {'루프' if r['loop'] else '원샷'} | "
        f"**{r['status']}** | {r['iterations_used']} | **{r['asset_score']}** | **{r['animation_score']}** | "
        f"![{mk}](./{mk}/preview.gif) |"
    )

md_lines.extend(["", "---", "", "## 모션 진단표 (어니언스킨 · 피벗 경로 · 프레임 차분)"])
for r in results:
    mk = r["motion_key"]
    md_lines.extend([
        "",
        f"### `{mk}` {r['motion_name']}",
        f"![{mk} 모션 진단표](./{mk}/motion_diagnostics.png)",
    ])

readme_path = output_root / "README.md"
readme_path.write_text("\n".join(md_lines) + "\n", encoding="utf-8")

log(f"Character pipeline finished: {summary_payload['approved_count']}/{summary_payload['total_count']} approved")
print(json.dumps({
    "approved": summary_payload["approved_count"],
    "total": summary_payload["total_count"],
    "readme": str(readme_path),
    "summary_json": str(output_root / "pipeline_summary.json"),
}, ensure_ascii=False, indent=2))
