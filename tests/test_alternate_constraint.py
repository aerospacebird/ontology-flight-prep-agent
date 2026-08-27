"""Alternate required constraint tests"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent / "agent"))

from constraints import apply_ontology_constraints


def test_dest_high_runway_notam_requires_alternate():
    base = {"overallRiskScore": 10, "keyRisks": [], "recommendation": "Go", "reasoning": "base"}
    notams = [{
        "notamId": "X1",
        "location": "RJTT",
        "severity": "High",
        "affects": "Runway",
        "notamText": "RWY 34 CLOSED"
    }]
    flight = {"departure": "RKSI", "arrival": "RJTT"}
    weather = {"arrival": {"fltCat": "VFR"}}
    result = apply_ontology_constraints(base, notams, weather, flight, imsafe_completed=True)
    assert "AlternateRequired" in result["appliedConstraints"]
    assert result["recommendation"] in ("Conditional", "No-Go")


def test_arrival_ifr_requires_alternate():
    base = {"overallRiskScore": 10, "keyRisks": [], "recommendation": "Go", "reasoning": "base"}
    flight = {"departure": "RKSI", "arrival": "RJTT"}
    weather = {"arrival": {"fltCat": "IFR"}}
    result = apply_ontology_constraints(base, [], weather, flight, imsafe_completed=True)
    assert "AlternateRequired" in result["appliedConstraints"]


def test_good_conditions_no_alternate_rule():
    base = {"overallRiskScore": 10, "keyRisks": [], "recommendation": "Go", "reasoning": "base"}
    flight = {"departure": "RKSI", "arrival": "RJTT"}
    weather = {"arrival": {"fltCat": "VFR"}, "departure": {"fltCat": "VFR"}}
    notams = [{"location": "RKSI", "severity": "Low", "affects": "Taxiway", "notamText": "TWY A closed"}]
    result = apply_ontology_constraints(base, notams, weather, flight, imsafe_completed=True)
    assert "AlternateRequired" not in result.get("appliedConstraints", [])
    assert result["recommendation"] == "Go"
