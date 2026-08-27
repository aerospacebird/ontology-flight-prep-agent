# Aviation Flight Preparation Ontology v0.1

## 개요
비행준비 AI 에이전트를 위한 핵심 온톨로지입니다.
Week 1 Day 1에서 확장 완료.

## 파일
- `aviation_flight_prep.ttl` : Turtle 형식 OWL 온톨로지

## Protégé에서 열기
1. Protégé 실행
2. Open → aviation_flight_prep.ttl 선택
3. Active Ontology 확인

## 주요 클래스 (총 20개+)
- Core: Flight, Aircraft, Pilot, Airport, WeatherCondition, NOTAM, RiskAssessment, Briefing, Action, IMSAFE, PAVE
- Expanded: Runway, MELItem, Fuel, PerformanceCalculation, AlternateAirport, SID, STAR, ApproachProcedure, ExternalPressure, ChecklistItem

## 다음 단계 (Day 2)
Neo4j로 이전 및 Cypher 쿼리 작성
