import pytest
from app.engine.policy import evaluate_channels
from tests.fixtures import sample_analysis_result

def test_evaluate_channels_critical_and_high(sample_analysis_result):
    # Test Critical Risk
    sample_analysis_result.decision.risk = "critical"
    channels = evaluate_channels(sample_analysis_result)
    assert set(channels) == {"telegram", "teams", "pdf", "dashboard", "api"}
    assert len(channels) == 5

    # Test High Risk
    sample_analysis_result.decision.risk = "high"
    channels = evaluate_channels(sample_analysis_result)
    assert set(channels) == {"telegram", "teams", "pdf", "dashboard", "api"}
    assert len(channels) == 5

def test_evaluate_channels_medium(sample_analysis_result):
    # Test Medium Risk
    sample_analysis_result.decision.risk = "medium"
    channels = evaluate_channels(sample_analysis_result)
    assert set(channels) == {"telegram", "dashboard", "api"}
    assert len(channels) == 3

def test_evaluate_channels_low(sample_analysis_result):
    # Test Low Risk
    sample_analysis_result.decision.risk = "low"
    channels = evaluate_channels(sample_analysis_result)
    assert set(channels) == {"telegram", "api"}
    assert len(channels) == 2
    
    # Test case insensitivity/other values
    sample_analysis_result.decision.risk = "LOW"
    channels = evaluate_channels(sample_analysis_result)
    assert set(channels) == {"telegram", "api"}
    assert len(channels) == 2


def test_evaluate_channels_resolved_is_reduced_even_with_high_risk(sample_analysis_result):
    sample_analysis_result.event_lifecycle_status = "resolved"
    sample_analysis_result.decision.risk = "high"

    assert evaluate_channels(sample_analysis_result) == ["telegram", "api"]

    sample_analysis_result.decision.risk = "unknown-risk"
    channels = evaluate_channels(sample_analysis_result)
    assert set(channels) == {"telegram", "api"}
    assert len(channels) == 2
