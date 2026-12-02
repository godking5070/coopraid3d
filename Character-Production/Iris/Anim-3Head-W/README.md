# 이리스(Iris) · 3.0등신 좌측면(W) 애니메이션 팩 (Idle 4f + Run 6f)

확정된 **3.0등신 클린 리깅 모던 셀 HD (`Concept04-CleanRig-8Dir/Sprites/W.png`)** 기준으로 제작하고 Agent Sprite Forge 파이프라인(`forge_matte` 소프트 매트 키잉 + `sheet_qc.py` + `build_animation_clips.py`)으로 패키징한 대표 좌측면(`W`) 애니메이션 2종입니다.

## 산출물 구성 (`512×576 RGBA` · 발 피벗 `256, 512`)

| 액션 | 프레임 | 60Hz Ticks / 재생속도 | Unity 스프라이트 시트 | 프리뷰 GIF | 이벤트 |
| :--- | :---: | :--- | :--- | :--- | :--- |
| **대기 (`idle_w`)** | 4f | `[10, 10, 10, 12]` (0.70초/루프) | `Iris_3Head_W_Idle_4f.png` (`2048×576`) | `Preview-Idle.gif` | — |
| **달리기 (`run_w`)** | 6f | `[6, 6, 6, 6, 6, 6]` (10fps · 0.60초/2스텝) | `Iris_3Head_W_Run_6f.png` (`3072×576`) | `Preview-Run.gif` | `0: step_l`, `3: step_r` |

- **인터랙티브 아레나 애니메이션 플레이어**: `index.html` (실제 Stone Guardian Arena 위 실시간 달리기/대기 전환, 속도 0.25x~1.5x, 어니언 스킨, 프레임 스텝 지원)
- **전체 프레임 검수 시트**: `Preview-Anim-W-Sheet.jpg`
- **ASF 공식 클립 메타데이터 (`generate2dsprite.animation_clips.v2`)**: `Clips/animation-clips.json`
- **ASF QC 리포트**: `QC/idle-spill/sheet-qc.json`, `QC/idle-frames/sheet-qc.json`, `QC/run-frames/sheet-qc.json`
