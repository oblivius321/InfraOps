import pytest

from app.models.analysis import AnalysisResult, DecisionResult, FinishedReport
from app.services.llm_guard import validate_finished_report


@pytest.fixture
def problem_analysis():
    return AnalysisResult(
        original_alert={},
        normalized_alert={
            "host": "srv-01",
            "trigger": "disk space high",
            "severity": "high",
            "timestamp": "2026-06-18 10:30:00",
        },
        event_lifecycle_status="problem",
        category="storage",
        correlations=["verificar logs"],
        context={},
        decision=DecisionResult(
            risk="high",
            priority="p1",
            human_approval_required=True,
            recommended_action="Escalonar para STORAGE.",
            confidence="high",
            icon="⚠️",
        ),
    )


def _report(content: str) -> FinishedReport:
    return FinishedReport(
        channel="telegram",
        content=content,
        used_llm=True,
        fallback_used=False,
    )


def test_llm_guard_accepts_preserved_authoritative_fields(problem_analysis):
    report = _report("Risco: HIGH\nPrioridade: P1\nSeveridade: HIGH")

    assert validate_finished_report(problem_analysis, report) is True


def test_llm_guard_rejects_contradictory_risk(problem_analysis):
    report = _report("Risco: LOW\nPrioridade: P1")

    assert validate_finished_report(problem_analysis, report) is False


def test_llm_guard_rejects_contradictory_priority(problem_analysis):
    report = _report("Risco: HIGH\nPrioridade: P4")

    assert validate_finished_report(problem_analysis, report) is False


def test_llm_guard_rejects_contradictory_severity(problem_analysis):
    report = _report("Risco: HIGH\nPrioridade: P1\nSeveridade: WARNING")

    assert validate_finished_report(problem_analysis, report) is False


def test_llm_guard_rejects_unsupported_resolution_claim(problem_analysis):
    report = _report("Risco: HIGH. O incidente foi resolvido com sucesso.")

    assert validate_finished_report(problem_analysis, report) is False


def test_llm_guard_rejects_empty_response(problem_analysis):
    assert validate_finished_report(problem_analysis, _report("   ")) is False
