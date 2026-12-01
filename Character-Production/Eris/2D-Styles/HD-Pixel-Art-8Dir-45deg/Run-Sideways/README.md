# 이리스(Iris) 모던 HD 픽셀아트 45° 탑다운 좌·우 달리기 6프레임 애니메이션

좌전방(`SW`) 마스터 기준으로 통일된 `HD-Pixel-Art-8Dir-45deg`의 **우측(`→ E`)·좌측(`← W`) 6프레임 달리기 루프 스프라이트**입니다.
비대칭 파란 네잎꽃 핀(이리스 왼쪽 관자놀이)을 보존하기 위해 좌·우를 단순 반전하지 않고 각각 독립 제작했습니다.

## 파일 구성
- **통합 6×2 시트 (행 0 = `→ E`, 행 1 = `← W`)**:
  - 1:1 네이티브: `Iris_HDPixel_45deg_Run_EW_6f_Native.png` (`1536 × 576 px`, 셀 `256 × 288 px`)
  - 2× 정수 확대: `Iris_HDPixel_45deg_Run_EW_6f.png` (`3072 × 1152 px`, 셀 `512 × 576 px`)
- **방향별 6×1 시트**:
  - `Iris_HDPixel_45deg_Run_E_6f_Native.png` / `Iris_HDPixel_45deg_Run_E_6f.png`
  - `Iris_HDPixel_45deg_Run_W_6f_Native.png` / `Iris_HDPixel_45deg_Run_W_6f.png`
- **개별 프레임 투명 PNG**: `Native-256x288/`, `Sprites/`
- **미리보기 & 인터랙티브 전장 테스트**: `Preview-Run-E.gif`, `Preview-Run-W.gif`, `Preview-Run-EW-Sheet.jpg`, `index.html`

## Unity 임포트 기준
- `Filter Mode = Point (no filter)`, `Compression = None`, `Normalized Pivot = (0.5, 0.111111)`
- 권장 재생 속도: **`10 ~ 12 FPS`** (`Sample Rate = 10` 또는 `12`, Loop Time On)
