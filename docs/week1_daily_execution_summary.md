# Week 1 일자별 실행 완료 요약

## Day 1 (월) - 완료
- [x] 프로젝트 폴더 구조 생성: ontology/, agent/, data/, ui/, docs/, scripts/
- [x] Protégé용 Turtle 온톨로지 파일 작성 및 확장 (핵심 + Runway, MEL, Fuel 등)
- [x] ontology/README.md 작성

**산출물**:
- ontology/aviation_flight_prep.ttl
- ontology/README.md

## Day 2 (화) - 완료
- [x] Neo4j 임포트용 Cypher 스크립트 작성
- [x] 샘플 노드/관계 정의
- [x] 유용한 쿼리 예시 포함

**산출물**:
- scripts/neo4j_import_cypher.cypher

## Day 3 (수) - 완료
- [x] LangGraph 에이전트 코드 골격 완성 및 파일화
- [x] Tool 정의 (query_ontology, load_sample_*)
- [x] Mock 모드 지원 (API 키 없어도 실행 가능)

**산출물**:
- agent/flight_prep_agent_v2.py

## Day 4 (목) - 완료
- [x] 샘플 기상 데이터 JSON 작성
- [x] 샘플 NOTAM 5건 JSON 작성

**산출물**:
- data/sample_weather.json
- data/sample_notams.json

## Day 5 (금) - 완료
- [x] 전체 파이프라인 통합 (코드에 반영)
- [x] 도메인 전문가 인터뷰 질문지 작성
- [x] 주간 회고 문서 작성
- [x] 실행 요약 문서 작성

**산출물**:
- docs/domain_expert_interview_questions.md
- docs/week1_retrospective.md
- docs/week1_daily_execution_summary.md

## 전체 상태
Week 1 목표 달성.  
프로토타입은 Mock 모드로 즉시 실행 가능하며, 실제 LLM/API 연동은 Week 2에서 진행.
