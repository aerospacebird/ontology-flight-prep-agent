# 5주 개발 여정 요약

Ontology 기반 AI Agents → 항공 비행준비 에이전트 → 스타트업 프로토타입까지의 기록입니다.

## Week 1 – 기반
- Aviation Flight Prep Ontology (OWL Turtle)
- LangGraph MVP, 샘플 기상/NOTAM
- 프로젝트 구조, Neo4j Cypher 스케치

## Week 2 – 신뢰성
- NOAA 실시간 METAR (`weather_client`)
- Ontology Constraints 엔진
- Streamlit UI, 로깅/Fallback

## Week 3 – 모듈화
- `notam_client`, enriched NOTAM samples
- `performance` 연료 추정
- pytest (constraints / notam / performance)
- Ontology↔Constraint 매핑 문서

## Week 4 – 통합 제품
- **flight_prep_agent_v4** 통합 파이프라인
- UI 연료·제약 표시
- README, run_demo.sh

## Week 5 – 사업·확장
- Ontology 확장 (MEL, Alternate, Contingency…)
- PoC One-Pager, 피치 메시지/슬라이드
- Docker 골격, 전문가 인터뷰 런북

## 추가 진격
- AlternateRequired 규칙 코드화
- 인터뷰 시뮬레이션 반영
- 아웃리치 템플릿, 피치덱 14장
- docker-compose + verify 스크립트

## 현재 상태
- 테스트: 14 passed
- 데모: 콘솔 v4 + Streamlit
- 문서: 기술 + PoC + 피치 + 아웃리치 완비
