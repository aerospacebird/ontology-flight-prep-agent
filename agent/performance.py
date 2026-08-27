"""
Week 3: 간이 연료/성능 계산 모듈
실제 AFM 데이터 대신 휴리스틱 기반 (프로토타입용)
"""
from typing import Dict, Any, Optional
import logging

logger = logging.getLogger(__name__)

# 매우 단순한 기종별 기준 (데모용, 실제 AFM 아님)
AIRCRAFT_PROFILES = {
    "A321": {"cruise_fuel_per_hour": 2500, "taxi_fuel": 200, "min_reserve_pct": 0.05, "typical_block_hours": 2.5},
    "A320": {"cruise_fuel_per_hour": 2300, "taxi_fuel": 180, "min_reserve_pct": 0.05, "typical_block_hours": 2.0},
    "B738": {"cruise_fuel_per_hour": 2400, "taxi_fuel": 190, "min_reserve_pct": 0.05, "typical_block_hours": 2.2},
    "DEFAULT": {"cruise_fuel_per_hour": 2200, "taxi_fuel": 150, "min_reserve_pct": 0.05, "typical_block_hours": 2.0},
}


def estimate_fuel_required(
    aircraft_type: str,
    block_hours: Optional[float] = None,
    wind_factor: float = 1.0,
    contingency_pct: float = 0.05
) -> Dict[str, Any]:
    """
    간이 연료 요구량 추정.
    반환: requiredFuel, recommendedOnBoard, profile 사용 정보
    """
    profile = AIRCRAFT_PROFILES.get(aircraft_type.upper(), AIRCRAFT_PROFILES["DEFAULT"])
    hours = block_hours or profile["typical_block_hours"]
    hours = hours * wind_factor

    trip = profile["cruise_fuel_per_hour"] * hours
    taxi = profile["taxi_fuel"]
    contingency = trip * contingency_pct
    reserve = (trip + taxi) * profile["min_reserve_pct"]
    required = trip + taxi + contingency + reserve

    result = {
        "aircraftType": aircraft_type,
        "blockHoursUsed": round(hours, 2),
        "tripFuel": round(trip, 0),
        "taxiFuel": taxi,
        "contingency": round(contingency, 0),
        "reserve": round(reserve, 0),
        "requiredFuel": round(required, 0),
        "recommendedOnBoard": round(required * 1.05, 0),  # 추가 5% 권장
        "unit": "kg (approx)",
        "note": "Heuristic estimate only – NOT for operational use"
    }
    logger.info(f"Fuel estimate for {aircraft_type}: required≈{result['requiredFuel']} kg")
    return result


def check_fuel_margin(fuel_on_board: float, required_fuel: float, min_margin_pct: float = 0.05) -> Dict[str, Any]:
    """연료 여유 검사"""
    if required_fuel <= 0:
        return {"ok": True, "margin_pct": 1.0, "message": "No required fuel specified"}
    margin = (fuel_on_board - required_fuel) / required_fuel
    # 부동소수점 오차 허용
    ok = margin >= (min_margin_pct - 1e-9)
    return {
        "ok": ok,
        "margin_pct": round(margin * 100, 1),
        "fuelOnBoard": fuel_on_board,
        "requiredFuel": required_fuel,
        "message": "Sufficient" if ok else f"Insufficient margin ({margin*100:.1f}% < {min_margin_pct*100}%)"
    }
