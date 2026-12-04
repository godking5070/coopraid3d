# 수호기사(Guardian Knight) · 인게임 앞모습 대기(Idle) 2D 리소스 팩

5번 방향(**2.7등신 하이엔드 SD 스파인 2D**)의 **수호기사(맨 앞 캐릭터)**를 실제 게임플레이에 바로 투입할 수 있도록 **투명 배경(RGBA PNG)**으로 추출·정규화하고, 발을 지면에 고정한 **8프레임 호흡 대기 애니메이션 시트**까지 구성한 인게임 리소스 팩입니다.

## 파일 구성

| 파일 | 규격 | 용도 |
| :--- | :--- | :--- |
| `Guardian_SD_Front_Idle.png` | `512 × 576` RGBA | 단일 앞모습 정면 대기 원본 스프라이트 (바닥 그림자 미포함) |
| `Guardian_SD_Front_Idle_8F_Sheet.png` | `4096 × 576` RGBA (`8×1`) | 8프레임 앞모습 대기 루프 스프라이트 시트 (10 FPS, 0.8초 주기) |
| `Frames/Guardian_Idle_01.png` ~ `08.png` | `512 × 576` RGBA | 개별 프레임 8장 |
| `Preview-Guardian-Front-Idle-Anim.gif` | `420 × 480` GIF | 브라우저/GitHub에서 바로 재생되는 대기 애니메이션 미리보기 |
| `Preview-Guardian-Front-Idle-QA.png` | `2048 × 632` PNG | 투명 체커보드·피벗·어두운 전장·붉은 장판·인게임 축소 시인성 QA |
| `manifest.json` | JSON | Unity 임포트 설정·피벗·알파 QA·SHA-256 해시 |

## Unity 적용 기준

- **Texture Type**: `Sprite (2D and UI)`
- **Sprite Mode**: 단일은 `Single`, 시트(`Guardian_SD_Front_Idle_8F_Sheet.png`)는 `Multiple` → `Grid By Cell Size (512 × 576)` (8열 × 1행)
- **Pivot**: `Custom` → `(0.5, 0.111111)` (픽셀 기준 `256, 512`, 양 발 사이 바닥 중심)
- **Pixels Per Unit**: `192` (권장 기준, 전장 스케일에 맞게 조정 가능)
- **Filter Mode**: `Bilinear` · **Alpha Is Transparency**: `On` · **Compression**: `None`
- **Animator**: `Guardian_Idle_01`~`08` · `Sample Rate: 10` · `Loop Time: On`
- 바닥 그림자는 엔진에서 별도 타원/링으로 그려야 하므로 스프라이트 내부에는 굽지 않았습니다.
