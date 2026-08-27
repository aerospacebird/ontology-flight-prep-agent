"""
Week 2 통합 버전: Flight Preparation Agent v3
- 실시간 기상 (NOAA)
- Ontology Constraints
- 로깅 + 에러 핸들링
- 샘플 NOTAM fallback
"""
from typing import TypedDict, Annotated, List, Dict, Any
from langgraph.graph import StateGraph, END
from langchain_core.messages import HumanMessage, AIMessage
import json
import logging
from pathlib import Path
from datetime import datetime, timezone

from logging_config import setup_logging
from weather_client import get_weather_for_flight, fetch_metar
from constraints import apply_ontology_constraints

setup_logging(level=logging.INFO)
logger = logging.getLogger("FlightPrepAgent")

ROOT = Path(__file__).parent.parent
DATA_DIR = ROOT / "data"


class FlightPrepState(TypedDict):
    messages: Annotated[List, lambda x, y: x + y]
    flight_info: dict
    weather_data: dict
    notam_data: list
    risk_assessment: dict
    briefing: str
    recommendation: str
    imsafe_completed: bool
    errors: list


def load_sample_notams() -> list:
    path = DATA_DIR / "sample_notams.json"
    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception as e:
        logger.error(f"Failed to load sample NOTAMs: {e}")
        return []


def load_sample_weather() -> dict:
    path = DATA_DIR / "sample_weather.json"
    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception as e:
        logger.error(f"Failed to load sample weather: {e}")
        return {}


def collect_info_node(state: FlightPrepState) -> dict:
    logger.info("Node: collect_info")
    info = state.get("flight_info") or {
        "flightId": "KE123",
        "departure": "RKSI",
        "arrival": "RJTT",
        "aircraft": "A321",
        "etd": datetime.now(timezone.utc).isoformat()
    }
    return {"flight_info": info, "errors": state.get("errors", [])}


def fetch_data_node(state: FlightPrepState) -> dict:
    logger.info("Node: fetch_data")
    errors = list(state.get("errors", []))
    flight = state.get("flight_info", {})
    dep = flight.get("departure", "RKSI")
    arr = flight.get("arrival", "RJTT")

    weather = {"departure": None, "arrival": None, "success": False, "source": "none"}

    try:
        live = get_weather_for_flight(dep, arr)
        if live.get("success"):
            weather = {
                "departure": live.get("departure"),
                "arrival": live.get("arrival"),
                "success": True,
                "source": "aviationweather.gov",
                "fetched_at": live.get("fetched_at")
            }
            logger.info(f"Live weather OK for {dep}/{arr}")
        else:
            raise RuntimeError("Live weather returned no data")
    except Exception as e:
        logger.warning(f"Live weather failed, using sample: {e}")
        errors.append(f"weather_fallback: {str(e)}")
        sample = load_sample_weather()
        weather = {
            "departure": {
                "icao": dep,
                "raw": sample.get("departure", {}).get("metar", "N/A"),
                "fltCat": "VFR",
                "source": "sample"
            },
            "arrival": {
                "icao": arr,
                "raw": sample.get("destination", {}).get("metar", "N/A"),
                "fltCat": "VFR",
                "source": "sample"
            },
            "success": False,
            "source": "sample_fallback"
        }

    notams = load_sample_notams()
    return {"weather_data": weather, "notam_data": notams, "errors": errors}


def risk_assessment_node(state: FlightPrepState) -> dict:
    logger.info("Node: risk_assessment")
    flight = state.get("flight_info", {})
    weather = state.get("weather_data", {})
    notams = state.get("notam_data", [])
    imsafe = state.get("imsafe_completed", False)

    # Base score from NOTAM severity
    score = 20
    risks = []
    for n in notams:
        sev = (n.get("severity") or "").lower()
        if sev == "high":
            score += 20
            risks.append(f"High NOTAM: {n.get('notamId')} - {n.get('notamText', '')[:50]}")
        elif sev == "medium":
            score += 8
            risks.append(f"Medium NOTAM: {n.get('notamId')}")

    base = {
        "overallRiskScore": score,
        "keyRisks": risks or ["No significant NOTAM risks"],
        "recommendation": "Go" if score < 40 else "Conditional",
        "reasoning": "Base PAVE evaluation from NOTAMs and weather"
    }

    # Apply ontology constraints
    final = apply_ontology_constraints(
        base, notams, weather, flight, imsafe_completed=imsafe
    )
    logger.info(f"Risk result: score={final['overallRiskScore']}, rec={final['recommendation']}")
    return {"risk_assessment": final}


def briefing_node(state: FlightPrepState) -> dict:
    logger.info("Node: generate_briefing")
    flight = state.get("flight_info", {})
    weather = state.get("weather_data", {})
    notams = state.get("notam_data", [])
    assessment = state.get("risk_assessment", {})
    imsafe = state.get("imsafe_completed", False)
    errors = state.get("errors", [])

    dep_wx = weather.get("departure") or {}
    arr_wx = weather.get("arrival") or {}

    briefing_lines = [
        "=== 비행준비 브리핑 (Ontology-Native Agent v3) ===",
        f"비행: {flight.get('flightId')} ({flight.get('departure')} → {flight.get('arrival')})",
        f"기체: {flight.get('aircraft')}",
        f"생성시각: {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M UTC')}",
        "",
        "1. 기상 요약",
        f"  - 출발 ({flight.get('departure')}): {dep_wx.get('raw', 'N/A')}",
        f"    카테고리: {dep_wx.get('fltCat', 'N/A')} | 출처: {dep_wx.get('source', weather.get('source'))}",
        f"  - 도착 ({flight.get('arrival')}): {arr_wx.get('raw', 'N/A')}",
        f"    카테고리: {arr_wx.get('fltCat', 'N/A')}",
        "",
        "2. NOTAM 영향",
    ]
    for n in notams[:5]:
        briefing_lines.append(f"  - [{n.get('severity')}] {n.get('notamId')}: {n.get('notamText')}")

    briefing_lines.extend([
        "",
        "3. 위험 평가 (PAVE + Ontology Constraints)",
        f"  - 종합 점수: {assessment.get('overallRiskScore')}/100",
        f"  - 권고: {assessment.get('recommendation')}",
        f"  - 적용된 제약: {', '.join(assessment.get('appliedConstraints', [])) or '없음'}",
        f"  - 주요 위험: {'; '.join(assessment.get('keyRisks', [])[:3])}",
        f"  - 근거: {assessment.get('reasoning', '')}",
        "",
        "4. 권고사항",
        "  - 최종 결정은 기장(Pilot-in-Command)의 권한입니다.",
        f"  - IMSAFE 자가점검: {'완료' if imsafe else '미완료 → Conditional 유지'}",
    ])
    if errors:
        briefing_lines.append(f"  - 시스템 참고: {'; '.join(errors)}")

    briefing = "\n".join(briefing_lines)
    return {
        "briefing": briefing,
        "recommendation": assessment.get("recommendation", "Conditional")
    }


def final_node(state: FlightPrepState) -> dict:
    logger.info("Node: final – pipeline complete")
    return {}


def build_graph():
    workflow = StateGraph(FlightPrepState)
    workflow.add_node("collect", collect_info_node)
    workflow.add_node("fetch_data", fetch_data_node)
    workflow.add_node("risk", risk_assessment_node)
    workflow.add_node("briefing", briefing_node)
    workflow.add_node("final", final_node)

    workflow.set_entry_point("collect")
    workflow.add_edge("collect", "fetch_data")
    workflow.add_edge("fetch_data", "risk")
    workflow.add_edge("risk", "briefing")
    workflow.add_edge("briefing", "final")
    workflow.add_edge("final", END)
    return workflow.compile()


app = build_graph()


def run_flight_prep(
    flight_id: str = "KE123",
    departure: str = "RKSI",
    arrival: str = "RJTT",
    aircraft: str = "A321",
    imsafe_completed: bool = False
) -> Dict[str, Any]:
    """외부에서 호출하기 쉬운 헬퍼"""
    initial: FlightPrepState = {
        "messages": [HumanMessage(content=f"{flight_id} 비행준비 요청")],
        "flight_info": {
            "flightId": flight_id,
            "departure": departure.upper(),
            "arrival": arrival.upper(),
            "aircraft": aircraft,
        },
        "weather_data": {},
        "notam_data": [],
        "risk_assessment": {},
        "briefing": "",
        "recommendation": "",
        "imsafe_completed": imsafe_completed,
        "errors": [],
    }
    result = app.invoke(initial)
    return result


if __name__ == "__main__":
    print("=" * 60)
    print("Aviation Flight Preparation Agent v3 – Week 2 Integrated")
    print("=" * 60)

    result = run_flight_prep(
        flight_id="KE123",
        departure="RKSI",
        arrival="RJTT",
        aircraft="A321",
        imsafe_completed=False
    )

    print("\n[브리핑]")
    print(result.get("briefing", "No briefing"))
    print("\n[최종 권고]", result.get("recommendation"))
    print("\n[위험 평가]")
    print(json.dumps(result.get("risk_assessment", {}), ensure_ascii=False, indent=2))
    if result.get("errors"):
        print("\n[Errors/Fallbacks]", result["errors"])
