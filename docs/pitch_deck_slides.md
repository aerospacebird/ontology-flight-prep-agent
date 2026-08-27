# AeroPrep 피치덱 슬라이드 초안 (확장)

## 1. Title
AeroPrep  
Ontology-Native Flight Preparation Agent  
“AI가 말해도, 제약이 검증한다”

## 2. Problem
- LLM 에이전트: 유연하지만 할루시네이션·설명 부족
- 기존 항공 툴: 안전 지향이나 파편화·맥락 연결 약함
- 결과: 고위험 현장에서는 도입 불가 또는 보조에 그침

## 3. Insight
고위험 AI의 병목은 모델 크기가 아니라 **공유된 세계 모델(온톨로지)과 실행 시 제약**이다.

## 4. Solution
Ontology-Native Agent Platform  
1) Domain Ontology  2) Constraint Engine  3) Agent Runtime  4) Tools (Weather/NOTAM/Fuel)

## 5. Product – AeroPrep
입력: 편명·구간·기종·IMSAFE  
출력: 브리핑 + 위험 점수 + Go/Conditional/No-Go + **적용된 제약 목록**

## 6. Demo Snapshot
KE123 RKSI→RJTT  
실시간 METAR → NOTAM → 연료 여유 → AlternateRequired/IMSAFE 등 제약 → 권고

## 7. Why Ontology
- 동일 질문에 동일 의미
- 규제·감사에 남는 근거
- Physical AI·다중 에이전트로 확장 가능한 공통 언어

## 8. Market
1차: 항공 훈련·소형 항공사·운항통제  
확장: 제조·에너지 등 고위험 운영

## 9. Business Model
SaaS + Domain Pack(항공) + PoC/구축

## 10. Traction
- v4 프로토타입 동작
- pytest 커버리지 (제약/연료/NOTAM)
- PoC One-Pager·아웃리치 메시지 준비

## 11. Competition
Palantir급 플랫폼: 무겁고 고가  
순수 LLM Agent: 신뢰 부족  
→ Vertical + Ontology-Native 로 틈새

## 12. Team (플레이스홀더)
Ontology/Agent Architecture + 항공 도메인 자문

## 13. The Ask
시드: 제품화, 초기 PoC 2~3곳, 도메인·엔지니어링 채용

## 14. Vision
생성형 AI와 Physical AI가 같은 Ontology 위에서 안전하게 공존하는 운영 시스템
