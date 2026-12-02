# 이리스(Iris) · 3.0등신 좌측면(W) 애니메이션 팩 (Idle 4f + 8f 12fps Run)

확정된 **3.0등신 클린 리깅 모던 셀 HD (`Concept04-CleanRig-8Dir/Sprites/W.png`)** 원화 파츠를 2-Bone 관절(고관절+무릎 / 어깨+팔꿈치)로 정밀 분리·연결해 제작하고, Agent Sprite Forge 파이프라인(`forge_matte` 소프트 매트 키잉 + `sheet_qc.py` + `build_animation_clips.py`)으로 패키징한 대표 좌측면(`W`) 애니메이션 2종입니다.

> **v3 업그레이드 (8프레임 12fps)**: 전 프레임(00~07)에서 **손과 발의 위치가 직전 프레임과 단 한 번도 겹치지 않도록** 연속 사인파 8단계 보행·팔 진자 스윙으로 업그레이드했으며, 상하 바운스를 `12px` 이내로 억제해 깡총뜀 없이 매끄럽게 달립니다.

## 산출물 구성 (`512×576 RGBA` · 발 피벗 `256, 512`)

| 액션 | 프레임 | 60Hz Ticks / 재생속도 | Unity 스프라이트 시트 | 프리뷰 GIF | 이벤트 |
| :--- | :---: | :--- | :--- | :--- | :--- |
| **대기 (`idle_w`)** | 4f | `[10, 10, 10, 12]` (0.70초/루프) | `Iris_3Head_W_Idle_4f.png` (`2048×576`) | `Preview-Idle.gif` | — |
| **달리기 (`run_w`)** | 8f | `[5×8]` (`12fps` · 0.67초/2스텝) | `Iris_3Head_W_Run_8f.png` (`4096×576`) | `Preview-Run.gif` | `0: step_l`, `4: step_r` |

- **인터랙티브 아레나 애니메이션 플레이어**: `index.html`
- **전체 프레임 검수 시트**: `Preview-Anim-W-Sheet.jpg`
- **ASF 공식 클립 메타데이터 (`generate2dsprite.animation_clips.v2`)**: `Clips/animation-clips.json`
- **ASF QC 리포트**: `QC/idle-spill/sheet-qc.json`, `QC/idle-frames/sheet-qc.json`, `QC/run-frames/sheet-qc.json`
