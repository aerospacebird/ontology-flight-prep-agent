"""
Week 2: Ontology Constraint Engine
온톨로지 제약을 코드로 구현한 규칙 엔진
"""
from typing import Dict, Any, List
import logging

logger = logging.getLogger(__name__)


def apply_ontology_constraints(
    risk_assessment: Dict[str, Any],
    notams: List[Dict],
    weather: Dict,
    flight_info: Dict,
    imsafe_completed: bool = False
) -> Dict[str, Any]:
    """
    온톨로지 제약을 적용하여 위험 평가를 수정/강화합니다.
    반환: 업데이트된 risk_assessment
    """
    score = risk_assessment.get("overallRiskScore", 50)
    risks = list(risk_assessment.get("keyRisks", []))
    recommendation = risk_assessment.get("recommendation", "Conditional")
    reasoning = risk_assessment.get("reasoning", "")

    applied_rules = []

    # 규칙 1: High severity NOTAM이 활주로에 영향을 주면 점수 크게 상승
    for n in notams:
        severity = n.get("severity", "").lower()
        affects = n.get("affects", "").lower()
        if severity == "high" and ("runway" in affects or "rwy" in n.get("notamText", "").lower()):
            score += 30
            risks.append(f"[Constraint] High-severity Runway NOTAM detected → significant risk increase")
            applied_rules.append("HighRunwayNOTAM")
            if recommendation == "Go":
                recommendation = "Conditional"

    # 규칙 2: IMSAFE 미완료 시 Conditional 강제
    if not imsafe_completed:
        if recommendation == "Go":
            recommendation = "Conditional"
        risks.append("[Constraint] IMSAFE self-check not completed → cannot fully clear")
        applied_rules.append("IMSAFE_Required")
        score = max(score, 40)

    # 규칙 3: 출발/도착 공항이 IFR 또는 그보다 나쁘면 점수 상승
    for leg in ["departure", "arrival"]:
        metar = weather.get(leg) or weather.get(leg.capitalize())
        if isinstance(metar, dict):
            flt_cat = (metar.get("fltCat") or "").upper()
            if flt_cat in ["IFR", "LIFR"]:
                score += 20
                risks.append(f"[Constraint] {leg} airport is {flt_cat}")
                applied_rules.append(f"{leg}_IFR")
            elif flt_cat == "MVFR":
                score += 8
                applied_rules.append(f"{leg}_MVFR")

    # 규칙 4: 연료 여유 부족 시 경고 (flight_info에 fuel 정보가 있을 때)
    fuel_on_board = flight_info.get("fuelOnBoard")
    required_fuel = flight_info.get("requiredFuel")
    if fuel_on_board is not None and required_fuel is not None:
        try:
            if float(fuel_on_board) < float(required_fuel) * 1.05 - 1e-6:  # 5% 미만 여유 (경계 허용)
                score += 25
                risks.append("[Constraint] Fuel margin below 5% → insufficient reserve")
                applied_rules.append("InsufficientFuelMargin")
                if recommendation == "Go":
                    recommendation = "Conditional"
        except (TypeError, ValueError):
            pass

    # 규칙 5: 목적지 High Runway NOTAM 또는 IFR/LIFR이면 Alternate 필수
    arrival_wx = weather.get("arrival") or weather.get("Arrival") or {}
    arrival_ifr = False
    if isinstance(arrival_wx, dict):
        cat = (arrival_wx.get("fltCat") or "").upper()
        arrival_ifr = cat in ("IFR", "LIFR")

    dest_high_rwy = False
    dest_icao = (flight_info.get("arrival") or "").upper()
    for n in notams:
        sev = (n.get("severity") or "").lower()
        affects = (n.get("affects") or "").lower()
        loc = (n.get("location") or "").upper()
        text = (n.get("notamText") or "").lower()
        if sev == "high" and ("runway" in affects or "rwy" in text):
            if not dest_icao or loc == dest_icao or loc in ("", "ENROUTE"):
                # 도착 공항 관련 high runway notam
                if loc == dest_icao or (loc != flight_info.get("departure", "").upper() and "rwy" in text):
                    dest_high_rwy = True
                    break
                if loc == dest_icao:
                    dest_high_rwy = True
                    break

    # 단순화: 도착지 High runway NOTAM 또는 도착 IFR
    for n in notams:
        sev = (n.get("severity") or "").lower()
        loc = (n.get("location") or "").upper()
        affects = (n.get("affects") or "").lower()
        text = (n.get("notamText") or "").lower()
        if sev == "high" and loc == dest_icao and ("runway" in affects or "rwy" in text):
            dest_high_rwy = True

    alternate_required = dest_high_rwy or arrival_ifr
    if alternate_required:
        score += 15
        risks.append("[Constraint] Alternate airport required (dest High RWY NOTAM or IFR/LIFR)")
        applied_rules.append("AlternateRequired")
        if recommendation == "Go":
            recommendation = "Conditional"
        # flight_info 플래그는 호출측에서 참조 가능하도록 reasoning에 명시
        reasoning += " | alternateRequired=true"

    # 규칙 6: 점수가 높으면 최종 권고 조정

    score = min(score, 100)
    if score >= 75:
        recommendation = "No-Go"
    elif score >= 45:
        if recommendation == "Go":
            recommendation = "Conditional"

    if applied_rules:
        reasoning += f" | Applied ontology constraints: {', '.join(applied_rules)}"

    updated = {
        "overallRiskScore": score,
        "keyRisks": risks,
        "recommendation": recommendation,
        "reasoning": reasoning,
        "appliedConstraints": applied_rules
    }

    logger.info(f"Constraints applied: {applied_rules} → score={score}, rec={recommendation}")
    return updated
