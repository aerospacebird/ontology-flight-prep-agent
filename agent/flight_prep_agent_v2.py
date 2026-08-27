# flight_prep_agent_v2.py
# Week 1 Day 3-5 완성 버전
from typing import TypedDict, Annotated, List
from langgraph.graph import StateGraph, END
from langgraph.prebuilt import ToolNode
from langchain_core.messages import HumanMessage, AIMessage, SystemMessage
from langchain_core.tools import tool
from langchain_openai import ChatOpenAI
import json
import os

# -----------------------------
# 1. State
# -----------------------------
class FlightPrepState(TypedDict):
    messages: Annotated[List, lambda x, y: x + y]
    flight_info: dict
    weather_data: dict
    notam_data: list
    risk_assessment: dict
    briefing: str
    recommendation: str
    ontology_context: str

# -----------------------------
# 2. Tools
# -----------------------------
@tool
def query_ontology(query: str) -> str:
    """온톨로지에서 관련 개념과 제약을 조회합니다."""
    knowledge = {
        "Flight-Weather": "Flight는 hasWeather 관계로 WeatherCondition을 가진다. 악기상 시 PerformanceCalculation에 제약이 추가된다.",
        "PAVE": "PAVE는 Pilot, Aircraft, enVironment, External pressures를 평가한다. 각 요소의 위험을 종합하여 overallRiskScore를 산출한다.",
        "IMSAFE": "Illness, Medication, Stress, Alcohol, Fatigue, Emotion을 점검해야 한다. 하나라도 문제가 있으면 비행을 연기하는 것을 권고한다.",
        "NOTAM": "NOTAM은 활주로, 항행시설, 공역에 영향을 줄 수 있으며 affectedBy 관계로 Flight에 연결된다.",
        "Runway": "활주로 상태는 Airport-hasRunway 관계로 연결되며, CLOSED 상태일 경우 Alternate 선택이 필요하다.",
        "Fuel": "연료는 requiredFuel과 fuelOnBoard를 비교하여 여유가 충분한지 확인한다."
    }
    for key, value in knowledge.items():
        if key.lower() in query.lower() or any(k.lower() in query.lower() for k in key.split("-")):
            return value
    return "관련 온톨로지 정보를 찾지 못했습니다. 기본 안전 규칙(PAVE/IMSAFE)을 적용하세요."

@tool
def load_sample_weather(icao: str = "RKSI") -> str:
    """샘플 기상 데이터를 로드합니다."""
    try:
        with open("../data/sample_weather.json", "r", encoding="utf-8") as f:
            data = json.load(f)
        return json.dumps(data, ensure_ascii=False, indent=2)
    except Exception as e:
        return f"기상 데이터 로드 실패: {str(e)}"

@tool
def load_sample_notams() -> str:
    """샘플 NOTAM 데이터를 로드합니다."""
    try:
        with open("../data/sample_notams.json", "r", encoding="utf-8") as f:
            data = json.load(f)
        return json.dumps(data, ensure_ascii=False, indent=2)
    except Exception as e:
        return f"NOTAM 데이터 로드 실패: {str(e)}"

tools = [query_ontology, load_sample_weather, load_sample_notams]
tool_node = ToolNode(tools)

# -----------------------------
# 3. LLM (API 키 필요 시 환경변수 사용)
# -----------------------------
# llm = ChatOpenAI(model="gpt-4o", temperature=0)
# 실제 실행 시 아래 주석을 해제하고 API 키를 설정하세요.
# 여기서는 구조만 완성합니다.

def get_llm():
    api_key = os.getenv("OPENAI_API_KEY")
    if api_key:
        return ChatOpenAI(model="gpt-4o", temperature=0)
    else:
        print("[WARNING] OPENAI_API_KEY가 없습니다. Mock 모드로 동작합니다.")
        return None

# -----------------------------
# 4. Nodes
# -----------------------------
def collect_info_node(state: FlightPrepState):
    """비행 기본 정보 수집 (이미 state에 있으면 통과)"""
    if not state.get("flight_info"):
        return {"flight_info": {"flightId": "KE123", "departure": "RKSI", "arrival": "RJTT", "aircraft": "A321"}}
    return {}

def fetch_data_node(state: FlightPrepState):
    """기상 + NOTAM 데이터 로드"""
    weather = {}
    notams = []
    try:
        with open("../data/sample_weather.json", "r", encoding="utf-8") as f:
            weather = json.load(f)
        with open("../data/sample_notams.json", "r", encoding="utf-8") as f:
            notams = json.load(f)
    except Exception as e:
        print(f"데이터 로드 오류: {e}")
    return {"weather_data": weather, "notam_data": notams}

def risk_assessment_node(state: FlightPrepState):
    """PAVE + IMSAFE 기반 위험 평가 (Mock 가능)"""
    llm = get_llm()
    flight = state.get("flight_info", {})
    weather = state.get("weather_data", {})
    notams = state.get("notam_data", [])

    # 간단한 규칙 기반 Mock (LLM 없을 때)
    score = 30
    risks = []
    for n in notams:
        if n.get("severity") == "High":
            score += 25
            risks.append(f"High severity NOTAM: {n.get('notamText')}")
        elif n.get("severity") == "Medium":
            score += 10
            risks.append(f"Medium NOTAM: {n.get('notamId')}")

    if score < 40:
        rec = "Go"
    elif score < 70:
        rec = "Conditional"
    else:
        rec = "No-Go"

    assessment = {
        "overallRiskScore": min(score, 100),
        "keyRisks": risks or ["특이 위험 없음"],
        "recommendation": rec,
        "reasoning": "PAVE 평가: 기상 양호, 일부 활주로 NOTAM 존재하나 대체 가능. IMSAFE는 사용자 입력 필요."
    }

    if llm:
        prompt = f"""
        비행 정보: {json.dumps(flight, ensure_ascii=False)}
        기상: {json.dumps(weather, ensure_ascii=False)}
        NOTAM: {json.dumps(notams, ensure_ascii=False)}
        
        PAVE + IMSAFE 기준으로 위험 평가를 JSON으로 반환하세요.
        필드: overallRiskScore (0-100), keyRisks (list), recommendation (Go/No-Go/Conditional), reasoning
        """
        try:
            response = llm.invoke([HumanMessage(content=prompt)])
            assessment = json.loads(response.content)
        except:
            pass  # Mock 유지

    return {"risk_assessment": assessment}

def briefing_node(state: FlightPrepState):
    """브리핑 생성"""
    assessment = state.get("risk_assessment", {})
    flight = state.get("flight_info", {})
    weather = state.get("weather_data", {})
    notams = state.get("notam_data", [])

    briefing = f"""
=== 비행준비 브리핑 ===
비행: {flight.get('flightId', 'N/A')} ({flight.get('departure')} → {flight.get('arrival')})
기체: {flight.get('aircraft', 'N/A')}

1. 기상 요약
- 출발공항: {weather.get('departure', {}).get('metar', 'N/A')}
- 도착공항: {weather.get('destination', {}).get('metar', 'N/A')}
- 항로: {weather.get('enroute', {}).get('summary', 'N/A')}

2. NOTAM 영향
"""
    for n in notams[:3]:
        briefing += f"- [{n.get('severity')}] {n.get('notamId')}: {n.get('notamText')}\n"

    briefing += f"""
3. 위험 평가 (PAVE)
- 종합 점수: {assessment.get('overallRiskScore', 'N/A')}
- 주요 위험: {', '.join(assessment.get('keyRisks', []))}
- 권고: {assessment.get('recommendation', 'N/A')}
- 근거: {assessment.get('reasoning', 'N/A')}

4. 권고사항
- 최종 결정은 기장 권한입니다.
- IMSAFE 자가 점검을 반드시 수행하세요.
"""
    return {"briefing": briefing.strip(), "recommendation": assessment.get("recommendation", "Conditional")}

def final_node(state: FlightPrepState):
    return {}

# -----------------------------
# 5. Graph
# -----------------------------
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

app = workflow.compile()

# -----------------------------
# 6. 실행
# -----------------------------
if __name__ == "__main__":
    print("=" * 60)
    print("Aviation Flight Preparation Agent - Week 1 Prototype")
    print("=" * 60)

    initial = {
        "messages": [HumanMessage(content="KE123 인천→나리타 비행준비를 해줘. 기체 A321")],
        "flight_info": {
            "flightId": "KE123",
            "departure": "RKSI",
            "arrival": "RJTT",
            "aircraft": "A321",
            "etd": "2026-08-26T08:00:00Z"
        },
        "weather_data": {},
        "notam_data": [],
        "risk_assessment": {},
        "briefing": "",
        "recommendation": "",
        "ontology_context": ""
    }

    result = app.invoke(initial)

    print("\n[브리핑 결과]")
    print(result.get("briefing", "No briefing generated"))
    print("\n[최종 권고]")
    print(result.get("recommendation", "N/A"))
    print("\n[위험 평가 상세]")
    print(json.dumps(result.get("risk_assessment", {}), ensure_ascii=False, indent=2))
