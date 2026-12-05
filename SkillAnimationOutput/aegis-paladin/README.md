# 이지스 팔라딘 (`aegis-paladin` · 수호기사) 통합 2D 애니메이션 미리보기

> **전체 7 / 7 최종 승인 완료** (`캐릭터 본체 4종` + `스킬 VFX 3종`, `Asset Reviewer AI` + `Animation Reviewer AI` + SHA-256 봉인)  
> 로컬 인터랙티브 뷰어(배경 전환 · 붉은 장판 시인성 · 프레임 탐색 · 캐릭터+VFX 합성 시뮬레이터): [`index.html`](./index.html)

---

## 1. 확정 기준 캐릭터 시안 (원화 → HD-2D 픽셀아트)

| 실제 원화 (`01_guardian.png`) | 확정 HD-2D 기준 시안 (4안) | 인게임 투명 RGBA 마스터 (128→256px) |
|---|---|---|
| ![원화](./character-concepts/01_guardian_canonical_ref.png) | ![HD-2D 기준 시안](./character-concepts/concept_d_aegis_canonical_hd2d.png) | ![RGBA 마스터](./character-concepts/concept_d_aegis_canonical_hd2d_256_rgba.png) |

---

## 2. 캐릭터 본체 애니메이션 (4종 · HD-2D 픽셀아트)

| 모션 | 리소스 검토 | 동작 검토 | 애니메이션 (GIF) |
|---|---:|---:|---|
| **`idle` 전투 대기**<br>8 FPS · 루프 | **96 / 100** | **96 / 100** | ![idle](./character-animations/idle/preview.gif) |
| **`walk` 전투 이동**<br>10 FPS · 루프 | **98 / 100** | **94 / 100** | ![walk](./character-animations/walk/preview.gif) |
| **`attack_g1` 섬광 베기 공격**<br>14 FPS · 원샷 | **92 / 100** | **94 / 100** | ![attack_g1](./character-animations/attack_g1/preview.gif) |
| **`guard_r` 방패 수호·시전**<br>12 FPS · 원샷 | **98 / 100** | **96 / 100** | ![guard_r](./character-animations/guard_r/preview.gif) |

---

## 3. 스킬 이펙트(VFX) 애니메이션 (3종)

| 스킬 | 리소스 검토 | 동작 검토 | 애니메이션 (GIF) |
|---|---:|---:|---|
| **`g1` 섬광 베기**<br>근접 3m 전방 검격 슬래시 | **97 / 100** | **96 / 100** | ![g1 섬광 베기](./g1/preview.gif) |
| **`r_bulwark` 여명의 성채**<br>지상 반경 2m 수호 문양 | **96 / 100** | **96 / 100** | ![r_bulwark 여명의 성채](./r_bulwark/preview.gif) |
| **`v` 첫 번째 아침의 성역**<br>광역 빛기둥 + 파티 보호막 | **94 / 100** | **95 / 100** | ![v 첫 번째 아침의 성역](./v/preview.gif) |
