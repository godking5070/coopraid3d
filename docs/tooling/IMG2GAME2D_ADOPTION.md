# img2game2d 스킬 도입 기록

- **출처**: `https://github.com/MrFaraidun/img2game2d`
- **도입 커밋 SHA**: `aad3b73026eba631c47a3e674c98d048362cc6f0`
- **라이선스**: Apache License 2.0 (`LICENSE.img2game2d.txt` 보관, 상용 게임 프로젝트 사용 가능)
- **설치 경로**: `.agents/skills/img2game2d/`
- **제외 항목**: 원본 저장소의 예제 캐릭터 PNG/내보내기 샘플(`examples/`, `exports/`, `characters/`, `studio/` 데모 자산)은 저장소 비대화 방지를 위해 제외하고 핵심 스킬·스크립트(`SKILL.md`, `forge/`, `core/`, `schemas/`, `templates/`, `prompts/`)만 선별 설치했습니다.
- **비상용 스킬 제외 사유**: `GenielabsOpenSource/spine-animation-ai`는 `PolyForm Noncommercial 1.0.0` 라이선스로 상용 게임(`Astella`)에 사용할 수 없어 도입에서 제외했습니다.
- **권한 제한**: 기존 `AGENTS.md` 규칙(Unity 원본 폴더 전용 실행, `.unity`/`.prefab` YAML 직접 편집 금지, `.meta`/GUID 보존, 자동 병합 금지)은 그대로 유지합니다.
