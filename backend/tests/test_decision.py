import pytest
from app.engine.decision import make_decision

def test_make_decision_disaster():
    alert = {"severity": "disaster"}
    correlations = ["act1", "act2"]
    category = "database"
    res = make_decision({}, alert, category, correlations)
    
    assert res["risk"] == "critical"
    assert res["priority"] == "p1"
    assert res["human_approval_required"] is True
    assert "DATABASE" in res["recommended_action"]
    assert "act1, act2" in res["recommended_action"]
    assert res["confidence"] == "high"
    assert res["icon"] == "🚨"

def test_make_decision_high_severity():
    alert = {"severity": "high"}
    correlations = ["act1"]
    category = "network"
    res = make_decision({}, alert, category, correlations)
    
    assert res["risk"] == "high"
    assert res["priority"] == "p1"
    assert res["human_approval_required"] is True
    assert "NETWORK" in res["recommended_action"]
    assert res["confidence"] == "high"
    assert res["icon"] == "⚠️"

def test_make_decision_average_database():
    alert = {"severity": "average"}
    correlations = ["act1", "act2", "act3"]
    category = "database"
    res = make_decision({}, alert, category, correlations)
    
    assert res["risk"] == "medium"
    # p2 because category is database
    assert res["priority"] == "p2"
    assert res["human_approval_required"] is False
    assert "Verificar métricas de database" in res["recommended_action"]
    assert "act1, act2" in res["recommended_action"]
    assert "act3" not in res["recommended_action"] # only up to correlations[:2]
    assert res["confidence"] == "medium"
    assert res["icon"] == "🟡"

def test_make_decision_warning_cpu():
    alert = {"severity": "warning"}
    correlations = ["act1", "act2", "act3"]
    category = "cpu"
    res = make_decision({}, alert, category, correlations)
    
    assert res["risk"] == "medium"
    # p3 because category is not database/availability/network
    assert res["priority"] == "p3"
    assert res["human_approval_required"] is False
    assert "Verificar métricas de cpu" in res["recommended_action"]
    assert res["confidence"] == "medium"
    assert res["icon"] == "🟡"

def test_make_decision_low_severity():
    alert = {"severity": "info"}
    correlations = ["act1"]
    category = "cpu"
    res = make_decision({}, alert, category, correlations)
    
    assert res["risk"] == "low"
    assert res["priority"] == "p4"
    assert res["human_approval_required"] is False
    assert res["recommended_action"] == "Acompanhar alerta e investigar logs básicos."
    assert res["confidence"] == "high"
    assert res["icon"] == "🟢"

def test_make_decision_default_severity():
    # When severity is absent, defaults to info/low
    alert = {}
    correlations = ["act1"]
    category = "other"
    res = make_decision({}, alert, category, correlations)
    
    assert res["risk"] == "low"
    assert res["priority"] == "p4"
    assert res["human_approval_required"] is False
    assert res["icon"] == "🟢"


def test_make_decision_resolved_high_severity_is_low_risk():
    res = make_decision(
        {},
        {"severity": "high"},
        "storage",
        ["verificar backups"],
        event_lifecycle_status="resolved",
    )

    assert res["risk"] == "low"
    assert res["priority"] == "p4"
    assert res["human_approval_required"] is False
    assert "recuperação" in res["recommended_action"].lower()
    assert "escalonar" not in res["recommended_action"].lower()
    assert res["icon"] == "✅"
