# 이리스(Iris) 모던 HD 픽셀아트 45° 탑다운 8방향 스프라이트

3D 모델링 참고 없이 순수 2D **03번 모던 HD 픽셀아트**(`../Ingame-Concepts-5Styles/Sprites/03-hd-pixel-art.png`, 1:1 원본 `03-hd-pixel-art-256x288.png`)와 이리스 원화 일러스트(`../../Texturing/Reference/Iris_Concept_UserReference.png`)를 기준으로 제작한 **하향 45° 탑다운 8방향 대기 리소스**입니다.

- 본 팩은 **↙ 좌전방(SW)**(`Sprites/Iris_HDPixel_45deg_sw.png`)을 새 기준 마스터로 삼아 나머지 7방향(`S`, `SE`, `E`, `NE`, `N`, `NW`, `W`) 전체를 `1×2` 나란히 잠금 생성으로 통일했습니다. 1px `#0e0e3a` 남색 외곽선·장미갈색 색선(Sel-out)·이진 알파(`0/255`)·45° 하향 카메라 각도·비대칭 파란 네잎꽃 핀(이리스 왼쪽 관자놀이) 위치를 8방향 전체에 일관되게 적용했습니다.

## 파일 구성

- **4×2 통합 시트 (2배 정수 확대)**: `Iris_HDPixel_45deg_8Dir.png` (`2048 × 1152 px`, 셀 `512 × 576 px`)
- **4×2 통합 시트 (1:1 네이티브 도트)**: `Iris_HDPixel_45deg_8Dir_1024x576_Native.png` (`1024 × 576 px`, 셀 `256 × 288 px`)
  - 1행 (좌→우): `↓ 정면(S)` · `↘ 우전방(SE)` · `→ 우측(E)` · `↗ 우후방(NE)`
  - 2행 (좌→우): `↑ 후면(N)` · `↖ 좌후방(NW)` · `← 좌측(W)` · `↙ 좌전방(SW·기준)`
- **개별 8방향 투명 RGBA PNG**:
  - 2배 정수 확대 (`Sprites/Iris_HDPixel_45deg_{s,se,e,ne,n,nw,w,sw}.png`): `512 × 576 px`, 발 피벗 `(256, 512) px`
  - 1:1 네이티브 (`Native-256x288/Iris_HDPixel_45deg_{s,se,e,ne,n,nw,w,sw}_256x288.png`): `256 × 288 px`, 발 피벗 `(128, 256) px`
  - Unity Normalized Pivot(좌하단 원점): `(0.5, 0.111111)`
- **미리보기 & 메타데이터**:
  - 인터랙티브 전장 8방향 뷰어: `index.html` (오프라인 단독 열기 지원, `image-rendering: pixelated` 적용, 바닥 클릭 / WASD / Q·E 회전 / 8방향 링 동시 배치)
  - 정적 비교 시트: `Preview-HDPixel-8Dir-Sheet.jpg`, `Preview-HDPixel-8Dir-Arena.jpg`
  - 좌표·해시 정보: `manifest.json`

## Unity 2D Sprite 임포트 기준 (HD 픽셀아트 전용)

1. `Iris_HDPixel_45deg_8Dir_1024x576_Native.png` (권장) 또는 2배 정수 확대본 `Iris_HDPixel_45deg_8Dir.png`를 원본 Unity 프로젝트에 복사합니다.
2. `Texture Type = Sprite (2D and UI)`, `Alpha Is Transparency = On`, **`Filter Mode = Point (no filter)`**, **`Compression = None`**으로 설정합니다.
3. `Sprite Mode = Multiple` → Sprite Editor에서 `Grid By Cell Size` (`256 × 288 px` 또는 `512 × 576 px`)로 자르고 모든 셀의 피벗을 **`(0.5, 0.111111)`**로 맞춥니다.
