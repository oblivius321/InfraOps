from app.engine.normalizer import normalize

def test_normalize_strips_and_lowercases_strings():
    alert = {
        "host": "  SRV-APP-01  ",
        "trigger": "CPU LOAD HIGH",
        "severity": "Warning",
        "timestamp": "2026-06-18T10:00:00Z"
    }
    normalized = normalize(alert)
    assert normalized["host"] == "srv-app-01"
    assert normalized["trigger"] == "cpu load high"
    assert normalized["severity"] == "warning"
    assert normalized["timestamp"] == "2026-06-18t10:00:00z"

def test_normalize_fills_default_values():
    alert = {}
    normalized = normalize(alert)
    assert normalized["host"] == "unknown"
    assert normalized["trigger"] == "unknown"
    assert normalized["severity"] == "info"
    assert normalized["timestamp"] == "unknown"

def test_normalize_leaves_non_strings_unmodified():
    alert = {
        "host": "srv-01",
        "details": {"cpu_percent": 95.5, "cores": 4},
        "count": 10,
        "is_active": True
    }
    normalized = normalize(alert)
    assert normalized["details"] == {"cpu_percent": 95.5, "cores": 4}
    assert normalized["count"] == 10
    assert normalized["is_active"] is True
