# AeroPrep PoC One-Pager  
**Ontology-Native Flight Preparation Agent**

## 한 줄 요약
생성형 AI의 유연함 + Ontology 제약의 검증 가능성으로,  
조종사 비행준비를 **더 빠르고, 빠짐없고, 설명 가능하게** 만듭니다.

## 문제
- LLM 에이전트만으로는 할루시네이션·규제 리스크
- 기존 EFB/브리핑 도구는 파편화, 맥락 연결 부족
- 고위험 산업(항공)은 “그럴듯한 답”이 아니라 **근거 있는 권고**가 필요

## 솔루션
| 레이어 | 역할 |
|--------|------|
| Ontology | 비행·기상·NOTAM·연료·PAVE/IMSAFE의 의미·관계·제약 |
| Agent Runtime | 계획 → 제약 검증 → 브리핑/권고 |
| Tools | 실시간 METAR, NOTAM, 연료 추정 |

**결과물**: Go / Conditional / No-Go + 적용된 제약 목록 + 브리핑 문장

## 현재 프로토타입 (v4)
- 실시간 METAR (NOAA)
- NOTAM 샘플 + 조회 인터페이스
- 연료 간이 추정 + 여유 검사
- Ontology Constraints 5+ 규칙
- Streamlit UI + 콘솔
- pytest 11개 통과

## PoC 범위 (4~6주 제안)
1. 고객 SOP/체크리스트 일부 온톨로지 반영
2. 실제 노선 2~3개 시나리오 브리핑
3. 조종사/디스패처 5명 피드백
4. 할루시네이션·누락 항목 전후 비교 리포트

## 성공 지표 (예시)
- 브리핑 준비 시간 감소
- 누락 NOTAM/기상 항목 감소
- “근거를 이해했다” 주관 점수
- No-Go/Conditional 권고의 수용 가능성

## 왜 지금인가
Agentic AI 확산 + 규제·안전 요구 증가.  
**Ontology-Native**가 고위험 도메인 진입의 차별점.

## 다음 액션
데모(15분) → 시나리오 합의 → PoC 킥오프

---
*데모·운영 결정용 아님. 최종 권한은 기장(PIC).*
