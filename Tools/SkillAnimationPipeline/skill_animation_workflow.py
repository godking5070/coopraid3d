"""Astella 2D Skill Animation Resource Production & Review Pipeline (run_workflow).

Orchestrates two specialized AIs per skill in an automated loop:
  1. Spec Extractor AI (read-only): reads C# skill data & behavior scripts to build
     a Ground-Truth Skill Spec.
  2. Creator AI (read/write + image-generator + Pillow CLI): produces 2D RGBA
     sprite sheet (`sheet.png`), individual frames (`frames/frame_XX.png`),
     `contact_sheet.png`, `preview.gif`, and `manifest.json`.
  3. Automated Technical QC (deterministic Python/Pillow): verifies file layout,
     dimensions, RGBA alpha transparency, non-empty frames, border clipping, and
     consecutive frame motion delta (`qc_report.json`).
  4. Reviewer AI (read-only multimodal): visually inspects `contact_sheet.png`,
     `sheet.png`, key individual frames, `manifest.json`, and `qc_report.json`
     against the Ground-Truth Skill Spec and user's art prompt.
  5. Revision loop repeats up to `max_iterations` until both Automated QC and
     Reviewer AI approve.

Expected `args` dict:
  {
    "job_slug": "berserker",                # Required: one of the 12 job slugs
    "skills": ["g1", "q", "r1"],            # Required: skill keys or spec dicts
    "art_prompt": "...",                    # Optional: user's shared art direction prompt
    "output_root": "SkillAnimationOutput",  # Optional: output root relative to workspace
    "frame_size": 256,                      # Optional: pixel width/height per frame
    "frames": 8,                            # Optional: total frames per animation
    "columns": 4,                           # Optional: sprite sheet column count
    "fps": 12,                              # Optional: playback FPS
    "max_iterations": 3,                    # Optional: max create->review rounds
    "min_score": 80,                        # Optional: minimum reviewer score (0-100)
    "parallel_skills": false,               # Optional: run skills in parallel or sequentially
    "model_creator": "inherit",             # Optional: model tier for Creator AI
    "model_reviewer": "inherit"             # Optional: model tier for Reviewer AI
  }
"""

import json
import math
import subprocess
import sys
from datetime import datetime
from pathlib import Path


JOB_SCRIPT_MAP = {
    "aegis-paladin": {
        "name": "이지스 팔라딘",
        "role": "Tank",
        "data_files": [
            "Assets/Scripts/AegisPaladinData.cs",
            "Assets/Scripts/AegisRouteData.cs",
            "Assets/Scripts/DashMotion.cs",
        ],
        "behavior_files": [
            "Assets/Scripts/AegisPaladin.cs",
            "Assets/Scripts/AegisExtensions.cs",
        ],
    },
    "berserker": {
        "name": "버서커",
        "role": "Tank",
        "data_files": [
            "Assets/Scripts/NineKeyTankData.cs",
            "Assets/Scripts/CharacterRosterData.cs",
            "Assets/Scripts/DashMotion.cs",
        ],
        "behavior_files": [
            "Assets/Scripts/NineKeyTankKit.cs",
            "Assets/Scripts/NineKeyTankState.cs",
        ],
    },
    "dragon-breaker": {
        "name": "드래곤 브레이커",
        "role": "Tank",
        "data_files": [
            "Assets/Scripts/NineKeyTankData.cs",
            "Assets/Scripts/CharacterRosterData.cs",
            "Assets/Scripts/DashMotion.cs",
        ],
        "behavior_files": [
            "Assets/Scripts/NineKeyTankKit.cs",
            "Assets/Scripts/NineKeyTankState.cs",
        ],
    },
    "sylvan-oracle": {
        "name": "실반 오라클",
        "role": "Healer",
        "data_files": [
            "Assets/Scripts/NineKeyHealerData.cs",
            "Assets/Scripts/CharacterRosterData.cs",
            "Assets/Scripts/DashMotion.cs",
        ],
        "behavior_files": [
            "Assets/Scripts/NineKeyHealerKit.cs",
            "Assets/Scripts/NineKeyHealerRoutes.cs",
            "Assets/Scripts/NineKeyHealerSupport.cs",
            "Assets/Scripts/NineKeyHealerPresentation.cs",
        ],
    },
    "seraphic-bard": {
        "name": "세라픽 바드",
        "role": "Healer",
        "data_files": [
            "Assets/Scripts/NineKeyHealerData.cs",
            "Assets/Scripts/CharacterRosterData.cs",
            "Assets/Scripts/DashMotion.cs",
        ],
        "behavior_files": [
            "Assets/Scripts/NineKeyHealerKit.cs",
            "Assets/Scripts/NineKeyHealerRoutes.cs",
            "Assets/Scripts/NineKeyHealerLayers.cs",
            "Assets/Scripts/NineKeyHealerSupport.cs",
        ],
    },
    "blood-apothecary": {
        "name": "블러드 아포테카리",
        "role": "Healer",
        "data_files": [
            "Assets/Scripts/NineKeyHealerData.cs",
            "Assets/Scripts/CharacterRosterData.cs",
            "Assets/Scripts/DashMotion.cs",
        ],
        "behavior_files": [
            "Assets/Scripts/NineKeyHealerKit.cs",
            "Assets/Scripts/NineKeyHealerRoutes.cs",
            "Assets/Scripts/NineKeyHealerSupport.cs",
            "Assets/Scripts/NineKeyHealerResources.cs",
        ],
    },
    "nightblade": {
        "name": "나이트블레이드",
        "role": "Damage",
        "data_files": [
            "Assets/Scripts/NineKeyDamageData.cs",
            "Assets/Scripts/CharacterRosterData.cs",
            "Assets/Scripts/DashMotion.cs",
        ],
        "behavior_files": [
            "Assets/Scripts/NineKeyDamageKit.cs",
            "Assets/Scripts/NineKeyDamageRoutes.cs",
            "Assets/Scripts/DamageTacticalState.cs",
        ],
    },
    "tempest-lancer": {
        "name": "템페스트 랜서",
        "role": "Damage",
        "data_files": [
            "Assets/Scripts/NineKeyDamageData.cs",
            "Assets/Scripts/CharacterRosterData.cs",
            "Assets/Scripts/DashMotion.cs",
        ],
        "behavior_files": [
            "Assets/Scripts/NineKeyDamageKit.cs",
            "Assets/Scripts/NineKeyDamageRoutes.cs",
            "Assets/Scripts/NineKeyDamageTick.cs",
            "Assets/Scripts/DamageFieldState.cs",
        ],
    },
    "gunslinger": {
        "name": "건슬링어",
        "role": "Damage",
        "data_files": [
            "Assets/Scripts/NineKeyDamageData.cs",
            "Assets/Scripts/CharacterRosterData.cs",
            "Assets/Scripts/DashMotion.cs",
        ],
        "behavior_files": [
            "Assets/Scripts/NineKeyDamageKit.cs",
            "Assets/Scripts/NineKeyDamageRoutes.cs",
            "Assets/Scripts/DamagePreparationState.cs",
            "Assets/Scripts/DamageTacticalState.cs",
        ],
    },
    "spirit-ranger": {
        "name": "스피릿 레인저",
        "role": "Damage",
        "data_files": [
            "Assets/Scripts/NineKeyDamageData.cs",
            "Assets/Scripts/CharacterRosterData.cs",
            "Assets/Scripts/DashMotion.cs",
        ],
        "behavior_files": [
            "Assets/Scripts/NineKeyDamageKit.cs",
            "Assets/Scripts/NineKeyDamageRoutes.cs",
            "Assets/Scripts/NineKeyDamageTick.cs",
            "Assets/Scripts/DamageArrowState.cs",
            "Assets/Scripts/DamageWindowState.cs",
        ],
    },
    "astromancer": {
        "name": "아스트로맨서",
        "role": "Damage",
        "data_files": [
            "Assets/Scripts/NineKeyDamageData.cs",
            "Assets/Scripts/CharacterRosterData.cs",
            "Assets/Scripts/DashMotion.cs",
        ],
        "behavior_files": [
            "Assets/Scripts/NineKeyDamageKit.cs",
            "Assets/Scripts/NineKeyDamageRoutes.cs",
            "Assets/Scripts/NineKeyDamageTick.cs",
            "Assets/Scripts/DamagePreparationState.cs",
            "Assets/Scripts/DamageFieldState.cs",
            "Assets/Scripts/DamageWindowState.cs",
        ],
    },
    "mirror-phantom": {
        "name": "미러 팬텀",
        "role": "Damage",
        "data_files": [
            "Assets/Scripts/NineKeyDamageData.cs",
            "Assets/Scripts/CharacterRosterData.cs",
            "Assets/Scripts/DashMotion.cs",
        ],
        "behavior_files": [
            "Assets/Scripts/NineKeyDamageKit.cs",
            "Assets/Scripts/NineKeyDamageRoutes.cs",
            "Assets/Scripts/NineKeyDamageInput.cs",
            "Assets/Scripts/DamageMirrorState.cs",
            "Assets/Scripts/DamagePrismState.cs",
        ],
    },
}

SPEC_SCHEMA = {
    "type": "object",
    "properties": {
        "job_id": {"type": "string"},
        "job_name": {"type": "string"},
        "theme_palette": {"type": "string"},
        "weapon": {"type": "string"},
        "skills": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "skill_key": {"type": "string"},
                    "skill_id": {"type": "string"},
                    "skill_name": {"type": "string"},
                    "slot_label": {"type": "string"},
                    "gameplay_behavior": {"type": "string"},
                    "shape_and_range": {"type": "string"},
                    "timing_and_hits": {"type": "string"},
                    "visual_palette": {"type": "string"},
                    "animation_arc": {
                        "type": "array",
                        "items": {"type": "string"},
                    },
                    "must_have_cues": {
                        "type": "array",
                        "items": {"type": "string"},
                    },
                },
                "required": [
                    "skill_key",
                    "skill_id",
                    "skill_name",
                    "slot_label",
                    "gameplay_behavior",
                    "shape_and_range",
                    "timing_and_hits",
                    "visual_palette",
                    "animation_arc",
                    "must_have_cues",
                ],
            },
        },
    },
    "required": ["job_id", "job_name", "theme_palette", "weapon", "skills"],
}

CREATOR_SCHEMA = {
    "type": "object",
    "properties": {
        "status": {"type": "string", "enum": ["produced", "failed"]},
        "sheet_path": {"type": "string"},
        "contact_sheet_path": {"type": "string"},
        "preview_gif_path": {"type": "string"},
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

REVIEWER_SCHEMA = {
    "type": "object",
    "properties": {
        "approved": {"type": "boolean"},
        "overall_score": {"type": "number"},
        "scores": {
            "type": "object",
            "properties": {
                "technical_spec": {"type": "number"},
                "skill_mechanics_fidelity": {"type": "number"},
                "animation_continuity": {"type": "number"},
                "job_palette_identity": {"type": "number"},
                "gameplay_readability": {"type": "number"},
                "prompt_compliance": {"type": "number"},
            },
            "required": [
                "technical_spec",
                "skill_mechanics_fidelity",
                "animation_continuity",
                "job_palette_identity",
                "gameplay_readability",
                "prompt_compliance",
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
        "suggestions": {"type": "array", "items": {"type": "string"}},
        "summary": {"type": "string"},
    },
    "required": [
        "approved",
        "overall_score",
        "scores",
        "blocking_issues",
        "suggestions",
        "summary",
    ],
}


def run_technical_qc(tool_path: Path, out_dir: Path, frame_size: int, frames: int, columns: int) -> dict:
    cmd = [
        sys.executable,
        str(tool_path),
        "inspect",
        "--out-dir",
        str(out_dir),
        "--frame-size",
        str(frame_size),
        "--frames",
        str(frames),
        "--columns",
        str(columns),
    ]
    proc = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    report_path = out_dir / "qc_report.json"
    if report_path.exists():
        return json.loads(report_path.read_text(encoding="utf-8"))
    return {
        "passed": False,
        "errors": [
            f"QC tool failed (exit={proc.returncode}): {proc.stderr.strip() or proc.stdout.strip()}"
        ],
        "warnings": [],
        "frame_stats": [],
    }


def normalize_skill_requests(raw_skills) -> list:
    items = []
    for entry in raw_skills:
        if isinstance(entry, str):
            items.append({"skill_key": entry.strip(), "custom_prompt": ""})
        elif isinstance(entry, dict) and entry.get("skill_key"):
            items.append({
                "skill_key": str(entry["skill_key"]).strip(),
                "custom_prompt": str(entry.get("custom_prompt", "")).strip(),
                "skill_name_hint": str(entry.get("skill_name", "")).strip(),
            })
    return items


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------
workspace_root = Path(WORKSPACES[0]) if WORKSPACES else Path.cwd()
tool_path = workspace_root / "Tools" / "SkillAnimationPipeline" / "sprite_sheet_tools.py"

job_slug = str(args.get("job_slug", "")).strip().lower()
if job_slug not in JOB_SCRIPT_MAP:
    raise ValueError(
        f"Invalid or missing 'job_slug': '{job_slug}'. "
        f"Allowed values: {', '.join(JOB_SCRIPT_MAP.keys())}"
    )

skill_requests = normalize_skill_requests(args.get("skills", []))
if not skill_requests:
    raise ValueError("Missing 'skills' list in args (e.g. ['g1', 'q', 'r1']).")

art_prompt = str(args.get("art_prompt", "")).strip()
output_root = Path(args.get("output_root", "SkillAnimationOutput"))
if not output_root.is_absolute():
    output_root = workspace_root / output_root

frame_size = int(args.get("frame_size", 256))
frames = int(args.get("frames", 8))
columns = int(args.get("columns", 4))
rows = max(1, math.ceil(frames / float(columns)))
fps = int(args.get("fps", 12))
max_iterations = max(1, int(args.get("max_iterations", 3)))
min_score = float(args.get("min_score", 80))
parallel_skills = bool(args.get("parallel_skills", False))
model_creator = str(args.get("model_creator", "inherit"))
model_reviewer = str(args.get("model_reviewer", "inherit"))

job_meta = JOB_SCRIPT_MAP[job_slug]
custom_prompt_by_key = {s["skill_key"]: s.get("custom_prompt", "") for s in skill_requests}

log(
    f"Starting 2D Skill Animation Pipeline | job={job_slug} ({job_meta['name']}) | "
    f"skills={[s['skill_key'] for s in skill_requests]} | "
    f"{frames}f @ {frame_size}px ({columns}x{rows}, {fps}fps) | max_iter={max_iterations}"
)

# ---------------------------------------------------------------------------
# Phase 1: Ground-Truth Skill Spec Extraction from C# Code
# ---------------------------------------------------------------------------
phase("Phase 1: Extract Ground-Truth Skill Specs")

files_to_read = job_meta["data_files"] + job_meta["behavior_files"]
extractor_prompt = f"""
Extract an authoritative 2D VFX/sprite animation specification for Astella's job `{job_slug}` ({job_meta['name']}, role={job_meta['role']}).

Read these exact workspace files first:
{chr(10).join('- ' + str(workspace_root / p) for p in files_to_read)}

Requested skills:
{json.dumps(skill_requests, ensure_ascii=False, indent=2)}

User's shared art direction prompt (if any):
{art_prompt or "(none specified - infer from job theme/weapon in C# data)"}

Requirements:
- Base every field strictly on the active NineKey definitions and behavior scripts you read.
- For each skill, design a crisp {frames}-frame 2D animation arc (`animation_arc` of length {frames}) suitable for top-down / 2.5D raid readability (`DualVisualController`, XZ floor plane): anticipation -> peak impact/release -> follow-through/dissipation.
- Include concrete `must_have_cues` (e.g. cone angle, line beam width, circular aura, multi-hit flashes, shield barrier, directional cleave, ground glyph).
- Return the JSON via `finish`.
"""

spec_bundle = await agent(
    extractor_prompt,
    schema=SPEC_SCHEMA,
    role=f"Spec Extractor · {job_slug}",
    type_name="research",
    model=model_reviewer,
)

log(f"Extracted specs for {len(spec_bundle['skills'])} skill(s) of {spec_bundle['job_name']}")

# ---------------------------------------------------------------------------
# Phase 2: Per-Skill Create -> Automated QC -> Visual Review -> Revision Loop
# ---------------------------------------------------------------------------
phase("Phase 2: Create, QC & Review 2D Animation Resources")


async def produce_and_review_skill(skill_spec: dict) -> dict:
    skill_key = skill_spec["skill_key"]
    skill_name = skill_spec["skill_name"]
    skill_dir = output_root / job_slug / skill_key
    skill_dir.mkdir(parents=True, exist_ok=True)
    skill_custom_prompt = custom_prompt_by_key.get(skill_key, "")

    creator_standing = f"""
You are the **2D Skill Animation Resource Creator AI** for the Unity raid RPG *Astella*.
Your job is to create production-quality 2D sprite/VFX sequence PNG resources (transparent RGBA) that strictly match the skill's mechanics, job theme, and user prompt.

HARD RULES:
1. NEVER modify `.unity`, `.prefab`, or existing `.meta` files, and NEVER modify C# gameplay scripts. Only write assets inside `{skill_dir}`.
2. Technical output format (MANDATORY):
   - `{skill_dir / 'sheet.png'}`: RGBA PNG, exact size {columns * frame_size}x{rows * frame_size} ({columns} cols x {rows} rows of {frame_size}x{frame_size} cells), transparent background (alpha=0 at corners/borders).
   - `{skill_dir / 'frames'}`: `frame_00.png` through `frame_{frames - 1:02d}.png`, each RGBA {frame_size}x{frame_size}.
   - `{skill_dir / 'contact_sheet.png'}` and `{skill_dir / 'preview.gif'}`: generated via `sprite_sheet_tools.py`.
   - `{skill_dir / 'manifest.json'}`: valid JSON with keys `job_id`, `job_slug`, `skill_key`, `skill_id`, `skill_name`, `frame_size`, `frame_count`, `columns`, `rows`, `fps`, `pivot` ([0.5, 0.5]), `shape_and_range`, `art_prompt`, `animation_arc`.
3. Creation toolchain:
   - You may call the `image-generator` subagent to generate a crisp {columns}x{rows} sequential VFX/animation sprite sheet on a clean flat solid background (e.g., pure solid `#000000` or `#00FF00` or `#FF00FF` contrasting with the VFX palette, with ZERO grid lines, ZERO text labels, ZERO borders) AND/OR craft/refine crisp RGBA frames with Python (Pillow + numpy).
   - ALWAYS finalize with `{tool_path}`:
     - From a generated raw grid sheet: `python "{tool_path}" slice --input "<raw.png>" --out-dir "{skill_dir}" --frame-size {frame_size} --frames {frames} --columns {columns} --fps {fps} --remove-bg`
     - Or from individual frames in `{skill_dir / 'frames'}`: `python "{tool_path}" pack --out-dir "{skill_dir}" --frame-size {frame_size} --columns {columns} --fps {fps}`
   - After running the tool, run `python "{tool_path}" inspect --out-dir "{skill_dir}" --frame-size {frame_size} --frames {frames} --columns {columns}` and visually inspect `{skill_dir / 'contact_sheet.png'}` with `read_file` before calling `finish`.
4. Gameplay readability: designed for top-down / 2.5D combat visibility over dark raid arenas, with crisp silhouettes, clear anticipation -> impact -> dissipation progression, consistent pivot/center alignment, and zero clipping at cell edges.
"""

    reviewer_standing = f"""
You are the **Independent 2D Skill Animation Reviewer AI** for *Astella*.
You have READ-ONLY access. You NEVER edit files. Your responsibility is strict, objective visual + technical quality control.

REVIEW PROTOCOL (MANDATORY):
1. Call `read_file` on:
   - `{skill_dir / 'contact_sheet.png'}` (primary motion & alignment check)
   - `{skill_dir / 'sheet.png'}` (raw packed sprite sheet check)
   - `{skill_dir / 'manifest.json'}`
   - At least 3 individual frames in `{skill_dir / 'frames'}`: start (`frame_00.png`), peak impact (mid frame), and end (`frame_{frames - 1:02d}.png`).
2. Score each of 6 criteria from 1 to 5 and compute `overall_score` (0-100):
   - `technical_spec`: Matches automated QC (`qc_report`), clean RGBA transparency (no white/black boxes or muddy halos), exact grid alignment, no unwanted text/gridlines, no harsh clipping.
   - `skill_mechanics_fidelity`: Visuals accurately express the skill's range/shape/multi-hit/cast/shield/buff/ground effect from the Ground-Truth Skill Spec.
   - `animation_continuity`: Clear frame-by-frame progression (anticipation -> impact -> follow-through), consistent scale/pivot across frames, no frozen/duplicated frames or chaotic jumps.
   - `job_palette_identity`: Fits the character's weapon, theme, and role color palette.
   - `gameplay_readability`: High contrast and clear silhouette for fast raid combat on a dark arena floor.
   - `prompt_compliance`: Satisfies every explicit user art prompt requirement.
3. Approval rules (STRICT):
   - Set `approved = false` if automated QC failed (`passed == false`), OR if ANY criterion is <= 3, OR if `overall_score < {min_score}`, OR if any `blocking_issues` remain.
   - Every blocking issue MUST list exact `frame_indices` (or empty array if sheet-wide), concrete `issue`, and an actionable `fix_instruction` the Creator AI can directly execute.
"""

    creator = agent(
        creator_standing,
        role=f"Creator · {job_slug}/{skill_key}",
        type_name="self",
        model=model_creator,
    )
    reviewer = agent(
        reviewer_standing,
        role=f"Reviewer · {job_slug}/{skill_key}",
        type_name="research",
        model=model_reviewer,
    )

    history = []
    final_approved = False
    last_review = None
    last_qc = None

    try:
        for iteration in range(1, max_iterations + 1):
            log(f"[{job_slug}/{skill_key}] Iteration {iteration}/{max_iterations} — Creating...")

            if iteration == 1:
                creator_turn_prompt = f"""
Create the 2D animation resource for skill `{skill_key}` ({skill_name}).

Job context:
- Job: {spec_bundle['job_name']} (`{spec_bundle['job_id']}`)
- Weapon: {spec_bundle['weapon']}
- Theme & Palette: {spec_bundle['theme_palette']}

Ground-Truth Skill Spec:
{json.dumps(skill_spec, ensure_ascii=False, indent=2)}

Shared User Art Prompt:
{art_prompt or "(use job theme & crisp stylized 2D RPG VFX art direction)"}

Skill-Specific Custom Prompt:
{skill_custom_prompt or "(none)"}

Output directory: `{skill_dir}`
Grid target: {frames} frames, {frame_size}x{frame_size} per frame, {columns} columns x {rows} rows, {fps} FPS.

Produce all required files, run `sprite_sheet_tools.py`, visually verify `contact_sheet.png`, and return your structured result via `finish`.
"""
            else:
                creator_turn_prompt = f"""
Revision round {iteration}/{max_iterations} for `{skill_key}` ({skill_name}).
The previous version did NOT pass review. Fix EVERY technical error and blocking issue below.

Automated QC Report:
{json.dumps(last_qc, ensure_ascii=False, indent=2)}

Reviewer Feedback:
{json.dumps(last_review, ensure_ascii=False, indent=2)}

Rebuild `{skill_dir / 'sheet.png'}`, `{skill_dir / 'frames'}`, `{skill_dir / 'contact_sheet.png'}`, `{skill_dir / 'preview.gif'}`, and `{skill_dir / 'manifest.json'}`.
Visually verify `{skill_dir / 'contact_sheet.png'}` before calling `finish`.
"""

            creation = await creator(creator_turn_prompt, CREATOR_SCHEMA)

            # Deterministic Technical QC
            last_qc = run_technical_qc(tool_path, skill_dir, frame_size, frames, columns)
            log(
                f"[{job_slug}/{skill_key}] Iter {iteration} Auto-QC: "
                f"{'PASS' if last_qc.get('passed') else 'FAIL'} "
                f"(errors={len(last_qc.get('errors', []))}, warnings={len(last_qc.get('warnings', []))})"
            )

            # Visual & Semantic Review by independent Read-Only Reviewer AI
            if iteration == 1:
                reviewer_turn_prompt = f"""
Review iteration {iteration} of `{skill_key}` ({skill_name}) in `{skill_dir}`.

Job Context:
- Job: {spec_bundle['job_name']} (`{spec_bundle['job_id']}`)
- Weapon: {spec_bundle['weapon']}
- Theme & Palette: {spec_bundle['theme_palette']}

Ground-Truth Skill Spec:
{json.dumps(skill_spec, ensure_ascii=False, indent=2)}

Shared User Art Prompt:
{art_prompt or "(none)"}

Skill-Specific Custom Prompt:
{skill_custom_prompt or "(none)"}

Creator Report:
{json.dumps(creation, ensure_ascii=False, indent=2)}

Automated Technical QC Report (`qc_report.json`):
{json.dumps(last_qc, ensure_ascii=False, indent=2)}

Inspect `contact_sheet.png`, `sheet.png`, `manifest.json`, and representative frames via `read_file`, then return your strict review verdict via `finish`.
"""
            else:
                reviewer_turn_prompt = f"""
Re-review iteration {iteration} of `{skill_key}` ({skill_name}) in `{skill_dir}`.
Check whether ALL previous blocking issues and QC errors have been genuinely resolved without introducing new defects.

Creator Revision Report:
{json.dumps(creation, ensure_ascii=False, indent=2)}

Updated Automated Technical QC Report (`qc_report.json`):
{json.dumps(last_qc, ensure_ascii=False, indent=2)}

Re-read `contact_sheet.png`, `sheet.png`, `manifest.json`, and updated frames via `read_file`, then return your verdict via `finish`.
"""

            last_review = await reviewer(reviewer_turn_prompt, REVIEWER_SCHEMA)

            dual_gate_ok = (
                bool(last_qc.get("passed"))
                and bool(last_review.get("approved"))
                and float(last_review.get("overall_score", 0)) >= min_score
                and len(last_review.get("blocking_issues", [])) == 0
            )

            history.append({
                "iteration": iteration,
                "creation": creation,
                "qc_passed": bool(last_qc.get("passed")),
                "qc_errors": last_qc.get("errors", []),
                "qc_warnings": last_qc.get("warnings", []),
                "review": last_review,
                "dual_gate_approved": dual_gate_ok,
            })

            log(
                f"[{job_slug}/{skill_key}] Iter {iteration} Review: "
                f"approved={dual_gate_ok} | score={last_review.get('overall_score')} | "
                f"blockers={len(last_review.get('blocking_issues', []))}"
            )

            if dual_gate_ok:
                final_approved = True
                break
    finally:
        del creator
        del reviewer

    return {
        "job_slug": job_slug,
        "skill_key": skill_key,
        "skill_name": skill_name,
        "status": "APPROVED" if final_approved else "NEEDS_HUMAN_REVIEW",
        "iterations_used": len(history),
        "final_score": last_review.get("overall_score") if last_review else 0,
        "output_dir": str(skill_dir),
        "sheet_path": str(skill_dir / "sheet.png"),
        "contact_sheet_path": str(skill_dir / "contact_sheet.png"),
        "preview_gif_path": str(skill_dir / "preview.gif"),
        "qc_report_path": str(skill_dir / "qc_report.json"),
        "remaining_blockers": (last_review or {}).get("blocking_issues", []),
        "remaining_qc_errors": (last_qc or {}).get("errors", []),
        "summary": (last_review or {}).get("summary", ""),
        "history": history,
    }


if parallel_skills:
    results = await parallel(spec_bundle["skills"], produce_and_review_skill)
else:
    results = await pipeline(spec_bundle["skills"], produce_and_review_skill)

# ---------------------------------------------------------------------------
# Phase 3: Write Consolidated Summary Report
# ---------------------------------------------------------------------------
phase("Phase 3: Summary Report")

job_out_dir = output_root / job_slug
job_out_dir.mkdir(parents=True, exist_ok=True)

summary_payload = {
    "timestamp": datetime.now().isoformat(timespec="seconds"),
    "job_slug": job_slug,
    "job_name": spec_bundle["job_name"],
    "art_prompt": art_prompt,
    "config": {
        "frame_size": frame_size,
        "frames": frames,
        "columns": columns,
        "rows": rows,
        "fps": fps,
        "max_iterations": max_iterations,
        "min_score": min_score,
    },
    "approved_count": sum(1 for r in results if r["status"] == "APPROVED"),
    "total_count": len(results),
    "results": results,
}

summary_json_path = job_out_dir / "pipeline_summary.json"
summary_md_path = job_out_dir / "pipeline_summary.md"
summary_json_path.write_text(json.dumps(summary_payload, ensure_ascii=False, indent=2), encoding="utf-8")

md_lines = [
    f"# 2D Skill Animation Pipeline Summary — {spec_bundle['job_name']} (`{job_slug}`)",
    "",
    f"- Timestamp: `{summary_payload['timestamp']}`",
    f"- Result: **{summary_payload['approved_count']} / {summary_payload['total_count']} APPROVED**",
    f"- Grid: `{frames}` frames @ `{frame_size}x{frame_size}` (`{columns}x{rows}`, `{fps}` FPS)",
    "",
    "| Skill | Status | Iter | Score | Sheet | Contact Sheet | Summary |",
    "|---|---|---:|---:|---|---|---|",
]
for r in results:
    md_lines.append(
        f"| `{r['skill_key']}` {r['skill_name']} | **{r['status']}** | {r['iterations_used']} | "
        f"{r['final_score']} | `{r['sheet_path']}` | `{r['contact_sheet_path']}` | "
        f"{r['summary'].replace('|', '/')} |"
    )

summary_md_path.write_text("\n".join(md_lines) + "\n", encoding="utf-8")

log(f"Pipeline finished: {summary_payload['approved_count']}/{summary_payload['total_count']} approved")
log(f"Summary saved to: {summary_md_path}")
print(json.dumps({
    "approved": summary_payload["approved_count"],
    "total": summary_payload["total_count"],
    "summary_md": str(summary_md_path),
    "summary_json": str(summary_json_path),
}, ensure_ascii=False, indent=2))
