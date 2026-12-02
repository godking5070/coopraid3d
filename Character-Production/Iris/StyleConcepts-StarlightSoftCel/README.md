# 이리스(Iris) · 스타라이트 소프트 셀 HD · 0° 수평 정면 5종 디자인 컨셉

확정된 아스텔라 캐릭터 아트 방향(**스타라이트 소프트 셀 HD · 2.5~2.8등신 중심 SD · 0° 완전 수평 정면 뷰**)을 기준으로, 비율·외곽선 굵기·표정·전장 가독성 차이를 직접 비교할 수 있도록 구성한 5종 컨셉 팩입니다.

- **원본 레퍼런스**: `../Reference/Iris_Concept_UserReference.png`
- **ASF 처리 파이프라인**: `master_still.py pad --class hero --facing front --key green --matte soft` (1024×1024 마스터 패딩 + `forge_matte` 소프트 매트 키잉) → `512×576 RGBA` (발 피벗 `256, 512`, 표시 신장 `448px` 통일)
- **ASF 매트 QA 결과**: 5종 모두 `warnings: []`, `opaque_key_px: 0`, `outer_ring_spill_fraction: 0.0`, `enclosed_key_pockets: 0` 통과

## 5종 컨셉 구성

| 번호 | 파일 | 비율 | 핵심 특징 |
| --- | --- | --- | --- |
| 01 | `Sprites/01-velvet-pastel-sd.png` | 2.7등신 | **01. 벨벳 파스텔 소프트 셀** — 원본 컨셉아트와 가장 가까운 극세 코코아/네이비 색선과 포근한 파스텔 셀 음영. 온화한 미소, 정확히 6개 금단추(2x3). |
| 02 | `Sprites/02-chibi-starlight-cel.png` | 2.4등신 | **02. 컴팩트 치비 스타라이트** — 가장 아담하고 귀여운 2.4등신 치비 비율. 대형 청록 별 눈동자와 반짝이는 하이라이트, 활짝 웃는 표정. |
| 03 | `Sprites/03-arena-pop-action.png` | 2.6등신 | **03. 아레나 팝 액션 셀** — 어두운 석조 아레나와 붉은 보스 장판 위에서 돋보이는 딥네이비 이중 외곽선 + 내부 세선 + 풍성한 웨이브 실루엣. |
| 04 | `Sprites/04-clean-rig-modern.png` | 3.0등신 | **04. 클린 리깅 모던 셀** — 균일하고 깔끔한 얇은 색선과 뚜렷한 파츠 경계. 추후 12종 직업 양산 및 2D 애니메이션/리깅 변환 일관성에 최적. |
| 05 | `Sprites/05-airy-illust-pastel.png` | 3.3등신 | **05. 에어리 일러스트 소프트 셀** — 원본 컨셉아트의 길쭉하고 사랑스러운 비율을 0도 수평 뷰로 옮긴 3.3등신 슬림 SD. 맑고 밝은 파스텔 톤과 활짝 웃는 표정. |

## 프리뷰 및 뷰어

- 5종 비교 시트: `Preview-StarlightSoftCel-5Concepts-Sheet.jpg`
- 인게임 아레나 실배치 프리뷰: `Preview-StarlightSoftCel-5Concepts-Arena.jpg`
- 인터랙티브 비교 뷰어: `index.html` (다크/장판/밝은 배경 전환, 인게임 크기·얼굴 확대 지원)
- 메타데이터 및 QA 리포트: `manifest.json`
