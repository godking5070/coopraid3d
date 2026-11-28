# 이리스(Iris) 핸드페인팅 판타지 45° 탑다운 8방향 스프라이트

확정된 2D 캐릭터 아트 방향인 **01번 핸드페인팅 판타지 2D (무외곽선 회화풍)**(`../Ingame-Concepts-5Styles/Sprites/01-handpainted-fantasy.png`)와 이리스 원화 일러스트(`../../Texturing/Reference/Iris_Concept_UserReference.png`)를 기준으로 제작한 **하향 45° 탑다운 방향성 대기 리소스**입니다.

- 기존 `01-handpainted-fantasy.png` 시안은 **↙ 좌전방(SW, 왼쪽 밑)** 기준 원안이며, 동일한 비례·브러시 질감·색감·발 기준점으로 나머지 방향을 확장했습니다.

## 제작 현황 (5 / 8 방향 완료)

- **완료 (5방향)**:
  - `↓ 정면 (S)` · `Sprites/Iris_Handpainted_45deg_s.png`
  - `→ 우측 (E)` · `Sprites/Iris_Handpainted_45deg_e.png`
  - `↑ 후면 (N)` · `Sprites/Iris_Handpainted_45deg_n.png`
  - `← 좌측 (W)` · `Sprites/Iris_Handpainted_45deg_w.png`
  - `↙ 좌전방 (SW · 기존 원안)` · `Sprites/Iris_Handpainted_45deg_sw.png`
- **생성 대기 (3방향 — 이미지 생성 모델 쿼터 소진 `HTTP 429 RESOURCE_EXHAUSTED`)**:
  - `↘ 우전방 (SE)` · `↗ 우후방 (NE)` · `↖ 좌후방 (NW)`
  - 비대칭 장식(왼쪽 관자놀이 파란 꽃핀·리본 등) 왜곡을 막기 위해 좌우 반전 임시 대체 없이 빈 슬롯으로 유지했으며, 쿼터 복구 후 동일 파이프라인으로 추가합니다.

## 파일 구성

- **4×2 통합 시트**: `Iris_HandpaintedFantasy_45deg_8Dir.png` (`2048 × 1152 px`, 4열 × 2행, 셀 크기 `512 × 576 px`)
  - 1행 (좌→우): `↓ 정면(S)` · `↘ 우전방(SE·대기)` · `→ 우측(E)` · `↗ 우후방(NE·대기)`
  - 2행 (좌→우): `↑ 후면(N)` · `↖ 좌후방(NW·대기)` · `← 좌측(W)` · `↙ 좌전방(SW·원안)`
- **개별 투명 RGBA PNG** (`Sprites/Iris_Handpainted_45deg_{s,e,n,w,sw}.png`):
  - 규격: `512 × 576 px`, 인물 높이 `447 px` 통일
  - 발 기준점(Pixel Pivot, 좌상단 원점): `(256, 512) px`
  - Unity Normalized Pivot(좌하단 원점): `(0.5, 0.111111)`
- **미리보기 & 메타데이터**:
  - 인터랙티브 전장 뷰어: `index.html` (오프라인 단독 열기 지원, 바닥 클릭 / WASD / Q·E 회전 / 링 동시 배치)
  - 정적 비교 시트: `Preview-Handpainted-8Dir-Sheet.jpg`, `Preview-Handpainted-8Dir-Arena.jpg`
  - 좌표·해시·상태 정보: `manifest.json`

## Unity 2D Sprite 임포트 기준

1. `Iris_HandpaintedFantasy_45deg_8Dir.png` (또는 개별 `Sprites/*.png`)를 원본 Unity 프로젝트에 복사합니다.
2. `Texture Type = Sprite (2D and UI)`, `Alpha Is Transparency = On`, `Filter Mode = Bilinear`로 설정합니다.
3. 통합 시트 사용 시 `Sprite Mode = Multiple` → Sprite Editor에서 `Grid By Cell Size` (`512 × 576 px`)로 자르고 모든 셀의 피벗을 **`(0.5, 0.111111)`**로 맞춥니다.
