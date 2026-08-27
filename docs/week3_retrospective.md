# Week 3 회고 (Retrospective)

**기간**: 2026-08-26  
**목표**: NOTAM 강화, 연료/성능 모듈, 단위 테스트, 온톨로지-제약 매핑, 인터뷰 준비

## 완료 항목

### Day 1: NOTAM ✅
- `agent/notam_client.py` – 공항/항로 NOTAM 조회 인터페이스
- `data/sample_notams_enriched.json` – 8건으로 확장 (Runway, ILS, Bird, Crane, GPS 등)
- 실제 무료 공개 NOTAM API는 제한적 → 샘플 + 향후 키 연동 골격 유지

### Day 2: 연료/성능 ✅
- `agent/performance.py` – 기종별 휴리스틱 연료 추정 + 여유 검사
- A321/A320/B738 프로파일 (프로토타입용, 운영 사용 금지 명시)

### Day 3: 단위 테스트 ✅
- `tests/test_constraints.py`
- `tests/test_performance.py`
- `tests/test_notam_client.py`
- **결과: 11 passed**

### Day 4: 문서화 + 인터뷰 ✅
- `docs/ontology_constraints_mapping.md` – 온톨로지 클래스 ↔ 제약 규칙 매핑
- 기존 `domain_expert_interview_questions.md` 유지 (실행 체크리스트로 활용)

### Day 5: 통합 검증 + 회고 ✅
- 모듈 단독 테스트 통과
- Week 3 회고 및 Week 4 방향 정리

## 잘된 점
- pytest 11개 전부 통과 → 회귀 방지 기반 확보
- 제약 엔진과 온톨로지 문서가 연결되어 설명 가능성 강화
- NOTAM/연료 모듈이 에이전트에 쉽게 붙일 수 있는 형태로 분리

## 개선점 / 남은 일
- `flight_prep_agent_v3`에 notam_client + performance 완전 통합 (다음 스프린트)
- 실제 NOTAM API 키 확보 시 live 경로 활성화
- 성능 수치는 AFM이 아님을 UI/브리핑에 더 명확히 표시
- 도메인 전문가 실제 인터뷰 일정 잡기

## Week 4 우선순위 (제안)
1. v3 에이전트에 notam_client + performance 통합 → v4
2. Streamlit UI에 연료 추정/여유 표시 추가
3. 도메인 전문가 1차 인터뷰 진행 및 피드백 반영
4. 간단한 README / 실행 가이드 정리
5. (선택) Docker Compose 또는 배포 스크립트

## 메트릭
- 신규 모듈: notam_client, performance
- 테스트: 11 passed
- 온톨로지 매핑 문서: 완료
- 샘플 NOTAM: 8건
