# 이리스(Iris) · 02번 스타일 · 수평 정면(아이레벨 0°~10°) 8방향 스프라이트

02번 액션 2D 그림체(굵은 남색 잉크선·황혼빛 음영·황금 림라이트)를 유지하되, **45° 위에서 내려다보는 부감각을 제거하고 수평 아이레벨(0°~10° 정면 시점)**으로 8방향을 통일한 세트입니다.
기존 45° 탑다운 세트(`Isometric-ARPG-8Dir-45deg/`)는 비교용으로 보존했습니다.
이리스 왼쪽 관자놀이의 **파란 네잎꽃 핀·줄무늬 리본 비대칭**을 보존하기 위해 반대 방향을 단순 좌우 반전하지 않고 각 방향을 독립 제작했습니다.

## 파일 구성
- **통합 4×2 8방향 시트**: `Iris_EyeLevel_8Dir.png` (`2048 × 1152 px`, 셀 `512 × 576 px`, 행0=`S·SE·E·NE`, 행1=`N·NW·W·SW`)
- **개별 투명 PNG**: `Sprites/Iris_EyeLevel_{s,se,e,ne,n,nw,w,sw}.png` (발 피벗 `(256, 512)`, `Normalized Pivot = (0.5, 0.111111)`)
- **미리보기 & 인터랙티브 테스트**: `Preview-EyeLevel-8Dir-Sheet.jpg`, `Preview-EyeLevel-8Dir-Arena.jpg`, `index.html`

## Unity 임포트 기준
- `Texture Type = Sprite (2D and UI)`, `Filter Mode = Bilinear`, `Compression = None` (또는 High Quality), `Normalized Pivot = (0.5, 0.111111)`
