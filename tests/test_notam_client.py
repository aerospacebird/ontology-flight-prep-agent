"""Week 3: pytest for notam client"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent / "agent"))

from notam_client import fetch_notams_for_airport, fetch_notams_for_route, classify_severity


def test_fetch_rksi_returns_list():
    notams = fetch_notams_for_airport("RKSI")
    assert isinstance(notams, list)
    assert len(notams) >= 1


def test_fetch_route_merges():
    notams = fetch_notams_for_route("RKSI", "RJTT")
    assert isinstance(notams, list)
    ids = [n.get("notamId") for n in notams if n.get("notamId")]
    assert len(ids) == len(set(ids))  # unique


def test_classify_runway_closed_high():
    assert classify_severity("RWY 15L CLOSED") == "High"
