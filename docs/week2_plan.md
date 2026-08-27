# Week 2 실행 계획 (2026-08-25 ~ )

## 목표
- 실제 기상 데이터 연동
- 사용자 친화적 UI (Streamlit)
- 온톨로지 제약 조건 코드화
- 안정성 강화 (로깅 + 에러 핸들링)

## 일자별 계획

### Day 1-2: 기상 API + 인프라
- [ ] NOAA Aviation Weather Center API 클라이언트 작성
- [ ] 기존 에이전트에 실시간 기상 연동 (실패 시 샘플 데이터 fallback)
- [ ] 로깅 모듈 추가
- [ ] 기본 에러 핸들링

### Day 3: Streamlit UI
- [ ] 비행 정보 입력 폼
- [ ] 브리핑 결과 표시
- [ ] 위험 점수 시각화

### Day 4: 온톨로지 제약 엔진
- [ ] High severity NOTAM → 강제 Alternate 또는 No-Go 규칙
- [ ] IMSAFE 미입력 시 Conditional 강제
- [ ] 연료 여유 부족 시 경고

### Day 5: 통합 + 회고
- [ ] End-to-End 테스트
- [ ] Week 2 회고 작성
- [ ] Week 3 우선순위 정의

## 성공 기준
- 실제 METAR를 가져와서 브리핑에 반영
- 브라우저에서 동작하는 UI
- 제약 조건이 위험 점수에 실제로 영향을 줌
