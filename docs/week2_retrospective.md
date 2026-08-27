# Week 2 회고 (Retrospective)

**기간**: 2026-08-25 ~ 2026-08-26  
**목표**: 실제 기상 연동, Streamlit UI, Ontology 제약 엔진, 로깅/에러 핸들링, 통합 테스트

## 일자별 실행 결과

### Day 1-2: 기상 API + 인프라 ✅
- [x] NOAA Aviation Weather Center API 클라이언트 (`weather_client.py`)
- [x] 실시간 METAR 조회 성공 (RKSI, RJTT 등)
- [x] API 실패 시 샘플 데이터 Fallback
- [x] 중앙 로깅 모듈 (`logging_config.py`)
- [x] 기본 에러 핸들링 (try/except + errors 리스트)

### Day 3: Streamlit UI ✅
- [x] 비행 정보 입력 폼
- [x] 브리핑 결과 표시
- [x] 위험 점수 시각화 + 권고 색상 표시
- [x] v3 에이전트와 완전 연동

### Day 4: 온톨로지 제약 엔진 ✅
- [x] High severity Runway NOTAM → 점수 +30, Conditional/No-Go
- [x] IMSAFE 미완료 → Conditional 강제
- [x] IFR/LIFR/MVFR 기상 가산
- [x] 연료 여유 5% 미만 경고 (InsufficientFuelMargin)
- [x] 점수 기반 최종 권고 조정

### Day 5: 통합 + 회고 ✅
- [x] End-to-End 테스트 성공 (실시간 기상 + 제약 → No-Go 예시)
- [x] `flight_prep_agent_v3.py` 통합 버전 완성
- [x] Week 2 회고 작성
- [x] Week 3 우선순위 정의

## 잘된 점 (Went Well)
- 실시간 METAR가 안정적으로 동작 (키 없는 공식 API)
- Ontology Constraints가 위험 점수와 권고에 실제로 반영됨
- Fallback 덕분에 API 장애에도 데모 가능
- 로깅이 파이프라인 추적을 쉽게 만듦
- UI와 콘솔 에이전트 모두 동일 로직 사용

## 개선이 필요한 점 (To Improve)
- NOTAM은 아직 샘플 데이터 (실제 NOTAM API 연동 필요)
- 연료/성능 계산은 플레이스홀더 수준
- Streamlit은 로컬 실행만 검증 (배포/인증 없음)
- 단위 테스트 코드 부재
- LLM 기반 자연어 브리핑 고도화는 선택적으로 유지

## 테스트 결과 예시 (2026-08-26)
- 입력: KE123 / RKSI → RJTT / A321 / IMSAFE=False
- 실시간 METAR 수신 성공
- High Runway NOTAM + IMSAFE 미완료 → score=86, **No-Go**
- Constraints: HighRunwayNOTAM, IMSAFE_Required

## Week 3 우선순위 (제안)
1. 실제 NOTAM 데이터 소스 조사 및 연동 (또는 더 풍부한 샘플)
2. 간단한 단위 테스트 (pytest) 추가
3. 연료/성능 간이 계산 모듈
4. 도메인 전문가 인터뷰 진행 (질문지 이미 존재)
5. 온톨로지(Turtle)와 제약 엔진의 매핑 문서화
6. (선택) Docker화 또는 간단한 배포 스크립트

## 메트릭
- 실시간 기상 연동: 성공
- Ontology 제약 규칙: 5개
- 통합 에이전트 버전: v3
- UI: Streamlit 동작
- E2E 테스트: Pass
