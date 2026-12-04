# 수호기사(Guardian Knight) · 인게임 뒷모습 대기(Back Idle) 2D 리소스 팩

앞모습 대기(`Character-Production/Guardian-SD-Front-Idle/Guardian_SD_Front_Idle.png`)와 **그림체·2.7등신 비율·정수리/어깨/발바닥 높이·발 피벗(`256, 512`)을 픽셀 단위로 맞춘 뒷모습 대기(`↑ N`) 투명 RGBA 인게임 리소스 팩**입니다.

- **좌우 장비 정합성**: 앞모습 기준 좌우 반전을 정확히 반영(머리 리본 우측 · 오른손 검 우측 · 왼팔 방패 및 스트랩 좌측)
- **알파 QA**: 크로마키 잔여(opaque key-spill) `0 px`

## 파일 구성

| 파일 | 규격 | 용도 |
| :--- | :--- | :--- |
| `Guardian_SD_Back_Idle.png` | `512 × 576` RGBA | 단일 뒷모습 대기 원본 스프라이트 (바닥 그림자 미포함) |
| `Guardian_SD_Back_Idle_8F_Sheet.png` | `4096 × 576` RGBA (`8×1`) | 8프레임 뒷모습 대기 루프 스프라이트 시트 (10 FPS, 0.8초 주기) |
| `Frames/Guardian_Back_Idle_01.png` ~ `08.png` | `512 × 576` RGBA | 개별 프레임 8장 |
| `Preview-Guardian-FrontBack-Idle-Anim.gif` | `764 × 496` GIF | **앞모습 + 뒷모습 동시 재생 비교 GIF** |
| `Preview-Guardian-Back-Idle-Anim.gif` | `420 × 480` GIF | 뒷모습 단독 대기 루프 GIF |
| `Preview-Guardian-Back-Idle-QA.png` | `2048 × 632` PNG | 앞/뒤 높이 정렬선·투명 체커보드·붉은 장판·50%/32% 축소 시인성 QA |
| `manifest.json` | JSON | Unity 임포트 설정·피벗·알파 QA·SHA-256 해시 |

## Unity 적용 기준 (앞모습과 동일)

- **셀 크기**: `512 × 576` RGBA (`Multiple` → `Grid By Cell Size 512 × 576`, 8열 × 1행)
- **피벗**: `Custom (0.5, 0.111111)` (픽셀 `256, 512`, 양 발 사이 바닥 중심)
- **Pixels Per Unit**: `192` · **Filter Mode**: `Bilinear` · **Alpha Is Transparency**: `On` · **Compression**: `None`
- **Animator**: `Guardian_Back_Idle_01`~`08` · `Sample Rate: 10` · `Loop Time: On`
