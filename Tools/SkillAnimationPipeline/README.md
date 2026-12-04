# Astella 2D 스킬 애니메이션 제작·검토·적용 파이프라인 (`run_workflow`)

캐릭터별 실제 C# 스킬 정의·동작 스크립트를 기준으로 **2D 스프라이트 시트 / 이펙트 시퀀스 PNG**를 제작하고, **정지 리소스 검토 AI**와 **애니메이션 재생·모션 검토 AI**의 승인을 모두 통과한 리소스만 프로젝트(`Assets/`)에 적용할 수 있도록 강제하는 Python 워크플로우입니다.

## 구성 파일
- `skill_animation_workflow.py` — 전체 제작 → 리소스 검토 → **애니메이션 동작 검토** → 수정 루프 → (선택) 승인 기반 적용 메인 워크플로우
- `animation_review_workflow.py` — 이미 만들어진/수정한 애니메이션 폴더에 대해 **애니메이션 동작 검토 AI + 승인서 발급**만 단독 실행하는 워크플로우
- `sprite_sheet_tools.py` — 슬라이싱(`slice`), 패킹(`pack`), 자동 기술 QC(`inspect`), 모션 진단·MP4 생성(`motion-check`), SHA-256 승인서 봉인(`seal-approval`), **승인 검증 적용 게이트(`apply`)** CLI

## 3종 AI + 강제 적용 게이트 구조
1. **스펙 추출 AI (`type_name="research"`)**
   - 대상 캐릭터의 NineKey C# 데이터·동작 스크립트를 읽어 사거리·형태·타격수·타이밍·팔레트·프레임별 모션 아크를 추출합니다.
2. **제작 AI (`Creator AI`, `type_name="self"`)**
   - 사용자 프롬프트와 스킬 스펙을 바탕으로 투명 RGBA `sheet.png`, `frames/frame_00..NN.png`, `contact_sheet.png`, `preview.gif`, `preview.mp4`, `manifest.json`을 생성합니다.
3. **정지 리소스 검토 AI (`Asset Reviewer AI`, `type_name="research"`, 읽기 전용)**
   - 자동 기술 QC(`qc_report.json`) + `contact_sheet.png` + `sheet.png` + 개별 프레임을 검사해 알파 투명도, 실루엣, 직업 팔레트, 스킬 큐, 프롬프트 준수 여부를 판정합니다.
4. **애니메이션 동작 검토 AI (`Animation Reviewer AI`, `type_name="research"`, 읽기 전용 · 적용 게이트키퍼)**
   - `sprite_sheet_tools.py motion-check`가 생성한 아래 자료를 직접 확인해 **실제 재생 품질**을 판정합니다.
     - `preview.mp4` (3회 루프 H.264 재생 영상, `ffmpeg` 미설치 시 `preview.gif`)
     - `motion_diagnostics.png` (타임스탬프 필름스트립 + 어니언스킨 궤적 오버레이 + 피벗 이동 경로 + 인접 프레임 차분 히트맵 + 에너지/모션 커브)
     - `motion_report.json` (총 재생 길이, 피크 프레임, 정지/중복 프레임 쌍, 깜빡임 플래그, 최대 피벗 점프 px)
   - **5개 모션 기준**(움직임 부드러움 · 준비→임팩트→소멸 리듬 · 피벗/크기 안정성 · 스킬 타이밍 정합성 · 재생 시인성)을 모두 통과해야만 SHA-256 해시가 담긴 `animation_approval.json`을 `approved: true`로 봉인합니다.
   - 미통과 시 구체적 `blocking_issues`(문제 프레임 번호 + 수정 지시)가 같은 `Creator AI`에 전달되어 재작업됩니다.
5. **강제 적용 게이트 (`sprite_sheet_tools.py apply`)**
   - 아래 조건 중 하나라도 어기면 **적용을 거부(exit 3)**합니다.
     - `animation_approval.json` 없음 또는 `approved != true`
     - `qc_report.json` 또는 `motion_report.json` 미통과
     - 애니메이션 검토 AI 승인 이후 `sheet.png`, `frames/*.png`, `manifest.json` 중 단 1바이트라도 변경됨(SHA-256 불일치 → 재검토 필수)
   - 통과 시에만 `sheet.png`, `frames/*.png`, `manifest.json`(디버그 시트 제외)을 Unity 대상 폴더로 복사하며 `.unity`·`.prefab`·`.meta` 파일은 건드리지 않습니다.

## 실행 예시

### A. 제작 + 리소스 검토 + 애니메이션 검토 전체 실행 (`skill_animation_workflow.py`)
```json
{
  "job_slug": "berserker",
  "skills": [
    "g1",
    {
      "skill_key": "r1",
      "custom_prompt": "붉은 혈기가 바닥에서 파동치며 회복 오라가 퍼지는 탑다운 2D 이펙트"
    }
  ],
  "art_prompt": "어두운 레이드 바닥에서 선명하게 보이는 스타일라이즈드 2D 탑다운 VFX, 투명 배경",
  "output_root": "SkillAnimationOutput",
  "apply_root": "Assets/Sprites/SkillAnimations",
  "auto_apply": false,
  "frame_size": 256,
  "frames": 8,
  "columns": 4,
  "fps": 12,
  "max_iterations": 3,
  "min_score": 80,
  "min_animation_score": 80
}
```

### B. 기존/수동 수정 애니메이션만 동작 검토 (`animation_review_workflow.py`)
```json
{
  "skill_dir": "SkillAnimationOutput/berserker/g1",
  "auto_apply": true,
  "apply_target": "Assets/Sprites/SkillAnimations/berserker/g1",
  "min_animation_score": 80
}
```

### C. 승인 완료된 리소스를 수동 적용할 때 (CLI)
```powershell
python Tools\SkillAnimationPipeline\sprite_sheet_tools.py apply `
  --out-dir SkillAnimationOutput\berserker\g1 `
  --target-dir Assets\Sprites\SkillAnimations\berserker\g1
```

### 지원 `job_slug` 목록 (12종)
`aegis-paladin`, `berserker`, `dragon-breaker`, `sylvan-oracle`, `seraphic-bard`, `blood-apothecary`, `nightblade`, `tempest-lancer`, `gunslinger`, `spirit-ranger`, `astromancer`, `mirror-phantom`
