# AeroPrep – Ontology-Native Flight Preparation Agent

[![Status](https://img.shields.io/badge/status-prototype-orange)]()
[![Tests](https://img.shields.io/badge/tests-14_passed-brightgreen)]()
[![License](https://img.shields.io/badge/license-MIT-blue)]()

생성형 AI + **Ontology 제약**으로 항공 **비행준비(Pre-flight briefing)** 를 지원하는 프로토타입입니다.  
5주 스프린트로 온톨로지 → 에이전트 런타임 → UI → PoC/피치 자료까지 구축했습니다.

> ⚠️ **운항 결정용 아님.** 최종 권한은 기장(Pilot-in-Command)에게 있습니다.  
> 기상·NOTAM·연료 수치는 데모/학습 목적이며 실제 AFM·공식 NOTAM 소스로 재확인해야 합니다.

## Features (v4)

- 실시간 METAR (NOAA Aviation Weather Center, API 키 불필요)
- NOTAM 샘플 + 조회 인터페이스
- 기종별 간이 연료 추정 및 여유 검사
- Ontology Constraints: High NOTAM, IMSAFE, IFR, Fuel, **AlternateRequired**
- LangGraph 파이프라인 + Streamlit UI
- pytest 14개

## Quick Start

```bash
git clone <this-repo>
cd <repo>
pip install -r requirements.txt

# Console agent
python agent/flight_prep_agent_v4.py

# Web UI
streamlit run ui/app.py

# Tests
python -m pytest tests/ -v

# One-shot demo
bash scripts/run_demo.sh
```

## Repository Layout

```
agent/           # weather, notam, performance, constraints, v2–v4 agents
ontology/        # OWL Turtle domain ontology
ui/              # Streamlit app
data/            # sample METAR/NOTAM JSON
tests/           # pytest
docs/            # 5-week journey, architecture, PoC, pitch, outreach
scripts/         # run_demo, neo4j cypher, docker verify
Dockerfile / docker-compose.yml
```

## Architecture

See [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) and [docs/JOURNEY_5WEEKS.md](docs/JOURNEY_5WEEKS.md).

```
User → Agent (LangGraph) → Tools (Weather/NOTAM/Fuel)
                         → Constraint Engine (Ontology rules)
                         → Briefing + Go / Conditional / No-Go
```

## Startup / PoC Materials

| Doc | Purpose |
|-----|---------|
| [docs/poc_one_pager.md](docs/poc_one_pager.md) | PoC proposal |
| [docs/pitch_deck_slides.md](docs/pitch_deck_slides.md) | Pitch slides |
| [docs/outreach_messages.md](docs/outreach_messages.md) | Outreach templates |
| [docs/ontology_constraints_mapping.md](docs/ontology_constraints_mapping.md) | Rule mapping |

## Docker (optional)

```bash
docker build -t aeroprep:v4 .
docker run --rm -p 8501:8501 aeroprep:v4
# or: docker compose up --build
```

## Roadmap (next)

- Live NOTAM API when credentials available
- MEL performance impact rules
- Airline SOP mapping PoC
- Domain expert interviews

## License

MIT – see [LICENSE](LICENSE). Not for operational flight use.
