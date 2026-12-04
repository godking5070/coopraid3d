# Astella 2D 스킬 애니메이션 제작·검토 파이프라인 (`run_workflow`)

캐릭터별 실제 C# 스킬 정의·동작 스크립트를 기준으로 **2D 스프라이트 시트 / 이펙트 시퀀스 PNG**를 자동 제작하고, 정량 기술 QC와 독립 멀티모달 검토 AI가 승인할 때까지 반복 수정하는 Python 워크플로우입니다.

## 구성 파일
- `skill_animation_workflow.py` — `run_workflow` 실행용 메인 오케스트레이션 스크립트
- `sprite_sheet_tools.py` — 시트 슬라이싱(`slice`), 패킹(`pack`), 배경 알파 제거, 컨택트 시트·GIF 생성, 자동 기술 QC(`inspect`) CLI

## 파이프라인 흐름
1. **Phase 1 — 스킬 스펙 추출 AI (`type_name="research"`)**
   - 대상 캐릭터의 NineKey 데이터·동작 C# 스크립트를 읽어 사거리·형태·타격수·색상 팔레트·프레임별 모션 아크(Ground-Truth Skill Spec)를 추출합니다.
2. **Phase 2 — 스킬별 제작 → 자동 QC → 검토 → 수정 루프 (`max_iterations`회)**
   - **제작 AI (`Creator`, `type_name="self"`)**: `image-generator` 및 Pillow(`sprite_sheet_tools.py`)로 투명 RGBA 시트·개별 프레임·`contact_sheet.png`·`preview.gif`·`manifest.json` 생성.
   - **자동 기술 QC (`sprite_sheet_tools.py inspect`)**: 파일 누락, 정확한 픽셀 해상도, RGBA 투명 배경(모서리 불투명 배경 검출), 빈 프레임, 경계 잘림, 연속 프레임 정지(중복) 여부를 정량 검사해 `qc_report.json` 생성.
   - **검토 AI (`Reviewer`, `type_name="research"`, 읽기 전용)**: `contact_sheet.png`, `sheet.png`, 대표 개별 프레임, `manifest.json`, `qc_report.json`을 직접 시각 확인 후 6개 항목(기술 규격·스킬 동작 정합성·프레임 연속성·직업 팔레트·2D 시인성·프롬프트 준수)을 채점하고 `blocking_issues`와 구체적 수정 지시를 반환.
   - **이중 승인 게이트**: 자동 QC 통과 + 검토 AI `approved == true` + `overall_score >= min_score` + `blocking_issues == 0`을 모두 만족해야 `APPROVED`. 미통과 시 같은 `Creator` 대화에 오류·수정 지시를 전달해 재작업하고, 같은 `Reviewer` 대화가 재검토합니다.
3. **Phase 3 — 결과 리포트**
   - `<output_root>/<job_slug>/pipeline_summary.md` 및 `pipeline_summary.json` 출력.

## 실행 방법 (Antigravity `run_workflow`)

채팅에서 사용할 프롬프트와 대상 캐릭터·스킬을 알려주면 `run_workflow`에 아래와 같은 `Args`로 바로 실행할 수 있습니다.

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
  "frame_size": 256,
  "frames": 8,
  "columns": 4,
  "fps": 12,
  "max_iterations": 3,
  "min_score": 80,
  "parallel_skills": false
}
```

### 지원 `job_slug` 목록 (12종)
`aegis-paladin`, `berserker`, `dragon-breaker`, `sylvan-oracle`, `seraphic-bard`, `blood-apothecary`, `nightblade`, `tempest-lancer`, `gunslinger`, `spirit-ranger`, `astromancer`, `mirror-phantom`

## 산출물 구조
```text
SkillAnimationOutput/
  <job_slug>/
    pipeline_summary.md
    pipeline_summary.json
    <skill_key>/
      sheet.png           # RGBA 스프라이트 시트 (columns*frame_size x rows*frame_size)
      frames/
        frame_00.png ...  # 개별 RGBA 프레임
      contact_sheet.png   # 체커보드 + 프레임 번호 + 안전 여백 + 바운딩박스 검토 시트
      preview.gif         # 모션 확인용 애니메이션 미리보기
      manifest.json       # 스킬 ID, 프레임 수, FPS, 피벗, 메타데이터
      qc_report.json      # 자동 기술 QC 리포트
```

> 승인 전 초안 리소스는 기본값(`SkillAnimationOutput/`)에 스테이징되어 Unity `Assets/`의 `.meta`나 씬/프리팹에 영향을 주지 않습니다. 승인된 시트만 Unity 프로젝트 폴더의 원하는 `Assets/` 경로로 옮겨 임포트하면 됩니다.
