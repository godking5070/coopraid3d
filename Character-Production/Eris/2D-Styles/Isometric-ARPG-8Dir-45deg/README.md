# 이리스(Iris) · 02번 아이소메트릭 액션 2D · 45° 탑다운 8방향 스프라이트

`True-45deg-View-5Concepts`의 **02번 아이소메트릭 액션 2D(3.2등신 · 하데스/배스천 감성)**를 `SW`(좌전방) 1:1 마스터로 고정해 제작한 **45° 탑다운 8방향 세트**입니다.
이리스 왼쪽 관자놀이의 **파란 네잎꽃 핀·줄무늬 리본 비대칭**을 보존하기 위해 반대 방향을 단순 좌우 반전하지 않고 각 방향을 독립 제작했습니다.

## 파일 구성
- **통합 4×2 8방향 시트**: `Iris_IsoARPG_45deg_8Dir.png` (`2048 × 1152 px`, 셀 `512 × 576 px`, 행0=`S·SE·E·NE`, 행1=`N·NW·W·SW`)
- **개별 투명 PNG**: `Sprites/Iris_IsoARPG_45deg_{s,se,e,ne,n,nw,w,sw}.png` (발 피벗 `(256, 512)`, `Normalized Pivot = (0.5, 0.111111)`)
- **미리보기 & 인터랙티브 테스트**: `Preview-IsoARPG-8Dir-Sheet.jpg`, `Preview-IsoARPG-8Dir-Arena.jpg`, `index.html`

## Unity 임포트 기준
- `Texture Type = Sprite (2D and UI)`, `Filter Mode = Bilinear`, `Compression = None` (또는 High Quality), `Normalized Pivot = (0.5, 0.111111)`
