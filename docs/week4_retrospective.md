# Week 4 회고 – 진격 완료

**기간**: 2026-08-26  
**목표**: v4 통합, UI 고도화, README, E2E 검증

## 완료 항목

| 항목 | 상태 |
|------|------|
| notam_client + performance → 에이전트 통합 (v4) | ✅ |
| Streamlit UI 연료/제약 표시 | ✅ |
| README 및 실행 가이드 | ✅ |
| E2E 실행 (실시간 기상 + NOTAM + 연료 + 제약) | ✅ |
| 단위 테스트 유지 | ✅ (11 passed) |
| Week 4 회고 | ✅ |

## 잘된 점
- v4 한 파이프라인으로 기상·NOTAM·연료·제약·브리핑 모두 출력
- UI에서 연료 여유와 Ontology Constraints를 한눈에 확인
- README로 외부 재현 가능
- 테스트 회귀 없음

## 개선 여지
- High NOTAM이 여러 건일 때 제약 중복 기록 (의도에 따라 dedupe 가능)
- 연료 휴리스틱은 AFM이 아님을 UI/브리핑에 더 강조
- 실제 NOTAM API 키 연동은 비즈니스/계약 이슈로 보류

## Week 5+ 방향 (스타트업 관점)
1. 도메인 전문가 실제 인터뷰 및 피드백 반영
2. 항공사/비행학교 PoC 제안서
3. 온톨로지 확장 (MEL, Alternate 필수 조건)
4. 간단한 인증/멀티테넌시 검토
5. 피치덱 업데이트 (v4 데모 영상)

## 메트릭
- 에이전트 버전: **v4**
- 테스트: 11 passed
- 통합 모듈: weather, notam, performance, constraints
- 문서: README + 매핑 + 회고
