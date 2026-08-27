// Neo4j Import Script for Aviation Flight Prep Ontology
// Week 1 Day 2

// 제약 조건
CREATE CONSTRAINT flight_id IF NOT EXISTS FOR (f:Flight) REQUIRE f.flightId IS UNIQUE;
CREATE CONSTRAINT aircraft_reg IF NOT EXISTS FOR (a:Aircraft) REQUIRE a.registration IS UNIQUE;
CREATE CONSTRAINT airport_icao IF NOT EXISTS FOR (ap:Airport) REQUIRE ap.icaoCode IS UNIQUE;

// 샘플 노드 생성
CREATE (f:Flight {
  flightId: "KE123",
  etd: datetime("2026-08-26T08:00:00Z"),
  eta: datetime("2026-08-26T10:30:00Z"),
  status: "Planned"
})

CREATE (a:Aircraft {
  registration: "HL8212",
  aircraftType: "A321",
  maxTakeoffWeight: 89000
})

CREATE (p:Pilot {
  name: "Kim Captain",
  role: "PF",
  license: "ATPL"
})

CREATE (dep:Airport {icaoCode: "RKSI", name: "Incheon International"})
CREATE (arr:Airport {icaoCode: "RJTT", name: "Tokyo Haneda"})

CREATE (w:WeatherCondition {
  metar: "RKSI 260800Z 27012KT 9999 FEW030 22/15 Q1013",
  taf: "TAF RKSI 260500Z 2606/2712 27010KT 9999 SCT030",
  icingRisk: "Low",
  turbulenceRisk: "None"
})

CREATE (n:NOTAM {
  notamId: "A1234/26",
  notamText: "RWY 15L/33R CLOSED DUE TO MAINTENANCE 260800/261200",
  affects: "Runway"
})

CREATE (r:RiskAssessment {
  overallRiskScore: 35,
  recommendation: "Go",
  reasoning: "Weather good, one runway closed but alternate available"
})

CREATE (b:Briefing {
  version: "1.0",
  generatedAt: datetime()
})

// 관계 생성
CREATE (f)-[:HAS_AIRCRAFT]->(a)
CREATE (f)-[:HAS_PILOT]->(p)
CREATE (f)-[:DEPARTS_FROM]->(dep)
CREATE (f)-[:ARRIVES_AT]->(arr)
CREATE (f)-[:HAS_WEATHER]->(w)
CREATE (f)-[:AFFECTED_BY]->(n)
CREATE (f)-[:HAS_RISK_ASSESSMENT]->(r)
CREATE (f)-[:HAS_BRIEFING]->(b)
CREATE (dep)-[:HAS_RUNWAY]->(:Runway {runwayId: "15L/33R", status: "Closed"})
CREATE (dep)-[:HAS_RUNWAY]->(:Runway {runwayId: "15R/33L", status: "Open"})

// 유용한 쿼리 예시
// 1. 특정 비행의 전체 컨텍스트
// MATCH (f:Flight {flightId: "KE123"})-[r]->(n) RETURN f, r, n

// 2. 위험에 영향을 주는 NOTAM
// MATCH (f:Flight)-[:AFFECTED_BY]->(n:NOTAM) RETURN f.flightId, n.notamText

// 3. Go 추천인 비행만
// MATCH (f:Flight)-[:HAS_RISK_ASSESSMENT]->(r:RiskAssessment)
// WHERE r.recommendation = "Go" RETURN f, r
