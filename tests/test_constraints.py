"""Week 3: pytest for ontology constraints"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent / "agent"))

from constraints import apply_ontology_constraints


def test_high_runway_notam_raises_score():
    base = {"overallRiskScore": 20, "keyRisks": [], "recommendation": "Go", "reasoning": "base"}
    notams = [{"severity": "High", "affects": "Runway", "notamText": "RWY CLOSED"}]
    result = apply_ontology_constraints(base, notams, {}, {}, imsafe_completed=True)
    assert result["overallRiskScore"] >= 50
    assert "HighRunwayNOTAM" in result["appliedConstraints"]
    assert result["recommendation"] in ("Conditional", "No-Go")


def test_imsafe_incomplete_forces_conditional():
    base = {"overallRiskScore": 10, "keyRisks": [], "recommendation": "Go", "reasoning": "base"}
    result = apply_ontology_constraints(base, [], {}, {}, imsafe_completed=False)
    assert result["recommendation"] == "Conditional"
    assert "IMSAFE_Required" in result["appliedConstraints"]


def test_imsafe_complete_allows_go():
    base = {"overallRiskScore": 10, "keyRisks": [], "recommendation": "Go", "reasoning": "base"}
    result = apply_ontology_constraints(base, [], {}, {}, imsafe_completed=True)
    assert result["recommendation"] == "Go"
    assert "IMSAFE_Required" not in result.get("appliedConstraints", [])


def test_fuel_margin_constraint():
    base = {"overallRiskScore": 10, "keyRisks": [], "recommendation": "Go", "reasoning": "base"}
    flight = {"fuelOnBoard": 1000, "requiredFuel": 2000}
    result = apply_ontology_constraints(base, [], {}, flight, imsafe_completed=True)
    assert "InsufficientFuelMargin" in result["appliedConstraints"]
    assert result["recommendation"] in ("Conditional", "No-Go")
