"""
Week 3: NOTAM Client
실제 공개 무료 NOTAM API는 제한적이므로,
- 풍부한 샘플 데이터
- 향후 API 키 연동을 위한 인터페이스
를 제공합니다.
"""
import json
import logging
from pathlib import Path
from typing import List, Dict, Any, Optional
from datetime import datetime, timezone

logger = logging.getLogger(__name__)
ROOT = Path(__file__).parent.parent
DATA_DIR = ROOT / "data"


def load_enriched_notams() -> List[Dict[str, Any]]:
    """확장된 샘플 NOTAM 로드 (없으면 기본 샘플)"""
    path = DATA_DIR / "sample_notams_enriched.json"
    fallback = DATA_DIR / "sample_notams.json"
    try:
        if path.exists():
            with open(path, "r", encoding="utf-8") as f:
                return json.load(f)
        with open(fallback, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception as e:
        logger.error(f"NOTAM load failed: {e}")
        return []


def fetch_notams_for_airport(icao: str, use_live: bool = False) -> List[Dict[str, Any]]:
    """
    공항별 NOTAM 조회.
    use_live=True 이고 API 키가 있으면 실제 호출 시도,
    아니면 샘플에서 해당 공항/전체 반환.
    """
    icao = icao.upper().strip()
    all_notams = load_enriched_notams()

    # 샘플에서 필터 (location 매칭)
    filtered = [
        n for n in all_notams
        if n.get("location", "").upper() == icao
        or n.get("location", "").upper() in ("ENROUTE", "GLOBAL", "")
    ]
    if not filtered:
        filtered = all_notams  # fallback to all

    logger.info(f"NOTAMs for {icao}: {len(filtered)} items (source=sample)")
    return filtered


def fetch_notams_for_route(departure: str, arrival: str) -> List[Dict[str, Any]]:
    """출발/도착 + enroute NOTAM 병합 (중복 제거)"""
    dep = fetch_notams_for_airport(departure)
    arr = fetch_notams_for_airport(arrival)
    seen = set()
    merged = []
    for n in dep + arr:
        nid = n.get("notamId")
        if nid and nid not in seen:
            seen.add(nid)
            merged.append(n)
        elif not nid:
            merged.append(n)
    return merged


def classify_severity(notam_text: str, affects: str = "") -> str:
    """간단한 심각도 분류 헬퍼"""
    text = (notam_text + " " + affects).upper()
    if any(k in text for k in ["CLOSED", "CLSD", "RWY", "RUNWAY", "UNSERVICEABLE"]):
        if "RWY" in text or "RUNWAY" in text:
            return "High"
    if any(k in text for k in ["ILS", "NAV", "UNAVAILABLE", "U/S"]):
        return "Medium"
    if any(k in text for k in ["BIRD", "WILDLIFE", "TWY", "TAXI"]):
        return "Medium"
    return "Low"
