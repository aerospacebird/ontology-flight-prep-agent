"""Week 3: pytest for performance/fuel module"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent / "agent"))

from performance import estimate_fuel_required, check_fuel_margin


def test_estimate_a321():
    r = estimate_fuel_required("A321", block_hours=2.5)
    assert r["requiredFuel"] > 0
    assert r["aircraftType"] == "A321"
    assert "recommendedOnBoard" in r


def test_estimate_unknown_aircraft_uses_default():
    r = estimate_fuel_required("UNKNOWN99")
    assert r["requiredFuel"] > 0


def test_fuel_margin_ok():
    r = check_fuel_margin(5000, 4000, min_margin_pct=0.05)
    assert r["ok"] is True


def test_fuel_margin_insufficient():
    r = check_fuel_margin(4000, 4000, min_margin_pct=0.05)
    assert r["ok"] is False
