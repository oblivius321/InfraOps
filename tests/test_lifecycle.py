import pytest

from app.engine.lifecycle import detect_event_lifecycle_status


@pytest.mark.parametrize("status", ["RESOLVED", "OK", "RECOVERY", "recovered"])
def test_detect_resolved_lifecycle_status(status):
    assert detect_event_lifecycle_status({"metadata": {"status": status}}) == "resolved"


@pytest.mark.parametrize("status", ["PROBLEM", "ALERT", "FIRING", "open"])
def test_detect_problem_lifecycle_status(status):
    assert detect_event_lifecycle_status({"metadata": {"event_status": status}}) == "problem"


def test_detect_unknown_lifecycle_status():
    assert detect_event_lifecycle_status({"metadata": {"status": "custom"}}) == "unknown"


def test_detect_lifecycle_ignores_non_mapping_nested_data():
    assert detect_event_lifecycle_status({"metadata": "invalid", "details": []}) == "unknown"
