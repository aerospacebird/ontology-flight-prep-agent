# Week 4 실행 완료 요약 (진격)

## 산출물
- `agent/flight_prep_agent_v4.py` – 통합 메인
- `ui/app.py` – 연료/제약 반영 UI
- `README.md` – 실행 가이드
- `docs/week4_plan.md`, `week4_retrospective.md`

## 실행 명령
```bash
# 에이전트
cd agent && python flight_prep_agent_v4.py

# UI
streamlit run ui/app.py

# 테스트
python -m pytest tests/ -v
```

## E2E 결과 요약
- 실시간 METAR 수신
- NOTAM 8건 반영
- 연료 추정 + 여유 검사
- Ontology Constraints 적용 → No-Go 등 권고 생성

**Week 4 목표 달성. 진격 완료.**
