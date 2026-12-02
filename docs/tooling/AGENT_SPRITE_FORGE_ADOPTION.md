# Agent Sprite Forge 스킬 도입 기록

설치일: 2026-12-02. 이 프로젝트의 기존 `AGENTS.md`가 작업 규칙의 기준이며, 도입된 스킬은 기존 프로젝트 규칙을 덮어쓰지 않는다.

## 출처와 범위

- 저장소: https://github.com/0x0funky/agent-sprite-forge
- 고정 버전: `539cdd6646ffd77355a2a2c9ce2fe78326561489`
- 라이선스: MIT, 원문 및 `THIRD_PARTY_NOTICES.md` 고지는 `.agents/skills/LICENSE.agent-sprite-forge.txt`에 보존했다.
- 설치 방식: 공식 설치기 `tools/install_skills.py --apply --dest .agents/skills`로 5개 스킬(184개 파일)과 설치 매니페스트(`.agents/skills/.agent-sprite-forge.install.json`)를 워크스페이스에 설치했다. 기존 프로젝트 스킬(`code-review`, `perf-profile`, `regression-suite`)과 전역 설정·Git hooks는 변경하지 않았다.

| 설치 경로 | 역할 |
| --- | --- |
| `.agents/skills/generate2dsprite/SKILL.md` | 2D 캐릭터/프롭/아이콘/FX 마스터 스틸, 시트, `pixel_look.py`, `hibit`, 알파 키잉·정렬·패키징 |
| `.agents/skills/generate2dmedia/SKILL.md` | 이미지/영상 생성 라우팅(`route_media.py`), 환경 진단(`forge_doctor.py`), 사용량 기록(`media_ledger.py`) |
| `.agents/skills/video2dsprite/SKILL.md` | 승인된 마스터 스틸 기반 이미지→영상 모션 클립 키잉·정렬·루프/리타이밍·패키징(`sprite_set.py`) |
| `.agents/skills/generate2dmap/SKILL.md` | 2D 맵/타일맵/프롭팩/패럴랙스/HD-2D 플레이트 기획·충돌·내비게이션 검증 및 내보내기 |
| `.agents/skills/codeart2d/SKILL.md` | 사용자 요청 또는 이미지 라우트 부재 시 사용하는 코드 기반 2D 픽셀/SVG/리그/FX 생성 |

## 프로젝트 규칙 준수 범위

- 이 프로젝트의 `AGENTS.md` 규칙(원본 Unity 폴더 단독 실행, `.unity`/`.prefab` YAML 직접 편집 금지, `.meta`/GUID 보존, 자동 커밋·푸시·pull 절차)을 그대로 유지한다.
- API 키는 프로젝트 폴더에 저장·커밋하지 않으며, 필요한 경우 사용자 환경 변수나 사용자 설정 폴더(`%APPDATA%\agent-sprite-forge\config.json`)만 사용한다.
- 비ASCII 작업 경로가 포함되어 있으므로 명령 인자의 경로를 항상 따옴표로 감싸고, `ffmpeg` 프레임 패턴이 필요한 출력 폴더명은 영문/ASCII를 우선 사용한다.

## 설치 직후 확인 결과 (2026-12-02)

- `tools/install_skills.py --check --dest .agents/skills`: `status: "in-sync"`, 5개 스킬 184개 파일 SHA-256 일치 통과.
- `.agents/skills/generate2dmedia/scripts/forge_doctor.py --host-tools image_gen`: `0 FAIL, 2 WARN, 6 MISSING` (실행 정상).
  - **준비 완료**: `Python 3.13.17`, `numpy 2.5.5`, `Pillow 13.0.0`, `scipy 1.18.1`, `resvg-py 0.5.0`, `stdout=utf-8`, 5개 스킬 및 벤더드 공유 파일 일치, `ffmpeg 9.1-full_build` (`vp9_alpha`, `libx264`, `webm`, `packed`, `png` 모두 통과), `host_image`, `codex-cli 0.171.0`, `agy 1.5.22`.
  - **경고 항목**: `python.path` (WindowsApps 별도 `python.exe` 존재 — Python313 인터프리터 사용), `paths.cwd` (비ASCII 작업 경로 — 경로 따옴표 및 ASCII 출력 폴더 권장).
  - **선택/미설치 항목**: 외부 유료 API 키(`OPENAI_API_KEY`, `GEMINI_API_KEY`, `XAI_API_KEY`, `ARK_API_KEY`, `FAL_KEY`) 및 `grok` CLI 미설정(영상 자동 생성 라우트는 `no-route`, 사용자가 제공한 영상 클립 처리 및 인코딩은 `ffmpeg`로 즉시 가능).
