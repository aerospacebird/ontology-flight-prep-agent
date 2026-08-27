# 온톨로지 ↔ 제약 엔진 매핑 (Week 3)

이 문서는 `ontology/aviation_flight_prep.ttl`의 개념과  
`agent/constraints.py` 규칙이 어떻게 대응하는지 정리합니다.

## 클래스 → 규칙 매핑

| Ontology Class / Property | Constraint Rule | 코드 식별자 | 효과 |
|---------------------------|-----------------|-------------|------|
| NOTAM + affects Runway + High severity | High severity runway NOTAM | `HighRunwayNOTAM` | score +30, Conditional 이상 |
| Pilot + satisfiesIMSAFE | IMSAFE 미완료 시 | `IMSAFE_Required` | Conditional 강제, score ≥ 40 |
| WeatherCondition / fltCat IFR·LIFR | 악기상 | `{leg}_IFR` | score +20 |
| WeatherCondition / fltCat MVFR | 경계 기상 | `{leg}_MVFR` | score +8 |
| Fuel (fuelOnBoard vs requiredFuel) | 여유 5% 미만 | `InsufficientFuelMargin` | score +25, Conditional |
| RiskAssessment.overallRiskScore | 점수 임계값 | (최종 조정) | ≥75 No-Go, ≥45 Conditional |

## 권장 확장 (Week 4+)
- MELItem 존재 시 성능 제한 반영
- AlternateAirport 필수 여부 (목적지 기상/NOTAM 기반)
- SID/STAR availability와 NOTAM 연계
- SHACL로 일부 제약을 온톨로지 레벨에서 표현

## 구현 원칙
1. 온톨로지는 **의미와 관계**를 정의
2. 제약 엔진은 **실행 시점 규칙**을 적용
3. 모든 적용된 규칙은 `appliedConstraints`에 기록 → 설명 가능성 확보

## Week 5 온톨로지 확장 대응

| 신규/강조 개념 | 현재 코드 상태 | 다음 구현 |
|----------------|----------------|-----------|
| MELItem, melRestricts | 클래스만 존재 | MEL 입력 시 성능 제한 점수 가산 |
| AlternateAirport, requiresAlternate, alternateRequired | 클래스/프로퍼티 | 목적지 High NOTAM/IFR 시 Alternate 필수 권고 |
| ContingencyPlan, GoAroundProcedure | 클래스만 | 브리핑 섹션 자동 포함 |
| minFuelAlternate | 데이터 프로퍼티 | 연료 모듈에 alternate fuel 항 추가 |


## AlternateRequired (Week 6 push)
| Ontology | Rule ID | Trigger | Effect |
|----------|---------|---------|--------|
| AlternateAirport / requiresAlternate / alternateRequired | AlternateRequired | 도착지 High Runway NOTAM 또는 arrival IFR/LIFR | score +15, Conditional 이상, 브리핑에 Alternate 필요 YES |
