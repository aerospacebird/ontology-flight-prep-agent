"""
Week 4: Flight Preparation Agent v4
- Real-time METAR (NOAA)
- Enriched NOTAMs (notam_client)
- Fuel/Performance estimate
- Ontology Constraints
- Logging + Fallback
"""
from typing import TypedDict, Annotated, List, Dict, Any
from langgraph.graph import StateGraph, END
from langchain_core.messages import HumanMessage
import json
import logging
from pathlib import Path
from datetime import datetime, timezone

from logging_config import setup_logging
from weather_client import get_weather_for_flight
from notam_client import fetch_notams_for_route
from performance import estimate_fuel_required, check_fuel_margin
from constraints import apply_ontology_constraints

setup_logging(level=logging.INFO)
logger = logging.getLogger("FlightPrepAgentV4")

ROOT = Path(__file__).parent.parent


class FlightPrepState(TypedDict):
    messages: Annotated[List, lambda x, y: x + y]
    flight_info: dict
    weather_data: dict
    notam_data: list
    fuel_data: dict
    risk_assessment: dict
    briefing: str
    recommendation: str
    imsafe_completed: bool
    errors: list


def collect_info_node(state: FlightPrepState) -> dict:
    logger.info("Node: collect_info")
    info = state.get("flight_info") or {
        "flightId": "KE123",
        "departure": "RKSI",
        "arrival": "RJTT",
        "aircraft": "A321",
    }
    return {"flight_info": info, "errors": state.get("errors", [])}


def fetch_data_node(state: FlightPrepState) -> dict:
    logger.info("Node: fetch_data (weather + notam + fuel)")
    errors = list(state.get("errors", []))
    flight = state.get("flight_info", {})
    dep = flight.get("departure", "RKSI")
    arr = flight.get("arrival", "RJTT")
    ac = flight.get("aircraft", "A321")

    # Weather
    weather = {"departure": None, "arrival": None, "success": False, "source": "none"}
    try:
        live = get_weather_for_flight(dep, arr)
        if live.get("success"):
            weather = {
                "departure": live.get("departure"),
                "arrival": live.get("arrival"),
                "success": True,
                "source": "aviationweather.gov",
                "fetched_at": live.get("fetched_at"),
            }
            logger.info(f"Live weather OK for {dep}/{arr}")
        else:
            raise RuntimeError("No live weather data")
    except Exception as e:
        logger.warning(f"Weather fallback: {e}")
        errors.append(f"weather_fallback: {e}")
        weather = {
            "departure": {"icao": dep, "raw": "N/A (fallback)", "fltCat": "VFR", "source": "fallback"},
            "arrival": {"icao": arr, "raw": "N/A (fallback)", "fltCat": "VFR", "source": "fallback"},
            "success": False,
            "source": "fallback",
        }

    # NOTAMs
    try:
        notams = fetch_notams_for_route(dep, arr)
    except Exception as e:
        logger.error(f"NOTAM fetch error: {e}")
        notams = []
        errors.append(f"notam_error: {e}")

    # Fuel estimate
    fuel = estimate_fuel_required(ac, block_hours=2.5)
    # 데모용: flight_info에 fuelOnBoard가 있으면 사용, 없으면 recommended 사용
    fob = flight.get("fuelOnBoard") or fuel.get("recommendedOnBoard")
    fuel["fuelOnBoard"] = fob
    fuel["marginCheck"] = check_fuel_margin(float(fob), float(fuel["requiredFuel"]))

    return {
        "weather_data": weather,
        "notam_data": notams,
        "fuel_data": fuel,
        "errors": errors,
    }


def risk_assessment_node(state: FlightPrepState) -> dict:
    logger.info("Node: risk_assessment")
    flight = dict(state.get("flight_info", {}))
    weather = state.get("weather_data", {})
    notams = state.get("notam_data", [])
    fuel = state.get("fuel_data", {})
    imsafe = state.get("imsafe_completed", False)

    # fuel 정보를 flight에 넣어 제약 엔진이 사용
    flight["fuelOnBoard"] = fuel.get("fuelOnBoard")
    flight["requiredFuel"] = fuel.get("requiredFuel")

    score = 20
    risks = []
    for n in notams:
        sev = (n.get("severity") or "").lower()
        if sev == "high":
            score += 20
            risks.append(f"High NOTAM: {n.get('notamId')} – {str(n.get('notamText', ''))[:50]}")
        elif sev == "medium":
            score += 8
            risks.append(f"Medium NOTAM: {n.get('notamId')}")

    base = {
        "overallRiskScore": score,
        "keyRisks": risks or ["No significant NOTAM risks"],
        "recommendation": "Go" if score < 40 else "Conditional",
        "reasoning": "Base PAVE from NOTAMs + weather + fuel",
    }

    final = apply_ontology_constraints(base, notams, weather, flight, imsafe_completed=imsafe)
    logger.info(f"Risk: score={final['overallRiskScore']}, rec={final['recommendation']}")
    return {"risk_assessment": final}


def briefing_node(state: FlightPrepState) -> dict:
    logger.info("Node: generate_briefing")
    flight = state.get("flight_info", {})
    weather = state.get("weather_data", {})
    notams = state.get("notam_data", [])
    fuel = state.get("fuel_data", {})
    assessment = state.get("risk_assessment", {})
    imsafe = state.get("imsafe_completed", False)
    errors = state.get("errors", [])

    dep_wx = weather.get("departure") or {}
    arr_wx = weather.get("arrival") or {}
    margin = fuel.get("marginCheck") or {}

    lines = [
        "=== 비행준비 브리핑 (Ontology-Native Agent v4) ===",
        f"비행: {flight.get('flightId')} ({flight.get('departure')} → {flight.get('arrival')})",
        f"기체: {flight.get('aircraft')}",
        f"생성시각: {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M UTC')}",
        "",
        "1. 기상 요약 (실시간)",
        f"  - 출발 ({flight.get('departure')}): {dep_wx.get('raw', 'N/A')}",
        f"    카테고리: {dep_wx.get('fltCat', 'N/A')} | 출처: {dep_wx.get('source', weather.get('source'))}",
        f"  - 도착 ({flight.get('arrival')}): {arr_wx.get('raw', 'N/A')}",
        f"    카테고리: {arr_wx.get('fltCat', 'N/A')}",
        "",
        "2. NOTAM 영향",
    ]
    for n in notams[:6]:
        lines.append(f"  - [{n.get('severity')}] {n.get('notamId')}: {n.get('notamText')}")

    lines.extend([
        "",
        "3. 연료/성능 (간이 추정 – 운영용 아님)",
        f"  - 요구 연료: {fuel.get('requiredFuel')} {fuel.get('unit', 'kg')}",
        f"  - 권장 탑재: {fuel.get('recommendedOnBoard')}",
        f"  - 현재/가정 탑재: {fuel.get('fuelOnBoard')}",
        f"  - 여유: {margin.get('margin_pct')}% – {margin.get('message')}",
        "",
        "4. 위험 평가 (PAVE + Ontology Constraints)",
        f"  - 종합 점수: {assessment.get('overallRiskScore')}/100",
        f"  - 권고: {assessment.get('recommendation')}",
        f"  - 적용된 제약: {', '.join(assessment.get('appliedConstraints', [])) or '없음'}",
        f"  - 주요 위험: {'; '.join(assessment.get('keyRisks', [])[:3])}",
        f"  - Alternate 필요: {'YES' if 'AlternateRequired' in assessment.get('appliedConstraints', []) else 'NO'}",
        "",
        "5. 권고사항",
        "  - 최종 결정은 기장(Pilot-in-Command)의 권한입니다.",
        f"  - IMSAFE 자가점검: {'완료' if imsafe else '미완료 → Conditional 유지'}",
        "  - 연료/성능 수치는 휴리스틱이며 실제 AFM/운항규정으로 재확인 필요.",
    ])
    if errors:
        lines.append(f"  - 시스템 참고: {'; '.join(errors)}")

    return {
        "briefing": "\n".join(lines),
        "recommendation": assessment.get("recommendation", "Conditional"),
    }


def final_node(state: FlightPrepState) -> dict:
    logger.info("Node: final – v4 pipeline complete")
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
    imsafe_completed: bool = False,
    fuel_on_board: float = None,
) -> Dict[str, Any]:
    info = {
        "flightId": flight_id,
        "departure": departure.upper(),
        "arrival": arrival.upper(),
        "aircraft": aircraft,
    }
    if fuel_on_board is not None:
        info["fuelOnBoard"] = fuel_on_board

    initial: FlightPrepState = {
        "messages": [HumanMessage(content=f"{flight_id} 비행준비 요청")],
        "flight_info": info,
        "weather_data": {},
        "notam_data": [],
        "fuel_data": {},
        "risk_assessment": {},
        "briefing": "",
        "recommendation": "",
        "imsafe_completed": imsafe_completed,
        "errors": [],
    }
    return app.invoke(initial)


if __name__ == "__main__":
    print("=" * 60)
    print("Aviation Flight Preparation Agent v4 – Week 4")
    print("=" * 60)
    result = run_flight_prep(
        flight_id="KE123",
        departure="RKSI",
        arrival="RJTT",
        aircraft="A321",
        imsafe_completed=False,
    )
    print("\n[브리핑]")
    print(result.get("briefing", ""))
    print("\n[최종 권고]", result.get("recommendation"))
    print("\n[위험 평가]")
    print(json.dumps(result.get("risk_assessment", {}), ensure_ascii=False, indent=2))
    print("\n[연료]")
    print(json.dumps(result.get("fuel_data", {}), ensure_ascii=False, indent=2))
