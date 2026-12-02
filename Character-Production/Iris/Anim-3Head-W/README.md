# 이리스(Iris) · 3.0등신 좌측면(W) 애니메이션 팩 (Idle 4f + Smooth Run 4f)

확정된 **3.0등신 클린 리깅 모던 셀 HD (`Concept04-CleanRig-8Dir/Sprites/W.png`)** 기준으로 제작하고 Agent Sprite Forge 파이프라인(`forge_matte` 소프트 매트 키잉 + `sheet_qc.py` + `build_animation_clips.py`)으로 패키징한 대표 좌측면(`W`) 애니메이션 2종입니다.

> **v2 개선 사항**: 1차 6프레임 달리기에서 발생했던 깡총뜀(상하 85~97px 과도한 점프/웅크림)을 제거하고, **머리 상하 바운스 `8px` 이내 + 동일 1.00 머리 비율 + ASF `leg_alternation` PASS**의 매끄러운 4프레임 교차 달리기로 전면 교체했습니다.

## 산출물 구성 (`512×576 RGBA` · 발 피벗 `256, 512`)

| 액션 | 프레임 | 60Hz Ticks / 재생속도 | Unity 스프라이트 시트 | 프리뷰 GIF | 이벤트 |
| :--- | :---: | :--- | :--- | :--- | :--- |
| **대기 (`idle_w`)** | 4f | `[10, 10, 10, 12]` (0.70초/루프) | `Iris_3Head_W_Idle_4f.png` (`2048×576`) | `Preview-Idle.gif` | — |
| **달리기 (`run_w`)** | 4f | `[7, 7, 7, 7]` (8.6fps · 0.47초/2스텝) | `Iris_3Head_W_Run_4f.png` (`2048×576`) | `Preview-Run.gif` | `0: step_l`, `2: step_r` |

- **인터랙티브 아레나 애니메이션 플레이어**: `index.html`
- **전체 프레임 검수 시트**: `Preview-Anim-W-Sheet.jpg`
- **ASF 공식 클립 메타데이터 (`generate2dsprite.animation_clips.v2`)**: `Clips/animation-clips.json`
- **ASF QC 리포트**: `QC/idle-spill/sheet-qc.json`, `QC/idle-frames/sheet-qc.json`, `QC/run-frames/sheet-qc.json`
