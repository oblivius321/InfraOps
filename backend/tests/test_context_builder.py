from app.engine.context_builder import build_context

def test_build_context_returns_correct_keys():
    alert = {"host": "srv-01", "trigger": "disk space is full", "severity": "warning"}
    category = "storage"
    correlations = ["verificar backups"]
    
    context = build_context(alert, category, correlations)
    
    assert isinstance(context, dict)
    assert "history" in context
    assert "related_alerts" in context
    assert "runbook" in context
    assert "metrics" in context
    assert "topology" in context
    
    assert context["history"] == []
    assert context["related_alerts"] == []
    assert context["runbook"] is None
    assert context["metrics"] == {}
    assert context["topology"] == {}
