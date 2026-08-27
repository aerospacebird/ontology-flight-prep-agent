"""
Week 2 Day 1: Aviation Weather Client
NOAA Aviation Weather Center API (키 불필요) + Fallback
"""
import requests
import logging
from typing import Optional, Dict, Any
from datetime import datetime, timezone

logger = logging.getLogger(__name__)

# NOAA Aviation Weather Center - 공식 공개 API
BASE_URL = "https://aviationweather.gov/api/data"


def fetch_metar(icao: str, hours: int = 2) -> Optional[Dict[str, Any]]:
    """
    특정 공항의 최신 METAR를 가져옵니다.
    예: fetch_metar("RKSI")
    """
    icao = icao.upper().strip()
    url = f"{BASE_URL}/metar"
    params = {
        "ids": icao,
        "format": "json",
        "hours": hours
    }

    try:
        logger.info(f"Fetching METAR for {icao}")
        resp = requests.get(url, params=params, timeout=10)
        resp.raise_for_status()
        data = resp.json()

        if isinstance(data, list) and len(data) > 0:
            latest = data[0]
            logger.info(f"METAR received for {icao}: {latest.get('rawOb', '')[:60]}...")
            return {
                "icao": icao,
                "raw": latest.get("rawOb") or latest.get("raw_text"),
                "temp": latest.get("temp"),
                "dewp": latest.get("dewp"),
                "wdir": latest.get("wdir"),
                "wspd": latest.get("wspd"),
                "visib": latest.get("visib"),
                "cover": latest.get("cover"),
                "fltCat": latest.get("fltCat"),  # VFR/MVFR/IFR/LIFR
                "obsTime": latest.get("obsTime") or latest.get("reportTime"),
                "source": "aviationweather.gov"
            }
        else:
            logger.warning(f"No METAR data returned for {icao}")
            return None

    except requests.exceptions.Timeout:
        logger.error(f"Timeout while fetching METAR for {icao}")
        return None
    except requests.exceptions.RequestException as e:
        logger.error(f"Request error for {icao}: {e}")
        return None
    except Exception as e:
        logger.error(f"Unexpected error fetching METAR: {e}")
        return None


def fetch_taf(icao: str) -> Optional[Dict[str, Any]]:
    """특정 공항의 최신 TAF를 가져옵니다."""
    icao = icao.upper().strip()
    url = f"{BASE_URL}/taf"
    params = {
        "ids": icao,
        "format": "json"
    }

    try:
        logger.info(f"Fetching TAF for {icao}")
        resp = requests.get(url, params=params, timeout=10)
        resp.raise_for_status()
        data = resp.json()

        if isinstance(data, list) and len(data) > 0:
            latest = data[0]
            return {
                "icao": icao,
                "raw": latest.get("rawTAF") or latest.get("raw_text"),
                "source": "aviationweather.gov"
            }
        return None
    except Exception as e:
        logger.error(f"Error fetching TAF for {icao}: {e}")
        return None


def get_weather_for_flight(departure: str, arrival: str) -> Dict[str, Any]:
    """
    출발/도착 공항 기상 정보를 한 번에 가져옵니다.
    실패 시 빈 dict 반환 (호출 측에서 샘플 데이터로 fallback)
    """
    result = {
        "departure": None,
        "arrival": None,
        "fetched_at": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
        "success": False
    }

    dep_metar = fetch_metar(departure)
    arr_metar = fetch_metar(arrival)

    if dep_metar:
        result["departure"] = dep_metar
    if arr_metar:
        result["arrival"] = arr_metar

    result["success"] = bool(dep_metar or arr_metar)
    return result


# 간단 테스트
if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    print("=== Weather Client Test ===")
    wx = get_weather_for_flight("RKSI", "RJTT")
    print(wx)
