"""Astella 2D Skill Animation Resource Production & Review Pipeline (run_workflow).

Orchestrates three specialized AIs per skill in an automated gated loop:
  1. Spec Extractor AI (read-only): reads C# skill data & behavior scripts to build
     a Ground-Truth Skill Spec.
  2. Creator AI (read/write + image-generator + Pillow CLI): produces 2D RGBA
     sprite sheet (`sheet.png`), individual frames (`frames/frame_XX.png`),
     `contact_sheet.png`, `preview.gif`, `preview.mp4`, and `manifest.json`.
  3. Automated Technical QC (deterministic Python/Pillow): verifies file layout,
     dimensions, RGBA alpha transparency, non-empty frames, border clipping, and
     consecutive frame motion delta (`qc_report.json`).
  4. Asset Reviewer AI (read-only multimodal): visually inspects `contact_sheet.png`,
     `sheet.png`, key individual frames, `manifest.json`, and `qc_report.json`
     for static sprite quality, palette, skill cues, and prompt compliance.
  5. Automated Motion Diagnostics (`motion-check`): builds `motion_diagnostics.png`
     (onion-skin trajectory, pivot path, consecutive frame-diff heatmap, energy arc),
     ensures `preview.mp4`, and writes `motion_report.json`.
  6. Animation Reviewer AI (read-only multimodal): reviews ACTUAL PLAYBACK MOTION
     (`preview.mp4` / `preview.gif` + `motion_diagnostics.png` + `motion_report.json`)
     for smoothness, anticipation->impact->dissipation rhythm, pivot stability,
     and skill timing fidelity.
  7. Hash-Bound Approval Gate (`animation_approval.json` + `apply`):
     ONLY animations approved by the Animation Reviewer AI get a SHA-256 sealed
     approval certificate. `sprite_sheet_tools.py apply` refuses to promote any
     unapproved or post-approval-modified animation into `Assets/`.

Expected `args` dict:
  {
    "job_slug": "berserker",                    # Required: one of the 12 job slugs
    "skills": ["g1", "q", "r1"],                # Required: skill keys or spec dicts
    "art_prompt": "...",                        # Optional: user's shared art direction prompt
    "output_root": "SkillAnimationOutput",      # Optional: staging output root
    "apply_root": "Assets/Sprites/SkillAnimations", # Optional: Unity target root when applying
    "auto_apply": false,                        # Optional: auto-apply ONLY after Animation Reviewer approval
    "frame_size": 256,                          # Optional: pixel width/height per frame
    "frames": 8,                                # Optional: total frames per animation
    "columns": 4,                               # Optional: sprite sheet column count
    "fps": 12,                                  # Optional: playback FPS
    "max_iterations": 3,                        # Optional: max create->review rounds
    "min_score": 80,                            # Optional: minimum Asset Reviewer score (0-100)
    "min_animation_score": 80,                  # Optional: minimum Animation Reviewer score (0-100)
    "parallel_skills": false,                   # Optional: run skills in parallel or sequentially
    "model_creator": "inherit",                 # Optional: model tier for Creator AI
    "model_reviewer": "inherit",                # Optional: model tier for Asset Reviewer AI
    "model_animation_reviewer": "inherit"       # Optional: model tier for Animation Reviewer AI
  }
"""

import json
import math
import os
import shutil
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


ANIMATION_REVIEW_SCHEMA = {
    "type": "object",
    "properties": {
        "approved": {"type": "boolean"},
        "overall_score": {"type": "number"},
        "motion_scores": {
            "type": "object",
            "properties": {
                "motion_smoothness": {"type": "number"},
                "anticipation_impact_dissipation": {"type": "number"},
                "pivot_and_scale_stability": {"type": "number"},
                "skill_timing_match": {"type": "number"},
                "playback_readability": {"type": "number"},
            },
            "required": [
                "motion_smoothness",
                "anticipation_impact_dissipation",
                "pivot_and_scale_stability",
                "skill_timing_match",
                "playback_readability",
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
    """Find a Python interpreter with PIL + numpy (run_workflow's bundled python may lack them)."""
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


def run_technical_qc(tool_path: Path, out_dir: Path, frame_size: int, frames: int, columns: int) -> dict:
    cmd = [
        TOOL_PYTHON,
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
    proc = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace", env=TOOL_ENV)
    report_path = out_dir / "qc_report.json"
    if proc.returncode in (0, 2) and report_path.exists():
        return json.loads(report_path.read_text(encoding="utf-8"))
    return {
        "passed": False,
        "errors": [
            f"QC tool failed (exit={proc.returncode}): {proc.stderr.strip() or proc.stdout.strip()}"
        ],
        "warnings": [],
        "frame_stats": [],
    }


def run_motion_check(tool_path: Path, out_dir: Path, fps: int) -> dict:
    cmd = [
        TOOL_PYTHON,
        str(tool_path),
        "motion-check",
        "--out-dir",
        str(out_dir),
        "--fps",
        str(fps),
    ]
    proc = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace", env=TOOL_ENV)
    report_path = out_dir / "motion_report.json"
    if proc.returncode in (0, 2) and report_path.exists():
        return json.loads(report_path.read_text(encoding="utf-8"))
    return {
        "passed": False,
        "errors": [
            f"motion-check failed (exit={proc.returncode}): {proc.stderr.strip() or proc.stdout.strip()}"
        ],
        "warnings": [],
    }


def seal_animation_approval(
    tool_path: Path,
    out_dir: Path,
    approved: bool,
    score: float,
    summary: str,
) -> dict:
    cmd = [
        TOOL_PYTHON,
        str(tool_path),
        "seal-approval",
        "--out-dir",
        str(out_dir),
        "--approved",
        "true" if approved else "false",
        "--score",
        str(score),
        "--reviewer-role",
        "Animation Reviewer AI",
        "--summary",
        summary,
    ]
    proc = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace", env=TOOL_ENV)
    approval_path = out_dir / "animation_approval.json"
    if proc.returncode in (0, 2) and approval_path.exists():
        return json.loads(approval_path.read_text(encoding="utf-8"))
    return {
        "approved": False,
        "error": f"seal-approval failed (exit={proc.returncode}): {proc.stderr.strip() or proc.stdout.strip()}",
    }


def apply_approved_animation(tool_path: Path, out_dir: Path, target_dir: Path) -> dict:
    cmd = [
        TOOL_PYTHON,
        str(tool_path),
        "apply",
        "--out-dir",
        str(out_dir),
        "--target-dir",
        str(target_dir),
    ]
    proc = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace", env=TOOL_ENV)
    text = proc.stdout.strip() or proc.stderr.strip()
    try:
        return json.loads(text)
    except Exception:
        return {"applied": False, "reasons": [text or f"apply exited with code {proc.returncode}"]}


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

apply_root = Path(args.get("apply_root", "Assets/Sprites/SkillAnimations"))
if not apply_root.is_absolute():
    apply_root = workspace_root / apply_root
auto_apply = bool(args.get("auto_apply", False))

frame_size = int(args.get("frame_size", 256))
frames = int(args.get("frames", 8))
columns = int(args.get("columns", 4))
rows = max(1, math.ceil(frames / float(columns)))
fps = int(args.get("fps", 12))
max_iterations = max(1, int(args.get("max_iterations", 3)))
min_score = float(args.get("min_score", 80))
min_animation_score = float(args.get("min_animation_score", 80))
parallel_skills = bool(args.get("parallel_skills", False))
model_creator = str(args.get("model_creator", "inherit"))
model_reviewer = str(args.get("model_reviewer", "inherit"))
model_animation_reviewer = str(args.get("model_animation_reviewer", model_reviewer))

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

    anim_reviewer_standing = f"""
You are the **Final Animation Motion Reviewer AI (Apply Gatekeeper)** for *Astella*.
You have READ-ONLY access. You NEVER edit files.
**CRITICAL AUTHORITY**: An animation CANNOT be applied to the Unity project unless YOU explicitly approve its actual motion & playback quality!

MOTION REVIEW PROTOCOL (MANDATORY):
1. Call `read_file` on:
   - `{skill_dir / 'motion_diagnostics.png'}` (timestamped playback filmstrip, onion-skin trajectory, pivot path, consecutive frame-diff heatmap, energy arc)
   - `{skill_dir / 'preview.mp4'}` if it exists in `motion_report.json` (actual looped animation video playback!) — otherwise `{skill_dir / 'preview.gif'}`
   - `{skill_dir / 'motion_report.json'}` and `{skill_dir / 'manifest.json'}`
2. Evaluate 5 motion-playback criteria (1 to 5 each) and compute `overall_score` (0-100):
   - `motion_smoothness`: Fluid motion across consecutive frames; no frozen frames, sudden pops, strobing flicker, or abrupt disappearance.
   - `anticipation_impact_dissipation`: Clear kinetic arc (wind-up/anticipation -> strong peak impact -> clean follow-through/fade-out).
   - `pivot_and_scale_stability`: Consistent anchor/center of mass and scale in the onion-skin overlay and pivot path (no unintended jitter or teleporting).
   - `skill_timing_match`: Playback duration (`{frames / float(fps):.2f}s` at `{fps} FPS`), peak frame timing, and motion cadence match the skill's real C# cast/combo/hit/channel mechanics.
   - `playback_readability`: At real playback speed over a dark raid arena floor, the player immediately reads the skill's direction, area, and hit moment.
3. Approval Gate (STRICT):
   - Set `approved = false` if `motion_report.passed == false`, OR ANY motion score is <= 3, OR `overall_score < {min_animation_score}`, OR any `blocking_issues` remain.
   - Never approve a broken or jerky animation just because individual static frames look pretty.
   - Give exact `frame_indices` and actionable `fix_instruction` for every motion defect.
"""

    creator = agent(
        creator_standing,
        role=f"Creator · {job_slug}/{skill_key}",
        type_name="self",
        model=model_creator,
    )
    reviewer = agent(
        reviewer_standing,
        role=f"Asset Reviewer · {job_slug}/{skill_key}",
        type_name="research",
        model=model_reviewer,
    )
    anim_reviewer = agent(
        anim_reviewer_standing,
        role=f"Animation Reviewer · {job_slug}/{skill_key}",
        type_name="research",
        model=model_animation_reviewer,
    )

    history = []
    final_approved = False
    last_review = None
    last_anim_review = None
    last_qc = None
    last_motion = None
    anim_review_turns = 0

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
The previous version did NOT pass all approval gates. Fix EVERY technical, static-asset, and animation-motion issue below.

Automated Technical QC Report:
{json.dumps(last_qc, ensure_ascii=False, indent=2)}

Asset Reviewer Feedback:
{json.dumps(last_review, ensure_ascii=False, indent=2)}

Automated Motion Report:
{json.dumps(last_motion, ensure_ascii=False, indent=2)}

Animation Motion Reviewer Feedback (Apply Gatekeeper):
{json.dumps(last_anim_review, ensure_ascii=False, indent=2)}

Rebuild `{skill_dir / 'sheet.png'}`, `{skill_dir / 'frames'}`, `{skill_dir / 'contact_sheet.png'}`, `{skill_dir / 'preview.gif'}`, `{skill_dir / 'preview.mp4'}`, and `{skill_dir / 'manifest.json'}`.
Visually verify `{skill_dir / 'contact_sheet.png'}` before calling `finish`.
"""

            creation = await creator(creator_turn_prompt, CREATOR_SCHEMA)

            # Gate 1: Deterministic Technical QC
            last_qc = run_technical_qc(tool_path, skill_dir, frame_size, frames, columns)
            log(
                f"[{job_slug}/{skill_key}] Iter {iteration} Auto-QC: "
                f"{'PASS' if last_qc.get('passed') else 'FAIL'} "
                f"(errors={len(last_qc.get('errors', []))}, warnings={len(last_qc.get('warnings', []))})"
            )

            # Gate 2: Static Asset Visual & Semantic Review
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

            asset_gate_ok = (
                bool(last_qc.get("passed"))
                and bool(last_review.get("approved"))
                and float(last_review.get("overall_score", 0)) >= min_score
                and len(last_review.get("blocking_issues", [])) == 0
            )
            log(
                f"[{job_slug}/{skill_key}] Iter {iteration} Asset Review: "
                f"approved={asset_gate_ok} | score={last_review.get('overall_score')} | "
                f"blockers={len(last_review.get('blocking_issues', []))}"
            )

            # Gate 3 & Gate 4: Motion Diagnostics + Animation Reviewer AI (Apply Gatekeeper)
            last_motion = run_motion_check(tool_path, skill_dir, fps)
            log(
                f"[{job_slug}/{skill_key}] Iter {iteration} Motion-Check: "
                f"{'PASS' if last_motion.get('passed') else 'FAIL'} "
                f"(max_jump={last_motion.get('max_centroid_jump_px')}px, "
                f"frozen={last_motion.get('frozen_pairs')}, flicker={last_motion.get('flicker_frames')})"
            )

            anim_gate_ok = False
            if asset_gate_ok:
                anim_review_turns += 1
                if anim_review_turns == 1:
                    anim_turn_prompt = f"""
Evaluate ACTUAL ANIMATION PLAYBACK & MOTION for `{skill_key}` ({skill_name}) in `{skill_dir}`.

Job Context:
- Job: {spec_bundle['job_name']} (`{spec_bundle['job_id']}`)
- Weapon: {spec_bundle['weapon']}

Ground-Truth Skill Spec (pay close attention to `timing_and_hits`, `shape_and_range`, `animation_arc`):
{json.dumps(skill_spec, ensure_ascii=False, indent=2)}

Automated Motion Report (`motion_report.json`):
{json.dumps(last_motion, ensure_ascii=False, indent=2)}

Inspect `motion_diagnostics.png`, `preview.mp4` (if present) or `preview.gif`, and `manifest.json` via `read_file`.
Remember: ONLY your approval unlocks the Apply Gate. Return your verdict via `finish`.
"""
                else:
                    anim_turn_prompt = f"""
Re-evaluate ACTUAL ANIMATION PLAYBACK & MOTION (iteration {iteration}) for `{skill_key}` ({skill_name}) in `{skill_dir}`.
Verify whether all previous motion blockers are truly resolved in playback.

Updated Automated Motion Report (`motion_report.json`):
{json.dumps(last_motion, ensure_ascii=False, indent=2)}

Re-read `motion_diagnostics.png`, `preview.mp4` (if present) or `preview.gif`, and `manifest.json` via `read_file`, then return your verdict via `finish`.
"""
                last_anim_review = await anim_reviewer(anim_turn_prompt, ANIMATION_REVIEW_SCHEMA)
                anim_gate_ok = (
                    bool(last_motion.get("passed"))
                    and bool(last_anim_review.get("approved"))
                    and float(last_anim_review.get("overall_score", 0)) >= min_animation_score
                    and len(last_anim_review.get("blocking_issues", [])) == 0
                )
                log(
                    f"[{job_slug}/{skill_key}] Iter {iteration} Animation Review (Apply Gate): "
                    f"approved={anim_gate_ok} | score={last_anim_review.get('overall_score')} | "
                    f"blockers={len(last_anim_review.get('blocking_issues', []))}"
                )
            else:
                last_anim_review = {
                    "approved": False,
                    "overall_score": 0,
                    "blocking_issues": [],
                    "timing_feedback": "Skipped Animation Review until Asset Reviewer approves static quality.",
                    "summary": "Deferred: Asset Reviewer did not approve yet.",
                }

            all_gates_ok = asset_gate_ok and anim_gate_ok

            history.append({
                "iteration": iteration,
                "creation": creation,
                "qc_passed": bool(last_qc.get("passed")),
                "qc_errors": last_qc.get("errors", []),
                "asset_review": last_review,
                "asset_gate_approved": asset_gate_ok,
                "motion_passed": bool(last_motion.get("passed")),
                "motion_warnings": last_motion.get("warnings", []),
                "animation_review": last_anim_review,
                "animation_gate_approved": anim_gate_ok,
                "all_gates_approved": all_gates_ok,
            })

            if all_gates_ok:
                final_approved = True
                break
    finally:
        del creator
        del reviewer
        del anim_reviewer

    # Seal hash-bound approval certificate (true ONLY when Animation Reviewer approved)
    approval_record = seal_animation_approval(
        tool_path,
        skill_dir,
        approved=final_approved,
        score=float((last_anim_review or {}).get("overall_score", 0)),
        summary=str((last_anim_review or {}).get("summary", "")),
    )

    apply_result = {"applied": False, "reason": "auto_apply=false (manual apply via sprite_sheet_tools.py apply)"}
    if auto_apply:
        target_skill_dir = apply_root / job_slug / skill_key
        apply_result = apply_approved_animation(tool_path, skill_dir, target_skill_dir)
        log(
            f"[{job_slug}/{skill_key}] Apply Gate: "
            f"{'APPLIED -> ' + str(target_skill_dir) if apply_result.get('applied') else 'BLOCKED: ' + str(apply_result.get('reasons'))}"
        )

    return {
        "job_slug": job_slug,
        "skill_key": skill_key,
        "skill_name": skill_name,
        "status": "APPROVED" if final_approved else "NEEDS_HUMAN_REVIEW",
        "iterations_used": len(history),
        "asset_score": (last_review or {}).get("overall_score", 0),
        "animation_score": (last_anim_review or {}).get("overall_score", 0),
        "approval_sealed": bool(approval_record.get("approved")),
        "applied": bool(apply_result.get("applied")),
        "apply_result": apply_result,
        "output_dir": str(skill_dir),
        "sheet_path": str(skill_dir / "sheet.png"),
        "contact_sheet_path": str(skill_dir / "contact_sheet.png"),
        "motion_diagnostics_path": str(skill_dir / "motion_diagnostics.png"),
        "preview_gif_path": str(skill_dir / "preview.gif"),
        "preview_mp4_path": str(skill_dir / "preview.mp4") if (skill_dir / "preview.mp4").exists() else "",
        "approval_path": str(skill_dir / "animation_approval.json"),
        "qc_report_path": str(skill_dir / "qc_report.json"),
        "motion_report_path": str(skill_dir / "motion_report.json"),
        "remaining_asset_blockers": (last_review or {}).get("blocking_issues", []),
        "remaining_animation_blockers": (last_anim_review or {}).get("blocking_issues", []),
        "remaining_qc_errors": (last_qc or {}).get("errors", []),
        "summary": (last_anim_review or last_review or {}).get("summary", ""),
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
        "min_animation_score": min_animation_score,
        "auto_apply": auto_apply,
        "apply_root": str(apply_root),
    },
    "approved_count": sum(1 for r in results if r["status"] == "APPROVED"),
    "applied_count": sum(1 for r in results if r["applied"]),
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
    f"- Result: **{summary_payload['approved_count']} / {summary_payload['total_count']} APPROVED** (Applied: **{summary_payload['applied_count']}**)",
    f"- Grid: `{frames}` frames @ `{frame_size}x{frame_size}` (`{columns}x{rows}`, `{fps}` FPS)",
    "",
    "| Skill | Status | Applied | Iter | Asset | Motion | Diagnostics | Summary |",
    "|---|---|---|---:|---:|---:|---|---|",
]
for r in results:
    md_lines.append(
        f"| `{r['skill_key']}` {r['skill_name']} | **{r['status']}** | {'YES' if r['applied'] else 'NO'} | "
        f"{r['iterations_used']} | {r['asset_score']} | {r['animation_score']} | "
        f"`{r['motion_diagnostics_path']}` | {r['summary'].replace('|', '/')} |"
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
