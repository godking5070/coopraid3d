# 수호기사(Guardian Knight) · 인게임 전면/후면 공격(Attack) 2D 리소스 팩

수호기사 앞모습 대기(`Guardian-SD-Front-Idle`) 및 뒷모습 대기(`Guardian-SD-Back-Idle`)와 **동일한 5번 2.7등신 하이엔드 SD 그림체·캐릭터 신장(`446 px`, `PPU 192`)·발 피벗 정렬**을 유지한 **전면(`↓ S`) · 후면(`↑ N`) 기본 검격 공격 투명 RGBA 리소스 팩**입니다.

- **넉넉한 액션 셀 규격**: 위로 치켜든 검과 넓은 금빛 참격 이펙트가 잘리지 않도록 `640 × 640` RGBA 셀, 발 피벗 `(320, 560)` (`Unity (0.5, 0.125)`)으로 정규화했습니다.
- **Idle ↔ Attack 무이질감 전환**: `PPU 192`와 캐릭터 신장(`446 px`)이 대기 스프라이트(`512 × 576`, 피벗 `0.5, 0.111111`)와 동일하므로 Unity Animator에서 Idle → Attack 전환 시 크기 튐·발 위치 밀림이 발생하지 않습니다.
- **알파 QA**: 전면/후면 모두 크로마키 잔여(opaque key-spill) `0 px`, 연결 성분 분리로 칼끝·검기 누락 0.

## 파일 구성

| 파일 | 규격 | 용도 |
| :--- | :--- | :--- |
| `Guardian_SD_Front_Attack_4F_Sheet.png` | `2560 × 640` RGBA (`4×1`) | 전면 공격 4프레임 스프라이트 시트 (`Idle → 예비 → 참격 → 후속`) |
| `Guardian_SD_Back_Attack_4F_Sheet.png` | `2560 × 640` RGBA (`4×1`) | 후면 공격 4프레임 스프라이트 시트 (`Idle → 예비 → 참격 → 후속`) |
| `Front-Frames/Guardian_SD_Front_Attack_01~04.png` | `640 × 640` RGBA | 전면 공격 개별 4프레임 |
| `Back-Frames/Guardian_SD_Back_Attack_01~04.png` | `640 × 640` RGBA | 후면 공격 개별 4프레임 |
| `Preview-Guardian-FrontBack-Attack-Anim.gif` | `844 × 488` GIF | **전면 + 후면 동시 공격 애니메이션 비교 GIF** |
| `Preview-Guardian-Front-Attack-Anim.gif` | `440 × 460` GIF | 전면 공격 단독 미리보기 GIF |
| `Preview-Guardian-Back-Attack-Anim.gif` | `440 × 460` GIF | 후면 공격 단독 미리보기 GIF |
| `Preview-Guardian-FrontBack-Attack-QA.png` | `1680 × 936` PNG | 전/후면 8프레임 체커보드 투명도·피벗·정렬선 QA 시트 |
| `manifest.json` | JSON | Unity 임포트 설정·프레임 권장 타이밍·알파 QA·SHA-256 해시 |

## Unity 적용 기준

- **Sprite Mode**: `Multiple` → `Grid By Cell Size (640 × 640)` (4열 × 1행)
- **Pivot**: `Custom (0.5, 0.125)` (픽셀 `320, 560` — 양 발 사이 지면 중심)
- **Pixels Per Unit**: `192` (Idle과 동일!) · **Filter Mode**: `Bilinear` · **Alpha Is Transparency**: `On` · **Compression**: `None`
- **권장 프레임 타이밍 (`Loop Time: Off`)**: `01_IdleEntry (60ms)` → `02_Windup (100ms)` → `03_Slash (150ms, 판정·히트스톱)` → `04_Recovery (120ms)` → Idle 복귀
